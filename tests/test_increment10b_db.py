"""Increment 10b database branches, through the registered daemon and worker handlers."""
from __future__ import annotations

import unittest
from unittest.mock import Mock, patch

from upms import archive, config, delivery, embedding, index, lexical, reads, similarity, worker
from upms.errors import UpmsError
from upms.ids import new_id
from upms.index_jobs import APPEND, MERGE, REBUILD

from . import test_daemon
from .test_deletion import DeletionFixture
from .test_increment10b import MODEL_DIR, NO_MODEL
from .test_index import LocalIndexer


@unittest.skipUnless(MODEL_DIR, NO_MODEL)
class EmbeddingCase(DeletionFixture):
    @classmethod
    def setUpClass(cls):
        make_config = test_daemon.make_config

        def configured(*args, **kwargs):
            base = make_config(*args, **kwargs)
            raw = config.render(tenant=base.tenant, data_dir=base.data_dir, socket=base.socket,
                                pg_socket_dir=base.pg_socket_dir, pg_bin=base.pg_bin,
                                owner_dir=base.owner_dir, service_dir=base.service_dir,
                                embedding_model_dir=MODEL_DIR)
            return config.parse(raw)

        with patch.object(test_daemon, "make_config", configured):
            super().setUpClass()
        cls.addClassCleanup(cls.inst.close)
        cls.model_binding = cls.inst.committer.label_model

    def setUp(self):
        super().setUp()
        self.owner = self.connection("cli")
        self.policy(["upms.lang", embedding.PROCESSOR])
        with reads.read_snapshot(self.core_dsn) as conn:
            self.assertEqual(embedding.policy(conn, self.tenant, self.scope), 2)
        self.assertEqual(self.jobs.model_directory, MODEL_DIR)
        self.inst.failpoints = delivery.Failpoints()

    def policy(self, processors):
        prior, grant, quota = self.sql(
            "SELECT c.revision_no, c.default_session_grant, c.quota_bytes FROM canonical.scope s"
            " JOIN canonical.scope_config c ON (c.tenant_id, c.scope_id, c.revision_no)"
            " = (s.tenant_id, s.scope_id, s.config_revision) WHERE s.scope_id = %s",
            (self.scope,))[0]
        out = self.ok(self.owner, "set_scope_config", request_id=new_id(), scope_id=self.scope,
                      expected_revision=prior, eligible_processors=processors, quota_bytes=quota,
                      default_session_grant=grant)
        self.assertEqual(out["outcome"], "committed", out)

    def builder(self):
        return worker.Worker(self.tenant, self.worker_dsn, self.inst.store, LocalIndexer(self),
                             model=self.model_binding, admit_staging=True)

    def capture_text(self, text):
        reply = self.ok(self.owner, "capture_direct", request_id=new_id(), text=text,
                        input_modes=[[0, len(text.encode("utf-8")), "A"]])
        self.assertEqual(reply["outcome"], "committed", reply)
        return reply["result"]["revision_id"]

    def descriptors(self):
        with reads.read_snapshot(self.core_dsn) as conn:
            return index.published(conn, self.tenant, self.scope, "A")

    def rows(self, version, *, physical=False):
        with reads.read_snapshot(self.core_dsn) as conn:
            if physical:
                published = index.published(conn, self.tenant, self.scope, "A")
                return [(loc, vec) for seg in published if seg.version == version.identity
                        for loc, vec in similarity.vectors(
                            self.tenant, seg, similarity.segment_body(conn, self.tenant, seg),
                            self.jobs.segment_key(conn, seg), self.jobs.clock)]
            return [(loc, vec) for _, problem, rows in similarity.published_vectors(
                conn, self.jobs, self.scope, version, lambda _: True) if problem is None for loc, vec in rows]

    def rendering(self, source):
        out = self.envelope(self.ok(
            self.mcp, "add_rendering", request_id=new_id(), of_revision=source, of_span=0,
            declarations=[{"kind": "none"}],
            edits=[{"insert_at": 2, "text": " [Bob Lee]", "link_ref": source, "basis": "Author clarification"},
                   {"insert_at": len("He fixed it yesterday"), "text": " [4 November]",
                    "link_ref": source, "basis": "Author clarification"}]))
        self.assertIsNone(out["error"], out)
        return out["result"]["revision_id"]


