"""Gate B B1 witnesses through the owner stub and the shipped readers."""

import ast
import ctypes
import errno
import fcntl
import hashlib
import json
import os
import stat
import struct
import subprocess
import sys
import tempfile
import time
import unittest
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from contextlib import ExitStack
from unittest.mock import Mock, patch

from tests import test_gateb_owner as fixture
from upms import gateb_host as host, gateb_project_quota as quota, gateb_scratch as scratch, gateb_storage as storage
from upms.gateb_owner_records import parse_serials


class QuotaProgram(unittest.TestCase):
    def setUp(self):
        stack = self.enterContext(ExitStack())
        self.path = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        self.mount = os.open(self.path, os.O_RDONLY | os.O_DIRECTORY)
        stack.callback(os.close, self.mount)
        self.root_path = self.path / "project"
        self.root_path.mkdir()
        self.root = os.open(self.root_path, os.O_RDONLY | os.O_DIRECTORY)
        stack.callback(os.close, self.root)
        with patch.dict(sys.modules, gateb_project_quota=quota):
            from tests.gateb_quota_stub import Kernel
        self.kernel = Kernel(self.mount)
        self.events = []
        self.program = quota.ProjectQuota(self.mount, ioctl=self.ioctl, control=self.control)

    def ioctl(self, fd, command, data):
        self.events.append(command)
        self.kernel.ioctl(fd, command, data)

    def control(self, fd, command, project, data):
        self.events.append(command)
        self.kernel.control(fd, command, project, data)

    def test_uapi_and_initial_setup_order(self):
        self.assertEqual(ctypes.sizeof(quota.Dqblk), 72)
        self.assertEqual(ctypes.sizeof(quota.Qstat), 160)
        self.assertEqual(quota.Qstat.flags.offset, 2)
        self.assertEqual(quota.Qstat.project.offset, 56)
        observed = self.program.apply(self.root, 1, 7, 8, fresh=True)
        self.assertEqual((observed["id"], observed["hard_kib"], observed["hard_inodes"],
                          observed["used_bytes"], observed["used_inodes"]),
                         (1, 28, 8, os.fstat(self.root).st_blocks * 512, 1))
        self.assertIn(0x401C5820, self.events)  # Linux FS_IOC_FSSETXATTR, independent of the double.
        self.assertLess(self.events.index(quota.FSSETXATTR), self.events.index(quota.Q_SETQUOTA))
        self.events.clear()
        self.assertEqual(self.program.apply(self.root, 1, 7, 8), observed)
        self.assertNotIn(quota.FSSETXATTR, self.events)
        self.assertNotIn(quota.Q_SETQUOTA, self.events)

    def test_stage_limits_are_read_before_tag(self):
        self.program.apply(self.root, 2, 7, 8, fresh=True, stage=True)
        cut = self.events.index(quota.FSSETXATTR)
        self.assertEqual(self.events[cut - 2:cut], [quota.Q_SETQUOTA, quota.Q_GETQUOTA])
        self.assertEqual(self.events[-1], quota.Q_GETQUOTA)

    def test_refuses_inactive_quota_or_inheriting_physical_root(self):
        for flag in (0, 16, 32):
            with self.subTest(flag=flag):
                os.setxattr(self.mount, "user.stub_quota_flags", str(flag).encode())
                with self.assertRaisesRegex(ValueError, "accounting or enforcement absent"):
                    self.program.apply(self.root, 1, 7, 8, fresh=True)
        os.setxattr(self.mount, "user.stub_quota_flags", b"48")
        os.setxattr(self.mount, "user.stub_project", struct.pack("=IIIII8s", 512, 0, 0, 1, 0, bytes(8)))
        with self.assertRaisesRegex(ValueError, "inheriting allocation root"):
            self.program.apply(self.root, 1, 7, 8, fresh=True)
        self.assertNotIn(quota.FSSETXATTR, self.events)
        self.assertNotIn(quota.Q_SETQUOTA, self.events)

    def test_quota_state_version_and_wrong_device_hold(self):
        def wrong_version(fd, command, project, data):
            self.kernel.control(fd, command, project, data)
            if command == quota.Q_XGETQSTATV:
                data.version = 2

        wrong = quota.ProjectQuota(self.mount, ioctl=self.ioctl, control=wrong_version)
        with self.assertRaisesRegex(ValueError, "accounting or enforcement absent"):
            wrong.apply(self.root, 1, 7, 8, fresh=True)
        fstat = os.fstat

        def wrong_device(fd):
            info = fstat(fd)
            return SimpleNamespace(st_dev=info.st_dev + 1) if fd == self.root else info

        with patch.object(quota.os, "fstat", wrong_device):
            with self.assertRaisesRegex(ValueError, "project root on different mount"):
                self.program.apply(self.root, 1, 7, 8, fresh=True)

    def test_unbound_quota_abi_does_not_issue_syscall(self):
        with patch.object(quota.os, "uname", return_value=SimpleNamespace(machine="aarch64")), \
                patch.object(quota.ctypes, "CDLL", side_effect=AssertionError("quota syscall reached")):
            with self.assertRaisesRegex(OSError, "unbound kernel ABI"):
                quota.quotactl(self.mount, quota.Q_GETQUOTA, 1, quota.Dqblk())

    def test_project_quota_syscall_encoding(self):
        calls = []
        value = quota.Dqblk()

        def syscall(number, fd, command, project, data):
            calls.append((number, fd, command.value, project))
            self.assertEqual(ctypes.addressof(data._obj), ctypes.addressof(value))
            return 0

        with patch.object(quota.os, "uname", return_value=SimpleNamespace(machine="x86_64")), \
                patch.object(quota.ctypes, "CDLL", return_value=SimpleNamespace(syscall=Mock(side_effect=syscall))):
            quota.quotactl(self.mount, quota.Q_GETQUOTA, 9, value)
        self.assertEqual(calls, [(443, self.mount, 0x80000702, 9)])

    def test_quota_read_requires_each_usage_mask_bit(self):
        for mask in (0x7, 0xD):
            with self.subTest(mask=mask):
                def incomplete_usage(fd, command, project, data):
                    self.kernel.control(fd, command, project, data)
                    data.valid = mask

                program = quota.ProjectQuota(self.mount, control=incomplete_usage)
                with self.assertRaisesRegex(ValueError, "incomplete project quota readback"):
                    program.read(1)

    def test_failed_tag_readback_precedes_limit_write(self):
        def ineffective_tag(fd, command, data):
            self.events.append(command)
            if command != quota.FSSETXATTR:
                self.kernel.ioctl(fd, command, data)

        program = quota.ProjectQuota(self.mount, ioctl=ineffective_tag, control=self.control)
        with self.assertRaisesRegex(ValueError, "project ID or inheritance differs"):
            program.apply(self.root, 1, 7, 8, fresh=True)
        self.assertNotIn(quota.Q_SETQUOTA, self.events)

    def test_refuses_wrong_existing_tag_limits_and_usage_without_repair(self):
        self.program.apply(self.root, 1, 7, 8, fresh=True)
        key = "user.stub_quota_1"
        original = os.getxattr(self.mount, key)
        for limits in ((29, 0, 8, 0), (28, 1, 8, 0), (28, 0, 9, 0), (28, 0, 8, 1)):
            with self.subTest(limits=limits):
                os.setxattr(self.mount, key, struct.pack("=QQQQQQ", *limits, 0, 1))
                self.events.clear()
                with self.assertRaisesRegex(ValueError, "project limits differ"):
                    self.program.apply(self.root, 1, 7, 8)
                self.assertNotIn(quota.Q_SETQUOTA, self.events)
        for used, count in ((28 * 1024 + 1, 1), (0, 9)):
            with self.subTest(used=used, count=count):
                os.setxattr(self.mount, key, struct.pack("=QQQQQQ", 28, 0, 8, 0, used, count))
                with self.assertRaisesRegex(ValueError, "usage exceeds bound"):
                    self.program.apply(self.root, 1, 7, 8)
        os.setxattr(self.mount, key, original)
        for tag in ((512, 2), (0, 1)):
            with self.subTest(tag=tag):
                os.setxattr(self.root, "user.stub_project",
                            struct.pack("=IIIII8s", tag[0], 0, 0, tag[1], 0, bytes(8)))
                with self.assertRaisesRegex(ValueError, "ID or inheritance differs"):
                    self.program.apply(self.root, 1, 7, 8)

    def test_refuses_part_tagged_tree_and_partial_limit(self):
        cases = ((1, 0, False, 0, 0), (0, 512, False, 0, 0), (0, 0, True, 0, 0),
                 (0, 0, False, 1, 0), (0, 0, False, 0, 1))
        for project, flags, child, hard, used in cases:
            with self.subTest(project=project, flags=flags, child=child, hard=hard, used=used):
                os.setxattr(self.root, "user.stub_project", struct.pack("=IIIII8s", flags, 0, 0, project, 0, bytes(8)))
                os.setxattr(self.mount, "user.stub_quota_1", struct.pack("=QQQQQQ", hard, 0, 0, 0, used, 0))
                path = self.root_path / "unexpected"
                if child:
                    path.touch()
                self.events.clear()
                try:
                    with self.assertRaisesRegex(ValueError, "part-tagged project setup"):
                        self.program.apply(self.root, 1, 7, 8, fresh=True)
                    self.assertNotIn(quota.FSSETXATTR, self.events)
                    self.assertNotIn(quota.Q_SETQUOTA, self.events)
                finally:
                    path.unlink(missing_ok=True)

    def test_adoption_checks_descendants_and_cross_scope_hardlinks(self):
        self.program.apply(self.root, 1, 7, 8, fresh=True)
        child = self.root_path / "child"
        child.mkdir()
        item = child / "file"
        item.touch()
        local_link = self.root_path / "local-alias"
        local_link.hardlink_to(item)
        self.program.apply(self.root, 1, 7, 8)
        with patch.object(quota.os.path, "samestat", return_value=False):
            with self.assertRaisesRegex(ValueError, "project descendant identity differs"):
                self.program.apply(self.root, 1, 7, 8)

        external = self.path / "external-alias"
        external.hardlink_to(item)
        with self.assertRaisesRegex(ValueError, "linked outside scope"):
            self.program.apply(self.root, 1, 7, 8)
        external.unlink()

        for path, flags, project in ((child, 0, 1), (item, 0, 2)):
            with self.subTest(path=path.name):
                os.setxattr(path, "user.stub_project", struct.pack("=IIIII8s", flags, 0, 0, project, 0, bytes(8)))
                with self.assertRaisesRegex(ValueError, "part-tagged project descendant"):
                    self.program.apply(self.root, 1, 7, 8)
                os.removexattr(path, "user.stub_project")
        alias = child / "external-symlink"
        alias.symlink_to("..")
        with self.assertRaisesRegex(ValueError, "^held: symlink in project quota scope$"):
            self.program.apply(self.root, 1, 7, 8)

    def test_adoption_holds_for_dot_alias(self):
        self.program.apply(self.root, 1, 7, 8, fresh=True)
        (self.root_path / "alias").symlink_to(".")
        with self.assertRaisesRegex(ValueError, "^held: symlink in project quota scope$"):
            self.program.apply(self.root, 1, 7, 8)

    def test_kernel_stub_refuses_ioctl_on_path_descriptor(self):
        alias = self.root_path / "alias"
        alias.symlink_to(".")
        fd = os.open(alias, os.O_PATH | os.O_NOFOLLOW)
        self.addCleanup(os.close, fd)
        with patch.object(os, "getxattr", side_effect=AssertionError("ioctl reached the xattr backend")):
            with self.assertRaises(OSError) as direct:
                self.kernel.ioctl(fd, quota.FSGETXATTR, bytearray(28))
        self.assertEqual(direct.exception.errno, errno.EBADF)

    def test_adoption_rejects_consistent_identity_on_wrong_descendant_device(self):
        self.program.apply(self.root, 1, 7, 8, fresh=True)
        item = self.root_path / "file"
        item.touch()
        lstat_from_dir, fstat = os.stat, os.fstat
        device = item.stat().st_dev + 1

        def different_device(info):
            fields = list(info)
            fields[stat.ST_DEV] = device
            return os.stat_result(fields)

        def before(path, *, dir_fd=None, follow_symlinks=True):
            measured = lstat_from_dir(path, dir_fd=dir_fd, follow_symlinks=follow_symlinks)
            return different_device(measured) if dir_fd == self.root and path == item.name else measured

        def after(fd):
            measured = fstat(fd)
            return different_device(measured) if Path(os.readlink(f"/proc/self/fd/{fd}")) == item else measured

        with patch.object(quota.os, "stat", before), patch.object(quota.os, "fstat", after):
            with self.assertRaisesRegex(ValueError, "project descendant identity differs"):
                self.program.apply(self.root, 1, 7, 8)

    def test_adoption_rejects_changed_link_count_even_with_all_links_in_scope(self):
        self.program.apply(self.root, 1, 7, 8, fresh=True)
        item = self.root_path / "file"
        item.touch()
        alias = self.root_path / "alias"
        alias.hardlink_to(item)
        inode, fstat = item.stat().st_ino, os.fstat
        seen = []

        def changed_link_count(fd):
            measured = fstat(fd)
            if measured.st_ino == inode:
                path = os.readlink(f"/proc/self/fd/{fd}")
                if path not in seen:
                    seen.append(path)
                if path != seen[0]:
                    fields = list(measured)
                    fields[stat.ST_NLINK] += 1
                    return os.stat_result(fields)
            return measured

        with patch.object(quota.os, "fstat", changed_link_count):
            with self.assertRaisesRegex(ValueError, "project descendant link count changed"):
                self.program.apply(self.root, 1, 7, 8)
        self.assertCountEqual(seen, [str(item), str(alias)])

    def test_refuses_charge_and_incomplete_readback(self):
        for defect, message in (("valid", "incomplete"), ("used_bytes", "charge differs"),
                                ("used_inodes", "charge differs"), ("stage", "already charged")):
            with self.subTest(defect=defect):
                root = self.path / defect
                root.mkdir()
                fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
                try:
                    project = 10 + len(os.listdir(self.path))

                    def control(mount, command, number, data):
                        self.kernel.control(mount, command, number, data)
                        if command == quota.Q_GETQUOTA and data.block_hard:
                            if defect == "stage":
                                data.used_inodes = 1
                            else:
                                setattr(data, defect, getattr(data, defect) ^ 1)

                    program = quota.ProjectQuota(self.mount, ioctl=self.ioctl, control=control)
                    with self.assertRaisesRegex(ValueError, message):
                        program.apply(fd, project, 7, 8, fresh=True, stage=defect == "stage")
                finally:
                    os.close(fd)


