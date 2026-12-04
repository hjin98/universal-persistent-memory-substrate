"""Remaining 16c-6c cases exercised against PostgreSQL and daemon owners."""
from __future__ import annotations

import base64
from contextlib import nullcontext, redirect_stdout
from datetime import datetime, timezone
import io
import json
import os
from pathlib import Path
import pty
import tempfile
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
from . import test_daemon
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
        # This enumeration lives in the test harness. The product inventory
        # only asks whether a known key has a cached copy.
        with cache._lock:
            metadata = [dict(kind=kinds[(identity, version)], key_id=identity, version=version,
                             unwrapped_at=copy.unwrapped_at)
                        for (identity, version), (_, copy) in cache._entries.items()]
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
                self.assertEqual(self.envelope(self.expand(revision=target))["error"],
                                 {"error": "not_found_or_unauthorized"})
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
