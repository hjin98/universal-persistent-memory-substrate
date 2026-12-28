"""ENC-1 rotation and decrypted cache branches at the serving owners."""
import base64
import json
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path
from threading import Event, current_thread
from types import SimpleNamespace
from unittest.mock import Mock, patch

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
            with self.assertRaises(UpmsError) as told:          # the database's own outage (Amendment 26, part C)
                pending.result(10)
            self.assertEqual(told.exception.to_dict(), {"error": "payload_unavailable", "reason": "database"})


class RotationWithAHole(_SearchCase):
    """D4 §9.6: a rotation is a rebuild of both exact tiers (§9.5), so it follows the rule of a rebuild for a text that
    cannot be read (F-CE-02): what fails for good beside readable texts stays in the delta, and is reported (§9.3)."""
    versions, catalog_versions = Rotation.versions, Rotation.catalog_versions

    def round(self, *modes):
        """What the scheduler offers of these modes in the two exact tiers, with every pause over. The least tried is first."""
        self.sql("UPDATE serving.index_retry SET retry_at = to_timestamp(attempts)")
        for job in [job for tier in ("E1", "E2") for job in self.jobs.schedule(tier=tier) if job["mode"] in modes]:
            self.builder().run_scheduled(**job)

    def waiting(self):
        with reads.read_snapshot(self.core_dsn) as conn:
            return {tier: self.jobs.unprocessed_spans(conn, tier) for tier in ("E1", "E2")}

    def rotate(self):
        request = new_id()
        self.assertEqual(self.ok(self.owner, "index_key_rotate", request_id=request)["state"], "pending")
        return lambda: self.ok(self.owner, "index_key_rotate", request_id=request)["state"]

    def test_p84_a_rotation_ends_beside_a_lost_text_and_a_repair_brings_the_text_back(self):
        kept, term = self.put(f"{word()} stays readable"), word()
        lost = self.put(f"{term} loses its file")
        for tier in ("E1", "E2"):
            self.build(tier=tier)
        file = Path(self.inst.store.objects) / lost[:2] / lost
        aside = Path(self.root) / "lost-payload"
        file.rename(aside)
        state = self.rotate()
        self.round("rebuild")                   # one failure proves nothing yet: the old set serves
        self.assertEqual((state(), self.catalog_versions()), ("pending", [("E1", 1), ("E2", 1)]))
        for _ in range(3):
            self.round("rebuild")
        self.assertEqual((state(), self.catalog_versions()), ("published", [("E1", 2), ("E2", 2)]))
        # The text is reported as not evaluated, and still waits with its reason.
        self.assertEqual(self.waiting(), {"E1": 1, "E2": 1})
        _, answer, _ = self.search(query_text=word())
        self.assertIsNone(answer["absence"])
        shown = answer["coverage"]["processing"]["unprocessed"]["indexing"]
        self.assertEqual((shown["total"], shown["spans"]), (1, [[lost, 0]]))
        self.assertEqual(self.sql("SELECT tier, revision_id, reason FROM serving.index_retry ORDER BY tier"),
                         [("E1", lost, "payload_integrity"), ("E2", lost, "payload_integrity")])
        # Nothing needs the old key any more, the repaired text included.
        self.inst.projection.run()
        self.inst.purge._retire()
        self.assertEqual(self.versions(), [(1, "destroyed"), (2, "live")])
        self.put("later text")
        self.round("append")
        self.assertEqual(self.waiting(), {"E1": 1, "E2": 1})
        aside.rename(file)
        self.round("append")
        self.assertEqual(self.waiting(), {"E1": 0, "E2": 0})
        _, answer, _ = self.search(query_text=term)
        self.assertEqual(answer["groups"]["exact"], [lost])
        parts = "SELECT count(*) FROM canonical.segment WHERE tier = 'E1' AND state = 'published'"
        before, = self.sql(parts)
        self.assertTrue(self.build("merge"))
        self.assertLess(self.sql(parts), [before])
        self.assertEqual(self.rotate()(), "pending")            # and the next rotation is taken
        self.assertIn(kept, {ref for part in self.snap().segments for ref in part.span_ranges})

    def test_p84_an_outage_is_no_hole_of_a_rotation(self):
        """What is only shut for a time stays with the old set, and the rotation ends without a hole after it."""
        for _ in range(3):
            self.put(f"{word()} is shut for a time")
        for tier in ("E1", "E2"):
            self.build(tier=tier)
        old = self.catalog_versions()
        with patch.object(self.jobs, "batch_spans", 1):
            state = self.rotate()
            self.round("rebuild")               # one text of each tier is staged
            shut = UpmsError("payload_unavailable", reason="payload_integrity")
            with patch.object(lexical, "payload", side_effect=shut):
                for _ in range(6):
                    self.round("rebuild")
                    self.assertEqual((state(), self.catalog_versions()), ("pending", old))
            # Even repeated failures cannot qualify while the same-scope peer is unreadable at the switch.
            self.assertEqual(self.sql("SELECT tier, max(attempts) >= 2 FROM serving.index_retry"
                                      " GROUP BY tier ORDER BY tier"), [("E1", True), ("E2", True)])
            for _ in range(10):
                self.round("rebuild")
        self.assertEqual((state(), self.catalog_versions()),
                         ("published", [(tier, version + 1) for tier, version in old]))
        self.assertEqual(self.waiting(), {"E1": 0, "E2": 0})


