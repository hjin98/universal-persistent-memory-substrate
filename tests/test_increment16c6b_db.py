"""SSDP 7.2.1 Slice 1a-core 16c-6b real-owner branches."""
from dataclasses import replace
from random import Random
from unittest.mock import patch

from psycopg.types.json import Jsonb

from upms import authz, capture, config, deferred_language, embedding, index, lang, lexical, reads, restore, sessions
from upms.errors import UpmsError
from upms.ids import new_id
from upms.index_jobs import APPEND, MERGE, REBUILD, IndexJobs
from upms.objectstore import ObjectStore
from upms.resources import Processing

from .test_increment11a_db import SearchCase
from .test_restore import RestoreCase


class Correction(SearchCase):
    def correct_tag(self, revision, tag, *, span=0, request=None):
        result = self.mutate("correct", revision, conn=self.owner, request_id=request or new_id(),
                             language_tag={"span": span, "tag": tag})
        self.assertIsNone(result["error"])
        return result["result"]

    def test_ML1_Q4_5_language_history_reanalysis_and_citation(self):
        text = "配置缓存"
        revision = self.put(text + " other", [(text, "en", "Hans"), (" other", "en", "Latn")])
        self.build()
        prior = self.snap()
        rendered = self.applied_rendering(revision, conn=self.mcp)
        request = new_id()
        first = self.correct_tag(revision, "zh-Hans", request=request)
        self.assertTrue(self.correct_tag(revision, "zh-Hans", request=request)["replayed"])
        malformed = self.mutate("correct", revision, conn=self.owner, language_tag={"span": True, "tag": "?"})
        self.assertIsNotNone(malformed["error"])
        malformed = self.mutate("correct", revision, conn=self.owner, language_tag={"span": 200, "tag": "en"})
        self.assertIsNotNone(malformed["error"])
        malformed = self.mutate("correct", revision, conn=self.owner, retraction=True,
                                language_tag={"span": 0, "tag": "en"})
        self.assertIsNotNone(malformed["error"])

        latest = self.snap()
        changed = {span.ref: span for span in latest.spans}[(revision, 0)]
        self.assertEqual((changed.language, changed.generation, changed.confidence), ("zh-Hans", 1, None))
        self.assertIn((revision, 0), {span.ref for span in index.coverage(latest.spans, latest.segments)[1]})
        self.assertNotIn((revision, 1), {span.ref for span in index.coverage(latest.spans, latest.segments)[1]})
        self.assertEqual({span.ref: span for span in prior.spans}[(revision, 0)].language, "en")
        self.assertIn((rendered, 0), {span.ref for span in latest.spans})
        filtered = self.snap({(revision, 0), (revision, 1)})
        stats = filtered.term_statistics({"配置", "other"}, "original", {(revision, 0), (revision, 1)},
                                         index_key=self.jobs.index_key, read=self.jobs.read, clock=self.jobs.clock)
        self.assertEqual((stats.documents, stats.df), (2, {"配置": 1, "other": 1}))

        def matches(language):
            envelope, result, _ = self.search(query_text="配置", filters={"languages": [language]})
            self.assertIsNone(envelope["error"])
            return result["groups"]["exact"]

        self.assertIn(revision, matches("zh-Hans"))
        self.assertNotIn(revision, matches("en"))
        self.build(APPEND)
        self.assertIn(revision, matches("zh-Hans"))
        self.correct_tag(revision, "und")
        self.assertNotIn(revision, matches("zh-Hans"))
        self.correct_tag(revision, "zh-Hans")
        self.assertIn(revision, matches("zh-Hans"))
        self.assertEqual(self.jobs.read(latest.conn, changed)[changed.start:changed.end], text.encode())
        history = self.revisions(revision, conn=self.owner)[0]
        controls = [item["language_tag"] for item in history["controls"] if item["mode"] == "language_tag"]
        self.assertEqual([(item["tag"], item["generation"]) for item in controls],
                         [("zh-Hans", 1), ("und", 2), ("zh-Hans", 3)])
        self.assertEqual(controls[0]["detected"], {"tag": "en", "script": "Hans", "confidence": "0.900"})
        self.assertEqual(first["control_id"], history["controls"][0]["control_id"])
        self.assertEqual(controls[0]["source"], self.ids["owner"])
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.record WHERE prior_revision=%s", (revision,)), [(0,)])

    def test_Q4_5_stale_E1_E2_merge_and_rebuild_cannot_publish(self):
        for tier, mode in (("E1", APPEND), ("E2", APPEND), ("E1", MERGE), ("E1", REBUILD)):
            with self.subTest(tier=tier, mode=mode):
                self.build(tier=tier)
                revision = self.put("配置缓存 and BUG-123")
                if mode == MERGE:
                    self.build(APPEND, tier=tier)
                frozen = self.snap()
                before = [span for span in frozen.spans if span.ref == (revision, 0)][0]
                self.assertEqual(before.generation, 0)

                def fence(_):
                    self.correct_tag(revision, "zh-Hans")
                    cut = self.snap()
                    segments = index.published(cut.conn, self.tenant, self.scope, tier)
                    self.assertIn((revision, 0), {span.ref for span in index.coverage(cut.spans, segments)[1]})

                with self.assertRaisesRegex(UpmsError, "revision_conflict"):
                    self.build(mode, tier=tier, before_publish=fence)
                current = self.build(APPEND, tier=tier)
                self.assertEqual(current.analysis_generations[revision], {"0": 1})
                cut = self.snap()
                segments = index.published(cut.conn, self.tenant, self.scope, tier)
                assigned, delta = index.coverage(cut.spans, segments)
                self.assertNotIn((revision, 0), {span.ref for span in delta})
                self.assertEqual(sum(s.ref == (revision, 0) for rows in assigned.values() for s in rows), 1)


