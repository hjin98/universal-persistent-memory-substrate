"""D4 §13.2 as Amendment 4 makes it: the keys and plaintext a worker holds when a barrier commits
(S-7, ENC-1 (i)).

The worker is a separate process that runs the product's ``Worker``, ``Custody`` and ``IndexClient``
against this module's daemon through ``Daemon._serve_socket``. Where the host allows Unix-domain
sockets, the connection and the peer's identity are the product's own. Elsewhere loopback TCP
stands in for the socket, and the child sends its process ID, which a real socket's peer
credentials would give; the marker ``REAL_PEER`` says which ran."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager, nullcontext, suppress
from pathlib import Path
import gc
import io
import json
import math
import os
import queue
import re
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import weakref
from types import SimpleNamespace
from unittest import mock

import psycopg
from psycopg.types.json import Jsonb

from upms import bootstrap, config, daemon, index_jobs, keys, lexical, process, release, worker
from upms.committer import request_ref
from upms.client import Client
from upms.errors import UpmsError
from upms.ids import new_id
from upms.index_jobs import REBUILD

from .base import cluster
from .test_daemon import UNIX as REAL_PEER
from .test_deletion import DeletionFixture
from .test_index import LocalIndexer
from .test_p47 import session_ended

DEADLINE = 2.0          # §13.2: one deadline, from the barrier commit

CHILD = r'''
import json, os, socket, sys, time, weakref
from types import SimpleNamespace

from upms import client, credentials, lexical, worker
from upms.errors import UpmsError
from upms.objectstore import ObjectStore

given = json.loads(sys.argv[1])
if given["port"]:
    class Loopback(socket.socket):
        def __init__(self, *_):
            super().__init__(socket.AF_INET, socket.SOCK_STREAM)

        def connect(self, _):
            super().connect(("127.0.0.1", given["port"]))
            self.sendall(b"%10d" % os.getpid())

    client.socket = SimpleNamespace(socket=Loopback, AF_UNIX=None, SOCK_STREAM=None, SHUT_RDWR=socket.SHUT_RDWR)


def say(**row):
    print(json.dumps(row), flush=True)


class Plain(bytes):
    """Fixture plaintext that can be counted."""
    alive = 0

    def __new__(cls, value):
        Plain.alive += 1
        return super().__new__(cls, value)

    def __del__(self):
        Plain.alive -= 1


class Key(str):
    """A key as the answer brings it, that can be counted."""
    alive = 0

    def __new__(cls, value):
        Key.alive += 1
        return super().__new__(cls, value)

    def __del__(self):
        Key.alive -= 1


def answered(self, operation, **args):
    """In mode "first" the lane stands still between its first key's answer and all that follows."""
    result = call(self, operation, **args)
    if given["mode"] == "first" and operation == "index_key":
        result["key"] = Key(result["key"])
        say(first=Key.alive)
        while not self.revoked:
            time.sleep(0.005)
        time.sleep(0.3)
    return result


leases = []
call = worker.Attempt.call
acquire, payload, dropped = worker.Worker._lease, lexical.payload, worker.Custody._dropped


def lease(self, unit=None, *, prior=None):
    value = acquire(self, unit, prior=prior)
    leases.append(weakref.ref(value))
    say(lease="index" if unit is None else "unit")
    return value


def read(store, tenant, ref, held, clock):
    text = Plain(payload(store, tenant, ref, held, clock))
    say(holding=Plain.alive)
    if given["mode"] == "stuck":
        time.sleep(60)
    while given["mode"] == "use":
        held.use(clock)
        time.sleep(0.005)
    return text


def acknowledge(self, client, **notice):
    say(acknowledges={"leases": sum(ref() is not None for ref in leases), "plaintext": Plain.alive,
                      "keys": Key.alive, "epoch": notice.get("epoch")})
    return dropped(self, client, **notice)


worker.Worker._lease, lexical.payload, worker.Custody._dropped = lease, read, acknowledge
worker.Attempt.call = answered
places = credentials.CredentialPlaces(given["owner_dir"], given["service_dir"])


def connect():
    return client.IndexClient(given["socket"], places)


custody = worker.Custody(connect)
with connect() as wire:
    try:
        worker.Worker(given["tenant"], given["dsn"], ObjectStore(given["objects"]), wire, custody=custody).build(
            given["scope"], "rebuild")
        say(done="published")
    except UpmsError as error:
        say(done=error.fields.get("reason", error.code))
    except ConnectionError:
        say(done="connection")
