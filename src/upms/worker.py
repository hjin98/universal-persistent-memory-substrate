"""The E1, E2 and A worker process (D4 §§3.1, 3.2, 9.3, 9.6).

Run with `python -m upms.worker --config PATH`. It reads only its own service
credential, uses the worker database role and obtains the job's keys from upmsd.

Without `--once` each lane works in a child process of its own. One that ended itself because a lease
outlived its time (124, 125) is replaced after a pause; every other end is this process's own.
"""
from __future__ import annotations

import gc
from contextlib import contextmanager, suppress
import json
import math
import os
import re
import select
import signal
import sys
import time
import traceback
import warnings
from dataclasses import dataclass
from itertools import batched, groupby
from queue import Full, Queue
from threading import Condition, Event, Lock, Thread
from weakref import WeakValueDictionary

import psycopg
from .db.serving import connect, ServingDSN

from . import analyzer, borders, config, credentials, crypto, daemon, delivery, e2, embedding, gateb_entry, index, lexical, restore, similarity, upgrade_custody
from . import upgrade_mark
from .client import IndexClient
from .db import migrate
from .errors import UpmsError
from .ids import new_id
from .index_jobs import APPEND, MERGE, RETRY_REASONS, table, worker_lock
from .objectstore import ObjectStore
from .process import disable_dumps, elapsed, end_with
from .protocol import ProtocolError
from .resources import WORKER_END_WINDOW, Processing


STEP_MARGIN = 15            # what a batch keeps of its 60 s to seal and publish what it has
SEAL_MARGIN = 5             # of that, the part for the publication
LONG_STEP_MARGIN = 45       # before the split of a text of more than ``LONG_TEXT_BYTES``, which cannot be divided
LONG_TEXT_BYTES = 1 << 20
ITEM_STEP = 4096            # tokens or identifiers added under one use of the index key
FENCED_EXIT = 4     # the serving session was lost (contract 0.2, M5); as upmsd's
DEADLINE_EXIT = 124 # a lease was still held at its deadline (§9.6)
REVOKED_EXIT = 125  # an attempt did not let go of its revoked leases in time (§13.2)
_END_STATUS = {b"lease_deadline": DEADLINE_EXIT, b"revoked_lease_held": REVOKED_EXIT,
               b"lease_drop_unconfirmed": 126, b"revocation_thread_stopped": 127}
_END_REASON = {status: reason for reason, status in _END_STATUS.items()}
COLLECT_SECONDS = 0.5   # for a lease that only a cycle still holds, when the other lane is collecting
RESTART_SECONDS = 1, 30     # the shortest and the longest pause before the next process
RESTART_WINDOW = WORKER_END_WINDOW        # an earlier end counts for so long
_REPORT = re.compile(rb"(?m)^(\d+\.?\d*) (%s)\n" % "|".join(Processing.WORKER_ENDS).encode())      # what ``_end`` writes


LANES = "ordinary", "sweep"
_note = None        # a pipe to the parent process, for why this one ended itself


def _say(text):
    """A line for the log, if the log takes it at once. No diagnosis may stop or end the work."""
    try:
        try:
            log = sys.stderr.fileno()
        except (OSError, ValueError):
            print(f"upms-worker: {text}", file=sys.stderr)          # not a file: a test reads it
            return
        ready = select.poll()
        ready.register(log, select.POLLOUT)
        if any(event == select.POLLOUT for _, event in ready.poll(0)):
            os.write(log, f"upms-worker: {text}\n".encode())       # shorter than a pipe takes whole
    except Exception:
        pass


def _end(reason: bytes, status=REVOKED_EXIT):
    """End this process, because its exit has to clear the leases that it cannot show to be gone. Nothing
    here can wait or fail: the parent process logs the reason, and without one it goes to standard error."""
    try:
        if _note is not None:
            status = _END_STATUS[reason]
            # The parent may look only much later. Another thread can end the process too: one write, one line.
            os.write(_note, b"%r %s\n" % (time.monotonic(), reason))
        elif status == REVOKED_EXIT and select.select([], [2], [], 0)[1]:
            os.write(2, b"upms-worker: " + reason + b"\n")
    finally:
        os._exit(status)


class Fenced(Exception):
    """This worker's serving session was lost: stop every lane and exit (M5). Its argument is true if
    the guard itself had closed the session, at the end of the work."""