class Recovery(RestoreCase):
    def record(self, committer, store, text):
        result = capture.capture_direct(committer, store, principal=self.owner, scope=self.ids["scope"],
                                        request_id=new_id(), text=text.encode(),
                                        input_modes=[capture.ClassRun(0, len(text.encode()), "A")])
        self.assertEqual(result.outcome, "committed")
        return result.result["revision_id"]

    def test_Q4_5_archive_replays_logged_tag_corrections(self):
        revision = self.record(self.committer, self.store, "配置缓存")
        old_cut = self.archive_cls()
        ops = restore.LoggedOperations(self.committer, self.log,
                                       restore.handlers(self.tenant, committer=self.committer, store=self.store))
        args = {"target_revision": revision, "language_tag": {"span": 0, "tag": "zh-Hans"}}
        for tag in ("zh-Hans", "und", "zh-Hans"):
            args["language_tag"]["tag"] = tag
            result = ops.run(principal=self.owner, request_id=new_id(), operation="correction", args=args)
            self.assertEqual(result.outcome, "committed")
        corrections = [entry.body["replayable_state"] for entry in self.log.entries()
                       if entry.body["kind"] == "correction"]
        self.assertEqual([state["language_tag"]["generation"] for state in corrections], [1, 2, 3])
        out = self.restore(old_cut, surviving=self.local_log.raw(), in_place=True)
        current = self.q(out["core"], "SELECT language,analysis_generation,language_corrected"
                         " FROM canonical.span WHERE revision_id=%s", (revision,))
        self.assertEqual(current, [("zh-Hans", 3, True)])

    def test_BK3_deferred_detection_fences_fallback_and_keeps_corrected_tag(self):
        out = self.restore(self.archive_cls())
        committer, _, _, ops = self.opened(out)
        store = ObjectStore(restore.Places(out["data"]).objects)
        self.addCleanup(store.close)
        jobs = IndexJobs(committer, store)
        processing = Processing()
        scope = self.ids["scope"]
        revision = self.record(committer, store, "An English sentence about caching.")
        corrected = self.record(committer, store, "An English sentence about something else.")
        tagged = self.record(committer, store, "An English sentence with a restriction.")
        racer = self.record(committer, store, "An English sentence committed before review.")
        binding = restore.review_items(committer._connection(), scope)
        during = sessions.session_open(committer, owner=self.owner, transmitter=self.ids["services"]["mcp"],
                                       request_id=new_id(), integration_name="fixture", integration_build="1",
                                       binding="conservative").result["session_id"]
        caller = authz.Caller(self.owner, during)
        for tested in (authz.Caller(self.owner), caller):
            with reads.read_snapshot(out["core"]) as conn:
                expected = {ref for ref in (revision, corrected, tagged) if authz.readable(conn, tested, ref)}
                self.assertEqual(authz.readable_revisions(conn, tested, (revision, corrected, tagged)), expected)
        self.assertFalse(deferred_language.run_once(jobs, processing, lambda _: None))
        result = ops.run(principal=self.owner, request_id=new_id(), operation="correction",
                         args={"target_revision": corrected, "language_tag": {"span": 0, "tag": "zh-Hans"}})
        self.assertEqual(result.outcome, "committed")
        result = ops.run(principal=self.owner, request_id=new_id(), operation="restriction_tag",
                         args={"target": tagged, "tag": "embargo"})
        self.assertEqual(result.outcome, "committed")
        job = jobs.begin(scope, APPEND)
        review = dict(scope_id=scope, restore_id=out["restore_id"], eligible_processors=["upms.lang"],
                      entries=binding["permission_entries"], default_session_grant=binding["default_session_grant"])
        refused = restore.review(ops, **self.entry(out), **review, request_id=new_id(),
                                 language_binding={**binding["language_binding"], "endpoint": "other"})
        self.assertEqual(refused.outcome, "void")
        self.assertFalse(deferred_language.run_once(jobs, processing, lambda _: None))
        self.assertEqual(restore.review(ops, **self.entry(out), **review,
                                        language_binding=binding["language_binding"]).outcome, "committed")
        with reads.read_snapshot(out["core"]) as conn:
            self.assertFalse(authz.readable(conn, caller, revision))
            self.assertFalse(authz.readable_revisions(conn, caller, [revision]))

        def at_input(_):
            manifests = self.q(out["core"], "SELECT count(*) FROM canonical.processing WHERE outcome='uncertain'"
                               " AND processing_kind='language_tags' AND invoker='indexer'")
            self.assertEqual(manifests, [(1,)])

        with patch.object(lang, "tag", wraps=lang.tag) as detect:
            self.assertTrue(deferred_language.run_once(jobs, processing, at_input))
            self.assertEqual(detect.call_count, 1)

        def race(point):
            if point == "language.before_publish":
                correction = ops.run(principal=self.owner, request_id=new_id(), operation="correction",
                                     args={"target_revision": racer, "language_tag": {"span": 0, "tag": "zh-Hans"}})
                self.assertEqual(correction.outcome, "committed")

        with self.assertRaisesRegex(UpmsError, "revision_conflict"):
            deferred_language.run_once(jobs, processing, race)
        self.assertFalse(deferred_language.run_once(jobs, processing, lambda _: None))
        self.assertEqual(self.q(out["core"], "SELECT language,analysis_generation FROM canonical.span"
                                " WHERE revision_id=%s", (racer,)), [("zh-Hans", 1)])
        with self.assertRaisesRegex(UpmsError, "revision_conflict"):
            jobs.publish(job)
        self.assertEqual(self.q(out["core"], "SELECT language,analysis_generation FROM canonical.span"
                                " WHERE revision_id=%s", (revision,)), [("en", 1)])
        self.assertEqual(self.q(out["core"], "SELECT language,analysis_generation FROM canonical.span"
                                " WHERE revision_id=%s", (corrected,)), [("zh-Hans", 1)])
        self.assertEqual(self.q(out["core"], "SELECT language,analysis_generation FROM canonical.span"
                                " WHERE revision_id=%s", (tagged,)), [("und", 0)])


