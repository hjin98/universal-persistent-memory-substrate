"""Scope-key rotation and destruction, and the key inventory's copies (D4 0.51 §15, §5.2; R11).

A scope key wraps the data, index, segment and hub keys of its scope; it is held by the KMS and
never leaves it except inside archives (§14.5 step 3). Its **versions** are KMS state (§15): each
version is one key in the KMS under its own reference, and ``canonical.scope_key_version`` records
the scope it serves, its version number and its state (reading I-61).

**Rotation** (``rotate_scope_key``) records a candidate version, creates it in the KMS, durably,
and then in one fenced canonical transaction rewraps every key version the old version protects
under it, points the scope at it and retires the old one. The data keys themselves do not change,
so no payload is re-encrypted and the key cache stays valid (reading I-62). A candidate whose
rotation does not commit is abandoned and removed from the KMS (reading I-67).

**Destruction** (``destroy_scope_key``) removes a retired version from the KMS once nothing needs
it (R11): no key version is wrapped under it, no archive build pins the tenant's keys, no archive
in staging may hold it, and no archive copy that may still exist was cut while the version was in
use. Otherwise it is deferred with its reasons. The canonical state moves to ``destroyed`` first
and the KMS removal follows; ``complete_destructions`` finishes an interrupted removal (I-64).

**Copies** (``inventory_copies``) lists every copy of one key version that is or may be
recoverable: its wrapped form under each scope-key version it has had, each rotation candidate that
may have wrapped it, the ``upmsd`` key cache while it holds the version, each archive in staging
and each archive copy that may still exist and was cut after the version was created (readings
I-65, I-67, I-68).

Per-unit cryptographic erasure is not claimed: the local key store is not a qualifying KMS
(profile §3.6; reading I-11). Destroying a scope key removes it from this machine's KMS; archives
keep their own copies under the recovery key, which is why a version is destroyed only once no
archive copy holding it may still exist.
"""
from __future__ import annotations

import datetime as _dt

from typing import Callable

import psycopg
from psycopg.types.json import Jsonb

from . import archive, crypto, gateb_entry, reconcile
from .committer import Committer, Txn
from .errors import UpmsError
from .ids import new_id

# The version-1 row of every scope that has none: migration 5 runs it on an existing database, and
# a restore runs it after loading an archive of an earlier schema (reading I-41, I-61).
BACKFILL_SQL = (
    "INSERT INTO canonical.scope_key_version"
    " (scope_key_ref, tenant_id, commit_position, committed_at, scope_id, version, state)"
    " SELECT s.scope_key_ref, s.tenant_id, s.commit_position, s.committed_at, s.scope_id, 1, 'live'"
    " FROM canonical.scope s WHERE NOT EXISTS (SELECT 1 FROM canonical.scope_key_version v"
    "  WHERE v.tenant_id = s.tenant_id AND v.scope_id = s.scope_id)"
    " ON CONFLICT DO NOTHING")

FIRST_SCHEMA = 5          # the schema version that has scope_key_version


def backfill_versions(conn: psycopg.Connection) -> int:
    return conn.execute(BACKFILL_SQL).rowcount


def versions(conn: psycopg.Connection, tenant_id: str, scope_id: str | None = None) -> list[dict]:
    q = ("SELECT scope_key_ref, scope_id, version, state, commit_position, retired_position,"
         " destroyed_position FROM canonical.scope_key_version WHERE tenant_id = %s")
    params: list = [tenant_id]
    if scope_id is not None:
        q += " AND scope_id = %s"
        params.append(scope_id)
    return [{"scope_key_ref": r[0], "scope_id": r[1], "version": r[2], "state": r[3],
             "created_position": r[4], "retired_position": r[5], "destroyed_position": r[6]}
            for r in conn.execute(q + " ORDER BY scope_id, version", params).fetchall()]


# ==================================================================== rotation

def _noop(_: str) -> None:
    pass