class Manifest(EmbeddingCase):
    def test_F1_man_CH2_manifest_precedes_fields_and_sealed_storage(self):
        import numpy as np

        text = "# Recovery\nRecovery tomorrow."
        first = self.capture_text(text)
        second = self.capture_text(text)
        # Change only protected context metadata in this fixture. The model
        # receives both revisions through the same real A worker boundary.
        def change_speaker(txn):
            sealed = txn.seal(second, self.scope, "context_frame", {
                "speaker": "fixture speaker", "addressees": ["fixture addressee"],
                "task_ref": "unknown", "project_ref": "unknown", "files_in_use": "unknown",
            })
            txn.conn.execute("UPDATE canonical.context_frame SET sealed = %s WHERE revision_id = %s",
                             (sealed, second))

        self.inst.committer.internal(change_speaker)
        agent = self.own("A note from the agent.")
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['embargo'] WHERE revision_id = %s", (first,))
        self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['local-only'] WHERE revision_id = %s", (agent,))
        builder = self.builder()
        with self.assertRaises(UpmsError) as blocked:
            builder.build(self.scope, REBUILD, tier="A", embedding_version=2)
        self.assertEqual((blocked.exception.code, blocked.exception.fields["reason"]),
                         ("processor_ineligible", "embedding_restriction_tags"))
        self.assertEqual(self.sql("SELECT revision_id FROM canonical.processing"
                                  " WHERE processing_kind = 'embedding'"), [])
        # Supply the fixture's positive processor policy only. The scope,
        # attempt, model, and publication paths continue to execute.
        allowed = patch.object(embedding, "SATISFIED_TAGS", frozenset({"embargo", "local-only"}))
        allowed.start()
        self.addCleanup(allowed.stop)
        actual_fields = builder._fields
        manifests = {}

        def observe(unit, check):
            attempt = builder.client.connection.index_job.segment.identity
            manifests[unit] = self.sql(
                "SELECT p.outcome, m.input_revisions, m.versions, m.policy_refs,"
                " r.source_classes, r.restriction_tags FROM canonical.processing p"
                " JOIN canonical.input_manifest m ON p.input_manifest_ref = m.manifest_id"
                " JOIN canonical.record r USING (revision_id) WHERE p.revision_id = %s", (attempt,))
            return actual_fields(unit, check)

        with patch.object(builder, "_fields", side_effect=observe):
            seg = builder.build(self.scope, REBUILD, tier="A", embedding_version=2)
        self.assertEqual(set(manifests), {first, second, agent})
        # Check the snapshots taken before input outside the worker's key
        # lifetime, where a failed assertion retains its traceback.
        for rows in manifests.values():
            self.assertEqual(len(rows), 1)
            row, = rows
            outcome, inputs, versions, policies, classes, tags = row
            self.assertEqual(outcome, "uncertain")
            self.assertEqual(versions["embedding"], embedding.VERSIONS[2].identity)
            self.assertTrue(policies)
            listed = {item["revision_id"]: item for item in inputs}
            self.assertEqual(listed[first]["fields"], ["payload", "channel", "heading_path"])
            self.assertEqual(listed[first]["restriction_tags"], ["embargo"])
            self.assertEqual(listed[agent]["restriction_tags"], ["local-only"])
            self.assertEqual(classes, ["A", "M"])
            self.assertEqual(tags, ["embargo", "local-only"])
        indexer = LocalIndexer(self)
        indexer.call("index_begin", scope=self.scope, mode=REBUILD, tier="A", lane="ordinary")
        try:
            # An existing rendering of an authorized source is still outside
            # this already committed manifest when it arrived afterwards.
            self.assertIn("chunk", indexer.call("index_fields", unit=second, offset=0))
            late = self.applied_rendering(second)
            with self.assertRaises(UpmsError) as refused:
                indexer.call("index_fields", unit=late, offset=0)
            self.assertEqual(refused.exception.to_dict(), {"error": "forbidden", "reason": "index_attempt"})
        finally:
            indexer.call("index_abort")
        self.assertEqual(self.sql(
            "SELECT p.outcome, r.source_classes, r.restriction_tags FROM canonical.processing p"
            " JOIN canonical.record r USING (revision_id) WHERE output_ref = %s", (seg.identity,)),
            [("completed", ["A", "M"], ["embargo", "local-only"])])
        self.assertEqual(self.sql("SELECT key_kind, state FROM canonical.key_inventory WHERE subject_ref = %s",
                                  (seg.identity,)), [("segment", "live")])
        self.assertEqual(self.ok(self.owner, "status")["a"], {self.scope: "unavailable"})
        decoded = {locator.revision: vector for locator, vector in self.rows(embedding.VERSIONS[2], physical=True)}
        np.testing.assert_array_equal(decoded[first], decoded[second])
        np.testing.assert_array_equal(decoded[first], self.model_binding.get().embed(
            "passage: direct_entry | Recovery\n" + text))
        for sealed, in self.sql("SELECT postings FROM serving.a_body WHERE segment_id = %s", (seg.identity,)):
            self.assertNotIn(b"Recovery", bytes(sealed))
            self.assertNotIn(first.encode(), bytes(sealed))

        e1 = self.build()
        with reads.read_snapshot(self.core_dsn) as conn:
            seg = index.published(conn, self.tenant, self.scope)[-1]
            key = self.jobs.index_key(conn, self.scope, e1.key_version).use(self.jobs.clock)
            postings = index.decode(self.tenant, seg, index.POSTINGS, key, index.body(conn, self.tenant, seg)[0])
            from upms.analyzer import keyed_term
            self.assertIn(keyed_term(key, "recovery", version=seg.version, representation="original").hex(), postings)
            self.assertNotIn(keyed_term(key, "direct_entry", version=seg.version, representation="original").hex(),
                             postings)