class Eligibility(SearchCase):
    def test_snapshot_set_matches_scalar_for_generated_and_adversarial_records(self):
        rng = Random(166)
        refs = [self.put("Eligibility fixture.") for _ in range(24)]
        live, withdrawn, hidden, deleted, ordinary = refs[:5]
        visible_rendering = self.applied_rendering(live, conn=self.mcp, link=deleted)
        retired_rendering = self.applied_rendering(withdrawn, conn=self.mcp, link=ordinary)
        hidden_rendering = self.applied_rendering(live, conn=self.mcp, link=hidden)
        links = [visible_rendering]
        for _ in range(3):
            links.append(self.applied_rendering(live, conn=self.mcp, link=links[-1]))
        cyclic = self.applied_rendering(live, conn=self.mcp)
        self.sql("UPDATE canonical.rendering SET edit_link_refs=%s WHERE revision_id=%s", (Jsonb([cyclic]), cyclic))
        tagged = {hidden, *[ref for ref in refs[5:] if rng.randrange(3) == 0]}
        for ref in sorted(tagged):
            self.embargo(ref)
        self.applied("correct", withdrawn, conn=self.owner, retraction=True)
        for ref in refs[5:]:
            suppress = rng.randrange(3) == 0
            if suppress and ref not in tagged:
                self.applied("suppress", ref, conn=self.owner)
            if rng.randrange(3) == 0:
                self.sql("UPDATE canonical.record SET archive_state='archived' WHERE revision_id=%s", (ref,))
        self.sql("""INSERT INTO canonical.tombstone
                    (tenant_id, logical_or_revision_id, commit_position, committed_at, unit_kind, deleted_at, request_id)
                    SELECT tenant_id, revision_id, commit_position, committed_at, 'event', committed_at, %s
                    FROM canonical.record WHERE revision_id=%s""", (new_id(), deleted))
        refs += [*links, retired_rendering, hidden_rendering, cyclic, new_id()]
        ungranted = self.session()
        _, source = self.sql("SELECT revision_no, default_session_grant FROM canonical.scope_config"
                             " WHERE scope_id=%s ORDER BY revision_no DESC LIMIT 1", (self.scope,))[0]
        result = self.ok(self.owner, "set_session_grant", session_id=ungranted.session_id, request_id=new_id(),
                         expected_revision=0, grant={**source, "read": False})
        self.assertEqual(result["outcome"], "committed")
        with reads.read_snapshot(self.core_dsn) as conn:
            for caller in (authz.Caller(self.ids["owner"]), authz.Caller(self.ids["owner"], self.mcp.session_id),
                           authz.Caller(self.ids["owner"], ungranted.session_id),
                           authz.Caller(self.ids["owner"], ""), authz.Caller(self.ids["owner"], new_id()),
                           authz.Caller(new_id())):
                for route in ("explicit", "proactive"):
                    caller = replace(caller, route=route)
                    expected = {ref for ref in refs if authz.readable(conn, caller, ref)}
                    actual = authz.readable_revisions(conn, caller, refs)
                    self.assertEqual(actual == expected, True, "batch and scalar predicates diverged")
                    with patch.object(authz, "readable", wraps=authz.readable) as scalar:
                        snapshot = index.Snapshot(conn, self.tenant, self.scope, caller=caller)
                        self.assertEqual(scalar.call_count, 0)
                    self.assertEqual({s.revision for s in snapshot.spans} & set(refs) == expected,
                                     True, "snapshot population diverged")
            direct = authz.Caller(self.ids["owner"])
            delivered = iter((None, "work_budget"))
            partial = index.Snapshot(conn, self.tenant, self.scope, caller=direct, stop=lambda: next(delivered))
            self.assertEqual(partial.stopped, "work_budget")
            self.assertEqual(partial.spans, ())
            visible = authz.readable_revisions(conn, direct, refs)
            self.assertTrue(live in visible and visible_rendering in visible)
            self.assertFalse(bool(visible & {withdrawn, hidden, retired_rendering, hidden_rendering, deleted,
                                             links[-1], cyclic}))