@gateb_entry.guarded(data_dir=lambda committer, *args, **kwargs: committer.data_dir)
def rotate_scope_key(committer: Committer, scope_id: str, *,
                     hook: Callable[[str], None] = _noop) -> dict:
    """Rotate ``scope_id``'s scope key (§15; readings I-62, I-67).

    1. The scope's live version must be in the KMS (``crypto.KmsUnavailable`` if the KMS is
       unavailable, before anything changes).
    2. The **candidate** is recorded ``pending`` in one fenced transaction, under the reference the
       KMS will create it with, before it exists there: every key that can ever wrap a key version
       is in canonical state first.
    3. The KMS creates the candidate, durably.
    4. One fenced transaction **activates** it: every key version wrapped under the old version is
       unwrapped and wrapped again under the candidate, then rewritten; the scope points at the
       candidate, the old version is retired and the candidate becomes live. Data keys do not
       change, so no payload is re-encrypted and the key cache stays valid.

    If steps 3 or 4 fail, the candidate is **abandoned**: a fenced transaction that finds it still
    ``pending`` marks it ``abandoned`` and the KMS then removes it, so the wrapped forms an aborted
    activation left in PostgreSQL's files can no longer be unwrapped. The transaction reads the
    outcome from canonical state under the fence, so an activation that did commit, its
    acknowledgement lost, is never abandoned. If the abandonment cannot run or the removal fails,
    the candidate stays recorded and ``complete_destructions`` finishes it. Until then the
    inventory lists it (``inventory_copies``, kind ``candidate``).
    """
    kms = committer.kms
    tenant = committer.tenant_id
    with psycopg.connect(committer.conninfo, autocommit=True) as c:
        row = c.execute("SELECT scope_key_ref FROM canonical.scope WHERE scope_id = %s AND tenant_id = %s",
                        (scope_id, tenant)).fetchone()
    if row is None:
        raise UpmsError("not_found_or_unauthorized")
    old = row[0]
    if not kms.has_scope_key(old):          # unavailable raises here, before anything changes
        raise crypto.ScopeKeyAbsent(old)
    candidate = new_id()

    def intend(txn: Txn) -> int:
        conn = txn.conn
        cur = conn.execute("SELECT scope_key_ref FROM canonical.scope WHERE scope_id = %s AND tenant_id = %s"
                           " FOR UPDATE", (scope_id, tenant)).fetchone()
        if cur is None or cur[0] != old:
            raise UpmsError("revision_conflict")
        if conn.execute("SELECT 1 FROM canonical.scope_key_version WHERE tenant_id = %s AND scope_id = %s"
                        " AND state = 'pending'", (tenant, scope_id)).fetchone():
            raise UpmsError("revision_conflict", reason="rotation_pending")
        top = conn.execute("SELECT max(version) FROM canonical.scope_key_version WHERE tenant_id = %s"
                           " AND scope_id = %s", (tenant, scope_id)).fetchone()[0] or 0
        txn.insert("scope_key_version", {"scope_key_ref": candidate, "scope_id": scope_id,
                                         "version": top + 1, "state": "pending"})
        return top + 1

    version = committer.internal(intend)

    def activate(txn: Txn) -> dict:
        conn = txn.conn
        row = conn.execute("SELECT scope_key_ref FROM canonical.scope WHERE scope_id = %s AND tenant_id = %s"
                           " FOR UPDATE", (scope_id, tenant)).fetchone()
        if row is None or row[0] != old:
            raise UpmsError("revision_conflict")
        cand = conn.execute("SELECT state FROM canonical.scope_key_version WHERE scope_key_ref = %s"
                            " AND tenant_id = %s FOR UPDATE", (candidate, tenant)).fetchone()
        if cand is None or cand[0] != "pending":
            raise UpmsError("revision_conflict", reason="rotation_abandoned")
        live = conn.execute("SELECT 1 FROM canonical.scope_key_version WHERE tenant_id = %s"
                            " AND scope_key_ref = %s AND scope_id = %s AND state = 'live' FOR UPDATE",
                            (tenant, old, scope_id)).fetchone()
        if live is None:
            raise UpmsError("revision_conflict")
        rows = conn.execute(
            "SELECT key_id, key_version, subject_ref, wrapped_key, copies FROM canonical.key_inventory"
            " WHERE tenant_id = %s AND scope_key_ref = %s AND state <> 'destroyed' AND octet_length(wrapped_key) > 0"
            " ORDER BY key_id, key_version FOR UPDATE", (tenant, old)).fetchall()
        # Every wrap first, then every write: a KMS failure aborts before any row changes.
        rewrapped = []
        for key_id, kv, subject, wrapped, copies in rows:
            context = crypto.wrap_context(tenant, key_id, kv, subject)
            key = kms.unwrap(old, bytes(wrapped), context)
            rewrapped.append((key_id, kv, copies, kms.wrap(candidate, key, context)))
            del key
        for key_id, kv, copies, form in rewrapped:
            history = []
            for entry in copies:
                entry = dict(entry)
                if entry.get("wrapper") == "kms" and entry.get("identity") == old and "until" not in entry:
                    entry["until"] = txn.position
                history.append(entry)
            history.append({"wrapper": "kms", "identity": candidate, "since": txn.position})
            conn.execute("UPDATE canonical.key_inventory SET wrapped_key = %s, scope_key_ref = %s, copies = %s"
                         " WHERE key_id = %s AND key_version = %s AND tenant_id = %s",
                         (form, candidate, Jsonb(history), key_id, kv, tenant))
            hook("rotation.after_update")
        conn.execute("UPDATE canonical.scope SET scope_key_ref = %s WHERE scope_id = %s AND tenant_id = %s",
                     (candidate, scope_id, tenant))
        conn.execute("UPDATE canonical.scope_key_version SET state = 'retired', retired_position = %s"
                     " WHERE scope_key_ref = %s AND tenant_id = %s", (txn.position, old, tenant))
        conn.execute("UPDATE canonical.scope_key_version SET state = 'live' WHERE scope_key_ref = %s"
                     " AND tenant_id = %s", (candidate, tenant))
        return {"scope_id": scope_id, "retired": old, "live": candidate, "version": version,
                "rewrapped": len(rows), "position": txn.position}

    try:
        kms.create_scope_key(candidate)
        return committer.internal(activate)
    except BaseException:
        try:
            _abandon(committer, candidate)
        except Exception:
            pass             # the candidate stays recorded; complete_destructions finishes it
        raise


