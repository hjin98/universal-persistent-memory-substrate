"""Run the L0 entry with the committed host binding and no live policy probes."""

from contextlib import chdir, nullcontext, redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import runpy
import sys
import unittest
from unittest.mock import patch

from tests import FIXTURE_ROOT, test_gateb_adapter
from upms import gateb_entry, gateb_host, gateb_protocol


KIT = Path(__file__).resolve().parents[1] / "ops-draft/upms-l0-qualify.py"
BOOT = "ab8ef826-4299-4675-964f-d06479b9b09b"
SWAP_HEADER = "Filename\tType\tSize\tUsed\tPriority\n"
INPUTS = {
    "proc/swaps": SWAP_HEADER,
    "proc/sys/kernel/random/boot_id": BOOT + "\n",
    "proc/sys/kernel/core_pattern": "core\n",
    "sys/power/resume": "0:0\n",
    "sys/power/state": "freeze mem\n",
    "sys/power/disk": "[platform] shutdown reboot suspend test_resume\n",
    "sys/kernel/kexec_crash_loaded": "0\n",
}
PROBES = {"swap", "resume", "hibernation", "crash_kernel", "core_pattern", "dumpable", "core_limit"}


class L0Kit(unittest.TestCase):
    def setUp(self):
        self.assertEqual(gateb_entry._paths().proc, FIXTURE_ROOT / "proc")
        for relative, value in INPUTS.items():
            self.put(relative, value)
        self.out = FIXTURE_ROOT / "l0-evidence"
        self.out.mkdir(exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        if (FIXTURE_ROOT / "violations").exists():
            raise AssertionError("fixture sentinel reported a real-host probe")
        print("Fixture sentinel: zero real-host probes")

    def put(self, relative, value):
        path = FIXTURE_ROOT / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        if value is None:
            path.unlink()
        else:
            path.write_text(value)

    def run_sample(self, *, exit_code, dumpable=0, limits=(0, 0), boot_ids=None):
        before = set(self.out.iterdir())
        printed = StringIO()
        open_path = Path.open

        def fixture_open(path, *args, **kwargs):
            # The committed sentinel covers the protected Gate B paths. Cover
            # this entry's additional proc and sys reads in the same log.
            if any(path.is_relative_to(prefix) for prefix in ("/proc", "/sys")):
                with open_path(FIXTURE_ROOT / "violations", "a") as log:
                    log.write(f"L0 attempted a real policy read: {path}\n")
                self.fail("L0 attempted a real policy read")
            return open_path(path, *args, **kwargs)

        def read_limit(which):
            self.assertEqual(which, gateb_host.resource.RLIMIT_CORE)
            return limits

        def process_dumpability(operation, *_args):
            self.assertIn(operation, (3, 4))
            return dumpable if operation == 3 else 0

        def read_text(path, *args, **kwargs):
            self.assertEqual(path, FIXTURE_ROOT / "proc/sys/kernel/random/boot_id")
            return next(boot_ids)

        boot_change = patch.object(Path, "read_text", read_text) if boot_ids is not None else nullcontext()
        with chdir(self.out), redirect_stdout(printed), patch.object(sys, "argv", [str(KIT)]), \
                patch.object(Path, "open", fixture_open), \
                patch.object(gateb_host.resource, "setrlimit") as set_limit, \
                patch.object(gateb_host.resource, "getrlimit", side_effect=read_limit), \
                patch.object(gateb_host.ctypes, "CDLL") as library, boot_change:
            library.return_value.prctl.side_effect = process_dumpability
            with self.assertRaises(SystemExit) as stopped:
                runpy.run_path(str(KIT), run_name="__main__")
        self.assertEqual(stopped.exception.code, exit_code)
        set_limit.assert_called_once_with(gateb_host.resource.RLIMIT_CORE, (0, 0))
        self.assertEqual([call.args[0] for call in library.return_value.prctl.call_args_list], [4, 3])
        after = set(self.out.iterdir())
        record_file, = after - before
        self.assertEqual(record_file.stat().st_mode & 0o777, 0o600)
        raw = record_file.read_bytes()
        stamp, payload = raw.split(b"\n", 1)
        self.assertEqual(stamp.decode(), "SHA256 " + sha256(payload).hexdigest())
        self.assertEqual(printed.getvalue(), raw.decode() + f"Saved {record_file.name}\n")
        record = json.loads(payload)
        self.assertEqual(record["kit_sha256"], sha256(KIT.read_bytes()).hexdigest())
        sampler = Path(gateb_host.__file__)
        self.assertEqual(record["sampler_sha256"], sha256(sampler.read_bytes()).hexdigest())
        self.assertEqual(record["w23a_live_refusal"], "NOT_RUN")
        self.assertEqual(record["source"], "fixture")
        self.assertEqual(set(record["policy"]), PROBES)
        return record

    def test_clean_and_saved_record(self):
        record = self.run_sample(exit_code=0)
        self.assertEqual(record["sample_result"], "OK")
        self.assertEqual((record["boot_id_before"], record["boot_id_after"]), (BOOT, BOOT))
        self.assertEqual(set(record["policy"].values()), {"OK"})
        self.assertLessEqual(record["started_utc"], record["finished_utc"])

    def test_missing_or_changed_boot_holds_a_clean_sample(self):
        for after in ("invalid", "9d40ab79-3867-4b52-8d44-bb04f2249792"):
            with self.subTest(after=after):
                record = self.run_sample(exit_code=1, boot_ids=iter((BOOT, after)))
                self.assertEqual(record["sample_result"], "HOLD")
                self.assertEqual(set(record["policy"].values()), {"OK"})

    def test_independent_observations_reach_the_shipped_supervisor_guard(self):
        fixture = test_gateb_adapter.AdapterFixture()
        self.addCleanup(fixture.doCleanups)
        fixture.setUp()
        fixture.connect()
        fixture.enrolled()
        start = fixture.store_snapshot()

        def plan(record):
            fixture.policy = tuple(gateb_host.Status(record["policy"][name])
                                   for name in gateb_entry._POLICY_PROBES)
            return fixture.plan(gateb_protocol.Action.PREPARE)

        cases = (
            ("swap", "proc/swaps", SWAP_HEADER + "/swapfile file 1024 0 -2\n", "VIOLATION"),
            ("resume", "sys/power/resume", "8:9\n", "VIOLATION"),
            ("hibernation", "sys/power/state", "freeze mem disk\n", "VIOLATION"),
            ("crash_kernel", "sys/kernel/kexec_crash_loaded", "1\n", "VIOLATION"),
            ("core_pattern", "proc/sys/kernel/core_pattern", "|/bin/false\n", "VIOLATION"),
            ("core_pattern", "proc/sys/kernel/core_pattern", "@/run/core.sock\n", "VIOLATION"),
            ("core_pattern", "proc/sys/kernel/core_pattern", None, "UNKNOWN"),
            ("dumpable", None, {"dumpable": 1}, "VIOLATION"),
            ("core_limit", None, {"limits": (0, 1024)}, "VIOLATION"),
            ("core_limit", None, {"limits": (1024, 1024)}, "VIOLATION"),
        )
        clean = self.run_sample(exit_code=0)
        self.assertIs(plan(clean).step.operation, gateb_protocol.Operation.PREPARED)
        for probe, relative, value, expected in cases:
            with self.subTest(probe=probe, value=value):
                if relative is not None:
                    self.put(relative, value)
                try:
                    record = self.run_sample(exit_code=1, **(value if relative is None else {}))
                    self.assertEqual(record["sample_result"], "HOLD")
                    self.assertEqual({name: status for name, status in record["policy"].items()
                                      if status != "OK"}, {probe: expected})
                    with self.assertRaisesRegex(gateb_protocol.Refused,
                                                "^current_clean_policy_sample_required$"):
                        plan(record)
                    self.assertEqual(fixture.store_snapshot(), start)
                finally:
                    if relative is not None:
                        self.put(relative, INPUTS[relative])
        self.assertIs(plan(self.run_sample(exit_code=0)).step.operation, gateb_protocol.Operation.PREPARED)
