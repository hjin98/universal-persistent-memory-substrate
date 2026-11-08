"""Tests for the UPMS host confidentiality check, against a fake /proc and /sys.

Run: python3 -m unittest -v test_upms_hostcheck   (from this directory)
"""
import ast, builtins, io, json, os, shutil, signal, stat, subprocess, sys, tempfile, threading, time, unittest
from contextlib import redirect_stdout
from unittest import mock

import upms_hostcheck as hc


def wr(path, text):
    """Write a fixture file and close it."""
    with open(path, "w") as f:
        f.write(text)


class FakeHost(unittest.TestCase):
    def setUp(self):
        # R28-05: everything a test creates lives under one base, which also bounds the
        # checker's ancestor search, so the reviewer's own directories are never consulted
        self.base = os.path.realpath(tempfile.mkdtemp(prefix="hcbase"))
        self._tempdir = tempfile.tempdir
        tempfile.tempdir = self.base
        self.root = tempfile.mkdtemp(prefix="hcroot")
        self.home = tempfile.mkdtemp(prefix="hchome")
        self.nodes = {}  # fake block-device nodes: path -> device number
        self.h = hc.Host(self.root, home=self.home, system="Linux", devnodes=self.nodes, env={}, top=self.base)  # R27-04: no inherited CODEX_HOME etc.

    def tearDown(self):
        tempfile.tempdir = self._tempdir
        for dp, dn, fn in os.walk(self.base):
            for n in dn:
                if not os.path.islink(os.path.join(dp, n)):
                    os.chmod(os.path.join(dp, n), 0o700)
        shutil.rmtree(self.base)

    def put(self, path, text=""):
        full = os.path.join(self.root, path.lstrip("/"))
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(text)
        return full

    SYSFS = [(("sd", "hd"), "/sys/devices/pci0000:00/0000:00:17.0/ata{k}/host0/target0:0:0/0:0:0:0/block/{n}"),
             (("vd",), "/sys/devices/pci0000:00/virtio{k}/block/{n}"),
             (("xvd",), "/sys/devices/vbd-{k}/block/{n}"),
             (("mmcblk",), "/sys/devices/platform/mmc{k}/mmc_host/mmc0/block/{n}"),
             (("nvme",), "/sys/devices/pci0000:00/nvme{k}/block/{n}")]

    def blockdev(self, key, name=None, crypt=False, slaves=(), dm=False, node=None, uuid=None, path=None):
        """A block device in the fake sysfs: its directory sits where the kernel puts that kind of
        device (so a SATA disk hangs from ata, a virtio disk from virtio), linked from /sys/dev/block."""
        link = os.path.join(self.root, "sys/dev/block", key)
        if not os.path.lexists(link):
            if path is None:
                k = key.replace(":", "_")
                path = next((t for pre, t in self.SYSFS if name and name.startswith(pre)), "/sys/devices/virtual/block/{n}_{k}").format(k=k, n=name or "dev")
            real = os.path.join(self.root, path.lstrip("/"))
            os.makedirs(real, exist_ok=True)
            os.makedirs(os.path.dirname(link), exist_ok=True)
            os.symlink(real, link)
        self.put("/sys/dev/block/%s/dev" % key, key)
        if uuid:
            self.put("/sys/dev/block/%s/dm/uuid" % key, uuid)
        if name:
            self.put("/sys/dev/block/%s/uevent" % key, "MAJOR=%s\nMINOR=%s\nDEVNAME=%s\n" % (tuple(key.split(":")) + (name,)))
            self.nodes[node or "/dev/%s" % name] = key
        if crypt:
            self.put("/sys/dev/block/%s/dm/uuid" % key, "CRYPT-LUKS2-0123-x")
        elif dm:
            self.put("/sys/dev/block/%s/dm/uuid" % key, "LVM-abc")
        if slaves:
            for s in slaves:
                self.put("/sys/dev/block/%s/slaves/%s" % (key, s), "")
        if name:
            self.put("/sys/class/block/%s/dev" % name, key)

    def swapfile_on(self, **kw):
        full = self.put("/swapfile")
        st = os.stat(full)
        key = "%d:%d" % (os.major(st.st_dev), os.minor(st.st_dev))
        self.blockdev(key, **kw)
        self.put("/proc/swaps", "Filename Type Size Used Priority\n/swapfile file 1024 0 -2\n")
        return key

    def lv(self, fs, check):
        return [f["level"] for f in fs if f["check"] == check]

    def denied(self, path):
        if os.geteuid() == 0:
            self.skipTest("root can read anything")
        os.chmod(os.path.join(self.root, path.lstrip("/")), 0)

    SWAPS = "Filename Type Size Used Priority\n"


class TestHost(unittest.TestCase):
    def test_is_decimal_ascii_only(self):
        for value in ("0", "1234567890", "00012"):
            with self.subTest(value=value):
                self.assertTrue(hc.is_decimal(value))
        for value in (None, 12, b"12", "", " ", " 12", "12 ", "12\n", "+12", "-12", "1.2", "word", "²", "١", "1²", "1١"):
            with self.subTest(value=value):
                self.assertFalse(hc.is_decimal(value))

    def test_devkey_ascii_only(self):
        for value in ("0:0", "253:0", "0253:000"):
            with self.subTest(value=value):
                self.assertTrue(hc.is_devkey(value))
        for value in (None, "", "253:", ":0", "253:²", "²:0", "253:١", "١:0", "253:0\n"):
            with self.subTest(value=value):
                self.assertFalse(hc.is_devkey(value))

    def test_home_uses_explicit_argument_or_host_environment(self):
        with mock.patch.dict(os.environ, {"HOME": "/inherited-home"}, clear=True):
            self.assertEqual(hc.Host(home="/explicit-home", env={"HOME": "/env-home"}).home, "/explicit-home")
            self.assertEqual(hc.Host(env={"HOME": "/env-home"}).home, "/env-home")
            self.assertEqual(hc.Host().home, "/inherited-home")
            self.assertIsNone(hc.Host(env={}).home)
        for value in ("", "relative/home", "~"):
            with self.subTest(value=value):
                self.assertIsNone(hc.Host(home=value, env={}).home)
                self.assertIsNone(hc.Host(env={"HOME": value}).home)

    def test_home_without_home_never_looks_up_accounts(self):
        with mock.patch.dict(os.environ, {}, clear=True), \
             mock.patch("pwd.getpwuid", side_effect=AssertionError("account lookup")) as account, \
             mock.patch("os.path.expanduser", side_effect=AssertionError("home lookup")) as expand:
            self.assertIsNone(hc.Host(home=None, env={}).home)
            self.assertIsNone(hc.Host().home)
        account.assert_not_called()
        expand.assert_not_called()


class TestMalformedAndDenied(FakeHost):
    """R19-03, R19-04: each source, valid otherwise, made malformed or denied on its own."""

    def valid(self):
        self.put("/proc/swaps", self.SWAPS)
        self.put("/sys/power/state", "freeze mem disk\n"); self.put("/sys/power/resume", "0:0\n"); self.put("/proc/cmdline", "ro\n")
        self.put("/proc/sys/kernel/core_pattern", "|/bin/false\n"); self.put("/sys/kernel/kexec_crash_loaded", "0\n")
        self.put("/proc/sys/kernel/yama/ptrace_scope", "1\n")
        self.put("/etc/passwd", "root:x:0:0:root:/root:/bin/sh\nme:x:%d:1000::/home/me:/bin/sh\n" % os.getuid())
        self.put("/etc/group", "sudo:x:27:\n")
        self.put("/proc/self/mountinfo", "1 0 8:1 / / rw - ext4 /dev/sda1 rw\n"); self.blockdev("8:1", "sda1")

    def levels(self, d=None):
        return {c: self.lv(fs, c) for c, fs in (("swap", hc.check_swap(self.h)), ("hibernation", hc.check_hibernation(self.h)),
                ("crash-dumps", hc.check_core_dumps(self.h)), ("memory-inspection", hc.check_ptrace(self.h)),
                ("administrators", hc.check_admins(self.h)), ("data-directory", hc.check_data_dir(self.h, d or self.home)))}

    def test_valid_baseline(self):
        self.valid(); lv = self.levels()
        self.assertEqual(lv["swap"], [hc.OK]); self.assertEqual(lv["hibernation"], [hc.INFO]); self.assertEqual(lv["crash-dumps"], [hc.INFO, hc.OK])
        self.assertEqual(lv["memory-inspection"], [hc.OK]); self.assertEqual(lv["administrators"], [hc.INFO]); self.assertEqual(lv["data-directory"][0], hc.INFO)
        f = hc.check_data_dir(self.h, self.home)[0]
        self.assertIn("virtual machine", f["detail"])
        self.assertIn("not examined", f["detail"])

    SOURCES = [("/proc/swaps", "swap"), ("/sys/power/state", "hibernation"), ("/sys/power/resume", "hibernation"), ("/proc/cmdline", "hibernation"),
               ("/proc/sys/kernel/core_pattern", "crash-dumps"), ("/sys/kernel/kexec_crash_loaded", "crash-dumps"),
               ("/proc/sys/kernel/yama/ptrace_scope", "memory-inspection"), ("/etc/passwd", "administrators"), ("/etc/group", "administrators"),
               ("/proc/self/mountinfo", "data-directory")]

    def test_absent_sources_unknown(self):
        for path, check in (("/sys/power/resume", "hibernation"), ("/proc/cmdline", "hibernation"), ("/proc/self/mountinfo", "data-directory")):
            self.valid(); os.remove(os.path.join(self.root, path.lstrip("/")))
            self.assertIn(hc.UNKNOWN, self.levels()[check], path)

    def test_each_source_denied(self):
        if os.geteuid() == 0:
            self.skipTest("root can read anything")
        for path, check in self.SOURCES:
            self.valid(); self.denied(path)
            self.assertIn(hc.UNKNOWN, self.levels()[check], path)
            os.chmod(os.path.join(self.root, path.lstrip("/")), 0o600)

    def test_each_source_malformed(self):
        bad = {"/proc/swaps": "Filename Type\n", "/proc/cmdline": "ro resume=\n", "/sys/power/state": "mem banana\n", "/sys/power/resume": "sda2\n",
               "/proc/sys/kernel/core_pattern": "\n", "/sys/kernel/kexec_crash_loaded": "2\n", "/proc/sys/kernel/yama/ptrace_scope": "x\n",
               "/etc/passwd": "me:x:not-a-uid:1000::/home/me:/bin/sh\n", "/etc/group": "sudo:x:not-a-gid:\n",
               "/proc/self/mountinfo": "1 0 8:1 / / rw - ext4 /dev/sda1 rw\n100 1 0:42 / %s rw\n"}
        for path, check in self.SOURCES:
            if path not in bad:
                continue
            self.valid(); self.put(path, bad[path] % os.path.realpath(self.home) if "%s" in bad[path] else bad[path])
            self.assertIn(hc.UNKNOWN, self.levels()[check], path)

    def test_device_name_unestablished_unknown(self):
        self.valid(); self.blockdev("8:18", "sdb2"); os.remove(os.path.join(self.root, "sys/dev/block/8:18/uevent"))
        self.put("/proc/swaps", self.SWAPS + "/dev/sdb2 partition 1024 0 -2\n")
        self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.UNKNOWN])

    def test_swap_table_accepted_only_whole(self):
        # R28-06: one malformed row makes the whole table UNKNOWN, before or after a reassuring row
        self.blockdev("253:0", "dm-0", crypt=True); self.nodes["/dev/mapper/cryptswap"] = "253:0"
        for rows in ("/dev/mapper/cryptswap partition 1024 0 -2\n/bad partition 1024\n", "/bad partition 1024\n/dev/mapper/cryptswap partition 1024 0 -2\n"):
            self.put("/proc/swaps", self.SWAPS + rows)
            self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.UNKNOWN], rows)

    def test_swap_unicode_numbers_reject_whole_table(self):
        self.blockdev("253:0", "dm-0", crypt=True)
        good = "/dev/dm-0 partition 1024 0 -2\n"
        self.put("/proc/swaps", self.SWAPS + good)
        self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.OK])
        for field in (2, 3, 4):
            for digit in ("²", "١"):
                parts = good.split()
                parts[field] = "-" + digit if field == 4 else digit
                bad = " ".join(parts) + "\n"
                for rows in (bad, good + bad, bad + good):
                    with self.subTest(field=field, digit=digit, rows=rows):
                        self.put("/proc/swaps", self.SWAPS + rows)
                        self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.UNKNOWN])

    def test_account_unicode_numbers_malformed_like_words(self):
        self.valid()
        self.assertEqual(self.lv(hc.check_admins(self.h), "administrators"), [hc.INFO])
        for path, good, fields, width, numeric in (
                ("/etc/passwd", "root:x:0:0:root:/root:/bin/sh\n", (2, 3), 7, (2, 3)),
                ("/etc/group", "sudo:x:27:\n", (2,), 4, (2,))):
            for field in fields:
                for value in ("not-a-number", "²", "١"):
                    parts = good.rstrip("\n").split(":")
                    parts[0], parts[field] = "other", value
                    bad = ":".join(parts) + "\n"
                    for rows in (bad, good + bad, bad + good):
                        with self.subTest(path=path, field=field, value=value, rows=rows):
                            self.valid(); self.put(path, rows)
                            self.assertIsNone(hc.read_table(self.h, path, width, numeric))
                            self.assertEqual(self.lv(hc.check_admins(self.h), "administrators"), [hc.UNKNOWN])

    def test_mount_unicode_numbers_reject_whole_table(self):
        self.valid()
        good = "1 0 8:1 / / rw - ext4 /dev/sda1 rw\n"
        self.assertEqual(hc.mount_of(self.h, self.home), ("/", "ext4", "8:1"))
        for field in (0, 1, 2):
            for digit in ("²", "١"):
                values = (digit,) if field != 2 else (digit + ":2", "8:" + digit)
                for value in values:
                    parts = "100 1 8:2 / /unrelated rw - ext4 /dev/sdb2 rw".split()
                    parts[field] = value
                    bad = " ".join(parts) + "\n"
                    for rows in (good + bad, bad + good):
                        with self.subTest(field=field, value=value, rows=rows):
                            self.put("/proc/self/mountinfo", rows)
                            self.assertEqual(hc.mount_of(self.h, self.home), "the mount table is not in the expected form")
                            self.assertEqual(self.lv(hc.check_data_dir(self.h, self.home), "data-directory")[0], hc.UNKNOWN)

    def test_malformed_rows_beside_reassuring_inputs(self):
        # R20-03: rows malformed in a single field, against inputs that are otherwise reassuring
        self.valid(); self.blockdev("253:0", "dm-0", crypt=True); self.nodes["/dev/mapper/cryptswap"] = "253:0"
        self.put("/proc/swaps", self.SWAPS + "/dev/mapper/cryptswap partition 1024 0 -2\n")
        self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.OK])
        for row in ("/dev/mapper/cryptswap partition not-a-size 0 -2", "/dev/mapper/cryptswap partition 1024 x -2",
                    "/dev/mapper/cryptswap partition 1024 0 high", "/dev/mapper/cryptswap partition 1024 0 -2 extra",
                    "/dev/mapper/cryptswap partition 1024 0 --2", "/dev/mapper/cryptswap partition 1024 0 2-", "/dev/mapper/cryptswap partition 1024 0 -"):
            self.put("/proc/swaps", self.SWAPS + row + "\n")
            self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.UNKNOWN], row)
        self.valid()
        self.assertIn("No other account", hc.check_admins(self.h)[0]["summary"])
        for path, text in (("/etc/group", "sudo:x:27::alice\n"), ("/etc/group", "sudo:x:27\n"),
                           ("/etc/passwd", "root:x:0:0:root:/root:/bin/sh:extra\nme:x:%d:1000::/home/me:/bin/sh\n" % os.getuid())):
            self.valid(); self.put(path, text)
            self.assertEqual(self.lv(hc.check_admins(self.h), "administrators"), [hc.UNKNOWN], text)

    def test_mount_row_extra_field_beside_reassuring_input(self):
        # R21-03: a row with a field too many after the separator, where the valid row gives INFO
        self.valid()
        f = hc.check_data_dir(self.h, self.home)[0]
        self.assertEqual(f["level"], hc.INFO)
        self.assertIn("virtual machine", f["detail"])
        self.assertIn("not examined", f["detail"])
        self.put("/proc/self/mountinfo", "1 0 8:1 / / rw - ext4 /dev/sda1 rw extra\n")
        self.assertEqual(self.levels()["data-directory"][0], hc.UNKNOWN)
        self.put("/proc/self/mountinfo", "1 0 8:1 / / rw shared:1 master:2 - ext4 /dev/sda1 rw\n")  # optional fields before the separator are valid
        f = hc.check_data_dir(self.h, self.home)[0]
        self.assertEqual(f["level"], hc.INFO)
        self.assertIn("virtual machine", f["detail"])
        self.assertIn("not examined", f["detail"])

    def test_dm_uuid_empty_unknown(self):
        # an empty dm identity is a device-mapper device of unknown kind, never plain storage
        self.blockdev("253:8", "dm-8"); self.put("/sys/dev/block/253:8/dm/uuid", "")
        self.assertEqual(hc.encryption_of(self.h, "253:8"), hc.UNKNOWN)

    def test_device_name_denied_or_malformed_unknown(self):
        for spoil in ("deny", "nodevname"):
            self.valid(); self.blockdev("8:18", "sdb2")
            if spoil == "deny":
                self.denied("/sys/dev/block/8:18/uevent")
            else:
                self.put("/sys/dev/block/8:18/uevent", "MAJOR=8\nMINOR=18\n")
            self.put("/proc/swaps", self.SWAPS + "/dev/sdb2 partition 1024 0 -2\n")
            self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.UNKNOWN], spoil)
            os.chmod(os.path.join(self.root, "sys/dev/block/8:18/uevent"), 0o600)

    def test_slave_device_number_malformed_unknown(self):
        self.blockdev("253:0", "dm-0", crypt=True)
        self.blockdev("253:1", "dm-1", dm=True, slaves=["dm-0"])
        self.put("/proc/swaps", self.SWAPS + "/dev/dm-1 partition 1024 0 -2\n")
        for dev in ("garbage", "253:0/", "253:0 x", " 253:0:1", "253:00a", "253:²", "253:١"):
            with self.subTest(dev=dev):
                # Every colon-containing malformed key resolves to encrypted storage;
                # rejection must depend on its syntax, not an absent sysfs directory.
                if ":" in dev and dev != "253:0/":
                    os.symlink(os.path.join(self.root, "sys/dev/block/253:0"),
                               os.path.join(self.root, "sys/dev/block", dev.strip()))
                self.put("/sys/class/block/dm-0/dev", dev + "\n")
                self.assertEqual(hc.encryption_of(self.h, "253:1"), hc.UNKNOWN)
                self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.UNKNOWN])
        self.put("/sys/class/block/dm-0/dev", "253:0\n")
        self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.OK])

    def test_dm_uuid_denied_unknown(self):
        self.blockdev("253:9", "dm-9", crypt=True); self.denied("/sys/dev/block/253:9/dm/uuid")
        self.assertEqual(hc.encryption_of(self.h, "253:9"), hc.UNKNOWN)


