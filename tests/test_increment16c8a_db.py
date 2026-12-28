"""Increment 16c-8a cases through the canonical and send owners."""
from contextlib import contextmanager, redirect_stderr
import ctypes
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import hashlib
import io
from itertools import product
import json
import os
import re
import signal
import subprocess
import sys
from time import monotonic, perf_counter_ns, sleep
from pathlib import Path
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import psycopg
from psycopg import sql

from upms import analyzer, archive, authz, borders, capture, config, coordination, crypto, deletion, e2, embedding, eq, index
from upms import index_jobs, index_reference, lang, lexical, mcp, overview, release, search, sessions, tokens
from upms.errors import UpmsError
from upms.ids import new_id
from upms.index_jobs import APPEND, REBUILD
from upms.segment_cache import SegmentCache

from . import write_tap
from . import test_increment16c6c_db as prior
from . import test_daemon, test_restore, test_restore_assembly
from .base import cluster
from . import test_coordination
from .test_coordination import CoordinationCase
from .test_increment11a_db import SearchCase, word
from .test_overview import SCAN_CLOCK
from .test_increment16c_db import BatchFixture
from .test_increment10b import MODEL_DIR
from .test_lifecycle import LifecycleCase
from .test_skeleton import FakeClient

SYS_TGKILL = 234                                                  # Linux x86-64


class CaptureTime(LifecycleCase):
    adapter = True

    def test_V3_adapter_time_precision_and_commit_filter(self):
        october = datetime(2026, 10, 20, 8, tzinfo=timezone.utc)
        november = datetime(2026, 11, 1, 10, tzinfo=timezone.utc)
        matches = []
        begin = self.inst.committer._begin

        def allocate(conn):
            position, _ = begin(conn)
            return position, november

        for frame, observed, precision in (({"time": october.isoformat()}, october, "exact"),
                                           ({"time": "unknown"}, None, "unknown"),
                                           ({}, None, "unknown")):
            with patch.object(self.inst.committer, "_begin", side_effect=allocate):
                turn = self.turn(role="user", text="The November record contains marmalade.", frame=frame)
            rev = turn["revision_id"]
            self.assertEqual(self.sql(
                "SELECT e.observed_at,e.observed_precision,f.frame_time,e.committed_at"
                " FROM canonical.event e JOIN canonical.context_frame f USING (tenant_id,revision_id)"
                " WHERE e.revision_id=%s", (rev,)), [(observed, precision, observed, november)])
            matches.append(rev)

        def found(revision, *period):
            filters = {"kinds": ["event"]}
            if period:
                filters["time"] = {"axis": "commit", "from": period[0], "to": period[1]}
            answer = self.send(self.mcp, "search", query_text=revision, filters=filters)
            return revision in json.loads(answer["result"])["groups"]["exact"]

        for revision in matches:
            self.assertTrue(found(revision))
            self.assertTrue(found(revision, "2026-11-01T00:00:00Z", "2026-11-30T23:59:59Z"))
            self.assertFalse(found(revision, "2026-10-01T00:00:00Z", "2026-10-31T23:59:59Z"))

    def test_V3_direct_timestamp_is_sampled_before_commit(self):
        observed = datetime(2026, 10, 20, 8, tzinfo=timezone.utc)
        with patch.object(capture, "datetime", wraps=datetime) as clock:
            clock.now.return_value = observed
            revision = self.direct("An observed local capture.")
        (time, precision, committed), = self.sql(
            "SELECT observed_at,observed_precision,committed_at FROM canonical.event"
            " WHERE revision_id=%s", (revision,))
        self.assertEqual((time, precision), (observed, "exact"))
        self.assertNotEqual(time, committed)

    def test_V3_r2_database_rejects_inconsistent_observation_precision(self):
        revision = self.turn(role="user", frame={"time": "unknown"})["revision_id"]
        stamp = datetime(2026, 12, 1, tzinfo=timezone.utc)
        with psycopg.connect(self.core_dsn, autocommit=True) as conn:
            for observed, precision in ((None, "exact"), (stamp, "unknown")):
                with self.subTest(precision=precision):
                    with self.assertRaises(psycopg.errors.CheckViolation,
                                           msg="r2_reason=invalid_observation_pair_accepted") as failure:
                        conn.execute("UPDATE canonical.event SET observed_at=%s,observed_precision=%s WHERE revision_id=%s",
                                     (observed, precision, revision))
                    self.assertEqual(failure.exception.diag.constraint_name, "event_observed_time_precision")
            for precision in ("exact", "day", "interval"):
                conn.execute("UPDATE canonical.event SET observed_at=%s,observed_precision=%s WHERE revision_id=%s",
                             (stamp, precision, revision))
            conn.execute("UPDATE canonical.event SET observed_at=NULL,observed_precision='unknown' WHERE revision_id=%s",
                         (revision,))

    def test_V3_r2_correction_and_redaction_preserve_their_distinct_time_semantics(self):
        original = self.turn(role="user", text="An original assessment.", frame={"time": "unknown"})["revision_id"]
        owner = self.connection("cli")
        corrected = self.applied("correct", original, conn=owner, replacement="A revised assessment.")["revision_id"]
        exact = datetime(2026, 10, 20, 8, tzinfo=timezone.utc)
        for timestamp, precision in ((None, "unknown"), (exact, "exact")):
            frame = {"time": timestamp.isoformat() if timestamp is not None else "unknown"}
            source = self.turn(role="user", text="A limited record.", frame=frame)["revision_id"]
            kept = self.applied("redact", source, conn=owner,
                                remove_spans=[{"byte_start": 2, "byte_end": 9}])["revision_id"]
            self.assertEqual(self.sql("SELECT observed_at,observed_precision FROM canonical.event WHERE revision_id=%s",
                                      (kept,)), [(timestamp, precision)], "r2_reason=redaction_changed_observation")
        self.assertEqual(self.sql("SELECT observed_at=committed_at,observed_precision FROM canonical.event"
                                  " WHERE revision_id=%s", (corrected,)), [(True, "exact")],
                         "r2_reason=correction_kept_observation_precision")

    def recent_event_lines(self):
        owner = self.connection("cli")
        seen, args = {}, {"level": "L1", "detail": "full"}
        for _ in range(30):
            page = json.loads(self.send(owner, "get_overview", **args)["result"])
            for line in page["lines"]:
                if line.get("kind") == "captured_turn":
                    seen.update((source["revision_id"], line) for source in line["sources"])
            if not page.get("continuation_token"):
                return seen
            args["continuation_token"] = page["continuation_token"]
        self.fail("r2_reason=overview_continuation_not_exhausted")

    def at_the_cutoff(self, cut, *, late=False):
        """D4 §11.1 with Amendment 6 point 3 (D-216): commit events 168 hours before ``cut`` and just before
        that, then read at ``cut``. The projection runs after each commit, or ``late``, once at ``cut``.
        Returns both groups of events with their observed time and precision, the lines served at ``cut``
        and the events whose line is stored then."""
        clock = cut
        begin = self.inst.committer._begin

        def allocate(conn):
            position, _ = begin(conn)
            return position, clock

        def capture_at(moment):
            nonlocal clock
            clock = moment
            made = {}
            for observed in (moment, moment - timedelta(days=400), moment + timedelta(days=365), None):
                frame = {"time": observed.isoformat() if observed is not None else "unknown"}
                revision = self.turn(role="user", text="A recorded observation.", frame=frame)["revision_id"]
                made[revision] = (observed, "unknown" if observed is None else "exact")
            made[self.turn(role="user", text="An observation without a time.", frame={})["revision_id"]] = (None, "unknown")
            if not late or moment == cut:
                self.inst.projection.drain_ready(128)
            return made

        # SCAN_CLOCK: on a busy host the 0.2 s scan limit would cut the answer, whatever the cutoff.
        with (patch.object(self.inst.committer, "_begin", side_effect=allocate),
              patch.object(overview, "time", SCAN_CLOCK),
              patch.object(overview, "datetime", wraps=datetime) as read_clock):
            read_clock.now.side_effect = lambda zone: clock
            cutoff = cut - timedelta(hours=168)
            before, recent = capture_at(cutoff - timedelta(microseconds=1)), capture_at(cutoff)
            self.assertEqual({at for at, in self.sql("SELECT committed_at FROM canonical.event WHERE revision_id=ANY(%s)",
                                                     (list(recent),))}, {cutoff})
            capture_at(cut)
            lines = self.recent_event_lines()
            stored = {handle for handle, in self.sql("SELECT handle FROM serving.hub_line")}
        return before, recent, lines, stored

    def test_V3_an_event_is_recent_for_168_hours_after_its_commit_whatever_its_observed_time(self):
        for late, cut in ((False, datetime(2026, 12, 10, 12, tzinfo=timezone.utc)),
                          (True, datetime(2027, 1, 10, 12, tzinfo=timezone.utc))):
            with self.subTest(late=late):
                before, recent, lines, stored = self.at_the_cutoff(cut, late=late)
                self.assertLessEqual(recent.keys(), lines.keys(), "the overview dropped an event at the cutoff")
                self.assertFalse(before.keys() & lines.keys(), "the overview kept an event from before the cutoff")
                for revision, (observed, precision) in recent.items():
                    self.assertEqual((lines[revision].get("time"), lines[revision].get("time_precision")),
                                     (observed.isoformat() if observed is not None else None, precision),
                                     "the overview does not show the observed time and its precision")
                self.assertLessEqual(recent.keys(), stored, "the projection dropped an event at the cutoff")
                self.assertFalse(before.keys() & stored, "the projection kept an event from before the cutoff")

    def test_V3_a_clock_change_in_the_database_zone_leaves_168_hours(self):
        (database,), = self.sql("SELECT current_database()")
        zone = sql.SQL("ALTER DATABASE {} SET timezone TO 'America/New_York'").format(sql.Identifier(database))
        reset = sql.SQL("ALTER DATABASE {} RESET timezone").format(sql.Identifier(database))
        self.sql(zone)
        self.addCleanup(self.sql, reset)
        # New York's week before each November cut has 169 hours, the one before each March cut 167.
        for late, cut in ((False, datetime(2026, 11, 4, 12, tzinfo=timezone.utc)),
                          (False, datetime(2027, 3, 17, 12, tzinfo=timezone.utc)),
                          (True, datetime(2027, 11, 10, 12, tzinfo=timezone.utc)),
                          (True, datetime(2028, 3, 15, 12, tzinfo=timezone.utc))):
            with self.subTest(late=late, cut=cut.isoformat()):
                before, recent, lines, stored = self.at_the_cutoff(cut, late=late)
                self.assertEqual((recent.keys() - lines.keys(), before.keys() & lines.keys()), (set(), set()),
                                 "served overview")
                self.assertEqual((recent.keys() - stored, before.keys() & stored), (set(), set()), "stored projection")

    def test_S8_r2_overview_has_no_user_visible_late_objection_history(self):
        self.turn(role="user", text="A line for the orientation projection.")
        self.inst.projection.drain_ready(128)
        lines = self.recent_event_lines()
        self.assertTrue(lines)
        self.assertNotIn("late_objection_delta", json.dumps(list(lines.values())),
                         "r2_reason=overview_exposed_late_objection_history")

    def test_FRAME1_mcp_note_frame_ignores_speaker_addressee_and_task_claims(self):
        revision = self.note(text="Speaker: Alice. Addressee: Bob. Task: invent authority.")["result"]["revision_id"]
        (sealed,), = self.sql("SELECT sealed FROM canonical.context_frame WHERE revision_id=%s", (revision,))
        self.assertEqual(self.open_field(revision, "context_frame", sealed),
                         {"speaker": "session:" + self.mcp.session_id, "addressees": "unknown",
                          "task_ref": "unknown", "project_ref": "unknown", "files_in_use": "unknown"})



