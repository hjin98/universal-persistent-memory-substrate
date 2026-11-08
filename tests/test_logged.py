"""Log-first operations (D4 §14.2 steps 1-4 and start-up step d; F-I2-02 to F-I2-08; SC-I2-01 interim)."""
from __future__ import annotations

import os
import tempfile
from unittest import mock

from upms import recovery_log as rl
from upms.errors import UpmsError
from upms.ids import new_id
from upms.logged import LoggedOperations, PermissionRevision

from .base import TenantCase
from .test_recovery_log import Unavailable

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
                raise OSError("local fsync failed")               # ...durability uncertain
            return real_append(copy, position, framed)

        rid, args = new_id(), self.args()
        with mock.patch.object(rl.FileLogCopy, "append", local_fsync_fails):
            with self.assertRaises(OSError):
                self.set_perms(rid, args)
            r = self.set_perms(rid, args)                          # same-process retry completes
        self.assertEqual(r.outcome, "committed")
        self.assertEqual(self.kinds(), [("permission_revision", None), ("commit", 1)])
        self.assertEqual(self.local.raw(), self.offfile.raw())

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
        self.assertEqual(self.set_perms(a, args).outcome, "committed")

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
