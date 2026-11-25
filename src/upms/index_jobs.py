"""The upmsd side of E1 jobs. The committer owns the catalog and attempt records."""
from __future__ import annotations

import hashlib
import os
from contextlib import nullcontext
from datetime import datetime
from dataclasses import dataclass

import psycopg
from cryptography.exceptions import InvalidTag

from . import analyzer, authz, canonical, crypto, e2, eq, index, lexical, rendering
from .errors import UpmsError
from .ids import new_id

APPEND, MERGE, REBUILD = "append", "merge", "rebuild"
MODES = (APPEND, MERGE, REBUILD)
VERSIONS = {"E1": analyzer.VERSION, "E2": eq.VERSION}
SPAN_TRIGGER = 8_000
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

    def descriptor(self) -> dict:
        s = self.segment
        return {"identity": s.identity, "scope": s.scope, "first": s.first, "last": s.last,
                "key_version": s.key_version, "version": s.version,
                **({"tier": "E2"} if s.tier == "E2" else {})}


@dataclass(frozen=True)
class Verification:
    outcome: str
    execution: index.Execution | e2.ExactExecution
    expected: dict


def worker_lock(tenant, scope, tier):
    name = f"upms/{tier.lower()}/worker/{tenant}/{scope}"
    return int.from_bytes(hashlib.sha256(name.encode()).digest()[:8], "big", signed=True)