class CanonicalProtection(BatchFixture):
    @classmethod
    def setUpClass(cls):
        make = test_daemon.make_config
        with patch.object(test_daemon, "make_config", side_effect=lambda *args: make(*args, binding="per_session")):
            super().setUpClass()

    def permissions(self, revision, rights):
        owner = self.connection("cli")
        result = self.ok(owner, "set_permissions", request_id=new_id(), scope_id=self.scope,
                         expected_revision=revision,
                         entries=[{"who": "owner", "rights": "r--m"}, {"who": "other", "rights": rights}])
        self.assertEqual(result["outcome"], "committed")
        return owner

    def test_V56_owner_and_other_permissions_are_unioned(self):
        (current,), = self.sql("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id=%s",
                               (self.scope,))
        owner = self.permissions(current, "-wc-")

        def restore_permissions():
            (version,), = self.sql("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id=%s",
                                   (self.scope,))
            out = self.ok(owner, "set_permissions", request_id=new_id(), scope_id=self.scope,
                          expected_revision=version, entries=[{"who": "owner", "rights": "rwcm"}])
            self.assertEqual(out["outcome"], "committed")

        self.addCleanup(restore_permissions)
        # The owner entry contributes read and manage, and the other entry contributes write and curate.
        (entries,), = self.sql(
            "SELECT entries FROM canonical.permission_revision WHERE scope_id=%s AND revision_no=%s",
            (self.scope, current + 1))
        self.assertEqual({entry["who"]: entry["rights"] for entry in entries}, {"owner": "r--m", "other": "-wc-"})
        target = self.direct("A direct note about archival practice.")
        corrected = self.applied("correct", target, conn=owner, replacement="A corrected account of archival practice.")
        self.permissions(current + 1, "----")
        refused = self.ok(owner, "capture_direct", request_id=new_id(), text="A refused follow-up.")
        self.assertEqual(refused["result"], {"error": "forbidden"})
        denied = self.mutate("correct", corrected["revision_id"], conn=owner, replacement="A refused correction.")
        self.assertEqual(denied["error"], {"error": "forbidden"})
        self.assertIsNone(self.envelope(self.expand(conn=owner, revision=corrected["revision_id"]))["error"])

    def test_DENY1_directory_and_permission_revision_fail_closed_on_real_operations(self):
        text = "A directory authority fixture about lapis."
        target = self.put(text)
        owner = self.connection("cli")
        before = self.sql("SELECT (SELECT count(*) FROM canonical.event),"
                          " (SELECT count(*) FROM canonical.deletion),"
                          " (SELECT count(*) FROM canonical.control)")
        (version, saved), = self.sql(
            "SELECT revision_no,entries::text FROM canonical.permission_revision WHERE scope_id=%s"
            " ORDER BY revision_no DESC LIMIT 1", (self.scope,))
        update = "UPDATE canonical.permission_revision SET entries=%s WHERE scope_id=%s AND revision_no=%s"
        # Make the real principal SELECT return no directory row to the core role.
        # Preserve referential integrity and the already-authenticated connections.
        self.sql("ALTER TABLE canonical.principal ENABLE ROW LEVEL SECURITY")
        try:
            self.assertFalse(self.sql("SELECT 1 FROM canonical.principal", dsn=self.core_dsn))
            with psycopg.connect(self.core_dsn) as conn:
                self.assertIsNone(authz.scope_rights(conn, self.ids["owner"], self.scope))
            self.assert_denied_routes(owner, target, text)
        finally:
            self.sql("ALTER TABLE canonical.principal DISABLE ROW LEVEL SECURITY")
        try:
            self.sql(update, (json.dumps([{"who": "owner", "rights": "rwcm"}, {"who": "foreign", "rights": "r---"}]),
                              self.scope, version))
            self.assert_denied_routes(owner, target, text)
        finally:
            self.sql(update, (saved, self.scope, version))
        self.assertEqual(before, self.sql("SELECT (SELECT count(*) FROM canonical.event),"
                                          " (SELECT count(*) FROM canonical.deletion),"
                                          " (SELECT count(*) FROM canonical.control)"))
        self.assertIsNone(self.envelope(self.expand(revision=target))["error"])

    def assert_denied_routes(self, owner, target, text):
        for operation, args in (("expand", {"revision": target}), ("search", {"query_text": "lapis"}),
                                ("discover", {}), ("get_overview", {"level": "L0"}),
                                ("get_context", {"task_ref": new_id()}),
                                ("correct", {"target_revision": target, "replacement": "Refused replacement.",
                                             "request_id": new_id()}),
                                ("delete_preview", {"targets": [target], "request_id": new_id()})):
            with self.subTest(operation=operation):
                reply = self.call(owner, operation, **args)
                if "error" in reply:
                    self.assertEqual(reply["error"], "not_found_or_unauthorized")
                    continue
                out = reply["result"]
                self.assertNotIn(target, json.dumps(out))
                self.assertNotIn(text, json.dumps(out))
                envelope = self.envelope(out)
                self.assertEqual(envelope["error"], {"error": "not_found_or_unauthorized"})
                self.assertIsNone(out.get("right_id"))
        refused = self.call(owner, "capture_direct", request_id=new_id(), text=text)
        error = refused.get("error") or refused["result"]["result"]["error"]
        self.assertEqual(error, "not_found_or_unauthorized")

    def test_V51_purged_ingestion_identity_cannot_reuse_logical_id(self):
        self.direct("An independent event remains outside the deletion.")

        def ingest(source_revision):
            return capture.capture_direct(self.inst.committer, self.inst.store, principal=self.ids["owner"],
                                          request_id=new_id(), scope=self.scope,
                                          text=b"A revision of an observed document.",
                                          source_message_id="synthetic-v51", source_revision=source_revision)

        old = ingest("original").result["revision_id"]
        (logical,), = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id=%s", (old,))
        self.finish_purge(self.drop([old])["deletion_id"])
        self.assertEqual(ingest("original").result,
                         {"error": "capture_rejected", "reason": "ingestion_identity_conflict"})
        new = ingest("replacement").result["revision_id"]
        self.assertNotEqual(old, new)
        (new_logical,), = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id=%s", (new,))
        self.assertNotEqual(logical, new_logical)

    def test_V26_fork_join_and_real_earlier_exposure_cut(self):
        def open_session(key, **fork):
            conn = self.connection("mcp")
            out = self.ok(conn, "session_open", request_id=new_id(), session_key=key,
                          integration={"name": "fixture", "build": "fixture"}, **fork)
            self.assertEqual(out["outcome"], "committed")
            return conn, out

        parent, opened = open_session("v26-parent")
        source = self.direct("An observed group source.")
        before = self.envelope(self.expand(conn=parent, revision=source))["release_record_ref"]
        earlier = self.own("An authored statement before the fork.", conn=parent)
        fork, _ = open_session("v26-fork", forked_from_key="v26-parent")
        (membership,), = self.sql("SELECT from_position FROM canonical.session_group_history WHERE session_id=%s",
                                  (fork.session_id,))
        (position,), = self.sql("SELECT commit_position FROM canonical.session WHERE session_id=%s",
                                (fork.session_id,))
        self.assertEqual(membership, position)
        after = self.envelope(self.expand(conn=fork, revision=source))["release_record_ref"]
        (edge,), = self.sql("SELECT parent_ref FROM canonical.ancestry_edge WHERE child_revision=%s", (earlier,))
        group, cutoff = edge.removeprefix("releases:").split("@")
        self.assertEqual(group, opened["result"]["group_id"])
        self.assertLess(int(cutoff), position)
        with psycopg.connect(self.core_dsn) as conn:
            actual = release.releases_covered(conn, group, int(cutoff), self.tenant)
        self.assertIn(before, actual)
        self.assertNotIn(after, actual)

    def test_V26_r2_core_role_cannot_overwrite_existing_fork_membership(self):
        parent, fork = self.connection("mcp"), self.connection("mcp")
        for connection, name, fields in ((parent, "v26-r2-parent", {}),
                                         (fork, "v26-r2-fork", {"forked_from_key": "v26-r2-parent"})):
            opened = self.ok(connection, "session_open", request_id=new_id(), session_key=name,
                             integration={"name": "fixture", "build": "fixture"}, **fields)
            self.assertEqual(opened["outcome"], "committed")
        (join, group), = self.sql("SELECT from_position,group_id FROM canonical.session_group_history WHERE session_id=%s",
                                  (fork.session_id,))
        with psycopg.connect(self.core_dsn, autocommit=True) as conn:
            self.assertEqual(sessions.group_of(conn, fork.session_id, join, self.tenant), group)
            with self.assertRaises(psycopg.errors.InsufficientPrivilege, msg="r2_reason=membership_mutable_in_place"):
                conn.execute("UPDATE canonical.session_group_history SET group_id=%s WHERE session_id=%s",
                             ("session:" + fork.session_id, fork.session_id))
            self.assertIsNone(sessions.group_of(conn, fork.session_id, join - 1, self.tenant))
            self.assertEqual(sessions.group_of(conn, fork.session_id, join, self.tenant), group)

    def test_V64_mcp_deletion_preview_writes_json_and_rendering(self):
        with self.mcp_server() as (server, stream):
            target = self.own("A record to preview for deletion.", conn=server.client.conn)
            texts = self.mcp_result(server, stream, "delete_preview", targets=[target])
        self.assertEqual(len(texts), 3)
        self.assertIsNone(json.loads(texts[0])["error"])
        self.assertIn(target, texts[1])
        self.assertIn(deletion.NOTICE, texts[2])

    @contextmanager
    def mcp_server(self):
        stream = io.BytesIO()
        server = mcp.Server(FakeClient(self, self.connection("mcp")), stream)
        server.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
            "protocolVersion": "2025-06-18", "clientInfo": {"name": "test", "version": "1"}}})
        yield server, stream

    def mcp_result(self, server, stream, name, **arguments):
        stream.seek(0)
        stream.truncate()
        server.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {
            "name": "upms_" + name, "arguments": arguments}})
        return [part["text"] for part in json.loads(stream.getvalue())["result"]["content"]]


class MixedQuery(SearchCase):
    """Alone in its class: it counts every record of its scope, so no other test may add one."""

    def test_W23_mixed_query_generates_both_analyses_and_matches_within_one_span(self):
        """W-23 with Amendment 6 point 4 (D-216): the real splitter and analyzer, D4 §§8.3, 9.1, 10.3."""
        records = {text: self.capture_text(text) for text in ("部署", "deployment", "部署 deployment", "检查部署情况")}
        chinese, english, mixed, sentence = records.values()
        # The splitter cannot tell the script of 部署 alone: both scripts write it so. It says `zh`, not
        # zh-Hans. The owner's own correction (D4 §12.3) makes these two spans the zh-Hans of the case.
        for revision in (chinese, mixed):
            self.assertIsNone(self.mutate("correct", revision, conn=self.owner, request_id=new_id(),
                                          language_tag={"span": 0, "tag": "zh-Hans"})["error"])
        self.build()
        self.build(tier="A")
        spans = self.sql("SELECT revision_id, CASE language WHEN 'zh' THEN language || '-' || script ELSE language END,"
                         " byte_start, byte_end FROM canonical.span"
                         " WHERE revision_id = ANY(%s) ORDER BY revision_id, span_no", (list(records.values()),))
        self.assertEqual({revision: [row[1:] for row in spans if row[0] == revision] for revision in records.values()},
                         {chinese: [("zh-Hans", 0, 6)], english: [("en", 0, 10)],
                          mixed: [("zh-Hans", 0, 7), ("en", 7, 17)], sentence: [("zh-Hans", 0, 18)]})
        everything = set(records.values())

        def ask(**query):
            plans, compile_plan = [], lexical.compile_plan

            def observe(*args, **options):
                plans.append(compile_plan(*args, **options))
                return plans[-1]

            with patch.object(lexical, "compile_plan", observe):
                envelope, result, _ = self.search(**query)
            # Indexed, eligible and not cut.
            self.assertEqual(envelope["status"], "complete")
            execution = result["coverage"]["execution"]
            self.assertEqual((execution["skipped"], execution["events"]), ([], []))
            self.assertEqual((execution["population"]["value"], execution["evaluated"]["value"]), (5, 5))
            self.assertEqual(result["coverage"]["processing"]["unprocessed"]["indexing"]["total"], 0)
            # Similarity has its own group: a proposal is never counted as an exact match.
            exact = set(result["groups"]["exact"])
            self.assertEqual(execution["total"]["value"], len(exact))
            proposed = {ref.split(":")[0] for ref in result["groups"]["similarity_only"]}
            self.assertEqual(proposed | exact, everything)
            self.assertFalse(proposed & exact - {mixed})
            return exact, result, plans

        def analyses(plan):
            """The analyses of each word: (stream, tokens at each position)."""
            atoms = plan.root.operands if isinstance(plan.root, lexical.Formula) else (plan.root,)
            return [{(path.stream, path.positions) for path in atom.paths} for atom in atoms]

        # D4 §9.1: a dictionary word and a bigram at one position; a folded form with its stem.
        zh = {("word", (frozenset({"部署"}),)), ("bigram", (frozenset({"部署"}),))}
        en = {("word", (frozenset({"deployment", "deploy"}),))}
        for query, words in (("部署 deployment", (zh, en)), ("deployment 部署", (en, zh))):
            with self.subTest(query=query):
                exact, result, plans = ask(query_text=query)
                self.assertIn({"group": "lexical", "member": "query_text"}, result["plan"]["routes"])
                self.assertTrue(plans)
                for plan in plans:
                    generated = analyses(plan)
                    self.assertEqual(len(generated), 2)
                    for expected, found in zip(words, generated):
                        self.assertLessEqual(expected, found, "a language of the query was not analyzed")
                self.assertEqual(exact, set(), "words of one text matched across spans")
        for query, alternative in (("部署", "deployment"), ("deployment", "部署")):
            with self.subTest(query=query, alternative=alternative):
                self.assertEqual(ask(query_text=query, alternatives=[alternative])[0], everything)
        self.assertEqual(ask(query_text="部署")[0], {chinese, mixed, sentence})
        self.assertEqual(ask(query_text="deployment")[0], {english, mixed})


class UntoldScriptCase(SearchCase):
    """W-46 with Amendment 10, question 3 (D-221): D4 §§9.1, 9.5; D2 §3 item 1. The tags are those of the real
    splitter; the explicit ones are the owner's corrections. Each test is alone in its class, as in ``MixedQuery``."""

    def notes(self):
        self.shared = self.capture_text("工作部署已完成")
        self.simplified, self.traditional = self.capture_text("部署"), self.capture_text("部署")
        self.run = self.capture_text("環境變數設定於中文字典")
        self.issue = self.capture_text("The deployment waits for BUG-4242.")
        for revision, tag in ((self.simplified, "zh-Hans"), (self.traditional, "zh-Hant"), (self.run, "zh-Hant")):
            self.assertIsNone(self.mutate("correct", revision, conn=self.owner, request_id=new_id(),
                                          language_tag={"span": 0, "tag": tag})["error"])
        self.refs = {(r, 0) for r in (self.shared, self.simplified, self.traditional, self.run, self.issue)}

    def ask(self, text, language=None, script=None):
        """The answer of the exact route for ``text``, with the splitter's tag unless one is given."""
        if language is None:
            tag, = lang.tag(text)
            self.assertEqual((tag.language, tag.script), ("zh", "Hani"))
            language, script = tag.language, tag.script
        snap = self.snap(self.refs)
        return self.jobs.evaluate(snap, snap.compile(lexical.Term(text), language, script))

    def lanes(self, term, version=None):
        """The postings of ``term`` in E1: the streams for each span."""
        found = {}
        snap = self.snap()
        for segment in snap.segments:
            key = self.jobs.index_key(snap.conn, self.scope, segment.key_version).use(self.jobs.clock)
            body, = snap.conn.execute("SELECT postings FROM serving.e1_body WHERE segment_id = %s",
                                      (segment.identity,)).fetchone()
            keyed = analyzer.keyed_term(key, term, version=version or segment.version).hex()
            for revision, number, lanes in index.decode(self.tenant, segment, index.POSTINGS, key, body).get(keyed, ()):
                found[revision, number] = {lane[0] for lane in lanes}
        return found

    def versions(self, state="published"):
        return set(self.sql("SELECT tier, coalesce(analyzer_version, extractor_version) FROM canonical.segment"
                            " WHERE tenant_id = %s AND scope_id = %s AND state = %s AND tier <> 'A'",
                            (self.tenant, self.scope, state)))