class Retirement(_SearchCase):
    versions = Rotation.versions

    def test_ENC1_index_retirement_waits_for_last_backup(self):
        self.put(word())
        self.build()
        a = self.build(tier="A")
        self.inst.projection.run()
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
        self.assertEqual(self.sql(
            "SELECT key_kind,octet_length(wrapped_key),wrapped_removed_position IS NOT NULL"
            " FROM canonical.key_inventory WHERE tenant_id=%s AND state='retired' ORDER BY key_kind",
            (self.tenant,)), [("scope_hub", 0, True), ("scope_index", 0, True), ("segment", 0, True)])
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
            now[0] = 144.99                          # 15 s are left: the copy is taken as it is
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
                envelope, late, _ = self.search(query_text=term, page_size=1)
            # What it found before then is no answer either: it was not finished in its time (Amendment 15, U7).
            self.assertEqual((envelope["error"], late), ({"error": "payload_unavailable", "reason": "key_deadline"}, None))
            self.assertEqual(key_cache_build.segments(cache), [])
            self.assertIn("timing", search()["plan"])
            self.assertTrue(key_cache_build.segments(cache))
        self.inst.close()
        self.assertEqual(key_cache_build.segments(cache), [])
        self.assertFalse(key_cache._entries)


class LanguageTag(_SearchCase):
    def test_p77_a_language_tag_leaves_the_copy_and_the_key_of_the_vectors(self):
        """D4 §12.3: vectors do not depend on the tag, so they stay. The copy of a removal's part goes."""
        target = self.put("Synthetic vector.")
        self.build()
        segment, cache = self.build(tier="A"), self.jobs.segment_cache
        resident = lambda: segment.identity in {entry["segment_id"] for entry in key_cache_build.segments(cache)}
        unwrap, opened = self.inst.kms.unwrap, []

        def vectors():
            with reads.read_snapshot(self.core_dsn) as conn, self.inst.committer.key_cache.attempt():
                part, = similarity.published_vectors(conn, self.jobs, self.scope, embedding.SERVED, lambda _: True)
                return {locator.revision for locator, _ in part[2]}

        self.assertEqual(vectors(), {target})
        self.assertTrue(resident())
        self.applied("correct", target, conn=self.owner, language_tag={"span": 0, "tag": "de"})
        self.assertTrue(resident())
        with patch.object(self.inst.kms, "unwrap", lambda *args: opened.append(args[2]) or unwrap(*args)):
            self.assertEqual(vectors(), {target})
        self.assertEqual([context for context in opened if segment.identity.encode() in context], [])
        self.applied("correct", target, conn=self.owner, retraction=True)
        self.assertFalse(resident())


