"""Durable deletion work, independent of indexing and segment merging."""
from __future__ import annotations

from contextlib import nullcontext
from dataclasses import dataclass, replace
from datetime import timedelta
from time import monotonic

import psycopg
from cryptography.exceptions import InvalidTag
from psycopg.types.json import Jsonb

from . import archive, crypto, deletion, e2, gateb_entry, index, keys, lexical, similarity
from . import mirror
from .errors import UpmsError
from .ids import new_id
from .index_jobs import VERSION_FIELD, table, worker_lock
from .objectstore import ObjectUnavailable
from .outbox import Consumer, Unfinished

LIVE_STATES = ("requested", "serving_blocked", "purging", "purge_failed")
CLEANUP_BATCH = 1024
CUSTODY_BATCH = 16
SCHEDULE_BATCH = 16
TICK_INTERVAL = 0.25
RETRY_DELAY = 1 + TICK_INTERVAL
# Leave a full hour for maintenance before the oldest pending barrier's deadline.
ADMISSION_MARGIN = timedelta(hours=1)
_DEFERRED = object()
_LOG_REASONS = frozenset({
    "body_missing", "copy_pending", "decision_missing", "embedding_segment", "key", "key_deadline",
    "key_statement_timeout", "kms", "payload_integrity", "payload_io",
    "maintenance", "migration_pending", "registry_unreadable", "migration_definition_changed",
    "upgrade_interrupted", "gate_b_observation_unproved", "mirror", "work_budget",
})


def error_diagnostic(error, **context):
    fields = {"kind": type(error).__name__, **context}
    if isinstance(error, UpmsError):
        fields["code"] = error.code
        reason = error.fields.get("reason")
        if isinstance(reason, str) and reason in _LOG_REASONS:
            fields["reason"] = reason
    return fields


@dataclass(frozen=True)
class _CleanedBatch:
    # One formerly pending unit witnesses the atomic update of this batch.
    revision: str


class DamagedPostings(Exception):
    """Stored postings could not be read with a live index key."""


def held_scopes(conn, tenant):
    return {scope for scope, in conn.execute(
        "SELECT jsonb_object_keys(barrier_cutoff) FROM canonical.deletion"
        " WHERE tenant_id = %s AND state = 'purging'", (tenant,))}


def admission(conn, tenant):
    if conn.execute(
            "SELECT 1 FROM canonical.deletion WHERE tenant_id = %s AND state = ANY(%s)"
            " AND state <> 'purge_failed'"
            " AND barrier_at + %s <= statement_timestamp()"
            " AND barrier_at + %s > statement_timestamp() LIMIT 1",
            (tenant, list(LIVE_STATES), deletion.LIVE_TARGET - ADMISSION_MARGIN,
             deletion.LIVE_TARGET)).fetchone():
        raise UpmsError("capture_rejected", reason="purge_backpressure")


def debt(conn, tenant):
    bytes_, segments = conn.execute(
        """WITH pending AS (
             SELECT d.units, d.rewrite_segments FROM canonical.deletion d
             WHERE d.tenant_id = %s AND d.state = ANY(%s)),
           refs AS (SELECT DISTINCT unit->>'ref' ref FROM pending, jsonb_array_elements(units) unit),
           segments AS (SELECT jsonb_array_elements_text(rewrite_segments) id FROM pending
                        UNION SELECT segment_id FROM serving.a_rewrite WHERE tenant_id = %s),
           bodies AS (
             SELECT segment_id, octet_length(postings)::bigint + coalesce(octet_length(summary), 0)
                + coalesce(octet_length(statistics), 0) size FROM serving.e1_body WHERE tenant_id = %s
             UNION ALL
             SELECT segment_id, octet_length(postings)::bigint + coalesce(octet_length(summary), 0)
                + coalesce(octet_length(statistics), 0) size FROM serving.e2_body WHERE tenant_id = %s
             UNION ALL
             SELECT segment_id, octet_length(postings)::bigint + coalesce(octet_length(summary), 0)
                + coalesce(octet_length(statistics), 0) size FROM serving.a_body WHERE tenant_id = %s)
           SELECT coalesce((SELECT sum(payload_bytes) FROM canonical.event e
                           JOIN refs ON refs.ref = e.revision_id WHERE e.tenant_id = %s), 0) +
                  coalesce((SELECT sum(size) FROM bodies JOIN segments ON segments.id = bodies.segment_id), 0),
                  (SELECT count(*) FROM bodies JOIN segments ON segments.id = bodies.segment_id)""",
        (tenant, list(LIVE_STATES), tenant, tenant, tenant, tenant, tenant)).fetchone()
    waiting = conn.execute(
        "SELECT count(*) FROM canonical.deletion d CROSS JOIN LATERAL jsonb_array_elements(d.units) unit"
        " WHERE d.tenant_id = %s AND d.state = ANY(%s) AND d.purged_position IS NULL"
        " AND (SELECT replica_enabled FROM canonical.backup_config WHERE tenant_id = d.tenant_id"
        "      ORDER BY revision_no DESC LIMIT 1)", (tenant, list(LIVE_STATES))).fetchone()[0]
    return {"bytes": int(bytes_), "segments": segments, "mirror_objects": waiting}