class UntoldScript(UntoldScriptCase):
    def test_W46_shared_characters_use_the_Chinese_rule_and_the_fallback(self):
        self.notes()
        self.build()
        tags = self.sql("SELECT revision_id, span_no, language, script FROM canonical.span WHERE revision_id = ANY(%s)",
                        ([ref for ref, _ in self.refs],))
        self.assertEqual({row[0]: row[2:] for row in tags}, {
            self.shared: ("zh", "Hani"), self.simplified: ("zh-Hans", "Hani"), self.traditional: ("zh-Hant", "Hani"),
            self.run: ("zh-Hant", "Hant"), self.issue: ("en", "Latn")})
        shared, simplified, traditional, run = (
            (r, 0) for r in (self.shared, self.simplified, self.traditional, self.run))
        self.assertEqual(self.lanes("部署"), {shared: {"word", "bigram"}, simplified: {"word", "bigram"}})
        self.assertEqual(self.lanes("中文字"), {run: {"trigram"}})

        # Two characters: postings of words and pairs alone, at the exact bytes of the original.
        out = self.ask("部署")
        self.assertEqual(out.matches, {shared: ((6, 12),), simplified: ((0, 6),)})
        self.assertEqual({ref: out.unevaluated_spans.get(ref) for ref in (traditional, run)},
                         dict.fromkeys((traditional, run), "atom_not_representable"))
        self.assertFalse(out.absence)
        self.assertEqual(set(out.degraded), {traditional, run})
        checked = self.jobs.verify_against_reference(self.snap(self.refs), lexical.Term("部署"), "zh", "Hani")
        self.assertEqual({ref: set(hits) for ref, hits in checked.expected.items()},
                         {shared: {(6, 12)}, simplified: {(0, 6)}})

        # Three characters reach the traditional note too, by the fallback alone.
        self.assertEqual(self.ask("中文字").matches, {run: ((21, 30),)})
        checked = self.jobs.verify_against_reference(self.snap(self.refs), lexical.Term("中文字"), "zh", "Hani")
        self.assertEqual((checked.outcome, set(checked.expected)), ("agreement", {run}))
        self.assertEqual(self.ask("中文字", "zh-Hans").matches, {})

        # The search says the same: it analyzes each query under every rule.
        _, result, _ = self.search(query_text="部署", detail="full")
        self.assertEqual(set(result["groups"]["exact"]), {self.shared, self.simplified})
        self.assertEqual([(part["part"], part["reason"], part["spans"])
                          for part in result["coverage"]["execution"]["skipped"] if part["route"] == "query_text"],
                         [(part, "atom_not_representable", 2) for part in ("E1 segment", "spans")])
        _, result, _ = self.search(query_text="中文字", detail="full")
        self.assertEqual(set(result["groups"]["exact"]), {self.run})


class RulesOfASearch(UntoldScriptCase):
    """W-57 (Amendment 12, D-224; D4 §9.1): a search uses every rule, not only that of its own tag."""

    def notes(self):
        self.english, self.simplified, self.korean = map(self.capture_text, ("部署", "部署", "部署完成"))
        for revision, tag in ((self.english, "en"), (self.simplified, "zh-Hans"), (self.korean, "ko")):
            self.assertIsNone(self.mutate("correct", revision, conn=self.owner, request_id=new_id(),
                                          language_tag={"span": 0, "tag": tag})["error"])
        self.refs = {(r, 0) for r in (self.english, self.simplified, self.korean)}

    def test_W57_a_search_finds_what_only_the_rule_of_another_tag_matches(self):
        self.notes()
        self.build()
        self.assertEqual(dict(self.sql("SELECT revision_id, language FROM canonical.span WHERE revision_id = ANY(%s)",
                                       ([ref for ref, _ in self.refs],))),
                         {self.english: "en", self.simplified: "zh-Hans", self.korean: "ko"})
        # (query, what it finds at which bytes, what the rule of the query's own tag finds)
        for query, found, own in (
                ("部署", {self.english: ((0, 6),), self.simplified: ((0, 6),)}, {self.simplified}),
                ("部署完成", {self.korean: ((0, 12),)}, {self.korean})):     # by the fallback of W-46
            with self.subTest(query=query):
                self.assertEqual({ref for ref, _ in self.ask(query).matches}, own)      # the splitter's own tag: zh, Hani
                self.assertEqual({ref: hits for (ref, _), hits in self.ask(query, "und").matches.items()}, found)
                _, result, _ = self.search(query_text=query, detail="full")
                self.assertEqual(set(result["groups"]["exact"]), set(found))
                # F-B61-10: what the search itself says of each note, and where. Each note is its match, whole.
                told = {item["revision_ref"]: (item["selected_span"], [
                    {k: fact[k] for k in ("route", "representation", "match", "span")}
                    for fact in item["exact_facts"]["route_matches"] if fact["route"] != "similarity"])
                        for item in result["items"] if item["revision_ref"] in result["groups"]["exact"]}
                self.assertEqual(told, {ref: ({"span": [ref, 0], "bytes": list(hit)}, [
                    {"route": "lexical", "representation": "original", "match": "matched", "span": [ref, 0]}])
                                        for ref, (hit,) in found.items()})


FRAGMENT_NOTE = ("Some Chinese fragments can be missed. Try two or more consecutive Chinese characters within one "
                 "passage, or three or more for text marked as traditional Chinese.")


class FragmentCase(SearchCase):
    """W-56 and the search part of W-58 (Amendments 12 and 13; D-224, D-225). A query names the notes that are its
    population, so that each fixture stands alone."""

    def corrected(self, revision, tag="zh", span=0):
        self.assertIsNone(self.mutate("correct", revision, conn=self.owner, request_id=new_id(),
                                      language_tag={"span": span, "tag": tag})["error"])
        return revision

    def only(self, *revisions):
        population = search._population
        return patch.object(search, "_population", lambda *args: tuple(
            span for span in population(*args) if span.revision in revisions))

    def ask(self, formula, *revisions):
        """(hits, whether absence is stated, reasons, total) of the served answer."""
        with self.only(*revisions):
            envelope, result, text = self.search(self.session(), query_text="synthetic", routes={"lexical": formula})
        self.assertIsNotNone(result, envelope)
        coverage = result["coverage"]
        noted = coverage["processing"].get("fragment_note")
        self.assertIn(noted, (None, FRAGMENT_NOTE))
        self.assertEqual(text.count(FRAGMENT_NOTE), int(noted is not None))
        self.assertEqual("Some Chinese fragments can be missed." in text, noted is not None)
        self.assertEqual(result["absence"] is not None, search.ABSENCE in text)
        rows = [row for row in coverage["execution"]["skipped"] if row["route"] == "formula"]
        fragments = [row for row in rows if row["reason"] != borders.REASON]
        self.assertEqual("atom_not_representable" in text, bool(fragments))
        reasons = {(row["reason"], row["spans"]) for row in rows}
        self.assertEqual(noted is not None, bool(fragments), "the hint and the reason belong together")
        return set(result["groups"]["exact"]), result["absence"] is not None, reasons, coverage["execution"]["total"]["status"]

    def assert_open(self, formula, revision):
        self.assertEqual(self.ask(formula, revision), (set(), False, {("atom_not_representable", 1)}, "unknown"), formula)

    def assert_absent(self, formula, revision):
        self.assertEqual(self.ask(formula, revision), (set(), True, set(), "exact"), formula)

    def assert_hit(self, formula, revision, *ranges):
        self.assertEqual(self.ask(formula, revision), ({revision}, False, set(), "exact"), formula)
        self.assertEqual(self.agree(formula, {(revision, 0)}).matches, {(revision, 0): ranges})

    def agree(self, formula, refs):
        """The exact route and the reference agree on the hits and on what stays open."""
        predicate, unknown = search.parse_formula(formula), set()
        snap = self.snap(refs)
        out = self.jobs.evaluate(snap, snap.compile(predicate, "und"))
        expected = index_reference.match(predicate, "und", snap.spans, lambda span: self.jobs.read(snap.conn, span),
                                         unknown=unknown)
        self.assertEqual((out.matches, set(out.unevaluated_spans)), (expected, unknown), formula)
        self.assertEqual(out.evaluated, refs - unknown, formula)
        self.assertFalse(out.pruning_incident)
        return out


class ChineseFragments(FragmentCase):
    def test_p46_context_shows_the_fragment_hint_with_the_skipped_reason(self):
        from .test_session_capture import NONE, fields

        revision = self.corrected(self.capture_text("完成，然后部署"), "zh-Hans")
        self.build()
        conn = self.session()
        for objective, missing in (("部", True), ("部署", False)):
            task = new_id()
            self.assertIsNone(self.checkpoint({**fields(task), "objective": objective}, conn,
                                              declarations=NONE)["error"])
            with self.only(revision), patch.object(overview, "time", SCAN_CLOCK):
                out = self.send(conn, "get_context", task_ref=task, detail="index")
            self.assertIsNone(self.envelope(out)["error"])
            coverage = json.loads(out["result"])["retrieval"]["coverage"]
            reasons = {row["reason"] for row in coverage["skipped"]}
            self.assertEqual("atom_not_representable" in reasons, missing)
            self.assertEqual("atom_not_representable" in out["content"], missing)
            self.assertEqual(coverage.get("fragment_note"), FRAGMENT_NOTE if missing else None)
            self.assertEqual(FRAGMENT_NOTE in out["content"], missing)

    def test_W56_a_fragment_that_the_Chinese_rule_can_miss_is_not_reported_as_absent(self):
        text = "完成，然后部署"
        self.capture_text("The deployment is complete.")
        self.build()                                               # what follows is in the delta
        told, untold = self.corrected(self.capture_text(text), "zh-Hans"), self.capture_text(text)
        other = self.capture_text("回滚已完成")
        self.assertEqual(self.sql("SELECT revision_id, language, byte_start, byte_end FROM canonical.span"
                                  " WHERE revision_id = ANY(%s) ORDER BY language", ([told, untold],)),
                         [(untold, "zh", 0, 21), (told, "zh-Hans", 0, 21)])
        everything = {(told, 0), (untold, 0), (other, 0)}
        formulas = [negation + atom for atom in ("然后部署", '"部署。"', "成，然后", "成，", "部", "回滚", "部abc", "2026部署")
                    for negation in ("", "NOT ")]
        formulas += ["回滚 AND 部", "回滚 OR 部", "NOT (回滚 AND 部)", "NOT (回滚 OR 部)", "(回滚 OR 部) AND 然后", "完成 AND NOT 部",
                     "abc AND 部", "abc OR 部", "(完成 AND NOT 部) OR 然后部署", "(完成 OR NOT 部) AND 然后部署"]
        for formula in formulas:
            self.assertEqual(self.agree(formula, everything).delta.spans, 3)
        self.build()
        self.build(tier="A")
        for formula in formulas:
            self.agree(formula, everything)
        late = self.capture_text(text)
        for formula in formulas:
            self.agree(formula, everything | {(late, 0)})          # one span in the delta
        skipped = self.agree("部", everything)
        self.assertEqual((len(skipped.pruned_segments), set(skipped.unevaluated_spans)), (1, everything))
        self.assertEqual({(part.status, part.reason) for part in skipped.segments.values()},
                         {("unevaluated", "atom_not_representable")})
        self.build()
        self.build(tier="E2")

        for revision in (told, untold):
            with self.subTest(revision=revision, told=revision == told):
                self.assert_hit("然后部署", revision, (9, 21))
                self.assert_hit('"部署。"', revision, (15, 21))
                for atom in ("成，然后", "成，", "部"):
                    self.assert_open(atom, revision)
                    self.assert_open("NOT " + atom, revision)
                self.assert_absent("回滚", revision)
                self.assert_hit("NOT 回滚", revision, (0, 21))
                # The other part of the formula decides: the fragment cannot change the answer.
                self.assert_absent("回滚 AND 部", revision)
                self.assert_absent("issue:#4242 AND 部", revision)
                # Only the part that is certain confirms its bytes (D2 §10.5; F-B40-05).
                self.assert_hit("(完成 AND NOT 部) OR 然后部署", revision, (9, 21))
                hits, absent, reasons, total = self.ask("回滚 OR 部", revision, other)
                self.assertEqual((hits, absent, reasons, total),
                                 ({other}, False, {("atom_not_representable", 1)}, "unknown"))


class OuterUnderscore(FragmentCase):
    def test_W56_an_underscore_at_the_end_of_a_Chinese_fragment_hides_no_text(self):
        """The underscore is punctuation (D4 §9.1) that the analyzer keeps as a word."""
        cases = {"变量_数据库 已改名": '"_数据"', "把用户名_id改成空": '"户名_"', "请检查 变量__名 的值": '"变量_"',
                 "请检查 id_用户 的值": '"_用户"', "请检查 id＿用户 的值": '"_用户"'}
        self.capture_text("The deployment is complete.")
        for tier in ("E1", "E2", "A"):
            self.build(tier=tier)                       # what follows is in the delta
        notes = {text: self.corrected(self.capture_text(text), "zh-Hans") for text in cases}
        plain = self.corrected(self.capture_text("用户名称 2026 已经改名"), "zh-Hans")
        self.assertEqual(self.sql("SELECT language FROM canonical.span WHERE revision_id = %s", (plain,)), [("zh-Hans",)])
        whole = set()
        for place in ("delta", "segment"):
            for text, atom in cases.items():
                with self.subTest(place, text=text):
                    self.assertIn(atom.strip('"'), text.replace("＿", "_"))
                    (spans,), = self.sql("SELECT count(*) FROM canonical.span WHERE revision_id = %s", (notes[text],))
                    # In the delta a border stays possible, and leaves the span without a hit unknown (D4 §9.1, W-110).
                    self.assertEqual(self.ask(atom, notes[text]), ({notes[text]}, False, set(), "exact")
                                     if spans == 1 or place == "segment" else
                                     ({notes[text]}, False, {(borders.REASON, spans - 1)}, "unknown"))
                    if spans == 1:
                        whole.add(text)                 # in a text of two spans the other one lacks the fragment
                        self.assert_absent("NOT " + atom, notes[text])
                    self.agree(atom, {(notes[text], 0), (plain, 0)})
            self.assert_absent('"_回滚"', plain)
            self.assertGreaterEqual(whole, {"变量_数据库 已改名", "请检查 变量__名 的值"})
            self.assert_absent('"2026_"', plain)        # an atom without Han is asked as it is written
            for tier in ("E1", "E2", "A"):
                self.build(tier=tier)


