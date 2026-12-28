"""Socket-bound 16c-8f checks through production process entry points."""
from __future__ import annotations

import getpass
import unittest
from datetime import timedelta

from upms import bootstrap, crypto, daemon, recovery_log, restore
from upms.ids import new_id

from . import test_increment16c5_db, test_increment16c8b_db, test_restore, test_restore_assembly
from .dbclock import install
from .test_restore_assembly import released
from .test_session_capture import NONE


@unittest.skipUnless(test_restore_assembly.UNIX and test_restore_assembly.PG_BIN,
                     "requires temporary PostgreSQL and daemon Unix sockets")
class RecoveryProcesses(test_restore_assembly.ProcessFixture, unittest.TestCase):
    setUp = test_restore_assembly.ArchiveRestoreCommands.setUp
    capture = test_restore_assembly.ArchiveRestoreCommands.capture
    _launch_restore_fixture = test_increment16c8b_db.ArchiveCases._launch_restore_fixture
    _start_manual_archive_fixture = test_increment16c8b_db.ArchiveCases._start_manual_archive_fixture

    def _log(self):
        cfg = self.product_cfg
        key = crypto.LocalKeyStore(cfg.key_store, create=False).get_secret(restore.LOG_KEY_SECRET)
        return recovery_log.RecoveryLog(key, recovery_log.FileLogCopy.open_local(cfg.local_log), None)

    def _scheduled(self, count=1):
        with self.client("mcp") as client:
            session = client.call("session_open", request_id=new_id(),
                                  integration={"name": "fixture", "build": "1"})["result"]["session_id"]
            revisions = []
            for _ in range(count):
                captured = released(client, client.call("save_note", request_id=new_id(), text="Synthetic restart fixture.",
                                                        declarations=NONE))
                self.assertNotIn("error", captured)
                revisions.append(captured["revision_id"])
            (scope, logical), = self.sql_target("SELECT home_scope, logical_id FROM canonical.record WHERE revision_id=%s",
                                                (revisions[0],))
            selection = {"scope": scope, "logical_id": logical} if count == 1 else {"scope": scope}
            fields = {"request_id": new_id(), "targets": selection}
            for _ in range(32):
                page = released(client, client.call("delete_preview", **fields))
                if "confirmation_token" in page:
                    break
                fields["continuation_token"] = page["continuation_token"]
            else:
                self.fail("deletion preview did not complete")
            token = page["confirmation_token"]
            request = client.call("delete_confirm", request_id=new_id(), confirmation_token=token)
            receipt = released(client, request)
            self.assertEqual(receipt["status"], "scheduled")
        return session, revisions, scope, receipt["deletion_id"]

    def _reach_execute_at_with_daemon_stopped(self, identity):
        self.stop()
        daemon.pg_start(self.product_cfg)
        (state, execute_at, due), = self.sql_target("SELECT state, execute_at, execute_at <= clock_timestamp()"
                                                    " FROM canonical.deletion WHERE deletion_id=%s", (identity,))
        self.assertEqual((state, due), ("scheduled", False))
        install(self.product_cfg.super_conninfo(getpass.getuser()), execute_at + timedelta(seconds=1))
        self.assertEqual(self.sql_target("SELECT execute_at, execute_at <= clock_timestamp() FROM canonical.deletion"
                                         " WHERE deletion_id=%s", (identity,)), [(execute_at, True)])

    def _pending_barrier(self, identity):
        self.proc = self._launch_restore_fixture("log.after_local_append", manual_archive=True)
        self.await_line(self.proc, (b"name=log.after_local_append",))
        chain = self._log()
        entry = chain.entry(chain.head)
        self.assertEqual(entry.body["kind"], "deletion_barrier")
        self.assertTrue(entry.body["replayable_state"]["deletion_id"] == identity)
        self.assertFalse(entry.position in chain.resolved())
        self.proc.kill()
        self.proc.wait(30)
        self.proc.stdin.close()
        self.stop()
        daemon.pg_start(self.product_cfg)
        return entry.position

    def test_Q4_1_c_startup_voids_a_pending_barrier_after_its_session_grant_is_withdrawn(self):
        session, (revision,), scope, identity = self._scheduled()
        self._reach_execute_at_with_daemon_stopped(identity)
        position = self._pending_barrier(identity)
        self._revise_grant(session, scope, write_own=False)
        self._start_manual_archive_fixture()
        (outcome,), = self.sql_target("SELECT outcome FROM canonical.idempotency WHERE log_position=%s", (position,))
        self.assertEqual(outcome, "void")
        decision = self._log().resolved()[position].body
        self.assertEqual((decision["kind"], decision["receipt"]["error"]), ("void", "preview_changed"))
        self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.tombstone WHERE logical_or_revision_id=%s",
                                         (revision,)), [(0,)])
        with self.client() as client:
            expanded = client.call("expand", revision=revision, detail="full")
            self.assertTrue("Synthetic restart fixture." in expanded.get("content", ""))
            released(client, expanded)

    def test_Q4_1_c_startup_commits_a_still_authorized_pending_barrier_once(self):
        session, (revision,), scope, identity = self._scheduled()
        self._reach_execute_at_with_daemon_stopped(identity)
        position = self._pending_barrier(identity)
        self._revise_grant(session, scope, write_own=True)              # the twin: a later grant, the same right
        for _ in range(2):
            self._start_manual_archive_fixture()
            self.assertEqual(self.sql_target("SELECT outcome FROM canonical.idempotency WHERE log_position=%s",
                                             (position,)), [("committed",)])
            self.assertEqual(self._log().resolved()[position].body["kind"], "commit")
            self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.tombstone WHERE logical_or_revision_id=%s",
                                             (revision,)), [(1,)])
            self.stop()

    def _revise_grant(self, session, scope, **rights):
        cfg = self.product_cfg
        test_increment16c5_db.revise_grant_while_stopped(cfg.core_conninfo(), cfg, session, scope, **rights)
        self.assertEqual(self.sql_target(
            "SELECT g.revision_no, g.commit_position > s.commit_position, g.commit_position = t.last_position"
            " FROM canonical.session_grant g JOIN canonical.session s USING (tenant_id, session_id)"
            " JOIN upms_meta.tenant t USING (tenant_id) WHERE session_id=%s", (session,)), [(1, True, True)])

    def _launch_multipart_daemon(self, point):
        import subprocess
        import sys

        # Use small parts in this fixture to reach several durable boundaries
        # with real stored units. The ordinary frame codec and readers are unchanged.
        child = """
import sys
from upms import daemon, delivery, recovery_log

delivery.Failpoints.NAMES += ('recovery_log.after_operation_part',)
recovery_log.INLINE_OPERATION_BYTES = 512
recovery_log.PART_BYTES = 256
daemon.Daemon._maintenance = lambda self, observe=False: None
raise SystemExit(daemon.main(sys.argv[1:]))
"""
        self.proc = subprocess.Popen([sys.executable, "-c", child, "--config", str(self.path)],
                                     stderr=subprocess.PIPE, env={**self.child_env(),
                                     "UPMS_TEST_FAILPOINTS": point + "=hold"}, bufsize=0, start_new_session=True)
        self.await_line(self.proc, (b"upmsd: serving",))
        self.await_line(self.proc, (f"name={point}".encode(),))

    def _kill_held_daemon(self):
        self.proc.kill()
        self.proc.wait(30)
        self.stop()
        daemon.pg_start(self.product_cfg)

    def test_Q4_1_multipart_daemon_restart_ignores_orphan_and_decides_one_whole_barrier(self):
        _, revisions, _, identity = self._scheduled(count=6)
        self._reach_execute_at_with_daemon_stopped(identity)
        self._launch_multipart_daemon("recovery_log.after_operation_part")
        chain = self._log()
        orphan = chain.entry(chain.head)
        self.assertEqual(orphan.body["kind"], recovery_log.PART_KIND)
        tally = "SELECT count(*), count(DISTINCT commit_position) FROM canonical.tombstone WHERE request_id=%s"
        self.assertEqual(self.sql_target(tally, (identity,)), [(0, 0)])
        with self.client() as client:
            applied = client.call("config_apply", request_id=new_id(), digest=self.product_cfg.digest)
            self.assertEqual(applied["outcome"], "committed")
        self._kill_held_daemon()
        self._launch_multipart_daemon("commit.before_decision")
        chain = self._log()
        entry = chain.entry(chain.head)
        self.assertEqual(entry.body["kind"], "deletion_barrier")
        manifest = entry.body["state_parts"]
        self.assertGreater(manifest["count"], 1)
        self.assertNotIn(orphan.position, manifest["positions"])
        self.assertTrue(set(entry.body["replayable_state"]["targets"]) == set(revisions))
        self.assertEqual(self.sql_target(tally, (identity,)), [(len(revisions), 1)])
        self.assertFalse(entry.position in chain.resolved())
        self._kill_held_daemon()
        self._start_manual_archive_fixture()
        self.assertEqual(self._log().resolved()[entry.position].body["kind"], "commit")
        self.assertEqual(self.sql_target(tally, (identity,)), [(len(revisions), 1)])


