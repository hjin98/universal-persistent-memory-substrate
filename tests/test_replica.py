"""Increment 15a branches under F-MODE replica, on an isolated physical standby."""
from __future__ import annotations

import hashlib
import io
import json
import os
import shutil
import tempfile
import threading
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import psycopg
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from upms import archive, archive_ops, backup, backup_worker, canonical, config, credentials, crypto, daemon, delivery, refsize
from upms import disable_marker, recovery_log as rl, replica, replica_log
from upms.ids import new_id
from upms.restore import LOG_KEY_SECRET

from .base import ReplicaDbCase
from .test_daemon import UNIX, make_config


class Service:
    def __init__(self, root):
        self.endpoint = os.path.relpath(os.path.join(root, "log.sock"))
        self.path = os.path.join(root, "log", "secondary.log")
        self.after_append = lambda: None
        self.server = None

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

            def sendall(self, data):
                replica_log._Request(ServerWire(data, self.incoming), None, service)
                self.incoming.seek(0)

        return ClientWire(b"", io.BytesIO())

    def append(self):
        return self.log.append({"kind": "commit", "decides": 100,
                                "time": "2026-11-23T02:00:00+00:00"})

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
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(prefix="urp")
        self.addCleanup(scratch.cleanup)
        self.root = scratch.name
        self.service = Service(self.root)
        self.addCleanup(self.service.stop)
        self.service.start()
        self.tenant = "tenant-" + new_id()[:12]
        self.cfg = make_config(self.root, self.tenant)
        os.makedirs(os.path.dirname(self.cfg.key_store), mode=0o700)
        self.kms = crypto.LocalKeyStore(self.cfg.key_store)
        self.kms.put_secret(LOG_KEY_SECRET, os.urandom(32))
        secondary_path = os.path.join(self.secondary.root, self.tenant + ".keys")
        self.second_kms = crypto.LocalKeyStore(secondary_path)
        self.addCleanup(Path(secondary_path).unlink, missing_ok=True)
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
                            replica_log.LogClient(self.service.endpoint), self.second_kms)
        failures = delivery.Failpoints({point: "fail"} if point is not None else {})
        self.inst = daemon.Instance(self.cfg, core_conninfo=self.core_dsn, kms=self.kms,
                                    sizer=refsize.StandInTokens(), replica=core, failpoints=failures)
        if provision:
            self.inst.committer.acquire()
            self.ids = credentials.provision(self.inst.committer, self.kms, self.inst.places, quota_bytes=1 << 30)
            config.apply(self.inst.committer, self.cfg, owner=self.ids["owner"],
                         transmitter=self.ids["services"]["cli"], request_id=new_id())
            self.inst.committer.close()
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
        request = new_id()
        update = self.backup_args(True)
        self.halt_standby()
        self.assertEqual(self.capture(request)["error"], "replica_unavailable")
        self.assertEqual(self.recall(mcp, existing), {"id": 1, "error": "release_unavailable"})
        self.assertEqual(self.call("backup_config_set", **update)["error"], "replica_unavailable")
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
                raise OSError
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
                        with self.assertRaises(OSError):
                            self.call("backup_config_set", **update)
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
        self.assertEqual(response["error"], "replica_unavailable")
        with psycopg.connect(self.core_dsn, autocommit=True) as primary:
            self.assertEqual(backup.current_config(primary, self.tenant)["revision_no"], 2)
        self.assertEqual(self.call("backup_config_set", **update)["error"], "replica_unavailable")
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
        self.resume_standby()
        self.service.start()
        self.inst.retry_replica()
        ready = self.call("status")["result"]["protection"]
        self.assertEqual(ready["replica_core"], "core_synchronized")
        self.assertFalse(ready["replica_synchronized"])
        self.assertEqual(ready["mode"], "replica")
        self.assertIn("no_verified_off_machine_copy", ready["warnings"])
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
        self.inst.retry_replica()
        self.assertIn("result", self.capture())
        self.service.start()
        with self.assertRaises(rl.PositionConflict):
            self.set_replica(True)
        self.assertTrue(self.inst.replica.log_conflicted)
        self.assertEqual(self.capture()["error"], "recovery_log_unavailable")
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
        self.assertIn("result", self.capture())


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
            writer = SimpleNamespace(instance="fixture-1", transfer=None, rclone="unused",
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
        self.assertEqual(pending["mode"], healthy["mode"])
        self.assertEqual(pending["mode"], "replica")
        self.assertFalse(pending["replica_synchronized"])
        self.assertEqual(pending["would_lose"]["row"], "none")
        self.assertEqual(pending["warnings"], ["no_verified_off_machine_copy"])
        self.assertTrue(healthy["replica_synchronized"])
        self.assertEqual(healthy["would_lose"]["row"], "replica")
        self.assertEqual(healthy["warnings"], [])


class ReplicaKmsLogic(unittest.TestCase):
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
