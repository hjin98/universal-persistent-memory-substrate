"""Revision 7 exclusion and R13 observation/lifetime witnesses."""

import fcntl
import os
from pathlib import Path
import tempfile
import unittest

from upms import gateb_lock as lock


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
        def verify(acquisition, role, pin):
            return role == "live" and os.path.samestat(os.stat(directory), os.fstat(pin))
        with self.owner() as acquired, lock.descriptor_session(acquired, {"live": fd}, verify) as session:
            prior = session.revalidate(acquired)
            self.assertGreater(prior, 0)
        with self.observer() as acquired:
            with lock.descriptor_session(acquired, {"live": fd}, verify) as session:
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