@unittest.skipUnless(test_restore_assembly.UNIX and test_restore_assembly.PG_BIN,
                     "requires the real worker and daemon Unix socket")
class WorkerCustodyProcesses(test_restore_assembly.ProcessFixture, unittest.TestCase):
    capture = test_restore_assembly.ArchiveRestoreCommands.capture
    preview = test_restore_assembly.ArchiveRestoreCommands.preview

    def setUp(self):
        if self._testMethodName == "test_ENC_1_i_live_worker_publication_cannot_cross_the_authorization_barrier":
            EmbeddingRestoreProcesses.setUp(self)
        else:
            test_restore_assembly.ArchiveRestoreCommands.setUp(self)

    def _start_with_key_clock(self, state):
        import subprocess
        import sys

        child = """
import sys
from pathlib import Path
from time import monotonic
from upms import crypto, daemon

state = Path(sys.argv[2])
cache = crypto.KeyCache
unwrap = crypto.LocalKeyStore.unwrap

def clock():
    return monotonic() + int(state.read_text().split()[0])

class InjectedCache(cache):
    def __init__(self):
        super().__init__(clock=clock)

def guarded(self, *args):
    if state.read_text().split()[1] == 'deny':
        raise crypto.KmsUnavailable()
    return unwrap(self, *args)

crypto.KeyCache = InjectedCache
crypto.LocalKeyStore.unwrap = guarded
daemon.Daemon._maintenance = lambda self, observe=False: None
raise SystemExit(daemon.main(['--config', sys.argv[1]]))
"""
        self.proc = subprocess.Popen([sys.executable, "-c", child, str(self.path), str(state)],
                                     stderr=subprocess.PIPE, env=self.child_env(), bufsize=0, start_new_session=True)
        self.await_line(self.proc, (b"upmsd: serving",))

    def _probe_worker(self, mode, *, held=False, tier="E1"):
        import subprocess
        import sys

        # The probe is imported only into this child. All jobs, leases, body
        # staging and publication use upms-worker and its real daemon client.
        child = """
import json
import sys
from pathlib import Path
from time import monotonic

import psycopg
from upms import config, lexical, worker
from upms.errors import UpmsError
from tests.key_cache_build import observe_worker

cfg = config.load(sys.argv[1])
mode = sys.argv[2]
base = worker.Worker
watch = worker._LeaseWatchdog.__enter__
payload = lexical.payload
shift = 0
active = None
state = Path(sys.argv[3])
tier = sys.argv[4]

def clock():
    return monotonic() + shift + (int(state.read_text().split()[0]) if state.exists() else 0)

def enter(self):
    global active
    active = watch(self)
    return active

class ProbeWorker(base):
    def run_scheduled(self, **job):
        if mode != 'barrier' or job.get('tier', 'E1') == tier:
            return super().run_scheduled(**job)
        return None

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs, clock=clock)
        if mode == 'barrier':
            call = self.client.call
            def observed(operation, **fields):
                if operation != 'index_publish':
                    return call(operation, **fields)
                print('fixture worker publication held', file=sys.stderr, flush=True)
                sys.stdin.buffer.read(1)
                try:
                    self._lease()
                except UpmsError as error:
                    print('fixture worker key refused at barrier' if error.fields.get('reason') == 'e1_barrier'
                          else 'fixture worker key refused for another reason', file=sys.stderr, flush=True)
                else:
                    print('fixture worker key admitted across barrier', file=sys.stderr, flush=True)
                try:
                    call(operation, **fields)
                except UpmsError as error:
                    raise SystemExit(86 if error.fields.get('reason') == 'e1_barrier' else 87)
                raise SystemExit(0)
            self.client.call = observed

    def _stage(self, conn, segment):
        if mode == 'barrier':
            warmed = self._lease()
            warmed.use(clock)
            print('fixture worker used first lease', file=sys.stderr, flush=True)
            sys.stdin.buffer.read(1)
            warmed.use(clock)
            print('fixture worker reused valid lease', file=sys.stderr, flush=True)
            sys.stdin.buffer.read(1)
            old_deadline = warmed.deadline
            del warmed
            try:
                self._lease()
            except UpmsError as error:
                print('fixture worker refresh denied' if error.fields.get('reason') == 'kms'
                      else 'fixture worker refresh refused for another reason', file=sys.stderr, flush=True)
            else:
                print('fixture worker refresh admitted through outage', file=sys.stderr, flush=True)
            sys.stdin.buffer.read(1)
            with_key = self._lease()
            if with_key.deadline > old_deadline:        # the batch is one attempt (Amendment 15)
                raise SystemExit(89)
            with_key.use(clock)
            del with_key
            print('fixture worker used second lease', file=sys.stderr, flush=True)
        original_lease = self._lease
        def identify(unit, prior):
            kind, subject, version = ('scope_index', segment.scope, segment.key_version)
            if segment.tier == 'A' and unit is None:
                kind, subject, version = ('segment', prior or segment.identity, 1)
            elif unit is not None:
                kind, subject, version = ('unit_data', unit, 1)
            with psycopg.connect(cfg.core_conninfo(), autocommit=True) as core:
                (identity,), = core.execute('SELECT key_id FROM canonical.key_inventory'
                                            ' WHERE key_kind=%s AND subject_ref=%s AND key_version=%s',
                                            (kind, subject, version)).fetchall()
            return kind, identity, version
        snapshot = observe_worker(self, identify)
        def read(*args, **kwargs):
            global shift
            if mode == 'expire':
                shift = 61
                with active._condition:
                    active._condition.notify()
                active._thread.join(5)
                raise AssertionError('expired worker remained alive')
            print(json.dumps({'during': snapshot(), 'now': clock()}), flush=True)
            return payload(*args, **kwargs)
        lexical.payload = read
        try:
            result = super()._stage(conn, segment)
            print(json.dumps({'after': snapshot()}), flush=True)
            return result
        finally:
            lexical.payload = payload
            self._lease = original_lease

worker.Worker = ProbeWorker
worker._LeaseWatchdog.__enter__ = enter
raise SystemExit(worker.main(['--config', sys.argv[1], '--once']))
"""
        command = [sys.executable, "-c", child, str(self.path), mode, str(self.root / "worker-key-clock"), tier]
        if held:
            return subprocess.Popen(command, env=self.child_env(), stdin=subprocess.PIPE,
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=0)
        return subprocess.run(command, env=self.child_env(), capture_output=True, timeout=45)

    def test_ENC_1_i_live_worker_publication_cannot_cross_the_authorization_barrier(self):
        import json

        state = self.root / "worker-key-clock"

        def adjust(value):
            pending = state.with_suffix(".next")
            pending.write_text(value)
            pending.replace(state)

        adjust("0 allow")
        self.stop()
        self._start_with_key_clock(state)
        with self.client() as client:
            self.capture(client)
        (scope,), = self.sql_target("SELECT scope_id FROM canonical.scope")
        for index, tier in enumerate(("E1", "E2", "A")):
            with self.subTest(tier=tier):
                start = index * 61
                adjust(f"{start} allow")            # past the 60 s of the tier before
                child = self._probe_worker("barrier", held=True, tier=tier)
                with child:
                    try:
                        self.await_line(child, (b"fixture worker used first lease",))
                        adjust(f"{start + 30} allow")
                        child.stdin.write(b"r")
                        self.await_line(child, (b"fixture worker reused valid lease",))
                        adjust(f"{start + 31} deny")
                        child.stdin.write(b"r")
                        line = self.await_line(child, (b"fixture worker refresh",))
                        self.assertEqual(line.strip(), b"fixture worker refresh denied", "KMS denial was not reported on refresh")
                        adjust(f"{start + 31} allow")
                        child.stdin.write(b"r")
                        self.await_line(child, (b"fixture worker used second lease",))
                        self.await_line(child, (b"fixture worker publication held",))
                        with self.client() as client:
                            changed = client.call("set_permissions", request_id=new_id(), scope_id=scope,
                                                  expected_revision=index + 1,
                                                  entries=[{"who": "owner", "rights": "rwcm"},
                                                           {"who": "other", "rights": ("r---" if index % 2 == 0 else "----")}])
                            self.assertEqual(changed["outcome"], "committed")
                        child.stdin.write(b"r")
                        output, diagnostics = child.communicate(timeout=20)
                        self.assertEqual(child.returncode, 86, "the staged worker was not refused at the new barrier epoch")
                        self.assertTrue(b"fixture worker key refused at barrier" in diagnostics,
                                        "the worker could still unwrap under its old barrier epoch")
                        after = [row["after"] for row in map(json.loads, output.splitlines()) if "after" in row]
                        self.assertTrue(after and all(not cache for cache in after), "a worker lease survived its stage")
                        self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.segment WHERE state='published'"),
                                         [(0,)])
                    finally:
                        if child.poll() is None:
                            child.kill()

    def test_S7_the_real_worker_that_cannot_let_go_is_ended_at_a_deletion(self):
        from time import monotonic
        from upms import worker

        self.stop()
        self._start_with_key_clock(self._key_clock("0 allow"))
        with self.client() as client:
            victim = self.capture(client)
            self.capture(client, "Synthetic text that stays.")   # else the deletion is a whole scope's, and waits 1 h
        child = self._probe_worker("barrier", held=True)
        with child:
            try:
                self.await_line(child, (b"fixture worker used first lease",))      # and holds it, blocked
                with self.client() as client:
                    token = self.preview(client, victim)
                    started = monotonic()
                    receipt = test_restore_assembly.released(client, client.call(
                        "delete_confirm", request_id=new_id(), confirmation_token=token))
                    self.assertLess(monotonic() - started, 2)
                self.assertEqual(receipt["status"], "serving_blocked")
                self.assertEqual(child.wait(5), worker.REVOKED_EXIT)
            finally:
                if child.poll() is None:
                    child.kill()
        self.assertEqual(self.sql_target("SELECT state FROM canonical.release_right"
                                         " WHERE starts_with(send_owner_connection, 'worker:')"), [("aborted",)])
        self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.segment WHERE state='published'"), [(0,)])

    def _key_clock(self, value):
        state = self.root / "worker-key-clock"
        state.write_text(value)
        return state

    def test_ENC_1_i_worker_exits_on_an_expired_live_lease_before_publishing(self):
        with self.client() as client:
            self.capture(client)
        probed = self._probe_worker("expire")
        self.assertEqual(probed.returncode, 124, "the real worker did not enforce the live key deadline")
        self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.segment WHERE state='published'"), [(0,)])

    def test_ENC_1_l_worker_introspection_holds_metadata_only_and_is_empty_after_stage(self):
        import json

        from .test_credentials import encodings

        with self.client() as client:
            self.capture(client)
        probed = self._probe_worker("observe")
        self.assertEqual(probed.returncode, 0, "the worker could not publish its inspected job")
        rows = [json.loads(line) for line in probed.stdout.splitlines()]
        active = [row for row in rows if "during" in row]
        self.assertTrue(active, "the worker never reached a check with its leases present")
        inventory = self.sql_target("SELECT key_kind,key_id,key_version,subject_ref,wrapped_key,scope_key_ref"
                                    " FROM canonical.key_inventory WHERE key_kind IN ('scope_index','unit_data')")
        self.assertEqual({item["kind"] for row in active for item in row["during"]}, {"scope_index", "unit_data"})
        kms = crypto.LocalKeyStore(self.product_cfg.key_store, create=False)
        for _, identity, version, subject, wrapped, wrapper in inventory:
            key = kms.unwrap(wrapper, bytes(wrapped), crypto.wrap_context(self.product_cfg.tenant, identity, version, subject))
            self.assertFalse(any(marker in probed.stdout for marker in encodings(key)), "worker introspection leaked a key")
        known = {(kind, identity, version) for kind, identity, version, *_ in inventory}
        for row in active:
            for item in row["during"]:
                self.assertEqual(set(item), {"kind", "key_id", "version", "unwrapped_at"})
                self.assertTrue((item["kind"], item["key_id"], item["version"]) in known)
                self.assertLess(row["now"] - item["unwrapped_at"], crypto.KEY_CACHE_SECONDS)
        ended = [row["after"] for row in rows if "after" in row]
        self.assertTrue(ended and all(not cache for cache in ended), "a worker lease survived its stage")


