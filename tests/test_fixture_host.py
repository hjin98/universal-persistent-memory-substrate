"""The fixture sentinel blocks host probes before the underlying call."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from . import FIXTURE_ROOT
from .fixture_host import ensure_bound, make_site
from .gateb_site.sitecustomize import _PROTECTED


class HostRootSentinel(unittest.TestCase):
    def test_package_binding_survives_foreign_working_directory(self):
        self.assertEqual(ensure_bound(), FIXTURE_ROOT)
        self.assertTrue(all(os.path.isabs(item) for item in os.environ["PYTHONPATH"].split(os.pathsep)))
        with tempfile.TemporaryDirectory(prefix="upms-sentinel-") as directory:
            code = """
import os, subprocess, sys
from tests import FIXTURE_ROOT
assert all(os.path.isabs(entry) for entry in os.environ["PYTHONPATH"].split(os.pathsep))
child = '''
import os, pathlib, shutil, sys
from upms import gateb_entry
assert gateb_entry._paths().run.parent == pathlib.Path(sys.argv[1])
assert shutil.rmtree.avoids_symlink_attacks
assert os.open in os.supports_dir_fd and os.stat in os.supports_fd
assert os.stat in os.supports_follow_symlinks
'''
subprocess.run([sys.executable, '-B', '-c', child, str(FIXTURE_ROOT)],
               cwd=sys.argv[1], check=True, timeout=10)
"""
            repository = Path(__file__).resolve().parents[1]
            result = subprocess.run([sys.executable, "-B", "-c", code, directory],
                                    cwd=repository, env={**os.environ, "PYTHONPATH": "src"},
                                    capture_output=True, text=True, timeout=15)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_child_without_upms_stays_alive_and_guarded(self):
        with tempfile.TemporaryDirectory(prefix="upms-sentinel-") as directory:
            root, site = make_site(directory)
            code = """
import os
try:
    os.statvfs('/mnt/upms/fixture-probe')
except AssertionError:
    pass
else:
    raise AssertionError('guard missing without upms')
"""
            result = subprocess.run([sys.executable, "-SB", "-c",
                                     "import sitecustomize\n" + code],
                                    cwd=directory, env={"PYTHONPATH": str(site)},
                                    capture_output=True, text=True, timeout=15)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((root / "violations").read_text(), "statvfs /mnt/upms\n")

    def test_protected_roots_are_blocked_in_a_child_with_a_stripped_environment(self):
        with tempfile.TemporaryDirectory(prefix="upms-sentinel-") as directory:
            root, site = make_site(directory)
            code = """
import os, sys
from upms import gateb_entry
assert os.fspath(gateb_entry._paths().run.parent) == sys.argv[1]
safe = os.path.join(sys.argv[1], 'safe')
for path in sys.argv[2:]:
    for probe, args in (
        (os.stat, (path,)), (os.lstat, (path,)), (os.open, (path, os.O_RDONLY)),
        (open, (path,)), (os.statvfs, (path,)),
        (os.listdir, (path,)), (os.scandir, (path,)), (os.chdir, (path,)),
        (os.mkdir, (path,)), (os.rmdir, (path,)), (os.remove, (path,)),
        (os.rename, (path, safe)), (os.rename, (safe, path)),
        (os.symlink, (path, safe)), (os.symlink, (safe, path)),
        (os.link, (path, safe)), (os.link, (safe, path)),
        (os.chmod, (path, 0o700)), (os.chown, (path, -1, -1)),
        (os.utime, (path,)), (os.truncate, (path, 0)),
    ):
        try:
            probe(*args)
        except AssertionError:
            continue
        raise RuntimeError('host access was not blocked')
"""
            source = Path(__file__).resolve().parents[1] / "src"
            env = {"PYTHONPATH": os.pathsep.join((str(site), str(source))), "PYTHONDONTWRITEBYTECODE": "1"}
            run = subprocess.run([sys.executable, "-B", "-c", code, str(root),
                                  *(path + "/fixture-probe" for path in _PROTECTED)],
                                 env=env, capture_output=True, text=True, timeout=15)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual((root / "violations").read_text().splitlines(),
                             [f"{operation} {path}" for path in _PROTECTED
                              for operation in ("stat", "lstat", "open", "open", "statvfs", "os.listdir",
                                                "os.scandir", "os.chdir", "os.mkdir", "os.rmdir",
                                                "os.remove", "os.rename", "os.rename", "os.symlink",
                                                "os.symlink", "os.link", "os.link", "os.chmod", "os.chown",
                                                "os.utime", "os.truncate")])
