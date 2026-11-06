"""Tests for the UPMS host confidentiality check, against a fake /proc and /sys.

Run: python3 -m unittest -v test_upms_hostcheck   (from this directory)
"""
import io, json, os, shutil, tempfile, unittest
from contextlib import redirect_stdout

import upms_hostcheck as hc


class FakeHost(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="hcroot")
        self.home = tempfile.mkdtemp(prefix="hchome")
        self.h = hc.Host(self.root, home=self.home)

    def tearDown(self):
        shutil.rmtree(self.root); shutil.rmtree(self.home)

    def put(self, path, text):
        full = os.path.join(self.root, path.lstrip("/"))
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(text)
        return full

    def swapfile(self, encrypted):
        full = self.put("/swapfile", "")
        st = os.stat(full)
        key = "%d:%d" % (os.major(st.st_dev), os.minor(st.st_dev))
        self.put("/sys/dev/block/%s/dev" % key, key)
        if encrypted:
            self.put("/sys/dev/block/%s/dm/uuid" % key, "CRYPT-LUKS2-0123-swap")
        self.put("/proc/swaps", "Filename Type Size Used Priority\n/swapfile file 1024 0 -2\n")

    def levels(self, fs, check):
        return [f["level"] for f in fs if f["check"] == check]


class TestSwap(FakeHost):
    def test_no_swap(self):
        self.put("/proc/swaps", "Filename Type Size Used Priority\n")
        self.assertEqual(self.levels(hc.check_swap(self.h), "swap"), [hc.OK])

    def test_unencrypted_swapfile_warns(self):
        self.swapfile(encrypted=False)
        fs = hc.check_swap(self.h)
        self.assertEqual(self.levels(fs, "swap"), [hc.WARN])
        self.assertIn("swapoff /swapfile", fs[0]["action"])

    def test_encrypted_swapfile_ok(self):
        self.swapfile(encrypted=True)
        self.assertEqual(self.levels(hc.check_swap(self.h), "swap"), [hc.OK])

    def test_zram_ok(self):
        self.put("/proc/swaps", "Filename Type Size Used Priority\n/dev/zram0 partition 1024 0 100\n")
        self.assertEqual(self.levels(hc.check_swap(self.h), "swap"), [hc.OK])

    def test_unreadable_is_unknown(self):
        self.assertEqual(self.levels(hc.check_swap(self.h), "swap"), [hc.UNKNOWN])


class TestHibernation(FakeHost):
    def test_resume_with_unencrypted_swap_warns(self):
        self.swapfile(encrypted=False)
        self.put("/sys/power/state", "freeze mem disk\n")
        self.put("/sys/power/resume", "259:5\n")
        sw = hc.check_swap(self.h)
        self.assertEqual(self.levels(hc.check_hibernation(self.h, sw), "hibernation"), [hc.WARN])

    def test_no_resume_ok(self):
        self.put("/sys/power/state", "freeze mem disk\n")
        self.put("/sys/power/resume", "0:0\n")
        self.put("/proc/cmdline", "BOOT_IMAGE=/vmlinuz root=UUID=x ro quiet\n")
        self.assertEqual(self.levels(hc.check_hibernation(self.h, []), "hibernation"), [hc.OK])


class TestCrashAndMemory(FakeHost):
    def test_apport_info(self):
        self.put("/proc/sys/kernel/core_pattern", "|/usr/share/apport/apport -p%p\n")
        fs = hc.check_core_dumps(self.h)
        self.assertEqual(self.levels(fs, "crash-dumps"), [hc.INFO])
        self.assertIn("/var/crash", fs[0]["summary"])

    def test_kdump_warns(self):
        self.put("/proc/sys/kernel/core_pattern", "core\n")
        self.put("/sys/kernel/kexec_crash_loaded", "1\n")
        self.assertIn(hc.WARN, self.levels(hc.check_core_dumps(self.h), "crash-dumps"))

    def test_ptrace(self):
        self.put("/proc/sys/kernel/yama/ptrace_scope", "0\n")
        self.assertEqual(self.levels(hc.check_ptrace(self.h), "memory-inspection"), [hc.WARN])
        self.put("/proc/sys/kernel/yama/ptrace_scope", "1\n")
        self.assertEqual(self.levels(hc.check_ptrace(self.h), "memory-inspection"), [hc.OK])

    def test_ptrace_missing_unknown(self):
        self.assertEqual(self.levels(hc.check_ptrace(self.h), "memory-inspection"), [hc.UNKNOWN])


