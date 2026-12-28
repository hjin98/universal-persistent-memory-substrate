"""Backup work custody through the purge controller and ordinary producers."""

import os
import json
import socket
import shutil
import signal
import subprocess
import sys
import time
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager, nullcontext
from dataclasses import replace
from datetime import datetime, timezone
import fcntl
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

import psycopg

from upms import archive, backup, backup_work, backup_worker, config, credentials, deletion, gateb_entry, purge
from upms import reads as reads_module, replica_backup, restore_command
from upms.errors import UpmsError
from upms.ids import new_id
from tests import test_archive_ops, test_daemon, test_deletion


class ShortSocket:
    @classmethod
    def setUpClass(cls):
        render = config.render

        def short_socket(**fields):
            if os.environ.get("UPMS_PG_TCP") == "1" and len(fields["socket"]) >= 107:
                fields["socket"] = str(Path(os.environ["TMPDIR"]) / "s")
                fields["pg_socket_dir"] = str(Path.cwd())
            fields["data_dir"] = str(Path(fields["data_dir"]).resolve())
            return render(**fields)

        with patch.object(test_daemon.config, "render", short_socket):
            super().setUpClass()


class Completion(ShortSocket, test_deletion.DeletionFixture):
    def deletion(self):
        target = self.put("P45 deletion witness")
        self.put("The personal scope still contains a second record.")
        return self.drop([target])["deletion_id"]

    def fixed_or_pending(self, deletion_id, material):
        for _ in range(8):
            self.inst.purge.tick()
        state = self.state_of(deletion_id)
        self.assertFalse(state == "managed_complete" and os.path.lexists(material),
                         f"recorded managed_complete while {material.name} remained")

    def test_unrecorded_build_and_physical_work(self):
        data = Path(self.cfg.data_dir)
        for root, name, kind in (("archive-staging", archive.new_archive_id(), "archive"),
                                 ("replica-backup", f"building-{new_id()}", "physical"),
                                 ("replica-backup", "pending", "physical")):
            with self.subTest(root=root, name=name):
                identity = self.deletion()
                area = data / root / name
                area.parent.mkdir(mode=0o700, exist_ok=True)
                area.mkdir(mode=0o700)
                self.addCleanup(shutil.rmtree, area, ignore_errors=True)
                backup_work.mark_directory(area, kind)
                material = area / ("archive.age" if kind == "archive" else "keys.age")
                material.write_bytes(b"synthetic sealed key material")
                self.finish_purge(identity, states=("managed_complete",))
                self.assertFalse(material.exists())

    def test_startup_leaves_owned_archive_build(self):
        area = Path(self.cfg.data_dir) / "archive-staging" / archive.new_archive_id()
        area.parent.mkdir(mode=0o700, exist_ok=True)
        area.mkdir(mode=0o700)
        self.addCleanup(shutil.rmtree, area, ignore_errors=True)
        backup_work.mark_directory(area, "archive")
        source = area / "archive.age"
        source.write_bytes(b"synthetic interrupted archive")
        self.restart()
        self.assertFalse(source.exists(), "startup did not reclaim the abandoned archive build")

    def test_archive_child_keeps_successor_cleanup_out(self):
        writer = self.inst.archives.writer()
        lock = Path(self.cfg.data_dir) / f".upms-backup-{self.tenant}.lock"
        with writer.locked():
            child = subprocess.Popen([sys.executable, "-c", "import sys; sys.stdin.read()"],
                                     stdin=subprocess.PIPE, pass_fds=backup_work.child_fds())
        try:
            with lock.open("rb") as independent, self.assertRaises(BlockingIOError):
                fcntl.flock(independent, fcntl.LOCK_EX | fcntl.LOCK_NB)
        finally:
            child.communicate(timeout=5)

    def test_private_payload_work_under_searchable_data_is_reclaimed(self):
        data = Path(self.cfg.data_dir)
        old_mode = data.stat().st_mode & 0o777
        data.chmod(0o755)
        self.addCleanup(data.chmod, old_mode)
        path = data / ("payload-repair-" + new_id())
        path.mkdir(mode=0o700)
        self.addCleanup(shutil.rmtree, path, ignore_errors=True)
        (path / "source.upmsarc").write_bytes(b"fixture payload repair material")
        self.finish_purge(self.deletion(), states=("managed_complete",))
        self.assertFalse(path.exists())

    def test_backup_reaps_build_killed_before_its_mark(self):
        writer = self.inst.archives.writer()
        root = Path(writer.staging_root)
        root.mkdir(mode=0o700, exist_ok=True)
        area = root / archive.new_archive_id()
        child = subprocess.run([sys.executable, "-c",
                                "import os, signal, sys; os.mkdir(sys.argv[1], 0o700);"
                                "os.kill(os.getpid(), signal.SIGKILL)", str(area)])
        self.assertEqual(child.returncode, -signal.SIGKILL)
        self.assertTrue(area.is_dir())
        with writer.locked():
            writer._clear_staging()
        self.assertFalse(area.exists())

    def test_archive_sweep_preserves_a_foreign_hard_link(self):
        writer = self.inst.archives.writer()
        root = Path(writer.staging_root)
        root.mkdir(mode=0o700, exist_ok=True)
        area = root / archive.new_archive_id()
        area.mkdir(mode=0o700)
        self.addCleanup(shutil.rmtree, area, ignore_errors=True)
        outside = Path(self.root) / "independent-file"
        outside.write_bytes(b"fixture sentinel")
        self.addCleanup(outside.unlink)
        link = area / "archive.age"
        os.link(outside, link)
        with writer.locked(), self.assertRaisesRegex(UpmsError, "archive_failed"):
            writer._clear_staging()
        self.assertTrue(link.exists())
        self.assertEqual(outside.read_bytes(), b"fixture sentinel")

    def test_archive_claim_does_not_follow_a_link_below_data(self):
        writer = self.inst.archives.writer()
        with tempfile.TemporaryDirectory(dir=self.cfg.data_dir) as root:
            root = Path(root)
            alias, actual = root / "linked", root / "other"
            actual.mkdir(mode=0o700)
            alias.symlink_to(actual)
            identity = archive.new_archive_id()
            area = actual / identity
            area.mkdir(mode=0o700)
            sentinel = area / "foreign"
            sentinel.write_bytes(b"separate directory")
            self.sql("INSERT INTO upms_meta.archive_staging (archive_id, tenant_id, staging_dir)"
                     " VALUES (%s, %s, %s)", (identity, self.tenant, str(alias / identity)))
            try:
                with writer.locked(), self.assertRaisesRegex(UpmsError, "archive_failed"):
                    writer._clear_staging()
                self.assertTrue(sentinel.is_file())
            finally:
                self.sql("DELETE FROM upms_meta.archive_staging WHERE archive_id=%s", (identity,))

    def test_unlisted_member_appearing_after_the_walk_stays(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root).resolve() / "work"
            path.mkdir(mode=0o700)
            backup_work.mark_directory(path, "archive")
            original = backup_work._tree

            def inject(fd, mount, *args):
                listed = original(fd, mount, *args)
                (path / "owner-note.txt").write_bytes(b"foreign bytes")
                return listed

            with patch.object(backup_work, "_tree", inject):
                with self.assertRaises(OSError):
                    backup_work.remove_tree(path, "archive")
            self.assertTrue((path / "owner-note.txt").is_file())

    def test_unclaimed_attempt_name_holds_completion(self):
        identity = self.deletion()
        root = Path(self.cfg.data_dir) / "archive-staging"
        root.mkdir(mode=0o700, exist_ok=True)
        file = root / (archive.new_archive_id() + ".attempt")
        file.write_bytes(b"foreign bytes")
        self.addCleanup(file.unlink, missing_ok=True)
        self.fixed_or_pending(identity, file)
        self.assertTrue(file.is_file())
        status = self.status(identity)
        self.assertEqual(status["reason"], "backup_work_archive")
        evidence = next(item["reason"] for item in status["surfaces"] if item["surface"] == "backup_work")
        self.assertIn(file.name, evidence)
        self.assertIn("unrecognized_member", evidence)

    def test_status_reads_recorded_custody_without_the_work_lock(self):
        identity = self.deletion()
        image = Path(self.cfg.data_dir).parent / ("upgrade-" + new_id() + ".upmsimg")
        image.touch()
        self.addCleanup(image.unlink)
        self.finish_purge(identity, states=("purged_live",))
        self.inst.purge.tick()
        with patch.object(backup_work, "custody", side_effect=AssertionError("status took work custody")):
            self.assertEqual(self.status(identity)["reason"], "backup_work_upgrade")

    def test_p94_unknown_work_custody_overrides_a_stale_reason_for_key_status(self):
        unit = self.put("Wrapped key witness")
        self.put("Survivor")
        identity = self.drop([unit])["deletion_id"]
        self.finish_purge(identity, states=("managed_complete",))

        def key_surface():
            return next(s for s in self.status(identity)["surfaces"] if s["surface"] == "keys")

        self.assertEqual(key_surface()["versions"], {"destroyed": 1})
        self.sql("UPDATE canonical.deletion SET reason_class = 'mirror', surfaces = surfaces || %s::jsonb"
                 " WHERE deletion_id = %s", ('[{"surface":"backup_work","state":"unknown_custody"}]', identity))
        self.assertEqual(key_surface()["versions"], {"destroy_pending": 1})
        self.assertEqual(key_surface()["state"], "destroy_pending")
        self.inst.purge._completion([identity], ("backup_work_upgrade", "fixture"), None)
        self.assertEqual(self.status(identity)["reason"], "backup_work_upgrade")
        self.inst.purge._completion([identity], None, None)
        self.assertIsNone(self.status(identity)["reason"])
        self.assertEqual(key_surface()["versions"], {"destroyed": 1})

    def test_purge_sweep_has_a_cadence(self):
        identity = self.deletion()
        path = Path(self.cfg.data_dir).parent / ("upgrade-" + new_id() + ".upmsimg")
        path.touch()
        self.addCleanup(path.unlink)
        self.finish_purge(identity, states=("purged_live",))
        controller = self.inst.purge
        with patch.object(backup_work, "custody", wraps=backup_work.custody) as sweep, \
                patch.object(purge, "monotonic", return_value=time.monotonic() + 1) as clock:
            for _ in range(5):
                controller.tick(retry_delay=purge.RETRY_DELAY)
            self.assertEqual(sweep.call_count, 1)
            clock.return_value += 61
            controller.tick(retry_delay=purge.RETRY_DELAY)
            self.assertEqual(sweep.call_count, 2)

    def test_r2_sweep_pages_under_one_fence(self):
        identities = [self.deletion() for _ in range(3)]
        controller = self.inst.purge
        with (patch.object(purge, "CUSTODY_BATCH", 1),
              patch.object(backup_work, "custody", wraps=backup_work.custody) as sweep,
              patch.object(purge, "monotonic", return_value=time.monotonic() + 1) as clock):
            for ref in identities:
                # Drive live steps independently of the completion scan.
                self.sql("UPDATE canonical.deletion SET state='purged_live' WHERE deletion_id=%s", (ref,))
            controller._retire(interval=60)
            self.assertEqual(sweep.call_count, 1)
            self.assertEqual([self.state_of(ref) for ref in identities], ["managed_complete"] * 3)
            controller._retire(interval=60)
            self.assertEqual(sweep.call_count, 1)
            clock.return_value += 60
            controller._retire(interval=60)
            self.assertEqual([self.state_of(ref) for ref in identities], ["managed_complete"] * 3)

    def test_r2_budget_resumes_both_page_cursors(self):
        identities = [self.deletion() for _ in range(2)]
        for ref in identities:
            self.sql("UPDATE canonical.deletion SET state='purged_live' WHERE deletion_id=%s", (ref,))
        controller = self.inst.purge
        first = ("first", 1)
        retired, visited = [], []
        order = [ref for ref, in self.sql(
            "SELECT deletion_id FROM canonical.deletion WHERE tenant_id=%s"
            " AND state IN ('purged_live','managed_complete') ORDER BY deletion_id", (self.tenant,))]
        def plan(conn, tenant, cursor):
            return ([first], first) if cursor == ("", 0) else ([("second", 1)], None)

        complete = controller._completion
        now = time.monotonic() + 1
        def advance(ids, problem, generation):
            visited.extend(ids)
            complete(ids, problem, generation)
            clock.return_value += purge.CUSTODY_BUDGET

        with (patch.object(purge, "CUSTODY_BATCH", 1),
              patch.object(purge, "monotonic", return_value=now) as clock,
              patch.object(controller, "_work_after", 0), patch.object(controller, "_waiting", self.queues()),
              patch.object(controller, "_custody_cursor", ""),
              patch.object(controller, "_key_cursor", ("", 0)),
              patch.object(purge.keys, "retirement_plan", side_effect=plan),
              patch.object(purge.keys, "destroy_retired",
                           side_effect=lambda txn, planned, **kw: retired.extend(planned)),
              patch.object(controller, "_completion", side_effect=advance)):
            controller._retire(interval=60)
            self.assertEqual(retired, [first])
            self.assertEqual(visited, order[:1])
            clock.return_value = now + 60
            controller._retire(interval=60)
            # The deletions had the last step, so the keys come first and go on where they were.
            self.assertEqual((retired, visited), ([first, ("second", 1)], order[:2]))

    def test_r3_failed_deletion_does_not_hold_its_page_or_the_next(self):
        ids = sorted(self.deletion() for _ in range(6))
        bad = ids[1]
        for ref in ids:
            self.sql("UPDATE canonical.deletion SET state='purged_live' WHERE deletion_id=%s", (ref,))
        controller = self.inst.purge
        original = deletion.work_row
        attempts = []

        def read_row(conn, tenant, ref):
            if ref == bad:
                attempts.append(ref)
                raise OSError("persistent failure of one deletion fixture")
            return original(conn, tenant, ref)

        with (patch.object(purge, "CUSTODY_BATCH", 3),
              patch.object(controller, "_custody_cursor", ""),
              patch.object(deletion, "work_row", side_effect=read_row)):
            for _ in range(8):
                # The daemon already retries a sweep that raises.
                try:
                    controller._retire()
                except OSError:
                    pass
            self.assertEqual([self.state_of(ref) for ref in ids],
                             ["managed_complete", "purged_live", "managed_complete", "managed_complete", "managed_complete", "managed_complete"])
            self.assertGreater(len(attempts), 1)
        self.finish_purge(bad, states=("managed_complete",))

    def test_r3_failed_key_does_not_hold_its_page_or_the_next(self):
        controller = self.inst.purge
        bad, peer, later = [(name, 1) for name in ("bad", "peer", "later")]
        destroyed, attempts = set(), []

        def plan(conn, tenant, cursor):
            page, next_page = ([bad, peer], peer) if cursor == ("", 0) else ([later], None)
            return [key for key in page if key not in destroyed], next_page

        def destroy(txn, *, planned, **kwargs):
            if bad in planned:
                attempts.append(bad)
                raise OSError("persistent failure of one key fixture")
            destroyed.update(planned)

        with (patch.object(controller, "_key_cursor", ("", 0)),
              patch.object(purge.keys, "retirement_plan", side_effect=plan),
              patch.object(purge.keys, "destroy_retired", side_effect=destroy)):
            for _ in range(4):
                try:
                    controller._retire()
                except OSError:
                    pass
            self.assertEqual(destroyed, {peer, later})
            self.assertGreater(len(attempts), 1)

    @staticmethod
    def queues():
        return [("key_retirement_retry", []), ("custody_completion_retry", [])]

    def sweep_with(self, error, budget=None):
        """One sweep over six deletions of which every write fails; how many writes it tried."""
        ids = sorted(self.deletion() for _ in range(6))
        for ref in ids:
            self.sql("UPDATE canonical.deletion SET state='purged_live' WHERE deletion_id=%s", (ref,))
        controller, attempts = self.inst.purge, []

        def refuse(batch, *args):
            attempts.append(batch)
            raise error

        with (patch.object(controller, "_custody_cursor", ""), patch.object(controller, "_waiting", self.queues()[::-1]),
              patch.object(controller, "_completion", side_effect=refuse),
              patch.object(purge, "CUSTODY_BUDGET", purge.CUSTODY_BUDGET if budget is None else budget)):
            controller._retire()
        self.assertEqual([self.state_of(ref) for ref in ids], ["purged_live"] * 6)
        for ref in ids:
            self.finish_purge(ref, states=("managed_complete",))
        return attempts

    def test_r3_an_outage_ends_the_sweep_after_one_attempt(self):
        """F-B48-02: a lost connection and a fence too."""
        for error in (UpmsError("replica_unavailable"), UpmsError("fenced"), psycopg.OperationalError("synthetic outage"),
                      psycopg.InterfaceError("synthetic outage")):
            with self.subTest(repr(error)):
                self.assertEqual(len(self.sweep_with(error)), 1)

    def test_r3_single_rows_end_with_the_time_of_the_sweep(self):
        read = self.inst.purge._completion_page
        with patch.object(self.inst.purge, "_completion_page", side_effect=read) as page:
            self.assertEqual(self.sweep_with(RuntimeError("every write fails"), budget=0), [])
            page.assert_called()        # its deletions were found, so only the time kept them from a write

    @contextmanager
    def slow_queues(self, *, read=0, write=0):
        """Four keys and four deletions, of which the first of each never succeeds, under a clock that only the
        work moves."""
        controller, done, reads = self.inst.purge, [], []
        pages = {"key": [(f"key{n}", 1) for n in range(4)], "deletion": [f"deletion{n}" for n in range(4)]}
        now = [time.monotonic() + 1]

        def plan(conn, tenant, cursor):
            reads.append(len(done))
            now[0] += read
            return [key for key in pages["key"] if key not in done], None

        def settle(kind, rows):
            now[0] += write
            if pages[kind][0] in rows:
                raise RuntimeError("this row always fails")
            done.extend(rows)

        class Rows:
            def execute(self, *args):
                return [(ref,) for ref in pages["deletion"] if ref not in done]

        with (patch.object(controller, "_waiting", self.queues()), patch.object(controller, "_key_cursor", ("", 0)),
              patch.object(controller, "_custody_cursor", ""), patch.object(purge, "monotonic", side_effect=lambda: now[0]),
              patch.object(backup_work, "custody", side_effect=lambda *a, **k: nullcontext((None, None))),
              patch.object(reads_module, "read_snapshot", side_effect=lambda *a: nullcontext(Rows())),
              patch.object(purge.keys, "retirement_plan", side_effect=plan),
              patch.object(controller.committer, "internal", side_effect=lambda apply: apply(None)),
              patch.object(purge.keys, "destroy_retired", side_effect=lambda txn, planned, **k: settle("key", planned)),
              patch.object(controller, "_completion", side_effect=lambda ids, *a: settle("deletion", ids))):
            yield controller, done, reads

    def test_r4_a_slow_failing_row_does_not_keep_the_others_waiting(self):
        """F-B47-06: one or two attempts fill the time of a sweep, and the first row of each queue always fails."""
        for write in (3, purge.CUSTODY_BUDGET):
            with self.subTest(write=write), self.slow_queues(write=write) as (controller, done, _):
                for _ in range(12):
                    controller._retire()
                self.assertEqual(set(done), {*((f"key{n}", 1) for n in range(1, 4)), *(f"deletion{n}" for n in range(1, 4))})

    def test_r4_a_slow_read_leaves_its_rows_to_the_next_sweep(self):
        """F-B47-07: no write starts after the time of the sweep, and the page that was read is written before another is read."""
        with self.slow_queues(read=purge.CUSTODY_BUDGET) as (controller, done, reads):
            controller._retire()
            self.assertEqual((done, reads), ([], [0]))
            controller._retire()
            self.assertEqual((len(done), reads), (6, [0, 6]))

    def test_p54s_what_waits_is_written_before_a_page_is_read_and_the_reads_take_turns(self):
        """F-B48-01: each read takes the time of a sweep. One queue has rows and the pages of the other are empty."""
        controller = self.inst.purge
        for full in ("key", "completion"):
            now, steps, left = [time.monotonic() + 1], [], ["row"]

            def read(kind):
                steps.append("read " + kind)
                now[0] += purge.CUSTODY_BUDGET
                return list(left) if kind == full else []

            def write(rows):
                steps.append("write")
                left.clear()

            def snapshot(*args):
                self.assertLess(now[0], end[0], "a snapshot was opened after the time of the sweep")
                return nullcontext(Mock(execute=lambda *a: [(ref,) for ref in read("completion")]))

            end = [0]
            with (self.subTest(full), patch.object(controller, "_waiting", self.queues()),
                  patch.object(controller, "_key_cursor", ("", 0)), patch.object(controller, "_custody_cursor", ""),
                  patch.object(purge, "monotonic", side_effect=lambda: now[0]),
                  patch.object(backup_work, "custody", side_effect=lambda *a, **k: nullcontext((None, None))),
                  patch.object(reads_module, "read_snapshot", side_effect=snapshot),
                  patch.object(purge.keys, "retirement_plan", side_effect=lambda *a: (read("key"), None)),
                  patch.object(controller.committer, "internal", side_effect=lambda apply: apply(None)),
                  patch.object(purge.keys, "destroy_retired", side_effect=lambda txn, planned, **k: write(planned)),
                  patch.object(controller, "_completion", side_effect=lambda ids, *a: write(ids))):
                for _ in range(5):
                    end[0] = now[0] + purge.CUSTODY_BUDGET
                    controller._retire()
            order = ["read key", "read completion", "read key", "read completion", "read key"]
            order.insert(1 if full == "key" else 2, "write")
            self.assertEqual(steps, order)

    def test_p54s_a_walk_that_takes_the_time_leaves_one_step(self):
        """F-B48-01: the clock is looked at again once custody is held. One step still follows, or no work would end."""
        controller, now, steps = self.inst.purge, [time.monotonic() + 1], []

        @contextmanager
        def walk(*args, **kwargs):
            now[0] += purge.CUSTODY_BUDGET
            yield None, None

        with (patch.object(controller, "_waiting", [("key_retirement_retry", [["key"]]), ("custody_completion_retry", [])]),
              patch.object(purge, "monotonic", side_effect=lambda: now[0]), patch.object(backup_work, "custody", walk),
              patch.object(reads_module, "read_snapshot", side_effect=AssertionError("read after the time")),
              patch.object(purge.keys, "destroy_retired", side_effect=lambda txn, *, planned, **_: steps.append(planned))):
            controller._waiting[0][1].append(["later key"])
            controller._retire()
            self.assertEqual((steps, [batches for _, batches in controller._waiting if batches]), ([["key"]], [[["later key"]]]))
            # What waits in both queues is written in turns.
            dict(controller._waiting)["custody_completion_retry"].append(["deletion"])
            with patch.object(controller, "_completion", side_effect=lambda ids, *a: steps.append(ids)):
                dict(controller._waiting)["key_retirement_retry"].append(["last key"])
                for _ in range(3):
                    controller._retire()
            self.assertEqual(steps[1:], [["deletion"], ["later key"], ["last key"]])

    def test_p54t_a_page_is_not_read_when_its_opening_took_the_time(self):
        """F-B52-01: two openings do not fit into one sweep. The queue that was not read comes first in the next one."""
        controller, now, steps = self.inst.purge, [time.monotonic() + 1], []

        def snapshot(*args):
            now[0] += 0.6 * purge.CUSTODY_BUDGET
            return nullcontext(Mock(execute=lambda *a: steps.append("completion") or []))

        with (patch.object(controller, "_waiting", self.queues()), patch.object(controller, "_key_cursor", ("", 0)),
              patch.object(controller, "_custody_cursor", ""), patch.object(purge, "monotonic", side_effect=lambda: now[0]),
              patch.object(backup_work, "custody", side_effect=lambda *a, **k: nullcontext((None, None))),
              patch.object(reads_module, "read_snapshot", side_effect=snapshot),
              patch.object(purge.keys, "retirement_plan", side_effect=lambda *a: steps.append("key") or ([], None))):
            for order in (["key"], ["key", "completion"], ["key", "completion", "key"]):
                controller._retire()
                self.assertEqual(steps, order)

    def test_p54t_a_finished_deletion_is_judged_again_in_the_sweep_that_writes_it(self):
        """F-B52-01: every walk takes the time, so a sweep has one operation, a read or a write. The write goes by the
        custody of its own sweep."""
        ref, controller, now = self.deletion(), self.inst.purge, [time.monotonic() + 1]
        self.sql("UPDATE canonical.deletion SET state='purged_live' WHERE deletion_id=%s", (ref,))
        held, operations = ("backup_work_upgrade", "/fixture", "upgrade_image"), []

        def counted(name, original):
            return lambda *args, **kwargs: operations.append(name) or original(*args, **kwargs)

        @contextmanager
        def walk(*args, **kwargs):
            now[0] += purge.CUSTODY_BUDGET * spent
            yield problem, None

        with (patch.object(controller, "_waiting", self.queues()), patch.object(controller, "_key_cursor", ("", 0)),
              patch.object(controller, "_custody_cursor", ""), patch.object(purge, "monotonic", side_effect=lambda: now[0]),
              patch.object(backup_work, "custody", walk),
              patch.object(purge.keys, "retirement_plan", return_value=([], None)),
              patch.object(reads_module, "read_snapshot", counted("read", reads_module.read_snapshot)),
              patch.object(controller.committer, "internal", counted("write", controller.committer.internal))):
            # The last sweep has time: the hold is written once.
            for problem, operation, reason, spent in ((None, ["read"], None, True), (None, ["read"], None, True),
                                                      (held, ["write"], held[0], True), (held, ["read"] * 2, held[0], False)):
                controller._retire()
                self.assertEqual((operations, self.sql(
                    "SELECT state, reason_class FROM canonical.deletion WHERE deletion_id=%s", (ref,))),
                    (operation, [("purged_live", reason)]))
                operations.clear()
            self.assertEqual([batches for _, batches in controller._waiting], [[], []])
        self.finish_purge(ref, states=("managed_complete",))

    @contextmanager
    def planning(self, lookup, cost=0):
        """One sweep reads a page of three deletions that need no change. ``lookup`` stands for the look at a row."""
        controller, now, asked, written = self.inst.purge, [time.monotonic() + 1], [], []
        pages = [[("one",), ("two",), ("three",)]]

        def row(conn, tenant, ref):
            asked.append(ref)
            now[0] += cost
            lookup(ref)
            return {"state": "purged_live", "reason_class": None, "surfaces": []}

        with (patch.object(controller, "_waiting", [("custody_completion_retry", [])]),
              patch.object(controller, "_custody_cursor", ""), patch.object(purge, "CUSTODY_BATCH", 3),
              patch.object(purge, "monotonic", side_effect=lambda: now[0]),
              patch.object(reads_module, "read_snapshot", side_effect=lambda *a: nullcontext(
                  Mock(execute=lambda *a: pages.pop() if pages else []))),
              patch.object(purge.deletion, "work_row", side_effect=row),
              patch.object(purge.deletion, "copy_state", side_effect=lambda conn, tenant, row: row["state"]),
              patch.object(controller, "_completion", side_effect=lambda ids, *a: written.append(ids))):
            yield controller, now, asked, written

    def test_p54u_a_page_judges_only_the_rows_that_the_time_allows(self):
        """F-B55-01: no look at a row starts after the time. A row that was not looked at is left to its write. A look is
        several queries, here one timed call: once begun, it is finished after the time (the limit of F-B57-01)."""
        for walk, asked_for, left in ((0, ["one", "two"], ["three"]), (purge.CUSTODY_BUDGET, [], ["one", "two", "three"])):
            with self.subTest(walk=walk), self.planning(lambda ref: None, 0.6 * purge.CUSTODY_BUDGET) as (
                    controller, now, asked, written):
                @contextmanager
                def custody(*args, **kwargs):
                    now[0] += walk
                    yield None, None

                with patch.object(backup_work, "custody", custody):
                    controller._retire()
                self.assertEqual((asked, written, controller._waiting), (asked_for, [], [("custody_completion_retry", [left])]))

    def test_p54u_an_outage_ends_the_sweep_while_it_plans(self):
        """F-B55-01: what ends a sweep in writing ends it in planning, and the page is read again. Another fault is
        the row's own."""
        for error, ends in ((psycopg.OperationalError("synthetic"), True), (psycopg.InterfaceError("synthetic"), True),
                            (UpmsError("fenced"), True), (RuntimeError("synthetic"), False)):
            def lookup(ref):
                if ref == "two":
                    raise error

            with (self.subTest(type(error).__name__), self.planning(lookup) as (controller, _, asked, written),
                  patch.object(backup_work, "custody", side_effect=lambda *a, **k: nullcontext((None, None)))):
                if ends:
                    with self.assertRaises(type(error)):
                        controller._retire()
                    self.assertEqual((asked, written, controller._custody_cursor), (["one", "two"], [], ""))
                    self.assertEqual(controller._waiting, [("custody_completion_retry", [])])
                else:
                    try:
                        controller._retire()
                    except RuntimeError:
                        self.fail("a damaged row ended the sweep")
                    self.assertEqual((asked, written), (["one", "two", "three"], [["two"]]))

    def test_p54s_a_silent_key_service_ends_the_key_work_and_not_the_deletions(self):
        """F-B48-02: every page of keys would ask it again."""
        pages, asked, done = {("", 0): "first", ("first", 1): "second", ("second", 1): "third"}, [], []
        controller = self.inst.purge

        def plan(conn, tenant, cursor):
            key = (pages[cursor], 1)
            return [key], key if key[0] != "third" else None

        def destroy(txn, *, planned, **kwargs):
            asked.extend(planned)
            raise purge.crypto.KmsUnavailable

        with (patch.object(controller, "_waiting", self.queues()), patch.object(controller, "_key_cursor", ("", 0)),
              patch.object(controller, "_custody_cursor", ""),
              patch.object(backup_work, "custody", side_effect=lambda *a, **k: nullcontext((None, None))),
              patch.object(reads_module, "read_snapshot", side_effect=lambda *a: nullcontext(
                  Mock(execute=lambda *a: [(ref,) for ref in ("a", "b") if ref not in done]))),
              patch.object(purge.keys, "retirement_plan", side_effect=plan),
              patch.object(controller.committer, "internal", side_effect=lambda apply: apply(None)),
              patch.object(purge.keys, "destroy_retired", side_effect=destroy),
              patch.object(controller, "_completion", side_effect=lambda ids, *a: done.extend(ids))):
            controller._retire()
            self.assertEqual((asked, done), ([("first", 1)], ["a", "b"]))
            controller._retire()
            self.assertEqual(asked, [("first", 1), ("second", 1)])      # the next sweep asks once more

    @contextmanager
    def former(self, path):
        """The configuration names ``path`` as a former data directory."""
        (revision,), = self.sql(
            "INSERT INTO canonical.instance_config SELECT tenant_id, revision_no + 1, commit_position,"
            " committed_at, schema_version, digest, settings || jsonb_build_object('data_dir', %s::text),"
            " applied_by, transmitter FROM canonical.instance_config WHERE tenant_id = %s"
            " ORDER BY revision_no DESC LIMIT 1 RETURNING revision_no", (str(path), self.tenant))
        try:
            yield
        finally:
            self.sql("DELETE FROM canonical.instance_config WHERE tenant_id=%s AND revision_no=%s",
                     (self.tenant, revision))

    def test_p54s_a_loop_above_a_place_holds_custody(self):
        """F-B48-03: the sweep records a hold at the place, and the link stays."""
        loop = Path(self.root).resolve() / "loop"
        loop.symlink_to(loop)
        self.addCleanup(loop.unlink)
        for former, action in ((loop / "data", None), (loop, "First check the target")):
            with self.subTest(str(former)), self.former(former), \
                    backup_work.custody(self.inst.committer, clear=True) as (problem, _):
                self.assertEqual(problem[:2], ("backup_work_data_directory", str(former)))
                self.assertIn(action or "Error", problem[2])
        self.assertTrue(loop.is_symlink())

    def test_p54t_a_former_place_behind_a_link_that_leads_nowhere_is_a_hold(self):
        """F-B52-03: the work is still at the place that the link does not reach."""
        home = Path(self.root).resolve()
        volume, above = home / "former-volume", home / "above"
        (volume / "deep" / ".former-data.restore-tests").mkdir(parents=True)
        for link in (above, above / "deep"):
            former = above / "deep" / "former-data"
            if link != above:
                above.mkdir()
            link.symlink_to(home / "unresolved-volume")
            with self.subTest(link.name), self.former(former):
                with backup_work.custody(self.inst.committer, clear=True) as (problem, _):
                    self.assertEqual(problem, ("backup_work_data_directory", str(former), "unresolved"))
                link.unlink()
                with backup_work.custody(self.inst.committer, clear=True) as (problem, _):
                    self.assertIsNone(problem)              # nothing is there any more: the limit of P45R2
        above.rmdir()
        shutil.rmtree(volume)

    def test_p54u_a_former_parent_is_the_one_that_was_named(self):
        """F-B55-02: ".." behind a missing name leads nowhere, and not to the directory beside it."""
        home = Path(self.root).resolve()
        (home / "decoy").mkdir()
        self.addCleanup((home / "decoy").rmdir)
        above = home / "above"
        for to, cause in (("missing/../decoy", "unresolved"), ("decoy", None)):
            above.symlink_to(to)
            try:
                with self.subTest(to), self.former(above / "former-data"), \
                        backup_work.custody(self.inst.committer, clear=True) as (problem, _):
                    self.assertEqual(problem, cause and ("backup_work_data_directory", str(above / "former-data"), cause))
            finally:
                above.unlink()
        # The scratch rule looks at the name first, also when nothing is there.
        gone, check = home / "gone" / "former-data", gateb_entry.require_off_scratch

        def scratch(*targets, **options):
            if gone in targets:
                raise gateb_entry.refusal("scratch_target_unadmitted")
            return check(*targets, **options)

        with self.former(gone), patch.object(gateb_entry, "require_off_scratch", scratch), \
                backup_work.custody(self.inst.committer, clear=True) as (problem, _):
            self.assertEqual((problem or ())[:2], ("backup_work_data_directory", str(gone)))

    def test_r2_empty_former_parent_is_not_written(self):
        parent = Path(self.root).resolve() / ("former-" + new_id())
        parent.mkdir(mode=0o555)
        former = parent / "data"
        (revision,), = self.sql(
            "INSERT INTO canonical.instance_config SELECT tenant_id, revision_no + 1, commit_position,"
            " committed_at, schema_version, digest, settings || jsonb_build_object('data_dir', %s::text),"
            " applied_by, transmitter FROM canonical.instance_config WHERE tenant_id = %s"
            " ORDER BY revision_no DESC LIMIT 1 RETURNING revision_no", (str(former), self.tenant))
        self.addCleanup(self.sql, "DELETE FROM canonical.instance_config WHERE tenant_id=%s AND revision_no=%s",
                        (self.tenant, revision))
        self.addCleanup(parent.chmod, 0o700)
        identity = self.deletion()
        self.finish_purge(identity, states=("managed_complete",))
        self.assertEqual(list(parent.iterdir()), [])

    def test_r2_lock_contention_is_explained_at_direct_entry(self):
        identity = self.deletion()
        with backup_work.producer(self.cfg.data_dir):
            self.finish_purge(identity, states=("purged_live",))
            self.inst.purge.tick()
            status = self.status(identity)
        self.assertEqual(status["reason"], "backup_work_busy")
        reason = next(item["reason"] for item in status["surfaces"] if item["surface"] == "backup_work")
        self.assertIn("a backup or restore is running", reason)

    def test_former_data_enoent_skips_only_the_data_directory(self):
        former = Path(self.root).resolve() / "former-parent" / "former-data"
        former.parent.mkdir()
        (revision,), = self.sql(
            "INSERT INTO canonical.instance_config SELECT tenant_id, revision_no + 1, commit_position,"
            " committed_at, schema_version, digest, settings || jsonb_build_object('data_dir', %s::text),"
            " applied_by, transmitter FROM canonical.instance_config WHERE tenant_id = %s"
            " ORDER BY revision_no DESC LIMIT 1 RETURNING revision_no", (str(former), self.tenant))
        self.addCleanup(self.sql, "DELETE FROM canonical.instance_config WHERE tenant_id=%s AND revision_no=%s",
                        (self.tenant, revision))
        sibling = former.with_name(f".{former.name}.restore-{new_id()}")
        sibling.mkdir(mode=0o700)
        backup_work.mark_directory(sibling, "restore_stage")
        (sibling / "data-copy").write_bytes(b"fixture material")
        with backup_work.custody(self.inst.committer, clear=True) as (problem, _):
            self.assertIsNone(problem)
        self.finish_purge(self.deletion(), states=("managed_complete",))
        self.assertFalse(sibling.exists())
        former.parent.rename(former.parent.with_name("disconnected-parent"))
        self.finish_purge(self.deletion(), states=("managed_complete",))

    def test_former_data_permission_error_is_a_hold(self):
        former = Path(self.root).resolve() / "former-data"
        former.mkdir(mode=0o700)
        self.addCleanup(former.rmdir)
        (revision,), = self.sql(
            "INSERT INTO canonical.instance_config SELECT tenant_id, revision_no + 1, commit_position,"
            " committed_at, schema_version, digest, settings || jsonb_build_object('data_dir', %s::text),"
            " applied_by, transmitter FROM canonical.instance_config WHERE tenant_id = %s"
            " ORDER BY revision_no DESC LIMIT 1 RETURNING revision_no", (str(former), self.tenant))
        self.addCleanup(self.sql, "DELETE FROM canonical.instance_config WHERE tenant_id=%s AND revision_no=%s",
                        (self.tenant, revision))
        original = backup_work.directory
        def deny(path):
            if path == former:
                raise PermissionError("fixture permission error")
            return original(path)
        identity = self.deletion()
        with patch.object(backup_work, "directory", deny):
            self.finish_purge(identity, states=("purged_live",))
            self.inst.purge.tick()
            self.assertEqual(self.status(identity)["reason"], "backup_work_data_directory")
            self.assertEqual(self.state_of(identity), "purged_live")

    def test_r3_former_link_names_the_owner_action_and_preserves_both_places(self):
        home = Path(self.root).resolve()
        former, target = home / "former-data", home / "separate-directory"
        sibling = former.with_name(f".{former.name}.restore-{new_id()}")
        sibling.mkdir(mode=0o700)
        backup_work.mark_directory(sibling, "restore_stage")
        target.mkdir()
        sentinel = target / "keep"
        sentinel.write_bytes(b"fixture outside the former location")
        former.symlink_to(target)
        (revision,), = self.sql(
            "INSERT INTO canonical.instance_config SELECT tenant_id, revision_no + 1, commit_position,"
            " committed_at, schema_version, digest, settings || jsonb_build_object('data_dir', %s::text),"
            " applied_by, transmitter FROM canonical.instance_config WHERE tenant_id = %s"
            " ORDER BY revision_no DESC LIMIT 1 RETURNING revision_no", (str(former), self.tenant))
        self.addCleanup(self.sql, "DELETE FROM canonical.instance_config WHERE tenant_id=%s AND revision_no=%s",
                        (self.tenant, revision))
        identity = self.deletion()
        self.finish_purge(identity, states=("purged_live",))
        self.inst.purge.tick()
        status = self.status(identity)
        self.assertEqual(status["reason"], "backup_work_data_directory")
        reason = next(item["reason"] for item in status["surfaces"] if item["surface"] == "backup_work")
        self.assertIn(f"unlink -- {former}", reason)
        self.assertIn("check the target and former work areas", reason)
        self.assertTrue(former.is_symlink())
        self.assertTrue(sibling.is_dir())
        former.unlink()
        self.finish_purge(identity, states=("managed_complete",))
        self.assertFalse(sibling.exists())
        self.assertEqual(sentinel.read_bytes(), b"fixture outside the former location")

    def test_running_payload_repair_download(self):
        identity = self.deletion()
        entered, resume = threading.Event(), threading.Event()
        paths = []

        def download(cfg, name, kit, work):
            path = Path(work) / "source.upmsarc"
            path.write_bytes(b"synthetic interrupted archive")
            paths.append(path)
            entered.set()
            if not resume.wait(15):
                raise AssertionError("fixture did not release download")
            raise UpmsError("archive_failed", reason="incomplete")

        with patch.object(restore_command, "_read_kit"), patch.object(restore_command, "_archive_source", download), \
                ThreadPoolExecutor(max_workers=1) as threads:
            repair = threads.submit(restore_command.repair_payloads, self.inst, archive_name="fake:archive",
                                    kit_path="fixture-kit", recovery_key=None)
            try:
                self.assertTrue(entered.wait(5))
                self.fixed_or_pending(identity, paths[0])
                self.assertTrue(paths[0].is_file(), "completion removed material held by repair")
                self.assertEqual(self.status(identity)["reason"], "backup_work_busy")
                self.assertEqual(self.sql("SELECT k.state FROM canonical.key_inventory k"
                                          " JOIN canonical.deletion_unit u ON u.revision_id = k.subject_ref"
                                          " WHERE u.deletion_id = %s AND k.key_kind = 'unit_data'", (identity,)),
                                 [("destroy_pending",)])
                # The replica ships under the same admission as its ordinary tick.
                repository = replica_backup.Repository(root=self.root, spool_dir=self.root, replication_dsn="")
                def produce(inst):
                    with backup_work.producer(inst.cfg.data_dir):       # as each part of a tick takes it
                        pass

                with patch.object(repository, "_tick", side_effect=produce) as ship:
                    repository.tick(self.inst)
                    ship.assert_called_once_with(self.inst)
            finally:
                resume.set()
                with self.assertRaisesRegex(UpmsError, "archive_failed"):
                    repair.result(timeout=5)
        self.finish_purge(identity, states=("managed_complete",))

    def test_fence_extends_over_the_completion_commit(self):
        identity = self.deletion()
        controller = self.inst.purge
        completion = controller._completion
        checked = []

        def probe(ids, reason, generation):
            if identity in ids and reason is None:
                with self.assertRaises(BlockingIOError):
                    with backup_work._lock(self.cfg.data_dir, fcntl.LOCK_SH, ".lock"):
                        self.fail("the writer fence ended before the completion commit")
                checked.append(identity)
            return completion(ids, reason, generation)

        with patch.object(controller, "_completion", probe):
            self.finish_purge(identity, states=("managed_complete",))
        self.assertIn(identity, checked)

    def test_a_save_can_commit_during_the_filesystem_sweep(self):
        identity = self.deletion()
        self.finish_purge(identity, states=("purged_live", "managed_complete"))
        work = Path(self.cfg.data_dir).resolve() / ("payload-repair-" + new_id())
        work.mkdir(mode=0o700)
        self.addCleanup(shutil.rmtree, work, ignore_errors=True)
        backup_work.mark_directory(work, "restore")
        blocked, release = threading.Event(), threading.Event()
        remove = backup_work.remove_tree

        def pause(path, kind, **options):
            if path == work:
                blocked.set()
                if not release.wait(10):
                    raise AssertionError("fixture did not release the sweep")
            return remove(path, kind, **options)

        with ThreadPoolExecutor(max_workers=2) as pool, patch.object(backup_work, "remove_tree", pause):
            purge = pool.submit(self.inst.purge.tick)
            try:
                self.assertTrue(blocked.wait(5))
                save = pool.submit(self.put, "saved while the archive sweep was paused")
                try:
                    self.assertTrue(save.result(3))
                except TimeoutError:
                    self.fail("the save waited for the paused filesystem sweep")
            finally:
                release.set()
                purge.result(5)

    def test_held_upgrade_image_blocks_completion_without_disposition(self):
        identity = self.deletion()
        image = Path(self.cfg.data_dir).parent / ("upgrade-" + new_id() + ".upmsimg.partial")
        image.write_bytes(b"fixture sealed image")
        self.addCleanup(image.unlink)
        self.fixed_or_pending(identity, image)
        self.assertEqual(self.status(identity)["reason"], "backup_work_upgrade")
        self.assertEqual(image.read_bytes(), b"fixture sealed image")

    def test_a_marked_retained_instance_still_has_custody(self):
        identity = self.deletion()
        restore_id = new_id()
        root = restore_command._published_name(self.cfg, restore_id)
        root.mkdir(mode=0o700)
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        backup_work.mark_directory(root, "restore_stage")
        (root / "keys").mkdir()
        keys = root / "keys" / "kms.json"
        keys.write_bytes(b"synthetic key copy")
        marker = Path(self.cfg.data_dir) / ".restore-retired"
        marker.write_text(f"retain:{restore_id}")
        self.addCleanup(marker.unlink)
        self.fixed_or_pending(identity, keys)
        self.assertEqual(self.status(identity)["reason"], "backup_work_restore_stage")
        self.assertTrue(keys.exists())

    def test_legacy_unmarked_sibling_allows_restore_but_holds_deletion(self):
        identity = self.deletion()
        stage = restore_command._published_name(self.cfg, new_id())
        stage.mkdir(mode=0o700)
        self.addCleanup(shutil.rmtree, stage, ignore_errors=True)
        source = stage / "legacy-work"
        source.write_bytes(b"interrupted older restore")
        with restore_command._restore_work(self.cfg, False):
            self.assertTrue(source.is_file())
        self.finish_purge(identity, states=("purged_live",))
        self.inst.purge.tick()
        self.assertEqual(self.status(identity)["reason"], "backup_work_restore_stage")
        self.assertNotEqual(self.state_of(identity), "managed_complete")
        self.assertTrue(source.is_file())

    def test_unlink_with_failed_directory_sync_is_pending(self):
        identity = self.deletion()
        area = Path(self.cfg.data_dir) / ("payload-repair-" + new_id())
        area.mkdir(mode=0o700)
        self.addCleanup(shutil.rmtree, area, ignore_errors=True)
        backup_work.mark_directory(area, "restore")
        path = area / "source.upmsarc"
        path.write_bytes(b"synthetic staged bytes")
        sync = os.fsync
        data = area.parent.stat()

        def fail_sync(fd):
            if os.path.samestat(os.fstat(fd), data):
                raise OSError("injected directory sync failure")
            return sync(fd)

        with patch.object(backup_work.os, "fsync", fail_sync):
            for _ in range(8):
                self.inst.purge.tick()
            self.assertNotEqual(self.state_of(identity), "managed_complete")
        self.finish_purge(identity, states=("managed_complete",))

    def test_occupied_test_restore_name(self):
        identity = self.deletion()
        root = restore_command._test_root(Path(self.cfg.data_dir))
        root.mkdir(mode=0o700, exist_ok=True)
        outside = Path(self.root) / "sentinel"
        outside.write_bytes(b"foreign bytes")
        candidate = root / "job-foreign1"
        candidate.symlink_to(outside)
        self.addCleanup(candidate.unlink)
        self.addCleanup(outside.unlink)
        for _ in range(8):
            self.inst.purge.tick()
        self.assertEqual(outside.read_bytes(), b"foreign bytes")
        self.assertTrue(candidate.is_symlink())
        status = self.status(identity)
        self.assertNotEqual(status["state"], "managed_complete", status)
        self.assertEqual(status["reason"], "backup_work_restore")
        detail = next(item["reason"] for item in status["surfaces"] if item["surface"] == "backup_work")
        self.assertIn("symlink", detail)

    def test_abandoned_checked_download(self):
        identity = self.deletion()
        with patch.object(restore_command, "_remove_stage"):
            with restore_command._test_work(self.cfg) as work:
                source = Path(work) / "source.upmsarc"
                source.write_bytes(b"synthetic abandoned archive")
        self.addCleanup(shutil.rmtree, source.parent, ignore_errors=True)
        for _ in range(8):
            self.inst.purge.tick()
        self.assertFalse(source.exists(), "deletion completion does not reclaim the abandoned test job")


