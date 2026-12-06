"""Socket-bound 16c-8f checks through production process entry points."""
from __future__ import annotations

import unittest

from upms import bootstrap, crypto, daemon, recovery_log, restore
from upms.ids import new_id

from . import test_increment16c8b_db, test_restore_assembly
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

    def _make_due_with_daemon_stopped(self, identity):
        self.stop()
        daemon.pg_start(self.product_cfg)
        self.sql_target("UPDATE canonical.deletion SET execute_at=clock_timestamp() - interval '1 minute'"
                        " WHERE deletion_id=%s RETURNING state", (identity,))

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
        from psycopg.types.json import Jsonb

        session, (revision,), scope, identity = self._scheduled()
        self._make_due_with_daemon_stopped(identity)
        position = self._pending_barrier(identity)
        # The fixture commits a new authorization row while the daemon is down.
        # Submitting a logged CLI operation would first resolve the older entry.
        self.assertEqual(self.sql_target(
            "INSERT INTO canonical.session_grant (tenant_id,session_id,scope_id,revision_no,commit_position,"
            " committed_at,grant_rights) SELECT tenant_id,session_id,%s,1,commit_position,clock_timestamp(),%s"
            " FROM canonical.session WHERE session_id=%s RETURNING revision_no",
            (scope, Jsonb({**bootstrap.DEFAULT_SESSION_GRANT, "write_own": False}), session)), [(1,)])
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
        _, (revision,), _, identity = self._scheduled()
        self._make_due_with_daemon_stopped(identity)
        position = self._pending_barrier(identity)
        for _ in range(2):
            self._start_manual_archive_fixture()
            self.assertEqual(self.sql_target("SELECT outcome FROM canonical.idempotency WHERE log_position=%s",
                                             (position,)), [("committed",)])
            self.assertEqual(self._log().resolved()[position].body["kind"], "commit")
            self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.tombstone WHERE logical_or_revision_id=%s",
                                             (revision,)), [(1,)])
            self.stop()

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
daemon.Daemon._maintenance = lambda self: None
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
        self._make_due_with_daemon_stopped(identity)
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
    setUp = test_restore_assembly.ArchiveRestoreCommands.setUp
    capture = test_restore_assembly.ArchiveRestoreCommands.capture

    def _probe_worker(self, mode):
        import subprocess
        import sys

        # The probe is imported only into this child. All jobs, leases, body
        # staging and publication use upms-worker and its real daemon client.
        child = """
import json
import sys
from time import monotonic

import psycopg
from upms import config, lexical, worker
from tests.key_cache_build import observe_worker

cfg = config.load(sys.argv[1])
mode = sys.argv[2]
base = worker.Worker
watch = worker._LeaseWatchdog.__enter__
payload = lexical.payload
shift = 0
active = None

def clock():
    return monotonic() + shift

def enter(self):
    global active
    active = watch(self)
    return active

class ProbeWorker(base):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs, clock=clock)

    def _stage(self, conn, segment):
        original_lease = self._lease
        def identify(unit, prior):
            kind, subject, version = ('scope_index', segment.scope, segment.key_version)
            if unit is not None:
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
        return subprocess.run([sys.executable, "-c", child, str(self.path), mode], env=self.child_env(),
                              capture_output=True, timeout=45)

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
        known = {(kind, identity, version) for kind, identity, version, *_ in inventory}
        for row in active:
            for item in row["during"]:
                self.assertEqual(set(item), {"kind", "key_id", "version", "unwrapped_at"})
                self.assertTrue((item["kind"], item["key_id"], item["version"]) in known)
                self.assertLess(row["now"] - item["unwrapped_at"], crypto.KEY_CACHE_SECONDS)
        kms = crypto.LocalKeyStore(self.product_cfg.key_store, create=False)
        for _, identity, version, subject, wrapped, wrapper in inventory:
            key = kms.unwrap(wrapper, bytes(wrapped), crypto.wrap_context(self.product_cfg.tenant, identity, version, subject))
            self.assertFalse(any(marker in probed.stdout for marker in encodings(key)), "worker introspection leaked a key")
        ended = [row["after"] for row in rows if "after" in row]
        self.assertTrue(ended and all(not cache for cache in ended), "a worker lease survived its stage")


class ReplicaArchiveKeys(test_restore_assembly.ReplicaRecoveryCommands):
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
        finally:
            wire.connection.closed()
        self.inst.projection.run()
        self.send("get_overview", conn=self.mcp_session(), level="L1", detail="excerpt")
        self.wait_standby()
        columns = ["key_kind", "key_id", "key_version", "subject_ref", "wrapped_key", "scope_key_ref"]
        query = "SELECT " + ",".join(columns) + " FROM canonical.key_inventory WHERE state='live' ORDER BY key_id,key_version"
        primary = self.sql(query)
        self.assertEqual({row[0] for row in primary}, {"unit_data", "scope_index", "scope_hub", "segment"})
        self.assertTrue(primary == self.sql(query, dsn=self.secondary_dsn), "the standby inventory differs from the primary")

        source, kit_file = self.make_archive()
        kit = archive.Kit.parse(kit_file.read_text())
        contents = archive.validate(str(source), kit, str(Path(self.root) / "verified-copy"), pg_bin=self.cfg.pg_bin)
        # Configuring and publishing the archive also commits protected receipts.
        # Compare the dump to exactly the inventory at its signed cut.
        primary = self.sql(query.replace(" ORDER BY", " AND commit_position <= %s ORDER BY"),
                           (contents.manifest["cut"],))
        dump = archive._copy_column(self.cfg.pg_bin, contents.part("db/canonical.dump"), "key_inventory", columns + ["state"])
        archived = {(kind, identity, int(version), subject, bytes.fromhex(wrapped.split("x", 1)[1]), wrapper)
                    for kind, identity, version, subject, wrapped, wrapper, state in dump if state == "live"}
        self.assertTrue(archived == {(*row[:4], bytes(row[4]), row[5]) for row in primary},
                        "the logical archive lacks a live wrapped key from its cut")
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

    def _start_through_purge(self):
        import subprocess
        import sys

        # Drive the real purge owner at a checkpoint instead of racing the
        # worker against its production maintenance timer.
        child = """