def rewrite_postings(postings, surviving):
    """Retain the original keyed term and locator format for each surviving entry."""
    kept = {}
    for term, entries in postings.items():
        filtered = [entry for entry in entries if (entry[0], entry[1]) in surviving]
        if filtered:
            kept[term] = filtered
    return kept


def _remove_deleted_referents(conn, tenant, segment, key, postings):
    """Remove only declaration locators to deleted sources, preserving hash collisions."""
    deleted = conn.execute(
        "SELECT d.revision_id, d.declaration_no, d.referent_ref"
        " FROM canonical.declaration d JOIN canonical.record r USING (tenant_id, revision_id)"
        " WHERE d.tenant_id = %s AND r.home_scope = %s AND r.commit_position BETWEEN %s AND %s"
        " AND EXISTS (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = d.tenant_id"
        " AND t.logical_or_revision_id = d.referent_ref)",
        (tenant, segment.scope, segment.first, segment.last))
    for revision, declaration, ref in deleted:
        term = e2.term_hash(key, "referent", ref, segment.version)
        entries = postings.get(term, ())
        if entries:
            kept = [entry for entry in entries if not (len(entry) == 3 and entry[0] == revision
                                                       and entry[2] == declaration)]
            if kept:
                postings[term] = kept
            else:
                del postings[term]


def _rewrite(txn, jobs, identity):
    conn, tenant = txn.conn, txn.tenant_id
    row = conn.execute(
        "SELECT segment_id, scope_id, first_position, covered_watermark, index_key_version,"
        " coalesce(analyzer_version, extractor_version, embedding_version), summary_ref, stats_ref, tier, span_ranges, rebuild_cut, scan, continuation, span_count, analysis_generations, windowed_renderings, state"
        " FROM canonical.segment WHERE tenant_id = %s AND segment_id = %s AND state IN ('published','building')",
        (tenant, identity)).fetchone()
    if row is None:
        return
    previous = index.Segment(*row[:-1])
    building = row[-1] == "building"
    relation = table(previous.tier, "body")
    unbacked = not building and previous.tier == "A" and similarity.unbacked_parts(conn, tenant, (previous,))
    old = None if building or unbacked else conn.execute(
        f"SELECT postings, summary, statistics FROM {relation} WHERE tenant_id = %s AND segment_id = %s",
        (tenant, identity)).fetchone()
    rewritten = None
    kind = "missing_body_or_wrap" if unbacked else "missing_body"
    if old is not None:
        try:
            if previous.tier == "A":
                # Roll back the replacement key if reading the old body fails.
                with conn.transaction():
                    rewritten = similarity.rewrite(jobs, txn, previous, old)
            else:
                rewritten = _rewrite_exact(txn, jobs, previous, old)
        except (DamagedPostings, similarity.DamagedBody) as error:
            kind = type(error).__name__
    if rewritten is None:
        # A part with no usable body has no replacement. Reoffer its inputs.
        pieces = (previous,)
        if previous.tier == "A":
            catalog = index.segments(conn, tenant, previous.scope, "A", row[-1])
            lost = similarity.stream_closure(catalog, {identity})
            pieces = [part for part in catalog if part.identity in lost]
        jobs.discard_pieces(txn, previous.scope, previous.tier, pieces)
        if not building:
            jobs.rewind_scan(txn, previous.scope, previous.tier, previous.version, min(part.first for part in pieces))
        return (pieces, kind) if not building else None
    replacement, bodies = rewritten
    spans = lexical.spans(conn, tenant, previous.scope, previous.first, previous.last)
    survivors = index.coverage(spans, (previous,))[0][previous.identity]
    conn.execute(f"INSERT INTO {relation} (segment_id, tenant_id, scope_id, postings, summary, statistics)"
                 " VALUES (%s,%s,%s,%s,%s,%s)", (replacement.identity, tenant, previous.scope, *bodies))
    conn.execute("UPDATE canonical.segment SET state = 'retired' WHERE tenant_id = %s AND segment_id = %s",
                 (tenant, identity))
    txn.insert("segment", {"segment_id": replacement.identity, "scope_id": previous.scope,
                           "first_position": previous.first, "covered_watermark": previous.last,
                           "index_key_version": previous.key_version, "tier": previous.tier, "state": "published",
                           VERSION_FIELD[previous.tier]: previous.version,
                           "summary_ref": index.digest(bodies[1]), "stats_ref": index.digest(bodies[2]),
                           "span_ranges": Jsonb(index.span_ranges(span.ref for span in survivors)),
                           "span_count": len(survivors), "windowed_renderings": previous.windowed_renderings,
                           "analysis_generations": Jsonb(index.analysis_generations(survivors)
                                                         if previous.tier != "A" else None),
                           "continuation": Jsonb(previous.continuation if any(
                               list(s.ref) == previous.continuation[:2] for s in spans if previous.continuation) else None)})
    conn.execute(f"DELETE FROM {relation} WHERE tenant_id = %s AND segment_id = %s", (tenant, identity))
    jobs.retire_segment_keys(txn, [identity])


