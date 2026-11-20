"""Tests of the full P-13 probe on small corpora: a local target, and a real rclone remote of
backend ``local`` (no network, no credential).

Run from the repository root:
    .dev/env/bin/python -I probes/gate0/test_p13_full.py
"""
import contextlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
spec = importlib.util.spec_from_file_location("p13full", os.path.join(HERE, "p13_full_round_trip.py"))
full = importlib.util.module_from_spec(spec)
spec.loader.exec_module(full)

SMALL = ["--events", "120", "--payload-bytes", str(12 << 20), "--tagged", "8"]
PG_BIN = os.environ.get("UPMS_PG_BIN") or os.path.join(HERE, "..", "..", ".dev", "env", "bin")


@contextlib.contextmanager
def patched(obj, name, value):
    orig = getattr(obj, name)
    setattr(obj, name, value)
    try:
        yield orig
    finally:
        setattr(obj, name, orig)


class Full(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="p13f")
        self.work = os.path.join(self.tmp, "work")
        self.folder = os.path.join(self.tmp, "remote-folder")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def go(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = full.main(["--workdir", self.work, *SMALL, *argv])
        text = out.getvalue()
        self.assertNotIn(self.tmp, text)                  # no path of this machine in the result
        self.assertNotIn(self.tmp, err.getvalue())
        return json.loads(text), code

    def rclone_local(self):
        self.conf_dir = os.path.join(self.tmp, "conf")
        os.mkdir(self.conf_dir, 0o700)
        self.conf = os.path.join(self.conf_dir, "rclone.conf")
        with open(self.conf, "w") as f:
            f.write("[loc]\ntype = local\n")
        os.chmod(self.conf, 0o600)
        return ["--remote", "loc:", "--backend", "local", "--folder", self.folder, "--config", self.conf]

    def archives(self):
        return [n for n in os.listdir(self.folder) if n.endswith(".upmsarc")] if os.path.isdir(self.folder) else []

    def no_postgres_left(self):
        p = subprocess.run(["pgrep", "-f", self.tmp], capture_output=True, text=True)
        self.assertEqual(p.stdout.strip(), "", "a PostgreSQL of this run is still running")

    def test_local_target_passes_every_check(self):
        target = os.path.join(self.tmp, "target")
        os.mkdir(target, 0o700)
        res, code = self.go("--local-target", target)
        self.assertEqual((res["outcome"], code, res["reasons"]), ("pass", 0, []), res.get("checks"))
        self.assertTrue(all(res["checks"].values()))
        self.assertEqual(res["restore_a"]["closed_before_acknowledgment"]["committer_refused"], "restore_unproven")
        self.assertEqual(res["restore_b"]["proof"], "proven")
        self.assertEqual(len(res["trusted_caller"]), 3)
        for r in ("restore_a", "restore_b"):           # profile 0.60's credential exception (D-173)
            self.assertEqual(res[r]["credentials"], {
                "principals": 8, "hash_differs_in_every_row": True, "authenticated_with_replacement": 8,
                "earlier_refused": 8, "record_names_every_principal": True})
        self.assertEqual(res["profile"], "0.60")
        self.assertTrue(res["cleanup"]["cluster_stopped"])
        self.assertEqual([x[1] for x in res["cleanup_restored"]], [True, True])
        self.assertFalse(os.path.exists(self.work) and set(os.listdir(self.work)) - {"retained"})
        self.no_postgres_left()

    def test_remote_pass_removes_the_folder_and_the_copy(self):
        res, code = self.go(*self.rclone_local())
        self.assertEqual((res["outcome"], code), ("pass", 0), res.get("reasons"))
        self.assertEqual(res["cleanup"]["remote"], "removed")
        self.assertFalse(os.path.exists(self.folder))
        self.assertTrue(res["cleanup"]["config_copy_removed"])
        self.assertEqual(os.listdir(self.conf_dir), ["rclone.conf"])
        self.assertFalse(res["cleanup"]["probe_kit_retained"])
        for span in ("archive.build", "target.put", "discover.fetch", "discover.total", "restore_a.begin",
                     "restore_a.acknowledge", "restore_b.begin"):
            self.assertIn(span, res["times_s"]["spans"])
        self.assertGreater(res["restore_time_s"]["restore_a"], 0)

    def test_a_failed_check_keeps_the_archive_and_the_kit(self):
        real = full.cut_digests
        calls = {"n": 0}

        def differ(dsn, tables, cut):
            calls["n"] += 1
            d = real(dsn, tables, cut)
            if calls["n"] == 3:                          # restore B's comparison
                d[tables[0]] = [0, "x"]
            return d
        with patched(full, "cut_digests", differ):
            res, code = self.go(*self.rclone_local())
        self.assertEqual((res["outcome"], code), ("fail", 1))
        self.assertIn("b_record_for_record", res["reasons"])
        self.assertEqual(res["cleanup"]["remote"], "kept")
        self.assertEqual(len(self.archives()), 1)
        self.assertTrue(res["cleanup"]["probe_kit_retained"])
        self.assertTrue(os.path.isfile(os.path.join(self.work, "retained", "probe-kit.txt")))
        self.assertTrue(res["cleanup"]["config_copy_removed"])

    def test_an_interrupt_during_restore_a_keeps_the_archive_and_stops_postgresql(self):
        real = full.restore.acknowledge_unproven

        def interrupt(*a, **k):
            raise KeyboardInterrupt
        with patched(full.restore, "acknowledge_unproven", interrupt):
            res, code = self.go(*self.rclone_local())
        self.assertEqual((res["outcome"], code), ("error", 2))
        self.assertIn("error_KeyboardInterrupt", res["reasons"])
        self.assertEqual(res["cleanup"]["remote"], "kept")
        self.assertTrue(res["cleanup"]["cluster_stopped"])
        self.assertTrue(res["cleanup"]["config_copy_removed"])
        self.assertIn("restore_a.begin", res["times_s"]["spans"])
        self.no_postgres_left()

    def test_a_non_empty_folder_is_refused_untouched(self):
        os.mkdir(self.folder)
        with open(os.path.join(self.folder, "owner-file"), "w") as f:
            f.write("keep me")
        res, code = self.go(*self.rclone_local())
        self.assertEqual((res["outcome"], code), ("error", 2))
        self.assertEqual(res["reasons"], ["probe_folder_not_empty"])
        self.assertEqual(os.listdir(self.folder), ["owner-file"])
        self.assertEqual(res["cleanup"]["remote"], "untouched")
        self.assertTrue(res["cleanup"]["config_copy_removed"])

    def test_an_existing_workdir_is_refused(self):
        os.mkdir(self.work)
        res, code = self.go("--local-target", self.tmp)
        self.assertEqual(code, 2)
        self.assertEqual(os.listdir(self.work), [])


if __name__ == "__main__":
    unittest.main()