class Guard:
    """The worker's serving session (contract 0.2, M4, M5): opened before any other database
    session, with the registry checked on it.

    A worker holds no host lock, so it stays on the server it was admitted on by checking this
    session after opening any other (``Worker.connect``): a session opened on a later server finds
    this one gone (a session never outlives its server). ``check`` also runs before every scheduling
    pass and every job, and once more before ``--once`` reports. A lost session is never taken
    again: ``Fenced`` from then on, and the process exits with ``FENCED_EXIT``, ending its sessions.
    ``watch`` ends the process at once, whatever its lanes are doing; ``upmsd`` clears the keys that it
    held when it sees the exit (§13.2). This session carries checks
    only: a write on it would make a deletion wait for the worker's messages (F-RP26-01). Each write is
    a transaction on the lane's session, which is checked here when it begins."""

    WATCH_SECONDS = 1.0     # PostgreSQL closing the session is seen at once; this is for a loss without a sign

    def __init__(self, conninfo, own=None):
        self._conninfo = conninfo
        self._conn = migrate.serve(conninfo, own)
        self._lock = Lock()
        self.lost = self._closing = False

    def check(self):
        with self.admit():
            pass

    @contextmanager
    def admit(self):
        with self._lock:
            if self.lost:
                raise Fenced(self._closing)
            try:
                self._conn.execute("SELECT 1")
            except psycopg.Error:
                self.lost = True
                with suppress(Exception):
                    self._conn.close()
                raise Fenced(self._closing) from None
            yield

    def watch(self):
        Thread(target=self._watch, daemon=True).start()

    def _watch(self):
        ended = select.poll()
        with suppress(psycopg.Error, OSError, ValueError):      # another thread can have found the loss already: ``check`` says so
            ended.register(self._conn.fileno(), select.POLLIN)
        while not self._closing:
            ended.poll(self.WATCH_SECONDS * 1000)
            try:
                self.check()
            except Fenced:
                if not self._closing:
                    os._exit(FENCED_EXIT)       # and no line for the log: that could wait (F-GP39-07)

    def close(self):
        with self._lock:
            self._closing = True
            self._conn.close()


def own_cluster(cfg):
    """The worker's ``own`` for ``migrate.serve``. It may read no table that names the instance."""
    return lambda conn: migrate.on_cluster(conn, cfg.pg_data)


class _LeaseWatchdog:
    """One independent deadline watcher per stage, including blocked store and SQL calls."""

    def __init__(self, clock):
        self.clock = clock
        self._condition = Condition()
        self._deadline = None
        self._closed = False
        self.unwound = True         # no failure still holds the stage's frames
        self._thread = Thread(target=self._watch, daemon=True)

    def __enter__(self):
        self._thread.start()
        return self

    def unwind(self, error):
        if error is not None:
            self.unwound = False
            _release_failure_frames(error)
            self.unwound = True

    def __exit__(self, exc_type, error, tb):
        with self._condition:
            self._check()
            self._closed = True
            self._condition.notify()
        self._thread.join()

    def limit(self, deadline):
        """Add the deadline of a request or of its reply. The earliest one stays until the stage ends."""
        with self._condition:
            self._check()
            self._deadline = deadline if self._deadline is None else min(self._deadline, deadline)
            self._check()
            self._condition.notify()

    def _check(self):
        if self._deadline is not None and self._deadline <= self.clock():
            _end(b"lease_deadline", DEADLINE_EXIT)

    def _watch(self):
        with self._condition:
            while not self._closed:
                if self._deadline is None:
                    self._condition.wait()
                    continue
                remaining = self._deadline - self.clock()
                if remaining <= 0:
                    _end(b"lease_deadline", DEADLINE_EXIT)
                    return
                self._condition.wait(min(remaining, crypto.EXPIRY_SECONDS))


def _release_failure_frames(error: BaseException) -> None:
    """Release unwound key-bearing frames, including suppressed exception contexts."""
    pending = [error]
    seen = set()
    while pending:
        failure = pending.pop()
        if id(failure) in seen:
            continue
        seen.add(id(failure))
        traceback.clear_frames(failure.__traceback__)
        failure.__traceback__ = None
        pending.extend(cause for cause in (failure.__cause__, failure.__context__) if cause is not None)
        if isinstance(failure, BaseExceptionGroup):
            pending.extend(failure.exceptions)


class Revoked(BaseException):
    """A barrier revoked this attempt's leases. No ``Exception``: the handlers that turn a failed input
    into a failed span must not carry the attempt on."""


class Attempt:
    """One index attempt as its lane and the revocation thread share it."""

    def __init__(self, client):
        self.identity = new_id()
        self.client = client
        self.revoked = self.interrupted = self.finished = False
        # No lease and no plaintext of the attempt is left. Not so before its stage has ended: the first
        # key may be in hand before anything here knows of it.
        self.dropped = Event()
        self._leases = WeakValueDictionary()    # the leases that still exist, by their number
        self._received = 0
        self.deadline = math.inf                # the earliest end of its leases
        self.watchdog = None
        self._lock = Lock()
        self._waiting = False

    def check(self):
        if self.revoked:
            raise Revoked()

    def call(self, operation, **args):
        """A request whose answer is used only if no revocation came before it. Without the serving
        session nothing is asked, a key least of all (§5.4)."""
        with self._lock:
            self.check()
            self._waiting = True
        try:
            return self.client.call(operation, **args)
        finally:
            with self._lock:
                self._waiting = False
                self.check()

    def received(self, number, lease, clock):
        """Install a lease; one that a revocation overtook on its way here is not. A late one is only counted."""
        with self._lock:
            self.check()
            self._leases[number], self._received = lease, number
            self.deadline = min(self.deadline, lease.deadline)
            self.admit(clock)

    def admit(self, clock):
        """Asked where a lease and where the staged batch is accepted, after the last wait (D4 §15)."""
        if clock() >= self.deadline:
            raise lexical.LeaseEnded("key_deadline")

    def held(self):
        """The number of the last lease received, then those that still exist. ``upmsd`` counts every
        later one as held: its reply may be on the way."""
        with self._lock:
            return [self._received, *sorted(self._leases)]

    def let_go(self):
        """Report the drop if no lease is left. With each lease goes the plaintext that it opened: both
        live in the frames of the stage, which has ended."""
        end = time.monotonic() + COLLECT_SECONDS
        while len(self._leases):
            gc.collect()                # a cycle can outlive its frames; does nothing while the other lane collects
            if time.monotonic() >= end:
                break
            time.sleep(0.005)
        if not len(self._leases):
            self.dropped.set()
        return self.dropped.is_set()

    def revoke(self):
        with self._lock:
            self.revoked = True
            if self._waiting and not self.interrupted:
                self.interrupted = True
                self.client.interrupt()


