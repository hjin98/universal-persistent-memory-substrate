"""Scope-key rotation and destruction, and the key inventory's copies (D4 0.51 §15, §5.2; R11).

A scope key wraps the data, index, segment and hub keys of its scope; it is held by the KMS and
never leaves it except inside archives (§14.5 step 3). Its **versions** are KMS state (§15): each
version is one key in the KMS under its own reference, and ``canonical.scope_key_version`` records
the scope it serves, its version number and its state (reading I-61).

**Rotation** (``rotate_scope_key``) creates a new version in the KMS, durably, and then in one
fenced canonical transaction rewraps every key version the old version protects under the new one,
points the scope at the new version and retires the old one. The data keys themselves do not
change, so no payload is re-encrypted and the key cache stays valid (reading I-62).

**Destruction** (``destroy_scope_key``) removes a retired version from the KMS once nothing needs
it (R11): no key version is wrapped under it, no archive build pins the tenant's keys, and no
archive copy that may still exist was cut while the version was in use. Otherwise it is deferred
with its reasons and changes nothing. The canonical state moves to ``destroyed`` first and the KMS
removal follows; an interrupted removal completes on the next call (reading I-64).

**Copies** (``inventory_copies``) lists every recoverable copy of one key version: its wrapped
form under each scope-key version it has had, the ``upmsd`` key cache while it holds the version,
and each archive copy that may still exist and was cut after the version was created (reading I-65).

Per-unit cryptographic erasure is not claimed: the local key store is not a qualifying KMS
(profile §3.6; reading I-11). Destroying a scope key removes it from this machine's KMS; archives
keep their own copies under the recovery key, which is why a version is destroyed only once no
archive copy holding it may still exist.
"""
from __future__ import annotations

import psycopg
from psycopg.types.json import Jsonb

from . import archive, crypto
from .committer import Committer, Txn
from .errors import UpmsError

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

def rotate_scope_key(committer: Committer, scope_id: str) -> dict:
    """Rotate ``scope_id``'s scope key (§15; reading I-62).

    Raises ``crypto.KmsUnavailable`` if the KMS is unavailable, before or during the rewrap; the
    transaction then commits nothing and the scope keeps its version. A new version created in the
    KMS by a rotation that did not commit is cited by nothing: no wrap uses it and no archive
    exports it (reading I-62).
    """
    kms = committer.kms
    tenant = committer.tenant_id
    with psycopg.connect(committer.conninfo, autocommit=True) as c:
        row = c.execute("SELECT scope_key_ref FROM canonical.scope WHERE scope_id = %s AND tenant_id = %s",
                        (scope_id, tenant)).fetchone()
    if row is None:
        raise UpmsError("not_found_or_unauthorized")
    if not kms.has_scope_key(row[0]):       # unavailable raises here, before a key is created
        raise crypto.ScopeKeyAbsent(row[0])
    new_ref = kms.create_scope_key()

    def fn(txn: Txn) -> dict:
        conn = txn.conn
        row = conn.execute("SELECT scope_key_ref FROM canonical.scope WHERE scope_id = %s AND tenant_id = %s"
                           " FOR UPDATE", (scope_id, tenant)).fetchone()
        if row is None:
            raise UpmsError("not_found_or_unauthorized")
        old = row[0]
        live = conn.execute("SELECT version FROM canonical.scope_key_version WHERE tenant_id = %s"
                            " AND scope_key_ref = %s AND scope_id = %s AND state = 'live' FOR UPDATE",
                            (tenant, old, scope_id)).fetchone()
        if live is None:
            raise UpmsError("revision_conflict")
        rows = conn.execute(
            "SELECT key_id, key_version, subject_ref, wrapped_key, copies FROM canonical.key_inventory"
            " WHERE tenant_id = %s AND scope_key_ref = %s AND state <> 'destroyed'"
            " ORDER BY key_id, key_version FOR UPDATE", (tenant, old)).fetchall()
        for key_id, version, subject, wrapped, copies in rows:
            context = crypto.wrap_context(tenant, key_id, version, subject)
            key = kms.unwrap(old, bytes(wrapped), context)
            rewrapped = kms.wrap(new_ref, key, context)
            del key
            history = []
            for entry in copies:
                entry = dict(entry)
                if entry.get("wrapper") == "kms" and entry.get("identity") == old and "until" not in entry:
                    entry["until"] = txn.position
                history.append(entry)
            history.append({"wrapper": "kms", "identity": new_ref, "since": txn.position})
            conn.execute("UPDATE canonical.key_inventory SET wrapped_key = %s, scope_key_ref = %s, copies = %s"
                         " WHERE key_id = %s AND key_version = %s AND tenant_id = %s",
                         (rewrapped, new_ref, Jsonb(history), key_id, version, tenant))
        conn.execute("UPDATE canonical.scope SET scope_key_ref = %s WHERE scope_id = %s AND tenant_id = %s",
                     (new_ref, scope_id, tenant))
        conn.execute("UPDATE canonical.scope_key_version SET state = 'retired', retired_position = %s"
                     " WHERE scope_key_ref = %s AND tenant_id = %s", (txn.position, old, tenant))
        txn.insert("scope_key_version", {"scope_key_ref": new_ref, "scope_id": scope_id,
                                         "version": live[0] + 1, "state": "live"})
        return {"scope_id": scope_id, "retired": old, "live": new_ref, "version": live[0] + 1,
                "rewrapped": len(rows), "position": txn.position}

    return committer.internal(fn)


