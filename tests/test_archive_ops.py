"""Increment 14b archive operations, separated from the writer's earlier library checks."""
from __future__ import annotations

import datetime as dt
import fcntl
import hashlib
import io
import json
import os
import shutil
import socket
import tempfile
import threading
from types import SimpleNamespace
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
from pathlib import Path
from time import perf_counter
from unittest import mock

from psycopg.types.json import Jsonb

from upms import archive, archive_ops, backup, backup_worker, cli, daemon, deletion, lexical, overview, reconcile, restore
from upms.errors import UpmsError
from upms.ids import new_id

from . import test_backup, test_deletion, test_index, test_lifecycle, test_restore
from .test_session_capture import NONE

UTC = dt.timezone.utc
PG_BIN = os.environ.get("UPMS_PG_BIN")


class ArchiveOpsLogic(unittest.TestCase):
    def test_BK7_daily_slot_uses_local_wall_clock(self):
        slot = dt.datetime(2026, 11, 21, 3).astimezone(UTC)
        before = dt.datetime(2026, 11, 21, 2, 59).astimezone(UTC)
        self.assertEqual(archive_ops.daily_slot(slot, backup.DEFAULT_SCHEDULE), slot)
        self.assertEqual(archive_ops.daily_slot(before, backup.DEFAULT_SCHEDULE),
                         dt.datetime(2026, 11, 20, 3).astimezone(UTC))

    def test_BK5_expiry_uses_stated_bound_and_utc(self):
        start = dt.datetime(2026, 11, 22, 3, tzinfo=dt.timezone(dt.timedelta(hours=-6)))
        self.assertIsNone(reconcile.expiry("unknown", start))
        self.assertEqual(reconcile.expiry({"seconds": 86400}, start), "2026-11-23T09:00:00+00:00")
        self.assertEqual(reconcile.POLICY_NOTICE, "expired by the provider's stated policy, not verified")

    def test_BK5_cli_reconcile_scope_and_exit_status(self):
        client = mock.MagicMock()
        client.__enter__.return_value = client
        identity, target = new_id(), new_id()
        auth = {"reason": "restore custody", "credential": "fixture"}
        with mock.patch.object(cli, "disable_dumps"), mock.patch.object(cli.config, "load"), \
                mock.patch.object(cli, "_client", return_value=client), mock.patch("sys.stdout", io.StringIO()), \
                mock.patch("sys.stdin.isatty", return_value=True), mock.patch("sys.stderr.isatty", return_value=True), \
                mock.patch.object(cli.getpass, "getpass", return_value=auth["credential"]) as prompt:
            base = ["backup", "reconcile", identity, "--reason", auth["reason"]]
            client.call.return_value = {"state": "open"}
            self.assertEqual(cli.main([*base, "--targets", target]), 1)
            client.call.assert_called_once_with("backup_reconcile", restore_id=identity,
                                                targets=[target], none=False, **auth)
            client.reset_mock()
            client.call.return_value = {"state": "attested_none"}
            self.assertEqual(cli.main([*base, "--none"]), 0)
            client.call.assert_called_once_with("backup_reconcile", restore_id=identity, targets=[], none=True, **auth)
            self.assertEqual(prompt.call_count, 2)

    def test_BK8_cli_attest_copy_prompts_for_owner_credential(self):
        client = mock.MagicMock()
        client.__enter__.return_value = client
        client.call.return_value = {"right_id": None, "envelope": '{"error":null}'}
        deletion_id, copy_id = new_id(), new_id()
        with mock.patch.object(cli, "disable_dumps"), mock.patch.object(cli.config, "load"), \
                mock.patch.object(cli, "_client", return_value=client), mock.patch("sys.stdout", io.StringIO()), \
                mock.patch("sys.stdin.isatty", return_value=True), mock.patch("sys.stderr.isatty", return_value=True), \
                mock.patch.object(cli.getpass, "getpass", return_value="fixture") as prompt:
            self.assertEqual(cli.main(["deletion", "attest-copy", deletion_id, copy_id, "--reason", "custody"]), 0)
        prompt.assert_called_once()
        client.call.assert_called_once_with("deletion_attest", deletion_id=deletion_id, copy=copy_id,
                                            kind="attest_copy", request_id=mock.ANY,
                                            credential="fixture", reason="custody")

    def test_BK7_shutdown_retains_capture_until_attempt_returns(self):
        instance = mock.Mock()
        instance.cfg.data_dir = self.enterContext(tempfile.TemporaryDirectory())
        callback_entered, release, stopped = (threading.Event() for _ in range(3))

        def attempt():
            callback_entered.set()
            if not release.wait(5):
                raise RuntimeError("fixture failed to release archive")

        instance.archives.orderly_shutdown.side_effect = attempt
        server = daemon.Daemon(instance)
        server._configured = True
        with mock.patch.object(server, "shutdown", side_effect=stopped.set):
            server.terminate()
            try:
                self.assertTrue(callback_entered.wait(5))
                self.assertFalse(stopped.is_set())
                server.terminate()
                instance.archives.orderly_shutdown.assert_called_once()
            finally:
                release.set()
            self.assertTrue(stopped.wait(5))

    def test_BK7_elapsed_shutdown_records_timeout_without_waiting_for_a_transfer(self):
        ops = archive_ops.ArchiveOperations(mock.Mock(cfg=SimpleNamespace(data_dir="/fixture")),
                                            new_id(), log=mock.Mock())
        with mock.patch.object(ops, "_record_timeout") as record:
            ops.orderly_shutdown(timeout=0)
        self.assertTrue(ops.closing.is_set())
        self.assertTrue(ops.cancelled.is_set())
        record.assert_called_once_with(None)

    def test_BK7_unrecorded_refusal_backs_off_until_clock_boundary(self):
        start = dt.datetime(2026, 11, 23, tzinfo=UTC)
        for code, fields in (("archive_failed", {"reason": "disk_reserve"}), ("restore_unresolved", {})):
            with self.subTest(code=code):
                ops = archive_ops.ArchiveOperations(mock.Mock(cfg=SimpleNamespace(data_dir="/fixture")),
                                                    new_id(), log=mock.Mock())
                writer = mock.Mock()
                writer._conn.side_effect = lambda: nullcontext()
                writer.run.side_effect = [UpmsError(code, **fields), []]
                deadline = start + archive_ops.ARCHIVE_RETRY_DELAY
                with mock.patch.object(ops, "writer", return_value=writer), \
                        mock.patch.object(reconcile, "expire_due") as expire, \
                        mock.patch.object(archive_ops, "due_targets", return_value=["target"]), \
                        mock.patch.object(backup, "_now", return_value=start) as now:
                    ops.tick()
                    self.assertEqual(ops.retry_status(), {"reason": fields.get("reason", code),
                                                          "retry_at": deadline.isoformat()})
                    now.return_value = deadline - dt.timedelta(seconds=1)
                    ops.tick()
                    writer.run.assert_called_once_with(targets=["target"])
                    now.return_value = deadline
                    ops.tick()
                self.assertEqual(writer.run.call_count, 2)
                self.assertEqual(expire.call_count, 3)
                self.assertIsNone(ops.retry_status())

    def test_U0_disable_marker_on_scratch_is_retried_and_reaches_the_other_targets(self):
        slot = Path(backup.gateb_entry._paths().mounts) / "verify"
        slot.mkdir(parents=True)
        self.addCleanup(slot.rmdir)
        table = Path(backup.gateb_entry._paths().proc) / "self/mountinfo"
        table.parent.mkdir(parents=True, exist_ok=True)
        self.assertFalse(table.exists())
        table.write_text(f"101 9 253:1 / {slot} rw shared:1 - ext4 /dev/mapper/upms-verify rw\n")
        self.addCleanup(table.unlink)

        def remote(name, path):
            return {"target_id": name, "class": "remote", "policy": "single",
                    "locator": {"remote": name, "path": path, "backend": "local"}}

        with tempfile.TemporaryDirectory() as root:
            instance = mock.Mock(cfg=SimpleNamespace(data_dir=root, tenant="fixture"))
            log = mock.Mock()
            ops = archive_ops.ArchiveOperations(instance, new_id(), log=log)
            # The first two names resolve to this machine's disk.
            dump = {"direct": {"type": "local"}, "alias": {"type": "alias", "remote": str(slot)},
                    "good": {"type": "local"}, "away": {"type": "webdav"}, "wrapped": {"type": "crypt"}}
            transfer = mock.Mock(config_dump=lambda: dump, target=lambda settings: settings["target_id"])
            local = {"target_id": "local", "class": "local", "policy": "single", "locator": {"path": str(slot)}}
            pending = [remote("direct", str(slot / "copies")), remote("alias", ""), local,
                       remote("wrapped", "copies"), remote("good", root),
                       remote("away", "copies")]
            writer = mock.Mock(locked=lambda: nullcontext(0))
            with (mock.patch.object(ops, "_transfer", side_effect=lambda _: nullcontext(transfer)),
                  mock.patch.object(ops, "_put_marker", return_value=True) as put,
                  mock.patch.object(archive_ops.disable_marker, "encode", return_value=("marker", b"fixture"))):
                ops._publish_marker(writer, SimpleNamespace(position=7, body={"time": None}), pending)
            self.assertEqual([call.args[0] for call in put.call_args_list], ["good", "away"])
            self.assertEqual(log.call_args_list, [mock.call("disable_marker_retry")] * 4)
            self.assertEqual(ops._published_markers, {(7, "good"), (7, "away")})

    def test_BK7_shutdown_budget_does_not_shorten_archive_pin(self):
        instance = mock.Mock()
        with tempfile.TemporaryDirectory() as root:
            instance.cfg.data_dir = root
            instance.cfg.tenant = "fixture"
            instance.logged.committer.tenant_id = "fixture"
            ops = archive_ops.ArchiveOperations(instance, new_id(), log=mock.Mock())
            with mock.patch.object(archive_ops, "monotonic", return_value=20):
                ops.deadline = 140
                writer = ops.writer()
        self.assertEqual(writer.build_seconds, 120)
        self.assertEqual(writer.pin_seconds, archive.PIN_SECONDS)