@dataclass(frozen=True, repr=False)
class _AttemptLease(lexical.Lease):
    attempt: Attempt

    def use(self, clock):
        self.attempt.check()
        return super().use(clock)


class Custody:
    """The process's answer to a barrier (D4 §13.2, Amendment 4), on a connection of its own.

    While an attempt is open it asks ``upmsd`` for revocations. A revoked attempt can neither use
    a lease nor take a late answer; once its stage has unwound, with every lease and all plaintext,
    this acknowledges the drop for that barrier epoch. An attempt that does not unwind in time ends
    the process, whose exit clears it. An attempt whose connection broke is ended here too."""

    POLL_SECONDS = 0.05
    IDLE_SECONDS = 5
    DROP_SECONDS = 1.0      # of the barrier's 2 s; the rest is for upmsd to see the exit

    def __init__(self, connect):
        self._connect = connect
        self._condition = Condition()
        self._open = {}
        self._thread = None

    def begin(self, attempt):
        with self._condition:
            self._open[attempt.identity] = attempt
            if self._thread is None:
                self._thread = Thread(target=self._watch, daemon=True)
                self._thread.start()
            self._condition.notify()

    def finish(self, attempt, ended):
        """The lane is through with the attempt; ``ended`` where upmsd confirmed that it cleared."""
        attempt.let_go()
        with self._condition:
            attempt.finished = True
            if ended:
                self._open.pop(attempt.identity, None)
            self._condition.notify()

    def _wait(self):
        with self._condition:
            self._condition.wait(self.POLL_SECONDS if self._open else self.IDLE_SECONDS)

    def _watch(self):
        try:
            while True:
                try:
                    with self._connect() as client:
                        while True:
                            self.settle(client)
                            self._wait()
                except Fenced as end:
                    if end.args == (True,):         # the work is over and the guard has closed
                        return
                    os._exit(FENCED_EXIT)           # nothing else is sure to end the process from here
                except (OSError, ProtocolError, UpmsError, ValueError, MemoryError):
                    with self._condition:   # upmsd is away, or a long batch holds the memory; the fence stays
                        self._condition.wait(0.5)
        except BaseException:
            _end(b"revocation_thread_stopped")      # nothing else in this process answers a barrier

    def settle(self, client):
        with self._condition:
            attempts = dict(self._open)
        held = {name: attempt.held() for name, attempt in attempts.items()}
        revoked = client.call("index_revoked", held=held)["attempts"]
        with self._condition:
            attempts = dict(self._open)
        for notice in revoked:
            if notice["attempt"] in attempts:
                attempts[notice["attempt"]].revoke()
        deadline = time.monotonic() + self.DROP_SECONDS
        for notice in revoked:
            # An attempt this process does not know never gave it a lease: it names its own.
            attempt = attempts.pop(notice["attempt"], None)
            # Nor can it answer for leases that upmsd cannot name, or counts fewer of than it received.
            if attempt is not None and (type(notice["leases"]) is not int or notice["leases"] < attempt.held()[0]
                                        or not attempt.dropped.wait(max(0, deadline - time.monotonic()))):
                _end(b"revoked_lease_held")
            self._dropped(client, **notice)
        for identity, attempt in attempts.items():
            if attempt.finished and attempt.dropped.is_set():
                self._dropped(client, attempt=identity)

    def _dropped(self, client, **notice):
        try:
            ended = client.call("index_dropped", **notice)["ended"]
        except UpmsError as error:
            if error.code not in ("forbidden", "revision_conflict"):
                raise
            ended = error.code == "forbidden"       # upmsd has no such attempt; else a newer barrier
        if ended:
            with self._condition:
                self._open.pop(notice["attempt"], None)


def _failure_reason(error):
    """The reason to record for a failed input. The failure has been handled: its frames, with the
    leases and text in them, end here and not at some later collection."""
    _release_failure_frames(error)
    if isinstance(error, psycopg.errors.QueryCanceled):
        raise error
    if isinstance(error, OSError):
        return "payload_io"
    reason = error.fields.get("reason") if isinstance(error, UpmsError) else None
    return reason if isinstance(reason, str) and reason in RETRY_REASONS else "index_input"


