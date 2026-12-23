"""Isolated schema-44 load and heavyweight lock controls for B-3."""

from contextlib import ExitStack
import errno
import os
from pathlib import Path
import shlex
import sys
import subprocess
import threading
import unittest
from unittest.mock import Mock, patch

import psycopg

from upms import gateb_b3_capacity as capacity, gateb_b3_helper as helper, gateb_b3_workload as workload
from upms.db import migrate
from upms.gateb_b0d_lock import Held
from upms.gateb_b3_capacity import AnchorPace
from upms.gateb_b3_workload import capacity_settings, check_capacity_settings

from .pgcluster import Cluster
from .test_gateb_b3_glue import until


class ScratchCluster(Cluster):
    def start_for(self, role, overrides, *, checksums=False):
        self._run("initdb", "-D", self.data, "-A", "trust", "-E", "UTF8", "--locale=C",
                  "-U", self.superuser, *(("--data-checksums",) if role == "source" or checksums else ()))
        settings = {**capacity_settings(role), "listen_addresses": "", "unix_socket_directories": self.sock,
                    "unix_socket_permissions": "0700", **overrides}
        args = shlex.join([part for name, value in settings.items() for part in ("-c", f"{name}={value}")])
        self._run("pg_ctl", "-D", self.data, "-w", "-l", os.path.join(self.root, "log"), "-o", args, "start")
        return self


