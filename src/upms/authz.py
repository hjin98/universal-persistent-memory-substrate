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


def pilot_owner(conn, tenant, caller: Caller) -> bool:
    """The single human of this tenant owns its personal scope and acts directly."""
    if caller.session_id is not None:
        return False
    return conn.execute(
        "SELECT 1 FROM canonical.principal p WHERE p.tenant_id = %s AND p.principal_kind = 'human'"
        " AND p.principal_id = %s AND EXISTS (SELECT 1 FROM canonical.scope s"
        " WHERE s.tenant_id = p.tenant_id AND s.scope_type = 'personal' AND s.owner = p.principal_id)"
        " AND NOT EXISTS (SELECT 1 FROM canonical.principal other WHERE other.tenant_id = p.tenant_id"
        " AND other.principal_kind = 'human' AND other.principal_id <> p.principal_id)",
        (tenant, caller.principal)).fetchone() is not None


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
    rights, matching = _permission_rights(entries, principal == owner)
    return rights, revision, entries, matching


def _permission_rights(entries, is_owner):
    matching = {"other", "owner"} if is_owner else {"other"}
    rights = {right for entry in entries if entry["who"] in matching
              for right in entry["rights"] if right in RIGHTS}
    return rights, matching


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
              *, ancestors: frozenset[str] = frozenset(), remaining: list[int] | None = None,
              own_deletion: bool = False) -> set[str]:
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
    if not (own_deletion and owner == caller.principal) and not tags_allow(caller, tags):
        return set()
    from . import lifecycle, rendering
    if caller.route == "proactive" and (archive_state != "active" or lifecycle.suppressed(conn, tenant, revision_id)):
        return set()
    if caller.route not in ("history", "inspection") and rendering.inactive(conn, tenant, [revision_id]):
        return set()
    if caller.route == "history" and lifecycle.redacted(conn, tenant, revision_id):
        return set()
    if kind == "rendering" and "r" in rights and _rendering_blocked(
            conn, caller, tenant, revision_id, ancestors, remaining, own_deletion=own_deletion):
        return set()
    return rights


def tags_allow(caller, tags):
    return all(tag in TAG_SEMANTICS and TAG_SEMANTICS[tag](caller) for tag in tags)


def _rendering_blocked(conn, caller, tenant, revision, ancestors, remaining, *, own_deletion=False):
    from .rendering import dependencies_allow, inactive

    return not dependencies_allow(
        conn, tenant, revision, ancestors, remaining,
        lambda ref, parents, budget: readable(
            conn, caller, ref, ancestors=parents, remaining=budget, own_deletion=own_deletion),
        current=None if caller.route == "inspection" else lambda refs: not inactive(conn, tenant, refs),
        deleted_link=lambda ref: deleted_link(conn, caller, ref, own_deletion=own_deletion))


# Both authorization paths use the same scope-level decision after loading their
# inputs. The tenant owner is the human owner of the tenant's personal scope.
_CONTAINMENT = """
CASE WHEN c.containment IS NOT NULL THEN
    CASE WHEN %(session)s::text IS NULL AND %(principal)s = (
        SELECT s.owner FROM canonical.scope s JOIN canonical.principal p
          ON p.principal_id = s.owner AND p.tenant_id = s.tenant_id
        WHERE s.tenant_id = c.tenant_id AND s.scope_type = 'personal'
          AND p.principal_kind = 'human' ORDER BY s.scope_id LIMIT 1
    ) THEN NULL ELSE c.containment END
    WHEN sess.commit_position < sr.commit_position AND NOT EXISTS (
        SELECT 1 FROM canonical.session_grant renewal
        WHERE renewal.tenant_id = c.tenant_id AND renewal.session_id = %(session)s
          AND renewal.scope_id = c.scope_id AND renewal.commit_position > sr.commit_position
    ) THEN sr.restore_ref
END
"""

