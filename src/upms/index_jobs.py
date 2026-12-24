"""The upmsd side of E1 jobs. The committer owns the catalog and attempt records."""
from __future__ import annotations

import hashlib
import os
from contextlib import nullcontext
from datetime import datetime
from dataclasses import asdict, dataclass, replace

import psycopg
from cryptography.exceptions import InvalidTag
from psycopg.types.json import Jsonb

from . import analyzer, authz, canonical, crypto, e2, embedding, eq, index, lexical, rendering, similarity
from .errors import UpmsError
from .ids import new_id
from .segment_cache import DEFAULT_BYTES, SegmentCache

APPEND, MERGE, REBUILD = "append", "merge", "rebuild"
MODES = (APPEND, MERGE, REBUILD)
VERSIONS = {"E1": analyzer.VERSION, "E2": eq.VERSION, "A": embedding.SERVED.identity}
VERSION_FIELD = {"E1": "analyzer_version", "E2": "extractor_version", "A": "embedding_version"}
BATCH_SPANS = 256
FIELD_PAGE_BYTES = 1 << 20
REBUILD_QUEUE_LIMIT = 32  # optional explicit jobs; canonical span backlog stays in the delta
RETRY_REASONS = frozenset({"key", "key_deadline", "key_statement_timeout", "payload_integrity", "payload_io",
                           "embedding_dependency", "embedding_segment", "embedding_segment_full",
                           "embedding_inference", "extraction_input", "rendering_input", "rendering_integrity",
                           "index_input"})


@dataclass
class Job:
    segment: index.Segment
    prior: tuple[str, ...]
    manifest: str
    owner: str
    classes: list[str]
    tags: list[str]
    units: frozenset[str]
    barrier: int
    mode: str
    started_at: datetime
    requests: tuple[str, ...]
    selected: tuple[tuple[str, int], ...] = ()
    excluded: tuple[str, ...] = ()
    carry: tuple[index.Segment, ...] = ()
    order: tuple[tuple[int, str, int], ...] = ()
    building: tuple[str, ...] = ()
    resume: dict | None = None
    retiring: tuple[index.Segment, ...] = ()

    def descriptor(self) -> dict:
        s = self.segment
        return {"identity": s.identity, "scope": s.scope, "first": s.first, "last": s.last,
                "key_version": s.key_version, "version": s.version, "span_ranges": s.span_ranges, "scan": self.resume,
                "analysis_generations": s.analysis_generations, "windowed_renderings": s.windowed_renderings,
                **({"tier": s.tier} if s.tier != "E1" else {})}


@dataclass(frozen=True)
class Verification:
    outcome: str
    execution: index.Execution | e2.ExactExecution
    expected: dict


def _complete_lexical(route):
    return (route.unavailable is None and not route.unevaluated_spans
            and route.delta.status == "evaluated"
            and all(part.status in ("evaluated", "pruned") for part in route.segments.values())
            and (route.rendering is None or _complete_lexical(route.rendering)))


def worker_lock(tenant, scope, tier):
    name = f"upms/{tier.lower()}/worker/{tenant}/{scope}"
    return int.from_bytes(hashlib.sha256(name.encode()).digest()[:8], "big", signed=True)


def table(tier, part):
    prefix = {"E1": "e1", "E2": "e2", "A": "a"}[tier]
    return f"serving.{prefix}_{part}"


def _ready(conn, tenant, scope, tier):
    return conn.execute(f"SELECT key_version FROM {table(tier, 'ready')} WHERE tenant_id = %s AND scope_id = %s",
                        (tenant, scope)).fetchone()


def _pending(conn, tenant, scope, tier):
    return tuple(row[0] for row in conn.execute(
        f"SELECT request_id FROM {table(tier, 'rebuild')} WHERE tenant_id = %s AND scope_id = %s"
        " AND completed_at IS NULL ORDER BY requested_at, request_id", (tenant, scope)))


def _key_row(conn, tenant, kind, subject, version=None):
    if version is None:
        criterion, args = "state = 'live' AND NOT rotation_target", ()
    else:
        criterion, args = "key_version = %s AND state IN ('live', 'retired')", (version,)
    return conn.execute(
        "SELECT key_id, key_version, wrapped_key, scope_key_ref FROM canonical.key_inventory"
        " WHERE tenant_id = %s AND key_kind = %s AND subject_ref = %s AND " + criterion,
        (tenant, kind, subject, *args)).fetchone()


def ensure_scope_index_key(txn, scope):
    existing = _key_row(txn.conn, txn.tenant_id, "scope_index", scope)
    if existing is not None:
        return existing
    return _new_scope_key(txn, scope, "scope_index")


def _new_scope_key(txn, scope, kind, *, target=False):
    key_id = new_id()
    version = txn.conn.execute(
        "SELECT coalesce(max(key_version), 0) + 1 FROM canonical.key_inventory"
        " WHERE tenant_id = %s AND key_kind = %s AND subject_ref = %s",
        (txn.tenant_id, kind, scope)).fetchone()[0]
    wrapper = txn._committer.scope_key_ref(txn.conn, scope)
    try:
        wrapped = txn._committer.kms.wrap(
            wrapper, os.urandom(crypto.KEY_BYTES), crypto.wrap_context(txn.tenant_id, key_id, version, scope))
    except (crypto.KmsUnavailable, crypto.ScopeKeyAbsent):
        raise UpmsError("payload_unavailable", reason="kms") from None
    txn.insert("key_inventory", {"key_id": key_id, "key_version": version, "key_kind": kind,
                                 "subject_ref": scope, "wrapped_key": wrapped, "scope_key_ref": wrapper,
                                 "copies": [{"wrapper": "kms", "identity": wrapper}], "state": "live",
                                 "rotation_target": target})
    return key_id, version, wrapped, wrapper

def _rotation(conn, tenant, scope):
    return conn.execute(
        """SELECT r.key_version,
         r.e1_done AND r.e1_epoch=e.barrier_epoch AND EXISTS (SELECT 1 FROM canonical.segment s JOIN serving.e1_body b USING (tenant_id,segment_id)
          WHERE s.tenant_id=r.tenant_id AND s.scope_id=r.scope_id AND s.tier='E1'
          AND s.state='building' AND s.index_key_version=r.key_version),
         r.e2_done AND r.e2_epoch=e.barrier_epoch AND EXISTS (SELECT 1 FROM canonical.segment s JOIN serving.e2_body b USING (tenant_id,segment_id)
          WHERE s.tenant_id=r.tenant_id AND s.scope_id=r.scope_id AND s.tier='E2'
          AND s.state='building' AND s.index_key_version=r.key_version)
         FROM canonical.index_rotation r JOIN canonical.epoch e USING (tenant_id,scope_id)
         WHERE r.tenant_id=%s AND r.scope_id=%s AND NOT r.published""", (tenant, scope)).fetchone()