class ReplicaArchiveKeys(test_restore_assembly.ReplicaRecoveryCommands):
    archive_wal = True

    def test_ENC_1_g_replica_and_verified_archive_preserve_wrapped_inventory_keys(self):
        import os
        from pathlib import Path
        from types import SimpleNamespace

        from cryptography.hazmat.primitives.ciphers.aead import AESGCM

        from upms import archive, embedding, worker
        from upms.index_jobs import REBUILD

        from .test_index import LocalIndexer

        model = os.environ.get("UPMS_E5_DIR")
        if not model:
            self.skipTest("requires the pinned local embedding model")
        self.enable()
        (first_wal,), = self.sql("SELECT pg_walfile_name(pg_current_wal_insert_lsn())")
        scope = self.ids["scope"]
        changed = self.call("set_scope_config", request_id=new_id(), scope_id=scope, expected_revision=1,
                            eligible_processors=["upms.lang", embedding.PROCESSOR], quota_bytes=1 << 30,
                            default_session_grant=bootstrap.DEFAULT_SESSION_GRANT)
        self.assertEqual(changed.get("result", {}).get("outcome"), "committed")
        for _ in range(2):
            self.assertIn("result", self.capture())
        self.inst.index_jobs.model_directory = model
        from upms import credentials

        principal = credentials.read_credential(self.places().path("indexer"))
        wire = LocalIndexer(SimpleNamespace(d=self.server, secret={"indexer": principal}))
        try:
            build = worker.Worker(self.tenant, self.worker_dsn, self.inst.store, wire, model=embedding.LocalModel(model))
            for tier in ("E1", "E2", "A"):
                self.assertIsNotNone(build.build(scope, REBUILD, tier=tier), "a custody input tier did not publish")
            rotate = self.call("index_key_rotate", request_id=new_id(), scope=scope)
            self.assertEqual(rotate.get("result", {}).get("state"), "pending")
            for tier in ("E1", "E2"):
                self.assertIsNotNone(build.build(scope, REBUILD, tier=tier), "an index-key version did not publish")
        finally:
            wire.connection.closed()
        self.inst.projection.run()
        self.send("get_overview", conn=self.mcp_session(), level="L1", detail="excerpt")
        self.wait_standby()
        columns = ["key_kind", "key_id", "key_version", "subject_ref", "wrapped_key", "scope_key_ref"]
        query = ("SELECT " + ",".join(columns) + " FROM canonical.key_inventory WHERE octet_length(wrapped_key)>0"
                 " ORDER BY key_id,key_version")
        primary = self.sql(query)
        self.assertEqual({row[0] for row in primary}, {"unit_data", "scope_index", "scope_hub", "segment"})
        self.assertEqual({version for kind, _, version, *_ in primary if kind == "scope_index"}, {1, 2})
        self.assertTrue(primary == self.sql(query, dsn=self.secondary_dsn), "the standby inventory differs from the primary")

        source, kit_file = self.make_archive()
        kit = archive.Kit.parse(kit_file.read_text())
        contents = archive.validate(str(source), kit, str(Path(self.root) / "verified-copy"), pg_bin=self.cfg.pg_bin)
        # Configuring and publishing the archive also commits protected receipts.
        # Compare the dump to exactly the inventory at its signed cut.
        primary = self.sql(query.replace(" ORDER BY", " AND commit_position <= %s ORDER BY"),
                           (contents.manifest["cut"],))
        dump = archive._copy_column(self.cfg.pg_bin, contents.part("db/canonical.dump"), "key_inventory", columns)
        archived = {(kind, identity, int(version), subject, bytes.fromhex(wrapped.split("x", 1)[1]), wrapper)
                    for kind, identity, version, subject, wrapped, wrapper in dump if wrapped != "\\\\x"}
        self.assertTrue(archived == {(*row[:4], bytes(row[4]), row[5]) for row in primary},
                        "the logical archive lacks a wrapped key from its cut")
        exported = contents.keys()["scope_keys"]
        for _, identity, version, subject, wrapped, wrapper in archived:
            context = crypto.wrap_context(self.tenant, identity, version, subject)
            expected = self.kms.unwrap(wrapper, wrapped, context)
            self.assertTrue(self.second_kms.unwrap(wrapper, wrapped, context) == expected,
                            "the standby KMS cannot unwrap its copy")
            self.assertIn(wrapper, exported)
            archive_scope_key = bytes.fromhex(exported[wrapper])
            self.assertTrue(AESGCM(archive_scope_key).decrypt(wrapped[1:13], wrapped[13:], context) == expected,
                            "the archive scope key cannot unwrap its inventory copy")
        self._scan_physical_key_copies(first_wal)

    def _scan_physical_key_copies(self, first_wal):
        import gzip
        import io
        import json
        import tarfile
        from pathlib import Path

        import pyrage
        from pyrage import x25519
        from upms import replica_backup

        repository = self.physical_repository()
        (last_wal,), = self.sql("SELECT pg_walfile_name(pg_current_wal_insert_lsn())")
        self.sql("SELECT pg_switch_wal()")
        for path in (Path(self.primary.data) / "pg_wal").iterdir():
            if len(path.name) == 24 and first_wal <= path.name <= last_wal and path.is_file():
                replica_backup.spool(path, path.name, repository.spool)
        at_cut = {bytes(key) for key, in self.sql("SELECT wrapped_key FROM canonical.key_inventory"
                                                  " WHERE octet_length(wrapped_key)>0")}
        self.finish_physical_cut(repository)
        recipient = x25519.Identity.from_str(self.inst.kms.get_secret(replica_backup.SECRET).decode("ascii"))
        versions = {bytes(key) for key, in self.sql("SELECT wrapped_key FROM canonical.key_inventory"
                                                    " WHERE octet_length(wrapped_key)>0")}
        inventory = {location for location, in self.sql("SELECT location FROM canonical.backup_inventory"
                                                        " WHERE target='secondary' AND may_exist")}
        (base,) = repository.root.glob("*/base.age")
        self.assertTrue(base.relative_to(repository.root).as_posix() in inventory)
        key_copy = base.with_name("keys.age")
        self.assertTrue(key_copy.relative_to(repository.root).as_posix() in inventory)
        key_table = json.loads(pyrage.decrypt(key_copy.read_bytes(), [recipient]))["inventory"]
        wrappers = {bytes.fromhex(row["wrapped_key"].removeprefix("\\x")) for row in key_table}
        self.assertTrue(at_cut <= wrappers, "physical key sidecar omitted a wrapped version present before the cut")
        raw = pyrage.decrypt(base.read_bytes(), [recipient])
        with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as outer:
            base_hits = set()
            for item in outer:
                if item.name.endswith(".tar.gz"):
                    pages = gzip.decompress(outer.extractfile(item).read())
                    base_hits.update(key for key in versions if key in pages)
        self.assertTrue(at_cut <= base_hits, "physical base is missing a wrapped key that existed before its cut")
        wal_hits = set()
        for path in repository.root.glob("*.age"):
            records = pyrage.decrypt(path.read_bytes(), [recipient])
            hits = {key for key in versions if key in records}
            if hits:
                self.assertTrue(path.name in inventory, "a WAL copy containing wrapped keys was not inventoried")
                wal_hits.update(hits)
        self.assertTrue(wal_hits, "protected WAL contains none of the wrapped inventory keys")


