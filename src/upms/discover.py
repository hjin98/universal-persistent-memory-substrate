"""``discover{filters}``: the broad step of stepwise discovery (D4 0.51 §10.7; annex R14 item 1).

It returns, over the caller's eligible population and under the request's filters:

- **counts of eligible records** by scope, month of commit time and record kind, each with its
  unit (``record``) and the snapshot it counted (D-117). They are computed from E0, the canonical
  rows the caller may read, never from a maintained count (R14 item 1, annex R5): event and
  rendering records through ``index.Snapshot``'s eligibility, coordination records through
  ``search``'s readable coordination population;
- **the count of spans whose structure is unknown**: not yet in a published E1 segment, tagged
  ``und``, or analyzed only by n-grams (the fallback rule), with unit ``span``;
- **similarity proposals**: none. ``discover`` carries no query text, so there is nothing to be
  similar to; the answer says so (``not_evaluated``, reason ``no_query_text``; reading I-211,
  an owner question). At most 5 would be returned, labeled (X31(n)).

Hub orientation, which R14 item 1 adds, is left to ``get_overview``: D4 §10.7 does not list it
(reading I-211).

Every ``discover`` records a plan like any other caller (annex R3), so a later ``search`` can
refine it (``refines_plan``, R14 item 3) and report the cells its filters left unexplored with
their sizes (R14 item 4). It serves only the ``index`` layer (§10.8) and releases through §13.
"""
from __future__ import annotations

import time

from . import analyzer, authz, index, search, tokens
from .delivery import DATA_NOTICE, Content, NothingFits, render
from .errors import UpmsError
from .ids import new_id
from .reads import CAPTURE_GAP, SCOPE_NOTE, _n, read_snapshot, readable_scopes, served_layer

ARGUMENTS = {"filters", "task_ref", "max_content", "detail"}
PLAN_KIND = "discover"


def check(args: dict) -> dict:
    if set(args) - ARGUMENTS:
        raise UpmsError("plan_invalid", reason="argument")
    filters = search._filters(args.get("filters"))
    detail = args.get("detail")
    if detail is not None and detail not in ("index", "excerpt", "full"):
        raise UpmsError("plan_invalid", reason="detail")
    value = args.get("max_content")
    if value is not None and (type(value) is not int or not 0 <= value <= 1 << 30):
        raise UpmsError("plan_invalid", reason="max_content")
    t = args.get("task_ref")
    if t is not None and not (isinstance(t, str) and 0 < len(t) <= 128):
        raise UpmsError("plan_invalid", reason="task_ref")
    return filters


def _month(at) -> str:
    return at.strftime("%Y-%m") if at is not None else "unknown"


