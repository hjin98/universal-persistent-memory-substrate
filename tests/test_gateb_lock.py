"""Revision 7 exclusion and R13 observation/lifetime witnesses."""

import fcntl
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from upms import gateb_lock as lock
from upms.daemon import runtime_lock
from upms.errors import UpmsError


class LockHelper(unittest.TestCase):
    def setUp(self):
        self.addCleanup(os.umask, os.umask(0o022))
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (self.root / "run").mkdir()
        self.path = self.root / "run/upms-luks/lifecycle.lock"

    def owner(self):
        return lock.acquire(self.root, actor="O", mode="exclusive", blocking=False, fixture=True)

    def observer(self):
        return lock.acquire(self.root, actor="S", blocking=False, fixture=True)

    def test_W02_G02_same_file_shared_exclusive_and_mixed_protocol(self):
        with self.owner() as writer:
            with self.assertRaises(BlockingIOError), self.observer():
                self.fail("shared acquired while owner exclusive")
            self.assertEqual(writer.protocol, lock.PROTOCOL)
            with self.assertRaisesRegex(lock.LockUnavailable, "mixed"), lock.acquire(
                    self.root, protocol="other", fixture=True):
                self.fail("mixed protocol acquired")
        with self.observer() as reader:
            with self.observer() as nested:
                self.assertNotEqual(reader.identity, nested.identity)
            with self.assertRaises(BlockingIOError), self.owner():
                self.fail("exclusive acquired while supervisor shared")
        with self.owner() as writer_again:
            self.assertNotEqual(writer.identity, writer_again.identity)
        with self.assertRaisesRegex(lock.LockUnavailable, "ended"):
            reader.check()

    def test_W02_lifecycle_identity_changes_under_lock(self):
        with self.owner() as acquisition:
            self.path.rename(self.path.with_suffix(".old"))
            self.path.touch(mode=0o644)
            with self.assertRaisesRegex(lock.LockUnavailable, "changed"):
                acquisition.check()

    def test_W02_P09_descriptor_session_reacquisition_revalidates_path(self):
        directory = self.root / "pin"
        directory.mkdir()
        fd = os.open(directory, os.O_DIRECTORY)
        self.addCleanup(os.close, fd)
        pins = {"live": (directory, fd)}
        def topology(acquisition, role, pin):
            return True  # Even a permissive topology callback cannot waive path identity.
        with self.owner() as acquired, lock.descriptor_session(acquired, pins, topology) as session:
            prior = session.revalidate(acquired)
            self.assertGreater(prior, 0)
            path, duplicate = session.pins["live"]
            self.assertEqual(path, directory.relative_to(self.root))
            self.assertNotEqual(duplicate, fd)
            self.assertTrue(os.path.samestat(os.fstat(duplicate), os.fstat(fd)))
            with self.assertRaises(TypeError):
                session.pins["live"] = path, fd
        with self.observer() as acquired:
            with lock.descriptor_session(acquired, pins, topology) as session:
                first = session.revalidate(acquired)
                self.assertNotEqual(first, prior)
                with self.observer() as acquired_again:
                    self.assertEqual(session.revalidate(acquired_again), first)
                    directory.rename(directory.with_suffix(".old"))
                    directory.mkdir()
                    with self.assertRaisesRegex(lock.LockUnavailable, "no longer resolves"):
                        session.revalidate(acquired_again)
                with self.assertRaisesRegex(lock.LockUnavailable, "ended"):
                    session.revalidate(acquired)

    def test_W10a_RB02_owner_reads_provisioned_supervisor_ledger_mode(self):
        path = self.root / "ledger-slot" / "ledger.json"
        path.parent.mkdir(mode=0o700)
        path.write_bytes(b"{}")
        path.chmod(0o600)
        with self.owner() as acquired:
            self.assertEqual(lock.read_supervisor_file(acquired, path, os.getuid()), b"{}")
            path.chmod(0o622)
            with self.assertRaisesRegex(lock.LockUnavailable, "untrusted external ledger"):
                lock.read_supervisor_file(acquired, path, os.getuid())
            path.rename(path.with_suffix(".old"))
            path.symlink_to(path.with_suffix(".old"))
            with self.assertRaises(OSError):
                lock.read_supervisor_file(acquired, path, os.getuid())
        with self.observer() as acquired:
            with self.assertRaisesRegex(lock.LockUnavailable, "owner lifecycle acquisition required"):
                lock.read_supervisor_file(acquired, path, os.getuid())

    def test_O_private_publication_custody_and_shared_absence(self):
        directory = self.root / "etc/upms-luks.d"
        directory.mkdir(parents=True)
        journal = directory / lock.OWNER_PUBLICATION
        with self.owner() as acquired:
            lock.check_owner_publication(acquired, directory)
            journal.write_bytes(b"private")
            journal.chmod(0o600)
            self.assertEqual(lock.read_owner_file(acquired, journal, mode=0o600), b"private")
            info = journal.stat()
            fstat = os.fstat

            def different_owner(fd):
                observed = fstat(fd)
                if (observed.st_dev, observed.st_ino) != (info.st_dev, info.st_ino):
                    return observed
                return SimpleNamespace(st_mode=observed.st_mode, st_nlink=observed.st_nlink,
                                       st_uid=observed.st_uid + 1)

            with patch.object(lock.os, "fstat", side_effect=different_owner):
                with self.assertRaisesRegex(lock.LockUnavailable, "untrusted owner file"):
                    lock.read_owner_file(acquired, journal, mode=0o600)
        journal.unlink()
        journal.symlink_to(directory / "absent")
        with self.observer() as acquired:
            with self.assertRaisesRegex(lock.LockUnavailable, "owner publication unresolved"):
                lock.check_owner_publication(acquired, directory)

    def test_G01_G02_W10a_installed_switch_is_fail_closed(self):
        path = self.root / "etc/upms-luks.d/gate-b-enable"
        path.parent.mkdir(parents=True)
        with self.owner() as acquired:
            self.assertFalse(lock.read_gate_b_switch(acquired))
            for body in (b"disabled\n", b"enabled", b"enabled\n\n", b" enabled\n"):
                path.write_bytes(body)
                self.assertFalse(lock.read_gate_b_switch(acquired))
            path.write_bytes(b"enabled\n")
            path.chmod(0o644)
            self.assertTrue(lock.read_gate_b_switch(acquired))
            path.chmod(0o664)
            self.assertFalse(lock.read_gate_b_switch(acquired))
            path.rename(path.with_suffix(".old"))
            path.symlink_to(path.with_suffix(".old"))
            self.assertFalse(lock.read_gate_b_switch(acquired))
        self.assertFalse(lock.read_gate_b_switch(acquired))

    def test_W02_endpoint_existing_cutover_then_lease(self):
        endpoint = self.root / "endpoint" / "socket"
        def acquire(scope):
            return lock.acquire(endpoint.parent, endpoint, actor="S", mode="exclusive", scope=scope)
        with acquire(".cutover"), acquire(".lease") as lease:
            with os.fdopen(os.open(str(endpoint) + ".lease", os.O_RDONLY), "rb") as competing:
                with self.assertRaises(BlockingIOError):
                    fcntl.flock(competing, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.assertEqual(lease.target, endpoint.with_suffix(".lease"))

    def test_daemon_maps_untrusted_endpoint_to_forbidden(self):
        endpoint = self.root / "endpoint"
        elsewhere = self.root / "elsewhere"
        elsewhere.mkdir(mode=0o700)
        endpoint.symlink_to(elsewhere, target_is_directory=True)
        cfg = SimpleNamespace(socket=str(endpoint / "socket"))
        def assert_forbidden():
            with self.assertRaises(UpmsError) as caught, runtime_lock(cfg):
                self.fail("untrusted endpoint acquired")
            self.assertEqual(caught.exception.code, "forbidden")
            self.assertEqual(caught.exception.fields["reason"], "runtime_directory")
        assert_forbidden()
        self.assertFalse((elsewhere / "socket.lease").exists())
        endpoint.unlink()
        endpoint.mkdir(mode=0o700)
        lockfile = endpoint / "socket.lease"
        lockfile.touch(mode=0o644)
        assert_forbidden()
        lockfile.chmod(0o600)
        alias = lockfile.with_name("alias")
        os.link(lockfile, alias)
        assert_forbidden()
        alias.unlink()
        with patch.object(lock._Acquisition, "_legacy_child_fd",
                          side_effect=lock.LockUnavailable("lock changed while acquired")):
            assert_forbidden()
        with runtime_lock(cfg) as fd:
            self.assertFalse(os.get_inheritable(fd))
