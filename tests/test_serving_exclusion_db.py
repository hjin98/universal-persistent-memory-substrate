"""Migration and serving exclude each other (D4 §5.4; the migration and serving contract,
proposal 0.1, M1 to M5; Sol's reviews F-S16CM3-01, F-S16CM4-01 to -03).

A serving process holds the migration lock shared on a dedicated session from before its admission
check until it stops; a migration takes it exclusively or refuses at once, closes the database to the
service roles and refuses while any service-role session is connected. These tests drive the real
migrator against a serving instance: idle; with a request paused after admission (before its
snapshot); paused at its release commit with the right held and the response assembled; and with a
transaction past its fence check when the guard is lost. They stage a second migrator and the
three-party handoff, a lone or lock-less service session, a compatible registry under a held lock,
the canonical paths that run before an operation's own admission (``hostcheck``, ``hello``,
``indexer_hello``), a lost guard (fenced, never reacquired, a restore's reopening included), the
worker's guard and the daemon's watchdog, and record the cost of the per-request check.
"""
from __future__ import annotations

import json
import os
import statistics
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

import psycopg

from upms import daemon, worker
from upms.db import migrate
from upms.errors import UpmsError
from upms.ids import new_id

from .test_increment16c_db import BatchFixture

PAUSE_SECONDS = 30
REFUSAL_SECONDS = 10       # a refusal is immediate (M2); a migrator still waiting by then has waited


def _step():
    """A step this code does not know, as a later build's upgrade would add it."""
    def batch(conn, cursor):
        conn.execute("CREATE TABLE IF NOT EXISTS upms_meta.fixture_exclusion (n int)")
        return None
    return migrate.MIGRATIONS + (migrate.Migration(migrate.CODE_VERSION + 1, "fixture_exclusion", "batched",
                                                   batch=batch, batch_identity="fixture_exclusion"),)