# ==================================================================== destruction

def _archive_copies_holding(conn: psycopg.Connection, tenant: str, created: int,
                            retired: int | None) -> list[str]:
    """Archive copies that may still exist and were cut while a version was in use: created at or
    before the cut, and retired after it (a rotation committed at ``p`` is seen by cuts ≥ ``p``)."""
    return [r[0] for r in conn.execute(
        "SELECT backup_id FROM canonical.backup_inventory WHERE tenant_id = %s AND kind = 'archive'"
        " AND may_exist AND lower(covered_positions) >= %s AND (%s::bigint IS NULL OR lower(covered_positions) < %s)"
        " ORDER BY backup_id", (tenant, created, retired, retired)).fetchall()]


def destroy_scope_key(committer: Committer, scope_key_ref: str) -> dict:
    """Destroy one retired scope-key version (§15, R11; reading I-64).

    Returns ``{"state": "destroyed", "kms_removed": bool, ...}`` or, when something still needs the
    version, ``{"state": <its state>, "deferred": [reasons], ...}`` with nothing changed. Reasons:
    ``live`` (the scope wraps under it), ``protects_key_versions`` (a key version is wrapped under
    it), ``archive_pin`` (an archive build pins the tenant's keys) and ``archive_copies`` (an archive
    copy that may still exist holds it; their ``backup_id`` values are listed).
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
        if state == "destroyed":
            return {**out, "state": "destroyed", "already": True}
        reasons: list[str] = []
        if state == "live":
            reasons.append("live")
        cited = conn.execute("SELECT count(*) FROM canonical.key_inventory WHERE tenant_id = %s"
                             " AND scope_key_ref = %s AND state <> 'destroyed'", (tenant, scope_key_ref)).fetchone()[0]
        current = conn.execute("SELECT count(*) FROM canonical.scope WHERE tenant_id = %s AND scope_key_ref = %s",
                               (tenant, scope_key_ref)).fetchone()[0]
        if cited:
            reasons.append("protects_key_versions")
        if current and "live" not in reasons:
            reasons.append("live")
        if archive.pinned(conn, tenant):
            reasons.append("archive_pin")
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
    if out["state"] == "destroyed":
        out["kms_removed"] = _remove(committer.kms, scope_key_ref)
    return out


def _remove(kms: crypto.Kms, ref: str) -> bool:
    """Remove a version whose destruction committed; ``False`` if the KMS is unavailable now (the
    removal is then pending and ``complete_destructions`` finishes it)."""
    try:
        kms.destroy_scope_key(ref)
        return True
    except crypto.KmsUnavailable:
        return False


def complete_destructions(committer: Committer) -> list[str]:
    """Remove from the KMS every version whose destruction committed but whose removal did not
    complete (reading I-64). Returns the references removed now."""
    with psycopg.connect(committer.conninfo, autocommit=True) as c:
        refs = [r[0] for r in c.execute(
            "SELECT scope_key_ref FROM canonical.scope_key_version WHERE tenant_id = %s AND state = 'destroyed'"
            " ORDER BY scope_key_ref", (committer.tenant_id,)).fetchall()]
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


def inventory_copies(conn: psycopg.Connection, tenant_id: str, key_id: str, key_version: int,
                     cache: crypto.KeyCache | None = None) -> list[dict]:
    """Every recoverable copy of one key version (§15: "the wrapped form, caches, replicas and
    backups"; reading I-65). Each copy is a dict with a ``kind``:

    - ``wrapped``: the inventory's wrapped form under each scope-key version, with ``identity``,
      ``since`` and ``until`` positions; ``current`` marks the form the inventory row holds now;
    - ``cache``: the ``upmsd`` key cache holds the unwrapped version (from ``cache.held``);
    - ``archive``: an archive copy that may still exist and was cut after the key version was
      created, with the scope-key version its key part wraps it under.

    The pilot has no replica (profile §3.5), so no ``replica`` copy occurs.
    """
    row = conn.execute("SELECT commit_position, scope_key_ref, copies, state FROM canonical.key_inventory"
                       " WHERE tenant_id = %s AND key_id = %s AND key_version = %s",
                       (tenant_id, key_id, key_version)).fetchone()
    if row is None:
        raise UpmsError("not_found_or_unauthorized")
    created, current_ref, history, state = row
    out: list[dict] = []
    for entry in history:
        if entry.get("wrapper") != "kms":
            continue
        out.append({"kind": "wrapped", "identity": entry["identity"], "since": entry.get("since", created),
                    "until": entry.get("until"),
                    "current": entry["identity"] == current_ref and "until" not in entry})
    if cache is not None:
        at = cache.held(key_id, key_version)
        if at is not None:
            out.append({"kind": "cache", "identity": "upmsd", "unwrapped_at": at})
    for r in conn.execute(
            "SELECT backup_id, archive_id, target, name, lower(covered_positions), state"
            " FROM canonical.backup_inventory WHERE tenant_id = %s AND kind = 'archive' AND may_exist"
            " AND lower(covered_positions) >= %s ORDER BY backup_id", (tenant_id, created)).fetchall():
        wrapper = next((e["identity"] for e in history if e.get("wrapper") == "kms" and _covers(e, created, r[4])),
                       None)
        out.append({"kind": "archive", "backup_id": r[0], "archive_id": r[1], "target_id": r[2],
                    "name": r[3], "cut": r[4], "state": r[5], "wrapper": wrapper})
    return out
