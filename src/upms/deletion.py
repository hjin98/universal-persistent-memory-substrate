"""Preview, log-first deletion, and projection of the deletion lifecycle."""
from __future__ import annotations

import hashlib
from datetime import datetime, timedelta, timezone
from itertools import islice

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from . import reconcile
from . import authz, canonical, capture, graph, reads, release, tokens
from .committer import request_ref
from .delivery import CLASS_LIMITS, DATA_NOTICE, Content, NothingFits, render
from .errors import UpmsError
from .ids import is_id, new_id
from .logged import Prepared

DELAY = timedelta(hours=1)
LIVE_TARGET = timedelta(hours=24)
NOTICE = "records you cannot see may depend on this"
OUTSIDE = "copies of archives made outside UPMS's targets may still hold it"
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
    if "tag" in target and (not isinstance(target["tag"], str) or target["tag"] not in authz.TAG_SEMANTICS):
        raise UpmsError("plan_invalid", reason="deletion_tag")
    return {**target, "scope": scope}


def is_bulk(selection, targets, population):
    return (selection.get("reissue_bulk", False) or "revisions" not in selection
            or len(targets) > 100 or targets == population)


def _remaining(conn, tenant, scope):
    return conn.execute(
        "SELECT r.revision_id, r.kind, r.owner, r.restriction_tags, coalesce(e.session_id, c.session_id)"
        " FROM canonical.record r LEFT JOIN canonical.event e USING (tenant_id, revision_id)"
        " LEFT JOIN canonical.coordination c USING (tenant_id, revision_id)"
        " WHERE r.tenant_id = %s AND r.home_scope = %s AND r.kind = ANY(%s)"
        " AND NOT EXISTS (SELECT 1 FROM canonical.tombstone t WHERE t.tenant_id = r.tenant_id"
        " AND t.logical_or_revision_id IN (r.revision_id, r.logical_id)) ORDER BY r.revision_id",
        (tenant, scope, list(KINDS))).fetchall()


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
        (tenant, seeds, seeds)))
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
    # Exposure is a group and cutoff, not an edge to individual releases.
    return conn.execute(
        """WITH affected_release AS (
             SELECT l.commit_position, g.group_id FROM canonical.release l
             JOIN LATERAL (SELECT group_id FROM canonical.session_group_history h
               WHERE h.tenant_id = l.tenant_id AND h.session_id = l.session_id
                 AND h.from_position <= l.commit_position
               ORDER BY h.from_position DESC LIMIT 1) g ON true
             WHERE l.tenant_id = %s AND l.released_revisions ?| %s)
           SELECT r.revision_id, r.home_scope, 'authored_descendant'
           FROM canonical.record r WHERE r.tenant_id = %s AND r.kind = ANY(%s)
             AND NOT (r.revision_id = ANY(%s))
             AND (r.prior_revision = ANY(%s)
               OR EXISTS (SELECT 1 FROM canonical.ancestry_edge a
               WHERE a.tenant_id = r.tenant_id AND a.child_revision = r.revision_id
                 AND (a.parent_ref = ANY(%s) OR (a.edge_kind = 'exposed_to_session_releases'
                      AND EXISTS (SELECT 1 FROM affected_release l
                        WHERE split_part(a.parent_ref, '@', 1) = 'releases:' || l.group_id
                          AND l.commit_position <= split_part(a.parent_ref, '@', 2)::bigint))))
               OR EXISTS (SELECT 1 FROM canonical.declaration d
                 WHERE d.tenant_id = r.tenant_id AND d.revision_id = r.revision_id
                   AND d.referent_ref = ANY(%s))
               OR EXISTS (SELECT 1 FROM canonical.checkpoint_reference cr
                 WHERE cr.tenant_id = r.tenant_id AND cr.child_revision = r.revision_id
                   AND cr.parent_ref = ANY(%s))
               OR EXISTS (SELECT 1 FROM canonical.rendering ren
                 WHERE ren.tenant_id = r.tenant_id AND ren.revision_id = r.revision_id
                   AND ren.edit_link_refs ?| %s)
               OR EXISTS (SELECT 1 FROM canonical.coordination c
                 WHERE c.tenant_id = r.tenant_id AND c.revision_id = r.revision_id AND c.key_ref = ANY(%s)))
           UNION
           SELECT c.revision_id, c.scope, 'decision_basis'
             FROM canonical.coordination c
             WHERE c.tenant_id = %s AND c.basis_records ?| %s
               AND NOT (c.revision_id = ANY(%s))
           ORDER BY 1, 3""",
        (tenant, refs, tenant, list(AUTHORED), refs, refs, refs, refs, refs, refs, refs,
         tenant, refs, refs))


