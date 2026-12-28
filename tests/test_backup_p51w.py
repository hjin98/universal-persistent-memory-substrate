"""Draft 13 BK-6 across a killed service and archive-only restore."""
from datetime import datetime, timedelta
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

from psycopg.types.json import Jsonb

from upms import archive
from upms.ids import new_id
from . import test_restore_assembly as assembly


_CHECKER = """
import sys
import threading
from pathlib import Path
from upms import archive_looks as looks, archive_ops, daemon
from tests.test_backup import off_machine_stand_in

mode, root = sys.argv[1], Path(sys.argv[2])
if mode in ("settling", "recovered"):
    looks.BOOT = "fixture-reboot"
close = looks.close
observe = archive_ops.ArchiveOperations._observe

def observe_only_requested_turn(self, settings, kind):
    if kind != "list" or not (root / "read-only-turn").exists():
        observe(self, settings, kind)

def hold(conn, tenant, look, outcome, now):
    if look[0] == "read":
        status = outcome.get("status")
        if mode == "observe" and status == "mismatch":
            print("fixture read detected bad bytes", file=sys.stderr, flush=True)
            threading.Event().wait()
        if mode == "settling" and status == "given_up":
            close(conn, tenant, look, outcome, now)
            print("fixture startup before commit", file=sys.stderr, flush=True)
            threading.Event().wait()
    return close(conn, tenant, look, outcome, now)

def maintenance(self, observe=False):
    turn = root / "look-turn"
    while observe and not self._stop.wait(0.05):
        if turn.exists():
            turn.unlink()
            ops = self.instance.archives
            ops.next_observation = 0
            ops.check_protection()
            for thread in ops.look_threads.values():
                thread.join()
            print("fixture turns complete", file=sys.stderr, flush=True)

looks.close = hold
archive_ops.ArchiveOperations._observe = observe_only_requested_turn
daemon.Daemon._maintenance = maintenance
with off_machine_stand_in():
    raise SystemExit(daemon.main(["--config", sys.argv[3]]))
"""


