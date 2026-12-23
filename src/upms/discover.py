"""``discover{filters}``: the broad step of stepwise discovery (D4 0.61 §10.7; annex R14 item 1).

It returns, over the caller's eligible population and under the request's filters:

- **counts of eligible records** by scope, month of commit time (in UTC) and record kind, each
  with its unit (``record``), its status and the snapshot it counted (D-117). They are computed
  from E0, the canonical rows the caller may read, never from a maintained count (R14 item 1,
  annex R5): event and rendering records through ``index.Snapshot``'s eligibility, coordination
  records by their readable, active rows, without opening any payload;
- **the count of spans whose structure is unknown**: not yet in a published E1 segment, not yet
  embedded where the scope has an embedding policy, tagged ``und``, or analyzed only by n-grams
  (the fallback rule), with unit ``span``;
- **similarity proposals**: none. ``discover`` carries no query text, so there is nothing to be
  similar to; the answer says so (``not_evaluated``, reason ``no_query_text``; D-196, R-39);
- **hub orientation**, which R14 item 1 adds: ``get_overview`` serves it, and ``discover`` does not
  recompute it. The answer names ``upms_get_overview``, labeled ``hub_orientation``, in its result
  and its rendering, not among its next calls, so the envelope is unchanged (D-196, R-39).

Every ``discover`` records a plan like any other caller (annex R3). A later ``search`` refines it
(``refines_plan``, R14 item 3) and carries it as its root, so a second narrowing still reports
what the first left out. The unexplored parts (R14 item 4, D1 F-54) are counted again at the
narrowing search's snapshot under the caller's current eligibility: each root cell's count less
the count under the narrowing's filters too, with its status. ``discover`` serves only the
``index`` layer (§10.8), runs at the orientation class (reading I-211), pages its rows with an
authenticated continuation when they do not fit, and releases through §13.
"""
from __future__ import annotations

import hashlib
import time
from datetime import datetime, timezone

from . import analyzer, authz, embedding, escalation, index, rendering, search, tokens
from . import restore_coverage
from .delivery import DATA_NOTICE, Content, NothingFits, render
from .errors import UpmsError
from .ids import is_id, new_id
from .reads import CAPTURE_GAP, SCOPE_NOTE, _n, read_snapshot, readable_scopes, served_layer

ARGUMENTS = {"filters", "task_ref", "max_content", "detail", "continuation_token", "plan_ref"}
PLAN_KIND = "discover"
# The echoed filters' bound, in reference tokens of their normalized JSON (D4 0.59 §10.7, D-194).
FILTER_TOKENS = 256
CLASS = "orientation"


def filters_fit(sizer, filters: dict) -> bool:
    """Whether filters, as a ``discover`` answer echoes them, are within the bound (D-194)."""
    return sizer.count(render(filters)) <= FILTER_TOKENS


def check(args: dict, sizer=None) -> dict:
    if set(args) - ARGUMENTS:
        raise UpmsError("plan_invalid", reason="argument")
    # A re-issue names a recorded plan of the caller's session, by itself, and is judged before
    # the filters, so one beside any filters reads alike (F-I11B-01, F-I11BR2-01).
    if "plan_ref" in args and (not is_id(args["plan_ref"]) or "filters" in args
                               or args.get("continuation_token") is not None):
        raise UpmsError("plan_invalid", reason="plan_ref")
    filters = search._filters(args.get("filters"))
    # Bounded as echoed, so filters alone cannot put every page over the class's limit (D-194).
    if sizer is not None and not filters_fit(sizer, filters):
        raise UpmsError("plan_invalid", reason="filters")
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
    if at is None:
        return "unknown"
    if at.tzinfo is None:
        at = at.replace(tzinfo=timezone.utc)
    return at.astimezone(timezone.utc).strftime("%Y-%m")


def merge(a: dict, b: dict) -> dict:
    """The conjunction of two filter sets (a narrowing's filters inside its root's)."""
    out = dict(a)
    for name, value in b.items():
        if name == "time":
            mine = dict(out.get("time") or {"axis": "commit"})
            if "from" in value:
                mine["from"] = max(mine.get("from", value["from"]), value["from"],
                                   key=lambda v: datetime.fromisoformat(v))
            if "to" in value:
                mine["to"] = min(mine.get("to", value["to"]), value["to"], key=lambda v: datetime.fromisoformat(v))
            out["time"] = mine
        elif name in out:
            fold = (lambda v: v.lower()) if name == "languages" else (lambda v: v)
            out[name] = sorted({fold(v) for v in out[name]} & {fold(v) for v in value})
        else:
            out[name] = value
    return out