def _admit(conn, tenant, caller, scope):
    row = conn.execute("SELECT owner FROM canonical.scope WHERE tenant_id = %s AND scope_id = %s",
                       (tenant, scope)).fetchone()
    if row is None:
        raise _absent()
    authz.require_scope(conn, caller, scope, "r")
    contained = authz.containment(conn, caller, scope)
    if contained is not None:
        raise UpmsError("scope_contained", restore_id=contained)


def snapshot(conn, committer, caller, home, selection):
    """Capture targets, visible effects, and the caller's rights needed to confirm."""
    tenant = committer.tenant_id
    scope = selection.get("scope", home)
    _admit(conn, tenant, caller, scope)
    population = _remaining(conn, tenant, scope)
    metadata = {ref: (kind, owner, tags, writer) for ref, kind, owner, tags, writer in population}
    scope_permission = authz.scope_rights(conn, caller.principal, scope)
    scope_grant = authz.session_grant(conn, caller.session_id, scope, caller.principal) if caller.session_id else None

    def rights(ref):
        kind, owner, tags, writer = metadata[ref]
        if kind == "rendering":
            return authz.rights_on(conn, caller, ref)
        if not authz.tags_allow(caller, tags):
            return set()
        return authz.record_rights(scope_permission, owner == caller.principal,
                                   caller.session_id, scope_grant, writer)
    if "revisions" in selection:
        selected = selection["revisions"]
        if any(ref not in metadata for ref in selected):
            raise _absent()
    else:
        selected = [ref for ref, in conn.execute(
            "SELECT revision_id FROM canonical.record WHERE tenant_id = %s AND home_scope = %s"
            " AND revision_id = ANY(%s) AND (%s::text IS NULL OR %s = ANY(restriction_tags))"
            " AND (%s::text IS NULL OR logical_id = %s) ORDER BY revision_id",
            (tenant, scope, list(metadata), selection.get("tag"), selection.get("tag"),
             selection.get("logical_id"), selection.get("logical_id")))]
        selected = [ref for ref in selected if "r" in rights(ref)]
    if not selected:
        raise _absent()
    for ref in selected:
        effective = rights(ref)
        if "r" not in effective:
            raise _absent()
        if ("w" if metadata[ref][1] == caller.principal else "c") not in effective:
            raise UpmsError("forbidden")
    affected = units(conn, committer, selected)
    rooms = max(0, graph.NODES - len(selected))
    selected_refs = set(selected)
    derived = [u for u in affected if u["ref"] not in selected_refs]
    displayed = derived[:rooms]
    rooms -= len(displayed)
    # The omitted frontier never narrows the barrier or sets an absent result.
    effects = (islice((row for row in _descendants(conn, tenant, [u["ref"] for u in affected[:graph.NODES]])
                       if authz.readable(conn, caller, row[0])), rooms) if rooms else ())
    visible = [("target", ref, scope, metadata[ref][0]) for ref in selected]
    visible.extend(("derived", u["ref"], u["scope"], u["kind"]) for u in displayed
                   if authz.readable(conn, caller, u["ref"]))
    visible.extend((role, ref, s, "input deleted") for ref, s, role in effects)
    # A cut flag may depend on facts the caller can see. Always disclose the
    # bound, but do not reveal that private effects consumed the budget.
    truncated = len(visible) >= graph.NODES
    scopes = sorted({scope, *(row[2] for row in visible)})
    bindings = []
    for s in scopes:
        permission = authz.scope_rights(conn, caller.principal, s)
        grant = authz.session_grant(conn, caller.session_id, s, caller.principal) if caller.session_id else None
        bindings.append([s, sorted(permission) if permission is not None else None, grant])
    targets = set(selected)
    bulk = is_bulk(selection, targets, set(metadata))
    if not bulk:
        # All selected targets passed the read check. One other readable record
        # is enough to rule out a whole-scope deletion.
        bulk = not any("r" in rights(ref) for ref in metadata if ref not in targets)
    return {"scope": scope, "selection": selection, "targets": selected, "units": affected, "bulk": bulk,
            "actor_session": caller.session_id,
            "visible": [list(item) for item in visible], "ancestry_truncated": truncated,
            "digest": _digest([selected, affected, visible, bindings, bulk])}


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
                            authorize=lambda txn: _admit(txn.conn, txn.tenant_id, caller, home), apply=apply)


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
    _admit(conn, tenant, _caller(caller.principal, caller.session_id), state["scope_id"])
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
        stored = committer.open_result(conn, identity)
    document = stored.get("preview") or stored.get("fresh_preview")
    if document is None:
        raise _absent()
    return preview_page(delivery, server_key, caller, home, connection_id, process_id, args,
                        "delete_preview", identity, document, changed="fresh_preview" in stored,
                        confirm_refusal=stored.get("error") == "preview_changed")