class Worker:
    def __init__(self, tenant, conninfo, store, client, *, clock=elapsed,
                 admit_staging=False, model=None, hook=None, guard=None, custody=None):
        self.tenant, self.conninfo, self.store = tenant, conninfo, store
        self.guard = guard
        self.client, self.clock = client, clock
        self.admit_staging = admit_staging
        self.hook = hook
        self.custody = custody
        self.attempt = Attempt(client)
        self.model = model or embedding.LocalModel(None)

    def connect(self) -> psycopg.Connection:
        """A database session, used only once the serving session is found alive after it opened
        (M4): on a later server the serving session is gone, and the worker is fenced."""
        dsn = ServingDSN(self.conninfo, self.guard.admit) if self.guard else self.conninfo
        conn = connect(dsn, autocommit=True)
        if self.guard is not None:
            try:
                self.guard.check()
            except BaseException:
                conn.close()
                raise
        return conn

    def _lock_scope(self, conn, scope, tier="E1") -> bool:
        lock = worker_lock(self.tenant, scope, tier)
        return conn.execute("SELECT pg_try_advisory_lock(%s)", (lock,)).fetchone()[0]

    def _lease(self, unit=None, *, prior=None):
        binding = {"unit": unit} if unit is not None else {"prior": prior} if prior is not None else {}
        watch = self.attempt.watchdog
        if watch is not None:
            # The daemon unwraps afresh for this request. Its reply can wait in transport or decoding.
            watch.limit(self.clock() + crypto.KEY_CACHE_SECONDS)
        result = self.attempt.call("index_key", **binding)
        if watch is not None:
            watch.limit(result["deadline"])
            if self.custody is not None:
                try:
                    self.client.forget(closing=False)
                except BaseException:
                    _end(b"lease_drop_unconfirmed")
        late = self.clock() >= result["deadline"]       # after that wait too. A late key is reported and never decoded
        lease = _AttemptLease(b"" if late else bytes.fromhex(result["key"]), result["deadline"], self.attempt)
        self.attempt.received(result["lease"], lease, self.clock)
        return lease

    def build(self, scope, mode, *, before_publish=None, tier="E1", lane=None, embedding_version=1,
              scheduled=False):
        """Stage an immutable batch and submit it to the committer."""
        if tier == "A" and lane is None:
            lane = "ordinary"
        with self.connect() as c:
            if not self._lock_scope(c, scope, tier):
                if lane is not None:
                    self.client.call("index_blocked", scope=scope, tier=tier, lane=lane)
                return None
            seg = None
            ended = False
            attempt = self.attempt = Attempt(self.client)
            if self.custody is not None:
                self.custody.begin(attempt)
            try:
                binding = {"attempt": attempt.identity}
                if tier != "E1":
                    binding["tier"] = tier
                if lane is not None:
                    binding["lane"] = lane
                if tier == "A":
                    binding["embedding_version"] = embedding_version
                if scheduled:
                    binding["scheduled"] = True
                seg = index.Segment(**attempt.call("index_begin", scope=scope, mode=mode, **binding))
                try:
                    result = self._stage(c, seg)
                except Exception as error:
                    late = isinstance(error, lexical.LeaseEnded)
                    # A failure of the store, the database or upmsd says nothing about the batch,
                    # and an injected fault stands for the end of this process.
                    if not late and isinstance(error, (delivery._Injected, Fenced, OSError, psycopg.Error,
                                                       ProtocolError, UpmsError)):
                        raise
                    # It does not fit in this process or in its time, or cannot be built. No span is known to
                    # be the cause: all wait for their retry, in smaller batches.
                    _say(f"index_batch_failed {type(error).__name__}")
                    result = {"failed": [[revision, number, "key_deadline" if late else "index_input"]
                                         for revision, runs in seg.span_ranges.items()
                                         for start, end in runs for number in range(start, end)]}
                if before_publish is not None:
                    before_publish(seg)
                reply = self.client.call("index_publish", **(result or {}))
                ended = True
                if reply.get("state") == "failed":
                    if mode == MERGE:
                        raise UpmsError("processing_deferred", reason="merge_input")
                    return None
                return seg
            except (OSError, ConnectionError):
                # The publication reply can be lost after commit. Leave the staged bytes intact.
                raise
            except (UpmsError, Revoked) as refused:
                # A typed refusal, or a revocation before it, means publication did not commit.
                if seg is not None:
                    self._write(c, f"DELETE FROM {table(seg.tier, 'body')} WHERE tenant_id = %s AND segment_id = %s",
                                (self.tenant, seg.identity), timeout="5s")
                if attempt.interrupted:
                    raise ConnectionError("a barrier revoked the attempt") from None
                aborted = self.client.call("index_abort")
                ended = self.custody is None or aborted["ended"]
                if isinstance(refused, Revoked):
                    raise UpmsError("revision_conflict", reason="e1_barrier") from None
                raise
            finally:
                if self.custody is not None:
                    self.custody.finish(attempt, ended)

    def run_scheduled(self, scope, mode, *, tier="E1", lane=None, embedding_version=1):
        try:
            return self.build(scope, mode, tier=tier, lane=lane, embedding_version=embedding_version,
                              scheduled=lane is not None)
        except UpmsError as error:
            if mode == MERGE and error.fields.get("reason") == "merge_input":
                return self.build(scope, MERGE, tier=tier, lane=lane, embedding_version=embedding_version,
                                  scheduled=lane is not None)
            raise

    def _stage(self, conn, segment):
        watchdog = self.attempt.watchdog = _LeaseWatchdog(self.clock)
        with watchdog:
            try:
                if segment.tier == "A":
                    parts, result = self._seal_a(conn, segment)
                else:
                    parts, result = self._seal(conn, segment)
            except BaseException as error:
                watchdog.unwind(error)
                raise
            finally:
                # The request and lease watch stays armed through reader and frame cleanup.
                gone = False
                try:
                    if self.custody is not None:
                        self.client.forget(closing=self.attempt.interrupted)
                    gone = watchdog.unwound and self.attempt.let_go()
                finally:
                    if not gone and self.custody is not None:
                        _end(b"lease_drop_unconfirmed")
                    self.attempt.watchdog = None
        blocked = result.get("failed", []) + result.get("deferred", [])
        selected = sum(hi - lo for runs in (segment.span_ranges or {}).values() for lo, hi in runs)
        if parts is not None and (not blocked or len(blocked) < selected or result.get("continuation")):
            self._insert_body(conn, segment, parts)
            if self.hook is not None:
                self.hook("index.mid_build")
        return result

    @staticmethod
    def _write(conn, statement, params, *, timeout="0", accept=lambda: None):
        """One write in a transaction of its own, which does not begin once the serving session is lost. ``accept``
        is asked before its COMMIT."""
        with conn.transaction():
            conn.execute("SELECT set_config('statement_timeout', %s, true)", (timeout,))
            conn.execute(statement, params)
            accept()

    def _insert_body(self, conn, segment, parts):
        if self.admit_staging:
            self.client.call("index_stage", bytes=sum(map(len, parts)))
        self._write(conn, f"INSERT INTO {table(segment.tier, 'body')}"
                    " (segment_id, tenant_id, scope_id, postings, summary, statistics)"
                    " VALUES (%s,%s,%s,%s,%s,%s)", (segment.identity, self.tenant, segment.scope, *parts),
                    accept=lambda: self.attempt.admit(self.clock))

    def _step(self, lease, margin):
        """The key for one more step. A batch is one attempt, which no other key renews (D4 §15): it stops while
        there is time to seal and publish what it has."""
        if lease.deadline - self.clock() < margin:
            raise lexical.LeaseEnded("key_deadline")
        return lease.use(self.clock)

    def _seal(self, conn, segment):
        # Unwind this frame before the watchdog clears any failure tracebacks.
        builder = index.Builder(segment) if segment.tier == "E1" else e2.Builder(segment)
        index_lease = self._lease()

        def step():
            return self._step(index_lease, STEP_MARGIN)

        with lexical.statement_deadline(conn, index_lease.deadline, self.clock):
            rows = lexical.spans(conn, self.tenant, segment.scope, segment.first, segment.last)
        # E2 leaves out the units the daemon excluded (tags no reader can satisfy, R8-2).
        excluded = set(self._fields(None, lambda: None)["excluded"]) if segment.tier == "E2" else set()
        full = {}
        if segment.tier == "E1":
            for unit, group in groupby(rows, key=lambda span: span.revision):
                full[unit] = tuple(group)
        rows = index.coverage(rows, (segment,))[0][segment.identity]
        failed, deferred = [], []
        for unit, group in groupby(rows, key=lambda span: span.revision):
            spans = list(group)
            if unit in excluded:
                continue
            if (builder.span_count or failed) and index_lease.deadline - self.clock() < STEP_MARGIN:
                deferred.extend(list(span.ref) for span in spans)       # it had no turn: another file took the time
                continue
            text = fields = reason = None
            try:
                step()
                unit_lease = self._lease(unit)
                text = lexical.payload(self.store, self.tenant, spans[0].payload_ref, unit_lease, self.clock)
                if segment.tier == "E2":
                    fields = self._fields(unit, lambda: unit_lease.use(self.clock))
            except Exception as error:
                reason = _failure_reason(error)
            if reason is not None:              # the failure and what its frames held are gone
                failed.extend([*span.ref, reason] for span in spans)
                text = fields = unit_lease = None
                continue
            indexed = set()
            for span in spans:
                attempt, place = type(builder)(segment), analyzer.Place()
                try:
                    while place is not None:
                        step()
                        items = (lexical.analyze_span(span, text, step, place) if segment.tier == "E1" else
                                 e2.sources([span], text, fields, step, place))
                        for batch in batched(items, ITEM_STEP):
                            step()
                            if segment.tier == "E1":
                                attempt.add(span, batch, lambda: index_lease.use(self.clock))
                            else:
                                for item in batch:
                                    attempt.add(*item, index_lease.use(self.clock))
                        place = place.next
                    unit_lease.use(self.clock)
                    index_lease.use(self.clock)
                except Exception as error:
                    failed.append([*span.ref, _failure_reason(error)])
                else:
                    for term, entries in attempt.postings.items():
                        if fields is None:
                            builder.postings[term].update(entries)
                        else:
                            builder.postings[term].extend(entries)
                    builder.span_count += 1
                    indexed.add(span.ref)
                # Also after a failure: an iterator holds the text it has not read yet.
                attempt = items = batch = None
            if segment.tier == "E1" and len(indexed) > 1:
                def check():
                    step()
                    unit_lease.use(self.clock)

                try:
                    layout = self._fields(unit, check)
                    if layout["complete"]:
                        for run in borders.runs(full[unit], layout["gaps"]):
                            if all(span.ref in indexed for span in run):
                                builder.add_borders(self.tenant, run, text, lambda: index_lease.use(self.clock), check)
                except UpmsError:
                    # The canonical postings are still usable. An absent sign cannot exclude.
                    pass
            text = fields = unit_lease = None       # with the copy ends all that came from it (D4 9.6)
        try:
            parts = builder.seal(self.tenant, lambda: self._step(index_lease, SEAL_MARGIN))
            index_lease.use(self.clock)
        finally:
            index_lease = None                    # whoever still holds a step holds no key
        return parts, {name: refs for name, refs in (("failed", failed), ("deferred", deferred)) if refs}

    def _seal_a(self, conn, segment):
        model = self.model.get()
        version = next(v for v in embedding.VERSIONS.values() if v.identity == segment.version)
        plan = self._fields(None, lambda: None)
        cap = plan["body_cap"]
        builder = similarity.Builder(self.tenant, segment, cap=cap)
        rows = lexical.spans(conn, self.tenant, segment.scope, segment.first, segment.last)
        selected = index.coverage(rows, (segment,))[0][segment.identity]
        units = {span.revision: span for span in selected}
        owned = {(span.revision, span.number) for span in selected}
        failed, deferred, skipped = [], [], set()
        continuation = None
        passages = 0
        resume = segment.scan or {}
        key = self._lease()
        if plan["carry"]:
            surviving = {span.ref for span in lexical.spans(conn, self.tenant, segment.scope, 1, segment.last)
                         if span.revision not in plan["excluded"]}
            for item in plan["carry"]:
                previous = index.Segment(**item)
                try:
                    prior_key = self._lease(prior=previous.identity)
                    parts = similarity.segment_body(conn, self.tenant, previous)
                    if parts is None:
                        raise UpmsError("payload_unavailable", reason="embedding_segment")
                    for locator, vector in similarity.vectors(self.tenant, previous, parts, prior_key, self.clock):
                        if similarity.current_rendering(previous, locator) and locator.survives(surviving):
                            builder.add(locator, vector, lambda: self._step(key, STEP_MARGIN))
                        del vector
                except Exception as error:
                    return None, {"failed": [[*span.ref, _failure_reason(error)] for span in selected
                                              if index.covers_ref(previous, span.ref)]}
                finally:
                    parts = prior_key = vector = None

        def late(margin=STEP_MARGIN):
            return key.deadline - self.clock() < margin

        for i, unit in enumerate(plan["selected"] if not plan["carry"] else ()):
            current = None
            unit_refs = [span.ref for span in selected if span.revision == unit]
            broken = {}
            try:
                record_start, record_count = len(builder.body), builder.count
                for locator, text, headings, channel, check in self._embedding_inputs(units[unit], model, version, late):
                    if late() and not passages:
                        raise lexical.LeaseEnded("key_deadline")
                    if not locator.spans:
                        del builder.body[record_start:]
                        builder.count = record_count
                        broken.update((ref, "index_input") for ref in unit_refs)
                        break
                    owner = (unit, 0 if locator.rendering is not None else locator.spans[0][0])
                    cursor = (locator.chunk, locator.window)
                    if owner not in owned or owner in broken or cursor < tuple(resume.get(f"{unit}/{owner[1]}", (0, 0))):
                        text = headings = channel = check = None
                        continue
                    if owner != current:
                        current = owner
                        start, count = len(builder.body), builder.count
                    try:
                        size = similarity.sealed_size(locator)
                        if 1 + size > cap:
                            raise UpmsError("processing_deferred", reason="embedding_segment_full")
                        if len(builder.body) + size > cap or passages >= 256 or late():
                            if builder.count > count:
                                continuation = [*owner, locator.chunk]
                                if locator.rendering is not None:
                                    continuation.append(locator.window)
                            rest = set(plan["selected"][i+1:])
                            deferred = [list(span.ref) for span in selected if span.revision in rest or
                                        (span.revision == unit and span.number >= owner[1]
                                         and span.ref not in broken)]
                            break
                        check()
                        vector = model.passage(text, channel, headings, version)
                        passages += 1
                        check()
                        builder.add(locator, vector, lambda: key.use(self.clock))
                        del vector
                    except Exception as error:
                        if (version.text_basis == "body" and isinstance(error, UpmsError)
                                and error.fields.get("reason") == "embedding_input_too_long"):
                            skipped.add((unit, locator.chunk))
                            continue
                        del builder.body[start:]
                        builder.count = count
                        broken[owner] = _failure_reason(error)
                    finally:
                        text = headings = channel = check = None
            except Exception as error:
                if current is None and (passages or failed) and isinstance(error, lexical.LeaseEnded):
                    rest = set(plan["selected"][i:])        # what is ready is published, and this one begins the next batch
                    deferred = [list(span.ref) for span in selected if span.revision in rest]
                    break
                if current is not None:
                    del builder.body[start:]
                    builder.count = count
                broken.update((ref, _failure_reason(error)) for ref in unit_refs
                              if current is None or ref[1] >= current[1])
            finally:
                text = headings = channel = check = vector = None
            failed.extend([*ref, reason] for ref, reason in sorted(broken.items()))
            if deferred:
                break
        parts = builder.seal(lambda: self._step(key, SEAL_MARGIN))
        key.use(self.clock)
        return parts, {field: value for field, value in
                       (("failed", failed), ("deferred", deferred), ("continuation", continuation),
                        ("skipped", [list(chunk) for chunk in sorted(skipped)])) if value}

    def _embedding_inputs(self, span, model, version, late):
        unit = span.revision
        unit_lease = self._lease(unit)
        fields = self._fields(unit, lambda: unit_lease.use(self.clock))
        original = fields["revision"]
        source_lease = unit_lease if original == unit else self._lease(original)

        def check():
            unit_lease.use(self.clock)
            source_lease.use(self.clock)

        raw = lexical.payload(self.store, self.tenant, fields["payload"], source_lease, self.clock)
        channel = fields.get("channel")
        check()
        # Known only now: how long the text is, and what the waits for it left. A very long one can take 39 s to split.
        if late(LONG_STEP_MARGIN if len(raw) > LONG_TEXT_BYTES else STEP_MARGIN):
            raise lexical.LeaseEnded("key_deadline")
        for locator, text, headings in similarity.vector_inputs(
                model, raw, original, fields["spans"], channel, version,
                checkpoint=span.checkpoint,
                rendering=span.revision if span.original_revision is not None else None,
                rendering_span=span.original_span, edits=fields["edits"]):
            check()
            yield locator, text, headings, channel, check
            check()

    def _fields(self, unit, check):
        encoded = bytearray()
        offset = 0
        while offset is not None:
            check()
            binding = {"unit": unit} if unit is not None else {}
            page = self.attempt.call("index_fields", offset=offset, **binding)
            check()
            encoded.extend(bytes.fromhex(page["chunk"]))
            offset = page["next_offset"]
        del page
        if self.custody is not None:
            self.client.forget(closing=False)   # the last answer's text leaves the reader's buffer
        check()
        return json.loads(encoded)