@unittest.skipUnless(shutil.which("rclone"), "requires rclone's local backend")
class TransferProcess(unittest.TestCase):
    def test_BK7_read_only_descriptor_passes_only_sealed_bytes_to_rclone(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            config = root / "rclone.conf"
            config.write_text("[fixture]\ntype = local\n")
            config.chmod(0o600)
            dest = root / "target"
            dest.mkdir()
            locator = {"remote": "fixture", "path": str(dest), "backend": "local"}
            target = backup.RcloneTarget(new_id(), locator, str(config))
            name = archive.archive_name("fixture", dt.datetime.now(UTC), archive.new_archive_id())
            sealed = root / "sealed"
            sealed.write_bytes(b"only the sealed archive bytes")
            with sealed.open("rb") as source:
                def descriptor(*_):
                    return b"A", [os.dup(source.fileno())], 0, None

                with mock.patch.object(socket, "recv_fds", side_effect=descriptor):
                    backup_worker._put(target, name, None, io.BytesIO())
                    with self.assertRaises(FileExistsError):
                        backup_worker._put(target, name, None, io.BytesIO())
            self.assertEqual((dest / name).read_bytes(), sealed.read_bytes())

    def test_BK7_separate_process_receives_only_sealed_file_and_target(self):
        # Probe the same Unix socket transport before starting a separate process.
        left, right = socket.socketpair()
        with left, right:
            try:
                left.sendall(b"x")
                self.assertEqual(right.recv(1), b"x")
            except PermissionError:
                self.skipTest("Unix socket data transfer unavailable in this environment")
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            private = root / "owner" / "backup"
            private.mkdir(mode=0o700, parents=True)
            config, sealed, dest = private / "rclone.conf", root / "sealed", root / "target"
            data_dir = root / "data"
            (data_dir / "pg").mkdir(parents=True)
            config.write_text("[fixture]\ntype = local\n")
            config.chmod(0o600)
            dest.mkdir()
            data = b"opaque encrypted test stream" * 64
            sealed.write_bytes(data)
            name = archive.archive_name("fixture", dt.datetime.now(UTC), archive.new_archive_id())
            with (root / "archive.lock").open("ab") as lock:
                fcntl.flock(lock, fcntl.LOCK_EX)
                with backup_worker.start(str(config), "fixture", nullcontext(lock.fileno()), data_dir=data_dir) as child:
                    self.assertNotEqual(child.process.pid, os.getpid())
                    self.assertEqual(child.config_dump(), {"fixture": {"type": "local", "remote": None}})
                    target = child.target({"target_id": new_id(), "class": "remote", "policy": "single",
                                           "locator": {"remote": "fixture", "path": str(dest),
                                                       "backend": "local", "can_move": True}})
                    partial = name + ".partial"
                    target.put(str(sealed), partial)
                    with self.assertRaises(FileExistsError):
                        target.put(str(sealed), partial)
                    self.assertTrue(target.verify(partial, len(data), hashlib.sha256(data).hexdigest()))
                    target.move(partial, name)
                    self.assertEqual(target.head(name, len(data)), data)
                    target.delete(name)
                    self.assertEqual(target.names(), [])
                self.assertEqual(child.process.returncode, 0)
            self.assertEqual(list(private.glob(".upms-run-*")), [])


@unittest.skipUnless(PG_BIN, "requires PostgreSQL")
class ArchiveDeletion(test_lifecycle.LifecycleCase, test_index.ServingCase):
    preview = test_deletion.DeletionCase.preview
    confirm = test_deletion.DeletionCase.confirm
    drop = test_deletion.DeletionCase.drop
    finish_purge = test_deletion.DeletionCase.finish_purge
    state_of = test_deletion.DeletionCase.state_of
    status = test_deletion.DeletionCase.status

    def local(self, policy="single"):
        root = tempfile.mkdtemp(dir=self.root)
        return {"target_id": new_id(), "class": "local", "policy": policy, "locator": {"path": root}}

    def configure(self, targets):
        kit = backup.offer_kit(self.kms, self.tenant)
        kit.activate(self.inst.logged, owner=self.ids["owner"], typed_code=kit.code, targets=targets)
        self.addCleanup(self.clear_backup_targets, recovery_public_key=kit.kit.recovery_recipient,
                        signing_public_key=kit.kit.signing_public_key)
        return kit.kit

    def clear_backup_targets(self, *, recovery_public_key=None, signing_public_key=None):
        # Resolve the log owner at cleanup time because the test may restart the daemon.
        result = backup.set_config(self.inst.logged, owner=self.ids["owner"], replica_enabled=False,
                                   targets=[], recovery_public_key=recovery_public_key,
                                   signing_public_key=signing_public_key)
        self.assertEqual(result.outcome, "committed", result.result)

    def test_BK8_reauthentication_and_kit_leave_no_secret_in_the_log(self):
        direct = self.connection("cli")
        target = self.local()
        self.assertEqual(self.call(self.mcp, "backup_kit", reason="fixture")["error"], "forbidden")
        refused = self.call(direct, "backup_config_set", reason="fixture", request_id=new_id(), targets=[target])
        self.assertEqual(refused["error"], "forbidden")
        auth = {"credential": self.secret["owner"].hex(), "reason": "new archive target"}
        offered = self.ok(direct, "backup_kit", **auth)["kit"]
        code = offered.rsplit("confirmation: ", 1)[1].strip()
        wrong = self.call(direct, "backup_config_set", request_id=new_id(), targets=[target], confirmation="wrong",
                          **auth)
        self.assertEqual(wrong["reason"], "kit_not_confirmed")
        saved = self.ok(direct, "backup_config_set", request_id=new_id(), targets=[target], confirmation=code,
                        **auth)
        self.addCleanup(self.clear_backup_targets)
        self.assertGreater(saved["revision_no"], 0)
        log = json.dumps([e.body for e in self.inst.logged.log.entries()])
        self.assertIn("backup_config", log)
        self.assertNotIn(auth["credential"], log)
        self.assertNotIn(auth["reason"], log)
        self.assertNotIn(code, log)
        self.assertNotIn("AGE-SECRET-KEY", log)
        self.assertNotIn(b"AGE-SECRET-KEY", Path(self.cfg.key_store).read_bytes())

    def test_T84_BK5_purge_schedules_single_copy_with_retained_wrapped_form(self):
        single, dated = self.local(), self.local("dated")
        self.configure([single, dated])
        target, _ = self.put("private archive fixture"), self.put("surviving record")
        direct = self.connection("cli")
        self.assertEqual(self.call(self.mcp, "backup_run")["error"], "forbidden")
        self.assertEqual([item["state"] for item in self.ok(direct, "backup_run")["outcomes"]],
                         ["current", "current"])
        before = self.ok(direct, "backup_inventory")["copies"]
        identity = self.drop([target], conn=direct)["deletion_id"]
        self.finish_purge(identity)
        blocked = self.status(identity, direct)
        self.assertEqual(blocked["state"], "purged_live")
        self.assertEqual(blocked["outside_notice"], deletion.OUTSIDE)
        triggers = self.ok(direct, "backup_status")["triggers"]
        pending = [t for t in triggers if t["pending_deletion"] is not None]
        self.assertEqual([t["target_id"] for t in pending], [single["target_id"]])
        self.assertFalse(pending[0]["pending_deletion"]["overdue"])
        next_run = backup._now() + dt.timedelta(minutes=2)
        with mock.patch.object(backup, "_now", return_value=next_run):
            # This fixture controls the local slot so the deletion is the only trigger.
            with mock.patch.object(archive_ops, "daily_slot", return_value=next_run - dt.timedelta(days=1)):
                self.inst.archives.tick()
        after = self.ok(direct, "backup_inventory")["copies"]
        previous_ids = {item["backup_id"] for item in before}
        (new,) = [item for item in after if item["backup_id"] not in previous_ids]
        self.assertEqual(new["target_id"], single["target_id"])
        self.assertEqual(new["state"], "current")
        first = next(item for item in after if item["target_id"] == single["target_id"]
                     and item["backup_id"] in previous_ids)
        self.assertEqual(first["state"], "replaced")
        self.inst.purge.tick()
        again = self.status(identity, direct)
        self.assertEqual(again["state"], "purged_live")
        self.assertFalse(next(s["erasure_claimed"] for s in again["surfaces"] if s["surface"] == "keys"))
        self.assertEqual(new["closure"], {"closure": "closed"})
        self.assertNotIn(new["backup_id"], {copy["copy"] for copy in again["backups"]})
        dated_copy = next(item for item in before if item["target_id"] == dated["target_id"])
        self.assertIn(dated_copy["backup_id"], {copy["copy"] for copy in again["backups"] if copy["may_exist"]})

    def test_BK5_unknown_provider_copy_waits_for_owner_and_standing_attestation(self):
        target = self.put("provider-copy fixture")
        self.put("survivor")
        cut, = self.sql("SELECT commit_position FROM canonical.record WHERE revision_id = %s", (target,))[0]
        writer = self.inst.archives.writer()
        created = backup._now()
        aid = archive.new_archive_id()
        common = {"archive_id": aid, "target_id": new_id(), "name": archive.archive_name(self.tenant, created, aid),
                  "cut": cut, "cut_at": created.isoformat(), "closure": {"closure": "undecided", "positions": [1]},
                  "may_exist": True, "claimed": [], "off_machine": True}
        bid = writer.record(**common, state="staged", prior_state=None)
        writer.record(**common, state="provider_held", prior_state="staged", backup_id=bid,
                      exit_basis="verified_removal")
        direct = self.connection("cli")
        identity = self.drop([target], conn=direct)["deletion_id"]
        self.finish_purge(identity)
        self.inst.purge.tick()
        status = self.status(identity, direct)
        self.assertEqual(status["state"], "purged_live")
        copy = next(item for item in status["backups"] if item["copy"] == bid)
        self.assertTrue(copy["may_exist"])
        self.assertIsNone(copy["exit_basis"])
        self.assertEqual(copy["closure"], common["closure"])
        args = {"deletion_id": identity, "kind": "attest_copy", "copy": bid}
        self.assert_attestation_requires_direct_entry("deletion_attest", args)
        receipt = self.envelope(self.send(direct, "deletion_attest", request_id=new_id(), **args, **self.owner_entry()))
        attestation, = [entry for entry in self.attestations()
                        if entry["replayable_state"].get("copy") == bid]
        self.assertEqual(attestation["request_binding"]["principal"], self.ids["owner"])
        self.assertIsNone(receipt["error"], receipt)
        self.assertEqual(self.sql("SELECT state, may_exist FROM canonical.backup_inventory WHERE backup_id = %s",
                                  (bid,)), [("attested_destroyed", False)])
        self.finish_purge(identity, states=("managed_complete",))
        self.inst.purge.tick()
        self.assertEqual(self.state_of(identity), "managed_complete")
        state = self.status(identity, direct)
        self.assertEqual(state["outside_notice"], deletion.OUTSIDE)
        self.assertEqual(next(item["state"] for item in state["backups"] if item["copy"] == bid),
                         "attested_destroyed")
        self.send(direct, "deletion_attest", deletion_id=identity, request_id=new_id(),
                  kind="attest_no_outside_copies")
        self.finish_purge(identity, states=("complete",))
        self.assertIsNone(self.status(identity, direct)["outside_notice"])

    def test_X8_result_record_surface_retries_keep_identity_and_receipt(self):
        label = "unique result subject " + new_id()
        record = self.create(key=label)
        ref = record["revision_id"]
        args = {"kind": "commitment", "key": label, "value": "offered", "declarations": NONE, "request_id": new_id()}
        first = self.send(self.mcp, "record_coordination", **args)
        offer = json.loads(first["result"])["key_offer"]
        found = []
        while True:
            found.extend(item["revision_id"] for item in offer["similar_open_records"])
            if not offer["continuation_token"]:
                break
            page = self.send(self.mcp, "record_coordination", continuation_token=offer["continuation_token"])
            offer = json.loads(page["result"])["key_offer"]
        self.assertIn(ref, found)
        direct = self.connection("cli")
        preview_args = {"targets": [ref], "request_id": new_id()}
        first = self.send(direct, "delete_preview", **preview_args)
        page = json.loads(first["result"])
        while "confirmation_token" not in page:
            page = json.loads(self.send(direct, "delete_preview", **preview_args,
                                        continuation_token=page["continuation_token"])["result"])
        confirmed = self.envelope(self.confirm(page["confirmation_token"], direct))
        self.assertIsNone(confirmed["error"], confirmed)
        identity = confirmed["result"]["deletion_id"]
        self.finish_purge(identity)
        status = self.status(identity, direct)
        self.assertEqual(next(item["state"] for item in status["surfaces"] if item["surface"] == "result_records"),
                         "complete")
        preview_id, = self.sql("SELECT preview_ref FROM canonical.deletion WHERE deletion_id = %s", (identity,))[0]
        for peer, op, call, receipt_id in (
                (self.mcp, "record_coordination", args, offer["offer_id"]),
                (direct, "delete_preview", preview_args, preview_id)):
            retry = self.envelope(self.send(peer, op, **call))
            self.assertIsNone(retry["error"], retry)
            self.assertEqual(retry["result"]["outcome"], "committed")
            self.assertEqual(retry["result"]["result_content_deleted"], receipt_id)
            self.assertNotIn(ref, json.dumps(retry))
            self.assertEqual(self.sql("SELECT sealed IS NULL, error_code FROM canonical.result_record"
                                      " WHERE result_id = %s", (receipt_id,)), [(True, None)])

    def test_O5_command_and_schedule_rewrap_without_changing_registry_digest(self):
        label = "rotate " + new_id()
        original = self.create(key=label)
        query = "SELECT index_key_version, identifier_hmac FROM canonical.key_registry_entry WHERE key_id = %s"
        before = self.sql(query, (original["key_id"],))
        scope = self.scope
        current = lambda: self.sql("SELECT state, version FROM canonical.scope_key_version"
                                   " WHERE scope_id = %s AND state = 'live'", (scope,))[0][1]
        version = current()
        self.assertEqual(self.call(self.mcp, "scope_key_rotate")["error"], "forbidden")
        direct = self.connection("cli")
        rotated = self.ok(direct, "scope_key_rotate")
        self.assertEqual(rotated["version"], version + 1)
        when = self.ok(direct, "status")["scope_key_rotation"][0]["next_due"]
        due = dt.datetime.fromisoformat(when)
        with mock.patch.object(backup, "_now", return_value=due - dt.timedelta(seconds=1)):
            self.inst.archives.rotate_due()
        self.assertEqual(current(), version + 1)
        with mock.patch.object(backup, "_now", return_value=due):
            self.inst.archives.rotate_due()
        self.assertEqual(current(), version + 2)
        self.assertEqual(self.sql(query, (original["key_id"],)), before)
        args, offer = self.offer(key=label)
        result = self.write(args, offer, {"new": {"label": label, "language": "en"}})
        self.assertEqual(result["error"], {"error": "revision_conflict", "reason": "duplicate_key"})

    def test_P9_T168_development_real_segment_and_interrupted_rewrite(self):
        first, second = self.put("first deletion"), self.put("second deletion")
        survivor = self.put("surviving posting")
        original = self.build()
        direct = self.connection("cli")
        ids = [self.drop([r], conn=direct)["deletion_id"] for r in (first, second)]
        debt = self.ok(direct, "status")["purge_debt"]
        self.assertGreaterEqual(debt["segments"], 1)
        self.assertGreater(debt["bytes"], 0)
        self.inst.purge.tick()  # serving_blocked → purging
        original_hook = self.inst.purge.hook
        self.inst.purge.hook = test_backup.crash_at("purge.mid_rewrite")
        try:
            with self.assertRaises(test_backup.Crash):
                self.inst.purge.tick()
        finally:
            self.inst.purge.hook = original_hook
        self.assertTrue(self.sql("SELECT 1 FROM canonical.segment WHERE segment_id = %s AND state = 'published'",
                                 (original.identity,)))
        for revision in (first, second):
            expanded = self.ok(self.mcp, "expand", revision=revision, detail="full")
            self.assertEqual(self.envelope(expanded)["error"]["error"], "not_found_or_unauthorized")
            self.assertIsNone(expanded["content"])
        # The rolled-back segment still contains physical postings. Evaluate through
        # that published segment and the live span filter, with a positive control.
        snap = self.snap({(r, 0) for r in (first, second, survivor)})
        with snap.conn:
            result = self.evaluate(lexical.compile_plan(lexical.Or((lexical.Term("deletion"),
                                                                   lexical.Term("surviving"))), "en"), snap)
        self.assertEqual(set(result.matches), {(survivor, 0)})
        self.assertIn(original.identity, result.segments)
        self.assertGreater(result.segments[original.identity].spans, 0)
        before = perf_counter()
        self.put("ingest between real purge ticks")
        for identity in ids:
            self.finish_purge(identity)
            status = self.status(identity, direct)
            blocked = dt.datetime.fromisoformat(status["serving_blocked_at"])
            payload = next(item for item in status["surfaces"] if item["surface"] == "payload")
            completed = dt.datetime.fromisoformat(payload["committed_at"])
            self.assertLess(completed - blocked, deletion.LIVE_TARGET)
            self.assertFalse(status["missed_target"])
        elapsed = perf_counter() - before
        self.assertLess(elapsed, deletion.LIVE_TARGET.total_seconds())
        self.assertEqual(self.ok(direct, "status")["purge_debt"]["bytes"], 0)
        for ref in (first, second):
            self.assertFalse(self.inst.store.exists(ref))
        self.assertTrue(self.inst.store.exists(survivor))
        self.assertTrue(self.sql("SELECT 1 FROM canonical.segment WHERE segment_id = %s AND state = 'retired'",
                                 (original.identity,)))

    def test_BK7_missed_slot_runs_once_after_start(self):
        target = self.local()
        self.configure([target])
        base = backup._now()
        # Backdate the existing configuration on the fixture clock without
        # waiting for the next local slot. Restart uses the same durable row.
        self.sql("UPDATE canonical.backup_config SET committed_at = %s WHERE tenant_id = %s"
                 " AND revision_no = (SELECT max(revision_no) FROM canonical.backup_config WHERE tenant_id = %s)",
                 (base - dt.timedelta(days=2), self.tenant, self.tenant))
        self.restart()
        direct = self.connection("cli")
        with mock.patch.object(archive_ops, "daily_slot", return_value=base - dt.timedelta(hours=1)):
            refusal = UpmsError("archive_failed", reason="disk_reserve")
            with mock.patch.object(backup, "_now", return_value=base) as clock:
                with mock.patch.object(backup.Writer, "run", side_effect=refusal) as run:
                    self.inst.archives.tick()
                    self.inst.archives.tick()
                run.assert_called_once_with(targets=[target["target_id"]])
                retry_at = base + archive_ops.ARCHIVE_RETRY_DELAY
                retry = self.ok(direct, "backup_status")["scheduled_retry"]
                self.assertEqual(retry, {"reason": "disk_reserve", "retry_at": retry_at.isoformat()})
                clock.return_value = retry_at
                self.inst.archives.tick()
                clock.return_value = retry_at + archive_ops.ARCHIVE_RETRY_DELAY
                self.inst.archives.tick()
        self.assertIsNone(self.ok(direct, "backup_status")["scheduled_retry"])
        inventory = self.ok(direct, "backup_inventory")["copies"]
        (current,) = [item for item in inventory if item["target_id"] == target["target_id"]]
        self.assertEqual(current["state"], "current")
        self.assertEqual(current["closure"], {"closure": "closed"})

    def owner_entry(self):
        return {"credential": self.secret["owner"].hex(), "reason": "confirm archive custody"}

    def attestations(self):
        return [entry.body for entry in self.inst.logged.log.entries() if entry.body["kind"] == "attestation"]

    def assert_attestation_requires_direct_entry(self, operation, args):
        direct = self.connection("cli")
        auth = self.owner_entry()
        cases = (
            (direct, {"reason": auth["reason"]}, "forbidden", "reauthentication_required"),
            (direct, {**auth, "credential": self.secret["cli"].hex()}, "forbidden", "reauthentication_required"),
            (direct, {"credential": auth["credential"]}, "plan_invalid", "reason_required"),
            (self.mcp, auth, "forbidden", "reauthentication_required"),
        )
        before = self.attestations()
        for peer, fields, code, reason in cases:
            result = self.call(peer, operation, **args, **fields)
            self.assertEqual((result.get("error"), result.get("reason")), (code, reason))
        self.assertEqual(self.attestations(), before)

    def test_BK8_reconcile_requires_direct_entry_and_logs_owner(self):
        target = self.local()
        self.configure([target])
        direct = self.connection("cli")

        def unresolved(txn, identity):
            txn.insert("restore_record", {"restore_id": identity, "fault_class": restore.FAULT_CLASS,
                                          "backup_position": txn.position, "log_position_applied": 0,
                                          "proof": "proven"})
            txn.insert("unresolved_copy", {"restore_id": identity, "archive_time": txn.committed_at,
                                           "state": "open"})

        for none in (False, True):
            identity = new_id()
            self.inst.committer.internal(lambda txn: unresolved(txn, identity))
            # Clean up the created rows at the end of the class' shared DB test.
            self.addCleanup(self.sql, "DELETE FROM canonical.restore_record WHERE restore_id = %s", (identity,))
            self.addCleanup(self.sql, "DELETE FROM canonical.unresolved_copy WHERE restore_id = %s", (identity,))
            args = {"restore_id": identity, "none": none, "targets": [] if none else [target["target_id"]]}
            self.assert_attestation_requires_direct_entry("backup_reconcile", args)
            result = self.ok(direct, "backup_reconcile", **args, **self.owner_entry())
            self.assertEqual(result["state"], "attested_none" if none else "reconciled")
            entries = [entry for entry in self.attestations()
                       if entry["replayable_state"].get("restore_id") == identity]
            self.assertEqual(len(entries), 1 if none else 3)
            self.assertEqual({e["request_binding"]["principal"] for e in entries}, {self.ids["owner"]})
            for value in self.owner_entry().values():
                self.assertNotIn(value, json.dumps(entries))

    def test_BK5_attest_copy_refuses_managed_archive_states(self):
        target = self.put("managed archive custody")
        self.put("survivor")
        cut, = self.sql("SELECT commit_position FROM canonical.record WHERE revision_id = %s", (target,))[0]
        writer = self.inst.archives.writer()
        direct = self.connection("cli")
        contested = []
        for state in ("staged", "verified", "current"):
            created, aid = backup._now(), archive.new_archive_id()
            name = archive.archive_name(self.tenant, created, aid)
            common = {"archive_id": aid, "target_id": new_id(), "name": name, "cut": cut,
                      "cut_at": created.isoformat(), "closure": {"closure": "closed"},
                      "may_exist": True, "claimed": [name], "off_machine": False}
            bid = writer.record(**common, state="staged", prior_state=None)
            if state in ("verified", "current"):
                writer.record(**common, state="verified", prior_state="staged", backup_id=bid)
            if state == "current":
                writer.record(**common, state="current", prior_state="verified", backup_id=bid, attempt="succeeded")
            contested.append((bid, state))
        identity = self.drop([target], conn=direct)["deletion_id"]
        self.finish_purge(identity)
        for bid, state in contested:
            reply = self.send(direct, "deletion_attest", deletion_id=identity, request_id=new_id(),
                              kind="attest_copy", copy=bid, **self.owner_entry())
            self.assertEqual(self.envelope(reply)["error"], {"error": "forbidden", "reason": "managed_copy"})
            self.assertEqual(self.sql("SELECT state, may_exist FROM canonical.backup_inventory WHERE backup_id = %s",
                                      (bid,)), [(state, True)])
        self.assertEqual(self.status(identity, direct)["attestations"], [])
        self.assertEqual(self.state_of(identity), "purged_live")

    def assert_failed_copy_attestation(self, revision, copy, failure, direct):
        inventory = ("SELECT state, may_exist, exit_basis, failure, attempt, attempt_at, claimed_names, closure"
                     " FROM canonical.backup_inventory WHERE backup_id = %s")
        key = ("SELECT state, octet_length(wrapped_key) > 0 FROM canonical.key_inventory"
               " WHERE key_kind = 'unit_data' AND subject_ref = %s")
        (before,) = self.sql(inventory, (copy,))
        self.assertEqual(before[:5], ("failed", True, None, failure, "failed"))
        self.assertIsNotNone(before[5])
        self.assertTrue(before[6])

        identity = self.drop([revision], conn=direct)["deletion_id"]
        self.finish_purge(identity, states=("purged_live",))
        self.inst.purge.tick()  # runs both destroy_retired and deletion completion
        status = self.status(identity, direct)
        self.assertEqual(status["state"], "purged_live")
        held = next(item for item in status["backups"] if item["copy"] == copy)
        self.assertEqual((held["state"], held["may_exist"]), ("failed", True))
        self.assertEqual(self.sql(key, (revision,)), [("destroy_pending", False)])

        receipt = self.envelope(self.send(direct, "deletion_attest", deletion_id=identity, request_id=new_id(),
                                          kind="attest_copy", copy=copy, **self.owner_entry()))
        self.assertIsNone(receipt["error"], receipt)
        self.assertEqual(self.sql(inventory, (copy,)), [("attested_destroyed", False, "attested", *before[3:])])
        self.inst.purge.tick()
        self.assertEqual(self.sql(key, (revision,)), [("destroyed", False)])
        status = self.status(identity, direct)
        self.assertEqual(status["state"], "managed_complete")
        self.assertEqual(status["outside_notice"], deletion.OUTSIDE)
        exited = next(item for item in status["backups"] if item["copy"] == copy)
        self.assertEqual((exited["state"], exited["may_exist"], exited["exit_basis"]),
                         ("attested_destroyed", False, "attested"))

    def test_BK5_failed_publication_attestation_releases_deletion_and_key_holds(self):
        target = self.local()
        self.configure([target])
        revision = self.put("archive target disconnected after a partial write")
        direct = self.connection("cli")
        location = Path(target["locator"]["path"])
        disconnected = location.with_name(location.name + "-disconnected")
        put = backup.LocalTarget.put

        def lose_target(destination, source, name):
            put(destination, source, name)
            location.rename(disconnected)
            raise UpmsError("archive_failed", reason="target_unavailable")

        with mock.patch.object(backup.LocalTarget, "put", lose_target):
            (outcome,) = self.ok(direct, "backup_run")["outcomes"]
        self.assertEqual((outcome["state"], outcome["failure"]), ("failed", "target_unavailable"))
        self.assertTrue((disconnected / (outcome["name"] + ".partial")).is_file())
        shutil.rmtree(disconnected)  # the owner destroys the copy while the target stays unavailable
        self.assert_failed_copy_attestation(revision, outcome["backup_id"], "target_unavailable", direct)

    def test_BK5_ownership_unproven_copy_exits_after_owner_removal(self):
        target = self.local()
        self.configure([target])
        revision = self.put("archive with a damaged ownership header")
        direct = self.connection("cli")
        put = backup.LocalTarget.put

        def damage_header(destination, source, name):
            put(destination, source, name)
            with open(Path(destination.path, name), "r+b") as part:
                part.write(b"X")

        with mock.patch.object(backup.LocalTarget, "put", damage_header):
            (outcome,) = self.ok(direct, "backup_run")["outcomes"]
        self.assertEqual((outcome["state"], outcome["failure"]), ("failed", "verification_failed"))
        partial = Path(target["locator"]["path"], outcome["name"] + ".partial")
        self.assertTrue(partial.is_file())  # cleanup refused to remove the unproven name
        partial.unlink()
        self.assert_failed_copy_attestation(revision, outcome["backup_id"], "ownership_unproven", direct)

    def test_BK7_maintenance_reads_committed_configuration_and_survives_exception(self):
        stable, provisional = self.local(), self.local()
        kit = self.configure([stable])
        inserted, scanned, rolled_back = (threading.Event() for _ in range(3))
        observed = []
        original = archive_ops.trigger_status
        server = self.d

        def write_open_transaction(txn):
            txn.conn.execute(
                "INSERT INTO canonical.backup_config"
                " (tenant_id, revision_no, commit_position, committed_at, replica_enabled, targets,"
                " recovery_public_key, signing_public_key)"
                " SELECT tenant_id, revision_no + 1, %s, %s, false, %s, %s, %s"
                " FROM canonical.backup_config WHERE tenant_id = %s ORDER BY revision_no DESC LIMIT 1",
                (txn.position, txn.committed_at, Jsonb([backup._check_target(provisional)]),
                 kit.recovery_recipient, kit.signing_public_key, self.tenant))
            inserted.set()
            if not scanned.wait(10):
                raise AssertionError("maintenance did not read the open configuration transaction")
            raise test_backup.Crash

        def rollback():
            try:
                with self.assertRaises(test_backup.Crash):
                    self.inst.committer.internal(write_open_transaction)
            finally:
                rolled_back.set()

        errors = []

        def observe(conn, tenant, now):
            status = original(conn, tenant, now)
            observed.append({target["target_id"] for target in status})
            if len(observed) == 1:
                scanned.set()
                if not rolled_back.wait(10):
                    raise AssertionError("configuration did not roll back")
            elif len(observed) == 2:
                raise RuntimeError("synthetic maintenance failure")
            else:
                server._stop.set()
            return status

        def log(event, **fields):
            errors.append((event, fields))

        # The wait is owned by the fixture, so the three loop iterations run without sleeps.
        backdated = backup._now() - dt.timedelta(days=1)
        with mock.patch.object(archive_ops, "trigger_status", side_effect=observe), \
                mock.patch.object(archive_ops, "daily_slot", return_value=backdated), \
                mock.patch.object(server._stop, "wait", side_effect=lambda _: server._stop.is_set()), \
                mock.patch.object(daemon, "_log", side_effect=log), ThreadPoolExecutor(max_workers=2) as workers:
            changed = workers.submit(rollback)
            try:
                self.assertTrue(inserted.wait(10))
                maintenance = workers.submit(server._maintenance)
                changed.result(timeout=10)
                maintenance.result(timeout=10)
            finally:
                scanned.set()
                server._stop.set()
        server._stop.clear()
        self.assertEqual(observed, [{stable["target_id"]}] * 3)
        self.assertEqual(errors, [("archive_retry", {"kind": "RuntimeError"})])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.backup_config WHERE tenant_id = %s"
                                  " AND targets @> %s", (self.tenant, Jsonb([{"target_id": provisional["target_id"]}]))),
                         [(0,)])

    def test_BK7_shutdown_timeout_records_only_stalled_target(self):
        first, stalled = self.local(), self.local()
        self.configure([first, stalled])
        ops = self.inst.archives
        hit_deadline = threading.Event()
        put = backup.LocalTarget.put

        def start_upload(target, source, name):
            if target.target_id == stalled["target_id"]:
                hit_deadline.set()
                ops.check()
            return put(target, source, name)

        def clock():
            return archive_ops.SHUTDOWN_SECONDS + 1 if hit_deadline.is_set() else 0

        try:
            with mock.patch.object(backup.LocalTarget, "put", start_upload), \
                    mock.patch.object(archive_ops, "monotonic", side_effect=clock):
                ops.orderly_shutdown()
        finally:
            self.restart()
        self.assertTrue(hit_deadline.is_set())
        copies = self.inst.archives.writer().copies()
        by_target = {t["target_id"]: [c for c in copies if c["target_id"] == t["target_id"]]
                     for t in (first, stalled)}
        success, = by_target[first["target_id"]]
        timeout, = by_target[stalled["target_id"]]
        self.assertEqual((success["state"], success["attempt"]), ("current", "succeeded"))
        self.assertEqual((timeout["state"], timeout["attempt"], timeout["failure"]),
                         ("failed", "failed", "shutdown_timeout"))
        self.assertEqual(success["archive_id"], timeout["archive_id"])
        self.assertTrue(timeout["may_exist"])
        self.assertTrue(timeout["claimed"])

    def test_BK7_L0_displays_one_budgeted_protection_warning(self):
        self.configure([self.local()])
        assert_paged_backup_warning(self)