def preview_page(delivery, server_key, caller, home, connection_id, process_id, args, operation,
                 result_id, document, *, changed=False, historical=False, prior_token=None,
                 confirm_refusal=False):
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
    class_limit = CLASS_LIMITS["recall"] if caller.session_id else 1 << 30
    recovery = [{"tool": "upms_delete_preview",
                 "args": {"preview_ref": result_id, "max_content": CLASS_LIMITS["recall"], **task_args}}]
    confirm_refusal = confirm_refusal or (changed and operation == "delete_confirm")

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
            _admit(conn, tenant, caller, scope)
            if any(not authz.readable(conn, caller, ref) for _, ref, _, _ in rows):
                raise UpmsError("preview_changed")
        else:
            require_current(conn)

    def build(bound, release_id):
        issue = not historical
        with reads.read_snapshot(committer.conninfo) as conn:
            check(conn)
            if historical and prior_token is None:
                try:
                    require_current(conn)
                    issue = True  # the first delivery of the recorded preview, after a lost reply
                except UpmsError as error:
                    if error.code != "preview_changed":
                        raise

        def page(end, first=start):
            final = end == len(rows)
            body = {"status": "preview_changed" if changed else "preview", "bulk": document["bulk"],
                    "result_id": result_id,
                    "items": [{"effect": effect, "revision_id": ref, "kind_or_label": label}
                              for effect, ref, _, label in rows[first:end]],
                    "notice": NOTICE, "total": len(rows),
                    "ancestry_coverage": "bounded. Unreached derivatives are treated as affected."}
            if document.get("ancestry_truncated"):
                body["ancestry_coverage"] = "truncated. Unreached derivatives are treated as affected."
            if final and historical and prior_token is not None:
                body["confirmation_token"] = prior_token
            elif final and issue:
                extra = {"result": result_id, "release": release_id, "bulk": document["bulk"]}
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
            return render(body), DATA_NOTICE + "\n" + NOTICE, body

        # Bound the direct-entry frame before rendering it. For an unbounded direct
        # preview, measuring every growing prefix would repeatedly serialize the page.
        end = min(len(rows), start + 5000)
        if bound == 1 << 30:
            fitted = (end, page(end))
        else:
            fitted = reads.fit_page(delivery.sizer, bound, start, end, page)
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
            if end == len(rows) and issue:
                if historical:
                    require_current(txn.conn)
                if operation == "delete_confirm" and confirm_refusal:
                    saved = committer.open_result(txn.conn, result_id)
                    if saved.get("fresh_preview") is not None and "confirmation_token" not in saved:
                        saved["confirmation_token"] = body["confirmation_token"]
                        sealed = txn.seal(result_id, scope, "result", saved)
                        txn.conn.execute("UPDATE canonical.result_record SET sealed = %s"
                                         " WHERE tenant_id = %s AND result_id = %s AND sealed IS NOT NULL",
                                         (sealed, tenant, result_id))

        return Content(text, sorted({row[1] for row in rows[start:end]}),
                       "complete" if end == len(rows) else "cut", None,
                       {"total": len(rows), "returned": end - start}, next_calls, result=result, validate=validate,
                       error={"error": "preview_changed"} if confirm_refusal else None)

    return delivery.read(caller=caller, connection_id=connection_id, process_id=process_id,
                         operation=operation, class_limit=class_limit,
                         max_content=args.get("max_content"), task_ref=args.get("task_ref"),
                         scopes=scopes, home_scope=home, build=build,
                         budget_validate=lambda txn: check(txn.conn), deletion_preview_ref=result_id)