class Publication(EmbeddingCase):
    def test_X27_atomic_A_rebuild_uses_served_version_and_cleans_staging(self):
        first = self.capture_text("Index the first vector.")
        incumbent = self.build(tier="A")
        self.assertEqual(incumbent.version, embedding.SERVED.identity)
        self.assertEqual(self.ok(self.owner, "status")["a"], {self.scope: "published"})
        second = self.capture_text("Index the second vector.")
        self.assertEqual({loc.revision for loc, _ in self.rows(embedding.SERVED)}, {first})
        self.assertEqual(self.ok(self.owner, "status")["coverage"]["unindexed_spans"]["A"], 1)
        rid = new_id()
        self.assertEqual(self.ok(self.owner, "rebuild", request_id=rid, tier="A"), {"state": "pending"})
        self.inst.failpoints = delivery.Failpoints({"segment.mid_publish": "fail"})
        with self.assertRaises(delivery._Injected):
            self.build(tier="A")
        self.assertEqual(self.inst.failpoints.fired, ["segment.mid_publish"])
        self.assertEqual([seg.identity for seg in self.descriptors()], [incumbent.identity])
        self.assertEqual({loc.revision for loc, _ in self.rows(embedding.SERVED)}, {first})
        self.assertEqual(self.ok(self.owner, "rebuild", request_id=rid, tier="A", status=True), {"state": "pending"})
        self.inst.failpoints = delivery.Failpoints()
        shadow = self.build(tier="A", embedding_version=2)

        def before_swap(_):
            self.assertEqual({seg.identity for seg in self.descriptors()}, {incumbent.identity, shadow.identity})
            self.assertEqual({loc.revision for loc, _ in self.rows(embedding.SERVED)}, {first})

        rebuilt = self.build(tier="A", before_publish=before_swap)
        self.assertEqual(self.ok(self.owner, "rebuild", request_id=rid, tier="A", status=True), {"state": "published"})
        self.assertEqual({loc.revision for loc, _ in self.rows(embedding.SERVED)}, {first, second})
        self.assertEqual({seg for seg, in self.sql("SELECT segment_id FROM serving.a_body")},
                         {shadow.identity, rebuilt.identity})
        with reads.read_snapshot(self.core_dsn) as conn:
            coverage = {seg.identity: problem for seg, problem, _ in similarity.published_vectors(
                conn, self.jobs, self.scope, embedding.SERVED, lambda _: True)}
        self.assertEqual(coverage, {rebuilt.identity: None, shadow.identity: "version"})

