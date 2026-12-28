"""Amendment 14 outage cuts on disposable stores."""
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from io import BytesIO
import json
from threading import Event, RLock, current_thread
from types import SimpleNamespace
from unittest import TestCase, mock

import psycopg
from psycopg.types.json import Jsonb

from upms import authz, backup, crypto, daemon, delivery, deletion, mcp, mirror, reads, recovery_log, release, replica, restore, tokens
from upms.committer import Txn
from upms.db import serving
from upms.errors import UpmsError
from upms.ids import new_id

from .base import database_outage
from .test_committer import TenantCase
from .test_deletion import DeletionFixture
from .test_logged import LogCase, OPEN
from .test_recovery_log import local_fault
from .test_skeleton import FakeClient
from . import test_deletion, test_session_capture


def fail_decision_append(log):
    append = log.append

    def fail(body, **options):
        if body["kind"] in recovery_log.DECISION_KINDS:
            raise local_fault()
        return append(body, **options)

    return mock.patch.object(log, "append", side_effect=fail)


class Sealing(TenantCase):
    def test_archive_transition_rolls_back_on_sealing_outage(self):
        owner, scope, backup_id = self.ids["owner"], self.ids["scope"], new_id()
        request = new_id()
        with mock.patch.object(self.kms, "available", False), self.assertRaises(crypto.KmsUnavailable):
            self.committer.commit(principal=owner, request_id=request, operation="archive_copy",
                                  authorize=lambda txn: None, logical_args={}, result_scope=scope,
                                  apply=lambda txn: {"backup_id": backup_id, "state": "staged"})
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.idempotency WHERE operation = 'archive_copy'"),
                         [(0,)])


    def test_legacy_clear_body_is_refused(self):
        owner, scope, backup_id = self.ids["owner"], self.ids["scope"], new_id()
        saved = self.committer.commit(principal=owner, request_id=new_id(), operation="archive_copy",
                                      authorize=lambda txn: None, logical_args={}, result_scope=scope,
                                      apply=lambda txn: {"backup_id": backup_id, "state": "staged"})
        self.sql("UPDATE canonical.result_record SET sealed = NULL,"
                 " deletion_receipt = jsonb_build_object('backup_id', %s::text) WHERE result_id = %s",
                 (backup_id, saved.result_id))
        with self.assertRaises(UpmsError) as refused:
            self.committer.open_result(self.committer._connection(), saved.result_id)
        self.assertEqual(refused.exception.to_dict(),
                         {"error": "payload_unavailable", "reason": "legacy_unsealed_result"})


class BarrierResult(DeletionFixture):
    def test_RP47_lost_marker_on_retry_is_not_deleted_content(self):
        owner, token, request, _, result_id, _, _ = self.confirm_outage()
        self.sql("UPDATE canonical.result_record SET deletion_receipt = NULL WHERE result_id = %s", (result_id,))
        retry = self.envelope(self.confirm(token, owner, request))
        # The log was read and gives the outcome. The fault is the row (F-B48-06), and it names no deletion.
        self.assertEqual(retry["error"], {"error": "payload_unavailable", "reason": "result", "request_id": request,
                                          "outcome": "committed", "result_available": False})

    def test_RP47_raw_open_cannot_diagnose_kms_from_marker(self):
        owner, token, request, _, result_id, identity, _ = self.confirm_outage()
        c = self.inst.committer
        with self.assertRaises(UpmsError) as error:
            c.open_result(c._connection(), result_id)
        self.assertEqual(error.exception.to_dict(), {"error": "payload_unavailable", "reason": "result_unsealed"})
        self.assertEqual(self.envelope(self.confirm(token, owner, request))["result"]["deletion_id"], identity)

    def test_RP47_seal_transaction_replica_failure_has_decided_delivery_fields(self):
        owner, token, request, _, result_id, _, _ = self.confirm_outage()
        c = self.inst.committer
        internal = c.internal

        def block_seal(work, **options):
            if work.__name__ == "seal":
                raise UpmsError("replica_unavailable")
            return internal(work, **options)

        with mock.patch.object(c, "internal", side_effect=block_seal):
            reply = self.envelope(self.confirm(token, owner, request))
        self.assertEqual(reply["error"], {"error": "replica_unavailable", "request_id": request,
                                         "outcome": "committed", "result_available": False})
        self.assertEqual(self.sql("SELECT deletion_receipt FROM canonical.result_record WHERE result_id = %s",
                                  (result_id,)), [(True,)])

    def confirm_outage(self):
        target = self.direct("W66 barrier target")
        self.direct("W66 unrelated event")
        owner = self.connection("cli")
        token, _, _ = self.preview([target], owner)
        request = new_id()
        with mock.patch.object(self.kms, "available", False):
            reply = self.envelope(self.confirm(token, owner, request=request))
        [(result_id, identity, position)] = self.sql(
            "SELECT r.result_id, d.deletion_id, i.log_position FROM canonical.result_record r"
            " JOIN canonical.idempotency i ON i.result_ref = r.result_id"
            " JOIN canonical.deletion d ON d.log_position = i.log_position"
            " WHERE d.target_revisions ? %s", (target,))
        return owner, token, request, reply, result_id, identity, position

    def test_W66_marker_is_field_free_and_original_result_is_sealed(self):
        owner, token, request, reply, result_id, identity, _ = self.confirm_outage()
        self.assertEqual(self.sql("SELECT deletion_receipt, sealed FROM canonical.result_record WHERE result_id = %s",
                                  (result_id,)), [(True, None)])
        self.assertEqual(reply["error"], {"error": "payload_unavailable", "reason": "kms",
                                         "request_id": request, "outcome": "committed",
                                         "result_available": False, "deletion_id": identity,
                                         "status": "requested"})
        reply = self.envelope(self.confirm(token, owner, request=request))
        self.assertIsNone(reply["error"], reply)
        self.assertEqual(self.sql("SELECT deletion_receipt FROM canonical.result_record WHERE result_id = %s",
                                  (result_id,)), [(None,)])
        opened = self.inst.committer.open_result(self.inst.committer._connection(), result_id)
        self.assertEqual(opened, {"deletion_id": identity, "status": "requested"})


    def test_W66_disagreeing_binding_neither_discloses_nor_seals(self):
        owner, token, request, _, result_id, _, position = self.confirm_outage()
        log = self.inst.logged.log
        read = log.entry

        def disagreeing(pos):
            entry = read(pos)
            if pos != position:
                return entry
            binding = {**entry.body["request_binding"], "request_digest": "a" * 64}
            return replace(entry, body={**entry.body, "request_binding": binding})

        for cut in (disagreeing, lambda pos: None if pos == position else read(pos)):
            with mock.patch.object(log, "entry", cut):
                reply = self.envelope(self.confirm(token, owner, request=request))
                with self.assertRaises(UpmsError) as sealing:       # the sweep that writes the waiting receipts
                    deletion.seal_pending_receipt(self.inst.logged, result_id)
            self.assertEqual(sealing.exception.code, "recovery_log_unavailable")
            self.assertEqual(reply["error"], {"error": "recovery_log_unavailable"})
        self.assertEqual(self.sql("SELECT deletion_receipt, sealed FROM canonical.result_record WHERE result_id = %s",
                                  (result_id,)), [(True, None)])

    def test_W66_missing_marker_before_first_delivery_cannot_acknowledge(self):
        target = self.direct("W66 marker lost before delivery")
        self.direct("W66 keep record")
        owner = self.connection("cli")
        token, _, _ = self.preview([target], owner)
        finish = deletion.finish

        def lose_marker(ops, identity):
            state = finish(ops, identity)
            self.sql("UPDATE canonical.result_record r SET deletion_receipt = NULL"
                     " FROM canonical.idempotency i JOIN canonical.deletion d ON d.log_position = i.log_position"
                     " WHERE d.deletion_id = %s AND i.result_ref = r.result_id", (identity,))
            return state

        with mock.patch.object(self.kms, "available", False), mock.patch.object(deletion, "finish", lose_marker):
            request = new_id()
            reply = self.envelope(self.confirm(token, owner, request))
        self.assertEqual(reply["error"], {"error": "payload_unavailable", "reason": "result", "request_id": request,
                                          "outcome": "committed", "result_available": False})
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone WHERE logical_or_revision_id = %s",
                                  (target,)), [(1,)])

    def test_W66_retry_withdrawn_write_right_gives_no_marker_fields(self):
        target = self.own("W66 revoke write right after a deferred result")
        self.own("W66 keep session record")
        token, _, _ = self.preview([target], self.mcp)
        request = new_id()
        seal = Txn.seal

        def stall_barrier(txn, subject, scope, purpose, value):
            if purpose == "result" and value.get("status") == "requested":
                raise crypto.KmsUnavailable()
            return seal(txn, subject, scope, purpose, value)

        with mock.patch.object(Txn, "seal", stall_barrier):
            reply = self.envelope(self.confirm(token, self.mcp, request))
        self.assertEqual(reply["error"]["result_available"], False)
        revised = self.revise(write_own=False)
        self.assertEqual(revised["result"]["outcome"], "committed")
        denied = self.envelope(self.confirm(token, self.mcp, request))
        self.assertEqual(denied["error"], {"error": "not_found_or_unauthorized"})

    def test_W66_committed_marker_can_obtain_decision_while_kms_is_down(self):
        target = self.direct("W66 loss between restriction and decision")
        self.direct("W66 kept")
        owner = self.connection("cli")
        token, _, _ = self.preview([target], owner)
        request = new_id()
        ops = self.inst.logged
        with mock.patch.object(self.kms, "available", False):
            with fail_decision_append(ops.log):
                blocked = self.envelope(self.confirm(token, owner, request))
                self.assertEqual(blocked["error"], {"error": "recovery_log_unavailable", "pending": True,
                                                     "request_id": request})
            [(identity, position)] = self.sql("SELECT deletion_id, log_position FROM canonical.deletion"
                                              " WHERE target_revisions ? %s", (target,))
            self.assertNotIn(position, ops.log.resolved())
            self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone WHERE logical_or_revision_id = %s",
                                      (target,)), [(1,)])
            ops.resolve_unresolved()
            self.assertEqual(ops.log.resolved()[position].body["kind"], "commit")
            refused = self.envelope(self.confirm(token, owner, request))
            self.assertEqual(refused["error"]["deletion_id"], identity)
        self.assertEqual(self.envelope(self.confirm(token, owner, request))["result"]["deletion_id"], identity)

    def test_W66_controller_settles_marker_without_a_client(self):
        target = self.direct("W66 scheduled deletion")
        owner = self.connection("cli")
        token, _, _ = self.preview({"plan": {"logical_id": self.logical(target)}}, owner)
        reply = self.envelope(self.confirm(token, owner))
        identity = reply["result"]["deletion_id"]
        self.assertEqual(reply["result"]["status"], "scheduled")
        self.sql("UPDATE canonical.deletion SET execute_at = clock_timestamp() - interval '1 second'"
                 " WHERE deletion_id = %s", (identity,))
        with mock.patch.object(self.kms, "available", False):
            self.inst.purge._execute(identity)
        [(result_id, marker)] = self.sql(
            "SELECT r.result_id, r.deletion_receipt FROM canonical.result_record r"
            " JOIN canonical.idempotency i ON i.result_ref = r.result_id"
            " JOIN canonical.deletion d ON d.log_position = i.log_position WHERE d.deletion_id = %s",
            (identity,))
        self.assertIs(marker, True)
        for _ in range(3):
            self.inst.purge.tick()
        self.assertEqual(self.sql("SELECT deletion_receipt, sealed IS NOT NULL FROM canonical.result_record"
                                  " WHERE result_id = %s", (result_id,)), [(None, True)])
        opened = self.inst.committer.open_result(self.inst.committer._connection(), result_id)
        self.assertEqual(opened, {"deletion_id": identity, "status": "requested"})

    def test_W66_missing_scope_key_cannot_defer_a_barrier(self):
        target = self.direct("W66 missing scope key")
        self.direct("W66 kept")
        owner = self.connection("cli")
        token, _, _ = self.preview([target], owner)
        with mock.patch.object(self.kms, "wrap", side_effect=crypto.ScopeKeyAbsent):
            reply = self.envelope(self.confirm(token, owner))
        self.assertEqual(reply["error"]["reason"], "key")
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone WHERE logical_or_revision_id = %s",
                                  (target,)), [(0,)])
        self.inst.logged.resolve_unresolved()


