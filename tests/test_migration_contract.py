"""The migration and serving contract as processes (proposals 0.2 and 0.3, M1 to M5, M7 to M9; Sol's
reviews of 0.1 and 0.2, F-S16CM5-01 to -05 and F-S16CM6-01 to -03, -06).

Each test provisions its own instance with ``upms init`` and drives the real commands:

* admission refuses at once and changes nothing: ``instance_busy`` while ``upmsd`` serves,
  ``cluster_running`` while the cluster runs on its service socket (M2);
* the upgrade's isolated server listens on a private socket whose ``hba_file`` admits the bootstrap
  superuser and rejects ``upms_core``, ``upms_worker`` and ``upms_backup`` at authentication; the
  service socket is gone; ``upmsd`` refuses with ``maintenance`` and a worker cannot start (M1, M4);
* the upgrade killed with its server running (in maintenance), and killed inside a migration's
  transaction (interrupted): ``upmsd`` refuses in each state, and running the upgrade again stops the
  leftover server, applies the pending migration, validates, stops and reports (M3, M7);
* a real pending migration (45) on genuine predecessor grants: the worker is refused as
  ``registry_unreadable`` and ``upmsd`` as ``migration_pending`` before the upgrade, and both serve
  after it (M4; F-S16CM5-05);
* the cluster stopped under a serving ``upmsd``: it exits with the fenced status (M5);
* a worker session opened on a restarted server fences the worker, and ``--once`` exits with the
  fenced status when its serving session is lost after its last job (M4, M5).
"""
from __future__ import annotations

import getpass
import json
import os
import select
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

import psycopg
from psycopg.conninfo import make_conninfo

import upms
from upms import cli as upms_cli, config, daemon, worker
from upms.db import migrate
from upms.errors import UpmsError