@unittest.skipUnless(test_restore_assembly.UNIX and test_restore_assembly.PG_BIN,
                     "requires daemon and worker Unix sockets")
class EmbeddingRestoreProcesses(test_restore_assembly.ProcessFixture, unittest.TestCase):
    capture = test_restore_assembly.ArchiveRestoreCommands.capture
    backup = test_restore_assembly.ArchiveRestoreCommands.backup
    archive_command = test_restore_assembly.ArchiveRestoreCommands.archive_command

    def setUp(self):
        import os
        from functools import partial
        from unittest.mock import patch

        model = os.environ.get("UPMS_E5_DIR")
        if not model:
            self.skipTest("requires the pinned embedding model")
        with patch.object(test_restore_assembly, "init", partial(test_restore_assembly.init, embedding_model_dir=model)):
            test_restore_assembly.ArchiveRestoreCommands.setUp(self)

    def _index(self, revision):
        import subprocess
        import sys

        for _ in range(4):
            if self.sql_target("SELECT EXISTS (SELECT 1 FROM canonical.segment s JOIN serving.a_body b"
                               " USING (segment_id) WHERE s.state='published' AND s.tier='A'"
                               " AND s.span_ranges ? %s)", (revision,)) == [(True,)]:
                return
            built = subprocess.run([sys.executable, "-m", "upms.worker", "--config", str(self.path), "--once"],
                                   timeout=65, env=self.child_env(), capture_output=True)
            self.assertEqual(built.returncode, 0, "the indexing worker refused a build")
        self.fail("the real worker did not publish A for the eligible fixture")

    def _start_through_purge(self, check_replay=None):
        import subprocess
        import sys

        # Drive the real purge owner at a checkpoint instead of racing the
        # worker against its production maintenance timer.
        child = """
import sys
import psycopg
from upms import daemon, delivery

if len(sys.argv) > 2:
    hit = delivery.Failpoints.hit

    def checkpoint(self, name):
        hit(self, name)
        if name == 'restore.after_replay':
            print('fixture replay completed', file=sys.stderr, flush=True)
            sys.stdin.buffer.read(1)

    delivery.Failpoints.hit = checkpoint

def finish(self):
    inst = self.instance
    with psycopg.connect(inst.core_conninfo, autocommit=True) as conn:
        for _ in range(80):
            pending, = conn.execute("SELECT EXISTS (SELECT 1 FROM canonical.deletion WHERE state IN "
                                    "('requested','serving_blocked','purging','purge_failed'))").fetchone()
            if not pending:
                print('fixture purge completed', file=sys.stderr, flush=True)
                return
            inst.purge.tick()

daemon.Daemon._purge_deletions = finish
raise SystemExit(daemon.main(['--config', sys.argv[1]]))
"""
        args = [sys.executable, "-c", child, str(self.path)]
        if check_replay is not None:
            args.append("check-replay")
        self.proc = subprocess.Popen(args, stdin=subprocess.PIPE if check_replay is not None else None,
                                     stderr=subprocess.PIPE, env=self.child_env(), bufsize=0, start_new_session=True)
        if check_replay is not None:
            try:
                self.await_line(self.proc, (b"fixture replay completed",))
                check_replay()
            finally:
                self.proc.stdin.close()
        self.await_line(self.proc, (b"fixture purge completed",))

    def test_X31_v_model_bound_restore_reports_unbuilt_similarity_until_indexed(self):
        with self.client() as client:
            revision = self.capture(client)
        self._index(revision)
        with self.client() as client:
            source = self.backup(client)
        old = self.authorization()["credential"]
        restored = self.result(self.archive_command(source, "--reason", "fixture", input_text="yes\n" + old + "\nyes\n"))
        self.assertEqual(restored["state"], "replaying")
        self.stop()
        self.start()
        self.assertTrue(self.product_cfg.embedding_model_dir)
        self.assertEqual(self.sql_target("SELECT count(*) FROM serving.a_body"), [(0,)])
        args = {"query_text": "different synthetic topic", "consequence_class": "explanation"}
        with self.client() as client:
            answer = released(client, client.call("search", **args))
            execution = answer["coverage"]["execution"]
            self.assertTrue(any(part["part"] == "A" and part["reason"] == "a_unbuilt" for part in execution["skipped"]))
            self.assertEqual(answer["groups"]["similarity_only"], [])
            self.assertIsNone(answer["absence"])
        self._index(revision)
        with self.client() as client:
            execution = released(client, client.call("search", **args))["coverage"]["execution"]
            self.assertIn(execution["similarity"]["status"], {"evaluated", "partial"})
            self.assertFalse(any(part["part"] == "A" and part["reason"] == "a_unbuilt" for part in execution["skipped"]))

    def test_T04_pre_redaction_archive_discards_derived_rendering_before_A_rebuild(self):
        left, removed, right = "Retained café ", "removedfixture", " 🙂 tail."
        needle = "derivedrenderingfixture"
        with self.client() as client:
            original = self.capture(client, left + removed + right)
            companion = self.capture(client, "Synthetic retained pre-redaction control.")
        with self.client("mcp") as client:
            client.call("session_open", request_id=new_id(), integration={"name": "fixture", "build": "1"})
            saved = released(client, client.call("add_rendering", request_id=new_id(), of_revision=original, of_span=0,
                                                 edits=[{"insert_at": 0, "text": needle + " ", "link_ref": original,
                                                         "basis": "Synthetic rendering witness."}], declarations=NONE))
            self.assertNotIn("error", saved)
            derived = saved["revision_id"]
        self._index(original)
        with self.client() as client:
            before = released(client, client.call("search", query_text=needle, consequence_class="explanation"))
            self.assertTrue(derived in before["groups"]["exact"], "the derived form was never searchable")
            source = self.backup(client)
            offset = len(left.encode())
            replacement = released(client, client.call("redact", request_id=new_id(), event_revision=original,
                                                        remove_spans=[{"byte_start": offset,
                                                                       "byte_end": offset + len(removed)}]))["revision_id"]
            replacement_cut = self.backup(client)
            self.capture(client, "Synthetic later archive boundary.")
        old = self.authorization()["credential"]
        staged = self.result(self.archive_command(source, "--reason", "fixture", input_text="yes\n" + old + "\nyes\n"))
        self.stop()

        def replayed_barriers():
            self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.tombstone"
                                             " WHERE logical_or_revision_id=ANY(%s)", ([original, derived],)), [(2,)],
                             "replay did not tombstone both the original and derived rendering")

        self._start_through_purge(check_replay=replayed_barriers)
        (missing, gaps), = self.sql_target("SELECT missing_references, replacements_not_recovered"
                                           " FROM canonical.restore_record WHERE restore_id=%s", (staged["restore_id"],))
        self.assertNotIn(replacement, [item["ref"] for item in missing])
        self.assertEqual([item["ref"] for item in gaps], [replacement])
        self._index(companion)
        ranges = self.sql_target("SELECT s.span_ranges FROM canonical.segment s JOIN serving.a_body b USING (segment_id)"
                                 " WHERE s.tier='A' AND s.state='published'")
        self.assertTrue({ref for spans, in ranges for ref in spans} == {companion},
                        "pre-redaction archive rebuilt A with a purged source")
        with self.client() as client:
            for ref in (original, derived):
                answer = released(client, client.call("expand", revision=ref, detail="full"))
                self.assertEqual(answer.get("error"), "not_found_or_unauthorized")
            for query in (removed, needle):
                answer = released(client, client.call("search", query_text=query, consequence_class="explanation"))
                self.assertFalse({original, derived} & set(answer["groups"]["exact"] + answer["groups"]["similarity_only"]),
                                 "pre-redaction archive served purged text")
        # Log replay carries restrictions, not the replacement's bytes.
        # Use the retained later cut to witness A rebuilding the saved replacement.
        old = self.authorization()["credential"]
        self.result(self.archive_command(replacement_cut, "--reason", "fixture", input_text="yes\n" + old + "\nyes\n"))
        self.stop()
        self._start_through_purge()
        self._index(replacement)
        rows = self.sql_target("SELECT s.span_ranges FROM canonical.segment s JOIN serving.a_body b USING (segment_id)"
                               " WHERE s.tier='A' AND s.state='published'")
        self.assertTrue({ref for spans, in rows for ref in spans} == {replacement, companion},
                        "A rebuilt a redacted source or its old derived form")
        with self.client() as client:
            for ref in (original, derived):
                answer = released(client, client.call("expand", revision=ref, detail="full"))
                self.assertEqual(answer.get("error"), "not_found_or_unauthorized")
            expanded = client.call("expand", revision=replacement, detail="full")
            self.assertTrue(left + right in expanded.get("content", ""), "the retained bytes did not survive")
            released(client, expanded)
            result = released(client, client.call("search", query_text=needle, consequence_class="explanation"))
            self.assertFalse({original, derived} & set(result["groups"]["exact"] + result["groups"]["similarity_only"]))


