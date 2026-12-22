"""Small descriptor-level witnesses for the installed layout rules."""

from contextlib import contextmanager
from hashlib import sha256
import os
from pathlib import Path
import shutil
import stat
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from upms import daemon, instance_layout as layout, upgrade
from upms.errors import UpmsError


def check_managed_socket_parents(test, root, stage, refuse):
    with tempfile.TemporaryDirectory(prefix="e-", dir=root) as directory:
        external = Path(directory)
        alias = external / "in"
        alias.symlink_to(stage, target_is_directory=True)
        outward = stage / "out"
        outward.symlink_to(external, target_is_directory=True)
        try:
            stage_names, external_names = set(stage.iterdir()), set(external.iterdir())
            for case, socket in (
                ("direct", stage / "s"),
                ("missing parent", stage / "run/s"),
                ("resolved into stage", alias / "s"),
                ("written under stage", outward / "s"),
            ):
                with (test.subTest(socket_parent=case),
                      patch.object(daemon, "runtime_acquisition", wraps=daemon.runtime_acquisition) as acquire):
                    refuse(socket)
                    acquire.assert_not_called()
                    test.assertEqual(set(stage.iterdir()), stage_names)
                    test.assertEqual(set(external.iterdir()), external_names)
        finally:
            outward.unlink()


