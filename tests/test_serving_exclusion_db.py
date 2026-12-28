"""Serving admission and fail-stop in process (D4 §5.4; the migration and serving contract,
proposal 0.4, M2, M4 to M6; Sol's reviews F-S16CM3-01, F-S16CM4-01, F-S16CM5-04 and -05,
F-S16CM6-04 and -05).

Under 0.2 an upgrade migrates only on an isolated server, after a verified stop, so exclusion is
tested with processes (``test_migration_contract.py``). These tests drive the in-process parts: a
second migrator refused at once and writing nothing (M2); the worker's serving session, its
registry refusals (an unknown version, and ``registry_unreadable`` on a schema before migration 45)
and its check after opening a session (M4); a request admitted before the serving session is lost,
which may read but whose release (a canonical transaction begun after the loss) is refused as
``release_unavailable``, while an earlier transaction can commit, and every later
frame is ``fenced`` (M5); each effect stopped directly before it happens, and the session ended there
(D4 0.86 §5.4: a transaction start, an entry of the log's file, a key, an answer and the greeting); the canonical paths that run before an operation's own admission (``hostcheck``,
``hello``, ``indexer_hello``; M6); one sticky fence for every frame (``ping`` and both hello forms on
the wire), never cleared and never re-admitted (a restore's reopening included), and a released
session told apart from a lost one; the daemon's watchdog; and the cost of the per-request check.
"""
from __future__ import annotations

import io
import json
import os
import socket
import statistics
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from unittest.mock import patch

import psycopg
from psycopg.conninfo import make_conninfo

from upms import daemon, logged, outbox, protocol, replica, worker
from upms import release as release_module
from upms.db import migrate, serving
from upms.errors import UpmsError
from upms.ids import new_id