class Scheduling(EmbeddingCase):
    def test_X27_A_scheduler_honors_age_span_and_lane_admission(self):
        first = self.capture_text("Current first span.")
        self.build(tier="A")
        pending = self.capture_text("Current second span.")
        self.assertEqual(self.jobs.schedule(tier="A", span_trigger=1)[0]["mode"], MERGE)
        self.assertEqual(self.jobs.schedule(tier="A")[0]["mode"], APPEND)
        self.sql("UPDATE canonical.span SET committed_at = TIMESTAMPTZ '2000-01-01 00:00:00+00'"
                 " WHERE revision_id = %s", (pending,))
        self.assertEqual(self.jobs.schedule(tier="A")[0]["mode"], MERGE)
        with self.d.processing.capture(), self.assertRaises(UpmsError) as refused:
            self.build(tier="A")
        self.assertEqual(refused.exception.fields["reason"], "capture_priority")
        self.build(tier="A", lane="sweep")
        self.assertEqual({loc.revision for loc, _ in self.rows(embedding.SERVED)} & {first, pending},
                         {first, pending})
        self.policy(["upms.lang"])
        self.assertEqual(self.jobs.schedule(tier="A"), [])
        self.assertEqual(self.ok(self.owner, "status")["a"], {self.scope: "unavailable"})
        self.assertFalse(self.rows(embedding.SERVED))
        with self.assertRaises(UpmsError) as refused:
            self.build(tier="A")
        self.assertEqual(refused.exception.code, "processor_ineligible")


class Disk(EmbeddingCase):
    def test_X25_W18_A_disk_reserve_at_begin_and_publish_preserves_old_set(self):
        self.capture_text("The committed source.")
        incumbent = self.build(tier="A")
        original = self.capture_text("Waiting to be embedded.")
        volume = Mock(f_bavail=0, f_frsize=1)
        staged = []

        def after_stage(seg):
            staged.append(seg.identity)
            self.assertEqual(self.sql("SELECT count(*) FROM serving.a_body WHERE segment_id = %s",
                                      (seg.identity,)), [(1,)])
            volume.f_bavail = 0

        with patch.object(archive.os, "statvfs", return_value=volume):
            with self.assertRaisesRegex(UpmsError, "disk_reserve"):
                self.build(tier="A")
            volume.f_bavail = 1 << 40
            with self.assertRaisesRegex(UpmsError, "disk_reserve"):
                self.build(tier="A", before_publish=after_stage)
            self.assertEqual([s.identity for s in self.descriptors()], [incumbent.identity])
            self.assertEqual(self.sql("SELECT segment_id FROM serving.a_body WHERE segment_id = %s", (staged[0],)), [])
            self.assertTrue(self.inst.store.exists(original))
            volume.f_bavail = 1 << 40
            self.build(tier="A")


class Interrupted(EmbeddingCase):
    def test_X3_X27_A_interrupted_attempt_and_purge_orphan_staging(self):
        target = self.capture_text("Delete this vector.")
        self.capture_text("Keep a separate vector.")
        self.build(tier="A")
        self.inst.failpoints = delivery.Failpoints({"processing.after_input_before_outcome": "fail"})
        staged = []
        with self.assertRaises(delivery._Injected):
            self.build(tier="A", before_publish=lambda seg: staged.append(seg.identity))
        self.assertEqual(self.sql("SELECT outcome, completed_at FROM canonical.processing WHERE revision_id = %s",
                                  (staged[0],)), [("uncertain", None)])
        self.assertEqual(self.sql("SELECT segment_id FROM serving.a_body WHERE segment_id = %s",
                                  (staged[0],)), [(staged[0],)])
        receipt = self.drop([target], self.owner)
        self.inst.failpoints = delivery.Failpoints({"purge.mid_rewrite": "fail"})
        with self.assertRaises(delivery._Injected):
            self.finish_purge(receipt["deletion_id"])
        self.assertNotIn(target, {loc.revision for loc, _ in self.rows(embedding.SERVED)})
        self.inst.failpoints = delivery.Failpoints()
        self.finish_purge(receipt["deletion_id"])
        self.assertEqual(self.sql("SELECT segment_id FROM serving.a_body WHERE segment_id = %s",
                                  (staged[0],)), [])
        retry = self.build(tier="A")
        self.assertNotEqual(retry.identity, staged[0])
        self.assertNotIn(target, {loc.revision for loc, _ in self.rows(embedding.SERVED, physical=True)})