def assert_paged_backup_warning(case):
    direct = case.connection("cli")
    state = case.ok(direct, "backup_status")
    lines, args = [], {"level": "L0", "detail": "index", "max_content": 900}
    for n in range(32):
        reply = case.send(direct, "get_overview", **args)
        page = json.loads(reply["result"])
        ledger = case.release_row(case.envelope(reply)["release_record_ref"])
        case.assertEqual(ledger[1], case.c_ref(reply))
        case.assertLessEqual(ledger[1], min(args["max_content"], overview.LEVEL_LIMITS["L0"]))
        if any(item.get("kind") == "backup_warning" for item in page["lines"]):
            case.assertIn(state["l0_line"], reply["content"])
        lines.extend(page["lines"])
        args["continuation_token"] = page["continuation_token"]
        if args["continuation_token"] is None:
            break
    case.assertIsNone(args["continuation_token"])
    (warning,) = [item for item in lines if item.get("kind") == "backup_warning"]
    case.assertEqual(warning["status"], state["l0_line"])
    case.assertEqual(warning["sources"], [])
    return n + 1


@unittest.skipUnless(PG_BIN, "requires PostgreSQL")
class FreshArchiveOverview(test_lifecycle.LifecycleCase):
    def test_BK7_never_configured_L0_warns_and_accounts_on_paged_delivery(self):
        direct = self.connection("cli")
        self.assertIsNone(self.ok(direct, "backup_status")["configuration"])
        for _ in range(12):
            self.direct("fixture capture for pages")
        self.assertGreater(assert_paged_backup_warning(self), 1)


