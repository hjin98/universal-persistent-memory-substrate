"""Increment 16a restore trajectories. Case names describe the branch exercised."""
from __future__ import annotations

import json
from contextlib import contextmanager, nullcontext
from datetime import datetime, timezone
import getpass
import os
from pathlib import Path
import re
import selectors
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
from time import monotonic
import unittest
from unittest.mock import Mock, patch
from dataclasses import replace

import psycopg
import upms

from upms import archive, backup, bootstrap, config, credentials, daemon, delivery, disable_marker
from upms import authz, deletion, physical_restore, recovery_log, refsize, restore, restore_command, upgrade_custody
from upms.cli import init
from upms.client import Client
from upms.errors import UpmsError, restore_diagnostic
from upms.ids import new_id

from .test_daemon import PG_BIN, UNIX, make_config
from .test_replica import ReplicaDeletionFixture, Service


SOURCE = str(Path(upms.__file__).resolve().parents[1])


class RestoreLogic(unittest.TestCase):
    def test_BK3_v_viii_head_selection_checks_length_and_local_provenance(self):
        key = b"K" * 32
        with tempfile.TemporaryDirectory() as root:
            copy = recovery_log.FileLogCopy(os.path.join(root, "log"))
            log = recovery_log.RecoveryLog(key, copy, None)
            from .test_recovery_log import op

            log.append(op())
            early = copy.raw()
            log.append(op())
            latest = copy.raw()
        candidate, basis = restore.select_head(key, archive_log=early, surviving=early, in_place=True,
                                               replica_log=latest)
        self.assertFalse(candidate.proven)
        self.assertEqual(candidate.heads, {"archive": 1, "surviving": 1, "replica": 2})
        self.assertTrue(basis["eligible"])
        self.assertEqual(len(candidate.frames), 2)
        copy_only, _ = restore.select_head(key, archive_log=early, surviving=latest, in_place=False)
        self.assertFalse(copy_only.proven)
        live, _ = restore.select_head(key, archive_log=early, surviving=latest, in_place=True, replica_log=early)
        self.assertTrue(live.proven)
        replica_behind, basis = restore.select_head(key, archive_log=latest, replica_log=early)
        self.assertFalse(replica_behind.proven)
        self.assertFalse(basis["eligible"])
        self.assertEqual(len(replica_behind.frames), 2)

    def test_T13d_physical_metadata_rejects_bad_names_identity_and_naive_time(self):
        identity = new_id()
        item = {"id": identity, "cut": 1, "cut_at": "2026-11-20T00:00:00+00:00", "lsn": "0/A",
                "wal": ["000000010000000000000001"], "due": "2026-11-27T00:00:00+00:00"}
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "cut"
            path.write_text(json.dumps(item))
            self.assertEqual(physical_restore._read_cut(path, identity), item)
            staged_before_cut = item | {"due": "2026-11-26T23:59:58+00:00"}
            path.write_text(json.dumps(staged_before_cut))
            self.assertEqual(physical_restore._read_cut(path, identity), staged_before_cut)
            with_marker = item | {"wal_end": "0/40"}
            path.write_text(json.dumps(with_marker))
            self.assertEqual(physical_restore._read_cut(path, identity), with_marker)
            path.write_text(json.dumps(with_marker | {"wal_end": item["lsn"]}))
            with self.assertRaises(UpmsError):
                physical_restore._read_cut(path, identity)
            for field, invalid in (("wal", ["../other"]), ("id", new_id()), ("cut_at", "2026-11-20T00:00:00"),
                                   ("due", "2026-11-27T00:00:01+00:00")):
                with self.subTest(field=field):
                    path.write_text(json.dumps(item | {field: invalid}))
                    with self.assertRaises(UpmsError):
                        physical_restore._read_cut(path, identity)


    def test_restore_command_prints_failed_step_and_copy_without_raw_details(self):
        from contextlib import redirect_stderr
        from io import StringIO

        cfg = object()
        args = ["--fault-class", "corruption", "--from", "fixture"]
        injected = psycopg.errors.InsufficientPrivilege("fixture private SQL")
        cases = [
            (injected, "upms: restore_incomplete step=replay reason=backup_inventory sqlstate=42501"),
            (restore.DamagedLog("fixture private log", copy="archive"),
             "upms: recovery_log_unavailable copy=archive reason=invalid_chain"),
            (recovery_log.CopyUnavailable("fixture private endpoint"),
             "upms: recovery_log_unavailable copy=offsite reason=unreachable"),
        ]

        def fail(*_):
            with restore_command.checked("replay", "backup_inventory"):
                raise error

        for error, expected in cases:
            stderr = StringIO()
            with (self.subTest(expected=expected), patch.object(physical_restore, "run", fail),
                  patch.object(restore_command, "_restore_work", return_value=tempfile.TemporaryDirectory()),
                  redirect_stderr(stderr)):
                self.assertEqual(restore_command.main(cfg, args), 1)
            self.assertEqual(stderr.getvalue().strip(), expected)
        untrusted = UpmsError("recovery_log_unavailable", copy="fixture private endpoint", reason="unreachable")
        self.assertEqual(restore_diagnostic(untrusted), "recovery_log_unavailable")

    def test_BK5_restore_start_sweeps_staging_and_keeps_retired_custody(self):
        with tempfile.TemporaryDirectory() as root:
            cfg = make_config(root, "fixture")
            data = Path(cfg.data_dir)
            data.mkdir()
            stale = restore_command._published_name(cfg, new_id())
            (stale / "pg").mkdir(parents=True)
            retired_id = new_id()
            retired = restore_command._published_name(cfg, retired_id)
            retired.mkdir()
            (data / ".restore-retired").write_text("retain:" + retired_id)
            custody = restore_command.restore_custody(data)
            self.assertCountEqual([row["kind"] for row in custody], ["retained_instance", "restore_staging"])
            with (patch.object(daemon, "pg_running", side_effect=[True, False]) as running,
                  patch.object(daemon, "pg_stop") as stop):
                with restore_command._restore_work(cfg, False):
                    self.assertFalse(stale.exists())
                    self.assertTrue(retired.is_dir())
                self.assertEqual(running.call_count, 2)
                stop.assert_called_once()
                self.assertEqual(stop.call_args.args[0].data_dir, str(stale))
            self.assertEqual(restore_command.restore_custody(data),
                             [{"kind": "retained_instance", "state": "unknown_custody"}])

    def test_ordinary_restore_refuses_a_pending_upgrade_before_sweeping(self):
        with tempfile.TemporaryDirectory() as root:
            cfg = make_config(root, "fixture")
            data = Path(cfg.data_dir)
            data.mkdir()
            for name in (daemon.LAUNCH_RECORD, daemon.LAUNCH_RECORD + ".tmp"):
                with self.subTest(record=name), patch.object(restore_command, "sweep_staging") as sweep:
                    record = data / name
                    record.write_text("pending")
                    try:
                        with self.assertRaises(UpmsError) as refused, restore_command._restore_work(cfg, False):
                            self.fail("ordinary replacement must not start")
                        self.assertEqual(refused.exception.code, "schema_unsupported")
                        self.assertEqual(refused.exception.fields["reason"], "maintenance")
                        sweep.assert_not_called()
                        self.assertEqual(record.read_text(), "pending")
                    finally:
                        record.unlink()

    def test_archive_test_restore_checks_maintenance_before_any_test_root_or_sweep(self):
        with tempfile.TemporaryDirectory() as root:
            cfg = make_config(root, "fixture")
            data = Path(cfg.data_dir)
            data.mkdir()
            test_root = restore_command._test_root(data)
            journal = data / daemon.LAUNCH_RECORD
            custody = Path(upgrade_custody.path(cfg))
            records = journal, journal.with_name(journal.name + ".tmp"), custody, custody.with_name(custody.name + ".tmp")
            for record in records:
                with self.subTest(record=record.name):
                    record.write_text("pending")
                    with (self.assertRaises(UpmsError) as held,
                          restore_command._restore_work(cfg, True)):
                        self.fail("test restore started with pending maintenance")
                    self.assertEqual(held.exception.fields["reason"], "maintenance")
                    self.assertFalse(test_root.exists())
                    self.assertEqual(record.read_text(), "pending")
                    record.unlink()
            test_root.mkdir(mode=0o700)
            abandoned = test_root / "job-abandoned"
            abandoned.mkdir()
            journal.write_text("pending")
            with self.assertRaises(UpmsError), restore_command._restore_work(cfg, True):
                self.fail("test restore swept before admission")
            self.assertTrue(abandoned.exists())
            journal.unlink()
            sweep_test_jobs = restore_command._sweep_test_jobs

            def sweep_with_cutover(*args):
                with self.assertRaises(UpmsError) as busy, daemon.runtime_lock(cfg, suffix=".cutover"):
                    self.fail("test restore released cutover before its pre-run sweep")
                self.assertEqual(busy.exception.fields["reason"], "instance_running")
                return sweep_test_jobs(*args)

            with (patch.object(restore_command, "sweep_staging") as sweep,
                  patch.object(restore_command, "_sweep_test_jobs", side_effect=sweep_with_cutover),
                  patch.object(daemon, "pg_running", return_value=False),
                  restore_command._restore_work(cfg, True) as work):
                self.assertTrue(Path(work).is_dir())
                self.assertFalse(abandoned.exists())
                with daemon.runtime_lock(cfg, suffix=".cutover"):
                    self.assertTrue(Path(work).is_dir())
            self.assertFalse(Path(work).exists())
            sweep.assert_not_called()

    def test_direct_restore_job_refuses_maintenance_before_scratch_setup(self):
        from contextlib import redirect_stderr
        from io import StringIO

        with tempfile.TemporaryDirectory() as root:
            cfg = make_config(root, "fixture")
            data = Path(cfg.data_dir)
            data.mkdir()
            record = data / daemon.LAUNCH_RECORD
            record.write_text("pending")
            stderr = StringIO()
            with (patch.object(daemon.config, "load", return_value=cfg),
                  patch.object(daemon, "disable_dumps"),
                  patch.object(restore_command, "_run_archive", return_value={"ok": True}) as load,
                  patch.object(restore_command, "_sweep_test_jobs") as sweep,
                  redirect_stderr(stderr)):
                self.assertEqual(daemon.main(["--config", "fixture", "--restore-job",
                                             "--test", "--archive", "fixture", "--kit", "fixture"]), 1)
                self.assertIn("maintenance", stderr.getvalue())
                self.assertFalse(restore_command._test_root(data).exists())
                sweep.assert_not_called()
                load.assert_not_called()

    @unittest.skipUnless(hasattr(os, "fork"), "requires a forked fixture restore")
    def test_killed_test_restore_retains_job_until_next_admitted_sweep(self):
        with tempfile.TemporaryDirectory() as root:
            cfg = make_config(root, "fixture")
            data = Path(cfg.data_dir)
            data.mkdir()
            pid = os.fork()
            if pid == 0:
                try:
                    with restore_command._restore_work(cfg, True):
                        os.kill(os.getpid(), signal.SIGKILL)
                finally:
                    os._exit(2)
            _, result = os.waitpid(pid, 0)
            self.assertEqual(os.waitstatus_to_exitcode(result), -signal.SIGKILL)
            test_root = restore_command._test_root(data)
            job, = test_root.glob("job-*")
            record = data / daemon.LAUNCH_RECORD
            record.write_text("pending")
            with self.assertRaises(UpmsError) as held, restore_command._restore_work(cfg, True):
                self.fail("restart bypassed maintenance")
            self.assertEqual(held.exception.fields["reason"], "maintenance")
            self.assertTrue(job.is_dir())
            record.unlink()
            with restore_command._restore_work(cfg, True) as work:
                self.assertFalse(job.exists())
                self.assertTrue(Path(work).is_dir())
            self.assertEqual(list(test_root.glob("job-*")), [])

    def test_second_test_restore_refuses_busy_and_releases_cutover(self):
        with tempfile.TemporaryDirectory() as root:
            cfg = make_config(root, "fixture")
            Path(cfg.data_dir).mkdir()
            result = []
            finished = threading.Event()

            def second_restore():
                try:
                    with restore_command._restore_work(cfg, True):
                        result.append("entered")
                except UpmsError as error:
                    result.append(error.fields.get("reason"))
                finally:
                    finished.set()

            with restore_command._restore_work(cfg, True) as job:
                second = threading.Thread(target=second_restore)
                second.start()
                try:
                    self.assertTrue(finished.wait(3), "second test restore waited in the cutover window")
                    self.assertEqual(result, ["test_restore_running"])
                    with daemon.runtime_lock(cfg, suffix=".cutover"):
                        self.assertTrue(Path(job).is_dir())
                finally:
                    self.addCleanup(second.join, 5)

    def test_ordinary_exchange_refuses_a_source_version_stage(self):
        with tempfile.TemporaryDirectory() as root:
            cfg = make_config(root, "fixture")
            data = Path(cfg.data_dir)
            data.mkdir()
            identity = new_id()
            stage = restore_command._scratch(str(restore_command._published_name(cfg, identity)), root, cfg)
            marker = Path(stage.data_dir, restore.SOURCE_STAGE_MARKER)
            marker.write_text(new_id())
            with self.assertRaises(UpmsError) as refused:
                restore_command._publish(stage, cfg, True, identity)
            self.assertEqual(refused.exception.fields["reason"], "maintenance")
            self.assertTrue(marker.is_file())
            self.assertFalse((data / ".restore-retired").exists())

    def test_BK11g_scratch_sweep_waits_for_lock_and_verifies_removal(self):
        with tempfile.TemporaryDirectory() as directory:
            cfg = make_config(directory, "fixture")
            root = restore_command._test_root(Path(cfg.data_dir))
            held = [{"kind": "test_restore", "state": "unknown_custody"}]
            with restore_command._test_work(cfg) as work:
                self.assertEqual(restore_command.restore_custody(cfg.data_dir), held)
                restore_command.sweep_test_jobs(cfg)
                self.assertTrue(Path(work).is_dir())
            self.assertEqual(restore_command.restore_custody(cfg.data_dir), [])
            self.assertEqual(list(root.iterdir()), [root / "lock"])

            abandoned = root / "job-abandoned"
            abandoned.mkdir()
            with patch.object(restore_command.shutil, "rmtree"):
                with self.assertRaises(UpmsError) as error:
                    restore_command.sweep_test_jobs(cfg)
            self.assertEqual(error.exception.fields["reason"], "restore_staging_cleanup")
            self.assertEqual(restore_command.restore_custody(cfg.data_dir), held)
            restore_command.sweep_test_jobs(cfg)
            self.assertFalse(abandoned.exists())
            self.assertEqual(restore_command.restore_custody(cfg.data_dir), [])

    def test_physical_start_diagnostic_reports_recovery_check_without_log_text(self):
        from types import SimpleNamespace

        with tempfile.TemporaryDirectory() as root:
            cfg = SimpleNamespace(data_dir=root)
            log = Path(root) / "pg.log"
            cases = {
                "FATAL: recovery ended before configured recovery target was reached": "recovery_target_not_reached",
                'ERROR: could not open file "fixture/000000010000000000000001": No such file or directory':
                    "wal_segment_missing",
                "FATAL: requested timeline 18 is not a child of this server's history": "timeline_mismatch",
                "LOG: database system is shut down": "server_not_running",
                "LOG: database system is ready to accept read-only connections": "read_only_after_recovery",
                "STATEMENT: FATAL: recovery ended before configured recovery target was reached": "pg_start",
            }
            for line, reason in cases.items():
                with self.subTest(reason=reason):
                    log.write_text(line + "\nDETAIL: fixture private details\n")
                    self.assertEqual(restore_command._pg_start_check(cfg), reason)
            log.write_text("FATAL: recovery ended before configured recovery target was reached\n"
                           "LOG: database system is ready to accept connections\n")
            self.assertEqual(restore_command._pg_start_check(cfg), "pg_start")

    def test_physical_connection_failure_is_classified_separately_from_migration(self):
        from types import SimpleNamespace

        with tempfile.TemporaryDirectory() as root:
            stage = SimpleNamespace(data_dir=root, pg_data=root)
            (Path(root) / "pg.log").write_text(
                "FATAL: recovery ended before configured recovery target was reached\n")
            with (patch.object(psycopg, "connect", side_effect=psycopg.OperationalError("fixture private endpoint")),
                  self.assertRaises(UpmsError) as connection):
                physical_restore._connect_recovered(stage, "fixture")
            self.assertEqual(restore_diagnostic(connection.exception),
                             "restore_incomplete step=load reason=connection_refused "
                             "recovery=recovery_target_not_reached")

            (Path(root) / "pg.log").unlink()
            with (patch.object(psycopg, "connect", side_effect=psycopg.OperationalError("fixture private endpoint")),
                  self.assertRaises(UpmsError) as stopped):
                physical_restore._connect_recovered(stage, "fixture")
            self.assertEqual(restore_diagnostic(stopped.exception),
                             "restore_incomplete step=load reason=connection_refused recovery=server_not_running")

            conn = Mock()
            with patch.object(physical_restore.migrate, "migrate_connection") as migrate_connection:
                for state in ((True, True), (False, True)):
                    conn.execute.return_value.fetchone.return_value = state
                    with self.assertRaises(UpmsError) as read_only:
                        physical_restore._migrate_recovered(stage, conn)
                    self.assertEqual(restore_diagnostic(read_only.exception),
                                     "restore_incomplete step=load reason=read_only_after_recovery")
                    migrate_connection.assert_not_called()

                conn.execute.return_value.fetchone.return_value = (False, False)
                migrate_connection.side_effect = ValueError("fixture private migration detail")
                with self.assertRaises(UpmsError) as migration:
                    physical_restore._migrate_recovered(stage, conn)
                self.assertEqual(restore_diagnostic(migration.exception),
                                 "restore_incomplete step=load reason=migration_error")
                migrate_connection.assert_called_once_with(conn)

    def test_new_physical_cut_stops_before_the_archived_boundary_record(self):
        from types import SimpleNamespace

        with tempfile.TemporaryDirectory() as root:
            stage = SimpleNamespace(pg_data=root)
            for descriptor, inclusive in (({"lsn": "0/A"}, "on"), ({"lsn": "0/A", "wal_end": "0/40"}, "off")):
                with self.subTest(inclusive=inclusive):
                    options = physical_restore._physical_options(stage, descriptor, Path(root) / "wal", 1)
                    settings = (Path(root) / "postgresql.auto.conf").read_text()
                    self.assertIn("recovery_target_lsn = '0/A'", settings)
                    self.assertIn(f"recovery_target_inclusive = '{inclusive}'", settings)
                    self.assertIn("recovery_target_action = 'promote'", settings)
                    self.assertIn("-c hot_standby=off", options)
                    self.assertTrue((Path(root) / "recovery.signal").is_file())

    def test_physical_cut_waits_for_replay_before_opening_migration_connection(self):
        from types import SimpleNamespace

        class AtMigration(Exception):
            pass

        stage = SimpleNamespace(pg_bin="/fixture")
        admin = "fixture"
        phases = [subprocess.CompletedProcess([], 2, b""),
                  subprocess.CompletedProcess([], 0, b"t\n"),
                  subprocess.CompletedProcess([], 0, b"f\n")]
        with (patch.object(restore_command, "cluster", return_value=nullcontext(admin)),
              patch.object(daemon, "pg_running", return_value=True),
              patch.object(restore_command.subprocess, "run", side_effect=phases) as probe,
              patch.object(restore_command.time, "sleep"),
              patch.object(physical_restore, "_connect_recovered") as open_for_migration,
              patch.object(physical_restore, "_migrate_recovered", side_effect=AtMigration) as migrate):
            connection = object()

            def connect_after_replay(cfg, dsn):
                self.assertIs(cfg, stage)
                self.assertEqual(dsn, admin)
                self.assertEqual(probe.call_count, 3, "migration connected before confirmed WAL replay")
                return nullcontext(connection)

            open_for_migration.side_effect = connect_after_replay
            with self.assertRaises(AtMigration):
                physical_restore._finish(stage, None, None, None, None, None, {"cut": 1}, None, "", None)
            migrate.assert_called_once_with(stage, connection)
            for call in probe.call_args_list:
                self.assertEqual(call.args[0][-1], "SELECT pg_catalog.pg_is_in_recovery()")
                self.assertEqual(call.kwargs["stderr"], subprocess.DEVNULL)
                self.assertLessEqual(call.kwargs["timeout"], 2)

    def test_physical_replay_timeout_reports_the_paused_target(self):
        from types import SimpleNamespace

        with tempfile.TemporaryDirectory() as root:
            stage = SimpleNamespace(pg_bin="/fixture", data_dir=root)
            (Path(root) / "pg.log").write_text(
                "LOG: recovery has paused\nLOG: database system is ready to accept read-only connections\n")
            elapsed = 0.0

            def advance(delay):
                nonlocal elapsed
                elapsed += delay

            reading = subprocess.CompletedProcess([], 0, b"t\n")
            with (patch.object(daemon, "pg_running", return_value=True),
                  patch.object(restore_command.subprocess, "run", return_value=reading) as probe,
                  patch.object(restore_command.time, "monotonic", side_effect=lambda: elapsed),
                  patch.object(restore_command.time, "sleep", side_effect=advance),
                  self.assertRaises(UpmsError) as deadline):
                restore_command.wait_for_recovery(stage, "fixture", timeout=0.5)
            self.assertEqual(elapsed, 0.5)
            self.assertEqual(probe.call_count, 2)
            self.assertEqual(restore_diagnostic(deadline.exception),
                             "restore_incomplete step=load reason=recovery_wait_timeout recovery=recovery_target_paused")

    def test_physical_replay_exits_early_and_classifies_the_startup_failure(self):
        from types import SimpleNamespace

        with tempfile.TemporaryDirectory() as root:
            stage = SimpleNamespace(pg_bin="/fixture", data_dir=root)
            (Path(root) / "pg.log").write_text(
                "FATAL: recovery target timeline 18 does not exist\nDETAIL: fixture private details\n")
            refused = subprocess.CompletedProcess([], 2, b"")
            with (patch.object(daemon, "pg_running", side_effect=[True, False]) as running,
                  patch.object(restore_command.subprocess, "run", return_value=refused) as probe,
                  patch.object(restore_command.time, "sleep") as pause,
                  self.assertRaises(UpmsError) as stopped):
                restore_command.wait_for_recovery(stage, "fixture")
            self.assertEqual(running.call_count, 2)
            probe.assert_called_once()
            pause.assert_called_once()
            self.assertEqual(restore_diagnostic(stopped.exception),
                             "restore_incomplete step=load reason=server_not_running recovery=timeline_mismatch")

    def test_physical_base_verifier_reports_file_set_check_without_paths(self):
        from types import SimpleNamespace

        cfg = SimpleNamespace(pg_bin="/fixture")
        failure = subprocess.CompletedProcess(
            [], 1, stderr=b'"fixture private file" is present on disk but not in the manifest')
        with patch.object(subprocess, "run", return_value=failure), self.assertRaises(UpmsError) as failed:
            restore_command.pg(cfg, "pg_verifybackup", "--no-parse-wal", "/fixture/private/path")
        self.assertEqual(restore_diagnostic(failed.exception), "restore_incomplete step=load reason=pg_verify_file_set")

    def test_restored_replica_distinguishes_the_log_endpoint_from_the_standby(self):
        from types import SimpleNamespace
        from upms.replica import Core

        replica = Core(None, None, None)
        replica.active = replica.startup_replay = replica.startup_pending = True
        # A logic test without a database: the per-operation serving check (F-S16CM2-06, F-S16CM3-01,
        # covered by test_serving_exclusion_db) is stubbed and must run.
        serving = Mock()
        self.addCleanup(lambda: self.assertTrue(serving.called))
        server = daemon.Daemon(SimpleNamespace(restored=True, restore_pending=None, replica=replica,
                                              core_conninfo="fixture", cfg=SimpleNamespace(data_dir="/fixture"),
                                              require_serving=serving, fenced=threading.Event()))
        server._configured = True
        conn = daemon.Connection(server, None, transmitter_name="cli")
        frame = {"id": 1, "op": "delete_confirm"}
        self.assertEqual(conn.handle(frame), {"id": 1, "error": "recovery_log_unavailable", "pending": True,
                                              "copy": "offsite", "reason": "not_configured"})
        replica.log_copy = object()
        self.assertEqual(conn.handle(frame), {"id": 1, "error": "recovery_log_unavailable", "pending": True,
                                              "copy": "offsite", "reason": "unreachable"})
        replica.startup_pending = False
        self.assertEqual(conn.handle(frame), {"id": 1, "error": "replica_unavailable",
                                              "reason": "replacement_standby_required"})


