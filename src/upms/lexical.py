"""Lexical predicates and the canonical span input of E1 (D2 §§3–4)."""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from typing import Callable

from cryptography.exceptions import InvalidTag
from psycopg.errors import QueryCanceled

from . import analyzer, crypto
from .eq import Structural
from .capture import parse_payload_ref
from .errors import UpmsError
from .objectstore import ObjectUnavailable


@dataclass(frozen=True)
class Term:
    text: str


@dataclass(frozen=True)
class Phrase:
    text: str


@dataclass(frozen=True)
class And:
    operands: tuple[Predicate, ...]


@dataclass(frozen=True)
class Or:
    operands: tuple[Predicate, ...]


@dataclass(frozen=True)
class Not:
    operand: Predicate


Predicate = Term | Phrase | Structural | And | Or | Not


@dataclass(frozen=True)
class Path:
    stream: str
    positions: tuple[frozenset[str], ...]


Paths = tuple[Path, ...]
Ranges = tuple[tuple[int, int], ...]


@dataclass(frozen=True)
class Atom:
    paths: Paths
    negated: bool
    applicable_rules: frozenset[str]


@dataclass(frozen=True)
class Formula:
    conjunction: bool
    operands: tuple[Formula | Atom, ...]
    partial_disjunction: bool = False


@dataclass(frozen=True)
class Plan:
    root: Formula | Atom
    language: str
    version: str = analyzer.VERSION
    representation: str = analyzer.ORIGINAL


def _paths(tokens, required):
    streams = {}
    for token in tokens:
        streams.setdefault(token.stream, []).append(token)
    for stream, tokens in streams.items():
        covered = set()
        positions = {}
        for token in tokens:
            covered.update(range(token.start, token.end))
            positions.setdefault(token.position, set()).add(token.text)
        # A word route that drops a script cannot turn a phrase into a shorter match.
        if required <= covered:
            yield Path(stream, tuple(frozenset(positions[pos]) for pos in sorted(positions)))


def compile_plan(predicate: Predicate, language: str, script: str | None = None) -> Plan:
    """Compile stream-specific alternatives and lower Boolean formulas to NNF."""
    def compile_(part, negated=False, strict=False):
        if isinstance(part, Not):
            return compile_(part.operand, not negated, strict=True)
        if isinstance(part, (And, Or)):
            if not part.operands:
                raise UpmsError("plan_invalid", reason="empty_boolean")
            partial = isinstance(part, Or) and not strict
            return Formula(isinstance(part, And) != negated,
                           tuple(compile_(p, negated, strict=not partial) for p in part.operands),
                           partial_disjunction=partial)
        if not isinstance(part, (Term, Phrase)):
            raise UpmsError("plan_invalid", reason="lexical_predicate")
        required = set(analyzer.lexical_offsets(part.text))
        by_rule = {rule: tuple(_paths(tokens, required)) for rule, tokens in
                   zip(("en", "zh", "fallback"), analyzer.query_analyses(part.text, "und"), strict=True)}
        modes = tuple(by_rule) if language.lower() == "und" else (analyzer.rule(language, script),)
        paths = tuple(dict.fromkeys(path for mode in modes for path in by_rule[mode]))
        if not paths and not required:
            raise UpmsError("plan_invalid", reason="no_lexical_terms")
        streams = {path.stream for path in paths}
        applicable = frozenset(rule for rule, forms in by_rule.items()
                               if any(form.stream in streams for form in forms))
        return Atom(paths, negated, applicable)

    return Plan(compile_(predicate), language)


@dataclass(frozen=True)
class Span:
    revision: str
    number: int
    position: int
    payload_ref: str
    start: int
    end: int
    language: str
    script: str | None
    confidence: float | None = None
    committed_at: datetime | None = None
    original_revision: str | None = None
    original_span: int | None = None
    source_classes: tuple[str, ...] | None = None
    generation: int = 0

    @property
    def ref(self) -> tuple[str, int]:
        return self.revision, self.number

    @property
    def representation(self) -> str:
        return analyzer.RENDERING if self.original_revision is not None else analyzer.ORIGINAL

    @property
    def citation(self) -> tuple[str, int]:
        return (self.original_revision, self.original_span) if self.original_revision is not None else self.ref


