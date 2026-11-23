"""Canonical revision history and evidence under the recorded release path."""
from __future__ import annotations

import hashlib

from . import authz, canonical, coordination, lifecycle, overview, reads, tokens
from .delivery import CLASS_LIMITS, DATA_NOTICE, Content, NothingFits, render
from .errors import UpmsError
from .ids import is_id

PRIVATE = "private source"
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
    detail = reads.served_layer(args.get("detail"), reads.LAYERS if history else ("full",), "index")
    minimum = args.get("min_position")
    if minimum is not None:
        minimum = tokens.verify(server_key, minimum, kind="snapshot", tenant=tenant,
                                principal=caller.principal).position
    caller = authz.Caller(caller.principal, caller.session_id, "inspection")
    selection = [operation, identity, detail, args.get("task_ref")]
    start, fingerprint = 0, None
    if args.get("continuation_token") is not None:
        token = tokens.verify(server_key, args["continuation_token"], kind="continuation",
                              tenant=tenant, principal=caller.principal, bind=caller.session_id)
        extra = token.extra or {}
        if extra.get("selection") != selection or type(extra.get("start")) is not int:
            raise UpmsError("position_unsatisfied", reason="token")
        start, fingerprint = extra["start"], extra.get("fingerprint")
    with reads.read_snapshot(committer.conninfo) as conn:
        scopes = reads.readable_scopes(conn, tenant, caller)
        if not scopes:
            authz.require_scope(conn, caller, home_scope, "r")
            scopes = [home_scope]

    def build(bound, release_id):
        with reads.read_snapshot(committer.conninfo) as conn:
            support = set()

            def visible(ref, refs):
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
            if history:
                rows = _revisions(conn, committer, store, caller, identity, detail)
            else:
                authz.require(conn, caller, identity, "r")
                support.add(identity)
                logical, = conn.execute("SELECT logical_id FROM canonical.record WHERE tenant_id = %s"
                                        " AND revision_id = %s", (tenant, identity)).fetchone()
                rows = _evidence(conn, committer, caller, identity, visible)
        digest = hashlib.sha256(canonical.dumps([row for row, _ in rows])).hexdigest()
        if fingerprint is not None and fingerprint != digest:
            raise UpmsError("position_unsatisfied", reason="history_changed")
        name = "revisions" if history else "evidence"
        next_base = {field: identity, "detail": detail}
        if args.get("task_ref") is not None:
            next_base["task_ref"] = args["task_ref"]

        def page(end):
            next_calls = []
            if end < len(rows):
                continuation = tokens.issue(
                    server_key, kind="continuation", tenant=tenant, principal=caller.principal, scopes=scopes,
                    bind=caller.session_id, position=position,
                    extra={"selection": selection, "start": end, "fingerprint": digest})
                next_calls = [{"tool": "upms_" + operation,
                               "args": {**next_base, "continuation_token": continuation}}]
            selected = [row for row, _ in rows[start:end]]
            body = {name: selected, "snapshot": snapshot, "release_record_ref": release_id}
            body["logical_id"] = identity if history else logical
            return render(body), DATA_NOTICE + "\n" + "\n".join(map(render, selected)), next_calls

        fitted = reads.fit_page(delivery.sizer, bound, start, len(rows), page)
        if fitted is None:
            retry = {**next_base, "max_content": CLASS_LIMITS["recall"]}
            if args.get("continuation_token"):
                retry["continuation_token"] = args["continuation_token"]
            if history and bound == CLASS_LIMITS["recall"] and detail != "index":
                retry.pop("continuation_token", None)
                retry["detail"] = "index"
            raise NothingFits([{"tool": "upms_" + operation, "args": retry}])
        end, (result, text, next_calls) = fitted
        refs = support | {ref for _, used in rows[start:end] for ref in used}
        return Content(text, sorted(refs), "cut" if next_calls else "complete", detail,
                       {"returned": end - start, "remaining": len(rows) - end}, next_calls,
                       result=result, validate=lambda txn: overview._accounting_check(txn, scopes, epochs))

    return delivery.read(caller=caller, connection_id=connection_id, process_id=process_id, operation=operation,
                         class_limit=CLASS_LIMITS["recall"], max_content=args.get("max_content"),
                         task_ref=args.get("task_ref"), scopes=scopes, home_scope=home_scope, build=build)


