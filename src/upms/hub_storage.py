"""Encrypted, caller-independent recent-event hub projection."""
import json

from cryptography.exceptions import InvalidTag

from . import canonical, crypto, lexical
from .errors import UpmsError
from .index_jobs import _key_row, _new_scope_key


def _lease(committer, row, scope, *, cache=True):
    identity, version, wrapped, wrapper = row
    try:
        key, at = committer.unwrap_with_time(identity, version, scope, bytes(wrapped), wrapper, cache=cache)
    except (InvalidTag, crypto.ScopeKeyAbsent, ValueError):
        raise UpmsError("payload_unavailable", reason="hub_key") from None
    return lexical.Lease(key, crypto.KeyCache.expires_at(at))


def _purpose(scope, handle, version):
    return f"hub-line/{scope}/{handle}/{version}"


def store_event(txn, scope, revision, fields):
    committer = txn._committer
    row = _key_row(txn.conn, txn.tenant_id, "scope_hub", scope)
    existing = row is not None
    if not existing:
        row = _new_scope_key(txn, scope, "scope_hub")
    version = row[1]
    lease = _lease(committer, row, scope, cache=existing)
    sealed = crypto.seal(lease.use(committer.key_cache.clock), txn.tenant_id, scope,
                         _purpose(scope, revision, version), canonical.dumps(fields))
    txn.conn.execute(
        "INSERT INTO serving.hub_line (tenant_id,scope_id,handle,key_version,sealed) VALUES (%s,%s,%s,%s,%s)"
        " ON CONFLICT (tenant_id,scope_id,handle) DO NOTHING",
        (txn.tenant_id, scope, revision, version, sealed))


def read_event(conn, committer, scope, revision, version, sealed, leases):
    """Open one projected line, with canonical reconstruction when the projection cannot be read."""
    if sealed is None:
        return None
    try:
        clock = committer.key_cache.clock
        binding = scope, version
        lease = leases.get(binding)
        if lease is None or clock() >= lease.deadline:
            row = _key_row(conn, committer.tenant_id, "scope_hub", scope, version)
            if row is None:
                return None
            lease = leases[binding] = _lease(committer, row, scope)
        raw = crypto.open_sealed(lease.use(clock), committer.tenant_id, scope,
                                 _purpose(scope, revision, version), sealed)
        lease.use(clock)
        return json.loads(raw)
    except (UpmsError, InvalidTag, ValueError):
        return None


def drop(txn, scopes, revisions):
    if revisions:
        removed = txn.conn.execute(
            "DELETE FROM serving.hub_line WHERE tenant_id=%s AND scope_id=ANY(%s) AND handle=ANY(%s)",
            (txn.tenant_id, scopes, revisions)).rowcount
        if removed:
            record_exit(txn)


def record_exit(txn):
    txn.conn.execute("INSERT INTO upms_meta.hub_custody_exit (tenant_id,commit_position) VALUES (%s,%s)"
                     " ON CONFLICT (tenant_id) DO UPDATE SET commit_position=excluded.commit_position",
                     (txn.tenant_id, txn.position))


def rotate(txn, scope):
    conn, tenant, committer = txn.conn, txn.tenant_id, txn._committer
    previous = _key_row(conn, tenant, "scope_hub", scope)
    if previous is not None:
        old = _lease(committer, previous, scope)
        conn.execute("UPDATE canonical.key_inventory SET state='retired', unused_position=%s"
                     " WHERE tenant_id=%s AND key_id=%s AND key_version=%s",
                     (txn.position, tenant, previous[0], previous[1]))
    else:
        old = None
    new = _new_scope_key(txn, scope, "scope_hub")
    if old is None:
        return
    replacement = _lease(committer, new, scope, cache=False)
    clock = committer.key_cache.clock
    rows = conn.execute(
            "SELECT handle,sealed FROM serving.hub_line WHERE tenant_id=%s AND scope_id=%s AND key_version=%s",
            (tenant, scope, previous[1])).fetchall()
    for handle, sealed in rows:
        try:
            raw = crypto.open_sealed(old.use(clock), tenant, scope, _purpose(scope, handle, previous[1]), sealed)
        except (InvalidTag, ValueError):
            raise UpmsError("payload_unavailable", reason="hub_integrity") from None
        sealed = crypto.seal(replacement.use(clock), tenant, scope, _purpose(scope, handle, new[1]), raw)
        conn.execute("UPDATE serving.hub_line SET key_version=%s,sealed=%s"
                     " WHERE tenant_id=%s AND scope_id=%s AND handle=%s",
                     (new[1], sealed, tenant, scope, handle))
    if rows:
        record_exit(txn)
