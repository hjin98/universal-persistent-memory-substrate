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

APPEND, MERGE, REBUILD = "append", "merge", "rebuild"
MODES = (APPEND, MERGE, REBUILD)
VERSIONS = {"E1": analyzer.VERSION, "E2": eq.VERSION, "A": embedding.SERVED.identity}
VERSION_FIELD = {"E1": "analyzer_version", "E2": "extractor_version", "A": "embedding_version"}
SPAN_TRIGGER = 8_000
BATCH_SPANS = 256
AGE_TRIGGER = 45.0
FIELD_PAGE_BYTES = 1 << 20
REBUILD_QUEUE_LIMIT = 32  # optional explicit jobs; canonical span backlog stays in the delta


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

    def descriptor(self) -> dict:
        s = self.segment
        return {"identity": s.identity, "scope": s.scope, "first": s.first, "last": s.last,
                "key_version": s.key_version, "version": s.version, "span_ranges": s.span_ranges,
                **({"tier": s.tier} if s.tier != "E1" else {})}


@dataclass(frozen=True)
class Verification:
    outcome: str
    execution: index.Execution | e2.ExactExecution
    expected: dict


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
        criterion, args = "state = 'live'", ()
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
    key_id = new_id()
    version = txn.conn.execute(
        "SELECT coalesce(max(key_version), 0) + 1 FROM canonical.key_inventory"
        " WHERE tenant_id = %s AND key_kind = 'scope_index' AND subject_ref = %s",
        (txn.tenant_id, scope)).fetchone()[0]
    wrapper = txn._committer.scope_key_ref(txn.conn, scope)
    try:
        wrapped = txn._committer.kms.wrap(
            wrapper, os.urandom(crypto.KEY_BYTES), crypto.wrap_context(txn.tenant_id, key_id, version, scope))
    except (crypto.KmsUnavailable, crypto.ScopeKeyAbsent):
        raise UpmsError("payload_unavailable", reason="kms") from None
    txn.insert("key_inventory", {"key_id": key_id, "key_version": version, "key_kind": "scope_index",
                                 "subject_ref": scope, "wrapped_key": wrapped, "scope_key_ref": wrapper,
                                 "copies": [{"wrapper": "kms", "identity": wrapper}], "state": "live"})
    return key_id, version, wrapped, wrapper

