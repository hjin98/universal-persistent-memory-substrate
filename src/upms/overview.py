"""Deterministic overview and continuation projections (D4 §§11, 12.2)."""
from __future__ import annotations

import hashlib
import hmac
import time
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone

import psycopg

from . import authz, canonical, checkpoint, coordination, outbox, reads, release, rendering, tokens
from .delivery import CLASS_LIMITS, DATA_NOTICE, Content, NothingFits, render
from .errors import UpmsError
from .ids import is_id


def _utc(value):
    """A stored time as UTC ISO 8601 (D4 §5.1), whatever the database session's time zone."""
    return None if value is None else value.astimezone(timezone.utc).isoformat()


PROJECTION_VERSION = 1
SCAN_COMMITS = 1000
SCAN_SECONDS = 0.2
LEVEL_LIMITS = {"L0": 1500, "L1": 3000}
COVERAGE = "Conflict detection covers identical coordination keys only; the rest of memory is unscreened in Slice 1."
CONTROL_KINDS = ("correction", "suppression", "redaction", "deletion_request", "permission_revision")
CHECKPOINT_HEADINGS = ["objective", "confirmed_work", "decision_refs", "open_questions",
                       "obligation_refs", "blockers", "artifact_refs", "next_steps"]


def consumer(committer):
    def project(conn, entry):
        conn.execute(
            "INSERT INTO serving.hub_change (tenant_id, projection_version, outbox_position, commit_position)"
            " VALUES (%s, %s, %s, %s) ON CONFLICT DO NOTHING",
            (committer.tenant_id, PROJECTION_VERSION, entry.position, entry.commit_position))
    return outbox.Consumer(committer.conninfo, committer.tenant_id, "projection", project)


@dataclass(frozen=True)
class Source:
    revision: str
    classes: tuple[str, ...]
    tags: tuple[str, ...]
    record_backed: bool = True


@dataclass(frozen=True)
class Line:
    handle: str
    title: str
    scope: str
    fields: dict
    sources: tuple[Source, ...]

    def public(self, detail, stale):
        result = {"handle": self.handle, "title": self.title, "scope": self.scope,
                  "sources": [{"revision_id": s.revision, "classes": list(s.classes)} for s in self.sources],
                  "tags": sorted({tag for source in self.sources for tag in source.tags}),
                  "source_classes": sorted({cls for source in self.sources for cls in source.classes}),
                  "stale": stale, "partial": stale}
        if detail == "index":
            metadata = ("kind", "status", "decision", "completion", "overdue", "conflicts",
                        "possible_duplicate_key", "headings")
            result.update({name: self.fields[name] for name in metadata if name in self.fields})
        else:
            result.update(self.fields)
        return result


def event_fields(channel, observed, author, classes, text=None):
    fields = {"kind": channel, "time": _utc(observed), "author": author}
    if text is not None and set(classes) <= {"A", "M"}:
        fields["excerpt"] = text
    return fields


class ScanExpired(Exception):
    pass


class Scan:
    """One wall-clock budget for the whole assembly, including SQL and pagination."""

    def __init__(self, conn, deadline):
        self.conn, self.deadline = conn, deadline

    def check(self):
        left = int((self.deadline - time.monotonic()) * 1000)
        if left <= 0:
            raise ScanExpired()
        return left

    def execute(self, statement, arguments=()):
        self.conn.execute("SELECT set_config('statement_timeout', %s, true)", (str(self.check()),))
        return self.conn.execute(statement, arguments)