class FormerTarget(ShortSocket, test_deletion.DeletionFixture):
    local = test_archive_ops.ArchiveDeletion.local
    configure = test_archive_ops.ArchiveDeletion.configure
    clear_backup_targets = test_archive_ops.ArchiveDeletion.clear_backup_targets

    def test_former_local_target_is_governed_by_inventory(self):
        target = self.local()
        kit = self.configure([target])
        self.clear_backup_targets(recovery_public_key=kit.recovery_recipient, signing_public_key=kit.signing_public_key)
        name = archive.archive_name(self.tenant, datetime.now(timezone.utc), archive.new_archive_id())
        path = Path(target["locator"]["path"]) / (name + ".partial")
        path.write_bytes(b"unidentified bytes in an archive-shaped name")
        removed = self.own("Former target record after restore")
        self.own("another personal record")
        identity = self.drop([removed])["deletion_id"]
        for _ in range(8):
            self.inst.purge.tick()
        self.assertEqual(path.read_bytes(), b"unidentified bytes in an archive-shaped name")
        self.assertEqual(self.state_of(identity), "managed_complete")

    def test_p54s_a_target_that_became_a_loop_holds_custody(self):
        target = self.local()
        self.configure([target])
        path = Path(target["locator"]["path"])
        kept = path.rename(path.with_name(path.name + "-kept"))
        try:
            with backup_work.custody(self.inst.committer, clear=True) as (problem, _):
                self.assertIsNone(problem)          # a target that is gone is governed by its inventory
            for to in (path, path.with_name("nowhere")):        # F-B52-03: a link that leads nowhere does not say so
                path.symlink_to(to)
                with self.subTest(str(to)), backup_work.custody(self.inst.committer, clear=True) as (problem, _):
                    self.assertEqual((problem or ())[:2], ("backup_work_local_target", str(path)))
                path.unlink()
        finally:
            path.unlink(missing_ok=True)
            kept.rename(path)

    def test_matching_legacy_partial_is_cleared_without_recording_an_exit(self):
        target = self.local()
        kit = self.configure([target])
        removed = self.own("Record in a partial archive")
        self.own("Surviving record")
        cut, = self.sql("SELECT commit_position FROM canonical.record WHERE revision_id = %s", (removed,))[0]
        aid, at = archive.new_archive_id(), datetime.now(timezone.utc)
        name = archive.archive_name(self.tenant, at, aid)
        partial = name + ".partial"
        copy = self.inst.archives.writer().record(
            archive_id=aid, target_id=target["target_id"], name=name, cut=cut, cut_at=at.isoformat(),
            closure={"closure": "closed"}, state="staged", prior_state=None, may_exist=True,
            claimed=[partial], off_machine=False)
        path = Path(target["locator"]["path"]) / partial
        path.write_bytes(archive.MAGIC + json.dumps({"format": archive.FORMAT, "archive_id": aid}).encode() + b"\n")
        identity = self.drop([removed])["deletion_id"]
        for _ in range(8):
            self.inst.purge.tick()
        self.assertFalse(path.exists())
        self.assertEqual(self.state_of(identity), "purged_live")
        self.assertEqual(self.sql("SELECT may_exist, exit_basis FROM canonical.backup_inventory WHERE backup_id=%s",
                                  (copy,)), [(True, None)])


