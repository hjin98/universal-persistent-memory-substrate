"""P53 archive intervals, send decisions and present custody of historical deletions."""
from dataclasses import replace
import hashlib
import json
from pathlib import Path
from unittest import mock

import psycopg
from psycopg.types.json import Jsonb
from psycopg.types.range import Range

from upms import archive, authz, backup, deletion, index_jobs, keys, purge, reads, recovery_log
from upms.db import migrate
from upms.errors import UpmsError
from upms.ids import new_id

from . import base, test_archive_ops, test_backup, test_deletion


class Custody(test_deletion.DeletionFixture):
    local = test_archive_ops.ArchiveDeletion.local

    def setUp(self):
        super().setUp()
        self.direct(f"P53 fixture survivor for {self._testMethodName}")

    def record_copy(self, cut, *, history=None, target=None, archive_id=None):
        writer = self.inst.archives.writer()
        aid = archive_id or archive.new_archive_id()
        now = backup._now()
        name = archive.archive_name(self.tenant, now, aid)
        args = dict(archive_id=aid, target_id=target or new_id(), name=name, cut=cut, cut_at=now.isoformat(),
                    closure={"closure": "closed"}, off_machine=False)
        copy = writer.record(**args, state="staged", prior_state=None, may_exist=True, claimed=[name],
                             cut_history=history)
        self.addCleanup(self.sql, "DELETE FROM canonical.backup_inventory WHERE backup_id=%s", (copy,))
        return {**args, "backup_id": copy, "state": "staged", "claimed": [name]}

    def key_row(self, unit):
        return self.sql("SELECT key_id, key_version, state, destroyed_position, destruction_checked_position,"
                        " length(wrapped_key) FROM canonical.key_inventory WHERE subject_ref=%s", (unit,))[0]

    def observed(self, identity, unit):
        with reads.read_snapshot(self.core_dsn) as conn:
            row = deletion._row(conn, self.tenant, identity)
            status, details = deletion._status(conn, self.tenant, authz.Caller(self.ids["owner"]), row)
            key, version, *_ = self.key_row(unit)
            copies = keys.inventory_copies(conn, self.tenant, key, version)
        return status, details, copies

    def held(self, identity, unit, deletion_copies, key_copies=None, *, staging=()):
        status, details, copies = self.observed(identity, unit)
        self.assertEqual({c["copy"] for c in details["backups"] if c["may_exist"]}, set(deletion_copies))
        self.assertEqual({c["backup_id"] for c in copies if c["kind"] == "archive"},
                         set(deletion_copies if key_copies is None else key_copies))
        self.assertEqual(details["archive_staging"], list(staging))
        self.assertEqual([c["archive_id"] for c in copies if c["kind"] == "staging"], list(staging))
        return status, next(s for s in details["surfaces"] if s["surface"] == "keys")

    def test_two_unit_cuts_keep_a_legacy_wrap_after_live_cleanup(self):
        first, second = sorted([self.direct("first P53 cut unit"), self.direct("second P53 cut unit")])
        identity = self.drop([first, second])["deletion_id"]
        created, = self.sql("SELECT commit_position FROM canonical.record WHERE revision_id=%s", (first,))[0]
        first_copy = self.record_copy(created)
        at_creation = first_copy["backup_id"]
        with mock.patch.object(purge, "CLEANUP_BATCH", 1):
            for _ in range(10):
                self.inst.purge.tick()
                (cut,), = self.sql("SELECT wrapped_removed_position FROM canonical.key_inventory"
                                   " WHERE subject_ref=%s", (first,))
                if cut is not None:
                    break
        self.assertIsNotNone(cut)
        self.assertEqual(self.key_row(second)[2], "live")
        second_copy = self.record_copy(cut)
        between = second_copy["backup_id"]
        self.finish_purge(identity, states=("purged_live",))
        self.held(identity, first, {at_creation, between}, {at_creation})
        self.assertIn(between, {c.get("backup_id") for c in self.observed(identity, second)[2]})

        # A legacy wrapped form can leave after the live payload. The very same
        # cut that excluded the first unit now has to count its surviving wrap.
        self.sql("UPDATE canonical.key_inventory SET wrapped_removed_position=%s WHERE subject_ref=%s",
                 (cut + 1, first))
        self.held(identity, first, {at_creation, between})
        self.inst.archives.writer()._transition(first_copy, "failed", may_exist=False, claimed=[])
        self.held(identity, first, {between})
        self.inst.purge._retire()
        self.assertEqual(self.key_row(first)[2], "destroy_pending", "the later cut still holds the legacy wrap")
        self.sql("UPDATE canonical.key_inventory SET wrapped_removed_position=%s WHERE subject_ref=%s", (cut, first))
        self.held(identity, first, {between}, set())
        self.inst.purge._retire()
        self.assertEqual(self.key_row(first)[2], "destroyed")
        self.assertEqual(self.key_row(second)[2], "destroy_pending")

    def test_incomparable_cut_and_missing_creation(self):
        # One erased historical boundary is injected through the SQL function's normal
        # input: a missing canonical revision with a surviving data-key inventory row.
        unit = self.direct("P53 unproved comparison")
        identity = self.drop([unit])["deletion_id"]
        self.finish_purge(identity, states=("managed_complete",))
        created, = self.sql("SELECT commit_position FROM canonical.record WHERE revision_id=%s", (unit,))[0]
        copy = self.record_copy(created - 1, history=new_id())
        bid = copy["backup_id"]
        self.assertEqual(self.held(identity, unit, {bid})[0]["state"], "purged_live")
        self.sql("UPDATE canonical.backup_inventory SET cut_history=NULL WHERE backup_id=%s", (bid,))
        self.held(identity, unit, set())

        history = new_id()
        self.inst.committer.internal(lambda txn: txn.insert("restore_record", {
            "restore_id": history, "fault_class": "corruption", "proof": "proven", "log_position_applied": 0,
        }))
        self.addCleanup(self.sql, "DELETE FROM canonical.restore_record WHERE restore_id=%s", (history,))
        self.held(identity, unit, {bid})
        self.sql("UPDATE canonical.backup_inventory SET cut_history=%s WHERE backup_id=%s", (new_id(), bid))
        self.assertEqual(self.held(identity, unit, {bid})[1]["versions"], {"destroy_pending": 1})
        with reads.read_snapshot(self.core_dsn) as conn:
            due = keys._retirement_batch(conn, self.tenant, ("", 0))
        self.assertIn(self.key_row(unit)[:2], {row[:2] for row in due})
        self.sql("UPDATE canonical.backup_inventory SET cut_history=%s WHERE backup_id=%s", (history, bid))
        self.held(identity, unit, set())

        # The revision remains in the fixture for FK integrity. The missing-ref
        # trajectory is simulated by moving the identity used for the unit window.
        missing = new_id()
        units, = self.sql("SELECT units FROM canonical.deletion WHERE deletion_id=%s", (identity,))[0]
        self.sql("UPDATE canonical.deletion SET units=jsonb_set(units, '{0,ref}', to_jsonb(%s::text))"
                 " WHERE deletion_id=%s", (missing, identity))
        self.sql("UPDATE canonical.key_inventory SET subject_ref=%s WHERE subject_ref=%s", (missing, unit))
        self.held(identity, missing, {bid})
        self.sql("UPDATE canonical.key_inventory SET subject_ref=%s WHERE subject_ref=%s", (unit, missing))
        self.sql("UPDATE canonical.deletion SET units=%s WHERE deletion_id=%s", (Jsonb(units), identity))

    def test_old_states_two_targets_and_independent_staging(self):
        first = self.direct("completed before archive inventory was recovered")
        second = self.direct("only managed complete before archive inventory was recovered")
        old = self.drop([first])["deletion_id"]
        managed = self.drop([second])["deletion_id"]
        self.finish_purge(old, states=("managed_complete",))
        self.finish_purge(managed, states=("managed_complete",))
        self.sql("UPDATE canonical.deletion SET state='complete' WHERE deletion_id=%s", (old,))
        before = {r: self.key_row(r) for r in (first, second)}
        cut, = self.sql("SELECT min(purged_position)-1 FROM canonical.deletion WHERE deletion_id=ANY(%s)",
                        ([old, managed],))[0]
        a = self.record_copy(cut)
        b = self.record_copy(cut, archive_id=a["archive_id"])
        for identity, unit, recorded in ((old, first, "complete"), (managed, second, "managed_complete")):
            state, key_status = self.held(identity, unit, {a["backup_id"], b["backup_id"]})
            self.assertEqual((state["state"], state["recorded_state"], key_status["versions"]),
                             (("complete" if identity == old else "purged_live"), recorded, {"destroy_pending": 1}))

        writer = self.inst.archives.writer()
        writer._transition(a, "failed", may_exist=False, claimed=[])
        self.held(old, first, {b["backup_id"]})
        aid = archive.new_archive_id()
        self.sql("INSERT INTO upms_meta.archive_staging (archive_id,tenant_id,staging_dir) VALUES (%s,%s,%s)",
                 (aid, self.tenant, str(Path(self.root) / aid)))
        self.addCleanup(self.sql, "DELETE FROM upms_meta.archive_staging WHERE archive_id=%s", (aid,))
        writer._transition(b, "failed", may_exist=False, claimed=[])
        self.inst.purge._retire()
        status, key_status = self.held(old, first, set(), staging=(aid,))
        self.assertEqual((status["state"], key_status["versions"]), ("complete", {"destroy_pending": 1}))
        self.assertEqual({r: self.key_row(r) for r in before}, before)

        self.sql("DELETE FROM upms_meta.archive_staging WHERE archive_id=%s", (aid,))
        self.inst.purge._retire()
        for unit in before:
            _, _, state, original, checked, wrapper_size = self.key_row(unit)
            self.assertEqual((state, original, wrapper_size), ("destroyed", before[unit][3], 0))
            self.assertGreater(checked, before[unit][4])
        status, _ = self.held(old, first, set())
        self.assertEqual((status["state"], status["recorded_state"], status["outside_notice"]),
                         ("complete", "complete", None))
        self.assertEqual(self.outside_question(old)["reason"], "deletion_not_ready")
        self.assertEqual(self.held(old, first, set())[0]["state"], "complete")

    def test_p62_asked_after_both_an_attempted_send_and_no_send(self):
        for sent in (False, True):
            with self.subTest(sent=sent):
                unit = self.direct(f"P53 history of a send {sent}")
                created, = self.sql("SELECT commit_position FROM canonical.record WHERE revision_id=%s", (unit,))[0]
                aid = archive.new_archive_id()
                self.sql("INSERT INTO upms_meta.archive_staging (archive_id,tenant_id,staging_dir) VALUES (%s,%s,%s)",
                         (aid, self.tenant, str(Path(self.root) / aid)))
                self.addCleanup(self.sql, "DELETE FROM upms_meta.archive_staging WHERE archive_id=%s", (aid,))
                identity = self.drop([unit])["deletion_id"]
                self.finish_purge(identity, states=("purged_live",))
                writer = self.inst.archives.writer()
                target = self.local()
                area = Path(target["locator"]["path"])
                source = area.parent / new_id()
                self.addCleanup(source.unlink, missing_ok=True)
                built = stub_archive(source, self.tenant, created)
                def interrupt(label):
                    self.assertEqual(label, "archive.mid_upload")
                    raise OSError("fixture interruption during upload")

                destination = backup.LocalTarget(target["target_id"], str(area))
                destination.upload_hook = interrupt if sent else None
                if not sent:
                    # An existing name is detected before an attempt can send.
                    (area / built.name).touch()
                result = writer.publish(built, {**target, "retention": "unknown"}, destination)
                self.assertEqual(result.state, "failed")
                self.assertFalse((area / (built.name + ".partial")).exists())
                # Re-create this row from the two decided operations, as on replay
                # from a cut before either inventory row was present.
                entries = [e.body for e in writer.ops.log.entries()
                           if e.body.get("replayable_state", {}).get("archive_id") == built.archive_id]
                self.assertEqual(len(entries), 2)
                self.assertTrue(all(e["position"] in writer.ops.log.resolved() for e in entries))
                self.sql("DELETE FROM canonical.backup_inventory WHERE archive_id=%s", (built.archive_id,))
                for entry in entries:
                    handler = writer.ops.handlers["archive_copy"]
                    self.inst.committer.internal(lambda txn: handler.apply_decided(txn, entry))
                self.sql("DELETE FROM upms_meta.archive_staging WHERE archive_id=%s", (aid,))
                self.restart()
                self.finish_purge(identity, states=("managed_complete",))
                self.inst.purge._retire()
                status, details, _ = self.observed(identity, unit)
                self.assertEqual((status["state"], status["outside_notice"]),
                                 ("managed_complete", deletion.OUTSIDE))
                archived, = [copy for copy in details["backups"] if copy["copy"] == result.backup_id]
                self.assertEqual(archived["may_have_written"], sent)
                self.attest_outside(identity)
                self.assertEqual(self.state_of(identity), "complete")

    def test_missing_history_requires_the_answer(self):
        unit = self.direct("P53 lost history with no surviving target hold")
        identity = self.drop([unit])["deletion_id"]
        self.finish_purge(identity, states=("managed_complete",))
        rid = new_id()
        self.addCleanup(self.sql, "DELETE FROM canonical.restore_record WHERE restore_id=%s", (rid,))

        def record_gap(txn):
            txn.insert("restore_record", {"restore_id": rid, "fault_class": "corruption", "proof": "unproven_acknowledged",
                                          "log_position_applied": 0, "acknowledged_at": txn.committed_at,
                                          "unproven_interval": Range(txn.committed_at, None)})
        self.inst.committer.internal(record_gap)
        status, _, _ = self.observed(identity, unit)
        self.assertEqual((status["state"], status["outside_notice"]), ("managed_complete", deletion.OUTSIDE))

    def test_replayed_missing_unit_excludes_later_archive(self):
        unit = self.direct("Unit unavailable in the restore cut")
        original = self.drop([unit])["deletion_id"]
        entry = next(e.body for e in self.inst.logged.log.entries() if e.body["kind"] == "deletion_barrier"
                     and e.body["replayable_state"]["deletion_id"] == original)
        entry = json.loads(json.dumps(entry))
        lost, identity = new_id(), new_id()
        replayed = entry["replayable_state"]
        replayed.update(deletion_id=identity, targets=[lost], units=[{**replayed["units"][0], "ref": lost}])
        replayed.pop("preview_id", None)
        entry["allocated_ids"] = [identity]
        owner = self.inst.logged.handlers["deletion_barrier"]
        self.inst.committer.internal(lambda txn: owner.apply_decided(txn, entry))
        self.finish_purge(identity, states=("managed_complete",))
        cut, = self.sql("SELECT purged_position FROM canonical.deletion WHERE deletion_id=%s", (identity,))[0]
        late = self.record_copy(cut)["backup_id"]
        with reads.read_snapshot(self.core_dsn) as conn:
            status, details = deletion._status(conn, self.tenant, authz.Caller(self.ids["owner"]),
                                               deletion._row(conn, self.tenant, identity))
        self.assertEqual(status["state"], "managed_complete")
        self.assertNotIn(late, {copy["copy"] for copy in details["backups"]})

    def test_pre_restore_archive_excludes_new_unit_but_legacy_covering_cut_counts(self):
        cut, = self.sql("SELECT last_position FROM upms_meta.tenant WHERE tenant_id=%s", (self.tenant,))[0]
        self.record_copy(cut)
        rid = new_id()
        self.inst.committer.internal(lambda txn: txn.insert("restore_record", {
            "restore_id": rid, "fault_class": "corruption", "proof": "proven", "log_position_applied": 0,
        }))
        self.addCleanup(self.sql, "DELETE FROM canonical.restore_record WHERE restore_id=%s", (rid,))
        unit = self.direct("New unit after restore")
        identity = self.drop([unit])["deletion_id"]
        self.finish_purge(identity, states=("managed_complete",))
        self.held(identity, unit, set())
        created, = self.sql("SELECT commit_position FROM canonical.record WHERE revision_id=%s", (unit,))[0]
        legacy = self.record_copy(created)["backup_id"]
        self.held(identity, unit, {legacy})

    def test_the_wrapper_in_an_archive_of_the_history_before_a_restore_is_unknown(self):
        """F-B61-14: positions of two histories cannot be compared, for a derived key as for the key of a unit."""
        scope = self.ids["scope"]
        key, version, _, old = self.inst.committer.internal(lambda txn: index_jobs.ensure_scope_index_key(txn, scope))
        (position,), = self.sql("SELECT last_position FROM upms_meta.tenant WHERE tenant_id=%s", (self.tenant,))
        copy = self.record_copy(position + 200)["backup_id"]

        def wrapper(copy):
            with reads.read_snapshot(self.core_dsn) as conn:
                return {c["backup_id"]: c["wrapper"] for c in keys.inventory_copies(conn, self.tenant, key, version)
                        if c["kind"] == "archive"}[copy]

        self.assertEqual(wrapper(copy), old)                       # the control: one history
        restored = new_id()
        self.inst.committer.internal(lambda txn: txn.insert("restore_record", {
            "restore_id": restored, "fault_class": "corruption", "proof": "proven", "log_position_applied": 0}))
        self.addCleanup(self.sql, "DELETE FROM canonical.restore_record WHERE restore_id=%s", (restored,))
        new = keys.rotate_scope_key(self.inst.committer, scope)["live"]
        self.assertIsNone(wrapper(copy))
        (position,), = self.sql("SELECT last_position FROM upms_meta.tenant WHERE tenant_id=%s", (self.tenant,))
        self.assertEqual(wrapper(self.record_copy(position, history=restored)["backup_id"]), new)

    def test_scope_key_stays_for_an_archive_of_the_history_before_a_restore(self):
        scope = self.ids["scope"]
        (ref,), = self.sql("SELECT scope_key_ref FROM canonical.scope WHERE scope_id=%s", (scope,))
        (position,), = self.sql("SELECT last_position FROM upms_meta.tenant WHERE tenant_id=%s", (self.tenant,))
        later = self.record_copy(position + 200)["backup_id"]       # its positions say nothing after the restore
        restored = new_id()
        self.inst.committer.internal(lambda txn: txn.insert("restore_record", {
            "restore_id": restored, "fault_class": "corruption", "proof": "proven", "log_position_applied": 0}))
        self.addCleanup(self.sql, "DELETE FROM canonical.restore_record WHERE restore_id=%s", (restored,))
        keys.rotate_scope_key(self.inst.committer, scope)
        kept = keys.destroy_scope_key(self.inst.committer, ref)
        self.assertEqual((kept["state"], kept.get("archive_copies")), ("retired", [later]))
        self.assertTrue(self.inst.committer.kms.has_scope_key(ref))
        self.sql("UPDATE canonical.backup_inventory SET may_exist=false WHERE backup_id=%s", (later,))
        self.assertEqual(keys.destroy_scope_key(self.inst.committer, ref)["state"], "destroyed")

    def test_late_archives_do_not_repeat_unit_windows(self):
        unit = self.direct("P53R archive query count")
        created, = self.sql("SELECT commit_position FROM canonical.record WHERE revision_id=%s", (unit,))[0]
        older = self.record_copy(created)
        identity = self.drop([unit])["deletion_id"]
        self.finish_purge(identity, states=("purged_live",))
        self.inst.archives.writer()._transition(older, "failed", may_exist=False, claimed=[])
        self.finish_purge(identity, states=("managed_complete",))
        self.inst.purge._retire()
        self.assertEqual(self.key_row(unit)[2], "destroyed")
        cut, = self.sql("SELECT purged_position FROM canonical.deletion WHERE deletion_id=%s", (identity,))[0]
        self.record_copy(cut)

        def calls():
            with psycopg.connect(self.super_dsn) as conn:
                conn.execute("SET LOCAL track_functions = 'all'")
                row = deletion._row(conn, self.tenant, identity)
                self.assertEqual(keys._retirement_batch(conn, self.tenant, ("", 0)), [])
                deletion._status(conn, self.tenant, authz.Caller(self.ids["owner"]), row)
                return dict(conn.execute("SELECT funcname, calls FROM pg_stat_xact_user_functions"
                                         " WHERE schemaname='upms_meta'"))

        one = calls()
        for _ in range(9):
            self.record_copy(cut)
        ten = calls()
        self.assertEqual(one["archive_history"], 2)
        self.assertEqual(ten["archive_history"], one["archive_history"])
        self.assertEqual(ten["archive_unit_window"], one["archive_unit_window"])
        self.assertLessEqual(ten["archive_covers"] - one["archive_covers"], 9)

    def test_helper_leftover_keeps_the_original_target_hold(self):
        unit = self.direct("P53 helper left a partial header")
        cut, = self.sql("SELECT commit_position FROM canonical.record WHERE revision_id=%s", (unit,))[0]
        target = self.local()
        area = Path(target["locator"]["path"])
        source = area.parent / new_id()
        self.addCleanup(source.unlink)
        built = stub_archive(source, self.tenant, cut)
        destination = backup.LocalTarget(target["target_id"], str(area))

        def partial_put(src, name):
            (area / name).write_bytes(archive.MAGIC[:1])
            raise OSError("helper stopped mid-header")

        destination.put = partial_put
        writer = self.inst.archives.writer()
        attempt = writer.publish(built, {**target, "retention": "unknown"}, destination)
        self.addCleanup(self.sql, "DELETE FROM canonical.backup_inventory WHERE backup_id=%s", (attempt.backup_id,))
        self.assertEqual(destination.names(), [built.name + ".partial"])
        identity = self.drop([unit])["deletion_id"]
        self.finish_purge(identity, states=("purged_live",))
        self.inst.purge._retire()
        self.held(identity, unit, {attempt.backup_id})
        self.assertEqual(self.key_row(unit)[2], "destroy_pending")


