"""Increment 10b database branches, through the registered daemon and worker handlers."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import ctypes
from dataclasses import replace
import gc
import json
from threading import Event
import unittest
from unittest.mock import Mock, patch

import numpy as np

from upms import archive, authz, config, coordination, crypto, delivery, embedding, index, label_index, lexical, reads, search, similarity, worker
from upms.committer import request_ref
from upms.errors import UpmsError
from upms.ids import new_id
from upms.index_jobs import APPEND, MERGE, REBUILD

from . import test_daemon
from .test_deletion import DeletionFixture
from .test_increment10b import MODEL_DIR, NO_MODEL
from .test_index import LocalIndexer
from .test_session_capture import NONE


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
        cls.addClassCleanup(cls.release_model)   # runs after close (cleanups run last-in, first-out)
        cls.addClassCleanup(cls.inst.close)
        cls.model_binding = cls.inst.committer.label_model

    @classmethod
    def release_model(cls):
        # The class keeps its instance for the rest of the process, and with it the loaded e5
        # session (about 1.3 GB). Drop the two references to the model and return the freed heap,
        # so a process that runs many embedding classes does not grow by one model per class.
        cls.inst.committer.label_model = None
        cls.model_binding = None
        gc.collect()
        try:
            ctypes.CDLL("libc.so.6").malloc_trim(0)
        except (OSError, AttributeError):
            pass

    def setUp(self):
        super().setUp()
        self.owner = self.connection("cli")
        revision = self.policy(["upms.lang", embedding.PROCESSOR])
        with reads.read_snapshot(self.core_dsn) as conn:
            self.assertEqual(embedding.policy(conn, self.tenant, self.scope), revision)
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
        self.assertEqual(out["result"]["revision_no"], prior + 1)
        return out["result"]["revision_no"]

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


class ChunkAmendment(EmbeddingCase):
    def setUp(self):
        super().setUp()
        cfg = replace(self.inst.cfg, retrieval_configuration=2)
        self.enterContext(patch.object(self.inst, "cfg", cfg))
        self.enterContext(patch.object(search, "WORK_BUDGET", 60))
        self.enterContext(patch.dict(search.CLASS_CAPS, {
            name: (60, tokens_, content) for name, (_, tokens_, content) in search.CLASS_CAPS.items()
        }))

    def answer(self, **args):
        out = self.send(self.mcp, "search", **args)
        return self.envelope(out)["error"], json.loads(out["result"]) if out.get("result") else None


class EarlierIdentityPurge(ChunkAmendment):
    def _purge_with_identity(self, operation, changed=True):
        current = embedding.VERSIONS[2]
        prior = replace(current, text_basis="source") if changed else current
        survivor = self.capture_text("quartz surviving record")
        target = self.capture_text("quartz private record")
        with patch.dict(embedding.VERSIONS, {2: prior}):
            old = self.build(tier="A", embedding_version=2)
            before = {loc.revision: vec.tobytes() for loc, vec in self.rows(prior, physical=True)}
            self.assertIn(target, before)
        self.build()
        if changed:
            self.build(tier="A", embedding_version=2)
            self.assertIn(old.identity, {part.identity for part in self.descriptors()})

        if operation == "correct":
            self.applied("correct", target, conn=self.owner, replacement="quartz corrected record")
            for _ in range(8):
                self.inst.purge.tick()
            self.assertEqual(self.sql("SELECT segment_id FROM serving.a_rewrite WHERE segment_id=%s",
                                      (old.identity,)), [])
        else:
            if operation == "redact":
                self.applied("redact", target, conn=self.owner,
                             remove_spans=[{"byte_start": 7, "byte_end": 14}])
                deletion_id, = self.sql("SELECT deletion_id FROM canonical.deletion WHERE target_revisions ? %s",
                                        (target,))[0]
            else:
                deletion_id = self.drop([target], self.owner)["deletion_id"]
            self.finish_purge(deletion_id, states=("managed_complete",))

        self.assertNotIn(old.identity, {part.identity for part in self.descriptors()})
        self.assertEqual(self.sql("SELECT segment_id FROM serving.a_body WHERE segment_id=%s", (old.identity,)), [])
        self.assertEqual(self.sql("SELECT state FROM canonical.key_inventory WHERE subject_ref=%s"
                                  " AND key_kind='segment'", (old.identity,)), [("destroyed",)])
        after = {loc.revision: vec.tobytes() for loc, vec in self.rows(prior, physical=True)}
        self.assertNotIn(target, after)
        self.assertEqual(after[survivor], before[survivor])
        with patch.object(similarity, "vectors", wraps=similarity.vectors) as opened:
            error, result = self.answer(query_text="quartz surviving record")
        self.assertIsNone(error)
        self.assertIn(result["coverage"]["execution"]["similarity"]["status"], ("evaluated", "partial"))
        self.assertTrue(opened.call_args_list)
        self.assertEqual({call.args[1].version for call in opened.call_args_list}, {current.identity})

    def test_earlier_identity_delete(self):
        self._purge_with_identity("delete")

    def test_earlier_identity_correct(self):
        self._purge_with_identity("correct")

    def test_earlier_identity_redact(self):
        self._purge_with_identity("redact")

    def test_current_identity_purge_control(self):
        self._purge_with_identity("delete", changed=False)


class StagedIdentity(ChunkAmendment):
    def test_rebuild_discards_staged_unknown_identity(self):
        current = embedding.VERSIONS[2]
        prior = replace(current, text_basis="source")
        revisions = {self.capture_text(f"quartz staged {i}\n\x85") for i in range(3)}
        with patch.object(self.jobs, "batch_spans", 1):
            with patch.dict(embedding.VERSIONS, {2: prior}):
                old = self.build(tier="A", embedding_version=2)
            self.assertEqual(self.sql("SELECT state FROM canonical.segment WHERE segment_id=%s",
                                      (old.identity,)), [("building",)])
            self.build(tier="A", embedding_version=2)
            self.assertEqual(self.sql("SELECT state FROM canonical.segment WHERE segment_id=%s",
                                      (old.identity,)), [("retired",)])
            self.assertEqual(self.sql("SELECT segment_id FROM serving.a_body WHERE segment_id=%s",
                                      (old.identity,)), [])
            self.build(tier="A", embedding_version=2)
            self.build(tier="A", embedding_version=2)
        self.assertEqual({loc.revision for loc, _ in self.rows(current)}, revisions)
        self.assertEqual({part.version for part in self.descriptors()}, {current.identity})


class ChunkIdentity(ChunkAmendment):
    def test_CH1_old_version_two_segment_delta_and_page_are_unused_during_rebuild(self):
        amended = embedding.VERSIONS[2]
        earlier = replace(amended, text_basis="source")
        stored = self.capture_text("quartz fixture first\n\x85")
        self.capture_text("quartz fixture second")
        with patch.dict(embedding.VERSIONS, {2: earlier}):
            old = self.build(tier="A", embedding_version=2)
            self.assertEqual(old.version, earlier.identity)
            self.assertIn(stored, {loc.revision for loc, _ in self.rows(earlier)})
            delta = self.capture_text("quartz fixture delta")
            self.build()
            with reads.read_snapshot(self.core_dsn) as conn:
                spans = lexical.spans(conn, self.tenant, self.scope, 1, 1 << 40)
                _, missing = index.coverage(spans, [old], earlier.identity)
                self.assertIn((delta, 0), {span.ref for span in missing})
            error, first = self.answer(query_text="quartz fixture", page_size=1)
            self.assertIsNone(error)
            self.assertTrue(first["groups"]["exact"])
            token = first["continuation_token"]
            self.assertTrue(token)
            self.assertIn(first["coverage"]["execution"]["similarity"]["status"], ("evaluated", "partial"))

        def while_staged(candidate):
            self.assertEqual(candidate.version, amended.identity)
            self.assertEqual({part.identity for part in self.descriptors()}, {old.identity})
            with patch.object(similarity, "_eligible_vectors", wraps=similarity._eligible_vectors) as read_vectors:
                error, fresh = self.answer(query_text="quartz fixture", page_size=5)
                self.assertIsNone(error)
                self.assertFalse(fresh["groups"]["similarity_only"])
                missing = fresh["coverage"]["processing"]["unprocessed"]["embedding"]
                self.assertIn([delta, 0], missing["spans"])
                self.assertIn([stored, 0], missing["spans"])
                error, resumed = self.answer(continuation_token=token)
                if error is None:
                    self.assertFalse(resumed["groups"]["similarity_only"])
                    self.assertNotEqual(resumed["coverage"]["execution"]["similarity"]["status"], "evaluated")
                else:
                    self.assertEqual(error["error"], "position_unsatisfied")
                read_vectors.assert_not_called()
            bound = self.sql("SELECT fields->>'embedding_version' FROM canonical.plan"
                             " WHERE plan_id=%s", (fresh["plan_ref"],))
            self.assertEqual(bound, [(amended.identity,)])

        with patch.object(self.jobs, "served", amended):
            with reads.read_snapshot(self.core_dsn) as conn:
                self.assertIn(REBUILD, {mode for mode, _ in self.jobs._work(conn, self.scope, "A", amended.identity)})
            new = self.build(tier="A", embedding_version=2, before_publish=while_staged)
        self.assertNotEqual(new.identity, old.identity)
        self.assertEqual({loc.revision for loc, _ in self.rows(amended)} & {stored, delta}, {stored, delta})
        vector = next(vec for loc, vec in self.rows(amended) if loc.revision == stored)
        expected = "passage: direct_entry\nquartz fixture first"
        np.testing.assert_array_equal(vector, self.model_binding.get().embed(expected))


class ChunkQuery(ChunkAmendment):
    def test_Q2_1_overlong_query_keeps_exact_and_short_semantic_text_restores_similarity(self):
        query = "quartz " * 511 + "fixture"
        revision = self.capture_text(query)
        self.build()
        self.build(tier="A", embedding_version=2)
        model = self.model_binding.get()
        self.assertGreater(len(model.tokenizer.encode("query: " + query).ids), 512)
        error, exact = self.answer(query_text=query)
        self.assertIsNone(error)
        self.assertIn(revision, exact["groups"]["exact"])
        status = exact["coverage"]["execution"]["similarity"]
        self.assertEqual((status["status"], status["reason"]), ("unevaluated", "embedding_input_too_long"))
        error, mixed = self.answer(query_text=query, semantic_text="quartz fixture")
        self.assertIsNone(error)
        self.assertIn(revision, mixed["groups"]["exact"])
        self.assertEqual(mixed["coverage"]["execution"]["similarity"]["status"], "evaluated")


class ChunkCoverage(ChunkAmendment):
    def test_expand_takes_a_whitespace_only_chunk_whole(self):
        text = " \t\n\u00a0\n\x85\n"
        revision = self.capture_text(text)
        with patch.dict(embedding._SERVED_BY_TENANT, {self.tenant: embedding.VERSIONS[2]}):
            out = self.expand(revision=revision, chunk=0, neighbors=0, detail="index")
        self.assertIsNone(self.envelope(out)["error"])
        result = json.loads(out["result"])
        self.assertEqual(result["items"][0]["expansion"]["byte_range"], [0, len(text.encode())])
        self.assertIn(text, [json.loads(line) for line in out["content"].splitlines() if line.startswith('"')])

    def test_CH2_one_overlong_input_does_not_discard_the_other_passages(self):
        revision = self.capture_text("# First\nkept\n# Second\nrejected\n# Third\nkept\n")
        model = self.model_binding.get()
        passage_input = model.passage_input
        full = "one " * 510 + "one"
        self.assertEqual(len(model.tokenizer.encode(full).ids), 513)
        self.assertEqual(len(model.tokenizer.encode(full[4:]).ids), 512)
        self.assertEqual(model.embed(full[4:]).size, embedding.DIMENSIONS)

        def overlong(text, channel, headings, version):
            return full if "rejected" in text else passage_input(text, channel, headings, version)

        with patch.object(model, "passage_input", side_effect=overlong):
            segment = self.build(tier="A", embedding_version=2)
        rows = [loc for loc, _ in self.rows(embedding.VERSIONS[2], physical=True) if loc.revision == revision]
        self.assertEqual([loc.chunk for loc in rows], [0, 2])
        coverage, = self.sql("SELECT output_coverage FROM canonical.processing WHERE output_ref=%s",
                             (segment.identity,))[0]
        self.assertEqual(coverage["unprocessed"], [
            {"revision_id": revision, "chunk_no": 1, "reason": "embedding_input_too_long"}])


class SkippedPassageCase(ChunkAmendment):
    def force_length(self):
        model = self.model_binding.get()
        normal = model.passage_input
        overlong = "one " * 510 + "one"
        self.assertEqual(len(model.tokenizer.encode(overlong).ids), 513)
        return patch.object(model, "passage_input", side_effect=lambda text, *args:
                            overlong if "rejected" in text else normal(text, *args))

    def three_spans(self):
        parts = ("# First\nkept one\n", "# Second\nrejected\n", "# Third\nkept three\n")
        return self.put("".join(parts), [(part, "en", "Latn") for part in parts])

    def assert_waiting(self, *refs):
        error, answer = self.answer(query_text="kept", page_size=1)
        self.assertIsNone(error)
        coverage = answer["coverage"]["processing"]["unprocessed"]["embedding"]
        self.assertEqual((coverage["total"], coverage["spans"]), (len(refs), [list(ref) for ref in refs]))

    def assert_chunks_present(self, revision, numbers):
        self.assertEqual(sorted(loc.chunk for loc, _ in self.rows(embedding.VERSIONS[2], physical=True)
                                if loc.revision == revision), numbers)


class SkippedPassageMerge(SkippedPassageCase):
    def test_single_batch_merge_and_purge_count_only_the_middle_span(self):
        revision = self.three_spans()
        self.build()
        with self.force_length():
            first = self.build(tier="A", embedding_version=2)
            self.assert_chunks_present(revision, [0, 2])
            with self.subTest(stage="single batch"):
                self.assert_waiting((revision, 1))
            other = self.capture_text("another kept record")
            self.capture_text("a record that survives both purges")
            self.build(APPEND)
            second = self.build(APPEND, tier="A", embedding_version=2)
            self.assertIsNotNone(self.build(MERGE, tier="A", embedding_version=2))
            self.assertTrue({first.identity, second.identity}.isdisjoint(part.identity for part in self.descriptors()))
            self.assert_chunks_present(revision, [0, 2])
            with self.subTest(stage="merge"):
                self.assert_waiting((revision, 1))
        self.finish_purge(self.drop([other], self.owner)["deletion_id"])
        with self.subTest(stage="unrelated purge"):
            self.assert_waiting((revision, 1))
        self.finish_purge(self.drop([revision], self.owner)["deletion_id"])
        self.assert_waiting()


class SkippedPassageRebuild(SkippedPassageCase):
    def test_middle_span_skip_survives_two_rebuild_batches(self):
        revision = self.three_spans()
        self.build()
        with self.force_length(), patch.object(self.jobs, "batch_spans", 2):
            self.build(tier="A", embedding_version=2)
            self.assertFalse(self.descriptors())
            self.build(tier="A", embedding_version=2)
        self.assertEqual(len(self.descriptors()), 2)
        self.assert_chunks_present(revision, [0, 2])
        self.assert_waiting((revision, 1))


class SkippedPassageAppend(SkippedPassageCase):
    def test_skip_survives_when_its_span_continues_in_the_next_append(self):
        self.build()
        self.build(tier="A", embedding_version=2)
        revision = self.capture_text("# First\nrejected\n# Second\nkept two\n# Third\nkept three\n")
        self.build(APPEND)
        with self.force_length(), patch.object(self.jobs, "body_cap", 2300):
            first = self.build(APPEND, tier="A", embedding_version=2)
            part = next(p for p in self.descriptors() if p.identity == first.identity)
            self.assertEqual(part.continuation, [revision, 0, 2])
            self.build(APPEND, tier="A", embedding_version=2)
        self.assert_chunks_present(revision, [1, 2])
        self.assert_waiting((revision, 0))


class SkippedRenderingWaiting(ChunkAmendment):
    def test_staged_skipped_rendering_waits_without_a_published_part(self):
        source = self.capture_text("He fixed it yesterday, kept.")
        rendering = self.rendering(source)
        self.capture_text("kept later")
        self.build()
        model = self.model_binding.get()
        normal = model.passage_input
        with patch.object(model, "passage_input", side_effect=lambda text, *args:
                          "one " * 511 if "[Bob Lee]" in text else normal(text, *args)), \
                patch.object(self.jobs, "batch_spans", 2):
            self.build(tier="A", embedding_version=2)
        self.assertFalse(self.descriptors())
        self.assertEqual(self.sql("SELECT reason FROM serving.a_unprocessed WHERE revision_id=%s",
                                  (rendering,)), [("embedding_input_too_long",)])
        error, answer = self.answer(query_text="kept", page_size=1)
        self.assertIsNone(error)
        waiting = answer["coverage"]["processing"]["unprocessed"]["embedding"]
        self.assertEqual(waiting["total"], 3)
        self.assertIn([rendering, 0], waiting["spans"])


class EarlierIdentityWaiting(SkippedPassageCase):
    def test_an_earlier_embedding_identity_does_not_cover_a_skipped_passage(self):
        version = embedding.VERSIONS[2]
        prior = replace(version, text_basis="source")
        revision = self.three_spans()
        with patch.dict(embedding.VERSIONS, {2: prior}):
            self.build(tier="A", embedding_version=2)
        self.build()
        with self.force_length():
            self.build(tier="A", embedding_version=2)
        self.assertEqual({p.version for p in self.descriptors()}, {prior.identity, version.identity})
        self.assert_waiting((revision, 1))


class CaptureFenceChunk(EmbeddingCase):
    def test_unclosed_list_fence_indexes_with_the_capture_span_division(self):
        phrase = ("the index rebuild query token memory plan holds and we keep every record "
                  "in the store while the worker reads ")
        words = " ".join((phrase * 30).split()[:270])
        revision = self.capture_text("- run\n  ```\n  " + words +
                                     "\n\n\u3000\n我们今天讨论检索系统的重建工作，并且记录所有的决定。\n")
        other = self.put("The control record still indexes.")
        self.build(tier="A", embedding_version=2)
        rows = [locator for locator, _ in self.rows(embedding.VERSIONS[2], physical=True)]
        self.assertEqual({locator.revision for locator in rows}, {revision, other})
        self.assertGreater(len({n for locator in rows if locator.revision == revision
                                for n, _, _ in locator.spans}), 1)
        self.assertTrue(all(locator.start < locator.end and locator.spans for locator in rows))
        self.assertEqual(self.sql("SELECT reason FROM serving.index_retry WHERE revision_id = %s",
                                  (revision,)), [])


class SpanlessChunk(EmbeddingCase):
    def test_spanless_locator_retries_its_record_and_keeps_the_next(self):
        version = embedding.VERSIONS[2]
        initial = self.put("Initial published control.")
        self.build(tier="A", embedding_version=2)
        first, second = "First paragraph.\n", "# Second paragraph\n"
        bad = self.put(first + second, ((first, "en", "Latn"), (second, "en", "Latn")))
        good = self.put("Other record keeps its vector.")
        original = similarity.vector_inputs

        def with_spanless(*args, **kwargs):
            last = None
            for locator, text, headings in original(*args, **kwargs):
                last = locator, headings
                yield locator, text, headings
            if last is not None and last[0].revision == bad:
                locator, headings = last
                yield replace(locator, chunk=locator.chunk + 1, spans=()), "Bad locator", headings

        with patch.object(similarity, "vector_inputs", with_spanless):
            self.build(mode=APPEND, tier="A", embedding_version=2)
        self.assertEqual(self.sql("SELECT span_no, reason FROM serving.index_retry"
                                  " WHERE revision_id = %s ORDER BY span_no", (bad,)),
                         [(0, "index_input"), (1, "index_input")])
        self.assertEqual({locator.revision for locator, _ in self.rows(version, physical=True)},
                         {initial, good})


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
        blocked = LocalIndexer(self)
        blocked.call("index_begin", scope=self.scope, mode=REBUILD, tier="A", lane="ordinary",
                     embedding_version=2)
        try:
            for revision in (first, agent):
                with self.assertRaises(UpmsError) as refused:
                    blocked.call("index_fields", unit=revision)
                self.assertEqual(refused.exception.to_dict(), {"error": "forbidden", "reason": "index_attempt"})
            excluded, = self.sql("SELECT input_coverage -> 'excluded' FROM canonical.input_manifest"
                                 " ORDER BY commit_position DESC LIMIT 1")[0]
            self.assertEqual({item["revision_id"]: item["reason"] for item in excluded},
                             {first: "processor_ineligible", agent: "processor_ineligible"})
        finally:
            blocked.call("index_abort")
        # Supply the fixture's positive processor policy only. The scope,
        # attempt, model, and publication paths continue to execute.
        allowed = patch.object(embedding, "SATISFIED_TAGS", frozenset({"embargo", "local-only"}))
        allowed.start()
        self.addCleanup(allowed.stop)
        actual_fields = builder._fields
        manifests = {}

        def observe(unit, check):
            if unit is None:
                return actual_fields(unit, check)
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
        self.assertEqual(self.jobs.schedule(tier="A")[0]["mode"], APPEND)
        self.sql("UPDATE canonical.span SET committed_at = TIMESTAMPTZ '2000-01-01 00:00:00+00'"
                 " WHERE revision_id = %s", (pending,))
        self.assertEqual(self.jobs.schedule(tier="A")[0]["mode"], APPEND)
        with self.d.processing.capture(), self.assertRaises(UpmsError) as refused:
            self.build(tier="A")
        self.assertEqual(refused.exception.fields["reason"], "capture_priority")
        self.build(APPEND, tier="A", lane="sweep")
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
        originals = self.build(tier="A", embedding_version=2)
        renderings = [self.rendering(source) for source in sources]
        added = self.build(APPEND, tier="A", embedding_version=2)
        self.assertGreater(added.first, originals.last)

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
        self.assertTrue(self.d._embed_labels_once())
        model = self.model_binding.get()
        with patch.object(model, "query", wraps=model.query) as infer:
            args, offer = self.offer(key="database")
            self.assertEqual([call.args[0] for call in infer.call_args_list], ["database"])
        self.assertIn(first["revision_id"], {item["revision_id"] for item in offer["similar_open_records"]})
        second = self.write(args, offer, {"new": {"label": "database", "language": "en"}})["result"]
        self.assertTrue(self.d._embed_labels_once())
        with patch.object(model, "query", wraps=model.query) as infer:
            for left, right in ((first, second), (second, first)):
                view = self.line(left["revision_id"])
                self.assertIn(right["revision_id"], view["possible_duplicate_key"])
                self.assertFalse(view["conflicts"])
            infer.assert_not_called()
        _, translated = self.offer(key={"label": "数据库", "language": "zh-Hans"})
        self.assertIn(second["revision_id"], {item["revision_id"] for item in translated["similar_open_records"]})
        apple = self.create(key="apple", kind="blocker")
        _, pear = self.offer(key="pear", kind="blocker")
        self.assertNotIn(apple["revision_id"], {item["revision_id"] for item in pear["similar_open_records"]})
        self.policy(["upms.lang"])
        _, offline = self.offer(key="database")
        self.assertNotIn(first["revision_id"], {item["revision_id"] for item in offline["similar_open_records"]})

    def test_p55c_the_vector_of_a_label_keeps_the_time_of_the_label(self):
        """D4 §15 (Amendment 15): a late vector is not published. That a try failed is recorded at any time."""
        while self.d._embed_labels_once():
            pass
        subject = self.create(key="a label whose vector is late")["key_id"]
        cache, model, shift = self.inst.committer.key_cache, self.model_binding.get(), [0.0]
        clock, infer = cache.clock, model.query
        rows = "SELECT sealed IS NULL, reason FROM serving.a_label WHERE revision_id = %s", (subject,)

        def slow(text):
            shift[0] += 60
            return infer(text)

        def fails(_text):
            shift[0] += 60
            raise UpmsError("payload_unavailable", reason="embedding_inference")

        with patch.object(cache, "clock", lambda: clock() + shift[0]):
            with patch.object(model, "query", slow):
                try:
                    self.assertTrue(self.d._embed_labels_once())
                except UpmsError as error:
                    self.fail(f"the attempt that was late is not recorded as failed: {error.to_dict()}")
            self.assertEqual(self.sql(*rows), [(True, "key_deadline")])
            self.sql("DELETE FROM serving.a_label WHERE revision_id = %s", (subject,))
            with patch.object(model, "query", fails):
                try:
                    self.assertTrue(self.d._embed_labels_once())
                except UpmsError as error:
                    self.fail(f"the old time refused the record of a failure: {error.to_dict()}")
            self.assertEqual(self.sql(*rows), [(True, "embedding_inference")])

    def test_p43r2_no_label_is_embedded_under_a_reserved_identity(self):
        """D4 §6.2 (F-B40-01): the model gets no input for a call whose identity a pending log entry holds."""
        self.create(key="cache-choice")
        with patch.object(embedding, "request_vector", wraps=embedding.request_vector) as infer:
            with patch.object(self.inst.committer, "pending_request", return_value=True):
                out = self.envelope(self.send(self.mcp, "record_coordination", request_id=new_id(), kind="commitment",
                                              key="database", value="due", declarations=NONE))
            self.assertEqual((out["error"], infer.call_count), ({"error": "idempotency_conflict"}, 0))
            self.offer(key="database")
            self.assertEqual(infer.call_count, 1)


class OfferDuringOutage(EmbeddingCase):
    def test_p37r3_an_outage_while_an_offer_is_prepared_removes_no_match(self):
        """D4 §12.1 item 1, §15 (F-B29-06): one failed answer of the KMS, for the vector of a candidate or of the named
        key. The request is refused, nothing is stored for it, and its repeat names the match of a healthy read."""
        kind = "blocker"
        healthy = self.create(key="db-choice", kind=kind)
        named = self.create(key="database", kind="commitment")
        while self.d._embed_labels_once():
            pass
        native = coordination._open

        def revision_of(key):
            return self.sql("SELECT revision_id FROM canonical.key_registry_entry WHERE key_id = %s", (key,))[0][0]

        def send(key, request):
            out = self.send(self.mcp, "record_coordination", request_id=request, kind=kind, key=key,
                            value="blocked on the database choice", declarations=NONE)
            return self.envelope(out)["error"], json.loads(out["result"] or "{}").get("key_offer")

        def matches(offer):
            return [row["revision_id"] for row in offer["similar_open_records"]]

        by_id = {"key_id": named["key_id"]}
        for key, away in (("database", healthy), (by_id, healthy), (by_id, named)):
            revision, calls, request = revision_of(away["key_id"]), [], new_id()

            def once(conn, committer, subject, purpose, sealed, revision=revision, calls=calls):
                if subject == revision and purpose == label_index._PURPOSE and not calls:
                    calls.append(purpose)
                    raise crypto.KmsUnavailable()
                return native(conn, committer, subject, purpose, sealed)

            with self.subTest(key=key, away=away["key_id"]):
                stored = self.sql("SELECT count(*) FROM canonical.idempotency")
                with patch.object(coordination, "_open", once):
                    error, _ = send(key, request)
                    self.assertEqual(calls, [label_index._PURPOSE])
                    self.assertEqual((error or {}).get("reason"), "kms", "the offer was made without the match")
                    self.assertEqual(self.sql("SELECT count(*) FROM canonical.idempotency"), stored)
                    error, offer = send(key, request)
                self.assertIsNone(error)
                self.assertIn(healthy["revision_id"], matches(offer))
                self.assertNotIn("criteria_unevaluated", offer)
        with self.subTest("a named key that the caller may not read"):
            secret, readable = revision_of(named["key_id"]), authz.readable
            args = {"kind": kind, "key": by_id, "value": "blocked", "declarations": NONE}
            with patch.object(coordination, "_open", side_effect=crypto.KmsUnavailable) as opened, \
                    patch.object(authz, "readable", lambda conn, who, ref, *more: ref != secret and readable(conn, who, ref, *more)):
                answer = coordination._prepare_offer(self.inst.committer, authz.Caller(self.ids["owner"]), self.scope,
                                                     new_id(), args, self.d.processing)
            self.assertEqual(answer, (frozenset(), None, False, None), "the outage tells that the key is there")
            opened.assert_not_called()


class OfferDuringPublication(EmbeddingCase):
    def test_p46r_offer_keeps_the_gap_from_a_candidate_opened_at_commit(self):
        kind, key, request = "ownership_claim", "coverage marker", new_id()
        args = {"kind": kind, "key": key, "value": "compare the coverage marker", "declarations": NONE}
        prepare = coordination._prepare_offer
        late = []

        def open_candidate(*values, **options):
            prepared = prepare(*values, **options)
            if values[3] == request:
                self.assertEqual(prepared[3][1], set())
                late.append(self.create(kind=kind, key=key))
                self.assertEqual(self.sql("SELECT sealed FROM serving.a_label WHERE revision_id = %s",
                                          (late[0]["key_id"],)), [])
            return prepared

        def offer():
            reply = self.send(self.mcp, "record_coordination", request_id=request, **args)
            self.assertIsNone(self.envelope(reply)["error"])
            return json.loads(reply["result"])["key_offer"]

        with patch.object(coordination, "_prepare_offer", open_candidate):
            first = offer()
        self.assertEqual([row["revision_id"] for row in first["similar_open_records"]], [late[0]["revision_id"]])
        reason = [{"criterion": "label_embedding", "reason": "stored_vector_unavailable"}]
        self.assertEqual(first.get("criteria_unevaluated"), reason)
        while self.d._embed_labels_once():
            pass
        self.assertEqual(self.sql("SELECT sealed IS NOT NULL FROM serving.a_label WHERE revision_id = %s",
                                  (late[0]["key_id"],)), [(True,)])
        again = offer()
        self.assertEqual(again["offer_id"], first["offer_id"])
        self.assertEqual(again.get("criteria_unevaluated"), reason)

    def test_p42_a_vector_published_between_comparison_and_commit_is_compared(self):
        """W-80: a readable vector publication can invalidate preparation, but no exhausted offer is committed."""
        kind = "interface_agreement"
        healthy = self.create(key="db-choice", kind=kind)
        named = self.create(key="database", kind="commitment")
        prepare = coordination._prepare_offer
        args = {"kind": kind, "value": "agreed on the database choice", "declarations": NONE}
        model = self.model_binding.get()
        by_id = {"key_id": named["key_id"]}

        def drop(away):
            self.sql("DELETE FROM serving.a_label WHERE revision_id = (SELECT revision_id FROM"
                     " canonical.key_registry_entry WHERE key_id = %s)", (away["key_id"],))

        def publish(away, *, vector=None):
            drop(away)
            if vector is not None:
                with patch.object(model, "query", return_value=vector):
                    self.assertTrue(self.d._embed_labels_once())
            else:
                self.assertTrue(self.d._embed_labels_once())

        def send(key, request):
            return self.send(self.mcp, "record_coordination", request_id=request, key=key, **args)

        def count(table):
            return self.sql(f"SELECT count(*) FROM canonical.{table}")[0][0]

        def request_rows(request):
            committer, owner = self.inst.committer, self.ids["owner"]
            binding = request_ref(committer.request_key, self.tenant, owner, request)
            return self.sql(
                "SELECT i.outcome, i.result_ref, i.log_position FROM canonical.idempotency i"
                " JOIN canonical.result_record r ON r.result_id = i.result_ref"
                " WHERE i.principal = %s AND i.request_ref = %s AND r.operation = 'record_coordination'",
                (owner, binding))

        def expect_offer(out, request, refs):
            self.assertIsNone(self.envelope(out)["error"])
            offer = json.loads(out["result"])["key_offer"]
            self.assertEqual([row["revision_id"] for row in offer["similar_open_records"]], refs)
            self.assertEqual(request_rows(request), [("committed", offer["offer_id"], None)])
            self.assertEqual(self.sql("SELECT entry_kind FROM canonical.release WHERE key_offer_ref = %s",
                                      (offer["offer_id"],)), [("content",)])
            return offer

        def during(request, change, *, every=False):
            tries = []

            def after(*values, **options):
                result = prepare(*values, **options)
                if values[3] == request:
                    tries.append(result)
                    self.assertLessEqual(len(tries), 5, "a sixth preparation would exceed the retry limit")
                    if every or len(tries) == 1:
                        change()
                return result

            return tries, patch.object(coordination, "_prepare_offer", after)

        self.assertTrue(self.d._embed_labels_once())
        self.assertTrue(self.d._embed_labels_once())
        match = [healthy["revision_id"]]
        with self.subTest("no lexical similarity"):
            request = new_id()
            drop(healthy)
            expect_offer(send("database", request), request, [])
            publish(healthy)

        for key, away, replace_vector in (("database", healthy, False), ("database", healthy, True),
                                          (by_id, named, False)):
            with self.subTest(key=key, replacement=replace_vector):
                if replace_vector:
                    publish(away, vector=-model.query("database"))
                else:
                    drop(away)
                request, before = new_id(), [count(table) for table in (
                    "result_record", "coordination", "key_registry_entry")]
                tries, cut = during(request, lambda: publish(away))
                with cut:
                    offer = expect_offer(send(key, request), request, match)
                self.assertEqual(len(tries), 2)
                self.assertEqual([count(table) for table in ("result_record", "coordination", "key_registry_entry")],
                                 [before[0] + 1, *before[1:]])
                self.assertNotIn("criteria_unevaluated", offer)
                if replace_vector:
                    self.assertFalse(tries[0][0], "the replaced vector already matched")

        for key, away in (("database", healthy), (by_id, named)):
            with self.subTest(exhaustion=key):
                request = new_id()
                before = [count(table) for table in ("idempotency", "result_record", "release")]
                tries, cut = during(request, lambda: publish(away), every=True)
                with cut, patch.object(self.inst.logged.log, "append", wraps=self.inst.logged.log.append) as append:
                    out = self.ok(self.mcp, "record_coordination", request_id=request, key=key, **args)
                append.assert_not_called()
                self.assertEqual(len(tries), 5)
                envelope = self.envelope(out)
                self.assertEqual(envelope["error"], {"error": "processing_deferred", "reason": "comparison_changed"})
                self.assertEqual((envelope["counts"], envelope["next_calls"]), ({}, []))
                self.assertEqual((out["result"], out["content"], out["right_id"]), (None, None, None))
                self.assertEqual(request_rows(request), [])
                self.assertEqual([count(table) for table in ("idempotency", "result_record", "release")],
                                 [before[0], before[1], before[2] + 1])
                self.assertEqual(self.sql(
                    "SELECT entry_kind, c_ref, e_ref, released_revisions, session_id, key_offer_ref"
                    " FROM canonical.release WHERE release_id = %s", (envelope["release_record_ref"],)),
                    [("size_only", 0, self.inst.delivery.sizer.count(out["envelope"]), [], self.mcp.session_id, None)])
                expect_offer(send(key, request), request, match)
                self.assertEqual(count("result_record"), before[1] + 1)

        with self.subTest("hidden publication has no comparison effect"):
            request = new_id()
            tries, cut = during(request, lambda: None)
            with cut:
                baseline_out = send("database", request)
                baseline = expect_offer(baseline_out, request, match)
            baseline_tries = len(tries)
            hidden = self.create(key="data store choice", kind=kind)
            readable, together = authz.readable, authz.readable_revisions
            try:
                request = new_id()
                vector = model.query("database")
                tries, cut = during(request, lambda: publish(hidden, vector=vector), every=True)
                with cut, patch.object(authz, "readable", lambda conn, caller, ref, *args:
                                       ref != hidden["revision_id"] and readable(conn, caller, ref, *args)), \
                        patch.object(authz, "readable_revisions", lambda conn, caller, refs, *args:
                                     together(conn, caller, refs, *args) - {hidden["revision_id"]}):
                    hidden_out = send("database", request)
                    offer = expect_offer(hidden_out, request, match)
                self.assertEqual([(len(tries), hidden_out["content"]), self.envelope(hidden_out)["error"]],
                                 [(baseline_tries, baseline_out["content"]), None])
                self.assertEqual({**offer, "offer_id": baseline["offer_id"]}, baseline)
            finally:
                self.close_record(hidden["revision_id"])

        with self.subTest("identifier-only match"):
            identifier = {"system": "fixture", "identifier": "W80 exact match"}
            exact = self.create(kind=kind, key=identifier)
            request = new_id()
            tries, cut = during(request, lambda: publish(healthy), every=True)
            with cut:
                offer = expect_offer(send(identifier, request), request, [exact["revision_id"]])
            self.assertEqual(len(tries), 1)
            self.assertNotIn("criteria_unevaluated", offer)
            self.close_record(exact["revision_id"])

        with self.subTest("request-local inference timeout"):
            request, release_inference, ended = new_id(), Event(), Event()

            def slow(*args, **kwargs):
                try:
                    self.assertTrue(release_inference.wait(15))
                    return np.empty(embedding.DIMENSIONS, dtype=np.float32)
                finally:
                    ended.set()

            tries, cut = during(request, lambda: None)
            with cut, patch.object(model, "query", slow), patch.object(embedding, "FOREGROUND_SECONDS", 0):
                try:
                    offer = expect_offer(send("database", request), request, [])
                finally:
                    release_inference.set()
                    self.assertTrue(ended.wait(15))
            self.assertEqual(offer["criteria_unevaluated"], [
                {"criterion": "label_embedding", "reason": "embedding_timeout"}])
            self.assertEqual(len(tries), 1)

        with self.subTest("named key became processor-ineligible before commit"):
            request = new_id()

            def publish_then_disable():
                publish(healthy)
                self.ok(self.owner, "add_restriction_tag", request_id=new_id(), target=named["key_id"], tag="embargo")

            tries, cut = during(request, publish_then_disable)
            with cut, patch.object(authz, "tags_allow", return_value=True):
                expect_offer(send(by_id, request), request, [])
            self.assertEqual(len(tries), 1)

    def test_p42r_an_offer_names_a_record_that_takes_a_compared_key_before_the_commit(self):
        """D4 §12.1 item 1 (F-P42R-02): its label is as similar as the one that was compared. If a compared vector is
        removed meanwhile, the match stays, and the offer says that not every label could be compared."""
        kind = "blocker"
        first = self.create(key={"system": "fixture", "identifier": new_id()}, kind=kind,
                            choice={"new": {"label": "db-choice", "language": "en"}})
        while self.d._embed_labels_once():
            pass
        prepare = coordination._prepare_offer

        def offered(between):
            def then(*arguments, **options):
                try:
                    return prepare(*arguments, **options)
                finally:
                    while todo:
                        todo.pop()()

            todo = [between]
            with patch.object(coordination, "_prepare_offer", then):
                _, offer = self.offer(key="database", kind=kind)
            return [row["revision_id"] for row in offer["similar_open_records"]], offer.get("criteria_unevaluated")

        args, choice = self.offer(key={"key_id": first["key_id"]}, kind=kind)
        second = []

        def reuse():
            answer = self.write(args, choice, {"reuse": first["key_id"]})
            self.assertIsNone(answer["error"])
            second.append(answer["result"]["revision_id"])

        self.assertEqual(offered(reuse), ([first["revision_id"], *second], None))
        self.assertEqual(len(second), 1)
        both = [first["revision_id"], *second]
        self.assertEqual(offered(lambda: self.sql("DELETE FROM serving.a_label")),
                         (both, [{"criterion": "label_embedding", "reason": "stored_vector_unavailable"}]))
        self.assertEqual(offered(lambda: None)[0], [], "the label alone is not similar")


class ProtectedOffer(EmbeddingCase):
    def test_T55_C04_protected_first_offer_never_calls_model(self):
        candidate = self.create(key="db-choice")
        self.assertTrue(self.d._embed_labels_once())
        model = self.model_binding.get()
        with patch.object(model, "query", wraps=model.query) as infer:
            for conn in (self.mcp, self.owner):         # nobody names a tag while recording (W-111): no offer, no model
                out = self.send(conn, "record_coordination", request_id=new_id(), kind="commitment", key="database",
                                value="implementation due", declarations=NONE, restriction_tags=["embargo"])
                self.assertEqual(self.envelope(out)["error"]["error"], "plan_invalid")
                self.assertIsNone(out["result"])
            infer.assert_not_called()
        # A readable registry entry can still be ineligible for the processor.
        self.ok(self.owner, "add_restriction_tag", request_id=new_id(), target=candidate["key_id"], tag="embargo")
        with (patch.object(authz, "tags_allow", return_value=True),
              patch.object(model, "query", wraps=model.query) as infer):
            _, offer = self.offer(key="database")
            # The untagged request is embedded (round six, F-I10B6-C01), so the candidate is
            # left out because its tags are not satisfied, not because no inference ran.
            self.assertEqual([call.args[0] for call in infer.call_args_list], ["database"])
            self.assertNotIn(candidate["revision_id"], {item["revision_id"] for item in offer["similar_open_records"]})


class SaturatedOffer(EmbeddingCase):
    def test_T55_C02_saturated_offer_leaves_capture_and_barrier_available(self):
        candidate = self.create(key="multiprocess database")
        self.assertTrue(self.d._embed_labels_once())
        model = self.model_binding.get()
        self.d.processing.enter("ordinary")
        try:
            with patch.object(model, "query", wraps=model.query) as infer:
                _, offer = self.offer(key="multiprocess storage")
                infer.assert_not_called()
                self.assertIn(candidate["revision_id"], {item["revision_id"] for item in offer["similar_open_records"]})
                source = self.capture_text("Capture while the processing lane is occupied.")
                self.assertTrue(self.inst.store.exists(source))
                self.policy(["upms.lang"])
        finally:
            self.d.processing.leave("ordinary", 0)

class StalledOffer(EmbeddingCase):
    def test_T55_C02_stalled_offer_times_out_without_holding_the_committer(self):
        candidate = self.create(key="db-choice")
        self.assertTrue(self.d._embed_labels_once())
        entered, allow_timeout, release, finished, progressed = (Event() for _ in range(5))
        observed = {}
        model = self.model_binding.get()
        native = model.query

        def stalled(label, *, options=None):
            observed["options"] = options
            entered.set()
            try:
                release.wait(10)
                return native(label)
            finally:
                finished.set()

        class Deadline(Event):
            def wait(self, seconds=None):
                observed["timeout"] = seconds
                allow_timeout.wait(10)
                return False

        def capture_and_barrier():
            source = self.capture_text("Capture while foreground label inference is stalled.")
            self.policy(["upms.lang"])
            progressed.set()
            return source

        with patch.object(embedding, "Event", Deadline), patch.object(model, "query", side_effect=stalled):
            with ThreadPoolExecutor(max_workers=2) as executor:
                offer = executor.submit(self.offer, key="database")
                try:
                    self.assertTrue(entered.wait(5), "the real foreground inference path did not start")
                    priority = executor.submit(capture_and_barrier)
                    self.assertTrue(progressed.wait(3), "capture and the scope barrier must commit during inference")
                    self.assertTrue(self.inst.store.exists(priority.result()))
                    allow_timeout.set()
                    _, result = offer.result(timeout=5)
                    self.assertFalse(finished.is_set(), "a timed-out offer must return before native inference exits")
                    self.assertTrue(observed["options"].terminate, "timeout must cancel native inference")
                    self.assertEqual(observed["timeout"], embedding.FOREGROUND_SECONDS)
                    self.assertEqual(self.d.processing.cut()[2]["index_in_flight"], 1)
                    self.assertNotIn(candidate["revision_id"],
                                     {item["revision_id"] for item in result["similar_open_records"]})
                finally:
                    allow_timeout.set()
                    release.set()
                    if entered.is_set():
                        finished.wait(5)

class LabelManifest(EmbeddingCase):
    def test_T55_F1_man_stored_labels_have_a_committed_manifest_before_inference(self):
        candidate = self.create(key="persisted coordination label")
        model = self.model_binding.get()
        native = model.query
        inputs = []

        def observe(label, **kwargs):
            inputs.extend(self.sql(
                "SELECT m.processor_identity, m.input_revisions, p.outcome FROM canonical.processing p"
                " JOIN canonical.input_manifest m ON m.manifest_id = p.input_manifest_ref"
                " WHERE p.processing_kind = 'label_embedding' ORDER BY p.commit_position DESC LIMIT 1"))
            return native(label, **kwargs)

        with patch.object(model, "query", side_effect=observe):
            self.assertTrue(self.d._embed_labels_once())
        self.assertEqual(len(inputs), 1)
        processor, refs, outcome = inputs[0]
        self.assertEqual(processor, "upms.e5@" + embedding.MODEL_SHA256)
        self.assertEqual([(item["revision_id"], item["fields"]) for item in refs], [(candidate["key_id"], ["labels"])])
        self.assertEqual(outcome, "uncertain")
        self.assertEqual(self.sql("SELECT outcome FROM canonical.processing WHERE output_ref = %s"
                                  " AND processing_kind = 'label_embedding'", (candidate["key_id"],)), [("completed",)])
        sealed, = self.sql("SELECT sealed FROM serving.a_label WHERE revision_id = %s", (candidate["key_id"],))[0]
        self.assertNotIn(b"persisted coordination label", bytes(sealed))
        with patch.object(model, "query", wraps=model.query) as infer:
            self.line(candidate["revision_id"])
            infer.assert_not_called()


class RoundOneA(EmbeddingCase):
    def test_X27_C01_tagged_revisions_and_their_renderings_leave_other_vectors_publishable(self):
        self.build(tier="A")
        self.build(tier="A", embedding_version=2)
        blocked = self.capture_text("Blocked material.")
        allowed = self.capture_text("An eligible event.")
        rendered = self.applied_rendering(blocked)
        self.ok(self.owner, "add_restriction_tag", request_id=new_id(), target=blocked, tag="embargo")
        for mode in (APPEND, REBUILD):
            with self.subTest(mode=mode):
                try:
                    seg = self.build(mode, tier="A", embedding_version=2)
                except UpmsError as error:
                    self.fail(f"{mode} must publish eligible revisions, got {error.to_dict()}")
                refs = {loc.revision for loc, _ in self.rows(embedding.VERSIONS[2], physical=True)}
                self.assertEqual(refs & {allowed, blocked}, {allowed})
                coverage, = self.sql("SELECT m.input_coverage FROM canonical.processing p"
                                     " JOIN canonical.input_manifest m ON m.manifest_id = p.input_manifest_ref"
                                     " WHERE p.output_ref = %s", (seg.identity,))[0]
                self.assertTrue({(blocked, "processor_ineligible"), (rendered, "processor_ineligible")}
                                <= {(item["revision_id"], item["reason"]) for item in coverage["excluded"]})
        try:
            self.build(APPEND, tier="A")
        except UpmsError as error:
            self.fail(f"served APPEND must publish eligible revisions, got {error.to_dict()}")
        self.assertEqual(self.ok(self.owner, "status")["coverage"]["unindexed_spans"]["A"], 1)

    def test_X27_C03_merge_and_same_version_rebuild_reuse_prior_vectors(self):
        import numpy as np

        first = self.capture_text("A source already embedded.")
        self.build(tier="A")
        before = {loc.revision: vector for loc, vector in self.rows(embedding.SERVED, physical=True)}[first]
        # An explicit REBUILD re-embeds from canonical text (F-C10B-R02); see
        # RoundTwoCarry.test_X27_R02_explicit_rebuild_reembeds_every_span.
        for mode in (MERGE,):
            with self.subTest(mode=mode):
                text = "One fresh passage for " + mode + "."
                second = self.capture_text(text)
                self.build(APPEND, tier="A")
                model = self.model_binding.get()
                with patch.object(model, "passage", wraps=model.passage) as infer:
                    self.build(mode, tier="A")
                infer.assert_not_called()
                vectors = {loc.revision: vector for loc, vector in self.rows(embedding.SERVED, physical=True)}
                np.testing.assert_array_equal(before, vectors[first])
                self.assertIn(second, vectors)

    def test_CH2_C07_overlong_rendering_windows_and_other_vectors_publish(self):
        first = self.capture_text("He fixed it yesterday.")
        second = self.capture_text("An independent original vector.")
        render = self.envelope(self.ok(
            self.mcp, "add_rendering", request_id=new_id(), of_revision=first, of_span=0,
            declarations=[{"kind": "none"}],
            edits=[{"insert_at": 2, "text": " the" * 600,
                    "link_ref": first, "basis": "Author context"}]))["result"]["revision_id"]
        seg = self.build(tier="A", embedding_version=2)
        physical = [loc for loc, _ in self.rows(embedding.VERSIONS[2], physical=True)]
        self.assertGreater(sum(loc.rendering == render for loc in physical), 1)
        self.assertTrue({first, second} <= {loc.revision for loc in physical})
        coverage, = self.sql("SELECT output_coverage FROM canonical.processing WHERE output_ref = %s",
                             (seg.identity,))[0]
        self.assertEqual(coverage["unprocessed"], [])

    def test_CH2_C08_served_worker_fields_match_manifest_and_processor_hash(self):
        revision = self.capture_text("A version one input.")
        indexer = LocalIndexer(self)
        indexer.call("index_begin", scope=self.scope, mode=REBUILD, tier="A", lane="ordinary")
        self.addCleanup(indexer.call, "index_abort")
        page = indexer.call("index_fields", unit=revision)
        self.assertIsNone(page["next_offset"])
        fields = json.loads(bytes.fromhex(page["chunk"]))
        self.assertNotIn("channel", fields)
        processor, inputs = self.sql("SELECT processor_identity, input_revisions FROM canonical.input_manifest"
                                     " ORDER BY commit_position DESC LIMIT 1")[0]
        self.assertEqual(processor, "upms.e5@" + embedding.MODEL_SHA256)
        self.assertEqual(next(item["fields"] for item in inputs if item["revision_id"] == revision), ["payload"])


class Projection(EmbeddingCase):
    def test_X27_C03_projection_refuses_before_inference_and_append_fits(self):
        first = self.capture_text("An incumbent source.")
        self.build(tier="A")
        second = self.capture_text("A second published source.")
        incumbent = self.build(APPEND, tier="A")
        ids = {seg.identity for seg in self.descriptors()}
        pending = self.capture_text("An additional eligible source.")
        model = self.model_binding.get()
        with (patch.object(similarity, "MAX_BODY_BYTES", 2400),
              patch.object(model, "passage", wraps=model.passage) as infer):
            with self.assertRaises(UpmsError) as refused:
                self.build(MERGE, tier="A")
            self.assertEqual(refused.exception.fields.get("reason"), "merge_not_due")
            infer.assert_not_called()
            self.assertEqual({seg.identity for seg in self.descriptors()}, ids)
            appended = self.builder().run_scheduled(self.scope, APPEND, tier="A", lane="ordinary")
            self.assertGreater(appended.first, incumbent.last)
            infer.assert_called_once()
        self.assertEqual({loc.revision for loc, _ in self.rows(embedding.SERVED, physical=True)},
                         {first, second, pending})


class CorrectedStaging(EmbeddingCase):
    def test_CH3_A02_correction_cleans_abandoned_bodies_with_or_without_publication(self):
        for published in (False, True):
            with self.subTest(published=published):
                target = self.capture_text("Correct this staged vector.")
                incumbent = self.build(tier="A") if published else None
                self.inst.failpoints = delivery.Failpoints({"processing.after_input_before_outcome": "fail"})
                staged = []
                with self.assertRaises(delivery._Injected):
                    self.build(tier="A", before_publish=lambda segment: staged.append(segment.identity))
                staged_id, = staged
                expected_before = {staged_id} if incumbent is None else {staged_id, incumbent.identity}
                self.assertEqual({body for body, in self.sql("SELECT segment_id FROM serving.a_body")},
                                 expected_before)
                self.inst.failpoints = delivery.Failpoints()
                self.applied("correct", target, conn=self.owner, replacement="Use the corrected vector.")
                self.inst.purge.tick()
                remaining = {body for body, in self.sql("SELECT segment_id FROM serving.a_body")}
                self.assertNotIn(staged_id, remaining, "correction must remove unpublished vector bodies")
                self.assertEqual(remaining, {seg.identity for seg in self.descriptors()})
                self.assertEqual(len(remaining), int(published))
                self.assertIn(self.sql("SELECT state FROM canonical.key_inventory WHERE subject_ref = %s",
                                       (staged_id,))[0][0], {"retired", "destroy_pending", "destroyed"})


class SegmentSelection(EmbeddingCase):
    def test_CH3_V6_C06_corrected_source_rewrites_later_rendering_segment(self):
        source = self.capture_text("He fixed it yesterday.")
        link = self.capture_text("A separate context link still available after the correction.")
        self.build(tier="A", embedding_version=2)
        render = self.applied_rendering(source, link=link)
        later = self.build(APPEND, tier="A", embedding_version=2)
        v2 = embedding.VERSIONS[2]
        self.assertIn(render, {loc.rendering for loc, _ in self.rows(v2, physical=True)})
        self.applied("correct", source, conn=self.owner, replacement="She fixed it yesterday.")
        self.assertIn(render, {loc.rendering for loc, _ in self.rows(v2, physical=True)})
        self.assertNotIn(render, {loc.rendering for loc, _ in self.rows(v2)})
        self.assertIn((later.identity,), self.sql("SELECT segment_id FROM serving.a_rewrite"))
        for _ in range(2):
            self.inst.purge.tick()
        self.assertNotIn(render, {loc.rendering for loc, _ in self.rows(v2, physical=True)})
        self.assertIn(link, {loc.revision for loc, _ in self.rows(v2, physical=True)})

    def test_CH3_V6_C06_deleted_edit_link_selects_later_A_segment(self):
        source = self.capture_text("An authored source that survives.")
        link = self.capture_text("A link target separate from the source.")
        self.build(tier="A", embedding_version=2)
        render = self.applied_rendering(source, link=link)
        later = self.build(APPEND, tier="A", embedding_version=2)
        receipt = self.drop([link], self.owner)
        refs, = self.sql("SELECT rewrite_segments FROM canonical.deletion WHERE deletion_id = %s",
                         (receipt["deletion_id"],))[0]
        self.assertIn(later.identity, refs)
        self.finish_purge(receipt["deletion_id"])
        self.assertNotIn(later.identity, {seg.identity for seg in self.descriptors()})
        surfaces, = self.sql("SELECT surfaces FROM canonical.deletion WHERE deletion_id = %s",
                             (receipt["deletion_id"],))[0]
        self.assertIn(("A", "complete"), {(surface["surface"], surface["state"]) for surface in surfaces})
        v2 = embedding.VERSIONS[2]
        self.assertIn(render, {loc.rendering for loc, _ in self.rows(v2, physical=True)})
        self.assertNotIn(link, {loc.revision for loc, _ in self.rows(v2, physical=True)})


class RoundTwoLabels(EmbeddingCase):
    """Round-two repairs on the stored-label and foreground-label paths (Claude's own, D-147)."""

    def test_T55_R01_overlong_label_is_recorded_once_and_later_labels_embed(self):
        too_long = self.create(key="㌕" * 200)
        ordinary = self.create(key="ordinary coordination label")
        self.assertTrue(self.d._embed_labels_once())
        self.assertTrue(self.d._embed_labels_once())
        # Nothing is left: the over-long label is not attempted again.
        self.assertFalse(self.d._embed_labels_once())
        rows = dict((rev, (vector_absent, reason)) for rev, vector_absent, reason in self.sql(
            "SELECT revision_id, sealed IS NULL, reason FROM serving.a_label WHERE revision_id = ANY(%s)",
            ([too_long["key_id"], ordinary["key_id"]],)))
        self.assertEqual(rows, {too_long["key_id"]: (True, "embedding_input_too_long"),
                                ordinary["key_id"]: (False, None)})
        outcomes = sorted(outcome for (outcome,) in self.sql(
            "SELECT p.outcome FROM canonical.processing p"
            " JOIN canonical.input_manifest m ON m.manifest_id = p.input_manifest_ref"
            " WHERE p.processing_kind = 'label_embedding' AND m.input_revisions @> %s::jsonb",
            (json.dumps([{"revision_id": too_long["key_id"]}]),)))
        self.assertEqual(outcomes, ["failed", "uncertain"])

    def test_T55_R04_saturated_offer_says_the_embedding_criterion_was_not_evaluated(self):
        self.create(key="multiprocess database")
        self.assertTrue(self.d._embed_labels_once())
        self.d.processing.enter("ordinary")
        try:
            _, offer = self.offer(key="multiprocess storage")
        finally:
            self.d.processing.leave("ordinary", 0)
        # The shared database may also hold a refused label, so the population reason can
        # appear beside the saturation reason; the saturation must be reported.
        self.assertIn({"criterion": "label_embedding", "reason": "worker_saturated"},
                      offer["criteria_unevaluated"])
        _, evaluated = self.offer(key="multiprocess storage")
        # The class shares its database, so another test's refused label may still make the
        # comparison incomplete; a free lane is never reported as saturated.
        self.assertNotIn({"criterion": "label_embedding", "reason": "worker_saturated"},
                         evaluated.get("criteria_unevaluated") or [])

    def test_T55_A03_foreground_label_inference_stops_at_the_disk_reserve(self):
        self.create(key="db-choice")
        self.assertTrue(self.d._embed_labels_once())
        model = self.model_binding.get()
        with (patch.object(archive.os, "statvfs", return_value=Mock(f_bavail=0, f_frsize=1)),
              patch.object(model, "query", wraps=model.query) as infer):
            self.inst.committer.disk.refresh()
            self.send(self.mcp, "record_coordination", request_id=new_id(), kind="commitment",
                      key="database", value="implementation due", declarations=NONE)
            infer.assert_not_called()
        self.inst.committer.disk.refresh()


class RoundTwoCarry(EmbeddingCase):
    def test_X27_R02_corrupt_prior_body_is_rebuilt_from_canonical_text(self):
        first = self.capture_text("A source in the damaged segment.")
        damaged = self.build(tier="A")
        second = self.capture_text("A source added after the damage.")
        self.build(APPEND, tier="A")
        self.sql("UPDATE serving.a_body SET postings = overlay(postings placing '\\x00'::bytea"
                 " from octet_length(postings) - 8) WHERE segment_id = %s", (damaged.identity,))
        with self.assertRaises(UpmsError):
            self.builder().run_scheduled(self.scope, MERGE, tier="A")
        self.assertIn(damaged.identity, {seg.identity for seg in self.descriptors()})
        self.jobs.queue(self.scope, new_id(), "A")
        rebuilt = self.build(REBUILD, tier="A")
        self.assertNotEqual(rebuilt.identity, damaged.identity)
        self.assertEqual({loc.revision for loc, _ in self.rows(embedding.SERVED, physical=True)}, {first, second})

    def test_X27_R02_explicit_rebuild_reembeds_every_span(self):
        first = self.capture_text("A source already embedded.")
        self.build(tier="A")
        second = self.capture_text("Another source.")
        model = self.model_binding.get()
        with patch.object(model, "passage", wraps=model.passage) as infer:
            self.build(REBUILD, tier="A")
        rows = self.rows(embedding.SERVED, physical=True)
        # The class shares its database, so earlier tests may have added spans. A REBUILD
        # re-embeds every surviving one: no vector is carried from the prior body.
        self.assertEqual(len(infer.call_args_list), len(rows))
        self.assertLessEqual({first, second}, {loc.revision for loc, _ in rows})

    def test_X27_R03_overcap_merge_is_refused_before_any_commit(self):
        self.capture_text("An incumbent source.")
        self.build(tier="A")
        self.capture_text("A further source.")
        self.build(APPEND, tier="A")
        incumbent = {seg.identity for seg in self.descriptors()}
        before = self.sql("SELECT count(*) FROM canonical.processing")[0][0]
        with patch.object(similarity, "MAX_BODY_BYTES", 16):
            with self.assertRaises(UpmsError) as refused:
                self.build(MERGE, tier="A")
        self.assertEqual(refused.exception.to_dict(),
                         {"error": "processing_deferred", "reason": "merge_not_due"})
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.processing")[0][0], before)
        self.assertEqual({seg.identity for seg in self.descriptors()}, incumbent)


class RoundThreeLabels(EmbeddingCase):
    """Round-three repairs (Claude's own, D-147): transient failures and reported availability."""

    def test_T55_A02_transient_failure_is_retried_after_backoff_and_does_not_block_others(self):
        flaky = self.create(key="flaky coordination label")
        steady = self.create(key="steady coordination label")
        model = self.model_binding.get()
        native = model.query
        failed = []

        def once(label, **kwargs):
            if not failed:
                failed.append(label)
                raise UpmsError("payload_unavailable", reason="embedding_inference")
            return native(label, **kwargs)

        with patch.object(model, "query", side_effect=once):
            self.assertTrue(self.d._embed_labels_once())
            self.assertTrue(self.d._embed_labels_once())
        rows = dict((rev, (sealed_absent, reason, retry)) for rev, sealed_absent, reason, retry in self.sql(
            "SELECT revision_id, sealed IS NULL, reason, retry_after IS NOT NULL FROM serving.a_label"
            " WHERE revision_id = ANY(%s)", ([flaky["key_id"], steady["key_id"]],)))
        self.assertEqual(rows, {flaky["key_id"]: (True, "embedding_inference", True),
                                steady["key_id"]: (False, None, False)})
        # Not yet due: nothing is pending.
        self.assertFalse(self.d._embed_labels_once())
        self.sql("UPDATE serving.a_label SET retry_after = clock_timestamp() - interval '1 second'"
                 " WHERE revision_id = %s", (flaky["key_id"],))
        self.assertTrue(self.d._embed_labels_once())
        self.assertEqual(self.sql("SELECT sealed IS NULL, reason, retry_after FROM serving.a_label"
                                  " WHERE revision_id = %s", (flaky["key_id"],)), [(False, None, None)])

    def test_T55_A03_pending_stored_vector_is_reported_as_unevaluated(self):
        self.create(key="unembedded database")
        _, pending = self.offer(key="unembedded storage")
        self.assertIn({"criterion": "label_embedding", "reason": "stored_vector_unavailable"},
                      pending.get("criteria_unevaluated") or [])
        while self.d._embed_labels_once():
            pass
        _, complete = self.offer(key="unembedded storage")
        self.assertNotIn("criteria_unevaluated", complete)


class LabelsInAnOutage(EmbeddingCase):
    def test_p84_a_label_that_meets_an_outage_of_the_key_store_waits_and_comes_back(self):
        """D4 §§5.2, 9.2, 23 (F-CE-01): each try is an attempt with its manifest, and one that is known to have failed is
        recorded as failed. So a step every half second must not be a try. What waits is reported (§12.1)."""
        while self.d._embed_labels_once():
            pass
        kms, cache = self.inst.committer.kms, self.inst.committer.key_cache
        self.addCleanup(setattr, kms, "available", True)

        def away():
            with cache._lock:
                cache._entries.clear()                  # as if the minute of every key had passed
            kms.available = False

        def step():
            """One step as the daemon's loop makes it: what is refused is logged, and the next step comes."""
            try:
                return self.d._embed_labels_once()
            except UpmsError as error:
                return error.to_dict()

        def attempts(subject):
            return sorted(self.sql(
                "SELECT p.outcome, p.output_coverage->>'reason' FROM canonical.processing p JOIN canonical.input_manifest m"
                " ON m.manifest_id = p.input_manifest_ref WHERE m.input_revisions->0->>'revision_id' = %s", (subject,)))

        for place in ("before the label is opened", "before its vector is sealed"):
            with self.subTest(place):
                kms.available = True
                opening = place == "before the label is opened"
                kind = "blocker" if opening else "commitment"          # an offer is compared with all of its kind
                subject = self.create(key=f"outage database {kind}", kind=kind)["key_id"]

                def cut(point):
                    if point == "processing.after_input_before_outcome":
                        away()

                if opening:
                    away()
                with patch.object(self.inst, "failpoints", Mock(hit=cut)):
                    for tries, wait in ((1, 30), (2, 60), (3, 120)):
                        stepped = [step() for _ in range(10)]
                        self.assertEqual(stepped, [True] + [False] * 9)
                        self.assertEqual(attempts(subject), [("failed", "kms")] * tries + [("uncertain", None)] * tries)
                        (reason, sealed, left), = self.sql(
                            "SELECT reason, sealed, extract(epoch FROM retry_after - clock_timestamp())::float"
                            " FROM serving.a_label WHERE revision_id = %s", (subject,))
                        self.assertEqual((reason, sealed, left is None), ("kms", None, False))
                        self.assertTrue(wait - 25 < left <= wait, left)
                        self.sql("UPDATE serving.a_label SET retry_after = clock_timestamp() - interval '1 second'"
                                 " WHERE revision_id = %s", (subject,))
                        kms.available = not opening             # the second outage begins anew in each try
                kms.available = True
                limitation = {"criterion": "label_embedding", "reason": "stored_vector_unavailable"}
                _, offer = self.offer(key="outage storage", kind=kind)
                self.assertIn(limitation, offer.get("criteria_unevaluated") or [])
                self.assertEqual([self.d._embed_labels_once() for _ in range(2)], [True, False])
                self.assertIn(("completed", None), attempts(subject))
                _, offer = self.offer(key="outage storage", kind=kind)
                self.assertNotIn("criteria_unevaluated", offer)


class RoundThreeCarry(EmbeddingCase):
    def test_X27_A01_carried_plaintext_is_released_before_new_inputs_are_embedded(self):
        import gc
        import weakref

        self.capture_text("A vector that a MERGE will carry.")
        self.build(tier="A")
        self.capture_text("A second source for the merge.")
        self.build(APPEND, tier="A")
        native_vectors = similarity.vectors
        refs = []

        def tracked(*args, **kwargs):
            for locator, vector in native_vectors(*args, **kwargs):
                refs.append(weakref.ref(vector))
                yield locator, vector

        def observe(_):
            gc.collect()
            self.assertTrue(refs)
            self.assertTrue(all(ref() is None for ref in refs))

        model = self.model_binding.get()
        with (patch.object(similarity, "vectors", side_effect=tracked),
              patch.object(model, "passage", wraps=model.passage) as infer):
            self.build(MERGE, tier="A", before_publish=observe)
        infer.assert_not_called()


class RoundFourLabels(EmbeddingCase):
    """Round-four repairs (Claude's own, D-147)."""

    def test_T55_R4A01_high_attempt_failure_still_advances_and_later_labels_progress(self):
        worn = self.create(key="worn coordination label")
        self.sql("INSERT INTO serving.a_label (tenant_id, revision_id, binding, reason, retry_after, attempts)"
                 " VALUES (%s, %s, %s, 'embedding_inference', clock_timestamp() - interval '1 second', 1020)",
                 (self.tenant, worn["key_id"], label_index._PURPOSE))
        model = self.model_binding.get()
        with patch.object(model, "query",
                          side_effect=UpmsError("payload_unavailable", reason="embedding_inference")):
            self.assertTrue(self.d._embed_labels_once())
        (due_later, attempts), = self.sql(
            "SELECT retry_after > clock_timestamp(), attempts FROM serving.a_label WHERE revision_id = %s",
            (worn["key_id"],))
        self.assertTrue(due_later)
        self.assertEqual(attempts, 1021)
        fresh = self.create(key="fresh coordination label")
        self.assertTrue(self.d._embed_labels_once())
        self.assertEqual(self.sql("SELECT sealed IS NOT NULL FROM serving.a_label WHERE revision_id = %s",
                                  (fresh["key_id"],)), [(True,)])

    def test_p46_retried_offer_keeps_a_readable_missing_input(self):
        self.create(key="notification policy", kind="blocker")
        while self.d._embed_labels_once():
            pass
        missing = self.create(key="db-choice", kind="blocker")
        args = {"kind": "blocker", "key": "database", "value": "implementation due",
                "declarations": NONE}
        request = new_id()
        first = json.loads(self.send(self.mcp, "record_coordination", request_id=request, **args)["result"])
        limitation = {"criterion": "label_embedding", "reason": "stored_vector_unavailable"}
        self.assertNotIn(missing["revision_id"], {row["revision_id"] for row in first["key_offer"]["similar_open_records"]})
        self.assertEqual(first["key_offer"].get("criteria_unevaluated"), [limitation])
        # The class shares its database: make any waiting retry due, then embed everything.
        self.sql("UPDATE serving.a_label SET retry_after = clock_timestamp() - interval '1 second'"
                 " WHERE retry_after IS NOT NULL")
        while self.d._embed_labels_once():
            pass
        retried = json.loads(self.send(self.mcp, "record_coordination", request_id=request, **args)["result"])
        self.assertEqual(retried["key_offer"]["offer_id"], first["key_offer"]["offer_id"])
        self.assertEqual(retried["key_offer"].get("criteria_unevaluated"), [limitation])
        self.assertEqual(retried["key_offer"]["similar_open_records"], first["key_offer"]["similar_open_records"])
        _, fresh = self.offer(**args)
        self.assertIn(missing["revision_id"], {row["revision_id"] for row in fresh["similar_open_records"]})
        self.policy(["upms.lang"])
        replay = self.send(self.mcp, "record_coordination", offer_ref=first["key_offer"]["offer_id"])
        self.assertEqual(json.loads(replay["result"])["key_offer"].get("criteria_unevaluated"), [limitation])
        restricted = self.ok(self.owner, "add_restriction_tag", request_id=new_id(),
                             target=missing["revision_id"], tag="embargo")
        self.assertEqual(restricted["outcome"], "committed")
        hidden = self.send(self.mcp, "record_coordination", offer_ref=first["key_offer"]["offer_id"])
        self.assertNotIn("criteria_unevaluated", json.loads(hidden["result"])["key_offer"])
        self.assertNotIn(missing["revision_id"], hidden["content"])

    def test_p46_retried_offer_keeps_a_missing_named_key_only_while_readable(self):
        kind = "interface_agreement"
        candidate = self.create(key={"system": "fixture", "identifier": new_id()}, kind=kind,
                                choice={"new": {"label": "db-choice", "language": "en"}})
        while self.d._embed_labels_once():
            pass
        named = self.create(key="database")
        _, first = self.offer(key={"key_id": named["key_id"]}, kind=kind)
        limitation = {"criterion": "label_embedding", "reason": "stored_vector_unavailable"}
        self.assertEqual(first.get("criteria_unevaluated"), [limitation])
        while self.d._embed_labels_once():
            pass
        _, fresh = self.offer(key={"key_id": named["key_id"]}, kind=kind)
        self.assertIn(candidate["revision_id"], {row["revision_id"] for row in fresh["similar_open_records"]})

        def redeliver():
            out = self.send(self.mcp, "record_coordination", offer_ref=first["offer_id"])
            return json.loads(out["result"])["key_offer"]

        self.assertEqual(redeliver().get("criteria_unevaluated"), [limitation])
        restricted = self.ok(self.owner, "add_restriction_tag", request_id=new_id(),
                             target=named["key_id"], tag="embargo")
        self.assertEqual(restricted["outcome"], "committed")
        self.assertNotIn("criteria_unevaluated", redeliver())


class RoundFiveLabels(EmbeddingCase):
    """Round-five repair (Claude's own, D-147): the released flag uses release-time inputs only."""

    def test_T55_R5A01_initially_unflagged_offer_reports_a_later_unavailable_candidate(self):
        self.create(key="complete label alpha")
        self.sql("UPDATE serving.a_label SET retry_after = clock_timestamp() - interval '1 second'"
                 " WHERE retry_after IS NOT NULL")
        while self.d._embed_labels_once():
            pass
        args = {"kind": "commitment", "key": "complete label beta", "value": "implementation due",
                "declarations": NONE}
        request = new_id()
        first = json.loads(self.send(self.mcp, "record_coordination", request_id=request, **args)["result"])
        self.assertNotIn("criteria_unevaluated", first["key_offer"])
        # A readable candidate without a stored vector appears after the offer was stored.
        self.create(key="late label gamma")
        out = self.send(self.mcp, "record_coordination", request_id=request, **args)
        retried = json.loads(out["result"])
        self.assertEqual(retried["key_offer"]["offer_id"], first["key_offer"]["offer_id"])
        self.assertIn({"criterion": "label_embedding", "reason": "stored_vector_unavailable"},
                      retried["key_offer"].get("criteria_unevaluated") or [])
        # The text carries the limitation too (D4 §10.5, D1 F-49).
        self.assertIn("\nNot evaluated: label_embedding (stored_vector_unavailable).\n", out["content"])


class RoundSixLabels(EmbeddingCase):
    """Round-six repairs (Claude's own, D-147): released diagnostics depend on release-time inputs only.

    Each test compares two histories that differ only in a candidate that is no longer
    open when the offers are retried: the retried diagnostics must be the same."""

    def retry(self, request, args):
        out = json.loads(self.send(self.mcp, "record_coordination", request_id=request, **args)["result"])
        return out["key_offer"].get("criteria_unevaluated") or []

    def open_count(self, kind):
        return self.sql("SELECT count(*) FROM canonical.coordination WHERE coord_kind = %s AND status = 'open'",
                        (kind,))[0][0]

    def test_T55_R6A01_named_key_flag_is_the_same_without_the_former_candidate(self):
        kind = "ownership_claim"
        self.assertEqual(self.open_count(kind), 0)
        named = self.create(key="named label kappa")       # its stored vector is still pending
        args = {"kind": kind, "key": {"key_id": named["key_id"]}, "value": "owned by the test",
                "declarations": NONE}
        without = new_id()
        json.loads(self.send(self.mcp, "record_coordination", request_id=without, **args)["result"])
        former = self.create(key="claim label lambda", kind=kind)
        with_former = new_id()
        json.loads(self.send(self.mcp, "record_coordination", request_id=with_former, **args)["result"])
        self.assertIsNone(self.close_record(former["revision_id"], to_status="withdrawn")["error"])
        self.assertEqual(self.open_count(kind), 0)
        released = self.retry(with_former, args), self.retry(without, args)
        self.assertEqual(released[0], released[1])
        # With no readable candidate there is nothing to compare, so the named key alone
        # leaves the criterion complete.
        self.assertNotIn({"criterion": "label_embedding", "reason": "stored_vector_unavailable"}, released[0])

    def test_T55_R6A02_stored_saturation_reason_is_the_same_without_the_former_candidate(self):
        kind = "interface_agreement"
        self.assertEqual(self.open_count(kind), 0)
        args = {"kind": kind, "key": "saturated label mu", "value": "agreed interface",
                "declarations": NONE}

        def saturated_offer():
            request = new_id()
            self.d.processing.enter("ordinary")
            try:
                json.loads(self.send(self.mcp, "record_coordination", request_id=request, **args)["result"])
            finally:
                self.d.processing.leave("ordinary", 0)
            return request

        without = saturated_offer()
        former = self.create(key="saturated label nu", kind=kind)
        self.sql("UPDATE serving.a_label SET retry_after = clock_timestamp() - interval '1 second'"
                 " WHERE retry_after IS NOT NULL")
        while self.d._embed_labels_once():
            pass
        with_former = saturated_offer()
        self.assertIsNone(self.close_record(former["revision_id"], to_status="withdrawn")["error"])
        self.assertEqual(self.open_count(kind), 0)
        released = self.retry(with_former, args), self.retry(without, args)
        self.assertEqual(released[0], released[1])
        self.assertIn({"criterion": "label_embedding", "reason": "worker_saturated"}, released[0])

    def test_T55_R6A03_change_between_assembly_and_validation_releases_the_current_flag(self):
        candidate = self.create(key="assembly label xi")
        self.sql("UPDATE serving.a_label SET retry_after = clock_timestamp() - interval '1 second'"
                 " WHERE retry_after IS NOT NULL")
        while self.d._embed_labels_once():
            pass
        args = {"kind": "commitment", "key": "assembly label omicron", "value": "implementation due",
                "declarations": NONE}
        request = new_id()
        self.assertEqual(self.retry(request, args), [])
        point = "release.after_assemble_before_commit"
        held = delivery.Failpoints({point: "hold"})
        self.inst.delivery.failpoints = held
        try:
            with ThreadPoolExecutor() as pool:
                future = pool.submit(self.retry, request, args)
                try:
                    for _ in range(500):
                        if held.fired or future.done():
                            break
                        Event().wait(0.01)
                    self.assertEqual(held.fired, [point])
                    # The candidate's stored vector disappears after the page was assembled.
                    self.sql("DELETE FROM serving.a_label WHERE revision_id = %s", (candidate["key_id"],))
                finally:
                    held.release(point)
                released = future.result(30)
        finally:
            self.inst.delivery.failpoints = delivery.Failpoints()
        # Validation saw the change, so the page was assembled again under the new state.
        self.assertEqual(held.fired, [point, point])
        self.assertIn({"criterion": "label_embedding", "reason": "stored_vector_unavailable"}, released)


class RoundSevenLabels(EmbeddingCase):
    """Round-seven repair (Claude's own, D-147): no candidate decides the request's stored facts."""

    def test_T55_R7A01_unreadable_candidate_does_not_decide_the_stored_request_reason(self):
        kind = "blocker"
        open_rows = lambda: self.sql("SELECT count(*) FROM canonical.coordination WHERE coord_kind = %s"
                                     " AND status = 'open'", (kind,))[0][0]
        self.assertEqual(open_rows(), 0)
        args = {"kind": kind, "key": "saturated label pi", "value": "blocked on review", "declarations": NONE}

        def saturated_offer():
            request = new_id()
            self.d.processing.enter("ordinary")
            try:
                json.loads(self.send(self.mcp, "record_coordination", request_id=request, **args)["result"])
            finally:
                self.d.processing.leave("ordinary", 0)
            return request

        without = saturated_offer()
        failing = self.create(key="failing label rho", kind=kind)
        registry, = self.sql("SELECT revision_id FROM canonical.key_registry_entry WHERE key_id = %s",
                             (failing["key_id"],))[0]
        native_open, native_prepare = coordination._open, coordination._prepare_offer

        def unreadable(conn, committer, revision, purpose, sealed):
            # The candidate's registry payload fails authentication.
            if revision == registry and purpose == "registry":
                raise UpmsError("payload_unavailable", reason="integrity")
            return native_open(conn, committer, revision, purpose, sealed)

        def then_leaves(*arguments, **options):
            # After preparation and before the offer commits, the candidate leaves the
            # caller's comparison population.
            try:
                return native_prepare(*arguments, **options)
            finally:
                self.sql("UPDATE canonical.record SET restriction_tags = ARRAY['embargo'] WHERE revision_id = %s",
                         (failing["revision_id"],))

        try:
            with patch.object(coordination, "_open", unreadable), \
                    patch.object(coordination, "_prepare_offer", then_leaves):
                with_failing = saturated_offer()
        finally:
            self.sql("UPDATE canonical.coordination SET status = 'withdrawn' WHERE revision_id = %s",
                     (failing["revision_id"],))
        self.assertEqual(open_rows(), 0)

        def released(request):
            out = json.loads(self.send(self.mcp, "record_coordination", request_id=request, **args)["result"])
            return out["key_offer"].get("criteria_unevaluated") or []

        both = released(with_failing), released(without)
        self.assertEqual(both[0], both[1])
        self.assertIn({"criterion": "label_embedding", "reason": "worker_saturated"}, both[0])


class RoundEightLabels(EmbeddingCase):
    """Round-eight repair (Claude's own, D-147): a failing candidate never erases a healthy match."""

    def test_T55_R8A01_failing_candidate_refuses_and_never_erases_a_healthy_match(self):
        kind = "blocker"
        healthy = self.create(key="db-choice", kind=kind)
        named = self.create(key="database", kind="commitment")
        self.sql("UPDATE serving.a_label SET retry_after = clock_timestamp() - interval '1 second'"
                 " WHERE retry_after IS NOT NULL")
        while self.d._embed_labels_once():
            pass
        native_open = coordination._open

        def released(request, key):
            out = self.send(self.mcp, "record_coordination", request_id=request, kind=kind, key=key,
                            value="blocked on the database choice", declarations=NONE)
            offer = json.loads(out["result"])["key_offer"]
            return sorted(r["revision_id"] for r in offer["similar_open_records"]), offer["total"]

        for key in ("database", {"key_id": named["key_id"]}):
            with self.subTest(key=key):
                # Without the failing candidate the healthy record is an embedding-only match.
                without = new_id()
                expected = released(without, key)
                self.assertIn(healthy["revision_id"], expected[0])
                failing = self.create(key="failing label sigma " + new_id(), kind=kind)
                registry, = self.sql("SELECT revision_id FROM canonical.key_registry_entry WHERE key_id = %s",
                                     (failing["key_id"],))[0]

                def unreadable(conn, committer, revision, purpose, sealed, registry=registry):
                    if revision == registry and purpose == "registry":
                        raise UpmsError("payload_unavailable", reason="integrity")
                    return native_open(conn, committer, revision, purpose, sealed)

                with_failing = new_id()
                native_prepare = coordination._prepare_offer

                def then_leaves(*arguments, failing=failing, **options):
                    # The failing candidate leaves the population as soon as preparation ends,
                    # so commit-time enumeration never meets it: only preparation can refuse.
                    try:
                        return native_prepare(*arguments, **options)
                    finally:
                        self.sql("UPDATE canonical.record SET archive_state = 'archived' WHERE revision_id = %s",
                                 (failing["revision_id"],))

                results = self.sql("SELECT count(*) FROM canonical.idempotency")[0][0]
                try:
                    with patch.object(coordination, "_open", unreadable), \
                            patch.object(coordination, "_prepare_offer", then_leaves):
                        refused = self.envelope(self.send(
                            self.mcp, "record_coordination", request_id=with_failing, kind=kind, key=key,
                            value="blocked on the database choice", declarations=NONE))
                    # Refused, never answered with the matches erased; no request-bound result is
                    # stored (the refusal has only its size-only accounting entry).
                    self.assertEqual((refused["error"] or {}).get("error"), "payload_unavailable", refused)
                    self.assertEqual(self.sql("SELECT count(*) FROM canonical.idempotency")[0][0], results)
                finally:
                    self.sql("UPDATE canonical.record SET archive_state = 'archived' WHERE revision_id = %s",
                             (failing["revision_id"],))
                # With the failing candidate gone, the same request prepares afresh and names
                # the same records as the history that never had it.
                self.assertEqual(released(with_failing, key), released(without, key))
                self.assertEqual(released(with_failing, key), expected)