@unittest.skipUnless(test_restore_assembly.UNIX and test_restore_assembly.PG_BIN,
                     "requires daemon and restore Unix sockets")
class OldestArchiveProcesses(test_restore_assembly.ProcessFixture, unittest.TestCase):
    setUp = test_restore_assembly.ArchiveRestoreCommands.setUp
    capture = test_restore_assembly.ArchiveRestoreCommands.capture
    backup = test_restore_assembly.ArchiveRestoreCommands.backup
    archive_command = test_restore_assembly.ArchiveRestoreCommands.archive_command
    preview = test_restore_assembly.ArchiveRestoreCommands.preview
    _launch_restore_fixture = test_increment16c8b_db.ArchiveCases._launch_restore_fixture
    _start_through_purge = EmbeddingRestoreProcesses._start_through_purge

    def test_Q4_2_separate_copy_restores_old_key_and_purges_before_serving(self):
        import shutil
        import signal
        from contextlib import closing
        from pathlib import Path

        from upms import archive, config
        from upms.objectstore import ObjectStore
        from upms.reads import parse_payload_ref

        with self.client() as client:
            config_state = client.call("backup_status")["configuration"]
            client.call("backup_config_set", **self.authorization(), request_id=new_id(),
                        expected_revision=config_state["revision_no"],
                        targets=[{"target_id": self.tid, "class": "local", "policy": "dated", "keep_latest": 9,
                                  "locator": {"path": str(self.target)}}])
            target = self.capture(client, "Synthetic cut key fixture.")
            self.capture(client, "Unrelated retained fixture.")
            source = self.backup(client)
            ref, = self.sql_target("SELECT payload_ref FROM canonical.event WHERE revision_id=%s", (target,))[0]
            keys = ("SELECT key_id,key_version,wrapped_key,scope_key_ref FROM canonical.key_inventory"
                    " WHERE key_kind='unit_data' AND subject_ref=%s")
            original = self.sql_target(keys, (target,))
            self.assertEqual(len(original), 1)
            token = self.preview(client, target)
            receipt = released(client, client.call("delete_confirm", request_id=new_id(), confirmation_token=token))
            self.assertEqual(receipt["status"], "serving_blocked")
        self.proc.send_signal(signal.SIGINT)  # Start the purge without creating a shutdown archive of the old key.
        self.assertEqual(self.proc.wait(20), 0)
        self.stop()
        self._start_through_purge()
        state, = self.sql_target("SELECT state FROM canonical.deletion WHERE deletion_id=%s", (receipt["deletion_id"],))
        self.assertIn(state[0], {"purged_live", "managed_complete", "complete"})
        self.assertEqual(self.sql_target("SELECT octet_length(wrapped_key) FROM canonical.key_inventory"
                                         " WHERE key_kind='unit_data' AND subject_ref=%s", (target,)), [(0,)],
                         "the live unit key survived purge")
        kit = archive.Kit.parse(self.kit_file.read_text())
        with self.client() as client:
            for index in range(3):
                newer = self.backup(client)
                self.assertTrue(newer != source and source.is_file())
                check = archive.validate(str(newer), kit, str(self.root / f"later-{index}"), pg_bin=self.product_cfg.pg_bin)
                columns = ["key_id", "wrapped_key"]
                dumped = archive._copy_column(self.product_cfg.pg_bin, check.part("db/canonical.dump"),
                                              "key_inventory", columns)
                self.assertFalse(any(key == original[0][0] and wrapped != "\\\\x" for key, wrapped in dumped),
                                 "a post-purge archive contains the deleted unit key")
        proof = self.authorization()["credential"]
        self.stop()
        cfg = self.product_cfg
        clone = self.root / "clone"
        clone.mkdir(mode=0o700)
        data = clone / "data"
        owner = clone / "owner"
        runtime = clone / "run"
        runtime.mkdir(mode=0o700)
        shutil.copytree(cfg.data_dir, data)
        shutil.copytree(cfg.owner_dir, owner)
        services = data / Path(cfg.service_dir).relative_to(cfg.data_dir)
        self.path = clone / "upms.toml"
        self.path.write_bytes(config.render(tenant=cfg.tenant, data_dir=str(data), socket=str(runtime / "d.sock"),
                                            pg_socket_dir=str(runtime), pg_bin=cfg.pg_bin, owner_dir=str(owner),
                                            service_dir=str(services), database=cfg.database,
                                            allocation_bytes=cfg.allocation_bytes))
        self.product_cfg = config.load(self.path)
        self.start()
        with self.client() as client:
            applied = client.call("config_apply", request_id=new_id(), digest=self.product_cfg.digest)
            self.assertEqual(applied["outcome"], "committed")
        staged = self.result(self.archive_command(source, "--reason", "fixture", input_text="yes\n" + proof + "\nyes\n"))
        self.assertEqual(staged["state"], "replaying")
        self.stop()
        self.proc = self._launch_restore_fixture("restore.before_log_apply,restore.after_purge", manual_archive=True)
        try:
            self.await_line(self.proc, (b"name=restore.before_log_apply",))
            self.assertTrue(self.sql_target(keys, (target,)) == original, "the old archive did not provide its wrapped key")
            identity, version, wrapped, wrapper = original[0]
            kms = crypto.LocalKeyStore(self.product_cfg.key_store, create=False)
            self.assertEqual(len(kms.unwrap(wrapper, bytes(wrapped),
                                            crypto.wrap_context(cfg.tenant, identity, version, target))), crypto.KEY_BYTES)
            unit = parse_payload_ref(ref)[0]
            with closing(ObjectStore(self.product_cfg.objects)) as store:
                self.assertTrue(store.exists(unit), "the cut did not load its payload before replay")
                self.proc.stdin.write(b"r")
                self.await_line(self.proc, (b"name=restore.after_purge",))
                self.assertFalse(store.exists(unit), "the clone kept a tombstoned payload after restore purge")
        finally:
            self.proc.stdin.close()
        self.await_line(self.proc, (b"upmsd: serving",))
        with self.client() as client:
            client.call("config_apply", request_id=new_id(), digest=self.product_cfg.digest)
            answer = released(client, client.call("expand", revision=target, detail="full"))
            self.assertEqual(answer.get("error"), "not_found_or_unauthorized")
        self.assertTrue(Path(cfg.data_dir).is_dir(), "the independent restore displaced the source instance")


@unittest.skipUnless(test_restore_assembly.UNIX and test_restore_assembly.PG_BIN,
                     "requires daemon and transfer Unix sockets")
