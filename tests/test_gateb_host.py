"""Gate B host-helper witnesses. Fake trees substitute only host inputs."""

import errno
import fcntl
import hashlib
import os
from dataclasses import replace
from pathlib import Path
import json
import pwd
import shutil
import signal
import subprocess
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
        self.entry = gate.read_manifest(self.paths).current[0]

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
        if path in (self.manifest_path, self.marker_path, self.lock_path, self.lock_path.parent):
            owner = 1000 if path == self.change_owner else 0
            return SimpleNamespace(st_uid=owner, st_mode=info.st_mode, st_nlink=info.st_nlink,
                                   st_dev=info.st_dev, st_ino=info.st_ino)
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
        manifest = gate.read_manifest(self.paths)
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
        self.assertEqual(gate.read_manifest(self.paths).revision, 3)
        with self.assertRaisesRegex(gate.HostUnknown, "revision 7 required"):
            gate.check_readiness(self.paths)

    def test_revisions4_through6_diagnostic_only(self):
        for revision in (4, 5, 6):
            with self.subTest(revision=revision):
                legacy = self.manifest_text.replace("format\t7", f"format\t{revision}", 1)
                put(self.manifest_path, legacy.replace("\tyes\tno\tyes\n", "\tyes\tno\n"))
                self.assertEqual(gate.read_manifest(self.paths).revision, revision)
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
                    gate.read_manifest(self.paths)

    def test_untrusted_owner_metadata(self):
        self.change_owner = self.manifest_path
        with self.assertRaisesRegex(gate.HostUnknown, "root-owned regular file"):
            gate.read_manifest(self.paths)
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
    def test_capacity_bound_and_write_fault_are_distinct(self):
        counters = SimpleNamespace(f_frsize=4096, f_bavail=200, f_bfree=220, f_blocks=300,
                                   f_favail=2, f_ffree=3, f_files=200)
        with tempfile.TemporaryDirectory() as directory:
            fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
            self.addCleanup(os.close, fd)
            with patch.object(gate.os, "fstatvfs", return_value=counters) as statvfs:
                self.assertEqual(gate.require_capacity(fd, gate.CapacityDemand(200, 2, 4096)),
                                 gate.Availability(200, 2, 4096))
                statvfs.assert_called_once_with(fd)
                for demand in (gate.CapacityDemand(201, 1, 4096), gate.CapacityDemand(1, 3, 4096)):
                    with self.subTest(demand=demand):
                        with self.assertRaises(gate.CapacityBoundExceeded) as refused:
                            gate.require_capacity(fd, demand)
                        self.assertEqual(refused.exception.demand, demand)
                        self.assertEqual(refused.exception.available, gate.Availability(200, 2, 4096))
                with self.assertRaisesRegex(gate.HostUnknown, "wrong allocation unit"):
                    gate.require_capacity(fd, gate.CapacityDemand(1, 1, 512))
                counters.f_favail = -1
                with self.assertRaisesRegex(gate.HostUnknown, "invalid statvfs counters"):
                    gate.require_capacity(fd, gate.CapacityDemand(1, 1, 4096))
                counters.f_favail = 2
                statvfs.side_effect = OSError(errno.EIO, "no counters")
                with self.assertRaisesRegex(gate.HostUnknown, "statvfs unavailable"):
                    gate.require_capacity(fd, gate.CapacityDemand(1, 1, 4096))
                statvfs.side_effect = None
                writer = unittest.mock.Mock(side_effect=OSError(errno.ENOSPC, "injected at writer"))
                gate.require_capacity(fd, gate.CapacityDemand(1, 1, 4096))
                with self.assertRaises(OSError) as failure:
                    writer(fd)
                self.assertEqual(failure.exception.errno, errno.ENOSPC)
                self.assertNotIsInstance(failure.exception, gate.CapacityBoundExceeded)