def _read_postings(tenant, previous, lease, clock, sealed, surviving):
    key = lease.use(clock)
    try:
        postings = index.decode(tenant, previous, index.POSTINGS, key, sealed)
        if not isinstance(postings, dict):
            raise ValueError("invalid postings map")
        for entries in postings.values():
            if not isinstance(entries, list):
                raise ValueError("invalid postings list")
            for entry in entries:
                if (not isinstance(entry, list) or len(entry) < 2 or not isinstance(entry[0], str)
                        or type(entry[1]) is not int
                        or (len(entry) != 3 if previous.tier == "E1" else len(entry) not in (2, 3, 4))):
                    raise ValueError("invalid posting locator")
        return rewrite_postings(postings, surviving)
    except (InvalidTag, ValueError, RecursionError):
        lease.use(clock)
        raise DamagedPostings() from None


def _rewrite_exact(txn, jobs, previous, old):
    conn, tenant = txn.conn, txn.tenant_id
    lease = jobs.index_key(conn, previous.scope, previous.key_version, fresh=True)
    with lexical.statement_deadline(conn, lease.deadline, jobs.clock):
        spans = lexical.spans(conn, tenant, previous.scope, previous.first, previous.last)
        surviving = {span.ref for span in index.coverage(spans, (previous,))[0][previous.identity]}
        key = lease.use(jobs.clock)
        postings = _read_postings(tenant, previous, lease, jobs.clock, old[0], surviving)
        if previous.tier == "E2":
            _remove_deleted_referents(conn, tenant, previous, key, postings)
        stats = {"spans": len(surviving)}
        if previous.tier == "E1":
            stats["document_frequencies"] = {term: len(entries) for term, entries in postings.items()}
        else:
            stats["identifiers"] = sum(map(len, postings.values()))
        replacement = replace(previous, identity=new_id())
        bodies = [index.encode(tenant, replacement, part, key, value) for part, value in
                  ((index.POSTINGS, postings), (index.SUMMARY, sorted(postings)), (index.STATISTICS, stats))]
        lease.use(jobs.clock)
    return replacement, bodies


def _clean_fields(txn, refs):
    conn, tenant = txn.conn, txn.tenant_id
    results = [result for result, in conn.execute(
        "UPDATE canonical.result_record SET sealed = NULL, deletion_binding = NULL, related_revisions = '[]'"
        " WHERE tenant_id = %s AND related_revisions ?| %s RETURNING result_id", (tenant, refs))]
    for name in ("a_label", "a_unprocessed", "index_retry"):
        conn.execute(f"DELETE FROM serving.{name} WHERE tenant_id = %s AND revision_id = ANY(%s)",
                     (tenant, refs))
    # Renderings reference spans, and context frames reference events.
    for table_name in ("rendering", "declaration", "context_frame", "span", "event", "coordination"):
        conn.execute(f"DELETE FROM canonical.{table_name} WHERE tenant_id = %s AND revision_id = ANY(%s)",
                     (tenant, refs))
    conn.execute("UPDATE canonical.key_registry_entry SET identifier_hmac = NULL, sealed = NULL,"
                 " system = NULL, payload_bytes = 0 WHERE tenant_id = %s AND revision_id = ANY(%s)",
                 (tenant, refs))
    conn.execute("DELETE FROM upms_meta.lifecycle_stage WHERE tenant_id = %s AND revision_id = ANY(%s)",
                 (tenant, refs))
    for ref in results:
        txn._committer.key_cache.drop_subject(ref)
    conn.execute(
        "UPDATE canonical.key_inventory SET state = 'destroy_pending', unused_position = %s,"
        " wrapped_key = ''::bytea, wrapped_removed_position = %s"
        " WHERE tenant_id = %s AND key_kind = 'unit_data' AND state IN ('live','retired')"
        " AND subject_ref = ANY(%s)", (txn.position, txn.position, tenant, refs + results))


