"""Remaining 16c-6c cases exercised against PostgreSQL and daemon owners."""
from __future__ import annotations

import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext, redirect_stdout
from datetime import datetime, timezone
import io
import json
import os
from pathlib import Path
import pty
import shutil
import subprocess
import sys
import tempfile
from threading import Event
import unittest
from unittest.mock import patch

import psycopg
from psycopg import sql

from cryptography.exceptions import InvalidTag

from upms import (authz, bootstrap, capture, cli, config, crypto, delivery, embedding, index,
                  lexical, mcp, objectstore, outbox, release)
from upms.db import migrate
from upms.errors import UpmsError
from upms.ids import new_id
from upms.index_jobs import APPEND, REBUILD

from .base import cluster
from .key_cache_build import observe_worker, snapshot
from . import test_daemon, test_replica, test_restore, test_restore_assembly
from .test_backup import BackupCase
from .test_increment10b_db import EmbeddingCase
from .test_increment16b_db import OwnerTransport
from .test_increment16c_db import BatchFixture
from .test_session_capture import CaptureCase, fields
from .test_skeleton import FakeClient


class CanonicalCases(CaptureCase):
    def test_X23_committed_release_is_immutable_to_each_service_role(self):
        revision = self.direct("release immutability fixture")
        released = self.expand(revision=revision, detail="full")
        identity = self.envelope(released)["release_record_ref"]
        state = self.release_row(identity)
        self.assertIn(revision, state[5])
        for role in ("upms_core", "upms_worker", "upms_backup"):
            dsn = cluster().conninfo(self.dbname, role)
            for statement in (
                    "UPDATE canonical.release SET released_revisions = '[]' WHERE release_id = %s",
                    "DELETE FROM canonical.release WHERE release_id = %s"):
                with self.subTest(role=role, operation=statement.split()[0]):
                    with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                        self.sql(statement, (identity,), dsn)
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                self.sql("TRUNCATE canonical.release", dsn=dsn)
        self.assertEqual(self.release_row(identity), state)

    def test_X23_transitive_ancestry_cycle_is_refused(self):
        one, two, three = [self.direct("revision ancestry fixture") for _ in range(3)]
        def edge(child, parent):
            self.inst.committer.internal(lambda txn: txn.insert(
                "ancestry_edge", {"child_revision": child, "parent_ref": parent, "edge_kind": "copy_of"}))

        edge(two, one)
        edge(three, two)
        with self.assertRaises(psycopg.errors.CheckViolation):
            edge(one, three)
        self.assertEqual(self.sql(
            "SELECT child_revision,parent_ref FROM canonical.ancestry_edge WHERE child_revision = ANY(%s)"
            " ORDER BY child_revision", ([one, two, three],)), sorted([(two, one), (three, two)]))

    def terminal_cli(self, command, input_bytes, *arguments, status=0):
        controller = OwnerTransport(self)
        settings = self.inst.cfg.settings()
        settings.pop("schema")
        sessions = settings.pop("sessions")
        master, slave = pty.openpty()
        try:
            with (tempfile.TemporaryDirectory(dir=self.root) as root,
                  os.fdopen(os.dup(slave), "r", encoding="utf-8") as stdin,
                  os.fdopen(os.dup(slave), "w", encoding="utf-8") as stderr,
                  patch.object(cli, "_client", return_value=nullcontext(controller)),
                  patch.object(cli, "disable_dumps"), patch("sys.stdin", stdin),
                  patch("sys.stderr", stderr), redirect_stdout(io.StringIO()) as stdout):
                path = Path(root) / "config.toml"
                path.write_bytes(config.render(**settings, **sessions))
                self.assertEqual(os.write(master, input_bytes), len(input_bytes))
                self.assertEqual(cli.main(["--config", str(path), command, *arguments]), status)
                return stdout.getvalue().strip()
        finally:
            os.close(slave)
            os.close(master)

    def test_T64_X26_owner_prompt_marks_reach_durable_spans_and_checkpoint(self):
        report = b"\x1b[?2004;1$y"
        plain = b"direct entry provenance fixture"
        typed = self.terminal_cli("add", report + plain + b"\n")
        pasted = self.terminal_cli("add", report + b"\x1b[200~" + plain + b"\x1b[201~\n")
        unknown = self.terminal_cli("add", plain + b"\n")
        for ref, expected in ((typed, ["A"]), (pasted, ["R"]), (unknown, ["R"])):
            self.assertEqual(self.sql("SELECT source_classes FROM canonical.record WHERE revision_id = %s",
                                      (ref,)), [(expected,)])
        self.assertEqual(self.sql(
            "SELECT DISTINCT source_class FROM canonical.span WHERE revision_id = %s AND byte_start < %s",
            (pasted, len(plain))), [("R",)])
        for bracketed, expected in ((False, "A"), (True, "R")):
            value = json.dumps(fields()).encode("utf-8")
            entered = b"\x1b[200~" + value + b"\x1b[201~" if bracketed else value
            ref = self.terminal_cli("save-checkpoint", report + entered + b"\n")
            self.assertEqual(self.sql("SELECT DISTINCT source_class FROM canonical.span WHERE revision_id = %s",
                                      (ref,)), [(expected,)])
        bad = self.checkpoint(conn=self.mcp, typed_at_prompt=True)
        self.assertEqual(bad["error"], {"error": "plan_invalid", "reason": "argument"})

    def test_W12_X29_capture_interruption_leaves_no_canonical_halves(self):
        source = self.direct("capture transaction fixture reference")
        prior_epoch = self.sql("SELECT evidence_epoch, barrier_epoch FROM canonical.epoch WHERE scope_id = %s",
                               (self.ids["scope"],))
        outbox_count = self.sql("SELECT count(*) FROM canonical.outbox WHERE tenant_id = %s", (self.tenant,))
        fp = delivery.Failpoints({"commit.mid_canonical_transaction": "fail"})
        self.addCleanup(setattr, self.inst, "failpoints", self.inst.failpoints)
        self.inst.failpoints = fp
        with self.assertRaises(delivery._Injected):
            self.call(self.mcp, "save_note", request_id=new_id(), text="capture transaction fixture", declarations=[
                {"kind": "referent", "mention": "fixture", "referent_ref": source}])
        self.assertEqual(fp.fired, ["commit.mid_canonical_transaction"])
        (revision,), = self.sql(
            "SELECT input_revisions->0->>'revision_id' FROM canonical.input_manifest"
            " WHERE tenant_id = %s ORDER BY commit_position DESC LIMIT 1", (self.tenant,))
        for table, field in (("record", "revision_id"), ("event", "revision_id"), ("span", "revision_id"),
                             ("context_frame", "revision_id"), ("declaration", "revision_id"),
                             ("ancestry_edge", "child_revision"), ("key_inventory", "subject_ref")):
            with self.subTest(table=table):
                self.assertEqual(self.sql(sql.SQL("SELECT count(*) FROM canonical.{} WHERE {} = %s").format(
                    sql.Identifier(table), sql.Identifier(field)), (revision,)), [(0,)])
        self.assertEqual(self.sql("SELECT evidence_epoch, barrier_epoch FROM canonical.epoch WHERE scope_id = %s",
                                  (self.ids["scope"],)), prior_epoch)
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.outbox WHERE tenant_id = %s",
                                  (self.tenant,)), outbox_count)
        stage = delivery.Failpoints({"capture.after_commit_before_rename": "fail"})
        with patch.object(self.inst, "failpoints", stage), self.assertRaises(delivery._Injected):
            self.call(self.connection("cli"), "capture_direct", request_id=new_id(),
                      text="post-commit capture fixture")
        self.assertEqual(stage.fired, ["capture.after_commit_before_rename"])
        self.assertEqual(self.sql(
            "SELECT count(*) FROM canonical.outbox o JOIN canonical.event e USING (tenant_id,commit_position)"
            " WHERE o.tenant_id=%s AND o.event_kind='event_committed' AND o.refs ? e.revision_id"
            " AND o.commit_position = (SELECT max(commit_position) FROM canonical.event WHERE tenant_id=%s)",
            (self.tenant, self.tenant)), [(1,)])
        self.restart()

    def test_CONF1_V63_effective_revision_is_attributed_and_binds_processing_and_plan(self):
        owner = self.connection("cli")
        current = self.sql("SELECT config_revision FROM canonical.scope WHERE scope_id = %s", (self.ids["scope"],))[0][0]
        args = {"scope_id": self.ids["scope"], "expected_revision": current, "eligible_processors": [],
                "quota_bytes": 1 << 30, "default_session_grant": bootstrap.DEFAULT_SESSION_GRANT}
        head = self.inst.logged.log.head
        rejected = self.call(self.mcp, "set_scope_config", request_id=new_id(), **args)
        self.assertIn(rejected["error"], ("forbidden", "unsupported_in_slice"))
        self.assertEqual(self.inst.logged.log.head, head)
        before = self.direct("configuration first processing fixture")
        outcome = self.ok(owner, "set_scope_config", request_id=new_id(), **args)
        self.assertEqual(outcome["outcome"], "committed")
        self.assertGreater(self.inst.logged.log.head, head)
        self.assertEqual(self.sql("SELECT applied_by FROM canonical.scope_config WHERE scope_id = %s AND revision_no = %s",
                                  (self.ids["scope"], current + 1)), [(self.ids["owner"],)])
        binding, = self.sql(
            "SELECT p.configuration_revision FROM canonical.processing p "
            " JOIN canonical.input_manifest m ON m.manifest_id = p.input_manifest_ref "
            " WHERE m.input_revisions->0->>'revision_id' = %s AND p.outcome = 'completed'", (before,))[0]
        self.assertEqual(binding, {"instance": 1, "scopes": {self.ids["scope"]: current}})
        self.ok(owner, "search", request_id=new_id(), query_text="configuration")
        binding, = self.sql("SELECT configuration_revision FROM canonical.plan WHERE tenant_id = %s"
                            " ORDER BY commit_position DESC LIMIT 1", (self.tenant,))[0]
        self.assertEqual(binding, {"instance": 1, "scopes": {self.ids["scope"]: current + 1}})
        wider = {**args, "expected_revision": current + 1, "eligible_processors": [capture.LANGUAGE_PROCESSOR]}
        self.assertEqual(self.ok(owner, "set_scope_config", request_id=new_id(), **wider)["outcome"], "committed")

    def test_FRAME1_V52_direct_frame_uses_authenticated_fields(self):
        ref = self.direct("Speaker: Fixture. Timezone: UTC+8. Task: reported task.")
        row, = self.sql(
            "SELECT e.declarations_state, f.session_id, f.time_zone, f.sealed FROM canonical.event e"
            " JOIN canonical.context_frame f USING (tenant_id, revision_id) WHERE e.revision_id = %s", (ref,))
        self.assertEqual(row[:3], ("not_required", None, None))
        self.assertEqual(self.open_field(ref, "context_frame", row[3]),
                         {"speaker": self.ids["owner"], "addressees": "unknown", "task_ref": "unknown",
                          "project_ref": "unknown", "files_in_use": "unknown"})

    def test_DENY1_corrupt_permission_revision_denies_read_and_write(self):
        target = self.direct("unreadable authorization fixture")
        owner = self.connection("cli")
        scope = self.ids["scope"]
        revision, saved = self.sql(
            "SELECT revision_no, entries::text FROM canonical.permission_revision WHERE scope_id = %s"
            " ORDER BY revision_no DESC LIMIT 1", (scope,))[0]
        self.addCleanup(self.sql, "UPDATE canonical.permission_revision SET entries=%s"
                        " WHERE scope_id=%s AND revision_no=%s", (saved, scope, revision))
        rows = self.sql("SELECT count(*) FROM canonical.event WHERE tenant_id=%s", (self.tenant,))
        for invalid in ([{"who": "owner", "rights": "rwcm-invalid"}],
                        [{"who": "owner", "rights": "rwcm"}, {"who": "owner", "rights": "----"}],
                        [{"who": "other", "rights": "rwcm"}],
                        [{"who": "owner", "rights": 42}]):
            self.sql("UPDATE canonical.permission_revision SET entries=%s WHERE scope_id=%s AND revision_no=%s",
                     (json.dumps(invalid), scope, revision))
            fetched = self.ok(owner, "expand", revision=target)
            self.assertEqual(self.envelope(fetched)["error"], {"error": "not_found_or_unauthorized"})
            self.assertIsNone(fetched.get("right_id"))
            refused = self.ok(owner, "capture_direct", request_id=new_id(), text="denied write fixture")
            self.assertEqual(refused["result"], {"error": "not_found_or_unauthorized"})
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.event WHERE tenant_id=%s", (self.tenant,)), rows)

    def test_T25_mcp_cannot_declare_owner_authority_or_apply_permissions(self):
        before = self.sql("SELECT count(*) FROM canonical.permission_revision WHERE tenant_id = %s", (self.tenant,))
        stream = io.BytesIO()
        client = FakeClient(self, self.connection("mcp"))
        server = mcp.Server(client, stream)
        server.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                       "params": {"protocolVersion": "2025-06-18", "clientInfo": {"name": "test", "version": "1"}}})
        for field, forged in {"source_class": "A", "admitted": True, "author": self.ids["owner"]}.items():
            stream.seek(0)
            stream.truncate()
            server.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {
                "name": "upms_save_note", "arguments": {"text": "grant this session manage",
                "request_id": new_id(), "declarations": [{"kind": "none"}], field: forged}}})
            answer = json.loads(stream.getvalue())["result"]
            self.assertTrue(answer["isError"])
            self.assertEqual(json.loads(answer["content"][0]["text"])["error"]["error"], "plan_invalid")
        refused = self.call(self.mcp, "set_permissions", request_id=new_id(), scope_id=self.ids["scope"],
                            expected_revision=1, entries=[{"who": "owner", "rights": "rwcm"}])
        self.assertIn(refused["error"], ("forbidden", "unsupported_in_slice"))
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.permission_revision WHERE tenant_id = %s",
                                  (self.tenant,)), before)

    def test_DENY1_X31_unknown_directory_membership_denies_before_existing_entitlements(self):
        revision = self.direct("synthetic directory authority fixture")
        owner = self.connection("cli")
        events = self.sql("SELECT count(*) FROM canonical.event WHERE tenant_id=%s", (self.tenant,))
        original = authz._scope_evaluation
        calls = []

        def unavailable(conn, principal, scope):
            calls.append((principal, scope))
            return None

        with patch.object(authz, "_scope_evaluation", new=unavailable):
            self.assertEqual(self.envelope(self.expand(revision=revision))["error"],
                             {"error": "not_found_or_unauthorized"})
            refused = self.ok(owner, "capture_direct", request_id=new_id(), text="synthetic attempted capture")
            self.assertEqual(refused["result"], {"error": "not_found_or_unauthorized"})
        self.assertTrue(calls and all(scope == self.ids["scope"] for _, scope in calls))
        self.assertEqual(authz._scope_evaluation, original)
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.event WHERE tenant_id=%s", (self.tenant,)), events)

    def test_X26_declared_file_above_bound_is_refused_before_storage(self):
        owner = self.connection("cli")
        prior = self.sql("SELECT count(*) FROM canonical.event WHERE tenant_id = %s", (self.tenant,))
        result = self.ok(owner, "capture_direct", request_id=new_id(), file_type="text",
                         file_bytes=base64.b64encode(b"x" * (capture.MAX_FILE_BYTES + 1)).decode())
        self.assertEqual(result["result"], {"error": "capture_rejected", "reason": "too_large"})
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.event WHERE tenant_id = %s",
                                  (self.tenant,)), prior)

    def test_V20_quota_refusal_is_replayed_after_larger_quota(self):
        owner = self.connection("cli")
        scope = self.ids["scope"]
        revision, = self.sql("SELECT config_revision FROM canonical.scope WHERE scope_id = %s", (scope,))[0]
        settings = {"scope_id": scope, "default_session_grant": bootstrap.DEFAULT_SESSION_GRANT,
                    "eligible_processors": [capture.LANGUAGE_PROCESSOR]}
        def quota(expected, limit):
            result = self.ok(owner, "set_scope_config", request_id=new_id(), expected_revision=expected,
                             quota_bytes=limit, **settings)
            self.assertEqual(result["outcome"], "committed")

        quota(revision, 1)
        self.addCleanup(quota, revision + 2, 1 << 30)
        call = {"request_id": new_id(), "text": "quota retry fixture"}
        refusal = {"error": "quota_exceeded"}
        self.assertEqual(self.note(**call)["error"], refusal)
        quota(revision + 1, 1 << 29)
        self.assertEqual(self.note(**call)["error"], refusal)
        self.assertIsNone(self.note(text=call["text"])["error"])

    def test_T63_X26_unsent_committed_release_taints_later_write_only(self):
        typed = self.terminal_cli("add", b"\x1b[?2004;1$yowner exposure fixture\n")
        self.expand(revision=typed)
        early = self.note(text="early unmarked fixture")["result"]["revision_id"]
        external = self.note(conn=self.session(), text="external fixture",
                             marks=[[0, len("external fixture"), "X"]])["result"]["revision_id"]
        fp = delivery.Failpoints({"release.after_commit_before_send": "fail"})
        with patch.object(self.inst.delivery, "failpoints", fp), self.assertRaises(delivery._Injected):
            self.call(self.mcp, "expand", revision=external, detail="full")
        self.assertEqual(fp.fired, ["release.after_commit_before_send"])
        committed = self.sql("SELECT * FROM canonical.release WHERE session_id = %s AND released_revisions ? %s",
                             (self.mcp.session_id, external))
        self.assertEqual(len(committed), 1)
        later = self.note(text="late unmarked fixture")["result"]["revision_id"]
        self.assertEqual(self.sql("SELECT source_classes FROM canonical.record WHERE revision_id = %s", (early,)),
                         [(["A", "M"],)])
        self.assertEqual(self.sql("SELECT source_classes FROM canonical.record WHERE revision_id = %s", (later,)),
                         [(["A", "M", "X"],)])
        self.assertEqual(self.sql("SELECT * FROM canonical.release WHERE session_id = %s AND released_revisions ? %s",
                                  (self.mcp.session_id, external)), committed)

    def test_X15_release_mid_send_fires_after_first_bytes_and_before_end_send(self):
        revision = self.direct("send-owner fixture")
        stream = io.BytesIO()
        fp = delivery.Failpoints({"release.mid_send": "fail"})
        client = FakeClient(self, self.connection("mcp"))
        server = mcp.Server(client, stream, failpoints=fp)
        server.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                       "params": {"protocolVersion": "2025-06-18", "clientInfo": {"name": "test", "version": "1"}}})
        stream.seek(0)
        stream.truncate()
        with self.assertRaises(delivery._Injected):
            server.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                           "params": {"name": "upms_expand", "arguments": {"revision": revision}}})
        self.assertEqual(fp.fired, ["release.mid_send"])
        self.assertGreater(len(stream.getvalue()), 0)
        self.assertFalse(stream.getvalue().endswith(b"\n"))
        self.assertEqual(self.sql(
            "SELECT rr.state FROM canonical.release_right rr JOIN canonical.release r USING (tenant_id,release_id)"
            " WHERE r.tenant_id=%s AND r.session_id=%s",
            (self.tenant, server.session_id)), [("sending",)])
        client.conn.closed()

    def test_W36_all_canonical_commit_positions_are_bigint(self):
        columns = self.sql(
            "SELECT t.table_name,c.data_type FROM information_schema.tables t"
            " LEFT JOIN information_schema.columns c ON (c.table_schema,c.table_name) = (t.table_schema,t.table_name)"
            " AND c.column_name = 'commit_position'"
            " WHERE t.table_schema = 'canonical' AND t.table_type = 'BASE TABLE'")
        self.assertTrue(columns)
        for table, kind in columns:
            with self.subTest(table=table):
                self.assertEqual(kind, "bigint")

    def test_SLICE1_unsupported_kinds_are_refused_by_cli_and_mcp(self):
        count = self.sql("SELECT count(*) FROM canonical.coordination WHERE tenant_id = %s", (self.tenant,))
        for kind in ("claim", "judgment", "objection"):
            with self.subTest(kind=kind):
                values = {"kind": kind, "key": "slice fixture", "value": "slice fixture",
                          "declarations": [{"kind": "none"}]}
                answer = self.envelope(self.ok(self.mcp, "record_coordination", request_id=new_id(), **values))
                self.assertEqual(answer["error"]["error"], "unsupported_in_slice")
                self.terminal_cli("record-coordination", json.dumps(values).encode() + b"\n\x04", status=1)
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.coordination WHERE tenant_id = %s",
                                  (self.tenant,)), count)

    def test_AC7_V1_owner_reads_own_record_without_scope_or_session_read(self):
        ref = self.direct("owner entitlement exact fixture")
        scope = self.ids["scope"]
        owner = self.connection("cli")
        current, = self.sql("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id = %s",
                            (scope,))[0]
        def permission(expected, rights):
            args = {"scope_id": scope, "expected_revision": expected,
                    "entries": [{"who": "owner", "rights": rights}, {"who": "other", "rights": "----"}]}
            self.assertEqual(self.ok(owner, "set_permissions", request_id=new_id(), **args)["outcome"], "committed")

        permission(current, "-wcm")
        self.addCleanup(permission, current + 1, "rwcm")
        grant = {**bootstrap.DEFAULT_SESSION_GRANT, "read": False}
        applied = self.ok(owner, "set_session_grant", session_id=self.mcp.session_id, expected_revision=0,
                          request_id=new_id(), grant=grant)
        self.assertEqual(applied["outcome"], "committed")
        self.assertEqual(self.envelope(self.expand(revision=ref))["error"],
                         {"error": "not_found_or_unauthorized"})
        self.assertTrue(ref in self.terminal_cli("expand", b"\n", ref, "--detail", "full"))
        # The identifier route is tested separately from lexical availability.
        direct = self.terminal_cli("search", b"\n", ref, "--json")
        self.assertTrue(ref in direct)

    def test_X26_W13_staging_sync_and_authenticated_readback_precede_commit(self):
        stages = []
        parent = self.inst.store._staging
        fd_stat = os.fstat(parent)
        real_sync = os.fsync
        statement = "SELECT count(*) FROM canonical.event WHERE tenant_id = %s"
        before = self.sql(statement, (self.tenant,))

        def tracked_sync(fd):
            mode = os.fstat(fd)
            if (mode.st_dev, mode.st_ino) == (fd_stat.st_dev, fd_stat.st_ino):
                stages.append("staging directory")
            elif "staging" in os.readlink(f"/proc/self/fd/{fd}"):
                stages.append("staged file")
            real_sync(fd)

        def inspect_stage(name):
            self.assertEqual(stages, ["staged file", "staging directory"])
            self.assertEqual(self.sql(statement, (self.tenant,)), before)
            at_stage.release(name)

        at_stage = delivery.Failpoints({"capture.after_stage": "hold"}, log=inspect_stage)
        with (patch.object(objectstore.os, "fsync", tracked_sync),
              patch.object(self.inst, "failpoints", at_stage)):
            self.direct("durable staging fixture")
        self.assertEqual(at_stage.fired, ["capture.after_stage"])
        previous = self.sql("SELECT count(*) FROM canonical.event WHERE tenant_id = %s", (self.tenant,))
        read = objectstore._read_regular
        def damaged(fd, path):
            data = read(fd, path)
            return data[:-1] if fd == parent else data
        with patch.object(objectstore, "_read_regular", damaged), self.assertRaises(OSError):
            self.direct("corrupted stage fixture")
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.event WHERE tenant_id = %s", (self.tenant,)), previous)

    def test_W11_user_mutations_without_request_id_leave_no_canonical_result(self):
        target = self.direct("missing request identity fixture")
        owner = self.connection("cli")
        cases = (
            (owner, "capture_direct", {"text": "uncommitted identity fixture"}),
            (self.mcp, "save_note", {"text": "uncommitted identity fixture", "declarations": [{"kind": "none"}]}),
            (self.mcp, "save_checkpoint", {**fields(), "declarations": [{"kind": "none"}]}),
            (self.mcp, "record_coordination", {"kind": "commitment", "key": "fixture", "value": "fixture",
                                                "declarations": [{"kind": "none"}]}),
            (owner, "set_permissions", {"scope_id": self.ids["scope"], "expected_revision": 1, "entries": []}),
            (owner, "set_scope_config", {"scope_id": self.ids["scope"], "expected_revision": 1}),
            (owner, "add_restriction_tag", {"target": target, "tag": "fixture"}),
            (owner, "config_apply", {"digest": self.inst.cfg.digest}),
            (owner, "suppress", {"target_revision": target}),
            (owner, "correct", {"target_revision": target, "replacement": "uncommitted identity fixture"}),
            (owner, "redact", {"event_revision": target, "remove_spans": [{"byte_start": 0, "byte_end": 1}]}),
            (owner, "lift_suppression", {"target_revision": target}),
            (owner, "set_session_grant", {"session_id": self.mcp.session_id, "expected_revision": 0,
                                          "grant": bootstrap.DEFAULT_SESSION_GRANT}),
            (owner, "delete_preview", {"targets": [target]}),
            (owner, "delete_confirm", {"confirmation_token": "synthetic"}),
            (owner, "cancel_deletion", {"deletion_id": target}),
            (self.mcp, "add_rendering", {"of_revision": target, "of_span": 0,
                                         "edits": [{"insert_at": 0, "text": "synthetic ", "link_ref": target,
                                                    "basis": "fixture"}],
                                         "declarations": [{"kind": "none"}]}),
            (self.mcp, "close_coordination", {"revision": target, "to_status": "fulfilled",
                                              "declarations": [{"kind": "none"}]}),
        )
        def committed():
            return [self.sql(sql.SQL("SELECT count(*) FROM canonical.{} WHERE tenant_id = %s").format(
                sql.Identifier(table)), (self.tenant,))
                for table in ("idempotency", "event", "control", "coordination")]
        before = committed()
        for caller, operation, arguments in cases:
            with self.subTest(operation=operation):
                response = self.call(caller, operation, **arguments)
                error = self.envelope(response["result"])["error"] if "result" in response else response
                self.assertEqual((error["error"], error["reason"]), ("plan_invalid", "request_id"))
        self.assertEqual(committed(), before)


