"""Run the L0 entry with the committed host binding and no live policy probes."""

from contextlib import chdir, nullcontext, redirect_stderr, redirect_stdout
from hashlib import sha256
from io import StringIO
import json
import os
from pathlib import Path
import runpy
import stat
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from tests import FIXTURE_ROOT, test_gateb_adapter
from upms import gateb_entry, gateb_host, gateb_protocol


KIT = Path(__file__).resolve().parents[1] / "ops-draft/upms-l0-qualify.py"
OWNER_TOOL = KIT.with_name("upms-luks.sh")
BOOT = "ab8ef826-4299-4675-964f-d06479b9b09b"
SWAP_HEADER = "Filename\tType\tSize\tUsed\tPriority\n"
INPUTS = {
    "proc/swaps": SWAP_HEADER,
    "proc/sys/kernel/random/boot_id": BOOT + "\n",
    "proc/sys/kernel/hostname": "gate-b-fixture\n",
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
        open_path = Path.open

        def fixture_open(path, *args, **kwargs):
            # The shared sentinel guards Gate B paths. Also guard policy files.
            if any(path.is_relative_to(prefix) for prefix in ("/proc", "/sys")):
                with open_path(FIXTURE_ROOT / "violations", "a") as log:
                    log.write(f"L0 attempted a real policy read: {path}\n")
                self.fail("L0 attempted a real policy read")
            return open_path(path, *args, **kwargs)

        self.enterContext(patch.object(Path, "open", fixture_open))

    @classmethod
    def tearDownClass(cls):
        if (FIXTURE_ROOT / "violations").exists():
            raise AssertionError("fixture sentinel reported a real-host probe")
        print("Fixture sentinel: zero real-host probes")

    def put(self, relative, value):
        path = FIXTURE_ROOT / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        if value is None:
            path.unlink(missing_ok=True)
        else:
            path.write_text(value)

    def run_entry(self, exit_code):
        with patch.object(sys, "argv", [str(KIT)]), patch.object(sys, "path", list(sys.path)):
            with self.assertRaises(SystemExit) as stopped:
                runpy.run_path(str(KIT), run_name="__main__")
        self.assertEqual(stopped.exception.code, exit_code)

    def run_sample(self, *, exit_code, dumpable=0, limits=(0, 0), boot_ids=None,
                   protect_result=0):
        before = set(self.out.iterdir())
        printed = StringIO()
        synced = []
        fsync = os.fsync

        def sync(fd):
            info = os.fstat(fd)
            synced.append((stat.S_IFMT(info.st_mode), info.st_dev, info.st_ino))
            fsync(fd)

        def read_limit(which):
            self.assertEqual(which, gateb_host.resource.RLIMIT_CORE)
            return limits

        def process_dumpability(operation, *_args):
            self.assertIn(operation, (3, 4))
            return dumpable if operation == 3 else protect_result

        def read_text(path, *args, **kwargs):
            self.assertEqual(path, FIXTURE_ROOT / "proc/sys/kernel/random/boot_id")
            return next(boot_ids)

        boot_change = patch.object(Path, "read_text", read_text) if boot_ids is not None else nullcontext()
        with chdir(self.out), redirect_stdout(printed), patch.object(os, "fsync", side_effect=sync), \
                patch.object(gateb_host.resource, "setrlimit") as set_limit, \
                patch.object(gateb_host.resource, "getrlimit", side_effect=read_limit), \
                patch.object(gateb_host.ctypes, "CDLL") as library, boot_change:
            library.return_value.prctl.side_effect = process_dumpability
            self.run_entry(exit_code)
        set_limit.assert_called_once_with(gateb_host.resource.RLIMIT_CORE, (0, 0))
        self.assertEqual([call.args[0] for call in library.return_value.prctl.call_args_list], [4, 3])
        after = set(self.out.iterdir())
        record_file, = after - before
        file_info = record_file.stat()
        dir_info = self.out.stat()
        self.assertEqual(file_info.st_mode & 0o777, 0o600)
        self.assertEqual(synced, [(stat.S_IFREG, file_info.st_dev, file_info.st_ino),
                                  (stat.S_IFDIR, dir_info.st_dev, dir_info.st_ino)])
        raw = record_file.read_bytes()
        stamp, payload = raw.split(b"\n", 1)
        self.assertEqual(stamp.decode(), "SHA256 " + sha256(payload).hexdigest())
        self.assertEqual(printed.getvalue(), raw.decode() + f"Saved {record_file.name}\n")
        record = json.loads(payload)
        self.assertEqual(record["kit_sha256"], sha256(KIT.read_bytes()).hexdigest())
        sampler = Path(gateb_host.__file__)
        self.assertEqual(record["sampler_sha256"], sha256(sampler.read_bytes()).hexdigest())
        entry = Path(gateb_entry.__file__)
        self.assertEqual(record["entry_sha256"], sha256(entry.read_bytes()).hexdigest())
        self.assertEqual(record["w23a_live_refusal"], "NOT_RUN")
        self.assertEqual(record["source"], "fixture")
        return record

    def test_clean_and_saved_record(self):
        record = self.run_sample(exit_code=0)
        self.assertEqual(record["schema"], "upms-gate-b-l0-sample-2")
        self.assertEqual(record["sample_result"], "OK")
        self.assertEqual(record["host_id"], "gate-b-fixture")
        self.assertEqual(record["raw_readings"], {"/" + path: INPUTS[path] for path in (
            "sys/power/state", "sys/power/disk", "sys/power/resume",
            "sys/kernel/kexec_crash_loaded", "proc/sys/kernel/core_pattern")})
        self.assertEqual(set(record["policy"]), PROBES)
        self.assertEqual((record["boot_id_before"], record["boot_id_after"]), (BOOT, BOOT))
        self.assertEqual(set(record["policy"].values()), {"OK"})
        self.assertLessEqual(record["started_utc"], record["finished_utc"])

    def test_protection_error_holds_even_with_all_probes_ok(self):
        record = self.run_sample(exit_code=1, protect_result=-1)
        self.assertEqual(record["sample_result"], "HOLD")
        self.assertIn("cannot disable sampler dumpability", record["sampler_process_protection_error"])
        self.assertEqual(set(record["policy"].values()), {"OK"})

    def test_wrong_probe_set_holds_even_with_all_values_ok(self):
        sample_memory_policy = gateb_host.sample_memory_policy

        def wrong_probes(paths):
            probes = sample_memory_policy(paths)
            probes["unrecognized"] = probes.pop("swap")
            return probes

        with patch.object(gateb_host, "sample_memory_policy", side_effect=wrong_probes):
            record = self.run_sample(exit_code=1)
        self.assertEqual(record["sample_result"], "HOLD")
        self.assertEqual(set(record["policy"]), PROBES - {"swap"} | {"unrecognized"})
        self.assertEqual(set(record["policy"].values()), {"OK"})

    def test_missing_host_id_holds(self):
        self.put("proc/sys/kernel/hostname", None)
        record = self.run_sample(exit_code=1)
        self.assertIsNone(record["host_id"])
        self.assertEqual(record["sample_result"], "HOLD")

    def check_refusal(self, *, uid, directory, reason):
        before = set(self.out.iterdir())
        printed, errors = StringIO(), StringIO()
        with patch.object(os, "geteuid", return_value=uid), \
                patch.object(Path, "cwd", return_value=directory), \
                patch.object(gateb_entry, "_paths",
                             side_effect=AssertionError("refused entry reached sampler binding")) as paths, \
                redirect_stdout(printed), redirect_stderr(errors):
            self.run_entry(2)
        paths.assert_not_called()
        self.assertIn(reason, errors.getvalue())
        self.assertEqual(printed.getvalue(), "")
        self.assertEqual(set(self.out.iterdir()), before)

    def test_root_refused_before_sampling(self):
        self.check_refusal(uid=0, directory=self.out, reason="normal account")

    def test_protected_and_repository_directories_refused_before_sampling(self):
        checkout = self.out / "checkout"
        checkout.mkdir(exist_ok=True)
        (checkout / ".git").mkdir(exist_ok=True)
        (checkout / ".git/HEAD").write_text("ref: refs/heads/fixture\n")
        worktree = self.out / "worktree"
        (worktree / "child").mkdir(parents=True, exist_ok=True)
        (worktree / ".git").write_text("gitdir: fixture\n")
        for directory in (Path("/etc/upms-luks.d"), Path("/run/upms-luks/sub"),
                          Path("/mnt/upms"), Path("/var/lib/upms-luks/sub"),
                          checkout, worktree / "child"):
            with self.subTest(directory=directory):
                self.check_refusal(uid=1000, directory=directory, reason="outside Git and Gate B paths")

    def test_unexpected_error_is_incomplete(self):
        before = set(self.out.iterdir())
        printed, errors = StringIO(), StringIO()
        with chdir(self.out), redirect_stdout(printed), redirect_stderr(errors), \
                patch.object(gateb_entry, "_paths", side_effect=RuntimeError("fixture failure")):
            self.run_entry(2)
        self.assertEqual(printed.getvalue(), "")
        self.assertIn("L0 sample incomplete (fixture failure)", errors.getvalue())
        self.assertEqual(set(self.out.iterdir()), before)

    def test_directory_sync_failure_has_no_saved_marker(self):
        printed, errors = StringIO(), StringIO()
        fsync = os.fsync

        def fail_directory_sync(fd):
            if stat.S_ISDIR(os.fstat(fd).st_mode):
                raise OSError("fixture directory sync failed")
            fsync(fd)

        with chdir(self.out), redirect_stdout(printed), redirect_stderr(errors), \
                patch.object(os, "fsync", side_effect=fail_directory_sync), \
                patch.object(gateb_host.resource, "setrlimit"), \
                patch.object(gateb_host.resource, "getrlimit", return_value=(0, 0)), \
                patch.object(gateb_host.ctypes, "CDLL") as library:
            library.return_value.prctl.return_value = 0
            self.run_entry(2)
        self.assertEqual(printed.getvalue(), "")
        self.assertIn("fixture directory sync failed", errors.getvalue())

    def test_owner_and_supervisor_policy_verdicts_on_shared_inputs(self):
        # Load the exact embedded Python with its command entry disabled.
        # Call only the predicate method with the same fixture paths.
        source = OWNER_TOOL.read_text().split("<<'PYTHON'\n", 1)[1].rsplit("\nPYTHON\n", 1)[0]
        namespace = {"__name__": "l0_fixture_owner_policy", "memory_policy": gateb_host.gateb_policy}
        with patch.object(sys, "argv", ["fixture", str(OWNER_TOOL), "--stub"]):
            exec(compile(source, str(OWNER_TOOL), "exec"), namespace)
        policy_failures = namespace["Tool"].policy_failures
        paths = gateb_entry._paths()
        owner = SimpleNamespace(root=FIXTURE_ROOT, sys=paths.sys)
        names = {"active swap": "swap", "resume device": "resume", "hibernation": "hibernation",
                 "crash kernel": "crash_kernel", "core pattern": "core_pattern"}

        def compare(changes):
            for relative, value in changes.items():
                self.put(relative, value)
            try:
                sample = gateb_host.sample_memory_policy(paths)
                supervisor = {probe for probe in names.values() if sample[probe] != gateb_host.Status.OK}
                return supervisor, {names[name] for name in policy_failures(owner)}
            finally:
                for relative in changes:
                    self.put(relative, INPUTS[relative])

        enabled = {"sys/power/state": "freeze mem disk\n",
                   "sys/power/disk": "[platform] shutdown reboot suspend test_resume \n"}
        cases = (
            ("no disk state", {"sys/power/disk": "[disabled]\n"}, set()),
            ("reviewer readings", enabled, {"hibernation"}),
            ("disabled mode", enabled | {"sys/power/disk": "[disabled]\n"}, set()),
            ("swap", {"proc/swaps": SWAP_HEADER + "/swapfile file 1024 0 -2\n"}, {"swap"}),
            ("resume", {"sys/power/resume": "8:9\n"}, {"resume"}),
            ("crash kernel", {"sys/kernel/kexec_crash_loaded": "1\n"}, {"crash_kernel"}),
            ("core pipe", {"proc/sys/kernel/core_pattern": "|/bin/false\n"}, {"core_pattern"}),
            ("core socket", {"proc/sys/kernel/core_pattern": "@/run/core.sock\n"}, {"core_pattern"}),
            ("missing core pattern", {"proc/sys/kernel/core_pattern": None}, {"core_pattern"}),
        )
        with patch.object(gateb_host.resource, "getrlimit", return_value=(0, 0)), \
                patch.object(gateb_host.ctypes, "CDLL") as library:
            library.return_value.prctl.return_value = 0
            for name, changes, expected in cases:
                with self.subTest(case=name):
                    self.assertEqual(compare(changes), (expected, expected))
            # N4 differential cases now share the supervisor's parser.
            with self.subTest(case="disabled mode with trailing space"):
                self.assertEqual(compare(enabled | {"sys/power/disk": "[disabled] \n"}),
                                 (set(), set()))
            with self.subTest(case="duplicate power state"):
                self.assertEqual(compare({"sys/power/state": "freeze mem mem\n"}),
                                 ({"hibernation"}, {"hibernation"}))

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
