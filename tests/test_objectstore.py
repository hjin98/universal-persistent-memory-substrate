"""The payload object store (D4 §8.2 steps 4-7, §3.2 directory modes)."""
from __future__ import annotations

import hashlib
import os
import stat
import tempfile
import unittest

from upms.ids import new_id
from upms.objectstore import ObjectConflict, ObjectStore, ObjectUnavailable


class Store(unittest.TestCase):
    def setUp(self):
        self.now = [1_000_000.0]
        self.root = os.path.join(tempfile.mkdtemp(prefix="upmsobj"), "store")
        self.s = ObjectStore(self.root, clock=lambda: self.now[0])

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