class Ordering(DeletionFixture):
    def independent_previews(self):
        a, b = self.direct("RP47 first subject"), self.direct("RP47 second subject")
        self.direct("RP47 remaining subject")
        owner = self.connection("cli")
        return a, b, owner, self.preview([a], owner)[0], self.preview([b], owner)[0]

    def test_RP47D_non_log_io_is_not_reported_as_a_log_outage(self):
        target, owner = self.direct("RP47D correction payload"), self.connection("cli")
        ops = self.inst.logged
        fault = OSError("fixture payload disk")
        try:
            with (mock.patch.object(ops.handlers["correction"], "_publish", side_effect=fault),
                  self.assertRaises(OSError) as caught):
                self.send(owner, "correct", request_id=new_id(), target_revision=target, replacement="replacement")
            self.assertIs(caught.exception, fault)
            self.assertFalse(ops.log.pending)
        finally:
            ops.resolve_unresolved()

    def test_RP47D_unchanged_permission_and_unrelated_retraction_may_wait(self):
        owner = self.connection("cli")
        scope, ops = self.ids["scope"], self.inst.logged
        (revision, entries), = self.sql("SELECT revision_no, entries FROM canonical.permission_revision"
                                        " WHERE scope_id = %s ORDER BY revision_no DESC LIMIT 1", (scope,))
        for operation in ("permission_revision", "correction"):
            with self.subTest(operation=operation):
                target, other, _, token, _ = self.independent_previews()
                args = ({"scope_id": scope, "expected_revision": revision, "entries": entries}
                        if operation == "permission_revision" else
                        {"target_revision": other, "retraction": True, "actor_session": None})
                try:
                    with mock.patch.object(self.kms, "available", False):
                        with self.assertRaises(UpmsError) as held:
                            ops.run(principal=self.ids["owner"], request_id=new_id(), operation=operation, args=args)
                        self.assertIs(held.exception.fields.get("pending"), True)
                        prior = ops.log.head
                        self.assertEqual(self.envelope(self.confirm(token, owner))["error"].get("outcome"), "committed")
                        self.assertNotIn(prior, ops.log.resolved())
                        self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone WHERE logical_or_revision_id = %s",
                                                  (target,)), [(1,)])
                finally:
                    ops.resolve_unresolved()

    def test_RP47D_changed_permission_stays_a_prerequisite(self):
        target, _, owner, token, _ = self.independent_previews()
        scope, ops, request = self.ids["scope"], self.inst.logged, new_id()

        def change(entries):
            rev, = self.sql("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id = %s", (scope,))[0]
            return ops.run(principal=self.ids["owner"], request_id=new_id(), operation="permission_revision",
                           args={"scope_id": scope, "expected_revision": rev, "entries": entries})

        (before,), = self.sql("SELECT entries FROM canonical.permission_revision WHERE scope_id = %s"
                              " ORDER BY revision_no DESC LIMIT 1", (scope,))
        try:
            with mock.patch.object(self.kms, "available", False):
                with self.assertRaises(UpmsError):
                    change([{"who": "owner", "rights": "r-cm"}])
                refusal = self.envelope(self.confirm(token, owner, request))["error"]
                self.assertIs(refusal.get("pending"), True)
                self.assertEqual(self.sql("SELECT 1 FROM canonical.tombstone WHERE logical_or_revision_id = %s",
                                          (target,)), [])
        finally:
            ops.resolve_unresolved()
            change(before)

    def test_RP47_backup_settings_without_a_replica_switch_do_not_hold_a_barrier(self):
        _, _, owner, token, _ = self.independent_previews()
        ops = self.inst.logged
        try:
            with mock.patch.object(self.kms, "available", False):
                with self.assertRaises(UpmsError) as blocked:
                    backup.set_config(ops, owner=self.ids["owner"], replica_enabled=False, targets=[],
                                      recovery_public_key=None, signing_public_key=None)
                self.assertIs(blocked.exception.fields.get("pending"), True)
                position = ops.log.head
                reply = self.envelope(self.confirm(token, owner))["error"]
                self.assertEqual(reply.get("outcome"), "committed")
                self.assertNotIn(position, ops.log.resolved())
        finally:
            ops.resolve_unresolved()

    def test_RP47_repeat_confirmation_waits_without_holding_another_barrier(self):
        _, target, owner, first, second = self.independent_previews()
        ops = self.inst.logged
        try:
            with mock.patch.object(self.kms, "available", False):
                self.assertEqual(self.envelope(self.confirm(first, owner))["error"]["outcome"], "committed")
                repeated = self.envelope(self.confirm(first, owner))["error"]
                self.assertIs(repeated.get("pending"), True)
                repeat_position = ops.log.head
                self.assertEqual(ops.log.entry(repeat_position).body["allocated_ids"], [])
                answer = self.envelope(self.confirm(second, owner))["error"]
                self.assertEqual(answer.get("outcome"), "committed")
                self.assertNotIn(repeat_position, ops.log.resolved())
                self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone WHERE logical_or_revision_id = %s",
                                          (target,)), [(1,)])
        finally:
            ops.resolve_unresolved()

    def test_RP47_no_outside_copy_attestation_waits_without_holding_another_barrier(self):
        _, target, owner, first, second = self.independent_previews()
        identity = self.envelope(self.confirm(first, owner))["result"]["deletion_id"]
        self.finish_purge(identity, states=("managed_complete",))
        ops = self.inst.logged
        offered = self.outside_question(identity, owner)
        try:
            with mock.patch.object(self.kms, "available", False):
                answer, = self.outside_answer(offered, owner)["result"]["items"]
                self.assertIs(answer.get("pending"), True)
                position = ops.log.head
                self.assertEqual(self.envelope(self.confirm(second, owner))["error"].get("outcome"), "committed")
                self.assertNotIn(position, ops.log.resolved())
                self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone WHERE logical_or_revision_id = %s",
                                          (target,)), [(1,)])
        finally:
            ops.resolve_unresolved()

    def test_RP47_tag_waits_only_if_it_can_change_this_confirmation(self):
        target, tag_target, owner, independent, dependent = self.independent_previews()
        ops = self.inst.logged
        try:
            with mock.patch.object(self.kms, "available", False):
                with self.assertRaises(UpmsError) as blocked:
                    ops.run(principal=self.ids["owner"], request_id=new_id(), operation="restriction_tag",
                            args={"target": tag_target, "tag": "rp47_unknown_tag"})
                self.assertIs(blocked.exception.fields.get("pending"), True)
                position = ops.log.head
                self.assertEqual(self.envelope(self.confirm(independent, owner))["error"].get("outcome"), "committed")
                self.assertIs(self.envelope(self.confirm(dependent, owner))["error"].get("pending"), True)
                self.assertNotIn(position, ops.log.resolved())
                self.assertEqual(self.sql("SELECT logical_or_revision_id FROM canonical.tombstone"
                                          " WHERE logical_or_revision_id = ANY(%s)", ([target, tag_target],)),
                                 [(target,)])
        finally:
            ops.resolve_unresolved()

    def test_RP47_reconnect_uses_live_order_without_a_client_retry(self):
        target, _, owner, token, _ = self.independent_previews()
        ops, log = self.inst.logged, self.inst.logged.log
        standby = mock.Mock(active=True, startup_pending=False, startup_replay=False, gated=False, log_conflicted=False,
                            log_copy=None)
        reachable = False

        def append(position, framed):
            if not reachable:
                raise recovery_log.CopyUnavailable

        try:
            with mock.patch.object(self.kms, "available", False):
                self.assertEqual(self.revise(conn=owner, write_others=True)["error"], "payload_unavailable")
                grant = log.head
                with mock.patch.object(log, "offsite", SimpleNamespace(append=append)):
                    self.assertIs(self.envelope(self.confirm(token, owner))["error"].get("pending"), True)
                    barrier = log.head
                    reachable = True
                    with (mock.patch.object(ops, "replica", standby),
                          mock.patch.object(ops, "_reconcile_replica_configuration")):
                        standby.startup_replay = True
                        with self.assertRaises(UpmsError):
                            ops.retry_replica()
                        self.assertNotIn(barrier, log.resolved())
                        standby.startup_replay = False
                        with self.assertRaises(UpmsError):
                            ops.retry_replica()
                    self.assertNotIn(grant, log.resolved())
                    self.assertEqual(log.resolved()[barrier].body["kind"], "commit")
                    self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone"
                                              " WHERE logical_or_revision_id = %s", (target,)), [(1,)])
        finally:
            ops.resolve_unresolved()

    def test_RP47_transitive_dependency_waits_when_kms_returns_mid_pass(self):
        _, _, owner, token, _ = self.independent_previews()
        ops = self.inst.logged
        with mock.patch.object(self.kms, "available", False):
            for write_others in (True, False):
                self.assertEqual(self.revise(conn=owner, write_others=write_others)["error"], "payload_unavailable")
        first, second = ops.log.unresolved_positions()[-2:]
        seal = Txn.seal
        hit = False

        def first_outage(txn, subject, scope, purpose, value):
            nonlocal hit
            if not hit and purpose == "result" and "session_id" in value:
                hit = True
                raise crypto.KmsUnavailable()
            return seal(txn, subject, scope, purpose, value)

        try:
            with mock.patch.object(Txn, "seal", first_outage):
                self.assertIsNone(self.envelope(self.confirm(token, owner))["error"])
                self.assertTrue(hit)
                self.assertNotIn(first, ops.log.resolved())
                self.assertNotIn(second, ops.log.resolved())
        finally:
            ops.resolve_unresolved()

    def test_W66_unrelated_grant_may_wait_while_barrier_is_decided(self):
        target = self.direct("W66 deletion after unrelated grant")
        self.direct("W66 unrelated event")
        owner = self.connection("cli")
        token, _, _ = self.preview([target], owner)
        start = self.inst.logged.log.head
        with mock.patch.object(self.kms, "available", False):
            grant = self.revise(conn=owner, write_others=True)
            self.assertEqual(grant["error"], "payload_unavailable")
            reply = self.envelope(self.confirm(token, owner))
        self.assertIn("deletion_id", reply["error"])
        entries = self.inst.logged.log.entries()[start:]
        self.assertEqual([e.body["kind"] for e in entries], ["session_grant", "deletion_barrier", "commit"])
        self.assertEqual(entries[-1].body["decides"], entries[1].position)
        self.restart()
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.outbox WHERE event_kind = 'deletion_barrier'"
                                  " AND refs ? %s", (reply["error"]["deletion_id"],)), [(1,)])
        self.assertIn(entries[0].position, self.inst.logged.log.resolved())



    def test_W66_unrelated_void_waiting_for_its_receipt_does_not_block(self):
        target = self.direct("W66 barrier behind an older void")
        self.direct("W66 kept")
        owner = self.connection("cli")
        token, _, _ = self.preview([target], owner)
        ops = self.inst.logged
        grant = ops.handlers["session_grant"]
        with mock.patch.object(grant, "_current", side_effect=(0, 1)), fail_decision_append(ops.log):
            blocked = self.revise(conn=owner, write_others=True)
        self.assertEqual(blocked["error"], "recovery_log_unavailable")
        prior = ops.log.head
        self.assertEqual(self.sql("SELECT outcome FROM canonical.idempotency WHERE log_position = %s",
                                  (prior,)), [("void",)])
        with mock.patch.object(self.kms, "available", False):
            reply = self.envelope(self.confirm(token, owner))
        self.assertEqual(reply["error"]["status"], "requested")
        self.assertNotIn(prior, ops.log.resolved())
        ops.resolve_unresolved()
        self.assertEqual(ops.log.resolved()[prior].body["kind"], "void")

    def test_W66_open_cancellation_blocks_its_own_barrier(self):
        target = self.direct("W66 own cancellation")
        self.direct("W66 kept")
        owner = self.connection("cli")
        planned, _, _ = self.preview({"plan": {"logical_id": self.logical(target)}}, owner)
        first = self.envelope(self.confirm(planned, owner))["result"]["deletion_id"]
        with mock.patch.object(self.kms, "available", False):
            cancellation = self.envelope(self.send(owner, "cancel_deletion", deletion_id=first, request_id=new_id()))
            self.assertEqual(cancellation["error"]["reason"], "kms")
            self.sql("UPDATE canonical.deletion SET execute_at = clock_timestamp() - interval '1 second'"
                     " WHERE deletion_id = %s", (first,))
            with self.assertRaises(UpmsError) as held:
                self.inst.purge._execute(first)
            self.assertEqual(held.exception.fields["reason"], "kms")
            self.assertEqual(self.state_of(first), "scheduled")
            self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone WHERE logical_or_revision_id = %s",
                                      (target,)), [(0,)])
        self.inst.logged.resolve_unresolved()

    def test_W66_unrelated_cancellation_may_wait(self):
        target, other = self.direct("W66 scheduled"), self.direct("W66 immediate")
        self.direct("W66 kept")
        owner = self.connection("cli")
        planned, _, _ = self.preview({"plan": {"logical_id": self.logical(target)}}, owner)
        immediate, _, _ = self.preview([other], owner)
        first = self.envelope(self.confirm(planned, owner))["result"]["deletion_id"]
        with mock.patch.object(self.kms, "available", False):
            cancellation = self.envelope(self.send(owner, "cancel_deletion", deletion_id=first, request_id=new_id()))
            self.assertEqual(cancellation["error"]["reason"], "kms")
            reply = self.envelope(self.confirm(immediate, owner))
        self.assertEqual(reply["error"]["status"], "requested")
        self.assertEqual(self.state_of(first), "scheduled")
        self.inst.logged.resolve_unresolved()
        self.assertEqual(self.state_of(first), "cancelled")

    def test_W66_grant_for_barrier_session_decides_before_the_barrier(self):
        target = self.own("W66 grant-controlled target")
        self.own("W66 kept")
        owner = self.connection("cli")
        token, _, _ = self.preview([target], self.mcp)
        seal = Txn.seal

        def block_grant(txn, subject, scope, purpose, value):
            if purpose == "result" and "session_id" in value and "barrier_cutoff" in value:
                raise crypto.KmsUnavailable()
            return seal(txn, subject, scope, purpose, value)

        request = new_id()
        with mock.patch.object(Txn, "seal", block_grant):
            refused = self.revise(conn=owner, write_own=False)
            self.assertEqual(refused["error"], "payload_unavailable")
            reply = self.envelope(self.confirm(token, self.mcp, request))
        self.assertEqual(reply["error"]["reason"], "kms")
        self.assertNotIn("deletion_id", reply["error"])
        self.envelope(self.confirm(token, self.mcp, request))
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.deletion WHERE target_revisions ? %s", (target,)),
                         [(0,)])

    def test_W66_missing_earlier_copy_prevents_a_barrier_effect(self):
        target = self.direct("W66 blocked prefix")
        self.direct("W66 kept")
        owner = self.connection("cli")
        token, _, _ = self.preview([target], owner)
        log = self.inst.logged.log
        operation_position = log.head + 1

        def append(position, framed):
            if position > operation_position:
                raise recovery_log.CopyUnavailable

        copy = SimpleNamespace(append=append)
        with mock.patch.object(log, "offsite", copy):
            self.assertEqual(self.revise(conn=owner, write_others=True)["error"], "recovery_log_unavailable")
            reply = self.envelope(self.confirm(token, owner))
        self.assertEqual(reply["error"]["error"], "recovery_log_unavailable")
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.deletion WHERE target_revisions ? %s", (target,)),
                         [(0,)])
        self.inst.logged.resolve_unresolved()


class DeferredProof(TestCase):
    """The proof of a deferred result (Amendment 14, D-226): each part of it fails under its own name (F-B48-06)."""

    def answer(self, *, result=(), rows=None, entry=(), decision=(), deletion_row=(), log=None):
        """``deferred_result`` with whole evidence, changed at the named places."""
        def changed(whole, change):
            whole = list(whole)
            for place, value in dict(change).items():
                whole[place] = value
            return tuple(whole)

        ref, digest = b"r" * 32, b"d" * 32
        stored = changed((True, "deletion_barrier", "committed", 9, True, True), result)
        rows = [("owner", ref, digest, 4)] if rows is None else rows
        binding = {"principal": "owner", "request_ref": ref.hex(), "request_digest": digest.hex()}
        state = {"deletion_id": "gone", "scope_id": "scope", "actor_session": None, "targets": []}
        entries = {4: SimpleNamespace(position=4, body={"kind": "deletion_barrier", "result_id": "result", "result_scope": "scope",
                                                       "request_binding": binding, "replayable_state": state, **dict(entry)}),
                   5: SimpleNamespace(position=5, body={"kind": "commit", "decides": 4, "result_ref": "result",
                                                       "canonical_position": 9, **dict(decision)})}
        ops = mock.Mock(**{"log.pending": (), "log.entry.side_effect": log or entries.get,
                           "log.resolved.return_value": {4: entries[5]}})
        conn = mock.Mock()
        conn.execute.side_effect = [mock.Mock(**{"fetchone.return_value": stored}), mock.Mock(**{"fetchall.return_value": rows})]
        row = {"log_position": 4, "barrier_position": 9, "scope_id": "scope", "principal": "owner", "actor_session": None}
        cursor = conn.cursor.return_value = mock.MagicMock()
        cursor.__enter__.return_value.execute.return_value.fetchone.return_value = (
            None if deletion_row is None else {**row, **dict(deletion_row)})
        return deletion.deferred_result(ops, conn, "result")

    def test_p54l_each_missing_part_of_the_proof_has_its_own_name(self):
        self.assertEqual(self.answer(), ({"deletion_id": "gone", "status": "requested"}, "scope"))
        damage = {"error": "payload_unavailable", "reason": "result"}
        no_proof = {"error": "recovery_log_unavailable"}
        for name, change, expected in (
                ("no marker", {"result": {0: None}}, damage),
                ("a marker of another outcome", {"result": {2: "void"}}, damage),
                ("no binding", {"rows": []}, damage),
                ("a binding without its entry", {"rows": [("owner", b"r" * 32, b"d" * 32, None)]}, damage),
                ("another deletion", {"deletion_row": {"barrier_position": 8}}, damage),
                ("no deletion row", {"deletion_row": None}, damage),                    # F-B55-08
                ("a deletion row without its scope", {"deletion_row": {"scope_id": None}}, damage),
                ("no entry", {"log": lambda position: None}, no_proof),
                ("an entry of another result", {"entry": {"result_id": "other"}}, no_proof),
                ("a decision of another commit", {"decision": {"canonical_position": 8}}, no_proof),
                ("a log that cannot be read", {"log": mock.Mock(side_effect=local_fault())}, no_proof)):
            with self.subTest(name), self.assertRaises(UpmsError) as refused:
                self.answer(**change)
            self.assertEqual(refused.exception.to_dict(), expected)