class RenderingWindows(SearchCase):
    @classmethod
    def setUpClass(cls):
        render = config.render
        with patch.object(config, "render", lambda *a, **k: render(*a, **{**k, "retrieval_configuration": 2})):
            super().setUpClass()

    def test_CH3_B15_window_tail_and_continuation(self):
        version = embedding.VERSIONS[2]
        original = self.capture_text("He fixed it yesterday.")
        rendered_text = " the" * 600 + " unique tail"
        result = self.envelope(self.ok(
            self.mcp, "add_rendering", request_id=new_id(), of_revision=original, of_span=0,
            declarations=[{"kind": "none"}],
            edits=[{"insert_at": 2, "text": rendered_text, "link_ref": original, "basis": "Author context"}]))
        rendered = result["result"]["revision_id"]
        model = self.model_binding.get()
        seen = []
        import numpy as np

        query_vector = np.eye(1, embedding.DIMENSIONS, dtype=np.float32)[0]

        def traced(text, channel, headings, version):
            if len(text) > 100:
                seen.append((model.count(text), "unique tail" in text))
            return query_vector if "unique tail" in text else -query_vector

        with patch.object(model, "passage", side_effect=traced), patch.object(self.jobs, "body_cap", 2400):
            for _ in range(4):
                self.build(tier="A", embedding_version=2)
        self.build()
        with patch.object(model, "query", return_value=query_vector):
            _, result, _ = self.search(query_text="qzxwrapper", semantic_text="unique tail")
        proposal = next(item for item in result["items"] if item.get("rendering_ref") == rendered)
        self.assertEqual(proposal["modality"], "interpretation")
        self.assertEqual(proposal["exact_facts"]["route_matches"][0]["representation"], "rendering")
        locators = [loc for loc, _ in self.rows(version, physical=True) if loc.rendering == rendered]
        self.assertEqual(len(locators), 3)
        self.assertEqual(sorted(loc.window for loc in locators), [0, 1, 2])
        self.assertTrue(all(loc.revision == original and loc.chunk == 0 for loc in locators))
        self.assertEqual([tail for _, tail in seen], [False, False, True])
        self.assertEqual([count for count, _ in seen[:2]], [256, 256])
        self.assertLessEqual(seen[-1][0], 256)

    def test_CH3_legacy_renderings_are_requeued_without_losing_original_vectors(self):
        original = self.capture_text("He fixed it yesterday.")
        rendered = self.rendering(original)
        seg = self.build(tier="A", embedding_version=2)
        self.sql("UPDATE canonical.segment SET windowed_renderings=false,scan=NULL WHERE segment_id=%s",
                 (seg.identity,))
        version = embedding.VERSIONS[2]
        self.assertTrue(any(loc.revision == original and loc.rendering is None for loc, _ in self.rows(version)))
        self.assertFalse(any(loc.rendering == rendered for loc, _ in self.rows(version)))
        work = self.jobs.schedule(tier="A")
        self.assertEqual([job["mode"] for job in work], [APPEND])
        self.builder().run_scheduled(**work[0], lane="ordinary")
        self.assertTrue(any(loc.rendering == rendered for loc, _ in self.rows(version)))


