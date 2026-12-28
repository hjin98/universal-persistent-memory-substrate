"""Sessions and context-sharing groups (D4 0.38 §4.3; core §8.2; profile 0.44 session identity).

``upms-mcp`` opens a session at MCP ``initialize`` with ``session_open``. The
binding decides how sessions map to context-sharing groups:

* ``conservative`` (core §8.2; the profile's rule while P-4's residuals are
  open): every agent session of the owner is in one group, so any guarantee
  that depends on unshared context treats them as one.
* ``per_session``: a session whose key matches an open session resumes it
  (resume, compaction); a new session gets its own group; a fork is placed
  in its parent's group. A fork whose parent is unknown is refused
  (``not_found_or_unauthorized``): naming a group does not make other
  sessions share it, so no fallback group is invented (F-I3-11).

Every identity involved (owner, transmitter, scope, resumed session, parent)
must belong to the committer's tenant (F-I3-12).

The session key is stored only as a keyed hash. Group membership is the
append-only ``session_group_history``; release contents are immutable once
committed, so an exposure edge expands to exactly the releases it covers.
Direct entry has no session.
"""
from __future__ import annotations

import hashlib
import hmac

from .db.serving import connect

from .committer import CommitResult, Committer, Txn
from .errors import UpmsError
from .ids import new_id

BINDINGS = ("conservative", "per_session")


def _key_hmac(committer: Committer, session_key: str) -> bytes:
    return hmac.new(committer.request_key, b"upms/session_key/v1|" + session_key.encode("utf-8"),
                    hashlib.sha256).digest()


def conservative_group(owner: str) -> str:
    return "all-sessions-of:" + owner


def session_open(committer: Committer, *, owner: str, transmitter: str, request_id: str,
                 integration_name: str, integration_build: str, binding: str,
                 session_key: str | None = None, forked_from_key: str | None = None) -> CommitResult:
    if binding not in BINDINGS:
        raise ValueError(f"unknown binding {binding!r}")
    # The digest of the logical arguments is stored only keyed (reading I-13), so the
    # session keys may be part of them: a retry with another key is another request.
    logical = {"owner": owner, "integration": [integration_name, integration_build],
               "binding": binding, "session_key": session_key, "forked_from_key": forked_from_key}

    def authorize(txn: Txn) -> None:
        row = txn.conn.execute(
            "SELECT (SELECT principal_kind FROM canonical.principal WHERE principal_id = %s AND tenant_id = %s),"
            "       (SELECT service_name FROM canonical.principal WHERE principal_id = %s AND tenant_id = %s)",
            (owner, txn.tenant_id, transmitter, txn.tenant_id)).fetchone()
        if row[0] != "human" or row[1] != "mcp":       # only this tenant's upms-mcp, for its user
            raise UpmsError("forbidden")

    def apply(txn: Txn) -> dict:
        key_hmac = _key_hmac(committer, session_key) if session_key else None
        if binding == "per_session" and key_hmac is not None:
            row = txn.conn.execute(
                "SELECT session_id FROM canonical.session WHERE tenant_id = %s AND session_key_hmac = %s"
                " AND principal_id = %s AND ended_by_restore IS NULL",   # an ended session never resumes
                (txn.tenant_id, key_hmac, owner)).fetchone()
            if row is not None:
                return {"session_id": row[0], "resumed": True}
        parent = None
        if forked_from_key is not None:
            p = txn.conn.execute(          # the open session under the key, else the latest ended one
                "SELECT session_id FROM canonical.session WHERE tenant_id = %s AND session_key_hmac = %s"
                " AND principal_id = %s ORDER BY (ended_by_restore IS NULL) DESC, commit_position DESC LIMIT 1",
                (txn.tenant_id, _key_hmac(committer, forked_from_key), owner)).fetchone()
            if p is None:
                raise UpmsError("not_found_or_unauthorized")     # F-I3-11: fail closed
            parent = p[0]
        sid = new_id()
        txn.insert("session", {"session_id": sid, "principal_id": owner,
                               "integration_name": integration_name,
                               "integration_build": integration_build,
                               "session_key_hmac": key_hmac if binding == "per_session" else None,
                               "forked_from": parent})
        if binding == "conservative":
            group = conservative_group(owner)
        elif parent is not None:
            group = txn.conn.execute(
                "SELECT group_id FROM canonical.session_group_history WHERE session_id = %s"
                " ORDER BY from_position DESC LIMIT 1", (parent,)).fetchone()[0]
        else:
            group = "session:" + sid
        txn.insert("session_group_history", {"session_id": sid, "from_position": txn.position,
                                             "group_id": group})
        return {"session_id": sid, "resumed": False, "group_id": group}

    with connect(committer.conninfo, autocommit=True) as c:
        scope = committer.result_scope_for(c, owner, None)      # this tenant's user's personal scope
    return committer.commit(principal=transmitter, request_id=request_id, operation="session_open",
                            logical_args=logical, result_scope=scope, authorize=authorize, apply=apply)


def group_of(conn, session_id: str, at_position: int, tenant: str) -> str | None:
    """The session's context-sharing group at a commit position of ``tenant``; a session of
    another tenant has none here (F-I5-05)."""
    row = conn.execute("SELECT group_id FROM canonical.session_group_history WHERE session_id = %s"
                       " AND tenant_id = %s AND from_position <= %s ORDER BY from_position DESC LIMIT 1",
                       (session_id, tenant, at_position)).fetchone()
    return row[0] if row else None
