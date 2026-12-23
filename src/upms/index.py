"""E1 segment format and internal, snapshot-pinned lexical execution (D4 §§9.2–9.6)."""
from __future__ import annotations

import hashlib
import hmac
import json
from collections import defaultdict
from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
from typing import Callable

import psycopg
from cryptography.exceptions import InvalidTag

from . import analyzer, authz, canonical, crypto, lexical, rendering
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
    tier: str = "E1"
    span_ranges: dict | None = None
    rebuild_cut: int | None = None
    scan: list | None = None
    continuation: list | None = None
    span_count: int | None = None
    analysis_generations: dict | None = None
    windowed_renderings: bool = True

    def associated_data(self, part: str) -> str:
        return f"{self.tier.lower()}/{self.scope}/{self.first}/{self.last}/{self.key_version}/{self.version}/{part}"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def key_check(key: bytes, tenant: str, scope: str, version: int, tier: str = "E1") -> bytes:
    return hmac.digest(key, f"upms/{tier}/key-check\0".encode() + canonical.dumps([tenant, scope, version]), "sha256")


def _content_key(key: bytes, tier: str) -> bytes:
    return hmac.digest(key, f"upms/{tier}/segment-encryption\0".encode(), "sha256")


def encode(tenant: str, segment: Segment, kind: str, key: bytes, value: object) -> bytes:
    return crypto.seal(_content_key(key, segment.tier), tenant, segment.identity, segment.associated_data(kind),
                       canonical.dumps({"format": FORMAT, "value": value}))


def decode(tenant: str, segment: Segment, kind: str, key: bytes, sealed: bytes):
    raw = crypto.open_sealed(_content_key(key, segment.tier), tenant, segment.identity, segment.associated_data(kind), sealed)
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
            term = analyzer.keyed_term(key, token.text, version=self.segment.version,
                                       representation=span.representation).hex()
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


def segments(conn, tenant, scope, tier, state, *, details=True):
    ranges = "span_ranges" if details else "NULL"
    return [Segment(*row) for row in conn.execute(
        "SELECT segment_id, scope_id, first_position, covered_watermark, index_key_version,"
        " coalesce(analyzer_version, extractor_version, embedding_version), summary_ref, stats_ref, tier,"
        f" {ranges}, rebuild_cut, scan, continuation, span_count,"
        f" {'analysis_generations' if details else 'NULL'}, windowed_renderings"
        " FROM canonical.segment WHERE tenant_id = %s AND scope_id = %s AND tier = %s AND state = %s"
        " ORDER BY first_position, covered_watermark, segment_id", (tenant, scope, tier, state))]


def published(conn, tenant, scope, tier="E1", *, details=True):
    return segments(conn, tenant, scope, tier, "published", details=details)


# The physical custody join includes the partially written span alongside fully covered ranges.
SEGMENT_REVISION_JOIN = """
r.tenant_id = s.tenant_id AND r.home_scope = s.scope_id
AND r.commit_position BETWEEN s.first_position AND s.covered_watermark
AND (s.span_ranges IS NULL OR s.span_ranges ? r.revision_id OR s.continuation->>0 = r.revision_id)
"""


def span_ranges(refs):
    ranges = {}
    for revision, number in sorted(set(refs)):
        group = ranges.setdefault(revision, [])
        if group and group[-1][1] == number:
            group[-1][1] += 1
        else:
            group.append([number, number + 1])
    return ranges


def covers_ref(segment, ref):
    revision, ordinal = ref
    return segment.span_ranges is None or any(lo <= ordinal < hi for lo, hi in segment.span_ranges.get(revision, ()))


def analysis_generations(spans):
    """Sparse generation map. A pre-generation segment declared generation zero."""
    result = {}
    for span in spans:
        if span.generation:
            result.setdefault(span.revision, {})[str(span.number)] = span.generation
    return result or None


def current_analysis(segment, span):
    if segment.tier == "A":
        return span.original_revision is None or segment.windowed_renderings
    return (segment.analysis_generations or {}).get(span.revision, {}).get(str(span.number), 0) == span.generation