def _coordination(conn, tenant, caller, scopes, filters, stop, bound=None):
    """Readable, active coordination records under the filters, counted without their payloads."""
    kinds = filters.get("kinds")
    if (kinds is not None and "coordination" not in kinds) or "channels" in filters or "languages" in filters:
        return [], None
    rows = conn.execute(
        "SELECT c.revision_id, c.scope, c.committed_at, r.source_classes FROM canonical.coordination c"
        " JOIN canonical.record r USING (tenant_id, revision_id)"
        " WHERE c.tenant_id = %s AND c.scope = ANY(%s) AND r.archive_state = 'active'"
        " AND (%s::bigint IS NULL OR c.commit_position <= %s)"
        " ORDER BY c.commit_position, c.revision_id", (tenant, list(scopes), bound, bound)).fetchall()
    time_filter = filters.get("time") or {}
    found, halted = [], stop()
    if halted is not None:
        return found, halted            # named without a scope or count (R7-1)
    for number, (revision, scope, at, classes) in enumerate(rows):
        if number and number % 256 == 0 and (halted := stop()) is not None:
            return found, halted
        if not authz.readable(conn, caller, revision) or rendering.inactive(conn, tenant, [revision]):
            continue
        if "source_classes" in filters and not set(classes) & set(filters["source_classes"]):
            continue
        if "from" in time_filter and at < datetime.fromisoformat(time_filter["from"]):
            continue
        if "to" in time_filter and at > datetime.fromisoformat(time_filter["to"]):
            continue
        found.append((scope, _month(at)))
    # The count's last check, at its end, whatever rows came last: a deadline passed by then is
    # reported alike whether or not hidden rows followed it to a 256th-row check (F-I11AR2-01).
    if (halted := stop()) is not None:
        return found, halted
    return found, None


def _cap():
    """This operation's engine cap: its class's, never more than the work budget (D4 §10.6)."""
    return min(search.CLASS_CAPS[CLASS][0], search.WORK_BUDGET)