class ArchiveStallProcesses(test_restore_assembly.ProcessFixture, unittest.TestCase):
    setUp = test_restore_assembly.ArchiveRestoreCommands.setUp
    capture = test_restore_assembly.ArchiveRestoreCommands.capture
    backup = test_restore_assembly.ArchiveRestoreCommands.backup

    def _start_remote_stall(self, mode="manual"):
        import shutil
        import subprocess
        import sys
        from pathlib import Path

        from upms import archive

        if shutil.which("rclone") is None:
            self.skipTest("requires rclone's offline local backend")
        remote = self.root / "offline-remote"
        remote.mkdir()
        private = Path(self.product_cfg.owner_dir) / "backup" / "rclone.conf"
        marker = b"synthetic-archive-stall-configuration-marker"
        archive._write_file(str(private), b"[fixture]\ntype = local\n# " + marker + b"\n")
        target = new_id()
        with self.client() as client:
            if mode == "shutdown":
                self.assertTrue(self.backup(client).is_file(), "the local archive scan has no archive")
            status = client.call("backup_status")
            settings = {"target_id": target, "class": "remote", "policy": "dated",
                        "locator": {"remote": "fixture", "path": str(remote), "backend": "local"}}
            reply = client.call("backup_config_set", **self.authorization(), request_id=new_id(),
                                expected_revision=status["configuration"]["revision_no"], targets=[settings])
            self.assertEqual(reply["revision_no"], status["configuration"]["revision_no"] + 1)
        # Restart without a prior shutdown attempt against the newly selected target.
        self.proc.kill()
        self.proc.wait(30)
        self.stop()
        child = """
import os
import signal
import sys
from datetime import timedelta
from threading import Condition, Thread, get_ident
from time import monotonic
from upms import archive_ops, backup, backup_worker, daemon

put = backup_worker.Remote.put
shutdown = archive_ops.ArchiveOperations.orderly_shutdown
started = False
waiter = None
deadline_reads = 0
offset = 0
virtual = 0
gate = Condition()
parked = None
maintenance_periods = -1
ticked = 0
worker = None
eof = False
epoch = backup._now()
maintenance = daemon.Daemon._maintenance
tick = archive_ops.ArchiveOperations.tick

def drive():
    global virtual, eof
    while (step := sys.stdin.buffer.read(1)) == b't':
        with gate:
            virtual += 1
            gate.notify_all()
            gate.wait_for(lambda: parked is None or parked > virtual)
            print(f'fixture clock {virtual} maintenance {ticked}', file=sys.stderr, flush=True)
    with gate:
        eof = True
        gate.notify_all()
        if worker is not None:
            try:
                os.kill(worker.pid, signal.SIGCONT)
            except ProcessLookupError:
                pass

def timed_maintenance(self):
    # The real daemon chooses the maintenance period and executes its loop.
    # Replace only this thread's wait on the real stop event with a deadline
    # over the same virtual clock that backup protection reads.
    native_wait = self._stop.wait
    maintainer = get_ident()

    def virtual_wait(timeout=None):
        global parked, maintenance_periods
        if get_ident() != maintainer:
            return native_wait(timeout)
        with gate:
            maintenance_periods += 1
            parked = virtual + timeout
            if maintenance_periods == 0:
                print('fixture maintenance ready', file=sys.stderr, flush=True)
            gate.notify_all()
            gate.wait_for(lambda: virtual >= parked or eof or self._stop.is_set())
            if eof:
                # Once the driver finishes, retain the ordinary stop/timer contract.
                parked = None
                gate.notify_all()
                self._stop.wait = native_wait
        return self._stop.is_set() if not eof else native_wait(timeout)

    self._stop.wait = virtual_wait
    maintenance(self)

def observed_tick(self):
    global ticked
    tick(self)
    if virtual:
        ticked += 1

def clock():
    global deadline_reads, offset
    if get_ident() == waiter:
        deadline_reads += 1
        if deadline_reads == 2:
            # Advance the clock read used to compute the real Event.wait's
            # timeout. The stopped transfer itself is never released.
            if sys.stdin.buffer.read(1) == b'!':
                offset = 120
    return monotonic() + offset + virtual

def observed_shutdown(self):
    global waiter
    if sys.argv[2] == 'shutdown':
        waiter = get_ident()
        return shutdown(self)
    return shutdown(self, timeout=8)

def blocked(self, source, name):
    global started, worker
    if not started:
        started = True
        process = self.transfer.process
        if sys.argv[2] == 'shutdown':
            os.kill(process.pid, signal.SIGSTOP)
            print('fixture worker held ' + str(process.pid), file=sys.stderr, flush=True)
        else:
            with gate:
                if not eof:
                    worker = process
                    os.kill(worker.pid, signal.SIGSTOP)
                    print('fixture remote upload held', file=sys.stderr, flush=True)
    return put(self, source, name)

backup_worker.Remote.put = blocked
archive_ops.monotonic = clock
archive_ops.ArchiveOperations.orderly_shutdown = observed_shutdown
if sys.argv[2] == 'manual':
    backup._now = lambda: epoch + timedelta(seconds=virtual)
    daemon.Daemon._maintenance = timed_maintenance
    archive_ops.ArchiveOperations.tick = observed_tick
    Thread(target=drive, daemon=True).start()
else:
    daemon.Daemon._maintenance = lambda self, observe=False: None
raise SystemExit(daemon.main(['--config', sys.argv[1]]))
"""
        self.proc = subprocess.Popen([sys.executable, "-c", child, str(self.path), mode], stdin=subprocess.PIPE,
                                     stderr=subprocess.PIPE, bufsize=0, env=self.child_env(), start_new_session=True)
        self.addCleanup(self.proc.stdin.close)
        self.await_line(self.proc, (b"upmsd: serving",))
        if mode == "manual":
            self.await_line(self.proc, (b"fixture maintenance ready",))
        return target, remote, marker

    def test_BK7_sigterm_bounds_remote_transfer_and_keeps_capture_open(self):
        import getpass
        import os
        import signal
        from pathlib import Path

        target, remote, marker = self._start_remote_stall("shutdown")
        self.proc.send_signal(signal.SIGTERM)
        line = self.await_line(self.proc, (b"fixture worker held ",))
        worker_pid = int(line.rsplit(maxsplit=1)[-1])
        def worker_stat():
            try:
                return Path(f"/proc/{worker_pid}/stat").read_bytes().rsplit(b")", 1)[-1].split()
            except FileNotFoundError:
                return None

        started = worker_stat()[19]

        def worker_alive():
            state = worker_stat()
            return state is not None and state[19] == started and state[0] != b"Z"

        def clean_worker():
            if worker_alive():
                try:
                    os.killpg(worker_pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass

        self.addCleanup(clean_worker)
        self.assertTrue(worker_alive(), "fixture backup worker was not stopped in a live process")
        with self.client() as client:
            for _ in range(3):
                self.capture(client, "Synthetic live capture during archive shutdown.")
        self.proc.stdin.write(b"!")
        import subprocess

        try:
            code = self.proc.wait(12)
        except subprocess.TimeoutExpired:
            self.fail("bounded transfer wait did not finish shutdown")
        self.assertEqual(code, 0, "archive timeout did not finish shutdown")
        self.assertFalse(worker_alive(), "shutdown did not abort the stalled backup worker")
        diagnostics = self.proc.stderr.read()
        self.stop()
        self.start()
        row = self.sql_target("SELECT state, attempt, failure FROM canonical.backup_inventory"
                              " WHERE target=%s ORDER BY commit_position DESC LIMIT 1", (target,))
        self.assertEqual(row, [("failed", "failed", "shutdown_timeout")])
        self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.event"), [(3,)])
        cfg = self.product_cfg
        export = subprocess.run([os.path.join(cfg.pg_bin, "pg_dump"), "-d", cfg.super_conninfo(getpass.getuser())],
                                capture_output=True, timeout=30)
        self.assertEqual(export.returncode, 0, "the live cluster export failed")
        for sample in (export.stdout, export.stderr, diagnostics, Path(cfg.local_log).read_bytes()):
            self.assertFalse(marker in sample, "remote configuration leaked into an export or log")
        for folder in (remote, Path(cfg.data_dir), self.target):
            for path in folder.rglob("*"):
                self.assertFalse(marker in path.name.encode(), "remote configuration leaked into a name")
                if path.is_file() and not path.is_symlink():
                    self.assertFalse(marker in path.read_bytes(), "remote configuration leaked into a scanned file")

    def test_BK2_ten_minute_upload_stall_with_one_capture_per_second_and_maintenance(self):
        """A regression with a moved clock. It does not count for BK-2: Amendment 6 point 5 (D-216) asks for
        real time and independent deadlines, see test_stalled_upload_db."""
        from concurrent.futures import ThreadPoolExecutor
        from time import monotonic

        from upms.client import Client
        from upms.errors import UpmsError

        target, _, _ = self._start_remote_stall()
        cfg = self.product_cfg
        places = self.places()

        def archive_now():
            with Client.from_places(cfg.socket, places, "cli") as client:
                return client.call("backup_run", target=target)["outcomes"]

        with ThreadPoolExecutor(max_workers=1) as pool:
            upload = pool.submit(archive_now)
            try:
                self.await_line(self.proc, (b"fixture remote upload held",))
                times = []
                with self.client() as client:
                    for second in range(1, 601):
                        self.proc.stdin.write(b"t")
                        clock = self.await_line(self.proc, (b"fixture clock ",)).strip()
                        self.assertEqual(clock, f"fixture clock {second} maintenance {second // 15}".encode(),
                                         "daemon maintenance did not run on its required virtual cadence")
                        started = monotonic()
                        try:
                            self.capture(client, "Synthetic capture during a remote stall.")
                        except UpmsError as error:
                            self.fail(f"capture refused during the held transfer ({error.code})")
                        times.append(monotonic() - started)
                        self.assertFalse(upload.done(), "the archive stopped being held during captures")
                self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.event"), [(600,)])
                self.assertLessEqual(max(times), 2.0, "capture exceeded the local acknowledgement target")
                self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.backup_inventory"
                                                 " WHERE target=%s AND state='current'", (target,)), [(0,)])
                self.proc.stdin.write(b"r")
                self.assertEqual([item["state"] for item in upload.result(timeout=30)], ["current"])
            finally:
                self.proc.stdin.close()

    def test_BK2_transfer_owner_applies_its_subprocess_timeout_to_copyto(self):
        import subprocess
        from unittest.mock import patch

        from upms import archive, backup
        from upms.errors import UpmsError

        private = self.root / "rclone.conf"
        archive._write_file(str(private), b"[fixture]\ntype = local\n")
        remote = backup.RcloneTarget(new_id(), {"remote": "fixture", "path": str(self.root), "backend": "local"},
                                     str(private))

        def expire(argv, *, timeout, **fields):
            self.assertEqual(timeout, 3600, "copyto did not receive the bounded subprocess timeout")
            raise subprocess.TimeoutExpired(argv, timeout)

        with patch.object(backup.subprocess, "run", side_effect=expire), self.assertRaises(UpmsError) as error:
            remote._rc("copyto", "fixture-source", "fixture-destination")
        self.assertEqual(error.exception.fields.get("reason"), "target_unavailable")


