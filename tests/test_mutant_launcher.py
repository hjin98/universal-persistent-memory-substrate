"""The mutant campaign's launcher reports its children's outcomes (F-S16CM6-09, F-S16CM7-09): it exits 0
only for two passing campaigns whose result was published. Run with a stub driver."""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

LAUNCHER = Path(__file__).parent / "mutant_campaign" / "closure_launch.sh"
DRIVER = """import os, sys
from pathlib import Path
code, status = os.environ["UPMS_SELECT"].split(":")
if status:
    Path(sys.argv[1] + ".status").write_text(status + "\\n")
raise SystemExit(int(code))
"""


class Launcher(unittest.TestCase):
    def setUp(self):
        held = tempfile.TemporaryDirectory(prefix="uml")
        self.addCleanup(held.cleanup)
        self.root = Path(held.name)
        (self.root / "driver.py").write_text(DRIVER)
        (self.root / "tree" / "out").mkdir(parents=True)
        (self.root / "bin").mkdir()
        (self.root / "bin" / "python").symlink_to(sys.executable)
        self.logs = self.root / "logs"

    def launch(self, a="0:PASS", b="0:PASS", **env):
        env = {"R": str(self.root), "E": str(self.root), "L": str(self.logs), "TREE": str(self.root / "tree"),
               "DRIVER": str(self.root / "driver.py"), "CAMPAIGN": "c", "OUT_DIR": "out", "WRAP": "",
               "UPMS_EXPECT_HEAD": "fixture", "A_SELECT": a, "B_SELECT": b, **env}
        done = subprocess.run(["bash", str(LAUNCHER)], env={**os.environ, **env}, capture_output=True, text=True, timeout=60)
        path = self.logs / "c.DONE"
        return done.returncode, path.read_text().splitlines() if path.is_file() else None

    def test_only_two_published_passes_exit_zero(self):
        self.assertEqual(self.launch(), (0, ["cs exit 0 status PASS", "ct exit 0 status PASS", "aggregate PASS"]))
        for a, b in (("1:FAIL", "0:PASS"), ("0:PASS", "1:FAIL"), ("2:FAIL", "0:PASS"), ("0:PASS", "3:"),
                     ("0:FAIL", "0:PASS")):
            with self.subTest(a=a, b=b):
                for path in (self.root / "tree" / "out").iterdir():
                    path.unlink()
                code, lines = self.launch(a, b)
                self.assertEqual((code, lines[-1]), (1, "aggregate FAIL"))

    def test_invalid_input_is_not_a_pass(self):
        self.assertEqual(self.launch(UPMS_EXPECT_HEAD=""), (2, ["UPMS_EXPECT_HEAD unset", "aggregate FAIL"]))
        self.assertEqual(self.launch(TREE=str(self.root / "absent")), (2, ["no work tree", "aggregate FAIL"]))

    def test_a_result_that_cannot_be_published_is_not_a_pass(self):
        (self.logs / "c.DONE.tmp").mkdir(parents=True)         # neither removable by rm -f nor writable
        self.assertEqual(self.launch(), (3, None))


if __name__ == "__main__":
    unittest.main()