class Projection:
    def __init__(self, conn, committer, store, caller, scopes, clock):
        self.conn, self.committer, self.store = conn, committer, store
        self.tenant, self.scopes, self.clock = committer.tenant_id, scopes, clock
        self.caller = replace(caller, route="proactive")
        self.checked = {}
        self.source_meta = {}

    def token(self, namespace, value):
        return hmac.digest(self.committer.content_key(), canonical.dumps(["hub", namespace, value]), "sha256")[:16].hex()

    def usable(self, revision):
        if revision not in self.checked:
            self.checked[revision] = (authz.readable(self.conn, self.caller, revision)
                                      and not rendering.inactive(self.conn, self.tenant, [revision]))
        return self.checked[revision]

    def source(self, revision):
        if revision not in self.source_meta:
            classes, tags = self.conn.execute(
                "SELECT source_classes, restriction_tags FROM canonical.record"
                " WHERE tenant_id = %s AND revision_id = %s", (self.tenant, revision)).fetchone()
            self.source_meta[revision] = Source(revision, tuple(sorted(classes)), tuple(sorted(tags)))
        return self.source_meta[revision]

    def line(self, title, scope, fields, refs, *, identity=None):
        handle = self.token(title, [scope, identity if identity is not None else refs[0]])
        return Line(handle, title, scope, fields, tuple(self.source(ref) for ref in dict.fromkeys(refs)))

    def cut(self, snapshot):
        projected, cut = self.conn.execute(
            "SELECT coalesce(max(outbox_position), 0), coalesce(max(commit_position), 0)"
            " FROM serving.hub_change WHERE tenant_id = %s AND projection_version = %s",
            (self.tenant, PROJECTION_VERSION)).fetchone()
        gap = self.conn.execute(
            "SELECT commit_position FROM canonical.outbox WHERE tenant_id = %s AND outbox_position > %s"
            " GROUP BY commit_position ORDER BY commit_position LIMIT %s",
            (self.tenant, projected, SCAN_COMMITS + 1)).fetchall()
        stale = len(gap) > SCAN_COMMITS
        return cut if stale else snapshot, projected, cut, stale

    def checkpoints(self, rows, detail, *, include_closed=False):
        for rev, scope, _, _, _ in rows:
            if not self.usable(rev):
                continue
            _, doc, refs = checkpoint.project(self.conn, self.committer, self.store, self.caller, rev)
            state = doc["task_state"]
            if state == "open" or include_closed:
                fields = {"kind": "task_checkpoint", "status": state, "author": doc["author"],
                          "headings": CHECKPOINT_HEADINGS, "revision_id": rev}
                if detail != "index":
                    fields["checkpoint"] = doc
                yield self.line("Task checkpoint", scope, fields, refs if detail != "index" else [rev])

    def controls(self, position):
        for rev, scope, kind, observed in self.conn.execute(
                "SELECT c.revision_id, r.home_scope, c.control_kind, c.committed_at FROM canonical.control c"
                " JOIN canonical.record r USING (tenant_id, revision_id)"
                " WHERE c.tenant_id = %s AND r.home_scope = ANY(%s) AND c.commit_position <= %s"
                " AND c.control_kind = ANY(%s) ORDER BY c.commit_position DESC, c.revision_id",
                (self.tenant, self.scopes, position, list(CONTROL_KINDS))):
            if self.usable(rev):
                yield self.line("Control", scope, {"kind": kind, "revision_id": rev, "time": _utc(observed)},
                                [rev])
        for session, scope, version, observed in self.conn.execute(
                "SELECT session_id, scope_id, revision_no, committed_at FROM canonical.session_grant"
                " WHERE tenant_id = %s AND scope_id = ANY(%s) AND commit_position <= %s"
                " AND (%s::text IS NULL OR session_id = %s)"
                " ORDER BY commit_position DESC, session_id, revision_no",
                (self.tenant, self.scopes, position, self.caller.session_id, self.caller.session_id)):
            identity = self.token("grant", [scope, session, version])
            line = self.line("Control", scope, {"kind": "session_grant", "revision_id": identity,
                                                 "time": _utc(observed)}, [], identity=identity)
            yield replace(line, sources=(Source(identity, ("A",), (), record_backed=False),))

    def events(self, position, detail):
        for rev, scope, channel, observed, witness, session, classes in self.conn.execute(
                "SELECT e.revision_id, r.home_scope, e.channel, e.observed_at, e.witness_principal,"
                " e.session_id, r.source_classes FROM canonical.event e JOIN canonical.record r"
                " USING (tenant_id, revision_id) WHERE e.tenant_id = %s AND r.home_scope = ANY(%s)"
                " AND e.channel <> 'task_checkpoint' AND r.archive_state = 'active'"
                " AND e.commit_position <= %s AND e.observed_at >= %s"
                " ORDER BY e.commit_position DESC, e.revision_id",
                (self.tenant, self.scopes, position, self.clock - timedelta(days=7))):
            if not self.usable(rev):
                continue
            excerpt = None
            if detail != "index" and set(classes) <= {"A", "M"}:
                target = reads.target(self.conn, self.caller, self.tenant, rev)
                excerpt = reads._text(self.committer, self.store, target)[:240].decode("utf-8", errors="ignore")
            fields = event_fields(channel, observed, coordination.attribution(witness, session), classes, excerpt)
            yield self.line("Recent event", scope, fields, [rev])

    def overlay(self, projected, position, checkpoint_cut):
        changes = {}
        # The outbox page and its durable coordinates share the same change-entry builder.
        for commit, observed, kind, refs in self.conn.execute(
                "SELECT o.commit_position, o.committed_at, o.event_kind, o.refs FROM canonical.outbox o"
                " WHERE o.tenant_id = %s AND o.commit_position <= %s AND (o.outbox_position > %s OR EXISTS ("
                " SELECT 1 FROM serving.hub_change h WHERE h.tenant_id = o.tenant_id AND h.projection_version = %s"
                " AND h.outbox_position = o.outbox_position))"
                " ORDER BY o.commit_position DESC, o.outbox_position",
                (self.tenant, position, projected, PROJECTION_VERSION)):
            if checkpoint_cut is not None and commit <= checkpoint_cut:
                break
            rows = list(self.conn.execute(
                "SELECT revision_id, home_scope FROM canonical.record WHERE tenant_id = %s"
                " AND commit_position = %s AND home_scope = ANY(%s)"
                " AND (revision_id = ANY(%s) OR kind = 'control') ORDER BY revision_id",
                (self.tenant, commit, self.scopes, [r for r in refs if is_id(r)])))
            visible = [(rev, scope) for rev, scope in rows if self.usable(rev)]
            if not visible and kind == "session_grant_revised" and len(refs) == 2 and refs[1] in self.scopes                     and self.caller.session_id in (None, refs[0]):
                visible = [(None, refs[1])]
            for rev, scope in visible:
                key = commit, scope
                entry = changes.setdefault(key, (observed, set(), set()))
                entry[1].add(kind)
                if rev is not None:
                    entry[2].add(rev)
        older, lines = 0, []
        for (commit, scope), (observed, kinds, refs) in changes.items():
            if checkpoint_cut is None and observed < self.clock - timedelta(days=7):
                older += 1
                continue
            fields = {"kind": "change", "time": _utc(observed), "changes": sorted(kinds)}
            line = self.line("Change", scope, fields, sorted(refs), identity=commit)
            if not refs:
                identity = self.token("grant-change", [scope, commit])
                line = replace(line, sources=(Source(identity, ("A",), (), record_backed=False),))
            lines.append(line)
        return lines, older