@unittest.skipUnless(PG_BIN, "requires PostgreSQL")
class ReconcileAfterRestore(test_restore.RestoreCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.path = cls.archive_cls()

    def restored_writer(self, **kw):
        out = self.restore(self.path)
        committer, kms, _log, ops = self.opened(out)
        store = test_backup.ObjectStore(restore.Places(out["data"]).objects)
        self.addCleanup(store.close)
        writer = backup.Writer(ops=ops, store=store, kms=kms, log_key=test_backup.LOG_KEY,
                               instance=self.instance, data_dir=out["data"],
                               staging_root=os.path.join(out["data"], "archive-staging"), pg_bin=PG_BIN,
                               recovery_principal=self.recovery, **kw)
        return out, committer, writer

    def configure(self, writer, targets):
        result = backup.set_config(writer.ops, owner=self.owner, replica_enabled=False, targets=targets,
                                   recovery_public_key=self.kit.recovery_recipient,
                                   signing_public_key=self.kit.signing_public_key)
        self.assertEqual(result.outcome, "committed", result.result)

    def test_BK6_reconcile_does_not_add_disable_markers_as_copies(self):
        from upms import disable_marker

        restored, c, writer = self.restored_writer()
        target = self.local_target()
        self.configure(writer, [self.target, target])
        name, raw = disable_marker.encode(writer.instance, 1, backup._now().isoformat(),
                                          writer.kms.get_secret(archive.SIGNING_SECRET))
        marker = Path(target["locator"]["path"]) / name
        marker.write_bytes(raw)
        result = reconcile.scan(writer, self.owner, restored["restore_id"], [target["target_id"]])
        self.assertEqual(result["state"], "reconciled")
        (entry,) = reconcile.provider_entries(c._connection(), self.tenant)
        self.assertEqual(entry["scans"][0]["untracked"], [])
        self.assertEqual(entry["residual_entries"], [])
        self.assertEqual(marker.read_bytes(), raw)

    def test_BK5c_none_is_an_explicit_owner_attestation(self):
        restored, c, writer = self.restored_writer()
        identity = restored["restore_id"]
        with self.assertRaises(UpmsError):
            reconcile.scan(writer, self.recovery, identity, [], none=True)
        self.assertEqual(reconcile.provider_entries(c._connection(), self.tenant)[0]["state"], "open")
        result = reconcile.scan(writer, self.owner, identity, [], none=True)
        self.assertEqual(result["state"], "attested_none")
        self.assertEqual(reconcile.provider_entries(c._connection(), self.tenant)[0]["state"], "attested_none")
        source, = reconcile.source_copies(c._connection(), self.tenant)
        self.assertEqual(source["state"], "unreachable")
        self.assertTrue(source["may_exist"])
        self.assertTrue(any(e.body.get("replayable_state", {}).get("kind") == "reconcile_none"
                            for e in writer.ops.log.entries()))

    def test_BK5ad_interrupted_and_unavailable_target_rescan_are_durable_and_retry(self):
        restored, c, writer = self.restored_writer(hook=test_backup.crash_at("reconcile.mid_scan"))
        identity = restored["restore_id"]
        target = self.local_target()
        self.configure(writer, [self.target, target])
        # Later target, absent from source archive A and rediscovered by the owner.
        name = archive.archive_name(self.instance, dt.datetime.now(UTC), archive.new_archive_id())
        shutil.copyfile(self.path, os.path.join(target["locator"]["path"], name))
        with self.assertRaises(test_backup.Crash):
            reconcile.scan(writer, self.owner, identity, [target["target_id"]])
        row = reconcile.provider_entries(c._connection(), self.tenant)[0]
        self.assertEqual(row["state"], "open")
        self.assertEqual(row["named_targets"], [target["target_id"]])
        self.assertEqual(row["scans"][0]["outcome"], "interrupted")
        writer.hook = lambda _: None
        with mock.patch.object(backup, "open_target", side_effect=OSError):
            result = reconcile.scan(writer, self.owner, identity, [target["target_id"]])
        self.assertEqual(result["state"], "open")
        self.assertEqual(result["scans"][0]["outcome"], "unreachable")
        result = reconcile.scan(writer, self.owner, identity, [target["target_id"]])
        self.assertEqual(result["state"], "reconciled")
        row = reconcile.provider_entries(c._connection(), self.tenant)[0]
        self.assertIsNotNone(row["scans"][0]["listed_at"])
        self.assertEqual(row["scans"][0]["untracked"], [name])
        (copy,) = row["residual_entries"]
        self.assertEqual(copy["state"], "unreachable")
        self.assertEqual(copy["closure"], {"closure": "unknown"})
        self.assertTrue(copy["may_exist"])
        self.assertTrue(reconcile.holds_keys(c._connection(), self.tenant))

    @unittest.skipUnless(shutil.which("rclone"), "requires rclone's local backend")
    def test_BK5be_remote_residual_created_even_when_listing_empty_expires_from_reconcile(self):
        remote = self.local_target("dated")
        remote.update({"class": "remote", "retention": {"seconds": 86400},
                       "locator": {"remote": "fixture", "path": remote["locator"]["path"], "backend": "local"}})
        cfg = os.path.join(self.dir("rclone-private"), "rclone.conf")
        Path(cfg).write_text("[fixture]\ntype = local\n")
        os.chmod(cfg, 0o600)
        restored, c, writer = self.restored_writer(rclone_config=cfg)
        identity = restored["restore_id"]
        self.configure(writer, [self.target, remote])
        now = backup._now()
        target_id = remote["target_id"]
        name = archive.archive_name(self.instance, now, archive.new_archive_id())
        # A hidden provider version lives outside the ordinary listing exposed to UPMS.
        hidden = Path(self.dir("hidden")) / name
        shutil.copyfile(self.path, hidden)
        with mock.patch.object(backup, "_now", return_value=now):
            result = reconcile.scan(writer, self.owner, identity, [target_id])
        self.assertEqual(result["state"], "reconciled")
        (row,) = reconcile.provider_entries(c._connection(), self.tenant)
        (residual,) = row["residual_entries"]
        self.assertEqual(residual["target"], target_id)
        self.assertEqual(residual["state"], "provider_held")
        self.assertEqual(residual["rotation_due"], (now + dt.timedelta(days=1)).isoformat())
        self.assertTrue(hidden.exists())
        too_early = now + dt.timedelta(days=1, seconds=-1)
        with mock.patch.object(backup, "_now", return_value=too_early):
            reconcile.expire_due(writer)
        self.assertTrue(reconcile.holds_keys(c._connection(), self.tenant))
        with mock.patch.object(backup, "_now", return_value=now + dt.timedelta(days=1)):
            reconcile.expire_due(writer)
        entry = reconcile.provider_entries(c._connection(), self.tenant)[0]["residual_entries"][0]
        self.assertEqual((entry["state"], entry["may_exist"]), ("expired_by_provider_policy", False))
        self.assertFalse(reconcile.holds_keys(c._connection(), self.tenant))
        self.assertTrue(hidden.exists())
        kinds = [e.body["replayable_state"]["kind"] for e in writer.ops.log.entries()
                 if e.body["kind"] == "attestation"]
        self.assertEqual(kinds, ["reconcile", "reconcile", "residual", "reconcile", "residual_exit"])

    @unittest.skipUnless(shutil.which("rclone"), "requires rclone's local backend")
    def test_BK5_single_copy_retention_is_recorded_and_expires_at_bound(self):
        remote = self.local_target("single")
        remote.update({"class": "remote", "retention": {"seconds": 86400},
                       "locator": {"remote": "fixture", "path": remote["locator"]["path"], "backend": "local"}})
        cfg = os.path.join(self.dir("rclone-private"), "rclone.conf")
        Path(cfg).write_text("[fixture]\ntype = local\n")
        os.chmod(cfg, 0o600)
        restored, _c, writer = self.restored_writer(rclone_config=cfg)
        self.configure(writer, [remote])
        first, = writer.run()
        second, = writer.run()
        self.assertEqual((first.state, second.state), ("current", "current"))
        held = next(item for item in writer.copies() if item["backup_id"] == first.backup_id)
        self.assertTrue(held["may_exist"])
        self.assertEqual(held["state"], "provider_held")
        with mock.patch.object(backup, "_now", return_value=held["rotation_due"] - dt.timedelta(seconds=1)):
            reconcile.expire_due(writer)
        self.assertEqual(next(item for item in writer.copies() if item["backup_id"] == first.backup_id)["state"],
                         "provider_held")
        with mock.patch.object(backup, "_now", return_value=held["rotation_due"]):
            reconcile.expire_due(writer)
        item = next(item for item in writer.copies() if item["backup_id"] == first.backup_id)
        self.assertEqual((item["state"], item["may_exist"]), ("expired_by_provider_policy", False))
        self.assertEqual(item["closure"], held["closure"])

    def test_BK5_replayed_attestations_restore_lost_scan_and_residual_records(self):
        restored, _c, writer = self.restored_writer(hook=test_backup.crash_at("reconcile.mid_scan"))
        identity = restored["restore_id"]
        added = self.local_target("dated")
        self.configure(writer, [self.target, added])
        baseline, = writer.run(targets=[self.target["target_id"]])
        self.assertEqual(baseline.state, "current")
        path = os.path.join(self.target["locator"]["path"], baseline.name)
        name = archive.archive_name(self.instance, backup._now(), archive.new_archive_id())
        shutil.copyfile(path, os.path.join(added["locator"]["path"], name))
        with self.assertRaises(test_backup.Crash):
            reconcile.scan(writer, self.owner, identity, [added["target_id"]])
        interrupted_log = b"".join(writer.ops.log.local.frames())
        first = self.restore(path, surviving=interrupted_log)
        c1, _, _, _ = self.opened(first)
        before = next(row for row in reconcile.provider_entries(c1._connection(), self.tenant)
                      if row["restore_id"] == identity)
        self.assertEqual(before["state"], "open")
        self.assertEqual(before["scans"][0]["outcome"], "interrupted")

        writer.hook = lambda _: None
        reconcile.scan(writer, self.owner, identity, [added["target_id"]])
        completed_log = b"".join(writer.ops.log.local.frames())
        second = self.restore(path, surviving=completed_log)
        c2, _, _, _ = self.opened(second)
        after = next(row for row in reconcile.provider_entries(c2._connection(), self.tenant)
                     if row["restore_id"] == identity)
        self.assertEqual(after["state"], "reconciled")
        self.assertEqual({s["outcome"] for s in after["scans"]}, {"listed"})
        self.assertEqual({s["target"] for s in after["scans"]}, {added["target_id"], self.target["target_id"]})
        self.assertIn(name, [item["name"] for item in after["residual_entries"] if "name" in item])
        positions = [e.position for e in writer.ops.log.entries() if e.body["kind"] == "attestation"
                     and e.body["replayable_state"]["kind"] == "reconcile"]
        owners = self.q(second["core"], "SELECT principal FROM canonical.idempotency"
                        " WHERE tenant_id = %s AND log_position = ANY(%s) AND outcome = 'committed'",
                        (self.tenant, positions))
        self.assertCountEqual(owners, [(self.owner,)] * len(positions))
