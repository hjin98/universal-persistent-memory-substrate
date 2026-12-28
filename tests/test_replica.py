"""Increment 15 branches under F-MODE replica, on isolated physical standbys."""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import psycopg
import pyrage
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from pyrage import x25519

from upms import archive, archive_ops, backup, backup_worker, canonical, config, credentials, crypto, daemon, delivery, refsize
from upms import deletion, disable_marker, keys, logged, mirror, objectstore, purge, recovery_log as rl, replica, replica_backup, replica_log
from upms.committer import Txn
from upms.errors import UpmsError
from upms.ids import new_id
from upms.objectstore import ObjectStore, ObjectUnavailable
from upms.restore import LOG_KEY_SECRET

from .base import ReplicaDbCase, database_outage
from .pgcluster import Cluster
from .test_daemon import UNIX, make_config, use_synchronous_disk_sample
from .test_recovery_log import local_fault


class Service:
    def __init__(self, root):
        self.endpoint = os.path.relpath(os.path.join(root, "log.sock"))
        self.path = os.path.join(root, "log", "secondary.log")
        self.after_append = lambda: None
        self.server = None

    def client(self):
        return replica_log.LogClient(self.endpoint)

    def start(self):
        server = replica_log.LogServer(self.endpoint, self.path,
                                       after_append=lambda: self.after_append())
        self.server = server
        self.thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01})
        self.thread.start()

    def stop(self):
        if self.server is not None:
            self.server.shutdown()
            self.server.server_close()
            self.thread.join()
            self.server = None


class ReplicaLogLogic(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="url")
        self.addCleanup(directory.cleanup)
        self.root = directory.name
        self.service = SimpleNamespace(copy=rl.FileLogCopy(os.path.join(self.root, "remote")),
                                       after_append=lambda: None)
        self.client = replica_log.LogClient(None)
        connector = patch.object(self.client, "_connect", side_effect=self.connect)
        self.addCleanup(connector.stop)
        connector.start()
        self.key = bytes(32)
        self.local = rl.FileLogCopy(os.path.join(self.root, "local"))
        self.log = rl.RecoveryLog(self.key, self.local, self.client)

    def connect(self, deadline):
        replica_log._remaining(deadline)
        service = self.service

        class ServerWire:
            def __init__(self, data, output):
                self.incoming = io.BytesIO(data)
                self.output = output

            def settimeout(self, value):
                self.timeout = value

            def sendall(self, data):
                self.output.write(data)

            def recv(self, count):
                return self.incoming.read(count)

        class ClientWire(ServerWire):
            def __enter__(self):
                return self

            def __exit__(self, *exc):
                self.incoming.close()
                self.output.close()

            def setblocking(self, value):
                self.blocking = value

            def send(self, data, flags):
                replica_log._Request(ServerWire(data, self.incoming), None, service)
                self.incoming.seek(0)
                return len(data)

        return ClientWire(b"", io.BytesIO())

    def append(self):
        return self.log.append({"kind": "commit", "decides": 100,
                                "time": "2026-11-23T02:00:00+00:00"})

    def test_p70r_known_remote_damage_blocks_writes_until_wire_repair(self):
        self.append()
        repaired = self.append()
        path = Path(self.service.copy.path)
        good = path.read_bytes()
        path.write_bytes(good[:-1] + bytes([good[-1] ^ 1]))
        self.assertFalse(self.log.prove_offsite(self.client, repaired.position, repaired.digest, repaired.position))
        for write in (self.append, self.log.flush_pending):
            with self.assertRaises(rl.LogError):
                write()
        self.assertEqual(self.local.raw(), good)
        self.assertNotEqual(path.read_bytes(), good)
        self.log.reconcile_offsite(self.client)
        self.assertEqual(path.read_bytes(), good)
        self.assertEqual(self.append().position, repaired.position + 1)
        self.assertEqual(self.local.raw(), path.read_bytes())

    def test_p70r_pending_prefix_does_not_claim_secondary_damage(self):
        self.append()
        pending = self.log.append({"kind": "commit", "decides": 200, "time": "2026-11-23T02:00:00+00:00"},
                                  flush=False)
        self.assertFalse(self.log.prove_offsite(self.client, pending.position, pending.digest, pending.position))
        self.assertFalse(self.log.repair_needed)
        self.log.flush_pending()
        self.assertTrue(self.log.prove_offsite(self.client, pending.position, pending.digest, pending.position))

    def test_p70r_stale_repair_never_truncates_a_changed_remote(self):
        self.append()
        entry = self.append()
        observed = self.service.copy.raw()
        broken = observed[:-1] + bytes([observed[-1] ^ 1])
        path = Path(self.service.copy.path)
        path.write_bytes(broken)
        trim = self.client.trim

        def changed(head, fingerprint):
            path.write_bytes(observed)
            trim(head, fingerprint)

        with patch.object(self.client, "trim", changed), self.assertRaises(rl.CopyUnavailable):
            self.log.reconcile_offsite(self.client)
        self.assertEqual(self.service.copy.raw(), observed)
        self.assertEqual(self.log.head, entry.position)

    def test_p70_damage_after_the_last_entry_reaches_the_reader_of_the_off_site_copy(self):
        """F-B62-01: the server hands out what no key authenticates, and takes only one whole frame."""
        entry = self.append()

        def proved():
            return replica.Core._log_proved(SimpleNamespace(log_copy=self.client), self.log, 1, entry.digest, 1)

        self.assertTrue(proved())
        whole, path = self.service.copy.raw(), Path(self.service.copy.path)
        for rest in (b"\xff\xff\xff\xffmore", b"\x00\x00\x00\x01x" + b"m" * 32):
            with self.subTest(rest=rest):
                path.write_bytes(whole + rest)
                self.assertEqual(self.client.frames(), [whole, rest])
                self.assertFalse(proved())
        path.write_bytes(whole)
        framed = self.local.frames()[0]
        for bad in (b"\xff\xff\xff\xff" + framed[4:], framed + b"\x00", framed[:-1]):
            with self.subTest(sent=len(bad)), self.assertRaises(rl.CopyUnavailable):
                self.client.append(2, bad)
        self.assertEqual(path.read_bytes(), whole)

    def test_offsite_loss_after_connect_sends_no_entry(self):
        for fault in (UpmsError("fenced"), OSError(5, "fixture guard")):    # none of the copy's (F-B59-02)
            with self.subTest(fault=type(fault).__name__), patch.object(
                    self.client, "while_serving", side_effect=fault), self.assertRaises(type(fault)) as refused:
                self.append()
            self.assertIs(refused.exception, fault)
        self.assertEqual(self.service.copy.frames(), [])

    def test_RL1d_service_durable_lost_ack_and_retry(self):
        def drop():
            self.assertEqual(self.local.frames(), self.service.copy.frames())
            raise OSError

        self.service.after_append = drop
        with self.assertRaises(rl.CopyUnavailable):
            self.append()
        self.assertEqual(self.log.pending, [1])
        self.assertEqual(self.client.frames(), self.local.frames())
        self.service.after_append = lambda: None
        self.log.flush_pending()
        self.assertEqual(self.log.pending, [])
        self.assertEqual(len(self.client.frames()), 1)
        with self.assertRaises(rl.PositionConflict):
            other = rl.frame(self.key, {"kind": "commit", "decides": 200, "position": 1,
                                       "previous_digest": rl.GENESIS, "time": "2026-11-23T02:00:00+00:00"})
            self.client.append(1, other.framed)

    def test_RL1h_j_remote_suffix_replaces_missing_or_torn_local_tail(self):
        entry = self.append()
        for damaged in (b"", entry.framed[:17], entry.framed[:-1] + bytes([entry.framed[-1] ^ 1])):
            with self.subTest(length=len(damaged)):
                Path(self.local.path).write_bytes(damaged)
                report = rl.reconcile(self.key, self.local, self.client)
                self.assertEqual(report.copied_to_local, [1])
                self.assertEqual(self.local.frames(), [entry.framed])
        Path(self.local.path).write_bytes(entry.framed + b"partial")
        report = rl.reconcile(self.key, self.local, self.client)
        self.assertEqual(report.local_tail_discarded, len(b"partial"))
        self.assertEqual(Path(self.local.path).read_bytes(), entry.framed)

    def test_RL1a_deadline_covers_the_whole_pending_prefix(self):
        self.log.append({"kind": "commit", "decides": 101, "time": "2026-11-23T02:00:00+00:00"}, flush=False)
        self.log.append({"kind": "commit", "decides": 102, "time": "2026-11-23T02:00:00+00:00"}, flush=False)
        deadlines = []
        send = self.client.append_until

        def observe(position, framed, deadline):
            deadlines.append(deadline)
            send(position, framed, deadline)

        with patch.object(self.client, "append_until", side_effect=observe), patch.object(rl.time, "monotonic",
                                                                                        return_value=100.0):
            self.log.flush_pending()
        self.assertEqual(deadlines, [105.0, 105.0])
        with self.assertRaises(rl.CopyUnavailable):
            self.client.append_until(2, self.local.frames()[1], 0)
        self.assertEqual(len(self.client.frames()), 2)


    def test_RL1a_deadline_expires_without_ack_even_after_durable_write(self):
        elapsed = 100.0

        def hold_response():
            nonlocal elapsed
            elapsed = 105.1

        self.service.after_append = hold_response
        entry = self.log.append({"kind": "commit", "decides": 101, "time": "2026-11-23T02:00:00+00:00"},
                                flush=False)
        with patch.object(replica_log.time, "monotonic", side_effect=lambda: elapsed):
            with self.assertRaises(rl.CopyUnavailable):
                self.log.flush_pending()
        self.assertEqual(self.log.pending, [entry.position])
        self.assertEqual(self.service.copy.frames(), [entry.framed])


class ReplicaFixture(ReplicaDbCase):
    mirror_enabled = False
    session_binding = "conservative"
    service_class = Service

    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="urp")
        self.addCleanup(scratch.cleanup)
        self.root = scratch.name
        self.service = self.service_class(self.root)
        self.addCleanup(self.service.stop)
        self.service.start()
        self.tenant = "tenant-" + new_id()[:12]
        self.cfg = make_config(self.root, self.tenant, binding=self.session_binding)
        os.makedirs(os.path.dirname(self.cfg.key_store), mode=0o700)
        self.kms = crypto.LocalKeyStore(self.cfg.key_store)
        self.kms.put_secret(LOG_KEY_SECRET, os.urandom(32))
        secondary_path = os.path.join(self.secondary.root, self.tenant + ".keys")
        self.second_kms = crypto.LocalKeyStore(secondary_path)
        self.addCleanup(Path(secondary_path).unlink, missing_ok=True)
        self.mirror = None
        if self.mirror_enabled:
            self.mirror = ObjectStore(os.path.join(self.secondary.root, self.tenant + ".payloads"))
            self.addCleanup(self.mirror.close)
        self.inst = None
        self.addCleanup(self.close_instance)
        self.start_instance(provision=True)

    def close_instance(self):
        if self.inst is not None:
            self.inst.close()
            self.inst = None

    def start_instance(self, *, provision=False, point=None):
        self.close_instance()
        core = replica.Core(replica.Standby(self.secondary_dsn),
                            self.service.client(), self.second_kms, mirror=self.mirror)
        failures = delivery.Failpoints({point: "fail"} if point is not None else {})
        self.inst = daemon.Instance(self.cfg, core_conninfo=self.core_dsn, kms=self.kms,
                                    sizer=refsize.StandInTokens(), replica=core, failpoints=failures)
        use_synchronous_disk_sample(self.inst)
        if provision:
            self.inst.hold_serving()          # provisioning commits as the serving instance would
            self.inst.committer.acquire()
            self.ids = credentials.provision(self.inst.committer, self.kms, self.inst.places, quota_bytes=1 << 30)
            config.apply(self.inst.committer, self.cfg, owner=self.ids["owner"],
                         transmitter=self.ids["services"]["cli"], request_id=new_id())
            self.inst.committer.close()
            self.inst.release_serving()
            self.secrets = {name: credentials.read_credential(self.inst.places.path(name)).hex()
                            for name in ("owner", "mcp", "cli")}
        self.inst.start()
        self.server = daemon.Daemon(self.inst)
        self.server.recheck_configuration()
        self.cli = self.connection("cli")

    def connection(self, service):
        conn = daemon.Connection(self.server, daemon.Peer(os.getpid(), os.getuid(), os.getgid()))
        conn.hello({"op": "hello", "owner_credential": self.secrets["owner"],
                    "transmitter_credential": self.secrets[service]})
        return conn

    def call(self, op, *, conn=None, **args):
        return (self.cli if conn is None else conn).handle({"id": 1, "op": op, "args": args})

    def backup_args(self, enabled, **extra):
        status = self.call("backup_status")["result"]["configuration"]
        return {"credential": self.secrets["owner"], "reason": "synthetic fixture", "request_id": new_id(),
                "replica_enabled": enabled, "expected_revision": 0 if status is None else status["revision_no"],
                **extra}

    def set_replica(self, enabled, **extra):
        return self.call("backup_config_set", **self.backup_args(enabled, **extra))

    def wait_standby(self):
        with psycopg.connect(self.core_dsn, autocommit=True) as primary:
            self.inst.replica.confirm(primary, self.tenant)

    def enable(self, **extra):
        response = self.set_replica(True, **extra)
        self.assertIn("result", response)
        self.wait_standby()
        return response["result"]

    def capture(self, request=None):
        return self.call("capture_direct", request_id=request or new_id(), text="Synthetic durability fixture.")

    def recall(self, conn, revision):
        return self.call("expand", conn=conn, revision=revision, detail="full")

    def mcp_session(self):
        conn = self.connection("mcp")
        response = self.call("session_open", conn=conn, request_id=new_id(),
                             integration={"name": "codex", "build": "fixture"})
        self.assertIn("result", response)
        return conn

    def halt_standby(self):
        self.secondary.halt()
        self.addCleanup(self.resume_standby)

    def resume_standby(self):
        if not os.path.exists(os.path.join(self.secondary.data, "postmaster.pid")):
            self.secondary.resume()

    def marker_targets(self):
        local, remote = (Path(self.root) / part for part in ("archive-local", "archive-remote"))
        local.mkdir()
        remote.mkdir()
        config_dir = Path(self.cfg.owner_dir) / "backup"
        config_dir.mkdir(mode=0o700)
        rclone_config = config_dir / "rclone.conf"
        rclone_config.write_text("[fixture]\ntype = local\n")
        rclone_config.chmod(0o600)
        settings = [
            {"target_id": new_id(), "class": "local", "policy": "single", "locator": {"path": str(local)}},
            {"target_id": new_id(), "class": "remote", "policy": "dated", "keep_latest": 1,
             "locator": {"remote": "fixture", "path": str(remote), "backend": "local"}},
        ]
        offer = backup.offer_kit(self.kms, self.tenant)
        self.cli._kit_public = (offer.kit.recovery_recipient, offer.kit.signing_public_key, offer.code)
        self.enable(targets=settings, confirmation=offer.code)
        return local, remote, offer.kit


