"""Independent-review regressions for 16c-5 round one."""
from contextlib import closing
from dataclasses import replace
from datetime import timedelta
import gzip
import io
import json
import os
from pathlib import Path
import tarfile
from unittest import mock, skipUnless

import psycopg
from psycopg.types.range import Range
import pyrage
from pyrage import x25519

from upms import archive, authz, deletion, keys, lifecycle, recovery_log as rl, restore
from upms import replica_backup, release
from upms.db import migrate
from upms.errors import UpmsError
from upms.ids import new_id
from upms.logged import LoggedOperations
from upms.objectstore import ObjectStore

from . import test_deletion, test_replica, test_restore
from .base import DbCase
from .test_backup import Crash, PG_BIN
from .test_daemon import UNIX
from .test_recovery_log import Unavailable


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
        with mock.patch.object(rl, "INLINE_OPERATION_BYTES", 1024), mock.patch.object(rl, "PART_BYTES", 512):
            self.inst.purge.tick()
            first_size = Path(log.local.path).stat().st_size
            for _ in range(3):
                self.inst.purge.tick()
            self.assertEqual(Path(log.local.path).stat().st_size, first_size)
            offsite.up = True
            self.inst.purge.tick()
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
        lock_states = []
        original = keys._archive_copies_holding
        def check_archive(*args):
            lock_states.append(self.inst.committer._commit_lock._is_owned())
            return original(*args)
        with (mock.patch.object(keys, "_attested_unit_copies", wraps=keys._attested_unit_copies) as lookups,
              mock.patch.object(keys, "_archive_copies_holding", side_effect=check_archive)):
            self.inst.purge.tick()
        self.assertLess(lookups.call_count, 600)
        self.assertTrue(lock_states)
        self.assertLessEqual(len(lock_states), 64)
        self.assertFalse(any(lock_states))
        self.assertEqual(self.state_of(identity), "purged_live")


@skipUnless(PG_BIN, "requires PostgreSQL")
class Reissue(test_restore.RestoreCase):
    def _pending(self, ops, kind, args):
        with mock.patch.object(self.committer, "commit_bound", side_effect=Crash("before_canonical")):
            with self.assertRaises(Crash):
                ops.run(principal=self.owner, request_id=new_id(), operation=kind, args=args)
        return self.log.head

    def _source(self):
        ops = LoggedOperations(self.committer, self.log, restore.handlers(
            self.tenant, committer=self.committer, store=self.store))
        return ops, self.archive_cls()

    def test_F05_redaction_reissue_publishes_and_acks_before_return(self):
        ops, source = self._source()
        (victim,), = self.sql("SELECT revision_id FROM canonical.event ORDER BY commit_position LIMIT 1")
        position = self._pending(ops, "redaction", {"event_revision": victim,
                                                   "remove_spans": [{"byte_start": 0, "byte_end": 1}]})
        def reset_source():
            self.log.local.replace_from(position, [])
            self.log._reload()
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
                                     draft.result_id, draft.result["preview"])
        release.begin_send(self.committer, page.right_id)
        release.end_send(self.committer, page.right_id)
        position = self._pending(ops, "deletion_schedule", {"preview_id": draft.result_id,
                                                           "scope_id": scope, "actor_session": None})
        old = self.log.entry(position).body["replayable_state"]
        loaded = self.restore(source, surviving=self.log.local.raw(), in_place=True)
        committer, _, _, restored = self.opened(loaded)
        arguments = {"position": position, "choice": "reissue", **self.entry(loaded)}
        offer = restore.resolve(restored, **arguments)["reissue_confirmation"]
        self.assertEqual(offer["targets"], draft.result["preview"]["targets"])
        self.assertEqual(self.q(loaded["core"], "SELECT count(*) FROM canonical.deletion"), [(0,)])
        server_key = b"R" * 32
        page = deletion.preview_page(delivery.Delivery(committer, refsize.StandInTokens()), server_key,
                                     caller, scope, new_id(), "fixture", {}, "delete_preview",
                                     offer["preview_ref"], offer)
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

    def test_F09_missing_replacement_can_be_set_aside(self):
        ops, source = self._source()
        (victim,), = self.sql("SELECT revision_id FROM canonical.event ORDER BY commit_position LIMIT 1")
        for kind, args in (("correction", {"target_revision": victim, "replacement": "Synthetic absent text."}),
                           ("redaction", {"event_revision": victim,
                                          "remove_spans": [{"byte_start": 0, "byte_end": 1}]})):
            with self.subTest(kind=kind):
                position = self._pending(ops, kind, args)
                surviving = self.log.local.raw()
                self.log.local.replace_from(position, [])
                self.log._reload()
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
        with psycopg.connect(self.core_dsn) as service:        # M1: a service session refuses first
            with self.assertRaises(UpmsError) as refused:
                migrate.migrate(self.super_dsn)
            self.assertEqual(refused.exception.fields.get("reason"), "service_sessions")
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
        older = replace(current, manifest={**current.manifest, "schema": [
            item for item in current.manifest["schema"] if item[0] < migrate.PHYSICAL_CUSTODY_SCHEMA]})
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