class ProcessFixture:
    """The process is started once per phase. Readiness comes from upmsd's own notification."""

    def child_env(self):
        # The fixture site also runs the S-9 write tap when armed.
        path = os.pathsep.join((os.environ["UPMS_FIXTURE_SITE"], SOURCE))
        return {**os.environ, "PYTHONPATH": path, "UPMS_TEST_SIZER": "stand-in", "PYTHONDONTWRITEBYTECODE": "1"}

    def start(self):
        self.proc = subprocess.Popen([sys.executable, "-m", "upms.daemon", "--config", str(self.path)],
                                     stderr=subprocess.PIPE, env=self.child_env(), bufsize=0, start_new_session=True)
        self.await_line(self.proc, (b"upmsd: serving", b"upmsd: restore_waiting"))

    @staticmethod
    def safe_diagnostic(line):
        if re.fullmatch(rb"upmsd: (?:startup_refused code|(?:internal_error|startup_error) kind)=[A-Za-z_]+"
                        rb"(?: (?:step|reason|copy)=[a-z_]+| site=[A-Za-z_.]+:[0-9]+)*\n", line):
            return line.decode("ascii").strip()
        return None

    def await_line(self, process, expected):
        deadline = monotonic() + 30
        diagnostic = None
        with selectors.DefaultSelector() as ready:
            ready.register(process.stderr, selectors.EVENT_READ)
            while (remaining := deadline - monotonic()) > 0 and ready.select(remaining):
                line = process.stderr.readline()
                if any(value in line for value in expected):
                    return line
                if not line:
                    break
                diagnostic = self.safe_diagnostic(line) or diagnostic
        self.fail(f"restore process did not reach its observed checkpoint "
                  f"(exit={process.poll()}, {diagnostic or 'no startup diagnostic'})")

    def stop(self):
        proc = getattr(self, "proc", None)
        if proc is not None:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(30)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait(10)
            proc.stderr.close()
            self.proc = None
        if daemon.pg_running(self.product_cfg):
            daemon.pg_stop(self.product_cfg)

    def front(self, *args, input_text="", failpoint=None):
        env = self.child_env()
        if failpoint is not None:
            env["UPMS_TEST_FAILPOINTS"] = failpoint + "=fail"
        return subprocess.run([sys.executable, "-m", "upms.cli", "--config", str(self.path), *args],
                              input=input_text, capture_output=True, text=True, env=env,
                              timeout=240, start_new_session=True)

    def places(self):
        return credentials.CredentialPlaces(self.product_cfg.owner_dir, self.product_cfg.service_dir)

    @contextmanager
    def client(self, service="cli"):
        try:
            with Client.from_places(self.product_cfg.socket, self.places(), service) as client:
                yield client
        except ConnectionError:
            # The daemon reports the exception before closing the socket. Read any
            # ready diagnostics without waiting on the still-running process.
            diagnostic = None
            with selectors.DefaultSelector() as ready:
                ready.register(self.proc.stderr, selectors.EVENT_READ)
                while ready.select(0):
                    line = self.proc.stderr.readline()
                    if not line:
                        break
                    diagnostic = self.safe_diagnostic(line) or diagnostic
            if diagnostic:
                self.fail(diagnostic)
            raise

    def authorization(self):
        return {"credential": credentials.read_credential(self.places().path("owner")).hex(), "reason": "fixture"}

    def sql_target(self, query, args=()):
        with psycopg.connect(self.product_cfg.core_conninfo(), autocommit=True) as conn:
            return conn.execute(query, args).fetchall()

    def logical_id(self, revision):
        row, = self.sql_target("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (revision,))
        return row[0]

    def result(self, output):
        self.assertEqual(output.returncode, 0, output.stderr)
        # Interactive prompts share stdout; the operation's final response is the last JSON object.
        return json.loads(output.stdout.splitlines()[-1].split(": ", 1)[-1]
                          if not output.stdout.splitlines()[-1].startswith("{") else output.stdout.splitlines()[-1])


def released(client, reply):
    right = reply.get("right_id")
    if right is None:
        envelope = json.loads(reply["envelope"])
        return envelope["error"] or envelope["result"]
    client.call("begin_send", right_id=right)
    client.call("end_send", right_id=right)
    return json.loads(reply["result"])


@unittest.skipUnless(UNIX and PG_BIN, "needs the real daemon and local PostgreSQL sockets")
class ArchiveRestoreCommands(ProcessFixture, unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory(prefix="uar-")
        self.addCleanup(root.cleanup)
        self.root = Path(root.name)
        self.path = init(data_dir=str(self.root / "d"), config_dir=str(self.root / "c"),
                         runtime_dir=str(self.root / "r"), pg_bin=PG_BIN, quota_bytes=1 << 30,
                         allocation_bytes=4 << 30)
        self.product_cfg = config.load(self.path)
        self.addCleanup(self.stop)
        self.start()
        self.target = self.root / "archive"
        self.target.mkdir()
        self.tid = new_id()
        with self.client() as client:
            auth = self.authorization()
            offer = client.call("backup_kit", **auth)["kit"]
            kit = archive.Kit.parse(offer)
            client.call("backup_config_set", **auth, expected_revision=0, request_id=new_id(),
                        targets=[{"target_id": self.tid, "class": "local", "policy": "dated",
                                  "locator": {"path": str(self.target)}}], confirmation=backup.confirmation_code(kit))
        self.kit_file = self.root / "kit"
        archive._write_file(str(self.kit_file), kit.dumps().encode())

    def capture(self, client, text="Synthetic restore fixture."):
        return client.call("capture_direct", request_id=new_id(), text=text)["result"]["revision_id"]

    def backup(self, client):
        result = client.call("backup_run")["outcomes"]
        self.assertEqual([row["state"] for row in result], ["current"])
        return self.target / result[0]["name"]

    def preview(self, client, revision):
        fields = {"request_id": new_id(), "targets": [revision]}
        for _ in range(32):
            page = released(client, client.call("delete_preview", **fields))
            if "confirmation_token" in page:
                return page["confirmation_token"]
            fields["continuation_token"] = page["continuation_token"]
        self.fail("deletion preview did not complete")

    def unresolved_copies(self, client, deletion_id):
        fields, identities = {"deletion_id": deletion_id}, []
        for _ in range(32):
            page = released(client, client.call("deletion_status", **fields))
            identities.extend(page["unresolved_copies"])
            if page["continuation_token"] is None:
                return identities
            fields["continuation_token"] = page["continuation_token"]
        self.fail("deletion status did not complete")

    def archive_command(self, source, *extra, input_text="", failpoint=None):
        return self.front("restore", *extra, "--archive", str(source), "--kit", str(self.kit_file),
                          input_text=input_text, failpoint=failpoint)

    def test_BK1_BK11e_T156_live_archive_is_first_and_new_credentials_gate_reading(self):
        with self.client() as client:
            revision = self.capture(client)
            logical = self.logical_id(revision)
            history = released(client, client.call("get_history", logical_id=logical, detail="index"))
            self.assertIn("snapshot", history)
            token = history["snapshot"]
            confirmed = released(client, client.call("get_history", logical_id=logical, detail="index",
                                                       min_position=token))
            self.assertEqual(confirmed["logical_id"], logical)
            source = self.backup(client)
            self.capture(client, "Post-cut synthetic fixture.")
        old = {p: credentials.read_credential(self.places().path(p)) for p in self.places().places()}
        denied = self.archive_command(source, "--reason", "fixture", input_text="yes\n" + "00" * 32 + "\n")
        self.assertNotEqual(denied.returncode, 0)
        with self.client() as client:
            self.assertIn("configured", client.call("ping"))
        self.assertFalse((Path(self.product_cfg.owner_dir) / "restore-archives").exists())
        restored = self.result(self.archive_command(source, "--reason", "fixture",
                                                    input_text="yes\n" + old["owner"].hex() + "\n"))
        self.assertEqual(restored["state"], "replaying")
        local_archive = Path(self.product_cfg.owner_dir) / "restore-archives" / restored["local_archive"]["name"]
        self.assertTrue(local_archive.is_file())
        self.stop()
        self.start()
        with self.assertRaises(UpmsError) as error:
            with Client(self.product_cfg.socket, old["owner"], old["cli"]):
                pass
        self.assertEqual(error.exception.code, "unauthenticated")
        self.assertTrue(all(old[p] != credentials.read_credential(self.places().path(p)) for p in old))
        with self.client("mcp") as client:
            client.call("session_open", request_id=new_id(), integration={"name": "fixture", "build": "1"})
            page = released(client, client.call("expand", revision=revision, detail="full"))
            self.assertEqual(page["coverage"]["execution"]["tiers"]["E0"], "available")
            self.assertEqual(page["coverage"]["execution"]["tiers"]["E1"], "unavailable")
            self.assertEqual(page["coverage"]["execution"]["tiers"]["A"], "unavailable")
            self.assertTrue(page["coverage"]["restore"])
        with self.client() as client:
            status = client.call("status")
            self.assertIn("credentials replaced", status["restore_lines"][-1])
            stale = released(client, client.call("get_history", logical_id=logical, detail="index",
                                                 min_position=token))
            self.assertEqual(stale["error"], "position_unsatisfied")
            history = released(client, client.call("get_history", logical_id=logical, detail="index"))
            self.assertTrue(history["restore_coverage"])
        self.assertEqual(self.sql_target("SELECT fault_class, proof FROM canonical.restore_record"),
                         [("corruption", "proven")])

    def test_BK1_BK11e_stopped_instance_requires_live_owner_and_verified_archive(self):
        with self.client() as client:
            self.capture(client)
            source = self.backup(client)
            post_cut = self.capture(client)
        (post_position,), = self.sql_target("SELECT commit_position FROM canonical.record WHERE revision_id = %s",
                                            (post_cut,))
        old = self.authorization()["credential"]
        guard_root = Path(self.product_cfg.owner_dir) / "restore-archives"
        self.stop()
        args = ("--fault-class", "corruption", "--reason", "fixture")
        denied = self.archive_command(source, *args, input_text="yes\n" + "00" * 32 + "\n")
        self.assertNotEqual(denied.returncode, 0)
        self.assertIn("forbidden", denied.stderr)
        self.assertFalse(guard_root.exists())
        self.assertFalse(daemon.pg_running(self.product_cfg))

        # An unreadable cluster cannot verify the credential or produce its guard archive.
        pg_data = Path(self.product_cfg.pg_data)
        held = self.root / "held-pg"
        pg_data.rename(held)
        try:
            corrupt = self.archive_command(source, *args, input_text="yes\n" + old + "\n")
            self.assertNotEqual(corrupt.returncode, 0)
            self.assertIn("reason=live_instance_unreadable", corrupt.stderr)
            self.assertFalse(guard_root.exists())
            self.assertTrue(Path(self.product_cfg.key_store).is_file())
        finally:
            held.rename(pg_data)
        restored = self.result(self.archive_command(source, *args, input_text="yes\n" + old + "\n"))
        guarded = guard_root / restored["local_archive"]["name"]
        self.assertGreaterEqual(restored["local_archive"]["cut"], post_position)
        self.assertTrue(guarded.is_file())
        self.assertTrue(self.result(self.archive_command(guarded, "test"))["ok"])
        self.start()
        self.assertEqual(self.sql_target("SELECT 1 FROM canonical.record WHERE revision_id = %s", (post_cut,)), [])

    def test_BK5_BK1_crashed_staging_is_custody_until_startup_sweeps_it(self):
        with self.client() as client:
            revision = self.capture(client)
            source = self.backup(client)
            receipt = released(client, client.call("delete_confirm", request_id=new_id(),
                                                  confirmation_token=self.preview(client, revision)))
        owner, = self.sql_target("SELECT owner FROM canonical.record WHERE revision_id = %s", (revision,))
        proof = self.authorization()["credential"]
        self.stop()
        command = [sys.executable, "-m", "upms.daemon", "--config", str(self.path), "--restore-job",
                   "--archive", str(source), "--kit", str(self.kit_file), "--reason", "fixture"]
        env = {**self.child_env(), "UPMS_TEST_FAILPOINTS": "restore.before_exchange=hold"}
        with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                              stderr=subprocess.PIPE, env=env, bufsize=0, start_new_session=True) as job:
            try:
                job.stdin.write(("yes\n" + proof + "\n").encode())
                job.stdin.close()
                self.await_line(job, (b"failpoint name=restore.before_exchange",))
            finally:
                if job.poll() is None:
                    job.kill()
                job.wait(10)
        data = Path(self.product_cfg.data_dir)
        self.assertTrue(restore_command._staging_dirs(data))
        self.addCleanup(restore_command.sweep_staging, self.product_cfg)
        daemon.pg_start(self.product_cfg)
        try:
            with psycopg.connect(self.product_cfg.core_conninfo(), autocommit=True) as conn:
                row = deletion._row(conn, self.product_cfg.tenant, receipt["deletion_id"])
                summary, details = deletion._status(conn, self.product_cfg.tenant, authz.Caller(owner[0]), row,
                                                     restore_staging=restore_command.restore_custody(data))
            self.assertTrue(summary["copies_may_exist"])
            self.assertIn({"surface": "restore_staging", "state": "unknown_custody"}, details["surfaces"])
        finally:
            daemon.pg_stop(self.product_cfg)
        self.start()
        self.assertEqual(restore_command._staging_dirs(data), [])
        with self.client() as client:
            self.assertNotIn("restore_custody", client.call("status")["protection"])

    def test_BK5_BK11g_crashed_test_restore_holds_deletion_until_swept(self):
        from upms.capture import parse_payload_ref
        from upms.objectstore import ObjectStore
        from upms.refsize import StandInTokens

        # Run the serving instance without timer threads so the archive and
        # purge scheduler steps can be driven at exact fixture boundaries.
        self.stop()
        self.addCleanup(restore_command.sweep_test_jobs, self.product_cfg)
        daemon.pg_start(self.product_cfg)
        instance = daemon.Instance(self.product_cfg, sizer=StandInTokens())
        server = daemon.Daemon(instance)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        fields = {}
        try:
            instance.start()
            instance.committer.disk.refresh()
            server.bind()
            with patch.object(server, "start_workers", server.recheck_configuration):
                thread.start()
                with Client.from_places(self.product_cfg.socket, self.places(), "cli") as client:
                    revision = self.capture(client)
                    # A readable survivor keeps this explicit deletion off the bulk schedule.
                    self.capture(client, "Synthetic survivor fixture.")
                    (payload,), = self.sql_target("SELECT payload_ref FROM canonical.event WHERE revision_id = %s",
                                                  (revision,))
                    source = self.backup(client)
                    env = {**self.child_env(), "UPMS_TEST_FAILPOINTS": "restore.after_load=hold"}
                    command = [sys.executable, "-m", "upms.cli", "--config", str(self.path), "restore", "test",
                               "--archive", str(source), "--kit", str(self.kit_file)]
                    with subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                          stderr=subprocess.PIPE, env=env, bufsize=0, start_new_session=True) as job:
                        try:
                            self.await_line(job, (b"failpoint name=restore.after_load",))
                            root = restore_command._test_root(Path(self.product_cfg.data_dir))
                            scratch, = root.glob("job-*/data")
                            self.assertTrue((scratch / "keys" / "kms.json").is_file())
                            objects = ObjectStore(str(scratch / "objects"))
                            try:
                                self.assertTrue(objects.exists(parse_payload_ref(payload)[0]))
                            finally:
                                objects.close()
                        finally:
                            if job.poll() is None:
                                os.killpg(job.pid, signal.SIGKILL)
                            job.wait(15)
                    self.assertTrue(scratch.is_dir())

                    receipt = released(client, client.call("delete_confirm", request_id=new_id(),
                                                          confirmation_token=self.preview(client, revision)))
                    self.assertEqual(receipt["status"], "serving_blocked")
                    fields = {"deletion_id": receipt["deletion_id"]}
                    identity = (fields["deletion_id"],)
                    # Inject the verified exit of the ordinary archives. This
                    # isolates scratch custody from continuous archive/key retention.
                    writer = instance.archives.writer()
                    target = backup.LocalTarget(self.tid, str(self.target))
                    for copy in writer.copies(self.tid):
                        target.delete(copy["name"])
                        self.assertNotIn(copy["name"], target.names())
                        writer._transition(copy, "removed", may_exist=False, claimed=[], exit_basis="verified_removal")
                    copies = client.call("backup_inventory")["copies"]
                    self.assertTrue(copies)
                    self.assertFalse(any(copy["may_exist"] for copy in copies))

                    self.assertEqual(self.sql_target(
                        "SELECT state, bulk, execute_at IS NULL, barrier_ack_at IS NOT NULL,"
                        " jsonb_array_length(rewrite_segments) FROM canonical.deletion WHERE deletion_id = %s",
                        identity), [("serving_blocked", False, True, True, 0)])
                    instance.purge.tick()
                    self.assertEqual(self.sql_target(
                        "SELECT state FROM canonical.deletion WHERE deletion_id = %s", identity), [("purging",)])
                    instance.purge.tick()
                    self.assertEqual(self.sql_target(
                        "SELECT purged_position IS NOT NULL FROM canonical.deletion WHERE deletion_id = %s",
                        identity), [(True,)])
                    # Run completion again after the live purge and ordinary
                    # archive exits. Observe both durable and public states.
                    instance.purge.tick()
                    surfaces = []
                    for _ in range(32):
                        page = released(client, client.call("deletion_status", **fields))
                        self.assertEqual(page["recorded_state"], "purged_live")
                        self.assertTrue(page["copies_may_exist"])
                        surfaces.extend(page["surfaces"])
                        if page["continuation_token"] is None:
                            break
                        fields["continuation_token"] = page["continuation_token"]
                    else:
                        self.fail("deletion status did not finish paging")
                    self.assertIn({"surface": "test_restore", "state": "unknown_custody"}, surfaces)
        finally:
            server.shutdown()
            if thread.ident is not None:
                thread.join(10)
            instance.close()
            instance.store.close()
            daemon.pg_stop(self.product_cfg)

        self.start()
        self.assertFalse(scratch.parent.exists())
        self.assertEqual(list(root.iterdir()), [root / "lock"])
        with self.client() as client:
            page = released(client, client.call("deletion_status", deletion_id=fields["deletion_id"]))
            self.assertFalse(page["copies_may_exist"])

    def test_BK11g_test_restore_loads_keys_replays_and_preserves_live_secrets(self):
        with self.client() as client:
            self.capture(client)
            source = self.backup(client)
        before = {p: Path(self.places().path(p)).read_bytes() for p in self.places().places()}
        root = Path(self.product_cfg.data_dir).with_name(".d.restore-tests")

        def stop_scratch():
            for orphan in root.glob("job-*/data"):
                daemon.pg_stop(replace(self.product_cfg, data_dir=str(orphan)))

        self.addCleanup(stop_scratch)
        env = {**self.child_env(), "UPMS_TEST_FAILPOINTS": "restore.mid_load=hold"}
        job = subprocess.Popen([sys.executable, "-m", "upms.cli", "--config", str(self.path), "restore", "test",
                                "--archive", str(source), "--kit", str(self.kit_file)],
                               stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                               env=env, bufsize=0, start_new_session=True)
        try:
            self.await_line(job, (b"name=restore.mid_load",))
            scratch, = list(root.glob("job-*/data"))
            self.assertTrue((scratch / "keys" / "kms.json").is_file())
            self.assertEqual(len(list((scratch / "restore-owner").glob("*.pending-*"))), 1)
            self.assertTrue(all(before[p] == Path(self.places().path(p)).read_bytes() for p in before))
            self.assertFalse(any(path
                                 for directory in (self.places().owner_dir, self.places().service_dir)
                                 for path in Path(directory).glob("*.pending-*")))
            with self.client() as client:
                self.assertTrue(client.call("ping")["configured"])
            # A second process starts and tries to sweep while the restore job
            # is still stopped at its failpoint with the scratch lock held.
            self.stop()
            self.start()
            self.assertTrue((scratch / "keys" / "kms.json").is_file())
            self.assertIsNone(job.poll())
            with self.client() as client:
                self.assertEqual(client.call("status")["protection"]["restore_custody"],
                                 [{"kind": "test_restore", "state": "unknown_custody"}])
        finally:
            if job.poll() is None:
                os.killpg(job.pid, signal.SIGKILL)
            job.wait(15)
            job.stderr.close()
        report = self.result(self.archive_command(source, "test"))
        self.assertTrue(report["ok"])
        self.assertGreater(report["replay"]["applied"], 0)
        self.assertTrue(all(before[p] == Path(self.places().path(p)).read_bytes() for p in before))
        with self.client() as client:
            self.assertTrue(client.call("ping")["configured"])
        self.assertEqual([item.name for item in root.iterdir()], ["lock"])
        self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.unresolved_copy"), [(0,)])

    def test_BK5_I155_returning_copy_must_authenticate_before_current(self):
        with self.client() as client:
            self.capture(client)
            source = self.backup(client)
            original = self.root / "away"
            self.target.rename(original)
            self.assertEqual(client.call("backup_inventory", rescan=True)["copies"][-1]["state"], "unreachable")
            self.target.mkdir()
            data = bytearray((original / source.name).read_bytes())
            data[len(data) // 2] ^= 1
            source.write_bytes(data)
            self.assertEqual(client.call("backup_inventory", rescan=True)["copies"][-1]["state"], "unreachable")
            os.replace(original / source.name, source)
            self.assertEqual(client.call("backup_inventory", rescan=True)["copies"][-1]["state"], "current")

    @unittest.skipUnless(shutil.which("rclone"), "needs F-REMOTE's local rclone backend")
    def test_BK5_BK1_verified_remote_return_and_remote_scratch_read(self):
        conf = Path(self.product_cfg.owner_dir) / "backup" / "rclone.conf"
        archive._write_file(str(conf), b"[fixture]\ntype = local\n")
        remote = self.root / "remote"
        remote.mkdir()
        identity = new_id()
        with self.client() as client:
            self.capture(client)
            client.call("backup_config_set", **self.authorization(), request_id=new_id(),
                        targets=[{"target_id": identity, "class": "remote", "policy": "dated",
                                  "locator": {"remote": "fixture", "path": str(remote), "backend": "local"}}])
            published, = client.call("backup_run", target=identity)["outcomes"]
            self.assertEqual(published["state"], "current")
            away = remote.with_name("away")
            remote.rename(away)
            self.assertEqual(client.call("backup_inventory", rescan=True)["copies"][-1]["state"], "unreachable")
            away.rename(remote)
            self.assertEqual(client.call("backup_inventory", rescan=True)["copies"][-1]["state"], "current")
        _, stale = backup._snapshot_config(str(conf), self.product_cfg.tenant + "-restore")
        self.assertTrue(Path(stale).is_dir())
        published_input = remote / published["name"]
        input_digest = backup._sha256(published_input)
        report = self.result(self.archive_command(f"fixture:{published_input}", "test"))
        self.assertTrue(report["ok"])
        self.assertEqual(backup._sha256(published_input), input_digest)
        self.assertFalse(Path(stale).exists())

    def test_BK5_I154_only_pre_restore_units_and_keys_have_restore_holds(self):
        with self.client() as client:
            previous = self.capture(client)
            source = self.backup(client)
        output = self.archive_command(source, "--reason", "fixture",
                                      input_text="yes\n" + self.authorization()["credential"] + "\n")
        rid = self.result(output)["restore_id"]
        self.stop()
        self.start()
        deletions = {}
        with self.client() as client:
            new = self.capture(client)
            # Simulate lost-host clock skew in both directions without changing commit order.
            with psycopg.connect(self.product_cfg.super_conninfo(getpass.getuser()), autocommit=True) as admin:
                for revision, hours in ((previous, 24), (new, -24)):
                    admin.execute("UPDATE canonical.record SET committed_at = committed_at + %s * interval '1 hour'"
                                  " WHERE revision_id = %s", (hours, revision))
                    admin.execute("UPDATE canonical.key_inventory SET committed_at = committed_at + %s * interval '1 hour'"
                                  " WHERE subject_ref = %s AND key_kind = 'unit_data'", (hours, revision))
            for revision, expected in ((previous, [rid]), (new, [])):
                receipt = released(client, client.call("delete_confirm", request_id=new_id(),
                                                      confirmation_token=self.preview(client, revision)))
                self.assertEqual(self.unresolved_copies(client, receipt["deletion_id"]), expected)
                deletions[revision] = receipt["deletion_id"]
        from upms import keys

        with psycopg.connect(self.product_cfg.core_conninfo(), autocommit=True) as conn:
            for revision, expected in ((previous, True), (new, False)):
                key, version = conn.execute("SELECT key_id, key_version FROM canonical.key_inventory"
                                            " WHERE subject_ref = %s AND key_kind = 'unit_data'", (revision,)).fetchone()
                copies = keys.inventory_copies(conn, self.product_cfg.tenant, key, version)
                self.assertEqual(any(c["kind"] == "unresolved_copy" and c["restore_id"] == rid for c in copies),
                                 expected)
        name = archive.archive_name(self.product_cfg.tenant, datetime.now(timezone.utc), archive.new_archive_id())
        shutil.copyfile(source, self.target / name)  # an inventory-lost name has no verified provenance
        with self.client() as client:
            response = client.call("backup_reconcile", **self.authorization(), restore_id=rid, targets=[self.tid])
            self.assertEqual(response["state"], "reconciled")
            for revision, expected in ((previous, True), (new, False)):
                fields, copies = {"deletion_id": deletions[revision]}, []
                for _ in range(32):
                    page = released(client, client.call("deletion_status", **fields))
                    copies.extend(page["backups"])
                    if page["continuation_token"] is None:
                        break
                    fields["continuation_token"] = page["continuation_token"]
                else:
                    self.fail("deletion status did not complete")
                self.assertEqual(any(c["kind"] == "archive_residual" and c.get("name") == name for c in copies), expected)

    def test_RL1l_committed_confirmation_retry_matches_old_digest_and_returns_receipt(self):
        with self.client() as client:
            victim = self.capture(client)
            source = self.backup(client)
            token = self.preview(client, victim)
            request = new_id()
            original = released(client, client.call("delete_confirm", request_id=request, confirmation_token=token))
        output = self.archive_command(source, "--reason", "fixture",
                                      input_text="yes\n" + self.authorization()["credential"] + "\n")
        rid = self.result(output)["restore_id"]
        self.stop()
        self.start()
        with self.client() as client:
            retry = released(client, client.call("delete_confirm", request_id=request, confirmation_token=token))
            self.assertEqual(retry["result_missing_since_restore"], rid)
            self.assertIn(original["deletion_id"], retry["created"])
            other = released(client, client.call("delete_confirm", request_id=request, confirmation_token="wrong"))
            self.assertEqual(other["error"], "idempotency_conflict")
            fresh = released(client, client.call("delete_confirm", request_id=new_id(), confirmation_token=token))
            self.assertEqual(fresh["error"], "position_unsatisfied")
        self.assertEqual(self.sql_target("SELECT deletion_id FROM canonical.deletion"), [(original["deletion_id"],)])

    def test_T04_old_backup_with_retained_revision_preserves_only_exact_retained_bytes(self):
        with self.client() as client:
            original = self.capture(client, "Aésecret🙂Z")
            result = released(client, client.call("redact", request_id=new_id(), event_revision=original,
                                                  remove_spans=[{"byte_start": 3, "byte_end": 9}]))
            replacement = result["revision_id"]
            source = self.backup(client)
            self.capture(client)
        old = self.authorization()["credential"]
        self.result(self.archive_command(source, "--reason", "fixture", input_text="yes\n" + old + "\n"))
        self.stop()
        self.start()
        with self.client("mcp") as client:
            client.call("session_open", request_id=new_id(), integration={"name": "fixture", "build": "1"})
            missing = released(client, client.call("expand", revision=original, detail="full"))
            self.assertEqual(missing["error"], "not_found_or_unauthorized")
            reply = client.call("expand", revision=replacement, detail="full")
            self.assertIn("Aé🙂Z", reply["content"])
            self.assertNotIn("secret", reply["content"])
            released(client, reply)


    def test_BK1_X12_proven_pre_redaction_cut_purges_original_and_labels_missing_replacement(self):
        from upms.objectstore import ObjectStore
        from upms.reads import parse_payload_ref

        with self.client() as client:
            original = self.capture(client, "Aésecret🙂Z")
            logical = self.logical_id(original)
            (payload,), = self.sql_target("SELECT payload_ref FROM canonical.event WHERE revision_id = %s",
                                          (original,))
            source = self.backup(client)
            replacement = released(client, client.call("redact", request_id=new_id(), event_revision=original,
                                                        remove_spans=[{"byte_start": 3, "byte_end": 9}]))["revision_id"]
        proof = self.authorization()["credential"]
        staged = self.result(self.archive_command(source, "--reason", "fixture", input_text="yes\n" + proof + "\n"))
        self.stop()
        # Stop before the daemon can begin serving or run the background purge.
        with patch.dict(os.environ, {"UPMS_TEST_FAILPOINTS": "restore.after_purge=hold"}):
            self.proc = subprocess.Popen([sys.executable, "-m", "upms.daemon", "--config", str(self.path)],
                                         stderr=subprocess.PIPE, env=self.child_env(), bufsize=0,
                                         start_new_session=True)
            self.await_line(self.proc, (b"failpoint name=restore.after_purge",))
            objects = ObjectStore(self.product_cfg.objects)
            try:
                self.assertFalse(objects.exists(parse_payload_ref(payload)[0]))
            finally:
                objects.close()
                self.proc.kill()
                self.proc.wait(10)
        self.stop()
        self.start()
        with self.client("mcp") as client:
            client.call("session_open", request_id=new_id(), integration={"name": "fixture", "build": "1"})
            missing = released(client, client.call("expand", revision=original, detail="full"))
            self.assertEqual(missing["error"], "not_found_or_unauthorized")
        (proof, missing), = self.sql_target("SELECT proof, missing_references FROM canonical.restore_record"
                                           " WHERE restore_id = %s", (staged["restore_id"],))
        self.assertEqual(proof, "proven")
        self.assertIn(replacement, [item["ref"] for item in missing])
        with self.client() as client:
            fields = {"logical_id": logical, "detail": "index"}
            labels = []
            for _ in range(32):
                reply = client.call("get_history", **fields)
                page = released(client, reply)
                labels.extend(c.get("replacement") for row in page["revisions"] for c in row["controls"])
                next_calls = json.loads(reply["envelope"])["next_calls"]
                if not next_calls:
                    break
                fields = next_calls[0]["args"]
            else:
                self.fail("history did not complete")
            self.assertIn(f"replacement missing since restore {staged['restore_id']}", labels)


@unittest.skipUnless(UNIX and PG_BIN, "needs separate local log, standby, and daemon endpoints")
class ReplicaRecoveryCommands(ProcessFixture, ReplicaDeletionFixture):
    def setUp(self):
        super().setUp()
        self.path = Path(self.root) / "restore.toml"
        settings = self.cfg.settings()
        raw = config.render(tenant=settings["tenant"], data_dir=settings["data_dir"],
                            socket=settings["socket"], pg_socket_dir=settings["pg_socket_dir"],
                            pg_bin=settings["pg_bin"], database=self.dbname, owner_dir=settings["owner_dir"],
                            service_dir=settings["service_dir"], binding=self.cfg.binding, allocation_bytes=4 << 30)
        self.path.write_bytes(raw)
        self.product_cfg = config.parse(raw)
        applied = config.apply(self.inst.committer, self.product_cfg, owner=self.ids["owner"],
                               transmitter=self.ids["services"]["cli"], request_id=new_id())
        self.assertEqual(applied.outcome, "committed")
        self.cfg = self.product_cfg
        self.addCleanup(self.stop)

    def make_archive(self):
        target = Path(self.root) / "source-archives"
        target.mkdir()
        identity = new_id()
        auth = self.authorization()
        kit = archive.Kit.parse(self.call("backup_kit", **auth)["result"]["kit"])
        expected = self.call("backup_status")["result"]["configuration"]["revision_no"]
        change = self.call("backup_config_set", **auth, expected_revision=expected, request_id=new_id(),
                           targets=[{"target_id": identity, "class": "local", "policy": "dated",
                                     "locator": {"path": str(target)}}], confirmation=backup.confirmation_code(kit))
        self.assertIn("result", change)
        result = self.call("backup_run")["result"]["outcomes"]
        self.assertEqual([row["state"] for row in result], ["current"])
        kit_file = Path(self.root) / "kit"
        archive._write_file(str(kit_file), kit.dumps().encode())
        return target / result[0]["name"], kit_file

    def lose_primary(self, *, lose_local):
        self.close_instance()
        self.primary.halt()
        if lose_local:
            shutil.rmtree(self.cfg.data_dir)

    def stage_archive(self, source, kit, *, endpoint=None):
        output = self.front("restore", "--archive", str(source), "--kit", str(kit),
                            "--replica-log", endpoint or self.service.endpoint, input_text="yes\n")
        result = self.result(output)
        self.assertEqual(result["state"], "restore_unproven")
        self.start()
        return result["restore_id"]

    def attest(self, client, rid, answer):
        offer = client.call("status")["continuity_candidate"]
        self.assertIn("mistaken attestation", offer["warning"])
        return client.call("restore_attest_continuity", **self.authorization(),
                           candidate_digest=offer["candidate_digest"], restore_id=rid, answer=answer)

    def narrow(self, expected, quota, request=None):
        scope = self.ids["scope"]
        return {"scope_id": scope, "request_id": request or new_id(), "expected_revision": expected,
                "eligible_processors": [], "quota_bytes": quota,
                "default_session_grant": {**bootstrap.DEFAULT_SESSION_GRANT, "read": False}}

    def disable_restored_replica(self, client):
        client.call("backup_config_set", **self.authorization(), replica_enabled=False, request_id=new_id())
        self.assertFalse(client.call("backup_status")["configuration"]["replica_enabled"])


class ReplicaArchiveContinuityBase(ReplicaRecoveryCommands):
    # Each test loses the class's primary cluster, so each runs in its own class.
    def inst_kms(self):
        from upms.crypto import LocalKeyStore
        return LocalKeyStore(self.product_cfg.key_store, create=False)


class ReplicaArchiveContinuity(ReplicaArchiveContinuityBase):
    def test_BK3_iii_owner_attestation_is_durable_before_serve_and_replays(self):
        self.enable()
        retained = self.capture()["result"]["result"]["revision_id"]
        logical, = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (retained,))
        source, kit = self.make_archive()
        lost = self.capture()["result"]["result"]["revision_id"]
        lost_at, = self.sql("SELECT committed_at FROM canonical.record WHERE revision_id = %s", (lost,))
        self.lose_primary(lose_local=True)
        rid = self.stage_archive(source, kit)
        with self.client() as client:
            with self.assertRaises(UpmsError) as error:
                client.call("capture_direct", request_id=new_id(), text="closed fixture")
            self.assertEqual(error.exception.code, "restore_unproven")
            candidate = client.call("status")["continuity_candidate"]
            with self.assertRaises(UpmsError) as error:
                client.call("restore_attest_continuity", credential="00" * 32, reason="fixture", restore_id=rid,
                            candidate_digest=candidate["candidate_digest"], answer="yes")
            self.assertEqual(error.exception.code, "forbidden")
            opened = self.attest(client, rid, "yes")
            self.assertEqual(opened["proof"], "proven")
            gap = client.call("status")["restore_coverage"]
            self.assertEqual(len(gap), 1)
            self.assertIn(rid, gap[0])
            key = self.inst_kms().get_secret(restore.LOG_KEY_SECRET)
            local = Path(self.product_cfg.local_log).read_bytes()
            self.assertTrue(local == b"".join(self.service.server.copy.frames()))
            entries = restore._chain(key, local, torn_tail_allowed=False)
            restore_owned = [e for e in entries if e.body.get("replayable_state", {}).get("restore_id") == rid]
            self.assertEqual([e.body["kind"] for e in restore_owned], ["attestation", "restore"])
            self.assertTrue(all(any(d.body.get("decides") == e.position and d.body["kind"] == "commit"
                                    for d in entries) for e in restore_owned))
            self.disable_restored_replica(client)
            history = released(client, client.call("get_history", logical_id=logical[0], detail="index"))
            self.assertEqual(history["restore_coverage"], gap)
            view = released(client, client.call("get_overview", level="L1"))
            self.assertEqual(view["restore_coverage"], gap)
        with self.client("mcp") as client:
            client.call("session_open", request_id=new_id(), integration={"name": "fixture", "build": "1"})
            page = released(client, client.call("expand", revision=retained, detail="full"))
            self.assertEqual(page["coverage"]["restore"], gap)
            absent = released(client, client.call("expand", revision=lost))
            self.assertEqual(absent["error"], "not_found_or_unauthorized")
        (interval,), = self.sql_target("SELECT gap_interval FROM canonical.restore_record WHERE restore_id = %s", (rid,))
        self.assertLess(interval.lower, lost_at[0])
        self.assertGreater(interval.upper, lost_at[0])
        self.assertEqual(self.sql_target("SELECT basis->>'attestation', basis->'markers' FROM canonical.restore_continuity"
                                         " WHERE restore_id = %s", (rid,)), [("yes", [])])
        frames = Path(self.product_cfg.local_log).read_bytes()
        kms = self.inst_kms()
        chain = restore._chain(kms.get_secret(restore.LOG_KEY_SECRET), frames, torn_tail_allowed=False)
        attempts = [e.body for e in chain if e.body["kind"] == "attestation"
                    and e.body["replayable_state"]["kind"] == "attest_continuity"]
        self.assertEqual([a["replayable_state"]["restore_id"] for a in attempts], [rid])
        self.assertEqual(attempts[0]["replayable_state"]["basis"]["position"], candidate["position"])
        self.assertNotIn("credential", json.dumps(attempts))
        self.result(self.front("restore", "--archive", str(source), "--kit", str(kit), "--reason", "fixture",
                               input_text="yes\n" + self.authorization()["credential"] + "\n"))
        self.stop()
        self.start()
        with self.client() as client:
            self.assertEqual(client.call("backup_status")["mode"], "archive")
        self.assertEqual(self.sql_target("SELECT basis->>'attestation' FROM canonical.restore_continuity"
                                         " WHERE restore_id = %s", (rid,)), [("yes",)])