class CopiesThatEnd(_SearchCase):                     # its own store: it adds records that others would find
    def setUp(self):
        super().setUp()
        for number in range(3):
            self.put(f"Synthetic vector {number}.")
        self.build()
        self.segment = self.build(tier="A")

    def scan(self, *, at=None, event=lambda: crypto.KEY_CACHE_SECONDS, start=100.0, unwrap=None, begun=None):
        """One scan at ``start`` in an attempt of its own. At the reading ``at`` of the clock comes an event, by default
        the end of its time: what was read before and after it, the unwraps, the failure if any, the readings, and
        those at the first row. The attempt may have ``begun`` before."""
        cache, native = self.jobs.segment_cache, unwrap or self.inst.kms.unwrap
        looks, ready, now, failure = 0, None, start, None
        before, after, unwraps, timing = [], [], [], Counter()

        def clock():
            nonlocal looks, now
            looks += 1
            if looks == at:
                now += event()
            return now

        def unwrapped(*args):
            unwraps.append(now)
            return native(*args)

        keys = self.inst.committer.key_cache
        with (patch.object(cache, "clock", clock), patch.object(self.jobs, "clock", clock), patch.object(keys, "clock", clock),
              patch.object(self.inst.kms, "unwrap", unwrapped), reads.read_snapshot(self.core_dsn) as conn,
              keys.attempt() as attempt):
            attempt.started = begun or attempt.started
            (part, reason, rows), = similarity.published_vectors(
                conn, self.jobs, self.scope, embedding.SERVED, lambda _: True, timing=timing)
            self.assertEqual((part.identity, reason), (self.segment.identity, None))
            looks = 0
            try:
                for locator, vector in rows:
                    ready = ready or looks
                    (before if at is None or looks < at else after).append((locator, vector.tobytes()))
            except UpmsError as error:
                failure = error.fields["reason"]
        return SimpleNamespace(before=before, after=after, unwraps=unwraps, failure=failure, looks=looks, ready=ready,
                               decrypted=timing["segments_decrypted_on_demand"])

    def fresh(self, **options):
        self.jobs.segment_cache.barrier(self.scope, 0)          # no resident copy: each scan starts alike
        self.inst.committer.key_cache.drop_subject(self.segment.identity)
        return self.scan(**options)

    def test_ENC1_a_copy_that_ends_during_a_scan_ends_the_scan(self):
        """D4 §15 (Amendment 15): the scan is one attempt, and no second copy renews it. The clock passes the end at
        each of its readings in turn."""
        whole = self.fresh()
        self.assertEqual((len({locator.revision for locator, _ in whole.before}), whole.failure), (3, None))
        rows, cache = whole.before, self.jobs.segment_cache
        self.assertGreaterEqual(whole.looks - whole.ready, len(rows))
        for at in range(whole.ready + 1, whole.looks + 1):      # the readings after the copy was made
            with self.subTest(ends_at=at, of=whole.looks):
                found = self.fresh(at=at)
                self.assertEqual((found.before, found.after), (rows[:len(found.before)], []))
                self.assertEqual((len(found.unwraps), found.decrypted), (1, 1))
                self.assertIn(found.failure, ("key", "key_deadline") if len(found.before) < len(rows) else (None,))
        for at, limit in product(range(whole.ready + 1, whole.looks + 1), (cache.limit, 0)):
            with self.subTest(barrier_at=at, of=whole.looks, resident=limit > 0), patch.object(cache, "limit", limit):
                # A barrier holds from the next row on, for a copy that the cache did not keep too. The row that is
                # being read was authorized before it.
                found = self.fresh(at=at, event=lambda: cache.barrier(self.scope, 1 << 40) or 0)
                cache._epochs[self.scope] = 0
                given = found.before + found.after
                self.assertEqual((given, len(found.unwraps)), (rows[:len(given)], 1))
                self.assertLessEqual(len(found.after), 1)
                self.assertEqual(found.failure, "key" if len(given) < len(rows) else None)

    def test_p78_a_scan_of_a_copy_that_is_there_depends_on_its_segment(self):
        """D4 §15 (Amendment 21): a removal that withdraws the segment concerns also the work that opened nothing."""
        self.fresh()
        with self.inst.committer.key_cache.attempt() as attempt:
            self.assertEqual(self.scan().decrypted, 0)
            self.assertIn(self.segment.identity, attempt.used)

    def test_p55b_a_scan_does_not_begin_with_a_copy_near_its_end_while_the_kms_answers(self):
        """KMS-1 and core §14.2. With 15 s left the copy is taken as it is."""
        rows, down = self.fresh().before, Mock(side_effect=crypto.KmsUnavailable)
        for start, unwrap, asked, decrypted in ((145.0, None, 0, 0), (145.1, down, 1, 0), (145.1, None, 1, 1)):
            with self.subTest(start=start, down=unwrap is down):
                found = self.scan(start=start, unwrap=unwrap)
                self.assertEqual((found.before, found.failure), (rows, None))
                self.assertEqual((len(found.unwraps), found.decrypted), (asked, decrypted))
        self.assertEqual(key_cache_build.segments(self.jobs.segment_cache)[0]["unwrapped_at"], 145.1)
        # A copy that is younger than the work does not prolong it.
        first = self.scan(start=150.0, begun=91.0)
        self.assertEqual((first.before, first.failure), (rows, None))
        found = self.scan(start=150.0, begun=91.0, at=first.ready + 1, event=lambda: 1)
        self.assertLess(len(found.before), len(rows))
        self.assertEqual((found.after, found.failure, found.unwraps), ([], "key_deadline", []))


    def test_p55d_an_older_work_scores_and_hands_over_nothing_after_its_time(self):
        """F-B64-03: the copy still has 10 s, the work that took it none. The look for the caller's rights was the wait."""
        whole = len(self.fresh(start=150.0).before)             # resident, until 210
        now, scored, pause = [195.0], [], {}

        class Query:
            def __matmul__(self, vector):
                scored.append(now[0])
                now[0] += pause.get("score", 0)
                return 0.5

        def eligible(_):
            now[0] += pause.get("eligible", 0)
            return True

        clock, keys = lambda: now[0], self.inst.committer.key_cache
        for waits, scores in (({}, whole), ({"eligible": 6}, 0), ({"score": 6}, 1)):
            with (self.subTest(waits=waits), patch.object(self.jobs.segment_cache, "clock", clock),
                  patch.object(self.jobs, "clock", clock), patch.object(keys, "clock", clock),
                  reads.read_snapshot(self.core_dsn) as conn, keys.attempt() as attempt):
                pause.clear()
                pause.update(waits)
                now[0], attempt.started = 195.0, 140.0          # until 200
                scored.clear()
                (_, _, rows), = similarity.published_vectors(conn, self.jobs, self.scope, embedding.SERVED, eligible,
                                                             query=Query())
                given, failure = [], None
                try:
                    for row in rows:
                        given.append(row)
                except UpmsError as error:
                    failure = error.fields["reason"]
                self.assertEqual((len(scored), len(given), failure),
                                 (scores, 0 if waits else whole, "key_deadline" if waits else None))


