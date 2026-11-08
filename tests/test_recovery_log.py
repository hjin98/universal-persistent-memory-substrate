"""The recovery log's entries, copies and reconciliation (D4 §14.1, §14.2 steps 1-2 and start-up a-c)."""
from __future__ import annotations

import os
import tempfile
import unittest

from upms import recovery_log as rl

KEY = b"k" * 32


def op(kind: str = "tombstone", **extra) -> dict:
    return {"kind": kind, "time": "2026-11-08T00:00:00Z",
            "request_binding": {"principal": "p", "request_ref": "0" * 64, "request_digest": "1" * 64},
            "allocated_ids": [], "replayable_state": {"unit": "u1"}, "needed_refs": [],
            "preconditions": {}, **extra}


class Unavailable:
    """An off-site copy that cannot be reached until ``up`` is set."""

    def __init__(self, inner: rl.FileLogCopy) -> None:
        self.inner, self.up = inner, False

    def append(self, position, framed):
        if not self.up:
            raise rl.CopyUnavailable()
        self.inner.append(position, framed)

    def frames(self):
        return self.inner.frames()

    def sync(self):
        if not self.up:
            raise rl.CopyUnavailable()
        self.inner.sync()


class Base(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="upmslog")
        self.local = rl.FileLogCopy(os.path.join(self.dir, "local.log"))
        self.off = rl.FileLogCopy(os.path.join(self.dir, "offsite.log"))


class Entries(Base):
    def test_roundtrip_and_tamper(self):
        e = rl.frame(KEY, {**op(), "position": 1, "previous_digest": rl.GENESIS})
        self.assertEqual(rl.parse(KEY, e.framed).body, e.body)
        bad = bytearray(e.framed)
        bad[10] ^= 1
        self.assertIsNone(rl.parse(KEY, bytes(bad)))
        self.assertIsNone(rl.parse(b"x" * 32, e.framed))
        self.assertIsNone(rl.parse(KEY, e.framed[:-1]))

    def test_kinds(self):
        with self.assertRaises(ValueError):
            rl.frame(KEY, {**op("objection"), "position": 1, "previous_digest": rl.GENESIS})
        with self.assertRaises(ValueError):
            rl.frame(KEY, {**op("made_up"), "position": 1, "previous_digest": rl.GENESIS})
        with self.assertRaises(ValueError):
            rl.frame(KEY, {"kind": "void", "decides": 1, "reason_class": "other", "time": "t",
                           "position": 2, "previous_digest": rl.GENESIS})
        body = op()
        del body["preconditions"]
        with self.assertRaises(ValueError):
            rl.frame(KEY, {**body, "position": 1, "previous_digest": rl.GENESIS})

    def test_binding_holds_keyed_digests_only(self):
        body = {**op(), "position": 1, "previous_digest": rl.GENESIS}
        for bad in ({"principal": "p", "request_id": "my-request-id"},
                    {"principal": "p", "request_ref": "plain text", "request_digest": "1" * 64},
                    {**body["request_binding"], "note": "payload"}):
            with self.subTest(binding=bad), self.assertRaises(ValueError):
                rl.frame(KEY, {**body, "request_binding": bad})

    def test_chain_breaks_on_reorder(self):
        log = rl.RecoveryLog(KEY, self.local, self.off)
        a, b = log.append(op()), log.append(op())
        self.assertEqual(len(rl.authenticated_prefix(KEY, [a.framed, b.framed])), 2)
        self.assertEqual(len(rl.authenticated_prefix(KEY, [b.framed, a.framed])), 0)