def _row(conn, tenant, deletion_id):
    with conn.cursor(row_factory=dict_row) as cur:
        row = cur.execute("SELECT * FROM canonical.deletion WHERE tenant_id = %s AND deletion_id = %s",
                          (tenant, deletion_id)).fetchone()
    if row is None or row["scope_id"] is None:
        raise _absent()
    return row


def work_row(conn, tenant, deletion_id):
    """The purge controller needs custody and progress, independent of target count."""
    with conn.cursor(row_factory=dict_row) as cur:
        return cur.execute(
            "SELECT deletion_id, state, commit_position, purged_position, custody_summary, surfaces,"
            " barrier_cutoff, attestations, rewrite_segments FROM canonical.deletion"
            " WHERE tenant_id = %s AND deletion_id = %s", (tenant, deletion_id)).fetchone()


def _status_access(conn, tenant, caller, row, *, cancel=False):
    if caller.session_id is not None and caller.session_id != row["actor_session"]:
        raise _absent()
    if caller.principal != row["principal"]:
        raise _absent()
    _admit(conn, tenant, caller, row["scope_id"])
    if cancel and caller.session_id is not None:
        grant = authz.session_grant(conn, caller.session_id, row["scope_id"], caller.principal)
        if not grant or not (grant.get("write_own") or grant.get("write_others") or grant.get("curate")):
            raise UpmsError("forbidden")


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
                            "effect_digest": state["digest"], "retained_exceptions": RETAINED,
                            "log_position": position, "preview_ref": state.get("preview_id")})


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
    cache = txn._committer.key_cache
    refs = [u["ref"] for u in targets]
    affected_segments = txn.conn.execute(
        """SELECT DISTINCT s.segment_id, s.scope_id FROM canonical.segment s JOIN canonical.record r
             ON r.tenant_id = s.tenant_id AND r.home_scope = s.scope_id
             AND r.commit_position BETWEEN s.first_position AND s.covered_watermark
             AND (s.span_ranges IS NULL OR s.span_ranges ? r.revision_id OR s.continuation->>0 = r.revision_id)
           WHERE s.tenant_id = %s AND s.state IN ('published','building')
             AND (r.revision_id = ANY(%s) OR (s.tier = 'A' AND EXISTS (
                  SELECT 1 FROM canonical.rendering ren WHERE ren.tenant_id = r.tenant_id
                  AND ren.revision_id = r.revision_id
                  AND (ren.of_revision = ANY(%s) OR ren.edit_link_refs ?| %s)))
                  OR (s.tier = 'E2' AND EXISTS (
                  SELECT 1 FROM canonical.declaration d WHERE d.tenant_id = r.tenant_id
                  AND d.revision_id = r.revision_id AND d.referent_ref = ANY(%s))))
           ORDER BY s.segment_id""", (txn.tenant_id, refs, refs, refs, refs)).fetchall()
    scopes.update(scope for _, scope in affected_segments)
    segments = [segment for segment, _ in affected_segments]
    for ref in {*refs, *scopes, *segments}:
        cache.drop_subject(ref)
    cutoff = release.fence(txn, sorted(scopes), actor).cutoff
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


