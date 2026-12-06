"""ENC-1 rotation and decrypted cache branches at the serving owners."""
import base64
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event, current_thread
from unittest.mock import patch

import psycopg

from upms import backup, crypto, delivery, embedding, index, keys, lexical, overview, reads, release, similarity
from upms.errors import UpmsError
from upms.ids import new_id

from . import key_cache_build
from .test_increment11a_db import SearchCase as _SearchCase, word


class Rotation(_SearchCase):
    def versions(self):
        return self.sql(
            "SELECT key_version,state FROM canonical.key_inventory"
            " WHERE subject_ref=%s AND key_kind='scope_index' ORDER BY key_version", (self.scope,))

    def catalog_versions(self):
        return self.sql("SELECT DISTINCT tier,index_key_version FROM canonical.segment"
                        " WHERE scope_id=%s AND state='published' AND tier IN ('E1','E2') ORDER BY tier",
                        (self.scope,))

    def test_ENC1_atomic_index_rotation_rebuild_resumes_and_pins_live_search(self):
        term = word()
        revision = self.put(f"{term} handles https://example.invalid/rotated.")
        self.build()
        self.build(tier="E2")
        registry = self.create(key={"system": "fixture", "identifier": "rotation"})
        old_registry = self.sql("SELECT identifier_hmac FROM canonical.key_registry_entry")[0][0]
        request = new_id()
        entered, continue_search = Event(), Event()
        native = self.jobs.index_key

        def pause(conn, scope, version, **options):
            lease = native(conn, scope, version, **options)
            if current_thread().name.startswith("held-search") and not entered.is_set():
                self.assertEqual(version, 1)
                entered.set()
                self.assertTrue(continue_search.wait(15))
            return lease

        with ThreadPoolExecutor(max_workers=1, thread_name_prefix="held-search") as go:
            with patch.object(self.jobs, "index_key", pause):
                result = go.submit(self.search, query_text=term, consequence_class="explanation")
                try:
                    self.assertTrue(entered.wait(10))
                    self.assertEqual(self.ok(self.owner, "index_key_rotate", request_id=request),
                                     {"key_version": 2, "state": "pending"})
                    self.assertEqual(self.versions(), [(1, "live"), (2, "live")])
                    self.build(tier="E1")
                    self.assertEqual(self.catalog_versions(), [("E1", 1), ("E2", 1)])
                    self.crash_cutover()
                    self.assertEqual(self.catalog_versions(), [("E1", 1), ("E2", 1)])
                    self.assertEqual(self.ok(self.owner, "index_key_rotate", request_id=request)["state"], "pending")
                    self.build(tier="E2")
                    self.assertEqual(self.catalog_versions(), [("E1", 2), ("E2", 2)])
                    self.assertEqual(self.ok(self.owner, "index_key_rotate", request_id=request),
                                     {"key_version": 2, "state": "published"})
                    self.inst.committer.internal(keys.destroy_retired)
                    self.assertEqual(self.versions(), [(1, "retired"), (2, "live")])
                finally:
                    continue_search.set()
                envelope, answer, _ = result.result(15)
                self.assertIsNone(envelope["error"])
                self.assertIn(revision, answer["groups"]["exact"])
        with reads.read_snapshot(self.core_dsn) as conn:
            cut = index.Snapshot(conn, self.tenant, self.scope)
            for predicate in (lexical.Term(term), lexical.Structural("url", "https://example.invalid/rotated")):
                compiled = cut.compile(predicate, "en")
                self.assertIn((revision, 0), self.jobs.evaluate(cut, compiled).matches)
            actual, = self.sql(
                "SELECT key_id,wrapped_key,scope_key_ref FROM canonical.key_inventory WHERE subject_ref=%s"
                " AND key_kind='scope_index' AND key_version=2", (self.scope,))
            identity, wrapped, ref = actual
            key = self.inst.kms.unwrap(ref, bytes(wrapped), crypto.wrap_context(self.tenant, identity, 2, self.scope))
            segment, = cut.segments
            self.assertEqual(index.key_check(key, self.tenant, self.scope, 2, "E1"), cut.ready[1])
            self.assertTrue(index.decode(self.tenant, segment, index.POSTINGS, key,
                                         index.body(conn, self.tenant, segment)[0]))
        self.assertEqual(self.sql("SELECT index_key_version, identifier_hmac <> %s FROM canonical.key_registry_entry",
                                  (old_registry,)), [(2, True)])
        second = self.create(key={"system": "fixture", "identifier": "rotation"})
        self.assertEqual(registry["key_id"], second["key_id"])


    def crash_cutover(self):
        point = "index_rotation.mid_publish"
        entered = Event()
        failpoints = delivery.Failpoints({point: "hold"}, log=lambda _: entered.set())
        with patch.object(self.inst, "failpoints", failpoints), ThreadPoolExecutor(max_workers=1) as go:
            pending = go.submit(self.build, tier="E2")
            try:
                self.assertTrue(entered.wait(8))
                pid = self.inst.committer._conn.info.backend_pid
                self.assertEqual(self.sql("SELECT pg_terminate_backend(%s, 5000)", (pid,)), [(True,)])
            finally:
                failpoints.release(point)
            with self.assertRaises(psycopg.OperationalError):
                pending.result(10)