sys.stdin.read()
'''


# A guarded worker that says when its index body is about to be written, is being written, and is stored.
WRITING = CHILD.replace("""custody = worker.Custody(connect)
""", """guard = worker.Guard(given["dsn"])
custody = worker.Custody(lambda: client.IndexClient(given["socket"], places, guard))
insert = worker.Worker._insert_body


def inserting(self, *args):
    say(writing=1)
    time.sleep(0.5)
    say(inserting=1)
    insert(self, *args)
    say(written=1)


worker.Worker._insert_body = inserting
""").replace("wire, custody=custody)", "wire, custody=custody, guard=guard)")


class Child:
    """The worker process and the lines it reported."""

    def __init__(self, case, mode):
        self.process = subprocess.Popen(
            [sys.executable, "-W", "ignore", "-c", CHILD, json.dumps({
                "mode": mode, "tenant": case.tenant, "scope": case.scope, "dsn": case.worker_dsn,
                "objects": case.cfg.objects, "owner_dir": case.cfg.owner_dir, "service_dir": case.cfg.service_dir,
                "socket": case.cfg.socket, "port": case.port})],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        self.rows, self._queue = [], queue.Queue()
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        for line in self.process.stdout:
            self._queue.put(json.loads(line))
        self._queue.put(None)

    def until(self, key, timeout=40):
        """The value of the first line, seen or still to come, that has ``key``."""
        end = time.monotonic() + timeout
        for row in self.rows:
            if key in row:
                return row[key]
        while True:
            row = self._queue.get(timeout=max(0.01, end - time.monotonic()))
            if row is None:
                raise AssertionError(f"the worker exited with {self.process.wait(5)} before {key}")
            self.rows.append(row)
            if key in row:
                return row[key]

    def close(self):
        if self.process.poll() is None:
            self.process.kill()
        self.process.stdin.close()
        self.process.wait(10)
        self.process.stdout.close()


class Workers(DeletionFixture):
    """The daemon's socket for real worker processes."""

    def setUp(self):
        super().setUp()
        self.served = []
        self.port = None
        if REAL_PEER:
            os.makedirs(os.path.dirname(self.cfg.socket), mode=0o700, exist_ok=True)
            self.listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            self.listener.bind(self.cfg.socket)
            self.addCleanup(os.unlink, self.cfg.socket)
        else:
            self.listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.listener.bind(("127.0.0.1", 0))
            self.port = self.listener.getsockname()[1]
            peers = {}

            def named(sock):
                return daemon.Peer(peers[sock.fileno()], os.geteuid(), os.getegid())

            patched = mock.patch.object(daemon, "peer_credentials", named)
            patched.start()
            self.addCleanup(patched.stop)
            self.peers = peers
        self.listener.listen(16)
        self.addCleanup(self.disconnect)
        self.addCleanup(self.listener.close)
        threading.Thread(target=self._accept, daemon=True).start()
        self.pool = ThreadPoolExecutor(4)
        self.addCleanup(self.pool.shutdown)
        self.target = self.direct("text of the unit to delete")
        self.kept = self.direct("text that stays")

    def _accept(self):
        while True:
            try:
                sock, _ = self.listener.accept()
            except OSError:
                return
            if self.port is not None:
                self.peers[sock.fileno()] = int(sock.recv(10, socket.MSG_WAITALL))
            self.served.append(sock)
            threading.Thread(target=self.d._serve_socket, args=(sock,), daemon=True).start()

    def disconnect(self):
        for sock in self.served:
            try:
                sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
        self.served.clear()

    def restart_daemon(self):
        """A new ``upmsd`` over the same instance: it knows no attempt, lease or barrier time."""
        self.disconnect()
        type(self).restart()

    def child(self, mode="use"):
        started = Child(self, mode)
        self.addCleanup(started.close)
        return started

    def delete(self, request, token):
        """The barrier, by its request: what it answered and how long that took."""
        started = time.monotonic()
        reply = self.call(self.connection("cli"), "delete_confirm", confirmation_token=token, request_id=request)
        if "result" in reply:
            answer = self.envelope(reply["result"])
        else:
            self.assertEqual(set(reply), {"id", "error"})
            answer = {"error": {"error": reply["error"]}}
        return answer, time.monotonic() - started

    def attempts(self):
        """The states of the scope's worker attempts, oldest first."""
        return [state for state, in self.sql(
            "SELECT state FROM canonical.release_right WHERE tenant_id = %s AND send_owner_connection LIKE 'worker:%%'"
            " ORDER BY commit_position", (self.tenant,))][self.before:]

    def pending(self):
        return self.sql("SELECT state, barrier_ack_at IS NULL FROM canonical.deletion WHERE tenant_id = %s"
                        " ORDER BY commit_position DESC LIMIT 1", (self.tenant,)) == [("requested", True)]

    def read_kept(self):
        """The error of an affected release, or None: another unit of the barrier's scope."""
        answer = self.call(self.connection("cli"), "expand", revision=self.kept)
        return answer.get("error") or self.envelope(answer["result"])["error"]

    def assert_blocked(self):
        self.assertTrue(self.pending(), "the failed barrier was not left pending")
        self.assertEqual(self.read_kept(), "release_unavailable", "an affected release crossed the fence")

    def assert_nothing_published(self):
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.segment WHERE tenant_id = %s AND state = 'published'",
                                  (self.tenant,)), self.published)

    def ready(self):
        self.before = 0
        self.before = len(self.attempts())
        self.published = self.sql("SELECT count(*) FROM canonical.segment WHERE tenant_id = %s"
                                  " AND state = 'published'", (self.tenant,))
        token, _, _ = self.preview([self.target])
        return new_id(), token


class BarrierProcesses(Workers):
    def test_S7_ENC_1_i_a_cooperating_worker_drops_lease_and_plaintext_before_it_acknowledges(self):
        request, token = self.ready()
        child = self.child()
        self.assertEqual(child.until("holding"), 1)
        self.assertEqual(self.attempts(), ["sending"])
        answer, took = self.delete(request, token)
        self.assertEqual((answer["error"], answer["result"]["status"]), (None, "serving_blocked"))
        self.assertLess(took, DEADLINE)
        dropped = child.until("acknowledges")
        epoch, = self.sql("SELECT barrier_epoch FROM canonical.epoch WHERE scope_id = %s", (self.scope,))[0]
        self.assertEqual(dropped, {"leases": 0, "plaintext": 0, "keys": 0, "epoch": epoch},
                         "the worker acknowledged while it still held a lease or its plaintext")
        self.assertEqual(self.attempts(), ["sent"])
        self.assertEqual(child.until("done"), "e1_barrier")
        self.assertIsNone(child.process.poll(), "a worker that let go in time was ended")
        self.assertIsNone(self.read_kept())
        self.assert_nothing_published()

    def test_ENC_1_i_a_reply_held_across_the_barrier_is_neither_installed_nor_used(self):
        """Amendment 21 on Amendment 4, point 1: the worker's word clears the worker. The key in the reply that this
        daemon still holds has a holder of its own, a daemon thread, which "clears by its own discard"."""
        request, token = self.ready()
        entered, deliver = threading.Event(), threading.Event()
        lease = self.jobs.lease

        def held(job, unit, **options):
            granted = lease(job, unit, **options)
            if unit is not None:
                entered.set()               # authorized and registered; its reply is on the way
                deliver.wait(30)
            return granted

        self.addCleanup(deliver.set)
        with mock.patch.object(self.jobs, "lease", held):
            child = self.child()
            self.assertTrue(entered.wait(30))
            answer, _ = self.delete(request, token)
            self.assertEqual(answer["error"], {"error": "barrier_deadline_failed"})
            self.assertEqual(child.until("acknowledges")["leases"], 0)
            self.assertEqual(self.attempts(), ["sent"], "the fence cleared by something other than the acknowledgement")
            deliver.set()                   # after the worker's clearance
            self.assertEqual(child.until("done"), "connection")
            answer, _ = self.delete(request, token)
            self.assertEqual((answer["error"], answer["result"]["status"]), (None, "serving_blocked"))
        time.sleep(0.2)
        self.assertEqual([row["lease"] for row in child.rows if "lease" in row], ["index"],
                         "the late key reply was installed")
        self.assertFalse(any("holding" in row for row in child.rows), "the late key reply was used")
        self.assert_nothing_published()

    def test_ENC_1_i_the_first_key_in_hand_is_gone_before_the_worker_acknowledges(self):
        request, token = self.ready()
        child = self.child("first")
        self.assertEqual(child.until("first"), 1)
        answer, took = self.delete(request, token)
        dropped = child.until("acknowledges")
        self.assertEqual((dropped["keys"], dropped["leases"]), (0, 0), "the fence cleared with a key in hand")
        self.assertIsNone(answer["error"], answer)
        self.assertLess(took, DEADLINE)
        self.assertEqual(self.attempts(), ["sent"])
        self.assertEqual(child.until("done"), "e1_barrier")
        self.assertFalse(any("lease" in row for row in child.rows), "a revoked key was installed")
        self.assertIsNone(child.process.poll())
        self.assert_nothing_published()

    def test_S7_ENC_1_i_a_worker_that_cannot_let_go_is_ended_and_its_exit_clears_the_fence(self):
        request, token = self.ready()
        child = self.child("stuck")
        child.until("holding")
        answer, took = self.delete(request, token)
        self.assertIsNone(answer["error"], answer)
        self.assertLess(took, DEADLINE)
        self.assertEqual(child.process.wait(5), worker.REVOKED_EXIT)
        self.assertEqual(self.attempts(), ["aborted"])
        self.assertFalse(any("acknowledges" in row for row in child.rows))
        self.assertIsNone(self.read_kept())
        self.assert_nothing_published()

    def unconfirmed(self):
        """A stopped worker at the shared deadline, a retry, and both again after a restart."""
        request, token = self.ready()
        child = self.child()
        child.until("holding")
        child.process.send_signal(signal.SIGSTOP)
        self.addCleanup(lambda: child.process.poll() is None and child.process.send_signal(signal.SIGCONT))
        answer, took = self.delete(request, token)
        self.assertEqual(answer["error"], {"error": "barrier_deadline_failed"})
        self.assertGreaterEqual(took, DEADLINE - 0.05)
        self.assertLess(took, DEADLINE + 1.5)
        self.assert_blocked()
        again, _ = self.delete(request, token)
        self.assertEqual(again["error"], {"error": "barrier_deadline_failed"}, "a retry acknowledged an open fence")
        self.assert_blocked()
        self.restart_daemon()               # it also closes the worker's connections: not an exit
        self.assert_blocked()
        again, _ = self.delete(request, token)
        self.assertEqual(again["error"], {"error": "barrier_deadline_failed"}, "a restart acknowledged an open fence")
        self.assert_blocked()
        return request, token, child

    def cleared(self, request, token):
        answer, _ = self.delete(request, token)
        self.assertEqual((answer["error"], answer["result"]["status"]), (None, "serving_blocked"))
        self.assertFalse(self.pending())
        self.assertIsNone(self.read_kept())
        self.assert_nothing_published()

    def test_S7_ENC_1_i_an_unconfirmed_worker_blocks_until_its_exit_on_a_retry_and_after_a_restart(self):
        request, token, child = self.unconfirmed()
        child.process.send_signal(signal.SIGTERM)       # sent, and pending while the process is stopped
        self.assert_blocked()
        child.process.kill()
        child.process.wait(5)
        self.cleared(request, token)
        self.assertEqual(self.attempts(), ["aborted"])

    def test_S7_ENC_1_i_an_unconfirmed_worker_can_acknowledge_to_the_restarted_daemon(self):
        request, token, child = self.unconfirmed()
        child.process.send_signal(signal.SIGCONT)
        dropped = child.until("acknowledges")
        self.assertEqual((dropped["leases"], dropped["plaintext"]), (0, 0))
        self.cleared(request, token)
        self.assertEqual(self.attempts(), ["sent"])
        self.assertIsNone(child.process.poll())

    def test_ENC_1_i_both_waits_share_the_deadline_and_the_revocation_does_not_wait_for_the_sender(self):
        request, token = self.ready()
        sender = self.connection("cli")
        sending = self.ok(sender, "expand", revision=self.kept)
        self.ok(sender, "begin_send", right_id=sending["right_id"])
        child = self.child()
        child.until("holding")
        started = time.monotonic()
        barrier = self.pool.submit(self.delete, request, token)
        child.until("acknowledges")
        self.assertLess(time.monotonic() - started, 1.5, "the worker heard of the barrier only after the senders")
        self.assertFalse(barrier.done())
        answer, took = barrier.result(10)
        self.assertEqual(answer["error"], {"error": "barrier_deadline_failed"})
        self.assertLess(took, DEADLINE + 1.5)
        self.assert_blocked()                            # the worker is clear; the sender is not
        self.ok(sender, "end_send", right_id=sending["right_id"])
        self.cleared(request, token)

    def test_S7_an_attempt_whose_connection_broke_ends_without_a_barrier(self):
        self.ready()
        child = self.child()
        child.until("holding")
        self.disconnect()
        # The next page of work finds the connection gone; no exit and no barrier is involved.
        request, token = new_id(), self.preview([self.target])[0]
        self.assertIsNone(self.delete(request, token)[0]["error"])
        self.assertIsNone(child.process.poll())
        self.assertEqual(self.attempts(), ["sent"])

    def test_ENC_1_i_a_worker_in_a_long_write_still_answers_a_deletion(self):
        """F-RP26-01: the write holds no key, and the worker's messages do not wait for its end."""
        with mock.patch.object(sys.modules[__name__], "CHILD", WRITING):
            request, token = self.ready()
            child = self.child("write")
            child.until("writing")
            # A session of its own looks: inside a transaction, PostgreSQL keeps showing the first look.
            with psycopg.connect(self.super_dsn, autocommit=True) as watch, \
                    psycopg.connect(self.super_dsn, autocommit=True) as conn, conn.transaction():
                conn.execute("LOCK TABLE serving.e1_body IN SHARE MODE")     # stands for a slow disk
                child.until("inserting")
                waits = ("SELECT count(*) FROM pg_stat_activity WHERE %s = ANY(pg_blocking_pids(pid))"
                         " AND query LIKE 'INSERT INTO serving.e1_body%%'")
                end = time.monotonic() + 20
                while not watch.execute(waits, (conn.info.backend_pid,)).fetchone()[0]:
                    self.assertLess(time.monotonic(), end, "the write did not wait")
                    time.sleep(0.01)
                answer, took = self.delete(request, token)
                self.assertEqual(watch.execute(waits, (conn.info.backend_pid,)).fetchone(), (1,))
            self.assertIsNone(answer["error"], "the worker's messages waited for its write")
            self.assertEqual(answer["result"]["status"], "serving_blocked")
            self.assertLess(took, DEADLINE)
            child.until("done")
        self.assert_nothing_published()


class LeaseAuthority(Workers):
    """What ``upmsd`` grants and accepts, at its protocol handlers."""

    def indexer(self, pid=None):
        return LocalIndexer(self, process_id=process.identity(pid or os.getpid()))

    def begun(self, indexer, tier="E1"):
        attempt = new_id()
        indexer.call("index_begin", scope=self.scope, mode=REBUILD, attempt=attempt, **({} if tier == "E1" else {"tier": tier}))
        self.addCleanup(self.settle, indexer, attempt)
        return attempt

    def settle(self, indexer, attempt):
        control = LocalIndexer(self, process_id=indexer.connection.process_id)
        for notice in control.call("index_revoked")["attempts"]:
            control.call("index_dropped", **notice)
        if indexer.connection.daemon is self.d:
            indexer.call("index_abort")
        else:                                            # the daemon was restarted under this connection
            control.call("index_dropped", attempt=attempt)
            indexer.connection._leave_index_lane()       # its lock ends, as with the old daemon's process

    def refused(self, call, *args, **fields):
        with self.assertRaises(UpmsError) as error:
            call(*args, **fields)
        return error.exception.code, error.exception.fields.get("reason")

    def test_p66r_the_lost_index_lease_names_the_primary_outage(self):
        self.create()
        indexer = self.indexer()
        attempt = self.begun(indexer)
        conn = indexer.connection
        with session_ended(self, "FROM pg_locks"):
            reply = conn.handle({"id": 9, "op": "index_stage", "args": {"bytes": 1}})
        self.assertEqual(reply, {"id": 9, "error": "payload_unavailable", "reason": "database"})
        self.assertTrue(conn._close_after_reply)
        self.assertEqual(conn.index_attempt, attempt)

    def test_p55e_U2_a_key_and_the_fields_of_a_batch_are_answered_in_their_time(self):
        """D4 §15 (Amendment 15): the row of a lease and the end of the read are the last waits before the answers. A
        lease that was refused is in no row."""
        self.create()
        leases = "SELECT barrier_epochs_at_check -> 'leases' ->> 'count' FROM canonical.release_right WHERE right_id = %s"
        cache, register, fields = self.inst.committer.key_cache, release.lease_inventory, self.jobs.input_fields
        for tier in ("E1", "E2"):
            indexer, shift, clock = self.indexer(), [0.0], cache.clock

            def slow(call):
                def waits(*args):
                    out = call(*args)
                    shift[0] = 61
                    return out
                return waits

            with self.subTest(tier=tier), mock.patch.object(cache, "clock", lambda: clock() + shift[0]), \
                    mock.patch.object(self.jobs, "clock", lambda: clock() + shift[0]):
                attempt = self.begun(indexer, tier)
                if tier == "E1":
                    with mock.patch.object(release, "lease_inventory", slow(register)):
                        refused = self.refused(indexer.call, "index_key", unit=self.target)
                    self.assertEqual(self.sql(leases, (attempt,)), [("0",)])
                else:
                    with mock.patch.object(self.jobs, "input_fields", slow(fields)):
                        refused = self.refused(indexer.call, "index_fields", unit=self.target)
                self.assertEqual(refused, ("payload_unavailable", "key_deadline"))

    def test_p72s_a_lost_index_lease_is_not_told_for_a_fault_of_the_program(self):
        """D4 §18: the lease is lost with its session. A statement that is wrong says nothing of the lease."""
        self.create()
        indexer = self.indexer()
        self.begun(indexer)
        conn, execute = indexer.connection, psycopg.Cursor.execute
        ask = {"id": 9, "op": "index_stage", "args": {"bytes": 1}}
        lost = {"id": 9, "error": "revision_conflict", "reason": "index_lease"}

        def wrong(cursor, query, *args, **named):
            query = query.replace("pg_locks", "pg_no_such_view") if "FROM pg_locks" in str(query) else query
            return execute(cursor, query, *args, **named)

        with mock.patch.object(psycopg.Cursor, "execute", wrong), self.assertRaises(psycopg.errors.UndefinedTable):
            conn.handle(ask)
        conn.index_lock.close()                          # by this program: the lease went with it
        self.assertEqual(conn.handle(ask), lost)
        with mock.patch.object(conn, "index_lock", None):
            self.assertEqual(conn.handle(ask), lost)

    def test_S7_every_unnamed_input_of_every_key_kind_is_refused(self):
        self.create()
        self.inst.projection.run(limit=128)              # a hub line, for the scope's hub key
        other = self.inst.committer.internal(lambda txn: self.jobs.new_segment_key_id(txn, self.scope))
        indexer = self.indexer()
        self.begun(indexer)
        job = indexer.connection.index_job
        self.assertIn(self.target, job.units)
        named = {self.target, self.kept}
        kinds = {}
        for kind, subject in self.sql("SELECT DISTINCT key_kind, subject_ref FROM canonical.key_inventory"
                                      " WHERE tenant_id = %s AND state = 'live'", (self.tenant,)):
            if subject not in job.units:
                kinds.setdefault(kind, set()).add(subject)
        self.assertEqual(set(kinds), {"unit_data", "scope_index", "scope_hub", "segment"})
        self.assertIn(other, kinds["segment"])
        for kind, subjects in kinds.items():
            for subject in subjects:
                for field in ("unit", "prior"):
                    with self.subTest(kind=kind, field=field):
                        self.assertEqual(self.refused(indexer.call, "index_key", **{field: subject}),
                                         ("forbidden", "index_attempt"))
        for extra in ({"scope": self.scope}, {"kind": "scope_hub"}, {"unit": None, "prior": other}):
            with self.subTest(extra=sorted(extra)):
                self.assertEqual(self.refused(indexer.call, "index_key", **extra), ("forbidden", "index_attempt"))
        for unit in named:                               # the named ones are granted
            self.assertEqual(len(indexer.call("index_key", unit=unit)["key"]), 64)
        self.assertEqual(len(indexer.call("index_key")["key"]), 64)
        indexer.call("index_abort")
        self.assertEqual(self.refused(indexer.call, "index_key"), ("forbidden", "index_attempt"))

    def test_T180_U9_no_worker_and_no_reader_gets_a_key_of_an_archive_job(self):
        """An archive job takes the scope keys themselves, and needs no time for it. Nobody else is given one."""
        self.create()
        refs = [ref for ref, in self.sql("SELECT scope_key_ref FROM canonical.scope UNION"
                                         " SELECT scope_key_ref FROM canonical.key_inventory")]
        keys = set(self.inst.kms.export_scope_keys(refs).values())
        self.assertTrue(keys)
        with mock.patch.object(self.inst.kms, "export_scope_keys", side_effect=AssertionError("no archive job")):
            indexer, owner = self.indexer(), self.connection("cli")
            self.begun(indexer)
            for ref in refs:
                for op, args in (("index_key", {"unit": ref}), ("index_key", {"prior": ref}), ("index_fields", {"unit": ref})):
                    with self.subTest(op=op, args=sorted(args)):
                        self.assertEqual(self.refused(indexer.call, op, **args), ("forbidden", "index_attempt"))
                self.assertEqual(self.envelope(self.send(owner, "expand", revision=ref))["error"],
                                 {"error": "not_found_or_unauthorized"})
            granted = {indexer.call("index_key", **args)["key"] for args in ({}, {"unit": self.target})}
            self.assertEqual(granted & keys, set())
            indexer.call("index_abort")
            self.assertIsNone(self.envelope(self.send(owner, "expand", revision=self.kept))["error"])
            self.put("a note saved beside it")

    def test_ENC_1_i_a_lease_registered_before_the_commit_is_in_the_revocation(self):
        request, token = self.ready()
        indexer = self.indexer()
        attempt = self.begun(indexer)
        indexer.call("index_key")
        registering, commit = threading.Event(), threading.Event()
        check, checks = self.jobs._check_barrier, []

        def authorizing(conn, job):
            check(conn, job)
            checks.append(1)
            if len(checks) == 2:                         # authorized; its registration is still to come
                registering.set()
                commit.wait(10)

        before = self.jobs._epoch
        with psycopg.connect(self.core_dsn, autocommit=True) as conn, \
                mock.patch.object(self.jobs, "_check_barrier", authorizing):
            epoch = before(conn, self.scope)
            reply = self.pool.submit(indexer.call, "index_key", unit=self.target)
            self.assertTrue(registering.wait(10))
            barrier = self.pool.submit(self.delete, request, token)
            time.sleep(0.5)
            self.assertEqual(before(conn, self.scope), epoch, "the barrier committed between authorization and registration")
            commit.set()
            reply.result(10)
            other = self.indexer()                       # the same process, on another connection
            notice = self.until(lambda: other.call("index_revoked")["attempts"])
        self.assertEqual(notice, [{"attempt": attempt, "epoch": epoch + 1, "leases": 2}])
        other.call("index_dropped", **notice[0])
        self.assertIsNone(barrier.result(10)[0]["error"])

    def test_ENC_1_i_an_authorization_that_meets_a_committed_barrier_is_refused(self):
        request, token = self.ready()
        indexer = self.indexer()
        self.begun(indexer)
        indexer.call("index_key")
        unwrapping, proceed = threading.Event(), threading.Event()
        unwrap = self.jobs._lease

        def slow(row, subject, **options):
            granted = unwrap(row, subject, **options)
            unwrapping.set()                             # the epoch was still the attempt's
            proceed.wait(10)
            return granted

        with mock.patch.object(self.jobs, "_lease", slow):
            reply = self.pool.submit(indexer.call, "index_key", unit=self.target)
            self.assertTrue(unwrapping.wait(10))
            barrier = self.pool.submit(self.delete, request, token)
            other = self.indexer()
            notice, = self.until(lambda: other.call("index_revoked")["attempts"])
            proceed.set()
            self.assertEqual(self.refused(reply.result, 10), ("revision_conflict", "e1_barrier"))
        self.assertEqual(notice["leases"], 1)
        self.assertEqual(other.call("index_revoked")["attempts"], [notice], "a lease was registered after the barrier")
        other.call("index_dropped", **notice)
        self.assertIsNone(barrier.result(10)[0]["error"])

    def test_ENC_1_i_an_acknowledgement_binds_the_process_the_epoch_and_the_leases(self):
        request, token = self.ready()
        sleeper = subprocess.Popen([sys.executable, "-c", "import sys; sys.stdin.read()"], stdin=subprocess.PIPE)
        self.addCleanup(lambda: (sleeper.stdin.close(), sleeper.wait(10)))
        bound, stranger = self.indexer(), self.indexer(sleeper.pid)
        attempt, elsewhere = self.begun(bound), self.begun(stranger, "E2")
        for indexer in (bound, stranger):
            indexer.call("index_key")
        barrier = self.pool.submit(self.delete, request, token)
        control = self.indexer()
        notice, = self.until(lambda: control.call("index_revoked")["attempts"])
        self.assertEqual((notice["attempt"], notice["leases"]), (attempt, 1))
        registered = self.indexer(sleeper.pid)
        theirs, = registered.call("index_revoked")["attempts"]
        self.assertEqual((theirs["attempt"], theirs["epoch"]), (elsewhere, notice["epoch"]))
        cases = {"another registered worker, the current epoch": (registered, notice, "forbidden"),
                 "the bound process, an earlier epoch": (control, {**notice, "epoch": notice["epoch"] - 1},
                                                         "revision_conflict"),
                 "the bound process, other leases": (control, {**notice, "leases": 0}, "revision_conflict")}
        registered.call("index_dropped", **theirs)       # so only the bound worker's fence is left
        for name, (indexer, acknowledgement, code) in cases.items():
            with self.subTest(name):
                self.assertEqual(self.refused(indexer.call, "index_dropped", **acknowledgement)[0], code)
                self.assertEqual(control.call("index_revoked")["attempts"], [notice])
        with self.subTest("the attempt's end is no acknowledgement"):
            self.assertEqual(control.call("index_dropped", attempt=attempt), {"ended": False})
            self.assertEqual(bound.call("index_abort"), {"ended": False})
        answer, _ = barrier.result(10)
        self.assertEqual(answer["error"], {"error": "barrier_deadline_failed"}, "an invalid acknowledgement cleared the fence")
        self.assert_blocked()
        control.call("index_dropped", **notice)
        self.assertIsNone(self.delete(request, token)[0]["error"])
        self.assertIsNone(self.read_kept())

    def test_ENC_1_g_the_inventory_names_the_worker_that_holds_a_key_until_it_lets_go(self):
        request, token = self.ready()
        indexer = self.indexer()
        self.begun(indexer)
        name = process.identity(os.getpid())

        def holders():
            with psycopg.connect(self.core_dsn, autocommit=True) as conn:
                return {(kind, subject) for key, version, kind, subject in conn.execute(
                            "SELECT key_id, key_version, key_kind, subject_ref FROM canonical.key_inventory"
                            " WHERE tenant_id = %s", (self.tenant,)).fetchall()
                        for copy in keys.inventory_copies(conn, self.tenant, key, version, self.inst.kms)
                        if (copy["kind"], copy["identity"] if copy["kind"] == "cache" else None) == ("cache", name)}

        self.assertEqual(holders(), set())
        indexer.call("index_key")
        self.assertEqual(holders(), {("scope_index", self.scope)})
        indexer.call("index_key", unit=self.target)
        held = {("scope_index", self.scope), ("unit_data", self.target)}
        self.assertEqual(holders(), held)
        with mock.patch.object(process, "elapsed", lambda late=process.elapsed() + 60: late):
            self.assertEqual(holders(), held, "a worker that has not let go lost its place when its time ended")
        with mock.patch.object(process, "elapsed", lambda: math.inf):
            self.assertEqual(holders(), held, "a clock that cannot be read ended a lease")
        barrier = self.pool.submit(self.delete, request, token)
        notice, = self.until(lambda: indexer.call("index_revoked")["attempts"])
        self.assertEqual(holders(), held, "a revoked lease left the inventory before the worker let go")
        indexer.call("index_dropped", **notice)
        self.assertEqual(holders(), set())
        self.assertIsNone(barrier.result(10)[0]["error"])

    def test_S7_an_affected_release_waits_for_the_fence_and_then_goes_out(self):
        request, token = self.ready()
        indexer = self.indexer()
        self.begun(indexer)
        indexer.call("index_key")
        barrier = self.pool.submit(self.delete, request, token)
        notice, = self.until(lambda: indexer.call("index_revoked")["attempts"])
        reader = self.pool.submit(self.read_kept)
        time.sleep(0.3)
        self.assertFalse(reader.done(), "a release over the scope did not wait for the worker")
        indexer.call("index_dropped", **notice)
        self.assertIsNone(reader.result(10))
        self.assertIsNone(barrier.result(10)[0]["error"])

    def test_ENC_1_i_the_deadline_runs_from_the_barrier_commit(self):
        indexer = self.indexer()
        self.begun(indexer)
        started = time.monotonic()
        cutoff = self.inst.committer.internal(lambda txn: release.fence(txn, [self.scope]).cutoff)
        committed = time.monotonic()
        time.sleep(1.2)                                  # other work of the barrier, before it waits
        with self.assertRaises(UpmsError) as error:
            release.wait_for_senders(self.inst.committer, cutoff)
        self.assertEqual(error.exception.code, "barrier_deadline_failed")
        self.assertGreaterEqual(time.monotonic() - started, DEADLINE)
        self.assertLess(time.monotonic() - committed, DEADLINE + 1)

    def barrier(self):
        return self.inst.committer.internal(lambda txn: release.fence(txn, [self.scope]).cutoff)

    def test_ENC_1_i_a_drop_after_the_deadline_that_is_seen_late_fails_the_barrier(self):
        """The wait begins only after the deadline, with nothing left to wait for."""
        for dropped_at, outcome in ((1.0, None), (2.3, "barrier_deadline_failed")):
            with self.subTest(dropped_at=dropped_at):
                indexer = self.indexer()
                self.begun(indexer)
                cutoff, committed = self.barrier(), time.monotonic()
                notice, = indexer.call("index_revoked")["attempts"]

                time.sleep(max(0, committed + dropped_at - time.monotonic()))
                indexer.call("index_dropped", **notice)
                time.sleep(max(0, committed + 2.5 - time.monotonic()))
                self.assertEqual(self.waited(cutoff), outcome)
                release.wait_for_senders(self.inst.committer, cutoff)       # a retry: the fence is shown to be clear
                indexer.call("index_abort")

    def waited(self, cutoff):
        """What the barrier with these epochs answered: an error code, or None."""
        try:
            release.wait_for_senders(self.inst.committer, cutoff)
        except UpmsError as error:
            return error.code

    def drop(self, indexer):
        for notice in indexer.call("index_revoked")["attempts"]:
            indexer.call("index_dropped", **notice)

    def test_ENC_1_i_nothing_that_the_wait_needs_extends_the_deadline(self):
        """A locked table, a connection that hangs or fails, and a commit lock that is needed to settle an exit."""
        committer = self.inst.committer
        connect = release.connect

        @contextmanager
        def table():
            with psycopg.connect(self.super_dsn, autocommit=True) as conn, conn.transaction():
                conn.execute("LOCK TABLE canonical.release_right IN ACCESS EXCLUSIVE MODE")
                yield

        @contextmanager
        def lock():
            taken, free = threading.Event(), threading.Event()
            holder = threading.Thread(target=lambda: [committer._commit_lock.acquire(), taken.set(), free.wait(10),
                                                      committer._commit_lock.release()])
            holder.start()
            taken.wait(5)
            try:
                yield
            finally:
                free.set()
                holder.join()

        def connection(error):
            def hang(conninfo, **options):
                if threading.current_thread() is threading.main_thread():
                    return connect(conninfo, **options)
                time.sleep(0 if error else 4)
                raise psycopg.OperationalError("fixture")
            return lambda: mock.patch.object(release, "connect", hang)

        for name, stalled in (("table", table), ("lock", lock), ("hanging connection", connection(False)),
                              ("failing connection", connection(True))):
            with self.subTest(name):
                other = self.sleeper()
                indexer = self.indexer(other.pid)
                self.begun(indexer)
                cutoff, committed = self.barrier(), time.monotonic()
                other.kill()                              # its exit clears the attempt, once it can be settled
                other.wait(5)
                with stalled():
                    self.assertEqual(self.waited(cutoff), "barrier_deadline_failed")
                    self.assertAlmostEqual(time.monotonic() - committed, DEADLINE, delta=0.3)
                time.sleep(2.5 if name == "hanging connection" else 0)
                self.assertIsNone(self.waited(cutoff), "a retry did not find the settled fence")
                indexer.call("index_abort")

    def test_ENC_1_i_the_time_of_a_slow_commit_belongs_to_the_deadline(self):
        """The reply to the barrier's commit takes 0.4 s. From the commit on, 2 s count, before and after a restart."""
        committer = self.inst.committer
        for restarted in (False, True):
            with self.subTest(restarted=restarted):
                indexer = self.indexer()
                self.begun(indexer)
                conn = committer._connection()
                transaction = conn.transaction

                @contextmanager
                def slow():
                    with transaction():
                        yield
                    time.sleep(0.4)

                with mock.patch.object(conn, "transaction", slow):
                    cutoff = self.barrier()
                committed = time.monotonic() - 0.4
                time.sleep(max(0, committed + DEADLINE + 0.1 - time.monotonic()))
                self.drop(indexer)                        # 2.1 s after the commit, 1.7 s after its reply
                if restarted:
                    committer.barriers = {}               # what a new process knows
                    committer.right_ends = {}
                self.assertEqual(self.waited(cutoff), "barrier_deadline_failed")
                self.assertIsNone(self.waited(cutoff))
                indexer.call("index_abort")

    def test_ENC_1_i_overlapping_barriers_each_have_their_own_outcome(self):
        """An attempt that ended in time stays in time, whatever a later barrier waits for."""
        first, second = self.indexer(), self.indexer()
        self.begun(first)
        cutoff, committed = self.barrier(), time.monotonic()
        self.drop(first)
        # A later attempt and a later barrier over the same scope; that attempt ends when the first deadline is over.
        self.begun(second, "E2")
        later = self.barrier()
        time.sleep(max(0, committed + 2.4 - time.monotonic()))
        self.drop(second)
        self.assertIsNone(self.waited(cutoff), "a later right made an earlier clearance late")
        self.assertEqual(self.waited(later), "barrier_deadline_failed")
        self.assertIsNone(self.waited(later))
        # One attempt under two barriers: only the newer epoch is acknowledged, and it clears both.
        first.call("index_abort")
        third = self.indexer()
        self.begun(third)
        older, newer = self.barrier(), self.barrier()
        notice, = third.call("index_revoked")["attempts"]
        self.assertEqual(notice["epoch"], newer[self.scope])
        self.refused(third.call, "index_dropped", **{**notice, "epoch": older[self.scope]})
        third.call("index_dropped", **notice)
        self.assertEqual((self.waited(older), self.waited(newer)), (None, None))

    def test_ENC_1_i_a_restart_keeps_how_a_barrier_was_answered(self):
        committer = self.inst.committer
        for name, ended_at, asked_before, outcomes in (
                ("answered in time", 0, True, [None]),
                ("ended in time, nobody was told", 0, False, ["barrier_deadline_failed", None]),
                ("ended late, nobody was told", 2.1, False, ["barrier_deadline_failed", None]),
                ("ended late, told before", 2.1, True, [None])):
            with self.subTest(name):
                indexer = self.indexer()
                self.begun(indexer)
                cutoff, committed = self.barrier(), time.monotonic()
                time.sleep(max(0, committed + ended_at - time.monotonic()))
                self.drop(indexer)
                if asked_before:
                    self.assertEqual(self.waited(cutoff), "barrier_deadline_failed" if ended_at else None)
                time.sleep(max(0, committed + 2.1 - time.monotonic()))
                committer.barriers = {}                   # what a new process knows
                committer.right_ends = {}
                self.assertEqual([self.waited(cutoff) for _ in outcomes], outcomes)
                indexer.call("index_abort")

    def test_ENC_1_i_a_barrier_time_that_cannot_be_right_leaves_no_time(self):
        committer = self.inst.committer
        indexer = self.indexer()
        attempt = self.begun(indexer)
        cutoff = self.barrier()
        key = f"{self.scope}:{cutoff[self.scope]}"
        for time_of in ("nan", "x", "", "inf", str(time.monotonic() + 3600)):
            with self.subTest(time_of=time_of):
                self.sql("UPDATE canonical.release_right SET barrier_epochs_at_check = jsonb_set("
                         "barrier_epochs_at_check, ARRAY['barrier_at', %s], to_jsonb(%s::text)) WHERE right_id = %s"
                         " RETURNING 1", (key, f"{process.boot()} {time_of}", attempt))
                committer.barriers = {}
                started = time.monotonic()
                self.assertEqual(self.waited(cutoff), "barrier_deadline_failed")
                self.assertLess(time.monotonic() - started, 0.5)

    def test_ENC_1_i_a_retry_and_a_restart_get_no_new_deadline(self):
        indexer = self.indexer()
        self.begun(indexer)
        first = self.barrier()
        time.sleep(0.8)
        self.barrier()                                   # a later barrier starts no new time for the first
        for restarted in (False, True):
            with self.subTest(restarted=restarted):
                if restarted:
                    type(self).restart()
                started = time.monotonic()
                with self.assertRaises(UpmsError):
                    release.wait_for_senders(self.inst.committer, first)
                self.assertLess(time.monotonic() - started, 0.5 if restarted else 1.5)
        started = time.monotonic()
        self.assertEqual(self.read_kept(), "release_unavailable")
        self.assertLess(time.monotonic() - started, 1.0, "a release waited for a deadline that had passed")

    def test_ENC_1_i_a_restart_within_the_deadline_keeps_what_is_left_of_it(self):
        indexer = self.indexer()
        self.begun(indexer)
        cutoff, committed = self.barrier(), time.monotonic()
        committer = self.inst.committer
        with mock.patch.object(committer, "barriers", {}):          # what a new process knows
            with self.assertRaises(UpmsError):
                release.wait_for_senders(committer, cutoff)
        self.assertAlmostEqual(time.monotonic() - committed, DEADLINE, delta=0.5)

    def test_S7_a_permission_change_is_no_barrier_commit_and_blocks_no_release(self):
        indexer = self.indexer()
        self.begun(indexer)
        indexer.call("index_key")
        with psycopg.connect(self.core_dsn, autocommit=True) as conn:
            epoch = self.jobs._epoch(conn, self.scope)
            self.inst.committer.internal(lambda txn: txn.advance_epoch(self.scope, evidence=False, barrier=True))
            self.assertEqual(self.jobs._epoch(conn, self.scope), epoch + 1)
        self.assertEqual(indexer.call("index_revoked")["attempts"], [])
        self.assertIsNone(self.read_kept())
        self.assertEqual(self.refused(indexer.call, "index_key"), ("revision_conflict", "e1_barrier"))
        self.assertEqual(indexer.call("index_abort"), {"ended": True})

    def listed(self):
        """Every key version the inventory gives a holder other than ``upmsd``, by kind, version and holder."""
        with psycopg.connect(self.core_dsn, autocommit=True) as conn:
            return {(kind, version, copy["identity"]) for key, version, kind in conn.execute(
                        "SELECT key_id, key_version, key_kind FROM canonical.key_inventory WHERE tenant_id = %s",
                        (self.tenant,)).fetchall()
                    for copy in keys.inventory_copies(conn, self.tenant, key, version, self.inst.kms)
                    if copy["kind"] == "cache" and copy["identity"] != "upmsd"}

    def sleeper(self):
        started = subprocess.Popen([sys.executable, "-c", "import sys; sys.stdin.read()"], stdin=subprocess.PIPE)
        self.addCleanup(lambda: (started.stdin.close(), started.wait(10)))
        return started

    def test_ENC_1_g_the_inventory_names_versions_kinds_and_lanes_at_once_and_after_a_restart(self):
        self.ready()
        first, other = self.indexer(), self.sleeper()
        second = self.indexer(other.pid)
        mine, theirs = process.identity(os.getpid()), process.identity(other.pid)
        attempt = self.begun(first)
        self.begun(second, "E2")
        first.call("index_key")
        second.call("index_key")
        first.call("index_key", unit=self.target)
        # The same scope's key in a second version, as in a rotation: the attempt still holds the first.
        with psycopg.connect(self.core_dsn, autocommit=True) as conn:
            old, = conn.execute("SELECT key_id FROM canonical.key_inventory WHERE key_kind = 'scope_index'"
                                " AND subject_ref = %s", (self.scope,)).fetchone()
        new = self.inst.committer.internal(
            lambda txn: index_jobs._new_scope_key(txn, self.scope, "scope_index", target=True))
        lease = {"key_id": new[0], "version": new[1], "kind": "scope_index", "until": process.elapsed() + 60}
        # The time of the other leases is over, and nothing says that the worker let them go (F-B62-05).
        with mock.patch.object(process, "elapsed", lambda late=process.elapsed() + 61: late):
            release.register_lease(self.inst.committer, attempt, mine, lambda: None, lease)
        self.assertNotEqual((old, 1), tuple(new[:2]))
        held = {("scope_index", 1, mine), ("scope_index", 2, mine), ("unit_data", 1, mine), ("scope_index", 1, theirs)}
        self.assertEqual(self.listed(), held)
        type(self).restart()
        self.assertEqual(self.listed(), held, "a restart lost a copy that a worker holds")
        # What a worker has let go leaves the list; a lease whose reply is on the way stays.
        again = self.indexer()
        again.call("index_revoked", held={attempt: [2, 1]})
        self.assertEqual(self.listed(), held - {("unit_data", 1, mine)})
        self.indexer(other.pid).call("index_revoked", held={attempt: [3]})
        self.assertEqual(self.listed(), held - {("unit_data", 1, mine)}, "another process spoke for the attempt")
        again.call("index_revoked", held={attempt: [3]})
        self.assertEqual(self.listed(), {("scope_index", 1, theirs)})
        other.kill()
        other.wait(5)
        self.assertEqual(self.listed(), set(), "a process that has exited holds nothing")

    def test_ENC_1_g_a_row_that_does_not_say_what_a_worker_holds_clears_only_by_its_exit(self):
        self.ready()
        other = self.sleeper()
        indexer = self.indexer(other.pid)
        attempt = self.begun(indexer)
        name = process.identity(other.pid)
        row, = self.sql("SELECT barrier_epochs_at_check -> 'leases' FROM canonical.release_right WHERE right_id = %s",
                        (attempt,))
        self.assertEqual(row, ({"count": 0, "held": []},), "a new attempt has no explicit inventory")
        self.assertEqual(self.listed(), set())
        indexer.call("index_key")
        indexer.call("index_key", unit=self.target)
        whole, = self.sql("SELECT barrier_epochs_at_check -> 'leases' FROM canonical.release_right WHERE right_id = %s",
                          (attempt,))[0]
        held = {("scope_index", 1, name), ("unit_data", 1, name)}
        self.assertEqual(self.listed(), held)
        # The worker cannot have received more than was registered: its word then proves nothing.
        indexer.call("index_revoked", held={attempt: [99]})
        self.assertEqual(self.listed(), held, "an impossible report hid live keys")
        self.assertEqual(self.refused(indexer.call, "index_revoked", held={attempt: [1, 2]})[0], "plan_invalid")
        cutoff = self.barrier()
        for damaged in (None, {"held": whole["held"]}, {"count": 2}, {"count": 2, "held": []},
                        {"count": 1, "held": whole["held"]}, {"count": 3, "held": whole["held"]},
                        {"count": 2, "held": whole["held"][:1]}, {"count": 2, "held": whole["held"][1:] * 2}):
            with self.subTest(damaged=str(damaged)[:40]):
                self.sql("UPDATE canonical.release_right SET barrier_epochs_at_check = (barrier_epochs_at_check - 'leases')"
                         " || %s WHERE right_id = %s RETURNING 1",
                         (Jsonb({} if damaged is None else {"leases": damaged}), attempt))
                notice, = indexer.call("index_revoked")["attempts"]
                self.assertIsNone(notice["leases"])
                self.assertTrue(held <= self.listed(), "a holder was left out")
                for claimed in (0, 1, 2, 3):
                    self.refused(indexer.call, "index_dropped", **{**notice, "leases": claimed})
                self.assertEqual(self.attempts(), ["sending"])
        other.kill()
        other.wait(5)
        self.assertEqual(self.listed(), set())
        self.assertIsNone(self.waited(cutoff))
        self.assertEqual(self.attempts(), ["aborted"])

    def test_ENC_1_g_a_crash_of_PostgreSQL_between_two_registrations_loses_no_lease(self):
        self.ready()
        other = self.sleeper()
        indexer = self.indexer(other.pid)
        attempt = self.begun(indexer)
        indexer.call("index_key")
        held = self.listed()
        self.assertEqual(held, {("scope_index", 1, process.identity(other.pid))})
        # The first registration's answer is out; the crash comes before the second can be written.
        granted = indexer.call("index_key", unit=self.target)["lease"]
        cluster().halt()
        cluster().resume()
        type(self).restart()
        self.assertEqual(granted, 2)
        self.assertEqual(self.listed(), held | {("unit_data", 1, process.identity(other.pid))},
                         "a crash lost a key that the worker has")
        cutoff = self.barrier()
        control = self.indexer(other.pid)
        notice, = control.call("index_revoked")["attempts"]
        self.assertEqual((notice["attempt"], notice["leases"]), (attempt, 2))
        control.call("index_dropped", **notice)
        self.assertIsNone(self.waited(cutoff))

    def test_ENC_1_i_after_a_restart_only_the_registered_lease_count_and_an_epoch_clear(self):
        request, token = self.ready()
        indexer = self.indexer()
        attempt = self.begun(indexer)
        indexer.call("index_key")
        indexer.call("index_key", unit=self.target)
        self.assertEqual(self.delete(request, token)[0]["error"], {"error": "barrier_deadline_failed"})
        type(self).restart()
        control = self.indexer()
        notice, = control.call("index_revoked")["attempts"]
        self.assertEqual((notice["attempt"], notice["leases"]), (attempt, 2), "a restart lost the number of leases")
        for field, value, code in (("leases", None, "plan_invalid"), ("leases", 1, "revision_conflict"),
                                   ("epoch", None, "plan_invalid"), ("epoch", notice["epoch"] - 1, "revision_conflict")):
            with self.subTest(field=field, value=value):
                self.assertEqual(self.refused(control.call, "index_dropped", **{**notice, field: value})[0], code)
                self.assertEqual(control.call("index_revoked")["attempts"], [notice])
        with self.subTest("no barrier, no epoch"), self.assertRaises(UpmsError):
            other = self.indexer()
            other_attempt = self.unaffected(other)
            release.worker_dropped(self.inst.committer, other_attempt, other.connection.process_id, epoch=None, leases=0)
        self.assertEqual(control.call("index_dropped", **notice), {"ended": True})
        self.assertIsNone(self.delete(request, token)[0]["error"])

    def test_p25_no_barrier_waits_for_the_senders_and_workers_of_another(self):
        """D4 §13.2, T02, X15. A sender and a worker hold their rights beyond the last commit. If the sender ends its own
        soon after, each barrier is clear. If it holds it until each was answered, each fails at the end of its own
        2 s, and its repeat finds it clear (F-B26-06)."""
        for held in (True, False):
            with self.subTest(held=held):
                self.overlap(held)

    def overlap(self, held):
        self.ready()
        targets = [self.direct(f"The log survives crash {i}.") for i in range(5)]
        sender = self.connection("cli")
        sending = self.ok(sender, "expand", revision=self.kept)
        self.ok(sender, "begin_send", right_id=sending["right_id"])
        indexer = self.indexer()
        self.begun(indexer)
        indexer.call("index_key", unit=self.target)
        operations = [("correct", {"target_revision": ref, "language_tag": {"span": 0, "tag": "de"}}) for ref in targets]
        operations[1] = "add_restriction_tag", {"target": targets[1], "tag": "restricted"}
        operations[3] = "redact", {"event_revision": targets[3], "remove_spans": [{"byte_start": 0, "byte_end": 4}]}
        requests = [new_id() for _ in targets]
        refs = [request_ref(self.inst.committer.request_key, self.tenant, self.ids["owner"], rid) for rid in requests]
        replies, before = {}, set(self.inst.committer.barriers)

        def committed(refs=refs):
            return self.sql("SELECT count(*) FROM canonical.idempotency WHERE request_ref = ANY(%s)"
                            " AND outcome = 'committed'", (refs,)) == [(len(refs),)]

        def ask(i):
            operation, options = operations[i]
            reply = self.call(self.connection("cli"), operation, request_id=requests[i], **options)
            replies[i] = reply, time.monotonic()        # when it was seen itself, by the clock of the barriers

        threads = [threading.Thread(target=ask, args=(i,)) for i in range(len(targets))]
        threads[1].start()                          # the tag waits already when the others come
        self.until(lambda: committed(refs[1:2]), 10)
        for thread in threads[:1] + threads[2:]:
            thread.start()
        self.until(committed, 10)
        self.assertEqual(replies, {}, "a barrier was answered beside an older sender, or committed after another's wait")
        for notice in indexer.call("index_revoked")["attempts"]:
            indexer.call("index_dropped", **notice)
        if not held:
            time.sleep(0.05)
            self.assertNotIn("result", [name for reply, _ in list(replies.values()) for name in reply],
                             "a barrier was answered beside an older sender")
            self.ok(sender, "end_send", right_id=sending["right_id"])
        for thread in threads:
            thread.join(10)
        self.assertEqual(sorted(replies), [*range(len(targets))], "a barrier was never answered")
        # Each barrier's own mark, just before its commit. They commit one after another.
        marks = sorted(barrier.began for key, barrier in self.inst.committer.barriers.items() if key not in before)
        order = [requests[refs.index(bytes(ref))] for ref, in self.sql(
            "SELECT request_ref FROM canonical.idempotency WHERE request_ref = ANY(%s) ORDER BY commit_position", (refs,))]
        self.assertEqual(len(marks), len(order))
        for request, began in zip(order, marks):
            reply, seen = replies[requests.index(request)]
            failed = "barrier_deadline_failed" in json.dumps(reply)
            if held:
                self.assertTrue(failed, "a barrier was answered beside an older sender")
            if failed:                              # without a sender only on a slow host
                self.assertGreaterEqual(seen - began, 2, "a barrier failed before its own 2 s had ended")
        if held:
            self.ok(sender, "end_send", right_id=sending["right_id"])
        for request, (operation, options) in zip(requests, operations):
            reply = self.call(self.connection("cli"), operation, request_id=request, **options)
            self.assertIn("result", reply, reply)
            self.assertNotIn("barrier_deadline_failed", json.dumps(reply))
        indexer.call("index_abort")                 # the next worker gets its turn

    def test_p25_a_logged_operation_that_waits_gets_the_next_turn(self):
        """F-B14-03: no order of arrival is promised, but whoever waits goes before the next one that comes."""
        lock, admitted = self.inst.logged._lock, []

        def wait():
            with lock:
                admitted.append(1)

        waiting = [threading.Thread(target=wait) for _ in range(5)]
        with lock:
            for thread in waiting:
                thread.start()
            self.assertTrue(hasattr(lock, "_turns"), "the lock keeps no order of those that wait")
            self.until(lambda: len(lock._turns) == 6, 10)
        with lock:
            before = len(admitted)
        for thread in waiting:
            thread.join()
        self.assertEqual(before, 5, "a later operation went before those that waited")

    def test_p25_a_barrier_that_stands_is_confirmed_only_when_its_fence_is_clear(self):
        """D4 §13.2, Amendment 4 (F-B14-01): a new request that changes nothing, and the repeat of the first."""
        failed = {"error": "barrier_deadline_failed"}

        def ask(operation, rid, **options):
            reply = self.call(self.connection("cli"), operation, request_id=rid, **options)
            return {"error": reply["error"]} if "error" in reply else reply["result"]["outcome"]

        def sender():
            conn = self.connection("cli")
            right = self.ok(conn, "expand", revision=self.kept)["right_id"]
            self.ok(conn, "begin_send", right_id=right)
            return right

        def worker():
            indexer = self.indexer()
            attempt = self.begun(indexer)
            indexer.call("index_key")
            return attempt

        for name, hold in (("sender", sender), ("worker", worker)):
            with self.subTest(name):
                target, first, restart = self.direct(f"text to restrict, {name}"), new_id(), name == "sender"
                held = hold()
                tag = {"target": target, "tag": "restricted"}
                self.assertEqual(ask("add_restriction_tag", first, **tag), failed)
                self.assertEqual(ask("add_restriction_tag", new_id(), **tag), failed)
                if restart:
                    type(self).restart()
                again = new_id()
                self.assertEqual([ask("add_restriction_tag", rid, **tag) for rid in (first, again)], [failed] * 2)
                release.process_exited(self.inst.committer, held)
                self.assertEqual([ask("add_restriction_tag", rid, **tag) for rid in (first, again, new_id())],
                                 ["committed"] * 3)
                self.assertEqual(self.sql("SELECT restriction_tags FROM canonical.record WHERE revision_id = %s",
                                          (target,)), [(["restricted"],)])
        with self.subTest("grant"):
            session = self.session().session_id
            held = sender()
            grant = {"session_id": session, "grant": {**bootstrap.DEFAULT_SESSION_GRANT, "read": False}}
            for revision in (0, 1):
                self.assertEqual(ask("set_session_grant", new_id(), expected_revision=revision, **grant), failed)
            release.process_exited(self.inst.committer, held)
            self.assertEqual(ask("set_session_grant", new_id(), expected_revision=2, **grant), "committed")

    def unaffected(self, indexer):
        """An attempt that no barrier has revoked."""
        attempt = new_id()
        self.inst.committer.internal(lambda txn: release.register_worker(
            txn, attempt=attempt, segment=new_id(), process_id=indexer.connection.process_id, scope=self.scope,
            epoch=release._epochs(txn.conn, self.tenant, [self.scope])[self.scope]))
        self.addCleanup(release.process_exited, self.inst.committer, attempt)
        return attempt

    def until(self, probe, timeout=1.5):
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            if found := probe():
                return found
            time.sleep(0.01)
        self.fail("the barrier revoked nothing")


class DropSignal(unittest.TestCase):
    """The worker reports a drop only when it is shown (S-7, ENC-1 (i))."""

    def test_p29_cleanup_can_follow_a_closed_key_connection(self):
        wire = Client("", b"", b"")
        ours, theirs = socket.socketpair()
        with ours, theirs:
            wire._sock, wire._r, wire._w = ours, ours.makefile("rb"), ours.makefile("wb")
            wire.close()
            try:
                wire.forget(closing=False)
            except AttributeError:
                self.fail("cleanup tried to read from a connection that had already closed")
            self.assertTrue(wire._r.closed)

        class Reader:
            closed = False

            def close(self):
                self.closed = True

        # A prior best-effort connection close might have left its reader open.
        wire._r = Reader()
        wire.forget(closing=False)
        self.assertTrue(wire._r.closed)

    def test_p29_the_first_key_is_watched_through_reply_and_cleanup_without_a_barrier(self):
        source = """
import sys, time
from threading import Event
from types import SimpleNamespace
from upms import crypto, worker
from upms.process import elapsed

phase = sys.argv[1]
crypto.KEY_CACHE_SECONDS = 0.6 if phase == "reply" else 60    # after the reply, its own deadline counts

def stall():
    print(phase, flush=True)
    Event().wait()

class Wire:
    forgotten = 0

    def call(self, operation, **args):
        assert operation == "index_key"
        reply = {"key": "00" * 32, "deadline": elapsed() + 0.2, "lease": 1}
        if phase == "reply":
            stall()
        return reply

    def forget(self, *, closing):
        self.forgotten += 1
        if phase == "reader" and self.forgotten == 1 or phase == "cleanup" and self.forgotten == 2:
            stall()

class Probe(worker.Worker):
    def _seal(self, conn, segment):
        self._lease()
        return None, {}

def pause_receipt(*args):
    stall()

if phase == "receipt":
    worker.Attempt.received = pause_receipt
probe = Probe("tenant", "", None, Wire(), custody=object())
probe._stage(None, SimpleNamespace(tier="E1", span_ranges={}))
"""
        for phase in ("reply", "receipt", "reader", "cleanup"):
            with self.subTest(phase=phase):
                try:
                    out = subprocess.run([sys.executable, "-c", source, phase], capture_output=True,
                                         text=True, timeout=5)
                except subprocess.TimeoutExpired:
                    self.fail(f"the worker stayed alive with a stalled {phase}")
                self.assertEqual((out.returncode, out.stdout.strip()), (worker.DEADLINE_EXIT, phase), out.stderr)

    def test_p29r_an_expired_deadline_is_not_erased_by_the_next_lease(self):
        now = [0]
        watch = worker._LeaseWatchdog(lambda: now[0])
        watch.limit(5)
        now[0] = 6
        with mock.patch.object(worker.os, "_exit", side_effect=SystemExit) as leave:
            with self.assertRaises(SystemExit):
                watch.limit(66)
        leave.assert_called_once_with(worker.DEADLINE_EXIT)

    def test_p29r_a_closed_session_ends_the_custody_thread_and_a_lost_one_the_process(self):
        for closing, code in ((True, []), (False, [mock.call(worker.FENCED_EXIT)])):
            with self.subTest(closing=closing):
                conn = mock.Mock()
                conn.execute.side_effect = psycopg.OperationalError("gone")
                conn.fileno.side_effect = psycopg.OperationalError("closed")
                with mock.patch.object(worker.migrate, "serve", return_value=conn):
                    guard = worker.Guard("")
                if closing:
                    guard.close()

                class Wire:
                    def __enter__(self):
                        guard.check()
                        return self

                    def __exit__(self, *failure):
                        pass

                custody = worker.Custody(Wire)
                with (mock.patch.object(worker.os, "_exit", side_effect=SystemExit) as leave,
                      mock.patch.object(worker.sys, "stderr", io.StringIO()),
                      mock.patch.object(worker.Guard, "WATCH_SECONDS", 0.01),
                      mock.patch.object(threading, "excepthook")):
                    custody.begin(worker.Attempt(None))
                    custody._thread.join(5)
                    self.assertFalse(custody._thread.is_alive())
                    self.assertEqual(leave.mock_calls[:1], code)
                    if not closing:             # the guard's own thread comes too late to register the session
                        leave.reset_mock()
                        with self.assertRaises(SystemExit):
                            guard._watch()
                        self.assertEqual(leave.mock_calls, code)

    def test_p29r3_a_lost_session_ends_the_process_although_the_log_is_gone_or_full(self):
        conn = mock.Mock()
        conn.execute.side_effect = psycopg.OperationalError("gone")
        conn.fileno.side_effect = psycopg.OperationalError("closed")
        for log in ("open", "gone", "full"):
            with self.subTest(log=log), mock.patch.object(worker.migrate, "serve", return_value=conn):
                guard = worker.Guard("")
                reader, writer = os.pipe()
                self.addCleanup(os.close, writer)
                if log == "gone":
                    os.close(reader)
                else:
                    self.addCleanup(os.close, reader)
                if log == "full":
                    os.set_blocking(writer, False)
                    with self.assertRaises(BlockingIOError):
                        while True:
                            os.write(writer, bytes(4096))
                    os.set_blocking(writer, True)
                ended = threading.Event()

                def leave(status):
                    self.assertEqual(status, worker.FENCED_EXIT)
                    ended.set()
                    raise SystemExit

                with (open(writer, "w", closefd=False) as stderr, mock.patch.object(worker.sys, "stderr", stderr),
                      mock.patch.object(worker.os, "_exit", side_effect=leave),
                      mock.patch.object(worker.Guard, "WATCH_SECONDS", 0.01),
                      mock.patch.object(threading, "excepthook")):
                    guard.watch()
                    try:
                        self.assertTrue(ended.wait(5), "the log kept the process alive")
                    finally:
                        if log == "full":           # let a writer that waits go on, so that the test ends
                            os.set_blocking(reader, False)
                            with suppress(BlockingIOError):
                                while os.read(reader, 65536):
                                    pass
                            ended.wait(5)           # its exit must still meet the stand-in
                if log == "open":                   # a log that takes a line now can still make the writer wait (F-GP39-07)
                    os.set_blocking(reader, False)
                    with self.assertRaises(BlockingIOError):
                        os.read(reader, 1)

    def test_p29r_the_last_page_of_the_fields_leaves_the_reader(self):
        events = []

        class Wire:
            def call(self, operation, *, offset, **args):
                events.append(offset)
                return {"chunk": (b'{"a"', b": 1}")[offset].hex(), "next_offset": 1 if offset == 0 else None}

            def forget(self, *, closing):
                events.append(("forget", closing))

        self.assertEqual(worker.Worker("tenant", "", None, Wire(), custody=object())._fields(None, lambda: None), {"a": 1})
        self.assertEqual(events, [0, 1, ("forget", False)])

    def stage(self, seal, *, clear=None):
        """``Worker._stage`` over ``seal``, which gets the worker and an index lease."""
        numbers, forgotten = iter(range(1, 9)), []

        class Wire:
            def call(self, operation, **args):
                return {"key": "00" * 32, "deadline": process.elapsed() + 60, "lease": next(numbers)}

            def forget(self, *, closing):
                forgotten.append(closing)

        class Probe(worker.Worker):
            def _seal(self, conn, segment):
                return seal(self, self._lease())

        probe = Probe("tenant", "", None, Wire(), custody=object())
        exits, stderr = [], io.StringIO()

        def leave(code):
            exits.append((code, probe.attempt.dropped.is_set(), len(probe.attempt.held()) - 1))
            raise SystemExit(code)

        clear = clear or worker._release_failure_frames
        with (mock.patch.object(worker.os, "_exit", leave), mock.patch.object(worker.sys, "stderr", stderr),
              mock.patch.object(worker, "_release_failure_frames", clear)):
            try:
                probe._stage(None, SimpleNamespace(tier="E1", span_ranges={}))
                ended = None
            except BaseException as error:
                ended = type(error)
        self.assertEqual(forgotten, [False, probe.attempt.interrupted], "the last answer stayed in the reader's buffer")
        return probe.attempt, exits, ended

    def test_S7_a_stage_that_ends_or_fails_has_dropped_its_leases_before_it_says_so(self):
        def fails(probe, lease):
            raise MemoryError

        def cycle(probe, lease):
            lease_holder = [lease]
            lease_holder.append(lease_holder)
            return None, {}

        for name, seal, outcome in (("ends", lambda probe, lease: (None, {}), None), ("fails", fails, MemoryError),
                                    ("leaves a cycle", cycle, None)):
            with self.subTest(name):
                attempt, exits, ended = self.stage(seal)
                self.assertEqual((exits, ended), ([], outcome))
                self.assertEqual((attempt.dropped.is_set(), attempt.held()), (True, [1]))

    def test_S7_a_clean_up_that_fails_ends_the_process_and_signals_no_drop(self):
        def fails(probe, lease):
            raise MemoryError("the batch")

        def clear(error):
            raise MemoryError("the clean-up")

        _, exits, ended = self.stage(fails, clear=clear)
        self.assertEqual((exits, ended), ([(worker.REVOKED_EXIT, False, 1)], SystemExit))

        def text_left(probe, lease):
            text = "opened with the lease"      # still in this frame, while the lease is gone
            del lease
            raise MemoryError(len(text))

        _, exits, ended = self.stage(text_left, clear=clear)
        self.assertEqual((exits, ended), ([(worker.REVOKED_EXIT, False, 0)], SystemExit))

    def test_S7_a_lease_that_outlives_its_stage_ends_the_process_and_signals_no_drop(self):
        kept = []
        _, exits, ended = self.stage(lambda probe, lease: (kept.append(lease), (None, []))[1])
        self.assertEqual((exits, ended), ([(worker.REVOKED_EXIT, False, 1)], SystemExit))

    def test_S7_a_collection_of_the_other_lane_does_not_end_the_process(self):
        """Python collects for one thread at a time: beside another collection, ``gc.collect`` does nothing."""
        entered, go = threading.Event(), threading.Event()
        lane = None

        def paused(phase, info):
            if phase == "start" and threading.current_thread() is lane:
                entered.set()
                go.wait(5)

        def cycle(probe, lease):
            nonlocal lane
            holder = [lease]
            holder.append(holder)
            lane = threading.Thread(target=gc.collect)
            lane.start()
            self.assertTrue(entered.wait(5))
            threading.Timer(0.1, go.set).start()
            return None, {}

        gc.callbacks.append(paused)
        self.addCleanup(gc.callbacks.remove, paused)
        self.addCleanup(go.set)
        attempt, exits, ended = self.stage(cycle)
        lane.join()
        self.assertEqual((exits, ended), ([], None), "an ordinary collection ended both lanes")
        self.assertEqual((attempt.dropped.is_set(), attempt.held()), (True, [1]))

    def test_S7_a_handled_failure_keeps_no_lease_until_a_collection(self):
        def fails(lease):
            error = OSError()
            error.itself = error                        # so that only a collection would end its frames
            raise error

        lease = worker._AttemptLease(b"", 0.0, worker.Attempt(None))
        alive = weakref.ref(lease)
        try:
            fails(lease)
        except Exception as error:
            self.assertEqual(worker._failure_reason(error), "payload_io")
        del lease
        self.assertIsNone(alive())

    def test_S7_a_worker_never_acknowledges_a_count_that_cannot_be_its_own(self):
        for told, answers in ((None, False), (1, False), (2, True), (3, True)):
            with self.subTest(told=told):
                attempt, calls = worker.Attempt(None), []
                lease = worker._AttemptLease(b"", 0.0, attempt)
                attempt.received(1, lease, lambda: -1.0)
                attempt.received(2, lease, lambda: -1.0)
                del lease
                self.assertTrue(attempt.let_go())
                custody = worker.Custody(None)
                custody._open[attempt.identity] = attempt

                class Wire:
                    def call(self, operation, **args):
                        calls.append(operation)
                        return {"attempts": [{"attempt": attempt.identity, "epoch": 7, "leases": told}], "ended": True}

                with (mock.patch.object(worker.os, "_exit", side_effect=SystemExit) as leave,
                      mock.patch.object(worker.sys, "stderr", io.StringIO())):
                    try:
                        custody.settle(Wire())
                    except SystemExit:
                        pass
                self.assertEqual(calls, ["index_revoked"] + ["index_dropped"] * answers)
                self.assertEqual(leave.call_args_list, [] if answers else [mock.call(worker.REVOKED_EXIT)])

    def test_p55c_a_key_that_waited_past_its_deadline_is_not_installed(self):
        """D4 §15 (F-B62-05): the reader's buffer is cleared before the key is taken, and that is a wait. The worker still
        says that it got the lease and holds it no more."""
        now = [0.0]
        for waited in (59.0, 60.0):
            now[0] = 0.0
            client = mock.Mock(call=lambda operation: {"key": "00" * 32, "deadline": 60.0, "lease": 1},
                               forget=lambda closing: now.__setitem__(0, waited))
            build = worker.Worker("tenant", None, None, client, clock=lambda: now[0], custody=mock.Mock())
            build.attempt.watchdog = mock.Mock()
            with self.subTest(waited=waited), mock.patch.object(worker, "bytes", wraps=bytes, create=True) as decoded:
                if waited < 60:
                    self.assertEqual(build._lease().key, bytes(32))
                else:
                    with self.assertRaises(lexical.LeaseEnded) as late:
                        build._lease()
                    self.assertEqual(late.exception.fields, {"reason": "key_deadline"})
                    worker._release_failure_frames(late.exception)
                self.assertEqual(decoded.fromhex.call_count, int(waited < 60))
                self.assertEqual(build.attempt.held(), [1])

    def test_p55e_U2_a_batch_is_staged_only_in_the_time_of_its_keys(self):
        """D4 §15 (Amendment 15): "Finishing or recording a staging effect renews no input." Room for the batch is asked
        for, and the row is sent, after the watch over its keys has ended. The lock that takes a key is a wait too."""
        now, late = [0.0], {"error": "payload_unavailable", "reason": "key_deadline"}

        class Connection:
            @contextmanager
            def transaction(self):
                yield
                commits.append(now[0])

            def execute(self, sql, params):
                sent.append(sql)
                now[0] += seconds * (where == "the row" and sql.startswith("INSERT"))

        class Lock:
            def __enter__(self):
                now[0] += seconds * (where == "the lock" and sys._getframe(1).f_code.co_name == "received")

            def __exit__(self, *exc):
                pass

        def call(operation, **args):
            now[0] += seconds * (where == "the room" and operation == "index_stage")
            return {"key": "00" * 32, "deadline": 60.0, "lease": 1}

        segment = SimpleNamespace(tenant="tenant", tier="E1", identity="s", scope="scope", span_ranges={})
        for where in ("the lock", "the room", "the row"):
            for seconds in (59.0, 60.0):
                now[0], commits, sent = 0.0, [], []
                build = worker.Worker("tenant", None, None, mock.Mock(call=call), clock=lambda: now[0])
                build.admit_staging, build.attempt._lock = True, Lock()
                build._seal = lambda conn, seg: (build._lease() and (b"a", b"b", b"c"), {})
                with self.subTest(where=where, seconds=seconds), \
                        mock.patch.object(worker, "_LeaseWatchdog", mock.MagicMock()):      # it reads the host's clock
                    if seconds < 60:
                        build._stage(Connection(), segment)
                    else:
                        with self.assertRaises(UpmsError) as error:
                            build._stage(Connection(), segment)
                        self.assertEqual(error.exception.to_dict(), late)
                    self.assertEqual((len(commits), build.attempt._received), (int(seconds < 60), 1))
                    self.assertEqual(bool(sent), seconds < 60 or where != "the lock")   # a late key seals nothing

    def test_S7_an_answer_that_nobody_read_is_gone_with_its_connection(self):
        """An interrupted call leaves its late answer in the socket; the last one read stays in the reader."""
        for closing in (False, True):
            with self.subTest(closing=closing):
                ours, theirs = socket.socketpair()
                self.addCleanup(theirs.close)
                wire = Client("", b"", b"")
                wire._sock, wire._r, wire._w = ours, ours.makefile("rb"), ours.makefile("wb")
                theirs.sendall(b'{"id":1,"result":{}}\n')
                self.assertEqual(wire.call("index_key"), {})
                read = wire._r
                wire.forget(closing=closing)
                self.assertTrue(read.closed)
                self.assertEqual(ours.fileno() == -1, closing)
                if not closing:
                    theirs.sendall(b'{"id":2,"result":{}}\n')
                    self.assertEqual(wire.call("index_abort"), {})
                wire.close()

    def test_S7_two_lanes_answer_apart_and_only_for_what_they_hold(self):
        lanes = [worker.Attempt(None) for _ in range(2)]
        custody, calls = worker.Custody(None), []
        kept = [worker._AttemptLease(b"", 0.0, attempt) for attempt in lanes]
        for attempt, lease in zip(lanes, kept):
            custody._open[attempt.identity] = attempt
            attempt.received(1, lease, lambda: -1.0)
        del lease

        class Wire:
            def call(self, operation, **args):
                calls.append((operation, args))
                return {"attempts": [{"attempt": a.identity, "epoch": 7, "leases": 1} for a in lanes]
                        if operation == "index_revoked" and len(kept) < 2 else [], "ended": True}

        custody.settle(Wire())
        self.assertEqual(calls, [("index_revoked", {"held": {a.identity: [1, 1] for a in lanes}})])
        kept.pop()
        self.assertTrue(lanes[1].let_go())
        self.assertFalse(lanes[0].let_go())
        calls.clear()
        with (mock.patch.object(worker.os, "_exit", side_effect=SystemExit), self.assertRaises(SystemExit),
              mock.patch.object(worker.sys, "stderr", io.StringIO()), mock.patch.object(custody, "DROP_SECONDS", 0.1)):
            custody.settle(Wire())
        self.assertEqual([args.get("held") for _, args in calls],
                         [{lanes[0].identity: [1, 1], lanes[1].identity: [1]}], "the lane that still holds a lease was cleared")


class RevocationThread(unittest.TestCase):
    """The thread that answers a barrier outlives a lack of memory, or takes the process with it."""

    def watched(self, first):
        """An attempt that has let go, revoked while the first connection fails with ``first``."""
        attempt, told, exits = worker.Attempt(None), threading.Event(), queue.Queue()

        class Wire:
            def __enter__(self):
                return self

            def __exit__(self, *exc):
                pass

            def call(self, operation, **args):
                if operation == "index_revoked":
                    return {"attempts": [] if told.is_set() else [{"attempt": attempt.identity, "epoch": 7, "leases": 0}]}
                self.told = args
                told.set()
                return {"ended": True}

        wires = iter([first, Wire()])

        def connect():
            wire = next(wires)
            if isinstance(wire, BaseException):
                raise wire
            return wire

        custody = worker.Custody(connect)
        attempt.dropped.set()
        with mock.patch.object(worker.os, "_exit", exits.put), mock.patch.object(worker.sys, "stderr", io.StringIO()):
            custody.begin(attempt)
            custody._thread.join(3 if isinstance(first, MemoryError) else 30)
        return attempt, custody, told, exits

    def test_S7_a_lack_of_memory_does_not_end_the_answer_to_a_barrier(self):
        attempt, custody, told, exits = self.watched(MemoryError())
        self.assertTrue(told.is_set())
        self.assertTrue(attempt.revoked)
        self.assertNotIn(attempt.identity, custody._open)
        self.assertTrue(exits.empty())

    def test_S7_a_process_that_can_no_longer_answer_a_barrier_ends(self):
        _, custody, told, exits = self.watched(RuntimeError())
        self.assertFalse(custody._thread.is_alive())
        self.assertFalse(told.is_set())
        self.assertEqual([exits.get() for _ in range(exits.qsize())], [worker.REVOKED_EXIT])


# ``upms-worker`` itself, without ``--once``. The first process that opens the target's text for its terms (E1) says
# who it is and holds the text until it ends. With ``expire``, that many processes one after the other hold it past their lease instead:
# their clock passes the deadline, and each says whether the lease's next use was refused. The rest is the product's.
LASTING = r'''
import os, socket, sys, time
from types import SimpleNamespace

