"""Encrypted serving copies of delivered hub lines."""
import hmac
import json
from dataclasses import replace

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


def _digest(committer, fields):
    return hmac.digest(committer.content_key(), fields, "sha256")


def load(conn, committer, scopes, lines):
    """Reuse a body only after the current projection independently authorizes its contents."""
    if not lines:
        return lines
    stored = {(scope, handle): (version, digest, sealed) for scope, handle, version, digest, sealed in conn.execute(
        "SELECT scope_id,handle,key_version,body_digest,sealed FROM serving.hub_line"
        " WHERE tenant_id=%s AND scope_id=ANY(%s) AND handle=ANY(%s)",
        (committer.tenant_id, scopes, [line.handle for line in lines]))}
    clock = committer.key_cache.clock
    leases = {}
    result = []
    for line in lines:
        entry = stored.get((line.scope, line.handle))
        if entry is None or entry[1] != _digest(committer, canonical.dumps(line.fields)):
            result.append(line)
            continue
        version, _, sealed = entry
        binding = line.scope, version
        if binding not in leases:
            row = _key_row(conn, committer.tenant_id, "scope_hub", line.scope, version)
            if row is None:
                raise UpmsError("payload_unavailable", reason="hub_key")
            leases[binding] = _lease(committer, row, line.scope)
        try:
            lease = leases[binding]
            raw = crypto.open_sealed(lease.use(clock), committer.tenant_id, line.scope,
                                     _purpose(line.scope, line.handle, version), sealed)
            lease.use(clock)
            if not hmac.compare_digest(entry[1], _digest(committer, raw)):
                raise ValueError("hub body digest")
            result.append(replace(line, fields=json.loads(raw)))
        except (InvalidTag, ValueError):
            raise UpmsError("payload_unavailable", reason="hub_integrity") from None
    return result


def save(txn, lines):
    """Persist the last delivered page per scope in the release-record transaction."""
    committer = txn._committer
    clock = committer.key_cache.clock
    by_scope = {}
    for line in lines:
        by_scope.setdefault(line.scope, {})[line.handle] = canonical.dumps(line.fields)
    for scope, fields in by_scope.items():
        row = _key_row(txn.conn, txn.tenant_id, "scope_hub", scope)
        existing = row is not None
        if not existing:
            row = _new_scope_key(txn, scope, "scope_hub")
        version = row[1]
        lease = _lease(committer, row, scope, cache=existing)
        drop(txn, [scope])
        with txn.conn.cursor() as cursor:
            cursor.executemany(
                "INSERT INTO serving.hub_line (tenant_id, scope_id, handle, key_version, body_digest, sealed)"
                " VALUES (%s,%s,%s,%s,%s,%s)",
                [(txn.tenant_id, scope, handle, version, _digest(committer, raw),
                  crypto.seal(lease.use(clock), txn.tenant_id, scope, _purpose(scope, handle, version), raw))
                 for handle, raw in fields.items()])


def drop(txn, scopes):
    txn.conn.execute("DELETE FROM serving.hub_line WHERE tenant_id=%s AND scope_id=ANY(%s)",
                     (txn.tenant_id, scopes))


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
    for handle, sealed in conn.execute(
            "SELECT handle,sealed FROM serving.hub_line WHERE tenant_id=%s AND scope_id=%s AND key_version=%s",
            (tenant, scope, previous[1])):
        try:
            raw = crypto.open_sealed(old.use(clock), tenant, scope, _purpose(scope, handle, previous[1]), sealed)
        except (InvalidTag, ValueError):
            raise UpmsError("payload_unavailable", reason="hub_integrity") from None
        sealed = crypto.seal(replacement.use(clock), tenant, scope, _purpose(scope, handle, new[1]), raw)
        conn.execute("UPDATE serving.hub_line SET key_version=%s,sealed=%s"
                     " WHERE tenant_id=%s AND scope_id=%s AND handle=%s",
                     (new[1], sealed, tenant, scope, handle))
