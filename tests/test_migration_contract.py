"""The migration and serving contract as processes (proposal 0.1, M3, M4, M6).

``upms init``; ``upmsd`` serving; ``upms upgrade`` refused while it serves; the serving guard
terminated, so ``upmsd`` exits with its fenced status without any request; ``upms upgrade`` then
runs; a database left closed to the service roles (as a crashed migrator leaves it) refuses the
start until ``upms upgrade`` runs again; and the restarted daemon serves.
"""
from __future__ import annotations

import getpass
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

import psycopg

import upms
from upms import config, daemon
from upms.db import migrate

PG_BIN = os.environ.get("UPMS_PG_BIN")


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN is not set")
class UpgradeCase(unittest.TestCase):
    def test_upgrade_refused_while_serving_fenced_exit_then_upgrade_and_reopen(self):
        root = tempfile.mkdtemp(prefix="uu", dir="/tmp")
        # The package under test, as imported (a mutant run puts its copy first on the path).
        src = os.path.dirname(os.path.dirname(os.path.abspath(upms.__file__)))
        env = dict(os.environ)

        def entry(module: str) -> list[str]:
            return [sys.executable, "-I", "-c", f"import sys; sys.path.insert(0, {src!r}); "
                    f"from upms.{module} import main; raise SystemExit(main(sys.argv[1:]))"]

        def cli(*args):
            return subprocess.run([*entry("cli"), "--config", path, *args], env=env,
                                  capture_output=True, text=True, timeout=120)

        def serve():
            proc = subprocess.Popen([*entry("daemon"), "--config", path], env=env,
                                    stderr=subprocess.PIPE, text=True)
            for _ in range(400):
                if os.path.exists(cfg.socket) or proc.poll() is not None:
                    break
                time.sleep(0.05)
            return proc

        def superuser():
            return psycopg.connect(cfg.super_conninfo(getpass.getuser()), autocommit=True)

        try:
            path = __import__("upms.cli", fromlist=["init"]).init(
                data_dir=os.path.join(root, "d"), config_dir=os.path.join(root, "c"),
                runtime_dir=os.path.join(root, "r"), pg_bin=PG_BIN, allocation_bytes=4 << 30)
            cfg = config.load(path)
            proc = serve()
            try:
                self.assertIsNone(proc.poll(), proc.stderr.read() if proc.poll() is not None else "")
                refused = cli("upgrade")
                self.assertEqual(refused.returncode, 3, refused.stderr)
                self.assertIn('"reason": "instance_serving"', refused.stderr)
                # The guard ends with no request in flight: the watchdog stops the daemon (M4).
                with superuser() as c:
                    pid = c.execute(
                        "SELECT pid FROM pg_locks WHERE locktype = 'advisory' AND granted AND mode = 'ShareLock'"
                        " AND objsubid = 1 AND ((classid::bigint << 32) | objid::bigint) = %s",
                        (migrate._LOCK_KEY,)).fetchone()[0]
                    c.execute("SELECT pg_terminate_backend(%s, 5000)", (pid,))
                self.assertEqual(proc.wait(60), daemon.FENCED_EXIT)
                self.assertIn("fenced", proc.stderr.read())
            finally:
                if proc.poll() is None:
                    proc.terminate()
                    proc.wait(30)
                proc.stderr.close()
            # The daemon stopped the cluster it started; the upgrade starts and stops it itself.
            done = cli("upgrade")
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(json.loads(done.stdout),
                             {"applied": [], "resumed": [], "version": migrate.CODE_VERSION})
            self.assertFalse(daemon.pg_running(cfg))
            # A crashed migrator leaves the database closed to the service roles: the start is
            # refused, and the upgrade step reopens it (M1, M3, M6).
            daemon.pg_start(cfg)
            with superuser() as c:
                c.execute(f'REVOKE CONNECT ON DATABASE "{cfg.database}" FROM upms_core, upms_worker')
            closed = serve()
            self.assertEqual(closed.wait(60), 3)
            self.assertIn("schema_unsupported", closed.stderr.read())
            closed.stderr.close()
            again = cli("upgrade")
            self.assertEqual(again.returncode, 0, again.stderr)
            self.assertTrue(daemon.pg_running(cfg))          # it did not start it, so it leaves it
            with superuser() as c:
                self.assertEqual(c.execute(
                    "SELECT has_database_privilege('upms_core', current_database(), 'CONNECT'),"
                    " has_database_privilege('upms_worker', current_database(), 'CONNECT'),"
                    " has_database_privilege('public', current_database(), 'CONNECT')").fetchone(),
                    (True, True, False))
            proc = serve()
            try:
                out = cli("add", "after the upgrade")
                self.assertEqual(out.returncode, 0, out.stderr)
            finally:
                proc.terminate()
                proc.wait(30)
                proc.stderr.close()
        finally:
            subprocess.run([os.path.join(PG_BIN, "pg_ctl"), "-D", os.path.join(root, "d", "pg"), "-m", "immediate",
                            "stop"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            shutil.rmtree(root, ignore_errors=True)