class IndexJobs:
    def __init__(self, committer, store, *, model_directory=None, hook=None, served=embedding.SERVED,
                 batch_spans=BATCH_SPANS, body_cap=None, segment_cache_bytes=DEFAULT_BYTES):
        self.committer, self.store, self.tenant = committer, store, committer.tenant_id
        # The embedding version the instance's retrieval configuration serves (D4 §9.7 item 6):
        # scheduling, building and coverage all follow it (F-I11A-01).
        self.served = served
        if batch_spans < 1 or (body_cap is not None and not 1 < body_cap <= similarity.MAX_BODY_BYTES):
            raise ValueError("invalid index batch limits")
        self.batch_spans, self.body_cap = batch_spans, body_cap
        self.clock = committer.key_cache.clock
        if committer.segment_cache is None:
            committer.segment_cache = SegmentCache(self.clock, segment_cache_bytes)
        self.segment_cache = committer.segment_cache
        self.model_directory = model_directory
        self.hook = hook

    def _lease(self, row, subject, *, cache=False, fresh=False) -> lexical.Lease:
        if row is None:
            raise UpmsError("payload_unavailable", reason="key")
        identity, version, wrapped, wrapper = row
        try:
            key, at = self.committer.unwrap_with_time(identity, version, subject, wrapped, wrapper, cache=cache, fresh=fresh)
        except (crypto.ScopeKeyAbsent, InvalidTag, ValueError):
            raise UpmsError("payload_unavailable", reason="key") from None
        return lexical.Lease(key, crypto.KeyCache.expires_at(at))

    def refresh_segments(self):
        """Refresh recently used resident A bodies through a fresh KMS authorization."""
        due = {}
        for identity, scope, stamp, at in self.segment_cache.due():
            due.setdefault(scope, {})[identity] = (stamp, at)
        if not due:
            return 0
        refreshed = 0
        with self._snapshot() as conn:
            for scope, candidates in due.items():
                if embedding.policy(conn, self.tenant, scope) is None:
                    continue
                epoch = self._epoch(conn, scope)
                for segment in index.published(conn, self.tenant, scope, "A"):
                    pending = candidates.get(segment.identity)
                    if pending is None or segment.version != self.served.identity:
                        continue
                    stamp, _ = pending
                    if similarity.body_stamp(conn, self.tenant, segment) != stamp:
                        continue
                    try:
                        copy = similarity.decrypt_copy(conn, self, segment, stamp)
                        refreshed += self.segment_cache.put(segment.identity, copy, epoch, replaces=pending)
                    except UpmsError:
                        # A denied or late refresh gives no new lease to the resident copy.
                        continue
        return refreshed

    def index_key(self, conn, scope, version, *, fresh=False) -> lexical.Lease:
        row = _key_row(conn, self.tenant, "scope_index", scope, version)
        lease = self._lease(row, scope, cache=True, fresh=fresh)
        if not fresh and lexical.statement_milliseconds(lease.deadline, self.clock) < 1:
            # A cached key with less than a whole millisecond cannot protect SQL.
            del lease
            return self._lease(row, scope, cache=True, fresh=True)
        return lease

    def segment_key(self, conn, segment, *, fresh=False, cache=True):
        return self._lease(_key_row(conn, self.tenant, "segment", segment.identity),
                           segment.identity, cache=cache, fresh=fresh)

    def new_segment_key_id(self, txn, scope):
        identity = new_id()
        wrapper = self.committer.scope_key_ref(txn.conn, scope)
        try:
            wrapped = self.committer.kms.wrap(
                wrapper, os.urandom(crypto.KEY_BYTES), crypto.wrap_context(self.tenant, identity, 1, identity))
        except (crypto.KmsUnavailable, crypto.ScopeKeyAbsent):
            raise UpmsError("payload_unavailable", reason="kms") from None
        txn.insert("key_inventory", {"key_id": identity, "key_version": 1, "key_kind": "segment",
                                     "subject_ref": identity, "wrapped_key": wrapped, "scope_key_ref": wrapper,
                                     "copies": [{"wrapper": "kms", "identity": wrapper}], "state": "live"})
        return identity

    @staticmethod
    def retire_segment_keys(txn, identities):
        txn.conn.execute(
            "UPDATE canonical.key_inventory SET state = 'retired', unused_position = %s"
            " WHERE tenant_id = %s AND key_kind = 'segment' AND subject_ref = ANY(%s) AND state = 'live'",
            (txn.position, txn.tenant_id, list(identities)))

    def retire_abandoned_a(self, txn, scope, *, keep=None):
        txn.conn.execute(
            "UPDATE canonical.key_inventory k SET state = 'retired', unused_position = %s"
            " FROM canonical.record r JOIN canonical.processing p USING (tenant_id, revision_id)"
            " WHERE k.tenant_id = %s AND k.key_kind = 'segment' AND k.state = 'live'"
            " AND k.tenant_id = r.tenant_id AND k.subject_ref = r.revision_id AND r.home_scope = %s"
            " AND k.subject_ref IS DISTINCT FROM %s AND p.processing_kind = 'embedding'"
            " AND NOT EXISTS (SELECT 1 FROM canonical.segment s WHERE s.tenant_id = k.tenant_id"
            " AND s.segment_id = k.subject_ref AND s.state IN ('building', 'published'))",
            (txn.position, self.tenant, scope, keep))

    def read(self, conn, span) -> bytes:
        lease = self.unit_key(conn, span.revision)
        return lexical.payload(self.store, self.tenant, span.payload_ref, lease, self.clock)

    def unit_key(self, conn, revision):
        return self._lease(_key_row(conn, self.tenant, "unit_data", revision), revision)

    def read_edits(self, conn, span):
        lease = self._lease(_key_row(conn, self.tenant, "unit_data", span.revision), span.revision)
        with lexical.statement_deadline(conn, lease.deadline, self.clock):
            row = conn.execute(
                "SELECT sealed FROM canonical.rendering WHERE tenant_id = %s AND revision_id = %s",
                (self.tenant, span.revision)).fetchone()
        if row is None:
            raise UpmsError("payload_unavailable", reason="rendering_input")
        try:
            edits = rendering.open_field(lease.use(self.clock), self.tenant,
                                         span.revision, "rendering", row[0])["edits"]
            lease.use(self.clock)
            return edits
        except (InvalidTag, ValueError, TypeError, KeyError):
            raise UpmsError("payload_unavailable", reason="rendering_integrity") from None

    def render_input(self, conn, span):
        insertions = tuple(rendering.insertion_ranges(self.read_edits(conn, span)))
        original = self.source_span(conn, span)
        payload = self.read(conn, original)
        return insertions, payload[original.start:original.end].decode(), original

    def source_span(self, conn, span):
        row = conn.execute(
            "SELECT s.commit_position, e.payload_ref, s.byte_start, s.byte_end, s.language, s.script"
            " FROM canonical.span s JOIN canonical.event e USING (tenant_id, revision_id)"
            " WHERE s.tenant_id = %s AND (s.revision_id, s.span_no) = (%s, %s)",
            (self.tenant, *span.citation)).fetchone()
        if row is None:
            raise UpmsError("payload_unavailable", reason="rendering_input")
        return lexical.Span(*span.citation, *row)

    def evaluate(self, snapshot: index.Snapshot, plan: lexical.Plan | e2.ExactPlan, *, stop=None
                 ) -> index.Execution | e2.ExactExecution:
        """Internal entry point for retrieval once it has fixed its eligible population. ``stop``
        is the search's checkpoint (its work budget and candidate cap, D2 §7.4)."""
        if snapshot.tenant != self.tenant:
            raise UpmsError("not_found_or_unauthorized")
        if isinstance(plan, e2.ExactPlan):
            return e2.evaluate(snapshot, plan, self, stop=stop)
        with psycopg.connect(self.committer.conninfo, autocommit=True) as c:
            stopped = c.execute("SELECT 1 FROM canonical.e1_pruning_incident WHERE tenant_id = %s",
                                (self.tenant,)).fetchone() is not None
        execution = snapshot.evaluate(plan, index_key=self.index_key, read=self.read, clock=self.clock,
                                      prune=not stopped, render_input=self.render_input, stop=stop)
        self._record_prune_conflict(execution, snapshot, execution.satisfied)
        return execution

    def verify_against_reference(self, snapshot, predicate, language, script=None) -> Verification:
        """Verify the pinned execution and contain a reference-proven false prune before returning."""
        from . import index_reference

        execution = self.evaluate(snapshot, snapshot.compile(predicate, language, script))
        language = "und" if snapshot.contained else language

        def read(span):
            return self.read(snapshot.conn, span)

        def edits(span):
            return self.read_edits(snapshot.conn, span)

        def source_of(span):
            return self.source_span(snapshot.conn, span)

        if isinstance(execution, e2.ExactExecution):
            first_spans = {s.revision: s.number for s in reversed(snapshot.spans)}
            expected = index_reference.exact(
                predicate, language, snapshot.spans, read, edits=edits, script=script, source_of=source_of,
                fields=lambda s: self._reference_fields(snapshot, s, s.number == first_spans[s.revision]),
            )
            if (execution.unevaluated_spans or not all(map(_complete_lexical, execution.e1))
                    or any(route.unavailable is not None or any(part.status != "evaluated"
                           for part in route.parts.values()) for route in execution.e2.values())):
                return Verification("incomplete", execution, expected)
            actual = {}
            for ref, facts in execution.matches.items():
                actual[ref] = set()
                for fact in facts:
                    if "kind" in fact:
                        actual[ref].add((fact["kind"], fact["value"], fact["match_range"]))
                    else:
                        actual[ref].update(("lexical", None, hit) for hit in fact["match_ranges"])
            return Verification("agreement" if actual == expected else "mismatch", execution, expected)
        expected = index_reference.match(predicate, language, snapshot.spans, read, script=script, edits=edits,
                                         source_of=source_of)
        if execution.pruning_incident:
            return Verification("pruning_omission", execution, expected)
        raw_matches = index_reference.match(predicate, language, snapshot.spans, read, script=script, raw_truth=True)
        disagreed = raw_matches.keys() - execution.satisfied
        if self._record_prune_conflict(execution, snapshot, disagreed):
            return Verification("pruning_omission", execution, expected)
        if not _complete_lexical(execution):
            return Verification("incomplete", execution, expected)
        return Verification("agreement" if execution.matches == expected else "mismatch", execution, expected)

    def _reference_fields(self, snapshot, span, first):
        conn = snapshot.conn
        tags, = conn.execute("SELECT restriction_tags FROM canonical.record"
                             " WHERE tenant_id = %s AND revision_id = %s", (self.tenant, span.revision)).fetchone()
        yield from (("tag", tag) for tag in tags)
        if not first:
            return
        lease = self.unit_key(conn, span.revision)
        with lexical.statement_deadline(conn, lease.deadline, self.clock):
            for no, kind, ref, sealed in conn.execute(
                    "SELECT declaration_no, declaration_kind, referent_ref, sealed FROM canonical.declaration"
                    " WHERE tenant_id = %s AND revision_id = %s", (self.tenant, span.revision)):
                if kind == "index_term":
                    value = rendering.open_field(lease.use(self.clock), self.tenant, span.revision,
                                                 f"declaration:{no}", sealed)["term"]
                    if isinstance(value, str) and value:
                        yield "declared", value
                elif kind == "referent" and (snapshot.caller is None or authz.readable(conn, snapshot.caller, ref)):
                    yield "referent", ref
            lease.use(self.clock)

    def _record_prune_conflict(self, execution, snapshot, known_matches) -> bool:
        routes = [(execution, analyzer.ORIGINAL)]
        if execution.rendering is not None:
            routes.append((execution.rendering, analyzer.RENDERING))
        if not any(route.pruning_incident or index.pruned_matches(
                (segment for segment in snapshot.segments if segment.identity in route.pruned_segments),
                (span for span in snapshot.spans if span.representation == representation), known_matches)
                   for route, representation in routes):
            return False
        self.stop_pruning()
        execution.pruning_incident = execution.pruning_disabled = True
        return True

    def stop_pruning(self) -> None:
        """Record a verified false-negative prune, without content, and stop using E1 dictionaries."""
        def mark(txn):
            txn.conn.execute("INSERT INTO canonical.e1_pruning_incident (tenant_id, commit_position, committed_at)"
                             " VALUES (%s,%s,%s) ON CONFLICT DO NOTHING",
                             (self.tenant, txn.position, txn.committed_at))

        self.committer.internal(mark)

    def _ensure_key(self, txn, scope) -> int:
        return ensure_scope_index_key(txn, scope)[1]

    def _population(self, conn, scope, tier, program):
        spans = lexical.spans(conn, self.tenant, scope, 1, 2**63 - 1, confidence=True)
        if tier == "A" and program == embedding.VERSIONS[1].identity:
            spans = [span for span in spans if span.original_revision is None]
        return spans

    def _missing(self, conn, scope, tier, program, used, barrier, *, cut=2**63 - 1, retry=True,
                 exclude=(), persistent=False, limit=1, seek=True):
        # Seek through the ordered prefix at this barrier. Revisit its recorded
        # failures by primary key, independently of the new arrival scan.
        floor = max((tuple(part.scan[1:]) for part in used if seek and part.scan and part.scan[0] == barrier),
                    default=(0, "", -1))
        base = """ AND NOT EXISTS (
            SELECT 1 FROM canonical.segment p WHERE p.segment_id = ANY(%s)
            AND s.commit_position BETWEEN p.first_position AND p.covered_watermark
            AND (p.span_ranges IS NULL OR EXISTS (
                SELECT 1 FROM jsonb_array_elements(coalesce(p.span_ranges->s.revision_id, '[]')) run
                WHERE s.span_no >= (run->>0)::int AND s.span_no < (run->>1)::int))
            AND (p.tier = 'A' OR s.analysis_generation =
                 coalesce((p.analysis_generations->s.revision_id->>s.span_no::text)::int, 0))
            AND (p.tier <> 'A' OR ren.revision_id IS NULL OR p.windowed_renderings))"""
        args = ([part.identity for part in used],)
        if tier == "A" and program == embedding.VERSIONS[1].identity:
            base += " AND ren.revision_id IS NULL"
        if exclude:
            base += " AND (s.revision_id,s.span_no) NOT IN (SELECT * FROM unnest(%s::text[],%s::integer[]))"
            args += tuple(map(list, zip(*exclude)))
        failures = (" FROM serving.index_retry w WHERE w.tenant_id = %s AND w.scope_id = %s"
                    " AND w.tier = %s AND w.program = %s")
        failure_args = (self.tenant, scope, tier, program)
        delayed = (" AND NOT EXISTS (SELECT 1" + failures + " AND w.revision_id = s.revision_id"
                   " AND w.span_no = s.span_no AND w.retry_at > statement_timestamp())") if retry else ""
        if persistent:
            delayed = (" AND NOT EXISTS (SELECT 1" + failures + " AND (w.revision_id,w.span_no) ="
                       " (s.revision_id,s.span_no) AND w.attempts >= 2 AND w.isolated)")
        extra = failure_args if retry or persistent else ()
        # Only a segment touching the seek point can cover a tail candidate.
        possible = [part.identity for part in used if part.last >= floor[0]]
        tail = lexical.spans(conn, self.tenant, scope, max(1, floor[0]), cut, confidence=True, limit=limit,
                             where=" AND (s.commit_position,s.revision_id,s.span_no) > (%s,%s,%s)"
                             + base + delayed, bindings=(*floor, possible, *args[1:], *extra))
        if not floor[0]:
            return tail
        if not conn.execute("SELECT 1" + failures + " LIMIT 1", failure_args).fetchone():
            return tail
        due = " AND w.retry_at <= statement_timestamp()" if retry else ""
        if persistent:
            due = " AND (w.attempts < 2 OR NOT w.isolated)"
        holes = lexical.spans(conn, self.tenant, scope, 1, min(cut, floor[0]), confidence=True, limit=limit,
                              where=" AND (s.revision_id,s.span_no) IN (SELECT w.revision_id,w.span_no"
                              + failures + due + ") AND (s.commit_position,s.revision_id,s.span_no) <= (%s,%s,%s)"
                              + base, bindings=(*failure_args, *floor, *args))
        return (holes + tail)[:limit]

    def _rebuild_missing(self, conn, scope, tier, program, used, barrier, **options):
        # An append can clear a retry behind the rebuild's seek point. Use the
        # seek point to find work, but prove exhaustion from the staged ranges.
        return (self._missing(conn, scope, tier, program, used, barrier, **options)
                or self._missing(conn, scope, tier, program, used, barrier, seek=False, **options))

    def _catalog(self, conn, scope, tier, program, *, details=True):
        published = index.published(conn, self.tenant, scope, tier, details=details)
        compatible = [seg for seg in published if seg.version == program]
        if tier == "A":
            return compatible, compatible, 1
        key = _key_row(conn, self.tenant, "scope_index", scope)
        live = key[1] if key is not None else None
        ready = _ready(conn, self.tenant, scope, tier)
        key_version = ready[0] if ready is not None else live
        serving = [seg for seg in compatible if seg.key_version == key_version]
        return published, serving, live

    def _published_ids(self, conn, scope, tier, program):
        version = " AND embedding_version=%s" if tier == "A" else ""
        args = (self.tenant, scope, tier, program) if version else (self.tenant, scope, tier)
        return tuple(identity for identity, in conn.execute(
            "SELECT segment_id FROM canonical.segment"
            " WHERE tenant_id=%s AND scope_id=%s AND tier=%s AND state='published'"
            + version + " ORDER BY first_position,covered_watermark,segment_id", args))

    def _merge_pair(self, conn, serving, *, force=False, planning=False):
        if len(serving) < (2 if force else 16):
            return ()
        sample = serving[0]
        tier = sample.tier
        cooling = set(conn.execute(
            "SELECT revision_id,span_no FROM serving.index_retry WHERE tenant_id=%s AND scope_id=%s"
            " AND tier=%s AND program=%s AND retry_at > statement_timestamp()",
            (self.tenant, sample.scope, tier, sample.version))) if not planning else set()
        counts = {seg.identity: seg.span_count for seg in serving
                  if seg.span_count is not None and not seg.continuation and not any(
                      index.covers_ref(seg, ref) for ref in cooling)}
        pairs = [(left, right) for left, right in zip(serving, serving[1:])
                 if counts.get(left.identity, self.batch_spans + 1) +
                    counts.get(right.identity, self.batch_spans + 1) <= self.batch_spans]
        if not pairs or tier != "A":
            return pairs[0] if pairs else ()
        sizes = dict(conn.execute(
            "SELECT segment_id, octet_length(postings) FROM serving.a_body WHERE tenant_id = %s"
            " AND segment_id = ANY(%s)", (self.tenant, list({seg.identity for pair in pairs for seg in pair}))))
        return next(((left, right) for left, right in pairs if left.identity in sizes and right.identity in sizes
                     and sizes[left.identity] + sizes[right.identity] - 1 <= self.cap), ())

    @property
    def cap(self):
        return self.body_cap or similarity.MAX_BODY_BYTES

    def _backed_stage(self, conn, parts, *, exclude=()):
        lost = similarity.stream_closure(parts, similarity.unbacked_parts(conn, self.tenant, parts) | set(exclude))
        return [part for part in parts if part.identity not in lost]

    def _work(self, conn, scope, tier, program):
        published, serving, live = self._catalog(conn, scope, tier, program, details=False)
        barrier = self._epoch(conn, scope)
        waiting = self._missing(conn, scope, tier, program, serving, barrier)
        requests = _pending(conn, self.tenant, scope, tier)
        building = index.segments(conn, self.tenant, scope, tier, "building")
        if tier == "A":
            shadow = {v.identity for v in embedding.VERSIONS.values()} - {program}
            building = [seg for seg in building if seg.version not in shadow]
        relation = table(tier, "body")
        # The catalog above already resolved the segment IDs. Probe only
        # the bodies and, for A, their key custody instead of joining it again.
        if tier == "A":
            damaged = bool(similarity.unbacked_parts(conn, self.tenant, serving))
        else:
            damaged = bool(serving) and conn.execute(
                f"SELECT count(*) FROM {relation} b WHERE b.tenant_id=%s AND b.segment_id=ANY(%s)"
                " AND b.summary IS NOT NULL AND b.statistics IS NOT NULL",
                (self.tenant, [s.identity for s in serving])).fetchone()[0] != len(serving)
        incompatible = not serving and (published or tier == "A" and index.published(conn, self.tenant, scope, tier))
        rotation = _rotation(conn, self.tenant, scope) if tier != "A" else None
        work = [(APPEND, waiting)] if waiting and not incompatible and (not rotation or serving) and not (
            tier == "A" and damaged) else []
        if rotation:
            live = rotation[0]
            if rotation[1 if tier == "E1" else 2]:
                return work
        replacing = rotation or requests or building or damaged or incompatible or any(s.key_version != live for s in serving)
        if replacing:
            building = [seg for seg in building if seg.version == program and seg.key_version == live
                        and (not rotation or not seg.scan or seg.scan[0] == barrier)]
            if tier == "A":
                building = self._backed_stage(conn, building)
            cut = self._cut(building, published, live)
            next_span = self._rebuild_missing(conn, scope, tier, program, building, barrier, cut=cut)
            if next_span or not self._rebuild_missing(conn, scope, tier, program, building, barrier,
                                                      cut=cut, retry=False):
                work.append((REBUILD, next_span if not serving else []))
        elif self._merge_pair(conn, serving, planning=True):
            work.append((MERGE, []))
        return work

    def schedule(self, *, tier="E1", ranked=False, conn=None):
        source = nullcontext(conn) if conn is not None else psycopg.connect(self.committer.conninfo, autocommit=True)
        jobs = []
        with source as c:
            for scope, in c.execute("SELECT scope_id FROM canonical.scope WHERE tenant_id = %s", (self.tenant,)):
                a = tier == "A"
                if a and (not self.model_directory or embedding.policy(c, self.tenant, scope) is None):
                    continue
                program = self.served.identity if a else VERSIONS[tier]
                for mode, waiting in self._work(c, scope, tier, program):
                    job = {"scope": scope, "mode": mode, **({"tier": tier} if tier != "E1" else {}),
                           **({"embedding_version": self.served.number} if a else {})}
                    if ranked:
                        job.update(oldest=waiting[0].committed_at if waiting else None,
                                   pending_spans=len(waiting), requested=mode == REBUILD)
                    jobs.append(job)
        return jobs

    def unprocessed_spans(self, conn, tier):
        program = self.served.identity if tier == "A" else VERSIONS[tier]
        pending = 0
        for scope, in conn.execute("SELECT scope_id FROM canonical.scope WHERE tenant_id = %s", (self.tenant,)):
            spans = self._population(conn, scope, tier, program)
            _, served, _ = self._catalog(conn, scope, tier, program)
            _, delta = index.coverage(spans, served)
            if tier != "A":
                pending += len(delta)
                continue
            missing = {s.ref for s in delta}
            excluded = {ref for ref, in conn.execute(
                "SELECT revision_id FROM serving.a_unprocessed WHERE tenant_id = %s AND scope_id = %s"
                " AND embedding_version = %s", (self.tenant, scope, self.served.identity))}
            pending += sum(s.original_revision is None and (s.ref in missing or s.revision in excluded) for s in spans)
        return pending

    def rotate(self, scope, request_id):
        """Reserve one target key and durable rebuild intent for both exact tiers."""
        def start(txn):
            c = txn.conn
            self.committer.require_local(c, scope=scope)
            self.committer.check_open(scope)
            existing = c.execute(
                "SELECT key_version, published FROM canonical.index_rotation"
                " WHERE tenant_id=%s AND scope_id=%s AND request_id=%s",
                (self.tenant, scope, request_id)).fetchone()
            if existing is not None:
                return {"key_version": existing[0], "state": "published" if existing[1] else "pending"}
            if _rotation(c, self.tenant, scope):
                raise UpmsError("processing_deferred", reason="index_rotation_pending")
            ensure_scope_index_key(txn, scope)
            _, version, _, _ = _new_scope_key(txn, scope, "scope_index", target=True)
            txn.insert("index_rotation", {"scope_id": scope, "request_id": request_id, "key_version": version})
            for tier in ("E1", "E2"):
                self.discard_batch(txn, scope, tier)
                txn.conn.execute("UPDATE serving.index_retry SET attempts=0,retry_at='-infinity'"
                                 " WHERE tenant_id=%s AND scope_id=%s AND tier=%s", (self.tenant, scope, tier))
            return {"key_version": version, "state": "pending"}

        return self.committer.internal(start)

    def _publish_rotation(self, txn, scope, tier, version):
        from . import hub_storage
        from .coordination import rekey_scope

        c = txn.conn
        column = tier.lower()
        c.execute(
            f"UPDATE canonical.index_rotation SET {column}_done=true, {column}_epoch=%s"
            " WHERE tenant_id=%s AND scope_id=%s AND key_version=%s AND NOT published",
            (self._epoch(c, scope), self.tenant, scope, version))
        _, e1, e2 = _rotation(c, self.tenant, scope)
        if not (e1 and e2):
            return "staged"
        lease = self.index_key(c, scope, version)
        rekey_scope(txn, scope, version, lease)
        hub_storage.rotate(txn, scope)
        for tier in ("E1", "E2"):
            previous = index.published(c, self.tenant, scope, tier, details=False)
            self.discard_pieces(txn, scope, tier, previous)
            c.execute(
                "UPDATE canonical.segment SET state='published' WHERE tenant_id=%s AND scope_id=%s"
                " AND tier=%s AND state='building' AND index_key_version=%s", (self.tenant, scope, tier, version))
            self._mark_ready(c, scope, tier, version, lease)
            c.execute(f"UPDATE {table(tier, 'rebuild')} SET completed_at=%s"
                      " WHERE tenant_id=%s AND scope_id=%s AND completed_at IS NULL",
                      (txn.committed_at, self.tenant, scope))
        c.execute("UPDATE canonical.key_inventory SET state='retired', unused_position=%s"
                  " WHERE tenant_id=%s AND subject_ref=%s AND key_kind='scope_index' AND state='live'"
                  " AND NOT rotation_target", (txn.position, self.tenant, scope))
        c.execute("UPDATE canonical.key_inventory SET rotation_target=false"
                  " WHERE tenant_id=%s AND subject_ref=%s AND key_kind='scope_index' AND key_version=%s",
                  (self.tenant, scope, version))
        c.execute("UPDATE canonical.index_rotation SET published=true"
                  " WHERE tenant_id=%s AND scope_id=%s AND key_version=%s", (self.tenant, scope, version))
        if self.hook is not None:
            self.hook("index_rotation.mid_publish")
        return "published"

    def _mark_ready(self, conn, scope, tier, version, lease):
        check = index.key_check(lease.use(self.clock), self.tenant, scope, version, tier)
        conn.execute(f"INSERT INTO {table(tier, 'ready')} (tenant_id, scope_id, key_version, key_check)"
                     " VALUES (%s,%s,%s,%s) ON CONFLICT (tenant_id, scope_id) DO UPDATE SET"
                     " key_version=excluded.key_version, key_check=excluded.key_check",
                     (self.tenant, scope, version, check))

    def pending_requests(self, conn):
        return sum(conn.execute(f"SELECT count(*) FROM {table(tier, 'rebuild')}"
                                " WHERE tenant_id = %s AND completed_at IS NULL", (self.tenant,)).fetchone()[0]
                   for tier in VERSIONS)

    def queue(self, scope, request_id, tier="E1") -> None:
        def enqueue(txn):
            c = txn.conn
            self.committer.require_local(c, scope=scope)
            queue = table(tier, "rebuild")
            if tier == "A" and (not self.model_directory or embedding.policy(c, self.tenant, scope) is None):
                raise UpmsError("processor_ineligible")
            if c.execute(f"SELECT 1 FROM {queue} WHERE request_id = %s AND tenant_id = %s AND scope_id = %s",
                         (request_id, self.tenant, scope)).fetchone():
                return
            if self.pending_requests(c) >= REBUILD_QUEUE_LIMIT:
                raise UpmsError("processing_deferred", reason="queue_saturated")
            c.execute(f"INSERT INTO {queue} (request_id, tenant_id, scope_id) VALUES (%s,%s,%s)"
                      " ON CONFLICT DO NOTHING", (request_id, self.tenant, scope))
            staged = index.segments(c, self.tenant, scope, tier, "building")
            self.discard_pieces(txn, scope, tier, [seg for seg in staged
                                if tier != "A" or seg.version == self.served.identity])
            c.execute("UPDATE serving.index_retry SET attempts=0,retry_at='-infinity' WHERE tenant_id=%s AND scope_id=%s AND tier=%s",
                      (self.tenant, scope, tier))

        self.committer.internal(enqueue)

    def work(self, *, conn=None):
        with nullcontext(conn) if conn is not None else self._snapshot() as c:
            return [job for tier in VERSIONS for job in self.schedule(tier=tier, ranked=True, conn=c)]

    @staticmethod
    def lane(work, lane, *, held=()):
        oldest = min((job for job in work if job["oldest"] is not None),
                     key=lambda job: (job["scope"] in held, job["oldest"], job["scope"], job.get("tier", "E1")),
                     default=None)
        if lane == "sweep":
            return [oldest] if oldest is not None else []
        return sorted((job for job in work if job is not oldest),
                      key=lambda job: (job["scope"] in held, job.get("tier") == "A", not job["requested"],
                                       job.get("tier", "E1"), job["scope"]))

    def request_status(self, scope, request_id, tier="E1") -> str:
        with psycopg.connect(self.committer.conninfo, autocommit=True) as c:
            row = c.execute(f"SELECT completed_at FROM {table(tier, 'rebuild')} WHERE request_id = %s"
                            " AND tenant_id = %s AND scope_id = %s", (request_id, self.tenant, scope)).fetchone()
        if row is None:
            raise UpmsError("not_found_or_unauthorized")
        return "published" if row[0] is not None else "pending"

    def rewind_scan(self, txn, scope, tier, version, first):
        # Keep the certified prefix before the earliest possible gap.
        txn.conn.execute(
            "UPDATE canonical.segment SET scan=jsonb_build_array(scan->0, %s::bigint, '', -1)"
            " WHERE tenant_id=%s AND scope_id=%s AND tier=%s AND state='published'"
            f" AND {VERSION_FIELD[tier]}=%s AND (scan->>1)::bigint >= %s",
            (first, self.tenant, scope, tier, version, first))

    def discard_pieces(self, txn, scope, tier, pieces):
        ids = [s.identity for s in pieces]
        if not ids:
            return
        conn = txn.conn
        conn.execute("UPDATE canonical.segment SET state = 'retired' WHERE tenant_id = %s AND segment_id = ANY(%s)",
                     (self.tenant, ids))
        conn.execute(f"DELETE FROM {table(tier, 'body')} WHERE tenant_id = %s AND segment_id = ANY(%s)",
                     (self.tenant, ids))
        if tier == "A":
            self.retire_segment_keys(txn, ids)
        else:
            self.reset_rotation_tier(conn, scope, tier, {part.key_version for part in pieces})

    def discard_batch(self, txn, scope, tier):
        self.discard_pieces(txn, scope, tier, index.segments(txn.conn, self.tenant, scope, tier, "building"))

    def reset_rotation_tier(self, conn, scope, tier, versions):
        column = {"E1": "e1_done", "E2": "e2_done"}[tier]
        conn.execute(f"UPDATE canonical.index_rotation SET {column}=false"
                     " WHERE tenant_id=%s AND scope_id=%s AND NOT published AND key_version=ANY(%s)",
                     (self.tenant, scope, list(versions)))

    def check_purge(self, conn, scope, tier, *, requested_rebuild=False):
        if conn.execute("SELECT 1 FROM canonical.deletion WHERE tenant_id = %s AND state = 'purging'"
                        " AND barrier_cutoff ? %s LIMIT 1", (self.tenant, scope)).fetchone():
            raise UpmsError("revision_conflict", reason="purge_priority")
        if tier == "A" and conn.execute(
                "SELECT 1 FROM serving.a_cleanup WHERE tenant_id = %s AND scope_id = %s"
                " UNION ALL SELECT 1 FROM serving.a_rewrite WHERE tenant_id = %s AND scope_id = %s LIMIT 1",
                (self.tenant, scope, self.tenant, scope)).fetchone():
            # An explicit rebuild can replace an old body whose wrap the
            # correction cannot open. Its inputs still honor the barrier.
            if not requested_rebuild or not _pending(conn, self.tenant, scope, tier):
                raise UpmsError("processing_deferred", reason="purge_priority")

    def _epoch(self, conn, scope):
        row = conn.execute("SELECT barrier_epoch FROM canonical.epoch WHERE tenant_id=%s AND scope_id=%s",
                           (self.tenant, scope)).fetchone()
        if row is None:
            raise UpmsError("not_found_or_unauthorized")
        return row[0]

    @staticmethod
    def _cut(building, prior, key, default=2**63-1):
        return max((building[0].rebuild_cut if building else default,
                    *(seg.last for seg in prior if seg.key_version != key)))

    def _snapshot(self):
        conn = psycopg.connect(self.committer.conninfo)
        conn.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ
        conn.read_only = True
        return conn

    def begin(self, scope, mode, tier="E1", embedding_version=1, *, due=False, sweep=False, acquired=None) -> Job:
        version = embedding.VERSIONS[embedding_version]
        program = version.identity if tier == "A" else VERSIONS[tier]
        # Global admission precedes planning so a reserve refusal also reclaims staging.
        try:
            if self.committer.disk is not None:
                self.committer.disk.require()
            with self._snapshot() as c:
                self.committer.check_open(scope)
                self.check_purge(c, scope, tier,
                                 requested_rebuild=mode == REBUILD and program == self.served.identity)
                barrier = self._epoch(c, scope)
                published, serving, live = self._catalog(c, scope, tier, program)
                rotation = _rotation(c, self.tenant, scope) if tier != "A" else None
                key = rotation[0] if mode == REBUILD and rotation else live
                if rotation and (mode == MERGE or mode == APPEND and not serving
                                 or mode == REBUILD and rotation[1 if tier == "E1" else 2]):
                    raise UpmsError("processing_deferred", reason="index_not_due")
                building = index.segments(c, self.tenant, scope, tier, "building")
                used = [s for s in building if s.version == program and s.key_version == key
                        and (not rotation or not s.scan or s.scan[0] == barrier)]
                if rotation and used:
                    backed = {identity for identity, in c.execute(
                        f"SELECT segment_id FROM {table(tier, 'body')} WHERE tenant_id=%s AND segment_id=ANY(%s)",
                        (self.tenant, [s.identity for s in used]))}
                    used = [s for s in used if s.identity in backed]
                if tier == "A":
                    queued = ()
                    if used and mode == REBUILD and program == self.served.identity:
                        queued = [identity for identity, in c.execute(
                            "SELECT segment_id FROM serving.a_rewrite"
                            " WHERE tenant_id = %s AND scope_id = %s AND segment_id = ANY(%s)",
                            (self.tenant, scope, [part.identity for part in used]))]
                    used = self._backed_stage(c, used, exclude=queued)
                    if mode != REBUILD and similarity.unbacked_parts(c, self.tenant, serving):
                        raise UpmsError("processing_deferred", reason="index_not_due")
                carry = ()
                cut = None
                requests = _pending(c, self.tenant, scope, tier)
                if sweep and mode == REBUILD and (serving or not published and tier != "A"):
                    raise UpmsError("processing_deferred", reason="index_not_due")
                if mode == MERGE:
                    carry = self._merge_pair(c, serving, force=not due)
                    if not carry:
                        raise UpmsError("processing_deferred", reason="merge_not_due")
                    spans = lexical.spans(c, self.tenant, scope, carry[0].first, max(s.last for s in carry))
                    assigned, _ = index.coverage(spans, carry)
                    selected = sorted({s.ref:s for rows in assigned.values() for s in rows}.values(),
                                      key=lambda s: (s.position, s.ref))
                    key = carry[0].key_version
                else:
                    if mode == REBUILD:
                        if due and REBUILD not in {m for m,_ in self._work(c, scope, tier, program)}:
                            raise UpmsError("processing_deferred", reason="index_not_due")
                        head, = c.execute("SELECT last_position FROM upms_meta.tenant WHERE tenant_id=%s",
                                          (self.tenant,)).fetchone()
                        cut = self._cut(used, published, key, head)
                    else:
                        used = serving
                        if due and not serving and (published or tier == "A" and index.published(c, self.tenant, scope, tier)):
                            raise UpmsError("processing_deferred", reason="index_not_due")
                        if serving:
                            key = serving[0].key_version
                    missing = self._rebuild_missing if mode == REBUILD else self._missing
                    selected = missing(c, scope, tier, program, used, barrier, limit=self.batch_spans,
                                       cut=cut if cut is not None else 2**63-1)
                    if not selected and (mode == APPEND or missing(
                            c, scope, tier, program, used, barrier, cut=cut, retry=False)):
                        raise UpmsError("processing_deferred", reason="index_not_due")
                catalog = tuple(s.identity for s in published)
                staged = tuple(s.identity for s in building)
                resume = {}
                selected_renderings = {span.revision for span in selected if span.original_revision is not None}
                for part in used:
                    if part.continuation:
                        revision, number, chunk, *window = part.continuation
                        if not part.windowed_renderings and revision in selected_renderings:
                            continue  # retained custody pointer for a predecessor rendering
                        ref = f"{revision}/{number}"
                        resume[ref] = max(resume.get(ref, (0, 0)), (chunk, window[0] if window else 0))
        except UpmsError as error:
            if error.code == "disk_reserve":
                self.committer.internal(lambda txn: self.discard_batch(txn, scope, tier))
            raise

        def bind(txn):
            c = txn.conn
            self.committer.require_local(c, scope=scope)
            self.committer.check_open(scope)
            self.check_purge(c, scope, tier,
                             requested_rebuild=mode == REBUILD and program == self.served.identity)
            if acquired is not None:
                acquired()
            if self.committer.disk is not None:
                self.committer.disk.require()
            policy = embedding.policy(c, self.tenant, scope) if tier == "A" else None
            if tier == "A" and (not self.model_directory or policy is None):
                raise UpmsError("processor_ineligible")
            current_key = _key_row(c, self.tenant, "scope_index", scope) if tier != "A" else None
            owner, = c.execute("SELECT owner FROM canonical.scope WHERE tenant_id=%s AND scope_id=%s",
                               (self.tenant, scope)).fetchone()
            current_rotation = _rotation(c, self.tenant, scope) if tier != "A" else None
            if (current_rotation != rotation or self._epoch(c, scope) != barrier or self._published_ids(c, scope, tier, program) != catalog
                    or (current_key[1] if current_key else 1 if tier == "A" else None) != live or (mode == REBUILD and
                    (_pending(c, self.tenant, scope, tier) != requests or staged != tuple(
                        s.identity for s in index.segments(c, self.tenant, scope, tier, "building"))))):
                raise UpmsError("revision_conflict", reason="index_selection")
            bound_key = key or self._ensure_key(txn, scope)
            if mode == REBUILD:
                obsolete = [s for s in building if s not in used and (tier != "A" or
                            s.version == program or s.version not in {v.identity for v in embedding.VERSIONS.values()})]
                self.discard_pieces(txn, scope, tier, obsolete)
            positions = [span.position for span in selected]
            first = min(positions, default=min((s.first for s in carry), default=1))
            last = max(positions, default=txn.position - 1)
            selected_refs = tuple(span.ref for span in selected)
            if selected_refs and c.execute(
                    "SELECT count(*) FROM unnest(%s::text[],%s::integer[]) chosen(ref,no)"
                    " JOIN canonical.span s ON s.revision_id=chosen.ref AND s.span_no=chosen.no"
                    " WHERE s.tenant_id=%s", (*map(list, zip(*selected_refs)), self.tenant)).fetchone()[0] != len(selected_refs):
                raise UpmsError("revision_conflict", reason="index_selection")
            units = {span.revision for span in selected}
            parents = {span.original_revision for span in selected if span.original_revision}
            rows = {rev: (cls, tags) for rev, cls, tags in c.execute(
                "SELECT revision_id, source_classes, restriction_tags FROM canonical.record"
                " WHERE tenant_id = %s AND home_scope = %s AND revision_id = ANY(%s)",
                (self.tenant, scope, list(units | parents)))}
            tags_allowed = {"E1": None, "E2": set(authz.TAG_SEMANTICS), "A": embedding.SATISFIED_TAGS}[tier]
            excluded = {ref for ref, (_, tags) in rows.items()
                        if tags_allowed is not None and not set(tags) <= tags_allowed}
            if tier == "A":
                excluded.update(span.revision for span in selected if span.original_revision and
                                (span.original_revision not in rows or span.original_revision in excluded))
            inputs = {ref: value for ref, value in rows.items() if ref not in excluded}
            identity = self.new_segment_key_id(txn, scope) if tier == "A" else new_id()
            if tier == "A":
                self.retire_abandoned_a(txn, scope, keep=identity)
            manifest = new_id()
            renderings = {span.revision for span in selected if span.original_revision}
            processor = embedding.PROCESSOR if tier == "A" else "indexer"
            versions = ({"embedding": program, "model": version.model_hash, "tokenizer": version.tokenizer_hash}
                        if tier == "A" else {("analyzer" if tier == "E1" else "extractor"): program, "index_key": key})
            txn.insert("input_manifest", {
                "manifest_id": manifest, "processor_identity": processor, "versions": versions,
                "snapshot_position": txn.position - 1,
                "input_revisions": [
                    {"revision_id": ref, "source_classes": cls, "restriction_tags": tags,
                     **({"fields": (["a_vector"] if carry else ["edits"] if ref in renderings else
                                    ["payload", "channel", "heading_path"] if version.header_maximum else ["payload"])}
                        if tier == "A" else {})}
                    for ref, (cls, tags) in sorted(inputs.items())],
                **({"policy_refs": [str(policy)]} if tier == "A" else {}),
                "input_coverage": {"spans": sum(s.revision not in excluded for s in selected),
                                   "placement_fields": ["revision", "spans"] if tier == "A" else [],
                                   "carried_segments": [seg.identity for seg in carry] if tier == "A" else [],
                                   "excluded_count": len(excluded),
                                   "excluded": [{"revision_id": ref, "reason": "processor_ineligible" if tier == "A"
                                                 else "tags_unsatisfiable"} for ref in sorted(excluded)]}})
            job = Job(index.Segment(identity, scope, first, last, bound_key, program, tier=tier,
                                    span_ranges=index.span_ranges(selected_refs), rebuild_cut=cut,
                                    analysis_generations=index.analysis_generations(selected) if tier != "A" else None),
                      catalog, manifest, owner,
                      sorted({"M"}.union(*(set(row[0]) for row in inputs.values()))),
                      sorted(set().union(*(set(row[1]) for row in inputs.values()))), frozenset(inputs),
                      barrier, mode, txn.committed_at,
                      _pending(c, self.tenant, scope, tier) if mode == REBUILD and
                      (tier != "A" or program == self.served.identity) else (),
                      selected_refs, tuple(sorted(excluded)), carry,
                      tuple((s.position, *s.ref) for s in selected),
                      tuple(s.identity for s in building if s in used), resume,
                      tuple(part for part in published if cut is not None and part.last <= cut))
            self._record(txn, job, identity, "uncertain")
            return job

        try:
            return self.committer.internal(bind)
        except UpmsError as error:
            if error.code == "disk_reserve":
                self.committer.internal(lambda txn: self.discard_batch(txn, scope, tier))
            raise

    def _record(self, txn, job, identity, outcome, coverage=None):
        txn.insert("record", {"revision_id": identity, "logical_id": identity, "kind": "processing",
                              "home_scope": job.segment.scope, "owner": job.owner, "schema_version": 1,
                              "source_classes": job.classes, "restriction_tags": job.tags})
        txn.insert("processing", {
            "revision_id": identity,
            "processing_kind": {"E1": "e1_segment", "E2": "e2_rule_extraction", "A": "embedding"}[job.segment.tier],
            "invoker": "indexer",
            "input_manifest_ref": job.manifest, "program_version": job.segment.version,
            "configuration_ref": job.mode, "outcome": outcome, "started_at": job.started_at,
            **({"output_ref": job.segment.identity if outcome != "failed" else None, "completed_at": txn.committed_at,
                "output_coverage": coverage or {}}
               if outcome in ("completed", "partial", "failed") else {})})

    def _check_barrier(self, conn, job):
        scope = job.segment.scope
        if conn.execute("SELECT barrier_epoch FROM canonical.epoch WHERE tenant_id = %s AND scope_id = %s",
                        (self.tenant, scope)).fetchone() != (job.barrier,):
            raise UpmsError("revision_conflict", reason="e1_barrier")
        if job.segment.tier == "A" and embedding.policy(conn, self.tenant, scope) is None:
            raise UpmsError("processor_ineligible")

    def lease(self, job: Job, unit: str | None, prior=None) -> lexical.Lease:
        """Only keys for the bound attempt, and only against its barrier epoch."""
        with psycopg.connect(self.committer.conninfo, autocommit=True) as c:
            self._check_barrier(c, job)
            if prior is not None:
                segment = next((segment for segment in job.carry if segment.identity == prior), None)
                if segment is None:
                    raise UpmsError("forbidden", reason="index_attempt")
                lease = self.segment_key(c, segment, fresh=True)
            elif unit is None:
                lease = (self.segment_key(c, job.segment, fresh=True) if job.segment.tier == "A"
                         else self.index_key(c, job.segment.scope, job.segment.key_version, fresh=True))
            else:
                if unit not in job.units:
                    raise UpmsError("forbidden", reason="index_attempt")
                lease = self._lease(_key_row(c, self.tenant, "unit_data", unit), unit)
            with lexical.statement_deadline(c, lease.deadline, self.clock):
                self._check_barrier(c, job)
            return lease

    def input_fields(self, job: Job, unit: str | None, offset: int) -> dict:
        if unit is None and job.segment.tier == "A":
            with psycopg.connect(self.committer.conninfo, autocommit=True) as conn:
                self._check_barrier(conn, job)
            return self._field_page({"selected": list(dict.fromkeys(ref for ref, _ in job.selected if ref not in job.excluded)),
                                     "excluded": job.excluded,
                                     "carry": [asdict(seg) for seg in job.carry],
                                     "body_cap": self.body_cap or similarity.MAX_BODY_BYTES}, offset)
        if unit is None and job.segment.tier == "E2":
            # The units left out of this E2 segment (R8-2); identities only.
            with psycopg.connect(self.committer.conninfo, autocommit=True) as conn:
                self._check_barrier(conn, job)
            return self._field_page({"excluded": job.excluded}, offset)
        if job.segment.tier not in ("E2", "A") or unit not in job.units:
            raise UpmsError("forbidden", reason="index_attempt")
        # The connection can obtain these fields only after begin committed its manifest.
        with psycopg.connect(self.committer.conninfo, autocommit=True) as c:
            with c.transaction():
                c.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
                self._check_barrier(c, job)
                if job.segment.tier == "A":
                    return self._field_page(self._a_fields(c, job, unit), offset)
                tags, declarations = e2.fields(c, self.tenant, unit)
                sealed = c.execute("SELECT sealed FROM canonical.rendering WHERE tenant_id = %s AND revision_id = %s",
                                   (self.tenant, unit)).fetchone()
                lease = self.unit_key(c, unit)
                try:
                    values = [[no, *e2._declaration(self.tenant, unit, no, kind, ref, body, lease.use(self.clock))]
                              for no, kind, ref, body in declarations if kind != "none"]
                    insertions = []
                    if sealed is not None:
                        edit = rendering.open_field(lease.use(self.clock), self.tenant, unit, "rendering", sealed[0])
                        insertions = [[a, b - a] for a, b in rendering.insertion_ranges(edit["edits"])]
                        del edit
                    lease.use(self.clock)
                except (InvalidTag, ValueError, KeyError, TypeError):
                    raise UpmsError("payload_unavailable", reason="extraction_input") from None
        return self._field_page({
            "tags": tags,
            "declarations": values,
            "insertions": insertions,
        }, offset)

    def _a_fields(self, conn, job, unit):
        tenant = self.tenant
        source = conn.execute("SELECT of_revision, of_span FROM canonical.rendering"
                              " WHERE tenant_id = %s AND revision_id = %s", (tenant, unit)).fetchone()
        original = source[0] if source else unit
        if original not in job.units:
            raise UpmsError("forbidden", reason="index_attempt")
        row = conn.execute("SELECT channel, payload_ref FROM canonical.event"
                           " WHERE tenant_id = %s AND revision_id = %s", (tenant, original)).fetchone()
        if row is None:
            raise UpmsError("payload_unavailable", reason="embedding_dependency")
        channel, payload = row
        spans = conn.execute("SELECT span_no, byte_start, byte_end FROM canonical.span"
                             " WHERE tenant_id = %s AND revision_id = %s ORDER BY span_no",
                             (tenant, original)).fetchall()
        fields = {"payload": payload, "revision": original, "spans": spans, "edits": []}
        if job.segment.version == embedding.VERSIONS[2].identity:
            fields["channel"] = channel
        if source:
            bound = next((span for span in spans if span[0] == source[1]), None)
            if bound is None:
                raise UpmsError("payload_unavailable", reason="embedding_dependency")
            _, begin, end = bound
            stub = lexical.Span(unit, 0, 0, "", 0, 0, "und", None)
            fields["edits"] = [[begin + item["insert_at"], item["text"], end] for item in self.read_edits(conn, stub)]
        return fields

    @staticmethod
    def _field_page(fields, offset):
        encoded = canonical.dumps(fields)
        end = offset + FIELD_PAGE_BYTES
        if offset >= len(encoded):
            raise UpmsError("plan_invalid", reason="index_fields_offset")
        return {"chunk": encoded[offset:end].hex(), "next_offset": end if end < len(encoded) else None}

    def admit_staging(self, need: int):
        if self.committer.disk is not None:
            return self.committer.disk.staging(need)
        return nullcontext()

    def _readable_stage(self, conn, pending):
        # A fresh authenticated read distinguishes a persistent hole from an
        # outage that began after the other pieces were staged. Stay outside
        # the commit lock, and use only inputs that the tier could process.
        tried = set()
        for part in pending:
            for revision, ranges in (part.span_ranges or {}).items():
                if revision in tried:
                    continue
                if part.tier != "E1":
                    tags, = conn.execute("SELECT restriction_tags FROM canonical.record WHERE tenant_id=%s"
                                         " AND revision_id=%s", (self.tenant, revision)).fetchone()
                    allowed = embedding.SATISFIED_TAGS if part.tier == "A" else authz.TAG_SEMANTICS
                    if not set(tags) <= set(allowed):
                        continue
                rows = lexical.spans(conn, self.tenant, part.scope, part.first, part.last, revision=revision,
                                     where=" AND s.span_no=%s", bindings=(ranges[0][0],), limit=1)
                if not rows or part.tier == "A" and rows[0].original_revision:
                    continue
                tried.add(revision)
                try:
                    self.read(conn, rows[0])
                except (UpmsError, OSError):
                    if len(tried) >= 4:
                        return False
                    continue
                return True
        return False

    def publish(self, job: Job, skipped=(), *, failed=(), deferred=(), continuation=None, acquired=None) -> str:
        seg = job.segment
        tier = seg.tier
        body, ready, rebuild = (table(tier, part) for part in ("body", "ready", "rebuild"))
        selected = set(job.selected)
        reasons = {(ref, no): reason for ref, no, reason in failed}
        failed, deferred = set(reasons), set(map(tuple, deferred))
        if not (failed | deferred) <= selected or failed & deferred:
            raise UpmsError("forbidden", reason="index_attempt")
        covered = selected - failed - deferred
        if continuation is not None and (tier != "A" or tuple(continuation[:2]) not in deferred):
            raise UpmsError("forbidden", reason="index_attempt")
        # The seek point only certifies ordered inputs handled or placed on the
        # retry list, stopping before the first deferred input.
        scan = max((part.scan for part in job.carry if part.scan and part.scan[0] == job.barrier), default=None)
        if job.mode != MERGE:
            for order in job.order:
                if order[1:] in deferred:
                    break
                scan = [job.barrier, *order]
        generations = {rev: kept for rev, entries in (seg.analysis_generations or {}).items()
                       if (kept := {no: gen for no, gen in entries.items() if (rev, int(no)) in covered})}
        output = replace(seg, span_ranges=index.span_ranges(covered), scan=scan, continuation=continuation,
                         analysis_generations=generations or None)
        complete = False
        partial = False
        isolated = False
        if job.mode == REBUILD:
            with self._snapshot() as c:
                pending = [p for p in index.segments(c, self.tenant, seg.scope, tier, "building")
                           if p.identity in job.building]
                complete = not self._rebuild_missing(c, seg.scope, tier, seg.version, pending, job.barrier,
                                                     cut=seg.rebuild_cut, retry=False, exclude=covered)
                if not complete and (covered or pending):
                    # Only evidence from a readable store can qualify a failed
                    # span for omission, including after a full outage clears.
                    isolated = (any(ref not in job.excluded for ref, _ in covered)
                                or self._readable_stage(c, pending))
                    recurring = set(c.execute(
                        "SELECT revision_id,span_no FROM serving.index_retry"
                        " WHERE tenant_id=%s AND scope_id=%s AND tier=%s AND program=%s AND attempts >= 1"
                        " AND (revision_id,span_no) IN (SELECT * FROM unnest(%s::text[],%s::integer[]))",
                        (self.tenant, seg.scope, tier, seg.version, *map(list, zip(*failed))))) if isolated and failed else set()
                    partial = isolated and not self._rebuild_missing(
                        c, seg.scope, tier, seg.version, pending, job.barrier, cut=seg.rebuild_cut,
                        retry=False, persistent=True, exclude=covered | recurring)
                    complete = partial
        wrote = bool(covered or continuation or not selected)
        merged_bad = job.mode == MERGE and bool(failed)
        if merged_bad:
            wrote = False
            covered = set()

        def publish_(txn):
            c = txn.conn
            if acquired is not None:
                acquired()
            self._check_barrier(c, job)
            self.check_purge(c, seg.scope, tier,
                             requested_rebuild=job.mode == REBUILD and seg.version == self.served.identity)
            if self.committer.disk is not None:
                self.committer.disk.require()
            if self._published_ids(c, seg.scope, tier, seg.version) != job.prior:
                raise UpmsError("revision_conflict", reason="e1_publication")
            if tier != "A":
                live = _key_row(c, self.tenant, "scope_index", seg.scope)
                rotation = _rotation(c, self.tenant, seg.scope)
                rotating = bool(rotation and seg.key_version == rotation[0] and job.mode == REBUILD)
                if rotation and job.mode != APPEND and not rotating:
                    raise UpmsError("revision_conflict", reason="e1_publication")
                if not rotating and (not live or seg.key_version != live[1]) and (
                        job.mode != APPEND or _ready(c, self.tenant, seg.scope, tier) != (seg.key_version,)):
                    raise UpmsError("revision_conflict", reason="e1_publication")
                lease = self.index_key(c, seg.scope, seg.key_version)
                lease.use(self.clock)
            pending = []
            if job.mode == REBUILD:
                pending = [p for p in index.segments(c, self.tenant, seg.scope, tier, "building")
                           if p.version == seg.version and p.key_version == seg.key_version]
                if (tuple(p.identity for p in pending) != job.building or
                        (tier != "A" or seg.version == self.served.identity) and
                        _pending(c, self.tenant, seg.scope, tier) != job.requests):
                    raise UpmsError("revision_conflict", reason="index_selection")
                if tier == "A" and similarity.unbacked_parts(c, self.tenant, pending):
                    raise UpmsError("revision_conflict", reason="index_selection")
            self._record_failures(c, job, reasons, covered if job.mode != REBUILD else (), isolated=isolated)
            if tier == "A" and self.hook is not None:
                self.hook("segment.mid_publish")
            if wrote:
                if tier == "A" and _key_row(c, self.tenant, "segment", output.identity) is None:
                    raise UpmsError("revision_conflict", reason="e1_publication")
                self._insert_segment(txn, self._receipt(c, output, body, enforce_cap=tier == "A"),
                                     "building" if job.mode == REBUILD else "published")
            coverage = (self._embedding_coverage(c, seg, selected, covered, job.excluded, skipped)
                        if tier == "A" else {})
            if failed:
                coverage["failed_spans"] = [list(ref) for ref in sorted(failed)]
                coverage["failure_reasons"] = [[*ref, reasons[ref]] for ref in sorted(failed)]
            outcome = "failed" if not wrote else "partial" if failed or deferred else "completed"
            if coverage:
                self._record(txn, job, new_id(), outcome, coverage)
            else:
                self._record(txn, job, new_id(), outcome)
            if not wrote:
                self._clean_orphans(c, seg)
                if tier == "A":
                    self.retire_segment_keys(txn, [seg.identity])
                if not complete or not pending:
                    return "failed"
            if job.mode == REBUILD:
                # The tier worker lock and the catalog, request and barrier
                # checks preserve the proof, including the retries just recorded.
                if not complete:
                    self._clean_orphans(c, seg)
                    return "staged"
                # Clear only retries handled by the replacement. Its holes still
                # need their reason, backoff and durable seek-prefix entries.
                replacements = [part.identity for part in pending] + ([output.identity] if wrote else [])
                c.execute("DELETE FROM serving.index_retry w USING canonical.span s"
                          " WHERE w.tenant_id=%s AND w.scope_id=%s AND w.tier=%s AND w.program=%s"
                          " AND (s.tenant_id,s.revision_id,s.span_no)=(w.tenant_id,w.revision_id,w.span_no)"
                          " AND s.commit_position <= %s AND (NOT %s OR EXISTS ("
                          " SELECT 1 FROM canonical.segment p WHERE p.segment_id = ANY(%s)"
                          " AND EXISTS (SELECT 1 FROM jsonb_array_elements(p.span_ranges->w.revision_id) run"
                          " WHERE w.span_no >= (run->>0)::int AND w.span_no < (run->>1)::int)))",
                          (self.tenant, seg.scope, tier, seg.version, seg.rebuild_cut, partial, replacements))
                if tier != "A" and rotating:
                    if partial:
                        return "staged"
                    return self._publish_rotation(txn, seg.scope, tier, seg.key_version)
                replaced = job.retiring
                if tier == "A":
                    old = index.published(c, self.tenant, seg.scope, tier)
                    old = [part for part in old if part.version == seg.version]
                    lost = similarity.stream_closure(old, similarity.unbacked_parts(c, self.tenant, old))
                    retiring = {part.identity for part in replaced}
                    backed = [part for part in old if part.identity not in lost]
                    keep = {part.identity for part in backed if part.identity not in retiring}
                    if partial:
                        holes = self._missing(c, seg.scope, tier, seg.version, pending, job.barrier,
                                              cut=seg.rebuild_cut, retry=False, exclude=covered, seek=False, limit=None)
                        revisions = {span.revision for span in holes}
                        keep.update(part.identity for part in backed if (
                            (part.span_ranges is None and any(part.first <= span.position <= part.last for span in holes))
                            or revisions.intersection(part.span_ranges or {})
                            or part.continuation and part.continuation[0] in revisions))
                    keep = similarity.stream_closure(backed, keep, prefixes=True)
                    replaced = [part for part in old if part.identity not in keep]
                    first_lost = min((part.first for part in replaced if part.last > seg.rebuild_cut), default=None)
                self.discard_pieces(txn, seg.scope, tier, replaced)
                if tier == "A" and first_lost is not None:
                    self.rewind_scan(txn, seg.scope, tier, seg.version, max(first_lost, seg.rebuild_cut + 1))
                c.execute("UPDATE canonical.segment SET state = 'published' WHERE tenant_id = %s AND segment_id = ANY(%s)",
                          (self.tenant, replacements))
            elif job.mode == MERGE:
                self.discard_pieces(txn, seg.scope, tier, job.carry)

            self._clean_orphans(c, seg)
            if tier == "A":
                c.execute(f"INSERT INTO {ready} (tenant_id, scope_id, embedding_version)"
                          " VALUES (%s,%s,%s) ON CONFLICT DO NOTHING", (self.tenant, seg.scope, seg.version))
            else:
                self._mark_ready(c, seg.scope, tier, seg.key_version, lease)
                if rotation and job.mode == APPEND:
                    self.reset_rotation_tier(c, seg.scope, tier, {rotation[0]})
            if job.requests:
                c.execute(f"UPDATE {rebuild} SET completed_at = %s WHERE tenant_id = %s AND scope_id = %s"
                          " AND request_id = ANY(%s)",
                          (txn.committed_at, self.tenant, seg.scope, list(job.requests)))
            return "published"

        try:
            return self.committer.internal(publish_)
        except UpmsError as error:
            if error.code == "disk_reserve":
                self.committer.internal(lambda txn: self.discard_batch(txn, seg.scope, tier))
            raise

    def _insert_segment(self, txn, seg, state):
        txn.insert("segment", {"segment_id": seg.identity, "scope_id": seg.scope,
                               "first_position": seg.first, "covered_watermark": seg.last, "tier": seg.tier,
                               "index_key_version": seg.key_version, VERSION_FIELD[seg.tier]: seg.version,
                               "state": state, "summary_ref": seg.summary_ref, "stats_ref": seg.stats_ref,
                               "span_ranges": Jsonb(seg.span_ranges), "rebuild_cut": seg.rebuild_cut,
                               "analysis_generations": Jsonb(seg.analysis_generations),
                               "windowed_renderings": seg.tier == "A" and seg.windowed_renderings,
                               "scan": Jsonb(seg.scan), "continuation": Jsonb(seg.continuation),
                               "span_count": sum(hi-lo for runs in seg.span_ranges.values() for lo,hi in runs)})

    def _clean_orphans(self, conn, seg):
        conn.execute(f"DELETE FROM {table(seg.tier, 'body')} b WHERE b.tenant_id = %s AND b.scope_id = %s"
                     " AND NOT EXISTS (SELECT 1 FROM canonical.segment s WHERE s.segment_id = b.segment_id"
                     " AND s.tenant_id = b.tenant_id AND s.scope_id = b.scope_id AND s.state IN ('published','building'))",
                     (self.tenant, seg.scope))

    def _record_failures(self, conn, job, failed, covered, *, isolated):
        seg = job.segment
        binding = (self.tenant, seg.scope, seg.tier, seg.version)
        if covered:
            conn.execute("DELETE FROM serving.index_retry WHERE tenant_id = %s AND scope_id = %s"
                         " AND tier = %s AND program = %s AND (revision_id, span_no) IN"
                         " (SELECT * FROM unnest(%s::text[], %s::integer[]))",
                         (*binding, *map(list, zip(*covered))))
        if not failed:
            return
        with conn.cursor() as cur:
            cur.executemany("INSERT INTO serving.index_retry VALUES (%s,%s,%s,%s,%s,%s,1,"
                            " statement_timestamp() + interval '1 second', %s,%s)"
                            " ON CONFLICT (tenant_id,scope_id,tier,program,revision_id,span_no)"
                            " DO UPDATE SET attempts = least(serving.index_retry.attempts + 1, 9), reason = excluded.reason,"
                            " isolated = excluded.isolated,"
                            " retry_at = statement_timestamp() + interval '1 second' *"
                            " power(2, least(serving.index_retry.attempts, 8))",
                            [(*binding, *ref, reason, isolated) for ref, reason in failed.items()])

    def _receipt(self, conn, segment, body, *, enforce_cap):
        refs = conn.execute(
            "SELECT encode(sha256(summary), 'hex'), encode(sha256(statistics), 'hex'), octet_length(postings)"
            f" FROM {body} WHERE tenant_id = %s AND scope_id = %s AND segment_id = %s FOR SHARE",
            (self.tenant, segment.scope, segment.identity)).fetchone()
        if refs is None or None in refs:
            raise UpmsError("revision_conflict", reason="e1_staging")
        if enforce_cap and refs[2] > (self.body_cap or similarity.MAX_BODY_BYTES):
            raise UpmsError("processing_deferred", reason="embedding_segment_full")
        return replace(segment, summary_ref=refs[0], stats_ref=refs[1])

    @staticmethod
    def _validate_skipped(selected, skipped):
        selected = set(selected)
        if any(ref not in selected for ref, _ in skipped):
            raise UpmsError("forbidden", reason="index_attempt")

    def _embedding_coverage(self, conn, seg, selected, covered, excluded, skipped):
        self._validate_skipped({ref for ref, _ in selected}, skipped)
        identity = (self.tenant, seg.scope, seg.version)
        # A batch or a merge covering a span does not prove all its vectors
        # exist. Retain a length skip for this immutable revision and identity.
        conn.execute("DELETE FROM serving.a_unprocessed WHERE tenant_id = %s AND scope_id = %s"
                     " AND embedding_version = %s AND revision_id = ANY(%s)"
                     " AND reason <> 'embedding_input_too_long'", (*identity, list({ref for ref, _ in covered})))
        unprocessed = {ref: "processor_ineligible" for ref in excluded}
        unprocessed.update({ref: "embedding_input_too_long" for ref, _ in skipped})
        if unprocessed:
            with conn.cursor() as cur:
                cur.executemany("INSERT INTO serving.a_unprocessed"
                                " (tenant_id, scope_id, embedding_version, revision_id, reason)"
                                " VALUES (%s,%s,%s,%s,%s) ON CONFLICT"
                                " (tenant_id, scope_id, embedding_version, revision_id)"
                                " DO UPDATE SET reason = excluded.reason",
                                [(*identity, ref, reason) for ref, reason in unprocessed.items()])
        return {"unprocessed": [{"revision_id": ref, "chunk_no": number, "reason": "embedding_input_too_long"}
                                for ref, number in skipped]}
