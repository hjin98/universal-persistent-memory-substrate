"""Lexical predicates and the canonical span input of E1 (D2 §§3–4)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from cryptography.exceptions import InvalidTag

from . import analyzer, crypto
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


Predicate = Term | Phrase | And | Or | Not
Paths = tuple[tuple[frozenset[str], ...], ...]
Ranges = tuple[tuple[int, int], ...]


@dataclass(frozen=True)
class Atom:
    paths: Paths
    negated: bool


@dataclass(frozen=True)
class Formula:
    conjunction: bool
    operands: tuple[Formula | Atom, ...]


@dataclass(frozen=True)
class Plan:
    root: Formula | Atom
    language: str
    version: str = analyzer.VERSION
    representation: str = analyzer.ORIGINAL


def compile_plan(predicate: Predicate, language: str, script: str | None = None) -> Plan:
    """Compile text to position alternatives, and lower Boolean formulas to NNF."""
    def compile_(part, negated=False):
        if isinstance(part, Not):
            return compile_(part.operand, not negated)
        if isinstance(part, (And, Or)):
            if not part.operands:
                raise UpmsError("plan_invalid", reason="empty_boolean")
            return Formula(isinstance(part, And) != negated,
                           tuple(compile_(p, negated) for p in part.operands))
        if not isinstance(part, (Term, Phrase)):
            raise UpmsError("plan_invalid", reason="lexical_predicate")
        paths = []
        required = set(analyzer.lexical_offsets(part.text))
        for analysis in analyzer.query_analyses(part.text, language, script):
            streams = {}
            for token in analysis:
                streams.setdefault(token.stream, []).append(token)
            for tokens in streams.values():
                covered = set()
                positions = {}
                for token in tokens:
                    covered.update(range(token.start, token.end))
                    positions.setdefault(token.position, set()).add(token.text)
                # A word route that drops a script cannot turn a phrase into a shorter match.
                if not required <= covered:
                    continue
                path = tuple(frozenset(positions[pos]) for pos in sorted(positions))
                if path not in paths:
                    paths.append(path)
        if not paths:
            raise UpmsError("plan_invalid", reason="no_lexical_terms")
        return Atom(tuple(paths), negated)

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

    @property
    def ref(self) -> tuple[str, int]:
        return self.revision, self.number


SURVIVING = """
 FROM canonical.span s
 JOIN canonical.record r USING (revision_id, tenant_id)
 JOIN canonical.event e USING (revision_id, tenant_id)
 WHERE s.tenant_id = %s AND r.home_scope = %s AND s.commit_position BETWEEN %s AND %s
 AND NOT EXISTS (
   SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = s.tenant_id
   AND t.logical_or_revision_id IN (s.revision_id, r.logical_id))
"""


def spans(conn, tenant: str, scope: str, first: int, last: int, *, confidence=False) -> list[Span]:
    fields = ("s.revision_id, s.span_no, s.commit_position, e.payload_ref, s.byte_start,"
              " s.byte_end, s.language, s.script")
    if confidence:
        fields += ", s.language_confidence::float"
    return [Span(*row) for row in conn.execute(
        "SELECT " + fields + SURVIVING + " ORDER BY s.commit_position, s.revision_id, s.span_no",
        (tenant, scope, first, last))]


@dataclass(frozen=True, repr=False)
class Lease:
    key: bytes
    deadline: float

    def use(self, clock: Callable[[], float]) -> bytes:
        if len(self.key) != crypto.KEY_BYTES or clock() >= self.deadline:
            raise UpmsError("payload_unavailable", reason="key")
        return self.key


def payload(store, tenant: str, ref: str, lease: Lease, clock) -> bytes:
    try:
        unit, digest, _ = parse_payload_ref(ref)
        sealed = store.get(unit, digest)
        text = crypto.open_sealed(lease.use(clock), tenant, unit, "payload", sealed)
        lease.use(clock)
        return text
    except (InvalidTag, ValueError, ObjectUnavailable):
        raise UpmsError("payload_unavailable", reason="payload_integrity") from None


def analyze_span(span: Span, text: bytes):
    return analyzer.analyze(text[span.start:span.end].decode("utf-8"), span.language, span.script)
