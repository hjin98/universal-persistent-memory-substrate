"""Log-first operations (D4 §14.2 steps 1-4, start-up step d), with permission_revision as the kind."""
from __future__ import annotations

import os
import tempfile

from upms import recovery_log as rl
from upms.errors import UpmsError
from upms.ids import new_id
from upms.logged import LoggedOperations, PermissionRevision

from .base import TenantCase
from .test_recovery_log import Unavailable

KEY = b"L" * 32
OPEN = [{"who": "owner", "rights": "rwcm"}, {"who": "other", "rights": "r---"}]


class StalePrecondition(PermissionRevision):
    """Prepares against a revision that is no longer current, as a concurrent change would leave it."""

    def prepare(self, conn, args):
        p = super().prepare(conn, args)
        p.preconditions = {"current_revision": p.preconditions["current_revision"] - 1}
        return p


class Logged(TenantCase):
    # One recovery log per tenant, as in production: positions never repeat.
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        d = tempfile.mkdtemp(prefix="upmslog")
        cls.local = rl.FileLogCopy(os.path.join(d, "local.log"))
        cls.offfile = rl.FileLogCopy(os.path.join(d, "offsite.log"))
        cls.off = Unavailable(cls.offfile)
        cls.log = rl.RecoveryLog(KEY, cls.local, cls.off)
        cls.ops = LoggedOperations(cls.committer, cls.log,
                                   {"permission_revision": PermissionRevision()})

    def setUp(self):
        self.off.up = True
        self.log.flush_pending()
        self.ops.resolve_unresolved()
        self.start = self.log.head

    def set_perms(self, rid: str, entries=OPEN):
        return self.ops.run(principal=self.ids["owner"], request_id=rid,
                            operation="permission_revision",
                            args={"scope_id": self.ids["scope"], "entries": entries})

    def kinds(self):
        """This test's entries, with positions relative to its first."""
        return [(e.body["kind"], e.body["decides"] - self.start if "decides" in e.body else None)
                for e in self.log.entries()[self.start:]]

    def revision(self) -> int:
        return self.sql("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id = %s",
                        (self.ids["scope"],))[0][0]

    def test_log_first_then_canonical_then_decision(self):
        rid = new_id()
        r = self.set_perms(rid)
        self.assertEqual(r.outcome, "committed")
        self.assertEqual(self.kinds(), [("permission_revision", None), ("commit", 1)])
        self.assertEqual(self.local.raw(), self.offfile.raw())
        self.assertEqual(self.sql("SELECT log_position FROM canonical.idempotency WHERE request_id = %s",
                                  (rid,)), [(self.start + 1,)])
        decision = self.log.entries()[self.start + 1].body
        self.assertEqual((decision["canonical_position"], decision["result_ref"]),
                         (r.position, r.result_id))
        self.assertEqual(decision["created"], [r.result["control_id"]])
        again = self.set_perms(rid)
        self.assertTrue(again.replayed)
        self.assertEqual(self.log.head, self.start + 2)       # no new entry for a stored request

    def test_offsite_outage_is_pending_then_completes(self):
        rid, before = new_id(), self.revision()
        self.off.up = False
        for _ in range(2):
            with self.assertRaises(UpmsError) as e:
                self.set_perms(rid)
            self.assertEqual(e.exception.code, "recovery_log_unavailable")
            self.assertEqual(e.exception.fields, {"pending": True, "request_id": rid})
        self.assertEqual(self.revision(), before)                # nothing canonical yet
        self.assertEqual(self.kinds(), [("permission_revision", None)])   # one entry, not two
        self.off.up = True
        r = self.set_perms(rid)
        self.assertEqual((r.outcome, self.revision()), ("committed", before + 1))
        self.assertEqual(self.kinds(), [("permission_revision", None), ("commit", 1)])

    def test_decision_pending_is_not_acknowledged(self):
        rid = new_id()
        real_append = self.log.append

        def append(body):
            if body["kind"] == "commit":
                self.off.up = False
            return real_append(body)

        self.log.append = append
        try:
            with self.assertRaises(UpmsError) as e:
                self.set_perms(rid)
            self.assertEqual(e.exception.code, "recovery_log_unavailable")
            with self.assertRaises(UpmsError):                  # still pending: decision not off-site
                self.set_perms(rid)
        finally:
            self.log.append = real_append
        self.off.up = True
        r = self.set_perms(rid)
        self.assertTrue(r.replayed)
        self.assertEqual(self.local.raw(), self.offfile.raw())

    def test_failed_precondition_is_voided(self):
        ops = LoggedOperations(self.committer, self.log, {"permission_revision": StalePrecondition()})
        rid, before = new_id(), self.revision()
        r = ops.run(principal=self.ids["owner"], request_id=rid, operation="permission_revision",
                    args={"scope_id": self.ids["scope"], "entries": OPEN})
        self.assertEqual((r.outcome, r.result["error"]), ("void", "revision_conflict"))
        self.assertEqual(self.revision(), before)
        d = self.log.entries()[self.start + 1].body
        self.assertEqual((d["kind"], d["reason_class"], d["receipt"]["error"], d["receipt"]["result_ref"]),
                         ("void", "revision_changed", "revision_conflict", r.result_id))
        self.assertEqual(self.sql("SELECT outcome, log_position FROM canonical.idempotency"
                                  " WHERE request_id = %s", (rid,)), [("void", self.start + 1)])

    def test_startup_decides_from_idempotency_row(self):
        # Crash after step 3, before step 4: the canonical commit exists, the decision does not.
        rid = new_id()
        args = {"scope_id": self.ids["scope"], "entries": OPEN}
        h = PermissionRevision()
        with self.committer._connection().transaction():
            p = h.prepare(self.committer._connection(), args)
        entry = self.log.append({"kind": "permission_revision", "time": "t",
                                 "request_binding": rl.request_binding(KEY, self.ids["owner"], rid, b"0" * 32),
                                 "allocated_ids": p.allocated_ids, "result_id": new_id(),
                                 "replayable_state": p.replayable_state,
                                 "needed_refs": p.needed_refs, "preconditions": p.preconditions,
                                 "result_scope": p.result_scope}).body
        self.committer.commit(principal=self.ids["owner"], request_id=rid, operation="permission_revision",
                              logical_args=args, result_scope=p.result_scope,
                              authorize=lambda t: None, apply=lambda t: h.apply(t, entry),
                              log_position=entry["position"], result_id=entry["result_id"])
        self.assertEqual(self.ops.resolve_unresolved(), [(entry["position"], "committed")])
        self.assertEqual(self.kinds()[-1], ("commit", entry["position"] - self.start))
        self.assertEqual(self.ops.resolve_unresolved(), [])

    def test_startup_runs_step_three_for_an_entry_without_canonical_commit(self):
        rid, before = new_id(), self.revision()
        args = {"scope_id": self.ids["scope"], "entries": OPEN}
        with self.committer._connection().transaction():
            p = PermissionRevision().prepare(self.committer._connection(), args)
        entry = self.log.append({"kind": "permission_revision", "time": "t",
                                 "request_binding": rl.request_binding(KEY, self.ids["owner"], rid, b"0" * 32),
                                 "allocated_ids": p.allocated_ids, "result_id": new_id(),
                                 "replayable_state": p.replayable_state,
                                 "needed_refs": p.needed_refs, "preconditions": p.preconditions,
                                 "result_scope": p.result_scope}).body
        self.assertEqual(self.ops.resolve_unresolved(), [(entry["position"], "unresolved")])
        out = self.ops.resolve_unresolved(lambda e: (self.ids["owner"], rid, args))
        self.assertEqual(out, [(entry["position"], "committed")])
        self.assertEqual(self.revision(), before + 1)