class Retirement(_SearchCase):
    versions = Rotation.versions

    def test_ENC1_index_retirement_waits_for_last_backup(self):
        self.put(word())
        self.build()
        a = self.build(tier="A")
        with patch.object(overview, "SCAN_SECONDS", 1):
            self.send(self.mcp, "get_overview", level="L1")
        location = Path(self.root) / "retirement-target"
        location.mkdir(mode=0o700)
        offer = backup.offer_kit(self.inst.kms, self.tenant)
        offer.activate(self.inst.logged, owner=self.ids["owner"], typed_code=offer.code,
                       targets=[{"target_id": new_id(), "class": "local", "policy": "single",
                                 "locator": {"path": str(location)}}])
        self.assertEqual([row["state"] for row in self.inst.archives.run()], ["current"])
        backup_id = new_id()

        def register(txn):
            txn.conn.execute("INSERT INTO canonical.backup_inventory"
                             " (tenant_id,backup_id,kind,covered_positions,location,state,rotation_due,commit_position,committed_at)"
                             " VALUES (%s,%s,'base',int8range(1,%s,'[]'),'local','current',%s,%s,%s)",
                             (self.tenant, backup_id, txn.position, txn.committed_at, txn.position, txn.committed_at))

        self.inst.committer.internal(register)
        self.ok(self.owner, "index_key_rotate", request_id=new_id())
        self.build()
        self.build(tier="E2")
        self.build(tier="A")
        self.inst.purge._retire()
        self.assertEqual(self.versions(), [(1, "retired"), (2, "live")])
        self.assertEqual(self.sql("SELECT state FROM canonical.key_inventory WHERE subject_ref=%s", (a.identity,)),
                         [("retired",)])
        self.assertEqual([row["state"] for row in self.inst.archives.run()], ["current"])
        self.inst.purge._retire()
        self.assertEqual(self.versions(), [(1, "retired"), (2, "live")])
        self.sql("UPDATE canonical.backup_inventory SET exit_basis='verified_removal' WHERE backup_id=%s",
                 (backup_id,))
        self.inst.purge._retire()
        self.assertEqual(self.versions(), [(1, "destroyed"), (2, "live")])
        self.assertEqual(self.sql("SELECT state FROM canonical.key_inventory WHERE subject_ref=%s", (a.identity,)),
                         [("destroyed",)])
        self.assertEqual(self.sql(
            "SELECT key_version,state FROM canonical.key_inventory WHERE subject_ref=%s AND key_kind='scope_hub'"
            " ORDER BY key_version", (self.scope,)), [(1, "destroyed"), (2, "live")])