def _abandon(committer: Committer, ref: str) -> bool:
    """Abandon a candidate still ``pending`` (canonical first), then remove it from the KMS.
    Returns whether the removal completed; ``False`` leaves it to ``complete_destructions``."""
    tenant = committer.tenant_id

    def fn(txn: Txn) -> bool:
        return bool(txn.conn.execute(
            "UPDATE canonical.scope_key_version SET state = 'abandoned', destroyed_position = %s"
            " WHERE scope_key_ref = %s AND tenant_id = %s AND state = 'pending'",
            (txn.position, ref, tenant)).rowcount)

    committer.internal(fn)
    with psycopg.connect(committer.conninfo, autocommit=True) as c:
        state = c.execute("SELECT state FROM canonical.scope_key_version WHERE scope_key_ref = %s"
                          " AND tenant_id = %s", (ref, tenant)).fetchone()
    if state is None or state[0] != "abandoned":
        return False          # it committed live after all, or it is not this tenant's
    return _remove(committer.kms, ref)


# ==================================================================== destruction

def _archive_copies_holding(conn: psycopg.Connection, tenant: str, created: int,
                            retired: int | None) -> list[str]:
    """Surviving archive copies whose cuts fall within the supplied version's copy interval."""
    copies = [r[0] for r in conn.execute(
        "SELECT backup_id FROM canonical.backup_inventory WHERE tenant_id = %s AND kind = 'archive'"
        " AND may_exist AND lower(covered_positions) >= %s AND (%s::bigint IS NULL OR lower(covered_positions) < %s)"
        " ORDER BY backup_id", (tenant, created, retired, retired)).fetchall()]
    copies.extend(item["copy"] for item in reconcile.source_copies(conn, tenant, created, retired)
                  if item["may_exist"])
    return copies


def _staging_holding(conn: psycopg.Connection, tenant: str, created: int, retired: int | None) -> list[str]:
    """Archives in staging that may hold a version: their cut is not yet known, or lies in its
    interval (reading I-68)."""
    return [r[0] for r in conn.execute(
        "SELECT archive_id FROM upms_meta.archive_staging WHERE tenant_id = %s AND (cut IS NULL OR"
        " (cut >= %s AND (%s::bigint IS NULL OR cut < %s))) ORDER BY archive_id",
        (tenant, created, retired, retired)).fetchall()]