PG_BIN = os.environ.get("UPMS_PG_BIN")
SERVICE_ROLES = ("upms_core", "upms_worker", "upms_backup")


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN is not set")
class UpgradeCase(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="uu", dir="/tmp")
        # The package under test, as imported (a mutant run puts its copy first on the path).
        self.src = os.path.dirname(os.path.dirname(os.path.abspath(upms.__file__)))
        self.path = upms_cli.init(
            data_dir=os.path.join(self.root, "d"), config_dir=os.path.join(self.root, "c"),
            runtime_dir=os.path.join(self.root, "r"), pg_bin=PG_BIN, allocation_bytes=4 << 30)
        self.cfg = config.load(self.path)
        self.runtime = os.path.dirname(self.cfg.socket)
        self.addCleanup(self._cleanup)

    def _cleanup(self):
        subprocess.run([os.path.join(PG_BIN, "pg_ctl"), "-D", self.cfg.pg_data, "-m", "immediate", "stop"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        shutil.rmtree(self.root, ignore_errors=True)

    # ------------------------------------------------------------------ processes
    def entry(self, module):
        return [sys.executable, "-I", "-c", f"import sys; sys.path.insert(0, {self.src!r}); "
                f"from upms.{module} import main; raise SystemExit(main(sys.argv[1:]))"]

    def cli(self, *args, failpoints=None):
        env = dict(os.environ, UPMS_TEST_FAILPOINTS=failpoints) if failpoints else dict(os.environ)
        return subprocess.run([*self.entry("cli"), "--config", self.path, *args], env=env,
                              capture_output=True, text=True, timeout=180)

    def held_upgrade(self, failpoint):
        """``upms upgrade`` held at ``failpoint``, once it has said so."""
        proc = subprocess.Popen([*self.entry("cli"), "--config", self.path, "upgrade"],
                                env=dict(os.environ, UPMS_TEST_FAILPOINTS=f"{failpoint}=hold"),
                                stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        seen, deadline = "", time.monotonic() + 120
        while f"upms: failpoint {failpoint}" not in seen:
            if proc.poll() is not None or time.monotonic() > deadline:
                proc.kill()
                self.fail(f"the upgrade never reached {failpoint}: {seen}{proc.stderr.read()}")
            if select.select([proc.stderr], [], [], 1)[0]:
                seen += proc.stderr.readline()
        return proc

    def crash(self, proc):
        proc.kill()                                          # SIGKILL: no cleanup runs
        proc.wait(30)
        proc.stderr.close()

    def serve(self):
        proc = subprocess.Popen([*self.entry("daemon"), "--config", self.path], env=dict(os.environ),
                                stderr=subprocess.PIPE, text=True)
        for _ in range(400):
            if os.path.exists(self.cfg.socket) or proc.poll() is not None:
                break
            time.sleep(0.05)
        return proc

    def refused_start(self):
        """A ``upmsd`` start that must be refused: its status and standard error."""
        proc = self.serve()
        try:
            status = proc.wait(60)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait(30)
        err = proc.stderr.read()
        proc.stderr.close()
        return status, err

    def stop(self, proc):
        if proc.poll() is None:
            proc.terminate()
            proc.wait(30)
        err = proc.stderr.read()
        proc.stderr.close()
        return err

    def worker_once(self):
        return subprocess.run([*self.entry("worker"), "--config", self.path, "--once"], env=dict(os.environ),
                              capture_output=True, text=True, timeout=180)

    # ------------------------------------------------------------------ state
    def superuser(self, host=None):
        return psycopg.connect(make_conninfo(host=host or self.cfg.pg_socket_dir, dbname=self.cfg.database,
                                             user=getpass.getuser()), autocommit=True)

    def state(self):
        """What a refusal must leave unchanged: the registry and the database's permissions."""
        with self.superuser() as c:
            return (c.execute("SELECT version, digest, state FROM upms_migration.record ORDER BY version").fetchall(),
                    c.execute("SELECT datacl::text FROM pg_database WHERE datname = current_database()").fetchone())

    def leftovers(self):
        return sorted(n for n in os.listdir(self.runtime) if n.startswith("upgrade-"))

    def assert_published(self, done, applied):
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(json.loads(done.stdout), {"applied": applied, "resumed": [], "version": migrate.CODE_VERSION})
        self.assertFalse(daemon.pg_running(self.cfg))
        self.assertEqual(self.leftovers(), [])
        self.assertIsNone(daemon.read_launch_record(self.cfg))        # published: no record (M7)

    # ------------------------------------------------------------------ tests
    def test_refusals_change_nothing_and_the_isolated_server_admits_only_the_superuser(self):
        proc = self.serve()
        try:
            self.assertIsNone(proc.poll(), proc.stderr.read() if proc.poll() is not None else "")
            before = self.state()
            busy = self.cli("upgrade")
            self.assertEqual(busy.returncode, 3, busy.stderr)
            self.assertIn("upgrade refused", busy.stderr)
            self.assertIn('"reason": "instance_busy"', busy.stderr)
            self.assertEqual(self.state(), before)
            self.assertEqual(daemon.pg_listening_socket(self.cfg), self.cfg.pg_socket_dir)
        finally:
            self.stop(proc)
        self.assertFalse(daemon.pg_running(self.cfg))        # upmsd stopped the cluster it started
        daemon.pg_start(self.cfg)
        before = self.state()
        running = self.cli("upgrade")
        self.assertEqual(running.returncode, 3, running.stderr)
        self.assertIn('"reason": "cluster_running"', running.stderr)
        self.assertEqual(self.state(), before)
        self.assertEqual(daemon.pg_listening_socket(self.cfg), self.cfg.pg_socket_dir)
        self.assertEqual(self.leftovers(), [])
        daemon.pg_stop(self.cfg)

        held = self.held_upgrade("upgrade.after_maintenance_start")
        try:
            private = daemon.pg_listening_socket(self.cfg)
            self.assertEqual(os.path.dirname(private), self.runtime)
            self.assertTrue(os.path.basename(private).startswith("upgrade-"))
            self.assertFalse(os.path.exists(os.path.join(self.cfg.pg_socket_dir, ".s.PGSQL.5432")))
            for role in SERVICE_ROLES:
                for host in (private, self.cfg.pg_socket_dir):
                    with self.subTest(role=role, socket="private" if host == private else "service"), \
                            self.assertRaises(psycopg.OperationalError) as refused:
                        psycopg.connect(make_conninfo(host=host, dbname=self.cfg.database, user=role)).close()
                    # Which failure: the private server rejects at authentication (no hba line); the
                    # service socket does not exist (F-S16CM6-06).
                    self.assertIn("pg_hba.conf" if host == private else "No such file or directory",
                                  str(refused.exception))
            with self.assertRaises(psycopg.OperationalError) as replication:   # no replication rule
                psycopg.connect(make_conninfo(host=private, dbname=self.cfg.database, user=getpass.getuser(),
                                              replication="true")).close()
            self.assertIn("pg_hba.conf", str(replication.exception))
            with self.superuser(private) as c:
                self.assertEqual(c.execute("SELECT 1").fetchone(), (1,))
            record = daemon.read_launch_record(self.cfg)       # the launch record owns this server (M3)
            self.assertEqual((record["socket_dir"], record["pid"]),
                             (private, daemon.postmaster_identity(self.cfg)["pid"]))
            # While the upgrade runs it holds the runtime lock, which refuses upmsd first.
            status, err = self.refused_start()
            self.assertEqual(status, 3, err)
            self.assertIn("startup_refused code=restore_incomplete step=prepare reason=instance_running", err)
            once = self.worker_once()
            self.assertEqual(once.returncode, 1, once.stderr)
            self.assertEqual(daemon.pg_listening_socket(self.cfg), private)
        finally:
            self.crash(held)
        # Killed with its server running: the instance stays in maintenance (M7).
        self.assertTrue(daemon.pg_running(self.cfg))
        self.assertEqual(daemon.pg_listening_socket(self.cfg), private)
        status, err = self.refused_start()
        self.assertEqual(status, 3, err)
        self.assertIn("startup_refused code=schema_unsupported reason=maintenance", err)
        # Running it again stops the leftover server, validates and publishes.
        self.assert_published(self.cli("upgrade"), [])
        proc = self.serve()
        try:
            added = self.cli("add", "after the upgrade")
            self.assertEqual(added.returncode, 0, added.stderr)
            # The server stops under a serving upmsd: it exits with the fenced status (M5).
            subprocess.run([os.path.join(PG_BIN, "pg_ctl"), "-D", self.cfg.pg_data, "-w", "-m", "fast", "stop"],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            self.assertEqual(proc.wait(60), daemon.FENCED_EXIT)
        finally:
            err = self.stop(proc)
        self.assertIn("fenced", err)

    def test_a_pending_migration_on_predecessor_grants_and_a_crash_inside_it(self):
        daemon.pg_start(self.cfg)
        with self.superuser() as c:                          # schema 44, as migration 45 found it
            c.execute("REVOKE SELECT ON upms_migration.record FROM upms_worker")
            c.execute("REVOKE USAGE ON SCHEMA upms_migration FROM upms_worker")
            c.execute("DELETE FROM upms_migration.record WHERE version = 45")
        once = self.worker_once()
        self.assertEqual(once.returncode, 3, once.stderr)
        self.assertIn("startup_refused code=schema_unsupported reason=registry_unreadable", once.stderr)
        status, err = self.refused_start()
        self.assertEqual(status, 3, err)
        self.assertIn("startup_refused code=schema_unsupported reason=migration_pending", err)
        self.assertTrue(daemon.pg_running(self.cfg))         # upmsd did not start it, so leaves it
        daemon.pg_stop(self.cfg)
        # Killed inside migration 45's transaction: nothing of it commits (M7, interrupted).
        self.crash(self.held_upgrade("migration.mid_batch"))
        record = daemon.read_launch_record(self.cfg)          # the owned server is still up (M7)
        with self.superuser(record["socket_dir"]) as c:       # rolled back: schema 44, as before
            self.assertEqual(c.execute("SELECT count(*) FROM upms_migration.record WHERE version = 45").fetchone(), (0,))
            self.assertEqual(c.execute("SELECT has_table_privilege('upms_worker', 'upms_migration.record', 'SELECT')")
                             .fetchone(), (False,))
        status, err = self.refused_start()
        self.assertEqual(status, 3, err)
        self.assertIn("reason=maintenance", err)
        self.assert_published(self.cli("upgrade"), [45])
        daemon.pg_start(self.cfg)
        with self.superuser() as c:
            self.assertEqual(c.execute("SELECT state FROM upms_migration.record WHERE version = 45").fetchone(),
                             ("applied",))
            self.assertTrue(c.execute("SELECT has_schema_privilege('upms_worker', 'upms_migration', 'USAGE')")
                            .fetchone()[0])
        daemon.pg_stop(self.cfg)
        proc = self.serve()
        try:
            self.assertIsNone(proc.poll())
            once = self.worker_once()
            self.assertEqual(once.returncode, 0, once.stderr)
        finally:
            self.stop(proc)

    def test_a_worker_session_on_a_later_server_fences_and_once_reports_a_late_loss(self):
        daemon.pg_start(self.cfg)
        guard = worker.Guard(self.cfg.worker_conninfo())
        try:
            w = worker.Worker(self.cfg.tenant, self.cfg.worker_conninfo(), None, None, guard=guard)
            w.connect().close()
            daemon.pg_stop(self.cfg)
            daemon.pg_start(self.cfg)                        # a later server (as after an upgrade)
            with self.assertRaises(worker.Fenced):
                w.connect()                                  # its session opened, then refused (M4)
            self.assertTrue(guard.lost)
        finally:
            guard.close()

        def lanes(cfg, lane, **kwargs):
            if lane == "sweep":                              # after the last job's checks
                with self.superuser() as c:
                    c.execute("SELECT pg_terminate_backend(pid, 5000) FROM pg_stat_activity"
                              " WHERE usename = 'upms_worker'")
            return True
        with patch.object(worker, "_serve_lane", lanes), patch.object(worker, "disable_dumps", lambda: None):
            self.assertEqual(worker.main(["--config", self.path, "--once"]), worker.FENCED_EXIT)

    # ------------------------------------------------------------------ contract 0.3
    def refused(self, done, reason):
        self.assertEqual(done.returncode, 3, done.stderr)
        self.assertIn("upgrade refused", done.stderr)
        self.assertIn(f'"reason": "{reason}"', done.stderr)

    def test_an_upgrade_stops_only_a_server_its_launch_record_owns(self):
        """F-S16CM6-01: a server on another socket, or one a record does not match, is refused and left
        running; nothing is written but the lease (M2, M3)."""
        other = tempfile.mkdtemp(prefix="o", dir=self.root)
        os.chmod(other, 0o700)
        subprocess.run([os.path.join(PG_BIN, "pg_ctl"), "-D", self.cfg.pg_data, "-w", "-o",
                        f"-c listen_addresses='' -c unix_socket_directories={other}", "-l",
                        os.path.join(self.root, "other.log"), "start"], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        before = self.state_at(other)
        status, err = self.refused_start()                   # no record, another socket: still refused (M4)
        self.assertEqual(status, 3, err)
        self.assertIn("startup_refused code=schema_unsupported reason=maintenance", err)
        self.refused(self.cli("upgrade"), "cluster_running")
        ident = daemon.postmaster_identity(self.cfg)
        self.assertEqual((ident["socket"], ident["status"]), (other, "ready"))
        for record in ({"pg_data": os.path.realpath(self.cfg.pg_data), "socket_dir": os.path.join(self.runtime, "upgrade-x")},
                       {"pg_data": os.path.realpath(self.cfg.pg_data), "socket_dir": other, "pid": "1", "start": "1"}):
            with self.subTest(record=record):
                daemon.write_launch_record(self.cfg, record)
                self.refused(self.cli("upgrade"), "cluster_running")
                self.assertEqual(daemon.read_launch_record(self.cfg), record)
                self.assertEqual(daemon.postmaster_identity(self.cfg), ident)     # still running, untouched
        self.assertEqual(self.state_at(other), before)
        daemon.remove_launch_record(self.cfg)
        daemon.pg_stop(self.cfg)
        self.assertEqual(self.leftovers(), [])

    def state_at(self, host):
        with self.superuser(host) as c:
            return (c.execute("SELECT version, digest, state FROM upms_migration.record ORDER BY version").fetchall(),
                    c.execute("SELECT datacl::text FROM pg_database WHERE datname = current_database()").fetchone())

    def test_an_unknown_status_and_a_synchronous_standby_are_refused(self):
        """F-S16CM6-02, -03: no run state from ``pg_ctl status``, and a configured synchronous standby
        (M9), are refused before anything starts."""
        os.chmod(self.cfg.pg_data, 0)
        try:
            self.refused(self.cli("upgrade"), "cluster_status_unknown")
        finally:
            os.chmod(self.cfg.pg_data, 0o700)
        auto = os.path.join(self.cfg.pg_data, "postgresql.auto.conf")
        with open(auto, encoding="utf-8") as f:
            kept = f.read()
        with open(auto, "a", encoding="utf-8") as f:
            f.write("synchronous_standby_names = 'FIRST 1 (upms_standby)'\n")
        try:
            self.refused(self.cli("upgrade"), "synchronous_replica")
            self.assertFalse(daemon.pg_running(self.cfg))
            self.assertIsNone(daemon.read_launch_record(self.cfg))
            self.assertEqual(self.leftovers(), [])
        finally:
            with open(auto, "w", encoding="utf-8") as f:
                f.write(kept)
        self.assert_published(self.cli("upgrade"), [])

    def test_an_unverified_stop_keeps_the_launch_record_and_a_rerun_recovers(self):
        """F-S16CM6-03: a stop that cannot be verified reports ``unverified`` and keeps the private
        files and the record; ``upmsd`` refuses; a rerun proves ownership, stops and publishes."""
        with patch.object(daemon, "pg_stop_verified", return_value=False), self.assertRaises(UpmsError) as failed:
            upms_cli.upgrade(self.cfg)
        self.assertEqual({k: failed.exception.fields[k] for k in ("stage", "maintenance")},
                         {"stage": "stop", "maintenance": "unverified"})
        record = daemon.read_launch_record(self.cfg)
        self.assertEqual(self.leftovers(), [os.path.basename(record["socket_dir"])])
        self.assertTrue(daemon.owns_server(self.cfg, record, daemon.postmaster_identity(self.cfg)))
        status, err = self.refused_start()
        self.assertEqual(status, 3, err)
        self.assertIn("startup_refused code=schema_unsupported reason=maintenance", err)
        self.assert_published(self.cli("upgrade"), [])

    def test_crashes_after_the_launch_record_and_after_validation_recover(self):
        """M7: killed after writing the record (no server yet), and after validation (the owned server
        still running): ``upmsd`` refuses on the record each time, and a rerun publishes."""
        for failpoint, running in (("upgrade.after_launch_record", False), ("upgrade.after_validation", True)):
            with self.subTest(failpoint=failpoint):
                self.crash(self.held_upgrade(failpoint))
                self.assertIsNotNone(daemon.read_launch_record(self.cfg))
                self.assertEqual(daemon.pg_running(self.cfg), running)
                status, err = self.refused_start()
                self.assertEqual(status, 3, err)
                self.assertIn("startup_refused code=schema_unsupported reason=maintenance", err)
                self.assert_published(self.cli("upgrade"), [])

    def test_a_private_socket_path_over_the_limit_is_refused_before_anything_is_written(self):
        """F-S16CM6-03: the private socket's path is checked against the Unix limit before the record."""
        with patch.object(upms_cli, "UNIX_PATH_MAX", 20), self.assertRaises(UpmsError) as refused:
            upms_cli.upgrade(self.cfg)
        self.assertEqual(refused.exception.to_dict(), {"error": "unsupported_in_slice", "reason": "socket_path"})
        self.assertIsNone(daemon.read_launch_record(self.cfg))
        self.assertEqual(self.leftovers(), [])
        self.assertFalse(daemon.pg_running(self.cfg))


class Ownership(unittest.TestCase):
    """``owns_server`` as a pure decision (contract 0.3, M3): a server still starting, with no socket
    bound, or on another socket, or another PID, is not owned."""

    def test_only_a_ready_server_on_the_record_socket_with_its_identity_is_owned(self):
        cfg = type("Cfg", (), {"pg_data": "/fixture/pg"})()
        record = {"pg_data": "/fixture/pg", "socket_dir": "/run/upms/upgrade-abc"}
        ready = {"pid": "41", "data": "/fixture/pg", "start": "100", "socket": "/run/upms/upgrade-abc", "status": "ready"}
        self.assertTrue(daemon.owns_server(cfg, record, ready))
        self.assertTrue(daemon.owns_server(cfg, {**record, "pid": "41", "start": "100"}, ready))
        for ident in ({**ready, "status": "starting", "socket": ""}, {**ready, "status": "starting"},
                      {**ready, "status": "stopping"}, {**ready, "socket": "/run/upms/pg"},
                      {**ready, "data": "/other/pg"}, None):
            with self.subTest(ident=ident):
                self.assertFalse(daemon.owns_server(cfg, record, ident))
        self.assertFalse(daemon.owns_server(cfg, {**record, "pid": "42", "start": "100"}, ready))
        self.assertFalse(daemon.owns_server(cfg, {**record, "start": "99", "pid": "41"}, ready))
        self.assertFalse(daemon.owns_server(cfg, {}, ready))
        self.assertFalse(daemon.owns_server(cfg, None, ready))
