"""Offline cache bounds and production-distribution checks."""
import os
from pathlib import Path
from shutil import copy2, copytree
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import upms
from upms import config, crypto, daemon, segment_cache, worker
from upms.segment_cache import Copy, SegmentCache

from .key_cache_build import segments


class Cache(unittest.TestCase):
    def test_ENC1_byte_limit_and_idle_expiry(self):
        now = [0.0]
        with patch("upms.segment_cache.elapsed", lambda: now[0]), \
                patch("upms.segment_cache.threading.Timer") as timer:
            cache = SegmentCache(segment_cache.elapsed, 5)
            for identity in ("old", "kept"):
                cache.put(identity, Copy("scope", (), now[0], 3, ()), 0)
            cache.put("oversized", Copy("scope", (), now[0], 6, ()), 0)
            self.assertEqual(segments(cache), [{"segment_id": "kept", "bytes": 3, "unwrapped_at": 0.0}])
            delay, fire = timer.call_args.args
            self.assertTrue(0 < delay <= 60)
            now[0] = 60
            fire()
            self.assertEqual(cache._bytes, 0)
            self.assertEqual(segments(cache), [])

    def test_ENC1_profile_sets_plaintext_bytes_and_defaults_to_four_gib(self):
        options = {"tenant": "test", "data_dir": "/data", "socket": "/run/socket", "pg_socket_dir": "/run/pg",
                   "pg_bin": "/bin", "owner_dir": "/owner", "service_dir": "/service"}
        self.assertEqual(config.parse(config.render(**options)).segment_cache_bytes, 4 << 30)
        raw = config.render(**options, segment_cache_bytes=0)
        self.assertEqual(config.parse(raw).settings()["segment_cache_bytes"], 0)

    def test_S7_production_wheel_has_no_cache_introspection(self):
        project = Path(__file__).resolve().parents[1]
        with TemporaryDirectory(prefix="upms-prod-wheel-") as temp:
            stage = Path(temp)
            copy2(project / "pyproject.toml", stage)
            copy2(project / "LICENSE", stage)
            copytree(Path(upms.__file__).parent, stage / "src" / "upms",
                     ignore=lambda _directory, names: {"__pycache__"} & set(names))
            (stage / "tests").mkdir()
            copy2(project / "tests/key_cache_build.py", stage / "tests/key_cache_build.py")
            (stage / "tests/__init__.py").touch()
            subprocess.run([sys.executable, "-c", "import setuptools.build_meta as b; b.build_wheel('dist')"],
                           cwd=stage, env={**os.environ, "ORT_DISABLE_TELEMETRY": "1"},
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            wheel, = (stage / "dist").glob("*.whl")
            with ZipFile(wheel) as artifact:
                self.assertIn("upms/daemon.py", artifact.namelist())
                self.assertIn("upms/worker.py", artifact.namelist())
                self.assertFalse(any("key_cache_build" in name or name.startswith("tests/")
                                     for name in artifact.namelist()))
                for name in ("daemon", "worker", "crypto", "segment_cache"):
                    source = artifact.read(f"upms/{name}.py").decode()
                    self.assertNotIn("key_cache_build", source)
                    self.assertNotIn("op_key_cache_inspect", source)
        self.assertFalse(any("cache" in op and ("key" in op or "segment" in op) for op in daemon.OPERATIONS))
        for owner in (daemon.Connection, worker.Worker, crypto.KeyCache):
            self.assertNotIn("op_key_cache_inspect", vars(owner))


class ReviewTimers(unittest.TestCase):
    def test_F16C7_04_older_unwrap_finishing_later_moves_idle_timer(self):
        now = [50.0]
        with patch("upms.segment_cache.elapsed", lambda: now[0]), \
                patch("upms.segment_cache.threading.Timer") as timer:
            cache = SegmentCache(segment_cache.elapsed, 100)
            cache.put("first", Copy("scope", (), 1.0, 1, ()), 0)
            now[0] = 57.0
            cache.put("late", Copy("scope", (), 0.0, 1, ()), 0)
            delay, fire = timer.call_args.args
            self.assertTrue(0 < delay <= 3.0)        # sooner than the running timer's next look
            now[0] = 60.0
            fire()
            self.assertEqual(set(cache._entries), {"first"})

    def test_F16C7_06_observers_do_not_hide_overdue_residency(self):
        from upms.lexical import Lease
        from .key_cache_build import observe_worker

        now = [0.0]
        cache = SegmentCache(lambda: now[0], 100)
        cache.put("segment", Copy("scope", (), 0.0, 1, ()), 0)

        class Worker:
            clock = staticmethod(lambda: now[0])

            def _lease(self, unit=None, *, prior=None):
                return Lease(bytes(32), 60.0)

        worker = Worker()
        inspect = observe_worker(worker, lambda *_: ("segment", "fixture", 1))
        held = worker._lease()
        now[0] = 60.0
        self.assertEqual(len(segments(cache)), 1)
        self.assertEqual(len(inspect()), 1)
        del held
        self.assertEqual(inspect(), [])
