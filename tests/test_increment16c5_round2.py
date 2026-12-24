"""Regression tests for the second independent review of 16c-5.

Written by Sol (GPT-6.2); completed, with the repairs they test, by Claude (Opus 5.5)."""
from argparse import Namespace
from contextlib import closing, redirect_stdout
import io
import os
import time
from unittest import TestCase, mock, skipUnless

import psycopg
from psycopg.conninfo import make_conninfo

from upms import authz, cli, deletion, delivery, lifecycle, purge, recovery_log, refsize, release, restore
from upms.errors import UpmsError
from upms.ids import new_id
from upms.logged import LoggedOperations
from upms.objectstore import ObjectStore

from . import base, test_deletion, test_increment16c5_db, test_increment16c5_round1, test_restore
from .dbclock import InjectedClock, install
from .pgcluster import Cluster
from .test_backup import Crash, PG_BIN
from .test_recovery_log import Unavailable


@skipUnless(PG_BIN, "requires PostgreSQL")
class ScheduledDeletion(InjectedClock, test_restore.RestoreCase):
    _due = test_increment16c5_db.RestoreParts._due
    _operations = test_increment16c5_db.RestoreParts._operations

    def test_F16C5R1_01_set_aside_retries_due_barrier(self):
        ops = self._operations()
        args = self._due(ops, {"scope": self.ids["scope"]})
        identity = args["deletion_id"]
        source = self.archive_cls()
        controller = purge.Controller(ops, None, self.store)
        with mock.patch.object(self.committer, "commit_bound", side_effect=Crash("before_canonical")):
            with self.assertRaises(Crash):
                controller._execute(identity)
        position = self.log.head
        surviving = self.log.local.raw()
        self.log.local.replace_from(position, [])
        self.log._reload()

        loaded = self.restore(source, surviving=surviving, in_place=True)
        install(loaded["admin"], self.sql("SELECT clock_timestamp()")[0][0])      # the source's time goes on
        committer, _, log, _ = self.opened(loaded)
        with closing(ObjectStore(restore.Places(loaded["data"]).objects)) as store:
            restored = LoggedOperations(committer, log, restore.handlers(
                self.tenant, committer=committer, store=store))
            restore.resolve(restored, position=position, choice="set_aside", **self.entry(loaded))
            self.assertEqual(log.resolved()[position].body["kind"], "disposition")
            purge.Controller(restored, None, store)._execute(identity)
            self.assertEqual(self.q(loaded["core"], "SELECT state FROM canonical.deletion"
                                                   " WHERE deletion_id = %s", (identity,)), [("requested",)])
            self.assertEqual(self.q(loaded["core"], "SELECT count(*) FROM canonical.tombstone"
                                                   " WHERE request_id = %s", (identity,)), [(3,)])

    def test_F16C5R1_01_voided_barrier_retries_after_change_is_undone(self):
        ops = self._operations()
        (target,), = self.sql("SELECT revision_id FROM canonical.event ORDER BY commit_position LIMIT 1")
        logical = new_id()
        self.sql("UPDATE canonical.record SET logical_id = %s WHERE revision_id = %s", (logical, target))
        identity = self._due(ops, {"scope": self.ids["scope"], "logical_id": logical})["deletion_id"]
        controller = purge.Controller(ops, None, self.store)
        commit_bound = self.committer.commit_bound
        remote = recovery_log.FileLogCopy(os.path.join(self.dir("offsite"), "log"))
        remote.replace_from(1, self.log.local.frames())
        offsite = Unavailable(remote)
        offsite.up = True
        self.log.configure_offsite(offsite, verified_head=self.log.head)
        self.addCleanup(self.log.configure_offsite, None)

        def change_during_attempt(**kwargs):
            self.sql("UPDATE canonical.record SET logical_id = %s WHERE revision_id = %s", (new_id(), target))
            try:
                result = commit_bound(**kwargs)
                offsite.up = False
                return result
            finally:
                self.sql("UPDATE canonical.record SET logical_id = %s WHERE revision_id = %s", (logical, target))

        with mock.patch.object(self.committer, "commit_bound", side_effect=change_during_attempt):
            with self.assertRaises(UpmsError) as unsent:
                controller._execute(identity)
        self.assertEqual(unsent.exception.code, "recovery_log_unavailable")
        head = self.log.head
        self.assertEqual(self.log.entry(head).body["kind"], "void")
        with self.assertRaises(UpmsError) as still_unsent:
            controller._execute(identity)
        self.assertEqual(still_unsent.exception.code, "recovery_log_unavailable")
        self.assertEqual(self.log.head, head)
        offsite.up = True
        controller._execute(identity)  # Finish sending the first decision.
        self.assertEqual(self.sql("SELECT state FROM canonical.deletion WHERE deletion_id = %s", (identity,)),
                         [("scheduled",)])
        controller._execute(identity)
        self.assertEqual(self.sql("SELECT state FROM canonical.deletion WHERE deletion_id = %s", (identity,)),
                         [("requested",)])