class UndecidedDeletion(TestCase):
    def test_p54m_a_deletion_whose_decision_is_out_names_the_log_and_claims_nothing(self):
        """Amendment 14 (D-226): the pending pair only for a request whose entry is proved, which its reply looks up
        itself (F-B55-07)."""
        for name, decision, queued in (("no decision", None, ()), ("another outcome", "void", ()), ("not sent yet", "commit", (5,))):
            decided = {4: SimpleNamespace(position=5, body={"kind": decision})} if decision else {}
            ops = mock.Mock(**{"log.resolved.return_value": decided, "log.pending": queued, "committer.data_dir": None})
            row = {"barrier_ack_at": None, "state": "requested", "log_position": 4}
            with self.subTest(name), mock.patch.object(deletion.reads, "read_snapshot"), \
                    mock.patch.object(deletion, "_row", return_value=row), self.assertRaises(UpmsError) as refused:
                deletion.finish.__wrapped__(ops, "gone")
            self.assertEqual(refused.exception.to_dict(), {"error": "recovery_log_unavailable"})


class Refusal(LogCase):
    def test_W66_pre_entry_append_failure_has_no_pending_pair(self):
        with mock.patch.object(self.local, "append", side_effect=local_fault()), self.assertRaises(UpmsError) as err:
            self.ops.run(principal=self.ids["owner"], request_id=new_id(), operation="permission_revision",
                         args=self.args(OPEN))
        self.assertEqual(err.exception.to_dict(), {"error": "recovery_log_unavailable"})

    def test_W66_durable_decision_and_opening_refusal_are_separate(self):
        request, args = new_id(), self.args()
        self.off.up = False
        with self.assertRaises(UpmsError) as blocked:
            self.set_perms(request, args)
        self.assertEqual(blocked.exception.to_dict(), {"error": "recovery_log_unavailable", "pending": True,
                                                       "request_id": request})
        self.off.up = True
        self.set_perms(request, args)
        with mock.patch.object(self.committer, "open_result", side_effect=crypto.KmsUnavailable()):
            with self.assertRaises(UpmsError) as blocked:
                self.set_perms(request, args)
        self.assertEqual(blocked.exception.to_dict(), {"error": "payload_unavailable", "reason": "kms",
                                                       "request_id": request, "outcome": "committed",
                                                       "result_available": False})

    def test_W66_authorization_and_restore_hold_precede_phase_disclosure(self):
        request, args = new_id(), self.args()
        self.off.up = False
        with self.assertRaises(UpmsError):
            self.set_perms(request, args)
        position = self.log.head
        handler = self.ops.handlers["permission_revision"]
        with mock.patch.object(handler, "authorize", side_effect=UpmsError("forbidden")):
            with self.assertRaises(UpmsError) as denied:
                self.set_perms(request, args)
        self.assertEqual(denied.exception.to_dict(), {"error": "forbidden"})
        self.ops.unresolved.add(position)
        try:
            with self.assertRaises(UpmsError) as held:
                self.set_perms(request, args)
            self.assertEqual(held.exception.to_dict(), {"error": "restore_unresolved", "scope": self.ids["scope"]})
        finally:
            self.ops.unresolved.remove(position)
            self.off.up = True
            self.ops.resolve_unresolved()


class Accounting(TestCase):
    def test_W67_capture_refusals_run_size_only_accounting(self):
        connection = daemon.Connection(mock.Mock(), None)
        acknowledge = connection.daemon.instance.delivery.acknowledge
        caller = mock.Mock()
        for operation in ("save_note", "save_checkpoint", "add_rendering", "capture_turn"):
            with self.subTest(operation=operation), mock.patch.object(connection, "_home_scope"):
                error = UpmsError("replica_unavailable")
                connection._refusal(caller, operation, error, None)
                self.assertEqual(acknowledge.call_args.kwargs["error"], {"error": "replica_unavailable"})
        with (mock.patch.object(connection, "_home_scope"),
              mock.patch.object(connection.daemon.instance.delivery, "acknowledge",
                                side_effect=delivery.EnvelopeTooLarge("fixture")),
              self.assertRaises(UpmsError) as refused):
            connection._refusal(caller, "save_note", UpmsError("replica_unavailable"), None)
        self.assertEqual(refused.exception.to_dict(), {"error": "release_unavailable"})


class Cancellation(TestCase):
    def test_W66_admitted_cancellation_can_commit_after_due_time(self):

        due = datetime(2031, 3, 1, tzinfo=timezone.utc)
        handler = deletion.Operation("deletion_cancel", mock.Mock())
        txn = SimpleNamespace(conn=mock.Mock(), tenant_id=new_id(), committed_at=due + timedelta(seconds=1))
        identity = new_id()
        entry = {"admitted_at": (due - timedelta(seconds=1)).isoformat(),
                 "replayable_state": {"principal": new_id(), "actor_session": None, "deletion_id": identity},
                 "result_id": new_id()}
        with mock.patch.object(deletion, "_row", return_value={"state": "scheduled", "execute_at": due}):
            result = handler.apply_live(txn, entry)
        self.assertEqual(result, {"deletion_id": identity, "status": "cancelled"})


class CancellationAdmission(DeletionFixture):
    def scheduled(self):
        target, owner = self.direct("W66 scheduled cancellation"), self.connection("cli")
        self.direct("W66 retained")
        plan = {"plan": {"logical_id": self.logical(target)}}
        with mock.patch.object(deletion, "DELAY", timedelta(seconds=3)):
            identity = self.drop(plan, owner)["deletion_id"]
        return target, owner, identity

    def cross_due(self, identity):
        remaining, = self.sql("SELECT greatest(0, extract(epoch FROM execute_at - clock_timestamp()))"
                              " FROM canonical.deletion WHERE deletion_id = %s", (identity,))[0]
        Event().wait(float(remaining) + 0.05)

    def test_W66_multipart_admission_crosses_due_after_validation(self):
        _, owner, identity = self.scheduled()
        log = self.inst.logged.log
        head = log.head
        hit = self.inst.logged.hook

        def delay(name):
            if name == "recovery_log.after_operation_part":
                self.cross_due(identity)
            hit(name)

        with (mock.patch.object(recovery_log, "INLINE_OPERATION_BYTES", 64),
              mock.patch.object(self.inst.logged, "hook", side_effect=delay)):
            reply = self.envelope(self.send(owner, "cancel_deletion", deletion_id=identity, request_id=new_id()))
        self.assertEqual(reply["error"], {"error": "deletion_too_late"})
        self.assertTrue(log.entries()[head:])
        self.assertTrue(all(e.body["kind"] == recovery_log.PART_KIND for e in log.entries()[head:]))
        self.assertEqual(self.state_of(identity), "scheduled")
        self.inst.purge._execute(identity)
        self.assertEqual(self.state_of(identity), "requested")

    def test_W66_uncertain_admission_blocks_controller_then_settles_presence_or_absence(self):
        for written in (True, False):
            with self.subTest(written=written):
                target, owner, identity = self.scheduled()
                log, request = self.inst.logged.log, new_id()
                position = log.head + 1
                append = log.local.append

                def uncertain(pos, framed):
                    if pos == position:
                        if written:
                            append(pos, framed)
                        raise local_fault()
                    return append(pos, framed)

                with (mock.patch.object(log.local, "append", side_effect=uncertain),
                      mock.patch.object(log.local, "sync", side_effect=local_fault())):
                    first = self.envelope(self.send(owner, "cancel_deletion", deletion_id=identity, request_id=request))
                    self.assertEqual(first["error"], {"error": "recovery_log_unavailable"})
                    self.cross_due(identity)
                    settled = log.settle
                    # Fail reconciliation while checking that neither caller nor controller can write.
                    with mock.patch.object(log, "settle", wraps=settled) as reconcile:
                        with self.assertRaises(UpmsError) as blocked:
                            self.inst.purge._execute(identity)
                        self.assertEqual(blocked.exception.code, "recovery_log_unavailable")
                        late = self.envelope(self.send(owner, "cancel_deletion", deletion_id=identity,
                                                       request_id=new_id()))
                        self.assertEqual(late["error"], {"error": "recovery_log_unavailable"})
                        self.assertEqual(reconcile.call_count, 2)
                    self.assertEqual(log.head, position - 1)
                    self.assertEqual(self.state_of(identity), "scheduled")
                if written:
                    due, = self.sql("SELECT execute_at FROM canonical.deletion WHERE deletion_id = %s", (identity,))[0]
                    stored = recovery_log.parse(log.key, log.local.frames()[-1])
                    self.assertLess(datetime.fromisoformat(stored.body["admitted_at"]), due)
                    self.inst.purge._execute(identity)
                    self.assertEqual(self.state_of(identity), "cancelled")
                    self.assertEqual([e.body["kind"] for e in log.entries()[position - 1:]],
                                     ["deletion_cancel", "commit"])
                    retry = self.envelope(self.send(owner, "cancel_deletion", deletion_id=identity, request_id=request))
                    self.assertEqual(retry["result"]["status"], "cancelled")
                    self.restart()
                    self.assertEqual(self.state_of(identity), "cancelled")
                else:
                    self.inst.purge._execute(identity)
                    self.assertEqual(self.state_of(identity), "requested")
                self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone WHERE logical_or_revision_id = %s",
                                          (target,)), [(int(not written),)])