class Writer(Base):
    def test_both_copies_hold_the_same_bytes(self):
        log = rl.RecoveryLog(KEY, self.local, self.off)
        log.append(op())
        log.append({"kind": "commit", "decides": 1, "time": "t", "canonical_position": 9,
                    "result": {"created": []}})
        self.assertEqual(self.local.raw(), self.off.raw())
        self.assertEqual(list(log.resolved()), [1])

    def test_outage_queues_in_order(self):
        off = Unavailable(self.off)
        log = rl.RecoveryLog(KEY, self.local, off)
        with self.assertRaises(rl.CopyUnavailable):
            log.append(op())
        with self.assertRaises(rl.CopyUnavailable):
            log.append(op())
        self.assertEqual((log.head, log.pending), (2, [1, 2]))
        self.assertEqual(self.off.frames(), [])
        off.up = True
        log.flush_pending()
        self.assertEqual(log.pending, [])
        self.assertEqual(self.local.raw(), self.off.raw())

    def test_copy_accepts_next_position_only(self):
        e1 = rl.frame(KEY, {**op(), "position": 1, "previous_digest": rl.GENESIS})
        e2 = rl.frame(KEY, {**op(), "position": 2, "previous_digest": e1.digest})
        with self.assertRaises(rl.LogError):
            self.off.append(2, e2.framed)
        self.off.append(1, e1.framed)
        self.off.append(1, e1.framed)                      # idempotent
        other = rl.frame(KEY, {**op(), "position": 1, "previous_digest": rl.GENESIS,
                               "replayable_state": {"unit": "u2"}})
        with self.assertRaises(rl.PositionConflict):
            self.off.append(1, other.framed)

    def test_decided_twice_is_an_error(self):
        log = rl.RecoveryLog(KEY, self.local, self.off)
        log.append(op())
        for _ in range(2):
            log.append({"kind": "commit", "decides": 1, "time": "t"})
        with self.assertRaises(rl.LogError):
            log.resolved()


class Reconcile(Base):
    def two(self):
        log = rl.RecoveryLog(KEY, self.local, self.off)
        return log.append(op()), log.append(op())

    def tear_local(self, keep: int):
        raw = self.local.raw()
        with open(self.local.path, "wb") as f:
            f.write(raw[:keep])

    def test_torn_local_tail_discarded_when_offsite_lacks_it(self):
        a = rl.RecoveryLog(KEY, self.local, Unavailable(self.off))
        with self.assertRaises(rl.CopyUnavailable):        # durable locally, pending off-site
            a.append(op())
        raw_e1 = self.local.raw()
        with open(self.local.path, "ab") as f:
            f.write(b"\x00\x00\x01\x00partial")            # a torn second append
        r = rl.reconcile(KEY, self.local, self.off)
        self.assertEqual(self.local.raw(), raw_e1)
        self.assertEqual(r.copied_to_offsite, [1])         # the authenticated local entry goes off-site
        self.assertEqual(self.off.raw(), raw_e1)

    def test_torn_local_tail_replaced_from_offsite(self):
        e1, e2 = self.two()
        self.tear_local(len(e1.framed) + 7)
        r = rl.reconcile(KEY, self.local, self.off)
        self.assertEqual((r.local_replaced_from, r.copied_to_local), (2, [2]))
        self.assertEqual(self.local.raw(), self.off.raw())

    def test_entry_present_only_off_site_is_present(self):
        e1, e2 = self.two()
        self.tear_local(len(e1.framed))                    # a clean loss of the local tail
        r = rl.reconcile(KEY, self.local, self.off)
        self.assertEqual(r.copied_to_local, [2])
        self.assertEqual(rl.RecoveryLog(KEY, self.local, self.off).head, 2)

    def test_conflicting_entries_are_not_reconciled(self):
        e1 = rl.frame(KEY, {**op(), "position": 1, "previous_digest": rl.GENESIS})
        e1b = rl.frame(KEY, {**op(), "position": 1, "previous_digest": rl.GENESIS,
                             "replayable_state": {"unit": "other"}})
        self.local.append(1, e1.framed)
        self.off.append(1, e1b.framed)
        with self.assertRaises(rl.PositionConflict):
            rl.reconcile(KEY, self.local, self.off)

    def test_writer_refuses_unreconciled_local_log(self):
        self.two()
        with open(self.local.path, "ab") as f:
            f.write(rl.frame(b"z" * 32, {**op(), "position": 3, "previous_digest": rl.GENESIS}).framed)
        with self.assertRaises(rl.LogError):
            rl.RecoveryLog(KEY, self.local, self.off)