from upms import client, config, crypto, lexical, process, worker

path, dsn, port, held, expire = sys.argv[1:]
if int(port):
    class Loopback(socket.socket):
        def __init__(self, *_):
            super().__init__(socket.AF_INET, socket.SOCK_STREAM)

        def connect(self, _):
            super().connect(("127.0.0.1", int(port)))
            self.sendall(b"%10d" % os.getpid())

    client.socket = SimpleNamespace(socket=Loopback, AF_UNIX=None, SOCK_STREAM=None, SHUT_RDWR=socket.SHUT_RDWR)
config.Config.worker_conninfo = lambda self: dsn
payload, stage, passed, tier = lexical.payload, worker.Worker._stage, [0], [None]
worker.Worker.__init__.__kwdefaults__["clock"] = lambda: process.elapsed() + passed[0]


def staged(self, conn, segment):
    tier[0] = segment.tier
    return stage(self, conn, segment)


def read(store, tenant, ref, lease, clock):
    text = payload(store, tenant, ref, lease, clock)
    if tier[0] == "E1" and text == b"text of the unit to delete":
        with open(held, "a+") as marks:
            marks.seek(0)
            if len(marks.readlines()) < max(1, int(expire)):
                said = "holds"
                if int(expire):
                    lease.use(clock)
                    passed[0] = crypto.KEY_CACHE_SECONDS
                    try:
                        lease.use(clock)
                        said = "used"
                    except lexical.LeaseEnded:
                        said = "refused"
                marks.write(f"{process.identity(os.getpid())} {said}\n")
                marks.flush()
                if not int(expire):
                    time.sleep(60)
    return text