def table(tier, part):
    prefix = {"E1": "e1", "E2": "e2"}[tier]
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
    def __init__(self, committer, store):
        self.committer, self.store, self.tenant = committer, store, committer.tenant_id
        self.clock = committer.key_cache.clock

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

    def evaluate(self, snapshot: index.Snapshot, plan: lexical.Plan | e2.ExactPlan
                 ) -> index.Execution | e2.ExactExecution:
        """Internal entry point for retrieval once it has fixed its eligible population."""
        if snapshot.tenant != self.tenant:
            raise UpmsError("not_found_or_unauthorized")
        if isinstance(plan, e2.ExactPlan):
            return e2.evaluate(snapshot, plan, self)
        with psycopg.connect(self.committer.conninfo, autocommit=True) as c:
            stopped = c.execute("SELECT 1 FROM canonical.e1_pruning_incident WHERE tenant_id = %s",
                                (self.tenant,)).fetchone() is not None
        execution = snapshot.evaluate(plan, index_key=self.index_key, read=self.read, clock=self.clock,
                                      prune=not stopped, render_input=self.render_input)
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

    def schedule(self, *, span_trigger=SPAN_TRIGGER, age_trigger=AGE_TRIGGER, tier="E1", ranked=False, conn=None) -> list[dict]:
        """Catch up on each poll. Compact overlapping low-watermark delta before its bound."""
        work = []
        source = nullcontext(conn) if conn is not None else psycopg.connect(self.committer.conninfo, autocommit=True)
        with source as c:
            for scope, in c.execute("SELECT scope_id FROM canonical.scope WHERE tenant_id = %s", (self.tenant,)):
                segments = index.published(c, self.tenant, scope, tier)
                ready = _ready(c, self.tenant, scope, tier)
                live = _key_row(c, self.tenant, "scope_index", scope)
                pending = _pending(c, self.tenant, scope, tier)
                invalid = (ready is None or not segments or live is None or ready[0] != live[1]
                           or any(s.version != VERSIONS[tier] for s in segments))
                if invalid or pending:
                    mode = REBUILD
                else:
                    low = min(s.last for s in segments)
                    high = max(s.last for s in segments)
                    count, age, newest = c.execute(
                        "SELECT count(*), extract(epoch FROM clock_timestamp() - min(s.committed_at)),"
                        " max(s.commit_position)" + lexical.SURVIVING,
                        (self.tenant, scope, low + 1, 2**63 - 1)).fetchone()
                    if count >= span_trigger or (age is not None and age >= age_trigger):
                        mode = MERGE
                    elif newest is not None and newest > high:
                        mode = APPEND
                    else:
                        continue
                entry = {"scope": scope, "mode": mode, **({"tier": tier} if tier == "E2" else {})}
                if ranked:
                    first = 1 if invalid else max(s.last for s in segments) + 1
                    count, oldest = c.execute("SELECT count(*), min(s.committed_at)" + lexical.SURVIVING,
                                              (self.tenant, scope, first, 2**63 - 1)).fetchone()
                    entry.update(oldest=oldest, pending_spans=count, requested=bool(pending))
                work.append(entry)
        return work

    def pending_requests(self, conn):
        return sum(conn.execute(f"SELECT count(*) FROM {table(tier, 'rebuild')}"
                                " WHERE tenant_id = %s AND completed_at IS NULL", (self.tenant,)).fetchone()[0]
                   for tier in VERSIONS)

    def queue(self, scope, request_id, tier="E1") -> None:
        def enqueue(txn):
            c = txn.conn
            self.committer.require_local(c, scope=scope)
            queue = table(tier, "rebuild")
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
    def lane(work, lane):
        oldest = min((job for job in work if job["oldest"] is not None),
                     key=lambda job: (job["oldest"], job["scope"], job.get("tier", "E1")), default=None)
        if lane == "sweep":
            return [oldest] if oldest is not None else []
        return sorted((job for job in work if job is not oldest),
                      key=lambda job: (not job["requested"], job.get("tier", "E1"), job["scope"]))

    def request_status(self, scope, request_id, tier="E1") -> str:
        with psycopg.connect(self.committer.conninfo, autocommit=True) as c:
            row = c.execute(f"SELECT completed_at FROM {table(tier, 'rebuild')} WHERE request_id = %s"
                            " AND tenant_id = %s AND scope_id = %s", (request_id, self.tenant, scope)).fetchone()
        if row is None:
            raise UpmsError("not_found_or_unauthorized")
        return "published" if row[0] is not None else "pending"

    def begin(self, scope, mode, tier="E1") -> Job:
        def bind(txn):
            c = txn.conn
            self.committer.require_local(c, scope=scope)
            self.committer.check_open(scope)
            if c.execute("SELECT 1 FROM canonical.deletion WHERE tenant_id = %s AND state = 'purging'"
                         " AND EXISTS (SELECT 1 FROM jsonb_array_elements(units) u"
                         " WHERE u->>'scope' = %s) LIMIT 1", (self.tenant, scope)).fetchone():
                raise UpmsError("revision_conflict", reason="purge_priority")
            if self.committer.disk is not None:
                self.committer.disk.require()
            owner, barrier = c.execute(
                "SELECT s.owner, e.barrier_epoch FROM canonical.scope s JOIN canonical.epoch e"
                " USING (scope_id, tenant_id) WHERE tenant_id = %s AND scope_id = %s",
                (self.tenant, scope)).fetchone()
            prior = index.published(c, self.tenant, scope, tier)
            ready = _ready(c, self.tenant, scope, tier)
            program = VERSIONS[tier]
            version = self._ensure_key(txn, scope)
            if mode == APPEND and (not ready or not prior or ready[0] != version
                                   or any(s.version != program for s in prior)):
                raise UpmsError("revision_conflict", reason="e1_requires_rebuild")
            first = max(s.last for s in prior) + 1 if mode == APPEND else 1
            last = txn.position - 1
            manifest, identity = new_id(), new_id()
            inputs = c.execute(
                "SELECT s.revision_id, r.source_classes, r.restriction_tags, count(*)" + lexical.SURVIVING +
                " GROUP BY s.revision_id, r.source_classes, r.restriction_tags ORDER BY s.revision_id",
                (self.tenant, scope, first, last)).fetchall()
            if mode == APPEND and not inputs:
                raise UpmsError("revision_conflict", reason="e1_no_new_spans")
            classes = sorted({"M"}.union(*(set(row[1]) for row in inputs)))
            tags = sorted(set().union(*(set(row[2]) for row in inputs)))
            txn.insert("input_manifest", {
                "manifest_id": manifest, "processor_identity": "indexer",
                "input_revisions": [{"revision_id": rev, "source_classes": cls, "restriction_tags": tags}
                                    for rev, cls, tags, _ in inputs],
                "versions": {("analyzer" if tier == "E1" else "extractor"): program, "index_key": version},
                "snapshot_position": last, "input_coverage": {"spans": sum(r[3] for r in inputs)}})
            job = Job(index.Segment(identity, scope, first, last, version, program, tier=tier),
                      tuple(s.identity for s in prior), manifest, owner, classes, tags,
                      frozenset(row[0] for row in inputs), barrier, mode, txn.committed_at,
                      _pending(c, self.tenant, scope, tier) if mode == REBUILD else ())
            self._record(txn, job, identity, "uncertain")
            return job

        return self.committer.internal(bind)

    def _record(self, txn, job, identity, outcome):
        txn.insert("record", {"revision_id": identity, "logical_id": identity, "kind": "processing",
                              "home_scope": job.segment.scope, "owner": job.owner, "schema_version": 1,
                              "source_classes": job.classes, "restriction_tags": job.tags})
        txn.insert("processing", {
            "revision_id": identity,
            "processing_kind": "e1_segment" if job.segment.tier == "E1" else "e2_rule_extraction",
            "invoker": "indexer",
            "input_manifest_ref": job.manifest, "program_version": job.segment.version,
            "configuration_ref": job.mode, "outcome": outcome, "started_at": job.started_at,
            **({"output_ref": job.segment.identity, "completed_at": txn.committed_at}
               if outcome == "completed" else {})})

    def _check_barrier(self, conn, job):
        scope = job.segment.scope
        if conn.execute("SELECT barrier_epoch FROM canonical.epoch WHERE tenant_id = %s AND scope_id = %s",
                        (self.tenant, scope)).fetchone() != (job.barrier,):
            raise UpmsError("revision_conflict", reason="e1_barrier")

    def lease(self, job: Job, unit: str | None) -> lexical.Lease:
        """Only keys for the bound attempt, and only against its barrier epoch."""
        with psycopg.connect(self.committer.conninfo, autocommit=True) as c:
            self._check_barrier(c, job)
            if unit is None:
                lease = self.index_key(c, job.segment.scope, job.segment.key_version)
            else:
                if unit not in job.units:
                    raise UpmsError("forbidden", reason="index_attempt")
                lease = self._lease(_key_row(c, self.tenant, "unit_data", unit), unit)
            with lexical.statement_deadline(c, lease.deadline, self.clock):
                self._check_barrier(c, job)
            return lease

    def input_fields(self, job: Job, unit: str, offset: int) -> dict:
        if job.segment.tier != "E2" or unit not in job.units:
            raise UpmsError("forbidden", reason="index_attempt")
        # The connection can obtain these fields only after begin committed its manifest.
        with psycopg.connect(self.committer.conninfo, autocommit=True) as c:
            with c.transaction():
                c.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
                self._check_barrier(c, job)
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
        encoded = canonical.dumps({
            "tags": tags,
            "declarations": values,
            "insertions": insertions,
        })
        end = offset + FIELD_PAGE_BYTES
        if offset >= len(encoded):
            raise UpmsError("plan_invalid", reason="index_fields_offset")
        return {"chunk": encoded[offset:end].hex(), "next_offset": end if end < len(encoded) else None}

    def admit_staging(self, need: int):
        if self.committer.disk is not None:
            return self.committer.disk.staging(need)
        return nullcontext()

    def publish(self, job: Job) -> None:
        seg = job.segment
        tier = seg.tier
        body, ready, rebuild = (table(tier, part) for part in ("body", "ready", "rebuild"))

        def publish_(txn):
            c = txn.conn
            self._check_barrier(c, job)
            disk = self.committer.disk
            if disk is not None:
                disk.require()
            prior = index.published(c, self.tenant, seg.scope, tier)
            live = _key_row(c, self.tenant, "scope_index", seg.scope)
            if tuple(s.identity for s in prior) != job.prior:
                raise UpmsError("revision_conflict", reason="e1_publication")
            if live is None or live[1] != seg.key_version:
                raise UpmsError("revision_conflict", reason="e1_publication")
            # Hold staging until the publication transaction has committed.
            refs = c.execute(
                "SELECT encode(sha256(summary), 'hex'), encode(sha256(statistics), 'hex')"
                f" FROM {body} WHERE tenant_id = %s AND scope_id = %s AND segment_id = %s FOR SHARE",
                (self.tenant, seg.scope, seg.identity)).fetchone()
            if refs is None or None in refs:
                raise UpmsError("revision_conflict", reason="e1_staging")
            lease = self.index_key(c, seg.scope, seg.key_version)
            check = index.key_check(lease.use(self.clock), self.tenant, seg.scope, seg.key_version, tier)
            del lease
            if job.mode != APPEND and prior:
                c.execute("UPDATE canonical.segment SET state = 'retired' WHERE tenant_id = %s"
                          " AND segment_id = ANY(%s)", (self.tenant, list(job.prior)))
            txn.insert("segment", {"segment_id": seg.identity, "scope_id": seg.scope,
                                   "first_position": seg.first, "covered_watermark": seg.last, "tier": tier,
                                   "index_key_version": seg.key_version,
                                   ("analyzer_version" if tier == "E1" else "extractor_version"): seg.version,
                                   "state": "published", "summary_ref": refs[0], "stats_ref": refs[1]})
            c.execute(f"DELETE FROM {body} b WHERE b.tenant_id = %s AND b.scope_id = %s"
                      " AND NOT EXISTS (SELECT 1 FROM canonical.segment s WHERE s.segment_id = b.segment_id"
                      " AND s.tenant_id = b.tenant_id AND s.scope_id = b.scope_id AND s.state = 'published')",
                      (self.tenant, seg.scope))
            c.execute(f"INSERT INTO {ready} (tenant_id, scope_id, key_version, key_check)"
                      " VALUES (%s,%s,%s,%s) ON CONFLICT (tenant_id, scope_id) DO UPDATE SET"
                      " key_version = excluded.key_version, key_check = excluded.key_check",
                      (self.tenant, seg.scope, seg.key_version, check))
            self._record(txn, job, new_id(), "completed")
            if job.requests:
                c.execute(f"UPDATE {rebuild} SET completed_at = %s WHERE tenant_id = %s AND scope_id = %s"
                          " AND request_id = ANY(%s)",
                          (txn.committed_at, self.tenant, seg.scope, list(job.requests)))

        self.committer.internal(publish_)
