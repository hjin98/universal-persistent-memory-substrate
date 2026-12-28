"""Offline contract cases for increment 16c-6c."""
from __future__ import annotations

import io
from pathlib import Path
import pty
import os
import tempfile
from threading import Thread
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from tools import dependency_gate
from tools.study.records import evidence
from upms import cli, daemon, delivery, recovery_log, terminal
from upms.errors import UpmsError

from .test_daemon import make_config
from .test_recovery_log import op


def type_at_the_prompt(master, input_bytes):
    """What came before the prompt was read by lines; its bytes may be others, and a paste in it is refused."""
    shown = b""
    while b"\x1b[?2004h" not in shown:
        shown += os.read(master, 4096)
    os.write(master, input_bytes)


class Terminal(unittest.TestCase):
    def test_T64_terminal_classifies_paste_and_falls_back_without_confirmation(self):
        scenarios = (
            (b"\x1b[?2004;1$ytyped\n", "typed", [[0, 5, "A"]]),
            (b"\x1b[?2004;1$yA\x1b[200~" + "字\n".encode() + b"x\x1b[201~Z\n",
             "A字\nxZ", [[0, 1, "A"], [1, 7, "R"]]),
            (b"\x1b[?2004;1$y\x1b[200~clip\x1b[201~middle\x1b[200~more\x1b[201~\n",
             None, None),                       # two pastes, or one that holds the marks: refused
            (b"\x1b[?2004;1$y\x1b[200~clip\x1b[201~tail\n", "cliptail", [[0, 8, "R"]]),
            (b"\x1b[200~pasted\x1b[201~\n", "pasted", None),
            (b"unmarked\n", "unmarked", None),
        )
        for number, (input_bytes, expected, classes) in enumerate(scenarios):
            with self.subTest(number=number):
                master, slave = pty.openpty()
                try:
                    with (os.fdopen(os.dup(slave), "r", encoding="utf-8") as stdin,
                          os.fdopen(os.dup(slave), "w", encoding="utf-8") as stderr,
                          patch("sys.stdin", stdin), patch("sys.stderr", stderr)):
                        person = Thread(target=type_at_the_prompt, args=(master, input_bytes), daemon=True)
                        person.start()
                        if expected is None:
                            with self.assertRaises(UpmsError) as refused:
                                terminal.read("")
                            self.assertEqual(refused.exception.to_dict()["reason"], "incomplete_input")
                        else:
                            self.assertEqual(terminal.read(""), (expected, classes))
                        person.join(10)
                finally:
                    os.close(slave)
                    os.close(master)


class Dependencies(unittest.TestCase):
    def setUp(self):
        self.pins = {"python:example": {"version": "1", "sha256": "a" * 64}}
        self.lock = {"pins": self.pins, "missing": []}
        self.record = evidence(subject="synthetic", property="binding", oracle="fixture",
                               result="pass", limitations=[], build_hashes={}, profile_revision="p",
                               configuration_revision="revision-1", fixture_seeds=[], mutants={"example": "killed"},
                               executed=True, failpoint_fired=None,
                               dependency_hashes={"python:example": "a" * 64})

    def test_W1_unhashed_missing_and_extra_dependencies_fail_verification(self):
        self.assertEqual(dependency_gate._verified_pins(self.lock, self.lock), self.pins)
        unhashed = {"pins": {"python:example": {"version": "1"}}, "missing": []}
        with self.assertRaisesRegex(ValueError, "unhashed"):
            dependency_gate._verified_pins(unhashed, self.lock)
        with self.assertRaisesRegex(ValueError, "incomplete"):
            dependency_gate._verified_pins(self.lock, {**self.lock, "missing": ["builtin:bao"]})
        extra = {**self.pins, "python:other": {"version": "1", "sha256": "b" * 64}}
        with self.assertRaisesRegex(ValueError, "differs"):
            dependency_gate._verified_pins(self.lock, {**self.lock, "pins": extra})

    def test_W2_case_evidence_is_refused_after_dependency_change(self):
        dependency_gate.require_current(self.record, self.lock, self.lock, "revision-1")
        changed = {"pins": {"python:example": {**self.pins["python:example"], "sha256": "b" * 64}}, "missing": []}
        with self.assertRaisesRegex(ValueError, "stale.*dependency"):
            dependency_gate.require_current(self.record, changed, changed, "revision-1")

    def test_W3_case_evidence_is_refused_after_configuration_change(self):
        dependency_gate.require_current(self.record, self.lock, self.lock, "revision-1")
        with self.assertRaisesRegex(ValueError, "stale.*configuration"):
            dependency_gate.require_current(self.record, self.lock, self.lock, "revision-2")