lexical.payload, worker.Worker._stage = read, staged
worker.own_cluster = lambda cfg: None      # the test cluster is not in the data directory
raise SystemExit(worker.main(["--config", path]))
'''


class LastingWorker(Workers):
    def until(self, probe, timeout=60):
        end = time.monotonic() + timeout
        while not (found := probe()):
            self.assertIsNone(self.process.poll(), "the worker is gone")
            self.assertLess(time.monotonic(), end, "nothing took the work over")
            time.sleep(0.1)
        return found

    def settings(self):
        path, held = Path(self.root, "worker.toml"), Path(self.root, "held")
        path.write_bytes(config.render(**{name: getattr(self.cfg, name) for name in (
            "tenant", "data_dir", "socket", "pg_socket_dir", "pg_bin", "owner_dir", "service_dir")}))
        path.chmod(0o600)
        held.unlink(missing_ok=True)
        return path, held

    def start(self, path, held, log=subprocess.DEVNULL, expire=0):
        self.process = subprocess.Popen(
            [sys.executable, "-W", "ignore", "-c", LASTING, str(path), self.worker_dsn, str(self.port or 0),
             str(held), str(expire)], stdout=subprocess.DEVNULL, stderr=log)
        self.addCleanup(self.process.wait, 10)
        self.addCleanup(self.process.kill)

    def test_F_M_01_a_note_after_a_deletion_that_ended_the_worker_is_indexed(self):
        path, held = self.settings()
        request, token = self.ready()
        with open(Path(self.root, "worker-log"), "w+") as log:
            self.start(path, held, log)
            first = int(self.until(lambda: held.exists() and held.read_text()).split(":")[0])
            answer, took = self.delete(request, token)
            self.assertIsNone(answer["error"], answer)
            self.assertLess(took, DEADLINE)
            self.assertIn("aborted", self.attempts(), "the exit of the process that held the leases is not seen")
            self.assertNotEqual(first, self.process.pid)
            later = self.direct("the late cormorant is findable")
            self.until(lambda: self.sql("SELECT 1 FROM canonical.segment WHERE tier = 'E1' AND state = 'published'"
                                        " AND span_ranges ? %s", (later,)))
            log.seek(0)
            lines = log.read()
        self.assertEqual(lines.count("restarting"), 1, "the other lane was stopped too: " + lines)
        self.assertRegex(lines, "restarting lane=(ordinary|sweep) exit=125 reason=revoked_lease_held pause=0")
        ends = self.ok(self.connection("cli"), "status")["processing"]["worker_ends"]
        self.assertEqual(sorted((told["count"], told["last"]) for told in ends.values()),
                         [(0, None), (1, "revoked_lease_held")])
        reply = self.call(self.connection("cli"), "search", query_text="cormorant")
        self.assertIn(later, json.dumps(reply))

    def test_W41_the_work_of_a_killed_worker_goes_on_after_the_next_start(self):
        path, held = self.settings()
        self.start(path, held)
        holder = self.until(lambda: held.exists() and held.read_text()).split()[0]
        children = Path(f"/proc/{self.process.pid}/task/{self.process.pid}/children").read_text().split()
        lanes = [process.identity(int(child)) for child in children]
        self.assertEqual((len(lanes), holder in lanes), (len(worker.LANES), True))
        attempt = ("SELECT state, send_owner_connection FROM canonical.release_right WHERE send_owner_process = %s"
                   " AND state <> 'sent'", (holder,))
        (state, interrupted), = self.sql(*attempt)
        self.assertEqual(state, "sending")
        self.process.kill()
        self.process.wait(10)
        end = time.monotonic() + 5
        while not all(map(process.exited, lanes)):
            self.assertLess(time.monotonic(), end, "a process of the worker outlived it")
            time.sleep(0.01)
        self.assertEqual(self.indexed(), [], "the interrupted work was finished without a worker")
        self.start(path, held)
        (finished,), = self.until(self.indexed)
        self.assertNotEqual("worker:" + finished, interrupted)
        self.assertTrue(release.settle_exited(self.inst.committer, [self.scope]))
        self.assertEqual(self.sql(*attempt), [("aborted", interrupted)])

    def indexed(self):
        """The published part of the term index that holds the target."""
        return self.sql("SELECT segment_id FROM canonical.segment WHERE tenant_id = %s AND tier = 'E1'"
                        " AND state = 'published' AND span_ranges ? %s", (self.tenant, self.target))

    def test_W41_the_work_of_a_worker_whose_lease_ended_is_given_out_after_its_exit_and_finished(self):
        """D4 §3.1 (Amendment 9 A15), W-41 as Amendment 15 makes it. It happens twice to the same work."""
        path, held = self.settings()
        begin, given = index_jobs.IndexJobs.begin, []

        def giving(jobs, *args, **options):
            before = held.read_text().splitlines() if held.exists() else []
            gone = [process.exited(line.split()[0]) for line in before]     # as it is before the work is given out
            job = begin(jobs, *args, **options)
            if job.segment.tier == "E1" and self.target in job.segment.span_ranges:
                given.append(gone)
            return job

        with open(Path(self.root, "worker-log"), "w+") as log, mock.patch.object(index_jobs.IndexJobs, "begin", giving):
            self.start(path, held, log, expire=2)
            self.until(self.indexed)
            log.seek(0)
            lines = log.read()
        holders, said = zip(*(line.split() for line in held.read_text().splitlines()))
        self.assertEqual((said, len(set(holders))), (("refused", "refused"), 2))
        self.assertEqual(given, [[], [True], [True, True]],
                         "the work was given out while a process still held its keys")
        self.assertEqual(re.findall(r"exit=(\d+) reason=(\w+) pause=(\d+)", lines), [("124", "lease_deadline", "1")] * 2)


# ``worker._lasting`` around one lane's processes that end as they are told: a status, or ``stay``. Each says when it
# began, as which process and under which parent.
ENDS = r'''
import json, os, sys, time
from upms import worker

