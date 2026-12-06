"""Canonical revision history and evidence under the recorded release path."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import timezone

from . import authz, canonical, coordination, escalation, graph, lifecycle, overview, reads, release, restore_coverage, tokens
from .delivery import CLASS_LIMITS, DATA_NOTICE, Content, NothingFits, render
from .errors import UpmsError
from .ids import is_id

PRIVATE = "private source"
NOT_SERVED = "not_served_in_slice"
OPTIONS = {"detail", "max_content", "task_ref", "continuation_token", "min_position"}


def get(delivery, store, server_key, *, caller, connection_id, process_id, args, home_scope, operation):
    committer = delivery.committer
    tenant = committer.tenant_id
    history = operation == "get_history"
    field = "logical_id" if history else "item"
    identity = args.get(field)
    if set(args) - {field, *OPTIONS} or args.get("detail") not in (None, *reads.LAYERS):
        raise UpmsError("plan_invalid", reason="argument")
    if not is_id(identity):
        raise UpmsError("not_found_or_unauthorized")
    detail = reads.served_layer(args.get("detail"), reads.LAYERS, "index") if history else "full"
    minimum = args.get("min_position")
    if minimum is not None:
        minimum = tokens.verify(server_key, minimum, kind="snapshot", tenant=tenant,
                                principal=caller.principal).position
    caller = authz.Caller(caller.principal, caller.session_id, "inspection")
    selection = [operation, identity, detail, args.get("task_ref")]
    next_base = {field: identity, "detail": detail}
    if args.get("task_ref") is not None:
        next_base["task_ref"] = args["task_ref"]
    class_limit = CLASS_LIMITS["recall"]
    recovery = {**next_base, "max_content": class_limit}
    start, fingerprint = 0, None
    if args.get("continuation_token") is not None:
        token = tokens.verify(server_key, args["continuation_token"], kind="continuation",
                              tenant=tenant, principal=caller.principal, bind=caller.session_id)
        extra = token.extra or {}
        previous = extra.get("selection")
        legacy_evidence = not history and previous == [operation, identity, "index", args.get("task_ref")]
        if (previous != selection and not legacy_evidence) or type(extra.get("start")) is not int:
            raise UpmsError("position_unsatisfied", reason="token")
        start, fingerprint = extra["start"], extra.get("fingerprint")
    with reads.read_snapshot(committer.conninfo) as conn:
        scopes = reads.readable_scopes(conn, tenant, caller)
        if not scopes:
            authz.require_record_scope(conn, caller, home_scope)
            scopes = [home_scope]

    def build(bound, release_id):
        with reads.read_snapshot(committer.conninfo) as conn:
            support = set()

            def visible(ref, refs):
                if is_id(ref) and authz.deleted_link(conn, caller, ref):
                    return "input deleted"
                if not is_id(ref) or not authz.readable(conn, caller, ref):
                    return PRIVATE
                refs.add(ref)
                return ref

            position, = conn.execute("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                                     (tenant,)).fetchone()
            snapshot = tokens.issue(server_key, kind="snapshot", tenant=tenant, principal=caller.principal,
                                    scopes=scopes, position=position)
            if minimum is not None and position < minimum:
                raise UpmsError("position_unsatisfied", position=snapshot)
            epochs = conn.execute(
                "SELECT scope_id, evidence_epoch, barrier_epoch FROM canonical.epoch WHERE tenant_id = %s"
                " AND scope_id = ANY(%s) ORDER BY scope_id", (tenant, scopes)).fetchall()
            restore_lines = restore_coverage.required(restore_coverage.gap_lines, conn, tenant)
            if history:
                rows = _revisions(conn, committer, store, caller, identity, detail)
            else:
                authz.require(conn, caller, identity, "r")
                support.add(identity)
                logical, = conn.execute("SELECT logical_id FROM canonical.record WHERE tenant_id = %s"
                                        " AND revision_id = %s", (tenant, identity)).fetchone()
                rows = _evidence(conn, committer, caller, identity, visible)
        digest = hashlib.sha256(canonical.dumps([row for row, *_ in rows])).hexdigest()
        if fingerprint is not None and fingerprint != digest:
            raise UpmsError("position_unsatisfied", reason="history_changed")
        name = "revisions" if history else "evidence"

        served_detail = detail
        served_selection = selection

        def page(end, first=start, projected=None):
            projected = rows if projected is None else projected
            selected = [row for row, *_ in projected[first:end]]
            body = {name: selected, "snapshot": snapshot, "release_record_ref": release_id}
            body["logical_id"] = identity if history else logical
            next_calls = []
            if end < len(projected):
                continuation = tokens.issue(
                    server_key, kind="continuation", tenant=tenant, principal=caller.principal, scopes=scopes,
                    bind=caller.session_id, position=position,
                    extra={"selection": served_selection, "start": end, "fingerprint": digest})
                body["continuation_token"] = continuation
                next_calls = [{"tool": "upms_" + operation,
                               "args": {**next_base, "detail": served_detail,
                                        "continuation_token": continuation}}]
            if restore_lines:
                body["restore_coverage"] = restore_lines
            return render(body), DATA_NOTICE + "\n" + "\n".join([*restore_lines, *map(render, selected)]), next_calls

        fitted = reads.fit_page(delivery.sizer, bound, start, len(rows), page)
        if fitted is None and history and detail != "index" and start and escalation.grant.get() is not None:
            # The authorized cursor has already validated its original projection. Try the
            # smaller layer at that same row, and bind any new continuation to that layer.
            with reads.read_snapshot(committer.conninfo) as conn:
                index_rows = _revisions(conn, committer, store, caller, identity, "index")
            if [row["revision_id"] for row, *_ in index_rows] != [row["revision_id"] for row, *_ in rows]:
                raise UpmsError("position_unsatisfied", reason="history_changed")
            served_detail = "index"
            served_selection = [operation, identity, served_detail, args.get("task_ref")]
            digest = hashlib.sha256(canonical.dumps([row for row, *_ in index_rows])).hexdigest()
            rows = index_rows
            fitted = reads.fit_page(delivery.sizer, bound, start, len(rows), page)
        if fitted is None:
            retry = dict(recovery)
            need = reads.first_page_size(delivery.sizer, len(rows), lambda end: page(end, 0))
            remaining = delivery.remaining(caller, delivery.allowance(caller, args.get("task_ref")))
            row = reads.later_page_size(delivery.sizer, start, len(rows), page)
            limit = class_limit if remaining is None else min(class_limit, remaining)
            if history and detail != "index" and (need > limit or row > limit):
                with reads.read_snapshot(committer.conninfo) as conn:
                    index_rows = _revisions(conn, committer, store, caller, identity, "index")
                index_need = reads.first_page_size(
                    delivery.sizer, len(index_rows), lambda end: page(end, 0, index_rows))
                index_row = reads.later_page_size(
                    delivery.sizer, start, len(index_rows), lambda end: page(end, start, index_rows))
                need, row = index_need, index_row
                retry["detail"] = "index"
            raise NothingFits([{"tool": "upms_" + operation, "args": retry}], minimum=need, later_minimum=row)
        end, (result, text, next_calls) = fitted
        refs = support | {ref for _, used, *_ in rows[start:end] for ref in used}
        spans = ([span for _, _, shown in rows[start:end] for span in shown] if history else
                 [(identity, *row["bytes"]) for row, _ in rows[start:end] if row["kind"] == "span"])
        return Content(text, sorted(refs), "cut" if next_calls else "complete", served_detail,
                       {"returned": end - start, "remaining": len(rows) - end}, next_calls,
                       result=result, spans=spans, validate=lambda txn: overview._accounting_check(txn, scopes, epochs))

    return delivery.read(caller=caller, connection_id=connection_id, process_id=process_id, operation=operation,
                         class_limit=class_limit, max_content=args.get("max_content"),
                         task_ref=args.get("task_ref"), scopes=scopes, home_scope=home_scope, build=build)


def _revisions(conn, committer, store, caller, logical, detail):
    tenant = committer.tenant_id
    revisions = conn.execute(
        "SELECT revision_id, kind, committed_at FROM canonical.record WHERE tenant_id = %s AND logical_id = %s"
        " ORDER BY commit_position, revision_id", (tenant, logical)).fetchall()
    readable = {rev for rev, _, _ in revisions if authz.readable(conn, caller, rev)}
    deleted = {rev for rev, _, _ in revisions if rev not in readable and authz.deleted_link(conn, caller, rev)}
    if not readable and not deleted:
        raise UpmsError("not_found_or_unauthorized")
    rows = []
    for rev, kind, at in revisions:
        if rev not in readable and rev not in deleted:
            continue
        used = {rev} if rev in readable else set()
        spans = []
        item = {"revision_id": rev, "kind": kind, "committed_at": at.astimezone(timezone.utc).isoformat(),
                "controls": []}
        content = _body(conn, committer, store, caller, rev, kind) if detail != "index" and rev in readable else Body()
        deletions = [{"state": state, "time": when.astimezone(timezone.utc).isoformat()}
                     for request, state, when in conn.execute(
                         "SELECT d.request_ref, d.state, d.committed_at FROM canonical.deletion d"
                         " JOIN canonical.control c ON (c.tenant_id, c.revision_id) = (d.tenant_id, d.request_ref)"
                         " WHERE d.tenant_id = %s AND c.target_refs @> jsonb_build_array(%s::text)"
                         " ORDER BY d.commit_position, d.deletion_id", (tenant, rev))
                     if authz.readable(conn, caller, request) or rev in deleted]
        if deletions:
            item["deletions"] = deletions
        if rev in deleted:
            item["status"] = "deleted"
            rows.append((item, used, spans))
            continue
        controls = conn.execute(
            "SELECT revision_id, control_kind, state, reason_class, replacement_ref, committed_at, language_tag"
            " FROM canonical.control WHERE tenant_id = %s AND target_refs @> jsonb_build_array(%s::text)"
            " ORDER BY commit_position, revision_id", (tenant, rev)).fetchall()
        item["status"] = "redacted" if lifecycle.redacted(conn, tenant, rev) else (
            "suppressed" if lifecycle.suppressed(conn, tenant, rev) else (
                "corrected" if any(k == "correction" and mode != "language_tag" for _, k, _, mode, *_ in controls) else "active"))
        if content.availability is not None:
            item["availability"] = content.availability
        if detail == "full":
            if kind not in ("event", "coordination"):
                item["body"] = NOT_SERVED
            if content.text is not None:
                item["text"] = content.text
                if content.byte_addressable:
                    spans.append((rev, 0, len(content.text.encode("utf-8"))))
            if content.refs is not None:
                item["refs"] = content.refs
            if content.decision is not None:
                item["decision"] = content.decision
                used.update(content.support)
        for control, control_kind, state, mode, replacement, stamp, language_tag in controls:
            if not authz.readable(conn, caller, control):
                continue
            used.add(control)
            row = {"control_id": control, "kind": control_kind, "state": state,
                   "time": stamp.astimezone(timezone.utc).isoformat()}
            if mode:
                row["mode"] = mode
            if language_tag is not None:
                actor, = conn.execute("SELECT owner FROM canonical.record WHERE revision_id=%s", (control,)).fetchone()
                detected = conn.execute(
                    "SELECT language_detection FROM canonical.span WHERE tenant_id=%s AND revision_id=%s AND span_no=%s",
                    (tenant, rev, language_tag["span"])).fetchone()
                row["language_tag"] = dict(language_tag, source=actor, detected=detected[0] if detected else None)
            if replacement:
                if replacement in readable:
                    used.add(replacement)
                    row["replacement"] = replacement
                    if detail == "excerpt":
                        new = _body(conn, committer, store, caller, replacement, kind)
                        row["changes"] = _comparison(content, new, used)
                        spans.extend(_changed_spans(content, new, rev, replacement, row["changes"]))
                else:
                    label = restore_coverage.missing_reference(conn, tenant, replacement, "replacement")
                    row["replacement"] = label or PRIVATE
            elif mode == "retraction" and detail == "excerpt" and (content.text is not None or content.availability):
                empty = Body(text="")
                row["changes"] = _comparison(content, empty, used)
                spans.extend(_changed_spans(content, empty, rev, None, row["changes"]))
            item["controls"].append(row)
        rows.append((item, used, spans))
    return rows


@dataclass(frozen=True)
class Body:
    text: str | None = None
    availability: str | None = None
    decision: dict | None = None
    support: tuple[str, ...] = ()
    refs: str | None = None
    byte_addressable: bool = False


def _changed_spans(old, new, revision, replacement, changes):
    offset = changes.get("offset", 0)
    result = []
    for name, body, ref in (("old", old, revision), ("new", new, replacement)):
        if body.byte_addressable and changes[name]:
            start = len(body.text[:offset].encode("utf-8"))
            result.append((ref, start, start + len(changes[name].encode("utf-8"))))
    return result


def _comparison(old, new, used):
    changes = _changed(old.text, new.text)
    for side, body in (("old", old), ("new", new)):
        if body.availability is not None:
            changes[f"{side}_availability"] = body.availability
        if body.refs is not None:
            changes[f"{side}_refs"] = body.refs
        if body.decision is not None:
            changes[f"{side}_decision"] = body.decision
            used.update(body.support)
    return changes


def _changed(old, new):
    if old is None or new is None:
        return {"old": old, "new": new}
    # A bounded linear comparison of the changed region. The output is in
    # Unicode characters, with the exact UTF-8 text retained on both sides.
    prefix = 0
    while prefix < min(len(old), len(new)) and old[prefix] == new[prefix]:
        prefix += 1
    end = 0
    while end < min(len(old), len(new)) - prefix and old[-end - 1] == new[-end - 1]:
        end += 1
    return {"offset": prefix, "old": old[prefix:len(old) - end], "new": new[prefix:len(new) - end]}


def _body(conn, committer, store, caller, rev, kind):
    historical = authz.Caller(caller.principal, caller.session_id, "history")
    if not authz.readable(conn, historical, rev):
        return Body()
    try:
        if kind == "event":
            target = reads.target(conn, historical, committer.tenant_id, rev)
            raw = reads._text(committer, store, target)
            if target.channel == "task_checkpoint":
                from . import checkpoint
                document = checkpoint.project(conn, committer, store, historical, rev, check=lambda: None)[1]
                # History shows the checkpoint's authored text with reference lists omitted.
                for field in checkpoint.REF_LISTS:
                    document.pop(field, None)
                for work in document["confirmed_work"]:
                    work.pop("evidence_refs", None)
                return Body(text=render(document), refs=NOT_SERVED)
            return Body(text=raw.decode("utf-8"), byte_addressable=True)
        if kind == "coordination":
            sealed, status, decision_kind, decider, authority, interval, basis = conn.execute(
                "SELECT sealed, decision_status, decision_kind, decider, authority_basis_ref,"
                " effective_interval, basis_records FROM canonical.coordination WHERE tenant_id = %s"
                " AND revision_id = %s", (committer.tenant_id, rev)).fetchone()
            doc = coordination._open(conn, committer, rev, "coordination", sealed)
            if status is None:
                return Body(text=doc["value"])
            fields, support = coordination.decision_projection(
                conn, committer.tenant_id, doc, lambda ref: authz.readable(conn, caller, ref),
                kind=decision_kind, status=status, decider=decider, authority=authority, interval=interval, basis=basis,
                deleted=lambda ref: authz.deleted_link(conn, caller, ref))
            return Body(text=doc["value"], decision=fields, support=tuple(support))
    except UpmsError as error:
        if error.code != "payload_unavailable":
            raise
        return Body(availability=error.code)
    return Body()


def _evidence(conn, committer, caller, revision, visible):
    tenant = committer.tenant_id
    rows = []
    if not lifecycle.redacted(conn, tenant, revision):
        for number, start, end, cls, language in conn.execute(
                "SELECT span_no, byte_start, byte_end, source_class, language FROM canonical.span"
                " WHERE tenant_id = %s AND revision_id = %s ORDER BY span_no", (tenant, revision)):
            rows.append(({"kind": "span", "span": number, "bytes": [start, end],
                          "source_class": cls, "language": language}, ()))
        for number, kind, referent, sealed in conn.execute(
                "SELECT declaration_no, declaration_kind, referent_ref, sealed FROM canonical.declaration"
                " WHERE tenant_id = %s AND revision_id = %s ORDER BY declaration_no", (tenant, revision)):
            refs = set()
            endpoint = visible(referent, refs) if referent is not None else None
            item = {"kind": "declaration", "declaration_kind": kind, "referent": endpoint}
            if endpoint not in (PRIVATE, "input deleted"):
                try:
                    item.update(coordination._open(conn, committer, revision, f"declaration:{number}", sealed))
                except UpmsError as error:
                    if error.code != "payload_unavailable":
                        raise
                    item["availability"] = error.code
            rows.append((item, refs))
    remaining = graph.NODES
    truncated = False
    for kind, other, direction in conn.execute(
            "SELECT edge_kind, parent_ref, 'parent' FROM canonical.ancestry_edge"
            " WHERE tenant_id = %s AND child_revision = %s"
            " UNION ALL SELECT edge_kind, child_revision, 'child' FROM canonical.ancestry_edge"
            " WHERE tenant_id = %s AND parent_ref = %s"
            " UNION ALL SELECT 'prior_revision', prior_revision, 'parent' FROM canonical.record"
            " WHERE tenant_id = %s AND revision_id = %s AND prior_revision IS NOT NULL"
            " UNION ALL SELECT 'prior_revision', revision_id, 'child' FROM canonical.record"
            " WHERE tenant_id = %s AND prior_revision = %s ORDER BY 3, 1, 2 LIMIT %s",
            (tenant, revision, tenant, revision, tenant, revision, tenant, revision, remaining + 1)):
        if remaining == 0:
            truncated = True
            break
        remaining -= 1
        refs = set()
        endpoint = visible(other, refs)
        if kind == "exposed_to_session_releases" and direction == "parent":
            group, separator, cutoff = other.removeprefix("releases:").rpartition("@")
            if separator and cutoff.isdigit():
                covered = release.releases_covered(conn, group, int(cutoff), tenant, limit=remaining + 1)
                if len(covered) > remaining:
                    truncated = True
                    covered = covered[:remaining]
                remaining -= len(covered)
                affected = [ref for (ref,) in conn.execute(
                    "SELECT DISTINCT t.logical_or_revision_id FROM canonical.tombstone t"
                    " JOIN canonical.release l ON l.tenant_id = t.tenant_id"
                    " AND l.released_revisions ? t.logical_or_revision_id"
                    " WHERE t.tenant_id = %s AND l.release_id = ANY(%s)",
                    (tenant, covered))]
                if any(authz.deleted_link(conn, caller, ref) for ref in affected):
                    endpoint = "input deleted"
        rows.append(({"kind": kind, "direction": direction, "endpoint": endpoint}, refs))
    for link, in conn.execute(
            "SELECT DISTINCT link.ref FROM canonical.rendering ren,"
            " jsonb_array_elements_text(ren.edit_link_refs) link(ref)"
            " WHERE ren.tenant_id = %s AND ren.revision_id = %s ORDER BY link.ref LIMIT %s",
            (tenant, revision, remaining + 1)):
        if remaining == 0:
            truncated = True
            break
        remaining -= 1
        refs = set()
        rows.append(({"kind": "rendering_link", "endpoint": visible(link, refs)}, refs))
    for ref, span in conn.execute("SELECT revision_id, of_span FROM canonical.rendering WHERE tenant_id = %s"
                                  " AND of_revision = %s ORDER BY revision_id LIMIT %s",
                                  (tenant, revision, remaining + 1)):
        if remaining == 0:
            truncated = True
            break
        remaining -= 1
        refs = set()
        endpoint = visible(ref, refs)
        item = {"kind": "rendering", "endpoint": endpoint}
        if endpoint != PRIVATE:
            item["span"] = span
            item["status"] = "active" if authz.readable(
                conn, authz.Caller(caller.principal, caller.session_id), ref) else "inactive"
        rows.append((item, refs))
    if truncated:
        rows.append(({"kind": "ancestry_coverage", "state": "truncated"}, ()))
    return rows
