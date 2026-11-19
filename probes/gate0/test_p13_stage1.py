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
import signal
import stat
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("p13", os.path.join(HERE, "p13_stage1_round_trip.py"))
p13 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p13)

SMALL = ["--events", "120", "--payload-bytes", str(12 << 20), "--tagged", "8"]
PG_BIN = os.environ.get("UPMS_PG_BIN") or os.path.join(HERE, "..", "..", ".dev", "env", "bin")
TIMED = ["archive.build", "target.put", "target.verify", "target.move", "discover.fetch", "discover.total",
         "test_restore", "generate.bulk", "digest.live", "digest.restored"]


@contextlib.contextmanager
def patched(obj, name, value):
    orig = getattr(obj, name)
    setattr(obj, name, value)
    try:
        yield orig
    finally:
        setattr(obj, name, orig)


class Stage1(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="p13t")
        self.work = os.path.join(self.tmp, "work")
        self.folder = os.path.join(self.tmp, "remote-folder")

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
        self.conf_dir = os.path.join(self.tmp, "conf")
        os.mkdir(self.conf_dir, 0o700)
        self.conf = os.path.join(self.conf_dir, "rclone.conf")
        with open(self.conf, "w") as f:
            f.write("[loc]\ntype = local\n")
        os.chmod(self.conf, 0o600)
        return ["--remote", "loc:", "--backend", "local", "--folder", self.folder, "--config", self.conf]

    def archives(self):
        return [n for n in os.listdir(self.folder) if n.endswith(".upmsarc")] if os.path.isdir(self.folder) else []

    def assert_copy_removed(self, res):
        self.assertTrue(res["cleanup"]["config_copy_removed"])
        self.assertEqual(os.listdir(self.conf_dir), ["rclone.conf"])

    # ------------------------------------------------------------ passes

    def test_local_target_passes_every_check(self):
        target = os.path.join(self.tmp, "target")
        os.mkdir(target, 0o700)
        res, code = self.go("--local-target", target)
        self.assertEqual((res["outcome"], code, res["reasons"]), ("pass", 0, []))
        self.assertTrue(all(res["checks"].values()))
        self.assertEqual(res["test_restore"]["payloads"]["referenced"], 120)
        self.assertEqual(res["record_for_record"]["live_tables_not_in_archive"], [])
        self.assertTrue(res["cleanup"]["cluster_stopped"])
        # A local target is never removed by the probe, so its kit stays (F-P13S1R-03).
        self.assertTrue(res["cleanup"]["probe_kit_retained"])
        self.assertEqual(res["cleanup"]["work"], "removed_except_retained")
        self.assertEqual(os.listdir(self.work), ["retained"])

    def test_rclone_remote_publishes_in_order_and_is_removed_after(self):
        res, code = self.go(*self.rclone_local())
        self.assertEqual((res["outcome"], code), ("pass", 0))
        self.assertEqual(res["publication"]["sequence"], p13.EXPECTED_SEQUENCE)
        self.assertEqual(res["cleanup"]["remote"], "removed")
        self.assertFalse(os.path.exists(self.folder))
        self.assertFalse(res["cleanup"]["probe_kit_retained"])
        self.assertEqual(res["cleanup"]["work"], "removed")
        self.assertFalse(os.path.exists(self.work))
        self.assert_copy_removed(res)
        for name in TIMED:                                    # F-P13S1R-01
            self.assertIn(name, res["times_s"]["spans"])
        self.assertEqual(p13.publication_sequence(res["times_s"]["events"]), p13.EXPECTED_SEQUENCE)

    # ------------------------------------------------------------ F-P13S1-01

    def test_an_exception_in_the_first_listing_never_purges(self):
        args = self.rclone_local()
        os.mkdir(self.folder)
        with open(os.path.join(self.folder, "owner-file.txt"), "w") as f:
            f.write("not the probe's")
        orig = p13.rclone_run

        def timeout(snap, *a, timeout):
            if a[0] == "lsf":
                raise subprocess.TimeoutExpired("rclone", timeout)
            return orig(snap, *a, timeout=timeout)
        with patched(p13, "rclone_run", timeout):
            res, code = self.go(*args)
        self.assertEqual((res["outcome"], code), ("error", 2))
        self.assertEqual(res["cleanup"]["remote"], "untouched")
        self.assertEqual(os.listdir(self.folder), ["owner-file.txt"])
        self.assert_copy_removed(res)

    def test_a_non_empty_probe_folder_is_refused_and_untouched(self):
        args = self.rclone_local()
        os.mkdir(self.folder)
        with open(os.path.join(self.folder, "owner-file.txt"), "w") as f:
            f.write("not the probe's")
        res, code = self.go(*args)
        self.assertEqual((res["outcome"], code), ("error", 2))
        self.assertIn("probe_folder_not_empty", res["reasons"])
        self.assertEqual(os.listdir(self.folder), ["owner-file.txt"])
        self.assert_copy_removed(res)

    def test_an_interrupt_after_publication_keeps_the_archive_and_the_kit(self):
        args = self.rclone_local()

        def boom(*a, **k):
            raise KeyboardInterrupt
        with patched(p13.backup, "discover", boom):
            res, code = self.go(*args)
        self.assertEqual((res["outcome"], code), ("error", 2))
        self.assertEqual(res["cleanup"]["remote"], "kept")
        self.assertEqual(len(self.archives()), 1)
        kit = os.path.join(self.work, "retained", "probe-kit.txt")
        self.assertEqual(stat.S_IMODE(os.stat(kit).st_mode), 0o600)
        self.assertEqual(res["cleanup"]["work"], "removed_except_retained")
        self.assertEqual(os.listdir(self.work), ["retained"])
        self.assert_copy_removed(res)
        # The retained kit opens the kept archive: full validation decrypts it (F-P13S1R-03).
        with open(kit) as f:
            kitobj = p13.archive.Kit.parse(f.read())
        path = os.path.join(self.folder, self.archives()[0])
        v = p13.archive.validate(path, kitobj, os.path.join(self.tmp, "reopen"), pg_bin=PG_BIN)
        self.assertEqual(v.manifest["payloads"], 120)
        self.assertIn("target.put", res["times_s"]["spans"])          # F-P13S1R-01

    def test_a_failed_check_keeps_the_remote(self):
        args = self.rclone_local()
        orig = p13.archive.test_restore

        def tampered(v, *, scratch_conninfo, pg_bin):
            report = orig(v, scratch_conninfo=scratch_conninfo, pg_bin=pg_bin)
            with p13.psycopg.connect(scratch_conninfo, autocommit=True) as c:
                c.execute("UPDATE canonical.event SET payload_bytes = payload_bytes + 1"
                          " WHERE revision_id = (SELECT min(revision_id) FROM canonical.event)")
            return report
        with patched(p13.archive, "test_restore", tampered):
            res, code = self.go(*args)
        self.assertEqual((res["outcome"], code), ("fail", 1))
        self.assertEqual(res["record_for_record"]["differing_tables"], ["event"])
        self.assertEqual(res["cleanup"]["remote"], "kept")
        self.assertEqual(len(self.archives()), 1)
        self.assertTrue(res["cleanup"]["probe_kit_retained"])

    # ------------------------------------------------------------ F-P13S1-02

    def test_a_purge_timeout_still_removes_the_copy_and_the_work(self):
        args = self.rclone_local()
        orig = p13.rclone_run

        def timeout(snap, *a, timeout):
            if a[0] == "purge":
                raise subprocess.TimeoutExpired("rclone", timeout)
            return orig(snap, *a, timeout=timeout)
        with patched(p13, "rclone_run", timeout):
            res, code = self.go(*args)
        self.assertEqual((res["outcome"], code), ("pass", 0))
        self.assertEqual(res["cleanup"]["remote"], "error_TimeoutExpired")
        self.assertTrue(res["cleanup"]["probe_kit_retained"])          # the archive may remain
        self.assertEqual(res["cleanup"]["work"], "removed_except_retained")
        self.assert_copy_removed(res)

    # ------------------------------------------------------------ F-P13S1-03

    def test_a_repointed_original_after_admission_does_not_move_the_run(self):
        args = self.rclone_local()
        orig = p13.generate

        def generate_then_repoint(env, a, clock):
            out = orig(env, a, clock)
            with open(self.conf, "w") as f:               # the owner's file changes meaning mid-run
                f.write("[loc]\ntype = alias\nremote = nowhere:\n")
            return out
        with patched(p13, "generate", generate_then_repoint):
            res, code = self.go(*args)
        self.assertEqual((res["outcome"], code), ("pass", 0))
        self.assertEqual(res["cleanup"]["remote"], "removed")

    # ------------------------------------------------------------ F-P13S1-04

    def test_a_table_missing_from_the_manifest_fails(self):
        for drop in (["permission_revision"], None):
            with self.subTest(drop=drop):
                self.tearDown()
                self.setUp()
                args = self.rclone_local()
                orig = p13.backup.discover

                def discover(*a, **k):
                    best, seen = orig(*a, **k)
                    rc = best.validated.manifest["row_counts"]
                    for t in (drop if drop is not None else list(rc)):
                        rc.pop(t)
                    return best, seen
                with patched(p13.backup, "discover", discover):
                    res, code = self.go(*args)
                self.assertEqual((res["outcome"], code), ("fail", 1))
                self.assertFalse(res["checks"]["table_population"])
                self.assertFalse(res["checks"]["record_for_record"])

    # ------------------------------------------------------------ F-P13S1-05

    def test_the_sequence_is_read_in_occurrence_order(self):
        seq = ["archive.after_pin", "archive.after_partial", "archive.after_move", "archive.after_verify",
               "archive.after_record"]
        self.assertNotEqual(p13.publication_sequence(seq), p13.EXPECTED_SEQUENCE)
        self.assertNotEqual(p13.publication_sequence(p13.EXPECTED_SEQUENCE + ["archive.after_move"]),
                            p13.EXPECTED_SEQUENCE)
        self.assertEqual(p13.publication_sequence(["x", *p13.EXPECTED_SEQUENCE]), p13.EXPECTED_SEQUENCE)

    # ------------------------------------------------------------ F-P13S1-07

    def test_a_setup_failure_after_the_cluster_started_stops_it(self):
        target = os.path.join(self.tmp, "target")
        os.mkdir(target, 0o700)

        def fail(*a, **k):
            raise RuntimeError("migration")
        with patched(p13.migrate, "migrate", fail):
            res, code = self.go("--local-target", target)
        self.assertEqual(code, 2)
        self.assertTrue(res["cleanup"]["cluster_stopped"])
        self.assertEqual(res["cleanup"]["work"], "removed")

    def test_f_p13s1r_02_a_signal_while_postgresql_starts_still_stops_it(self):
        target = os.path.join(self.tmp, "target")
        os.mkdir(target, 0o700)
        orig = p13.start_cluster

        def started_then_signalled(cl):
            orig(cl)
            raise SystemExit(128 + signal.SIGTERM)       # after launch, before registration could matter
        with patched(p13, "start_cluster", started_then_signalled):
            res, code = self.go("--local-target", target)
        self.assertEqual(code, 2)
        self.assertTrue(res["cleanup"]["cluster_stopped"])
        self.assertEqual(res["cleanup"]["work"], "removed")

    def test_f_p13s1r_04_a_signal_during_cleanup_is_held_until_it_ends(self):
        args = self.rclone_local()
        orig = p13.stop_cluster

        def signalled(cl):
            os.kill(os.getpid(), signal.SIGTERM)          # arrives between cleanup steps
            return orig(cl)
        with patched(p13, "stop_cluster", signalled):
            res, code = self.go(*args)
        self.assertEqual(code, 2)                          # delivered once the cleanup ended
        self.assertIn("error_SystemExit", res["reasons"])
        self.assertEqual(res["cleanup"]["remote"], "removed")
        self.assertEqual(res["cleanup"]["work"], "removed")
        self.assert_copy_removed(res)

    # ------------------------------------------------------------ F-P13S1-08

    def test_an_extra_rejected_candidate_fails(self):
        args = self.rclone_local()
        orig = p13.backup.discover

        def discover(*a, **k):
            best, seen = orig(*a, **k)
            return best, seen + [p13.backup.Discovered("extra", None, "archive_signature_invalid")]
        with patched(p13.backup, "discover", discover):
            res, _ = self.go(*args)
        self.assertEqual(res["outcome"], "fail")
        self.assertFalse(res["checks"]["discovery_exactly_one"])

    def test_a_build_beyond_the_pin_bound_fails(self):
        target = os.path.join(self.tmp, "target")
        os.mkdir(target, 0o700)
        with patched(p13.archive, "PIN_SECONDS", -1):    # the writer's own pin keeps its default
            res, _ = self.go("--local-target", target)
        self.assertEqual(res["outcome"], "fail")
        self.assertFalse(res["checks"]["build_within_pin_bound"])

    def test_an_existing_workdir_is_refused(self):
        os.mkdir(self.work)
        res, code = self.go("--local-target", self.tmp)
        self.assertEqual(code, 2)
        self.assertIn("error_SystemExit", res["reasons"])
        self.assertTrue(os.path.isdir(self.work))


if __name__ == "__main__":
    unittest.main()