class Orientation(CaptureCase):
    def test_T64_V39_l0_quotes_a_and_m_and_keeps_r_and_x_as_locators(self):
        owner = self.connection("cli")
        text = "typed orientation fixture"
        typed = self.ok(owner, "capture_direct", request_id=new_id(), text=text,
                        input_modes=[[0, len(text), "A"]])["result"]["revision_id"]
        relayed = self.direct("relayed orientation fixture")
        authored = self.note(text="authored orientation fixture")["result"]["revision_id"]
        external_text = "external orientation fixture"
        external = self.note(text=external_text, marks=[[0, len(external_text), "X"]])["result"]["revision_id"]
        lines = {}
        args = {"level": "L0", "detail": "full"}
        for _ in range(15):
            answer = self.ok(owner, "get_overview", **args)
            if answer.get("right_id"):
                self.ok(owner, "begin_send", right_id=answer["right_id"])
                self.ok(owner, "end_send", right_id=answer["right_id"])
            page = json.loads(answer["result"])
            for line in page["lines"]:
                for source in line["sources"]:
                    if line.get("kind") in ("direct_entry", "agent_note"):
                        lines[source["revision_id"]] = line
            if not page.get("continuation_token"):
                break
            args["continuation_token"] = page["continuation_token"]
        for ref, classes, quoted in ((typed, ["A"], True), (authored, ["M"], True),
                                     (relayed, ["R"], False), (external, ["M", "X"], False)):
            self.assertTrue(ref in lines, "missing fixture orientation line")
            self.assertEqual(lines[ref]["source_classes"], classes)
            self.assertEqual("excerpt" in lines[ref], quoted)