class ReplicaArchiveContinuityLostAck(ReplicaArchiveContinuityBase):
    def test_BK3_iii_offsite_lost_acknowledgments_leave_restore_closed_and_retryable(self):
        self.enable()
        source, kit = self.make_archive()
        self.lose_primary(lose_local=True)
        rid = self.stage_archive(source, kit)
        starting_head = len(self.service.server.copy.frames())
        interrupted = []

        def lose_decision_ack():
            position = len(self.service.server.copy.frames()) - starting_head
            if position in (2, 4):
                interrupted.append(position)
                raise OSError

        self.service.after_append = lose_decision_ack
        try:
            with self.client() as client:
                offer = client.call("status")["continuity_candidate"]
                arguments = {**self.authorization(), "restore_id": rid, "answer": "yes",
                             "candidate_digest": offer["candidate_digest"]}
                for expected in (2, 4):
                    with self.assertRaises(UpmsError) as refused:
                        client.call("restore_attest_continuity", **arguments)
                    self.assertEqual(refused.exception.code, "recovery_log_unavailable")
                    self.assertEqual(refused.exception.fields.get("copy"), "offsite")
                    self.assertEqual(interrupted[-1], expected)
                    with self.assertRaises(UpmsError) as closed:
                        client.call("capture_direct", request_id=new_id(), text="closed fixture")
                    self.assertEqual(closed.exception.code, "restore_unproven")
            # The CLI's attest-continuity requires an interactive terminal for
            # re-authentication; retry the same request through the owner connection.
            with self.client() as client:
                retried = client.call("restore_attest_continuity", **arguments)
            self.assertEqual(retried["proof"], "proven")
            self.assertEqual(interrupted, [2, 4])
        finally:
            self.service.after_append = lambda: None