@unittest.skipUnless(UNIX, "the independent log-copy endpoint needs Unix sockets")
class ReplicaCases(ReplicaFixture):
    def test_p70r_final_open_checks_the_reconciled_floor_in_each_start(self):
        self.enable()
        for enabled in (False, True, None):
            with self.subTest(replica=enabled):
                if enabled is not None:
                    self.assertIn("result", self.set_replica(enabled))
                self.close_instance()
                local = Path(self.cfg.local_log)
                whole = local.read_bytes()
                frames, _ = rl.read_frames(whole)
                self.assertGreater(len(frames), 1)
                if enabled is None:
                    self.service.stop()

                def shorten(*args, **kwargs):
                    local.write_bytes(b"".join(frames[:-1]))
                    return rl.RecoveryLog(*args, **kwargs)

                with patch.object(daemon, "RecoveryLog", side_effect=shorten), self.assertRaises(rl.LogError):
                    self.start_instance()
                self.assertIsNone(self.inst.logged)
                self.close_instance()
                local.write_bytes(whole)
                if enabled is None:
                    self.service.start()
                self.start_instance()

    def test_p70r_start_repairs_secondary_from_the_proved_primary(self):
        self.enable()
        self.assertIn("result", self.set_replica(True))
        self.close_instance()
        good = Path(self.cfg.local_log).read_bytes()
        remote = Path(self.service.path)
        remote.write_bytes(good[:-1] + bytes([good[-1] ^ 1]))
        self.start_instance()
        self.assertEqual(remote.read_bytes(), good)
        log = self.inst.logged.log
        remote.write_bytes(good[:-1] + bytes([good[-1] ^ 1]))
        self.assertFalse(self.inst.replica._log_proved(log, *log.frontier[:2], log.head))
        self.inst.retry_replica()
        self.assertEqual(remote.read_bytes(), good)
        self.assertIn("result", self.capture())

    def test_W67_confirmed_commit_can_decide_without_the_standby(self):
        self.enable()
        target = self.capture()["result"]["result"]["revision_id"]
        args = {"target_revision": target, "retraction": True, "request_id": new_id()}
        ops = self.inst.logged
        position = ops.log.head + 1

        append = ops.log.append

        def block_decision(body, **options):
            if body["kind"] in rl.DECISION_KINDS:
                raise rl.CopyUnavailable
            return append(body, **options)

        with patch.object(ops.log, "append", side_effect=block_decision):
            first = self.call("correct", **args)
        pending = {"error": "recovery_log_unavailable", "pending": True, "request_id": args["request_id"]}
        self.assertEqual(json.loads(first["result"]["envelope"])["error"], pending)
        self.assertEqual(self.sql("SELECT outcome FROM canonical.idempotency WHERE tenant_id = %s AND log_position = %s",
                                  (self.tenant, position), dsn=self.secondary_dsn), [("committed",)])
        self.assertNotIn(position, ops.log.resolved())
        self.halt_standby()
        self.assertEqual(self.call("correct", **args), {"id": 1, "error": "release_unavailable"})
        decision = ops.log.resolved()[position]
        self.assertEqual(decision.body["kind"], "commit")
        self.assertNotIn(decision.position, ops.log.pending)
        self.resume_standby()
        with patch.object(self.inst.committer, "open_result", side_effect=UpmsError("replica_unavailable")):
            blocked = self.call("correct", **args)
        self.assertEqual(json.loads(blocked["result"]["envelope"])["error"], {
            "error": "replica_unavailable", "request_id": args["request_id"], "outcome": "committed",
            "result_available": False})
        self.assertTrue(json.loads(self.call("correct", **args)["result"]["envelope"])["result"]["replayed"])

    def test_W67_unconfirmed_local_commit_cannot_decide(self):
        self.enable()
        target = self.capture()["result"]["result"]["revision_id"]
        self.wait_standby()
        admin = self.secondary.conninfo(self.dbname)
        self.sql("SELECT pg_wal_replay_pause()", dsn=admin)
        self.addCleanup(self.sql, "SELECT pg_wal_replay_resume()", dsn=admin)
        args = {"target_revision": target, "retraction": True}
        request = new_id()
        ops = self.inst.logged
        position = ops.log.head + 1
        with self.assertRaises(UpmsError) as blocked:
            ops.run(principal=self.ids["owner"], request_id=request, operation="correction",
                    args={**args, "actor_session": None})
        self.assertEqual(blocked.exception.to_dict(),
                         {"error": "replica_unavailable", "pending": True, "request_id": request})
        query = "SELECT outcome FROM canonical.idempotency WHERE tenant_id = %s AND log_position = %s"
        self.assertEqual(self.sql(query, (self.tenant, position)), [("committed",)])
        self.assertEqual(self.sql(query, (self.tenant, position), dsn=self.secondary_dsn), [])
        self.assertEqual(self.call("correct", request_id=request, **args), {"id": 1, "error": "release_unavailable"})
        self.assertNotIn(position, ops.log.resolved())
        self.sql("SELECT pg_wal_replay_resume()", dsn=admin)
        self.assertIn("result", self.call("correct", request_id=request, **args))
        self.assertEqual(ops.log.resolved()[position].body["kind"], "commit")

    def test_RL1a_log_only_outage_does_not_block_capture_or_release(self):
        enable = self.backup_args(True)
        self.assertIn("result", self.call("backup_config_set", **enable))
        mcp = self.mcp_session()
        update = self.backup_args(True)
        self.service.stop()
        self.assertEqual(self.call("backup_config_set", **update),
                         {"id": 1, "error": "recovery_log_unavailable",
                          "pending": True, "request_id": update["request_id"]})
        self.assertIn("result", self.call("backup_config_set", **enable))
        got = self.capture()["result"]["result"]["revision_id"]
        out = self.recall(mcp, got)["result"]
        self.assertIn("Synthetic durability fixture.", out["content"])
        self.assertIsNotNone(out["right_id"])
        self.assertIn("result", self.call("begin_send", conn=mcp, right_id=out["right_id"]))
        self.assertIn("result", self.call("end_send", conn=mcp, right_id=out["right_id"]))
        self.assertEqual(self.call("backup_config_set", **update)["error"], "recovery_log_unavailable")
        self.service.start()
        self.inst.retry_replica()
        self.assertIn("result", self.call("backup_config_set", **update))
        self.assertEqual(self.inst.logged.log.pending, [])

    def test_RL1b_c_standby_and_shared_outages_withhold_acknowledgement_and_release(self):
        self.enable()
        mcp = self.mcp_session()
        existing = self.capture()["result"]["result"]["revision_id"]
        right = self.recall(mcp, existing)["result"]["right_id"]
        self.assertIsNotNone(right)
        request = new_id()
        update = self.backup_args(True)
        self.halt_standby()
        self.assertEqual(self.capture(request)["error"], "replica_unavailable")
        # The send control does not account for its refusal with another release.
        self.assertEqual(self.call("begin_send", conn=mcp, right_id=right),
                         {"id": 1, "error": "release_unavailable"})
        self.assertEqual(self.recall(mcp, existing), {"id": 1, "error": "release_unavailable"})
        self.assertEqual(self.call("backup_config_set", **update), {"id": 1, "error": "release_unavailable"})
        self.service.stop()
        self.assertEqual(self.capture(request)["error"], "replica_unavailable")
        self.assertEqual(self.recall(mcp, existing), {"id": 1, "error": "release_unavailable"})
        self.service.start()
        self.resume_standby()
        self.inst.retry_replica()
        saved = self.capture(request)["result"]
        self.assertEqual(saved["outcome"], "committed")
        self.assertEqual(self.capture(request)["result"]["result"], saved["result"])

    def test_RL1f_g_each_copy_precedes_its_ack_and_existing_outcome_is_reused(self):
        self.enable()
        update = self.backup_args(True)
        before = update["expected_revision"]
        seen = []

        def observe():
            # The copy's callback runs after file fsync and before its response.
            # Reading through an independent connection observes step 3 only in step 4.
            current = self.sql("SELECT max(revision_no) FROM canonical.backup_config WHERE tenant_id = %s",
                               (self.tenant,))[0][0]
            seen.append(current)
            if len(seen) == 2:
                raise OSError

        self.service.after_append = observe
        result = self.call("backup_config_set", **update)
        self.assertEqual(seen, [before, before + 1])
        self.assertEqual(result["error"], "recovery_log_unavailable")
        self.assertEqual(result["request_id"], update["request_id"])
        local = self.inst.logged.log
        self.assertEqual(local.pending, [local.head])
        self.assertEqual(rl.FileLogCopy(self.service.path).frames(), local.local.frames())
        self.service.after_append = lambda: None
        self.start_instance()
        self.assertIn("result", self.call("backup_config_set", **update))
        self.assertEqual(self.inst.logged.log.head, local.head)

    def test_RL1e_f_g_i_startup_decides_after_each_interruption(self):
        self.enable()

        def uncertain_append(copy):
            def write_then_report_failure(position, framed):
                copy(position, framed)
                raise rl.CopyUnavailable(copy="local", reason="io_error")
            return write_then_report_failure

        for point, offsite_extra, committed in (
                ("replica.after_local_append", 0, False),
                ("replica.before_canonical", 1, False),
                ("replica.before_decision", 1, True),
                (None, 0, False)):
            with self.subTest(point=point):
                update = self.backup_args(True)
                before = self.inst.logged.log.head
                if point is None:
                    local = self.inst.logged.log.local
                    with patch.object(local, "append", side_effect=uncertain_append(local.append)):
                        pending = self.call("backup_config_set", **update)
                    self.assertEqual({k: pending.get(k) for k in ("error", "pending", "request_id")},
                                     {"error": "recovery_log_unavailable", "pending": True,
                                      "request_id": update["request_id"]})
                else:
                    failures = delivery.Failpoints({point: "fail"})
                    self.inst.replica.hook = failures.hit
                    with self.assertRaises(delivery._Injected):
                        self.call("backup_config_set", **update)
                self.assertEqual(self.inst.logged.log.head, before + 1)
                self.assertEqual(len(self.inst.replica.log_copy.frames()), before + offsite_extra)
                with psycopg.connect(self.core_dsn, autocommit=True) as primary:
                    self.assertEqual(backup.current_config(primary, self.tenant)["revision_no"],
                                     update["expected_revision"] + int(committed))
                self.start_instance()
                receipt = self.call("backup_config_set", **update)["result"]
                self.assertEqual(receipt["revision_no"], update["expected_revision"] + 1)
                self.assertEqual(self.inst.logged.log.head, before + 2)

    def test_RL1b_native_sync_commit_uses_bound_standby(self):
        self.enable()
        setting = self.inst.committer.internal(
            lambda txn: txn.conn.execute("SHOW synchronous_commit").fetchone()[0])
        self.assertEqual(setting, "on")
        self.assertEqual(self.sql("SELECT sync_state FROM pg_stat_replication WHERE application_name = %s",
                                  (replica.STANDBY_NAME,)), [("sync",)])
        revision = self.capture()["result"]["result"]["revision_id"]
        self.assertEqual(self.sql("SELECT revision_id FROM canonical.event WHERE revision_id = %s",
                                  (revision,), dsn=self.secondary_dsn), [(revision,)])

    def test_RL1b_local_commit_remains_unacknowledged_until_replay(self):
        self.enable()
        update = self.backup_args(True)
        standby_admin = self.secondary.conninfo(self.dbname)
        self.sql("SELECT pg_wal_replay_pause()", dsn=standby_admin)
        self.addCleanup(self.sql, "SELECT pg_wal_replay_resume()", dsn=standby_admin)
        response = self.call("backup_config_set", **update)
        self.assertEqual(response, {"id": 1, "error": "release_unavailable"})
        with psycopg.connect(self.core_dsn, autocommit=True) as primary:
            self.assertEqual(backup.current_config(primary, self.tenant)["revision_no"], 2)
        self.assertEqual(self.call("backup_config_set", **update), {"id": 1, "error": "release_unavailable"})
        self.sql("SELECT pg_wal_replay_resume()", dsn=standby_admin)
        self.inst.retry_replica()
        self.assertIn("result", self.call("backup_config_set", **update))

    def test_BK6_disable_overtakes_pending_work_and_signed_marker_survives_restart(self):
        targets = []
        for item in ("one", "two", "absent"):
            target = os.path.join(self.root, item)
            if item != "absent":
                os.mkdir(target)
            targets.append({"target_id": new_id(), "class": "local", "policy": "single",
                            "locator": {"path": target}})
        offer = backup.offer_kit(self.kms, self.tenant)
        self.cli._kit_public = (offer.kit.recovery_recipient, offer.kit.signing_public_key, offer.code)
        self.enable(targets=targets, confirmation=offer.code)
        queued = self.backup_args(True)
        self.service.stop()
        self.halt_standby()
        self.assertIn("error", self.call("backup_config_set", **queued))
        failures = delivery.Failpoints({"replica.mid_disable": "fail"})
        self.inst.replica.hook = failures.hit
        request = self.backup_args(False)
        with self.assertRaises(delivery._Injected):
            self.call("backup_config_set", **request)
        self.start_instance()
        self.assertFalse(self.inst.replica.active)
        self.inst.archives.publish_disable_markers()
        entries = self.inst.logged.log.entries()
        disabled = next(e for e in entries if e.body["kind"] == "backup_config"
                        and not e.body["replayable_state"]["replica_enabled"])
        decisions = self.inst.logged.log.resolved()
        self.assertEqual(decisions[disabled.position].body["kind"], "commit")
        self.assertGreater(decisions[disabled.position - 1].position, decisions[disabled.position].position)
        self.assertIn("result", self.capture())
        for setting in targets[:2]:
            marker, = Path(setting["locator"]["path"]).glob("*.upmsmark")
            doc = json.loads(marker.read_bytes())
            self.assertEqual(doc["marker"]["position"], disabled.position)
            self.assertEqual(doc["marker"]["instance"], self.tenant)
            self.assertTrue(doc["marker"]["time"].endswith("+00:00"))
            key = self.kms.get_secret(archive.SIGNING_SECRET)
            Ed25519PrivateKey.from_private_bytes(key).public_key().verify(
                bytes.fromhex(doc["signature"]), disable_marker.DOMAIN + canonical.dumps(doc["marker"]))

    def test_BK6_restart_resynchronizes_but_core_is_not_full_protection(self):
        self.enable()
        offsite_prefix = self.inst.replica.log_copy.frames()
        self.assertIn("result", self.set_replica(False))
        self.halt_standby()
        self.service.stop()
        revision = self.capture()["result"]["result"]["revision_id"]
        self.start_instance(point="replica.mid_resync")
        with self.assertRaises(delivery._Injected):
            self.set_replica(True)
        self.start_instance()
        pending = self.call("backup_status")["result"]
        self.assertTrue(pending["configured_replica"])
        self.assertEqual(pending["mode"], "replica")
        self.assertEqual(pending["replica_core"], "resynchronizing")
        self.assertEqual(pending["would_lose"]["row"], "none")
        self.assertEqual(self.capture()["error"], "recovery_log_unavailable")
        self.assertTrue(self.inst.replica.startup_pending,
                        "unreachable off-site log must leave startup reconciliation pending")
        self.resume_standby()
        self.service.start()
        local_before_retry = self.inst.logged.log.local.frames()
        self.assertGreater(len(local_before_retry), len(offsite_prefix))
        self.assertTrue(local_before_retry[:len(offsite_prefix)] == offsite_prefix,
                        "local gap must extend the original off-site prefix")
        self.assertTrue(self.inst.replica.log_copy.frames() == offsite_prefix,
                        "the off-site log must still lack the gap before retry")
        self.inst.retry_replica()
        self.assertTrue(self.inst.replica.log_copy.frames()[:len(local_before_retry)] == local_before_retry,
                        "startup reconciliation must copy the complete pre-retry chain")
        ready = self.call("status")["result"]["protection"]
        self.assertEqual(ready["replica_core"], "core_synchronized")
        self.assertFalse(ready["replica_synchronized"])
        self.assertEqual(ready["mode"], "replica")
        self.assertEqual(ready["warnings"], ["no_verified_off_machine_copy"])   # core §12.7: this one does not count yet
        self.assertEqual(ready["would_lose"]["row"], "none")
        with psycopg.connect(self.core_dsn, autocommit=True) as primary:
            self.assertEqual(backup.protection(primary, self.tenant, replica_synchronized=True)
                             ["would_lose"]["row"], "replica")
        self.assertEqual(self.sql("SELECT revision_id FROM canonical.event WHERE revision_id = %s",
                                  (revision,), dsn=self.secondary_dsn), [(revision,)])
        self.assertEqual(self.inst.replica.log_copy.frames(), self.inst.logged.log.local.frames())

    def test_BK6_committed_enable_survives_lost_reply_in_live_daemon(self):
        for background_first in (False, True):
            with self.subTest(background_first=background_first):
                request = self.backup_args(True)
                self.halt_standby()
                self.lose_switch_reply(request)
                self.assertTrue(self.inst.replica.active)
                self.assertTrue(self.kms.secondary_current())
                self.assertIs(self.inst.logged.log.offsite, self.inst.replica.log_copy)
                self.assertEqual(self.capture()["error"], "replica_unavailable")
                self.resume_standby()
                if background_first:
                    self.inst.retry_replica()
                    self.assert_switch_decided(request)
                result = self.call("backup_config_set", **request)["result"]
                self.assertEqual(result["revision_no"], request["expected_revision"] + 1)
                self.inst.retry_replica()
                self.assert_switch_decided(request)
                self.assertIn("result", self.capture())
                self.assertIn("result", self.set_replica(False))
                self.assertIn("result", self.call("backup_config_set", **request))
                self.assertFalse(self.inst.replica.active)

    def test_BK6_committed_disable_survives_lost_reply_in_live_daemon(self):
        for background_first in (False, True):
            with self.subTest(background_first=background_first):
                self.enable()
                request = self.backup_args(False)
                self.halt_standby()
                self.service.stop()
                self.lose_switch_reply(request)
                self.assertFalse(self.inst.replica.active)
                self.assertFalse(self.kms.secondary_current())
                self.assertIsNone(self.inst.logged.log.offsite)
                self.assertIn("result", self.capture())
                if background_first:
                    self.inst.retry_replica()
                    self.assert_switch_decided(request)
                result = self.call("backup_config_set", **request)["result"]
                self.assertEqual(result["revision_no"], request["expected_revision"] + 1)
                self.inst.retry_replica()
                self.assert_switch_decided(request)
                self.service.start()
                self.resume_standby()
                self.enable()
                self.assertIn("result", self.call("backup_config_set", **request))
                self.assertTrue(self.inst.replica.active)
                self.assertIn("result", self.set_replica(False))

    def lose_switch_reply(self, request):
        def lose_reply(point):
            if point != "replica.after_switch_commit":
                return
            with psycopg.connect(self.core_dsn, autocommit=True) as primary:
                cfg = backup.current_config(primary, self.tenant)
                self.assertEqual(cfg["revision_no"], request["expected_revision"] + 1)
                self.assertEqual(cfg["replica_enabled"], request["replica_enabled"])
            self.assertNotEqual(self.inst.replica.active, request["replica_enabled"])
            raise psycopg.OperationalError("injected lost COMMIT reply")

        instance = self.inst
        with patch.object(instance.replica, "hook", side_effect=lose_reply), self.assertRaises(psycopg.OperationalError):
            self.call("backup_config_set", **request)
        self.assertIs(self.inst, instance)

    def assert_switch_decided(self, request):
        binding = self.inst.committer.binding(self.ids["owner"], request["request_id"], "backup_config", {})
        log = self.inst.logged.log
        positions = [e.position for e in log.entries()
                     if e.body.get("request_binding", {}).get("request_ref") == binding["request_ref"]]
        self.assertEqual(len(positions), 1)
        self.assertEqual(log.resolved()[positions[0]].body["kind"], "commit")

    def test_RL1_disabled_replica_binding_propagates_startup_kms_failure(self):
        request = self.backup_args(False)
        with patch.object(self.inst.logged, "_resolve", side_effect=OSError("injected interruption")):
            with self.assertRaises(OSError):
                self.call("backup_config_set", **request)

        def unavailable(*_):
            self.assertTrue(self.inst.replica.startup_replay)
            self.assertFalse(self.inst.replica.active)
            raise crypto.KmsUnavailable("fixture")

        with patch.object(self.kms, "wrap", side_effect=unavailable), self.assertRaises(crypto.KmsUnavailable):
            self.start_instance()
        self.assertIsNone(self.inst.archives)
        self.start_instance()
        self.assertIn("result", self.call("backup_config_set", **request))
        self.assertFalse(self.inst.replica.startup_replay)

    def test_C18_37_a_start_whose_replay_the_database_blocks_names_it_until_a_later_round(self):
        """Amendment 26 (D-237): the instance stays up and closed, as for every other step that a later round repeats."""
        self.enable()
        with patch.object(logged.LoggedOperations, "_resolve_before", side_effect=database_outage()):
            self.start_instance()                               # the replica is known to be enabled before the replay
            for _ in ("the first replay", "a repeated one"):
                self.assertEqual(self.capture(), {"id": 1, "error": "payload_unavailable", "reason": "database"})
                with self.assertRaises(psycopg.OperationalError):
                    self.inst.retry_replica()
        with patch.object(logged.LoggedOperations, "_resolve_before", side_effect=psycopg.OperationalError("fixture")), \
                self.assertRaises(psycopg.OperationalError):
            self.start_instance()                               # an error of the program is no outage
        self.start_instance()
        self.assertIn("result", self.capture())

    def test_p66r_a_database_session_lost_before_replica_activation_keeps_start_closed(self):
        self.enable()
        reconcile = logged.LoggedOperations._reconcile_replica_configuration

        def end_session(ops, conn):
            self.assertFalse(ops.replica.active)
            self.sql("SELECT pg_terminate_backend(%s, 5000)", (conn.info.backend_pid,))
            return reconcile(ops, conn)

        with patch.object(logged.LoggedOperations, "_reconcile_replica_configuration", end_session):
            self.start_instance()
            self.assertEqual(self.capture(), {"id": 1, "error": "payload_unavailable", "reason": "database"})
            self.assertTrue(self.inst.replica.startup_replay)
            self.assertFalse(self.inst.replica.active)
        self.inst.retry_replica()
        self.assertTrue(self.inst.replica.active)
        self.assertIn("result", self.capture())

    def test_RL1h_j_unreachable_copy_refuses_start_after_torn_or_missing_local_tail(self):
        self.enable()
        self.assertIn("result", self.set_replica(True))
        good = Path(self.cfg.local_log).read_bytes()
        frames, _ = rl.read_frames(good)
        self.assertEqual(len(frames), 4)
        self.service.stop()
        for damage in (good[:-1], b"", b"".join(frames[:-2])):
            with self.subTest(size=len(damage)):
                self.close_instance()
                Path(self.cfg.local_log).write_bytes(damage)
                with self.assertRaises(rl.LogError):
                    self.start_instance()
                self.assertIsNone(self.inst.logged)
                self.assertIsNone(self.inst.archives)
                self.assertEqual(Path(self.cfg.local_log).read_bytes(), damage)
        self.service.start()
        self.start_instance()
        self.assertIn("result", self.capture())

    def test_p70_two_copies_that_both_lack_a_recorded_entry_refuse_the_start(self):
        """F-B62-01, D4 §14.2: the off-site copy answers, is whole, and ends before an entry that the store names."""
        self.enable()
        self.assertIn("result", self.set_replica(True))
        self.close_instance()
        good = Path(self.cfg.local_log).read_bytes()
        frames, _ = rl.read_frames(good)
        shorter = b"".join(frames[:-2])
        damaged = shorter + frames[-2][:-1] + bytes([frames[-2][-1] ^ 1]) + frames[-1]
        Path(self.service.path).write_bytes(shorter)
        for local in (damaged, shorter):
            with self.subTest(size=len(local)):
                Path(self.cfg.local_log).write_bytes(local)
                with self.assertRaises(rl.LogError):
                    self.start_instance()
                self.assertEqual((Path(self.cfg.local_log).read_bytes(), Path(self.service.path).read_bytes()), (local, shorter))
                self.close_instance()
        Path(self.service.path).write_bytes(good)
        self.start_instance()
        self.assertEqual(Path(self.cfg.local_log).read_bytes()[:len(good)], good)

    def test_p54l_a_local_fault_at_the_start_is_no_outage_of_the_copy(self):
        """F-B48-04: the off-site copy answers, so the start does not go on as if it did not (D4 §14.2)."""
        self.enable()
        self.assertIn("result", self.set_replica(True))
        self.close_instance()
        with patch.object(daemon, "reconcile", side_effect=rl.CopyUnavailable(copy="local", reason="io_error")), \
                self.assertRaises(rl.CopyUnavailable) as refused:
            self.start_instance()
        self.assertEqual(refused.exception.copy, "local")
        self.start_instance()
        self.assertIn("result", self.capture())

    def test_BK6_frame_boundary_media_loss_stops_serving_on_position_conflict(self):
        self.enable()
        local = Path(self.cfg.local_log)
        old_prefix = local.read_bytes()
        request = self.backup_args(True)
        point = delivery.Failpoints({"replica.before_canonical": "fail"})
        with patch.object(self.inst.replica, "hook", side_effect=point.hit):
            with self.assertRaises(delivery._Injected):
                self.call("backup_config_set", **request)
        remote_frames = self.inst.replica.log_copy.frames()
        self.assertEqual(len(remote_frames), len(rl.read_frames(old_prefix)[0]) + 1)
        self.close_instance()
        local.write_bytes(old_prefix)
        self.service.stop()
        self.start_instance()
        self.assertEqual(self.capture()["error"], "recovery_log_unavailable")
        self.assertIn("result", self.set_replica(False))
        # This fixture has no retry thread. The response must complete the
        # local-only startup pass for the very next operation.
        self.assertFalse(self.inst.replica.startup_replay)
        self.assertIsNone(self.inst.logged.log.offsite)
        self.assertIn("result", self.capture())
        self.service.start()
        # After the conflict nothing commits, so the refusal has no entry and names nothing (D4 §13.1).
        self.assertEqual(self.set_replica(True), {"id": 1, "error": "release_unavailable"})
        self.assertTrue(self.inst.replica.log_conflicted)
        self.assertEqual(self.call("backup_status")["result"]["replica_core"], "log_conflict")
        self.assertEqual(self.capture(), {"id": 1, "error": "recovery_log_unavailable", "reason": "log_conflict"})
        with self.assertRaises(rl.PositionConflict):
            self.inst.retry_replica()
        self.assertEqual(self.inst.replica.log_copy.frames(), remote_frames)

    @unittest.skipUnless(shutil.which("rclone"), "requires the F-REMOTE local backend")
    def test_BK6_interrupted_marker_transfer_recovers_local_and_remote_worker(self):
        local, remote, _ = self.marker_targets()
        self.assertIn("result", self.set_replica(False))

        def interrupted_move(path):
            def move(target, staged, final):
                partial = Path(self.root) / "interrupted"
                partial.write_bytes((path / staged).read_bytes()[:17])
                target.put(str(partial), final)
                raise OSError("injected interruption during transfer")
            return move

        with patch.object(backup.LocalTarget, "move", interrupted_move(local)), \
                patch.object(backup_worker.Remote, "move", interrupted_move(remote)):
            self.inst.archives.publish_disable_markers()
        for path in (local, remote):
            (failed,) = path.glob("*.upmsmark")
            self.assertEqual(len(failed.read_bytes()), 17)
            self.assertTrue(Path(str(failed) + ".partial").is_file())
        self.inst.archives.publish_disable_markers()
        expected = []
        for path in (local, remote):
            (marker,) = path.iterdir()
            expected.append(marker.read_bytes())
            doc = json.loads(expected[-1])
            signing = self.kms.get_secret(archive.SIGNING_SECRET)
            Ed25519PrivateKey.from_private_bytes(signing).public_key().verify(
                bytes.fromhex(doc["signature"]), disable_marker.DOMAIN + canonical.dumps(doc["marker"]))
        self.assertEqual(expected[0], expected[1])

    def test_V4_X18_new_scope_key_is_secondary_durable_before_first_wrap(self):
        store = ObjectStore(str(Path(self.secondary.root) / (self.tenant + ".v4-payloads")))
        self.addCleanup(store.close)
        self.inst.replica.mirror = store
        self.enable()
        scope = self.cli._home_scope()
        old = self.sql("SELECT scope_key_ref FROM canonical.scope WHERE scope_id = %s", (scope,))[0][0]
        write = self.second_kms._receive_state
        checked = []

        def unavailable(state):
            new = set(state) - set(self.kms._load())
            self.assertEqual(len(new), 1)
            checked.extend(new)
            raise crypto.KmsUnavailable("replica")

        with patch.object(self.second_kms, "_receive_state", side_effect=unavailable):
            self.assertEqual(self.call("scope_key_rotate", scope=scope)["error"], "payload_unavailable")
            self.assertIn("result", self.capture())
        self.assertEqual(len(checked), 1)
        self.assertFalse(self.kms.has_scope_key(checked[0]))
        self.assertEqual(self.sql("SELECT scope_key_ref FROM canonical.scope WHERE scope_id = %s",
                                  (scope,)), [(old,)])
        with patch.object(self.second_kms, "_receive_state", wraps=write):
            new = self.call("scope_key_rotate", scope=scope)["result"]["live"]
        self.assertTrue(self.second_kms.has_scope_key(new))
        self.assertEqual(self.second_kms.get_secret(LOG_KEY_SECRET), self.kms.get_secret(LOG_KEY_SECRET))
        self.assertEqual(credentials.server_key(self.second_kms), credentials.server_key(self.kms))
        capture = self.capture()
        self.assertIn("result", capture)
        self.assertTrue(store.exists(capture["result"]["result"]["revision_id"]))