# Reuse the real fixture owner's staged payload, without inheriting its test cases.
class OwnerStorage(unittest.TestCase):
    def setUp(self):
        self.owner = fixture.Owner("test_W01_G02_refuse_missing_or_mismatched_pinned_artifacts")
        self.addCleanup(self.owner.doCleanups)
        self.owner.setUp()
        self.root = self.owner.root

    def test_reboot_policy_violation_records_all_current_scratch_generations(self):
        self.owner.invoke("setup")
        self.owner.reboot()
        self.owner.pattern.write_text("|handler\n")
        self.owner.invoke("open", installed=True, status=1, reason="core pattern")

        state = json.loads(self.owner.state.read_bytes())
        sample = state.get("policy_sample")
        affected = [["scratch:verify", 1], ["scratch:decompress", 1], ["scratch:diag", 1]]
        self.assertIsNotNone(sample, "open refused without recording the policy incident")
        self.assertEqual(sample[1], affected)
        self.assertIs(state["policy_guard"], True)
        manifest = self.owner.read()
        self.assertEqual(manifest.incident.identity, sample[0])
        self.assertEqual(manifest.policy_guard, (True, sample[0]))
        self.assertFalse(self.owner.ready.exists())

    def test_policy_violation_records_opening_intent_before_mount(self):
        self.owner.invoke("setup", status=fixture.KILLED, cut="observe-record_open_intent")
        before = json.loads(self.owner.state.read_bytes())["volumes"]["verify"][-1]
        self.assertEqual(before["step"], "opening")
        self.assertNotIn("mount_intent", before)
        self.owner.pattern.write_text("|handler\n")
        self.owner.invoke("setup", status=1, reason="core pattern")
        state = json.loads(self.owner.state.read_bytes())
        self.assertEqual(state["policy_sample"][1], [["scratch:verify", 1]])
        self.assertIs(state["policy_guard"], True)

    def test_policy_violation_does_not_sample_reserved_generation(self):
        self.owner.invoke("setup", status=fixture.KILLED,
                          cut="reserve_generation-verify-manifest-after-parent-sync")
        before = self.owner.snapshot_files()
        self.assertIn(self.owner.journal, before)
        self.assertEqual(json.loads(before[self.owner.state])["volumes"]["verify"][-1]["step"], "reserved")
        self.owner.pattern.write_text("|handler\n")
        self.owner.invoke("setup", status=1, reason="core pattern")
        self.assertEqual(self.owner.snapshot_files(), before)

    def test_policy_incident_holds_unresolved_publication(self):
        self.owner.invoke("setup", status=fixture.KILLED,
                          cut="publish_generation-verify-manifest-after-parent-sync")
        before = self.owner.snapshot_files()
        self.assertIn(self.owner.journal, before)
        self.assertEqual(json.loads(before[self.owner.state])["volumes"]["verify"][-1]["step"], "current")
        self.owner.pattern.write_text("|handler\n")
        self.owner.invoke("setup", status=1, reason="owner publication unresolved")
        self.assertEqual(self.owner.snapshot_files(), before)

    def test_visible_ready_marker_alone_routes_to_incident_fence(self):
        self.owner.invoke("setup", status=fixture.KILLED, cut="setup-state-manifest-after-parent-sync")
        fixture.put(self.owner.ready, "unproved marker\n")
        before = self.owner.snapshot_files()
        self.assertTrue(all(not rows for rows in json.loads(before[self.owner.state])["volumes"].values()))
        self.owner.pattern.write_text("|handler\n")
        self.owner.invoke("setup", status=1, reason="owner publication unresolved")
        self.assertEqual(self.owner.snapshot_files(), before)

    def test_fixture_formatter_generation_and_r13_parity(self):
        self.owner.invoke("setup")
        raw = (self.owner.public / storage.RECORD).read_bytes()
        record = json.loads(raw)
        wire = self.owner.read()
        bound = host.bind_storage(wire, raw, fixture=True)
        self.assertEqual([entry.name for entry in bound.current], list(storage.ALLOCATIONS))
        self.assertEqual(tuple(entry.mounted_geometry for entry in bound.current),
                         tuple(host.MountedGeometry(*row["geometry"]) for row in record["generations"]))
        self.assertTrue(all(entry.mounted_geometry is None for entry in wire.current))
        self.assertEqual(wire.boot_state, (fixture.BOOT, "ready"))
        self.assertEqual(parse_serials(self.owner.serials.read_bytes()), ((2, 2, 2), 0))
        self.assertEqual(self.owner.invoke("status").stdout.strip(), "current")
        self.assertEqual({name: item["id"] for name, item in record["generations"][0]["projects"].items()},
                         {"live": 1, "stage": 2, "custody": 3})
        for row in record["generations"]:
            self.assertIn("64bit", row["format_argv"][row["format_argv"].index("-O") + 1].split(","))
            if row["name"] != "instance":
                self.assertEqual(set(row["projects"]), {scope.name for scope in scratch.SCOPES[row["name"]]})
            image = self.root / "format-images" / f"upms-{row['name']}.img"
            self.assertEqual(image.stat().st_size, row["mapping"]["length"])
            self.assertLess(image.stat().st_blocks * 512, image.stat().st_size)
        ready = self.owner.trace_rows().index("ready-after-rename")
        self.assertLess(self.owner.trace_rows().index("generation-storage-after-parent-sync"), ready)

    def test_policy_parser_parity_actual_owner_and_model(self):
        # Use the pinned owner entry through AST extraction for the status
        # comparison, then use the actual STUB setup on a clean fixture above.
        script = self.owner.source.read_text().split("<<'PYTHON'\n", 1)[1].rsplit("\nPYTHON", 1)[0]
        tree = ast.parse(script)
        tool = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "Tool")
        definitions = [node for node in tree.body if isinstance(node, ast.FunctionDef)
                       and node.name in {"pinned_module", "require", "trusted_dir", "read_regular"}]
        definitions.append(next(node for node in tool.body if isinstance(node, ast.FunctionDef)
                                and node.name == "policy_failures"))
        import types
        import stat
        namespace = dict(os=os, sys=sys, stat=stat, hashlib=hashlib, ModuleType=types.ModuleType,
                         DIR_FLAGS=os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        exec(compile(ast.Module(definitions, type_ignores=[]), "owner policy fixture", "exec"), namespace)
        policy = namespace["pinned_module"](self.root, "gateb_policy",
                                               hashlib.sha256((self.owner.code / "gateb_policy.py").read_bytes()).hexdigest())
        namespace["memory_policy"] = policy
        paths = host.HostPaths(proc=self.root / "proc", sys=self.root / "sys")
        fixture.put(self.root / "sys/power/disk", "[disabled]\n")
        cases = (
            ("sys/power/disk", "[disabled] \n", "hibernation", "hibernation", host.Status.OK),
            ("sys/power/state", "freeze mem mem\n", "hibernation", "hibernation", host.Status.UNKNOWN),
            ("sys/power/state", "freeze mem disk", "hibernation", "hibernation", host.Status.UNKNOWN),
            ("sys/power/resume", "00:0\n", "resume", "resume device", host.Status.OK),
            ("proc/swaps", "Filename Type Size Used Priority", "swap", "active swap", host.Status.UNKNOWN),
            ("proc/swaps", "Filename Type Size Used Priority\n\n", "swap", "active swap", host.Status.UNKNOWN),
            ("proc/swaps", "Filename Type Size Usage Priority\n", "swap", "active swap", host.Status.UNKNOWN),
            ("proc/sys/kernel/core_pattern", "core.%pX", "core_pattern", "core pattern", host.Status.UNKNOWN),
        )
        for rel, value, field, label, expected in cases:
            with self.subTest(value=value):
                state = self.root / "sys/power/state"
                state.write_text("freeze mem disk\n")
                path = self.root / rel
                clean = path.read_bytes()
                path.write_text(value)
                try:
                    self.assertIs(host.sample_memory_policy(paths)[field], expected)
                    target = types.SimpleNamespace(root=self.root, sys=paths.sys)
                    self.assertEqual(namespace["policy_failures"](target),
                                     [] if expected is host.Status.OK else [label])
                finally:
                    path.write_bytes(clean)
        for rel, value, field, label, expected in cases:
            path = self.root / rel
            clean = path.read_bytes()
            path.write_text(value)
            pin = self.root / "shims/mke2fs.conf"
            profile = pin.read_bytes()
            try:
                if expected is host.Status.OK:
                    pin.write_bytes(profile + b"# changed\n")
                    self.owner.invoke("setup", status=1, reason="fixture formatter binding mismatch")
                else:
                    self.owner.invoke("setup", status=1, reason=label)
                self.assertFalse((self.root / "run/upms-luks/lifecycle.lock").exists())
                self.assertFalse(self.owner.state.exists())
            finally:
                path.write_bytes(clean)
                pin.write_bytes(profile)

    def test_formatter_profile_refuses_before_setup(self):
        profile = self.root / "shims/mke2fs.conf"
        profile.write_bytes(profile.read_bytes() + b"# changed\n")
        self.owner.invoke("setup", status=1, reason="fixture formatter binding mismatch")
        self.assertFalse(self.owner.state.exists())
        self.assertFalse((self.root / "run/upms-luks/lifecycle.lock").exists())

    def test_mapping_geometry_refuses_before_format(self):
        for control in ("wrong-mapping-offset", "wrong-mapping-sector-size", "wrong-mapping-length"):
            with self.subTest(control=control):
                bundle = fixture.Owner()
                self.addCleanup(bundle.doCleanups)
                bundle.setUp()
                (bundle.root / control).touch()
                bundle.invoke("setup", status=1, reason="mapping kind, offset, sector size or length differs")
                self.assertNotIn("mke2fs", bundle.commands.read_text())
                self.assertFalse(bundle.ready.exists())

    def test_duplicate_mapping_field_refuses_before_format(self):
        (self.root / "duplicate-mapping-field").touch()
        self.owner.invoke("setup", status=1, reason="ambiguous mapping geometry")
        self.assertNotIn("mke2fs", self.owner.commands.read_text())

    def test_locked_policy_recheck_leaves_only_runtime_lock(self):
        header = b"Filename Type Size Used Priority\n"
        for policy in (header + b"/fixture/swap file 1 0 -2\n", header + b"\n"):
            with self.subTest(policy=policy):
                swaps = self.root / "proc/swaps"
                swaps.write_bytes(header)
                lock = fixture.put(self.root / "run/upms-luks/lifecycle.lock", "")
                digest = hashlib.sha256(self.owner.source.read_bytes()).hexdigest()
                argv = ["/bin/bash", self.owner.source, "--stub", self.root, "setup",
                        "--expect-sha256", digest, "--owner-user", self.owner.owner]
                with lock.open("rb") as held:
                    fcntl.flock(held, fcntl.LOCK_SH)
                    info = os.fstat(held.fileno())
                    inode = f"{os.major(info.st_dev):02x}:{os.minor(info.st_dev):02x}:{info.st_ino}"
                    with subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as child:
                        waiter = ["->", "FLOCK", "ADVISORY", "WRITE", str(child.pid), inode]
                        deadline = time.monotonic() + 10
                        while time.monotonic() < deadline:
                            if any(line.split()[1:7] == waiter for line in Path("/proc/locks").read_text().splitlines()):
                                break
                            if child.poll() is not None:
                                break
                            time.sleep(0.01)
                        else:
                            self.fail("owner failed to reach fixture acquisition")
                        swaps.write_bytes(policy)
                        fcntl.flock(held, fcntl.LOCK_UN)
                        _, error = child.communicate(timeout=20)
                        self.assertEqual(child.returncode, 1, error)
                        self.assertIn(b"host memory policy violated or unknown (active swap)", error)
                self.assertEqual(list(lock.parent.iterdir()), [lock])
                for path in (self.owner.store, self.owner.state.parent, self.owner.public,
                             self.owner.commands, self.owner.trace, self.root / "mnt"):
                    self.assertFalse(path.exists(), path)

    def test_record_rejects_malformed_stale_unordered_and_installed_fixture(self):
        self.owner.invoke("setup")
        wire = self.owner.read()
        raw = (self.owner.public / storage.RECORD).read_bytes()
        record = json.loads(raw)
        with self.assertRaisesRegex(host.HostUnknown, "invalid or stale"):
            host.bind_storage(wire, raw)  # Fixture inputs cannot attest an installed generation.
        for field, value, pattern in (
            ("version", True, "invalid or stale"),
            ("boot", fixture.fs_uuid(80), "invalid or stale"),
            ("generations", record["generations"] + [record["generations"][-1]], "invalid or stale"),
            ("generations", record["generations"][::-1], "identity differs"),
        ):
            with self.subTest(field=field):
                candidate = deepcopy(record)
                candidate[field] = value
                with self.assertRaisesRegex(host.HostUnknown, pattern):
                    host.bind_storage(wire, storage.encode(candidate), fixture=True)
        for field, value, pattern in (
            ("root_inode", True, "identity differs"),
            ("root_inode", 0, "identity differs"),
            ("generation", 999, "identity differs"),
            ("filesystem", fixture.fs_uuid(50), "identity differs"),
            ("mapping", storage.mapping("verify"), "identity differs"),
            ("formatter", {"version": "fixture-e2fsprogs-1.46.5"}, "formatter evidence"),
            ("geometry", [0, *record["generations"][0]["geometry"][1:]], "^held: invalid mounted geometry$"),
            ("geometry", [*record["generations"][0]["geometry"][:2], 1024], "^held: invalid mounted geometry$"),
            ("geometry", [record["generations"][0]["superblock"][0] + 1,
                          *record["generations"][0]["geometry"][1:]], "^held: invalid mounted geometry$"),
            ("format_argv", ["-m", "5"], "formatter arguments"),
            ("superblock", [1, 2, 3], "superblock geometry"),
            ("projects", {"live": {}}, "project evidence"),
        ):
            with self.subTest(field=field, value=value):
                candidate = deepcopy(record)
                candidate["generations"][0][field] = value
                with self.assertRaisesRegex(host.HostUnknown, pattern):
                    host.bind_storage(wire, storage.encode(candidate), fixture=True)
        for field, invalid in (("used_inodes", -1), ("used_inodes", 0), ("inode", 0),
                               ("used_bytes", 2816 * 1024**2 + 1)):
            with self.subTest(field=field, value=invalid):
                candidate = deepcopy(record)
                candidate["generations"][0]["projects"]["live"][field] = invalid
                with self.assertRaisesRegex(host.HostUnknown, "invalid project charge or limits"):
                    host.bind_storage(wire, storage.encode(candidate), fixture=True)
        with self.assertRaisesRegex(host.HostUnknown, "storage outside settled owner generation"):
            host.bind_storage(replace(wire, boot_state=(wire.boot_state[0], "booting")), raw, fixture=True)
        for malformed in (b'{"version":1,"version":1,' + raw[1:], raw[:-1], b"[]"):
            with self.subTest(malformed=malformed[:30]):
                with self.assertRaises(host.HostUnknown):
                    host.bind_storage(wire, malformed, fixture=True)

    def test_generation_record_cuts_never_publish_readiness(self):
        self.owner.invoke("setup", status=fixture.KILLED, cut="generation-storage-after-rename")
        self.assertFalse(self.owner.ready.exists())
        self.assertTrue((self.owner.public / storage.RECORD).exists())
        self.owner.invoke("setup")
        self.owner.invoke("open", installed=True)
        self.assertEqual(self.owner.invoke("status").stdout.strip(), "current")

    def setup_with_boundary_change(self, owner, boundary, changed_input):
        harness = r"""
import hashlib
import json
import os
from pathlib import Path
import resource
import sys
import tempfile

root, boundary, changed_input = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
assert os.geteuid() != 0 and root.name.startswith("upms-luks-test-")
assert root.parent == Path(tempfile.gettempdir()).resolve()
resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
source = root / "upms-luks.sh"
digest = hashlib.sha256(source.read_bytes()).hexdigest()
sys.argv = ["fixture", str(source), "--stub", str(root), "setup",
            "--expect-sha256", digest, "--owner-user", "fixture-owner"]
raw = source.read_text().split("<<'PYTHON'\n", 1)[1].rsplit("\nPYTHON", 1)[0]
namespace = {"__name__": "storage_fixture"}
exec(compile(raw, str(source), "exec"), namespace)
point = namespace["Tool"].point

def change(self, label):
    point(self, label)
    if label != boundary:
        return
    if changed_input == "policy":
        (root / "proc/swaps").write_text(
            "Filename Type Size Used Priority\n/fixture/swap file 1 0 -2\n")
    elif changed_input == "formatter":
        profile = root / "shims/mke2fs.conf"
        updated = profile.read_bytes() + b"# changed during setup\n"
        profile.write_bytes(updated)
        manifest = profile.with_name("formatter.json")
        document = json.loads(manifest.read_bytes())
        document["config_sha256"] = hashlib.sha256(updated).hexdigest()
        manifest.write_bytes(namespace["storage"].encode(document))
    else:
        raise AssertionError(changed_input)

namespace["Tool"].point = change
try:
    namespace["main"]()
except ValueError as error:
    raise SystemExit(str(error))
"""
        return subprocess.run(("/usr/bin/python3", "-I", "-S", "-c", harness, owner.root, boundary, changed_input),
                              capture_output=True, text=True, timeout=45)

    def test_policy_change_before_secrets_header_or_project_tags(self):
        for boundary in ("instance-key-before-publish", "instance-key-ready", "mounted-instance"):
            with self.subTest(boundary=boundary):
                owner = fixture.Owner()
                self.addCleanup(owner.doCleanups)
                owner.setUp()
                result = self.setup_with_boundary_change(owner, boundary, "policy")
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn("host memory policy violated or unknown", result.stderr)
                self.assertEqual("cryptsetup luksFormat" in owner.commands.read_text(),
                                 boundary == "mounted-instance")
                self.assertEqual(owner.key.exists(), boundary != "instance-key-before-publish")
                if boundary == "mounted-instance":
                    for role in storage.INSTANCE_PROJECTS:
                        root = owner.root / "mnt/upms/instance" / role
                        self.assertNotIn("user.stub_project", os.listxattr(root))
                self.assertFalse(owner.ready.exists())

    def test_in_process_formatter_repin_holds_before_format(self):
        result = self.setup_with_boundary_change(self.owner, "mapped-instance", "formatter")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("formatter binding changed", result.stderr)
        self.assertNotIn("mke2fs", self.owner.commands.read_text())
        self.assertFalse(self.owner.ready.exists())

    def test_formatter_manifest_refuses_before_setup(self):
        manifest = self.root / "shims/formatter.json"
        raw = manifest.read_bytes()
        document = json.loads(raw)
        different_version = storage.encode(dict(document, version="fixture-e2fsprogs-1.46.6"))
        different_binary = storage.encode(dict(document, binary="/fixture/other-mke2fs"))
        for field, alternate in (("version", different_version), ("binary", different_binary),
                                 ("encoding", b" " + raw)):
            with self.subTest(field=field):
                bundle = fixture.Owner()
                self.addCleanup(bundle.doCleanups)
                bundle.setUp()
                (bundle.root / "shims/formatter.json").write_bytes(alternate)
                bundle.invoke("setup", status=1, reason="fixture formatter binding mismatch")
                self.assertFalse(bundle.state.exists())
                self.assertFalse(bundle.commands.exists())

    def test_installed_formatter_holds_before_reading_inputs(self):
        script = self.owner.source.read_text().split("<<'PYTHON'\n", 1)[1].rsplit("\nPYTHON", 1)[0]
        tree = ast.parse(script)
        tool = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "Tool")
        bind = next(node for node in tool.body if isinstance(node, ast.FunctionDef) and node.name == "pin_formatter")
        require = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "require")
        namespace = {"STUB": False}
        exec(compile(ast.Module([require, bind], type_ignores=[]), "owner formatter fixture", "exec"), namespace)
        with self.assertRaisesRegex(ValueError, "installed formatter and project scope binding absent"):
            namespace["pin_formatter"](object())

    def test_fixture_formatter_binary_pin(self):
        driver = self.root / "shims/driver"
        driver.write_bytes(driver.read_bytes() + b"\n# changed\n")
        self.owner.invoke("setup", status=1, reason="fixture formatter binding mismatch")
        self.assertFalse(self.owner.state.exists())

    def test_resumed_formatter_requires_original_profile(self):
        self.owner.invoke("setup", status=fixture.KILLED, cut="setup-state-manifest-after-parent-sync")
        path = self.root / "shims/mke2fs.conf"
        updated = path.read_bytes() + b"# changed profile with a fresh pin\n"
        path.write_bytes(updated)
        manifest = path.with_name("formatter.json")
        document = json.loads(manifest.read_bytes())
        document["config_sha256"] = hashlib.sha256(updated).hexdigest()
        manifest.write_bytes(storage.encode(document))
        self.owner.invoke("setup", status=1, reason="formatter binding differs from setup")
        self.assertFalse(self.owner.commands.exists())

    def test_unapproved_superblock_holds_at_setup(self):
        for control, reason in (("missing-project-feature", "ext4 feature binding differs"),
                                ("missing-64bit-feature", "ext4 feature binding differs"),
                                ("extra-ext4-feature", "ext4 feature binding differs"),
                                ("needs-recovery-at-format", "ext4 feature binding differs"),
                                ("wrong-block-size", "ext4 superblock geometry differs"),
                                ("wrong-block-count", "ext4 superblock geometry differs"),
                                ("wrong-journal", "ext4 superblock geometry differs"),
                                ("reserved-blocks", "ext4 superblock geometry differs"),
                                ("missing-project-inode", "ext4 superblock geometry differs"),
                                ("wrong-inode-size", "ext4 superblock geometry differs"),
                                ("duplicate-ext4-field", "ambiguous ext4 field Inode size")):
            with self.subTest(control=control):
                bundle = fixture.Owner()
                self.addCleanup(bundle.doCleanups)
                bundle.setUp()
                (bundle.root / control).touch()
                bundle.invoke("setup", status=1, reason=reason)
                self.assertFalse(bundle.ready.exists())
                self.assertNotIn("mount -o", bundle.commands.read_text())

    def test_mounted_inode_count_must_match_format_before_project_writes(self):
        (self.root / "wrong-mounted-inodes").touch()
        self.owner.invoke("setup", status=1, reason="mounted and formatted inode counts differ")
        live = self.root / "mnt/upms/instance/live"
        self.assertNotIn("user.stub_project", os.listxattr(live))
        self.assertFalse(self.owner.ready.exists())

    def test_fresh_instance_rejects_unexpected_saved_geometry(self):
        self.owner.invoke("setup", status=fixture.KILLED, cut="mounted-instance")
        state = json.loads(self.owner.state.read_bytes())
        instance = state["volumes"]["instance"][-1]
        self.assertEqual(instance["step"], "opening")
        instance["storage"] = {}
        self.owner.state.write_bytes(storage.encode(state))
        self.owner.invoke("setup", status=1, reason="missing or unexpected generation storage evidence")
        self.assertFalse(self.owner.ready.exists())

    def test_private_and_public_geometry_must_agree(self):
        self.owner.invoke("setup")
        path = self.owner.storage_record
        record = json.loads(path.read_bytes())
        record["generations"][0]["geometry"][0] -= 1
        path.write_bytes(storage.encode(record))
        self.owner.invoke("status", status=1, reason="generation storage readback differs")

    def test_project_root_inode_cannot_be_replaced(self):
        self.owner.invoke("setup")
        live = self.root / "mnt/upms/instance/live"
        live.rename(live.with_name("new-name"))
        attributes = os.getxattr(live.with_name("new-name"), "user.stub_project")
        live.mkdir(mode=0o700)
        os.setxattr(live, "user.stub_project", attributes)
        self.owner.invoke("status", status=1, reason="unaccounted setup role content or identity: live")

    def test_readiness_checks_adopted_project_tag_without_quota_writes(self):
        self.owner.invoke("setup")
        mount = self.root / "mnt/upms/instance"
        before = os.getxattr(mount, "user.stub_quota_1")
        os.removexattr(mount / "live", "user.stub_project")
        self.owner.invoke("status", status=1, reason="project ID or inheritance differs")
        self.assertEqual(os.getxattr(mount, "user.stub_quota_1"), before)

    def test_legacy_setup_and_open_hold_before_devices(self):
        self.owner.invoke("setup")
        state = json.loads(self.owner.state.read_bytes())
        del state["volumes"]["instance"][0]["storage"]
        self.owner.state.write_bytes(storage.encode(state))
        before = self.owner.commands.read_bytes()
        self.owner.invoke("open", installed=True, status=1, reason="legacy generation storage unbound")
        self.assertEqual(self.owner.commands.read_bytes(), before)

    def test_interrupted_scratch_resume_checks_its_bound_geometry(self):
        self.owner.invoke("setup")
        prior = self.owner.seed_interrupted_open()
        target = self.root / "mnt/upms/verify"
        raw = os.getxattr(target, "user.stub_geometry")
        changed = json.loads(raw)
        changed[0] -= 1
        os.setxattr(target, "user.stub_geometry", json.dumps(changed).encode())
        self.owner.invoke("open", installed=True, status=1, reason="mounted generation geometry or formatter differs")
        self.assertFalse(self.owner.ready.exists())
        os.setxattr(target, "user.stub_geometry", raw)
        self.owner.invoke("open", installed=True)
        verified = next(item for item in self.owner.read().current if item.name == "verify")
        self.assertEqual(verified.filesystem_uuid, prior)

    def test_open_adopts_without_reset_and_status_detects_geometry_loss(self):
        self.owner.invoke("setup")
        path = self.root / "mnt/upms/instance"
        key = "user.stub_quota_1"
        before = os.getxattr(path, key)
        fields = struct.unpack("=QQQQQQ", before)
        os.setxattr(path, key, struct.pack("=QQQQQQ", fields[0] - 1, *fields[1:]))
        self.owner.invoke("open", installed=True, status=1, reason="project limits differ")
        self.assertEqual(struct.unpack("=QQQQQQ", os.getxattr(path, key))[0], fields[0] - 1)
        os.setxattr(path, key, before)
        geometry = json.loads(os.getxattr(path, "user.stub_geometry"))
        geometry[0] -= 1
        os.setxattr(path, "user.stub_geometry", json.dumps(geometry).encode())
        self.owner.invoke("status", status=1, reason="mounted generation geometry or formatter differs")