@unittest.skipUnless(test_restore_assembly.UNIX and test_restore_assembly.PG_BIN,
                     "requires the real archive CLI and staging PostgreSQL")
class CredentialLoadProcesses(test_restore_assembly.ProcessFixture, unittest.TestCase):
    setUp = test_restore_assembly.ArchiveRestoreCommands.setUp
    capture = test_restore_assembly.ArchiveRestoreCommands.capture
    backup = test_restore_assembly.ArchiveRestoreCommands.backup
    archive_command = test_restore_assembly.ArchiveRestoreCommands.archive_command
    _launch_restore_fixture = test_increment16c8b_db.ArchiveCases._launch_restore_fixture

    def test_BK11_C1_real_archive_load_rotates_hashes_before_replay_in_live_and_fresh_paths(self):
        import shutil
        import socket
        from pathlib import Path

        import psycopg
        from psycopg.conninfo import make_conninfo

        from upms import restore_command

        with self.client("mcp") as client:
            session = client.call("session_open", request_id=new_id(),
                                  integration={"name": "fixture", "build": "1"})["result"]["session_id"]
        with self.client() as client:
            self.capture(client)
            grant = client.call("set_session_grant", request_id=new_id(), session_id=session,
                                expected_revision=0, grant=bootstrap.DEFAULT_SESSION_GRANT)
            self.assertEqual(grant["outcome"], "committed")
            source = self.backup(client)
            self.capture(client, "Synthetic post-cut fixture.")
        queries = (
            "SELECT to_jsonb(p) - 'credential_hmac', credential_hmac FROM canonical.principal p ORDER BY principal_id",
            "SELECT to_jsonb(p) - 'restore_ref' FROM canonical.permission_revision p ORDER BY 1",
            "SELECT to_jsonb(c) - 'restore_ref' FROM canonical.scope_config c ORDER BY 1",
            "SELECT to_jsonb(g) FROM canonical.session_grant g ORDER BY 1",
        )
        before, *policies = [self.sql_target(query) for query in queries]
        self.assertTrue(all(policies))
        proof = self.authorization()["credential"]
        data = Path(self.product_cfg.data_dir)

        def load_at_checkpoint(*, live):
            args = ["--restore-job", "--archive", str(source), "--kit", str(self.kit_file)]
            if live:
                args += ["--reason", "fixture"]
            prior = set(restore_command._staging_dirs(data))
            job = self._launch_restore_fixture("restore.after_load", *args)
            try:
                job.stdin.write(("yes\n" + (proof + "\nyes\n" if live else "")).encode())
                self.await_line(job, (b"name=restore.after_load",))
                new_clusters = [path for path in restore_command._staging_dirs(data)
                                if path not in prior and (path / "pg" / "postmaster.pid").is_file()]
                self.assertEqual(len(new_clusters), 1, "a single new staging cluster must be active")
                stage, = new_clusters
                pg_socket = (stage / "pg" / "postmaster.pid").read_text().splitlines()[4]
                conninfo = make_conninfo(host=pg_socket, dbname=self.product_cfg.database, user="upms_core",
                                         options="-c timezone=UTC")      # as sql_target's, for the texts of times
                with psycopg.connect(conninfo, autocommit=True) as conn:
                    self.assertEqual(conn.execute("SELECT state FROM upms_meta.restore_state").fetchone(), ("loading",))
                    self.assertEqual(conn.execute("SELECT count(*) FROM canonical.restore_record").fetchone(), (0,))
                    loaded, *copied = [conn.execute(query).fetchall() for query in queries]
                self.assertTrue(copied == policies, "C1 policy rows differ from the cut")
                self.assertTrue([row[0] for row in loaded] == [row[0] for row in before], "C1 changed a principal's identity or role")
                self.assertTrue(all(a[1] != b[1] for a, b in zip(loaded, before, strict=True)), "C1 retained a prior hash")
                with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as probe:
                    self.assertNotEqual(probe.connect_ex(self.product_cfg.socket), 0, "loading staged data began serving")
            finally:
                job.stdin.close()
                try:
                    code = job.wait(30)
                finally:
                    job.stderr.close()
            self.assertEqual(code, 0, "the staged restore failed to publish after C1")

        load_at_checkpoint(live=True)
        self.stop()
        shutil.rmtree(data)
        load_at_checkpoint(live=False)
        shutil.rmtree(data)
        interrupted = self.archive_command(source, input_text="yes\n", failpoint="restore.mid_load")
        self.assertNotEqual(interrupted.returncode, 0)
        self.assertTrue("name=restore.mid_load" in interrupted.stderr)
        self.assertFalse(data.exists(), "an interrupted load published a serving instance")
        load_at_checkpoint(live=False)


@unittest.skipUnless(test_restore_assembly.UNIX and test_restore_assembly.PG_BIN,
                     "requires the real restore command and a Unix replica-log endpoint")
class BehindLogCommand(test_restore_assembly.ProcessFixture, unittest.TestCase):
    setUp = test_restore_assembly.ArchiveRestoreCommands.setUp
    capture = test_restore_assembly.ArchiveRestoreCommands.capture
    backup = test_restore_assembly.ArchiveRestoreCommands.backup
    _launch_restore_fixture = test_increment16c8b_db.ArchiveCases._launch_restore_fixture

    def test_BK3_v_restore_command_keeps_a_surviving_writer_log_behind_the_replica_unproven(self):
        from concurrent.futures import ThreadPoolExecutor

        from upms import replica_log
        from upms.errors import UpmsError

        from .test_replica import Service

        local = recovery_log.FileLogCopy.open_local(self.product_cfg.local_log)
        with self.client() as client:
            self.capture(client)
            source = self.backup(client)
            behind = local.frames()
            (scope,), = self.sql_target("SELECT DISTINCT scope_id FROM canonical.permission_revision")
            change = client.call("set_permissions", request_id=new_id(), scope_id=scope, expected_revision=1,
                                 entries=[{"who": "owner", "rights": "rwcm"}, {"who": "other", "rights": "r---"}])
            self.assertEqual(change["outcome"], "committed")
        ahead = local.frames()
        self.assertTrue(len(ahead) > len(behind) and ahead[:len(behind)] == behind)
        service = Service(str(self.root))
        service.start()
        self.addCleanup(service.stop)
        remote = replica_log.LogClient(service.endpoint)
        for position, frame in enumerate(ahead, 1):
            remote.append(position, frame)
        self.assertTrue(remote.frames() == ahead)
        proof = self.authorization()["credential"]

        self.stop()
        self.proc = self._launch_restore_fixture("restore.after_live_archive", manual_archive=True)
        self.await_line(self.proc, (b"upmsd: serving",))
        with ThreadPoolExecutor(max_workers=1) as pool:
            job = pool.submit(self.front, "restore", "--archive", str(source), "--kit", str(self.kit_file),
                              "--replica-log", service.endpoint, "--reason", "fixture", input_text="yes\n" + proof + "\nyes\n")
            try:
                self.await_line(self.proc, (b"name=restore.after_live_archive",))
                # Simulate corruption truncating the configured writer's file after the
                # live guard, while the daemon has quiesced and before CLI classification.
                local.replace_from(1, behind)
            finally:
                self.proc.stdin.close()
            output = job.result(timeout=55)
        self.assertEqual(output.returncode, 0, "restore command refused the authenticated fixture")
        self.assertEqual(self.result(output)["state"], "restore_unproven")
        self.stop()
        self.start()
        with self.client() as client:
            offer = client.call("status")["continuity_candidate"]
            self.assertTrue(offer["eligible"])
            self.assertEqual(offer["position"], len(ahead))
            with self.assertRaises(UpmsError) as closed:
                self.capture(client)
            self.assertEqual(closed.exception.code, "restore_unproven")
        self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.restore_record"), [(0,)])


@unittest.skipUnless(test_restore_assembly.UNIX and test_restore_assembly.PG_BIN,
                     "requires daemon and PostgreSQL Unix sockets")
