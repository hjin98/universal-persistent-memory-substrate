"""Log-first operations (D4 §14.2 steps 1-4 and start-up step d; F-I2-02 to F-I2-08; SC-I2-01 interim)."""
from __future__ import annotations

import os
import tempfile
import unittest
from contextlib import contextmanager
from functools import partial
from itertools import product
from types import SimpleNamespace
from unittest import mock

from upms import archive_ops, backup, capture, crypto, daemon, lifecycle, logged, recovery_log as rl, restore
from upms.errors import UpmsError
from upms.ids import new_id
from upms.logged import LoggedOperations, PermissionRevision

from .base import TenantCase
from .test_recovery_log import Unavailable, local_fault

KEY = b"L" * 32
OPEN = [{"who": "owner", "rights": "rwcm"}, {"who": "other", "rights": "r---"}]
CLOSED = [{"who": "owner", "rights": "rwcm"}, {"who": "other", "rights": "----"}]


class LogCase(TenantCase):
    # One recovery log per tenant, as in production: positions never repeat.
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        d = tempfile.mkdtemp(prefix="upmslog")
        cls.local = rl.FileLogCopy(os.path.join(d, "local.log"))
        cls.offfile = rl.FileLogCopy(os.path.join(d, "offsite.log"))
        cls.off = Unavailable(cls.offfile)
        cls.off.up = True
        cls.log = rl.RecoveryLog(KEY, cls.local, cls.off)
        cls.ops = cls.new_ops()

    @classmethod
    def new_ops(cls):
        """A fresh operations object over the same log and store, as after a restart."""
        return LoggedOperations(cls.committer, cls.log, {"permission_revision": PermissionRevision()})

    def setUp(self):
        self.off.up = True
        self.start = self.log.head

    def revision(self) -> int:
        return self.sql("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id = %s",
                        (self.ids["scope"],))[0][0]

    def args(self, entries=OPEN, expected=None):
        return {"scope_id": self.ids["scope"], "entries": entries,
                "expected_revision": self.revision() if expected is None else expected}

    def set_perms(self, rid, args=None, principal=None, ops=None):
        return (ops or self.ops).run(principal=principal or self.ids["owner"], request_id=rid,
                                     operation="permission_revision", args=args or self.args())

    def kinds(self):
        """This test's entries, with positions relative to its first."""
        return [(e.body["kind"], e.body["decides"] - self.start if "decides" in e.body else None)
                for e in self.log.entries()[self.start:]]

    def idem(self, rid, principal=None):
        b = self.committer.binding(principal or self.ids["owner"], rid, "permission_revision", {})
        return self.sql("SELECT outcome, log_position FROM canonical.idempotency WHERE request_ref = %s",
                        (bytes.fromhex(b["request_ref"]),))


