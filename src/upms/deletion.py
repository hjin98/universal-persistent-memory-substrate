"""Preview, log-first deletion, and projection of the deletion lifecycle."""
from __future__ import annotations

import hashlib
import re
from contextlib import closing, contextmanager, suppress
from datetime import datetime, timedelta, timezone
from itertools import chain, islice

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from . import authz, backup_work, canonical, capture, crypto, gateb_entry, graph, keys, reads, reconcile, release, restore_coverage, tokens
from . import secondary_custody
from .committer import request_ref
from .delivery import CLASS_LIMITS, DATA_NOTICE, Content, NothingFits, render
from .errors import UpmsError
from .ids import is_id, new_id
from .index_jobs import withdraw_staged
from .logged import Prepared

# What the list of scheduled deletions shows at most, so that it stays far below one frame (8 MiB): deletions,
# restricted records in all, and restricted records of one deletion.
SCHEDULED_DELETIONS, SCHEDULED_NAMES, NAMES_PER_DELETION = 10_000, 5_000, 32
DELAY = timedelta(hours=1)
LIVE_TARGET = timedelta(hours=24)
NOTICE = "records you cannot see may depend on this"
RESTRICTED = "restricted: text not shown"
SEARCH_WORDS = ("UPMS also stores the words of searches. They may repeat this content, and nothing clears them yet. "
                "Names once proposed for coordination records, and old task names, may stay too. Backups may hold all of these.")
SEARCH_EXCEPTION = "search words, not cleared"
KEY_STAYS = "This key stays unless you delete it too. It may have records that you cannot see."
OUTSIDE = "Backup material outside UPMS's accounting may still contain some or all of the deleted content or its wrapped data key."
OUTSIDE_KIND = "attest_no_outside_copies"
OUTSIDE_CLAIM = (
    "No backup, recovery or upgrade material outside UPMS's accounting for this deletion remains that "
    "could contain any part of the deleted content or its wrapped data key, even a fragment that cannot "
    "unlock the content alone. This includes material moved or copied out of UPMS's custody and leftovers "
    "from backup, restore or upgrade work, even in folders shared with listed copies. It excludes the "
    "recovery key used to open a whole backup."
)
UNKNOWN_WORK = "Other work folders may be unknown. The answer includes outside copies there and in places UPMS cannot reach."
KINDS = ("event", "coordination", "key_registry_entry", "rendering")
AUTHORED = ("event", "coordination", "rendering")
RETAINED = ["tombstone", "opaque ancestry edges", "release and processing records", "receipts"]


def _utc(value):
    return value.astimezone(timezone.utc).isoformat() if value is not None else None


def _digest(data):
    return hashlib.sha256(canonical.dumps(data)).hexdigest()


def _absent():
    return UpmsError("not_found_or_unauthorized")


def _caller(principal, session):
    return authz.Caller(principal, session, "inspection")