def _accounting_check(txn, scopes, expected):
    if not scopes:
        return
    actual = txn.conn.execute(
        "SELECT scope_id, evidence_epoch, barrier_epoch FROM canonical.epoch WHERE tenant_id = %s"
        " AND scope_id = ANY(%s) ORDER BY scope_id", (txn.tenant_id, scopes)).fetchall()
    if actual != expected:
        raise release.Reassemble()


def get(delivery, store, server_key, *, caller, connection_id, process_id, args, home_scope,
        operation="get_overview", revision=None):
    committer = delivery.committer
    tenant = committer.tenant_id
    level = args.get("level", "L0")
    scope = args.get("scope", home_scope if level == "L1" else None)
    task_ref, maximum, page_token = (args.get(k) for k in ("task_ref", "max_content", "continuation_token"))
    requested = args.get("detail")
    allowed = {"level", "scope", "task_ref", "detail", "max_content", "continuation_token"}
    if (set(args) - allowed or not isinstance(level, str) or level not in LEVEL_LIMITS or requested not in (None, *reads.LAYERS)
            or task_ref is not None and (not isinstance(task_ref, str) or not 1 <= len(task_ref) <= 128)
            or maximum is not None and (type(maximum) is not int or maximum < 0)):
        raise UpmsError("plan_invalid", reason="argument")
    detail = reads.served_layer(requested, ("index", "excerpt"))
    with reads.read_snapshot(committer.conninfo) as conn:
        if scope is not None:
            if not is_id(scope):
                raise UpmsError("not_found_or_unauthorized")
            authz.require_scope(conn, caller, scope, "r")
            scopes = [scope]
        else:
            scopes = reads.readable_scopes(conn, tenant, caller)
            if not scopes:
                authz.require_scope(conn, caller, home_scope, "r")
                scopes = [home_scope]
    selection = hashlib.sha256(canonical.dumps([operation, level, detail, task_ref, revision])).hexdigest()
    start, expected = 0, None
    if page_token is not None:
        token = tokens.verify(server_key, page_token, kind="continuation", tenant=tenant,
                              principal=caller.principal, bind=caller.session_id)
        extra = token.extra or {}
        if (token.scopes != tuple(sorted(scopes)) or extra.get("s") != selection
                or type(extra.get("n")) is not int or not isinstance(extra.get("f"), str)):
            raise UpmsError("position_unsatisfied", reason="token")
        start, expected = extra["n"], extra["f"]

    def opaque(kind, position, extra=None):
        return tokens.issue(server_key, kind=kind, tenant=tenant, principal=caller.principal, scopes=scopes,
                            position=position, extra=extra, bind=caller.session_id if kind == "continuation" else None)

    def build(bound, release_id):
        deadline = time.monotonic() + SCAN_SECONDS
        when = datetime.now(timezone.utc)
        position, mark, stale = 0, 0, True
        lines = []
        try:
            with reads.read_snapshot(committer.conninfo) as conn:
                scan = Scan(conn, deadline)
                state = Projection(scan, committer, store, caller, scopes, when)
                for s in scopes:
                    authz.require_scope(scan, caller, s, "r")
                snapshot = scan.execute("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                                        (tenant,)).fetchone()[0]
                epochs = scan.execute(
                    "SELECT scope_id, evidence_epoch, barrier_epoch FROM canonical.epoch WHERE tenant_id = %s"
                    " AND scope_id = ANY(%s) ORDER BY scope_id", (tenant, scopes)).fetchall()
                if revision is None:
                    position, projected, mark, stale = state.cut(snapshot)
                else:
                    position, projected, stale = snapshot, 0, False
                    authz.require(scan, caller, revision, "r")
                earlier, cp_cut = assemble(state, scopes, position, projected, detail, task_ref,
                                           operation, home_scope, revision, lines)
                if revision is not None and not lines:
                    raise UpmsError("not_found_or_unauthorized")
            result = pack(lines, earlier, cp_cut, position, stale, start, expected, detail,
                          level, operation, selection, opaque, release_id, bound, delivery.sizer)
            scan.check()
        except (ScanExpired, psycopg.errors.QueryCanceled):
            # Once the deadline has elapsed, a scoped cut may not be identifiable.
            # Return only the stale marker and the last known projected watermark.
            if revision is not None:
                raise UpmsError("position_unsatisfied", reason="projection_budget") from None
            fallback = lines[:8]
            try:
                result = pack(fallback, None, None, mark, True, 0, None, "index", level, operation, selection,
                              opaque, release_id, bound, delivery.sizer)
            except NothingFits:
                result = pack([], None, None, mark, True, 0, None, "index", level, operation, selection,
                              opaque, release_id, bound, delivery.sizer)
            return result
        result.validate = lambda txn: _accounting_check(txn, scopes, epochs)
        return result

    class_limit = LEVEL_LIMITS[level] if revision is None else CLASS_LIMITS["recall"]
    return delivery.read(caller=caller, connection_id=connection_id, process_id=process_id, operation=operation,
                         class_limit=class_limit, max_content=maximum, task_ref=task_ref,
                         scopes=scopes, home_scope=home_scope, build=build)


def assemble(state, scopes, position, projected, detail, task_ref, operation, home_scope, revision, lines):
    targeted = revision is not None
    if not targeted:
        task_hash = checkpoint.task_key(state.committer, home_scope, task_ref) if task_ref is not None else None
        rows = list(checkpoint.latest_rows(state.conn, state.tenant, scopes, position))
        own = ([row for row in checkpoint.latest_rows(state.conn, state.tenant, scopes, position, task_hash)]
               if task_hash is not None else rows)
        own = [row for row in own if row[2] == state.caller.principal and state.usable(row[0])]
        latest = max(own, key=lambda row: row[4], default=None)
        cp_cut = latest[4] if latest is not None else None
        if operation == "get_context" and task_ref is not None:
            lines.extend(state.checkpoints([latest] if latest else [], detail, include_closed=True))
        else:
            lines.extend(state.checkpoints(rows, detail))
    for rev, fields, refs, scope in coordination.projection_rows(
            state.conn, state.committer, scopes, position, state.clock, state.usable, revision):
        lines.append(state.line("Coordination", scope, {**fields, "revision_id": rev}, refs))
    if targeted:
        return None, None
    overlay, earlier = state.overlay(projected, position, cp_cut)
    if operation == "get_context" and task_ref is not None:
        # Continuation always leads with the checkpoint and its changes.
        place = 1 if latest else 0
        lines[place:place] = overlay
    else:
        lines.extend(state.controls(position))
        lines.extend(state.events(position, detail))
        lines.extend(overlay)
    return earlier, cp_cut


def pack(lines, earlier, cp_cut, position, stale, start, expected, detail, level, operation, selection, opaque,
         release_id, bound, sizer):
    public = [line.public(detail, stale) for line in lines]
    fingerprint = hashlib.sha256(canonical.dumps(public)).hexdigest()
    if expected is not None and expected != fingerprint:
        raise UpmsError("position_unsatisfied", reason="hub_projection_changed")
    total = len(lines)
    watermark = opaque("watermark", position)
    consistent = None if stale else opaque("snapshot", position)
    checkpoint_watermark = None if cp_cut is None else opaque("watermark", cp_cut)
    coverage = COVERAGE if level == "L0" and operation != "expand" else None

    def page(end):
        token = None if end == total or stale and earlier is None else opaque("continuation", position,
                                                 {"s": selection, "f": fingerprint, "n": end})
        counts = {"returned": end - start, "total": total if earlier is not None or not stale else None,
                  "remaining": total - end if earlier is not None or not stale else None}
        content = {"level": level, "projection_version": PROJECTION_VERSION, "lines": public[start:end],
                   "continuation_token": token, "coverage": coverage, "watermark": watermark,
                   "consistency_token": consistent, "checkpoint_watermark": checkpoint_watermark,
                   "stale": stale, "partial": stale, "earlier_changes": earlier,
                   "release_record_ref": release_id, **counts}
        if operation == "get_context":
            content["retrieval"] = "not_evaluated"
        text = "\n".join([DATA_NOTICE, *(part for part in (coverage, "Overview stale and partial." if stale else None)
                                         if part),
                          *(f"{line['title']} [{line['handle']}] " + _line_text(line) for line in public[start:end])])
        return render(content), text, token, counts

    fit = reads.fit_page(sizer, bound, start, total, page)
    if fit is None:
        # Smaller-layer requests restart enumeration; their pagination identity
        # differs because they project a different set of fields.
        raise NothingFits([{"tool": "upms_" + operation, "args": {"detail": "index"}}] if detail != "index" else [],
                          {"returned": 0, "remaining": total - start})
    end, (result, text, token, counts) = fit
    returned = lines[start:end]
    refs = list(dict.fromkeys(s.revision for line in returned for s in line.sources if s.record_backed))
    return Content(text, refs, "cut" if token or stale else "complete", detail, counts, result=result,
                   hub_lines=[line.handle for line in returned] if operation != "expand" else [])


def _line_text(line):
    if "decision" in line:
        decision = line["decision"]
        state = " · ".join([decision["status"], decision["display"], *decision["labels"]])
        if "value" in line:
            state += " " + line["value"]
    elif "checkpoint" in line:
        state = render(line["checkpoint"])
    else:
        state = line.get("value", line.get("excerpt", line.get("completion", line.get("status", line.get("kind", "")))))
    related = {k: line[k] for k in ("author", "source_classes", "overdue", "due", "completion",
                                     "conflicts", "possible_duplicate_key") if line.get(k)}
    return state + (" " + render(related) if related else "")
