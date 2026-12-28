"""16b cases driven through their authenticated daemon connection."""
from __future__ import annotations

import base64
from contextlib import nullcontext, redirect_stderr, redirect_stdout
import io
import json
import os
from pathlib import Path
import tempfile
from unittest.mock import Mock, patch

from upms import archive, canonical, cli, daemon, deletion, graph, hostcheck, protocol, worker
from upms.errors import UpmsError
from upms.ids import is_id, new_id
from upms.index_jobs import REBUILD
from upms.recovery_log import MAX_ENTRY_BYTES

from . import test_index, test_lifecycle


class OwnerTransport:
    def __init__(self, case):
        self.case = case
        self.conn = case.connection("cli")
        self.calls = []

    def call(self, operation, **args):
        self.calls.append(operation)
        reply = self.case.call(self.conn, operation, **args)
        if "error" in reply:
            raise UpmsError(reply["error"], **{key: item for key, item in reply.items()
                                               if key not in ("error", "id")})
        return reply["result"]


class DaemonBranches(test_lifecycle.LifecycleCase):
    def direct_cli(self, argv, data="", *, operation=None):
        transport = OwnerTransport(self)
        out, err = io.StringIO(), io.StringIO()
        settings = self.inst.cfg.settings()
        settings.pop("schema")
        sessions = settings.pop("sessions")
        with tempfile.TemporaryDirectory(dir=self.root) as root:
            path = Path(root) / "config.toml"
            path.write_bytes(cli.config.render(**settings, **sessions))
            with patch.object(cli, "_client", return_value=nullcontext(transport)), \
                    patch.object(cli, "disable_dumps"), patch("sys.stdin", io.StringIO(data)), \
                    redirect_stdout(out), redirect_stderr(err):
                code = cli.main(["--config", str(path), *argv])
        if operation is not None:
            self.assertEqual(transport.calls[:1], [operation])
        self.assertEqual(code, 0, err.getvalue())
        return out.getvalue(), transport.calls

    def test_X23_V66_owner_history_route(self):
        revision = self.direct("history route fixture")
        self.direct_cli(["history", self.logical(revision)], operation="get_history")

    def test_X23_V66_owner_overview_route(self):
        self.direct("overview route fixture")
        self.direct_cli(["overview", "--level", "L1"], operation="get_overview")

    def test_X23_V66_owner_context_route_reports_retrieval_not_evaluated(self):
        self.direct("context route fixture")
        out, _ = self.direct_cli(["context"], operation="get_context")
        retrieval = json.loads(out.splitlines()[1])["retrieval"]
        self.assertEqual(retrieval, {"items": [], "coverage": {"status": "not_evaluated",
                                                              "reason": "no_task_query"},
                                     "returned": 0, "omitted": 0, "more_windows": False})

    def test_X23_V66_owner_set_permissions_route(self):
        out, _ = self.direct_cli(["set-permissions"], json.dumps(self.permission_change("r---")),
                                 operation="set_permissions")
        self.assertEqual(json.loads(out)["outcome"], "committed")

    def test_W66_set_permissions_shows_its_request_identity_before_it_connects(self):
        """Amendment 26 (D-237): after a lost reply the owner repeats this request, and can read nothing about it."""
        class Terminal(io.StringIO):
            shown = ""

            def flush(self):
                self.shown = self.getvalue()

        with tempfile.TemporaryDirectory(dir=self.root) as root:
            settings = self.inst.cfg.settings()
            settings.pop("schema")
            path = Path(root) / "config.toml"
            sessions = settings.pop("sessions")
            path.write_bytes(cli.config.render(**settings, **sessions))
            given = new_id()
            for command, fields in (("set-permissions", {}), ("set-permissions", {"request_id": given}), ("set-scope-config", {})):
                out, err, before = io.StringIO(), Terminal(), []

                def connect(_, err=err, before=before):
                    before.append(err.shown)
                    raise ConnectionRefusedError

                with self.subTest(command, **fields), patch.object(cli, "_client", side_effect=connect), \
                        patch.object(cli, "disable_dumps"), patch("sys.stdin", io.StringIO(json.dumps(fields))), \
                        redirect_stdout(out), redirect_stderr(err):
                    self.assertEqual(cli.main(["--config", str(path), command]), 1)
                    name, _, identity = before[0].strip().partition("request_id=")
                    if command == "set-permissions":
                        self.assertEqual((name, is_id(identity)), ("upms: ", True))
                        self.assertEqual(identity, fields.get("request_id", identity))
                    else:
                        self.assertEqual(before, [""])
                    self.assertEqual(out.getvalue(), "")

    def permission_change(self, other):
        scope = self.ids["scope"]
        (revision,), = self.sql("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id = %s",
                                (scope,))
        return {"scope_id": scope, "expected_revision": revision,
                "entries": [{"who": "owner", "rights": "rwcm"}, {"who": "other", "rights": other}]}

    def sent_preview(self, owner, targets):
        fields = {"targets": targets, "request_id": new_id()}
        for _ in range(20):
            out = self.send(owner, "delete_preview", **fields)
            self.assertIsNone(self.envelope(out)["error"])
            page = json.loads(out["result"])
            if "confirmation_token" in page:
                return page
            fields["continuation_token"] = page["continuation_token"]
        self.fail("deletion preview did not finish paging")

    def test_X23_V66_owner_evidence_route(self):
        revision = self.direct("evidence route fixture")
        self.direct_cli(["evidence", revision], operation="get_evidence")

    def test_X23_V66_owner_expand_route(self):
        revision = self.direct("expand route fixture")
        self.direct_cli(["expand", revision], operation="expand")

    def test_X23_V66_owner_suppress_route(self):
        revision = self.direct("suppress route fixture")
        self.direct_cli(["suppress"], json.dumps({"target_revision": revision}), operation="suppress")

    def test_X23_V66_owner_lift_suppression_route(self):
        revision = self.direct("lift-suppression route fixture")
        self.applied("suppress", revision, conn=self.connection("cli"))
        self.direct_cli(["lift-suppression"], json.dumps({"target_revision": revision}), operation="lift_suppression")

    def test_X23_V66_owner_correct_route(self):
        revision = self.direct("correct route fixture")
        self.direct_cli(["correct"], json.dumps({"target_revision": revision, "replacement": "Corrected fixture"}),
                        operation="correct")

    def test_X23_V66_owner_redact_route(self):
        revision = self.direct("redact route fixture")
        replacement = self.applied("correct", revision, conn=self.connection("cli"),
                                   replacement="Corrected fixture")["revision_id"]
        self.direct_cli(["redact"], json.dumps(
            {"event_revision": replacement, "remove_spans": [{"byte_start": 0, "byte_end": 2}]}), operation="redact")

    def test_X23_V66_owner_explain_capture_route(self):
        self.direct_cli(["explain-capture"], operation="explain_capture")

    def test_X23_V66_owner_backup_status_route(self):
        self.direct_cli(["backup", "status"], operation="backup_status")

    def test_X23_V66_owner_backup_inventory_route(self):
        self.direct_cli(["backup", "inventory"], operation="backup_inventory")

    def test_X23_V66_owner_config_apply_route(self):
        out, _ = self.direct_cli(["config", "apply"], operation="config_apply")
        self.assertIn(f"unchanged; digest {self.inst.cfg.digest}", out)

    def test_C1_T64_declared_file_accepts_above_inline_and_keeps_only_R(self):
        raw = b"plain text. " * ((1 << 20) // 12 + 2)
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "fixture.txt"
            path.write_bytes(raw)
            out, calls = self.direct_cli(["add", "--file", str(path)])
        self.assertEqual(calls, ["capture_direct"])
        revision = out.strip()
        self.assertEqual(self.sql(
            "SELECT r.source_classes, e.payload_bytes FROM canonical.event e JOIN canonical.record r"
            " USING (tenant_id,revision_id) WHERE e.revision_id = %s", (revision,)),
            [(["R"], len(raw))])
        direct = self.connection("cli")
        for raw, expected in [(b"PK\x03\x04", "file_type"), (b"invalid\xff", "invalid_utf8")]:
            result = self.call(direct, "capture_direct", request_id=new_id(), file_type="text",
                               file_bytes=base64.b64encode(raw).decode())["result"]
            self.assertEqual(result["outcome"], "void")
            self.assertEqual(result["result"], {"error": "capture_rejected", "reason": expected})

    def test_V66_direct_expand_follows_the_wire_continuation(self):
        raw = "αβγδεζηθικ" * 4
        revision = self.direct(raw)
        args = ["expand", revision, "--detail", "full"]
        pages = []
        with patch("upms.reads.DIRECT_PAGE_CHARS", 7):
            for _ in range(20):
                out, trace = self.direct_cli(args)
                self.assertEqual(trace, ["expand", "begin_send", "end_send"])
                result = json.loads(out.splitlines()[1])
                pages.append(result["items"][0]["selected_span"]["bytes"])
                continuation = result["continuation_token"]
                if continuation is None:
                    break
                args = ["expand", "--continuation-token", continuation]
        self.assertGreater(len(pages), 1)
        self.assertEqual(pages[0][0], 0)
        self.assertEqual(pages[-1][1], len(raw.encode("utf-8")))
        self.assertTrue(all(left[1] == right[0] for left, right in zip(pages, pages[1:])))

    def test_W18_X25_X31_disk_reserve_blocks_capture_and_indexing_but_not_restrictions(self):
        revision = self.direct("retain at reserve")
        victim = self.direct("delete at reserve")
        owner = self.connection("cli")
        indexer = test_index.LocalIndexer(self)
        total = self.sql("SELECT count(*) FROM canonical.event")[0][0]
        self.assertEqual(self.ok(owner, "set_permissions", request_id=new_id(),
                                 **self.permission_change("r---"))["outcome"], "committed")
        with patch.object(archive.os, "statvfs", return_value=Mock(f_bavail=0, f_frsize=1)):
            result = self.call(owner, "capture_direct", request_id=new_id(), text="must not commit")
            self.assertEqual(result["error"], "disk_reserve")
            self.assertEqual(self.sql("SELECT count(*) FROM canonical.event"), [(total,)])
            with self.assertRaisesRegex(UpmsError, "disk_reserve"):
                indexer.call("index_begin", scope=self.ids["scope"], mode=REBUILD)
            self.assertEqual(self.envelope(self.ok(owner, "suppress", target_revision=revision,
                                                   request_id=new_id()))["result"]["status"], "suppressed")
            tag = self.ok(owner, "add_restriction_tag", target=revision, tag="restricted",
                          request_id=new_id())
            self.assertEqual(tag["outcome"], "committed")
            self.assertEqual(self.sql("SELECT restriction_tags FROM canonical.record WHERE revision_id = %s",
                                      (revision,)), [(["restricted"],)])
            head = self.inst.logged.log.head
            narrowed = self.ok(owner, "set_permissions", request_id=new_id(),
                               **self.permission_change("----"))
            self.assertEqual(narrowed["outcome"], "committed")
            self.assertGreater(self.inst.logged.log.head, head)
            preview = self.sent_preview(owner, [victim])
            self.assertFalse(preview["bulk"])
            self.assertEqual(preview["ancestry_coverage"], "bounded. Unreached derivatives are treated as affected.")
            head = self.inst.logged.log.head
            ack = self.send(owner, "delete_confirm", confirmation_token=preview["confirmation_token"],
                            request_id=new_id())
            envelope = self.envelope(ack)
            self.assertIsNone(envelope["error"])
            self.assertEqual(envelope["result"]["status"], "serving_blocked")
            self.assertIsNone(ack["result"])
            self.assertGreater(self.inst.logged.log.head, head)
            self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone WHERE logical_or_revision_id = %s",
                                      (victim,)), [(1,)])
            disk_status = self.ok(owner, "status")["disk"]
            self.assertEqual(disk_status["state"], "disk_reserve")
            self.assertGreaterEqual(disk_status["walk_seconds"], 0)
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.event"), [(total,)])

    def test_X25_stage_rechecks_capacity_after_index_key_work_started(self):
        self.direct("stage check fixture")
        owner = self.connection("cli")
        indexer = test_index.LocalIndexer(self)
        indexer.call("index_begin", scope=self.ids["scope"], mode=REBUILD)
        self.addCleanup(indexer.call, "index_abort")
        self.assertEqual(self.call(owner, "index_stage", bytes=1)["error"], "forbidden")
        with patch.object(archive.os, "statvfs", return_value=Mock(f_bavail=0, f_frsize=1)):
            with self.assertRaisesRegex(UpmsError, "disk_reserve"):
                indexer.call("index_stage", bytes=512)

    def test_X25_publication_rechecks_capacity_after_staging_and_allows_retry(self):
        self.direct("publication admission fixture")
        indexer = test_index.LocalIndexer(self)
        build = worker.Worker(self.tenant, self.worker_dsn, self.inst.store, indexer, admit_staging=True)
        space = Mock(f_bavail=1 << 40, f_frsize=1)
        staged = []

        def staged_then_full(segment):
            staged.append(segment.identity)
            self.assertEqual(self.sql("SELECT count(*) FROM serving.e1_body WHERE segment_id = %s",
                                      (segment.identity,)), [(1,)])
            space.f_bavail = 0

        # One batch holds the scope, also after the file of over 1 MiB that another test of this class stores.
        with (patch.object(archive.os, "statvfs", return_value=space),
              patch.object(self.inst.index_jobs, "batch_bytes", 1 << 30)):
            with self.assertRaisesRegex(UpmsError, "disk_reserve"):
                build.build(self.ids["scope"], REBUILD, before_publish=staged_then_full)
            self.assertEqual(len(staged), 1)
            for table in ("canonical.segment", "serving.e1_body"):
                self.assertEqual(self.sql(f"SELECT count(*) FROM {table} WHERE segment_id = %s", (staged[0],)),
                                 [(0,)])
            space.f_bavail = 1 << 40
            retried = build.build(self.ids["scope"], REBUILD)
            self.assertEqual(self.sql("SELECT state FROM canonical.segment WHERE segment_id = %s",
                                      (retried.identity,)), [("published",)])

    def test_W18_capture_and_index_admission_do_not_walk_the_tree(self):
        disk = self.inst.committer.disk
        indexer = test_index.LocalIndexer(self)
        self.addCleanup(indexer.call, "index_abort")
        real_walk = archive.tree_size

        def measure(path):
            self.assertFalse(self.inst.committer._commit_lock._is_owned())
            return real_walk(path)

        with patch.object(archive, "tree_size", side_effect=measure) as walked:
            disk.refresh()
            self.direct("off-lock fixture")
            indexer.call("index_begin", scope=self.ids["scope"], mode=REBUILD)
            indexer.call("index_stage", bytes=512)
            walked.assert_called_once()

    def test_X25_rebuild_queue_saturation_keeps_existing_identity_and_reports_it(self):
        owner = self.connection("cli")
        first, waiting = new_id(), new_id()
        with patch("upms.index_jobs.REBUILD_QUEUE_LIMIT", 1), patch("upms.daemon.REBUILD_QUEUE_LIMIT", 1):
            self.assertEqual(self.ok(owner, "rebuild", request_id=first, tier="E1"), {"state": "pending"})
            self.assertEqual(self.ok(owner, "rebuild", request_id=first, tier="E1"), {"state": "pending"})
            refused = self.call(owner, "rebuild", request_id=waiting, tier="E2")
            self.assertEqual((refused["error"], refused["reason"]), ("processing_deferred", "queue_saturated"))
            status = self.ok(owner, "status")
            self.assertEqual(status["queue_depth"]["explicit_rebuilds"], 1)
            self.assertTrue(status["processing"]["deferred"])
        self.sql("DELETE FROM serving.e1_rebuild WHERE request_id = %s", (first,))

    def test_HC1_owner_only_host_report_and_status(self):
        report = {"run": {"checker_sha256": "fixture", "python": "3.12", "time": "2040-01-01T00:00:00+00:00"},
                  "findings": [hostcheck.checker.finding("swap", "WARN", "fixture warning", "detail", "action")]}
        owner = self.connection("cli")
        self.d.host_checks._publish(report)
        with patch.object(self.d.host_checks, "check", return_value=report) as check:
            for operation in ("hostcheck", "status"):
                refused = json.loads(self.call(self.mcp, operation)["result"]["envelope"])
                self.assertEqual((refused["error"]["error"], refused.get("result")), ("forbidden", None))
            check.assert_not_called()
            self.assertEqual(self.ok(owner, "hostcheck"), report)
            check.assert_called_once()
        findings = self.ok(owner, "status")["hostcheck"]
        self.assertEqual((findings["warnings"], findings["unknowns"]), (1, 0))
        self.assertEqual(findings["findings"][0]["action"], "action")
        self.assertNotIn("detail", findings["findings"][0])

        def greeting(transmitter):
            wire = io.BytesIO()
            protocol.write_frame(wire, {"op": "hello", "owner_credential": self.secret["owner"].hex(),
                                        "transmitter_credential": self.secret[transmitter].hex()})
            wire.seek(0)
            response = io.BytesIO()
            connection = daemon.Connection(self.d, daemon.Peer(os.getpid(), os.geteuid(), os.getegid()))
            self.d.serve(connection, wire, response)
            return json.loads(response.getvalue())["result"]

        self.assertNotIn("hostcheck_notices", greeting("mcp"))
        self.assertEqual(greeting("cli")["hostcheck_notices"][0]["summary"], "fixture warning")
        self.assertNotIn("hostcheck_notices", greeting("cli"))

    def test_X5_preview_cut_keeps_unreached_derived_units_covered_by_barrier(self):
        source = self.own("original body of 16b fanout")
        untouched = self.own("authored sentinel")
        authored = self.own("authored descendant", declarations=[
            {"kind": "referent", "mention": "source", "referent_ref": source}])
        generated = {self.applied_rendering(source) for _ in range(5)}
        with patch.object(graph, "NODES", 4):
            owner = self.connection("cli")
            evidence = self.inspect("get_evidence", owner, item=source)["evidence"]
            self.assertIn({"kind": "ancestry_coverage", "state": "truncated"}, evidence)
            out = self.ok(owner, "delete_preview", targets=[source], request_id=new_id())
            result = json.loads(out["result"])
            self.assertIn("truncated", result["ancestry_coverage"])
            self.assertLess(len(result["items"]), 6)
            self.ok(owner, "begin_send", right_id=out["right_id"])
            self.ok(owner, "end_send", right_id=out["right_id"])
            confirmed = self.ok(owner, "delete_confirm", confirmation_token=result["confirmation_token"],
                                request_id=new_id())
            self.assertIsNone(self.envelope(confirmed)["error"])
        tombstones = {ref for ref, in self.sql("SELECT logical_or_revision_id FROM canonical.tombstone")}
        self.assertTrue({source, *generated} <= tombstones)
        self.assertNotIn(untouched, tombstones)
        self.assertNotIn(authored, tombstones)
        fields = {"item": authored}
        evidence = []
        for _ in range(20):
            out = self.send(owner, "get_evidence", **fields)
            envelope = self.envelope(out)
            self.assertIsNone(envelope["error"])
            self.assertIsNotNone(out["result"], envelope["status"])
            evidence.extend(json.loads(out["result"])["evidence"])
            if not envelope["next_calls"]:
                self.assertEqual(envelope["counts"]["remaining"], 0)
                break
            next_call, = envelope["next_calls"]
            self.assertEqual(next_call["tool"], "upms_get_evidence")
            fields = next_call["args"]
            self.assertIn("continuation_token", fields)
        else:
            self.fail("authored descendant evidence did not finish paging")
        self.assertIn({"kind": "declaration", "declaration_kind": "referent", "referent": "input deleted"}, evidence)

    def test_BULK1_X5_T84_manifest_above_one_mib_is_accepted_in_several_entries(self):
        victim = self.direct("whole-scope manifest fixture")
        scope = self.ids["scope"]
        owner = self.connection("cli")
        preview = self.sent_preview(owner, {"scope": scope})
        self.assertTrue(preview["bulk"])
        head = self.inst.logged.log.head
        deletion_rows = self.sql("SELECT count(*) FROM canonical.deletion")
        tombstones = self.sql("SELECT count(*) FROM canonical.tombstone")
        fresh = deletion._fresh

        def large_manifest(conn, committer, caller, row):
            manifest = fresh(conn, committer, caller, row)
            unit = {"ref": victim, "scope": scope, "kind": "event", "created": 1, "ingestion": "a" * 64}
            count = MAX_ENTRY_BYTES // (len(canonical.dumps(unit)) + 1) + 1
            manifest["units"] = [
                {**unit, "ref": base64.b32encode(i.to_bytes(16, "big")).decode("ascii")[:26].lower()}
                for i in range(1, count + 1)
            ]
            size = len(canonical.dumps(manifest["units"]))
            self.assertLess(MAX_ENTRY_BYTES, size)
            self.assertLess(size, MAX_ENTRY_BYTES + 4096)
            return manifest

        with patch.object(deletion, "_fresh", side_effect=large_manifest):
            confirmed = self.ok(owner, "delete_confirm", confirmation_token=preview["confirmation_token"],
                                request_id=new_id())
        self.assertIsNone(self.envelope(confirmed)["error"])
        self.assertGreater(self.inst.logged.log.head, head + 2)
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.deletion"), [(deletion_rows[0][0] + 1,)])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone"), tombstones)