class DecryptedSegments(_SearchCase):
    def fixture(self):
        term = word()
        revision = self.put(f"{term} rotation vector")
        self.build()
        builder = self.builder()

        def identify(unit, prior):
            subject = unit or prior or builder.client.connection.index_job.segment.identity
            row, = self.sql("SELECT key_kind,key_id,key_version FROM canonical.key_inventory"
                            " WHERE tenant_id=%s AND subject_ref=%s AND state='live'", (self.tenant, subject))
            return row

        observe = key_cache_build.observe_worker(builder, identify)
        observed = []
        payload = lexical.payload

        def read(*args):
            observed.extend(observe())
            return payload(*args)

        with patch.object(lexical, "payload", read):
            segment = builder.build(self.scope, "rebuild", tier="A")
        self.assertEqual({row["kind"] for row in observed}, {"segment", "unit_data"})
        self.assertTrue(all(set(row) == {"kind", "key_id", "version", "unwrapped_at"} for row in observed))
        self.assertFalse(observe())
        return term, revision, segment

    def test_ENC1_cache_hit_expiry_late_decryption_and_shutdown(self):
        term, revision, segment = self.fixture()
        now = [100.0]
        cache = self.jobs.segment_cache
        key_cache = self.inst.committer.key_cache
        with patch.object(cache, "clock", lambda: now[0]), patch.object(key_cache, "clock", lambda: now[0]), \
                patch.object(self.jobs, "clock", lambda: now[0]):
            def search():
                envelope, result, _ = self.search(query_text=term, page_size=1)
                self.assertIsNone(envelope["error"])
                self.assertIn(revision, result["groups"]["exact"])
                return result

            first = search()
            self.assertGreater(first["plan"]["timing"]["segments_decrypted_on_demand"], 0)
            initial = key_cache_build.segments(cache)
            self.assertIn(segment.identity, {x["segment_id"] for x in initial})
            now[0] = 159.99
            hot = search()
            self.assertNotIn("timing", hot["plan"])
            self.assertEqual(key_cache_build.segments(cache), initial)
            self.assertEqual(first["groups"], hot["groups"])
            self.assertEqual(first["coverage"]["execution"]["similarity"], hot["coverage"]["execution"]["similarity"])
            now[0] = 160.0
            with patch.object(self.inst.kms, "unwrap", side_effect=crypto.KmsUnavailable):
                with reads.read_snapshot(self.core_dsn) as conn:
                    with self.assertRaisesRegex(UpmsError, "payload_unavailable"):
                        rows = next(similarity.published_vectors(conn, self.jobs, self.scope, embedding.SERVED,
                                                                  lambda _: True))[2]
                        next(rows)
                self.assertEqual(key_cache_build.segments(cache), [])
            original = similarity.vectors

            def expired(*args):
                yield from original(*args)
                now[0] += 60.0

            with patch.object(similarity, "vectors", expired):
                late = search()
            self.assertEqual(late["coverage"]["execution"]["similarity"]["status"], "partial")
            self.assertEqual(key_cache_build.segments(cache), [])
            self.assertIn("timing", search()["plan"])
            self.assertTrue(key_cache_build.segments(cache))
        self.inst.close()
        self.assertEqual(key_cache_build.segments(cache), [])
        self.assertFalse(key_cache._entries)


class Barrier(_SearchCase):
    def test_ENC1_selective_barrier_removes_resident_copy_and_derived_key(self):
        first = self.put("First eligible vector.")
        self.build()
        affected = self.build(tier="A")
        second = self.put("Second eligible vector.")
        self.build(mode="append")
        unaffected = self.build(mode="append", tier="A")
        self.assertTrue({first, second} <= {locator.revision for locator, _ in self.rows(embedding.SERVED)})
        cache = self.jobs.segment_cache
        self.assertEqual({x["segment_id"] for x in key_cache_build.segments(cache)},
                         {affected.identity, unaffected.identity})
        self.drop([first])
        self.assertEqual({x["segment_id"] for x in key_cache_build.segments(cache)}, {unaffected.identity})
        kinds = {(identity, version): kind for identity, version, kind in self.sql(
            "SELECT key_id,key_version,key_kind FROM canonical.key_inventory WHERE tenant_id=%s", (self.tenant,))}
        observed = key_cache_build.snapshot(self.inst.committer.key_cache, kinds)
        self.assertNotIn(affected.identity, {x["key_id"] for x in observed})
        self.assertFalse(any(x["kind"] == "scope_index" for x in observed))
        self.assertEqual({locator.revision for locator, _ in self.rows(embedding.SERVED)}, {second})

        def failed_barrier(txn):
            release.fence(txn, [self.scope])
            raise RuntimeError("fixture transaction abort")

        with self.assertRaisesRegex(RuntimeError, "fixture transaction abort"):
            self.inst.committer.internal(failed_barrier)
        self.assertFalse(key_cache_build.segments(cache))
        envelope, answer, _ = self.search(query_text="second", consequence_class="explanation")
        self.assertIsNone(envelope["error"])
        self.assertEqual(answer["groups"]["exact"], [second])
        self.assertEqual({entry["segment_id"] for entry in key_cache_build.segments(cache)}, {unaffected.identity})


