"""E1 segment format and internal, snapshot-pinned lexical execution (D4 §§9.2–9.6)."""
from __future__ import annotations

import hashlib
import hmac
import json
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Callable

import psycopg
from cryptography.exceptions import InvalidTag

from . import analyzer, canonical, crypto, lexical
from .errors import UpmsError

FORMAT = 1
DELTA_SPAN_TARGET = 10_000
DELTA_AGE_TARGET = 60.0
POSTINGS, SUMMARY, STATISTICS = "postings", "summary", "statistics"


@dataclass(frozen=True)
class Segment:
    identity: str
    scope: str
    first: int
    last: int
    key_version: int
    version: str
    summary_ref: str | None = None
    stats_ref: str | None = None

    def associated_data(self, part: str) -> str:
        return f"e1/{self.scope}/{self.first}/{self.last}/{self.key_version}/{self.version}/{part}"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def key_check(key: bytes, tenant: str, scope: str, version: int) -> bytes:
    return hmac.digest(key, b"upms/E1/key-check\0" + canonical.dumps([tenant, scope, version]), "sha256")


def _content_key(key: bytes) -> bytes:
    return hmac.digest(key, b"upms/E1/segment-encryption\0", "sha256")


def encode(tenant: str, segment: Segment, kind: str, key: bytes, value: object) -> bytes:
    return crypto.seal(_content_key(key), tenant, segment.identity, segment.associated_data(kind),
                       canonical.dumps({"format": FORMAT, "value": value}))


def decode(tenant: str, segment: Segment, kind: str, key: bytes, sealed: bytes):
    raw = crypto.open_sealed(_content_key(key), tenant, segment.identity, segment.associated_data(kind), sealed)
    body = json.loads(raw)
    if not isinstance(body, dict) or type(body.get("format")) is not int or body["format"] != FORMAT or "value" not in body:
        raise ValueError("unknown E1 format")
    return body["value"]


@dataclass
class Posting:
    positions: list[int] = field(default_factory=list)
    advances: list[int] = field(default_factory=list)
    offsets: list[list[int]] = field(default_factory=list)


class Builder:
    def __init__(self, segment: Segment):
        self.segment = segment
        self.postings: dict[str, dict[tuple[str, int], dict[str, Posting]]] = defaultdict(dict)
        self.span_count = 0

    def add(self, span: lexical.Span, tokens: tuple[analyzer.Token, ...], key: bytes) -> None:
        self.span_count += 1
        for token in tokens:
            term = analyzer.keyed_term(key, token.text, version=self.segment.version).hex()
            lanes = self.postings[term].setdefault(span.ref, {})
            posting = lanes.get(token.stream)
            if posting is None:
                posting = lanes[token.stream] = Posting()
            posting.positions.append(token.position)
            posting.advances.append(token.advance)
            posting.offsets.append([span.start + token.start, span.start + token.end])

    def seal(self, tenant: str, key: bytes) -> tuple[bytes, bytes, bytes]:
        postings = {
            term: [[revision, no, [[stream, p.positions, p.advances, p.offsets] for stream, p in lanes.items()]]
                   for (revision, no), lanes in documents.items()]
            for term, documents in self.postings.items()
        }
        return (
            encode(tenant, self.segment, POSTINGS, key, postings),
            encode(tenant, self.segment, SUMMARY, key, sorted(postings)),
            encode(tenant, self.segment, STATISTICS, key,
                   {"spans": self.span_count,
                    "document_frequencies": {term: len(documents) for term, documents in postings.items()}}),
        )


def published(conn, tenant: str, scope: str) -> list[Segment]:
    return [Segment(*row) for row in conn.execute(
        "SELECT segment_id, scope_id, first_position, covered_watermark, index_key_version,"
        " analyzer_version, summary_ref, stats_ref FROM canonical.segment"
        " WHERE tenant_id = %s AND scope_id = %s AND tier = 'E1' AND state = 'published'"
        " ORDER BY first_position, covered_watermark, segment_id", (tenant, scope))]


def body(conn, tenant: str, segment: Segment):
    return conn.execute(
        "SELECT postings, summary, statistics FROM serving.e1_body"
        " WHERE tenant_id = %s AND scope_id = %s AND segment_id = %s",
        (tenant, segment.scope, segment.identity)).fetchone()


@dataclass(frozen=True)
class Part:
    status: str
    spans: int
    reason: str | None = None


