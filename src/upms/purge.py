"""Durable deletion work, independent of indexing and segment merging."""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone
from functools import partial
from time import monotonic

import psycopg
from .db.serving import connect
from cryptography.exceptions import InvalidTag
from psycopg.types.json import Jsonb

from . import (archive, backup_work, barrier_times, borders, crypto, deletion, e2, gateb_entry, index, index_jobs, keys,
               lexical, release, similarity)
from . import mirror, secondary_custody
from .errors import UpmsError
from .ids import new_id
from .index_jobs import VERSION_FIELD, drop_bodies, retire_segment_keys, table, worker_lock
from .objectstore import ObjectUnavailable
from .outbox import Consumer, Unfinished

LIVE_STATES = ("requested", "serving_blocked", "purging", "purge_failed")
CLEANUP_BATCH = 1024
CUSTODY_BATCH = 16
SCHEDULE_BATCH = 16
TICK_INTERVAL = 0.25
RETRY_DELAY = 1 + TICK_INTERVAL
CUSTODY_INTERVAL = 60
CUSTODY_BUDGET = 5
# Leave a full hour for maintenance before the oldest pending barrier's deadline.
ADMISSION_MARGIN = timedelta(hours=1)
_DEFERRED = object()
_LOG_REASONS = frozenset({
    "body_missing", "embedding_segment", "key", "key_deadline",
    "kms", "payload_integrity", "payload_io",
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
        term = e2.term_hash(key(), "referent", ref, segment.version)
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
    retire_segment_keys(txn, [identity])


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


def _surviving_borders(conn, tenant, previous, replacement, key, sealed, spans):
    """Rebind intact entries for complete surviving runs to the replacement."""
    if not sealed or index.digest(sealed) != previous.stats_ref:
        return {}
    try:
        stats = index.decode(tenant, previous, index.STATISTICS, key(), sealed)
        if stats.get("border_comparison") != borders.IDENTITY:
            return {}
    except (InvalidTag, AttributeError, ValueError, RecursionError):
        return {}
    by_revision = {}
    for span in spans:
        by_revision.setdefault(span.revision, []).append(span)
    maps = borders.gap_maps(conn, tenant, [revision for revision, rows in by_revision.items() if len(rows) > 1])
    key()
    kept = {}
    for revision, (gaps, complete) in maps.items():
        if not complete:
            continue
        for run in borders.runs(by_revision[revision], gaps):
            first, last = run[0].number, run[-1].number
            purpose = index._border_purpose(revision, first, last)
            try:
                key()
                end, encrypted = stats["borders"][revision][str(first)]
                if end != last:
                    continue
                signs = index.decode(tenant, previous, purpose, key(), bytes.fromhex(encrypted))
                if not isinstance(signs, list) or len(signs) != len(run) - 1 or not all(map(borders.valid, signs)):
                    continue
                kept.setdefault(revision, {})[str(first)] = [end, index.encode(
                    tenant, replacement, purpose, key, signs).hex()]
            except (InvalidTag, KeyError, TypeError, ValueError, RecursionError):
                continue  # A damaged entry cannot exclude any crossing.
    return {"border_comparison": borders.IDENTITY, "borders": kept} if kept else {}


def _rewrite_exact(txn, jobs, previous, old):
    conn, tenant = txn.conn, txn.tenant_id
    lease = jobs.index_key(conn, previous.scope, previous.key_version, cache=False)
    with lexical.statement_deadline(conn, lease.deadline, jobs.clock):
        spans = lexical.spans(conn, tenant, previous.scope, previous.first, previous.last)
        covered = index.coverage(spans, (previous,))[0][previous.identity]
        surviving = {span.ref for span in covered}
        postings = _read_postings(tenant, previous, lease, jobs.clock, old[0], surviving)
        key = partial(lease.use, jobs.clock)
        if previous.tier == "E2":
            _remove_deleted_referents(conn, tenant, previous, key, postings)
        stats = {"spans": len(surviving)}
        replacement = replace(previous, identity=new_id())
        if previous.tier == "E1":
            stats["document_frequencies"] = {term: len(entries) for term, entries in postings.items()}
            if len(covered) > 1:
                stats.update(_surviving_borders(conn, tenant, previous, replacement, key, old[2], covered))
        else:
            stats["identifiers"] = sum(map(len, postings.values()))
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
    for table_name in ("rendering", "declaration", "context_frame", "opening", "span", "event", "coordination"):
        conn.execute(f"DELETE FROM canonical.{table_name} WHERE tenant_id = %s AND revision_id = ANY(%s)",
                     (tenant, refs))
    conn.execute("UPDATE canonical.key_registry_entry SET identifier_hmac = NULL, sealed = NULL,"
                 " system = NULL, payload_bytes = 0 WHERE tenant_id = %s AND revision_id = ANY(%s)",
                 (tenant, refs))
    conn.execute("DELETE FROM upms_meta.lifecycle_stage WHERE tenant_id = %s AND revision_id = ANY(%s)",
                 (tenant, refs))
    for ref in refs + results:      # also a copy that a read cached again after the barrier (F-B32-02)
        txn._committer.key_cache.drop_subject(ref)
    cached_plan = getattr(txn._committer, "opening_plan", None)
    if cached_plan is not None and cached_plan[0] in refs:
        txn._committer.opening_plan = None
    conn.execute(
        "UPDATE canonical.key_inventory SET state = 'destroy_pending', unused_position = %s,"
        " wrapped_key = ''::bytea, wrapped_removed_position = %s"
        " WHERE tenant_id = %s AND key_kind = 'unit_data' AND state IN ('live','retired')"
        " AND subject_ref = ANY(%s)", (txn.position, txn.position, tenant, refs + results))


def _replica_surface(name, state, position, at, bound):
    entry = bound.get("mirror" if name == "mirror_staging" else name)
    result = {"surface": name, "state": state, "position": position}
    if state == "complete":
        result["committed_at"] = deletion._utc(at)
    if entry is not None:
        result.update(target_id=entry.target, target_epoch=entry.epoch)
    return result


def _record_surfaces(prior, evidence):
    # Keep earlier proofs for other targets. Replace progress for the same target.
    replace = {(s["surface"], s.get("target_id")) for s in evidence}
    return [s for s in prior if (s["surface"], s.get("target_id")) not in replace
            and (s["surface"] not in deletion.REPLICA_SURFACES or s["state"] == "complete")] + evidence


def _mirror_reset(conn, tenant, row, entry):
    from .replica import custody_window

    disabled_at, _, _ = custody_window(conn, tenant)
    epoch = entry.epoch if entry is not None else None
    previous = next(((s.get("after_disable"), s.get("target_epoch")) for s in row["surfaces"]
                     if s["surface"] == "mirror" and s["state"] == "pending"), (None, None))
    return (disabled_at, epoch) != previous, disabled_at


def _batch(conn, tenant, identity, *, reset=False, lock=False):
    return conn.execute(
        "SELECT u.revision_id, u.ctid::text FROM canonical.deletion_unit u"
        " WHERE u.tenant_id = %s AND u.deletion_id = %s"
        " AND (%s OR u.pending) AND NOT EXISTS (SELECT 1 FROM canonical.rendering r"
        " WHERE r.tenant_id = u.tenant_id AND r.of_revision = u.revision_id)"
        " ORDER BY u.revision_id LIMIT %s" + (" FOR UPDATE OF u" if lock else ""),
        (tenant, identity, reset, CLEANUP_BATCH)).fetchall()


def _mirror_units(conn, tenant, identity):
    return {ref for ref, in conn.execute(
        "SELECT revision_id FROM canonical.deletion_unit WHERE tenant_id = %s AND deletion_id = %s",
        (tenant, identity))}


def _prepare_mirror(committer, row, hook):
    binding = mirror.generation(committer)
    if binding is None or row["rewrite_segments"]:
        return
    tenant, identity = committer.tenant_id, row["deletion_id"]
    verifying = row["purged_position"] is not None
    with connect(committer.conninfo, autocommit=True) as conn:
        if archive.pinned(conn, tenant):
            return
        _, bound = secondary_custody.tenures(conn, tenant)
        if any(bound[role].target != binding.replica.targets().get(role)
               for role in ("standby", "mirror") if role in bound):
            return
        entry = bound.get("mirror")
        if verifying:
            if entry is None or any(s["surface"] == "mirror" and s["state"] == "complete"
                                    and s.get("target_epoch") == entry.epoch for s in row["surfaces"]):
                return
            refs = _mirror_units(conn, tenant, identity)
        else:
            reset, _ = _mirror_reset(conn, tenant, row, entry)
            refs = {ref for ref, _ in _batch(conn, tenant, identity, reset=reset)}
    try:
        if verifying:
            if mirror.disk(binding.store, binding.store.has_copy, refs, durable=True):
                return
        elif refs:
            hook("purge.before_mirror")

            @contextmanager
            def admit():
                with committer._commit_lock:
                    mirror.require_generation(committer, binding)
                    if archive.pinned(committer._connection(), tenant):
                        raise mirror.SwitchedOff
                    yield

            mirror.purge(binding.store, refs, admit=admit)
    except mirror.SwitchedOff:
        return
    except (OSError, ObjectUnavailable) as error:
        raise UpmsError("payload_unavailable", reason="mirror") from error
    return binding, entry, verifying, refs


def _step(txn, jobs, store, row, hook, proof=None):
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
    bound = {}
    if secondary is not None:
        _, bound = secondary_custody.tenures(conn, tenant)
        if any(bound[role].target != txn._committer.replica.targets().get(role)
               for role in ("standby", "mirror") if role in bound):
            return _DEFERRED
    binding = mirror.generation(txn._committer)
    entry = bound.get("mirror")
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
    # Bodies that a rebuild or a failed attempt left can hold what this deletion takes, or its keyed name. With the worker
    # excluded they go first, while the rows that lead to these scopes are still there.
    dropped = [drop_bodies(conn, tenant, tier, scopes) for tier in VERSION_FIELD]
    if row["purged_position"] is not None:
        # The committer's transaction admission has checked replay of the earlier purge commit. Publish that evidence in a
        # separate commit. If bodies were retired since then, their removal here is the purge commit to be replayed.
        more = any(dropped)
        state, position = (row["state"], txn.position) if more else ("purged_live", row["purged_position"])
        surfaces = row["surfaces"]
        if secondary is not None:
            evidence = [_replica_surface("standby", "pending" if more else "complete", position,
                                         txn.committed_at, bound)]
            if entry is not None and not any(s["surface"] == "mirror" and s["state"] == "complete"
                                            and s.get("target_epoch") == entry.epoch for s in surfaces):
                if proof != (binding, entry, True, _mirror_units(conn, tenant, identity)):
                    return _DEFERRED
                evidence.extend(_replica_surface(name, "complete", position, txn.committed_at, bound)
                                for name in ("mirror", "mirror_staging"))
            surfaces = _record_surfaces(surfaces, evidence)
        conn.execute("UPDATE canonical.deletion SET state = %s, purged_position = %s, surfaces = %s,"
                     " reason_class = %s WHERE tenant_id = %s AND deletion_id = %s",
                     (state, position, Jsonb(surfaces), row["reason_class"] if more else None, tenant, identity))
        return
    if index_jobs.BODY_BATCH in dropped:
        return
    if secondary is not None:
        reset, disabled_at = _mirror_reset(conn, tenant, row, entry)
        if reset:
            # Earlier batches may have cleared their work entries under a different binding.
            conn.execute("UPDATE canonical.deletion_unit SET pending = true"
                         " WHERE tenant_id = %s AND deletion_id = %s AND NOT pending", (tenant, identity))
            progress = _replica_surface("mirror", "pending", txn.position, txn.committed_at, bound)
            progress["after_disable"] = disabled_at
            row = {**row, "surfaces": _record_surfaces(row["surfaces"], [progress])}
            conn.execute("UPDATE canonical.deletion SET surfaces = %s WHERE tenant_id = %s AND deletion_id = %s",
                         (Jsonb(row["surfaces"]), tenant, identity))
    batch = _batch(conn, tenant, identity, lock=True)
    refs = [ref for ref, _ in batch]
    if secondary is not None and proof != (binding, entry, False, set(refs)):
        return _DEFERRED
    wrappers = conn.execute(
        "SELECT DISTINCT scope_key_ref FROM canonical.key_inventory WHERE tenant_id = %s"
        " AND key_kind = 'unit_data' AND subject_ref = ANY(%s) AND state <> 'destroyed'", (tenant, refs))
    for wrapper, in wrappers:
        txn._committer.kms.has_scope_key(wrapper)
    for scope in scopes:
        jobs.retire_abandoned_a(txn, scope)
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
                for s in row["surfaces"] if s["surface"] != "keys" and s["surface"] not in deletion.REPLICA_SURFACES]
    if not any(s["surface"] == "result_records" for s in surfaces):
        surfaces.append({"surface": "result_records", "state": "complete",
                         "committed_at": deletion._utc(txn.committed_at)})
    surfaces += [{"surface": "keys", "state": "destroy_pending"},
                 {"surface": "logs", "state": "content_free"}]
    state = "purged_live"
    if secondary is not None:
        evidence = [_replica_surface(name, "complete", txn.position, txn.committed_at, bound)
                    for name in ("mirror", "mirror_staging")]
        evidence.append(_replica_surface("standby", "pending", txn.position, txn.committed_at, bound))
        surfaces.extend(_record_surfaces([s for s in row["surfaces"] if s["surface"] in deletion.REPLICA_SURFACES],
                                         evidence))
        state = "purging"
    else:
        surfaces.extend(s for s in row["surfaces"] if s["surface"] in deletion.REPLICA_SURFACES)
    conn.execute("UPDATE canonical.deletion SET state = %s, purged_position = %s, surfaces = %s,"
                 " reason_class = %s WHERE tenant_id = %s AND deletion_id = %s",
                 (state, txn.position, Jsonb(surfaces), row["reason_class"] if secondary is not None else None,
                  tenant, identity))


def resynchronized(committer, *, secondary, window, through, verify):
    """Record exits for disabled copies after mirror purge and standby replay."""
    tenant = committer.tenant_id
    disabled_at, verified_at, _ = window
    with connect(committer.conninfo, autocommit=True) as conn:
        ended, bound = secondary_custody.tenures(conn, tenant)
        if disabled_at is None and not any(bound.get(t.role) and bound[t.role].target == t.target for t in ended):
            return True
        ids = [ref for ref, in conn.execute(
            "SELECT deletion_id FROM canonical.deletion WHERE tenant_id = %s"
            " AND purged_position <= %s AND state IN ('purged_live', 'managed_complete', 'complete')",
            (tenant, through))]
        pending = {}
        for identity in ids:
            row = deletion._row(conn, tenant, identity)
            names = set()
            for copy in deletion.secondary_copies(conn, tenant, row, window=window):
                name = copy["target"]
                entry = bound.get("mirror" if name == "mirror_staging" else name)
                if (copy["kind"] == "secondary" and copy["may_exist"] and name in deletion.REPLICA_SURFACES
                        and copy.get("target_id") == (entry.target if entry else None)):
                    names.add(name)
            if names.intersection(("mirror", "mirror_staging")) and mirror.disk(
                    secondary, secondary.has_copy, {unit["ref"] for unit in row["units"]}, durable=True):
                return False
            if names:
                pending[identity] = names
    mark_verified = disabled_at is not None and verified_at is None
    if not pending and not mark_verified:
        return True

    def record(txn):
        for identity, names in pending.items():
            row = deletion._row(txn.conn, tenant, identity)
            evidence = [_replica_surface(name, "complete", row["purged_position"], txn.committed_at, bound)
                        for name in sorted(names)]
            surfaces = _record_surfaces(row["surfaces"], evidence)
            txn.conn.execute("UPDATE canonical.deletion SET surfaces = %s WHERE tenant_id = %s AND deletion_id = %s",
                             (Jsonb(surfaces), tenant, identity))
        if mark_verified:
            txn.conn.execute(
                "INSERT INTO upms_meta.replica_resync (tenant_id, disable_position, verified_position)"
                " VALUES (%s, %s, %s) ON CONFLICT (tenant_id) DO UPDATE SET"
                " disable_position = EXCLUDED.disable_position, verified_position = EXCLUDED.verified_position"
                " WHERE replica_resync.disable_position < EXCLUDED.disable_position",
                (tenant, disabled_at, through + 1))  # custody_window uses the first position beyond the verified cut

    mirror.disk(secondary, secondary.check_available)
    with committer._commit_lock:
        if verify():
            committer.internal(record)
            return True
    return False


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
        self._times = {}        # scheduled deletion: the times of its barrier, until it is acknowledged
        self._custody_cursor = ""
        self._waiting = [("key_retirement_retry", []), ("custody_completion_retry", [])]    # read, not yet written
        self._work_after = 0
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
                " AND (execute_at <= clock_timestamp() OR (selection ? 'shown_restricted' AND 1 < ("
                " SELECT count(*) FROM canonical.principal p WHERE p.tenant_id = canonical.deletion.tenant_id"
                " AND p.principal_kind = 'human')))"
                " AND deletion_id <> ALL(%s)"
                " AND (execute_at, deletion_id) > (coalesce(%s::timestamptz, '-infinity'), %s)"
                " ORDER BY execute_at, deletion_id LIMIT %s",
                (tenant, self._cooling("scheduled"), *self._due_cursor, SCHEDULE_BATCH)).fetchall()
            fresh = self._next_deletion(conn, "deletion", LIVE_STATES[:-1])
            failed = self._next_deletion(conn, "retry", ("purge_failed",))
        self._due_cursor = due[-1] if len(due) == SCHEDULE_BATCH else (None, "")
        retry = False
        for at, ref in due:
            late = max(0.0, (datetime.now(timezone.utc) - at).total_seconds())
            times = self._times.setdefault(ref, barrier_times.Times("scheduled_deletion", self.log, late))
            times.waited = monotonic() - times.began        # an attempt before this one is waiting too
            try:
                with self.committer.barrier_request(), times.measured():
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
                if times.committed is None:          # cancelled: there is no barrier
                    del self._times[ref]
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
        self._retired_bodies()
        self._retire(interval=CUSTODY_INTERVAL if retry_delay else 0)
        self._seal_deferred_result()
        self.outbox.drain_ready(128)
        return retry

    def _seal_deferred_result(self):
        from .reads import read_snapshot

        cursor = self._work_cursors.get("deferred_result", "")
        with read_snapshot(self.committer.conninfo) as conn:
            row = conn.execute(
                "SELECT result_id FROM canonical.result_record WHERE tenant_id = %s"
                " AND deletion_receipt = 'true'::jsonb AND result_id > %s ORDER BY result_id LIMIT 1",
                (self.committer.tenant_id, cursor)).fetchone()
        if row is None:
            self._work_cursors.pop("deferred_result", None)
            return
        self._work_cursors["deferred_result"] = row[0]
        try:
            deletion.seal_pending_receipt(self.ops, row[0])
        except UpmsError as error:
            if error.code not in ("payload_unavailable", "recovery_log_unavailable", "replica_unavailable"):
                raise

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

    def _retired_bodies(self):
        """The bodies that a switch of the index left, one batch at each tick, after every removal that waits."""
        from .reads import read_snapshot

        with read_snapshot(self.committer.conninfo) as conn:
            tiers = [tier for tier in VERSION_FIELD if conn.execute(
                f"SELECT 1 FROM {table(tier, 'body')} JOIN canonical.segment USING (tenant_id, segment_id)"
                " WHERE tenant_id = %s AND state = 'retired' LIMIT 1", (self.committer.tenant_id,)).fetchone()]
        if tiers and not self.committer.barrier_pending():
            self.committer.internal(lambda txn: [drop_bodies(txn.conn, txn.tenant_id, tier) for tier in tiers])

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
            if drop_bodies(txn.conn, tenant, "A", [scope]) == index_jobs.BODY_BATCH:
                return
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

    def _retire(self, *, interval=0):
        """Settle retired keys and finished deletions, one write or one page read at a time. A page that waits is
        written before another is read, and the queue that had a step goes behind the other one, in the next sweep too.
        So before its next read a queue waits for at most one page of the other. The sweep holds producers out: no page
        begins after its time, except the first one. A page once begun may end later, with its few queries. The walk of
        ``custody`` has no bound, and where it always takes all the time, one step after each walk still ends the work."""
        from .reads import read_snapshot

        now = monotonic()
        if interval and now < self._work_after:
            return
        tenant, until = self.committer.tenant_id, now + CUSTODY_BUDGET
        self._work_after = now + interval
        with backup_work.custody(self.committer, clear=True) as (problem, generation):
            work = {
                "key_retirement_retry": (self._key_page, lambda batch: self.committer.internal(
                    lambda txn: keys.destroy_retired(txn, planned=batch, work_clear=not problem and (
                        generation is None or generation == backup_work.generation(txn.conn, tenant))))),
                "custody_completion_retry": (lambda conn: self._completion_page(conn, problem, generation, until),
                                             lambda batch: self._completion(batch, problem, generation))}
            listed, first = set(), True         # the queues whose last page this sweep has read
            while first or monotonic() < until:
                turns = [queue for queue in self._waiting if queue[0] in work and (queue[1] or queue[0] not in listed)]
                if not turns:
                    break
                turn = event, batches = min(turns, key=lambda queue: not queue[1])
                read, write = work[event]
                if not batches:
                    with read_snapshot(self.committer.conninfo) as conn:
                        if not first and monotonic() >= until:
                            break               # the opening took the rest: this queue stays in front
                        first = False
                        self._waiting.sort(key=lambda queue: queue is turn)
                        rows, more = read(conn)
                    if rows:
                        batches.append(rows)
                    if not more:
                        listed.add(event)
                    continue
                first = False
                self._waiting.sort(key=lambda queue: queue is turn)
                try:
                    if not self._settle(event, batches, write):
                        break
                except crypto.KmsUnavailable:
                    del work[event]             # the other queue may do without the key service

    def _key_page(self, conn):
        rows, after = keys.retirement_plan(conn, self.committer.tenant_id, self._key_cursor)
        self._key_cursor = after or ("", 0)
        return rows, after

    def _completion_page(self, conn, problem, generation, until):
        """The next finished deletions, less those seen in time to stay as they are. The write judges them again."""
        ids = [ref for ref, in conn.execute(
            "SELECT deletion_id FROM canonical.deletion WHERE tenant_id = %s"
            " AND state IN ('purged_live', 'managed_complete') AND deletion_id > %s"
            " ORDER BY deletion_id LIMIT %s", (self.committer.tenant_id, self._custody_cursor, CUSTODY_BATCH))]
        due = []
        for ref in ids:
            try:
                if monotonic() < until and not any(self._changes(conn, [ref], problem, generation)):
                    continue
            except Exception as error:
                if self._ends_sweep(error):
                    raise
            due.append(ref)                     # after another fault too: its write meets it again and reports it
        self._custody_cursor = ids[-1] if len(ids) == CUSTODY_BATCH else ""
        return due, self._custody_cursor

    @staticmethod
    def _ends_sweep(error):
        return (isinstance(error, (psycopg.OperationalError, psycopg.InterfaceError))
                or getattr(error, "code", None) in ("replica_unavailable", "fenced"))

    def _settle(self, event, batches, write):
        """Write the first batch that waits. Whether the sweep can go on: a lost database or replica and a fence end it.
        Unreached batches stay queued. The next scan can pick up a failed batch again."""
        rows = batches.pop(0)
        try:
            write(rows)
        except crypto.KmsUnavailable:
            raise
        except Exception as error:
            if (outage := self._ends_sweep(error)) or len(rows) == 1:
                self._report_failure(event, rows[0], error,
                                     **({"deletion": rows[0]} if event == "custody_completion_retry" else {}))
                return not outage
            batches[:0] = [[row] for row in rows]       # a rolled-back batch must not hold its good neighbors
        else:
            for row in rows:
                self._failures.pop((event, row), None)
        return True

    def _execute(self, identity):
        from .reads import read_snapshot

        with self.committer.reading(), read_snapshot(self.committer.conninfo) as conn:       # the reader before its snapshot
            row = deletion._row(conn, self.committer.tenant_id, identity)
            caller = deletion._caller(row["principal"], row["actor_session"])
            fresh = deletion._fresh(conn, self.committer, caller, row)
            changed = fresh is None or fresh["effect_digest"] != row["effect_digest"]
            del fresh
        args = {"deletion_id": identity, "actor_session": caller.session_id}
        if changed:
            args["reason_class"] = "preview_changed"
        operation = "deletion_cancel" if changed else "deletion_barrier"
        # One identity while the attempt or its decision is unsent, so a retry reuses its log parts.
        # A terminal result ends the attempt; if it was no commit, the deletion is still due.
        attempt = self._attempts.setdefault((identity, operation), f"{identity}:{operation}:{new_id()}")
        try:
            result = self.ops.run(principal=caller.principal, request_id=attempt, operation=operation, args=args)
        except UpmsError as error:
            if error.code != "revision_conflict":
                raise
            del self._attempts[identity, operation]
            return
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
            times = self._times.get(identity)
            try:
                deletion.finish(self.ops, identity, timeout=0)
            except UpmsError as error:
                if error.code not in ("barrier_deadline_failed", "recovery_log_unavailable"):
                    raise
                if times and times.committed and monotonic() - times.committed >= release.BARRIER_DEADLINE_SECONDS:
                    times.report(error.code)
                return _DEFERRED
            if times:
                times.cleared = monotonic()
                self._times.pop(identity).report("acknowledged")
            return
        if state == "serving_blocked":
            self.committer.internal(lambda txn: txn.conn.execute(
                "UPDATE canonical.deletion SET state = 'purging' WHERE tenant_id = %s AND deletion_id = %s"
                " AND state = 'serving_blocked'", (txn.tenant_id, identity)))
            return

        return self.committer.internal(step)

    def _live(self, identity, state, acknowledged):
        before = batch = proof = None

        def step(txn):
            nonlocal before, batch
            before = deletion.work_row(txn.conn, txn.tenant_id, identity)
            result = _step(txn, self.jobs, self.store, before, self.hook, proof)
            if isinstance(result, _CleanedBatch):
                batch = result
                return
            return result

        try:
            if acknowledged is not None and state != "serving_blocked" and mirror.generation(self.committer):
                with connect(self.committer.conninfo, autocommit=True) as conn:
                    before = deletion.work_row(conn, self.committer.tenant_id, identity)
                proof = _prepare_mirror(self.committer, before, self.hook)
            with self.committer.barrier_request():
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

    def _changes(self, conn, ids, problem, generation):
        tenant = self.committer.tenant_id
        pending = problem[0] if problem else None
        evidence = " ".join(problem) if problem else None
        if generation is not None and generation != backup_work.generation(conn, tenant):
            pending, evidence = "backup_work_configuration_changed", None
        for ref in ids:
            row = deletion.work_row(conn, tenant, ref)
            if row["state"] == "complete":
                continue
            previous = row["reason_class"]
            detail = pending
            surfaces = [item for item in row["surfaces"] if item["surface"] != "backup_work"]
            if pending:
                surfaces.append({"surface": "backup_work", "state": "unknown_custody", "reason": evidence or pending})
            state = row["state"] if pending else deletion.copy_state(conn, tenant, row)
            if (state, detail, surfaces) != (row["state"], previous, row["surfaces"]):
                yield state, detail, Jsonb(surfaces), tenant, ref

    def _completion(self, ids, problem, generation):
        def publish(txn):
            for change in self._changes(txn.conn, ids, problem, generation):
                txn.conn.execute("UPDATE canonical.deletion SET state = %s, reason_class = %s, surfaces = %s"
                                 " WHERE tenant_id = %s AND deletion_id = %s", change)

        self.committer.internal(publish)