def _fresh(conn, committer, caller, row):
    try:
        return snapshot(conn, committer, caller, row["scope_id"], row["selection"])
    except UpmsError as error:
        if error.code not in ("not_found_or_unauthorized", "forbidden", "scope_contained"):
            raise
        return None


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
                      "targets": fresh["targets"], "units": fresh["units"]}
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
            ids = []
        return Prepared(replay, ids, [], {}, replay["scope_id"])

    def preconditions_hold(self, conn, entry):
        return True

    def apply_live(self, txn, entry):
        state = entry["replayable_state"]
        caller = _caller(state["principal"], state["actor_session"])
        deletion_id = state["deletion_id"]
        if self.kind == "deletion_cancel":
            row = _row(txn.conn, txn.tenant_id, deletion_id)
            changed = state.get("reason_class") == "preview_changed"
            if row["state"] == "cancelled":
                return {"deletion_id": deletion_id, "status": "cancelled"}
            if row["state"] != "scheduled" or (not changed and txn.committed_at >= row["execute_at"]):
                raise UpmsError("deletion_too_late")
            fresh = _fresh(txn.conn, self.committer, caller, row) if changed else None
            if changed and fresh is not None and fresh["digest"] == state["digest"]:
                raise UpmsError("revision_conflict")
            self._cancel(txn, entry, "preview_changed" if changed else "requested")
            result = {"deletion_id": deletion_id, "status": "cancelled"}
            if changed:
                result.update(reason="preview_changed", fresh_preview=fresh)
            return result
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
        fresh = _fresh(txn.conn, self.committer, caller, state)
        if fresh is None or fresh["digest"] != state["digest"]:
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


def finish(ops, deletion_id, *, timeout=release.BARRIER_DEADLINE_SECONDS):
    """A committed restriction is pending until its durable log decision and its whole fence."""
    committer = ops.committer
    with reads.read_snapshot(committer.conninfo) as conn:
        row = _row(conn, committer.tenant_id, deletion_id)
    if row["barrier_ack_at"] is not None or row["state"] not in ("requested", "purge_failed"):
        return row["state"]
    decision = ops.log.resolved().get(row["log_position"])
    if decision is None or decision.body["kind"] != "commit":
        raise UpmsError("recovery_log_unavailable", pending=True, copy="local", reason="decision_missing")
    if decision.position in ops.log.pending:
        raise UpmsError("recovery_log_unavailable", pending=True, copy="offsite", reason="copy_pending")
    release.wait_for_senders(committer, row["barrier_cutoff"], deadline_seconds=timeout)
    committer.internal(lambda txn: txn.conn.execute(
        "UPDATE canonical.deletion SET state = CASE WHEN missed_target THEN 'purge_failed' ELSE 'serving_blocked' END,"
        " barrier_ack_at = %s WHERE tenant_id = %s AND deletion_id = %s AND barrier_ack_at IS NULL"
        " AND state IN ('requested','purge_failed')", (txn.committed_at, txn.tenant_id, deletion_id)))
    return "serving_blocked"


def seal_pending_receipt(committer, result_id):
    """Finish the protected result of a barrier committed during a KMS outage."""
    with reads.read_snapshot(committer.conninfo) as conn:
        row = conn.execute("SELECT deletion_receipt FROM canonical.result_record"
                           " WHERE tenant_id = %s AND result_id = %s",
                           (committer.tenant_id, result_id)).fetchone()
    if not row or row[0] is None:
        return

    def seal(txn):
        row = txn.conn.execute(
            "SELECT deletion_receipt FROM canonical.result_record WHERE tenant_id = %s AND result_id = %s",
            (txn.tenant_id, result_id)).fetchone()
        if row is None or row[0] is None:
            return
        receipt = row[0]
        scope = _row(txn.conn, txn.tenant_id, receipt["deletion_id"])["scope_id"]
        body = txn.seal(result_id, scope, "result", receipt)
        txn.conn.execute("UPDATE canonical.result_record SET sealed = %s, deletion_receipt = NULL"
                         " WHERE tenant_id = %s AND result_id = %s", (body, txn.tenant_id, result_id))

    committer.internal(seal)


REPLICA_SURFACES = ("mirror", "mirror_staging", "standby")


def _secondary_id(deletion_id, surface):
    import base64
    import hashlib

    digest = hashlib.sha256(f"upms/secondary-copy/{deletion_id}/{surface}".encode()).digest()
    return base64.b32encode(digest[:16]).decode("ascii").rstrip("=").lower()


def _physical_residual_attestable(committer, target):
    replica = committer.replica
    repository = replica.backups if replica is not None else None
    if target not in ("secondary", "primary_spool"):
        return False
    if repository is None or (target == "secondary" and not replica.active):
        return True
    return not repository.target_reachable(target)