@skipUnless(PG_BIN, "requires PostgreSQL")
class RewriteHorizon(test_deletion.DeletionFixture):
    def test_F16C5R1_02_rewrite_refuses_cluster_writer_and_stale_snapshot(self):
        self.direct("Synthetic surviving anchor.")
        victim = self.direct("Synthetic purged revision.")
        other_database = make_conninfo(self.super_dsn, dbname="postgres")
        query = "SELECT upms_meta.rewrite_key_inventory()"
        with psycopg.connect(other_database) as writer:
            writer.execute("SELECT pg_current_xact_id()")
            self.finish_purge(self.drop([victim])["deletion_id"])
            with self.subTest("cluster writer"), psycopg.connect(self.core_dsn, autocommit=True) as rewrite:
                self.assertFalse(rewrite.execute(query).fetchone()[0])
            with self.subTest("stale snapshot"), psycopg.connect(self.core_dsn) as rewrite:
                rewrite.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
                rewrite.execute("SELECT 1")   # Snapshot predates the other writer ending.
                writer.commit()
                self.assertFalse(rewrite.execute(query).fetchone()[0])
        with psycopg.connect(self.core_dsn, autocommit=True) as rewrite:
            self.assertTrue(rewrite.execute(query).fetchone()[0])

    def test_F16C5R2_01_rewrite_refuses_a_transaction_older_than_the_removal(self):
        self.direct("Synthetic surviving anchor.")
        for level in ("READ COMMITTED", "REPEATABLE READ"):
            victim = self.direct("Synthetic purged revision.")
            with self.subTest(level), psycopg.connect(self.core_dsn) as rewrite:
                rewrite.execute(f"SET TRANSACTION ISOLATION LEVEL {level}")
                rewrite.execute("SELECT pg_current_xact_id()")
                self.finish_purge(self.drop([victim])["deletion_id"])
                self.assertFalse(rewrite.execute("SELECT upms_meta.rewrite_key_inventory()").fetchone()[0])

    def test_F16C5R2_01_rewrite_refuses_standby_feedback_without_a_slot(self):
        self.direct("Synthetic surviving anchor.")
        victim = self.direct("Synthetic purged revision.")
        key, = self.sql("SELECT wrapped_key FROM canonical.key_inventory WHERE subject_ref = %s", (victim,))[0]
        standby = Cluster().start(upstream=base.cluster())
        self.addCleanup(standby.stop)
        with psycopg.connect(standby.conninfo(), autocommit=True) as c:
            for setting in ("hot_standby_feedback = on", "wal_receiver_status_interval = 1",
                            "primary_slot_name = ''"):
                c.execute("ALTER SYSTEM SET " + setting)
        standby.halt()
        standby.resume()
        self.wait(lambda: self.sql("SELECT count(*) FROM pg_stat_replication") == [(1,)]
                  and self.sql("SELECT bool_or(active) FROM pg_replication_slots") == [(False,)])
        self.sql("SELECT pg_drop_replication_slot('upms_fixture')")
        rewrite = "SELECT upms_meta.rewrite_key_inventory()"
        with psycopg.connect(standby.conninfo(self.dbname)) as reader:
            reader.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
            reader.execute("SELECT count(*) FROM canonical.record")
            self.wait(lambda: self.sql("SELECT backend_xmin IS NOT NULL FROM pg_stat_replication") == [(True,)])
            self.finish_purge(self.drop([victim])["deletion_id"])
            self.assertEqual(self.sql(rewrite, dsn=self.core_dsn), [(False,)])
            # Feedback that arrives after the early check, just before CLUSTER takes its cutoff.
            definition, = self.sql("SELECT pg_get_functiondef('upms_meta.rewrite_key_inventory'::regproc)")[0]
            self.addCleanup(self.sql, definition)
            self.sql(definition.replace("IF EXISTS (SELECT 1 FROM pg_stat_activity",
                                        "IF false AND EXISTS (SELECT 1 FROM pg_stat_activity"))
            self.assertEqual(self.sql(rewrite, dsn=self.core_dsn), [(False,)])
            self.assertIn(bytes(key), self.table_file())
            self.sql(definition)
        self.wait(lambda: self.sql(rewrite, dsn=self.core_dsn) == [(True,)])
        self.assertNotIn(bytes(key), self.table_file())

    def table_file(self):
        self.sql("CHECKPOINT")
        root, path = self.sql("SELECT current_setting('data_directory'),"
                              " pg_relation_filepath('canonical.key_inventory')")[0]
        with open(os.path.join(root, path), "rb") as f:
            return f.read()

    def wait(self, reached):
        end = time.monotonic() + 30
        while not reached():
            self.assertLess(time.monotonic(), end, "the condition was not reached")
            time.sleep(0.2)