def _step(txn, jobs, store, row, hook):
    conn, tenant = txn.conn, txn.tenant_id
    identity = row["deletion_id"]
    if archive.pinned(conn, tenant):
        return _DEFERRED
    # No cleanup may claim replica completion before the mirror/replay owners exist.
    config = conn.execute("SELECT replica_enabled FROM canonical.backup_config WHERE tenant_id = %s"
                          " ORDER BY revision_no DESC LIMIT 1", (tenant,)).fetchone()
    secondary = mirror.pending_copy(txn._committer)
    if config == (True,) and secondary is None:
        return _DEFERRED
    if row["purged_position"] is not None:
        # The committer's transaction admission has checked replay of the
        # earlier purge commit. Publish that evidence in a separate commit.
        surfaces = [s for s in row["surfaces"] if s["surface"] != "standby"]
        if secondary is not None:
            surfaces.append({"surface": "standby", "state": "complete",
                             "position": row["purged_position"], "committed_at": deletion._utc(txn.committed_at)})
        conn.execute("UPDATE canonical.deletion SET state = 'purged_live', surfaces = %s"
                     " WHERE tenant_id = %s AND deletion_id = %s", (Jsonb(surfaces), tenant, identity))
        return
    scopes = set(row["barrier_cutoff"])
    for scope in sorted(scopes):
        for tier in VERSION_FIELD:
            if not conn.execute("SELECT pg_try_advisory_xact_lock(%s)",
                                (worker_lock(tenant, scope, tier),)).fetchone()[0]:
                return _DEFERRED
    if row["rewrite_segments"]:
        segment, *rest = row["rewrite_segments"]
        discarded = _rewrite(txn, jobs, segment)
        hook("purge.mid_rewrite")
        conn.execute("UPDATE canonical.deletion SET rewrite_segments = %s WHERE tenant_id = %s AND deletion_id = %s",
                     (Jsonb(rest), tenant, identity))
        return discarded
    batch = conn.execute(
        "SELECT u.revision_id, u.ctid::text FROM canonical.deletion_unit u"
        " WHERE u.tenant_id = %s AND u.deletion_id = %s"
        " AND u.pending AND NOT EXISTS (SELECT 1 FROM canonical.rendering r"
        " WHERE r.tenant_id = u.tenant_id AND r.of_revision = u.revision_id)"
        " ORDER BY u.revision_id LIMIT %s FOR UPDATE OF u", (tenant, identity, CLEANUP_BATCH)).fetchall()
    refs = [ref for ref, _ in batch]
    wrappers = conn.execute(
        "SELECT DISTINCT scope_key_ref FROM canonical.key_inventory WHERE tenant_id = %s"
        " AND key_kind = 'unit_data' AND subject_ref = ANY(%s) AND state <> 'destroyed'", (tenant, refs))
    for wrapper, in wrappers:
        txn._committer.kms.has_scope_key(wrapper)
    # With the worker excluded, every unpublished body in the affected scopes is
    # either a failed attempt or an obsolete output. Rebuild selects fresh inputs.
    for tier in VERSION_FIELD:
        conn.execute(f"DELETE FROM {table(tier, 'body')} b WHERE b.tenant_id = %s AND b.scope_id = ANY(%s)"
                     " AND NOT EXISTS (SELECT 1 FROM canonical.segment s WHERE s.tenant_id = b.tenant_id"
                     " AND s.segment_id = b.segment_id AND s.state IN ('published','building'))", (tenant, sorted(scopes)))
    for scope in scopes:
        jobs.retire_abandoned_a(txn, scope)
    if secondary is not None:
        try:
            hook("purge.before_mirror")
            mirror.purge(secondary, set(refs))
        except (OSError, ObjectUnavailable) as error:
            raise UpmsError("payload_unavailable", reason="mirror") from error
    store.purge(set(refs))
    _clean_fields(txn, refs)
    # A large array of revisions can make the generic UPDATE plan rescan the
    # whole deletion. The row locks keep these tuple locations valid until
    # this transaction updates them or rolls back.
    conn.execute("UPDATE canonical.deletion_unit SET pending = false WHERE ctid = ANY(%s::tid[])",
                 ([location for _, location in batch],))
    if conn.execute(
            "SELECT 1 FROM canonical.deletion_unit WHERE tenant_id = %s AND deletion_id = %s"
            " AND pending LIMIT 1", (tenant, identity)).fetchone():
        return _CleanedBatch(refs[0]) if refs else None
    surfaces = [{"surface": s["surface"], "state": "complete", "committed_at": deletion._utc(txn.committed_at)}
                for s in row["surfaces"] if s["surface"] != "keys"]
    if not any(s["surface"] == "result_records" for s in surfaces):
        surfaces.append({"surface": "result_records", "state": "complete",
                         "committed_at": deletion._utc(txn.committed_at)})
    surfaces += [{"surface": "keys", "state": "destroy_pending"},
                 {"surface": "logs", "state": "content_free"}]
    state = "purged_live"
    if secondary is not None:
        at = deletion._utc(txn.committed_at)
        surfaces = [s for s in surfaces if s["surface"] not in deletion.REPLICA_SURFACES]
        surfaces.extend({"surface": name, "state": "complete", "committed_at": at}
                        for name in ("mirror", "mirror_staging"))
        surfaces.append({"surface": "standby", "state": "pending", "position": txn.position})
        state = "purging"
    conn.execute("UPDATE canonical.deletion SET state = %s, purged_position = %s, surfaces = %s"
                 " WHERE tenant_id = %s AND deletion_id = %s", (state, txn.position, Jsonb(surfaces), tenant, identity))