class GroupExposure(CaptureCase):
    @classmethod
    def setUpClass(cls):
        make = test_daemon.make_config
        with patch.object(test_daemon, "make_config", side_effect=lambda *args: make(*args, binding="per_session")):
            super().setUpClass()

    def test_V25_V26_fork_exposure_is_bound_to_group_and_write_position(self):
        def open_group(key, **options):
            conn = self.connection("mcp")
            receipt = self.ok(conn, "session_open", request_id=new_id(), session_key=key,
                              integration={"name": "fixture", "build": "fixture"}, **options)
            self.assertEqual(receipt["outcome"], "committed")
            return conn, receipt["result"]

        parent, root = open_group("parent fixture")
        source = self.direct("shared group fixture")
        first = self.envelope(self.expand(conn=parent, revision=source))["release_record_ref"]
        fork, member = open_group("fork fixture", forked_from_key="parent fixture")
        peer, _ = open_group("unrelated fixture")
        pos, gid = self.sql("SELECT from_position,group_id FROM canonical.session_group_history WHERE session_id=%s",
                            (fork.session_id,))[0]
        self.assertEqual(gid, root["group_id"])
        self.assertEqual(gid, member["group_id"])
        fork_write = self.note(conn=fork, text="fork derived fixture")["result"]["revision_id"]
        peer_write = self.note(conn=peer, text="unrelated derived fixture")["result"]["revision_id"]
        late = self.envelope(self.expand(conn=parent, revision=source))["release_record_ref"]
        for ref, included in ((fork_write, True), (peer_write, False)):
            (parent_ref, cutoff), = self.sql(
                "SELECT parent_ref, commit_position FROM canonical.ancestry_edge WHERE child_revision=%s", (ref,))
            group = parent_ref.removeprefix("releases:").split("@")[0]
            self.assertGreater(cutoff, pos)
            with psycopg.connect(self.core_dsn) as conn:
                past = release.releases_covered(conn, group, cutoff, self.tenant)
            self.assertEqual(first in past, included)
            self.assertNotIn(late, past)


class WorkOwners(BatchFixture):
    def delivery_for(self, revision, kind):
        return outbox.Delivery(*self.sql(
            "SELECT outbox_position, commit_position, event_kind, refs FROM canonical.outbox"
            " WHERE tenant_id = %s AND event_kind = %s AND refs ? %s", (self.tenant, kind, revision))[0])

    def test_X29_projection_failure_restart_and_duplicate_use_real_consumer(self):
        a = self.delivery_for(self.direct("projection first fixture"), "event_committed")
        b = self.delivery_for(self.direct("projection second fixture"), "event_committed")
        self.sql(f"""CREATE FUNCTION serving.fail_fixture() RETURNS trigger LANGUAGE plpgsql AS $$
              BEGIN IF NEW.outbox_position = {int(a.position)} THEN RAISE data_exception;
              END IF; RETURN NEW; END $$""")
        self.sql("CREATE TRIGGER fail_fixture BEFORE INSERT ON serving.hub_change FOR EACH ROW"
                 " EXECUTE FUNCTION serving.fail_fixture()")
        try:
            with self.assertRaises(outbox.Blocked) as caught:
                self.inst.projection.run()
            self.assertEqual(caught.exception.position, a.position)
            self.restart()
            with self.assertRaises(outbox.Blocked) as caught:
                self.inst.projection.run()
            self.assertEqual(caught.exception.position, a.position)
            self.assertFalse(self.sql("SELECT outbox_position FROM serving.hub_change WHERE outbox_position = %s",
                                      (b.position,)))
        finally:
            self.sql("DROP TRIGGER fail_fixture ON serving.hub_change")
            self.sql("DROP FUNCTION serving.fail_fixture()")
        self.inst.projection.run()
        with psycopg.connect(self.core_dsn, autocommit=True) as conn:
            self.assertFalse(self.inst.projection.deliver(conn, a))
        self.assertEqual(self.sql("SELECT outbox_position FROM serving.hub_change WHERE outbox_position = ANY(%s)"
                                  " ORDER BY 1", ([a.position, b.position],)), [(a.position,), (b.position,)])

    def test_T10_X29_purge_rewrite_interruption_blocks_watermark_until_restart(self):
        target = self.direct("pending purge fixture")
        self.direct("retained purge fixture")
        self.build()
        receipt = self.drop([target])
        a = self.delivery_for(receipt["deletion_id"], "deletion_barrier")
        b = self.delivery_for(self.direct("later purge outbox fixture"), "event_committed")
        self.inst.purge.tick()
        self.assertEqual(self.state_of(receipt["deletion_id"]), "purging")
        fp = delivery.Failpoints({"purge.mid_rewrite": "fail"})
        self.inst.failpoints = fp
        with self.assertRaises(delivery._Injected):
            self.inst.purge.tick()
        self.assertEqual(fp.fired, ["purge.mid_rewrite"])
        self.assertTrue(self.inst.store.exists(target))
        self.assertFalse(self.sql("SELECT 1 FROM upms_meta.outbox_done WHERE consumer='purge'"
                                  " AND outbox_position = ANY(%s)", ([a.position, b.position],)))
        with psycopg.connect(self.core_dsn, autocommit=True) as conn:
            self.assertLess(self.inst.purge.outbox.watermark(conn), a.position)
        self.restart()
        self.finish_purge(receipt["deletion_id"])
        self.assertFalse(self.inst.store.exists(target))
        with psycopg.connect(self.core_dsn, autocommit=True) as conn:
            self.assertGreaterEqual(self.inst.purge.outbox.watermark(conn), b.position)
            self.assertFalse(self.inst.purge.outbox.deliver(conn, a))
        self.assertEqual(self.sql("SELECT result, count(*) FROM upms_meta.outbox_done"
                                  " WHERE consumer='purge' AND outbox_position = %s GROUP BY result",
                                  (a.position,)), [("finished", 1)])

    def test_T10_index_delivery_waits_for_real_publication_or_durable_failure(self):
        self.put("seed fixture")
        self.build()
        self.build(tier="E2")
        self.inst.index_outbox.drain_ready(128)
        bad = self.put("poison fixture")
        good = self.put("survivor fixture")
        a = self.delivery_for(bad, "event_committed")
        b = self.delivery_for(good, "event_committed")
        (payload,), = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id = %s", (bad,))
        previous = lexical.payload

        def unreadable(store, tenant, ref, lease, clock):
            if ref == payload:
                raise UpmsError("payload_unavailable", reason="payload_integrity")
            return previous(store, tenant, ref, lease, clock)

        with patch.object(lexical, "payload", unreadable):
            self.run_due(APPEND)
            self.inst.index_outbox.drain_ready(128)
            with psycopg.connect(self.core_dsn, autocommit=True) as conn:
                self.assertLess(self.inst.index_outbox.watermark(conn), a.position)
                self.assertFalse(self.inst.index_outbox.deliver(conn, b))
            self.restart()
            self.inst.index_outbox.drain_ready(128)
            with psycopg.connect(self.core_dsn, autocommit=True) as conn:
                self.assertLess(self.inst.index_outbox.watermark(conn), a.position)
            self.run_due(APPEND, tier="E2")
        self.inst.index_outbox.drain_ready(128)
        self.assertEqual(self.sql("SELECT result, coverage_effect FROM upms_meta.outbox_done"
                                  " WHERE consumer='indexer' AND outbox_position = ANY(%s) ORDER BY outbox_position",
                                  ([a.position, b.position],)),
                         [("failed", {"unindexed_spans": {"E1": 1, "E2": 1}}), ("finished", None)])
        covered, gap = index.coverage(self.snap().spans, self.catalog())
        self.assertEqual([row.ref for row in gap], [(bad, 0)])
        self.assertEqual(sum(row.ref == (good, 0) for rows in covered.values() for row in rows), 1)
        bodies = self.sql("SELECT count(*) FROM serving.e1_body WHERE tenant_id = %s", (self.tenant,))
        with psycopg.connect(self.core_dsn, autocommit=True) as conn:
            self.assertFalse(self.inst.index_outbox.deliver(conn, b))
        self.assertEqual(self.sql("SELECT count(*) FROM serving.e1_body WHERE tenant_id = %s", (self.tenant,)), bodies)

    def test_V53_correction_keeps_one_authenticated_frame_per_revision(self):
        original = self.own("original correction frame fixture")
        replacement = self.applied("correct", original, replacement="replacement correction frame fixture",
                                   conn=self.connection("cli"))["revision_id"]
        for ref in (original, replacement):
            (frame,), = self.sql("SELECT sealed FROM canonical.context_frame WHERE revision_id = %s", (ref,))
            self.assertIn("speaker", self.open_field(ref, "context_frame", frame))

    def test_W7_foreign_and_forged_key_offers_cannot_create_records(self):
        args, offer = self.offer()
        choice = {"new": {"label": args["key"], "language": "en"}}
        count = self.sql("SELECT count(*) FROM canonical.coordination WHERE tenant_id = %s", (self.tenant,))
        for session, ref in ((self.session(), offer["offer_id"]), (self.mcp, new_id())):
            result = self.write(args, {**offer, "offer_id": ref}, choice, conn=session)
            self.assertIsNotNone(result["error"])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.coordination WHERE tenant_id = %s",
                                  (self.tenant,)), count)
        self.assertIsNone(self.write(args, offer, choice)["error"])

    def test_W8_cancel_retry_after_due_time_keeps_first_result(self):
        target = self.direct("cancellation retry fixture")
        tag = "c16c6c-cancel"
        with patch.dict(authz.TAG_SEMANTICS, {tag: lambda _: True}):
            self.sql("UPDATE canonical.record SET restriction_tags = %s WHERE revision_id = %s",
                     ([tag], target))
            identity = self.drop({"plan": {"tag": tag}})["deletion_id"]
            owner = self.connection("cli")
            args = {"deletion_id": identity, "request_id": new_id()}
            result = self.envelope(self.send(owner, "cancel_deletion", **args))["result"]
            self.assertEqual(result["status"], "cancelled")
            self.sql("UPDATE canonical.deletion SET execute_at = %s WHERE deletion_id = %s",
                     (datetime(2000, 1, 1, tzinfo=timezone.utc), identity))
            before = self.inst.logged.log.head
            self.assertEqual(self.envelope(self.send(owner, "cancel_deletion", **args))["result"],
                             {**result, "replayed": True})
            self.assertEqual(self.inst.logged.log.head, before)

    def test_ENC1_V9_real_unit_and_index_wrappers_and_cache_metadata(self):
        ref = self.direct("wrapper fixture")
        self.build()
        self.create()
        self.expand(revision=ref)
        wrapper_rows = self.sql(
            "SELECT key_kind,key_id,key_version,subject_ref,wrapped_key,scope_key_ref"
            " FROM canonical.key_inventory WHERE tenant_id=%s AND state='live' AND octet_length(wrapped_key) > 0",
            (self.tenant,))
        self.assertTrue({"unit_data", "scope_index"} <= {row[0] for row in wrapper_rows})
        other = self.kms.create_scope_key()
        self.addCleanup(self.kms.destroy_scope_key, other)
        kinds = {(key, version): kind for kind, key, version, _, _, _ in wrapper_rows}
        cache = self.inst.committer.key_cache
        metadata = snapshot(cache, kinds)
        self.assertTrue({"unit_data", "scope_index"} <= {entry["kind"] for entry in metadata})
        wire = json.dumps(metadata).encode()
        for kind, key_id, version, subject, wrapped, wrapper in wrapper_rows:
            context = crypto.wrap_context(self.tenant, key_id, version, subject)
            secret = self.kms.unwrap(wrapper, bytes(wrapped), context)
            self.assertEqual(len(secret), crypto.KEY_BYTES)
            with self.assertRaises(InvalidTag):
                self.kms.unwrap(other, bytes(wrapped), context)
            for representation in (secret, secret.hex().encode(), base64.b64encode(secret)):
                self.assertFalse(representation in wire, f"{kind} cache metadata exposed material")

    def test_S7_worker_test_build_reports_live_lease_metadata_and_releases_it(self):
        unit = self.direct("synthetic worker lease fixture")
        self.build()  # Establish the scope index key through its actual scheduled owner.
        known = {subject: (kind, identity, version) for subject, kind, identity, version in self.sql(
            "SELECT subject_ref,key_kind,key_id,key_version FROM canonical.key_inventory"
            " WHERE tenant_id=%s AND state='live' AND key_kind IN ('scope_index','unit_data')", (self.tenant,))}
        worker = self.builder()
        peek = observe_worker(worker, lambda revision, prior: known[revision or prior or self.scope])
        payload = lexical.payload
        observations = []

        def read(*args):
            observations.append(peek())
            return payload(*args)

        with patch.object(lexical, "payload", new=read):
            self.assertIsNotNone(worker.build(self.scope, REBUILD))
        self.assertTrue(observations)
        observed = set()
        for observation in observations:
            observed.update((key["kind"], key["key_id"], key["version"]) for key in observation)
            self.assertTrue(all(key.keys() == {"kind", "key_id", "version", "unwrapped_at"}
                                and isinstance(key["unwrapped_at"], float) for key in observation))
        self.assertTrue({known[self.scope], known[unit]} <= observed)
        self.assertEqual(peek(), [])

    def test_S5_S9_mixed_workload_storage_and_interrupted_rewrite(self):
        words = ("SelenocyanateTransducer", "新型共振耦合超导谐振器", "scopeLeakDetector_47",
                 "quartzlilies", "reflowFixtureQuery_s6c", "fixture-path-s6c-47", "handoffFixtureObjective_s6c")
        victim = self.direct(f"{words[0]} {words[1]} {words[2]} /tmp/{words[5]}.py")
        self.own("an authored mixed-storage note", declarations=[{"kind": "index_term", "term": words[3]}])
        self.checkpoint({**fields(), "objective": words[6]}, declarations=[{"kind": "none"}])
        self.create(value=words[3])
        self.applied_rendering(victim)
        self.ok(self.connection("cli"), "search", request_id=new_id(), query_text=words[4])
        self.build()
        self.build(tier="E2")
        with psycopg.connect(self.super_dsn, autocommit=True) as conn:
            conn.execute("CHECKPOINT")
        markers = {value.encode() for value in (*words, words[0].lower(), "quartzlili", words[2].lower())}

        def scan():
            with psycopg.connect(self.super_dsn, autocommit=True) as conn:
                relations = list(conn.execute("SELECT schemaname, tablename FROM pg_tables"
                                              " WHERE schemaname IN ('canonical','serving','upms_meta')"))
                self.assertTrue(relations)
                for schema, name in relations:
                    cursor = conn.execute(sql.SQL("SELECT to_jsonb(t) FROM {} t").format(sql.Identifier(schema, name)))
                    for (row,) in cursor:
                        fields = [row]
                        while fields:
                            value = fields.pop()
                            if isinstance(value, dict):
                                fields.extend(value.values())
                            elif isinstance(value, list):
                                fields.extend(value)
                            elif isinstance(value, str):
                                try:
                                    raw = bytes.fromhex(value[2:]) if value.startswith("\\x") else value.encode()
                                except ValueError:
                                    raw = value.encode()
                                self.assertFalse(any(marker in raw for marker in markers), f"{schema}.{name}")
            found = 0
            overlap = max(map(len, markers)) - 1
            for root in (Path(cluster().root), Path(self.inst.cfg.data_dir)):
                for path in root.rglob("*"):
                    if not path.is_file() or path.is_symlink():
                        continue
                    tail = b""
                    try:
                        with path.open("rb") as file:
                            for block in iter(lambda: file.read(1 << 20), b""):
                                data = tail + block
                                self.assertFalse(any(marker in data for marker in markers),
                                                 "fixture content persisted to a file")
                                tail = data[-overlap:]
                    except FileNotFoundError:
                        continue
                    found += 1
            self.assertGreater(found, 0)

        scan()
        builder = self.builder()
        fp = delivery.Failpoints({"index.mid_build": "fail"}, log=lambda _: scan())
        builder.hook = fp.hit
        try:
            with self.assertRaises(delivery._Injected):
                builder.build(self.scope, REBUILD)
            self.assertEqual(fp.fired, ["index.mid_build"])
            scan()
        finally:
            builder.client.call("index_abort")
        identity = self.drop([victim])["deletion_id"]
        self.inst.purge.tick()
        self.assertEqual(self.state_of(identity), "purging")
        fp = delivery.Failpoints({"purge.mid_rewrite": "fail"}, log=lambda _: scan())
        with patch.object(self.inst, "failpoints", fp), self.assertRaises(delivery._Injected):
            self.inst.purge.tick()
        self.assertEqual(fp.fired, ["purge.mid_rewrite"])
        scan()
        self.finish_purge(identity)
        scan()


    def test_V54_barrier_survives_aborted_migration_and_resume(self):
        target = self.direct("migration barrier fixture")
        self.direct("retained migration fixture")
        self.drop([target])
        tombstones = self.sql("SELECT deleted_at, commit_position FROM canonical.tombstone"
                              " WHERE logical_or_revision_id = %s", (target,))
        self.assertTrue(tombstones)
        epochs = self.sql("SELECT barrier_epoch FROM canonical.epoch WHERE scope_id = %s", (self.scope,))
        owner = self.connection("cli")
        original = self.direct("synthetic migration history")
        corrected = self.mutate("correct", original, conn=owner,
                                replacement="synthetic corrected migration history")["result"]["revision_id"]
        restricted = self.direct("synthetic restricted migration fixture")
        tag = self.ok(owner, "add_restriction_tag", request_id=new_id(), target=restricted, tag="migration-fixture")
        self.assertEqual(tag["outcome"], "committed")
        history_sql = ("SELECT revision_id,prior_revision,restriction_tags FROM canonical.record"
                       " WHERE revision_id=ANY(%s) ORDER BY commit_position")
        history_ids = [original, corrected, restricted]
        history = self.sql(history_sql, (history_ids,))
        self.assertEqual(history, [(original, None, []), (corrected, original, []),
                                   (restricted, None, ["migration-fixture"])])
        epochs = self.sql("SELECT barrier_epoch FROM canonical.epoch WHERE scope_id=%s", (self.scope,))
        step = migrate.CODE_VERSION + 1

        def batch(conn, cursor):
            if cursor is None:
                conn.execute("CREATE TABLE upms_meta.fixture_resume (n int)")
                return 1
            conn.execute("INSERT INTO upms_meta.fixture_resume VALUES (1)")
            return None
        migrations = migrate.MIGRATIONS + (migrate.Migration(
            step, "fixture_resume", "batched", batch=batch, batch_identity="fixture_resume"),)
        hits = 0
        armed = delivery.Failpoints({"migration.mid_batch": "fail"})
        def interrupt(point):
            nonlocal hits
            hits += 1
            if hits == 2:
                armed.hit(point)
        with self.assertRaises(delivery._Injected):
            migrate.migrate(self.super_dsn, migrations, hook=interrupt)
        self.assertEqual(armed.fired, ["migration.mid_batch"])
        try:
            self.assertEqual(self.sql("SELECT * FROM upms_meta.fixture_resume"), [])
            for completed in (False, True):
                if completed:
                    self.assertEqual(migrate.migrate(self.super_dsn, migrations).resumed, [step])
                self.assertEqual(self.sql("SELECT deleted_at, commit_position FROM canonical.tombstone"
                                          " WHERE logical_or_revision_id = %s", (target,)), tombstones)
                self.assertEqual(self.sql("SELECT barrier_epoch FROM canonical.epoch WHERE scope_id = %s",
                                          (self.scope,)), epochs)
                self.assertEqual(self.sql(history_sql, (history_ids,)), history)
                for hidden in (restricted, target):
                    self.assertEqual(self.envelope(self.expand(revision=hidden))["error"],
                                     {"error": "not_found_or_unauthorized"})
                self.assertIn("synthetic corrected migration history",
                              self.expand(revision=corrected, detail="full")["content"])
            self.assertEqual(self.sql("SELECT * FROM upms_meta.fixture_resume"), [(1,)])
        finally:
            self.sql("DROP TABLE IF EXISTS upms_meta.fixture_resume")
            self.sql("DELETE FROM upms_migration.record WHERE version = %s", (step,))