class HeldDecision(DeletionFixture):
    def test_W66_a_dependency_refusal_is_chosen_again_after_the_barrier_commit(self):
        """A key failure ends the first attempt. A retry commits the barrier before that refusal is accounted."""
        self.direct("W66 kept record")
        target, request = self.direct("W66 dependency race"), new_id()
        args = {"target_revision": target, "retraction": True, "request_id": request}
        sending = self.ok(self.mcp, "expand", revision=target)["right_id"]
        self.ok(self.mcp, "begin_send", right_id=sending)
        self.addCleanup(self.ok, self.mcp, "end_send", right_id=sending)
        first, second = self.connection("cli"), self.connection("cli")
        seal, refuse, failed, held, account = Txn.seal, first._refusal, [], Event(), Event()

        def once(txn, subject, scope, purpose, doc):
            if purpose == "result" and isinstance(doc, dict) and doc.get("status") == "applied" and not failed:
                failed.append(None)
                raise crypto.KmsUnavailable()
            return seal(txn, subject, scope, purpose, doc)

        def refusal(caller, operation, error, *rest, **named):
            if error.code == "payload_unavailable" and not held.is_set():
                self.assertEqual(error.fields["pending"], True)
                held.set()
                self.assertTrue(account.wait(20))
            return refuse(caller, operation, error, *rest, **named)

        with ThreadPoolExecutor(1) as pool, mock.patch.object(Txn, "seal", once), \
                mock.patch.object(first, "_refusal", side_effect=refusal):
            reply = pool.submit(first.handle, {"id": 1, "op": "correct", "args": args})
            try:
                self.assertTrue(held.wait(8))
                self.assertEqual(second.handle({"id": 2, "op": "correct", "args": args}),
                                 {"id": 2, "error": "barrier_deadline_failed"})
            finally:
                account.set()
            self.assertEqual(reply.result(timeout=9), {"id": 1, "error": "barrier_deadline_failed"})

    def test_W66_retry_accounts_on_the_right_side_of_barrier_commit(self):
        self.direct("W66 kept record")
        for hold_commit, decide_before_accounting in ((True, False), (False, False), (True, True)):
            with self.subTest(hold_commit=hold_commit, decide_before_accounting=decide_before_accounting):
                target = self.direct("W66 confirmation commit race")
                owner, observer = self.connection("cli"), self.connection("cli")
                request = new_id()
                args = {"target_revision": target, "retraction": True, "request_id": request}
                sending = self.ok(self.mcp, "expand", revision=target)["right_id"]
                self.ok(self.mcp, "begin_send", right_id=sending)
                sender_open = True
                count = "SELECT count(*) FROM canonical.release WHERE operation = 'correct' AND entry_kind = 'size_only'"
                (before,), = self.sql(count)
                log = self.inst.logged.log
                position = log.head + 1
                sealing, commit, provisional, deciding, finish, account = (Event() for _ in range(6))
                seal, append, refuse = Txn.seal, log.local.append, observer._refusal

                def slow(txn, subject, scope, purpose, doc):
                    if hold_commit and purpose == "result" and isinstance(doc, dict) and doc.get("status") == "applied":
                        sealing.set()
                        self.assertTrue(commit.wait(8))
                    return seal(txn, subject, scope, purpose, doc)

                def pause(pos, framed):
                    if pos == position + 1:
                        deciding.set()
                        if hold_commit:
                            self.assertTrue(finish.wait(10))
                    return append(pos, framed)

                def refusal(caller, operation, error, *args, **kwargs):
                    if error.code == "pending":
                        provisional.set()
                        if decide_before_accounting:
                            self.assertTrue(account.wait(8))
                    return refuse(caller, operation, error, *args, **kwargs)

                with (ThreadPoolExecutor(2) as clients, mock.patch.object(Txn, "seal", slow),
                      mock.patch.object(log.local, "append", side_effect=pause),
                      mock.patch.object(observer, "_refusal", side_effect=refusal)):
                    first = clients.submit(owner.handle, {"id": 1, "op": "correct", "args": args})
                    try:
                        self.assertTrue((sealing if hold_commit else deciding).wait(8))
                        retry = clients.submit(observer.handle, {"id": 2, "op": "correct", "args": args})
                        if hold_commit:
                            self.assertTrue(provisional.wait(4))
                            self.assertFalse(retry.done())
                            commit.set()
                            self.assertTrue(deciding.wait(8))
                        self.assertEqual(first.result(timeout=5), {"id": 1, "error": "barrier_deadline_failed"})
                        if decide_before_accounting:
                            finish.set()
                            with self.inst.logged._operation_lock():
                                self.assertIn(position, log.resolved())
                        else:
                            self.assertEqual(retry.result(timeout=5), {"id": 2, "error": "barrier_deadline_failed"})
                            self.assertEqual(self.sql(count), [(before + 2,)])
                            if hold_commit:
                                self.assertEqual(observer.handle({"id": 4, "op": "correct", "args": args}),
                                                 {"id": 4, "error": "barrier_deadline_failed"})
                        self.assertEqual(self.sql("SELECT state FROM canonical.release_right WHERE right_id = %s",
                                                  (sending,)), [("sending",)])
                        self.ok(self.mcp, "end_send", right_id=sending)
                        sender_open = False
                        if decide_before_accounting:
                            account.set()
                            self.assertTrue(self.envelope(retry.result(timeout=5)["result"])["result"]["replayed"])
                            self.assertEqual(self.sql(count), [(before + 2,)])
                        else:
                            reply = observer.handle({"id": 3, "op": "correct", "args": args})
                            envelope = self.envelope(reply["result"])
                            if hold_commit:
                                self.assertNotIn(position, log.resolved())
                                self.assertEqual(envelope["error"], {"error": "pending", "request_id": request})
                            else:
                                self.assertTrue(envelope["result"]["replayed"])
                    finally:
                        commit.set()
                        finish.set()
                        account.set()
                        if sender_open:
                            self.ok(self.mcp, "end_send", right_id=sending)
                with self.inst.logged._operation_lock():
                    self.assertIn(position, log.resolved())

    def test_W66_reply_fence_rechecks_the_operation_right_after_waiting(self):
        target = self.direct("W66 target with changing authority")
        self.direct("W66 kept record")
        observer = self.connection("cli")
        ops, position = self.inst.logged, self.inst.logged.log.head + 1
        request = new_id()
        args = {"target_revision": target, "retraction": True, "request_id": request}
        sending = self.ok(self.mcp, "expand", revision=target)["right_id"]
        self.ok(self.mcp, "begin_send", right_id=sending)
        scope = self.ids["scope"]
        update = "UPDATE canonical.permission_revision SET entries = %s WHERE scope_id = %s AND revision_no = %s"
        (revision, rights), = self.sql("SELECT revision_no, entries FROM canonical.permission_revision"
                                       " WHERE scope_id = %s ORDER BY revision_no DESC LIMIT 1", (scope,))

        def revoke(*_):
            self.sql(update, (Jsonb([{"who": "owner", "rights": "r-cm"}]), scope, revision))
            raise UpmsError("barrier_deadline_failed")

        try:
            self.assertEqual(observer.handle({"id": 1, "op": "correct", "args": args}),
                             {"id": 1, "error": "barrier_deadline_failed"})
            entry = ops.log.entry(position).body
            with (mock.patch.object(release, "wait_for_senders", side_effect=revoke) as waited,
                  ops._working_on(entry["request_binding"]), self.assertRaises(UpmsError) as denied):
                ops._retry_pending(entry["request_binding"], request)
            waited.assert_called_once()
            self.assertEqual(denied.exception.to_dict(), {"error": "forbidden"})
        finally:
            self.sql(update, (Jsonb(rights), scope, revision))
            self.ok(self.mcp, "end_send", right_id=sending)

    def test_owner_controls_account_log_refusals_but_exempt_early_refusals(self):
        owner = self.connection("cli")
        blocked = UpmsError("recovery_log_unavailable")
        admitted = UpmsError("recovery_log_unavailable")
        admitted._validate_reply = mock.Mock()                 # the validation supplied by §14.2
        options = {"credential": self.secret["owner"].hex(), "reason": "fixture", "request_id": new_id()}
        review = {"scope": self.ids["scope"], "restore_id": new_id(), "eligible_processors": [],
                  "entries": [], "default_session_grant": {}}
        for operation, args, patch, accounted in (
                ("backup_config_set", {"replica_enabled": False},
                 mock.patch.object(self.inst.logged.log, "append", side_effect=local_fault()), True),
                ("restore_review", review, mock.patch.object(restore, "review", side_effect=blocked), False),
                ("restore_review", review, mock.patch.object(restore, "review", side_effect=admitted), True)):
            with self.subTest(operation=operation, accounted=accounted), patch as fault:
                query = "SELECT count(*) FROM canonical.release WHERE operation = %s AND entry_kind = 'size_only'"
                (before,), = self.sql(query, (operation,))
                bare = {"id": 7, "error": "recovery_log_unavailable"}
                self.assertEqual(self.call(owner, operation, **options, **args), bare)
                self.assertEqual(self.sql(query, (operation,)), [(before + accounted,)])
                with mock.patch.dict(self.inst.delivery.failpoints.armed, {"account.before_commit": "fail"}):
                    self.assertEqual(self.call(owner, operation, **options, **args),
                                     {"id": 7, "error": "release_unavailable"} if accounted else bare)
                self.assertEqual(fault.call_count, 2)
                self.assertEqual(self.call(owner, operation, **{**options, "credential": self.secret["mcp"].hex()}, **args),
                                 {"id": 7, "error": "forbidden", "reason": "reauthentication_required"})
                self.assertEqual(self.call(owner, operation, **options, unexpected=True)["error"], "plan_invalid")
                self.assertEqual(self.sql(query, (operation,)), [(before + accounted,)])
        admitted._validate_reply.assert_called_once()

    def test_W68_a_reissue_that_the_database_stops_is_answered_on_the_same_connection(self):
        """D4 §14.4 step 3: the blocked prerequisite is reported. §13.1: only with its entry, else the refusal alone."""
        owner = self.connection("cli")
        args = {"credential": self.secret["owner"].hex(), "reason": "fixture", "request_id": new_id(),
                "position": 1, "choice": "reissue"}
        query = "SELECT count(*) FROM canonical.release WHERE operation = 'restore_resolve' AND entry_kind = 'size_only'"
        outage, head = database_outage(), self.inst.logged.log.head
        (before,), = self.sql(query)

        def answer():
            try:
                return self.call(owner, "restore_resolve", **args)
            except psycopg.Error:
                return "the connection closes without an answer"

        for name in ("a read of the request", "the owner's entry"):
            place = ((self.inst.committer, "stored") if name == "a read of the request" else (restore, "_verified_owner"))
            with self.subTest(name), mock.patch.object(*place, side_effect=outage):
                self.assertEqual(answer(), {"id": 7, "error": "payload_unavailable", "reason": "database"})
                before += 1
                self.assertEqual(self.sql(query), [(before,)])
                with mock.patch.object(release, "account", side_effect=outage):
                    self.assertEqual(answer(), {"id": 7, "error": "release_unavailable"})
                self.assertEqual(self.sql(query), [(before,)])
            with self.subTest(name, fault="an error of the program"), \
                    mock.patch.object(*place, side_effect=psycopg.OperationalError("fixture")):
                self.assertEqual(answer(), {"id": 7, "error": "release_unavailable"})       # §18: no outage
        self.assertEqual(self.inst.logged.log.head, head)

    def test_Q4_final_required_part_has_no_pending_pair_until_operation_append(self):
        target, owner = self.direct("Q4 final part target"), self.connection("cli")
        self.direct("Q4 remaining record")
        token = self.preview([target], owner)[0]
        request = new_id()
        log = self.inst.logged.log
        head, acknowledged = log.head, []
        blocked = recovery_log.PART_KIND

        def copy(position, framed):
            body = recovery_log.parse(log.key, framed).body
            if body["kind"] == blocked:
                raise recovery_log.CopyUnavailable
            acknowledged.append(position)

        with (mock.patch.object(recovery_log, "INLINE_OPERATION_BYTES", 1),
              mock.patch.object(log, "offsite", SimpleNamespace(append=copy))):
            first = self.envelope(self.confirm(token, owner, request))["error"]
            self.assertEqual(first, {"error": "recovery_log_unavailable"})
            part = log.entry(head + 1)
            self.assertEqual((log.head, part.body["kind"], acknowledged),
                             (head + 1, recovery_log.PART_KIND, []))
            self.assertEqual(self.sql("SELECT 1 FROM canonical.tombstone WHERE logical_or_revision_id = %s",
                                      (target,)), [])
            blocked = "commit"
            second = self.envelope(self.confirm(token, owner, request))["error"]
            self.assertEqual(second, {"error": "recovery_log_unavailable", "pending": True, "request_id": request})
            entry = log.entry(head + 2)
            self.assertEqual((entry.body["kind"], entry.body["state_parts"]["positions"], acknowledged),
                             ("deletion_barrier", [part.position], [head + 1, head + 2]))
            blocked = None
            self.assertTrue(self.envelope(self.confirm(token, owner, request))["result"]["replayed"])
            self.assertEqual(log.head, head + 3)
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone WHERE logical_or_revision_id = %s",
                                  (target,)), [(1,)])

    def test_RETRY1_matching_retry_observes_work_before_decision_append(self):
        target, owner = self.direct("RETRY1 saved correction"), self.connection("cli")
        observer = self.connection("cli")
        request = new_id()
        args = {"target_revision": target, "retraction": True, "request_id": request}
        changed = {**args, "target_revision": self.direct("another correction target")}
        ops, held, resume = self.inst.logged, Event(), Event()
        append = ops.log.local.append
        position = ops.log.head + 1

        def pause(pos, framed):
            if pos == position + 1:
                held.set()
                self.assertTrue(resume.wait(12))
            return append(pos, framed)

        with ThreadPoolExecutor(max_workers=2) as clients, mock.patch.object(ops.log.local, "append", side_effect=pause):
            original = clients.submit(owner.handle, {"id": 20, "op": "correct", "args": args})
            try:
                self.assertTrue(held.wait(8))
                self.assertNotIn(position, ops.log.resolved())
                retry = clients.submit(observer.handle, {"id": 21, "op": "correct", "args": args})
                self.assertEqual(self.envelope(retry.result(timeout=4)["result"])["error"],
                                 {"error": "pending", "request_id": request})
                with mock.patch.dict(self.inst.delivery.failpoints.armed, {"account.before_commit": "fail"}):
                    self.assertEqual(observer.handle({"id": 24, "op": "correct", "args": args}),
                                     {"id": 24, "error": "release_unavailable"})
                reply = observer.handle({"id": 22, "op": "correct", "args": changed})
                self.assertEqual(self.envelope(reply["result"])["error"], {"error": "idempotency_conflict"})
                scope = self.ids["scope"]
                (revision, rights), = self.sql("SELECT revision_no, entries FROM canonical.permission_revision"
                                               " WHERE scope_id = %s ORDER BY revision_no DESC LIMIT 1", (scope,))
                update = "UPDATE canonical.permission_revision SET entries = %s WHERE scope_id = %s AND revision_no = %s"
                self.sql(update, (Jsonb([{"who": "owner", "rights": "r-cm"}]), scope, revision))
                try:
                    denied = observer.handle({"id": 25, "op": "correct", "args": args})
                    self.assertEqual(self.envelope(denied["result"])["error"], {"error": "forbidden"})
                finally:
                    self.sql(update, (Jsonb(rights), scope, revision))
            finally:
                resume.set()
            self.assertIsNone(self.envelope(original.result(timeout=6)["result"])["error"])
        self.assertEqual(ops.log.resolved()[position].body["kind"], "commit")
        self.assertEqual(ops.log.head, position + 1)
        self.assertTrue(self.envelope(observer.handle({"id": 23, "op": "correct", "args": args})["result"])
                        ["result"]["replayed"])

    def test_W66_immediate_log_failure_waits_for_the_fence(self):
        target, owner = self.direct("W66 log failure while a sender is held"), self.connection("cli")
        self.direct("W66 keep another target")
        token, _, _ = self.preview([target], owner)
        sending = self.ok(self.mcp, "expand", revision=target)["right_id"]
        self.ok(self.mcp, "begin_send", right_id=sending)
        log, request, failed = self.inst.logged.log, new_id(), Event()
        position = log.head + 1
        append = log.local.append

        def refuse(pos, framed):
            if pos == position + 1:
                failed.set()
                raise local_fault()
            return append(pos, framed)

        args = {"confirmation_token": token, "request_id": request}
        with ThreadPoolExecutor(max_workers=1) as client, mock.patch.object(log.local, "append", side_effect=refuse):
            answer = client.submit(owner.handle, {"id": 41, "op": "delete_confirm", "args": args})
            self.assertTrue(failed.wait(8))
            with self.assertRaises(TimeoutError):
                answer.result(timeout=0.1)
            self.assertEqual(answer.result(timeout=6), {"id": 41, "error": "barrier_deadline_failed"})
            self.ok(self.mcp, "end_send", right_id=sending)
            retry = self.envelope(self.confirm(token, owner, request))["error"]
            self.assertEqual(retry, {"error": "recovery_log_unavailable", "pending": True, "request_id": request})
            self.assertNotIn(position, log.resolved())
        self.assertTrue(self.envelope(self.confirm(token, owner, request))["result"]["replayed"])

    def test_W66_deadline_and_accounting_precede_a_held_decision_append(self):
        for operation, accounting in (("delete_confirm", True), ("correct", True), ("redact", True),
                                      ("delete_confirm", False), ("set_session_grant", True)):
            with self.subTest(operation=operation, accounting=accounting):
                target = self.direct("W66 held sender target")
                self.direct("W66 kept")
                owner = self.connection("cli")
                if operation == "delete_confirm":
                    token, _, _ = self.preview([target], owner)
                    args = {"confirmation_token": token}
                elif operation == "redact":
                    args = {"event_revision": target, "remove_spans": [{"byte_start": 0, "byte_end": 1}]}
                elif operation == "set_session_grant":
                    from upms.bootstrap import DEFAULT_SESSION_GRANT

                    args = {"session_id": self.mcp.session_id, "expected_revision": 0,
                            "grant": {**DEFAULT_SESSION_GRANT, "read": False}}
                else:
                    args = {"target_revision": target, "retraction": True}
                sending = self.ok(self.mcp, "expand", revision=target)["right_id"]
                self.ok(self.mcp, "begin_send", right_id=sending)
                args["request_id"] = new_id()
                held, unblock = Event(), Event()
                log = self.inst.logged.log
                position = log.head + 1
                append = log.local.append

                def block(pos, framed):
                    if pos == position + 1:
                        held.set()
                        if not unblock.wait(12):
                            raise AssertionError("fixture did not release the decision append")
                    return append(pos, framed)

                before = self.sql("SELECT count(*) FROM canonical.release WHERE operation = %s", (operation,))
                points = {} if accounting else {"account.before_commit": "fail"}
                with (ThreadPoolExecutor(max_workers=1) as clients,
                      mock.patch.object(log.local, "append", side_effect=block),
                      mock.patch.dict(self.inst.delivery.failpoints.armed, points)):
                    call = clients.submit(owner.handle, {"id": 42, "op": operation, "args": args})
                    try:
                        self.assertTrue(held.wait(8))
                        with self.assertRaises(TimeoutError):
                            call.result(timeout=0.1)
                        self.assertEqual(call.result(timeout=6), {"id": 42, "error":
                                         "barrier_deadline_failed" if accounting else "release_unavailable"})
                        self.assertNotIn(position, log.resolved())
                        self.assertEqual(self.sql("SELECT count(*) FROM canonical.release WHERE operation = %s",
                                                  (operation,)), [(before[0][0] + int(accounting),)])
                    finally:
                        unblock.set()
                        log.settle()       # the append worker is allowed to complete
                        self.ok(self.mcp, "end_send", right_id=sending)
                reply = owner.handle({"id": 43, "op": operation, "args": args})
                result = reply["result"]
                self.assertTrue((result if operation == "set_session_grant" else self.envelope(result)["result"])
                                ["replayed"], reply)