class IndexJobs:
    def __init__(self, committer, store, *, model_directory=None, hook=None, served=embedding.SERVED,
                 batch_spans=BATCH_SPANS, body_cap=None):
        self.committer, self.store, self.tenant = committer, store, committer.tenant_id
        # The embedding version the instance's retrieval configuration serves (D4 §9.7 item 6):
        # scheduling, building and coverage all follow it (F-I11A-01).
        self.served = served
        if batch_spans < 1 or (body_cap is not None and not 1 < body_cap <= similarity.MAX_BODY_BYTES):
            raise ValueError("invalid index batch limits")
        self.batch_spans, self.body_cap = batch_spans, body_cap
        self.clock = committer.key_cache.clock
        self.model_directory = model_directory
        self.hook = hook

    def _lease(self, row, subject) -> lexical.Lease:
        if row is None:
            raise UpmsError("payload_unavailable", reason="key")
        identity, version, wrapped, wrapper = row
        try:
            key, at = self.committer.unwrap_with_time(identity, version, subject, wrapped, wrapper, cache=False)
        except (crypto.ScopeKeyAbsent, InvalidTag, ValueError):
            raise UpmsError("payload_unavailable", reason="key") from None
        return lexical.Lease(key, crypto.KeyCache.expires_at(at))

    def index_key(self, conn, scope, version) -> lexical.Lease:
        return self._lease(_key_row(conn, self.tenant, "scope_index", scope, version), scope)

    def segment_key(self, conn, segment):
        return self._lease(_key_row(conn, self.tenant, "segment", segment.identity), segment.identity)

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

    def _retryable(self, conn, scope, tier, program, spans):
        stopped = set(conn.execute(
            "SELECT revision_id, span_no FROM serving.index_retry WHERE tenant_id = %s AND scope_id = %s"
            " AND tier = %s AND program = %s AND attempts >= 3", (self.tenant, scope, tier, program)))
        return [span for span in spans if span.ref not in stopped]

    def _catalog(self, conn, scope, tier, program):
        published = index.published(conn, self.tenant, scope, tier)
        compatible = [seg for seg in published if seg.version == program]
        if tier == "A":
            return compatible, compatible, 1
        key = _key_row(conn, self.tenant, "scope_index", scope)
        live = key[1] if key is not None else None
        ready = _ready(conn, self.tenant, scope, tier)
        key_version = ready[0] if ready is not None else live
        serving = [seg for seg in compatible if seg.key_version == key_version]
        return published, serving, live

    def _merge_pair(self, conn, serving, spans, *, force=False):
        if len(serving) < (2 if force else 16):
            return ()
        assigned, _ = index.coverage(spans, serving)
        tier = serving[0].tier
        sizes = {}
        if tier == "A":
            sizes = dict(conn.execute(
                "SELECT segment_id, octet_length(postings) FROM serving.a_body WHERE tenant_id = %s"
                " AND segment_id = ANY(%s)", (self.tenant, [s.identity for s in serving])))
        for left, right in zip(serving, serving[1:]):
            if len(assigned[left.identity]) + len(assigned[right.identity]) > self.batch_spans:
                continue
            if tier != "A" or (left.identity in sizes and right.identity in sizes and
                               sizes[left.identity] + sizes[right.identity] - 1 <= self.cap):
                return left, right
        return ()

    @property
    def cap(self):
        return self.body_cap or similarity.MAX_BODY_BYTES

    def _work(self, conn, scope, tier, program):
        published, serving, live = self._catalog(conn, scope, tier, program)
        spans = self._population(conn, scope, tier, program)
        _, delta = index.coverage(spans, serving)
        waiting = self._retryable(conn, scope, tier, program, delta)
        requests = _pending(conn, self.tenant, scope, tier)
        building = index.segments(conn, self.tenant, scope, tier, "building")
        if tier == "A":
            shadow = {v.identity for v in embedding.VERSIONS.values()} - {program}
            building = [seg for seg in building if seg.version not in shadow]
        relation = table(tier, "body")
        damaged = conn.execute(
            "SELECT 1 FROM canonical.segment s WHERE s.segment_id = ANY(%s) AND (NOT EXISTS"
            f" (SELECT 1 FROM {relation} b WHERE b.tenant_id = s.tenant_id AND b.segment_id = s.segment_id"
            " AND b.summary IS NOT NULL AND b.statistics IS NOT NULL)"
            " OR (s.tier = 'A' AND NOT EXISTS (SELECT 1 FROM canonical.key_inventory k"
            " WHERE k.tenant_id = s.tenant_id AND k.key_kind = 'segment' AND k.subject_ref = s.segment_id"
            " AND k.state = 'live'))) LIMIT 1",
            ([s.identity for s in serving],)).fetchone()
        incompatible = not serving and (published or tier == "A" and index.published(conn, self.tenant, scope, tier))
        replacing = requests or building or damaged or incompatible or any(s.key_version != live for s in serving)
        work = [(APPEND, waiting)] if waiting and not incompatible else []
        if replacing:
            work.append((REBUILD, []))
        elif self._merge_pair(conn, serving, spans):
            work.append((MERGE, []))
        return work

    def schedule(self, *, span_trigger=SPAN_TRIGGER, age_trigger=AGE_TRIGGER, tier="E1", ranked=False, conn=None):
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

        self.committer.internal(enqueue)

    def work(self, *, span_trigger=SPAN_TRIGGER, age_trigger=AGE_TRIGGER, conn=None):
        return [job for tier in VERSIONS for job in self.schedule(
            span_trigger=span_trigger, age_trigger=age_trigger, tier=tier, ranked=True, conn=conn)]

    @staticmethod
    def lane(work, lane, *, held=()):
        oldest = min((job for job in work if job["oldest"] is not None and job.get("mode", APPEND) == APPEND),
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

    def discard_batch(self, txn, scope, tier):
        self.discard_pieces(txn, scope, tier, index.segments(txn.conn, self.tenant, scope, tier, "building"))

    def check_purge(self, conn, scope, tier):
        if conn.execute("SELECT 1 FROM canonical.deletion WHERE tenant_id = %s AND state = 'purging'"
                        " AND barrier_cutoff ? %s LIMIT 1", (self.tenant, scope)).fetchone():
            raise UpmsError("revision_conflict", reason="purge_priority")
        if tier == "A" and conn.execute(
                "SELECT 1 FROM serving.a_cleanup WHERE tenant_id = %s AND scope_id = %s"
                " UNION ALL SELECT 1 FROM serving.a_rewrite WHERE tenant_id = %s AND scope_id = %s LIMIT 1",
                (self.tenant, scope, self.tenant, scope)).fetchone():
            raise UpmsError("processing_deferred", reason="purge_priority")

    def begin(self, scope, mode, tier="E1", embedding_version=1, *, due=False, acquired=None) -> Job:
        version = embedding.VERSIONS[embedding_version]
        program = version.identity if tier == "A" else VERSIONS[tier]

        def bind(txn):
            c = txn.conn
            self.committer.require_local(c, scope=scope)
            self.committer.check_open(scope)
            self.check_purge(c, scope, tier)
            if acquired is not None:
                acquired()
            if self.committer.disk is not None:
                self.committer.disk.require()
            if due and mode not in {kind for kind, _ in self._work(c, scope, tier, program)}:
                raise UpmsError("processing_deferred", reason="index_not_due")
            policy = embedding.policy(c, self.tenant, scope) if tier == "A" else None
            if tier == "A" and (not self.model_directory or policy is None):
                raise UpmsError("processor_ineligible")
            owner, barrier = c.execute(
                "SELECT s.owner, e.barrier_epoch FROM canonical.scope s JOIN canonical.epoch e"
                " USING (scope_id, tenant_id) WHERE tenant_id = %s AND scope_id = %s",
                (self.tenant, scope)).fetchone()
            published, serving, live = self._catalog(c, scope, tier, program)
            key = (live or self._ensure_key(txn, scope)) if tier != "A" else 1
            spans = self._population(c, scope, tier, program)
            cut = None
            carry = ()
            if mode == MERGE:
                carry = self._merge_pair(c, serving, spans, force=not due)
                if not carry:
                    raise UpmsError("processing_deferred", reason="merge_not_due")
                assigned, _ = index.coverage(spans, carry)
                selected = [span for rows in assigned.values() for span in rows]
                key = carry[0].key_version
            else:
                used = serving
                if mode == REBUILD:
                    building = index.segments(c, self.tenant, scope, tier, "building")
                    used = [s for s in building if s.version == program and s.key_version == key]
                    other = [s for s in building if s not in used and (tier != "A" or
                             s.version == program or s.version not in {v.identity for v in embedding.VERSIONS.values()})]
                    self.discard_pieces(txn, scope, tier, other)
                    cut = used[0].rebuild_cut if used else txn.position - 1
                    spans = [span for span in spans if span.position <= cut]
                elif serving:
                    key = serving[0].key_version
                _, missing = index.coverage(spans, used)
                selected = self._retryable(c, scope, tier, program, missing)[:self.batch_spans]
                if mode == APPEND and not selected:
                    raise UpmsError("processing_deferred", reason="index_not_due")
            positions = [span.position for span in selected]
            first = min(positions, default=min((s.first for s in carry), default=1))
            last = max(positions, default=txn.position - 1)
            selected_refs = tuple(span.ref for span in selected)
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
            job = Job(index.Segment(identity, scope, first, last, key, program, tier=tier,
                                    span_ranges=index.span_ranges(selected_refs), rebuild_cut=cut),
                      tuple(s.identity for s in published), manifest, owner,
                      sorted({"M"}.union(*(set(row[0]) for row in inputs.values()))),
                      sorted(set().union(*(set(row[1]) for row in inputs.values()))), frozenset(inputs),
                      barrier, mode, txn.committed_at,
                      _pending(c, self.tenant, scope, tier) if mode == REBUILD and
                      (tier != "A" or program == self.served.identity) else (),
                      selected_refs, tuple(sorted(excluded)), carry)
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
            **({"output_ref": job.segment.identity, "completed_at": txn.committed_at,
                "output_coverage": coverage or {}}
               if outcome == "completed" else {})})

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
                lease = self.segment_key(c, segment)
            elif unit is None:
                lease = (self.segment_key(c, job.segment) if job.segment.tier == "A"
                         else self.index_key(c, job.segment.scope, job.segment.key_version))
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

    def publish(self, job: Job, skipped=(), *, failed=(), deferred=(), acquired=None) -> str:
        seg = job.segment
        tier = seg.tier
        body, ready, rebuild = (table(tier, part) for part in ("body", "ready", "rebuild"))
        selected = set(job.selected)
        failed, deferred = set(map(tuple, failed)), set(map(tuple, deferred))
        if not (failed | deferred) <= selected or failed & deferred:
            raise UpmsError("forbidden", reason="index_attempt")
        covered = selected - failed - deferred
        output = replace(seg, span_ranges=index.span_ranges(covered))

        def publish_(txn):
            c = txn.conn
            if acquired is not None:
                acquired()
            self._check_barrier(c, job)
            self.check_purge(c, seg.scope, tier)
            if self.committer.disk is not None:
                self.committer.disk.require()
            prior, serving, live = self._catalog(c, seg.scope, tier, seg.version)
            if tuple(s.identity for s in prior) != job.prior:
                raise UpmsError("revision_conflict", reason="e1_publication")
            if tier != "A":
                if seg.key_version != live and (job.mode != APPEND or not serving or seg.key_version != serving[0].key_version):
                    raise UpmsError("revision_conflict", reason="e1_publication")
                lease = self.index_key(c, seg.scope, seg.key_version)
                check = index.key_check(lease.use(self.clock), self.tenant, seg.scope, seg.key_version, tier)
                del lease
            self._record_failures(c, job, failed, covered)
            if tier == "A" and self.hook is not None:
                self.hook("segment.mid_publish")
            if tier == "A" and _key_row(c, self.tenant, "segment", output.identity) is None:
                raise UpmsError("revision_conflict", reason="e1_publication")
            self._insert_segment(txn, self._receipt(c, output, body, enforce_cap=tier == "A"),
                                 "building" if job.mode == REBUILD else "published")

            coverage = (self._embedding_coverage(c, seg, {r for r, _ in covered}, job.excluded, skipped)
                        if tier == "A" else {})
            if failed:
                coverage["failed_spans"] = [list(ref) for ref in sorted(failed)]
            if coverage:
                self._record(txn, job, new_id(), "completed", coverage)
            else:
                self._record(txn, job, new_id(), "completed")
            if job.mode == REBUILD:
                pending = [part for part in index.segments(c, self.tenant, seg.scope, tier, "building")
                           if part.version == seg.version and part.key_version == seg.key_version]
                spans = [span for span in self._population(c, seg.scope, tier, seg.version)
                         if span.position <= seg.rebuild_cut]
                _, remainder = index.coverage(spans, pending)
                if self._retryable(c, seg.scope, tier, seg.version, remainder):
                    self._clean_orphans(c, seg)
                    return "staged"
                replaced = [part for part in prior if part.version != seg.version
                            or part.key_version != seg.key_version or part.first <= seg.rebuild_cut]
                self.discard_pieces(txn, seg.scope, tier, replaced)
                c.execute("UPDATE canonical.segment SET state = 'published' WHERE tenant_id = %s AND segment_id = ANY(%s)",
                          (self.tenant, [part.identity for part in pending]))
            elif job.mode == MERGE:
                self.discard_pieces(txn, seg.scope, tier, job.carry)

            self._clean_orphans(c, seg)
            if tier == "A":
                c.execute(f"INSERT INTO {ready} (tenant_id, scope_id, embedding_version)"
                          " VALUES (%s,%s,%s) ON CONFLICT DO NOTHING", (self.tenant, seg.scope, seg.version))
            else:
                c.execute(f"INSERT INTO {ready} (tenant_id, scope_id, key_version, key_check)"
                          " VALUES (%s,%s,%s,%s) ON CONFLICT (tenant_id, scope_id) DO UPDATE SET"
                          " key_version = excluded.key_version, key_check = excluded.key_check",
                          (self.tenant, seg.scope, seg.key_version, check))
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
                               "span_ranges": Jsonb(seg.span_ranges), "rebuild_cut": seg.rebuild_cut})

    def _clean_orphans(self, conn, seg):
        conn.execute(f"DELETE FROM {table(seg.tier, 'body')} b WHERE b.tenant_id = %s AND b.scope_id = %s"
                     " AND NOT EXISTS (SELECT 1 FROM canonical.segment s WHERE s.segment_id = b.segment_id"
                     " AND s.tenant_id = b.tenant_id AND s.scope_id = b.scope_id AND s.state IN ('published','building'))",
                     (self.tenant, seg.scope))

    def _record_failures(self, conn, job, failed, covered):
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
            cur.executemany("INSERT INTO serving.index_retry VALUES (%s,%s,%s,%s,%s,%s,1)"
                            " ON CONFLICT (tenant_id,scope_id,tier,program,revision_id,span_no)"
                            " DO UPDATE SET attempts = serving.index_retry.attempts + 1",
                            [(*binding, *ref) for ref in failed])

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

    def _embedding_coverage(self, conn, seg, selected, excluded, skipped):
        self._validate_skipped(selected, skipped)
        identity = (self.tenant, seg.scope, seg.version)
        conn.execute("DELETE FROM serving.a_unprocessed WHERE tenant_id = %s AND scope_id = %s"
                     " AND embedding_version = %s AND revision_id = ANY(%s)", (*identity, list(selected)))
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
