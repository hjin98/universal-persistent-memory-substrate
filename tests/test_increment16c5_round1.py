"""Independent-review regressions for 16c-5 round one."""
import contextlib
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import replace
from datetime import timedelta
import gzip
import io
import json
import os
from pathlib import Path
import tarfile
from threading import Event
from unittest import TestCase, mock, skipUnless

import psycopg
from psycopg.types.json import Jsonb
from psycopg.types.range import Range
import pyrage
from pyrage import x25519

from upms import archive, authz, backup, canonical, capture, crypto, deletion, delivery, keys, lifecycle, reads, recovery_log as rl, restore
from upms.committer import Txn
from upms import refsize, replica_backup, release
from upms.db import migrate
from upms.errors import UpmsError
from upms.ids import new_id
from upms.logged import LoggedOperations
from upms.objectstore import ObjectStore, ObjectUnavailable

from . import test_deletion, test_replica, test_restore
from .base import DbCase, database_outage
from .test_backup import Crash, PG_BIN
from .test_daemon import UNIX
from .test_recovery_log import Unavailable, cut_back, local_fault


def seed_events(txn, scope, owner, count, *, keys_present=False, prefix="z"):
    txn.conn.execute(
        """INSERT INTO canonical.record (tenant_id, revision_id, logical_id, home_scope,
               kind, owner, commit_position, committed_at, schema_version, source_classes)
           SELECT %s, ref, ref, %s, 'event', %s, %s, %s, 1, ARRAY['A']
           FROM (SELECT repeat(%s, 20) || translate(lpad(i::text, 6, '0'), '0189', 'abcd') AS ref
                 FROM generate_series(0, %s - 1) AS i) ids""",
        (txn.tenant_id, scope, owner, txn.position, txn.committed_at, prefix, count))
    if keys_present:
        txn.conn.execute(
            """INSERT INTO canonical.key_inventory (tenant_id, key_id, key_version, key_kind, subject_ref,
                 wrapped_key, scope_key_ref, state, commit_position, committed_at)
               SELECT r.tenant_id, r.revision_id, 1, 'unit_data', r.revision_id,
                      decode(repeat(md5(r.revision_id), 4), 'hex'), s.scope_key_ref, 'live', %s, %s
               FROM canonical.record r JOIN canonical.scope s ON s.scope_id = r.home_scope
               WHERE r.commit_position = %s AND r.home_scope = %s""",
            (txn.position, txn.committed_at, txn.position, scope))


@skipUnless(PG_BIN, "requires PostgreSQL")
class BoundedWork(test_deletion.DeletionFixture):
    def _schedule(self, count, *, keys_present=False, prefix=None):
        scope = self.ids["scope"]
        self.inst.committer.internal(lambda txn: seed_events(
            txn, scope, self.ids["owner"], count, keys_present=keys_present,
            prefix=prefix or ("z" if keys_present else "y")))
        receipt = self.drop({"scope": scope})
        identity = receipt["deletion_id"]
        self.sql("UPDATE canonical.deletion SET execute_at = clock_timestamp() - interval '1 minute'"
                 " WHERE deletion_id = %s", (identity,))
        return identity

    def test_F03_outage_does_not_duplicate_due_parts(self):
        identity = self._schedule(96)
        log = self.inst.logged.log
        remote = rl.FileLogCopy(str(Path(self.root) / "r1-offsite"))
        remote.replace_from(1, log.local.frames())
        offsite = Unavailable(remote)
        log.configure_offsite(offsite, verified_head=log.head)
        self.addCleanup(log.configure_offsite, None)
        first = log.head + 1
        prepare, last, lose_decision = log.prepare_operation, None, False

        def measure(body, hook):
            nonlocal last
            size = len(canonical.dumps(body["replayable_state"]))
            last = first + (size - 1) // rl.PART_BYTES
            return prepare(body, hook)

        def copy(position, framed):
            if position == (last + 2 if lose_decision else last):
                raise rl.CopyUnavailable
            append(position, framed)

        append = offsite.append
        with (mock.patch.object(rl, "INLINE_OPERATION_BYTES", 1024), mock.patch.object(rl, "PART_BYTES", 512),
              mock.patch.object(log, "prepare_operation", side_effect=measure),
              mock.patch.object(offsite, "append", side_effect=copy)):
            self.inst.purge.tick()
            first_size = Path(log.local.path).stat().st_size
            for _ in range(3):
                self.inst.purge.tick()
            self.assertEqual(Path(log.local.path).stat().st_size, first_size)
            offsite.up = True
            self.inst.purge.tick()
            self.assertGreater(last, first)
            self.assertEqual((log.head, log.pending), (last, [last]))
            self.assertEqual(log.unresolved_positions(), [])
            self.assertEqual(self.sql("SELECT 1 FROM canonical.tombstone WHERE request_id = %s", (identity,)), [])
            lose_decision = True
            self.inst.purge.tick()
            self.assertEqual((log.head, log.pending), (last + 2, [last + 2]))
            self.assertEqual(log.entry(last + 1).body["kind"], "deletion_barrier")
            self.assertEqual(log.resolved()[last + 1].body["kind"], "commit")
        self.inst.logged.resolve_unresolved()
        self.assertFalse(log.pending)
        self.assertEqual(self.sql("SELECT count(*), count(DISTINCT commit_position) FROM canonical.tombstone"
                                  " WHERE request_id = %s", (identity,)), [(96, 1)])
        (entry,) = [item for item in log.entries() if item.body["kind"] == "deletion_barrier"
                    and item.body["replayable_state"]["deletion_id"] == identity]
        self.assertEqual(entry.body["state_parts"]["positions"],
                         [item.position for item in log.entries() if item.body["kind"] == rl.PART_KIND
                          and item.body["operation"] == entry.body["result_id"]])

    def test_F03_inline_due_operation_reuses_the_request(self):
        identity = self._schedule(12, prefix="v")
        log = self.inst.logged.log
        remote = rl.FileLogCopy(str(Path(self.root) / "inline-offsite"))
        remote.replace_from(1, log.local.frames())
        offsite = Unavailable(remote)
        log.configure_offsite(offsite, verified_head=log.head)
        self.addCleanup(log.configure_offsite, None)
        before = log.head
        for _ in range(3):
            self.inst.purge.tick()
            self.assertEqual(log.head, before + 1)
        offsite.up = True
        self.inst.purge.tick()
        self.assertEqual(log.head, before + 2)
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.tombstone WHERE request_id = %s",
                                  (identity,)), [(12,)])

    def test_F04_capture_does_not_scan_recovery_log(self):
        log = self.inst.logged.log
        with mock.patch.object(log.local, "frames", wraps=log.local.frames) as scans:
            self.direct("Synthetic ordinary capture.")
        self.assertEqual(scans.call_count, 0)

    def test_F02_archived_keys_do_not_repeat_per_unit_custody_queries(self):
        identity = self._schedule(600, keys_present=True)
        self.inst.committer.internal(lambda txn: txn.insert("backup_inventory", {
            "backup_id": new_id(), "kind": "archive", "location": "fixture", "target": new_id(),
            "name": "fixture.upmsarc", "archive_id": archive.new_archive_id(),
            "covered_positions": Range(txn.position, txn.position + 1), "state": "current",
            "cut_at": txn.committed_at, "state_at": txn.committed_at, "current_at": txn.committed_at,
            "may_exist": True, "claimed_names": [], "off_machine": True, "closure": {"closure": "closed"}}))
        self.inst.purge._execute(identity)
        with mock.patch.object(os, "fsync", wraps=os.fsync) as synced:
            self.finish_purge(identity, states=("purged_live",))
        objects = self.inst.store._objects
        self.assertEqual(sum(call.args == (objects,) for call in synced.call_args_list), 1)
        lock_states, page_checks = [], []
        original = keys._archive_rows
        plan = keys.retirement_plan

        def check_archive(*args):
            lock_states.append(self.inst.committer._commit_lock._is_owned())
            return original(*args)

        def plan_page(*args):
            before = len(lock_states)
            result = plan(*args)
            page_checks.append(len(lock_states) - before)
            return result

        with (mock.patch.object(keys, "_attested_unit_copies", wraps=keys._attested_unit_copies) as lookups,
              mock.patch.object(keys, "_archive_rows", side_effect=check_archive),
              mock.patch.object(keys, "retirement_plan", side_effect=plan_page)):
            self.inst.purge.tick()
        self.assertLess(lookups.call_count, 600)
        self.assertTrue(lock_states)
        self.assertLessEqual(max(page_checks), 64)
        self.assertFalse(any(lock_states))
        self.assertEqual(self.state_of(identity), "purged_live")