class Logged(LogCase):
    def test_log_first_then_canonical_then_decision(self):
        rid, args = new_id(), self.args()
        r = self.set_perms(rid, args)
        self.assertEqual(r.outcome, "committed")
        self.assertEqual(self.kinds(), [("permission_revision", None), ("commit", 1)])
        self.assertEqual(self.local.raw(), self.offfile.raw())
        self.assertEqual(self.idem(rid), [("committed", self.start + 1)])
        d = self.log.entries()[self.start + 1].body
        self.assertEqual((d["canonical_position"], d["result_ref"], d["created"]),
                         (r.position, r.result_id, [r.result["control_id"]]))
        again = self.set_perms(rid, args)
        self.assertTrue(again.replayed)
        self.assertEqual(self.log.head, self.start + 2)          # no new entry for a stored request

    def test_offsite_outage_is_pending_then_completes(self):
        rid, before, args = new_id(), self.revision(), self.args()
        self.off.up = False
        for _ in range(2):
            with self.assertRaises(UpmsError) as e:
                self.set_perms(rid, args)
            self.assertEqual((e.exception.code, e.exception.fields), ("recovery_log_unavailable",
                                                                      {"pending": True, "request_id": rid}))
        self.assertEqual(self.revision(), before)
        self.assertEqual(self.kinds(), [("permission_revision", None)])   # one entry, not two
        self.off.up = True
        r = self.set_perms(rid, args)
        self.assertEqual((r.outcome, self.revision()), ("committed", before + 1))
        self.assertEqual(self.kinds(), [("permission_revision", None), ("commit", 1)])

    def test_decision_pending_is_not_acknowledged(self):
        rid, args = new_id(), self.args()
        real_append = self.log.append

        def append(body, **kw):
            if body["kind"] == "commit":
                self.off.up = False
            return real_append(body, **kw)

        with mock.patch.object(self.log, "append", side_effect=append):
            with self.assertRaises(UpmsError) as e:
                self.set_perms(rid, args)
            self.assertEqual(e.exception.code, "recovery_log_unavailable")
            with self.assertRaises(UpmsError):                 # still pending: decision not off-site
                self.set_perms(rid, args)
        self.off.up = True
        r = self.set_perms(rid, args)
        self.assertTrue(r.replayed)
        self.assertEqual(self.local.raw(), self.offfile.raw())

    def test_p55b_a_slow_log_ends_the_request_but_not_the_entry(self):
        """D4 §15 (Amendment 15): an entry is resolved from the log and the store alone, so its work has a time of its
        own, and so has the reply that is made of its result. A decision that waits past that time is recorded all the
        same: it states what happened. The reply then names the outcome, and a repeat gives the result (U8)."""
        for number, slowed in ((1, "the entry"), (2, "the decision")):
            with self.subTest(slowed), self.timed_log() as (now, cache), cache.attempt() as request:
                self.start, rid, args, appended = self.log.head, new_id(), self.args(), []

                def pause(point, number=number, appended=appended, now=now):
                    if point == "log.before_local_append":
                        appended.append(point)
                    if (point, len(appended)) == (("log.after_local_append" if number == 1 else "log.before_local_append"),
                                                  number):
                        now[0] += 61

                request.check()                                         # the request used a key before its entry
                with mock.patch.object(self.log, "hook", pause):
                    try:
                        done = self.set_perms(rid, args).outcome
                    except UpmsError as error:
                        done = error.to_dict()
                late = {"error": "payload_unavailable", "reason": "key_deadline", "request_id": rid,
                        "outcome": "committed", "result_available": False}
                self.assertEqual((done, self.kinds()), ("committed" if number == 1 else late,
                                                        [("permission_revision", None), ("commit", 1)]))
                with cache.attempt(crypto.Attempt(cache.clock)):
                    again = self.set_perms(rid, args)
                self.assertEqual((again.outcome, again.replayed, self.log.head), ("committed", True, self.start + 2))

    @contextmanager
    def timed_log(self):
        now = [100.0]
        cache = crypto.KeyCache(clock=lambda: now[0])
        with mock.patch.object(self.committer, "key_cache", cache):
            yield now, cache

    def test_p55c_U2_an_entry_is_accepted_only_in_the_time_of_what_it_holds(self):
        """D4 §15 (Amendment 15): the time ends after the last look of the caller and before the log accepts. Nothing is
        there then, and the request is free (U8). Accepted in time, the entry stands and has its one effect."""
        write = self.log.local.append
        for cut in ("before", "after"):
            with self.subTest(cut), self.timed_log() as (now, cache):
                rid, before = new_id(), self.revision()
                args, self.start = self.args(expected=before), self.log.head

                def pause(point, now=now):
                    now[0] += 60 * (point == "log.before_local_append")

                def slow(*entry, now=now):
                    write(*entry)
                    now[0] += 60 * (self.log.head == self.start)

                with cache.attempt() as request, mock.patch.object(*(
                        (self.log, "hook", pause) if cut == "before" else (self.log.local, "append", slow))):
                    request.check()
                    if cut == "after":
                        self.assertEqual(self.set_perms(rid, args).outcome, "committed")
                    else:
                        with self.assertRaises(UpmsError) as late:
                            self.set_perms(rid, args)
                        self.assertEqual(late.exception.to_dict(), {"error": "payload_unavailable", "reason": "key_deadline"})
                        self.assertEqual((self.log.head, self.idem(rid), self.revision()), (self.start, [], before))
                again = self.set_perms(rid, self.args(CLOSED, before) if cut == "before" else args)
                self.assertEqual((again.outcome, again.replayed), ("committed", cut == "after"))
                self.assertEqual((self.revision(), self.kinds()),
                                 (before + 1, [("permission_revision", None), ("commit", 1)]))

    def test_p55c_a_kept_entry_ends_with_the_time_of_what_it_holds(self):
        """D4 §15: "Sealing, verification and committing an intermediate staging record renew nothing." The body of an
        entry that waits for its repeat is such a record. A repeat that comes too late makes it anew."""
        prepare = PermissionRevision.prepare

        def keyed(handler, *args):
            crypto.check()
            return prepare(handler, *args)

        for waited, made in ((40, 1), (46, 2), (61, 2)):         # 45 s: a copy with less than 15 s left is not taken
            with self.subTest(waited=waited), self.timed_log() as (now, cache), \
                    mock.patch.object(rl, "INLINE_OPERATION_BYTES", 256), mock.patch.object(rl, "PART_BYTES", 64), \
                    mock.patch.object(PermissionRevision, "prepare", autospec=True, side_effect=keyed) as prepared:
                rid, args = new_id(), self.args()
                with self.failing_append("permission_revision", written=False), self.assertRaises(UpmsError):
                    self.set_perms(rid, args)
                began = now[0]
                now[0] += waited
                with cache.attempt() as request:
                    seen, resolve = [], self.ops._resolve
                    with mock.patch.object(self.ops, "_resolve", side_effect=lambda *a, **k: (
                            seen.append(request.started), resolve(*a, **k))[1]):
                        self.assertEqual(self.set_perms(rid, args).outcome, "committed")
                self.assertEqual((prepared.call_count, seen[-1]), (made, began if made == 1 else now[0]))
                self.assertEqual(self.log._attempts, {})

    def test_f07_refusals_before_logging(self):
        head = self.log.head
        stale = self.set_perms(new_id(), args=self.args(expected=self.revision() + 5))
        self.assertEqual(stale.result["error"], "revision_conflict")
        other = self.set_perms(new_id(), principal=self.ids["services"]["cli"])
        self.assertEqual(other.result, {"error": "forbidden"})
        with self.assertRaises(ValueError):
            self.set_perms("")
        self.assertEqual(self.log.head, head)                     # nothing logged for any of them

    def test_f06_only_closed_content_free_state_is_logged(self):
        head = self.log.head
        marker = "private payload " + new_id()
        bad = self.args()
        bad["entries"] = [{"who": "owner", "rights": "rwcm", "note": marker}]
        r = self.set_perms(new_id(), args=bad)
        self.assertEqual(r.result, {"error": "plan_invalid", "reason": "permission_entries"})
        extra = {**self.args(), "comment": marker}
        self.assertEqual(self.set_perms(new_id(), args=extra).result["error"], "plan_invalid")
        self.assertEqual(self.log.head, head)
        self.set_perms(new_id())
        for copy in (self.local, self.offfile):
            self.assertNotIn(marker.encode(), copy.raw())

    def test_f03_changed_arguments_while_pending(self):
        rid, args = new_id(), self.args(OPEN)
        self.off.up = False
        with self.assertRaises(UpmsError):
            self.set_perms(rid, args)
        head = self.log.head
        with self.assertRaises(UpmsError) as e:
            self.set_perms(rid, {**args, "entries": CLOSED})
        self.assertEqual(e.exception.code, "idempotency_conflict")
        self.assertEqual(self.log.head, head)                     # no second entry
        self.off.up = True
        self.assertEqual(self.set_perms(rid, args).outcome, "committed")

    def test_i3_01_malformed_retry_cannot_take_a_pending_identity(self):
        rid, args = new_id(), self.args(OPEN)
        self.off.up = False
        with self.assertRaises(UpmsError):
            self.set_perms(rid, args)                             # pending, no canonical row
        bad = {**args, "entries": [{"who": "owner", "rights": "rwcm", "note": "x"}]}
        with self.assertRaises(UpmsError) as e:
            self.set_perms(rid, bad)
        self.assertEqual(e.exception.code, "idempotency_conflict")
        self.assertEqual(self.idem(rid), [])                      # nothing stored under the reference
        self.off.up = True
        restarted = self.new_ops()
        self.assertEqual(restarted.resolve_unresolved(), [(self.start + 1, "committed")])

    def test_i4_01_other_operation_cannot_take_a_pending_identity(self):
        rid, args = new_id(), self.args(OPEN)
        self.off.up = False
        with self.assertRaises(UpmsError):
            self.set_perms(rid, args)                             # pending permission request R
        with self.assertRaises(UpmsError) as e:                   # a capture-like call reusing R
            self.committer.commit(principal=self.ids["owner"], request_id=rid, operation="capture_direct",
                                  logical_args={"text": "x"}, result_scope=self.ids["scope"],
                                  authorize=lambda t: None, apply=lambda t: {})
        self.assertEqual(e.exception.code, "idempotency_conflict")
        self.off.up = True
        self.assertEqual(self.new_ops().resolve_unresolved(), [(self.start + 1, "committed")])

    def test_i5_01_refused_call_cannot_take_a_pending_identity(self):
        rid, args = new_id(), self.args(OPEN)
        self.off.up = False
        with self.assertRaises(UpmsError):
            self.set_perms(rid, args)                             # pending permission request R

        def refuse(t):
            raise UpmsError("not_found_or_unauthorized")

        with self.assertRaises(UpmsError) as e:                   # a call refused at authorization
            self.committer.commit(principal=self.ids["owner"], request_id=rid, operation="capture_direct",
                                  logical_args={"scope": "absent"}, result_scope=self.ids["scope"],
                                  authorize=refuse, apply=lambda t: {})
        self.assertEqual(e.exception.code, "idempotency_conflict")
        self.assertEqual(self.idem(rid), [])
        self.off.up = True
        self.assertEqual(self.new_ops().resolve_unresolved(), [(self.start + 1, "committed")])

    def test_i5_01_admission_and_a_racing_claim(self):
        # A non-logged claim that lands between the logged request's prepare and its append:
        # the admission re-check finds the stored row and does not append a conflicting entry.
        import upms.logged as logged_module
        rid, args = new_id(), self.args(OPEN)
        real_now, raced = logged_module._now, []

        def now_then_race():
            # _now() runs after prepare's read transaction and before admission: the race window.
            if not raced:
                raced.append(1)
                self.committer.commit(principal=self.ids["owner"], request_id=rid, operation="capture_direct",
                                      logical_args={"x": 1}, result_scope=self.ids["scope"],
                                      authorize=lambda t: None, apply=lambda t: {"raced": True})
            return real_now()

        head = self.log.head
        with mock.patch.object(logged_module, "_now", now_then_race):
            with self.assertRaises(UpmsError) as e:
                self.set_perms(rid, args)
        self.assertTrue(raced)
        self.assertEqual(e.exception.code, "idempotency_conflict")
        self.assertEqual(self.log.head, head)                     # no stranded operation entry

    def test_i4_02_uncertain_local_append_then_retry(self):
        real_append, calls = rl.FileLogCopy.append, []

        def local_fsync_fails(copy, position, framed):
            if copy is self.local and not calls:
                calls.append(1)
                real_append(copy, position, framed)               # bytes written...
                raise local_fault()                               # ...durability uncertain
            return real_append(copy, position, framed)

        rid, args = new_id(), self.args()
        with mock.patch.object(rl.FileLogCopy, "append", local_fsync_fails):
            with self.assertRaises(UpmsError) as refused:
                self.set_perms(rid, args)
            self.assertEqual(refused.exception.to_dict(),
                             {"error": "recovery_log_unavailable", "pending": True, "request_id": rid})
            r = self.set_perms(rid, args)                          # same-process retry completes
        self.assertEqual(r.outcome, "committed")
        self.assertEqual(self.kinds(), [("permission_revision", None), ("commit", 1)])
        self.assertEqual(self.local.raw(), self.offfile.raw())

    def test_RL1_i_a_retry_waits_until_an_uncertain_append_is_settled(self):
        """RL-1 (i) with Amendment 13 (D-225), D4 §6.2: a failed append of the entry or of its decision leaves one
        entry, one effect and one result, whether the bytes reached the disk or not."""
        real_append, real_sync = rl.FileLogCopy.append, rl.FileLogCopy.sync
        for failing, state, restarted in product(("permission_revision", "commit"), ("written", "torn", "absent"),
                                                 (False, True)):
            written = state == "written"
            with self.subTest(failing=failing, state=state, restarted=restarted):
                held, fired, attempts = [True], [], []

                def append(copy, position, framed, failing=failing, state=state):
                    if copy is self.local and held[0]:
                        attempts.append(position)
                        if rl.parse(KEY, framed).body["kind"] == failing:
                            if state == "written":
                                real_append(copy, position, framed)
                            elif state == "torn":
                                with open(copy.path, "ab") as file:
                                    file.write(framed[:-1])
                            fired.append(position)
                            raise local_fault()
                    return real_append(copy, position, framed)

                def sync(copy):
                    if copy is self.local and held[0]:
                        raise local_fault()
                    return real_sync(copy)

                rid, args, before, self.start = new_id(), self.args(), self.revision(), self.log.head
                decided = failing == "commit"
                with mock.patch.object(rl.FileLogCopy, "append", append), mock.patch.object(rl.FileLogCopy, "sync", sync):
                    for _ in range(3):                             # the first call, then two retries
                        with self.assertRaises(UpmsError) as refused:
                            self.set_perms(rid, args)
                        pending = {"pending": True, "request_id": rid} if decided else {}
                        self.assertEqual(refused.exception.to_dict(), {"error": "recovery_log_unavailable", **pending})
                        self.assertEqual(len(self.idem(rid)), int(decided))      # the refusal is no result
                        self.assertEqual(self.revision(), before + decided)
                        self.assertEqual(attempts[-1:], fired)                   # no retry wrote anything
                        self.assertEqual([len(copy.frames()) - self.start for copy in (self.local, self.offfile)],
                                         [decided + written, int(decided)])      # which copy holds which entry
                    held[0] = False
                    if restarted:                                  # as at a start of upmsd
                        rl.reconcile(KEY, self.local, self.offfile)
                        type(self).log = rl.RecoveryLog(KEY, self.local, self.off)
                        type(self).ops = self.new_ops()
                        self.ops.resolve_unresolved()
                    r = self.set_perms(rid, args)
                self.assertEqual((r.outcome, r.replayed), ("committed", decided or restarted and written))
                self.assertEqual(self.kinds(), [("permission_revision", None), ("commit", 1)])
                self.assertEqual((self.revision(), self.idem(rid)), (before + 1, [("committed", self.start + 1)]))
                self.assertEqual(self.set_perms(rid, args).result_id, r.result_id)
                self.assertEqual(self.local.raw(), self.offfile.raw())

    @contextmanager
    def failing_append(self, kind, *, written, number=None):
        """The local copy fails at the entry of this kind, and until ``held`` is empty it cannot be synchronized."""
        real_append, real_sync, held = rl.FileLogCopy.append, rl.FileLogCopy.sync, [True]

        def append(copy, position, framed):
            body = rl.parse(KEY, framed).body
            if copy is self.local and held and body["kind"] == kind and body.get("number") == number:
                if written:
                    real_append(copy, position, framed)
                raise local_fault()
            return real_append(copy, position, framed)

        def sync(copy):
            if copy is self.local and held:
                raise local_fault()
            return real_sync(copy)

        with mock.patch.object(rl.FileLogCopy, "append", append), mock.patch.object(rl.FileLogCopy, "sync", sync):
            yield held

    def test_GP43_01_no_other_call_takes_the_identity_of_an_uncertain_entry(self):
        """D4 §6.2 with Amendment 13 (D-225): until it is known whether the entry exists, nothing starts under its
        request identity. Other requests go on (RL-1 (a))."""
        def capture(rid):
            return self.committer.commit(principal=self.ids["owner"], request_id=rid, operation="capture_direct",
                                         logical_args={"text": "note"}, result_scope=self.ids["scope"],
                                         authorize=lambda txn: None, apply=lambda txn: {"applied": True})

        def no_disk(name):
            real = getattr(rl.FileLogCopy, name)

            def checked(*args):
                self.assertFalse(self.committer._commit_lock._is_owned(), "disk work under the commit lock")
                return real(*args)
            return mock.patch.object(rl.FileLogCopy, name, checked)

        for written in (True, False):
            with self.subTest(written=written):
                rid, args = new_id(), self.args()
                self.start, refusal = self.log.head, {"error": "recovery_log_unavailable"}
                with self.failing_append("permission_revision", written=written) as held:
                    with self.assertRaises(UpmsError):
                        self.set_perms(rid, args)
                    with no_disk("sync"), no_disk("frames"), no_disk("raw"):
                        for call in (lambda: capture(rid), lambda: self.ops.known(self.ids["owner"], rid)):
                            with self.assertRaises(UpmsError) as refused:
                                call()
                            self.assertEqual(refused.exception.to_dict(), refusal)
                        self.assertEqual(self.idem(rid), [])
                        self.assertEqual(capture(new_id()).result, {"applied": True})
                        held.clear()
                        # The disk is well again, and the other call is the first to come.
                        if written:
                            with self.assertRaises(UpmsError) as refused:
                                capture(rid)
                            self.assertEqual(refused.exception.code, "idempotency_conflict")
                            self.assertTrue(self.ops.known(self.ids["owner"], rid))
                        else:
                            self.assertFalse(self.ops.known(self.ids["owner"], rid))
                            self.assertEqual(capture(rid).result, {"applied": True})
                if written:
                    self.assertEqual(self.set_perms(rid, args).outcome, "committed")
                    self.assertEqual(self.kinds(), [("permission_revision", None), ("commit", 1)])
                else:
                    with self.assertRaises(UpmsError) as refused:
                        self.set_perms(rid, args)
                    self.assertEqual((refused.exception.code, self.kinds()), ("idempotency_conflict", []))

    def test_GP43_01_a_checkpoint_settles_the_log_as_any_other_call(self):
        """Its request is bound before its arguments are read, and it had a way of its own to the commit."""
        rid = new_id()

        def checkpoint():
            with self.assertRaises(UpmsError) as refused:
                capture.save_checkpoint(self.committer, None, principal=self.ids["owner"], session_id=None,
                                        request_id=rid, scope=self.ids["scope"], arguments={"unknown": 1})
            return refused.exception.to_dict()

        with self.failing_append("permission_revision", written=True) as held:
            with self.assertRaises(UpmsError):
                self.set_perms(rid)
            self.assertEqual(checkpoint(), {"error": "recovery_log_unavailable"})
            with mock.patch.object(self.committer, "require_free"):     # the append failed after the early check
                self.assertEqual(checkpoint(), {"error": "recovery_log_unavailable"})
                held.clear()
                self.assertEqual(checkpoint(), {"error": "idempotency_conflict"})
            self.assertEqual(checkpoint(), {"error": "idempotency_conflict"})
        self.assertEqual(self.idem(rid), [])
        self.ops.resolve_unresolved()                                   # the entry takes effect
        self.assertEqual(self.kinds(), [("permission_revision", None), ("commit", 1)])

    def test_GP43_02_a_repeat_goes_on_with_the_parts_that_are_there(self):
        for kind, number, written, between in ((rl.PART_KIND, 0, True, False), (rl.PART_KIND, 0, False, True),
                                               (rl.PART_KIND, 1, True, True), (rl.PART_KIND, 1, False, True),
                                               ("permission_revision", None, True, False),
                                               ("permission_revision", None, False, True)):
            with self.subTest(kind=kind, number=number, written=written, between=between):
                rid, args, self.start = new_id(), self.args(), self.log.head
                refusal = {"error": "recovery_log_unavailable"}
                with mock.patch.object(rl, "INLINE_OPERATION_BYTES", 256), mock.patch.object(rl, "PART_BYTES", 64):
                    with self.failing_append(kind, written=written, number=number) as held:
                        for _ in range(2):
                            with self.assertRaises(UpmsError) as refused:
                                self.set_perms(rid, args)
                            self.assertEqual(refused.exception.to_dict(), refusal)
                        held.clear()
                        with mock.patch.object(self.log, "entry", side_effect=local_fault()):
                            with self.assertRaises(UpmsError) as refused:
                                self.set_perms(rid, args)
                            self.assertEqual(refused.exception.to_dict(), refusal)
                        if between:                 # another request takes the place after the parts
                            with mock.patch.object(rl, "INLINE_OPERATION_BYTES", 4096):
                                self.assertEqual(self.set_perms(new_id(), self.args(CLOSED)).outcome, "committed")
                    r = self.set_perms(rid, args)
                bodies = [e.body for e in self.log.entries()[self.start:]]
                parts = [b for b in bodies if b["kind"] == rl.PART_KIND]
                if number == 0 and not written:     # nothing of it is there: it starts afresh, too late
                    self.assertEqual((r.result["error"], parts, len(bodies)), ("revision_conflict", [], 2))
                    continue
                entries = [b for b in bodies if "state_parts" in b]
                self.assertEqual(len(entries), 1, "the request has one operation entry")
                entry = entries[0]
                self.assertGreater(len(parts), 2)
                self.assertEqual(entry["state_parts"]["positions"], [b["position"] for b in parts], "an orphan part")
                self.assertEqual({b["operation"] for b in parts}, {entry["result_id"]})
                self.assertEqual(self.log.entry(entry["position"]).body["replayable_state"]["scope_id"], self.ids["scope"])
                self.assertEqual(r.outcome, "void" if between else "committed")
                self.assertEqual(self.log._attempts, {})
                self.assertEqual(self.set_perms(rid, args).result_id, r.result_id)

    def test_p43r2_parts_that_never_landed_reserve_nothing(self):
        """D4 §§6.2, 14.2 (F-B40-03): the first part failed, or the copy before it. Nothing of the request is there, so
        its identity is free for other arguments. A part that is there holds it."""
        with mock.patch.object(rl, "INLINE_OPERATION_BYTES", 256), mock.patch.object(rl, "PART_BYTES", 64):
            for written in (False, True):
                with self.subTest(written=written):
                    rid, args = new_id(), self.args()
                    with self.failing_append(rl.PART_KIND, written=written, number=0) as held:
                        with self.assertRaises(UpmsError):
                            self.set_perms(rid, args)
                        held.clear()
                    if written:
                        with self.assertRaises(UpmsError) as refused:
                            self.set_perms(rid, self.args(CLOSED))
                        self.assertEqual(refused.exception.code, "idempotency_conflict")
                        self.assertEqual(self.set_perms(rid, args).outcome, "committed")
                    else:
                        self.assertEqual(self.set_perms(rid, self.args(CLOSED)).outcome, "committed")

    def test_p43r2_every_failure_of_the_log_is_typed(self):
        """D4 §14.2 with Amendment 14 (F-B40-02): whichever entry the log fails at, the refusal is the log's, and it is
        pending only for a request whose own entry is there."""
        def refusal(call, rid, **fields):
            with self.assertRaises(UpmsError) as caught:
                call(rid)
            self.assertEqual(caught.exception.to_dict(), {"error": "recovery_log_unavailable", **fields})

        def capture(rid):
            return self.committer.commit(principal=self.ids["owner"], request_id=rid, operation="capture_direct",
                                         logical_args={"text": "note"}, result_scope=self.ids["scope"],
                                         authorize=lambda txn: None, apply=lambda txn: {"applied": True})

        earlier, args = new_id(), self.args()
        self.off.up = False
        refusal(lambda rid: self.set_perms(rid, args), earlier, pending=True, request_id=earlier)
        self.off.up = True
        for error, told in ((local_fault(), {}), (rl.CopyUnavailable(), {}),
                            (rl.LogError("fixture"), {"reason": "invalid_chain"})):     # damage says no more (F-B59-03)
            with self.subTest(error=type(error).__name__, copy=error.copy):
                refused = partial(refusal, **told)
                with mock.patch.object(self.log, "flush_pending", side_effect=error):
                    refusal(lambda rid: self.set_perms(rid, args), earlier,
                            **told or {"pending": True, "request_id": earlier})
                with mock.patch.object(self.log, "entry", side_effect=error):   # the earlier entry is resolved first
                    refused(self.set_perms, new_id())
                reissue = {1: SimpleNamespace(body={"kind": "disposition", "choice": "reissue", "resolution": 1})}
                with mock.patch.object(self.log, "entry", side_effect=error), \
                        mock.patch.object(self.log, "resolved", return_value=reissue), \
                        mock.patch.dict(self.committer.contained, {new_id(): 1}):
                    refused(self.set_perms, new_id())
                # Another append became uncertain after the log was settled.
                with mock.patch.object(self.log, "pending_position", side_effect=error):
                    for call in (lambda rid: self.ops.known(self.ids["owner"], rid), capture):
                        refused(call, new_id())
        self.assertEqual(self.set_perms(earlier, args).outcome, "committed")

    def test_p43r2_a_conflict_that_settlement_finds_closes_the_replica(self):
        with mock.patch.object(self.ops, "replica", mock.Mock(log_conflicted=False, startup_replay=False)) as replica, \
                mock.patch.object(self.log, "settle", side_effect=rl.PositionConflict(1)):
            with self.assertRaises(rl.PositionConflict):
                self.set_perms(new_id())
            self.assertEqual((replica.log_conflicted, replica.startup_replay), (True, True))

    def test_RL1_d_j_a_held_reconciliation_has_no_effect_and_no_result(self):
        """RL-1 (d) and both copies of (j) with Amendment 13: neither copy can be reconciled at first. The entry that
        one copy holds then has its original result, and one that no copy holds leaves the request free."""
        def restart():                                          # as at a start of upmsd
            rl.reconcile(KEY, self.local, self.off)
            type(self).log = rl.RecoveryLog(KEY, self.local, self.off)
            type(self).ops = self.new_ops()
            self.ops.resolve_unresolved()

        for torn, elsewhere in ((False, True), (True, True), (True, False)):
            with self.subTest(torn=torn, elsewhere=elsewhere):
                rid, args, before, self.start = new_id(), self.args(), self.revision(), self.log.head
                pending = {"error": "recovery_log_unavailable", "pending": True, "request_id": rid}

                def lost(position, framed):
                    if elsewhere:
                        self.offfile.append(position, framed)
                    raise rl.CopyUnavailable()

                def untouched():
                    self.assertEqual((self.idem(rid), self.revision()), ([], before))
                    self.assertEqual([len(copy.frames()) - self.start for copy in (self.local, self.offfile)],
                                     [int(not torn), int(elsewhere)])           # which copy holds the entry

                with mock.patch.object(self.off, "append", lost), self.assertRaises(UpmsError) as refused:
                    self.set_perms(rid, args)
                self.assertEqual(refused.exception.to_dict(), pending)
                if torn:
                    os.truncate(self.local.path, os.path.getsize(self.local.path) - 1)
                untouched()
                held = self.local.raw()
                with mock.patch.object(self.off, "append", side_effect=rl.CopyUnavailable), \
                        mock.patch.object(self.off, "frames", side_effect=rl.CopyUnavailable), \
                        mock.patch.object(self.local, "sync", side_effect=local_fault()):
                    for _ in range(2):
                        if torn:                                # a torn log is refused at the start
                            with self.assertRaises(rl.CopyUnavailable):
                                restart()
                        else:
                            with self.assertRaises(UpmsError) as refused:
                                self.set_perms(rid, args)
                            self.assertEqual(refused.exception.to_dict(), pending)
                        untouched()
                        self.assertEqual(self.local.raw(), held)
                if torn:
                    restart()
                    self.assertEqual((len(self.idem(rid)), self.revision()), (int(elsewhere), before + elsewhere))
                r = self.set_perms(rid, args)
                self.assertEqual((r.outcome, r.replayed), ("committed", torn and elsewhere))
                self.assertEqual(self.kinds(), [("permission_revision", None), ("commit", 1)])
                self.assertEqual((self.revision(), self.idem(rid)), (before + 1, [("committed", self.start + 1)]))
                self.assertEqual(self.set_perms(rid, args).result_id, r.result_id)
                self.assertEqual(self.local.raw(), self.offfile.raw())

    def test_GP43_02_a_local_failure_after_the_commit_is_pending_with_its_result_kept(self):
        rid, args, before = new_id(), self.args(), self.revision()
        unavailable = {"error": "recovery_log_unavailable"}
        append = self.log.append

        def fail_decision(body, **options):
            if body["kind"] == "commit":
                raise local_fault()
            return append(body, **options)

        with mock.patch.object(self.log, "append", side_effect=fail_decision):
            for _ in range(2):
                with self.assertRaises(UpmsError) as refused:
                    self.set_perms(rid, args)
                self.assertEqual(refused.exception.to_dict(), {**unavailable, "pending": True, "request_id": rid})
                self.assertEqual(self.revision(), before + 1)
        first = self.set_perms(rid, args)
        for name in ("entry", "flush_pending"):
            with self.subTest(name), mock.patch.object(self.log, name, side_effect=local_fault()):
                with self.assertRaises(UpmsError) as refused:
                    self.set_perms(rid, args)
                # An entry that cannot be read proves no decision (D4 §14.2, "The refusal").
                self.assertEqual(refused.exception.to_dict(), unavailable if name == "entry" else {
                    **unavailable, "result_available": False, "request_id": rid, "outcome": "committed"})
        again = self.set_perms(rid, args)
        self.assertEqual((again.replayed, again.result_id, self.revision()), (True, first.result_id, before + 1))
        self.assertEqual(self.kinds(), [("permission_revision", None), ("commit", 1)])

    def test_i8_01_foreign_tenant_request_is_refused_before_logging(self):
        from .base import second_tenant
        b = second_tenant(self.core_dsn)
        try:
            head = self.log.head
            r = self.ops.run(principal=b["owner"], request_id=new_id(), operation="permission_revision",
                             args={"scope_id": b["scope"], "expected_revision": 1, "entries": OPEN})
            self.assertEqual(r.result, {"error": "not_found_or_unauthorized"})
            self.assertEqual(self.log.head, head)                 # nothing entered the log
            self.assertEqual(self.sql("SELECT max(revision_no) FROM canonical.permission_revision"
                                      " WHERE scope_id = %s", (b["scope"],)), [(1,)])
            self.assertEqual(self.set_perms(new_id()).outcome, "committed")   # later operations proceed
        finally:
            b["committer"].close()

    def test_i3_06_revoked_manage_refuses_a_permission_revision(self):
        head = self.log.head
        r = self.set_perms(new_id(), args=self.args([{"who": "owner", "rights": "rw--"}]))
        self.assertEqual(r.outcome, "committed")                  # the owner gives up manage
        refused = self.set_perms(new_id(), args=self.args(OPEN))
        self.assertEqual(refused.result, {"error": "forbidden"})
        self.assertEqual(self.log.head, head + 2)                 # the refusal logged nothing
        self.sql("INSERT INTO canonical.permission_revision (scope_id, revision_no, tenant_id, commit_position,"
                 " committed_at, entries) VALUES (%s, %s, %s, 1, now(), %s)",
                 (self.ids["scope"], self.revision() + 1, self.tenant, '[{"who": "owner", "rights": "rwcm"}]'))

    def test_f04_pending_entries_resolve_in_position_order(self):
        a, b, args = new_id(), new_id(), self.args()
        self.off.up = False
        for rid in (a, b):
            with self.assertRaises(UpmsError):
                self.set_perms(rid, args)                         # both prepared at the same revision
        self.off.up = True
        rb = self.set_perms(b, args)                              # B retried first
        decisions = [(k, p) for k, p in self.kinds() if p is not None]
        self.assertEqual(decisions, [("commit", 1), ("void", 2)])   # A decided first, B voided after
        self.assertEqual((rb.outcome, rb.result["error"]), ("void", "revision_conflict"))
        void = self.log.entries()[self.log.head - 1].body
        self.assertEqual((void["reason_class"], set(void["receipt"]["identities"])),
                         ("revision_changed", {"current_revision"}))
        ra = self.set_perms(a, args)
        self.assertEqual(ra.outcome, "committed")
        for rid, first in ((a, ra), (b, rb)):                     # X22: later retries give the stored results
            again = self.set_perms(rid, args)
            self.assertEqual((again.replayed, again.outcome, again.result_id), (True, first.outcome, first.result_id))
        self.assertEqual(self.log.head, self.start + 4)

    def test_f02_startup_completes_an_entry_from_the_log_alone(self):
        rid, args, before = new_id(), self.args(), self.revision()
        self.off.up = False
        with self.assertRaises(UpmsError):
            self.set_perms(rid, args)                             # logged locally; then a crash
        self.off.up = True
        restarted = self.new_ops()
        self.assertEqual(restarted.resolve_unresolved(), [(self.start + 1, "committed")])
        self.assertEqual(self.revision(), before + 1)
        r = self.set_perms(rid, args, ops=restarted)              # the client's retry
        self.assertTrue(r.replayed)
        self.assertEqual(self.kinds(), [("permission_revision", None), ("commit", 1)])

    def test_f02_startup_decides_from_the_canonical_row(self):
        rid, args = new_id(), self.args()
        with mock.patch.object(LoggedOperations, "_decide", side_effect=SystemExit("crash")):
            with self.assertRaises(SystemExit):
                self.set_perms(rid, args)                         # committed, then crashed before deciding
        self.assertEqual(self.kinds(), [("permission_revision", None)])
        restarted = self.new_ops()
        self.assertEqual(restarted.resolve_unresolved(), [(self.start + 1, "committed")])
        self.assertEqual(self.kinds(), [("permission_revision", None), ("commit", 1)])

    def test_i10_01_startup_decides_a_self_revocation_without_reauthorizing(self):
        rid = new_id()
        revoke = self.args([{"who": "owner", "rights": "rw--"}])
        try:
            with mock.patch.object(LoggedOperations, "_decide", side_effect=SystemExit("crash")):
                with self.assertRaises(SystemExit):
                    self.set_perms(rid, revoke)                  # committed, then crashed before deciding
            # A later operation entry, already logged, which this pass must also reach.
            p = PermissionRevision().prepare(self.committer._connection(), self.ids["owner"],
                                             PermissionRevision().validate(self.args(OPEN)))
            self.log.append({"kind": "permission_revision", "time": "t",
                             "request_binding": self.committer.binding(self.ids["owner"], new_id(),
                                                                       "permission_revision", {}),
                             "allocated_ids": p.allocated_ids, "result_id": new_id(),
                             "replayable_state": p.replayable_state, "needed_refs": p.needed_refs,
                             "preconditions": p.preconditions, "result_scope": p.result_scope})
            out = self.new_ops().resolve_unresolved()   # one pass, no exception
            self.assertEqual(out[0], (self.start + 1, "committed"))
            self.assertEqual(len(out), 2)                        # it reached the later entry too
            self.assertEqual([k for k, p_ in self.kinds() if p_ == 1], ["commit"])   # one decision
        finally:
            self.sql("INSERT INTO canonical.permission_revision (scope_id, revision_no, tenant_id,"
                     " commit_position, committed_at, entries) VALUES (%s, %s, %s, 1, now(), %s)",
                     (self.ids["scope"], self.revision() + 1, self.tenant,
                      '[{"who": "owner", "rights": "rwcm"}]'))
            self.ops.resolve_unresolved()

    def test_f08_decided_effect_reapplies_from_the_entry(self):
        r = self.set_perms(new_id(), args=self.args(CLOSED))
        entry = self.log.entries()[self.start].body
        h = PermissionRevision()
        scope, n = self.ids["scope"], entry["replayable_state"]["revision_no"]
        self.sql("DELETE FROM canonical.permission_revision WHERE scope_id = %s AND revision_no = %s",
                 (scope, n))                                       # a cut without that row

        def reapply(t):
            h.apply_decided(t, entry)
            h.apply_decided(t, entry)                              # idempotent
            return {}

        self.committer.commit(principal=self.ids["owner"], request_id=new_id(), operation="replay",
                              logical_args={}, result_scope=scope, authorize=lambda t: None, apply=reapply)
        self.assertEqual(self.sql("SELECT entries FROM canonical.permission_revision WHERE scope_id = %s"
                                  " AND revision_no = %s", (scope, n)),
                         [(sorted(CLOSED, key=lambda e: e["who"]),)])
        self.assertEqual(r.outcome, "committed")


