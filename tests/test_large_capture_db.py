"""Large texts with the language identifier bound (D4 0.86 §§8.2, 8.3, 14.6, 16; F-CT2-02).

The instance has the product's own disk monitor on its real data directory, and no fixed sample. The
connection handlers run in this process as they do in ``upmsd``, so that what holds the interpreter lock in
one of them holds up the others. ``Processes`` does the same over the socket, with the real programs.

``UPMS_LARGE_TEXT_BYTES`` is the largest text: 1 MiB from day to day, 10 MiB (10485760) for the full case."""
import base64
from contextlib import contextmanager, nullcontext
from contextvars import ContextVar
import gc
import json
import os
from itertools import accumulate, product
from pathlib import Path
from random import Random
import shutil
import signal
import subprocess
import sys
import tempfile
from threading import Event, Thread, Timer, current_thread
import time
from time import monotonic
from types import FrameType, SimpleNamespace
import unittest
from unittest.mock import patch
from weakref import ref

from cryptography.exceptions import InvalidTag
import psycopg

from upms import (capture, config, crypto, deferred_language, e2, index_jobs, lang, language_worker, lexical, lifecycle, reads,
                  objectstore, opening, refsize, rendering, sessions)
from upms.client import Client
from upms.committer import Txn, request_ref
from upms.credentials import CredentialPlaces
from upms.errors import UpmsError
from upms.ids import new_id
from upms.logged import Prepared
from upms.objectstore import ObjectUnavailable
from upms.resources import DISK_MAX_AGE, Processing

from . import sizing, test_increment16c6b_db
from .fixture_host import isolated_entry
from .test_allocation_growth_db import Allocated
from .test_daemon import PG_BIN, UNIX
from .test_language_worker import WORDS, json_lines, prose, soon, workers
from .test_restore import RestoreCase
from .test_session_capture import NONE, fields

KIB, MIB = 1 << 10, 1 << 20
LARGE = language_worker.LARGE + 1       # a capture that takes a turn of the identifier
WAITER = ContextVar("waiter", default=None)     # a removal works in a thread of its own, with the context of its call
PING = 1.0                      # seconds between two answers; a held lock stopped a walk of 4 ms for 4.5 s


def largest():
    return sizing.size("UPMS_LARGE_TEXT_BYTES", MIB, 10 * MIB)


def exactly(size, seed=5, make=prose):
    """English prose, or JSON without a sentence end, of ``size`` bytes."""
    return make(Random(seed), size)[:size - 1] + "\n"


def request(text):
    """The arguments of a direct capture: inline up to the limit of D4 §8.2, a declared file above it."""
    raw = text.encode()
    if len(raw) <= capture.MAX_INLINE_BYTES:
        return {"text": text}
    return {"file_bytes": base64.b64encode(raw).decode(), "file_type": "text"}