class ReissueBinding(TestCase):
    def test_p69_reissue_checks_logged_and_unlogged_kinds(self):
        ops = mock.MagicMock()
        ops._reply_errors.return_value.__exit__.return_value = False
        c = ops.committer
        c.request_key = b"fixture" * 4
        c.tenant_id = new_id()
        principal, child_id = new_id(), new_id()
        ref = restore.request_ref(c.request_key, c.tenant_id, principal, child_id).hex()
        prior = {"principal": new_id(), "request_ref": "11" * 32}
        old = {"kind": "deletion_barrier", "request_binding": prior}
        parent = {"kind": "restore_resolution", "request_binding": {"principal": principal, "request_ref": "22" * 32},
                  "replayable_state": {"old_position": 1, "old_binding": prior, "reissue_request": child_id}}

        def logged(kind, request=child_id):
            state = {"selection": {"reissue_request": request}} if request is not None else {}
            entry = {"kind": kind, "request_binding": {"principal": principal, "request_ref": ref},
                     "replayable_state": state}
            ops.log.entries.return_value = [mock.Mock(position=i, body=body)
                                            for i, body in enumerate((old, parent, entry), 1)]
            return entry

        lawful = logged("deletion_schedule")
        self.assertEqual(restore._reissue_entry(ops, 2)[-1], lawful)
        for kind, request in (("correction", child_id), ("deletion_schedule", new_id()), ("deletion_schedule", None)):
            with self.subTest(kind=kind, request=request):
                logged(kind, request)
                with self.assertRaisesRegex(UpmsError, "idempotency_conflict"):
                    restore._reissue_entry(ops, 2)

        c.stored.return_value = (b"", "committed", new_id(), 7, 2)
        find = c._connection.return_value.execute.return_value.fetchone
        with mock.patch.object(restore, "_reissue_entry", return_value=(old, principal, child_id, ref, None)):
            find.return_value = (b"", "void", "same-attempt", 8, None, "deletion_schedule")
            c.open_outcome.return_value = {"error": "not_found_or_unauthorized"}
            self.assertEqual(restore._deliver_reissue(ops, {}).result_id, "same-attempt")
            c.open_outcome.reset_mock()
            find.return_value = (b"", "void", "other-attempt", 8, None, "redaction")
            with self.assertRaisesRegex(UpmsError, "idempotency_conflict"):
                restore._deliver_reissue(ops, {})
            c.open_outcome.assert_not_called()

        ops._reply_entry.return_value = parent, c.stored.return_value
        conn = mock.MagicMock()
        lookup = conn.execute.return_value.fetchone
        child_row = (b"", "committed", "child", 8, 3, "deletion_schedule")
        with mock.patch.object(restore, "connect") as connect:
            connect.return_value.__enter__.return_value = conn
            lookup.side_effect = [(prior["principal"], old["kind"]), child_row]
            restore._reissued_fence(ops, 1, parent["request_binding"])
            ops._reply_fence.assert_called_once_with(conn, None, child_row[:-1], child_id, None, mock.ANY)
            self.assertEqual(conn.execute.call_args.args[1], (c.tenant_id, principal, bytes.fromhex(ref)))
            ops._reply_fence.reset_mock()
            lookup.side_effect = [(prior["principal"], old["kind"]), (*child_row[:-1], "redaction")]
            restore._reissued_fence(ops, 1, parent["request_binding"])
            ops._reply_fence.assert_not_called()