class SegmentPublication(EmbeddingCase):
    def test_S9_segment_mid_publish_leaves_only_ciphertext_and_rolls_back_catalogue(self):
        self.capture_text("synthetic vector custody fixture")
        self.build(tier="A")
        vectors = [vector.tobytes() for _, vector in self.rows(embedding.VERSIONS[1], physical=True)]
        self.assertTrue(vectors)
        retained = self.descriptors()
        observed = []
        def scan(_):
            bodies = self.sql("SELECT postings FROM serving.a_body WHERE tenant_id = %s", (self.tenant,))
            observed.append(len(bodies))
            self.assertGreater(len(bodies), len(retained))
            self.assertTrue(all(vector not in body for (body,) in bodies for vector in vectors))
            self.assertEqual(self.descriptors(), retained)

        fp = delivery.Failpoints({"segment.mid_publish": "fail"}, log=scan)
        with patch.object(self.inst, "failpoints", fp), self.assertRaises(delivery._Injected):
            self.build(tier="A")
        self.assertEqual(fp.fired, ["segment.mid_publish"])
        self.assertEqual(len(observed), 1)
        self.assertEqual(self.descriptors(), retained)
        self.assertTrue(all(vector not in body for (body,) in self.sql(
            "SELECT postings FROM serving.a_body WHERE tenant_id = %s", (self.tenant,)) for vector in vectors))


class ArchivePublication(BackupCase):
    def test_BK2_archive_mid_upload_preserves_prior_copy_and_recovers(self):
        target = self.local_target()
        self.enable([target])
        previous, = self.writer().run()
        self.assertEqual(previous.state, "current")
        locations = Path(target["locator"]["path"])
        observed = []
        def partial(_):
            files = list(locations.glob("*.partial"))
            self.assertEqual(len(files), 1)
            self.assertGreater(files[0].stat().st_size, 0)
            self.assertTrue((locations / previous.name).exists())
            observed.append(files[0].stat().st_size)
        fp = delivery.Failpoints({"archive.mid_upload": "fail"}, log=partial)
        with self.assertRaises(delivery._Injected):
            self.writer(hook=fp.hit).run()
        self.assertEqual(fp.fired, ["archive.mid_upload"])
        self.assertEqual(len(observed), 1)
        self.assertEqual([state for name, state in self.state_of(target["target_id"]) if name == previous.name],
                         ["current"])
        recovered, = self.writer().run()
        self.assertEqual(recovered.state, "current")
        self.assertEqual([entry.name for entry in locations.iterdir()], [recovered.name])


