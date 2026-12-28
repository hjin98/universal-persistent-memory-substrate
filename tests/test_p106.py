"""D-249 point 9, T177 and W-123."""
from contextlib import contextmanager
from datetime import timedelta
import json
import os
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event, Thread
from time import monotonic
import unittest
from unittest.mock import PropertyMock, patch

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.types.range import Range

from upms import (archive, backup, backup_work, capture, credentials, crypto, daemon, deletion, gateb_entry, mirror,
                  mount_io, opening, purge, replica, replica_backup, restore, secondary_custody)
from upms.db import migrate, schema_record
from upms.errors import UpmsError
from upms.ids import new_id
from upms.objectstore import ObjectStore
from upms.recovery_log import CopyUnavailable
from . import test_replica as fixture
from .base import DbCase, cluster
from .pgcluster import Cluster


@unittest.skipUnless(fixture.UNIX, "W-123 replaces targets using the independent log-copy Unix socket")
class FormerSecondary(fixture.ReplicaDeletionFixture):
    def copy(self, deletion_id, role, target):
        copies = self.status(deletion_id)["backups"]
        return next((c for c in copies if c["target"] == role and c.get("target_id") == target), None)

    def revision(self):
        return self.capture()["result"]["result"]["revision_id"]

    def new_mirror(self):
        store = ObjectStore(str(Path(self.root) / ("m-" + new_id()[:6])))
        self.addCleanup(store.close)
        return store

    def rebind_mirror(self, store, disable=False):
        if disable:
            self.assertIn("result", self.set_replica(False))
        self.mirror = store
        self.start_instance()
        if disable:
            self.enable()
        self.inst.retry_replica()

    def attest(self, identity, copy, request=None):
        return self.call("deletion_attest", request_id=request or new_id(), kind="attest_copy",
                         deletion_id=identity, copy=copy, credential=self.secrets["owner"], reason="fixture destruction")

    def test_W123_rebinding_mirror_preserves_waiting_and_later_deletions(self):
        self.enable()
        for disable in (False, True):
            with self.subTest(disable=disable):
                old = self.mirror
                target = self.inst.replica.targets()["mirror"]
                waiting, later = self.revision(), self.revision()
                identity = self.delete(waiting)
                self.purge_to(identity, "purging")
                if disable:
                    self.assertIn("result", self.set_replica(False))
                    detached = Path(old.root).with_name("detached")
                    Path(old.root).rename(detached)
                    self.rebind_mirror(ObjectStore(old.root))
                    self.addCleanup(self.mirror.close)
                    self.enable()
                    self.inst.retry_replica()
                    old = ObjectStore(str(detached))
                    self.addCleanup(old.close)
                else:
                    self.rebind_mirror(self.new_mirror())
                self.start_instance()                    # retain the previous binding across a second open
                ids = [identity, self.delete(later)]
                for ref, identity in zip((waiting, later), ids):
                    with patch.object(self.inst.purge, "_retire"):
                        self.purge_to(identity, "purged_live")
                    self.assertTrue(old.exists(ref))
                    held = self.copy(identity, "mirror", target)
                    self.assertIsNotNone(held, "W-123 requires the former mirror on the list")
                    self.assertTrue(held["may_exist"], "W-123 rejects purge proof from the replacement mirror")
                    self.assertIsNone(held["exit_basis"])
                    self.assertTrue(self.copy(identity, "mirror_staging", target)["may_exist"])
                    self.assertFalse(self.mirror.has_copy({ref}))
                inventory = self.call("backup_inventory")["result"]
                self.assertIn(target, {t["target_id"] for t in inventory["secondary_targets"] if t["state"] == "former"})
                self.assertNotIn("former_secondary_targets", self.call("status")["result"])
                born_later = self.delete(self.revision())
                self.assertIsNone(self.copy(born_later, "mirror", target), "a later unit is past the mirror's cut")

    def test_W123_scheduled_deletion_two_replacements_return_and_attestation(self):
        self.enable()
        ref = self.revision()
        original = self.mirror
        first = self.inst.replica.targets()["mirror"]
        # With one live record, deleting it is a whole-scope deletion and must be scheduled.
        page = json.loads(self.send("delete_preview", targets=[ref], request_id=new_id())["result"])
        pending = self.confirm_preview(page)
        self.assertEqual(self.status(pending)["state"], "scheduled")
        middle = self.new_mirror()
        self.rebind_mirror(middle)
        second = self.inst.replica.targets()["mirror"]
        self.assertTrue(middle.exists(ref))
        self.rebind_mirror(self.new_mirror())
        # Move only the fixture's execution clock boundary. The schedule and barrier are real logged operations.
        self.sql("UPDATE canonical.deletion SET execute_at = now() - interval '1 second' WHERE deletion_id = %s",
                 (pending,))
        self.purge_to(pending, "purged_live")
        held = self.copy(pending, "mirror", second)
        self.assertTrue(held["may_exist"])
        absent = self.attest(pending, new_id())
        self.assertIn("not_found_or_unauthorized", json.dumps(absent))
        self.rebind_mirror(original)
        self.assertFalse(original.has_copy({ref}))
        self.assertEqual(self.copy(pending, "mirror", first)["exit_basis"], "verified_removal")
        self.assertTrue(self.copy(pending, "mirror", second)["may_exist"])
        self.assertTrue(middle.exists(ref))
        for role in ("mirror", "mirror_staging"):
            item = self.copy(pending, role, second)
            request = new_id()
            self.assertIn("result", self.attest(pending, item["copy"], request))
            self.assertIn("result", self.attest(pending, item["copy"], request))
            self.assertIn("result", self.attest(pending, item["copy"]))
            self.assertEqual(self.copy(pending, role, second)["exit_basis"], "attested")
            entries, = self.sql("SELECT attestations FROM canonical.deletion WHERE deletion_id = %s", (pending,))[0]
            self.assertEqual(sum(a.get("copy") == item["copy"] for a in entries), 1)
        self.purge_to(pending, "managed_complete")

    def test_W123_a_replacement_staged_before_rebind_and_committed_later(self):
        self.enable()
        old = self.mirror
        target = self.inst.replica.targets()["mirror"]
        ref = self.revision()
        with (patch.object(opening, "LIMIT", 0),
              patch.object(self.inst.logged, "_resolve", side_effect=UpmsError("replica_unavailable"))):
            self.call("redact", event_revision=ref, remove_spans=[{"byte_start": 0, "byte_end": 9}], request_id=new_id())
        pos, = self.inst.logged.log.unresolved_positions()
        replacement = self.inst.logged.log.entry(pos).body["replayable_state"]["replacement"]
        self.assertTrue(old.has_staged({replacement}))
        self.rebind_mirror(self.new_mirror())
        identity = self.delete(replacement)
        with patch.object(self.inst.purge, "_retire"):
            self.purge_to(identity, "purged_live")
        self.assertTrue(old.has_staged({replacement}))
        held = self.copy(identity, "mirror_staging", target)
        self.assertIsNotNone(held, "W-123 includes a former stage from before the unit's canonical commit")
        self.assertTrue(held["may_exist"])

    def new_standby(self):
        cluster = Cluster()
        self.addCleanup(cluster.stop)
        dsn = make_conninfo(self.primary.conninfo(user="upms_backup"), application_name=replica.STANDBY_NAME)
        cluster._run("pg_basebackup", "-D", cluster.data, "-d", dsn, "--wal-method=stream",
                     "--checkpoint=fast", "--write-recovery-conf", "--no-password")
        cluster.resume()
        return cluster

    def test_W123_replacing_a_physical_standby_preserves_its_own_hold(self):
        self.enable()
        former = self.secondary
        self.addCleanup(self.resume_standby)
        for disable in (False, True):
            with self.subTest(disable=disable):
                first, second = self.revision(), self.revision()
                before = self.delete(first)
                if disable:
                    self.assertIn("result", self.set_replica(False))
                target = self.inst.replica.targets()["standby"]
                self.wait_standby()
                replacement = self.new_standby()
                former.halt()
                self.secondary_dsn = replacement.conninfo(self.dbname, "upms_core")
                self.start_instance()
                if disable:
                    self.enable()
                former = replacement
                after = self.revision()
                for identity in (before, self.delete(second), self.delete(after)):
                    with patch.object(self.inst.purge, "_retire"):
                        self.purge_to(identity, "purged_live")
                    copy = self.copy(identity, "standby", target)
                    self.assertIsNotNone(copy, "W-123 requires the former standby on the list")
                    self.assertIsNone(copy["exit_basis"], "W-123 rejects proof from the new standby")
                    self.assertTrue(copy["may_exist"])
                    self.assertEqual((copy["coverage"], copy["through"]), ("unknown", None),
                                     "W-123 gives a former standby no unproved cutoff")

    def test_W123_crash_after_enable_keeps_the_binding_without_an_enable_field(self):
        request = self.backup_args(True)
        self.inst.replica.probe_mirror()
        targets = self.inst.replica.targets()
        query = "SELECT epoch, targets FROM canonical.secondary_binding WHERE tenant_id = %s ORDER BY epoch"

        def lose_reply(point):
            if point == "replica.after_switch_commit":
                self.assertEqual(self.sql(query, (self.tenant,)), [(1, targets)],
                                 "W-123 needs the first binding at the enable commit")
                raise psycopg.OperationalError("fixture lost enable reply")

        with (patch.object(self.inst.replica, "hook", side_effect=lose_reply),
              self.assertRaisesRegex(psycopg.OperationalError, "fixture lost enable reply")):
            self.call("backup_config_set", **request)
        self.start_instance()
        self.assertEqual(self.sql(query, (self.tenant,)), [(1, targets)])
        enable, = [e.body for e in self.inst.logged.log.entries() if e.body["kind"] == "backup_config"]
        self.assertNotIn("secondary_binding", enable)

    def test_W123_unreachable_replacement_survives_a_failed_write_and_retry_loop(self):
        self.enable()
        ref = self.revision()
        original = self.secondary_dsn
        unavailable = self.new_standby()
        unavailable.halt()
        self.secondary_dsn = unavailable.conninfo(self.dbname, "upms_core")
        target = replica.Core(replica.Standby(self.secondary_dsn), None, None).targets()["standby"]

        def bindings():
            return self.sql("SELECT epoch, commit_position, targets->>'standby'"
                            " FROM canonical.secondary_binding WHERE tenant_id = %s ORDER BY epoch", (self.tenant,))

        first = bindings()
        last_position = "SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s"
        before = self.sql(last_position, (self.tenant,))
        record = secondary_custody.record

        def fail_in_database(txn, state):
            record(txn, state)
            txn.conn.execute("SELECT 1 / 0")

        with (patch.object(secondary_custody, "record", side_effect=fail_in_database),
              patch.object(daemon, "reconcile", side_effect=lambda *_a, **_kw: self.fail(
                  "W-123 cannot start reconciliation after a failed binding transaction")),
              self.assertRaises(psycopg.errors.DivisionByZero)):
            self.start_instance()
        self.assertEqual(bindings(), first, "a failed local transaction must leave no binding")
        self.assertEqual(self.sql(last_position, (self.tenant,)), before)

        class InterruptedStart(Exception):
            pass

        def after_binding(*args, **kwargs):
            self.assertEqual(bindings()[-1][::2], (2, target), "W-123 records before the first off-site call")
            raise InterruptedStart

        with patch.object(daemon, "reconcile", side_effect=after_binding), self.assertRaises(InterruptedStart):
            self.start_instance()
        interrupted = bindings()
        self.start_instance()
        with self.assertRaisesRegex(UpmsError, "replica_unavailable"):
            self.wait_standby()
        before = self.sql(last_position, (self.tenant,))
        with patch.object(self.inst.logged.log, "flush_pending", side_effect=CopyUnavailable(copy="local")):
            for _ in range(3):
                with self.assertRaises(CopyUnavailable):
                    self.inst.logged.retry_replica()
                self.assertEqual(bindings(), interrupted, "a retry must reuse the committed epoch and position")
        self.assertEqual(self.sql(last_position, (self.tenant,)), before)
        self.secondary_dsn = original
        self.start_instance()
        hold = self.copy(self.delete(ref), "standby", target)
        self.assertIsNotNone(hold, "W-123 retains a clone that held the unit even though contact failed")
        self.assertTrue(hold["may_exist"])

    def test_W123_purge_defers_when_the_runtime_mirror_is_not_the_recorded_target(self):
        self.enable()
        ref = self.revision()
        identity = self.delete(ref)
        self.purge_to(identity, "purging")
        replacement = self.new_mirror()
        self.inst.replica.mirror = replacement
        self.inst.replica.probe_mirror()
        self.inst.replica.admitted_targets = self.inst.replica.targets()
        staged = replacement.stage(new_id(), ref, b"fixture on a different mirror")
        with psycopg.connect(self.inst.committer.conninfo, autocommit=True) as conn:
            row = deletion.work_row(conn, self.tenant, identity)
        self.assertIsNone(purge._prepare_mirror(self.inst.committer, row, lambda _: None))
        self.assertEqual(replacement.read_staged(staged), b"fixture on a different mirror")

        def step(txn):
            row = deletion.work_row(txn.conn, txn.tenant_id, identity)
            return purge._step(txn, self.inst.index_jobs, self.inst.store, row, lambda _: None)

        result = self.inst.committer.internal(step)
        self.assertIs(result, purge._DEFERRED, "W-123 must defer proof when the store binding disagrees")
        self.assertTrue(self.mirror.exists(ref))
        self.assertTrue(self.inst.store.exists(ref))

    def test_W123_unreachable_mirror_starts_and_lists_unproved_custody(self):
        self.enable()
        former = self.inst.replica.targets()["mirror"]
        identity = self.delete(self.revision())
        keep = self.revision()
        replacement = self.new_mirror()
        self.mirror = replacement
        with patch.object(replacement, "check_available", side_effect=OSError("fixture mirror")):
            try:
                self.start_instance()
            except (UpmsError, OSError) as error:
                self.fail(f"W-123 startup must survive an unreachable mirror: {error}")
            self.assertIn("result", self.call("status"))
            self.assertEqual(self.recall(self.cli, keep), {"id": 1, "error": "release_unavailable"},
                             "D4 §14.3 reports the release refusal after startup replay ends")
            self.assertEqual(self.call("deletion_status", deletion_id=identity),
                             {"id": 1, "error": "release_unavailable"})
            inventory = self.call("backup_inventory")["result"]["secondary_targets"]
            self.assertTrue(any(t["role"] == "mirror" and t["target_id"] is None
                                and t["coverage"] == "unknown" for t in inventory),
                            "W-123 inventory shows the configured mirror as unknown")
            with psycopg.connect(self.core_dsn) as conn:
                row = deletion.work_row(conn, self.tenant, identity)
                copies = deletion.secondary_copies(conn, self.tenant, row)
            self.assertTrue(any(c["target"] == "mirror" and c["target_id"] is None
                                and c["may_exist"] for c in copies),
                            "W-123 deletion retains unproved custody")
            self.assertIn(former, {c.get("target_id") for c in copies})
            unproved, = [c["copy"] for c in copies if c["kind"] == "secondary_pending"]
            self.assertIn("error", self.attest(identity, unproved))
            self.assertEqual(self.sql("SELECT attestations FROM canonical.deletion WHERE deletion_id = %s", (identity,)),
                             [([],)], "nobody can attest a copy at a target that is not known")
            self.assertEqual(self.inst.replica.mirror_failure, "OSError", "the log can say why the mirror stays unknown")
        capture.recover_publishes(self.inst.committer, self.inst.store)
        self.assertFalse(replacement.has_copy({keep}), "W-123 no payload reaches a mirror before its binding")
        self.inst.retry_replica()
        self.assertTrue(replacement.exists(keep))
        self.assertIsNotNone(self.inst.replica.targets()["mirror"])
        self.assertIn("Synthetic durability fixture.", self.recall(self.cli, keep)["result"]["content"])

    def test_W123_a_disable_ends_the_question_of_a_mirror_never_identified(self):
        self.enable()
        waiting, later = self.delete(self.revision()), self.revision()
        with patch.object(self.mirror, "check_available", side_effect=OSError("fixture mirror")):
            self.start_instance()
            with psycopg.connect(self.core_dsn) as conn:
                copies = deletion.secondary_copies(conn, self.tenant, deletion.work_row(conn, self.tenant, waiting))
            self.assertIn("secondary_pending", {c["kind"] for c in copies})
            self.assertIn("result", self.set_replica(False))
            for identity in (waiting, self.delete(later), self.delete(self.revision())):
                self.purge_to(identity, "purged_live")
                left = [c for c in self.status(identity)["backups"] if c["may_exist"]]
                self.assertNotIn("secondary_pending", {c["kind"] for c in left}, "D4 §12.6: no exit from this copy")
                for copy in left:
                    self.assertIn("result", self.attest(identity, copy["copy"]))
                self.purge_to(identity, "managed_complete")

    def test_W123_no_write_uses_a_mirror_other_than_the_recorded_one(self):
        self.enable()
        replacement = self.new_mirror()
        self.inst.replica.mirror = replacement
        self.inst.replica.probe_mirror()
        self.assertTrue(all(self.inst.replica.targets().values()))
        self.assertEqual(self.capture()["error"], "replica_unavailable")
        self.assertEqual([p for p in Path(replacement.root).rglob("*") if p.is_file()], [],
                         "W-123 no payload reaches a mirror before its binding")
        self.inst.retry_replica()
        self.assertTrue(replacement.exists(self.revision()))

    def test_W123_a_stalled_mark_probe_does_not_stall_start_or_inventory(self):
        self.enable()
        self.mirror = self.new_mirror()
        entered, allow = Event(), Event()
        actual = self.mirror.custody_locator

        def stalled():
            entered.set()
            allow.wait(8)
            return actual()

        with patch.object(self.mirror, "custody_locator", side_effect=stalled) as look:
            try:
                began = monotonic()
                self.start_instance()
                inventory = self.call("backup_inventory")["result"]["secondary_targets"]
                self.assertTrue(entered.is_set())
                self.assertLess(monotonic() - began, 6, "W-123 startup and inventory leave the stalled mount alone")
                self.assertEqual(look.call_count, 1)
                self.assertIn("unknown", {item["coverage"] for item in inventory})
            finally:
                allow.set()
            self.inst.retry_replica()

    def test_W123_unopened_repository_is_visible_without_probing_it_on_read(self):
        self.enable()
        identity = self.delete(self.revision())
        self.physical_repository()
        with patch.object(replica_backup.Repository, "target_id", new_callable=PropertyMock,
                          side_effect=AssertionError("a read probed the repository")) as target:
            for operation in ("status", "backup_status"):
                physical = self.call(operation)["result"]["physical_backup"]
                self.assertEqual(physical["coverage"], "unknown")
            targets = self.call("backup_inventory")["result"]["secondary_targets"]
            self.assertTrue(any(c["role"] == "repository" and c["coverage"] == "unknown" for c in targets))
            copies = self.status(identity)["backups"]
            self.assertTrue(any(c["target"] == "repository" and c["may_exist"] for c in copies))
            target.assert_not_called()

    def test_W123_a_waiting_restore_does_not_observe_a_mirror(self):
        self.enable()
        waiting = new_id()
        self.sql("INSERT INTO upms_meta.restore_state (restore_id, tenant_id, state, started_at)"
                 " VALUES (%s, %s, 'loading', now())", (waiting, self.tenant))
        self.addCleanup(self.sql, "DELETE FROM upms_meta.restore_state WHERE restore_id = %s", (waiting,))
        with patch.object(self.mirror, "custody_locator") as locate:
            with self.assertRaisesRegex(UpmsError, "restore_incomplete"):
                self.start_instance()
            locate.assert_not_called()

    def test_W123_restore_history_restarts_the_epoch_for_a_returning_mirror(self):
        self.enable()
        targets = self.inst.replica.targets()
        target = targets["mirror"]
        repo = self.physical_repository()
        repo.root.mkdir()
        self.inst.logged.retry_replica()
        identity = self.delete(self.revision())
        with patch.object(self.inst.purge, "_retire"):
            self.purge_to(identity, "purged_live")
        old, = [s for s in self.status(identity)["surfaces"] if s["surface"] == "standby"]
        self.assertEqual((old["state"], old["target_epoch"]), ("complete", 1))

        # Reproduce the canonical restore boundary without another copy of an archive.
        history = new_id()
        self.sql("INSERT INTO canonical.restore_record (restore_id, tenant_id, commit_position, committed_at,"
                 " fault_class, proof, log_position_applied)"
                 " SELECT %s, tenant_id, last_position, now(), 'corruption', 'proven', 0"
                 " FROM upms_meta.tenant WHERE tenant_id = %s", (history, self.tenant))
        self.inst.logged.retry_replica()
        with psycopg.connect(self.core_dsn) as conn:
            ended, active = secondary_custody.tenures(conn, self.tenant)
        self.assertIn(("mirror", target, 1, None), [(t.role, t.target, t.epoch, t.history) for t in ended],
                      "W-123 keeps the mirror of the previous restore history")
        self.assertEqual((active["mirror"].target, active["mirror"].epoch, active["mirror"].history),
                         (target, 2, history))
        self.assertIn("result", self.set_replica(False))
        returned = self.copy(identity, "standby", targets["standby"])
        self.assertEqual(returned["target_epoch"], 2)
        self.assertIsNone(returned["exit_basis"], "W-123 rejects a proof from the target's earlier tenure")
        self.assertNotIn(repo.target_id, {c.get("target_id") for c in self.status(identity)["backups"]},
                         "an empty repository in use contributes no synthetic copy on restore")

    def test_W123_base_and_wal_names_do_not_transfer_to_the_new_repository(self):
        self.enable()
        ref = self.revision()
        old = self.physical_repository()
        old.root.mkdir()
        self.inst.retry_replica()
        new = self.physical_repository()
        new.root.mkdir()
        at = replica_backup.now()
        wal = "000000010000000000000001.age"
        base = f"{new_id()}/{replica_backup.NAMES[0]}"
        for name, kind in ((wal, "wal_segment"), (base, "base")):
            path = old.root / name
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(b"fixture ciphertext")
            self.inst.committer.internal(lambda txn: old._inventory(
                txn, kind, name, Range(None, None), at, at - timedelta(seconds=1), secondary_target=old.target_id))
        query = "SELECT epoch, targets FROM canonical.secondary_binding WHERE tenant_id = %s ORDER BY epoch"
        before = self.sql(query, (self.tenant,))
        remote = Path(self.root) / "log2"
        remote.mkdir(mode=0o700)
        new_log = fixture.Service(str(remote))
        new_log.start()
        self.addCleanup(new_log.stop)
        client = new_log.client()
        for pos, framed in enumerate(self.inst.logged.log.local.frames(), 1):
            client.append(pos, framed)
        self.inst.replica.log_copy = client
        self.inst.logged.log.configure_offsite(client)
        self.inst.retry_replica()
        self.assertEqual(self.sql(query, (self.tenant,)), before,
                         "changing a content-free log endpoint creates no content-custody tenure")
        new._rotate(self.inst, at)
        inventory = self.call("backup_inventory")["result"]
        self.assertEqual({t["role"] for t in inventory["secondary_targets"] if t["target_id"] is not None},
                         {"standby", "mirror"})
        formerly = [row for row in inventory["replica_copies"] if row.get("target_id") == old.target_id]
        self.assertEqual({row["location"] for row in formerly}, {base, wal})
        self.assertTrue(all(row["target_state"] == "former" and row["exit_basis"] is None for row in formerly))
        self.assertTrue(all((old.root / name).is_file() for name in (base, wal)))
        identity = self.delete(ref)
        self.purge_to(identity, "purged_live")
        copies = self.status(identity)["backups"]
        self.assertEqual({c["kind"] for c in copies if c.get("target_id") == old.target_id}, {"base", "wal_segment"})

    def test_W123_owner_can_attest_the_former_repository_residual_and_history_stays_in_the_log(self):
        self.enable()
        old_mirror = self.inst.replica.targets()["mirror"]
        old = self.physical_repository()
        old.root.mkdir()
        (old.root / "unknown-item").touch()
        old._catalog_secondary(self.inst.committer)
        new = self.physical_repository()
        new.root.mkdir()
        (new.root / "unknown-item").touch()
        new._catalog_secondary(self.inst.committer)
        identity = self.delete(self.revision())
        self.purge_to(identity, "purged_live")
        held = {c["target_id"]: c for c in self.status(identity)["backups"] if c["kind"] == "physical_residual"}
        # Observe a replacement without emitting any logged operation before the attestation.
        self.inst.replica.mirror = self.new_mirror()
        self.inst.logged.retry_replica()
        result = json.loads(self.attest(identity, held[old.target_id]["copy"])["result"]["envelope"])
        self.assertIsNone(result["error"], "W-123 leaves the former repository residual attestable")
        entries, = self.sql("SELECT attestations FROM canonical.deletion WHERE deletion_id = %s", (identity,))[0]
        self.assertNotIn("secondary_history", entries[0], "W-123 replay metadata must stay out of attestations")
        attestation, = [e.body for e in self.inst.logged.log.entries() if e.body["kind"] == "attestation"]
        self.assertIn("secondary_history", attestation["replayable_state"])
        current = json.loads(self.attest(identity, held[new.target_id]["copy"])["result"]["envelope"])
        self.assertEqual(current["error"], {"error": "forbidden", "reason": "managed_copy"})
        copies = {c["target_id"]: c for c in self.status(identity)["backups"] if c["kind"] == "physical_residual"}
        self.assertEqual(copies[old.target_id]["exit_basis"], "attested")
        self.assertTrue(copies[new.target_id]["may_exist"])
        self.assertEqual(self.copy(identity, "mirror", old_mirror)["exit_basis"], "verified_removal")