class PendingAnswer(LogCase):
    def test_p37r2_only_an_undecided_entry_is_pending(self):
        """D4 §14.2 (F-B26-02): a missing key after the decision does not make a decided request pending again."""
        request, args = new_id(), self.args()
        binding = self.committer.binding(self.ids["owner"], request, "permission_revision", args)
        self.off.up = False
        with self.assertRaises(UpmsError):
            self.set_perms(request, args)
        for decided in (False, True):
            if decided:
                self.off.up = True
                self.set_perms(request, args)
            fields = ({"result_available": False, "outcome": "committed"} if decided else {"pending": True})
            for code in ("payload_unavailable", "replica_unavailable"):
                with self.subTest(decided=decided, code=code):
                    with self.assertRaises(UpmsError) as caught, self.ops._reply_errors(binding, request):
                        raise UpmsError(code, reason="kms", outcome="void", request_id="another")
                    self.assertEqual(caught.exception.to_dict(), {"error": code, "reason": "kms",
                                                                  "request_id": request, **fields})
            damage = rl.LogError("fixture")                 # keeps its refusal, but behind an open send (F-B59-03)
            with self.assertRaises(UpmsError) as caught, self.ops._reply_errors(binding, request):
                raise damage
            self.assertIs(caught.exception, damage)
        with mock.patch.object(logged.release, "cutoff_at", return_value={args["scope_id"]: 1}), \
                mock.patch.object(logged.release, "wait_for_senders", side_effect=UpmsError("barrier_deadline_failed")), \
                self.assertRaises(UpmsError) as caught, self.ops._reply_errors(binding, request):
            raise damage
        self.assertEqual(caught.exception.to_dict(), {"error": "barrier_deadline_failed"})


