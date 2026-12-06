"""Deterministic overview and continuation projections (D4 §§11, 12.2)."""
from __future__ import annotations

import hashlib
import hmac
import json
import time
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone

import psycopg

from . import authz, backup, canonical, checkpoint, coordination, escalation, hub_storage, outbox, reads, release, rendering, tokens
from .delivery import CLASS_LIMITS, DATA_NOTICE, Content, NothingFits
from .errors import UpmsError
from .ids import is_id


def _utc(value):
    """A stored time as UTC ISO 8601 (D4 §5.1), whatever the database session's time zone."""
    return None if value is None else value.astimezone(timezone.utc).isoformat()


def _context_fingerprint(hub, hits):
    return hashlib.sha256((hub + hits).encode("ascii")).hexdigest()


PROJECTION_VERSION = 1
SCAN_COMMITS = 1000
SCAN_SECONDS = 0.2
LINE_SOURCE_LIMIT = 8
LINE_DEPENDENCY_LIMIT = coordination.LINE_DEPENDENCY_LIMIT
CHECKPOINT_EXCERPT_CHARS = 2048
PAGE_CHARS = 64 * 1024
FINGERPRINT_CHARS = 1024
LEVEL_LIMITS = {"L0": 1500, "L1": 3000}
COVERAGE = "Conflict detection covers identical coordination keys only; the rest of memory is unscreened in Slice 1."
CONTROL_KINDS = ("correction", "suppression", "redaction", "deletion_request", "permission_revision")
CHECKPOINT_HEADINGS = ["objective", "confirmed_work", "decision_refs", "open_questions",
                       "obligation_refs", "blockers", "artifact_refs", "next_steps"]


def consumer(committer, store):
    def project(conn, entry):
        effect = None
        # The materialized data belongs to the source, never to a reader or page.
        # Recheck that source under the committer fence before writing. On replay
        # the insert is idempotent, even if its watermark commit was interrupted.
        if entry.event_kind in ("event_committed", "correction_applied", "redaction_applied", "suppression_applied"):
            try:
                committer.internal(lambda txn: _project_events(txn, store, entry))
            except UpmsError as error:
                if error.code != "payload_unavailable":
                    raise
                # Read-time catch-up can still reconstruct authorized source lines.
                effect = {"projection": "payload_unavailable"}

        conn.execute(
            "INSERT INTO serving.hub_change (tenant_id, projection_version, outbox_position, commit_position)"
            " VALUES (%s, %s, %s, %s) ON CONFLICT DO NOTHING",
            (committer.tenant_id, PROJECTION_VERSION, entry.position, entry.commit_position))
        return effect
    return outbox.Consumer(committer.conninfo, committer.tenant_id, "projection", project)


def _project_events(txn, store, entry):
    tenant, conn = txn.tenant_id, txn.conn
    refs = [ref for ref in entry.refs if is_id(ref)]
    if entry.event_kind == "suppression_applied":
        refs = [ref for targets, in conn.execute(
            "SELECT target_refs FROM canonical.control WHERE tenant_id=%s AND revision_id=ANY(%s)",
            (tenant, refs)) for ref in targets]
    for revision, scope, owner, channel, observed, precision, witness, session, classes in conn.execute(
            "SELECT e.revision_id, r.home_scope, s.owner, e.channel, e.observed_at,e.observed_precision,"
            " e.witness_principal, e.session_id, r.source_classes FROM canonical.event e"
            " JOIN canonical.record r USING (tenant_id, revision_id)"
            " JOIN canonical.scope s ON (s.tenant_id,s.scope_id)=(r.tenant_id,r.home_scope)"
            " WHERE e.tenant_id=%s AND e.revision_id=ANY(%s) AND r.kind='event'"
            " AND r.archive_state='active' AND e.channel<>'task_checkpoint'"
            " AND e.committed_at >= %s - interval '7 days'",
            (tenant, refs, txn.committed_at)):
        caller = authz.Caller(owner, route="proactive")
        if not authz.readable(conn, caller, revision) or rendering.inactive(conn, tenant, [revision]):
            continue
        excerpt = None
        if set(classes) <= {"A", "M"}:
            target = reads.target(conn, caller, tenant, revision)
            excerpt = reads._text(txn._committer, store, target)[:240].decode("utf-8", errors="ignore")
        fields = event_fields(channel, observed, precision, coordination.attribution(witness, session), classes, excerpt)
        hub_storage.store_event(txn, scope, revision, fields)
    removed = conn.execute(
        "DELETE FROM serving.hub_line h USING canonical.event e"
        " WHERE (e.tenant_id,e.revision_id)=(h.tenant_id,h.handle) AND h.tenant_id=%s"
        " AND e.committed_at < %s - interval '7 days'", (tenant, txn.committed_at)).rowcount
    if removed:
        hub_storage.record_exit(txn)


@dataclass(frozen=True)
class Source:
    revision: str
    classes: tuple[str, ...]
    tags: tuple[str, ...]
    record_backed: bool = True
    spans: tuple[int, ...] = ()