class Reissue(test_restore.RestoreCase):
    def _pending(self, ops, kind, args):
        if kind == "restriction_tag":           # its entry holds the owner's yes (D4 §7.1, W-111)
            consent, _ = ops.handlers[kind].question(self.committer._connection(), self.tenant, self.owner, args)
            args = {**args, "consent": consent}
        with mock.patch.object(self.committer, "commit_bound", side_effect=Crash("before_canonical")):
            with self.assertRaises(Crash):
                ops.run(principal=self.owner, request_id=new_id(), operation=kind, args=args)
        return ops.log.head

    def _source(self):
        ops = LoggedOperations(self.committer, self.log, restore.handlers(
            self.tenant, committer=self.committer, store=self.store))
        return ops, self.archive_cls()

    def restore_with_pending(self, requests):
        source = self.archive_cls()
        local = rl.FileLogCopy(os.path.join(self.dir("request-log"), "local.log"))
        Path(local.path).write_bytes(self.log.local.raw())
        log = rl.RecoveryLog(self.log.key, local, None)
        # The fixture's shared writer keeps its acknowledged prefix. Only the
        # copy holds requests that end before the canonical commit.
        for name in ("pending_request", "settle_log", "reissued_preview"):
            self.addCleanup(setattr, self.committer, name, getattr(self.committer, name))
        ops = LoggedOperations(self.committer, log, restore.handlers(
            self.tenant, committer=self.committer, store=self.store))
        positions = [self._pending(ops, kind, args) for kind, args in requests]
        return positions, self.restore(source, surviving=log.local.raw(), in_place=True)

    def test_RP47_reissued_barrier_retry_passes_an_unrelated_open_archive(self):
        from upms import delivery, refsize

        ops, source = self._source()
        (victim,), = self.sql("SELECT revision_id FROM canonical.event ORDER BY commit_position LIMIT 1")
        scope, caller = self.ids["scope"], authz.Caller(self.owner)
        draft = deletion.preview(self.committer, caller, scope, new_id(), {"targets": [victim]})
        page = deletion.preview_page(delivery.Delivery(self.committer, refsize.StandInTokens()), b"K" * 32,
                                     caller, scope, new_id(), "fixture", {}, "delete_preview",
                                     draft.result_id)
        release.begin_send(self.committer, page.right_id)
        release.end_send(self.committer, page.right_id)
        position = self._pending(ops, "deletion_barrier", {"preview_id": draft.result_id,
                                                           "scope_id": scope, "actor_session": None})

        def reset_source():
            cut_back(self.log, position - 1)
        self.addCleanup(reset_source)
        loaded = self.restore(source, surviving=self.log.local.raw(), in_place=True)
        committer, _, log, restored = self.opened(loaded)
        args = {"position": position, "choice": "reissue", **self.entry(loaded)}
        offer = restore.resolve(restored, **args)["reissue_confirmation"]
        page = deletion.preview_page(delivery.Delivery(committer, refsize.StandInTokens()), b"K" * 32,
                                     caller, scope, new_id(), "fixture", {}, "delete_preview",
                                     offer["preview_ref"])
        release.begin_send(committer, page.right_id)
        release.end_send(committer, page.right_id)
        seal = Txn.seal

        def hold_archive(txn, subject, result_scope, purpose, value):
            if purpose == "result" and "backup_id" in value:
                raise crypto.ScopeKeyAbsent()
            return seal(txn, subject, result_scope, purpose, value)

        aid, now = archive.new_archive_id(), backup._now()
        with mock.patch.object(Txn, "seal", hold_archive):
            with self.assertRaises(UpmsError) as blocked:
                restored.run(principal=self.recovery, request_id=new_id(), operation="archive_copy",
                             args={"archive_id": aid, "target_id": self.target["target_id"],
                                   "name": archive.archive_name(self.instance, now, aid), "cut": 0,
                                   "cut_at": now.isoformat(), "closure": {"closure": "unknown"},
                                   "state": "staged", "prior_state": None, "may_exist": False,
                                   "claimed": [], "off_machine": False})
            self.assertEqual(blocked.exception.fields["reason"], "key")
            earlier = log.head
            with mock.patch.object(log, "flush_pending", side_effect=rl.CopyUnavailable), self.assertRaises(UpmsError):
                restored.run(principal=self.owner, request_id=offer["request_id"], operation="deletion_barrier",
                             args={"preview_id": offer["preview_ref"], "scope_id": scope, "actor_session": None})
            child = log.head
            self.assertEqual(log.entry(child).body["kind"], "deletion_barrier")
            reply = restore.resolve(restored, **args)["reissue"]
            self.assertEqual(reply.outcome, "committed")
            self.assertNotIn(earlier, log.resolved())
            self.assertEqual(log.resolved()[child].body["kind"], "commit")
        restored.resolve_unresolved()

    def test_F05_redaction_reissue_publishes_and_acks_before_return(self):
        ops, source = self._source()
        (victim,), = self.sql("SELECT revision_id FROM canonical.event ORDER BY commit_position LIMIT 1")
        position = self._pending(ops, "redaction", {"event_revision": victim,
                                                   "remove_spans": [{"byte_start": 0, "byte_end": 1}]})
        def reset_source():
            cut_back(self.log, position - 1)
        self.addCleanup(reset_source)
        loaded = self.restore(source, surviving=self.log.local.raw(), in_place=True)
        committer, _, log, _ = self.opened(loaded)
        with closing(ObjectStore(restore.Places(loaded["data"]).objects)) as store:
            restored = LoggedOperations(committer, log, restore.handlers(
                self.tenant, committer=committer, store=store))
            first = restore.resolve(restored, position=position, choice="reissue", **self.entry(loaded))["reissue"]
            self.assertEqual(first.outcome, "committed")
            replacement, control = first.result["revision_id"], first.result["control_id"]
            self.assertTrue(store.exists(replacement))
            self.assertEqual(self.q(loaded["core"], "SELECT barrier_ack_at IS NOT NULL FROM canonical.deletion"
                                                   " WHERE deletion_id = %s", (control,)), [(True,)])
            again = restore.resolve(restored, position=position, choice="reissue", **self.entry(loaded))["reissue"]
            self.assertEqual(again.result, first.result)

    def test_BK10_reissued_redaction_uses_child_deadline_during_held_append(self):
        from upms import delivery, refsize

        (victim,), = self.sql("SELECT revision_id FROM canonical.event ORDER BY commit_position LIMIT 1")
        positions, loaded = self.restore_with_pending([
            ("redaction", {"event_revision": victim, "remove_spans": [{"byte_start": 0, "byte_end": 1}]})])
        position, = positions
        c, _, log, _ = self.opened(loaded)
        store = ObjectStore(restore.Places(loaded["data"]).objects)
        self.addCleanup(store.close)
        restored = LoggedOperations(c, log, restore.handlers(self.tenant, committer=c, store=store))
        args = {"position": position, "choice": "reissue", **self.entry(loaded)}
        append = log.append

        def stop_child(body, **options):
            if body["kind"] == "redaction":
                raise rl.CopyUnavailable
            return append(body, **options)

        with mock.patch.object(log, "append", side_effect=stop_child), self.assertRaises(UpmsError) as refused:
            restore.resolve(restored, **args)
        self.assertEqual(refused.exception.to_dict(), {"error": "recovery_log_unavailable"})
        disposition = log.resolved()[position].body
        parent = log.entry(disposition["resolution"]).body
        child_request = parent["replayable_state"]["reissue_request"]
        caller, scope = authz.Caller(self.owner), self.ids["scope"]
        draft = deletion.preview(c, caller, scope, new_id(), {"targets": [victim]})
        page = deletion.preview_page(delivery.Delivery(c, refsize.StandInTokens()), b"K" * 32,
                                     caller, scope, new_id(), "fixture", {}, "delete_preview",
                                     draft.result_id)
        release.begin_send(c, page.right_id)
        held, resume = Event(), Event()
        child_position = log.head + 1
        write = log.local.append

        def pause_decision(position, framed):
            if position == child_position + 1:
                held.set()
                self.assertTrue(resume.wait(12))
                raise OSError("fixture child decision unavailable")
            return write(position, framed)

        with ThreadPoolExecutor(max_workers=2) as clients, mock.patch.object(log.local, "append", side_effect=pause_decision):
            first = clients.submit(restore.resolve, restored, **args)
            try:
                self.assertTrue(held.wait(8))
                with self.assertRaises(UpmsError) as deadline:
                    first.result(timeout=5)
                self.assertEqual(deadline.exception.to_dict(), {"error": "barrier_deadline_failed"})
                self.assertNotIn(child_position, log.resolved())
                again = clients.submit(restore.resolve, restored, **args)
                with self.assertRaises(UpmsError) as retry:
                    again.result(timeout=2)
                self.assertEqual(retry.exception.to_dict(), {"error": "barrier_deadline_failed"})
            finally:
                resume.set()
            with restored._operation_lock():
                self.assertNotIn(child_position, log.resolved())
            self.assertEqual(restored._working, ())
            with restored.resolution_lock, restored._operation_lock():
                idle = clients.submit(restore.resolve, restored, **args)
                with self.assertRaises(UpmsError) as retry:
                    idle.result(timeout=2)
                self.assertEqual(retry.exception.to_dict(), {"error": "barrier_deadline_failed"})
                # D4 §14.2, "The deadline": authorization and admission come first.
                # If the original entry cannot be read for authorization, a
                # dependency refusal reveals no phase of the child.
                load = log.entry
                short, lost = {"return_value": log.local.frames()[:1]}, {"side_effect": local_fault()}
                fence_error = {"error": "barrier_deadline_failed"}
                log_error = {"error": "recovery_log_unavailable"}
                invalid_chain = {**log_error, "reason": "invalid_chain"}
                for scan, entry, expected in (
                        (lost, {"wraps": log.entry}, fence_error),
                        (short, {"wraps": log.entry}, fence_error),
                        ({"wraps": log.local.frames}, lost, log_error),
                        (lost, lost, log_error),
                        (short, lost, log_error),
                        ({"wraps": log.local.frames}, {"side_effect": rl.LogError("fixture chain")}, invalid_chain)):
                    with self.subTest(scan=list(scan), entry=list(entry)), mock.patch.object(log.local, "frames", **scan), \
                            mock.patch.object(log, "entry", **entry):
                        blocked = clients.submit(restore.resolve, restored, **args)
                        with self.assertRaises(UpmsError) as retry:
                            blocked.result(timeout=2)
                        self.assertEqual(retry.exception.to_dict(), expected)
                resolution = disposition["resolution"]
                # The parent and chain still read, but the child's individual entry
                # does not. Its canonical row must enforce W-66 before either lock.
                def child_unreadable(at):
                    if at == child_position:
                        raise local_fault()
                    return load(at)

                with mock.patch.object(log, "entry", side_effect=child_unreadable):
                    blocked = clients.submit(restore.resolve, restored, **args)
                    with self.assertRaises(UpmsError) as retry:
                        blocked.result(timeout=2)
                    self.assertEqual(retry.exception.to_dict(), {"error": "barrier_deadline_failed"})
            result, = self.q(loaded["core"], "SELECT result_ref FROM canonical.idempotency WHERE log_position = %s",
                             (resolution,))[0]

            def retried(*lost, fault, key_store=True, missing=False):
                """The retry while the whole log cannot be scanned and the entries at ``lost`` are not read or not found."""
                def unreadable(at):
                    if at in lost:
                        if missing:
                            return None
                        raise fault
                    return load(at)

                c.key_cache.drop_subject(result)
                with mock.patch.object(log, "entries", side_effect=fault), mock.patch.object(log, "entry", unreadable), \
                        (contextlib.nullcontext() if key_store else
                         mock.patch.object(c.kms, "unwrap", side_effect=crypto.KmsUnavailable())), \
                        self.assertRaises((UpmsError, rl.LogError)) as retry:
                    restore.resolve(restored, **args)
                error = retry.exception
                return error.to_dict() if isinstance(error, UpmsError) else rl.refusal(error).to_dict()

            # A missing parent can be replaced by its receipt. Authorization
            # still needs the original entry (D4 §14.2).
            for lost in ((position,), (resolution,), (position, resolution, child_position)):
                for fault, unavailable in ((local_fault(), log_error), (rl.LogError("fixture chain"), invalid_chain)):
                    with self.subTest(lost=lost, fault=type(fault).__name__):
                        self.assertEqual(retried(*lost, fault=fault), unavailable if position in lost else fence_error)
            for gone, expected in ((position, log_error), (resolution, fence_error)):
                with self.subTest(gone=gone):
                    self.assertEqual(retried(gone, fault=local_fault(), missing=True), expected)
            self.assertEqual(retried(fault=local_fault(), key_store=False), fence_error)
            # F-B61-08: the identity carries another change. Its open fence is not that of the reissued request.
            for operation, answer in (("correction", "recovery_log_unavailable"), ("redaction", "barrier_deadline_failed")):
                self.q(loaded["core"], "UPDATE canonical.idempotency SET operation = %s WHERE log_position = %s"
                                       " RETURNING operation", (operation, child_position))
                self.assertEqual(retried(resolution, fault=local_fault())["error"], answer)
            # Nothing that can be read names the child: the log stays the answer, and no fence is claimed.
            self.assertEqual(retried(resolution, fault=local_fault(), key_store=False)["error"],
                             "recovery_log_unavailable")
            release.end_send(c, page.right_id)
            self.assertEqual(retried(resolution, fault=local_fault())["error"], "recovery_log_unavailable")
            held.clear()
            resume.clear()
        resolve_before = restored._resolve_before

        def pause_completion(position, **kwargs):
            if position == child_position:
                held.set()
                self.assertTrue(resume.wait(8))
            return resolve_before(position, **kwargs)

        with (ThreadPoolExecutor(max_workers=2) as clients,
              mock.patch.object(restored, "_resolve_before", side_effect=pause_completion)):
            again = clients.submit(restore.resolve, restored, **args)
            try:
                self.assertTrue(held.wait(5))
                retry = clients.submit(restore.resolve, restored, **args)
                with self.assertRaises(UpmsError) as pending:
                    retry.result(timeout=2)
                self.assertEqual(pending.exception.to_dict(), {"error": "pending", "request_id": child_request})
            finally:
                resume.set()
            self.assertEqual(again.result(timeout=5)["reissue"].outcome, "committed")
        done = restore.resolve(restored, **args)["reissue"]
        self.assertEqual(done.outcome, "committed")
        self.assertEqual(log.resolved()[position].body, disposition)
        self.assertEqual(log.resolved()[child_position].body["kind"], "commit")

    def test_F09_reissue_requires_fresh_bulk_confirmation(self):
        ops, source = self._source()
        scope = self.ids["scope"]
        caller = authz.Caller(self.owner, None, "inspection")
        from upms import delivery, refsize

        (logical,), = self.sql("SELECT logical_id FROM canonical.event JOIN canonical.record USING (revision_id)"
                               " ORDER BY canonical.event.commit_position LIMIT 1")
        draft = deletion.preview(self.committer, caller, scope, new_id(),
                                 {"targets": {"scope": scope, "logical_id": logical}})
        page = deletion.preview_page(delivery.Delivery(self.committer, refsize.StandInTokens()), b"K" * 32,
                                     caller, scope, new_id(), "fixture", {}, "delete_preview",
                                     draft.result_id)
        release.begin_send(self.committer, page.right_id)
        release.end_send(self.committer, page.right_id)
        position = self._pending(ops, "deletion_schedule", {"preview_id": draft.result_id,
                                                           "scope_id": scope, "actor_session": None})
        old = self.log.entry(position).body["replayable_state"]
        loaded = self.restore(source, surviving=self.log.local.raw(), in_place=True)
        committer, _, _, restored = self.opened(loaded)
        arguments = {"position": position, "choice": "reissue", **self.entry(loaded)}
        offer = restore.resolve(restored, **arguments)["reissue_confirmation"]
        first, second = (c.open_result(c._connection(), ref)["preview"]["targets"] for c, ref in (
            (self.committer, draft.result_id), (committer, offer["preview_ref"])))
        self.assertEqual(second, first)
        self.assertEqual(self.q(loaded["core"], "SELECT count(*) FROM canonical.deletion"), [(0,)])
        server_key = b"R" * 32
        page = deletion.preview_page(delivery.Delivery(committer, refsize.StandInTokens()), server_key,
                                     caller, scope, new_id(), "fixture", {}, "delete_preview",
                                     offer["preview_ref"])
        token = json.loads(page.result)["confirmation_token"]
        release.begin_send(committer, page.right_id)
        release.end_send(committer, page.right_id)
        request = offer["request_id"]
        with self.assertRaises(UpmsError):
            deletion.confirmation(committer._connection(), server_key, self.tenant, caller, token,
                                  request_id=new_id())
        selected = deletion.confirmation(committer._connection(), server_key, self.tenant, caller, token,
                                         request_id=request)
        self.assertTrue(selected["bulk"])
        child = restored.run(principal=self.owner, request_id=request, operation="deletion_schedule",
                             args={**selected, "confirmation_token": token, "actor_session": None})
        self.assertEqual(child.outcome, "committed")
        self.assertEqual(child.result["status"], "scheduled")
        self.assertGreater(child.result["execute_at"], old["execute_at"])
        self.assertNotEqual(child.result["deletion_id"], old["deletion_id"])
        self.assertEqual(restore.resolve(restored, **arguments)["reissue"].result, child.result)
        self.assertEqual(self.q(loaded["core"], "SELECT target_revisions FROM canonical.deletion"), [(old["targets"],)])
        ops.resolve_unresolved()

    def test_p39_a_reissue_that_the_kms_stops_changes_nothing_and_can_be_sent_again(self):
        """D4 §§14.4 step 3, 15 (F-P37R2-02): the replacement is not lost while the KMS only does not answer."""
        texts = [f"Synthetic {name} note." for name in ("first", "second")]
        corrected, redacted = (capture.capture_direct(
            self.committer, self.store, principal=self.owner, request_id=new_id(), scope=self.ids["scope"],
            text=text.encode()).result["revision_id"] for text in texts)
        positions, loaded = self.restore_with_pending([
            ("correction", {"target_revision": corrected, "replacement": "Synthetic corrected note."}),
            ("redaction", {"event_revision": redacted, "remove_spans": [{"byte_start": 0, "byte_end": 10}]})])
        committer, _, log, _ = self.opened(loaded)
        # The correction's staged text, as an archive taken a moment later holds it.
        with psycopg.connect(self.super_dsn) as live, psycopg.connect(loaded["admin"], autocommit=True) as restored_db:
            replacement = log.entry(positions[0]).body["replayable_state"]["replacement"]
            staged = live.execute("SELECT to_jsonb(s) FROM upms_meta.lifecycle_stage s WHERE revision_id = %s",
                                  (replacement,)).fetchone()[0]
            restored_db.execute("INSERT INTO upms_meta.lifecycle_stage SELECT * FROM"
                                " jsonb_populate_record(NULL::upms_meta.lifecycle_stage, %s)", (Jsonb(staged),))
        actor = authz.Caller(self.owner)
        with closing(ObjectStore(restore.Places(loaded["data"]).objects)) as store:
            restored = LoggedOperations(committer, log, restore.handlers(self.tenant, committer=committer, store=store))
            for position, expected in zip(positions, ("Synthetic corrected note.", "second note.")):
                with self.subTest(position=position):
                    arguments = {"position": position, "choice": "reissue", **self.entry(loaded)}
                    before = log.local.raw()
                    with mock.patch.object(committer.kms, "unwrap", side_effect=crypto.KmsUnavailable()), \
                            self.assertRaises(UpmsError) as stopped:
                        restore.resolve(restored, **arguments)
                    self.assertEqual(stopped.exception.to_dict(), {"error": "payload_unavailable", "reason": "kms"})
                    self.assertTrue(log.local.raw() == before and position in restored.unresolved)
                    # W-68: the database does not answer the read of the replacement. No loss, and the old hold.
                    execute, table = psycopg.Connection.execute, ("upms_meta.lifecycle_stage", "canonical.key_inventory")

                    def unread(conn, query, *given, **kw):
                        if position in restored.unresolved and any(name in str(query) for name in table):
                            raise database_outage("synthetic outage")
                        return execute(conn, query, *given, **kw)
                    with mock.patch.object(psycopg.Connection, "execute", unread), \
                            self.assertRaises(Exception) as stopped:
                        restore.resolve(restored, **arguments)
                    self.assertIsInstance(stopped.exception, UpmsError)
                    self.assertEqual(stopped.exception.to_dict(), {"error": "payload_unavailable", "reason": "database"})
                    self.assertTrue(log.local.raw() == before and position in restored.unresolved)
                    self.assertEqual(restored.contained, {self.ids["scope"]: position})
                    stored = committer.stored
                    first_outage = [database_outage()]

                    def initial_lookup(*args, **options):
                        if first_outage:
                            raise first_outage.pop()
                        return stored(*args, **options)

                    # C-18-37 isolates the blocked step with reply checks usable.
                    with mock.patch.object(committer, "stored", side_effect=initial_lookup), \
                            self.assertRaises(UpmsError) as stopped:
                        restore.resolve(restored, **arguments)
                    self.assertEqual(stopped.exception.to_dict(), {"error": "payload_unavailable", "reason": "database"})
                    if position == positions[1]:                # the only replacement that is made from a file
                        with mock.patch.object(crypto.KeyCache, "expires_at", return_value=0), \
                                self.assertRaises(UpmsError) as stopped:       # its key's time ends before each use
                            restore.resolve(restored, **arguments)
                        self.assertEqual(stopped.exception.to_dict(),
                                         {"error": "payload_unavailable", "reason": "key_deadline"})
                        self.assertTrue(log.local.raw() == before and position in restored.unresolved)
                        away, gone = OSError(5, "input/output error"), ObjectUnavailable(redacted, "missing")
                        # Exercise the reissue boundary as well as the lower-level
                        # store, which may already translate the exception.
                        with mock.patch.object(reads, "_text", side_effect=away), self.assertRaises(UpmsError) as stopped:
                            restore.resolve(restored, **arguments)
                        self.assertEqual(stopped.exception.code, "payload_unavailable")
                        self.assertTrue(log.local.raw() == before and position in restored.unresolved)
                        for faults in ({"get": away}, {"get": gone, "make_durable": away}):     # F-B33-05
                            with contextlib.ExitStack() as stack, self.assertRaises(UpmsError) as stopped:
                                for name, fault in faults.items():
                                    stack.enter_context(mock.patch.object(store, name, side_effect=fault))
                                restore.resolve(restored, **arguments)
                            self.assertEqual(stopped.exception.to_dict(), {"error": "payload_unavailable", "reason": "payload_io"})
                            self.assertTrue(log.local.raw() == before and position in restored.unresolved)
                    # D4 §15 (Amendment 15): the reply holds two results. Its time ends before it is
                    # finished. Both changes stand, and a repeat gives them.
                    cache, shift, deliver = committer.key_cache, [0.0], restore._deliver_reissue
                    clock = cache.clock

                    def slow(*args, shift=shift, deliver=deliver):
                        made = deliver(*args)
                        shift[0] += 60
                        return made

                    head = log.head
                    with mock.patch.object(cache, "clock", lambda clock=clock, shift=shift: clock() + shift[0]), \
                            mock.patch.object(restore, "_deliver_reissue", slow), self.assertRaises(UpmsError) as late:
                        restore.resolve(restored, **arguments)
                    self.assertEqual(late.exception.to_dict(), {"error": "payload_unavailable", "reason": "key_deadline"})
                    self.assertGreater(log.head, head)
                    self.assertNotIn(position, restored.unresolved)
                    head = log.head
                    revision = restore.resolve(restored, **arguments)["reissue"].result["revision_id"]
                    self.assertEqual(log.head, head, "the repeat did something again")
                    with reads.read_snapshot(loaded["core"]) as conn:
                        text = reads._text(committer, store, reads.target(conn, actor, self.tenant, revision))
                    self.assertEqual(text.decode(), expected)

    def test_W66_resolution_commit_without_disposition_is_pending(self):
        source_ops, source = self._source()
        (target,), = self.sql("SELECT revision_id FROM canonical.event ORDER BY commit_position LIMIT 1")
        position = self._pending(source_ops, "restriction_tag", {"target": target, "tag": "health"})

        def reset_source():
            cut_back(self.log, position - 1)
        self.addCleanup(reset_source)
        loaded = self.restore(source, surviving=self.log.local.raw(), in_place=True)
        committer, _, log, _ = self.opened(loaded)
        with closing(ObjectStore(restore.Places(loaded["data"]).objects)) as store:
            ops = LoggedOperations(committer, log, restore.handlers(self.tenant, committer=committer, store=store))
            request = new_id()
            args = {**self.entry(loaded), "position": position, "choice": "set_aside", "request_id": request}
            append = log.append

            def fail_disposition(body, **kwargs):
                if body["kind"] == "disposition":
                    raise rl.CopyUnavailable(copy="local", reason="io_error")
                return append(body, **kwargs)

            with mock.patch.object(log, "append", side_effect=fail_disposition), self.assertRaises(UpmsError) as blocked:
                restore.resolve(ops, **args)
            self.assertEqual(blocked.exception.to_dict(), {"error": "recovery_log_unavailable",
                                                           "pending": True, "request_id": request})
            resolution = log.head - 1
            self.assertEqual(log.entry(resolution).body["kind"], "restore_resolution")
            self.assertEqual(log.resolved()[resolution].body["kind"], "commit")
            self.assertNotIn(position, log.resolved())
            self.assertIn(position, ops.unresolved)
            finished = restore.resolve(ops, **args)["resolution"]
            self.assertTrue(finished.replayed)
            self.assertEqual(log.resolved()[position].body["resolution"], resolution)
            self.assertNotIn(position, ops.unresolved)
            # BK-10 (g): both decisions stand, and the resolution's own result cannot be opened for now.
            self.assertEqual({key: finished.result[key] for key in ("old_position", "choice")},
                             {"old_position": position, "choice": "set_aside"})
            head = log.head
            committer.key_cache.drop_subject(finished.result_id)
            with mock.patch.object(committer.kms, "unwrap", side_effect=crypto.KmsUnavailable()) as opened, \
                    self.assertRaises(UpmsError) as blocked:
                restore.resolve(ops, **args)
            opened.assert_called()
            self.assertEqual(blocked.exception.to_dict(), {
                "error": "payload_unavailable", "reason": "kms", "outcome": "committed", "request_id": request,
                "result_available": False})
            again = restore.resolve(ops, **args)["resolution"]
            self.assertEqual((again.outcome, again.result_id, again.result),
                             ("committed", finished.result_id, finished.result))
            self.assertEqual(log.head, head)

    def test_p39_a_reissue_that_stops_says_that_the_old_entry_is_decided_and_keeps_its_identity(self):
        """D4 §14.4 step 3 (F-B29-05). The new request stops after its own commit, then before its end is recorded, then
        with its result closed. The reply describes the child binding. The durable disposition stays in force."""
        ops, source = self._source()
        (target,), = self.sql("SELECT revision_id FROM canonical.event ORDER BY commit_position LIMIT 1")
        position = self._pending(ops, "restriction_tag", {"target": target, "tag": "health"})

        def reset_source():
            cut_back(self.log, position - 1)
        self.addCleanup(reset_source)
        loaded = self.restore(source, surviving=self.log.local.raw(), in_place=True)
        committer, _, log, _ = self.opened(loaded)
        with closing(ObjectStore(restore.Places(loaded["data"]).objects)) as store:
            restored = LoggedOperations(committer, log, restore.handlers(self.tenant, committer=committer, store=store))
            arguments = {"position": position, "choice": "reissue", **self.entry(loaded)}
            commit = committer.commit_bound
            standby = {"error": "replica_unavailable"}

            def unconfirmed(**args):
                result = commit(**args)
                if args["operation"] == "restriction_tag":
                    raise UpmsError("replica_unavailable")
                return result

            def stopped(patched):
                with patched, self.assertRaises(UpmsError) as error:
                    restore.resolve(restored, **arguments)
                return error.exception.to_dict()

            first = stopped(mock.patch.object(committer, "commit_bound", unconfirmed))
            decision = log.resolved()[position].body
            self.assertEqual((decision["kind"], decision["choice"]), ("disposition", "reissue"))
            request = log.entry(decision["resolution"]).body["replayable_state"]["reissue_request"]
            new = log.head
            self.assertNotIn(new, log.resolved())
            self.assertEqual(first, {**standby, "pending": True, "request_id": request})
            self.assertEqual(stopped(mock.patch.object(restored, "_resolve", side_effect=UpmsError("replica_unavailable"))),
                             first)
            self.assertEqual(stopped(mock.patch.object(release, "wait_for_senders", side_effect=UpmsError("replica_unavailable"))),
                             {**standby, "outcome": "committed", "request_id": request, "result_available": False})
            self.assertEqual(log.resolved()[new].body["kind"], "commit")
            result = committer._connection().execute(
                "SELECT result_ref FROM canonical.idempotency WHERE log_position = %s", (new,)).fetchone()[0]
            committer.key_cache.drop_subject(result)
            self.assertEqual(stopped(mock.patch.object(committer.kms, "unwrap", side_effect=crypto.KmsUnavailable())),
                             {"error": "payload_unavailable", "reason": "kms", "outcome": "committed",
                              "request_id": request, "result_available": False})
            self.assertEqual(restore.resolve(restored, **arguments)["reissue"].outcome, "committed")
            self.assertEqual([e.position for e in log.entries() if e.body["kind"] == "restriction_tag"], [position, new])

    def test_p78_each_step_of_a_reissue_is_refused_with_its_own_proof(self):
        """D4 §14.4 step 3 (Amendment 14): "apply §14.2 to the binding of the step actually blocked. Proof about R does
        not establish admission, outcome or fences for the new request." The new request was refused before it had an
        entry, and its result is closed, or the time ends in one step or in the other (§15, Amendment 15)."""
        ops, source = self._source()
        (target,), = self.sql("SELECT revision_id FROM canonical.event ORDER BY commit_position LIMIT 1")
        position, second = (self._pending(ops, "restriction_tag", {"target": target, "tag": tag})
                            for tag in ("health", "restricted"))

        def reset_source():
            cut_back(self.log, position - 1)
        self.addCleanup(reset_source)
        loaded = self.restore(source, surviving=self.log.local.raw(), in_place=True)
        committer, _, log, _ = self.opened(loaded)
        cache, deliver = committer.key_cache, restore._deliver_reissue
        with closing(ObjectStore(restore.Places(loaded["data"]).objects)) as store:
            restored = LoggedOperations(committer, log, restore.handlers(self.tenant, committer=committer, store=store))
            arguments = {"position": position, "choice": "reissue", "request_id": new_id(), **self.entry(loaded)}
            tags, unknown = restored.handlers["restriction_tag"], UpmsError("not_found_or_unauthorized")

            def refused():
                """As the daemon answers it: in the attempt of the owner's request."""
                with cache.attempt(crypto.Attempt(cache.clock)) as attempt:
                    attempt.request = arguments["request_id"]
                    try:
                        restore.resolve(restored, **arguments)
                    except UpmsError as error:
                        return (crypto.late(error) if isinstance(error, crypto.LeaseEnded) else error).to_dict()
                self.fail("nothing was refused")

            with mock.patch.object(tags, "prepare", side_effect=unknown), \
                    mock.patch.object(restore, "_deliver_reissue", side_effect=crypto.LeaseEnded("key_deadline")):
                first = refused()               # R is done, and N was not asked for
            with mock.patch.object(tags, "prepare", side_effect=unknown):
                new = restore.resolve(restored, **arguments)["reissue"]
            self.assertEqual((new.outcome, new.result), ("void", {"error": "not_found_or_unauthorized"}))
            decision = log.resolved()[position].body
            request = log.entry(decision["resolution"]).body["replayable_state"]["reissue_request"]
            proved = {"error": "payload_unavailable", "result_available": False}
            old = {**proved, "request_id": arguments["request_id"], "outcome": "committed"}
            new_one = {**proved, "request_id": request, "outcome": "void"}
            self.assertEqual(first, {**old, "reason": "key_deadline"})
            native = committer.kms.unwrap

            def closed(wrapper, wrapped, context):
                if context.endswith(new.result_id.encode()):
                    raise crypto.KmsUnavailable()
                return native(wrapper, wrapped, context)
            cache.drop_subject(new.result_id)
            with self.subTest("its result is closed"), mock.patch.object(committer.kms, "unwrap", closed):
                self.assertEqual(refused(), {**new_one, "reason": "kms"})
            clock = cache.clock
            shift, resolved = [0.0], restored._resolve_entry

            def last(*args):
                made = deliver(*args)
                shift[0] = 60.0
                return made

            def between(entry, *args):
                if entry["kind"] == "restriction_tag":
                    shift[0] = 60.0             # its entry is accepted, and its commit has a time of its own
                return resolved(entry, *args)

            with mock.patch.object(cache, "clock", lambda: clock() + shift[0]):
                with self.subTest("time, the new request"), mock.patch.object(restore, "_deliver_reissue", last):
                    self.assertEqual(refused(), {**new_one, "reason": "key_deadline"})
                shift[0] = 0.0
                arguments.update(position=second, request_id=new_id())
                with self.subTest("time, the resolution"), mock.patch.object(restored, "_resolve_entry", between):
                    self.assertEqual(refused(), {**old, "request_id": arguments["request_id"], "reason": "key_deadline"})
                shift[0] = 0.0
            self.assertEqual(restore.resolve(restored, **arguments)["reissue"].outcome, "committed")
            self.assertEqual(log.resolved()[position].body, decision)

    def test_F09_missing_replacement_can_be_set_aside(self):
        ops, source = self._source()
        (victim,), = self.sql("SELECT revision_id FROM canonical.event ORDER BY commit_position LIMIT 1")
        for kind, args in (("correction", {"target_revision": victim, "replacement": "Synthetic absent text."}),
                           ("redaction", {"event_revision": victim,
                                          "remove_spans": [{"byte_start": 0, "byte_end": 1}]})):
            with self.subTest(kind=kind):
                position = self._pending(ops, kind, args)
                surviving = self.log.local.raw()
                cut_back(self.log, position - 1)
                loaded = self.restore(source, surviving=surviving, in_place=True)
                committer, _, log, _ = self.opened(loaded)
                with closing(ObjectStore(restore.Places(loaded["data"]).objects)) as store:
                    if kind == "redaction":
                        store.remove(victim)
                    restored = LoggedOperations(committer, log, restore.handlers(
                        self.tenant, committer=committer, store=store))
                    auth = self.entry(loaded)
                    with self.assertRaises(UpmsError) as refused:
                        restore.resolve(restored, position=position, choice="reissue", **auth)
                    self.assertEqual(refused.exception.fields.get("reason"), "reissue_replacement_lost")
                    self.assertEqual(refused.exception.fields.get("disposition"), "set_aside")
                    self.assertIn(position, restored.unresolved)
                    answer = restore.resolve(restored, position=position, choice="set_aside", **auth)
                    self.assertEqual(answer["resolution"].outcome, "committed")

    def test_rt154_a_resumed_child_has_its_own_deadline(self):
        (victim,), = self.sql("SELECT revision_id FROM canonical.event ORDER BY commit_position LIMIT 1")
        (position,), loaded = self.restore_with_pending([
            ("redaction", {"event_revision": victim, "remove_spans": [{"byte_start": 0, "byte_end": 1}]})])
        c, _, log, _ = self.opened(loaded)
        store = ObjectStore(restore.Places(loaded["data"]).objects)
        self.addCleanup(store.close)
        restored = LoggedOperations(c, log, restore.handlers(self.tenant, committer=c, store=store))
        args = {"position": position, "choice": "reissue", **self.entry(loaded)}
        commit = c.commit_bound

        def stop_child(**options):
            if options["operation"] == "redaction":
                raise Crash("before_canonical")
            return commit(**options)

        with mock.patch.object(c, "commit_bound", side_effect=stop_child), self.assertRaises(Crash):
            restore.resolve(restored, **args)
        child = log.head
        self.assertEqual(log.entry(child).body["kind"], "redaction")
        self.assertNotIn(child, log.resolved())
        caller, scope = authz.Caller(self.owner), self.ids["scope"]
        draft = deletion.preview(c, caller, scope, new_id(), {"targets": [victim]})
        page = deletion.preview_page(delivery.Delivery(c, refsize.StandInTokens()), b"K" * 32, caller, scope, new_id(),
                                     "fixture", {}, "delete_preview", draft.result_id)
        release.begin_send(c, page.right_id)
        held, resume, write = Event(), Event(), log.local.append

        def pause_decision(at, framed):
            if at == child + 1:
                held.set()
                self.assertTrue(resume.wait(12))
            return write(at, framed)

        with ThreadPoolExecutor(1) as client, mock.patch.object(log.local, "append", side_effect=pause_decision):
            again = client.submit(restore.resolve, restored, **args)
            try:
                self.assertTrue(held.wait(8))
                with self.assertRaises(UpmsError) as late:
                    again.result(timeout=5)
                self.assertEqual(late.exception.to_dict(), {"error": "barrier_deadline_failed"})
                self.assertNotIn(child, log.resolved())
            finally:
                resume.set()
        release.end_send(c, page.right_id)