@unittest.skipUnless(fixture.UNIX, "W-123 physical custody needs an independent log-copy Unix socket")
class PendingPhysicalCut(fixture.ReplicaDeletionFixture):
    archive_wal = True

    def test_W123_pending_physical_cut_does_not_move_to_another_repository(self):
        self.enable()
        old = self.physical_repository()
        old.root.mkdir()
        with patch.object(old, "_finish"):
            old.tick(self.inst)
        pending = Path(self.cfg.data_dir) / "replica-backup" / "pending"
        index = json.loads((pending / "index.json").read_bytes())
        prefix = index["id"]
        new = self.physical_repository()
        new.root.mkdir()
        # Defer the unrelated new cut so the fate of this cut is visible.
        with patch.object(new, "_build"), patch.object(new, "_finish"):
            new.tick(self.inst)
        self.assertFalse(pending.exists(), "W-123 abandons a pending cut reserved to a former repository")
        self.assertFalse((new.root / prefix).exists())
        rows = self.sql("SELECT secondary_target, state FROM canonical.backup_inventory"
                        " WHERE split_part(location, '/', 1) = %s", (prefix,))
        self.assertEqual(rows, [(old.target_id, "staged")] * len(replica_backup.NAMES))


@unittest.skipUnless(fixture.UNIX, "W-123 restore needs an independent log-copy Unix socket")
class RestoreFormerSecondary(fixture.ReplicaDeletionFixture):
    def test_W123_restore_each_side_of_the_replacement_and_replay(self):
        target = Path(self.root) / "archive"
        target.mkdir()
        settings = [{"target_id": new_id(), "class": "local", "policy": "single",
                     "locator": {"path": str(target)}}]
        offer = backup.offer_kit(self.kms, self.tenant)
        self.cli._kit_public = (offer.kit.recovery_recipient, offer.kit.signing_public_key, offer.code)
        self.enable(targets=settings, confirmation=offer.code)
        old = self.mirror
        former = self.inst.replica.targets()["mirror"]
        ref = self.capture()["result"]["result"]["revision_id"]
        archives = []
        for cut in ("before", "after"):
            if cut == "after":
                self.mirror = ObjectStore(str(Path(self.root) / "m2"))
                self.addCleanup(self.mirror.close)
                self.start_instance()
            outcome, = self.call("backup_run")["result"]["outcomes"]
            self.assertEqual(outcome["state"], "current")
            dest = Path(self.root) / f"{cut}.upmsarc"
            shutil.copyfile(target / outcome["name"], dest)
            archives.append((cut, dest))
        replacement = self.inst.replica.targets()["mirror"]
        identity = self.delete(ref)
        self.purge_to(identity, "purged_live")
        self.assertTrue(old.exists(ref))
        raw = self.inst.logged.log.local.raw()
        frames = self.inst.logged.log.local.frames()
        surviving = Path(self.root) / "surviving.log"
        surviving.write_bytes(raw)

        for cut, path in archives:
            with self.subTest(cut=cut):
                stage = Path(self.root) / cut
                stage.mkdir(mode=0o700)
                log = fixture.Service(str(stage))
                log.start()
                self.addCleanup(log.stop)
                for pos, framed in enumerate(frames, 1):
                    log.client().append(pos, framed)
                db = self.primary.create_database("r_" + new_id()[:8])
                admin = self.primary.conninfo(db)
                core = self.primary.conninfo(db, "upms_core")
                data = str(stage / "data")
                places = credentials.CredentialPlaces(str(stage / "owner"), str(stage / "services"))
                verified = archive.validate(str(path), offer.kit, str(stage / "verified"), pg_bin=self.cfg.pg_bin)
                out = restore.begin(verified, admin_conninfo=admin, core_conninfo=core, data_dir=data,
                                    pg_bin=self.cfg.pg_bin, confirm=lambda _: True, credentials=places,
                                    surviving=str(surviving), replica_log_socket=log.endpoint)
                auth = credentials.Authenticator(core, crypto.LocalKeyStore(restore.Places(data).keys))
                auth.start(places)
                restore.acknowledge_unproven(
                    out["restore_id"], core_conninfo=core, data_dir=data, confirm_warning=lambda _: True,
                    auth=auth, owner_credential=credentials.read_credential(places.path("owner")))
                with psycopg.connect(core, autocommit=True) as conn:
                    row = deletion._row(conn, self.tenant, identity)
                    values = {(c["target"], c.get("target_id")): c
                              for c in deletion.secondary_copies(conn, self.tenant, row)}
                key = "mirror", former
                self.assertIn(key, values, "W-123: the archive and its replay must retain the former mirror")
                self.assertTrue(values[key]["may_exist"])
                self.assertIn(("mirror", replacement), values, "W-123: the restore must know the intervening target")


