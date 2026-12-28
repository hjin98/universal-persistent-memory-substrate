"""The payload object store (D4 §8.2 steps 4-7, §3.2 directory modes)."""
from __future__ import annotations

import errno
import hashlib
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest import mock

from upms import crypto, instance_layout, objectstore
from upms.errors import UpmsError
from upms.ids import new_id
from upms.objectstore import ObjectConflict, ObjectStore, ObjectUnavailable


class RestorePayloads(unittest.TestCase):
    """D4 §§14.4, 15–16 and core §§12.4, 13. A private load needs durable, verified sealed payloads."""

    def setUp(self):
        self.work = self.enterContext(tempfile.TemporaryDirectory(prefix="p101"))
        self.run_id = new_id()
        self.sealed = b"sealed archive fixture bytes"
        self.digest = hashlib.sha256(self.sealed).hexdigest()
        self.refs = [(prefix + "a" * 23, self.digest, self.run_id) for prefix in ("aaa", "aab", "aac", "bba")]

    def store(self, name):
        store = ObjectStore(os.path.join(self.work, name))
        self.addCleanup(store.close)
        return store

    def read(self, unit, digest):
        return self.sealed

    def complete(self, store):
        self.assertEqual(store.restore_payloads(self.refs, self.read), len(self.refs))
        self.assertEqual(store.recovery_inventory(), {unit for unit, _, _ in self.refs})
        for unit, digest, _ in self.refs:
            self.assertEqual(store.get(unit, digest), self.sealed)

    def test_W123_mirror_mark_survives_device_renumbering_and_a_reopen(self):
        store = self.store("mirror")
        self.complete(store)
        with ThreadPoolExecutor(max_workers=2) as pool:
            original, concurrent = pool.map(lambda _: store.custody_locator(), range(2))
        self.assertEqual(concurrent, original)
        reopened = self.store("mirror")
        self.assertEqual(reopened.custody_locator(), original)
        stater, fstater = os.stat, os.fstat
        inodes = {fstater(fd).st_ino for fd in (store._objects, store._staging)}

        def renumber(info):
            if info.st_ino not in inodes:
                return info
            fields = list(info)
            fields[stat.ST_DEV] += 1
            return os.stat_result(fields)

        with (mock.patch.object(os, "stat", side_effect=lambda *a, **kw: renumber(stater(*a, **kw))),
              mock.patch.object(os, "fstat", side_effect=lambda *a: renumber(fstater(*a)))):
            self.assertEqual(reopened.custody_locator(), original, "W-123 keeps the same mirror across renumbering")

        different = self.store("copied")
        os.setxattr(different._staging, "user.upms.replica_custody", original[0].encode())
        self.assertNotEqual(different.custody_locator(), original, "copied metadata alone cannot transfer proof")

    def test_W123_a_former_mirror_passes_the_pinned_live_inventory(self):
        store = self.store("inventory")
        self.complete(store)
        pinned = store.custody_locator()
        store.expire_staged()
        store.purge({self.refs[0][0]})
        self.assertEqual(store.recovery_inventory(), {unit for unit, _, _ in self.refs[1:]})
        self.assertEqual(store.custody_locator(), pinned)
        fd = os.open(store.root, os.O_RDONLY | os.O_DIRECTORY)
        try:
            self.assertEqual(set(os.listdir(fd)), {"objects", "staging"})
            instance_layout._check_objects(fd, set(os.listdir(fd)))
        finally:
            os.close(fd)
        os.setxattr(store._staging, "user.upms.replica_custody", b"unrecognized bytes")
        with self.assertRaisesRegex(OSError, "invalid replica custody mark"):
            store.custody_locator()

    def test_p101_batch_durability_and_bound(self):
        """Establish the parent, sync each file before its rename, then sync each bounded group of names."""
        store = self.store("bounds")
        suffixes = sorted(new_id()[2:] for _ in range(129))
        refs = [("aa" + suffix, self.digest, self.run_id) for suffix in suffixes]
        refs.append(self.refs[-1])
        syncs, batches, published = [], [], []
        replace = os.replace

        def sync(fd):
            name = Path(os.readlink(f"/proc/self/fd/{fd}")).name
            syncs.append(name)
            if len(name) == 2:
                batches.append((name, len(published)))
                published.clear()

        def rename(source, unit, **kwargs):
            self.assertIn("objects", syncs, "shard binding must be durable before publication")
            self.assertEqual(syncs[-1], source, "the newly written inode must be synced before rename")
            published.append(unit)
            return replace(source, unit, **kwargs)

        with mock.patch.object(os, "fsync", sync), mock.patch.object(os, "replace", rename):
            self.assertEqual(store.restore_payloads(refs, self.read), len(refs))
        self.assertEqual(batches, [("aa", 128), ("aa", 1), ("bb", 1)])
        self.assertEqual(syncs.count("objects"), 2)

    def test_p101_readback_is_required_before_and_after_rename(self):
        for point in ("temporary", "committed"):
            with self.subTest(point=point):
                store = self.store(point)
                unit = self.refs[0][0]
                read = objectstore._read_regular

                def corrupted(fd, name):
                    data = read(fd, name)
                    if (point == "temporary" and name == f".tmp.{unit}.restore"
                            or point == "committed" and name == unit):
                        return data + b"corrupted"
                    return data

                with mock.patch.object(objectstore, "_read_regular", corrupted):
                    with self.assertRaises(ObjectUnavailable) as refusal:
                        store.restore_payloads(self.refs, self.read)
                self.assertEqual(refusal.exception.reason, "digest_mismatch")
                self.assertEqual(store.exists(unit), point == "committed")

    def test_p101_failed_batch_never_advances_and_a_fresh_restore_succeeds(self):
        for point in ("write", "space", "file_sync", "rename", "shard_sync", "parent_sync"):
            with self.subTest(point=point):
                store = self.store(point)
                unit = self.refs[1][0]
                error = OSError(errno.ENOSPC if point == "space" else errno.EIO, point)
                calls, reads = [], []
                write, sync, replace = objectstore._write_all, os.fsync, os.replace

                def before(action, name):
                    self.assertFalse(calls, "the failed batch performed another write or sync")
                    if ((point in ("write", "space", "file_sync") and unit in name and
                         action == ("file_sync" if point == "file_sync" else "write"))
                            or (point, name) in (("rename", unit), ("shard_sync", "aa"), ("parent_sync", "objects"))
                            and action == point):
                        calls.append(action)
                        raise error

                def writing(fd, data):
                    if point in ("write", "space") and unit in os.readlink(f"/proc/self/fd/{fd}"):
                        os.write(fd, data[:1])
                    before("write", os.readlink(f"/proc/self/fd/{fd}"))
                    return write(fd, data)

                def syncing(fd):
                    name = Path(os.readlink(f"/proc/self/fd/{fd}")).name
                    kind = {"objects": "parent_sync", "aa": "shard_sync"}.get(name, "file_sync")
                    before(kind, name)
                    return sync(fd)

                def renaming(source, name, **kwargs):
                    before("rename", name)
                    return replace(source, name, **kwargs)

                def reading(name, digest):
                    reads.append(name)
                    return self.read(name, digest)

                with (mock.patch.object(objectstore, "_write_all", writing),
                      mock.patch.object(os, "fsync", syncing), mock.patch.object(os, "replace", renaming)):
                    with self.assertRaises(OSError) as refused:
                        store.restore_payloads(self.refs, reading)
                self.assertIs(refused.exception, error)
                self.assertNotIn(self.refs[-1][0], reads)
                self.complete(self.store(point + "-retry"))

    def test_p101_conflicting_existing_name_is_refused(self):
        store = self.store("conflict")
        self.complete(store)
        unit, _, run = self.refs[0]
        other = b"different sealed bytes"
        other_digest = hashlib.sha256(other).hexdigest()
        with self.assertRaises(ObjectConflict):
            store.restore_payloads([(unit, other_digest, run)], lambda *_: other)
        self.assertEqual(store.get(unit, self.digest), self.sealed)

    def test_p101_killed_writer_can_be_replaced_twice(self):
        child = """
import ast, os, signal, sys
from pathlib import Path
from upms import objectstore

root, point, refs, data = sys.argv[1:]
refs, data = ast.literal_eval(refs), ast.literal_eval(data)
store = objectstore.ObjectStore(root)
unit = refs[1][0]
sync, write, replace, read = os.fsync, objectstore._write_all, os.replace, objectstore._read_regular
published = set()

def stop():
    os.kill(os.getpid(), signal.SIGKILL)

def writing(fd, data):
    if point == "write" and unit in os.readlink(f"/proc/self/fd/{fd}"):
        os.write(fd, data[:1])
        stop()
    return write(fd, data)

def syncing(fd):
    sync(fd)
    name = Path(os.readlink(f"/proc/self/fd/{fd}")).name
    if point == "file_sync" and unit in name or (point, name) in (("shard_sync", "aa"), ("parent_sync", "objects")):
        stop()

def checking(fd, name):
    data = read(fd, name)
    if ((point, name) == ("temp_check", f".tmp.{unit}.restore")
            or (point, name) == ("final_check", unit) and name in published):
        stop()
    return data

def renaming(source, name, **kwargs):
    replace(source, name, **kwargs)
    published.add(name)
    if point == "rename" and name == unit:
        stop()

os.fsync, objectstore._write_all, os.replace, objectstore._read_regular = syncing, writing, renaming, checking
store.restore_payloads(refs, lambda *_: data)
"""
        for point in ("parent_sync", "write", "file_sync", "temp_check", "rename", "shard_sync", "final_check"):
            with self.subTest(point=point):
                store = self.store(point)
                for _ in range(2):
                    result = subprocess.run([sys.executable, "-c", child, store.root, point,
                                             repr(self.refs), repr(self.sealed)], capture_output=True, timeout=20)
                    self.assertEqual(result.returncode, -signal.SIGKILL, result.stderr.decode())
                    for unit, digest, _ in self.refs:
                        if store.exists(unit):
                            self.assertEqual(store.get(unit, digest), self.sealed)
                for _ in range(2):
                    old_inodes = {unit: os.stat(store._committed_path(unit)).st_ino
                                  for unit, _, _ in self.refs if store.exists(unit)}
                    self.complete(store)
                    for unit, inode in old_inodes.items():
                        self.assertNotEqual(os.stat(store._committed_path(unit)).st_ino, inode,
                                            "retry must write a fresh inode from the verified source")