class ReplyCuts(DeletionFixture):
    """Cuts that an outside review found between a refusal and its record."""
    def request_with_open_send(self):
        self.direct("Review control record")
        target = self.direct("Review reply cut target")
        right = self.ok(self.mcp, "expand", revision=target)["right_id"]
        self.ok(self.mcp, "begin_send", right_id=right)
        self.addCleanup(self.ok, self.mcp, "end_send", right_id=right)
        return {"target_revision": target, "retraction": True, "request_id": new_id()}, right

    def assert_sending(self, right):
        self.assertEqual(self.sql("SELECT state FROM canonical.release_right WHERE right_id=%s", (right,)),
                         [("sending",)])

    def test_W66_a_commit_found_by_the_refusal_waits_for_its_senders(self):
        args, right = self.request_with_open_send()
        first, second = self.connection("cli"), self.connection("cli")
        ops = self.inst.logged
        watch, seal = ops._watch_fence, Txn.seal
        observed, resume = Event(), Event()
        failed = []

        def fail_once(txn, subject, scope, purpose, doc):
            if purpose == "result" and isinstance(doc, dict) and doc.get("status") == "applied" and not failed:
                failed.append(True)
                raise crypto.KmsUnavailable()
            return seal(txn, subject, scope, purpose, doc)

        def pause_after_watch(*a):
            try:
                return watch(*a)
            except UpmsError as error:
                if error.code == "payload_unavailable" and current_thread().name.startswith("first-cut"):
                    observed.set()
                    self.assertTrue(resume.wait(25))
                raise

        with ThreadPoolExecutor(1, thread_name_prefix="first-cut") as pool, \
                mock.patch.object(Txn, "seal", fail_once), mock.patch.object(ops, "_watch_fence", pause_after_watch):
            original = pool.submit(first.handle, {"id": 1, "op": "correct", "args": args})
            try:
                self.assertTrue(observed.wait(12))
                retry = second.handle({"id": 2, "op": "correct", "args": args})
                self.assertEqual(retry, {"id": 2, "error": "barrier_deadline_failed"})
            finally:
                resume.set()
            wire = original.result(timeout=12)
        self.assert_sending(right)
        self.assertEqual(wire, {"id": 1, "error": "barrier_deadline_failed"})

    def test_W66_an_unreadable_log_entry_does_not_open_the_fence(self):
        args, right = self.request_with_open_send()
        first, second = self.connection("cli"), self.connection("cli")
        log = self.inst.logged.log
        position, load = log.head + 1, log.entry
        self.assertEqual(first.handle({"id": 1, "op": "correct", "args": args}),
                         {"id": 1, "error": "barrier_deadline_failed"})

        for fault in (local_fault(), recovery_log.LogError("fixture damaged entry")):
            def blocked(pos, fault=fault):
                if pos == position:
                    raise fault
                return load(pos)

            with self.subTest(type(fault).__name__), mock.patch.object(log, "entry", side_effect=blocked):
                wire = second.handle({"id": 2, "op": "correct", "args": args})
                self.assert_sending(right)
                self.assertEqual(wire, {"id": 2, "error": "barrier_deadline_failed"})

    def test_p66r_a_withdrawn_caller_cannot_learn_the_deadline_from_an_unreadable_entry(self):
        args, right = self.request_with_open_send()
        first, second = self.connection("cli"), self.connection("cli")
        log = self.inst.logged.log
        position, load = log.head + 1, log.entry
        self.assertEqual(self.call(first, "correct", **args), {"id": 7, "error": "barrier_deadline_failed"})
        (revision, rights), = self.sql("SELECT revision_no, entries FROM canonical.permission_revision"
                                       " WHERE scope_id = %s ORDER BY revision_no DESC LIMIT 1", (self.scope,))
        update = "UPDATE canonical.permission_revision SET entries = %s WHERE scope_id = %s AND revision_no = %s"
        self.addCleanup(self.sql, update, (Jsonb(rights), self.scope, revision))
        self.sql(update, (Jsonb([{"who": "owner", "rights": "r-cm"}]), self.scope, revision))

        def blocked(pos):
            if pos == position:
                raise local_fault()
            return load(pos)

        refused = {"id": 7, "error": "forbidden"}
        def answer():
            wire = self.call(second, "correct", **args)
            if "result" in wire:
                return {"id": wire["id"], **self.envelope(wire["result"])["error"]}
            return wire

        self.assertEqual(answer(), refused)
        with mock.patch.object(log, "entry", blocked), mock.patch.object(
                release, "wait_for_senders", wraps=release.wait_for_senders) as wait:
            self.assertEqual(answer(), refused)
            wait.assert_called()
        self.assert_sending(right)

    def test_W66_another_request_under_the_same_identity_ends(self):
        owner = self.connection("cli")
        first = self.direct("Review committed request")
        other = self.direct("Review different logical arguments")
        rid = new_id()
        args = {"target_revision": first, "retraction": True, "request_id": rid}
        initial = owner.handle({"id": 1, "op": "correct", "args": args})
        self.assertIn("result", initial)
        op = "correct"
        cost = "SELECT count(*) FROM canonical.release WHERE operation=%s AND entry_kind='size_only'"
        before = self.sql(cost, (op,))
        normal, attempts = owner._refusal, []

        def cap(caller, operation, error, *rest, **named):
            attempts.append(error.to_dict())
            if len(attempts) == 4:
                return {"error": "review_attempt_cap"}
            return normal(caller, operation, error, *rest, **named)

        with mock.patch.object(self.inst.logged.log, "settle", side_effect=local_fault()), \
                mock.patch.object(owner, "_refusal", side_effect=cap):
            wire = owner.handle({"id": 2, "op": op, "args": {**args, "target_revision": other}})
        self.assertTrue(len(attempts) <= 2, (attempts, wire, before, self.sql(cost, (op,))))

    def test_W66_a_phase_is_not_disclosed_after_the_right_is_withdrawn(self):
        self.direct("Review retained text")
        target = self.direct("Review phase rights")
        owner = self.connection("cli")
        request = {"target_revision": target, "retraction": True, "request_id": new_id()}
        scope = self.ids["scope"]
        (revision, rights), = self.sql("SELECT revision_no, entries FROM canonical.permission_revision"
                                       " WHERE scope_id = %s ORDER BY revision_no DESC LIMIT 1", (scope,))
        update = "UPDATE canonical.permission_revision SET entries = %s WHERE scope_id = %s AND revision_no = %s"
        seal, refuse = Txn.seal, owner._refusal

        def unavailable(txn, subject, scope, purpose, doc):
            if purpose == "result" and isinstance(doc, dict) and doc.get("status") == "applied":
                raise crypto.KmsUnavailable()
            return seal(txn, subject, scope, purpose, doc)

        def revoke(caller, operation, error, *rest, **named):
            if error.code == "payload_unavailable" and error.fields.get("pending"):
                self.sql(update, (Jsonb([{"who": "owner", "rights": "r-cm"}]), scope, revision))
            return refuse(caller, operation, error, *rest, **named)

        try:
            with mock.patch.object(Txn, "seal", unavailable), mock.patch.object(owner, "_refusal", side_effect=revoke):
                wire = owner.handle({"id": 1, "op": "correct", "args": request})
        finally:
            self.sql(update, (Jsonb(rights), scope, revision))
        self.assertNotIn(request["request_id"], str(wire), wire)


_CUTTING = ContextVar("cutting", default=False)         # the threads of this request, and no background work


@contextmanager
def session_ended(case, text="", *, reached=lambda: True, also=()):
    """End the session of the first statement of this request with ``text`` before the server gets it."""
    execute, cuts, one = psycopg.Cursor.execute, [], RLock()

    def cut(cursor, query, *args, **named):
        with one:                                               # a request can use two threads (§14.2, its fence)
            hit = (not cuts and _CUTTING.get() and isinstance(cursor.connection, serving._Session) and text in str(query)
                   and cursor.connection is not case.inst._serving and reached())
            if hit:
                cuts.append(query)
        if hit:
            for conn in (cursor.connection, *also):
                case.sql("SELECT pg_terminate_backend(%s, 5000)", (conn.info.backend_pid,))
        return execute(cursor, query, *args, **named)

    active = _CUTTING.set(True)
    try:
        with mock.patch.object(psycopg.Cursor, "execute", cut):
            yield cuts
    finally:
        _CUTTING.reset(active)
    case.assertEqual(len(cuts), 1, "the step was never reached")


def recorded_receipt(case, connect, op, args, written):
    """CM-8 for an acknowledgement without an envelope (§§6.2, 13.1): without its size-only entry only
    ``release_unavailable`` is said and the write stands; nothing goes out before the entry; the same request then gets
    its result; each reply has one entry with its own size. ``written()`` counts what the operation writes."""
    def entries():
        return case.sql("SELECT entry_kind, c_ref, e_ref, released_revisions, principal, session_id FROM canonical.release"
                        " WHERE operation = %s ORDER BY commit_position", (op,))

    points, conn, before, count = case.inst.delivery.failpoints, connect(), entries(), written()
    with mock.patch.dict(points.armed, {"account.before_commit": "fail"}):
        refused = case.call(conn, op, **args)
    case.assertEqual({k: v for k, v in refused.items() if k != "id"}, {"error": "release_unavailable"})
    case.assertEqual((written(), entries()), (count + 1, before))
    points._released["account.hold_commit"].clear()
    fired = len(points.fired)
    with ThreadPoolExecutor(1) as pool, mock.patch.dict(points.armed, {"account.hold_commit": "hold"}):
        reply = pool.submit(case.call, conn, op, **args)
        try:
            for _ in range(400):
                if len(points.fired) > fired or reply.done():
                    break
                Event().wait(0.05)
            with case.assertRaises(TimeoutError):
                reply.result(0.2)
            case.assertEqual(entries(), before)
        finally:
            points.release("account.hold_commit")
        first = reply.result(30)["result"]
    again = case.call(connect(), op, **args)["result"]
    case.assertEqual(written(), count + 1)
    session = args["session_id"] if op == "capture_turn" else None
    case.assertEqual(entries()[len(before):], [
        ("size_only", 0, case.inst.delivery.sizer.count(delivery.render(sent)), [], case.ids["owner"], session)
        for sent in (first, again)])
    return first, again


