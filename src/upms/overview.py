"""Deterministic overview and continuation projections (D4 §§11, 12.2)."""
from __future__ import annotations

import hashlib
import hmac
import json
import time
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from typing import Callable

import psycopg

from . import authz, backup, canonical, checkpoint, coordination, crypto, escalation, hub_storage, lexical, outbox, reads, release, rendering, search, tokens
from .db.serving import is_outage
from .delivery import (CLASS_LIMITS, DATA_NOTICE, UNASSESSED, Content, CutReply, NothingFits, escape, notice_page,
                       render, support_text)
from .errors import UpmsError
from .ids import is_id, new_id
from .protocol import MAX_FRAME
from . import opening


def _utc(value):
    """A stored time as UTC ISO 8601 (D4 §5.1), whatever the database session's time zone."""
    return None if value is None else value.astimezone(timezone.utc).isoformat()


PROJECTION_VERSION = 1
SCAN_COMMITS = 1000          # commits beyond the watermark that hold an eligible change (D4 §11.3)
SCAN_CHECKS = 10_000        # eligibility checks, each of one change, in all attempts of one read
SCAN_SECONDS = 0.2
CHANGE_BATCH = 256          # candidates that one bounded fetch reads and one query judges
LINE_SOURCE_LIMIT = 8
LEADING = ("task_checkpoint", "overlay_start")      # the rows that a context's first page must carry
LINE_DEPENDENCY_LIMIT = coordination.LINE_DEPENDENCY_LIMIT
CHECKPOINT_EXCERPT_CHARS = 2048
PAGE_CHARS = 64 * 1024
FINGERPRINT_CHARS = 1024
LEVEL_LIMITS = {"L0": 1500, "L1": 3000}
COVERAGE = "Conflict detection covers identical coordination keys only; the rest of memory is unscreened in Slice 1."
STALE = "Overview stale and partial."
NOTICE = "a newer checkpoint that you cannot read may exist. " + coordination.STATUS_NOTICE
CONTROL_KINDS = ("correction", "suppression", "redaction", "deletion_request", "permission_revision")
CHECKPOINT_HEADINGS = ["objective", "confirmed_work", "decision_refs", "open_questions",
                       "obligation_refs", "blockers", "artifact_refs", "next_steps"]


def consumer(committer, store):
    def project(conn, entry):
        effect = None
        # The materialized data belongs to the source, never to a reader or page.
        # Recheck that source under the committer fence before writing. On replay
        # the insert is idempotent, even if its watermark commit was interrupted.
        if entry.event_kind in ("event_committed", "correction_applied", "redaction_applied", "suppression_applied",
                                "replacement_opened"):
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
    # D4 §11.1: an event is recent for 168 hours. PostgreSQL reckons '7 days' in the session's time zone.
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
            " AND e.committed_at >= %s - interval '168 hours'",
            (tenant, refs, txn.committed_at)):
        caller = authz.Caller(owner, route="proactive")
        if not authz.readable(conn, caller, revision) or rendering.inactive(conn, tenant, [revision]):
            continue
        if opening.waiting(opening.state(conn, tenant, revision)):
            continue
        excerpt = None
        if set(classes) <= {"A", "M"}:
            target = reads.target(conn, caller, tenant, revision)
            excerpt = reads._text(txn._committer, store, target, event_quote)
        fields = event_fields(channel, observed, precision, coordination.attribution(witness, session), classes, excerpt)
        hub_storage.store_event(txn, scope, revision, {**fields, "projection_version": PROJECTION_VERSION})
    removed = conn.execute(
        "DELETE FROM serving.hub_line h USING canonical.event e"
        " WHERE (e.tenant_id,e.revision_id)=(h.tenant_id,h.handle) AND h.tenant_id=%s"
        " AND e.committed_at < %s - interval '168 hours'", (tenant, txn.committed_at)).rowcount
    if removed:
        hub_storage.record_exit(txn)


@dataclass(frozen=True)
class Source:
    revision: str
    classes: tuple[str, ...]
    tags: tuple[str, ...]
    record_backed: bool = True
    spans: tuple[int, ...] = ()

    def citation(self, *, served_text=None):
        result = {"revision_id": self.revision, "classes": list(self.classes)}
        if self.spans:
            result["spans"] = list(self.spans)
        if bool(self.spans) if served_text is None else served_text:
            result["support"] = UNASSESSED
        return result


@dataclass(frozen=True)
class Line:
    handle: str
    title: str
    scope: str
    fields: dict
    sources: tuple[Source, ...]
    more_sources: bool = False

    def public(self, detail, stale, *, check=None, names=LINE_SOURCE_LIMIT, expansion=False):
        """The line's fields. With fewer ``names`` it names fewer sources and conflicts and counts the rest;
        without any, its index form is a locator that says how to expand it."""
        if self.more_sources:
            names = 0
        # Coordination leads with the record, then its registry revision if the key is readable.
        # Even the shortest page that shows key labels must cite that text.
        body_text = expansion and detail != "index" and (
            "value" in self.fields or "purpose" in (self.fields.get("decision") or {}))
        key_text = expansion and detail != "index" and isinstance(self.fields.get("key"), dict)
        source_count = max(2 if key_text else 1, names)
        sources, tags, classes = [], set(), set()
        for index, source in enumerate(self.sources):
            if check is not None:
                check()
            if index < source_count:
                served_text = (body_text and index == 0 or key_text and index == 1) if expansion else None
                sources.append(source.citation(served_text=served_text))
            tags.update(source.tags)
            classes.update(source.classes)
        result = {"handle": self.handle, "title": self.title, "scope": self.scope, "sources": sources,
                  "tags": sorted(tags), "source_classes": sorted(classes), "stale": stale, "partial": stale}
        if not any(source.get("spans") for source in sources):
            result["label"] = "orientation"
        omitted = len(self.sources) - len(sources)
        if omitted:
            result["sources_omitted"] = omitted
        if self.more_sources:
            result["more_sources"] = True
        if detail == "index":
            metadata = ("kind", "status", "completion", "overdue", "conflicts", "conflicts_omitted",
                        "unknown_conflicts_omitted", "possible_duplicate_key", "more_possible_duplicates",
                        "headings", "availability", "author", "revision_id")
            result.update({name: self.fields[name] for name in metadata if name in self.fields})
            if self.fields.get("kind") == "overlay_start":
                result.update(self.fields)      # The overlay names its checkpoint and task at each layer.
            # D4 §11.1: an event always has its time, source and author, a checkpoint its time, and a
            # change says when and what.
            asked = {"Recent event": ("time", "time_precision", "author"), "Task checkpoint": ("time",),
                     "Change": ("time", "changes")}
            result.update({name: self.fields[name] for name in asked.get(self.title, ()) if name in self.fields})
            if "checkpoint" in self.fields:
                result["headings"] = CHECKPOINT_HEADINGS
            if "decision" in self.fields:
                decision = self.fields["decision"]
                result["decision"] = {key: decision[key] for key in ("status", "labels", "authority_basis_ref")}
            if names == 0:
                if isinstance(self.fields.get("key"), dict):
                    result["key_id"] = self.fields["key"]["key_id"]
                if self.sources and self.sources[0].record_backed and self.title != "Change":
                    result["expand"] = {"tool": "upms_expand", "args": {"revision": self.sources[0].revision}}
        else:
            result.update(self.fields)
        return coordination.fewer_names(result, names)


def event_fields(channel, observed, precision, author, classes, text=None):
    fields = {"kind": channel, "time": _utc(observed), "time_precision": precision, "author": author}
    if text is not None and set(classes) <= {"A", "M"}:
        fields["excerpt"] = text
    return fields


def event_quote(payload: bytes) -> str:
    """D4 §11.1: the longest whole-character prefix of at most 240 UTF-8 bytes."""
    return payload[:240].decode("utf-8", errors="ignore")


class ScanExpired(Exception):
    """A cap of the build leaves needed work undone (D4 §11.3). No answer says which one."""
    cap = "time"


class ChecksSpent(ScanExpired):
    cap = "work"


class Scan:
    """What one read may spend on all its builds: the time since the first one began, with SQL and
    pagination, and the eligibility checks (D4 §11.3)."""

    def __init__(self, conn, deadline=None):
        self.conn, self.deadline = conn, deadline
        self.checks, self.judged_hidden = SCAN_CHECKS, set()     # the second for the owner's two numbers

    def check(self):
        left = int((self.deadline - time.monotonic()) * 1000)
        if left <= 0:
            raise ScanExpired()
        return left

    def charge(self):
        """One eligibility check, before it runs."""
        if self.checks < 1:
            raise ChecksSpent()
        self.checks -= 1

    def step(self, run, *args, **kwargs):
        self.check()
        result = run(*args, **kwargs)
        self.check()
        return result

    def execute(self, statement, arguments=()):
        return self._bounded(self.conn.execute, statement, arguments)

    def _bounded(self, run, *args):
        self.conn.execute("SELECT set_config('statement_timeout', %s, true)", (str(self.check()),))
        self.check()
        try:
            return run(*args)
        except psycopg.errors.QueryCanceled as error:
            if not lexical.statement_timeout(error):
                raise
            raise ScanExpired() from None

    def batches(self, statement, arguments):
        """The rows in bounded fetches: what follows a cap is never read."""
        with self.conn.cursor(name="scan_" + new_id()) as cursor:
            self._bounded(cursor.execute, statement, arguments)
            while rows := self._bounded(cursor.fetchmany, CHANGE_BATCH):
                yield rows