@skipUnless(UNIX and PG_BIN, "requires PostgreSQL replica sockets")
class PhysicalCustody(test_replica.ReplicaDeletionFixture):
    archive_wal = True

    def _bytes_in_base(self, repository, directory, needles):
        identity = x25519.Identity.from_str(self.inst.kms.get_secret(replica_backup.SECRET).decode("ascii"))
        raw = pyrage.decrypt((directory / "base.age").read_bytes(), [identity])
        hits = set()
        with tarfile.open(fileobj=io.BytesIO(raw)) as bundle:
            for item in bundle:
                data = bundle.extractfile(item).read()
                if item.name.endswith(".tar.gz"):
                    data = gzip.decompress(data)
                hits.update(i for i, needle in enumerate(needles) if needle in data)
        return hits

    def test_F01_base_custody_stage_statistics_and_idle_writer(self):
        from contextlib import nullcontext

        self.enable()
        start = at = replica_backup.now()
        repository = self.physical_repository(lambda: at)
        for n, case in enumerate(("stage", "statistics", "idle_writer")):
            at = start + timedelta(days=n)
            with self.subTest(case=case):
                victim = self.capture()["result"]["result"]["revision_id"]
                needles = []
                if case == "stage":
                    original = lifecycle.Barrier.stage
                    def stage(handler, prepared):
                        original(handler, prepared)
                        needles.extend(bytes(value) for value in self.sql(
                            "SELECT wrapped_key, sealed FROM upms_meta.lifecycle_stage WHERE revision_id = %s",
                            (prepared.replayable_state["replacement"],))[0])
                    with mock.patch.object(lifecycle.Barrier, "stage", autospec=True, side_effect=stage):
                        reply = self.call("correct", target_revision=victim, replacement="Synthetic replacement.",
                                          request_id=new_id())
                    victim = json.loads(reply["result"]["envelope"])["result"]["revision_id"]
                    (sealed,), = self.sql("SELECT sealed FROM canonical.context_frame WHERE revision_id = %s",
                                          (victim,))
                    needles.extend((bytes(sealed), b"Synthetic replacement."))
                (wrapped,), = self.sql("SELECT wrapped_key FROM canonical.key_inventory WHERE subject_ref = %s",
                                       (victim,))
                if not needles:
                    needles = [bytes(wrapped)]
                if case == "statistics":
                    self.sql("ANALYZE canonical.key_inventory")
                writer = psycopg.connect(self.core_dsn) if case == "idle_writer" else nullcontext()
                with writer as idle:
                    if idle is not None:
                        idle.execute("SELECT pg_current_xact_id()")
                    identity = self.delete(victim)
                    for _ in range(16):
                        if self.status(identity)["state"] in ("purged_live", "managed_complete", "complete"):
                            break
                        self.inst.purge.tick()
                    else:
                        self.fail("target stayed live")
                    before = set(repository.root.glob("*/base.age"))
                    self.finish_physical_cut(repository)
                    (physical,) = set(repository.root.glob("*/base.age")) - before
                    hits = self._bytes_in_base(repository, physical.parent, needles)
                    (copy,), = self.sql("SELECT backup_id FROM canonical.backup_inventory WHERE location = %s",
                                       (physical.parent.name + "/base.age",))
                    listed = {item["copy"] for item in self.status(identity)["backups"] if item["may_exist"]}
                    if idle is None:
                        self.assertEqual(hits, set())
                        self.assertNotIn(copy, listed)
                    else:
                        self.assertIn(0, hits)
                        self.assertIn(copy, listed)


