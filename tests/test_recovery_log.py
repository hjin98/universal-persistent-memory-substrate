"""The recovery log's entries, copies and reconciliation (D4 §14.1, §14.2 steps 1-2 and start-up a-c)."""
from __future__ import annotations

import io
import os
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from upms import crypto, recovery_log as rl
from upms.errors import UpmsError

KEY = b"k" * 32


def op(kind: str = "tombstone", **extra) -> dict:
    return {"kind": kind, "time": "2026-11-08T00:00:00Z",
            "request_binding": {"principal": "p", "request_ref": "0" * 64, "request_digest": "1" * 64},
            "allocated_ids": [], "replayable_state": {"unit": "u1"}, "needed_refs": [],
            "preconditions": {}, **extra}


def local_fault():
    """What the local copy says of a failing disk (F-B48-04). ``FailingFiles`` proves that it does."""
    return rl.CopyUnavailable(copy="local", reason="io_error")


@contextmanager
def failing_open(at=None):
    """The disk fails when the module of the log opens a file: always, or only at the opening number ``at``. Yields
    the openings so far."""
    seen = []

    def failing(path, *args, **kw):
        seen.append(path)
        if at is None or len(seen) == at:
            raise OSError(5, "raw diagnostic", "/raw/path")
        return open(path, *args, **kw)

    with mock.patch.object(rl, "open", failing, create=True):
        yield seen


@contextmanager
def failing_file(step, *, written=False):
    """The disk reports a fault only when a file of the log is read (``step`` "read") or closed ("close"), or only
    when a ``written`` one is."""
    class File(io.FileIO):
        def read(self, *size):
            if step == "read":
                raise OSError(5, "raw diagnostic", "/raw/path")
            return super().read(*size)

        def close(self):
            fails = step == "close" and not self.closed and self.writable() >= written
            super().close()
            if fails:
                raise OSError(5, "raw diagnostic", "/raw/path")

    with mock.patch.object(rl, "open", File, create=True):
        yield


def cut_back(log, head):
    """The log as it was at ``head``, for a fixture that goes on. The product itself never takes a shorter log."""
    log.local.replace_from(head + 1, [])
    log._index(rl.authenticated_prefix(log.key, log.local.frames(), materialize=False))
    log._uncertain, log._damaged = None, False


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
    def test_a_fence_stops_the_next_offsite_entry(self):
        from contextlib import contextmanager

        log = rl.RecoveryLog(KEY, self.local, self.off)
        log.append(op(), flush=False)
        log.append(op(), flush=False)

        @contextmanager
        def admit():
            if self.off.frames():
                raise RuntimeError("lost")
            yield

        self.local.while_serving = admit
        with self.assertRaisesRegex(RuntimeError, "lost"):
            log.flush_pending()
        self.assertEqual(self.off.frames(), self.local.frames()[:1])
        self.assertEqual(log.pending, [2])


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

    def test_p70r_reconnect_requires_the_serving_right_for_local_replacement(self):
        log = rl.RecoveryLog(KEY, self.local, self.off)
        entry = log.append(op())
        self.tear_local(0)
        with mock.patch.object(self.local, "while_serving", side_effect=UpmsError("fenced")):
            with self.assertRaises(UpmsError) as error:
                log.reconcile_offsite(self.off)
        self.assertEqual(error.exception.code, "fenced")
        self.assertEqual(self.local.raw(), b"")
        self.assertEqual(self.off.raw(), entry.framed)
        log.reconcile_offsite(self.off)
        self.assertEqual(self.local.raw(), entry.framed)

    def test_conflicting_entries_are_not_reconciled(self):
        e1 = rl.frame(KEY, {**op(), "position": 1, "previous_digest": rl.GENESIS})
        e1b = rl.frame(KEY, {**op(), "position": 1, "previous_digest": rl.GENESIS,
                             "replayable_state": {"unit": "other"}})
        self.local.append(1, e1.framed)
        self.off.append(1, e1b.framed)
        with self.assertRaises(rl.PositionConflict):
            rl.reconcile(KEY, self.local, self.off)

    def test_p70r_an_authenticated_frame_beyond_a_break_is_never_discarded(self):
        first, second = self.two()
        third = rl.frame(KEY, {**op(), "position": 3, "previous_digest": second.digest})
        broken = lambda entry: entry.framed[:-1] + bytes([entry.framed[-1] ^ 1])
        damaged = broken(first) + broken(second) + third.framed     # neither copy has what stands before the third
        Path(self.local.path).write_bytes(damaged)
        Path(self.off.path).write_bytes(first.framed)
        with self.assertRaises(rl.PositionConflict):
            rl.reconcile(KEY, self.local, self.off)
        self.assertEqual(self.local.raw(), damaged)
        self.assertEqual(self.off.raw(), first.framed)

    def test_rb70_what_either_copy_holds_is_the_log(self):
        """D4 §14.2: an entry exists if a complete, authenticated copy of it is present in either copy."""
        log = rl.RecoveryLog(KEY, self.local, self.off)
        entries = [log.append(op()).framed for _ in range(5)]
        broken = lambda framed: framed[:40] + bytes([framed[40] ^ 1]) + framed[41:]
        whole = b"".join(entries)
        for case, here, there in (
                ("written behind the damage while the other copy was away", {2}, {4}),
                ("damage in each", {1}, {3}), ("damage in the other", {4}, {0, 2})):
            for local, other in ((here, there), (there, here)):
                with self.subTest(case, local=local):
                    for copy, bad in ((self.local, local), (self.off, other)):
                        Path(copy.path).write_bytes(b"".join(broken(e) if i in bad else e for i, e in enumerate(entries)))
                    self.assertEqual(rl.reconcile(KEY, self.local, self.off).head, 5)
                    self.assertEqual((self.local.raw(), self.off.raw()), (whole, whole))
        Path(self.local.path).write_bytes(b"".join(broken(e) if i == 2 else e for i, e in enumerate(entries)))
        Path(self.off.path).write_bytes(b"".join(entries[:4]))
        self.assertEqual(rl.reconcile(KEY, self.local, self.off).copied_to_offsite, [5])
        self.assertEqual((self.local.raw(), self.off.raw()), (whole, whole))

    def test_writer_refuses_unreconciled_local_log(self):
        self.two()
        with open(self.local.path, "ab") as f:
            f.write(rl.frame(b"z" * 32, {**op(), "position": 3, "previous_digest": rl.GENESIS}).framed)
        with self.assertRaises(rl.LogError):
            rl.RecoveryLog(KEY, self.local, self.off)