def secondary_copies(conn, tenant, row, *, window=None):
    """A disable leaves custody behind until the corresponding verified purge or attestation."""
    from .replica import custody_window, disabled_standby_may_hold

    prior, verified_at, first_enable = custody_window(conn, tenant) if window is None else window
    created = _oldest_unit(row)
    if created is None or not disabled_standby_may_hold(created, prior, verified_at):
        return []
    purged = row["purged_position"]
    mirror_may_hold = (purged is None or purged >= first_enable) and created <= prior
    names = REPLICA_SURFACES if mirror_may_hold else ("standby",)
    surfaces = {s["surface"]: s for s in row["surfaces"]}
    attested = {a.get("copy") for a in row["attestations"] if a["kind"] == "attest_copy"}
    out = []
    for name in names:
        identity = _secondary_id(row["deletion_id"], name)
        verified = surfaces.get(name, {}).get("state") == "complete"
        basis = "verified_removal" if verified else "attested" if identity in attested else None
        out.append({"copy": identity, "kind": "secondary", "target": name, "may_exist": basis is None,
                    "state": "removed" if verified else "attested_destroyed" if basis else "unreachable",
                    "exit_basis": basis, "rotation_due": None})
    return out


def unit_secondary_copies(conn, tenant, subject, *, window=None):
    from .replica import custody_window

    window = custody_window(conn, tenant) if window is None else window
    if window[0] is None:
        return []
    ids = conn.execute("SELECT deletion_id FROM canonical.deletion_unit WHERE tenant_id = %s AND revision_id = %s",
                       (tenant, subject)).fetchall()
    return [copy for identity, in ids
            for copy in secondary_copies(conn, tenant, work_row(conn, tenant, identity), window=window)]


def _oldest_unit(row):
    summary = row.get("custody_summary")
    if summary is not None:
        return summary["created"]
    return min((unit["created"] for unit in row["units"]), default=None)


def _copies(conn, tenant, row):
    created = _oldest_unit(row)
    if created is None:
        created = row["commit_position"]
    summary = row.get("custody_summary")
    copy_until = row["purged_position"]
    if copy_until is not None and summary is not None:
        # A legacy row may have kept its wrapper past the last payload cleanup.
        copy_until = None if summary["legacy_pending"] else max(copy_until, summary["legacy_exit"] or 0)
    attested = {a.get("copy") for a in row["attestations"] if a["kind"] == "attest_copy"}
    backups = []
    for identity, kind, target, state, basis, due, may_exist, closure, current_at in conn.execute(
            """SELECT backup_id, kind, target, state, exit_basis, rotation_due, may_exist, closure, current_at
               FROM canonical.backup_inventory WHERE tenant_id = %s
                 AND ((kind = 'archive' AND lower(covered_positions) >= %s)
                    OR (kind <> 'archive' AND (upper_inf(covered_positions) OR upper(covered_positions) > %s)))
                 AND (%s::bigint IS NULL OR coalesce(key_rewrite_position, lower(covered_positions)) IS NULL
                        OR coalesce(key_rewrite_position, lower(covered_positions)) < %s)
               ORDER BY backup_id""", (tenant, created, created, copy_until, copy_until)):
        possible_before_attest = may_exist
        if kind != "archive" and identity in attested:
            state, basis, may_exist = "attested_destroyed", "attested", False
        item = {"copy": identity, "kind": kind, "target": target, "state": state, "exit_basis": basis,
                "rotation_due": _utc(due), "may_exist": may_exist if kind == "archive" else basis is None}
        if kind == "archive":
            item["closure"] = closure or {"closure": "unknown"}
            item["was_published"] = current_at is not None or possible_before_attest or basis == "attested"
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
            backups.append(copy)
    backups.extend(reconcile.source_copies(conn, tenant, created, copy_until))
    backups.extend(secondary_copies(conn, tenant, row))
    unresolved = [entry["restore_id"] for entry in restore_holds if entry["state"] == "open"]
    staging = [ref for ref, in conn.execute(
        "SELECT archive_id FROM upms_meta.archive_staging WHERE tenant_id = %s"
        " AND (cut IS NULL OR (cut >= %s AND (%s::bigint IS NULL OR cut < %s))) ORDER BY archive_id",
        (tenant, created, copy_until, copy_until))]
    return backups, unresolved, staging


