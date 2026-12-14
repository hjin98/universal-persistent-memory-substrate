"""Serving admission and fail-stop in process (D4 §5.4; the migration and serving contract,
proposal 0.4, M2, M4 to M6; Sol's reviews F-S16CM3-01, F-S16CM4-01, F-S16CM5-04 and -05,
F-S16CM6-04 and -05).

Under 0.2 an upgrade migrates only on an isolated server, after a verified stop, so exclusion is
tested with processes (``test_migration_contract.py``). These tests drive the in-process parts: a
second migrator refused at once and writing nothing (M2); the worker's serving session, its
registry refusals (an unknown version, and ``registry_unreadable`` on a schema before migration 45)
and its check after opening a session (M4); a request admitted before the serving session is lost,
which may read but whose release (a canonical transaction begun after the loss) is refused as
``release_unavailable``, and a transaction already begun, which ends on its own session, while every
later frame is ``fenced`` (M5); the canonical paths that run before an operation's own admission (``hostcheck``,
``hello``, ``indexer_hello``; M6); one sticky fence for every frame (``ping`` and both hello forms on
the wire), never cleared and never re-admitted (a restore's reopening included), and a released
session told apart from a lost one; the daemon's watchdog; and the cost of the per-request check.
"""
from __future__ import annotations

import io
import json
import os
import statistics
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

import psycopg
from psycopg.conninfo import make_conninfo