class ReplicaArchiveContinuityRefresh(ReplicaArchiveContinuityBase):
    def test_BK3_ii_new_marker_invalidates_the_offered_candidate_before_commit(self):
        self.enable()
        source, kit = self.make_archive()
        signing = self.kms.get_secret(archive.SIGNING_SECRET)
        self.lose_primary(lose_local=True)
        rid = self.stage_archive(source, kit)
        with self.client() as client:
            candidate = client.call("status")["continuity_candidate"]
            self.assertTrue(candidate["eligible"])
            name, raw = disable_marker.encode(self.tenant, candidate["position"],
                                              datetime.now(timezone.utc).isoformat(), signing)
            archive._write_file(str(source.parent / name), raw)
            with self.assertRaises(UpmsError) as refused:
                client.call("restore_attest_continuity", **self.authorization(), restore_id=rid, answer="yes",
                            candidate_digest=candidate["candidate_digest"])
            self.assertEqual(refused.exception.code, "revision_conflict")
            status = client.call("status")
            self.assertEqual(status["restore_unproven"]["restore_id"], rid)
            self.assertFalse(status["continuity_candidate"]["eligible"])
            self.assertNotEqual(status["continuity_candidate"]["candidate_digest"], candidate["candidate_digest"])
        self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.restore_continuity"), [(0,)])