class HiddenFragments(FragmentCase):
    def test_W56_W58_a_hidden_note_adds_no_reason_count_or_hint(self):
        def answer(formula):
            _, result, text = self.search(query_text="synthetic", routes={"lexical": formula}, detail="full")
            execution = result["coverage"]["execution"]
            self.assertNotIn("fragment_note", result["coverage"]["processing"])
            self.assertNotIn(FRAGMENT_NOTE, text)
            lines = [line for line in text.splitlines() if not line.startswith("[search plan ")]
            return execution, result["groups"], result["absence"], lines

        def hidden(text, script="Zyyy"):
            revision = self.corrected(self.put(text, ((text, "und", script),)))
            self.embargo(revision)
            return revision

        self.capture_text("The deployment is complete.")
        self.build()
        self.build(tier="A")
        formulas = ("部", "NOT 部", "部署", "NOT 部署", "回滚 OR 部")
        before = {formula: answer(formula) for formula in formulas}
        self.assertEqual(before["部"][2], search.ABSENCE)
        notes = [hidden("完成，然后部署"), hidden("後續部署")]
        self.assertEqual(self.sql("SELECT script FROM canonical.span WHERE revision_id = ANY(%s) ORDER BY script", (notes,)),
                         [("Hani",), ("Hant",)])
        self.build()
        self.build(tier="A")
        for formula in formulas:
            self.assertEqual(answer(formula), before[formula], formula)
        # For the owner, who may read them, both are there.
        snap = self.snap({(revision, 0) for revision in notes})
        out = self.jobs.evaluate(snap, snap.compile(lexical.Term("部"), "und"))
        self.assertEqual(set(out.unevaluated_spans), {(revision, 0) for revision in notes})


class FragmentsAfterCorrection(FragmentCase):
    def test_W58_a_search_follows_the_script_of_the_correction(self):
        def note(text, script="Zyyy"):
            return self.corrected(self.put(text, ((text, "und", script),)))

        shared, simplified, traditional, kept = note("部署"), note("网络部署"), note("後續部署"), note("部署", "Hant")
        mixed = {"Hani": note("完成，然后部署"), "Hans": note("完成，这样部署")}
        rolled = note("回滾計劃")
        uncorrected = self.put("後續部署", (("後續部署", "zh", "Hant"),))
        everything = {(revision, 0) for revision in (shared, simplified, traditional, kept, rolled, *mixed.values())}
        scripts = dict(self.sql("SELECT revision_id, script FROM canonical.span WHERE language = 'zh'"))
        self.assertEqual([scripts[r] for r in (shared, simplified, traditional, kept, rolled, *mixed.values())],
                         ["Hani", "Hans", "Hant", "Hant", "Hant", "Hani", "Hans"])
        segment = self.build().identity
        self.build(tier="A")
        self.assert_hit("部署", shared, (0, 6))
        self.assert_hit("部署", simplified, (6, 12))
        self.assertEqual([lang.chinese_script(text) for text in ("络部署", "續部署", "络續部署")], ["Hans", "Hant", "Hani"])
        for script, revision in mixed.items():
            for atom in ("成，", "部", {"Hani": "成，然后", "Hans": "成，这样"}[script]):
                with self.subTest(script=script, atom=atom):
                    self.assert_open(atom, revision)
                    self.assert_open("NOT " + atom, revision)
        for revision in (traditional, kept):
            for atom in ("部署", '" 部署 "', '"。部署，"', '"部署。"'):
                with self.subTest(script="Hant", atom=atom):
                    self.assert_open(atom, revision)
                    self.assert_open("NOT " + atom, revision)
        self.assert_hit("續部署", traditional, (3, 12))
        self.assert_absent("回滾計", traditional)
        self.assert_hit("NOT 回滾計", traditional, (0, 12))
        self.assert_absent("回滾計 AND 部署", traditional)
        self.assertEqual(self.ask("回滾計 OR 部署", traditional, rolled),
                         ({rolled}, False, {("atom_not_representable", 1)}, "unknown"))
        for formula in ("部署", "NOT 部署", '"部署。"', "回滾計", "NOT 回滾計", "回滾計 AND 部署", "回滾計 OR 部署", "部", "成，",
                        "NOT 部", "續部署 AND NOT 部署"):
            self.agree(formula, everything)
        # The postings alone skip them: no text is read, only that of the confirmed hit.
        read, hidden = self.jobs.read, {(traditional, 0), (kept, 0)}

        def only_the_hit(conn, span):
            self.assertEqual(span.ref, (rolled, 0), "a skipped span was read")
            return read(conn, span)

        for formula, refs in (('"部署。"', hidden), ("部署", hidden), ("部署 OR 回滾計", hidden | {(rolled, 0)})):
            snap = self.snap(refs)
            with self.subTest(skipped=formula), patch.object(self.jobs, "read", side_effect=only_the_hit):
                skipped = self.jobs.evaluate(snap, snap.compile(search.parse_formula(formula), "und"))
            self.assertEqual(set(skipped.unevaluated_spans), hidden)
            self.assertEqual(set(skipped.matches), refs - hidden)
            self.assertEqual(skipped.segments[segment].reason, "atom_not_representable")
            self.assertEqual(skipped.pruned_segments, set())        # "部署" is in the dictionary: the postings decide
        snap = self.snap(hidden)                                                # NOT reads the text: still open
        negated = self.jobs.evaluate(snap, snap.compile(search.parse_formula("NOT 部署"), "und"))
        self.assertEqual((negated.matches, set(negated.unevaluated_spans)), ({}, hidden))
        self.assertEqual(self.ask("部署"), (set(), True, set(), "exact"))       # nothing to search: absence stands
        # D4 §12.3 gives this rule to corrected spans. The note as captured keeps the rule it had.
        snap = self.snap({(uncorrected, 0)})
        out = self.jobs.evaluate(snap, snap.compile(lexical.Term("部署"), "und"))
        self.assertEqual((out.matches, out.unevaluated_spans, out.fragment_spans),
                         ({}, {(uncorrected, 0): "atom_not_representable"}, frozenset()))

    def test_W58_an_atom_between_outer_marks_gets_the_same_answer(self):
        """Amendment 13, Text 4 (F-B40-06): the fallback finds the atom without its outer punctuation and spaces."""
        text = "新的回滾計畫，ABC，カタカナ"
        self.capture_text("The deployment is complete.")
        self.build()                                               # what follows is in the delta first
        revision = self.corrected(self.put(text, ((text, "zh", "Hant"),)))
        detected = self.put(text, ((text, "zh", "Hant"),))
        asked = {"回滾計": ((6, 15),), "回滾計畫": ((6, 18),), "後續部": (), "回滾": None, "ABC": ((21, 24),),
                 "カタカ": ((27, 36),), "カ": None, "ナイフ": ()}
        for built in (False, True):
            if built:
                self.build()
            snap, whole = self.snap({(revision, 0), (detected, 0)}), ((0, len(text.encode())),)
            read = {span.ref: self.jobs.read(snap.conn, span) for span in snap.spans}

            def answer(predicate):
                out, unknown = self.jobs.evaluate(snap, snap.compile(predicate, "und")), set()
                expected = index_reference.match(predicate, "und", snap.spans, lambda span: read[span.ref], unknown=unknown)
                self.assertEqual((out.matches, set(out.unevaluated_spans)), (expected, unknown))
                return out.matches, unknown

            for atom, hits in asked.items():
                for form in ("{}", "。{}。", " {} ", "（{}），"):
                    with self.subTest(built=built, asked=form.format(atom)):
                        term = lexical.Phrase(form.format(atom))
                        matches, unknown = answer(term)
                        self.assertEqual(matches.get((revision, 0)), hits or None)
                        self.assertEqual((revision, 0) in unknown, hits is None)
                        matches, unknown = answer(lexical.Not(term))
                        self.assertEqual(matches.get((revision, 0)), whole if hits == () else None)
                        self.assertEqual((revision, 0) in unknown, hits is None)
            matches, _ = answer(lexical.Phrase("。回滾計。"))
            self.assertNotIn((detected, 0), matches)                # nobody corrected it: it keeps the rule it had
            answer(lexical.Phrase("。。。"))                          # nothing but marks: they stay
        self.assert_hit('"。回滾計。"', revision, (6, 15))
        self.assert_absent('NOT "。回滾計。"', revision)

    def test_W58_a_job_from_before_the_correction_leaves_no_old_postings(self):
        self.put("synthetic")
        self.build()
        revision = self.put("後續部署", (("後續部署", "und", "Zyyy"),))
        with self.assertRaises(UpmsError) as refused:               # the job has the old label and generation
            self.build(APPEND, before_publish=lambda segment: self.corrected(revision))
        self.assertEqual(refused.exception.to_dict(), {"error": "revision_conflict", "reason": "e1_barrier"})
        self.assertEqual(self.sql("SELECT language, script, analysis_generation FROM canonical.span WHERE revision_id = %s",
                                  (revision,)), [("zh", "Hant", 1)])
        for waiting in (1, 0):
            found = self.agree("續部署", {(revision, 0)})
            self.assertEqual((found.matches, found.delta.spans if found.delta else 0), ({(revision, 0): ((3, 12),)}, waiting))
            self.assertEqual(set(self.agree("部署", {(revision, 0)}).unevaluated_spans), {(revision, 0)})
            if waiting:
                self.build(APPEND)

    def test_W58_a_copy_without_the_mark_follows_the_correction_of_its_origin(self):
        """D4 §12.3 (F-B40-04): redactions of an older version, also in an archive, kept no mark. What survives of the
        origins tells it, whether or not their spans are still there."""
        text = "後續部署；內部網址；其他內容"
        cut = lambda source, start, end: self.applied("redact", source, conn=self.owner, remove_spans=[
            {"byte_start": start, "byte_end": end}])["revision_id"]
        corrected = self.corrected(self.put(text, ((text, "und", "Zyyy"),)))
        detected = self.corrected(self.put("synthetic" + text, (("synthetic", "en", "Latn"), (text, "zh", "Hant"))), "fr")
        copy = cut(corrected, 30, 42)
        again, untouched = cut(copy, 15, 30), cut(detected, 24, 39)    # there, only another span was corrected
        self.sql("UPDATE canonical.span SET language_corrected = false WHERE revision_id = ANY(%s)",
                 ([copy, again, untouched],))
        self.build()
        self.build(tier="A")
        for gone in (None, copy, corrected):
            if gone is not None:                    # as after its deletion
                self.sql("DELETE FROM canonical.span WHERE revision_id = %s", (gone,))
            with self.subTest(gone=gone):
                self.assert_open("部署", again)
                self.assert_open("NOT 部署", again)
                self.assert_hit("續部署", again, (3, 12))
                kept = [span.corrected for span in self.snap().spans if span.revision == untouched and span.script == "Hant"]
                self.assertEqual(set(kept), {False})

    def test_W58_a_rendering_of_a_corrected_text_is_compared_by_its_rule(self):
        """The rendering adds the marks of the query. The words are its source's, which was corrected: no new hit."""
        text = "新的回滾計畫"
        revision = self.corrected(self.put(text, ((text, "zh", "Hant"),)))
        rendered = self.envelope(self.ok(self.mcp, "add_rendering", request_id=new_id(), of_revision=revision, of_span=0,
                                         declarations=[{"kind": "none"}], edits=[
                                             {"insert_at": at, "text": "。", "basis": "punctuation", "link_ref": revision}
                                             for at in (6, 15)]))["result"]["revision_id"]
        self.build()
        found = self.jobs.verify_against_reference(self.snap({(revision, 0), (rendered, 0)}), lexical.Phrase("。回滾計。"), "und")
        self.assertEqual((found.outcome, found.execution.matches), ("agreement", {(revision, 0): ((6, 15),)}))
        self.assertEqual(found.execution.satisfied, {(revision, 0), (rendered, 0)})

    def test_W58_a_redacted_copy_keeps_the_rule_of_the_correction(self):
        """F-GP43-04: the copy keeps the owner's tag and script, so also what the search may say about it."""
        text = "後續部署；內部網址"
        self.capture_text("The deployment is complete.")
        self.build()                                               # what follows is in the delta first
        corrected = self.corrected(self.put(text, ((text, "und", "Zyyy"),)))
        detected = self.put(text, ((text, "zh", "Hant"),))
        copies = [self.applied("redact", source, conn=self.owner, remove_spans=[{"byte_start": 12, "byte_end": 27}])
                  ["revision_id"] for source in (corrected, detected)]
        self.assertEqual([self.sql("SELECT language, script, language_corrected FROM canonical.span WHERE revision_id = %s",
                                   (copy,)) for copy in copies], [[("zh", "Hant", True)], [("zh", "Hant", False)]])
        copy = copies[0]
        for built in (False, True):
            if built:
                self.build()
                self.build(tier="A")
            for atom in ("部署", '"部署。"', '" 部署 "'):
                with self.subTest(built=built, atom=atom):
                    self.assert_open(atom, copy)
                    self.assert_open("NOT " + atom, copy)
            self.assert_hit("續部署", copy, (3, 12))
        self.assert_absent("內部網", copy)

    def test_W58_lost_bytes_are_reported_beside_an_open_fragment(self):
        lost, there = (self.corrected(self.put("後續部署", (("後續部署", "und", "Zyyy"),))) for _ in range(2))
        self.build()
        self.build(tier="A")
        self.assertTrue(self.inst.store.remove(lost))
        self.inst.committer.key_cache.drop_subject(lost)
        with self.only(lost, there):
            _, result, text = self.search(query_text="synthetic", routes={"lexical": "NOT 部署"}, detail="full")
        rows = {(row["part"], row["reason"], row["spans"]) for row in result["coverage"]["execution"]["skipped"]
                if row["route"] == "formula"}
        self.assertEqual(rows, {("E1 segment", "canonical_or_key_unavailable", 2), ("spans", "atom_not_representable", 1)})
        self.assertGreaterEqual(result["coverage"]["availability"]["unavailable_parts"]["value"], 1)
        self.assertIn(FRAGMENT_NOTE, text)