import sys
import psycopg
from upms import daemon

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
        self.proc = subprocess.Popen([sys.executable, "-c", child, str(self.path)], stderr=subprocess.PIPE,
                                     env=self.child_env(), bufsize=0, start_new_session=True)
        self.await_line(self.proc, (b"fixture purge completed",))

    def test_X31_v_model_bound_restore_reports_unbuilt_similarity_until_indexed(self):
        with self.client() as client:
            revision = self.capture(client)
        self._index(revision)
        with self.client() as client:
            source = self.backup(client)
        old = self.authorization()["credential"]
        restored = self.result(self.archive_command(source, "--reason", "fixture", input_text="yes\n" + old + "\n"))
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
        staged = self.result(self.archive_command(source, "--reason", "fixture", input_text="yes\n" + old + "\n"))
        self.stop()
        self.start()

        self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.tombstone"
                                         " WHERE logical_or_revision_id=ANY(%s)", ([original, derived],)), [(2,)])
        (missing,), = self.sql_target("SELECT missing_references FROM canonical.restore_record WHERE restore_id=%s",
                                      (staged["restore_id"],))
        self.assertTrue(any(item["ref"] == replacement for item in missing), "the old cut did not report the missing replacement")
        # Log replay carries restrictions, not the replacement's bytes.
        # Use the retained later cut to witness A rebuilding the saved replacement.
        old = self.authorization()["credential"]
        self.result(self.archive_command(replacement_cut, "--reason", "fixture", input_text="yes\n" + old + "\n"))
        self.stop()
        self._start_through_purge()
        self._index(replacement)
        rows = self.sql_target("SELECT s.span_ranges FROM canonical.segment s JOIN serving.a_body b USING (segment_id)"
                               " WHERE s.tier='A' AND s.state='published'")
        self.assertTrue({ref for spans, in rows for ref in spans} == {replacement},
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

    def test_Q4_2_separate_copy_restores_old_key_and_purges_before_serving(self):
        import shutil
        from contextlib import closing
        from pathlib import Path

        from upms import config
        from upms.objectstore import ObjectStore
        from upms.reads import parse_payload_ref

        with self.client() as client:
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
            newer = self.backup(client)
            self.assertTrue(newer != source and source.is_file())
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
        staged = self.result(self.archive_command(source, "--reason", "fixture", input_text="yes\n" + proof + "\n"))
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

    def _start_remote_stall(self):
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
import sys
from upms import archive_ops, backup_worker, daemon

put = backup_worker.Remote.put
native = archive_ops.monotonic
advanced = 0
started = False

def blocked(self, source, name):
    global advanced, started
    if not started:
        started = True
        print('fixture remote upload held', file=sys.stderr, flush=True)
        while (step := sys.stdin.buffer.read(1)) == b't':
            advanced += 1
        if step == b'!':
            advanced = 121
        print('fixture elapsed=' + str(advanced), file=sys.stderr, flush=True)
    return put(self, source, name)

backup_worker.Remote.put = blocked
archive_ops.monotonic = lambda: native() + advanced
daemon.Daemon._maintenance = lambda self: None
raise SystemExit(daemon.main(['--config', sys.argv[1]]))
"""
        self.proc = subprocess.Popen([sys.executable, "-c", child, str(self.path)], stdin=subprocess.PIPE,
                                     stderr=subprocess.PIPE, bufsize=0, env=self.child_env(), start_new_session=True)
        self.addCleanup(self.proc.stdin.close)
        self.await_line(self.proc, (b"upmsd: serving",))
        return target, remote, marker

    def test_BK7_sigterm_bounds_remote_transfer_and_keeps_capture_open(self):
        import getpass
        import os
        import signal
        import subprocess
        from pathlib import Path

        target, remote, marker = self._start_remote_stall()
        self.proc.send_signal(signal.SIGTERM)
        self.await_line(self.proc, (b"fixture remote upload held",))
        with self.client() as client:
            for _ in range(3):
                self.capture(client, "Synthetic live capture during archive shutdown.")
        self.proc.stdin.write(b"!")
        self.proc.stdin.close()
        self.assertEqual(self.proc.wait(30), 0, "archive timeout did not finish shutdown")
        diagnostics = self.proc.stderr.read()
        self.assertTrue(b"fixture elapsed=121" in diagnostics)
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
        for path in remote.iterdir():
            self.assertFalse(marker in path.name.encode() or marker in path.read_bytes(),
                             "remote configuration leaked into a target copy")

    def test_BK2_ten_minute_injected_remote_stall_keeps_600_acknowledged_captures(self):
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
                    for _ in range(600):
                        started = monotonic()
                        try:
                            self.capture(client, "Synthetic capture during a remote stall.")
                        except UpmsError as error:
                            self.fail(f"capture refused during the held transfer ({error.code})")
                        times.append(monotonic() - started)
                        self.assertFalse(upload.done(), "the archive stopped being held during captures")
                        self.proc.stdin.write(b"t")
                self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.event"), [(600,)])
                self.assertLessEqual(max(times), 2.0, "capture exceeded the local acknowledgement target")
                self.assertEqual(self.sql_target("SELECT count(*) FROM canonical.backup_inventory"
                                                 " WHERE target=%s AND state='current'", (target,)), [(0,)])
                self.proc.stdin.write(b"r")
                self.await_line(self.proc, (b"fixture elapsed=600",))
                self.assertEqual([item["state"] for item in upload.result(timeout=30)], ["current"])
            finally:
                self.proc.stdin.close()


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
                job.stdin.write(("yes\n" + (proof + "\n" if live else "")).encode())
                self.await_line(job, (b"name=restore.after_load",))
                new_clusters = [path for path in restore_command._staging_dirs(data)
                                if path not in prior and (path / "pg" / "postmaster.pid").is_file()]
                self.assertEqual(len(new_clusters), 1, "a single new staging cluster must be active")
                stage, = new_clusters
                pg_socket = (stage / "pg" / "postmaster.pid").read_text().splitlines()[4]
                conninfo = make_conninfo(host=pg_socket, dbname=self.product_cfg.database, user="upms_core")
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
                              "--replica-log", service.endpoint, "--reason", "fixture", input_text="yes\n" + proof + "\n")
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
