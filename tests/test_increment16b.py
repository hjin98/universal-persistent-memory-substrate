"""16b development checks that require neither a database nor a bound socket."""
from __future__ import annotations

import base64
from contextlib import ExitStack, nullcontext, redirect_stderr, redirect_stdout
from datetime import datetime, timedelta, timezone
import io
import json
import os
from pathlib import Path
import select
import shutil
import signal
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
                        clear=True), patch.object(cli, "disable_dumps"), \
                patch.object(cli, "init", return_value="/fixture/settings/upms/config.toml") as init, \
                redirect_stdout(io.StringIO()):
            self.assertEqual(cli.main(["init"]), 0)
            init.assert_called_once_with(data_dir="/fixture/share/upms", config_dir="/fixture/settings/upms",
                                         runtime_dir="/fixture/run/upms", pg_bin=os.path.dirname(sys.executable))
            self.assertEqual(cli._default_config(), "/fixture/settings/upms/config.toml")
            init.reset_mock()
            self.assertEqual(cli.main(["init", "--embedding-model-dir", "/fixture/model"]), 0)
            init.assert_called_once_with(data_dir="/fixture/share/upms", config_dir="/fixture/settings/upms",
                                         runtime_dir="/fixture/run/upms", pg_bin=os.path.dirname(sys.executable),
                                         embedding_model_dir="/fixture/model")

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
            disk.refresh()
            plentiful = Mock(f_bavail=50 * gib, f_frsize=1)
            low = Mock(f_bavail=3 * gib, f_frsize=1)
            with patch.object(archive.os, "statvfs", return_value=plentiful):
                self.assertEqual(disk.status()["headroom_bytes"], 0)
                with self.assertRaisesRegex(UpmsError, "disk_reserve"):
                    disk.require()
                target.unlink()
                disk.refresh()
                disk.require()
            with patch.object(archive.os, "statvfs", return_value=low):
                with self.assertRaisesRegex(UpmsError, "disk_reserve"):
                    disk.require()
            with patch.object(archive.os, "statvfs", return_value=Mock(f_bavail=2 * gib - 1, f_frsize=1)):
                disk = resources.Disk(root, 5 * gib)
                disk.refresh()
                with self.assertRaisesRegex(UpmsError, "disk_reserve"):
                    disk.require()
            with patch.object(archive.os, "statvfs", side_effect=PermissionError):
                self.assertEqual(disk.status()["reason"], "measurement_unavailable")

    def test_W18_startup_requires_unused_allocation_plus_reserve(self):
        gib = 1 << 30
        with tempfile.TemporaryDirectory() as root:
            with (Path(root) / "used").open("wb") as f:
                f.truncate(3 * gib)
            disk = resources.Disk(root, 8 * gib)
            disk.refresh()
            space = Mock(f_bavail=7 * gib - 1, f_frsize=1)
            inst = Mock(committer=SimpleNamespace(disk=disk))
            args = SimpleNamespace(bootstrap=False, test_replica=False)
            with patch.object(archive.os, "statvfs", return_value=space), \
                    patch.object(daemon, "Instance", return_value=inst), \
                    patch.object(daemon, "Daemon") as server:
                disk.require()
                with self.assertRaises(UpmsError) as error:
                    daemon._run_instance(Mock(), args, postgres_running=True)
                self.assertEqual((error.exception.code, error.exception.fields),
                                 ("disk_reserve", {"reason": "startup_margin"}))
                server.assert_not_called()
                inst.close.assert_called_once()
                space.f_bavail += 1
                disk.require_startup()
            with patch.object(archive.os, "statvfs", side_effect=PermissionError):
                with self.assertRaises(UpmsError) as error:
                    disk.require_startup()
                self.assertEqual(error.exception.fields, {"reason": "measurement_unavailable"})

    def test_W18_admission_uses_sample_and_charges_writes_without_walking_under_commit_lock(self):
        with tempfile.TemporaryDirectory() as root:
            gib = 1 << 30
            clock = Mock(return_value=0)
            lock = threading.Lock()
            real_walk = archive.tree_size

            def measure(path):
                self.assertFalse(lock.locked())
                return real_walk(path)

            with patch.object(archive, "tree_size", side_effect=measure) as walked, \
                    patch.object(archive.os, "statvfs", return_value=Mock(f_bavail=10 * gib, f_frsize=1)):
                disk = resources.Disk(root, 3 * gib, clock=clock)
                disk.refresh()
                with lock, disk.staging(7):
                    self.assertEqual(disk.status()["headroom_bytes"], gib - 7)
                with lock:
                    self.assertEqual(disk.status()["headroom_bytes"], gib - 7)
                    disk.require(gib - 7)
                    with self.assertRaisesRegex(UpmsError, "disk_reserve"):
                        disk.require(gib - 6)
                walked.assert_called_once()
                with disk.staging(11):
                    disk.refresh()
                    self.assertEqual(disk.status()["headroom_bytes"], gib - 11)
                self.assertEqual(disk.status()["headroom_bytes"], gib - 11)
                disk.refresh()
                self.assertEqual(disk.status()["headroom_bytes"], gib)
                clock.return_value = resources.DISK_MAX_AGE + 1
                with self.assertRaises(UpmsError) as error:
                    disk.require()
                self.assertEqual(error.exception.fields, {"reason": "measurement_unavailable"})
                disk.refresh()
                disk.require()

    def test_W18_tree_walk_ignores_vanished_directories_only(self):
        with tempfile.TemporaryDirectory() as root:
            def walk(path, *, onerror):
                onerror(FileNotFoundError())
                onerror(NotADirectoryError())
                return []

            with patch.object(archive.os, "walk", side_effect=walk):
                try:
                    self.assertEqual(archive.tree_size(root), 0)
                except (FileNotFoundError, NotADirectoryError):
                    self.fail("a vanished directory aborted the walk")

            def unreadable(path, *, onerror):
                onerror(PermissionError())
                return []

            with patch.object(archive.os, "walk", side_effect=unreadable):
                with self.assertRaises(PermissionError):
                    archive.tree_size(root)
                disk = resources.Disk(root, 4 << 30)
                disk.refresh()
                self.assertEqual(disk.status()["reason"], "measurement_unavailable")

    def test_W18_archive_snapshot_keeps_local_charges_without_another_tree_walk(self):
        gib = 1 << 30
        with tempfile.TemporaryDirectory() as root, tempfile.TemporaryDirectory() as outside:
            admission = archive.Admission(root, 3 * gib)
            volume = Mock(f_bavail=8 * gib, f_frsize=1)
            with patch.object(archive.os, "statvfs", return_value=volume), \
                    patch.object(archive, "tree_size", wraps=archive.tree_size) as walk:
                disk = resources.Disk(root, 3 * gib, clock=lambda: 0)
                disk.refresh()
                with admission.sampled(root, disk) as snapshot:
                    snapshot.require(gib)
                    with snapshot.staging(1 << 20):
                        self.assertEqual(snapshot.headroom(), gib - (1 << 20))
                    self.assertEqual(snapshot.headroom(), gib - (1 << 20))
                    walk.assert_called_once_with(root)
                    volume.f_bavail = 2 * gib - 1
                    with self.assertRaisesRegex(UpmsError, "archive_failed"):
                        snapshot.require(0)
                volume.f_bavail = 8 * gib
                disk.refresh()
                with admission.sampled(outside, disk) as external:
                    with external.staging(1 << 20):
                        pass
                    self.assertEqual(external.headroom(), gib)
                self.assertEqual(walk.call_count, 2)

    def test_W18_slow_walk_has_fresh_age_and_reports_duration(self):
        with tempfile.TemporaryDirectory() as root:
            now = Mock(return_value=0)
            disk = resources.Disk(root, 4 << 30, clock=now)

            def walk(path):
                now.return_value = 2.5
                return 0

            with patch.object(archive, "tree_size", side_effect=walk), \
                    patch.object(archive.os, "statvfs", return_value=Mock(f_bavail=8 << 30, f_frsize=1)):
                disk.refresh()
                now.return_value += 0.75
                self.assertEqual(disk.status()["state"], "available")
                disk.require()
                disk.require_startup()
                status = disk.status()
                self.assertIn("walk_seconds", status)
                self.assertEqual(status["walk_seconds"], 2.5)

    def test_W18_archive_next_payload_refuses_after_shared_sample_observes_other_writer(self):
        gib = 1 << 30
        with tempfile.TemporaryDirectory() as root:
            workdir = Path(root) / "archive"
            workdir.mkdir()
            disk = resources.Disk(root, 3 * gib, clock=lambda: 0)
            disk.refresh()
            volume = Mock(f_bavail=8 * gib, f_frsize=1)
            meta = Mock()
            meta.execute.return_value.fetchone.return_value = (1,)
            snap = Mock()
            snap.execute.return_value.fetchone.return_value = (1,)
            unit = "a" * 26
            ref = f"{unit}:{'a' * 64}:{unit}"

            def execute(sql, args=()):
                if "SELECT e.payload_ref" in sql:
                    return [(ref,)]
                if "pg_export_snapshot" in sql or "SELECT last_position" in sql:
                    return snap.execute.return_value
                return []

            snap.execute.side_effect = execute
            store = Mock()
            store.get.return_value = b"sealed"

            def other_writer():
                with (Path(root) / "other-writer").open("wb") as writer:
                    writer.truncate(gib + 1)
                disk.refresh()

            def grow(point):
                if point == "archive.before_payloads":
                    monitor = threading.Thread(target=other_writer)
                    monitor.start()
                    monitor.join(8)
                    self.assertFalse(monitor.is_alive())

            def dump(pg_bin, conninfo, snapshot, output, *args, **kwargs):
                Path(output).write_bytes(b"dump")

            with patch.object(archive.os, "statvfs", return_value=volume), \
                    patch.object(archive, "connect", return_value=nullcontext(snap)), \
                    patch.object(archive, "_check_deadline"), \
                    patch.object(archive, "_dump_canonical_snapshot", side_effect=dump), \
                    patch.object(archive, "_pg_dump", side_effect=dump), \
                    patch.object(archive, "parse_payload_ref", return_value=(unit, "digest", "run")), \
                    patch.object(archive, "_write_file",
                                 side_effect=lambda *args: self.fail("payload write crossed the allocation reserve")) as write:
                with self.assertRaises(UpmsError) as refusal:
                    archive._build(conninfo="", tenant_id="fixture", instance="fixture", store=store, kms=Mock(),
                                   log=Mock(), log_key=b"", signing_private=b"", recovery_public_key="",
                                   workdir=str(workdir), pg_bin="", prefix_deadline_s=1, poll_s=0, hook=grow,
                                   clock=lambda: 0, archive_id=unit, created=None, name="fixture",
                                   meta=meta, admission=archive.Admission(root, 3 * gib),
                                   snapshot_disk=disk, deadline=1)
                self.assertEqual((refusal.exception.code, refusal.exception.fields),
                                 ("archive_failed", {"reason": "disk_reserve"}))
                store.get.assert_called_once_with(unit, "digest")
                write.assert_not_called()

    def test_W18_archive_snapshot_refuses_unavailable_and_stale_samples(self):
        with tempfile.TemporaryDirectory() as root:
            now = Mock(return_value=0)
            disk = resources.Disk(root, 4 << 30, clock=now)
            with archive.Admission(root, 4 << 30).sampled(root, disk) as snapshot:
                with self.assertRaisesRegex(UpmsError, "archive_failed"):
                    snapshot.require(1)
                with patch.object(archive.os, "statvfs", return_value=Mock(f_bavail=8 << 30, f_frsize=1)):
                    disk.refresh()
                    snapshot.require(1)
                    now.return_value = resources.DISK_MAX_AGE + 1
                    with self.assertRaisesRegex(UpmsError, "archive_failed"):
                        snapshot.require(1)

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
        try:
            engine.enter("sweep")                   # each lane has its own place
        except UpmsError as refusal:
            self.fail(f"ordinary work refused the sweep: {refusal.fields}")
        engine.leave("sweep", 0)
        engine.leave("ordinary", 4)
        self.assertEqual(engine.cut()[2], {"capture_in_flight": 0, "index_in_flight": 0,
                                           "index_worker_seconds": 7, "sweep_worker_seconds": 3,
                                           "waiting_without_worker_seconds": 0,
                                           "worker_ends": {lane: {"count": None, "last": None, "covered_seconds": 0}
                                                           for lane in ("ordinary", "sweep")}})
        now = datetime(2040, 1, 1, tzinfo=timezone.utc)
        requested = {"oldest": now, "requested": True, "scope": "new", "tier": "E2"}
        aged = {"oldest": now - timedelta(days=1), "requested": False, "scope": "old"}
        ordinary = {"oldest": None, "requested": False, "scope": "idle"}
        work = [ordinary, requested, aged]
        self.assertEqual(IndexJobs.lane(work, "sweep"), [aged])
        self.assertEqual(IndexJobs.lane(work, "sweep", held={"old"}), [requested])
        self.assertEqual(IndexJobs.lane(work, "ordinary"), [requested, ordinary])

    def test_p25_reserved_work_gets_a_turn_under_a_steady_stream_of_other_jobs(self):
        """D4 §16 (F-B14-04). A job holds the lane whenever the reserved work asks, twice a second."""
        now = [1000.0]
        engine = resources.Processing(clock=lambda: now[0])

        def admitted(**kind):
            try:
                engine.enter("ordinary", **kind)
            except UpmsError as refusal:
                self.assertEqual(refusal.fields["reason"], "worker_saturated")
                return False
            return True

        for turn in range(2):
            began = now[0]
            self.assertTrue(admitted())
            while not admitted(reserve=True):
                now[0] += 0.4
                if engine.lanes:
                    engine.leave("ordinary", 0.4)
                admitted()                                  # the next job is there at once
                now[0] += 0.1
                self.assertLess(now[0] - began, 32, "the stream of jobs starves the reserved work")
            self.assertGreaterEqual(now[0] - began, 30)
            engine.leave("ordinary", 0)
        # Work that no longer asks keeps nobody waiting.
        self.assertTrue(admitted())
        while now[0] < began + 100:
            now[0] += 0.5
            admitted(reserve=True)
        engine.leave("ordinary", 0)
        self.assertFalse(admitted())
        now[0] += 6
        self.assertTrue(admitted())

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
    def checker_fixture(self, code, *streams):
        load = """
import importlib.util, json, os, sys
spec = importlib.util.spec_from_file_location("checker_fixture", sys.argv[1])
hc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hc)
fds = [int(value) for value in sys.argv[2:]]
"""
        return subprocess.Popen([sys.executable, "-IB", "-c", load + code, hostcheck.checker.__file__,
                                 *(str(s.fileno()) for s in streams)],
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                pass_fds=tuple(s.fileno() for s in streams))

    def fixture_pipe(self, stack):
        rfd, wfd = os.pipe()
        return (stack.enter_context(os.fdopen(rfd, "rb", buffering=0)),
                stack.enter_context(os.fdopen(wfd, "wb", buffering=0)))

    def test_HC1_daemon_starts_checker_before_accepting_without_waiting_for_report(self):
        instance = SimpleNamespace(cfg=SimpleNamespace(data_dir="/fixture"), restore_pending="waiting",
                                   committer=SimpleNamespace())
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

    def stopping_service(self):
        root = tempfile.TemporaryDirectory(prefix="up16b-")
        self.addCleanup(root.cleanup)
        cfg = SimpleNamespace(data_dir=root.name, socket=os.path.join(root.name, "run", "s"))
        return cfg, Mock(cfg=cfg, restore_pending="waiting", archives=None)

    def test_upmsd_waits_for_a_stop_that_another_thread_is_making(self):
        cfg, instance = self.stopping_service()
        release, finished = threading.Event(), threading.Event()

        def last_window(server, partial):
            release.wait(10)
            finished.set()

        def serve(server):
            threading.Thread(target=server.shutdown, daemon=True).start()
            self.assertTrue(server._stop.wait(10))
            timer = threading.Timer(0.2, release.set)
            timer.start()
            self.addCleanup(timer.join)

        with patch.object(daemon, "Instance", return_value=instance), patch("signal.signal"), \
                patch.object(daemon.Daemon, "serve_forever", serve), \
                patch.object(daemon.Daemon, "_processing_windows", last_window):
            status = daemon._run_instance(cfg, SimpleNamespace(bootstrap=False, test_replica=None),
                                          postgres_running=True)
        self.assertEqual(status, 0)
        self.assertTrue(finished.is_set())
        self.assertFalse(os.path.exists(cfg.socket))

    def test_upmsd_closes_its_socket_when_serving_fails(self):
        cfg, instance = self.stopping_service()
        with patch.object(daemon, "Instance", return_value=instance), patch("signal.signal"), \
                patch.object(daemon.Daemon, "serve_forever", side_effect=OSError("fixture")), \
                patch.object(daemon, "_log"), self.assertRaisesRegex(OSError, "fixture"):
            daemon._run_instance(cfg, SimpleNamespace(bootstrap=False, test_replica=None), postgres_running=True)
        self.assertFalse(os.path.exists(cfg.socket))

    def test_a_failed_last_log_line_does_not_keep_upmsd_serving(self):
        cfg, instance = self.stopping_service()
        service = daemon.Daemon(instance)
        service.bind()
        with patch.object(service, "_processing_windows", side_effect=BrokenPipeError), \
                self.assertRaises(BrokenPipeError):
            service.shutdown()
        self.assertEqual(service._listener.fileno(), -1)
        self.assertFalse(os.path.exists(cfg.socket))

    def test_HC1_start_manual_periodic_unknown_and_once_only_notices(self):
        def blocked(signum, frame):
            self.fail("host-check startup, refresh, or shutdown exceeded 10 s")

        previous = signal.signal(signal.SIGALRM, blocked)
        self.addCleanup(signal.signal, signal.SIGALRM, previous)
        self.addCleanup(signal.setitimer, signal.ITIMER_REAL, 0)
        signal.setitimer(signal.ITIMER_REAL, 10)

        with tempfile.TemporaryDirectory() as root:
            path = Path(root)
            command = [sys.executable, "-IB", hostcheck.checker.__file__, "--serve",
                       "--root", root, "--data-dir", str(path / "missing"), "--system", "Linux"]
            source = type("Clock", (), {"now": 0})()
            events = Mock()
            supervisor = hostcheck.HostChecks(root, events, clock=lambda: source.now)
            published = threading.Event()
            publish = supervisor._publish

            def publish_and_signal(report):
                publish(report)
                published.set()

            def spawn():
                return subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=subprocess.DEVNULL, env={"HOME": root})

            with patch.object(supervisor, "_spawn", side_effect=spawn) as launch, \
                    patch.object(supervisor, "_publish", side_effect=publish_and_signal):
                thread = threading.Thread(target=supervisor._serve, daemon=True)
                thread.start()
                try:
                    self.assertTrue(published.wait(8), "startup did not publish a host-check report")
                    self.assertEqual(supervisor.generation, 1)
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

    def test_HC1_notice_keys_are_private_digests_and_survive_restart(self):
        with tempfile.TemporaryDirectory() as root:
            report = hostcheck.HostChecks._failed("synthetic private detail")
            first = hostcheck.HostChecks(root, Mock())
            first._publish(report)
            self.assertEqual(len(first.take_notices()), 9)
            path = Path(root) / hostcheck.NOTICE_FILE
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            keys = json.loads(path.read_bytes())
            self.assertEqual(len(keys), 9)
            self.assertTrue(all(hostcheck.SHA256.fullmatch(key) for key in keys))
            second = hostcheck.HostChecks(root, Mock())
            second._publish(report)
            self.assertEqual(second.take_notices(), [])
            report["findings"][0]["summary"] = "new finding"
            second._publish(report)
            self.assertEqual([n["summary"] for n in second.take_notices()], ["new finding"])

    def test_HC1_default_clock_includes_suspend(self):
        with tempfile.TemporaryDirectory() as root:
            check = hostcheck.HostChecks(root, Mock())
            with patch.object(hostcheck.time, "clock_gettime", return_value=17) as clock:
                self.assertEqual(check.clock(), 17)
                clock.assert_called_once_with(hostcheck.time.CLOCK_BOOTTIME)

    def test_HC1_malformed_finding_yields_all_unknown_and_supervisor_restarts(self):
        with tempfile.TemporaryDirectory() as root:
            good = hostcheck.HostChecks._failed("fixture")
            bad = json.loads(json.dumps(good))
            bad["findings"][0]["action"] = []

            def spawn(report):
                code = "import sys; print('ready', flush=True); sys.stdin.buffer.readline(); print(sys.argv[1], flush=True)"
                return subprocess.Popen([sys.executable, "-IB", "-c", code, json.dumps(report)],
                                        stdin=subprocess.PIPE, stdout=subprocess.PIPE)

            check = hostcheck.HostChecks(root, Mock())
            check.requested = True
            with patch.object(check, "_spawn", side_effect=lambda: spawn(reports.pop(0))) as launch:
                reports = [bad, good]
                thread = threading.Thread(target=check._serve)
                thread.start()
                try:
                    with check.condition:
                        self.assertTrue(check.condition.wait_for(lambda: check.generation == 1, 8))
                    self.assertEqual(check.report["findings"], hostcheck.checker.failed_all("supervisor unavailable"))
                    self.assertEqual(check.check(), good)
                    self.assertEqual(launch.call_count, 2)
                finally:
                    check.close()
                    thread.join(8)
                self.assertFalse(thread.is_alive())

    def test_HC1_partial_reply_times_out_and_next_request_respawns(self):
        with tempfile.TemporaryDirectory() as root:
            check = hostcheck.HostChecks(root, Mock(), timeout=0.5)
            check.requested = True
            good = hostcheck.HostChecks._failed("recovered")
            stalled = "import os; os.write(1, b'ready\\n'); os.read(0, 6); os.write(1, b'{'); os.read(0, 1)"
            fixed = "import sys; print('ready', flush=True); sys.stdin.buffer.readline(); print(sys.argv[1], flush=True)"
            scripts = [stalled, fixed]

            def spawn():
                return subprocess.Popen([sys.executable, "-IB", "-c", scripts.pop(0), json.dumps(good)],
                                        stdin=subprocess.PIPE, stdout=subprocess.PIPE)

            with patch.object(check, "_spawn", side_effect=spawn) as launch:
                thread = threading.Thread(target=check._serve)
                thread.start()
                try:
                    with check.condition:
                        self.assertTrue(check.condition.wait_for(lambda: check.generation == 1, 8))
                    self.assertEqual(check.report["findings"], hostcheck.checker.failed_all("supervisor unavailable"))
                    check.timeout = hostcheck.REPORT_TIMEOUT
                    self.assertEqual(check.check(), good)
                    self.assertEqual(launch.call_count, 2)
                finally:
                    check.close()
                    thread.join(8)
                self.assertFalse(thread.is_alive())

    def test_HC1_retired_supervisor_reaps_its_real_pending_child(self):
        code = """
resume, child_release, events = fds
real_waitpid = os.waitpid
pid = None

def waitpid(child, options):
    result = real_waitpid(child, options)
    if child == pid and result[0] == pid:
        os.write(events, b'c')
    return result

def run(*args):
    global pid
    if pid is None:
        pid = os.fork()
        if pid == 0:
            os.read(child_release, 1)
            os._exit(0)
        hc.UNCOLLECTED.add(pid)
    else:
        os.read(resume, 1)
    return hc.failed_all("fixture") + [hc.finding(hc.SUPERVISOR, hc.INFO, "Pending child", "", "")]

hc.os.waitpid = waitpid
hc.run = run
raise SystemExit(hc.serve(None, None, (), 0))
"""
        with ExitStack() as stack:
            root = stack.enter_context(tempfile.TemporaryDirectory())
            resume_r, resume_w = self.fixture_pipe(stack)
            child_r, child_w = self.fixture_pipe(stack)
            events_r, events_w = self.fixture_pipe(stack)
            old = self.checker_fixture(code, resume_r, child_r, events_w)
            events_w.close()
            fresh = ("import sys; print('ready', flush=True); sys.stdin.buffer.readline(); "
                     "print(sys.argv[1], flush=True)")
            good = hostcheck.HostChecks._failed("replacement")
            check = hostcheck.HostChecks(root, Mock(), timeout=0.5)
            check.requested = True
            thread = threading.Thread(target=check._serve)

            def spawn_fresh():
                return subprocess.Popen([sys.executable, "-IB", "-c", fresh, json.dumps(good)],
                                        stdin=subprocess.PIPE, stdout=subprocess.PIPE)

            supervisors = iter((lambda: old, spawn_fresh))
            try:
                with patch.object(check, "_spawn", side_effect=lambda: next(supervisors)()) as launch:
                    thread.start()
                    with check.condition:
                        self.assertTrue(check.condition.wait_for(lambda: check.generation == 1, 8))
                        self.assertEqual(check.report["findings"][-1]["check"], hostcheck.checker.SUPERVISOR)
                        check.requested = True
                        check.condition.notify_all()
                        self.assertTrue(check.condition.wait_for(lambda: check.generation == 2, 8))
                    self.assertEqual(check.report["findings"][:-1],
                                     hostcheck.checker.failed_all("supervisor unavailable"))
                    self.assertIn("retains collection", check.report["findings"][-1]["detail"])
                    check.timeout = hostcheck.REPORT_TIMEOUT
                    self.assertEqual(check.check(), good)
                    self.assertEqual(launch.call_count, 2)
                    self.assertIsNone(old.poll())
                    resume_w.close()
                    child_w.close()
                    ready, _, _ = select.select([events_r], [], [], 8)
                    self.assertTrue(ready, "retired supervisor did not collect the child")
                    self.assertEqual(events_r.read(1), b"c")
                    self.assertEqual(old.wait(timeout=8), 0)
            finally:
                resume_w.close()
                child_w.close()
                check.close()
                if thread.ident is not None:
                    thread.join(8)
                old.stdin.close()
                old.stdout.close()
                old.wait(timeout=8)
            self.assertFalse(thread.is_alive())

    def test_HC1_request_during_stalled_run_keeps_completed_findings(self):
        code = """
events, blocked = fds

def check_process(jobs, fd):
    for name, _ in jobs:
        if name != "swap":
            result = {"check": name, "findings": [hc.finding(name, hc.OK, "fixture result", "", "")]}
            os.write(fd, (json.dumps(result) + "\\n").encode())
    os.write(events, b's')
    os.read(blocked, 1)

hc.check_process = check_process
raise SystemExit(hc.serve(hc.Host("/", system="Linux"), None, (), 0.5))
"""
        with ExitStack() as stack:
            root = stack.enter_context(tempfile.TemporaryDirectory())
            events_r, events_w = self.fixture_pipe(stack)
            blocked_r, blocked_w = self.fixture_pipe(stack)
            process = self.checker_fixture(code, events_w, blocked_r)
            check = hostcheck.HostChecks(root, Mock(), timeout=2)
            check.requested = True
            wait_for = check.condition.wait_for

            def bounded(ready, timeout):
                self.assertEqual(timeout, 4)
                return wait_for(ready, timeout)

            with patch.object(check, "_spawn", return_value=process):
                thread = threading.Thread(target=check._serve)
                thread.start()
                try:
                    ready, _, _ = select.select([events_r], [], [], 8)
                    self.assertTrue(ready)
                    self.assertEqual(events_r.read(1), b"s")
                    with patch.object(check.condition, "wait_for", side_effect=bounded):
                        result = check.check()
                    self.assertEqual(check.generation, 2)
                    findings = result["findings"]
                    self.assertEqual([f["check"] for f in findings if "did not finish" in f["summary"]], ["swap"])
                    self.assertEqual([f["level"] for f in findings if f["check"] != "swap"], ["OK"] * 8)
                finally:
                    check.close()
                    thread.join(8)
                    process.wait(timeout=8)
                self.assertFalse(thread.is_alive())

    def test_HC1_exchange_deadline_begins_after_supervisor_ready(self):
        with tempfile.TemporaryDirectory() as root:
            scheduler = hostcheck.HostChecks(root, Mock(), timeout=2)
            scheduler.requested = True
            proc = Mock()
            clock = Mock(return_value=0)

            def ready(fd, deadline, limit):
                self.assertEqual((deadline, limit), (hostcheck.READY_TIMEOUT, len(hostcheck.READY)))
                clock.return_value = 4
                return hostcheck.READY

            def report(process, deadline):
                self.assertIs(process, proc)
                self.assertEqual(deadline, 6)
                scheduler.close()
                return scheduler._failed("fixture")

            with patch.object(hostcheck, "time", wraps=hostcheck.time) as time_fixture, \
                    patch.object(scheduler, "_spawn", return_value=proc), \
                    patch.object(scheduler, "_read_frame", side_effect=ready), \
                    patch.object(scheduler, "_read_report", side_effect=report), \
                    patch.object(scheduler, "_collect"):
                time_fixture.monotonic = clock
                scheduler._serve()
            self.assertEqual(scheduler.generation, 1)

    def test_HC1_manual_request_returns_all_unknown_when_scheduler_cannot_publish(self):
        with tempfile.TemporaryDirectory() as root:
            check = hostcheck.HostChecks(root, Mock(), timeout=0)
            wait_for = check.condition.wait_for

            def bounded(ready, timeout=None):
                self.assertEqual(timeout, 0)
                return wait_for(ready, timeout)

            with patch.object(check.condition, "wait_for", side_effect=bounded):
                self.assertEqual(check.check()["findings"], hostcheck.checker.failed_all("supervisor unavailable"))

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
    def compile_guard(self, root):
        binary = Path(root) / "guard"
        subprocess.run(["cc", "-std=c11", "-O2", "-Wall", "-Wextra", "-Werror", "-o", binary,
                        EGRESS_TOOLS / "guard.c"], check=True)
        return binary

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
            binary = self.compile_guard(root)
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

    @unittest.skipUnless(sys.platform == "linux" and os.uname().machine == "x86_64" and shutil.which("cc"),
                         "Linux x86-64 compiler required")
    def test_profile_egress_denies_descendant_filter_installation(self):
        source = """
#define _GNU_SOURCE
#include <linux/filter.h>
#include <linux/seccomp.h>
#include <sys/prctl.h>
#include <sys/syscall.h>
#include <sys/wait.h>
#include <unistd.h>

static int attempt(char api) {
    struct sock_filter allow[] = {BPF_STMT(BPF_RET | BPF_K, SECCOMP_RET_ALLOW)};
    struct sock_fprog program = {1, allow};
    if (prctl(PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0))
        return 2;
    return (api == 's' ? syscall(SYS_seccomp, SECCOMP_SET_MODE_FILTER, 0, &program)
                       : prctl(PR_SET_SECCOMP, SECCOMP_MODE_FILTER, &program)) == 0 ? 0 : 1;
}

int main(int argc, char **argv) {
    if (argc == 3)
        return attempt(argv[1][0]);
    pid_t child = fork();
    if (child < 0)
        return 2;
    if (!child)
        _exit(attempt(argv[1][0]));
    return waitpid(child, 0, 0) == child ? 0 : 2;
}
"""
        with tempfile.TemporaryDirectory() as root:
            guard = self.compile_guard(root)
            fixture = Path(root) / "filter"
            subprocess.run(["cc", "-Wall", "-Wextra", "-Werror", "-x", "c", "-o", fixture, "-"],
                           input=source, text=True, check=True)
            for api in ("seccomp", "prctl"):
                with self.subTest(api=api):
                    probe = subprocess.run([fixture, api, "probe"], timeout=8)
                    self.assertIn(probe.returncode, (0, 1))
                    if probe.returncode != 0:
                        self.skipTest(f"outer sandbox masks {api} filter installation")
                    result = subprocess.run([guard, "local", fixture, api],
                                            capture_output=True, text=True, timeout=8)
                    self.assertEqual(result.returncode, 126, result.stderr)
                    self.assertIn("denied_syscalls=1", result.stderr)

    @unittest.skipUnless(sys.platform == "linux" and os.uname().machine == "x86_64" and shutil.which("cc"),
                         "Linux x86-64 compiler required")
    def test_profile_egress_counts_denied_abi_even_when_parent_consumes_child_status(self):
        source = """
#include <unistd.h>
#include <sys/syscall.h>
#include <sys/wait.h>
int main(int argc, char **argv) {
    if (argc == 3) {
        int result;
        __asm__ volatile ("int $0x80" : "=a" (result) : "a" (64) : "memory");
        return result == getppid() ? 0 : 3;
    }
    pid_t pid = fork();
    if (pid < 0)
        return 1;
    if (pid)
        return waitpid(pid, 0, 0) == pid ? 0 : 1;
    if (argv[1][0] == 'c') {
        int result;
        __asm__ volatile ("int $0x80" : "=a" (result) : "a" (64) : "memory");
        _exit(result == -1 ? 0 : 2);
    }
    _exit(syscall(0x40000000 | SYS_getppid) == -1 ? 0 : 2);
}
"""
        with tempfile.TemporaryDirectory() as root:
            guard = self.compile_guard(root)
            fixture = Path(root) / "abi"
            subprocess.run(["cc", "-x", "c", "-o", fixture, "-"], input=source, text=True, check=True)
            for abi in ("compat", "x32"):
                with self.subTest(abi=abi):
                    if abi == "compat":
                        capability = subprocess.run([fixture, abi, "probe"], timeout=8)
                        if capability.returncode != 0:
                            self.skipTest("compat syscall cannot reach the guard on this host")
                    run = subprocess.run([guard, "local", fixture, abi], capture_output=True, text=True, timeout=8)
                    self.assertEqual(run.returncode, 126, run.stderr)
                    self.assertIn("denied_syscalls=1", run.stderr)

    @unittest.skipUnless(sys.platform == "linux" and os.uname().machine == "x86_64" and shutil.which("cc"),
                         "Linux x86-64 compiler required")
    def test_profile_egress_closes_inherited_descriptors_except_endpoint_role(self):
        left, role = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
        with tempfile.TemporaryDirectory() as root, left, role:
            guard = self.compile_guard(root)
            extra = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
            try:
                script = """
import os, sys
keep, lower, upper, mode = sys.argv[1:]
def fd_open(fd):
    try:
        os.fstat(int(fd))
    except OSError:
        return False
    return True
assert not fd_open(lower)
assert not fd_open(upper)
assert fd_open(keep) == (mode == 'declared role')
assert os.environ.get("UPMS_EGRESS_BACKUP_FD") == (keep if mode == "declared role" else None)
"""
                for mode, descriptor in (("local", "ignored role"), ("endpoint-gate", "no role"),
                                         ("endpoint-gate", "declared role")):
                    with self.subTest(mode=mode, descriptor=descriptor):
                        env = os.environ.copy()
                        env.pop(egress.BACKUP_ROLE_FD, None)
                        if descriptor == "declared role":
                            try:
                                self.assertEqual(role.getsockopt(socket.SOL_SOCKET, socket.SO_DOMAIN), socket.AF_UNIX)
                            except PermissionError:
                                self.skipTest("outer sandbox denies checking the role socket domain")
                        if descriptor != "no role":
                            env[egress.BACKUP_ROLE_FD] = str(role.fileno())
                        run = subprocess.run([guard, mode, sys.executable, "-IB", "-c", script,
                                              str(role.fileno()), str(left.fileno()), str(extra), descriptor],
                                             pass_fds=(left.fileno(), role.fileno(), extra), env=env,
                                             capture_output=True, text=True, timeout=8)
                        self.assertEqual(run.returncode, 0, run.stderr)
            finally:
                os.close(extra)

    @unittest.skipUnless(sys.platform == "linux" and os.uname().machine == "x86_64" and shutil.which("cc"),
                         "Linux x86-64 compiler required")
    def test_profile_egress_denies_and_classifies_netlink_separately(self):
        try:
            with socket.socket(socket.AF_NETLINK, socket.SOCK_RAW, socket.NETLINK_ROUTE):
                pass
        except PermissionError:
            self.skipTest("outer sandbox denies AF_NETLINK before the guard can count it")
        with tempfile.TemporaryDirectory() as root:
            guard = self.compile_guard(root)
            script = """
import errno, socket
try:
    socket.socket(socket.AF_NETLINK, socket.SOCK_RAW, socket.NETLINK_ROUTE)
except OSError as error:
    assert error.errno == errno.EPERM
else:
    raise AssertionError("netlink was admitted")
"""
            run = subprocess.run([guard, "local", sys.executable, "-IB", "-c", script],
                                 capture_output=True, text=True, timeout=8)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn("denied_syscalls=0", run.stderr)
            self.assertIn("denied_netlink=1", run.stderr)
