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

from . import analyzer, authz, coordination, embedding, escalation, index, rendering, search, tokens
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
        elif name in out and name == "languages":
            left, right = ({tag.lower() for tag in tags} for tags in (out[name], value))
            out[name] = sorted({tag for tag in left if search.language_in(tag, right)} |
                               {tag for tag in right if search.language_in(tag, left)})
        elif name in out:
            out[name] = sorted(set(out[name]) & set(value))
        else:
            out[name] = value
    return out


def _coordination(conn, tenant, caller, scopes, filters, stop, bound=None, *, narrowed, visit):
    """``visit`` gets each readable, active coordination record under the filters, without its payload. Returns the cap
    that ended this, if one did."""
    kinds = filters.get("kinds")
    if (kinds is not None and "coordination" not in kinds) or "channels" in filters or "languages" in filters:
        return None

    def rows():
        cursor = None
        while True:
            size = conn.batch_size()
            after = " AND (c.commit_position, c.revision_id) > (%s, %s)" if cursor else ""
            batch = conn.execute(
                "SELECT c.revision_id, c.scope, c.committed_at, r.source_classes, c.commit_position"
                " FROM canonical.coordination c " + coordination.RECORD +
                " WHERE c.tenant_id = %s AND c.scope = ANY(%s) AND r.archive_state = 'active'"
                " AND (%s::bigint IS NULL OR c.commit_position <= %s)" + after +
                " ORDER BY c.commit_position, c.revision_id LIMIT %s",
                (tenant, list(scopes), bound, bound, *(cursor or ()), size)).fetchall()
            readable = authz.readable_revisions(conn, caller, [row[0] for row in batch])
            if stop():
                return              # nothing of a batch that was judged too late is counted
            for revision, scope, at, classes, position in batch:
                yield revision in readable, scope, at, classes
            if len(batch) < size or stop():
                break
            cursor = position, revision

    time_filter = filters.get("time") or {}
    if (halted := stop()) is not None:
        return halted                   # named without a scope or count (R7-1)
    for number, (readable, scope, at, classes) in enumerate(rows()):
        if number and number % 256 == 0 and (halted := stop()) is not None:
            return halted
        if not readable:
            continue
        if "source_classes" in filters and not set(classes) & set(filters["source_classes"]):
            continue
        if "from" in time_filter and at < datetime.fromisoformat(time_filter["from"]):
            continue
        if "to" in time_filter and at > datetime.fromisoformat(time_filter["to"]):
            continue
        limits = narrowed.get("time") or {}
        matched = ("coordination" in narrowed.get("kinds", ["coordination"])
                   and "channels" not in narrowed and "languages" not in narrowed
                   and ("source_classes" not in narrowed or bool(set(classes) & set(narrowed["source_classes"])))
                   and ("from" not in limits or at >= datetime.fromisoformat(limits["from"]))
                   and ("to" not in limits or at <= datetime.fromisoformat(limits["to"])))
        visit(scope, _month(at), matched)
    # The count's last check, at its end, whatever rows came last: a deadline passed by then is
    # reported alike whether or not hidden rows followed it to a 256th-row check (F-I11AR2-01).
    return stop()


def _cap():
    """This operation's engine cap: its class's, never more than the work budget (D4 §10.6)."""
    return min(search.CLASS_CAPS[CLASS][0], search.WORK_BUDGET)


class _CountConnection:
    """Refresh the statement limit even inside authorization and lineage queries, unless it is under 5 ms old
    (many short statements follow each other).

    Batch at most 256 rows, shrinking below 32 ms at eight rows per ms.
    This is a scheduling hint. The statement timer still covers a single row.
    """

    def __init__(self, conn, until, stop):
        self.conn, self.until, self.stop, self.limited = conn, until, stop, float("-inf")

    def batch_size(self):
        if self.stop():
            raise search.MetadataBudget()
        remaining = self.until - search.accounting_clock()
        return min(256, max(1, int(remaining * 8000)))

    def execute(self, *args, **kwargs):
        if self.stop():
            raise search.MetadataBudget()
        if (now := search.accounting_clock()) - self.limited >= 0.005:
            search._metadata_check(self.conn, self.until)
            self.limited = now
        result = self.conn.execute(*args, **kwargs)
        if self.stop():
            raise search.MetadataBudget()
        return result


