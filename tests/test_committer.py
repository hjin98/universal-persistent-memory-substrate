"""The fenced committer, idempotency, result records, epochs and outbox (D4 §6; evidence T10)."""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager, nullcontext
from contextvars import Context, copy_context
from threading import Event, Thread
from types import SimpleNamespace
from unittest import mock
from weakref import ref as weakref

import psycopg
import pyrage
from cryptography.exceptions import InvalidTag
from pyrage import x25519

from upms import archive, coordination, crypto, deletion, lexical, process, release, replica
from upms.committer import Committer, CommitterBusy, Txn
from upms.errors import UpmsError
from upms.ids import new_id

from .base import TenantCase


def ref(committer, principal: str, rid: str) -> bytes:
    """The keyed request reference the idempotency row is keyed by (reading I-13)."""
    return bytes.fromhex(committer.binding(principal, rid, "any", {})["request_ref"])


def allow(txn) -> None:
    """Authorization phase for tests whose principal holds the right."""


def cache_attempt(cache, outer):
    return cache.attempt() if outer else nullcontext()


def write_note(txn, *, owner: str, scope: str, marker: str) -> dict:
    """A minimal event write: record, event and a sealed context frame."""
    rev = new_id()
    txn.insert("record", {"revision_id": rev, "logical_id": new_id(), "kind": "event",
                          "home_scope": scope, "owner": owner, "schema_version": 1,
                          "source_classes": ["A"]})
    txn.insert("event", {"revision_id": rev, "channel": "direct_entry", "witness_principal": owner,
                         "source_namespace": "test", "observed_at": txn.committed_at,
                         "observed_precision": "exact", "payload_ref": "obj/" + rev,
                         "payload_bytes": len(marker), "declarations_state": "not_required"})
    txn.insert("context_frame", {"revision_id": rev, "session_unknown": True,
                                 "sealed": txn.seal(rev, scope, "context_frame",
                                                    {"speaker": marker})})
    txn.advance_epoch(scope)
    txn.outbox("event_committed", [rev])
    return {"revision_id": rev, "echo": marker}


class Commits(TenantCase):
    def note(self, request_id: str, marker: str, *, principal: str | None = None):
        owner, scope = self.ids["owner"], self.ids["scope"]
        return self.committer.commit(
            principal=principal or owner, request_id=request_id, operation="capture_direct",
            authorize=allow, logical_args={"text": marker}, result_scope=scope,
            apply=lambda t: write_note(t, owner=owner, scope=scope, marker=marker))

    def count(self, table: str) -> int:
        return self.sql(f"SELECT count(*) FROM canonical.{table}")[0][0]

    def test_p55c_U2_a_commit_is_accepted_only_in_the_time_of_what_it_used(self):
        """D4 §15 (Amendment 15): at the accepting boundary a check of its own. Late, it has no effect and binds no
        request; accepted in time, it stands though it ends late."""
        now, cut, admit = [100.0], ["before"], crypto.admit

        def pause(*args):
            if cut[0] == "before":
                now[0] += 60
            admit(*args)
            if cut[0] == "after":
                now[0] += 60

        with mock.patch.object(self.committer, "key_cache", crypto.KeyCache(clock=lambda: now[0])), \
                mock.patch.object(crypto, "admit", pause):
            for cut[0], expected in (("before", 0), ("after", 1)):
                rid, notes = new_id(), self.count("event")
                try:
                    out = self.note(rid, "x").outcome
                except UpmsError as error:
                    out = error.to_dict()
                with self.subTest(cut=cut[0]):
                    self.assertEqual(out, "committed" if expected else
                                     {"error": "payload_unavailable", "reason": "key_deadline"})
                    bound = self.sql("SELECT count(*) FROM canonical.idempotency WHERE request_ref = %s",
                                     (ref(self.committer, self.ids["owner"], rid),))
                    self.assertEqual((self.count("event") - notes, bound), (expected, [(expected,)]))
                    cut[0] = "none"
                    self.assertEqual(self.note(rid, "x").replayed, bool(expected))       # the same request again
                    self.assertEqual(self.count("event") - notes, 1)

    def test_p55c_what_only_records_or_ends_something_has_a_time_of_its_own(self):
        """D4 §15: nothing that the work before it opened goes into it."""
        now = [100.0]
        cache = crypto.KeyCache(clock=lambda: now[0])
        with mock.patch.object(self.committer, "key_cache", cache), cache.attempt() as work:
            self.assertEqual(self.committer.internal(lambda txn: "no key was used"), "no key was used")
            work.check()
            now[0] += 60
            with self.assertRaises(UpmsError) as late:
                self.committer.internal(lambda txn: None)
            self.assertEqual(late.exception.to_dict(), {"error": "payload_unavailable", "reason": "key_deadline"})
            unit, scope = new_id(), self.ids["scope"]
            try:
                self.assertTrue(self.committer.internal(lambda txn: txn.seal(unit, scope, "p", {}), apart=True))
            except UpmsError as error:
                self.fail(f"the time of the work before it refused a record: {error.to_dict()}")
            self.assertEqual(work.started, 100.0)

    def test_positions_strictly_increase(self):
        a = self.note(new_id(), "one")
        b = self.note(new_id(), "two")
        self.assertGreater(b.position, a.position)
        rows = self.sql("SELECT commit_position FROM canonical.event WHERE revision_id = ANY(%s)",
                        ([a.result["revision_id"], b.result["revision_id"]],))
        self.assertEqual(sorted(r[0] for r in rows), [a.position, b.position])

    def test_same_request_returns_first_result(self):          # T10 (a)
        rid, before = new_id(), self.count("event")
        first = self.note(rid, "same")
        again = self.note(rid, "same")
        self.assertEqual(self.count("event"), before + 1)
        self.assertTrue(again.replayed)
        self.assertEqual(again.result, first.result)
        self.assertEqual((again.outcome, again.result_id), (first.outcome, first.result_id))
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.result_record r JOIN canonical.idempotency i"
                                  " ON i.result_ref = r.result_id WHERE i.request_ref = %s",
                                  (ref(self.committer, self.ids["owner"], rid),)), [(1,)])

    def test_same_request_other_arguments_conflicts(self):     # T10 (b)
        rid = new_id()
        self.note(rid, "original")
        before = self.count("event")
        with self.assertRaises(UpmsError) as e:
            self.note(rid, "different")
        self.assertEqual(e.exception.code, "idempotency_conflict")
        self.assertEqual(self.count("event"), before)

    def test_epoch_and_outbox_in_the_same_commit(self):
        scope = self.ids["scope"]
        e0 = self.sql("SELECT evidence_epoch FROM canonical.epoch WHERE scope_id = %s", (scope,))[0][0]
        r = self.note(new_id(), "epoch")
        e1, pos = self.sql("SELECT evidence_epoch, commit_position FROM canonical.epoch"
                           " WHERE scope_id = %s", (scope,))[0]
        self.assertEqual((e1, pos), (e0 + 1, r.position))
        out = self.sql("SELECT event_kind, refs FROM canonical.outbox WHERE commit_position = %s",
                       (r.position,))
        self.assertEqual(out, [("event_committed", [r.result["revision_id"]])])

    def test_refusal_rolls_back_and_is_stored_void(self):
        owner, scope = self.ids["owner"], self.ids["scope"]
        rid, before, outbox = new_id(), self.count("event"), self.count("outbox")

        def refuse(t):
            write_note(t, owner=owner, scope=scope, marker="refused")
            raise UpmsError("revision_conflict", current_revision="r-current")

        r = self.committer.commit(principal=owner, request_id=rid, operation="correct",
                                  authorize=allow, logical_args={"x": 1}, result_scope=scope, apply=refuse)
        self.assertEqual((r.outcome, r.result["error"]), ("void", "revision_conflict"))
        self.assertEqual((self.count("event"), self.count("outbox")), (before, outbox))
        again = self.committer.commit(principal=owner, request_id=rid, operation="correct",
                                      authorize=allow, logical_args={"x": 1}, result_scope=scope, apply=refuse)
        self.assertTrue(again.replayed)
        self.assertEqual(again.result, {"error": "revision_conflict", "current_revision": "r-current"})
        self.assertEqual(self.sql("SELECT outcome, error_code FROM canonical.result_record"
                                  " WHERE result_id = %s", (r.result_id,)),
                         [("void", "revision_conflict")])

    def test_unrecorded_error_leaves_retry_open(self):
        owner, scope = self.ids["owner"], self.ids["scope"]
        rid = new_id()

        def unavailable(t):
            raise UpmsError("replica_unavailable")

        with self.assertRaises(UpmsError):
            self.committer.commit(principal=owner, request_id=rid, operation="capture_direct",
                                  authorize=allow, logical_args={"text": "later"}, result_scope=scope, apply=unavailable)
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.idempotency WHERE request_ref = %s",
                                  (ref(self.committer, owner, rid),))[0][0], 0)
        self.assertEqual(self.note(rid, "later").outcome, "committed")

    def test_protected_values_sealed(self):                    # S-5, for these tables
        marker = "PLAINTEXT-" + new_id()
        r = self.note(new_id(), marker)
        dump = self.sql("SELECT string_agg(t::text, '|') FROM ("
                        " SELECT row_to_json(c)::text t FROM canonical.context_frame c"
                        " UNION ALL SELECT row_to_json(r)::text FROM canonical.result_record r) x")[0][0]
        self.assertNotIn(marker, dump)
        self.assertNotIn(marker.encode().hex(), dump)
        # The result record opens to the original, with its unit and purpose bound.
        sealed = bytes(self.sql("SELECT sealed FROM canonical.context_frame WHERE revision_id = %s",
                                (r.result["revision_id"],))[0][0])
        with psycopg.connect(self.core_dsn) as c:
            self.assertEqual(self.committer.open_result(c, r.result_id)["echo"], marker)
            k = c.execute("SELECT key_id, key_version, wrapped_key, scope_key_ref"
                          " FROM canonical.key_inventory WHERE subject_ref = %s",
                          (r.result["revision_id"],)).fetchone()
        key = self.committer.unwrap(k[0], k[1], r.result["revision_id"], bytes(k[2]), k[3])
        self.assertIn(marker, crypto.open_sealed(key, self.tenant, r.result["revision_id"],
                                                 "context_frame", sealed).decode())
        with self.assertRaises(InvalidTag):
            crypto.open_sealed(key, self.tenant, r.result_id, "context_frame", sealed)

    def test_one_live_key_per_unit(self):
        rows = self.sql("SELECT subject_ref, count(*) FROM canonical.key_inventory"
                        " WHERE state = 'live' GROUP BY 1 HAVING count(*) > 1")
        self.assertEqual(rows, [])

    def test_replay_with_kms_down_reports_payload_unavailable(self):
        rid = new_id()
        self.note(rid, "kms")
        self.committer.key_cache = crypto.KeyCache()
        self.kms.available = False
        try:
            with self.assertRaises(UpmsError) as e:
                self.note(rid, "kms")
            self.assertEqual((e.exception.code, e.exception.fields), ("payload_unavailable", {   # §14.2 (Amendment 14)
                "reason": "kms", "outcome": "committed", "request_id": rid, "result_available": False}))
        finally:
            self.kms.available = True