_CONTAINMENT_REVIEW = """
LEFT JOIN LATERAL (
    SELECT commit_position, restore_ref FROM canonical.scope_config
    WHERE scope_id = c.scope_id AND restore_ref IS NOT NULL AND %(session)s::text IS NOT NULL
      AND c.containment IS NULL
    ORDER BY revision_no DESC LIMIT 1
) sr ON true
"""


def containment(conn: psycopg.Connection, caller: Caller, scope_id: str) -> str | None:
    """The restore that contains this scope for this caller, if any (§14.6).

    While a scope is contained only the tenant owner's direct entry is served on it. After the
    scope's review, a session opened before that review (its grant issued before it) still is
    not: it keeps getting ``scope_contained`` until a grant issued after the review covers it.
    Applied only after the ordinary visibility check, so a caller that could not read the
    target gets ``not_found_or_unauthorized`` as before (reading I-47)."""
    row = conn.execute(f"SELECT {_CONTAINMENT} FROM canonical.scope c"
                       " LEFT JOIN canonical.session sess ON sess.session_id = %(session)s"
                       f" {_CONTAINMENT_REVIEW} WHERE c.scope_id = %(scope)s",
                       {"scope": scope_id, "principal": caller.principal, "session": caller.session_id}).fetchone()
    return row[0] if row else None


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
             *, ancestors: frozenset[str] = frozenset(), remaining: list[int] | None = None,
             own_deletion: bool = False) -> bool:
    """Whether ``require(..., "r")`` would serve the caller: read right, then containment. For a
    filter that must not reveal why an item was withheld (a release's final check, §13.2)."""
    if "r" not in rights_on(conn, caller, revision_id, ancestors=ancestors, remaining=remaining,
                            own_deletion=own_deletion):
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



def deleted_link(conn, caller, revision, *, own_deletion=False):
    """A readable retained endpoint, usable only for an input-deleted marker."""
    if not isinstance(revision, str):
        return False
    target = _target(conn, revision)
    if target is None or not target[-1]:
        return False
    scope, owner, tags, _, _, tenant, _, _ = target
    if ((not (own_deletion and owner == caller.principal) and not tags_allow(caller, tags))
            or containment(conn, caller, scope) is not None):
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