class Time(Base):
    def test_p55e_U2_an_entry_is_admitted_after_the_last_wait_before_its_first_byte(self):
        """D4 §15 (Amendment 15): "admission requires its own still-live check" at the boundary that accepts. The writer
        reads its file, opens it and enters its fence first. Late, no byte is written, no append is uncertain and the
        same entry is accepted anew. A decision and the copy to the other place state what happened: no time ends them."""
        now, cache = [0.0], crypto.KeyCache(clock=lambda: now[0])
        part = {"kind": rl.PART_KIND, "operation": "0" * 26, "number": 0, "piece": "YQ==", "time": "2026-12-26T00:00:00Z"}
        log = rl.RecoveryLog(KEY, self.local, self.off)

        def waits(owner, name, seconds):
            call, first = getattr(owner, name), [seconds]

            def slow(*args):
                now[0] += first.pop() if first else 0
                return call(*args)
            return mock.patch.object(owner, name, slow)

        @contextmanager
        def fence():
            now[0] += 60 * (where == "fence")
            yield

        for number, body in enumerate((part, op(), op("restriction_tag"))):
            for where in ("read", "fence"):
                held, head = self.local.raw(), log.head
                with self.subTest(number=number, where=where), cache.attempt(crypto.Attempt(cache.clock)) as work:
                    work.check()
                    with waits(self.local, "raw", 60 * (where == "read")), \
                            mock.patch.object(self.local, "while_serving", fence):
                        with self.assertRaises(UpmsError) as late:
                            log.append(body, flush=False)
                    self.assertEqual(late.exception.to_dict(), {"error": "payload_unavailable", "reason": "key_deadline"})
                    self.assertEqual((self.local.raw(), log.head, log._uncertain), (held, head, None))
            with cache.attempt(crypto.Attempt(cache.clock)) as work:
                work.check()
                entry = log.append(body, flush=False)
                now[0] += 60
                try:
                    if number:
                        log.append({"kind": "commit", "decides": entry.position, "time": "t", "canonical_position": 9,
                                    "result_ref": "r"}, flush=False)
                    log.flush_pending()
                except UpmsError as error:
                    self.fail(f"the time of the work ended a record of what happened: {error.to_dict()}")
            self.assertEqual(self.local.raw(), self.off.raw())