class HistoryPropagation(test_deletion.DeletionFixture):
    local = test_archive_ops.ArchiveDeletion.local
    configure = test_archive_ops.ArchiveDeletion.configure
    clear_backup_targets = test_archive_ops.ArchiveDeletion.clear_backup_targets
    key_row = Custody.key_row
    observed = Custody.observed
    held = Custody.held

    def test_build_preserves_history_through_staging_and_publication(self):
        unit = self.direct("Older finished unit before restore")
        self.direct("Surviving unit for archive build")
        identity = self.drop([unit])["deletion_id"]
        self.finish_purge(identity, states=("managed_complete",))
        rid = new_id()
        self.inst.committer.internal(lambda txn: txn.insert("restore_record", {
            "restore_id": rid, "fault_class": "corruption", "proof": "proven", "log_position_applied": 0,
        }))
        self.addCleanup(self.sql, "DELETE FROM canonical.restore_record WHERE restore_id=%s", (rid,))
        target = self.local("dated")
        target["keep_latest"] = 2
        self.configure([target])
        writer = self.inst.archives.writer()
        staged = []

        def observe(label):
            if label == "archive.after_partial":
                staged.extend(self.sql("SELECT cut_history FROM upms_meta.archive_staging WHERE tenant_id=%s",
                                       (self.tenant,)))

        writer.hook = observe
        original, built = archive.build, []

        def remember(**args):
            result = original(**args)
            built.append(result)
            return result

        with mock.patch.object(archive, "build", side_effect=remember):
            outcome, = writer.run()
        self.addCleanup(self.sql, "DELETE FROM canonical.backup_inventory WHERE backup_id=%s", (outcome.backup_id,))
        self.assertEqual(outcome.state, "current")
        self.assertEqual([item.cut_history for item in built], [rid])
        self.assertEqual(staged, [(rid,)])
        self.assertEqual(self.sql("SELECT cut_history FROM canonical.backup_inventory WHERE backup_id=%s",
                                  (outcome.backup_id,)), [(rid,)])
        self.assertEqual(self.held(identity, unit, set())[0]["state"], "managed_complete")