class Store(unittest.TestCase):
    def setUp(self):
        self.now = [1_000_000.0]
        self.root = os.path.join(tempfile.mkdtemp(prefix="upmsobj"), "store")
        self.s = ObjectStore(self.root, clock=lambda: self.now[0])

    def test_a_removal_beside_other_looks_leaves_nothing_and_a_look_misses_nothing(self):
        """D4 §12.6, F-RP111-03: threads that list one directory do not take names from each other."""
        kept = [self.s.stage(new_id(), new_id(), b"kept") for _ in range(100)][50]
        stop, missed, left = threading.Event(), [], []

        def look():
            while not stop.is_set():
                if self.s.find_staged(kept.run_id, kept.unit, kept.digest) is None:
                    missed.append(kept.unit)

        with ThreadPoolExecutor(2) as pool:
            looks = [pool.submit(look) for _ in range(2)]
            try:
                for _ in range(200):
                    staged = self.s.stage(new_id(), new_id(), b"purged")
                    self.s.remove_staged({staged.unit})
                    if os.path.lexists(os.path.join(self.s.staging, staged.name)):
                        left.append(staged.unit)
            finally:
                stop.set()
            for done in looks:
                done.result()
        self.assertEqual((left, missed), ([], []))

    def test_modes(self):
        for d in (self.root, self.s.staging, self.s.objects):
            self.assertEqual(stat.S_IMODE(os.stat(d).st_mode), 0o700)
        st = self.s.stage(new_id(), new_id(), b"ct")
        self.assertEqual(stat.S_IMODE(os.stat(os.path.join(self.s.staging, st.name)).st_mode), 0o600)

    def test_stage_publish_get(self):
        unit = new_id()
        st = self.s.stage(new_id(), unit, b"ciphertext")
        with self.assertRaises(ObjectUnavailable):          # not readable before publish
            self.s.get(unit, st.digest)
        self.s.publish(st)
        self.assertEqual(self.s.get(unit, st.digest), b"ciphertext")
        self.assertFalse(os.path.exists(os.path.join(self.s.staging, st.name)))
        self.s.publish(st)                                  # an identical publish again is a no-op

    def test_p55c_U2_a_publication_is_accepted_only_in_the_time_of_what_it_holds(self):
        """D4 §15 (Amendment 15): late, the text has no committed name and its staged copy waits. Accepted in time, it
        is finished. A publication of bytes that no key of this work made has no time to pass."""
        now, link = [0.0], os.link
        cache = crypto.KeyCache(clock=lambda: now[0])

        def slow(*args, **options):
            now[0] += 60
            return link(*args, **options)

        for name, pause, expected in (("before", 60, False), ("after", 0, True), ("no key", 60, True)):
            unit = new_id()
            with self.subTest(name), cache.attempt() as attempt:
                if name != "no key":
                    attempt.check()
                staged = self.s.stage(new_id(), unit, b"sealed")
                now[0] += pause
                with mock.patch.object(os, "link", slow if name == "after" else link):
                    if expected:
                        self.s.publish(staged)
                    else:
                        with self.assertRaises(UpmsError) as late:
                            self.s.publish(staged)
                        self.assertEqual(late.exception.to_dict(),
                                         {"error": "payload_unavailable", "reason": "key_deadline"})
                self.assertEqual((self.s.exists(unit), os.path.exists(os.path.join(self.s.staging, staged.name))),
                                 (expected, not expected))
            self.s.publish(staged)                          # an authorized retry
            self.assertEqual(self.s.get(unit, staged.digest), b"sealed")

    def test_p55e_U2_a_staged_copy_is_admitted_after_its_name_is_open(self):
        """D4 §15 (Amendment 15): the opening of the name is the last wait before the first byte. Late, no name stays."""
        now, opened = [0.0], os.open

        def slow(*args, **options):
            now[0] += seconds
            return opened(*args, **options)

        for seconds in (59, 60):
            with self.subTest(seconds=seconds), crypto.KeyCache(clock=lambda: now[0]).attempt() as attempt:
                attempt.check()
                with mock.patch.object(os, "open", slow):
                    if seconds < 60:
                        staged = self.s.stage(new_id(), new_id(), b"sealed")
                    else:
                        with self.assertRaises(UpmsError) as late:
                            self.s.stage(new_id(), new_id(), b"sealed")
                        self.assertEqual(late.exception.to_dict(),
                                         {"error": "payload_unavailable", "reason": "key_deadline"})
                self.assertEqual(os.listdir(self.s.staging), [staged.name])

    def test_p55c_a_late_repair_leaves_the_object_as_it_is(self):
        now, unit = [0.0], new_id()
        staged = self.s.stage(new_id(), unit, b"good")
        self.s.publish(staged)
        with open(self.s._committed_path(unit), "wb") as f:
            f.write(b"evil")
        with crypto.KeyCache(clock=lambda: now[0]).attempt() as attempt:
            attempt.check()
            now[0] = 60.0
            with mock.patch.object(os, "link", side_effect=FileExistsError), \
                    mock.patch.object(crypto, "admit", side_effect=[None, UpmsError("payload_unavailable")]), \
                    self.assertRaises(UpmsError):
                self.s.put(unit, staged.digest, b"good", repair=True)
        with open(self.s._committed_path(unit), "rb") as f:
            self.assertEqual(f.read(), b"evil")

    def test_put_if_absent(self):
        unit = new_id()
        self.s.publish(self.s.stage(new_id(), unit, b"first"))
        with self.assertRaises(ObjectConflict):
            self.s.publish(self.s.stage(new_id(), unit, b"second"))
        self.assertEqual(self.s.get(unit, hashlib.sha256(b"first").hexdigest()), b"first")

    def test_verified_reads(self):
        unit = new_id()
        st = self.s.stage(new_id(), unit, b"good")
        self.s.publish(st)
        with open(self.s._committed_path(unit), "wb") as f:
            f.write(b"evil")
        with self.assertRaises(ObjectUnavailable) as e:
            self.s.get(unit, st.digest)
        self.assertEqual(e.exception.reason, "digest_mismatch")
        self.assertTrue(self.s.remove(unit))
        with self.assertRaises(ObjectUnavailable) as e:
            self.s.get(unit, st.digest)
        self.assertEqual(e.exception.reason, "missing")

    def test_expiry_and_recovery(self):
        run, unit = new_id(), new_id()
        st = self.s.stage(run, unit, b"payload")
        self.assertEqual(self.s.find_staged(run, unit, st.digest), st)
        self.assertIsNone(self.s.find_staged(run, unit, "0" * 64))
        self.now[0] += 3599
        self.assertEqual(self.s.expire_staged(), [])
        self.now[0] += 1
        self.assertEqual(len(self.s.expire_staged()), 1)
        self.assertIsNone(self.s.find_staged(run, unit, st.digest))

    def test_p37r3_only_an_absent_staged_object_is_a_miss(self):
        """D4 §8.2 item 7 (F-B29-04): one that cannot be read is not lost. A second good one is still found."""
        run, unit = new_id(), new_id()
        first = self.s.stage(run, unit, b"payload")
        fails, read = {first.name: OSError(5, "input/output error")}, objectstore._read_regular

        def reading(fd, name):
            if name in fails:
                raise fails[name]
            return read(fd, name)

        with mock.patch.object(objectstore, "_read_regular", reading):
            with self.assertRaises(OSError):
                self.s.find_staged(run, unit, first.digest)
            fails[first.name] = FileNotFoundError(2, "gone since the listing")
            self.assertIsNone(self.s.find_staged(run, unit, first.digest))
            fails[first.name] = PermissionError(13, "denied")
            self.now[0] += 1
            second = self.s.stage(run, unit, b"payload")
            for order in ([first.name, second.name], [second.name, first.name]):    # a directory lists in any order
                with mock.patch.object(objectstore.os, "listdir", return_value=order):
                    self.assertEqual(self.s.find_staged(run, unit, first.digest), second)
        self.assertEqual(self.s.read_staged(first), b"payload")

    def test_p42_a_copy_of_the_same_second_gets_a_name_of_its_own(self):
        """D4 §8.2 item 7 (F-B33-05): the first one may be unreadable. Both belong to the same run and unit."""
        run, unit = new_id(), new_id()
        first, second = self.s.stage(run, unit, b"payload"), self.s.stage(run, unit, b"payload")
        self.assertNotEqual(first.name, second.name)
        self.assertEqual((second.run_id, second.unit, second.digest), (run, unit, first.digest))
        self.assertEqual([self.s.read_staged(copy) for copy in (first, second)], [b"payload"] * 2)

    def test_p42_a_repair_replaces_a_committed_file_that_cannot_be_read(self):
        """D4 §8.2 item 7 (F-B33-05): only the owner's repair does, with verified bytes. Another publication leaves it."""
        run, unit = new_id(), new_id()
        self.s.publish(self.s.stage(run, unit, b"payload"))
        broken = os.stat(self.s._committed_path(unit)).st_ino
        read = os.read

        def reading(fd, size):
            if os.fstat(fd).st_ino == broken:
                raise OSError(5, "input/output error")
            return read(fd, size)

        again = self.s.stage(run, unit, b"payload")
        with mock.patch.object(objectstore.os, "read", reading):
            with self.assertRaises(OSError):
                self.s.publish(again)
            self.assertEqual(os.stat(self.s._committed_path(unit)).st_ino, broken)
            self.s.put(unit, again.digest, b"payload", repair=True)
            self.assertEqual(self.s.get(unit, again.digest), b"payload")

    def test_p42r_a_store_that_is_replaced_during_a_write_is_not_the_one_that_is_acknowledged(self):
        """D4 §8.2 (F-GP42-03): the binding is checked again where the file gets its name."""
        staged, write = self.s.stage(new_id(), new_id(), b"payload"), objectstore._write_all

        def writing(fd, data):
            write(fd, data)
            os.rename(self.s.objects, self.s.objects + ".away")
            os.mkdir(self.s.objects, 0o700)

        with mock.patch.object(objectstore, "_write_all", writing), self.assertRaises(OSError):
            self.s.publish(staged)
        self.assertEqual([files for _, _, files in os.walk(self.s.objects + ".away") if files], [])

    def test_p42r2_replaced_store_or_shard_refuses_repair_and_durability_fast_paths(self):
        for cut in ("replacement", "already present", "consumed stage"):
            for folder in ("store", "shard"):
                with self.subTest(cut=cut, folder=folder), tempfile.TemporaryDirectory() as data:
                    store = ObjectStore(os.path.join(data, "store"))
                    self.addCleanup(store.close)
                    unit, run = new_id(), new_id()
                    original = b"wrong" if cut == "replacement" else b"payload"
                    first = store.stage(run, unit, original)
                    store.publish(first)
                    staged = first if cut == "consumed stage" else store.stage(run, unit, b"payload")
                    path = store.objects if folder == "store" else os.path.dirname(store._committed_path(unit))
                    check = store._check_existing

                    def detach(*args):
                        try:
                            return check(*args)
                        finally:
                            os.rename(path, path + ".away")
                            os.mkdir(path, 0o700)

                    with mock.patch.object(store, "_check_existing", detach), self.assertRaises(OSError):
                        if cut == "replacement":
                            store.put(unit, staged.digest, b"payload", repair=True)
                        else:
                            store.publish(staged)
                    if cut != "consumed stage":
                        self.assertEqual(store.read_staged(staged), b"payload")
                    if cut == "replacement":
                        old = (os.path.join(path + ".away", unit[:2], unit) if folder == "store" else
                               os.path.join(path + ".away", unit))
                        with open(old, "rb") as f:
                            self.assertEqual(f.read(), b"wrong")

    def test_staged_bytes_changed_before_publish_are_refused(self):          # F-I2-09
        unit = new_id()
        st = self.s.stage(new_id(), unit, b"bytes A")
        with open(os.path.join(self.s.staging, st.name), "r+b") as f:
            f.write(b"bytes B")
        with self.assertRaises(ObjectUnavailable) as e:
            self.s.publish(st)
        self.assertEqual(e.exception.reason, "staged_object_changed")
        self.assertFalse(self.s.exists(unit))

    def test_staged_file_replaced_by_a_link_is_refused(self):                # F-I2-10
        unit = new_id()
        st = self.s.stage(new_id(), unit, b"payload")
        outside = os.path.join(tempfile.mkdtemp(), "outside")
        with open(outside, "wb") as f:
            f.write(b"payload")
        path = os.path.join(self.s.staging, st.name)
        os.unlink(path)
        os.symlink(outside, path)
        with self.assertRaises(OSError):
            self.s.publish(st)
        self.assertTrue(os.path.exists(outside))
        self.assertFalse(self.s.exists(unit))

    def test_handles_cannot_name_paths(self):                                 # F-I2-10
        from upms.objectstore import Staged
        outside = os.path.join(tempfile.mkdtemp(), "file")
        with open(outside, "wb") as f:
            f.write(b"x")
        forged = Staged("../../" + outside, new_id(), 1, hashlib.sha256(b"x").hexdigest(), 1)
        with self.assertRaises(ValueError):
            self.s.publish(forged)
        other = ObjectStore(os.path.join(tempfile.mkdtemp(), "other"))
        st = other.stage(new_id(), new_id(), b"elsewhere")
        with self.assertRaises(ObjectUnavailable):                            # not in this store
            self.s.publish(st)
        self.assertTrue(os.path.exists(outside))

    def test_only_the_stores_own_handles_are_published(self):              # F-I2-10
        from types import SimpleNamespace
        from upms.objectstore import Staged
        st = self.s.stage(new_id(), new_id(), b"payload")
        duck = SimpleNamespace(run_id=st.run_id, unit=st.unit, expiry=st.expiry, digest=st.digest,
                               size=st.size, name=st.name)
        with self.assertRaises(ValueError):
            self.s.publish(duck)
        with self.assertRaises(ValueError):
            self.s.publish(Staged(st.run_id, st.unit, -1, st.digest, st.size))
        self.s.publish(st)                                                     # the real handle works

    def test_interrupted_write_does_not_poison_the_name(self):            # F-I3-02
        from unittest import mock
        unit = new_id()
        st = self.s.stage(new_id(), unit, b"x" * 1000)
        real_write = os.write
        calls = []

        def failing(fd, data):
            calls.append(1)
            if len(calls) == 1:
                real_write(fd, bytes(data[:10]))
                raise OSError("disk full")
            return real_write(fd, data)

        with mock.patch("upms.objectstore.os.write", side_effect=failing):
            with self.assertRaises(OSError):
                self.s.publish(st)
        self.assertFalse(self.s.exists(unit))
        self.s.publish(st)                                                  # the retry completes
        self.assertEqual(self.s.get(unit, st.digest), b"x" * 1000)

    def test_retry_after_fsync_failure_synchronizes_the_object(self):     # F-I3-02
        from unittest import mock
        unit = new_id()
        st = self.s.stage(new_id(), unit, b"payload")
        real_fsync, synced = os.fsync, []

        def failing_dir_sync(fd):
            synced.append(fd)
            if self.s.exists(unit) and not getattr(failing_dir_sync, "done", False):
                failing_dir_sync.done = True                                # the first sync after the link
                raise OSError("fsync failed")
            return real_fsync(fd)

        with mock.patch("upms.objectstore.os.fsync", side_effect=failing_dir_sync):
            with self.assertRaises(OSError):
                self.s.publish(st)
        self.assertTrue(self.s.exists(unit))                                # linked, durability unknown
        inodes = []
        with mock.patch("upms.objectstore.os.fsync",
                        side_effect=lambda fd: (inodes.append(os.fstat(fd).st_ino), real_fsync(fd))):
            self.s.publish(st)
        committed = os.stat(self.s._committed_path(unit)).st_ino
        shard = os.stat(os.path.dirname(self.s._committed_path(unit))).st_ino
        self.assertIn(committed, inodes)                                    # the committed object itself
        self.assertIn(shard, inodes)                                        # and its directory

    def test_initialization_makes_its_directories_durable(self):          # F-I5-03
        from unittest import mock
        parent = tempfile.mkdtemp(prefix="upmsobj")
        root = os.path.join(parent, "fresh")
        real_fsync, inodes = os.fsync, []
        with mock.patch("upms.objectstore.os.fsync",
                        side_effect=lambda fd: (inodes.append(os.fstat(fd).st_ino), real_fsync(fd))):
            ObjectStore(root)
        self.assertIn(os.stat(parent).st_ino, inodes)        # the root's entry
        self.assertIn(os.stat(root).st_ino, inodes)          # the staging and objects entries

    def test_store_root_needs_an_existing_parent(self):                  # F-I6-02
        parent = tempfile.mkdtemp(prefix="upmsobj")
        with self.assertRaises(FileNotFoundError):
            ObjectStore(os.path.join(parent, "new", "store"))
        self.assertFalse(os.path.exists(os.path.join(parent, "new")))

    def test_two_publishers_of_one_staged_object(self):                  # F-I9-01
        import upms.objectstore as om
        from unittest import mock
        unit = new_id()
        st = self.s.stage(new_id(), unit, b"y" * 2000)
        real_link, real_write, state = os.link, om._write_all, {"inner": False}

        def b_fails_partway(fd, data):
            os.write(fd, bytes(data[:100]))
            raise OSError("B's write failed")

        def link_after_b(src, dst, **kw):
            if not state["inner"]:
                state["inner"] = True
                # Publisher B starts while A sits just before its link, and fails mid-write.
                with mock.patch.object(om, "_write_all", side_effect=b_fails_partway):
                    with self.assertRaises(OSError):
                        self.s.publish(st)
            return real_link(src, dst, **kw)

        with mock.patch("upms.objectstore.os.link", side_effect=link_after_b):
            self.s.publish(st)                                              # A completes its own file
        self.assertEqual(self.s.get(unit, st.digest), b"y" * 2000)
        self.s.publish(st)                                                  # a later retry is a no-op
        shard = os.path.dirname(self.s._committed_path(unit))
        self.assertEqual([n for n in os.listdir(shard) if n.startswith(".tmp.")], [])

    def test_names_are_identifiers(self):
        with self.assertRaises(ValueError):
            self.s.stage(new_id(), "../escape", b"x")
        with self.assertRaises(ValueError):
            self.s.get("../../etc/passwd", "0" * 64)