class RecordedReceipts(DeletionFixture):
    """§13.1 over the whole dispatcher. With its real handler, ``capture_turn`` is in ``LiveCaptureAccounting``, the
    restore operations, the backup configuration and a backup run are in ``test_contained_restore_db``, and the four
    controls in ``test_p65``."""

    adapter = True

    # Every operation by what D4 says of its reply. A new one has to be put into one of these.
    ENVELOPE = {"save_note", "save_checkpoint", "explain_access", "add_rendering", "expand", "correct", "suppress",
                "lift_suppression", "redact", "delete_preview", "delete_confirm", "cancel_deletion", "deletion_status",
                "deletion_attest", "get_history", "get_evidence", "record_coordination", "close_coordination",
                "get_overview", "get_context", "search", "discover"}
    CONTROLS = {"set_session_grant", "set_permissions", "set_scope_config", "add_restriction_tag"}
    WRITES = {"capture_direct", "capture_turn", "session_open", "config_apply", "restore_resolve", "restore_review",
              "backup_config_set", "deletion_outside_answer", "index_key_rotate", "rebuild", "approve", "scope_key_rotate",
              "backup_run", "backup_reconcile", "restore_acknowledge", "restore_attest_continuity",
              "restore_repair_payloads", "restore_prepare_live", "backup_kit", "deletion_outside_question"}
    # The owner's reads of the system's state: neither memory content, nor an envelope, nor an acknowledgement.
    SHOWN = {"ping", "status", "hostcheck", "explain_capture", "backup_status", "backup_inventory",
             "restriction_tag_question"}
    INTERNAL = {"begin_send", "end_send"}                   # and those of the index worker

    def count(self, table, **where):
        return self.sql(f"SELECT count(*) FROM {table} WHERE " + " AND ".join(f"{k} = %s" for k in where),
                        tuple(where.values()))[0][0]

    def test_C13_1_7_every_operation_has_its_place(self):
        groups = [self.ENVELOPE, self.CONTROLS, self.WRITES, self.SHOWN, self.INTERNAL,
                  {name for name, (who, _) in daemon.OPERATIONS.items() if who == ("indexer",)}]
        self.assertEqual(sorted(name for group in groups for name in group), sorted(daemon.OPERATIONS))
        self.assertEqual(set(daemon.RECEIPTS), self.WRITES)

    def test_CM8_each_acknowledgement_waits_for_its_entry(self):
        def cli():
            return self.connection("cli")

        def stored(operation):
            return lambda: self.count("canonical.idempotency", operation=operation)

        identity, _ = test_deletion.OutsideQuestion.victim(self)
        shown = self.outside_question(identity)["result"]["confirmation_token"]
        request, turned = new_id(), new_id()                   # one request has one operation (§6.2)
        integration = {"name": "Synthetic client", "build": "1"}
        for op, connect, args, written in (
                ("capture_direct", cli, {"request_id": new_id(), "text": "Record with its entry"},
                 lambda: self.count("canonical.event", channel="direct_entry")),
                ("session_open", lambda: self.connection("mcp"), {"request_id": new_id(), "integration": integration},
                 lambda: self.count("canonical.session", integration_name=integration["name"])),
                ("config_apply", cli, {"request_id": new_id(), "digest": self.cfg.digest}, stored("config_apply")),
                ("deletion_outside_answer", cli, {"confirmation_token": shown, "answer": "yes"}, stored("attestation")),
                ("rebuild", cli, {"request_id": request, "tier": "E1"},
                 lambda: self.count("serving.e1_rebuild", request_id=request)),
                ("index_key_rotate", cli, {"request_id": turned},
                 lambda: self.count("canonical.index_rotation", request_id=turned))):
            with self.subTest(op):
                first, again = recorded_receipt(self, connect, op, args, written)
                first.pop("replayed", None), again.pop("replayed", None)
                self.assertEqual(first, again)

    def entries(self, op):
        return self.sql("SELECT entry_kind, c_ref, e_ref, released_revisions, principal, session_id FROM canonical.release"
                        " WHERE operation = %s ORDER BY commit_position", (op,))

    def test_C13_1_7_every_step_to_the_entry_of_every_write(self):
        """The scope lookup, the size and the commit are one step: where one fails, only ``release_unavailable``."""
        def cannot(*_):
            raise ValueError("a size that cannot be counted")

        inst = self.inst
        faults = (("the commit", lambda: mock.patch.dict(inst.delivery.failpoints.armed, {"account.before_commit": "fail"})),
                  ("the size", lambda: mock.patch.object(inst.delivery.sizer, "count", cannot)),
                  ("the scope", lambda: session_ended(self, "canonical.scope")),
                  ("an outage at the commit", lambda: session_ended(self, "INSERT INTO canonical.release ")))
        for op in sorted(self.WRITES):
            who, reply = daemon.OPERATIONS[op][0], {"outcome": "void", "done": op}
            handler = mock.Mock(return_value=reply)
            with mock.patch.dict(daemon.OPERATIONS, {op: (who, handler)}):
                for name, fault in faults:
                    with self.subTest(op, failed=name), fault():
                        conn, before = self.connection(who[0]), self.entries(op)
                        conn._home = self.scope if name != "the scope" else None
                        self.assertEqual(self.call(conn, op, request_id=new_id()), {"id": 7, "error": "release_unavailable"})
                        handler.assert_called_once()            # the write stands
                        handler.reset_mock()
                    self.assertEqual(self.entries(op), before)
                with self.subTest(op):
                    self.assertEqual(self.call(self.connection(who[0]), op, request_id=new_id()), {"id": 7, "result": reply})
                    size = inst.delivery.sizer.count(delivery.render(reply))
                    self.assertEqual(self.entries(op), [*before, ("size_only", 0, size, [], self.ids["owner"], None)])

    def test_C13_1_7_the_replies_that_the_dispatcher_leaves_alone(self):
        """A reissued deletion's page has its release record; and a restore that stays closed can record nothing."""
        for op, reply, pending in (("restore_resolve", {"reissue_confirmation": {}}, None),
                                   ("restore_attest_continuity", {"state": "restore_unproven"}, "fixture")):
            with self.subTest(op), mock.patch.object(self.inst, "restore_pending", pending), \
                    mock.patch.dict(daemon.OPERATIONS, {op: (("cli",), lambda *_, reply=reply: reply)}):
                before = self.entries(op)
                self.assertEqual(self.call(self.connection("cli"), op, request_id=new_id()), {"id": 7, "result": reply})
                self.assertEqual(self.entries(op), before)

    def test_C13_1_7_after_a_log_conflict_no_reply_that_needs_an_entry_names_it(self):
        """An authorized owner hears the early refusal, and only attributable agent replies need an entry."""
        agent, turn, owner = self.mcp, self.connection("capture"), self.connection("cli")
        core = replica.Core(None, None, None)
        core.log_conflicted = core.startup_replay = True
        named = {"id": 7, "error": "recovery_log_unavailable", "reason": "log_conflict"}
        alone, before = {"id": 7, "error": "release_unavailable"}, self.sql("SELECT count(*) FROM canonical.release")
        with mock.patch.object(self.inst, "replica", core), mock.patch.object(self.inst.committer, "replica", core):
            for conn, op, args, answer in (
                    (agent, "expand", {"revision": new_id()}, alone), (owner, "expand", {"revision": new_id()}, named),
                    (agent, "save_note", {"text": "note"}, alone), (owner, "correct", {}, named),
                    (turn, "capture_turn", {"request_id": new_id(), "session_id": agent.session_id, "role": "user",
                                            "text": "turn"}, alone),
                    (owner, "restore_review", {"credential": self.secret["owner"].hex(), "reason": "fixture"}, named),
                    (owner, "set_permissions", {}, named),
                    (owner, "capture_direct", {"request_id": new_id(), "text": "entry"}, named),
                    (owner, "scope_key_rotate", {}, named), (agent, "begin_send", {"right_id": new_id()}, named),
                    (self.connection("mcp"), "session_open", {}, named)):
                with self.subTest(op, by=conn.transmitter_name):
                    self.assertEqual(self.call(conn, op, **args), answer)
            self.assertEqual(self.call(owner, "backup_status")["result"]["replica_core"], "log_conflict")
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.release"), before)

    def test_C13_1_7_a_rotation_without_its_entry_stands(self):
        """A write without a request identity: §6.2 has no result to return, so a repeat is a write of its own."""
        owner, live = self.connection("cli"), "SELECT count(*) FROM canonical.scope_key_version WHERE scope_id = %s"
        (before,), = self.sql(live, (self.scope,))
        with mock.patch.dict(self.inst.delivery.failpoints.armed, {"account.before_commit": "fail"}):
            self.assertEqual(self.call(owner, "scope_key_rotate"), {"id": 7, "error": "release_unavailable"})
        self.assertEqual((self.sql(live, (self.scope,)), self.entries("scope_key_rotate")), ([(before + 1,)], []))
        self.assertIn("result", self.call(owner, "scope_key_rotate"))
        self.assertEqual(self.sql(live, (self.scope,)), [(before + 2,)])
        self.assertEqual(len(self.entries("scope_key_rotate")), 1)

    def test_C13_1_7_a_replacement_that_was_not_acknowledged_leaves_the_instance_serving(self):
        owner = self.connection("cli")
        frame = {"id": 7, "op": "restore_prepare_live", "args": {
            "credential": self.secret["owner"].hex(), "reason": "fixture", "confirmed": True, "archive_id": new_id(),
            "cut": 1, "signing_public": "fixture"}}
        guarded = {"archive": "synthetic guard"}
        with mock.patch("upms.restore_command.guard_archive", return_value=guarded) as guard:
            with mock.patch.dict(self.inst.delivery.failpoints.armed, {"account.before_commit": "fail"}):
                self.assertEqual(self.d.dispatch(owner, frame), {"id": 7, "error": "release_unavailable"})
            self.assertFalse(self.d.restore_replacement_ready.is_set())
            self.assertIn("result", self.d.dispatch(owner, {"id": 7, "op": "status", "args": {}}))
            self.addCleanup(self.d.cancel_quiesce)
            self.addCleanup(self.d.restore_replacement_ready.clear)
            self.assertEqual(self.d.dispatch(owner, frame), {"id": 7, "result": guarded})
        self.assertEqual((guard.call_count, self.d.restore_replacement_ready.is_set()), (2, True))
        self.assertEqual(self.d.dispatch(owner, {"id": 7, "op": "status", "args": {}})["error"], "restore_incomplete")

    def test_p55e_U8_every_late_reply_says_what_is_proved_of_its_own_request(self):
        """D4 §14.2: "A decided-result delivery refusal instead carries `result_available:false`, the authorized request
        ID and the independently proved outcome when disclosable." It has its entry first (§13.1): for a change with a log
        entry and for one without, for one that was refused before it had an entry, and for maintenance. Nothing decided:
        nothing is said."""
        owner, late = self.connection("cli"), {"error": "payload_unavailable", "reason": "key_deadline"}
        text, tag = {"text": "Record of a late reply"}, {"target": self.direct("Record to restrict"), "tag": "synthetic"}
        targets = {"targets": [], "credential": self.secret["owner"].hex(), "reason": "fixture"}
        entries, points = "SELECT count(*) FROM canonical.release WHERE operation = %s", self.inst.delivery.failpoints
        for op, args, outcome, recorded in (
                ("capture_direct", text, None, True), ("capture_direct", text, "committed", True),
                ("capture_direct", text, "committed", False), ("add_restriction_tag", tag, "committed", True),
                ("add_restriction_tag", tag, "committed", False),
                ("set_scope_config", {"scope_id": self.scope, "expected_revision": 99, "deletion_mode": "review"}, "void", True),
                ("backup_config_set", targets, "committed", True)):
            request, before = {**args, "request_id": new_id()}, self.sql(entries, (op,))[0][0]
            clock, slow = self.late(*((self.inst.delivery, "acknowledge") if outcome else (self.inst.store, "stage")))
            with self.subTest(op=op, outcome=outcome, recorded=recorded):
                with clock, slow, mock.patch.dict(points.armed, {} if recorded else {"account.before_commit": "fail"}):
                    out = self.call(owner, op, **request)
                proved = {"result_available": False, "request_id": request["request_id"], "outcome": outcome}
                self.assertEqual({k: v for k, v in out.items() if k != "id"}, {"error": "release_unavailable"}
                                 if not recorded else {**late, **(proved if outcome else {})})
                self.assertEqual(self.sql(entries, (op,))[0][0] - before, int(recorded))
                again = self.call(owner, op, **request)["result"]
                self.assertEqual(again.get("outcome", "committed"), outcome or "committed")

    def test_p55e_U8_a_late_envelope_names_the_change_that_stands(self):
        """D4 §14.2, as above, for the changes whose reply is an envelope. The same request then gets its result."""
        owner, late = self.connection("cli"), {"error": "payload_unavailable", "reason": "key_deadline"}
        first, second, third, fourth, fifth = (self.direct(f"Record {n} of a late reply") for n in range(5))
        token, _, _ = self.preview([fifth])
        for op, step, args in (
                ("correct", "acknowledge", {"target_revision": first, "replacement": "Record that replaces it"}),
                ("redact", "acknowledge", {"event_revision": second, "remove_spans": [{"byte_start": 0, "byte_end": 6}]}),
                ("suppress", "acknowledge", {"target_revision": third}),
                ("delete_preview", "read", {"targets": [fourth]}),
                ("delete_confirm", "acknowledge", {"confirmation_token": token})):
            request = {**args, "request_id": new_id()}
            clock, slow = self.late(self.inst.delivery, step)
            with self.subTest(op=op):
                with clock, slow:
                    refused = self.call(owner, op, **request)
                answer = self.envelope(refused["result"])["error"] if "result" in refused else refused
                self.assertEqual({k: v for k, v in answer.items() if k != "id"}, {
                    **late, "result_available": False, "request_id": request["request_id"], "outcome": "committed"})
                self.assertIsNone(self.envelope(self.ok(owner, op, **request))["error"])

    def test_p78_a_done_request_whose_result_is_closed_is_named(self):
        """D4 §14.2 (Amendments 14 and 26): "For a surviving decided result blocked at opening, report the applicable
        cause with the delivery details above", with an acknowledgement, an envelope and a page. It has its entry first."""
        owner, kms, unwrap = self.connection("cli"), self.inst.committer.kms, self.inst.committer.kms.unwrap
        points, recorded = self.inst.delivery.failpoints, "SELECT count(*) FROM canonical.release WHERE operation = %s"
        for conn, op, args in ((owner, "capture_direct", {"text": "Record with a closed result"}),
                               (self.mcp, "save_note", {"text": "Note with a closed result"}),
                               (owner, "delete_preview", {"targets": [self.direct("Record to preview")]})):
            request = {**args, "request_id": new_id()}
            if op == "save_note":
                request["declarations"] = test_session_capture.NONE
            done = self.ok(conn, op, **request)
            result, = self.sql("SELECT result_ref FROM canonical.idempotency WHERE operation = %s"
                               " ORDER BY commit_position DESC LIMIT 1", (op,))[0]

            def closed(wrapper, wrapped, context):
                if context.endswith(result.encode()):
                    raise crypto.KmsUnavailable()
                return unwrap(wrapper, wrapped, context)

            for accounted in (True, False):
                before = self.sql(recorded, (op,))[0][0]
                self.inst.committer.key_cache.drop_subject(result)
                with (self.subTest(op=op, accounted=accounted), mock.patch.object(kms, "unwrap", closed),
                      mock.patch.dict(points.armed, {} if accounted else {"account.before_commit": "fail"})):
                    out = self.call(conn, op, **request)
                    answer = self.envelope(out["result"])["error"] if "result" in out else out
                    self.assertEqual({k: v for k, v in answer.items() if k != "id"}, {
                        "error": "payload_unavailable", "reason": "kms", "result_available": False,
                        "request_id": request["request_id"], "outcome": "committed"} if accounted
                        else {"error": "release_unavailable"})
                    self.assertEqual(self.sql(recorded, (op,))[0][0] - before, int(accounted))
            self.assertTrue(done and self.ok(conn, op, **request))

    def test_p78_a_page_that_cannot_be_opened_names_the_change_that_stands(self):
        """D4 §14.2, as above: the request is done, and only its page is not to be had."""
        owner, args = self.connection("cli"), {"request_id": new_id(), "targets": [self.direct("Record to preview")]}
        with mock.patch.object(deletion, "_opened_page", side_effect=crypto.KmsUnavailable()):
            out = self.call(owner, "delete_preview", **args)
        self.assertEqual(self.envelope(out["result"])["error"], {
            "error": "payload_unavailable", "reason": "kms", "result_available": False,
            "request_id": args["request_id"], "outcome": "committed"})
        self.assertIsNone(self.envelope(self.ok(owner, "delete_preview", **args))["error"])

    def test_p55e_U7_a_finished_answer_does_not_pass_a_barrier(self):
        """D4 §13.2, §15: its time is over and its right is revoked; what was checked before does not go out."""
        unit = self.direct("Record to restrict")
        out = self.call(self.mcp, "expand", revision=unit)["result"]
        self.assertIn("Record to restrict", out["content"])
        self.ok(self.connection("cli"), "add_restriction_tag", request_id=new_id(), target=unit, tag="synthetic")
        clock, slow = self.late(release, "begin_send")
        with clock, slow:
            self.assertEqual(self.call(self.mcp, "begin_send", right_id=out["right_id"])["error"], "release_revoked")
        self.assertEqual(self.sql("SELECT state FROM canonical.release_right WHERE right_id = %s", (out["right_id"],)),
                         [("fenced",)])

    def test_T180_U7_a_finished_answer_needs_its_authorization_in_time_and_late(self):
        """§15: after the check the bytes go out only on an otherwise authorized send. A changed source, a right that is
        withdrawn and a lost right each refuse it, with time left and with none."""
        def corrected(unit):
            self.ok(self.connection("cli"), "correct", request_id=new_id(), target_revision=unit, replacement="Corrected")

        def withdrawn(unit):
            self.assertEqual(self.revise(session=session.session_id, read=False)["result"]["outcome"], "committed")

        def cancelled(unit):
            release.cancel(self.inst.committer, out["right_id"])

        for change, code in ((corrected, "release_revoked"), (withdrawn, "release_revoked"),
                             (cancelled, "release_unavailable"), (None, None)):
            for wait in (0, 61):
                with self.subTest(change=change and change.__name__, seconds=wait):
                    unit, session = self.direct("Record to change " + new_id()), self.session()
                    out = self.ok(session, "expand", revision=unit)
                    self.assertIn("Record to change", out["content"])
                    if change is not None:
                        change(unit)
                    clock, slow = self.late(release, "begin_send", wait=wait)
                    wire, client = BytesIO(), FakeClient(self, session)
                    server = mcp.Server(client, wire)
                    server.session_id = session.session_id

                    def completed(op, **args):
                        return out if op == "expand" else FakeClient.call(client, op, **args)

                    with clock, slow, mock.patch.object(client, "call", side_effect=completed), \
                            mock.patch.object(self.inst.kms, "unwrap", side_effect=AssertionError("new unwrap")) as unwrap:
                        server.tool_call(1, {"name": "upms_expand", "arguments": {"revision": unit}})
                        unwrap.assert_not_called()
                    reply = json.loads(wire.getvalue())["result"]
                    if change is None:
                        self.assertEqual([part["text"].encode() for part in reply["content"]],
                                         [out[key].encode() for key in ("envelope", "result", "content")
                                          if out.get(key) is not None])
                        self.assertFalse(reply["isError"])
                        self.assertEqual(self.sql("SELECT state FROM canonical.release_right WHERE right_id = %s",
                                                  (out["right_id"],)), [("sent",)])
                    else:
                        expected = "release_revoked" if code == "release_revoked" else "release_unavailable"
                        self.assertTrue(reply["isError"])
                        self.assertEqual([json.loads(part["text"]) for part in reply["content"]], [{"error": expected}])

    def test_C13_1_7_a_stored_refusal_is_a_reply_too(self):
        owner, args = self.connection("cli"), {"request_id": new_id(), "text": "key: AKIAABCDEFGHIJKLMNOP"}
        before = self.count("canonical.release", operation="capture_direct", entry_kind="size_only")
        for _ in range(2):
            self.assertEqual(self.call(owner, "capture_direct", **args)["result"]["outcome"], "void")
        self.assertEqual(self.count("canonical.release", operation="capture_direct", entry_kind="size_only"), before + 2)

    def test_C13_1_8_an_outage_at_the_entry_says_nothing_else(self):
        owner, args = self.connection("cli"), {"request_id": new_id(), "text": "Record of a late outage"}
        with session_ended(self, "INSERT INTO canonical.release "):
            self.assertEqual(self.call(owner, "capture_direct", **args), {"id": 7, "error": "release_unavailable"})
        self.assertTrue(self.call(owner, "capture_direct", **args)["result"]["replayed"])

    def test_C13_1_7_what_cannot_be_sized_is_not_written(self):
        owner, args = self.connection("cli"), {"request_id": new_id(), "text": "Record that nothing can size"}
        before = self.count("canonical.event", channel="direct_entry")
        with mock.patch.object(self.inst, "delivery", None):
            self.assertEqual(self.call(owner, "capture_direct", **args), {"id": 7, "error": "release_unavailable"})
        self.assertEqual(self.count("canonical.event", channel="direct_entry"), before)
        self.assertFalse(self.call(owner, "capture_direct", **args)["result"]["replayed"])

    def test_C13_1_7_the_owners_reads_acknowledge_nothing(self):
        owner, every = self.connection("cli"), "SELECT count(*) FROM canonical.release"
        before = self.sql(every)
        for op, args in (("ping", {}), ("status", {}), ("explain_capture", {}), ("backup_status", {}),
                         ("backup_inventory", {})):
            with self.subTest(op):
                self.assertIn("result", self.call(owner, op, **args))
                self.assertEqual(self.sql(every), before)

    def test_C13_1_7_the_state_of_a_rebuild_is_no_acknowledgement(self):
        owner, args = self.connection("cli"), {"request_id": new_id(), "tier": "E2"}
        self.assertIn("result", self.call(owner, "rebuild", **args))
        before = self.count("canonical.release", operation="rebuild")
        self.assertIn("result", self.call(owner, "rebuild", status=True, **args))
        self.assertEqual(self.count("canonical.release", operation="rebuild"), before)


