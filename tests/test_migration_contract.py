"""The migration and serving contract as processes (proposal 0.4, M1 to M5, M7 to M9; Sol's reviews
F-S16CM5-01 to -05, F-S16CM6-01 to -06 and F-S16CM7-01 to -07).

Each test provisions its own instance with ``upms init`` and drives the real commands, the real
PostgreSQL and, in ``LiveSocket``, the real daemon, client and MCP adapter over its socket:

* admission refuses at once and changes nothing (M2), and a server that is not the upgrade's child is
  never stopped, whatever the launch record says (M3);
* the isolated server admits only the bootstrap superuser (M1), is the upgrade's child, ends when the
  upgrade is killed, and holds the runtime lock until its last process has gone (F11, F12);
* the upgrade of a current instance killed at each cut, a stop that cannot be verified, and a private
  directory that cannot be removed leave nothing that a rerun does not settle (Amendment 8: without a mark
  the registry alone decides); an interrupted migration is in ``test_upgrade_one_transaction.py``;
* sessions take no libpq default and are refused when their peer is another server (M1);
* a synchronous standby in any configuration source or on the last start's command line is refused, and
  a file changed during the migration has no effect on it (M9);
* a loss at each cut of a release, observed as the adapter's bytes and the durable right (M5).
"""
from __future__ import annotations

import dataclasses
import fcntl
import getpass
import json
import os
import select
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import threading
import unittest
from contextlib import ExitStack
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import psycopg
from psycopg import sql
from psycopg.conninfo import make_conninfo

import upms
from upms import cli as upms_cli, config, credentials, daemon, delivery, mcp, release, restore, restore_command
from upms import upgrade, upgrade_custody, worker
from upms.client import Client
from upms.db import migrate
from upms.errors import UpmsError
from upms.ids import new_id

from .fixture_host import isolated_entry
from .test_skeleton import SIZER