class MixedSegmentRemoval(_SearchCase):
    def test_p67_mixed_segment_refuses_old_opened_copy_and_decrypts_the_survivor(self):
        target = self.put("Cobalt vector to be withdrawn.")
        survivor = self.put("Granite vector that remains eligible.")
        self.build()
        segment = self.build(tier="A")
        self.assertEqual({loc.revision for loc, _ in self.rows(embedding.SERVED)}, {target, survivor})
        cache = self.jobs.segment_cache
        (resident,) = key_cache_build.segments(cache)
        self.assertEqual(resident["segment_id"], segment.identity)

        with patch.object(similarity, "decrypt_copy", side_effect=AssertionError("expected a cache hit")):
            self.assertEqual({loc.revision for loc, _ in self.rows(embedding.SERVED)}, {target, survivor})
        self.drop([target])
        self.assertEqual(key_cache_build.segments(cache), [])
        decrypt = similarity.decrypt_copy
        with patch.object(similarity, "decrypt_copy", wraps=decrypt) as fresh:
            self.assertEqual({loc.revision for loc, _ in self.rows(embedding.SERVED)}, {survivor})
            fresh.assert_called_once()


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
        with reads.read_snapshot(self.core_dsn) as conn:
            for segment in (affected, unaffected):
                self.jobs.segment_key(conn, segment)            # both keys are resident before the barrier
        self.drop([first])
        self.assertEqual({x["segment_id"] for x in key_cache_build.segments(cache)}, {unaffected.identity})
        kinds = {(identity, version): kind for identity, version, kind in self.sql(
            "SELECT key_id,key_version,key_kind FROM canonical.key_inventory WHERE tenant_id=%s", (self.tenant,))}
        observed = key_cache_build.snapshot(self.inst.committer.key_cache, kinds)
        self.assertNotIn(affected.identity, {x["key_id"] for x in observed})
        self.assertFalse(any(x["kind"] == "scope_index" for x in observed))
        self.assertEqual({locator.revision for locator, _ in self.rows(embedding.SERVED)}, {second})

        def resident():
            return {x["key_id"] for x in key_cache_build.snapshot(self.inst.committer.key_cache, kinds)}

        self.assertEqual({affected.identity, unaffected.identity} & resident(), {unaffected.identity})

        def failed_barrier(txn):
            release.fence(txn, [self.scope])
            raise RuntimeError("fixture transaction abort")

        with self.assertRaisesRegex(RuntimeError, "fixture transaction abort"):
            self.inst.committer.internal(failed_barrier)
        self.assertFalse(key_cache_build.segments(cache))
        self.assertNotIn(unaffected.identity, resident())       # its key went with its plaintext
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
        self.inst.projection.run()

        def read():
            reply = self.send(self.mcp, "get_overview", level="L1", detail="excerpt")
            self.assertIsNone(self.envelope(reply)["error"])
            return json.loads(reply["result"])["lines"]

        with patch.object(overview, "SCAN_SECONDS", 1):
            before = read()
            self.assertTrue(before)
            self.assertEqual(self.hub_versions(), [(1, "live")])
            initial = self.sql("SELECT handle, sealed FROM serving.hub_line ORDER BY handle")
            self.assertTrue(initial)
            self.assertEqual(read(), before)
            self.ok(self.owner, "index_key_rotate", request_id=new_id())
            self.build()
            self.assertEqual(self.hub_versions(), [(1, "live")])
            self.assertEqual(self.sql("SELECT DISTINCT key_version FROM serving.hub_line"), [(1,)])
            self.build(tier="E2")
            self.assertEqual(self.hub_versions(), [(1, "retired"), (2, "live")])
            self.assertEqual(self.sql("SELECT DISTINCT key_version FROM serving.hub_line"), [(2,)])
            after = self.sql("SELECT handle,sealed FROM serving.hub_line ORDER BY handle")
            self.assertTrue([r[0] for r in after] == [r[0] for r in initial])
            self.assertTrue(all(first[1] != second[1] for first, second in zip(initial, after)))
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
        self.assertEqual(self.sql("SELECT count(*) FROM serving.hub_line"), [(1,)])
        self.assertFalse(self.sql("SELECT 1 FROM serving.hub_line WHERE handle=%s", (revision,)))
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
            now[0] = 145.0
            self.assertEqual([lease.deadline for lease in leases()], [160.0, 160.0])
            now[0] = 159.0                                      # near its end a key serves only without the KMS
            with patch.object(self.inst.kms, "unwrap", side_effect=crypto.KmsUnavailable):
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