def coverage(spans, segments, version=None, *, include_incompatible=False, first_owner=True):
    """Covered population by segment and the remaining population in input order.

    The physical position range remains the envelope and crypto binding.
    Pre-migration segments retain their original coverage declaration. The first
    compatible segment in catalog order owns each span unless all copies are requested.
    """
    population = {span.ref: span for span in spans}
    covered, assigned = {}, set()
    for segment in sorted(segments, key=lambda part: (part.first, part.last, part.identity)):
        compatible = version is None or segment.version == version
        if not compatible and not include_incompatible:
            continue
        ranges = segment.span_ranges
        if ranges is None:
            rows = [span for span in population.values() if segment.first <= span.position <= segment.last]
        else:
            rows = [population[ref] for revision, runs in ranges.items() for start, end in runs
                    for number in range(start, end) if (ref := (revision, number)) in population]
        rows = [span for span in rows if current_analysis(segment, span)]
        if compatible:
            if first_owner:
                rows = [span for span in rows if span.ref not in assigned]
            assigned.update(span.ref for span in rows)
        covered[segment.identity] = sorted(rows, key=lambda span: (span.position, span.ref))
    return covered, [span for ref, span in population.items() if ref not in assigned]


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
    pending: frozenset[tuple[str, int]] = frozenset()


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
    pruning_incident: bool = False
    pruned_segments: set[str] = field(default_factory=set)
    pruning_disabled: bool = False
    unevaluated_spans: dict[tuple[str, int], str] = field(default_factory=dict)
    delta_age_seconds: float = 0.0
    cadence_target_missed: bool = False
    route_matches: dict[tuple[str, int], list[dict]] = field(default_factory=dict)
    rendering: Execution | None = None
    evaluated: set[tuple[str, int]] = field(default_factory=set)
    satisfied: set[tuple[str, int]] = field(default_factory=set)

    @property
    def absence(self) -> bool:
        return (not self.matches and not self.satisfied and self.unavailable is None and not self.pruning_disabled
                and not self.unevaluated_spans and self.delta.status == "evaluated"
                and all(p.status in ("evaluated", "pruned") for p in self.segments.values())
                and (self.rendering is None or self.rendering.absence))


@dataclass
class TermStatistics:
    """BM25 inputs counted over a caller's eligible spans (reading R11-1)."""
    documents: int = 0
    length_total: int = 0                     # UTF-8 bytes of the counted spans
    df: dict[str, int] = field(default_factory=dict)
    tf: dict[tuple[str, int], dict[str, int]] = field(default_factory=dict)
    uncounted: int = 0
    stopped: str | None = None

    def merge(self, other: TermStatistics) -> None:
        self.documents += other.documents
        self.length_total += other.length_total
        self.uncounted += other.uncounted
        self.stopped = self.stopped or other.stopped
        for token, n in other.df.items():
            self.df[token] = self.df.get(token, 0) + n
        self.tf.update(other.tf)


def positive_atoms(node) -> list[tuple[tuple[str, tuple[frozenset[str], ...]], ...]]:
    """Each non-negated atom as one query unit for ranking: its paths, each ``(stream, positions)``
    with each position the set of its forms (folded form, stem). Ranking scores a unit by its best
    path: a word path sums its positions' best forms, an n-gram path counts its best n-gram, so no
    word counts twice (R11-1, R4-5, R5-4)."""
    if isinstance(node, lexical.Atom):
        return [] if node.negated else [tuple((path.stream, tuple(path.positions)) for path in node.paths)]
    return [unit for child in node.operands for unit in positive_atoms(child)]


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


def _canonical_entries(tokens, start):
    entries = defaultdict(lambda: defaultdict(list))
    for token in tokens:
        entries[token.stream][token.position].append(
            (token.text, token.advance, start + token.start, start + token.end))
    return entries