def stub_archive(path, instance, cut):
    now, aid = backup._now(), archive.new_archive_id()
    data = archive.MAGIC + json.dumps({"format": archive.FORMAT, "archive_id": aid}).encode() + b"\n"
    path.write_bytes(data + b"sealed fixture body" * 256)
    return archive.Built(str(path), aid, archive.archive_name(instance, now, aid), cut, now, now,
                         {"closure": "closed"}, path.stat().st_size, hashlib.sha256(path.read_bytes()).hexdigest(), {})


class RemoteCollision(test_backup.BackupCase):
    def test_remote_collision_occurs_before_the_transfer_command(self):
        target = self.local_target()
        built = stub_archive(Path(self.tmp) / "fixture-taken", self.instance, 1)
        remote = object.__new__(backup.RcloneTarget)
        remote.target_id, remote.can_move = target["target_id"], True
        remote.names = mock.Mock(side_effect=[[], [built.name + ".partial"]])
        remote._rc = mock.Mock()
        result = self.writer().publish(built, target, remote)
        remote._rc.assert_not_called()
        self.assertEqual((result.state, result.failure), ("failed", "name_exists"))
        self.assertEqual(self.sql("SELECT may_exist, may_have_written FROM canonical.backup_inventory"
                                  " WHERE backup_id=%s", (result.backup_id,)), [(False, False)])