class TestEncryptionOf(FakeHost):
    def test_partition_plain(self):
        self.blockdev("8:2", "sda2")
        self.assertEqual(hc.encryption_of(self.h, "8:2"), hc.PLAIN)

    def test_crypt_device(self):
        self.blockdev("253:0", "dm-0", crypt=True)
        self.assertEqual(hc.encryption_of(self.h, "253:0"), hc.ENCRYPTED)

    def test_zero_padded_device_key(self):
        self.blockdev("253:0", "dm-0", crypt=True)
        self.assertEqual(hc.encryption_of(self.h, "0253:000"), hc.ENCRYPTED)
        self.assertEqual(hc.devname_of(self.h, "0253:000"), "dm-0")

    def test_zero_padded_slave_device_key(self):
        self.blockdev("253:0", "dm-0", crypt=True)
        self.blockdev("253:1", "dm-1", dm=True, slaves=["dm-0"])
        self.put("/sys/class/block/dm-0/dev", "0253:000\n")
        self.assertEqual(hc.encryption_of(self.h, "253:1"), hc.ENCRYPTED)

    def test_malformed_key_unknown(self):
        self.blockdev("253:0", "dm-0", crypt=True)
        self.assertEqual(hc.encryption_of(self.h, "253:0/"), hc.UNKNOWN)
        self.assertEqual(hc.encryption_of(self.h, "253:0"), hc.ENCRYPTED)

    def test_lvm_on_crypt_is_encrypted(self):
        self.blockdev("253:0", "dm-0", crypt=True, slaves=["sda2"])
        self.blockdev("8:2", "sda2")
        self.blockdev("253:1", "dm-1", dm=True, slaves=["dm-0"])
        self.assertEqual(hc.encryption_of(self.h, "253:1"), hc.ENCRYPTED)

    def test_mixed_slaves_plain(self):
        self.blockdev("253:0", "dm-0", crypt=True)
        self.blockdev("8:3", "sda3")
        self.blockdev("253:2", "dm-2", dm=True, slaves=["dm-0", "sda3"])
        self.assertEqual(hc.encryption_of(self.h, "253:2"), hc.PLAIN)

    def test_unresolved_slave_unknown(self):
        self.blockdev("253:0", "dm-0", crypt=True)
        self.blockdev("253:3", "dm-3", dm=True, slaves=["dm-0", "ghost"])
        self.assertEqual(hc.encryption_of(self.h, "253:3"), hc.UNKNOWN)

    def test_dm_without_slaves_unknown(self):
        self.blockdev("253:4", "dm-4", dm=True)
        self.assertEqual(hc.encryption_of(self.h, "253:4"), hc.UNKNOWN)

    def test_missing_device_unknown(self):
        self.assertEqual(hc.encryption_of(self.h, "9:9"), hc.UNKNOWN)

    def test_only_dm_crypt_types_encrypt(self):
        # R28-03: dm-integrity and dm-verity carry CRYPT- UUIDs but encrypt nothing
        self.blockdev("8:2", "sda2")
        self.blockdev("253:20", "dm-20", uuid="CRYPT-INTEGRITY-abc-x", slaves=["sda2"])
        self.assertEqual(hc.encryption_of(self.h, "253:20"), hc.PLAIN)
        self.blockdev("253:21", "dm-21", uuid="CRYPT-VERITY-abc-x", slaves=["sda2"])
        self.assertEqual(hc.encryption_of(self.h, "253:21"), hc.PLAIN)
        self.blockdev("253:22", "dm-22", uuid="CRYPT-SUBDEV-abc-x", slaves=["sda2"])     # LUKS2 integrity subdevice
        self.blockdev("253:23", "dm-23", uuid="CRYPT-LUKS2-abc-x", slaves=["dm-22"])    # dm-crypt over it
        self.assertEqual(hc.encryption_of(self.h, "253:23"), hc.ENCRYPTED)
        self.blockdev("253:24", "dm-24", uuid="CRYPT-NEWTYPE-abc-x", slaves=["sda2"])
        self.assertEqual(hc.encryption_of(self.h, "253:24"), hc.UNKNOWN)
        self.nodes["/dev/mapper/intswap"] = "253:20"
        self.put("/proc/swaps", self.SWAPS + "/dev/mapper/intswap partition 1024 0 -2\n")
        self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.WARN])   # integrity-only swap is plaintext

    def test_unreadable_slaves_unknown(self):
        self.blockdev("253:5", "dm-5", dm=True, slaves=["sdb1"])
        os.chmod(os.path.join(self.root, "sys/dev/block/253:5/slaves"), 0)
        if os.geteuid() == 0:
            self.skipTest("root can read anything")
        self.assertEqual(hc.encryption_of(self.h, "253:5"), hc.UNKNOWN)

    def test_luks2_subdevice_over_plain_is_plain(self):
        self.blockdev("8:2", "sda2")
        self.blockdev("253:22", "dm-22", uuid="CRYPT-SUBDEV-abc-x", slaves=["sda2"])
        self.assertEqual(hc.encryption_of(self.h, "253:22"), hc.PLAIN)

    def test_luks2_subdevice_over_encrypted_is_encrypted(self):
        self.blockdev("253:0", "dm-0", uuid="CRYPT-LUKS2-abc-x")
        self.blockdev("253:22", "dm-22", uuid="CRYPT-SUBDEV-abc-x", slaves=["dm-0"])
        self.assertEqual(hc.encryption_of(self.h, "253:22"), hc.ENCRYPTED)

    def test_luks2_subdevice_over_unresolved_is_unknown(self):
        self.blockdev("253:22", "dm-22", uuid="CRYPT-SUBDEV-abc-x", slaves=["ghost"])
        self.assertEqual(hc.encryption_of(self.h, "253:22"), hc.UNKNOWN)


class TestDeviceNodes(unittest.TestCase):
    def test_real_nodes(self):
        """Live smoke check of the real /dev, not an isolated fixture."""
        h = hc.Host("/")
        self.assertIsNone(h.devnum("/dev/null"))          # a character device is not a block device
        self.assertIsNone(h.devnum(hc.__file__))          # nor is a regular file
        self.assertEqual(h.devnum("/dev/no-such-node"), hc.ABSENT)
        blk = []
        for n in (os.listdir("/dev") if os.path.isdir("/dev") else []):
            try:   # F-01: a dangling link (such as /dev/log without journald) is skipped, not fatal
                if stat.S_ISBLK(os.stat(os.path.join("/dev", n)).st_mode):
                    blk.append(os.path.join("/dev", n))
            except OSError:
                continue
        if blk:
            st = os.stat(blk[0])
            self.assertEqual(h.devnum(blk[0]), "%d:%d" % (os.major(st.st_rdev), os.minor(st.st_rdev)))