worker.RESTART_SECONDS, worker.RESTART_WINDOW = (0.5, 2), 6


def serve(lane, ends, since):
    print(json.dumps([os.getpid(), os.getppid(), time.monotonic()]), flush=True)
    end = json.loads(sys.argv[1])[int(open(sys.argv[2]).read())]
    with open(sys.argv[2], "r+") as count:
        number = int(count.read()) + 1
        count.seek(0)
        count.write(str(number))
    if end == "stay":
        time.sleep(60)
    os._exit(end)


raise SystemExit(worker._lasting(serve, ["ordinary"]))
'''


# The same with a clock of the test's own and the product's pauses. A wait for a pause moves the clock by that pause,
# and a process that ends moves it by the time it is told to have run.
CLOCKED = r'''
import json, os, select, sys
from types import SimpleNamespace
from upms import worker

turns, now, turn = json.loads(sys.argv[1]), [0.0], [0]


class Exits:
    def __init__(self):
        self.real = select.poll()
        self.register, self.unregister = self.real.register, self.real.unregister

    def poll(self, wait=None):
        if wait is not None:
            now[0] += wait / 1000
            return []
        found = self.real.poll()
        now[0] += turns[turn[0]][1]
        turn[0] += 1
        return found


def serve(lane, ends, since):
    print(json.dumps([os.getpid(), now[0]]), flush=True)
    os._exit(turns[turn[0]][0])