class SendBoundary(test_backup.BackupCase):
    def test_no_target_bytes_until_both_decisions_are_durable(self):
        target = self.local_target()
        built = stub_archive(Path(self.tmp) / "fixture-send", self.instance, 1)
        writer = self.writer()
        destination = backup.LocalTarget(target["target_id"], target["locator"]["path"])
        offsite = recovery_log.FileLogCopy(str(Path(self.tmp) / "offsite.log"))
        for pos, frame in enumerate(self.log.local.frames(), 1):
            offsite.append(pos, frame)
        log = recovery_log.RecoveryLog(test_backup.LOG_KEY, self.log.local, offsite)
        writer.ops.log = log
        self.addCleanup(setattr, writer.ops, "log", self.log)

        def stop_after_append(label):
            if label == "log.after_local_append":
                raise OSError("operation appended")

        def stop_before_decision(label):
            if label == "commit.before_decision":
                raise OSError("canonical commit without decision")

        class StopSend(OSError):
            pass

        def stop_remote(pos, framed):
            if recovery_log.parse(test_backup.LOG_KEY, framed).body["kind"] == "commit":
                raise StopSend("local decision without off-site decision")
            append(pos, framed)

        append = offsite.append
        cases = [
            (mock.patch.object(log, "hook", stop_after_append), False, False),
            (mock.patch.object(writer.ops, "hook", stop_before_decision), True, False),
            (mock.patch.object(offsite, "append", stop_remote), True, True),
        ]
        for patch, committed, local_decision in cases:
            with self.subTest(committed=committed, local_decision=local_decision):
                candidate = replace(built, archive_id=archive.new_archive_id())
                candidate = replace(candidate, name=archive.archive_name(self.instance, built.created_at,
                                                                         candidate.archive_id))
                with patch, self.assertRaises(backup.InventoryFault) as failure:
                    writer.publish(candidate, target, destination)
                self.assertIs(type(failure.exception.__cause__), StopSend if local_decision else OSError)
                self.assertEqual(destination.names(), [])
                operation = next(e for e in log.entries()
                                 if e.body.get("replayable_state", {}).get("archive_id") == candidate.archive_id)
                self.assertEqual(bool(self.sql("SELECT 1 FROM canonical.backup_inventory WHERE archive_id=%s",
                                               (candidate.archive_id,))), committed)
                self.assertEqual(operation.position in log.resolved(), local_decision)
                self.assertFalse(any(recovery_log.parse(test_backup.LOG_KEY, f).body.get("decides") == operation.position
                                     for f in offsite.frames()))
                writer.ops.resolve_unresolved()
                log.flush_pending()