@skipUnless(PG_BIN, "requires PostgreSQL")
class CatalogueMigration(DbCase):
    migrate_on_setup = False

    def test_F01_migration_discards_existing_statistics_in_all_modes(self):
        migrate.migrate(self.super_dsn, tuple(m for m in migrate.MIGRATIONS
                                             if m.version < migrate.PHYSICAL_CUSTODY_SCHEMA))
        self.sql("INSERT INTO upms_meta.tenant(tenant_id) VALUES ('fixture')")
        self.sql(
            """INSERT INTO upms_meta.lifecycle_stage
               (revision_id, tenant_id, commit_position, committed_at, key_id, scope_key_ref, wrapped_key, sealed)
               SELECT i::text, 'fixture', 1, clock_timestamp(), 'key', 'scope', decode(md5(i::text),'hex'),
                      decode(md5((i + 100)::text),'hex') FROM generate_series(1, 8) i""")
        self.sql("ANALYZE upms_meta.lifecycle_stage")
        def samples():
            return self.sql("SELECT count(*) FROM pg_stats WHERE schemaname = 'upms_meta'"
                            " AND tablename = 'lifecycle_stage' AND attname IN ('wrapped_key','sealed')")[0][0]
        self.assertEqual(samples(), 2)
        (before,), = self.sql("SELECT pg_relation_filenode('pg_statistic')")
        with psycopg.connect(self.super_dsn) as idle:          # a non-service transaction meets the snapshot guard
            idle.execute("SELECT pg_current_xact_id()")
            with self.assertRaises(UpmsError) as blocked:
                migrate.migrate(self.super_dsn)
            self.assertEqual(blocked.exception.fields.get("reason"), "migration_snapshot_active")
        self.assertEqual(migrate.migrate(self.super_dsn).resumed, [migrate.PHYSICAL_CUSTODY_SCHEMA])
        (after,), = self.sql("SELECT pg_relation_filenode('pg_statistic')")
        self.assertNotEqual(before, after)
        self.sql("ANALYZE upms_meta.lifecycle_stage")
        self.assertEqual(samples(), 0)