@dataclass
class Page:
    """The authorization, observation and pagination of one build attempt."""

    scopes: list[str]
    scan: Scan | None
    when: datetime | None
    opaque: Callable
    selection: str
    position: int | None = None
    stale: bool = False
    start: int = 0
    expected: str | None = None
    source_offset: int | None = None
    hit_start: int = 0
    hit_expected: bool = False
    cursor: list | None = None
    replay: str | list | None = None    # why this window of hits had no query vector, as its first page found
    snapshot_position: int | None = None
    retrieval_position: int | None = None
    restore_lines: list[str] | tuple[str, ...] | None = ()
    notices: dict | None = None
    begin: str | None = None        # the checkpoint from which a context lists changes

    def seal(self, *args):
        return self.opaque(*args) if self.scan is None else self.scan.step(self.opaque, *args)

    def marks(self, *, late, snapshot_only, coverage):
        current = not (self.stale or late)
        opaque = self.seal
        consistent = opaque("snapshot", self.position) if current else None
        marks = {"as_of": _utc(self.when) if current else None, "consistency_token": consistent,
                 "stale": self.stale, "partial": self.stale, "coverage": coverage}
        watermark = None
        if not (current and snapshot_only):
            if self.position is not None:
                watermark = opaque("watermark", self.position)
            marks["watermark"] = watermark
        if self.restore_lines:
            marks["restore_coverage"] = self.restore_lines
        notices = self.notices or {}
        marks.update(notices)
        clock = marks["as_of"] or "null"
        position = consistent or watermark or "unavailable"
        text = [f"As of: {clock}", f"Position: {position}", *self.restore_lines, *notices.values()]
        if coverage:
            text.append(coverage)
        if self.stale:
            text.append(STALE)
        return marks, text, current


