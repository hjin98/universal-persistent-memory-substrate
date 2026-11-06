"""Tests for the UPMS host confidentiality check, against a fake /proc and /sys.

Run: python3 -m unittest -v test_upms_hostcheck   (from this directory)
"""
import builtins, io, json, os, shutil, stat, subprocess, tempfile, threading, time, unittest
from contextlib import redirect_stdout
from unittest import mock

import upms_hostcheck as hc


class FakeHost(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="hcroot")
        self.home = tempfile.mkdtemp(prefix="hchome")
        self.h = hc.Host(self.root, home=self.home, system="Linux")

    def tearDown(self):
        for d in (self.root, self.home):
            for dp, dn, fn in os.walk(d):
                for n in dn:
                    os.chmod(os.path.join(dp, n), 0o700)
            shutil.rmtree(d)

    def put(self, path, text=""):
        full = os.path.join(self.root, path.lstrip("/"))
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(text)
        return full

    def blockdev(self, key, name=None, crypt=False, slaves=(), dm=False):
        self.put("/sys/dev/block/%s/dev" % key, key)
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


class TestEncryptionOf(FakeHost):
    def test_partition_plain(self):
        self.blockdev("8:2", "sda2")
        self.assertEqual(hc.encryption_of(self.h, "8:2"), hc.PLAIN)

    def test_crypt_device(self):
        self.blockdev("253:0", "dm-0", crypt=True)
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

    def test_unreadable_slaves_unknown(self):
        self.blockdev("253:5", "dm-5", dm=True, slaves=["sdb1"])
        os.chmod(os.path.join(self.root, "sys/dev/block/253:5/slaves"), 0)
        if os.geteuid() == 0:
            self.skipTest("root can read anything")
        self.assertEqual(hc.encryption_of(self.h, "253:5"), hc.UNKNOWN)


class TestSwap(FakeHost):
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
        self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.OK])

    def test_swap_partition_by_sysfs(self):
        self.blockdev("8:18", "sdb2")
        self.put("/proc/swaps", "Filename Type Size Used Priority\n/dev/sdb2 partition 1024 0 -2\n")
        self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.WARN])

    def test_zram_without_backing_ok(self):
        self.put("/proc/swaps", "Filename Type Size Used Priority\n/dev/zram0 partition 1024 0 100\n")
        self.put("/sys/block/zram0/backing_dev", "none\n")
        self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.OK])

    def test_zram_unencrypted_backing_warns(self):
        self.put("/proc/swaps", "Filename Type Size Used Priority\n/dev/zram0 partition 1024 0 100\n")
        self.put("/sys/block/zram0/backing_dev", "/dev/sdc1\n")
        self.blockdev("8:33", "sdc1")
        self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.WARN])

    def test_zram_encrypted_backing_ok(self):
        self.put("/proc/swaps", "Filename Type Size Used Priority\n/dev/zram0 partition 1024 0 100\n")
        self.put("/sys/block/zram0/backing_dev", "/dev/dm-7\n")
        self.blockdev("253:7", "dm-7", crypt=True)
        self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.OK])

    def test_zram_backing_unknown(self):
        self.put("/proc/swaps", "Filename Type Size Used Priority\n/dev/zram0 partition 1024 0 100\n")
        self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.UNKNOWN])

    def test_unreadable_is_unknown(self):
        self.assertEqual(self.lv(hc.check_swap(self.h), "swap"), [hc.UNKNOWN])


class TestHibernation(FakeHost):
    def offer(self):
        self.put("/sys/power/state", "freeze mem disk\n")
        self.put("/proc/cmdline", "BOOT_IMAGE=/vmlinuz ro quiet\n")

    def test_state_unreadable_unknown(self):
        self.assertEqual(self.lv(hc.check_hibernation(self.h), "hibernation"), [hc.UNKNOWN])

    def test_no_disk_ok(self):
        self.put("/sys/power/state", "freeze mem\n")
        self.assertEqual(self.lv(hc.check_hibernation(self.h), "hibernation"), [hc.OK])

    def test_no_destination_info_not_ok(self):
        self.offer(); self.put("/sys/power/resume", "0:0\n")
        fs = hc.check_hibernation(self.h)
        self.assertEqual(self.lv(fs, "hibernation"), [hc.INFO])
        self.assertIn("User-space", fs[0]["detail"])

    def test_unencrypted_destination_warns(self):
        self.offer(); self.put("/sys/power/resume", "8:2\n"); self.blockdev("8:2", "sda2")
        self.assertEqual(self.lv(hc.check_hibernation(self.h), "hibernation"), [hc.WARN])

    def test_encrypted_destination_info(self):
        self.offer(); self.put("/sys/power/resume", "253:0\n"); self.blockdev("253:0", "dm-0", crypt=True)
        self.assertEqual(self.lv(hc.check_hibernation(self.h), "hibernation"), [hc.INFO])

    def test_unresolved_destination_unknown(self):
        self.offer(); self.put("/proc/cmdline", "ro resume=UUID=deadbeef\n"); self.put("/sys/power/resume", "0:0\n")
        self.assertEqual(self.lv(hc.check_hibernation(self.h), "hibernation"), [hc.UNKNOWN])

    def test_destination_independent_of_unrelated_swap(self):
        # an unencrypted swap elsewhere does not make an encrypted destination a warning
        self.swapfile_on()
        self.offer(); self.put("/sys/power/resume", "253:0\n"); self.blockdev("253:0", "dm-0", crypt=True)
        self.assertEqual(self.lv(hc.check_hibernation(self.h), "hibernation"), [hc.INFO])


