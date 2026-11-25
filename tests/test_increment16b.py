"""16b development checks that require neither a database nor a bound socket."""
from __future__ import annotations

import base64
from contextlib import nullcontext, redirect_stderr, redirect_stdout
from datetime import datetime, timedelta, timezone
import io
import json
import os
from pathlib import Path
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import call, patch, Mock

from upms import archive, capture, cli, config, daemon, egress, hostcheck, protocol, resources
from upms.errors import UpmsError
from upms.index_jobs import IndexJobs

EGRESS_TOOLS = Path(os.environ.get("UPMS_MUTANT_EGRESS_TOOLS", Path(__file__).resolve().parents[1] / "tools" / "egress"))


class CliAndResources(unittest.TestCase):
    def test_X23_init_defaults_align_with_config_lookup(self):
        with patch.dict(os.environ, {"HOME": "/fixture/home", "XDG_DATA_HOME": "/fixture/share",
                                    "XDG_CONFIG_HOME": "/fixture/settings", "XDG_RUNTIME_DIR": "/fixture/run"},
                        clear=True), patch.object(cli, "disable_dumps"), patch.object(cli, "init") as init, \
                redirect_stdout(io.StringIO()):
            self.assertEqual(cli.main(["init"]), 0)
            init.assert_called_once_with(data_dir="/fixture/share/upms", config_dir="/fixture/settings/upms",
                                         runtime_dir="/fixture/run/upms", pg_bin=os.path.dirname(sys.executable))
            self.assertEqual(cli._default_config(), "/fixture/settings/upms/config.toml")

    def test_C1_X30_declared_file_preserves_bytes_and_uses_its_own_wire_limit(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "fixture.md"
            raw = ("é\r\n".encode() * (capture.MAX_FILE_BYTES // 4))
            path.write_bytes(raw)
            client = Mock()
            client.call.return_value = {"outcome": "committed", "result": {"revision_id": "fixture"}}
            with patch.object(cli, "disable_dumps"), patch.object(cli.config, "load"), \
                    patch.object(cli, "_client", return_value=nullcontext(client)), redirect_stdout(io.StringIO()):
                self.assertEqual(cli.main(["add", "--file", str(path)]), 0)
            self.assertEqual(client.call.call_args.args, ("capture_direct",))
            fields = client.call.call_args.kwargs
            self.assertEqual(fields["file_type"], "markdown")
            self.assertNotIn("input_modes", fields)
            self.assertEqual(base64.b64decode(fields["file_bytes"]), raw)
            frame = {"id": 1, "op": "capture_direct", "args": fields}
            wire = io.BytesIO()
            protocol.write_frame(wire, frame, declared_files=True)
            wire.seek(0)
            self.assertGreater(wire.getbuffer().nbytes, protocol.MAX_FRAME)
            with self.assertRaises(protocol.ProtocolError):
                protocol.read_frame(wire)
            wire.seek(0)
            self.assertEqual(protocol.read_frame(wire, declared_files=True), frame)

    def test_C1_declared_file_limits_and_types(self):
        accepted = capture._limits(b"x" * (1 << 20 | 1), declared_file=True)
        self.assertEqual(len(accepted), (1 << 20) + 1)
        for raw, reason in [(b"x" * ((10 << 20) + 1), "too_large"),
                            (b"PK\x03\x04", "file_type"), (b"abc\0xyz", "file_type"),
                            (b"x\xff", "invalid_utf8")]:
            with self.subTest(reason=reason), self.assertRaises(UpmsError) as error:
                capture._limits(raw, declared_file=True)
            self.assertEqual(error.exception.to_dict(), {"error": "capture_rejected", "reason": reason})
        with self.assertRaises(UpmsError):
            capture._limits(accepted.encode())

    def test_X30_delete_rejects_piped_confirmation_and_shows_bulk_delay(self):
        reply = {"envelope": '{"error":null}', "right_id": "r", "content": "preview",
                 "result": '{"bulk":true,"confirmation_token":"opaque"}'}
        client = Mock()
        client.call.side_effect = [reply, {}, {}]
        out = io.StringIO()
        with patch("sys.stdin", io.StringIO()), redirect_stdout(out), patch("builtins.input") as prompt:
            with self.assertRaises(UpmsError) as refusal:
                cli._delete(client, ["fixture"])
        self.assertEqual(refusal.exception.fields["reason"], "interactive_confirmation_required")
        prompt.assert_not_called()
        self.assertEqual([entry.args[0] for entry in client.call.call_args_list],
                         ["delete_preview", "begin_send", "end_send"])

    def test_X30_bulk_terminal_confirmation_prints_receipt_and_keeps_send_order(self):
        master, terminal = os.openpty()
        self.addCleanup(os.close, master)
        self.addCleanup(os.close, terminal)
        reply = {"envelope": '{"error":null}', "right_id": "r", "content": "preview",
                 "result": '{"bulk":true,"confirmation_token":"opaque"}'}
        receipt = {"envelope": '{"error":null,"result":{"execute_at":"2040-01-01T01:00:00+00:00"}}'}
        client = Mock()
        client.call.side_effect = [reply, {}, {}, receipt]
        with os.fdopen(os.dup(terminal), "r") as source, os.fdopen(os.dup(terminal), "w") as sink:
            os.write(master, b"yes\n")
            with patch("sys.stdin", source), redirect_stdout(sink):
                self.assertEqual(cli._delete(client, ["fixture"]), 0)
        os.set_blocking(master, False)
        output = os.read(master, 8192).decode()
        self.assertLess(output.index("preview"), output.index("Confirm deletion"))
        self.assertIn("cancellable for one hour", output)
        self.assertIn("2040-01-01T01:00:00+00:00", output)
        self.assertEqual([entry.args[0] for entry in client.call.call_args_list],
                         ["delete_preview", "begin_send", "end_send", "delete_confirm"])
        self.assertEqual(client.call.call_args.kwargs["confirmation_token"], "opaque")

    def test_W18_V37_real_directory_and_independent_volume_reserve(self):
        gib = 1 << 30
        with tempfile.TemporaryDirectory() as root:
            target = Path(root) / "fixture"
            with target.open("wb") as f:
                f.truncate(16 * gib)
            disk = resources.Disk(root, 20 * gib)
            plentiful = Mock(f_bavail=50 * gib, f_frsize=1)
            low = Mock(f_bavail=3 * gib, f_frsize=1)
            with patch.object(archive.os, "statvfs", return_value=plentiful):
                self.assertEqual(disk.status()["headroom_bytes"], 0)
                with self.assertRaisesRegex(UpmsError, "disk_reserve"):
                    disk.require()
                target.unlink()
                disk.require()
            with patch.object(archive.os, "statvfs", return_value=low):
                with self.assertRaisesRegex(UpmsError, "disk_reserve"):
                    disk.require()
            with patch.object(archive.os, "statvfs", return_value=Mock(f_bavail=2 * gib - 1, f_frsize=1)):
                with self.assertRaisesRegex(UpmsError, "disk_reserve"):
                    resources.Disk(root, 5 * gib).require()
            with patch.object(archive.os, "statvfs", side_effect=PermissionError):
                self.assertEqual(disk.status()["reason"], "measurement_unavailable")

    def test_X6_X25_sweep_lane_reservation_and_capture_priority(self):
        engine = resources.Processing()
        with engine.capture():
            with self.assertRaises(UpmsError) as refused:
                engine.enter("ordinary")
            self.assertEqual(refused.exception.fields["reason"], "capture_priority")
            engine.enter("sweep")
            with self.assertRaises(UpmsError) as refused:
                engine.enter("sweep")
            self.assertEqual(refused.exception.fields["reason"], "worker_saturated")
            engine.leave("sweep", 3)
        engine.enter("ordinary")
        engine.leave("ordinary", 4)
        self.assertEqual(engine.status(), {"capture_in_flight": 0, "index_in_flight": 0,
                                           "index_worker_seconds": 7, "sweep_worker_seconds": 3})
        now = datetime(2040, 1, 1, tzinfo=timezone.utc)
        requested = {"oldest": now, "requested": True, "scope": "new", "tier": "E2"}
        aged = {"oldest": now - timedelta(days=1), "requested": False, "scope": "old"}
        ordinary = {"oldest": None, "requested": False, "scope": "idle"}
        work = [ordinary, requested, aged]
        self.assertEqual(IndexJobs.lane(work, "sweep"), [aged])
        self.assertEqual(IndexJobs.lane(work, "ordinary"), [requested, ordinary])

    def test_W18_allocation_is_versioned_with_legacy_default(self):
        common = dict(tenant="fixture", data_dir="/tmp/data", socket="/tmp/d/socket", pg_socket_dir="/tmp/pg",
                      pg_bin="/tmp/bin", owner_dir="/tmp/config", service_dir="/tmp/service")
        raw = config.render(**common, allocation_bytes=5 << 30)
        parsed = config.parse(raw)
        self.assertEqual(parsed.settings()["allocation_bytes"], 5 << 30)
        line = b"allocation_bytes = 5368709120\n"
        self.assertIn(line, raw)
        self.assertEqual(config.parse(raw.replace(line, b"")).allocation_bytes, 64 << 30)
        with self.assertRaisesRegex(config.ConfigError, "allocation_bytes"):
            config.parse(raw.replace(line, b"allocation_bytes = true\n"))


class HostWiring(unittest.TestCase):
    def test_HC1_daemon_starts_checker_before_accepting_without_waiting_for_report(self):
        instance = SimpleNamespace(cfg=SimpleNamespace(data_dir="/fixture"), restore_pending="waiting")
        service = daemon.Daemon(instance)

        def accept():
            service._stop.set()
            raise OSError

        service._listener = Mock(accept=Mock(side_effect=accept))
        with patch.object(service.host_checks, "start") as start, patch.object(daemon.threading, "Thread"), \
                patch.object(daemon, "_log"):
            service.serve_forever()
        start.assert_called_once()
        service._listener.accept.assert_called_once()
        self.assertEqual(service.host_checks.status()["state"], "pending")

    def test_HC1_start_manual_periodic_unknown_and_once_only_notices(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root)
            command = [sys.executable, "-IB", hostcheck.checker.__file__, "--serve",
                       "--root", root, "--data-dir", str(path / "missing"), "--system", "Linux"]
            source = type("Clock", (), {"now": 0})()
            events = Mock()
            supervisor = hostcheck.HostChecks(root, events, clock=lambda: source.now)

            def spawn():
                return subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=subprocess.DEVNULL, env={"HOME": root})

            with patch.object(supervisor, "_spawn", side_effect=spawn) as launch:
                thread = threading.Thread(target=supervisor._serve)
                thread.start()
                try:
                    with supervisor.condition:
                        self.assertTrue(supervisor.condition.wait_for(lambda: supervisor.generation == 1, 8))
                    status = supervisor.status()
                    self.assertGreater(status["unknowns"], 0)
                    self.assertTrue(all(f["action"] for f in status["findings"]))
                    self.assertTrue(supervisor.take_notices())
                    self.assertEqual(supervisor.take_notices(), [])
                    report = supervisor.check()
                    self.assertEqual(supervisor.generation, 2)
                    self.assertEqual(set(report["run"]), {"checker_sha256", "python", "time"})
                    self.assertEqual(supervisor.take_notices(), [])
                    with supervisor.condition:
                        source.now = 24 * 60 * 60
                        supervisor.condition.notify_all()
                        self.assertTrue(supervisor.condition.wait_for(lambda: supervisor.generation == 3, 8))
                    launch.assert_called_once()
                    self.assertTrue(all(event.args == ("host_check",)
                                        and set(event.kwargs) == {"check", "level"} for event in events.call_args_list))
                finally:
                    supervisor.close()
                    thread.join(8)
                self.assertFalse(thread.is_alive())

    def test_HC1_supervisor_start_failure_reports_all_unknown(self):
        supervisor = hostcheck.HostChecks("/fixture", Mock())
        supervisor.requested = True
        publish = supervisor._publish

        def finish(report):
            publish(report)
            supervisor.close()

        with patch.object(supervisor, "_spawn", side_effect=OSError), \
                patch.object(supervisor, "_publish", side_effect=finish):
            supervisor._serve()
        result = supervisor.status()
        self.assertEqual((result["warnings"], result["unknowns"]), (0, 9))
        self.assertTrue(all(f["action"] for f in result["findings"]))

    def test_HC1_cli_prints_owner_text_or_json_including_safe_detail(self):
        result = {"run": {"checker_sha256": "test", "python": "3.12", "time": "2040-01-01T00:00:00+00:00"},
                  "findings": [{"check": "swap", "level": "OK", "summary": "safe",
                                "detail": "cipher residual", "action": ""}]}
        client = Mock(hello={"hostcheck_notices": [{"level": "WARN", "check": "swap", "summary": "new"}]})
        client.call.return_value = result
        for option in ([], ["--json"]):
            stdout, stderr = io.StringIO(), io.StringIO()
            with patch.object(cli, "disable_dumps"), patch.object(cli.config, "load"), \
                    patch.object(cli, "_client", return_value=nullcontext(client)), \
                    redirect_stdout(stdout), redirect_stderr(stderr):
                self.assertEqual(cli.main(["hostcheck", *option]), 0)
            if option:
                self.assertEqual(json.loads(stdout.getvalue()), result)
            else:
                self.assertIn("cipher residual", stdout.getvalue())
            self.assertIn("WARN swap: new", stderr.getvalue())
        self.assertEqual(client.call.call_args_list, [call("hostcheck"), call("hostcheck")])


class EgressDevelopment(unittest.TestCase):
    def test_profile_egress_roles_use_exact_address_and_port(self):
        key, = egress.policy("backup", {"provider": [["192.0.2.1", 443], ["192.0.2.1", 443]]})
        self.assertEqual(key, struct.pack("=I", 2) + b"\1\xbb\0\0\xc0\0\2\1" + bytes(12))
        key6, = egress.policy("core", {"kms": [["2001:db8::1", 8200]]})
        self.assertEqual(key6[:8], struct.pack("=I", 10) + b" \x08\0\0")
        for role, members in (("core", {"provider": []}), ("backup", {"secondary": []}),
                              ("backup", {"provider": [["example.invalid", 443]]}),
                              ("backup", {"provider": [["192.0.2.1", 0]]})):
            with self.subTest(role=role, members=members), self.assertRaises(ValueError):
                egress.policy(role, members)

    def test_profile_egress_backup_role_uses_kernel_identity_and_private_receipt(self):
        counts = {"failed": 0, "denied": 0}
        stop = threading.Event()
        root, workload = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
        with root, workload:
            try:
                root.setsockopt(socket.SOL_SOCKET, socket.SO_PASSCRED, 1)
            except PermissionError:
                self.skipTest("outer sandbox does not permit SO_PASSCRED")

            def authorize(message, ancillary, flags, **policy):
                # Use the real kernel's credential record. Test cgroup paths
                # below the role decision separately from this IPC trajectory.
                ((level, kind, encoded),) = ancillary
                self.assertEqual((level, kind), (socket.SOL_SOCKET, socket.SCM_CREDENTIALS))
                self.assertEqual(egress.CREDENTIALS.unpack(encoded), (os.getpid(), os.getuid(), os.getgid()))
                self.assertEqual(message, b"backup")
                return True

            with patch.object(egress, "_move_backup", side_effect=authorize) as checked:
                thread = threading.Thread(target=egress._broker,
                                          args=(root, stop, counts),
                                          kwargs={"uid": os.getuid(), "core": None, "backup": None})
                thread.start()
                try:
                    workload_dup = os.dup(workload.fileno())
                    with patch.dict(os.environ, {egress.BACKUP_ROLE_FD: str(workload_dup)}):
                        egress.join_backup_role()
                    checked.assert_called_once()
                finally:
                    stop.set()
                    thread.join(5)
                self.assertFalse(thread.is_alive())
        self.assertEqual(counts, {"failed": 0, "denied": 0})

    def test_profile_egress_backup_role_rejects_peers_outside_core(self):
        credentials = [(socket.SOL_SOCKET, socket.SCM_CREDENTIALS, egress.CREDENTIALS.pack(22, 47, 51))]
        with tempfile.TemporaryDirectory() as root:
            core, backup = Path(root) / "core", Path(root) / "backup"
            core.mkdir()
            backup.mkdir()
            (core / "cgroup.procs").write_text("45\n")
            cmdline = b"python\0-B\0-m\0upms.backup_worker\0"
            with patch.object(Path, "read_bytes", return_value=cmdline) as read:
                self.assertFalse(egress._move_backup(b"backup", credentials, 0, uid=47, core=core, backup=backup))
                self.assertFalse((backup / "cgroup.procs").exists())
                read.assert_not_called()
                (core / "cgroup.procs").write_text("22\n")
                self.assertFalse(egress._move_backup(b"backup", credentials, 0, uid=48, core=core, backup=backup))
                self.assertTrue(egress._move_backup(b"backup", credentials, 0, uid=47, core=core, backup=backup))
                self.assertEqual((backup / "cgroup.procs").read_text(), "22")

    @unittest.skipUnless(sys.platform == "linux" and os.uname().machine == "x86_64" and shutil.which("cc"),
                         "Linux x86-64 compiler required")
    def test_profile_egress_kernel_notifier_catches_descendant_and_inherits_telemetry(self):
        with tempfile.TemporaryDirectory() as root:
            binary = Path(root) / "guard"
            subprocess.run(["cc", "-std=c11", "-O2", "-Wall", "-Wextra", "-Werror", "-o", binary,
                            EGRESS_TOOLS / "guard.c"], check=True)
            env = {**os.environ, "ORT_DISABLE_TELEMETRY": "0"}
            argv = [sys.executable, "-B", "-m", "upms.egress", "--guard", str(binary), "--",
                    sys.executable, "-B", "-c"]
            clean = subprocess.run([*argv, 'import os; assert os.environ["ORT_DISABLE_TELEMETRY"] == "1"'],
                                   env=env, capture_output=True, timeout=8, text=True)
            self.assertEqual(clean.returncode, 0, clean.stderr)
            self.assertIn("denied_syscalls=0", clean.stderr)
            # A benign syscall with a synthetic marker exercises the actual notifier.
            # The outer sandbox masks AF_INET errors before this notifier runs.
            child = """
import ctypes, os, sys
assert os.environ["ORT_DISABLE_TELEMETRY"] == "1"
pid = os.fork()
if pid:
    assert os.waitpid(pid, 0)[1] == 0
else:
    assert ctypes.CDLL(None).syscall(110, 0x55504d53) == -1
    sys.exit(0)
"""
            denied = subprocess.run([*argv, child], env=env, capture_output=True, timeout=8, text=True)
            self.assertEqual(denied.returncode, 126, denied.stderr)
            self.assertIn("denied_syscalls=1", denied.stderr)