class Projection:
    def __init__(self, conn, committer, store, caller, scopes, clock, *, proactive):
        self.conn, self.committer, self.store = conn, committer, store
        self.tenant, self.scopes, self.clock = committer.tenant_id, scopes, clock
        self.caller = replace(caller, route="proactive") if proactive else caller
        self.checked = {}
        self.source_meta = {}
        self.context_checkpoint = self.begin = None
        self.checkpoint_objectives = {}
        self.checkpoint_tasks = {}

    def token(self, namespace, value):
        return hmac.digest(self.committer.content_key(), canonical.dumps(["hub", namespace, value]), "sha256")[:16].hex()

    def usable(self, revision):
        """Whether the record, control or closing act may appear in this view: the one decision of D4 §11.3."""
        self.conn.check()
        if revision not in self.checked:
            self.conn.charge()
            self.judge([revision])
        return self.checked[revision]

    def judge(self, batch):
        """Decide on records whose checks are charged, and note at once if one is hidden from the reader."""
        readable = authz.readable_revisions(self.conn, self.caller, batch, self.conn.judged_hidden)
        self.checked.update((ref, ref in readable) for ref in batch)
        return readable

    def prefetch(self, revisions):
        """Judge many records with a few set queries, as far as the checks go, and load what ``source`` says
        of them. A hub's caller is proactive and a targeted read's explicit, the two routes that
        ``readable_revisions`` answers."""
        fresh = [ref for ref in dict.fromkeys(revisions) if ref not in self.checked]
        while batch := fresh[:min(CHANGE_BATCH, self.conn.checks)]:
            del fresh[:len(batch)]
            self.conn.checks -= len(batch)
            self.load_sources(self.judge(batch))

    def judged(self, statement, arguments):
        """The usable records of a query whose first column names them, in bounded batches."""
        for rows in self.conn.batches(statement, arguments):
            self.prefetch([row[0] for row in rows])
            yield from (row for row in rows if self.usable(row[0]))

    def own_grant(self, session, change):
        """The owner sees each grant change, a session only its own. It is judged and charged like a record."""
        if (session, change) not in self.checked:
            self.conn.charge()
            self.checked[session, change] = self.caller.session_id in (None, session)
            if not self.checked[session, change]:
                self.conn.judged_hidden.add(change)
        return self.checked[session, change]

    def inspect(self, revision):
        self.conn.check()
        return authz.readable(self.conn, replace(self.caller, route="inspection"), revision)

    def load_sources(self, revisions):
        for revision, classes, tags, spans in self.conn.execute(
                "SELECT revision_id, source_classes, restriction_tags, ARRAY(SELECT span_no FROM canonical.open_span s"
                " WHERE (s.tenant_id, s.revision_id) = (r.tenant_id, r.revision_id)"
                " AND e.channel IS DISTINCT FROM 'task_checkpoint' ORDER BY span_no LIMIT %s)"
                " FROM canonical.record r LEFT JOIN canonical.event e USING (tenant_id, revision_id)"
                " WHERE tenant_id = %s AND revision_id = ANY(%s)",
                (LINE_SOURCE_LIMIT, self.tenant, list(revisions))):
            self.source_meta[revision] = Source(revision, tuple(sorted(classes)), tuple(sorted(tags)),
                                                spans=tuple(spans))

    def source(self, revision):
        if revision not in self.source_meta:
            self.load_sources([revision])
        return self.source_meta[revision]

    def line(self, title, scope, fields, refs, *, identity=None, bounded=True):
        """Bound display only. Release and qualifications need every distinct revision."""
        self.conn.check()
        handle = self.token(title, [scope, identity if identity is not None else refs[0]])
        seen, sources = set(), []
        for ref in refs:
            self.conn.check()
            if ref not in seen:
                seen.add(ref)
                sources.append(self.source(ref))
        return Line(handle, title, scope, fields, tuple(sources),
                    more_sources=bounded and len(sources) > LINE_DEPENDENCY_LIMIT)

    def cut(self, snapshot):
        # The consumer's completed prefix is independent of the excerpt format:
        # assembly reads canonical rows, accepting only cache entries of this version.
        # Asked for each version, both ends come from an index.
        projected, cut = self.conn.execute(
            "SELECT coalesce(max(o.last), 0), coalesce(max(c.last), 0) FROM generate_series(1, %s) version"
            " CROSS JOIN LATERAL (SELECT max(outbox_position) AS last FROM serving.hub_change"
            "  WHERE tenant_id = %s AND projection_version = version) o"
            " CROSS JOIN LATERAL (SELECT max(commit_position) AS last FROM serving.hub_change"
            "  WHERE tenant_id = %s AND projection_version = version) c",
            (PROJECTION_VERSION, self.tenant, self.tenant)).fetchone()

        found = 0
        for _ in self.changes(snapshot, projected):
            found += 1
            if found > SCAN_COMMITS:
                return cut, True
        return snapshot, False

    def changes(self, upto, projected=0, after=0):
        """Each commit up to ``upto`` that holds an eligible change, newest first: its position and time, and
        by scope the kinds and the records of these changes (D4 §11.3). It comes from the canonical outbox,
        so also for commits under earlier excerpt formats."""
        group = None
        for rows in self.conn.batches(
                "SELECT o.commit_position, o.committed_at, o.event_kind, ref,"
                " CASE WHEN o.event_kind = 'session_grant_revised' THEN o.refs END FROM canonical.outbox o"
                " CROSS JOIN LATERAL jsonb_array_elements_text(o.refs) ref WHERE o.tenant_id = %s"
                " AND o.commit_position <= %s AND o.outbox_position > %s AND o.commit_position > %s"
                " ORDER BY o.commit_position DESC, o.outbox_position, ref", (self.tenant, upto, projected, after)):
            refs = {ref for _, _, _, ref, _ in rows if is_id(ref)}
            # A change of a scope names the scope and not the control that it wrote.
            controls = {}
            if of_scope := refs & set(self.scopes):
                for commit, rev in self.conn.execute(
                        "SELECT commit_position, revision_id FROM canonical.control WHERE tenant_id = %s"
                        " AND target_refs ?| %s AND commit_position = ANY(%s) ORDER BY revision_id",
                        (self.tenant, list(of_scope), list({row[0] for row in rows}))):
                    controls.setdefault(commit, []).append(rev)
            written = {(rev, commit): scope for rev, commit, scope in self.conn.execute(
                "SELECT revision_id, commit_position, home_scope FROM canonical.record WHERE tenant_id = %s"
                " AND revision_id = ANY(%s) AND home_scope = ANY(%s)",
                (self.tenant, [*refs.union(*controls.values())], self.scopes))}
            written.update({(rev, commit): scope for rev, commit, scope in self.conn.execute(
                "SELECT o.revision_id, o.opened_position, r.home_scope FROM canonical.opening o"
                " JOIN canonical.record r USING (tenant_id, revision_id)"
                " WHERE o.tenant_id=%s AND o.revision_id=ANY(%s) AND r.home_scope=ANY(%s)"
                " AND o.opened_position=ANY(%s)",
                (self.tenant, list(refs), self.scopes, list({row[0] for row in rows})))})
            candidates = [[rev for rev in (controls.get(commit, ()) if ref in of_scope else (ref,))
                           if (rev, commit) in written] for commit, _, _, ref, _ in rows]
            self.prefetch([rev for revs in candidates for rev in revs])
            for (commit, observed, kind, ref, grant), revs in zip(rows, candidates):
                if group is None or group[0] != commit:
                    if group is not None and group[2]:
                        yield group
                    group = commit, observed, {}
                shown = [(rev, written[rev, commit]) for rev in revs if self.usable(rev)]
                if grant and len(grant) == 2 and ref == grant[1] in self.scopes and self.own_grant(grant[0], commit):
                    shown.append((None, ref))
                for rev, scope in shown:
                    kinds, sources = group[2].setdefault(scope, (set(), {}))
                    kinds.add(kind)
                    if rev is not None:
                        sources[rev] = None
        if group is not None and group[2]:
            yield group

    def checkpoints(self, rows, detail, *, include_closed=False):
        for rev, scope, witness, session, _, committed_at, _ in rows:
            self.conn.check()
            stamp = _utc(committed_at)
            try:
                _, doc, refs = checkpoint.project(self.conn, self.committer, self.store, self.caller, rev,
                                                  check=self.conn.check)
            except UpmsError as error:
                if error.code != "payload_unavailable":
                    raise
                fields = {"kind": "task_checkpoint", "time": stamp, "availability": "payload_unavailable",
                          "author": coordination.attribution(witness, session), "revision_id": rev}
                yield self.line("Task checkpoint", scope, fields, [rev])
                continue
            self.checkpoint_tasks[rev] = doc["task_ref"]
            state = doc["task_state"]
            if state == "open" or include_closed:
                self.checkpoint_objectives[rev] = doc["objective"]
                fields = {"kind": "task_checkpoint", "status": state, "time": stamp, "author": doc["author"],
                          "headings": CHECKPOINT_HEADINGS, "revision_id": rev}
                if detail != "index":
                    try:
                        if len(refs) > LINE_DEPENDENCY_LIMIT:
                            raise ProjectionTooLarge()
                        fitted = _fit_references({**fields, "checkpoint": doc}, self._excerpt_fits)
                        _render(fitted["checkpoint"], self.conn.check, limit=CHECKPOINT_EXCERPT_CHARS)
                    except ProjectionTooLarge:
                        fields["excerpt_omitted"] = True
                    else:
                        fields = fitted
                        fields.pop("headings")  # The excerpt already carries the named checkpoint fields.
                yield self.line("Task checkpoint", scope, fields, refs if "checkpoint" in fields else [rev])

    def _excerpt_fits(self, fields):
        try:
            _render(fields["checkpoint"], self.conn.check, limit=CHECKPOINT_EXCERPT_CHARS)
        except ProjectionTooLarge:
            return False
        return True

    def overlay_start(self, row):
        """Name the checkpoint that the overlay starts from, and its task (D4 §11.1)."""
        fields = {"kind": "overlay_start", "revision_id": row.revision, "time": _utc(row.committed_at),
                  "author": coordination.attribution(row.author, row.session)}
        try:
            if row.revision not in self.checkpoint_tasks:
                target = reads.target(self.conn, self.caller, self.tenant, row.revision)
                self.checkpoint_tasks[row.revision] = reads._text(
                    self.committer, self.store, target, lambda text: json.loads(text)["task_ref"], step=self.conn.step)
            fields["task_ref"] = self.checkpoint_tasks[row.revision]
        except UpmsError as error:
            if error.code != "payload_unavailable":
                raise
            fields["availability"] = "payload_unavailable"
        return self.line("Changes since", row.scope, fields, [row.revision])

    def controls(self, position):
        for rev, scope, kind, observed in self.judged(
                "SELECT c.revision_id, r.home_scope, c.control_kind, c.committed_at FROM canonical.control c"
                " JOIN canonical.record r USING (tenant_id, revision_id)"
                " WHERE c.tenant_id = %s AND r.home_scope = ANY(%s) AND c.commit_position <= %s"
                " AND c.control_kind = ANY(%s) ORDER BY c.commit_position DESC, c.revision_id",
                (self.tenant, self.scopes, position, list(CONTROL_KINDS))):
            yield self.line("Control", scope, {"kind": kind, "revision_id": rev, "time": _utc(observed)}, [rev])
        for session, scope, version, observed, commit in self.conn.execute(
                "SELECT session_id, scope_id, revision_no, committed_at, commit_position FROM canonical.session_grant"
                " WHERE tenant_id = %s AND scope_id = ANY(%s) AND commit_position <= %s"
                " AND (%s::text IS NULL OR session_id = %s)"
                " ORDER BY commit_position DESC, session_id, revision_no",
                (self.tenant, self.scopes, position, self.caller.session_id, self.caller.session_id)):
            self.own_grant(session, commit)
            identity = self.token("grant", [scope, session, version])
            line = self.line("Control", scope, {"kind": "session_grant", "revision_id": identity,
                                                 "time": _utc(observed)}, [], identity=identity)
            yield replace(line, sources=(Source(identity, ("A",), (), record_backed=False),))

    def events(self, position, detail):
        step = self.conn.step
        found, keys = [], {}
        for rev, scope, channel, observed, precision, witness, session, classes, size, version, sealed in self.judged(
                "SELECT e.revision_id, r.home_scope, e.channel, e.observed_at, e.observed_precision, e.witness_principal,"
                " e.session_id, r.source_classes, e.payload_bytes, h.key_version, h.sealed FROM canonical.event e"
                " JOIN canonical.record r USING (tenant_id, revision_id)"
                " LEFT JOIN serving.hub_line h ON (h.tenant_id,h.scope_id,h.handle)"
                " = (r.tenant_id,r.home_scope,r.revision_id) AND %s <> 'index'"
                " WHERE e.tenant_id = %s AND r.home_scope = ANY(%s)"
                " AND r.kind = 'event' AND e.channel <> 'task_checkpoint' AND r.archive_state = 'active'"
                " AND e.commit_position <= %s AND e.committed_at >= %s"
                " ORDER BY e.commit_position DESC, e.revision_id",
                (detail, self.tenant, self.scopes, position, self.clock - timedelta(days=7))):
            fields = event_fields(channel, observed, precision, coordination.attribution(witness, session), classes)
            target = None
            status = opening.state(self.conn, self.tenant, rev, position)
            if opening.waiting(status):
                fields.update(availability="saved, waiting to open", opening=status)
                self.source_meta[rev] = replace(self.source(rev), spans=())
            elif detail != "index":
                quotes = set(classes) <= {"A", "M"}
                if quotes:
                    target = reads.target(self.conn, self.caller, self.tenant, rev)
                    if sealed is not None and (scope, version) not in keys:
                        keys[scope, version] = hub_storage.key_row(self.conn, self.tenant, scope, version)
            self.source(rev)
            found.append((rev, scope, fields, target, size, keys.get((scope, version)), sealed))
        # The rights, the sources and the wrapped keys are read. So no query runs between two texts that are
        # opened here, and no key outlives its line (D4 §9.6): the next one asks the shared cache again.
        for rev, scope, fields, target, size, row, sealed in found:
            if target is not None:
                try:
                    stored = None
                    if sealed is not None:
                        # A derived excerpt never bypasses its source's unit key.
                        step(reads._payload_key, self.committer, target)
                        stored = hub_storage.read_event(self.committer, scope, rev, row, sealed, step=step)
                    # A row of another projection version is no line of this one. The first rows name none.
                    if stored is None or stored.get("projection_version", 1) != PROJECTION_VERSION:
                        stored = {"excerpt": reads._text(self.committer, self.store, target, event_quote, step=step)}
                    if "excerpt" in stored:
                        fields["excerpt"] = stored["excerpt"]
                        if len(stored["excerpt"].encode("utf-8")) < size:       # also for a line stored without a mark
                            fields["value_truncated"] = True
                except UpmsError as error:
                    if error.code != "payload_unavailable":
                        raise
                    fields["availability"] = "payload_unavailable"
            yield self.line("Recent event", scope, fields, [rev])

    def overlay(self, position, checkpoint_cut):
        """The change lines since the checkpoint, or of the last 7 days; and last of all the number of earlier
        ones, only without a checkpoint (D4 §11.1)."""
        older, lines = 0, []
        for commit, observed, scopes in self.changes(position, after=checkpoint_cut or 0):
            self.conn.check()
            if checkpoint_cut is None and observed < self.clock - timedelta(days=7):
                older += len(scopes)
                continue
            for scope, (kinds, refs) in scopes.items():
                fields = {"kind": "change", "time": _utc(observed), "changes": sorted(kinds)}
                line = self.line("Change", scope, fields, list(refs), identity=commit)
                if not refs:
                    identity = self.token("grant-change", [scope, commit])
                    line = replace(line, sources=(Source(identity, ("A",), (), record_backed=False),))
                lines.append(line)
        return lines, older if checkpoint_cut is None else None     # None: not counted

    def untouched(self, since, used):
        """Whether no control, deletion or tag of a later commit acts on a record that the view ``used``."""
        for scope in self.scopes:
            authz.require_record_scope(self.conn, self.caller, scope)
        return self.conn.execute(
            "SELECT 1 FROM canonical.outbox o WHERE o.tenant_id = %(tenant)s AND o.commit_position > %(since)s"
            " AND (o.refs ?| %(used)s OR EXISTS (SELECT 1 FROM canonical.control c WHERE c.tenant_id = o.tenant_id"
            " AND c.commit_position = o.commit_position AND c.target_refs ?| %(used)s)) LIMIT 1",
            {"tenant": self.tenant, "since": since, "used": used}).fetchone() is None


def _epochs(conn, tenant, scopes):
    return conn.execute(
        "SELECT scope_id, evidence_epoch, barrier_epoch FROM canonical.epoch WHERE tenant_id = %s"
        " AND scope_id = ANY(%s) ORDER BY scope_id", (tenant, scopes)).fetchall()


