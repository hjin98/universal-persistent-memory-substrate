"""Increment 16c-8a cases through the canonical and send owners."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager, redirect_stderr
import ctypes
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
from time import perf_counter_ns
from pathlib import Path
import unittest
from threading import Event
from types import SimpleNamespace
from unittest.mock import patch

import psycopg
from psycopg import sql

from upms import archive, authz, capture, config, crypto, deletion, delivery, e2, embedding, eq, lang, lexical, mcp
from upms import overview, release, search, sessions, tokens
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
        base = {"query_text": matches[0], "filters": {"kinds": ["event"]}}
        unrestricted = self.send(self.mcp, "search", **base)
        self.assertIn(matches[0], json.loads(unrestricted["result"])["groups"]["exact"])
        base["filters"]["time"] = {"axis": "commit", "from": "2026-10-01T00:00:00Z",
                                   "to": "2026-10-31T23:59:59Z"}
        scoped = self.send(self.mcp, "search", **base)
        self.assertNotIn(matches[0], json.loads(scoped["result"])["groups"]["exact"])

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

    def test_V3_r2_overview_commit_recency_and_expiry_keep_observed_time_and_precision(self):
        start = datetime(2026, 12, 1, 12, tzinfo=timezone.utc)
        clock = start
        begin = self.inst.committer._begin

        def allocate(conn):
            position, _ = begin(conn)
            return position, clock

        cases = (({"time": start.isoformat()}, start, "exact"), ({"time": "unknown"}, None, "unknown"),
                 ({}, None, "unknown"), ({"time": (start - timedelta(days=10)).isoformat()},
                                         start - timedelta(days=10), "exact"),
                 ({"time": (start + timedelta(days=365)).isoformat()}, start + timedelta(days=365), "exact"))
        with (patch.object(self.inst.committer, "_begin", side_effect=allocate),
              patch.object(overview, "datetime", wraps=datetime) as read_clock):
            read_clock.now.side_effect = lambda zone: clock
            refs = {self.turn(role="user", text="A recorded observation.", frame=frame)["revision_id"]:
                    (observed, precision) for frame, observed, precision in cases}
            self.inst.projection.drain_ready(128)
            lines = self.recent_event_lines()
            self.assertTrue(refs.keys() <= lines.keys(), "r2_reason=overview_dropped_recent_commits")
            for ref, (observed, precision) in refs.items():
                self.assertEqual((lines[ref]["time"], lines[ref]["time_precision"]),
                                 (observed.isoformat() if observed is not None else None, precision),
                                 "r2_reason=overview_lost_observation_precision")
            stored = "SELECT count(*) FROM serving.hub_line WHERE handle=ANY(%s)"
            self.assertEqual(self.sql(stored, (list(refs),)), [(5,)], "r2_reason=projection_dropped_recent_commits")
            clock = start + timedelta(days=7, seconds=1)
            fresh = self.turn(role="user", frame={"time": "unknown"})["revision_id"]
            self.inst.projection.drain_ready(128)
            after = self.recent_event_lines().keys()
            self.assertTrue(fresh in after and not (refs.keys() & after), "r2_reason=overview_retained_expired_commits")
            self.assertEqual(self.sql(stored, (list(refs),)), [(0,)], "r2_reason=projection_retained_expired_commits")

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

    def test_V60_mcp_write_counts_envelope_and_content_at_both_bounds(self):
        target = self.put("A synthetic accounting fixture with complete content.")
        identities = ("a" * 25 + letter for letter in "bcdefghijk")
        issue = tokens.issue
        snapshots = []

        def fixed_snapshot(key, *, kind, **fields):
            if kind != "snapshot":
                return issue(key, kind=kind, **fields)
            if not snapshots:
                snapshots.append(issue(key, kind=kind, **fields))
            return snapshots[0]

        # Keep the size of opaque metadata stable while changing the requested cap.
        with (self.mcp_server() as (server, stream),
              patch.object(delivery, "new_id", side_effect=identities),
              patch.object(tokens, "issue", side_effect=fixed_snapshot)):
            self.assert_mcp_bound(server, stream, target)

    def assert_mcp_bound(self, server, stream, target):
        full = self.mcp_result(server, stream, "expand", revision=target, detail="full", max_content=4000)
        # Count the actual text parts received by Codex, in the daemon's configured unit.
        count = self.inst.delivery.sizer.count
        bound = sum(map(count, full[1:]))
        self.assertGreater(bound, 0)
        # requested_tokens is itself included in the JSON part being measured.
        # Account for its numeral when moving from the control cap to the exact cap.
        template = json.loads(full[1])
        for _ in range(3):
            template["budget"]["requested_tokens"]["value"] = bound
            actual = count(delivery.render(template)) + count(full[2])
            if actual == bound:
                break
            bound = actual
        self.assertEqual(actual, bound)
        for cap in (0, bound):
            parts = self.mcp_result(server, stream, "expand", revision=target, detail="full", max_content=cap)
            self.assertLessEqual(sum(map(count, parts)), cap + 256)
            self.assertGreater(count(parts[0]), 0)
            self.assertLessEqual(count(parts[0]), 256)
            self.assertEqual(sum(map(count, parts[1:])), cap)
            if cap:
                self.assertEqual(json.loads(parts[0])["status"], "complete")
                self.assertIn(target, parts[1])
                self.assertIn("accounting fixture", parts[2])
            else:
                self.assertEqual(len(parts), 1)
        with patch.object(self.inst.delivery, "initial_allowance", 0):
            (only_envelope,) = self.mcp_result(server, stream, "expand", revision=target,
                                               detail="full", task_ref="empty-task-allowance")
        self.assertTrue(0 < count(only_envelope) <= 256)
        self.assertEqual(json.loads(only_envelope)["bounds"]["task_remaining"], 0)


class DerivedCustody(SearchCase):
    def test_W23_r2_both_single_tag_spans_each_hold_both_query_words(self):
        # Proposed W-23 reading. Supply one tag per span at the detector
        # boundary. Both query words must still match in each individual span.
        query = "部署 deployment"

        def capture_span(text, language, script):
            tag = lang.TaggedSpan(0, len(text.encode()), language, script, 1.0)
            with patch.object(lang, "tag", return_value=[tag]):
                return self.capture_text(text)

        en = capture_span(query + " readiness", "en", "Latn")
        zh = capture_span(query + " 检查", "zh", "Hans")
        partial = {capture_span("部署", "zh", "Hans"), capture_span("deployment", "en", "Latn")}
        with patch.object(lang, "tag", return_value=[lang.TaggedSpan(0, 7, "zh", "Hans", 1.0),
                                                    lang.TaggedSpan(7, len(query.encode()), "en", "Latn", 1.0)]):
            partial.add(self.capture_text(query))
        self.assertIsNotNone(self.build())
        self.assertCountEqual(self.sql("SELECT revision_id,language FROM canonical.span WHERE revision_id=ANY(%s)",
                                       ([en, zh],)), [(en, "en"), (zh, "zh")])
        envelope, rendered, _ = self.search(query_text=query)
        self.assertEqual(envelope["status"], "complete")
        exact = set(rendered["groups"]["exact"])
        self.assertTrue({en, zh} <= exact, "r2_reason=not_all_lexical_routes_matched")
        self.assertFalse(exact & partial, "r2_reason=query_words_matched_across_spans")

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

    def test_T55_decision_keys_get_duplicate_cue_without_conflict(self):
        decision = test_coordination.DecisionIntegrity.decision(self, [], status="reported")
        a = self.create(kind="decision", key="db-choice", value="Prefer the primary store.", decision=decision)
        b = self.create(kind="decision", key="database", value="Prefer the replica.", decision=decision)
        self.assertNotEqual(a["key_id"], b["key_id"])
        while self.d._embed_labels_once():
            pass
        (embedded,), = self.sql("SELECT count(*) FROM serving.a_label WHERE revision_id=ANY(%s)"
                               " AND sealed IS NOT NULL", ([a["key_id"], b["key_id"]],))
        self.assertEqual(embedded, 2)
        for this, other in ((a, b), (b, a)):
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


class ProjectionReplay(BatchFixture):
    """Independent replay for the coordination branches of §11 in the fixture scope."""

    def reference(self):
        changes = self.sql(
            "SELECT commit_position,0 AS ordering,revision_id,key_ref,session_id,sealed"
            " FROM canonical.coordination WHERE tenant_id=%s AND scope=%s AND coord_kind='commitment'"
            " UNION ALL SELECT commit_position,1,target_ref,NULL,NULL,NULL"
            " FROM canonical.coordination_action WHERE tenant_id=%s AND applied ORDER BY 1,2",
            (self.tenant, self.scope, self.tenant))
        active = {}
        for _, action, revision, key, session, sealed in changes:
            if action:
                active.pop(revision, None)
            else:
                value = self.open_field(revision, "coordination", sealed)["value"]
                active[revision] = key, value, "session:" + session
        return {revision: (value, sorted((peer, other_author)
                                        for peer, (other_key, other_value, other_author) in active.items()
                                        if peer != revision and other_key == key and other_value != value))
                for revision, (key, value, _) in active.items()}

    def orientation(self):
        # The scripted reader is given only what the released L0 pages contain.
        lines = self.hub(level="L0", detail="excerpt")
        return {line["revision_id"]: (line["value"], sorted((item["revision_id"], item["author"])
                                                            for item in line["conflicts"]))
                for line in lines if line["kind"] == "commitment"}

    def test_T36_scripted_l0_reader_agrees_with_canonical_replay_after_correction(self):
        revision = self.create(value="Review the timeline.")["revision_id"]
        reference = self.reference()
        self.assertEqual(self.orientation(), reference)
        updated = self.applied("correct", revision, replacement="Review the corrected timeline.")["revision_id"]
        expected = self.reference()
        self.assertIn(updated, expected)
        self.assertNotIn(revision, expected)
        self.assertEqual(self.orientation(), expected)

    def test_T46_paused_consumer_conflict_and_closures_match_complete_replay(self):
        first = self.create(key="a replayed orientation obligation", value="Keep the first plan.")
        self.assertEqual(self.orientation(), self.reference())
        args, offer = self.offer(key="a replayed orientation obligation", value="Use the second plan.")
        other = self.write(args, offer, {"reuse": first["key_id"]})["result"]["revision_id"]
        before = self.reference()
        self.assertTrue(before[other][1])
        self.assertEqual(self.orientation(), before)
        self.assertIsNone(self.close_record(first["revision_id"], "fulfilled")["error"])
        self.assertIsNone(self.close_record(other, "released")["error"])
        after = self.reference()
        self.assertNotIn(other, after)
        self.assertNotIn(first["revision_id"], after)
        self.assertEqual(self.orientation(), after)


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
        # D4 10.10: the memory text is each excerpt, once as it is in the JSON and once as it is in the text;
        # the structure is the rest of the two.
        excerpts = [item[part] for item in answer[1]["items"] for part in ("excerpt", "original_excerpt") if item.get(part)]
        for excerpt in excerpts:
            self.assertIn(excerpt, answer[2])
        memory = sum(count(excerpt) + count(json.dumps(excerpt, ensure_ascii=False)) for excerpt in excerpts)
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

        self.assertEqual(list(places(answer[1])), [("plan", "resolved", 0, "mention")])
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
        readable = authz.readable

        def cost(conn, caller, revision, *args, **kwargs):
            allowed = readable(conn, caller, revision, *args, **kwargs)
            if revision == private:
                self.assertFalse(allowed)
                now[0] = 2 * search.WORK_BUDGET
            return allowed

        with (patch.object(search, "_query_vector", return_value=none),
              patch.object(search, "time", SimpleNamespace(monotonic=lambda: now[0])),
              patch.object(authz, "readable", side_effect=cost)):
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
        readable, opened = authz.readable, search.coordination._open

        def spend(revision):
            if revision == stop_after[0]:
                now[0] += 2 * search.WORK_BUDGET

        def check(conn, caller, revision, *args, **kwargs):
            allowed = readable(conn, caller, revision, *args, **kwargs)
            self.assertEqual(allowed, revision not in hidden)
            if not allowed:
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
              patch.object(authz, "readable", side_effect=check),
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
        residual = {"case": "T148/T167 case B, matched worlds", "spec": "evidence 1.89",
                    "written_at": datetime.now(timezone.utc).isoformat(), "elapsed_ns": elapsed,
                    "status_difference": [complete, limited],
                    "note": "development machine timing, injected resource stop; no constant-time claim (C-7.2-2)"}
        print("T148/T167 matched residual: " + json.dumps(residual, sort_keys=True), flush=True)
        if where := os.environ.get("UPMS_RESIDUAL_RECORDS"):
            Path(where).mkdir(parents=True, exist_ok=True)
            (Path(where) / f"T148_T167_matched_residual_{new_id()}.json").write_text(
                json.dumps(residual, indent=1, sort_keys=True) + "\n")


class StorageBoundaries(SearchCase):
    def test_W18_real_measured_allocation_reserves_capacity_and_accounts_in_flight_capture(self):
        gib = 1 << 30
        disk = self.inst.committer.disk
        owner = self.connection("cli")
        victim = self.capture_text("A previously admitted payload for deletion.")
        self.capture_text("A retained payload sharing the index and vector segments.")
        self.build()
        self.build(tier="A")
        self.capture_text("A pending input for both index tiers.")
        ballast = Path(disk.admission.data_dir) / "allocation-fixture"
        self.addCleanup(ballast.unlink, missing_ok=True)
        ballast.touch()
        footprint = archive.tree_size(disk.admission.data_dir)
        entered, resume = Event(), Event()
        stage = self.inst.store.stage

        def hold_stage(*args):
            entered.set()
            self.assertTrue(resume.wait(20))
            return stage(*args)

        with patch.object(disk.admission, "allocation_bytes", 12 * gib):
            with ballast.open("r+b") as file:
                file.truncate(8 * gib - footprint)
            disk.refresh()
            self.assertEqual(archive.tree_size(disk.admission.data_dir), 8 * gib)
            with ThreadPoolExecutor(max_workers=1) as executor, patch.object(self.inst.store, "stage", hold_stage):
                inflight = executor.submit(self.ok, owner, "capture_direct", request_id=new_id(),
                                           text="Admitted while below the reserve.")
                try:
                    self.assertTrue(entered.wait(20))
                    self.assertGreater(disk.in_flight, 0)
                    self.assertIsNotNone(self.build(APPEND))
                    self.assertIsNotNone(self.build(APPEND, tier="A", lane="sweep"))
                    limit = disk.admission.allocation_bytes - archive.reserve_for(12 * gib)
                    usage = archive.tree_size(disk.admission.data_dir) - ballast.stat().st_size
                    with ballast.open("r+b") as file:
                        file.truncate(limit - usage - 4096)
                    disk.refresh()
                    refuse = self.call(self.connection("cli"), "capture_direct", request_id=new_id(),
                                       text="Must be refused at the allocation boundary. " * 128)
                    error = refuse.get("error") or refuse["result"]["result"]["error"]
                    self.assertEqual(error, "disk_reserve")
                    identity = self.drop([victim])["deletion_id"]
                    (rewrite_pending,), = self.sql("SELECT jsonb_array_length(rewrite_segments) > 0"
                                                   " FROM canonical.deletion WHERE deletion_id=%s", (identity,))
                    self.assertTrue(rewrite_pending)
                    self.finish_purge(identity)
                    self.assertLessEqual(archive.tree_size(disk.admission.data_dir), 12 * gib)
                finally:
                    resume.set()
                self.assertEqual(inflight.result(20)["outcome"], "committed")
            self.assertLessEqual(archive.tree_size(disk.admission.data_dir), 12 * gib)
        ballast.unlink()
        with patch.object(disk.admission, "allocation_bytes", 2 * gib):
            disk.refresh()
            denied = self.call(owner, "capture_direct", request_id=new_id(), text="Whole reserve refusal.")
            error = denied.get("error") or denied["result"]["result"]["error"]
            self.assertEqual(error, "disk_reserve")
        disk.refresh()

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
class CrashStorage(test_restore_assembly.ProcessFixture, unittest.TestCase):
    def setUp(self):
        test_restore_assembly.ArchiveRestoreCommands.setUp(self)
        self.stop()
        path = Path(self.path)
        path.write_text(f"embedding_model_dir = {json.dumps(MODEL_DIR)}\n" + path.read_text())
        self.product_cfg = config.load(self.path)
        self.start()
        with self.client() as owner:
            applied = owner.call("config_apply", request_id=new_id(), digest=self.product_cfg.digest)
            self.assertEqual(applied["outcome"], "committed")
            (scope, version, quota, grant), = self.sql_target(
                "SELECT scope_id,revision_no,quota_bytes,default_session_grant FROM canonical.scope_config"
                " ORDER BY revision_no DESC LIMIT 1")
            update = owner.call("set_scope_config", request_id=new_id(), scope_id=scope,
                                expected_revision=version, quota_bytes=quota, default_session_grant=grant,
                                eligible_processors=["upms.lang", embedding.PROCESSOR])
            self.assertEqual(update["outcome"], "committed")

    capture = test_restore_assembly.ArchiveRestoreCommands.capture
    preview = test_restore_assembly.ArchiveRestoreCommands.preview
    armed = None

    def child_env(self):
        env = super().child_env()
        if self.armed is not None:
            env["UPMS_TEST_FAILPOINTS"] = f"{self.armed}=hold"
        return env

    def restart(self, armed):
        self.stop()
        self.armed = armed
        self.start()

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

    def worker(self, scope, tier="A"):
        program = """