class FailurePoints(unittest.TestCase):
    def test_CONF1_invalid_file_refuses_real_start_before_database_access(self):
        with tempfile.TemporaryDirectory() as root:
            invalid = Path(root) / "invalid.toml"
            invalid.write_text("schema = [")
            with patch("sys.stderr", io.StringIO()), patch.object(daemon, "pg_start") as pg_start:
                self.assertNotEqual(daemon.main(["--config", str(invalid)]), 0)
                pg_start.assert_not_called()

    def test_V68_private_directory_with_wrong_owner_is_refused_before_pg_launch(self):
        with tempfile.TemporaryDirectory() as root:
            cfg = make_config(root, "synthetic")
            os.mkdir(cfg.pg_socket_dir, 0o700)
            observed = os.lstat(cfg.pg_socket_dir)
            other = SimpleNamespace(st_uid=os.geteuid() + 1, st_mode=observed.st_mode)
            with (patch.object(daemon.os, "lstat", return_value=other),
                  patch.object(daemon.subprocess, "run") as launch, self.assertRaises(UpmsError) as error):
                daemon.pg_start(cfg)
            self.assertEqual(error.exception.to_dict(), {"error": "forbidden", "reason": "pg_socket_directory"})
            launch.assert_not_called()

    def test_log_failpoints_discriminate_local_and_offsite_durability(self):
        cases = (
            ("log.before_local_append", 0, 0, False),
            ("log.after_local_append", 1, 0, True),
            ("log.before_offsite_send", 1, 0, True),
            ("log.drop_offsite_ack", 1, 1, True),
            ("log.after_offsite_ack", 1, 1, False),
        )
        for point, local_count, offsite_count, pending in cases:
            with self.subTest(point=point), tempfile.TemporaryDirectory() as root:
                local = recovery_log.FileLogCopy(str(Path(root) / "local"))
                offsite = recovery_log.FileLogCopy(str(Path(root) / "offsite"))
                log = recovery_log.RecoveryLog(bytes(range(32)), local, offsite)
                hooks = delivery.Failpoints({point: "fail"})
                log.hook = hooks.hit
                body = op("attestation")
                expected = recovery_log.CopyUnavailable if point == "log.drop_offsite_ack" else delivery._Injected
                with self.assertRaises(expected):
                    log.append(body)
                self.assertEqual(hooks.fired, [point])
                self.assertEqual((len(local.frames()), len(offsite.frames())), (local_count, offsite_count))
                self.assertEqual(bool(log.pending), pending)
                log.hook = lambda _: None
                log.flush_pending()
                self.assertEqual(local.raw(), offsite.raw())


class RoundTwoInspections(unittest.TestCase):
    def test_S7_cache_expires_without_lookup_and_production_surface_has_no_observer(self):
        from upms import crypto, worker
        from .key_cache_build import snapshot

        with patch.object(crypto.threading, "Timer") as timer:
            cache = crypto.KeyCache()
            cache.get("fixture-key", 1, "fixture-unit", lambda: bytes(32))
            interval, callback = timer.call_args.args
            self.assertGreater(interval, 0)
            self.assertLessEqual(interval, crypto.KEY_CACHE_SECONDS)
            self.assertTrue(timer.return_value.daemon)
            timer.return_value.start.assert_called_once()
            kinds = {("fixture-key", 1): "unit_data"}
            initial, = snapshot(cache, kinds)
            self.assertEqual(set(initial), {"kind", "key_id", "version", "unwrapped_at"})
            cache.clock = lambda: initial["unwrapped_at"] + 60
            callback()
            self.assertEqual(snapshot(cache, kinds), [])
        for owner in (crypto.KeyCache, worker.Worker, daemon.Connection):
            self.assertTrue({"held", "snapshot", "observe_worker", "op_key_cache", "op_key_cache_inspect"}
                            .isdisjoint(vars(owner)))
        self.assertFalse(any("cache" in op and "key" in op for op in daemon.OPERATIONS))

    def test_W21_cli_command_surface_and_mcp_non_goals(self):
        import argparse
        from upms import mcp

        names = set()
        parse_args = argparse.ArgumentParser.parse_args

        def collect(parser, argv):
            for action in parser._actions:
                if isinstance(action, argparse._SubParsersAction):
                    names.update(action.choices)
            return parse_args(parser, argv)

        expected = {
            "init", "add", "save-checkpoint", "record-coordination", "close-coordination", "correct", "suppress",
            "lift-suppression", "redact", "delete", "cancel-deletion", "deletion-status", "deletion", "overview",
            "context", "history", "evidence", "expand", "search", "discover", "approve", "set-session-grant",
            "set-permissions", "set-scope-config", "add-restriction-tag", "explain-access", "config", "ping",
            "status", "explain-capture", "hostcheck", "backup", "restore", "keys", "rebuild",
            "upgrade",      # M6, the owner's direction of 11 December 2026 (contract proposal 0.1)
        }
        with patch.object(argparse.ArgumentParser, "parse_args", collect), patch("sys.stdout", io.StringIO()):
            with self.assertRaises(SystemExit) as finished:
                cli.main(["--help"])
        self.assertEqual(finished.exception.code, 0)
        self.assertEqual(names, expected)
        for term in ("share", "import", "export", "group", "team_overview", "deletion_marker"):
            self.assertFalse(any(term in tool for tool in mcp.TOOL_OPERATIONS))

    def test_S2_capture_modules_import_only_the_local_language_processor(self):
        import ast
        from upms import capture, checkpoint, lang, rendering

        for module in (capture, checkpoint, rendering, lang):
            tree = ast.parse(Path(module.__file__).read_text())
            imports = {imported.name.split(".")[0] for node in ast.walk(tree)
                       if isinstance(node, (ast.Import, ast.ImportFrom)) for imported in node.names}
            imports.update(node.module.split(".")[0] for node in ast.walk(tree)
                           if isinstance(node, ast.ImportFrom) and node.module)
            self.assertTrue(imports.isdisjoint({"embedding", "worker", "onnxruntime", "requests", "http",
                                                "urllib", "socket", "subprocess", "transformers"}))
            self.assertEqual("lingua" in imports, module is lang)