@dataclass(frozen=True)
class Line:
    handle: str
    title: str
    scope: str
    fields: dict
    sources: tuple[Source, ...]

    def public(self, detail, stale, *, check=None):
        sources, tags, classes = [], set(), set()
        for source in self.sources:
            if check is not None:
                check()
            if len(sources) < LINE_SOURCE_LIMIT:
                cited = {"revision_id": source.revision, "classes": list(source.classes)}
                if source.spans:
                    cited.update(spans=list(source.spans), support="unassessed")
                sources.append(cited)
            tags.update(source.tags)
            classes.update(source.classes)
        result = {"handle": self.handle, "title": self.title, "scope": self.scope, "sources": sources,
                  "tags": sorted(tags), "source_classes": sorted(classes), "stale": stale, "partial": stale}
        if not any(source.get("spans") for source in sources):
            result["label"] = "orientation"
        omitted = len(self.sources) - len(sources)
        if omitted:
            result["sources_omitted"] = omitted
        if detail == "index":
            metadata = ("kind", "status", "completion", "overdue", "conflicts", "conflicts_omitted",
                        "unknown_conflicts_omitted", "possible_duplicate_key", "more_possible_duplicates",
                        "headings", "availability")
            result.update({name: self.fields[name] for name in metadata if name in self.fields})
            if "checkpoint" in self.fields:
                result["headings"] = CHECKPOINT_HEADINGS
            if "decision" in self.fields:
                decision = self.fields["decision"]
                result["decision"] = {"status": decision["status"], "labels": decision["labels"]}
        else:
            result.update(self.fields)
        return result


