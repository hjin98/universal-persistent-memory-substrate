"""Increment 16c-8d cases that need no database: process protections of every entry point."""
from __future__ import annotations

import os
import resource
import subprocess
import sys
import unittest

# The child replaces ``config.load``, the first read of the instance's configuration, keys and
# content in every entry point, with a probe that reads the live kernel state and exits.
PROBE = r"""
import ctypes, importlib, resource, sys
from upms import config

def first_read(*args, **kwargs):
    soft, hard = resource.getrlimit(resource.RLIMIT_CORE)
    dumpable = ctypes.CDLL(None).prctl(3, 0, 0, 0, 0)
    print(f"PROBE core={soft},{hard} dumpable={dumpable}", flush=True)
    raise SystemExit(7)

config.load = first_read
if sys.argv[1] == "control":
    first_read()
importlib.import_module(sys.argv[1]).main(sys.argv[2:])
"""

ENTRY_POINTS = {
    "upmsd": ("upms.daemon", ["--config", "unused.toml"]),
    "upms-worker": ("upms.worker", ["--config", "unused.toml", "--once"]),
    "upms-mcp": ("upms.mcp", ["--config", "unused.toml"]),
    "upms": ("upms.cli", ["--config", "unused.toml", "status"]),
}


def _allow_dumps():
    # Start each child with dumps enabled, so the entry point itself must turn them off.
    _, hard = resource.getrlimit(resource.RLIMIT_CORE)
    resource.setrlimit(resource.RLIMIT_CORE, (hard, hard))


class EntryPointDumps(unittest.TestCase):
    def probe(self, module, argv):
        env = {**os.environ, "ORT_DISABLE_TELEMETRY": "1", "PYTHONDONTWRITEBYTECODE": "1"}
        result = subprocess.run([sys.executable, "-c", PROBE, module, *argv], capture_output=True, text=True,
                                env=env, preexec_fn=_allow_dumps, timeout=120)
        lines = [line for line in result.stdout.splitlines() if line.startswith("PROBE ")]
        self.assertEqual(len(lines), 1, result.stdout + result.stderr)
        self.assertEqual(result.returncode, 7, result.stderr)
        return lines[0]

    def test_ENC_1_f_every_entry_point_is_undumpable_before_its_first_key_or_content(self):
        _, hard = resource.getrlimit(resource.RLIMIT_CORE)
        control = self.probe("control", [])
        # The positive control: without an entry point the child could dump.
        self.assertNotEqual(control, "PROBE core=0,0 dumpable=0")
        self.assertIn("dumpable=1", control)
        if hard != 0:
            self.assertNotIn("core=0,", control)
        for name, (module, argv) in ENTRY_POINTS.items():
            with self.subTest(process=name):
                self.assertEqual(self.probe(module, argv), "PROBE core=0,0 dumpable=0")


if __name__ == "__main__":
    unittest.main()