class Beside:
    """Runs ``act`` in a thread, and meanwhile asks ``ping`` and the disk status without pause."""

    def __init__(self, act, ping, status):
        self.answer, self.error, self.pings, self.states = None, None, [], []

        def run():
            try:
                self.answer = act()
            except BaseException as error:
                self.error = error

        thread = Thread(target=run)
        started = asked = time.monotonic()
        thread.start()
        while thread.is_alive():
            ping()
            # From one answer to the next: a held interpreter lock also stops the asking.
            answered = time.monotonic()
            self.pings.append(answered - asked)
            self.states.append(status())
            thread.join(0.02)
            asked = answered
        self.seconds = time.monotonic() - started
        if self.error is not None:
            raise self.error


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class LargeCaptures(Allocated):
    allocation = 6 << 30

    def store_text(self, text, conn=None, **more):
        return self.call(conn or self.connection("cli"), "capture_direct",
                         **{"request_id": new_id(), **request(text), **more})

    def rows(self, table):
        return self.sql(f"SELECT count(*) FROM canonical.{table}")[0][0]

    def test_texts_up_to_the_limit_commit_while_others_are_served(self):
        for size, make in product(dict.fromkeys((64 * KIB, MIB, largest())), (prose, json_lines)):
            with self.subTest(size=size, make=make.__name__):
                text, other, watcher = exactly(size, make=make), self.connection("cli"), self.connection("cli")
                run = Beside(lambda: self.store_text(text), lambda: self.ok(other, "ping"),
                             lambda: self.ok(watcher, "status")["disk"]["state"])
                self.assertIsNone(self.refusal(run.answer), run.answer)
                revision = run.answer["result"]["result"]["revision_id"]
                self.assertLess(max(run.pings), PING)
                self.assertEqual(set(run.states), {"available"})
                print(f"\n{size} bytes of {make.__name__}: committed after {run.seconds:.1f} s, longest wait for a ping {max(run.pings):.3f} s",
                      flush=True)
                # The spans cover the text, and the identifier's output is recorded as completed (§8.3).
                spans = self.sql("SELECT byte_start, byte_end, language FROM canonical.span WHERE revision_id = %s"
                                 " ORDER BY byte_start", (revision,))
                self.assertEqual([0, *(end for _, end, _ in spans)], [*(start for start, _, _ in spans), size])
                self.assertIn("en", {language for _, _, language in spans})
                self.assertEqual(self.sql("SELECT outcome FROM canonical.processing WHERE output_ref = %s"
                                          " AND processing_kind = 'language_tags'", (revision,)), [("completed",)])
                self.assertEqual(workers(), [])

    def test_the_stored_spans_are_those_of_the_identifier(self):
        """§8.3: every span with its tag and confidence, also one without a confidence (F-P1-02)."""
        text, tagged, identify = "42 !? " + prose(Random(9), 64 * KIB, tuple(WORDS)) + "恢复日志", [], lang.tag
        with patch.object(lang, "tag", lambda *args, **more: tagged.extend(identify(*args, **more)) or tagged):
            answer = self.store_text("\u0301 7. " + text)
        stored = self.sql("SELECT span_no, byte_start, byte_end, source_class, language, script, language_confidence::float,"
                          " language_deferred, notation, origin_ref FROM canonical.span WHERE revision_id = %s ORDER BY span_no",
                          (answer["result"]["result"]["revision_id"],))
        self.assertEqual(stored, [(no, s.byte_start, s.byte_end, "R", s.language, s.script,
                                   None if s.confidence is None else round(s.confidence, 3), None, None, None)
                                  for no, s in enumerate(tagged)])
        self.assertGreater(len(stored), 200)
        refused = None
        try:                                                    # never a value under another column's name
            self.inst.committer.internal(lambda txn: txn.insert_all("span", [{"byte_start": 1}, {"byte_end": 2}]))
        except Exception as error:
            refused = type(error)
        self.assertIs(refused, ValueError)
        revision = answer["result"]["result"]["revision_id"]
        before = self.rows("span")

        # All preceding rows are valid. Only the final row overlaps.
        def overlap(txn):
            txn.insert_all("span", [
                {"revision_id": revision, "span_no": 1000000 + no, "byte_start": a, "byte_end": a + 1,
                 "source_class": "R", "language": "und"}
                for no, a in enumerate([*range(1000000, 1001025), 1000000])])

        with self.assertRaises(psycopg.errors.ExclusionViolation):
            self.inst.committer.internal(overlap)
        self.assertEqual(self.rows("span"), before)

    def test_the_identification_outlasts_the_age_of_a_disk_sample(self):
        """The control for the case above: the work there is long enough to have outlived a sample."""
        before = os.times().children_user
        self.assertIsNone(self.refusal(self.store_text(exactly(MIB, seed=6))))
        self.assertGreater(os.times().children_user - before, 3 * DISK_MAX_AGE)

    def test_p15_concurrent_replay_under_saturation(self):
        text, rid = exactly(70 * KIB), new_id()
        count, manifests = self.rows("event"), self.rows("input_manifest")
        first, second = self.connection(), self.connection()
        admitted, resume, replies = Event(), Event(), []
        identify = lang.tag

        def hold(value, **options):
            admitted.set()
            if not resume.wait(15):
                raise AssertionError("retry waited for an admitted turn")
            return identify(value, **options)

        def save():
            replies.append(self.store_text(text, conn=first, request_id=rid))

        with language_worker.admission(len(text)), patch.object(lang, "tag", hold):
            writer = Thread(target=save)
            writer.start()
            try:
                self.assertTrue(admitted.wait(10))
                refusal = self.store_text(text, conn=second, request_id=rid)
                self.assertEqual(self.refusal(refusal), ("payload_unavailable", "worker_saturated"))
                self.assertFalse(replies)
                self.assertEqual(self.rows("input_manifest"), manifests + 1)
            finally:
                resume.set()
                writer.join()
        self.assertEqual(len(replies), 1)
        self.assertIsNone(self.refusal(replies[0]))
        replay = self.store_text(text, request_id=rid)["result"]
        self.assertTrue(replay["replayed"])
        self.assertEqual(self.rows("event"), count + 1)
        self.assertEqual(self.sql("SELECT versions->>'rule' FROM canonical.input_manifest"
                                  " WHERE processor_identity=%s ORDER BY commit_position DESC LIMIT 1",
                                  (lang.binding()["version"],)), [(lang.binding()["version"],)])

    def test_a_lost_identifier_refuses_the_capture_and_the_retry_commits_once(self):
        """W-37 (Amendment 9, A2): three captures, each with an identity of its own."""
        busy, late, killed = ({"text": text, "request_id": new_id()} for text in (
            exactly(70 * KIB, seed=9), exactly(MIB, seed=8), exactly(MIB, seed=7)))

        def recorded():
            """Every manifest with its inputs and what it covers, and every attempt, in the order of the commits, with
            its manifest and outcome."""
            return [dict(self.sql(query)) for query in (
                "SELECT manifest_id, jsonb_build_array(input_revisions, input_coverage) FROM canonical.input_manifest",
                "SELECT revision_id, ARRAY[input_manifest_ref, processing_kind, outcome, output_ref]"
                " FROM canonical.processing ORDER BY commit_position")]

        @contextmanager
        def supplied():
            """The identity of the next revision, chosen here: a capture of this thread allocates it first."""
            here, chosen = current_thread(), [new_id()]
            revision = chosen[0]
            with patch.object(capture, "new_id", lambda: chosen.pop() if chosen and current_thread() is here
                              else new_id()):
                yield revision
            self.assertEqual(chosen, [])

        def refused(asked, reason, attempts):
            """No event and no stored result; ``attempts`` failed ones are recorded, for this capture's own input."""
            tables = "event", "idempotency", "result_record"
            before, (manifests, processed) = [self.rows(table) for table in tables], recorded()
            with supplied() as revision:
                answer = self.store_text(**asked)
            self.assertEqual(self.refusal(answer), ("payload_unavailable", reason))
            self.assertEqual([self.rows(table) - count for table, count in zip(tables, before)], [0, 0, 0])
            manifest, attempt = ({key: value for key, value in after.items() if key not in known}
                                 for after, known in zip(recorded(), (manifests, processed)))
            # One input, and in it the revision with its own size.
            size = len(asked["text"].encode())
            self.assertEqual(list(manifest.values()), [[[{"revision_id": revision, "source_classes": ["R"],
                                                          "payload_bytes": size}], {"bytes": size}]] * attempts)
            # Its start and then its failure, and no other row (§5.2: the start is recorded before the text is given).
            self.assertEqual(list(attempt.values()), [[ref, "language_tags", outcome, None] for ref in manifest
                                                      for outcome in ("uncertain", "failed")])

        # The control: the identity supplied is the one that a capture gives to its revision.
        with supplied() as revision:
            saved = self.store_text(exactly(70 * KIB, seed=10))
        self.assertIsNone(self.refusal(saved))
        self.assertEqual(saved["result"]["result"]["revision_id"], revision)
        events = self.rows("event")
        for asked, sent, limits, reason in (
                (killed, signal.SIGKILL, {}, "language_identifier_failed"),
                (late, signal.SIGSTOP, {"SECONDS": 2, "SECONDS_PER_MIB": 0}, "language_identifier_timeout")):
            with self.subTest(reason=reason):
                disturbing = Thread(target=lambda: os.kill(soon(self, workers, "no process")[0], sent))
                disturbing.start()
                backstop = Timer(60, lambda: [os.kill(pid, signal.SIGKILL) for pid in workers()])
                backstop.start()
                self.addCleanup(backstop.cancel)
                with patch.multiple(language_worker, **{"SECONDS": 60, **limits}):
                    refused(asked, reason, 1)                   # the admission stands (§5.2)
                disturbing.join()
                backstop.cancel()
        with self.subTest(reason="worker_saturated"):
            with language_worker.admission(LARGE), language_worker.admission(LARGE):
                refused(busy, "worker_saturated", 0)            # nothing was started
        for asked in (busy, late, killed):
            first = self.store_text(**asked)
            self.assertIsNone(self.refusal(first))
            again = self.store_text(**asked)["result"]
            self.assertEqual((again["result"]["revision_id"], again["replayed"]),
                             (first["result"]["result"]["revision_id"], True))
        self.assertEqual(self.rows("event"), events + 3)


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
class BarrierArrival(Allocated):
    """A dedicated cluster: repeated rollbacks create many dead span index entries."""
    allocation = LargeCaptures.allocation
    store_text = LargeCaptures.store_text

    def test_p15_barrier_from_arrival(self):
        self.barrier_run(largest())

    def test_p15_barriers_continue_until_capture_finishes(self):
        self.barrier_run(512 * KIB, sustained=True)

    def test_p15_deletion_and_restriction_from_arrival(self):
        self.barrier_run(largest(), all_kinds=True)

    def barrier_run(self, size, sustained=False, all_kinds=False):
        targets = [self.store_text(f"The log survives the crash {i}.")["result"]["result"]["revision_id"]
                   for i in range(10 if sustained else 3)]
        # P1 reported the size and row count but supplied no seed. Alternate scripts.
        count = size * 182909 // (10 * MIB)
        extra = size - 57 * count
        text = "".join(("the recovery log " * 3 + "log. " if i % 2 == 0 else "журнал " * 4 + "я. ")
                       + ("  " if i < extra else " ") for i in range(count))
        self.assertEqual(len(text.encode()), size)
        entered, complete = Event(), Event()
        original = Txn.insert_all
        answers = []

        starts, waited = [], []

        def bulk(txn, table, rows, **options):
            if table == "span" and len(rows) > 1000:
                print("span rows", len(rows), flush=True)
                starts.append(len(rows))
                entered.set()
            return original(txn, table, rows, **options)

        def write():
            try:
                answers.append(self.store_text(text))
            finally:
                complete.set()

        owner = self.connection("cli")
        if all_kinds:
            preview = self.send(owner, "delete_preview", request_id=new_id(), targets=[targets[2]])
            token = json.loads(preview["result"])["confirmation_token"]
        with patch.object(Txn, "insert_all", bulk):
            thread = Thread(target=write)
            thread.start()
            try:
                self.assertTrue(entered.wait(700), answers)
                first = time.monotonic()
                for index, target in enumerate(targets):
                    if sustained and complete.wait(max(0, first + index - time.monotonic())):
                        break
                    if all_kinds and index == 1:
                        operation, options = "add_restriction_tag", {"target": target, "tag": "restricted"}
                    elif all_kinds and index == 2:
                        operation, options = "delete_confirm", {"confirmation_token": token}
                    else:
                        operation, options = "correct", {"target_revision": target,
                                                         "language_tag": {"span": 0, "tag": "zh-Hans"}}
                    began = time.monotonic()
                    reply = self.call(owner, operation, request_id=new_id(), **options)
                    elapsed = time.monotonic() - began
                    print(operation, "seconds", elapsed, flush=True)
                    waited.append(elapsed)
                    self.assertIn("result", reply, reply)
                    if operation == "add_restriction_tag":
                        self.assertEqual(reply["result"]["outcome"], "committed")
                        self.assertEqual(self.sql("SELECT restriction_tags FROM canonical.record WHERE revision_id=%s",
                                                  (target,)), [(["restricted"],)])
                    else:
                        receipt = self.envelope(reply["result"])
                        self.assertIsNone(receipt["error"], reply)
                        if operation == "correct":
                            self.assertEqual(self.sql("SELECT language FROM canonical.span WHERE revision_id=%s",
                                                      (target,)), [("zh-Hans",)])
                        else:
                            self.assertEqual(receipt["result"]["status"], "serving_blocked")
                    if not sustained:
                        time.sleep(0.25)
                if sustained:
                    self.assertTrue(complete.wait(max(0, first + len(targets) - time.monotonic())),
                                    "the writer needed the stream to stop")
                    print("sustained commit seconds", time.monotonic() - first, flush=True)
            finally:
                thread.join()
        self.assertEqual(len(answers), 1)
        self.assertIsNone(self.refusal(answers[0]))
        self.assertEqual(answers[0]["result"]["result"]["spans"], count)
        # The capture began again, whatever the speed of this host (F-RP15-04).
        self.assertGreater(len(starts), 1, "the capture did not give way")
        self.assertLess(max(waited), 2)

    def saves_and_removals(self, texts):
        """W-55's saves and two removals, all of them started and none finished. A save is a text, or a write of
        coordination with its arguments."""
        run = SimpleNamespace(threads=[], answers={}, requests={})
        tokens = []
        targets = [self.store_text(text)["result"]["result"]["revision_id"]
                   for text in ("To be removed, 0.", "To be removed, 1.", "This one stays.")]
        for target in targets[:2]:
            preview = self.send(self.connection("cli"), "delete_preview", request_id=new_id(), targets=[target])
            tokens.append(json.loads(preview["result"])["confirmation_token"])

        def start(name, act):
            def body():
                WAITER.set(name)
                run.answers[name] = act()
            thread = Thread(target=body, name=name)
            run.threads.append(thread)
            thread.start()

        def save(text, conn):
            if isinstance(text, str):
                return self.store_text(text, conn=conn)
            operation, options = text
            request = run.requests[current_thread().name] = new_id()
            return self.call(conn, operation, request_id=request, **options)

        run.save = lambda number: start(f"save {number}", lambda conn=self.connection("cli"): save(texts[number], conn))
        run.remove = lambda: [start(f"removal {number}", lambda conn=self.connection("cli"), token=token: self.call(
            conn, "delete_confirm", request_id=new_id(), confirmation_token=token)) for number, token in enumerate(tokens)]
        return run

    def removals_came_first(self, run, saves):
        for thread in run.threads:
            thread.join(120)
            self.assertFalse(thread.is_alive(), thread.name)
        removed, saved = [], []
        for name, answer in run.answers.items():
            if name.startswith("save"):
                if name in run.requests:                    # a write of coordination; an offer has no record
                    saved += self.sql("SELECT commit_position FROM canonical.idempotency WHERE request_ref = %s", (
                        request_ref(self.inst.committer.request_key, self.tenant, self.ids["owner"], run.requests[name]),))
                    continue
                self.assertIsNone(self.refusal(answer), name)
                saved += self.sql("SELECT commit_position FROM canonical.record WHERE revision_id = %s",
                                  (answer["result"]["result"]["revision_id"],))
            else:
                result = self.envelope(answer["result"])
                self.assertIsNone(result["error"], name)
                result = result["result"]
                self.assertEqual(result["status"], "serving_blocked")
                removed += self.sql("SELECT commit_position FROM canonical.deletion WHERE deletion_id = %s",
                                    (result["deletion_id"],))
        self.assertEqual((len(removed), len(saved)), (2, saves))
        self.assertLess(max(removed), min(saved), "a save went before a removal that waited")
        for name in run.requests:                           # an answer to one that went before may be revoked
            self.assertIsNone(self.envelope(run.answers[name]["result"])["error"], name)
        return max(removed)[0]

    @contextmanager
    def later(self):
        """The product's clock, which the test can set forward. The free space is measured again after that."""
        real, ahead = time.monotonic, [0]

        def forward(seconds):
            ahead[0] += seconds
            self.inst.committer.disk.refresh()

        with patch.object(time, "monotonic", lambda: real() + ahead[0]):
            yield forward

    def behind_a_lock(self, texts):
        committer, waiting = self.inst.committer, set()
        turns, waiting_for_turn = committer.opening_turn, set()
        lock, commit, taken, ready = committer._commit_lock, committer.commit, Event(), []
        wait_for_turn = turns.changed.wait_for

        class Watched:
            """The commit lock, with the names of the calls that wait for it."""
            def acquire(self, *args, **options):
                waiting.add(WAITER.get())
                try:
                    return lock.acquire(*args, **options)
                finally:
                    waiting.discard(WAITER.get())

            def release(self):
                lock.release()

            def __enter__(self):
                return self.acquire()

            def __exit__(self, *_):
                self.release()

        def at_its_commit(*args, **options):
            if current_thread().name.startswith("save") and options.get("operation") in (
                    "record_coordination", "close_coordination"):
                ready.append(None)
                self.assertTrue(taken.wait(60))
            return commit(*args, **options)

        @contextmanager
        def at_capture_turn(kind):
            if kind == "capture" and current_thread().name.startswith("save"):
                ready.append(None)
                self.assertTrue(taken.wait(60))
            with turns(kind):
                yield

        def watch_turn(predicate):
            name = WAITER.get()
            waiting_for_turn.add(name)
            try:
                return wait_for_turn(predicate)
            finally:
                waiting_for_turn.discard(name)

        run = self.saves_and_removals(texts)
        self.addCleanup(taken.set)
        with self.later() as forward, patch.object(committer, "_commit_lock", Watched()), \
                patch.object(committer, "commit", at_its_commit), \
                patch.object(committer, "opening_turn", at_capture_turn), \
                patch.object(turns.changed, "wait_for", watch_turn):
            for number in range(len(texts)):
                run.save(number)
            soon(self, lambda: len(ready) == len(texts), "a save did not reach its commit")
            with lock:
                taken.set()
                expected = {f"save {n}" for n in range(len(texts))}
                soon(self, lambda: expected <= waiting | waiting_for_turn, "a save does not wait")
                forward(61)
                run.remove()
                # One of them has the turn of the log and waits for the commit lock, the other waits for that turn.
                soon(self, lambda: committer._waiting_barriers == 2 and waiting & {"removal 0", "removal 1"},
                     "the removals do not wait")
            return self.removals_came_first(run, len(texts))

    def test_p36_removals_go_before_saves_that_waited_over_a_minute_behind_a_lock(self):
        """W-55 (D4 §16; Amendment 10, default g), saves of more than 1,024 spans."""
        self.behind_a_lock([self.spans_text(1100)] * 3)

    def test_p36_removals_go_before_short_saves_that_waited_over_a_minute_behind_a_lock(self):
        """W-55 for saves of one span: its text names no size."""
        self.behind_a_lock([f"A short save, {number}." for number in range(3)])

    def test_p36r_removals_go_before_a_record_and_a_close_that_waited_over_a_minute_behind_a_lock(self):
        """W-55 for the writes of D4 §12.1: a coordination record, a close, a new key offer, and a note beside them."""
        owner, closed = self.connection("cli"), self.create(self.connection("cli"))["revision_id"]
        args, offer = self.offer(owner)
        last_removal = self.behind_a_lock([
            ("record_coordination", {**args, "key_offer_ref": offer["offer_id"],
                                     "key_choice": {"new": {"label": args["key"], "language": "en"}}}),
            ("close_coordination", {"revision": closed, "to_status": "fulfilled", "declarations": NONE}),
            ("record_coordination", {**args, "key": "test " + new_id()}),   # offered now, among the others
            "A note beside them."])
        self.assertEqual(self.sql("SELECT status FROM canonical.coordination WHERE revision_id = %s", (closed,)),
                         [("fulfilled",)])
        self.assertCountEqual(self.sql(
            "SELECT operation, outcome FROM canonical.idempotency WHERE tenant_id = %s AND commit_position > %s"
            " AND operation IN ('capture_direct', 'close_coordination', 'record_coordination')",
            (self.tenant, last_removal)),
            [("capture_direct", "committed"), ("close_coordination", "committed"),
             ("record_coordination", "committed"), ("record_coordination", "committed")])
        self.assertCountEqual(self.sql(
            "SELECT event_kind FROM canonical.outbox WHERE tenant_id = %s AND commit_position > %s"
            " AND event_kind IN ('event_committed', 'coordination_closed', 'coordination_recorded')",
            (self.tenant, last_removal)),
            [("event_committed",), ("coordination_closed",), ("coordination_recorded",)])

    def test_p36_removals_go_before_a_save_that_gave_way_for_about_a_minute(self):
        """W-55: the save has given way for 59 s, or for 61 s, and is about to write again when two removals arrive."""
        committer = self.inst.committer
        wait, insert = committer.wait_for_barriers, Txn.insert_all
        for seconds in (59, 61):
            with self.subTest(seconds=seconds):
                run, given, back = self.saves_and_removals([self.spans_text(1100)]), [], []

                def gives_way():
                    given.append(None)
                    wait()

                def second_try(txn, table, rows, **options):
                    if table == "span" and given and not back:
                        back.append(None)
                        run.remove()
                        soon(self, lambda: committer._waiting_barriers == 2, "a removal does not wait")
                    return insert(txn, table, rows, **options)

                with self.later() as forward, patch.object(committer, "wait_for_barriers", gives_way), \
                        patch.object(Txn, "insert_all", second_try):
                    with committer.barrier_request():       # another barrier, for which the save gives way
                        run.save(0)
                        soon(self, lambda: given, "the save did not give way")
                        forward(seconds)
                    soon(self, lambda: back, "the save did not try again")
                    self.removals_came_first(run, 1)

    @staticmethod
    def spans_text(count):
        """``count`` spans of alternate scripts, in 57 bytes each."""
        return "".join("the recovery log " * 3 + "log.  " if i % 2 == 0 else "журнал " * 4 + "я.  " for i in range(count))

    def many_spans(self, count):
        """A stored text of ``count`` spans and its bytes. Only the identifier's work is left out."""
        text = "".join("The log. " if no % 2 == 0 else "Журнал. " for no in range(count))
        ends = list(accumulate(len(("The log. " if no % 2 == 0 else "Журнал. ").encode()) for no in range(count)))
        spans = [lang.TaggedSpan(start, end, *(("en", "Latn") if no % 2 == 0 else ("ru", "Cyrl")), 0.9)
                 for no, (start, end) in enumerate(zip([0, *ends], ends))]
        with patch.object(lang, "tag", lambda *_, **__: spans):
            answer = self.store_text(text)
        self.assertEqual(answer["result"]["result"]["spans"], count, answer)
        return answer["result"]["result"]["revision_id"], text.encode(), spans

    def test_p17_redaction_of_many_spans_and_a_barrier_beside_it(self):
        """D4 §§12.5, 13.2: both are acknowledged within 2 s, and the redaction never gives way to itself."""
        small = self.store_text("The log survives the crash.")["result"]["result"]["revision_id"]
        target, raw, spans = self.many_spans(opening.LIMIT)
        # Stay on the inline side of Amendment 18's boundary.
        cut = [(span.byte_start, span.byte_start + 3) for span in spans[2::2]]
        direct, beside, seconds, replies = self.connection("cli"), self.connection("cli"), {}, {}

        def ask(name, conn, operation, **options):
            began = time.monotonic()
            try:
                replies[name] = self.call(conn, operation, request_id=new_id(), **options)
            except Exception as error:                          # nothing may leave the request handler
                replies[name] = {"raised": type(error).__name__}
            seconds[name] = time.monotonic() - began

        single, insert = [], Txn.insert
        with patch.object(opening, "project", wraps=opening.project) as copying, \
                patch.object(Txn, "insert", lambda txn, table, row: single.append(table) or insert(txn, table, row)):
            redaction = Thread(target=ask, args=("redact", direct, "redact"), kwargs={
                "event_revision": target, "remove_spans": [{"byte_start": a, "byte_end": b} for a, b in cut]})
            redaction.start()
            soon(self, lambda: copying.called or not redaction.is_alive(), "no plan was made")
            ask("correct", beside, "correct", target_revision=small, language_tag={"span": 0, "tag": "zh-Hans"})
            redaction.join()
        print("seconds", seconds, flush=True)
        for name in ("redact", "correct"):
            self.assertIn("result", replies[name], replies)
            self.assertIsNone(self.envelope(replies[name]["result"])["error"])
        self.assertNotIn("span", single, "a statement for each span")
        # Each remaining piece keeps its tag and its origin, and the pieces cover the retained bytes.
        expected, at, removed = [], 0, dict(cut)
        for no, span in enumerate(spans):
            start = removed.get(span.byte_start, span.byte_start)
            expected.append((len(expected), at, at + span.byte_end - start, span.language, span.script, f"{target}:{no}"))
            at += span.byte_end - start
        self.assertEqual(at, len(raw) - 3 * len(cut))
        self.assertEqual(self.sql(
            "SELECT s.span_no, s.byte_start, s.byte_end, s.language, s.script, s.origin_ref FROM canonical.span s"
            " JOIN canonical.record r USING (revision_id) WHERE r.prior_revision = %s ORDER BY s.span_no", (target,)),
            expected)
        self.assertLess(max(seconds.values()), 2)

    def test_p76_the_longest_redaction_and_small_deletions_beside_it(self):
        """I-5 with Amendment 18: the redaction that waits to open is held to the 2 s as every barrier is, and so are a
        small deletion that waits behind it and one sent during its last batch. Then it opens with the spans that stay."""
        count = max(8000, largest() * 182909 // (10 * MIB))
        target, raw, spans = self.many_spans(count)
        tokens = []
        for number in range(2):
            small = self.store_text(f"A small note to delete, {number}.")["result"]["result"]["revision_id"]
            preview = self.send(self.connection("cli"), "delete_preview", request_id=new_id(), targets=[small])
            tokens.append(json.loads(preview["result"])["confirmation_token"])
        cut = [(span.byte_start, span.byte_start + 3) for span in spans[2:8000:2]]
        seconds, replies, threads = {}, {}, []

        def ask(name, operation, conn, **options):
            began = time.monotonic()
            replies[name] = self.call(conn, operation, request_id=new_id(), **options)
            seconds[name] = time.monotonic() - began

        def send(name, operation, **options):
            threads.append(Thread(target=ask, args=(name, operation, self.connection("cli")), kwargs=options))
            threads[-1].start()

        committer, insert, last = self.inst.committer, opening.insert, []

        def at_the_last(txn, revision, rows):
            if rows[-1][0] == count - 1 and not last:
                last.append(len(rows))
                send("during the last batch", "delete_confirm", confirmation_token=tokens[1])
                soon(self, committer.barrier_pending, "the deletion does not wait")
            insert(txn, revision, rows)

        with patch.object(opening, "project", wraps=opening.project) as plan:
            send("redaction", "redact", event_revision=target,
                 remove_spans=[{"byte_start": a, "byte_end": b} for a, b in cut])
            soon(self, lambda: plan.called or not threads[0].is_alive(), "no plan was made")
            send("behind it", "delete_confirm", confirmation_token=tokens[0])
            for thread in threads:
                thread.join(120)
        answer = self.envelope(replies["redaction"]["result"])
        self.assertIsNone(answer["error"], answer)
        self.assertEqual(answer["result"].get("opening", {}).get("state"), "waiting")
        revision = answer["result"]["revision_id"]
        began = time.monotonic()
        with patch.object(opening, "insert", at_the_last):
            while self.sql("SELECT opened_position FROM canonical.opening WHERE revision_id=%s", (revision,)) == [(None,)]:
                self.assertLess(time.monotonic() - began, 600)
                with committer.key_cache.attempt():
                    opening.step(self.inst, revision)
        threads[-1].join(120)
        print(f"{count} spans, seconds", seconds, "to open", time.monotonic() - began, flush=True)
        for name in ("behind it", "during the last batch"):
            self.assertIsNone(self.envelope(replies[name]["result"])["error"], replies[name])
        starts, expected, at = dict(cut), [], 0
        for no, span in enumerate(spans):
            size = span.byte_end - starts.get(span.byte_start, span.byte_start)
            expected.append((no, at, at + size, span.language, f"{target}:{no}"))
            at += size
        self.assertEqual(at, len(raw) - 3 * len(cut))
        self.assertEqual(self.sql("SELECT span_no, byte_start, byte_end, language, origin_ref FROM canonical.span"
                                  " WHERE revision_id=%s ORDER BY span_no", (revision,)), expected)
        self.assertLess(max(seconds.values()), 2)

    def test_p17_corrections_of_a_text_with_many_spans(self):
        target, _, spans = self.many_spans(18000)
        owner = self.connection("cli")
        for options in ({"language_tag": {"span": 17999, "tag": "uk"}}, {"replacement": "The log is replaced."}):
            with self.subTest(options=options):
                began = time.monotonic()
                reply = self.call(owner, "correct", request_id=new_id(), target_revision=target, **options)
                elapsed = time.monotonic() - began
                self.assertIsNone(self.envelope(reply["result"])["error"], reply)
                self.assertLess(elapsed, 2)


    def test_p20_the_database_finds_every_retained_byte_with_the_tags_it_had(self):
        """D4 §12.5 (F-B10-05): PostgreSQL compares byte by byte, without the product's intervals."""
        target, raw, spans = self.many_spans(60)
        self.sql("UPDATE canonical.span SET source_class=(ARRAY['A','R','X','C','M'])[1 + span_no %% 5],"
                 " language_confidence=CASE WHEN span_no %% 3 > 0 THEN 0.8 + span_no / 1000.0 END,"
                 " notation=CASE WHEN span_no %% 4 = 1 THEN 'notation-' || span_no END,"
                 " language_deferred=CASE WHEN span_no %% 7 = 2 THEN 'restore-' || span_no END WHERE revision_id=%s", (target,))
        owner = self.connection("cli")
        corrected = self.call(owner, "correct", request_id=new_id(), target_revision=target,
                              language_tag={"span": 16, "tag": "uk"})           # deferred until now
        self.assertIsNone(self.envelope(corrected["result"])["error"])
        at = [span.byte_start for span in spans] + [len(raw)]
        cut = [(0, 2), (at[3] + 2, at[3] + 4), (at[5], at[6]), (at[8] + 4, at[11] + 2), (at[20] + 1, at[20] + 2),
               (at[20] + 4, at[20] + 5), (at[59] + 2, at[60])]
        reply = self.call(owner, "redact", request_id=new_id(), event_revision=target,
                          remove_spans=[{"byte_start": a, "byte_end": b} for a, b in cut])
        self.assertIsNone(self.envelope(reply["result"])["error"], reply)
        (copy, reference, size), = self.sql("SELECT r.revision_id, e.payload_ref, e.payload_bytes FROM canonical.record r"
                                            " JOIN canonical.event e USING (revision_id) WHERE r.prior_revision=%s", (target,))
        columns = "source_class, language, script, language_confidence, notation, language_deferred"
        rows = f"""
            WITH kept AS (SELECT b, row_number() OVER (ORDER BY b) - 1 AS at FROM generate_series(0, %(size)s - 1) b
                          WHERE NOT EXISTS (SELECT 1 FROM unnest(%(low)s::int[], %(high)s::int[]) c(low, high)
                                            WHERE b >= low AND b < high)),
                 old AS (SELECT at, b - at AS run, %(old)s || ':' || span_no AS origin, {columns}
                         FROM kept JOIN canonical.span ON revision_id=%(old)s AND b >= byte_start AND b < byte_end),
                 new AS (SELECT at, origin_ref AS origin, {columns}
                         FROM canonical.span, generate_series(byte_start, byte_end - 1) at WHERE revision_id=%(new)s)"""
        given = {"size": len(raw), "low": [a for a, _ in cut], "high": [b for _, b in cut], "old": target, "new": copy}
        with psycopg.connect(self.super_dsn, autocommit=True) as conn:
            different = conn.execute(rows + f"""
                (SELECT 'lost', at, origin, {columns} FROM (SELECT at, origin, {columns} FROM old
                                                            EXCEPT ALL SELECT * FROM new) x)
                UNION ALL (SELECT 'invented', at, origin, {columns} FROM (SELECT * FROM new
                           EXCEPT ALL SELECT at, origin, {columns} FROM old) y) ORDER BY 2, 1""", given).fetchall()
            pieces, = conn.execute(rows + " SELECT count(DISTINCT (origin, run)) FROM old", given).fetchone()
        self.assertEqual(different, [])
        self.assertEqual(self.sql("SELECT span_no FROM canonical.span WHERE revision_id=%s ORDER BY span_no", (copy,)),
                         [(no,) for no in range(pieces)])
        self.assertEqual(self.sql("SELECT language, language_confidence, language_deferred FROM canonical.span"
                                  " WHERE revision_id=%s AND origin_ref=%s", (copy, f"{target}:16")), [("uk", None, None)])
        jobs = self.inst.index_jobs
        with psycopg.connect(self.super_dsn, autocommit=True) as conn:
            stored = lexical.payload(jobs.store, jobs.tenant, reference, jobs.unit_key(conn, copy), jobs.clock)
        self.assertEqual(stored, bytes(byte for no, byte in enumerate(raw) if not any(a <= no < b for a, b in cut)))
        self.assertEqual(size, len(stored))


class CopiedSpans(unittest.TestCase):
    def test_p17_the_work_for_many_ranges_grows_with_their_number_and_not_with_the_product(self):
        """20,000 spans of 10 bytes and the most ranges that a redaction takes, 4096, one byte each."""
        spans = [(no, no * 10, no * 10 + 10, "R", "en", "Latn", None, None, None, None, False, None, 0)
                 for no in range(20000)]
        cut = [no * 40 + 3 for no in range(4096)]
        offsets = lifecycle.retain(b"x" * 200000, [[at, at + 1] for at in cut])[1]
        with patch.object(opening, "source_rows", return_value=(spans, False)):
            began = time.process_time()
            written, _ = opening.project(None, "t", "old", None, offsets)
            spent = time.process_time() - began
        # A cut in the middle of a span leaves two pieces of it.
        self.assertEqual([(row[8], row[2] - row[1]) for row in written],
                         [piece for no in range(20000) for piece in
                          ([(f"old:{no}", 3), (f"old:{no}", 6)] if no % 4 == 0 and no // 4 < 4096 else [(f"old:{no}", 10)])])
        self.assertLess(spent, 1)                               # 82 million comparisons take several seconds


@unittest.skipUnless(PG_BIN, "UPMS_PG_BIN names the PostgreSQL binaries")
def holders(words, keys=()):
    """The places outside the tests where a frame of any thread, running or kept by an exception, has a key or the
    text. ``keys`` are the bytes of the keys, where a frame may have them without their lease."""
    def holds(value):
        if isinstance(value, lexical.Lease):
            return "key"
        if isinstance(value, Txn):
            value = value._unit_keys
        if isinstance(value, Prepared):
            value = value.stage
        if isinstance(value, dict):
            value = list(value.values())
        if isinstance(value, (list, tuple)):
            return next(filter(None, map(holds, value)), None)
        text = value.encode() if isinstance(value, str) else value
        return None if not isinstance(text, bytes) else "key" if text in keys else "text" if words in text else None

    running = []
    for frame in sys._current_frames().values():
        while frame is not None:
            running.append(frame)
            frame = frame.f_back
    frames = {id(f): f for f in (*running, *(o for o in gc.get_objects() if isinstance(o, FrameType)))}.values()
    found = {(f.f_code.co_name, name, what) for f in frames
             if os.path.dirname(f.f_code.co_filename) != os.path.dirname(__file__)
             for name, value in list(f.f_locals.items()) if (what := holds(value))}
    running.clear()                                             # or this look itself would keep the frames
    del frames
    return found


@contextmanager
def known_keys(kms):
    """The bytes of every key that the KMS wraps or unwraps meanwhile."""
    keys, wrap, unwrap = set(), kms.wrap, kms.unwrap

    def wrapped(reference, key, context):
        keys.add(key)
        return wrap(reference, key, context)

    def unwrapped(*args):
        keys.add(key := unwrap(*args))
        return key

    with patch.object(kms, "wrap", wrapped), patch.object(kms, "unwrap", unwrapped):
        yield keys


class LargeDeferred(RestoreCase):
    """The path of a contained scope: captured without tags, identified after the review (D4 §8.3, §14.6)."""

    reviewed = test_increment16c6b_db.Recovery.reviewed
    restored_jobs = test_increment16c6b_db.Recovery.restored_jobs

    def reviewed_text(self, text, **more):
        out = self.restore(self.archive_cls())
        jobs, ops = self.restored_jobs(out)
        result = capture.capture_direct(jobs.committer, jobs.store, principal=self.owner, scope=self.ids["scope"],
                                        request_id=new_id(), text=text.encode(), **(more or {"file_type": "text"}))
        self.reviewed(out, jobs.committer, ops)
        self.ops = ops

        def state():
            return self.q(out["core"], "SELECT language, analysis_generation, language_deferred IS NULL,"
                          " extract(epoch FROM language_retry_at - statement_timestamp())::float"
                          " FROM canonical.span WHERE revision_id = %s", (result.result["revision_id"],))
        return jobs, state, out, result.result["revision_id"]

    def test_p15_progress_survives_an_expired_lease(self):
        word = "The log survives a crash. "
        jobs, state, out, revision = self.reviewed_text(
            word * 3, input_modes=[capture.ClassRun(i * len(word), (i + 1) * len(word), cls)
                                   for i, cls in enumerate("ARA")])
        self.assertEqual(len(state()), 3)
        lanes = Processing()
        real = jobs._lease
        deadlines = []

        def key(*args):
            lease = real(*args)
            deadlines.append(lease.deadline)
            return lease

        # One span in each step here; the steps of several are below.
        with patch.object(jobs, "_lease", key), patch.object(deferred_language, "STEP_SPANS", 1):
            self.assertTrue(deferred_language.run_once(jobs, lanes, lambda _: None))
            self.assertEqual(sum(row[2] for row in state()), 1)

            def expired(*args):
                lease = real(*args)
                return type(lease)(lease.key, jobs.clock() - 1)

            opened, payload = [], lexical.open_payload
            with patch.object(jobs, "_lease", expired), \
                    patch.object(lexical, "open_payload", lambda *args: opened.append(payload(*args))):
                self.assertTrue(deferred_language.run_once(jobs, lanes, lambda _: None))
            self.assertEqual(opened, [])
            self.assertEqual(sum(row[2] for row in state()), 1)
            self.q(out["admin"], "UPDATE canonical.span SET language_retry_at=NULL WHERE revision_id=%s AND span_no=2"
                   " RETURNING 1", (revision,))                # the whole note waits (F-B17-03)
            self.assertTrue(deferred_language.run_once(jobs, lanes, lambda _: None))
            self.assertEqual(sum(row[2] for row in state()), 2)
            self.q(out["admin"], "UPDATE canonical.span SET language_retry_at=NULL WHERE revision_id=%s"
                   " RETURNING span_no", (revision,))
            self.assertTrue(deferred_language.run_once(jobs, lanes, lambda _: None))
            self.assertEqual([row[1:] for row in state()], [(1, True, None)] * 3)
            self.assertEqual(self.q(out["core"], "SELECT count(DISTINCT input_manifest_ref) FROM canonical.processing"
                                    " WHERE output_ref=%s AND outcome='completed' AND invoker='indexer'", (revision,)),
                             [(3,)])
            self.assertEqual(len(deadlines), 3)
            self.assertEqual(self.q(out["core"], "SELECT DISTINCT versions->>'version' FROM canonical.input_manifest"
                                    " WHERE input_revisions @> jsonb_build_array(jsonb_build_object('revision_id',%s::text))",
                                    (revision,)), [(lang.binding()["version"],)])

    def many(self, count):
        words = ("The log survives a crash. ", "Der Server schreibt das Protokoll auf die Platte, bevor er antwortet. ")
        text = "".join(words[no % 2] for no in range(count))
        ends = list(accumulate(len(words[no % 2]) for no in range(count)))
        return self.reviewed_text(text, input_modes=[
            capture.ClassRun(start, end, "AR"[no % 2]) for no, (start, end) in enumerate(zip([0, *ends], ends))])

    def outcomes(self, out):
        return self.q(out["core"], "SELECT outcome, count(*) FROM canonical.processing WHERE invoker='indexer'"
                      " GROUP BY 1 ORDER BY 1")

    def test_p17_a_note_of_several_hundred_spans_takes_few_steps(self):
        jobs, state, out, revision = self.many(300)
        epoch = "SELECT max(barrier_epoch) FROM canonical.epoch"
        (before,), = self.q(out["core"], epoch)
        steps, began = 0, time.monotonic()
        with patch.object(deferred_language, "STEP_SPANS", 120):
            while deferred_language.run_once(jobs, Processing(), lambda _: None):
                steps += 1
                self.assertEqual(sum(row[2] for row in state()), min(120 * steps, 300))      # each step lasts
        print("300 deferred spans:", steps, "steps,", round(time.monotonic() - began, 1), "s", flush=True)
        self.assertEqual(steps, 3)
        self.assertEqual(self.q(out["core"], epoch), [(before + 3,)])
        self.assertEqual(self.outcomes(out), [("completed", 3), ("uncertain", 3)])
        self.assertEqual(self.q(out["core"], "SELECT language, analysis_generation, count(*) FROM canonical.span"
                                " WHERE revision_id=%s GROUP BY 1, 2 ORDER BY 1", (revision,)),
                         [("de", 1, 150), ("en", 1, 150)])

    def test_p17_a_step_is_bounded_in_bytes_and_keeps_what_was_finished(self):
        jobs, state, out, revision = self.many(6)
        identify = language_worker.call_each
        given = []

        def first_two(texts, **options):
            return identify(lambda: given.append(len(opened := texts())) or opened, **options)[:2]

        def refused(texts, **options):
            texts()
            raise UpmsError("processing_deferred", reason="language_identifier_timeout")

        def turn():
            self.assertTrue(deferred_language.run_once(jobs, Processing(), lambda _: None))
            return column("language_deferred IS NULL")

        def column(value):
            return [row[0] for row in self.q(out["core"], f"SELECT {value} FROM canonical.span WHERE revision_id=%s"
                                             " ORDER BY span_no", (revision,))]

        # 26 and 70 bytes in turn: four spans are 192 bytes.
        with patch.object(deferred_language, "STEP_BYTES", 192), patch.object(language_worker, "call_each", first_two):
            self.assertEqual(turn(), [True] * 2 + [False] * 4)
        self.assertEqual(given, [4])
        self.assertEqual(self.outcomes(out), [("partial", 1), ("uncertain", 1)])
        with patch.object(language_worker, "call_each", refused):
            self.assertEqual(turn(), [True] * 2 + [False] * 4)
        # The whole note steps back (F-B17-03). A later step need not begin with the span that failed.
        self.assertEqual(column("language_retry_at > statement_timestamp()"), [None] * 2 + [True] * 4)
        self.q(out["admin"], "UPDATE canonical.span SET language_retry_at='-infinity' WHERE revision_id=%s"
               " AND span_no > 2 RETURNING 1", (revision,))
        self.assertEqual(turn(), [True] * 2 + [False] + [True] * 3)
        self.assertEqual(self.outcomes(out), [("completed", 1), ("failed", 1), ("partial", 1), ("uncertain", 3)])

    held = staticmethod(lambda words, keys=(): holders(words, keys))

    def test_p20_nothing_of_a_note_is_held_while_the_database_is_awaited(self):
        """D4 §9.6, Amendment 4 (F-B10-02, F-B14-02): nor while a process starts or its answer is awaited."""
        words = b"quokka protocol"
        jobs, state, out, revision = self.reviewed_text("The quokka protocol survives a crash. " * 3)
        internal, current, real_open = jobs.committer.internal, deferred_language._current, crypto.open_sealed
        unwrap = jobs.committer.unwrap_with_time
        seen, connections, lost, communicate = [], [], [True], subprocess.Popen.communicate
        input_errors = []

        def checked(conn, *args):
            connections.append(conn)
            return current(conn, *args)

        def key(*args, **options):
            self.assertTrue(connections[-1].closed, "the key is unwrapped while a connection may still wait")
            return unwrap(*args, **options)

        def opening(*args):
            if args[3] == "payload":
                seen.append(self.held(words) != set())          # the probe can tell the key
                self.assertEqual(len(workers()), 1, "the key and the text wait for a process to start")
            return real_open(*args)

        def answer(child, *args, **options):
            seen.append(self.held(words))
            if lost:
                child.kill()
            return communicate(child, *args, **options)

        def waits(fn, **options):
            if input_errors:
                watched_errors = tuple(input_errors)
                input_errors.clear()
                gc.collect()
                for watched in watched_errors:
                    cause = watched()
                    if cause is not None:
                        self.assertNotIn(words, str(cause).encode(),
                                         "the failure keeps its input while recording the outcome")
            seen.append(self.held(words))
            return internal(fn, **options)

        class InputError(ValueError):
            pass

        def refused(texts, **_):
            text, = texts()
            self.assertIn(words, text.encode())
            try:
                raise InputError(text)
            except InputError as cause:
                input_errors.append(ref(cause))
                raise UpmsError("processing_deferred", reason="language_identifier_timeout")

        def damaged(*args):
            raise UpmsError("payload_unavailable", reason="payload_integrity")

        def broken(texts, **_):
            texts()
            raise RuntimeError("identifier")

        def run():
            seen.clear()
            self.q(out["admin"], "UPDATE canonical.span SET language_retry_at=NULL WHERE revision_id=%s"
                   " RETURNING 1", (revision,))
            with patch.object(deferred_language, "_current", checked), patch.object(jobs.committer, "internal", waits), \
                    patch.object(jobs.committer, "unwrap_with_time", key), \
                    patch.object(subprocess.Popen, "communicate", answer):
                return deferred_language.run_once(jobs, Processing(), lambda _: seen.append(self.held(words)))

        with patch.object(crypto, "open_sealed", opening):
            with self.subTest("lost answer"):
                self.assertTrue(run())
                # The manifest, the hook after it, the open text, the wait for the answer, the recorded failure.
                self.assertEqual(seen, [set(), set(), True, set(), set()])
        lost.clear()
        with self.subTest("failure"), patch.object(language_worker, "call_each", refused):
            self.assertTrue(run())
            self.assertEqual(seen, [set()] * 3)
        with self.subTest("unknown failure"), patch.object(language_worker, "call_each", broken):
            try:
                run()
            except RuntimeError:
                self.assertEqual(self.held(words), set())
            else:
                self.fail("an unknown failure was hidden")
        with self.subTest("damaged text"), patch.object(lexical, "open_payload", damaged):
            self.assertTrue(run())
            self.assertEqual(seen, [set()] * 3)
        with self.subTest("success"), patch.object(crypto, "open_sealed", opening):
            self.assertTrue(run())
            self.assertEqual(seen, [set(), set(), True, set(), set(), set()])
            self.assertEqual([row[:3] for row in state()], [("en", 1, True)])

    def test_p28_no_key_is_unwrapped_before_the_file_is_read(self):
        """D4 §9.6 (F-B17-01): at each place where ``upmsd`` opens a text."""
        words = b"quokka protocol"
        jobs, state, out, revision = self.reviewed_text("The quokka protocol survives a crash. " * 3)
        get, unwrap, seen = jobs.store.get, jobs.committer.unwrap_with_time, []

        def read(*args):
            sealed = get(*args)
            seen.append(("read", self.held(words)))
            return sealed

        def unwrapped(*args, **options):
            seen.append("unwrap")
            return unwrap(*args, **options)

        with psycopg.connect(out["core"], autocommit=True) as conn, patch.object(jobs.store, "get", read), \
                patch.object(jobs.committer, "unwrap_with_time", unwrapped):
            position, reference = conn.execute("SELECT commit_position, payload_ref FROM canonical.event"
                                               " WHERE revision_id=%s", (revision,)).fetchone()
            span = lexical.spans(conn, jobs.tenant, self.ids["scope"], position, position)[0]
            target = SimpleNamespace(payload_ref=reference, opening=None,
                                     key=index_jobs._key_row(conn, jobs.tenant, "unit_data", revision))
            snapshot = SimpleNamespace(conn=conn, tenant=jobs.tenant, caller=None)
            atom = SimpleNamespace(kind="tag", value="absent")
            for name, opened in (
                    ("index", lambda: words in jobs.read(conn, span)),
                    ("exact match", lambda: e2._canonical_match(snapshot, span, atom, (), jobs) == (False, None)),
                    ("reads", lambda: words in reads._text(jobs.committer, jobs.store, target)),
                    ("deferred step", lambda: deferred_language.run_once(jobs, Processing(), lambda _: None))):
                with self.subTest(name):
                    seen.clear()
                    self.assertTrue(opened())
                    self.assertEqual(seen, [("read", set()), "unwrap"])
        self.assertEqual(workers(), [])
        self.assertEqual([row[:3] for row in state()], [("en", 1, True)])

    def test_p28_a_note_that_failed_lets_a_younger_one_go_first(self):
        """F-B17-03: the whole note steps back, and the span that failed longer than those after it."""
        jobs, state, out, revision = self.many(3)
        other = self.deferred_note(jobs, out, revision, b"The cache is warm today.")
        identify = language_worker.call_each

        def refused(texts, **options):
            if len(texts()) > 1:
                raise UpmsError("processing_deferred", reason="language_identifier_timeout")
            return identify(texts, **options)

        with patch.object(language_worker, "call_each", refused):
            for _ in range(2):
                self.assertTrue(deferred_language.run_once(jobs, Processing(), lambda _: None))
            self.assertFalse(deferred_language.run_once(jobs, Processing(), lambda _: None))
            self.assertEqual(self.q(out["core"], "SELECT language FROM canonical.span WHERE revision_id=%s", (other,)),
                             [("en",)])
            self.q(out["admin"], "UPDATE canonical.span SET language_retry_at='-infinity' WHERE revision_id=%s"
                   " RETURNING 1", (revision,))
            self.assertTrue(deferred_language.run_once(jobs, Processing(), lambda _: None))
        first, *later = [wait for *_, wait in state()]
        self.assertGreater(min(later), 20)
        self.assertGreater(first, 1.8 * max(later))

    def deferred_note(self, jobs, out, revision, text):
        """The scope is reviewed: another note that waits like ``revision`` is made by hand."""
        other = capture.capture_direct(jobs.committer, jobs.store, principal=self.owner, scope=self.ids["scope"],
                                       request_id=new_id(), text=text).result["revision_id"]
        self.q(out["admin"], "UPDATE canonical.span SET language='und', language_deferred=(SELECT language_deferred"
               " FROM canonical.span WHERE revision_id=%s LIMIT 1) WHERE revision_id=%s RETURNING 1", (revision, other))
        return other

    def test_p37_due_notes_take_turns_by_their_last_attempt(self):
        """D4 §8.3 (F-B19-03): 55 s a step, and all have waited before the last one's turn. The first one's step ends
        without a record. The clock is the test's own: it moves the waits of the database along."""
        jobs, state, out, first = self.reviewed_text("The log survives a crash. ")
        failing = [first] + [self.deferred_note(jobs, out, first, b"The log survives crash %d." % n) for n in range(5)]
        healthy = self.deferred_note(jobs, out, first, b"The cache is warm today.")
        past, turns, outputs = 0, [], deferred_language._outputs

        def passes(seconds):
            nonlocal past
            past += seconds
            self.q(out["admin"], "UPDATE canonical.span SET language_retry_at=language_retry_at"
                   " - make_interval(secs => %s) WHERE language_retry_at IS NOT NULL RETURNING 1", (seconds,))

        def step(jobs, binding, job):
            turns.append(job.target[0])
            if job.target[0] == healthy:
                return outputs(jobs, binding, job)
            passes(55)
            if job.target[0] == first:
                raise RuntimeError("no record")
            return None, "language_identifier_timeout", True

        with patch.object(deferred_language, "_outputs", step), patch.object(deferred_language, "RETRY_CAP", 220), \
                patch.object(deferred_language, "time", SimpleNamespace(monotonic=lambda: monotonic() + past)):
            for _ in range(19):
                try:
                    self.assertTrue(deferred_language.run_once(jobs, Processing(), lambda _: None))
                except RuntimeError:
                    pass
        # Everyone's first turn comes in the order of the commits, and then again in the same order.
        names = {revision: number for number, revision in enumerate([*failing, healthy])}
        self.assertEqual([names[revision] for revision in turns], [0, 1, 2, 3, 4, 5, 6] + [0, 1, 2, 3, 4, 5] * 2)
        self.assertEqual(self.q(out["core"], "SELECT language FROM canonical.span WHERE revision_id=%s", (healthy,)),
                         [("en",)])

    def test_p37r_a_due_retry_gets_its_turn_beside_steady_arrivals(self):
        """D4 §8.3 (F-B23-03): a new note comes before every turn. Only those that came before the last attempt of
        the failed one go before its next."""
        jobs, state, out, failing = self.reviewed_text("The log survives a crash. ")
        notes = [failing, self.deferred_note(jobs, out, failing, b"The cache is warm today.")]
        turns, outputs = [], deferred_language._outputs

        def step(jobs, binding, job):
            turns.append(notes.index(job.target[0]))
            return (None, "language_identifier_timeout", True) if job.target[0] == failing else outputs(jobs, binding, job)

        with patch.object(deferred_language, "_outputs", step):
            for number in range(6):
                self.assertTrue(deferred_language.run_once(jobs, Processing(), lambda _: None))
                self.q(out["admin"], "UPDATE canonical.span SET language_retry_at='-infinity' WHERE revision_id=%s"
                       " RETURNING 1", (failing,))
                notes.append(self.deferred_note(jobs, out, failing, b"The log survives crash %d." % number))
        self.assertEqual(turns, [0, 1, 0, 2, 3, 0])

    def test_p37_a_file_that_does_not_answer_holds_up_no_other_note(self):
        """F-B19-03: the read has a bound of its own, and a second one of the same file does not begin beside it.
        The gate is open only after the other note's turn; what the read then brings is not opened (F-B23-06)."""
        jobs, state, out, revision = self.reviewed_text("The log survives a crash. ")
        other = self.deferred_note(jobs, out, revision, b"The cache is warm today.")
        get, asked, opened, answer, limit = jobs.store.get, {}, [], Event(), 4
        open_payload, sealed, took = lexical.open_payload, deferred_language._sealed, []

        def stalled(unit, digest):
            asked.setdefault(unit, []).append(time.monotonic())
            if unit == revision:
                answer.wait(60)
            return get(unit, digest)

        def opening(sealed, tenant, reference, *args):
            opened.append(capture.parse_payload_ref(reference)[0])
            return open_payload(sealed, tenant, reference, *args)

        def timed(*args):
            began = time.monotonic()
            try:
                return sealed(*args)
            finally:
                took.append(time.monotonic() - began)

        def step():
            self.assertTrue(deferred_language.run_once(jobs, Processing(), lambda _: None))

        def due():
            self.q(out["admin"], "UPDATE canonical.span SET language_retry_at='-infinity' WHERE revision_id=%s"
                   " RETURNING 1", (revision,))

        with patch.object(jobs.store, "get", stalled), patch.object(lexical, "open_payload", opening), \
                patch.object(deferred_language, "_sealed", timed), patch.object(deferred_language, "READ_SECONDS", limit):
            try:
                step()
                self.assertGreaterEqual(took[0], limit)
                self.assertLess(took[0], limit + 1, "the read was given more than its limit (F-B26-06)")
                self.assertGreater(state()[0][3] or 0, 20, "the lane waited for the file")
                step()
                self.assertEqual(self.q(out["core"], "SELECT language FROM canonical.span WHERE revision_id=%s",
                                        (other,)), [("en",)])
                due()
                step()
                self.assertEqual({unit: len(times) for unit, times in asked.items()}, {revision: 1, other: 1})
                self.assertLess(asked[other][0] - asked[revision][0], 2 * limit, "the other note waited for the file")
            finally:
                answer.set()
            soon(self, lambda: not any(t.is_alive() for t in deferred_language._stalled.values()), "the read goes on")
            self.assertEqual(opened, [other], "a late result was opened")
            due()
            with patch.object(deferred_language, "READ_SECONDS", 30):
                step()
            self.assertEqual((len(asked[revision]), opened), (2, [other, revision]), "a late result was opened")
        self.assertEqual([row[:3] for row in state()], [("en", 1, True)])
        self.assertEqual(deferred_language._stalled, {})

    def test_p37r2_the_lane_does_not_publish_a_missing_file(self):
        """D4 §8.2 item 7, §8.3 (F-B26-03): a text that only waits for its publication is tried again, and who repeats the
        save publishes it. The lane needs no commit lock for that, and a stalled look for the file ends like a read."""
        jobs, state, out, revision = self.reviewed_text("The log survives a crash. ")
        store, committer, gate = jobs.store, jobs.committer, Event()
        (reference,), = self.q(out["core"], "SELECT payload_ref FROM canonical.event WHERE revision_id=%s", (revision,))
        unit, digest, run = capture.parse_payload_ref(reference)
        sealed, get, find = store.get(unit, digest), store.get, store.find_staged
        path, = (os.path.join(where, unit) for where, _, names in os.walk(store.root) if unit in names)

        def step():
            self.q(out["admin"], "UPDATE canonical.span SET language_retry_at=NULL WHERE revision_id=%s RETURNING 1", (revision,))
            self.assertTrue(deferred_language.run_once(jobs, Processing(), lambda _: None))
            return self.q(out["core"], "SELECT language, language_deferred IS NULL, CASE WHEN isfinite(language_retry_at)"
                          " THEN extract(epoch FROM language_retry_at - statement_timestamp())::float ELSE 'infinity' END"
                          " FROM canonical.span WHERE revision_id=%s", (revision,))[0]

        def waits(answer):
            self.assertEqual(answer[:2], ("und", False))
            self.assertLess(answer[2], 3600, "a text that is not lost stops its note")

        def stalled(*args):
            looking.append(1)
            gate.wait(60)
            return find(*args)

        def unreadable(fd, name):
            if name.startswith(run):
                raise OSError(5, "input/output error")
            return read(fd, name)

        looking, read = [], objectstore._read_regular
        os.unlink(path)
        with self.subTest("lost"):
            self.assertEqual(step(), ("und", False, float("inf")))
        store.stage(run, unit, sealed)
        with self.subTest("staged"):
            waits(step())
            self.assertFalse(os.path.exists(path), "the lane published a file")
        with self.subTest("staged and unreadable"), patch.object(objectstore, "_read_regular", unreadable):
            waits(step())
            with self.assertRaises(UpmsError) as refused:
                capture.ensure_published(committer, store, revision)
            self.assertEqual(refused.exception.to_dict(), {"error": "payload_unavailable", "reason": "payload_io"})
        with self.subTest("stalled"), patch.object(store, "find_staged", stalled), \
                patch.object(deferred_language, "READ_SECONDS", 1):
            free, lane = [], Thread(target=lambda: free.append(step()))
            lane.start()
            soon(self, lambda: looking, "nothing looks for the file")
            self.assertTrue(committer._commit_lock.acquire(timeout=0.5), "the look holds the commit lock")
            committer._commit_lock.release()
            lane.join(20)
            gate.set()
            waits(*free)
        soon(self, lambda: not any(t.is_alive() for t in deferred_language._stalled.values()), "the look goes on")
        with self.subTest("published between the two looks"):
            looks = []

            def early(*args):
                looks.append(args)
                if len(looks) == 1:
                    capture.ensure_published(committer, store, revision)
                    raise ObjectUnavailable(unit, "missing")
                return get(*args)

            with patch.object(store, "get", early):
                self.assertEqual(step()[:2], ("en", True))

    def test_p42_a_disk_that_fails_gives_the_same_refusal_in_every_phase_of_a_publication(self):
        """D4 §8.2 item 7, §6.2 (F-B33-05): the committed copy, the staged one, the publication and the last check. The
        save is not acknowledged, a start goes on and lists the text, and the next try publishes it."""
        jobs, state, out, revision = self.reviewed_text("The log survives a crash. ")
        store, committer = jobs.store, jobs.committer
        (reference,), = self.q(out["core"], "SELECT payload_ref FROM canonical.event WHERE revision_id=%s", (revision,))
        unit, digest, run = capture.parse_payload_ref(reference)
        sealed = store.get(unit, digest)

        def failing(act, call):
            calls = []

            def step(*args, **options):
                if unit in args or getattr(args[0], "unit", None) == unit:      # a start looks at every text
                    calls.append(args)
                if len(calls) == call and calls[-1] is args:
                    raise OSError(5, "input/output error")
                return act(*args, **options)
            step.calls = calls
            return step

        def after_another(act, find=store.find_staged, publish=store.publish):
            """Another publisher takes the staged file just before this step."""
            def step(*args, **options):
                if (unit in args or getattr(args[0], "unit", None) == unit) and (staged := find(run, unit, digest)):
                    publish(staged)
                return act(*args, **options)
            return step

        # The last two: a publisher that lost the staged file finds the text committed and checks that it is durable.
        for name, call, taken in (("make_durable", 1, None), ("find_staged", 1, None), ("publish", 1, None),
                                  ("_durable_binding", 1, None), ("make_durable", 2, "find_staged"),
                                  ("make_durable", 2, "publish")):
            for start in (False, True):
                with self.subTest(name=name, call=call, taken=taken, start=start):
                    store.remove(unit)
                    for left in os.listdir(store._staging):         # what an earlier case did not use up
                        os.unlink(left, dir_fd=store._staging)
                    store.stage(run, unit, sealed)
                    step = failing(getattr(store, name), call)
                    race = patch.object(store, taken, after_another(getattr(store, taken))) if taken else nullcontext()
                    with race, patch.object(store, name, step):
                        if start:
                            self.assertEqual(capture.recover_publishes(committer, store), {revision: reference})
                        else:
                            with self.assertRaises(UpmsError) as refused:
                                capture.ensure_published(committer, store, revision)
                            self.assertEqual(refused.exception.to_dict(),
                                             {"error": "payload_unavailable", "reason": "payload_io"})
                    self.assertEqual(len(step.calls), call, "the fault was not reached")
                    capture.ensure_published(committer, store, revision)
                    self.assertEqual(store.get(unit, digest), sealed)
        with self.subTest("the stages cannot be listed"), \
                patch.object(store, "expire_staged", side_effect=OSError(5, "input/output error")):
            self.assertEqual(capture.recover_publishes(committer, store), {})

    def test_p42_a_key_that_is_gone_stops_its_note_and_a_key_that_is_away_does_not(self):
        """D4 §§8.3, 15 (F-B33-05): the KMS answers that it has no such key, or what it has does not open. A lease that
        ended, or a KMS that does not answer, costs only a wait."""
        jobs, state, out, revision = self.reviewed_text("The log survives a crash. ")
        kms, unwrap, lease = jobs.committer.kms, jobs.committer.kms.unwrap, jobs._lease

        def step():
            self.q(out["admin"], "UPDATE canonical.span SET language_retry_at=NULL WHERE revision_id=%s RETURNING 1", (revision,))
            self.assertTrue(deferred_language.run_once(jobs, Processing(), lambda _: None))
            return self.q(out["core"], "SELECT language, language_deferred IS NULL, language_retry_at = 'infinity'"
                          " FROM canonical.span WHERE revision_id=%s", (revision,))[0]

        def answered(error):
            def answer(reference, wrapped, context):
                if context.endswith(revision.encode()):
                    raise error
                return unwrap(reference, wrapped, context)
            return patch.object(kms, "unwrap", answer)

        def ended(*args):
            found = lease(*args)
            return type(found)(found.key, jobs.clock() - 1)

        for name, fault, stops in (("away", answered(crypto.KmsUnavailable()), False),
                                   ("ended", patch.object(jobs, "_lease", ended), False),
                                   ("absent", answered(crypto.ScopeKeyAbsent()), True),
                                   ("does not open", answered(InvalidTag()), True)):
            with self.subTest(name), fault:
                self.assertEqual(step(), ("und", False, stops))
        self.assertEqual(step()[:2], ("en", True))

    def test_p42_reads_that_hang_fill_the_slots_and_a_note_that_needs_no_read_goes_on(self):
        """D4 §8.3 (F-B33-06): eight reads really begin and hang. A further note waits without a failure. The exclusion
        of a restricted note, which has no input, is recorded meanwhile and is not repeated."""
        jobs, state, out, first = self.reviewed_text("The log survives a crash. ")
        limit = deferred_language.STALLED_READS
        notes = [first] + [self.deferred_note(jobs, out, first, b"The log survives crash %d." % n) for n in range(limit)]
        get, gate, asked = jobs.store.get, Event(), []

        def stalled(unit, digest):
            asked.append(unit)
            gate.wait(60)
            return get(unit, digest)

        def step():
            return deferred_language.run_once(jobs, Processing(), lambda _: None)

        def outcomes():
            return [row for row, in self.q(out["core"], "SELECT outcome FROM canonical.processing WHERE"
                    " processing_kind='language_tags' AND invoker='indexer' ORDER BY commit_position")]

        def hanging():
            with reads.read_snapshot(out["core"]) as conn:
                return deferred_language.waiting(conn, self.tenant).get("stalled_reads", 0)

        self.addCleanup(gate.set)
        with patch.object(jobs.store, "get", stalled), patch.object(deferred_language, "READ_SECONDS", 0.1):
            for number in range(limit):
                self.assertEqual(hanging(), number)
                self.assertTrue(step())
            self.assertEqual((asked, hanging()), (notes[:limit], limit))
            before = outcomes()
            self.assertFalse(step(), "a note began a step without a free read")
            tagged = self.deferred_note(jobs, out, first, b"The cache is warm today.")
            tag = self.ops.run(principal=self.owner, request_id=new_id(), operation="restriction_tag",
                               args={"target": tagged, "tag": "health"})
            self.assertEqual(tag.outcome, "committed")
            self.assertTrue(step(), "the exclusion waited for a read")
            self.assertFalse(step())
            self.assertEqual((outcomes(), asked), (before + ["cancelled"], notes[:limit]))
        gate.set()
        soon(self, lambda: hanging() == 0, "the reads go on")
        self.assertTrue(step())
        self.assertEqual(self.q(out["core"], "SELECT language FROM canonical.span WHERE revision_id=%s", (notes[-1],)),
                         [("en",)])

    def test_p37r3_reads_that_hang_use_up_the_lane_visibly_and_charge_no_note(self):
        """D4 §§8.3, 21 (F-B29-04): the owner sees how many reads hang. At the limit no step begins, and the first read
        that ends lets the lane go on at once."""
        jobs, state, out, revision = self.reviewed_text("The log survives a crash. ")
        gates = [Event() for _ in range(deferred_language.STALLED_READS)]
        threads = [Thread(target=gate.wait, args=(60,), daemon=True) for gate in gates]
        for thread in threads:
            thread.start()

        def seen():
            with reads.read_snapshot(out["core"]) as conn:
                return deferred_language.waiting(conn, self.tenant)

        def attempts():
            return self.q(out["core"], "SELECT count(*) FROM canonical.processing WHERE processing_kind='language_tags'")

        def step():
            return deferred_language.run_once(jobs, Processing(), lambda _: None)

        before, plain = attempts(), seen()
        self.assertEqual(set(plain), {"spans", "stopped_spans", "stopped_notes"})
        with patch.dict(deferred_language._stalled, {str(n): thread for n, thread in enumerate(threads)}):
            try:
                self.assertFalse(step())
                self.assertEqual((attempts(), state()), (before, [("und", 0, False, None)]))
                self.assertEqual(seen(), {**plain, "stalled_reads": 8, "stalled_reads_limit": 8})
                gates[0].set()
                threads[0].join(5)
                self.assertTrue(step())
                self.assertEqual(state()[0][0], "en")
                self.assertEqual(seen()["stalled_reads"], 7)
            finally:
                for gate in gates:
                    gate.set()

    def test_p37_neither_key_nor_opened_text_waits_for_a_file_that_is_written(self):
        """D4 §9.6 (F-B19-02): not while an object is staged, checked or published, and not at the log's append. The
        text that a request brings is the request's own; only what UPMS opened counts."""
        words = b"quokka protocol"
        jobs, state, out, revision = self.reviewed_text("Then the quokka protocol survives a crash. ")
        session = sessions.session_open(
            jobs.committer, owner=self.owner, transmitter=self.ids["services"]["mcp"], request_id=new_id(),
            integration_name="codex", integration_build="p37", binding="conservative").result["session_id"]
        seen = []

        def looks(name, act):
            def look(*args, **options):
                found = holders(words if opened else b"no such words", keys)
                seen.append((name, found))
                return act(*args, **options)
            return look

        store, log = jobs.store, self.ops.log
        edits = [{"insert_at": 4, "text": " [Tuesday]", "link_ref": revision, "basis": "The log"}]
        cases = (
            ("capture", False, lambda: capture.capture_direct(
                jobs.committer, store, principal=self.owner, scope=self.ids["scope"], request_id=new_id(),
                text=b"The quokka protocol again.")),
            ("rendering", True, lambda: capture.add_rendering(
                jobs.committer, store, principal=self.owner, session_id=session, scope=self.ids["scope"],
                request_id=new_id(), edit=rendering.parse(revision, 0, edits, []), marks=[],
                declarations=[{"kind": "none"}])),
            ("checkpoint", False, lambda: capture.save_checkpoint(
                jobs.committer, store, principal=self.owner, session_id=None, request_id=new_id(),
                scope=self.ids["scope"], arguments=fields())),
            ("correction", False, lambda: self.ops.run(
                principal=self.owner, request_id=new_id(), operation="correction",
                args={"target_revision": revision, "replacement": "The quokka protocol, corrected."})),
            ("redaction", True, lambda: self.ops.run(
                principal=self.owner, request_id=new_id(), operation="redaction",
                args={"event_revision": self.last, "remove_spans": [{"byte_start": 0, "byte_end": 4}]})))
        with known_keys(jobs.committer.kms) as keys, \
                patch.object(store, "stage", looks("stage", store.stage)), \
                patch.object(store, "require_staged", looks("check", store.require_staged)), \
                patch.object(store, "publish", looks("publish", store.publish)), \
                patch.object(log, "append", looks("log", log.append)):
            for name, opened, act in cases:
                with self.subTest(name):
                    seen.clear()
                    result = act()
                    self.assertEqual(result.outcome, "committed")
                    self.last = result.result["revision_id"]
                    self.assertLessEqual({"stage", "check", "log" if name in ("correction", "redaction") else "publish"},
                                         {place for place, _ in seen})
                    self.assertEqual([found for _, found in seen if found], [])
        self.assertTrue(keys)

    def test_p20_a_key_that_ends_during_a_stalled_identification_is_gone_before_a_blocked_writer(self):
        """The case of the review: one span, an identifier that hangs, and a failure that cannot be written."""
        words = b"quokka protocol"
        jobs, state, *_ = self.reviewed_text("The quokka protocol survives a crash. " * 3)
        internal, real, blocked = jobs.committer.internal, jobs._lease, []

        def key(*args):
            os.kill(workers()[0], signal.SIGSTOP)               # it is ready, and gets the text next
            return real(*args)

        def writer(fn, **options):
            blocked.append(self.held(words))
            return internal(fn, **options)

        with patch.object(deferred_language, "STEP_MARGIN", 57), patch.object(jobs, "_lease", key), \
                patch.object(jobs.committer, "internal", writer):
            self.assertTrue(deferred_language.run_once(jobs, Processing(), lambda _: None))
        self.assertEqual(blocked, [set()] * 2)
        self.assertEqual(workers(), [])
        self.assertEqual([row[:3] for row in state()], [("und", 0, False)])

    def test_p25_a_step_waits_for_no_turn_of_the_captures(self):
        """F-B14-02: large captures at both turns hold up neither the step nor what it would hold."""
        jobs, state, *_ = self.reviewed_text("The commit survives the crash of its server because the log is first. " * 1200)
        large = language_worker.LARGE + 1
        began = time.monotonic()
        with language_worker.admission(large), language_worker.admission(large):
            self.assertTrue(deferred_language.run_once(jobs, Processing(), lambda _: None))
        self.assertLess(time.monotonic() - began, 50)
        self.assertEqual([row[:3] for row in state()], [("en", 1, True)])

    def test_p25_a_scope_that_admits_no_work_is_passed_over(self):
        """F-B14-04: its note is no candidate, so that it does not end every attempt before a younger one."""
        jobs, state, *_ = self.reviewed_text("The log survives a crash. ")
        jobs.committer.contained[self.ids["scope"]] = 1
        try:
            step = deferred_language.run_once(jobs, Processing(), lambda _: None)
        except UpmsError as error:
            step = error.code
        self.assertIs(step, False)
        jobs.committer.contained.clear()
        self.assertTrue(deferred_language.run_once(jobs, Processing(), lambda _: None))
        self.assertEqual([row[:3] for row in state()], [("en", 1, True)])

    def test_p20_an_old_note_gets_a_bounded_turn_beside_steady_captures(self):
        """D4 §16 (F-B10-04): captures go first, but not for ever."""
        jobs, state, *_ = self.many(3)
        now = [1000.0]
        lanes = Processing(clock=lambda: now[0])

        def step():
            try:
                return deferred_language.run_once(jobs, lanes, lambda _: None)
            except UpmsError as error:
                return error.fields["reason"]

        done = lambda: sum(row[2] for row in state())
        with patch.object(deferred_language, "STEP_SPANS", 1), lanes.capture():
            for turn in (1, 2):
                for _ in range(59):                             # the daemon asks every half second
                    self.assertEqual(step(), "capture_priority")
                    now[0] += 0.5
                self.assertEqual((step(), done()), ("capture_priority", turn - 1))
                now[0] += 0.5
                self.assertEqual((step(), done()), (True, turn))
            with self.assertRaises(UpmsError):
                lanes.enter("ordinary")                         # nothing else takes that turn
        self.assertEqual((step(), done()), (True, 3))           # without a capture there is no wait

    def test_p20_barriers_on_other_notes_do_not_discard_a_step(self):
        jobs, state, out, revision = self.reviewed_text("The log survives a crash. ")
        other = capture.capture_direct(jobs.committer, jobs.store, principal=self.owner, scope=self.ids["scope"],
                                       request_id=new_id(), text=b"The cache is warm.").result["revision_id"]
        epoch = "SELECT max(barrier_epoch) FROM canonical.epoch"
        before = self.q(out["core"], epoch)

        def barrier(point):
            if point == "language.before_publish":
                result = self.ops.run(principal=self.owner, request_id=new_id(), operation="correction",
                                 args={"target_revision": other, "language_tag": {"span": 0, "tag": "de"}})
                self.assertEqual(result.outcome, "committed")

        try:
            step = deferred_language.run_once(jobs, Processing(), barrier)
        except UpmsError as error:
            step = error.code
        self.assertIs(step, True, "a barrier on another note discarded the step")
        self.assertEqual([row[:3] for row in state()], [("en", 1, True)])
        self.assertEqual(self.q(out["core"], epoch), [(before[0][0] + 2,)])

    def test_p20_a_redaction_during_the_step_wins_and_its_copy_waits_for_its_own(self):
        jobs, state, out, revision = self.reviewed_text("The log survives a crash. ")

        def redaction(point):
            if point == "language.before_publish":
                result = self.ops.run(principal=self.owner, request_id=new_id(), operation="redaction",
                                 args={"event_revision": revision, "remove_spans": [{"byte_start": 0, "byte_end": 4}]})
                self.assertEqual(result.outcome, "committed")
                self.ops.handlers["redaction"].finish(result)       # as the daemon does; the lane publishes nothing

        with self.assertRaisesRegex(UpmsError, "revision_conflict"):
            deferred_language.run_once(jobs, Processing(), redaction)
        copies = ("SELECT s.language, s.analysis_generation, s.language_deferred IS NULL FROM canonical.span s"
                  " JOIN canonical.record r USING (revision_id) WHERE r.prior_revision=%s")
        self.assertEqual([row[:3] for row in state()], [("und", 0, False)])
        self.assertEqual(self.q(out["core"], copies, (revision,)), [("und", 0, False)])
        self.assertTrue(deferred_language.run_once(jobs, Processing(), lambda _: None))
        self.assertEqual(self.q(out["core"], copies, (revision,)), [("en", 1, True)])

    def test_p25_an_outage_is_tried_again_without_end_and_holds_up_no_younger_note(self):
        """D4 §8.2 (F-B14-04): only a loss that is shown stops a note."""
        jobs, state, out, revision = self.reviewed_text("The log survives a crash. ")
        identify, waits = language_worker.call_each, []

        def due():
            self.q(out["admin"], "UPDATE canonical.span SET language_retry_at='-infinity' WHERE revision_id=%s"
                   " AND language_retry_at < 'infinity' RETURNING 1", (revision,))
            return deferred_language.run_once(jobs, Processing(), lambda _: None)

        for reason in ("kms", "payload_io", "language_identifier_failed", "worker_saturated") * 4:
            with patch.object(language_worker, "call_each", side_effect=UpmsError("processing_deferred", reason=reason)):
                self.assertTrue(due(), f"stopped after {len(waits)} failures")
            waits += self.q(out["core"], "SELECT CASE WHEN isfinite(language_retry_at) THEN extract(epoch FROM"
                            " language_retry_at - statement_timestamp())::float ELSE 'infinity' END"
                            " FROM canonical.span WHERE revision_id=%s", (revision,))[0]
        for shorter, longer in zip(waits[:6], waits[1:7]):
            self.assertGreater(longer, 1.8 * shorter)
        self.assertLessEqual(max(waits), 3600)
        self.assertGreater(min(waits[8:]), 3500)
        younger = "SELECT language FROM canonical.span WHERE revision_id=%s"
        other = self.deferred_note(jobs, out, revision, b"The cache is warm today.")
        self.assertTrue(deferred_language.run_once(jobs, Processing(), lambda _: None))
        self.assertEqual(self.q(out["core"], younger, (other,)), [("en",)])
        self.assertEqual([row[:3] for row in state()], [("und", 0, False)])
        with patch.object(language_worker, "call_each", identify):
            self.assertTrue(due())
        self.assertEqual([row[:3] for row in state()], [("en", 1, True)])

    def test_a_text_of_one_language_and_a_large_one_of_several_tags(self):
        # The first is one tag throughout. The second has sentences below 0.8, so its one span stays und.
        for text, language in (("The commit survives the crash of its server because the log is first. " * 2000, "en"),
                               (exactly(largest()), "und")):
            with self.subTest(size=len(text)):
                jobs, state, *_ = self.reviewed_text(text)
                self.assertEqual(state(), [("und", 0, False, None)])
                self.assertTrue(deferred_language.run_once(jobs, Processing(), lambda _: None))
                self.assertEqual(state(), [(language, 1, True, None)])

    def test_a_lost_identifier_leaves_the_span_waiting_for_a_later_attempt(self):
        jobs, state, out, revision = self.reviewed_text("The commit survives the crash of its server. " * 20)
        lanes = Processing()
        with patch.object(sys, "executable", "/nonexistent/python"):
            try:
                recorded = deferred_language.run_once(jobs, lanes, lambda _: None)
            except UpmsError:
                recorded = False
        self.assertTrue(recorded, "the failure left the span due at once")
        (language, generation, done, wait), = state()
        self.assertEqual((language, generation, done), ("und", 0, False))
        self.assertGreater(wait, 0)                 # not at once again, and not never
        self.assertLess(wait, 60)
        self.assertFalse(deferred_language.run_once(jobs, lanes, lambda _: None))
        self.assertEqual(self.q(out["core"], "SELECT p.outcome FROM canonical.processing p JOIN canonical.input_manifest"
                                " m ON m.manifest_id = p.input_manifest_ref WHERE p.invoker = 'indexer'"
                                " AND m.input_revisions @> jsonb_build_array(jsonb_build_object('revision_id', %s::text))"
                                " ORDER BY p.commit_position", (revision,)), [("uncertain",), ("failed",)])

    def test_the_identifier_holds_the_text_no_longer_than_its_key_lease(self):
        """D4 §9.6: a decrypted copy lives at most 60 s. A stopped process is killed when the lease ends,
        though its own time would allow it more, and the next attempt waits four times as long as this took."""
        jobs, state, *_ = self.reviewed_text("The commit survives the crash of its server. " * 20)
        lease = jobs._lease

        def key(*args):
            given = lease(*args)
            self.assertLessEqual(given.deadline - jobs.clock(), 60)
            deadlines.append(given.deadline)
            os.kill(workers()[0], signal.SIGSTOP)
            return given

        deadlines, arm = [], subprocess.Popen

        def armed(command, **options):
            deadlines.append(float(command[command.index("--deadline") + 1]))
            return arm(command, **options)

        started = time.monotonic()
        with patch.object(jobs, "_lease", key), patch.object(deferred_language, "STEP_MARGIN", 51), \
                patch.object(subprocess, "Popen", armed):
            self.assertTrue(deferred_language.run_once(jobs, Processing(), lambda _: None))
        took = time.monotonic() - started
        # The process ends before the lease that it is given: both count from the start of one attempt (core §14.2).
        self.assertAlmostEqual(deadlines[-1] - deadlines[0], 51, delta=0.001)
        self.assertLess(took, 12)
        self.assertEqual(workers(), [])
        (language, _, done, wait), = state()
        self.assertEqual((language, done), ("und", False))
        self.assertGreater(wait, 32)                # four times nine seconds, less what this test took since


@unittest.skipUnless(UNIX and PG_BIN, "needs Unix-domain sockets and UPMS_PG_BIN; run in the owner's terminal")
class Processes(unittest.TestCase):
    """``upms init`` and ``upmsd`` with their defaults, over the socket."""

    def setUp(self):
        tokenizer_dir = os.environ.get("UPMS_TOKENIZER_DIR")
        encoding = Path(refsize.default_path(tokenizer_dir)) if tokenizer_dir else None
        if encoding is None or not encoding.is_file():
            self.skipTest("requires the pinned reference tokenizer")
        self.root = tempfile.mkdtemp(prefix="ul")
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        source = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src"))
        path = __import__("upms.cli", fromlist=["init"]).init(
            data_dir=os.path.join(self.root, "d"), config_dir=os.path.join(self.root, "c"),
            runtime_dir=os.path.join(self.root, "r"), pg_bin=PG_BIN, allocation_bytes=4 << 30)
        self.cfg = config.load(path)
        # The daemon sizes real acknowledgements from its own data directory (§13.1).
        installed = Path(refsize.default_path(self.cfg.data_dir))
        installed.parent.mkdir(exist_ok=True)
        shutil.copyfile(encoding, installed)
        self.addCleanup(subprocess.run, [os.path.join(PG_BIN, "pg_ctl"), "-D", self.cfg.pg_data, "-m", "immediate",
                                         "stop"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.log = tempfile.TemporaryFile()
        self.addCleanup(self.log.close)
        self.daemon = subprocess.Popen([sys.executable, "-I", "-c", isolated_entry(source, "daemon"), "--config", path],
                                       stderr=self.log)
        self.addCleanup(self.daemon.wait, 60)
        self.addCleanup(self.daemon.kill)
        soon(self, lambda: os.path.exists(self.cfg.socket), "upmsd did not start", 60)

    def client(self):
        client = Client.from_places(self.cfg.socket, CredentialPlaces(self.cfg.owner_dir, self.cfg.service_dir), "cli")
        client.connect()
        self.addCleanup(client.close)
        return client

    def test_large_texts_commit_beside_a_second_client(self):
        for size, make in product(dict.fromkeys((64 * KIB, MIB, largest())), (prose, json_lines)):
            with self.subTest(size=size, make=make.__name__):
                text, sender, other = exactly(size, make=make), self.client(), self.client()
                run = Beside(lambda: sender.call("capture_direct", request_id=new_id(), **request(text)),
                             lambda: other.call("ping"), lambda: other.call("status")["disk"]["state"])
                self.assertEqual(run.answer["outcome"], "committed", run.answer)
                self.assertLess(max(run.pings), PING)
                self.assertEqual(set(run.states), {"available"})
                print(f"\n{size} bytes of {make.__name__}: committed after {run.seconds:.1f} s, longest wait for a ping {max(run.pings):.3f} s",
                      flush=True)
        self.log.seek(0)
        self.assertNotIn(exactly(64 * KIB)[:40].encode(), self.log.read())

    def test_a_client_that_leaves_finds_its_capture_and_a_killed_daemon_leaves_no_identifier(self):
        wanted, text = new_id(), exactly(MIB)
        leaving = self.client()
        Thread(target=lambda: self.assertRaises((OSError, ValueError, ConnectionError), leaving.call,
                                                "capture_direct", request_id=wanted, text=text), daemon=True).start()
        soon(self, lambda: workers(self.daemon.pid), "no identification started")
        leaving._sock.shutdown(2)
        soon(self, lambda: not workers(self.daemon.pid), "the identification did not end", 180)
        again = self.client().call("capture_direct", request_id=wanted, text=text)
        self.assertEqual((again["outcome"], again["replayed"]), ("committed", True))
        last = self.client()
        Thread(target=lambda: self.assertRaises((OSError, ConnectionError), last.call, "capture_direct",
                                                request_id=new_id(), text=text), daemon=True).start()
        soon(self, lambda: workers(self.daemon.pid), "no identification started")
        self.daemon.kill()
        soon(self, lambda: not workers(self.daemon.pid), "the identifier outlived upmsd", 5)


if __name__ == "__main__":
    unittest.main()
