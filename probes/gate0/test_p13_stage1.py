"""Tests of the P-13 stage 1 probe on small corpora: a local target, and a real rclone remote of
backend ``local`` (no network, no credential).

Run from the repository root:
    .dev/env/bin/python -I probes/gate0/test_p13_stage1.py
"""
import contextlib
import importlib.util
import io
import json
import os
import shutil
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("p13", os.path.join(HERE, "p13_stage1_round_trip.py"))
p13 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p13)

SMALL = ["--events", "120", "--payload-bytes", str(12 << 20), "--tagged", "8"]


class Stage1(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="p13t")
        self.work = os.path.join(self.tmp, "work")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def go(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = p13.main(["--workdir", self.work, *SMALL, *argv])
        text = out.getvalue()
        self.assertNotIn(self.tmp, text)                  # no path of this machine in the result
        self.assertNotIn(self.tmp, err.getvalue())
        return json.loads(text), code

    def rclone_local(self):
        conf_dir = os.path.join(self.tmp, "conf")
        os.mkdir(conf_dir, 0o700)
        conf = os.path.join(conf_dir, "rclone.conf")
        with open(conf, "w") as f:
            f.write("[loc]\ntype = local\n")
        os.chmod(conf, 0o600)
        return conf_dir, conf

    def test_local_target_passes_every_check(self):
        target = os.path.join(self.tmp, "target")
        os.mkdir(target, 0o700)
        res, code = self.go("--local-target", target)
        self.assertEqual((res["outcome"], code, res["reasons"]), ("pass", 0, []))
        self.assertTrue(all(res["checks"].values()))
        self.assertEqual(res["corpus"]["events"], 120)
        self.assertEqual(res["test_restore"]["payloads"]["referenced"], 120)
        self.assertEqual(res["record_for_record"]["differing_tables"], [])
        self.assertTrue(res["work_removed"])
        self.assertFalse(os.path.exists(self.work))

    def test_rclone_remote_publishes_partial_then_moves_and_is_removed_after(self):
        conf_dir, conf = self.rclone_local()
        folder = os.path.join(self.tmp, "remote-folder")
        res, code = self.go("--remote", "loc:", "--backend", "local", "--folder", folder, "--config", conf)
        self.assertEqual((res["outcome"], code), ("pass", 0))
        self.assertEqual(res["publication"]["sequence"], ["archive.after_partial", "archive.after_verify",
                                                          "archive.after_move", "archive.after_record"])
        self.assertTrue(res["remote_removed"])
        self.assertFalse(os.path.exists(folder))
        self.assertEqual(os.listdir(conf_dir), ["rclone.conf"])     # no configuration copy left

    def test_a_non_empty_probe_folder_is_refused_and_untouched(self):
        _, conf = self.rclone_local()
        folder = os.path.join(self.tmp, "remote-folder")
        os.mkdir(folder)
        with open(os.path.join(folder, "owner-file.txt"), "w") as f:
            f.write("not the probe's")
        res, code = self.go("--remote", "loc:", "--backend", "local", "--folder", folder, "--config", conf)
        self.assertEqual((res["outcome"], code), ("error", 2))
        self.assertIn("probe_folder_not_empty", res["reasons"])
        self.assertEqual(os.listdir(folder), ["owner-file.txt"])

    def test_a_changed_restored_row_fails_and_keeps_the_remote(self):
        _, conf = self.rclone_local()
        folder = os.path.join(self.tmp, "remote-folder")
        orig = p13.archive.test_restore

        def tampered(v, *, scratch_conninfo, pg_bin):
            report = orig(v, scratch_conninfo=scratch_conninfo, pg_bin=pg_bin)
            with p13.psycopg.connect(scratch_conninfo, autocommit=True) as c:
                c.execute("UPDATE canonical.event SET payload_bytes = payload_bytes + 1"
                          " WHERE revision_id = (SELECT min(revision_id) FROM canonical.event)")
            return report
        p13.archive.test_restore = tampered
        try:
            res, code = self.go("--remote", "loc:", "--backend", "local", "--folder", folder, "--config", conf)
        finally:
            p13.archive.test_restore = orig
        self.assertEqual((res["outcome"], code), ("fail", 1))
        self.assertEqual(res["record_for_record"]["differing_tables"], ["event"])
        self.assertIn("record_for_record", res["reasons"])
        self.assertFalse(res["remote_removed"])
        self.assertEqual(len([n for n in os.listdir(folder) if n.endswith(".upmsarc")]), 1)

    def test_an_existing_workdir_is_refused(self):
        os.mkdir(self.work)
        res, code = self.go("--local-target", self.tmp)
        self.assertEqual(code, 2)
        self.assertIn("error_SystemExit", res["reasons"])
        self.assertTrue(os.path.isdir(self.work))


if __name__ == "__main__":
    unittest.main()