@gateb_entry.guarded(data_dir=lambda committer, *args, **kwargs: committer.data_dir)
def destroy_scope_key(committer: Committer, scope_key_ref: str) -> dict:
    """Destroy one retired scope-key version (§15, R11; reading I-64).

    Returns ``{"state": "destroyed", "kms_removed": bool, ...}`` or, when something still needs the
    version, ``{"state": <its state>, "deferred": [reasons], ...}``, which changes no key, no
    key-version state and no copy (the fenced transaction still advances the tenant's position,
    F-I7P-06). Reasons: ``live`` (the scope wraps under it), ``rotation_pending`` (it is a
    rotation's candidate), ``protects_key_versions`` (a key version is wrapped under it),
    ``archive_pin`` (an archive build pins the tenant's keys), ``archive_staging`` (an archive in
    staging may hold it) and ``archive_copies`` (an archive copy that may still exist holds it;
    their ``backup_id`` values are listed). An abandoned candidate is returned as it is.
    """
    tenant = committer.tenant_id

    def fn(txn: Txn) -> dict:
        conn = txn.conn
        row = conn.execute("SELECT scope_id, state, commit_position, retired_position"
                           " FROM canonical.scope_key_version WHERE scope_key_ref = %s AND tenant_id = %s"
                           " FOR UPDATE", (scope_key_ref, tenant)).fetchone()
        if row is None:
            raise UpmsError("not_found_or_unauthorized")
        scope_id, state, created, retired = row
        out: dict = {"scope_key_ref": scope_key_ref, "scope_id": scope_id}
        if state in ("destroyed", "abandoned"):
            return {**out, "state": state, "already": True}
        reasons: list[str] = []
        if state == "live":
            reasons.append("live")
        if state == "pending":
            reasons.append("rotation_pending")
        cited = conn.execute("SELECT count(*) FROM canonical.key_inventory WHERE tenant_id = %s"
                             " AND scope_key_ref = %s AND state <> 'destroyed'", (tenant, scope_key_ref)).fetchone()[0]
        current = conn.execute("SELECT count(*) FROM canonical.scope WHERE tenant_id = %s AND scope_key_ref = %s",
                               (tenant, scope_key_ref)).fetchone()[0]
        if cited:
            reasons.append("protects_key_versions")
        if conn.execute("SELECT 1 FROM upms_meta.lifecycle_stage WHERE tenant_id = %s"
                        " AND scope_key_ref = %s LIMIT 1", (tenant, scope_key_ref)).fetchone() is not None:
            reasons.append("lifecycle_stage")
        if current and "live" not in reasons:
            reasons.append("live")
        if archive.pinned(conn, tenant):
            reasons.append("archive_pin")
        staged = _staging_holding(conn, tenant, created, retired)
        if staged:
            reasons.append("archive_staging")
        if reconcile.holds_keys(conn, tenant, created):
            reasons.append("unresolved_archive_copies")
        held = _archive_copies_holding(conn, tenant, created, retired)
        if held:
            reasons.append("archive_copies")
            out["archive_copies"] = held
        if reasons:
            return {**out, "state": state, "deferred": reasons}
        conn.execute("UPDATE canonical.scope_key_version SET state = 'destroyed', destroyed_position = %s"
                     " WHERE scope_key_ref = %s AND tenant_id = %s", (txn.position, scope_key_ref, tenant))
        return {**out, "state": "destroyed", "position": txn.position}

    out = committer.internal(fn)
    if out["state"] == "destroyed" and not out.get("already"):
        out["kms_removed"] = _remove(committer.kms, scope_key_ref)
    return out


@gateb_entry.guarded(data_dir=lambda committer: committer.data_dir)
def reclaim_scope_wrappers(committer: Committer) -> None:
    """Retry retired wrappers when the inventory no longer holds their versions."""
    tenant = committer.tenant_id
    with psycopg.connect(committer.conninfo, autocommit=True) as conn:
        if archive.pinned(conn, tenant):
            return
        ready = []
        for ref, created, retired in conn.execute(
                "SELECT scope_key_ref, commit_position, retired_position FROM canonical.scope_key_version"
                " WHERE tenant_id = %s AND state = 'retired' ORDER BY version", (tenant,)):
            if not (_archive_copies_holding(conn, tenant, created, retired)
                    or _staging_holding(conn, tenant, created, retired)
                    or reconcile.holds_keys(conn, tenant, created)):
                ready.append(ref)
    for ref in ready:
        destroy_scope_key(committer, ref)


def _remove(kms: crypto.Kms, ref: str) -> bool:
    """Remove a version whose destruction or abandonment committed; ``False`` if the KMS is
    unavailable now (the removal is then pending and ``complete_destructions`` finishes it)."""
    try:
        kms.destroy_scope_key(ref)
        return True
    except crypto.KmsUnavailable:
        return False


