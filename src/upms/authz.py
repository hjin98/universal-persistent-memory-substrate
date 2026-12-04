"""Authentication and authorization (D4 0.38 §4.2, §4.4, §7.1, §7.2).

**Authentication** compares a presented credential's keyed hash with the
stored one; anything else is ``unauthenticated`` with no further information.

**Authorization** for principal *p*, session *s* (if any) and target *t*
(§7.1), in this slice:

1. rights on *t*'s home scope are the union of the matching entries of the
   scope's latest permission revision: ``owner`` matches the scope's owner and
   ``other`` every human user of the scope's tenant (core §7.3.1); service and
   front-end principals hold no scope rights (they act by component role).
   The owner of *t* also holds ``read`` on *t* (own-record entitlement);
2. for an agent session, intersect with the session grant (§4.4);
3. then restriction tags (the reader must satisfy every tag; a tag whose
   semantics this slice does not define denies), tombstones, and archive state
   for proactive routes;
4. unknown permission state, an unknown scope, principal or session denies,
   before any entitlement is added (F-I3-08).

``write`` without ``read`` is valid (core §7.3.3): an operation needing
``write`` on a scope does not also need ``read``.

There are no deny entries and no inheritance. A caller without ``read`` gets
``not_found_or_unauthorized`` whether or not the target exists (§7.2); a
caller who may read the target but lacks the right for the operation gets
``forbidden``.

Not here yet: correction state and barriers (§12, §13.2), which narrow reads
further once their records exist.
"""
from __future__ import annotations

import hmac
import re
from dataclasses import dataclass
from typing import Callable

import psycopg

from .bootstrap import credential_hmac
from .errors import UpmsError

# Restriction-tag semantics defined in this slice: none, so every tag denies (§7.1 item 3).
TAG_SEMANTICS: dict[str, Callable[["Caller"], bool]] = {}

RIGHTS = "rwcm"


@dataclass(frozen=True)
class Caller:
    principal: str
    session_id: str | None = None
    route: str = "explicit"  # explicit, proactive, history text, or inspection metadata


def authenticate(conn: psycopg.Connection, server_key: bytes, credential: bytes) -> str:
    """The principal whose stored keyed hash matches ``credential``; else ``unauthenticated``."""
    digest = credential_hmac(server_key, credential)
    for principal, stored in conn.execute("SELECT principal_id, credential_hmac FROM canonical.principal"):
        if hmac.compare_digest(bytes(stored), digest):
            return principal
    raise UpmsError("unauthenticated")


def scope_rights(conn: psycopg.Connection, principal: str, scope_id: str) -> set[str] | None:
    """The principal's rights on the scope, or ``None`` when the permission state is unknown."""
    state = _scope_evaluation(conn, principal, scope_id)
    return None if state is None else state[0]


def valid_permission_entries(entries: object) -> bool:
    """Recognize a complete Slice 1a-core permission revision before using it."""
    if not isinstance(entries, list) or not 1 <= len(entries) <= 2:
        return False
    principals = set()
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != {"who", "rights"}:
            return False
        who, rights = entry["who"], entry["rights"]
        if (who not in ("owner", "other") or who in principals or not isinstance(rights, str)
                or not re.fullmatch(r"[r-][w-][c-][m-]", rights)):
            return False
        principals.add(who)
    return "owner" in principals


def _scope_evaluation(conn, principal: str, scope_id: str):
    row = conn.execute(
        "SELECT s.owner, s.tenant_id, p.entries, p.revision_no FROM canonical.scope s JOIN LATERAL ("
        "  SELECT entries, revision_no FROM canonical.permission_revision WHERE scope_id = s.scope_id"
        "  ORDER BY revision_no DESC LIMIT 1) p ON true WHERE s.scope_id = %s", (scope_id,)).fetchone()
    if row is None:
        return None                                   # unknown scope or permission state
    owner, tenant, entries, revision = row
    if not valid_permission_entries(entries):
        return None
    who = conn.execute("SELECT principal_kind, tenant_id FROM canonical.principal WHERE principal_id = %s",
                       (principal,)).fetchone()
    if who is None:
        return None                                   # unknown principal
    kind, principal_tenant = who
    if kind != "human" or principal_tenant != tenant:
        return set(), revision, [], set()              # services act by component role, never by entries
    matching = {"other"} | ({"owner"} if principal == owner else set())
    out: set[str] = set()
    for e in entries:
        if e.get("who") in matching:
            out |= {c for c in e.get("rights", "") if c in RIGHTS}
    return out, revision, entries, matching


