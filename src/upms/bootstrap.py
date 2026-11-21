"""Tenant bootstrap: the state ``upms init`` creates before the first operation.

Creates, in one canonical transaction under the committer's fence: the human
principal (§4.1) with a keyed hash of its credential (§4.2), the service
principals, the personal scope with its KMS scope key, the default permission
revision ``owner rwcm · other ----`` (core §7.3.8), the first scope
configuration with the default session grant of §4.4, and the scope's epoch row.
"""
from __future__ import annotations

import hashlib
import hmac

from psycopg.types.json import Jsonb

from .committer import Committer
from .ids import new_id

SERVICES = ("capture", "indexer", "purge", "projection", "recovery", "cli", "mcp")

DEFAULT_SESSION_GRANT = {
    "read": True,
    "write_own": True,          # add records; correct, suppress, redact, delete what this session wrote
    "write_others": False,      # records by direct entry or other sessions need direct entry
    "curate": False,
    "manage": False,
}


def credential_hmac(server_key: bytes, credential: bytes) -> bytes:
    """Keyed hash of a credential; ``upmsd`` stores only this (§4.2)."""
    return hmac.new(server_key, credential, hashlib.sha256).digest()


def init_tenant(committer: Committer, *, server_key: bytes, owner_credential: bytes,
                service_credentials: dict[str, bytes], quota_bytes: int,
                narrative_language: str = "en") -> dict:
    if set(service_credentials) != set(SERVICES):
        raise ValueError("a credential is needed for every service principal")
    owner_id, scope_id = new_id(), new_id()
    scope_key_ref = committer.kms.create_scope_key()
    conn = committer._connection()
    with conn.transaction():
        position, at = committer._begin(conn)
        common = {"tenant_id": committer.tenant_id, "commit_position": position, "committed_at": at}

        def ins(table: str, row: dict) -> None:
            row = {**row, **common}
            conn.execute(
                f"INSERT INTO canonical.{table} ({', '.join(row)}) VALUES ({', '.join(['%s'] * len(row))})",
                list(row.values()))

        ins("principal", {"principal_id": owner_id, "principal_kind": "human",
                          "credential_hmac": credential_hmac(server_key, owner_credential)})
        services = {}
        for name in SERVICES:
            services[name] = new_id()
            ins("principal", {"principal_id": services[name], "principal_kind": "service",
                              "service_name": name,
                              "credential_hmac": credential_hmac(server_key, service_credentials[name])})
        ins("scope", {"scope_id": scope_id, "scope_type": "personal", "owner": owner_id,
                      "config_revision": 1, "scope_key_ref": scope_key_ref})
        # The scope key's version 1 (§15; reading I-61).
        ins("scope_key_version", {"scope_key_ref": scope_key_ref, "scope_id": scope_id, "version": 1,
                                  "state": "live"})
        ins("permission_revision", {"scope_id": scope_id, "revision_no": 1, "entries": Jsonb(
            [{"who": "owner", "rights": "rwcm"}, {"who": "other", "rights": "----"}])})
        ins("scope_config", {"scope_id": scope_id, "revision_no": 1,
                             # The profile binds local processors only (profile §3.1); the
                             # language identifier is the one this implementation runs so far.
                             "eligible_processors": Jsonb(["upms.lang"]),
                             "narrative_language": narrative_language, "quota_bytes": quota_bytes,
                             "default_session_grant": Jsonb(DEFAULT_SESSION_GRANT)})
        ins("epoch", {"scope_id": scope_id})
    return {"owner": owner_id, "scope": scope_id, "services": services,
            "scope_key_ref": scope_key_ref, "position": position}