@gateb_entry.guarded(data_dir=lambda committer: committer.data_dir)
def complete_destructions(committer: Committer) -> list[str]:
    """Finish what destructions and failed rotations left (readings I-64, I-67): abandon every
    candidate still ``pending``, then remove from the KMS every destroyed or abandoned version it
    still holds. Returns the references removed now.

    Meant for start-up, when no rotation is running. A rotation still running when it is called is
    refused safely: its activation finds its candidate abandoned and commits nothing."""
    tenant = committer.tenant_id
    with psycopg.connect(committer.conninfo, autocommit=True) as c:
        pending = [r[0] for r in c.execute(
            "SELECT scope_key_ref FROM canonical.scope_key_version WHERE tenant_id = %s AND state = 'pending'"
            " ORDER BY scope_key_ref", (tenant,)).fetchall()]
    for ref in pending:
        committer.internal(lambda txn, ref=ref: txn.conn.execute(
            "UPDATE canonical.scope_key_version SET state = 'abandoned', destroyed_position = %s"
            " WHERE scope_key_ref = %s AND tenant_id = %s AND state = 'pending'",
            (txn.position, ref, tenant)).rowcount)
    with psycopg.connect(committer.conninfo, autocommit=True) as c:
        refs = [r[0] for r in c.execute(
            "SELECT scope_key_ref FROM canonical.scope_key_version WHERE tenant_id = %s"
            " AND state IN ('destroyed', 'abandoned') ORDER BY scope_key_ref", (tenant,)).fetchall()]
    removed = []
    for ref in refs:
        if committer.kms.has_scope_key(ref):
            committer.kms.destroy_scope_key(ref)
            removed.append(ref)
    return removed


# ==================================================================== copies

def _covers(entry: dict, created: int, cut: int) -> bool:
    since = entry.get("since", created)
    until = entry.get("until")
    return since <= cut and (until is None or cut < until)


def _recoverable(state: str, ref: str, kms: crypto.Kms | None) -> bool | None:
    """Whether a form wrapped under a scope-key version can still be unwrapped: yes while the
    version is not destroyed or abandoned; after that, whether the KMS still holds it (its removal
    may be pending), ``None`` when no KMS is given."""
    if state in ("pending", "live", "retired"):
        return True
    if kms is None:
        return None
    try:
        return kms.has_scope_key(ref)
    except crypto.KmsUnavailable:
        return None