@unittest.skipUnless(UNIX, "the independent log-copy endpoint needs Unix sockets")
class ReplicaArchiveCase(ReplicaFixture):
    """Keep the archive round trip in a dedicated single-tenant database (F-I7-01)."""

    @unittest.skipUnless(shutil.which("rclone"), "requires the F-REMOTE local backend")
    def test_BK6_marker_targets_stay_exclusive_through_archive_rotation(self):
        self.assertEqual(self.sql("SELECT tenant_id FROM upms_meta.tenant"), [(self.tenant,)])
        local, remote, kit = self.marker_targets()
        revision = self.capture()["result"]["result"]["revision_id"]
        outcomes = self.call("backup_run")["result"]["outcomes"]
        self.assertEqual([row["state"] for row in outcomes], ["current", "current"])
        (name,) = local.glob("*.upmsarc")
        scratch = tempfile.TemporaryDirectory(dir=self.root)
        self.addCleanup(scratch.cleanup)
        verified = archive.validate(str(name), kit, os.path.join(scratch.name, "validated"),
                                    pg_bin=self.cfg.pg_bin)
        self.assertEqual(verified.manifest["effective_mode"], "replica")
        self.assertEqual(verified.manifest["payload_units"], [revision])
        protection = verified.manifest["protection"]
        self.assertFalse(protection["replica_synchronized"])
        self.assertEqual(protection["would_lose"]["row"], "none")
        self.assertIn("no_verified_off_machine_copy", protection["warnings"])

        store = ObjectStore(str(Path(self.secondary.root) / (self.tenant + ".archive-payloads")))
        self.addCleanup(store.close)
        self.inst.replica.mirror = store
        self.inst.retry_replica()
        self.assertEqual([row["state"] for row in self.call("backup_run")["result"]["outcomes"]],
                         ["current", "current"])
        (name,) = local.glob("*.upmsarc")
        verified = archive.validate(str(name), kit, os.path.join(scratch.name, "replica-validated"),
                                    pg_bin=self.cfg.pg_bin)
        sampled = verified.manifest["protection"]
        self.assertTrue(sampled["replica_synchronized"])
        self.assertEqual(sampled["would_lose"]["row"], "replica")
        self.assertEqual(sampled["replica_observation"]["state"], "verified")
        self.assertLessEqual(sampled["replica_observation"]["position"], verified.manifest["cut"])

        self.assertIn("result", self.set_replica(False))
        self.inst.archives.publish_disable_markers()
        old_markers = {path: next(path.glob("*.upmsmark")).read_bytes() for path in (local, remote)}
        for _ in range(2):
            outcomes = self.call("backup_run")["result"]["outcomes"]
            self.assertEqual([row["state"] for row in outcomes], ["current", "current"])
        for path, marker in old_markers.items():
            self.assertEqual([p.read_bytes() for p in path.glob("*.upmsmark")], [marker])
            self.assertEqual(len(list(path.glob("*.upmsarc"))), 1)
            self.assertEqual(len(list(path.iterdir())), 2)


@unittest.skipUnless(UNIX, "the independent log-copy endpoint needs Unix sockets")
class ReplicaArchiveObservation(ReplicaFixture):
    mirror_enabled = True

    def test_p42r4_archive_uses_eligible_check_when_another_finishes_after_cut(self):
        target = Path(self.root) / "archive"
        target.mkdir()
        settings = [{"target_id": new_id(), "class": "local", "policy": "single", "locator": {"path": str(target)}}]
        offered = backup.offer_kit(self.kms, self.tenant)
        kit = offered.kit
        self.cli._kit_public = (kit.recovery_recipient, kit.signing_public_key, offered.code)
        self.enable(targets=settings, confirmation=offered.code)
        revision = self.capture()["result"]["result"]["revision_id"]
        self.inst.retry_replica()
        earlier = self.call("backup_status")["result"]["replica_observation"]
        self.assertTrue(self.mirror.remove(revision))

        newer = []

        def hook(point):
            if point == "archive.after_snapshot":
                for _ in range(2):
                    self.inst.retry_replica()
                    newer.append(self.call("backup_status")["result"]["replica_observation"])

        with patch.object(self.inst.archives, "hook", hook):
            [outcome] = self.call("backup_run")["result"]["outcomes"]
        self.assertEqual(len(newer), 2)
        self.assertGreater(newer[1]["checked_at"], newer[0]["checked_at"])
        self.assertGreater(newer[0]["checked_at"], earlier["checked_at"])
        self.assertEqual(outcome["state"], "current")
        (name,) = target.glob("*.upmsarc")
        with tempfile.TemporaryDirectory(dir=self.root) as extracted:
            manifest = archive.validate(str(name), kit, os.path.join(extracted, "verified"),
                                        pg_bin=self.cfg.pg_bin).manifest
        state = manifest["protection"]
        self.assertEqual(state["would_lose"]["row"], "replica")
        self.assertTrue(state["replica_synchronized"])
        observed = state["replica_observation"]
        self.assertEqual(observed, earlier)
        self.assertEqual(observed["state"], "verified")
        self.assertLessEqual(observed["position"], manifest["cut"])
        self.assertIn(observed["checked_at"], state["would_lose"]["text"])
        archive.check_manifest({**manifest, "protection": {
            "replica_synchronized": True, "would_lose": {"row": "replica", "text": "Nothing acknowledged"},
            "warnings": []}})
        with self.assertRaises(UpmsError):
            archive.check_manifest({**manifest, "protection": {
                **state, "replica_observation": {**observed, "position": manifest["cut"] + 1}}})


class ReplicaMarkerLogic(unittest.TestCase):
    def test_BK6_marker_binds_identity_position_and_time(self):
        signing = bytes(32)
        name, raw = disable_marker.encode("fixture", 19, "2026-11-23T08:30:00-06:00", signing)
        self.assertEqual(name, "upms-fixture-disable-19.upmsmark")
        body = json.loads(raw)
        self.assertEqual(body["marker"], {"instance": "fixture", "position": 19,
                                          "time": "2026-11-23T14:30:00+00:00"})
        Ed25519PrivateKey.from_private_bytes(signing).public_key().verify(
            bytes.fromhex(body["signature"]), disable_marker.DOMAIN + canonical.dumps(body["marker"]))


    def test_BK6_preflight_accepts_only_this_instances_marker_names(self):
        with tempfile.TemporaryDirectory() as root:
            target = backup._check_target({"target_id": new_id(), "class": "local", "policy": "single",
                                           "locator": {"path": root}})
            identity = target["target_id"]
            writer = SimpleNamespace(instance="fixture-1", transfer=None, rclone="unused", hook=None,
                                     _history=lambda _: ({identity: {backup.physical_place(target, None)}},
                                                         {identity: {backup._binding(target)}}),
                                     copies=lambda: [])
            cfg = {"targets": [target]}
            good = Path(root) / "upms-fixture-1-disable-12.upmsmark"
            good.touch()
            Path(str(good) + ".partial").touch()
            self.assertIsNone(backup.Writer._preflight(writer, cfg, [target], None)[0][2])
            for name in ("upms-fixture-10-disable-12.upmsmark", "upms-fixture-1-disable-0.upmsmark"):
                foreign = Path(root) / name
                foreign.touch()
                self.assertEqual(backup.Writer._preflight(writer, cfg, [target], None)[0][2],
                                 "target_not_exclusive")
                foreign.unlink()

    def test_BK6_local_marker_stages_recovers_and_keeps_a_valid_final(self):
        name, encoded = disable_marker.encode("fixture", 19, "2026-11-23T14:30:00Z", bytes(32))
        digest = hashlib.sha256(encoded).hexdigest()
        with tempfile.TemporaryDirectory() as root:
            source = Path(root) / "source"
            source.write_bytes(encoded)
            folder = Path(root) / "target"
            folder.mkdir()
            target = backup.LocalTarget("fixture", str(folder))
            final = folder / name
            staged = folder / (name + disable_marker.STAGING_SUFFIX)

            def interrupt(staging, destination):
                self.assertEqual(staging, staged.name)
                self.assertEqual(destination, final.name)
                self.assertEqual(staged.read_bytes(), encoded)
                final.write_bytes(encoded[:17])
                raise OSError("injected interruption")

            publish = archive_ops.ArchiveOperations._put_marker
            with patch.object(target, "move", side_effect=interrupt), self.assertRaises(OSError):
                publish(target, str(source), name, len(encoded), digest)
            self.assertEqual(final.read_bytes(), encoded[:17])
            self.assertTrue(publish(target, str(source), name, len(encoded), digest))
            self.assertEqual(final.read_bytes(), encoded)
            self.assertFalse(staged.exists())
            identity = final.stat().st_ino
            self.assertTrue(publish(target, str(source), name, len(encoded), digest))
            self.assertEqual(final.stat().st_ino, identity)


    def test_BK6_mode_and_protection_are_independent(self):
        class EmptyRows(list):
            def fetchall(self):
                return self

        conn = SimpleNamespace(execute=lambda *args: EmptyRows())
        cfg = {"replica_enabled": True, "targets": []}
        with patch.object(backup, "current_config", return_value=cfg):
            pending = backup.protection(conn, "fixture")
            healthy = backup.protection(conn, "fixture", replica_synchronized=True)
            waiting = backup.protection(conn, "fixture", replica_counted_lately=True)
        self.assertEqual(pending["mode"], healthy["mode"])
        self.assertEqual(pending["mode"], "replica")
        self.assertFalse(pending["replica_synchronized"])
        self.assertEqual(pending["would_lose"]["row"], "none")
        self.assertEqual(pending["warnings"], ["no_verified_off_machine_copy"])     # core §12.7: it does not count
        self.assertEqual(pending["l0_line"], "Backup: no verified off-machine archive; see upms backup status")
        self.assertEqual((waiting["warnings"], waiting["l0_line"]), (pending["warnings"], None))
        self.assertTrue(healthy["replica_synchronized"])
        self.assertEqual(healthy["would_lose"]["row"], "replica")
        self.assertEqual(healthy["warnings"], [])


class ReplicaKmsLogic(unittest.TestCase):
    def test_X18_without_replacement_standby_keeps_replica_enabled_but_unavailable(self):
        core = replica.Core(None, None, None)

        with self.assertRaises(crypto.KmsUnavailable):
            core.enable(None)
        self.assertTrue(core.active)
        self.assertFalse(core.kms_ready)
        with self.assertRaises(UpmsError) as refused:
            with core.transaction(None, "fixture"):
                self.fail("a write must wait for a replacement standby")
        self.assertEqual(refused.exception.code, "replica_unavailable")

    def test_X18_second_file_has_complete_state_after_primary_key_store_loss(self):
        with tempfile.TemporaryDirectory(prefix="urk") as root:
            primary = crypto.LocalKeyStore(os.path.join(root, "primary"))
            second = crypto.LocalKeyStore(os.path.join(root, "secondary"))
            primary.put_secret(LOG_KEY_SECRET, b"L" * 32)
            primary.put_secret(credentials.SERVER_KEY_SECRET, b"S" * 32)
            primary.bind_secondary(second)
            ref = primary.create_scope_key()
            wrapped = primary.wrap(ref, bytes(32), b"fixture")
            os.unlink(primary._path)
            self.assertEqual(second.unwrap(ref, wrapped, b"fixture"), bytes(32))
            self.assertEqual(second.get_secret(LOG_KEY_SECRET), b"L" * 32)
            self.assertEqual(credentials.server_key(second), b"S" * 32)


@unittest.skipUnless(UNIX, "the independent log-copy endpoint needs Unix sockets")
class ReplicaNodeLoss(ReplicaFixture):
    mirror_enabled = True

    def test_T13c_X18_promoted_standby_has_canonical_result_and_rotated_key(self):
        self.enable()
        scope = self.cli._home_scope()
        rotated = self.call("scope_key_rotate", scope=scope)["result"]["live"]
        request = new_id()
        result = self.capture(request)["result"]["result"]
        with psycopg.connect(self.core_dsn, autocommit=True) as primary:
            binding = self.inst.committer.binding(self.ids["owner"], request, "irrelevant", {})
            row = self.inst.committer.stored(primary, binding)
            self.assertIsNotNone(row)
            self.assertTrue(self.second_kms.has_scope_key(rotated))
        log_bytes = self.inst.logged.log.local.frames()
        self.close_instance()
        self.primary.halt()
        Path(self.cfg.key_store).unlink()
        Path(self.cfg.local_log).unlink()
        shutil.rmtree(self.cfg.objects)
        self.secondary._run("pg_ctl", "-D", self.secondary.data, "-w", "promote")
        restored_key = self.second_kms.get_secret(LOG_KEY_SECRET)
        secondary_log = replica_log.LogClient(self.service.endpoint)
        self.assertEqual([item.framed for item in rl.authenticated_prefix(restored_key, secondary_log.frames())],
                         log_bytes)
        from upms.committer import Committer, derive_request_key
        promoted = Committer(self.secondary_dsn, self.tenant, self.second_kms, derive_request_key(restored_key))
        with psycopg.connect(self.secondary_dsn, autocommit=True) as conn:
            self.assertEqual(conn.execute("SELECT pg_is_in_recovery()").fetchone(), (False,))
            self.assertEqual(promoted.open_result(conn, row[2]), result)
            revision = result["revision_id"]
            ref, = conn.execute("SELECT payload_ref FROM canonical.event WHERE revision_id = %s",
                                (revision,)).fetchone()
            from upms.capture import parse_payload_ref
            unit, digest, _ = parse_payload_ref(ref)
            key_id, version, wrapped, scope = conn.execute(
                "SELECT key_id, key_version, wrapped_key, scope_key_ref FROM canonical.key_inventory"
                " WHERE subject_ref = %s AND key_kind = 'unit_data'", (unit,)).fetchone()
            key = promoted.unwrap(key_id, version, unit, bytes(wrapped), scope)
            self.assertEqual(crypto.open_sealed(key, self.tenant, unit, "payload", self.mirror.get(unit, digest)),
                             b"Synthetic durability fixture.")


class ReplicaDeletionFixture(ReplicaFixture):
    mirror_enabled = True

    def send(self, op, *, conn=None, **args):
        conn = conn or self.cli
        response = self.call(op, conn=conn, **args)
        self.assertIn("result", response)
        out = response["result"]
        right = out.get("right_id")
        if right is not None:
            self.assertIn("result", self.call("begin_send", conn=conn, right_id=right))
            self.assertIn("result", self.call("end_send", conn=conn, right_id=right))
        return out

    def deletion_preview(self, revision):
        self.assertIn("result", self.capture())  # keep a live revision outside the target set
        args = {"targets": [revision], "request_id": new_id()}
        for _ in range(32):
            page = json.loads(self.send("delete_preview", **args)["result"])
            if "confirmation_token" in page:
                return page
            args["continuation_token"] = page["continuation_token"]
        self.fail("preview did not complete")

    def confirm_preview(self, page):
        receipt = json.loads(self.send("delete_confirm", request_id=new_id(),
                                       confirmation_token=page["confirmation_token"])["envelope"])
        self.assertIsNone(receipt["error"])
        return receipt["result"]["deletion_id"]

    def delete(self, revision):
        return self.confirm_preview(self.deletion_preview(revision))

    def status(self, identity):
        args = {"deletion_id": identity}
        out = {"backups": [], "surfaces": [], "releases": []}
        for _ in range(32):
            page = json.loads(self.send("deletion_status", **args)["result"])
            for field in out:
                if isinstance(out[field], list):
                    out[field].extend(page[field])
            out["state"] = page["state"]
            out["recorded_state"] = page["recorded_state"]
            out["copies_may_exist"] = page["copies_may_exist"]
            out["outside_notice"] = page["outside_notice"]
            out["retained_exceptions"] = page["retained_exceptions"]
            if page["continuation_token"] is None:
                return out
            args["continuation_token"] = page["continuation_token"]
        self.fail("deletion status did not complete")

    def purge_to(self, identity, state):
        """A step that finds the standby or a lock busy is taken again, as the daemon does, for 30 s."""
        steps, end = 0, time.monotonic() + 30
        while (status := self.status(identity))["state"] != state:
            if steps >= 16 and time.monotonic() > end:
                self.fail(f"purge did not reach {state} in {steps} steps: {status}")
            self.inst.purge.tick()
            steps += 1
            if steps >= 16:
                time.sleep(0.25)

    def key_copies(self, revision):
        with psycopg.connect(self.core_dsn, autocommit=True) as conn:
            key, version, state = conn.execute(
                "SELECT key_id, key_version, state FROM canonical.key_inventory WHERE tenant_id = %s"
                " AND subject_ref = %s AND key_kind = 'unit_data'", (self.tenant, revision)).fetchone()
            return state, keys.inventory_copies(conn, self.tenant, key, version)

    def physical_repository(self, clock=replica_backup.now, *, archived=False):
        # Explicitly fed segments give the fixed-copy T84 phase a closed inventory.
        # Each call gets its own spool and repository: tests in one class share the clusters'
        # roots, and a second call must not collide with, or inherit, an earlier test's files.
        # With `archived`, the segments come from the primary's own archive command.
        spool = Path(self.primary.wal_spool if archived else
                     tempfile.mkdtemp(prefix="controlled-spool-", dir=self.primary.root))
        backups = Path(tempfile.mkdtemp(prefix="backups-", dir=self.secondary.root)) / "repository"
        repository = replica_backup.Repository(
            root=backups, spool_dir=spool,
            replication_dsn=self.primary.conninfo(self.dbname, "upms_backup"), clock=clock)
        self.inst.replica.backups = repository
        return repository

    def finish_physical_cut(self, repository):
        repository.tick(self.inst)
        pending = Path(self.cfg.data_dir) / "replica-backup" / "pending"
        if pending.exists():
            index = json.loads((pending / "index.json").read_bytes())
            self.assertFalse((repository.root / index["id"]).exists())
            self.assertEqual(self.sql(
                "SELECT count(*) FROM canonical.backup_inventory WHERE state = 'staged'"
                " AND split_part(location, '/', 1) = %s", (index["id"],)), [(3,)])
            self.assertGreater(replica_backup.lsn_bytes(index["wal_end"]), replica_backup.lsn_bytes(index["lsn"]))
            last, = self.sql("SELECT pg_walfile_name(%s::pg_lsn)", (index["wal_end"],))[0]
            self.assertEqual(index["wal"][-1], last)
            self.sql("SELECT pg_switch_wal()")
            deadline = time.monotonic() + 60
            for name in index["wal"]:
                if repository.spool == Path(self.primary.wal_spool or ""):
                    while not (repository.spool / name).is_file():
                        self.assertLess(time.monotonic(), deadline, "the archive command never delivered a segment")
                        time.sleep(0.05)
                elif not (repository.root / (name + ".age")).is_file():
                    replica_backup.spool(Path(self.primary.data) / "pg_wal" / name, name, repository.spool)
            repository.tick(self.inst)
        self.assertFalse(pending.exists())