@contextmanager
def pin(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        yield fd
    finally:
        os.close(fd)


def put(path, data=b"fixture", mode=0o600):
    path.write_bytes(data)
    path.chmod(mode)


class LiveInventory(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.live = self.root / "live"
        self.pg = self.live / "pg"
        self.tokenizer = b"fixture tokenizer"
        self.enterContext(patch.object(layout, "TOKENIZER_SHA256", sha256(self.tokenizer).hexdigest()))

    def make_tree(self):
        self.live.mkdir(mode=0o700)
        for name in ("pg", "keys", "log", "credentials", "tokenizer", "archive-staging", "objects",
                     "objects/objects", "objects/staging", "objects/objects/aa", "objects/objects/bb"):
            (self.live / name).mkdir(mode=0o700)
        for name in layout._PG_DIRECTORIES:
            (self.pg / name).mkdir(mode=0o700)
        for name in ("PG_VERSION", "postgresql.conf", "pg_hba.conf"):
            put(self.pg / name)
        put(self.live / "keys/kms.json")
        put(self.live / "log/local.log")
        put(self.live / "credentials/cli.credential")
        put(self.live / "tokenizer/tokenizer.json", self.tokenizer)
        put(self.live / "objects/objects/aa" / ("a" * 26))
        put(self.live / "objects/staging" / f"{'a' * 26}.{'b' * 26}.1")

    def test_inventory_rules_reject_one_change_from_a_passing_tree(self):
        live = self.live
        staged = f"{'a' * 26}.{'b' * 26}.1"
        unit = "a" * 26
        credential = live / "credentials/cli.credential"
        log = live / "log/local.log"
        for case, change, reason in (
            ("directory owner", None, "live_instance_inventory_unproved"),
            ("directory device", None, "live_instance_inventory_unproved"),
            ("directory mode", lambda: (live / "keys").chmod(0o750), "live_instance_inventory_unproved"),
            ("key file mode", lambda: (live / "keys/kms.json").chmod(0o640), "live_instance_inventory_unproved"),
            ("pg.log link count", lambda: os.link(live / "pg.log", self.root / "other.log"),
             "live_instance_inventory_unproved"),
            ("tokenizer digest", lambda: put(live / "tokenizer/tokenizer.json", b"changed"),
             "live_instance_inventory_unproved"),
            ("extra tokenizer file", lambda: put(live / "tokenizer/extra"),
             "live_instance_inventory_unproved"),
            ("missing PG directory", (self.pg / "base").rmdir, "live_instance_inventory_unproved"),
            ("missing PG file", (self.pg / "PG_VERSION").unlink, "live_instance_inventory_unproved"),
            ("credential name", lambda: credential.rename(credential.with_name("unknown.credential")),
             "live_instance_inventory_unproved"),
            ("credential mode", lambda: credential.chmod(0o640), "live_instance_inventory_unproved"),
            ("object shard prefix", lambda: (live / "objects/objects/aa" / unit).rename(
                live / "objects/objects/bb" / unit), "live_instance_inventory_unproved"),
            ("object shard name", lambda: (live / "objects/objects/aa").rename(live / "objects/objects/a"),
             "live_instance_inventory_unproved"),
            ("object ID", lambda: (live / "objects/objects/aa" / unit).rename(
                live / "objects/objects/aa" / ("aa" + "A" * 24)), "live_instance_inventory_unproved"),
            ("staged object name", lambda: (live / "objects/staging" / staged).rename(
                live / "objects/staging/unknown"), "live_instance_inventory_unproved"),
            ("nonempty tablespace directory", lambda: put(self.pg / "pg_tblspc/entry"),
             "recovery_copy_name_unclassifiable"),
            ("group write", lambda: log.chmod(0o620), "recovery_copy_unreadable"),
            ("world write", lambda: log.chmod(0o602), "recovery_copy_unreadable"),
        ):
            with self.subTest(rule=case):
                self.make_tree()
                try:
                    if case == "pg.log link count":
                        put(live / "pg.log")
                    with pin(live) as live_fd, pin(self.pg) as pg_fd:
                        layout.check_live_inventory(live_fd, pg_fd)
                        with self.assertRaisesRegex(ValueError, f"^{reason}$"):
                            if change is not None:
                                change()
                                layout.check_live_inventory(live_fd, pg_fd)
                            else:
                                self.check_directory_metadata(case, live_fd, pg_fd)
                finally:
                    shutil.rmtree(live)

    def check_directory_metadata(self, case, live_fd, pg_fd):
        real_fstat = os.fstat
        # A foreign owner on an empty directory needs no chown. A different
        # device on live makes its children foreign without a fixture mount.
        field, path = ((stat.ST_UID, self.live / "archive-staging") if case == "directory owner"
                       else (stat.ST_DEV, self.live))
        expected = path.stat()

        def fstat(fd):
            info = real_fstat(fd)
            if os.path.samestat(info, expected):
                fields = list(info)
                fields[field] += 1
                return os.stat_result(fields)
            return info

        with patch.object(os, "fstat", side_effect=fstat):
            layout.check_live_inventory(live_fd, pg_fd)

    def test_inventory_requires_live_child(self):
        self.make_tree()
        with pin(self.live) as live_fd, pin(self.pg) as pg_fd:
            layout.check_live_inventory(live_fd, pg_fd)
            shutil.rmtree(self.live / "log")
            with self.assertRaisesRegex(ValueError, "^live_instance_inventory_unproved$"):
                layout.check_live_inventory(live_fd, pg_fd)

    def test_inventory_lookup_checks_file_owner_device_and_type(self):
        self.make_tree()
        real_fstat = os.fstat
        target = (self.live / "log/local.log").stat()
        with pin(self.live) as live_fd, pin(self.pg) as pg_fd:
            layout.check_live_inventory(live_fd, pg_fd)
            for field, value in ((stat.ST_UID, target.st_uid + 1),
                                 (stat.ST_DEV, target.st_dev + 1),
                                 (stat.ST_MODE, stat.S_IFIFO | 0o600)):
                with self.subTest(field=field):
                    def fstat(fd):
                        info = real_fstat(fd)
                        if os.path.samestat(info, target):
                            fields = list(info)
                            fields[field] = value
                            return os.stat_result(fields)
                        return info

                    # Change the named device too in the device case, so the
                    # later same-entry comparison cannot supply the refusal.
                    real_stat = os.stat

                    def named(path, **kwargs):
                        info = real_stat(path, **kwargs)
                        if field == stat.ST_DEV and os.path.samestat(info, target):
                            fields = list(info)
                            fields[field] = value
                            return os.stat_result(fields)
                        return info

                    with (patch.object(os, "fstat", side_effect=fstat),
                          patch.object(os, "stat", side_effect=named),
                          self.assertRaisesRegex(ValueError, "^recovery_copy_unreadable$")):
                        layout.check_live_inventory(live_fd, pg_fd)

    def test_inventory_revalidates_lookup_tokenizer_and_live_child(self):
        self.make_tree()
        real_stat, real_fstat = os.stat, os.fstat
        tokenizer = (self.live / "tokenizer/tokenizer.json").stat()
        other = (self.live / "keys/kms.json").stat()
        with pin(self.live) as live_fd, pin(self.pg) as pg_fd:
            layout.check_live_inventory(live_fd, pg_fd)
            for name, when, reason in (
                    ("local.log", 1, "recovery_copy_identity_changed"),
                    ("tokenizer.json", 2, "live_instance_inventory_unproved"),
                    ("keys", 1, "live_instance_inventory_unproved")):
                with self.subTest(name=name):
                    calls = 0

                    def named(path, **kwargs):
                        nonlocal calls
                        info = real_stat(path, **kwargs)
                        if path == name and kwargs.get("dir_fd") is not None:
                            calls += 1
                            if calls == when:
                                return other
                        return info

                    with (patch.object(os, "stat", side_effect=named),
                          self.assertRaisesRegex(ValueError, f"^{reason}$")):
                        layout.check_live_inventory(live_fd, pg_fd)

            reads = 0

            def changed_ctime(fd):
                nonlocal reads
                info = real_fstat(fd)
                if os.path.samestat(info, tokenizer):
                    reads += 1
                    if reads == 3:  # Lookup, before reading, then after reading.
                        return SimpleNamespace(st_ctime_ns=info.st_ctime_ns + 1)
                return info

            with (patch.object(os, "fstat", side_effect=changed_ctime),
                  self.assertRaisesRegex(ValueError, "^live_instance_inventory_unproved$")):
                layout.check_live_inventory(live_fd, pg_fd)

    def test_inventory_relists_both_roots(self):
        self.make_tree()
        real_listdir = os.listdir
        with pin(self.live) as live, pin(self.pg) as pg:
            layout.check_live_inventory(live, pg)
            for root_fd, path in ((live, self.live), (pg, self.pg)):
                with self.subTest(root=path.name):
                    late = path / "late"

                    def listdir(fd):
                        names = real_listdir(fd)
                        if fd == root_fd and not late.exists():
                            put(late)
                        return names

                    try:
                        with (patch.object(os, "listdir", side_effect=listdir),
                              self.assertRaisesRegex(ValueError, "^live_instance_inventory_unproved$")):
                            layout.check_live_inventory(live, pg)
                    finally:
                        late.unlink(missing_ok=True)

    def test_inventory_requires_pg_pin_to_name_the_live_child(self):
        self.make_tree()
        other_pg = shutil.copytree(self.pg, self.root / "other-pg")
        with pin(self.live) as live, pin(self.pg) as pg, pin(other_pg) as foreign:
            layout.check_live_inventory(live, pg)
            with self.assertRaisesRegex(ValueError, "^live_instance_inventory_unproved$"):
                layout.check_live_inventory(live, foreign)

    def test_capture_identity_rechecks_pg_parent(self):
        self.make_tree()
        moved = self.root / "moved"
        real_stat = os.stat
        with pin(self.live) as live, pin(self.pg) as pg:
            identifier = "123"
            identity = upgrade.capture_role_identity(live, pg, identifier)
            self.assertEqual(identity["inode"], self.live.stat().st_ino)
            self.assertEqual(identity["system_identifier"], identifier)

            def stat_after_child_lookup(path, **kwargs):
                result = real_stat(path, **kwargs)
                if path == "pg" and kwargs.get("dir_fd") == live:
                    self.pg.rename(moved)
                return result

            with (patch.object(os, "stat", side_effect=stat_after_child_lookup),
                  self.assertRaises(UpmsError) as caught):
                upgrade.capture_role_identity(live, pg, identifier)
            self.assertEqual(caught.exception.fields["reason"], "cluster_target_unverified")
            self.assertTrue(moved.is_dir())