def inventory_copies(conn: psycopg.Connection, tenant_id: str, key_id: str, key_version: int,
                     kms: crypto.Kms | None = None) -> list[dict]:
    """Every copy of one key version that is or may be recoverable (§15: "the wrapped form, caches,
    replicas and backups"; readings I-65, I-67, I-68). Each copy is a dict with a ``kind``:

    - ``wrapped``: its wrapped form under each scope-key version it has had, with ``identity``,
      ``since`` and ``until`` positions and the version's ``wrapper_state``; ``current`` marks the
      form the inventory row holds now. A superseded form is in the database's files (dead row
      versions, the write-ahead log) until PostgreSQL overwrites them; ``recoverable`` says whether
      its wrapping version can still unwrap it (``None``: unknown without the KMS);
    - ``candidate``: a rotation candidate (``pending``, or ``abandoned`` after a failed rotation)
      that may have wrapped it in an aborted activation, so a form wrapped under it may be in the
      database's files; with ``recoverable`` as above;
    - ``staging``: an archive in staging that may hold it (its ``cut`` once known);
    - ``archive``: an archive copy that may still exist and was cut after the key version was
      created, with its ``state`` and the scope-key version its key part wraps it under.

    - ``replica``: the standby may hold the wrapped version across a disable.
    - ``backup``: physical bases, archived WAL and matching key snapshots whose
      coverage may retain the version.
    """
    row = conn.execute("SELECT commit_position, scope_key_ref, copies, state,"
                       " coalesce(wrapped_removed_position, destroyed_position), subject_ref, key_kind"
                       " FROM canonical.key_inventory"
                       " WHERE tenant_id = %s AND key_id = %s AND key_version = %s",
                       (tenant_id, key_id, key_version)).fetchone()
    if row is None:
        raise UpmsError("not_found_or_unauthorized")
    created, current_ref, history, state, destroyed, subject, key_kind = row
    vs = {r[0]: r[1:] for r in conn.execute(
        "SELECT scope_key_ref, scope_id, state, commit_position, destroyed_position"
        " FROM canonical.scope_key_version WHERE tenant_id = %s", (tenant_id,)).fetchall()}
    out: list[dict] = []
    for entry in history:
        if entry.get("wrapper") != "kms":
            continue
        ident = entry["identity"]
        wstate = vs[ident][1] if ident in vs else "unknown"
        until = entry.get("until", destroyed)
        out.append({"kind": "wrapped", "identity": ident, "since": entry.get("since", created),
                    "until": until, "wrapper_state": wstate,
                    "current": ident == current_ref and until is None,
                    "recoverable": destroyed is None and
                    (_recoverable(wstate, ident, kms) if ident in vs else None)})
    scope = vs[current_ref][0] if current_ref in vs else None
    for ref, (sid, vstate, cpos, dpos) in sorted(vs.items(), key=lambda kv: kv[1][2]):
        if sid != scope or vstate not in ("pending", "abandoned"):
            continue
        if vstate == "abandoned" and dpos <= created:
            continue          # abandoned before this key version existed
        out.append({"kind": "candidate", "identity": ref, "state": vstate,
                    "recoverable": _recoverable(vstate, ref, kms)})
    for r in conn.execute("SELECT archive_id, cut FROM upms_meta.archive_staging WHERE tenant_id = %s"
                          " AND (cut IS NULL OR (cut >= %s AND (%s::bigint IS NULL OR cut < %s))) ORDER BY archive_id",
                          (tenant_id, created, destroyed, destroyed)).fetchall():
        out.append({"kind": "staging", "archive_id": r[0], "cut": r[1]})
    for r in conn.execute(
            "SELECT backup_id, archive_id, target, name, lower(covered_positions), state, closure"
            " FROM canonical.backup_inventory WHERE tenant_id = %s AND kind = 'archive' AND may_exist"
            " AND lower(covered_positions) >= %s AND (%s::bigint IS NULL OR lower(covered_positions) < %s)"
            " ORDER BY backup_id", (tenant_id, created, destroyed, destroyed)).fetchall():
        wrapper = next((e["identity"] for e in history if e.get("wrapper") == "kms" and _covers(e, created, r[4])),
                       None)
        out.append({"kind": "archive", "backup_id": r[0], "archive_id": r[1], "target_id": r[2],
                    "name": r[3], "cut": r[4], "state": r[5], "wrapper": wrapper,
                    "closure": r[6] or {"closure": "unknown"}})
    from .deletion import unit_secondary_copies
    from .replica import custody_window

    configured = conn.execute("SELECT replica_enabled FROM canonical.backup_config WHERE tenant_id = %s"
                              " ORDER BY revision_no DESC LIMIT 1", (tenant_id,)).fetchone() == (True,)
    window = custody_window(conn, tenant_id)
    copies = unit_secondary_copies(conn, tenant_id, subject, window=window)
    if (configured and destroyed is None) or _disabled_standby_hold(window, created, destroyed, copies):
        out.append({"kind": "replica", "identity": "standby",
                    "state": "enabled" if configured else "disabled", "recoverable": None})
    attested = _attested_unit_copies(conn, tenant_id, subject) if key_kind == "unit_data" else set()
    for identity, kind, target, coverage, state, due in conn.execute(
            "SELECT backup_id, kind, target, covered_positions, state, rotation_due"
            " FROM canonical.backup_inventory WHERE tenant_id = %s AND kind <> 'archive'"
            " AND exit_basis IS NULL AND (upper_inf(covered_positions) OR upper(covered_positions) > %s)"
            " AND (%s::bigint IS NULL OR coalesce(key_rewrite_position, lower(covered_positions)) IS NULL"
            " OR coalesce(key_rewrite_position, lower(covered_positions)) < %s)"
            " ORDER BY backup_id", (tenant_id, created, destroyed, destroyed)):
        cut = coverage.upper - 1 if kind == "base" and target == "secondary" and coverage.upper is not None else coverage.lower
        copy = {"kind": "backup", "backup_id": identity, "copy_kind": kind, "target": target,
                "covered_positions": [coverage.lower, coverage.upper], "cut": cut, "state": state,
                "rotation_due": None if due is None else due.astimezone(_dt.timezone.utc).isoformat()}
        if identity in attested:
            copy.update(state="attested_destroyed", exit_basis="attested", may_exist=False)
        out.append(copy)
    out.extend(item for item in reconcile.source_copies(conn, tenant_id, created, destroyed)
               if item["may_exist"])
    for record in reconcile.provider_entries(conn, tenant_id, created_position=created):
        if record["state"] == "open":
            out.append({"kind": "unresolved_copy", "restore_id": record["restore_id"], "state": "open"})
        for copy in record["residual_entries"]:
            if copy["may_exist"]:
                out.append({**copy, "kind": "archive_residual", "restore_id": record["restore_id"]})
    return out