def count(conn, committer, caller, filters, *, budget=None, clock=None, bound=None, stop=None, within=None):
    """The cells, the unknown-structure span count and what was not evaluated, over E0, at commit
    positions up to ``bound`` when given. ``stop`` shares a caller's deadline (F-11B-R2-03). With
    ``within``, only the readable scopes in it: those the held release right covers (F-11B-R3-06)."""
    tenant = committer.tenant_id
    clock = clock or time.monotonic
    if stop is None:
        deadline = clock() + (_cap() if budget is None else budget)

        def stop(_refs=()):
            return "work_budget" if clock() >= deadline else None

    scopes = readable_scopes(conn, tenant, caller)
    if within is not None:
        scopes = [s for s in scopes if s in within]
    position = conn.execute("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                            (tenant,)).fetchone()[0]
    served = embedding.served(tenant)
    cells, unknown, skipped = {}, 0, []
    for scope in scopes:
        if stop() is not None:
            skipped.append({"scope": scope, "part": "scope", "reason": "work_budget"})
            continue
        snapshot = index.Snapshot(conn, tenant, scope, caller=caller, stop=stop)
        if snapshot.stopped is not None:
            skipped.append({"scope": scope, "part": "eligibility", "reason": snapshot.stopped})
        spans = search._population(conn, tenant, snapshot, filters)
        if bound is not None:
            spans = tuple(s for s in spans if s.position <= bound)
        _, lexical_delta = index.coverage(spans, snapshot.segments, analyzer.VERSION)
        lexical_pending = {span.ref for span in lexical_delta}
        embedded = embedding.policy(conn, tenant, scope) is not None
        # The served version's published ranges, less the records it excluded as unprocessed:
        # a watermark alone hides both (F-I11B-02).
        _, embedding_delta = index.coverage(spans, index.published(conn, tenant, scope, tier="A"), served.identity)
        embedding_pending = {span.ref for span in embedding_delta}
        excluded = {row[0] for row in conn.execute(
            "SELECT revision_id FROM serving.a_unprocessed WHERE tenant_id = %s AND scope_id = %s"
            " AND embedding_version = %s", (tenant, scope, served.identity))} if embedded else set()
        seen = {}
        for number, span in enumerate(spans):
            # The deadline is checked while counting too, not only around it (F-I11B-03).
            if number and number % 256 == 0 and (halted := stop()) is not None:
                skipped.append({"scope": scope, "part": "counts", "reason": halted})
                break
            kind = "rendering" if span.original_revision is not None else "event"
            seen.setdefault(span.revision, (kind, _month(span.committed_at)))
            unembedded = embedded and (span.revision in excluded
                                       or span.ref in embedding_pending)
            if (span.ref in lexical_pending or unembedded
                    or span.language.lower() == "und" or analyzer.rule(span.language, span.script) == "fallback"):
                unknown += 1
        for kind, month in seen.values():
            cells[(scope, month, kind)] = cells.get((scope, month, kind), 0) + 1
    records, halted = _coordination(conn, tenant, caller, scopes, filters, stop, bound)
    if halted is not None:
        skipped.append({"scope": None, "part": "coordination records", "reason": halted})
    for scope, month in records:
        cells[(scope, month, "coordination")] = cells.get((scope, month, "coordination"), 0) + 1
    # The count's last check, on every path: one that skips the coordination records too, whose own
    # last check then never runs (F-I11B-03, F-I11AR2-01's rule).
    if not skipped and (halted := stop()) is not None:
        skipped.append({"scope": None, "part": "counts", "reason": halted})
    status = "exact" if not skipped else "lower_bound"
    for part in skipped:
        part["parts"] = None
    rows = [{"scope": scope, "month": month, "kind": kind, "count": _n(value, "record", status)}
            for (scope, month, kind), value in sorted(cells.items(), key=lambda item: tuple(map(str, item[0])))]
    return position, scopes, rows, _n(unknown, "span", status), skipped


def record_plan(committer, caller, filters, home_scope, scopes, position, reissue_of=None) -> str:
    """The discover plan: its filters and scopes, so a narrowing search can refine it. A re-issue
    records the plan it re-issues, as a search re-issue does (D4 §10.1; F-I11BR2-01's review)."""
    plan_id = new_id()
    fields = {"operation": PLAN_KIND, "filters": filters, "scopes": sorted(scopes), "root_plan": plan_id,
              "principal": caller.principal, "session": caller.session_id, "home_scope": home_scope,
              "snapshot_position": position, "class": CLASS}
    if reissue_of is not None:
        fields["reissue_of"] = reissue_of

    def write(txn):
        txn.insert("plan", {"plan_id": plan_id, "fields": fields, "compiler_version": search.COMPILER_VERSION,
                            "sealed": txn.seal(plan_id, home_scope, "plan", {})})
    committer.internal(write)
    return plan_id


def _root(conn, tenant, refined: dict):
    """The discover plan at the root of a refinement chain, or ``None``."""
    root_id = refined.get("root_plan")
    if root_id is None:
        return None
    row = conn.execute("SELECT fields FROM canonical.plan WHERE tenant_id = %s AND plan_id = %s",
                       (tenant, root_id)).fetchone()
    return row[0] if row is not None and row[0].get("operation") == PLAN_KIND else None


UNEXPLORED_CELLS = 5         # cells listed in each answer; the rest are summarized by scope and kind


def unexplored(conn, committer, caller, root_id, request_filters: dict, *, stop=None, bound=None,
               within=None, context=None, sizer=None) -> dict:
    """What a narrowing does not pursue of its root discover plan, with sizes, counted on the caller's
    connection at commit positions up to ``bound`` under current eligibility, within the caller's
    deadline (R14 item 4, D1 F-54; F-11B-R2-01 to -04). Bounded: at most ``UNEXPLORED_CELLS`` cells,
    plus a summary by scope and kind, plus the count of cells and every budget stop. The calls it
    offers carry ``context``, the search's ``task_ref`` (D4 §10.3; F-11B-R4-01). The call on the merged
    filters is offered only when they are within ``discover``'s filter bound, which ``sizer``
    measures (D4 0.59 §10.7, D-194)."""
    context = context or {}
    root = None
    if root_id is not None:
        row = conn.execute("SELECT fields FROM canonical.plan WHERE tenant_id = %s AND plan_id = %s",
                           (committer.tenant_id, root_id)).fetchone()
        root = row[0] if row is not None and row[0].get("operation") == PLAN_KIND else None
    if root is None:
        return {"root_plan": None, "status": "complete", "cells": [], "cells_total": 0, "by_scope_kind": [],
                "skipped": []}
    root_filters = root.get("filters") or {}
    _, scopes, whole, _, skipped_whole = count(conn, committer, caller, root_filters, stop=stop, bound=bound,
                                               within=within)
    _, _, kept, _, skipped_kept = count(conn, committer, caller, merge(root_filters, request_filters),
                                        stop=stop, bound=bound, within=within)
    narrowed = {(r["scope"], r["month"], r["kind"]): r["count"] for r in kept}
    kept_limited = bool(skipped_kept)
    cells = []
    for row in whole:
        key = (row["scope"], row["month"], row["kind"])
        inside = narrowed.get(key)
        if inside is None:
            # Absent from a budget-limited narrowed count: how much was pursued is unknown.
            inside = _n(0, "record", "unknown" if kept_limited else "exact")
        left = row["count"]["value"] - inside["value"]
        status = "exact" if row["count"]["status"] == inside["status"] == "exact" else "unknown"
        if left > 0 or status != "exact":
            cells.append({"scope": key[0], "month": key[1], "kind": key[2],
                          "size": _n(max(left, 0), "record", status)})
    # A scope the root count never reached is unexplored with an unknown size (F-11B-R2-04).
    for part in skipped_whole:
        if part.get("scope") is not None:
            cells.append({"scope": part["scope"], "month": None, "kind": None, "size": _n(0, "record", "unknown")})
    summary = {}
    for cell in cells:
        key = (cell["scope"], cell["kind"])
        value, status = summary.get(key, (0, "exact"))
        summary[key] = (value + cell["size"]["value"],
                        "exact" if status == cell["size"]["status"] == "exact" else "unknown")
    # Every field of a skipped part present, null where it does not apply (D4 §10.5; F-11B-R3-04).
    stop_part = {"route": "unexplored", "scope": None, "spans": None, "parts": None, "records": None, "chunks": None,
                 "candidates": None, "reason": "work_budget"}
    skipped = ([{**stop_part, "part": "root counts"}] if skipped_whole else []) + \
              ([{**stop_part, "part": "narrowed counts"}] if skipped_kept else [])
    # Each call only within discover's filter bound, the root's too: a stored plan's filters are
    # not trusted to be bounded (D-194; F-I11BR3-02).
    merged = merge(root_filters, request_filters)
    calls = [{"tool": "upms_discover", "args": {"filters": f, **context}, "estimated_content_ref": None}
             for f in (root_filters, merged) if sizer is None or filters_fit(sizer, f)]
    return {"root_plan": root_id, "status": "budget_limited" if skipped else "complete", "cells": cells[:UNEXPLORED_CELLS], "cells_total": len(cells),
            "by_scope_kind": [{"scope": k[0], "kind": k[1], "size": _n(v, "record", st)}
                              for k, (v, st) in sorted(summary.items(), key=lambda item: tuple(map(str, item[0])))],
            # Beyond the listed cells, a cell's unexplored size is its root count less its narrowed
            # count: the two calls give both (F-11B-R3-03).
            "skipped": skipped, "next_calls": calls if len(cells) > UNEXPLORED_CELLS else []}


def _recovery(need, class_limit, max_content, remaining, plan_id, context):
    """The executable call that obtains a page none of whose cells fits (D4 §10.10; F-11B-R4-02).

    The task allowance is judged first: a page it cannot hold is the owner's escalation (§10.6).
    A page over the class's limit has no executable call, since ``discover`` has one class. A page
    only ``max_content`` keeps out is obtained by re-issuing the recorded plan by reference with
    ``max_content`` raised: the reference fits the envelope whatever the filters are, which a copy
    of them does not (F-I11B-01). It starts again at the first page, since a continuation token
    does not fit the envelope beside its fixed fields (as a ``search`` re-issue does, I-212). The page is assembled again with new
    plan, release and token identities, whose reference-token counts vary, so the call asks for
    the measured size plus ``search.reissue_margin`` (R-36), within the class's limit. Every call
    keeps the task (§10.3). The allowance is judged against the page plus the margin before the
    class's limit clips what the call asks for, as ``search``'s recovery judges it (F-I11BR3-01)."""
    full = need + search.reissue_margin(need)
    if remaining is not None and full > remaining:
        return [{"call": "escalate", "by": "owner_direct_entry", "estimated_content_ref": need}]
    if need > class_limit or max_content is None or max_content >= need:
        return []
    ask = class_limit if max_content == 0 else min(full, class_limit)
    return [{"tool": "upms_discover", "args": {"plan_ref": plan_id, "max_content": ask, **context},
             "estimated_content_ref": need}]


def _page(rows, offset, end, unknown, filters, plan_id, release_id, snapshot, skipped, scopes, token, context,
          *, restore_lines=()):
    page = rows[offset:end]
    result = {
        "result_kind": "discover", "plan_ref": plan_id, "release_id": release_id, "snapshot": snapshot,
        "filters": filters, "counts": page, "unknown_structure": unknown,
        "returned": _n(len(page), "cell"), "total": _n(len(rows), "cell"), "continuation_token": token,
        "proposals": [], "similarity": {"status": "not_evaluated", "reason": "no_query_text", "k": 0},
        "hub_orientation": {"served_by": "upms_get_overview"},           # D-196, R-39
        "coverage": {"execution": {"status": "complete" if not skipped else "budget_limited",
                                   "skipped": skipped, "scopes": sorted(scopes)}},
        # A template, not a ready call: the narrowing search needs its query text (F-11B-09).
        "next_calls": [{"tool": "upms_search", "args": {"refines_plan": plan_id, **context}, "requires": ["query_text"],
                        "estimated_content_ref": None}],
    }
    lines = [f"[discover over {len(scopes)} scope(s); counts are eligible records by commit month (UTC),"
             f" unit record; cells {offset + 1}-{end} of {len(rows)}; unknown structure:"
             f" {unknown['value']} span(s) ({unknown['status']})]"]
    lines += [f"- {r['scope']} {r['month']} {r['kind']}: {r['count']['value']} ({r['count']['status']})"
              for r in page]
    lines.append(f"[similarity proposals: none (no query text); hub orientation: upms_get_overview;"
                 f" execution: {'complete' if not skipped else 'budget_limited'};"
                 f"{' more cells: continue with next_calls;' if token else ''}"
                 f" capture gaps: {CAPTURE_GAP}; {SCOPE_NOTE}]")
    if restore_lines:
        result["coverage"]["restore"] = restore_lines
        lines.extend(restore_lines)
    return render(result), DATA_NOTICE + "\n" + "\n".join(lines)


def discover(delivery, server_key, *, caller, connection_id, process_id, args, home_scope):
    committer = delivery.committer
    tenant = committer.tenant_id
    filters = check(args, delivery.sizer)
    detail = served_layer(args.get("detail"), ("index",), "index")
    max_content, task_ref = args.get("max_content"), args.get("task_ref")
    context = {} if task_ref is None else {"task_ref": task_ref}      # every offered call keeps it (§10.3)
    class_limit = search.CLASS_CAPS[CLASS][2] if caller.session_id else 1 << 30
    offset, expected, plan_id, position, reissue = 0, None, None, None, None
    if args.get("continuation_token") is not None:
        token = tokens.verify(server_key, args["continuation_token"], kind="continuation", tenant=tenant,
                              principal=caller.principal, bind=caller.session_id)
        page = token.extra or {}
        if page.get("op") != PLAN_KIND or type(page.get("o")) is not int or not is_id(page.get("p")):
            raise UpmsError("position_unsatisfied", reason="token")
        offset, expected, plan_id = page["o"], page.get("f"), page["p"]
        with read_snapshot(committer.conninfo) as conn:
            row = conn.execute("SELECT fields FROM canonical.plan WHERE tenant_id = %s AND plan_id = %s",
                               (tenant, plan_id)).fetchone()
        if row is None or (row[0].get("principal"), row[0].get("session")) != (caller.principal, caller.session_id):
            raise UpmsError("position_unsatisfied", reason="token")
        filters, position = row[0].get("filters") or {}, row[0].get("snapshot_position")
        if not filters_fit(delivery.sizer, filters):            # a stored plan's too (F-I11BR3-02)
            raise UpmsError("plan_invalid", reason="filters")
    elif args.get("plan_ref") is not None:
        # A re-issue: the recorded plan's filters, counted afresh under a new plan (F-I11B-01).
        with read_snapshot(committer.conninfo) as conn:
            row = conn.execute("SELECT fields FROM canonical.plan WHERE tenant_id = %s AND plan_id = %s",
                               (tenant, args["plan_ref"])).fetchone()
        if (row is None or row[0].get("operation") != PLAN_KIND
                or (row[0].get("principal"), row[0].get("session")) != (caller.principal, caller.session_id)):
            raise UpmsError("plan_invalid", reason="plan_ref")
        filters, reissue = row[0].get("filters") or {}, args["plan_ref"]
        if not filters_fit(delivery.sizer, filters):            # a re-issued plan's too (F-I11BR3-02)
            raise UpmsError("plan_invalid", reason="filters")
    with read_snapshot(committer.conninfo) as conn:
        authz.require_record_scope(conn, caller, home_scope)
        scopes = readable_scopes(conn, tenant, caller)
        if position is None:
            position = conn.execute("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                                    (tenant,)).fetchone()[0]
    if plan_id is None:
        plan_id = record_plan(committer, caller, filters, home_scope, scopes, position, reissue)

    def build(bound, release_id):
        # Counted after the right is held (§13.2), at commit positions up to the first page's, under
        # current eligibility: only an eligibility change refuses a later page (F-11B-R2-02, -06).
        with read_snapshot(committer.conninfo) as conn:
            restore_lines = restore_coverage.required(restore_coverage.gap_lines, conn, tenant)
            with escalation.engine_window(delivery, caller, task_ref, _cap()) as budget:
                _, counted_scopes, rows, unknown, skipped = count(conn, committer, caller, filters, bound=position,
                                                                 budget=budget, within=frozenset(scopes))
        fingerprint = hashlib.sha256(render([[r["scope"], r["month"], r["kind"], r["count"]] for r in rows])
                                     .encode("utf-8")).hexdigest()
        if expected is not None and fingerprint != expected:
            raise UpmsError("position_unsatisfied", reason="discover_projection_changed")
        snapshot = tokens.issue(server_key, kind="snapshot", tenant=tenant, principal=caller.principal,
                                scopes=sorted(counted_scopes), position=position)

        def token(end):
            return tokens.issue(server_key, kind="continuation", tenant=tenant, principal=caller.principal,
                                scopes=[], position=0, bind=caller.session_id,
                                extra={"op": PLAN_KIND, "p": plan_id, "o": end, "f": fingerprint})

        def size(parts):
            return delivery.sizer.count(parts[0]) + delivery.sizer.count(parts[1])

        coverage = {"restore_lines": restore_lines} if restore_lines else {}
        whole = _page(rows, offset, len(rows), unknown, filters, plan_id, release_id, snapshot, skipped, counted_scopes,
                      None, context, **coverage)
        if size(whole) <= bound:
            return Content(whole[1], [], "complete" if not skipped else "budget_limited", detail,
                           {"items": len(rows) - offset}, result=whole[0], plan_ref=plan_id)
        # The longest run of cells that fits, with a continuation for the rest (§10.10, T17).
        lo, hi, best = offset, len(rows) - 1, None
        while lo < hi:
            mid = (lo + hi + 1) // 2
            parts = _page(rows, offset, mid, unknown, filters, plan_id, release_id, snapshot, skipped, counted_scopes,
                          token(mid), context, **coverage)
            if size(parts) <= bound:
                lo, best = mid, parts
            else:
                hi = mid - 1
        if best is None or lo == offset:
            end = min(1, len(rows))
            need = size(_page(rows, 0, end, unknown, filters, plan_id, release_id, snapshot, skipped,
                              counted_scopes, token(end) if end < len(rows) else None, context, **coverage))
            remaining = delivery.remaining(caller, delivery.allowance(caller, task_ref))
            raise NothingFits(_recovery(need, class_limit, 0 if offset else max_content, remaining, plan_id, context),
                              {"items": 0}, replay={"tool": "upms_discover",
                                                     "args": {"plan_ref": plan_id, "detail": detail}})
        return Content(best[1], [], "cut", detail, {"items": lo - offset},
                       [{"tool": "upms_discover", "args": {"continuation_token": token(lo), **context},
                         "estimated_content_ref": None}], result=best[0], plan_ref=plan_id)

    return delivery.read(caller=caller, connection_id=connection_id, process_id=process_id, operation="discover",
                         class_limit=class_limit,
                         max_content=max_content, task_ref=task_ref, scopes=sorted(scopes),
                         home_scope=home_scope, build=build)
