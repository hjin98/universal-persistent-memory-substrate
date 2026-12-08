"""Migration and serving exclude each other (D4 §5.4; Sol's closure review, F-S16CM3-01).

A serving instance holds the migration lock shared on its serving session from before its admission
check until it stops; a migration holds it exclusively. These tests drive the real migrator against
a serving instance, including while a request is paused after admission (before its snapshot) and
while it is paused at its release commit; check the canonical paths that run before an operation's
own admission (``hostcheck``, ``hello``, ``indexer_hello``); lose the serving session; and record the
cost of the per-request check against the per-request registry connection it replaced.
"""
from __future__ import annotations

import json
import os
import statistics
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

import psycopg

from upms import daemon
from upms.db import migrate
from upms.errors import UpmsError
from upms.ids import new_id

from .test_increment16c_db import BatchFixture

PAUSE_SECONDS = 30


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
        if self.inst._serving is None or self.inst._serving.closed:
            self.inst.hold_serving()

    def registry(self):
        return self.sql("SELECT version, state FROM upms_migration.record ORDER BY version")

    def assert_migration_refused(self):
        before = self.registry()
        with self.assertRaises(UpmsError) as refused:
            migrate.migrate(self.super_dsn, _step())
        self.assertEqual(refused.exception.to_dict(),
                         {"error": "unsupported_in_slice", "reason": "migration_while_serving"})
        self.assertEqual(self.registry(), before)
        self.assertEqual(self.sql("SELECT to_regclass('upms_meta.fixture_exclusion') IS NULL"), [(True,)])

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
        self.inst.release_serving()
        report = migrate.migrate(self.super_dsn, _step())
        self.assertEqual(report.applied, [migrate.CODE_VERSION + 1])
        with self.assertRaises(UpmsError) as start:
            self.inst.hold_serving()
        self.assertEqual(start.exception.to_dict(), {"error": "schema_unsupported",
                                                     "schema_version": migrate.CODE_VERSION + 1,
                                                     "code_version": migrate.CODE_VERSION})

    def test_a_migration_in_progress_refuses_a_start(self):
        self.inst.release_serving()
        inside, finish = threading.Event(), threading.Event()

        def hook(point):
            inside.set()
            self.assertTrue(finish.wait(PAUSE_SECONDS))
        upgrade = ThreadPoolExecutor(1).submit(migrate.migrate, self.super_dsn, _step(), hook=hook)
        self.assertTrue(inside.wait(PAUSE_SECONDS))
        try:
            with self.assertRaises(UpmsError) as start:
                self.inst.hold_serving()
            self.assertEqual(start.exception.to_dict(),
                             {"error": "schema_unsupported", "reason": "migration_running"})
        finally:
            finish.set()
        self.assertEqual(upgrade.result(PAUSE_SECONDS).applied, [migrate.CODE_VERSION + 1])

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
        revision = self.direct("Synthetic paused release witness.")
        committer = self.inst.committer
        begin = committer._begin
        pause = _Pause(thread_only=True)

        def paused(conn):
            pause.hold()                           # snapshot read; release commit not yet begun
            return begin(conn)
        with patch.object(committer, "_begin", paused):
            thread, result = self.paused_request("expand", {"revision": revision, "detail": "full"}, pause)
            try:
                self.assert_migration_refused()
            finally:
                pause.release()
                thread.join(PAUSE_SECONDS)
        self.assertTrue(pause.reached.is_set())
        self.assertNotIn("error", result["reply"])
        self.assertIn("Synthetic paused release witness.", json.dumps(result["reply"]))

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
        pid = self.inst._serving.info.backend_pid
        self.assertEqual(self.sql("SELECT pg_terminate_backend(%s, 5000)", (pid,)), [(True,)])
        for op, args in (("expand", {"revision": revision, "detail": "full"}),
                         ("get_overview", {"level": "L0", "detail": "index"})):
            reply = self.call(self.mcp, op, **args)
            self.assertEqual({k: v for k, v in reply.items() if k != "id"}, {"error": "fenced"}, op)
        # A background commit (no request) is fenced at the committer's fence check.
        with psycopg.connect(self.core_dsn, autocommit=True) as conn, self.assertRaises(UpmsError) as commit:
            with conn.transaction():
                self.inst.committer._begin(conn)
        self.assertEqual(commit.exception.code, "fenced")
        # Nothing holds the lock now: an upgrade would no longer be refused, so the instance stays
        # fenced rather than reconnecting.
        with psycopg.connect(self.super_dsn, autocommit=True) as conn:
            self.assertEqual(migrate._lock_holders(conn, "ShareLock"), 0)
        self.assertEqual(self.call(self.mcp, "expand", revision=revision)["error"], "fenced")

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
