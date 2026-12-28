"""Lexical predicates and the canonical span input of E1 (D2 §§3–4)."""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass, replace
from datetime import datetime
from functools import partial
from typing import Callable

from cryptography.exceptions import InvalidTag
from psycopg.errors import QueryCanceled

from . import analyzer, borders, checkpoint, crypto
from .eq import Structural
from .capture import parse_payload_ref
from .crypto import LeaseEnded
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
    fragments: frozenset[str] = frozenset()    # the kinds of span where a missing match proves nothing
    bare: Atom | None = None                   # the atom without its outer punctuation and spaces, if it has any
    han: bool = False                          # it has Han
    spelling: str = ""

    def on(self, kind: str | None) -> Atom:
        """The atom as a span of this kind is asked for it: a corrected traditional one ignores outer punctuation
        and spaces (D4 §12.3), and so does one of the Chinese rule for an atom with Han (§9.1): the underscore is
        punctuation that the analyzer keeps as a word."""
        return self.bare if self.bare is not None and (kind == "Hant" or self.han and kind == "zh") else self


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
    def atom(text, negated):
        required = set(analyzer.lexical_offsets(text))
        by_rule = {rule: tuple(_paths(tokens, required)) for rule, tokens in
                   zip(analyzer.RULES, analyzer.query_analyses(text, "und"), strict=True)}
        paths = tuple(dict.fromkeys(path for rule in analyzer.query_rules(language, script) for path in by_rule[rule]))
        streams = {path.stream for path in paths}
        applicable = frozenset(rule for rule, forms in by_rule.items()
                               if any(form.stream in streams for form in forms))
        return Atom(paths, negated, applicable, analyzer.fragments(text),
                    han=analyzer._HAN.search(analyzer.core(text)) is not None, spelling=borders.spelling(text))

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
        found = atom(part.text, negated)
        if not found.paths and not set(analyzer.lexical_offsets(part.text)):
            raise UpmsError("plan_invalid", reason="no_lexical_terms")
        core = analyzer.core(part.text)
        bare = atom(core, negated) if core else found
        return found if bare == found else replace(found, bare=bare)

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
    corrected: bool = False
    checkpoint: bool = False

    @property
    def kind(self) -> str | None:
        """Which Chinese fragments can be missed here: those of the Chinese rule, or of the fallback on a
        corrected traditional span (D4 §§9.1, 12.3)."""
        rule = analyzer.rule(self.language, self.script)
        if rule == "fallback" and self.corrected and self.script == "Hant":
            return "Hant"
        return "zh" if rule == "zh" else None

    @property
    def ref(self) -> tuple[str, int]:
        return self.revision, self.number

    @property
    def representation(self) -> str:
        return analyzer.RENDERING if self.original_revision is not None else analyzer.ORIGINAL

    @property
    def citation(self) -> tuple[str, int]:
        return (self.original_revision, self.original_span) if self.original_revision is not None else self.ref


# Whether the owner corrected the language of span ``s``. A copy that an older version made for a redaction lacks the
# mark: the corrections of its origins, which outlive their texts, tell it. An origin whose number is lost with its
# spans counts as corrected if any span of it was, so that no absence is claimed (D4 §12.3; F-B40-04).
CORRECTED = """(s.language_corrected OR s.script = 'Hant' AND s.origin_ref IS NOT NULL AND EXISTS (
 WITH RECURSIVE origin(revision, span) AS (
   SELECT split_part(s.origin_ref, ':', 1), split_part(s.origin_ref, ':', 2)
   UNION
   SELECT a.parent_ref, split_part(p.origin_ref, ':', 2)
   FROM origin o JOIN canonical.ancestry_edge a ON a.child_revision = o.revision AND a.edge_kind = 'redaction_of'
   LEFT JOIN canonical.open_span p ON p.revision_id = o.revision AND p.span_no::text = o.span)
 SELECT 1 FROM origin o JOIN canonical.control c ON c.tenant_id = s.tenant_id
   AND c.target_refs @> to_jsonb(o.revision) AND c.commit_position < s.commit_position
 WHERE c.language_tag IS NOT NULL AND (o.span IS NULL OR c.language_tag->>'span' = o.span)))"""