@unittest.skipUnless(UNIX, "replica mirror tests require the log-copy Unix socket; PostgreSQL may use TCP or Unix")
class ReplicaMirrorCases(ReplicaDeletionFixture):
    def test_p94_failed_mirror_stays_listed_until_resynchronization_purges_it(self):
        self.enable()
        revision = self.capture()["result"]["result"]["revision_id"]
        identity = self.delete(revision)
        self.purge_to(identity, "purging")
        with patch.object(self.mirror, "purge", side_effect=OSError):
            self.inst.purge.tick()
        self.assertIn(("mirror", "failed"),
                      [(s["surface"], s["state"]) for s in self.status(identity)["surfaces"]])
        self.assertIn("result", self.set_replica(False))
        with patch.object(self.inst.purge, "_retire"):
            self.purge_to(identity, "purged_live")
        self.assertIn(("mirror", "failed"),
                      [(s["surface"], s["state"]) for s in self.status(identity)["surfaces"]])
        self.assertTrue(self.mirror.exists(revision))
        copies = {c["target"]: c for c in self.status(identity)["backups"] if c["kind"] == "secondary"}
        self.assertEqual({name for name, c in copies.items() if c["may_exist"]},
                         {"mirror", "mirror_staging", "standby"})
        self.assertEqual(self.sql("SELECT reason_class FROM canonical.deletion WHERE deletion_id=%s", (identity,)),
                         [(None,)])
        self.enable()
        self.inst.retry_replica()
        self.assertFalse(self.mirror.has_copy({revision}))
        self.assertEqual({c["exit_basis"] for c in self.status(identity)["backups"] if c["kind"] == "secondary"},
                         {"verified_removal"})
        self.purge_to(identity, "managed_complete")

    def test_p94_reenable_revisits_a_batch_cleaned_during_disable(self):
        self.enable()
        revisions = {self.capture()["result"]["result"]["revision_id"] for _ in range(2)}
        self.capture()
        identities = self.send("delete_preview", targets=sorted(revisions), request_id=new_id())
        identity = self.confirm_preview(json.loads(identities["result"]))
        self.purge_to(identity, "purging")
        self.assertIn("result", self.set_replica(False))
        with patch.object(purge, "CLEANUP_BATCH", 1), patch.object(self.inst.purge, "_retire"):
            self.inst.purge.tick()
            self.assertEqual(sum(self.inst.store.exists(ref) for ref in revisions), 1)
            self.assertTrue(all(self.mirror.exists(ref) for ref in revisions))
            self.enable()
            self.purge_to(identity, "purged_live")
        self.assertFalse(self.mirror.has_copy(revisions))

    def test_p94_disable_preserves_verified_exits_and_waits_for_replay(self):
        self.enable()
        for before_replay in (True, False):
            with self.subTest(before_replay=before_replay):
                revision = self.capture()["result"]["result"]["revision_id"]
                identity = self.delete(revision)
                self.purge_to(identity, "purging")
                self.inst.purge.tick()
                self.assertFalse(self.mirror.has_copy({revision}))
                with patch.object(self.inst.purge, "_retire"):
                    if not before_replay:
                        self.purge_to(identity, "purged_live")
                    self.assertIn("result", self.set_replica(False))
                    self.purge_to(identity, "purged_live")
                status = self.status(identity)
                copies = {c["target"]: c["exit_basis"] for c in status["backups"] if c["kind"] == "secondary"}
                self.assertEqual(copies, {"mirror": "verified_removal", "mirror_staging": "verified_removal",
                                          "standby": None if before_replay else "verified_removal"})
                if before_replay:
                    self.assertIn(("standby", "pending"), [(s["surface"], s["state"]) for s in status["surfaces"]])
                self.enable()
                self.inst.retry_replica()

    def test_p73_the_running_retry_loop_repairs_a_damaged_log_copy(self):
        self.enable()
        local = Path(self.cfg.local_log)
        good = local.read_bytes()
        local.write_bytes(good[:-1] + bytes([good[-1] ^ 1]))
        stop = Mock(wait=Mock(side_effect=[False, False, True]))
        with patch.object(self.server, "_stop", stop):
            self.server._retry_replica()
        self.assertEqual(local.read_bytes(), good, "the second round must restore the damaged copy")
        self.assertFalse(self.inst.logged.log.repair_needed)
        self.assertFalse(self.inst.replica.startup_replay)
        self.assertIn("result", self.capture())

    def test_p73_a_request_before_the_repair_does_not_hold_it_up(self):
        """F-RP73-01, -02: the request finds the damage first, and its entry stands behind no damaged one."""
        self.enable()
        note = self.capture()["result"]["result"]["revision_id"]
        local, log = Path(self.cfg.local_log), self.inst.logged.log
        tag = lambda name, request: self.inst.logged.run(principal=self.ids["owner"], request_id=request,
                                                         operation="restriction_tag", args={"target": note, "tag": name})
        faults = {"last byte": lambda good: good[:-1] + bytes([good[-1] ^ 1]), "torn tail": lambda good: good[:-7],
                  "a length": lambda good: good[:log._offsets[2]] + bytes([good[log._offsets[2]] ^ 1])
                  + good[log._offsets[2] + 1:], "empty": lambda good: b"", "more behind": lambda good: good + bytes(40)}
        for number, (fault, damage) in enumerate(faults.items()):
            with self.subTest(fault=fault):
                good, head, request = local.read_bytes(), log.head, new_id()
                local.write_bytes(damage(good))
                try:                                    # whether it is refused or committed, the log must stand after it
                    tag(f"early{number}", request)
                except UpmsError as error:
                    self.assertEqual(error.code, "recovery_log_unavailable")
                stop = Mock(wait=Mock(side_effect=[False] * 3 + [True]))
                with patch.object(self.server, "_stop", stop):
                    self.server._retry_replica()
                self.assertFalse(log.repair_needed)
                self.assertEqual(tag(f"early{number}", request).outcome, "committed")
                stands = local.read_bytes()
                self.assertTrue(stands.startswith(good), "an entry was lost or changed")
                self.assertEqual([entry.body["kind"] for entry in log.entries()[head:]], ["restriction_tag", "commit"])
                self.assertEqual(stands, Path(self.service.path).read_bytes())
                self.assertIn("result", self.capture())

    def test_BK6_disable_reports_payload_recovery_io_as_payload_unavailable(self):
        self.enable()
        request = self.backup_args(False)
        self.inst.replica.startup_replay = True
        self.inst._recover_payloads = True
        with patch.object(daemon.capture, "recover_publishes", side_effect=OSError("fixture payload disk")) as failed:
            self.assertEqual(self.call("backup_config_set", **request),
                             {"id": 1, "error": "payload_unavailable", "reason": "payload_io", "result_available": False,
                              "request_id": request["request_id"], "outcome": "committed"})
        failed.assert_called_once()
        self.assertFalse(self.inst.replica.active)
        self.assertIn("result", self.call("backup_config_set", **request))

    def test_BK6_disable_names_its_result_when_the_local_log_fails(self):
        self.enable()
        offer = backup.offer_kit(self.kms, self.tenant)
        self.cli._kit_public = (offer.kit.recovery_recipient, offer.kit.signing_public_key, offer.code)
        request = self.backup_args(False, confirmation=offer.code)
        self.inst.replica.startup_replay = True
        with patch.object(self.inst.logged.log, "flush_pending", side_effect=local_fault()):
            wire = self.call("backup_config_set", **request)
        self.assertFalse(self.inst.replica.active)
        self.assertEqual(wire, {"id": 1, "error": "recovery_log_unavailable", "result_available": False,
                                "request_id": request["request_id"], "outcome": "committed"})
        self.assertIn("result", self.call("backup_config_set", **request))
        self.assertEqual(self.call("backup_config_set", **self.backup_args(False, confirmation=offer.code)),
                         {"id": 1, "error": "plan_invalid", "reason": "kit_not_confirmed"})     # it confirms one change

    def test_145_a_code_is_used_up_when_the_decision_of_its_change_comes_late(self):
        self.enable()
        offer = backup.offer_kit(self.kms, self.tenant)
        self.cli._kit_public = (offer.kit.recovery_recipient, offer.kit.signing_public_key, offer.code)
        request, log = self.backup_args(True, confirmation=offer.code), self.inst.logged.log
        append = log.append

        def no_decision(body, **options):
            if body["kind"] == "commit":
                raise local_fault()
            return append(body, **options)

        with patch.object(log, "append", side_effect=no_decision):
            self.assertEqual(self.call("backup_config_set", **request)["error"], "recovery_log_unavailable")
        self.assertEqual(self.sql("SELECT outcome FROM canonical.idempotency WHERE log_position = %s", (log.head,)),
                         [("committed",)])
        self.inst.retry_replica()                       # the replay decides it; nobody repeated the request

        def refused_again():
            self.assertEqual(self.call("backup_config_set", **self.backup_args(True, confirmation=offer.code)),
                             {"id": 1, "error": "plan_invalid", "reason": "kit_not_confirmed"})

        refused_again()
        self.assertIn("result", self.call("backup_config_set", **request))
        refused_again()
        first, later = self.cli._kit_public, backup.offer_kit(self.kms, self.tenant)
        self.cli._kit_public = (later.kit.recovery_recipient, later.kit.signing_public_key, later.code)
        self.assertIn("result", self.set_replica(True, confirmation=later.code))
        self.cli._kit_public = first                    # another connection still has the first kit at hand
        refused_again()

    def test_W66_W67_live_capture_cuts_and_disable_with_key_block(self):
        from .test_session_capture import NONE, fields

        self.enable()
        config_args = self.backup_args(True)
        config_log = self.inst.logged.log
        stop, landed = threading.Event(), threading.Event()
        config_position, append_config = config_log.head + 1, config_log.append

        def pause(body, **options):
            if body.get("decides") == config_position:
                landed.set()
                self.assertTrue(stop.wait(12))
            return append_config(body, **options)

        with ThreadPoolExecutor(max_workers=2) as clients, patch.object(config_log, "append", side_effect=pause):
            original = clients.submit(self.call, "backup_config_set", **config_args)
            try:
                self.assertTrue(landed.wait(8))
                (before,), = self.sql("SELECT count(*) FROM canonical.release WHERE operation = 'backup_config_set'")
                retry = clients.submit(self.call, "backup_config_set", conn=self.connection("cli"), **config_args)
                self.assertEqual(retry.result(timeout=4), {"id": 1, "error": "pending",
                                                           "request_id": config_args["request_id"]})
                self.assertEqual(self.sql("SELECT count(*) FROM canonical.release WHERE operation = 'backup_config_set'"
                                          " AND entry_kind = 'size_only'"), [(before + 1,)])
            finally:
                stop.set()
            self.assertIn("result", original.result(timeout=8))
        actor = self.mcp_session()
        source = self.capture()["result"]["result"]["revision_id"]
        settings = [
            ("save_note", {"text": "fixture note", "declarations": NONE}),
            ("save_checkpoint", {**fields(), "declarations": NONE}),
            ("add_rendering", {"of_revision": source, "of_span": 0, "declarations": NONE,
                               "edits": [{"insert_at": 0, "text": "Fixture ", "link_ref": source,
                                          "basis": "author context"}]}),
        ]
        ops, log = self.inst.logged, self.inst.logged.log
        head = log.head

        def captures(expected):
            for operation, args in settings:
                args.setdefault("request_id", new_id())
                reply = self.call(operation, conn=actor, **args)
                if expected == "release_unavailable":
                    self.assertEqual(reply, {"id": 1, "error": expected})
                else:
                    self.assertIn("result", reply, "an agent's refusal left without its accounted envelope")
                    wire = json.loads(reply["result"]["envelope"])
                    self.assertEqual(wire["error"], {"error": expected} if expected else None)
                    if expected:
                        self.assertIsNone(reply["result"]["result"])
                binding = ops.committer.binding(self.ids["owner"], args["request_id"], operation, {})
                saved = self.sql("SELECT outcome FROM canonical.idempotency WHERE tenant_id = %s AND request_ref = %s",
                                 (self.tenant, bytes.fromhex(binding["request_ref"])))
                self.assertEqual(saved, [] if expected else [("committed",)])
            self.assertEqual(log.head, head)

        def accounted():
            return self.sql("SELECT operation, count(*) FROM canonical.release WHERE tenant_id = %s"
                            " AND operation = ANY(%s) GROUP BY operation ORDER BY operation",
                            (self.tenant, [op for op, _ in settings]))

        with patch.object(self.mirror, "stage", side_effect=OSError("fixture mirror write")) as unavailable:
            captures("replica_unavailable")
        self.assertGreaterEqual(unavailable.call_count, 3)
        self.assertEqual(accounted(), sorted((op, 1) for op, _ in settings))
        self.halt_standby()
        captures("release_unavailable")
        self.assertEqual(accounted(), sorted((op, 1) for op, _ in settings))
        self.resume_standby()
        self.wait_standby()
        captures(None)

        correction = {"target_revision": source, "retraction": True, "request_id": new_id()}
        position = head + 1
        keys_down, key_attempts = False, []
        seal = Txn.seal

        def blocked_key(txn, subject, scope, purpose, document):
            if purpose == "result" and isinstance(document, dict) and document.get("status") == "applied":
                key_attempts.append(subject)
                if keys_down:
                    raise crypto.KmsUnavailable()
            return seal(txn, subject, scope, purpose, document)

        def state(durable_copy):
            self.assertEqual(log.entry(position).body["kind"], "correction")
            self.assertEqual(position not in log.pending, durable_copy)
            self.assertNotIn(position, log.resolved())
            self.assertEqual(self.sql("SELECT outcome FROM canonical.idempotency WHERE tenant_id = %s"
                                      " AND log_position = %s", (self.tenant, position)), [])

        def error(code):
            reply = self.call("correct", **correction)
            if code == "release_unavailable":
                self.assertEqual(reply, {"id": 1, "error": code})
            else:
                fields = {"reason": "kms"} if code == "payload_unavailable" else {}
                self.assertEqual(json.loads(reply["result"]["envelope"])["error"],
                                 {"error": code, "pending": True, "request_id": correction["request_id"], **fields})

        with patch.object(Txn, "seal", blocked_key):
            self.service.stop()
            self.halt_standby()
            error("release_unavailable")                      # log and standby
            state(False)
            keys_down = True
            error("release_unavailable")                      # all three, key unreachable
            state(False)
            self.resume_standby()
            self.wait_standby()
            error("recovery_log_unavailable")                 # log and key
            state(False)
            self.service.start()
            copying, release_copy = threading.Event(), threading.Event()
            append = log.offsite.append_until

            def hold_copy(at, framed, deadline):
                if at == position:
                    copying.set()
                    self.assertTrue(release_copy.wait(9))
                return append(at, framed, deadline)

            with (ThreadPoolExecutor(max_workers=2) as clients,
                  patch.object(log.offsite, "append_until", side_effect=hold_copy)):
                resolver = clients.submit(ops.retry_replica)
                try:
                    self.assertTrue(copying.wait(8))
                    observer = clients.submit(self.call, "correct", **correction)
                    self.assertEqual(json.loads(observer.result(timeout=3)["result"]["envelope"])["error"],
                                     {"error": "pending", "request_id": correction["request_id"]})
                    self.assertEqual(key_attempts, [])
                finally:
                    release_copy.set()
                with self.assertRaises(crypto.KmsUnavailable):
                    resolver.result(timeout=6)
            self.assertTrue(key_attempts)
            key_attempts.clear()
            self.halt_standby()
            error("release_unavailable")                     # standby and key
            state(True)
            self.assertEqual(key_attempts, [])
            self.resume_standby()
            self.wait_standby()
            error("payload_unavailable")
            state(True)
            self.assertTrue(key_attempts)
            self.service.stop()
            self.assertIn("result", self.set_replica(False))
            self.assertFalse(self.inst.replica.active)
            state(True)
            error("payload_unavailable")
        self.assertIsNone(json.loads(self.call("correct", **correction)["result"]["envelope"])["error"])
        self.assertEqual(log.resolved()[position].body["kind"], "commit")
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.control WHERE tenant_id = %s"
                                  " AND control_kind = 'correction' AND target_refs ? %s", (self.tenant, source)), [(1,)])

    def test_BK5_pre_enable_deletion_keeps_recorded_state_and_exits_only_standby(self):
        complete = self.delete(self.capture()["result"]["result"]["revision_id"])
        self.purge_to(complete, "managed_complete")
        self.sql("UPDATE canonical.deletion SET state='complete' WHERE deletion_id=%s", (complete,))
        managed = self.delete(self.capture()["result"]["result"]["revision_id"])
        self.purge_to(managed, "managed_complete")
        self.enable()
        self.assertIn("result", self.set_replica(False))
        for identity, recorded in ((complete, "complete"), (managed, "managed_complete")):
            status = self.status(identity)
            self.assertEqual((status["state"], status["recorded_state"], status["copies_may_exist"]),
                             (("complete" if identity == complete else "purged_live"), recorded, True))
            self.assertEqual([(c["target"], c["may_exist"]) for c in status["backups"] if c["kind"] == "secondary"],
                             [("standby", True)])
        self.inst.purge.tick()
        self.assertEqual(self.status(managed)["recorded_state"], "managed_complete")
        self.enable()
        self.inst.retry_replica()
        for identity, recorded in ((complete, "complete"), (managed, "managed_complete")):
            status = self.status(identity)
            self.assertEqual((status["state"], status["recorded_state"], status["copies_may_exist"]),
                             (recorded, recorded, False))
            self.assertEqual([(c["target"], c["exit_basis"]) for c in status["backups"] if c["kind"] == "secondary"],
                             [("standby", "verified_removal")])

    def test_BK5_side_effect_result_key_follows_disabled_standby_custody(self):
        self.enable()
        self.assertIn("result", self.set_replica(False))
        revision = self.capture()["result"]["result"]["revision_id"]
        preview = self.deletion_preview(revision)
        (result_id,), = self.sql("SELECT result_id FROM canonical.result_record WHERE tenant_id = %s"
                                 " AND operation = 'delete_preview' AND related_revisions ? %s",
                                 (self.tenant, revision))
        standby = self.inst.replica.standby
        with standby.connect() as secondary, psycopg.connect(self.core_dsn, autocommit=True) as primary:
            standby.confirm(secondary, primary, self.tenant)
            self.assertEqual(secondary.execute("SELECT 1 FROM canonical.result_record WHERE result_id = %s"
                                               " AND sealed IS NOT NULL", (result_id,)).fetchone(), (1,))
        self.halt_standby()
        identity = self.confirm_preview(preview)
        self.purge_to(identity, "purged_live")
        self.inst.purge.tick()
        state, copies = self.key_copies(result_id)
        self.assertEqual(state, "destroy_pending")
        self.assertTrue(any(copy["kind"] == "replica" for copy in copies))
        self.resume_standby()
        self.enable()
        self.inst.retry_replica()
        self.purge_to(identity, "managed_complete")
        state, copies = self.key_copies(result_id)
        self.assertEqual(state, "destroyed")
        self.assertFalse(any(copy["kind"] == "replica" for copy in copies))

    def test_BK5_side_effect_result_key_retires_after_verified_resynchronization(self):
        self.enable()
        revision = self.capture()["result"]["result"]["revision_id"]
        self.deletion_preview(revision)
        (result_id,), = self.sql("SELECT result_id FROM canonical.result_record WHERE tenant_id = %s"
                                 " AND operation = 'delete_preview' AND related_revisions ? %s",
                                 (self.tenant, revision))
        self.assertIn("result", self.set_replica(False))
        self.enable()
        self.inst.retry_replica()
        (verified,), = self.sql("SELECT verified_position FROM upms_meta.replica_resync WHERE tenant_id = %s",
                                (self.tenant,))
        identity = self.delete(revision)
        self.purge_to(identity, "managed_complete")
        (unused, destroyed), = self.sql("SELECT unused_position, destroyed_position FROM canonical.key_inventory"
                                       " WHERE subject_ref = %s AND key_kind = 'unit_data'", (result_id,))
        self.assertGreater(unused, verified)
        self.assertGreater(destroyed, unused)
        state, copies = self.key_copies(result_id)
        self.assertEqual(state, "destroyed")
        self.assertFalse(any(copy["kind"] == "replica" for copy in copies))
        with self.inst.replica.standby.connect() as secondary:
            self.assertEqual(secondary.execute("SELECT state FROM canonical.key_inventory WHERE subject_ref = %s"
                                               " AND key_kind = 'unit_data'", (result_id,)).fetchone(), ("destroyed",))

    def test_BK5_physical_residual_attestation_can_exit_unreachable_or_disabled_secondary(self):
        self.enable()
        repository = self.physical_repository()
        repository.root.mkdir()
        (repository.root / "unknown").write_bytes(b"fixture secondary residue")
        revision = self.capture()["result"]["result"]["revision_id"]
        unaffected = self.capture()["result"]["result"]["revision_id"]
        first = self.delete(revision)
        self.purge_to(first, "purged_live")

        def residual(identity):
            copy, = [c for c in self.status(identity)["backups"] if c["kind"] == "physical_residual"]
            self.assertEqual(copy["target"], "secondary")
            return copy

        def attest(identity):
            out = self.send("deletion_attest", request_id=new_id(), kind="attest_copy", deletion_id=identity,
                            copy=residual(identity)["copy"], credential=self.secrets["owner"], reason="fixture destruction")
            return json.loads(out["envelope"])["error"]

        physical_id = residual(first)["copy"]

        def physical_key_copy(unit):
            match, = [copy for copy in self.key_copies(unit)[1] if copy.get("backup_id") == physical_id]
            return match

        self.assertEqual(physical_key_copy(revision)["state"], "staged")
        self.assertEqual(attest(first), {"error": "forbidden", "reason": "managed_copy"})
        with patch.object(replica_backup, "_secondary_artifacts", side_effect=OSError("fixture unavailable")):
            self.assertIsNone(attest(first))
            self.purge_to(first, "managed_complete")
        self.assertEqual(residual(first)["exit_basis"], "attested")
        attested = physical_key_copy(revision)
        self.assertEqual((attested["state"], attested["exit_basis"], attested["may_exist"]),
                         ("attested_destroyed", "attested", False))
        self.assertEqual(self.key_copies(revision)[0], "destroyed")
        self.assertEqual(physical_key_copy(unaffected)["state"], "staged")
        self.assertEqual(self.sql("SELECT may_exist, exit_basis FROM canonical.backup_inventory WHERE backup_id = %s",
                                  (physical_id,)), [(True, None)])
        second = self.delete(unaffected)
        self.purge_to(second, "purged_live")
        self.assertTrue(residual(second)["may_exist"])
        self.assertIn("result", self.set_replica(False))
        self.assertIsNone(attest(second))
        self.assertEqual(residual(second)["exit_basis"], "attested")

    def test_T84_incomplete_secondary_scan_holds_uncatalogued_custody(self):
        import errno

        self.enable()
        repository = self.physical_repository()
        repository.root.mkdir()
        lost_found = repository.root / "lost+found"
        lost_found.mkdir()
        fragment = lost_found / "recovered"
        fragment.write_bytes(b"fixture recovered bytes")
        bundle = repository.root / new_id()
        bundle.mkdir()
        revision = self.capture()["result"]["result"]["revision_id"]
        identity = self.delete(revision)
        self.assertEqual(self.call("backup_inventory")["result"]["replica_copies"], [])
        iterdir = Path.iterdir

        def listing(path):
            if path == repository.root:
                return iter((lost_found, bundle))
            if path == bundle:
                raise OSError(errno.EIO, "fixture nested listing unavailable")
            return iterdir(path)

        with patch.object(Path, "iterdir", listing):
            self.purge_to(identity, "purged_live")
            self.inst.purge.tick()
            self.inst.purge.tick()
            status = self.status(identity)
            self.assertEqual((status["state"], status["recorded_state"]), ("purged_live", "purged_live"))
            hold, = [c for c in status["backups"] if c["kind"] == "physical_residual"]
            self.assertTrue(hold["may_exist"])
            self.assertEqual(hold["target"], "secondary")
            entry, = self.call("backup_inventory")["result"]["replica_copies"]
            self.assertEqual((entry["backup_id"], entry["covered_positions"], entry["exit_basis"]),
                             (hold["copy"], [None, None], None))
            state, copies = self.key_copies(revision)
            self.assertEqual(state, "destroy_pending")
            self.assertTrue(any(c.get("backup_id") == hold["copy"] for c in copies))

        self.inst.purge.tick()  # A readable scan still sees the recovered fragment.
        self.assertEqual(self.status(identity)["state"], "purged_live")
        fragment.unlink()
        self.purge_to(identity, "managed_complete")
        self.assertEqual(self.key_copies(revision)[0], "destroyed")
        self.assertEqual(self.call("backup_inventory")["result"]["replica_copies"][0]["exit_basis"],
                         "verified_removal")

    def test_BK6_pending_deletion_keeps_replica_protection(self):
        self.enable()
        revision = self.capture()["result"]["result"]["revision_id"]
        identity = self.delete(revision)
        self.assertEqual(self.status(identity)["state"], "serving_blocked")
        self.assertTrue(self.mirror.exists(revision))
        self.assertGreater(self.call("status")["result"]["purge_debt"]["mirror_objects"], 0)
        self.inst.retry_replica()                   # the status shows what the last look found (F-GP42-03)
        protection = self.call("backup_status")["result"]
        self.assertEqual(protection["replica_observation"]["state"], "verified")
        self.assertEqual(protection["would_lose"]["row"], "replica")
        self.assertTrue(self.mirror.exists(revision))

    def test_PURGE_M_removes_young_publication_residue_on_both_nodes(self):
        self.enable()
        revision = self.capture()["result"]["result"]["revision_id"]
        residues = []
        for store in (self.inst.store, self.mirror):
            committed = Path(store._committed_path(revision))
            residue = committed.with_name(f".tmp.{revision}.0123456789abcdef")
            residue.write_bytes(committed.read_bytes())
            store.expire_staged()
            self.assertTrue(residue.is_file())
            residues.append(residue)
        identity = self.delete(revision)
        # In the same tick that verifies standby replay, completion can advance
        # an unheld deletion straight through purged_live to managed_complete.
        self.purge_to(identity, "managed_complete")
        self.assertFalse(any(residue.exists() for residue in residues))
        for store in (self.inst.store, self.mirror):
            self.assertFalse(store.has_copy({revision}))

    def test_BK5_r2_post_disable_streamed_unit_holds_its_key(self):
        self.enable()
        self.assertIn("result", self.set_replica(False))
        revision = self.capture()["result"]["result"]["revision_id"]
        standby = self.inst.replica.standby
        with standby.connect() as secondary, psycopg.connect(self.core_dsn, autocommit=True) as primary:
            standby.confirm(secondary, primary, self.tenant)  # must wait even though the replica is disabled
            self.assertEqual(secondary.execute("SELECT 1 FROM canonical.event WHERE revision_id = %s",
                                               (revision,)).fetchone(), (1,))
        self.assertFalse(self.mirror.exists(revision))
        self.halt_standby()
        identity = self.delete(revision)
        self.purge_to(identity, "purged_live")
        self.inst.purge.tick()
        self.assertEqual(self.status(identity)["state"], "purged_live")
        copy, = [c for c in self.status(identity)["backups"] if c["kind"] == "secondary"]
        self.assertEqual((copy["target"], copy["may_exist"]), ("standby", True))
        state, copies = self.key_copies(revision)
        self.assertEqual(state, "destroy_pending")
        self.assertTrue(any(c["kind"] == "replica" for c in copies))
        self.send("deletion_attest", request_id=new_id(), kind="attest_copy", deletion_id=identity,
                  copy=copy["copy"], credential=self.secrets["owner"], reason="fixture destruction")
        self.purge_to(identity, "managed_complete")
        state, copies = self.key_copies(revision)
        self.assertEqual(state, "destroyed")
        self.assertFalse(any(c["kind"] == "replica" for c in copies))

    def test_C2_mirror_stage_is_required_and_recovers_missing_primary(self):
        self.enable()
        request = new_id()
        with patch.object(self.mirror, "stage", side_effect=OSError):
            self.assertEqual(self.capture(request)["error"], "replica_unavailable")
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.event WHERE tenant_id = %s", (self.tenant,)), [(0,)])
        revision = self.capture(request)["result"]["result"]["revision_id"]
        self.assertTrue(self.mirror.exists(revision))
        self.inst.store.remove(revision)
        self.start_instance()
        self.assertTrue(self.inst.store.exists(revision))
        self.assertEqual(self.inst.payload_repairs, {})
        self.assertIn("Synthetic durability fixture.", self.send(
            "expand", conn=self.mcp_session(), revision=revision, detail="full")["content"])
        self.inst.store.remove(revision)
        self.mirror.remove(revision)
        self.start_instance()
        self.assertIn(revision, self.inst.payload_repairs)
        self.assertEqual(json.loads(self.send("expand", conn=self.mcp_session(), revision=revision,
                                              detail="full")["envelope"])["error"]["error"], "payload_unavailable")

    def test_p42r4_inflight_log_keeps_protection_but_send_failure_ends_it(self):
        self.enable()
        self.capture()
        self.inst.retry_replica()
        log = self.inst.logged.log
        inflight = []

        def fail(*args):
            with psycopg.connect(self.core_dsn, autocommit=True) as conn:
                inflight.append(self.inst.protection(conn, now=daemon.datetime.now(daemon.timezone.utc)))
            inflight.append(self.call("backup_status")["result"])
            raise rl.CopyUnavailable

        with patch.object(log.offsite, "append_until", side_effect=fail), self.assertRaises(rl.CopyUnavailable):
            log.append({"kind": "commit", "decides": 1000, "time": "2026-12-26T08:00:00+00:00"})
        self.assertEqual([state["would_lose"]["row"] for state in inflight], ["replica", "replica"])
        with psycopg.connect(self.core_dsn, autocommit=True) as conn:
            def cached():
                return self.inst.protection(conn, now=daemon.datetime.now(daemon.timezone.utc))["would_lose"]["row"]

            self.assertEqual(cached(), "none")
            log.flush_pending()
            self.assertEqual(cached(), "none")
            self.inst.retry_replica()
            self.assertEqual(cached(), "replica")

    def test_BK6_healthy_replica_with_no_archives_has_no_L0_warning(self):
        revision = self.capture()["result"]["result"]["revision_id"]
        self.enable()
        self.assertFalse(self.call("backup_status")["result"]["replica_synchronized"])
        self.inst.retry_replica()
        state = self.call("backup_status")["result"]
        self.assertEqual(state["would_lose"]["row"], "replica")
        self.assertEqual(state["replica_observation"]["state"], "verified")
        self.assertEqual(state["targets"], [])
        self.assertEqual(state["warnings"], [])
        conn = self.mcp_session()
        self.assertNotIn("see upms backup status", self.send("get_overview", conn=conn)["content"] or "")
        self.mirror.remove(revision)
        self.inst.retry_replica()                   # the status shows what the last look found (F-GP42-03)
        with patch.object(self.mirror, "make_durable", side_effect=OSError):
            self.inst.retry_replica()
        lost = self.call("backup_status")["result"]
        self.assertFalse(lost["replica_synchronized"])
        self.assertEqual(lost["replica_observation"]["state"], "incomplete")
        # Core §12.7 ties the line to a replica that is not enabled; F-A23-20 asks whether that is right.
        self.assertNotIn("see upms backup status", self.send("get_overview", conn=conn)["content"] or "")

    def test_p66r_a_page_and_a_stuck_check_cannot_renew_replica_credit(self):
        elapsed = [1000]
        with patch.object(daemon.process, "elapsed", side_effect=lambda: elapsed[0]), \
                psycopg.connect(self.core_dsn, autocommit=True) as conn:
            self.enable()
            self.inst.retry_replica()
            self.assertTrue(self.inst.protection(conn)["replica_synchronized"])
            sampled = daemon.datetime.now(daemon.timezone.utc)
            elapsed[0] += 299
            self.assertIsNone(self.inst.protection(conn, now=sampled, historical=False)["l0_line"])
            self.inst._record_mirror()
            self.assertFalse(self.inst.protection(conn)["replica_synchronized"])
            self.assertIsNone(self.inst.protection(conn, now=sampled, historical=False)["l0_line"])
            elapsed[0] += 1
            warning = self.inst.protection(conn, now=sampled, historical=False)["l0_line"]
            self.assertIsNotNone(warning)
            self.assertIn("see upms backup status", warning)
            self.inst.retry_replica()
            self.assertTrue(self.inst.protection(conn)["replica_synchronized"])
            elapsed[0] += 600
            self.assertFalse(self.inst.protection(conn)["replica_synchronized"])

    def test_PURGE_M_D2_status_waits_for_mirror_and_standby(self):
        self.enable()
        scope = self.mcp_session()
        revision = self.capture()["result"]["result"]["revision_id"]
        self.send("expand", conn=scope, revision=revision, detail="full")
        self.mirror.stage(new_id(), revision, b"fixture abandoned ciphertext")
        identity = self.delete(revision)
        self.inst.purge.tick()  # serving_blocked -> purging
        with patch.object(self.mirror, "purge", side_effect=OSError):
            self.inst.purge.tick()
            held = self.status(identity)
            self.assertEqual(held["state"], "purge_failed")
            self.assertIn(("mirror", "failed"), [(s["surface"], s["state"]) for s in held["surfaces"]])
            self.assertTrue(self.mirror.exists(revision))
            self.assertGreater(self.call("status")["result"]["purge_debt"]["mirror_objects"], 0)
        standby = self.secondary.conninfo(self.dbname)
        self.addCleanup(self.sql, "SELECT pg_wal_replay_resume()", dsn=standby)

        def pause(point):
            if point == "purge.before_mirror":
                self.sql("SELECT pg_wal_replay_pause()", dsn=standby)

        with patch.object(self.inst.purge, "hook", side_effect=pause), self.assertRaises(UpmsError) as error:
            self.inst.purge.tick()
        self.assertEqual(error.exception.code, "replica_unavailable")
        held = self.sql("SELECT state, surfaces FROM canonical.deletion WHERE deletion_id = %s", (identity,))[0]
        self.assertEqual(held[0], "purging")
        self.assertIn(("standby", "pending"), [(s["surface"], s["state"]) for s in held[1]])
        self.sql("SELECT pg_wal_replay_resume()", dsn=standby)
        self.wait_standby()
        self.assertIn(("standby", "pending"), [(s["surface"], s["state"]) for s in self.status(identity)["surfaces"]])
        self.purge_to(identity, "managed_complete")
        completed = self.status(identity)
        self.assertTrue(completed["releases"])
        self.assertTrue(completed["retained_exceptions"])
        self.assertFalse(self.mirror.has_staged({revision}))
        for name in ("mirror", "mirror_staging", "standby"):
            self.assertIn((name, "complete"), [(s["surface"], s["state"]) for s in completed["surfaces"]])

    def test_BK5_r1_disabled_secondary_leaves_by_verified_resynchronization(self):
        self.enable()
        revision = self.capture()["result"]["result"]["revision_id"]
        self.assertIn("result", self.set_replica(False))
        identity = self.delete(revision)
        self.purge_to(identity, "purged_live")
        self.assertTrue(self.mirror.exists(revision))
        committed = Path(self.mirror._committed_path(revision))
        residue = committed.with_name(f".tmp.{revision}.0123456789abcdef")
        residue.write_bytes(committed.read_bytes())
        self.assertEqual(sum(c["may_exist"] for c in self.status(identity)["backups"]
                             if c["kind"] == "secondary"), 3)
        self.enable()
        with patch.object(mirror, "current", return_value=True):
            self.inst.retry_replica()
        self.assertTrue(residue.exists())
        self.assertEqual(self.sql("SELECT verified_position FROM upms_meta.replica_resync WHERE tenant_id = %s",
                                  (self.tenant,)), [])
        self.assertEqual(sum(c["may_exist"] for c in self.status(identity)["backups"]
                             if c["kind"] == "secondary"), 3)
        self.inst.retry_replica()
        self.assertFalse(self.mirror.exists(revision))
        self.assertFalse(residue.exists())
        self.assertEqual({c["exit_basis"] for c in self.status(identity)["backups"]
                          if c["kind"] == "secondary"}, {"verified_removal"})
        self.purge_to(identity, "managed_complete")

    def test_p42r3_resync_records_only_deletion_custody_through_its_position(self):
        self.enable()
        revision = self.capture()["result"]["result"]["revision_id"]
        self.assertIn("result", self.set_replica(False))
        identity = self.delete(revision)
        self.purge_to(identity, "purged_live")
        self.enable()
        (purged,), = self.sql("SELECT purged_position FROM canonical.deletion WHERE deletion_id = %s", (identity,))
        self.assertTrue(self.mirror.remove(revision))  # file absent, but the earlier check did not cover the purge
        with psycopg.connect(self.core_dsn, autocommit=True) as primary:
            window = replica.custody_window(primary, self.tenant)
        self.assertTrue(purge.resynchronized(self.inst.committer, secondary=self.mirror, window=window,
                                             through=purged - 1, verify=lambda: True))
        self.assertEqual(self.sql("SELECT verified_position FROM upms_meta.replica_resync WHERE tenant_id = %s",
                                  (self.tenant,)), [(purged,)])
        self.assertTrue(any(c["may_exist"] for c in self.status(identity)["backups"] if c["kind"] == "secondary"))
        self.inst.retry_replica()
        self.assertFalse(any(c["may_exist"] for c in self.status(identity)["backups"] if c["kind"] == "secondary"))

    def test_BK5_r2_disabled_secondary_leaves_only_by_owner_attestation(self):
        self.enable()
        revision = self.capture()["result"]["result"]["revision_id"]
        self.assertIn("result", self.set_replica(False))
        identity = self.delete(revision)
        self.purge_to(identity, "purged_live")
        self.halt_standby()
        copies = [c for c in self.status(identity)["backups"] if c["kind"] == "secondary"]
        self.assertEqual(len(copies), 3)
        for copy in copies:
            self.assertTrue(copy["may_exist"])
            self.send("deletion_attest", request_id=new_id(), kind="attest_copy", deletion_id=identity,
                      copy=copy["copy"], credential=self.secrets["owner"], reason="fixture destruction")
        self.assertEqual({c["exit_basis"] for c in self.status(identity)["backups"]
                          if c["kind"] == "secondary"}, {"attested"})
        self.purge_to(identity, "managed_complete")