class ReplicaArchiveStale(ReplicaRecoveryCommands):
    def test_BK3_ii_vi_marker_blocks_affirmation_and_vii_unknown_stays_closed(self):
        self.enable()
        source, kit = self.make_archive()
        self.assertIn("result", self.set_replica(False))
        self.inst.archives.publish_disable_markers()
        self.assertTrue(any(disable_marker.name_matches(p.name, self.tenant) for p in source.parent.iterdir()))
        self.lose_primary(lose_local=True)
        rid = self.stage_archive(source, kit)
        with self.client() as client:
            candidate = client.call("status")["continuity_candidate"]
            self.assertTrue(candidate["markers"])
            self.assertFalse(candidate["eligible"])
            self.assertEqual(self.attest(client, rid, "yes")["state"], "restore_unproven")
            self.assertEqual(client.call("status")["restore_unproven"]["restore_id"], rid)
        self.assertEqual(self.sql_target("SELECT basis->>'attestation' FROM canonical.restore_continuity"
                                         " WHERE restore_id = %s", (rid,)), [("yes",)])
        self.stop()
        held = source.parent.with_name("unreachable-target")
        source.parent.rename(held)
        shutil.rmtree(self.product_cfg.data_dir)
        rid = self.stage_archive(held / source.name, kit)
        with self.client() as client:
            candidate = client.call("status")["continuity_candidate"]
            self.assertTrue(candidate["unreachable"])
            self.assertEqual(self.attest(client, rid, "unknown")["state"], "restore_unproven")
            self.assertEqual(client.call("status")["restore_unproven"]["restore_id"], rid)
            opened = client.call("restore_acknowledge", **self.authorization(), restore_id=rid, confirmed=True)
            self.assertEqual(opened["proof"], "unproven_acknowledged")
        self.assertEqual(self.sql_target("SELECT basis->>'attestation' FROM canonical.restore_continuity"
                                         " WHERE restore_id = %s", (rid,)), [("unknown",)])