class HubProjectionReview(_SearchCase):
    def overview_lines(self, **args):
        with patch.object(overview, "SCAN_SECONDS", 1):
            reply = self.send(self.mcp, "get_overview", level="L1", **args)
        self.assertIsNone(self.envelope(reply)["error"])
        return json.loads(reply["result"])["lines"]

    def test_F16C7_01_hub_custody_has_no_samples_and_rewrites_heap(self):
        from upms import replica_backup

        revision = self.put("A synthetic custody fixture.")
        self.put("One source remains for the overview.")
        self.inst.projection.run()
        self.overview_lines(detail="excerpt")
        self.assertTrue(self.sql("SELECT 1 FROM serving.hub_line LIMIT 1"))
        repository = replica_backup.Repository(root=Path(self.root), spool_dir=Path(self.root),
                                               replication_dsn=None)
        repository._retry_rewrite = self.inst.committer.internal(repository._physical_rewrite)
        self.assertIsNotNone(repository._retry_rewrite)
        self.sql("ANALYZE serving.hub_line")
        self.drop([revision])
        self.assertFalse(self.sql("SELECT 1 FROM pg_statistic s JOIN pg_attribute a"
                                  " ON (a.attrelid,a.attnum)=(s.starelid,s.staattnum)"
                                  " WHERE a.attrelid='serving.hub_line'::regclass AND a.attname='sealed'"))
        query = "SELECT pg_relation_filenode('serving.hub_line')"
        before = self.sql(query)
        # A rewrite that meets another session, such as autovacuum, gives way; the product tries again.
        deadline, position = time.monotonic() + 30, None
        while position is None and time.monotonic() < deadline:
            position = self.inst.committer.internal(repository._physical_rewrite)
            if position is None:
                time.sleep(0.2)
        self.assertIsNotNone(position, "no rewrite in 30 s")
        self.assertGreater(position, repository._retry_rewrite)
        self.assertNotEqual(self.sql(query), before)
        self.assertEqual(self.sql("SELECT count(*) FROM upms_meta.key_inventory_rewrite"
                                  " WHERE tenant_id=%s AND commit_position=%s", (self.tenant, position)), [(1,)])
        [(definition,)] = self.sql("SELECT pg_get_functiondef('upms_meta.rewrite_key_inventory()'::regprocedure)")
        certificate = definition.partition("WHERE relfrozenxid <> own::xid AND oid IN (")[2]
        self.assertIn("'serving.hub_line'::regclass", certificate)

    def test_F16C7_02_hub_projection_is_built_before_and_independent_of_delivery(self):
        self.put("The projected line precedes delivery.")
        self.inst.projection.run()
        snapshot = "SELECT handle,sealed FROM serving.hub_line ORDER BY handle"
        before = self.sql(snapshot)
        self.assertTrue(bool(before))
        self.assertTrue(self.overview_lines(detail="index"))
        self.assertTrue(self.overview_lines(detail="excerpt"))
        self.assertTrue(self.sql(snapshot) == before)

    def test_F16C7_03_overview_degrades_only_the_unavailable_payload(self):
        pending = self.put("One unavailable source.")
        kept = self.put("A surviving source.")
        self.inst.projection.run()
        self.assertTrue(self.overview_lines(detail="excerpt"))
        cache = self.inst.committer.key_cache
        cache.drop_subject(self.scope)
        cache.drop_subject(pending)
        with patch.object(self.inst.kms, "unwrap", side_effect=crypto.KmsUnavailable):
            lines = self.overview_lines(detail="excerpt")
        by_source = {line["sources"][0]["revision_id"]: line for line in lines
                     if line.get("kind") == "direct_entry" and line.get("sources")}
        self.assertEqual(by_source.get(pending, {}).get("availability"), "payload_unavailable")
        self.assertTrue("excerpt" in by_source.get(kept, {}))


    def test_F16C7_06_daemon_observer_reports_uninventoried_and_expired(self):
        cache = self.inst.committer.key_cache
        now = [10.0]
        identity = new_id()
        with patch.object(cache, "clock", lambda: now[0]):
            cache.get(identity, 1, self.scope, lambda: bytes(32))
            now[0] = 70.0
            observed, = [item for item in key_cache_build.daemon_snapshot(self.inst)["keys"]
                         if item["key_id"] == identity]
            self.assertEqual(observed["unwrapped_at"], 10.0)
            self.assertEqual(observed["kind"], "unknown")
        cache.drop_subject(self.scope)