# Load the record and scope inputs once per snapshot batch. Rendering dependencies
# share the same cut. The bounded walk below keeps the scalar predicate's order
# and per-root graph budget, including the special treatment of deleted links.
_BATCH_INPUTS = f"""
WITH RECURSIVE refs(ref, depth) AS (
    SELECT unnest(%(refs)s::text[]), 0
    UNION
    SELECT child.ref, refs.depth + 1
    FROM refs JOIN canonical.rendering ren ON ren.revision_id = refs.ref
    CROSS JOIN LATERAL jsonb_array_elements_text(jsonb_build_array(ren.of_revision) || ren.edit_link_refs) child(ref)
    WHERE refs.depth < %(hops)s
), targets AS MATERIALIZED (
    SELECT r.revision_id, r.tenant_id, r.home_scope, r.owner, r.logical_id, r.kind,
           r.archive_state, r.restriction_tags, r.prior_revision
    FROM (SELECT DISTINCT ref FROM refs) wanted
    CROSS JOIN LATERAL (SELECT * FROM canonical.record WHERE revision_id = wanted.ref OFFSET 0) r
), revisions AS MATERIALIZED (
    -- A suppression holds for the item (``lifecycle.suppressed``). Only a revision that replaced another
    -- has earlier ones to ask about, and one that was replaced is inactive.
    SELECT tenant_id, logical_id, revision_id FROM targets WHERE %(proactive)s
    UNION
    SELECT t.tenant_id, t.logical_id, r.revision_id
    FROM targets t CROSS JOIN LATERAL (
        SELECT revision_id FROM canonical.record
        WHERE tenant_id = t.tenant_id AND logical_id = t.logical_id OFFSET 0) r
    WHERE %(proactive)s AND t.prior_revision IS NOT NULL
), suppression AS MATERIALIZED (
    SELECT DISTINCT ON (i.tenant_id, i.logical_id) i.tenant_id, i.logical_id, c.state
    FROM (SELECT tenant_id, x.ref, state, commit_position
          FROM canonical.control CROSS JOIN LATERAL jsonb_array_elements_text(target_refs) x(ref)
          WHERE %(proactive)s AND control_kind = 'suppression'
            AND target_refs ?| (SELECT array_agg(revision_id) FROM revisions)
          OFFSET 0) c        -- before the join, which would else pair every act with every revision of the tenant
    JOIN revisions i ON i.tenant_id = c.tenant_id AND i.revision_id = c.ref
    ORDER BY i.tenant_id, i.logical_id, c.commit_position DESC
), who AS (
    SELECT tenant_id, principal_kind FROM canonical.principal WHERE principal_id = %(principal)s
), sess AS (
    SELECT tenant_id, principal_id, commit_position, ended_by_restore
    FROM canonical.session WHERE session_id = %(session)s
), scope_state AS MATERIALIZED (
    SELECT c.scope_id, p.entries, c.owner, who.principal_kind,
           who.tenant_id = c.tenant_id AS same_scope_tenant,
           CASE WHEN sg.revision_no IS NOT NULL THEN sg.grant_rights ELSE cfg.default_session_grant END AS grant,
           {_CONTAINMENT} AS blocked_restore,
           coalesce(sess.tenant_id = c.tenant_id AND sess.principal_id = %(principal)s
                    AND sess.ended_by_restore IS NULL, false) AS valid_session
    FROM (SELECT DISTINCT home_scope FROM targets) homes
    JOIN canonical.scope c ON c.scope_id = homes.home_scope
    LEFT JOIN who ON true LEFT JOIN sess ON true
    LEFT JOIN LATERAL (
        SELECT entries FROM canonical.permission_revision
        WHERE scope_id = c.scope_id ORDER BY revision_no DESC LIMIT 1
    ) p ON true
    LEFT JOIN LATERAL (
        SELECT default_session_grant FROM canonical.scope_config
        WHERE scope_id = c.scope_id AND %(session)s IS NOT NULL ORDER BY revision_no DESC LIMIT 1
    ) cfg ON true
    LEFT JOIN LATERAL (
        SELECT revision_no, grant_rights FROM canonical.session_grant
        WHERE tenant_id = c.tenant_id AND scope_id = c.scope_id AND session_id = %(session)s
        ORDER BY revision_no DESC LIMIT 1
    ) sg ON true
    {_CONTAINMENT_REVIEW}
)
SELECT t.revision_id, t.kind, t.tenant_id, t.home_scope, t.owner, t.restriction_tags,
       coalesce(who.tenant_id = t.tenant_id, false),
       EXISTS (SELECT 1 FROM canonical.tombstone d WHERE d.tenant_id = t.tenant_id
               AND d.logical_or_revision_id IN (t.revision_id,t.logical_id)),
       (%(inspection)s OR %(historical)s) AND EXISTS (
           SELECT 1 FROM canonical.control c WHERE c.tenant_id = t.tenant_id
             AND c.control_kind = 'redaction' AND c.state = 'applied'
             AND c.target_refs @> jsonb_build_array(t.revision_id)),
       t.archive_state = 'active' AND coalesce(sup.state <> 'active', true),
       ren.of_revision, ren.edit_link_refs,
       sc.entries, sc.owner, sc.principal_kind, sc.same_scope_tenant,
       sc.grant, sc.blocked_restore, sc.valid_session
FROM targets t LEFT JOIN who ON true
JOIN scope_state sc ON sc.scope_id = t.home_scope
LEFT JOIN canonical.rendering ren ON (ren.tenant_id,ren.revision_id) = (t.tenant_id,t.revision_id)
LEFT JOIN suppression sup ON sup.tenant_id = t.tenant_id AND sup.logical_id = t.logical_id
"""