def _revisions(conn, committer, store, caller, logical, detail):
    tenant = committer.tenant_id
    revisions = conn.execute(
        "SELECT revision_id, kind, committed_at FROM canonical.record WHERE tenant_id = %s AND logical_id = %s"
        " ORDER BY commit_position, revision_id", (tenant, logical)).fetchall()
    readable = {rev for rev, _, _ in revisions if authz.readable(conn, caller, rev)}
    if not readable:
        raise UpmsError("not_found_or_unauthorized")
    rows = []
    for rev, kind, at in revisions:
        if rev not in readable:
            continue
        used = {rev}
        item = {"revision_id": rev, "kind": kind, "committed_at": at.isoformat(), "controls": []}
        content = _body(conn, committer, store, caller, rev, kind) if detail != "index" else None
        controls = conn.execute(
            "SELECT revision_id, control_kind, state, reason_class, replacement_ref, committed_at"
            " FROM canonical.control WHERE tenant_id = %s AND target_refs @> jsonb_build_array(%s::text)"
            " ORDER BY commit_position, revision_id", (tenant, rev)).fetchall()
        item["status"] = "redacted" if lifecycle.redacted(conn, tenant, rev) else (
            "suppressed" if lifecycle.suppressed(conn, tenant, rev) else (
                "corrected" if any(k == "correction" for _, k, *_ in controls) else "active"))
        if detail == "full" and content is not None:
            item["text"] = content
        for control, control_kind, state, mode, replacement, stamp in controls:
            if not authz.readable(conn, caller, control):
                continue
            used.add(control)
            row = {"control_id": control, "kind": control_kind, "state": state, "time": stamp.isoformat()}
            if mode:
                row["mode"] = mode
            if replacement:
                if replacement in readable:
                    used.add(replacement)
                    row["replacement"] = replacement
                    if detail == "excerpt":
                        new = _body(conn, committer, store, caller, replacement, kind)
                        row["changes"] = _changed(content, new)
                else:
                    row["replacement"] = PRIVATE
            elif mode == "retraction" and detail == "excerpt" and content is not None:
                row["changes"] = _changed(content, "")
            item["controls"].append(row)
        rows.append((item, used))
    return rows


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
    if not authz.readable(conn, authz.Caller(caller.principal, caller.session_id, "history"), rev):
        return None
    try:
        if kind == "event":
            historical = authz.Caller(caller.principal, caller.session_id, "history")
            target = reads.target(conn, historical, committer.tenant_id, rev)
            raw = reads._text(committer, store, target)
            if target.channel == "task_checkpoint":
                from . import checkpoint
                document = checkpoint.project(conn, committer, store, historical, rev, check=lambda: None)[1]
                # The checkpoint's independently protected endpoints belong to
                # get_evidence; history of the checkpoint shows its authored text.
                for field in checkpoint.REF_LISTS:
                    document.pop(field, None)
                for work in document["confirmed_work"]:
                    work.pop("evidence_refs", None)
                return render(document)
            return raw.decode("utf-8")
        if kind == "coordination":
            sealed, = conn.execute("SELECT sealed FROM canonical.coordination WHERE tenant_id = %s"
                                   " AND revision_id = %s", (committer.tenant_id, rev)).fetchone()
            return coordination._open(conn, committer, rev, "coordination", sealed)["value"]
    except UpmsError as error:
        if error.code != "payload_unavailable":
            raise
    return None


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
            if endpoint != PRIVATE:
                try:
                    item.update(coordination._open(conn, committer, revision, f"declaration:{number}", sealed))
                except UpmsError as error:
                    if error.code != "payload_unavailable":
                        raise
                    item["availability"] = error.code
            rows.append((item, refs))
    for kind, other, direction in conn.execute(
            "SELECT edge_kind, parent_ref, 'parent' FROM canonical.ancestry_edge"
            " WHERE tenant_id = %s AND child_revision = %s"
            " UNION ALL SELECT edge_kind, child_revision, 'child' FROM canonical.ancestry_edge"
            " WHERE tenant_id = %s AND parent_ref = %s"
            " UNION ALL SELECT 'prior_revision', prior_revision, 'parent' FROM canonical.record"
            " WHERE tenant_id = %s AND revision_id = %s AND prior_revision IS NOT NULL"
            " UNION ALL SELECT 'prior_revision', revision_id, 'child' FROM canonical.record"
            " WHERE tenant_id = %s AND prior_revision = %s ORDER BY 3, 1, 2",
            (tenant, revision, tenant, revision, tenant, revision, tenant, revision)):
        refs = set()
        rows.append(({"kind": kind, "direction": direction, "endpoint": visible(other, refs)}, refs))
    for ref, span in conn.execute("SELECT revision_id, of_span FROM canonical.rendering WHERE tenant_id = %s"
                                  " AND of_revision = %s ORDER BY revision_id", (tenant, revision)):
        refs = set()
        endpoint = visible(ref, refs)
        item = {"kind": "rendering", "endpoint": endpoint}
        if endpoint != PRIVATE:
            item["span"] = span
            item["status"] = "active" if authz.readable(
                conn, authz.Caller(caller.principal, caller.session_id), ref) else "inactive"
        rows.append((item, refs))
    return rows