@dataclass
class Execution:
    position: int
    segments: dict[str, Part] = field(default_factory=dict)
    delta: Part = field(default_factory=lambda: Part("unevaluated", 0))
    matches: dict[tuple[str, int], lexical.Ranges] = field(default_factory=dict)
    degraded: dict[tuple[str, int], str] = field(default_factory=dict)
    cross_language: set[tuple[str, int]] = field(default_factory=set)
    und_share: float = 0.0
    confidence_range: tuple[float, float] | None = None
    unavailable: str | None = None
    gaps: Part | None = None
    pruning_incident: bool = False
    pruned_segments: set[str] = field(default_factory=set)
    pruning_disabled: bool = False
    unevaluated_spans: dict[tuple[str, int], str] = field(default_factory=dict)
    delta_age_seconds: float = 0.0
    cadence_target_missed: bool = False

    @property
    def absence(self) -> bool:
        return (not self.matches and self.unavailable is None and not self.pruning_disabled
                and not self.unevaluated_spans and self.delta.status == "evaluated"
                and self.gaps is None and all(p.status in ("evaluated", "pruned") for p in self.segments.values()))


def _possible(node, atom_possible) -> bool:
    """Unknown is represented as possible. A negated atom is always unknown."""
    if isinstance(node, lexical.Atom):
        return node.negated or atom_possible(node.paths)
    children = (_possible(child, atom_possible) for child in node.operands)
    return all(children) if node.conjunction else any(children)


def _occurrences(paths, entries) -> lexical.Ranges:
    """Follow positional edges exclusively within a single representation stream."""
    ranges = set()
    for path in paths:
        stream = entries.get(path.stream, {})
        pending = {(pos, None, None) for pos in stream}
        for alternatives in path.positions:
            pending = {(pos + step, lo if lo is not None else start, end)
                       for pos, lo, _ in pending
                       for token, step, start, end in stream.get(pos, ())
                       if token in alternatives}
            if not pending:
                break
        ranges.update((lo, hi) for _, lo, hi in pending)
    return tuple(sorted(ranges))


def _exact(node, entries) -> lexical.Ranges | None:
    if isinstance(node, lexical.Atom):
        hit = _occurrences(node.paths, entries)
        if node.negated:
            return None if hit else ()
        return hit or None
    answers = [_exact(child, entries) for child in node.operands]
    matched = [answer for answer in answers if answer is not None]
    if not matched or (node.conjunction and len(matched) != len(answers)):
        return None
    return tuple(sorted({interval for answer in matched for interval in answer}))


def _posting_entries(postings, terms):
    documents = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for term in terms:
        for revision, no, lanes in postings.get(term, ()):
            for stream, positions, advances, offsets in lanes:
                for pos, step, (start, end) in zip(positions, advances, offsets, strict=True):
                    documents[revision, no][stream][pos].append((term, step, start, end))
    return documents


def _tokens(node):
    if isinstance(node, lexical.Atom):
        return {term for path in node.paths for position in path.positions for term in position}
    return set().union(*map(_tokens, node.operands))


def _keyed(node, terms):
    if isinstance(node, lexical.Atom):
        return lexical.Atom(tuple(lexical.Path(path.stream, tuple(frozenset(terms[t] for t in position)
                                                                   for position in path.positions))
                                  for path in node.paths), node.negated, node.applicable_rules)
    return lexical.Formula(node.conjunction, tuple(_keyed(p, terms) for p in node.operands))


def _applicable_rules(node, *, partial=False) -> frozenset[str]:
    if isinstance(node, lexical.Atom):
        return node.applicable_rules
    if partial and node.partial_disjunction:
        return frozenset().union(*(_applicable_rules(child, partial=True) for child in node.operands))
    first, *others = (_applicable_rules(child) for child in node.operands)
    return first.intersection(*others)


def _span_exact(node, entries, rule) -> lexical.Ranges | None:
    if isinstance(node, lexical.Formula) and node.partial_disjunction:
        hits = [_span_exact(child, entries, rule) for child in node.operands]
        matched = [hit for hit in hits if hit is not None]
        return tuple(sorted({interval for hit in matched for interval in hit})) if matched else None
    if rule in _applicable_rules(node):
        return _exact(node, entries)
    return None


def pruned_matches(segments, spans, matches) -> bool:
    """A verified match in any pruned segment refutes its covering-summary premise."""
    if not matches:
        return False
    positions = [span.position for span in spans if span.ref in matches]
    return any(segment.first <= position <= segment.last for segment in segments for position in positions)