class TestSwap(FakeHost):
    def test_null_cipher_limit_meaning(self):
        self.assertTrue(hc.NULL_CIPHER_LIMIT)
        self.assertIn("cipher_null", hc.NULL_CIPHER_LIMIT)
        self.assertIn("administrator", hc.NULL_CIPHER_LIMIT)

    def test_no_swap(self):
        self.put("/proc/swaps", "Filename Type Size Used Priority\n")
        self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.OK])

    def test_unencrypted_swapfile_warns(self):
        self.swapfile_on()
        fs = hc.check_swap(self.h)
        self.assertEqual(self.lv(fs, "swap"), [hc.WARN])
        self.assertIn("swapoff /swapfile", fs[0]["action"])

    def test_encrypted_swapfile_ok(self):
        self.swapfile_on(crypt=True)
        fs = hc.check_swap(self.h)
        self.assertEqual(self.lv(fs, "swap"), [hc.OK])
        self.assertIn("cipher_null", fs[0]["detail"])
        self.assertIn("administrator", fs[0]["detail"])

    def test_swap_partition_by_sysfs(self):
        self.blockdev("8:18", "sdb2")
        self.put("/proc/swaps", "Filename Type Size Used Priority\n/dev/sdb2 partition 1024 0 -2\n")
        self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.WARN])

    def zram(self, backing=None):
        self.blockdev("252:0", "zram0")
        if backing is not None:
            self.put("/sys/dev/block/252:0/backing_dev", backing)
        self.put("/proc/swaps", self.SWAPS + "/dev/zram0 partition 1024 0 100\n")

    def test_zram_without_backing_ok(self):
        self.zram("none\n")
        self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.OK])

    def test_zram_unencrypted_backing_warns(self):
        self.zram("/dev/sdc1\n"); self.blockdev("8:33", "sdc1")
        self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.WARN])

    def test_zram_encrypted_backing_ok(self):
        self.zram("/dev/dm-7\n"); self.blockdev("253:7", "dm-7", crypt=True)
        fs = hc.check_swap(self.h)
        self.assertEqual(self.lv(fs, "swap"), [hc.OK])
        self.assertIn("cipher_null", fs[0]["detail"])
        self.assertIn("administrator", fs[0]["detail"])

    def test_zram_backing_absent_unknown(self):
        self.zram()
        self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.UNKNOWN])

    def test_zram_backing_denied_unknown(self):
        self.zram("none\n"); self.denied("/sys/dev/block/252:0/backing_dev")
        self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.UNKNOWN])

    def test_zram_backing_empty_or_odd_unknown(self):
        for v in ("", "\n", "garbage\n"):
            self.zram(v)
            self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.UNKNOWN], repr(v))

    def test_file_named_like_zram_is_a_file(self):
        # R18-01: a swap file called zram0 is judged by the file system holding it
        self.blockdev("252:0", "zram0"); self.put("/sys/dev/block/252:0/backing_dev", "none\n")
        full = self.put("/var/swap/zram0")
        st = os.stat(full); self.blockdev("%d:%d" % (os.major(st.st_dev), os.minor(st.st_dev)))
        self.put("/proc/swaps", self.SWAPS + "/var/swap/zram0 file 1024 0 -2\n")
        self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.WARN])

    def test_device_alias_by_number(self):
        # an alias node is resolved by its device number, not its name
        self.blockdev("253:0", "dm-0", crypt=True); self.nodes["/dev/mapper/cryptswap"] = "253:0"
        self.put("/proc/swaps", self.SWAPS + "/dev/mapper/cryptswap partition 1024 0 -2\n")
        fs = hc.check_swap(self.h)
        self.assertEqual(self.lv(fs, "swap"), [hc.OK])
        self.assertIn("cipher_null", fs[0]["detail"])
        self.assertIn("administrator", fs[0]["detail"])

    def test_zram_identified_by_number_not_name(self):
        # a node named zram5 that is really sda2 is a partition; an alias of zram0 is zram
        self.blockdev("8:2", "sda2"); self.nodes["/dev/zram5"] = "8:2"
        self.put("/proc/swaps", self.SWAPS + "/dev/zram5 partition 1024 0 -2\n")
        self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.WARN])
        self.blockdev("252:0", "zram0"); self.put("/sys/dev/block/252:0/backing_dev", "none\n"); self.nodes["/dev/swapz"] = "252:0"
        self.put("/proc/swaps", self.SWAPS + "/dev/swapz partition 1024 0 100\n")
        self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.OK])

    def test_partition_node_unidentified_unknown(self):
        self.put("/sys/class/block/sdb2/dev", "8:18")  # a name alone is not identity
        self.put("/proc/swaps", self.SWAPS + "/dev/sdb2 partition 1024 0 -2\n")
        self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.UNKNOWN])

    def test_malformed_swaps_unknown(self):
        for t in ("", "\n", "garbage line\n", self.SWAPS + "/swapfile file\n", self.SWAPS + "/x weird 1 0 0\n"):
            self.put("/proc/swaps", t)
            self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.UNKNOWN], repr(t))

    def test_swaps_denied_unknown(self):
        self.put("/proc/swaps", self.SWAPS); self.denied("/proc/swaps")
        self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.UNKNOWN])

    def test_unreadable_is_unknown(self):
        self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.UNKNOWN])


class TestHibernation(FakeHost):
    def offer(self):
        self.put("/sys/power/state", "freeze mem disk\n")
        self.put("/proc/cmdline", "BOOT_IMAGE=/vmlinuz ro quiet\n")

    def test_state_absent_unknown(self):
        self.assertEqual(self.lv(hc.check_hibernation(self.h), "hibernation"), [hc.UNKNOWN])

    def test_state_denied_unknown(self):
        self.put("/sys/power/state", "freeze mem\n"); self.denied("/sys/power/state")
        self.assertEqual(self.lv(hc.check_hibernation(self.h), "hibernation"), [hc.UNKNOWN])

    def test_state_empty_or_odd_unknown(self):
        for v in ("", "\n", "mem banana\n"):
            self.put("/sys/power/state", v)
            self.assertEqual(self.lv(hc.check_hibernation(self.h), "hibernation"), [hc.UNKNOWN], repr(v))

    def test_resume_malformed_unknown(self):
        self.offer(); self.put("/sys/power/resume", "\n")
        self.assertEqual(self.lv(hc.check_hibernation(self.h), "hibernation"), [hc.UNKNOWN])

    def test_resume_by_path_alias(self):
        self.offer(); self.put("/sys/power/resume", "0:0\n"); self.put("/proc/cmdline", "ro resume=/dev/mapper/swap\n")
        self.blockdev("8:2", "sda2"); self.nodes["/dev/mapper/swap"] = "8:2"
        self.assertEqual(self.lv(hc.check_hibernation(self.h), "hibernation"), [hc.WARN])

    def test_zero_padded_resume_device_numbers(self):
        self.offer(); self.blockdev("253:0", "dm-0", crypt=True)
        for resume, cmdline in (("0253:000", "ro"), ("0:0", "ro resume=0253:000"),
                                ("0:0", "ro resume=/dev/mapper/swap")):
            with self.subTest(resume=resume, cmdline=cmdline):
                self.nodes["/dev/mapper/swap"] = "0253:000"
                self.put("/sys/power/resume", resume + "\n")
                self.put("/proc/cmdline", cmdline + "\n")
                self.assertEqual(self.lv(hc.check_hibernation(self.h), "hibernation"), [hc.INFO])
        self.assertEqual(hc.resolve_resume(self.h, "0253:000"), "253:0")

    def test_zero_padded_no_resume_destination(self):
        self.offer(); self.put("/proc/swaps", self.SWAPS)
        self.put("/sys/power/resume", "00:000\n")
        fs = hc.check_hibernation(self.h)
        self.assertEqual(self.lv(fs, "hibernation"), [hc.INFO])
        self.assertIn("no resume destination", fs[0]["summary"])

    def test_no_disk_ok(self):
        self.put("/sys/power/state", "freeze mem\n")
        self.assertEqual(self.lv(hc.check_hibernation(self.h), "hibernation"), [hc.OK])

    def test_no_destination_no_swap_info_not_ok(self):
        self.offer(); self.put("/sys/power/resume", "0:0\n"); self.put("/proc/swaps", self.SWAPS)
        fs = hc.check_hibernation(self.h)
        self.assertEqual(self.lv(fs, "hibernation"), [hc.INFO])
        self.assertIn("User-space", fs[0]["detail"])

    def test_no_destination_with_unencrypted_swap_warns(self):
        # D-145 (b): user-space hibernation can choose the unencrypted swap
        self.swapfile_on(); self.offer(); self.put("/sys/power/resume", "0:0\n")
        fs = hc.check_hibernation(self.h)
        self.assertEqual(self.lv(fs, "hibernation"), [hc.WARN]); self.assertIn("D-145", fs[0]["detail"])

    def test_no_destination_with_encrypted_swap_info(self):
        self.swapfile_on(crypt=True); self.offer(); self.put("/sys/power/resume", "0:0\n")
        fs = hc.check_hibernation(self.h)
        self.assertEqual(self.lv(fs, "hibernation"), [hc.INFO])
        self.assertIn("cipher_null", fs[0]["detail"])
        self.assertIn("administrator", fs[0]["detail"])

    def test_no_destination_with_unknown_swap_unknown(self):
        self.offer(); self.put("/sys/power/resume", "0:0\n")   # /proc/swaps absent
        self.assertEqual(self.lv(hc.check_hibernation(self.h), "hibernation"), [hc.UNKNOWN])

    def test_unencrypted_destination_warns(self):
        self.offer(); self.put("/sys/power/resume", "8:2\n"); self.blockdev("8:2", "sda2")
        self.assertEqual(self.lv(hc.check_hibernation(self.h), "hibernation"), [hc.WARN])

    def test_encrypted_destination_info(self):
        self.offer(); self.put("/sys/power/resume", "253:0\n"); self.blockdev("253:0", "dm-0", crypt=True)
        fs = hc.check_hibernation(self.h)
        self.assertEqual(self.lv(fs, "hibernation"), [hc.INFO])
        self.assertIn("cipher_null", fs[0]["detail"])
        self.assertIn("administrator", fs[0]["detail"])

    def test_unresolved_destination_unknown(self):
        self.offer(); self.put("/proc/cmdline", "ro resume=UUID=deadbeef\n"); self.put("/sys/power/resume", "0:0\n")
        self.assertEqual(self.lv(hc.check_hibernation(self.h), "hibernation"), [hc.UNKNOWN])

    def test_destination_independent_of_unrelated_swap(self):
        # an unencrypted swap elsewhere does not make an encrypted destination a warning
        self.swapfile_on()
        self.offer(); self.put("/sys/power/resume", "253:0\n"); self.blockdev("253:0", "dm-0", crypt=True)
        self.assertEqual(self.lv(hc.check_hibernation(self.h), "hibernation"), [hc.INFO])