class UpgradeSecondary(DbCase):
    def test_49_to_50_preserves_inventory_without_inventing_a_binding(self):
        db = cluster().create_database("p106_" + new_id()[:8])
        dsn = cluster().conninfo(db)
        self.addCleanup(self.sql, f'DROP DATABASE IF EXISTS "{db}" WITH (FORCE)', dsn=self.super_dsn)
        migrate.migrate(dsn, tuple(m for m in migrate.MIGRATIONS if m.version < 50))
        self.sql("INSERT INTO upms_meta.tenant (tenant_id) VALUES ('p106')", dsn=dsn)
        self.sql("INSERT INTO canonical.backup_inventory (backup_id, tenant_id, commit_position, committed_at, kind,"
                 " covered_positions, location, target) VALUES ('old', 'p106', 1, now(), 'base', '[0,2)',"
                 " 'former-base', 'secondary')", dsn=dsn)
        report = migrate.migrate(dsn)
        self.assertEqual(report.applied, list(range(50, migrate.CODE_VERSION + 1)))
        self.assertEqual(self.sql("SELECT location, secondary_target FROM canonical.backup_inventory", dsn=dsn),
                         [("former-base", None)])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.secondary_binding", dsn=dsn), [(0,)])
        self.assertEqual(restore._source_stage_registry()[-1].version, 44)
        with psycopg.connect(dsn) as conn:
            migrate.require_current(conn)
            self.assertEqual(schema_record.describe(conn), schema_record.recorded(conn))