@skipUnless(PG_BIN, "requires PostgreSQL")
class FreshCatalogue(DbCase):
    migrate_on_setup = False

    def test_F01_fresh_schema_has_no_legacy_catalogue_to_rewrite(self):
        with psycopg.connect(self.super_dsn) as idle:
            idle.execute("SELECT pg_current_xact_id()")
            self.assertEqual(migrate.migrate(self.super_dsn).version, migrate.CODE_VERSION)
        self.assertEqual(self.sql(
            "SELECT attstattarget FROM pg_attribute WHERE attrelid = 'upms_meta.lifecycle_stage'::regclass"
            " AND attname IN ('wrapped_key', 'sealed')"), [(0,), (0,)])


@skipUnless(PG_BIN, "requires PostgreSQL")
class LegacyPhysicalProof(test_restore.RestoreCase):
    def test_F01_old_archive_does_not_restore_an_incomplete_exclusion_proof(self):
        self.committer.internal(lambda txn: txn.insert("backup_inventory", {
            "backup_id": new_id(), "kind": "base", "location": "fixture/base.age",
            "target": "secondary", "state": "current", "covered_positions": Range(0, txn.position + 1),
            "key_rewrite_position": txn.position}))
        source = self.archive_cls()
        current = self.validated(source)
        older, _ = self.older_archive(max(step.version for step in migrate.MIGRATIONS
                                          if step.version < migrate.PHYSICAL_CUSTODY_SCHEMA))
        for validated, preserved in ((current, True), (older, False)):
            with self.subTest(preserved=preserved), mock.patch.object(self, "validated", return_value=validated):
                out = self.restore(source, in_place=True)
                self.assertEqual(self.q(out["core"], "SELECT key_rewrite_position IS NOT NULL"
                                                    " FROM canonical.backup_inventory WHERE kind = 'base'"),
                                 [(preserved,)])