class Fencing(TenantCase):                                       # T10 (e)
    def test_live_lease_blocks_second_committer(self):
        other = Committer(self.core_dsn, self.tenant, self.kms, self.request_key)
        with self.assertRaises(CommitterBusy):
            other.acquire()

    def test_takeover_after_expiry_fences_first(self):
        owner, scope = self.ids["owner"], self.ids["scope"]
        first = Committer(self.core_dsn, self.tenant, self.kms, self.request_key, lease_seconds=1)
        self.committer.close()                 # the class committer steps aside
        first.acquire()
        time.sleep(1.2)                        # first's lease expires without renewal
        second = Committer(self.core_dsn, self.tenant, self.kms, self.request_key)
        gen = second.acquire()
        self.assertEqual(gen, first.generation + 1)
        before = self.sql("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                          (self.tenant,))[0][0]
        with self.assertRaises(UpmsError) as e:
            first.commit(principal=owner, request_id=new_id(), operation="capture_direct",
                         authorize=allow, logical_args={"text": "stale"}, result_scope=scope,
                         apply=lambda t: write_note(t, owner=owner, scope=scope, marker="stale"))
        self.assertEqual(e.exception.code, "fenced")
        after = self.sql("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                         (self.tenant,))[0][0]
        self.assertEqual(after, before)
        ok = second.commit(principal=owner, request_id=new_id(), operation="capture_direct",
                           authorize=allow, logical_args={"text": "fresh"}, result_scope=scope,
                           apply=lambda t: write_note(t, owner=owner, scope=scope, marker="fresh"))
        self.assertEqual(ok.outcome, "committed")
        first.close()
        type(self).committer = second


def _hold_a_note(conninfo, tenant, keys_path, note, scope, owner, lease, removes):
    """A daemon that has opened a note, and perhaps commits its removal, and then goes on."""
    c = Committer(conninfo, tenant, crypto.LocalKeyStore(keys_path, create=False), os.urandom(32),
                  lease_seconds=float(lease))
    c.acquire()
    with c.reading(), psycopg.connect(conninfo) as conn:
        sealed, = conn.execute("SELECT sealed FROM canonical.context_frame WHERE revision_id = %s", (note,)).fetchone()
        opened = coordination._open(conn, c, note, "context_frame", sealed)
        print(opened["speaker"], flush=True)
        if removes == "removes":
            print(confirmable(c, remove_note(c, note, scope, owner)), flush=True)
        sys.stdin.read()


def remove_note(committer, note, scope, owner):
    """A removal of the note, committed. Returns its barriers."""
    cutoff = {}

    def apply(txn):
        txn.insert("tombstone", {"logical_or_revision_id": note, "unit_kind": "event", "deleted_at": txn.committed_at,
                                 "request_id": new_id()})
        cutoff.update(deletion.fence_removal(txn, {scope}, owner, [note])[0])
    committer.internal(apply)
    return cutoff


def confirmable(committer, cutoff):
    """What every confirmation asks before it answers (§13.2)."""
    try:
        release.wait_for_senders(committer, cutoff, 0.1)
    except UpmsError as error:
        if error.code != "barrier_deadline_failed":
            raise
        return False
    return True


class HolderProcess(TenantCase):
    """W-90 R4 and §13.2: a daemon that ends lets go by its exit, and by nothing less."""

    def holder(self, *how):
        owner, scope = self.ids["owner"], self.ids["scope"]
        out = self.committer.commit(
            principal=owner, request_id=new_id(), operation="capture_direct", authorize=allow, logical_args={},
            result_scope=scope, apply=lambda t: write_note(t, owner=owner, scope=scope, marker="held"))
        note = out.result["revision_id"]
        self.committer.close()
        self.addCleanup(lambda: self.committer._lock_conn or self.committer.acquire())
        child = subprocess.Popen(
            [sys.executable, "-c", "import sys; from tests.test_committer import _hold_a_note; _hold_a_note(*sys.argv[1:])",
             self.core_dsn, self.tenant, os.path.join(self.keydir, "scope_keys.json"), note, scope, owner, *how],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self.addCleanup(child.__exit__, None, None, None)
        self.addCleanup(child.kill)
        self.assertEqual(child.stdout.readline(), "held\n")
        return child, note

    def test_W90_R4_a_restart_confirms_only_after_the_exit_of_the_daemon_that_held_the_text(self):
        child, note = self.holder("30", "removes")
        self.assertEqual(child.stdout.readline(), "False\n", "the reader was not waited for")
        with self.assertRaises(CommitterBusy):
            self.committer.acquire()                    # while it lives, nobody else can confirm
        child.kill()
        child.wait()
        self.committer.acquire()
        cutoff = dict(self.sql("SELECT scope_id, barrier_epoch FROM canonical.epoch WHERE scope_id = %s", (self.ids["scope"],)))
        self.assertTrue(confirmable(self.committer, cutoff))
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone WHERE logical_or_revision_id = %s", (note,)),
                         [(1,)])

    def test_W90_R4_a_removal_after_a_takeover_waits_for_the_daemon_that_still_lives(self):
        """T10 (e) lets a second daemon take the lease of a first one that runs on. "A closed connection … is not enough"."""
        child, note = self.holder("1", "reads")
        time.sleep(1.2)
        self.committer.acquire()
        cutoff = remove_note(self.committer, note, self.ids["scope"], self.ids["owner"])
        self.assertIsNone(child.poll())
        confirmed = [confirmable(self.committer, cutoff)]
        self.committer.barriers.clear()                 # also a removal from before the takeover, asked for again
        confirmed.append(confirmable(self.committer, cutoff))
        self.committer.close()
        self.committer.acquire()                        # the successor lost its lease for a moment
        confirmed.append(confirmable(self.committer, cutoff))
        child.kill()
        child.wait()
        self.assertTrue(confirmable(self.committer, cutoff))
        self.assertEqual(confirmed, [False] * 3, "a removal was confirmed while another daemon still had the text")
        self.committer.close()
        self.committer.acquire()                        # the same process again: it waits only for its own readers
        self.assertTrue(confirmable(self.committer, cutoff))


class KeyCacheBounds(TenantCase):
    def test_ttl_and_barrier_drop(self):
        now = [0.0]
        cache = crypto.KeyCache(clock=lambda: now[0])
        calls = []

        def unwrap():
            calls.append(1)
            return b"k" * 32

        cache.get("k1", 1, "unit-a", unwrap)
        now[0] = 44.9
        cache.get("k1", 1, "unit-a", unwrap)
        self.assertEqual(len(calls), 1)
        now[0] = 59.9
        cache.get("k1", 1, "unit-a", mock.Mock(side_effect=crypto.KmsUnavailable))
        self.assertEqual(len(calls), 1)
        now[0] = 60.0                                  # at 60 s the copy may no longer be used
        cache.get("k1", 1, "unit-a", unwrap)
        self.assertEqual(len(calls), 2)
        cache.drop_subject("unit-a")                   # a barrier on the unit
        cache.get("k1", 1, "unit-a", unwrap)
        self.assertEqual(len(calls), 3)

    def test_p32r3_a_read_gets_no_key_that_was_dropped_since_it_began(self):
        """F-B32-02: also if the drop comes during its own unwrap. Other subjects and later reads are not concerned."""
        cache, calls, drops = crypto.KeyCache(clock=lambda: 0.0), [], ["unit-b"]

        def unwrap(drops=()):
            calls.append(1)
            if drops:
                cache.drop_subject(drops.pop())
            return b"k" * 32

        cache.drop_subject("unit-a")
        with cache.reading():
            cache.get("k1", 1, "unit-a", unwrap)                    # dropped before the read
            with self.assertRaises(crypto.KeyWithdrawn):
                cache.get("k2", 1, "unit-b", lambda: unwrap(drops))
            self.assertEqual(len(calls), 2)
            Context().run(cache.get, "k2", 1, "unit-b", unwrap)     # another request caches it again
            with self.assertRaises(crypto.KeyWithdrawn):
                cache.get("k2", 1, "unit-b", unwrap)
            cache.get("k1", 1, "unit-a", unwrap)
            with self.assertRaises(crypto.KeyWithdrawn):            # the same for a key that is not cached
                cache.unwrap_uncached("unit-c", lambda: cache.drop_subject("unit-c") or b"k" * 32)
        self.assertEqual(len(calls), 3)
        with cache.reading():
            cache.get("k2", 1, "unit-b", unwrap)
        self.assertEqual(len(calls), 3)

    # Core §14.2 and D4 §15 (Amendment 15): one time for each attempt, from its first act.
    def refused(self, call, *args, **options):
        with self.assertRaises(UpmsError) as error:
            call(*args, **options)
        self.assertEqual((error.exception.code, error.exception.fields.get("reason")),
                         ("payload_unavailable", "key_deadline"))

    def slow(self, seconds, now, calls):
        def unwrap():
            calls.append(now[0])
            now[0] += seconds
            return b"k" * 32
        return unwrap

    def test_p55_the_time_counts_from_before_the_request(self):
        now, calls = [0.0], []
        cache = crypto.KeyCache(clock=lambda: now[0])
        _, at = cache.get_with_time("k1", 1, "unit-a", self.slow(40, now, calls))
        self.assertEqual(at, 0.0)
        now[0] = 44.9
        self.assertEqual(cache.get_with_time("k1", 1, "unit-a", self.fail)[1], 0.0)     # a hit renews nothing
        now[0] = 60.0
        self.assertFalse(cache.holds("k1", 1))
        self.assertEqual(cache.get_with_time("k1", 1, "unit-a", self.slow(1, now, calls))[1], 60.0)
        self.assertEqual(calls, [0.0, 60.0])

    def test_p55_a_late_reply_is_neither_returned_nor_kept(self):
        now, calls = [0.0], []
        cache = crypto.KeyCache(clock=lambda: now[0])
        self.refused(cache.get, "k1", 1, "unit-a", self.slow(60, now, calls))
        self.assertFalse(cache._entries)
        cache.get("k1", 1, "unit-a", self.slow(59.9, now, calls))       # the next one asks the KMS itself
        self.assertEqual(calls, [0.0, 60.0])
        now[0] = 200.0
        self.refused(cache.get, "k1", 1, "unit-a", self.slow(60, now, calls))
        self.assertNotIn(("k1", 1), cache._entries)
        # A late refresh extends nothing: the older copy ends at its own time.
        cache.get("k1", 1, "unit-a", self.slow(0, now, calls))                          # at 260
        now[0] = 310.0
        self.refused(cache.get, "k1", 1, "unit-a", self.slow(60, now, calls))
        self.assertFalse(cache.holds("k1", 1))

    def test_p55b_a_copy_near_its_end_does_not_end_the_work_that_begins_now(self):
        """KMS-1 and core §14.2: 1 s is left of a cached key, and the work takes 2 s. While the KMS answers, the key is
        asked for anew. During an outage the copy serves, for 1 s and no longer."""
        for up in (True, False):
            with self.subTest(up=up):
                now, calls = [0.0], []
                cache = crypto.KeyCache(clock=lambda: now[0])
                cache.get("k1", 1, "unit-a", self.slow(0, now, calls))
                now[0] = 59.0
                again = self.slow(0, now, calls) if up else mock.Mock(side_effect=crypto.KmsUnavailable)
                with cache.attempt() as attempt:
                    cache.get("k1", 1, "unit-a", again)
                    now[0] += 2
                    if up:
                        self.assertEqual(attempt.started, 59.0)
                        now[0] = 118.9
                        self.assertEqual(cache.get("k1", 1, "unit-a", self.fail), b"k" * 32)    # its own copy: no limit
                    else:
                        self.refused(attempt.check)
                self.assertEqual(calls, [0.0, 59.0] if up else [0.0])

    def test_p55b_every_use_asks_the_attempt_that_it_belongs_to(self):
        """D4 §15, "One check for each act": in a new thread too, and not in work with an attempt of its own."""
        now = [0.0]
        cache, kms = crypto.KeyCache(clock=lambda: now[0]), self.kms
        ref = kms.create_scope_key()
        key, context = b"k" * 32, b"context"
        sealed, wrapped = crypto.seal(key, "t", "u", "p", b"text"), kms.wrap(ref, key, context)
        acts = (crypto.new_key, lambda: kms.wrap(ref, key, context), lambda: kms.unwrap(ref, wrapped, context),
                lambda: crypto.seal(key, "t", "u", "p", b"text"), lambda: crypto.open_sealed(key, "t", "u", "p", sealed),
                lambda: cache.get("k1", 1, "u", lambda: key))
        for act in acts:
            with self.subTest(act=acts.index(act)):
                now[0] = 0.0
                with cache.attempt() as attempt:
                    act()
                    self.assertEqual(attempt.started, 0.0)              # the first act starts it
                    now[0] = 59.9
                    act()
                    now[0] = 60.0
                    self.refused(act)
                    with ThreadPoolExecutor(1) as pool:
                        self.refused(pool.submit(copy_context().run, act).result)
                        pool.submit(act).result()                       # no hand-over: it is no part of the work
                    with cache.attempt(crypto.Attempt(cache.clock)) as own:
                        self.assertIsNot(own, attempt)
                        act()
                    self.refused(act)
                act()

    def test_p55b_a_transaction_is_one_attempt(self):
        """F-I1-02: a key that a transaction holds ends with its time, and no other key gives the transaction more. Nor
        is the transaction committed then."""
        now, saved = [100.0], self.committer.key_cache
        self.committer.key_cache = crypto.KeyCache(clock=lambda: now[0])
        self.addCleanup(setattr, self.committer, "key_cache", saved)
        unit, scope = new_id(), self.ids["scope"]

        def use(txn):
            held = txn.unit_key(unit, scope)
            now[0] += 59.9
            self.assertEqual(txn.unit_key(unit, scope), held)
            now[0] += 0.1
            self.refused(txn.unit_key, unit, scope)
            self.refused(txn.unit_key, new_id(), scope)
            self.refused(txn.seal, unit, scope, "p", {})

        self.refused(self.committer.internal, use)

    def test_p55c_a_key_is_checked_again_after_each_wait_that_follows_its_unwrap(self):
        """D4 §15 (F-B62-04): "Accepting or installing a returned key … is a new act." The lock of the cache, a look for
        a removal and the row of a new key are waits too."""
        now, late = [0.0], [0]

        class Lock:
            def __enter__(self):
                late[0] -= 1
                now[0] += wait * (late[0] == 0)

            def __exit__(self, *exc):
                pass

        unit, scope = new_id(), self.ids["scope"]
        for wait, refused in ((60, True), (59, False)):
            for outer in (True, False):
                with self.subTest("the cache", wait=wait, outer=outer), \
                        cache_attempt(cache := crypto.KeyCache(clock=lambda: now[0]), outer):
                    now[0], late[0], cache._lock = 0.0, 3, Lock()
                    unwrap = self.slow(0, now, [])
                    if refused:
                        self.refused(cache.get, "k1", 1, "unit-a", unwrap)
                        self.assertEqual(cache._entries, {})
                    else:
                        self.assertEqual(cache.get("k1", 1, "unit-a", unwrap), b"k" * 32)
            cache = crypto.KeyCache(clock=lambda: now[0])

            def slowly(call, wait=wait):
                def waits(*args, **options):
                    now[0] += wait
                    return call(*args, **options)
                return waits

            late[0] = 2
            with self.subTest("no cache", wait=wait), mock.patch.object(self.committer, "key_cache", cache), \
                    mock.patch.object(cache, "_lock", Lock()), \
                    mock.patch.object(self.committer.kms, "unwrap", return_value=b"k" * 32):
                call = self.committer.unwrap_with_time, "k1", 1, "unit-a", b"", "scope"
                self.refused(*call, cache=False) if refused else call[0](*call[1:], cache=False)

            def use(txn, refused=refused, slowly=slowly):
                with mock.patch.object(Txn, "insert", slowly(lambda *row: None)):
                    self.refused(txn.unit_key, unit, scope) if refused else txn.unit_key(unit, scope)
                self.assertEqual(unit in txn._unit_keys, not refused)

            with self.subTest("a new key", wait=wait), mock.patch.object(self.committer, "key_cache", cache):
                self.refused(self.committer.internal, use) if refused else self.committer.internal(use)

    def test_p55c_a_key_that_does_not_open_after_the_time_is_a_late_one(self):
        """D4 §15 (Amendment 26): "Expiry leaves an unfinished item unchecked.\""""
        now = [0.0]
        cache = crypto.KeyCache(clock=lambda: now[0])

        def damaged():
            now[0] += seconds
            raise damage("synthetic")

        for damage in (InvalidTag, ValueError, KeyError, crypto.KmsUnavailable):
            for seconds, error in ((59.9, damage), (60, crypto.LeaseEnded)):
                with self.subTest(damage=damage, seconds=seconds), self.assertRaises(Exception) as found:
                    cache.timed(damaged)
                self.assertIs(type(found.exception), error)

    def test_p55e_U11_no_opened_item_is_judged_after_its_time(self):
        """D4 §15 (Amendment 26, part A): "Expiry leaves an unfinished item unchecked." A stored result, a sealed text and
        the sample of a key are such items: late, they are neither damaged nor absent, and no outage."""
        now, seconds, owner, scope = [0.0], [0], self.ids["owner"], self.ids["scope"]
        result = self.committer.commit(
            principal=owner, request_id=new_id(), operation="capture_direct", authorize=allow, logical_args={},
            result_scope=scope, apply=lambda t: write_note(t, owner=owner, scope=scope, marker="synthetic")).result_id
        key, cache = crypto.new_key(), crypto.KeyCache(clock=lambda: now[0])

        def slow(call):
            def waits(*args):
                now[0] += seconds[0]
                return call(*args)
            return waits

        def malformed(*args):
            raise ValueError("not a sealed copy")

        lease = lambda: lexical.Lease(key, now[0] + 60)
        payload = f"{new_id()}:{'0' * 64}:{new_id()}"
        checks = (
            ("a result", lambda: self.committer.open_result(self.committer._connection(), result), ValueError),
            ("a copy", lambda: lexical.open_copy(lease, cache.clock, "t", "u", "p", b"?"), UpmsError),
            ("a payload", lambda: lexical.open_payload(b"?", "t", payload, lease, cache.clock), UpmsError))
        with mock.patch.object(self.committer, "key_cache", cache), \
                mock.patch.object(crypto, "open_sealed", slow(malformed)):
            for name, check, damage in checks:
                for seconds[0] in (59, 60):
                    with self.subTest(name, seconds=seconds[0]), self.assertRaises(Exception) as found:
                        check()
                    self.assertIs(type(found.exception), damage if seconds[0] < 60 else crypto.LeaseEnded)
        unwrap = self.committer.kms.unwrap

        def replies_late(*args):
            key = unwrap(*args)
            now[0] += seconds[0]
            return key

        with mock.patch.object(self.committer, "key_cache", cache), \
                mock.patch.object(self.committer.kms, "unwrap", replies_late):
            for seconds[0] in (59, 60):
                check = lambda: self.committer._check_archive_result_key(self.committer._connection(), scope)
                self.refused(check) if seconds[0] == 60 else check()

    def test_p55e_U2_the_check_is_the_last_act_before_the_commit(self):
        """D4 §15: "A check made by the caller before a pause does not admit a later submission." The replica's own last
        statement and the reader cutoffs of a removal are such pauses. What was submitted in time may finish late."""
        now, commits, late = [100.0], [], [""]

        class Connection:
            @contextmanager
            def transaction(self):
                yield
                commits.append(now[0])
                now[0] += 61 * (late[0] == "COMMIT")

            def execute(self, sql):
                now[0] += 61 * (late[0] in sql and late[0] != "")
                return SimpleNamespace(fetchone=lambda: (replica.STANDBY_SETTING,))

        for active in (True, False, None):
            for late[0] in ("SET LOCAL statement_timeout", "cutoffs", "COMMIT"):
                if late[0].startswith("SET") and not active:
                    continue
                state = SimpleNamespace(log_conflicted=False, configuration_pending=False, active=active, mirror=None,
                                        startup_pending=False, kms_ready=True, custody_ready=lambda: True,
                                        standby=SimpleNamespace(connect=nullcontext, confirm=lambda *args: 1))
                state.transaction = lambda *args, **options: replica.Core.transaction(state, *args, **options)
                conn, cache = Connection(), crypto.KeyCache(clock=lambda: now[0])
                writer = Committer("", "fixture", None, bytes(32), cache)
                writer.replica = None if active is None else state
                writer._mark_barriers = lambda *args: (0, [])
                writer._remember_barriers = lambda *args: now.__setitem__(0, now[0] + 61 * (late[0] == "cutoffs"))
                writer._barriers[conn], writer.readers = {"scope": 1}, [object()]
                writer._removals[conn] = frozenset({"subject"})
                commits.clear()

                def work():
                    with cache.attempt() as attempt, writer._transaction(conn):
                        attempt.check()

                with self.subTest(active=active, late=late[0]):
                    if late[0] == "COMMIT":
                        work()
                    else:
                        self.refused(work)
                    self.assertEqual(len(commits), int(late[0] == "COMMIT"))

    def test_p55e_a_late_reply_takes_no_proof_of_another_request(self):
        """D4 §14.2: "Proof about R does not establish admission, outcome or fences for the new request.\""""
        cache = crypto.KeyCache(clock=lambda: 0.0)

        def prove(error):
            error.fields.update(result_available=False, request_id="r", outcome="committed")
            raise error

        for request, proved in (("r", {"result_available": False, "request_id": "r", "outcome": "committed"}),
                                ("another", {}), (None, {})):
            with self.subTest(request=request), cache.attempt(crypto.Attempt(cache.clock)) as attempt:
                attempt.request = request
                crypto.answers("r", prove)
                self.assertEqual(crypto.late(crypto.LeaseEnded("key_deadline")).to_dict(),
                                 {"error": "payload_unavailable", "reason": "key_deadline", **proved})

    def test_p55e_a_key_is_taken_only_if_time_and_right_hold_under_one_lock(self):
        """D4 §15: "Accepting or installing a returned key … is a new act.", and Amendment 21: a removal refuses the next
        use. A removal beside any look at the clock is seen, and so is a time that ends while the timer starts."""
        for kept in (True, False):
            for look in range(1, 6):
                looks, removers, passed = [0], [], []

                def clock():
                    looks[0] += 1
                    if looks[0] == look:
                        removers.append(Thread(target=cache.drop_subject, args=("unit",)))
                        removers[0].start()
                        removers[0].join(0.1)                   # it cannot pass a lock that the taker holds
                        passed.append(not removers[0].is_alive())
                    return 100.0

                cache = crypto.KeyCache(clock=clock)
                with self.subTest(kept=kept, look=look):
                    try:
                        if kept:
                            cache.get("k1", 1, "unit", lambda: b"k" * 32)
                        else:
                            cache.unwrap_uncached("unit", lambda: b"k" * 32)
                    except UpmsError as error:
                        self.assertEqual((error.fields, passed), ({"reason": "key"}, [True]))
                    else:
                        self.assertNotEqual(passed, [True], "a key was handed out after its removal")
                    for remover in removers:
                        remover.join(5)
                        self.assertEqual(cache._entries, {})
        now = [0.0]
        with mock.patch.object(crypto, "elapsed", lambda: now[0]):
            cache = crypto.KeyCache(clock=crypto.elapsed)
            with mock.patch.object(cache, "_schedule_expiry", lambda wait: now.__setitem__(0, 60.0)):
                self.refused(cache.get, "k1", 1, "unit", lambda: b"k" * 32)
            self.assertEqual(cache._entries, {})

    def test_p55c_what_is_made_of_a_copy_after_its_time_is_not_returned(self):
        """D4 §15: the holder of a copy discards it itself, also where no attempt runs (the worker)."""
        now, key = [0.0], crypto.new_key()
        sealed = crypto.seal(key, "tenant", "unit", "payload", b"synthetic")

        def make(copy):
            now[0] += seconds
            return copy

        for seconds in (59.9, 60):
            now[0] = 0.0
            with self.subTest(seconds=seconds):
                arguments = lambda: lexical.Lease(key, 60.0), lambda: now[0], "tenant", "unit", "payload", sealed, make
                if seconds < 60:
                    self.assertEqual(lexical.open_copy(*arguments), b"synthetic")
                else:
                    self.refused(lexical.open_copy, *arguments)

    def passed(self, call, *args):
        try:
            return call(*args)
        except UpmsError as error:
            self.fail(f"refused: {error.to_dict()}")

    def test_T180_U2_a_private_act_that_was_checked_may_end_late_and_the_next_one_is_refused(self):
        """§15: "A private act may start or finish late after its check". Its own check is the last thing before it."""
        cipher = crypto.AESGCM
        for paused in ("before the act", "during the act"):
            now, acts = [100.0], []

            class Slow:
                def __init__(self, key):
                    self.cipher = cipher(key)

                def decrypt(self, *args):
                    if paused == "before the act":
                        now[0] = 161.0
                    text = self.cipher.decrypt(*args)
                    now[0] = 161.0
                    acts.append(text)
                    return text

            with self.subTest(paused=paused):
                cache, key = crypto.KeyCache(clock=lambda: now[0]), crypto.new_key()
                sealed = crypto.seal(key, "tenant", "unit", "payload", b"synthetic")
                with cache.attempt() as work, mock.patch.object(crypto, "AESGCM", Slow):
                    work.check()
                    now[0] = 159.0
                    self.assertEqual(self.passed(crypto.open_sealed, key, "tenant", "unit", "payload", sealed), b"synthetic")
                    self.refused(crypto.open_sealed, key, "tenant", "unit", "payload", sealed)
                    self.refused(crypto.seal, key, "tenant", "unit", "payload", b"synthetic")
                self.assertEqual(acts, [b"synthetic"])

    def test_T180_U9_the_archive_keys_need_no_time_and_an_ordinary_key_beside_them_does(self):
        """§15: the acts on an archive's keys pass the time gate with the time over and with the clock unreadable."""
        ref, key, now = self.kms.create_scope_key(), crypto.new_key(), [100.0]
        wrapped = self.kms.wrap(ref, key, b"context")
        recovery = x25519.Identity.generate()

        for state, at in (("in time", 159.0), ("expired", 160.0), ("unreadable", math.inf)):       # as process.elapsed
            now[0] = 100.0
            cache = crypto.KeyCache(clock=lambda: now[0])
            with self.subTest(state=state), cache.attempt() as work:
                work.check()
                now[0] = at
                exported = self.passed(self.kms.export_scope_keys, [ref])
                part = self.passed(archive._encrypt_bytes, json.dumps(exported).encode(), str(recovery.to_public()))
                opened = json.loads(pyrage.decrypt(part, [recovery]))
                self.assertEqual(opened, exported)
                fresh = crypto.LocalKeyStore(os.path.join(self.keydir, new_id()))       # a restore's, or an upgrade image's
                self.passed(fresh.import_scope_keys, opened)
                for store in (self.kms, fresh):
                    if state == "in time":
                        self.assertEqual(store.unwrap(ref, wrapped, b"context"), key)
                    else:
                        self.refused(store.unwrap, ref, wrapped, b"context")
            self.assertEqual(fresh.export_scope_keys([ref]), exported)

    def test_p55b_a_held_key_shortens_the_work_that_takes_it(self):
        now = [100.0]
        cache = crypto.KeyCache(clock=lambda: now[0])
        txn = mock.Mock(_committer=mock.Mock(key_cache=cache), _unit_keys={"unit": (b"k" * 32, 80.0)})
        with cache.attempt() as attempt:
            self.assertEqual(Txn.unit_key(txn, "unit", "scope"), b"k" * 32)
            self.assertEqual(attempt.started, 80.0)
            now[0] = 140.0
            self.refused(Txn.unit_key, txn, "unit", "scope")

    def test_p55_an_unreadable_clock_refuses_before_the_request_and_on_its_return(self):
        now, calls = [math.inf], []
        cache = crypto.KeyCache(clock=lambda: now[0])
        self.refused(cache.get, "k1", 1, "unit-a", self.slow(0, now, calls))
        self.assertEqual(calls, [])
        now[0] = 0.0
        self.refused(cache.get, "k1", 1, "unit-a", self.slow(math.inf, now, calls))
        self.assertEqual((calls, cache._entries), ([0.0], {}))
        now[0] = 1.0
        cache.get("k1", 1, "unit-a", self.slow(0, now, calls))
        now[0] = math.inf
        self.refused(cache.get, "k1", 1, "unit-a", self.slow(0, now, calls))        # nor is a hit handed out
        self.assertFalse(cache.holds("k1", 1))
        with mock.patch.object(process.time, "clock_gettime", side_effect=OSError):
            self.assertEqual(process.elapsed(), math.inf)
        with mock.patch.object(process.time, "clock_gettime", side_effect={time.CLOCK_BOOTTIME: 7.0}.get):
            self.assertEqual(process.elapsed(), 7.0)                                # the clock that counts sleep

    def test_p55_the_acts_of_one_attempt_share_the_earliest_time(self):
        now, calls = [0.0], []
        cache = crypto.KeyCache(clock=lambda: now[0])
        cache.get("old", 1, "unit-a", self.slow(0, now, calls))
        now[0] = 20.0
        with cache.attempt():
            self.assertEqual(cache.get_with_time("new", 1, "unit-b", self.slow(5, now, calls))[1], 20.0)
            now[0] = 30.0
            with cache.attempt():                           # an inner scope is the same attempt
                self.assertEqual(cache.get_with_time("old", 1, "unit-a", self.fail)[1], 0.0)
            now[0] = 59.9                                   # nor does the attempt ask anew: that would give it nothing
            for name, unit in (("new", "unit-b"), ("old", "unit-a")):
                self.assertEqual(cache.get_with_time(name, 1, unit, self.fail)[1], 0.0)
            now[0] = 60.0
            self.refused(cache.get, "new", 1, "unit-b", self.fail)
            self.refused(cache.get, "third", 1, "unit-c", self.fail)
        self.assertEqual(cache.get_with_time("new", 1, "unit-b", self.fail)[1], 20.0)       # another attempt
        self.assertEqual(calls, [0.0, 20.0])

    def test_p55_a_live_copy_serves_until_its_end_without_the_kms(self):
        now = [0.0]
        cache = crypto.KeyCache(clock=lambda: now[0])
        cache.get("k1", 1, "unit-a", lambda: b"k" * 32)

        def down():
            raise crypto.KmsUnavailable("down")

        now[0] = 59.9
        try:
            served = cache.get("k1", 1, "unit-a", down)
        except crypto.KmsUnavailable:
            served = None
        self.assertEqual(served, b"k" * 32)
        now[0] = 60.0
        with self.assertRaises(crypto.KmsUnavailable):
            cache.get("k1", 1, "unit-a", down)

    def test_p55_a_new_key_and_an_unkept_one_have_the_same_time(self):
        """Making a key begins an attempt too, and the wait for its wrap is checked. So is an unwrap that is not kept."""
        now, owner, scope = [100.0], self.ids["owner"], self.ids["scope"]
        saved, wrap, unwrap = self.committer.key_cache, self.kms.wrap, self.kms.unwrap
        self.committer.key_cache = crypto.KeyCache(clock=lambda: now[0])
        self.addCleanup(setattr, self.committer, "key_cache", saved)

        def after(act, seconds):
            def late(*args):
                now[0] += seconds
                return act(*args)
            return late

        def commit(apply):
            return self.committer.commit(principal=owner, request_id=new_id(), operation="capture_direct", logical_args={},
                                         result_scope=scope, authorize=allow, apply=apply)

        def note(txn):
            write_note(txn, owner=owner, scope=scope, marker="p55")
            return {}

        counts = "SELECT (SELECT count(*) FROM canonical.event), (SELECT count(*) FROM canonical.key_inventory)"
        before = self.sql(counts)
        with mock.patch.object(self.kms, "wrap", after(wrap, 60)):
            self.refused(commit, note)
        self.assertEqual(self.sql(counts), before)
        now[0] = 1000.0
        seen = []

        def timed(txn):
            unit = new_id()
            txn.unit_key(unit, scope)
            seen.append(txn._unit_keys[unit][-1])
            return {}

        with mock.patch.object(self.kms, "wrap", after(wrap, 20)):
            commit(timed)
        self.assertEqual(seen, [1000.0])
        row, = self.sql("SELECT key_id, key_version, subject_ref, wrapped_key, scope_key_ref FROM canonical.key_inventory"
                        " WHERE key_kind = 'unit_data' LIMIT 1")
        args = (*row[:3], bytes(row[3]), row[4])
        now[0] = 2000.0
        with mock.patch.object(self.kms, "unwrap", after(unwrap, 20)):
            self.assertEqual(self.committer.unwrap_with_time(*args, cache=False)[1], 2000.0)
        with mock.patch.object(self.kms, "unwrap", after(unwrap, 60)):
            self.refused(self.committer.unwrap_with_time, *args, cache=False)


class ReviewRepairs(TenantCase):
    """Discriminating tests for the findings of the increment 1 review (F-I1-01 to F-I1-09)."""

    def commit(self, rid, *, authorize=allow, apply=None, args=None, result_id=None):
        owner, scope = self.ids["owner"], self.ids["scope"]
        return self.committer.commit(
            principal=owner, request_id=rid, operation="capture_direct",
            logical_args=args if args is not None else {"text": rid}, result_scope=scope,
            authorize=authorize, result_id=result_id,
            apply=apply or (lambda t: write_note(t, owner=owner, scope=scope, marker=rid)))

    def test_f01_no_unkeyed_argument_digest(self):
        from upms import canonical
        text = "one of two guessable texts"
        rid = new_id()
        self.commit(rid, args={"text": text})
        r_ref = ref(self.committer, self.ids["owner"], rid)
        stored = bytes(self.sql("SELECT request_digest FROM canonical.idempotency WHERE request_ref = %s",
                                (r_ref,))[0][0])
        guess = canonical.argument_digest("capture_direct", {"text": text})
        self.assertNotEqual(stored, guess)
        dump = self.sql("SELECT string_agg(encode(request_digest, 'hex'), '|') FROM canonical.idempotency")[0][0]
        self.assertNotIn(guess.hex(), dump)
        # The stored value depends on the tenant's key, not on the arguments alone.
        from upms.committer import request_digest
        self.assertEqual(stored, request_digest(self.request_key, r_ref, guess))
        self.assertNotEqual(stored, request_digest(b"x" * 32, r_ref, guess))
        # Nor is the plaintext request_id stored: the row is keyed by the keyed reference.
        dump = self.sql("SELECT string_agg(row_to_json(i)::text, '|') FROM canonical.idempotency i")[0][0]
        self.assertNotIn(rid, dump)

    def test_p67_late_key_reply_is_rejected_without_a_retry(self):
        scope, cache = self.ids["scope"], self.committer.key_cache
        for cached in (True, False):
            with self.subTest(cached=cached):
                obtain = (lambda unwrap: cache.get_with_time("shared", 1, scope, unwrap)) if cached else (
                    lambda unwrap: cache.unwrap_uncached(scope, unwrap))
                committed = []

                def cross_barrier():
                    self.assertFalse(committed, "an old unwrap must never submit again")
                    committed.append(self.committer.internal(lambda txn: release.fence(txn, [scope])).cutoff)
                    return b"o" * 32

                with self.assertRaises(UpmsError) as refused:
                    obtain(cross_barrier)
                self.assertEqual(refused.exception.to_dict(),
                                 {"error": "payload_unavailable", "reason": "key"})
                self.assertTrue(committed)
                self.assertFalse(cache.holds("shared", 1), "the late reply must not install a key")
                fresh = mock.Mock(return_value=b"n" * 32)
                self.assertEqual(obtain(fresh)[0], b"n" * 32)
                fresh.assert_called_once()
                cache.drop_subject(scope)

    def test_p67_an_opening_crossing_the_barrier_cannot_feed_a_second_act(self):
        scope, cache = self.ids["scope"], self.committer.key_cache
        key = b"k" * 32
        sealed = crypto.seal(key, self.tenant, scope, "fixture", b"synthetic input")
        decrypt = crypto.open_sealed

        class Opened:
            def __init__(self, raw):
                self.raw = raw

        for cut in ("waiting_for_key", "opening", "making"):
            with self.subTest(cut=cut):
                fired, retained = [], []

                def cross(at):
                    if cut == at:
                        self.committer.internal(lambda txn: release.fence(txn, [scope]))
                        fired.append(at)

                def lease():
                    cross("waiting_for_key")
                    return lexical.Lease(key, math.inf)

                def opening(*args):
                    copy = Opened(decrypt(*args))
                    retained.append(weakref(copy))
                    cross("opening")
                    return copy

                decoded = []

                def make(copy):
                    decoded.append(len(copy.raw))
                    made = Opened(copy.raw)
                    retained.append(weakref(made))
                    cross("making")
                    return made

                with cache.reading():
                    with mock.patch.object(crypto, "open_sealed", side_effect=opening) as opened:
                        with self.assertRaises(crypto.KeyWithdrawn):
                            lexical.open_copy(lease, cache.clock, self.tenant, scope, "fixture", sealed, make)
                        self.assertEqual(opened.call_count, int(cut != "waiting_for_key"))
                    with self.assertRaises(crypto.KeyWithdrawn):
                        lexical.open_copy(lease, cache.clock, self.tenant, scope, "fixture", sealed, make)
                self.assertEqual(fired, [cut])
                self.assertEqual(decoded, [15] if cut == "making" else [])
                self.assertEqual(len(retained), {"waiting_for_key": 0, "opening": 1, "making": 2}[cut])
                self.assertTrue(all(copy() is None for copy in retained), "late copies must be discarded")
                with cache.reading():
                    self.assertEqual(lexical.open_copy(lambda: lexical.Lease(key, math.inf), cache.clock,
                                                       self.tenant, scope, "fixture", sealed, len), 15)

    def test_p72_closed_cache_ends_the_snapshot_check(self):
        cache = crypto.KeyCache(clock=lambda: 0.0)
        with cache.reading():
            crypto.check_read("fixture")
            cache.close()
            with self.assertRaises(crypto.KeyWithdrawn):
                crypto.check_read("fixture")

    def test_p72_cache_floor_waits_for_the_original_writer(self):
        from upms import committer as writer

        c, scope = self.committer, self.ids["scope"]
        primary = c._connection()
        native = writer.connect
        self.enterContext(mock.patch.object(c, "segment_cache", mock.Mock()))
        for committed in (False, True):
            with self.subTest(committed=committed):
                checking, epoch_read = Event(), Event()
                before, = self.sql("SELECT barrier_epoch FROM canonical.epoch WHERE scope_id=%s", (scope,))[0]
                c.segment_cache.reset_mock()

                @contextmanager
                def lost_reply():
                    primary.execute("BEGIN")
                    yield
                    raise psycopg.OperationalError("fixture lost the commit reply")

                def check(*args, **kwargs):
                    conn = native(*args, **kwargs)
                    execute = conn.execute

                    def observe(query, *params, **options):
                        if query.startswith("SELECT scope_id,barrier_epoch"):
                            epoch_read.set()
                        return execute(query, *params, **options)

                    conn.execute = observe
                    checking.set()
                    return conn

                with (mock.patch.object(primary, "transaction", lost_reply),
                      mock.patch.object(writer, "connect", side_effect=check),
                      ThreadPoolExecutor(max_workers=1) as pool):
                    waiting = pool.submit(c.internal, lambda txn: release.fence(txn, [scope]))
                    try:
                        self.assertTrue(checking.wait(5))
                        self.assertFalse(epoch_read.wait(0.3), "epoch was read while the original cut was unresolved")
                    finally:
                        primary.execute("COMMIT" if committed else "ROLLBACK")
                    with self.assertRaisesRegex(psycopg.OperationalError, "fixture lost"):
                        waiting.result(5)
                c.segment_cache.reconcile.assert_called_once_with(scope, before + 1, before + int(committed))

    def test_f02_transaction_copy_expires(self):
        now = [0.0]
        owner, scope = self.ids["owner"], self.ids["scope"]
        rid = new_id()
        self.commit(rid)                                          # creates a unit key
        rev = self.sql("SELECT revision_id FROM canonical.event ORDER BY commit_position DESC LIMIT 1")[0][0]
        saved = self.committer.key_cache
        self.committer.key_cache = crypto.KeyCache(clock=lambda: now[0])

        def reuse_after_expiry(t):
            t.unit_key(rev, scope)                                # unwrap at time 0
            self.kms.available = False                            # the KMS revokes access
            now[0] = 61.0
            t.unit_key(rev, scope)                                # must not reuse the 0 s copy
            return {}

        try:
            with self.assertRaises(UpmsError) as e:
                self.commit(new_id(), apply=reuse_after_expiry)
            self.assertEqual(e.exception.code, "payload_unavailable")
        finally:
            self.kms.available = True
            self.committer.key_cache = saved

    def test_f03_runtime_role_checks_schema(self):
        from upms.db import migrate
        with psycopg.connect(self.core_dsn) as c:
            migrate.require_current(c)                            # as upms_core
        self.sql("INSERT INTO upms_migration.record (version, name, digest, state)"
                 " VALUES (99, 'future', 'x', 'applied')")
        try:
            with self.assertRaises(UpmsError) as e:
                Committer(self.core_dsn, self.tenant, self.kms, self.request_key).acquire()
            self.assertEqual(e.exception.code, "schema_unsupported")
        finally:
            self.sql("DELETE FROM upms_migration.record WHERE version = 99")

    def test_f04_replay_is_authorized_first(self):
        rid, ran = new_id(), []
        first = self.commit(rid)

        def withdrawn(t):
            ran.append(1)
            raise UpmsError("forbidden")

        with self.assertRaises(UpmsError) as e:
            self.commit(rid, authorize=withdrawn)
        self.assertEqual((e.exception.code, ran), ("forbidden", [1]))
        again = self.commit(rid)                                  # the stored result is untouched
        self.assertEqual((again.replayed, again.result), (True, first.result))

    def test_f04_new_request_refused_by_authorization_is_void(self):
        r = self.commit(new_id(), authorize=lambda t: (_ for _ in ()).throw(UpmsError("forbidden")))
        self.assertEqual((r.outcome, r.result), ("void", {"error": "forbidden"}))

    def test_f05_preallocated_result_identity(self):
        rid_ok, rid_void = new_id(), new_id()
        ok = self.commit(new_id(), result_id=rid_ok)
        self.assertEqual(ok.result_id, rid_ok)

        def refuse(t):
            raise UpmsError("revision_conflict")

        void = self.commit(new_id(), apply=refuse, result_id=rid_void)
        self.assertEqual((void.outcome, void.result_id), ("void", rid_void))
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.result_record WHERE result_id IN (%s, %s)",
                                  (rid_ok, rid_void))[0][0], 2)

    def test_f06_pending_and_unknown_outcomes_are_not_stored(self):
        for code in ("barrier_deadline_failed", "recovery_log_unavailable", "replica_unavailable",
                     "disk_reserve", "payload_unavailable"):
            with self.subTest(code=code):
                rid = new_id()

                def pending(t, code=code):
                    raise UpmsError(code)

                with self.assertRaises(UpmsError):
                    self.commit(rid, apply=pending)
                self.assertEqual(self.sql("SELECT count(*) FROM canonical.idempotency WHERE request_ref = %s",
                                          (ref(self.committer, self.ids["owner"], rid),))[0][0], 0)
                self.assertEqual(self.commit(rid).outcome, "committed")   # the retry can complete

    def test_f09_deleted_result_content_keeps_its_receipt(self):
        rid = new_id()

        def refuse(t):
            raise UpmsError("preview_changed", fresh_preview="protected preview text")

        r = self.commit(rid, apply=refuse)
        self.sql("UPDATE canonical.result_record SET sealed = NULL WHERE result_id = %s", (r.result_id,))
        again = self.commit(rid, apply=refuse)
        self.assertEqual(again.result, {"outcome": "void", "error": "preview_changed",
                                        "result_content_deleted": r.result_id})