from .base import database_outage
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
        self.addCleanup(lambda: self.inst.logged.resolve_unresolved())    # no test sees an entry of another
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

    def given(self, conn, frame):
        """The answer to one frame as the peer gets it."""
        wire = io.BytesIO()
        self.d.hand_over(conn, wire, self.d.dispatch(conn, frame))
        return json.loads(wire.getvalue())

    def lost_correction(self, revision):
        """A correction during which the serving session is lost. The process "answers `fenced`" at once (§5.4
        Serving), perhaps before the operation has ended: only its end shows what it left."""
        try:
            self.assertEqual(self.given(self.connection("cli"), {"id": 3, "op": "correct", "args": {
                "request_id": new_id(), "target_revision": revision, "replacement": "Late."}}),
                {"id": 3, "error": "fenced"})
        finally:
            with self.inst.logged._lock:
                pass

    def left_by(self, position):
        """The outcome in the canonical row of the entry at ``position``, if it has one."""
        return self.sql("SELECT outcome FROM canonical.idempotency WHERE log_position = %s", (position,))

    def decided_by_the_next_start(self, position, outcome):
        """The next start decides the entry before anybody asks again, and the start after it writes nothing (§14.2)."""
        type(self).restart()
        log = self.inst.logged.log
        self.assertEqual(log.unresolved_positions(), [])
        self.assertEqual(self.left_by(position), [(outcome,)])
        self.assertEqual(log.resolved()[position].body["kind"], {"committed": "commit", "void": "void"}[outcome])
        raw = log.local.raw()
        type(self).restart()
        self.assertTrue(self.inst.logged.log.local.raw() == raw, "a start without an open entry wrote to the log")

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

    def test_reused_session_checks_each_begin_and_single_statement(self):
        from upms.db.serving import connect

        with connect(self.inst.core_conninfo, autocommit=True) as conn:
            with conn.transaction():
                self.assertEqual(conn.execute("SELECT 1").fetchone(), (1,))
                self.terminate_guard()
                with self.assertRaises(UpmsError):
                    self.inst.require_serving(registry=False)
                self.assertEqual(conn.execute("SELECT 2").fetchone(), (2,))
            for kind in ("explicit", "autocommit", "implicit"):
                with self.subTest(kind=kind):
                    with self.assertRaises(UpmsError) as refused:
                        if kind == "explicit":
                            with conn.transaction():
                                self.fail("BEGIN admitted")
                        else:
                            conn.autocommit = kind == "autocommit"
                            conn.execute("SELECT 3")
                    self.assertEqual(refused.exception.code, "fenced")
                    self.assertEqual(conn.info.transaction_status, psycopg.pq.TransactionStatus.IDLE)

    def test_the_sixth_run_of_a_statement_is_checked_too(self):
        """F-B22-05: psycopg would send PREPARE first, and only that would be checked."""
        from contextlib import contextmanager
        from upms.db.serving import ServingDSN, connect
        lost, last = [], []

        @contextmanager
        def admit():
            if lost:
                raise UpmsError("fenced")
            yield
            lost.extend(last)                            # the loss comes directly after what was admitted

        with connect(ServingDSN(str(self.inst.core_conninfo), admit), autocommit=True) as conn:
            for number in range(5):
                conn.execute("SELECT %s::int", (number,))
            last.append(True)
            before = conn.execute("SELECT %s::int", (5,)).fetchone()
            self.assertEqual((before, bool(lost)), ((5,), True))
            self.assertEqual(self.sql("SELECT 1"), [(1,)])
            with self.assertRaises(UpmsError):
                conn.execute("SELECT %s::int", (6,))
            self.assertEqual(len(conn._prepared._names), 0, "a statement ran after a PREPARE that alone was checked")

    def test_a_worker_cut_between_scope_lock_and_blocked_notice_sends_no_frame(self):
        from upms.client import IndexClient, Client
        guard = worker.Guard(self.worker_dsn)
        self.addCleanup(guard.close)
        cli = IndexClient.__new__(IndexClient)
        Client.__init__(cli, "", b"", b"")
        cli.guard = guard
        cli._sock, peer = socket.socketpair()
        cli._r, cli._w = cli._sock.makefile("rb"), cli._sock.makefile("wb")
        w = worker.Worker(self.inst.cfg.tenant, self.worker_dsn, None, cli, guard=guard)

        def blocked(*_):
            self.terminate_guard(guard._conn)
            with self.assertRaises(worker.Fenced):
                guard.check()
            return False

        with peer, patch.object(w, "_lock_scope", blocked):
            self.addCleanup(cli.close)
            with patch("upms.client.read_frame", return_value={"id": 1, "result": {}}), self.assertRaises(worker.Fenced):
                w.build(self.scope, worker.APPEND, lane="ordinary")
            peer.settimeout(1)
            self.assertEqual(peer.recv(1), b"")

    def test_worker_client_refuses_a_key_at_send_and_discards_a_late_reply(self):
        from upms.client import IndexClient, Client

        for cut in ("send", "reply"):
            with self.subTest(cut=cut):
                guard = worker.Guard(self.worker_dsn)
                self.addCleanup(guard.close)
                cli = IndexClient.__new__(IndexClient)
                Client.__init__(cli, "", b"", b"")
                cli.guard = guard
                cli._sock, peer = socket.socketpair()
                cli._r, cli._w = cli._sock.makefile("rb"), cli._sock.makefile("wb")
                with peer:
                    def lose(*args, **kwargs):
                        self.terminate_guard(guard._conn)
                        return {"id": 1, "result": {"key": "synthetic"}}

                    from upms import client
                    encode = client.encode_frame

                    def encoded(*args, **kwargs):
                        data = encode(*args, **kwargs)
                        if cut == "send":
                            lose()
                        return data

                    with patch.object(client, "encode_frame", encoded), patch.object(client, "read_frame", lose), \
                            self.assertRaises(worker.Fenced):
                        cli.call("index_key", unit=new_id())
                    peer.settimeout(1)
                    self.assertEqual(bool(peer.recv(4096)), cut == "reply")
                    self.assertIsNone(cli._sock)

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

    def test_loss_after_release_begin_before_begin_send_withholds_the_content(self):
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
        rights = [right for right, in self.sql("SELECT right_id FROM canonical.release_right")]
        with patch.object(committer, "_begin", paused), patch.object(release_module, "commit", release_commit):
            thread, result = self.paused_request("expand", {"revision": revision, "detail": "full"}, pause)
            try:
                self.terminate_guard()
                with self.assertRaises(UpmsError):
                    self.inst.require_serving(registry=False)
            finally:
                pause.release()
                thread.join(PAUSE_SECONDS)
        self.assertFalse(thread.is_alive())
        # The transaction crossed BEGIN before the loss. Exercise the handoff as well as the stored right.
        self.assertIn("result", result["reply"])
        wire = io.BytesIO()
        self.d.hand_over(self.mcp, wire, result["reply"])
        self.assertEqual(json.loads(wire.getvalue()), {"id": result["reply"]["id"], "error": "fenced"})
        self.assertEqual(self.sql("SELECT state FROM canonical.release_right WHERE right_id <> ALL(%s)", (rights,)),
                         [("committed",)])
        self.assertEqual(self.call(self.mcp, "expand", revision=revision)["error"], "fenced")

    # ------------------------------------------------------------------ the last moment before each effect (§5.4)
    def test_an_entry_paused_before_its_append_is_not_appended_after_the_loss(self):
        log = self.inst.logged.log
        revision = self.direct("Synthetic target of a paused entry.")
        raw = log.local.raw()

        def lose(name):
            if name == "log.before_local_append":
                reached.append(name)
                self.terminate_guard()
        reached = []
        with patch.object(log, "hook", lose):
            self.lost_correction(revision)
        self.assertEqual(reached, ["log.before_local_append"])
        self.assertTrue(log.local.raw() == raw, "an entry was appended after the loss")
        self.assertEqual(log.unresolved_positions(), [])

    def lose_inside_the_transaction(self, *, end_its_session):
        """Lose the serving session after the correction's canonical row is written and before its commit; with
        ``end_its_session`` the transaction's own session ends too, and the transaction with it."""
        ops, committer = self.inst.logged, self.inst.committer
        revision = self.direct("Synthetic correction cut.")
        store = committer._store_result

        def late(txn, **fields):
            store(txn, **fields)
            if fields["log_position"] is not None:
                self.terminate_guard()
                with self.assertRaises(UpmsError):
                    self.inst.require_serving(registry=False)
                if end_its_session:
                    self.terminate_guard(txn.conn)
                reached.append(fields["log_position"])
        reached = []
        with patch.object(committer, "_store_result", late):
            self.lost_correction(revision)
        position, = reached
        self.assertEqual(ops.log.unresolved_positions(), [position])
        return position, revision

    def test_a_correction_lost_inside_the_transaction_is_decided_from_its_receipt(self):
        """A transaction begun before the loss may still commit; its decision waits for the next start."""
        position, _ = self.lose_inside_the_transaction(end_its_session=False)
        self.assertEqual(self.left_by(position), [("committed",)])
        self.decided_by_the_next_start(position, "committed")

    def test_a_correction_rolled_back_by_the_loss_is_decided_from_the_current_state(self):
        """Without a canonical row the next start runs steps 3 and 4 of §14.2: the entry commits if its
        preconditions still hold, and is ``void`` if they fail."""
        for target_gone, outcome in ((False, "committed"), (True, "void")):
            with self.subTest(outcome=outcome):
                position, revision = self.lose_inside_the_transaction(end_its_session=True)
                self.assertEqual(self.left_by(position), [])
                if target_gone:                   # a newer revision of the target, as another entry could leave
                    self.sql("INSERT INTO canonical.record SELECT (jsonb_populate_record(r, jsonb_build_object("
                             "'revision_id', %s::text, 'commit_position', t.last_position))).*"
                             " FROM canonical.record r JOIN upms_meta.tenant t USING (tenant_id)"
                             " WHERE revision_id = %s", (new_id(), revision))
                self.decided_by_the_next_start(position, outcome)

    def test_a_decision_paused_before_its_append_is_left_to_the_next_start(self):
        ops = self.inst.logged
        revision = self.direct("Synthetic target of a paused decision.")

        def lose(name):
            if name == "commit.before_decision":
                self.terminate_guard()
        with patch.object(ops, "hook", lose):
            self.lost_correction(revision)
        position = ops.log.head
        self.assertEqual(ops.log.unresolved_positions(), [position])
        self.assertEqual(self.left_by(position), [("committed",)])
        self.decided_by_the_next_start(position, "committed")

    def test_loss_before_begin_excludes_the_lease_and_consumer(self):
        committer = self.inst.committer
        segment, attempt, process = new_id(), new_id(), "fixture"
        committer.internal(lambda txn: release_module.register_worker(
            txn, attempt=attempt, segment=segment, process_id=process, scope=self.scope, epoch=0))

        def end():                      # else the barrier of a later test's correction waits for this attempt
            self._restore_serving()
            self.assertTrue(release_module.end_worker(committer, attempt, process))
        self.addCleanup(end)
        self.direct("Synthetic outbox witness.")
        consumer = self.inst.projection
        with psycopg.connect(self.core_dsn, autocommit=True) as conn:
            before = consumer.watermark(conn)
            leases = ("SELECT barrier_epochs_at_check -> 'leases' FROM canonical.release_right WHERE right_id = %s", (attempt,))
            registered = self.sql(*leases)
            self.terminate_guard()
            with self.assertRaises(UpmsError) as refused:
                release_module.register_lease(committer, attempt, process, lambda: None,
                                              {"until": release_module.process.elapsed() + 60})
            self.assertEqual(refused.exception.code, "fenced")
            self.assertEqual(self.sql(*leases), registered)
            with self.assertRaises(UpmsError) as blocked:
                consumer.run()
            self.assertEqual(blocked.exception.code, "fenced")
            self.assertEqual(consumer.watermark(conn), before)

    def test_the_greeting_is_checked_when_it_is_handed_over(self):
        frame = {"op": "hello", "owner_credential": self.secret["owner"].hex(),
                 "transmitter_credential": self.secret["mcp"].hex()}
        self.assertIn("result", self.wire_hello(frame))
        hello = daemon.Connection.hello

        def lost_after(conn, first):
            greeting = hello(conn, first)
            self.terminate_guard()
            return greeting
        with patch.object(daemon.Connection, "hello", lost_after):
            self.assertEqual(self.wire_hello(frame), {"error": "fenced"})

    def test_socket_handoff_has_a_deadline_and_never_blocks(self):
        from contextlib import nullcontext

        class Full:
            def send(inner, data, flags):
                self.assertTrue(flags & socket.MSG_DONTWAIT)
                raise BlockingIOError

        with patch.object(protocol.select, "poll"), \
                patch.object(protocol.time, "monotonic", side_effect=[0, 0, 6]), self.assertRaises(TimeoutError):
            protocol.send_frame(Full(), b"x", nullcontext)

    def test_a_steady_reader_gets_the_whole_answer_however_long_it_takes(self):
        """F-RP26-03: five seconds are for each piece. A limit for the whole frame stays one."""
        from contextlib import nullcontext
        clock = [0]

        class Slow:
            def send(inner, data, flags):
                clock[0] += 3
                return 1

        with patch.object(protocol.select, "poll"), \
                patch.object(protocol.time, "monotonic", side_effect=lambda: clock[0]):
            protocol.send_frame(Slow(), b"four", nullcontext)
            self.assertEqual(clock, [12])
            with self.assertRaises(TimeoutError):
                protocol.send_frame(Slow(), b"four", nullcontext, timeout=5)

    def test_an_answer_that_waits_for_its_reader_ends_at_the_loss(self):
        """Its first pieces are in the socket, and the rest waits for room: the reader gets no whole frame."""
        ours, theirs = socket.socketpair()
        answer, ended = {"id": 1, "result": "x" * (4 << 20)}, []

        def give():
            with ours, ours.makefile("wb") as wfile:
                try:
                    self.d.hand_over(self.mcp, wfile, answer)
                except protocol.ProtocolError as error:
                    ended.append(error)
        for lost in (False, True):
            with self.subTest(lost=lost):
                if lost:
                    ours, theirs = socket.socketpair()
                ours.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 4096)
                thread = threading.Thread(target=give, daemon=True)
                thread.start()
                with theirs, theirs.makefile("rb") as reader:
                    got = reader.read(1)
                    if lost:
                        self.terminate_guard()
                    got += reader.read()
                thread.join(PAUSE_SECONDS)
                self.assertFalse(thread.is_alive())
                self.assertEqual(got.endswith(b"\n"), not lost)
                self.assertEqual(len(ended), lost)
                if not lost:
                    self.assertTrue(json.loads(got) == answer)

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

    def test_a_release_committed_before_the_loss_is_not_given_out(self):
        """Loss with the answer ready and unsent: its release committed, and the client gets ``fenced`` all
        the same (D4 0.86 §5.4; contract 0.4 handed it over)."""
        revision = self.direct("Synthetic pre-send witness.")
        allowed, expand = daemon.OPERATIONS["expand"]

        def lost_after(conn, args):
            ready = expand(conn, args)
            self.assertIn("Synthetic pre-send witness.", json.dumps(ready))
            self.terminate_guard()
            return ready
        with patch.dict(daemon.OPERATIONS, {"expand": (allowed, lost_after)}):
            reply = self.given(self.mcp, {"id": 3, "op": "expand", "args": {"revision": revision, "detail": "full"}})
        self.assertEqual(reply, {"id": 3, "error": "fenced"})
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
        # A background commit is refused before BEGIN.
        with self.assertRaises(UpmsError) as commit:
            self.inst.committer.internal(lambda txn: self.fail("began after loss"))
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