class PeerUidProcesses(test_restore_assembly.ProcessFixture, unittest.TestCase):
    setUp = test_restore_assembly.ArchiveRestoreCommands.setUp

    def test_X31_d_second_kernel_uid_is_refused_before_authentication(self):
        import io
        import os
        import shutil
        import subprocess
        from pathlib import Path

        from upms.client import Client
        from upms.protocol import write_frame

        setpriv = shutil.which("setpriv")
        peer_python = shutil.which("python3", path="/usr/bin:/bin")
        uid = int(os.environ.get("UPMS_TEST_SECOND_UID", "65534"))
        if setpriv is None or peer_python is None or uid == os.geteuid():
            self.skipTest("X31(d) requires setpriv, system Python and a distinct mapped kernel UID")
        run_as = [setpriv, "--reuid", str(uid), "--regid", str(uid), "--clear-groups", "--"]
        identity = subprocess.run([*run_as, "/usr/bin/id", "-u"], capture_output=True, timeout=5)
        if identity.returncode or identity.stdout.strip() != str(uid).encode():
            self.skipTest("X31(d) second kernel UID cannot run in this host namespace")
        socket = Path(self.product_cfg.socket)
        for path in (self.root, socket.parent):
            path.chmod(0o711)
        socket.chmod(0o666)
        client = Client.from_places(str(socket), self.places(), "cli")
        with client:
            self.assertIn("configuration", client.call("backup_status"))
        hello = io.BytesIO()
        write_frame(hello, client.greeting())
        child = """
import socket
import sys

with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as sock:
    sock.settimeout(5)
    sock.connect(sys.argv[1])
    try:
        sock.sendall(sys.stdin.buffer.read())
        answer = sock.recv(1)
    except (BrokenPipeError, ConnectionResetError):
        answer = b''
    raise SystemExit(0 if answer == b'' else 1)
"""
        refused = subprocess.run([*run_as, peer_python, "-I", "-c", child, str(socket)], input=hello.getvalue(),
                                 capture_output=True, timeout=8)
        self.assertEqual(refused.returncode, 0, "second kernel UID reached the authentication protocol")
        self.await_line(self.proc, (b"upmsd: refused_peer",))


class EnvelopeArchive(test_restore.RestoreCase):
    def _seed_envelope(self, scope, part):
        import os

        from .fretrieval import f_env

        wrapper = self.sql("SELECT scope_key_ref FROM canonical.scope WHERE scope_id=%s", (scope,))[0][0]
        run = new_id()
        identities = set()
        total = 0
        batch = []

        def persist(txn):
            tenant, pos, at = txn.tenant_id, txn.position, txn.committed_at
            with txn.conn.cursor().copy(
                    "COPY canonical.record (revision_id, logical_id, tenant_id, commit_position, committed_at,"
                    " kind, home_scope, owner, schema_version, source_classes) FROM STDIN") as rows:
                for unit, *_ in batch:
                    rows.write_row((unit, unit, tenant, pos, at, "event", scope, self.owner, 1, ["R"]))
            with txn.conn.cursor().copy(
                    "COPY canonical.event (revision_id, tenant_id, commit_position, committed_at, channel,"
                    " witness_principal, source_namespace, observed_at, observed_precision, payload_ref,"
                    " payload_bytes, declarations_state) FROM STDIN") as rows:
                for unit, ref, size, _, _ in batch:
                    rows.write_row((unit, tenant, pos, at, "direct_entry", self.owner, "fixture", at, "exact",
                                    ref, size, "not_required"))
            with txn.conn.cursor().copy(
                    "COPY canonical.span (revision_id, span_no, tenant_id, commit_position, committed_at,"
                    " byte_start, byte_end, source_class, language) FROM STDIN") as rows:
                for unit, _, size, _, _ in batch:
                    rows.write_row((unit, 0, tenant, pos, at, 0, size, "R", "und"))
            with txn.conn.cursor().copy(
                    "COPY canonical.key_inventory (key_id, key_version, tenant_id, commit_position, committed_at,"
                    " key_kind, subject_ref, wrapped_key, scope_key_ref, state) FROM STDIN") as rows:
                for unit, _, _, identity, wrapped in batch:
                    rows.write_row((identity, 1, tenant, pos, at, "unit_data", unit, wrapped, wrapper, "live"))
            txn.advance_epoch(scope, evidence=True)

        # Populate only the synthetic cut. The post-cut writes and the entire
        # archive/restore trajectory below still use their production owners.
        for _, payload in f_env(**part):
            unit, identity = new_id(), new_id()
            key = os.urandom(crypto.KEY_BYTES)
            staged = self.store.stage(run, unit, crypto.seal(key, self.tenant, unit, "payload", payload))
            self.store.publish(staged)
            wrapped = self.kms.wrap(wrapper, key, crypto.wrap_context(self.tenant, identity, 1, unit))
            batch.append((unit, f"{unit}:{staged.digest}:{run}", len(payload), identity, wrapped))
            identities.add(unit)
            total += len(payload)
            if len(batch) == 2000 or len(identities) == part["limit"]:
                self.committer.internal(persist)
                batch.clear()
        return identities, total

    def test_BK1_F_ENV_F_TAG_archive_at_the_cut_and_replay(self):
        import shutil

        from upms import capture, sessions
        from upms.scope_controls import RestrictionTag

        from . import base, sizing
        from .fretrieval import F_ENV_BYTES, F_ENV_COUNT, F_TAG
        from .test_increment16c6c_db import RoundTwoArchive

        part = sizing.f_env_part("UPMS_BK1_F_ENV_LIMIT", 24)
        limit = part["limit"]
        phase = sizing.Phases("BK-1", base.cluster(), self.tmp)
        scope = self.ids["scope"]

        def put(payload):
            captured = capture.capture_direct(self.committer, self.store, principal=self.owner,
                                              request_id=new_id(), scope=scope, text=payload)
            self.assertEqual(captured.outcome, "committed", "F-ENV capture did not commit")
            return captured.result["revision_id"]

        with phase("seed the store", records=limit):
            payloads, total = self._seed_envelope(scope, part)
        self.assertEqual(len(payloads), limit)
        if limit == F_ENV_COUNT:
            self.assertEqual(total, F_ENV_BYTES)
        tagged = put(F_TAG.text.encode())
        session = sessions.session_open(self.committer, owner=self.owner, transmitter=self.ids["services"]["mcp"],
                                        request_id=new_id(), integration_name="fixture", integration_build="1",
                                        binding="conservative").result["session_id"]
        authored = capture.save_note(self.committer, self.store, principal=self.owner, session_id=session,
                                     request_id=new_id(), scope=scope, text=F_TAG.note.encode(), marks=None,
                                     declarations=[{"kind": "referent", "mention": "input", "referent_ref": tagged}])
        self.assertEqual(authored.outcome, "committed", "F-TAG authored note did not commit")
        self.ops.handlers["restriction_tag"] = RestrictionTag()
        tagged_ids = {tagged, authored.result["revision_id"]}
        for revision in tagged_ids:
            tagged_result = self.ops.run(principal=self.owner, request_id=new_id(), operation="restriction_tag",
                                         args={"target": revision, "tag": F_TAG.tag})
            self.assertEqual(tagged_result.outcome, "committed", "F-TAG restriction did not commit")
        unpack = self.validated
        verified = {}

        def validate(path):
            if path not in verified:
                with phase("unpack and verify the archive"):
                    cut = unpack(path)
                self.assertTrue(payloads | tagged_ids <= set(cut.manifest["payload_units"]),
                                "the signed archive omitted F-ENV or F-TAG payloads")
                self.assertFalse(any(part.startswith("serving/") for part in cut.manifest["parts"]))
                verified[path] = cut
            return verified[path]

        self.validated = validate
        replay = self.restore
        allocate = self.fresh
        staging = {}

        def fresh():
            admin, core, data = allocate()
            staging["core"] = core
            return admin, core, data

        self.fresh = fresh

        def check_cut(core):
            self.assertEqual(self.q(core, "SELECT count(*), sum(payload_bytes) FROM canonical.event"
                                    " WHERE revision_id=ANY(%s)", (sorted(payloads),)), [(limit, total)],
                             "restored F-ENV count or payload bytes differ from the cut")
            self.assertEqual(self.q(core, "SELECT count(*) FROM canonical.record WHERE revision_id=ANY(%s)"
                                    " AND restriction_tags @> ARRAY[%s]", (sorted(tagged_ids), F_TAG.tag)), [(2,)],
                             "the restored source or authored note lost its tag")

        def checkpoint(point):
            if point == "restore.after_load":
                check_cut(staging["core"])

        def restore_and_check(path, **kwargs):
            # The reuse above checks the intact source and signed cut before
            # simulating loss. The restore reads the sealed target again.
            # Only what verifies the owner of the surviving log is read before.
            first_read, owner = verified.pop(path), self.live_owner()
            self.live_owner = lambda: owner
            shutil.rmtree(first_read.root)
            self.store.close()
            shutil.rmtree(self.store.root)
            shutil.rmtree(self.keydir)
            with phase("restore"):
                out = replay(path, hook=checkpoint, **kwargs)
            check_cut(out["core"])
            return out

        self.restore = restore_and_check
        with phase("archive, verify, restore and check", payload_bytes=total):
            RoundTwoArchive.test_BK1_V2_post_snapshot_mutations_and_rotation_restore_under_pinned_keys(self)