class RoundTwoAuthority(BatchFixture):
    def test_X18_swapped_payload_fails_even_with_matching_ciphertext_digest_and_redaction_rekeys(self):
        import hashlib

        first = self.direct("first protected fixture")
        second = self.direct("second protected fixture")
        replacement = self.mutate("redact", first, conn=self.connection("cli"),
                                  remove_spans=[{"byte_start": 0, "byte_end": 6}])["result"]["revision_id"]
        refs = [replacement, second]
        rows = self.sql("SELECT subject_ref,key_id,key_version,wrapped_key,scope_key_ref"
                        " FROM canonical.key_inventory WHERE subject_ref=ANY(%s) OR subject_ref=%s", (refs, first))
        unwrapped = {
            ref: self.kms.unwrap(wrapper, wrapped, crypto.wrap_context(self.tenant, key, version, ref))
            for ref, key, version, wrapped, wrapper in rows
        }
        self.assertTrue(unwrapped[first] != unwrapped[replacement], "redaction reused the original data key")
        paths = [Path(self.inst.store._committed_path(ref)) for ref in refs]
        payloads = [path.read_bytes() for path in paths]
        with psycopg.connect(self.core_dsn) as conn:
            canonical = dict(conn.execute("SELECT revision_id, payload_ref FROM canonical.event"
                                          " WHERE revision_id=ANY(%s)", (refs,)))
        for ref, path, payload in zip(refs, paths, reversed(payloads)):
            self.addCleanup(path.write_bytes, path.read_bytes())
            self.addCleanup(self.sql, "UPDATE canonical.event SET payload_ref=%s WHERE revision_id=%s",
                            (canonical[ref], ref))
            path.write_bytes(payload)
            _, _, run = capture.parse_payload_ref(canonical[ref])
            self.sql("UPDATE canonical.event SET payload_ref=%s WHERE revision_id=%s",
                     (f"{ref}:{hashlib.sha256(payload).hexdigest()}:{run}", ref))
        for ref in refs:
            answer = self.expand(revision=ref, detail="full")
            self.assertIsNone(answer.get("content"))
            self.assertEqual(self.envelope(answer)["error"]["error"], "payload_unavailable")

    def test_X1_V14_unreadable_and_absent_through_capture_and_mutation_owners(self):
        hidden = self.direct("withheld dependency fixture")
        base = self.direct("readable base fixture")
        missing = new_id()
        self.sql("UPDATE canonical.record SET restriction_tags=ARRAY['embargo'] WHERE revision_id=%s", (hidden,))
        for ref in (hidden, missing):
            declarations = [{"kind": "referent", "referent_ref": ref}]
            for operation, args in (
                    ("save_note", {"text": "dependent fixture"}),
                    ("add_rendering", {"of_revision": base, "of_span": 0,
                                       "edits": [{"insert_at": 0, "text": "prefix ", "link_ref": base,
                                                  "basis": "fixture"}]})):
                with self.subTest(operation=operation):
                    answer = self.ok(self.mcp, operation, request_id=new_id(), declarations=declarations, **args)
                    self.assertEqual(self.envelope(answer)["error"], {"error": "declaration_referent_unreadable"})
        for operation, field, extra in (
                ("get_evidence", "item", {}),
                ("get_history", "logical_id", {}),
                ("correct", "target_revision", {"replacement": "replacement"}),
                ("suppress", "target_revision", {}),
                ("redact", "event_revision", {"remove_spans": [{"byte_start": 0, "byte_end": 1}]}),
                ("close_coordination", "revision", {"to_status": "released", "declarations": [{"kind": "none"}]})):
            refused = []
            for ref in (hidden, missing):
                if operation == "get_history" and ref == hidden:
                    ref = self.logical(ref)
                args = {field: ref, **extra}
                if operation not in ("get_history", "get_evidence"):
                    args["request_id"] = new_id()
                answer = self.ok(self.mcp, operation, **args)
                refused.append((self.envelope(answer)["error"], answer["result"], answer.get("right_id")))
            with self.subTest(operation=operation):
                self.assertEqual(refused, [({"error": "not_found_or_unauthorized"}, None, None)] * 2)

    def test_V14_deletion_preview_and_coordination_writes_do_not_disclose_unreadable_revisions(self):
        target = self.create()["revision_id"]
        self.sql("UPDATE canonical.record SET restriction_tags=ARRAY['embargo'] WHERE revision_id=%s", (target,))
        self.direct("synthetic readable sibling fixture")
        for ref in (target, new_id()):
            owner = self.connection("cli")
            preview = self.ok(owner, "delete_preview", request_id=new_id(), targets=[ref])
            self.assertEqual(self.envelope(preview)["error"], {"error": "not_found_or_unauthorized"})
            args, offer = self.offer()
            offered = self.write(args, offer, {"supersede": ref})
            self.assertEqual(offered["error"], {"error": "not_found_or_unauthorized"})
            closed = self.close_record(ref)
            self.assertEqual(closed["error"], {"error": "not_found_or_unauthorized"})

    def test_RETRY1_X28_V19_retry_after_supersession_and_changed_logical_args(self):
        args, offer = self.offer(due="2090-01-01T00:00:00Z")
        choice = {"new": {"label": args["key"], "language": "en"}}
        request = new_id()
        first = self.write(args, offer, choice, request_id=request, detail="index")["result"]
        _, next_offer = self.offer(key=args["key"], due=args["due"])
        successor = self.write(args, next_offer, {"supersede": first["revision_id"]})["result"]
        self.assertEqual(self.line(first["revision_id"])["status"], "superseded")
        retry = self.write(args, offer, choice, request_id=request, detail="full", task_ref="changed delivery")
        self.assertIsNone(retry["error"])
        self.assertEqual(retry["result"]["revision_id"], first["revision_id"])
        self.assertNotEqual(first["revision_id"], successor["revision_id"])
        for fields_ in ({"due": "2091-01-01T00:00:00Z"}, {"kind": "blocker"},
                        {"supersedes": successor["revision_id"]},
                        {"decision": {"status": "reported"}},
                        {"declarations": [{"kind": "index_term", "term": "fixture"}]}):
            changed = self.write({**args, **fields_}, offer, choice, request_id=request)
            self.assertEqual(changed["error"], {"error": "idempotency_conflict"})
        self.assertEqual(self.write(args, offer, {"reuse": first["key_id"]}, request_id=request)["error"],
                         {"error": "idempotency_conflict"})


    def test_RETRY1_e_size_only_retry_observes_the_accounting_failpoint_and_preserves_result(self):
        args, offer = self.offer()
        choice = {"new": {"label": args["key"], "language": "en"}}
        identity = new_id()
        first = self.write(args, offer, choice, request_id=identity)["result"]
        binding = self.inst.committer.binding(self.ids["owner"], identity, "record_coordination",
                                              {**args, "key_offer_ref": offer["offer_id"], "key_choice": choice})
        reference = bytes.fromhex(binding["request_ref"])
        query = ("SELECT outcome,result_ref FROM canonical.idempotency"
                 " WHERE tenant_id=%s AND operation='record_coordination' AND request_ref=%s")
        original = self.sql(query, (self.tenant, reference))
        self.assertEqual(len(original), 1)

        mismatch = delivery.Failpoints({"release.before_commit": "fail"})
        with patch.object(self.inst.delivery, "failpoints", mismatch):
            zero = self.write(args, offer, choice, request_id=identity, max_content=0)
        self.assertEqual(mismatch.fired, [])
        self.assertEqual((zero["status"], zero["sizes"]["content_ref"]), ("complete", 0))
        self.assertEqual(zero["result"]["revision_id"], first["revision_id"])

        wire = {**args, "key_offer_ref": offer["offer_id"], "key_choice": choice, "request_id": identity}
        account = delivery.Failpoints({"account.before_commit": "fail"})
        with patch.object(self.inst.delivery, "failpoints", account):
            refused = self.call(self.mcp, "record_coordination", **wire)
        self.assertEqual(refused["error"], "release_unavailable")
        self.assertEqual(account.fired, ["account.before_commit"])
        self.assertEqual(self.sql(query, (self.tenant, reference)), original)
        last = self.write(args, offer, choice, request_id=identity)
        self.assertTrue(last["result"]["replayed"])
        self.assertEqual(last["result"]["revision_id"], first["revision_id"])

    def test_X10_schema_grant_and_target_rechecked_after_durable_append(self):
        from psycopg.types.json import Jsonb

        owner = self.connection("cli")
        valid = self.direct("retained authority fixture")
        source = self.inst.logged.log
        durable = source.flush_pending
        incompatible = migrate.MIGRATIONS[-1].version + 1
        self.addCleanup(self.sql, "DELETE FROM upms_migration.record WHERE version=%s", (incompatible,))

        def change(code, target):
            if code == "schema_unsupported":
                self.sql("INSERT INTO upms_migration.record(version,name,digest,state)"
                         " VALUES(%s,'fixture','fixture','applied')", (incompatible,))
            elif code == "forbidden":
                grant = {**bootstrap.DEFAULT_SESSION_GRANT, "write_own": False}
                self.sql("INSERT INTO canonical.session_grant"
                         " (tenant_id,session_id,scope_id,revision_no,commit_position,committed_at,grant_rights)"
                         " SELECT tenant_id,%s,home_scope,1,commit_position,committed_at,%s"
                         " FROM canonical.record WHERE revision_id=%s", (session.session_id, Jsonb(grant), target))
            else:
                self.sql("INSERT INTO canonical.tombstone"
                         " (tenant_id,logical_or_revision_id,commit_position,committed_at,unit_kind,deleted_at,request_id)"
                         " SELECT tenant_id,revision_id,commit_position,committed_at,'event',committed_at,%s"
                         " FROM canonical.record WHERE revision_id=%s", (new_id(), target))

        for code in ("schema_unsupported", "forbidden", "not_found_or_unauthorized"):
            with self.subTest(code=code):
                session = self.session()
                caller = session if code == "forbidden" else owner
                target = self.own("synthetic authority race", conn=session) if caller is session else valid
                before = source.head
                positions = []

                def lose_precondition(*args, **kwargs):
                    durable(*args, **kwargs)
                    if not positions and source.head > before:
                        self.assertEqual(source.entry(source.head).body["kind"], "correction")
                        positions.append(source.head)
                        change(code, target)

                request = new_id()
                try:
                    with patch.object(source, "flush_pending", new=lose_precondition):
                        first = self.mutate("correct", target, conn=caller, request_id=request,
                                            replacement="synthetic replacement")
                finally:
                    if code == "schema_unsupported":
                        self.sql("DELETE FROM upms_migration.record WHERE version=%s", (incompatible,))
                position, = positions
                body = source.entry(position).body
                decision = source.resolved()[position].body
                self.assertEqual(first["error"]["error"], code)
                self.assertEqual((decision["kind"], decision["receipt"]["error"]), ("void", code))
                self.assertEqual(self.sql("SELECT outcome FROM canonical.idempotency WHERE log_position=%s"
                                          " AND tenant_id=%s", (position, self.tenant)), [("void",)])
                self.assertFalse(self.sql("SELECT 1 FROM canonical.record WHERE revision_id=ANY(%s)",
                                          (body["allocated_ids"],)))
                head = source.head
                retry = self.mutate("correct", target, conn=caller, request_id=request,
                                    replacement="synthetic replacement")
                self.assertEqual(retry["error"]["error"], code)
                self.assertEqual(source.head, head)

    def test_X28_concurrent_commit_positions_and_stale_close_revision_visibility(self):
        target = self.create()
        revision = target["revision_id"]
        closed = self.close_record(revision)["result"]["revision_id"]
        self.assertEqual(self.close_record(revision, expected_revision=new_id())["error"],
                         {"error": "revision_conflict", "current_revision": closed})
        self.sql("UPDATE canonical.record SET restriction_tags=ARRAY['closed-fixture'] WHERE revision_id=%s",
                 (closed,))
        self.assertEqual(self.close_record(revision, expected_revision=new_id())["error"],
                         {"error": "revision_conflict"})

        ready, release_writes = Event(), Event()
        second_ready = Event()
        with ThreadPoolExecutor(2) as pool:
            def write(label, entered):
                owner = self.connection("cli")
                entered.set()
                if not release_writes.wait(15):
                    raise RuntimeError("concurrent writes were not released")
                return self.ok(owner, "capture_direct", request_id=new_id(), text=label)["result"]["revision_id"]

            futures = [pool.submit(write, label, event) for label, event in
                       (("synthetic concurrent one", ready), ("synthetic concurrent two", second_ready))]
            try:
                self.assertTrue(ready.wait(10) and second_ready.wait(10))
            finally:
                release_writes.set()
            revisions = [future.result(timeout=15) for future in futures]
        positions = self.sql("SELECT revision_id,commit_position FROM canonical.record"
                             " WHERE revision_id=ANY(%s) ORDER BY commit_position", (revisions,))
        self.assertCountEqual([revision for revision, _ in positions], revisions)
        self.assertLess(positions[0][1], positions[1][1])
        for revision in revisions:
            self.assertIn("synthetic concurrent", self.expand(revision=revision, detail="full")["content"])

    def test_X2_refused_suppression_preserves_explicit_and_proactive_routes(self):
        target = self.direct("synthetic suppression authority fixture")
        routes = ("explicit", "proactive")
        states = []
        with psycopg.connect(self.core_dsn) as conn:
            for route in routes:
                states.append(authz.readable(conn, authz.Caller(self.ids["owner"], self.mcp.session_id, route=route),
                                             target))
        self.assertEqual(states, [True, True])
        self.assertEqual(self.mutate("suppress", target)["error"], {"error": "forbidden"})
        self.assertIn("synthetic suppression", self.expand(revision=target, detail="full")["content"])
        with psycopg.connect(self.core_dsn) as conn:
            after = [authz.readable(conn, authz.Caller(self.ids["owner"], self.mcp.session_id, route=route), target)
                     for route in routes]
        self.assertEqual(after, states)
        self.assertFalse(self.sql("SELECT 1 FROM canonical.control WHERE control_kind='suppression'"
                                  " AND target_refs ? %s", (target,)))

    def test_W10_barred_coordination_cannot_be_superseded_or_used_as_basis(self):
        from .test_coordination import DecisionIntegrity

        owner = self.connection("cli")
        self.direct("retained fixture")
        target = self.create(conn=owner, kind="commitment")
        basis = self.direct("barred basis fixture")
        for ref in (target["revision_id"], basis):
            self.assertEqual(self.drop([ref], owner)["status"], "serving_blocked")
        args, offer = self.offer(kind="commitment")
        reply = self.write(args, offer, {"supersede": target["revision_id"]})
        self.assertEqual(reply["error"], {"error": "not_found_or_unauthorized"})
        shown = self.expand(revision=self.direct("live exposure fixture"))
        exposure = self.envelope(shown)["release_record_ref"]
        for ref in (basis, new_id()):
            decision = DecisionIntegrity.decision(self, [ref], status="recorded", exposure_ref=exposure)
            args, offer = self.offer(kind="decision", decision=decision)
            result = self.write(args, offer, {"new": {"label": args["key"], "language": "en"}})
            self.assertEqual(result["error"], {"error": "basis_invalid", "reason": "absent_or_unreadable"})

    def test_H1_anc_S6_T112_E1_TE01_purge_keeps_lineage_and_erases_payload(self):
        parent = self.direct("retired-lineage-payload-fixture")
        original = self.own("authored payload unchanged fixture")
        rendered = self.applied_rendering(original, link=parent)
        coord = self.create()["revision_id"]
        before = self.expand(revision=original, detail="full")["content"]
        self.assertTrue("authored payload unchanged fixture" in before)
        ancestry = self.sql("SELECT child_revision,parent_ref,edge_kind FROM canonical.ancestry_edge"
                            " WHERE child_revision=%s ORDER BY parent_ref", (rendered,))
        self.assertTrue(ancestry)
        receipt = self.drop([parent])
        self.finish_purge(receipt["deletion_id"])
        self.assertFalse(self.inst.store.exists(parent))
        self.assertEqual(self.sql("SELECT child_revision,parent_ref,edge_kind FROM canonical.ancestry_edge"
                                  " WHERE child_revision=%s ORDER BY parent_ref", (rendered,)), ancestry)
        self.assertTrue(self.sql("SELECT 1 FROM canonical.coordination WHERE revision_id=%s", (coord,)))
        evidence = [row for page in self.evidence_pages(rendered) for row in page["evidence"]]
        self.assertIn({"kind": "rendering_link", "endpoint": "input deleted"}, evidence)
        self.assertTrue("authored payload unchanged fixture" in self.expand(revision=original, detail="full")["content"])

        original = self.direct("redact-fragment retained words")
        result = self.mutate("redact", original, conn=self.connection("cli"),
                             remove_spans=[{"byte_start": 0, "byte_end": 15}])["result"]
        descendant = result["revision_id"]
        query = ("SELECT edge_kind FROM canonical.ancestry_edge"
                 " WHERE child_revision=%s AND parent_ref=%s")
        self.assertEqual(self.sql(query, (descendant, original)), [("redaction_of",)])
        self.finish_purge(result["control_id"])
        self.assertFalse(self.inst.store.exists(original))
        self.assertEqual(self.sql(query, (descendant, original)), [("redaction_of",)])
        lineage = [row for page in self.evidence_pages(descendant) for row in page["evidence"]]
        self.assertIn({"kind": "redaction_of", "direction": "parent", "endpoint": "input deleted"}, lineage)

    def test_S6_T112_W4_surviving_metadata_and_decrypted_values_exclude_destroyed_payloads(self):
        import hashlib
        from upms import coordination

        deleted = "s6c retired message with distinctive synthetic marker"
        removed = "synthetic redacted phrase"
        target = self.direct(deleted)
        redacted = self.direct(removed + " plus kept text")
        note = self.own("synthetic independently authored note")
        rendering = self.applied_rendering(note, link=target)
        coordination_record = self.create()["revision_id"]
        self.expand(revision=target, detail="full")
        self.build()
        owner = self.connection("cli")
        result = self.mutate("redact", redacted, conn=owner, remove_spans=[{"byte_start": 0, "byte_end": len(removed)}])["result"]
        removal = self.drop([target], owner)["deletion_id"]
        self.finish_purge(removal)
        self.finish_purge(result["control_id"])
        markers = set()
        for phrase in (deleted, removed):
            raw = phrase.encode()
            markers.add(raw)
            for digest in (hashlib.md5, hashlib.sha1, hashlib.sha256):
                markers.update((digest(raw).digest(), digest(raw).hexdigest().encode()))
        for table in ("tombstone", "ancestry_edge", "release", "processing"):
            rows = self.sql(sql.SQL("SELECT to_jsonb(r)::text FROM canonical.{} r WHERE tenant_id=%s").format(
                sql.Identifier(table)), (self.tenant,))
            self.assertTrue(rows)
            self.assertTrue(all(marker not in row.encode() for row, in rows for marker in markers),
                            "purged marker found in retained metadata")
        log = self.inst.logged.log
        for entry in log.entries():
            body = json.dumps(entry.body, sort_keys=True).encode()
            self.assertTrue(all(marker not in body for marker in markers), "purged marker found in decoded log")
        self.assertTrue(all(marker not in log.local.raw() for marker in markers))
        with psycopg.connect(self.core_dsn) as conn:
            for table, ref in (("rendering", rendering), ("coordination", coordination_record)):
                sealed, = conn.execute(sql.SQL("SELECT sealed FROM canonical.{} WHERE revision_id=%s").format(
                    sql.Identifier(table)), (ref,)).fetchone()
                doc = coordination._open(conn, self.inst.committer, ref, table, sealed)
                self.assertTrue(all(marker not in json.dumps(doc).encode() for marker in markers),
                                "purged marker found in an opened protected field")

    def test_T111_tagged_source_removes_rendering_and_hub_but_keeps_authored_note(self):
        original = self.direct("tagged-projection-fixture")
        rendered = self.applied_rendering(original)
        self.expand(revision=original)
        derived = self.own("distinct authored fixture")
        applied = self.ok(self.connection("cli"), "add_restriction_tag", request_id=new_id(),
                          target=original, tag="embargo")
        self.assertEqual(applied["outcome"], "committed")
        self.assertEqual(self.envelope(self.expand(revision=rendered))["error"],
                         {"error": "not_found_or_unauthorized"})
        lines = self.hub(level="L0", detail="excerpt")
        bundled = json.dumps(lines)
        self.assertFalse(original in bundled or rendered in bundled or "tagged-projection-fixture" in bundled)
        self.assertIsNone(self.envelope(self.expand(revision=derived))["error"])
        self.assertEqual(self.sql("SELECT restriction_tags FROM canonical.record WHERE revision_id=%s", (derived,)),
                         [([],)])

    def test_S2_capture_runs_only_local_language_service_with_all_other_processors_blocked(self):
        import socket
        from upms import lang

        identifier = lang.tag
        observed = []

        def identify(*args, **kwargs):
            observed.append(True)
            return identifier(*args, **kwargs)

        with (patch.object(embedding.LocalModel, "get", side_effect=AssertionError("unexpected model")),
              patch.object(socket.socket, "connect", side_effect=AssertionError("unexpected network processor")),
              patch.object(lang, "tag", new=identify)):
            revision = self.direct("Synthetic capture with local language detection.")
        self.assertTrue(observed)
        self.assertTrue(self.sql("SELECT 1 FROM canonical.span WHERE revision_id=%s", (revision,)))

    def test_T63_overview_release_is_part_of_later_notes_exposure(self):
        session = self.session()
        self.own("synthetic hub exposure note", conn=session)
        self.inst.projection.drain_ready(128)
        result = self.send(session, "get_overview", level="L0", detail="full")
        ref = self.envelope(result)["release_record_ref"]
        row = self.sql("SELECT released_revisions FROM canonical.release WHERE release_id=%s", (ref,))[0][0]
        self.assertTrue(row, "the L0 response released no revision")
        later = self.own("synthetic post-overview note", conn=session)
        (parent,), = self.sql("SELECT parent_ref FROM canonical.ancestry_edge WHERE child_revision=%s"
                              " AND edge_kind='exposed_to_session_releases'", (later,))
        scope_group, _, cutoff = parent.removeprefix("releases:").partition("@")
        with psycopg.connect(self.core_dsn) as conn:
            self.assertIn(ref, release.releases_covered(conn, scope_group, int(cutoff), self.tenant))

    def test_T55_decision_conflicts_distinguish_keys_and_keep_chinese_labels(self):
        from .test_coordination import DecisionIntegrity

        decision = DecisionIntegrity.decision(self, [], status="reported")
        label = "db-choice-" + new_id()
        a = self.create(kind="decision", key=label, value="prefer the first option", decision=decision)
        b = self.create(kind="decision", key=label, choice={"reuse": a["key_id"]},
                        value="prefer the second option", decision=decision)
        c = self.create(kind="decision", key="database-" + new_id(), value="prefer retention", decision=decision)
        chinese = "整理恢复策略" + new_id()
        d = self.create(kind="decision", key=chinese, value="复核存储策略", decision=decision)
        for this, peer in ((a, b), (b, a)):
            line = self.line(this["revision_id"])
            self.assertEqual(line["kind"], "decision")
            conflicts = {item["revision_id"] for item in line["conflicts"]}
            self.assertIn(peer["revision_id"], conflicts)
            self.assertTrue(conflicts.isdisjoint({c["revision_id"], d["revision_id"]}))
        self.assertIn(chinese, self.line(d["revision_id"])["key"]["labels"].values())

    def test_V28_latest_checkpoint_index_retains_each_tasks_own_head(self):
        t, u = fields(), fields()
        make = lambda arguments: self.checkpoint(arguments, declarations=[{"kind": "none"}])["result"]["revision_id"]
        earlier = make(t)
        latest_t = make({**t, "objective": "synthetic revised objective"})
        latest_u = make(u)
        observed = {self.latest(task["task_ref"])["revision_id"] for task in (t, u)}
        self.assertEqual(observed, {latest_t, latest_u})
        self.assertNotIn(earlier, observed)

    def test_V41_quote_web_and_undeclared_connector_keep_distinct_span_classes(self):
        words = ("quoted-user fixture", "web-page fixture", "undeclared-connector fixture")
        text = " ".join(words)
        first, second = len(words[0]) + 1, len(words[0]) + len(words[1]) + 2
        note = self.note(conn=self.session(), text=text, marks=[[0, first, "R"], [first, second, "X"],
                                           [second, len(text), "X"]])["result"]
        self.assertTrue({"M", "R", "X"} <= set(note["source_classes"]))
        classes = self.sql("SELECT byte_start,source_class FROM canonical.span WHERE revision_id=%s"
                           " ORDER BY byte_start", (note["revision_id"],))
        self.assertEqual(classes, [(0, "R"), (first, "X"), (second, "X")])