class ReplicaContinuityLogic(unittest.TestCase):
    # Files and crypto only. No PostgreSQL or Unix socket required.
    def test_p42r3_core_check_accepts_a_replayed_head_and_log_prefix_under_work(self):
        key = b"L" * 32
        when = "2026-12-26T12:00:00+00:00"
        head = rl.frame(key, {"kind": "commit", "decides": 1, "time": when,
                              "position": 1, "previous_digest": rl.GENESIS})
        later = rl.frame(key, {"kind": "commit", "decides": 2, "time": when,
                               "position": 2, "previous_digest": head.digest})
        standby = SimpleNamespace(connect=lambda: contextlib.nullcontext(), head=lambda *_: (7, when),
                                  secondary_head=Mock(return_value=(8, when)))
        remote = SimpleNamespace(frames=Mock(return_value=[head.framed]))
        directory = self.enterContext(tempfile.TemporaryDirectory())
        local = rl.FileLogCopy(os.path.join(directory, "recovery.log"))
        for entry in (head, later):
            local.append(entry.position, entry.framed)
        log = rl.RecoveryLog(key, local, None)
        conn = Mock()
        conn.execute.return_value.fetchone.return_value = (replica.STANDBY_SETTING,)
        core = replica.Core(standby, remote, None)
        core.active = core.kms_ready = True
        kms = SimpleNamespace(secondary_current=lambda: True)
        sampled = (1, head.digest, 1)
        with patch.object(replica.Standby, "head", return_value=(7, when)):
            self.assertEqual(core.status(conn, "fixture", log, kms, log_through=sampled), "core_synchronized")
            self.assertEqual(core.status(conn, "fixture", log, kms, through=(7, when),
                                         log_through=(2, later.digest, 1)), "core_synchronized")
            standby.secondary_head.return_value = (6, when)
            self.assertEqual(core.status(conn, "fixture", log, kms, log_through=sampled), "resynchronizing")
            standby.secondary_head.return_value = (8, when)
            remote.frames.return_value = []
            self.assertEqual(core.status(conn, "fixture", log, kms, log_through=sampled), "resynchronizing")

    def test_BK5_physical_residual_attestation_requires_unreachable_or_disabled_target(self):
        repository = Mock()
        repository.target_reachable.return_value = True
        binding = SimpleNamespace(active=True, backups=repository)
        committer = SimpleNamespace(replica=binding)
        self.assertFalse(deletion._physical_residual_attestable(committer, "secondary"))
        self.assertFalse(deletion._physical_residual_attestable(committer, "primary_spool"))
        binding.active = False
        self.assertTrue(deletion._physical_residual_attestable(committer, "secondary"))
        self.assertFalse(deletion._physical_residual_attestable(committer, "primary_spool"))
        binding.active = True
        repository.target_reachable.return_value = False
        self.assertTrue(deletion._physical_residual_attestable(committer, "secondary"))

    def test_BK5_result_key_retirement_requires_resync_after_disable(self):
        for verified in (None, 30):
            with self.subTest(verified=verified):
                conn = Mock()
                row = ("key", 1, "unit_data", "result", 10, 40, "scope-key", None)
                conn.execute.side_effect = [
                    Mock(fetchall=lambda: [row]),
                    Mock(),
                    Mock(fetchall=lambda: [row]),
                    Mock(),
                ]
                txn = SimpleNamespace(conn=conn, tenant_id="fixture", position=41, _committer=Mock(data_dir="/fixture"))
                with (patch.object(keys, "_retirement_context", return_value=((20, verified, 1), 0, [], False)),
                      patch.object(deletion, "unit_secondary_copies", return_value=[]),
                      patch.object(keys.archive, "pinned", return_value=False),
                      patch.object(keys, "_staging_holding", return_value=False),
                      patch.object(keys, "_archive_rows", return_value=False)):
                    keys.destroy_retired(txn)
                destroyed = [c for c in conn.execute.call_args_list if "state = 'destroyed'," in c.args[0]]
                self.assertEqual(len(destroyed), int(verified is not None))

    def test_T84_secondary_listing_error_preserves_holds_and_allows_custody(self):
        import errno
        from contextlib import nullcontext

        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            secondary, spool = root / "secondary", root / "spool"
            secondary.mkdir()
            spool.mkdir()
            wal = secondary / "000000010000000000000001.age"
            wal.touch()
            bundle = secondary / new_id()
            bundle.mkdir()
            at = replica_backup.now()
            repo = replica_backup.Repository(root=secondary, spool_dir=spool, replication_dsn=None, clock=lambda: at)
            iterdir = Path.iterdir
            for unreadable in (secondary, bundle):
                with self.subTest(nested=unreadable == bundle):
                    txn = SimpleNamespace(tenant_id="fixture", position=8, committed_at=at, conn=Mock(), insert=Mock())
                    txn.conn.execute.return_value.fetchone.return_value = (None,)
                    committer = SimpleNamespace(conninfo=None, tenant_id=txn.tenant_id, _commit_lock=threading.RLock(),
                                                internal=lambda fn: fn(txn))
                    conn = Mock()
                    conn.execute.return_value = []

                    def listing(path):
                        if path == unreadable:
                            raise OSError(errno.EIO, "fixture listing unavailable")
                        if path == secondary:
                            return iter((wal, bundle))
                        return iterdir(path)

                    with (patch.object(Path, "iterdir", listing),
                          patch.object(replica_backup, "connect", return_value=nullcontext(conn))):
                        repo._catalog_secondary(committer)
                        self.assertEqual([c.args[1][1] for c in conn.execute.call_args_list], ["secondary"])
                        records = {c.args[1]["location"]: c.args[1] for c in txn.insert.call_args_list}
                        expected = {replica_backup.UNIDENTIFIED}
                        if unreadable == bundle:
                            expected.add(wal.name)
                        self.assertEqual(set(records), expected)
                        residual = records[replica_backup.UNIDENTIFIED]
                        self.assertEqual((residual["kind"], residual["target"], residual["rotation_due"]),
                                         ("physical_residual", "secondary", None))
                        self.assertTrue(residual["may_exist"])
                        self.assertEqual((residual["covered_positions"].lower, residual["covered_positions"].upper),
                                         (None, None))
                        self.assertFalse(repo.target_reachable("secondary"))
                    self.assertEqual(repo.last_failure, {"kind": "OSError", "at": at.isoformat()})

    def test_T84_incomplete_secondary_scan_blocks_custody_if_hold_write_fails(self):
        from contextlib import nullcontext

        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            repo = replica_backup.Repository(root=root / "missing-secondary", spool_dir=root, replication_dsn=None)
            committer = SimpleNamespace(conninfo=None, tenant_id="fixture", _commit_lock=threading.RLock(),
                                        internal=Mock(side_effect=psycopg.OperationalError("fixture write failure")))
            conn = Mock()
            conn.execute.return_value = []
            instance = SimpleNamespace(replica=SimpleNamespace(active=False), committer=committer,
                                       cfg=SimpleNamespace(data_dir=root))
            with (patch.object(replica_backup, "connect", return_value=nullcontext(conn)),
                  patch.object(repo, "_rotate_spool") as rotate):
                with self.assertRaises(psycopg.OperationalError):
                    repo._catalog_secondary(committer)
                rotate.assert_not_called()
                committer.internal.assert_called_once()
                with self.assertRaises(psycopg.OperationalError):
                    repo.tick(instance)
                rotate.assert_called_once()
                self.assertEqual(committer.internal.call_count, 2)

    def test_T84_secondary_ignores_only_empty_root_lost_found(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root)
            lost_found = path / "lost+found"
            lost_found.mkdir()
            self.assertEqual(replica_backup._secondary_artifacts(path.iterdir(), {}), (False, [lost_found]))
            (lost_found / "recovered").touch()
            self.assertEqual(replica_backup._secondary_artifacts(path.iterdir(), {}), (True, []))

    def test_BK5_effective_status_holds_all_copy_kinds_without_reversing_recorded_state(self):
        row = {"state": "managed_complete", "units": [], "surfaces": [], "barrier_at": None,
               "barrier_ack_at": None, "deletion_id": "fixture", "execute_at": None, "reason_class": None,
               "missed_target": False, "retained_exceptions": [], "attestations": []}
        for kind in ("secondary", "base", "archive", "physical_residual"):
            with self.subTest(kind=kind):
                conn = Mock()
                conn.execute.side_effect = [[], SimpleNamespace(fetchall=list), SimpleNamespace(fetchone=lambda: (False,))]
                holding = [{"copy": "fixture", "target": "standby", "kind": kind, "may_exist": True}]
                with patch.object(deletion, "_copies", return_value=(holding, [], [])), \
                        patch.object(deletion, "_archive_context", return_value=(None, None, None)):
                    self.assertEqual(deletion.copy_state(conn, "fixture", row), "managed_complete")
                    summary, listings = deletion._status(conn, "fixture", SimpleNamespace(principal="owner", session_id=None), row)
                self.assertEqual((summary["state"], summary["recorded_state"], summary["copies_may_exist"]),
                                 ("purged_live", "managed_complete", True))
                self.assertEqual(listings["backups"], holding)

    def test_T84_secondary_wal_process_death_residue_is_catalogued_and_rotated(self):
        from contextlib import nullcontext

        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            secondary = root / "secondary"
            secondary.mkdir()
            source = root / "sealed"
            source.write_bytes(b"fixture encrypted WAL")
            dest = secondary / "000000010000000000000001.age"
            code = """import os, sys
from pathlib import Path
from upms import replica_backup
os.link = lambda *args: os._exit(86)
replica_backup._publish(Path(sys.argv[1]), Path(sys.argv[2]))
"""
            env = dict(os.environ, PYTHONPATH=str(Path(replica_backup.__file__).resolve().parents[1]))
            child = subprocess.run([sys.executable, "-B", "-c", code, str(source), str(dest)], env=env,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20)
            self.assertEqual(child.returncode, 86)
            (residue,) = secondary.iterdir()
            self.assertTrue(residue.name.startswith(f".tmp.{dest.name}."))
            self.assertEqual(residue.read_bytes(), source.read_bytes())
            self.assertFalse(dest.exists())

            at = replica_backup.now()
            repo = replica_backup.Repository(root=secondary, spool_dir=root, replication_dsn=None, clock=lambda: at)
            txn = SimpleNamespace(tenant_id="fixture", position=8, committed_at=at, conn=Mock(), insert=Mock())
            txn.conn.execute.return_value.fetchone.return_value = (None,)
            committer = SimpleNamespace(conninfo=None, tenant_id=txn.tenant_id, internal=lambda fn: fn(txn))
            conn = Mock()
            conn.execute.return_value = []
            with patch.object(replica_backup, "connect", side_effect=lambda *_a, **_kw: nullcontext(conn)):
                repo._catalog_secondary(committer)
                txn.insert.assert_called_once()
                _, record = txn.insert.call_args.args
                self.assertEqual((record["target"], record["kind"], record["location"], record["state"]),
                                 ("secondary", "wal_segment", dest.name, "staged"))
                self.assertIsNone(record["key_rewrite_position"])
                txn.conn.execute.reset_mock()
                replica_backup._publish(source, dest)
                self.assertTrue(residue.exists())
                conn.execute.return_value = Mock(fetchall=lambda: [(record["backup_id"], dest.name, "wal_segment")])

                def verify_exit(statement, _):
                    self.assertIn("verified_removal", statement)
                    self.assertEqual(list(secondary.iterdir()), [])

                txn.conn.execute.side_effect = verify_exit
                repo._rotate(SimpleNamespace(core_conninfo=None, cfg=SimpleNamespace(tenant=txn.tenant_id),
                                             committer=committer), record["rotation_due"])
                txn.conn.execute.assert_called_once()

    def test_T84_unidentified_physical_files_hold_until_absence_is_verified(self):
        from contextlib import nullcontext

        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            spool, secondary = root / "spool", root / "secondary"
            spool.mkdir()
            secondary.mkdir()
            (spool / "unrecognized").write_bytes(b"fixture local bytes")
            bundle = secondary / new_id()
            bundle.mkdir()
            (bundle / "unrecognized").write_bytes(b"fixture secondary bytes")
            at = replica_backup.now()
            repo = replica_backup.Repository(root=secondary, spool_dir=spool, replication_dsn=None, clock=lambda: at)
            txn = SimpleNamespace(tenant_id="fixture", position=8, committed_at=at, conn=Mock(), insert=Mock())
            committer = SimpleNamespace(conninfo=None, tenant_id=txn.tenant_id, internal=lambda fn: fn(txn))
            conn = Mock()
            conn.execute.return_value = []
            with patch.object(replica_backup, "connect", side_effect=lambda *_a, **_kw: nullcontext(conn)):
                repo._catalog_spool(committer)
                repo._catalog_secondary(committer)
                self.assertEqual(txn.insert.call_count, 2)
                for call, target in zip(txn.insert.call_args_list, ("primary_spool", "secondary")):
                    _, record = call.args
                    self.assertEqual((record["kind"], record["target"], record["rotation_due"]),
                                     ("physical_residual", target, None))
                    self.assertTrue(record["may_exist"])
                    self.assertIsNone(record["covered_positions"].upper)
                conn.execute.return_value = [(replica_backup.UNIDENTIFIED,)]
                repo._catalog_spool(committer)
                repo._catalog_secondary(committer)
                txn.conn.execute.assert_not_called()
                self.assertTrue((spool / "unrecognized").is_file())
                self.assertTrue((bundle / "unrecognized").is_file())
                shutil.rmtree(secondary)
                repo._catalog_secondary(committer)
                txn.conn.execute.assert_not_called()
                secondary.mkdir()
                (spool / "unrecognized").unlink()
                repo._catalog_spool(committer)
                repo._catalog_secondary(committer)
                self.assertEqual([call.args[1][-2:] for call in txn.conn.execute.call_args_list],
                                 [("primary_spool", None), ("secondary", repo.target_id)])

    def test_BK5_disabled_custody_ends_at_verified_resynchronization(self):
        holds = replica.disabled_standby_may_hold
        self.assertFalse(holds(4, None, None))
        self.assertTrue(holds(4, 5, 10))
        self.assertTrue(holds(6, 5, None))
        self.assertTrue(holds(6, 5, 10))
        self.assertFalse(holds(10, 5, 10))

    def test_PURGE_M_publication_residue_is_unit_scoped(self):
        with tempfile.TemporaryDirectory() as root:
            store = ObjectStore(str(Path(root) / "payloads"))
            self.addCleanup(store.close)
            unit = new_id()
            other = unit[:2] + new_id()[2:]
            store.publish(store.stage(new_id(), unit, b"fixture ciphertext"))
            committed = Path(store._committed_path(unit))
            residue = committed.with_name(f".tmp.{unit}.0123456789abcdef")
            unrelated = committed.with_name(f".tmp.{other}.0123456789abcdef")
            residue.write_bytes(b"fixture ciphertext")
            unrelated.write_bytes(b"unrelated fixture ciphertext")
            store.expire_staged()
            self.assertTrue(residue.exists())
            self.assertTrue(store.remove(unit))
            self.assertFalse(store.has_copy({unit}))
            self.assertTrue(unrelated.is_file())

    def test_BK6_replica_cli_requires_mirror_or_explicit_core_fixture(self):
        from contextlib import redirect_stderr

        args = ["--config", "fixture", "--test-replica", "pg", "log", "kms"]
        message = io.StringIO()
        with patch.object(daemon, "disable_dumps", side_effect=RuntimeError) as startup:
            with redirect_stderr(message), self.assertRaises(SystemExit) as refused:
                daemon.main(args)
            startup.assert_not_called()
        self.assertEqual(refused.exception.code, 2)
        self.assertIn("requires --test-replica-mirror", message.getvalue())
        with patch.object(daemon, "disable_dumps", side_effect=RuntimeError) as accepted, patch.object(daemon, "_log"):
            self.assertEqual(daemon.main([*args, "--test-replica-core-only"]), 2)
        accepted.assert_called_once()

    def test_BK3_disable_marker_at_head_obstructs_continuity(self):
        from upms.restore import prove_replica_head

        key, signing = b"L" * 32, bytes(32)
        when = "2026-11-23T14:30:00+00:00"
        head = rl.frame(key, {"kind": "commit", "decides": 1, "position": 1,
                              "previous_digest": rl.GENESIS, "time": when})
        with tempfile.TemporaryDirectory() as root:
            name, raw = disable_marker.encode("fixture", 1, when, signing)
            (Path(root) / name).write_bytes(raw)
            decision, basis = prove_replica_head(key, head.framed, instance="fixture",
                                                 signing_public=archive.signing_public_hex(signing),
                                                 targets=[backup.LocalTarget("fixture", root)], attest=lambda _: True)
        self.assertFalse(decision.proven)
        self.assertEqual(basis["position"], basis["markers"][0]["position"])

    def test_BK3_ii_iii_replica_head_requires_both_witnesses(self):
        from upms.restore import prove_replica_head

        key = b"L" * 32
        when = "2026-11-23T14:30:00+00:00"
        head = rl.frame(key, {"kind": "commit", "decides": 1, "position": 1,
                              "previous_digest": rl.GENESIS, "time": when})
        public = archive.signing_public_hex(bytes(32))
        with tempfile.TemporaryDirectory() as root:
            target = backup.LocalTarget("fixture", root)
            asserted, basis = prove_replica_head(key, head.framed, instance="fixture", signing_public=public,
                                                 targets=[target], attest=lambda _: True)
            self.assertTrue(asserted.proven)
            self.assertEqual(basis["time"], when)
            self.assertIn("without containment", basis["warning"])
            declined, _ = prove_replica_head(key, head.framed, instance="fixture", signing_public=public,
                                              targets=[target], attest=lambda _: None)
            self.assertFalse(declined.proven)
            with patch.object(target, "names", side_effect=OSError):
                offline, basis = prove_replica_head(key, head.framed, instance="fixture", signing_public=public,
                                                    targets=[target], attest=lambda _: False)
            self.assertFalse(offline.proven)
            self.assertEqual(basis["unreachable"], ["fixture"])
            name, raw = disable_marker.encode("fixture", 2, when, bytes(32))
            (Path(root) / name).write_bytes(raw)
            stale, basis = prove_replica_head(key, head.framed, instance="fixture", signing_public=public,
                                              targets=[target], attest=lambda _: True)
            self.assertFalse(stale.proven)
            self.assertEqual(basis["markers"][0]["position"], 2)

    def test_BK6_configuration_pending_refuses_the_old_mode(self):
        from contextlib import nullcontext

        core = replica.Core(None, None, None)
        core.configuration_pending = True
        conn = SimpleNamespace(transaction=nullcontext, execute=lambda _statement: None)
        with self.assertRaises(UpmsError) as failure:
            with core.transaction(conn, "fixture"):
                self.fail("a commit began while its mode was unconfirmed")
        self.assertEqual(failure.exception.code, "replica_unavailable")

    def test_BK6_log_conflict_status_overrides_the_mode(self):
        core = replica.Core(None, None, None)
        core.log_conflicted = True
        self.assertEqual(core.status(None, "fixture", None, None), "log_conflict")

    def test_V16_wal_interval_and_daily_7_day_retention(self):
        from datetime import datetime, timedelta, timezone

        at = datetime(2026, 11, 23, 12, tzinfo=timezone.utc)
        self.assertTrue(replica_backup.day_due(at, at + timedelta(days=1)))
        self.assertFalse(replica_backup.day_due(at, at + timedelta(hours=1)))
        self.assertEqual(replica_backup.RETENTION, timedelta(days=7))
        self.assertEqual(replica_backup.wal_names(1, "0/FF000000", "1/1000000", 1 << 24),
                         ["0000000100000000000000FF", "000000010000000100000000",
                          "000000010000000100000001"])
        with tempfile.TemporaryDirectory() as root:
            path = Path(root)
            segments = ("000000010000000000000001", "000000010000000000000002")
            (path / (segments[0] + ".age")).touch()
            self.assertFalse(replica_backup.cut_wal_is_present(path, segments))
            (path / (segments[1] + ".age")).touch()
            self.assertTrue(replica_backup.cut_wal_is_present(path, segments))

    def test_V16_cut_publication_waits_for_wal_after_the_insert_frontier(self):
        segment_size = 1 << 24
        segments = replica_backup.wal_names(1, "0/FF0000", "0/1000040", segment_size, end_exclusive=True)
        self.assertEqual(segments, ["000000010000000000000000", "000000010000000000000001"])
        self.assertEqual(replica_backup.wal_names(1, "0/FF0000", "0/1000000", segment_size,
                                                end_exclusive=True), segments[:1])
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            repo = replica_backup.Repository(root=root / "repo", spool_dir=root / "spool", replication_dsn=None)
            repo.root.mkdir()
            pending = root / "pending"
            pending.mkdir(mode=0o700)
            replica_backup.backup_work.mark_directory(pending, "physical")
            identity = new_id()
            (pending / "index.json").write_text(json.dumps({
                "id": identity, "lsn": "0/FFFFF8", "wal_end": "0/1000040",
                "wal": segments, "cut": 1, "cut_at": "2026-11-23T12:00:00+00:00",
            }))
            for name in (*replica_backup.NAMES, "cut.age"):
                (pending / name).write_bytes(b"fixture ciphertext")
            rows = [(f"{identity}/{name}", "staged") for name in replica_backup.NAMES]
            connection = Mock()
            connection.execute.return_value = rows
            instance = SimpleNamespace(core_conninfo="fixture", cfg=SimpleNamespace(tenant="fixture", data_dir=root),
                                       committer=Mock(), replica=SimpleNamespace(active=True, backups=repo))

            from contextlib import nullcontext
            instance.committer._commit_lock = nullcontext()
            with patch.object(replica_backup, "connect", return_value=nullcontext(connection)):
                (repo.root / (segments[0] + ".age")).touch()
                repo._finish(instance, pending)
                self.assertTrue(pending.is_dir())
                self.assertFalse((repo.root / identity).exists())
                instance.committer.internal.assert_not_called()
                (repo.root / (segments[1] + ".age")).touch()
                repo._finish(instance, pending)
                instance.committer.internal.assert_called_once()
                self.assertTrue((repo.root / identity / "cut.age").is_file())
                self.assertFalse(pending.exists())

    def test_V16_archive_acknowledges_only_postgresql_backup_history_without_spooling(self):
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            source = root / "source"
            source.write_bytes(b"fixture backup history")
            directory = root / "spool"
            directory.mkdir()

            def archive_file(name):
                with patch.object(sys, "argv", ["archive_command", str(source), name, str(directory)]):
                    return replica_backup.main()

            segment = "00000001000000AB000000CD"
            self.assertEqual(archive_file(f"{segment}.00000ABC.backup"), 0)
            for name in ("00000002.history", f"{segment}.partial", f"{segment}.backup",
                         f"{segment}.00000abc.backup", f"{segment}.0000002.backup",
                         f"{segment}.000000280.backup", f"{segment}.0000002G.backup",
                         f"{segment.lower()}.00000028.backup", f"{segment}.00000028.BACKUP",
                         f"{segment}.00000028.backup\n", f"dir/{segment}.00000028.backup"):
                with self.subTest(filename=name):
                    self.assertEqual(archive_file(name), 1)
            self.assertEqual(list(directory.iterdir()), [])

    def test_V16_spool_durability_collision_and_secondary_uses_encryption(self):
        import pyrage
        from pyrage import x25519

        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            name = "000000010000000000000001"
            source = root / "segment"
            raw = b"fixture WAL bytes"
            source.write_bytes(raw)
            replica_backup.spool(source, name, root)
            replica_backup.spool(source, name, root)
            self.assertEqual((root / name).read_bytes(), raw)
            source.write_bytes(b"conflicting WAL")
            with self.assertRaises(UpmsError):
                replica_backup.spool(source, name, root)
            identity = x25519.Identity.generate()
            sealed = root / "sealed"
            replica_backup._seal(root / name, sealed, identity.to_public())
            self.assertEqual(pyrage.decrypt(sealed.read_bytes(), [identity]), raw)
            self.assertNotIn(raw, sealed.read_bytes())

    def test_C2_V29_mirror_rechecks_staged_bytes_before_publication(self):
        with tempfile.TemporaryDirectory() as root:
            primary = ObjectStore(str(Path(root) / "primary"))
            secondary = ObjectStore(str(Path(root) / "secondary"))
            self.addCleanup(primary.close)
            self.addCleanup(secondary.close)
            staged = primary.stage(new_id(), new_id(), b"fixture ciphertext")
            mirror.stage(primary, secondary, staged)
            self.assertFalse(secondary.exists(staged.unit))
            with patch.object(secondary, "publish", side_effect=OSError), self.assertRaises(UpmsError) as held:
                mirror.publish(secondary, staged.unit, staged.digest, staged.run_id)
            self.assertEqual(held.exception.code, "replica_unavailable")
            mirror.publish(secondary, staged.unit, staged.digest, staged.run_id)
            self.assertEqual(secondary.get(staged.unit, staged.digest), b"fixture ciphertext")

    def test_p37r3_an_unreadable_staged_copy_on_the_mirror_is_replaced(self):
        """D4 §14.3, V-29 (F-B29-04): it stops neither the save nor, afterwards, its publication."""
        with tempfile.TemporaryDirectory() as root:
            primary = ObjectStore(str(Path(root) / "primary"))
            secondary = ObjectStore(str(Path(root) / "secondary"))
            self.addCleanup(primary.close)
            self.addCleanup(secondary.close)
            now = time.time()
            secondary.clock = lambda: now               # the repair comes in the same second (F-B33-05)
            staged = primary.stage(new_id(), new_id(), b"fixture ciphertext")
            mirror.stage(primary, secondary, staged)
            (old,), read = os.listdir(secondary.staging), objectstore._read_regular

            def reading(fd, name):
                if (fd, name) == (secondary._staging, old):
                    raise OSError(5, "input/output error")
                return read(fd, name)

            with patch.object(objectstore, "_read_regular", reading):
                mirror.stage(primary, secondary, staged)
                mirror.publish(secondary, staged.unit, staged.digest, staged.run_id)
            self.assertEqual(secondary.get(staged.unit, staged.digest), b"fixture ciphertext")

    def test_p42r_a_repair_replaces_a_mirror_file_that_cannot_be_read(self):
        """D4 §§8.2, 14.3 (F-GP42-01): as on the primary, and only the owner's repair does."""
        with tempfile.TemporaryDirectory() as root:
            primary, secondary = (ObjectStore(str(Path(root) / name)) for name in ("primary", "secondary"))
            self.addCleanup(primary.close)
            self.addCleanup(secondary.close)
            staged = primary.stage(new_id(), new_id(), b"fixture ciphertext")
            for store in (primary, secondary):
                store.publish(store.stage(staged.run_id, staged.unit, b"fixture ciphertext"))
            path, read = secondary._committed_path(staged.unit), os.read
            broken = os.stat(path).st_ino

            def reading(fd, size):
                if os.fstat(fd).st_ino == broken:
                    raise OSError(5, "input/output error")
                return read(fd, size)

            with patch.object(objectstore.os, "read", reading):
                with self.assertRaises(OSError):
                    mirror.copy(primary, secondary, staged.unit, staged.digest)
                self.assertEqual(os.stat(path).st_ino, broken)
                mirror.copy(primary, secondary, staged.unit, staged.digest, repair=True)
                self.assertEqual(secondary.get(staged.unit, staged.digest), b"fixture ciphertext")