def count(conn, committer, caller, filters, *, budget=search.WORK_BUDGET, clock=time.monotonic):
    """The cells, the unknown-structure span count and what was not evaluated, over E0."""
    tenant = committer.tenant_id
    deadline = clock() + budget

    def stop(_refs=()):
        return "work_budget" if clock() >= deadline else None

    scopes = readable_scopes(conn, tenant, caller)
    position = conn.execute("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                            (tenant,)).fetchone()[0]
    cells, unknown, skipped = {}, 0, []
    for scope in scopes:
        if stop() is not None:
            skipped.append({"scope": scope, "part": "scope", "reason": "work_budget"})
            continue
        snapshot = index.Snapshot(conn, tenant, scope, caller=caller, stop=stop)
        if snapshot.stopped is not None:
            skipped.append({"scope": scope, "part": "eligibility", "reason": snapshot.stopped})
        spans = search._population(conn, tenant, snapshot, filters)
        watermark = max((s.last for s in index.published(conn, tenant, scope, tier="E1")), default=0)
        seen = {}
        for span in spans:
            kind = "rendering" if span.original_revision is not None else "event"
            seen.setdefault(span.revision, (kind, _month(span.committed_at)))
            if (span.position > watermark or span.language.lower() == "und"
                    or analyzer.rule(span.language, span.script) == "fallback"):
                unknown += 1
        for kind, month in seen.values():
            cells[(scope, month, kind)] = cells.get((scope, month, kind), 0) + 1
    probe = search.Outcome(position, scopes)
    records = search._coordination_population(conn, committer, caller, scopes, filters, None, probe, stop)
    for record in records:
        key = (record.scope, _month(record.committed_at), "coordination")
        cells[key] = cells.get(key, 0) + 1
    skipped += [{"scope": s["scope"], "part": s["part"], "reason": s["reason"]} for s in probe.skipped]
    complete = not skipped
    rows = [{"scope": scope, "month": month, "kind": kind,
             "count": _n(value, "record", "exact" if complete else "lower_bound")}
            for (scope, month, kind), value in sorted(cells.items())]
    return position, scopes, rows, _n(unknown, "span", "exact" if complete else "lower_bound"), skipped


def record_plan(committer, caller, filters, home_scope, scopes, position, rows) -> str:
    """The discover plan: its filters, scopes and cells, so a narrowing search can refine it."""
    plan_id = new_id()
    fields = {"operation": PLAN_KIND, "filters": filters, "scopes": sorted(scopes),
              "principal": caller.principal, "session": caller.session_id, "home_scope": home_scope,
              "snapshot_position": position,
              "cells": [[r["scope"], r["month"], r["kind"], r["count"]["value"]] for r in rows]}

    def write(txn):
        txn.insert("plan", {"plan_id": plan_id, "fields": fields, "compiler_version": search.COMPILER_VERSION,
                            "sealed": txn.seal(plan_id, home_scope, "plan", {})})
    committer.internal(write)
    return plan_id


def unexplored(fields: dict, request_filters: dict) -> list[dict]:
    """The cells of a refined discover plan that a narrowing request's filters leave out, with their
    sizes (R14 item 4). Only commit-time and kind filters can exclude a cell; other filters narrow
    inside a cell, which the narrowing search's own coverage reports."""
    if fields.get("operation") != PLAN_KIND:
        return []
    kinds = set(request_filters.get("kinds") or ())
    time_filter = request_filters.get("time") or {}
    out = []
    for scope, month, kind, value in fields.get("cells", []):
        excluded = bool(kinds) and kind not in kinds
        if not excluded and month != "unknown":
            if "from" in time_filter and month < time_filter["from"][:7]:
                excluded = True
            if "to" in time_filter and month > time_filter["to"][:7]:
                excluded = True
        if excluded:
            out.append({"scope": scope, "month": month, "kind": kind, "size": _n(value, "record")})
    return out


def discover(delivery, server_key, *, caller, connection_id, process_id, args, home_scope):
    committer = delivery.committer
    tenant = committer.tenant_id
    filters = check(args)
    detail = served_layer(args.get("detail"), ("index",), "index")
    max_content, task_ref = args.get("max_content"), args.get("task_ref")
    with read_snapshot(committer.conninfo) as conn:
        authz.require_scope(conn, caller, home_scope, "r")
        position, scopes, rows, unknown, skipped = count(conn, committer, caller, filters)
    plan_id = record_plan(committer, caller, filters, home_scope, scopes, position, rows)

    def build(bound, release_id):
        snapshot = tokens.issue(server_key, kind="snapshot", tenant=tenant, principal=caller.principal,
                                scopes=sorted(scopes), position=position)
        result = {
            "result_kind": "discover", "plan_ref": plan_id, "release_id": release_id, "snapshot": snapshot,
            "filters": filters, "counts": rows, "unknown_structure": unknown,
            "proposals": [], "similarity": {"status": "not_evaluated", "reason": "no_query_text", "k": 0},
            "coverage": {"execution": {"status": "complete" if not skipped else "budget_limited",
                                       "skipped": skipped, "scopes": sorted(scopes)}},
            "next_calls": [{"tool": "upms_search", "args": {"refines_plan": plan_id},
                            "estimated_content_ref": None}],
        }
        lines = [f"[discover over {len(scopes)} scope(s); counts are eligible records, unit record;"
                 f" unknown structure: {unknown['value']} span(s) ({unknown['status']})]"]
        lines += [f"- {r['scope']} {r['month']} {r['kind']}: {r['count']['value']} ({r['count']['status']})"
                  for r in rows]
        lines.append(f"[similarity proposals: none (no query text); execution:"
                     f" {'complete' if not skipped else 'budget_limited'}; capture gaps: {CAPTURE_GAP};"
                     f" {SCOPE_NOTE}]")
        rendering = DATA_NOTICE + "\n" + "\n".join(lines)
        text = render(result)
        need = delivery.sizer.count(text) + delivery.sizer.count(rendering)
        if need > bound:
            raise NothingFits([{"tool": "upms_discover", "args": {"filters": filters, "max_content": need},
                                "estimated_content_ref": need}], {"items": 0})
        return Content(rendering, [], "complete" if not skipped else "budget_limited", detail,
                       {"items": len(rows)}, result=text, plan_ref=plan_id)

    return delivery.read(caller=caller, connection_id=connection_id, process_id=process_id, operation="discover",
                         class_limit=search.CLASS_CAPS["orientation"][2] if caller.session_id else 1 << 30,
                         max_content=max_content, task_ref=task_ref, scopes=sorted(scopes),
                         home_scope=home_scope, build=build)