def _derived_in_use(conn, tenant, kind, subject, version):
    if kind == "segment":
        return conn.execute(
            "SELECT 1 FROM canonical.segment WHERE tenant_id = %s AND segment_id = %s"
            " AND state IN ('building','published')", (tenant, subject)).fetchone() is not None
    if kind == "scope_index":
        params = (tenant, subject, version)
        return any(conn.execute(query, params).fetchone() is not None for query in (
            "SELECT 1 FROM canonical.segment WHERE tenant_id = %s AND scope_id = %s AND index_key_version = %s"
            " AND tier <> 'A' AND state IN ('building','published') LIMIT 1",
            "SELECT 1 FROM serving.e1_ready WHERE tenant_id = %s AND scope_id = %s AND key_version = %s",
            "SELECT 1 FROM serving.e2_ready WHERE tenant_id = %s AND scope_id = %s AND key_version = %s",
            "SELECT 1 FROM canonical.key_registry_entry WHERE tenant_id = %s AND scope = %s"
            " AND index_key_version = %s AND identifier_hmac IS NOT NULL LIMIT 1",
        ))
    if kind == "scope_hub":
        return conn.execute("SELECT 1 FROM serving.hub_line WHERE tenant_id=%s AND scope_id=%s"
                            " AND key_version=%s LIMIT 1", (tenant, subject, version)).fetchone() is not None
    return False


def _attested_unit_copies(conn, tenant, subject):
    return {ref for ref, in conn.execute(
        """SELECT a->>'copy' FROM canonical.deletion_unit u JOIN canonical.deletion d
             ON d.deletion_id = u.deletion_id AND d.tenant_id = u.tenant_id
           CROSS JOIN LATERAL jsonb_array_elements(d.attestations) a
           WHERE u.tenant_id = %s AND u.revision_id = %s AND a->>'kind' = 'attest_copy'""",
        (tenant, subject))}


def _disabled_standby_hold(window, created, destroyed, copies):
    from .replica import disabled_standby_may_hold

    disabled_at, verified_at, _ = window
    if not disabled_standby_may_hold(created, disabled_at, verified_at) or (
            destroyed is not None and destroyed <= disabled_at):
        return False
    standby = [copy for copy in copies if copy["target"] == "standby"]
    if standby:
        return any(copy["may_exist"] for copy in standby)
    # Once resynchronization is verified, subsequent retirement and destruction
    # commits replay synchronously. A later disable starts a new custody window.
    return verified_at is None


RETIRE_BATCH = 64


def _retirement_batch(conn, tenant, after):
    return conn.execute(
        "SELECT key_id, key_version, key_kind, subject_ref, commit_position, unused_position,"
        " scope_key_ref, coalesce(wrapped_removed_position, destroyed_position)"
        " FROM canonical.key_inventory WHERE tenant_id = %s AND state IN ('retired','destroy_pending')"
        " AND (key_id,key_version) > (%s, %s) ORDER BY key_id, key_version LIMIT %s",
        (tenant, *after, RETIRE_BATCH)).fetchall()


def _retirement_ready(conn, tenant, row, window):
    from .deletion import unit_secondary_copies

    key, version, kind, subject, created, unused, _, destroyed = row
    if reconcile.holds_keys(conn, tenant, created):
        return False
    if kind == "unit_data":
        if unused is None:
            return False  # only the unit's completed live cleanup retires its data key
    elif (_derived_in_use(conn, tenant, kind, subject, version)
          or _disabled_standby_hold(window, created, destroyed, ())):
        return False
    if kind != "unit_data" and conn.execute(
            "SELECT 1 FROM pg_stat_activity a JOIN canonical.key_inventory k ON k.tenant_id=%s"
            " AND (k.key_id,k.key_version)=(%s,%s) WHERE a.datname=current_database()"
            " AND a.pid<>pg_backend_pid() AND age(a.backend_xmin)>=age(k.xmin) LIMIT 1",
            (tenant, key, version)).fetchone():
        return False  # A live read can still see the old catalog and wrapped version through MVCC.
    if (_staging_holding(conn, tenant, created, destroyed)
            or _archive_copies_holding(conn, tenant, created, destroyed)):
        return False
    if kind == "unit_data":
        copies = unit_secondary_copies(conn, tenant, subject, window=window)
        if any(copy["may_exist"] for copy in copies) or _disabled_standby_hold(window, created, destroyed, copies):
            return False
    attested = _attested_unit_copies(conn, tenant, subject) if kind == "unit_data" else set()
    return conn.execute(
        "SELECT 1 FROM canonical.backup_inventory WHERE tenant_id = %s AND kind <> 'archive'"
        " AND exit_basis IS NULL AND (upper_inf(covered_positions) OR upper(covered_positions) > %s)"
        " AND (%s::bigint IS NULL OR coalesce(key_rewrite_position, lower(covered_positions)) IS NULL"
        " OR coalesce(key_rewrite_position, lower(covered_positions)) < %s)"
        " AND NOT (backup_id = ANY(%s)) LIMIT 1",
        (tenant, created, destroyed, destroyed, sorted(attested))).fetchone() is None