def event_fields(channel, observed, precision, author, classes, text=None):
    fields = {"kind": channel, "time": _utc(observed), "time_precision": precision, "author": author}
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
    def __init__(self, conn, committer, store, caller, scopes, clock, *, proactive):
        self.conn, self.committer, self.store = conn, committer, store
        self.tenant, self.scopes, self.clock = committer.tenant_id, scopes, clock
        self.caller = replace(caller, route="proactive") if proactive else caller
        self.checked = {}
        self.source_meta = {}
        self.context_checkpoint = None
        self.checkpoint_objectives = {}

    def token(self, namespace, value):
        return hmac.digest(self.committer.content_key(), canonical.dumps(["hub", namespace, value]), "sha256")[:16].hex()

    def usable(self, revision):
        self.conn.check()
        if revision not in self.checked:
            self.checked[revision] = (authz.readable(self.conn, self.caller, revision)
                                      and not rendering.inactive(self.conn, self.tenant, [revision]))
        return self.checked[revision]

    def inspect(self, revision):
        self.conn.check()
        return authz.readable(self.conn, replace(self.caller, route="inspection"), revision)

    def source(self, revision):
        if revision not in self.source_meta:
            classes, tags, spans = self.conn.execute(
                "SELECT source_classes, restriction_tags, ARRAY(SELECT span_no FROM canonical.span s"
                " WHERE (s.tenant_id, s.revision_id) = (r.tenant_id, r.revision_id) ORDER BY span_no LIMIT %s)"
                " FROM canonical.record r WHERE tenant_id = %s AND revision_id = %s",
                (LINE_SOURCE_LIMIT, self.tenant, revision)).fetchone()
            self.source_meta[revision] = Source(revision, tuple(sorted(classes)), tuple(sorted(tags)),
                                                spans=tuple(spans))
        return self.source_meta[revision]

    def line(self, title, scope, fields, refs, *, identity=None, bounded=True):
        """Build a complete line, or mark it omitted if its dependencies exceed the bound."""
        handle = self.token(title, [scope, identity if identity is not None else refs[0]])
        seen, sources = set(), []
        for ref in refs:
            self.conn.check()
            if ref not in seen:
                if bounded and len(sources) == LINE_DEPENDENCY_LIMIT:
                    return None
                seen.add(ref)
                sources.append(self.source(ref))
        return Line(handle, title, scope, fields, tuple(sources))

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
        for rev, scope, witness, session, _ in rows:
            self.conn.check()
            try:
                _, doc, refs = checkpoint.project(self.conn, self.committer, self.store, self.caller, rev,
                                                  check=self.conn.check)
            except UpmsError as error:
                if error.code != "payload_unavailable":
                    raise
                fields = {"kind": "task_checkpoint", "availability": "payload_unavailable",
                          "author": coordination.attribution(witness, session), "revision_id": rev}
                yield self.line("Task checkpoint", scope, fields, [rev])
                continue
            state = doc["task_state"]
            if state == "open" or include_closed:
                self.checkpoint_objectives[rev] = doc["objective"]
                fields = {"kind": "task_checkpoint", "status": state, "author": doc["author"],
                          "headings": CHECKPOINT_HEADINGS, "revision_id": rev}
                if detail != "index":
                    try:
                        if len(refs) > LINE_DEPENDENCY_LIMIT:
                            raise ProjectionTooLarge()
                        _render(doc, self.conn.check, limit=CHECKPOINT_EXCERPT_CHARS)
                    except ProjectionTooLarge:
                        fields["excerpt_omitted"] = True
                    else:
                        fields["checkpoint"] = doc
                        fields.pop("headings")  # The excerpt already carries the named checkpoint fields.
                yield self.line("Task checkpoint", scope, fields, refs if "checkpoint" in fields else [rev])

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
            self.conn.check()
            identity = self.token("grant", [scope, session, version])
            line = self.line("Control", scope, {"kind": "session_grant", "revision_id": identity,
                                                 "time": _utc(observed)}, [], identity=identity)
            yield replace(line, sources=(Source(identity, ("A",), (), record_backed=False),))

    def events(self, position, detail):
        leases = {}
        for rev, scope, channel, observed, precision, witness, session, classes, version, sealed in self.conn.execute(
                "SELECT e.revision_id, r.home_scope, e.channel, e.observed_at, e.observed_precision, e.witness_principal,"
                " e.session_id, r.source_classes, h.key_version, h.sealed FROM canonical.event e"
                " JOIN canonical.record r USING (tenant_id, revision_id)"
                " LEFT JOIN serving.hub_line h ON (h.tenant_id,h.scope_id,h.handle)"
                " = (r.tenant_id,r.home_scope,r.revision_id) AND %s <> 'index'"
                " WHERE e.tenant_id = %s AND r.home_scope = ANY(%s)"
                " AND r.kind = 'event' AND e.channel <> 'task_checkpoint' AND r.archive_state = 'active'"
                " AND e.commit_position <= %s AND e.committed_at >= %s"
                " ORDER BY e.commit_position DESC, e.revision_id",
                (detail, self.tenant, self.scopes, position, self.clock - timedelta(days=7))):
            if not self.usable(rev):
                continue
            fields = event_fields(channel, observed, precision, coordination.attribution(witness, session), classes)
            if detail != "index":
                try:
                    quotes = set(classes) <= {"A", "M"}
                    target = reads.target(self.conn, self.caller, self.tenant, rev) if quotes else None
                    if quotes and sealed is not None:
                        # A derived excerpt never bypasses its source's unit key.
                        reads._payload_key(self.committer, target)
                    stored = hub_storage.read_event(self.conn, self.committer, scope, rev, version, sealed, leases)
                    if stored is not None:
                        if quotes and "excerpt" in stored:
                            fields["excerpt"] = stored["excerpt"]
                    elif quotes:
                        fields["excerpt"] = reads._text(self.committer, self.store, target)[:240].decode(
                            "utf-8", errors="ignore")
                except UpmsError as error:
                    if error.code != "payload_unavailable":
                        raise
                    fields["availability"] = "payload_unavailable"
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
            self.conn.check()
            if checkpoint_cut is not None and commit <= checkpoint_cut:
                break
            rows = list(self.conn.execute(
                "SELECT revision_id, home_scope FROM canonical.record WHERE tenant_id = %s"
                " AND commit_position = %s AND home_scope = ANY(%s)"
                " AND (revision_id = ANY(%s) OR kind = 'control') ORDER BY revision_id",
                (self.tenant, commit, self.scopes, [r for r in refs if is_id(r)])))
            visible = [(rev, scope) for rev, scope in rows if self.usable(rev)]
            if (not visible and kind == "session_grant_revised" and len(refs) == 2 and refs[1] in self.scopes
                    and self.caller.session_id in (None, refs[0])):
                visible = [(None, refs[1])]
            for rev, scope in visible:
                key = commit, scope
                entry = changes.setdefault(key, (observed, set(), {}))
                entry[1].add(kind)
                if rev is not None:
                    entry[2][rev] = None
        older, lines = 0, []
        for (commit, scope), (observed, kinds, refs) in changes.items():
            self.conn.check()
            if checkpoint_cut is None and observed < self.clock - timedelta(days=7):
                older += 1
                continue
            fields = {"kind": "change", "time": _utc(observed), "changes": sorted(kinds)}
            line = self.line("Change", scope, fields, refs, identity=commit)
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
        operation="get_overview", revision=None, jobs=None, processing=None, configuration=1, ordering=1):
    deadline = time.monotonic() + SCAN_SECONDS
    when = datetime.now(timezone.utc)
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
    detail = reads.served_layer(requested, reads.LAYERS if revision is not None else ("index", "excerpt"))
    class_limit = LEVEL_LIMITS[level] if revision is None else CLASS_LIMITS["recall"]
    index_calls = None
    if revision is not None and detail != "index":
        next_args = {"revision": revision, "detail": "index"}
        if task_ref is not None:
            next_args["task_ref"] = task_ref
        index_calls = [{"tool": "upms_expand", "args": next_args}]
    elif revision is not None and (page_token is not None or maximum is not None and maximum < class_limit):
        index_args = {"revision": revision, "detail": "index", "max_content": class_limit}
        if task_ref is not None:
            index_args["task_ref"] = task_ref
        index_calls = [{"tool": "upms_expand", "args": index_args}]
    elif revision is None and (detail != "index" or page_token is not None
                               or maximum is not None and maximum < class_limit):
        index_args = {k: args[k] for k in ("level", "scope", "task_ref") if args.get(k) is not None}
        if detail == "index":
            index_args["max_content"] = class_limit
        index_calls = [{"tool": "upms_" + operation, "args": {**index_args, "detail": "index"}}]
    budget_next_calls = index_calls or []
    with reads.read_snapshot(committer.conninfo) as conn:
        if revision is not None:
            authz.require(conn, caller, revision, "r")
            scopes = [conn.execute("SELECT home_scope FROM canonical.record WHERE revision_id = %s",
                                   (revision,)).fetchone()[0]]
        elif scope is not None:
            if not is_id(scope):
                raise UpmsError("not_found_or_unauthorized")
            authz.require_record_scope(conn, caller, scope)
            scopes = [scope]
        else:
            scopes = reads.readable_scopes(conn, tenant, caller)
            if not scopes:
                authz.require_record_scope(conn, caller, home_scope)
                scopes = [home_scope]
    selection = hashlib.sha256(canonical.dumps([operation, level, detail, task_ref, revision])).hexdigest()
    start, expected, hit_start, hit_expected, cursor, retrieval_position = 0, None, 0, None, None, None
    if page_token is not None:
        token = tokens.verify(server_key, page_token, kind="continuation", tenant=tenant,
                              principal=caller.principal, bind=caller.session_id, plan=selection)
        extra = token.extra or {}
        if (token.scopes != tuple(sorted(scopes))
                or not page_token.startswith(tokens.COMPACT_PREFIX) and extra.get("s") != selection
                or type(extra.get("n")) is not int or not isinstance(extra.get("f"), str)):
            raise UpmsError("position_unsatisfied", reason="token")
        start, expected = extra["n"], extra["f"]
        if operation == "get_context":
            hit_start, cursor, retrieval_position = extra.get("h", 0), extra.get("c"), token.position
            hit_expected = extra.get("g")
            if (type(hit_start) is not int or hit_start < 0 or cursor is not None
                    and (not isinstance(cursor, list) or len(cursor) != 3 or type(cursor[0]) is not int
                         or not all(is_id(value) for value in cursor[1:]))):
                raise UpmsError("position_unsatisfied", reason="token")

    def opaque(kind, position, extra=None):
        compact = operation == "get_context"
        plan = extra["s"] if compact and kind == "continuation" else None
        if plan is not None:
            extra = {key: value for key, value in extra.items() if key != "s"}
        return tokens.issue(server_key, kind=kind, tenant=tenant, principal=caller.principal, scopes=scopes,
                            position=position, extra=extra, bind=caller.session_id if kind == "continuation" else None,
                            compact=compact, plan=plan)

    def build(bound, release_id):
        from . import restore_coverage

        scan = Scan(None, deadline)
        position, as_of, epochs, known_total = 0, None, None, None
        lines, restore_lines = [], None
        try:
            scan.check()
            with reads.read_snapshot(committer.conninfo) as conn:
                scan.conn = conn
                state = Projection(scan, committer, store, caller, scopes, when, proactive=revision is None)
                if revision is None:
                    for s in scopes:
                        authz.require_record_scope(scan, caller, s)
                else:
                    authz.require(scan, caller, revision, "r")
                snapshot, snapshot_time = scan.execute(
                    "SELECT last_position, last_committed_at FROM upms_meta.tenant WHERE tenant_id = %s",
                    (tenant,)).fetchone()
                restore_lines = restore_coverage.required(
                    restore_coverage.gap_lines, scan, tenant, retry_query_cancel=True)
                epochs = scan.execute(
                    "SELECT scope_id, evidence_epoch, barrier_epoch FROM canonical.epoch WHERE tenant_id = %s"
                    " AND scope_id = ANY(%s) ORDER BY scope_id", (tenant, scopes)).fetchall()
                if revision is None:
                    position, projected, _, stale = state.cut(snapshot)
                else:
                    position, projected, stale = snapshot, 0, False
                if stale:
                    stamp = scan.execute(
                        "SELECT committed_at FROM canonical.outbox WHERE tenant_id = %s AND commit_position = %s"
                        " ORDER BY outbox_position LIMIT 1", (tenant, position)).fetchone()
                    as_of = stamp[0] if stamp else None
                else:
                    as_of = snapshot_time
                if level == "L0" and revision is None:
                    if getattr(committer, "replica_protection", None) is not None:
                        warning = committer.replica_protection(scan, now=when)["l0_line"]
                    else:
                        warning = backup.protection(scan, tenant, now=when)["l0_line"]
                    if warning:
                        lines.append(state.line("Backup", home_scope, {"kind": "backup_warning", "status": warning},
                                                [], identity="backup"))
                earlier, cp_cut = assemble(state, scopes, position, projected, detail, task_ref,
                                           operation, home_scope, revision, lines)
                known_total = len(lines)
                if revision is not None and not lines:
                    raise UpmsError("not_found_or_unauthorized")
                retrieval = None
                if operation == "get_context":
                    from . import search

                    checkpoint_ref = state.context_checkpoint
                    objective = state.checkpoint_objectives.get(checkpoint_ref)
                    query = objective or task_ref
                    scan.check()
                    started = time.monotonic()
                    conn.execute("SELECT set_config('statement_timeout', '0', true)")
                    cap = min(search.CLASS_CAPS["recall"][0], search.WORK_BUDGET)
                    with escalation.engine_window(delivery, caller, task_ref, cap) as budget:
                        retrieval = search.context_hits(
                            conn, delivery, jobs, state.caller, query, processing,
                            search.served(configuration, ordering), scopes,
                            snapshot if retrieval_position is None else retrieval_position, home_scope, cursor,
                            budget, checkpoint_ref, task_ref, checkpoint_query=bool(objective))
                    scan.deadline += time.monotonic() - started
            def project(layer, selection_key, fingerprint):
                return pack(lines, earlier, cp_cut, position, stale, start, fingerprint, layer,
                            level, operation, selection_key, opaque, release_id, bound, delivery.sizer,
                            as_of=as_of, check=scan.check, budget_next_calls=budget_next_calls,
                            restore_lines=restore_lines,
                            continuation_args={**{k: v for k, v in args.items() if k != "continuation_token"},
                                               **({"detail": layer} if layer != detail else {})},
                            retrieval=retrieval, hit_start=hit_start, hit_expected=hit_expected, cursor=cursor,
                            retrieval_position=snapshot if retrieval_position is None else retrieval_position)

            try:
                result = project(detail, selection, expected)
            except NothingFits:
                if page_token is None or detail == "index" or escalation.grant.get() is None:
                    raise
                index_selection = hashlib.sha256(canonical.dumps(
                    [operation, level, "index", task_ref, revision])).hexdigest()
                result = project("index", index_selection, None)
            scan.check()
        except (ScanExpired, psycopg.errors.QueryCanceled):
            if restore_lines is None:
                # The main snapshot may have timed out before reading the gap.
                # Retry coverage alone with independent connection and SQL bounds.
                conninfo = psycopg.conninfo.make_conninfo(committer.conninfo, connect_timeout=2)
                try:
                    with reads.read_snapshot(conninfo) as conn:
                        conn.execute("SELECT set_config('statement_timeout', %s, true)",
                                     (str(int(SCAN_SECONDS * 1000)),))
                        restore_lines = restore_coverage.gap_lines(conn, tenant)
                except psycopg.Error:
                    raise restore_coverage.CoverageUnavailable() from None
            try:
                result = partial_page(lines, known_total, position, as_of, level, operation, selection,
                                      opaque, release_id, bound, delivery.sizer,
                                      restore_lines=restore_lines)
            except NothingFits as nf:
                raise NothingFits(index_calls or [], nf.counts, minimum=nf.minimum) from None
        if epochs is not None:
            result.validate = lambda txn: _accounting_check(txn, scopes, epochs)
        return result

    return delivery.read(caller=replace(caller, route="inspection"),
                         connection_id=connection_id, process_id=process_id, operation=operation,
                         class_limit=class_limit, max_content=maximum, task_ref=task_ref,
                         scopes=scopes, home_scope=home_scope, build=build,
                         proactive=revision is None)