def resynchronized(committer, *, verify):
    """Record exits for disabled copies after mirror purge and standby replay."""
    secondary = mirror.pending_copy(committer)
    if secondary is None:
        return
    from .replica import custody_window

    tenant = committer.tenant_id
    with psycopg.connect(committer.conninfo, autocommit=True) as conn:
        window = custody_window(conn, tenant)
        disabled_at, verified_at, _ = window
        if disabled_at is None:
            return
        ids = [ref for ref, in conn.execute(
            "SELECT deletion_id FROM canonical.deletion WHERE tenant_id = %s"
            " AND purged_position IS NOT NULL AND state IN ('purged_live', 'managed_complete', 'complete')",
            (tenant,))]
        pending = [identity for identity in ids if any(
            item["may_exist"] for item in deletion.secondary_copies(
                conn, tenant, deletion._row(conn, tenant, identity), window=window))]
    mark_verified = disabled_at is not None and verified_at is None
    if not pending and not mark_verified:
        return
    if not verify():
        return

    def record(txn):
        active = mirror.pending_copy(committer)
        if active is None:
            return
        for identity in pending:
            row = deletion._row(txn.conn, tenant, identity)
            names = {copy["target"] for copy in deletion.secondary_copies(txn.conn, tenant, row, window=window)
                     if copy["may_exist"]}
            units = {unit["ref"] for unit in row["units"]}
            if names.intersection(("mirror", "mirror_staging")) and active.has_copy(units):
                names.difference_update(("mirror", "mirror_staging"))
            if not names:
                continue
            surfaces = [s for s in row["surfaces"] if s["surface"] not in names]
            surfaces.extend({"surface": name, "state": "complete", "position": row["purged_position"],
                             "committed_at": deletion._utc(txn.committed_at)} for name in sorted(names))
            txn.conn.execute("UPDATE canonical.deletion SET surfaces = %s WHERE tenant_id = %s AND deletion_id = %s",
                             (Jsonb(surfaces), tenant, identity))
        if mark_verified:
            txn.conn.execute(
                "INSERT INTO upms_meta.replica_resync (tenant_id, disable_position, verified_position)"
                " VALUES (%s, %s, %s) ON CONFLICT (tenant_id) DO UPDATE SET"
                " disable_position = EXCLUDED.disable_position, verified_position = EXCLUDED.verified_position"
                " WHERE replica_resync.disable_position < EXCLUDED.disable_position",
                (tenant, disabled_at, txn.position))

    committer.internal(record)