class TestCrashAndMemory(FakeHost):
    def test_apport_keeping_dumps_warns(self):
        # D-145 (a): stored user crash dumps are a warning
        self.put("/proc/sys/kernel/core_pattern", "|/usr/share/apport/apport -p%p\n")
        self.put("/sys/kernel/kexec_crash_loaded", "0\n")
        for conf in (None, "enabled=1\n"):
            if conf is not None:
                self.put("/etc/default/apport", conf)
            fs = hc.check_core_dumps(self.h)
            self.assertEqual(self.lv(fs, "crash-dumps"), [hc.WARN, hc.OK], conf)
            self.assertIn("/var/crash", fs[0]["summary"]); self.assertIn("D-145", fs[0]["detail"])

    def test_apport_disabled_but_not_applied_warns(self):
        # R28-04: enabled=0 does nothing while the kernel still hands crashes to apport
        self.put("/proc/sys/kernel/core_pattern", "|/usr/share/apport/apport -p%p\n")
        self.put("/sys/kernel/kexec_crash_loaded", "0\n"); self.put("/etc/default/apport", "# comment\nenabled=0\n")
        fs = hc.check_core_dumps(self.h)
        self.assertEqual(self.lv(fs, "crash-dumps"), [hc.WARN, hc.OK])
        self.assertIn("not applied", fs[0]["detail"]); self.assertIn("systemctl stop apport", fs[0]["action"])

    def test_apport_config_denied_still_warns(self):
        self.put("/proc/sys/kernel/core_pattern", "|/usr/share/apport/apport -p%p\n")
        self.put("/sys/kernel/kexec_crash_loaded", "0\n"); self.put("/etc/default/apport", "enabled=0\n"); self.denied("/etc/default/apport")
        self.assertEqual(self.lv(hc.check_core_dumps(self.h), "crash-dumps"), [hc.WARN, hc.OK])

    def coredump(self):
        self.put("/proc/sys/kernel/core_pattern", "|/usr/lib/systemd/systemd-coredump %P %u\n")
        self.put("/sys/kernel/kexec_crash_loaded", "0\n")

    def assert_coredump_unknown(self):
        fs = hc.check_core_dumps(self.h)
        self.assertEqual(self.lv(fs, "crash-dumps"), [hc.UNKNOWN, hc.OK])
        self.assertIn("appear to turn off", fs[0]["summary"])
        self.assertIn("D-146", fs[0]["detail"])
        self.assertIn("D-147", fs[0]["detail"])
        self.assertIn("does not reconstruct", fs[0]["detail"])
        self.assertIn("systemd-analyze cat-config systemd/coredump.conf", fs[0]["action"])
        self.assertIn("[Coredump]", fs[0]["action"])
        self.assertIn("Storage=none", fs[0]["action"])
        self.assertIn("ProcessSizeMax=0", fs[0]["action"])

    def assert_coredump_warns(self):
        fs = hc.check_core_dumps(self.h)
        self.assertEqual(self.lv(fs, "crash-dumps"), [hc.WARN, hc.OK])
        self.assertIn("/var/lib/systemd/coredump", fs[0]["summary"])
        self.assertIn("false alarm", fs[0]["detail"])
        self.assertIn("D-147", fs[0]["detail"])
        self.assertIn("systemd-analyze cat-config systemd/coredump.conf", fs[0]["detail"])
        self.assertIn("Storage=none", fs[0]["action"])
        self.assertIn("ProcessSizeMax=0", fs[0]["action"])
        self.assertIn("D-146", fs[0]["action"])
        self.assertIn("systemd-analyze cat-config systemd/coredump.conf", fs[0]["action"])

    def test_systemd_coredump_no_configuration_warns(self):
        self.coredump()
        self.assert_coredump_warns()

    def test_coredump_stock_commented_file_warns(self):
        self.coredump()
        self.put("/etc/systemd/coredump.conf", "# This file is part of systemd.\n# SPDX-License-Identifier: LGPL-2.1-or-later\n# Entries show the compile time defaults.\n[Coredump]\n#Storage=external\n#Compress=yes\n#ProcessSizeMax=2G\n")
        self.assert_coredump_warns()

    def test_storage_none_alone_still_warns(self):
        self.coredump()
        self.put("/etc/systemd/coredump.conf", "[Coredump]\nStorage=none\n")
        self.assert_coredump_warns()

    def test_process_size_zero_alone_still_warns(self):
        self.coredump()
        self.put("/etc/systemd/coredump.conf", "[Coredump]\nProcessSizeMax=0\n")
        self.assert_coredump_warns()

    def test_coredump_both_settings_main_unknown(self):
        self.coredump()
        self.put("/etc/systemd/coredump.conf", "[Coredump]\nStorage=none\nProcessSizeMax=0\n")
        self.assert_coredump_unknown()

    def coredump_dropin(self, directory, name="50-local.conf"):
        self.coredump()
        self.put(directory + "/coredump.conf.d/" + name, "[Coredump]\nStorage=none\nProcessSizeMax=0\n")
        self.assert_coredump_unknown()

    def test_coredump_etc_dropin_unknown(self):
        self.coredump_dropin("/etc/systemd")

    def test_coredump_run_dropin_unknown(self):
        self.coredump_dropin("/run/systemd")

    def test_coredump_local_lib_dropin_unknown(self):
        self.coredump_dropin("/usr/local/lib/systemd")

    def test_coredump_usr_lib_dropin_unknown(self):
        self.coredump_dropin("/usr/lib/systemd")

    def test_coredump_hidden_dropin_unknown(self):
        # R32-01: hidden sources can never justify a non-retention conclusion.
        self.coredump_dropin("/etc/systemd", ".disabled.conf")

    def test_coredump_non_conf_entry_unknown(self):
        self.coredump_dropin("/etc/systemd", "settings.backup")

    def test_coredump_other_section_unknown(self):
        self.coredump()
        self.put("/etc/systemd/coredump.conf", "[Other]\nStorage=none\nProcessSizeMax=0\n")
        self.assert_coredump_unknown()

    def test_coredump_commented_settings_unknown(self):
        self.coredump()
        self.put("/etc/systemd/coredump.conf", "#Storage=none\n;ProcessSizeMax=0\n")
        self.assert_coredump_unknown()

    def test_coredump_mixed_case_unknown(self):
        self.coredump()
        self.put("/etc/systemd/coredump.conf", "STORAGE = None\npRoCeSsSiZeMaX = 0\n")
        self.assert_coredump_unknown()

    def test_coredump_settings_split_across_files_unknown(self):
        self.coredump()
        self.put("/etc/systemd/coredump.conf", "Storage=none\n")
        self.put("/usr/lib/systemd/coredump.conf.d/50-local.conf", "ProcessSizeMax=0\n")
        self.assert_coredump_unknown()

    def test_coredump_continued_settings_unknown(self):
        self.coredump()
        self.put("/etc/systemd/coredump.conf", "Storage=\\\nnone\nProcessSizeMax=\\\n0\n")
        self.assert_coredump_unknown()

    def test_coredump_continued_keys_unknown(self):
        self.coredump()
        self.put("/etc/systemd/coredump.conf", "Stor\\\nage=none\nProcessSize\\\nMax=0\n")
        self.assert_coredump_unknown()

    def test_coredump_substrings_without_syntax_unknown(self):
        self.coredump()
        self.put("/etc/systemd/coredump.conf", "nonetheless storage?!\n10 processsizemax?!\n")
        self.assert_coredump_unknown()

    def test_coredump_substrings_must_share_lines(self):
        self.coredump()
        for conf in ("storage\nnone\nProcessSizeMax=0\n", "Storage=none\nprocesssizemax\n0\n"):
            with self.subTest(conf=conf):
                self.put("/etc/systemd/coredump.conf", conf)
                self.assert_coredump_warns()

    def test_coredump_sources_do_not_mask_each_other(self):
        self.coredump()
        self.put("/etc/systemd/coredump.conf", "Storage=external\nProcessSizeMax=1G\n")
        self.put("/usr/lib/systemd/coredump.conf.d/50-local.conf", "Storage=none\nProcessSizeMax=0\n")
        self.put("/etc/systemd/coredump.conf.d/50-local.conf", "Storage=external\nProcessSizeMax=1G\n")
        self.assert_coredump_unknown()

    def coredump_review_counterexample(self, content):
        self.coredump()
        for path in ("/etc/systemd/coredump.conf", "/etc/systemd/coredump.conf.d/50-local.conf"):
            with self.subTest(path=path):
                full = self.put(path)
                try:
                    with open(full, "wb") as f:
                        f.write(content)
                    self.assert_coredump_unknown()
                finally:
                    os.remove(full)

    def test_coredump_review_nul_never_info(self):
        self.coredump_review_counterexample(b"[Coredump]\nStorage=none\nProcessSizeMax=0\n# note\x00Storage=external\x00ProcessSizeMax=1G\n")

    def test_coredump_review_vertical_tab_never_info(self):
        self.coredump_review_counterexample(b"[Coredump]\nStorage=external\nProcessSizeMax=1G\n# note\x0bStorage=none\x0bProcessSizeMax=0\n")

    def test_coredump_review_rejected_header_never_info(self):
        self.coredump_review_counterexample(b'[Coredump]\nStorage=external\nProcessSizeMax=1G\n[Other"Section]\n[Coredump]\nStorage=none\nProcessSizeMax=0\n')

    def test_coredump_review_long_comment_never_info(self):
        self.coredump_review_counterexample(b"#" + b"x" * 1048577 + b"\n[Coredump]\nStorage=none\nProcessSizeMax=0\n")

    def test_coredump_review_lower_main_never_info(self):
        self.coredump()
        for directory in ("/run/systemd", "/usr/local/lib/systemd", "/usr/lib/systemd"):
            with self.subTest(directory=directory):
                full = self.put(directory + "/coredump.conf", "[Coredump]\nStorage=none\nProcessSizeMax=0\n")
                try:
                    self.assert_coredump_unknown()
                    self.put("/etc/systemd/coredump.conf", "[Coredump]\nStorage=external\nProcessSizeMax=1G\n")
                    self.assert_coredump_unknown()
                finally:
                    os.remove(full)

    def assert_coredump_unreadable(self):
        fs = hc.check_core_dumps(self.h)
        self.assertEqual(self.lv(fs, "crash-dumps"), [hc.UNKNOWN, hc.OK])
        self.assertIn("configuration source could not be read", fs[0]["detail"])
        self.assertIn("D-147", fs[0]["detail"])
        self.assertIn("systemd-analyze cat-config systemd/coredump.conf", fs[0]["action"])

    @unittest.skipIf(os.geteuid() == 0, "root can read permission-denied fixtures")
    def test_coredump_unreadable_main_unknown(self):
        self.coredump()
        for directory in ("/etc/systemd", "/run/systemd", "/usr/local/lib/systemd", "/usr/lib/systemd"):
            with self.subTest(directory=directory):
                self.put("/etc/systemd/coredump.conf", "Storage=external\nProcessSizeMax=1G\n")
                full = self.put(directory + "/coredump.conf")
                try:
                    self.denied(directory + "/coredump.conf")
                    self.assert_coredump_unreadable()
                finally:
                    os.chmod(full, 0o600)
                    os.remove(full)

    @unittest.skipIf(os.geteuid() == 0, "root can read permission-denied fixtures")
    def test_coredump_unreadable_directory_unknown(self):
        self.coredump()
        self.put("/etc/systemd/coredump.conf.d/50-local.conf")
        self.denied("/etc/systemd/coredump.conf.d")
        self.assert_coredump_unreadable()

    @unittest.skipIf(os.geteuid() == 0, "root can read permission-denied fixtures")
    def test_coredump_unreadable_dropin_unknown(self):
        self.coredump()
        self.put("/usr/lib/systemd/coredump.conf.d/50-local.conf")
        self.denied("/usr/lib/systemd/coredump.conf.d/50-local.conf")
        self.assert_coredump_unreadable()

    def test_coredump_directory_entry_unknown(self):
        self.coredump()
        os.makedirs(self.h.p("/etc/systemd/coredump.conf.d/.directory"))
        self.assert_coredump_unreadable()

    def test_coredump_dangling_dropin_unknown(self):
        self.coredump()
        directory = self.h.p("/etc/systemd/coredump.conf.d")
        os.makedirs(directory)
        os.symlink(os.path.join(directory, "missing.conf"), os.path.join(directory, "50-dangling.conf"))
        fs = hc.check_core_dumps(self.h)
        self.assertEqual(self.lv(fs, "crash-dumps"), [hc.UNKNOWN, hc.OK])
        self.assertIn("a configuration source could not be read", fs[0]["summary"])

    def test_coredump_main_is_directory_unknown(self):
        self.coredump()
        os.makedirs(self.h.p("/etc/systemd/coredump.conf"))
        self.assert_coredump_unreadable()

    def test_coredump_dropin_directory_is_file_unknown(self):
        self.coredump()
        self.put("/etc/systemd/coredump.conf.d")
        self.assert_coredump_unreadable()

    def test_systemd_coredump_exact_handler_paths(self):
        self.coredump()
        for conf, expected in (("", hc.WARN), ("Storage=none\nProcessSizeMax=0\n", hc.UNKNOWN)):
            self.put("/etc/systemd/coredump.conf", conf)
            for handler in ("/usr/lib/systemd/systemd-coredump", "/lib/systemd/systemd-coredump",
                            "/usr/local/bin/systemd-coredump-with-copy", "/usr/local/bin/systemd-coredump"):
                with self.subTest(handler=handler, conf=conf):
                    self.put("/proc/sys/kernel/core_pattern", "|%s %%P %%u\n" % handler)
                    level = expected if handler.startswith(("/usr/lib/systemd/", "/lib/systemd/")) else hc.WARN
                    self.assertEqual(self.lv(hc.check_core_dumps(self.h), "crash-dumps"), [level, hc.OK])

    def test_discarding_handler_exact_paths(self):
        self.put("/sys/kernel/kexec_crash_loaded", "0\n")
        for handler, level in (("/bin/false", hc.INFO), ("/usr/bin/false", hc.INFO),
                               ("/bin/true", hc.INFO), ("/usr/bin/true", hc.INFO),
                               ("/usr/local/bin/false-logger", hc.WARN), ("/bin/cat", hc.WARN),
                               ("/usr/local/bin/false", hc.WARN), ("/usr/local/bin/true", hc.WARN),
                               ("false", hc.WARN), ("true", hc.WARN)):
            with self.subTest(handler=handler):
                self.put("/proc/sys/kernel/core_pattern", "|%s\n" % handler)
                self.assertEqual(self.lv(hc.check_core_dumps(self.h), "crash-dumps"), [level, hc.OK])

    def test_core_file_pattern_warns(self):
        self.put("/proc/sys/kernel/core_pattern", "core\n"); self.put("/sys/kernel/kexec_crash_loaded", "0\n")
        self.assertEqual(self.lv(hc.check_core_dumps(self.h), "crash-dumps"), [hc.WARN, hc.OK])

    def test_core_pattern_pipe_requires_first_character(self):
        self.put("/sys/kernel/kexec_crash_loaded", "0\n")
        for pattern, level in ((" |/bin/false", hc.WARN), ("\t|/bin/false", hc.WARN),
                               ("|/bin/false", hc.INFO), ("| /bin/false", hc.INFO),
                               ("|/bin/false\n", hc.INFO), ("|/bin/false\n\n", hc.INFO),
                               (" ", hc.WARN), ("\t", hc.WARN), ("\n", hc.UNKNOWN)):
            with self.subTest(pattern=pattern):
                self.put("/proc/sys/kernel/core_pattern", pattern)
                fs = hc.check_core_dumps(self.h)
                self.assertEqual(self.lv(fs, "crash-dumps"), [level, hc.OK])
                if level == hc.WARN:
                    self.assertIn("written as files", fs[0]["summary"])
                    self.assertIn(repr(pattern), fs[0]["summary"])

    def test_discarding_handler_info(self):
        self.put("/proc/sys/kernel/core_pattern", "|/bin/false\n"); self.put("/sys/kernel/kexec_crash_loaded", "0\n")
        self.assertEqual(self.lv(hc.check_core_dumps(self.h), "crash-dumps"), [hc.INFO, hc.OK])

    def test_kdump_warns(self):
        self.put("/proc/sys/kernel/core_pattern", "core\n")
        self.put("/sys/kernel/kexec_crash_loaded", "1\n")
        self.assertIn(hc.WARN, self.lv(hc.check_core_dumps(self.h), "crash-dumps"))

    def test_kexec_missing_unknown(self):
        self.put("/proc/sys/kernel/core_pattern", "core\n")
        self.assertIn(hc.UNKNOWN, self.lv(hc.check_core_dumps(self.h), "crash-dumps"))

    def test_pattern_missing_unknown(self):
        self.put("/sys/kernel/kexec_crash_loaded", "0\n")
        self.assertIn(hc.UNKNOWN, self.lv(hc.check_core_dumps(self.h), "crash-dumps"))

    def test_ptrace(self):
        self.put("/proc/sys/kernel/yama/ptrace_scope", "0\n")
        fs = hc.check_ptrace(self.h)
        self.assertEqual(self.lv(fs, "memory-inspection"), [hc.WARN])
        self.assertIn("non-dumpable", fs[0]["detail"])
        self.put("/proc/sys/kernel/yama/ptrace_scope", "1\n")
        self.assertEqual(self.lv(hc.check_ptrace(self.h), "memory-inspection"), [hc.OK])

    def test_malformed_values_unknown(self):
        self.put("/proc/sys/kernel/core_pattern", "\n"); self.put("/sys/kernel/kexec_crash_loaded", "\n")
        self.assertEqual(self.lv(hc.check_core_dumps(self.h), "crash-dumps"), [hc.UNKNOWN, hc.UNKNOWN])
        for v in ("", "yes\n"):
            self.put("/proc/sys/kernel/yama/ptrace_scope", v)
            self.assertEqual(self.lv(hc.check_ptrace(self.h), "memory-inspection"), [hc.UNKNOWN], repr(v))

    def test_ptrace_missing_unknown(self):
        self.assertEqual(self.lv(hc.check_ptrace(self.h), "memory-inspection"), [hc.UNKNOWN])