class WorkerDeadline(unittest.TestCase):
    def test_stalled_control_reply_aborts_the_worker_group(self):
        parent, peer = socket.socketpair()
        with parent, peer, patch.object(backup_worker.Transfer, "abort") as abort:
            parent.settimeout(0.025)
            transfer = backup_worker.Transfer(parent, None)
            with self.assertRaises(UpmsError):
                transfer.call("names")
            abort.assert_called_once()
            transfer.wire.close()


    def test_abort_wait_timeout_keeps_the_original_error(self):
        worker = Mock()
        worker.wait.side_effect = subprocess.TimeoutExpired("fixture worker", 1)
        failure = UpmsError("archive_failed", reason="incomplete")
        with patch.object(backup_worker.subprocess, "Popen", return_value=worker), \
                patch.object(backup_worker.Transfer, "call", side_effect=failure), \
                patch.object(backup_worker.Transfer, "abort") as abort:
            with self.assertRaises(UpmsError) as original:
                with backup_worker._start("fixture", "fixture", 0, data_dir="fixture",
                                          subject="fixture", rclone="fixture", restore_reader=False,
                                          observe_seconds=None, observer=None):
                    raise failure
            self.assertIs(original.exception, failure)
            abort.assert_called_once()


class CurrentAlias(ShortSocket, test_deletion.DeletionFixture):
    configure = test_archive_ops.ArchiveDeletion.configure
    clear_backup_targets = test_archive_ops.ArchiveDeletion.clear_backup_targets

    def test_open_restore_prompt_leaves_archive_and_guard_available(self):
        root = Path(self.root) / ("guard-" + new_id())
        root.mkdir(mode=0o700)
        kit = self.configure([{"target_id": new_id(), "class": "local", "policy": "dated",
                               "locator": {"path": str(root)}}])
        removed = self.own("fixture deleted at a restore prompt")
        self.own("Personal note kept during the restore prompt")
        identity = self.drop([removed])["deletion_id"]
        with restore_command._restore_work(self.cfg, False):
            self.finish_purge(identity, states=("purged_live",))
            self.inst.purge.tick()
            self.assertEqual(self.status(identity)["reason"], "backup_work_busy")
            self.assertEqual(self.inst.archives.writer().run()[0].state, "current")
            result = restore_command.guard_archive(self.inst, kit.signing_public_key, self.ids["owner"])
        self.assertTrue((Path(self.cfg.owner_dir) / "restore-archives" / result["name"]).is_file())

    def test_observed_current_local_alias_is_swept(self):
        root = Path(self.root) / "alias-target"
        root.mkdir()
        target = new_id()
        self.configure([{"target_id": target, "class": "remote", "policy": "single",
                         "locator": {"backend": "local", "remote": "fixture", "path": "backups"}}])
        stat = root.stat()
        self.inst.committer.local_aliases = {target: (str(root), (stat.st_dev, stat.st_ino))}
        name = archive.archive_name(self.tenant, datetime.now(timezone.utc), archive.new_archive_id())
        partial = root / (name + ".partial")
        with partial.open("xb") as file:
            backup_work.mark(file.fileno(), "local_target")
            file.write(b"fixture interrupted write")
        removed = self.own("Record before a local alias sweep")
        self.own("Retained note")
        identity = self.drop([removed])["deletion_id"]
        self.finish_purge(identity, states=("managed_complete",))
        self.assertFalse(partial.exists())