class RequestBoundary(unittest.TestCase):
    """D4 §14.2 (F-B40-02): a failure of the log outside the logged operation itself is typed too."""
    ERRORS = local_fault(), rl.CopyUnavailable()

    def refused(self, call):
        with self.assertRaises(UpmsError) as caught:
            call()
        self.assertEqual(caught.exception.to_dict(), {"error": "recovery_log_unavailable"})

    def passes(self, call):
        """A fault of the store or of a payload keeps its own name (F-GP43R3-01)."""
        fault = OSError("fixture payload disk")
        with self.assertRaises(OSError) as caught:
            call(fault)
        self.assertIs(caught.exception, fault)

    def operations(self, **replica):
        ops = mock.MagicMock(unresolved=set(), contained={})
        ops.replica = mock.Mock(**replica)
        ops.committer.replica = ops.replica
        ops.replica.targets.return_value = {}
        ops.committer._connection.return_value.execute.return_value.fetchone.return_value = (False,)
        ops.log.repair_needed = False
        return ops

    def test_p43r2_the_pass_after_a_disable_answers_the_request(self):
        for active, call in ((False, "flush_pending"), (True, "reconcile_offsite")):
            ops = self.operations(active=active, startup_replay=True, startup_pending=active)
            for error in self.ERRORS:
                getattr(ops.log, call).side_effect = error
                with mock.patch.object(logged, "connect"):
                    self.refused(lambda: LoggedOperations.retry_replica(ops))
        # A local disk that fails is no outage of the off-site copy, and the off-site copy does not mend it (F-B48-04).
        ops = self.operations(active=True, startup_pending=False)
        ops.log.flush_pending.side_effect = local_fault()
        with mock.patch.object(logged, "connect"):
            self.refused(lambda: LoggedOperations.retry_replica(ops))
        ops.log.reconcile_offsite.assert_not_called()
        inst = mock.MagicMock()
        def run(finish, **_):
            result = SimpleNamespace(result={"revision_no": 2})
            finish(result)
            return result

        inst.logged.run.side_effect = run
        inst.replica = mock.Mock(active=False, startup_replay=True)
        conn = SimpleNamespace(_backup_reauthenticate=lambda args: inst, owner="owner", _kit_public=None)

        def disable(fault):
            inst.retry_replica.side_effect = fault
            daemon.Connection.op_backup_config_set(conn, {"request_id": new_id(), "replica_enabled": False})

        with mock.patch.object(daemon.reads, "read_snapshot"), \
                mock.patch.object(daemon.backup, "current_config", return_value=None):
            self.passes(disable)

    def test_p70_proved_damage_of_admitted_configuration_is_accounted(self):
        """§14.2 log damage still needs a bare reply entry (§13.1)."""
        damage = rl.LogError(reason="invalid_chain")
        inst = mock.Mock(replica=None)
        conn = daemon.Connection(SimpleNamespace(instance=inst), None, owner="owner")

        def refused():
            conn._accounted = None                      # each is a request of its own
            with mock.patch.object(conn, "_home_scope"):
                return conn._error_reply(7, "backup_config_set", {}, damage)

        self.assertEqual(refused(), {"id": 7, **damage.to_dict()})
        inst.delivery.acknowledge.side_effect = UpmsError("release_unavailable")
        self.assertEqual(refused(), {"id": 7, "error": "release_unavailable"})
        self.assertEqual(len(inst.delivery.acknowledge.call_args_list), 2)
        for call in inst.delivery.acknowledge.call_args_list:
            self.assertEqual((call.kwargs["operation"], call.kwargs["error"], call.kwargs["bare"]),
                             ("backup_config_set", {"error": "recovery_log_unavailable", "reason": "invalid_chain"}, True))

    def test_p43r2_a_replay_and_a_resolution_are_typed(self):
        ops = self.operations()
        ops.log.entries.return_value = [SimpleNamespace(position=1, body={"kind": "permission_revision", "position": 1,
                                                                          "request_binding": {},
                                                                          "replayable_state": {}})]
        ops.log.resolved.return_value = {1: SimpleNamespace(position=2, body={"kind": "commit"})}
        ops.committer.stored.return_value = ops._pending_for.return_value = None
        ops._reply_entry.return_value = None, None

        def replay(fault=None):
            ops.committer.internal.side_effect = fault
            with mock.patch.object(restore, "_row_for", return_value=None):
                restore.replay(ops, new_id(), 1)

        def resolve(fault=None):
            ops.run.side_effect = fault
            with mock.patch.object(restore, "owner_entry"), mock.patch.object(restore, "_require_owner"):
                restore.resolve(ops, auth=None, owner_credential=b"", position=1, choice="set_aside")

        self.passes(replay)
        self.passes(resolve)
        for error in self.ERRORS:
            ops.log.flush_pending.side_effect = ops.log.entry.side_effect = error
            self.refused(replay)
            self.refused(resolve)
            self.refused(lambda: restore.RestoreResolution._old(SimpleNamespace(ops=ops), 1))
            inst = SimpleNamespace(logged=ops)
            self.refused(lambda: daemon.Connection.op_restore_resolve(
                SimpleNamespace(_backup_reauthenticate=lambda args: inst),
                {"position": 1, "credential": "", "reason": "fixture"}))

    def test_W123_replay_names_an_operation_without_state_as_log_damage(self):
        ops = self.operations()
        ops.log.entries.return_value = [SimpleNamespace(position=1, body={
            "kind": "permission_revision", "position": 1, "request_binding": {}})]
        with self.assertRaises(rl.LogError) as refused:
            restore.replay(ops, new_id(), 1)
        self.assertEqual(refused.exception.to_dict()["reason"], "invalid_chain")

    def test_p50r2_every_reader_of_the_log_names_its_failure(self):
        """F-GP50R-01: the readers outside a logged operation, too."""
        binding = {"principal": "p", "request_ref": "r", "request_digest": "d"}
        for error in self.ERRORS:
            for failing in ("entry", "entries", "pending_position", "flush_pending"):
                ops = self.operations()
                ops.log.unresolved_positions.return_value = [1]
                ops.log.entries.return_value = [SimpleNamespace(position=1, body={"kind": "correction", "request_binding": binding})]
                ops.log.resolved.return_value = {1: SimpleNamespace(body={"kind": "disposition", "choice": "reissue",
                                                                          "resolution": 2})}
                getattr(ops.log, failing).side_effect = error
                backups = SimpleNamespace(ops=ops, admission=mock.Mock(), tenant_id="t")
                keeper = mock.MagicMock()
                keeper.instance.logged, keeper.instance.replica.startup_replay = ops, False
                calls = {
                    "pending_position": (lambda: LoggedOperations._pending_for(ops, binding),),
                    "entry": (lambda: LoggedOperations._pending_for(ops, binding), lambda: lifecycle.expire_stages(ops),
                              lambda: backup.Writer._reconcile_log(backups)),
                    "entries": (lambda: lifecycle.expire_stages(ops), lambda: archive_ops.ArchiveOperations.publish_disable_markers(keeper),
                                lambda: backup.Writer.locked(backups).__enter__()),
                    "flush_pending": (lambda: backup.Writer._reconcile_log(backups),)}[failing]
                for number, call in enumerate(calls):
                    with self.subTest(failing, call=number, copy=error.copy):
                        self.refused(call)

    def test_p50r2_a_store_fault_while_the_restore_state_is_read_keeps_its_name(self):
        ops = self.operations(active=True, startup_pending=False)
        ops.log.flush_pending.side_effect = rl.CopyUnavailable

        def retry(fault):
            ops.reload_restore_state.side_effect = fault
            LoggedOperations.retry_replica(ops)

        with mock.patch.object(logged, "connect"):
            self.passes(retry)

    def test_rb70_a_damaged_log_is_repaired_before_it_is_read_also_while_the_start_waits(self):
        for starting in (False, True):
            with self.subTest(starting=starting):
                ops = self.operations(active=True, startup_pending=starting)
                ops.log.repair_needed = True
                ops.log.offsite = None if starting else ops.replica.log_copy
                ops.log.reconcile_offsite.side_effect = lambda copy: setattr(ops.log, "repair_needed", False)

                def read():
                    if ops.log.repair_needed:
                        raise rl.LogError(reason="invalid_chain")

                ops._finish_pending_disable.side_effect = read
                with mock.patch.object(logged, "connect"):
                    LoggedOperations.retry_replica(ops)
                ops.log.reconcile_offsite.assert_called_once_with(ops.replica.log_copy)
                ops.log.settle.assert_called_once_with()
                self.assertFalse(ops.replica.startup_pending)

    def test_p43r4_a_waiting_cancellation_names_the_fault_that_stopped_it(self):
        ops = self.operations()
        ops.log.pending = True
        ops.log.unresolved_positions.return_value = [1]
        ops.log.entry.return_value = SimpleNamespace(body={"kind": "deletion_cancel", "replayable_state": {}})

        def settle(fault=None):
            ops._resolve_before.side_effect = fault
            with mock.patch.object(logged, "_changes_later_operation", return_value=True), \
                    mock.patch.object(logged, "entry_scope", return_value="scope"):
                LoggedOperations._settle_cancellation(ops, {})

        self.passes(settle)
        for ops.log.flush_pending.side_effect in self.ERRORS:
            self.refused(settle)