def retirement_plan(conn, tenant, after):
    """Find one bounded page of actionable keys without holding the commit lock."""
    from .replica import custody_window

    if archive.pinned(conn, tenant):
        return [], after
    rows = _retirement_batch(conn, tenant, after)
    window = custody_window(conn, tenant) if rows else None
    ready = []
    for row in rows:
        key, version, kind, subject, _, unused, _, removed = row
        if removed is None:
            # Clear unused wrappers before the next backup so that new copies
            # cannot indefinitely add custody to a retired version.
            unused_live = unused is not None if kind == "unit_data" else not _derived_in_use(
                conn, tenant, kind, subject, version)
            if unused_live:
                ready.append((key, version))
                continue
        if _retirement_ready(conn, tenant, row, window):
            ready.append((key, version))
    return ready, rows[-1][:2] if len(rows) == RETIRE_BATCH else ("", 0)


@gateb_entry.guarded(data_dir=lambda txn, **kwargs: txn._committer.data_dir)
def destroy_retired(txn, *, after=("", 0), planned=None):
    """Recheck and finalize retired versions after the last listed copy has left."""
    from .replica import custody_window

    conn, tenant = txn.conn, txn.tenant_id
    if archive.pinned(conn, tenant):
        return
    if planned is None:
        planned = [row[:2] for row in _retirement_batch(conn, tenant, after)]
    if not planned:
        return
    # Older archives can still hold wrapped forms after live payload cleanup.
    # Report each exit to the affected deletion's compact custody summary.
    ids, versions = map(list, zip(*planned))
    conn.execute(
        """WITH cleared AS (
             UPDATE canonical.key_inventory k SET wrapped_key = ''::bytea, wrapped_removed_position = %s
             FROM unnest(%s::text[], %s::integer[]) AS b(key_id,key_version)
             WHERE k.tenant_id = %s AND (k.key_id,k.key_version) = (b.key_id,b.key_version)
             AND k.key_kind = 'unit_data' AND k.state = 'destroy_pending'
             AND k.unused_position IS NOT NULL AND k.wrapped_removed_position IS NULL
             AND k.destroyed_position IS NULL
             RETURNING k.tenant_id, k.subject_ref
           ), exits AS (
             SELECT u.deletion_id, count(*) AS count FROM cleared c JOIN canonical.deletion_unit u
              ON u.tenant_id = c.tenant_id AND u.revision_id = c.subject_ref GROUP BY u.deletion_id
           )
           UPDATE canonical.deletion d SET custody_summary = d.custody_summary || jsonb_build_object(
               'legacy_pending', greatest(0, (d.custody_summary->>'legacy_pending')::bigint - e.count),
               'legacy_exit', greatest(%s, (d.custody_summary->>'legacy_exit')::bigint))
           FROM exits e WHERE d.deletion_id = e.deletion_id
             AND (d.custody_summary->>'legacy_pending')::bigint > 0""",
        (txn.position, ids, versions, tenant, txn.position))
    candidates = conn.execute(
        "SELECT k.key_id, k.key_version, k.key_kind, k.subject_ref, k.commit_position, k.unused_position,"
        " k.scope_key_ref, coalesce(k.wrapped_removed_position, k.destroyed_position)"
        " FROM canonical.key_inventory k JOIN unnest(%s::text[], %s::integer[]) AS b(key_id,key_version)"
        " USING (key_id,key_version) WHERE k.tenant_id = %s AND k.state IN ('retired','destroy_pending')",
        (ids, versions, tenant)).fetchall()
    window = custody_window(conn, tenant) if candidates else None
    for row in candidates:
        key, version, kind, subject, _, _, _, removed = row
        if kind != "unit_data" and removed is None and not _derived_in_use(conn, tenant, kind, subject, version):
            conn.execute("UPDATE canonical.key_inventory SET wrapped_key=''::bytea, wrapped_removed_position=%s"
                         " WHERE key_id=%s AND key_version=%s", (txn.position, key, version))
            row = (*row[:-1], txn.position)
        if not _retirement_ready(conn, tenant, row, window):
            continue
        key, version, _, subject, _, _, wrapper, destroyed = row
        if destroyed is None:
            txn._committer.kms.has_scope_key(wrapper)
        txn._committer.key_cache.drop_subject(subject)
        conn.execute(
            "UPDATE canonical.key_inventory SET wrapped_key = ''::bytea, state = 'destroyed',"
            " destroyed_position = %s WHERE tenant_id = %s AND key_id = %s AND key_version = %s",
            (txn.position, tenant, key, version))