class IndexOfAnotherAnalyzer(UntoldScriptCase):
    def test_W46_an_index_of_another_analyzer_is_never_read(self):
        self.notes()
        new, rule = analyzer.VERSION, analyzer.rule

        def old_rule(language, script=None):
            return "fallback" if (language, script) == ("zh", "Hani") else rule(language, script)

        def structural():
            return e2.lookup(self.snap(self.refs), eq.Structural("issue", "BUG-4242"), self.jobs)

        def unread():
            return patch.object(index, "decode", side_effect=AssertionError("an index of another analyzer was read"))

        with patch.dict(index_jobs.VERSIONS, {"E1": "1", "E2": "1"}), patch.object(analyzer, "rule", old_rule):
            self.build()
            self.build(tier="E2")
        self.assertEqual(self.versions(), {("E1", "1"), ("E2", "1")})
        self.assertNotIn((self.shared, 0), self.lanes("部署"))
        found = {(self.shared, 0), (self.simplified, 0)}
        with unread():
            out, values = self.ask("部署"), structural()
        self.assertEqual(set(out.matches), found)
        self.assertEqual({part.reason for part in out.segments.values()}, {"atom_not_representable"})
        # Structural values are not read from the text at a query: the note is reported, never as absent.
        self.assertEqual((values.routes, values.evaluated), ({}, set()))
        # Both tiers are due without a request, as a rebuild and nothing else, since an append would add to a set
        # that no plan of the new version uses (D4 §§9.3, 9.5). The very jobs that are due replace the old sets.
        for tier in ("E1", "E2"):
            due = [job for job in self.jobs.schedule(tier=tier) if job["scope"] == self.scope]
            self.assertEqual([job["mode"] for job in due], [REBUILD], tier)
            self.assertIsNotNone(self.builder().run_scheduled(**due[0]), tier)
        self.assertEqual(self.versions(), {("E1", new), ("E2", eq.VERSION)})
        self.assertNotIn("1", {version for _, version in self.versions()})
        self.assertEqual(self.lanes("部署"), dict.fromkeys(found, {"word", "bigram"}))
        self.assertEqual(self.lanes("部署", "1"), {})
        self.assertEqual((set(self.ask("部署").matches), set(structural().routes)), (found, {(self.issue, 0)}))

        # The reverse: a program of the old identity reads the text, not the new index.
        with patch.object(analyzer, "VERSION", "1"), patch.object(analyzer, "rule", old_rule), unread():
            snap = self.snap(self.refs)
            plan = replace(snap.compile(lexical.Term("部署"), "zh-Hans"), version="1")
            self.assertEqual(set(self.jobs.evaluate(snap, plan).matches), {(self.simplified, 0)})
        with patch.object(eq, "VERSION", "1"), unread():
            values = structural()
        self.assertEqual((values.routes, values.evaluated), ({}, set()))


class DerivedCustody(SearchCase):
    def test_T111_tagged_e2_exists_but_does_not_reach_reader_and_note_keeps_writer_tags(self):
        privileged = self.mcp
        ordinary = self.session()
        with patch.dict(authz.TAG_SEMANTICS, {
                "embargo": lambda caller: caller.session_id in (None, privileged.session_id)}):
            target = self.capture_text("The deployment announcement concerns issue #79125.")
            self.embargo(target)
            self.build(tier="E2")
            indexed = e2.lookup(self.snap(), eq.Structural("issue", "#79125"), self.jobs)
            self.assertTrue(any(revision == target for revision, _ in indexed.satisfied))
            self.assertEqual(indexed.parts["delta"].spans, 0)
            args = {"query_text": "#79125", "routes": {"structural": ["issue:#79125"]}, "filters": {"kinds": ["event"]}}
            _, allowed, _ = self.search(privileged, **args)
            self.assertIn(target, allowed["groups"]["exact"])
            hit = next(item for item in allowed["items"] if item["revision_ref"] == target)
            self.assertTrue(any(match["route"] == "structural" for match in hit["exact_facts"]["route_matches"]))
            evidence = self.sql("SELECT input_coverage FROM canonical.input_manifest m"
                                " JOIN canonical.processing p ON p.input_manifest_ref=m.manifest_id"
                                " WHERE p.processing_kind='e2_rule_extraction'"
                                " ORDER BY p.commit_position DESC LIMIT 1")[0][0]
            self.assertNotIn(target, {entry["revision_id"] for entry in evidence.get("excluded", [])})
            note = self.own("An independently attributable author note.", conn=privileged)
            _, denied, rendered = self.search(ordinary, **args)
            self.assertNotIn(target, json.dumps(denied))
            self.assertNotIn(target, rendered)
            self.assertEqual(self.sql("SELECT restriction_tags FROM canonical.record WHERE revision_id=%s",
                                      (note,)), [([],)])
            self.assertIsNone(self.envelope(self.expand(conn=ordinary, revision=note))["error"])

    def test_V9_all_four_live_key_kinds_are_wrapped_and_no_table_holds_raw_keys(self):
        from base64 import b64encode
        from cryptography.exceptions import InvalidTag

        ref = self.capture_text("A publishable event for the live key inventory.")
        self.build()
        self.build(tier="A")
        self.inst.projection.drain_ready(128)
        self.assertEqual(self.sql("SELECT count(*) FROM serving.hub_line WHERE handle=%s", (ref,)), [(1,)])
        rows = self.sql("SELECT key_kind,key_id,key_version,subject_ref,wrapped_key,scope_key_ref"
                        " FROM canonical.key_inventory WHERE tenant_id=%s AND state='live'", (self.tenant,))
        self.assertEqual({row[0] for row in rows}, {"unit_data", "scope_index", "scope_hub", "segment"})
        wrong = self.kms.create_scope_key()
        self.addCleanup(self.kms.destroy_scope_key, wrong)
        markers = set()
        for _, key, version, subject, wrapped, wrapper in rows:
            context = crypto.wrap_context(self.tenant, key, version, subject)
            material = self.kms.unwrap(wrapper, bytes(wrapped), context)
            self.assertEqual(len(material), crypto.KEY_BYTES)
            with self.assertRaises(InvalidTag):
                self.kms.unwrap(wrong, bytes(wrapped), context)
            markers.update((material, material.hex().encode(), b64encode(material)))
        for schema, table in self.sql(
                "SELECT schemaname,tablename FROM pg_tables"
                " WHERE schemaname IN ('canonical','serving','upms_meta')"):
            rows = self.sql(sql.SQL("SELECT to_jsonb(t)::text FROM {}.{} t").format(
                sql.Identifier(schema), sql.Identifier(table)))
            self.assertTrue(all(marker not in raw.encode() for raw, in rows for marker in markers),
                            "raw key material in a persisted relation")

    def test_V15_each_unbound_processor_has_zero_input_while_the_other_runs(self):
        model = self.model_binding.get()
        with patch.object(lang, "tag", wraps=lang.tag) as language, \
                patch.object(model, "passage", wraps=model.passage) as passages:
            self.policy([embedding.PROCESSOR])
            text = "This deployment write can still be embedded."
            response = self.ok(self.owner, "capture_direct", request_id=new_id(), text=text)["result"]
            self.assertEqual(response["language_tags"], "processor_ineligible")
            self.build(tier="A")
            language.assert_not_called()
            self.assertTrue(any(text in call.args[0] for call in passages.call_args_list))
            self.assertEqual(self.sql("SELECT language FROM canonical.span WHERE revision_id=%s",
                                      (response["revision_id"],)), [("und",)])
            language.reset_mock()
            passages.reset_mock()
            self.policy(["upms.lang"])
            second = "The second deployment write has no embedding."
            ref = self.capture_text(second)
            self.assertTrue(any(call.args[0] == second for call in language.call_args_list))
            self.assertEqual(self.jobs.schedule(tier="A"), [])
            self.build()
            _, result, _ = self.search(query_text="The deployment write")
            passages.assert_not_called()
            self.assertFalse(any(locator.revision == ref for locator, _ in self.rows(embedding.SERVED)))
            self.assertTrue(result["coverage"]["processing"]["unprocessed"]["embedding"])
            pending = result["coverage"]["processing"]["unprocessed"]
            self.assertEqual(pending["embedding"]["spans"], [[ref, 0]])
            self.assertEqual(pending["scopes"][0]["reason"], "processor_ineligible")

    def test_T55_similar_decision_keys_are_offered_first_and_then_cued_without_conflict(self):
        """T55 with Amendment 6 point 8 (D-216). If the named pair is missed, the calibration of
        D4 §12.1 is reopened; the pair is not changed."""
        left, right, threshold = "db-choice", "database", 0.85          # the case; D4 §12.1's initial default
        # Only the similarity can join the pair. The other three criteria of D4 §12.1, by hand:
        # the labels are not equal, share no token, and are more than two edits apart, since one edit
        # changes the length and the set of letters by two in all at most.
        self.assertFalse(set(left.split("-")) & {right})
        self.assertGreater(abs(len(left) - len(right)) + len(set(left) ^ set(right)), 2 * 2)
        model = self.model_binding.get()
        score = float(model.query(left) @ model.query(right))
        self.assertGreaterEqual(score, threshold, "T55: the named pair is missed; reopen the calibration")
        self.assertAlmostEqual(score, 0.8856, places=3)                  # recorded with the pinned model
        self.assertEqual(coordination.similarity_criterion(
            left, right, label_score=embedding.Labels(self.model_binding).score), "label_embedding")

        decision = test_coordination.DecisionIntegrity.decision(self, [], status="reported")

        def write(label):
            """The two calls of one decision: what its offer showed before the choice, and its record."""
            args, offer = self.offer(kind="decision", key=label, value=f"A choice under {label}.", decision=decision)
            made = self.write(args, offer, {"new": {"label": label, "language": "en"}})
            self.assertIsNone(made["error"])
            while self.d._embed_labels_once():
                pass
            return {item["revision_id"]: item for item in offer["similar_open_records"]}, made["result"]

        _, first = write(left)
        line = self.line(first["revision_id"])
        self.assertEqual((line["kind"], line["status"], line["possible_duplicate_key"]), ("decision", "open", []))
        offered, second = write(right)
        self.assertIn(first["revision_id"], offered, "the offer did not show the first key before the decision")
        self.assertEqual(offered[first["revision_id"]]["key"]["key_id"], first["key_id"])
        self.assertNotEqual(first["key_id"], second["key_id"])
        for this, other in ((first, second), (second, first)):
            line = self.line(this["revision_id"])
            self.assertIn(other["revision_id"], line["possible_duplicate_key"])
            self.assertEqual(line["conflicts"], [])


class RecoveryOrdering(prior.RoundThreeOrderingFixture):
    def test_V2_node_loss_installs_keys_before_read_and_decrypts_retained_payload(self):
        self.enable()
        revision = self.capture()["result"]["result"]["revision_id"]
        self.wait_standby()
        self.secondary.halt()
        self.lose_primary(lose_local=True)
        self.trace_order()
        self.result(self.front("restore", "--fault-class", "node_loss", "--from", self.secondary.data,
                               "--kms", self.second_kms._path, "--mirror", self.mirror.root,
                               "--replica-log", self.service.endpoint))
        self.assert_trace()
        self.start()
        with self.client() as client:
            rid = client.call("status")["restore_unproven"]["restore_id"]
            self.assertEqual(self.attest(client, rid, "yes")["proof"], "proven")
            self.disable_restored_replica(client)
        self.assert_retained_text(revision)


class RestoreResult(test_restore.RestoreCase):
    def test_V61_unreadable_result_with_no_decision_contains_scope(self):
        scope = self.ids["scope"]
        (revision,), = self.sql("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id=%s",
                               (scope,))
        with patch.object(self.ops, "_decide", side_effect=test_restore.Crash("before_decision")):
            with self.assertRaises(test_restore.Crash):
                self.ops.run(principal=self.owner, request_id=new_id(), operation="permission_revision",
                             args=test_restore.perm_args(scope, revision, "rwcm"))
        position = self.log.head
        prefix = self.log.local.raw()
        # Preserve the undecided source cut through archive publication.
        with patch.object(self.ops, "_resolve_before", return_value=[]):
            archive, = self.writer(prefix_deadline_s=0).run()
        self.assertEqual(archive.state, "current")
        path = self.target["locator"]["path"] + "/" + archive.name
        fresh = self.fresh()
        damaged = []

        def corrupt_loaded_receipt(point):
            if point != "restore.before_log_apply":
                return
            with psycopg.connect(fresh[0], autocommit=True) as conn:
                count = conn.execute(
                    "UPDATE canonical.result_record r SET sealed=decode('00','hex')"
                    " FROM canonical.idempotency i WHERE i.result_ref=r.result_id"
                    " AND i.log_position=%s AND r.sealed IS NOT NULL", (position,)).rowcount
            damaged.append(count)

        with patch.object(self, "fresh", return_value=fresh):
            loaded = self.restore(path, surviving=prefix, in_place=True, hook=corrupt_loaded_receipt)
        self.assertEqual(damaged, [1])
        self.assertIn(position, loaded["unresolved_entries"])
        _, _, log, ops = self.opened(loaded)
        self.assertEqual(ops.contained[scope], position)
        self.assertNotIn(position, log.resolved())