@unittest.skipUnless(UNIX and PG_BIN, "needs a PostgreSQL physical recovery cut")
class PhysicalCorruptionCut(ReplicaRecoveryCommands):
    archive_wal = True

    def test_T13d_g_X18_earlier_physical_cut_uses_keys_and_contains_missing_outcome(self):
        self.enable()
        captured = self.capture()["result"]["result"]["revision_id"]
        self.assertIn("result", self.call("scope_key_rotate", scope=self.ids["scope"]))
        repository = self.physical_repository()
        self.finish_physical_cut(repository)
        source, = [p for p in repository.root.iterdir() if p.is_dir()]
        first = self.narrow(1, 1 << 24)
        second = self.narrow(2, 1 << 23)
        self.assertEqual(self.call("set_scope_config", **first)["result"]["outcome"], "committed")
        fault = delivery.Failpoints({"replica.before_decision": "fail"})
        self.inst.replica.hook = fault.hit
        with self.assertRaises(delivery._Injected):
            self.call("set_scope_config", **second)
        self.assertEqual(fault.fired, ["replica.before_decision"])
        pending = self.inst.logged.log.head
        self.assertNotIn(pending, self.inst.logged.log.resolved())
        prior_secrets = self.authorization()
        self.lose_primary(lose_local=False)
        old_key_store = Path(self.product_cfg.key_store).read_bytes()
        args = ("restore", "--fault-class", "corruption", "--from", str(repository.root), "--physical-id",
                source.name, "--kms", self.second_kms._path, "--replica-log", self.service.endpoint)
        report = self.result(self.front(*args))
        retained, = restore_command._staging_dirs(Path(self.product_cfg.data_dir))
        self.assertTrue((retained / "keys" / "kms.json").read_bytes() == old_key_store)
        refused = self.front(*args)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("reason=retained_replacement", refused.stderr)
        self.assertFalse(report["credentials_replaced"])
        self.start()
        with self.client() as client:
            status = client.call("status")
            self.assertTrue(status["restore_coverage"])
            self.assertEqual(status["protection"]["restore_custody"],
                             [{"kind": "retained_instance", "state": "unknown_custody"}])
            self.assertEqual(status["restore_unresolved"][0]["position"], pending)
            self.assertTrue(client.call("backup_status")["configuration"]["replica_enabled"])
            copies = client.call("backup_inventory")["replica_copies"]
            self.assertTrue(any(c["kind"] == "payload_snapshot" and c["state"] == "current" for c in copies))
        self.assertTrue(self.authorization() == prior_secrets)
        row, = self.sql_target("SELECT gap_interval, fault_class, backup_position, log_position_applied,"
                               " unresolved_entries FROM canonical.restore_record")
        self.assertEqual(row[1], "corruption")
        self.assertIsNotNone(row[0])
        self.assertGreater(row[2], 0)
        self.assertGreaterEqual(row[3], pending)
        self.assertEqual(row[4], [pending])
        self.assertEqual(self.sql_target("SELECT max(revision_no), min(quota_bytes)"
                                         " FROM canonical.scope_config WHERE scope_id = %s", (self.ids["scope"],)),
                         [(2, 1 << 24)])
        self.assertEqual(self.sql_target("SELECT 1 FROM canonical.event WHERE revision_id = %s", (captured,)), [(1,)])


class PromotedNodeLoss(ReplicaRecoveryCommands):
    def test_T13g_X18_promoted_cut_keeps_credentials_and_recovers_commit_by_outcome(self):
        self._promoted("node_loss")

    def _promoted(self, fault):
        self.enable()
        self.assertIn("result", self.capture())
        scope = self.ids["scope"]
        self.assertIn("result", self.call("scope_key_rotate", scope=scope))
        self.assertEqual(self.call("set_scope_config", **self.narrow(1, 1 << 25))["result"]["outcome"], "committed")
        fail = delivery.Failpoints({"replica.before_decision": "fail"})
        self.inst.replica.hook = fail.hit
        with self.assertRaises(delivery._Injected):
            self.call("set_scope_config", **self.narrow(2, 1 << 24))
        pending = self.inst.logged.log.head
        self.wait_standby()
        self.secondary.halt()
        self.lose_primary(lose_local=True)
        self.result(self.front("restore", "--fault-class", fault, "--from", self.secondary.data,
                               "--kms", self.second_kms._path, "--mirror", self.mirror.root,
                               "--replica-log", self.service.endpoint))
        self.start()
        with self.client() as client:
            rid = client.call("status")["restore_unproven"]["restore_id"]
            self.assertEqual(self.attest(client, rid, "yes")["proof"], "proven")
            self.disable_restored_replica(client)
        self.assertEqual(self.sql_target("SELECT fault_class, unresolved_entries FROM canonical.restore_record"),
                         [(fault, [])])
        self.assertEqual(self.sql_target("SELECT max(revision_no), min(quota_bytes) FROM canonical.scope_config"
                                         " WHERE scope_id = %s", (scope,)), [(3, 1 << 24)])
        self.assertEqual(self.sql_target("SELECT outcome FROM canonical.idempotency WHERE log_position = %s",
                                         (pending,)), [("committed",)])