class RefreshReview(_SearchCase):
    def test_F16C7_05_refresh_unwraps_anew_without_renewing_recency(self):
        term = word()
        self.put(f"{term} synthetic vector.")
        self.build()
        segment = self.build(tier="A")
        jobs = self.jobs
        cache = jobs.segment_cache
        now = [100.0]

        def read():
            env, answer, _ = self.search(query_text=term, consequence_class="explanation")
            self.assertIsNone(env["error"])
            return answer["plan"].get("timing")

        with patch.object(jobs, "clock", lambda: now[0]), patch.object(cache, "clock", lambda: now[0]),                 patch.object(self.inst.committer.key_cache, "clock", lambda: now[0]):
            self.assertTrue(read())
            before, = key_cache_build.segments(cache)
            self.assertEqual(before["unwrapped_at"], 100.0)
            now[0] = 144.0                      # in time for the search that would not take the old copy (P55)
            with patch.object(self.inst.kms, "unwrap", side_effect=crypto.KmsUnavailable):
                self.assertEqual(jobs.refresh_segments(), 0)
            self.assertTrue(key_cache_build.segments(cache) == [before])
            self.assertEqual(jobs.refresh_segments(), 1)
            refreshed, = key_cache_build.segments(cache)
            self.assertEqual(refreshed["unwrapped_at"], 144.0)
            self.assertEqual(cache._entries[segment.identity].last_used, 100.0)
            now[0] = 161.0
            self.assertIsNone(read())
            for at in range(200, 761, 56):
                now[0] = at
                self.assertEqual(jobs.refresh_segments(), 1)
            now[0] = 772
            self.assertEqual(jobs.refresh_segments(), 0)