class PriorRegistry(base.DbCase):
    migrate_on_setup = False

    def test_legacy_failed_row_has_no_proof_of_a_byte_free_send(self):
        step = next(m for m in migrate.MIGRATIONS if m.name == "archive_custody")
        migrate.migrate(self.super_dsn, tuple(m for m in migrate.MIGRATIONS if m.version < step.version))
        tenant, copy = new_id(), new_id()
        self.sql("INSERT INTO upms_meta.tenant (tenant_id) VALUES (%s)", (tenant,))
        self.sql(
            "INSERT INTO canonical.backup_inventory (backup_id,tenant_id,commit_position,committed_at,"
            " kind,covered_positions,location,archive_id,target,name,state,closure,state_at,cut_at,"
            " may_exist,claimed_names,off_machine) VALUES (%s,%s,2,now(),'archive','[1,2)',%s,%s,%s,%s,"
            " 'failed','{\"closure\": \"closed\"}',now(),now(),false,'[]',false)",
            (copy, tenant, "fixture", new_id(), new_id(), "older failed copy"))
        registry = {v: (digest, state, cursor, name) for v, digest, state, cursor, name in self.sql(
            "SELECT version,digest,state,cursor,name FROM upms_migration.record")}
        self.assertEqual(migrate.admission(registry, "restore"), migrate.MIGRATE)
        self.assertEqual(migrate.admission(registry, "upgrade"), migrate.MIGRATE)
        pending = [m.version for m in migrate.MIGRATIONS if m.version >= step.version]
        self.assertEqual(migrate.migrate(self.super_dsn).applied, pending)
        self.assertEqual(self.sql("SELECT may_exist, may_have_written, cut_history FROM canonical.backup_inventory"
                                  " WHERE backup_id=%s", (copy,)), [(False, True, None)])