def _paired_counts(conn, tenant, caller, filters, narrowed, stop, bound, within, until):
    """Visit each eligible record once. Any surviving matching span admits the
    record, even when it falls in another batch. Discovery alone needs coverage."""
    whole, kept = {}, {}
    completed, active, unfinished = set(), None, None

    def add(cells, key):
        cells[key] = cells.get(key, 0) + 1

    try:
        with search._metadata_window(conn, until):
            db = _CountConnection(conn, until, stop)
            scopes = [s for s in readable_scopes(db, tenant, caller) if within is None or s in within]
            for scope in scopes:
                if stop():
                    raise search.MetadataBudget()
                active = scope
                cursor = None
                seen, inside = set(), set()
                while True:
                    size = db.batch_size()
                    batch = index.lexical.spans(
                        db, tenant, scope, 1, bound if bound is not None else 2**63 - 1,
                        confidence=True, limit=size + 1,
                        where=" AND (s.commit_position,s.revision_id,s.span_no) > (%s,%s,%s)" if cursor else "",
                        bindings=cursor or ())
                    if not batch:
                        break
                    following = batch[size:]
                    batch = batch[:size]
                    last = batch[-1]
                    cursor = last.position, last.revision, last.number
                    readable = authz.readable_revisions(db, caller, {s.revision for s in batch})
                    eligible = [s for s in batch if s.revision in readable]
                    renderings = [s.revision for s in eligible if s.original_revision is not None]
                    if renderings:
                        links = {ref: (source, *edges) for ref, source, edges in db.execute(
                            "SELECT revision_id, of_revision, edit_link_refs FROM canonical.rendering"
                            " WHERE tenant_id=%s AND revision_id=ANY(%s)", (tenant, renderings))}
                        inactive = rendering.inactive(db, tenant, set(renderings) |
                                                      {r for refs in links.values() for r in refs})
                        eligible = [s for s in eligible if s.original_revision is None or (
                            s.revision in links and not inactive.intersection((s.revision, *links[s.revision])))]
                    meta = None
                    if eligible and (filters or narrowed):
                        refs = {s.revision for s in eligible} | {
                            s.original_revision for s in eligible if s.original_revision}
                        meta = search._record_rows(db, tenant, refs)
                    root = search._filter_spans(db, tenant, eligible, filters, meta=meta)
                    pursued = {s.revision for s in search._filter_spans(db, tenant, root, narrowed, meta=meta)}
                    for span in root:
                        kind = "rendering" if span.original_revision is not None else "event"
                        key = scope, _month(span.committed_at), kind
                        if span.revision not in seen:
                            seen.add(span.revision)
                            add(whole, key)
                        if span.revision in pursued and span.revision not in inside:
                            inside.add(span.revision)
                            add(kept, key)
                    # The last record may have a pursued span in the next batch. A lower
                    # bound can include it only once all its spans have been examined.
                    if following and following[0].revision == last.revision and last.revision in seen:
                        kind = "rendering" if last.original_revision is not None else "event"
                        unfinished = (scope, _month(last.committed_at), kind), last.revision in inside
                    else:
                        unfinished = None
                    if stop():
                        raise search.MetadataBudget()
                    if not following:
                        break

                def visit(scope, month, matched):
                    add(whole, (scope, month, "coordination"))
                    if matched:
                        add(kept, (scope, month, "coordination"))

                halted = _coordination(db, tenant, caller, [scope], filters, stop, bound,
                                       narrowed=narrowed, visit=visit)
                if halted:
                    raise search.MetadataBudget()
                waiting, complete = search.opening_population(
                    db, tenant, caller, scope, bound if bound is not None else 2**63 - 1, filters, stop)
                for _, saved, _ in waiting:
                    add(whole, (scope, _month(saved), "event"))
                pursued_waiting, narrowed_complete = search.opening_population(
                    db, tenant, caller, scope, bound if bound is not None else 2**63 - 1, narrowed, stop)
                root_refs = {revision for revision, *_ in waiting}
                for revision, saved, _ in pursued_waiting:
                    if revision in root_refs:
                        add(kept, (scope, _month(saved), "event"))
                if not (complete and narrowed_complete):
                    raise search.MetadataBudget()
                completed.add(scope)
                active = None
    except search.MetadataBudget:
        if unfinished is not None:
            key, pursued = unfinished
            whole[key] -= 1
            if pursued:
                kept[key] -= 1
        return whole, kept, completed, active, True
    return whole, kept, completed, active, False