class TestDataDirectory(FakeHost):
    def mounts(self, *rows):
        # the first row is the root mount (ID 1); the others are mounted on it unless given a parent
        lines = []
        for i, r in enumerate(rows):
            m, t = r[0], r[1]
            parent = r[2] if len(r) > 2 else (0 if i == 0 else 1)
            mid = r[3] if len(r) > 3 else i + 1
            dev = r[4] if len(r) > 4 else "8:%d" % (i + 1)
            if len(r) <= 4:
                self.blockdev(dev, "sdz%d" % (i + 1))   # an ordinary local disk under each mount
            lines.append("%d %d %s / %s rw - %s src rw\n" % (mid, parent, dev, m, t))
        self.put("/proc/self/mountinfo", "".join(lines))

    def test_zero_padded_mount_device_number(self):
        self.blockdev("43:0", "nbd0")
        self.mounts(("/", "ext4", 0, 1, "0043:000"))
        self.assertEqual(hc.mount_of(self.h, self.home)[2], "43:0")
        self.assertEqual(self.lv(hc.check_data_dir(self.h, self.home), "data-directory")[0], hc.WARN)

    def test_zero_padded_network_device_numbers(self):
        self.blockdev("43:0", "nbd0")
        self.assertEqual(hc.network_block(self.h, "0043:000"), "network")
        self.blockdev("253:1", "dm-1", dm=True, slaves=["nbd0"])
        self.put("/sys/class/block/nbd0/dev", "0043:000\n")
        self.assertEqual(hc.network_block(self.h, "253:1"), "network")

    def test_empty_mount_source_accepted(self):
        # F-02: an empty source field is valid; the row is not malformed
        d = tempfile.mkdtemp(prefix="hcdata")
        try:
            self.blockdev("8:1", "sda1")
            self.put("/proc/self/mountinfo", "1 0 8:1 / / rw - ext4  rw,relatime\n")
            fs = hc.check_data_dir(self.h, d)
            self.assertEqual(self.lv(fs, "data-directory")[0], hc.INFO)
            self.assertIn("virtual machine", fs[0]["detail"])
            self.assertIn("not examined", fs[0]["detail"])
            self.put("/proc/self/mountinfo", "1 0 0:37 / / rw - tmpfs  rw,inode64\n")
            f = hc.check_data_dir(self.h, d)[0]
            self.assertEqual(f["level"], hc.UNKNOWN); self.assertNotIn("expected form", f["summary"])
        finally:
            shutil.rmtree(d)

    def test_network_block_devices_warn(self):
        # F-03: a local file system over a network block device is not a local disk
        d = tempfile.mkdtemp(prefix="hcdata")
        try:
            self.blockdev("43:0", "nbd0")
            self.mounts(("/", "ext4", 0, 1, "43:0"))
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.WARN)
            self.blockdev("252:0", "rbd0"); self.mounts(("/", "xfs", 0, 1, "252:0"))
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.WARN)
            self.blockdev("253:5", "dm-5", dm=True, slaves=["nbd0"]); self.put("/sys/class/block/nbd0/dev", "43:0")
            self.mounts(("/", "ext4", 0, 1, "253:5"))   # LVM or dm-crypt over NBD is still the network
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.WARN)
            self.blockdev("259:0", "nvme1n1"); self.put("/sys/dev/block/259:0/device/transport", "tcp\n")
            self.mounts(("/", "ext4", 0, 1, "259:0"))   # NVMe over TCP
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.WARN)
        finally:
            shutil.rmtree(d)

    def sysfs_disk(self, path, key, name, parent_key=None, partition=False):
        """A sysfs device directory at `path` (under the fake root), linked from /sys/dev/block/<key>."""
        real = os.path.join(self.root, path.lstrip("/"))
        os.makedirs(real, exist_ok=True)
        wr(os.path.join(real, "dev"), key + "\n")
        wr(os.path.join(real, "uevent"), "DEVNAME=%s\n" % name)
        if partition:
            wr(os.path.join(real, "partition"), "1\n")
        os.makedirs(os.path.join(self.root, "sys/dev/block"), exist_ok=True)
        os.symlink(real, os.path.join(self.root, "sys/dev/block", key))
        return real

    def test_nvme_partition_follows_its_disk(self):
        # R27-02, F-06: a partition is judged by its disk, and an NVMe disk by its controller's transport
        d = tempfile.mkdtemp(prefix="hcdata")
        try:
            disk = self.sysfs_disk("/sys/devices/pci0000:00/nvme/nvme1/nvme1n1", "259:4", "nvme1n1")
            self.sysfs_disk("/sys/devices/pci0000:00/nvme/nvme1/nvme1n1/nvme1n1p1", "259:5", "nvme1n1p1", partition=True)
            os.makedirs(os.path.join(disk, "device")); wr(os.path.join(disk, "device", "transport"), "tcp\n")
            self.mounts(("/", "ext4", 0, 1, "259:5"))
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.WARN)
            wr(os.path.join(disk, "device", "transport"), "pcie\n")
            f = hc.check_data_dir(self.h, d)[0]
            self.assertEqual(f["level"], hc.INFO)
            self.assertIn("virtual machine", f["detail"])
            self.assertIn("not examined", f["detail"])
            wr(os.path.join(disk, "device", "transport"), "loop\n")   # an unrecognized transport
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.UNKNOWN)
            os.remove(os.path.join(disk, "device", "transport"))   # transport not established
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.UNKNOWN)
        finally:
            shutil.rmtree(d)

    def test_fabric_and_san_paths_warn(self):
        d = tempfile.mkdtemp(prefix="hcdata")
        try:
            self.sysfs_disk("/sys/devices/virtual/nvme-fabrics/ctl/nvme2/nvme2n1", "259:8", "nvme2n1")
            self.mounts(("/", "ext4", 0, 1, "259:8"))
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.WARN)
            self.sysfs_disk("/sys/devices/pci0000:00/host5/rport-5:0-0/target5:0:0/5:0:0:0/block/sdc", "8:32", "sdc")
            self.mounts(("/", "xfs", 0, 1, "8:32"))     # a Fibre Channel SAN disk
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.WARN)
        finally:
            shutil.rmtree(d)

    def test_loop_device_follows_its_backing_file(self):
        # R27-02: a loop device is judged by the storage of its backing file
        d = tempfile.mkdtemp(prefix="hcdata"); store = tempfile.mkdtemp(prefix="hcstore")
        try:
            img = os.path.join(store, "disk.img"); wr(img, "")
            self.blockdev("7:0", "loop0"); self.put("/sys/dev/block/7:0/loop/backing_file", img + "\n")
            rs = os.path.realpath(store)
            self.mounts(("/", "ext4", 0, 1, "7:0"), (rs, "nfs4", 1, 2, "0:50"))
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.WARN)
            self.blockdev("8:48", "sdd")
            self.mounts(("/", "ext4", 0, 1, "7:0"), (rs, "ext4", 1, 2, "8:48"))
            f = hc.check_data_dir(self.h, d)[0]
            self.assertEqual(f["level"], hc.INFO)
            self.assertIn("virtual machine", f["detail"])
            self.assertIn("not examined", f["detail"])
            self.blockdev("43:1", "nbd1")
            self.mounts(("/", "ext4", 0, 1, "7:0"), (rs, "ext4", 1, 2, "43:1"))   # backing file on a local file system over NBD
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.WARN)
            self.mounts(("/", "ext4", 0, 1, "7:0"), (rs, "tmpfs", 1, 2, "0:51"))  # on a type it does not classify
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.UNKNOWN)
            self.mounts(("/", "ext4", 0, 1, "7:0"), (rs, "ext4", 1, 2, "8:48"))
            self.put("/sys/dev/block/7:0/loop/backing_file", img + " (deleted)\n")
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.UNKNOWN)
        finally:
            shutil.rmtree(d); shutil.rmtree(store)

    def test_local_disks_and_unknown_kinds(self):
        d = tempfile.mkdtemp(prefix="hcdata")
        try:
            for key, name in (("252:16", "vdb"), ("202:0", "xvda"), ("179:0", "mmcblk0")):
                self.blockdev(key, name); self.mounts(("/", "ext4", 0, 1, key))
                f = hc.check_data_dir(self.h, d)[0]
                self.assertEqual(f["level"], hc.INFO, name)
                self.assertIn("virtual machine", f["detail"])
                self.assertIn("not examined", f["detail"])
            self.blockdev("8:64", "sde"); self.blockdev("253:9", "dm-9", dm=True, slaves=["sde"]); self.put("/sys/class/block/sde/dev", "8:64")
            self.mounts(("/", "ext4", 0, 1, "253:9"))   # device mapper over a local disk
            f = hc.check_data_dir(self.h, d)[0]
            self.assertEqual(f["level"], hc.INFO)
            self.assertIn("virtual machine", f["detail"])
            self.assertIn("not examined", f["detail"])
            self.blockdev("240:0", "weird0"); self.mounts(("/", "ext4", 0, 1, "240:0"))   # no recognized local form
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.UNKNOWN)
            self.blockdev("9:0", "md0", slaves=["sde", "weird0"]); self.put("/sys/class/block/weird0/dev", "240:0")
            self.mounts(("/", "ext4", 0, 1, "9:0"))     # one slave unestablished: not local
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.UNKNOWN)
        finally:
            shutil.rmtree(d)

    def test_virtual_disks_report_interface_only(self):
        for key, name, path in (
                ("252:16", "vdb", "/sys/devices/pci0000:00/virtio1/block/vdb"),
                ("8:112", "sdh", "/sys/devices/pci0000:00/0000:00:05.0/virtio3/host9/target9:0:0/9:0:0:0/block/sdh")):
            with self.subTest(name=name):
                self.blockdev(key, name, path=path)
                self.mounts(("/", "ext4", 0, 1, key))
                fs = hc.check_data_dir(self.h, self.home)
                self.assertEqual(fs[0]["level"], hc.INFO)
                self.assertNotIn(hc.OK, self.lv(fs, "data-directory"))
                self.assertIn("presented as a local disk", fs[0]["summary"])
                self.assertIn("virtual machine", fs[0]["detail"])
                self.assertIn("not examined", fs[0]["detail"])
                self.assertEqual(fs[0]["action"], "")

    def test_outer_sysfs_transport_markers_ignored(self):
        # R29-03: identical device topology must mean the same thing under either outer path.
        original = self.root
        try:
            for outer in ("clean", "iscsi/session1/rport-1/nvme-fabrics/ata1/usb1/virtio1/vbd-1/xen1/mmc1"):
                with self.subTest(outer=outer):
                    self.root = os.path.join(self.base, outer, "root")
                    self.h.root = self.root
                    self.blockdev("8:0", "sda")  # local SATA topology
                    self.blockdev("8:16", "sdb", path="/sys/devices/somebus/block/sdb")
                    self.blockdev("8:32", "sdc", path="/sys/devices/session2/block/sdc")
                    self.assertEqual(hc.network_block(self.h, "8:0"), "local")
                    self.assertEqual(hc.network_block(self.h, "8:16"), hc.UNKNOWN)
                    self.assertEqual(hc.network_block(self.h, "8:32"), "network")
        finally:
            self.root = self.h.root = original

    def test_scsi_disk_needs_a_local_interface(self):
        # R28-02: a SCSI name is not a transport; SATA, USB and virtio-scsi are local, SRP and the unrecognized are not
        d = tempfile.mkdtemp(prefix="hcdata")
        try:
            self.blockdev("8:80", "sdf", path="/sys/devices/pci0000:00/0000:00:03.0/mlx5_0/host7/port-7:1/target7:0:0/7:0:0:1/block/sdf")
            self.mounts(("/", "ext4", 0, 1, "8:80"))   # SRP over InfiniBand
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.UNKNOWN)
            self.blockdev("8:96", "sdg", path="/sys/devices/pci0000:00/0000:00:14.0/usb2/2-1/2-1:1.0/host8/target8:0:0/8:0:0:0/block/sdg")
            self.mounts(("/", "ext4", 0, 1, "8:96"))   # SATA through a USB bridge
            f = hc.check_data_dir(self.h, d)[0]
            self.assertEqual(f["level"], hc.INFO)
            self.assertIn("virtual machine", f["detail"])
            self.assertIn("not examined", f["detail"])
            self.blockdev("8:112", "sdh", path="/sys/devices/pci0000:00/0000:00:05.0/virtio3/host9/target9:0:0/9:0:0:0/block/sdh")
            self.mounts(("/", "ext4", 0, 1, "8:112"))  # virtio-scsi
            f = hc.check_data_dir(self.h, d)[0]
            self.assertEqual(f["level"], hc.INFO)
            self.assertIn("virtual machine", f["detail"])
            self.assertIn("not examined", f["detail"])
            self.blockdev("8:128", "sdi", path="/sys/devices/platform/somebus/host10/target10:0:0/10:0:0:0/block/sdi")
            self.mounts(("/", "ext4", 0, 1, "8:128"))  # a SCSI disk on an interface it does not recognize
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.UNKNOWN)
            self.blockdev("8:144", "sdj"); self.blockdev("8:160", "sdk"); self.blockdev("9:1", "md1", slaves=["sdj", "sdk"])
            self.mounts(("/", "ext4", 0, 1, "9:1"))    # an MD array over two SATA disks
            f = hc.check_data_dir(self.h, d)[0]
            self.assertEqual(f["level"], hc.INFO)
            self.assertIn("virtual machine", f["detail"])
            self.assertIn("not examined", f["detail"])
        finally:
            shutil.rmtree(d)

    def test_iscsi_disk_warns(self):
        d = tempfile.mkdtemp(prefix="hcdata")
        try:
            real = os.path.join(self.root, "sys/devices/platform/host3/session1/target3:0:0/3:0:0:0/block/sdb")
            os.makedirs(real); wr(os.path.join(real, "uevent"), "MAJOR=8\nMINOR=16\nDEVNAME=sdb\n")
            os.makedirs(os.path.join(self.root, "sys/dev/block"), exist_ok=True)
            os.symlink(real, os.path.join(self.root, "sys/dev/block/8:16"))
            self.mounts(("/", "ext4", 0, 1, "8:16"))
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.WARN)
        finally:
            shutil.rmtree(d)

    def test_unresolved_or_denied_device_unknown(self):
        d = tempfile.mkdtemp(prefix="hcdata")
        try:
            self.mounts(("/", "btrfs", 0, 1, "0:42"))   # an anonymous device number: no sysfs entry
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.UNKNOWN)
            self.blockdev("259:1", "nvme0n1"); self.put("/sys/dev/block/259:1/device/transport", "pcie\n")
            self.mounts(("/", "ext4", 0, 1, "259:1"))
            f = hc.check_data_dir(self.h, d)[0]
            self.assertEqual(f["level"], hc.INFO)
            self.assertIn("virtual machine", f["detail"])
            self.assertIn("not examined", f["detail"])
            self.denied("/sys/dev/block/259:1/device/transport")
            if os.geteuid() != 0:
                self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.UNKNOWN)
        finally:
            shutil.rmtree(d)

    def test_stacked_mount_visible_one(self):
        # R18-02: NFS stacked over a local mount at the same point hides it
        d = tempfile.mkdtemp(prefix="hcdata")
        try:
            r = os.path.realpath(d)
            self.mounts(("/", "ext4"), (r, "ext4", 1, 100), (r, "nfs4", 100, 101))
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.WARN)
            self.mounts(("/", "ext4"), (r, "nfs4", 1, 101), (r, "ext4", 101, 100))  # order in the table does not matter
            f = hc.check_data_dir(self.h, d)[0]
            self.assertEqual(f["level"], hc.INFO)
            self.assertIn("virtual machine", f["detail"])
            self.assertIn("not examined", f["detail"])
        finally:
            shutil.rmtree(d)

    def test_ancestor_overmount_hides_descendant(self):
        base = tempfile.mkdtemp(prefix="hcdata"); d = os.path.join(base, "upms"); os.makedirs(d)
        try:
            rb = os.path.realpath(base)
            self.mounts(("/", "ext4"), (os.path.join(rb, "upms"), "ext4", 1, 100), (rb, "nfs4", 1, 101))
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.WARN)
        finally:
            shutil.rmtree(base)

    def test_ambiguous_or_malformed_table_unknown(self):
        d = tempfile.mkdtemp(prefix="hcdata")
        try:
            r = os.path.realpath(d)
            self.mounts(("/", "ext4"), (r, "ext4", 1, 100), (r, "nfs4", 1, 101))  # two mounts on one parent at one point
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.UNKNOWN)
            self.put("/proc/self/mountinfo", "x y z\n1 0 0:1 / / rw - ext4 src rw\nbad - line\n")
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.UNKNOWN)
        finally:
            shutil.rmtree(d)

    def test_ambiguous_stack_unknown(self):
        d = tempfile.mkdtemp(prefix="hcdata")
        try:
            r = os.path.realpath(d)
            self.mounts(("/", "ext4"), (r, "ext4", 1, 100), (r, "nfs4", 100, 101), (r, "ext4", 100, 102))
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.UNKNOWN)
        finally:
            shutil.rmtree(d)

    def test_inaccessible_link_unknown(self):
        # R18-02: a path that cannot be fully resolved never falls back to a local ancestor
        if os.geteuid() == 0:
            self.skipTest("root can read anything")
        base = tempfile.mkdtemp(prefix="hcdata"); locked = os.path.join(base, "locked"); os.makedirs(locked)
        os.symlink("/nonexistent-network-share", os.path.join(locked, "data"))
        os.chmod(locked, 0)
        try:
            self.mounts(("/", "ext4"))
            fs = hc.check_data_dir(self.h, os.path.join(locked, "data"))
            self.assertEqual(self.lv(fs, "data-directory"), [hc.UNKNOWN, hc.UNKNOWN])
        finally:
            os.chmod(locked, 0o700); shutil.rmtree(base)

    def test_unreadable_marker_location_unknown(self):
        d = os.path.join(self.home, "work", "upms"); os.makedirs(d)
        self.mounts(("/", "ext4"))
        real = self.h.entry
        def entry(path, rooted=True):
            return hc.UNREADABLE if path.endswith(".stfolder") and "work" in path else real(path, rooted)
        with mock.patch.object(self.h, "entry", side_effect=entry):
            fs = hc.check_data_dir(self.h, d)
        self.assertIn(hc.UNKNOWN, self.lv(fs, "data-directory"))
        self.assertFalse(any(f["level"] == hc.INFO and "recognized" in f["summary"] for f in fs))

    def test_local_info(self):
        d = tempfile.mkdtemp(prefix="hcdata")
        try:
            self.mounts(("/", "ext4"))
            f = hc.check_data_dir(self.h, d)[0]
            self.assertEqual(f["level"], hc.INFO)
            self.assertIn("virtual machine", f["detail"])
            self.assertIn("not examined", f["detail"])
        finally:
            shutil.rmtree(d)

    def test_network_warns(self):
        d = tempfile.mkdtemp(prefix="hcdata")
        try:
            self.mounts(("/", "ext4"), (os.path.realpath(d), "nfs4"))
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.WARN)
        finally:
            shutil.rmtree(d)

    def test_escaped_mountpoint(self):
        base = tempfile.mkdtemp(prefix="hc data")
        try:
            self.mounts(("/", "ext4"), (os.path.realpath(base).replace(" ", "\\040"), "cifs"))
            self.assertEqual(self.lv(hc.check_data_dir(self.h, base), "data-directory")[0], hc.WARN)
        finally:
            shutil.rmtree(base)

    def test_non_ascii_mount_escape_kept_literal(self):
        self.assertEqual(hc.decode_mountinfo(r"/space\040here"), "/space here")
        self.assertEqual(hc.decode_mountinfo(r"/x\089y"), r"/x\089y")   # not octal: kept, not a crash
        for escape in (r"\٠٤٠", r"\0٤0", r"\²40"):
            with self.subTest(escape=escape):
                # Only ASCII numeric escapes are decoded; other text names a literal path.
                d = os.path.join(self.home, "literal" + escape)
                os.mkdir(d)
                self.assertEqual(hc.decode_mountinfo(d), d)
                self.mounts(("/", "ext4"), (d, "cifs"))
                self.assertEqual(hc.mount_of(self.h, d)[:2], (d, "cifs"))
                self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.WARN)

    def test_fuse_types_warn(self):
        for t in ("fuse", "fuseblk", "fuse.sshfs", "fuse.gocryptfs"):
            d = tempfile.mkdtemp(prefix="hcdata")
            try:
                self.mounts(("/", "ext4"), (os.path.realpath(d), t))
                self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.WARN, t)
            finally:
                shutil.rmtree(d)

    def test_unrecognized_fs_unknown(self):
        d = tempfile.mkdtemp(prefix="hcdata")
        try:
            self.mounts(("/", "weirdfs"))
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.UNKNOWN)
        finally:
            shutil.rmtree(d)

    def test_sync_folder_warns_and_negative_is_info(self):
        d = os.path.join(self.home, "MEGA", "upms"); os.makedirs(d)
        self.mounts(("/", "ext4"))
        fs = hc.check_data_dir(self.h, d)
        self.assertTrue(any(f["level"] == hc.WARN and "MEGA" in f["summary"] for f in fs))
        e = os.path.join(self.home, "plain", "upms"); os.makedirs(e)
        fs = hc.check_data_dir(self.h, e)
        self.assertTrue(any(f["level"] == hc.INFO and "not excluded" in f["detail"] for f in fs))

    def test_outer_sync_folder_not_consulted(self):
        # R28-05: a sync folder above the fixtures' base (the reviewer's own) is outside the search
        self.assertTrue(os.path.realpath(self.home).startswith(self.base))
        d = os.path.join(self.home, "plain", "upms"); os.makedirs(d)
        self.mounts(("/", "ext4"))
        fs = hc.check_data_dir(self.h, d)   # the mutant runner sets TMPDIR inside a folder named Dropbox
        self.assertTrue(any(f["level"] == hc.INFO and "recognized" in f["summary"] for f in fs))

    def test_sync_marker_warns(self):
        d = os.path.join(self.home, "work", "upms"); os.makedirs(d)
        wr(os.path.join(self.home, "work", ".stfolder"), "")
        self.mounts(("/", "ext4"))
        self.assertTrue(any(f["level"] == hc.WARN and "Syncthing" in f["summary"] for f in hc.check_data_dir(self.h, d)))

    def test_no_data_dir_unknown(self):
        self.assertEqual(self.lv(hc.check_data_dir(self.h, None), "data-directory"), [hc.UNKNOWN])