SITE_LOSS = 900         # seconds: V-16, from the accepted limit for the loss of a site


class DurableNames:
    """When each file became durable under its name: the end of the first sync of its directory that began when
    the file had the name and was itself synced. The time belongs to this one state of the file: a replacement
    or a later write needs both syncs again. The name of a directory needs only the sync of its parent. It watches this process's own ``os.fsync``, below ``roots``."""

    def __init__(self, *roots, clock=time.monotonic):
        self.clock, self.roots = clock, list(roots)
        self._synced, self._named = set(), {}       # states of files; {path: (state, time)}
        self._lock, self._fsync = threading.Lock(), os.fsync

    @staticmethod
    def _state(info, path=None):
        if stat.S_ISDIR(info.st_mode):
            return info.st_dev, info.st_ino
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").digest()
        return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, digest

    def fsync(self, fd):
        info, found, synced = os.fstat(fd), {}, None
        if stat.S_ISDIR(info.st_mode):
            directory = Path(os.readlink(f"/proc/self/fd/{fd}"))
            if any(directory.is_relative_to(root.resolve()) for root in self.roots):
                for entry in os.scandir(directory):
                    with contextlib.suppress(FileNotFoundError):
                        if (state := self._state(entry.stat(), Path(entry.path))) in self._synced or entry.is_dir():
                            found[directory / entry.name] = state
        elif stat.S_ISREG(info.st_mode):
            # The publisher may have opened a write-only descriptor. Reopen the same inode for reading.
            link = Path(f"/proc/self/fd/{fd}")
            if not self.roots or any(link.resolve().is_relative_to(root.resolve()) for root in self.roots):
                synced = self._state(info, link)
        self._fsync(fd)
        at = self.clock()
        with self._lock:
            if synced is not None:
                self._synced.add(synced)
            for path, state in found.items():
                if self._named.get(path, (None,))[0] != state:
                    self._named[path] = state, at

    def since(self, path, info=None):
        """The time for the file that ``info`` describes, or for the one there now; None if it is not durable."""
        state, at = self._named.get(path.resolve(), (None, None))
        return at if state == self._state(info or path.stat(), path) else None