class ReaderStorage(unittest.TestCase):
    def setUp(self):
        from tests.test_gateb_integration import EnrolledHost

        fixture_host = EnrolledHost()
        self.addCleanup(fixture_host.doCleanups)
        fixture_host.build_host()
        observe = host._observe_chain
        fixture_host.simulate_kernel()
        # Other integration cases supply independent Round A fixture totals.
        # These cases take the owner storage record through the actual reader.
        self.enterContext(patch.object(host, "_observe_chain", observe))
        self.lock = self.enterContext(host.lifecycle_acquisition(fixture_host.paths, fixture=True))
        self.record = fixture_host.owner.storage_record

    def test_publication_reaches_model_current_generation_and_chain(self):
        from upms.gateb_owner_records import read_owner_records

        records = read_owner_records(self.lock)
        with patch.object(host, "_observe_chain", wraps=host._observe_chain) as observe:
            ready = host.observe_readiness(self.lock)
        self.assertEqual(ready.status, "current", ready.reason)
        evidence = json.loads(self.record.read_bytes())
        expected = [host.MountedGeometry(*row["geometry"]) for row in evidence["generations"]]
        self.assertEqual([call.args[1].mounted_geometry for call in observe.call_args_list], expected)
        self.assertEqual([chain.mounted_geometry for chain in ready.observations], expected)
        self.assertTrue(all(item.mounted_geometry is None for item in records.manifest.current))

    def test_r13_metadata_survives_withdrawal_and_stale_storage(self):
        from upms.gateb_owner_records import read_owner_records

        baseline = read_owner_records(self.lock)
        self.lock.target.with_name("ready").unlink()
        document = json.loads(self.record.read_bytes())
        document["generations"][1]["generation"] += 1
        self.record.write_bytes(storage.encode(document))
        self.assertEqual(read_owner_records(self.lock), baseline)
        self.assertEqual(host.observe_readiness(self.lock).status, "absent")

    def test_model_rejects_mismatched_storage_root_inode(self):
        document = json.loads(self.record.read_bytes())
        document["generations"][0]["root_inode"] += 1
        self.record.write_bytes(storage.encode(document))
        ready = host.observe_readiness(self.lock)
        self.assertEqual(ready.status, "unproved")
        self.assertIn("storage generation root inode differs", ready.reason)

    def test_model_rejects_storage_change_during_readiness(self):
        with patch.object(host, "read_storage", side_effect=[self.record.read_bytes(), None]):
            ready = host.observe_readiness(self.lock)
        self.assertEqual(ready.status, "unproved")
        self.assertIn("publication changed during observation", ready.reason)