class DatabaseOutage(DeletionFixture):
    """C-18-37 with Amendment 26 (D-237): the server ends the one session that a step needs. The serving session is
    alive, and the next session opens, so that the refusal can be accounted for."""

    REFUSED = {"error": "payload_unavailable", "reason": "database"}

    def setUp(self):
        super().setUp()
        self.owner = self.connection("cli")

    ended = session_ended

    def refusals(self, operation):
        return self.sql("SELECT count(*) FROM canonical.release WHERE operation = %s AND entry_kind = 'size_only'",
                        (operation,))[0][0]

    def test_p73_committed_capture_and_coordination_lose_only_the_reply(self):
        record, offer = self.offer(kind="blocker")
        record.update(key_offer_ref=offer["offer_id"], key_choice={"new": {"label": record["key"], "language": "en"}})
        for operation, args in (
                ("save_note", {"text": "Synthetic note " + new_id()}),
                ("record_coordination", record)):
            with self.subTest(operation=operation):
                request = dict(args, request_id=new_id(), declarations=[{"kind": "none"}])
                acknowledge, results = self.inst.delivery.acknowledge, []

                def at_reply(**named):
                    if named.get("result") is not None:
                        results.append(named["result"]["revision_id"])
                    return acknowledge(**named)

                before = self.refusals(operation)
                with mock.patch.object(self.inst.delivery, "acknowledge", side_effect=at_reply), \
                        self.ended("task_allowance", reached=lambda: len(results) == 1):
                    answer = self.call(self.mcp, operation, **request)
                self.assertEqual(answer, {"id": 7, "error": "release_unavailable"})
                self.assertEqual(self.refusals(operation), before)
                replay = self.envelope(self.call(self.mcp, operation, **request)["result"])
                self.assertIsNone(replay["error"])
                self.assertTrue(replay["result"]["replayed"])
                self.assertEqual([replay["result"]["revision_id"]], results)
                self.assertEqual(self.refusals(operation), before + 1)

    def test_C18_37_a_read_names_the_outage_before_its_entry_and_at_delivery(self):
        text = "Record of the outage " + new_id()
        revision, exposed = self.direct(text), "SELECT count(*) FROM canonical.release WHERE entry_kind <> 'size_only'"
        for name, place in (("the first read", ""), ("the hold", "INSERT INTO canonical.release_right")):
            for who, conn in (("owner", self.owner), ("agent", self.mcp)):
                before, content = self.refusals("expand"), self.sql(exposed)
                with self.subTest(name, who=who):
                    with self.ended("INSERT INTO canonical.release "):  # the read's own entry (§13.1)
                        self.assertEqual(self.call(conn, "expand", revision=revision, detail="full"),
                                         {"id": 7, "error": "release_unavailable"})
                    with self.ended(place):
                        answer = self.call(conn, "expand", revision=revision, detail="full")
                    self.assertNotIn(text, str(answer))
                    envelope = self.envelope(answer["result"])
                    self.assertEqual((envelope["error"], envelope["status"], envelope["result"]), (self.REFUSED, "refused", None))
                    self.assertEqual((self.refusals("expand"), self.sql(exposed)), (before + 1, content))
                    with self.ended(place), mock.patch.object(release, "account", side_effect=database_outage()):
                        self.assertEqual(self.call(conn, "expand", revision=revision, detail="full"),
                                         {"id": 7, "error": "release_unavailable"})
                    self.assertIn(text, str(self.call(conn, "expand", revision=revision, detail="full")))

    def test_C18_37_a_correction_names_the_outage_and_only_its_proved_phase(self):
        """§14.2: the same fields as for every other required step that is blocked."""
        log = self.inst.logged.log
        for name, place, decided, fields in (
                ("before its entry", "canonical.idempotency", None, {}),
                ("before its decision", "INSERT INTO canonical.control", False, {"pending": True}),
                ("at delivery", "SELECT 1 FROM canonical.event", True, {"result_available": False, "outcome": "committed"})):
            with self.subTest(name):
                target, request = self.direct("Record to correct"), new_id()
                head, before = log.head, self.refusals("correct")
                args = {"target_revision": target, "replacement": "Corrected record " + request, "request_id": request}
                reached = (lambda: True) if decided is None else lambda: (log.head > head and (
                    not decided or head + 1 in log.resolved()))
                with self.ended(place, reached=reached):
                    answer = self.call(self.owner, "correct", **args)
                self.assertEqual(self.envelope(answer["result"])["error"],
                                 {**self.REFUSED, **fields, **({"request_id": request} if fields else {})})
                self.assertEqual(self.refusals("correct"), before + 1)
                self.assertEqual((log.head > head, head + 1 in log.resolved()), (decided is not None, decided is True))
                done = self.envelope(self.call(self.owner, "correct", **args)["result"])
                self.assertEqual((done["error"], done["result"]["status"]), (None, "applied"))
                self.assertEqual(self.sql("SELECT count(*) FROM canonical.control WHERE control_kind = 'correction'"
                                          " AND target_refs ? %s", (target,)), [(1,)])
                self.assertEqual(log.head, head + 2)

    def test_C18_37_every_owner_control_that_writes_the_log_names_the_outage_and_has_its_entry(self):
        """D4 §14.2 (Amendment 14): "requests of a log-writing kind, including before an entry"; it governs these, so
        the exemption of §13.1 for a direct refusal does not hold. A view of ``restore_review`` writes nothing."""
        request, owned = {"request_id": new_id()}, {"credential": self.secret["owner"].hex(), "reason": "fixture"}
        asked = tokens.issue(self.inst.server_key, kind="outside_confirmation", tenant=self.inst.cfg.tenant,
                             principal=self.ids["owner"], scopes=[], position=0, extra={"items": []})
        yes = tokens.issue(self.inst.server_key, kind="restriction_tag_confirmation", tenant=self.inst.cfg.tenant,
                           principal=self.ids["owner"], scopes=[], position=0, extra={})
        for op, args, entry in (
                ("set_permissions", {**request, "scope_id": self.scope, "expected_revision": 99,
                                     "entries": [{"who": "owner", "rights": "rwcm"}]}, 1),
                ("set_scope_config", {**request, "scope_id": self.scope, "expected_revision": 99}, 1),
                ("add_restriction_tag", {**request, "target": new_id(), "tag": "synthetic", "confirmation_token": yes}, 1),
                ("set_session_grant", {**request, "session_id": new_id(), "expected_revision": 0, "allow": []}, 1),
                ("deletion_outside_answer", {"confirmation_token": asked, "answer": "yes"}, 1),
                ("backup_config_set", {**request, **owned, "targets": []}, 1),
                ("restore_review", {**request, **owned, "scope": self.scope}, 1),
                ("restore_review", {**owned, "scope": self.scope}, 0)):
            with self.subTest(op=op, entry=entry):
                before = self.refusals(op)
                with self.ended():
                    self.assertEqual(self.call(self.owner, op, **args), {"id": 7, **self.REFUSED})
                self.assertEqual(self.refusals(op), before + entry)
                if entry:                                       # and nothing is said without it
                    with self.ended(), mock.patch.dict(self.inst.delivery.failpoints.armed,
                                                       {"account.before_commit": "fail"}):
                        self.assertEqual(self.call(self.owner, op, **args), {"id": 7, "error": "release_unavailable"})
        with self.ended():                                      # no memory and no entry of its own
            self.assertEqual(self.call(self.owner, "backup_status"), {"id": 7, **self.REFUSED})

    def test_rp74_an_explanation_that_cannot_be_measured_is_refused_and_the_connection_stays(self):
        """D4 §13.1, reading I-74: without its size nothing is released. One that is too large has its shorter form."""
        with mock.patch.object(self.inst.delivery, "sizer", mock.Mock(count=mock.Mock(side_effect=ValueError("fixture")))):
            self.assertEqual(self.call(self.owner, "explain_access"), {"id": 7, "error": "release_unavailable"})
        with mock.patch.object(self.inst.delivery, "acknowledge", side_effect=delivery.EnvelopeTooLarge()):
            envelope = self.envelope(self.call(self.owner, "explain_access", detail="full")["result"])
        self.assertEqual(envelope["next_calls"][0]["tool"], "upms_explain_access")

    def test_C18_37_a_send_right_keeps_its_closed_connection(self):
        """§13.2: only the end of the connection shows the service that nothing was written."""
        right = self.ok(self.mcp, "expand", revision=self.direct("Record that nobody sent"))["right_id"]
        with self.ended():
            self.assertEqual(self.call(self.mcp, "begin_send", right_id=right), {"id": 7, **self.REFUSED})
        self.assertTrue(self.mcp._close_after_reply)

    def test_p66r_greetings_name_the_database_outage_before_closing(self):
        for greeting in (
                {"op": "hello", "owner_credential": self.secret["owner"].hex(),
                 "transmitter_credential": self.secret["cli"].hex()},
                {"op": "indexer_hello", "credential": self.secret["indexer"].hex()}):
            with self.subTest(operation=greeting["op"]):
                conn = daemon.Connection(self.d, self.owner.peer)
                incoming = BytesIO(daemon.encode_frame(greeting))
                outgoing = BytesIO()
                with self.ended():
                    self.d.serve(conn, incoming, outgoing)
                outgoing.seek(0)
                self.assertEqual(daemon.read_frame(outgoing), self.REFUSED)
                self.assertIsNone(daemon.read_frame(outgoing))

    def test_p66r_end_send_outage_keeps_the_send_open(self):
        right = self.ok(self.mcp, "expand", revision=self.direct("Record with a send in progress"))["right_id"]
        self.ok(self.mcp, "begin_send", right_id=right)
        self.addCleanup(release.end_send, self.inst.committer, right)
        with self.ended():
            self.assertEqual(self.call(self.mcp, "end_send", right_id=right), {"id": 7, **self.REFUSED})
        self.assertTrue(self.mcp._close_after_reply)
        self.assertEqual(self.sql("SELECT state FROM canonical.release_right WHERE right_id = %s", (right,)), [("sending",)])

    def test_p66r_overview_coverage_names_the_database_outage(self):
        with self.ended("FROM canonical.restore_record"):
            answer = self.call(self.mcp, "get_overview")
        envelope = self.envelope(answer["result"])
        self.assertEqual((envelope["status"], envelope["error"]), ("refused", self.REFUSED))

    def test_C18_37_authority_answers_first(self):
        args = {"request_id": new_id(), "target_revision": self.direct("Record without authority"), "retraction": True}
        (revision, rights), = self.sql("SELECT revision_no, entries FROM canonical.permission_revision"
                                       " WHERE scope_id = %s ORDER BY revision_no DESC LIMIT 1", (self.scope,))
        update = "UPDATE canonical.permission_revision SET entries = %s WHERE scope_id = %s AND revision_no = %s"

        def withdrawn():
            if self.inst.logged.log.head == head:
                return False
            self.sql(update, (Jsonb([{"who": "owner", "rights": "r--m"}]), self.scope, revision))
            return True

        head = self.inst.logged.log.head
        try:
            with self.ended("INSERT INTO canonical.control", reached=withdrawn):
                answer = self.call(self.owner, "correct", **args)
        finally:
            self.sql(update, (Jsonb(rights), self.scope, revision))
        self.assertEqual(self.envelope(answer["result"])["error"], {"error": "forbidden"})

    def test_C18_37_the_lost_serving_session_has_its_own_answer(self):
        """M5, during a request: at each of the two places that name an outage."""
        target, other = self.direct("Record of the lost server"), self.direct("Record to read")
        for who, op, place, args, answer in (
                ("cli", "correct", "INSERT INTO canonical.control", {"target_revision": target, "retraction": True,
                                                                     "request_id": new_id()}, "fenced"),
                ("mcp", "expand", "", {"revision": other}, "release_unavailable")):        # I-78
            conn = self.connection("cli") if who == "cli" else self.session()
            with self.subTest(op), self.ended(place, also=[self.inst._serving]):
                self.assertEqual(self.call(conn, op, **args), {"id": 7, "error": answer})
            type(self).restart()
        self.addCleanup(type(self).restart)
        with self.subTest("the state read finds the loss"):         # the raw error, which M5 answers for each client
            ops, request = self.inst.logged, new_id()
            binding = self.inst.committer.binding(self.ids["owner"], request, "correction", {})
            with self.assertRaises(psycopg.OperationalError), ops._reply_errors(binding, request, None):
                self.sql("SELECT pg_terminate_backend(%s, 5000)", (self.inst._serving.info.backend_pid,))
                raise database_outage()

    def test_C18_37_an_error_of_the_program_is_no_outage(self):
        """The same error class: a statement that psycopg cannot send, and a session that the program closed."""
        def too_many(conn, *_):
            return conn.execute("SELECT " + ",".join(["%s"] * 70000), [1] * 70000)

        def closed(conn, *_):
            conn.close()
            return conn.execute("SELECT 1")

        correction = {"target_revision": self.direct("Record of a program error"), "retraction": True}
        for fault in (too_many, closed):
            for op, place, args in (("correct", (self.inst.committer, "stored"), {**correction, "request_id": new_id()}),
                                    ("expand", (authz, "readable"), {"revision": correction["target_revision"]})):
                with self.subTest(fault.__name__, op=op), mock.patch.object(*place, side_effect=fault), \
                        self.assertRaises(psycopg.OperationalError):
                    self.call(self.owner, op, **args)