@skipUnless(PG_BIN, "requires PostgreSQL")
class RestoreDispositions(test_restore.RestoreCase):
    _source = test_increment16c5_round1.Reissue._source
    _pending = test_increment16c5_round1.Reissue._pending

    def _restore_pending(self, source, position):
        surviving = self.log.local.raw()
        self.log.local.replace_from(position, [])
        self.log._reload()
        return self.restore(source, surviving=surviving, in_place=True)

    def test_duplicate_confirmation_refuses_before_disposition(self):
        ops, _ = self._source()
        scope = self.ids["scope"]
        caller = authz.Caller(self.owner, None, "inspection")
        draft = deletion.preview(self.committer, caller, scope, new_id(), {"targets": {"scope": scope}})
        page = deletion.preview_page(delivery.Delivery(self.committer, refsize.StandInTokens()), b"K" * 32,
                                     caller, scope, new_id(), "fixture", {}, "delete_preview",
                                     draft.result_id, draft.result["preview"])
        release.begin_send(self.committer, page.right_id)
        release.end_send(self.committer, page.right_id)
        args = {"preview_id": draft.result_id, "scope_id": scope, "actor_session": None}
        result = ops.run(principal=self.owner, request_id=new_id(), operation="deletion_schedule", args=args)
        self.assertEqual(result.outcome, "committed")

        source = self.archive_cls()
        position = self._pending(ops, "deletion_schedule", args)
        self.assertNotIn("targets", self.log.entry(position).body["replayable_state"])
        loaded = self._restore_pending(source, position)
        _, _, log, restored = self.opened(loaded)
        entry = self.entry(loaded)
        head = log.head
        before = self.q(loaded["core"], "SELECT count(*) FROM canonical.idempotency")
        with self.assertRaises(UpmsError) as refused:
            restore.resolve(restored, position=position, choice="reissue", **entry)
        self.assertEqual(refused.exception.code, "unsupported_in_slice")
        self.assertEqual(refused.exception.fields.get("reason"), "reissue_duplicate_confirmation")
        self.assertIn(position, restored.unresolved)
        self.assertEqual(log.head, head)
        self.assertEqual(self.q(loaded["core"], "SELECT count(*) FROM canonical.idempotency"), before)
        self.assertEqual(restore.resolve(restored, position=position, choice="set_aside", **entry)
                         ["resolution"].outcome, "committed")

    def test_correction_stage_survives_disposition_until_child_is_decided(self):
        ops, source = self._source()
        (target,), = self.sql("SELECT revision_id FROM canonical.event ORDER BY commit_position DESC LIMIT 1")
        position = self._pending(ops, "correction", {"target_revision": target,
                                                     "replacement": "Synthetic staged correction."})
        replacement = self.log.entry(position).body["replayable_state"]["replacement"]
        where = " FROM upms_meta.lifecycle_stage WHERE revision_id = %s"
        columns = ("revision_id, tenant_id, commit_position, committed_at, key_id, scope_key_ref,"
                   " wrapped_key, sealed, reserved_scope, reserved_bytes")
        stage, = self.sql("SELECT " + columns + where, (replacement,))
        self.sql("DELETE" + where, (replacement,))
        loaded = self._restore_pending(source, position)
        # Supply the surviving encrypted stage. Logical archives omit this local preparation.
        self.q(loaded["admin"], "INSERT INTO upms_meta.lifecycle_stage (" + columns + ")"
                                " VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING 1", stage)
        committer, _, log, _ = self.opened(loaded)
        with closing(ObjectStore(restore.Places(loaded["data"]).objects)) as store:
            restored = LoggedOperations(committer, log, restore.handlers(
                self.tenant, committer=committer, store=store))
            args = {"position": position, "choice": "reissue", **self.entry(loaded)}
            with mock.patch.object(restore, "_deliver_reissue", side_effect=Crash("before_child")):
                with self.assertRaises(Crash):
                    restore.resolve(restored, **args)
            self.assertEqual(log.resolved()[position].body["choice"], "reissue")
            lifecycle.expire_stages(restored)
            self.assertEqual(self.q(loaded["core"], "SELECT count(*)" + where, (replacement,)), [(1,)])
            child = restore.resolve(restored, **args)["reissue"]
            self.assertEqual(child.outcome, "committed")
            self.assertTrue(store.exists(child.result["revision_id"]))
            lifecycle.expire_stages(restored)
            self.assertEqual(self.q(loaded["core"], "SELECT count(*)" + where, (replacement,)), [(0,)])


class SetAsideWarning(TestCase):
    def test_warning_is_shown_before_confirmation(self):
        args = Namespace(action="resolve", subject="1", reason="fixture", set_aside=True, reissue=False)
        for kind in ("correction", "redaction", "deletion_barrier"):
            with self.subTest(kind=kind):
                client = mock.Mock()
                client.call.return_value = {"kind": kind, "targets": []}
                terminal = io.StringIO()
                def answer(prompt):
                    print(prompt)
                    return "no"

                with (redirect_stdout(terminal), mock.patch.object(cli, "_backup_authorization", return_value={}),
                      mock.patch("builtins.input", side_effect=answer)):
                    self.assertEqual(cli._restore_owner(client, args), 0)
                client.call.assert_called_once_with("restore_resolve", position=1)
                before_prompt, _, _ = terminal.getvalue().partition("Resolve this entry?")
                if kind == "deletion_barrier":
                    self.assertNotIn("original", before_prompt)
                else:
                    self.assertIn("applies neither the correction nor the redaction", before_prompt)
                    self.assertIn("original stays in force", before_prompt)
                    self.assertIn("served again once its payload is available", before_prompt)
                    self.assertIn("correct, redact or delete it by a new request", before_prompt)