class WriteFailures(Base):
    """Short writes and synchronization failures through the real file copy (F-I2-05)."""

    def test_short_writes_are_completed(self):
        from unittest import mock
        real_write = os.write

        def short(fd, data):
            return real_write(fd, bytes(data[:max(1, len(data) // 3)]))

        log = rl.RecoveryLog(KEY, self.local, self.off)
        with mock.patch("upms.recovery_log.os.write", side_effect=short):
            e = log.append(op())
        self.assertEqual(rl.authenticated_prefix(KEY, self.off.frames())[0].framed, e.framed)
        self.assertEqual(self.local.raw(), self.off.raw())

    def test_no_progress_is_an_error(self):
        from unittest import mock
        log = rl.RecoveryLog(KEY, self.local, self.off)
        with mock.patch("upms.recovery_log.os.write", return_value=0), self.assertRaises(OSError):
            log.append(op())

    def test_retry_after_fsync_failure_synchronizes_again(self):
        from unittest import mock
        e1 = rl.frame(KEY, {**op(), "position": 1, "previous_digest": rl.GENESIS})
        real_fsync, calls = os.fsync, []

        def failing(fd):
            calls.append(fd)
            if len(calls) == 1:
                raise OSError("fsync failed")
            return real_fsync(fd)

        with mock.patch("upms.recovery_log.os.fsync", side_effect=failing):
            with self.assertRaises(OSError):
                self.off.append(1, e1.framed)                  # bytes written, durability unknown
            self.off.append(1, e1.framed)                      # the retry finds them present...
        self.assertGreaterEqual(len(calls), 2)                 # ...and synchronizes before returning


class RestartDurability(Base):
    """F-I5-02: after a restart, readable entries are synchronized before they count as durable."""

    def test_offsite_sync_failure_then_restart(self):
        from unittest import mock
        log = rl.RecoveryLog(KEY, self.local, self.off)
        log.append(op())
        real_append = rl.FileLogCopy.append

        def offsite_fsync_fails(copy, position, framed):
            real_append(copy, position, framed) if copy is not self.off else None
            if copy is self.off:
                with open(copy.path, "ab") as f:          # the complete bytes reach the file...
                    f.write(framed)
                raise OSError("off-site fsync failed")      # ...but their durability is unknown

        with mock.patch.object(rl.FileLogCopy, "append", offsite_fsync_fails):
            with self.assertRaises(OSError):
                log.append({"kind": "commit", "decides": 1, "time": "t"})
        self.assertEqual(self.local.raw(), self.off.raw())  # readable in both copies
        synced = []
        real_sync = rl.FileLogCopy.sync
        with mock.patch.object(rl.FileLogCopy, "sync", lambda c: (synced.append(c.path), real_sync(c))):
            restarted = rl.RecoveryLog(KEY, self.local, self.off)
        self.assertIn(self.off.path, synced)                 # synchronized before it is trusted
        self.assertIn(self.local.path, synced)
        self.assertEqual(restarted.pending, [])

    def test_unreachable_offsite_at_restart_leaves_everything_pending(self):
        log = rl.RecoveryLog(KEY, self.local, self.off)
        log.append(op())
        off = Unavailable(self.off)
        restarted = rl.RecoveryLog(KEY, self.local, off)
        self.assertEqual(restarted.pending, [1])
        off.up = True
        restarted.flush_pending()
        self.assertEqual(restarted.pending, [])


class DirectoryDurability(Base):
    """F-I6-03: the copy's directory entry is made durable on every open and by ``sync``."""

    def test_reopen_after_failed_directory_sync(self):
        from unittest import mock
        path = os.path.join(self.dir, "new.log")
        real_fsync, calls = os.fsync, []

        def dir_sync_fails(fd):
            import stat as st
            if st.S_ISDIR(os.fstat(fd).st_mode) and not calls:
                calls.append(fd)
                raise OSError("directory fsync failed")
            return real_fsync(fd)

        with mock.patch("upms.recovery_log.os.fsync", side_effect=dir_sync_fails):
            with self.assertRaises(OSError):
                rl.FileLogCopy(path)                       # created, directory entry uncertain
        self.assertTrue(os.path.exists(path))
        record = lambda into: (lambda fd: (into.append(os.fstat(fd).st_ino), real_fsync(fd)))
        on_open, on_sync = [], []
        with mock.patch("upms.recovery_log.os.fsync", side_effect=record(on_open)):
            copy = rl.FileLogCopy(path)                    # the retry repairs the entry on open
        with mock.patch("upms.recovery_log.os.fsync", side_effect=record(on_sync)):
            copy.sync()                                    # and sync covers the entry too
        self.assertIn(os.stat(self.dir).st_ino, on_open)
        self.assertIn(os.stat(self.dir).st_ino, on_sync)