class TestDisk(FakeHost):
    def test_encrypted_is_info(self):
        d = tempfile.mkdtemp(prefix="hcdata", dir=self.root)
        st = os.stat(d); key = "%d:%d" % (os.major(st.st_dev), os.minor(st.st_dev))
        self.blockdev(key, crypt=True)
        self.h2 = hc.Host("/", home=self.home, system="Linux", env={})
        # the data directory is resolved against the real path, its device in the fake sysfs
        with mock.patch.object(hc, "key_of_path", return_value=key):
            fs = hc.check_disk(self.h, d)
        self.assertEqual(self.lv(fs, "disk-encryption"), [hc.INFO])
        self.assertIn("cipher_null", fs[0]["detail"])
        self.assertIn("administrator", fs[0]["detail"])

    def test_unencrypted_is_info(self):
        self.blockdev("8:2", "sda2")
        with mock.patch.object(hc, "key_of_path", return_value="8:2"):
            fs = hc.check_disk(self.h, "/x")
        self.assertEqual(self.lv(fs, "disk-encryption"), [hc.INFO])
        self.assertIn("not encrypted", fs[0]["summary"])

    def test_unknown_device(self):
        with mock.patch.object(hc, "key_of_path", return_value=None):
            self.assertEqual(self.lv(hc.check_disk(self.h, "/x"), "disk-encryption"), [hc.UNKNOWN])


class TestClients(FakeHost):
    def test_unknown_home_dependent_searches_unknown(self):
        h = hc.Host(self.root, home=None, system="Linux", env={})
        self.assertIsNone(h.home)
        for check, fs in (("external-clients", hc.check_client_records(h, [])),
                          ("external-backups", hc.check_external_backups(h))):
            with self.subTest(check=check):
                self.assertEqual(self.lv(fs, check), [hc.UNKNOWN])
                self.assertIn("home directory is not known", fs[0]["summary"])
                self.assertIn("HOME is not set", fs[0]["summary"])
                self.assertIn("Run the check with HOME set", fs[0]["action"])

    def test_unknown_home_keeps_independent_searches(self):
        codex = os.path.join(self.home, "relocated")
        extra = os.path.join(self.home, "extra")
        os.makedirs(os.path.join(codex, "sessions")); os.makedirs(extra)
        self.put("/etc/timeshift/timeshift.json", "{}")
        h = hc.Host(self.root, home=None, system="Linux", env={"CODEX_HOME": codex})
        fs = hc.check_client_records(h, [extra])
        self.assertEqual(self.lv(fs, "external-clients"), [hc.UNKNOWN, hc.WARN, hc.WARN])
        for path in (codex, extra):
            self.assertTrue(any(f["level"] == hc.WARN and path in f["summary"] for f in fs))
        fs = hc.check_external_backups(h)
        self.assertEqual(self.lv(fs, "external-backups"), [hc.UNKNOWN, hc.INFO])
        self.assertIn("Timeshift", fs[1]["summary"])

    def test_codex_records_warn(self):
        os.makedirs(os.path.join(self.home, ".codex", "sessions"))
        self.assertEqual(self.lv(hc.check_client_records(self.h, []), "external-clients"), [hc.WARN])

    def test_extra_path(self):
        p = os.path.join(self.home, "elsewhere"); os.makedirs(p)
        fs = hc.check_client_records(self.h, [p])
        self.assertTrue(any(f["level"] == hc.WARN and p in f["summary"] for f in fs))

    def test_unreadable_unknown(self):
        if os.geteuid() == 0:
            self.skipTest("root can read anything")
        os.makedirs(os.path.join(self.home, ".codex", "sessions"))
        os.chmod(os.path.join(self.home, ".codex"), 0)
        self.assertIn(hc.UNKNOWN, self.lv(hc.check_client_records(self.h, []), "external-clients"))

    def test_relocated_and_antigravity_records_warn(self):
        # F-05: CODEX_HOME and CLAUDE_CONFIG_DIR move the record roots; Antigravity keeps transcripts too
        codex = tempfile.mkdtemp(prefix="hccodex"); claude = tempfile.mkdtemp(prefix="hcclaude")
        try:
            os.makedirs(os.path.join(codex, "sessions")); os.makedirs(os.path.join(claude, "projects"))
            os.makedirs(os.path.join(self.home, ".gemini", "antigravity-cli", "brain"))
            h = hc.Host(self.root, home=self.home, system="Linux", devnodes=self.nodes, env={"CODEX_HOME": codex, "CLAUDE_CONFIG_DIR": claude})
            fs = hc.check_client_records(h, [])
            found = [f["summary"] for f in fs if f["level"] == hc.WARN]
            self.assertTrue(any(codex in x for x in found)); self.assertTrue(any(claude in x for x in found))
            self.assertTrue(any("Antigravity" in x for x in found))
        finally:
            shutil.rmtree(codex); shutil.rmtree(claude)

    def test_none_info_lists_locations(self):
        extra = os.path.join(self.home, "no-such-records")
        fs = hc.check_client_records(hc.Host(self.root, home=self.home, system="Linux", env={}), [extra])
        self.assertEqual(self.lv(fs, "external-clients"), [hc.INFO])
        self.assertIn(extra, fs[0]["summary"]); self.assertIn(os.path.join(self.home, ".codex/sessions"), fs[0]["summary"])


