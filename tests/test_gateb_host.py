"""Gate B host-helper witnesses. Fake trees substitute only host inputs."""

import errno
import fcntl
import hashlib
import os
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
import stat
import struct
import tempfile
import unittest
from unittest.mock import patch
import uuid

from upms import gateb_host as gate


BOOT = "f9c44960-643d-4238-8c15-08a24173d83e"
LUKS = "8440174c-624b-46f0-973a-a8189c0649f8"
AT = "2026-12-16T12:00:00Z"
NONCE = bytes(range(32))
REAL_FSTAT = os.fstat


def fs_uuid(index):
    return str(uuid.UUID(int=index + 100))


def put(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def mount_escape(value):
    return str(value).replace("\\", r"\134").replace(" ", r"\040").replace("\t", r"\011").replace("\n", r"\012")


class HostTree(unittest.TestCase):
    def setUp(self):
        self.addCleanup(os.umask, os.umask(0o022))
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.paths = gate.HostPaths(*(root / part for part in ("proc", "sys", "dev", "run", "etc", "mnt data")))
        self.boot_path = put(self.paths.proc / "sys/kernel/random/boot_id", BOOT + "\n")
        self.mountinfo = self.paths.proc / "self/mountinfo"
        self.marker_path = self.paths.run / "upms-luks/ready"
        self.lock_path = put(self.marker_path.with_name("lifecycle.lock"), "")
        self.lock_path.parent.chmod(0o755)
        self.lock_path.chmod(0o644)
        self.manifest_path = self.paths.etc / "upms-luks.d/manifest.tsv"
        self.opened = {}
        self.devices = {}
        self.visible_ids = {}
        self.mappers = {}
        self.loops = {}
        self.uuids = {}
        rows = ["format\t7\n"]
        ready = []
        for index, name in enumerate(gate.ALLOCATIONS):
            dm = self.paths.sys / f"devices/virtual/block/dm-{index}"
            loop = self.paths.sys / f"devices/virtual/block/loop{index}"
            backing = f"/store/{name}.img"
            mount_id = 100 + index
            device = 253, index
            self.mappers[name], self.loops[name] = dm, loop
            self.uuids[name] = fs_uuid(index)
            self.visible_ids[name] = mount_id
            target = self.paths.mounts / name
            target.mkdir(parents=True)
            put(dm / "dev", f"253:{index}\n")
            put(dm / "dm/name", f"upms-{name}\n")
            dm_uuid = "CRYPT-LUKS2-" + LUKS.replace("-", "") if name == "instance" else "CRYPT-PLAIN"
            put(dm / "dm/uuid", f"{dm_uuid}-upms-{name}\n")
            put(loop / "dev", f"7:{index}\n")
            put(loop / "loop/backing_file", backing + "\n")
            (dm / "slaves").mkdir()
            (dm / "slaves" / loop.name).symlink_to(loop)
            index_dir = self.paths.sys / "dev/block"
            index_dir.mkdir(parents=True, exist_ok=True)
            (index_dir / f"253:{index}").symlink_to(dm)
            (index_dir / f"7:{index}").symlink_to(loop)
            device_path = put(self.paths.dev / f"dm-{index}", "").resolve()
            source = self.paths.dev / f"mapper/upms-{name}"
            source.parent.mkdir(exist_ok=True)
            source.symlink_to(device_path)
            self.devices[device_path] = SimpleNamespace(st_mode=stat.S_IFBLK, st_rdev=os.makedev(*device))
            if name == "instance":
                kind, luks, generation = "luks2", LUKS, 1
            else:
                kind, luks, generation = "plain-ephemeral", "-", 2 if name == "verify" else 1
            rows.append(f"cur\t{name}\t{generation}\t{kind}\t{luks}\t{fs_uuid(index)}\t{backing}\t8G\t{AT}\tyes\tno\tyes\n")
            ready.append(f"{name} {generation} {fs_uuid(index)}\n")
        rows.append(f"ret\tverify\t1\t{fs_uuid(80)}\t{AT}\trestart\t-\tno\n")
        self.manifest_text = "".join(rows)
        self.marker_text = (f"{BOOT}\nmanifest-sha256 {hashlib.sha256(self.manifest_text.encode()).hexdigest()}\n"
                            + "".join(ready))
        put(self.manifest_path, self.manifest_text)
        put(self.marker_path, self.marker_text)
        self.manifest_path.chmod(0o644)
        self.marker_path.chmod(0o644)
        self.mount_rows = [self.mount_row(name, index) for index, name in enumerate(gate.ALLOCATIONS)]
        put(self.mountinfo, "".join(self.mount_rows))
        self.change_owner = None
        self.extra_links = {}
        self.ext4_reply = (16, 0)
        self.inode_generation = 123
        self.enterContext(patch.object(gate, "_open_directory", side_effect=self.open_directory))
        self.enterContext(patch.object(gate, "_descriptor_stat", side_effect=self.directory_stat))
        self.enterContext(patch.object(gate, "_source_stat", side_effect=self.devices.__getitem__))
        self.enterContext(patch.object(gate.os, "fstat", side_effect=self.owner_stat))
        self.ioctl = self.enterContext(patch.object(gate.fcntl, "ioctl", side_effect=self.ext4_ioctl))
        self.live = self.paths.mounts / "instance/live"
        self.live.mkdir()
        (self.live / "nonce").write_bytes(NONCE)
        self.fd = self.open_directory(self.live)
        self.addCleanup(os.close, self.fd)
        self.entry = gate.parse_manifest(self.manifest_path.read_bytes()).current[0]

    def mount_row(self, name, index, *, id_offset=100, device=(253, None), root="/", target=None,
                  filesystem="ext4", source=None):
        if target is None:
            target = self.paths.mounts / name
        if source is None:
            source = f"/dev/mapper/upms-{name}"
        major, minor = device
        if minor is None:
            minor = index
        return (f"{id_offset + index} 9 {major}:{minor} {root} {mount_escape(target)} rw shared:1"
                f" - {filesystem} {source} rw\n")

    def replace_instance_row(self, **fields):
        put(self.mountinfo, self.mount_row("instance", 0, **fields) + "".join(self.mount_rows[1:]))

    def open_directory(self, path):
        fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        name = path.relative_to(self.paths.mounts).parts[0]
        mount_id = self.visible_ids[name]
        self.opened[fd] = name
        put(self.fdinfo(fd), f"pos:\t0\nflags:\t0100000\nmnt_id:\t{mount_id}\nino:\t42\n")
        return fd

    def fdinfo(self, fd):
        return self.paths.proc / "self/fdinfo" / str(fd)

    def directory_stat(self, fd):
        info = REAL_FSTAT(fd)
        name = self.opened[fd]
        return SimpleNamespace(st_dev=os.makedev(253, gate.ALLOCATIONS.index(name)), st_mode=info.st_mode,
                               st_nlink=self.extra_links.get(fd, info.st_nlink), st_ino=info.st_ino)

    def owner_stat(self, fd):
        info = REAL_FSTAT(fd)
        path = Path(os.readlink(f"/proc/self/fd/{fd}"))
        if (path in (self.manifest_path, self.marker_path, self.lock_path, self.manifest_path.with_name("serials.tsv"))
                or path.is_dir() and path.is_relative_to(self.paths.run.parent)):
            owner = 1000 if path == self.change_owner else 0
            return SimpleNamespace(st_uid=owner, st_mode=info.st_mode, st_nlink=info.st_nlink,
                                   st_dev=info.st_dev, st_ino=info.st_ino, st_gid=info.st_gid,
                                   st_size=info.st_size, st_mtime_ns=info.st_mtime_ns, st_ctime_ns=info.st_ctime_ns)
        return info

    def ext4_ioctl(self, fd, request, buffer):
        if request == 0x80087601:
            self.assertEqual(fd, self.fd)
            self.assertEqual(len(buffer), 4)
            buffer[:] = struct.pack("=I", self.inode_generation)
            return 0
        self.assertEqual(request, 0x8008662C)
        self.assertEqual(struct.unpack_from("=II", buffer), (16, 0))
        buffer[:] = struct.pack("=II", *self.ext4_reply) + uuid.UUID(self.uuids[self.opened[fd]]).bytes
        return 0

    def sample(self, *, record=None):
        return gate.allocation_identity(self.fd, record or self.entry, nonce_name="nonce", paths=self.paths)

    def test_identity_survives_rename_and_session_number_change(self):
        first = self.sample()
        renamed = self.live.with_name("stage")
        self.live.rename(renamed)
        self.assertEqual(first.identity, self.sample().identity)
        self.assertEqual(first.identity, gate.AllocationIdentity(
            "aid-1", fs_uuid(0), self.entry.protection, REAL_FSTAT(self.fd).st_ino,
            NONCE, gate.DirectoryObjectWitness("ext4-inode-generation", 123),
        ))
        # Keep the filesystem, protection facts, inode and nonce. Re-enumerate the mapper and mount.
        dm = self.mappers["instance"]
        index_dir = self.paths.sys / "dev/block"
        (index_dir / "253:0").unlink()
        (index_dir / "253:9").symlink_to(dm)
        put(dm / "dev", "253:9\n")
        self.replace_instance_row(device=(253, 9), id_offset=400)
        self.devices[(self.paths.dev / "dm-0").resolve()].st_rdev = os.makedev(253, 9)
        self.visible_ids["instance"] = 400
        put(self.fdinfo(self.fd), "mnt_id:\t400\n")
        info = self.directory_stat(self.fd)
        info.st_dev = os.makedev(253, 9)
        with patch.object(gate, "_descriptor_stat", return_value=info):
            second = self.sample()
        self.assertEqual(first.identity, second.identity)
        self.assertEqual((second.observation.device, second.observation.mount_id), ((253, 9), 400))
        self.assertNotEqual(first.observation, second.observation)

    def test_nonce_digest_changes_with_nonce(self):
        first = self.sample()
        (self.live / "nonce").write_bytes(bytes(reversed(NONCE)))
        self.assertNotEqual(first.identity, self.sample().identity)

    def test_same_inode_and_nonce_different_directory_witness(self):
        first = self.sample()
        self.inode_generation += 1
        second = self.sample()
        self.assertEqual(first.identity.inode, second.identity.inode)
        self.assertEqual(first.identity.nonce_digest, second.identity.nonce_digest)
        self.assertFalse(first.identity.matches(second.identity))
        absent = replace(first.identity, object_witness=None)
        self.assertFalse(first.identity.matches(absent))
        self.assertFalse(absent.matches(absent))
        self.inode_generation = 123
        self.assertTrue(first.identity.matches(self.sample().identity))
        self.inode_generation = 0
        zero = self.sample().identity
        self.assertTrue(zero.matches(zero))

    def test_metadata_csum_and_mount_elsewhere_required(self):
        with self.assertRaisesRegex(gate.HostUnknown, "metadata_csum"):
            self.sample(record=replace(self.entry, metadata_csum=False))
        put(self.mountinfo, "".join(self.mount_rows) + self.mount_row(
            "instance", 0, id_offset=200, target=self.paths.mounts.parent / "elsewhere"))
        with self.assertRaisesRegex(gate.HostUnknown, "second mount"):
            self.sample()

    def test_missing_directory_witness_refuses(self):
        def ioctl(fd, request, buffer):
            if request == 0x80087601:
                raise OSError(errno.ENOTTY, "missing provider")
            return self.ext4_ioctl(fd, request, buffer)
        self.ioctl.side_effect = ioctl
        with self.assertRaisesRegex(gate.HostUnknown, "inode generation unavailable"):
            self.sample()

    def test_unlinked_descriptor(self):
        self.extra_links[self.fd] = 0
        with self.assertRaisesRegex(gate.HostUnknown, "linked directory"):
            self.sample()

    def test_missing_sysfs_mapper(self):
        (self.paths.sys / "dev/block/253:0").unlink()
        with self.assertRaisesRegex(gate.HostUnknown, "unreadable"):
            self.sample()

    def test_sysfs_device_mismatch(self):
        put(self.mappers["instance"] / "dev", "253:9\n")
        with self.assertRaisesRegex(gate.HostUnknown, "mapper device number"):
            self.sample()

    def test_wrong_dm_name(self):
        put(self.mappers["instance"] / "dm/name", "upms-other\n")
        with self.assertRaisesRegex(gate.HostUnknown, "mapper name"):
            self.sample()

    def test_wrong_dm_uuid(self):
        path = self.mappers["instance"] / "dm/uuid"
        correct = path.read_text()
        for wrong in (correct.replace(LUKS.replace("-", ""), fs_uuid(81).replace("-", "")),
                      correct.replace("LUKS2", "LUKS1"), correct.replace("upms-instance", "upms-instance-extra")):
            with self.subTest(dm_uuid=wrong):
                put(path, wrong)
                with self.assertRaisesRegex(gate.HostUnknown, "mapper UUID"):
                    self.sample()

    def test_two_slaves(self):
        (self.mappers["instance"] / "slaves/loop1").symlink_to(self.loops["verify"])
        with self.assertRaisesRegex(gate.HostUnknown, "exactly one slave"):
            self.sample()

    def test_inconsistent_slave(self):
        put(self.loops["instance"] / "dev", "7:1\n")
        with self.assertRaisesRegex(gate.HostUnknown, "inconsistent slave"):
            self.sample()

    def test_wrong_backing_file(self):
        put(self.loops["instance"] / "loop/backing_file", "/store/original.img (deleted)\n")
        with self.assertRaisesRegex(gate.HostUnknown, "wrong loop backing"):
            self.sample()

    def test_sysfs_symlink_escapes_root(self):
        path = self.paths.sys / "dev/block/253:0"
        outside = self.paths.sys.parent / "outside"
        self.mappers["instance"].rename(outside)
        path.unlink()
        path.symlink_to(outside)
        with self.assertRaisesRegex(gate.HostUnknown, "escapes"):
            self.sample()

    def test_ambiguous_fdinfo_and_non_ascii_numbers(self):
        for value in ("100\nmnt_id:\t100", "１００"):
            with self.subTest(value=value):
                put(self.fdinfo(self.fd), f"mnt_id:\t{value}\n")
                with self.assertRaises(gate.HostUnknown):
                    self.sample()

    def test_exact_mount_row_required(self):
        self.replace_instance_row(id_offset=200)
        with self.assertRaisesRegex(gate.HostUnknown, "descriptor mount missing"):
            self.sample()

    def test_wrong_device_root_target_or_filesystem(self):
        for change in (dict(device=(253, 3)), dict(root="/old"), dict(target=self.live), dict(filesystem="xfs")):
            with self.subTest(change=change):
                self.replace_instance_row(**change)
                with self.assertRaisesRegex(gate.HostUnknown, "wrong device, root, target or filesystem"):
                    self.sample()

    def test_submount_and_stacked_mount(self):
        for target in (self.live, self.live.parent):
            with self.subTest(target=target):
                extra = self.mount_row("instance", 0, id_offset=400, target=target)
                put(self.mountinfo, "".join(self.mount_rows) + extra)
                with self.assertRaisesRegex(gate.HostUnknown, "stacked mount or submount"):
                    self.sample()

    def test_source_number_and_type(self):
        path = (self.paths.dev / "dm-0").resolve()
        for details in (SimpleNamespace(st_mode=stat.S_IFBLK, st_rdev=os.makedev(253, 1)),
                        SimpleNamespace(st_mode=stat.S_IFREG, st_rdev=os.makedev(253, 0))):
            with self.subTest(details=details):
                self.devices[path] = details
                with self.assertRaisesRegex(gate.HostUnknown, "wrong source device"):
                    self.sample()

    def test_hidden_mount_is_not_visible(self):
        self.visible_ids["instance"] = 321
        with self.assertRaisesRegex(gate.HostUnknown, "not visible"):
            self.sample()

    def test_unrelated_nsfs_and_unfamiliar_escapes_are_ignored(self):
        for extra in (r"123 9 0:4 net:[4026532400] /run/netns/example rw - nsfs nsfs rw",
                      r"124 9 0:5 /root\999 /other\999 rw - foreign other rw",
                      self.mount_rows[-1].rstrip("\n")):
            with self.subTest(extra=extra):
                put(self.mountinfo, "".join(self.mount_rows) + extra + "\n")
                self.sample()

    def test_malformed_relevant_mountinfo_refuses(self):
        for extra, message in (
            (self.mount_rows[0], "duplicate mount ID"),
            (self.mount_row("instance", 0, id_offset=400, target=self.live, root=r"/root\999"),
             "invalid mount table escape"),
            (f"400 9 253:0 / {mount_escape(self.live)} rw\n", "no separator"),
            (self.mount_row("instance", 0, target=Path("/unrelated"), root="net:[4026532400]"),
             "expected a canonical absolute path"),
        ):
            with self.subTest(extra=extra):
                original = self.mount_rows[1:] if message.startswith("expected") else self.mount_rows
                put(self.mountinfo, "".join(original) + extra)
                with self.assertRaisesRegex(gate.HostUnknown, message):
                    self.sample()

    def test_stale_uuid_metadata_cannot_admit_reused_minor(self):
        # Simulate old metadata still naming the expected UUID for this reused minor.
        put(self.paths.run / "udev/data/b253:0", f"E:ID_FS_UUID={self.entry.filesystem_uuid}\n")
        self.uuids["instance"] = fs_uuid(90)
        with self.assertRaisesRegex(gate.HostUnknown, "UUID differs"):
            self.sample()
        self.ioctl.assert_called_once()

    def test_invalid_ext4_uuid_reply(self):
        self.ext4_reply = (15, 0)
        with self.assertRaisesRegex(gate.HostUnknown, "invalid filesystem UUID reply"):
            self.sample()

    def test_unavailable_ext4_uuid(self):
        self.ioctl.side_effect = OSError(errno.ENOTTY, "ioctl unavailable")
        with self.assertRaisesRegex(gate.HostUnknown, "unreadable"):
            self.sample()

    def test_nonce_missing_partial_extra_byte_or_symlink(self):
        nonce = self.live / "nonce"
        for data in (NONCE[:31], NONCE + b"X"):
            with self.subTest(length=len(data)):
                nonce.write_bytes(data)
                with self.assertRaisesRegex(gate.HostUnknown, "expected 32 bytes"):
                    self.sample()
        nonce.unlink()
        with self.assertRaisesRegex(gate.HostUnknown, "unreadable"):
            self.sample()
        elsewhere = self.live / "other-nonce"
        elsewhere.write_bytes(NONCE)
        nonce.symlink_to(elsewhere)
        with self.assertRaisesRegex(gate.HostUnknown, "unreadable"):
            self.sample()

    def test_revision7_manifest(self):
        manifest = gate.parse_manifest(self.manifest_path.read_bytes())
        self.assertEqual([entry.name for entry in manifest.current], list(gate.ALLOCATIONS))
        self.assertEqual(manifest.current[0].size_gib, 8)
        self.assertEqual(manifest.current[1].protection.generation, 2)
        self.assertEqual(manifest.retired, (gate.RetiredGeneration(
            "verify", 1, fs_uuid(80), AT, "restart",
        ),))
        self.assertEqual(manifest.revision, 7)
        self.assertTrue(all(entry.preallocated for entry in manifest.current))

    def test_revision3_manifest_readable_but_cannot_authorize_readiness(self):
        legacy = self.manifest_text.removeprefix("format\t7\n").replace("\tyes\tno\tyes\n", "\n")
        put(self.manifest_path, legacy.replace("\trestart\t-\tno", "\tmapping-absent-key-never-persisted"))
        self.assertEqual(gate.parse_manifest(self.manifest_path.read_bytes()).revision, 3)
        with self.assertRaisesRegex(gate.HostUnknown, "revision 7 required"):
            gate.check_readiness(self.paths)

    def test_revisions4_through6_diagnostic_only(self):
        for revision in (4, 5, 6):
            with self.subTest(revision=revision):
                legacy = self.manifest_text.replace("format\t7", f"format\t{revision}", 1)
                put(self.manifest_path, legacy.replace("\tyes\tno\tyes\n", "\tyes\tno\n"))
                self.assertEqual(gate.parse_manifest(self.manifest_path.read_bytes()).revision, revision)
                with self.assertRaisesRegex(gate.HostUnknown, "revision 7 required"):
                    gate.check_readiness(self.paths)

    def test_malformed_manifest_table(self):
        valid = self.manifest_text
        cases = {
            "unknown row": valid + "option\tx\n",
            "missing field": valid.replace(f"\t8G\t{AT}", f"\t{AT}", 1),
            "unknown allocation": valid.replace("\tinstance\t", "\tforeign\t", 1),
            "wrong protection": valid.replace("\tplain-ephemeral\t-\t", "\tplain-ephemeral\t" + LUKS + "\t", 1),
            "non-ascii number": valid.replace("\t1\tluks2", "\t１\tluks2", 1),
            "bad size": valid.replace("\t8G\t", "\t8GB\t", 1),
            "corrupt uuid": valid.replace(fs_uuid(0), "bad-uuid"),
            "date": valid.replace("2026-12-16", "2026-02-30", 1),
            "duplicate UUID": valid.replace(fs_uuid(0), fs_uuid(1), 1),
            "no successor": valid.replace("cur\tverify\t2", "cur\tverify\t1", 1),
            "unknown retirement reason": valid.replace("restart", "unknown"),
            "unknown preallocation": valid.replace("\tyes\tno\tyes\n", "\tmaybe\tno\tyes\n", 1),
            "unknown metadata_csum": valid.replace("\tyes\tno\tyes\n", "\tyes\tno\tmaybe\n", 1),
            "bad restore sequence": valid + f"restore\t2\tinstance\t{BOOT}\n",
            "rekey without completion": valid.replace("restart\t-", "rekey\trequest"),
            "orphan completion": valid + f"done\trequest\tenrollment\tattempt\tverify\t1\t{fs_uuid(80)}"
                                         f"\t{'a' * 64}\t{BOOT}\n",
            "truncated line": valid.rstrip("\n"),
        }
        for case, data in cases.items():
            with self.subTest(case=case):
                put(self.manifest_path, data)
                with self.assertRaises(gate.HostUnknown):
                    gate.parse_manifest(self.manifest_path.read_bytes())

    def test_untrusted_owner_metadata(self):
        self.change_owner = self.manifest_path
        with self.assertRaisesRegex(gate.HostUnknown, "root-owned regular file"):
            gate.check_readiness(self.paths)
        self.change_owner = None
        self.marker_path.chmod(0o666)
        with self.assertRaisesRegex(gate.HostUnknown, "root-owned regular file"):
            gate.check_readiness(self.paths)

    def test_ready_all_generations(self):
        observations = gate.check_readiness(self.paths)
        self.assertEqual([o.filesystem_uuid for o in observations], list(self.uuids.values()))
        self.assertEqual([o.protection.kind for o in observations], ["luks2"] + ["plain-ephemeral"] * 3)
        self.assertEqual([o.mount_id for o in observations], [100, 101, 102, 103])

    def test_shared_lifecycle_lock_spans_sample_and_use(self):
        with self.lock_path.open("rb") as other:
            with gate.lifecycle_readiness(self.paths) as observations:
                self.assertEqual(len(observations), len(gate.ALLOCATIONS))
                with self.assertRaises(BlockingIOError):
                    fcntl.flock(other, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fcntl.flock(other, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def test_missing_unowned_or_substituted_lifecycle_lock_refuses(self):
        self.lock_path.parent.chmod(0o775)
        with self.assertRaisesRegex(gate.HostUnknown, "untrusted lifecycle lock directory"):
            gate.check_readiness(self.paths)
        self.lock_path.parent.chmod(0o755)
        self.change_owner = self.lock_path
        with self.assertRaisesRegex(gate.HostUnknown, "untrusted lifecycle lock"):
            gate.check_readiness(self.paths)
        self.change_owner = None
        self.lock_path.rename(self.lock_path.with_suffix(".other"))
        with self.assertRaisesRegex(gate.HostUnknown, "lifecycle lock unavailable"):
            gate.check_readiness(self.paths)
        self.lock_path.symlink_to(self.lock_path.with_suffix(".other"))
        with self.assertRaisesRegex(gate.HostUnknown, "lifecycle lock unavailable"):
            gate.check_readiness(self.paths)

    def test_restore_and_preallocation_hold_even_with_matching_marker(self):
        for changed, reason in (
            (self.manifest_text + f"restore\t1\tinstance\t{BOOT}\n", "restore hold"),
            (self.manifest_text.replace("\tyes\tno\tyes\n", "\tno\tno\tyes\n", 1), "unverified preallocation"),
            (self.manifest_text.replace("\tyes\tno\tyes\n", "\tyes\tyes\tyes\n", 1), "tainted current generation"),
            (self.manifest_text.replace("\tyes\tno\tyes\n", "\tyes\tno\tno\n", 1), "unverified metadata_csum"),
        ):
            with self.subTest(reason=reason):
                put(self.manifest_path, changed)
                put(self.marker_path, self.marker_text.replace(
                    hashlib.sha256(self.manifest_text.encode()).hexdigest(), hashlib.sha256(changed.encode()).hexdigest()))
                with self.assertRaisesRegex(gate.HostUnknown, reason):
                    gate.check_readiness(self.paths)

    def test_manifest_change_with_same_generations_refuses_old_marker(self):
        put(self.manifest_path, self.manifest_text.replace(AT, "2026-12-17T12:00:00Z", 1))
        with self.assertRaisesRegex(gate.HostUnknown, "manifest digest differs"):
            gate.check_readiness(self.paths)

    def test_stale_boot_marker(self):
        put(self.marker_path, self.marker_text.replace(BOOT, fs_uuid(80), 1))
        with self.assertRaisesRegex(gate.HostUnknown, "boot ID mismatch"):
            gate.check_readiness(self.paths)

    def test_partial_and_wrong_generation_set(self):
        for marker in ("\n".join(self.marker_text.splitlines()[:-1]) + "\n",
                       self.marker_text.replace("verify 2 ", "verify 1 ")):
            with self.subTest(marker=marker):
                put(self.marker_path, marker)
                with self.assertRaisesRegex(gate.HostUnknown, "generation set differs"):
                    gate.check_readiness(self.paths)

    def test_matching_but_partial_manifest_and_marker(self):
        put(self.manifest_path, "".join(line for line in self.manifest_text.splitlines(keepends=True)
                                       if not line.startswith("cur\tdiag\t")))
        put(self.marker_path, "\n".join(self.marker_text.splitlines()[:-1]) + "\n")
        with self.assertRaisesRegex(gate.HostUnknown, "incomplete manifest"):
            gate.check_readiness(self.paths)

    def test_marker_and_manifest_cannot_replace_live_chain(self):
        self.mappers["verify"].joinpath("dm/uuid").write_text("CRYPT-LUKS2-wrong-upms-verify\n")
        with self.assertRaisesRegex(gate.HostUnknown, "wrong mapper UUID"):
            gate.check_readiness(self.paths)

    def test_absent_marker_and_delayed_mount(self):
        self.marker_path.unlink()
        with self.assertRaisesRegex(gate.HostUnknown, "unreadable owner file"):
            gate.check_readiness(self.paths)
        put(self.marker_path, self.marker_text)
        self.marker_path.chmod(0o644)
        put(self.mountinfo, "".join(self.mount_rows[:-1]))
        with self.assertRaisesRegex(gate.HostUnknown, "descriptor mount missing"):
            gate.check_readiness(self.paths)

    def test_readiness_publication_changes_mid_sample(self):
        def ioctl(fd, request, buffer):
            if self.opened[fd] == "diag":
                put(self.marker_path, self.marker_text.replace("diag 1 ", "diag 2 "))
            return self.ext4_ioctl(fd, request, buffer)
        self.ioctl.side_effect = ioctl
        with self.assertRaisesRegex(gate.HostUnknown, "publication changed"):
            gate.check_readiness(self.paths)


    def set_revision8(self):
        for loop in self.loops.values():
            backing = loop / "loop/backing_file"
            backing.write_text(str(self.paths.run.parent / backing.read_text().strip().lstrip("/")) + "\n")
        self.manifest_text = (self.manifest_text.replace("format\t7", "format\t8", 1)
                              + f"boot_state\t{BOOT}\tready\npolicy_guard\tno\t-\n")
        self.marker_text = "".join(line for line in self.marker_text.splitlines(keepends=True)
                                   if not line.startswith("manifest-sha256"))
        self.republish_revision8()
        put(self.manifest_path.with_name("serials.tsv"),
            "format\t8\ngeneration_serial\tverify\t3\ngeneration_serial\tdecompress\t2\n"
            "generation_serial\tdiag\t2\nrestore_serial\t0\n")

    def republish_revision8(self):
        put(self.manifest_path, self.manifest_text)
        put(self.marker_path, self.marker_text)

    def test_revision8_request_rows_preserve_manifest_enrollment(self):
        self.set_revision8()
        enrollment = ("instance-a", "enrollment-a", "/ledger/a", "a" * 64, "active")
        line = "\t".join(("enrollment", *enrollment)) + "\n"
        policy_guard = "policy_guard\tno\t-\n"
        prefix = self.manifest_text.removesuffix(policy_guard)
        digest = "b" * 64
        for tag, filesystem, generation, records in (
                ("intent", self.uuids["verify"], 2, "intents"),
                ("done", fs_uuid(80), 1, "completions")):
            row = "\t".join((tag, "request-a", enrollment[1], "1", "verify", str(generation),
                             filesystem, digest, BOOT)) + "\n"
            request = gate.RetirementCompletion("request-a", enrollment[1], "1", "verify",
                                                generation, filesystem, digest, BOOT)
            body = prefix if tag == "intent" else prefix.replace("\trestart\t-\t", "\trekey\trequest-a\t")
            for order, suffix in (("owner", row + policy_guard + line),
                                  ("tuple-first", policy_guard + line + row)):
                with self.subTest(tag=tag, order=order):
                    manifest = gate.parse_manifest((body + suffix).encode())
                    self.assertEqual(manifest.enrollment, enrollment)
                    self.assertEqual(getattr(manifest, records), (request,))

    def test_unenrolled_manifest_with_done_row(self):
        self.set_revision8()
        filesystem = fs_uuid(80)
        done = f"done\trequest-a\tprevious-enrollment\t1\tverify\t1\t{filesystem}\t{'b' * 64}\t{BOOT}\n"
        source = self.manifest_text.replace("\trestart\t-\t", "\trekey\trequest-a\t")
        for revision, raw in ((8, source.replace("policy_guard\t", done + "policy_guard\t")),
                              (4, source.split("boot_state\t", 1)[0].replace("format\t8", "format\t4")
                               .replace("\tyes\tno\tyes\n", "\tyes\tno\n") + done)):
            with self.subTest(revision=revision):
                manifest = gate.parse_manifest(raw.encode())
                self.assertEqual(manifest.revision, revision)
                self.assertIsNone(manifest.enrollment)
                self.assertEqual(manifest.completions, (gate.RetirementCompletion(
                    "request-a", "previous-enrollment", "1", "verify", 1, filesystem, "b" * 64, BOOT),))

    def test_W04f_W10a_revision8_marker_survives_pending_and_active(self):
        self.set_revision8()
        baseline = self.manifest_text
        for status in ("pending", "active"):
            self.manifest_text = baseline + f"enrollment\tinstance-a\tenrollment-a\t/ledger/a\t{'a'*64}\t{status}\n"
            self.republish_revision8()
            with gate.lifecycle_acquisition(self.paths) as lock:
                observed = gate.observe_readiness(lock)
            self.assertEqual(observed.status, "current", observed.reason)
            self.assertEqual(observed.projection, (BOOT, (("scratch:verify", 2),
                             ("scratch:decompress", 1), ("scratch:diag", 1))))

    def test_revision8_ready_holds_during_unresolved_owner_publication(self):
        self.set_revision8()
        journal = put(self.manifest_path.with_name(gate.gateb_lock.OWNER_PUBLICATION), "private")
        journal.chmod(0o600)
        for pending in (True, False):
            with gate.lifecycle_acquisition(self.paths) as lock:
                observed = gate.observe_readiness(lock)
            self.assertEqual(observed.status, "unproved" if pending else "current", observed.reason)
            if pending:
                self.assertIn("held: owner publication unresolved", observed.reason)
                journal.unlink()

    def test_W03b_W04j_W32b_revision8_marker_tristate_and_loss(self):
        self.set_revision8()
        with gate.lifecycle_acquisition(self.paths) as lock:
            self.assertEqual(gate.observe_readiness(lock).status, "current")
            self.marker_path.unlink()
            absent = gate.observe_readiness(lock)
            self.assertEqual((absent.status, absent.projection), ("absent", None))
            self.marker_path.symlink_to(self.lock_path)
            unproved = gate.observe_readiness(lock)
            self.assertEqual(unproved.status, "unproved")
            with self.assertRaisesRegex(gate.gateb_lock.LockUnavailable, "readiness unproved"):
                _ = unproved.projection
            self.marker_path.unlink()
            self.republish_revision8()
            put(self.marker_path, self.marker_text.replace("verify 2 ", "verify 1 "))
            self.assertEqual(gate.observe_readiness(lock).status, "unproved")
            self.republish_revision8()
            self.manifest_path.with_name("serials.tsv").unlink()
            self.assertEqual(gate.observe_readiness(lock).status, "unproved")

    def test_W03b_revision8_missing_interior_generation_beneath_surviving_serial(self):
        self.set_revision8()
        self.assertEqual(len(gate.check_readiness(self.paths)), 4)
        previous = self.manifest_text
        self.manifest_text = "".join(row for row in previous.splitlines(keepends=True)
                                     if not row.startswith("ret\tverify\t1\t"))
        self.assertNotEqual(self.manifest_text, previous)
        self.republish_revision8()
        self.assertTrue(self.manifest_path.with_name("serials.tsv").is_file())
        with self.assertRaisesRegex(gate.HostUnknown, "manifest: generation history has a gap"):
            gate.check_readiness(self.paths)

    def test_W04h_RB02_revision8_policy_hold_and_bound_retirement(self):
        self.set_revision8()
        baseline = self.manifest_text
        for suffix in (f"incident\tincident-a\tverify\t2\n", "bound\tverify\t2\n"):
            self.manifest_text = baseline + suffix
            self.republish_revision8()
            with gate.lifecycle_acquisition(self.paths) as lock:
                self.assertEqual(gate.observe_readiness(lock).status, "unproved")


class MemoryPolicy(unittest.TestCase):
    def setUp(self):
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.paths = gate.HostPaths(proc=root / "proc", sys=root / "sys")
        self.inputs = {
            "swap": put(self.paths.proc / "swaps", "Filename\tType\tSize\tUsed\tPriority\n"),
            "resume": put(self.paths.sys / "power/resume", "0:0\n"),
            "hibernation": put(self.paths.sys / "power/state", "freeze mem\n"),
            "crash_kernel": put(self.paths.sys / "kernel/kexec_crash_loaded", "0\n"),
            "core_pattern": put(self.paths.proc / "sys/kernel/core_pattern", "core.%p\n"),
        }
        self.prctl = self.enterContext(patch.object(gate.ctypes, "CDLL")).return_value.prctl
        self.prctl.return_value = 0
        self.limits = self.enterContext(patch.object(gate.resource, "getrlimit", return_value=(0, 0)))

    def test_acceptable_and_disabled(self):
        self.assertEqual(set(gate.sample_memory_policy(self.paths).values()), {gate.Status.OK})
        put(self.inputs["hibernation"], "freeze mem disk\n")
        put(self.paths.sys / "power/disk", "[disabled]\n")
        self.assertEqual(gate.sample_memory_policy(self.paths)["hibernation"], gate.Status.OK)

    def test_each_policy_violation(self):
        put(self.paths.sys / "power/disk", "[platform] shutdown reboot suspend test_resume\n")
        violations = {
            "swap": "Filename\tType\tSize\tUsed\tPriority\n/swapfile file 1024 0 -2\n",
            "resume": "8:9\n",
            "hibernation": "freeze mem disk\n",
            "crash_kernel": "1\n",
            "core_pattern": "|/usr/share/apport/apport %p\n",
        }
        for name, value in violations.items():
            with self.subTest(check=name):
                original = self.inputs[name].read_bytes()
                put(self.inputs[name], value)
                states = gate.sample_memory_policy(self.paths)
                self.assertEqual({k for k, v in states.items() if v == gate.Status.VIOLATION}, {name})
                self.inputs[name].write_bytes(original)
        self.prctl.return_value = 1
        self.assertEqual(gate.sample_memory_policy(self.paths)["dumpable"], gate.Status.VIOLATION)
        self.prctl.return_value = 2
        self.assertEqual(gate.sample_memory_policy(self.paths)["dumpable"], gate.Status.VIOLATION)
        self.prctl.return_value = 0
        for limits in ((0, 1024), (1024, 1024)):
            with self.subTest(limits=limits):
                self.limits.return_value = limits
                self.assertEqual(gate.sample_memory_policy(self.paths)["core_limit"], gate.Status.VIOLATION)

    def test_core_pattern_file_counterfactuals(self):
        for pattern in ("|/usr/share/apport/apport %p", "@/run/core.sock", "@@/run/core.sock",
                        " |pipe", "", " /var/core", "core.%z", "/", "coré", "dir\tcore",
                        "./core.%%", "relative/core", "/var/core/bad@name", "core|name"):
            with self.subTest(pattern=pattern):
                put(self.inputs["core_pattern"], pattern + "\n")
                self.assertEqual(gate.sample_memory_policy(self.paths)["core_pattern"], gate.Status.VIOLATION)
        for pattern in ("core", "/var/core/core.%p.%t", "core.%%"):
            with self.subTest(pattern=pattern):
                put(self.inputs["core_pattern"], pattern + "\n")
                self.assertEqual(gate.sample_memory_policy(self.paths)["core_pattern"], gate.Status.OK)
        self.inputs["core_pattern"].write_bytes(b"core\xff\n")
        self.assertEqual(gate.sample_memory_policy(self.paths)["core_pattern"], gate.Status.VIOLATION)

    def test_malformed_and_missing_policy_inputs(self):
        header = "Filename\tType\tSize\tUsed\tPriority\n"
        for name, value in {
            "swap": header + "/good file 1024 0 -2\n/wrong file 1 bogus -2\n",
            "resume": "０:０\n",
            "hibernation": "freeze disk\n",
            "crash_kernel": "2\n",
            "core_pattern": "core\ntruncated",
        }.items():
            with self.subTest(check=name):
                put(self.inputs[name], value)
                self.assertEqual(gate.sample_memory_policy(self.paths)[name], gate.Status.UNKNOWN)
        put(self.inputs["swap"], "Filename\tType\tSize\n")
        self.assertEqual(gate.sample_memory_policy(self.paths)["swap"], gate.Status.UNKNOWN)
        self.prctl.return_value = -1
        self.limits.side_effect = OSError(errno.EIO, "unreadable")
        self.assertEqual(set(gate.sample_memory_policy(self.paths).values()), {gate.Status.UNKNOWN})


class Capacity(unittest.TestCase):
    def test_allocation_availability_rejects_unproved_mount_root(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = gate.HostPaths(mounts=Path(directory))
            root = paths.mounts / "instance"
            child = root / "custody"
            child.mkdir(parents=True)
            fd, child_fd = gate._open_directory(root), gate._open_directory(child)
            self.addCleanup(os.close, fd)
            self.addCleanup(os.close, child_fd)
            info = os.fstat(fd)
            device = os.major(info.st_dev), os.minor(info.st_dev)
            chain = gate.ChainObservation(fs_uuid(0), gate.ProtectionIdentity("instance", 1, "", None, ""),
                                          device, 7, gate.MountedGeometry(300, 200, 4096))
            with (patch.object(gate, "_mount_id", return_value=7) as mount_id,
                  patch.object(gate, "physical_availability") as read):
                self.assertIs(gate.allocation_availability(fd, chain, paths), read.return_value)
                read.assert_called_once_with(fd, geometry=chain.mounted_geometry)
                read.reset_mock()
                for descriptor, expected, held_mount, visible_mount in (
                    (child_fd, chain, 7, 7), (fd, replace(chain, device=(device[0], device[1] + 1)), 7, 7),
                    (fd, chain, 8, 7), (fd, chain, 7, 8),
                ):
                    with self.subTest(descriptor=descriptor, expected=expected,
                                      held_mount=held_mount, visible_mount=visible_mount):
                        mount_id.side_effect = lambda observed, _: held_mount if observed == descriptor else visible_mount
                        with self.assertRaisesRegex(gate.HostUnknown, "^capacity: allocation mount root unproved$"):
                            gate.allocation_availability(descriptor, expected, paths)
                read.assert_not_called()

    def test_physical_capacity_refuses_unproved_inherit_flag_before_statvfs(self):
        def inherited(_, __, value):
            struct.pack_into("=I", value, 0, 0x200)
            return 0

        with (patch.object(gate.fcntl, "ioctl") as ioctl,
              patch.object(gate.os, "fstatvfs") as statvfs):
            for response in (inherited, OSError(errno.ENOTTY, "unavailable"), lambda *args: 1):
                with self.subTest(response=response):
                    ioctl.side_effect = response
                    reason = "set" if response is inherited else "unreadable"
                    with self.assertRaisesRegex(gate.HostUnknown, f"^capacity: project inheritance {reason}$"):
                        gate.physical_availability(123)
            statvfs.assert_not_called()

    def test_capacity_bound_and_write_fault_are_distinct(self):
        counters = SimpleNamespace(f_frsize=4096, f_bavail=200, f_bfree=220, f_blocks=300,
                                   f_favail=2, f_ffree=3, f_files=200)
        with tempfile.TemporaryDirectory() as directory:
            fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
            self.addCleanup(os.close, fd)
            with (patch.object(gate.fcntl, "ioctl", return_value=0) as ioctl,
                  patch.object(gate.os, "fstatvfs", return_value=counters) as statvfs):
                available = gate.physical_availability(fd)
                self.assertEqual(available.bytes, 200 * 4096)
                self.assertEqual(gate.require_capacity(available, gate.CapacityDemand(200, 2, 4096)),
                                 gate.Availability(200, 2, 4096))
                ioctl.assert_called_once_with(fd, 0x801C581F, bytearray(28))
                statvfs.assert_called_once_with(fd)
                for demand in (gate.CapacityDemand(201, 1, 4096), gate.CapacityDemand(1, 3, 4096)):
                    with self.subTest(demand=demand):
                        with self.assertRaises(gate.CapacityBoundExceeded) as refused:
                            gate.require_capacity(available, demand)
                        self.assertEqual(refused.exception.demand, demand)
                        self.assertEqual(refused.exception.available, gate.Availability(200, 2, 4096))
                with self.assertRaisesRegex(gate.HostUnknown, "wrong allocation unit"):
                    gate.require_capacity(available, gate.CapacityDemand(1, 1, 512))
                counters.f_favail = -1
                with self.assertRaisesRegex(gate.HostUnknown, "invalid statvfs counters"):
                    gate.physical_availability(fd)
                counters.f_favail = 2
                statvfs.side_effect = OSError(errno.EIO, "no counters")
                with self.assertRaisesRegex(gate.HostUnknown, "statvfs unavailable"):
                    gate.physical_availability(fd)
                statvfs.side_effect = None
                writer = unittest.mock.Mock(side_effect=OSError(errno.ENOSPC, "injected at writer"))
                gate.require_capacity(available, gate.CapacityDemand(1, 1, 4096))
                with self.assertRaises(OSError) as failure:
                    writer(fd)
                self.assertEqual(failure.exception.errno, errno.ENOSPC)
                self.assertNotIsInstance(failure.exception, gate.CapacityBoundExceeded)