class MVCCReview(_SearchCase):
    def test_F16C7_07_old_snapshot_holds_derived_destruction_without_a_backup(self):
        self.put("An incumbent catalog entry.")
        self.build()
        with reads.read_snapshot(self.core_dsn) as old:
            snapshot = index.Snapshot(old, self.tenant, self.scope)
            self.assertEqual(snapshot.ready[0], 1)
            self.ok(self.owner, "index_key_rotate", request_id=new_id())
            self.build()
            self.build(tier="E2")
            self.inst.purge._retire()
            self.assertEqual(self.sql(
                "SELECT state,octet_length(wrapped_key) FROM canonical.key_inventory WHERE subject_ref=%s"
                " AND key_kind='scope_index' AND key_version=1", (self.scope,)), [("retired", 0)])
            self.assertTrue(self.jobs.index_key(old, self.scope, 1).use(self.jobs.clock))
        self.inst.purge._retire()
        self.assertEqual(self.sql(
            "SELECT state FROM canonical.key_inventory WHERE subject_ref=%s AND key_kind='scope_index'"
            " AND key_version=1", (self.scope,)), [("destroyed",)])


class AppendReview(_SearchCase):
    def test_rp75_the_identity_of_another_operation_is_refused(self):
        """D4 §6.2: "same request_id with a different digest returns idempotency_conflict"."""
        rows = lambda: [self.sql(f"SELECT count(*) FROM {place}")[0][0] for place in (
            "serving.e1_rebuild", "serving.e2_rebuild", "canonical.index_rotation")]
        refuse = lambda op, **args: self.assertEqual(self.call(self.owner, op, **args)["error"], "idempotency_conflict")
        written, rebuilt, rotated = new_id(), new_id(), new_id()
        self.ok(self.owner, "set_session_grant", request_id=written, session_id=new_id(), expected_revision=0, allow=[])
        self.ok(self.owner, "rebuild", request_id=rebuilt, tier="E1")
        self.ok(self.owner, "index_key_rotate", request_id=rotated)
        before = rows()
        refuse("rebuild", request_id=rebuilt, tier="E2")
        refuse("rebuild", request_id=rotated, tier="E1")
        refuse("rebuild", request_id=written, tier="E1")
        self.assertEqual(self.ok(self.owner, "rebuild", request_id=rebuilt, tier="E1")["state"], "pending")
        self.assertEqual(self.ok(self.owner, "index_key_rotate", request_id=rotated)["state"], "pending")
        self.sql("UPDATE canonical.index_rotation SET published = true")
        refuse("index_key_rotate", request_id=rebuilt)
        refuse("index_key_rotate", request_id=written)
        self.assertEqual(rows(), before)

    def test_F16C7_07_incumbent_append_requires_a_new_target_stage(self):
        self.put("The initial span.")
        self.build()
        self.build(tier="E2")
        request = new_id()
        self.ok(self.owner, "index_key_rotate", request_id=request)
        self.build()
        added = self.put("A span committed after E1 staged.")
        append = self.build(mode="append")
        self.assertEqual(append.key_version, 1)
        self.build(tier="E2")
        self.assertEqual(self.ok(self.owner, "index_key_rotate", request_id=request)["state"], "pending")
        self.build()
        with reads.read_snapshot(self.core_dsn) as conn:
            snapshot = index.Snapshot(conn, self.tenant, self.scope)
            _, delta = index.coverage(snapshot.spans, snapshot.segments)
            self.assertEqual(snapshot.ready[0], 2)
            self.assertTrue(all(span.revision != added for span in delta))