def session_grant(conn: psycopg.Connection, session_id: str, scope_id: str,
                  principal: str) -> dict | None:
    """The session's latest revision, falling back to the scope's configured default."""
    selected = grant_selection(conn, session_id, scope_id, principal)
    return selected["grant"] if selected is not None else None


def grant_selection(conn, session_id: str, scope_id: str, principal: str) -> dict | None:
    """Select the effective grant together with the revision that supplied it.

    Only a session of ``principal`` in the scope's tenant has a grant there; any
    other combination, including an unknown session, has none (F-I4-05).
    """
    known = conn.execute(
        "SELECT s.tenant_id FROM canonical.session s JOIN canonical.scope c ON c.scope_id = %s"
        " WHERE s.session_id = %s AND s.principal_id = %s AND s.tenant_id = c.tenant_id"
        "   AND s.ended_by_restore IS NULL",                 # ended by a restore: no grant (§14.6)
        (scope_id, session_id, principal)).fetchone()
    if known is None:
        return None
    revised = conn.execute(
        "SELECT revision_no, grant_rights FROM canonical.session_grant"
        " WHERE tenant_id = %s AND session_id = %s AND scope_id = %s ORDER BY revision_no DESC LIMIT 1",
        (known[0], session_id, scope_id)).fetchone()
    if revised is not None:
        return {"source": "session_grant", "revision_no": revised[0], "grant": revised[1]}
    row = conn.execute("SELECT default_session_grant, revision_no FROM canonical.scope_config WHERE scope_id = %s"
                       " ORDER BY revision_no DESC LIMIT 1", (scope_id,)).fetchone()
    return {"source": "default_session_grant", "revision_no": row[1], "grant": row[0]} if row else None


def _grant_letters(grant: dict) -> set[str]:
    letters = set()                     # only a literal True grants (F-R6A-04)
    if grant.get("read") is True:
        letters.add("r")
    if grant.get("write_own") is True:
        letters.add("w")
    if grant.get("curate") is True:
        letters.add("c")
    return letters


def _record_grant(grant: dict, own: bool) -> set[str]:
    rights = _grant_letters(grant)
    if grant.get("write_own" if own else "write_others") is True:
        rights.add("w")
    else:
        rights.discard("w")
    return rights


def record_rights(permission, owned, session, grant, writer):
    """Apply own-record entitlement and session grant to a known permission revision."""
    if permission is None:
        return set()
    rights = set(permission)
    if owned:
        rights.add("r")
    if session is not None:
        if grant is None:
            return set()
        rights &= _record_grant(grant, writer == session)
    return rights


def _target(conn: psycopg.Connection, revision_id: str):
    return conn.execute(
        "SELECT r.home_scope, r.owner, r.restriction_tags, r.archive_state, coalesce(e.session_id, c.session_id, a.session_id),"
        "       r.tenant_id, r.kind,"
        "       EXISTS (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = r.tenant_id AND t.logical_or_revision_id IN"
        "               (r.revision_id, r.logical_id))"
        " FROM canonical.record r LEFT JOIN canonical.event e ON e.revision_id = r.revision_id"
        " LEFT JOIN canonical.coordination c ON c.revision_id = r.revision_id"
        " LEFT JOIN canonical.coordination_action a ON a.revision_id = r.revision_id"
        " WHERE r.revision_id = %s", (revision_id,)).fetchone()


def rights_on(conn: psycopg.Connection, caller: Caller, revision_id: str,
              *, ancestors: frozenset[str] = frozenset(), remaining: list[int] | None = None) -> set[str]:
    """The caller's effective rights on one record revision (§7.1)."""
    from . import graph

    if remaining is None:
        remaining = [graph.NODES]
    if remaining[0] <= 0 or len(ancestors) > graph.HOPS:
        return set()
    remaining[0] -= 1
    t = _target(conn, revision_id)
    if t is None or revision_id in ancestors:
        return set()
    scope, owner, tags, archive_state, writer_session, tenant, kind, tombstoned = t
    same_tenant = conn.execute("SELECT 1 FROM canonical.principal WHERE principal_id = %s AND tenant_id = %s",
                               (caller.principal, tenant)).fetchone()
    if same_tenant is None:
        return set()                                  # another tenant's principal: no rights (F-I8-02)
    permission = scope_rights(conn, caller.principal, scope)
    grant = session_grant(conn, caller.session_id, scope, caller.principal) if caller.session_id else None
    rights = record_rights(permission, caller.principal == owner, caller.session_id, grant, writer_session)
    if tombstoned:
        from . import lifecycle
        # Redaction history keeps the original revision's metadata. The history
        # route separately withholds its body below.
        if caller.route not in ("history", "inspection") or not lifecycle.redacted(conn, tenant, revision_id):
            return set()
    if not tags_allow(caller, tags):
        return set()
    from . import lifecycle, rendering
    if caller.route == "proactive" and (archive_state != "active" or lifecycle.suppressed(conn, tenant, revision_id)):
        return set()
    if caller.route not in ("history", "inspection") and rendering.inactive(conn, tenant, [revision_id]):
        return set()
    if caller.route == "history" and lifecycle.redacted(conn, tenant, revision_id):
        return set()
    if kind == "rendering" and "r" in rights and _rendering_blocked(conn, caller, tenant, revision_id, ancestors, remaining):
        return set()
    return rights