def _wrong_build(error):
    """The daemon runs another build: only a new process can serve it. Other refusals can pass."""
    return isinstance(error, UpmsError) and error.fields.get("reason") == "worker_build_mismatch"


def _serve_lane(cfg, lane, stop=None, model=None, hook=None, guard=None, custody=None, ends=(), since=None):
    store = None
    try:
        with gateb_entry.admit(cfg):
            places = credentials.CredentialPlaces(cfg.owner_dir, cfg.service_dir)
            store = ObjectStore(cfg.objects)
        while True:
            success, worked = True, False
            try:
                with gateb_entry.admit(cfg):
                    with IndexClient(cfg.socket, places, guard) as client:
                        worker = Worker(cfg.tenant, cfg.worker_conninfo(), store, client,
                                        admit_staging=True, model=model, hook=hook, guard=guard,
                                        custody=custody)
                        # The time of which this process and its parent know every end.
                        told = {} if since is None else {"since": since, "until": (until := time.monotonic()), "ends": [
                            end for end in ends if since <= end[0] > until - RESTART_WINDOW]}
                        response = client.call("index_schedule", lane=lane, **told)
                        for job in response["work"]:
                            try:
                                with gateb_entry.admit(cfg):
                                    if guard is not None:
                                        guard.check()
                                    if worker.run_scheduled(**job, lane=lane) is not None:
                                        worked = True
                            except UpmsError as error:
                                if error.fields.get("reason") != "index_not_due":
                                    _say(f"index_job_refused {error.code}")
                                    success = False
            except (OSError, psycopg.Error, UpmsError) as error:
                if _wrong_build(error):
                    raise
                _say(f"connection_unavailable {type(error).__name__}")
                success = False
            if stop is None or stop.is_set():
                return success
            if lane == "sweep" and success and worked:
                continue
            if stop.wait(Processing.RETRY_SECONDS):
                return success
    except Exception as error:
        if _wrong_build(error):
            raise
        _say(f"stopped {type(error).__name__}")
        if stop is not None:
            stop.set()
        return False
    finally:
        if store is not None:
            store.close()