def count(conn, committer, caller, filters, *, budget=None, clock=None, bound=None, stop=None, within=None,
          narrowed=None, until=None):
    """The cells, the unknown-structure span count and what was not evaluated, over E0, at commit
    positions up to ``bound`` when given. ``stop`` shares a caller's deadline (F-11B-R2-03). With
    ``within``, only the readable scopes in it: those the held release right covers (F-11B-R3-06)."""
    tenant = committer.tenant_id
    if narrowed is not None:
        # Both projections and their shared stop, without the standalone census.
        return _paired_counts(conn, tenant, caller, filters, narrowed, stop, bound, within, until)
    clock = clock or time.monotonic
    if stop is None:
        deadline = clock() + (_cap() if budget is None else budget)

        def stop(_refs=()):
            return "work_budget" if clock() >= deadline else None

        until = search.accounting_clock() + max(0.0, deadline - clock())
    scopes = readable_scopes(conn, tenant, caller)
    if within is not None:
        scopes = [s for s in scopes if s in within]
    position = conn.execute("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                            (tenant,)).fetchone()[0]
    served = embedding.served(tenant)
    cells, unknown, skipped, opening = {}, 0, [], False
    completed, active = set(), None
    structure_complete, span_count_started = set(), False

    def counted(scope, month, _):
        cells[(scope, month, "coordination")] = cells.get((scope, month, "coordination"), 0) + 1

    for scope in scopes:
        if stop() is not None:
            break
        active, kinds_complete = scope, set()
        try:
            with search._metadata_window(conn, until):
                snapshot = index.Snapshot(conn, tenant, scope, caller=caller, stop=stop)
                if snapshot.stopped is not None:
                    skipped.append({"scope": scope, "part": "eligibility", "reason": snapshot.stopped})
                spans = snapshot.spans
                if bound is not None:
                    spans = tuple(s for s in spans if s.position <= bound)
                meta = search._record_rows(conn, tenant, {s.revision for s in spans} |
                                           {s.original_revision for s in spans if s.original_revision})
                spans = search._filter_spans(conn, tenant, spans, filters, meta=meta)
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
            span_count_started = True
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
            if not skipped and stop() is None:
                kinds_complete.add("rendering")
                with search._metadata_window(conn, until):
                    waiting, complete = search.opening_population(
                        conn, tenant, caller, scope, bound if bound is not None else position, filters, stop)
                opening |= bool(waiting)
                for _, saved, _ in waiting:
                    key = (scope, _month(saved), "event")
                    cells[key] = cells.get(key, 0) + 1
                if complete and stop() is None:
                    structure_complete.add(scope)
                    kinds_complete.add("event")
                else:
                    skipped.append({"scope": scope, "part": "opening", "reason": "work_budget"})
        except search.MetadataBudget:
            skipped.append({"scope": scope, "part": "counts", "reason": "work_budget"})
            break
        if skipped or stop() is not None:
            break
        try:
            with search._metadata_window(conn, until):
                halted = _coordination(_CountConnection(conn, until, stop), tenant, caller, [scope], filters, stop, bound,
                                       narrowed={}, visit=counted)
        except search.MetadataBudget:
            halted = "work_budget"
        if halted is not None:
            skipped.append({"scope": None, "part": "coordination records", "reason": halted})
            break
        completed.add(scope)
        active = None
    # Check the elapsed cap even when there are no scopes or the kind filter skipped coordination.
    if not skipped and (halted := stop()) is not None:
        skipped.append({"scope": None, "part": "counts", "reason": halted})
    for part in skipped:
        part["parts"] = None
    rows, totals = [], {}
    for (scope, month, kind), value in cells.items():
        status = "lower_bound" if scope == active and kind not in kinds_complete else "exact"
        rows.append({"scope": scope, "month": month, "kind": kind, "count": _n(value, "record", status)})
        totals[scope] = totals.get(scope, 0) + value
    if skipped:
        for scope in scopes:
            if scope == active or scope not in totals:
                count = _scope_size(scope, totals, completed, active)
                rows.append({"scope": scope, "month": None, "kind": None, "count": count})
    rows.sort(key=lambda row: (row["scope"], str(row["month"]), str(row["kind"])))
    status = ("exact" if not opening and len(structure_complete) == len(scopes)
              else "lower_bound" if span_count_started else "unknown")
    structure = _n(None if status == "unknown" else unknown, "span", status)
    return position, scopes, rows, structure, skipped


def _scope_size(scope, totals, completed, active):
    status = "exact" if scope in completed else "lower_bound" if scope == active else "unknown"
    return _n(None if status == "unknown" else totals.get(scope, 0), "record", status)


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
               within=None, context=None, sizer=None, until=None) -> dict:
    """What a narrowing does not pursue of its root discover plan, with sizes, counted on the caller's
    connection at commit positions up to ``bound`` under current eligibility, within the caller's
    deadline (R14 item 4, D1 F-54; F-11B-R2-01 to -04). Bounded: at most ``UNEXPLORED_CELLS`` cells,
    plus a summary by scope and kind, plus the count of cells and every budget stop. The calls it
    offers carry ``context``, the search's ``task_ref`` (D4 §10.3; F-11B-R4-01). The call on the merged
    filters is offered only when they are within ``discover``'s filter bound, which ``sizer``
    measures (D4 0.59 §10.7, D-194)."""
    context = context or {}
    if until is None:
        until = search.accounting_clock() + _cap()
    if stop is None:
        def stop(_refs=()):
            return "work_budget" if search.accounting_clock() >= until else None

    root, missing_filters = None, False
    if root_id is not None:
        try:
            if stop():
                raise search.MetadataBudget()
            with search._metadata_window(conn, until):
                db = _CountConnection(conn, until, stop)
                row = db.execute("SELECT fields FROM canonical.plan WHERE tenant_id = %s AND plan_id = %s",
                                 (committer.tenant_id, root_id)).fetchone()
            root = row[0] if row is not None and row[0].get("operation") == PLAN_KIND else None
        except search.MetadataBudget:
            root, missing_filters = {"filters": {}}, True
    if root is None:
        return {"root_plan": None, "status": "complete", "cells": [], "cells_total": 0, "by_scope_kind": [],
                "by_scope": None, "skipped": []}
    root_filters = root.get("filters") or {}
    merged = merge(root_filters, request_filters)
    if missing_filters or stop():
        whole, kept, completed, active, limited = {}, {}, set(), None, True
    else:
        whole, kept, completed, active, limited = count(
            conn, committer, caller, root_filters, stop=stop, bound=bound, within=within,
            narrowed=merged, until=until)
    cells, totals = [], {}
    for key, total in whole.items():
        left = total - kept.get(key, 0)
        scope, month, kind = key
        status = "lower_bound" if scope == active else "exact"
        totals[scope] = totals.get(scope, 0) + left
        if left or (limited and total):
            cells.append({"scope": scope, "month": month, "kind": kind, "size": _n(left, "record", status)})
    by_scope = None
    if limited:
        # Scope names come only from the caller's held right. Give each scope a size
        # even if no cell was observed or the scope was never reached.
        scopes = completed | ({active} if active is not None else set()) | set(within or ())
        by_scope = []
        observed = {cell["scope"] for cell in cells}
        for scope in sorted(scopes):
            size = _scope_size(scope, totals, completed, active)
            by_scope.append({"scope": scope, "size": size})
            if scope not in observed:
                cells.append({"scope": scope, "month": None, "kind": None, "size": size})
    summary = {}
    for cell in cells:
        key = (cell["scope"], cell["kind"])
        value = cell["size"]["value"]
        summary[key] = (None if value is None else summary.get(key, (0, None))[0] + value,
                        cell["size"]["status"])
    # Every field of a skipped part present, null where it does not apply (D4 §10.5; F-11B-R3-04).
    stop_part = {"route": "unexplored", "scope": None, "spans": None, "parts": None, "records": None, "chunks": None,
                 "candidates": None, "reason": "work_budget"}
    skipped = ([{**stop_part, "part": "root counts"}] if limited else []) + \
              ([{**stop_part, "part": "narrowed counts"}] if limited else [])
    # Each call only within discover's filter bound, the root's too: a stored plan's filters are
    # not trusted to be bounded (D-194; F-I11BR3-02).
    calls = [{"tool": "upms_discover", "args": {"filters": f, **context}, "estimated_content_ref": None}
             for f in (root_filters, merged) if sizer is None or filters_fit(sizer, f)]
    if missing_filters:
        calls = []
    return {"root_plan": root_id, "status": "budget_limited" if skipped else "complete", "cells": cells[:UNEXPLORED_CELLS], "cells_total": len(cells),
            "by_scope_kind": [{"scope": k[0], "kind": k[1], "size": _n(v, "record", st)}
                              for k, (v, st) in sorted(summary.items(), key=lambda item: tuple(map(str, item[0])))],
            "by_scope": by_scope,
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
    cells = sum(row["month"] is not None for row in rows)
    result = {
        "result_kind": "discover", "plan_ref": plan_id, "release_id": release_id, "snapshot": snapshot,
        "filters": filters, "counts": page, "unknown_structure": unknown,
        "returned": _n(sum(row["month"] is not None for row in page), "cell"),
        "total": _n(cells, "cell", "lower_bound" if skipped else "exact"),
        "continuation_token": token,
        "proposals": [], "similarity": {"status": "not_evaluated", "reason": "no_query_text", "k": 0},
        "hub_orientation": {"served_by": "upms_get_overview"},           # D-196, R-39
        "coverage": {"execution": {"status": "complete" if not skipped else "budget_limited",
                                   "skipped": skipped, "scopes": sorted(scopes)}},
        # A template, not a ready call: the narrowing search needs its query text (F-11B-09).
        "next_calls": [{"tool": "upms_search", "args": {"refines_plan": plan_id, **context}, "requires": ["query_text"],
                        "estimated_content_ref": None}],
    }
    lower_bound = "at least " if skipped else ""
    first = offset + 1 if page else 0
    extent = (f"cells {first}-{end} of {lower_bound}{cells}" if cells == len(rows)
              else f"rows {first}-{end} of {len(rows)}; {lower_bound}{cells} month and kind cells")
    structure = ("unknown" if unknown["value"] is None
                 else f"{unknown['value']} span(s) ({unknown['status']})")
    lines = [f"[discover over {len(scopes)} scope(s); counts are eligible records by commit month (UTC),"
             f" unit record; {extent}; unknown structure: {structure}]"]
    if "note" in unknown:
        lines.append(unknown["note"])
    for row in page:
        label = "scope total" if row["month"] is None else f"{row['month']} {row['kind']}"
        size = row["count"]
        value = "unknown" if size["value"] is None else f"{size['value']} ({size['status']})"
        lines.append(f"- {row['scope']} {label}: {value}")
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
            row = conn.execute("SELECT fields, compiler_version FROM canonical.plan WHERE tenant_id = %s AND plan_id = %s",
                               (tenant, plan_id)).fetchone()
        if row is None or (row[0].get("principal"), row[0].get("session")) != (caller.principal, caller.session_id):
            raise UpmsError("position_unsatisfied", reason="token")
        if row[1] != search.COMPILER_VERSION:
            raise UpmsError("position_unsatisfied", reason="compiler_changed")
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