def tags_allow(caller, tags):
    return all(tag in TAG_SEMANTICS and TAG_SEMANTICS[tag](caller) for tag in tags)


def _rendering_blocked(conn, caller, tenant, revision, ancestors, remaining):
    from .rendering import inactive

    row = conn.execute("SELECT of_revision, edit_link_refs FROM canonical.rendering"
                       " WHERE tenant_id = %s AND revision_id = %s", (tenant, revision)).fetchone()
    if row is None:
        return True
    source, links = row
    parents = ancestors | {revision}
    from . import graph

    if len(parents) > graph.HOPS or len(links) + 1 > remaining[0]:
        return True
    return ((caller.route != "inspection" and bool(inactive(conn, tenant, {revision, source, *links})))
            or not readable(conn, caller, source, ancestors=parents, remaining=remaining)
            or any(not readable(conn, caller, ref, ancestors=parents, remaining=remaining)
                   and (remaining[0] <= 0 or not deleted_link(conn, caller, ref)) for ref in links))


def containment(conn: psycopg.Connection, caller: Caller, scope_id: str) -> str | None:
    """The restore that contains this scope for this caller, if any (§14.6).

    While a scope is contained only the tenant owner's direct entry is served on it. After the
    scope's review, a session opened before that review (its grant issued before it) still is
    not: it keeps getting ``scope_contained`` until a grant issued after the review covers it.
    Applied only after the ordinary visibility check, so a caller that could not read the
    target gets ``not_found_or_unauthorized`` as before (reading I-47)."""
    row = conn.execute("SELECT s.containment, s.owner, s.tenant_id FROM canonical.scope s WHERE s.scope_id = %s",
                       (scope_id,)).fetchone()
    if row is None:
        return None
    contained, owner, tenant = row
    direct_owner = caller.session_id is None and caller.principal == owner and conn.execute(
        "SELECT 1 FROM canonical.principal WHERE principal_id = %s AND tenant_id = %s AND principal_kind = 'human'",
        (caller.principal, tenant)).fetchone() is not None
    if contained is not None:
        return None if direct_owner else contained
    if caller.session_id is None:
        return None
    review = conn.execute("SELECT commit_position, restore_ref FROM canonical.scope_config WHERE scope_id = %s"
                          " AND restore_ref IS NOT NULL ORDER BY revision_no DESC LIMIT 1", (scope_id,)).fetchone()
    if review is None:
        return None
    opened = conn.execute("SELECT commit_position FROM canonical.session WHERE session_id = %s",
                          (caller.session_id,)).fetchone()
    if opened is None or opened[0] >= review[0]:
        return None
    renewed = conn.execute(
        "SELECT 1 FROM canonical.session_grant WHERE tenant_id = %s AND session_id = %s"
        " AND scope_id = %s AND commit_position > %s LIMIT 1",
        (tenant, caller.session_id, scope_id, review[0])).fetchone()
    return None if renewed is not None else review[1]


def require(conn: psycopg.Connection, caller: Caller, revision_id: str, right: str) -> None:
    """Refuse unless the caller holds ``right`` on the target, with §7.2's indistinguishable refusal;
    then containment (§14.6)."""
    rights = rights_on(conn, caller, revision_id)
    if "r" not in rights:
        raise UpmsError("not_found_or_unauthorized")
    scope = _target(conn, revision_id)[0]
    contained = containment(conn, caller, scope)
    if contained is not None:
        raise UpmsError("scope_contained", restore_id=contained)
    if right not in rights:
        raise UpmsError("forbidden")


def readable(conn: psycopg.Connection, caller: Caller, revision_id: str,
             *, ancestors: frozenset[str] = frozenset(), remaining: list[int] | None = None) -> bool:
    """Whether ``require(..., "r")`` would serve the caller: read right, then containment. For a
    filter that must not reveal why an item was withheld (a release's final check, §13.2)."""
    if "r" not in rights_on(conn, caller, revision_id, ancestors=ancestors, remaining=remaining):
        return False
    return containment(conn, caller, _target(conn, revision_id)[0]) is None