def _lasting(serve, lanes=LANES):
    """Run ``serve(lane, ends, since)`` in a process of its own for each lane, and in a new one after each that
    ended itself over its leases (F-M-01). The process that holds the leases is the one whose exit clears a
    barrier's row (§13.2). A lane for each, so that its end stops and says nothing of the other.
    The first process after an end over a revocation follows at once. Each earlier end of the lane within
    ``RESTART_WINDOW`` makes the pause longer, whatever was completed in between. ``ends`` are those ends
    and ``since`` is from when on their times are known, for ``upmsd``'s status. A child dies with this process, whatever ends it, and this process with the
    first child that ends in another way."""
    global _note
    parent, first, longest = os.getpid(), *RESTART_SECONDS
    ends, due, running = {lane: [] for lane in lanes}, dict.fromkeys(lanes, 0.0), {}
    exits, since = select.poll(), dict.fromkeys(lanes, time.monotonic())
    lines = Queue(maxsize=32)

    def write_lines():
        while True:
            _say(lines.get())

    Thread(target=write_lines, daemon=True).start()
    try:
        while True:
            for lane in [lane for lane, at in due.items() if at <= time.monotonic()]:
                del due[lane]
                began, (told, note) = time.monotonic(), os.pipe()       # it ends with the child, and brings the child's reason
                with warnings.catch_warnings():
                    # The writer thread is parent-only and the child never uses its queue.
                    # The fork diagnostic itself must not write to the log on this path.
                    warnings.filterwarnings("ignore", r"This process .* is multi-threaded, use of fork", DeprecationWarning)
                    child = os.fork()
                if child == 0:
                    status = 1
                    try:
                        end_with(parent)
                        _note = note
                        status = serve(lane, ends[lane], since[lane])
                    finally:
                        os._exit(status)
                os.close(note)
                running[told] = child, lane, began
                exits.register(told, select.POLLIN)
            for told, _ in exits.poll(max(0, min(due.values()) - time.monotonic()) * 1000 + 1 if due else None):
                child, lane, began = running.pop(told)
                exits.unregister(told)
                # Two threads can each have written before one of them ended the child: the line of that end counts.
                status = os.waitstatus_to_exitcode(os.waitpid(child, 0)[1])
                reason = _END_REASON.get(status)
                reports = [line for line in _REPORT.finditer(os.read(told, 4096)) if line[2] == reason]
                os.close(told)
                if reason is None:
                    return status if status >= 0 else 128 - status
                now = time.monotonic()
                at = float(reports[0][1]) if len(reports) == 1 else -1
                reason = reason.decode()
                if not began <= at <= now:      # it left no time that can be true: nothing counts before now
                    since[lane] = at = now
                ends[lane] = [end for end in ends[lane] if now - end[0] < RESTART_WINDOW]
                pause = min(first * 2 ** (len(ends[lane]) - 1), longest) if ends[lane] else 0
                if status == DEADLINE_EXIT:
                    pause = max(pause, first)
                ends[lane].append((at, reason, new_id()))
                due[lane] = now + pause
                try:
                    lines.put_nowait(f"restarting lane={lane} exit={status} reason={reason} pause={pause}")
                except Full:
                    pass
    except KeyboardInterrupt:
        return 0
    finally:
        for child, *_ in running.values():
            os.kill(child, signal.SIGKILL)
            os.waitpid(child, 0)


