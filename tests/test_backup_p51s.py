"""Counterexamples for the F89 archive protection and scheduling review."""
import os
import tempfile
import time
from datetime import timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase, mock

from upms import backup, daemon
from upms.errors import UpmsError
from .test_backup_p51_policy import AT, DIGEST, copy
from .test_backup_p51r import Scheduling


class DueRetention(TestCase):
    def setUp(self):
        self.case = Scheduling()
        self.addCleanup(self.case.doCleanups)
        self.case.setUp()
        self.case.trigger.return_value = [{"target_id": "full", "due": True, "retention_pending": True,
                                          "inventory_position": 1}]

    def test_due_reserve_refusal_and_its_wait_allow_retention(self):
        self.case.writer.run.side_effect = UpmsError("archive_failed", reason="disk_reserve")
        self.case.writer.retry_retention.return_value = True
        self.case.ops.tick()
        self.case.now.return_value = AT + timedelta(seconds=15)
        self.case.ops.tick()
        self.case.writer.run.assert_called_once_with(targets=["full"])
        self.case.writer.retry_retention.assert_called_once_with(["full"])
        self.case.trigger.return_value[0]["inventory_position"] += 1
        self.case.ops.tick()
        self.case.writer.run.assert_called_once()
        self.assertEqual(self.case.writer.retry_retention.call_count, 2)

    def test_due_failure_still_attempts_retention(self):
        self.case.writer.run.return_value = [SimpleNamespace(state="failed")]
        self.case.ops.tick()
        self.assertEqual([call[0] for call in self.case.writer.method_calls if call[0] != "_conn"],
                         ["run", "retry_retention"])


class Observation(TestCase):
    def test_local_stamp_detects_same_size_rewrite_with_restored_mtime(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        path = Path(folder, "archive")
        path.write_bytes(b"before")
        old = path.stat()
        previous = backup._file_stamp(path.stat())
        time.sleep(0.02)
        path.write_bytes(b"change")
        os.utime(path, ns=(old.st_atime_ns, old.st_mtime_ns))
        self.assertNotEqual(backup._file_stamp(path.stat()), previous)

    def test_publication_accepts_provider_digest_without_readback(self):
        remote = object.__new__(backup.RcloneTarget)
        remote._entry = mock.Mock(return_value={"Size": 1, "Hashes": {"sha256": DIGEST}})
        remote._read_digest = mock.Mock(return_value=("mismatch", None))
        writer = object.__new__(backup.Writer)
        self.assertEqual(writer._verify_publication(remote, copy(1), {"size": 1, "sha256": DIGEST}), "digest")
        remote._read_digest.assert_not_called()


class IndependentLoops(TestCase):
    def test_failed_ticks_and_failed_observations_each_leave_the_other_loop_live(self):
        archives = mock.Mock()
        service = SimpleNamespace(_stop=mock.Mock(), instance=SimpleNamespace(archives=archives),
                                  configured=lambda: True)
        archives.tick.side_effect = OSError("fixture tick")
        archives.check_protection.side_effect = OSError("fixture checker")
        with mock.patch.object(daemon, "_log") as log:
            for observe in (False, True):
                service._stop.is_set.side_effect = [False, True]
                daemon.Daemon._maintenance(service, observe)
        archives.tick.assert_called_once()
        archives.check_protection.assert_called_once()
        self.assertEqual(log.call_args_list, [mock.call("archive_retry", kind="OSError"),
                                               mock.call("archive_check", kind="OSError")])

    def test_p80_the_log_of_a_scheduled_backup_names_the_damaged_key_and_no_more(self):
        """F-RP41R-02: ``archive_failed`` carries more than the log may: only the part and the key's kind and name."""
        error = UpmsError("archive_failed", reason="incomplete", part="keys", kind="payload_key", key_id="fixture-key",
                          detail="not for the log")
        archives = mock.Mock(**{"tick.side_effect": error})
        service = SimpleNamespace(_stop=mock.Mock(), instance=SimpleNamespace(archives=archives),
                                  configured=lambda: True)
        service._stop.is_set.side_effect = [False, True]
        with mock.patch.object(daemon, "_log") as log:
            daemon.Daemon._maintenance(service)
        log.assert_called_once_with("archive_retry", kind="UpmsError", part="keys", key_kind="payload_key",
                                    key_id="fixture-key")