worker.time = SimpleNamespace(monotonic=lambda: now[0])
worker.select = SimpleNamespace(poll=Exits, POLLIN=select.POLLIN)
raise SystemExit(worker._lasting(serve, ["ordinary"]))
'''


class Restarts(unittest.TestCase):
    def test_p29_worker_ends_reports_only_the_lanes_recent_ends(self):
        processing = worker.Processing(clock=lambda: 500)
        cfg = SimpleNamespace(owner_dir="owner", service_dir="services", objects="objects", socket="socket",
                              tenant="tenant", worker_conninfo=lambda: "worker")
        reports = {}

        def schedule(operation, lane, ends, since, until):
            self.assertEqual(operation, "index_schedule")
            reports[lane] = ends
            processing.asked(lane, ends, since, until)
            return {"work": []}

        store = SimpleNamespace(close=lambda: None)
        with (mock.patch.object(worker.gateb_entry, "admit", return_value=nullcontext()),
              mock.patch.object(worker, "ObjectStore", return_value=store),
              mock.patch.object(worker, "IndexClient", return_value=nullcontext(SimpleNamespace(call=schedule))),
              mock.patch.object(worker.time, "monotonic", return_value=500)):
            worker._serve_lane(cfg, "ordinary", ends=((200, "lease_deadline", "a"), (201, "revoked_lease_held", "b")), since=100)
            worker._serve_lane(cfg, "sweep", ends=((199, "lease_deadline", "c"),), since=100)
        self.assertEqual(reports, {"ordinary": [(201, "revoked_lease_held", "b")], "sweep": []})
        self.assertEqual(processing.cut()[2]["worker_ends"], {
            "ordinary": {"count": 1, "last": "revoked_lease_held"},
            "sweep": {"count": 0, "last": None},
        })

    def test_p33_worker_ends_age_without_another_poll(self):
        now = [500]
        processing = worker.Processing(clock=lambda: now[0])

        def expect(count, reason, **marks):
            self.assertEqual(processing.cut()[2]["worker_ends"], {
                "ordinary": {"count": count, "last": reason, **marks},
                "sweep": {"count": 0, "last": None},
            })

        for lane in ("ordinary", "sweep"):
            processing.asked(lane, since=100, until=500)
        expect(0, None)
        ends = [(498, "lease_deadline", "a"), (499, "lease_deadline", "b"), (500, "revoked_lease_held", "c")]
        for _ in range(2):          # repeated polls report the same exits
            processing.asked("ordinary", ends, since=100, until=500)
        expect(3, "revoked_lease_held")
        for now[0], count, covered in ((798, 2, 2), (799, 1, 1), (800, None, 0)):
            processing.asked("sweep", since=100, until=now[0])
            expect(count, "revoked_lease_held" if count else None, covered_seconds=covered)
        processing.asked("ordinary", ends, since=100, until=800)    # 300 s later, and the worker still asks
        expect(0, None)
        # Reports of two workers overlap, and one arrives late.
        now[0] = 1000
        processing = worker.Processing(clock=lambda: now[0])
        processing.asked("ordinary", [(950, "lease_deadline", "a")], since=900, until=990)
        processing.asked("ordinary", [(950, "lease_deadline", "a")], since=940, until=980)
        processing.asked("ordinary", since=900, until=960)
        self.assertEqual(processing.cut()[2]["worker_ends"]["ordinary"],
                         {"count": 1, "last": "lease_deadline", "covered_seconds": 90})

    def test_p33r4_W54_each_exit_counts_once_in_the_time_that_its_report_covers(self):
        """F-B52-09: two exits at one time, a report over no time, and the edges of an interval."""
        now = [1000]
        processing = worker.Processing(clock=lambda: now[0])

        def expect(**expected):
            self.assertEqual(processing.cut()[2]["worker_ends"]["ordinary"], expected)

        processing.asked("ordinary", (), 740, 800)
        processing.asked("ordinary", [(900, "lease_deadline", "a")], 900, 900)
        expect(count=0, last=None, covered_seconds=60)
        ends = [(900, "lease_deadline", "a"), (900, "lease_deadline", "b"), (950, "revoked_lease_held", "c")]
        for _ in range(2):
            processing.asked("ordinary", ends, 900, 950)
            expect(count=3, last="revoked_lease_held", covered_seconds=110)
        now[0] = 1200                       # 300 s after the first two, which now are outside
        expect(count=1, last="revoked_lease_held", covered_seconds=50)
        now[0] = 1249
        expect(count=1, last="revoked_lease_held", covered_seconds=1)
        now[0] = 1250
        expect(count=None, last=None, covered_seconds=0)

    def test_p33r4_W54_the_supervisor_takes_one_true_report_from_each_child(self):
        """F-B52-09, F-B61-07: two threads end a child, or its report is damaged. The lane goes on, and each exit is told
        once, with the reason and the time of the thread that ended the child."""
        source = '''
