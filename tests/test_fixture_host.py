"""The fixture sentinel blocks host probes before the underlying call."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import upms

from .fixture_host import make_site
from .gateb_site.sitecustomize import _PROTECTED


class HostRootSentinel(unittest.TestCase):
    def test_protected_roots_are_blocked_in_a_child_with_a_stripped_environment(self):
        with tempfile.TemporaryDirectory(prefix="upms-sentinel-") as directory:
            root, site = make_site(directory)
            code = """
import os, sys
from upms import gateb_entry
assert os.fspath(gateb_entry._paths().run.parent) == sys.argv[1]
for path in sys.argv[2:]:
    for probe in (os.stat, os.lstat, os.open, open):
        try:
            probe(path) if probe is not os.open else probe(path, os.O_RDONLY)
        except AssertionError:
            continue
        raise RuntimeError('host access was not blocked')
"""
            source = Path(upms.__file__).resolve().parents[1]
            env = {"PYTHONPATH": os.pathsep.join((str(site), str(source))), "PYTHONDONTWRITEBYTECODE": "1"}
            run = subprocess.run([sys.executable, "-B", "-c", code, str(root),
                                  *(path + "/fixture-probe" for path in _PROTECTED)],
                                 env=env, capture_output=True, text=True, timeout=15)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual((root / "violations").read_text().splitlines(),
                             [f"{operation} {path}" for path in _PROTECTED
                              for operation in ("stat", "lstat", "open", "open")])