def main(argv: list[str] | None = None) -> int:
    from .terminal import ArgumentParser

    parser = ArgumentParser(prog="upms-worker")
    parser.add_argument("--config", required=True)
    parser.add_argument("--once", action="store_true", help="run one scheduling pass")
    args = parser.parse_args(argv)
    try:
        disable_dumps()
    except (OSError, RuntimeError, ValueError, AttributeError):
        _say("crash_dump_protection_unavailable")
        return 2
    return _run(args) if args.once else _lasting(lambda *lane: _run(args, *lane))


def _run(args, lane=None, ends=(), since=None) -> int:
    """One pass of both lanes, or one lane until the process ends."""
    try:
        cfg = config.load(args.config)
        model = embedding.LocalModel(cfg.embedding_model_dir)
        hook = None
        if armed := os.environ.get("UPMS_TEST_FAILPOINTS"):
            from .delivery import Failpoints

            hook = Failpoints.parse(armed, log=lambda name: print(f"upms-worker: failpoint {name}",
                                                                file=sys.stderr, flush=True)).hit
        try:
            with gateb_entry.admit(cfg, gateb_entry.Transaction.LAUNCH):
                upgrade_custody.require_absent(cfg)
                restore.require_no_source_stage(cfg.data_dir)
                upgrade_mark.require_none(cfg)
                launch = daemon.read_launch_record(cfg)
                if launch is not None and (type(launch.get("version")) is not int or launch["version"] != 1
                                           or "attempt" in launch):
                    raise UpmsError("schema_unsupported", reason="maintenance")
                guard = Guard(cfg.worker_conninfo(), own_cluster(cfg))     # before any other database session
        except UpmsError as error:
            _say(f"startup_refused code={error.code} reason={error.fields.get('reason')}")
            return 3
        guard.watch()
        custody = Custody(lambda: IndexClient(cfg.socket, credentials.CredentialPlaces(cfg.owner_dir, cfg.service_dir), guard))
        try:
            if lane is None:
                # The ordinary lane leaves the oldest entry for the sweep.
                results = [_serve_lane(cfg, lane, model=model, hook=hook, guard=guard, custody=custody)
                           for lane in LANES]
                try:
                    guard.check()                      # once more before reporting (M5)
                except Fenced:
                    return FENCED_EXIT
                return int(not all(results))
            _serve_lane(cfg, lane, Event(), model, hook, guard, custody, ends, since)
            return FENCED_EXIT if guard.lost else 1
        finally:
            if guard.lost:
                _say("fenced")
            guard.close()
    except KeyboardInterrupt:
        return 0
    except UpmsError as error:
        _say(f"startup_refused code={error.code} reason={error.fields.get('reason')}")
        return 3 if error.code == "schema_unsupported" else 1
    except Exception as exc:
        _say(f"stopped {type(exc).__name__}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