def wal_outcome(required, dispatched, *, primary, secondary, spool, since, identity):
    """V-16 for one commit: the outcome, and the upper bound of its age where there is one. ``since`` tells when
    exactly the file whose bytes are compared here became durable."""
    ages = []
    for name in required:
        sealed = secondary / (name + ".age")
        if not sealed.is_file():
            return ("left in the spool" if (spool / name).is_file() else "missing"), None
        with sealed.open("rb") as file:
            info, data = os.fstat(file.fileno()), file.read()
        try:
            same = pyrage.decrypt(data, [identity]) == (primary / name).read_bytes()
        except pyrage.DecryptError:
            same = False
        if not same:
            return "differs from the primary", None
        at = since(sealed, info)
        if at is None:
            return "publication not confirmed", None
        ages.append(at - dispatched)
    return ("late" if max(ages) > SITE_LOSS else "delivered"), max(ages)


def segments_of(start, end, segment_bytes):
    """The first and the last segment with a byte of [start, end)."""
    return start // segment_bytes, (end - 1) // segment_bytes


def check_window(case, name, result, records, *, full):
    case.assertEqual(result.skipped, [])
    case.assertEqual(result.expectedFailures, [])
    case.assertTrue(result.testsRun == 1 and result.wasSuccessful(),
                    "\n".join(text for _, text in result.errors + result.failures))
    record, = records
    case.assertEqual(record["case"], {"steady": "steady", "after_restart": "after a restart",
                                      "after_idle": "last commit after idle"}[name])
    case.assertEqual(record["limit_s"], SITE_LOSS)
    case.assertGreater(record["commits"], 0)
    case.assertEqual(len(record["ages_s"]), record["commits"])
    case.assertEqual(record["outcomes"], ["delivered"])
    case.assertTrue(all(age is not None and 0 <= age <= SITE_LOSS for _, age, *_ in record["ages_s"]))
    if full:
        case.assertTrue(record["full_window"])
        case.assertGreaterEqual(record["observed_after_the_last_commit_s"], SITE_LOSS)


class WalOutcomes(unittest.TestCase):
    def test_V16_a_skip_or_a_short_record_cannot_qualify_a_window(self):
        result = unittest.TestResult()
        inner = unittest.FunctionTestCase(lambda: None)
        inner.run(result)
        record = {"case": "steady", "limit_s": 900, "commits": 1, "ages_s": [["one", 10]],
                  "outcomes": ["delivered"], "full_window": True, "observed_after_the_last_commit_s": 900}
        check_window(self, "steady", result, [record], full=True)
        for change in ({"ages_s": []}, {"full_window": False}, {"observed_after_the_last_commit_s": 899}):
            with self.assertRaises(AssertionError):
                check_window(self, "steady", result, [{**record, **change}], full=True)
        result.addSkip(inner, "fixture unavailable")
        with self.assertRaises(AssertionError):
            check_window(self, "steady", result, [record], full=True)

    def test_V16_the_deadline_and_each_fault_are_told_apart(self):
        identity = x25519.Identity.generate()
        with tempfile.TemporaryDirectory() as root:
            primary, secondary, spool = (Path(root) / name for name in ("primary", "secondary", "spool"))
            for path in (primary, secondary, spool):
                path.mkdir()
            names = ["000000010000000000000001", "000000010000000000000002"]
            for name in names:
                (primary / name).write_bytes(name.encode() * 100)
                replica_backup._seal(primary / name, secondary / (name + ".age"), identity.to_public())
            first, last = (secondary / (name + ".age") for name in names)

            def outcome(at):
                durable = {first.name: 5.0} | ({} if at is None else {last.name: at})
                return wal_outcome(names, 100.0, primary=primary, secondary=secondary, spool=spool,
                                   since=lambda path, _: durable.get(path.name), identity=identity)

            self.assertEqual(outcome(1000.0), ("delivered", 900.0))
            self.assertEqual(outcome(1000.001)[0], "late")
            self.assertEqual(outcome(None), ("publication not confirmed", None))
            whole = last.read_bytes()
            last.write_bytes(whole[:-1])                                        # damaged
            self.assertEqual(outcome(200.0)[0], "differs from the primary")
            last.write_bytes(pyrage.encrypt((primary / names[1]).read_bytes()[:-1], [identity.to_public()]))
            self.assertEqual(outcome(200.0)[0], "differs from the primary")     # sealed, but too short
            last.unlink()
            self.assertEqual(outcome(200.0)[0], "missing")
            (spool / names[1]).write_bytes((primary / names[1]).read_bytes())
            self.assertEqual(outcome(200.0)[0], "left in the spool")
            # A record across the boundary needs both segments; the later one alone is a chain with a hole.
            self.assertEqual([segments_of(start, end, 100) for start, end in ((190, 200), (190, 201), (200, 201))],
                             [(1, 1), (1, 2), (2, 2)])
            last.write_bytes(whole)
            self.assertEqual(outcome(200.0)[0], "delivered")
            first.unlink()
            self.assertEqual(outcome(200.0)[0], "missing")

    def test_V16_a_name_is_durable_only_after_its_file_and_then_its_directory(self):
        now = [0.0]
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            watch, name = DurableNames(root, clock=lambda: now[0]), root / "name"
            with patch.object(os, "fsync", watch.fsync):
                name.write_bytes(b"fixture")
                now[0] = 1.0
                replica_backup._sync_dir(root)              # the file itself is not synced yet
                self.assertIsNone(watch.since(name))
                with name.open("rb") as file:
                    os.fsync(file.fileno())
                self.assertIsNone(watch.since(name))
                now[0] = 901.0                              # visible all the time, durable only now
                replica_backup._sync_dir(root)
                self.assertEqual(watch.since(name), 901.0)
                folder = root / "folder"
                folder.mkdir()
                now[0] = 902.0
                replica_backup._sync_dir(folder)            # its own sync does not make its name durable
                self.assertIsNone(watch.since(folder))
                replica_backup._sync_dir(root)
                now[0] = 903.0
                (folder / "later").touch()
                self.assertEqual(watch.since(folder), 902.0)

    def test_V16_same_inode_same_length_restored_mtime_needs_both_syncs(self):
        now = [10.0]
        with tempfile.TemporaryDirectory() as root:
            name = Path(root) / "segment"
            watch = DurableNames(Path(root), clock=lambda: now[0])
            with patch.object(os, "fsync", watch.fsync):
                name.write_bytes(b"wrong")
                prior = name.stat()
                with name.open("rb") as stream:
                    os.fsync(stream.fileno())
                replica_backup._sync_dir(Path(root))
                self.assertEqual(watch.since(name), 10)
                now[0] = 899
                name.write_bytes(b"right")
                os.utime(name, ns=(prior.st_atime_ns, prior.st_mtime_ns))
                self.assertIsNone(watch.since(name))
                replica_backup._sync_dir(Path(root))
                self.assertIsNone(watch.since(name))
                with name.open("rb") as stream:
                    os.fsync(stream.fileno())
                self.assertIsNone(watch.since(name))
                now[0] = 901
                replica_backup._sync_dir(Path(root))
                self.assertEqual(watch.since(name), 901)

    def test_V16_a_replacement_does_not_inherit_the_time_of_the_file_before_it(self):
        """Wrong bytes durable at 10 s, the right ones visible at 899 s and durable at 901 s."""
        identity, now = x25519.Identity.generate(), [10.0]
        with tempfile.TemporaryDirectory() as root:
            primary, secondary = Path(root) / "primary", Path(root) / "secondary"
            for path in (primary, secondary):
                path.mkdir()
            segment = "000000010000000000000001"
            (primary / segment).write_bytes(b"right" * 100)
            (primary / "wrong").write_bytes(b"wrong" * 100)
            watch = DurableNames(secondary, clock=lambda: now[0])

            def outcome():
                return wal_outcome([segment], 0.0, primary=primary, secondary=secondary, spool=secondary,
                                   since=watch.since, identity=identity)

            with patch.object(os, "fsync", watch.fsync):
                replica_backup._seal(primary / "wrong", secondary / (segment + ".age"), identity.to_public())
                replica_backup._sync_dir(secondary)
                self.assertEqual(outcome(), ("differs from the primary", None))
                now[0] = 899.0
                replica_backup._seal(primary / segment, secondary / "new", identity.to_public())
                os.replace(secondary / "new", secondary / (segment + ".age"))
                self.assertEqual(outcome(), ("publication not confirmed", None))
                now[0] = 901.0
                replica_backup._sync_dir(secondary)
                self.assertEqual(outcome(), ("late", 901.0))


class SecondaryWal(ReplicaDeletionFixture):
    """V-16, replica branch: commits of the real product, its archive command on the primary, its backup worker
    and the secondary's files. What is required comes from the primary's own write-ahead log."""
    archive_wal = True
    watch = None
    POLL = 0.2              # seconds between two looks at the primary's position
    SETUP = 120             # seconds for the first base backup, with a switch by the fixture
    STIMULI = 600           # seconds for the three switches of the steady case

    def setUp(self):
        super().setUp()
        self.enable()
        self.primary_sql("CREATE EXTENSION pg_walinspect")
        # Keeps the primary's segments for the comparison.
        self.primary_sql("SELECT pg_create_physical_replication_slot('fixture_wal', true)")
        (self.wal_start,), = self.primary_sql("SELECT (restart_lsn - '0/0')::bigint FROM pg_replication_slots"
                                              " WHERE slot_name = 'fixture_wal'")
        # At this level PostgreSQL says of each switch by its timer that it was the timer.
        self.primary_sql("ALTER SYSTEM SET log_min_messages = 'debug1'")
        self.primary_sql("SELECT pg_reload_conf()")
        self.repository = replica_backup.Repository(
            root=Path(self.secondary.root) / "repository", spool_dir=self.primary.wal_spool,
            replication_dsn=self.primary.conninfo(self.dbname, "upms_backup"))
        self.inst.replica.backups = self.repository
        self.settings = self.effective_settings()
        self.assertEqual((self.settings["archive_mode"], self.settings["archive_timeout"]), ("on", "1min"))
        self.assertEqual(self.primary_sql("SELECT pg_is_in_recovery()"), [(False,)])
        self.assertIn("-m upms.replica_backup '%p' '%f'", self.settings["archive_command"])
        (self.segment_bytes,), = self.primary_sql("SELECT pg_size_bytes(current_setting('wal_segment_size'))")
        self.stimuli, self.opened, self.passes = [], [], []

    def effective_settings(self):
        return dict(self.primary_sql(
            "SELECT name, current_setting(name) FROM pg_settings WHERE name IN ('server_version', 'wal_segment_size',"
            " 'archive_mode', 'archive_timeout', 'archive_command', 'archive_library', 'checkpoint_timeout',"
            " 'max_wal_size', 'fsync', 'full_page_writes', 'synchronous_commit', 'synchronous_standby_names',"
            " 'wal_level') UNION ALL SELECT 'build', version()"))

    def primary_sql(self, query, params=()):
        """On the primary, outside the product's database."""
        return self.sql(query, params, dsn=self.primary.conninfo())

    def position(self):
        (value,), = self.primary_sql("SELECT (pg_current_wal_insert_lsn() - '0/0')::bigint")
        return value

    def segment_names(self, first, last):
        """The primary's own names for a run of segments, both ends included."""
        return [name for name, in self.primary_sql(
            "SELECT pg_walfile_name('0/0'::pg_lsn + n * %s::numeric + 1) FROM generate_series(%s::bigint, %s) n ORDER BY n",
            (self.segment_bytes, first, last))]

    def commit(self, name):
        """One capture. Its segments: from the verified start to the end of the commit record."""
        before = self.position()
        dispatched = self.watch.clock()
        revision = self.capture()["result"]["result"]["revision_id"]
        (transaction,), = self.sql("SELECT xmin::text FROM canonical.event WHERE revision_id = %s", (revision,))
        (start, end), = self.primary_sql(
            "SELECT (start_lsn - '0/0')::bigint, (end_lsn - '0/0')::bigint"
            " FROM pg_get_wal_records_info('0/0'::pg_lsn + %s::numeric, pg_current_wal_insert_lsn())"
            " WHERE resource_manager = 'Transaction' AND record_type = 'COMMIT' AND xid::text = %s",
            (before, transaction))
        segments = segments_of(start, end, self.segment_bytes)
        required = self.segment_names(self.first, segments[1])
        self.stimuli.append({"name": name, "dispatched": dispatched, "before": before, "start": start, "end": end,
                             "timeline": required[-1][:8], "segments": segments, "required": required})

    def outcome(self, required, dispatched):
        return wal_outcome(required, dispatched, primary=Path(self.primary.data) / "pg_wal",
                           secondary=self.repository.root, spool=self.repository.spool, since=self.watch.since,
                           identity=self.identity())

    def outcomes(self):
        return [self.outcome(item["required"], item["dispatched"]) for item in self.stimuli]

    def identity(self):
        return x25519.Identity.from_str(self.kms.get_secret(replica_backup.SECRET).decode("ascii"))

    def verified_start(self):
        """The published base backup was durable on the secondary, its folder's name included, before it was listed as
        current. It is whole, and so is every segment that it needs.
        Each required chain starts at the first of them. The range comes from the primary's own log: from the end
        of the base backup to the mark that the product writes at the recovery cut."""
        ((location, cut, listed),) = self.sql(
            "SELECT location, upper(covered_positions) - 1, extract(epoch FROM current_at)::float8"
            " FROM canonical.backup_inventory WHERE kind = 'base' AND state = 'current'")
        listed += self.watch.clock() - time.time()                  # on the clock of the watch
        bundle = self.repository.root / Path(location).parent
        durable = {path.name: self.watch.since(path) for path in (bundle, *bundle.iterdir())}
        self.assertEqual({name: at is not None and at <= listed for name, at in durable.items()},
                         dict.fromkeys((bundle.name, "base.age", "payloads.age", "keys.age", "cut.age"), True))
        ((start, end),) = self.primary_sql(
            "SELECT (max(end_lsn) FILTER (WHERE record_type = 'BACKUP_END') - '0/0')::bigint,"
            " (max(end_lsn) FILTER (WHERE description LIKE '%%\"upms\\_recovery\\_cut\"%%') - '0/0')::bigint"
            " FROM pg_get_wal_records_info('0/0'::pg_lsn + %s::numeric, pg_current_wal_insert_lsn())"
            " WHERE resource_manager IN ('XLOG', 'LogicalMessage')", (self.wal_start,))
        self.first, last = segments_of(start, end, self.segment_bytes)
        needed = self.segment_names(self.first, last)
        index = json.loads(pyrage.decrypt((bundle / "cut.age").read_bytes(), [self.identity()]))
        self.assertEqual((index["cut"], replica_backup.lsn_bytes(index["wal_end"]), index["wal"]), (cut, end, needed))
        self.assertEqual(self.outcome(needed, self.watch.clock())[0], "delivered")
        with tempfile.TemporaryDirectory() as copy:
            data = Path(copy) / "data"
            data.mkdir()
            with tarfile.open(fileobj=io.BytesIO(pyrage.decrypt((bundle / "base.age").read_bytes(),
                                                                [self.identity()]))) as parts:
                parts.extractall(copy, filter="data")
            with tarfile.open(Path(copy) / "base.tar.gz") as files:
                files.extractall(data, filter="data")
            shutil.move(Path(copy) / "backup_manifest", data)
            check = subprocess.run([os.path.join(self.primary.bin, "pg_verifybackup"), "--no-parse-wal", "--quiet", str(data)],
                                   capture_output=True, text=True)
            self.assertEqual((check.returncode, check.stderr), (0, ""))

    # ---- real time: only PostgreSQL's timer closes a segment
    def start_worker(self):
        """The daemon's own loop around the backup worker. The end of each of its passes is noted."""
        server, work = self.server, self.repository._tick

        def noted(instance):
            try:
                work(instance)
            finally:
                self.passes.append(time.monotonic())

        self.repository._tick = noted
        self.worker = threading.Thread(target=server._replica_backups)

        def stop(worker=self.worker):
            server._stop.set()
            worker.join()
            self.repository._tick = work

        self.addCleanup(stop)
        self.worker.start()
        return stop

    def watch_primary(self, seconds, until=lambda: False):
        """Look at the primary until then, and note when each new segment was opened."""
        end = time.monotonic() + seconds
        while time.monotonic() < end and not until():
            number = self.position() // self.segment_bytes
            if not self.opened or self.opened[-1][0] != number:
                self.opened.append((number, time.monotonic()))
            time.sleep(self.POLL)

    def begin(self, case, workload):
        """Say what the run is bound to. Then the day's base backup reaches the secondary, so that nothing but the
        timer is due."""
        self.case = case
        print("V-16 bound: " + json.dumps({
            "case": case, "workload": workload, "limit_s": SITE_LOSS, "full_window": self.full_window,
            "settings": self.settings, "secondary_target": str(self.repository.root),
            "restart": "pg_ctl stop -m fast, then a start with the same settings"}, sort_keys=True), flush=True)
        self.watch.roots.append(self.repository.root)
        self.stop_worker = self.start_worker()
        pending = Path(self.cfg.data_dir) / "replica-backup" / "pending"
        self.watch_primary(self.SETUP, pending.is_dir)
        self.primary_sql("SELECT pg_switch_wal()")

        def bases():
            return self.sql("SELECT count(*) FROM canonical.backup_inventory WHERE kind = 'base' AND state = 'current'")

        self.watch_primary(self.SETUP, lambda: bases() == [(1,)])
        self.assertEqual(bases(), [(1,)], "no verified start: the first base backup is not on the secondary; the primary"
                         f" says of its archive {self.primary_sql('SELECT * FROM pg_stat_archiver')}")
        self.verified_start()
        self.log_start = self.log_end()

    def log_end(self):
        return os.path.getsize(os.path.join(self.primary.root, "log"))

    def log_lines(self, words):
        with open(os.path.join(self.primary.root, "log")) as log:
            log.seek(self.log_start)
            return [line.strip() for line in log if words in line]

    def other_switches(self):
        """How many switches since the first commit were not the timer's: PostgreSQL logs each of those."""
        ((switches,),) = self.primary_sql(
            "SELECT count(*) FROM pg_get_wal_records_info('0/0'::pg_lsn + %s::numeric, pg_current_wal_insert_lsn())"
            " WHERE resource_manager = 'XLOG' AND record_type = 'SWITCH'", (self.stimuli[0]["before"],))
        return switches - len(self.log_lines("write-ahead log switch forced (archive_timeout=60)"))

    def masks(self):
        """Every cause but the timer that closed a segment of a timed commit. Only what the log holds after the
        first commit counts: the shutdown record of a restart comes before it and closes nothing."""
        found = []
        opened = dict(self.opened)
        for number in range(self.stimuli[0]["segments"][0], self.stimuli[-1]["segments"][1] + 1):
            types = [name for name, in self.primary_sql(
                "SELECT record_type FROM pg_get_wal_records_info('0/0'::pg_lsn + %s::numeric, '0/0'::pg_lsn + %s::numeric)"
                " WHERE resource_manager = 'XLOG' AND record_type IN ('SWITCH', 'BACKUP_END', 'CHECKPOINT_SHUTDOWN')",
                (max(number * self.segment_bytes, self.stimuli[0]["start"]), (number + 1) * self.segment_bytes))]
            if types != ["SWITCH"]:
                found.append((number, types or "segment fill"))
            # PostgreSQL counts whole seconds, and this test looks every POLL seconds.
            if opened[number + 1] - opened[number] < 59:
                found.append((number, f"closed after {opened[number + 1] - opened[number]:.1f} s"))
        if others := self.other_switches():
            found.append(f"{others} switches were not the timer's")
        found += [line for line in self.log_lines("checkpoint starting:")
                  if line.split("checkpoint starting:")[1].split() != ["time"]]
        return found

    @property
    def full_window(self):
        """V-16 asks that the worker runs through the final deadline: only such a run can be kept as evidence."""
        return os.environ.get("UPMS_V16_FULL_WINDOW") == "1"

    def settle(self):
        """No further commit by the test. The worker runs until every outcome is known, 900 s at the most; with
        UPMS_V16_FULL_WINDOW=1 it runs through the final deadline."""
        last = self.stimuli[-1]

        def published():
            paths = [self.repository.root / (name + ".age") for name in last["required"]]
            return all(path.is_file() and self.watch.since(path) is not None for path in paths)

        self.watch_primary(last["dispatched"] + SITE_LOSS - time.monotonic(),
                           lambda: not self.full_window and published())
        working, ended, passes = self.worker.is_alive(), time.monotonic(), list(self.passes)
        outcomes, masks = self.outcomes(), self.masks() if published() else []
        activity = dict(self.primary_sql(
            "SELECT resource_manager || ' ' || record_type, count(*) FROM pg_get_wal_records_info("
            "'0/0'::pg_lsn + %s::numeric, pg_current_wal_insert_lsn())"
            " WHERE resource_manager IN ('Transaction', 'XLOG') GROUP BY 1", (self.stimuli[0]["before"],)))
        ages = [age for _, age in outcomes if age is not None]
        record = {"case": self.case, "commits": len(self.stimuli), "limit_s": SITE_LOSS, "full_window": self.full_window,
                  "max_age_s": round(max(ages), 1) if ages else None, "outcomes": sorted({word for word, _ in outcomes}),
                  "ages_s": [[item["name"], None if age is None else round(age, 1), item["timeline"],
                              f"{item['start']:X}-{item['end']:X}"] for item, (_, age) in zip(self.stimuli, outcomes)],
                  "segments_required": len(last["required"]), "masks": masks,
                  "open_segment_s": [round(b[1] - a[1], 1) for a, b in zip(self.opened, self.opened[1:])],
                  "observed_after_the_last_commit_s": round(ended - last["dispatched"], 1),
                  "worker": {"alive": working, "passes": len(passes), "last_failure": self.repository.last_failure,
                             "last_pass_before_the_end_s": round(ended - passes[-1], 1)},
                  "records_to_the_end": activity}
        self.assertEqual(len(outcomes), len(self.stimuli))
        if self.full_window:
            self.assertGreaterEqual(ended - last["dispatched"], SITE_LOSS)
        self.records.append(record)
        print("V-16 record: " + json.dumps(record, sort_keys=True, default=str), flush=True)
        self.assertEqual([(item["name"], word) for item, (word, _) in zip(self.stimuli, outcomes)],
                         [(item["name"], "delivered") for item in self.stimuli])
        # The loop waits 15 s between two passes.
        self.assertTrue(working and ended - passes[-1] < 60, "the backup worker stopped before the end")
        self.assertEqual(self.effective_settings(), self.settings)
        self.assertEqual(masks, [], "INCONCLUSIVE: something other than the timer closed a segment")

    def case_steady(self):
        self.begin("steady", "one capture about every 10 s, and one just after each of three timer switches")
        self.commit("first")
        switches, end = 0, time.monotonic() + self.STIMULI
        while switches < 3 and time.monotonic() < end:
            count = len(self.opened)
            self.watch_primary(10, lambda: len(self.opened) > count)
            switches += len(self.opened) - count
            self.commit("steady" if len(self.opened) == count else "just after a switch")
        self.settle()
        self.assertEqual(sum(item["name"] == "just after a switch" for item in self.stimuli), 3)

    def case_after_restart(self):
        self.begin("after a restart", "one capture, the first after a normal restart of the primary")
        self.stop_worker()
        self.close_instance()
        self.primary._run("pg_ctl", "-D", self.primary.data, "-w", "-m", "fast", "stop")
        self.primary.resume()
        self.start_instance()
        self.inst.retry_replica()
        self.inst.replica.backups = self.repository
        self.watch_primary(1)
        self.stop_worker = self.start_worker()
        self.log_start = self.log_end()
        self.commit("first after a restart")
        self.settle()

    def case_after_idle(self):
        self.begin("last commit after idle", "one capture, 150 s without any, one last capture")
        self.commit("before the idle time")
        self.watch_primary(150)
        self.commit("last, after idle")
        self.settle()