class Known(Base):
    """D4 §14.2 (a)-(c) (F-B40-02): a running writer keeps what it has seen."""

    def setUp(self):
        super().setUp()
        self.log = rl.RecoveryLog(KEY, self.local, self.off)
        self.log.append(op())

    def torn(self, body):
        """The append of ``body`` fails and leaves a complete frame with a wrong byte."""
        def damaged(position, framed):
            with open(self.local.path, "ab") as file:
                file.write(framed[:-1] + bytes([framed[-1] ^ 1]))
            raise local_fault()
        with mock.patch.object(self.local, "append", damaged), self.assertRaises((rl.CopyUnavailable, rl.LogError)):
            self.log.append(body)
        self.assertEqual(len(self.local.frames()), self.log.head + 1)

    def test_a_complete_damaged_frame_reserves_its_identity_until_the_start(self):
        body = op(request_binding={"principal": "p", "request_ref": "2" * 64, "request_digest": "1" * 64})
        self.torn(body)
        for call in (self.log.settle, lambda: self.log.pending_position("p", "2" * 64), lambda: self.log.append(op())):
            with self.assertRaises((rl.LogError, rl.CopyUnavailable)):
                call()
        rl.reconcile(KEY, self.local, self.off)
        self.assertEqual(rl.RecoveryLog(KEY, self.local, self.off).append(body).position, 2)

    def test_an_entry_that_no_copy_holds_stops_the_reconciliation_and_nothing_is_discarded(self):
        for uncertain in (False, True):
            with self.subTest(uncertain=uncertain):
                if uncertain:
                    self.setUp()
                    self.torn(op())
                with open(self.local.path, "wb") as file:
                    file.write(b"\x00\x00\x00\x04lost")
                os.truncate(self.off.path, 0)
                with self.assertRaises(rl.LogError):
                    self.log.reconcile_offsite(self.off)
                self.assertEqual((self.local.raw(), self.off.raw()), (b"\x00\x00\x00\x04lost", b""))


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
        with mock.patch("upms.recovery_log.os.write", return_value=0), self.assertRaises(rl.CopyUnavailable):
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
            with self.assertRaises(rl.CopyUnavailable):
                self.off.append(1, e1.framed)                  # bytes written, durability unknown
            self.off.append(1, e1.framed)                      # the retry finds them present...
        self.assertGreaterEqual(len(calls), 2)                 # ...and synchronizes before returning