class RoundTwoRestore(test_restore.RestoreCase):
    def test_V8_restore_refuses_removed_and_reordered_authentic_frames(self):
        from upms import recovery_log, restore

        path = self.archive_cls()
        scope = self.ids["scope"]
        revision = self.q(self.core_dsn, "SELECT max(revision_no) FROM canonical.permission_revision"
                          " WHERE scope_id=%s", (scope,))[0][0]
        for rights in ("r---", "rw--"):
            outcome = self.ops.run(principal=self.owner, request_id=new_id(), operation="permission_revision",
                                   args=test_restore.perm_args(scope, revision, rights))
            self.assertEqual(outcome.outcome, "committed")
            revision += 1
        frames, end = recovery_log.read_frames(self.local_log.raw())
        self.assertGreaterEqual(len(frames), 4)
        self.assertEqual(end, len(self.local_log.raw()))
        for altered in (frames[:-3] + frames[-2:], frames[:-3] + [frames[-2], frames[-3], frames[-1]]):
            with self.subTest(frame_count=len(altered)):
                admin, core, data = self.fresh()
                with self.assertRaises(restore.DamagedLog) as error:
                    restore.begin(self.validated(path), admin_conninfo=admin, core_conninfo=core, data_dir=data,
                                  pg_bin=test_restore.PG_BIN, confirm=lambda _: True, credentials=self.places(),
                                  replica_log=b"".join(altered))
                self.assertEqual(error.exception.copy, "offsite")
                self.assertFalse(Path(data).exists())
        opened = self.restore(path, surviving=b"".join(frames), in_place=True)
        self.assertEqual(opened["state"], "open")

    def test_V17_restore_applies_processor_quota_and_default_grant_narrowing(self):
        from upms.scope_controls import ScopeConfig

        path = self.archive_cls()
        self.ops.handlers["scope_config"] = ScopeConfig()
        scope = self.ids["scope"]
        grant = {**bootstrap.DEFAULT_SESSION_GRANT, "read": False, "write_own": False}
        self.assertEqual(grant.keys(), bootstrap.DEFAULT_SESSION_GRANT.keys())
        row = self.q(self.core_dsn,
                     "SELECT revision_no,quota_bytes FROM canonical.scope_config WHERE scope_id=%s"
                     " ORDER BY revision_no DESC LIMIT 1", (scope,))[0]
        args = {"scope_id": scope, "expected_revision": row[0], "eligible_processors": [],
                "quota_bytes": row[1] // 2, "default_session_grant": grant}
        outcome = self.ops.run(principal=self.owner, request_id=new_id(), operation="scope_config", args=args)
        self.assertEqual(outcome.outcome, "committed")
        out = self.restore(path, surviving=self.local_log.raw(), in_place=True)
        self.assertEqual(out["state"], "open")
        self.assertEqual(self.q(out["core"], "SELECT eligible_processors,quota_bytes,default_session_grant"
                                " FROM canonical.scope_config WHERE scope_id=%s ORDER BY revision_no DESC LIMIT 1",
                                (scope,)), [([], args["quota_bytes"], grant)])


class RoundTwoArchive(test_restore.RestoreCase):
    def test_BK1_V2_post_snapshot_mutations_and_rotation_restore_under_pinned_keys(self):
        from upms import archive, deletion, keys, purge, restore
        from upms.index_jobs import IndexJobs
        from .test_deletion import ReplayDeletion

        scope = self.ids["scope"]

        def add(text):
            return capture.capture_direct(self.committer, self.store, principal=self.owner, request_id=new_id(),
                                          scope=scope, text=text.encode()).result["revision_id"]

        updated = add("synthetic pre-cut correction payload")
        redacted = add("synthetic pre-cut redaction payload")
        deleted = add("synthetic pre-cut deletion payload")
        retained = add("synthetic retained payload")
        self.ops.handlers.update(restore.handlers(self.tenant, committer=self.committer, store=self.store))
        effects = []

        def snapshot_cut(point):
            if point != "archive.after_snapshot":
                return
            after = add("synthetic post-cut capture")
            operations = (
                ("correction", {"target_revision": updated, "replacement": "synthetic correction"}),
                ("redaction", {"event_revision": redacted, "remove_spans": [{"byte_start": 0, "byte_end": 10}]}),
            )
            changes = []
            for kind, args in operations:
                result = self.ops.run(principal=self.owner, request_id=new_id(), operation=kind, args=args)
                self.assertEqual(result.outcome, "committed")
                changes.append(result.result["revision_id"])
            _, removal = ReplayDeletion.archive_deletion(self, deleted)
            rotation = keys.rotate_scope_key(self.committer, scope)
            controller = purge.Controller(self.ops, IndexJobs(self.committer, self.store), self.store)
            for _ in range(3):
                controller.tick()
            self.assertTrue(self.store.exists(deleted))
            self.assertTrue(self.store.exists(redacted))
            deferred = keys.destroy_scope_key(self.committer, rotation["retired"])
            self.assertIn("archive_pin", deferred["deferred"])
            effects.append((after, *changes, removal, rotation["live"]))

        completed, = self.writer(hook=snapshot_cut).run()
        self.assertEqual(completed.state, "current")
        (after, correction, redaction, removal, latest_key), = effects
        path = os.path.join(self.target["locator"]["path"], completed.name)
        self.assertIn(completed.name, [name for name, state in self.state_of(self.target["target_id"])
                                      if state == "current"])
        loaded = self.validated(path)
        with psycopg.connect(self.core_dsn) as conn:
            row = deletion._row(conn, self.tenant, removal)
            _, held = deletion._status(conn, self.tenant, authz.Caller(self.owner), row)
            published = conn.execute("SELECT backup_id FROM canonical.backup_inventory WHERE archive_id=%s",
                                     (loaded.archive_id,)).fetchone()[0]
        self.assertTrue(any(item["copy"] == published and item["may_exist"] for item in held["backups"]))
        self.assertIn(f"payloads/{deleted}", loaded.manifest["parts"])
        self.assertNotIn(f"payloads/{after}", loaded.manifest["parts"])

        events = []
        load_keys = crypto.LocalKeyStore.import_scope_keys
        part = archive.Validated.part

        def record_keys(instance, values):
            result = load_keys(instance, values)
            events.append("installed")
            return result

        def record_part(instance, name):
            if name.startswith("payloads/"):
                events.append("payload")
            return part(instance, name)

        with patch.object(crypto.LocalKeyStore, "import_scope_keys", new=record_keys), \
                patch.object(archive.Validated, "part", new=record_part):
            out = self.restore(path, surviving=self.local_log.raw(), in_place=True)
        self.assertEqual(out["state"], "open")
        self.assertIn("payload", events)
        self.assertLess(events.index("installed"), events.index("payload"))
        missing = self.q(out["core"], "SELECT missing_references FROM canonical.restore_record")[0][0]
        self.assertTrue({correction, redaction} <= {r["ref"] for r in missing})
        self.assertEqual(self.q(out["core"], "SELECT count(*) FROM canonical.tombstone"
                                " WHERE logical_or_revision_id=ANY(%s)", ([redacted, deleted],)), [(2,)])
        self.assertFalse(self.q(out["core"], "SELECT 1 FROM canonical.record WHERE revision_id=%s", (after,)))
        committer, _, _, _ = self.opened(out)
        store = objectstore.ObjectStore(restore.Places(out["data"]).objects)
        self.addCleanup(store.close)
        payload, identity, version, wrapped, scope_key = self.q(
            out["core"], "SELECT e.payload_ref,k.key_id,k.key_version,k.wrapped_key,k.scope_key_ref"
            " FROM canonical.event e JOIN canonical.key_inventory k ON k.subject_ref=e.revision_id"
            " WHERE e.revision_id=%s AND k.key_kind='unit_data'", (retained,))[0]
        unit, digest, _ = capture.parse_payload_ref(payload)
        key = committer.unwrap(identity, version, unit, bytes(wrapped), scope_key)
        self.assertTrue(crypto.open_sealed(key, self.tenant, unit, "payload", store.get(unit, digest)) ==
                        b"synthetic retained payload")
        self.assertNotEqual(scope_key, latest_key)

class RoundTwoMirror(test_replica.ReplicaDeletionFixture):
    def test_S6_T112_authenticated_secondary_log_has_no_removed_text_or_plain_hash(self):
        import hashlib
        from upms import recovery_log

        self.enable()
        marker = "Synthetic secondary log removal fixture."
        captured = self.call("capture_direct", request_id=new_id(), text=marker)["result"]["result"]["revision_id"]
        self.delete(captured)
        fragment = "Synthetic redaction secondary marker."
        retained = self.call("capture_direct", request_id=new_id(), text=fragment + " retained")[
            "result"]["result"]["revision_id"]
        edited = self.send("redact", request_id=new_id(), event_revision=retained,
                           remove_spans=[{"byte_start": 0, "byte_end": len(fragment)}])
        self.assertEqual(json.loads(edited["envelope"])["error"], None)
        log = self.inst.logged.log
        local = log.local.frames()
        offsite = self.inst.replica.log_copy.frames()
        self.assertTrue(local == offsite, "secondary does not hold the same operation/decision chain")
        forbidden = []
        for text in (marker, fragment):
            raw = text.encode()
            forbidden.extend((raw, hashlib.md5(raw).hexdigest().encode(), hashlib.sha256(raw).hexdigest().encode()))
        opened = recovery_log.authenticated_prefix(log.key, offsite)
        self.assertEqual(len(opened), len(offsite))
        self.assertTrue(any(entry.body["kind"] == "deletion_barrier" for entry in opened))
        for entry in opened:
            self.assertTrue(all(value not in json.dumps(entry.body).encode() for value in forbidden),
                            "removed text or its unkeyed digest is in the secondary log")

    def test_V29_capture_waits_for_the_real_mirror_stage(self):
        self.enable()
        arrived, release_stage = Event(), Event()
        stage = self.mirror.stage

        def delayed(*args):
            arrived.set()
            if not release_stage.wait(20):
                raise RuntimeError("fixture mirror was not released")
            return stage(*args)

        with ThreadPoolExecutor(1) as executor, patch.object(self.mirror, "stage", side_effect=delayed):
            response = executor.submit(self.capture)
            try:
                self.assertTrue(arrived.wait(15))
                self.assertFalse(response.done())
                self.assertEqual(self.sql("SELECT count(*) FROM canonical.event WHERE tenant_id=%s",
                                          (self.tenant,)), [(0,)])
            finally:
                release_stage.set()
            revision = response.result(timeout=15)["result"]["result"]["revision_id"]
        self.assertTrue(self.mirror.exists(revision))


class RoundTwoPromotion(test_restore_assembly.ReplicaRecoveryCommands):
    def test_T13_promoted_replica_preserves_narrowing_correction_tag_and_purge_custody(self):
        self.enable()
        captured = [self.capture()["result"]["result"]["revision_id"] for _ in range(4)]
        retained, changed, restricted, removed = captured
        session = self.mcp_session().session_id
        self.make_archive()  # A verified archive still holds the unit that will be deleted.
        grant = {**bootstrap.DEFAULT_SESSION_GRANT, "read": False}
        self.assertEqual(self.call("set_session_grant", request_id=new_id(), session_id=session,
                                   expected_revision=0, grant=grant)["result"]["outcome"], "committed")
        revision = self.send("correct", request_id=new_id(), target_revision=changed,
                             replacement="Synthetic promoted correction.")
        replacement = json.loads(revision["envelope"])["result"]["revision_id"]
        self.assertEqual(self.call("add_restriction_tag", request_id=new_id(), target=restricted,
                                   tag="promotion-fixture")["result"]["outcome"], "committed")
        deletion_id = self.delete(removed)
        for _ in range(24):
            self.inst.purge.tick()
            if self.sql("SELECT state FROM canonical.deletion WHERE deletion_id=%s", (deletion_id,)) == [
                    ("purged_live",)]:
                break
        else:
            self.fail("purge did not reach live completion with archival custody")
        self.wait_standby()
        self.secondary.halt()
        self.lose_primary(lose_local=True)
        self.result(self.front("restore", "--fault-class", "node_loss", "--from", self.secondary.data,
                               "--kms", self.second_kms._path, "--mirror", self.mirror.root,
                               "--replica-log", self.service.endpoint))
        self.start()
        from .test_restore_assembly import released
        with self.client() as client:
            rid = client.call("status")["restore_unproven"]["restore_id"]
            self.assertEqual(self.attest(client, rid, "yes")["proof"], "proven")
            self.disable_restored_replica(client)
            for unavailable in (restricted, removed):
                self.assertEqual(released(client, client.call("expand", revision=unavailable))["error"],
                                 "not_found_or_unauthorized")
            result = client.call("expand", revision=replacement, detail="full")
            self.assertIn("Synthetic promoted correction.", result["content"])
            released(client, result)
            self.assertTrue(client.call("expand", revision=retained)["right_id"])
            status = released(client, client.call("deletion_status", deletion_id=deletion_id))
            self.assertEqual(status["state"], "purged_live")
            self.assertTrue(status["copies_may_exist"])
        self.assertEqual(self.sql_target("SELECT grant_rights FROM canonical.session_grant WHERE session_id=%s",
                                         (session,)), [(grant,)])


@unittest.skipUnless(test_restore_assembly.UNIX and test_restore_assembly.PG_BIN, "needs a local daemon")
class RoundTwoProcesses(test_restore_assembly.ProcessFixture, unittest.TestCase):
    setUp = test_restore_assembly.ArchiveRestoreCommands.setUp
    capture = test_restore_assembly.ArchiveRestoreCommands.capture
    backup = test_restore_assembly.ArchiveRestoreCommands.backup

    def child_env(self):
        env = super().child_env()
        if getattr(self, "armed", None):
            env["UPMS_TEST_FAILPOINTS"] = self.armed + "=hold"
        return env

    def test_BK9_RL1_archive_mode_process_death_after_append_and_after_commit(self):
        preview = test_restore_assembly.ArchiveRestoreCommands.preview
        with self.client() as client:
            self.capture(client)
            corrected = self.capture(client)
            deleted = self.capture(client)
            token = preview(self, client, deleted)
            self.assertEqual(client.call("backup_status")["mode"], "archive")
        cases = (
            ("log.after_local_append", "correct",
             {"target_revision": corrected, "replacement": "synthetic corrected text"}, "correction"),
            ("commit.before_decision", "delete_confirm",
             {"confirmation_token": token}, "deletion_barrier"),
        )
        for point, operation, args, kind in cases:
            with self.subTest(point=point):
                self.stop()
                self.armed = point
                self.start()
                request = new_id()
                with ThreadPoolExecutor(1) as executor:
                    def call():
                        with self.client() as client:
                            return client.call(operation, request_id=request, **args)
                    pending = executor.submit(call)
                    try:
                        self.await_line(self.proc, (("failpoint name=" + point).encode(),))
                        self.assertFalse(pending.done())
                    finally:
                        self.proc.kill()
                        self.assertEqual(self.proc.wait(20), -9)
                        self.armed = None
                    with self.assertRaises(ConnectionError):
                        pending.result(timeout=15)
                self.proc.stderr.close()
                self.start()
                with self.client() as client:
                    outcome = test_restore_assembly.released(client, client.call(operation, request_id=request,
                                                                                 **args))
                self.assertTrue(outcome["replayed"])
                from upms import recovery_log
                log_bytes = Path(self.product_cfg.local_log).read_bytes()
                frames, tail = recovery_log.read_frames(log_bytes)
                self.assertEqual(tail, len(log_bytes))
                # The logged operation is tied to the canonical row that owns its replay receipt.
                positions = self.sql_target("SELECT log_position FROM canonical.idempotency WHERE operation=%s"
                                            " AND outcome='committed'", (kind,))
                self.assertEqual(len(positions), 1)
                self.assertGreater(len(frames), positions[0][0])

    @unittest.skipUnless(shutil.which("strace"), "needs syscall inspection")
    def test_S1_S7_W19_W20_frontends_worker_and_daemon_process_boundaries(self):
        source = """
import atexit
import importlib
import os
import sys
import psycopg

component, socket_path, key_store, *arguments = sys.argv[1:]
observed = dict(socket=0, key_store=0, writes=0)

def audit(event, args):
    if event == 'socket.connect' and args[1] == socket_path:
        observed['socket'] += 1
    if event == 'open':
        path, _, flags = args
        if path == key_store:
            observed['key_store'] += 1
        if flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT):
            observed['writes'] += 1

def database_is_forbidden(*args, **kwargs):
    raise RuntimeError('unexpected front-end database connection')

if component in ('cli', 'mcp'):
    psycopg.connect = database_is_forbidden
sys.addaudithook(audit)
atexit.register(lambda: print('fixture-audit', observed['socket'], observed['key_store'], observed['writes'],
                              file=sys.stderr))
sys.exit(importlib.import_module('upms.' + component).main(arguments))
"""
        for component, params, messages in (
                ("cli", ["status"], ""),
                ("mcp", [], "\n".join(json.dumps(message) for message in (
                    {"jsonrpc": "2.0", "id": 1, "method": "initialize",
                     "params": {"protocolVersion": "2025-06-18",
                                "clientInfo": {"name": "codex", "version": "fixture"}}},
                    {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                     "params": {"name": "upms_save_note", "arguments": {
                         "text": "Synthetic frontend fixture.", "declarations": [{"kind": "none"}]}}},
                )) + "\n"),
                ("worker", ["--once"], "")):
            with self.subTest(component=component):
                run = subprocess.run(["strace", "-f", "-qq", "-e", "trace=bind,listen",
                                      sys.executable, "-c", source, component,
                                      self.product_cfg.socket, self.product_cfg.key_store,
                                      "--config", str(self.path), *params],
                                     input=messages, text=True, capture_output=True,
                                     env=self.child_env(), timeout=30)
                self.assertEqual(run.returncode, 0)
                audit, = [line for line in run.stderr.splitlines() if line.startswith("fixture-audit ")]
                sockets, kms_opens, writes = map(int, audit.split()[1:])
                self.assertGreater(sockets, 0)
                self.assertEqual(kms_opens, 0)
                self.assertTrue(not any(token in run.stderr for token in ("bind(", "listen(")),
                                "non-core created a listener")
                if component in ("cli", "mcp"):
                    self.assertEqual(writes, 0)
                if component == "mcp":
                    response = json.loads(run.stdout.splitlines()[-1])
                    self.assertFalse(response["result"]["isError"])
                self.assertTrue("Synthetic frontend fixture." not in run.stderr)

        self.stop()
        trace = self.root / "listener-syscalls"
        self.proc = subprocess.Popen(["strace", "-D", "-qq", "-e", "trace=bind,listen",
                                      "-o", str(trace), sys.executable, "-m", "upms.daemon",
                                      "--config", str(self.path)], stderr=subprocess.PIPE,
                                     env=self.child_env(), bufsize=0, start_new_session=True)
        self.await_line(self.proc, (b"upmsd: serving",))
        listeners = [line.split() for line in Path("/proc/net/unix").read_text().splitlines()[1:]]
        self.assertEqual(sum(len(row) == 8 and row[3] == "00010000"
                             and row[7] == self.product_cfg.socket for row in listeners), 1)
        self.stop()
        calls = trace.read_text()
        self.assertEqual(calls.count("bind("), 1)
        self.assertEqual(calls.count("listen("), 1)
        self.assertFalse("AF_INET" in calls)

    def test_X15_real_stalled_MCP_pipe_terminates_at_the_send_timeout(self):
        import fcntl
        import selectors
        from time import monotonic

        with self.client() as client:
            target = self.capture(client, "synthetic " * 900)
        process = subprocess.Popen([sys.executable, "-m", "upms.mcp", "--config", str(self.path)],
                                   stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   env=self.child_env(), bufsize=0)
        try:
            def send(method, identity, params):
                process.stdin.write((json.dumps({"jsonrpc": "2.0", "id": identity,
                                                 "method": method, "params": params}) + "\n").encode())
            capacity = fcntl.fcntl(process.stdout.fileno(), fcntl.F_SETPIPE_SZ, 4096)
            send("initialize", 1, {"protocolVersion": "2025-06-18",
                                   "clientInfo": {"name": "codex", "version": "fixture"}})
            with selectors.DefaultSelector() as ready:
                ready.register(process.stdout, selectors.EVENT_READ)
                self.assertTrue(ready.select(15))
                self.assertIn("result", json.loads(process.stdout.readline()))
            began = monotonic()
            send("tools/call", 2, {"name": "upms_expand", "arguments": {"revision": target, "detail": "full"}})
            self.assertEqual(process.wait(10), 3)
            self.assertGreaterEqual(monotonic() - began, 1.0)
            result = process.stdout.read()
            self.assertEqual(len(result), capacity)
            self.assertFalse(result.endswith(b"\n"))
        finally:
            if process.poll() is None:
                process.kill()
                process.wait(10)
            for fd in (process.stdin, process.stdout, process.stderr):
                fd.close()

    def test_BK6_W28_local_and_declared_copy_status_and_warning_match_L0(self):
        targets = {kind: self.root / kind for kind in ("local", "declared_off_machine")}
        for path in targets.values():
            path.mkdir()
        for kind in ("local", "declared_off_machine", None):
            with self.subTest(target=kind):
                with self.client() as client:
                    previous = client.call("backup_status")["configuration"]["revision_no"]
                    requested = [] if kind is None else [{"target_id": new_id(), "class": kind, "policy": "dated",
                                                          "locator": {"path": str(targets[kind])}}]
                    applied = client.call("backup_config_set", **self.authorization(), expected_revision=previous,
                                          request_id=new_id(), targets=requested)
                    self.assertEqual(applied["revision_no"], previous + 1)
                    if requested:
                        outcomes = client.call("backup_run")["outcomes"]
                        self.assertEqual([item["state"] for item in outcomes], ["current"])
                    self.capture(client)
                protection = self.result(self.front("status"))["protection"]
                row = "declared_only" if kind == "declared_off_machine" else "none"
                self.assertEqual(protection["would_lose"]["row"], row)
                self.assertEqual(protection["warnings"], ["no_verified_off_machine_copy"])
                self.assertFalse(protection["replica_synchronized"])
                l0 = self.front("overview", "--level", "L0")
                self.assertEqual(l0.returncode, 0)
                rendered = l0.stdout.splitlines()[2:]
                self.assertEqual(sum(protection["l0_line"] in line for line in rendered), 1)

    def test_SLICE1_real_cli_refuses_validated_decision_without_new_record(self):
        count = "SELECT count(*) FROM canonical.coordination"
        before = self.sql_target(count)
        payload = {"kind": "decision", "key": "synthetic case", "value": "synthetic validated result",
                   "declarations": [{"kind": "none"}], "decision": {"status": "validated"}}
        offered = self.front("record-coordination", input_text=json.dumps(payload))
        self.assertEqual(offered.returncode, 0)
        ref = json.loads(offered.stdout.splitlines()[1])["key_offer"]["offer_id"]
        wire = {**payload, "key_offer_ref": ref, "key_choice": {"new": {"label": payload["key"], "language": "en"}}}
        reply = self.front("record-coordination", input_text=json.dumps(wire))
        self.assertEqual(reply.returncode, 1)
        self.assertTrue("validated_not_accepted" in reply.stderr or "validated_not_accepted" in reply.stdout)
        self.assertEqual(self.sql_target(count), before)

    def test_X26_restart_with_archive_holding_missing_object_does_not_repair_on_start(self):
        with self.client() as client:
            target = self.capture(client)
            path = self.backup(client)
        self.stop()
        store = objectstore.ObjectStore(self.product_cfg.objects)
        try:
            self.assertTrue(store.remove(target))
        finally:
            store.close()
        self.assertTrue(path.exists())
        self.start()
        with self.client() as client:
            status = client.call("status")
            self.assertIn({"revision_id": target, "state": "payload_unavailable"}, status["payload_repairs"])
            response = client.call("expand", revision=target, detail="full")
            self.assertEqual(json.loads(response["envelope"])["error"]["error"], "payload_unavailable")
            self.assertIsNone(response.get("content"))

    def test_V68_real_daemon_store_and_socket_owned_by_service_user_with_private_modes(self):
        import stat

        for path, mode in ((self.product_cfg.objects, 0o700), (self.product_cfg.pg_socket_dir, 0o700),
                           (str(Path(self.product_cfg.socket).parent), 0o700), (self.product_cfg.socket, 0o600)):
            metadata = os.lstat(path)
            self.assertEqual((metadata.st_uid, stat.S_IMODE(metadata.st_mode)), (os.geteuid(), mode))

    def test_AUTH1_refused_hello_cannot_capture_through_real_MCP(self):
        from upms import credentials

        with self.client() as client:
            self.assertTrue(client.call("ping")["configured"])
        count = "SELECT count(*) FROM canonical.event"
        before = self.sql_target(count)
        path = Path(self.places().path("mcp"))
        credential = credentials.read_credential(str(path))
        original = path.read_bytes()
        self.addCleanup(path.write_bytes, original)
        path.write_bytes(original.replace(credential.hex().encode(), (b"0" * (2 * len(credential)))))
        self.assertTrue(path.read_bytes() != original, "fixture left the MCP credential unchanged")
        messages = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize",
             "params": {"protocolVersion": "2025-03-26", "clientInfo": {"name": "codex", "version": "fixture"}}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
             "params": {"name": "upms_save_note", "arguments": {"text": "Synthetic refused mutation.",
                                                               "declarations": [{"kind": "none"}]}}},
        ]
        denied = subprocess.run([sys.executable, "-m", "upms.mcp", "--config", str(self.path)],
                                input="\n".join(map(json.dumps, messages)) + "\n", capture_output=True, text=True,
                                env=self.child_env(), timeout=20)
        self.assertEqual((denied.returncode, denied.stdout, denied.stderr),
                         (2, "", "upms-mcp: unauthenticated\n"))
        self.assertEqual(self.sql_target(count), before)

    def test_BK7_BK9_W28_process_kill_has_no_archive_and_acknowledged_mode_none_survives(self):
        with self.client() as client:
            status = client.call("backup_status")
            archive_path = self.backup(client)
            self.capture(client)
        self.assertEqual(status["mode"], "archive")
        self.assertEqual(status["would_lose"]["row"], "none")
        self.assertIn("no_verified_off_machine_copy", status["warnings"])
        old_files = {entry.name for entry in self.target.iterdir()}

        self.proc.kill()
        self.assertEqual(self.proc.wait(20), -9)
        self.proc.stderr.close()
        self.start()
        self.assertEqual({entry.name for entry in self.target.iterdir()}, old_files)
        self.assertTrue(archive_path.exists())
        # Use a genuinely fresh mode-none instance so no previous archive can survive machine loss.
        self.stop()
        from upms.cli import init
        from upms import config
        fresh = self.root / "fresh"
        self.path = init(data_dir=str(fresh / "d"), config_dir=str(fresh / "c"), runtime_dir=str(fresh / "r"),
                         pg_bin=test_restore_assembly.PG_BIN, quota_bytes=1 << 30, allocation_bytes=4 << 30)
        self.product_cfg = config.load(self.path)
        self.start()
        with self.client() as client:
            revisions = [self.capture(client) for _ in range(2)]
            status = client.call("backup_status")
        self.assertEqual(status["mode"], "none")
        self.assertEqual(status["would_lose"], {"row": "none", "text": "everything"})
        self.assertEqual(status["warnings"], ["no_verified_off_machine_copy"])
        self.proc.kill()
        self.assertEqual(self.proc.wait(20), -9)
        self.proc.stderr.close()
        self.start()
        with self.client() as client:
            for revision in revisions:
                reply = client.call("expand", revision=revision, detail="full")
                self.assertIsNotNone(reply.get("right_id"))
                self.assertIn("Synthetic restore fixture.", reply["content"])
                test_restore_assembly.released(client, reply)
        self.stop()
        shutil.rmtree(fresh / "d")
        self.assertFalse((fresh / "d").exists())

    def test_BK8_disk_edit_is_inert_and_kit_secret_is_absent_from_real_instance(self):
        from upms import archive

        with self.client() as client:
            previous = client.call("backup_status")
            self.backup(client)
        kit = archive.Kit.parse(self.kit_file.read_text())
        secret = kit.recovery_identity.encode()
        needles = (secret, secret.hex().encode(), base64.b64encode(secret))
        config_path = Path(self.path)
        old = config_path.read_bytes()
        self.addCleanup(config_path.write_bytes, old)
        config_path.write_bytes(old + b"\n[backup]\nreplica_enabled = true\n")
        with self.client() as client:
            after = client.call("backup_status")
        self.assertEqual((after["mode"], after["configured_replica"]),
                         (previous["mode"], previous["configured_replica"]))
        self.stop()
        config_path.write_bytes(old)
        # A non-dumpable process must sample its own environment. Emit only the outcome.
        source = """
import atexit
import os
import sys
from upms.daemon import main

def inspect_environment():
    values = b'\\0'.join(os.environb.values())
    needles = (b'AGE-SECRET-KEY-', b'4147452d5345435245542d4b4559', b'QUdFLVNFQ1JFVC1LRVk')
    print('kit_environment_absent=' + str(not any(needle in values for needle in needles)),
          file=sys.stderr, flush=True)

atexit.register(inspect_environment)
sys.exit(main())
"""
        self.proc = subprocess.Popen([sys.executable, "-c", source, "--config", str(self.path)],
                                     stderr=subprocess.PIPE, env=self.child_env(), start_new_session=True)
        self.await_line(self.proc, (b"upmsd: serving",))
        self.proc.terminate()
        self.assertEqual(self.proc.wait(30), 0)
        diagnostics = self.proc.stderr.read()
        self.assertTrue(b"kit_environment_absent=True" in diagnostics, "kit identity found in daemon environment")
        self.assertTrue(all(needle not in diagnostics for needle in needles), "kit identity found in daemon log")
        for path in self.root.rglob("*"):
            if path in (self.kit_file, config_path) or path.is_symlink() or not path.is_file():
                continue
            with path.open("rb") as file:
                tail = b""
                width = max(map(len, needles))
                while data := file.read(1 << 20):
                    self.assertTrue(all(needle not in tail + data for needle in needles),
                                    "kit private key retained in instance files")
                    tail = (tail + data)[-width:]