class StartOutage(BatchFixture):
    """C-18-37 with Amendment 26 (D-237): what a start answers when the primary database is out."""

    OUTAGE = {"error": "payload_unavailable", "reason": "database"}

    def setUp(self):
        super().setUp()
        self.addCleanup(type(self).restart)

    @contextmanager
    def at_the_statement(self, act, text="", of=lambda instance, conn: True):
        """``act(instance, conn)`` before the first statement with ``text`` on a session that ``of`` accepts."""
        execute, seen, holder = psycopg.Cursor.execute, [], type(self)

        def acted(cursor, query, *args, **named):
            conn = cursor.connection
            if not seen and isinstance(conn, serving._Session) and text in str(query) and of(holder.inst, conn):
                seen.append(query)
                act(holder.inst, conn)
            return execute(cursor, query, *args, **named)

        with patch.object(psycopg.Cursor, "execute", acted):
            yield
        self.assertEqual(len(seen), 1, "the step was never reached")

    def end(self, *conns):
        for conn in conns:
            self.sql("SELECT pg_terminate_backend(%s, 5000)", (conn.info.backend_pid,))

    def refused(self):
        with self.assertRaises(UpmsError) as stopped:
            type(self).restart()
        self.assertIsNone(self.inst._serving)                   # nothing serves
        return stopped.exception.to_dict()

    def undecided(self):
        """An operation that is logged and not decided, for the replay of the next start."""
        target = self.direct("Record for the next start " + new_id())
        position = self.inst.logged.log.head + 1
        with patch.object(self.inst.logged, "_resolve_before", side_effect=UpmsError("recovery_log_unavailable")):
            self.call(self.connection("cli"), "correct", request_id=new_id(), target_revision=target, retraction=True)
        self.assertEqual(self.inst.logged.log.unresolved_positions(), [position])
        return position

    def test_C18_37_the_first_connection_does_not_open_or_ends_before_the_registry_is_read(self):
        with self.subTest("it does not open"):
            type(self).inst.close()
            instance = daemon.Instance(self.cfg, core_conninfo=make_conninfo(self.core_dsn, port=1), kms=self.kms,
                                       sizer=self.sizer)
            try:
                with self.assertRaises(UpmsError) as stopped:
                    instance.start()
            finally:
                instance.close()
                instance.store.close()
            self.assertEqual(stopped.exception.to_dict(), self.OUTAGE)
        with self.subTest("it ends"), self.at_the_statement(lambda _, conn: self.end(conn)):
            self.assertEqual(self.refused(), self.OUTAGE)
        with self.subTest("the registry refuses"):              # §5.4: its own answer
            self.sql("INSERT INTO upms_migration.record(version,name,digest,state) VALUES(%s,'fixture','fixture','applied')",
                     (migrate.CODE_VERSION + 1,))
            try:
                self.assertEqual(self.refused()["error"], "schema_unsupported")
            finally:
                self.sql("DELETE FROM upms_migration.record WHERE version > %s", (migrate.CODE_VERSION,))

    def test_C18_37_a_blocked_replay_names_the_outage_and_the_next_start_goes_on(self):
        position = self.undecided()
        replayed = "WHERE tenant_id = %s AND log_position = %s"
        with self.at_the_statement(lambda _, conn: self.end(conn), replayed, lambda inst, conn: inst.logged is not None):
            self.assertEqual(self.refused(), self.OUTAGE)
        self.assertEqual(self.sql("SELECT 1 FROM canonical.idempotency WHERE log_position = %s", (position,)), [])
        with self.subTest("the serving session is lost, too"), \
                self.at_the_statement(lambda inst, conn: self.end(inst._serving, conn), "INSERT INTO canonical.control",
                                      lambda inst, conn: inst.logged is not None):
            self.assertEqual(self.refused(), {"error": "fenced"})       # M5
        with self.subTest("an error of the program"), \
                self.at_the_statement(lambda _, conn: conn.close(), replayed, lambda inst, conn: inst.logged is not None), \
                self.assertRaises(psycopg.OperationalError):
            type(self).restart()
        type(self).restart()
        self.assertEqual(self.sql("SELECT outcome FROM canonical.idempotency WHERE log_position = %s", (position,)),
                         [("committed",)])
        self.assertEqual(self.inst.logged.log.unresolved_positions(), [])

    def test_p66r_loss_reading_the_log_floor_names_the_database_outage(self):
        with self.at_the_statement(lambda _, conn: self.end(conn), "SELECT max(log_position)"):
            self.assertEqual(self.refused(), self.OUTAGE)
        type(self).restart()

    def test_C18_37_a_start_with_a_replica_stays_up_and_closed(self):
        """A later round repeats the replay (§14.2). ``test_replica`` runs this over a real standby."""
        type(self).inst.close()
        for fault, stays in ((database_outage(), True), (psycopg.OperationalError("an error of the program"), False)):
            core = replica.Core(None, None, None)
            instance = daemon.Instance(self.cfg, core_conninfo=self.core_dsn, kms=self.kms, sizer=self.sizer, replica=core)

            def blocked(_, core=core, fault=fault):
                core.active = True
                raise fault

            with self.subTest(stays=stays), patch.object(logged.LoggedOperations, "retry_replica", blocked):
                try:
                    if stays:
                        instance.start()
                        self.assertEqual((instance.start_block.to_dict(), core.startup_replay), (self.OUTAGE, True))
                    else:
                        with self.assertRaises(psycopg.OperationalError):
                            instance.start()
                finally:
                    core.active = False
                    instance.close()
                    instance.store.close()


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