class Controller:
    def __init__(self, ops, jobs, store, *, log=lambda event, **fields: None, hook=lambda _: None):
        self.ops, self.committer, self.jobs, self.store = ops, ops.committer, jobs, store
        self.log = log
        self.hook = hook
        self._key_cursor = ("", 0)
        self._attempts = {}     # (deletion, operation): the request whose result is still due
        self._work_cursors = {}
        self._retry_after = {}
        self._failures = {}
        self._custody_cursor = ""
        self._due_cursor = (None, "")
        self.outbox = Consumer(self.committer.conninfo, self.committer.tenant_id,
                               "purge", self._delivery_result)

    def _delivery_result(self, conn, entry):
        if entry.event_kind != "deletion_barrier":
            return None
        row = conn.execute(
            "SELECT state, reason_class FROM canonical.deletion WHERE tenant_id = %s AND deletion_id = %s",
            (self.committer.tenant_id, entry.refs[0])).fetchone()
        if row is None:
            raise Unfinished
        state, reason = row
        if state == "purge_failed":
            return {"purge": "incomplete", "reason": reason or "purge_deadline"}
        if state not in ("purged_live", "managed_complete", "complete"):
            raise Unfinished
        return None

    @gateb_entry.guarded(data_dir=lambda self, **_: self.committer.data_dir)
    def tick(self, *, retry_delay=0):
        """Give fresh deletions the first step. The daemon supplies the per-item retry delay."""
        from .reads import read_snapshot

        tenant = self.committer.tenant_id
        now = monotonic()
        self._retry_after = {key: end for key, end in self._retry_after.items() if end > now}
        with read_snapshot(self.committer.conninfo) as conn:
            due = conn.execute(
                "SELECT execute_at, deletion_id FROM canonical.deletion WHERE tenant_id = %s AND state = 'scheduled'"
                " AND execute_at <= clock_timestamp()"
                " AND deletion_id <> ALL(%s)"
                " AND (execute_at, deletion_id) > (coalesce(%s::timestamptz, '-infinity'), %s)"
                " ORDER BY execute_at, deletion_id LIMIT %s",
                (tenant, self._cooling("scheduled"), *self._due_cursor, SCHEDULE_BATCH)).fetchall()
            fresh = self._next_deletion(conn, "deletion", LIVE_STATES[:-1])
            failed = self._next_deletion(conn, "retry", ("purge_failed",))
        self._due_cursor = due[-1] if len(due) == SCHEDULE_BATCH else (None, "")
        retry = False
        for _, ref in due:
            try:
                self._execute(ref)
            except Exception as error:
                reason = error.code if isinstance(error, UpmsError) else "controller_error"
                self._report_failure("scheduled_deletion_retry", ref, error, deletion=ref)
                retry = True
                self._delay_retry("scheduled", ref, retry_delay)
                self.committer.internal(lambda txn: txn.conn.execute(
                    "UPDATE canonical.deletion SET reason_class = %s"
                    " WHERE tenant_id = %s AND deletion_id = %s AND state = 'scheduled'",
                    (reason, tenant, ref)))
            else:
                self._failures.pop(("scheduled_deletion_retry", ref), None)
        if fresh is not None or failed is not None:
            self.committer.internal(self._mark_missed)
        for pending in (fresh, failed):
            if pending is not None:
                outcome = self._live(*pending)
                if outcome is True:
                    retry = True
                    self._delay_retry("deletion", pending[0], retry_delay)
                elif pending is fresh and outcome is not _DEFERRED:
                    # Finish productive fresh work in barrier order. A locked
                    # or otherwise deferred item yields its next turn.
                    self._work_cursors.pop("deletion", None)
        if self._corrected_vectors(retry_delay):
            retry = True
        replica = self.committer.replica
        backups = replica.backups if replica is not None else None
        with backups.spool_custody(self.committer) if backups is not None else nullcontext():
            self._retire()
        self.outbox.drain_ready(128)
        return retry

    def _delay_retry(self, queue, identity, delay):
        if delay:
            self._retry_after[queue, identity] = monotonic() + delay

    def _cooling(self, queue):
        return [identity for kind, identity in self._retry_after if kind == queue]

    def _next_work(self, conn, queue, query, args, cooling):
        # Freeze the commit-position ceiling for one pass. New work above it
        # cannot postpone the wrap back to a failed item.
        cursor = self._work_cursors.get(queue)
        for _ in range(2):
            ceiling, position, identity = cursor or (conn.execute(
                "SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                (self.committer.tenant_id,)).fetchone()[0], -1, "")
            row = conn.execute(
                f"SELECT * FROM ({query}) work WHERE position <= %s AND (position, identity) > (%s, %s)"
                " AND identity <> ALL(%s) ORDER BY position, identity LIMIT 1",
                (*args, ceiling, position, identity, cooling)).fetchone()
            if row is not None:
                self._work_cursors[queue] = (ceiling, *row[:2])
                return row[1:]
            self._work_cursors.pop(queue, None)
            if cursor is None:
                return
            cursor = None

    def _next_deletion(self, conn, queue, states):
        return self._next_work(conn, queue,
                               "SELECT coalesce(barrier_position, 0) AS position, deletion_id AS identity,"
                               " state, barrier_ack_at FROM canonical.deletion"
                               " WHERE tenant_id = %s AND state = ANY(%s)",
                               (self.committer.tenant_id, list(states)), self._cooling("deletion"))

    def _report_failure(self, event, identity, error, **fields):
        key = (event, identity)
        signature = error_diagnostic(error, **fields)
        if self._failures.get(key) != signature:
            self.log(event, **signature)
            self._failures[key] = signature

    def _log_discarded(self, result):
        if result is not None and result is not _DEFERRED:
            parts, kind = result
            for part in parts:
                self.log("segment_discarded", kind=kind, scope=part.scope, tier=part.tier, segment=part.identity)

    def _corrected_vectors(self, retry_delay):
        tenant = self.committer.tenant_id
        from .reads import read_snapshot

        with read_snapshot(self.committer.conninfo) as conn:
            pending = self._next_work(conn, "correction", """
                SELECT coalesce(s.commit_position, 0) AS position, r.segment_id AS identity, r.scope_id, r.segment_id
                FROM serving.a_rewrite r LEFT JOIN canonical.segment s USING (tenant_id, segment_id)
                WHERE r.tenant_id = %s
                UNION ALL
                SELECT s.commit_position, c.scope_id, c.scope_id, NULL
                FROM serving.a_cleanup c JOIN canonical.scope s USING (tenant_id, scope_id)
                WHERE c.tenant_id = %s AND NOT EXISTS (SELECT 1 FROM serving.a_rewrite r
                    WHERE r.tenant_id = c.tenant_id AND r.scope_id = c.scope_id)
                """, (tenant, tenant), self._cooling("correction"))
        if pending is None:
            return
        item, scope, identity = pending

        def rewrite(txn):
            if archive.pinned(txn.conn, tenant):
                return _DEFERRED
            if txn.conn.execute(
                    "SELECT 1 FROM canonical.deletion WHERE tenant_id = %s AND state = 'purging'"
                    " AND barrier_cutoff ? %s LIMIT 1", (tenant, scope)).fetchone():
                return _DEFERRED
            if not txn.conn.execute("SELECT pg_try_advisory_xact_lock(%s)",
                                    (worker_lock(tenant, scope, "A"),)).fetchone()[0]:
                return _DEFERRED
            txn.conn.execute("DELETE FROM serving.a_body b WHERE b.tenant_id = %s AND b.scope_id = %s"
                             " AND NOT EXISTS (SELECT 1 FROM canonical.segment s"
                             " WHERE s.tenant_id = b.tenant_id AND s.segment_id = b.segment_id"
                             " AND s.state IN ('published','building'))", (tenant, scope))
            self.jobs.retire_abandoned_a(txn, scope)
            txn.conn.execute("DELETE FROM serving.a_cleanup WHERE tenant_id = %s AND scope_id = %s", (tenant, scope))
            if identity is not None:
                discarded = _rewrite(txn, self.jobs, identity)
                self.hook("purge.mid_rewrite")
                txn.conn.execute("DELETE FROM serving.a_rewrite WHERE tenant_id = %s AND segment_id = %s",
                                 (tenant, identity))
                return discarded

        try:
            result = self.committer.internal(rewrite)
        except (crypto.KmsUnavailable, OSError, psycopg.Error, UpmsError) as error:
            if isinstance(error, UpmsError) and error.code != "payload_unavailable":
                raise
            self._report_failure("correction_rewrite_retry", item, error, scope=scope, tier="A", segment=identity)
            self._delay_retry("correction", item, retry_delay)
            return True
        if result is not _DEFERRED:
            self._failures.pop(("correction_rewrite_retry", item), None)
            self._log_discarded(result)

    def _retire(self):
        from .reads import read_snapshot

        with read_snapshot(self.committer.conninfo) as conn:
            ready, cursor = keys.retirement_plan(conn, self.committer.tenant_id, self._key_cursor)
        self._key_cursor = cursor
        if ready:
            try:
                self.committer.internal(lambda txn: keys.destroy_retired(txn, planned=ready))
            except crypto.KmsUnavailable:
                pass
        self._completion()

    def _execute(self, identity):
        from .reads import read_snapshot

        with read_snapshot(self.committer.conninfo) as conn:
            row = deletion._row(conn, self.committer.tenant_id, identity)
            caller = deletion._caller(row["principal"], row["actor_session"])
            fresh = deletion._fresh(conn, self.committer, caller, row)
        changed = fresh is None or fresh["digest"] != row["effect_digest"]
        args = {"deletion_id": identity, "actor_session": caller.session_id}
        if changed:
            args["reason_class"] = "preview_changed"
        operation = "deletion_cancel" if changed else "deletion_barrier"
        # One identity while the attempt or its decision is unsent, so a retry reuses its log parts.
        # A terminal result ends the attempt; if it was no commit, the deletion is still due.
        attempt = self._attempts.setdefault((identity, operation), f"{identity}:{operation}:{new_id()}")
        result = self.ops.run(principal=caller.principal, request_id=attempt, operation=operation, args=args)
        del self._attempts[identity, operation]
        if result.outcome == "void" and result.result.get("error") not in ("preview_changed", "revision_conflict"):
            raise UpmsError(result.result["error"])

    @staticmethod
    def _mark_missed(txn):
        txn.conn.execute("UPDATE canonical.deletion SET missed_target = true, state = 'purge_failed'"
                         " WHERE tenant_id = %s AND state = ANY(%s) AND NOT missed_target"
                         " AND barrier_at + %s < %s",
                         (txn.tenant_id, list(LIVE_STATES), deletion.LIVE_TARGET, txn.committed_at))

    def _live_step(self, identity, state, acknowledged, step):
        if acknowledged is None:
            try:
                deletion.finish(self.ops, identity, timeout=0)
            except UpmsError as error:
                if error.code not in ("barrier_deadline_failed", "recovery_log_unavailable"):
                    raise
                return _DEFERRED
            return
        if state == "serving_blocked":
            self.committer.internal(lambda txn: txn.conn.execute(
                "UPDATE canonical.deletion SET state = 'purging' WHERE tenant_id = %s AND deletion_id = %s"
                " AND state = 'serving_blocked'", (txn.tenant_id, identity)))
            return

        return self.committer.internal(step)

    def _live(self, identity, state, acknowledged):
        before = batch = None

        def step(txn):
            nonlocal before, batch
            before = deletion.work_row(txn.conn, txn.tenant_id, identity)
            result = _step(txn, self.jobs, self.store, before, self.hook)
            if isinstance(result, _CleanedBatch):
                batch = result
                return
            return result

        try:
            result = self._live_step(identity, state, acknowledged, step)
        except (crypto.KmsUnavailable, InvalidTag, ObjectUnavailable, OSError, ValueError, psycopg.Error, UpmsError) as error:
            if isinstance(error, UpmsError) and error.code != "payload_unavailable":
                raise
            detail = getattr(error, "fields", {}).get("reason")
            reason = ("database" if isinstance(error, psycopg.Error)
                      else "kms" if isinstance(error, crypto.KmsUnavailable) or detail == "kms"
                      else "mirror" if detail == "mirror" else "live_surface")
            if before is None:
                self._report_failure("deletion_prepare_retry", identity, error, deletion=identity, reason=reason)
                return True
            self._report_failure("deletion_rewrite_retry", identity, error, deletion=identity, reason=reason)

            def failed(txn):
                row = deletion.work_row(txn.conn, txn.tenant_id, identity)
                # A lost commit reply can follow durable progress. Keep the
                # remaining work and its evidence at the observed position.
                if row["state"] not in LIVE_STATES or (
                        (row["rewrite_segments"], row["purged_position"]) !=
                        (before["rewrite_segments"], before["purged_position"])):
                    return True
                if batch is not None and txn.conn.execute(
                        "SELECT 1 FROM canonical.deletion_unit WHERE tenant_id = %s AND deletion_id = %s"
                        " AND revision_id = %s AND NOT pending", (txn.tenant_id, identity, batch.revision)).fetchone():
                    return True
                surface = {"kms": "keys", "mirror": "mirror"}.get(reason, "payload")
                if row["rewrite_segments"]:
                    found = txn.conn.execute("SELECT tier FROM canonical.segment WHERE tenant_id = %s AND segment_id = %s",
                                             (txn.tenant_id, row["rewrite_segments"][0])).fetchone()
                    if found:
                        surface = found[0]
                evidence = [{**s, "state": "failed", "reason": reason} if s["surface"] == surface else s
                            for s in row["surfaces"]]
                if reason == "mirror" and not any(s["surface"] == "mirror" for s in evidence):
                    evidence.append({"surface": "mirror", "state": "failed", "reason": reason})
                txn.conn.execute("UPDATE canonical.deletion SET state = 'purge_failed', reason_class = %s,"
                                 " surfaces = %s WHERE tenant_id = %s AND deletion_id = %s",
                                 (reason, Jsonb(evidence), txn.tenant_id, identity))
            try:
                progressed = self.committer.internal(failed)
            except psycopg.Error as error:
                self._report_failure("deletion_failure_record_retry", identity, error, deletion=identity)
            else:
                self._failures.pop(("deletion_failure_record_retry", identity), None)
                if progressed:
                    self._failures.pop(("deletion_rewrite_retry", identity), None)
                    return
            return True
        if result is _DEFERRED:
            return _DEFERRED
        self._failures.pop(("deletion_rewrite_retry", identity), None)
        self._failures.pop(("deletion_prepare_retry", identity), None)
        self._failures.pop(("deletion_failure_record_retry", identity), None)
        self._log_discarded(result)

    def _completion(self):
        from .reads import read_snapshot
        from .restore_command import restore_custody

        tenant = self.committer.tenant_id
        data_dir = self.committer.data_dir
        with read_snapshot(self.committer.conninfo) as conn:
            ids = [ref for ref, in conn.execute(
                "SELECT deletion_id FROM canonical.deletion WHERE tenant_id = %s"
                " AND state IN ('purged_live', 'managed_complete') AND deletion_id > %s"
                " ORDER BY deletion_id LIMIT %s", (tenant, self._custody_cursor, CUSTODY_BATCH))]
            self._custody_cursor = ids[-1] if len(ids) == CUSTODY_BATCH else ""
            custody = bool(ids and data_dir and restore_custody(data_dir))
            ready = {}
            for ref in ids:
                row = deletion.work_row(conn, tenant, ref)
                state = deletion.copy_state(conn, tenant, row, restore_staging=custody)
                if state != row["state"]:
                    ready[ref] = state
        if ready:
            def publish(txn):
                for ref in ready:
                    row = deletion.work_row(txn.conn, txn.tenant_id, ref)
                    state = deletion.copy_state(txn.conn, txn.tenant_id, row,
                                                restore_staging=bool(data_dir and restore_custody(data_dir)))
                    txn.conn.execute("UPDATE canonical.deletion SET state = %s WHERE tenant_id = %s AND deletion_id = %s",
                                     (state, txn.tenant_id, ref))
            self.committer.internal(publish)