class PromotedSiteLoss(ReplicaRecoveryCommands):
    def test_X18_site_loss_promotes_survivor_and_replays_before_open(self):
        PromotedNodeLoss._promoted(self, "site_loss")


class PhysicalAppendWindow(ReplicaRecoveryCommands):
    archive_wal = True
    session_binding = "per_session"

    def test_T13f_cut_between_replica_append_and_commit_replays_acknowledged_deletion(self):
        self.enable()
        victim = self.capture()["result"]["result"]["revision_id"]
        survivor = self.capture()["result"]["result"]["revision_id"]
        corrected = self.capture()["result"]["result"]["revision_id"]
        tagged = self.capture()["result"]["result"]["revision_id"]
        scope = self.ids["scope"]
        permission = {"scope_id": scope, "expected_revision": 1,
                      "entries": [{"who": "owner", "rights": "rwcm"}, {"who": "other", "rights": "r---"}]}
        self.assertEqual(self.call("set_permissions", request_id=new_id(), **permission)["result"]["outcome"],
                         "committed")
        sessions = {}
        integration = {"name": "fixture", "build": "1"}
        for name in ("narrowed", "default"):
            outcome = self.call("session_open", conn=self.connection("mcp"), request_id=new_id(),
                                session_key=name, integration=integration)
            sessions[name] = outcome["result"]["result"]["session_id"]
        session_ids = list(sessions.values())
        self.assertEqual(len(set(session_ids)), 2)
        session_state = ("SELECT session_id, commit_position,"
                         " session_key_hmac IS NOT NULL AND ended_by_restore IS NULL"
                         " FROM canonical.session WHERE session_id = ANY(%s)")
        source_sessions = self.sql(session_state, (session_ids,))
        self.assertEqual({sid: open_and_keyed for sid, _, open_and_keyed in source_sessions},
                         {sid: True for sid in session_ids})
        for _ in range(24):
            self.assertIn("result", self.capture())
        preview = self.deletion_preview(victim)
        repository = self.physical_repository()
        entered, release = threading.Event(), threading.Event()
        errors, deletion = [], []

        def hook(point):
            if point == "replica.before_canonical":
                entered.set()
                if not release.wait(30):
                    raise TimeoutError("deletion cut fixture")

        def confirm():
            try:
                deletion.append(self.confirm_preview(preview))
            except BaseException as error:
                errors.append(error)

        self.inst.replica.hook = hook
        thread = threading.Thread(target=confirm)
        thread.start()
        try:
            self.assertTrue(entered.wait(15))
            position = self.inst.logged.log.head
            self.assertGreater(self.sql("SELECT last_position FROM upms_meta.tenant")[0][0], position + 16)
            self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone WHERE logical_or_revision_id = %s",
                                      (victim,)), [(0,)])
            self.assertEqual(len(self.inst.replica.log_copy.frames()), position)
            self.finish_physical_cut(repository)
            cut, = [p for p in repository.root.iterdir() if p.is_dir()]
        finally:
            release.set()
            thread.join(35)
        self.assertFalse(thread.is_alive())
        self.assertEqual(errors, [])
        self.assertEqual(len(deletion), 1)
        (backup_position,), = self.sql(
            "SELECT upper(covered_positions) - 1 FROM canonical.backup_inventory"
            " WHERE tenant_id = %s AND kind = 'base' AND location = %s AND state = 'current'",
            (self.tenant, f"{cut.name}/base.age"))
        for _, opened_at, _ in source_sessions:
            self.assertLessEqual(opened_at, backup_position)
        self.inst.replica.hook = lambda _: None
        permission["expected_revision"] = 2
        permission["entries"][1]["rights"] = "----"
        self.assertEqual(self.call("set_permissions", request_id=new_id(), **permission)["result"]["outcome"],
                         "committed")
        narrower = {**bootstrap.DEFAULT_SESSION_GRANT, "read": False}
        self.assertEqual(self.call("set_session_grant", request_id=new_id(), session_id=sessions["narrowed"],
                                   expected_revision=0, grant=narrower)["result"]["outcome"], "committed")
        configuration = self.narrow(1, 1 << 28)
        configuration["default_session_grant"] = bootstrap.DEFAULT_SESSION_GRANT
        self.assertEqual(self.call("set_scope_config", **configuration)["result"]["outcome"], "committed")
        self.assertEqual(self.call("add_restriction_tag", request_id=new_id(), target=tagged,
                                   tag="fixture")["result"]["outcome"], "committed")
        applied = self.send("correct", request_id=new_id(), target_revision=corrected, replacement="New synthetic text.")
        replacement = json.loads(applied["envelope"])["result"]["revision_id"]
        payload, = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id = %s", (victim,))[0]
        from upms.capture import parse_payload_ref

        unit, _, _ = parse_payload_ref(payload)
        self.lose_primary(lose_local=False)
        report = self.result(self.front("restore", "--fault-class", "corruption", "--from", str(repository.root),
                                       "--physical-id", cut.name, "--kms", self.second_kms._path,
                                       "--replica-log", self.service.endpoint))
        self.assertIs(report["credentials_replaced"], False)
        self.start()
        self.assertCountEqual(self.sql_target(session_state, (session_ids,)), source_sessions)
        self.assertEqual(self.sql_target("SELECT request_id FROM canonical.tombstone"
                                         " WHERE logical_or_revision_id = %s", (victim,)), [(deletion[0],)])
        self.assertEqual(self.sql_target("SELECT eligible_processors, quota_bytes FROM canonical.scope_config"
                                         " WHERE scope_id = %s AND revision_no = 2", (scope,)), [([], 1 << 28)])
        self.assertEqual(self.sql_target("SELECT entries FROM canonical.permission_revision WHERE scope_id = %s"
                                         " AND revision_no = 3", (scope,)), [(permission["entries"][::-1],)])
        self.assertEqual(self.sql_target("SELECT restriction_tags FROM canonical.record WHERE revision_id = %s",
                                         (tagged,)), [(["fixture"],)])
        from upms.objectstore import ObjectStore

        objects = ObjectStore(self.product_cfg.objects)
        try:
            self.assertFalse(objects.exists(unit))
        finally:
            objects.close()
        with self.client() as client:
            self.disable_restored_replica(client)
            history = released(client, client.call("get_history", logical_id=self.logical_id(survivor),
                                                   detail="index"))
            self.assertTrue(history["restore_coverage"])
            changed = released(client, client.call("get_history", logical_id=self.logical_id(corrected),
                                                   detail="index"))
            self.assertTrue(any("replacement missing since restore" in c.get("replacement", "")
                                for r in changed["revisions"] for c in r["controls"]))
            missing, = self.sql_target("SELECT missing_references FROM canonical.restore_record")
            self.assertIn(replacement, [item["ref"] for item in missing[0]])
        for name, session in sessions.items():
            with self.client("mcp") as client:
                resumed = client.call("session_open", request_id=new_id(), integration=integration, session_key=name)
                self.assertEqual(resumed["result"]["session_id"], session)
                self.assertTrue(resumed["result"]["resumed"])
                reply = released(client, client.call("expand", revision=survivor))
                if name == "narrowed":
                    self.assertEqual(reply["error"], "not_found_or_unauthorized")
                else:
                    self.assertEqual(reply["items"][0]["revision_ref"], survivor)
                    reply = released(client, client.call("expand", revision=victim))
                    self.assertEqual(reply["error"], "not_found_or_unauthorized")


class TerminalRestoreFixture(ReplicaRecoveryCommands):
    def precondition_failure(self):
        self.enable()
        self.assertIn("result", self.capture())
        args = {"request_id": new_id(), "targets": {"plan": {"scope": self.ids["scope"]}}}
        for _ in range(32):
            preview = json.loads(self.send("delete_preview", **args)["result"])
            if "confirmation_token" in preview:
                break
            args["continuation_token"] = preview["continuation_token"]
        else:
            self.fail("deletion plan preview did not complete")
        points = []

        def hook(name):
            if name == "replica.before_canonical":
                points.append(name)
                self.assertIn("result", self.capture())
            if name == "replica.before_decision":
                points.append(name)
                raise delivery._Injected(name)

        self.inst.replica.hook = hook
        fields = {"request_id": new_id(), "confirmation_token": preview["confirmation_token"]}
        with self.assertRaises(delivery._Injected):
            self.call("delete_confirm", **fields)
        self.assertEqual(points, ["replica.before_canonical", "replica.before_decision"])
        pending = self.inst.logged.log.head
        self.assertNotIn(pending, self.inst.logged.log.resolved())
        self.assertEqual(self.sql("SELECT outcome FROM canonical.idempotency WHERE log_position = %s",
                                  (pending,)), [("void",)])
        return pending, fields

    def terminal_result(self, client, pending, fields):
        self.assertEqual(self.sql_target("SELECT outcome FROM canonical.idempotency WHERE log_position = %s",
                                         (pending,)), [("void",)])
        reply = client.call("delete_confirm", **fields)
        self.assertEqual(json.loads(reply["envelope"])["error"]["error"], "preview_changed")
        preview = released(client, reply)
        self.assertIn("confirmation_token", preview)
        self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.deletion"), [(0,)])
        from upms.crypto import LocalKeyStore

        kms = LocalKeyStore(self.product_cfg.key_store, create=False)
        frames = Path(self.product_cfg.local_log).read_bytes()
        decisions = [entry.body for entry in restore._chain(kms.get_secret(restore.LOG_KEY_SECRET), frames,
                                                          torn_tail_allowed=False)
                     if entry.body.get("decides") == pending]
        self.assertEqual([(d["kind"], d["reason_class"]) for d in decisions], [("void", "preview_changed")])


class TerminalPromotion(TerminalRestoreFixture):
    def test_RL1m_promotion_recovers_durable_void_before_serving(self):
        pending, fields = self.precondition_failure()
        self.wait_standby()
        self.secondary.halt()
        self.lose_primary(lose_local=True)
        self.result(self.front("restore", "--fault-class", "node_loss", "--from", self.secondary.data,
                               "--kms", self.second_kms._path, "--mirror", self.mirror.root,
                               "--replica-log", self.service.endpoint))
        self.start()
        with self.client() as client:
            rid = client.call("status")["restore_unproven"]["restore_id"]
            self.assertEqual(self.attest(client, rid, "yes")["proof"], "proven")
            status = client.call("backup_status")
            self.assertTrue(status["configuration"]["replica_enabled"])
            self.assertEqual(status["replica_core"], "resynchronizing")
            with self.assertRaises(UpmsError) as blocked:
                client.call("delete_confirm", **fields)
            self.assertEqual((blocked.exception.code, blocked.exception.fields),
                             ("replica_unavailable", {"reason": "replacement_standby_required"}))
            self.service.stop()
            self.disable_restored_replica(client)
            self.terminal_result(client, pending, fields)


class TerminalPhysical(TerminalRestoreFixture):
    archive_wal = True

    def test_RL1m_physical_cut_holds_void_row_and_returns_original_preview(self):
        pending, fields = self.precondition_failure()
        repository = self.physical_repository()
        self.finish_physical_cut(repository)
        cut, = [p for p in repository.root.iterdir() if p.is_dir()]
        self.lose_primary(lose_local=False)
        self.result(self.front("restore", "--fault-class", "corruption", "--from", str(repository.root),
                               "--physical-id", cut.name, "--kms", self.second_kms._path,
                               "--replica-log", self.service.endpoint))
        self.start()
        with self.client() as client:
            self.disable_restored_replica(client)
            self.terminal_result(client, pending, fields)