class TestAdminsAndBackups(FakeHost):
    def accounts(self, extra_pw="", group="sudo:x:27:alice\n"):
        self.put("/etc/passwd", "root:x:0:0:root:/root:/bin/bash\nme:x:%d:1000::/home/me:/bin/sh\n%s" % (os.getuid(), extra_pw))
        self.put("/etc/group", group)

    def test_admins_named_and_primary(self):
        self.accounts("bob:x:1001:27::/home/bob:/bin/sh\n")
        fs = hc.check_admins(self.h)
        self.assertEqual(self.lv(fs, "administrators"), [hc.INFO])
        self.assertIn("alice", fs[0]["summary"]); self.assertIn("bob", fs[0]["summary"])  # bob only by primary group

    def test_admins_self_excluded(self):
        self.accounts(group="sudo:x:27:me\n")
        self.assertIn("No other account", hc.check_admins(self.h)[0]["summary"])

    def test_admins_zero_padded_primary_gid(self):
        with mock.patch.object(hc.os, "getuid", return_value=1000):
            for group in ("sudo", "wheel", "admin"):
                with self.subTest(group=group):
                    self.accounts("bob:x:424242:027::/home/bob:/bin/sh\n", group=group + ":x:27:\n")
                    fs = hc.check_admins(self.h)
                    self.assertEqual(self.lv(fs, "administrators"), [hc.INFO])
                    self.assertEqual(fs[0]["summary"], "Other accounts in the sudo, wheel or admin group: bob")

    def test_admins_zero_padded_group_gid(self):
        with mock.patch.object(hc.os, "getuid", return_value=1000):
            for group in ("sudo", "wheel", "admin"):
                with self.subTest(group=group):
                    self.accounts("bob:x:424242:27::/home/bob:/bin/sh\n", group=group + ":x:027:\n")
                    fs = hc.check_admins(self.h)
                    self.assertEqual(self.lv(fs, "administrators"), [hc.INFO])
                    self.assertEqual(fs[0]["summary"], "Other accounts in the sudo, wheel or admin group: bob")

    def test_admins_zero_padded_uid_self_excluded(self):
        with mock.patch.object(hc.os, "getuid", return_value=1000):
            for members in ("", "me"):
                with self.subTest(members=members):
                    self.put("/etc/passwd", "root:x:0:0:root:/root:/bin/sh\nme:x:001000:027::/home/me:/bin/sh\n")
                    self.put("/etc/group", "sudo:x:27:%s\n" % members)
                    fs = hc.check_admins(self.h)
                    self.assertEqual(self.lv(fs, "administrators"), [hc.INFO])
                    self.assertEqual(fs[0]["summary"], "No other account is in the sudo, wheel or admin group")

    def test_admins_unreadable_unknown(self):
        self.assertEqual(self.lv(hc.check_admins(self.h), "administrators"), [hc.UNKNOWN])
        self.accounts(); self.put("/etc/group", "malformed\n")
        self.assertEqual(self.lv(hc.check_admins(self.h), "administrators"), [hc.UNKNOWN])

    def test_backups(self):
        fs = hc.check_external_backups(self.h)
        self.assertEqual(self.lv(fs, "external-backups"), [hc.INFO]); self.assertIn("not excluded", fs[0]["detail"])
        self.put("/etc/timeshift/timeshift.json", "{}")
        fs = hc.check_external_backups(self.h)
        self.assertIn("Timeshift", fs[0]["summary"]); self.assertIn("not excluded", fs[0]["detail"])  # R18-07

    def test_backup_location_unreadable_unknown(self):
        real = self.h.entry
        with mock.patch.object(self.h, "entry", side_effect=lambda p, rooted=True: hc.UNREADABLE if "restic" in p else real(p, rooted)):
            fs = hc.check_external_backups(self.h)
        self.assertEqual(self.lv(fs, "external-backups"), [hc.UNKNOWN])


class SupervisorTimeGuard:
    def setUp(self):
        def blocked(signum, frame):
            raise AssertionError("blocked: the report path waited past 10 s")

        previous = signal.signal(signal.SIGALRM, blocked)

        def restore():
            signal.setitimer(signal.ITIMER_REAL, 0)
            signal.signal(signal.SIGALRM, previous)

        self.addCleanup(restore)
        # The timer interrupts waits on this test's report thread; forked children
        # do not inherit interval timers, so their signal fixtures are unaffected.
        signal.setitimer(signal.ITIMER_REAL, 10)   # the whole suite takes under 10 s
        super().setUp()


class TestCollection(SupervisorTimeGuard, unittest.TestCase):
    def test_reap_waits_nonblocking_on_report_thread(self):
        # SC38-EV-01: reject a blocking option at the seam, without actually waiting.
        pid, report_thread = 123456, threading.get_ident()
        report_calls, collector_calls, collectors = [], [], []
        real_thread = threading.Thread

        def waitpid(child, options):
            if threading.get_ident() == report_thread:
                report_calls.append((child, options))
                if not options & os.WNOHANG:
                    raise AssertionError("blocking wait in report path: reap")
            else:
                collector_calls.append((child, options))
            return 0, 0  # the child remains pending throughout the grace

        def thread(*args, **kwargs):
            t = real_thread(*args, **kwargs)
            collectors.append(t)
            return t

        with mock.patch.object(hc.os, "kill") as kill, \
             mock.patch.object(hc.os, "waitpid", side_effect=waitpid), \
             mock.patch.object(hc.threading, "Thread", side_effect=thread), \
             mock.patch.object(hc, "UNCOLLECTED", set()):
            try:
                start = time.monotonic()
                state = hc.reap(pid)
                elapsed = time.monotonic() - start
            finally:
                for t in collectors:
                    t.join(timeout=0.5)
            self.assertTrue(all(not t.is_alive() for t in collectors))
            self.assertEqual(state, hc.PENDING)
            self.assertFalse(hc.UNCOLLECTED)
        kill.assert_called_once_with(pid, signal.SIGKILL)
        self.assertGreater(len(report_calls), 1)
        self.assertTrue(all(child == pid and options & os.WNOHANG for child, options in report_calls))
        self.assertEqual(collector_calls, [(pid, 0)])  # blocking collection belongs off the report thread
        self.assertLess(elapsed, hc.GRACE + 0.3)

    def test_collect_uncollected_waits_nonblocking_on_report_thread(self):
        pid, report_thread = 123456, threading.get_ident()
        report_calls = []

        def waitpid(child, options):
            if threading.get_ident() == report_thread:
                report_calls.append((child, options))
                if not options & os.WNOHANG:
                    raise AssertionError("blocking wait in report path: collect_uncollected")
            return 0, 0

        with mock.patch.object(hc.os, "kill"), \
             mock.patch.object(hc.os, "waitpid", side_effect=waitpid), \
             mock.patch.object(hc, "UNCOLLECTED", {pid}):
            start = time.monotonic()
            hc.collect_uncollected()
            elapsed = time.monotonic() - start
            self.assertEqual(hc.UNCOLLECTED, {pid})
        self.assertEqual(len(report_calls), 1)
        self.assertTrue(all(child == pid and options & os.WNOHANG for child, options in report_calls))
        self.assertLess(elapsed, 0.5)


class TestRun(SupervisorTimeGuard, FakeHost):
    def test_non_linux_every_check_unknown(self):
        fs = hc.run(hc.Host(self.root, home=self.home, system="Darwin", env={}))
        self.assertEqual(sorted(f["check"] for f in fs), sorted(hc.CHECKS))
        self.assertTrue(all(f["level"] == hc.UNKNOWN for f in fs))

    def test_failing_check_isolated(self):
        with mock.patch.object(hc, "check_ptrace", side_effect=RuntimeError("boom")):
            fs = hc.run(self.h, None, (), timeout=2)
        self.assertEqual(self.lv(fs, "memory-inspection"), [hc.UNKNOWN])
        self.assertTrue(any(f["check"] == "swap" for f in fs))

    def test_stalled_check_times_out(self):
        fifo = os.path.join(self.root, "proc", "swaps")
        os.makedirs(os.path.dirname(fifo), exist_ok=True)
        os.mkfifo(fifo)  # opening it for reading blocks: a stalled file system
        fs = hc.run(self.h, None, (), timeout=0.5)
        self.assertEqual(self.lv(fs, "swap"), [hc.UNKNOWN])
        self.assertTrue(any("did not finish" in f["summary"] for f in fs if f["check"] == "swap"))

    def test_whole_check_process_stalled(self):
        # R18-03: a stall that stops the check process entirely (as native code holding the
        # interpreter would) still ends at the deadline, and results already sent are kept
        def stop(*a, **k):
            time.sleep(0.3); os.kill(os.getpid(), signal.SIGSTOP)
        with mock.patch.object(hc, "check_ptrace", side_effect=stop):
            t0 = time.monotonic(); fs = hc.run(self.h, None, (), timeout=1.0); elapsed = time.monotonic() - t0
        self.assertLess(elapsed, 1.5)
        self.assertEqual(self.lv(fs, "memory-inspection"), [hc.UNKNOWN])
        self.assertFalse(any(f["check"] == hc.SUPERVISOR for f in fs))  # the ended process was collected within the grace
        self.assertFalse(any("did not finish" in f["summary"] for f in fs if f["check"] == "swap"))

    def test_late_result_rejected(self):
        late = lambda *a, **k: (time.sleep(0.8), [hc.finding("memory-inspection", hc.OK, "late")])[1]
        with mock.patch.object(hc, "check_ptrace", side_effect=late):
            fs = hc.run(self.h, None, (), timeout=0.4)
        self.assertEqual(self.lv(fs, "memory-inspection"), [hc.UNKNOWN])

    def test_first_result_kept_and_garbage_ignored(self):
        def proc(jobs, wfd):
            for line in (b"not json\n", json.dumps({"check": "swap", "findings": [hc.finding("swap", hc.INFO, "first")]}).encode() + b"\n",
                         json.dumps({"check": "swap", "findings": [hc.finding("swap", hc.OK, "second")]}).encode() + b"\n"):
                os.write(wfd, line)
        with mock.patch.object(hc, "check_process", side_effect=proc):
            fs = hc.run(self.h, None, (), timeout=0.5)
        self.assertEqual([f["summary"] for f in fs if f["check"] == "swap"], ["first"])
        self.assertEqual(self.lv(fs, "hibernation"), [hc.UNKNOWN])

    def test_supervisor_delayed_past_deadline_accepts_nothing(self):
        # R19-01: results that reach the supervisor only after the deadline are rejected
        real = hc.select.select
        def slow(*a):
            r = real(*a); time.sleep(0.6); return r
        with mock.patch.object(hc.select, "select", side_effect=slow):
            fs = hc.run(self.h, None, (), timeout=0.4)
        self.assertTrue(all(f["level"] == hc.UNKNOWN and "did not finish" in f["summary"] for f in fs))

    def all_results(self):
        return [{"check": c, "findings": [hc.finding(c, hc.INFO, "real %s" % c)]} for c in hc.CHECKS]

    def test_acceptance_after_validation_crossing_deadline_rejected(self):
        # SC20-D4-01: results whose validation completes after the deadline are not accepted, in one batch too
        msgs = self.all_results()
        def proc(jobs, wfd):
            os.write(wfd, b"".join(json.dumps(m).encode() + b"\n" for m in msgs))
        real, calls = hc.valid_result, []
        def slow(m):
            calls.append(1)
            if len(calls) == 1:
                time.sleep(0.6)
            return real(m)
        with mock.patch.object(hc, "check_process", side_effect=proc), mock.patch.object(hc, "valid_result", side_effect=slow):
            fs = hc.run(self.h, None, (), timeout=0.4)
        self.assertTrue(all(f["level"] == hc.UNKNOWN for f in fs if f["check"] in hc.CHECKS))
        self.assertFalse(any(f["summary"].startswith("real") for f in fs))

    def test_oversized_messages_rejected(self):
        good = {"check": "swap", "findings": [hc.finding("swap", hc.INFO, "good")]}
        huge = {"check": "swap", "findings": [hc.finding("swap", hc.INFO, "x" * (hc.MAX_MESSAGE + 10))]}
        many = {"check": "swap", "findings": [hc.finding("swap", hc.INFO, "many")] * (hc.MAX_FINDINGS + 1)}
        def proc(jobs, wfd):
            for m in (huge, many, good):
                data = json.dumps(m).encode() + b"\n"
                while data:
                    data = data[os.write(wfd, data):]
        with mock.patch.object(hc, "check_process", side_effect=proc):
            fs = hc.run(self.h, None, (), timeout=1)
        self.assertEqual([f["summary"] for f in fs if f["check"] == "swap"], ["good"])

    def pending_run(self, proc=None, thread_fails=False, keep=False):
        pids, real_fork, real_kill, real_thread = [], os.fork, os.kill, threading.Thread
        parent = os.getpid()
        def fork():
            pid = real_fork()
            if pid:
                pids.append(pid)
            return pid
        def thread(*a, **k):
            if thread_fails and os.getpid() == parent:
                raise RuntimeError("can't start new thread")
            return real_thread(*a, **k)
        def stop(*a, **k):
            real_kill(os.getpid(), signal.SIGSTOP)
        patches = [mock.patch.object(os, "fork", side_effect=fork),
                   mock.patch.object(hc.os, "kill", side_effect=lambda pid, sig: None if sig == signal.SIGKILL else real_kill(pid, sig)),
                   mock.patch.object(hc.threading, "Thread", side_effect=thread)]
        patches.append(mock.patch.object(hc, "check_process", side_effect=proc) if proc else mock.patch.object(hc, "check_ptrace", side_effect=stop))
        for q in patches:
            q.start()
        completed = False
        try:
            t0 = time.monotonic(); fs = hc.run(self.h, None, (), timeout=0.5); elapsed = time.monotonic() - t0
            completed = True
        finally:
            for q in patches:
                q.stop()
            if not keep or not completed:
                real_kill(pids[0], signal.SIGKILL)
        return fs, elapsed, pids[0]

    def test_pending_after_every_result_is_noted(self):
        # R20-02: a process that sent every result and then stays pending is still noted
        msgs = self.all_results()
        def proc(jobs, wfd):
            os.write(wfd, b"".join(json.dumps(m).encode() + b"\n" for m in msgs))
            os.kill(os.getpid(), signal.SIGSTOP)
        fs, elapsed, _ = self.pending_run(proc)
        self.assertEqual(sorted(f["summary"] for f in fs if f["check"] in hc.CHECKS), sorted("real %s" % c for c in hc.CHECKS))
        self.assertTrue(any(f["check"] == hc.SUPERVISOR and "had not exited" in f["summary"] for f in fs))

    def test_reaper_start_failure_keeps_report(self):
        # R20-01: no thread for the wait: findings kept, the duty retained and retried
        fs, elapsed, pid = self.pending_run(thread_fails=True)
        self.assertLess(elapsed, 1.0)
        self.assertFalse(any("did not finish" in f["summary"] for f in fs if f["check"] == "swap"))
        self.assertTrue(any(f["check"] == hc.SUPERVISOR and "retried" in f["summary"] for f in fs))
        self.assertIn(pid, hc.UNCOLLECTED)  # pending_run has now ended the stopped process for real
        for _ in range(50):              # wait until it is collectable, without collecting it
            try:
                with open("/proc/%d/stat" % pid) as f:
                    if f.read().split(") ")[1][0] == "Z":
                        break
            except OSError:
                break
            time.sleep(0.02)
        hc.run(self.h, None, (), timeout=1)  # the next run itself collects it
        self.assertNotIn(pid, hc.UNCOLLECTED)

    def test_next_run_does_not_wait_for_a_still_pending_process(self):
        # R21-04: the retry never waits: a retained process that is still stopped stays a duty
        real_kill = os.kill
        fs, elapsed, pid = self.pending_run(thread_fails=True, keep=True)
        try:
            t0 = time.monotonic(); hc.run(self.h, None, (), timeout=0.5); elapsed = time.monotonic() - t0
            self.assertLess(elapsed, 1.0)
            self.assertIn(pid, hc.UNCOLLECTED)
        finally:
            real_kill(pid, signal.SIGKILL)
            for _ in range(100):
                hc.collect_uncollected()
                if pid not in hc.UNCOLLECTED:
                    break
                time.sleep(0.02)

    def test_deeply_nested_message_rejected(self):
        # R21-02: a short message that defeats the decoder's recursion is rejected alone
        def proc(jobs, wfd):
            os.write(wfd, json.dumps({"check": "hibernation", "findings": [hc.finding("hibernation", hc.INFO, "before")]}).encode() + b"\n")
            os.write(wfd, b"[" * 30000 + b"0" + b"]" * 30000 + b"\n")  # 60 KiB, under the message limit
            os.write(wfd, json.dumps({"check": "swap", "findings": [hc.finding("swap", hc.INFO, "after")]}).encode() + b"\n")
        with mock.patch.object(hc, "check_process", side_effect=proc):
            fs = hc.run(self.h, None, (), timeout=1)
        self.assertEqual([f["summary"] for f in fs if f["check"] == "hibernation"], ["before"])
        self.assertEqual([f["summary"] for f in fs if f["check"] == "swap"], ["after"])

    def test_malformed_messages_rejected(self):
        # R19-02: decoded but malformed messages are ignored and do not take a check's slot
        good = hc.finding("swap", hc.INFO, "good")
        b = dict(good, summary="bad")  # every malformed message carries a summary the oracle can tell apart
        bad = [None, [], {"check": "swap"}, {"check": "swap", "findings": 1}, {"check": "swap", "findings": []},
               {"check": "swap", "findings": [dict(b, check="hibernation")]},
               {"check": "swap", "findings": [dict(b, level=hc.WARN, action="")]},
               {"check": "swap", "findings": [dict(b, level="FINE")]}, {"check": "swap", "findings": [{"check": "swap"}]},
               {"check": "swap", "findings": [dict(b, detail=1)]},
               {"check": "nope", "findings": [b]}, {"check": "swap", "findings": [b], "extra": 1}]
        def proc(jobs, wfd):
            for m in bad + [{"check": "swap", "findings": [good]}]:
                os.write(wfd, json.dumps(m).encode() + b"\n")
        with mock.patch.object(hc, "check_process", side_effect=proc):
            fs = hc.run(self.h, None, (), timeout=0.5)
        self.assertEqual([f["summary"] for f in fs if f["check"] == "swap"], ["good"])
        self.assertEqual(set(f["check"] for f in fs), set(hc.CHECKS))

    def test_pending_termination_does_not_hold_the_report(self):
        # SC19-D4-01: a check process that does not exit on the signal is collected apart
        pids, real_fork, real_kill = [], os.fork, os.kill
        def fork():
            pid = real_fork()
            if pid:
                pids.append(pid)
            return pid
        def stop(*a, **k):
            real_kill(os.getpid(), signal.SIGSTOP)
        try:
            with mock.patch.object(os, "fork", side_effect=fork), mock.patch.object(hc, "check_ptrace", side_effect=stop), \
                 mock.patch.object(hc.os, "kill", side_effect=lambda pid, sig: None if sig == signal.SIGKILL else real_kill(pid, sig)):
                t0 = time.monotonic(); fs = hc.run(self.h, None, (), timeout=0.5); elapsed = time.monotonic() - t0
        finally:
            real_kill(pids[0], signal.SIGKILL)  # also clean up if the report guard fires
        self.assertLess(elapsed, 1.0)
        self.assertEqual(self.lv(fs, "memory-inspection"), [hc.UNKNOWN])
        self.assertIn("had not exited", [f for f in fs if f["check"] == hc.SUPERVISOR][0]["summary"])

    def test_fork_failure_leaks_no_descriptor(self):
        # R19-05
        before = len(os.listdir("/proc/self/fd"))
        with mock.patch.object(os, "fork", side_effect=OSError("no")):
            for _ in range(5):
                hc.run(self.h, None, (), timeout=1)
        self.assertEqual(len(os.listdir("/proc/self/fd")), before)

    def test_checks_run_in_a_separate_process(self):
        me = os.getpid()
        with mock.patch.object(hc, "check_ptrace", side_effect=lambda *a: [hc.finding("memory-inspection", hc.INFO, "pid %d" % os.getpid())]):
            fs = hc.run(self.h, None, (), timeout=2)
        pid = int([f for f in fs if f["check"] == "memory-inspection"][0]["summary"].split()[1])
        self.assertNotEqual(pid, me)

    def test_fork_failure_all_unknown(self):
        with mock.patch.object(os, "fork", side_effect=OSError("no")):
            fs = hc.run(self.h, None, (), timeout=1)
        self.assertEqual(set(f["check"] for f in fs), set(hc.CHECKS)); self.assertTrue(all(f["level"] == hc.UNKNOWN for f in fs))

    def test_every_warning_and_unknown_has_an_action(self):
        with self.assertRaises(ValueError):
            hc.finding("swap", hc.UNKNOWN, "no action")
        for fs in (hc.run(self.h, None, (), timeout=2), hc.run(hc.Host(self.root, system="Darwin", env={}))):
            self.assertTrue(all(f["action"] for f in fs if f["level"] in (hc.WARN, hc.UNKNOWN)))

    def test_one_deadline_for_all_checks(self):
        gate = threading.Event()
        stall = lambda *a, **k: gate.wait(10)
        with mock.patch.object(hc, "check_ptrace", side_effect=stall), mock.patch.object(hc, "check_admins", side_effect=stall):
            t0 = time.monotonic()
            fs = hc.run(self.h, None, (), timeout=0.5)
            elapsed = time.monotonic() - t0
        gate.set()
        self.assertLess(elapsed, 0.9)  # two stalled checks do not add their limits
        self.assertEqual(self.lv(fs, "memory-inspection"), [hc.UNKNOWN])
        self.assertEqual(self.lv(fs, "administrators"), [hc.UNKNOWN])

    def test_every_check_reported(self):
        fs = hc.run(self.h, None, (), timeout=2)
        self.assertEqual(set(f["check"] for f in fs), set(hc.CHECKS))