_BATCH_INACTIVE = """
SELECT i.tenant_id, i.revision_id FROM canonical.inactive_revision i
WHERE i.revision_id = ANY(%s)
"""


def readable_revisions(conn, caller, revisions, unknown=None, *, include_deleted=False, own_deletion=False,
                       deleted=None):
    """Return readable revisions for a snapshot population. ``unknown`` receives those,
    or records that they rest on, that the caller has no right to know about, as each is judged.
    Deletion status may also name retained endpoints. Only validated owner deletion metadata
    may ignore tags on the caller's own records and their links. The deleted output set receives
    authorized marker endpoints, separately from readable revisions."""
    from . import graph

    if not revisions:
        return set()
    inspection = caller.route == "inspection"
    historical = caller.route == "history"
    if caller.route not in ("explicit", "proactive", "inspection", "history"):
        if deleted is not None:
            deleted.update(ref for ref in revisions if deleted_link(conn, caller, ref, own_deletion=own_deletion))
        return {ref for ref in revisions if readable(conn, caller, ref)}
    proactive = caller.route == "proactive"
    base, live, renderings, parents, tenants = set(), set(), {}, {}, {}
    scope_permissions = {}
    for row in conn.execute(_BATCH_INPUTS, {
            "refs": list(revisions), "hops": graph.HOPS,
            "principal": caller.principal, "session": caller.session_id, "proactive": proactive,
            "inspection": inspection, "historical": historical}):
        (ref, kind, tenant, scope, owner, tags, same_tenant, tombstoned, redacted, active, source, links,
         entries, scope_owner, principal_kind, same_scope_tenant, grant, blocked_restore, valid_session) = row
        if scope not in scope_permissions:
            known = valid_permission_entries(entries)
            reads_scope = (known and principal_kind == "human" and same_scope_tenant
                           and "r" in _permission_rights(entries, scope_owner == caller.principal)[0])
            scope_permissions[scope] = known, reads_scope
        known, reads_scope = scope_permissions[scope]
        if not (same_tenant and known and blocked_restore is None
                and ((own_deletion and owner == caller.principal) or tags_allow(caller, tags))
                and (owner == caller.principal or reads_scope)
                and (caller.session_id is None or
                     bool(caller.session_id) and valid_session and grant is not None and grant.get("read") is True)):
            if unknown is not None:
                unknown.add(ref)
            continue
        tenants[ref] = tenant
        if tombstoned:
            base.add(ref)  # eligible only as a deleted edit link
        if (not tombstoned or redacted) and not (historical and redacted) and (not proactive or active):
            live.add(ref)
        if source is not None:
            parents[ref] = (source, *links)
        if kind == "rendering":
            renderings[ref] = parents.get(ref)
    inactive = set()
    if live and not inspection:
        inactive = set(conn.execute(_BATCH_INACTIVE, (list(live | {p for links in parents.values() for p in links}),)))

    def enabled(tenant, refs):
        return all((tenant, ref) not in inactive for ref in refs)

    def visit(ref, ancestors, remaining):
        if remaining[0] <= 0 or len(ancestors) > graph.HOPS:
            return False
        remaining[0] -= 1
        if ref in ancestors or ref not in live or (not historical and not enabled(tenants[ref], (ref,))):
            return False
        if ref not in renderings:
            return True
        links = renderings[ref]
        ancestors = ancestors | {ref}
        if (links is None or len(ancestors) > graph.HOPS or len(links) > remaining[0]
                or not enabled(tenants[ref], (ref, *links))):
            return False
        source, *edits = links
        return visit(source, ancestors, remaining) and all(
            visit(edit, ancestors, remaining) or remaining[0] > 0 and edit in base for edit in edits)

    if deleted is not None:
        deleted.update(base.intersection(revisions))
    return {ref for ref in revisions
            if (include_deleted and ref in base) or visit(ref, frozenset(), [graph.NODES])}