class Removal(EmbeddingCase):
    def test_CH3_V6_A_barrier_and_physical_purge_for_each_target(self):
        v2 = embedding.VERSIONS[2]
        survivor = self.capture_text("Keep this other source.")
        sources = [self.capture_text("He fixed it yesterday.") for _ in range(4)]
        renderings = [self.rendering(source) for source in sources]
        self.build(tier="A", embedding_version=2)

        for operation, source, render in zip(("correct", "delete_rendering", "redact", "delete_source"),
                                             sources, renderings, strict=True):
            with self.subTest(operation=operation):
                before = {loc.rendering: loc for loc, _ in self.rows(v2) if loc.rendering}
                self.assertEqual((before[render].revision, before[render].representation,
                                  before[render].spans[0][0]), (source, "rendering", 0))
                if operation == "correct":
                    out = self.applied("correct", render, conn=self.owner,
                                       replacement={"edits": [{"insert_at": 2, "text": " [the maintainer]",
                                                               "link_ref": source, "basis": "Correction"}]})
                    self.assertTrue(out["revision_id"])
                elif operation == "redact":
                    self.applied("redact", source, conn=self.owner, remove_spans=[{"byte_start": 0, "byte_end": 2}])
                else:
                    target = render if operation == "delete_rendering" else source
                    receipt = self.drop([target], self.owner)
                self.assertNotIn(render, {loc.rendering for loc, _ in self.rows(v2)})
                self.assertIn(render, {loc.rendering for loc, _ in self.rows(v2, physical=True)})
                if operation == "correct":
                    self.inst.purge.tick()
                elif operation == "redact":
                    deletion_id, = self.sql(
                        "SELECT deletion_id FROM canonical.deletion WHERE target_revisions ? %s", (source,))[0]
                    self.finish_purge(deletion_id)
                else:
                    self.finish_purge(receipt["deletion_id"])
                    surfaces, = self.sql("SELECT surfaces FROM canonical.deletion WHERE deletion_id = %s",
                                         (receipt["deletion_id"],))[0]
                    self.assertIn(("A", "complete"), {(s["surface"], s["state"]) for s in surfaces})
                physical = [loc for loc, _ in self.rows(v2, physical=True)]
                self.assertNotIn(render, {loc.rendering for loc in physical})
                self.assertIn(survivor, {loc.revision for loc in physical})
                if operation in ("redact", "delete_source"):
                    self.assertNotIn(source, {loc.revision for loc in physical})


class AlternativePrerequisite(EmbeddingCase):
    def test_Q2_2_A_keeps_chinese_lexical_evidence_on_its_exact_route(self):
        source = self.capture_text("团队应当准备回滚计划，并且测试数据库恢复流程。")
        self.build()
        self.build(tier="A")
        exact = lexical.compile_plan(lexical.Term("回滚"), "zh-Hans")
        with reads.read_snapshot(self.core_dsn) as conn:
            snap = index.Snapshot(conn, self.tenant, self.scope)
            result = self.jobs.evaluate(snap, exact)
        self.assertIn(source, {revision for revision, _ in result.matches})
        self.assertIn(source, {locator.revision for locator, _ in self.rows(embedding.SERVED)})


class CoordinationLabels(EmbeddingCase):
    def test_T55_V23_live_offer_and_reciprocal_duplicate_cues(self):
        first = self.create(key="db-choice")
        args, offer = self.offer(key="database")
        self.assertIn(first["revision_id"], {item["revision_id"] for item in offer["similar_open_records"]})
        second = self.write(args, offer, {"new": {"label": "database", "language": "en"}})["result"]
        for left, right in ((first, second), (second, first)):
            view = self.line(left["revision_id"])
            self.assertIn(right["revision_id"], view["possible_duplicate_key"])
            self.assertFalse(view["conflicts"])
        _, translated = self.offer(key={"label": "数据库", "language": "zh-Hans"})
        self.assertIn(second["revision_id"], {item["revision_id"] for item in translated["similar_open_records"]})
        apple = self.create(key="apple", kind="blocker")
        _, pear = self.offer(key="pear", kind="blocker")
        self.assertNotIn(apple["revision_id"], {item["revision_id"] for item in pear["similar_open_records"]})
        self.policy(["upms.lang"])
        _, offline = self.offer(key="database")
        self.assertNotIn(first["revision_id"], {item["revision_id"] for item in offline["similar_open_records"]})