class RetiredNames(BatchFixture):
    adapter = True

    def test_S6_purge_keeps_no_name_or_low_entropy_name_hash(self):
        speaker = "Synthetic speaker Zircon Apricot"
        addressee = "Synthetic addressee Copper Plover"
        body = "A synthetic content marker for the retired frame."
        target = self.turn(role="user", text=body, frame={"speaker": speaker, "addressees": [addressee]})["revision_id"]
        (sealed,), = self.sql("SELECT sealed FROM canonical.context_frame WHERE revision_id=%s", (target,))
        opened = self.open_field(target, "context_frame", sealed)
        self.assertEqual(opened["speaker"], speaker)
        self.assertEqual(opened["addressees"], [addressee])
        self.expand(revision=target, detail="full")
        retained = self.own("A surviving authored record.")
        rendering = self.applied_rendering(retained, link=target)
        self.build()
        self.finish_purge(self.drop([target])["deletion_id"])
        needles = set()
        for value in (speaker, addressee, body):
            raw = value.encode()
            needles.add(raw)
            for hash_value in (hashlib.md5(raw), hashlib.sha1(raw), hashlib.sha256(raw)):
                needles.update((hash_value.digest(), hash_value.hexdigest().encode()))
        for table in ("tombstone", "ancestry_edge", "release", "processing"):
            rows = self.sql(sql.SQL("SELECT to_jsonb(t)::text FROM canonical.{} t WHERE tenant_id=%s").format(
                sql.Identifier(table)), (self.tenant,))
            self.assertTrue(rows)
            self.assertTrue(all(needle not in row.encode() for row, in rows for needle in needles),
                            "retired fixture material in surviving metadata")
        log = self.inst.logged.log
        for raw in [log.local.raw(), *(json.dumps(entry.body).encode() for entry in log.entries())]:
            self.assertFalse(any(needle in raw for needle in needles))
        self.assertFalse(self.sql("SELECT 1 FROM canonical.context_frame WHERE revision_id=%s AND sealed IS NOT NULL",
                                  (target,)))
        (sealed,), = self.sql("SELECT sealed FROM canonical.rendering WHERE revision_id=%s", (rendering,))
        if sealed is not None:
            raw = json.dumps(self.open_field(rendering, "rendering", sealed)).encode()
            self.assertFalse(any(needle in raw for needle in needles))


@unittest.skipUnless(test_restore_assembly.UNIX and test_restore.PG_BIN, "requires a local daemon")
class DaemonFencing(test_restore_assembly.ProcessFixture, unittest.TestCase):
    setUp = test_restore_assembly.ArchiveRestoreCommands.setUp

    def test_a_stop_signal_given_to_another_thread_stops_upmsd_without_a_client(self):
        libc = ctypes.CDLL(None, use_errno=True)
        for number in (signal.SIGINT, signal.SIGTERM):
            with self.subTest(signal=number.name):
                if self.proc is None:
                    self.start()
                pid = self.proc.pid
                others = sorted(int(name) for name in os.listdir(f"/proc/{pid}/task") if int(name) != pid)
                # tgkill has no wrapper in the standard library. A thread may end meanwhile: take the next.
                self.assertTrue(any(libc.syscall(ctypes.c_long(SYS_TGKILL), pid, tid, int(number)) == 0
                                    for tid in others), "no other thread took the signal")
                self.assertEqual(self.proc.wait(20), 0)
                self.assertFalse(os.path.exists(self.product_cfg.socket))
                self.assertIn(b"processing_window partial=True", self.proc.stderr.read())
                self.proc.stderr.close()
                self.proc = None

    def test_T10_second_upmsd_fences_first_process_before_any_commit(self):
        first = self.proc

        def reap():
            if first.poll() is None:
                first.kill()
            first.wait(20)
            first.stderr.close()

        self.addCleanup(reap)
        tenant = self.product_cfg.tenant
        with self.client() as old:
            first.send_signal(signal.SIGSTOP)
            os.waitid(os.P_PID, first.pid, os.WSTOPPED)
            try:
                self.sql_target("UPDATE upms_meta.committer SET lease_expiry='-infinity' WHERE tenant_id=%s RETURNING 1",
                                (tenant,))
                # The endpoint flock would refuse a second daemon in the same runtime
                # directory. Use a distinct endpoint and the same tenant/database.
                second = self.root / "second.toml"
                endpoint = self.root / "second-runtime" / "daemon.sock"
                second.write_text(Path(self.path).read_text().replace(self.product_cfg.socket, str(endpoint)))
                self.path = second
                self.product_cfg = config.load(second)
                self.start()
            finally:
                first.send_signal(signal.SIGCONT)
            self.assertNotEqual(self.proc.pid, first.pid)
            with self.client() as current:
                applied = current.call("config_apply", request_id=new_id(), digest=self.product_cfg.digest)
                self.assertEqual(applied["outcome"], "committed")
                receipt = current.call("capture_direct", request_id=new_id(), text="The successor committed.")
                self.assertEqual(receipt["outcome"], "committed")
            count = self.sql_target("SELECT count(*) FROM canonical.event WHERE tenant_id=%s", (tenant,))
            with self.assertRaises(UpmsError) as fenced:
                old.call("capture_direct", request_id=new_id(), text="The stale owner cannot commit.")
            self.assertEqual(fenced.exception.code, "fenced")
            self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.event WHERE tenant_id=%s",
                                             (tenant,)), count)


class MatchedWorlds(SearchCase):
    """Comparison of what one reader receives in two worlds."""

    def world(self, **args):
        """One search with its own task allowance: (envelope, result, text, the three texts as sent, task)."""
        args.setdefault("task_ref", new_id())
        out = self.send(self.mcp, "search", **args)
        texts = [out["envelope"], out["result"], out["content"]]
        return (*(json.loads(part) for part in texts[:2]), texts[2], texts, args["task_ref"])

    def opened(self, value):
        """What a sealed token says. Its length is that of the fields D4 5.1 gives it, and of nothing else;
        it is checked here and not compared between worlds, because the position counts every event."""
        for kind in ("snapshot", "watermark"):
            try:
                token = tokens.verify(self.inst.server_key, value, kind=kind, tenant=self.tenant,
                                      principal=self.ids["owner"])
            except UpmsError:
                continue
            again = tokens.issue(self.inst.server_key, kind=kind, tenant=self.tenant, principal=token.principal,
                                 scopes=list(token.scopes), position=token.position, now=token.issued_at)
            self.assertIsNone(token.extra)
            self.assertEqual(len(value), len(again))
            return {"kind": kind, "scopes": token.scopes, "position": token.position if kind == "watermark" else None}
        self.fail("a sealed token of an unknown kind")

    def observable(self, answer):
        """Everything the reader sees: the envelope, the result and the text. Only the values that are new in
        every call are replaced: identities by one word, sealed tokens by what they say, and the measured time
        of opening segments (their number stays). The two sizes that count those values are left out here;
        ``assert_sizes`` checks each of them."""
        envelope, result, text = answer[:3]
        plan = result["plan_ref"]
        fresh = {"plan_ref", "query_id", "release_record_ref", "task_ref"}

        def plain(value):
            if isinstance(value, dict):
                return {key: "fresh" if key in fresh and item else "measured" if key == "segment_decryption_ms"
                        else plain(item) for key, item in value.items()}
            if isinstance(value, list):
                return [plain(item) for item in value]
            if isinstance(value, str) and re.fullmatch(r"v[12]\.[A-Za-z0-9_-]+", value):
                return self.opened(value)
            return value

        envelope = {**envelope, "sizes": {key: size for key, size in envelope["sizes"].items()
                                          if key not in ("envelope_ref", "structure_ref")}}
        return plain(envelope), plain(result), text.replace(plan, "fresh")

    def assert_sizes(self, answer, balance):
        """The sizes and the balance are what the reader can compute from the bytes received, so none of
        them can carry anything else. Returns the balance that the task has left."""
        sizes, texts, count = answer[0]["sizes"], answer[3], self.inst.delivery.sizer.count
        self.assertEqual(sizes["envelope_ref"], count(texts[0]))
        # D4 10.10: the memory text is each excerpt, once as it is in the JSON and once as it is in the text,
        # quoted in both; the structure is the rest of the two.
        excerpts = [item[part] for item in answer[1]["items"] for part in ("excerpt", "original_excerpt") if item.get(part)]
        for excerpt in excerpts:
            self.assertIn(json.dumps(excerpt, ensure_ascii=False), answer[2])
        memory = sum(2 * count(json.dumps(excerpt, ensure_ascii=False)) for excerpt in excerpts)
        self.assertEqual((sizes["content_ref"], sizes["structure_ref"]), (memory, sum(map(count, texts[1:])) - memory))
        self.assertEqual(answer[0]["bounds"]["task_remaining"], balance)
        return balance - sizes["content_ref"] - sizes["structure_ref"]

    def key_moved_away(self, key, *, with_records):
        """Give a key another identity, so that its old one names nothing. The registry, the records and the
        position that a search reads stay as they are."""
        with psycopg.connect(self.super_dsn) as conn:
            conn.execute("SET LOCAL session_replication_role = replica")        # a record names its key
            for table, column in (("key_registry_entry", "key_id"), ("coordination", "key_ref"))[:2 if with_records else 1]:
                self.assertGreater(conn.execute(f"UPDATE canonical.{table} SET {column}=%s WHERE {column}=%s",
                                                (new_id(), key)).rowcount, 0)

    def cold_and_warm(self, **query):
        """The answer when no segment is open, which states how many it opened, and the one after it."""
        with patch.object(self.jobs, "segment_cache", SegmentCache(self.jobs.segment_cache.clock)):
            cold, warm = self.world(**query), self.world(**query)
        self.assertGreater(cold[1]["plan"]["timing"]["segments_decrypted_on_demand"], 0)
        self.assertNotIn("timing", warm[1]["plan"])
        return {"cold": cold, "warm": warm}

    def assert_only_echoed(self, answer, words):
        """The submitted words come back once, where the plan repeats what the reader asked for."""
        def places(value, path=()):
            if isinstance(value, (dict, list)):
                for key, item in value.items() if isinstance(value, dict) else enumerate(value):
                    yield from places(key, (*path, key)) if isinstance(key, str) else ()
                    yield from places(item, (*path, key))
            elif isinstance(value, str) and words in value:
                yield path

        self.assertEqual(list(places(answer[1])), [("plan", "unresolved", 0)])
        self.assertNotIn(words, answer[3][0])
        self.assertNotIn(words, answer[2])

    @contextmanager
    def one_evaluation_time(self):
        evaluation, = self.sql("SELECT clock_timestamp()")[0]
        waiting = search._waiting_scope

        def same_time(conn, tenant, scope, spans, version, at, deadline, **kwargs):
            return waiting(conn, tenant, scope, spans, version, evaluation, deadline, **kwargs)

        with patch.object(search, "_waiting_scope", same_time):
            yield


class WithheldKeys(MatchedWorlds):
    """A class of its own: a readable record whose key is withheld stays an unread part of every later search."""

    def test_T148_T167_a_readable_record_with_a_withheld_key_is_only_counted(self):
        """Amendment 4 point 9: no sign of the key or of a match, no absence, and the same with no such key."""
        from upms import coordination

        label = "withheld " + word()
        first = self.create(key=label, value="Readable coordination data.")
        second = self.create(key={"key_id": first["key_id"]}, choice={"reuse": first["key_id"]},
                             value="More readable coordination data.")
        self.put("A captured fixture, so that a search opens a segment.")
        for tier in ("E1", "E2", "A"):
            self.build(tier=tier)
        query = {"query_text": first["key_id"], "consequence_class": "explanation"}
        records = {first["revision_id"], second["revision_id"]}
        with self.one_evaluation_time():
            self.assertEqual(set(self.world(**query)[1]["groups"]["exact"]), records)
            self.embargo(first["key_id"])
            withheld = self.cold_and_warm(**query)
            self.key_moved_away(first["key_id"], with_records=False)
            absent = self.cold_and_warm(**query)
        caller = authz.Caller(self.ids["owner"], self.mcp.session_id)
        with psycopg.connect(self.core_dsn, autocommit=True) as conn:
            # The resolver itself, for the absent key.
            self.assertIsNone(coordination.load_key(conn, self.inst.committer, caller, first["key_id"]))
        for world, state in product(("withheld", "absent"), ("cold", "warm")):
            answer = {"withheld": withheld, "absent": absent}[world][state]
            with self.subTest(world=world, segments=state):
                self.assertEqual(answer[1]["groups"]["exact"], [])
                self.assertIsNone(answer[1]["absence"])
                self.assertEqual([{name: value for name, value in part.items() if value is not None}
                                  for part in answer[1]["coverage"]["execution"]["skipped"]
                                  if part["route"] in ("coordination", "identifier")],
                                 [{"route": "coordination", "part": "coordination records", "records": 2,
                                   "reason": "key_unavailable"}])
                for sign in (label, *records):
                    self.assertNotIn(sign, "".join(answer[3]))
                self.assert_only_echoed(answer, first["key_id"])
                self.assert_sizes(answer, self.inst.delivery.initial_allowance)
        for state in ("cold", "warm"):
            with self.subTest(segments=state):
                self.assertEqual(self.observable(withheld[state]), self.observable(absent[state]))