class AuditBranches(SearchCase):
    def test_V10_V42_capture_offsets_and_confidence_threshold(self):
        # V-10's hard-coded English tag for the middle run is challenged.
        text = "我们用 Kubernetes 部署服务"
        ref = self.capture_text(text)
        spans = self.sql("SELECT byte_start,byte_end,script FROM canonical.span WHERE revision_id=%s"
                         " ORDER BY span_no", (ref,))
        self.assertEqual(spans, [(0, 10, "Hans"), (10, 21, "Latn"), (21, 33, "Hans")])
        for confidence, expected in ((0.75, "und"), (0.90, "es")):
            with patch.object(lang, "_detect", return_value=("es", confidence)):
                ref = self.capture_text("Texto de prueba.")
            self.assertEqual(self.sql("SELECT language,language_confidence::float FROM canonical.span"
                                      " WHERE revision_id=%s", (ref,)), [(expected, confidence)])

    def test_T144_T163_rendering_delta_cites_original(self):
        revision = self.put("He fixed it yesterday.")
        self.build()
        rendered = self.rendering(revision)
        pinned = self.snap()
        self.same_as_reference(pinned, lexical.Term("Bob"), "en")
        _, result, text = self.search(query_text='"Bob Lee"')
        item = next(item for item in result["items"] if item.get("revision_ref") == rendered)
        self.assertEqual(item["selected_span"]["span"], [revision, 0])
        self.assertEqual(item["via"], "rendering_insertion")
        self.assertEqual(item["modality"], "interpretation")
        self.assertTrue("He fixed it yesterday." in text)
        self.assertTrue("Bob Lee" in text)

    def test_X27_poll_rebuilds_damaged_body_after_seek_is_current(self):
        self.put("One covered fixture.")
        seg = self.build()
        self.assertEqual(self.jobs.schedule(), [])
        self.sql("DELETE FROM serving.e1_body WHERE segment_id=%s", (seg.identity,))
        self.assertEqual([row["mode"] for row in self.jobs.schedule()], [REBUILD])