class RecordKinds(TenantCase):
    """Every record kind of §5.3 has its common record row and its subtype row (F-I1-07)."""

    def test_each_kind_constructs(self):
        owner, scope = self.ids["owner"], self.ids["scope"]
        made = {}

        def build(t):
            def rec(kind):
                rev = new_id()
                t.insert("record", {"revision_id": rev, "logical_id": rev, "kind": kind,
                                    "home_scope": scope, "owner": owner, "schema_version": 1,
                                    "source_classes": ["A"]})
                made[kind] = rev
                return rev
            ev = write_note(t, owner=owner, scope=scope, marker="kinds")["revision_id"]
            made["event"] = ev
            t.insert("span", {"revision_id": ev, "span_no": 0, "byte_start": 0, "byte_end": 5,
                              "source_class": "A", "language": "en"})
            t.insert("rendering", {"revision_id": rec("rendering"), "of_revision": ev, "of_span": 0,
                                   "sealed": t.seal(made["rendering"], scope, "rendering", {})})
            key_id = new_id()          # a coordination key must name a registry entry (13a)
            t.insert("key_registry_entry", {"key_id": key_id, "revision_id": rec("key_registry_entry"),
                                            "scope": scope, "identifier_hmac": b"h" * 16,
                                            "sealed": t.seal(made["key_registry_entry"], scope, "k", {})})
            t.insert("coordination", {"revision_id": rec("coordination"), "coord_kind": "blocker",
                                      "key_ref": key_id, "author": owner, "scope": scope, "status": "open",
                                      "sealed": t.seal(made["coordination"], scope, "coordination", {})})
            t.insert("control", {"revision_id": rec("control"), "control_kind": "suppression",
                                 "target_refs": [ev], "state": "applied"})
            m = new_id()
            t.insert("input_manifest", {"manifest_id": m, "processor_identity": "lingua",
                                        "input_revisions": [ev], "versions": {}, "snapshot_position": 1,
                                        "input_coverage": {}})
            t.insert("processing", {"revision_id": rec("processing"), "processing_kind": "language_tags",
                                    "invoker": owner, "input_manifest_ref": m, "program_version": "1",
                                    "configuration_ref": "c", "outcome": "completed",
                                    "started_at": t.committed_at})
            t.insert("release", {"release_id": rec("release"), "principal": owner,
                                 "operation": "recall", "released_revisions": [ev]})
            return {}

        self.committer.commit(principal=owner, request_id=new_id(), operation="test_kinds",
                              logical_args={}, result_scope=scope, authorize=allow, apply=build)
        kinds = dict(self.sql("SELECT kind, count(*) FROM canonical.record WHERE revision_id = ANY(%s)"
                              " GROUP BY kind", (list(made.values()),)))
        self.assertEqual(set(kinds), {"event", "rendering", "coordination", "key_registry_entry",
                                      "control", "processing", "release"})

    def test_release_needs_its_record_row(self):
        with self.assertRaises(psycopg.errors.ForeignKeyViolation):
            self.sql("INSERT INTO canonical.release (release_id, tenant_id, commit_position, committed_at,"
                     " principal, operation) VALUES ('orphan', %s, 1, now(), 'p', 'recall')", (self.tenant,))