class VoidedHistoricalCut(TerminalRestoreFixture):
    def test_RL1k_l_voided_deletion_and_correction_never_apply_to_earlier_archive(self):
        self.enable()
        correction_target = self.capture()["result"]["result"]["revision_id"]
        logical = self.sql("SELECT logical_id FROM canonical.record WHERE revision_id = %s", (correction_target,))[0][0]
        source, kit = self.make_archive()
        pending, fields = self.precondition_failure()
        self.inst.replica.hook = lambda _: None
        decisions = self.inst.logged.resolve_unresolved()
        self.assertIn((pending, "void"), decisions)
        before = self.send("delete_confirm", **fields)
        self.assertEqual(json.loads(before["envelope"])["error"]["error"], "preview_changed")
        self.assertIn("confirmation_token", json.loads(before["result"]))

        new_revision = new_id()
        request = {"request_id": new_id(), "target_revision": correction_target, "replacement": "Synthetic edit."}

        def competing_revision(point):
            if point == "replica.before_canonical":
                def write(txn):
                    txn.insert("record", {"revision_id": new_revision, "logical_id": logical,
                                          "schema_version": 1, "kind": "event", "source_classes": ["R"],
                                          "home_scope": self.ids["scope"], "owner": self.ids["owner"],
                                          "prior_revision": correction_target})
                self.inst.committer.internal(write)
        self.inst.replica.hook = competing_revision
        original = self.send("correct", **request)
        self.assertEqual(json.loads(original["envelope"])["error"]["error"], "revision_conflict")
        self.lose_primary(lose_local=True)
        rid = self.stage_archive(source, kit)
        with self.client() as client:
            self.assertEqual(self.attest(client, rid, "yes")["proof"], "proven")
            self.assertTrue(client.call("backup_status")["configuration"]["replica_enabled"])
            with self.assertRaises(UpmsError) as blocked:
                client.call("delete_confirm", **fields)
            self.assertEqual(blocked.exception.code, "replica_unavailable")
            self.assertEqual(blocked.exception.fields["reason"], "replacement_standby_required")
            self.disable_restored_replica(client)
            self.assertEqual(client.call("backup_status")["mode"], "archive")
            retry = released(client, client.call("delete_confirm", **fields))
            self.assertEqual(retry["error"], "preview_changed")
            self.assertEqual(retry["result_missing_since_restore"], rid)
            correction = released(client, client.call("correct", **request))
            self.assertEqual(correction["error"], "revision_conflict")
            self.assertEqual(correction["result_missing_since_restore"], rid)
            self.assertEqual(correction["identities"]["current_revision"], new_revision)
        self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.deletion"), [(0,)])
        self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.control WHERE control_kind = 'correction'"),
                         [(0,)])
        self.assertEqual(self.sql_target("SELECT revision_id FROM canonical.record WHERE logical_id = %s",
                                         (logical,)), [(correction_target,)])


class PreviewReferenceRestoreBase(ReplicaArchiveContinuityBase):
    session_binding = "per_session"
    task = '"' * 29 + "x"

    def setUp(self):
        self.tokenizer_path = refsize.default_path(os.environ.get("UPMS_TOKENIZER_DIR", "/nonexistent"))
        if not os.path.isfile(self.tokenizer_path):
            self.skipTest("requires the pinned reference tokenizer")
        super().setUp()
        self.inst.delivery.sizer = refsize.ReferenceTokens(self.tokenizer_path)
        self.assertEqual(self.inst.delivery.sizer.count(json.dumps(self.task)), 32)

    def child_env(self):
        env = super().child_env()
        env.pop("UPMS_TEST_SIZER", None)
        return env

    def start(self):
        tokenizer = Path(refsize.default_path(self.product_cfg.data_dir))
        tokenizer.parent.mkdir(exist_ok=True)
        shutil.copyfile(self.tokenizer_path, tokenizer)
        super().start()


class PreviewReferenceRestore(PreviewReferenceRestoreBase):
    """Q3-9(j1–j3) through archive restore, credential rotation and a surviving log."""

    def test_RF1_j_proven_restore_releases_surviving_preview_and_refuses_missing(self):
        self.enable()
        task = self.task
        session_args = {"session_key": "preview-fixture", "integration": {"name": "fixture", "build": "1"}}
        agent = self.connection("mcp")
        opened = self.call("session_open", conn=agent, request_id=new_id(), **session_args)["result"]
        session = opened["result"]["session_id"]

        def note():
            return json.loads(self.send("save_note", conn=agent, request_id=new_id(),
                                       declarations=[{"kind": "none"}], text="Synthetic preview fixture.")["envelope"]
                              )["result"]["revision_id"]

        targets = [note() for _ in range(20)]
        note()
        before = self.send("delete_preview", conn=agent, request_id=new_id(), targets=targets,
                           task_ref=task, max_content=650)
        first = json.loads(before["result"])
        self.assertIn("continuation_token", first)
        old_owner = credentials.read_credential(self.places().path("owner"))
        old_service = credentials.read_credential(self.places().path("mcp"))
        source, kit = self.make_archive()
        original = self.send("delete_preview", conn=agent, request_id=new_id(),
                             targets={"plan": {"scope": self.ids["scope"]}}, task_ref=task)
        token = json.loads(original["result"])["confirmation_token"]

        def change_after_prepare(point):
            if point == "replica.before_canonical":
                note()

        self.inst.replica.hook = change_after_prepare
        fresh = self.send("delete_confirm", conn=agent, request_id=new_id(), confirmation_token=token,
                          task_ref=task)
        self.inst.replica.hook = lambda _: None
        self.assertEqual(json.loads(fresh["envelope"])["error"], {"error": "preview_changed"})
        missing_ref = json.loads(fresh["result"])["result_id"]
        self.lose_primary(lose_local=True)
        rid = self.stage_archive(source, kit)
        with self.client() as client:
            self.assertEqual(self.attest(client, rid, "yes")["proof"], "proven")
            self.disable_restored_replica(client)

        self.assertFalse(credentials.read_credential(self.places().path("owner")) == old_owner)
        self.assertFalse(credentials.read_credential(self.places().path("mcp")) == old_service)
        with self.assertRaises(UpmsError) as error:
            with Client(self.product_cfg.socket, old_owner, old_service):
                self.fail("old credentials authenticated")
        self.assertEqual(error.exception.code, "unauthenticated")
        self.assertEqual(self.sql_target("SELECT missing_since_restore FROM canonical.result_record WHERE result_id = %s",
                                         (missing_ref,)), [(rid,)])
        self.assertEqual(self.sql_target("SELECT session_key_hmac IS NOT NULL AND ended_by_restore IS NULL"
                                         " FROM canonical.session WHERE session_id = %s", (session,)), [(True,)])
        with self.client("mcp") as client:
            resumed = client.call("session_open", request_id=new_id(), **session_args)["result"]
            self.assertTrue(resumed["resumed"])
            self.assertTrue(resumed["session_id"] == session)
            missing = released(client, client.call("delete_preview", preview_ref=missing_ref, task_ref=task))
            self.assertEqual(missing, {"error": "not_found_or_unauthorized"})
            fields = {"preview_ref": first["result_id"], "task_ref": task, "max_content": 650}
            seen = []
            for n in range(20):
                page = released(client, client.call("delete_preview", **fields))
                self.assertEqual(page.get("status"), "preview")
                seen.extend(row["revision_id"] for row in page["items"])
                if "continuation_token" not in page:
                    self.assertGreater(n, 0)
                    self.assertIn("confirmation_token", page)
                    break
                self.assertNotIn("confirmation_token", page)
                fields["continuation_token"] = page["continuation_token"]
            else:
                self.fail("restored preview did not complete")
            self.assertTrue(seen == sorted(targets))


class PreviewReferenceContained(PreviewReferenceRestoreBase):
    """Q3-9(j4) after acknowledging an unproven restore and before scope review."""

    def test_RF1_j_unproven_restore_refuses_before_scope_review(self):
        self.enable()
        who = self.connection("mcp")
        session_args = {"session_key": "contained-preview", "integration": {"name": "fixture", "build": "1"}}
        session = self.call("session_open", conn=who, request_id=new_id(), **session_args)["result"]["result"]
        note = self.send("save_note", conn=who, request_id=new_id(),
                         declarations=[{"kind": "none"}], text="Synthetic preview fixture.")
        target = json.loads(note["envelope"])["result"]["revision_id"]
        task = self.task
        preview = json.loads(self.send("delete_preview", conn=who, request_id=new_id(),
                                      targets=[target], task_ref=task)["result"])
        source, kit = self.make_archive()
        self.lose_primary(lose_local=True)
        rid = self.stage_archive(source, kit)
        with self.client() as client:
            opened = client.call("restore_acknowledge", **self.authorization(), restore_id=rid, confirmed=True)
            self.assertEqual(opened["proof"], "unproven_acknowledged")
            self.disable_restored_replica(client)
        with self.client("mcp") as client:
            current = client.call("session_open", request_id=new_id(), **session_args)["result"]
            self.assertFalse(current.get("resumed", False))
            self.assertTrue(current["session_id"] != session["session_id"])
            for ref in (preview["result_id"], new_id()):
                refused = released(client, client.call("delete_preview", preview_ref=ref, task_ref=task))
                self.assertEqual(refused, {"error": "not_found_or_unauthorized"})
            refused = released(client, client.call("delete_preview", targets=[target],
                                                   request_id=new_id(), task_ref=task))
            self.assertEqual(refused, {"error": "scope_contained", "restore_id": rid})


class RestoreVersusRestart(ReplicaRecoveryCommands):
    def test_RL1n_restore_contains_undecided_entries_that_normal_restart_resolves(self):
        self.enable()
        self.assertIn("result", self.capture())
        source, kit = self.make_archive()
        fail = delivery.Failpoints({"replica.before_canonical": "fail"})
        self.inst.replica.hook = fail.hit
        requests = [self.narrow(1, 1 << 25), self.narrow(1, 1 << 24)]
        positions = []
        for request in requests:
            with self.assertRaises(delivery._Injected):
                self.call("set_scope_config", **request)
            positions.append(self.inst.logged.log.head)
        self.assertEqual(len(fail.fired), 2)
        self.assertEqual(self.inst.logged.log.local.frames(), self.inst.replica.log_copy.frames())
        # Both trajectories start from the same authenticated log prefix, with independent
        # log-copy services so the restoration cannot write to the ordinary restart's copy.
        original = Path(self.cfg.data_dir)
        intact_data = Path(self.root) / "intact-data"
        shutil.copytree(original, intact_data)
        places = self.places()
        intact_secrets = {name: credentials.read_credential(places.path(name)) for name in places.places()}
        service_root = Path(self.root) / "restore-copy"
        service_root.mkdir(mode=0o700)
        surviving_copy = Service(str(service_root))
        self.addCleanup(surviving_copy.stop)
        surviving_copy.start()
        surviving_copy.server.copy.replace_from(1, self.service.server.copy.frames())

        self.lose_primary(lose_local=True)
        rid = self.stage_archive(source, kit, endpoint=surviving_copy.endpoint)
        with self.client() as client:
            self.assertEqual(self.attest(client, rid, "yes")["proof"], "proven")
        self.assertEqual(self.sql_target("SELECT unresolved_entries FROM canonical.restore_record"), [(positions,)])
        from upms.crypto import LocalKeyStore

        key = LocalKeyStore(self.product_cfg.key_store).get_secret(restore.LOG_KEY_SECRET)
        entries = restore._chain(key, Path(self.product_cfg.local_log).read_bytes(), torn_tail_allowed=False)
        self.assertFalse(any(entry.body.get("decides") in positions for entry in entries))

        self.stop()
        shutil.rmtree(original)
        intact_data.rename(original)
        for name, value in intact_secrets.items():
            path = places.path(name)
            os.unlink(path)
            credentials._write_secret(path, value)
        self.primary.resume()
        self.start_instance()
        outcomes = self.inst.logged.log.resolved()
        self.assertEqual([outcomes[p].body["kind"] for p in positions], ["commit", "void"])
        self.assertEqual(outcomes[positions[-1]].body["reason_class"], "revision_changed")
        self.assertEqual(self.call("set_scope_config", **requests[-1])["result"]["outcome"], "void")