class HubKeys(_SearchCase):
    def hub_versions(self):
        return self.sql("SELECT key_version,state FROM canonical.key_inventory"
                        " WHERE subject_ref=%s AND key_kind='scope_hub' ORDER BY key_version", (self.scope,))

    def test_ENC1_hub_lines_rekey_before_retirement_and_scope_barrier_drops_keys(self):
        revision = self.put("A source for the hub.")
        self.put("A second surviving source.")
        self.build()
        self.build(tier="E2")

        def read():
            reply = self.send(self.mcp, "get_overview", level="L1")
            self.assertIsNone(self.envelope(reply)["error"])
            return json.loads(reply["result"])["lines"]

        with patch.object(overview, "SCAN_SECONDS", 1):
            before = read()
            self.assertTrue(before)
            self.assertEqual(self.hub_versions(), [(1, "live")])
            initial = self.sql("SELECT handle, body_digest, sealed FROM serving.hub_line ORDER BY handle")
            self.assertTrue(initial)
            self.assertEqual(read(), before)
            self.ok(self.owner, "index_key_rotate", request_id=new_id())
            self.build()
            self.assertEqual(self.hub_versions(), [(1, "live")])
            self.assertEqual(self.sql("SELECT DISTINCT key_version FROM serving.hub_line"), [(1,)])
            self.build(tier="E2")
            self.assertEqual(self.hub_versions(), [(1, "retired"), (2, "live")])
            self.assertEqual(self.sql("SELECT DISTINCT key_version FROM serving.hub_line"), [(2,)])
            after = self.sql("SELECT handle,body_digest,sealed FROM serving.hub_line ORDER BY handle")
            self.assertEqual([r[:2] for r in after], [r[:2] for r in initial])
            self.assertTrue(all(first[2] != second[2] for first, second in zip(initial, after)))
            self.assertEqual(read(), before)
        self.assert_ttl()
        rows = self.sql("SELECT key_id,key_version,key_kind,wrapped_key,scope_key_ref,subject_ref"
                        " FROM canonical.key_inventory WHERE tenant_id=%s AND octet_length(wrapped_key)>0",
                        (self.tenant,))
        kinds = {(row[0], row[1]): row[2] for row in rows}
        cache = self.inst.committer.key_cache
        observed = key_cache_build.daemon_snapshot(self.inst)
        self.assertEqual(set(observed), {"keys", "segments"})
        inventory = observed["keys"]
        keys_seen = {(r["kind"], r["version"]) for r in inventory}
        self.assertIn(("scope_hub", 2), keys_seen)
        wire = json.dumps(observed).encode()
        for identity, version, kind, wrapped, wrapper, subject in rows:
            key = self.inst.kms.unwrap(wrapper, bytes(wrapped), crypto.wrap_context(self.tenant, identity, version, subject))
            for encoding in (key, key.hex().encode(), base64.b64encode(key)):
                self.assertNotIn(encoding, wire)
        self.drop([revision])
        self.assertEqual(self.sql("SELECT count(*) FROM serving.hub_line"), [(0,)])
        self.assertFalse(any(r["kind"] in ("scope_index", "scope_hub") for r in key_cache_build.snapshot(cache, kinds)))

    def assert_ttl(self):
        from upms import hub_storage
        from upms.index_jobs import _key_row

        now = [100.0]
        committer = self.inst.committer
        committer.key_cache.drop_subject(self.scope)
        with patch.object(committer.key_cache, "clock", lambda: now[0]), \
                patch.object(self.jobs, "clock", lambda: now[0]), reads.read_snapshot(self.core_dsn) as conn:
            def leases():
                return (self.jobs.index_key(conn, self.scope, 2),
                        hub_storage._lease(committer, _key_row(conn, self.tenant, "scope_hub", self.scope),
                                           self.scope))

            self.assertEqual([lease.deadline for lease in leases()], [160.0, 160.0])
            now[0] = 159.0
            self.assertEqual([lease.deadline for lease in leases()], [160.0, 160.0])
            now[0] = 160.0
            with patch.object(self.inst.kms, "unwrap", side_effect=crypto.KmsUnavailable):
                with self.assertRaisesRegex(UpmsError, "payload_unavailable"):
                    self.jobs.index_key(conn, self.scope, 2)
                row = _key_row(conn, self.tenant, "scope_hub", self.scope)
                with self.assertRaisesRegex(UpmsError, "payload_unavailable"):
                    hub_storage._lease(committer, row, self.scope)
            self.assertEqual([lease.deadline for lease in leases()], [220.0, 220.0])
        committer.key_cache.drop_subject(self.scope)
        with reads.read_snapshot(self.core_dsn) as conn:
            self.jobs.index_key(conn, self.scope, 2)
            hub_storage._lease(committer, _key_row(conn, self.tenant, "scope_hub", self.scope), self.scope)