class RcloneAlias(ShortSocket, test_deletion.DeletionFixture):
    configure = test_archive_ops.ArchiveDeletion.configure
    clear_backup_targets = test_archive_ops.ArchiveDeletion.clear_backup_targets

    def test_r2_removed_local_backend_needs_an_inventory_hold(self):
        target = new_id()
        kit = self.configure([{"target_id": target, "class": "remote", "policy": "single",
                               "locator": {"backend": "local", "remote": "fixture", "path": "backups"}}])
        self.clear_backup_targets(recovery_public_key=kit.recovery_recipient, signing_public_key=kit.signing_public_key)
        removed = self.own("Fixture made after removing a local backend")
        self.own("Surviving fixture")
        identity = self.drop([removed])["deletion_id"]
        self.finish_purge(identity, states=("managed_complete",))
        self.assertEqual(self.status(identity)["backups"], [])

    def test_rclone_local_partial_holds_completion_without_ownership(self):
        root = Path(self.root).resolve() / "rclone-local-target"
        root.mkdir()
        target = new_id()
        self.configure([{"target_id": target, "class": "remote", "policy": "single",
                         "locator": {"backend": "local", "remote": "fixture", "path": "backups"}}])
        info = root.stat()
        self.inst.committer.local_aliases = {target: (str(root), (info.st_dev, info.st_ino))}
        name = archive.archive_name(self.tenant, datetime.now(timezone.utc), archive.new_archive_id())
        partial = root / (name + ".partial.6e5ad425.partial")
        partial.write_bytes(b"unproved partial")
        removed = self.own("Record before an interrupted rclone upload")
        self.own("Personal note kept after the interrupted upload")
        identity = self.drop([removed])["deletion_id"]
        self.finish_purge(identity, states=("purged_live",))
        self.inst.purge.tick()
        self.assertEqual(self.status(identity)["reason"], "backup_work_local_target")
        self.assertTrue(partial.exists())
        partial.unlink()
        self.finish_purge(identity, states=("managed_complete",))