@unittest.skipUnless(assembly.UNIX and assembly.PG_BIN and shutil.which("rclone"), "needs daemon sockets, PostgreSQL and offline rclone")
class ServiceChecks(assembly.ProcessFixture, unittest.TestCase):
    setUp = assembly.ArchiveRestoreCommands.setUp
    capture = assembly.ArchiveRestoreCommands.capture
    archive_command = assembly.ArchiveRestoreCommands.archive_command

    def kill_checker(self):
        self.proc.kill()
        self.assertEqual(self.proc.wait(30), -9)
        self.proc.stderr.close()
        self.proc = None

    def start_checker(self, mode, expected=b"upmsd: serving"):
        self.proc = subprocess.Popen(
            [sys.executable, "-c", _CHECKER, mode, str(self.root), str(self.path)],
            stderr=subprocess.PIPE, env=self.child_env(), bufsize=0, start_new_session=True)
        return self.await_line(self.proc, (expected, b"upmsd: serving"))

    def remote(self, name):
        folder = self.root / name
        folder.mkdir()
        target = {"target_id": new_id(), "class": "remote", "policy": "dated", "keep_latest": 2,
                  "locator": {"remote": "fixture", "path": str(folder), "backend": "local"}}
        return target, folder

    def configure(self, targets):
        with self.client() as client:
            revision = client.call("backup_status")["configuration"]["revision_no"]
            client.call("backup_config_set", **self.authorization(), request_id=new_id(),
                        expected_revision=revision, targets=targets)
            self.capture(client)

    def start_observer(self):
        private = Path(self.product_cfg.owner_dir) / "backup"
        archive._write_file(str(private / "rclone.conf"), b"[fixture]\ntype = local\n")
        self.kill_checker()
        self.start_checker("observe")

    def turn(self, expected=b"fixture turns complete"):
        (self.root / "look-turn").touch()
        self.assertIn(expected, self.await_line(self.proc, (expected,)))

    def statements(self, warning=None):
        with self.client() as client:
            owner = client.call("backup_status")
            ordinary = client.call("status")["protection"]
            hub = assembly.released(client, client.call("get_overview", level="L0", detail="index"))
        self.assertEqual(owner["archive_observation"], ordinary["archive_observation"])
        self.assertEqual(owner["warnings"], ordinary["warnings"])
        self.assertEqual(owner["l0_line"], ordinary["l0_line"])
        self.assertEqual(hub.get("backup_warning"), owner["l0_line"])
        if warning is None:
            self.assertEqual(owner["warnings"], [])
        else:
            self.assertEqual(owner["warnings"], [warning])
        return owner

    def publish(self, target):
        with self.client() as client:
            row, = client.call("backup_run", target=target["target_id"])["outcomes"]
        self.assertEqual(row["state"], "current", row)
        return row["name"]

    def checks(self):
        return {check["name"]: check for target in self.statements()["targets"] for check in target["archive_checks"]}

    def test_p51w_real_start_settles_only_the_read_interrupted_after_bad_bytes(self):
        a, folder = self.remote("a")
        b, _ = self.remote("b")
        self.start_observer()
        self.configure([a, b])
        older, damaged, other = self.publish(a), self.publish(a), self.publish(b)
        self.turn()
        before = self.checks()
        self.assertEqual({name: row["check_state"] for name, row in before.items()},
                         dict.fromkeys((older, damaged, other), "verified"))

        (bid, stamp), = self.sql_target("SELECT subject, data#>'{checks,read,0}' FROM upms_meta.archive_look"
                                         " WHERE data->>'name'=%s", (damaged,))
        shift = timedelta(days=29, hours=12)
        stamp[1] = (datetime.fromisoformat(stamp[1]) - shift).isoformat()
        stamp[3] -= shift.total_seconds()
        changed = self.sql_target("UPDATE upms_meta.archive_look SET data=jsonb_set(data,'{checks,read,0}',%s)"
                                  " WHERE subject=%s RETURNING subject", (Jsonb(stamp), bid))
        self.assertEqual(changed, [(bid,)])
        with (folder / damaged).open("r+b") as file:
            byte = file.read(1)[0]
            file.seek(0)
            file.write(bytes([byte ^ 1]))
        starts = self.sql_target("SELECT data FROM upms_meta.archive_look WHERE subject=''")
        self.assertEqual(len(starts), 1)
        (initial,), = starts
        (self.root / "read-only-turn").touch()
        self.turn(b"fixture read detected bad bytes")
        self.assertEqual(self.sql_target("SELECT data->'open'->>0 FROM upms_meta.archive_look WHERE subject=%s",
                                         (bid,)), [("read",)])
        self.kill_checker()

        self.assertIn(b"fixture startup before commit", self.start_checker("settling", b"fixture startup before commit"))
        (interrupted,), = self.sql_target("SELECT data FROM upms_meta.archive_look WHERE subject=''")
        self.assertGreater(interrupted["floor"], initial["floor"])
        self.assertEqual(interrupted["basis"][0], "fixture-reboot")
        self.kill_checker()
        self.start_checker("recovered")
        (final,), = self.sql_target("SELECT data FROM upms_meta.archive_look WHERE subject=''")
        self.assertGreater(final["floor"], interrupted["floor"])
        self.assertEqual(final["basis"], interrupted["basis"])

        after = self.checks()
        self.assertEqual(after[damaged]["check_state"], "could_not_check")
        self.assertEqual(after[damaged]["doubt"][1], "interrupted")
        self.assertEqual(self.sql_target("SELECT data->'open' FROM upms_meta.archive_look WHERE subject=%s",
                                         (bid,)), [(None,)])
        for name in (older, other):
            self.assertEqual(after[name], before[name])

    def test_p51w_restore_without_publication_proof_never_counts_the_valid_target_file(self):
        remote, folder = self.remote("remote")
        local = {"target_id": self.tid, "class": "local", "policy": "dated", "locator": {"path": str(self.target)}}
        self.start_observer()
        self.configure([remote, local])
        source = self.target / self.publish(local)
        copied = self.publish(remote)
        self.turn()
        self.assertEqual(self.statements()["newest_verified_off_machine"]["name"], copied)
        self.stop()
        shutil.rmtree(self.product_cfg.data_dir)
        restored = self.result(self.archive_command(source, input_text="yes\n"))
        self.assertEqual(restored["state"], "restore_unproven")
        self.start_checker("recovered", b"upmsd: restore_waiting")
        with self.client() as client:
            answer = client.call("restore_acknowledge", restore_id=restored["restore_id"],
                                 confirmed=True, **self.authorization())
            self.assertEqual(answer["proof"], "unproven_acknowledged")
        self.assertTrue((folder / copied).is_file())
        self.assertEqual(self.sql_target("SELECT name FROM canonical.backup_inventory WHERE name=%s", (copied,)), [])
        for phase in ("before listing", "after listing"):
            with self.subTest(phase=phase):
                status = self.statements("no_verified_off_machine_copy")
                self.assertIsNone(status["archive_checked_at"])
                self.assertIsNone(status["newest_verified_off_machine"])
                self.assertIsNone(status["archive_observation"])
            if phase == "before listing":
                self.turn()
