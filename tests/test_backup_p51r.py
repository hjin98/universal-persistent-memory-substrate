"""F86 counterexamples for the Amendment 19 repair."""
import datetime as dt
import tempfile
import unittest
from contextlib import nullcontext
from types import SimpleNamespace
from unittest import mock

from upms import archive_ops, backup, recovery_log
from upms.errors import UpmsError

from .test_backup import BackupCase, PG_BIN
from .test_backup_p51_policy import AT, ProofFixture, Retention, copy, settings


class Scheduling(unittest.TestCase):
    def setUp(self):
        self.work = self.enterContext(tempfile.TemporaryDirectory())
        self.ops = archive_ops.ArchiveOperations(SimpleNamespace(cfg=SimpleNamespace(data_dir=self.work)),
                                                 "fixture", log=mock.Mock())
        self.writer = mock.Mock()
        self.writer._conn.side_effect = nullcontext
        self.writer.run.return_value = [SimpleNamespace(state="current")]
        self.enterContext(mock.patch.object(self.ops, "writer", return_value=self.writer))
        self.enterContext(mock.patch.object(archive_ops.reconcile, "expire_due"))
        self.now = self.enterContext(mock.patch.object(backup, "_now", return_value=AT))
        self.trigger = self.enterContext(mock.patch.object(archive_ops, "trigger_status"))

    def test_due_backup_starts_even_if_retry_throws(self):
        self.trigger.return_value = [{"target_id": "build", "due": True, "retention_pending": False},
                                     {"target_id": "retry", "due": False, "retention_pending": True,
                                      "inventory_position": 7}]
        self.writer.retry_retention.side_effect = OSError("offline")
        caught = None
        try:
            self.ops.tick()
        except OSError as error:
            caught = error
        self.writer.run.assert_called_once_with(targets=["build"])
        self.writer.retry_retention.assert_not_called()
        self.assertIsNone(caught)

    def test_failed_retry_wait_grows_and_inventory_change_resets_it(self):
        trigger = {"target_id": "retry", "due": False, "retention_pending": True, "inventory_position": 7}
        self.trigger.return_value = [trigger]
        self.writer.retry_retention.return_value = {"retry"}
        for seconds, count in ((0, 1), (15, 1), (60, 2), (120, 2)):
            self.now.return_value = AT + dt.timedelta(seconds=seconds)
            self.ops.tick()
            self.assertEqual(self.writer.retry_retention.call_count, count)
        trigger["inventory_position"] += 1
        self.ops.tick()
        self.assertEqual(self.writer.retry_retention.call_count, 3)

    def test_second_log_outage_uses_the_same_retry_backoff(self):
        self.back_off(recovery_log.CopyUnavailable())

    def test_p54l_a_fault_beside_the_log_uses_the_same_retry_backoff(self):
        self.back_off(backup.InventoryFault("OSError"))

    def back_off(self, fault):
        self.trigger.return_value = [{"target_id": "retry", "due": False, "retention_pending": True,
                                      "inventory_position": 7}]
        self.writer.retry_retention.side_effect = fault
        self.ops.tick()
        self.now.return_value += dt.timedelta(seconds=15)
        self.ops.tick()
        self.writer.retry_retention.assert_called_once_with(["retry"])


class ProofAndRotation(unittest.TestCase):
    def test_only_a_committed_disable_releases_the_second_log(self):
        c = copy(1)
        f = ProofFixture([c], replica=True)
        f.configs.insert(0, (3, False))
        f.entries.append(SimpleNamespace(position=3, body={"kind": "backup_config",
                         "replayable_state": {"replica_enabled": False}}))
        self.assertEqual(f.proved([c]), {})
        f.entries.append(SimpleNamespace(position=4, body={"kind": "commit", "decides": 3,
                                                          "canonical_position": 3}))
        self.assertIn("1", f.proved([c]))

    def test_keeper_uses_cut_even_when_the_wall_clock_steps_back(self):
        a, b = copy(1), copy(2)
        a["current_at"] += dt.timedelta(days=2)
        proved = ProofFixture([a, b]).proved([a, b])
        self.assertEqual(backup._kept_publications(settings(), proved)[1][0].copy, b)

    def test_foreign_oldest_is_named_and_does_not_block_a_good_predecessor(self):
        rows = [a, b, c] = [copy(i) for i in (1, 2, 3)]
        remote = mock.Mock(remote=False)
        present = [r["name"] for r in rows]
        remote.names.side_effect = lambda: list(present)
        remote.head.side_effect = lambda name, _: name
        remote.delete.side_effect = present.remove
        kept = ProofFixture([c]).proved([c])
        with mock.patch.object(backup.archive, "ownership", side_effect=lambda h, _: "foreign" if h == a["name"] else "ours"):
            with self.assertRaises(UpmsError) as refused:
                Retention().retain(rows, kept, settings(), remote)
        self.assertEqual(present, [a["name"], c["name"]])
        self.assertEqual(refused.exception.fields["names"], [a["name"]])

    def test_legacy_signed_identity_can_verify_a_published_copy(self):
        c = copy(1)
        f = ProofFixture([c])
        del f.entries[0].body["replayable_state"]["publication"]
        writer = object.__new__(backup.Writer)
        target = mock.Mock()
        target.signed_identity.return_value = c["archive_id"]
        self.assertTrue(writer._verify_present(target, c, f.proved([c])["1"].witness, signing_public="fixture"))
        target.signed_identity.return_value = copy(2)["archive_id"]
        self.assertFalse(writer._verify_present(target, c, f.proved([c])["1"].witness, signing_public="fixture"))

    def test_change_of_configuration_while_verifying_blocks_removal(self):
        older, newer = copy(1), copy(2)
        configured = settings()
        revision = 1
        target = mock.Mock(remote=False)
        target.names.return_value = [older["name"], newer["name"]]

        def verify(*args):
            nonlocal revision
            revision = 2
            return True

        target.verify.side_effect = verify
        with mock.patch.object(backup.archive, "ownership", return_value="ours"), self.assertRaises(UpmsError) as refused:
            Retention().retain([older, newer], ProofFixture([newer]).proved([newer]), configured, target,
                               config=lambda: {"targets": [configured], "revision_no": revision})
        self.assertEqual(refused.exception.fields["reason"], "configuration_changed")
        target.delete.assert_not_called()


@unittest.skipUnless(PG_BIN, "requires PostgreSQL")
class ArchiveReads(BackupCase):
    def test_build_does_not_reverify_archives_for_manifest(self):
        self.enable([self.local_target("dated", 3)])
        writer = self.writer()
        for _ in range(3):
            writer.run()
        seen = []

        def counted(original):
            return lambda target, name, *args: seen.append(name) or original(target, name, *args)

        with mock.patch.multiple(backup.LocalTarget, verify=counted(backup.LocalTarget.verify),
                                 look=counted(backup.LocalTarget.look)):
            result, = writer.run()
        self.assertEqual(result.state, "current")
        self.assertEqual(len(seen), 5)