PG_BIN = os.environ.get("UPMS_PG_BIN")
SERVICE_ROLES = ("upms_core", "upms_worker", "upms_backup")


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN is not set")
class UpgradeCase(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="uu")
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
        return [sys.executable, "-I", "-c", isolated_entry(self.src, module)]

    def cli(self, *args, **env):
        env = dict(os.environ, **env)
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
        """SIGKILL the upgrade: none of its own cleanup runs. Its server ends by itself (F11)."""
        proc.kill()
        proc.wait(30)
        proc.stderr.close()
        self.await_lock()
        self.assertEqual(self.status(), 3)

    def lock_free(self):
        with open(self.cfg.socket + ".lease", "rb+") as lease:
            try:
                fcntl.flock(lease, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                return False
            return True

    def await_lock(self):
        deadline = time.monotonic() + 60
        while not self.lock_free():
            self.assertLess(time.monotonic(), deadline, "a process of the ended upgrade still holds the lock")
            time.sleep(0.02)

    def status(self):
        return subprocess.run([os.path.join(PG_BIN, "pg_ctl"), "-D", self.cfg.pg_data, "status"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode

    def postmaster(self):
        """The running server's PID, start time and first socket directory, as ``postmaster.pid`` has them."""
        with open(os.path.join(self.cfg.pg_data, "postmaster.pid")) as f:
            lines = f.read().splitlines()
        return int(lines[0]), lines[2], lines[4]

    def refused_maintenance(self):
        status, err = self.refused_start()
        self.assertIn("startup_refused code=schema_unsupported reason=maintenance", err)
        self.assertEqual(status, 3)

    def append(self, name, text):
        """Add lines to one of the cluster's configuration files; undone at the end of the test."""
        path = os.path.join(self.cfg.pg_data, name)
        kept = None
        if os.path.exists(path):
            with open(path, "rb") as f:
                kept = f.read()

        def undo():
            if kept is None:
                os.unlink(path)
            else:
                with open(path, "wb") as f:
                    f.write(kept)
        with open(path, "a") as f:
            f.write(text)
        return undo

    def serve(self):
        proc = subprocess.Popen([*self.entry("daemon"), "--config", self.path],
                                env={**os.environ, "UPMS_TEST_SIZER": "stand-in"},
                                stderr=subprocess.PIPE, text=True)
        for _ in range(400):
            if os.path.exists(self.cfg.socket) or proc.poll() is not None:
                break
            time.sleep(0.05)
        return proc

    def refused_start(self):
        """A ``upmsd`` start that must be refused: its status (None if it served) and standard error."""
        proc = self.serve()
        try:
            status = proc.wait(60)
        except subprocess.TimeoutExpired:
            status = None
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
        self.assertEqual(json.loads(done.stdout), {"applied": applied, "resumed": [], "state": "current",
                                                   "version": migrate.CODE_VERSION})
        self.assert_nothing_left()

    def assert_nothing_left(self):
        self.assertEqual(self.status(), 3)
        self.assertEqual(self.leftovers(), [])
        self.assertIsNone(daemon.read_launch_record(self.cfg))        # no attempt pending (M7)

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
        self.assertIn('"reason": "instance_busy"', running.stderr)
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
            # The server is the upgrade's own child (F10). While it runs, the lock refuses upmsd first.
            server, _, _ = self.postmaster()
            with open(f"/proc/{server}/stat") as f:
                self.assertEqual(int(f.read().rpartition(")")[2].split()[1]), held.pid)
            status, err = self.refused_start()
            self.assertEqual(status, 3, err)
            self.assertIn("startup_refused code=restore_incomplete step=prepare reason=instance_running", err)
            once = self.worker_once()
            self.assertEqual(once.returncode, 1, once.stderr)
            self.assertEqual(self.postmaster()[0], server)
            # The upgrade is killed while its server cannot act: the inherited lock still refuses both.
            os.kill(server, signal.SIGSTOP)
            try:
                held.kill()
                held.wait(30)
                self.refused(self.cli("upgrade"), "instance_busy")
                status, err = self.refused_start()
                self.assertEqual(status, 3, err)
                self.assertIn("reason=instance_running", err)
            finally:
                os.kill(server, signal.SIGCONT)
        except BaseException:                                # keep the failure: no assertion in the teardown
            held.kill()
            held.wait(30)
            held.stderr.close()
            raise
        self.crash(held)                                     # ... and then the server ends by itself
        self.assertIsNone(daemon.read_launch_record(self.cfg))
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

    def test_a_pending_migration_refuses_without_the_recovery_key(self):
        daemon.pg_start(self.cfg)
        with self.superuser() as c:                          # the record of schema 44: no step runs before the refusal
            c.execute("REVOKE SELECT ON upms_migration.record FROM upms_worker")
            c.execute("REVOKE USAGE ON SCHEMA upms_migration FROM upms_worker")
            c.execute("ALTER TABLE upms_meta.restore_state DROP COLUMN proved_secondary")
            c.execute("DROP SEQUENCE upms_meta.archive_look_order")      # a step may not touch one that exists
            c.execute("DELETE FROM upms_migration.record WHERE version > 44")
        once = self.worker_once()
        self.assertEqual(once.returncode, 3, once.stderr)
        self.assertIn("startup_refused code=schema_unsupported reason=registry_unreadable", once.stderr)
        status, err = self.refused_start()
        self.assertEqual(status, 3, err)
        self.assertIn("startup_refused code=schema_unsupported reason=migration_pending", err)
        self.assertTrue(daemon.pg_running(self.cfg))         # upmsd did not start it, so leaves it
        daemon.pg_stop(self.cfg)
        done = self.cli("upgrade")
        self.assertEqual(done.returncode, 3, done.stderr)
        self.assertIn('"reason": "recovery_key_required"', done.stderr)
        self.assertIn('"maintenance": "stopped"', done.stderr)
        self.assert_nothing_left()
        daemon.pg_start(self.cfg)
        try:
            with self.superuser() as c:
                self.assertEqual(c.execute("SELECT count(*) FROM upms_migration.record WHERE version = 45")
                                 .fetchone(), (0,))
                self.assertEqual(c.execute("SELECT has_table_privilege('upms_worker', 'upms_migration.record', 'SELECT')")
                                 .fetchone(), (False,))
        finally:
            daemon.pg_stop(self.cfg)

    def earlier_record(self, phase):
        """What an earlier build left: its launch record and private directory."""
        directory = "upgrade-0badcafe"
        os.mkdir(os.path.join(self.runtime, directory), 0o700)
        fd = os.open(self.cfg.pg_data, os.O_RDONLY | os.O_DIRECTORY)
        try:
            server = upgrade.Server(self.cfg, fd)
            server.pin_stopped_cluster()
            record = {"version": 1, "cluster": server.cluster_identity(), "directory": directory, "phase": phase}
            server.close()
        finally:
            os.close(fd)
        daemon.write_launch_record(self.cfg, record)
        return record

    def test_started_intent_stays_in_custody_even_when_the_registry_is_current(self):
        record = self.earlier_record("migration_started")
        journal = os.path.join(self.cfg.data_dir, daemon.LAUNCH_RECORD)
        with open(journal, "rb") as f:
            original = f.read()
        residue = os.path.join(self.runtime, record["directory"], "fixture")
        with open(residue, "wb") as f:
            f.write(b"retain this attempt")
        self.refused(self.cli("upgrade"), "recovery_profile_unavailable")
        self.refused(self.cli("upgrade", "--abandon-prepared"), "migration_already_started")
        with open(journal, "rb") as f:
            self.assertEqual(f.read(), original)
        with open(residue, "rb") as f:
            self.assertEqual(f.read(), b"retain this attempt")
        self.assertEqual(self.status(), 3)
        self.refused_maintenance()

    def test_image_authority_alone_fences_when_local_projection_is_lost(self):
        def interrupt(mark):
            if mark == "image.after_prepared_authority":
                raise RuntimeError("fixture interruption")

        with ExitStack() as stack:
            lease = upgrade.take_upgrade_lease(self.cfg, stack)
            server = upgrade.Server(self.cfg, lease)
            stack.callback(server.close)
            server.admit()
            with self.assertRaisesRegex(RuntimeError, "fixture interruption"):
                upgrade._prepare_image_attempt(self.cfg, server, profile_digest="0" * 64, hit=interrupt)
            self.assertFalse(os.path.exists(server.directory))

        authority = Path(upgrade_custody.path(self.cfg))
        saved = authority.read_bytes()
        Path(self.cfg.data_dir, daemon.LAUNCH_RECORD).unlink()
        self.assertIsNone(daemon.read_launch_record(self.cfg))
        self.refused_maintenance()
        self.refused(self.cli("upgrade", "--abandon-prepared"), "maintenance")
        self.refused(self.cli("upgrade"), "maintenance")
        result = self.worker_once()
        self.assertEqual(result.returncode, 3, result.stderr)
        self.assertIn("startup_refused code=schema_unsupported reason=maintenance", result.stderr)
        self.assertEqual(authority.read_bytes(), saved)
        moved_socket = dataclasses.replace(self.cfg, socket=os.path.join(self.root, "other", "socket"))
        with self.assertRaises(UpmsError) as refused:
            upgrade_custody.require_absent(moved_socket)
        self.assertEqual(refused.exception.fields["reason"], "maintenance")
        self.assertEqual(self.status(), 3)

    def test_image_local_projection_fences_if_interrupted_before_authority(self):
        def interrupt(mark):
            if mark == "image.after_prepared_projection":
                raise RuntimeError("fixture interruption")

        with ExitStack() as stack:
            lease = upgrade.take_upgrade_lease(self.cfg, stack)
            server = upgrade.Server(self.cfg, lease)
            stack.callback(server.close)
            server.admit()
            with self.assertRaisesRegex(RuntimeError, "fixture interruption"):
                upgrade._prepare_image_attempt(self.cfg, server, profile_digest="0" * 64, hit=interrupt)
            record = daemon.read_launch_record(self.cfg)
            self.assertEqual(record["phase"], "prepared")
            self.assertFalse(os.path.exists(server.directory))
        self.assertFalse(Path(upgrade_custody.path(self.cfg)).exists())
        self.refused_maintenance()
        self.refused(self.cli("upgrade", "--abandon-prepared"), "maintenance_journal_invalid")
        self.refused(self.cli("upgrade"), "maintenance_journal_invalid")
        result = self.worker_once()
        self.assertEqual(result.returncode, 3, result.stderr)
        self.assertIn("startup_refused code=schema_unsupported reason=maintenance", result.stderr)
        self.assertEqual(daemon.read_launch_record(self.cfg), record)
        self.assertEqual(self.status(), 3)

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
        # The watch would end this process; the check before the report stands without it.
        with (patch.object(worker, "_serve_lane", lanes), patch.object(worker, "disable_dumps", lambda: None),
              patch.object(worker.Guard, "watch")):
            self.assertEqual(worker.main(["--config", self.path, "--once"]), worker.FENCED_EXIT)

    # ------------------------------------------------------------------ admission (M2, M4)
    def refused(self, done, reason):
        self.assertEqual(done.returncode, 3, done.stderr)
        self.assertIn("upgrade refused", done.stderr)
        self.assertIn(f'"reason": "{reason}"', done.stderr)

    def failed(self, stage, maintenance, hook, code="schema_unsupported"):
        """An in-process upgrade that fails after admission; the error's fields."""
        with self.assertRaises(UpmsError) as error:
            upgrade.upgrade(self.cfg, hook=hook)
        fields = error.exception.to_dict()
        self.assertEqual((fields["error"], fields["stage"], fields["maintenance"]), (code, stage, maintenance), fields)
        return fields

    def test_a_server_that_is_not_the_upgrades_child_is_never_stopped(self):
        """F-S16CM7-01: a server on another socket is refused and left running, with no launch record,
        with one that names its socket directory, and with one that cannot be read (M2, M3)."""
        other = os.path.join(self.runtime, "upgrade-0badcafe")   # even where an upgrade's server would be
        os.mkdir(other, 0o700)
        subprocess.run([os.path.join(PG_BIN, "pg_ctl"), "-D", self.cfg.pg_data, "-w", "-o",
                        f"-c listen_addresses='' -c unix_socket_directories={other}", "-l",
                        os.path.join(self.root, "other.log"), "start"], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        before, server = self.state_at(other), self.postmaster()
        self.refused_maintenance()                           # no record, another socket (M4)
        self.refused(self.cli("upgrade"), "instance_busy")
        record = os.path.join(self.cfg.data_dir, daemon.LAUNCH_RECORD)

        def named():
            daemon.write_launch_record(self.cfg, {"pg_data": os.path.realpath(self.cfg.pg_data), "directory": other})

        def garbage():
            os.unlink(record)
            with open(record, "w") as f:
                f.write("{")

        def link():
            os.unlink(record)
            os.symlink("/nonexistent", record)
        for write in (named, garbage, link):
            with self.subTest(record=write.__name__):
                write()
                before_record = os.lstat(record)
                self.refused(self.cli("upgrade"), "instance_busy")
                self.refused_maintenance()
                self.assertEqual(os.lstat(record).st_mtime_ns, before_record.st_mtime_ns)
                self.assertEqual(self.postmaster(), server)
        self.assertEqual(self.state_at(other), before)
        self.assertEqual(self.leftovers(), [os.path.basename(other)])
        daemon.pg_stop(self.cfg)
        for write in (garbage, link):                        # present, though it cannot be read (M4)
            with self.subTest(stopped=write.__name__):
                write()
                self.refused_maintenance()
                self.refused(self.cli("upgrade"), "maintenance_journal_invalid")
                self.assertTrue(os.path.isdir(other))
        os.unlink(record)
        os.rmdir(other)
        self.assert_published(self.cli("upgrade"), [])

    def state_at(self, host):
        with self.superuser(host) as c:
            return (c.execute("SELECT version, digest, state FROM upms_migration.record ORDER BY version").fetchall(),
                    c.execute("SELECT datacl::text FROM pg_database WHERE datname = current_database()").fetchone())

    def test_no_run_state_refuses_the_upgrade_and_upmsd(self):
        os.chmod(self.cfg.pg_data, 0)
        try:
            self.refused(self.cli("upgrade"), "cluster_target_unverified")
            status, err = self.refused_start()
        finally:
            os.chmod(self.cfg.pg_data, 0o700)
        self.assertIn("startup_refused code=unsupported_in_slice reason=cluster_status_unknown", err)
        self.assertEqual(status, 3)
        self.assert_nothing_left()

    def test_pending_temporary_journal_refuses_daemon_before_restore_sweep(self):
        stage = restore_command._published_name(self.cfg, new_id())
        stage.mkdir()
        residue = stage / "fixture-residue"
        residue.write_bytes(b"restore stage remains untouched")
        pending = os.path.join(self.cfg.data_dir, daemon.LAUNCH_RECORD + ".tmp")
        with open(pending, "w", encoding="utf-8") as record:
            record.write("{")
        try:
            self.refused_maintenance()
            self.assertEqual(residue.read_bytes(), b"restore stage remains untouched")
            self.assertEqual(self.status(), 3)
        finally:
            os.unlink(pending)
            shutil.rmtree(stage, ignore_errors=True)

    def test_a_synchronous_standby_is_refused_wherever_it_is_configured(self):
        """M9, F-S16CM7-02: each configuration file, a quoted space, and the last start's command line."""
        setting = "synchronous_standby_names = '{}'\n"
        with open(os.path.join(self.cfg.pg_data, "included.conf"), "w") as f:
            f.write(setting.format("FIRST 1 (upms_standby)"))
        for name, text in (("postgresql.conf", setting.format("upms_standby")),
                           ("postgresql.conf", "include 'included.conf'\n"),
                           ("postgresql.auto.conf", setting.format("*")),
                           ("postgresql.auto.conf", setting.format('" "'))):
            with self.subTest(file=name, text=text):
                undo = self.append(name, text)
                try:
                    self.refused(self.cli("upgrade"), "synchronous_replica")
                    self.assert_nothing_left()
                finally:
                    undo()
        for value, reason in (("upms_standby", "synchronous_replica"), ('\\"\\ \\"', "configuration_unreadable")):
            with self.subTest(command_line=value):
                daemon.pg_start(self.cfg, extra_options=f"-c synchronous_standby_names={value}")
                daemon.pg_stop(self.cfg)
                self.refused(self.cli("upgrade"), reason)
                self.assert_nothing_left()
        daemon.pg_start(self.cfg)                            # started since without it
        daemon.pg_stop(self.cfg)
        self.assert_published(self.cli("upgrade"), [])

    def test_a_standby_configured_during_the_migration_has_no_effect_on_it(self):
        """M9, F13: the maintenance server's own command line outranks the changed file and its reload."""
        undo = []

        def configure(name):
            if name == "upgrade.after_maintenance_start":
                undo.append(self.append("postgresql.auto.conf", "synchronous_standby_names = 'upms_standby'\n"))
                server, _, private = self.postmaster()
                os.kill(server, signal.SIGHUP)
                time.sleep(1)
                with self.superuser(private) as c:
                    self.assertEqual(c.execute("SHOW synchronous_standby_names").fetchone(), ("",))
        try:
            self.assertEqual(upgrade.upgrade(self.cfg, hook=configure).version, migrate.CODE_VERSION)
            self.assert_nothing_left()
            self.refused(self.cli("upgrade"), "synchronous_replica")
        finally:
            undo[0]()

    def test_a_private_socket_path_over_the_limit_is_refused_before_anything_is_written(self):
        with patch.object(upgrade, "UNIX_PATH_MAX", 20), self.assertRaises(UpmsError) as refused:
            upgrade.upgrade(self.cfg)
        self.assertEqual(refused.exception.to_dict(), {"error": "schema_unsupported", "reason": "socket_path"})
        self.assert_nothing_left()

    def test_the_platforms_own_socket_path_limit_is_the_one_checked(self):
        """F-S16CM7-07: the longest path PostgreSQL accepts is admitted and one byte more is refused."""
        runtime = os.path.dirname(self.cfg.socket)
        fixed = len(os.path.join(runtime, "upgrade-" + "0" * 8, ".s.PGSQL.5432"))
        for extra, admitted in ((107 - fixed, True), (108 - fixed, False)):
            with self.subTest(admitted=admitted):
                longer = runtime + "x" * extra
                os.mkdir(longer, 0o700)
                cfg = dataclasses.replace(self.cfg, socket=os.path.join(longer, "upmsd.sock"))
                if admitted:
                    self.assertEqual(upgrade.upgrade(cfg).version, migrate.CODE_VERSION)
                    continue
                with self.assertRaises(UpmsError) as refused:
                    upgrade.upgrade(cfg)
                self.assertEqual(refused.exception.fields, {"reason": "socket_path"})
                # PostgreSQL itself refuses that path, so the check is neither early nor late.
                private = os.path.join(longer, "upgrade-" + "0" * 8)
                os.mkdir(private, 0o700)
                self.assertNotEqual(subprocess.run([
                    os.path.join(PG_BIN, "postgres"), "-D", self.cfg.pg_data, "-c", "listen_addresses=",
                    "-c", f"unix_socket_directories={private}"], timeout=60, stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL).returncode, 0)

    def test_a_configured_alias_change_blocks_upgrade_publication(self):
        """F-S16CM8-03: the original cluster stays pinned, but a changed alias cannot publish."""
        real, other = self.cfg.pg_data + ".real", os.path.join(self.root, "elsewhere")
        os.rename(self.cfg.pg_data, real)
        os.symlink(real, self.cfg.pg_data)
        os.mkdir(other, 0o700)

        def swap(name):
            if name == "upgrade.before_launch":
                os.unlink(self.cfg.pg_data)
                os.symlink(other, self.cfg.pg_data)
            elif name == "upgrade.after_maintenance_start":
                self.assertTrue(os.path.exists(os.path.join(real, "postmaster.pid")))
        try:
            fields = self.failed("migrate", "stopped", swap)
            self.assertEqual(fields["reason"], "cluster_target_unverified")
            self.assertEqual(os.listdir(other), [])
            self.assertFalse(os.path.exists(os.path.join(real, "postmaster.pid")))
        finally:
            os.unlink(self.cfg.pg_data)
            os.symlink(real, self.cfg.pg_data)
        self.assert_published(self.cli("upgrade"), [])

    def test_replacing_the_resolved_postgresql_directory_does_not_start_the_replacement(self):
        original, replacement = self.cfg.pg_data + ".moved", self.cfg.pg_data + ".replacement"
        subprocess.run([os.path.join(PG_BIN, "initdb"), "-D", replacement, "-A", "peer", "-U", getpass.getuser()],
                       check=True, capture_output=True, timeout=60)

        def control_at(directory):
            with open(os.path.join(directory, "global", "pg_control"), "rb") as control:
                return control.read()

        replacement_control = control_at(replacement)

        def swap(name):
            if name == "upgrade.before_launch":
                os.rename(self.cfg.pg_data, original)
                os.rename(replacement, self.cfg.pg_data)
            elif name == "upgrade.after_maintenance_start":
                self.assertTrue(os.path.isfile(os.path.join(original, "postmaster.pid")))
                self.assertFalse(os.path.exists(os.path.join(self.cfg.pg_data, "postmaster.pid")))

        try:
            fields = self.failed("migrate", "stopped", swap)
            self.assertEqual(fields["reason"], "cluster_target_unverified")
            self.assertEqual(control_at(self.cfg.pg_data), replacement_control)
        finally:
            if os.path.isdir(original):
                os.rename(self.cfg.pg_data, replacement)
                os.rename(original, self.cfg.pg_data)
        self.assert_published(self.cli("upgrade"), [])

    def test_redirecting_data_directory_is_refused_before_launch(self):
        other = self.cfg.pg_data + ".other"
        os.mkdir(other)
        undo = self.append("postgresql.conf", f"data_directory = '{other}'\n")
        try:
            self.refused(self.cli("upgrade"), "cluster_target_unverified")
            self.assertEqual(os.listdir(other), [])
            self.assert_nothing_left()
        finally:
            undo()

    def test_configured_wal_archiving_is_refused_without_starting_a_helper(self):
        marker = os.path.join(self.root, "archive-helper-ran")
        undo = self.append("postgresql.conf", f"archive_mode = on\narchive_command = 'touch {marker}'\n")
        try:
            self.refused(self.cli("upgrade"), "maintenance_profile")
            self.assertFalse(os.path.exists(marker))
            self.assert_nothing_left()
        finally:
            undo()

    def test_enabled_logical_subscription_is_detected_with_apply_workers_disabled(self):
        daemon.pg_start(self.cfg)
        try:
            with self.superuser() as conn:
                publisher = make_conninfo(host=os.path.join(self.root, "no-publisher"), dbname="postgres")
                conn.execute(sql.SQL("CREATE SUBSCRIPTION upgrade_fixture CONNECTION {}"
                                     " PUBLICATION upgrade_fixture WITH (connect=false)").format(sql.Literal(publisher)))
                conn.execute("ALTER SUBSCRIPTION upgrade_fixture ENABLE")
        finally:
            daemon.pg_stop(self.cfg)

        def inspect(name):
            if name == "upgrade.after_maintenance_start":
                with self.superuser(self.postmaster()[2]) as conn:
                    self.assertEqual(conn.execute("SHOW max_logical_replication_workers").fetchone(), ("0",))
                    self.assertEqual(conn.execute("SELECT count(*) FROM pg_stat_subscription"
                                                  " WHERE pid IS NOT NULL").fetchone(), (0,))

        fields = self.failed("migrate", "stopped", inspect)
        self.assertEqual(fields["reason"], "maintenance_profile")
        self.assert_nothing_left()

    def test_migration_startup_options_override_database_preloads_and_commit_default(self):
        daemon.pg_start(self.cfg)
        try:
            with self.superuser() as conn:
                database = sql.Identifier(self.cfg.database)
                conn.execute(sql.SQL("ALTER DATABASE {} SET synchronous_commit = off").format(database))
                conn.execute(sql.SQL("ALTER DATABASE {} SET session_preload_libraries = 'upms_upgrade_missing_library'")
                             .format(database))
        finally:
            daemon.pg_stop(self.cfg)
        self.assert_published(self.cli("upgrade"), [])

    def test_a_second_upgrade_is_refused_while_the_first_runs(self):
        """F-S16CM7-07: two real upgrades; the second is refused at once and the first publishes."""
        seen = []

        def second(name):
            if name == "upgrade.after_maintenance_start":
                server = self.postmaster()
                self.refused(self.cli("upgrade"), "instance_busy")
                seen.append(self.postmaster() == server)
        self.assertEqual(upgrade.upgrade(self.cfg, hook=second).applied, [])
        self.assertEqual(seen, [True])
        self.assert_nothing_left()

    def test_ordinary_restore_cutover_blocks_upgrade_before_journal_creation(self):
        with restore_command._restore_work(self.cfg, False):
            self.refused(self.cli("upgrade"), "instance_busy")
            self.assertIsNone(daemon.read_launch_record(self.cfg))
        self.assert_nothing_left()

    def test_source_stage_marker_fences_ordinary_daemon_worker_and_upgrade(self):
        marker = os.path.join(self.cfg.data_dir, restore.SOURCE_STAGE_MARKER)
        with open(marker, "w", encoding="ascii") as file:
            file.write(new_id())
        self.refused(self.cli("upgrade"), "maintenance")
        self.refused_maintenance()
        run = subprocess.run([*self.entry("worker"), "--config", self.path, "--once"],
                             capture_output=True, text=True, timeout=45)
        self.assertEqual(run.returncode, 3, run.stderr)
        self.assertIn("startup_refused code=schema_unsupported reason=maintenance", run.stderr)
        self.assertIsNone(daemon.read_launch_record(self.cfg))
        self.assertEqual(self.status(), 3)
        self.assertTrue(os.path.isfile(marker))

    # ------------------------------------------------------------------ the maintenance sessions (M1)
    def test_the_sessions_use_the_configured_port_and_no_libpq_default(self):
        """F-S16CM7-06: a nondefault port, and an environment that would send libpq elsewhere."""
        undo = self.append("postgresql.conf", "port = 5439\n")
        try:
            done = self.cli("upgrade", PGHOSTADDR="127.0.0.1", PGPORT="1", PGSERVICE="absent", PGDATABASE="absent",
                            PGOPTIONS="-c default_transaction_read_only=on")
            self.assert_published(done, [])
        finally:
            undo()

    def test_a_session_whose_peer_is_another_server_is_closed_unused(self):
        """F-S16CM7-06: the private socket's name is made to lead to another cluster of the same user."""
        other, sock = os.path.join(self.root, "o"), os.path.join(self.root, "s")
        os.mkdir(sock, 0o700)
        run = dict(check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run([os.path.join(PG_BIN, "initdb"), "-D", other, "-A", "peer", "-U", getpass.getuser()], **run)
        subprocess.run([os.path.join(PG_BIN, "pg_ctl"), "-D", other, "-w", "-o", f"-c listen_addresses='' -c log_statement=all -k {sock}",
                        "-l", os.path.join(self.root, "o.log"), "start"], **run)
        try:
            with psycopg.connect(host=sock, dbname="postgres", user=getpass.getuser(), autocommit=True) as c:
                c.execute(f'CREATE DATABASE "{self.cfg.database}"')

            log = Path(self.root, "o.log")
            self.assertIn("CREATE DATABASE", log.read_text())            # the other server notes each statement
            earlier = len(log.read_text())

            def divert(name):
                if name == "upgrade.after_maintenance_start":
                    private = os.path.join(self.postmaster()[2], ".s.PGSQL.5432")
                    os.rename(private, private + ".kept")
                    os.symlink(os.path.join(sock, ".s.PGSQL.5432"), private)
            self.failed("migrate", "stopped", divert)
            self.assertNotIn("SELECT", log.read_text()[earlier:])        # not one was sent there
            self.assert_nothing_left()
            with psycopg.connect(host=sock, dbname=self.cfg.database, user=getpass.getuser()) as c:
                self.assertEqual(c.execute("SELECT to_regnamespace('upms_migration')").fetchone(), (None,))
        finally:
            subprocess.run([os.path.join(PG_BIN, "pg_ctl"), "-D", other, "-m", "immediate", "stop"], **run)

    # ------------------------------------------------------------------ crash cuts (M7)
    def test_an_upgrade_killed_at_each_cut_is_recovered_by_a_rerun(self):
        """With the child just created and not awaited, after the registry check, and after the verified
        stop (nothing running, files left). Nothing was pending, so nothing keeps the instance closed."""
        for failpoint in ("upgrade.after_launch", "upgrade.after_validation", "upgrade.after_stop"):
            with self.subTest(failpoint=failpoint):
                self.crash(self.held_upgrade(failpoint))
                daemon.require_no_launch_record(self.cfg)
                self.assertEqual(len(self.leftovers()), 1)
                self.assert_published(self.cli("upgrade"), [])

    def test_a_prepared_record_of_an_earlier_build_closes_the_instance_until_an_upgrade(self):
        self.earlier_record("prepared")
        self.refused_maintenance()
        self.assert_published(self.cli("upgrade"), [])

    def test_abandon_prepared_retires_a_crashed_read_only_attempt(self):
        self.earlier_record("prepared")
        self.refused_maintenance()
        done = self.cli("upgrade", "--abandon-prepared")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(json.loads(done.stdout), {"state": "prepared_retired"})
        self.assert_nothing_left()

    def test_the_lock_outlives_the_upgrade_and_its_postmaster_while_a_backend_lives(self):
        """F12: ``pg_ctl status`` says stopped, and an orphaned backend still refuses the next upgrade."""
        held = self.held_upgrade("upgrade.after_maintenance_start")
        server, _, private = self.postmaster()
        conn = self.superuser(private)
        backend = conn.info.backend_pid
        busy = threading.Thread(target=self._quietly, args=(conn, "SELECT sum(i) FROM generate_series(1, 20000000000) i"))
        busy.start()
        try:
            deadline = time.monotonic() + 30
            with self.superuser(private) as c:
                while c.execute("SELECT state FROM pg_stat_activity WHERE pid = %s", (backend,)).fetchone() != ("active",):
                    self.assertLess(time.monotonic(), deadline)
                    time.sleep(0.02)
            os.kill(server, signal.SIGKILL)
            held.kill()
            held.wait(30)
            deadline = time.monotonic() + 30
            while self.status() != 3:
                self.assertLess(time.monotonic(), deadline)
                time.sleep(0.05)
            self.refused(self.cli("upgrade"), "instance_busy")
        finally:
            os.kill(backend, signal.SIGKILL)
            busy.join(30)
            conn.close()
            self.crash(held)
        self.assertTrue(os.path.exists(os.path.join(self.cfg.pg_data, "postmaster.pid")))     # stale
        self.assert_published(self.cli("upgrade"), [])

    @staticmethod
    def _quietly(conn, query):
        try:
            conn.execute(query)
        except psycopg.Error:
            pass

    # ------------------------------------------------------------------ the stop and the cleanup (M3)
    def test_a_server_that_does_not_stop_in_time_is_unverified_and_keeps_the_lock(self):
        server = []

        def freeze(name):
            if name == "upgrade.after_validation":
                server.append(self.postmaster()[0])
                os.kill(server[0], signal.SIGSTOP)
        try:
            with patch.object(upgrade, "STOP_SECONDS", 1):
                self.failed("stop", "unverified", freeze)
            self.assertEqual(len(self.leftovers()), 1)
            self.refused(self.cli("upgrade"), "instance_busy")
        finally:
            os.kill(server[0], signal.SIGCONT)
        self.await_lock()
        self.assert_published(self.cli("upgrade"), [])

    def test_a_server_that_ends_abnormally_is_not_a_verified_stop(self):
        def kill(name):
            if name == "upgrade.after_validation":
                os.kill(self.postmaster()[0], signal.SIGKILL)
        self.assertEqual(self.failed("stop", "unverified", kill)["done"], "current")
        self.await_lock()
        self.assert_published(self.cli("upgrade"), [])       # a stale postmaster.pid does not block it (F4)

    def test_a_private_directory_that_cannot_be_removed_is_reported(self):
        kept = []

        def protect(name):
            if name == "upgrade.after_stop":
                kept.append(os.path.join(self.runtime, *self.leftovers()))
                os.chmod(kept[0], 0o500)
        try:
            self.failed("cleanup", "stopped", protect)
            done = self.cli("upgrade")                       # admitted, and fails at its first step
            self.assertEqual(done.returncode, 3)
            self.assertIn('"stage": "recover"', done.stderr)
        finally:
            os.chmod(kept[0], 0o700)
        self.assert_published(self.cli("upgrade"), [])

    def test_upgrade_never_removes_an_unrelated_private_prefix_directory(self):
        unrelated = os.path.join(self.runtime, "upgrade-0badcafe")
        os.mkdir(unrelated)
        sentinel = os.path.join(unrelated, "unrelated")
        with open(sentinel, "wb") as f:
            f.write(b"outside the attempt")
        try:
            done = self.cli("upgrade")
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertIsNone(daemon.read_launch_record(self.cfg))
            self.assertEqual(self.leftovers(), [os.path.basename(unrelated)])
            with open(sentinel, "rb") as f:
                self.assertEqual(f.read(), b"outside the attempt")
        finally:
            shutil.rmtree(unrelated, ignore_errors=True)

    def test_a_sync_failure_after_an_earlier_record_is_unlinked_keeps_the_instance_closed(self):
        sync = daemon._sync_directory
        path = os.path.join(self.cfg.data_dir, daemon.LAUNCH_RECORD)
        self.earlier_record("prepared")

        def fail_sync(directory):
            if directory == self.cfg.data_dir and not os.path.exists(path):
                raise OSError("fixture directory sync")
            return sync(directory)

        with patch.object(daemon, "_sync_directory", side_effect=fail_sync):
            self.assertEqual(self.failed("recover", "stopped", None)["reason"], "upgrade_interrupted")
            self.assertFalse(os.path.exists(path))
            with self.assertRaises(UpmsError) as error:
                daemon._service_cluster_running(self.cfg)
            self.assertEqual(error.exception.fields["reason"], "maintenance")
        self.assert_published(self.cli("upgrade"), [])

    def test_a_typed_refusal_during_the_attempt_keeps_its_reason_and_stops_the_server(self):
        daemon.pg_start(self.cfg)
        with self.superuser() as c:
            c.execute("INSERT INTO upms_migration.record (version, name, digest, state) VALUES (%s, 'f', 'f', 'applied')",
                      (migrate.CODE_VERSION + 1,))
        daemon.pg_stop(self.cfg)
        fields = self.failed("migrate", "stopped", None)
        self.assertEqual(fields["reason"], "unknown_step")
        self.assertEqual(fields.get("schema_version"), migrate.CODE_VERSION + 1)
        self.assertNotIn("cause", fields)
        self.assert_nothing_left()


class StopPredicate(unittest.TestCase):
    """``Server.stop`` as a decision (M3): each condition alone makes the stop unverified."""

    def verdict(self, *, ready=True, code=0, pid_file=None, status="stopped"):
        server = upgrade.Server.__new__(upgrade.Server)
        server.cfg, server.pg_data, server.ready, server._stopped = None, "/fixture/pg", ready, None
        server._data = 10
        server.child = SimpleNamespace(returncode=code)
        server._pid_file = lambda: pid_file
        with patch.object(daemon, "pg_status", **({"side_effect": status} if isinstance(status, Exception)
                                                  else {"return_value": status})):
            return server.stop()

    def test_every_condition_is_required(self):
        self.assertTrue(self.verdict())
        self.assertTrue(self.verdict(ready=False, code=1))   # never became ready, and has ended
        for name, change in {"status": {"code": 1}, "pid file": {"pid_file": ["1"]}, "running": {"status": "running"},
                             "no run state": {"status": UpmsError("unsupported_in_slice")}}.items():
            with self.subTest(name):
                self.assertFalse(self.verdict(**change))

    def test_unknown_child_status_never_authorizes_a_signal_or_verified_stop(self):
        server = upgrade.Server.__new__(upgrade.Server)
        server.child = SimpleNamespace(pid=123, returncode=None)
        server._stopped = None
        with (patch.object(upgrade.os, "waitpid", side_effect=ChildProcessError),
              patch.object(upgrade.os, "kill") as send):
            self.assertFalse(server.stop())
        send.assert_not_called()

    def test_an_attempted_launch_without_a_child_handle_is_unverified(self):
        server = upgrade.Server.__new__(upgrade.Server)
        server.child, server._stopped, server._launch_attempted = None, None, True
        self.assertFalse(server.stop())

    def test_ignored_sigchld_is_reset_before_the_first_helper(self):
        script = """
import signal, subprocess, sys
from unittest.mock import patch
from upms import daemon, upgrade
from upms.errors import UpmsError

signal.signal(signal.SIGCHLD, signal.SIG_IGN)

def admission(_cfg, *, suffix):
    assert suffix == '.cutover'
    child = subprocess.run([sys.executable, '-c', 'raise SystemExit(23)'], timeout=5)
    assert child.returncode == 23, child.returncode
    raise UpmsError('restore_incomplete', reason='instance_running')

with patch.object(daemon, 'runtime_lock', admission):
    try:
        upgrade.upgrade(None)
    except UpmsError as error:
        assert error.fields['reason'] == 'instance_busy'
    else:
        raise AssertionError('admission should refuse')
assert signal.getsignal(signal.SIGCHLD) == signal.SIG_IGN
"""
        child = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True, timeout=15)
        self.assertEqual(child.returncode, 0, child.stderr)

    def test_serving_syncs_a_visible_journal_absence_before_probing_the_cluster(self):
        with tempfile.TemporaryDirectory() as root:
            cfg = SimpleNamespace(data_dir=root)
            with (patch.object(daemon, "_sync_directory", side_effect=OSError) as sync,
                  patch.object(daemon, "pg_status") as status):
                with self.assertRaises(UpmsError) as refused:
                    daemon._service_cluster_running(cfg)
            self.assertEqual(refused.exception.fields, {"reason": "maintenance"})
            sync.assert_called_once_with(root)
            status.assert_not_called()

    def test_the_last_start_is_read_as_postgresql_writes_it(self):
        line = '/pg/bin/postgres "-D" "/d" "-c" "port=5432"'
        name = "synchronous_standby_names"
        for text, expected in ((line + "\n", False), (f'{line} "-c" "{name}="\n', False),
                               (f'/pg/{name}/bin/postgres "-D" "/d"\n', False),
                               (f'{line} "-c" "{name}=a"\n', True), (f'{line} "--{name.replace("_", "-")}=a"\n', True),
                               (f'{line} "-c" "{name.upper()}=a"\n', True),
                               (f'{line} "-c" "{name}=a" "-c" "{name}="\n', False),
                               (f'{line} "-c" "{name}=" "-c" "{name}=a"\n', True),
                               (f'{line} "-c" "{name}= "\n', True)):
            with self.subTest(text=text):
                self.assertEqual(bool(upgrade.last_start_settings(text).get(name)), expected)
        for text in (f'{line} "-c" "{name}=" ""\n', f'{line} "-c" "{name}="a b""\n', f'{line} "-c" "x{name}=a"\n'):
            with self.subTest(text=text), self.assertRaises(UpmsError) as refused:
                upgrade.last_start_settings(text)
            self.assertEqual(refused.exception.fields, {"reason": "configuration_unreadable"})


class LiveSocket(UpgradeCase):
    """A real daemon on its socket, with real ``cli`` and MCP clients (M5; F-S16CM7-03, -05). Its watchdog
    is slowed so that each loss is found where the test places it."""

    def setUp(self):
        super().setUp()
        daemon.pg_start(self.cfg)
        self.failpoints = delivery.Failpoints()
        self.inst = daemon.Instance(self.cfg, sizer=SIZER, failpoints=self.failpoints)
        self.inst.start()
        self.d = daemon.Daemon(self.inst)
        self.d.WATCH_SECONDS = 3600
        self.d.bind()
        self.serving = threading.Thread(target=self.d.serve_forever, daemon=True)
        self.serving.start()
        self.addCleanup(self._close)
        self.owner = self.connected("cli")
        self.text = "Synthetic release cut witness."
        self.revision = self.owner.call("capture_direct", request_id=daemon.new_id(), text=self.text)
        while "result" in self.revision:
            self.revision = self.revision["result"]
        self.revision = self.revision["revision_id"]

    def _close(self):
        for name in self.failpoints._released:
            self.failpoints.release(name)
        self.d.shutdown()
        self.serving.join(30)
        try:
            self.inst.close()
        except (psycopg.Error, UpmsError):
            pass                                             # its server may be gone

    def connected(self, transmitter):
        client = Client.from_places(self.cfg.socket, credentials.CredentialPlaces(self.cfg.owner_dir, self.cfg.service_dir),
                                    transmitter).connect()
        self.addCleanup(client.close)
        return client

    def adapter(self):
        server = mcp.Server(self.connected("mcp"), BytesIO(), exit=lambda status: None)
        server.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                       "params": {"protocolVersion": mcp.PROTOCOL_VERSIONS[0], "capabilities": {}}})
        server.out.seek(0)
        server.out.truncate()
        return server

    def expand(self, server):
        server.handle({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                       "params": {"name": "upms_expand", "arguments": {"revision": self.revision, "detail": "full"}}})

    def answer(self, server):
        lines = server.out.getvalue().splitlines()
        self.assertEqual(len(lines), 1, lines)               # one terminal response
        return json.loads(lines[0])["result"]

    def assert_withheld(self, server):
        result = self.answer(server)
        self.assertTrue(result["isError"])
        self.assertIn("release_unavailable", result["content"][0]["text"])
        self.assertNotIn(self.text, json.dumps(result))

    def rights(self):
        with self.superuser() as c:
            return [state for state, in c.execute("SELECT state FROM canonical.release_right ORDER BY deadline")]

    def lose(self):
        with self.superuser() as c:
            c.execute("SELECT pg_terminate_backend(%s, 5000)", (self.inst._serving.info.backend_pid,))

    def held(self, name, *calls, then):
        """Run ``calls`` in threads until each is held at ``name``; ``then`` acts; release and join."""
        self.failpoints.armed[name] = "hold"
        threads = [threading.Thread(target=call, daemon=True) for call in calls]
        for thread in threads:
            thread.start()
        deadline = time.monotonic() + 30
        while self.failpoints.fired.count(name) < len(calls):
            self.assertLess(time.monotonic(), deadline, f"not every request reached {name}")
            time.sleep(0.01)
        try:
            then()
        finally:
            self.failpoints.release(name)
            for thread in threads:
                thread.join(30)
        self.assertFalse(any(thread.is_alive() for thread in threads))

    def test_loss_after_hold_before_release_begin_writes_no_content(self):
        """The hold committed. The release transaction has yet to begin."""
        server = self.adapter()
        self.held("release.before_commit", lambda: self.expand(server), then=self.lose)
        result = self.answer(server)
        self.assertTrue(result["isError"])
        self.assertNotIn(self.text, json.dumps(result))
        self.assertEqual(self.rights()[-1:], ["held"])

    def test_a_loss_between_the_release_commit_and_begin_send_withholds_the_content(self):
        """F-S16CM7-03: the release record and the right commit; no transaction begun after the loss
        makes the right ``sending``, so the adapter writes the failure and no content."""
        server = self.adapter()
        self.held("release.after_commit_before_send", lambda: self.expand(server), then=self.lose)
        self.assert_withheld(server)
        self.assertEqual(self.rights()[-1:], ["committed"])
        with self.assertRaises(UpmsError) as greeting:       # the fenced greeting, on the wire
            self.connected("cli")
        self.assertEqual(greeting.exception.code, "fenced")

    def test_a_loss_with_the_content_in_the_adapter_and_before_begin_send_withholds_it(self):
        """The answer was handed over in time. What the adapter holds still needs the right to be ``sending`` (M5)."""
        server = self.adapter()
        call = server._call

        def lost_first(op, /, **args):
            if op == "begin_send":
                self.lose()
            return call(op, **args)
        with patch.object(server, "_call", lost_first):
            self.expand(server)
        self.assert_withheld(server)
        self.assertEqual(self.rights()[-1:], ["committed"])

    def test_a_loss_between_begin_sends_admission_and_its_transaction_withholds_the_content(self):
        """The request passed its own fence check; the transaction's begin check finds the loss (M5)."""
        server, begin = self.adapter(), release.begin_send

        def lost_first(*args):
            self.lose()
            begin(*args)
        with patch.object(release, "begin_send", lost_first):
            self.expand(server)
        self.assert_withheld(server)
        self.assertEqual(self.rights()[-1:], ["committed"])

    def test_a_loss_after_begin_send_lets_the_result_out_and_leaves_the_right_sending(self):
        server = self.adapter()
        write = server._write

        def lost_first(obj, *, releasing=False):
            if releasing:
                self.lose()
            write(obj, releasing=releasing)
        with patch.object(server, "_write", lost_first):
            self.expand(server)
        result = self.answer(server)
        self.assertFalse(result["isError"], result)
        self.assertIn(self.text, json.dumps(result))
        self.assertEqual(self.rights()[-1:], ["sending"])    # possibly sent

    def test_requests_whose_server_stopped_get_typed_answers_on_their_live_connections(self):
        """F-S16CM7-05, -07: the real server stops under two admitted requests, one per client."""
        server, cli, refused = self.adapter(), self.connected("cli"), []

        def read():
            try:
                cli.call("expand", revision=self.revision, detail="full")
            except UpmsError as error:
                refused.append(error.code)
        self.held("release.before_commit", lambda: self.expand(server), read, then=lambda: daemon.pg_stop(self.cfg))
        self.assert_withheld(server)
        self.assertEqual(refused, ["fenced"])
        with self.assertRaises(UpmsError) as later:          # the same connection, still open
            cli.call("ping")
        self.assertEqual(later.exception.code, "fenced")


# The process tests run once, in UpgradeCase.
for _name in [n for n in vars(UpgradeCase) if n.startswith("test_")]:
    setattr(LiveSocket, _name, None)