from upms import daemon, protocol, worker
from upms import release as release_module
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
        self.sql("GRANT USAGE ON SCHEMA upms_migration TO upms_worker")
        self.sql("DROP TABLE IF EXISTS upms_meta.fixture_exclusion")
        self.sql("DELETE FROM upms_migration.record WHERE version > %s", (migrate.CODE_VERSION,))
        try:
            self.inst.require_serving(registry=False)   # a loss no check found yet is found here
            healthy = True
        except UpmsError:
            healthy = False
        self.inst.fenced.clear()                   # test only: the next test serves a fresh session
        if self.inst.committer._lock_conn is None:
            self.inst.committer.acquire()
        if not healthy:
            with self.inst._serving_mutex:
                self.inst._serving = None
                self.inst._serving_state = "never_held"
            self.inst.hold_serving()

    def registry(self):
        return self.sql("SELECT version, state FROM upms_migration.record ORDER BY version")

    def terminate_guard(self, conn=None):
        pid = (conn or self.inst._serving).info.backend_pid
        self.assertEqual(self.sql("SELECT pg_terminate_backend(%s, 5000)", (pid,)), [(True,)])

    def role_sessions(self, role):
        return self.sql("SELECT count(*) FROM pg_stat_activity WHERE usename = %s"
                        " AND datname = current_database()", (role,))[0][0]

    def paused_request(self, op, args, pause):
        """Run ``op`` on the agent connection in a thread; ``pause`` blocks it at one point."""
        result = {}
        thread = threading.Thread(target=lambda: result.update(reply=self.call(self.mcp, op, **args)))
        thread.start()
        self.assertTrue(pause.reached.wait(PAUSE_SECONDS), "the request never reached its pause")
        return thread, result

    def wire_hello(self, frame):
        """``frame`` through ``Daemon.serve``, as a socket peer sends it; the first reply frame."""
        wire = io.BytesIO()
        protocol.write_frame(wire, frame)
        wire.seek(0)
        response = io.BytesIO()
        self.d.serve(daemon.Connection(self.d, daemon.Peer(os.getpid(), os.geteuid(), os.getegid())),
                     wire, response)
        return json.loads(response.getvalue())

    # ------------------------------------------------------------------ the migrator (M2)
    def test_a_second_migrator_is_refused_at_once_and_writes_nothing(self):
        before = self.registry()
        with psycopg.connect(self.super_dsn, autocommit=True) as first:
            first.execute("SELECT pg_advisory_lock(%s)", (migrate._LOCK_KEY,))
            # F-S16CM5-08, -06-06, -07-07: a migrator that waits is ended by its own session's name and
            # proven ended before the lock (and the fixture) is released, on every path out of here.
            name = "fixture-migrator-" + new_id()
            upgrade = ThreadPoolExecutor(1).submit(
                migrate.migrate, make_conninfo(self.super_dsn, application_name=name), _step())
            refused = None
            try:
                upgrade.result(REFUSAL_SECONDS)
            except UpmsError as error:
                refused = error
            except TimeoutError:
                pass
            finally:
                try:
                    if not upgrade.done():
                        first.execute("SELECT pg_terminate_backend(pid, 5000) FROM pg_stat_activity"
                                      " WHERE application_name = %s", (name,))
                        upgrade.exception(PAUSE_SECONDS)
                finally:
                    if not upgrade.done():
                        os._exit(70)
            self.assertIsNotNone(refused, "the migrator waited or migrated instead of refusing (M2)")
        self.assertEqual(refused.to_dict(), {"error": "unsupported_in_slice", "reason": "migration_running"})
        self.assertEqual(self.registry(), before)
        self.assertEqual(self.sql("SELECT to_regclass('upms_meta.fixture_exclusion') IS NULL"), [(True,)])

    # ------------------------------------------------------------------ the worker (M4, M5)
    def test_a_worker_serving_session_admits_refuses_and_fences(self):
        guard = worker.Guard(self.worker_dsn)
        try:
            guard.check()
            w = worker.Worker(self.inst.cfg.tenant, self.worker_dsn, None, None, guard=guard)
            w.connect().close()                              # the serving session is alive: used
            self.terminate_guard(guard._conn)
            # A session opened after the loss is closed unused, and the worker is fenced (M4).
            with self.assertRaises(worker.Fenced):
                w.connect()
            for _ in range(2):                               # never taken again (M5)
                with self.assertRaises(worker.Fenced):
                    guard.check()
            self.assertTrue(guard.lost)
            for _ in range(100):
                if self.role_sessions("upms_worker") == 0:
                    break
                time.sleep(0.05)
            self.assertEqual(self.role_sessions("upms_worker"), 0)
        finally:
            guard.close()
        self.sql("INSERT INTO upms_migration.record(version,name,digest,state)"
                 " VALUES(%s,'fixture','fixture','applied')", (migrate.CODE_VERSION + 1,))
        with self.assertRaises(UpmsError) as incompatible:
            worker.Guard(self.worker_dsn)
        self.assertEqual(incompatible.exception.to_dict(),
                         {"error": "schema_unsupported", "schema_version": migrate.CODE_VERSION + 1,
                          "code_version": migrate.CODE_VERSION})

    def test_a_worker_that_may_not_read_the_registry_is_refused_by_sqlstate(self):
        """F-S16CM5-05: a schema before migration 45 gives the worker no access to the registry."""
        self.sql("REVOKE USAGE ON SCHEMA upms_migration FROM upms_worker")
        with self.assertRaises(UpmsError) as refused:
            worker.Guard(self.worker_dsn)
        self.assertEqual(refused.exception.to_dict(), {"error": "schema_unsupported", "reason": "registry_unreadable"})
        self.assertEqual(self.role_sessions("upms_worker"), 0)

    # ------------------------------------------------------------------ admitted work in flight (M5)
    def test_a_request_admitted_before_the_loss_releases_nothing_and_later_frames_are_fenced(self):
        revision = self.direct("Synthetic paused admission witness.")
        allowed, expand = daemon.OPERATIONS["expand"]
        pause = _Pause()

        def paused(conn, args):
            pause.hold()                           # admitted; no snapshot opened yet
            return expand(conn, args)
        with patch.dict(daemon.OPERATIONS, {"expand": (allowed, paused)}):
            thread, result = self.paused_request("expand", {"revision": revision, "detail": "full"}, pause)
            try:
                self.terminate_guard()
                # The next checked frame finds the loss; from then on ``ping`` too is fenced (M5).
                self.assertEqual(self.call(self.mcp, "get_overview", level="L0", detail="index")["error"], "fenced")
                self.assertEqual(self.call(self.mcp, "ping")["error"], "fenced")
            finally:
                pause.release()
                thread.join(PAUSE_SECONDS)
        # It could still read, but its release is a canonical transaction begun after the loss: refused,
        # so it answers ``release_unavailable`` (I-78) and no content (M5).
        self.assertEqual({k: v for k, v in result["reply"].items() if k != "id"}, {"error": "release_unavailable"})
        self.assertNotIn("Synthetic paused admission witness.", json.dumps(result["reply"]))
        self.assertEqual(self.call(self.mcp, "expand", revision=revision)["error"], "fenced")

    def test_a_transaction_begun_before_the_loss_ends_on_its_own_session(self):
        revision = self.direct("Synthetic post-fence witness.")
        committer = self.inst.committer
        begin, commit = committer._begin, release_module.commit
        pause = _Pause(thread_only=True)
        releasing = threading.local()

        def release_commit(*args, **kwargs):
            releasing.on = True
            try:
                return commit(*args, **kwargs)
            finally:
                releasing.on = False

        def paused(conn):
            out = begin(conn)
            if getattr(releasing, "on", False):
                pause.hold()                       # the release's own transaction, past its begin check
            return out
        with patch.object(committer, "_begin", paused), patch.object(release_module, "commit", release_commit):
            thread, result = self.paused_request("expand", {"revision": revision, "detail": "full"}, pause)
            try:
                self.terminate_guard()
            finally:
                pause.release()
                thread.join(PAUSE_SECONDS)
        self.assertFalse(thread.is_alive())
        # Its begin check passed before the loss: it commits on its own session and its reply is handed
        # to the send owner with a ``committed`` right, which alone lets nothing out (contract 0.4, M5).
        self.assert_released(result["reply"], "Synthetic post-fence witness.")
        self.assertEqual(self.call(self.mcp, "expand", revision=revision)["error"], "fenced")

    def assert_released(self, reply, text):
        self.assertIn("result", reply, reply)
        self.assertIn(text, json.dumps(reply))
        right = reply["result"]["right_id"]
        self.assertEqual(self.sql("SELECT state FROM canonical.release_right WHERE right_id = %s", (right,)),
                         [("committed",)])

    def held_at(self, name, op, args):
        """``op`` on the agent connection in a thread, held at the failpoint ``name``."""
        failpoints = self.inst.delivery.failpoints        # the fixture replaces the instance's own
        self.addCleanup(failpoints._released[name].clear)
        result = {}
        with patch.dict(failpoints.armed, {name: "hold"}):
            thread = threading.Thread(target=lambda: result.update(reply=self.call(self.mcp, op, **args)))
            thread.start()
            deadline = time.monotonic() + PAUSE_SECONDS
            while name not in failpoints.fired:
                self.assertLess(time.monotonic(), deadline, f"the request never reached {name}")
                time.sleep(0.01)
            try:
                self.terminate_guard()
            finally:
                failpoints.release(name)
                thread.join(PAUSE_SECONDS)
        self.assertFalse(thread.is_alive())
        return result["reply"]

    def test_a_release_whose_transaction_begins_after_the_loss_is_refused_before_commit(self):
        """Loss at the pre-release-commit point: the release transaction's begin check comes after the
        loss, so it is refused, ``release_unavailable`` and no content (M5)."""
        revision = self.direct("Synthetic pre-commit witness.")
        reply = self.held_at("release.before_commit", "expand", {"revision": revision, "detail": "full"})
        self.assertEqual({k: v for k, v in reply.items() if k != "id"}, {"error": "release_unavailable"})
        self.assertNotIn("Synthetic pre-commit witness.", json.dumps(reply))
        self.assertTrue(self.inst.fenced.is_set())

    def test_a_release_committed_before_the_loss_is_handed_over(self):
        """Loss at the pre-send point: the release committed on the admitted server, so its reply is
        handed over; its send still needs ``begin_send`` (contract 0.4, M5; ``LiveSocket``)."""
        revision = self.direct("Synthetic pre-send witness.")
        reply = self.held_at("release.after_commit_before_send", "expand", {"revision": revision, "detail": "full"})
        self.assert_released(reply, "Synthetic pre-send witness.")
        # Nothing checked the session after the loss; the next checked frame finds it, then ``ping``.
        self.assertEqual(self.call(self.mcp, "get_overview", level="L0", detail="index")["error"], "fenced")
        self.assertEqual(self.call(self.mcp, "ping")["error"], "fenced")

    def test_a_request_whose_server_went_away_gets_a_typed_answer_on_its_live_connection(self):
        """The server is gone under an admitted request (its session fails): the answer is typed and
        the connection stays (contract 0.4, M5): ``release_unavailable`` to an agent, ``fenced``
        otherwise. EOF only when the daemon exits."""
        def gone(conn, args):
            self.terminate_guard()
            raise psycopg.OperationalError("server closed the connection unexpectedly")
        cli = self.connection("cli")
        allowed, _ = daemon.OPERATIONS["expand"]
        with patch.dict(daemon.OPERATIONS, {"expand": (allowed, gone)}):
            reply = self.d.dispatch(self.mcp, {"id": 3, "op": "expand", "args": {"revision": new_id()}})
        self.assertEqual(reply, {"id": 3, "error": "release_unavailable"})
        self.assertEqual(self.d.dispatch(self.mcp, {"id": 4, "op": "ping", "args": {}}), {"id": 4, "error": "fenced"})
        self.assertEqual(self.d.dispatch(cli, {"id": 5, "op": "status", "args": {}}), {"id": 5, "error": "fenced"})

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

    # ------------------------------------------------------------------ a lost serving session (M5)
    def test_a_lost_serving_session_fences_every_frame_and_is_never_readmitted(self):
        revision = self.direct("Synthetic lost session witness.")
        self.terminate_guard()
        for op, args in (("expand", {"revision": revision, "detail": "full"}),
                         ("get_overview", {"level": "L0", "detail": "index"}), ("ping", {})):
            reply = self.call(self.mcp, op, **args)
            self.assertEqual({k: v for k, v in reply.items() if k != "id"}, {"error": "fenced"}, op)
        self.assertTrue(self.inst.fenced.is_set())
        # Both hello forms, on the wire, say ``fenced`` (not ``unauthenticated``).
        for frame in ({"op": "hello", "owner_credential": self.secret["owner"].hex(),
                       "transmitter_credential": self.secret["mcp"].hex()},
                      {"op": "indexer_hello", "credential": self.secret["indexer"].hex()}):
            with self.subTest(op=frame["op"]):
                self.assertEqual(self.wire_hello(frame), {"error": "fenced"})
        # A background commit (no request) is fenced at the committer's check.
        with psycopg.connect(self.core_dsn, autocommit=True) as conn, self.assertRaises(UpmsError) as commit:
            with conn.transaction():
                self.inst.committer._begin(conn)
        self.assertEqual(commit.exception.code, "fenced")
        # Never admitted again: not a new start, not a restore's reopening (M5).
        for reopen in (self.inst.hold_serving, self.inst.start, lambda: self.d.restore_opened({"state": "open"})):
            with self.assertRaises(UpmsError) as again:
                reopen()
            self.assertEqual(again.exception.code, "fenced")
        self.assertEqual(self.call(self.mcp, "expand", revision=revision)["error"], "fenced")

    def test_the_fence_answers_first_for_every_decoded_frame(self):
        """F-S16CM6-04: once fenced, no earlier answer: an unknown operation, a transmitter not allowed,
        a malformed argument shape, and a quiescing daemon all answer ``fenced`` (contract 0.4, M5)."""
        cli = self.connection("cli")
        self.terminate_guard()
        self.assertEqual(self.call(self.mcp, "get_overview", level="L0", detail="index")["error"], "fenced")
        frames = ((self.mcp, {"id": 1, "op": "no_such_operation", "args": {}}),
                  (self.mcp, {"id": 2, "op": "config_apply", "args": {}}),
                  (self.mcp, {"id": 3, "op": "expand", "args": []}),
                  (cli, {"id": 4, "op": "status", "args": {}, "extra": 1}))
        for conn, frame in frames:
            with self.subTest(op=frame["op"]):
                self.assertEqual(conn.handle(frame), {"id": frame["id"], "error": "fenced"})
                self.assertEqual(self.d.dispatch(conn, frame), {"id": frame["id"], "error": "fenced"})
        with patch.object(self.d, "_quiescing", True):
            self.assertEqual(self.d.dispatch(cli, {"id": 6, "op": "status", "args": {}}), {"id": 6, "error": "fenced"})
        for frame in ({"op": "ping", "args": {}}, {"id": "7", "op": "ping", "args": {}}):
            with self.subTest(frame=frame), self.assertRaises(protocol.ProtocolError):
                self.d.dispatch(cli, frame)                # no well-formed ID: the connection closes

    def test_a_fence_set_while_a_request_waits_for_admission_precedes_quiescing(self):
        """F-S16CM7-05: the fence and the quiescing flag are read together, the fence first."""
        cli, fenced, lock = self.connection("cli"), self.inst.fenced, self.d._admission

        class Admission:
            def __enter__(self):
                lock.acquire()
                fenced.set()                               # set by another thread just before admission

            def __exit__(self, *exc):
                lock.release()
        with patch.object(self.d, "_quiescing", True), patch.object(self.d, "_admission", Admission()):
            self.assertEqual(self.d.dispatch(cli, {"id": 1, "op": "status", "args": {}}), {"id": 1, "error": "fenced"})

    def test_a_held_session_found_closed_at_start_is_lost_not_replaced(self):
        """F-S16CM6-04: ``start()`` with a held session already closed fences; it never opens another."""
        old = self.inst._serving
        old.close()
        with patch.object(migrate, "serve", side_effect=AssertionError("reopened")):
            with self.assertRaises(UpmsError) as started:
                self.inst.start()
        self.assertEqual(started.exception.code, "fenced")
        self.assertTrue(self.inst.fenced.is_set())
        self.assertIs(self.inst._serving, old)
        self.assertEqual(self.inst._serving_state, "lost")

    def test_a_closed_serving_session_fences_and_a_released_one_does_not(self):
        """F-S16CM5-04: one sticky transition, however the loss is found."""
        self.inst.release_serving()                          # on purpose: stopping, not lost
        with self.assertRaises(UpmsError):
            self.inst.require_serving()
        self.assertFalse(self.inst.fenced.is_set())
        self.inst.hold_serving()                             # a released instance may serve again
        self.inst.require_serving()
        self.inst._serving.close()                           # found already closed: lost
        with self.assertRaises(UpmsError) as lost:
            self.inst.require_serving(registry=False)
        self.assertEqual(lost.exception.code, "fenced")
        self.assertTrue(self.inst.fenced.is_set())
        with self.assertRaises(UpmsError):
            self.inst.hold_serving()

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