class StartupVoid(LogCase):
    """D4 0.38 §14.2(d) (D-150; RL-1(n), start-up half): at ordinary start-up a stale entry without
    a canonical row is decided void with its reason class and receipt, not contained."""

    def test_stale_entry_at_startup_is_voided(self):
        rid, args = new_id(), self.args()
        self.off.up = False
        with self.assertRaises(UpmsError):
            self.set_perms(rid, args)                            # logged; then a crash
        # Another revision lands meanwhile (as from an earlier, already decided entry).
        self.sql("INSERT INTO canonical.permission_revision (scope_id, revision_no, tenant_id, commit_position,"
                 " committed_at, entries) VALUES (%s, %s, %s, 1, now(), %s)",
                 (self.ids["scope"], self.revision() + 1, self.tenant,
                  '[{"who": "owner", "rights": "rwcm"}]'))
        self.off.up = True
        restarted = self.new_ops()
        self.assertEqual(restarted.resolve_unresolved(), [(self.start + 1, "void")])
        decision = self.log.entries()[-1].body
        self.assertEqual((decision["kind"], decision["reason_class"], decision["receipt"]["error"]),
                         ("void", "revision_changed", "revision_conflict"))
        retry = self.set_perms(rid, args, ops=restarted)          # the retry returns that void result
        self.assertEqual((retry.replayed, retry.result["error"]), (True, "revision_conflict"))
        self.assertEqual(self.committer.contained, {})