class TestReadOnly(SupervisorTimeGuard, FakeHost):
    def test_no_write_or_process(self):
        real_open = builtins.open
        def guarded_open(file, mode="r", *a, **k):
            if any(c in mode for c in "wax+"):
                raise AssertionError("write attempted: %s %s" % (file, mode))
            return real_open(file, mode, *a, **k)
        deny = lambda *a, **k: (_ for _ in ()).throw(AssertionError("mutation attempted"))
        self.swapfile_on()
        with mock.patch("builtins.open", guarded_open), \
             mock.patch.object(os, "remove", deny), mock.patch.object(os, "unlink", deny), mock.patch.object(os, "rename", deny), \
             mock.patch.object(os, "replace", deny), mock.patch.object(os, "chmod", deny), mock.patch.object(os, "mkdir", deny), \
             mock.patch.object(os, "system", deny), mock.patch.object(subprocess, "Popen", deny), \
             mock.patch.object(os, "utime", deny), mock.patch.object(os, "truncate", deny), mock.patch.object(os, "symlink", deny), \
             mock.patch.object(os, "link", deny), mock.patch.object(os, "makedirs", deny), mock.patch.object(os, "rmdir", deny), \
             mock.patch.object(os, "chown", deny), mock.patch.object(os, "mkfifo", deny):
            fs = hc.run(self.h, self.home, (), timeout=2)
        self.assertTrue(fs)
        self.assertFalse(any("failed" in f["summary"] for f in fs), [f for f in fs if "failed" in f["summary"]])


class TestMatrix(unittest.TestCase):
    def test_matrix_names_real_tests(self):
        # every test the source-and-form matrix cites exists, so the matrix cannot claim a test that is not there
        import re
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "TEST_MATRIX.md")) as f:
            names = set(re.findall(r"`(test_[a-z0-9_]+)`", f.read()))
        defined = {n for n, v in globals().items() if isinstance(v, type) for n in dir(v) if n.startswith("test_")}
        self.assertTrue(names); self.assertEqual(names - defined, set())


class TestEntryPoint(SupervisorTimeGuard, FakeHost):
    def test_entry_point_without_home_completes(self):
        self.swapfile_on()
        env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LANG": "C.UTF-8"}
        r = subprocess.run([sys.executable, "-B", hc.__file__, "--root", self.root, "--system", "Linux", "--json", "--timeout", "1"],
                           capture_output=True, text=True, env=env, timeout=5)
        self.assertEqual(r.returncode, 0, r.stderr)
        fs = json.loads(r.stdout)["findings"]
        for check in ("external-clients", "external-backups"):
            found = [f for f in fs if f["check"] == check]
            self.assertEqual([f["level"] for f in found], [hc.UNKNOWN])
            self.assertIn("home directory is not known", found[0]["summary"])
            self.assertIn("HOME is not set", found[0]["summary"])
            self.assertIn("Run the check with HOME set", found[0]["action"])

    def test_bytecode_suppressed_first(self):
        # R18-05: no bytecode cache is written for anything imported after this statement
        with open(hc.__file__) as f:
            tree = ast.parse(f.read())
        body = [n for n in tree.body if not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant))]
        self.assertIsInstance(body[0], ast.Import); self.assertEqual(body[0].names[0].name, "sys")
        self.assertEqual(ast.unparse(body[1]), "sys.dont_write_bytecode = True")

    def test_entry_point_writes_nothing(self):
        d = tempfile.mkdtemp(prefix="hcexe")
        try:
            shutil.copy(hc.__file__, d)
            self.swapfile_on()
            def tree():
                # every directory and file: name, mode, size, times and content digest
                out = []
                for x in (d, self.root, self.home):
                    for dp, dn, fn in os.walk(x):
                        for n in [""] + dn + fn:
                            q = os.path.join(dp, n); st = os.lstat(q)
                            dig = None
                            if stat.S_ISREG(st.st_mode):
                                with open(q, "rb") as f:
                                    dig = __import__("hashlib").sha256(f.read()).hexdigest()
                            out.append((q, st.st_mode, st.st_size, st.st_mtime_ns, st.st_ctime_ns, dig))
                return sorted(out)
            before = tree()
            env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": self.home, "LANG": "C.UTF-8"}  # R28-05: nothing inherited
            r = subprocess.run([sys.executable, os.path.join(d, "upms_hostcheck.py"), "--root", self.root, "--system", "Linux", "--json"], capture_output=True, text=True, env=env, timeout=30)
            self.assertEqual(r.returncode, 0, r.stderr)
            out = json.loads(r.stdout)
            with open(hc.__file__, "rb") as f:
                digest = __import__("hashlib").sha256(f.read()).hexdigest()
            self.assertEqual(out["run"]["checker_sha256"], digest)
            self.assertEqual(tree(), before)
        finally:
            shutil.rmtree(d)


class TestCommandLine(SupervisorTimeGuard, FakeHost):
    def run_main(self, *args, encrypted_swap=False):
        self.swapfile_on(crypt=encrypted_swap)
        self.put("/proc/sys/kernel/yama/ptrace_scope", "1\n")
        buf = io.StringIO()
        with mock.patch.dict(os.environ, {"HOME": self.home}, clear=True), redirect_stdout(buf):  # R28-05
            rc = hc.main(["--root", self.root, "--system", "Linux"] + list(args))
        return rc, buf.getvalue()

    def test_default_exit_zero(self):
        rc, out = self.run_main()
        self.assertEqual(rc, 0); self.assertIn("WARN", out)

    def test_timeout_ascii_only(self):
        for value in ("1.5", "2e0"):
            with self.subTest(value=value):
                rc, out = self.run_main("--timeout", value)
                self.assertEqual(rc, 0); self.assertIn("WARN", out)
        for value in ("١", "١.٥", "1e١", "²"):
            with self.subTest(value=value), mock.patch("sys.stderr", new_callable=io.StringIO) as err:
                with self.assertRaises(SystemExit) as ex:
                    self.run_main("--timeout", value)
                self.assertEqual(ex.exception.code, 2)
                self.assertIn("--timeout", err.getvalue())

    def test_strict(self):
        rc, _ = self.run_main("--strict")
        self.assertEqual(rc, 1)

    def test_json(self):
        rc, out = self.run_main("--json")
        self.assertTrue(any(f["check"] == "swap" and f["level"] == hc.WARN for f in json.loads(out)["findings"]))

    def test_encrypted_swap_ok_detail_text(self):
        rc, out = self.run_main(encrypted_swap=True)
        self.assertEqual(rc, 0)
        lines = out.splitlines()
        index = next(i for i, line in enumerate(lines) if line.split()[:2] == [hc.OK, "swap"])
        self.assertIn("entirely on encrypted storage", lines[index])
        self.assertTrue(lines[index + 1].startswith("        "))
        self.assertIn("cipher_null", lines[index + 1])
        self.assertIn("administrator", lines[index + 1])

    def test_encrypted_swap_ok_detail_json(self):
        rc, out = self.run_main("--json", encrypted_swap=True)
        self.assertEqual(rc, 0)
        fs = [f for f in json.loads(out)["findings"] if f["check"] == "swap"]
        self.assertEqual(self.lv(fs, "swap"), [hc.OK])
        self.assertIn("cipher_null", fs[0]["detail"])
        self.assertIn("administrator", fs[0]["detail"])


if __name__ == "__main__":
    unittest.main()