@skipUnless(UNIX and PG_BIN, "requires PostgreSQL replica sockets")
class PhysicalRetry(test_replica.ReplicaDeletionFixture):
    archive_wal = True

    def test_F08_base_failure_backs_off_and_reuses_rewrite(self):
        self.enable()
        at = replica_backup.now()
        repository = self.physical_repository(lambda: at)
        run = replica_backup.subprocess.run
        def failed(args, **kwargs):
            if Path(args[0]).name == "pg_basebackup":
                return mock.Mock(returncode=1)
            return run(args, **kwargs)
        with mock.patch.object(replica_backup.subprocess, "run", side_effect=failed):
            with self.assertRaises(UpmsError):
                repository.tick(self.inst)
            at += timedelta(seconds=15)
            repository.tick(self.inst)
            at += timedelta(minutes=10)
            with self.assertRaises(UpmsError):
                repository.tick(self.inst)
            self.assertEqual(self.sql("SELECT count(*) FROM upms_meta.key_inventory_rewrite"), [(1,)])
            victim = self.capture()["result"]["result"]["revision_id"]
            identity = self.delete(victim)
            self.purge_to(identity, "purged_live")
            at += timedelta(minutes=10)
            with self.assertRaises(UpmsError):
                repository.tick(self.inst)
            self.assertEqual(self.sql("SELECT count(*) FROM upms_meta.key_inventory_rewrite"), [(2,)])