# These command shims model device and mount observations as ordinary text.
# The real script owns its lock, control records, fsyncs, and recovery decisions.
OWNER_SHIM = r"""#!/usr/bin/python3
import fcntl
import json
import os
from pathlib import Path
import resource
import shutil
import sys

assert resource.getrlimit(resource.RLIMIT_CORE) == (0, 0)
root = Path(os.environ["UPMS_STUB_ROOT"])
program = Path(sys.argv[0]).name
args = sys.argv[1:]
fd = os.open(root / "run/upms-luks/lifecycle.lock", os.O_RDONLY)
try:
    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
except BlockingIOError:
    pass
else:
    sys.exit("owner did not hold the host-wide lock")
finally:
    os.close(fd)
with (root / "commands").open("a") as out:
    out.write(program + " " + args[0] + "\n")

def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value)

mapper = root / "dev/mapper"
sys_block = root / "sys/block"
sys_devices = root / "sys/dev/block"
mounts = root / "mounts.json"
rows = json.loads(mounts.read_text()) if mounts.exists() else []

if program == "cryptsetup":
    sub = args[0]
    if sub in {"luksUUID", "isLuks", "luksFormat"}:
        backing = args[-1]
        has_header = "user.stub_luks" in os.listxattr(backing)
        if sub == "luksUUID":
            print(os.getxattr(backing, "user.stub_luks").decode())
        elif sub == "isLuks":
            sys.exit(0 if has_header else 1)
        else:
            assert not has_header
            os.setxattr(backing, "user.stub_luks", args[args.index("--uuid") + 1].encode())
    elif sub == "open":
        backing, name = args[-2:]
        index = ("upms-instance", "upms-verify", "upms-decompress", "upms-diag").index(name)
        device, loop_device = f"253:{index}", f"7:{index}"
        dm = sys_block / f"dm-{index}"
        loop = sys_block / f"loop{index}"
        assert not dm.exists()
        assert not (mapper / name).exists()
        if index == 0:
            assert args[args.index("--key-file") + 1] == str(root / "etc/upms-luks/instance.key")
            prefix = "CRYPT-LUKS2-" + os.getxattr(backing, "user.stub_luks").decode().replace("-", "")
            if "user.stub_fs" in os.listxattr(backing):
                put(dm / "fs", os.getxattr(backing, "user.stub_fs").decode())
        else:
            assert args[args.index("--key-file") + 1] == "/dev/urandom"
            assert args[args.index("--keyfile-size") + 1] == "64"
            assert args[args.index("--cipher") + 1] == "aes-xts-plain64"
            prefix = "CRYPT-PLAIN"
        put(dm / "dm/name", name)
        put(dm / "dm/uuid", prefix + "-" + name)
        put(dm / "dev", device)
        put(loop / "dev", loop_device)
        put(loop / "loop/backing_file", backing + "\n")
        put(loop / "loop/offset", "0\n")
        put(loop / "loop/sizelimit", "0\n")
        (dm / "slaves").mkdir()
        (dm / "slaves" / loop.name).symlink_to(loop)
        sys_devices.mkdir(parents=True, exist_ok=True)
        (sys_devices / device).symlink_to(dm)
        (sys_devices / loop_device).symlink_to(loop)
        put(mapper / name, device)
    elif sub == "close":
        path = mapper / args[1]
        device = path.read_text()
        assert not any(row["maj:min"] == device for row in rows)
        minor = device.split(":")[1]
        shutil.rmtree((sys_devices / device).resolve())
        shutil.rmtree((sys_devices / ("7:" + minor)).resolve())
        (sys_devices / device).unlink()
        (sys_devices / ("7:" + minor)).unlink()
        path.unlink()
    else:
        raise AssertionError(args)
elif program == "findmnt":
    print(json.dumps({"filesystems": rows}))
elif program == "fallocate":
    replace_source = root / "replace-source-on-fallocate"
    if replace_source.exists():
        with (root / "upms-luks.sh").open("ab") as source:
            source.write(b"\n# fixture changed the source after verification\n")
        replace_source.unlink()
    with open(args[-1], "r+b") as stream:
        stream.write(bytes(int(args[1].rstrip("G")) * 4096))
elif program in {"blkid", "mkfs.ext4", "e2fsck", "dumpe2fs"}:
    path = Path(args[-1])
    fs = (sys_devices / path.read_text()) / "fs"
    if program == "blkid":
        if not fs.exists():
            sys.exit(2)
        print("UUID=" + fs.read_text() + "\nTYPE=ext4")
    elif program == "mkfs.ext4":
        value = args[args.index("-U") + 1]
        assert not fs.exists()
        put(fs, value)
        if path.name == "upms-instance":
            backing = (sys_block / "loop0/loop/backing_file").read_text().rstrip("\n")
            os.setxattr(backing, "user.stub_fs", value.encode())
    else:
        assert fs.exists()
        if program == "dumpe2fs":
            measured_uuid = "wrong" if (root / "wrong-feature-uuid").exists() else fs.read_text()
            features = "extents" if (root / "no-metadata-csum").exists() else "extents metadata_csum"
            print("Filesystem UUID: " + measured_uuid + "\nFilesystem features: " + features)
elif program == "mount":
    source, target = args[-2:]
    assert not any(row["target"] == target for row in rows)
    rows.append({"target": target, "source": source, "fsroot": "/", "fstype": "ext4",
                 "maj:min": Path(source).read_text()})
    mounts.write_text(json.dumps(rows))
    (Path(target) / "lost+found").mkdir(mode=0o700)
elif program == "umount":
    assert any(row["target"] == args[0] for row in rows)
    mounts.write_text(json.dumps([row for row in rows if row["target"] != args[0]]))
    Path(args[0]).chmod(0o755)
    lost = Path(args[0]) / "lost+found"
    if lost.is_dir() and not any(lost.iterdir()):
        lost.rmdir()
elif program == "systemctl":
    assert args[0] in {"daemon-reload", "enable", "stop", "disable"}
    if args[0] != "daemon-reload":
        assert (root / "etc/systemd/system" / args[1]).is_file()
    if args[0] == "enable":
        put(root / "unit-enabled", "yes")
    elif args[0] == "disable":
        (root / "unit-enabled").unlink(missing_ok=True)
else:
    raise AssertionError(program)
"""