def _archives_written(conn, tenant, row, backups):
    if any(item["kind"] in ("archive_residual", "archive_source") or item.get("was_published") for item in backups):
        return True
    created = _oldest_unit(row)
    if created is None:
        created = row["commit_position"]
    # The source archive is cut before recording its own publication. Its existence
    # can be known from the restore record even when it is absent from the inventory.
    return conn.execute(
        "SELECT 1 FROM canonical.restore_record WHERE tenant_id = %s AND archive_id IS NOT NULL"
        " AND backup_position >= %s AND (%s::bigint IS NULL OR backup_position < %s) LIMIT 1",
        (tenant, created, row["purged_position"], row["purged_position"])).fetchone() is not None


def copy_state(conn, tenant, row, *, restore_staging=False):
    if row["state"] == "complete":
        return "complete"
    backups, unresolved, staging = _copies(conn, tenant, row)
    if unresolved or staging or restore_staging or any(item["may_exist"] for item in backups):
        return row["state"]
    if row["state"] == "purged_live":
        return "managed_complete"
    if not _archives_written(conn, tenant, row, backups) or any(
            a["kind"] == "attest_no_outside_copies" for a in row["attestations"]):
        return "complete"
    return "managed_complete"


def _status(conn, tenant, caller, row, *, restore_staging=()):
    backups, unresolved, staging = _copies(conn, tenant, row)
    refs = [u["ref"] for u in row["units"]]
    receipts = [{"release_id": ref, "session_id": session, "state": state, "released_at": _utc(at)}
                for ref, session, state, at in conn.execute(
                    "SELECT r.release_id, r.session_id, rr.state, r.committed_at FROM canonical.release r"
                    " JOIN canonical.release_right rr USING (tenant_id, release_id)"
                    " WHERE r.tenant_id = %s AND r.principal = %s AND r.released_revisions ?| %s"
                    " AND rr.state IN ('sent', 'sending', 'uncertain', 'aborted')"
                    " AND (%s::text IS NULL OR r.session_id = %s) ORDER BY r.commit_position, r.release_id",
                    (tenant, caller.principal, refs, caller.session_id, caller.session_id))]
    surfaces = [dict(surface) for surface in row["surfaces"]]
    states = dict(conn.execute(
        "SELECT state, count(*) FROM canonical.key_inventory WHERE tenant_id = %s AND key_kind = 'unit_data'"
        " AND subject_ref = ANY(%s) GROUP BY state ORDER BY state", (tenant, refs)).fetchall())
    for surface in surfaces:
        if surface["surface"] == "keys":
            surface["versions"] = states
            surface["erasure_claimed"] = False
            if states and set(states) == {"destroyed"}:
                surface["state"] = "destroyed"
    config = conn.execute("SELECT replica_enabled FROM canonical.backup_config WHERE tenant_id = %s"
                          " ORDER BY revision_no DESC LIMIT 1", (tenant,)).fetchone()
    observed = {s["surface"] for s in surfaces}
    for copy in backups:
        if copy["kind"] == "secondary" and copy["target"] not in observed:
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
    if restore_staging:
        surfaces.extend({"surface": entry["kind"], "state": entry["state"]} for entry in restore_staging)
    outside = _archives_written(conn, tenant, row, backups) or unresolved or staging or restore_staging
    recorded_state = state = row["state"]
    copies_may_exist = bool(unresolved or staging or restore_staging or any(copy["may_exist"] for copy in backups))
    if state in ("managed_complete", "complete") and copies_may_exist:
        state = "purged_live"
    return {"deletion_id": row["deletion_id"], "state": state, "execute_at": _utc(row["execute_at"]),
            "recorded_state": recorded_state, "copies_may_exist": copies_may_exist,
            "serving_blocked_at": _utc(row["barrier_ack_at"]),
            "reason": row["reason_class"], "missed_target": row["missed_target"],
            "retained_exceptions": row["retained_exceptions"],
            "outside_notice": OUTSIDE if outside and state != "complete" else None}, {
                "surfaces": surfaces, "backups": backups, "archive_staging": staging,
                "unresolved_copies": unresolved, "releases": receipts, "attestations": row["attestations"]}