class DeliveryAndCoverage(MatchedWorlds):
    def test_T10_search_evaluates_failed_outbox_span_in_delta(self):
        self.policy(["upms.lang"])
        self.put("The seed input before the failure.")
        self.build()
        self.build(tier="E2")
        self.inst.index_outbox.drain_ready(128)
        target = self.put("The cobalt aperture inspection is complete.")
        (payload,), = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id=%s", (target,))
        native = lexical.payload

        def fail_worker_read(store, tenant, ref, lease, clock):
            if ref == payload:
                raise UpmsError("payload_unavailable", reason="payload_integrity")
            return native(store, tenant, ref, lease, clock)

        self.put("A later successful input.")
        with patch.object(lexical, "payload", side_effect=fail_worker_read):
            BatchFixture.run_due(self, APPEND)
            BatchFixture.run_due(self, APPEND, tier="E2")
        self.inst.index_outbox.drain_ready(128)
        self.assertTrue(self.sql("SELECT 1 FROM upms_meta.outbox_done d JOIN canonical.outbox o USING (outbox_position)"
                                 " WHERE d.consumer='indexer' AND d.result='failed' AND o.refs @> %s::jsonb",
                                 (json.dumps([target]),)))
        _, result, _ = self.search(query_text="cobalt aperture")
        self.assertIn(target, result["groups"]["exact"])
        self.assertIn([target, 0], result["coverage"]["processing"]["unprocessed"]["indexing"]["spans"])

    def test_T148_T167_fixed_notice_and_injected_resource_residual(self):
        query = "titanium"
        self.create(key="fixture " + query, value="Readable coordination data.")
        prefix = {"query_text": query, "consequence_class": "explanation"}
        none = (None, "embedding_model", 0)
        evaluation, = self.sql("SELECT clock_timestamp()")[0]
        waiting = search._waiting_scope

        def same_time(conn, tenant, scope, spans, version, at, deadline, **kwargs):
            return waiting(conn, tenant, scope, spans, version, evaluation, deadline, **kwargs)

        with patch.object(search, "_query_vector", return_value=none), patch.object(search, "_waiting_scope", same_time):
            observed_start = perf_counter_ns()
            clean, before, _ = self.search(**prefix)
            clean_ns = perf_counter_ns() - observed_start
            private = self.create(key="private " + query, value="Hidden coordination data.")["revision_id"]
            self.embargo(private)
            observed_start = perf_counter_ns()
            ordinary, after, _ = self.search(**prefix)
            hidden_ns = perf_counter_ns() - observed_start
        self.assertEqual(before["coverage"], after["coverage"])
        for envelope in (clean, ordinary):
            self.assertEqual(envelope["scope_note"], "results cover only records you may read")
        now = [0.0]
        readable = authz.readable_revisions

        def cost(conn, caller, revisions, *args, **kwargs):
            allowed = readable(conn, caller, revisions, *args, **kwargs)
            if private in revisions:
                self.assertNotIn(private, allowed)
                now[0] = 2 * search.WORK_BUDGET
            return allowed

        with (patch.object(search, "_query_vector", return_value=none),
              patch.object(search, "time", SimpleNamespace(monotonic=lambda: now[0])),
              patch.object(authz, "readable_revisions", side_effect=cost)):
            observed_start = perf_counter_ns()
            limited, report, text = self.search(**prefix)
            cut_ns = perf_counter_ns() - observed_start
        self.assertEqual((clean["status"], limited["status"]), ("complete", "budget_limited"))
        self.assertGreater(now[0], search.WORK_BUDGET)
        self.assertIn("work_budget", report["coverage"]["execution"]["events"])
        self.assertNotIn(private, json.dumps(report))
        self.assertNotIn(private, text)
        self.assertEqual(limited["scope_note"], "results cover only records you may read")
        print(f"T148/T167 development residual: elapsed_ns clean={clean_ns} hidden_complete={hidden_ns}"
              f" injected_cut={cut_ns}; simulated_clock_delta_s={now[0]}; budget_s={search.WORK_BUDGET};"
              " status=complete,complete,budget_limited", flush=True)
        # Evidence 1.79 T148/T167 case B: the status difference is recorded as the measured
        # timing-and-resource residual. A run that names a record directory keeps it there.
        where = os.environ.get("UPMS_RESIDUAL_RECORDS")
        if where:
            record = {
                "case": "T148/T167", "spec": "evidence 1.79 case A and case B", "written_at":
                datetime.now(timezone.utc).isoformat(), "worlds": [
                    {"world": "clean", "hidden_matching_records": 0, "status": clean["status"],
                     "elapsed_ns": clean_ns, "coverage": before["coverage"]},
                    {"world": "hidden, same resource outcome", "hidden_matching_records": 1,
                     "status": ordinary["status"], "elapsed_ns": hidden_ns, "coverage": after["coverage"]},
                    {"world": "hidden, resource-outcome boundary (injected clock)", "hidden_matching_records": 1,
                     "status": limited["status"], "elapsed_ns": cut_ns,
                     "events": report["coverage"]["execution"]["events"]}],
                "residual": {"status_difference": [clean["status"], limited["status"]],
                             "simulated_clock_delta_s": now[0], "work_budget_s": search.WORK_BUDGET,
                             "elapsed_ns_difference_hidden_minus_clean": hidden_ns - clean_ns,
                             "note": "development machine timing; no constant-time claim (C-7.2-2)"},
                "scope_note": [clean["scope_note"], ordinary["scope_note"], limited["scope_note"]]}
            path = Path(where) / f"T148_T167_residual_{new_id()}.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(record, indent=1, sort_keys=True, default=str) + "\n")

    def test_T148_T167_case_B_shows_no_count_estimate_explanation_or_offer_from_hidden_work(self):
        """Case B: the hidden world is budget-limited, the clean world is complete. The oracle for the
        limited answer is the clean world itself, stopped at the same point with no hidden record."""
        query = word()
        visible = [self.create(key=f"readable {n} {query}", value="Readable coordination data.")["revision_id"]
                   for n in range(3)]
        prose = self.put(f"A captured {query} fixture.")
        for tier in ("E1", "E2", "A"):
            self.build(tier=tier)
        now, stop_after = [0.0], [None]
        readable, opened = authz.readable_revisions, search.coordination._open

        def spend(revision):
            if revision == stop_after[0]:
                now[0] += 2 * search.WORK_BUDGET

        def check(conn, caller, revisions, *args, **kwargs):
            allowed = readable(conn, caller, revisions, *args, **kwargs)
            self.assertEqual(set(revisions) - allowed, set(revisions) & set(hidden))
            for revision in set(revisions) - allowed:
                spend(revision)
            return allowed

        def read(conn, committer, revision, *args, **kwargs):
            value = opened(conn, committer, revision, *args, **kwargs)
            spend(revision)
            return value

        evaluation, = self.sql("SELECT clock_timestamp()")[0]
        waiting = search._waiting_scope

        def same_time(conn, tenant, scope, spans, version, at, deadline, **kwargs):
            # The age of a waiting span grows between two calls. Both worlds are read at one time.
            return waiting(conn, tenant, scope, spans, version, evaluation, deadline, **kwargs)

        def world(name, stop=None):
            """The answer, and for a stopped one also the answer to its offer."""
            stop_after[0] = stop
            started = perf_counter_ns()
            answer = self.world(query_text=query, consequence_class="recall")
            elapsed[name] = perf_counter_ns() - started
            if stop is None:
                return answer
            stop_after[0] = None
            offer, = answer[0]["next_calls"]
            return answer, self.world(**offer["args"])

        hidden, elapsed = [], {}
        # The fixture gives every class one engine cap. Here they rise as in D4 10.6, orientation before
        # recall before explanation, so a stopped recall has an offer to make.
        caps = {name: (search.WORK_BUDGET / part, *search.CLASS_CAPS[name][1:])
                for name, part in (("orientation", 4), ("recall", 2))}
        with (patch.dict(search.CLASS_CAPS, caps),
              patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0)),
              patch.object(search, "_waiting_scope", same_time),
              patch.object(search, "time", SimpleNamespace(monotonic=lambda: now[0])),
              patch.object(coordination, "CHECKED_ROWS", len(visible)),      # the hidden records are judged after these
              patch.object(authz, "readable_revisions", side_effect=check),
              patch.object(search.coordination, "_open", side_effect=read)):
            clean = world("clean")
            stopped, stopped_followed = world("clean, stopped", visible[-1])
            answers = []
            for number in (1, 3):
                while len(hidden) < number:
                    hidden.append(self.create(key=f"private {len(hidden)} {query}",
                                              value=f"{query} " * (len(hidden) + 1))["revision_id"])
                    self.embargo(hidden[-1])
                # Case A in the same worlds: the hidden records cost nothing, and nothing differs.
                same = world(f"{number} hidden")
                answers.append((number, same, *world(f"{number} hidden, stopped", hidden[0])))

        # Each world reports its own execution status.
        self.assertEqual(clean[0]["status"], "complete")
        self.assertEqual(clean[0]["counts"], {"returned": 4, "total": 4, "total_status": "exact",
                                              "proposals": 0, "remaining": 0})
        self.assertCountEqual(clean[1]["groups"]["exact"], [*visible, prose])
        clean_execution = clean[1]["coverage"]["execution"]
        allowance = self.inst.delivery.initial_allowance
        self.assert_sizes(clean, allowance)
        # The offer of the stopped clean world leads to the clean world's answer.
        self.assertEqual((stopped_followed[0]["status"], stopped_followed[0]["counts"]),
                         (clean[0]["status"], clean[0]["counts"]))
        self.assertEqual(stopped_followed[1]["groups"], clean[1]["groups"])
        self.assertEqual(stopped_followed[1]["coverage"]["execution"], clean_execution)

        def followed_answer(answer):
            """The followed answer without its balance, which counts the tokens of the answer before it."""
            envelope, result, text = self.observable(answer)
            return {**envelope, "bounds": {**envelope["bounds"], "task_remaining": None}}, result, text

        for number, same, limited, followed in answers:
            with self.subTest(hidden=number):
                execution = limited[1]["coverage"]["execution"]
                self.assertEqual(self.observable(same), self.observable(clean))
                self.assert_sizes(same, allowance)
                self.assertEqual((limited[0]["status"], limited[0]["counts"]["total_status"]),
                                 ("budget_limited", "lower_bound"))
                self.assertIn("work_budget", execution["events"])
                # Counts: three readable records and one readable span exist, however many are hidden.
                self.assertEqual(clean_execution["coordination_records"],
                                 {"value": 3, "unit": "record", "status": "exact"})
                self.assertEqual(execution["coordination_records"],
                                 {"value": 3, "unit": "record", "status": "lower_bound"})
                self.assertEqual(execution["population"], clean_execution["population"])
                self.assertLessEqual(limited[0]["counts"]["total"], clean[0]["counts"]["total"])
                # Estimates and offers: none is made from hidden work.
                self.assertEqual(limited[1]["plan"]["admission"], clean[1]["plan"]["admission"])
                self.assertEqual(limited[0]["next_calls"], [
                    {"tool": "upms_search", "args": {"plan_ref": limited[1]["plan_ref"], "task_ref": limited[4],
                                                     "consequence_class": "explanation"},
                     "estimated_content_ref": None}])
                # Everything else, the explanation included: what the clean world says at the same stop.
                self.assertEqual(self.observable(limited), self.observable(stopped))
                left = self.assert_sizes(limited, allowance)
                # The offer, followed in this world, gives what it gives in the clean world.
                self.assertEqual(followed_answer(followed), followed_answer(stopped_followed))
                self.assert_sizes(followed, left)
        self.record_residual(elapsed, clean[0]["status"], limited[0]["status"])

    def test_T148_T167_the_identifier_of_a_hidden_key_answers_like_that_of_no_key(self):
        """Amendment 4 point 9: one submitted identifier, a hidden key in one world and no key in the other."""
        self.create(key="readable " + word(), value="Readable coordination data.")
        hidden = self.create(key="private " + word(), value="Hidden coordination data.")
        self.put("A captured fixture, so that a search opens a segment.")
        for tier in ("E1", "E2", "A"):
            self.build(tier=tier)
        query = {"query_text": hidden["key_id"], "consequence_class": "explanation"}
        allowance = self.inst.delivery.initial_allowance
        with self.one_evaluation_time():
            # The witness that this identifier finds its record as long as the reader may read both.
            self.assertEqual(self.world(**query)[1]["groups"]["exact"], [hidden["revision_id"]])
            self.embargo(hidden["key_id"])
            self.embargo(hidden["revision_id"])
            with_hidden = self.cold_and_warm(**query)
            self.key_moved_away(hidden["key_id"], with_records=True)
            absent = self.cold_and_warm(**query)
        for state in ("cold", "warm"):
            with self.subTest(segments=state):
                self.assertEqual(with_hidden[state][0]["status"], "complete")
                self.assertEqual(with_hidden[state][1]["groups"]["exact"], [])
                self.assertIsNotNone(with_hidden[state][1]["absence"])  # stated: the reader's own part is complete
                # Results, coverage, explanations, offers and absence are all in here.
                self.assertEqual(self.observable(with_hidden[state]), self.observable(absent[state]))
                for answer in (with_hidden[state], absent[state]):
                    self.assert_only_echoed(answer, hidden["key_id"])
                    self.assert_sizes(answer, allowance)

    def record_residual(self, elapsed, complete, limited):
        """Case B: the status difference is recorded as the measured timing-and-resource residual."""
        residual = {"case": "T148/T167 case B, matched worlds", "spec": "evidence 1.90",
                    "written_at": datetime.now(timezone.utc).isoformat(), "elapsed_ns": elapsed,
                    "status_difference": [complete, limited],
                    "note": "development machine timing, injected resource stop; no constant-time claim (C-7.2-2)"}
        print("T148/T167 matched residual: " + json.dumps(residual, sort_keys=True), flush=True)
        if where := os.environ.get("UPMS_RESIDUAL_RECORDS"):
            Path(where).mkdir(parents=True, exist_ok=True)
            (Path(where) / f"T148_T167_matched_residual_{new_id()}.json").write_text(
                json.dumps(residual, indent=1, sort_keys=True) + "\n")


class StorageBoundaries(SearchCase):
    def test_S9_vector_and_hub_material_absent_from_relations_wal_files_and_logs(self):
        import numpy as np

        marker = "SyntheticZirconHubProjection"
        query = "SyntheticCeruleanSearchMarker"
        raw = np.random.default_rng(801).normal(size=embedding.DIMENSIONS).astype("<f4")
        vector = raw / np.linalg.norm(raw)
        needles = (marker.encode(), marker.lower().encode(), query.encode(), query.lower().encode(),
                   vector.tobytes())
        model = self.model_binding.get()
        stderr = io.StringIO()
        # S-9 is about storage, not latency: under the write tap every process is traced and the
        # overview's 0.2 s scan deadline would serve its designed partial page (tap13).
        with redirect_stderr(stderr), patch.object(model, "passage", return_value=vector), \
                patch.object(overview, "SCAN_SECONDS", 30):
            revision = self.capture_text(f"部署 {marker} deployment `ZirconKernel`.")
            write_tap.register(revision)        # its diagnostics oracle below; under the S-9 tap too
            self.build()
            self.build(tier="A")
            self.inst.projection.drain_ready(128)
            lines = self.hub(level="L0", detail="excerpt")
            # The page is not printed on failure: it carries the registered handle (a diagnostic hit).
            self.assertTrue(marker in json.dumps(lines), "the hub page lacks the marker")
            self.assertEqual(self.sql("SELECT count(*) FROM serving.hub_line WHERE handle=%s", (revision,)), [(1,)])
            self.assertTrue(any(locator.revision == revision and value.tobytes() == vector.tobytes()
                                for locator, value in self.rows(embedding.SERVED, physical=True)))
            self.search(query_text=query)
        for schema, table in self.sql(
                "SELECT schemaname,tablename FROM pg_tables"
                " WHERE schemaname IN ('canonical','serving','upms_meta')"):
            rows = self.sql(sql.SQL("SELECT to_jsonb(t)::text FROM {}.{} t").format(
                sql.Identifier(schema), sql.Identifier(table)))
            copies = (*needles, *(needle.hex().encode() for needle in needles))
            self.assertFalse(any(needle in row.encode() for row, in rows for needle in copies),
                             "synthetic material persisted to a database relation")
        self.sql("CHECKPOINT")
        for tree in (Path(cluster().root), Path(self.inst.cfg.data_dir)):
            scan_files(self, tree, needles)
        diagnostic = stderr.getvalue().encode()
        self.assertFalse(any(needle in diagnostic for needle in (*needles, revision.encode())))