@unittest.skipIf(os.geteuid() == 0, "owner tool stub requires an unprivileged user")
class OwnerTool(unittest.TestCase):
    COMMANDS = ("cryptsetup", "findmnt", "fallocate", "blkid", "mkfs.ext4", "e2fsck", "dumpe2fs", "mount", "umount", "systemctl")
    SCRIPT = Path(__file__).resolve().parents[1] / "ops-draft/upms-luks.sh"

    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="upms-luks-test-", dir="/tmp")))
        self.scratch = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.source = self.root / "upms-luks.sh"
        shutil.copyfile(self.SCRIPT, self.source)
        self.source.chmod(0o700)
        self.source_digest = hashlib.sha256(self.source.read_bytes()).hexdigest()
        shim = put(self.root / "shims/driver", OWNER_SHIM)
        shim.chmod(0o700)
        for command in self.COMMANDS:
            (shim.parent / command).symlink_to(shim.name)
        self.boot_path = put(self.root / "proc/sys/kernel/random/boot_id", BOOT + "\n")
        self.pattern = put(self.root / "proc/sys/kernel/core_pattern", "core.%p\n")
        put(self.root / "proc/swaps", "Filename Type Size Used Priority\n")
        put(self.root / "sys/power/state", "freeze mem\n")
        put(self.root / "sys/power/resume", "0:0\n")
        put(self.root / "sys/kernel/kexec_crash_loaded", "0\n")
        self.ready = self.root / "run/upms-luks/ready"
        self.manifest = self.root / "etc/upms-luks.d/manifest.tsv"
        self.state = self.root / "etc/upms-luks/owner-v7.json"
        self.trace = self.root / "trace"
        self.owner_name = pwd.getpwuid(os.getuid()).pw_name

    def invoke(self, *args, status=0, kill=None, occurrence=1, pass_owner=True):
        if kill:
            put(self.root / "kill", f"{kill} {occurrence}\n")
        if args == ("setup",):
            args = (*args, "--expect-sha256", self.source_digest)
        if pass_owner and args[0] in ("setup", "open", "rekey", "teardown") and "--owner-user" not in args:
            args = (*args, "--owner-user", self.owner_name)
        result = subprocess.run(["/bin/bash", self.source, "--stub", self.root, *args],
                                capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, status, (args, kill, result.stdout, result.stderr))
        if kill:
            self.assertFalse((self.root / "kill").exists())
        return result

    def snapshot(self):
        snapshot = self.scratch / "snapshot"
        shutil.copytree(self.root, snapshot, symlinks=True)
        self.addCleanup(shutil.rmtree, snapshot, True)
        return snapshot

    def reset(self, snapshot):
        shutil.rmtree(self.root)
        shutil.copytree(snapshot, self.root, symlinks=True)
        if self.state.exists():
            # A copied fixture has new backing inodes. Rebind only the
            # snapshot environment here; tests exercise mismatch separately.
            state = json.loads(self.state.read_text())
            store = self.root / "var/lib/upms-luks"
            info = store.stat()
            state["store_identity"] = [info.st_dev, info.st_ino]
            for name in state["backings"]:
                info = (store / (name + ".img")).stat()
                state["backings"][name] = [info.st_dev, info.st_ino]
            self.state.write_text(json.dumps(state))

    def settled(self):
        manifest = gate.parse_manifest(self.manifest.read_bytes())
        boot, digest, marked = gate._marker(self.ready.read_bytes())
        self.assertEqual(boot, self.boot_path.read_text().strip())
        self.assertEqual(digest, hashlib.sha256(self.manifest.read_bytes()).hexdigest())
        self.assertEqual({entry.name for entry in manifest.current}, set(gate.ALLOCATIONS))
        self.assertTrue(all(entry.preallocated for entry in manifest.current))
        self.assertTrue(all(entry.metadata_csum for entry in manifest.current))
        self.assertEqual(marked, {entry.name: (entry.protection.generation, entry.filesystem_uuid)
                                  for entry in manifest.current})
        self.assertTrue((self.root / "unit-enabled").exists())
        return manifest

    def write_request(self, generation, request="req-1", *, enrollment="enrollment", attempt="1", digest="a" * 64):
        fields = (request, enrollment, attempt, generation.name, str(generation.protection.generation),
                  generation.filesystem_uuid, digest)
        path = put(self.root / f"requests/{request}.tsv", "\t".join(fields) + "\n")
        path.chmod(0o600)
        return path

    def change_boot(self, *, survive=False, index=80):
        # Preserve the kernel topology optionally to exercise the owner's
        # explicit close pass. Normally reboot removes all simulated mappings.
        put(self.boot_path, fs_uuid(index) + "\n")
        if not survive:
            for path in ("sys/block", "sys/dev/block", "dev/mapper"):
                shutil.rmtree(self.root / path, ignore_errors=True)
            (self.root / "mounts.json").unlink(missing_ok=True)
            for target in (self.root / "mnt/upms").iterdir():
                target.chmod(0o755)
                lost = target / "lost+found"
                if lost.is_dir() and not any(lost.iterdir()):
                    lost.rmdir()
        self.ready.unlink(missing_ok=True)

    def points(self):
        seen = {}
        for point in self.trace.read_text().splitlines():
            seen[point] = seen.get(point, 0) + 1
            yield point, seen[point]

    def witness_policy(self, command, *args):
        from upms import gateb_protocol as protocol

        state = json.loads(self.state.read_text())
        if not state.get("policy_sample") or not state["policy_sample"][1]:
            return False
        self.invoke(command, *args, status=1)
        incident = gate.parse_manifest(self.manifest.read_bytes()).incident
        row = protocol._record("policy_taint_observed", 0,
                               (incident.identity, tuple(("scratch:" + name, gen)
                                                         for name, gen in incident.affected), "a" * 64),
                               state.get("policy_tail", protocol.ZERO))
        path = self.root / "requests" / f"policy-{incident.identity}.json"
        put(path, protocol.encode_record(row).decode("ascii"))
        path.chmod(0o600)
        return True

    def resume_setup(self):
        if self.witness_policy("setup"):
            self.change_boot()
        self.invoke("setup")
        self.settled()

    def test_setup_kill_and_resume_at_every_checkpoint(self):
        snapshot = self.snapshot()
        self.invoke("setup")
        self.settled()
        points = list(self.points())
        for point, occurrence in points:
            with self.subTest(point=point, occurrence=occurrence):
                self.reset(snapshot)
                self.invoke("setup", kill=point, occurrence=occurrence, status=-signal.SIGKILL)
                if point != "ready":
                    self.assertFalse(self.ready.exists())
                if point.startswith("backing-created-"):
                    name = point.removeprefix("backing-created-")
                    self.assertIn("unadmitted backing", self.invoke("setup", status=1).stderr)
                    (self.root / f"var/lib/upms-luks/{name}.img").unlink()
                self.resume_setup()
        print(f"owner stub setup kill placements: {len(points)}", flush=True)

    def test_boot_kill_and_resume_at_every_checkpoint(self):
        self.invoke("setup")
        previous = {entry.name: entry for entry in self.settled().current}
        self.change_boot(survive=True)
        self.trace.unlink()
        snapshot = self.snapshot()
        self.invoke("open")
        points = list(self.points())
        for point, occurrence in points:
            with self.subTest(point=point, occurrence=occurrence):
                self.reset(snapshot)
                self.invoke("open", kill=point, occurrence=occurrence, status=-signal.SIGKILL)
                if point != "ready":
                    self.assertFalse(self.ready.exists())
                if self.witness_policy("open"):
                    self.change_boot(index=81)
                self.invoke("open")
                after = self.settled()
                self.assertEqual(next(entry for entry in after.current if entry.name == "instance"), previous["instance"])
                for name in gate.ALLOCATIONS[1:]:
                    old = previous[name]
                    retired = next(entry for entry in after.retired if entry.filesystem_uuid == old.filesystem_uuid)
                    self.assertEqual((retired.reason, retired.request_id), ("restart", None))
                    self.assertNotEqual(next(entry.filesystem_uuid for entry in after.current if entry.name == name),
                                        old.filesystem_uuid)
        print(f"owner stub boot kill placements: {len(points)}", flush=True)

    def test_request_kill_and_retry_at_every_checkpoint(self):
        self.invoke("setup")
        previous = next(entry for entry in self.settled().current if entry.name == "verify")
        request = self.write_request(previous)
        self.trace.unlink()
        snapshot = self.snapshot()
        self.invoke("rekey", "req-1")
        points = list(self.points())
        for point, occurrence in points:
            with self.subTest(point=point, occurrence=occurrence):
                self.reset(snapshot)
                self.invoke("rekey", "req-1", kill=point, occurrence=occurrence, status=-signal.SIGKILL)
                if point != "ready":
                    self.assertFalse(self.ready.exists())
                policy_gap = json.loads(self.state.read_text()).get("policy_sample")
                if point == "request-closed" or policy_gap:
                    if policy_gap:
                        self.assertTrue(self.witness_policy("open"))
                    else:
                        self.assertIn("held:", self.invoke("rekey", "req-1", status=1).stderr)
                    self.assertFalse(self.ready.exists())
                    self.change_boot()
                    self.invoke("open")
                    manifest = self.settled()
                    if point == "request-closed":
                        self.assertFalse(manifest.completions)
                        self.assertEqual(manifest.retired[0].reason, "restart")
                else:
                    completed = json.loads(self.invoke("rekey", "req-1").stdout)
                    self.assertEqual(completed["fields"][5], previous.filesystem_uuid)
                    if not self.ready.exists():
                        self.invoke("open")
                    manifest = self.settled()
                    self.assertEqual(manifest.completions[0].request_id, "req-1")
                    self.assertTrue(request.exists())
                    before = self.state.read_bytes(), self.ready.read_bytes(), self.manifest.read_bytes()
                    self.invoke("rekey", "req-1")
                    self.assertEqual(before, (self.state.read_bytes(), self.ready.read_bytes(), self.manifest.read_bytes()))
        print(f"owner stub retirement kill placements: {len(points)}", flush=True)

    def test_repeated_recovery_kills_and_reboot_during_boot(self):
        self.invoke("setup")
        verify = next(entry for entry in self.settled().current if entry.name == "verify")
        self.write_request(verify)
        self.invoke("rekey", "req-1", kill="request-unmounted", status=-signal.SIGKILL)
        self.invoke("rekey", "req-1", kill="close-receipt", status=-signal.SIGKILL)
        self.invoke("rekey", "req-1", kill="mounted-verify", status=-signal.SIGKILL)
        self.invoke("rekey", "req-1")
        self.change_boot(index=81)
        self.invoke("open", kill="open-intent-verify", status=-signal.SIGKILL)
        reserved = json.loads(self.state.read_text())["volumes"]["verify"][-1]["fs"]
        self.change_boot(index=82)
        self.invoke("open", kill="boot-retire-verify", status=-signal.SIGKILL)
        self.invoke("open")
        manifest = self.settled()
        self.assertIn((reserved, "restart"), {(entry.filesystem_uuid, entry.reason) for entry in manifest.retired})
        self.assertEqual(len(manifest.completions), 1)

    def test_wrong_generation_request_and_restore_refuse(self):
        self.invoke("setup")
        current = {entry.name: entry for entry in self.settled().current}
        req = self.write_request(current["verify"])
        original = req.read_text()
        fs = self.root / "sys/block/dm-1/fs"
        put(fs, fs_uuid(85))
        self.assertIn("unverified", self.invoke("rekey", "req-1", status=1).stderr)
        put(fs, current["verify"].filesystem_uuid)
        put(req, original.replace("req-1", "req-2"))
        self.assertIn("invalid", self.invoke("rekey", "req-1", status=1).stderr)
        put(req, original.replace("\t1\t", "\t2\t"))
        self.assertIn("actual current generation", self.invoke("rekey", "req-1", status=1).stderr)
        put(req, original)
        self.invoke("rekey", "req-1", kill="close-intent", status=-signal.SIGKILL)
        put(req, original.replace("\t1\tverify", "\t2\tverify"))
        self.assertIn("changed request", self.invoke("rekey", "req-1", status=1).stderr)
        put(req, original)
        put(fs, fs_uuid(85))
        self.assertIn("before close", self.invoke("rekey", "req-1", status=1).stderr)
        put(fs, current["verify"].filesystem_uuid)
        self.invoke("rekey", "req-1")
        req.unlink()
        self.invoke("rekey", "req-1")
        for operation in ("close", "destroy"):
            self.assertIn("held:", self.invoke(operation, status=1).stderr)
        self.settled()
        self.invoke("restore", "instance", kill="restore-event", status=-signal.SIGKILL)
        self.assertFalse(self.ready.exists())
        self.assertIn("restore event", self.invoke("open", status=1).stderr)
        self.invoke("restore", "instance")
        self.assertEqual(gate.parse_manifest(self.manifest.read_bytes()).restores,
                         (gate.RestoreEvent(1, "instance", BOOT),))
        self.assertFalse(self.ready.exists())

    def test_existing_instance_key_and_identity_survive_setup(self):
        backing = put(self.root / "var/lib/upms-luks/instance.img", "a" * (8 * 4096))
        os.setxattr(backing, "user.stub_luks", LUKS.encode())
        os.setxattr(backing, "user.stub_fs", fs_uuid(12).encode())
        backing.parent.parent.parent.chmod(0o755)
        backing.parent.parent.chmod(0o755)
        backing.parent.chmod(0o700)
        backing.chmod(0o600)
        key = self.root / "etc/upms-luks/instance.key"
        key.parent.mkdir(parents=True, mode=0o700)
        key.touch(mode=0o400)
        key.chmod(0o600)
        key.write_bytes(bytes(64))
        key.chmod(0o400)
        key_info = key.stat()
        put(self.manifest, f"cur\tinstance\t1\tluks2\t{LUKS}\t{fs_uuid(12)}\t{backing}\t8G\t{AT}\n")
        self.manifest.parent.chmod(0o755)
        self.manifest.chmod(0o644)
        self.invoke("setup")
        instance = self.settled().current[0]
        self.assertEqual((instance.protection.luks_uuid, instance.filesystem_uuid, instance.opened_utc),
                         (LUKS, fs_uuid(12), AT))
        self.assertEqual((key.stat().st_ino, key.stat().st_mtime_ns), (key_info.st_ino, key_info.st_mtime_ns))
        self.assertEqual(tuple(os.getxattr(backing, k).decode() for k in ("user.stub_luks", "user.stub_fs")),
                         (LUKS, fs_uuid(12)))
        self.assertNotIn("cryptsetup luksFormat", (self.root / "commands").read_text())

    def test_owner_operation_waits_for_shared_lifecycle_lock(self):
        self.invoke("status")
        with (self.root / "run/upms-luks/lifecycle.lock").open("rb") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_SH)
            command = ["/bin/bash", self.source, "--stub", self.root, "status"]
            with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as process:
                try:
                    with self.assertRaises(subprocess.TimeoutExpired):
                        process.communicate(timeout=0.3)
                finally:
                    fcntl.flock(lock.fileno(), fcntl.LOCK_UN)
                stdout, stderr = process.communicate(timeout=10)
                self.assertEqual((process.returncode, stderr), (0, ""))
                self.assertEqual(stdout, "readiness marker absent\n")

    def test_policy_reports_items_then_projects_only_witnessed_taint(self):
        self.invoke("setup")
        opened = (self.root / "commands").read_text().count("cryptsetup open\n")
        put(self.pattern, "@/run/core.sock\n")
        put(self.root / "proc/swaps", "Filename Type Size Used Priority\n/swap file 1 0 0\n")
        put(self.root / "sys/power/resume", "1:2\n")
        put(self.root / "sys/power/state", "freeze disk\n")
        put(self.root / "sys/kernel/kexec_crash_loaded", "1\n")
        result = self.invoke("open", status=1)
        for item in ("active swap", "resume device", "hibernation", "crash kernel", "core pattern"):
            self.assertIn(item, result.stderr)
        self.assertNotIn("/swap", result.stderr)
        self.assertFalse(self.ready.exists())
        manifest = gate.parse_manifest(self.manifest.read_bytes())
        self.assertIsNotNone(manifest.incident)
        self.assertFalse(any(entry.tainted for entry in manifest.current))
        self.assertTrue(self.witness_policy("open"))
        self.invoke("open", status=1)
        current = gate.parse_manifest(self.manifest.read_bytes()).current
        self.assertEqual({entry.name for entry in current if entry.tainted}, set(gate.ALLOCATIONS[1:]))
        self.assertEqual((self.root / "commands").read_text().count("cryptsetup open\n"), opened)

    def test_setup_digest_source_and_store_identity(self):
        result = self.invoke("setup", "--expect-sha256", "0" * 64, status=1)
        self.assertIn("SHA-256 mismatch", result.stderr)
        self.assertFalse(self.state.exists())
        parent = self.source.parent / "unsafe"
        parent.mkdir(mode=0o770)
        parent.chmod(0o770)
        self.source = Path(shutil.copyfile(self.source, parent / self.source.name))
        self.assertIn("untrusted directory", self.invoke("setup", status=1).stderr)
        self.source = self.root / "upms-luks.sh"
        self.invoke("setup")
        self.assertEqual((self.root / "usr/local/sbin/upms-luks").read_bytes(), self.source.read_bytes())
        store = self.root / "var/lib/upms-luks"
        backing = store / "verify.img"
        backup = store / "verify-distinct"
        backing.rename(backup)
        shutil.copy2(backup, backing)
        self.assertIn("backing identity differs", self.invoke("open", status=1).stderr)
        backing.unlink()
        backup.rename(backing)
        store.rename(store.with_name("old-store"))
        shutil.copytree(store.with_name("old-store"), store)
        self.assertIn("store identity differs", self.invoke("open", status=1).stderr)

    def test_setup_installs_the_verified_buffer_even_if_source_changes(self):
        expected = self.source.read_bytes()
        trigger = put(self.root / "replace-source-on-fallocate", "fixture")
        self.invoke("setup")
        self.assertFalse(trigger.exists())
        self.assertNotEqual(self.source.read_bytes(), expected)
        self.assertEqual((self.root / "usr/local/sbin/upms-luks").read_bytes(), expected)

    def test_teardown_needs_current_unbound_authority_and_no_restore(self):
        self.invoke("setup")
        current = self.settled().current[1]
        outstanding = self.write_request(current)
        original = self.snapshot()
        self.invoke("restore", "instance")
        self.assertIn("restore event", self.invoke("teardown", status=1).stderr)
        self.reset(original)
        self.assertIn("waiting for supervisor", self.invoke("teardown", status=1).stderr)
        self.assertFalse(self.ready.exists())
        self.assertIn("teardown is awaiting", self.invoke("rekey", "req-1", status=1).stderr)
        _, incident, digest = (self.root / "etc/upms-luks.d/teardown.tsv").read_text().strip().split("\t")
        path = put(self.root / "requests/teardown.tsv", f"unbound-disposable\twrong\t{digest}\n")
        path.chmod(0o600)
        self.assertIn("unbound", self.invoke("teardown", status=1).stderr)
        put(path, f"bound-disposable\t{incident}\t{digest}\n")
        self.assertIn("unbound", self.invoke("teardown", status=1).stderr)
        put(path, f"unbound-disposable\t{incident}\t{digest}\n")
        self.assertIn("outstanding requests", self.invoke("teardown", status=1).stderr)
        outstanding.unlink()
        self.invoke("teardown", kill="teardown-remove-verify", status=-signal.SIGKILL)
        self.invoke("teardown", kill="teardown-unit-removed", status=-signal.SIGKILL)
        self.invoke("teardown")
        for removed in (self.manifest, self.state, self.ready, self.state.parent / "instance.key",
                        self.manifest.parent / "teardown.tsv", self.root / "usr/local/sbin/upms-luks",
                        self.root / "etc/systemd/system/upms-luks.service", self.root / "unit-enabled"):
            self.assertFalse(removed.exists(), removed)
        self.assertEqual(list((self.root / "var/lib/upms-luks").iterdir()), [])
        self.assertTrue(path.exists())
        self.assertTrue((self.ready.parent / "lifecycle.lock").is_file())
        self.assertIn("owner state absent", self.invoke("open", status=1).stderr)
        path.unlink()
        with self.source.open("ab") as source:
            source.write(b"\n# second reviewed draft in the fixture\n")
        self.source_digest = hashlib.sha256(self.source.read_bytes()).hexdigest()
        self.invoke("setup")
        self.settled()

    def test_never_enrolled_teardown_refuses_bound_or_nonmatching_evidence(self):
        self.invoke("setup")
        self.assertEqual(self.settled().revision, 7)
        self.assertEqual(json.loads(self.state.read_text())["version"], 7)
        clean = self.manifest.read_text()
        saved = self.snapshot()
        for extra, reason in (
            ("enrollment\texample\tenrollment-1\n", "waiting for supervisor"),
            ("bound\tverify\t1\n", "bound generation"),
            ("unrecognized\trow\n", "unrecognized owner manifest"),
        ):
            with self.subTest(extra=extra):
                put(self.manifest, clean + extra)
                self.assertIn(reason, self.invoke("teardown", status=1).stderr)
                self.assertTrue((self.root / "var/lib/upms-luks/instance.img").exists())
                if extra.startswith(("enrollment", "bound")) and "waiting" not in reason:
                    self.assertIn("lifecycle owner", self.invoke("open", status=1).stderr)
                    self.assertEqual(self.manifest.read_text(), clean + extra)
                self.reset(saved)
        self.invoke("teardown", kill="teardown-remove-verify", status=-signal.SIGKILL)
        self.invoke("teardown")
        self.assertFalse((self.manifest.parent / "teardown.tsv").exists())
        self.assertFalse(self.manifest.exists())
        self.assertFalse(self.state.exists())

    def test_owner_measures_ext4_feature_on_exact_generation(self):
        for marker, reason in (("no-metadata-csum", "metadata_csum is absent"),
                               ("wrong-feature-uuid", "measurement UUID differs")):
            with self.subTest(marker=marker):
                path = put(self.root / marker, "fault")
                self.assertIn(reason, self.invoke("setup", status=1).stderr)
                self.assertFalse(self.ready.exists())
                path.unlink()
        self.invoke("setup")
        self.settled()

    def test_never_enrolled_teardown_checks_contents_even_with_clean_manifest(self):
        self.invoke("setup")
        saved = self.snapshot()
        for relative in ("instance/.registration-nonce", "verify/payload", "diag/lost+found/recovered"):
            with self.subTest(relative=relative):
                put(self.root / "mnt/upms" / relative, "unaccounted content")
                self.assertIn("waiting for supervisor", self.invoke("teardown", status=1).stderr)
                self.assertTrue((self.root / "var/lib/upms-luks/instance.img").exists())
                self.assertTrue((self.root / "mnt/upms" / relative).exists())
                self.reset(saved)

    def test_teardown_republishes_lagging_projection_from_locked_state(self):
        self.invoke("setup", kill="current-diag", status=-signal.SIGKILL)
        self.assertTrue(gate.parse_manifest(self.manifest.read_bytes()).openings)
        self.invoke("teardown", kill="manifest", status=-signal.SIGKILL)
        self.assertFalse(gate.parse_manifest(self.manifest.read_bytes()).openings)
        self.assertNotIn("teardown_pending", json.loads(self.state.read_text()))
        self.invoke("teardown")
        self.assertFalse(self.state.exists())

    def test_teardown_reports_absent_manifest_without_deletion(self):
        self.assertIn("no owner manifest", self.invoke("teardown", status=1).stderr)
        self.invoke("setup", kill="setup-state", status=-signal.SIGKILL)
        self.assertTrue(self.state.exists())
        self.assertFalse(self.manifest.exists())
        self.assertIn("no owner manifest", self.invoke("teardown", status=1).stderr)
        self.assertTrue(self.state.exists())

    def test_teardown_skips_uninstalled_unit(self):
        self.invoke("setup", kill="open-intent-visible-verify", status=-signal.SIGKILL)
        self.assertFalse((self.root / "etc/systemd/system/upms-luks.service").exists())
        self.invoke("teardown")
        self.assertFalse((self.manifest.parent / "teardown.tsv").exists())
        self.assertFalse(self.state.exists())
        self.assertNotIn("systemctl ", (self.root / "commands").read_text())

    def test_teardown_holds_after_unverifiable_mount_intent(self):
        self.invoke("setup", kill="mount-intent-verify", status=-signal.SIGKILL)
        self.assertTrue(json.loads(self.state.read_text())["volumes"]["verify"][-1]["mount_intent"])
        result = self.invoke("teardown", status=1)
        self.assertIn("waiting for supervisor", result.stderr)
        self.assertTrue((self.root / "var/lib/upms-luks/verify.img").exists())

    def test_teardown_removes_unit_published_before_installed_flag(self):
        self.invoke("setup", kill="install-unit", status=-signal.SIGKILL)
        unit = self.root / "etc/systemd/system/upms-luks.service"
        self.assertTrue(unit.exists())
        self.assertFalse(json.loads(self.state.read_text())["installed"])
        self.assertFalse(self.ready.exists())
        manifest = gate.parse_manifest(self.manifest.read_bytes())
        self.assertEqual({entry.name for entry in manifest.current}, set(gate.ALLOCATIONS))
        self.assertFalse(manifest.openings)
        self.invoke("teardown")
        self.assertFalse((self.manifest.parent / "teardown.tsv").exists())
        self.assertFalse(unit.exists())
        self.assertFalse(self.state.exists())
        self.assertIn("systemctl disable\n", (self.root / "commands").read_text())

    def test_owner_account_required_and_used_by_boot_unit(self):
        for arguments in (("setup",), ("open",), ("rekey", "request"), ("teardown",)):
            self.assertIn("requires --owner-user", self.invoke(*arguments, pass_owner=False, status=1).stderr)
        self.assertIn("getent", self.invoke("setup", "--expect-sha256", self.source_digest,
                                           "--owner-user", "0", status=1).stderr)
        self.assertFalse(self.state.exists())
        self.invoke("setup")
        unit = (self.root / "etc/systemd/system/upms-luks.service").read_text()
        self.assertIn(f"ExecStart=/usr/local/sbin/upms-luks open --owner-user {self.owner_name}\n", unit)
        self.assertIn("TimeoutStartSec=10min\n", unit)

    def test_backing_first_creation_excludes_an_unadmitted_file(self):
        self.invoke("setup", kill="allocate-intent-instance", status=-signal.SIGKILL)
        path = put(self.root / "var/lib/upms-luks/instance.img", "unadmitted")
        path.chmod(0o600)
        self.assertIn("unadmitted backing", self.invoke("setup", status=1).stderr)
        self.assertEqual(path.read_text(), "unadmitted")

    def test_stub_records_replay_through_strict_reader_and_model(self):
        from tests import test_gateb_protocol as fixture
        from upms import gateb_protocol as p

        def read():
            return gate.parse_manifest(self.manifest.read_bytes())

        def role(name):
            return "scratch:" + name

        def decoded(row):
            return p.decode_record(p.encode_record(row))

        def compare(manifest, state):
            current = {(role(entry.name), entry.protection.generation):
                       (entry.filesystem_uuid, entry.tainted)
                       for entry in manifest.current if entry.name != "instance"}
            retired = {(role(entry.name), entry.generation):
                       (entry.filesystem_uuid, entry.reason, entry.request_id or "", entry.tainted)
                       for entry in manifest.retired}
            openings = {(role(entry.name), entry.generation):
                        (entry.filesystem_uuid, entry.boot_id, entry.intent, entry.tainted)
                        for entry in manifest.openings}
            row = p._record("owner_manifest_observed", 0, (tuple(current.items()), tuple(retired.items()),
                                                          tuple(openings.items())), p.ZERO)
            self.assertEqual(decoded(row), row)
            for slot in state.scratches:
                for gen in slot.generations:
                    ref = (slot.role, gen.number)
                    if gen.retired_by:
                        self.assertEqual(retired.pop(ref), (gen.filesystem, gen.retired_by,
                                         gen.close_request if gen.retired_by == "rekey" else "", gen.tainted))
                    elif slot.current == gen.number:
                        self.assertEqual(current.pop(ref), (gen.filesystem, gen.tainted))
                    else:
                        self.assertEqual(openings.pop(ref), (gen.filesystem, slot.opening[1],
                                                            slot.open_intent, gen.tainted))
            self.assertFalse(current or retired or openings)
            self.assertEqual(tuple(decoded(row) for row in state.ledger.records), state.ledger.records)
            self.assertEqual(tuple(decoded(row) for row in state.policy_log.records), state.policy_log.records)

        self.invoke("setup")
        setup = self.settled()
        scratch = tuple(p.Scratch(role(entry.name), (p.Generation(
            entry.protection.generation, filesystem=entry.filesystem_uuid),), entry.protection.generation,
            entry.protection.generation, replace(fixture.directory(role(entry.name), 1),
                                                 filesystem=entry.filesystem_uuid))
                        for entry in setup.current if entry.name != "instance")
        state = p.initial_state(instance="example", ledger_path="external-ledger",
                                directories=tuple(fixture.directory(name) for name in p.PERSISTENT_ROLES),
                                scratches=scratch, boot=BOOT)
        compare(setup, state)
        fixture.plan(state, p.Action.AUTHORIZE)
        state = fixture.enroll(state)
        state = fixture.observe_trace(state, None, "no target write")
        first = fixture.act(fixture.act(state, p.Action.PREPARE), p.Action.RESCIND)
        state = fixture.act(fixture.settle(first), p.Action.PREPARE)
        # Exercise second-attempt proof identities with the same disposable
        # host fixture. The model has a pinned target with no write.
        state = fixture.settle(state)
        self.assertEqual(fixture.phase(state).attempt, 2)
        self.assertNotEqual(p._checked_proof(state, fixture.evidence(state), p.Check.ABANDON),
                            fixture.rows(first)[-1].data[-1])
        # Use the same fixture pins for a separate, model-only written selection.
        written = state
        for action in (p.Action.INVENTORY, p.Action.READER, p.Action.IMAGE):
            written = fixture.settle(fixture.act(written, action))
        started = fixture.append_decision(written, p.Action.START)
        projection = fixture.classify(started).step
        substitute = fixture.with_proof_digest(fixture.evidence(started), p.Check.IMAGE, "f" * 64)
        self.assertEqual(p.reconcile(started, substitute).reason, "image_revalidation_required")
        with self.assertRaisesRegex(p.Refused, "recorded_proof_revalidation_required"):
            p.apply(started, projection, actor=p.Actor.SUPERVISOR, evidence=substitute)
        started = fixture.settle(started)
        substitute = fixture.with_proof_digest(fixture.evidence(started), p.Check.IMAGE, "f" * 64)
        with self.assertRaisesRegex(p.Refused, "image_revalidation_required"):
            p.begin(started, p.Action.WRITE, substitute, actor=p.Actor.SUPERVISOR)
        written = fixture.settle(fixture.act(started, p.Action.WRITE))
        raw = fixture.append_decision(written, p.Action.FORWARD)
        projection = fixture.classify(raw).step
        self.assertEqual(projection.operation, p.Operation.PROJECT_SELECTED_AUTHORITY)
        with self.assertRaisesRegex(p.Refused, "selection_revalidation_required"):
            p.apply(raw, projection, actor=p.Actor.SUPERVISOR, evidence=fixture.evidence(raw, omit=p.Check.FORWARD))
        current = fixture.evidence(raw)
        proof, = (item for item in current.attestations if item.check is p.Check.FORWARD
                  and item.selection is not None)
        for conflicting in fixture.with_conflicting_proof(current, proof):
            decision = p.reconcile(raw, conflicting)
            self.assertEqual((decision.outcome, decision.reason, decision.step),
                             (p.Outcome.HOLD, "conflicting_attestations", None))
            with self.assertRaisesRegex(p.Refused, "^conflicting_attestations$"):
                p.apply(raw, projection, actor=p.Actor.SUPERVISOR, evidence=conflicting)
        self.assertFalse(fixture.serves(fixture.settle(raw)))
        # The same fixture's no-write route also requires its recorded proof at projection.
        abandoned = fixture.append_decision(state, p.Action.ABANDON)
        projection = fixture.classify(abandoned).step
        self.assertEqual(projection.operation, p.Operation.PROJECT_SELECTED_AUTHORITY)
        for candidate in (fixture.evidence(abandoned, omit=p.Check.ABANDON),
                          fixture.with_proof_digest(fixture.evidence(abandoned), p.Check.ABANDON, "f" * 64)):
            self.assertEqual(p.reconcile(abandoned, candidate).reason, "selection_revalidation_required")
            with self.assertRaisesRegex(p.Refused, "selection_revalidation_required"):
                p.apply(abandoned, projection, actor=p.Actor.SUPERVISOR, evidence=candidate)
        state = fixture.settle(fixture.act(state, p.Action.ABANDON))
        verify = role("verify")
        state = fixture.settle(fixture.act(state, p.Action.REMOVE_PATHS, verify))
        state = fixture.settle(fixture.act(state, p.Action.REQUEST, verify))
        request = p._slot(state, verify).request
        current = next(entry for entry in setup.current if entry.name == "verify")
        path = self.write_request(current, request.identity, enrollment=request.enrollment,
                                  attempt=str(request.attempt), digest=request.removal_digest)
        observed = gate.parse_retirement_request(path.read_bytes(), BOOT)
        self.assertEqual(p.Request(observed.request_id, observed.enrollment, int(observed.attempt),
                                  role(observed.name), observed.generation, observed.filesystem_uuid,
                                  observed.ledger_digest), request)
        fixture.plan(state, p.Action.CLOSE, verify)
        self.invoke("rekey", request.identity, kill="close-intent-visible", status=-signal.SIGKILL)
        intended = read()
        state = fixture.close(state, verify)
        compare(intended, state)
        self.assertEqual(intended.intents, (observed,))
        self.assertEqual(p._generation(p._slot(state, verify), request.generation).close_request, request.identity)
        self.assertEqual(fixture.classify(state).step.operation, p.Operation.CLOSE_REQUESTED_MAPPING)
        self.invoke("rekey", request.identity, kill="open-intent-visible-verify", status=-signal.SIGKILL)
        opening = read()
        self.assertEqual(len(opening.completions), 1)
        done = opening.completions[0]
        self.assertEqual(done, observed)
        while fixture.classify(state).step.operation != p.Operation.RESERVE_GENERATION:
            state = fixture.assert_edge(state, fixture.classify(state).step)
        reserved, = opening.openings
        ev = replace(fixture.evidence(state), filesystem_ids=((verify, reserved.generation, reserved.filesystem_uuid),))
        state = fixture.assert_edge(state, p.reconcile(state, ev).step)
        state = fixture.assert_edge(state, fixture.classify(state).step)
        compare(opening, state)
        state = p.process_crash(state)
        self.assertEqual(fixture.classify(state).step.operation, p.Operation.RETIRE_INTERRUPTED_OPEN)
        state = fixture.assert_edge(state, fixture.classify(state).step)
        self.invoke("rekey", request.identity)
        successor = self.settled()
        actual = next(entry for entry in successor.current if entry.name == "verify")
        ev = replace(fixture.evidence(state), filesystem_ids=((verify, actual.protection.generation,
                                                             actual.filesystem_uuid),))
        state = fixture.assert_edge(state, p.reconcile(state, ev).step)
        state = fixture.assert_edge(state, fixture.classify(state).step)
        step = fixture.classify(state).step
        state = p.apply(state, step, actor=p.Actor.OWNER_TOOL,
                        opened=replace(fixture.directory(verify, actual.protection.generation),
                                       filesystem=actual.filesystem_uuid),
                        evidence=fixture.evidence(state, lock=p.LockMode.EXCLUSIVE))
        state = fixture.settle(state)
        compare(successor, state)
        self.assertEqual(fixture.classify(state).outcome, p.Outcome.PROCEED)
        state = fixture.settle(fixture.act(state, p.Action.ADOPT, verify))
        path.unlink()
        put(self.pattern, "|handler\n")
        self.invoke("open", status=1)
        guarded = read()
        compare(guarded, state)
        incident = guarded.incident
        affected = tuple((role(name), number) for name, number in incident.affected)
        self.assertFalse(self.ready.exists())
        state = fixture.assert_edge(state, p.withdraw_policy_readiness(state, actor=p.Actor.OWNER_TOOL))
        state = p.apply(state, p.record_policy_incident(state, incident.identity, affected, actor=p.Actor.OWNER_TOOL),
                        actor=p.Actor.OWNER_TOOL, evidence=fixture.evidence(state, lock=p.LockMode.EXCLUSIVE))
        self.assertEqual(fixture.classify(state).step.operation, p.Operation.RECORD_POLICY_WITNESS)
        state = fixture.assert_edge(state, fixture.classify(state).step)
        witness = state.policy_log.records[-1]
        witness_file = put(self.root / "requests" / f"policy-{incident.identity}.json",
                           p.encode_record(witness).decode("ascii"))
        witness_file.chmod(0o600)
        self.invoke("open", status=1)
        state = fixture.settle(state)
        compare(read(), state)
        self.assertFalse(fixture.serves(state))
        self.assertEqual(fixture.classify(p.host_restart(state, "replay-next-boot")).outcome, p.Outcome.CONTINUE)
        self.invoke("restore", "instance")
        recorded, = read().restores
        state = fixture.assert_edge(state, p.record_restore(state, str(recorded.serial), actor=p.Actor.OWNER_TOOL))
        self.assertEqual(fixture.classify(state).reason, "owner_restore_pending_provenance")
        self.assertFalse(tuple(fixture.command_edges(state, fixture.Counter(), principal=False)))
        print("stub/model replay: setup, close/open intent, successor, incident, taint, restore", flush=True)