@unittest.skipUnless(fixture.UNIX, "P111 needs an independent log-copy Unix socket")
class StalledSecondary(fixture.ReplicaDeletionFixture):
    @contextmanager
    def stall(self, owner, operation, *, select=lambda *args, **kwargs: True):
        entered, resume, returned = Event(), Event(), Event()
        original = getattr(owner, operation)

        def call(*args, **kwargs):
            if not select(*args, **kwargs):
                return original(*args, **kwargs)
            entered.set()
            resume.wait(7)
            try:
                return original(*args, **kwargs)
            finally:
                returned.set()

        with patch.object(owner, operation, side_effect=call) as blocked, \
                patch.object(mount_io, "STEP_WAIT", 1.25):
            try:
                yield entered, resume, blocked
            finally:
                resume.set()
                if entered.is_set():
                    self.assertTrue(returned.wait(3))

    def test_P111_startup_path_check_shares_the_mirror_worker_and_defers_admission(self):
        with self.stall(gateb_entry, "require_off_scratch") as (entered, _, checks):
            start = monotonic()
            lane = daemon._secondary_path(self.mirror.root)
            core = replica.Core(None, None, None, mirror_path=self.mirror.root, mirror_io=lane)
            core.probe_mirror(short=True)
            self.assertTrue(entered.is_set())
            self.assertIsNone(core.mirror)
            self.assertEqual(checks.call_count, 1, "a retry shares the running allocation check")
            self.assertLess(monotonic() - start, 4, "allocation observation cannot hang startup")
        end = monotonic() + 3
        while core.mirror is None:
            self.assertLess(monotonic(), end)
            core.probe_mirror()
        core.close_owned_mirror()

    def test_P111_commit_and_release_refuse_and_disable_works_during_a_stall(self):
        self.enable()
        keep = self.capture()["result"]["result"]["revision_id"]
        with self.stall(self.mirror, "check_available") as (entered, _, check):
            start = monotonic()
            self.assertEqual(self.capture().get("error"), "replica_unavailable")
            self.assertLess(monotonic() - start, 4, "commit does not wait for the kernel call")
            self.assertTrue(entered.is_set())
            self.assertEqual(self.recall(self.cli, keep).get("error"), "release_unavailable")
            self.assertIn("result", self.call("backup_inventory"))
            self.assertIn("result", self.set_replica(False), "D4 §14.5 lets the owner disable during a stall")
            self.assertLess(monotonic() - start, 4, "the kernel call cannot retain the commit lock")
            self.assertEqual(check.call_count, 1, "later requests do not start another worker")
        self.assertIn("result", self.capture())
        self.enable()
        self.inst.retry_replica()
        self.assertIn("result", self.capture())

    def test_P111_capture_cannot_acknowledge_a_stalled_mirror_stage(self):
        self.enable()
        before = self.sql("SELECT count(*) FROM canonical.event")
        with self.stall(self.mirror, "stage") as (entered, _, _):
            start = monotonic()
            reply = self.capture()
            self.assertEqual(reply.get("error"), "replica_unavailable", "no acknowledgement without the stage")
            self.assertTrue(entered.is_set())
            self.assertLess(monotonic() - start, 4)
            self.assertEqual(self.sql("SELECT count(*) FROM canonical.event"), before)

    def test_P111_a_late_mirror_install_is_undone_before_readmission(self):
        self.enable()
        # Match the mirror shard by its directory binding. The primary publishes in another store.
        def on_mirror(*args, **kwargs):
            fd = kwargs.get("dst_dir_fd")
            return fd is not None and self.mirror.objects in os.readlink(f"/proc/self/fd/{fd}")

        with self.stall(os, "link", select=on_mirror) as (entered, _, _):
            start = monotonic()
            reply = self.capture()
            self.assertTrue(entered.is_set())
            self.assertEqual(reply.get("error"), "replica_unavailable", "a late install is unacknowledged")
            self.assertLess(monotonic() - start, 4)
            unit, = self.sql("SELECT revision_id FROM canonical.event")[0]
            self.assertIn("result", self.set_replica(False))
            identity = self.delete(unit)
            self.purge_to(identity, "purged_live")
            self.assertFalse(self.mirror.exists(unit))
        self.assert_mirror_idle()
        self.assertFalse(self.mirror.exists(unit), "a late link cannot restore a purged unit")

    def test_P111_mirror_preparation_leaves_the_commit_lock_free(self):
        self.enable()
        unit = self.capture()["result"]["result"]["revision_id"]
        ref, = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id = %s", (unit,))[0]
        self.mirror.remove(unit)
        _, digest, _ = capture.parse_payload_ref(ref)
        binding = mirror.generation(self.inst.committer)
        failures = []

        def repair():
            try:
                mirror.copy(self.inst.store, self.mirror, unit, digest,
                            admit=capture.still_wanted(self.inst.committer, ref, binding))
            except Exception as error:
                failures.append(error)

        def temporary(fd):
            path = os.readlink(f"/proc/self/fd/{fd}")
            return path.startswith(self.mirror.objects) and Path(path).name.startswith(".tmp.")

        with self.stall(os, "fsync", select=temporary) as (entered, resume, _):
            worker = Thread(target=repair, daemon=True)
            worker.start()
            self.assertTrue(entered.wait(3))
            with self.inst.committer._commit_lock:
                self.assertFalse(self.inst.replica.mirror_io._work.cancelled.is_set(),
                                 "the commit lock is available during the prepared file's sync")
            resume.set()
            worker.join(3)
            self.assertFalse(worker.is_alive())
            self.assertFalse(failures)

    def test_P111_commit_checks_while_the_data_worker_waits_for_admission(self):
        self.enable()
        unit = self.capture()["result"]["result"]["revision_id"]
        ref, = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id = %s", (unit,))[0]
        self.mirror.remove(unit)
        _, digest, _ = capture.parse_payload_ref(ref)
        committer = self.inst.committer
        binding = mirror.generation(committer)
        failures = []

        def repair():
            try:
                mirror.copy(self.inst.store, self.mirror, unit, digest,
                            admit=capture.still_wanted(committer, ref, binding))
            except Exception as error:
                failures.append(error)

        lane = self.inst.replica.mirror_io
        with committer._commit_lock:
            worker = Thread(target=repair, daemon=True)
            worker.start()
            until = monotonic() + 3
            while lane._work is None or lane._work.guard is None:
                self.assertLess(monotonic(), until, "the publication never reached its naming guard")
                Event().wait(0.01)
            try:
                committer.internal(lambda txn: None)
            except UpmsError as error:
                self.fail(f"a parked publication cannot make a healthy commit unavailable: {error}")
        worker.join(3)
        self.assertFalse(worker.is_alive())
        self.assertFalse(failures)
        self.assertTrue(self.mirror.exists(unit))

    def assert_mirror_idle(self):
        end = monotonic() + 3
        lane = self.inst.replica.mirror_io
        while True:
            try:
                lane.call(self.mirror.check_available)
                return
            except mount_io.Unavailable:
                self.assertLess(monotonic(), end, "the mirror did not recover")
                Event().wait(0.02)

    def test_P111_payload_recovery_and_retry_do_not_wait_for_a_stalled_lookup(self):
        self.enable()
        keep = self.capture()["result"]["result"]["revision_id"]
        with self.stall(self.mirror, "make_durable") as (entered, _, _):
            start = monotonic()
            self.inst.retry_replica()
            self.assertTrue(entered.is_set())
            seen = self.inst._mirror_history[-1][1]
            self.assertFalse(seen and seen[-1])
            self.assertLess(monotonic() - start, 4, "mirror verification cannot delay the retry indefinitely")
        self.assert_mirror_idle()
        self.inst.retry_replica()
        self.assertTrue(self.inst._mirror_history[-1][1][-1])
        self.assertTrue(self.mirror.exists(keep))

    def test_P111_expiry_releases_the_commit_lock_on_a_stalled_mirror_scan(self):
        self.enable()
        with self.stall(self.mirror, "expire_staged") as (entered, _, _):
            with self.assertRaises(mount_io.Unavailable):
                capture.expire_uncommitted(self.inst.committer, self.inst.store)
            self.assertTrue(entered.is_set())
            self.assertIn("result", self.set_replica(False))

    def test_P111_purge_does_not_record_a_stalled_removal(self):
        self.enable()
        keep = self.capture()["result"]["result"]["revision_id"]
        identity = self.delete(keep)
        self.purge_to(identity, "purging")

        with self.stall(self.mirror, "purge") as (entered, _, _):
            with self.assertRaisesRegex(UpmsError, "payload_unavailable"):
                with psycopg.connect(self.inst.committer.conninfo, autocommit=True) as conn:
                    row = deletion.work_row(conn, self.tenant, identity)
                purge._prepare_mirror(self.inst.committer, row, lambda _: None)
            self.assertTrue(entered.is_set())
            self.assertTrue(self.mirror.exists(keep))
        self.assert_mirror_idle()
        self.purge_to(identity, "managed_complete")
        self.assertFalse(self.mirror.exists(keep))

    def test_P111_repository_scan_can_hold_custody_without_holding_disable(self):
        self.enable()
        repo = self.physical_repository()
        repo.root.mkdir()
        with self.stall(replica_backup, "_secondary_artifacts") as (entered, _, _):
            start = monotonic()
            repo._catalog_secondary(self.inst.committer)
            self.assertTrue(entered.is_set())
            self.assertIsNotNone(repo.last_failure)
            self.assertIn("result", self.set_replica(False))
            self.assertLess(monotonic() - start, 4, "a stalled listing cannot hold the commit lock")
            self.assertEqual(self.sql("SELECT count(*) FROM canonical.backup_inventory WHERE kind='physical_residual'"),
                             [(1,)])

    def test_P111_backup_work_check_gives_up_a_stalled_repository_walk(self):
        self.enable()
        repo = self.physical_repository()
        repo.root.mkdir()
        with self.stall(backup_work, "directory", select=lambda path: Path(path) == repo.root) as (entered, _, _):
            with backup_work.custody(self.inst.committer) as (problem, _):
                self.assertTrue(entered.is_set())
                self.assertIsNotNone(problem, "an unfinished listing cannot prove custody complete")
                self.assertEqual(problem[0], "backup_work_physical")
            with backup_work.custody(self.inst.committer, outside=True) as (problem, _):
                self.assertIsNotNone(problem, "a timed-out walk cannot clear outside copy evidence")

    def test_P111_repository_rotation_leaves_a_stalled_exit_unproved(self):
        self.enable()
        repo = self.physical_repository()
        repo.root.mkdir()
        at = repo.clock()
        name = "000000010000000000000001.age"
        (repo.root / name).touch()
        target_id = repo.target_id
        self.inst.committer.internal(lambda txn: repo._inventory(
            txn, "wal_segment", name, Range(None, None), at, at, secondary_target=target_id))
        with self.stall(replica_backup, "_remove_artifact") as (entered, _, _):
            with self.assertRaises(mount_io.Unavailable):
                repo._rotate(self.inst, at)
            self.assertTrue(entered.is_set())
            self.assertEqual(self.sql("SELECT exit_basis FROM canonical.backup_inventory WHERE location=%s", (name,)),
                             [(None,)])

    def test_P111_repository_send_keeps_the_durable_reservation_after_a_stall(self):
        self.enable()
        repo = self.physical_repository()
        repo.root.mkdir()
        segment = "000000010000000000000001"
        (repo.spool / segment).write_bytes(b"fixture WAL")
        work = Path(self.cfg.data_dir) / "replica-backup"
        work.mkdir()
        recipient = replica_backup.x25519.Identity.generate().to_public()
        target_id = repo.target_id
        with self.stall(replica_backup, "_publish") as (entered, _, _):
            with self.assertRaises(mount_io.Unavailable):
                repo._send_wal(self.inst, work, recipient, repo.clock())
            self.assertTrue(entered.is_set())
            self.assertEqual(self.sql("SELECT state FROM canonical.backup_inventory WHERE tenant_id=%s "
                                      "AND secondary_target=%s AND location=%s",
                                      (self.tenant, target_id, segment + ".age")), [("staged",)])
            self.assertIn("result", self.set_replica(False))
        self.assertFalse((repo.root / (segment + ".age")).exists())

    def test_P111_repository_base_install_leaves_its_reservation_staged(self):
        self.enable()
        repo = self.physical_repository()
        repo.root.mkdir()
        work = TemporaryDirectory(prefix="base-pending-")
        self.addCleanup(work.cleanup)
        pending = Path(work.name) / "pending-copy"
        pending.mkdir(mode=0o700)
        identity, at, target_id = new_id(), repo.clock(), repo.target_id
        (pending / "index.json").write_text(json.dumps(
            {"id": identity, "wal": [], "cut": 1, "cut_at": at.isoformat()}))
        for name in (*replica_backup.NAMES, "cut.age"):
            (pending / name).write_bytes(b"fixture sealed bytes")

        def reserve(txn):
            for kind, name in zip(replica_backup.KINDS, replica_backup.NAMES):
                repo._inventory(txn, kind, f"{identity}/{name}", Range(None, None), at, at,
                                state="staged", secondary_target=target_id)

        self.inst.committer.internal(reserve)
        with self.stall(replica_backup, "cut_wal_is_present") as (entered, _, _):
            with self.assertRaises(mount_io.Unavailable):
                repo._finish(self.inst, pending)
            self.assertTrue(entered.is_set())
            self.assertEqual(self.sql("SELECT count(*) FROM canonical.backup_inventory WHERE secondary_target=%s "
                                      "AND state='staged'", (target_id,)), [(3,)])
            self.assertIn("result", self.set_replica(False))
        self.assertFalse((repo.root / identity).exists())

    def test_P111_owned_mirror_shutdown_does_not_wait_for_a_kernel_call(self):
        core = replica.Core(None, None, None, mirror_path=self.mirror.root)
        core.probe_mirror()
        store = core.mirror
        self.assertIsNotNone(store)
        with patch.object(store, "close", wraps=store.close) as close, \
                self.stall(store, "check_available") as (entered, _, _):
            with self.assertRaises(mount_io.Unavailable):
                core.mirror_io.call(store.check_available)
            self.assertTrue(entered.is_set())
            start = monotonic()
            core.close_owned_mirror()
            core.close_owned_mirror()
            self.assertLess(monotonic() - start, 1)
            close.assert_not_called()
        end = monotonic() + 3
        while not close.called:
            self.assertLess(monotonic(), end)
            Event().wait(0.02)

    def test_P111_a_restarted_instance_reuses_the_repository_after_its_worker_drains(self):
        self.enable()
        repo = self.physical_repository()
        repo.root.mkdir()
        identity = repo.target_id
        with self.stall(repo, "_target_id") as (_, _, calls):
            with self.assertRaises(mount_io.Unavailable):
                _ = repo.target_id
            self.start_instance()
            self.inst.replica.backups = repo
            with self.assertRaises(mount_io.Unavailable):
                _ = repo.target_id
            self.assertEqual(calls.call_count, 1, "restart cannot replace a still-running worker")
        until = monotonic() + 3
        while True:
            try:
                self.assertEqual(repo.target_id, identity)
                break
            except mount_io.Unavailable:
                self.assertLess(monotonic(), until, "the new instance must reopen the repository lane")
                Event().wait(0.02)