@unittest.skipUnless(UNIX, "the replica needs the log-copy Unix socket; PostgreSQL may use TCP or Unix")
class SecondaryWalInRealTime(unittest.TestCase):
    def test_V16_every_commit_is_durable_on_the_secondary_within_900_seconds(self):
        """Three cases side by side, each on its own primary and secondary: PostgreSQL's timer has no test
        clock, and after a restart it can take five minutes."""
        watch = DurableNames()

        def run(case):
            result = unittest.TestResult()
            fixture = type(f"SecondaryWal_{case}", (SecondaryWal,), {"watch": watch, "records": []})
            unittest.TestSuite([fixture(f"case_{case}")]).run(result)
            return result, fixture.records

        cases = ("steady", "after_restart", "after_idle")
        with patch.object(os, "fsync", watch.fsync), ThreadPoolExecutor(len(cases)) as pool:
            results = list(pool.map(run, cases))
        for case, (result, records) in zip(cases, results):
            with self.subTest(case=case):
                check_window(self, case, result, records, full=os.environ.get("UPMS_V16_FULL_WINDOW") == "1")


@unittest.skipUnless(UNIX, "the replica needs the log-copy Unix socket; PostgreSQL may use TCP or Unix")
class SecondaryWalPath(SecondaryWal):
    def test_V16_the_delivery_neither_drops_shortens_keeps_nor_delays_a_segment(self):
        """The same path and the same judgement without the timer: the fixture closes the segments and moves the
        clock past the deadline. This is no evidence about timing."""
        skipped = [0.0]
        self.watch = DurableNames(self.repository.root, clock=lambda: time.monotonic() + skipped[0])
        with patch.object(os, "fsync", self.watch.fsync):
            for _ in range(2):                                  # the first base backup, and its publication
                self.repository.tick(self.inst)
                self.close_segment()
            self.repository.tick(self.inst)
            self.verified_start()
            self.log_start = self.log_end()
            for name in ("one", "two"):
                self.commit(name)
                self.close_segment()
            self.assertEqual(self.stimuli[1]["segments"][0], self.stimuli[0]["segments"][1] + 1)
            # The rest of the segment is filled but for 2 kB, so this commit begins in one and ends in the next. Then
            # one whose commit record itself does. Another writer, such as autovacuum, can take the rest of the segment first.
            for commit, begins in ((self.commit_after_filling, "before"), (self.commit_across_a_boundary, "start")):
                for _ in range(5):
                    commit()
                    crossing = self.stimuli[-1]
                    first, last = segments_of(crossing[begins], crossing["end"], self.segment_bytes)
                    if first < last:
                        break
                self.assertEqual(first + 1, last, f"no commit crossed a boundary: {crossing['name']}")
            self.close_segment()
            self.repository.tick(self.inst)
            skipped[0] = SITE_LOSS + 1.0                        # what is not durable by now is late
            self.commit("later")
            self.close_segment()
            self.repository.tick(self.inst)
        self.assertEqual({outcome for outcome, _ in self.outcomes()[:-1]}, {"delivered"})
        # The recognition of the timed cases sees that these four switches were not the timer's.
        self.assertEqual(self.other_switches(), 4)

    def commit_after_filling(self):
        self.fill_segment(2048)
        self.commit("across a boundary")

    HOLD = 1167                                                 # the advisory lock that a commit waits for

    def commit_across_a_boundary(self):
        """One capture whose commit record itself begins in one segment and ends in the next. A deferred trigger
        holds the capture after its last write, and the segment is then filled but for 16 bytes, less than any record."""
        product = self.primary.conninfo(self.dbname)
        self.sql("CREATE OR REPLACE FUNCTION public.fixture_hold() RETURNS trigger LANGUAGE plpgsql AS"
                 f" 'BEGIN PERFORM pg_advisory_xact_lock_shared({self.HOLD}); RETURN NULL; END'", dsn=product)
        self.sql("CREATE CONSTRAINT TRIGGER fixture_hold AFTER INSERT ON canonical.event DEFERRABLE INITIALLY DEFERRED"
                 " FOR EACH ROW EXECUTE FUNCTION public.fixture_hold()", dsn=product)
        try:
            with ThreadPoolExecutor(1) as pool, psycopg.connect(product, autocommit=True) as holder:
                holder.execute("SELECT pg_advisory_lock(%s)", (self.HOLD,))
                capture = pool.submit(self.commit, "its record across a boundary")
                try:
                    deadline = time.monotonic() + 60
                    while not self.primary_sql("SELECT 1 FROM pg_locks WHERE locktype = 'advisory' AND NOT granted"
                                               " AND objid = %s", (self.HOLD,)):
                        self.assertLess(time.monotonic(), deadline, "the capture never reached its commit")
                        time.sleep(0.02)
                    self.fill_segment(2048)
                    self.fill_exactly(16)
                finally:
                    holder.execute("SELECT pg_advisory_unlock(%s)", (self.HOLD,))
                capture.result(60)
        finally:
            self.sql("DROP TRIGGER fixture_hold ON canonical.event", dsn=product)

    def fill_exactly(self, left):
        """Records begin at multiples of 8 bytes, so the size of one message gives the size of the next."""
        message = "SELECT pg_logical_emit_message(false, 'fixture', repeat('x', %s))"
        before = self.position()
        self.primary_sql(message, (304,))
        after = self.position()
        room = self.segment_bytes - after % self.segment_bytes - left
        self.primary_sql(message, (max(304 + room - (after - before), 0),))

    def fill_segment(self, left):
        room = self.segment_bytes - self.position() % self.segment_bytes - left
        self.primary_sql("SELECT pg_logical_emit_message(false, 'fixture', repeat('x', %s))", (room - room // 100,))
        room = self.segment_bytes - self.position() % self.segment_bytes - left
        self.primary_sql("SELECT pg_logical_emit_message(false, 'fixture', repeat('x', %s))", (max(room, 0),))

    def close_segment(self):
        """Switch, and wait until the archive command has acknowledged the segment."""
        (name,), = self.primary_sql("SELECT pg_walfile_name(pg_current_wal_insert_lsn())")
        self.primary_sql("SELECT pg_logical_emit_message(false, 'fixture', '')")
        self.primary_sql("SELECT pg_switch_wal()")
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            (archived,), = self.primary_sql("SELECT last_archived_wal FROM pg_stat_archiver")
            if (archived or "") >= name:
                return
            time.sleep(0.1)
        self.fail(f"the archive command never acknowledged {name}")


@unittest.skipUnless(UNIX, "replica backup test requires the log-copy Unix socket; PostgreSQL may use TCP or Unix")
class ReplicaDailyBases(ReplicaDeletionFixture):
    archive_wal = True

    def test_V16_one_base_a_day_with_its_snapshots_and_expiry_at_seven_days(self):
        """V-16 over 8 simulated days: several passes of the worker a day, with the repository's clock. Each day
        has a new capture before its base, so that a snapshot of another day does not fit."""
        from datetime import timedelta

        week = timedelta(days=7)
        self.enable()
        start = replica_backup.now().replace(hour=0, minute=30, second=0, microsecond=0)
        at = start
        repository = self.physical_repository(clock=lambda: at)
        taken, bases, captured = {}, {}, []

        def live():
            return self.sql("SELECT backup_id, kind, location, lower(covered_positions), upper(covered_positions) - 1, state"
                            " FROM canonical.backup_inventory WHERE target = 'secondary' AND exit_basis IS NULL")

        def files():
            return {str(path.relative_to(repository.root)) for path in repository.root.rglob("*") if path.is_file()}

        def listed_files(rows):
            """The files of these copies; a base has its descriptor beside it."""
            return {place for _, _, location, *_ in rows
                    for place in (location, location.replace("base.age", "cut.age"))}

        def worker_pass():
            self.finish_physical_cut(repository)
            rows = live()
            for identity, kind, location, low, cut, _ in rows:
                if taken.setdefault(identity, at) == at and kind == "base":
                    bases.setdefault(at.date(), []).append(location)
                    bundle = location.split("/")[0]
                    # Payloads and keys are of the base's own position.
                    self.assertEqual({row[1:] for row in rows if row[2].split("/")[0] == bundle},
                                     {("base", f"{bundle}/base.age", 0, cut, "current"),
                                      ("payload_snapshot", f"{bundle}/payloads.age", cut, cut, "current"),
                                      ("key_inventory_snapshot", f"{bundle}/keys.age", cut, cut, "current")})
                    self.assert_contents(repository.root, bundle, cut, captured)
            # Nothing is older than seven days, in the inventory and on the secondary.
            self.assertEqual([location for identity, _, location, *_ in rows if taken[identity] <= at - week], [])
            self.assertEqual(files(), listed_files(rows))

        for day in range(8):
            times = [timedelta(0), timedelta(hours=11), timedelta(hours=23)]
            if day == 7:
                times.insert(0, timedelta(seconds=-1))      # just before the first copies are seven days old
            for passed in times:
                at = start + timedelta(days=day) + passed
                if passed == timedelta(0):
                    captured.append(self.capture()["result"]["result"]["revision_id"])
                worker_pass()
                if at == start:
                    first = live()
                    self.assertGreater(len(first), 3)
                elif at == start + week - timedelta(seconds=1):
                    self.assertLessEqual(set(first), set(live()))
                    self.assertLessEqual(listed_files(first), files())
                elif at == start + week:
                    # Each copy of the first day is out of the inventory's live part, and none of its files is left.
                    self.assertEqual(sorted(self.sql("SELECT backup_id, state, exit_basis FROM canonical.backup_inventory"
                                                     " WHERE backup_id = ANY(%s)", ([row[0] for row in first],))),
                                     sorted((row[0], "removed", "verified_removal") for row in first))
                    self.assertEqual(listed_files(first) & files(), set())
            self.assertEqual(len(bases.get(at.date(), [])), 1, f"bases of simulated day {day}")
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.backup_inventory WHERE kind = 'base'"), [(8,)])

    def assert_contents(self, root, bundle, cut, captured):
        """The descriptor and both snapshots, opened, are those of this cut."""
        identity = x25519.Identity.from_str(self.kms.get_secret(replica_backup.SECRET).decode("ascii"))
        descriptor, held, payloads = (pyrage.decrypt((root / bundle / name).read_bytes(), [identity])
                                      for name in ("cut.age", "keys.age", "payloads.age"))
        descriptor = json.loads(descriptor)
        self.assertEqual((descriptor["id"], descriptor["cut"]), (bundle, cut))
        for name in descriptor["wal"]:
            self.assertTrue((root / (name + ".age")).is_file())
        # Nothing was deleted, so the cut holds every key version and every capture up to its position.
        self.assertEqual({(row["key_id"], row["key_version"], row["wrapped_key"]) for row in json.loads(held)["inventory"]},
                         set(self.sql("SELECT key_id, key_version, to_jsonb(wrapped_key) #>> '{}' FROM canonical.key_inventory"
                                      " WHERE commit_position <= %s", (cut,))))
        units = dict(self.sql("SELECT revision_id, e.payload_ref FROM canonical.event e JOIN canonical.record r"
                              " USING (revision_id) WHERE e.payload_ref IS NOT NULL AND r.commit_position <= %s", (cut,)))
        self.assertLessEqual(set(captured), set(units))
        with tarfile.open(fileobj=io.BytesIO(payloads)) as members:
            self.assertEqual({name: members.extractfile(name).read() for name in members.getnames()},
                             {unit: self.mirror.get(unit, ref.split(":")[1]) for unit, ref in units.items()})


@unittest.skipUnless(UNIX, "replica backup test requires the log-copy Unix socket; PostgreSQL may use TCP or Unix")
class ReplicaBackups(ReplicaDeletionFixture):
    archive_wal = True

    # This fixture owns its database. Do not inherit the multi-method mirror cases.
    def test_V16_T84_matched_physical_cut_and_rotation(self):
        from datetime import timedelta
        from io import BytesIO
        import tarfile
        from pyrage import x25519
        import pyrage

        self.assertEqual(self.sql("SELECT tenant_id FROM upms_meta.tenant"), [(self.tenant,)])
        self.enable()
        revision = self.capture()["result"]["result"]["revision_id"]
        start = replica_backup.now()
        at = start
        repository = self.physical_repository(clock=lambda: at)

        def finish_cut():
            self.finish_physical_cut(repository)

        finish_cut()
        rows = self.sql("SELECT kind, location, lower(covered_positions), upper(covered_positions)"
                        " FROM canonical.backup_inventory WHERE kind <> 'wal_segment' AND state = 'current'")
        self.assertEqual({r[0] for r in rows}, set(replica_backup.KINDS))
        cut, = {r[3] - 1 for r in rows}
        self.assertEqual({kind: low for kind, _, low, _ in rows},
                         {"base": 0, "payload_snapshot": cut, "key_inventory_snapshot": cut})
        self.assertEqual(len({Path(r[1]).parent for r in rows}), 1)
        listed = self.call("backup_inventory")["result"]["replica_copies"]
        self.assertEqual({item["kind"] for item in listed}, set(replica_backup.KINDS) | {"wal_segment"})
        physical_key = x25519.Identity.from_str(self.second_kms.get_secret(replica_backup.SECRET).decode("ascii"))
        keys_row = next(row for row in rows if row[0] == "key_inventory_snapshot")
        decoded = json.loads(pyrage.decrypt((repository.root / keys_row[1]).read_bytes(), [physical_key]))
        self.assertTrue(any(row["subject_ref"] == revision for row in decoded["inventory"]))
        payload_row = next(row for row in rows if row[0] == "payload_snapshot")
        sealed = pyrage.decrypt((repository.root / payload_row[1]).read_bytes(), [physical_key])
        ref = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id = %s", (revision,))[0][0]
        _, digest, _ = ref.split(":")
        with tarfile.open(fileobj=BytesIO(sealed)) as payloads:
            self.assertEqual(payloads.extractfile(revision).read(), self.mirror.get(revision, digest))
        self.assertEqual(self.sql("SHOW archive_timeout"), [("1min",)])
        preview = self.deletion_preview(revision)
        self.assertEqual(preview["notice"], "records you cannot see may depend on this")
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.deletion"), [(0,)])
        finish = deletion.finish
        observed = []

        def inspect_requested(ops, identity, **kw):
            observed.extend(state for state, in self.sql(
                "SELECT state FROM canonical.deletion WHERE deletion_id = %s", (identity,)))
            return finish(ops, identity, **kw)

        with patch.object(deletion, "finish", side_effect=inspect_requested):
            identity = self.confirm_preview(preview)
        self.assertEqual(observed, ["requested"])
        self.assertEqual(self.status(identity)["state"], "serving_blocked")
        self.inst.purge.tick()
        self.assertEqual(self.status(identity)["state"], "purging")
        self.purge_to(identity, "purged_live")
        copies = self.status(identity)["backups"]
        self.assertTrue(copies)
        self.assertTrue(all(c["rotation_due"] is not None for c in copies))
        at = start + timedelta(days=7)
        repository._rotate(self.inst, at)
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.backup_inventory WHERE exit_basis IS NULL"), [(0,)])
        self.purge_to(identity, "managed_complete")
        self.assertEqual(self.status(identity)["outside_notice"], deletion.OUTSIDE)
        question = self.send("deletion_outside_question", deletion_id=identity)
        item, = self.send("deletion_outside_answer", answer="yes",
                          confirmation_token=question["confirmation_token"])["items"]
        self.assertEqual(item["status"], "attested", item)
        self.assertEqual(self.status(identity)["state"], "complete")
        self.assertIsNone(self.status(identity)["outside_notice"])
        self.assertEqual(self.sql("SELECT DISTINCT state FROM canonical.key_inventory WHERE subject_ref = %s"
                                  " AND key_kind = 'unit_data'", (revision,)), [("destroyed",)])
        for day in range(8):
            at = start + timedelta(days=8 + day)
            finish_cut()
            if day == 0:
                finish_cut()  # within the same UTC day, do not take another base
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.backup_inventory WHERE kind = 'base'"), [(9,)])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.backup_inventory WHERE exit_basis IS NULL"
                                  " AND rotation_due <= %s", (at,)), [(0,)])
        self.assertTrue(all(kinds == 3 for kinds, in self.sql(
            "SELECT count(DISTINCT kind) FROM canonical.backup_inventory WHERE kind <> 'wal_segment'"
            " GROUP BY split_part(location, '/', 1), upper(covered_positions)")))


@unittest.skipUnless(UNIX, "WAL custody needs the log-copy Unix socket; PostgreSQL may use TCP or Unix")
class ReplicaSpoolCustody(ReplicaDeletionFixture):
    archive_wal = True

    def test_T84_unshipped_wal_holds_deletion_and_wrapped_key_while_disabled(self):
        repository = self.physical_repository()
        repository.root.mkdir()  # Isolate the spool hold with a readable, empty secondary.
        self.assertFalse(self.inst.replica.active)
        revision = self.capture()["result"]["result"]["revision_id"]
        (segment,), = self.sql("SELECT pg_walfile_name(pg_current_wal_insert_lsn())")
        self.sql("SELECT pg_switch_wal()")
        replica_backup.spool(Path(self.primary.data) / "pg_wal" / segment, segment, repository.spool)
        repository.tick(self.inst)
        (entry,) = self.call("backup_inventory")["result"]["replica_copies"]
        self.assertEqual((entry["kind"], entry["target"], entry["state"], entry["covered_positions"][0]),
                         ("wal_segment", "primary_spool", "staged", 0))
        self.assertTrue((repository.spool / segment).is_file())
        self.assertEqual(list(repository.root.iterdir()), [])
        identity = self.delete(revision)
        self.purge_to(identity, "purged_live")
        self.inst.purge.tick()
        status = self.status(identity)
        self.assertEqual(status["state"], "purged_live")
        self.assertTrue(any(c["copy"] == entry["backup_id"] and c["may_exist"] for c in status["backups"]))
        state, copies = self.key_copies(revision)
        self.assertEqual(state, "destroy_pending")
        self.assertTrue(any(c.get("backup_id") == entry["backup_id"] for c in copies))


@unittest.skipUnless(UNIX, "physical custody needs the log-copy Unix socket; PostgreSQL may use TCP or Unix")
class ReplicaHistoricalBase(ReplicaDeletionFixture):
    archive_wal = True

    def test_T84_post_purge_physical_base_still_lists_historical_custody(self):
        self.enable()
        revision = self.capture()["result"]["result"]["revision_id"]
        identity = self.delete(revision)
        self.purge_to(identity, "managed_complete")
        self.assertEqual(self.key_copies(revision)[0], "destroyed")
        repository = self.physical_repository()
        self.finish_physical_cut(repository)
        backup_status = self.call("backup_status")["result"]["physical_backup"]
        self.assertIsNotNone(backup_status["current_cut"])
        status = self.status(identity)
        self.assertTrue(all(c["kind"] != "base" for c in status["backups"]))
        self.assertTrue(all(c.get("copy_kind") != "base" for c in self.key_copies(revision)[1]))

        # After retention, a failed new build must expose the missing cut and failure on both surfaces.
        from datetime import timedelta

        expires = repository.clock() + timedelta(days=8)
        repository.clock = lambda: expires
        with patch.object(repository, "_build", side_effect=OSError("fixture backup failure")):
            with self.assertRaises(OSError):
                repository.tick(self.inst)
        for op in ("status", "backup_status"):
            physical = self.call(op)["result"]["physical_backup"]
            self.assertIsNone(physical["current_cut"])
            self.assertEqual(physical["last_failure"]["kind"], "OSError")