class TestCrashAndMemory(FakeHost):
    def test_apport_info(self):
        self.put("/proc/sys/kernel/core_pattern", "|/usr/share/apport/apport -p%p\n")
        self.put("/sys/kernel/kexec_crash_loaded", "0\n")
        fs = hc.check_core_dumps(self.h)
        self.assertEqual(self.lv(fs, "crash-dumps"), [hc.INFO, hc.OK])
        self.assertIn("/var/crash", fs[0]["summary"])

    def test_systemd_coredump_info(self):
        self.put("/proc/sys/kernel/core_pattern", "|/usr/lib/systemd/systemd-coredump %P %u\n")
        self.put("/sys/kernel/kexec_crash_loaded", "0\n")
        fs = hc.check_core_dumps(self.h)
        self.assertIn("/var/lib/systemd/coredump", fs[0]["summary"])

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

    def test_ptrace_missing_unknown(self):
        self.assertEqual(self.lv(hc.check_ptrace(self.h), "memory-inspection"), [hc.UNKNOWN])


class TestDataDirectory(FakeHost):
    def mounts(self, *rows):
        self.put("/proc/self/mountinfo", "".join("%d 0 0:%d / %s rw - %s src rw\n" % (i + 1, i + 1, m, t) for i, (m, t) in enumerate(rows)))

    def test_local_ok(self):
        d = tempfile.mkdtemp(prefix="hcdata")
        try:
            self.mounts(("/", "ext4"))
            self.assertEqual(self.lv(hc.check_data_dir(self.h, d), "data-directory")[0], hc.OK)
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

    def test_sync_marker_warns(self):
        d = os.path.join(self.home, "work", "upms"); os.makedirs(d)
        open(os.path.join(self.home, "work", ".stfolder"), "w").close()
        self.mounts(("/", "ext4"))
        self.assertTrue(any(f["level"] == hc.WARN and "Syncthing" in f["summary"] for f in hc.check_data_dir(self.h, d)))

    def test_no_data_dir_unknown(self):
        self.assertEqual(self.lv(hc.check_data_dir(self.h, None), "data-directory"), [hc.UNKNOWN])


class TestDisk(FakeHost):
    def test_encrypted_is_info(self):
        d = tempfile.mkdtemp(prefix="hcdata", dir=self.root)
        st = os.stat(d); key = "%d:%d" % (os.major(st.st_dev), os.minor(st.st_dev))
        self.blockdev(key, crypt=True)
        self.h2 = hc.Host("/", home=self.home, system="Linux")
        # the data directory is resolved against the real path, its device in the fake sysfs
        with mock.patch.object(hc, "key_of_path", return_value=key):
            self.assertEqual(self.lv(hc.check_disk(self.h, d), "disk-encryption"), [hc.INFO])

    def test_unknown_device(self):
        with mock.patch.object(hc, "key_of_path", return_value=None):
            self.assertEqual(self.lv(hc.check_disk(self.h, "/x"), "disk-encryption"), [hc.UNKNOWN])


class TestClients(FakeHost):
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

    def test_none_info(self):
        self.assertEqual(self.lv(hc.check_client_records(self.h, []), "external-clients"), [hc.INFO])


class TestAdminsAndBackups(FakeHost):
    def test_admins_info(self):
        self.assertEqual(self.lv(hc.check_admins(self.h), "administrators"), [hc.INFO])

    def test_backups(self):
        self.assertEqual(self.lv(hc.check_external_backups(self.h), "external-backups"), [hc.INFO])
        self.put("/etc/timeshift/timeshift.json", "{}")
        fs = hc.check_external_backups(self.h)
        self.assertIn("Timeshift", fs[0]["summary"])


class TestRun(FakeHost):
    def test_non_linux_every_check_unknown(self):
        fs = hc.run(hc.Host(self.root, home=self.home, system="Darwin"))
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
        # unblock the waiting thread so the test process can exit
        fd = os.open(fifo, os.O_WRONLY | os.O_NONBLOCK); os.close(fd)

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


class TestReadOnly(FakeHost):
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
             mock.patch.object(os, "system", deny), mock.patch.object(subprocess, "Popen", deny):
            fs = hc.run(self.h, self.home, (), timeout=2)
        self.assertTrue(fs)
        self.assertFalse(any("failed" in f["summary"] for f in fs), [f for f in fs if "failed" in f["summary"]])


class TestCommandLine(FakeHost):
    def run_main(self, *args):
        self.swapfile_on()
        self.put("/proc/sys/kernel/yama/ptrace_scope", "1\n")
        buf = io.StringIO()
        with mock.patch.dict(os.environ, {"HOME": self.home}), redirect_stdout(buf):
            rc = hc.main(["--root", self.root, "--system", "Linux"] + list(args))
        return rc, buf.getvalue()

    def test_default_exit_zero(self):
        rc, out = self.run_main()
        self.assertEqual(rc, 0); self.assertIn("WARN", out)

    def test_strict(self):
        rc, _ = self.run_main("--strict")
        self.assertEqual(rc, 1)

    def test_json(self):
        rc, out = self.run_main("--json")
        self.assertTrue(any(f["check"] == "swap" and f["level"] == hc.WARN for f in json.loads(out)["findings"]))


if __name__ == "__main__":
    unittest.main()
