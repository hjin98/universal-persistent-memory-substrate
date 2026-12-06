"""Deterministic structural and inventory probes for increment 16c-8a."""
import ast
from contextlib import redirect_stderr
import io
import json
import os
from pathlib import Path
import stat
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from tools import dependency_gate
from upms import backup_worker, daemon, objectstore, worker
from upms.lexical import Lease

from .test_daemon import make_config


class Structural(unittest.TestCase):
    def test_S7_watchdog_uses_original_unwrap_deadline_without_grace(self):
        # Simulate a worker blocked with a unit key and a later-expiring index key.
        # The fake condition advances the clock exactly to the authorized deadline.
        stamps = iter((100.0, 160.0))
        watchdog = worker._LeaseWatchdog(lambda: next(stamps))
        unit = Lease(bytes(32), 160.0)
        index = Lease(bytes(32), 175.0)
        watchdog.hold(unit, index)
        with patch.object(watchdog._condition, "wait",
                          side_effect=lambda delay: self.assertEqual(delay, 60.0)) as wait, \
                patch.object(worker.os, "_exit") as terminate:
            watchdog._watch()
        wait.assert_called_once_with(60.0)
        terminate.assert_called_once_with(124)

    def test_S8_W26_unaccepted_d1_inspection_surfaces_have_no_product_fields(self):
        # D1 1.22 §11, D4 §21 and D-123. Inspect executable string literals so
        # comments describing excluded capabilities cannot satisfy or fail the probe.
        unsupported = {
            "question_page", "understanding_section", "standing_report", "fact_check_results",
            "retraction_impact_view", "retention_recommendation_queue", "masked_review_package",
            "block_and_return", "late_objection_delta", "withdrawal_marker",
            "target withdrawn, not re-examined", "resolved by assessment at",
            "appointment_refusal_warning", "objection_coverage_statement",
        }
        enabled = {"cites a withdrawn record", "reported", "recorded"}
        executable = set()
        for path in Path(worker.__file__).parent.glob("*.py"):
            tree = ast.parse(path.read_text())
            executable.update(node.value for node in ast.walk(tree)
                              if isinstance(node, ast.Constant) and isinstance(node.value, str))
        self.assertEqual(unsupported & executable, set())
        self.assertTrue(enabled <= executable)

    def test_V68_wrong_owner_object_store_rejected_before_chmod(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "objects"
            root.mkdir(mode=0o755)
            stat_path = os.stat

            def wrong_owner(path, *args, **kwargs):
                info = stat_path(path, *args, **kwargs)
                if path == str(root):
                    return SimpleNamespace(st_mode=info.st_mode, st_uid=info.st_uid + 1)
                return info

            with patch.object(objectstore.os, "stat", side_effect=wrong_owner):
                with self.assertRaises(PermissionError):
                    objectstore.ObjectStore(str(root)).close()
            self.assertEqual(stat.S_IMODE(root.stat().st_mode), 0o755)

    def test_V68_wrong_owner_daemon_socket_directory_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            cfg = make_config(directory, "synthetic")
            parent = Path(cfg.socket).parent
            parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            instance = SimpleNamespace(cfg=cfg)
            owner = os.geteuid()
            binder = SimpleNamespace(instance=instance, owner_uid=owner + 1)
            with patch.object(daemon.socket, "socket") as open_socket:
                with self.assertRaisesRegex(RuntimeError, "socket.s directory"):
                    daemon.Daemon.bind(binder)
            open_socket.assert_not_called()

    def test_S7_backup_process_never_opens_kms_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            marker = root / "probe-result"
            key_file = root / "fixture-kms.json"
            key_file.touch()
            # Audit the actual subprocess from interpreter startup. The observer
            # records a count only and uses no provider or target credential.
            (root / "sitecustomize.py").write_text(f"""
import atexit
import os
from pathlib import Path
import sys

count = 0
def audit(event, args):
    global count
    if event == "open" and isinstance(args[0], (str, bytes)) and os.fsdecode(args[0]) == {str(key_file)!r}:
        count += 1

sys.addaudithook(audit)
atexit.register(lambda: Path({str(marker)!r}).write_text(str(count)))
""")
            prior = os.environ.get("PYTHONPATH", "")
            import_root = str(Path(worker.__file__).resolve().parent.parent)
            path = os.pathsep.join((str(root), import_root, prior))
            with (patch.dict(os.environ, {"PYTHONPATH": path}),
                  (root / "lock").open("wb") as lock,
                  backup_worker.start(str(root / "unbound-rclone"), "synthetic", lock.fileno()) as transfer):
                self.assertIsNotNone(transfer.process)
            self.assertEqual(transfer.process.returncode, 0)
            self.assertEqual(marker.read_text(), "0")

    def test_W1_real_lock_checks_local_inventory_and_refuses_missing_binary_pins(self):
        lock_path = Path(dependency_gate.__file__).with_name("dependencies.lock.json")
        lock = json.loads(lock_path.read_text())
        current = dependency_gate.inventory()
        for name in ("python:onnxruntime", "jieba:dictionary", "lingua:models", "e5:onnx",
                     "e5:tokenizer", "tiktoken:o200k_base", "builtin:postgres"):
            self.assertRegex(lock["pins"][name]["sha256"], r"^[0-9a-f]{64}$")
        # In a development environment the actual lock may be incomplete or
        # differ from a local inventory. Exercise the real verify-build entry
        # point against this same locally collected inventory.
        stderr = io.StringIO()
        with patch.object(dependency_gate, "inventory", return_value=current), redirect_stderr(stderr):
            outcome = dependency_gate.main(["verify-build", str(lock_path)])
        if lock["missing"]:
            with self.assertRaisesRegex(ValueError, "inventory incomplete"):
                dependency_gate._verified_pins(lock, lock)
        if lock["missing"] or current["missing"] or lock["pins"] != current["pins"]:
            self.assertEqual(outcome, 1)
            self.assertIn("dependency verification refused", stderr.getvalue())
        else:
            self.assertEqual(outcome, 0)