_LIVE_SPANS = """
 FROM canonical.open_span s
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
SURVIVING = _LIVE_SPANS + " AND " + checkpoint.retrieval_span()


def spans(conn, tenant: str, scope: str, first: int, last: int, *, confidence=False, revision=None, where="", bindings=(), order="",
          limit=None) -> list[Span]:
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
    if confidence:
        fields += ", " + CORRECTED      # for a search; the worker's role may not read it and needs no such rule
    fields += f", s.checkpoint_part IS NOT DISTINCT FROM '{checkpoint.RETAINED}'"
    criterion = " AND s.revision_id = %s" if revision is not None else ""
    args = (tenant, scope, first, last, revision) if revision is not None else (tenant, scope, first, last)
    rows = conn.execute(
        "SELECT " + fields + SURVIVING + criterion + where
        + f" ORDER BY {order} s.commit_position, s.revision_id, s.span_no LIMIT %s", (*args, *bindings, limit))
    return [Span(*row[:-4], tuple(row[-4]), *row[-3:]) if confidence
            else Span(*row[:-2], generation=row[-2], checkpoint=row[-1]) for row in rows]


@dataclass(frozen=True, repr=False)
class Lease:
    key: bytes
    deadline: float

    def use(self, clock: Callable[[], float]) -> bytes:
        """The key's bytes for one use, which follows at once: a later use asks again. A copy that the work took since
        can have shortened its time."""
        crypto.check()
        if len(self.key) != crypto.KEY_BYTES:
            raise UpmsError("payload_unavailable", reason="key")
        if clock() >= self.deadline:
            raise LeaseEnded("key_deadline")
        return self.key


def open_copy(lease, clock, tenant, unit, purpose, sealed, make=bytes, *, step=None):
    """Open and consume one copy under the snapshot's removal check and the key's deadline."""
    if step is not None:
        lease, make = partial(step, lease), partial(step, make)
    crypto.check_read(unit)
    held, copy, made = lease(), None, None
    try:
        crypto.check_read(unit)
        try:
            copy = crypto.open_sealed(held.use(clock), tenant, unit, purpose, sealed)
        except LeaseEnded:
            raise
        except Exception:  # noqa: BLE001: what does not open is unavailable, never guessed
            held.use(clock)                     # and one whose time ended is not judged (D4 §15)
            raise UpmsError("payload_unavailable", reason="integrity") from None
        held.use(clock)
        deadline = held.deadline
        held = None
        crypto.check_read(unit)
        made = make(copy)
        crypto.check_read(unit)
        if clock() >= deadline:
            raise LeaseEnded("key_deadline")
        return made
    finally:
        held = copy = made = None


def statement_timeout(error):
    # SQLSTATE 57014 also covers explicit cancellation. Unknown diagnostics,
    # including an unrecognized server language, give no evidence of expiry.
    return error.diag.message_primary == "canceling statement due to statement timeout"


def statement_milliseconds(deadline: float, clock: Callable[[], float]) -> int:
    return int(max(0, deadline - clock()) * 1000)


@contextmanager
def statement_deadline(conn, deadline: float, clock: Callable[[], float]):
    """Bound SQL during a lease and restore the connection's timeout and snapshot."""
    with conn.transaction(force_rollback=True):
        remaining_ms = statement_milliseconds(deadline, clock)
        if remaining_ms < 1:
            raise LeaseEnded("key_deadline")
        # Read the old value once, before the local setting changes. Walking
        # pg_settings here would charge every small lookup for the full catalog.
        prior, _ = conn.execute(
            "WITH caller AS MATERIALIZED (SELECT (extract(epoch FROM"
            " current_setting('statement_timeout')::interval) * 1000)::int AS ms)"
            " SELECT ms, set_config('statement_timeout',"
            " (CASE WHEN ms = 0 THEN %s ELSE least(ms, %s) END)::text, true) FROM caller",
            (remaining_ms, remaining_ms)).fetchone()
        if clock() >= deadline:
            raise LeaseEnded("key_deadline")
        try:
            yield
        except QueryCanceled as error:
            # Decide before savepoint cleanup. Equal limits belong to the caller.
            if (prior and prior <= remaining_ms or not statement_timeout(error)
                    or statement_milliseconds(deadline, clock) >= 1):
                raise
            raise LeaseEnded("key_deadline") from None


def payload(store, tenant: str, ref: str, lease: Lease | Callable[[], Lease], clock) -> bytes:
    """``upmsd`` gives a function for ``lease``: it unwraps the key once the file is read, so that no key
    waits for a disk (D4 §9.6; F-B17-01). A worker holds a lease, and its watchdog ends it in time."""
    return open_payload(fetch(store, ref), tenant, ref, lease, clock)


@contextmanager
def _typed():
    try:
        yield
    except (InvalidTag, ValueError, ObjectUnavailable):
        raise UpmsError("payload_unavailable", reason="payload_integrity") from None
    except OSError:
        raise UpmsError("payload_unavailable", reason="payload_io") from None


def fetch(store, ref: str) -> bytes:
    """The sealed text. Whoever needs more than one file fetches them all before the first key (F-B19-02)."""
    with _typed():
        unit, digest, _ = parse_payload_ref(ref)
        return store.get(unit, digest)


def open_payload(sealed: bytes, tenant: str, ref: str, lease: Lease | Callable[[], Lease], clock) -> bytes:
    with _typed():
        if callable(lease):
            lease = lease()
        unit, _, _ = parse_payload_ref(ref)
        try:
            return crypto.open_sealed(lease.use(clock), tenant, unit, "payload", sealed)
        finally:
            lease.use(clock)                    # a late text is not used, nor judged (D4 §15)


def analyze_span(span: Span, text: bytes, step=analyzer.no_step, place: analyzer.Place | None = None):
    """The span's tokens, one at a time: those of a long span do not fit in memory together. With
    ``place``, those of the part that begins there."""
    start = span.start + (place.byte if place is not None else 0)
    return analyzer.tokens(text[start:span.end].decode("utf-8"), span.language, span.script, step, place)