class InterleavedBarrierReview(_SearchCase):
    def test_F16C7_07_barrier_between_tiers_rejects_stale_stage(self):
        keep, gone = word(), word()
        retained = self.put(f"{keep} remains in the scope.")
        deleted = self.put(f"{gone} is removed from the scope.")
        self.build()
        self.build(tier="E2")
        request = new_id()
        self.ok(self.owner, "index_key_rotate", request_id=request)
        self.build()
        self.drop([deleted])
        self.build(tier="E2")
        self.assertEqual(self.ok(self.owner, "index_key_rotate", request_id=request)["state"], "pending")
        self.build()
        self.assertEqual(self.ok(self.owner, "index_key_rotate", request_id=request)["state"], "published")
        with reads.read_snapshot(self.core_dsn) as conn:
            from upms import analyzer

            segments = index.published(conn, self.tenant, self.scope)
            key = self.jobs.index_key(conn, self.scope, 2).use(self.jobs.clock)
            dictionaries = set()
            for segment in segments:
                _, summary, _ = index.body(conn, self.tenant, segment)
                dictionaries.update(index.decode(self.tenant, segment, index.SUMMARY, key, summary))
            for term, expected in ((keep, True), (gone, False)):
                keyed = analyzer.keyed_term(key, term, version=analyzer.VERSION, representation=analyzer.ORIGINAL)
                self.assertEqual(keyed.hex() in dictionaries, expected)
        envelope, answer, _ = self.search(query_text=keep, consequence_class="explanation")
        self.assertIsNone(envelope["error"])
        self.assertTrue(retained in answer["groups"]["exact"])