class FailingFiles(Base):
    """F-B48-04 to -06: the log names a fault of its own files where it happens, and names no other fault."""

    def assert_typed(self, call):
        with self.assertRaises(rl.CopyUnavailable) as failed:
            call()
        self.assertEqual((failed.exception.copy, failed.exception.reason), ("local", "io_error"))
        self.assertEqual(failed.exception.to_dict(), {"error": "recovery_log_unavailable"})    # D4 §14.2: nothing is added
        self.assertEqual(rl.refusal(failed.exception).to_dict(),
                         {"error": "recovery_log_unavailable", "copy": "local", "reason": "io_error"})

    def test_p54l_each_failing_operation_of_the_local_files_is_typed(self):
        off = Unavailable(self.off)
        log = rl.RecoveryLog(KEY, self.local, off)
        with self.assertRaises(rl.CopyUnavailable) as away:
            log.append(op())
        self.assertEqual((away.exception.copy, away.exception.reason), ("offsite", "unreachable"))
        off.up, path = True, self.local.path
        reads = {"frames": self.local.frames, "raw": self.local.raw, "append": lambda: self.local.append(2, b""),
                 "replace": lambda: self.local.replace_from(1, []), "entry": lambda: log.entry(1), "entries": log.entries,
                 "flush": log.flush_pending, "index": lambda: rl.RecoveryLog(KEY, self.local, None),
                 "reconcile": lambda: rl.reconcile(KEY, self.local, None)}
        syncs = {"sync": self.local.sync, "open": lambda: rl.FileLogCopy(path),
                 "open_local": lambda: rl.FileLogCopy.open_local(path),
                 "append": lambda: self.local.append(1, self.local.frames()[0]),
                 "replace": lambda: self.local.replace_from(1, self.local.frames())}
        for name, call in reads.items():
            with self.subTest("read", call=name), failing_open():
                self.assert_typed(call)
        for name, call in syncs.items():
            with self.subTest("fsync", call=name), \
                    mock.patch.object(rl.os, "fsync", side_effect=OSError(5, "raw diagnostic", "/raw/path")):
                self.assert_typed(call)
        for step in ("read", "close"):                      # after the opening (the close: F-B59-02)
            for name in ("frames", "raw", "entry", "entries", "flush"):
                with self.subTest(step, call=name), failing_file(step):
                    self.assert_typed(reads[name])
        self.assertEqual(log.pending, [1])
        log.flush_pending()
        self.assertEqual((log.pending, self.off.raw()), ([], self.local.raw()))

    def test_p54m_an_append_names_each_step_on_its_own_file_and_no_fault_of_its_guard(self):
        """F-B55-05: the guard of the serving session runs between the opening of the file and the write."""
        fault = OSError(5, "raw diagnostic", "/raw/path")
        framed = rl.frame(KEY, {**op(), "position": 1, "previous_digest": rl.GENESIS}).framed
        for step in ("open", "ftruncate", "lseek", "write", "fsync", "close"):
            with self.subTest(step), (
                    failing_open() if step == "open" else failing_file(step, written=True) if step == "close" else
                    mock.patch.object(rl.os, step, side_effect=fault)):
                self.assert_typed(lambda: self.local.append(1, framed))
            os.truncate(self.local.path, 0)

        @contextmanager
        def refusing():
            raise fault
            yield

        self.local.while_serving = refusing
        for step in (None, "close"):         # a close that fails as well comes second (F-B59-02)
            with self.subTest(step=step), failing_file(step, written=True):
                with self.assertRaises(OSError) as failed:
                    self.local.append(1, framed)
                self.assertIs(failed.exception, fault)
        self.assertEqual(self.local.raw(), b"")

    def test_p54x_a_chain_that_breaks_off_before_the_head_is_damage_and_no_shorter_log(self):
        """F-B59-03: each reader of the whole log asks here. The refusal is the one that §18 has for a log."""
        log = rl.RecoveryLog(KEY, self.local, None)
        for _ in range(3):
            log.append(op())
        whole = self.local.raw()
        for at in (len(whole) // 2, len(whole) - 1):
            with self.subTest(at=at):
                Path(self.local.path).write_bytes(whole[:at] + bytes([whole[at] ^ 1]) + whole[at + 1:])
                with self.assertRaises(UpmsError) as damaged:
                    log.entries()
                self.assertEqual(damaged.exception.to_dict(),
                                 {"error": "recovery_log_unavailable", "reason": "invalid_chain"})
        Path(self.local.path).write_bytes(whole)
        self.assertEqual([e.position for e in log.entries()], [1, 2, 3])

    def test_p70_what_follows_the_head_is_a_torn_append_or_damage_for_every_reader(self):
        """F-B62-01, D4 §14.2 (b). The running log, its start and the restore agree on the same bytes."""
        from upms import restore

        log = rl.RecoveryLog(KEY, self.local, self.off)
        whole = b"".join(log.append(op()).framed for _ in range(2))
        path = Path(self.local.path)
        for rest in (b"\x00", b"\x00\x00\x00\x10only a part"):
            with self.subTest(torn=rest):
                path.write_bytes(whole + rest)
                self.assertEqual([e.position for e in log.entries()], [1, 2])
                self.assertEqual(len(restore._chain(KEY, path.read_bytes(), torn_tail_allowed=True)), 2)
                with self.assertRaises(restore.DamagedLog):
                    restore._chain(KEY, path.read_bytes(), torn_tail_allowed=False)
        for rest in (b"\xff\xff\xff\xff", b"\xff\xff\xff\xffmore", b"\x00\x00\x00\x01x" + b"m" * 32):
            with self.subTest(damage=rest):
                path.write_bytes(whole + rest)
                for reader in (log.entries, lambda: rl.RecoveryLog(KEY, self.local, None),
                               lambda: restore._chain(KEY, path.read_bytes(), torn_tail_allowed=True)):
                    with self.assertRaises(UpmsError) as damaged:
                        reader()
                    self.assertEqual(damaged.exception.code, "recovery_log_unavailable")
                self.assertEqual(path.read_bytes(), whole + rest)

    def test_p70_nothing_is_written_after_proved_damage_until_the_log_is_whole(self):
        """F-B62-01: the append itself would only see that the frames count right."""
        off = Unavailable(self.off)
        off.up = True
        log = rl.RecoveryLog(KEY, self.local, off)
        for _ in range(2):
            log.append(op())
        off.up = False
        with self.assertRaises(rl.CopyUnavailable):
            log.append(op())
        off.up, path, whole = True, Path(self.local.path), self.local.raw()
        at = len(self.local.frames()[0]) - 1
        damaged = whole[:at] + bytes([whole[at] ^ 1]) + whole[at + 1:]
        path.write_bytes(damaged)
        for reader in (log.entries, lambda: log.entry(1)):
            with self.subTest(reader=reader):
                with self.assertRaises(rl.LogError):
                    reader()
                for write in (lambda: log.append(op()), log.flush_pending):
                    with self.assertRaises(rl.LogError):
                        write()
                self.assertEqual((path.read_bytes(), len(self.off.frames())), (damaged, 2))
        path.write_bytes(whole)
        self.assertEqual(log.append(op()).position, 4)
        self.assertEqual(self.off.raw(), self.local.raw())

    def test_RP73_nothing_is_written_behind_a_last_entry_that_no_longer_reads_well(self):
        """F-RP73-02, D4 §14.2: the append itself finds it, before anyone has read the log. Without a second copy no
        start could read what stands behind it, and the change would have been acknowledged."""
        for offsite in (None, self.off):
            with self.subTest(copies=1 if offsite is None else 2):
                log = rl.RecoveryLog(KEY, self.local, offsite)
                log.append(op())
                good = self.local.raw()
                damaged = good[:-1] + bytes([good[-1] ^ 1])
                Path(self.local.path).write_bytes(damaged)
                with self.assertRaises(rl.LogError) as stopped:
                    log.append(op(), flush=False)
                self.assertEqual(stopped.exception.fields["reason"], "invalid_chain")
                self.assertEqual((self.local.raw(), log.repair_needed), (damaged, True))
                Path(self.local.path).write_bytes(good)

    def test_p70_a_settlement_writes_only_as_long_as_a_writer_may(self):
        """F-B62-11, D4 §5.4: a torn append is cut away under the same guard as an append."""
        log = rl.RecoveryLog(KEY, self.local, None)
        log.append(op())

        def torn(position, framed):
            with open(self.local.path, "ab") as file:
                file.write(framed[:-1])
            raise local_fault()

        with mock.patch.object(self.local, "append", torn), mock.patch.object(self.local, "raw", side_effect=local_fault()), \
                self.assertRaises(rl.CopyUnavailable):
            log.append(op())
        left = self.local.raw()
        with mock.patch.object(self.local, "while_serving", side_effect=UpmsError("fenced")), \
                self.assertRaises(UpmsError) as refused:
            log.settle()
        self.assertEqual((refused.exception.code, self.local.raw()), ("fenced", left))
        log.settle()
        self.assertEqual((len(self.local.raw()) < len(left), log.append(op()).position), (True, 2))

    def test_p54m_damage_that_the_off_site_copy_sends_is_named_there(self):
        """F-B55-05. The owner's diagnosis names the copy that is damaged; the local one is whole."""
        from upms import replica_log

        too_long = replica_log._HEADER.pack(0, replica_log._MAX_FRAME + 1)
        client = replica_log.LogClient("fixture")
        with mock.patch.object(client, "_connect"), mock.patch.object(replica_log, "send_frame"), \
                mock.patch.object(replica_log, "_receive", side_effect=[b"K", too_long]), \
                self.assertRaises(rl.LogError) as failed:
            client.frames()
        self.assertEqual(rl.refusal(failed.exception).to_dict(),
                         {"error": "recovery_log_unavailable", "copy": "offsite", "reason": "invalid_chain"})

    def test_p54l_a_fault_beside_the_log_keeps_its_name(self):
        """A step that the log calls, or that runs between its own, may fail at another disk."""
        fault = OSError(5, "fixture payload disk")
        for point in ("log.before_local_append", "log.after_local_append", "log.before_offsite_send", "log.after_offsite_ack"):
            def hook(name, point=point):
                if name == point:
                    raise fault
            log = rl.RecoveryLog(KEY, self.local, self.off)
            log.hook = hook
            with self.subTest(point), self.assertRaises(OSError) as failed:
                log.append(op())
            self.assertIs(failed.exception, fault)

    def test_p54l_the_off_site_server_says_no_more_than_that_it_failed(self):
        """Its own copy is a file, too. The client learns by the missing answer that the copy is unavailable."""
        from upms import replica_log

        wire = mock.Mock()
        for command, fault in ((b"S", mock.patch.object(rl.os, "fsync", side_effect=OSError(5, "read failed"))),
                               (b"F", failing_open())):
            with self.subTest(command), fault, mock.patch.object(replica_log, "_receive", return_value=command):
                replica_log._Request(wire, None, SimpleNamespace(copy=self.off))
        self.assertEqual([sent.args for sent in wire.sendall.call_args_list], [(b"K",)])      # the sync before the read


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
                raise local_fault()      # ...but their durability is unknown

        with mock.patch.object(rl.FileLogCopy, "append", offsite_fsync_fails):
            with self.assertRaises(rl.CopyUnavailable):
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
            with self.assertRaises(rl.CopyUnavailable):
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
