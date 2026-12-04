"""Offline contract cases for increment 16c-6c."""
from __future__ import annotations

import io
from pathlib import Path
import pty
import os
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from tools import dependency_gate
from tools.study.records import evidence
from upms import cli, daemon, delivery, recovery_log
from upms.errors import UpmsError

from .test_daemon import make_config
from .test_recovery_log import op


class Terminal(unittest.TestCase):
    def test_T64_terminal_classifies_paste_and_falls_back_without_confirmation(self):
        scenarios = (
            (b"\x1b[?2004;1$ytyped\n", "typed", [[0, 5, "A"]]),
            (b"\x1b[?2004;1$yA\x1b[200~" + "字\n".encode() + b"x\x1b[201~Z\n",
             "A字\nxZ", [[0, 1, "A"], [1, 6, "R"], [6, 7, "A"]]),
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
                        self.assertEqual(os.write(master, input_bytes), len(input_bytes))
                        self.assertEqual(cli._prompt_input(""), (expected, classes))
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