import sys
from upms import config, credentials, embedding, objectstore
from upms.client import IndexClient
from upms.process import disable_dumps
from upms.worker import Worker
disable_dumps()
settings = config.load(sys.argv[1])
places = credentials.CredentialPlaces(settings.owner_dir, settings.service_dir)
store = objectstore.ObjectStore(settings.objects)
try:
    with IndexClient(settings.socket, places) as client:
        segment = Worker(settings.tenant, settings.worker_conninfo(), store, client,
                         admit_staging=True, model=embedding.LocalModel(settings.embedding_model_dir)
                         ).build(sys.argv[2], "append", tier=sys.argv[3])
        if segment is None:
            raise SystemExit(1)
finally:
    store.close()
"""
        return subprocess.Popen([sys.executable, "-c", program, str(self.path), scope, tier],
                                env=self.child_env(), stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    def test_S9_daemon_killed_at_segment_publication_and_purge_rewrite(self):
        marker = "SyntheticCobaltCommitProbe"
        needles = (marker.encode(), marker.lower().encode(), b"SyntheticCobaltMcpCustody",
                   b"SyntheticCobaltCliCustody")
        self.restart("segment.mid_publish")
        with self.client() as client:
            revision = self.capture(client, marker)
            self.capture(client, "SyntheticCobaltMcpCustody")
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
            out = client.call("delete_confirm", confirmation_token=confirmation, request_id=new_id())
            self.assertIsNone(json.loads(out["envelope"])["error"])
        self.assert_held_then_kill(needles)
        self.restart(None)
        with self.client() as client:
            out = client.call("expand", revision=revision, detail="full")
            self.assertEqual(json.loads(out["envelope"])["error"], {"error": "not_found_or_unauthorized"})

    def test_X3_a_killed_daemon_leaves_the_embedding_attempt_uncertain_and_the_retry_is_its_own(self):
        """The daemon process dies between the attempt's input and its outcome, and is started again."""
        self.restart("processing.after_input_before_outcome")
        with self.client() as client:
            revision = self.capture(client, "Synthetic text for an interrupted embedding.")
        (scope,), = self.sql_target("SELECT home_scope FROM canonical.record WHERE revision_id=%s", (revision,))

        def rows():
            return {identity: fields for identity, *fields in self.sql_target(
                "SELECT revision_id,input_manifest_ref,outcome,completed_at,output_ref FROM canonical.processing"
                " WHERE processing_kind='embedding' ORDER BY commit_position")}

        self.assertEqual(rows(), {})
        with self.worker(scope) as process:
            try:
                # The failpoint fires in the daemon itself, which is then killed.
                self.await_line(self.proc, (b"failpoint name=processing.after_input_before_outcome",))
            finally:
                self.proc.kill()
                self.assertEqual(self.proc.wait(20), -9)
            self.assertNotEqual(process.wait(20), 0)
        (first, (manifest, *open_fields)), = rows().items()
        self.assertEqual(open_fields, ["uncertain", None, None])
        self.restart(None)
        # The restart decides nothing about the dead attempt.
        self.assertEqual(rows(), {first: [manifest, "uncertain", None, None]})
        with self.worker(scope) as process:
            self.assertEqual(process.wait(30), 0)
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
        for reference in (manifest, own_manifest):
            self.assertEqual(self.sql_target(
                "SELECT count(*) FROM canonical.input_manifest WHERE manifest_id=%s AND input_revisions"
                " @> jsonb_build_array(jsonb_build_object('revision_id', %s::text))", (reference, revision)), [(1,)])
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