def require_scope(conn: psycopg.Connection, caller: Caller, scope_id: str, right: str) -> None:
    """For operations on a scope rather than a record (writing into it, configuring it).

    A caller with no rights at all on the scope, or whose permission state is
    unknown, gets ``not_found_or_unauthorized``; one with some right but not this
    one gets ``forbidden``. ``write`` does not require ``read`` (core §7.3.3).
    """
    rights = scope_rights(conn, caller.principal, scope_id)
    if rights is not None and caller.session_id is not None:
        grant = session_grant(conn, caller.session_id, scope_id, caller.principal)
        rights = rights & _grant_letters(grant) if grant is not None else None
    if not rights:
        raise UpmsError("not_found_or_unauthorized")
    contained = containment(conn, caller, scope_id)
    if contained is not None:
        # Only a caller that could read the scope outside containment learns of it (F-R6A-07).
        if "r" not in rights:
            raise UpmsError("not_found_or_unauthorized")
        raise UpmsError("scope_contained", restore_id=contained)
    if right not in rights:
        raise UpmsError("forbidden")


def require_record_scope(conn, caller: Caller, scope_id: str) -> None:
    """Admit a population read when scope rights or an own-record entitlement allow it."""
    try:
        require_scope(conn, caller, scope_id, "r")
    except UpmsError as error:
        if error.code not in ("forbidden", "not_found_or_unauthorized"):
            raise
        for revision, in conn.execute(
                "SELECT revision_id FROM canonical.record WHERE home_scope = %s AND owner = %s",
                (scope_id, caller.principal)):
            if readable(conn, caller, revision):
                return
        raise


def explain(conn, caller: Caller, home_scope: str, revision: str | None, detail: str) -> tuple[dict, str]:
    """Explain the same effective rights applied by the authorization path."""
    own = None
    if revision is not None:
        require(conn, caller, revision, "r")
        scope, owner, tags, archive, writer, *_ = _target(conn, revision)
        effective = rights_on(conn, caller, revision)
        own = caller.session_id is not None and writer == caller.session_id
    else:
        scope = home_scope
        require_scope(conn, caller, scope, "r")
    base, permission_revision, entries, matching = _scope_evaluation(conn, caller.principal, scope)
    owner_read = revision is not None and caller.principal == owner
    if owner_read:
        base.add("r")
    selected = None
    granted = base
    if caller.session_id is not None:
        selected = grant_selection(conn, caller.session_id, scope, caller.principal)
        grant = selected["grant"]
        granted = _grant_letters(grant) if own is None else _record_grant(grant, own)
    if revision is None:
        effective = base & granted
    result = {"decision": "allowed", "rights": "".join(r for r in RIGHTS if r in effective),
              "reason": selected["source"] if selected else "permission_revision",
              "right_reasons": {r: (selected["source"] if selected and r in base and r not in granted
                                    else "own_record" if r == "r" and owner_read
                                    else "permission_revision") for r in RIGHTS}}
    if selected:
        result["session_grant"] = {"source": selected["source"], "revision_no": selected["revision_no"]}
    if detail == "full":
        result.pop("right_reasons")  # the full entries carry the decision inputs
        result["permission"] = {"revision_no": permission_revision, "owner_read": owner_read,
                                "entries": [{**e, "matched": e.get("who") in matching} for e in entries]}
        result["session_grant"] = selected
        if revision is not None:
            result.update(own_session_record=own, tags_satisfied=tags_allow(caller, tags),
                          archive_state=archive)
    return result, scope



def deleted_link(conn, caller, revision):
    """A readable retained endpoint, usable only for an input-deleted marker."""
    if not isinstance(revision, str):
        return False
    target = _target(conn, revision)
    if target is None or not target[-1]:
        return False
    scope, owner, tags, _, _, tenant, _, _ = target
    if not tags_allow(caller, tags) or containment(conn, caller, scope) is not None:
        return False
    if conn.execute("SELECT 1 FROM canonical.principal WHERE tenant_id = %s AND principal_id = %s",
                    (tenant, caller.principal)).fetchone() is None:
        return False
    base = scope_rights(conn, caller.principal, scope)
    if base is None or ("r" not in base and caller.principal != owner):
        return False
    if caller.session_id is not None:
        grant = session_grant(conn, caller.session_id, scope, caller.principal)
        return grant is not None and grant.get("read") is True
    return True