def status_page(delivery, server_key, caller, home, connection_id, process_id, args):
    from .restore_command import restore_custody

    committer = delivery.committer
    tenant = committer.tenant_id
    identity = args.get("deletion_id")
    if not is_id(identity):
        raise _absent()
    with reads.read_snapshot(committer.conninfo) as conn:
        row = _row(conn, tenant, identity)
        _status_access(conn, tenant, caller, row)
        scope = row["scope_id"]
        stored = (committer.open_result(conn, row["fresh_result_ref"])
                  if row["fresh_result_ref"] and args.get("fresh_preview") is True else {})
    if stored.get("fresh_preview") is not None:
        # Retrieve the scheduled cancellation's protected preview explicitly.
        if args.get("fresh_preview") is True:
            return preview_page(delivery, server_key, caller, home, connection_id, process_id, args,
                                "deletion_status", row["fresh_result_ref"], stored["fresh_preview"], changed=True)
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

    def projection(conn):
        current = _row(conn, tenant, identity)
        _status_access(conn, tenant, caller, current)
        custody = restore_custody(committer.data_dir) if committer.data_dir else ()
        return _status(conn, tenant, caller, current, restore_staging=custody)

    def build(bound, release_id):
        with reads.read_snapshot(committer.conninfo) as conn:
            summary, categories = projection(conn)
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
            return render(body), DATA_NOTICE + "\nDeletion " + summary["state"], body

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

        return Content(text, [], "cut" if body["continuation_token"] else "complete", None,
                       {"total": len(entries), "returned": end - start}, calls, result=result, validate=validate)

    return delivery.read(caller=caller, connection_id=connection_id, process_id=process_id,
                         operation="deletion_status", class_limit=class_limit,
                         max_content=args.get("max_content"), task_ref=args.get("task_ref"),
                         scopes=[scope], home_scope=home, build=build)


def scheduled(conn, tenant):
    return [{"deletion_id": identity, "execute_at": _utc(at)} for identity, at in conn.execute(
        "SELECT deletion_id, execute_at FROM canonical.deletion WHERE tenant_id = %s AND state = 'scheduled'"
        " ORDER BY execute_at, deletion_id", (tenant,))]


class Attestation:
    kind = "attestation"

    def __init__(self, tenant):
        self.tenant = tenant
        self.reconcile = reconcile.Attestations(tenant)

    def validate(self, args):
        if args.get("kind") == "attest_continuity":
            from .restore import Continuity

            return Continuity.validate(args)
        if args.get("kind") in reconcile.KINDS:
            return self.reconcile.validate(args)
        if (set(args) - {"kind", "deletion_id", "copy"} or not is_id(args.get("deletion_id"))
                or args.get("kind") not in ("attest_copy", "attest_no_outside_copies")
                or (args["kind"] == "attest_copy" and not is_id(args.get("copy")))
                or (args["kind"] != "attest_copy" and "copy" in args)):
            raise UpmsError("plan_invalid", reason="attestation")
        return args

    def authorize(self, conn, principal, state):
        from .backup import _owner

        if state["kind"] == "attest_continuity":
            if principal != _owner(conn, self.tenant):
                raise UpmsError("forbidden")
            return
        if state["kind"] in reconcile.KINDS:
            return self.reconcile.authorize(conn, principal, state)
        row = _row(conn, self.tenant, state["deletion_id"])
        if _owner(conn, self.tenant) != principal or row["principal"] != principal:
            raise _absent()

    def prepare(self, conn, principal, state):
        if state["kind"] == "attest_continuity":
            from .restore import Continuity

            return Continuity.prepare(conn, self.tenant, state)
        if state["kind"] in reconcile.KINDS:
            return self.reconcile.prepare(conn, principal, state)
        row = _row(conn, self.tenant, state["deletion_id"])
        return Prepared(state, [], [], {}, row["scope_id"])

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
            if held["kind"] == "physical_residual" and not _physical_residual_attestable(txn._committer, held["target"]):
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
        if item not in row["attestations"]:
            txn.conn.execute("UPDATE canonical.deletion SET attestations = attestations || %s"
                             " WHERE tenant_id = %s AND deletion_id = %s",
                             (Jsonb([item]), self.tenant, state["deletion_id"]))