def pruned_matches(segments, spans, matches) -> bool:
    """A verified match in a pruned segment refutes its physical coverage claim."""
    if not matches:
        return False
    return any(coverage((span for span in spans if span.ref in matches), segments)[0].values())


def original_fact(span, ranges):
    return {"via": "original", "representation": analyzer.ORIGINAL, "revision": span.revision,
            "span": span.ref, "match_ranges": ranges, "assessments": []}


def rendering_fact_without_ranges(span):
    return {"via": "rendering_insertion", "representation": analyzer.RENDERING, "revision": span.revision,
            "span": span.citation, "match_ranges": (), "modality": "interpretation",
            "act_state": "unconfirmed", "assessments": [], "span_classes": span.source_classes}


class Snapshot:
    """One repeatable-read transaction fixes canonical spans, E1 descriptors and bodies.

    `scope` is mandatory. The caller can further restrict the span references to its
    authorized population. Payload/key loss after the cut becomes unevaluated coverage.
    """
    def __init__(self, conn, tenant: str, scope: str, population: set[tuple[str, int]] | None = None,
                 *, caller: authz.Caller | None = None, stop: Callable | None = None):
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
        self.caller = caller
        self.ready = conn.execute(
            "SELECT key_version, key_check FROM serving.e1_ready WHERE tenant_id = %s AND scope_id = %s",
            (tenant, scope)).fetchone()
        self.segments = published(conn, tenant, scope)
        spans = lexical.spans(conn, tenant, scope, 1, self.position, confidence=True)
        # ``stop`` bounds fixing eligibility itself (a search's work budget): what it did not
        # check stays out of the population, and ``stopped`` names why.
        self.stopped = None
        kept = []
        checked, readable = set(), set()
        for start in range(0, len(spans), 2048):
            if stop is not None and (reason := stop()) is not None:
                self.stopped = reason
                break
            batch = [s for s in spans[start:start + 2048] if population is None or s.ref in population]
            if caller is None:
                kept.extend(batch)
                continue
            fresh = {s.revision for s in batch} - checked
            readable.update(authz.readable_revisions(conn, caller, fresh))
            checked.update(fresh)
            if stop is not None and (reason := stop()) is not None:
                self.stopped = reason
                break
            kept.extend(s for s in batch if s.revision in readable)
        self.spans = tuple(kept)
        rendering_refs = {s.revision for s in self.spans if s.original_revision is not None}
        if rendering_refs:
            dependencies = {revision: (source, *links) for revision, source, links in conn.execute(
                "SELECT revision_id, of_revision, edit_link_refs FROM canonical.rendering"
                " WHERE tenant_id=%s AND revision_id=ANY(%s)", (tenant, list(rendering_refs)))}
            inactive = rendering.inactive(conn, tenant, rendering_refs |
                                          {ref for refs in dependencies.values() for ref in refs})
            self.spans = tuple(s for s in self.spans if s.original_revision is None or (
                s.revision in dependencies and not inactive.intersection((s.revision, *dependencies[s.revision]))
                and (population is None or s.citation in population or caller is not None)))

    def compile(self, predicate, language, script=None) -> lexical.Plan:
        """Containment uses an und query, independently of the stored span tags."""
        from . import e2

        language = "und" if self.contained else language
        if isinstance(predicate, str):
            predicate = lexical.Structural.parse(predicate)
        if e2.contains_structural(predicate):
            return e2.compile_plan(predicate, language, script)
        return lexical.compile_plan(predicate, language, script)

    def evaluate(self, plan: lexical.Plan, *, index_key: Callable, read: Callable, clock: Callable,
                 prune: bool = True, now: Callable = lambda: datetime.now(timezone.utc),
                 render_input: Callable | None = None, stop: Callable | None = None) -> Execution:
        """``stop(matched_refs)``, checked before each span is confirmed and each segment is opened,
        names a reason (a search's work budget or candidate cap) to stop with what was checked; the
        rest is reported unevaluated with that reason (D2 §7.4)."""
        options = dict(index_key=index_key, read=read, clock=clock, prune=prune, now=now, render_input=render_input,
                       stop=stop)
        original = tuple(s for s in self.spans if s.representation == analyzer.ORIGINAL)
        rendered = tuple(s for s in self.spans if s.representation == analyzer.RENDERING)
        if plan.representation == analyzer.RENDERING:
            out = self._evaluate(plan, rendered, **options)
            self._present_renderings(out, out, rendered)
            return out
        out = self._evaluate(plan, original, **options)
        if rendered:
            route = self._evaluate(replace(plan, representation=analyzer.RENDERING), rendered, **options)
            out.rendering = route
            out.matches.update(route.matches)
            out.route_matches.update(route.route_matches)
            out.evaluated.update(route.evaluated)
            out.satisfied.update(route.satisfied)
            self._present_renderings(out, route, rendered)
        return out

    @staticmethod
    def _present_renderings(out, route, rendered):
        for span in rendered:
            if span.ref in route.satisfied and span.ref not in route.matches and span.citation not in out.matches:
                out.matches[span.ref] = ()
                out.route_matches[span.ref] = [rendering_fact_without_ranges(span)]

    def _evaluate(self, plan, spans, *, index_key, read, clock, prune, now, render_input, stop=None):
        out = Execution(self.position, pruning_disabled=not prune)
        assigned, delta = coverage(spans, self.segments, plan.version, include_incompatible=True)
        unpublished_times = [span.committed_at for span in delta if span.committed_at is not None]
        if unpublished_times:
            out.delta_age_seconds = max(0.0, (now() - min(unpublished_times)).total_seconds())
        out.cadence_target_missed = (len(delta) > DELTA_SPAN_TARGET or out.delta_age_seconds > DELTA_AGE_TARGET)
        if spans:
            out.und_share = sum(s.language.lower() == "und" for s in spans) / len(spans)
            confidence = [s.confidence for s in spans if s.confidence is not None]
            if confidence:
                out.confidence_range = (min(confidence), max(confidence))
        out.degraded = {s.ref: "degraded: n-gram only" for s in spans
                        if analyzer.rule(s.language, s.script) == "fallback"}
        if self.ready is None or not self.segments:
            return self._unavailable(out, spans, "e1_unbuilt")
        if self.contained and plan.language.lower() != "und":
            raise UpmsError("plan_invalid", reason="contained_query_language")
        if plan.version != analyzer.VERSION or plan.representation not in (analyzer.ORIGINAL, analyzer.RENDERING):
            return self._unavailable(out, spans, "unsupported_plan_version")

        applicable = _applicable_rules(plan.root)
        evaluable = _applicable_rules(plan.root, partial=True)
        out.unevaluated_spans = {s.ref: "atom_not_representable" for s in spans
                                 if analyzer.rule(s.language, s.script) not in applicable}
        active_lease = None

        def verify_key(fresh=False):
            nonlocal active_lease
            if fresh or active_lease is None or clock() >= active_lease.deadline:
                active_lease = None
                version, check = self.ready
                lease = (index_key(self.conn, self.scope, version, fresh=True) if fresh
                         else index_key(self.conn, self.scope, version))
                if not hmac.compare_digest(key_check(lease.use(clock), self.tenant, self.scope, version), check):
                    raise UpmsError("payload_unavailable", reason="index_key")
                active_lease = lease
            return active_lease

        def with_key_renewal(work):
            nonlocal active_lease
            try:
                return work(False), None
            except UpmsError as exc:
                reason = exc.fields.get("reason")
                expired = (reason in ("key", "index_key") and active_lease is not None
                           and clock() >= active_lease.deadline)
                if reason not in ("key_deadline", "key_statement_timeout") and not expired:
                    raise
            # Leave the failed stack and drop its lease before requesting fresh authorization.
            # A cached key with less than a millisecond left cannot protect a new SQL statement.
            active_lease = None
            halt = stop(out.matches) if stop is not None else None
            if halt is not None:
                return None, halt
            return work(True), None

        try:
            verify_key()
        except UpmsError:
            return self._unavailable(out, spans, "index_key")

        # Cache results, including evaluated nonmatches, only within this execution. No text or
        # decrypted postings are retained between evaluations.
        checked = {}

        def confirm(span, rule, fresh):
            if span.ref not in checked:
                lease = verify_key(fresh)
                with lexical.statement_deadline(self.conn, lease.deadline, clock):
                    payload = read(self.conn, span)
                answer = _span_exact(plan.root, _canonical_entries(lexical.analyze_span(span, payload), span.start),
                                     rule)
                satisfied = answer is not None
                route_match = None
                if answer and span.representation == analyzer.RENDERING:
                    if render_input is None:
                        raise UpmsError("payload_unavailable", reason="rendering_input")
                    with lexical.statement_deadline(self.conn, lease.deadline, clock):
                        insertions, original, source = render_input(self.conn, span)
                    # An inserted space or punctuation can leave the canonical phrase match intact.
                    tokens = analyzer.analyze(original, source.language, source.script)
                    source_rule = analyzer.rule(source.language, source.script)
                    copied = _span_exact(plan.root, _canonical_entries(tokens, source.start), source_rule) or ()
                    answer = tuple(hit for hit in answer if rendering.project(hit, insertions, source.start)
                                   not in copied) or None
                    if answer:
                        route_match = {
                            "via": "rendering_insertion", "representation": analyzer.RENDERING,
                            "revision": span.revision, "span": span.citation, "byte_range": (source.start, source.end),
                            "text": original, "rendered_text": payload[span.start:span.end].decode(),
                            "insertion_ranges": insertions, "match_ranges": answer,
                            "modality": "interpretation", "act_state": "unconfirmed", "assessments": [],
                            "span_classes": span.source_classes,
                        }
                elif answer == () and span.representation == analyzer.RENDERING:
                    answer = None
                lease.use(clock)
                if satisfied:
                    out.satisfied.add(span.ref)
                    out.unevaluated_spans.pop(span.ref, None)
                if satisfied or span.ref not in out.unevaluated_spans:
                    out.evaluated.add(span.ref)
                if route_match is not None:
                    out.route_matches[span.ref] = [route_match]
                checked[span.ref] = answer
            hit = checked[span.ref]
            if hit is not None:
                out.unevaluated_spans.pop(span.ref, None)
                out.matches[span.ref] = hit or ((span.start, span.end),)
                if span.representation == analyzer.ORIGINAL:
                    out.route_matches[span.ref] = [original_fact(span, out.matches[span.ref])]
                if span.language.lower() != plan.language.lower():
                    out.cross_language.add(span.ref)

        def scan(rows, reason=None):
            failed = False
            for span in rows:
                halt = stop(out.matches) if stop is not None else None
                if halt is not None:
                    return Part("unevaluated", len(rows), halt)
                rule = analyzer.rule(span.language, span.script)
                if rule not in evaluable:
                    continue
                try:
                    _, halt = with_key_renewal(lambda fresh: confirm(span, rule, fresh))
                    if halt is not None:
                        return Part("unevaluated", len(rows), halt)
                except (UpmsError, UnicodeError):
                    failed = True
            return Part("unevaluated" if failed else "evaluated", len(rows),
                        "canonical_or_key_unavailable" if failed else reason)

        def select_candidates(segment, rows, fresh):
            nonlocal prune
            where = " FROM serving.e1_body WHERE tenant_id = %s AND scope_id = %s AND segment_id = %s"
            binding = (self.tenant, segment.scope, segment.identity)
            current = verify_key(fresh)
            lease = current
            if segment.key_version != self.ready[0]:
                with lexical.statement_deadline(self.conn, current.deadline, clock):
                    lease = (index_key(self.conn, self.scope, segment.key_version, fresh=True) if fresh
                             else index_key(self.conn, self.scope, segment.key_version))
            deadline = min(current.deadline, lease.deadline)
            with lexical.statement_deadline(self.conn, deadline, clock):
                stored = self.conn.execute("SELECT summary, statistics" + where, binding).fetchone()
            key = lease.use(clock)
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
                lease.use(clock, reason="index_key")
            except InvalidTag:
                if segment.key_version != self.ready[0]:
                    return Part("unevaluated", len(rows), "segment_key_or_integrity")
                return rows, "segment_integrity"
            except (TypeError, ValueError, UnicodeError):
                return rows, "segment_integrity"
            if not _possible(keyed, lambda paths: any(
                    all(options & dictionary for options in path.positions) for path in paths)):
                if pruned_matches((segment,), spans, out.satisfied):
                    out.pruning_incident = out.pruning_disabled = True
                    prune = False
                    return rows, "false_negative_prune"
                out.evaluated.update(s.ref for s in rows if s.ref not in out.unevaluated_spans)
                return Part("pruned", len(rows), "dictionary")
            try:
                with lexical.statement_deadline(self.conn, deadline, clock):
                    postings, = self.conn.execute("SELECT postings" + where, binding).fetchone()
                documents = _posting_entries(decode(self.tenant, segment, POSTINGS,
                                                     lease.use(clock, reason="index_key"), postings),
                                             terms.values())
                lease.use(clock, reason="index_key")
            except (InvalidTag, AttributeError, TypeError, ValueError, UnicodeError):
                return rows, "postings_integrity"
            candidates = []
            for s in rows:
                lease.use(clock, reason="index_key")
                if _possible(keyed, lambda paths: bool(_occurrences(paths, documents.get(s.ref, {})))):
                    candidates.append(s)
                elif s.ref not in out.unevaluated_spans:
                    out.evaluated.add(s.ref)
            lease.use(clock, reason="index_key")
            return candidates, None

        def evaluate_segment(segment, rows):
            halt = stop(out.matches) if stop is not None else None
            if halt is not None:
                return Part("unevaluated", len(rows), halt)
            if segment.version != plan.version:
                return scan(rows, "analyzer_version")
            if not prune:
                return scan(rows, "pruning_disabled")
            try:
                selection, halt = with_key_renewal(lambda fresh: select_candidates(segment, rows, fresh))
            except UpmsError as exc:
                return Part("unevaluated", len(rows), exc.fields.get("reason", "index_key"))
            if halt is not None:
                return Part("unevaluated", len(rows), halt)
            if isinstance(selection, Part):
                return selection
            candidates, reason = selection
            result = scan(candidates, reason)
            return Part(result.status, len(rows), result.reason)

        def with_coverage(part, rows):
            # A stop names its own reason; an unrepresentable span never hides it.
            reason = part.reason
            if reason not in ("work_budget", "candidate_cap") and any(s.ref in out.unevaluated_spans for s in rows):
                part = Part("unevaluated", len(rows), "atom_not_representable")
            if part.status == "unevaluated":
                return replace(part, pending=frozenset(s.ref for s in rows if s.ref not in out.evaluated))
            return part

        out.delta = with_coverage(scan(delta), delta)
        previously_pruned = {}
        for segment in self.segments:
            rows = assigned.get(segment.identity, ())
            if segment.version != plan.version:
                out.segments[segment.identity] = with_coverage(
                    Part(out.delta.status, len(rows), "analyzer_version"), rows)
                continue
            if not rows:
                # Nothing of the population is here: there is nothing to evaluate or prune.
                out.segments[segment.identity] = Part("evaluated", 0)
                continue
            part = evaluate_segment(segment, rows)
            if part.status == "pruned":
                previously_pruned[segment.identity] = rows
            out.segments[segment.identity] = with_coverage(part, rows)
        if out.pruning_incident:
            for identity, rows in previously_pruned.items():
                # The incident makes the earlier prune untrusted: its rows are undecided until the
                # rescan decides them, so a stop inside the rescan leaves them undecided (R5-3).
                out.evaluated.difference_update(s.ref for s in rows)
                out.segments[identity] = with_coverage(scan(rows, "pruning_disabled"), rows)
        else:
            out.pruned_segments.update(previously_pruned)
        return out

    def term_statistics(self, tokens, representation: str, wanted, *, index_key: Callable, read: Callable,
                        clock: Callable, stop: Callable | None = None) -> TermStatistics:
        """BM25 inputs over this snapshot's eligible spans only (reading R11-1).

        Document frequencies count only spans of the caller's population, so a record it may
        not read never moves the order of one it may. A span covered by a segment of the
        current analyzer version is counted from that segment's postings; any other span, the
        delta's included, from its canonical text. A span whose inputs cannot be read is
        counted in ``uncounted`` and contributes nothing."""
        stats = TermStatistics()
        tokens = frozenset(tokens)
        spans = [s for s in self.spans if s.representation == representation]
        usable = [g for g in self.segments if g.version == analyzer.VERSION]
        by_segment, canonical_rows = coverage(spans, usable)

        def document(span):
            stats.documents += 1
            stats.length_total += span.end - span.start

        def occurrence(ref, token, n):
            # Every frequency is counted for a span of the caller's population only.
            if n:
                frequencies = stats.tf.setdefault(ref, {})
                if token not in frequencies:
                    stats.df[token] = stats.df.get(token, 0) + 1
                frequencies[token] = frequencies.get(token, 0) + n

        segments = {g.identity: g for g in usable}
        for identity, rows in by_segment.items():
            if not rows:
                continue
            if stop is not None and stop(0) is not None:
                stats.uncounted += len(rows)
                stats.stopped = stop(0)
                continue
            segment = segments[identity]
            where = " FROM serving.e1_body WHERE tenant_id = %s AND scope_id = %s AND segment_id = %s"
            try:
                lease = index_key(self.conn, self.scope, segment.key_version)
                with lexical.statement_deadline(self.conn, lease.deadline, clock):
                    row = self.conn.execute("SELECT postings" + where,
                                            (self.tenant, segment.scope, segment.identity)).fetchone()
                key = lease.use(clock)
                keyed = {analyzer.keyed_term(key, token, version=analyzer.VERSION,
                                             representation=representation).hex(): token for token in tokens}
                postings = decode(self.tenant, segment, POSTINGS, key, row[0])
                lease.use(clock)
            except (UpmsError, InvalidTag, AttributeError, TypeError, ValueError, UnicodeError):
                stats.uncounted += len(rows)
                continue
            owned = {span.ref for span in rows}
            try:
                found = [((revision, no), token, sum(len(positions) for _, positions, *_ in lanes))
                         for term, token in keyed.items() for revision, no, lanes in postings.get(term, ())
                         if (revision, no) in owned]
            except (AttributeError, TypeError, ValueError):
                stats.uncounted += len(rows)
                continue
            for span in rows:
                document(span)
            for ref, token, n in found:
                occurrence(tuple(ref), token, n)
        for span in canonical_rows:
            if stop is not None and stop(0) is not None:
                stats.uncounted += 1
                stats.stopped = stop(0)
                continue
            try:
                payload = read(self.conn, span)
                found = {}
                for token in lexical.analyze_span(span, payload):
                    if token.text in tokens:
                        found[token.text] = found.get(token.text, 0) + 1
            except (UpmsError, UnicodeError):
                stats.uncounted += 1
                continue
            document(span)
            for token, n in found.items():
                occurrence(span.ref, token, n)
        stats.tf = {ref: frequencies for ref, frequencies in stats.tf.items() if ref in wanted}
        return stats

    def _unavailable(self, out: Execution, spans, reason: str) -> Execution:
        out.unavailable = reason
        assigned, delta = coverage(spans, self.segments, analyzer.VERSION)
        out.segments = {identity: Part("unevaluated", len(rows), reason) for identity, rows in assigned.items()}
        out.delta = Part("unevaluated", len(delta), reason)
        return out