class TestDataDirectory(FakeHost):
    def test_network_fs_warns(self):
        d = tempfile.mkdtemp(prefix="hcdata")
        try:
            self.put("/proc/self/mountinfo", "1 0 8:1 / / rw - ext4 /dev/sda1 rw\n2 1 0:50 / %s rw - nfs4 server:/x rw\n" % os.path.realpath(d))
            self.assertIn(hc.WARN, self.levels(hc.check_data_dir(self.h, d), "data-directory"))
        finally:
            shutil.rmtree(d)

    def test_local_fs_ok(self):
        d = tempfile.mkdtemp(prefix="hcdata")
        try:
            self.put("/proc/self/mountinfo", "1 0 8:1 / / rw - ext4 /dev/sda1 rw\n")
            self.assertEqual(self.levels(hc.check_data_dir(self.h, d), "data-directory"), [hc.OK])
        finally:
            shutil.rmtree(d)

    def test_sync_folder_warns(self):
        d = os.path.join(self.home, "MEGA", "upms")
        os.makedirs(d)
        self.put("/proc/self/mountinfo", "1 0 8:1 / / rw - ext4 /dev/sda1 rw\n")
        fs = hc.check_data_dir(self.h, d)
        self.assertTrue(any(f["level"] == hc.WARN and "MEGA" in f["summary"] for f in fs))

    def test_sync_marker_warns(self):
        d = os.path.join(self.home, "work", "upms")
        os.makedirs(d)
        open(os.path.join(self.home, "work", ".stfolder"), "w").close()
        self.put("/proc/self/mountinfo", "1 0 8:1 / / rw - ext4 /dev/sda1 rw\n")
        fs = hc.check_data_dir(self.h, d)
        self.assertTrue(any(f["level"] == hc.WARN and "Syncthing" in f["summary"] for f in fs))


class TestClients(FakeHost):
    def test_codex_records_warn(self):
        os.makedirs(os.path.join(self.home, ".codex", "sessions", "2026"))
        open(os.path.join(self.home, ".codex", "sessions", "2026", "a.jsonl"), "w").close()
        fs = hc.check_client_records(self.h)
        self.assertEqual([f["level"] for f in fs], [hc.WARN])
        self.assertIn("1 files", fs[0]["summary"])

    def test_none_ok(self):
        self.assertEqual([f["level"] for f in hc.check_client_records(self.h)], [hc.OK])


class TestCommandLine(FakeHost):
    def setUp(self):
        super().setUp()
        self.swapfile(encrypted=False)
        self.put("/proc/sys/kernel/yama/ptrace_scope", "1\n")
        self.put("/proc/sys/kernel/core_pattern", "core\n")

    def run_main(self, *args):
        buf = io.StringIO()
        old = os.environ.get("HOME")
        os.environ["HOME"] = self.home
        try:
            with redirect_stdout(buf):
                rc = hc.main(["--root", self.root] + list(args))
        finally:
            if old is not None:
                os.environ["HOME"] = old
        return rc, buf.getvalue()

    def test_warnings_do_not_block_by_default(self):
        rc, out = self.run_main()
        self.assertEqual(rc, 0)
        self.assertIn("WARN", out)

    def test_strict_exits_1_on_warning(self):
        rc, _ = self.run_main("--strict")
        self.assertEqual(rc, 1)

    def test_json(self):
        rc, out = self.run_main("--json")
        data = json.loads(out)
        self.assertTrue(any(f["check"] == "swap" and f["level"] == hc.WARN for f in data["findings"]))

    def test_read_only(self):
        def snapshot(top):
            s = {}
            for dp, dn, fn in os.walk(top):
                for n in dn + fn:
                    p = os.path.join(dp, n)
                    st = os.lstat(p)
                    s[p] = (st.st_mtime_ns, st.st_size)
            return s
        before = (snapshot(self.root), snapshot(self.home))
        self.run_main("--json")
        self.assertEqual(before, (snapshot(self.root), snapshot(self.home)))


if __name__ == "__main__":
    unittest.main()