class ServingExclusion(BatchFixture):
    def setUp(self):
        super().setUp()
        self.addCleanup(self._restore_serving)

    def _restore_serving(self):
        self.sql("DROP TABLE IF EXISTS upms_meta.fixture_exclusion")
        self.sql("DELETE FROM upms_migration.record WHERE version > %s", (migrate.CODE_VERSION,))
        self.inst.fenced.clear()                   # test only: the next test serves a fresh guard
        if self.inst.committer._lock_conn is None:
            self.inst.committer.acquire()
        if self.inst._serving is None or self.inst._serving.closed:
            self.inst.hold_serving()

    def stop_serving(self):
        """The server stops: its committer sessions and its serving session end (as at exit)."""
        self.inst.committer.close()
        self.inst.release_serving()

    def registry(self):
        return self.sql("SELECT version, state FROM upms_migration.record ORDER BY version")

    def open_to_service_roles(self):
        return self.sql("SELECT has_database_privilege('upms_core', current_database(), 'CONNECT'),"
                        " has_database_privilege('upms_worker', current_database(), 'CONNECT'),"
                        " has_database_privilege('public', current_database(), 'CONNECT')")

    def assert_migration_refused(self, reason="instance_serving"):
        before = self.registry()
        upgrade = ThreadPoolExecutor(1).submit(migrate.migrate, self.super_dsn, _step())
        try:
            upgrade.result(REFUSAL_SECONDS)
        except UpmsError as error:
            refused = error
        except TimeoutError:
            self.fail("the migrator waited instead of refusing (M2)")
        else:
            self.fail("the migration was not refused")
        self.assertEqual(refused.to_dict(), {"error": "unsupported_in_slice", "reason": reason})
        self.assertEqual(self.registry(), before)
        self.assertEqual(self.sql("SELECT to_regclass('upms_meta.fixture_exclusion') IS NULL"), [(True,)])
        # A refusal leaves the database open to the service roles, and closed to PUBLIC (M1).
        self.assertEqual(self.open_to_service_roles(), [(True, True, False)])

    def terminate_guard(self, conn=None):
        pid = (conn or self.inst._serving).info.backend_pid
        self.assertEqual(self.sql("SELECT pg_terminate_backend(%s, 5000)", (pid,)), [(True,)])

    def paused_request(self, op, args, pause):
        """Run ``op`` on the agent connection in a thread; ``pause`` blocks it at one point."""
        result = {}
        thread = threading.Thread(target=lambda: result.update(reply=self.call(self.mcp, op, **args)))
        thread.start()
        self.assertTrue(pause.reached.wait(PAUSE_SECONDS), "the request never reached its pause")
        return thread, result

    # ------------------------------------------------------------------ the migrator and the start
    def test_a_serving_instance_refuses_the_migrator_and_keeps_the_registry(self):
        self.assert_migration_refused()
        # Once the server stops, the same upgrade runs; this code then refuses to start on it.
        self.stop_serving()
        report = migrate.migrate(self.super_dsn, _step())
        self.assertEqual(self.open_to_service_roles(), [(True, True, False)])
        self.assertEqual(report.applied, [migrate.CODE_VERSION + 1])
        with self.assertRaises(UpmsError) as start:
            self.inst.hold_serving()
        self.assertEqual(start.exception.to_dict(), {"error": "schema_unsupported",
                                                     "schema_version": migrate.CODE_VERSION + 1,
                                                     "code_version": migrate.CODE_VERSION})

    def test_a_migration_in_progress_refuses_a_start_and_a_worker(self):
        self.stop_serving()
        inside, finish = threading.Event(), threading.Event()

        def hook(point):
            inside.set()
            self.assertTrue(finish.wait(PAUSE_SECONDS))
        upgrade = ThreadPoolExecutor(1).submit(migrate.migrate, self.super_dsn, _step(), hook=hook)
        self.assertTrue(inside.wait(PAUSE_SECONDS))
        try:
            # The database is closed to the service roles while the migration runs (M1, M3).
            self.assertEqual(self.open_to_service_roles(), [(False, False, False)])
            with self.assertRaises(UpmsError) as start:
                self.inst.hold_serving()
            self.assertEqual(start.exception.to_dict(),
                             {"error": "schema_unsupported", "reason": "migration_running"})
            with self.assertRaises(UpmsError) as guard:
                worker.Guard(self.worker_dsn)
            self.assertEqual(guard.exception.to_dict(),
                             {"error": "schema_unsupported", "reason": "migration_running"})
            with self.assertRaises(psycopg.OperationalError):
                psycopg.connect(self.core_dsn).close()       # no service session at all
        finally:
            finish.set()
        self.assertEqual(upgrade.result(PAUSE_SECONDS).applied, [migrate.CODE_VERSION + 1])
        self.assertEqual(self.open_to_service_roles(), [(True, True, False)])

    def test_a_held_lock_on_a_compatible_registry_refuses_a_start(self):
        """F-S16CM4-03: the lock alone refuses the start; the registry would admit it."""
        self.stop_serving()
        with psycopg.connect(self.super_dsn, autocommit=True) as holder:
            holder.execute("SELECT pg_advisory_lock(%s)", (migrate._LOCK_KEY,))
            migrate.require_current(holder)                  # compatible: only the lock refuses
            for start in (self.inst.hold_serving, lambda: worker.Guard(self.worker_dsn)):
                with self.assertRaises(UpmsError) as refused:
                    start()
                self.assertEqual(refused.exception.to_dict(),
                                 {"error": "schema_unsupported", "reason": "migration_running"})

    def test_a_second_migrator_and_the_three_party_handoff_are_refused_at_once(self):
        """M2, F-S16CM4-02: a migrator never waits, even when the holder changes under it."""
        self.stop_serving()
        with psycopg.connect(self.super_dsn, autocommit=True) as first, \
                psycopg.connect(self.super_dsn, autocommit=True) as server:
            first.execute("SELECT pg_advisory_lock(%s)", (migrate._LOCK_KEY,))
            self.assert_migration_refused("migration_running")
            # The handoff: the second migrator sees no shared holder, the first finishes, and a
            # server takes the lock shared before the second could act on what it saw.
            count = migrate._lock_holders

            def handoff(conn, mode):
                seen = count(conn, mode)
                first.execute("SELECT pg_advisory_unlock(%s)", (migrate._LOCK_KEY,))
                server.execute("SELECT pg_advisory_lock_shared(%s)", (migrate._LOCK_KEY,))
                return seen
            with patch.object(migrate, "_lock_holders", handoff):
                self.assert_migration_refused("migration_running")
            self.assertEqual(migrate._lock_holders(first, "ShareLock"), 1)

    def test_a_lone_or_lock_less_service_session_refuses_the_migrator(self):
        """M1: a worker without its guard, or a build that takes no lock, still keeps it out."""
        self.stop_serving()
        for dsn in (self.worker_dsn, self.core_dsn):
            with self.subTest(dsn=dsn.split("user=")[-1]), psycopg.connect(dsn, autocommit=True) as lone:
                lone.execute("SELECT 1")
                self.assert_migration_refused("service_sessions")
        self.assertEqual(migrate.migrate(self.super_dsn, _step()).applied, [migrate.CODE_VERSION + 1])

    def test_a_worker_guard_excludes_the_migrator_and_fences_when_lost(self):
        self.stop_serving()
        guard = worker.Guard(self.worker_dsn)
        try:
            guard.check()
            self.assert_migration_refused("instance_serving")
            self.terminate_guard(guard._conn)
            for _ in range(2):                               # never taken again (M4)
                with self.assertRaises(worker.Fenced):
                    guard.check()
            self.assertTrue(guard.lost)
        finally:
            guard.close()
        self.sql("INSERT INTO upms_migration.record(version,name,digest,state)"
                 " VALUES(%s,'fixture','fixture','applied')", (migrate.CODE_VERSION + 1,))
        with self.assertRaises(UpmsError) as incompatible:
            worker.Guard(self.worker_dsn)
        self.assertEqual(incompatible.exception.to_dict(),
                         {"error": "schema_unsupported", "schema_version": migrate.CODE_VERSION + 1,
                          "code_version": migrate.CODE_VERSION})

    # ------------------------------------------------------------------ admitted requests in flight
    def test_a_request_paused_after_admission_before_its_snapshot_blocks_the_migrator(self):
        revision = self.direct("Synthetic paused admission witness.")
        allowed, expand = daemon.OPERATIONS["expand"]
        pause = _Pause()

        def paused(conn, args):
            pause.hold()                           # admitted; no snapshot opened yet
            return expand(conn, args)
        with patch.dict(daemon.OPERATIONS, {"expand": (allowed, paused)}):
            thread, result = self.paused_request("expand", {"revision": revision, "detail": "full"}, pause)
            try:
                self.assert_migration_refused()
            finally:
                pause.release()
                thread.join(PAUSE_SECONDS)
        self.assertNotIn("error", result["reply"])
        self.assertIn("Synthetic paused admission witness.", json.dumps(result["reply"]))

    def test_a_request_paused_at_its_release_commit_blocks_the_migrator(self):
        """F-S16CM4-03: paused at ``release.before_commit``, with its right held and its response
        assembled, not at the right's acquisition."""
        revision = self.direct("Synthetic paused release witness.")
        failpoints = self.inst.delivery.failpoints
        hit = failpoints.hit
        pause, seen = _Pause(thread_only=True), {}

        def paused(name):
            if name == "release.before_commit" and threading.get_ident() != pause._main:
                frame = sys._getframe(1)
                seen["text"] = frame.f_locals["content"].text
                seen["right"] = frame.f_locals["held"].right_id
                pause.hold()
            return hit(name)
        with patch.object(failpoints, "hit", paused):
            thread, result = self.paused_request("expand", {"revision": revision, "detail": "full"}, pause)
            try:
                self.assertIn("Synthetic paused release witness.", seen["text"])
                self.assertEqual(self.sql("SELECT state FROM canonical.release_right WHERE right_id = %s",
                                          (seen["right"],)), [("held",)])
                self.assert_migration_refused()
            finally:
                pause.release()
                thread.join(PAUSE_SECONDS)
        self.assertNotIn("error", result["reply"])
        self.assertIn("Synthetic paused release witness.", json.dumps(result["reply"]))

    def test_a_transaction_past_its_fence_check_keeps_the_migrator_out_after_the_guard_is_lost(self):
        """F-S16CM4-01, M1: the guard ends, but the transaction's own session still refuses the migrator."""
        revision = self.direct("Synthetic post-fence witness.")
        committer = self.inst.committer
        begin = committer._begin
        pause = _Pause(thread_only=True)

        def paused(conn):
            out = begin(conn)
            pause.hold()                           # past the fence check, transaction open
            return out
        with patch.object(committer, "_begin", paused):
            thread, result = self.paused_request("expand", {"revision": revision, "detail": "full"}, pause)
            try:
                self.terminate_guard()
                with psycopg.connect(self.super_dsn, autocommit=True) as conn:
                    self.assertEqual(migrate._lock_holders(conn, "ShareLock"), 0)
                self.assert_migration_refused("service_sessions")
            finally:
                pause.release()
                thread.join(PAUSE_SECONDS)
        self.assertFalse(thread.is_alive())
        self.assertEqual(self.call(self.mcp, "expand", revision=revision)["error"], "fenced")

    # ------------------------------------------------------------------ paths before admission
    def test_hostcheck_and_hello_read_nothing_canonical_under_an_incompatible_registry(self):
        unknown = migrate.CODE_VERSION + 1
        refusal = {"error": "schema_unsupported", "schema_version": unknown, "code_version": migrate.CODE_VERSION}
        cli = self.connection("cli")
        self.sql("INSERT INTO upms_migration.record(version,name,digest,state)"
                 " VALUES(%s,'fixture','fixture','applied')", (unknown,))
        with (patch.object(daemon.Connection, "_backup_owner", autospec=True) as owner,
              patch.object(self.inst.authenticator, "authenticate", wraps=self.inst.authenticator.authenticate)
              as authenticate):
            reply = self.call(cli, "hostcheck")
            self.assertEqual({k: v for k, v in reply.items() if k != "id"}, refusal)
            self.assertFalse(owner.called)
            for frame in ({"op": "hello", "owner_credential": self.secret["owner"].hex(),
                           "transmitter_credential": self.secret["mcp"].hex()},
                          {"op": "indexer_hello", "credential": self.secret["indexer"].hex()}):
                with self.subTest(op=frame["op"]):
                    c = daemon.Connection(self.d, daemon.Peer(os.getpid(), os.geteuid(), os.getegid()))
                    with self.assertRaises(UpmsError) as hello:
                        c.hello(frame)
                    self.assertEqual(hello.exception.to_dict(), refusal)
                    self.assertFalse(authenticate.called)
            self.sql("DELETE FROM upms_migration.record WHERE version = %s", (unknown,))
            self.call(cli, "hostcheck")
            self.assertTrue(owner.called)
            self.connection("mcp")
            self.assertTrue(authenticate.called)

    # ------------------------------------------------------------------ a lost serving session
    def test_a_lost_serving_session_fences_requests_and_commits_and_is_never_reacquired(self):
        revision = self.direct("Synthetic lost session witness.")
        self.terminate_guard()
        for op, args in (("expand", {"revision": revision, "detail": "full"}),
                         ("get_overview", {"level": "L0", "detail": "index"})):
            reply = self.call(self.mcp, op, **args)
            self.assertEqual({k: v for k, v in reply.items() if k != "id"}, {"error": "fenced"}, op)
        self.assertTrue(self.inst.fenced.is_set())
        # A background commit (no request) is fenced at the committer's fence check.
        with psycopg.connect(self.core_dsn, autocommit=True) as conn, self.assertRaises(UpmsError) as commit:
            with conn.transaction():
                self.inst.committer._begin(conn)
        self.assertEqual(commit.exception.code, "fenced")
        # Nothing holds the lock now, but the process's sessions still keep the migrator out (M1).
        with psycopg.connect(self.super_dsn, autocommit=True) as conn:
            self.assertEqual(migrate._lock_holders(conn, "ShareLock"), 0)
        self.assert_migration_refused("service_sessions")
        # The instance never takes the lock again: not a new start, not a restore's reopening (M4).
        for reopen in (self.inst.hold_serving, self.inst.start, lambda: self.d.restore_opened({"state": "open"})):
            with self.assertRaises(UpmsError) as again:
                reopen()
            self.assertEqual(again.exception.code, "fenced")
        self.assertTrue(self.inst._serving.closed)
        self.assertEqual(self.call(self.mcp, "expand", revision=revision)["error"], "fenced")
        # Once its sessions end (the process exits), the migration runs.
        self.inst.committer.close()
        self.assertEqual(migrate.migrate(self.super_dsn, _step()).applied, [migrate.CODE_VERSION + 1])

    def test_the_daemon_watchdog_stops_a_fenced_daemon_with_its_exit_status(self):
        stopped = threading.Event()
        with patch.object(self.d, "WATCH_SECONDS", 0.05), \
                patch.object(self.d, "shutdown", side_effect=stopped.set), \
                patch.object(self.d, "_stop", threading.Event()):
            watcher = threading.Thread(target=self.d._watch_serving, daemon=True)
            watcher.start()
            time.sleep(0.3)
            self.assertFalse(stopped.is_set())             # a healthy guard keeps it serving
            self.terminate_guard()                         # no request: the watchdog notices
            self.assertTrue(stopped.wait(PAUSE_SECONDS))
            watcher.join(PAUSE_SECONDS)
        self.assertEqual(self.d.exit_status, daemon.FENCED_EXIT)
        self.assertTrue(self.inst.fenced.is_set())
        self.d.exit_status = 0

    # ------------------------------------------------------------------ cost of the check
    def test_check_cost_serial_and_concurrent_against_a_registry_connection(self):
        """Development observation (no threshold): the per-request check on the serving session
        against the per-request registry connection it replaced, serially and with 8 threads."""
        def per_call(fn, n):
            times = []
            for _ in range(n):
                t = time.perf_counter()
                fn()
                times.append((time.perf_counter() - t) * 1e3)
            return times

        def old():
            with psycopg.connect(self.core_dsn, autocommit=True) as registry:
                migrate.require_current(registry)
        serial_new = per_call(self.inst.require_serving, 400)
        serial_old = per_call(old, 200)
        with ThreadPoolExecutor(8) as pool:
            t = time.perf_counter()
            concurrent_new = [x for xs in pool.map(lambda _: per_call(self.inst.require_serving, 100), range(8))
                              for x in xs]
            wall_new = time.perf_counter() - t
            t = time.perf_counter()
            concurrent_old = [x for xs in pool.map(lambda _: per_call(old, 50), range(8)) for x in xs]
            wall_old = time.perf_counter() - t
        ping = per_call(lambda: self.call(self.mcp, "ping"), 200)
        overview = per_call(lambda: self.call(self.mcp, "get_overview", level="L0", detail="index"), 50)

        def summary(xs):
            xs = sorted(xs)
            return {"n": len(xs), "median_ms": round(statistics.median(xs), 3),
                    "p95_ms": round(xs[int(0.95 * (len(xs) - 1))], 3), "max_ms": round(xs[-1], 3)}
        record = {"record": "serving_check_cost", "finding": "F-S16CM3-01",
                  "serial": {"serving_session": summary(serial_new), "registry_connection": summary(serial_old)},
                  "concurrent_8_threads": {
                      "serving_session": {**summary(concurrent_new), "calls_per_s": round(800 / wall_new)},
                      "registry_connection": {**summary(concurrent_old), "calls_per_s": round(400 / wall_old)}},
                  "requests": {"ping_unchecked": summary(ping), "get_overview_checked": summary(overview)}}
        print(json.dumps(record, sort_keys=True))
        directory = os.environ.get("UPMS_RESIDUAL_RECORDS")
        if directory:
            os.makedirs(directory, exist_ok=True)
            with open(os.path.join(directory, f"serving_check_cost_{new_id()}.json"), "w") as out:
                json.dump(record, out, sort_keys=True, indent=1)
        self.assertEqual(len(concurrent_new), 800)


class _Pause:
    def __init__(self, thread_only=False):
        self.reached, self._go = threading.Event(), threading.Event()
        self._main = threading.get_ident() if thread_only else None
        self._once = threading.Lock()
        self._used = False

    def hold(self):
        if self._main is not None and threading.get_ident() == self._main:
            return
        with self._once:
            if self._used:
                return
            self._used = True
        self.reached.set()
        if not self._go.wait(PAUSE_SECONDS):
            raise AssertionError("the pause was never released")

    def release(self):
        self._go.set()