def assemble(state, scopes, position, projected, detail, task_ref, operation, home_scope, revision, lines):
    targeted = revision is not None
    if not targeted:
        task_hash = checkpoint.task_key(state.committer, home_scope, task_ref) if task_ref is not None else None
        task_continuation = operation == "get_context" and task_ref is not None
        rows = list(checkpoint.latest_rows(state.conn, state.tenant, scopes, position, state.usable,
                                           task_hash if task_continuation else None, check=state.conn.check))
        candidates = rows
        if task_hash is not None and not task_continuation:
            candidates = checkpoint.latest_rows(state.conn, state.tenant, scopes, position, state.usable,
                                                task_hash, check=state.conn.check)
        latest = None
        for row in candidates:
            state.conn.check()
            if row[2] == state.caller.principal and (latest is None or row[4] > latest[4]):
                latest = row
        cp_cut = latest[4] if latest is not None else None
        if operation == "get_context" and latest is not None:
            state.context_checkpoint = latest[0]
        if operation == "get_context" and task_ref is not None:
            lines[:0] = state.checkpoints([latest] if latest else [], detail, include_closed=True)
        else:
            lines.extend(state.checkpoints(rows, detail))
            if operation == "get_context" and latest is not None:
                for i, line in enumerate(lines):
                    if line is not None and line.fields.get("revision_id") == latest[0]:
                        lines.insert(0, lines.pop(i))
                        break
    for rev, fields, refs, scope in coordination.projection_rows(
            state.conn, state.committer, scopes, position, state.clock, state.usable, revision, check=state.conn.check,
            inspect=state.inspect, deleted=lambda ref: authz.deleted_link(state.conn, state.caller, ref)):
        lines.append(state.line("Coordination", scope, {**fields, "revision_id": rev}, refs, bounded=not targeted))
    if targeted:
        return None, None
    if not task_continuation:
        lines.extend(state.controls(position))
        lines.extend(state.events(position, detail))
    overlay, earlier = state.overlay(projected, position, cp_cut)
    if task_continuation:
        # Continuation always leads with the checkpoint and its changes.
        place = 1 if latest else 0
        lines[place:place] = overlay
    else:
        lines.extend(overlay)
    return earlier, cp_cut