SURVIVING = """
 FROM canonical.span s
 JOIN canonical.record r USING (revision_id, tenant_id)
 JOIN canonical.event e USING (revision_id, tenant_id)
 LEFT JOIN canonical.rendering ren USING (revision_id, tenant_id)
 WHERE s.tenant_id = %s AND r.home_scope = %s AND s.commit_position BETWEEN %s AND %s
 AND NOT EXISTS (
   SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = s.tenant_id
   AND t.logical_or_revision_id IN (s.revision_id, r.logical_id))
 AND NOT EXISTS (SELECT 1 FROM canonical.inactive_revision inactive
                 WHERE inactive.tenant_id = s.tenant_id AND inactive.revision_id = s.revision_id)
 AND (ren.revision_id IS NULL OR NOT EXISTS (
   SELECT 1 FROM serving.rendering_retired retired
   WHERE retired.tenant_id = s.tenant_id AND retired.revision_id = s.revision_id
 ))
"""


def spans(conn, tenant: str, scope: str, first: int, last: int, *, confidence=False, revision=None, where="", bindings=(), limit=None) -> list[Span]:
    fields = ("s.revision_id, s.span_no, s.commit_position, e.payload_ref, s.byte_start,"
              " s.byte_end, s.language, s.script")
    if confidence:
        fields += ", s.language_confidence::float, s.committed_at"
    else:
        fields += ", NULL, NULL"
    fields += ", ren.of_revision, ren.of_span"
    if confidence:
        # An author rendering has one span whose classes are the record's union.
        fields += ", CASE WHEN ren.revision_id IS NULL THEN ARRAY[s.source_class] ELSE r.source_classes END"
    fields += ", s.analysis_generation"
    criterion = " AND s.revision_id = %s" if revision is not None else ""
    args = (tenant, scope, first, last, revision) if revision is not None else (tenant, scope, first, last)
    rows = conn.execute(
        "SELECT " + fields + SURVIVING + criterion + where
        + " ORDER BY s.commit_position, s.revision_id, s.span_no LIMIT %s", (*args, *bindings, limit))
    return [Span(*row[:-2], tuple(row[-2]), row[-1]) if confidence
            else Span(*row[:-1], generation=row[-1]) for row in rows]


@dataclass(frozen=True, repr=False)
class Lease:
    key: bytes
    deadline: float

    def use(self, clock: Callable[[], float], *, reason: str = "key") -> bytes:
        if len(self.key) != crypto.KEY_BYTES or clock() >= self.deadline:
            raise UpmsError("payload_unavailable", reason=reason)
        return self.key


def statement_milliseconds(deadline: float, clock: Callable[[], float]) -> int:
    return int((deadline - clock()) * 1000)


@contextmanager
def statement_deadline(conn, deadline: float, clock: Callable[[], float]):
    """Bound SQL during a lease and restore the connection's timeout and snapshot."""
    try:
        # A disposable savepoint (or transaction on an autocommit connection) also
        # recovers the connection after PostgreSQL cancels a statement.
        with conn.transaction(force_rollback=True):
            remaining_ms = statement_milliseconds(deadline, clock)
            if remaining_ms < 1:
                raise UpmsError("payload_unavailable", reason="key_deadline")
            conn.execute(
                "SELECT set_config('statement_timeout',"
                " (CASE WHEN setting::int = 0 THEN %s ELSE least(setting::int, %s) END)::text, true)"
                " FROM pg_settings WHERE name = 'statement_timeout'",
                (remaining_ms, remaining_ms))
            if clock() >= deadline:
                raise UpmsError("payload_unavailable", reason="key_deadline")
            yield
    except QueryCanceled:
        raise UpmsError("payload_unavailable", reason="key_statement_timeout") from None


def payload(store, tenant: str, ref: str, lease: Lease, clock) -> bytes:
    try:
        unit, digest, _ = parse_payload_ref(ref)
        sealed = store.get(unit, digest)
        text = crypto.open_sealed(lease.use(clock), tenant, unit, "payload", sealed)
        lease.use(clock)
        return text
    except (InvalidTag, ValueError, ObjectUnavailable):
        raise UpmsError("payload_unavailable", reason="payload_integrity") from None
    except OSError:
        raise UpmsError("payload_unavailable", reason="payload_io") from None


def analyze_span(span: Span, text: bytes):
    return analyzer.analyze(text[span.start:span.end].decode("utf-8"), span.language, span.script)