def _accounting_check(txn, scopes, expected):
    if scopes and _epochs(txn.conn, txn.tenant_id, scopes) != expected:
        raise release.Reassemble()


def _incomplete():
    """The one refusal of a later page that a cap of the build prevents. It names no cap, and the caller
    repeats the same call (D4 §11.3)."""
    return UpmsError("position_unsatisfied", reason="incomplete")


def get(delivery, store, server_key, *, caller, connection_id, process_id, args, home_scope,
        operation="get_overview", revision=None, jobs=None, processing=None, configuration=1, ordering=1):
    scan, built, release_cut = Scan(None), None, None
    when = datetime.now(timezone.utc)
    committer = delivery.committer
    tenant = committer.tenant_id
    level = args.get("level", "L0")
    scope = args.get("scope", home_scope if level == "L1" else None)
    task_ref, maximum, page_token = (args.get(k) for k in ("task_ref", "max_content", "continuation_token"))
    requested = args.get("detail")
    allowed = {"level", "scope", "task_ref", "detail", "max_content", "continuation_token"}
    if operation == "expand":
        allowed.add("min_position")
    if (set(args) - allowed or not isinstance(level, str) or level not in LEVEL_LIMITS or requested not in (None, *reads.LAYERS)
            or task_ref is not None and (not isinstance(task_ref, str) or not 1 <= len(task_ref) <= 128)
            or maximum is not None and (type(maximum) is not int or maximum < 0)):
        raise UpmsError("plan_invalid", reason="argument")
    minimum = reads.minimum_position(server_key, args.get("min_position"), tenant, caller)
    detail = reads.served_layer(requested, reads.LAYERS if revision is not None else ("index", "excerpt"))
    whole = revision is not None and caller.session_id is None      # a person reads it (D4 §10.10)
    class_limit = LEVEL_LIMITS[level] if revision is None else reads.NO_LIMIT if whole else CLASS_LIMITS["recall"]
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
    elif revision is None and (detail != "index" or page_token is None
                               and maximum is not None and maximum < class_limit):
        index_args = {k: args[k] for k in ("level", "scope", "task_ref") if args.get(k) is not None}
        if detail == "index":
            index_args["max_content"] = class_limit
        index_calls = [{"tool": "upms_" + operation, "args": {**index_args, "detail": "index"}}]
    budget_next_calls = index_calls or []

    def select_scopes():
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
            return scopes

    if revision is not None:
        select_scopes()  # Authorize an explicit target before entering delivery, even at zero budget.
    selection = hashlib.sha256(canonical.dumps([operation, level, detail, task_ref, revision])).hexdigest()

    def bind_page(scopes, observed):
        def opaque(kind, position, extra=None):
            plan = extra["s"] if kind == "continuation" else None
            if plan is not None:
                extra = {key: value for key, value in extra.items() if key != "s"}
            return tokens.issue(server_key, kind=kind, tenant=tenant, principal=caller.principal, scopes=scopes,
                                position=position, extra=extra, bind=caller.session_id if kind == "continuation" else None,
                                compact=True, plan=plan)

        page = Page(scopes, scan, observed, opaque, selection)
        if page_token is not None:
            token = tokens.verify(server_key, page_token, kind="continuation", tenant=tenant,
                                  principal=caller.principal, bind=caller.session_id, plan=selection)
            extra = token.extra or {}
            if (token.scopes != tuple(sorted(scopes))
                    or not page_token.startswith(tokens.COMPACT_PREFIX) and extra.get("s") != selection
                    or type(extra.get("n")) is not int or not isinstance(extra.get("f"), str)):
                raise UpmsError("position_unsatisfied", reason="token")
            page.start, page.expected, page.source_offset = extra["n"], extra["f"], extra.get("w")
            page.snapshot_position = extra.get("p", token.position)
            page.stale = extra.get("l") is True
            if operation == "get_context":
                page.hit_start, page.cursor, page.retrieval_position = extra.get("h", 0), extra.get("c"), token.position
                page.hit_expected, page.replay = "h" in extra, extra.get("v")
                cursor = page.cursor
                # A walk through one line's sources (``w``) shows no hits, so it needs no form.
                if (page.source_offset is None and extra.get("r") != search.COMPILER_VERSION
                        or type(page.hit_start) is not int or page.hit_start < 0 or cursor is not None
                        and (not isinstance(cursor, list) or len(cursor) != 3 or type(cursor[0]) is not int
                             or not all(is_id(value) for value in cursor[1:]))):
                    raise UpmsError("position_unsatisfied", reason="token")
        return page

    bound_page = None

    def attempt_scopes():
        nonlocal bound_page
        observed = when if bound_page is None else datetime.now(timezone.utc)
        bound_page = bind_page(select_scopes(), observed)
        if revision is None and scope is None:
            return bound_page.scopes
        # A record of this scope can cite one of another scope, and the release names that one too (D4 §13.1).
        with reads.read_snapshot(committer.conninfo) as conn:
            return sorted({*bound_page.scopes, *reads.readable_scopes(conn, tenant, caller)})

    def ended(failure, stale=False):
        """The cap that ended this build, if one did; the clock goes before the work. The owner's numbers
        count the build once, here or in the check at its release, which projects no view that a cap has cut."""
        cap = "time" if time.monotonic() >= scan.deadline else getattr(failure, "cap", "work" if stale else None)
        if cap and scan.judged_hidden and caller.session_id is not None and revision is None:
            delivery.count_cutoff(cap)
        return cap

    def retain_cut(view, failure=None):
        nonlocal built, release_cut
        if page_token is None and revision is None and time.monotonic() >= scan.deadline:
            ended(failure)
            built, release_cut = None, view
            return True
        return False

    def recheck(conn, view):
        """At release: a built page goes out as it is unless a later commit matters to it (D4 §11.3). A page
        that a cap has cut runs no further projection step, only the check of the records it rests on."""
        nonlocal built, release_cut
        projected, failure, refusal = False, None, ()
        same = all(authz.readable(conn, replace(caller, route="inspection"), ref) for ref in view.inputs)
        if same and _epochs(conn, tenant, view.scopes) != view.epochs:
            prior, = conn.execute("SELECT current_setting('statement_timeout')").fetchone()

            def state(budget):
                return Projection(budget, committer, store, caller, view.scopes, None, proactive=revision is None)
            try:
                same = state(Scan(conn, time.monotonic() + SCAN_SECONDS)).untouched(view.snapshot, view.used)
                if projected := same and view.whole:
                    scan.conn = conn
                    same = next(state(scan).changes(2**63 - 1, after=view.snapshot), None) is None
            except (ScanExpired, UpmsError) as error:
                same, failure = False, error
            if projected and ended(failure):      # late is late, also if the check found nothing
                if page_token is None and revision is None:
                    built, release_cut = None, view
                    raise CutReply()
                same, refusal = False, (_incomplete(),)
            if same:
                conn.execute("SELECT set_config('statement_timeout', %s, true)", (prior,))
        if not same:
            built = None
            if retain_cut(view, failure):
                raise CutReply()
            raise release.Reassemble(*refusal)

    def backup_warning(conn, page):
        """The one L0 line while a protection warning holds (D4 §14.5)."""
        if getattr(committer, "replica_protection", None) is not None:
            warning = committer.replica_protection(conn, now=page.when, historical=False)["l0_line"]
        else:
            warning = backup.protection(conn, tenant, now=page.when)["l0_line"]
        return {"backup_warning": warning} if warning else {}

    def compact(conn, view, page, bound, release_id):
        """Finish only the original cut's surviving rows. No further projection."""
        crypto.check()
        survivors, total, earlier, cp_cut = view.lines, view.total, view.earlier, view.cp_cut
        cut = replace(view.page, scopes=page.scopes, opaque=page.opaque)
        if _epochs(conn, tenant, page.scopes) != view.epochs:
            refs = set(view.used)
            eligible = authz.readable_revisions(conn, replace(caller, route="proactive" if revision is None else "explicit"),
                                                list(refs))
            touched = conn.execute(
                "SELECT DISTINCT target FROM canonical.control c CROSS JOIN LATERAL"
                " jsonb_array_elements_text(c.target_refs) target WHERE c.tenant_id=%s"
                " AND c.commit_position > %s AND c.target_refs ?| %s",
                (tenant, view.snapshot, list(refs))).fetchall()
            crypto.check()
            safe = set(eligible) - {target for target, in touched}
            survivors = [line for line in survivors if line.scope in page.scopes and
                         all(not ref.record_backed or ref.revision in safe for ref in line.sources)]
            if safe != refs or cut.scopes != view.page.scopes:
                total, earlier = None, None
            if cut.begin not in safe:
                cut.begin, cp_cut = None, None
            if cut.scopes != view.page.scopes:
                cut.position = None
        try:
            result = partial_page(survivors, total, cut, level, operation, release_id, bound, delivery.sizer,
                                  earlier=earlier, cp_cut=cp_cut)
        except NothingFits as nf:
            raise NothingFits(budget_next_calls, nf.counts, minimum=nf.minimum) from None
        crypto.check()
        return result

    def build_page(bound, release_id, page):
        from . import restore_coverage

        nonlocal built, release_cut
        warned = level != "L0" or revision is not None
        known_total = state = failure = earlier = cp_cut = None
        scan.judged_hidden.clear()           # Work and time are shared, hidden judgments belong to this build.
        view = SimpleNamespace(bound=bound, scopes=page.scopes, snapshot=None, inputs=())
        lines, page.restore_lines, page.notices = [], None, {}
        if caller.session_id is not None:
            page.notices["notice"] = NOTICE if revision is None else coordination.STATUS_NOTICE
        if scan.deadline is None:           # a wait for the release right is no part of the build
            scan.deadline = time.monotonic() + SCAN_SECONDS
        try:
            scan.check()
            with reads.read_snapshot(committer.conninfo) as conn:
                scan.conn = conn
                state = Projection(scan, committer, store, caller, page.scopes, page.when, proactive=revision is None)
                if revision is None:
                    for s in page.scopes:
                        authz.require_record_scope(scan, caller, s)
                else:
                    authz.require(scan, caller, revision, "r")
                snapshot, = scan.execute(
                    "SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s", (tenant,)).fetchone()
                if minimum is not None and snapshot < minimum:
                    reads.snapshot_at(server_key, tenant, caller, page.scopes, snapshot, minimum)
                page.restore_lines = restore_coverage.required(restore_coverage.gap_lines, scan, tenant)
                view.snapshot, view.epochs = snapshot, _epochs(scan, tenant, page.scopes)
                held = page.stale
                page.position, page.stale = state.cut(snapshot) if revision is None else (snapshot, False)
                if page.snapshot_position is not None:
                    if not 0 <= page.snapshot_position <= snapshot or (
                            minimum is not None and page.snapshot_position < minimum):
                        raise UpmsError("position_unsatisfied", reason="token")
                    if page.stale and not held:         # a cap ended the catch-up of this later page (§11.3)
                        raise _incomplete()
                    page.position, page.stale = page.snapshot_position, held
                    # Since a later eligible change the first page's cut is no current view.
                    if not (held or revision) and next(state.changes(snapshot, after=page.position), None):
                        raise UpmsError("position_unsatisfied", reason="hub_projection_changed")
                if not warned:
                    page.notices.update(backup_warning(scan, page))
                    warned = True
                scan.check()
                earlier, cp_cut = assemble(state, page.scopes, page.position, detail, task_ref,
                                           operation, home_scope, revision, lines)
                known_total = len(lines)
                if revision is not None and not lines:
                    raise UpmsError("not_found_or_unauthorized")
                retrieval = None
                if page.retrieval_position is None:
                    page.retrieval_position = snapshot
                checkpoint_ref = state.context_checkpoint
                objective = state.checkpoint_objectives.get(checkpoint_ref)
                if operation == "get_context" and not (objective or task_ref):
                    retrieval = [], {"status": "not_evaluated", "reason": "no_task_query"}, None
                elif operation == "get_context" and page.source_offset is None:
                    scan.step(conn.execute, "SELECT set_config('statement_timeout', '0', true)")
                    engine = min(search.CLASS_CAPS["recall"][0], search.WORK_BUDGET)
                    started = time.monotonic()
                    try:
                        with escalation.engine_window(delivery, caller, task_ref, engine) as budget:
                            retrieval = search.context_hits(
                                conn, delivery, jobs, state.caller, objective or task_ref, processing,
                                search.served(configuration, ordering), page.scopes, page.retrieval_position,
                                home_scope, page.cursor, budget, checkpoint_ref, task_ref,
                                checkpoint_query=bool(objective), replay=page.replay)
                    finally:
                        scan.deadline += time.monotonic() - started

            def project(layer, view):
                return pack(lines, earlier, cp_cut, view, layer, level, operation, release_id, bound, delivery.sizer,
                            budget_next_calls=budget_next_calls,
                            continuation_args={**({"revision": revision} if revision is not None else {}),
                                               **{k: v for k, v in args.items() if k != "continuation_token"},
                                               **({"detail": layer} if layer != detail else {})},
                            retrieval=retrieval, limit=class_limit if revision is None else None,
                            page_chars=MAX_FRAME if whole else PAGE_CHARS)

            view.used, page.begin = used(state, lines, retrieval), state.begin
            try:
                result = project(detail, page)
            except NothingFits as blocked:
                if (blocked.requested_minimum is None or detail == "index"
                        or blocked.later_minimum > bound or escalation.grant.get() is None):
                    raise
                index_selection = hashlib.sha256(canonical.dumps(
                    [operation, level, "index", task_ref, revision])).hexdigest()
                result = project("index", replace(page, selection=index_selection, expected=None))
        except (NothingFits, ScanExpired, UpmsError) as error:
            failure = error
        # The one way out. A refusal of a right or of an absent record stands whenever it comes. All else rests
        # on the projection: after the clock it is discarded, be it a page, a page that did not fit or a refusal.
        view.whole, view.lines = not page.stale, lines
        view.page, view.total, view.earlier, view.cp_cut = page, known_total, earlier, cp_cut
        stands = is_outage(failure) or isinstance(failure, UpmsError) and failure.code != "position_unsatisfied"
        if not stands and (ended(failure, page.stale) == "time" or isinstance(failure, ScanExpired)):
            if page_token is not None:
                # The same call resumes at the same hub row, hit, or source.
                raise _incomplete()
            if page.restore_lines is None or not warned:
                # Complete the required protection metadata of the cut reply.
                try:
                    with reads.read_snapshot(committer.conninfo, connect_timeout=2) as conn:
                        conn.execute("SELECT set_config('statement_timeout', %s, true)",
                                     (str(int(SCAN_SECONDS * 1000)),))
                        if page.restore_lines is None:
                            page.restore_lines = restore_coverage.gap_lines(conn, tenant)
                        if not warned:
                            page.notices.update(backup_warning(conn, page))
                except psycopg.Error as error:
                    if is_outage(error):
                        raise
                    raise restore_coverage.CoverageUnavailable() from None
            page.begin = state and state.begin
            if view.snapshot is None:
                try:
                    return partial_page(lines, known_total, page, level, operation, release_id, bound, delivery.sizer)
                except NothingFits as nf:
                    raise NothingFits(budget_next_calls, nf.counts, minimum=nf.minimum) from None
            view.used = used(state, lines, None)
            if revision is None:
                release_cut = view
            with reads.read_snapshot(committer.conninfo) as conn:
                return compact(conn, view, page, bound, release_id)
        elif failure is not None:
            if isinstance(failure, NothingFits) and failure.page is not None:
                view.inputs = [source.revision for line in lines[page.start:page.start + 1]
                               for source in line.sources if source.record_backed]
                failure.page.validate = lambda txn: recheck(txn.conn, view)
            raise failure
        if view.snapshot is not None:
            view.result, built = result, view
            result.validate = lambda txn: recheck(txn.conn, view)
        return result

    def build(bound, release_id, _):
        if built is not None and ((built.bound, built.scopes) != (bound, bound_page.scopes)
                                  or committer.removed_since({scope: epoch for scope, _, epoch in built.epochs})):
            retain_cut(built)
        elif built is not None:
            # Only the right was lost, to a barrier. If it does not concern the page, the page stands. After a
            # removal of what the page used, or of a key of it, what it opened is not used again (D4 §15).
            view = built
            with reads.read_snapshot(committer.conninfo) as conn:
                try:
                    recheck(conn, view)
                except CutReply:
                    pass
                except release.Reassemble as lost:
                    if lost.args:
                        raise
                else:
                    return view.result
        if release_cut is not None:
            with reads.read_snapshot(committer.conninfo) as conn:
                return compact(conn, release_cut, bound_page, bound, release_id)
        return build_page(bound, release_id, bound_page)

    def discard():
        nonlocal built, release_cut
        built = release_cut = None

    def read():
        return delivery.read(caller=replace(caller, route="inspection"),
                             connection_id=connection_id, process_id=process_id, operation=operation,
                             class_limit=class_limit, max_content=maximum, task_ref=task_ref,
                             scopes=attempt_scopes, home_scope=home_scope, build=build,
                             proactive=revision is None, discard=discard)

    cache = committer.key_cache
    try:
        return read()
    except crypto.LeaseEnded as late:
        # The build's own cap ended long before: that is what the reader hears, wherever this was found (D4 §11.3).
        if scan.deadline is None or ended(late) != "time":
            raise
    if page_token is not None:
        raise _incomplete()
    with cache.attempt(crypto.Attempt(cache.clock)):        # the cut reply, with nothing that was opened
        return read()