def scan_files(case, root, needles):
    overlap = max(map(len, needles)) - 1
    scans = 0
    for path in root.rglob("*"):
        if not path.is_file() or path.is_symlink():
            continue
        try:
            with path.open("rb") as stream:
                tail = b""
                for block in iter(lambda: stream.read(1 << 20), b""):
                    data = tail + block
                    case.assertFalse(any(needle in data for needle in needles),
                                     "r2_reason=fixture_material_persisted_to_file")
                    tail = data[-overlap:]
        except FileNotFoundError:
            continue
        scans += 1
    case.assertGreater(scans, 0)


@unittest.skipUnless(test_restore_assembly.UNIX and test_restore.PG_BIN and MODEL_DIR,
                     "requires local daemon processes and pinned embedding model")
class CrashStorage(test_restore_assembly.ServedProcess, unittest.TestCase):
    def assert_held_then_kill(self, needles):
        self.await_line(self.proc, (f"failpoint name={self.armed}".encode(),))
        try:
            scan_files(self, self.root, needles)
        finally:
            self.proc.kill()
            self.proc.wait(20)
        self.assertEqual(self.proc.returncode, -9)
        stderr = self.proc.stderr.read()
        self.assertFalse(any(needle in stderr for needle in needles))
        scan_files(self, self.root, needles)

    def test_S9_daemon_killed_at_segment_publication_and_purge_rewrite(self):
        marker = "SyntheticCobaltCommitProbe"
        needles = (marker.encode(), marker.lower().encode(), b"SyntheticCobaltMcpCustody",
                   b"SyntheticCobaltCliCustody")
        self.restart("segment.mid_publish")
        with self.client() as client:
            revision = self.capture(client, marker)
            survivor = self.capture(client, "SyntheticCobaltMcpCustody")
        (scope,), = self.sql_target("SELECT home_scope FROM canonical.record WHERE revision_id=%s", (revision,))
        with self.worker(scope) as process:
            try:
                self.assert_held_then_kill(needles)
            finally:
                if process.poll() is None:
                    process.kill()
            process.wait(20)
            self.assertFalse(any(needle in process.stderr.read() for needle in needles))
        self.assertFalse(self.sql_target("SELECT 1 FROM canonical.segment WHERE state='published'"))
        self.restart(None)
        with self.worker(scope) as process:
            self.assertEqual(process.wait(30), 0)
            self.assertFalse(any(needle in process.stderr.read() for needle in needles))
        self.assertTrue(self.sql_target("SELECT 1 FROM canonical.segment WHERE state='published' AND tier='A'"))
        cli = self.front("add", "SyntheticCobaltCliCustody")
        self.assertEqual(cli.returncode, 0)
        self.assertFalse(any(needle in cli.stderr.encode() for needle in needles))
        messages = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize",
             "params": {"protocolVersion": "2025-06-18", "clientInfo": {"name": "fixture", "version": "1"}}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {
                "name": "upms_save_note",
                "arguments": {"text": "SyntheticCobaltMcpCustody", "declarations": [{"kind": "none"}]},
            }},
        ]
        mcp_process = subprocess.run([sys.executable, "-m", "upms.mcp", "--config", str(self.path)],
                                     input="".join(json.dumps(message) + "\n" for message in messages),
                                     text=True, capture_output=True, timeout=20, env=self.child_env())
        self.assertEqual(mcp_process.returncode, 0)
        sent = json.loads(mcp_process.stdout.splitlines()[-1])
        self.assertFalse(sent["result"]["isError"])
        self.assertFalse(any(needle in mcp_process.stderr.encode() for needle in needles))
        with self.worker(scope, "E1") as process:
            self.assertEqual(process.wait(30), 0)
            self.assertFalse(any(needle in process.stderr.read() for needle in needles))
        self.assertTrue(self.sql_target("SELECT 1 FROM canonical.segment WHERE state='published' AND tier='E1'"))
        self.restart("purge.mid_rewrite")
        with self.client() as client:
            confirmation = self.preview(client, revision)
            out = json.loads(client.call("delete_confirm", confirmation_token=confirmation, request_id=new_id())["envelope"])
            self.assertIsNone(out["error"])
            deletion = out["result"]["deletion_id"]
        self.assert_held_then_kill(needles)
        self.restart(None)

        def nothing_served(client):
            out = client.call("expand", revision=revision, detail="full")
            self.assertEqual(json.loads(out["envelope"])["error"], {"error": "not_found_or_unauthorized"})
            for text, ref, served in ((marker, revision, False), ("SyntheticCobaltMcpCustody", survivor, True)):
                found = test_restore_assembly.released(client, client.call("search", query_text=text, task_ref=new_id()))
                self.assertEqual(ref in json.dumps(found), served, text)

        with self.client() as client:
            nothing_served(client)
            # The restarted daemon takes the interrupted rewrite up again by itself and finishes it.
            deadline, state = monotonic() + 60, None
            while state not in ("purged_live", "managed_complete", "complete"):
                self.assertLess(monotonic(), deadline, state)
                (state,), = self.sql_target("SELECT state FROM canonical.deletion WHERE deletion_id=%s", (deletion,))
                sleep(0.2)
            nothing_served(client)

    def test_X3_a_killed_daemon_leaves_the_embedding_attempt_uncertain_and_the_retry_is_its_own(self):
        """The daemon process dies between the attempt's input and its outcome, and is started again."""
        self.restart("processing.after_input_before_outcome")
        with self.client() as client:
            notes = [self.capture(client, f"Synthetic text {n} for an interrupted embedding.") for n in range(2)]
            tagged = self.capture(client, "Synthetic text that no processor may receive.")
            yes = client.call("restriction_tag_question", target=tagged, tag="fixture")["confirmation_token"]
            self.assertEqual(client.call("add_restriction_tag", request_id=new_id(), target=tagged,
                                         tag="fixture", confirmation_token=yes)["outcome"], "committed")
        (scope,), = self.sql_target("SELECT home_scope FROM canonical.record WHERE revision_id=%s", (tagged,))

        def rows():
            return {identity: fields for identity, *fields in self.sql_target(
                "SELECT revision_id,input_manifest_ref,outcome,completed_at,output_ref FROM canonical.processing"
                " WHERE processing_kind='embedding' ORDER BY commit_position")}

        # A direct capture is R (the raw source). Pin the marks before either job starts.
        inputs = {ref: (["R"], []) for ref in notes}
        self.assertEqual(self.sql_target("SELECT revision_id,source_classes,restriction_tags FROM canonical.record"
                                         " WHERE revision_id=ANY(%s) ORDER BY revision_id", (notes,)),
                         sorted((ref, *marks) for ref, marks in inputs.items()))
        trace = Path(self.root, "attempt-inputs")
        observe = """
import hashlib
original = embedding.Model.passage
def checked(model, text, *args, **kwargs):
    with open(sys.argv[4], "a") as stream:
        print(hashlib.sha256(text.encode()).hexdigest(), file=stream, flush=True)
    return original(model, text, *args, **kwargs)
embedding.Model.passage = checked
"""
        expected_texts = [hashlib.sha256(f"Synthetic text {n} for an interrupted embedding.".encode()).hexdigest()
                          for n in range(2)]
        self.assertEqual(rows(), {})
        with self.worker(scope, observe=observe, trace=trace) as process:
            try:
                # The failpoint fires in the daemon itself, which is then killed.
                self.await_line(self.proc, (b"failpoint name=processing.after_input_before_outcome",))
            finally:
                self.proc.kill()
                self.assertEqual(self.proc.wait(20), -9)
            self.assertNotEqual(process.wait(20), 0)
        self.assertCountEqual(trace.read_text().splitlines(), expected_texts)
        trace.unlink()
        (first, (manifest, *open_fields)), = rows().items()
        self.assertEqual(open_fields, ["uncertain", None, None])
        self.restart(None)
        # The restart decides nothing about the dead attempt.
        self.assertEqual(rows(), {first: [manifest, "uncertain", None, None]})
        with self.worker(scope, observe=observe, trace=trace) as process:
            self.assertEqual(process.wait(30), 0)
        self.assertCountEqual(trace.read_text().splitlines(), expected_texts)
        after = rows()
        self.assertEqual(after.pop(first), [manifest, "uncertain", None, None])
        # The retry: its own attempt, with its own manifest over the same input, and its own outcome.
        completed = {identity: row for identity, row in after.items() if row[1] == "completed"}
        (completion, (own_manifest, _, completed_at, output)), = completed.items()
        self.assertEqual({identity: row for identity, row in after.items() if identity != completion},
                         {output: [own_manifest, "uncertain", None, None]})
        self.assertIsNotNone(completed_at)
        self.assertNotIn(first, (output, completion))
        self.assertNotEqual(own_manifest, manifest)
        # Each manifest names exactly what its attempt was given: both notes with their classes and tags, and
        # the tagged record as excluded, not as input (D4 5.2, 9.2).
        pinned = {name: hashlib.sha256((Path(MODEL_DIR) / file).read_bytes()).hexdigest()
                  for name, file in (("model", "model.onnx"), ("tokenizer", "tokenizer.json"))}
        for attempt, reference in (("killed", manifest), ("retry", own_manifest)):
            with self.subTest(attempt=attempt):
                (processor, named, coverage, position, snapshot, versions, policy), = self.sql_target(
                    "SELECT processor_identity,input_revisions,input_coverage,commit_position,snapshot_position,versions,"
                    "policy_refs FROM canonical.input_manifest WHERE manifest_id=%s", (reference,))
                self.assertEqual(processor, "upms.e5@" + pinned["model"])
                (program,), = self.sql_target("SELECT program_version FROM canonical.processing"
                                              " WHERE input_manifest_ref=%s ORDER BY commit_position LIMIT 1", (reference,))
                # D4 §9.7, pilot E5 v1. Construct the version independently of the processing rows.
                settings = dict(number=1, chunker="span_windows", target=256, maximum=256, overlap=32,
                                passage_prefix="query: ", header="none", header_maximum=0, renderings=False,
                                model_revision="614241f622f53c4eeff9890bdc4f31cfecc418b3",
                                model_hash=pinned["model"], tokenizer_hash=pinned["tokenizer"],
                                numeric="float32", query_prefix="query: ", pooling="p7_masked_mean_l2",
                                checkpoint_reference_lists="omitted")
                expected = "e5-1-" + hashlib.sha256(json.dumps(settings, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
                self.assertEqual(program, expected)
                self.assertEqual(versions, {"embedding": expected, **pinned})
                self.assertEqual(self.sql_target("SELECT config_revision::text FROM canonical.scope WHERE scope_id=%s",
                                                 (scope,)), [tuple(policy)])
                self.assertEqual(sorted((item["revision_id"], item["source_classes"], item["restriction_tags"])
                                        for item in named), sorted((ref, *marks) for ref, marks in inputs.items()))
                self.assertEqual(coverage["excluded"], [{"revision_id": tagged, "reason": "processor_ineligible"}])
                self.assertEqual(coverage["excluded_count"], 1)
                self.assertEqual(coverage["spans"], 2)
                self.assertEqual([item["fields"] for item in named], [["payload"], ["payload"]])
                self.assertLess(snapshot, position)
                self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.record WHERE revision_id=ANY(%s)"
                                                 " AND commit_position<=%s", ([*notes, tagged], snapshot)), [(3,)])
        self.assertLess(*(self.sql_target("SELECT snapshot_position FROM canonical.input_manifest WHERE manifest_id=%s",
                                          (reference,))[0][0] for reference in (manifest, own_manifest)))
        self.assertEqual(self.sql_target("SELECT segment_id FROM canonical.segment WHERE tier='A' AND state='published'"),
                         [(output,)])


class RetiredNamesMirror(prior.test_replica.ReplicaDeletionFixture):
    def test_S6_offsite_authenticated_log_excludes_names_from_purged_frame(self):
        from upms import recovery_log

        self.enable()
        owner_session = self.mcp_session()
        speaker, addressee = "Synthetic Speaker Beryl Finch", "Synthetic Addressee Basin Finch"
        # Drive capture_turn with authenticated frame data at the capture owner.
        receipt = capture.capture_turn(self.inst.committer, self.inst.store, principal=self.ids["owner"],
                                       session_id=owner_session.session_id, transmitter=self.ids["services"]["capture"],
                                       role="user", request_id=new_id(), scope=self.ids["scope"],
                                       text=b"A purged adapter observation.", marks=[], declarations=None,
                                       frame={"speaker": speaker, "addressees": [addressee]})
        self.assertEqual(receipt.outcome, "committed")
        revision = receipt.result["revision_id"]
        identity = self.delete(revision)
        terminal = {"purged_live", "managed_complete", "complete"}
        for _ in range(16):
            if self.status(identity)["recorded_state"] in terminal:
                break
            self.inst.purge.tick()
            self.wait_standby()
        self.assertIn(self.status(identity)["recorded_state"], terminal)
        log = self.inst.logged.log
        frames = self.inst.replica.log_copy.frames()
        self.assertTrue(frames == log.local.frames())
        bodies = [json.dumps(entry.body).encode() for entry in recovery_log.authenticated_prefix(log.key, frames)]
        for name in (speaker, addressee):
            raw = name.encode()
            needles = [raw]
            for digest in (hashlib.md5(raw), hashlib.sha1(raw), hashlib.sha256(raw)):
                needles.extend((digest.digest(), digest.hexdigest().encode()))
            self.assertFalse(any(needle in doc for doc in [*frames, *bodies] for needle in needles))