class SurrenderedManage(DeletionFixture):
    """W-66 and RETRY-1(e) with Amendment 26 (D-237): the owner's own ``set_permissions`` that took their ``manage``."""

    ACKNOWLEDGED = {"id": 7, "result": {"outcome": "committed"}}

    def setUp(self):
        super().setUp()
        self.owner = self.connection("cli")
        self.direct("Record of the surrendered scope")
        self.addCleanup(self.revise, "rwcm")

    def current(self):
        return self.sql("SELECT max(revision_no) FROM canonical.permission_revision WHERE scope_id = %s", (self.scope,))[0][0]

    def revise(self, owner):
        """Another party's revision: no request of this owner."""
        self.sql("INSERT INTO canonical.permission_revision (scope_id, revision_no, tenant_id, commit_position, committed_at,"
                 " entries) VALUES (%s, %s, %s, 1, now(), %s)",
                 (self.scope, self.current() + 1, self.tenant, Jsonb([{"who": "owner", "rights": owner}])))

    def request(self, rights):
        return {"request_id": new_id(), "scope_id": self.scope, "expected_revision": self.current(),
                "entries": [{"who": "owner", "rights": rights}, {"who": "other", "rights": "----"}]}

    def ask(self, args):
        return self.call(self.owner, "set_permissions", **args)

    def entries(self):
        return self.sql("SELECT entry_kind, c_ref, released_revisions FROM canonical.release WHERE operation = 'set_permissions'"
                        " ORDER BY commit_position")

    def assert_refused(self, args, rights="rw--"):
        """The authorization refusal and nothing else: no phase, request ID, outcome or deadline code."""
        self.assertEqual(self.ask(args), {"id": 7, "error": "forbidden" if "r" in rights else "not_found_or_unauthorized"})

    def test_W66_the_owner_gets_the_bare_acknowledgment_live_and_after_reply_loss(self):
        for rights in ("rwc-", "----"):
            with self.subTest(rights):
                args, before, accounted = self.request(rights), self.current(), self.entries()
                self.assertEqual(self.ask(args), self.ACKNOWLEDGED)
                self.assertEqual(self.ask(args), self.ACKNOWLEDGED)             # the first reply was lost
                self.assertEqual(self.current(), before + 1)
                self.assertEqual(self.entries(), [*accounted, *[("size_only", 0, [])] * 2])
                other = self.ask({**args, "request_id": new_id(), "expected_revision": before + 1})["result"]
                self.assertEqual((other["outcome"], set(other["result"])), ("void", {"error"}))     # not a repeat
                self.assertEqual(self.current(), before + 1)
                self.revise("rwcm")
                delivered = self.ask(args)["result"]                            # manage is back: ordinary delivery
                self.assertEqual((delivered["outcome"], delivered["replayed"], delivered["result"]["revision_no"]),
                                 ("committed", True, before + 1))

    def test_RETRY1_e_each_missing_proof_leaves_the_authorization_refusal(self):
        args = self.request("rw--")
        self.assertEqual(self.ask(args), self.ACKNOWLEDGED)
        with self.subTest("changed arguments"):
            self.assert_refused({**args, "entries": self.request("r---")["entries"]})
        ops = self.inst.logged
        position = max(e.position for e in ops.log.entries() if e.body["kind"] == "permission_revision")
        proof = self.ids["owner"], args["request_id"], {k: v for k, v in args.items() if k != "request_id"}
        self.assertIsNotNone(ops.surrendered(*proof))
        for name, hold in (("the entry", lambda: ops.unresolved.add(position)),
                           ("the scope", lambda: ops.contained.update({self.scope: position}))):
            with self.subTest("restore hold", on=name):
                try:
                    hold()
                    self.assertEqual(self.ask(args), {"id": 7, "error": "restore_unresolved", "scope": self.scope})
                    self.assertIsNone(ops.surrendered(*proof))
                finally:
                    ops.unresolved.discard(position)
                    ops.contained.pop(self.scope, None)
        with self.subTest("another owner"):
            (other,), = self.sql("SELECT principal_id FROM canonical.principal WHERE tenant_id = %s AND service_name = 'cli'",
                                 (self.tenant,))
            change = "UPDATE canonical.scope SET owner = %s WHERE scope_id = %s"
            self.sql(change, (other, self.scope))
            try:
                self.assert_refused(args)
                self.assertIsNone(ops.surrendered(*proof))
            finally:
                self.sql(change, (self.ids["owner"], self.scope))
        self.assertEqual(self.ask(args), self.ACKNOWLEDGED)
        with self.subTest("a later revision, also without manage"):
            self.revise("rw--")
            self.assert_refused(args)

    def test_W66_a_withheld_decision_leaves_the_authorization_refusal(self):
        args, log = self.request("rw--"), self.inst.logged.log
        before = self.current()
        with fail_decision_append(log):
            for _ in range(2):
                self.assert_refused(args)
        self.assertEqual(self.current(), before + 1)                            # it did commit
        self.assertEqual(self.ask(args), self.ACKNOWLEDGED)
        self.assertEqual(self.current(), before + 1)

    def test_W66_a_decision_with_another_result_is_no_proof(self):
        args, log = self.request("rw--"), self.inst.logged.log
        self.assertEqual(self.ask(args), self.ACKNOWLEDGED)
        decision = log.resolved()[max(e.position for e in log.entries() if e.body["kind"] == "permission_revision")]
        for change in ({"result_ref": new_id()}, {"kind": "void"}):
            with self.subTest(**change), mock.patch.dict(decision.body, change):
                self.assert_refused(args)
        self.assertEqual(self.ask(args), self.ACKNOWLEDGED)

    def test_W66_the_acknowledgment_waits_for_its_own_decision(self):
        """The commit is there before the decision: the first reply is not a refusal for that."""
        args, log = self.request("rw--"), self.inst.logged.log
        append, committed = log.append, Event()

        def slow(body, **options):
            if body["kind"] == "commit":
                committed.set()
                Event().wait(0.4)
            return append(body, **options)

        with mock.patch.object(log, "append", side_effect=slow):
            self.assertEqual(self.ask(args), self.ACKNOWLEDGED)
        self.assertTrue(committed.is_set())

    def test_W66_RETRY1_e_permission_narrowing_acknowledges_during_an_open_send(self):
        point, reached = "release.mid_send", Event()
        fp = delivery.Failpoints({point: "hold"}, log=lambda _: reached.set())
        timed_out = mock.Mock()
        server = mcp.Server(FakeClient(self, self.connection("mcp")), BytesIO(), failpoints=fp,
                            write_timeout=30, exit=timed_out)
        server.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                       "params": {"protocolVersion": "2025-06-18", "clientInfo": {"name": "fixture", "version": "1"}}})
        revision = self.direct("Earlier send fixture")
        args, before = self.request("rw--"), self.current()
        with ThreadPoolExecutor(1) as pool:
            send = pool.submit(server.handle, {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                               "params": {"name": "upms_expand", "arguments": {"revision": revision}}})
            try:
                self.assertTrue(reached.wait(5))
                with mock.patch.object(release, "wait_for_senders", wraps=release.wait_for_senders) as wait:
                    self.assertEqual(self.ask(args), self.ACKNOWLEDGED)
                    self.assertEqual(self.ask(args), self.ACKNOWLEDGED)
                    wait.assert_not_called()
                self.assertEqual(self.current(), before + 1)
                self.assertFalse(send.done())
            finally:
                fp.release(point)
            send.result(timeout=5)
        self.assertEqual(fp.fired, [point])
        timed_out.assert_not_called()

    def test_W66_an_open_send_at_the_deadline_leaves_the_authorization_refusal(self):
        """A permission change fences no send today (core §§6.7, 9.4), so the fixture gives this one a fence."""
        right = self.ok(self.mcp, "expand", revision=self.direct("Record that is being sent"))["right_id"]
        self.ok(self.mcp, "begin_send", right_id=right)
        handler, args = self.inst.logged.handlers["permission_revision"], self.request("rw--")
        write = handler._write

        def fenced(txn, entry):
            write(txn, entry)
            release.fence(txn, [self.scope], self.ids["owner"])

        with mock.patch.object(handler, "_write", side_effect=fenced) as written:
            for _ in range(2):
                self.assert_refused(args)
        written.assert_called_once()
        self.assertEqual(self.sql("SELECT state FROM canonical.release_right WHERE right_id = %s", (right,)), [("sending",)])
        self.ok(self.mcp, "end_send", right_id=right)
        self.assertEqual(self.ask(args), self.ACKNOWLEDGED)

    def test_W66_the_acknowledgment_without_its_accounting_is_release_unavailable_alone(self):
        args = self.request("rw--")
        with mock.patch.dict(self.inst.delivery.failpoints.armed, {"account.before_commit": "fail"}):
            for _ in range(2):
                self.assertEqual(self.ask(args), {"id": 7, "error": "release_unavailable"})
        self.assertEqual(self.ask(args), self.ACKNOWLEDGED)

    def test_W66_a_right_that_returns_before_the_accounting_gives_the_ordinary_reply(self):
        args, acknowledge = self.request("rw--"), self.inst.delivery.acknowledge

        def returned(**named):
            if named["result"] == self.ACKNOWLEDGED["result"]:
                self.revise("rwcm")
            return acknowledge(**named)

        before = self.entries()
        with mock.patch.object(self.inst.delivery, "acknowledge", side_effect=returned) as asked:
            delivered = self.ask(args)["result"]
        self.assertEqual([call.kwargs["result"] for call in asked.call_args_list], [self.ACKNOWLEDGED["result"], delivered])
        self.assertEqual((delivered["outcome"], delivered["result"]["scope_id"]), ("committed", self.scope))
        self.assertEqual(self.entries(), [*before, ("size_only", 0, [])])       # only the reply that goes has one (§13.1)

    def test_p66r_a_separate_change_withdraws_manage_before_accounting(self):
        args, acknowledge = self.request("rwcm"), self.inst.delivery.acknowledge
        before = self.current()
        other = self.connection("cli")
        withdrawn = []

        def withdraw(**named):
            if named["operation"] == "set_permissions" and not withdrawn:
                withdrawn.append(self.request("rw--"))
                self.assertEqual(self.call(other, "set_permissions", **withdrawn[0]), self.ACKNOWLEDGED)
            return acknowledge(**named)

        with mock.patch.object(self.inst.delivery, "acknowledge", side_effect=withdraw):
            self.assert_refused(args)
        self.assertEqual(self.current(), before + 2)
        self.assert_refused(args)

    def test_p66r_an_outage_in_permission_accounting_names_only_the_failed_release(self):
        args = self.request("rwcm")
        before = self.current()
        self.owner._home = None
        home = self.owner._home_scope
        ended = []

        def ended_home():
            if ended:
                return home()
            ended.append(True)
            with session_ended(self, "s.scope_type = 'personal'"):
                return home()

        with mock.patch.object(self.owner, "_home_scope", ended_home):
            self.assertEqual(self.ask(args), {"id": 7, "error": "release_unavailable"})
        self.assertEqual(self.current(), before + 1)
        self.assertEqual(self.ask(args)["result"]["outcome"], "committed")

    def test_RETRY1_e_a_separate_withdrawal_discloses_nothing(self):
        decided, void, pending = self.request("rwcm"), self.request("rwcm"), self.request("rwcm")
        self.assertEqual(self.ask(decided)["result"]["outcome"], "committed")
        self.assertEqual(self.ask(void)["result"]["outcome"], "void")           # its expected revision is gone
        pending["expected_revision"] = self.current()
        with fail_decision_append(self.inst.logged.log):
            self.assertEqual(self.ask(pending), {"id": 7, "error": "recovery_log_unavailable", "pending": True,
                                                 "request_id": pending["request_id"]})
            for rights in ("rw--", "----"):
                self.revise(rights)
                for name, args in (("decided", decided), ("void", void), ("pending", pending)):
                    with self.subTest(name, rights=rights):
                        self.assert_refused(args, rights)
        self.revise("rwcm")
        for name, args, outcome in (("decided", decided, "committed"), ("void", void, "void"), ("pending", pending, "committed")):
            with self.subTest("manage is back", request=name):
                delivered = self.ask(args)["result"]
                self.assertEqual((delivered["outcome"], delivered["replayed"]), (outcome, True))


class JointOrdering(DeletionFixture):
    def tag(self, target):
        """The entry holds the owner's yes to the question about this record (D4 §7.1)."""
        ops, args = self.inst.logged, {"target": target, "tag": "rp47d_hidden"}
        with reads.read_snapshot(self.inst.core_conninfo) as conn:
            args["consent"], _ = ops.handlers["restriction_tag"].question(conn, self.tenant, self.ids["owner"], args)
        return ops.run(principal=self.ids["owner"], request_id=new_id(), operation="restriction_tag", args=args)

    def prepare_joint(self):
        self.hide_earlier_records()
        return [self.direct(f"RP47D {name}") for name in ("target", "first", "second")]

    def assert_joint_waits(self, *, reconnect=False, count=2):
        """An agent's session asks: a tag takes the last other record from it. The owner by direct entry may still
        delete an own tagged record, so for the owner it is left (D4 §12.6, Own tagged records)."""
        self.hide_earlier_records()
        target, first, second = (self.own(f"RP47D {name}") for name in ("target", "first", "second"))
        session, request = self.mcp, new_id()
        if count == 1:
            self.tag(second)
        token = self.preview([target], session)[0]
        ops, log = self.inst.logged, self.inst.logged.log
        try:
            with mock.patch.object(self.kms, "available", False):
                for ref in (first, second)[:count]:
                    with self.assertRaises(UpmsError) as held:
                        self.tag(ref)
                    self.assertIs(held.exception.fields.get("pending"), True)
                if reconnect:
                    copy = SimpleNamespace(append=mock.Mock(side_effect=recovery_log.CopyUnavailable))
                    with mock.patch.object(log, "offsite", copy):
                        blocked = self.envelope(self.confirm(token, session, request))["error"]
                        self.assertEqual(blocked["error"], "recovery_log_unavailable")
                        position = log.head
                        copy.append.side_effect = None
                        replica = mock.Mock(active=True, startup_pending=False, startup_replay=False, gated=False, log_conflicted=False)
                        with (mock.patch.object(ops, "replica", replica),
                              mock.patch.object(ops, "_reconcile_replica_configuration"), self.assertRaises(UpmsError)):
                            ops.retry_replica()
                else:
                    refused = self.envelope(self.confirm(token, session, request))["error"]
                    self.assertEqual(refused, {"error": "payload_unavailable", "reason": "kms",
                                               "pending": True, "request_id": request})
                    position = log.head
                self.assertEqual(log.entry(position).body["kind"], "deletion_barrier")
                self.assertNotIn(position, log.resolved())
                self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone WHERE logical_or_revision_id = %s",
                                          (target,)), [(0,)])
        finally:
            ops.resolve_unresolved()
        reply = self.envelope(self.confirm(token, session, request))
        self.assertEqual(reply["error"]["error"], "preview_changed")

    def test_RP47D_joint_tags_hold_confirmation(self):
        self.assert_joint_waits()

    def test_RP47D_joint_tags_hold_reconnect(self):
        self.assert_joint_waits(reconnect=True)

    def test_RP47D_single_tag_on_last_survivor_holds(self):
        self.assert_joint_waits(count=1)

    def test_RP47D_tag_on_link_can_hide_a_visible_rendering(self):
        target, link, _ = self.prepare_joint()
        rendered = self.applied_rendering(target, link=link)
        owner, request = self.connection("cli"), new_id()
        token, items, _ = self.preview([target], owner)
        self.assertIn(rendered, {item["revision_id"] for item in items})
        self.assertNotIn(link, {item["revision_id"] for item in items})
        try:
            with mock.patch.object(self.kms, "available", False):
                with self.assertRaises(UpmsError):
                    self.tag(link)
                refusal = self.envelope(self.confirm(token, owner, request))["error"]
                self.assertIs(refusal.get("pending"), True)
                self.assertEqual(self.sql("SELECT 1 FROM canonical.tombstone WHERE logical_or_revision_id = %s",
                                          (target,)), [])
        finally:
            self.inst.logged.resolve_unresolved()


class LiveCaptureAccounting(test_session_capture.CaptureCase):
    adapter = True

    def test_W67_turn_mirror_refusal_is_accounted_or_replaced(self):
        adapter = self.connection("capture")
        scope = self.mcp.session_id
        operation = "capture_turn"
        head = self.inst.logged.log.head
        request = new_id()
        before = self.sql("SELECT count(*) FROM canonical.release WHERE operation = %s", (operation,))[0][0]
        args = {"request_id": request, "session_id": scope, "role": "user", "text": "W67 capture"}
        with mock.patch.object(mirror, "pending_copy", return_value=object()), \
                mock.patch.object(mirror, "stage", side_effect=UpmsError("replica_unavailable")) as blocked:
            first = adapter.handle({"id": 42, "op": operation, "args": args})
            self.assertEqual(first, {"id": 42, "error": "replica_unavailable"})
            with mock.patch.dict(self.inst.delivery.failpoints.armed, {"account.before_commit": "fail"}):
                second = adapter.handle({"id": 43, "op": operation, "args": args})
            self.assertEqual(second, {"id": 43, "error": "release_unavailable"})
            self.assertEqual(blocked.call_count, 2)
        self.assertEqual(self.inst.logged.log.head, head)
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.release WHERE operation = %s", (operation,)),
                         [(before + 1,)])

    def test_CM8_a_captured_turn_waits_for_its_entry(self):
        args = {"request_id": new_id(), "session_id": self.mcp.session_id, "role": "user", "text": "Turn with its entry"}
        turns = lambda: self.sql("SELECT count(*) FROM canonical.event WHERE session_id = %s", (self.mcp.session_id,))[0][0]
        first, again = recorded_receipt(self, lambda: self.connection("capture"), "capture_turn", args, turns)
        self.assertEqual((first["replayed"], again["replayed"], first["result"]), (True, True, again["result"]))
        # A turn for a session that is not there has no reply entry.
        entries = "SELECT count(*) FROM canonical.release WHERE operation = 'capture_turn'"
        before = self.sql(entries)
        reply = self.call(self.connection("capture"), "capture_turn", **{**args, "request_id": new_id(), "session_id": new_id()})
        self.assertNotIn("error", reply)
        self.assertEqual((reply["result"]["outcome"], reply["result"]["result"]), ("void", {"error": "not_found_or_unauthorized"}))
        self.assertEqual(self.sql(entries), before)

    def test_C18_37_a_captured_turn_names_the_outage(self):
        adapter = self.connection("capture")
        args = {"request_id": new_id(), "session_id": self.mcp.session_id, "role": "user", "text": "Turn of the outage"}
        entries = "SELECT count(*) FROM canonical.release WHERE operation = 'capture_turn' AND entry_kind = 'size_only'"
        before, = self.sql(entries)[0]
        with session_ended(self):
            self.assertEqual(adapter.handle({"id": 7, "op": "capture_turn", "args": args}),
                             {"id": 7, "error": "payload_unavailable", "reason": "database"})
        self.assertEqual(self.sql(entries), [(before + 1,)])
        with session_ended(self), mock.patch.object(release, "account", side_effect=database_outage()):
            self.assertEqual(adapter.handle({"id": 7, "op": "capture_turn", "args": args}),
                             {"id": 7, "error": "release_unavailable"})
        self.assertEqual(adapter.handle({"id": 7, "op": "capture_turn", "args": args})["result"]["outcome"], "committed")