def used(state, lines, retrieval):
    """The records that a view rests on: those that it judged usable, and the sources of its rows and hits."""
    refs = {source.revision for line in lines for source in line.sources if source.record_backed}
    refs.update(ref for row in (retrieval or ([],))[0] for ref in row[2])
    if state is not None:
        refs.update(ref for ref, usable in state.checked.items() if usable and isinstance(ref, str))
    return list(refs)


def assemble(state, scopes, position, detail, task_ref, operation, home_scope, revision, lines):
    targeted = revision is not None
    unpromoted = []
    if not targeted:
        # Continuing a task starts from its latest checkpoint, by any author; every other view starts from
        # the last one that the reader's principal wrote, for any task. A task_ref alone names a task budget.
        task_continuation = operation == "get_context" and task_ref is not None
        task_hash = checkpoint.task_key(state.committer, home_scope, task_ref) if task_continuation else None
        latest, own = checkpoint.latest_rows(
            state.conn, state.tenant, scopes, position, state.prefetch, state.usable, task_hash,
            principal=state.caller.principal, check=state.conn.check)
        begin = next(iter(latest.values()), None) if task_continuation else own
        cp_cut = begin.commit if begin is not None else None
        state.begin = begin.revision if begin is not None else None
        leading = latest[begin.task] if begin is not None else None
        if task_continuation and leading is not None:
            state.context_checkpoint = leading.revision
        if task_continuation:
            lead = list(state.checkpoints([leading] if leading else [], detail, include_closed=True))
            lines[:0] = lead
        elif operation == "get_context" and own is not None:
            # The start is known: write it before the other tasks' checkpoints are opened (F-RP44R-01).
            lead = list(state.checkpoints([leading], detail))
            if lead and lead[0].fields.get("status") == "open":
                state.context_checkpoint = leading.revision
                lines.append(lead.pop())
            lines.append(state.overlay_start(own))
            lines.extend(lead)
            for line in state.checkpoints([row for row in latest.values() if row is not leading], detail):
                lines.append(line)
        else:
            checkpoints = list(state.checkpoints(latest.values(), detail))
            if operation == "get_context":
                unpromoted = checkpoints
            else:
                lines.extend(checkpoints)
    for rev, fields, refs, scope in coordination.projection_rows(
            state.conn, state.committer, state.caller, scopes, position, state.clock, state.usable, revision, check=state.conn.check,
            inspect=state.inspect, deleted=lambda ref: authz.deleted_link(state.conn, state.caller, ref),
            prefetch=state.prefetch):
        lines.append(state.line("Coordination", scope, {**fields, "revision_id": rev}, refs, bounded=not targeted))
    if targeted:
        return None, None
    if not task_continuation:
        lines.extend(state.controls(position))
        lines.extend(state.events(position, detail))
    overlay, earlier = state.overlay(position, cp_cut)
    if task_continuation:
        # Continuation always leads with the checkpoint and its changes.
        lines[len(lead):len(lead)] = overlay
    else:
        if own is not None and operation != "get_context":
            lines.append(state.overlay_start(own))
        lines.extend(overlay)
        lines.extend(unpromoted)
    return earlier, cp_cut


