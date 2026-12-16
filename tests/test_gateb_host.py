"""Gate B host-helper witnesses. Fake trees substitute only host inputs."""

import errno
import hashlib
import os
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
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.paths = gate.HostPaths(*(root / part for part in ("proc", "sys", "dev", "run", "etc", "mnt data")))
        self.boot_path = put(self.paths.proc / "sys/kernel/random/boot_id", BOOT + "\n")
        self.mountinfo = self.paths.proc / "self/mountinfo"
        self.marker_path = self.paths.run / "upms-luks/ready"
        self.manifest_path = self.paths.etc / "upms-luks.d/manifest.tsv"
        self.opened = {}
        self.devices = {}
        self.visible_ids = {}
        self.mappers = {}
        self.loops = {}
        self.uuids = {}
        rows = []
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
            rows.append(f"cur\t{name}\t{generation}\t{kind}\t{luks}\t{fs_uuid(index)}\t{backing}\t8G\t{AT}\n")
            ready.append(f"{name} {generation} {fs_uuid(index)}\n")
        rows.append(f"ret\tverify\t1\t{fs_uuid(80)}\t{AT}\tmapping-absent-key-never-persisted\n")
        self.manifest_text = "".join(rows)
        self.marker_text = BOOT + "\n" + "".join(ready)
        put(self.manifest_path, self.manifest_text)
        put(self.marker_path, self.marker_text)
        self.manifest_path.chmod(0o644)
        self.marker_path.chmod(0o644)
        self.mount_rows = [self.mount_row(name, index) for index, name in enumerate(gate.ALLOCATIONS)]
        put(self.mountinfo, "".join(self.mount_rows))
        self.change_owner = None
        self.extra_links = {}
        self.ext4_reply = (16, 0)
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
        if path in (self.manifest_path, self.marker_path):
            owner = 1000 if path == self.change_owner else 0
            return SimpleNamespace(st_uid=owner, st_mode=info.st_mode)
        return info

    def ext4_ioctl(self, fd, request, buffer):
        self.assertEqual(request, 0x8008662C)
        self.assertEqual(struct.unpack_from("=II", buffer), (16, 0))
        buffer[:] = struct.pack("=II", *self.ext4_reply) + uuid.UUID(self.uuids[self.opened[fd]]).bytes
        return 0

    def sample(self):
        return gate.allocation_identity(self.fd, self.entry, nonce_name="nonce", paths=self.paths)

    def test_identity_survives_rename_and_session_number_change(self):
        first = self.sample()
        renamed = self.live.with_name("stage")
        self.live.rename(renamed)
        self.assertEqual(first.identity, self.sample().identity)
        self.assertEqual(first.identity, gate.AllocationIdentity(
            "aid-1", fs_uuid(0), self.entry.protection, REAL_FSTAT(self.fd).st_ino,
            hashlib.sha256(NONCE).hexdigest(),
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

    def test_malformed_or_duplicate_unrelated_mountinfo_row(self):
        for extra in ("123 9 253:1 / /other rw\n", self.mount_rows[-1]):
            with self.subTest(extra=extra):
                put(self.mountinfo, "".join(self.mount_rows) + extra)
                with self.assertRaises(gate.HostUnknown):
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

    def test_revision3_manifest(self):
        manifest = gate.read_manifest(self.paths)
        self.assertEqual([entry.name for entry in manifest.current], list(gate.ALLOCATIONS))
        self.assertEqual(manifest.current[0].size_gib, 8)
        self.assertEqual(manifest.current[1].protection.generation, 2)
        self.assertEqual(manifest.retired, (gate.RetiredGeneration(
            "verify", 1, fs_uuid(80), AT, "mapping-absent-key-never-persisted",
        ),))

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
            "unknown retirement reason": valid.replace("mapping-absent-key-never-persisted", "unknown"),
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
            "core_pattern": put(self.paths.proc / "sys/kernel/core_pattern", " |filename\n"),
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

    def test_malformed_and_missing_policy_inputs(self):
        header = "Filename\tType\tSize\tUsed\tPriority\n"
        for name, value in {
            "swap": header + "/good file 1024 0 -2\n/wrong file 1 bogus -2\n",
            "resume": "０:０\n",
            "hibernation": "freeze disk\n",
            "crash_kernel": "2\n",
            "core_pattern": "\n",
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