import json, os, sys, time
from upms import worker

reports = [None, b"", b"1", b"nan revoked_lease_held\\n", b"inf revoked_lease_held\\n", b"-NOW revoked_lease_held\\n", b"\\xff\\xfe a\\n",
           b"0.5 revoked_lease_held\\n", b"99999999999.5 revoked_lease_held\\n", b"NOW unknown_reason\\n", b"NOW lease_dead", b"NOW revoked_lease_held\\nNOW lease_dead", b"x" * 200,
           b"0.5 lease_deadline\\nNOW revoked_lease_held\\n", b"NOW revoked_lease_held"]


def serve(lane, ends, since):
    print(json.dumps([since, time.monotonic(), ends]), flush=True)
    if len(ends) == len(reports):
        return 0
    if (report := reports[len(ends)]) is None:
        leave, os._exit = os._exit, lambda status: None         # the first thread has written and is not gone yet
        worker._end(b"lease_drop_unconfirmed")
        time.sleep(0.5)                                         # the parent is awake long before the other one writes
        print(json.dumps(time.monotonic()), flush=True)
        worker._end(b"lease_deadline", worker.DEADLINE_EXIT)
        leave(worker.DEADLINE_EXIT)
    os.write(worker._note, report.replace(b"NOW", b"%r" % time.monotonic()))
    os._exit(worker.REVOKED_EXIT)