def partial_page(lines, known_total, page, level, operation, release_id, bound, sizer, *, earlier=None, cp_cut=None):
    cut = replace(page, scan=None, stale=True)
    return pack(lines, earlier, cp_cut, cut, "index", level, operation, release_id, bound, sizer,
                partial_total=known_total, enumerated=len(lines), guard=crypto.check)


class ProjectionTooLarge(Exception):
    """A bounded materialization would exceed its character limit."""


def _json_parts(value, check):
    encoder = json.JSONEncoder(sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    for i, part in enumerate(encoder.iterencode(value)):
        if check is not None and i % 32 == 0:
            check()
        yield escape(part)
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


def _fit_references(fields, fits):
    """A checkpoint's line with as many references in the author's own words as ``fits`` takes, in reading order,
    and the number of the others. They give way before anything else of the checkpoint does."""
    doc, before = fields["checkpoint"], fields.get("references_omitted", 0)
    total = sum(map(checkpoint.own_words, (ref for holder, field in checkpoint.reference_lists(doc) for ref in holder[field])))

    def shown(count):
        if count == total:
            return fields
        short, left = {**doc, "confirmed_work": [dict(work) for work in doc["confirmed_work"]]}, count
        for holder, field in checkpoint.reference_lists(short):
            kept = []
            for ref in holder[field]:
                if own := checkpoint.own_words(ref):
                    left -= 1
                if not own or left >= 0:
                    kept.append(ref)
            holder[field] = kept
        return {**fields, "checkpoint": short, "references_omitted": before + total - count}

    if fits(fields):
        return fields
    low, high = 0, max(total - 1, 0)
    while low < high:
        middle = (low + high + 1) // 2
        low, high = (middle, high) if fits(shown(middle)) else (low, middle - 1)
    return shown(low)


def _fingerprint_line(digest, value, check):
    for part in _json_parts(value, check):
        for start in range(0, len(part), FINGERPRINT_CHARS):
            if check is not None:
                check()
            digest.update(part[start:start + FINGERPRINT_CHARS].encode("utf-8"))
    digest.update(b"\0")


def pack(lines, earlier, cp_cut, view, detail, level, operation, release_id, bound, sizer, *,
         partial_total=None, enumerated=None, budget_next_calls=(), continuation_args=None, retrieval=None, limit=None,
         guard=None, page_chars=PAGE_CHARS):
    """Pack from the requested cursor. A row too large for any page is shortened as a unit (§10.8)."""
    public = []
    start, expected, source_offset = view.start, view.expected, view.source_offset
    hit_start, hit_expected, cursor = view.hit_start, view.hit_expected, view.cursor
    position, stale, retrieval_position = view.position, view.stale, view.retrieval_position
    selection, opaque = view.selection, view.seal
    def checked():
        if guard is not None:
            guard()
        if view.scan is not None:
            view.scan.check()

    def limitations(cut):
        return reads.limitations(cut, "changes past the limits of this read" if stale else None)

    check = checked if guard is not None or view.scan is not None else None
    if check is not None:
        check()
        count_tokens = sizer.count

        def count(text):
            check()
            size = count_tokens(text)
            check()
            return size

        sizer = SimpleNamespace(count=count)
    task_ref = (continuation_args or {}).get("task_ref")

    def projected(line, layer, names=LINE_SOURCE_LIMIT):
        item = line.public(layer, stale, check=check, names=names, expansion=operation == "expand")
        if task_ref is not None and "expand" in item:
            item["expand"]["args"]["task_ref"] = task_ref
        return item

    digest = hashlib.sha256()
    has_coordination = False
    for line in lines:
        if check is not None:
            check()
        item = projected(line, detail)
        public.append(item)
        if enumerated is None:
            _fingerprint_line(digest, item, check)
            if len(line.sources) > 1:
                _fingerprint_line(digest, [s.revision for s in line.sources], check)
        has_coordination |= line.title == "Coordination"
    total = len(lines)
    hits, retrieval_coverage, next_cursor = retrieval or (
        [], {"status": "not_evaluated", "reason": "overview_incomplete"}, None)
    hit_fingerprint = hashlib.sha256(canonical.dumps(
        [(row[0]["revision_ref"], row[0].get("proposal_ref"), row[0].get("selected_span")) for row in hits]
    )).hexdigest() if operation == "get_context" else None
    # The search part stops at its deadline with this reason. The hub keeps its own position and coverage.
    events = (*retrieval_coverage.get("events", ()),
              *(part["reason"] for part in retrieval_coverage.get("skipped", ())))
    late = "work_budget" in events
    context = operation == "get_context"

    def unshown_start(end):
        """The start of a context's changes, if this first page does not carry its row (W-63(e), X21)."""
        if not context or start or hit_start or any(row.get("revision_id") == view.begin for row in public[:end]):
            return None
        return view.begin

    begin_fields = next((line.fields for line in lines if line.fields.get("revision_id") == view.begin), {})
    coverage = COVERAGE if operation != "expand" and (level == "L0" or has_coordination) else None
    marks, mark_text, current = view.marks(late=late, snapshot_only=context or source_offset is not None,
                                         coverage=coverage)
    if next_cursor is not None and cursor is not None and tuple(next_cursor) <= tuple(cursor):
        next_cursor = None
    fingerprint = digest.hexdigest()
    hits_changed = hit_start > len(hits)
    if expected is not None:
        hub, seen = (expected[:32], expected[32:]) if hit_expected else (expected, None)
        if not fingerprint.startswith(hub):
            raise UpmsError("position_unsatisfied", reason="hub_projection_changed")
        hits_changed |= seen is not None and not hit_fingerprint.startswith(seen)
    if hits_changed:
        if any(event in search.LIMITING_EVENTS for event in events):
            raise _incomplete()
        raise UpmsError("position_unsatisfied", reason="context_projection_changed")
    # A separate walk of one line uses the same selection, rights and projection
    # fingerprint. Its pages release the entire line even for a single citation.
    def walk(index, offset):
        fields = {"s": selection, "f": fingerprint, "n": index, "w": offset}
        if stale:
            fields["l"] = True
        if operation == "get_context" and position != retrieval_position:
            fields["p"] = position
        return opaque("continuation", retrieval_position if operation == "get_context" else position, fields)

    def follow(token):
        name = "continuation" if operation == "expand" else "continuation_token"
        return [{"tool": "upms_" + operation, "args": {**(continuation_args or {}), name: token},
                 "estimated_content_ref": None}]

    def least(**at):
        """The smallest page where the view, so changed, stands, in the layer of a recovery."""
        try:
            pack(lines, earlier, cp_cut, replace(view, **at), "index", level, operation, release_id, 0, sizer,
                 partial_total=partial_total, enumerated=enumerated, continuation_args=continuation_args,
                 retrieval=retrieval, limit=limit)
        except NothingFits as index:
            return index.minimum if index.requested_minimum is None else index.requested_minimum

    def restart(*, later=False):
        """The smallest first page, as a new call meets it (R-40), or None where only a search can tell its hits."""
        if not context or (retrieval is not None and cursor is None
                           and (not later or retrieval[1].get("reason") == "no_task_query")):
            return least(start=0, expected=None, source_offset=None, hit_start=0, hit_expected=False,
                         retrieval_position=position)

    def no_fit(counts, row, alone, *, first=False):
        if first or operation == "expand":
            return NothingFits(budget_next_calls, counts, minimum=restart() if budget_next_calls else row,
                               later_minimum=0 if first else row, page=alone)
        index = row if detail == "index" else least(expected=None, hit_expected=False)
        calls = budget_next_calls if detail != "index" else []
        return NothingFits(calls, counts, minimum=restart(later=True) if calls else None,
                           later_minimum=index, page=alone, requested_minimum=row)

    if source_offset is not None:
        if (not 0 <= start < total or type(source_offset) is not int
                or not 0 < source_offset < len(lines[start].sources)):
            raise UpmsError("position_unsatisfied", reason="token")
        line = lines[start]
        sources = line.sources
        marks.setdefault("restore_coverage", view.restore_lines)

        def part(end, token):
            body = {"handle": line.handle, "release_record_ref": release_id,
                    "sources": [s.citation(served_text=False if operation == "expand" else None)
                                for s in sources[source_offset:end]],
                    "returned": end - source_offset, "total": len(sources), "remaining": len(sources) - end,
                    "continuation_token": token, **marks}
            result = _render(body, check, limit=None)
            text = "\n".join([DATA_NOTICE, *mark_text, _render(body["sources"], check),
                              *([limitations(token is not None)] if operation == "expand" else [])])
            return (result, text), {k: body[k] for k in ("returned", "total", "remaining")}
        sizes = []
        for count in (LINE_SOURCE_LIMIT, 4, 2, 1):
            end = min(source_offset + count, len(sources))
            token = walk(start, end) if end < len(sources) else None
            (result, text), counts = part(end, token)
            measured = sizer.count(result) + sizer.count(text)
            sizes.append(measured)
            if measured <= bound:
                calls = follow(token) if token else []
                return Content(text, [s.revision for s in sources if s.record_backed],
                               "cut" if token or stale else "complete", detail,
                               counts, calls, result=result, hub_lines=[line.handle], measured_ref=measured)
        alone, counts = part(source_offset, None)
        # The notice with the required page material and no source (D4 §11.1).
        alone = notice_page(sizer, bound, alone, counts, detail) if "notice" in (view.notices or {}) else None
        raise no_fit({"returned": 0, "remaining": len(sources) - source_offset}, min(sizes), alone)
    known_total = len(lines) if enumerated is None else partial_total
    remaining_total = total if enumerated is None else known_total
    hit_snapshot = (opaque("snapshot", retrieval_position) if hits and retrieval_position is not None
                    and (not current or retrieval_position != position) else None)
    projected_hits = [row[0 if detail == "index" else 1] for row in hits]
    versions, replay = retrieval_coverage.get("versions"), retrieval_coverage.get("replay")
    retrieval_coverage = {key: value for key, value in retrieval_coverage.items() if key not in ("versions", "replay")}
    # No call takes this token, and the context names its start in a line (§11.1).
    checkpoint_watermark = None if cp_cut is None or context else opaque("watermark", cp_cut)
    coverage_chars = len(_render(view.restore_lines, check, limit=None)) + 32 if view.restore_lines else 0

    def line_text(line):
        state = (_checkpoint_text(line) if context and "checkpoint" in line
                 else _line_text(line, check, key=operation != "expand"))
        checkpoint_ref = f" record {line['revision_id']}" if context and line.get("kind") == "task_checkpoint" else ""
        part = f"{escape(line['title'])} [{line['handle']}]{checkpoint_ref} " + state
        if operation != "expand":
            citations = [f"record {source['revision_id']} span {span}; {support_text()}"
                         for source in line["sources"] for span in source.get("spans", ())]
            part = f"[{' | '.join(citations) if citations else 'orientation'}] {part}"
        elif line["sources"]:
            for index, source in enumerate(line["sources"]):
                if index == 0 or "support" in source:
                    mark = "; " + support_text() if "support" in source else ""
                    part += f" [record {source['revision_id']}{mark}]"
        return part

    sealed = {}     # A token's size changes each time it is sealed, so a page keeps the one it was measured with.

    def cite(index, item):
        # D4 §11.2: a line carries its sources, so one that names fewer says how to read the others.
        if enumerated is None and item.get("sources_omitted"):
            item["source_continuation_token"] = walk(index, len(item["sources"]))
        return item

    for index, item in enumerate(public):
        cite(index, item)

    def page(end, first=start, *, measure=False, hit_end=hit_start, hit_first=hit_start,
             more=True, shown=None):
        if check is not None:
            check()
        token = None
        if more and enumerated is None and (end < total or hit_end < len(hits) or next_cursor is not None):
            fields = {"s": selection, "f": fingerprint, "n": end}
            if stale:
                fields["l"] = True
            if operation == "get_context":
                fields["r"] = search.COMPILER_VERSION
                if position != retrieval_position:
                    fields["p"] = position
                advance = hit_end == len(hits) and next_cursor is not None
                if hit_end and not advance:
                    # Two comparisons fit the same 32-byte token field.
                    fields.update(h=hit_end, f=fingerprint[:32] + hit_fingerprint[:32])
                if current_cursor := next_cursor if advance else cursor:
                    fields["c"] = current_cursor
                if replay is not None and not advance:
                    fields["v"] = replay        # the same window again, without a new inference (R-28)
            if (end, hit_end) not in sealed:
                sealed[end, hit_end] = opaque(
                    "continuation", retrieval_position if operation == "get_context" else position, fields)
            token = sealed[end, hit_end]
        counts = {"returned": end - first, "total": known_total,
                  "remaining": remaining_total - end if remaining_total is not None else None}
        if enumerated is not None:
            counts["enumerated"] = enumerated
            counts["omitted"] = enumerated - counts["returned"]
        content = {"level": level, "projection_version": PROJECTION_VERSION, "lines": public[first:end],
                   "continuation_token": token, "checkpoint_watermark": checkpoint_watermark,
                   "earlier_changes": earlier, "release_record_ref": release_id, **marks, **counts}
        if operation == "get_context":
            del content["release_record_ref"]  # Already sent in the control envelope.
            del content["checkpoint_watermark"]
            content["retrieval"] = {"items": projected_hits[hit_first:hit_end], "coverage": retrieval_coverage,
                                    "returned": hit_end - hit_first, "omitted": len(hits) - hit_end,
                                    "more_windows": next_cursor is not None}
            if hit_snapshot is not None:
                content["retrieval"]["snapshot_token"] = hit_snapshot
            if versions is not None:
                content["retrieval"]["versions"] = versions
        text = [DATA_NOTICE, *mark_text]
        if operation != "expand":
            text.append(f"Earlier changes: {'not counted' if earlier is None else earlier}.")
        if first == 0 and (begin := unshown_start(end if shown is None else shown)) is not None:
            # The compact page names the author too. The richer layers name it in the start's own row (D4 §10.8).
            content["starting_checkpoint"] = {"revision_id": begin, **{
                name: begin_fields[name] for name in ("availability", *(["author"] if detail == "index" else []))
                if name in begin_fields}}
            by = f" by {escape(begin_fields['author'])}" if "author" in content["starting_checkpoint"] else ""
            text.append(f"Changes since checkpoint {begin}{by}.")
        text_length = sum(len(part) + 1 for part in text) - sum(len(line) + 1 for line in view.restore_lines)
        try:
            for i in range(first, end):
                if check is not None:
                    check()
                line = public[i]
                if not measure and len(line.get("value", "")) > page_chars:
                    return None
                part = line_text(line)
                text_length += len(part) + 1
                if not measure and text_length > page_chars:
                    return None
                text.append(part)
            if operation == "get_context":
                skipped = ", ".join(sorted({part["reason"] for part in retrieval_coverage.get("skipped", [])}))
                limitation = retrieval_coverage.get("reason") or skipped
                suffix = f" ({limitation})" if limitation else ""
                text.append(f"Retrieval: {retrieval_coverage['status']}{suffix}.")
                if fragment_note := retrieval_coverage.get("fragment_note"):
                    text.append(fragment_note)
                if border_note := retrieval_coverage.get("border_note"):
                    text.append(border_note)
                for item in projected_hits[hit_first:hit_end]:
                    text.append(_retrieval_text(item))
            if operation == "expand":
                text.append(limitations(any("source_continuation_token" in row for row in public[first:end])))
            result = _render(content, check, limit=None if measure else page_chars + coverage_chars)
        except ProjectionTooLarge:
            return None
        return result, "\n".join(text), token, counts

    def minimum_row(index):
        return hits[index][0]

    def shorten(index, hit=False):
        nonlocal hits, lines
        if not hit and "checkpoint" in public[index]:
            def fits(fields):
                lines[index] = replace(line, fields=fields)         # here only: the view keeps the whole line
                public[index] = cite(index, projected(lines[index], detail))
                return reads.page_size(sizer, page(index + 1, index, measure=True)) <= limit

            line, lines = lines[index], [*lines]
            fits(_fit_references(line.fields, fits))
        if not hit and context and index == 0 and public[0].get("kind") == "task_checkpoint":
            return  # The checkpoint is indivisible (§10.8, Amendment 2).
        for names in (4, 2, 1, 0, None):
            if hit:
                shown, projected_hits[index] = projected_hits[index], minimum_row(index)
                parts = page(start, measure=True, hit_end=index + 1, hit_first=index)
                projected_hits[index] = shown
            else:
                parts = page(index + 1, index, measure=True)
            if reads.page_size(sizer, parts) <= limit:
                return
            if hit:
                hits = list(hits)
                hits[index] = (*(coordination.fewer_names(row if names is not None else _key_by_id(row), names or 0)
                                 for row in hits[index][:2]), *hits[index][2:])
                projected_hits[index] = hits[index][0 if detail == "index" else 1]
            else:
                layer = detail if names is not None else "index"
                public[index] = cite(index, projected(lines[index], layer, names or 0))

    if limit is not None and start < total:
        shorten(start)
    if limit is not None and hit_start < len(hits):
        shorten(hit_start, hit=True)
    first = not (start or hit_start or cursor)
    hit_end = hit_start
    if enumerated is not None:
        # Fit the finished compact rows in order. A large row cannot hide a smaller one.
        finished = tuple(zip(lines, public, strict=True))
        lines, public = [], []
        empty = page(0)
        size = reads.page_size(sizer, empty)
        fit, left = ((0, empty) if size <= bound else None), bound - size
        for line, item in finished:
            # The start row can replace the separate checkpoint name in both forms.
            names_start = context and view.begin is not None and item.get("revision_id") == view.begin
            try:
                row = _render(item, check, limit=PAGE_CHARS + coverage_chars)
                text = line_text(item)
            except ProjectionTooLarge:
                continue
            if not names_start and sizer.count(row) + sizer.count(text) > left + 8:
                continue                    # Allow for token joins and changing page counts.
            lines.append(line)
            public.append(item)
            parts = page(len(lines))
            if (size := reads.page_size(sizer, parts)) <= bound:
                fit, left = (len(lines), parts), bound - size
            else:
                lines.pop()
                public.pop()
        total = len(lines)
        if fit is None:
            raise NothingFits([], {"returned": 0, "total": known_total, "remaining": known_total,
                                   "enumerated": enumerated, "omitted": enumerated},
                              minimum=reads.page_size(sizer, page(0, measure=True)))
    elif operation == "get_context":
        from .search import EXCERPT_TOKENS, _cut

        end = start
        checkpoint_end = start + int(start == 0 and total > 0
                                     and public[0].get("kind") in LEADING)
        # The first row goes on every page, so the fixed part names the start only if that row does not.
        fixed = reads.page_size(sizer, page(start, measure=True, shown=checkpoint_end))
        room = max(0, bound - fixed)
        hub_quota = room // 4
        hub_size = retrieval_size = 0

        def row_size(row, render):
            return sizer.count(_render(row, check)) + sizer.count(render(row))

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
            lo, hi = EXCERPT_TOKENS + 1, sizer.count(render(original)) - 1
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
        if fit is None and not first and next_cursor is None and total - start + len(hits) - hit_start == 2:
            # A terminal pair can fit where a single row plus its continuation cannot.
            projected_hits[hit_start:] = [minimum_row(i) for i in range(hit_start, len(hits))]
            parts = page(total, hit_end=len(hits))
            if reads.page_size(sizer, parts) <= bound:
                fit, hit_end = (total, parts), len(hits)
    else:
        fit = reads.fit_page(sizer, bound, start, total, page)
    if fit is None:
        # Smaller-layer requests restart enumeration; their pagination identity
        # differs because they project a different set of fields.
        counts = {"returned": 0, "remaining": remaining_total - start if remaining_total is not None else None}
        if start == total and hit_start < len(hits):
            row = reads.first_page_size(sizer, len(hits) - hit_start, lambda count: page(
                start, measure=True, hit_end=hit_start + count))
        else:
            row = reads.first_page_size(sizer, total - start, lambda count: page(start + count, measure=True))
            if hits and first and total and public[0].get("kind") not in LEADING:
                # Without a row that must lead, a first page can hold a hit alone.
                row = min(row, reads.page_size(sizer, page(0, measure=True, hit_end=1)))
            elif not first and hit_start < len(hits):
                projected_hits[hit_start] = minimum_row(hit_start)
                row = min(row, reads.first_page_size(sizer, len(hits) - hit_start, lambda count: page(
                    start, measure=True, hit_end=hit_start + count)))
        alone = None
        if "notice" in (view.notices or {}):
            # The notice with the required page material, no row and an unadvanced cursor (D4 §11.1).
            alone = notice_page(sizer, bound, page(start, measure=True, more=False), counts, detail)
            if alone is not None and (begin := unshown_start(start)) is not None:
                alone.items.append(begin)
        raise no_fit(counts, row, alone, first=first)
    end, (result, text, token, counts) = fit
    returned = lines[start:end]
    begin = unshown_start(end)
    refs = [begin] if begin is not None else []
    seen = set(refs)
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
    if operation == "expand":           # one record: what is left of it is its sources
        token = next((item["source_continuation_token"] for item in public if "source_continuation_token" in item), None)
    calls = follow(token) if token is not None else []
    return Content(text, refs, "complete" if current and not token else "cut", detail, counts, calls, result=result,
                   hub_lines=[line.handle for line in returned] if operation != "expand" else [], spans=spans,
                   # A whole record is counted after the build: its size alone would use up the build's time.
                   measured_ref=sizer.count(result) + sizer.count(text) if page_chars == PAGE_CHARS else None)


def _key_by_id(hit):
    """A hit too large for any page names its key by identity alone, as a line's compact form does."""
    return {"key_id" if name == "key" else name: value["key_id"] if name == "key" else value
            for name, value in hit.items()}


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
        qualifications += "; " + "; ".join([decision["status"], coordination.decision_authority_text(decision),
                                             *decision["labels"]])
    if item.get("excerpt_label") == "orientation":
        qualifications += "; orientation"
    # Half of the names that the JSON gives: eight with their authors, there and here, leave a hit no
    # room in a page of 1,500 tokens, and it would never be served.
    if conflicts := coordination.conflicts_text(item, names=coordination.LINE_RELATION_LIMIT // 2):
        qualifications += "; " + conflicts          # wherever either record appears (D4 §12.1 item 4)
    excerpt = render(item["excerpt"]) if item.get("excerpt") else "(source unavailable)"
    if item.get("excerpt_omitted") == "work_budget":
        excerpt = "Orientation was not evaluated within the work budget."
    return (f"[{where}; {qualifications}; source classes {','.join(item['source_classes'])}; "
            f"{attribution['channel']} by {escape(attribution['witness'])}; {support_text()}] "
            + ("Key: " + render({k: v for k, v in item["key"].items() if k != "key_id"}) + " " if "key" in item else
               f"Key id: {item['key_id']} " if "key_id" in item else "")
            + excerpt
            + (" Original: " + render(item["original_excerpt"]) if item.get("original_excerpt") else ""))


def _checkpoint_classes(line):
    """A checkpoint's own source classes, and those of it with the records it cites."""
    return line["sources"][0]["classes"], line["source_classes"]


def _reference_text(ref):
    return render(ref) if checkpoint.own_words(ref) else ref


def _checkpoint_text(line):
    doc, (own, cited) = line["checkpoint"], _checkpoint_classes(line)
    parts = [f"{doc['task_state']} by {escape(doc['author'])} at {line['time']}; source classes {','.join(own)}"
             + (f"; with the records it cites {','.join(cited)}" if cited != own else ""),
             "Objective: " + render(doc["objective"])]
    for work in doc["confirmed_work"]:
        qualification = ", ".join(filter(None, [work.get("status"), *map(_reference_text, work["evidence_refs"])]))
        parts.append(render(work["text"]) + (f" [{qualification}]" if qualification else ""))
    for field in CHECKPOINT_HEADINGS[2:]:
        if doc[field]:
            shown = map(render if field in checkpoint.TEXT_LISTS else _reference_text, doc[field])
            parts.append(field.replace("_", " ").capitalize() + ": " + ", ".join(shown))
    if omitted := line.get("references_omitted"):
        parts.append(f"References omitted: {omitted}")
    return " · ".join(parts)


def _line_text(line, check=None, *, key=True):
    """``key``: a hub line repeats its key in the text (D4 §11.1); a whole record keeps that room."""
    if "decision" in line:
        decision = line["decision"]
        state = " · ".join([decision["status"], escape(decision["display"]) if "display" in decision else
                            coordination.decision_authority_text(decision), *decision["labels"]])
        if cited := decision.get("basis_records"):
            state += " · basis records: " + ", ".join(cited) + (
                f"; {omitted} more" if (omitted := decision.get("basis_records_omitted")) else "")
        if "value" in line:
            state += " " + render(line["value"])
    elif "checkpoint" in line:
        state = _render(line["checkpoint"], check)
    elif line.get("kind") == "overlay_start":
        state = "changes since checkpoint " + line["revision_id"] + (
            " of task " + render(line["task_ref"]) if "task_ref" in line else "")
    else:
        authored = line.get("value", line.get("excerpt"))
        state = (render(authored) if authored is not None
                 else line.get("completion", line.get("status", line.get("kind", ""))))
    related = {k: line[k] for k in ("key", "time", "time_precision", "changes", "author", "source_classes",
                                     "overdue", "due", "completion", "availability",
                                     "conflicts", "conflicts_omitted", "unknown_conflicts_omitted",
                                     "possible_duplicate_key", "key_id", "expand",
                                     "sources_omitted", "more_sources", "value_truncated",
                                     "excerpt_omitted", "references_omitted")
               if (line.get(k) or k == "time" and k in line) and (key or k != "key")}     # an unknown time is said
    if "checkpoint" in line:
        own, cited = _checkpoint_classes(line)
        related["source_classes"] = own
        if cited != own:
            related["source_classes_with_cited_records"] = cited
    elif "status" in line:
        # A coordination line's kind and status survive its text rendering (D4 §11.1, TE-02).
        related = {"kind": line.get("kind"), "status": line["status"], **related}
    more = " More possible duplicates may exist." if line.get("more_possible_duplicates") else ""
    return state + (" " + _render(related, check) if related else "") + more