def partial_page(lines, known_total, position, as_of, level, operation, selection, opaque, release_id, bound, sizer,
                 *, restore_lines=()):
    # Retain the same compact projection as an ordinary index read. Large
    # lines are omitted as a unit so their computed qualifications stay intact.
    locators = []
    for line in lines[:8]:
        if (line is not None and len(line.sources) <= LINE_SOURCE_LIMIT
                and all(len(source.tags) <= 8 for source in line.sources)
                and sum(len(tag) for source in line.sources for tag in source.tags) <= 256):
            locators.append(line)
    options = {"as_of": as_of, "partial_total": known_total, "enumerated": len(lines), "restore_lines": restore_lines}
    for candidates in (locators, []):
        try:
            return pack(candidates, None, None, position, True, 0, None, "index", level, operation,
                        selection, opaque, release_id, bound, sizer, **options)
        except NothingFits:
            if not candidates:
                raise


class ProjectionTooLarge(Exception):
    """A bounded materialization would exceed its character limit."""


def _json_parts(value, check):
    encoder = json.JSONEncoder(sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    for i, part in enumerate(encoder.iterencode(value)):
        if check is not None and i % 32 == 0:
            check()
        yield part
    if check is not None:
        check()


def _render(value, check, *, limit=PAGE_CHARS):
    parts, length = [], 0
    for part in _json_parts(value, check):
        length += len(part)
        if limit is not None and length > limit:
            raise ProjectionTooLarge()
        parts.append(part)
    return "".join(parts)


def _fingerprint_line(digest, value, check):
    for part in _json_parts(value, check):
        for start in range(0, len(part), FINGERPRINT_CHARS):
            if check is not None:
                check()
            digest.update(part[start:start + FINGERPRINT_CHARS].encode("utf-8"))
    digest.update(b"\0")


def pack(lines, earlier, cp_cut, position, stale, start, expected, detail, level, operation, selection, opaque,
         release_id, bound, sizer, *, as_of=None, check=None, partial_total=None, enumerated=None,
         budget_next_calls=(), restore_lines=(), continuation_args=None, retrieval=None, hit_start=0,
         cursor=None, retrieval_position=None, hit_expected=None):
    public, selected = [], []
    digest = hashlib.sha256()
    has_coordination = False
    for line in lines:
        if check is not None:
            check()
        if line is None:
            continue
        item = line.public(detail, stale, check=check)
        public.append(item)
        selected.append(line)
        if enumerated is None and operation != "expand":
            _fingerprint_line(digest, item, check)
        has_coordination |= line.title == "Coordination"
    total = len(selected)
    hits, retrieval_coverage, next_cursor = retrieval or (
        [], {"status": "not_evaluated", "reason": "overview_scan_stopped"}, None)
    hit_fingerprint = hashlib.sha256(canonical.dumps(
        [(row[0]["revision_ref"], row[0].get("proposal_ref"), row[0].get("selected_span")) for row in hits]
    )).hexdigest() if operation == "get_context" else None
    if hit_start > len(hits) or isinstance(hit_expected, str) and hit_expected != hit_fingerprint:
        raise UpmsError("position_unsatisfied", reason="context_projection_changed")
    if next_cursor is not None and cursor is not None and tuple(next_cursor) <= tuple(cursor):
        next_cursor = None
    dependency_omitted = len(lines) - total
    digest.update(str(dependency_omitted).encode("ascii"))
    fingerprint = digest.hexdigest()
    if expected is not None:
        current = _context_fingerprint(fingerprint, hit_fingerprint) if hit_expected is True else fingerprint
        if expected != current:
            reason = "context_projection_changed" if hit_expected is True else "hub_projection_changed"
            raise UpmsError("position_unsatisfied", reason=reason)
    known_total = len(lines) if enumerated is None else partial_total
    remaining_total = total if enumerated is None else known_total
    partial = stale or bool(dependency_omitted)
    context = operation == "get_context"
    watermark = opaque("watermark", position) if stale or not context else None
    consistent = None if stale else opaque("snapshot", position)
    hit_snapshot = (opaque("snapshot", retrieval_position) if hits and retrieval_position is not None
                    and (stale or retrieval_position != position) else None)
    projected_hits = [row[0 if detail == "index" else 1] for row in hits]
    versions = retrieval_coverage.get("versions")
    retrieval_coverage = {key: value for key, value in retrieval_coverage.items() if key != "versions"}
    checkpoint_watermark = None if cp_cut is None else opaque("watermark", cp_cut)
    coverage = COVERAGE if operation != "expand" and (level == "L0" or has_coordination) else None
    coverage_chars = len(_render(restore_lines, check, limit=None)) + 32 if restore_lines else 0

    def line_text(line):
        if line.get("kind") == "backup_warning":
            part = line["status"]
        else:
            state = (_checkpoint_text(line["checkpoint"]) if context and "checkpoint" in line
                     else _line_text(line, check))
            part = f"{line['title']} [{line['handle']}] " + state
        if operation != "expand":
            citations = [f"record {source['revision_id']} span {span}; support unassessed"
                         for source in line["sources"] for span in source.get("spans", ())]
            part = f"[{' | '.join(citations) if citations else 'orientation'}] {part}"
        return part

    def page(end, first=start, *, measure=False, hit_end=hit_start, hit_first=hit_start):
        if check is not None:
            check()
        token = None
        if enumerated is None and (end < total or hit_end < len(hits) or next_cursor is not None):
            fields = {"s": selection, "f": fingerprint, "n": end}
            if operation == "get_context":
                advance = hit_end == len(hits) and next_cursor is not None
                if hit_end and not advance:
                    fields.update(h=hit_end, g=True, f=_context_fingerprint(fingerprint, hit_fingerprint))
                if current_cursor := next_cursor if advance else cursor:
                    fields["c"] = current_cursor
            token = opaque("continuation", retrieval_position if operation == "get_context" else position, fields)
        counts = {"returned": end - first, "total": known_total,
                  "remaining": remaining_total - end if remaining_total is not None else None}
        if enumerated is not None:
            counts["enumerated"] = enumerated
            counts["omitted"] = enumerated - counts["returned"]
        elif dependency_omitted:
            counts["omitted"] = dependency_omitted
        content = {"level": level, "projection_version": PROJECTION_VERSION, "lines": public[first:end],
                   "continuation_token": token, "coverage": coverage, "watermark": watermark,
                   "as_of": _utc(as_of), "consistency_token": consistent, "checkpoint_watermark": checkpoint_watermark,
                   "stale": stale, "partial": partial, "earlier_changes": earlier,
                   "release_record_ref": release_id, **counts}
        if operation == "get_context":
            del content["release_record_ref"]  # Already sent in the control envelope.
            content["retrieval"] = {"items": projected_hits[hit_first:hit_end], "coverage": retrieval_coverage,
                                    "returned": hit_end - hit_first, "omitted": len(hits) - hit_end,
                                    "more_windows": next_cursor is not None}
            if watermark is None:
                del content["watermark"]  # A current consistency token already names the hub's cut.
            if hit_snapshot is not None:
                content["retrieval"]["snapshot_token"] = hit_snapshot
            if versions is not None:
                content["retrieval"]["versions"] = versions
        if restore_lines:
            content["restore_coverage"] = restore_lines
        text = [DATA_NOTICE]
        if coverage:
            text.append(coverage)
        text.extend(restore_lines)
        if stale:
            text.append("Overview stale and partial.")
        elif dependency_omitted:
            text.append(f"Lines omitted because of the source dependency limit: {dependency_omitted}.")
        text_length = sum(len(part) + 1 for part in text) - sum(len(line) + 1 for line in restore_lines)
        try:
            for i in range(first, end):
                if check is not None:
                    check()
                line = public[i]
                if not measure and len(line.get("value", "")) > PAGE_CHARS:
                    return None
                part = line_text(line)
                text_length += len(part) + 1
                if not measure and text_length > PAGE_CHARS:
                    return None
                text.append(part)
            if operation == "get_context":
                skipped = ", ".join(sorted({part["reason"] for part in retrieval_coverage.get("skipped", [])}))
                limitation = retrieval_coverage.get("reason") or skipped
                suffix = f" ({limitation})" if limitation else ""
                text.append(f"Retrieval: {retrieval_coverage['status']}{suffix}.")
                for item in projected_hits[hit_first:hit_end]:
                    text.append(_retrieval_text(item))
            result = _render(content, check, limit=None if measure else PAGE_CHARS + coverage_chars)
        except ProjectionTooLarge:
            return None
        return result, "\n".join(text), token, counts

    hit_end = hit_start
    if operation == "get_context":
        from .search import EXCERPT_TOKENS, _cut

        end = start
        fixed = reads.page_size(sizer, page(start, measure=True))
        room = max(0, bound - fixed)
        hub_quota = room // 4
        hub_size = retrieval_size = 0
        # A checkpoint is an indivisible first hub line. Overflow cuts the
        # rest of its lane and leaves the checkpoint ahead of the retrieval.
        checkpoint_end = start + int(start == 0 and total > 0 and public[0].get("kind") == "task_checkpoint")

        def row_size(row, render):
            return sizer.count(_render(row, check)) + sizer.count(render(row))

        def minimum_row(index):
            return hits[index][0]

        def grow_hub(limit):
            nonlocal end, hub_size
            while end < total:
                row = public[end]
                size = row_size(row, line_text)
                if end >= checkpoint_end and hub_size + size > limit:
                    return
                end += 1
                hub_size += size

        def shorter(index, limit):
            minimum, excerpt = minimum_row(index), hits[index][1]
            original = excerpt.get("excerpt")
            if detail == "index" or not original or original == minimum.get("excerpt"):
                return None
            least = row_size(minimum, _retrieval_text)
            if least > limit:
                return None
            best = minimum, least
            lo, hi = EXCERPT_TOKENS + 1, sizer.count(original) - 1
            while lo <= hi:
                mid = (lo + hi) // 2
                row = {**excerpt, "excerpt": _cut(original, sizer, mid)}
                size = row_size(row, _retrieval_text)
                if size <= limit:
                    best = row, size
                    lo = mid + 1
                else:
                    hi = mid - 1
            return best

        def grow_retrieval(limit):
            nonlocal hit_end, retrieval_size
            while hit_end < len(hits):
                row = projected_hits[hit_end]
                size = row_size(row, _retrieval_text)
                if retrieval_size + size > limit:
                    fitted = shorter(hit_end, limit - retrieval_size)
                    if fitted is None:
                        return
                    projected_hits[hit_end], size = fitted
                hit_end += 1
                retrieval_size += size

        grow_hub(hub_quota)
        grow_retrieval(room - hub_size)
        # The hub reuses what retrieval leaves (D4 §10.8: unused share reusable; X21), also after
        # an oversized checkpoint once packing has left retrieval no hit to place. Lines taken
        # that way yield first if the measured page overflows, so reuse never costs a hit.
        quota_end = end
        if hub_size <= hub_quota or hit_end >= len(hits):
            grow_hub(room - retrieval_size)

        fit = None
        while end >= checkpoint_end:
            if hit_end == hit_start and hit_start < len(hits):
                # Try the real one-hit page even when the row estimate could
                # not reserve it. The page's continuation and JSON vary.
                projected_hits[hit_start] = minimum_row(hit_start)
                hit_end += 1
            parts = page(end, hit_end=hit_end)
            size = reads.page_size(sizer, parts)
            if size <= bound and (end > start or hit_end > hit_start or end == total):
                fit = end, parts
                break
            if end > max(quota_end, checkpoint_end) and hit_end > hit_start:
                end -= 1
                continue
            if hit_end > hit_start and projected_hits[hit_end - 1] != minimum_row(hit_end - 1):
                projected_hits[hit_end - 1] = minimum_row(hit_end - 1)
                continue
            if hit_end > hit_start + 1:
                hit_end -= 1
                continue
            if end > checkpoint_end:
                end -= 1
                continue
            # A hub line too large to coexist with the smallest hit may take
            # its own page. Never skip the checkpoint to send a hit.
            if start < total:
                end, hit_end = start + 1, hit_start
                parts = page(end, hit_end=hit_end)
                if reads.page_size(sizer, parts) <= bound:
                    fit = end, parts
            break
    else:
        fit = reads.fit_page(sizer, bound, start, total, page, check=check)
    if fit is None:
        # Smaller-layer requests restart enumeration; their pagination identity
        # differs because they project a different set of fields.
        calls = budget_next_calls
        counts = {"returned": 0, "remaining": remaining_total - start if remaining_total is not None else None}
        if dependency_omitted:
            counts["omitted"] = dependency_omitted
        need = reads.first_page_size(sizer, total, lambda end: page(
            end, 0, measure=True, hit_first=0, hit_end=int(bool(hits) and not total)))
        if start == total and hit_start < len(hits) and (start or hit_start or cursor is not None):
            row = reads.first_page_size(sizer, len(hits) - hit_start, lambda count: page(
                start, measure=True, hit_end=hit_start + count))
        else:
            row = reads.later_page_size(sizer, start, total, lambda end: page(end, measure=True))
        if detail != "index" and calls:
            try:
                pack(lines, earlier, cp_cut, position, stale, start, None, "index", level, operation, selection,
                     opaque, release_id, 0, sizer, as_of=as_of, check=check, partial_total=partial_total,
                     enumerated=enumerated, budget_next_calls=[], restore_lines=restore_lines,
                     retrieval=retrieval, hit_start=hit_start, cursor=cursor, retrieval_position=retrieval_position)
            except NothingFits as index:
                need, row = index.minimum, index.later_minimum
        raise NothingFits(calls, counts, minimum=need, later_minimum=row)
    end, (result, text, token, counts) = fit
    returned = selected[start:end]
    seen, refs = set(), []
    for line in returned:
        for source in line.sources:
            if check is not None:
                check()
            if source.record_backed and source.revision not in seen:
                seen.add(source.revision)
                refs.append(source.revision)
    spans = []
    for line, item in zip(returned, public[start:end], strict=True):
        if item.get("excerpt") is not None:
            spans.append((line.sources[0].revision, 0, len(item["excerpt"].encode("utf-8"))))
    for index, (_, _, sources, *coverage) in enumerate(hits[hit_start:hit_end], start=hit_start):
        refs.extend(ref for ref in sources if ref not in refs)
        if coverage:
            base, more = coverage[0]
            if detail == "index":
                spans.extend(base)
            elif more != base:
                rev, start_byte, _ = more[0]
                excerpt = projected_hits[index]["excerpt"]
                spans.append((rev, start_byte, start_byte + len(excerpt.encode("utf-8"))))
            else:
                spans.extend(base)
    calls = []
    if token is not None and operation != "expand":
        calls = [{"tool": "upms_" + operation,
                  "args": {**(continuation_args or {}), "continuation_token": token},
                  "estimated_content_ref": None}]
    return Content(text, refs, "cut" if token or partial else "complete", detail, counts, calls, result=result,
                   hub_lines=[line.handle for line in returned] if operation != "expand" else [], spans=spans)


def _retrieval_text(item):
    citation = item.get("selected_span")
    span = citation["span"] if citation is not None else None
    where = f"record {span[0]} span {span[1]}" if span is not None else f"record {item['revision_ref']}"
    attribution = item["attribution"]
    qualifications = item.get("interpretation") or item.get("label") or "exact match"
    if item.get("modality") and not item.get("interpretation"):
        # A coordination hit's kind and status survive this rendering too (D4 §11.1, TE-02).
        qualifications += "; " + " ".join(filter(None, (item["modality"], item.get("act_state"))))
    if "decision" in item:
        decision = item["decision"]
        qualifications += "; " + "; ".join([decision["status"], *decision["labels"]])
    return (f"[{where}; {qualifications}; source classes {','.join(item['source_classes'])}; "
            f"{attribution['channel']} by {attribution['witness']}; support unassessed] "
            + (item.get("excerpt") or "(source unavailable)")
            + (" Original: " + item["original_excerpt"] if item.get("original_excerpt") else ""))


def _checkpoint_text(doc):
    parts = [doc["task_state"], "Objective: " + doc["objective"]]
    for work in doc["confirmed_work"]:
        qualification = ", ".join(filter(None, [work.get("status"), *work["evidence_refs"]]))
        parts.append(work["text"] + (f" [{qualification}]" if qualification else ""))
    for field in CHECKPOINT_HEADINGS[2:]:
        if doc[field]:
            parts.append(field.replace("_", " ").capitalize() + ": " + ", ".join(doc[field]))
    return " · ".join(parts)


def _line_text(line, check=None):
    if "decision" in line:
        decision = line["decision"]
        state = " · ".join([decision["status"], *([decision["display"]] if "display" in decision else []),
                            *decision["labels"]])
        if "value" in line:
            state += " " + line["value"]
    elif "checkpoint" in line:
        state = _render(line["checkpoint"], check)
    else:
        state = line.get("value", line.get("excerpt", line.get("completion", line.get("status", line.get("kind", "")))))
    related = {k: line[k] for k in ("author", "source_classes", "overdue", "due", "completion", "availability",
                                     "conflicts", "conflicts_omitted", "unknown_conflicts_omitted",
                                     "possible_duplicate_key",
                                     "sources_omitted", "value_truncated",
                                     "excerpt_omitted") if line.get(k)}
    if "status" in line and "checkpoint" not in line:
        # A coordination line's kind and status survive its text rendering (D4 §11.1, TE-02).
        related = {"kind": line.get("kind"), "status": line["status"], **related}
    more = " More possible duplicates may exist." if line.get("more_possible_duplicates") else ""
    return state + (" " + _render(related, check) if related else "") + more