class Snapshot:
    """One repeatable-read transaction fixes canonical spans, E1 descriptors and bodies.

    `scope` is mandatory. The caller can further restrict the span references to its
    authorized population. Payload/key loss after the cut becomes unevaluated coverage.
    """
    def __init__(self, conn, tenant: str, scope: str, population: set[tuple[str, int]] | None = None):
        if (conn.isolation_level != psycopg.IsolationLevel.REPEATABLE_READ
                or not conn.read_only or conn.autocommit):
            raise ValueError("E1 needs a read-only repeatable-read transaction")
        self.conn, self.tenant, self.scope = conn, tenant, scope
        position = conn.execute("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                                (tenant,)).fetchone()
        scope_row = conn.execute("SELECT containment FROM canonical.scope WHERE tenant_id = %s AND scope_id = %s",
                                 (tenant, scope)).fetchone()
        if position is None or scope_row is None:
            raise UpmsError("not_found_or_unauthorized")
        self.position = position[0]
        self.contained = scope_row[0] is not None
        self.ready = conn.execute(
            "SELECT key_version, key_check FROM serving.e1_ready WHERE tenant_id = %s AND scope_id = %s",
            (tenant, scope)).fetchone()
        self.segments = published(conn, tenant, scope)
        self.spans = tuple(s for s in lexical.spans(conn, tenant, scope, 1, self.position, confidence=True)
                           if population is None or s.ref in population)

    def compile(self, predicate, language, script=None) -> lexical.Plan:
        """Containment uses an und query, independently of the stored span tags."""
        return lexical.compile_plan(predicate, "und" if self.contained else language, script)

    def evaluate(self, plan: lexical.Plan, *, index_key: Callable, read: Callable, clock: Callable,
                 prune: bool = True, now: Callable = lambda: datetime.now(timezone.utc)) -> Execution:
        out = Execution(self.position, pruning_disabled=not prune)
        lowest = min((s.last for s in self.segments), default=0)
        delta = [s for s in self.spans if s.position > lowest]
        unpublished_times = [span.committed_at for span in delta if span.committed_at is not None
                             and not any(seg.first <= span.position <= seg.last for seg in self.segments)]
        if unpublished_times:
            out.delta_age_seconds = max(0.0, (now() - min(unpublished_times)).total_seconds())
        out.cadence_target_missed = (len(delta) > DELTA_SPAN_TARGET or out.delta_age_seconds > DELTA_AGE_TARGET)
        if self.spans:
            out.und_share = sum(s.language.lower() == "und" for s in self.spans) / len(self.spans)
            confidence = [s.confidence for s in self.spans if s.confidence is not None]
            if confidence:
                out.confidence_range = (min(confidence), max(confidence))
        out.degraded = {s.ref: "degraded: n-gram only" for s in self.spans
                        if analyzer.rule(s.language, s.script) == "fallback"}
        if self.ready is None or not self.segments:
            return self._unavailable(out, "e1_unbuilt")
        if self.contained and plan.language.lower() != "und":
            raise UpmsError("plan_invalid", reason="contained_query_language")
        if plan.version != analyzer.VERSION or plan.representation != analyzer.ORIGINAL:
            return self._unavailable(out, "unsupported_plan_version")

        applicable = _applicable_rules(plan.root)
        evaluable = _applicable_rules(plan.root, partial=True)
        out.unevaluated_spans = {s.ref: "atom_not_representable" for s in self.spans
                                 if analyzer.rule(s.language, s.script) not in applicable}
        active_lease = None

        def verify_key():
            nonlocal active_lease
            if active_lease is None or clock() >= active_lease.deadline:
                active_lease = None
                version, check = self.ready
                lease = index_key(self.conn, self.scope, version)
                if not hmac.compare_digest(key_check(lease.use(clock), self.tenant, self.scope, version), check):
                    raise UpmsError("payload_unavailable", reason="index_key")
                active_lease = lease
            return active_lease

        try:
            verify_key()
        except UpmsError:
            return self._unavailable(out, "index_key")

        # Cache results, including evaluated nonmatches, only within this execution. No text or
        # decrypted postings are retained between evaluations.
        checked = {}

        def confirm(span, rule):
            if span.ref not in checked:
                lease = verify_key()
                entries = defaultdict(lambda: defaultdict(list))
                with lexical.statement_deadline(self.conn, lease.deadline, clock):
                    payload = read(self.conn, span)
                for t in lexical.analyze_span(span, payload):
                    entries[t.stream][t.position].append(
                        (t.text, t.advance, span.start + t.start, span.start + t.end))
                answer = _span_exact(plan.root, entries, rule)
                lease.use(clock)
                checked[span.ref] = answer
            hit = checked[span.ref]
            if hit is not None:
                out.unevaluated_spans.pop(span.ref, None)
                out.matches[span.ref] = hit or ((span.start, span.end),)
                if span.language.lower() != plan.language.lower():
                    out.cross_language.add(span.ref)

        def scan(rows, reason=None):
            failed = False
            for span in rows:
                rule = analyzer.rule(span.language, span.script)
                if rule not in evaluable:
                    continue
                try:
                    confirm(span, rule)
                except (UpmsError, UnicodeError):
                    failed = True
            return Part("unevaluated" if failed else "evaluated", len(rows),
                        "canonical_or_key_unavailable" if failed else reason)

        def select_candidates(segment, rows):
            nonlocal prune
            where = " FROM serving.e1_body WHERE tenant_id = %s AND scope_id = %s AND segment_id = %s"
            binding = (self.tenant, segment.scope, segment.identity)
            try:
                current = verify_key()
                lease = current
                if segment.key_version != self.ready[0]:
                    with lexical.statement_deadline(self.conn, current.deadline, clock):
                        lease = index_key(self.conn, self.scope, segment.key_version)
                deadline = min(current.deadline, lease.deadline)
                with lexical.statement_deadline(self.conn, deadline, clock):
                    stored = self.conn.execute("SELECT summary, statistics" + where, binding).fetchone()
                key = lease.use(clock)
            except UpmsError as exc:
                return Part("unevaluated", len(rows), exc.fields.get("reason", "index_key"))
            if stored is None:
                return rows, "body_missing"
            summary, stats = stored
            try:
                if (summary is None or stats is None or digest(summary) != segment.summary_ref
                        or digest(stats) != segment.stats_ref):
                    raise ValueError("summary or statistics checksum")
                dictionary = set(decode(self.tenant, segment, SUMMARY, key, summary))
                decode(self.tenant, segment, STATISTICS, key, stats)
                terms = {t: analyzer.keyed_term(key, t, version=plan.version,
                                               representation=plan.representation).hex() for t in _tokens(plan.root)}
                keyed = _keyed(plan.root, terms)
                lease.use(clock)
            except InvalidTag:
                if segment.key_version != self.ready[0]:
                    return Part("unevaluated", len(rows), "segment_key_or_integrity")
                return rows, "segment_integrity"
            except (TypeError, ValueError, UnicodeError):
                return rows, "segment_integrity"
            except UpmsError:
                return Part("unevaluated", len(rows), "index_key")
            if not _possible(keyed, lambda paths: any(
                    all(options & dictionary for options in path.positions) for path in paths)):
                if pruned_matches((segment,), rows, out.matches):
                    out.pruning_incident = out.pruning_disabled = True
                    prune = False
                    return rows, "false_negative_prune"
                return Part("pruned", len(rows), "dictionary")
            try:
                with lexical.statement_deadline(self.conn, deadline, clock):
                    postings, = self.conn.execute("SELECT postings" + where, binding).fetchone()
                documents = _posting_entries(decode(self.tenant, segment, POSTINGS, lease.use(clock), postings),
                                             terms.values())
                lease.use(clock)
            except (InvalidTag, AttributeError, TypeError, ValueError, UnicodeError):
                return rows, "postings_integrity"
            except UpmsError:
                return Part("unevaluated", len(rows), "index_key")
            candidates = []
            try:
                for s in rows:
                    lease.use(clock)
                    if _possible(keyed, lambda paths: bool(_occurrences(paths, documents.get(s.ref, {})))):
                        candidates.append(s)
                lease.use(clock)
            except UpmsError:
                return Part("unevaluated", len(rows), "index_key")
            return candidates, None

        def evaluate_segment(segment, rows):
            if segment.version != plan.version:
                return scan(rows, "analyzer_version")
            if not prune:
                return scan(rows, "pruning_disabled")
            selection = select_candidates(segment, rows)
            if isinstance(selection, Part):
                return selection
            candidates, reason = selection
            result = scan(candidates, reason)
            return Part(result.status, len(rows), result.reason)

        def with_coverage(part, rows):
            if any(s.ref in out.unevaluated_spans for s in rows):
                return Part("unevaluated", len(rows), "atom_not_representable")
            return part

        out.delta = with_coverage(scan(delta), delta)
        assigned = set()
        previously_pruned = {}
        for segment in self.segments:
            rows = [s for s in self.spans if segment.first <= s.position <= segment.last]
            assigned.update(s.ref for s in rows)
            part = evaluate_segment(segment, rows)
            if part.status == "pruned":
                previously_pruned[segment.identity] = rows
            out.segments[segment.identity] = with_coverage(part, rows)
        if out.pruning_incident:
            for identity, rows in previously_pruned.items():
                out.segments[identity] = with_coverage(scan(rows, "pruning_disabled"), rows)
        else:
            out.pruned_segments.update(previously_pruned)
        missing = [s for s in self.spans if s.position <= lowest and s.ref not in assigned]
        if missing:
            out.gaps = Part("unevaluated", len(missing), "uncovered_range")
        return out

    def _unavailable(self, out: Execution, reason: str) -> Execution:
        out.unavailable = reason
        out.segments = {s.identity: Part("unevaluated", sum(s.first <= p.position <= s.last for p in self.spans),
                                         reason) for s in self.segments}
        low = min((s.last for s in self.segments), default=0)
        out.delta = Part("unevaluated", sum(s.position > low for s in self.spans), reason)
        return out