class ContainedScope(LogCase):
    """A scope contained by restore (§14.4) refuses capture, holds, sending and log-first work."""

    def test_contained_scope_refuses_work(self):
        from upms import release as release_module
        from upms.authz import Caller
        from upms.capture import capture_direct
        from upms.objectstore import ObjectStore
        right = release_module.hold(self.committer, scopes=[self.ids["scope"]], connection_id="c", process_id="p")
        release_module.commit(self.committer, right, caller=Caller(self.ids["owner"]), operation="recall", items=[])
        self.committer.contained[self.ids["scope"]] = 1           # as restore records it
        try:
            with self.assertRaises(UpmsError) as e:
                self.set_perms(new_id())
            self.assertEqual(e.exception.code, "restore_unresolved")
            store = ObjectStore(os.path.join(tempfile.mkdtemp(prefix="upmsobj"), "objects"))
            with self.assertRaises(UpmsError) as e:
                capture_direct(self.committer, store, principal=self.ids["owner"], request_id=new_id(),
                               scope=self.ids["scope"], text=b"after containment")
            self.assertEqual(e.exception.code, "restore_unresolved")
            with self.assertRaises(UpmsError) as e:
                release_module.hold(self.committer, scopes=[self.ids["scope"]], connection_id="c", process_id="p")
            self.assertEqual(e.exception.code, "restore_unresolved")
            with self.assertRaises(UpmsError) as e:                   # a right committed before (F-I7-01)
                release_module.begin_send(self.committer, right.right_id)
            self.assertEqual(e.exception.code, "restore_unresolved")
            self.assertEqual(self.sql("SELECT state FROM canonical.release_right WHERE right_id = %s",
                                      (right.right_id,)), [("committed",)])
        finally:
            self.committer.contained.clear()


class ReplayWithoutAnyRevision(LogCase):
    """F-I2-08: a decided revision is re-established even when the scope has no revision rows left."""

    def test_all_revisions_missing(self):
        r = self.set_perms(new_id(), args=self.args(CLOSED))
        entry = self.log.entries()[self.start].body
        scope, n = self.ids["scope"], entry["replayable_state"]["revision_no"]
        self.sql("DELETE FROM canonical.permission_revision WHERE scope_id = %s", (scope,))
        h = PermissionRevision()
        self.committer.commit(principal=self.ids["owner"], request_id=new_id(), operation="replay",
                              logical_args={}, result_scope=scope, authorize=lambda t: None,
                              apply=lambda t: (h.apply_decided(t, entry), {})[1])
        self.assertEqual(self.sql("SELECT revision_no FROM canonical.permission_revision WHERE scope_id = %s",
                                  (scope,)), [(n,)])
        self.assertEqual(r.outcome, "committed")