class FilesystemRecovery(unittest.TestCase):
    @staticmethod
    def configuration(root):
        cfg = test_daemon.make_config(root, new_id())
        return replace(cfg, data_dir=str(Path(cfg.data_dir).resolve()))

    def test_r2_linked_parent_cannot_discard_the_retained_instance(self):
        with tempfile.TemporaryDirectory() as root:
            actual = Path(root).resolve() / "actual"
            actual.mkdir()
            alias = actual.parent / "alias"
            alias.symlink_to(actual)
            cfg = test_daemon.make_config(root, new_id())
            cfg = config.parse(config.render(**{**{k: getattr(cfg, k) for k in ("tenant", "socket",
                                "pg_socket_dir", "pg_bin", "owner_dir", "service_dir")},
                                "data_dir": str(alias / "data")}))
            data = Path(cfg.data_dir).resolve()
            data.mkdir(mode=0o700)
            backup_work.mark_directory(data, "restore_stage", cfg.tenant)
            (data / "old-content").write_bytes(b"content of a previous restore")
            identity = new_id()
            staging = restore_command._published_name(cfg, identity)
            stage = restore_command._scratch(str(staging), str(root), cfg)
            restore_command._publish(stage, cfg, True, identity)
            restore_command._discard_stage(cfg, staging)
            self.assertEqual((staging / "old-content").read_bytes(), b"content of a previous restore")
            self.assertFalse((data / "old-content").exists())
            self.assertIn(str(alias / "data"), gateb_entry._targets(cfg, ()))

    def test_r2_config_refuses_a_link_as_the_instance_directory(self):
        with tempfile.TemporaryDirectory() as root:
            actual = Path(root).resolve() / "actual"
            actual.mkdir()
            (Path(root) / "data").symlink_to(actual, target_is_directory=True)
            with self.assertRaisesRegex(config.ConfigError, "data_dir.*symbolic link"):
                test_daemon.make_config(root, new_id())

    def test_r3_physical_restore_preserves_service_files_through_an_alias(self):
        with tempfile.TemporaryDirectory() as root:
            home = Path(root).resolve()
            alias = home / "alias"
            alias.symlink_to(home)
            data = home / "data"
            cli = test_daemon.make_config(root, new_id())
            cfg = config.parse(config.render(tenant=cli.tenant, data_dir=str(data), socket=cli.socket,
                                             pg_socket_dir=cli.pg_socket_dir, pg_bin=cli.pg_bin,
                                             owner_dir=str(alias / "data/owner"),
                                             service_dir=str(alias / "data/credentials")))
            live = credentials.CredentialPlaces(cfg.owner_dir, cfg.service_dir)
            for service in live.places()[1:]:
                credentials._write_secret(live.path(service), b"synthetic service fixture")
            stage = restore_command._scratch(str(home / "stage"), cli.pg_socket_dir, cfg)
            restore_command._preserve_service_files(stage, cfg)
            staged = credentials.CredentialPlaces(stage.owner_dir, stage.service_dir)
            for service in staged.places()[1:]:
                self.assertEqual(credentials.read_credential(staged.path(service)), b"synthetic service fixture")
            self.assertEqual(cfg.owner_dir, str(data / "owner"))
            self.assertIn(str(alias / "data/credentials"), gateb_entry._targets(cfg, ()))
            self.assertNotIn(str(alias / "data/credentials"), gateb_entry._targets(stage, ()))

    def test_r3_a_link_to_the_present_directory_asks_only_for_the_link(self):
        with tempfile.TemporaryDirectory() as root:
            data, former = Path(root).resolve() / "data", Path(root).resolve() / "former"
            data.mkdir()
            former.symlink_to(data)
            with self.assertRaisesRegex(backup_work.Unproved, "Remove only the link: run unlink -- ") as error:
                backup_work._former_work(former, data)
            self.assertNotIn("account for", str(error.exception))

    def test_r4_a_link_that_leads_to_itself_keeps_its_hold(self):
        with tempfile.TemporaryDirectory() as root:
            former = Path(root).resolve() / "former"
            former.symlink_to(former)
            with self.assertRaisesRegex(backup_work.Unproved, "First check the target"):
                backup_work._former_work(former, Path(root).resolve() / "data")

    def test_p54t_only_a_name_missing_in_a_reached_directory_is_absent(self):
        """F-B52-03: the one rule for every place that the custody check may find missing."""
        with tempfile.TemporaryDirectory() as root:
            root = Path(root).resolve()
            (root / "real").mkdir()
            for name, to in (("good", "real"), ("chain", "nowhere"), ("nowhere", "gone"), ("loop", "loop")):
                (root / name).symlink_to(root / to)
            for path, state in (("real", "present"), ("good", "present"), ("gone", "absent"), ("gone/deep/name", "absent"),
                                ("real/name", "absent"), ("good/name", "absent"), ("nowhere", "unresolved"),
                                ("nowhere/deep/name", "unresolved"), ("chain/name", "unresolved"),
                                ("loop", "unresolved"), ("loop/name", "unresolved")):
                with self.subTest(path):
                    self.assertEqual(backup_work.presence(root / path), state)
            with self.subTest("no permission"), patch.object(os, "lstat", side_effect=PermissionError):
                self.assertEqual(backup_work.presence(root / "real" / "name"), "unresolved")

    def test_p54u_a_target_is_the_directory_that_was_named(self):
        """F-B55-02: no archive goes to the directory beside a target that leads nowhere."""
        with tempfile.TemporaryDirectory() as root:
            root = Path(root).resolve()
            (root / "decoy").mkdir()
            (root / "good").symlink_to("decoy")
            (root / "bad").symlink_to("missing/../decoy")
            self.assertEqual(backup.LocalTarget("fixture", str(root / "good")).path, str(root / "decoy"))
            for path in ("bad", "missing/../decoy", "missing"):
                with self.subTest(path):
                    with self.assertRaises(UpmsError) as refused:
                        backup.LocalTarget("fixture", str(root / path))
                    self.assertEqual(refused.exception.to_dict(), {"error": "archive_failed", "reason": "target_unavailable"})

    def test_p54v_a_target_has_the_identity_of_the_directory_that_its_name_reaches(self):
        """F-B57-02: no ".." in a local target, as in a remote one, and no identity behind a missing name."""
        with tempfile.TemporaryDirectory() as root:
            root = Path(root).resolve()
            (root / "decoy").mkdir()
            (root / "good").symlink_to("decoy")
            (root / "bad").symlink_to("missing/../decoy")
            decoy = (root / "decoy").stat()
            named = lambda path: {"target_id": new_id(), "class": "local", "policy": "single", "locator": {"path": str(path)}}
            for path in ("bad/../decoy", "good/..", "decoy/../decoy"):
                with self.subTest(path):
                    with self.assertRaises(UpmsError) as refused:
                        backup._check_target(named(f"{root}/{path}"))
                    self.assertEqual(refused.exception.to_dict(), {"error": "plan_invalid", "reason": "locator"})
            self.assertEqual(backup._check_target(named(f"{root}/a..b/"))["locator"], {"path": f"{root}/a..b"})
            inode = ("inode", decoy.st_dev, decoy.st_ino)
            for path, place in (("good", inode), ("decoy", inode), ("bad", ("dir", str(root / "decoy"))),
                                ("gone", ("dir", str(root / "gone")))):
                with self.subTest(path):
                    self.assertEqual(backup.physical_place(named(root / path), None), place)

    def test_p54v_the_target_that_opens_is_the_one_that_was_compared(self):
        """F-B57-02: the name leads elsewhere after the places of all targets were compared."""
        with tempfile.TemporaryDirectory() as root:
            root = Path(root).resolve()
            for name in ("first", "second"):
                (root / name).mkdir()
            (root / "link").symlink_to("first")
            target = backup._check_target({"target_id": new_id(), "class": "local", "policy": "single",
                                           "locator": {"path": str(root / "link")}})
            identity, retarget = target["target_id"], []

            def history(_):
                places = {identity: {backup.physical_place(target, None)}}
                for to in retarget:
                    (root / "link").unlink()
                    (root / "link").symlink_to(to)
                return places, {identity: {backup._binding(target)}}

            writer = Mock(instance="fixture", transfer=None, rclone="unused", hook=None, _history=history,
                          copies=lambda: [])
            for to, reason in ((None, None), ("second", "target_unavailable"), ("missing/../second", "target_unavailable")):
                retarget[:] = [to] if to else []
                with self.subTest(to):
                    self.assertEqual(backup.Writer._preflight(writer, {"targets": [target]}, [target], None)[0][2], reason)

    def test_p54v_only_the_postmaster_of_the_reached_directory_is_stopped(self):
        """F-B57-02: its two paths must reach the work directory. What does not resolve is a hold and brings no signal."""
        with tempfile.TemporaryDirectory() as root:
            root = Path(root).resolve()
            pg = root / "pg"
            for folder in (pg, root / "other"):
                folder.mkdir()
            (root / "good").symlink_to("pg")
            (root / "bad").symlink_to("missing/../pg")
            for named, recorded, outcome in (("bad", "pg", "hold"), ("pg", "bad", "hold"), ("pg", "other", "hold"),
                                             ("other", "pg", "left"), ("other", "bad", "left"), ("good", "good", "stopped")):
                with (self.subTest(named=named, recorded=recorded), subprocess.Popen(
                        ["/fixture/postgres", "-c", "echo ready; read line", "-D", str(root / named)], executable="/bin/sh",
                        stdin=subprocess.PIPE, stdout=subprocess.PIPE) as process):
                    try:
                        self.assertEqual(process.stdout.readline(), b"ready\n")
                        (pg / "postmaster.pid").write_text(f"{process.pid}\n{root / recorded}\n")
                        with backup_work.directory(pg) as fd:
                            mount = backup_work._mount(fd)
                        try:
                            restore_command._stop_work_cluster(pg, mount)
                            found = "left" if process.poll() is None else "stopped"
                        except backup_work.Unproved:
                            found = "hold"
                            self.assertIsNone(process.poll())
                        self.assertEqual(found, outcome)
                    finally:
                        process.communicate(timeout=5)

    def test_p54s_a_dangling_link_that_reads_like_the_present_directory_is_no_proof(self):
        """F-B48-03: 'absent/..' leads nowhere, though its text comes out at the live directory."""
        with tempfile.TemporaryDirectory() as root:
            data, former = Path(root).resolve() / "data", Path(root).resolve() / "former"
            data.mkdir()
            former.symlink_to(Path(root).resolve() / "absent" / ".." / "data")
            self.assertFalse(former.exists())
            with self.assertRaisesRegex(backup_work.Unproved, "First check the target"):
                backup_work._former_work(former, data)
            self.assertTrue(former.is_symlink())

    def test_r3_invalid_resolved_parent_diagnostic_names_the_path(self):
        with tempfile.TemporaryDirectory() as root:
            parent = Path(root).resolve() / "parent with space"
            parent.mkdir()
            alias = Path(root) / "alias"
            alias.symlink_to(parent)
            with self.assertRaises(config.ConfigError) as error:
                test_daemon.make_config(str(alias), new_id())
            self.assertIn(str(parent / "data"), str(error.exception))

    def test_producer_waits_for_sweep_and_obeys_its_deadline(self):
        with tempfile.TemporaryDirectory() as root, ThreadPoolExecutor(max_workers=1) as pool:
            data = Path(root).resolve() / "data"
            data.mkdir(mode=0o700)
            attempted = threading.Event()

            def produce():
                attempted.set()
                with backup_work.producer(data):
                    return True

            with backup_work.exclusive(data):
                job = pool.submit(produce)
                self.assertTrue(attempted.wait(2))
                with self.assertRaises(TimeoutError):
                    job.result(0.1)
            self.assertTrue(job.result(2))
            with patch.object(backup_work, "_WAIT", 0.15), backup_work.exclusive(data):
                started = time.monotonic()
                with self.assertRaises(UpmsError) as refused:
                    produce()
                self.assertEqual(refused.exception.fields["detail"], "backup_work_purge")
                self.assertGreaterEqual(time.monotonic() - started, 0.14)

    def test_configured_ancestor_symlink_does_not_follow_work_members(self):
        with tempfile.TemporaryDirectory() as root:
            cfg = self.configuration(root)
            actual = Path(root) / "actual"
            actual.mkdir()
            link = Path(root) / "alias"
            link.symlink_to(actual, target_is_directory=True)
            (actual / "data").mkdir(mode=0o700)
            target = actual / "target"
            target.mkdir()
            (target / "name").write_bytes(b"synthetic bytes")
            cfg = config.parse(config.render(tenant=cfg.tenant, data_dir=str(link / "data"),
                                              socket=cfg.socket, pg_socket_dir=cfg.pg_socket_dir,
                                              pg_bin=cfg.pg_bin, owner_dir=cfg.owner_dir,
                                              service_dir=cfg.service_dir))
            with restore_command._restore_work(cfg, False):
                self.assertEqual(backup.LocalTarget(new_id(), str(link / "target")).head("name", 20),
                                 b"synthetic bytes")
            (target / "link").symlink_to(target / "name")
            with self.assertRaises(UpmsError):
                backup.LocalTarget(new_id(), str(link / "target")).head("link", 20)

    def test_restore_stage_reaps_dead_pid(self):
        with tempfile.TemporaryDirectory() as root:
            cfg = self.configuration(root)
            Path(cfg.data_dir).mkdir(mode=0o700)
            staged = restore_command._published_name(cfg, new_id())
            staged.mkdir(mode=0o700)
            backup_work.mark_directory(staged, "restore_stage")
            (staged / "pg").mkdir()
            with subprocess.Popen([sys.executable, "-c", "pass"]) as dead:
                dead.wait()
            (staged / "pg" / "postmaster.pid").write_text(f"{dead.pid}\n{staged / 'pg'}\n")
            with restore_command._restore_work(cfg, False):
                self.assertFalse(staged.exists())

    def test_restore_stage_accepts_a_legacy_mark_after_device_change(self):
        with tempfile.TemporaryDirectory() as root:
            cfg = self.configuration(root)
            Path(cfg.data_dir).mkdir(mode=0o700)
            staged = restore_command._published_name(cfg, new_id())
            staged.mkdir(mode=0o700)
            info = staged.stat()
            os.setxattr(staged, backup_work._MARK, f"restore_stage:{info.st_dev + 1}:{info.st_ino}".encode())
            (staged / "pg").mkdir()
            with restore_command._restore_work(cfg, False):
                self.assertFalse(staged.exists())

    def test_restore_stage_reaps_pid_reused_by_other_process(self):
        with tempfile.TemporaryDirectory() as root:
            cfg = self.configuration(root)
            Path(cfg.data_dir).mkdir(mode=0o700)
            staged = restore_command._published_name(cfg, new_id())
            staged.mkdir(mode=0o700)
            backup_work.mark_directory(staged, "restore_stage")
            (staged / "pg").mkdir()
            with subprocess.Popen([sys.executable, "-c", "import sys; sys.stdin.read()"],
                                  stdin=subprocess.PIPE) as other:
                try:
                    (staged / "pg" / "postmaster.pid").write_text(f"{other.pid}\n{staged / 'pg'}\n")
                    with restore_command._restore_work(cfg, False):
                        self.assertFalse(staged.exists())
                    self.assertIsNone(other.poll())
                finally:
                    other.communicate(timeout=5)

    def test_spool_retries_after_a_writer_is_killed_before_the_mark(self):
        with tempfile.TemporaryDirectory() as root:
            root = Path(root).resolve()
            directory = root / "spool"
            directory.mkdir(mode=0o700)
            source = root / "synthetic-wal"
            source.write_bytes(b"fixture WAL bytes")
            name = "000000010000000000000001"
            child = subprocess.run([sys.executable, "-c",
                                    "import os, signal, sys; from upms import replica_backup as r;"
                                    "r.os.fdopen = lambda *args: os.kill(os.getpid(), signal.SIGKILL);"
                                    "r.spool(*sys.argv[1:])", str(source), name, str(directory)])
            self.assertEqual(child.returncode, -signal.SIGKILL)
            staged = directory / (replica_backup.SPOOL_STAGE + name)
            self.assertTrue(staged.is_file())
            replica_backup.spool(source, name, directory)
            self.assertEqual((directory / name).read_bytes(), source.read_bytes())
            self.assertFalse(staged.exists())

    def test_sibling_builder_killed_before_mark_leaves_no_restore_block(self):
        with tempfile.TemporaryDirectory() as root:
            cfg = self.configuration(root)
            Path(cfg.data_dir).mkdir(mode=0o700)
            stage = restore_command._published_name(cfg, new_id())
            child = subprocess.run([sys.executable, "-c",
                                    "import os, signal, sys; from pathlib import Path;"
                                    "from types import SimpleNamespace as NS;"
                                    "from upms import backup_work as w, restore_command as r;"
                                    "w.mark_directory = lambda *args: os.kill(os.getpid(), signal.SIGKILL);"
                                    "r._scratch(sys.argv[1], sys.argv[2], NS(tenant=sys.argv[3]))",
                                    str(stage), root, cfg.tenant])
            self.assertEqual(child.returncode, -signal.SIGKILL)
            self.assertTrue(list(stage.parent.glob(stage.name + "*")))
            with restore_command._restore_work(cfg, False):
                self.assertFalse(list(stage.parent.glob(stage.name + "*")))

    @unittest.skipUnless(test_daemon.UNIX and test_daemon.PG_BIN, "needs disposable PostgreSQL with Unix sockets")
    def test_real_killed_and_promoted_clusters_are_reclaimed(self):
        with tempfile.TemporaryDirectory(prefix="p45-") as root:
            cfg = self.configuration(root)
            Path(cfg.data_dir).mkdir(mode=0o700)
            for promote in (False, True):
                with self.subTest(promote=promote):
                    identity = new_id()
                    stage = restore_command._published_name(cfg, identity)
                    stage.mkdir(mode=0o700)
                    backup_work.mark_directory(stage, "restore_stage")
                    pg = (stage / "pg").resolve()
                    bin_dir = Path(cfg.pg_bin)
                    subprocess.run([bin_dir / "initdb", "-D", pg, "-A", "trust", "--locale=C"],
                                   check=True, capture_output=True)
                    if promote:
                        (pg / "standby.signal").touch()
                        (pg / "postgresql.auto.conf").write_text("restore_command='false'\n")
                    socket_dir = str(Path(root) / f"s{int(promote)}")
                    Path(socket_dir).mkdir(exist_ok=True)
                    with subprocess.Popen([bin_dir / "postgres", "-D", pg, "-k", socket_dir,
                                           "-c", "listen_addresses="],
                                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as server:
                        try:
                            deadline = time.monotonic() + 20
                            while True:
                                ready = subprocess.run([bin_dir / "pg_isready", "-h", socket_dir],
                                                       capture_output=True).returncode == 0
                                if ready:
                                    break
                                self.assertIsNone(server.poll())
                                self.assertLess(time.monotonic(), deadline)
                                time.sleep(0.1)
                            if promote:
                                subprocess.run([bin_dir / "pg_ctl", "promote", "-D", pg, "-w"],
                                               check=True, capture_output=True, timeout=25)
                                self.assertTrue((pg / "pg_wal" / "00000002.history").is_file())
                                server.send_signal(signal.SIGINT)
                            else:
                                server.kill()
                            server.wait(10)
                        finally:
                            if server.poll() is None:
                                server.kill()
                                server.wait(10)
                    if promote:
                        # Archived old data directories include replica publications and promoted WAL.
                        (stage / "replica-backup").mkdir()
                        (Path(cfg.data_dir) / ".restore-retired").write_text("archived:" + identity)
                    else:
                        self.assertTrue((pg / "postmaster.pid").exists())
                    with restore_command._restore_work(cfg, False):
                        self.assertFalse(stage.exists())
                        self.assertFalse((Path(cfg.data_dir) / ".restore-retired").exists())