worker.RESTART_SECONDS = 0, 0
raise SystemExit(worker._lasting(serve, ["ordinary"]))
'''
        ran = subprocess.run([sys.executable, "-W", "ignore", "-c", source], capture_output=True, text=True, timeout=60)
        self.assertEqual(ran.returncode, 0, ran.stderr)
        first, second_thread, *told = [json.loads(line) for line in ran.stdout.splitlines()]
        told.insert(0, first)
        self.assertGreaterEqual(told[1][2][0][0], second_thread)
        self.assertEqual([len(ends) for _, _, ends in told], list(range(16)))
        for since, until, ends in told:
            self.assertTrue(all(at <= until for at, _, _ in ends))
            self.assertTrue(all(at >= since for at, _, _ in ends[-1:]))
        *_, (_, _, ends) = told
        self.assertEqual(len({identity for *_, identity in ends}), 15)
        read = {0: "lease_deadline", 11: "revoked_lease_held", 13: "revoked_lease_held"}
        self.assertEqual([reason for _, reason, _ in ends], ["lease_deadline", *["revoked_lease_held"] * 14])
        # A time that is not known leaves a gap up to the moment at which the end was noticed.
        gaps = [after[0] > before[0] for before, after in zip(told, told[1:])]
        self.assertEqual(gaps, [number not in read for number in range(15)])

    def test_p69_W54_competing_revocations_report_the_exit_that_won(self):
        source = """
import json, os, time
from upms import worker

def serve(lane, ends, since):
    if ends:
        print(json.dumps(ends), flush=True)
        return 0
    exit, os._exit = os._exit, lambda status: None
    worker._end(b"revoked_lease_held")
    os._exit = exit
    print(json.dumps(time.monotonic()), flush=True)
    worker._end(b"revocation_thread_stopped")

raise SystemExit(worker._lasting(serve, ["ordinary"]))
"""
        ran = subprocess.run([sys.executable, "-W", "ignore", "-c", source], text=True, capture_output=True, timeout=60)
        self.assertEqual(ran.returncode, 0, ran.stderr)
        start, ends = map(json.loads, ran.stdout.splitlines())
        [(at, reason, _)] = ends
        self.assertEqual(reason, "revocation_thread_stopped")
        self.assertGreaterEqual(at, start)

    def test_p33r5_W54_a_report_of_one_exit_counts_once_whatever_it_says(self):
        """F-B57-06: a second report gives the same exit another time."""
        processing = worker.Processing(clock=lambda: 1000)
        for at, until in ((800, 950), (801, 1000), (800, 1000)):
            processing.asked("ordinary", [(at, "lease_deadline", "a")], 700, until)
            self.assertEqual(processing.cut()[2]["worker_ends"]["ordinary"]["count"], 1)

    def test_p33r5_W54_a_child_ends_in_its_own_time(self):
        """F-B57-06: the second child leaves the time at which the first one ended. When it ended itself is not known."""
        source = '''
import json, os, time
from upms import worker


def serve(lane, ends, since):
    print(json.dumps([since, ends]), flush=True)
    if len(ends) == 2:
        return 0
    os.write(worker._note, b"%r lease_deadline\\n" % (ends[0][0] if ends else time.monotonic()))
    os._exit(worker.DEADLINE_EXIT)


worker.RESTART_SECONDS = 0, 0
raise SystemExit(worker._lasting(serve, ["ordinary"]))
'''
        ran = subprocess.run([sys.executable, "-W", "ignore", "-c", source], capture_output=True, text=True, timeout=60)
        self.assertEqual(ran.returncode, 0, ran.stderr)
        (first, _), (second, one), (third, two) = [json.loads(line) for line in ran.stdout.splitlines()]
        self.assertEqual(first, second)
        self.assertEqual([len(one), len(two)], [1, 2])
        self.assertGreater(third, two[0][0])                # the count begins anew after the second end was noticed

    def test_p29_logging_after_readiness_can_block_and_a_full_queue_drops_lines(self):
        source = """
import os, sys
from threading import Event
from upms import worker

writer = os.write
def write(fd, data):
    if fd == 2 and b"restarting" in data:
        print("log blocked", flush=True)
        Event().wait()
    return writer(fd, data)

class Bounded(worker.Queue):
    def put_nowait(self, line):
        try:
            return super().put_nowait(line)
        except worker.Full:
            print("dropped", flush=True)
            raise

worker.os.write = write
worker.Queue = Bounded
worker.RESTART_SECONDS = (0, 0)

class Stderr:
    def __getattr__(self, name):
        return getattr(sys.__stderr__, name)

    def write(self, line):
        if "DeprecationWarning" in line:
            Event().wait()
        return sys.__stderr__.write(line)

sys.stderr = Stderr()
def serve(lane, ends, since):
    if not ends:
        worker._end(b"revoked_lease_held")
    if len(ends) == 1:
        # The writer has a turn before replacements fill the queue.
        import time
        time.sleep(0.2)
    if not since < ends[0][0]:
        os._exit(9)         # it has counted from before the first end
    if len(ends) == 36:
        print("replacement finished", flush=True)
        os._exit(7)
    worker._end(b"revoked_lease_held")

sys.exit(worker._lasting(serve, ["ordinary"]))
"""
        try:
            out = subprocess.run([sys.executable, "-W", "default", "-c", source], capture_output=True,
                                 text=True, timeout=10)
        except subprocess.TimeoutExpired:
            self.fail("the supervisor waited for its log")
        self.assertEqual(out.returncode, 7, out.stderr)
        self.assertIn("log blocked", out.stdout)
        self.assertIn("dropped", out.stdout)
        self.assertIn("replacement finished", out.stdout)

    def begin(self, *ends):
        count = tempfile.NamedTemporaryFile("w", suffix=".turn")
        self.addCleanup(count.close)
        count.write("0")
        count.flush()
        process = subprocess.Popen([sys.executable, "-W", "ignore", "-c", ENDS, json.dumps(ends), count.name],
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.addCleanup(process.communicate)
        self.addCleanup(process.kill)
        return process

    def ended(self, *ends):
        running = self.begin(*ends)
        out, _ = running.communicate(timeout=30)
        rows = [json.loads(line) for line in out.splitlines()]
        self.assertEqual({parent for _, parent, _ in rows}, {running.pid})
        self.assertEqual(len({pid for pid, _, _ in rows}), len(rows), "a process was used again")
        starts = [at for _, _, at in rows]
        return running.returncode, [b - a for a, b in zip(starts, starts[1:])]

    def test_F_M_01_only_an_end_over_leases_is_followed_by_a_new_process(self):
        for status in (0, 1, 3, worker.FENCED_EXIT, 128):
            with self.subTest(status=status):
                self.assertEqual(self.ended(status, 0), (status, []))
        status, pauses = self.ended(124, 125, 126, 127, 7)
        self.assertEqual((status, len(pauses)), (7, 4))

    def test_F_M_01_the_pause_grows_to_its_bound_until_the_ends_are_long_past(self):
        """The first process after a barrier (125) follows at once, the first after a deadline (124) does not."""
        for ends, expected in ((((125, 0), (124, 0), (125, 0), (125, 0), (125, 0), (125, 0), (125, 0), (124, 0), (125, 0)),
                                (0, 1, 2, 4, 8, 16, 30, 30, 30)),                       # D4 §3.1: up to 30 s
                               (((124, 0), (125, 0), (125, 301)), (1, 1, 301))):        # five minutes without an end
            ran = subprocess.run([sys.executable, "-W", "ignore", "-c", CLOCKED, json.dumps([*ends, (0, 0)])],
                                 capture_output=True, text=True, timeout=30)
            self.assertEqual(ran.returncode, 0, ran.stderr)
            rows = [json.loads(line) for line in ran.stdout.splitlines()]
            self.assertEqual(len({pid for pid, _ in rows}), len(ends) + 1, "a process was used again")
            for (_, a), (_, b), pause in zip(rows, rows[1:], expected, strict=False):
                self.assertAlmostEqual(b - a, pause, delta=0.01, msg=rows)

    def test_F_B13_04_a_lane_that_goes_on_neither_hides_nor_shortens_the_ends_of_the_other(self):
        """The same pauses beside a lane that ends once, and each new process knows the ends of its lane before it."""
        source = ENDS.replace("def serve(lane, ends, since):\n", """def serve(lane, ends, since):
    if lane == "sweep":
        print(json.dumps(["sweep", os.getpid(), len(ends), time.monotonic()]), flush=True)
        time.sleep(60 if ends else 1.2)
        os._exit(125)
    print(json.dumps([reason for _, reason, _ in ends]), flush=True)
""").replace('["ordinary"]', 'worker.LANES')
        self.assertNotEqual(source, ENDS)
        with mock.patch.dict(globals(), ENDS=source):
            running = self.begin(125, 124, 125, 0)
        out, _ = running.communicate(timeout=30)
        rows = [json.loads(line) for line in out.splitlines()]
        (_, _, none, began), (_, sweep, one, again) = [row for row in rows if row[:1] == ["sweep"]]
        self.assertEqual((none, one), (0, 1))
        self.assertLess(again - began, 1.6, "a lane waited for the ends of the other")
        self.assertFalse(os.path.exists(f"/proc/{sweep}"), "the other lane outlived its parent")
        self.assertEqual([row for row in rows if not row or type(row[0]) is str and row[0] != "sweep"],
                         [[], ["revoked_lease_held"], ["revoked_lease_held", "lease_deadline"],
                          ["revoked_lease_held", "lease_deadline", "revoked_lease_held"]])
        starts = [row[2] for row in rows if row and type(row[0]) is int]
        for (a, b), least in zip(zip(starts, starts[1:]), (0, 0.5, 1), strict=True):
            self.assertGreaterEqual(b - a, least)

    def test_F_B13_01_a_log_that_takes_nothing_stops_neither_the_end_nor_the_next_process(self):
        for name in ("closed", "full"):
            with self.subTest(name):
                reader, writer = os.pipe()
                if name == "closed":
                    os.close(reader)
                else:
                    self.addCleanup(os.close, reader)
                    os.set_blocking(writer, False)
                    with self.assertRaises(BlockingIOError):
                        while True:
                            os.write(writer, bytes(4096))
                    os.set_blocking(writer, True)
                count = tempfile.NamedTemporaryFile("w", suffix=".turn")
                self.addCleanup(count.close)
                count.write("0")
                count.flush()
                source = ENDS.replace("    os._exit(end)", "    if end == 125:\n        worker._end(b'revoked_lease_held')\n"
                                      "    worker._say('goes on')\n    os._exit(end)")
                try:
                    ran = subprocess.run([sys.executable, "-W", "ignore", "-c", source, json.dumps([125, 124, 7]), count.name],
                                         stdout=subprocess.PIPE, stderr=writer, timeout=20)
                finally:
                    os.close(writer)
                self.assertEqual((ran.returncode, len(ran.stdout.splitlines())), (7, 3))

    def test_F_M_01_a_stop_from_outside_leaves_no_process(self):
        for stop, status in ((signal.SIGTERM, -signal.SIGTERM), (signal.SIGKILL, -signal.SIGKILL), (signal.SIGINT, 0)):
            with self.subTest(stop=stop.name):
                running = self.begin("stay", "stay")
                child, _, _ = json.loads(running.stdout.readline())
                name = process.identity(child)
                self.assertFalse(process.exited(name))
                running.send_signal(stop)
                self.assertEqual(running.wait(5), status)
                end = time.monotonic() + 2
                while not process.exited(name):
                    self.assertLess(time.monotonic(), end, "the worker outlived its parent")
                    time.sleep(0.01)
                self.assertEqual(running.stdout.read(), "", "another process was started")


class ProcessIdentity(unittest.TestCase):
    def test_S7_only_the_named_processs_exit_counts(self):
        child = subprocess.Popen([sys.executable, "-c", "import sys; sys.stdin.read()"], stdin=subprocess.PIPE)
        try:
            name = process.identity(child.pid)
            pid, started, boot = name.split(":")
            self.assertFalse(process.exited(name))
            self.assertFalse(process.exited(pid))
            self.assertTrue(process.exited(f"{pid}:{int(started) - 1}:{boot}"), "a later process took the ID")
            self.assertTrue(process.exited(f"{pid}:{started}:another-boot"))
            child.send_signal(signal.SIGSTOP)
            self.assertFalse(process.exited(name))
        finally:
            child.kill()
            os.waitid(os.P_PID, child.pid, os.WEXITED | os.WNOWAIT)
            self.assertTrue(process.exited(name), "a zombie has exited")
            child.stdin.close()
            child.wait(5)
        self.assertTrue(process.exited(name) and process.exited(pid))
        for unknown in ("fixture", "", "p1", "1:2"):
            self.assertFalse(process.exited(unknown))


if __name__ == "__main__":
    unittest.main()
