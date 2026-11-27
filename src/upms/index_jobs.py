"""The upmsd side of E1 jobs. The committer owns the catalog and attempt records."""
from __future__ import annotations

import hashlib
import os
from contextlib import nullcontext
from datetime import datetime
from dataclasses import asdict, dataclass

import psycopg
from cryptography.exceptions import InvalidTag

from . import analyzer, authz, canonical, crypto, e2, embedding, eq, index, lexical, rendering, similarity
from .errors import UpmsError
from .ids import new_id

APPEND, MERGE, REBUILD = "append", "merge", "rebuild"
MODES = (APPEND, MERGE, REBUILD)
VERSIONS = {"E1": analyzer.VERSION, "E2": eq.VERSION, "A": embedding.SERVED.identity}
VERSION_FIELD = {"E1": "analyzer_version", "E2": "extractor_version", "A": "embedding_version"}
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
    selected: tuple[str, ...] = ()
    excluded: tuple[str, ...] = ()
    carry: tuple[index.Segment, ...] = ()

    def descriptor(self) -> dict:
        s = self.segment
        return {"identity": s.identity, "scope": s.scope, "first": s.first, "last": s.last,
                "key_version": s.key_version, "version": s.version,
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
    def __init__(self, committer, store, *, model_directory=None, hook=None, served=embedding.SERVED):
        self.committer, self.store, self.tenant = committer, store, committer.tenant_id
        # The embedding version the instance's retrieval configuration serves (D4 §9.7 item 6):
        # scheduling, building and coverage all follow it (F-I11A-01).
        self.served = served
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

    def retire_abandoned_a(self, txn, scope):
        txn.conn.execute(
            "UPDATE canonical.key_inventory k SET state = 'retired', unused_position = %s"
            " FROM canonical.record r JOIN canonical.processing p USING (tenant_id, revision_id)"
            " WHERE k.tenant_id = %s AND k.key_kind = 'segment' AND k.state = 'live'"
            " AND k.tenant_id = r.tenant_id AND k.subject_ref = r.revision_id AND r.home_scope = %s"
            " AND p.processing_kind = 'embedding'"
            " AND NOT EXISTS (SELECT 1 FROM canonical.segment s WHERE s.tenant_id = k.tenant_id"
            " AND s.segment_id = k.subject_ref AND s.state = 'published')",
            (txn.position, self.tenant, scope))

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

    def schedule(self, *, span_trigger=SPAN_TRIGGER, age_trigger=AGE_TRIGGER, tier="E1", ranked=False, conn=None) -> list[dict]:
        """Catch up on each poll. Compact overlapping low-watermark delta before its bound."""
        work = []
        source = nullcontext(conn) if conn is not None else psycopg.connect(self.committer.conninfo, autocommit=True)
        with source as c:
            for scope, in c.execute("SELECT scope_id FROM canonical.scope WHERE tenant_id = %s", (self.tenant,)):
                if tier == "A":
                    if not self.model_directory or embedding.policy(c, self.tenant, scope) is None:
                        continue
                    segments = [seg for seg in index.published(c, self.tenant, scope, tier)
                                if seg.version == self.served.identity]
                    ready = scope in similarity.ready_scopes(c, self.tenant, self.served)
                    invalid = not ready
                else:
                    segments = index.published(c, self.tenant, scope, tier)
                    ready = _ready(c, self.tenant, scope, tier)
                    live = _key_row(c, self.tenant, "scope_index", scope)
                    invalid = (ready is None or not segments or live is None or ready[0] != live[1]
                               or any(s.version != VERSIONS[tier] for s in segments))
                pending = _pending(c, self.tenant, scope, tier)
                selection = lexical.SURVIVING
                if tier == "A":
                    selection += " AND ren.revision_id IS NULL"
                if invalid or pending:
                    mode = REBUILD
                else:
                    low = min(s.last for s in segments)
                    high = max(s.last for s in segments)
                    count, age, newest = c.execute(
                        "SELECT count(*), extract(epoch FROM clock_timestamp() - min(s.committed_at)),"
                        " max(s.commit_position)" + selection,
                        (self.tenant, scope, low + 1, 2**63 - 1)).fetchone()
                    if count >= span_trigger or (age is not None and age >= age_trigger):
                        mode = MERGE
                    elif newest is not None and newest > high:
                        mode = APPEND
                    else:
                        continue
                entry = {"scope": scope, "mode": mode, **({"tier": tier} if tier != "E1" else {}),
                         **({"embedding_version": self.served.number} if tier == "A" else {})}
                if ranked:
                    first = 1 if invalid else max(s.last for s in segments) + 1
                    count, oldest = c.execute("SELECT count(*), min(s.committed_at)" + selection,
                                              (self.tenant, scope, first, 2**63 - 1)).fetchone()
                    entry.update(oldest=oldest, pending_spans=count, requested=bool(pending))
                work.append(entry)
        return work

    def unprocessed_embeddings(self, conn):
        ready = similarity.ready_scopes(conn, self.tenant, self.served) if self.model_directory else set()
        pending = 0
        for scope, in conn.execute("SELECT scope_id FROM canonical.scope WHERE tenant_id = %s", (self.tenant,)):
            high = 0
            if scope in ready:
                high = max(seg.last for seg in index.published(conn, self.tenant, scope, "A")
                           if seg.version == self.served.identity)
            count, = conn.execute(
                "SELECT count(*)" + lexical.SURVIVING +
                " AND (s.commit_position > %s OR EXISTS (SELECT 1 FROM serving.a_unprocessed u"
                " WHERE u.tenant_id = s.tenant_id AND u.scope_id = r.home_scope"
                " AND u.revision_id = s.revision_id AND u.embedding_version = %s))"
                " AND ren.revision_id IS NULL",
                (self.tenant, scope, 1, 2**63 - 1, high, self.served.identity)).fetchone()
            pending += count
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
    def lane(work, lane):
        oldest = min((job for job in work if job["oldest"] is not None),
                     key=lambda job: (job["oldest"], job["scope"], job.get("tier", "E1")), default=None)
        if lane == "sweep":
            return [oldest] if oldest is not None else []
        return sorted((job for job in work if job is not oldest),
                      key=lambda job: (job.get("tier") == "A", not job["requested"],
                                       job.get("tier", "E1"), job["scope"]))

    def request_status(self, scope, request_id, tier="E1") -> str:
        with psycopg.connect(self.committer.conninfo, autocommit=True) as c:
            row = c.execute(f"SELECT completed_at FROM {table(tier, 'rebuild')} WHERE request_id = %s"
                            " AND tenant_id = %s AND scope_id = %s", (request_id, self.tenant, scope)).fetchone()
        if row is None:
            raise UpmsError("not_found_or_unauthorized")
        return "published" if row[0] is not None else "pending"

    def begin(self, scope, mode, tier="E1", embedding_version=1) -> Job:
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
            if tier == "A":
                return self._begin_a(txn, scope, mode, embedding.VERSIONS[embedding_version], owner, barrier)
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
            excluded = ()
            if tier == "E2":
                # A record whose tags no reader can satisfy is left out of E2, as A leaves out what it
                # may not process: the segment's tag union (core §7.4) then holds only tags some
                # reader satisfies, so one hidden record never makes the segment unavailable to
                # every reader, and coverage shows nothing of it (R8-2; F-46 item 2, T148).
                excluded = tuple(sorted(row[0] for row in inputs if not set(row[2]) <= set(authz.TAG_SEMANTICS)))
                inputs = [row for row in inputs if row[0] not in excluded]
            classes = sorted({"M"}.union(*(set(row[1]) for row in inputs)))
            tags = sorted(set().union(*(set(row[2]) for row in inputs)))
            coverage = {"spans": sum(r[3] for r in inputs)}
            if tier == "E2":
                coverage.update({"excluded_count": len(excluded),
                                 "excluded": [{"revision_id": rev, "reason": "tags_unsatisfiable"} for rev in excluded]})
            txn.insert("input_manifest", {
                "manifest_id": manifest, "processor_identity": "indexer",
                "input_revisions": [{"revision_id": rev, "source_classes": cls, "restriction_tags": tags}
                                    for rev, cls, tags, _ in inputs],
                "versions": {("analyzer" if tier == "E1" else "extractor"): program, "index_key": version},
                "snapshot_position": last, "input_coverage": coverage})
            job = Job(index.Segment(identity, scope, first, last, version, program, tier=tier),
                      tuple(s.identity for s in prior), manifest, owner, classes, tags,
                      frozenset(row[0] for row in inputs), barrier, mode, txn.committed_at,
                      _pending(c, self.tenant, scope, tier) if mode == REBUILD else (), excluded=excluded)
            self._record(txn, job, identity, "uncertain")
            return job

        return self.committer.internal(bind)

    def _begin_a(self, txn, scope, mode, version, owner, barrier):
        conn = txn.conn
        policy = embedding.policy(conn, self.tenant, scope)
        if not self.model_directory or policy is None:
            raise UpmsError("processor_ineligible")
        if conn.execute("SELECT 1 FROM serving.a_cleanup WHERE tenant_id = %s AND scope_id = %s"
                        " UNION ALL SELECT 1 FROM serving.a_rewrite WHERE tenant_id = %s AND scope_id = %s LIMIT 1",
                        (self.tenant, scope, self.tenant, scope)).fetchone():
            raise UpmsError("processing_deferred", reason="purge_priority")
        prior = tuple(s for s in index.published(conn, self.tenant, scope, "A") if s.version == version.identity)
        sizes = dict(conn.execute(
            "SELECT segment_id, octet_length(postings) FROM serving.a_body"
            " WHERE tenant_id = %s AND scope_id = %s AND segment_id = ANY(%s)"
            " AND summary IS NOT NULL AND statistics IS NOT NULL",
            (self.tenant, scope, [segment.identity for segment in prior])))
        complete = len(sizes) == len(prior)
        if mode == APPEND and (not prior or not complete or not conn.execute(
                "SELECT 1 FROM serving.a_ready WHERE tenant_id = %s AND scope_id = %s AND embedding_version = %s",
                (self.tenant, scope, version.identity)).fetchone()):
            raise UpmsError("revision_conflict", reason="embedding_requires_rebuild")
        # Only a scheduled MERGE carries vectors forward. An explicit REBUILD re-embeds from
        # the fidelity plane (D4 §9.5, F-C10B-R02), so a damaged prior body cannot block it.
        carry = prior if mode == MERGE and complete else ()
        if carry and sum(sizes.values()) > similarity.MAX_BODY_BYTES:
            # Refuse before committing a manifest, attempt or key (F-C10B-R03); the
            # scheduler then appends while bounded replacement is owed (16c).
            raise UpmsError("processing_deferred", reason="embedding_segment_full")
        high = max((seg.last for seg in prior), default=0) if carry or mode == APPEND else 0
        first = high + 1 if mode == APPEND else 1
        last = txn.position - 1
        spans = lexical.spans(conn, self.tenant, scope, 1, last)
        if not version.renderings:
            spans = [span for span in spans if span.original_revision is None]
        units = {span.revision: span for span in spans}
        rows = {rev: (classes, tags) for rev, classes, tags in conn.execute(
            "SELECT revision_id, source_classes, restriction_tags FROM canonical.record"
            " WHERE tenant_id = %s AND home_scope = %s AND revision_id = ANY(%s)",
            (self.tenant, scope, list(units)))}
        if set(rows) != set(units):
            raise UpmsError("payload_unavailable", reason="embedding_dependency")
        excluded = {rev for rev, (_, tags) in rows.items() if not set(tags) <= embedding.SATISFIED_TAGS}
        excluded.update(rev for rev, span in units.items()
                        if span.original_revision is not None and
                        (span.original_revision not in units or span.original_revision in excluded))
        selected = tuple(rev for rev, span in units.items()
                         if rev not in excluded and span.position > high)
        if mode == APPEND and not any(span.position > high for span in spans):
            raise UpmsError("revision_conflict", reason="embedding_no_new_spans")
        parents = {units[rev].original_revision for rev in selected if units[rev].original_revision is not None}
        selected_set = set(selected)
        model_inputs = selected_set | parents
        carried_inputs = {rev for rev, span in units.items()
                          if carry and span.position <= high and rev not in excluded} - model_inputs
        inputs = model_inputs | carried_inputs
        manifest = new_id()
        rendered = {rev for rev in selected if units[rev].original_revision is not None}
        txn.insert("input_manifest", {
            "manifest_id": manifest, "processor_identity": embedding.PROCESSOR,
            "versions": {"embedding": version.identity, "model": version.model_hash,
                         "tokenizer": version.tokenizer_hash},
            "input_revisions": [{"revision_id": rev, "source_classes": rows[rev][0],
                                 "restriction_tags": rows[rev][1],
                                 "fields": (["a_vector"] if rev in carried_inputs else ["edits"] if rev in rendered
                                            else ["payload", "channel", "heading_path"] if version.header_maximum
                                            else ["payload"])}
                                for rev in sorted(inputs)],
            "policy_refs": [str(policy)], "snapshot_position": last,
            "input_coverage": {"spans": sum(span.revision in selected_set for span in spans),
                               "placement_fields": ["revision", "spans"],
                               "excluded_count": len(excluded),
                               "carried_segments": [seg.identity for seg in carry],
                               "excluded": [{"revision_id": rev, "reason": "processor_ineligible"}
                                            for rev in sorted(excluded)]},
        })
        self.retire_abandoned_a(txn, scope)
        identity = self.new_segment_key_id(txn, scope)
        job = Job(index.Segment(identity, scope, first, last, 1, version.identity, tier="A"),
                  tuple(seg.identity for seg in prior), manifest, owner,
                  sorted({"M"}.union(*(set(rows[rev][0]) for rev in inputs))),
                  sorted(set().union(*(set(rows[rev][1]) for rev in inputs))), frozenset(model_inputs),
                  barrier, mode, txn.committed_at,
                  _pending(conn, self.tenant, scope, "A") if mode == REBUILD and version == self.served else (),
                  selected, tuple(sorted(excluded)), carry)
        self._record(txn, job, identity, "uncertain")
        return job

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
            return self._field_page({"selected": job.selected, "excluded": job.excluded,
                                     "carry": [asdict(seg) for seg in job.carry]}, offset)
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

    def publish(self, job: Job, skipped=()) -> None:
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
            if tier == "A":
                prior = [s for s in prior if s.version == seg.version]
                live = _key_row(c, self.tenant, "segment", seg.identity)
            else:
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
            if tier != "A":
                lease = self.index_key(c, seg.scope, seg.key_version)
                check = index.key_check(lease.use(self.clock), self.tenant, seg.scope, seg.key_version, tier)
                del lease
            if job.mode != APPEND and prior:
                c.execute("UPDATE canonical.segment SET state = 'retired' WHERE tenant_id = %s"
                          " AND segment_id = ANY(%s)", (self.tenant, list(job.prior)))
                if tier == "A":
                    self.retire_segment_keys(txn, job.prior)
            if tier == "A" and self.hook is not None:
                self.hook("segment.mid_publish")
            txn.insert("segment", {"segment_id": seg.identity, "scope_id": seg.scope,
                                   "first_position": seg.first, "covered_watermark": seg.last, "tier": tier,
                                   "index_key_version": seg.key_version,
                                   VERSION_FIELD[tier]: seg.version,
                                   "state": "published", "summary_ref": refs[0], "stats_ref": refs[1]})
            c.execute(f"DELETE FROM {body} b WHERE b.tenant_id = %s AND b.scope_id = %s"
                      " AND NOT EXISTS (SELECT 1 FROM canonical.segment s WHERE s.segment_id = b.segment_id"
                      " AND s.tenant_id = b.tenant_id AND s.scope_id = b.scope_id AND s.state = 'published')",
                      (self.tenant, seg.scope))
            if tier == "A":
                c.execute(f"INSERT INTO {ready} (tenant_id, scope_id, embedding_version)"
                          " VALUES (%s,%s,%s) ON CONFLICT DO NOTHING", (self.tenant, seg.scope, seg.version))
            else:
                c.execute(f"INSERT INTO {ready} (tenant_id, scope_id, key_version, key_check)"
                          " VALUES (%s,%s,%s,%s) ON CONFLICT (tenant_id, scope_id) DO UPDATE SET"
                          " key_version = excluded.key_version, key_check = excluded.key_check",
                          (self.tenant, seg.scope, seg.key_version, check))
            if tier == "A":
                coverage = self._embedding_coverage(c, job, skipped)
                self._record(txn, job, new_id(), "completed", coverage)
            else:
                self._record(txn, job, new_id(), "completed")
            if job.requests:
                c.execute(f"UPDATE {rebuild} SET completed_at = %s WHERE tenant_id = %s AND scope_id = %s"
                          " AND request_id = ANY(%s)",
                          (txn.committed_at, self.tenant, seg.scope, list(job.requests)))

        self.committer.internal(publish_)

    def _embedding_coverage(self, conn, job, skipped):
        seg = job.segment
        selected = set(job.selected)
        if any(ref not in selected for ref, _ in skipped):
            raise UpmsError("forbidden", reason="index_attempt")
        identity = (self.tenant, seg.scope, seg.version)
        conn.execute("DELETE FROM serving.a_unprocessed WHERE tenant_id = %s AND scope_id = %s"
                     " AND embedding_version = %s AND revision_id = ANY(%s)", (*identity, list(job.selected)))
        unprocessed = {ref: "processor_ineligible" for ref in job.excluded}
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