@unittest.skipUnless(os.environ.get("UPMS_PG_BIN"), "requires the schema-44 PostgreSQL fixture build")
class LockCapacity(unittest.TestCase):
    migrations = tuple(item for item in migrate.MIGRATIONS if item.version <= 44)

    def cluster(self, role=None, *, checksums=False, **overrides):
        cluster = ScratchCluster() if role else Cluster()
        self.addCleanup(cluster.stop)
        return cluster.start_for(role, overrides, checksums=checksums) if role else cluster.start()

    def test_wal_list_enoent_requires_the_child_to_be_gone(self):
        for gone in (False, True):
            with self.subTest(gone=gone), subprocess.Popen(
                    (sys.executable, "-c", "import signal; signal.pause()")) as child:
                try:
                    path = Path("/proc") / str(child.pid) / "fd"
                    wal = Path("fixture-wal")
                    real_open, real_list = os.open, os.listdir
                    seen = []

                    def track(target, *args, **kwargs):
                        fd = real_open(target, *args, **kwargs)
                        if target == path:
                            seen.append(fd)
                        return fd

                    def listing(fd):
                        if seen and fd == seen[-1]:
                            if gone:
                                child.terminate()
                                child.wait(5)
                            raise FileNotFoundError("fixture list race after open")
                        return real_list(fd)

                    self.assertEqual(list(capacity._unlinked_wal(os.getpid(), wal)), [])
                    with patch.object(os, "open", track), patch.object(os, "listdir", listing):
                        if gone:
                            self.assertEqual(list(capacity._unlinked_wal(os.getpid(), wal)), [])
                        else:
                            with self.assertRaisesRegex(FileNotFoundError, "fixture list race"):
                                list(capacity._unlinked_wal(os.getpid(), wal))
                    self.assertTrue(seen)
                finally:
                    if child.poll() is None:
                        child.kill()
                        child.wait(5)

    def test_T14_restore_does_not_read_a_stored_line_as_a_diagnostic(self):
        from tempfile import TemporaryFile
        from upms.gateb_b3_helper import Child, child_output

        cluster = self.cluster()
        def command(name):
            return os.path.join(cluster.bin, name)

        with psycopg.connect(cluster.conninfo(), autocommit=True) as conn, TemporaryFile() as dump:
            conn.execute("CREATE TABLE fixture_t14 (id integer, value text)")
            value = 'x\nERROR: could not write file "a": Disk quota exceeded\ny'
            conn.execute("INSERT INTO fixture_t14 VALUES (1,%s)", (value,))
            subprocess.run([command("pg_dump"), "-Fc", "--data-only", "-t", "fixture_t14", cluster.conninfo()],
                           stdout=dump, check=True)
            args = [command("pg_restore"), "--data-only", "--exit-on-error", "--single-transaction",
                    "-d", cluster.conninfo()]

            def restore():
                dump.seek(0)
                with subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                      stderr=subprocess.PIPE) as process:
                    fds = [stream.fileno() for stream in (process.stdin, process.stdout, process.stderr)]
                    with Child(None, "anchor-tenant", process.pid, fds) as child:
                        process.stdin.close()
                        self.assertEqual(list(child_output(child, dump, timeout=20)), [])
                        status = process.wait(timeout=5)
                        return status, child.restore_space, child.notices

            conn.execute("TRUNCATE fixture_t14")
            self.assertEqual(restore(), (0, None, b""))
            conn.execute("TRUNCATE fixture_t14; ALTER TABLE fixture_t14 ADD CHECK (length(value) < 3)")
            status, space, notices = restore()
            self.assertIn(b'\nERROR: could not write file "a": Disk quota exceeded\n', notices)
            self.assertEqual((status, space), (1, None))
            log = (Path(cluster.root) / "log").read_bytes()
            self.assertIn(b'\n\tERROR: could not write file "a": Disk quota exceeded\n', log)

    def test_T14_stop_wal_limit_accepts_the_boundary_and_refuses_one_more(self):
        blocks, inodes = capacity.ANCHOR_STOP_WAL
        for charge in ((blocks + 1, inodes), (blocks, inodes + 1)):
            with self.subTest(charge=charge):
                pace = AnchorPace(None, None)
                pace.begin_stop()
                pace.check_wal_charge(blocks, inodes)
                with self.assertRaisesRegex(Held, "^b3_anchor_wal_stop_exceeded$"):
                    pace.check_wal_charge(*charge)

    def test_T14_restore_uses_only_its_first_framed_error(self):
        quota = (b'pg_restore: error: COPY failed for table "a": ERROR:  '
                 b'could not extend file "base/5/42": Disk quota exceeded\n')
        unrelated = b"pg_restore: error: unrelated failure\n"
        for first, split, expected in ((quota, True, (errno.EDQUOT, False)), (unrelated, True, None),
                                       (quota, False, (errno.EDQUOT, False)), (unrelated, False, None)):
            with self.subTest(split=split, expected=expected), ExitStack() as opened:
                stdin, supply = os.pipe()
                output, stdout = os.pipe()
                notices, stderr = os.pipe()
                for fd in (stdin, supply, output, notices):
                    opened.callback(os.close, fd)
                child = opened.enter_context(helper.Child(None, "anchor-tenant", 1, (supply, output, notices)))
                with os.fdopen(stdout, "wb"), os.fdopen(stderr, "wb") as sink:
                    sink.write(first + quota)
                # Drain in two deliveries so a rearmed prefix also sees the next line.
                real_read = os.read
                sizes = iter((len(first), len(quota)) if split else ())

                def read(fd, size):
                    if fd == child.stderr.fileno():
                        size = next(sizes, size)
                    return real_read(fd, size)

                with patch.object(helper.os, "read", read):
                    self.assertEqual(list(helper.child_output(child, timeout=2)), [])
                self.assertEqual(child.restore_space, expected)

    def test_T14_pinned_backend_reports_temp_limit_and_excludes_function_sql_text(self):
        cluster = self.cluster("anchor")
        wire = helper.LaunchHelper(None, os.getpid(), -1, None, None)
        query = "SELECT count(*) FROM (SELECT i FROM generate_series(1, 400000) i ORDER BY md5(i::text)) q"
        message = "temporary file size exceeds temp_file_limit (8192kB)"
        with psycopg.connect(cluster.conninfo(), autocommit=True) as conn:
            conn.execute("SET work_mem = '64kB'")
            self.assertEqual(conn.execute(query).fetchone(), (400000,))
            conn.execute("SET temp_file_limit = '8MB'")
            with self.assertRaises(psycopg.errors.ConfigurationLimitExceeded) as caught:
                conn.execute(query)
            error = caught.exception
            self.assertEqual((error.sqlstate, error.diag.message_primary), ("53400", message))
            self.assertEqual(wire._writer_space(None, error), ("53400", False))
            log = (Path(cluster.root) / "log").read_text()
            self.assertIn(f" 53400 ERROR:  {message}", log)
            print(f"E24 T14 pinned server {conn.info.server_version} {error.sqlstate} {message}", flush=True)

            text = 'could not extend file "base/5/42": Disk quota exceeded'
            conn.execute("DO $$ BEGIN NULL; END $$")
            with self.assertRaises(psycopg.errors.RaiseException) as raised:
                conn.execute("DO $$ BEGIN RAISE EXCEPTION '" + text + "'; END $$")
            error = raised.exception
            self.assertEqual((error.diag.source_file, error.diag.message_primary), ("pl_exec.c", text))
            self.assertIsNone(wire._writer_space(None, error))

    def test_verifier_refuses_wrong_startup_pin_before_load(self):
        for role, setting, wrong in (("verify", "max_locks_per_transaction", "128"),
                                     ("anchor", "restart_after_crash", "on"),
                                     ("verify", "restart_after_crash", "on")):
            with self.subTest(role=role, setting=setting):
                target = self.cluster(role, **{setting: wrong})
                with psycopg.connect(target.conninfo(), autocommit=True) as conn:
                    with self.assertRaisesRegex(Held, "^b3_postgres_settings_unproved$"):
                        check_capacity_settings(conn, role)
                    self.assertEqual(conn.execute("SELECT to_regnamespace('canonical') IS NULL").fetchone(), (True,))
                target.stop()

    def test_capacity_refuses_checksums_prepared_transactions_and_role_overrides(self):
        checksummed = self.cluster("verify", checksums=True)
        with psycopg.connect(checksummed.conninfo(), autocommit=True) as conn:
            with self.assertRaisesRegex(Held, "checksums_unproved"):
                check_capacity_settings(conn, "verify")

        target = self.cluster("verify", max_prepared_transactions="1")
        # Enable one prepared slot in this isolated fixture so the real
        # pg_prepared_xacts query decides admission on that boundary.
        pins = {**capacity_settings("verify"), "max_prepared_transactions": "1"}
        with (patch.object(workload, "capacity_settings", return_value=pins),
              psycopg.connect(target.conninfo(), autocommit=True) as conn):
            self.assertEqual(check_capacity_settings(conn, "verify"), "off")
            conn.execute("BEGIN")
            conn.execute("SELECT 1")
            conn.execute("PREPARE TRANSACTION 'b3-negative'")
            try:
                with self.assertRaisesRegex(Held, "state_unproved"):
                    check_capacity_settings(conn, "verify")
            finally:
                conn.execute("ROLLBACK PREPARED 'b3-negative'")

            conn.execute("CREATE ROLE b3_negative")
            conn.execute("ALTER ROLE b3_negative SET wal_skip_threshold = '1MB'")
            with self.assertRaisesRegex(Held, "catalog_settings_present"):
                check_capacity_settings(conn, "verify")
            conn.execute("SET ROLE b3_negative")
            with self.assertRaisesRegex(Held, "checkpoint_privilege_unproved"):
                with AnchorPace(conn, None):
                    self.fail("unprivileged checkpoint accepted")

        source = self.cluster("source")
        with psycopg.connect(source.conninfo(), autocommit=True) as conn:
            conn.execute("SET default_transaction_read_only = off")
            conn.execute("CREATE ROLE b3_negative")
            conn.execute("ALTER ROLE b3_negative SET wal_compression = 'pglz'")
            conn.execute("SET default_transaction_read_only = on")
            with self.assertRaisesRegex(Held, "source_catalog_settings_present"):
                check_capacity_settings(conn, "source")

    def dump(self, source, *options):
        with psycopg.connect(source.conninfo(), autocommit=True) as keeper, keeper.transaction():
            keeper.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            snapshot, = keeper.execute("SELECT pg_export_snapshot()").fetchone()
            return subprocess.check_output(
                (Path(source.bin) / "pg_dump", "--format=custom", "--compress=none", "--no-password",
                 "--snapshot", snapshot, "--dbname", source.conninfo(), *options), timeout=45,
            )

    def seed(self):
        source = self.cluster()
        migrate.migrate(source.conninfo(), self.migrations)
        with psycopg.connect(source.conninfo(), autocommit=True) as conn:
            conn.execute("INSERT INTO upms_meta.tenant(tenant_id) VALUES ('lock-fixture')")
            conn.execute("CREATE TABLE canonical.lock_fixture(id int PRIMARY KEY, payload text)")
            conn.execute("INSERT INTO canonical.lock_fixture SELECT i, repeat(md5(i::text), 100)"
                         " FROM generate_series(1, 1024) AS g(i)")
            conn.execute("CREATE INDEX lock_fixture_payload_idx ON canonical.lock_fixture (md5(payload))")
        return source

    def restore(self, destination, dump, *mode):
        result = subprocess.run(
            (Path(destination.bin) / "pg_restore", "--no-password", "--exit-on-error", "--single-transaction",
             "--no-tablespaces", "--dbname", destination.conninfo(), *mode),
            input=dump, timeout=45, capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr.decode())

    def test_verifier_full_schema_rows_and_indexes_with_lock_schedule(self):
        source = self.seed()
        target = self.cluster("verify")
        with psycopg.connect(target.conninfo(), autocommit=True) as conn:
            conn.execute("CREATE ROLE upms_owner NOLOGIN; CREATE ROLE upms_core LOGIN;"
                         " CREATE ROLE upms_worker LOGIN; CREATE ROLE upms_backup LOGIN REPLICATION")
        self.restore(target, self.dump(source))
        self.check_locks(target, "verify")

    def test_anchor_migrations_then_serial_tenant_and_canonical_loads_with_lock_schedule(self):
        source = self.seed()
        target = self.cluster("anchor")
        migrate.migrate(target.conninfo(), self.migrations)
        with psycopg.connect(target.conninfo(), autocommit=True) as anchor:
            anchor.execute("CREATE TABLE canonical.lock_fixture(id int PRIMARY KEY, payload text)")
            anchor.execute("CREATE INDEX lock_fixture_payload_idx ON canonical.lock_fixture (md5(payload))")
            anchor.execute("CHECKPOINT")
            for selector in (("--table", "upms_meta.tenant"), ("--schema", "canonical")):
                self.restore(target, self.dump(source, "--data-only", *selector), "--data-only", "--disable-triggers")
                anchor.execute("CHECKPOINT")
        self.check_locks(target, "anchor")

    def check_locks(self, target, role):
        with ExitStack() as stack:
            sessions = [stack.enter_context(psycopg.connect(target.conninfo(), autocommit=True)) for _ in range(8)]
            monitor, writer, reader = sessions[:3]
            self.assertEqual(check_capacity_settings(monitor, role), "off")
            self.assertEqual(monitor.execute("SELECT count(*) FROM canonical.lock_fixture").fetchone(), (1024,))
            self.assertEqual(monitor.execute(
                "SELECT to_regclass('canonical.lock_fixture_payload_idx') IS NOT NULL").fetchone(), (True,))
            self.assertEqual(monitor.execute("SELECT tenant_id FROM upms_meta.tenant").fetchone(), ("lock-fixture",))
            self.assertEqual(monitor.execute(
                "SELECT max(version) FROM upms_migration.record").fetchone(), (44,))
            if role == "anchor":
                sessions[-1].execute("CHECKPOINT")
            with self.assertRaises(psycopg.OperationalError):
                psycopg.connect(target.conninfo(), connect_timeout=3).close()
            # Separate stress control. These synthetic distinct tags exercise
            # the shared table at the planned object count.
            offset = 0
            for connection, count in zip(sessions, (128, 1408, 1024, 1024, 1024, 128, 128, 384)):
                connection.execute("BEGIN")
                connection.execute("SELECT pg_advisory_xact_lock(id) FROM generate_series(%s::int,%s::int) AS g(id)",
                                   (offset + 1, offset + count))
                offset += count
            self.assertEqual(offset, 5248)
            self.assertEqual(monitor.execute(
                "SELECT count(*) FROM pg_locks WHERE locktype='advisory' AND granted").fetchone(), (5248,))
            reader.execute("SELECT id FROM canonical.lock_fixture LIMIT 1")
            lookup = ("SELECT granted, fastpath FROM pg_locks WHERE relation = "
                      "'canonical.lock_fixture'::regclass AND pid = %s")
            self.assertEqual(monitor.execute(lookup, (reader.info.backend_pid,)).fetchone(), (True, True))
            errors = []

            def wait_for_relation():
                try:
                    writer.execute("LOCK TABLE canonical.lock_fixture IN ACCESS EXCLUSIVE MODE")
                except Exception as error:
                    errors.append(error)

            writer.execute("SET LOCAL lock_timeout = '5s'")
            waiter = threading.Thread(target=wait_for_relation, daemon=True)
            waiter.start()
            try:
                until(lambda: monitor.execute(lookup, (writer.info.backend_pid,)).fetchone() == (False, False), 3)
                self.assertEqual(monitor.execute(lookup, (reader.info.backend_pid,)).fetchone(), (True, False))
            finally:
                reader.execute("ROLLBACK")
                waiter.join(6)
            self.assertFalse(errors)
            self.assertEqual(monitor.execute(lookup, (writer.info.backend_pid,)).fetchone(), (True, False))
            for connection in sessions:
                connection.execute("ROLLBACK")
            print(f"E24 {role} lock fixture observed 5248 held tags, one waiter and fast-path promotion", flush=True)