def _selection(args, home):
    target = args.get("targets")
    if isinstance(target, list) and target and all(is_id(ref) for ref in target):
        return {"revisions": sorted(set(target))}
    if isinstance(target, dict) and "plan" in target and len(target) == 1:
        target = target["plan"]
    if not isinstance(target, dict) or not target or set(target) - {"scope", "tag", "logical_id"}:
        raise UpmsError("plan_invalid", reason="deletion_targets")
    scope = target.get("scope", home)
    if not is_id(scope) or ("logical_id" in target and not is_id(target["logical_id"])):
        raise _absent()
    if "tag" in target and (not isinstance(target["tag"], str)
                            or re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", target["tag"]) is None):
        raise UpmsError("plan_invalid", reason="deletion_tag")
    return {**target, "scope": scope}


def _delay(bulk):
    """The seconds that a deletion waits after its confirmation."""
    return int(DELAY.total_seconds()) if bulk else 0


def is_bulk(selection, targets, population):
    return (selection.get("reissue_bulk", False) or "revisions" not in selection
            or len(targets) > 100 or targets == population)


_LIVE = (" FROM canonical.record r%s WHERE r.tenant_id = %%s AND r.home_scope = %%s AND r.kind = ANY(%%s)"
         " AND NOT EXISTS (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = r.tenant_id"
         " AND t.logical_or_revision_id IN (r.revision_id, r.logical_id))")


def _selected(conn, tenant, scope, selection):
    """The live records that the selection names, with what the rights check needs. Only a plan
    without a logical identity reads the whole scope."""
    query = ("SELECT r.revision_id, r.kind, r.owner, r.restriction_tags, coalesce(e.session_id, c.session_id)"
             + _LIVE % (" LEFT JOIN canonical.event e USING (tenant_id, revision_id)"
                        " LEFT JOIN canonical.coordination c USING (tenant_id, revision_id)"))
    values = [tenant, scope, list(KINDS)]
    for field, condition in (("revisions", "r.revision_id = ANY(%s)"), ("logical_id", "r.logical_id = %s"),
                             ("tag", "%s = ANY(r.restriction_tags)")):
        if selection.get(field) is not None:
            query += " AND " + condition
            values.append(selection[field])
    return conn.execute(query + " ORDER BY r.revision_id", values).fetchall()


def _population(conn, tenant, scope, leaving, tags, owner, *, tagged_owner=None):
    """The scope's live records of the four kinds, but for those in ``leaving`` and those that a tag outside
    ``tags`` or another owner withholds. They are read only as far as the caller goes on."""
    with conn.cursor(name="deletion_population") as rows:
        rows.itersize = 100
        rows.execute("SELECT r.revision_id" + _LIVE % "" + " AND r.revision_id <> ALL(%s)"
                     " AND (r.restriction_tags <@ %s::text[] OR r.owner = %s)"
                     " AND (%s::text IS NULL OR r.owner = %s)",
                     (tenant, scope, list(AUTHORED), leaving, tags, tagged_owner, owner, owner))
        yield from rows


def _names(column):
    """Whether a list of references holds one of ``refs``. ``?|`` compares every pair; this looks each one up.

    PostgreSQL does so only in a plan made for the values themselves. The committer keeps one connection, where a
    repeated statement gets a plan for any values, so the statements over ``refs`` run with ``prepare=False``."""
    return f"EXISTS (SELECT 1 FROM jsonb_array_elements_text({column}) x(ref) WHERE x.ref = ANY(%(refs)s))"


def _readable(conn, tenant, caller, rows):
    """The rows whose first field names a record that the caller may read, in order.

    ``authz.readable`` decides. A set query first drops the records that a tag, a scope's rights or a tombstone
    withholds, and the renderings of such a source or link, so that hidden records take little time and need no
    limit of their own: a limit reached by them would show that they exist (D1 F-46.2)."""
    scopes = {}

    def withheld(scope, owner, tags):
        if scope not in scopes:
            scopes[scope] = (authz.scope_rights(conn, caller.principal, scope),
                             authz.session_grant(conn, caller.session_id, scope, caller.principal)
                             if caller.session_id else None, authz.containment(conn, caller, scope))
        permission, grant, contained = scopes[scope]
        return (contained is not None or not authz.tags_allow(caller, tags) or "r" not in authz.record_rights(
            permission, owner == caller.principal, caller.session_id, grant, None))

    rows = iter(rows)
    while batch := list(islice(rows, 100)):
        hidden = {ref for ref, scope, owner, tags, deleted in conn.execute(
            """SELECT p.ref, r.home_scope, r.owner, r.restriction_tags, p.ref = p.part
                 AND EXISTS (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = %(tenant)s
                             AND t.logical_or_revision_id IN (r.revision_id, r.logical_id))
                 AND r.revision_id NOT IN (SELECT jsonb_array_elements_text(target_refs) FROM canonical.control
                   WHERE tenant_id = %(tenant)s AND control_kind = 'redaction' AND state = 'applied')
               FROM (SELECT ref, ref AS part FROM unnest(%(refs)s::text[]) ref
                     UNION ALL SELECT ref, part FROM unnest(%(refs)s::text[]) ref
                       CROSS JOIN LATERAL (SELECT of_revision, edit_link_refs FROM canonical.rendering
                         WHERE revision_id = ref AND tenant_id = %(tenant)s OFFSET 0) ren
                       CROSS JOIN LATERAL jsonb_array_elements_text(
                         edit_link_refs || jsonb_build_array(of_revision)) part
                    ) p
               CROSS JOIN LATERAL (SELECT * FROM canonical.record
                 WHERE revision_id = p.part AND tenant_id = %(tenant)s OFFSET 0) r""",
            {"tenant": tenant, "refs": [row[0] for row in batch]}) if deleted or withheld(scope, owner, tags)}
        yield from (row for row in batch if row[0] not in hidden and authz.readable(conn, caller, row[0]))


def _remains(conn, tenant, caller, scope, leaving, *, own_deletion=False):
    """Whether the caller can read an event, checkpoint, rendering or coordination record that stays in ``scope``.

    One is enough, so the search stops there. The database leaves out what a tag or its owner withholds: fetched
    here, such records would take one more statement per hundred, which tells that they exist."""
    grant = authz.session_grant(conn, caller.session_id, scope, caller.principal) if caller.session_id else None
    others = authz.record_rights(authz.scope_rights(conn, caller.principal, scope), False, caller.session_id,
                                 grant, None)
    tags = [tag for tag in authz.TAG_SEMANTICS if authz.tags_allow(caller, [tag])]
    tagged_owner = caller.principal if own_deletion and "w" in others else None
    with closing(_population(conn, tenant, scope, leaving, tags, None if "r" in others else caller.principal,
                             tagged_owner=tagged_owner)) as rows:
        if tagged_owner is not None:
            return any(authz.readable(conn, caller, ref, own_deletion=True) for ref, in rows)
        return next(_readable(conn, tenant, caller, rows), None) is not None


def units(conn, committer, seeds):
    """Exact purge set via the inverse of the event-to-rendering relation.

    A rendering's source must be an original event (rendering.Edit.authorize).
    The purge set therefore needs one set join, including every derivative even
    when the bounded preview cannot visit it.
    """
    tenant = committer.tenant_id
    refs = set(seeds)
    refs.update(row[0] for row in conn.execute(
        "SELECT ren.revision_id FROM canonical.rendering ren WHERE ren.tenant_id = %s"
        " AND (ren.of_revision = ANY(%s)"
        " OR EXISTS (SELECT 1 FROM canonical.ancestry_edge a WHERE a.tenant_id = ren.tenant_id"
        " AND a.child_revision = ren.revision_id AND a.edge_kind = 'renders' AND a.parent_ref = ANY(%s)))",
        (tenant, seeds, seeds), prepare=False))
    out = []
    for ref, kind, scope, pos, ns, message, revision in conn.execute(
            "SELECT r.revision_id, r.kind, r.home_scope, r.commit_position,"
            " e.source_namespace, e.source_message_id, e.source_revision"
            " FROM canonical.record r LEFT JOIN canonical.event e USING (tenant_id, revision_id)"
            " WHERE r.tenant_id = %s AND r.revision_id = ANY(%s) ORDER BY r.revision_id",
            (tenant, sorted(refs))):
        item = {"ref": ref, "kind": kind, "scope": scope, "created": pos}
        if message is not None:
            item["ingestion"] = capture.ingestion_identity(committer, ns, message, revision).hex()
        out.append(item)
    return out


def _descendants(conn, tenant, refs):
    # Each kind of dependence names its children by itself, so no branch tests every record.
    # Exposure is a group and cutoff, not an edge to individual releases. OFFSET 0 keeps the last
    # step a lookup by identity: without statistics the planner reads all records per child.
    return conn.execute(
        f"""WITH affected_release AS MATERIALIZED (
             SELECT g.group_id, min(l.commit_position) AS since FROM canonical.release l
             JOIN LATERAL (SELECT group_id FROM canonical.session_group_history h
               WHERE h.tenant_id = l.tenant_id AND h.session_id = l.session_id
                 AND h.from_position <= l.commit_position
               ORDER BY h.from_position DESC LIMIT 1) g ON true
             WHERE l.tenant_id = %(tenant)s AND {_names("l.released_revisions")}
             GROUP BY g.group_id),
           child AS MATERIALIZED (
             SELECT revision_id FROM canonical.record
               WHERE tenant_id = %(tenant)s AND prior_revision = ANY(%(refs)s)
             UNION SELECT child_revision FROM canonical.ancestry_edge
               WHERE tenant_id = %(tenant)s AND parent_ref = ANY(%(refs)s)
             UNION SELECT a.child_revision FROM canonical.ancestry_edge a
               JOIN affected_release l ON split_part(a.parent_ref, '@', 1) = 'releases:' || l.group_id
               WHERE a.tenant_id = %(tenant)s AND a.edge_kind = 'exposed_to_session_releases'
                 AND l.since <= CASE a.edge_kind WHEN 'exposed_to_session_releases'
                                THEN split_part(a.parent_ref, '@', 2)::bigint END
             UNION SELECT revision_id FROM canonical.declaration
               WHERE tenant_id = %(tenant)s AND referent_ref = ANY(%(refs)s)
             UNION SELECT child_revision FROM canonical.checkpoint_reference
               WHERE tenant_id = %(tenant)s AND parent_ref = ANY(%(refs)s)
             UNION SELECT revision_id FROM canonical.rendering
               WHERE tenant_id = %(tenant)s AND {_names("edit_link_refs")}
             UNION SELECT revision_id FROM canonical.coordination
               WHERE tenant_id = %(tenant)s AND key_ref = ANY(%(refs)s))
           SELECT r.revision_id, r.home_scope, 'authored_descendant'
             FROM child CROSS JOIN LATERAL (SELECT * FROM canonical.record WHERE revision_id = child.revision_id
               OFFSET 0) r
             WHERE r.tenant_id = %(tenant)s AND r.kind = ANY(%(authored)s) AND NOT (r.revision_id = ANY(%(refs)s))
           UNION
           SELECT c.revision_id, c.scope, 'decision_basis'
             FROM canonical.coordination c
             WHERE c.tenant_id = %(tenant)s AND c.basis_records ?| %(refs)s
               AND NOT (c.revision_id = ANY(%(refs)s))
           ORDER BY 1, 3""",
        {"tenant": tenant, "refs": refs, "authored": list(AUTHORED)}, prepare=False)


def _survivors(rows):
    """Combine the two kinds of surviving effects in revision order."""
    by_ref = {}
    for ref, scope, effect in rows:
        by_ref.setdefault(ref, (scope, []))[1].append(effect)
    return [(ref, scope, effects[0] if len(effects) == 1 else effects)
            for ref, (scope, effects) in by_ref.items()]


def _admit(conn, tenant, caller, scope, *, own_deletion=False):
    row = conn.execute("SELECT owner FROM canonical.scope WHERE tenant_id = %s AND scope_id = %s",
                       (tenant, scope)).fetchone()
    if row is None:
        raise _absent()
    try:
        authz.require_scope(conn, caller, scope, "r")
    except UpmsError as error:
        if not own_deletion or error.code not in ("forbidden", "not_found_or_unauthorized"):
            raise
        authz.require_scope(conn, caller, scope, "w")
    contained = authz.containment(conn, caller, scope)
    if contained is not None:
        raise UpmsError("scope_contained", restore_id=contained)


def _restricted_kind(conn, tenant, ref, kind):
    if kind == "event" and conn.execute(
            "SELECT 1 FROM canonical.event WHERE tenant_id = %s AND revision_id = %s AND channel = 'task_checkpoint'",
            (tenant, ref)).fetchone():
        return "checkpoint"
    return kind


def snapshot(conn, committer, caller, home, selection, *, legacy_immediate=False):
    """Capture targets, visible effects, and the caller's rights needed to confirm."""
    tenant = committer.tenant_id
    scope = selection.get("scope", home)
    own_deletion = authz.pilot_owner(conn, tenant, caller)
    choose_restricted = own_deletion and "tag" not in selection and "logical_id" not in selection
    _admit(conn, tenant, caller, scope, own_deletion=choose_restricted)
    metadata = {ref: rest for ref, *rest in _selected(conn, tenant, scope, selection)}
    scope_permission = authz.scope_rights(conn, caller.principal, scope)
    scope_grant = authz.session_grant(conn, caller.session_id, scope, caller.principal) if caller.session_id else None

    def own_rights(owner, tags, writer=None):
        if not authz.tags_allow(caller, tags):
            return set()
        return authz.record_rights(scope_permission, owner == caller.principal,
                                   caller.session_id, scope_grant, writer)

    def rights(ref, kind, owner, tags, writer=None):
        known = own_rights(owner, tags, writer)
        # A rendering's source and links can only take rights away.
        return authz.rights_on(conn, caller, ref) if known and kind == "rendering" else known

    def restricted(ref):
        return (own_deletion and authz._target(conn, ref)[1] == caller.principal
                and not authz.readable(conn, caller, ref)
                and authz.readable(conn, caller, ref, own_deletion=True))

    ordinary_scope = not choose_restricted or "r" in (scope_permission or ())
    if "revisions" in selection:
        selected = selection["revisions"]
        if any(ref not in metadata for ref in selected):
            raise _absent()
    else:
        selected = [ref for ref, rest in metadata.items()
                    if (ordinary_scope and "r" in rights(ref, *rest))
                    or (choose_restricted and restricted(ref))]
    if not selected:
        raise _absent()
    restricted_targets = set()
    for ref in selected:
        effective = rights(ref, *metadata[ref])
        if "r" not in effective:
            if not restricted(ref):
                raise _absent()
            restricted_targets.add(ref)
            effective = authz.rights_on(conn, caller, ref, own_deletion=True)
        elif not ordinary_scope:
            raise UpmsError("forbidden")
        if ("w" if metadata[ref][1] == caller.principal else "c") not in effective:
            raise UpmsError("forbidden")
    affected = units(conn, committer, selected)
    rooms = max(0, graph.NODES - len(selected))
    targets, gone = set(selected), [u["ref"] for u in affected]
    # Only what the caller may read takes a place, and the search starts from every
    # affected record. The omitted frontier never narrows the barrier or sets an absent result.
    derivatives = [(u["ref"], u["scope"], u["kind"]) for u in affected if u["ref"] not in targets]
    removed = _readable(conn, tenant, caller, derivatives)
    derived = list(islice(removed, rooms))
    rooms -= len(derived)
    descendants = _survivors(_descendants(conn, tenant, gone)) if rooms or own_deletion else []
    effects = islice(_readable(conn, tenant, caller, descendants), rooms) if rooms else ()
    visible = [("target", ref, scope, [_restricted_kind(conn, tenant, ref, metadata[ref][0])]
                if ref in restricted_targets else metadata[ref][0]) for ref in selected]
    visible.extend(("derived", *row) for row in derived)
    visible.extend((role, ref, s, "input deleted") for ref, s, role in effects)
    # The flag depends only on what the caller can see: every place is a readable entry.
    truncated = len(visible) >= graph.NODES
    if own_deletion:
        shown = {ref for _, ref, _, _ in visible}
        for role, ref, s, kind in chain(
                (("derived", ref, s, kind) for ref, s, kind in derivatives),
                ((role, ref, s, None) for ref, s, role in descendants)):
            if ref not in shown and restricted(ref):
                kind = kind or authz._target(conn, ref)[6]
                visible.append((role, ref, s, [_restricted_kind(conn, tenant, ref, kind)]))
                shown.add(ref)
    scopes = sorted({scope, *(row[2] for row in visible)})
    bindings = []
    for s in scopes:
        permission = authz.scope_rights(conn, caller.principal, s)
        grant = authz.session_grant(conn, caller.session_id, s, caller.principal) if caller.session_id else None
        bindings.append([s, sorted(permission) if permission is not None else None, grant])
    bulk = is_bulk(selection, targets, None)
    if not bulk:
        # D4 §12.6: it "deletes a whole scope" when, in a scope where it removes a record of the four kinds that the
        # caller can read, no other such record is left. A rendering may stand in another scope than its event.
        touched = {row[1] for row in chain(derived, removed)}
        if any(metadata[ref][0] in AUTHORED for ref in selected):
            touched.add(scope)
        if own_deletion:
            touched.update(s for role, _, s, label in visible if role == "derived" and isinstance(label, list))
        bulk = any(not _remains(conn, tenant, caller, s, gone, own_deletion=own_deletion) for s in sorted(touched))
    # A scheduled deletion keeps its class, so its hour compares the targets, effects and authority alone. ``True``
    # keeps the form of the digests in earlier rows, which held the class: they were all scheduled as bulk.
    effect = _digest([selected, affected, visible, bindings, True])
    return {"scope": scope, "selection": selection, "targets": selected, "units": affected, "bulk": bulk,
            "actor_session": caller.session_id,
            "visible": [list(item) for item in visible], "ancestry_truncated": truncated,
            "effect_digest": effect, "digest": _digest([effect, _delay(bulk)]),
            **({"legacy_digest": _digest([selected, affected, visible, bindings, False])}
               if legacy_immediate and not bulk else {})}


def _restricted_rows(rows):
    return [[ref, scope, label[0]] for _, ref, scope, label in rows if isinstance(label, list)]


def _restricted_item(effect, ref, kind):
    return {"revision_id": ref, "kind": kind, **_effect_fields(effect), "notice": RESTRICTED}


def _restricted_items(rows):
    return [_restricted_item(effect, ref, kind) for effect, ref, _, kind in rows]


def _effect_fields(effect):
    return {"effect": effect[0], "effects": effect} if isinstance(effect, list) else {"effect": effect}


def _restricted_counts(rows):
    gone = sum(row["effect"] in ("target", "derived") for row in rows)
    return {"go": gone, "stay": len(rows) - gone}


def _restricted_count_line(rows):
    if rows:
        counts = _restricted_counts(rows)
        return [f"Restricted records on this page: {counts['go']} go, {counts['stay']} stay."]
    return []


def _preview_item(effect, ref, scope, label, spans):
    if isinstance(label, list):
        return _restricted_item(effect, ref, label[0])
    item = {**_effect_fields(effect), "revision_id": ref, "kind_or_label": label}
    if ref in spans:
        item["spans"] = spans[ref]
    return item


def _spans(conn, tenant, rows):
    refs = [ref for _, ref, _, label in rows if not isinstance(label, list)]
    return dict(conn.execute(
        "SELECT r.revision_id, array_agg(s.span_no ORDER BY s.span_no) FROM canonical.span s"
        " JOIN canonical.record r USING (tenant_id, revision_id)"
        " WHERE r.tenant_id = %s AND r.revision_id = ANY(%s)"
        " AND NOT EXISTS (SELECT 1 FROM canonical.event e WHERE e.tenant_id = r.tenant_id"     # they tell of hidden citations
        " AND e.revision_id = r.revision_id AND e.channel = 'task_checkpoint')"
        " AND NOT EXISTS (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = r.tenant_id"
        " AND t.logical_or_revision_id IN (r.revision_id, r.logical_id)) GROUP BY r.revision_id",
        (tenant, refs))) if refs else {}


def _retained_keys(conn, committer, caller, rows):
    from . import coordination

    leaving = {ref for role, ref, _, _ in rows if role == "target"}
    selected = {ref for role, ref, _, label in rows if role == "target" and label == "coordination"}
    if not selected:
        return {}
    tenant = committer.tenant_id
    notices, checked = {}, set()
    for ref, key_id in conn.execute(
            "SELECT revision_id, key_ref FROM canonical.coordination WHERE tenant_id = %s"
            " AND revision_id = ANY(%s) ORDER BY revision_id", (tenant, sorted(selected))):
        if key_id in checked:
            continue
        checked.add(key_id)
        key = coordination.load_key(conn, committer, caller, key_id)
        if key is None or key.revision in leaving or any(authz.readable(conn, caller, other) for other, in conn.execute(
                "SELECT revision_id FROM canonical.coordination WHERE tenant_id = %s AND key_ref = %s"
                " AND revision_id <> ALL(%s)", (tenant, key_id, sorted(selected)))):
            continue
        notices[ref] = (key.revision, {"key_id": key.key_id, "labels": key.labels, "notice": KEY_STAYS})
    return notices


def _page_counts(body, names):
    return "Entries on this page are named in the data (" + ", ".join(
        f"{name}: {len(body[name])}" for name in names) + ")."


def preview(committer, caller, home, request_id, args, *, reissue_request=None, reissue_bulk=False):
    caller = _caller(caller.principal, caller.session_id)

    def apply(txn):
        selection = _selection(args, home)
        if reissue_request is not None:
            selection.update(scope=home, reissue_request=reissue_request, reissue_bulk=reissue_bulk)
        return {"preview": snapshot(txn.conn, committer, caller, home, selection)}

    return committer.commit(principal=caller.principal, request_id=request_id, operation="delete_preview",
                            logical_args={**args, "session": caller.session_id, **(
                                {"reissue_request": reissue_request, "reissue_bulk": reissue_bulk}
                                if reissue_request is not None else {})},
                            result_scope=home,
                            authorize=lambda txn: _admit(txn.conn, txn.tenant_id, caller, home,
                                own_deletion=authz.pilot_owner(txn.conn, txn.tenant_id, caller)), apply=apply)


def _sent(conn, tenant, release_id):
    return conn.execute("SELECT 1 FROM canonical.release_right WHERE tenant_id = %s AND release_id = %s"
                        " AND state = 'sent'", (tenant, release_id)).fetchone() is not None


def confirmation(conn, server_key, tenant, caller, value, *, request_id=None):
    token = tokens.verify(server_key, value, kind="deletion_confirmation", tenant=tenant,
                          principal=caller.principal, bind=caller.session_id)
    extra = token.extra or {}
    if (extra.get("reissue_request", request_id) != request_id
            or not _sent(conn, tenant, extra.get("release"))):
        raise _absent()
    return {"preview_id": extra["result"], "bulk": extra["bulk"], "scope_id": token.scopes[0]}


def historical_confirmation(conn, ops, caller, request_id):
    """Recover arguments for an already recorded pre-restore request, never for a new deletion.

    The supplied token is still required by the request digest. Its old bytes
    can identify the first request without authenticating a capability under
    the replacement server key.
    """
    tenant = ops.committer.tenant_id
    ref = request_ref(ops.committer.request_key, tenant, caller.principal, request_id)
    row = conn.execute(
        "SELECT i.log_position FROM canonical.idempotency i WHERE i.tenant_id = %s AND i.principal = %s"
        " AND i.request_ref = %s AND i.operation IN ('deletion_barrier', 'deletion_schedule')"
        " AND EXISTS (SELECT 1 FROM canonical.restore_record r WHERE r.tenant_id = i.tenant_id"
        " AND r.log_position_applied >= i.log_position)", (tenant, caller.principal, ref)).fetchone()
    if row is None:
        return None
    entry = next((e.body for e in ops.log.entries() if e.position == row[0]), None)
    if entry is None or entry["kind"] not in ("deletion_barrier", "deletion_schedule"):
        return None
    state = entry["replayable_state"]
    if ("preview_id" not in state or state.get("actor_session") != caller.session_id
            or entry["request_binding"]["request_ref"] != ref.hex()):
        return None
    restricted = state.get("selection", {}).get("shown_restricted", ())
    if restricted:
        _require_restricted_owner(conn, tenant, caller, state["scope_id"], restricted)
    _admit(conn, tenant, _caller(caller.principal, caller.session_id), state["scope_id"],
           own_deletion=bool(restricted))
    return {"preview_id": state["preview_id"], "bulk": entry["kind"] == "deletion_schedule",
            "scope_id": state["scope_id"]}


def _released_preview(conn, tenant, caller, identity):
    return conn.execute(
        "SELECT 1 FROM canonical.release WHERE tenant_id = %s AND deletion_preview_ref = %s"
        " AND principal = %s AND session_id IS NOT DISTINCT FROM %s LIMIT 1",
        (tenant, identity, caller.principal, caller.session_id)).fetchone() is not None


def referenced_preview(delivery, server_key, caller, home, connection_id, process_id, args):
    identity = args["preview_ref"]
    if not is_id(identity):
        raise _absent()
    committer = delivery.committer
    with reads.read_snapshot(committer.conninfo) as conn:
        row = conn.execute(
            "SELECT r.deletion_binding, r.operation, d.principal, d.actor_session, r.missing_since_restore"
            " FROM canonical.result_record r LEFT JOIN canonical.deletion d"
            " ON d.tenant_id = r.tenant_id AND d.fresh_result_ref = r.result_id"
            " WHERE r.tenant_id = %s AND r.result_id = %s"
            " AND r.operation IN ('delete_preview', 'deletion_barrier', 'deletion_schedule', 'deletion_cancel')",
            (committer.tenant_id, identity)).fetchone()
        if row is None or row[4] is not None:
            raise _absent()
        binding, operation, principal, session, _ = row
        if operation != "deletion_cancel" and binding is not None:
            principal, session = binding["principal"], binding["actor_session"]
        if (operation == "deletion_cancel" or binding is not None) and (
                principal != caller.principal or session != caller.session_id):
            raise _absent()
        if (binding is None or binding.get("requires_release")) and not _released_preview(
                conn, committer.tenant_id, caller, identity):
            raise _absent()
    out = preview_page(delivery, server_key, caller, home, connection_id, process_id, args, "delete_preview", identity)
    if out is None:
        raise _absent()
    return out


def preview_page(delivery, server_key, caller, home, connection_id, process_id, args, operation, result_id, **options):
    """Open a stored preview and deliver it as one registered reader; ``None`` if its result holds none."""
    committer = delivery.committer
    with committer.reading():
        with reads.read_snapshot(committer.conninfo) as conn:
            stored = committer.open_result(conn, result_id)
        document = stored.get("preview") or stored.get("fresh_preview")
        if document is not None:
            return _opened_page(delivery, server_key, caller, home, connection_id, process_id, args, operation,
                                result_id, document, changed="fresh_preview" in stored,
                                confirm_refusal=stored.get("error") == "preview_changed", **options)


def _opened_page(delivery, server_key, caller, home, connection_id, process_id, args, operation,
                 result_id, document, *, changed, confirm_refusal, historical=False, prior_token=None):
    committer = delivery.committer
    tenant = committer.tenant_id
    caller = _caller(caller.principal, caller.session_id)
    selection = [operation, result_id, args.get("task_ref")]
    start = 0
    if args.get("continuation_token") is not None:
        extra = tokens.verify(server_key, args["continuation_token"], kind="continuation",
                              tenant=tenant, principal=caller.principal, bind=caller.session_id).extra or {}
        from . import escalation

        previous = extra.get("selection")
        transferred = (operation == "delete_preview" and "preview_ref" in args and escalation.grant.get() is not None
                       and isinstance(previous, list) and previous[1:] == selection[1:]
                       and previous[0] in ("delete_confirm", "cancel_deletion", "deletion_status"))
        with reads.read_snapshot(committer.conninfo) as conn:
            if (previous != selection and not transferred) or not _sent(conn, tenant, extra.get("release")):
                raise _absent()
        start = extra["offset"]
    scope = document["scope"]
    rows = document["visible"]
    scopes = sorted({scope, *(row[2] for row in rows)})
    delivery_args = {k: v for k, v in args.items() if k not in ("max_content", "continuation_token")}
    if "preview_ref" in args and args.get("max_content") is not None:
        delivery_args["max_content"] = args["max_content"]
    task_args = {"task_ref": args["task_ref"]} if args.get("task_ref") is not None else {}
    if prior_token is not None:                     # it confirms only if the reply that brought it went out
        with reads.read_snapshot(committer.conninfo) as conn, suppress(UpmsError):         # one out of date stays
            brought = tokens.verify(server_key, prior_token, kind="deletion_confirmation", tenant=tenant,
                                    principal=caller.principal, bind=caller.session_id).extra
            if not _sent(conn, tenant, brought.get("release")):
                prior_token = None
    class_limit = CLASS_LIMITS["recall"] if caller.session_id else 1 << 30
    recovery = [{"tool": "upms_delete_preview",
                 "args": {"preview_ref": result_id, "max_content": CLASS_LIMITS["recall"], **task_args}}]

    def require_current(conn):
        try:
            current = snapshot(conn, committer, caller, home, document["selection"])
        except UpmsError as e:
            if e.code not in ("not_found_or_unauthorized", "forbidden"):
                raise
            raise UpmsError("preview_changed") from None
        if current["digest"] != document["digest"]:
            raise UpmsError("preview_changed")

    def check(conn):
        if historical:
            restricted = _restricted_rows(rows)
            if restricted:
                require_current(conn)
            _admit(conn, tenant, caller, scope, own_deletion=bool(restricted))
            if any(not authz.readable(conn, caller, ref) for _, ref, _, label in rows if not isinstance(label, list)):
                raise UpmsError("preview_changed")
        else:
            require_current(conn)

    def build(bound, release_id):
        issue = not historical and prior_token is None
        with reads.read_snapshot(committer.conninfo) as conn:
            check(conn)
            spans = _spans(conn, tenant, rows)
            warnings = (restore_coverage.required(restore_coverage.gap_lines, conn, tenant)
                        if operation == "deletion_status" else [])
            keys_left = {} if historical else _retained_keys(conn, committer, caller, rows)
            if historical and prior_token is None:
                try:
                    require_current(conn)
                    issue = True  # the first delivery of the recorded preview, after a lost reply
                except UpmsError as error:
                    if error.code != "preview_changed":
                        raise

        skipped = "derived records past the limit" if document.get("ancestry_truncated") else None

        def page(end, first=start):
            final = end == len(rows)
            body = {"status": "preview_changed" if changed else "preview", "bulk": document["bulk"],
                    "delay_seconds": _delay(document["bulk"]), "result_id": result_id,
                    "items": [_preview_item(*row, spans) for row in rows[first:end]],
                    "notice": NOTICE, "search_words_notice": SEARCH_WORDS, "total": len(rows),
                    "ancestry_coverage": "bounded. Unreached derivatives are treated as affected."}
            if warnings:
                body["restore_coverage"] = warnings
            if keys_left:
                body["retained_keys"] = [keys_left[row[1]][1] for row in rows[first:end] if row[1] in keys_left]
            if document.get("ancestry_truncated"):
                body["ancestry_coverage"] = "truncated. Unreached derivatives are treated as affected."
            if final and prior_token is not None:
                body["confirmation_token"] = prior_token
            elif final and issue:
                extra = {"result": result_id, "release": release_id, "bulk": document["bulk"],
                         "delay_seconds": _delay(document["bulk"])}
                if "reissue_request" in document["selection"]:
                    extra["reissue_request"] = document["selection"]["reissue_request"]
                body["confirmation_token"] = tokens.issue(
                    server_key, kind="deletion_confirmation", tenant=tenant, principal=caller.principal,
                    scopes=[scope], position=0, bind=caller.session_id,
                    extra=extra)
            elif not final:
                body["continuation_token"] = tokens.issue(
                    server_key, kind="continuation", tenant=tenant, principal=caller.principal,
                    scopes=[scope], position=0, bind=caller.session_id,
                    extra={"selection": selection, "offset": end, "release": release_id})
            lines = [DATA_NOTICE, NOTICE, f"Bulk deletion {'yes' if body['bulk'] else 'no'}",
                     f"Delay {body['delay_seconds']} seconds", SEARCH_WORDS,
                     _page_counts(body, [name for name in ("items", "retained_keys") if name in body]),
                     *_restricted_count_line([item for item in body["items"] if item.get("notice") == RESTRICTED]),
                     *warnings, reads.limitations(not final, skipped)]
            return render(body), "\n".join(lines), body

        fitted = reads.fit_page(delivery.sizer, bound, start, len(rows), page)
        if fitted is None:
            need = reads.first_page_size(delivery.sizer, len(rows), lambda end: page(end, 0))
            row_size = reads.later_page_size(delivery.sizer, start, len(rows), page)
            raise NothingFits(recovery, {"total": len(rows)}, minimum=need, later_minimum=row_size)
        end, (result, text, body) = fitted
        next_calls = []
        if end != len(rows):
            next_calls.append({"tool": "upms_" + operation,
                               "args": {**delivery_args, "continuation_token": body["continuation_token"]}})

        def validate(txn):
            check(txn.conn)
            if (operation == "deletion_status"
                    and restore_coverage.required(restore_coverage.gap_lines, txn.conn, tenant) != warnings):
                raise release.Reassemble()
            for _, ref, _, _ in rows[start:end]:
                if ref in keys_left and not authz.readable(txn.conn, caller, keys_left[ref][0]):
                    raise release.Reassemble()
            if end == len(rows) and issue:
                if historical:
                    require_current(txn.conn)
                if operation == "delete_confirm" and confirm_refusal:
                    saved = committer.open_result(txn.conn, result_id)
                    if saved.get("fresh_preview") is not None:
                        saved["confirmation_token"] = body["confirmation_token"]
                        sealed = txn.seal(result_id, scope, "result", saved)
                        txn.conn.execute("UPDATE canonical.result_record SET sealed = %s"
                                         " WHERE tenant_id = %s AND result_id = %s AND sealed IS NOT NULL",
                                         (sealed, tenant, result_id))

        return Content(text, sorted({row[1] for row in rows[start:end]}
                                    | {keys_left[row[1]][0] for row in rows[start:end] if row[1] in keys_left}),
                       "complete" if end == len(rows) else "cut", None,
                       {"total": len(rows), "returned": end - start}, next_calls, result=result, validate=validate,
                       deletion_metadata=frozenset(ref for ref, _, _ in _restricted_rows(rows[start:end])),
                       error={"error": "preview_changed"} if confirm_refusal else None)

    return delivery.read(caller=caller, connection_id=connection_id, process_id=process_id,
                         operation=operation, class_limit=class_limit,
                         max_content=args.get("max_content"), task_ref=args.get("task_ref"),
                         scopes=scopes, home_scope=home, build=build,
                         budget_validate=lambda txn: check(txn.conn), deletion_preview_ref=result_id)


def _row(conn, tenant, deletion_id, missing=_absent):
    with conn.cursor(row_factory=dict_row) as cur:
        row = cur.execute("SELECT * FROM canonical.deletion WHERE tenant_id = %s AND deletion_id = %s",
                          (tenant, deletion_id)).fetchone()
    if row is None or row["scope_id"] is None:
        if missing is not None:
            raise missing()
        return None
    return row


def work_row(conn, tenant, deletion_id):
    """The purge controller needs custody and progress, independent of target count."""
    with conn.cursor(row_factory=dict_row) as cur:
        return cur.execute(
            "SELECT deletion_id, state, commit_position, purged_position, custody_summary, surfaces,"
            " barrier_cutoff, attestations, rewrite_segments, reason_class FROM canonical.deletion"
            " WHERE tenant_id = %s AND deletion_id = %s", (tenant, deletion_id)).fetchone()


def _restricted_now(conn, tenant, caller, row, descendants=None, *, include_late=True):
    """The named rows and their effects, including own records tagged after confirmation in status."""
    selection = row["selection"]
    rows = list(selection.get("shown_restricted", ()))
    confirmed = selection.get("restricted_effects", {})
    # A row that a later tag withholds needs the rights that ``_require_restricted_owner`` asks of the shown ones.
    late_tags = (include_late and authz.pilot_owner(conn, tenant, caller)
                 and "w" in (authz.scope_rights(conn, caller.principal, row["scope_id"]) or ()) and conn.execute(
        "SELECT 1 FROM canonical.record WHERE tenant_id = %s AND restriction_tags <> '{}' LIMIT 1", (tenant,)
    ).fetchone() is not None)
    if not rows and not late_tags:
        return []
    units = {u["ref"]: u["scope"] for u in row["units"]}
    targets = set(row["target_revisions"])
    if descendants is None and (late_tags or any(ref not in units and ref not in confirmed for ref, _, _ in rows)):
        descendants = _survivors(_descendants(conn, tenant, list(units)))
    surviving = {ref: (home, role) for ref, home, role in descendants or ()}
    if late_tags:
        known = {ref for ref, _, _ in rows}
        late = {}
        for homes, gone in ((units, True), ({ref: home for ref, (home, _) in surviving.items()}, False)):
            refs = homes.keys() - known
            named = (authz.readable_revisions(conn, caller, refs, include_deleted=gone, own_deletion=True)
                     - authz.readable_revisions(conn, caller, refs, include_deleted=gone))
            late.update((ref, homes[ref]) for ref in named if ref not in late)
        for ref, kind in conn.execute(
                "SELECT r.revision_id, CASE WHEN e.channel = 'task_checkpoint' THEN 'checkpoint' ELSE r.kind END"
                " FROM canonical.record r LEFT JOIN canonical.event e USING (tenant_id, revision_id)"
                " WHERE r.tenant_id = %s AND r.revision_id = ANY(%s) ORDER BY 1", (tenant, list(late)), prepare=False):
            rows.append([ref, late[ref], kind])
    effects = {ref: role for ref, (_, role) in surviving.items()}
    # A separate deletion can purge the link. The confirmed role concerns this deletion.
    effects.update(confirmed)
    effects.update(dict.fromkeys(units, "derived"))
    effects.update(dict.fromkeys(targets, "target"))
    return [(effects[ref], ref, home, kind) for ref, home, kind in rows if ref in effects]


def _status_access(conn, tenant, caller, row, *, cancel=False):
    if caller.session_id is not None and caller.session_id != row["actor_session"]:
        raise _absent()
    if caller.principal != row["principal"]:
        raise _absent()
    restricted = row["selection"].get("shown_restricted", ())
    if restricted:
        _require_restricted_owner(conn, tenant, caller, row["scope_id"], restricted)
    _admit(conn, tenant, caller, row["scope_id"], own_deletion=bool(restricted))
    if cancel and caller.session_id is not None:
        grant = authz.session_grant(conn, caller.session_id, row["scope_id"], caller.principal)
        if not grant or not (grant.get("write_own") or grant.get("write_others") or grant.get("curate")):
            raise UpmsError("forbidden")


def _require_restricted_owner(conn, tenant, caller, scope, restricted):
    if not authz.pilot_owner(conn, tenant, caller):
        raise _absent()
    authz.require_scope(conn, caller, scope, "w")
    refs = [ref for ref, _, _ in restricted]
    targets = {ref: (home, removed) for ref, home, removed in conn.execute(
        "SELECT r.revision_id, r.home_scope, EXISTS (SELECT 1 FROM canonical.tombstone t"
        " WHERE t.tenant_id = r.tenant_id AND t.logical_or_revision_id IN (r.revision_id, r.logical_id))"
        " FROM canonical.record r WHERE r.tenant_id = %s AND r.owner = %s AND r.revision_id = ANY(%s)",
        (tenant, caller.principal, refs), prepare=False)}
    if any(ref not in targets or targets[ref][0] != home for ref, home, _ in restricted):
        raise _absent()
    for home in {home for _, home, _ in restricted}:
        if (authz.scope_rights(conn, caller.principal, home) is None
                or authz.containment(conn, caller, home) is not None):
            raise _absent()
    live = {ref for ref, (_, removed) in targets.items() if not removed}
    if authz.readable_revisions(conn, caller, live, own_deletion=True) != live:
        raise _absent()


def restricted_receipt(conn, tenant, caller, identity):
    row = _row(conn, tenant, identity)
    restricted = row["selection"].get("shown_restricted", ())
    if not restricted:
        return {}
    _status_access(conn, tenant, caller, row)
    return _restricted_now(conn, tenant, caller, row, include_late=False)


def receipt_page(delivery, server_key, caller, home, connection_id, process_id, operation,
                 args, receipt, restricted, check_receipt):
    tenant = delivery.committer.tenant_id
    identity = receipt["deletion_id"]
    with reads.read_snapshot(delivery.committer.conninfo) as conn:
        scope = _row(conn, tenant, identity)["scope_id"]
    scope_ids = sorted({scope, *(scope for _, _, scope, _ in restricted)})
    offset = 0
    binding = [operation, identity, args["request_id"]]
    if args.get("continuation_token") is not None:
        extra = tokens.verify(server_key, args["continuation_token"], kind="continuation", tenant=tenant,
                              principal=caller.principal).extra
        if not extra or extra.get("receipt") != binding:
            raise _absent()
        offset = extra["offset"]

    def build(bound, release_id):
        def page(end):
            data = {**receipt, "restricted_records": _restricted_items(restricted[offset:end])}
            if end < len(restricted):
                data["continuation_token"] = tokens.issue(
                    server_key, kind="continuation", tenant=tenant, principal=caller.principal,
                    scopes=scope_ids, position=0, extra={"receipt": binding, "offset": end})
            text = "\n".join([DATA_NOTICE, _page_counts(data, ["restricted_records"]),
                              *_restricted_count_line(data["restricted_records"])])
            return render(data), text, data

        fitted = reads.fit_page(delivery.sizer, bound, offset, len(restricted), page)
        if fitted is None:
            raise NothingFits([])
        end, (result, text, data) = fitted
        refs = [ref for _, ref, _, _ in restricted[offset:end]]

        def validate(txn):
            check_receipt(txn)
            if restricted_receipt(txn.conn, tenant, caller, identity) != restricted:
                raise release.Reassemble()

        return Content(text, refs, "cut" if "continuation_token" in data else "complete", None,
                       {"total": len(restricted), "returned": len(refs)}, result=result, validate=validate,
                       deletion_metadata=frozenset(refs))

    return delivery.read(caller=caller, connection_id=connection_id, process_id=process_id,
                         operation=operation, class_limit=1 << 30, max_content=args.get("max_content"),
                         task_ref=args.get("task_ref"), scopes=scope_ids, home_scope=home, build=build)


def _new_request(txn, state, deletion_id, principal, position, scheduled, execute_at=None):
    scope = state["scope_id"]
    txn.insert("record", {"revision_id": deletion_id, "logical_id": deletion_id, "kind": "control",
                          "home_scope": scope, "owner": principal, "schema_version": 1,
                          "source_classes": ["M"] if state["actor_session"] else ["A"]})
    txn.insert("control", {"revision_id": deletion_id, "control_kind": "deletion_request",
                           "target_refs": state["targets"], "state": "scheduled" if scheduled else "requested",
                           "actor_session": state["actor_session"]})
    txn.insert("deletion", {"deletion_id": deletion_id, "request_ref": deletion_id, "principal": principal,
                            "scope_id": scope, "actor_session": state["actor_session"],
                            "bulk": scheduled, "execute_at": execute_at, "selection": state["selection"],
                            "state": "scheduled" if scheduled else "requested", "units": state["units"],
                            "target_revisions": state["targets"], "target_set_digest": bytes.fromhex(_digest(state["targets"])),
                            "effect_digest": state.get("effect_digest", state["digest"]),
                            "retained_exceptions": RETAINED, "log_position": position, "preview_ref": state.get("preview_id")})


def _affected(conn, tenant, refs, *, tier=None):
    """``(scope, tier, part, staged, listed)`` for each record that holds or names one of ``refs``, with each part it
    stands in, or none. A purge rewrites the ``listed`` ones. A staged part goes as a whole, so for it a rendering that
    names one of ``refs`` counts in every tier."""
    from .index import SEGMENT_REVISION_JOIN

    # Each hit names the tier it stands in, none for every tier. Keep the lookup
    # by identity even on a fresh store without planner statistics.
    # A declaration's hit stands in E2 only, and no index leads to it: a look at the vectors does without.
    declared = "" if tier not in (None, "E2") else """
              UNION SELECT revision_id, 'E2' FROM canonical.declaration
                WHERE tenant_id = %(tenant)s AND referent_ref = ANY(%(refs)s)"""
    # That look names one record, and an index leads to the renderings that link to it. A bulk deletion's many
    # references are looked up in each list instead (``_names``).
    links = "edit_link_refs ?| %(refs)s" if tier == "A" else _names("edit_link_refs")
    return conn.execute(
        f"""WITH hits AS MATERIALIZED (
              SELECT unnest(%(refs)s::text[]) AS revision_id, NULL::text AS tier
              UNION SELECT revision_id, 'A' FROM canonical.rendering
                WHERE tenant_id = %(tenant)s AND (of_revision = ANY(%(refs)s) OR {links}){declared}),
            positions AS MATERIALIZED (
              SELECT h.tier AS hit_tier, r.* FROM hits h
              CROSS JOIN LATERAL (SELECT revision_id, tenant_id, home_scope, commit_position FROM canonical.record
                WHERE revision_id = h.revision_id AND tenant_id = %(tenant)s OFFSET 0) r)
            SELECT DISTINCT r.home_scope, s.tier, s.segment_id, s.state = 'building',
                   coalesce(r.hit_tier, s.tier) = s.tier
            FROM positions r LEFT JOIN canonical.segment s
              ON {SEGMENT_REVISION_JOIN}
              AND s.tenant_id = %(tenant)s AND s.state IN ('published','building')
              AND (r.hit_tier IS NULL OR r.hit_tier = s.tier OR r.hit_tier = 'A' AND s.state = 'building')
              AND s.tier = coalesce(%(tier)s::text, s.tier)
            ORDER BY s.segment_id""", {"tenant": tenant, "refs": refs, "tier": tier}, prepare=False).fetchall()


def fence_removal(txn, scopes, actor, refs, *, analysis=False):
    """Fence the removal's units and the scopes of all that holds or names them, indexed or not: a batch of the index
    can be at work on it there. A removal also withdraws the staged parts of the index; ``analysis``: only the
    entries of an older language tag go, and no vector depends on one (§12.3)."""
    affected = _affected(txn.conn, txn.tenant_id, refs)
    scopes.update(scope for scope, *_ in affected)
    segments = [part for _, tier, part, _, listed in affected if listed and not (analysis and tier == "A")]
    if not analysis:
        withdraw_staged(txn, {(scope, tier, part) for scope, tier, part, staged, _ in affected if staged})
    for ref in refs:
        txn._committer.key_cache.drop_subject(ref)
    cutoff = release.fence(txn, sorted(scopes), actor, segments=set(segments), hub_revisions=refs,
                           removal=not analysis, analysis=analysis).cutoff
    return cutoff, segments


def _block(txn, deletion_id, actor, targets, position, *, scope, at=None):
    scopes = {scope, *(item["scope"] for item in targets)}
    txn.conn.execute(
        "INSERT INTO canonical.tombstone (tenant_id, logical_or_revision_id, unit_kind, deleted_at,"
        " request_id, commit_position, committed_at, ingestion_identity)"
        " SELECT %s, ref, kind, %s, %s, %s, %s, decode(ingestion, 'hex')"
        " FROM jsonb_to_recordset(%s) AS unit(ref text, kind text, ingestion text) ON CONFLICT DO NOTHING",
        (txn.tenant_id, at or txn.committed_at, deletion_id, txn.position, txn.committed_at, Jsonb(targets)))
    # The serving catalogue and release eligibility see the same transaction.
    # Projection bodies are built from current canonical rows at read time.
    refs = [u["ref"] for u in targets]
    cutoff, segments = fence_removal(txn, scopes, actor, refs)
    for s in scopes:
        txn.advance_epoch(s)
    txn.outbox("deletion_barrier", [deletion_id, *refs])
    surfaces = [{"surface": name, "state": "pending"} for name in
                ("payload", "staging", "canonical_fields", "result_records", "E1", "E2", "A", "caches", "hubs", "keys")]
    txn.conn.execute(
        "UPDATE canonical.deletion SET state = 'requested', units = %s, barrier_position = %s,"
        " barrier_at = %s, barrier_cutoff = %s, log_position = %s, surfaces = %s, rewrite_segments = %s,"
        " reason_class = NULL"
        " WHERE deletion_id = %s",
        (Jsonb(targets), txn.position, at or txn.committed_at, Jsonb(cutoff), position, Jsonb(surfaces),
         Jsonb(segments), deletion_id))
    txn.conn.execute("SELECT upms_meta.index_deletion_units(%s, %s)", (txn.tenant_id, deletion_id))


def redaction_barrier(txn, entry, targets):
    """The original and derived forms enter deletion in the redaction commit."""
    state = entry["replayable_state"]
    principal = entry["request_binding"]["principal"]
    deletion_id = entry["allocated_ids"][0]
    if txn.conn.execute("SELECT 1 FROM canonical.deletion WHERE deletion_id = %s", (deletion_id,)).fetchone():
        return deletion_id
    scope = state["scope_id"]
    fields = {"scope_id": scope, "actor_session": state.get("actor_session"), "targets": [state["target"]],
              "selection": {"revisions": [state["target"]]}, "digest": _digest(targets), "units": targets}
    txn.insert("deletion", {"deletion_id": deletion_id, "request_ref": deletion_id, "principal": principal,
                            "scope_id": scope, "actor_session": fields["actor_session"], "bulk": False,
                            "selection": fields["selection"], "state": "requested", "units": targets,
                            "target_revisions": fields["targets"],
                            "target_set_digest": bytes.fromhex(_digest(fields["targets"])),
                            "effect_digest": fields["digest"], "retained_exceptions": RETAINED})
    _block(txn, deletion_id, principal, targets, entry["position"], scope=scope)
    return deletion_id


def _fresh(conn, committer, caller, row, **options):
    try:
        return snapshot(conn, committer, caller, row["scope_id"], row["selection"], **options)
    except UpmsError as error:
        if error.code not in ("not_found_or_unauthorized", "forbidden", "scope_contained"):
            raise
        return None


def withdrawals_can_change_confirmation(conn, committer, entries, barrier):
    """Prove independence even if every pending tag takes effect together."""
    tenant = committer.tenant_id
    selection = barrier.get("selection")
    if selection is None:
        return True
    caller = _caller(barrier["principal"], barrier["actor_session"])
    hidden, retracted, scopes = set(), set(), set()
    for entry in entries:
        state = entry["replayable_state"]
        if entry["kind"] == "correction":
            retracted.add(state["target"])
        elif selection.get("tag") == state["tag"]:
            return True
        elif not authz.tags_allow(caller, [state["tag"]]):
            hidden.add(state["target"])
            scopes.add(state["scope_id"])
    targets = hidden | retracted
    if not targets:
        return False
    fresh = _fresh(conn, committer, caller, barrier)
    if fresh is None:
        return True
    affected = {unit["ref"] for unit in fresh["units"]}
    if targets & (affected | {ref for _, ref, _, _ in fresh["visible"]}):
        return True
    # Readability may flow through a rendering's source or edit links. Without
    # a proof for those links, even a record outside the visible list can matter.
    if conn.execute("SELECT 1 FROM canonical.rendering WHERE tenant_id = %s"
                    " AND (of_revision = ANY(%s) OR edit_link_refs ?| %s) LIMIT 1",
                    (tenant, sorted(targets), sorted(targets))).fetchone():
        return True
    # Retraction leaves the revision readable to deletion's inspection route.
    return not fresh["bulk"] and any(
        not _remains(conn, tenant, caller, scope, sorted(affected | hidden))
        for scope in sorted(scopes & {unit["scope"] for unit in fresh["units"]}))


def _confirmed(conn, tenant, preview_id):
    return conn.execute(
        "SELECT deletion_id, principal, actor_session, scope_id, bulk, state, execute_at"
        " FROM canonical.deletion WHERE tenant_id = %s AND preview_ref = %s",
        (tenant, preview_id)).fetchone()


def _confirmation_receipt(row):
    deletion_id, _, _, _, bulk, state, execute_at = row
    # An immediate confirmation goes through the existing fence and receipt
    # completion path, even when its first acknowledgement was interrupted.
    receipt = {"deletion_id": deletion_id, "status": state if bulk else "requested"}
    if bulk:
        receipt["execute_at"] = _utc(execute_at)
    return receipt


class Operation:
    """Replay uses opaque target identities from the operation, never a rerun of its selector."""

    def __init__(self, kind, committer):
        self.kind = kind
        self.committer = committer

    def validate(self, args):
        return args

    def authorize(self, conn, principal, state):
        caller = _caller(principal, state.get("actor_session"))
        if self.kind == "deletion_cancel" and state.get("reason_class") != "preview_changed":
            row = _row(conn, self.committer.tenant_id, state["deletion_id"])
            _status_access(conn, self.committer.tenant_id, caller, row, cancel=True)

    def authorize_reply(self, conn, principal, state):
        self.authorize(conn, principal, state)
        if self.kind in ("deletion_barrier", "deletion_schedule"):
            tenant, scope = self.committer.tenant_id, state["scope_id"]
            caller = _caller(principal, state["actor_session"])
            restricted = state.get("selection", {}).get("shown_restricted", ())
            if restricted:
                _require_restricted_owner(conn, tenant, caller, scope, restricted)
            _admit(conn, tenant, caller, scope, own_deletion=bool(restricted))
            _confirmation_rights(conn, tenant, caller, scope, state.get("targets", ()), restricted=restricted)

    def prepare(self, conn, principal, state):
        tenant = self.committer.tenant_id
        caller = _caller(principal, state.get("actor_session"))
        if "preview_id" in state:
            existing = _confirmed(conn, tenant, state["preview_id"])
            if existing is not None:
                if existing[1:5] != (principal, caller.session_id, state["scope_id"],
                                     self.kind == "deletion_schedule"):
                    raise _absent()
                replay = {"preview_id": state["preview_id"], "deletion_id": existing[0],
                          "principal": principal, "actor_session": caller.session_id, "scope_id": existing[3]}
                return Prepared(replay, [], [], {}, existing[3])
            record = conn.execute("SELECT deletion_binding FROM canonical.result_record"
                                  " WHERE tenant_id = %s AND result_id = %s",
                                  (tenant, state["preview_id"])).fetchone()
            bound = record[0] if record else None
            if bound is not None and (bound["principal"] != principal or bound["actor_session"] != caller.session_id):
                raise _absent()
            if bound is None or "scope" not in bound:
                # A pre-24 preview may have been archived before its final page.
                if not _released_preview(conn, tenant, caller, state["preview_id"]):
                    raise _absent()
                stored = self.committer.open_result(conn, state["preview_id"])
                document = stored.get("preview") or stored.get("fresh_preview")
                if document is None:
                    raise _absent()
                bound = {k: document[k] for k in ("scope", "selection", "digest", "bulk")}
                bound.update(principal=principal, actor_session=caller.session_id)
            if bound.get("bulk") != (self.kind == "deletion_schedule") or bound.get("scope") != state["scope_id"]:
                raise _absent()
            bound = {k: v for k, v in bound.items() if k != "requires_release"}
            bound["scope_id"] = bound["scope"]
            fresh = _fresh(conn, self.committer, caller, bound)
            if fresh is None or fresh["digest"] != bound["digest"]:
                raise UpmsError("preview_changed", fresh_preview=fresh)
            deletion_id = new_id()
            replay = {**bound, "preview_id": state["preview_id"], "deletion_id": deletion_id,
                      "targets": fresh["targets"], "units": fresh["units"], "effect_digest": fresh["effect_digest"]}
            replay["selection"] = {k: v for k, v in replay["selection"].items()
                                   if k not in ("shown_restricted", "restricted_effects")}
            if restricted := _restricted_rows(fresh["visible"]):
                replay["selection"].update(shown_restricted=restricted, restricted_effects={
                    ref: effect for effect, ref, _, label in fresh["visible"] if isinstance(label, list)})
            if self.kind == "deletion_schedule":
                now, = conn.execute("SELECT clock_timestamp()").fetchone()
                replay["execute_at"] = _utc(now + DELAY)
            ids = [deletion_id]
        else:
            deletion_id = state["deletion_id"]
            row = _row(conn, tenant, deletion_id)
            replay = {k: row[k] for k in ("scope_id", "selection", "actor_session", "principal", "units")}
            replay.update(deletion_id=deletion_id, targets=row["target_revisions"], digest=row["effect_digest"],
                          reason_class=state.get("reason_class"), execute_at=_utc(row["execute_at"]))
            if self.kind == "deletion_cancel" and state.get("reason_class") != "preview_changed":
                replay["actor_session"] = caller.session_id
                replay["reason_class"] = "requested"
            ids = []
        return Prepared(replay, ids, [], {}, replay["scope_id"])

    def preconditions_hold(self, conn, entry):
        return True

    def require_scheduled(self, conn, state):
        if _row(conn, self.committer.tenant_id, state["deletion_id"])["state"] != "scheduled":
            raise UpmsError("revision_conflict")

    def cancellation_admission(self, conn, principal, state):
        row = _row(conn, self.committer.tenant_id, state["deletion_id"])
        _status_access(conn, self.committer.tenant_id, _caller(principal, state["actor_session"]), row, cancel=True)
        now, = conn.execute("SELECT clock_timestamp()").fetchone()
        if row["state"] not in ("scheduled", "cancelled") or row["execute_at"] is None or now >= row["execute_at"]:
            raise UpmsError("deletion_too_late")
        return _utc(now)

    def apply_live(self, txn, entry):
        state = entry["replayable_state"]
        caller = _caller(state["principal"], state["actor_session"])
        deletion_id = state["deletion_id"]
        if self.kind == "deletion_cancel":
            row = _row(txn.conn, txn.tenant_id, deletion_id)
            changed = state.get("reason_class") == "preview_changed"
            if not changed:
                try:
                    admitted = datetime.fromisoformat(entry["admitted_at"])
                    if admitted.utcoffset() is None:
                        raise ValueError
                except (KeyError, TypeError, ValueError):
                    raise UpmsError("recovery_log_unavailable") from None
                if row["execute_at"] is None or admitted >= row["execute_at"]:
                    raise UpmsError("deletion_too_late")
            if row["state"] == "cancelled":
                return {"deletion_id": deletion_id, "status": "cancelled"}
            if row["state"] != "scheduled":
                raise UpmsError("deletion_too_late")
            fresh = _fresh(txn.conn, self.committer, caller, row) if changed else None
            if changed and fresh is not None and fresh["effect_digest"] == state["digest"]:
                raise UpmsError("revision_conflict")
            self._cancel(txn, entry, "preview_changed" if changed else "requested")
            result = {"deletion_id": deletion_id, "status": "cancelled"}
            if changed:
                result.update(reason="preview_changed", fresh_preview=fresh)
            return result
        judged = "digest"
        if "preview_id" in state:
            existing = _confirmed(txn.conn, txn.tenant_id, state["preview_id"])
            if existing is not None:
                return _confirmation_receipt(existing)
            if not entry["allocated_ids"]:
                raise _absent()
        elif not entry["allocated_ids"]:
            row = _row(txn.conn, txn.tenant_id, deletion_id)
            if row["state"] != "scheduled" or txn.committed_at < row["execute_at"]:
                raise UpmsError("revision_conflict")
            judged = "effect_digest"        # the class stays as it was confirmed (D4 §12.6)
        # Only an undecided older immediate confirmation lacks the separate effect digest.
        legacy = (self.kind == "deletion_barrier" and "preview_id" in state
                  and state.get("bulk") is False and "effect_digest" not in state)
        options = {"legacy_immediate": True} if legacy else {}
        fresh = _fresh(txn.conn, self.committer, caller, state, **options)
        legacy_digest = fresh.pop("legacy_digest", None) if fresh is not None else None
        if fresh is None or (fresh[judged] != state["digest"]
                             and (legacy_digest is None or legacy_digest != state["digest"])):
            raise UpmsError("preview_changed", fresh_preview=fresh)
        self.apply_decided(txn, entry)
        result = {"deletion_id": deletion_id, "status": "scheduled" if self.kind == "deletion_schedule" else "requested"}
        if self.kind == "deletion_schedule":
            result["execute_at"] = state["execute_at"]
        return result

    def _cancel(self, txn, entry, reason):
        txn.conn.execute("UPDATE canonical.deletion SET state = 'cancelled', reason_class = %s,"
                         " fresh_result_ref = %s WHERE tenant_id = %s AND deletion_id = %s AND state = 'scheduled'",
                         (reason, entry["result_id"] if reason == "preview_changed" else None,
                          txn.tenant_id, entry["replayable_state"]["deletion_id"]))

    def apply_decided(self, txn, entry):
        state = entry["replayable_state"]
        deletion_id, principal = state["deletion_id"], state["principal"]
        if self.kind == "deletion_cancel":
            self._cancel(txn, entry, state.get("reason_class") or "requested")
            return
        if "preview_id" in state and (
                not entry["allocated_ids"] or _confirmed(txn.conn, txn.tenant_id, state["preview_id"]) is not None):
            return
        row = txn.conn.execute("SELECT barrier_position, state FROM canonical.deletion WHERE tenant_id = %s"
                               " AND deletion_id = %s", (txn.tenant_id, deletion_id)).fetchone()
        if row is None:
            _new_request(txn, state, deletion_id, principal, entry["position"],
                         self.kind == "deletion_schedule",
                         datetime.fromisoformat(state["execute_at"]) if state.get("execute_at") else None)
        if self.kind == "deletion_barrier" and (row is None or (row[0] is None and row[1] == "scheduled")):
            _block(txn, deletion_id, principal, state["units"], entry["position"], scope=state["scope_id"])
            txn.deletion_barrier_applied = True


@gateb_entry.guarded(data_dir=lambda ops, *args, **kwargs: ops.committer.data_dir)
def finish(ops, deletion_id, *, timeout=release.BARRIER_DEADLINE_SECONDS):
    """A committed restriction is pending until its durable log decision and its whole fence."""
    committer = ops.committer
    with reads.read_snapshot(committer.conninfo) as conn:
        row = _row(conn, committer.tenant_id, deletion_id)
    if row["barrier_ack_at"] is not None or row["state"] not in ("requested", "purge_failed"):
        return row["state"]
    decision = ops.log.resolved().get(row["log_position"])
    if decision is None or decision.body["kind"] != "commit" or decision.position in ops.log.pending:
        raise UpmsError("recovery_log_unavailable")
    release.wait_for_senders(committer, row["barrier_cutoff"], deadline_seconds=timeout)
    ops.hook("barrier.before_ack")

    def acknowledge(txn):
        txn.conn.execute(
            "UPDATE canonical.deletion SET state = CASE WHEN missed_target THEN 'purge_failed'"
            " ELSE 'serving_blocked' END, barrier_ack_at = %s WHERE tenant_id = %s AND deletion_id = %s"
            " AND barrier_ack_at IS NULL AND state IN ('requested','purge_failed')",
            (txn.committed_at, txn.tenant_id, deletion_id))
        return _row(txn.conn, txn.tenant_id, deletion_id)["state"]

    return committer.internal(acknowledge, apart=True)


def _confirmation_rights(conn, tenant, caller, scope, targets, *, restricted=()):
    permission = authz.scope_rights(conn, caller.principal, scope)
    grant = authz.session_grant(conn, caller.session_id, scope, caller.principal) if caller.session_id else None
    shown = {ref for ref, _, _ in restricted}
    for ref in targets:
        target = authz._target(conn, ref)
        if target is None or target[0] != scope or target[5] != tenant:
            raise _absent()
        owned = target[1] == caller.principal
        rights = authz.record_rights(permission, owned, caller.session_id, grant, target[4])
        if (ref not in shown and not authz.tags_allow(caller, target[2])
                or not {"r", "w" if owned else "c"} <= rights):
            raise _absent()


def _damaged_result():
    """Canonical rows of a stored result are missing or contradict each other. No log failed (F-B48-06)."""
    return UpmsError("payload_unavailable", reason="result")


def deferred_result(ops, conn, result_id, *, caller=None):
    """Prove the marker's original result using its authenticated entry and durable commit."""
    tenant = ops.committer.tenant_id
    result = conn.execute(
        "SELECT deletion_receipt, operation, outcome, commit_position, sealed IS NULL,"
        " missing_since_restore IS NULL FROM canonical.result_record"
        " WHERE tenant_id = %s AND result_id = %s",
        (tenant, result_id)).fetchone()
    if result is None:
        return None
    if result[0] is None:
        if result[1:3] == ("deletion_barrier", "committed") and all(result[4:]):
            # A barrier receipt does not carry deletable preview content. A body
            # with no marker or restore receipt supplies no basis for returning it.
            raise _damaged_result()
        return None
    if result[0] is not True:
        raise UpmsError("payload_unavailable", reason="legacy_unsealed_result")
    if result[1:3] != ("deletion_barrier", "committed") or not all(result[4:]):
        raise _damaged_result()
    row = conn.execute(
        "SELECT principal, request_ref, request_digest, log_position FROM canonical.idempotency"
        " WHERE tenant_id = %s AND result_ref = %s AND commit_position = %s"
        " AND operation = 'deletion_barrier' AND outcome = 'committed'",
        (tenant, result_id, result[3])).fetchall()
    if len(row) != 1 or row[0][3] is None:
        raise _damaged_result()
    (principal, ref, digest, position), = row
    entry = ops.log.entry(position)
    indexed_decision = ops.log.resolved().get(position)
    decision = ops.log.entry(indexed_decision.position) if indexed_decision else None
    if (entry is None or entry.body["kind"] != "deletion_barrier"
            or entry.body["result_id"] != result_id
            or entry.body["request_binding"] != {"principal": principal, "request_ref": bytes(ref).hex(),
                                                 "request_digest": bytes(digest).hex()}
            or decision is None or decision.position in ops.log.pending
            or decision.body["kind"] != "commit" or decision.body["decides"] != position
            or decision.body["result_ref"] != result_id
            or decision.body["canonical_position"] != result[3]):
        raise UpmsError("recovery_log_unavailable")        # the log gives no proof, though it was read
    state = entry.body["replayable_state"]
    identity = state["deletion_id"]
    row = _row(conn, tenant, identity, _damaged_result)
    if ((row["log_position"], row["barrier_position"], row["scope_id"], row["principal"], row["actor_session"])
            != (position, result[3], state["scope_id"], principal, state["actor_session"])):
        raise _damaged_result()
    if caller is not None:
        _status_access(conn, tenant, caller, row)
        _confirmation_rights(conn, tenant, caller, row["scope_id"], state["targets"],
                             restricted=row["selection"].get("shown_restricted", ()))
    return {"deletion_id": identity, "status": "requested"}, entry.body["result_scope"]


def seal_pending_receipt(ops, result_id, *, caller=None, request_id=None):
    """Replace the marker atomically, without recomputing the result from current lifecycle state."""
    committer = ops.committer
    with reads.read_snapshot(committer.conninfo) as conn:
        stored = conn.execute(
            "SELECT deletion_receipt, sealed IS NOT NULL FROM canonical.result_record"
            " WHERE tenant_id = %s AND result_id = %s", (committer.tenant_id, result_id)).fetchone()
    if stored is None or stored == (None, False):
        raise _damaged_result()
    if stored[0] is None:
        return

    def seal(txn):
        deferred = deferred_result(ops, txn.conn, result_id, caller=caller)
        if deferred is None:
            return
        receipt, scope = deferred
        try:
            body = txn.seal(result_id, scope, "result", receipt)
        except UpmsError as error:
            if request_id is None:
                raise
            original = receipt if isinstance(error, crypto.KmsUnavailable) else {}
            raise UpmsError(error.code, **error.fields, **original, result_available=False,
                            request_id=request_id, outcome="committed") from None
        txn.conn.execute("UPDATE canonical.result_record SET sealed = %s, deletion_receipt = NULL"
                         " WHERE tenant_id = %s AND result_id = %s", (body, txn.tenant_id, result_id))

    committer.internal(seal)


REPLICA_SURFACES = ("mirror", "mirror_staging", "standby")


def _secondary_id(deletion_id, surface):
    import base64
    import hashlib

    digest = hashlib.sha256(f"upms/secondary-copy/{deletion_id}/{surface}".encode()).digest()
    return base64.b32encode(digest[:16]).decode("ascii").rstrip("=").lower()


def _physical_residual_attestable(committer, target, target_id=None):
    from . import mount_io

    replica = committer.replica
    repository = replica.backups if replica is not None else None
    if target not in ("secondary", "primary_spool"):
        return False
    if repository is None or (target == "secondary" and not replica.active):
        return True
    try:
        if target_id is not None and target_id != (repository.pinned_target or repository.bound_target(short=True)):
            return True
        return not repository.target_reachable(target, short=True)
    except mount_io.Unavailable:
        return False                    # no answer is no evidence about reachability
    except OSError:
        return True


def _secondary_exit(verified, identity, attested):
    return "verified_removal" if verified else "attested" if identity in attested else None


def _could_reach_mirror(purged, first_enable):
    return purged is None or purged >= first_enable


def secondary_copies(conn, tenant, row, *, window=None):
    """List detached custody, including a target replaced without a disable."""
    if row["state"] == "cancelled":
        return []
    ended, current = secondary_custody.tenures(conn, tenant)
    if current or ended:
        return _bound_secondary_copies(conn, tenant, row, ended, current, window)

    from .replica import custody_window, disabled_standby_may_hold

    prior, verified_at, first_enable = custody_window(conn, tenant) if window is None else window
    created = _oldest_unit(row)
    if created is None or not disabled_standby_may_hold(created, prior, verified_at):
        return []
    purged = row["purged_position"]
    mirror_may_hold = _could_reach_mirror(purged, first_enable) and created <= prior
    names = REPLICA_SURFACES if mirror_may_hold else ("standby",)
    surfaces = {s["surface"]: s for s in row["surfaces"]}
    attested = {a.get("copy") for a in row["attestations"] if a["kind"] == "attest_copy"}
    out = []
    for name in names:
        identity = _secondary_id(row["deletion_id"], name)
        verified = surfaces.get(name, {}).get("state") == "complete"
        basis = _secondary_exit(verified, identity, attested)
        out.append({"copy": identity, "kind": "secondary", "target": name, "may_exist": basis is None,
                    "state": "removed" if verified else "attested_destroyed" if basis else "unreachable",
                    "exit_basis": basis, "rotation_due": None})
    return out


def _mirror_creation_floor(conn, tenant, deletion_id):
    """A logged replacement can have staged bytes before its own canonical commit."""
    floor, = conn.execute(
        "SELECT CASE WHEN bool_and(r.revision_id IS NOT NULL"
        " AND (r.prior_revision IS NULL OR prior.revision_id IS NOT NULL))"
        " THEN min(coalesce(prior.commit_position, r.commit_position)) END"
        " FROM canonical.deletion d CROSS JOIN LATERAL jsonb_to_recordset(d.units) AS unit(ref text)"
        " LEFT JOIN canonical.record r ON r.tenant_id = d.tenant_id AND r.revision_id = unit.ref"
        " LEFT JOIN canonical.record prior ON prior.tenant_id = r.tenant_id AND prior.revision_id = r.prior_revision"
        " WHERE d.tenant_id = %s AND d.deletion_id = %s", (tenant, deletion_id)).fetchone()
    return floor


def _bound_secondary_copies(conn, tenant, row, ended, current, window):
    from .replica import custody_window, disabled_standby_may_hold

    disabled, verified, first_enable = custody_window(conn, tenant) if window is None else window
    created, purged = _oldest_unit(row), row["purged_position"]
    summary = row.get("custody_summary")
    if summary is not None and summary["restore_created"] is None:
        created = None                  # an absent replayed unit does not establish an exclusion
    history, restored = conn.execute("SELECT * FROM upms_meta.archive_history(%s)", (tenant,)).fetchone()
    mirror_created = created
    mirror_cuts = [t.end for t in ended if t.role == "mirror" and t.history == history and t.end is not None]
    if disabled is not None and "mirror" in current:
        mirror_cuts.append(disabled)
    if created is not None and mirror_cuts and created > min(mirror_cuts):
        mirror_created = _mirror_creation_floor(conn, tenant, row["deletion_id"])
    possible = {}
    copies = []
    for entry in [*ended, *current.values()]:
        role, target, epoch, start, branch, end = entry
        if target is None:                  # nothing is sent to an unrecorded target: a disable ends the question
            if secondary_custody.enabled(conn, tenant):
                copies.append(_unproved_secondary(row, role))
            continue
        former = current.get(role) != entry or branch != history
        if branch != history and created is not None and restored is not None and created > restored:
            continue                    # a unit born after this restore belongs to the new history
        if role == "standby":
            if not former and (disabled is None or created is not None
                               and not disabled_standby_may_hold(created, disabled, verified)):
                continue
            names = ("standby",)
        else:
            until = end if former else disabled
            if not former and (until is None or not _could_reach_mirror(purged, first_enable)):
                continue
            if branch == history and until is not None and mirror_created is not None and mirror_created > until:
                continue
            if purged is not None and branch == history and purged < start:
                continue
            names = ("mirror", "mirror_staging")
        for name in names:
            possible[name, target] = entry

    attested = {a.get("copy") for a in row["attestations"] if a["kind"] == "attest_copy"}
    proofs = {(s["surface"], s.get("target_id")): s.get("target_epoch", 0)
              for s in row["surfaces"] if s["state"] == "complete"}
    for (name, target), entry in possible.items():
        identity = _secondary_id(row["deletion_id"], f"{name}/{target}/{entry.epoch}")
        verified = proofs.get((name, target), 0) >= entry.epoch
        basis = _secondary_exit(verified, identity, attested)
        copies.append({"copy": identity, "kind": "secondary", "target": name, "target_id": target,
                       "target_epoch": entry.epoch, "may_exist": basis is None, "rotation_due": None,
                       "state": "removed" if verified else "attested_destroyed" if basis else "unreachable",
                       "exit_basis": basis, "coverage": "unknown" if mirror_created is None or name == "standby"
                       else "possible", "through": entry.end if entry.role == "mirror" else None})
    return copies


def _unproved_secondary(row, role):
    return {"copy": _secondary_id(row["deletion_id"], f"unproved/{role}"), "kind": "secondary_pending",
            "target": role, "target_id": None, "may_exist": True, "state": "unproved",
            "exit_basis": None, "coverage": "unknown", "rotation_due": None}


def unit_secondary_copies(conn, tenant, subject, *, window=None):
    from .replica import custody_window

    window = custody_window(conn, tenant) if window is None else window
    if window[0] is None and secondary_custody.latest(conn, tenant) is None:
        return []
    ids = conn.execute("SELECT deletion_id FROM canonical.deletion_unit WHERE tenant_id = %s AND revision_id = %s",
                       (tenant, subject)).fetchall()
    return [copy for identity, in ids
            for copy in secondary_copies(conn, tenant, work_row(conn, tenant, identity), window=window)]


def _oldest_unit(row):
    summary = row.get("custody_summary")
    if summary is not None:
        return summary["created"]
    return min((unit["created"] for unit in row["units"] if unit.get("created") is not None), default=None)


def _archive_context(conn, tenant, row):
    return conn.execute(
        "SELECT (SELECT range_agg(upms_meta.archive_unit_window(d.tenant_id, u.ref)) FROM canonical.deletion d"
        " CROSS JOIN LATERAL jsonb_to_recordset(d.units) AS u(ref text)"
        " WHERE d.tenant_id = %s AND d.deletion_id = %s), * FROM upms_meta.archive_history(%s)",
        (tenant, row["deletion_id"], tenant)).fetchone()


def _copies(conn, tenant, row, *, archive_context=None):
    created = _oldest_unit(row)
    if created is None:
        created = row["commit_position"]
    summary = row.get("custody_summary")
    copy_until = row["purged_position"]
    if copy_until is not None and summary is not None:
        # A legacy row may have kept its wrapper past the last payload cleanup.
        copy_until = None if summary["legacy_pending"] else max(copy_until, summary["legacy_exit"] or 0)
    attested = {a.get("copy") for a in row["attestations"] if a["kind"] == "attest_copy"}
    windows, history, restored = archive_context or _archive_context(conn, tenant, row)
    backups = []
    target_column = "secondary_target" if secondary_custody.available(conn) else "NULL"
    for (identity, kind, target, state, basis, due, may_exist, closure, published, may_have_written,
         target_id) in conn.execute(
            f"""SELECT backup_id, kind, target, state, exit_basis, rotation_due, may_exist, closure,
                       current_at IS NOT NULL, may_have_written, {target_column}
               FROM canonical.backup_inventory WHERE tenant_id = %s
                 AND ((kind = 'archive' AND upms_meta.archive_covers(
                        int8multirange(int8range(lower(covered_positions), lower(covered_positions), '[]')),
                        cut_history, %s, %s, %s))
                   OR (kind <> 'archive' AND (upper_inf(covered_positions) OR upper(covered_positions) > %s)
                     AND (%s::bigint IS NULL OR coalesce(key_rewrite_position, lower(covered_positions)) IS NULL
                        OR coalesce(key_rewrite_position, lower(covered_positions)) < %s)))
               ORDER BY backup_id""", (tenant, windows, history, restored, created, copy_until, copy_until)):
        if kind != "archive" and identity in attested:
            state, basis, may_exist = "attested_destroyed", "attested", False
        item = {"copy": identity, "kind": kind, "target": target, "state": state, "exit_basis": basis,
                "rotation_due": _utc(due), "may_exist": may_exist if kind == "archive" else basis is None}
        if target_id is not None:
            item["target_id"] = target_id
        if kind == "archive":
            item["closure"] = closure or {"closure": "unknown"}
            item["was_published"] = published or may_exist or basis == "attested"
            item["may_have_written"] = may_have_written or item["was_published"]
        if state == "provider_held":
            item["target_removal_basis"], item["exit_basis"] = basis, None
        if basis == "expired_by_provider_policy":
            item["exit_notice"] = reconcile.POLICY_NOTICE
        backups.append(item)
    # A replayed deletion can name a missing revision. Its absent row cannot prove a new unit.
    oldest = summary["restore_created"] if summary is not None else None
    if summary is None and row.get("units"):
        # A scheduled request has targets before its barrier builds the custody summary.
        refs = [unit["ref"] for unit in row["units"]]
        count, position = conn.execute("SELECT count(*), min(commit_position) FROM canonical.record"
                                       " WHERE tenant_id = %s AND revision_id = ANY(%s)",
                                       (tenant, refs)).fetchone()
        if count == len(refs):
            oldest = position
    restore_holds = reconcile.provider_entries(conn, tenant, created_position=oldest)
    for entry in restore_holds:
        for item in entry["residual_entries"]:
            copy = {**item, "kind": "archive_residual", "restore_id": entry["restore_id"]}
            if entry["state"] == "open":
                copy["reconciliation_pending"] = True
            if item.get("kind") == "archive_source":
                continue
            if item["exit_basis"] == "expired_by_provider_policy":
                copy["exit_notice"] = reconcile.POLICY_NOTICE
            if item["state"] == "provider_held":
                copy["notice"] = reconcile.residual_notice(item)
            backups.append(copy)
    backups.extend(reconcile.source_copies(conn, tenant, created, copy_until))
    backups.extend(secondary_copies(conn, tenant, row))
    unresolved = [entry["restore_id"] for entry in restore_holds if entry["state"] == "open"]
    staging = [ref for ref, in conn.execute(
        "SELECT archive_id FROM upms_meta.archive_staging WHERE tenant_id = %s"
        " AND upms_meta.archive_covers(int8multirange(int8range(cut, cut, '[]')), cut_history, %s, %s, %s)"
        " ORDER BY archive_id", (tenant, windows, history, restored))]
    return backups, unresolved, staging


def _has_copy_holds(row, copies, unresolved, staging):
    return bool(unresolved or staging or (row["reason_class"] or "").startswith("backup_work_")
                or any(surface["surface"] == "backup_work" for surface in row["surfaces"])
                or any(copy["may_exist"] for copy in copies))


def copy_state(conn, tenant, row):
    if any(a.get("records_completion") and a["kind"] == OUTSIDE_KIND for a in row["attestations"]):
        # A decided completion can replay over a cut before local live purge.
        return "complete"
    backups, unresolved, staging = _copies(conn, tenant, row)
    if unresolved or staging or any(item["may_exist"] for item in backups):
        return row["state"]
    return "managed_complete"


def _outside_ready(conn, tenant, row):
    if row is None or row["state"] != "managed_complete" or row["purged_position"] is None:
        return None
    copies, unresolved, staging = _copies(conn, tenant, row)
    return None if _has_copy_holds(row, copies, unresolved, staging) else copies


def _outside_question(conn, committer, row, copies):
    return {"deletion_id": row["deletion_id"], "claim": OUTSIDE_CLAIM,
            "coverage": {"known_work_folders": backup_work.question_folders(conn, committer),
                         "other_work_folders": UNKNOWN_WORK,
                         "listed_copies": sorted(
                             [{k: copy[k] for k in ("copy", "kind", "state", "exit_basis")} for copy in copies],
                             key=canonical.dumps)}}


def outside_questions(ops, server_key, principal, identity=None):
    committer, tenant = ops.committer, ops.committer.tenant_id
    handler = ops.handlers["attestation"]
    items, shown = [], []
    with reads.read_snapshot(committer.conninfo) as conn:
        handler.require_owner(conn, principal)
        identities = [identity] if identity is not None else [ref for ref, in conn.execute(
            "SELECT deletion_id FROM canonical.deletion WHERE tenant_id = %s"
            " AND state = 'managed_complete' AND scope_id IS NOT NULL ORDER BY deletion_id", (tenant,))]
        for ref in identities:
            row = _row(conn, tenant, ref)
            copies = _outside_ready(conn, tenant, row)
            if copies is None:
                if identity is not None:
                    raise UpmsError("revision_conflict", reason="deletion_not_ready")
                continue
            question = _outside_question(conn, committer, row, copies)
            items.append({"deletion_id": ref, "request_id": new_id(), "question_digest": _digest(question)})
            shown.append(question)
    token = tokens.issue(server_key, kind="outside_confirmation", tenant=tenant, principal=principal,
                         scopes=[], position=0, extra={"items": items, "waiting": identity is None})
    return {"questions": shown, "confirmation_token": token}


def outside_answers(ops, server_key, principal, token, *, retry=False):
    from .recovery_log import PositionConflict

    tenant = ops.committer.tenant_id
    offered = tokens.verify(server_key, token, kind="outside_confirmation", tenant=tenant, principal=principal).extra
    handler = ops.handlers["attestation"]
    received = []
    with reads.read_snapshot(ops.committer.conninfo) as conn:
        handler.require_owner(conn, principal)
        at = _utc(conn.execute("SELECT statement_timestamp()").fetchone()[0])
        for item in offered["items"]:
            confirmation = None
            if not retry:
                row = _row(conn, tenant, item["deletion_id"], missing=None)
                if _outside_ready(conn, tenant, row) is not None:
                    confirmation = {"answer": "yes", "state": row["state"], "purged_position": row["purged_position"],
                                    "confirmed_at": at, "question_digest": item["question_digest"]}
            received.append((item, confirmation))

    results, cache = [], ops.committer.key_cache
    for item, confirmation in received:
        arguments = {"kind": OUTSIDE_KIND, "deletion_id": item["deletion_id"]}
        requested = {**arguments, "question_digest": item["question_digest"]}
        request, own, outcome = item["request_id"], crypto.Attempt(cache.clock), None
        try:
            with cache.attempt(own):
                result = ops.run(principal=principal, request_id=request, operation="attestation",
                                 args={**arguments, "confirmation": confirmation}, requested=requested, retry_only=retry)
            receipt, outcome = result.result, result.outcome
        except UpmsError as error:
            receipt = error.to_dict()
        except PositionConflict:
            receipt = {"error": "recovery_log_unavailable", "reason": "log_conflict"}
        if "error" in receipt:
            skipped = offered["waiting"] and receipt.get("phase") in ("confirmation", "before_append")
            status = ("skipped" if skipped else "pending" if receipt.get("pending") or receipt["error"] == "pending" else
                      "attested" if receipt.get("outcome") == "committed" else "refused")
            receipt = {"status": status, **receipt}
        results.append(({"deletion_id": item["deletion_id"], "request_id": request, **receipt}, own, outcome))
    for receipt, own, outcome in results:
        if outcome is None:
            continue                            # its refusal holds nothing opened
        try:
            with cache.attempt(own):
                crypto.admit()                  # a receipt can end while later ones are made (D4 §15)
        except crypto.LeaseEnded as late:
            kept = {k: receipt[k] for k in ("deletion_id", "request_id", "status")}
            receipt.clear()
            receipt.update(kept, **late.to_dict(), result_available=False, outcome=outcome)
        else:
            crypto.admit(own.started)
    return {"items": [receipt for receipt, _, _ in results]}


def _status(conn, tenant, caller, row, *, repository=None):
    context = _archive_context(conn, tenant, row)
    backups, unresolved, staging = _copies(conn, tenant, row, archive_context=context)
    if repository is not None and repository.observed_target is None and row["state"] != "cancelled":
        backups.append(_unproved_secondary(row, "repository"))
    refs = [u["ref"] for u in row["units"]]
    visible_refs = authz.readable_revisions(conn, caller, refs, include_deleted=True)
    receipts = [{"release_id": ref, "session_id": session, "state": state, "released_at": _utc(at)}
                for ref, session, state, at in conn.execute(
                    "SELECT r.release_id, r.session_id, rr.state, r.committed_at FROM canonical.release r"
                    " JOIN canonical.release_right rr USING (tenant_id, release_id)"
                    " WHERE r.tenant_id = %s AND r.principal = %s AND r.released_revisions ?| %s"
                    " AND r.operation <> 'deletion_status'"
                    " AND (%s::text IS NULL OR r.session_id = %s) ORDER BY r.commit_position, r.release_id",
                    (tenant, caller.principal, list(visible_refs), caller.session_id, caller.session_id))]
    surfaces = [dict(surface) for surface in row["surfaces"]]
    work_pending = ((row["reason_class"] or "").startswith("backup_work_")
                    or any(surface["surface"] == "backup_work" for surface in surfaces))
    states = keys.unit_destruction_states(conn, tenant, refs, work_pending=work_pending, history=context[1:])
    for surface in surfaces:
        if surface["surface"] == "backup_work":
            from .backup import _owner

            if caller.session_id is not None or caller.principal != _owner(conn, tenant):
                surface.pop("reason", None)
        elif surface["surface"] == "keys":
            surface["versions"] = states
            surface["erasure_claimed"] = False
            if states and set(states) == {"destroyed"}:
                surface["state"] = "destroyed"
    config = conn.execute("SELECT replica_enabled FROM canonical.backup_config WHERE tenant_id = %s"
                          " ORDER BY revision_no DESC LIMIT 1", (tenant,)).fetchone()
    if any("target_id" in s for s in surfaces):
        _, bound = secondary_custody.tenures(conn, tenant)
        surfaces = [s for s in surfaces if "target_id" not in s or (
            (entry := bound.get("mirror" if s["surface"] == "mirror_staging" else s["surface"])) is not None
            and s["target_id"] == entry.target and s["target_epoch"] == entry.epoch)]
    observed = {s["surface"] for s in surfaces}
    for copy in backups:
        if (copy["kind"] == "secondary" and copy["target"] not in observed
                and (config != (True,) or copy.get("target_id") is None)):
            surfaces.append({"surface": copy["target"], "state": "listed_copy", "copy": copy["copy"]})
            observed.add(copy["target"])
    if config == (True,):
        surfaces += [{"surface": name, "state": "pending"} for name in REPLICA_SURFACES if name not in observed]
    if not any(item["surface"] == "result_records" for item in surfaces) and row["barrier_at"] is not None:
        state = "complete" if row["purged_position"] is not None else "pending"
        surfaces.append({"surface": "result_records", "state": state})
    if not any(item["surface"] == "logs" for item in surfaces):
        surfaces.append({"surface": "logs", "state": "content_free"})
    if "A" not in observed:
        # Pending or pre-migration deletions have no recorded A surface.
        surfaces.append({"surface": "A", "state": "not_enabled"})
    recorded_state = state = row["state"]
    copies_may_exist = _has_copy_holds(row, backups, unresolved, staging)
    if state == "managed_complete" and copies_may_exist:
        state = "purged_live"
    return {"deletion_id": row["deletion_id"], "state": state, "execute_at": _utc(row["execute_at"]),
            "recorded_state": recorded_state, "copies_may_exist": copies_may_exist,
            "serving_blocked_at": _utc(row["barrier_ack_at"]),
            "reason": row["reason_class"], "missed_target": row["missed_target"],
            "retained_exceptions": list(dict.fromkeys([*row["retained_exceptions"], SEARCH_EXCEPTION])),
            "search_words_notice": SEARCH_WORDS,
            "copy_accounting": "listed copies",
            "outside_notice": OUTSIDE if state not in ("complete", "cancelled") else None}, {
                "surfaces": surfaces, "backups": backups, "archive_staging": staging,
                "unresolved_copies": unresolved, "releases": receipts, "attestations": row["attestations"]}


def status_page(delivery, server_key, caller, home, connection_id, process_id, args):
    committer = delivery.committer
    tenant = committer.tenant_id
    identity = args.get("deletion_id")
    if not is_id(identity):
        raise _absent()
    with reads.read_snapshot(committer.conninfo) as conn:
        row = _row(conn, tenant, identity)
        _status_access(conn, tenant, caller, row)
        scope = row["scope_id"]
    if row["fresh_result_ref"] and args.get("fresh_preview") is True:
        # Retrieve the scheduled cancellation's protected preview explicitly.
        page = preview_page(delivery, server_key, caller, home, connection_id, process_id, args,
                            "deletion_status", row["fresh_result_ref"])
        if page is not None:
            return page
    task_args = {"task_ref": args["task_ref"]} if args.get("task_ref") is not None else {}
    class_limit = CLASS_LIMITS["recall"] if caller.session_id else 1 << 30
    recovery = [{"tool": "upms_deletion_status",
                 "args": {"deletion_id": identity, "max_content": CLASS_LIMITS["recall"], **task_args}}]
    selection = [identity, args.get("task_ref")]
    start, fingerprint = 0, None
    if args.get("continuation_token"):
        extra = tokens.verify(server_key, args["continuation_token"], kind="continuation", tenant=tenant,
                              principal=caller.principal, bind=caller.session_id).extra or {}
        if extra.get("status_selection") != selection:
            raise _absent()
        start, fingerprint = extra["offset"], extra["digest"]

    def scopes():
        with reads.read_snapshot(committer.conninfo) as conn:
            current = _row(conn, tenant, identity)
            _status_access(conn, tenant, caller, current)
            return sorted({scope, *(home for _, _, home, _ in _restricted_now(conn, tenant, caller, current))})

    def projection(conn):
        current = _row(conn, tenant, identity)
        _status_access(conn, tenant, caller, current)
        summary, categories = _status(conn, tenant, caller, current,
                                      repository=getattr(committer.replica, "backups", None))
        if warnings := restore_coverage.required(restore_coverage.gap_lines, conn, tenant):
            summary["restore_coverage"] = warnings
        targets = set(current["target_revisions"])
        refs = [u["ref"] for u in current["units"]]
        descendants = _survivors(_descendants(conn, tenant, refs))
        restricted = _restricted_now(conn, tenant, caller, current, descendants)
        metadata_only = {ref for _, ref, _, _ in restricted}
        readable = authz.readable_revisions(conn, caller, set(refs) - metadata_only, include_deleted=True)
        visible = [(("target" if ref in targets else "derived"), ref, u["scope"], u["kind"])
                   for u in current["units"] if (ref := u["ref"]) in readable]
        readable = authz.readable_revisions(conn, caller, {ref for ref, _, _ in descendants} - metadata_only)
        visible.extend((role, ref, home, "input deleted") for ref, home, role in descendants if ref in readable)
        if restricted:
            categories["restricted_records"] = _restricted_items(restricted)
        spans = _spans(conn, tenant, visible)
        categories["items"] = [_preview_item(*item, spans) for item in visible]
        return summary, categories

    def build(bound, release_id, effective):
        with reads.read_snapshot(committer.conninfo) as conn:
            summary, categories = projection(conn)
            named = [item["revision_id"] for item in categories.get("restricted_records", ())]
            if conn.execute("SELECT 1 FROM canonical.record WHERE tenant_id = %s AND revision_id = ANY(%s)"
                            " AND home_scope <> ALL(%s) LIMIT 1", (tenant, named, effective)).fetchone():
                raise release.Reassemble()          # tagged since the right was taken, in a scope that it lacks
        digest = _digest([summary, categories])
        if fingerprint is not None and fingerprint != digest:
            raise UpmsError("position_unsatisfied", reason="deletion_status_changed")
        entries = [(name, item) for name, values in categories.items() for item in values]

        def page(end, first=start):
            body = {**summary, **{name: [] for name in categories}, "continuation_token": None}
            for name, item in entries[first:end]:
                body[name].append(item)
            if end < len(entries):
                body["continuation_token"] = tokens.issue(
                    server_key, kind="continuation", tenant=tenant, principal=caller.principal,
                    scopes=[scope], position=0, bind=caller.session_id,
                    extra={"status_selection": selection, "offset": end, "digest": digest})
            lines = [DATA_NOTICE, "Deletion " + summary["state"], SEARCH_WORDS, _page_counts(body, categories),
                     *_restricted_count_line(body.get("restricted_records", ())), *summary.get("restore_coverage", ())]
            if summary["outside_notice"]:
                lines.append(summary["outside_notice"])
            return render(body), "\n".join([*lines, reads.limitations(end < len(entries))]), body

        fitted = reads.fit_page(delivery.sizer, bound, start, len(entries), page)
        if fitted is None:
            need = reads.first_page_size(delivery.sizer, len(entries), lambda end: page(end, 0))
            row_size = reads.later_page_size(delivery.sizer, start, len(entries), page)
            raise NothingFits(recovery, minimum=need, later_minimum=row_size)
        end, (result, text, body) = fitted
        calls = []
        if body["continuation_token"]:
            calls.append({"tool": "upms_deletion_status",
                          "args": {**args, "continuation_token": body["continuation_token"]}})
        if row["fresh_result_ref"]:
            calls.append({"tool": "upms_deletion_status",
                          "args": {"deletion_id": identity, "fresh_preview": True, **task_args}})

        def validate(txn):
            if _digest(projection(txn.conn)) != digest:
                raise release.Reassemble()

        restricted_refs = frozenset(item["revision_id"] for item in body.get("restricted_records", ()))
        return Content(text, sorted(restricted_refs), "cut" if body["continuation_token"] else "complete", None,
                       {"total": len(entries), "returned": end - start}, calls, result=result, validate=validate,
                       deletion_metadata=restricted_refs)

    return delivery.read(caller=caller, connection_id=connection_id, process_id=process_id,
                         operation="deletion_status", class_limit=class_limit,
                         max_content=args.get("max_content"), task_ref=args.get("task_ref"),
                         scopes=scopes, home_scope=home, build=build)


def scheduled(conn, tenant, caller):
    """The caller's scheduled deletions. One frame carries the status, so this list names a part of the restricted
    records; ``deletion_status`` pages through all of one deletion."""
    listing, total, names = [], 0, SCHEDULED_NAMES
    for identity, in conn.execute(
            "SELECT deletion_id FROM canonical.deletion WHERE tenant_id = %s AND state = 'scheduled'"
            " AND principal = %s AND (%s::text IS NULL OR actor_session = %s) ORDER BY execute_at, deletion_id",
            (tenant, caller.principal, caller.session_id, caller.session_id)):
        row = _row(conn, tenant, identity)
        try:
            _status_access(conn, tenant, caller, row)
        except UpmsError as error:
            if error.code not in ("forbidden", "not_found_or_unauthorized", "scope_contained"):
                raise
            continue
        total += 1
        if total > SCHEDULED_DELETIONS:
            continue
        item = {"deletion_id": identity, "execute_at": _utc(row["execute_at"])}
        if restricted := _restricted_now(conn, tenant, caller, row):
            named = restricted[:min(names, NAMES_PER_DELETION)]
            names -= len(named)
            item["restricted_records"] = _restricted_items(named)
            item["restricted_counts"] = _restricted_counts(item["restricted_records"])
            if len(named) < len(restricted):
                item["restricted_total"] = len(restricted)
                item["next_call"] = {"tool": "upms_deletion_status", "args": {"deletion_id": identity}}
        listing.append(item)
    return {"scheduled_deletions": listing,
            **({"scheduled_deletions_total": total} if total > len(listing) else {})}


class Attestation:
    kind = "attestation"
    ops = None

    def __init__(self, tenant):
        self.tenant = tenant
        self.reconcile = reconcile.Attestations(tenant)

    def validate(self, args):
        if args.get("kind") == "attest_continuity":
            from .restore import Continuity

            return Continuity.validate(args)
        if args.get("kind") in reconcile.KINDS:
            return self.reconcile.validate(args)
        if (set(args) - {"kind", "deletion_id", "copy", "confirmation"} or not is_id(args.get("deletion_id"))
                or args.get("kind") not in ("attest_copy", "attest_no_outside_copies")
                or (args["kind"] == "attest_copy" and not is_id(args.get("copy")))
                or (args["kind"] != "attest_copy" and "copy" in args)
                or ("confirmation" in args and args["kind"] != OUTSIDE_KIND)):
            raise UpmsError("plan_invalid", reason="attestation")
        return args

    def require_owner(self, conn, principal):
        from .backup import _owner

        if principal != _owner(conn, self.tenant):
            raise UpmsError("forbidden")

    def authorize(self, conn, principal, state):
        if state["kind"] == "attest_continuity":
            self.require_owner(conn, principal)
            return
        if state["kind"] in reconcile.KINDS:
            return self.reconcile.authorize(conn, principal, state)
        row = _row(conn, self.tenant, state["deletion_id"])
        self.require_owner(conn, principal)
        if state["kind"] != OUTSIDE_KIND and row["principal"] != principal:
            raise _absent()

    def prepare(self, conn, principal, state):
        if state["kind"] == "attest_continuity":
            from .restore import Continuity

            return Continuity.prepare(conn, self.tenant, state)
        if state["kind"] in reconcile.KINDS:
            return self.reconcile.prepare(conn, principal, state)
        row = _row(conn, self.tenant, state["deletion_id"])
        if state["kind"] == OUTSIDE_KIND and state.get("confirmation") is not None:
            state = {**state, "records_completion": True}
        return Prepared(state, [], [], {}, row["scope_id"])

    @contextmanager
    def check_outside(self, conn, state, phase):
        def refuse(reason, at=phase):
            return UpmsError("revision_conflict", reason=reason, phase=at)

        proof = state.get("confirmation")
        if not proof or proof.get("answer") != "yes" or proof.get("state") != "managed_complete":
            at = "confirmation" if phase == "before_append" else phase
            # The owner's yes comes here without a proof only if the deletion was not ready when it came.
            raise refuse("question_confirmation_required" if proof else "deletion_not_ready", at)
        committer, tenant = self.ops.committer, self.tenant
        row = _row(conn, tenant, state["deletion_id"])
        copies = _outside_ready(conn, tenant, row)
        if copies is None or row["purged_position"] != proof["purged_position"]:
            raise refuse("deletion_not_ready")
        if _digest(_outside_question(conn, committer, row, copies)) != proof["question_digest"]:
            raise refuse("outside_coverage_changed")
        with backup_work.custody(committer, outside=True) as (problem, generation):
            if problem is not None:
                raise refuse("outside_copy_evidence")
            if generation is not None and generation != backup_work.generation(conn, tenant):
                raise refuse("outside_coverage_changed")
            yield

    def preconditions_hold(self, conn, entry):
        if entry["replayable_state"]["kind"] in reconcile.KINDS:
            return self.reconcile.preconditions_hold(conn, entry)
        return True

    def apply_live(self, txn, entry):
        state = entry["replayable_state"]
        if state["kind"] == "attest_continuity":
            self.apply_decided(txn, entry)
            return {"restore_id": state["restore_id"], "attestation": state["basis"]["attestation"]}
        if state["kind"] in reconcile.KINDS:
            return self.reconcile.apply_live(txn, entry)
        row = _row(txn.conn, self.tenant, state["deletion_id"])
        if row["state"] not in ("purged_live", "managed_complete", "complete"):
            raise UpmsError("revision_conflict", reason="deletion_pending")
        if "copy" in state:
            copies, _, _ = _copies(txn.conn, self.tenant, row)
            held = next((c for c in copies if c["copy"] == state["copy"]), None)
            if held is None:
                raise _absent()
            if held["kind"] == "physical_residual" and not _physical_residual_attestable(
                    txn._committer, held["target"], held.get("target_id")):
                raise UpmsError("forbidden", reason="managed_copy")
            if (held["kind"] == "archive"
                    and held["state"] not in ("unreachable", "provider_held", "attested_destroyed")
                    and not (held["state"] == "failed" and held["may_exist"])):
                reason = "managed_copy" if held["state"] in ("staged", "verified", "current") else "copy_not_attestable"
                raise UpmsError("forbidden", reason=reason)
            if held.get("reconciliation_pending"):
                raise UpmsError("revision_conflict", reason="reconciliation_pending")
            if held["state"] == "provider_held" and held["rotation_due"] is not None:
                raise UpmsError("forbidden", reason="retention_stated")
        self.apply_decided(txn, entry)
        return {"deletion_id": state["deletion_id"], "status": "attested"}

    def apply_decided(self, txn, entry):
        state = entry["replayable_state"]
        if state["kind"] == "attest_continuity":
            from .restore import Continuity

            return Continuity.apply(txn, entry)
        if state["kind"] in reconcile.KINDS:
            return self.reconcile.apply_decided(txn, entry)
        item = {**state, "principal": entry["request_binding"]["principal"], "time": entry["time"]}
        if state["kind"] == "attest_copy":
            copy = state["copy"]
            reconcile.attest_source(txn.conn, self.tenant, copy, entry)
            txn.conn.execute(
                "UPDATE canonical.backup_inventory SET state = 'attested_destroyed', exit_basis = 'attested',"
                " may_exist = false, state_at = %s WHERE backup_id = %s AND tenant_id = %s"
                " AND kind = 'archive' AND (state = 'unreachable'"
                " OR (state = 'failed' AND may_exist)"
                " OR (state = 'provider_held' AND rotation_due IS NULL))",
                (entry["time"], copy, self.tenant))
            for restore in reconcile.provider_entries(txn.conn, self.tenant):
                entries = restore["residual_entries"]
                updated = [reconcile.exited(r, "attested", entry)
                           if r["copy"] == copy and r["may_exist"] and r["rotation_due"] is None else r
                           for r in entries]
                if updated != entries:
                    txn.conn.execute("UPDATE canonical.unresolved_copy SET residual_entries = %s"
                                     " WHERE tenant_id = %s AND restore_id = %s",
                                     (Jsonb(updated), self.tenant, restore["restore_id"]))
        row = _row(txn.conn, self.tenant, state["deletion_id"])
        repeated_copy = state["kind"] == "attest_copy" and any(
            a["kind"] == "attest_copy" and a.get("copy") == state["copy"] for a in row["attestations"])
        if item not in row["attestations"] and not repeated_copy:
            txn.conn.execute("UPDATE canonical.deletion SET attestations = attestations || %s"
                             " WHERE tenant_id = %s AND deletion_id = %s",
                             (Jsonb([item]), self.tenant, state["deletion_id"]))
        if (state["kind"] == OUTSIDE_KIND and state.get("records_completion")
                and row["state"] in ("purged_live", "managed_complete")):
            txn.conn.execute("UPDATE canonical.deletion SET state = 'complete'"
                             " WHERE tenant_id = %s AND deletion_id = %s", (self.tenant, state["deletion_id"]))
