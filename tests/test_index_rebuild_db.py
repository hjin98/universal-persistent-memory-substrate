"""A rebuild owns the coverage proof for the parts it will publish."""
from collections import Counter
from contextlib import redirect_stderr
from dataclasses import replace
import io
import unittest
from unittest.mock import call, patch

import psycopg

from upms import (archive, capture, chunks, crypto, deletion, delivery, embedding, index, lang, lexical, purge,
                  reads, release, search, similarity, worker)
from upms.errors import UpmsError
from upms.ids import new_id
from upms.index_jobs import APPEND, REBUILD, IndexJobs

from . import test_search_waiting_db as waiting


class RebuildCoverage(waiting.WaitingFixture):
    def build_tier(self, mode, tier, version):
        return self.builder().build(self.b, mode, tier=tier, embedding_version=version)

    def resume(self, tier, version):
        for _ in range(12):
            self.build_tier(REBUILD, tier, version)
            with reads.read_snapshot(self.core_dsn) as conn:
                if not index.segments(conn, self.tenant, self.b, tier, "building"):
                    return
        self.fail("rebuild did not publish")

    def vectors_for(self, revision, version):
        with reads.read_snapshot(self.core_dsn) as conn:
            spans = lexical.spans(conn, self.tenant, self.b, 1, 2**63 - 1, revision=revision)
            raw = self.jobs.read(conn, spans[0])
            expected = {c.number for c in chunks.split(self.model_binding.get(), raw,
                        [(s.number, s.start, s.end) for s in spans], embedding.VERSIONS[version])}
            actual = {loc.chunk for part in index.published(conn, self.tenant, self.b, "A")
                      if part.version == embedding.VERSIONS[version].identity
                      for loc, _ in similarity.vectors(self.tenant, part,
                          similarity.segment_body(conn, self.tenant, part), self.jobs.segment_key(conn, part),
                          self.jobs.clock) if loc.revision == revision and loc.rendering is None}
        return expected, actual

    def interleave(self, tier, version, later, *, lasting=False):
        self.grant(False)
        self.jobs.served = embedding.VERSIONS[version]
        self.jobs.batch_spans = 1000
        self.jobs.body_cap = None
        self.sql("UPDATE serving.index_retry SET retry_at='-infinity' WHERE scope_id=%s", (self.b,))
        try:
            self.build_tier(APPEND, tier, version)  # fixture records precede this history
        except UpmsError as error:
            self.assertEqual(error.fields.get("reason"), "index_not_due")
        record = self.put_spans(self.b, 1, 20, "garden bread water " * 450 if tier == "A" else "garden note")
        payload, = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id=%s", (record,))[0]
        if tier == "A":
            self.jobs.body_cap = 6000
            prefix = self.build_tier(APPEND, tier, version)
            needed, stored = self.vectors_for(record, version)
            self.assertTrue(stored and stored < needed)
            self.assertEqual(self.sql("SELECT continuation->>0 FROM canonical.segment WHERE segment_id=%s",
                                      (prefix.identity,)), [(record,)])
            self.jobs.body_cap = None
        self.put_spans(self.b, 1, 21, "Short second note.")
        self.put_spans(self.b, 1, 22, "Short third note.")

        read = lexical.payload

        def fail(store, tenant, ref, *args):
            if ref == payload:
                raise UpmsError("payload_unavailable", reason="payload_io")
            return read(store, tenant, ref, *args)

        if tier == "A":
            native = worker.Worker._embedding_inputs

            def passage(builder, span, *args):
                if span.revision == record:
                    raise UpmsError("payload_unavailable", reason="embedding_inference")
                return native(builder, span, *args)

            fault = patch.object(worker.Worker, "_embedding_inputs", passage)
        else:
            fault = patch.object(lexical, "payload", fail)
        with reads.read_snapshot(self.core_dsn) as conn:
            total = len(lexical.spans(conn, self.tenant, self.b, 1, 2**63 - 1))
        self.jobs.queue(self.b, new_id(), tier)
        with fault, patch.object(self.jobs, "batch_spans", total - 1):
            self.build_tier(REBUILD, tier, version)
        self.assertEqual(self.sql("SELECT attempts FROM serving.index_retry WHERE revision_id=%s", (record,)), [(1,)])
        if tier == "A":
            self.assertEqual(self.sql("SELECT state FROM canonical.segment WHERE segment_id=%s",
                                      (prefix.identity,)), [("published",)])
        self.sql("UPDATE serving.index_retry SET retry_at='-infinity' WHERE revision_id=%s", (record,))
        if lasting:
            with fault:
                self.resume(tier, version)
            self.assertEqual(self.sql("SELECT attempts,isolated FROM serving.index_retry WHERE revision_id=%s",
                                      (record,)), [(2, True)])
        else:
            if later:
                self.put_spans(self.b, 1, 23, "Short later note.")
            self.build_tier(APPEND, tier, version)
            self.assertFalse(self.sql("SELECT 1 FROM serving.index_retry WHERE revision_id=%s", (record,)))
            if tier == "A":
                self.assertEqual(*self.vectors_for(record, version))
            restarted = IndexJobs(self.inst.committer, self.inst.store, model_directory=self.jobs.model_directory,
                                  served=self.jobs.served, batch_spans=self.jobs.batch_spans)
            with patch.object(self.inst, "index_jobs", restarted):
                self.assertIn(REBUILD, {job["mode"] for job in restarted.schedule(tier=tier)
                                        if job["scope"] == self.b})
                self.resume(tier, version)
        if tier == "A":
            needed, actual = self.vectors_for(record, version)
            with patch.object(self.inst, "cfg", replace(self.inst.cfg, retrieval_configuration=version)), \
                    patch.object(search, "_query_vector", return_value=waiting.NO_VECTOR):
                _, page, _ = self.answer()
            row = self.summary(page)["embedding"]
            self.assertEqual(actual, stored if lasting else needed,
                             f"search reports embedding {row['total']} ({row['status']})")
            self.assertEqual((row["status"], row["total"]), ("exact", int(lasting)))
            # An append across the cut keeps its tail. Keep the old prefix
            # with it so the old tail still has a complete stream on its own.
            self.assertEqual(self.sql("SELECT state FROM canonical.segment WHERE segment_id=%s",
                                      (prefix.identity,)), [("published" if lasting or later else "retired",)])
            if lasting:
                self.sql("UPDATE serving.index_retry SET retry_at='-infinity' WHERE revision_id=%s", (record,))
                self.build_tier(APPEND, tier, version)
                self.assertEqual(*self.vectors_for(record, version))
        elif not lasting:
            self.assertIn(record, self.published(self.b, tier))

    def test_rebuild_keeps_vectors_when_append_crosses_cut_v1(self):
        self.interleave("A", 1, True)

    def test_rebuild_keeps_vectors_when_append_crosses_cut_v2(self):
        self.interleave("A", 2, True)

    def test_rebuild_keeps_vectors_when_append_ends_at_cut_v1(self):
        self.interleave("A", 1, False)

    def test_rebuild_keeps_vectors_when_append_ends_at_cut_v2(self):
        self.interleave("A", 2, False)

    def test_e1_rebuild_checks_its_own_coverage(self):
        self.interleave("E1", 1, False)

    def test_e2_rebuild_checks_its_own_coverage(self):
        self.interleave("E2", 1, False)

    def test_lasting_failure_keeps_a_prefix_v1(self):
        self.interleave("A", 1, False, lasting=True)

    def test_lasting_failure_keeps_a_prefix_v2(self):
        self.interleave("A", 2, False, lasting=True)


class WholeVectorStreams(waiting.WaitingFixture):
    build_tier = RebuildCoverage.build_tier
    resume = RebuildCoverage.resume
    vectors_for = RebuildCoverage.vectors_for

    def configure(self, version):
        self.grant(False)
        self.jobs.served = embedding.VERSIONS[version]
        self.jobs.batch_spans = 1000
        patcher = patch.object(self.inst, "cfg", replace(self.inst.cfg, retrieval_configuration=version))
        patcher.start()
        self.addCleanup(patcher.stop)
        self.drain_append(version)

    def drain_append(self, version):
        for _ in range(20):
            try:
                self.build_tier(APPEND, "A", version)
            except UpmsError as error:
                self.assertEqual(error.fields.get("reason"), "index_not_due")
                return
        self.fail("append did not drain")

    def add(self, text):
        return self.put_spans(self.b, 1, 20, text)

    def fail_record(self, target):
        native = worker.Worker._embedding_inputs

        def inputs(builder, span, *args):
            if span.revision == target:
                raise UpmsError("payload_unavailable", reason="embedding_inference")
            return native(builder, span, *args)

        return patch.object(worker.Worker, "_embedding_inputs", inputs)

    def wake(self):
        self.sql("UPDATE serving.index_retry SET retry_at='-infinity' WHERE scope_id=%s", (self.b,))

    def finish_purge(self):
        for _ in range(40):
            self.inst.purge.tick()
            if self.sql(
                    "SELECT EXISTS (SELECT 1 FROM canonical.deletion WHERE state IN"
                    " ('requested','serving_blocked','purging','purge_failed')) OR"
                    " EXISTS (SELECT 1 FROM serving.a_cleanup) OR EXISTS (SELECT 1 FROM serving.a_rewrite)"
            ) == [(False,)]:
                return
        self.fail("purge did not drain")

    def purge_during_rebuild(self, version, action):
        self.configure(version)
        private = self.add("Short private note.")
        long = self.add("garden bread water " * 450)
        self.add("Last unaffected note.")
        self.drain_append(version)
        prefix, = self.sql(
            "SELECT count(*) FROM canonical.span WHERE revision_id IN"
            " (SELECT revision_id FROM canonical.record WHERE home_scope=%s AND"
            " commit_position < (SELECT commit_position FROM canonical.record WHERE revision_id=%s))",
            (self.b, private))[0]
        self.jobs.queue(self.b, new_id(), "A")
        if prefix:
            self.jobs.batch_spans = prefix
            self.build_tier(REBUILD, "A", version)
        self.jobs.batch_spans, self.jobs.body_cap = 2, 6000
        first = self.build_tier(REBUILD, "A", version)
        self.assertEqual(self.sql("SELECT continuation->>0 FROM canonical.segment WHERE segment_id=%s",
                                  (first.identity,)), [(long,)])
        self.jobs.batch_spans, self.jobs.body_cap = 1, None
        last = self.build_tier(REBUILD, "A", version)
        self.assertEqual(self.sql("SELECT span_ranges ? %s FROM canonical.segment WHERE segment_id=%s",
                                  (long, last.identity)), [(True,)])
        if action == "delete":
            token, _, _ = self.preview([private], self.owner)
            self.confirm(token, self.owner)
        elif action == "correct":
            self.applied("correct", private, conn=self.owner, replacement="Corrected private note.")
        elif action == "redact":
            self.applied("redact", private, conn=self.owner, remove_spans=[{"byte_start": 0, "byte_end": 1}])
        else:
            self.sql("DELETE FROM serving.a_body WHERE segment_id=%s", (first.identity,))
        if action != "stage_body":
            self.finish_purge()
        self.jobs.batch_spans = 1000
        self.assertIn(REBUILD, self.scheduled())
        self.resume("A", version)
        self.assertEqual(*self.vectors_for(long, version))
        self.assert_waiting(int(action in ("correct", "redact")))

    def scheduled(self):
        return {job["mode"] for job in self.jobs.schedule(tier="A") if job["scope"] == self.b}

    def schedule_cleared_retry(self, version):
        self.configure(version)
        interrupted = self.add("garden bread water " * 450)
        self.jobs.body_cap = 6000
        self.build_tier(APPEND, "A", version)
        self.jobs.body_cap = None
        tail = self.add("Last note through the rebuild cut.")
        self.jobs.queue(self.b, new_id(), "A")
        with self.fail_record(interrupted):
            piece = self.build_tier(REBUILD, "A", version)
        self.assertEqual(self.sql(
            "SELECT state, span_ranges ? %s, span_ranges ? %s, scan->>2"
            " FROM canonical.segment WHERE segment_id=%s", (tail, interrupted, piece.identity)),
            [("building", True, False, tail)])
        self.wake()
        self.build_tier(APPEND, "A", version)
        self.assertFalse(self.sql("SELECT 1 FROM serving.index_retry WHERE revision_id=%s", (interrupted,)))
        self.assertIn(REBUILD, self.scheduled())
        self.resume("A", version)
        self.assertEqual(*self.vectors_for(interrupted, version))

    def drop_body(self, part):
        self.sql("DELETE FROM serving.a_body WHERE segment_id=%s", (part.identity,))

    def recover_after_rebuild_drop(self, version, dependent_tail):
        self.configure(version)
        first = self.add("garden bread water " * 450)
        self.add("Last note before the rebuild cut.")
        self.jobs.batch_spans, self.jobs.body_cap = 1, 6000
        prefix = self.build_tier(APPEND, "A", version)
        self.assertEqual(self.sql("SELECT continuation->>0 FROM canonical.segment WHERE segment_id=%s",
                                  (prefix.identity,)), [(first,)])
        self.jobs.batch_spans, self.jobs.body_cap = 1000, None
        if not dependent_tail:
            self.drain_append(version)
        self.jobs.queue(self.b, new_id(), "A")
        self.jobs.batch_spans = 1
        self.build_tier(REBUILD, "A", version)
        neighbour = self.add("Alpha note written after the cut.")
        tail = self.add("Last note of the part written after the cut.")
        self.jobs.batch_spans = 1000
        at_risk = self.build_tier(APPEND, "A", version)
        self.assertIn(neighbour, at_risk.span_ranges)
        self.assertIn(tail, at_risk.span_ranges)
        later = self.add("Beta note written after the cut.")
        self.build_tier(APPEND, "A", version)
        self.drop_body(prefix if dependent_tail else at_risk)
        self.resume("A", version)
        self.assertEqual(self.compared(later), {0})
        self.assert_waiting(2)
        self.assertEqual(self.sql("SELECT state FROM canonical.segment WHERE segment_id=%s",
                                  (at_risk.identity,)), [("retired",)])
        self.assert_reoffered(version, neighbour)

    def recover_after_purge_drop(self, version):
        self.configure(version)
        neighbour = self.add("Healthy neighbour note.")
        private = self.add("Short private note.")
        tail = self.add("Last surviving note of the lost part.")
        part = self.build_tier(APPEND, "A", version)
        self.assertIn(tail, part.span_ranges)
        token, _, _ = self.preview([private], self.owner)
        self.confirm(token, self.owner)
        later = self.add("A note written after the deletion.")
        self.build_tier(APPEND, "A", version)
        self.drop_body(part)
        self.finish_purge()
        self.assertEqual(self.compared(later), {0})
        self.assert_waiting(2)
        self.assert_reoffered(version, neighbour)

    def recover_same_position(self, version):
        self.configure(version)
        self.add("Note before the cut.")
        self.drain_append(version)
        self.jobs.queue(self.b, new_id(), "A")
        self.jobs.batch_spans = 1
        self.build_tier(REBUILD, "A", version)
        ref = self.put_spans(self.b, 3, 20, "garden bread water " * 60)
        lost, *kept = [self.build_tier(APPEND, "A", version) for _ in range(3)]
        self.assertEqual(lost.span_ranges, {ref: [[0, 1]]})
        self.assertTrue(all(part.first == lost.first for part in kept))
        self.jobs.batch_spans = 1000
        self.drop_body(lost)
        self.resume("A", version)
        with patch.object(search, "_query_vector", return_value=waiting.NO_VECTOR):
            _, page, _ = self.answer(filters={})
        self.assertIn([ref, 0], self.summary(page)["embedding"]["spans"])
        self.assert_reoffered(version, ref)

    def recover_exact_purge(self, _version, tier, restored):
        self.grant(False)
        neighbour = self.add("Healthy neighbour on issue #7002.")
        private = self.add("Private note on issue #7001.")
        self.jobs.batch_spans = 1000
        part = self.build_tier(APPEND, tier, 1)
        self.assertTrue({neighbour, private} <= part.span_ranges.keys())
        if restored:
            tables = self.sql("SELECT tablename FROM pg_tables WHERE schemaname='serving'")
            self.sql("TRUNCATE " + ", ".join(f"serving.{name}" for name, in tables))
        token, _, _ = self.preview([private], self.owner)
        self.confirm(token, self.owner)
        later = self.add("Note on issue #7003 written after the deletion.")
        self.assertIn(later, self.build_tier(APPEND, tier, 1).span_ranges)
        if not restored:
            self.sql(f"DELETE FROM serving.{tier.lower()}_body WHERE segment_id=%s", (part.identity,))
        self.finish_purge()
        self.assertEqual(self.sql("SELECT state FROM canonical.segment WHERE segment_id=%s",
                                  (part.identity,)), [("retired",)])
        scheduled = [job["mode"] for job in self.jobs.schedule(tier=tier) if job["scope"] == self.b]
        self.assertIn(APPEND, scheduled)
        self.assertIn(neighbour, self.build_tier(APPEND, tier, 1).span_ranges)
        self.assertNotIn(private, self.published(self.b, tier))
        if tier == "E1":
            _, page, _ = self.answer(query_text="healthy neighbour")
            self.assertEqual(self.summary(page)["indexing"]["total"], 0)
        else:
            _, page, _ = self.answer(query_text="#7002", routes={"structural": ["issue:#7002"]})
            self.assertIn(neighbour, page["groups"]["exact"])
            facts, = [item["exact_facts"] for item in page["items"] if item["revision_ref"] == neighbour]
            self.assertTrue(any(match["route"] == "structural" for match in facts["route_matches"]))

    def assert_reoffered(self, version, neighbour):
        self.assertFalse(self.sql("SELECT 1 FROM serving.index_retry WHERE revision_id=%s", (neighbour,)))
        self.assertIn(APPEND, self.scheduled())
        self.build_tier(APPEND, "A", version)
        self.assertEqual(*self.vectors_for(neighbour, version))
        self.assert_waiting(0)

    def purge_drops_dependent_tail(self, version):
        self.configure(version)
        private = self.add("Short private note.")
        long = self.add("garden bread water " * 450)
        self.jobs.body_cap = 6000
        prefix = self.build_tier(APPEND, "A", version)
        self.assertEqual(self.sql("SELECT continuation->>0 FROM canonical.segment WHERE segment_id=%s",
                                  (prefix.identity,)), [(long,)])
        self.jobs.body_cap = None
        tail = self.build_tier(APPEND, "A", version)
        self.assertEqual(*self.vectors_for(long, version))
        self.drop_body(prefix)
        token, _, _ = self.preview([private], self.owner)
        self.confirm(token, self.owner)
        self.finish_purge()
        self.assertEqual(self.sql("SELECT state FROM canonical.segment WHERE segment_id=%s",
                                  (tail.identity,)), [("retired",)])
        self.assert_waiting(1)
        self.assert_reoffered(version, long)

    def damaged_tier_offers_rebuild_only(self, version):
        self.configure(version)
        self.add("Note with a lost summary.")
        part = self.build_tier(APPEND, "A", version)
        self.sql("UPDATE serving.a_body SET summary=NULL WHERE segment_id=%s", (part.identity,))
        self.add("New note while a published part is damaged.")
        self.assertEqual(self.scheduled(), {REBUILD})
        with self.assertRaises(UpmsError) as refused:
            self.build_tier(APPEND, "A", version)
        self.assertEqual(refused.exception.fields.get("reason"), "index_not_due")
        self.resume("A", version)
        self.assert_waiting(0)

    def stage_loss_is_rechecked(self, version):
        self.configure(version)
        self.add("One note before the rebuild.")
        self.jobs.queue(self.b, new_id(), "A")
        self.jobs.batch_spans = 1
        staged = self.build_tier(REBUILD, "A", version)
        self.jobs.batch_spans = 1000
        with self.assertRaises(UpmsError) as refused:
            self.builder().build(self.b, REBUILD, tier="A", embedding_version=version,
                                 before_publish=lambda _: self.drop_body(staged))
        self.assertEqual(refused.exception.fields.get("reason"), "index_selection")
        with patch.object(self.jobs, "_rebuild_missing", wraps=self.jobs._rebuild_missing) as missing:
            self.assertIn(REBUILD, self.scheduled())
        self.assertTrue(missing.call_args_list)
        self.assertTrue(all(staged.identity not in {part.identity for part in call.args[4]}
                            for call in missing.call_args_list))
        self.resume("A", version)
        self.assert_waiting(0)

    def filtered_stream_still_checks_hidden_owner(self, version):
        self.configure(version)
        raw = b"garden " * 270
        first, second = chunks.split(self.model_binding.get(), raw, [(0, 0, len(raw))], self.jobs.served)
        cut = second.start + 14
        self.assertLess(cut, first.end)  # The prefix vector includes bytes of the second span.
        tags = [(0, cut, "A", lang.TaggedSpan(0, cut, "fr", "Latn", .9)),
                (cut, len(raw), "A", lang.TaggedSpan(cut, len(raw), "en", "Latn", .9))]
        with patch.object(capture, "spans_for", return_value=tags):
            target = self.stamp(self.b, self.capture_text(raw.decode()), 21)
        self.jobs.batch_spans, self.jobs.body_cap = 1, 3000
        prefix = self.build_tier(APPEND, "A", version)
        self.assertEqual(self.sql("SELECT continuation FROM canonical.segment WHERE segment_id=%s",
                                  (prefix.identity,)), [([target, 0, second.number],)])
        self.jobs.body_cap = None
        tail = self.build_tier(APPEND, "A", version)
        later = self.build_tier(APPEND, "A", version)
        self.assertEqual(self.sql("SELECT span_ranges->%s FROM canonical.segment WHERE segment_id=%s",
                                  (target, tail.identity)), [([[0, 1]],)])
        self.assertEqual(self.sql("SELECT span_ranges->%s FROM canonical.segment WHERE segment_id=%s",
                                  (target, later.identity)), [([[1, 2]],)])
        self.assertEqual(*self.vectors_for(target, version))
        self.drop_body(prefix)
        with patch.object(search, "_query_vector", return_value=waiting.NO_VECTOR):
            _, page, _ = self.answer(filters={**self.window, "languages": ["en"]})
        row = self.summary(page)["embedding"]
        self.assertEqual((row["total"], row["status"]), (1, "exact"))
        self.assertEqual(row["spans"], [[target, 1]])

    def assert_waiting(self, total):
        with patch.object(search, "_query_vector", return_value=waiting.NO_VECTOR):
            _, page, _ = self.answer(filters={})
        row = self.summary(page)["embedding"]
        self.assertEqual((row["total"], row["status"]), (total, "exact"))

    def compared(self, revision, *, all_copies=False):
        from numpy import zeros

        actual = []
        best = similarity.best

        def collect(query, rows, maximum):
            def observe():
                for loc, score in rows:
                    if loc.revision == revision and loc.rendering is None:
                        actual.append(loc.chunk)
                    yield loc, score
            return best(query, observe(), maximum)

        with patch.object(search, "_query_vector", return_value=(zeros(embedding.DIMENSIONS), None, 1)), \
                patch.object(similarity, "best", collect):
            self.answer(query_text="unrelated", filters={}, intent="historical_recall")
        return Counter(actual) if all_copies else set(actual)

    def overlap_after_failed_rebuild(self, version):
        self.configure(version)
        long = self.add("garden bread water " * 450)
        failed = self.add("Hedge note.")
        self.jobs.batch_spans, self.jobs.body_cap = 1, 6000
        self.build_tier(APPEND, "A", version)
        self.jobs.batch_spans, self.jobs.body_cap = 1000, None
        last = self.build_tier(APPEND, "A", version)
        need, have = self.vectors_for(long, version)
        self.assertEqual(need, have)
        self.assertEqual(self.compared(long), need)
        # The incumbent tail sorts before the healthy replacement. Give the
        # replacement its own earlier batch and a later endpoint than the tail.
        self.add("A note beyond the incumbent.")
        self.jobs.queue(self.b, new_id(), "A")
        self.jobs.batch_spans = 1
        self.build_tier(REBUILD, "A", version)
        self.jobs.batch_spans = 1000
        with self.fail_record(failed):
            self.build_tier(REBUILD, "A", version)
            self.wake()
            self.resume("A", version)
        self.assertEqual(self.compared(long), need)
        with reads.read_snapshot(self.core_dsn) as conn:
            physical = Counter(
                loc.chunk for part in index.published(conn, self.tenant, self.b, "A")
                if part.version == embedding.VERSIONS[version].identity
                for loc, _ in similarity.vectors(self.tenant, part, similarity.segment_body(conn, self.tenant, part),
                                                  self.jobs.segment_key(conn, part), self.jobs.clock)
                if loc.revision == long and loc.rendering is None)
        self.assertGreater(sum(physical.values()), len(need))
        self.assertEqual(self.compared(long, all_copies=True), physical)
        self.assertEqual(self.sql("SELECT state FROM canonical.segment WHERE segment_id=%s", (last.identity,)),
                         [("published",)])
        self.assertEqual(self.compared(failed), {0})
        self.assert_waiting(0)

    def damage_during_failed_rebuild(self, version, damage):
        self.configure(version)
        long = self.add("garden bread water " * 450)
        healthy = self.add("Healthy final note.")
        self.jobs.batch_spans, self.jobs.body_cap = 1, 6000
        first = self.build_tier(APPEND, "A", version)
        self.jobs.batch_spans, self.jobs.body_cap = 1000, None
        self.drain_append(version)
        if damage == "all":
            self.sql("DELETE FROM serving.a_body WHERE scope_id=%s", (self.b,))
        elif damage == "prefix":
            self.drop_body(first)
        elif damage == "summary":
            self.sql("UPDATE serving.a_body SET summary=NULL WHERE segment_id=%s", (first.identity,))
        else:
            self.assertTrue(self.compared(long))  # warm the segment cache before removing the live key
            self.sql("UPDATE canonical.key_inventory SET state='retired' WHERE subject_ref=%s", (first.identity,))
        if damage != "all":
            with patch.object(search, "_query_vector", return_value=waiting.NO_VECTOR):
                _, page, _ = self.answer(filters={})
            early = self.summary(page)["embedding"], self.compared(healthy), self.compared(long)
        else:
            early = None
        with self.fail_record(long):
            self.build_tier(REBUILD, "A", version)
            self.wake()
            self.resume("A", version)
            self.assertNotIn(REBUILD, self.scheduled())
            self.assert_waiting(1)
            self.assertEqual(self.compared(healthy), {0})
        if early is not None:
            row, healthy_chunks, long_chunks = early
            self.assertEqual((row["total"], row["status"]), (1, "exact"))
            self.assertEqual(healthy_chunks, {0})
            self.assertNotIn(0, long_chunks)
        self.wake()
        self.drain_append(version)
        self.assertEqual(*self.vectors_for(long, version))
        self.assert_waiting(0)


class StreamClosure(unittest.TestCase):
    def test_stream_dependency_stays_in_its_embedding_version(self):
        prefix = index.Segment("prefix", "scope", 1, 1, 1, "config-one", None, None, "A",
                               continuation=["revision", 0, 1])
        tail = replace(prefix, identity="tail", version="config-two", continuation=None,
                       span_ranges={"revision": [[0, 1]]})
        self.assertEqual(similarity.stream_closure((prefix, tail), {prefix.identity}), {prefix.identity})


class LostPurgeParts(WholeVectorStreams):
    def population(self, version, tier, *, split=False):
        if tier == "A":
            self.configure(version)
        else:
            self.grant(False)
            self.jobs.batch_spans = 1000
        before = self.add("Healthy cinnamon witness on issue #7002.")
        target = self.add("Private zircon deletion witness #7001.")
        after = self.add("Healthy thyme witness on issue #7004.")
        if split:
            long = self.add("garden bread water " * 450)
            self.jobs.body_cap = 8200
        part = self.build_tier(APPEND, tier, version)
        self.assertTrue({before, target, after} <= part.span_ranges.keys())
        tail = None
        if split:
            self.assertEqual(self.sql("SELECT continuation->>0 FROM canonical.segment WHERE segment_id=%s",
                                      (part.identity,)), [(long,)])
            self.jobs.body_cap = None
            tail = self.build_tier(APPEND, tier, version)
            self.assertIn(long, tail.span_ranges)
            self.assertEqual(*self.vectors_for(long, version))
        return target, {before, after}, part, tail

    def body(self, part):
        return self.sql(f"SELECT postings,summary,statistics FROM serving.{part.tier.lower()}_body"
                        " WHERE segment_id=%s", (part.identity,))

    def break_body(self, part, damage):
        # Authentication damage preserves the format byte. The unknown format
        # witness replaces just the outer format byte.
        byte = "length(postings)-1" if damage == "authentication" else "0"
        value = f"get_byte(postings,{byte}) # 1" if damage == "authentication" else "255"
        self.sql(f"UPDATE serving.{part.tier.lower()}_body SET postings=set_byte(postings,{byte},{value})"
                 " WHERE segment_id=%s", (part.identity,))

    def damage_wrap(self, part):
        wrapped, = self.sql("SELECT wrapped_key FROM canonical.key_inventory"
                            " WHERE key_kind='segment' AND subject_ref=%s", (part.identity,))[0]
        self.set_wrap(part, bytes([wrapped[0] ^ 1]) + wrapped[1:])
        return wrapped

    def set_wrap(self, part, wrapped):
        self.sql("UPDATE canonical.key_inventory SET wrapped_key=%s"
                 " WHERE key_kind='segment' AND subject_ref=%s", (wrapped, part.identity))

    def delete_target(self, ref):
        return self.drop([ref], self.owner)["deletion_id"]

    def assert_target_purged(self, target, deletion_id):
        state, position = self.sql("SELECT state,purged_position FROM canonical.deletion WHERE deletion_id=%s",
                                   (deletion_id,))[0]
        self.assertIn(state, ("purged_live", "managed_complete", "complete"))
        self.assertIsNotNone(position)
        self.assertFalse(self.inst.store.exists(target))
        for name in ("span", "event", "rendering", "declaration"):
            self.assertFalse(self.sql(f"SELECT 1 FROM canonical.{name} WHERE revision_id=%s", (target,)))
        self.assertFalse(self.sql("SELECT 1 FROM canonical.key_inventory WHERE subject_ref=%s"
                                  " AND key_kind='unit_data' AND octet_length(wrapped_key)>0", (target,)))
        for tier in ("E1", "E2", "A"):
            self.assertNotIn(target, self.published(self.b, tier))

    def assert_part_discarded(self, part):
        self.assertEqual(self.body(part), [])
        self.assertEqual(self.sql("SELECT state FROM canonical.segment WHERE segment_id=%s",
                                  (part.identity,)), [("retired",)])
        if part.tier == "A":
            state, at = self.sql("SELECT state,unused_position FROM canonical.key_inventory"
                                 " WHERE key_kind='segment' AND subject_ref=%s", (part.identity,))[0]
            self.assertIn(state, ("retired", "destroyed"))
            self.assertIsNotNone(at)

    def assert_no_orphan_keys(self):
        self.assertEqual(self.sql(
            "SELECT k.subject_ref FROM canonical.key_inventory k WHERE key_kind='segment' AND state='live'"
            " AND NOT EXISTS (SELECT 1 FROM canonical.segment s WHERE s.tenant_id=k.tenant_id"
            " AND s.segment_id=k.subject_ref AND s.state IN ('building','published'))"), [])

    def lost_bytes(self, version, tier, damage):
        target, survivors, part, tail = self.population(version, tier, split=tier == "A")
        self.break_body(part, damage)
        identity = self.delete_target(target)
        # A later successful append certifies a scan point past the lost
        # spans at this barrier epoch. Removing the body alone is insufficient.
        later = self.add("Unrelated later note on issue #7003.")
        self.assertIn(later, self.build_tier(APPEND, tier, version).span_ranges)
        with redirect_stderr(io.StringIO()) as log:
            if tier == "A":
                for _ in range(8):
                    self.inst.purge.tick()
                    if not self.body(part):
                        self.assert_no_orphan_keys()
                        break
            self.finish_purge()
        kind = "DamagedBody" if tier == "A" else "DamagedPostings"
        self.assertIn(f"upmsd: segment_discarded kind={kind} scope={self.b} tier={tier} segment={part.identity}",
                      log.getvalue())
        self.assert_target_purged(target, identity)
        self.assert_part_discarded(part)
        if tail is not None:
            self.assert_part_discarded(tail)
        self.assertFalse(survivors & self.published(self.b, tier))
        if tier == "A":
            with patch.object(search, "_query_vector", return_value=waiting.NO_VECTOR):
                _, page, _ = self.answer(filters={})
            self.assertTrue({(ref, 0) for ref in survivors} <=
                            set(map(tuple, self.summary(page)["embedding"]["spans"])))
        elif tier == "E1":
            found = set()
            for term in ("cinnamon", "thyme"):
                _, page, _ = self.answer(query_text=term)
                found.update(page["groups"]["exact"])
            self.assertEqual(found, survivors)
        else:
            for term in ("issue:#7002", "issue:#7004"):
                _, page, _ = self.answer(query_text=term, routes={"structural": [term]})
                self.assertIn("rule_extraction_pending_or_unavailable", str(page["coverage"]["execution"]))
        self.assertIn(APPEND, {job["mode"] for job in self.jobs.schedule(tier=tier) if job["scope"] == self.b})
        self.assertTrue(survivors <= self.build_tier(APPEND, tier, version).span_ranges.keys())
        self.assertTrue(survivors <= self.published(self.b, tier))
        if tail is not None:
            self.assert_no_orphan_keys()
            for ref in survivors | tail.span_ranges.keys():
                self.assertEqual(*self.vectors_for(ref, version))
        self.assert_target_purged(target, identity)

    def refused_key(self, version, tier):
        target, survivors, part, _ = self.population(version, tier)
        sealed = self.body(part)
        identity = self.delete_target(target)
        native = self.inst.kms.unwrap
        kind, subject = ("segment", part.identity) if tier == "A" else ("scope_index", self.b)
        wrapped, = self.sql("SELECT wrapped_key FROM canonical.key_inventory"
                            " WHERE key_kind=%s AND subject_ref=%s AND key_version=%s",
                            (kind, subject, part.key_version))[0]

        def deny(scope, value, context):
            if value == wrapped:
                raise crypto.KmsUnavailable("fixture refusal")
            return native(scope, value, context)

        self.inst.purge.tick()  # serving_blocked -> purging
        with patch.object(self.inst.kms, "unwrap", side_effect=deny) as unwrap:
            self.inst.purge.tick()
        unwrap.assert_called()
        self.assertEqual(self.body(part), sealed)
        self.assertEqual(self.state_of(identity), "purge_failed")
        failed = {surface["surface"]: surface for surface in self.status(identity, self.owner)["surfaces"]}
        self.assertEqual((failed[tier]["state"], failed[tier]["reason"]), ("failed", "kms"))
        self.finish_purge()
        self.assert_target_purged(target, identity)
        self.assert_part_discarded(part)
        self.assertTrue(survivors <= self.published(self.b, tier))

    def expired_key(self, version, tier):
        target, survivors, part, _ = self.population(version, tier)
        self.break_body(part, "authentication")
        sealed = self.body(part)
        identity = self.delete_target(target)
        self.inst.purge.tick()
        clock, decode, digest = self.jobs.clock, index.decode, index.digest
        expired = False

        def read_exact(tenant, segment, name, key, body):
            nonlocal expired
            try:
                return decode(tenant, segment, name, key, body)
            finally:
                if segment.identity == part.identity and name == index.POSTINGS:
                    expired = True

        def read_vector_body(body):
            nonlocal expired
            if body == sealed[0][0]:
                expired = True
            return digest(body)

        read = (patch.object(index, "digest", read_vector_body) if tier == "A"
                else patch.object(index, "decode", read_exact))
        with read, patch.object(self.jobs, "clock", lambda: clock() + (3600 if expired else 0)):
            self.inst.purge.tick()
        self.assertTrue(expired)
        self.assertEqual(self.body(part), sealed)
        self.assertEqual(self.state_of(identity), "purge_failed")
        failed = {surface["surface"]: surface for surface in self.status(identity, self.owner)["surfaces"]}
        self.assertEqual(failed[tier]["state"], "failed")
        self.finish_purge()
        self.assert_target_purged(target, identity)
        self.assert_part_discarded(part)
        if tier == "A":
            self.assert_no_orphan_keys()
        self.assertTrue(survivors <= self.build_tier(APPEND, tier, version).span_ranges.keys())
        self.assertTrue(survivors <= self.published(self.b, tier))

    def damaged_correction(self, version):
        target, survivors, part, _ = self.population(version, "A")
        self.applied("correct", target, conn=self.owner, replacement="Corrected note about an ocean.")
        self.break_body(part, "authentication")
        other = self.add("Separate deletion witness.")
        identity = self.delete_target(other)
        self.assertTrue(self.sql("SELECT 1 FROM serving.a_rewrite WHERE segment_id=%s", (part.identity,)))
        self.finish_purge()
        self.assert_target_purged(other, identity)
        self.assert_part_discarded(part)
        self.assertTrue(self.inst.store.exists(target))  # correction retains historical fidelity
        self.drain_append(version)
        self.assertTrue(survivors <= self.published(self.b, "A"))
        self.assertNotIn(target, self.published(self.b, "A"))

    def damaged_wrap(self, version, *, correction):
        target, survivors, part, _ = self.population(version, "A")
        if correction:
            self.applied("correct", target, conn=self.owner, replacement="Corrected note about an ocean.")
        else:
            identity = self.delete_target(target)
            self.inst.purge.tick()
        self.damage_wrap(part)
        sealed = self.body(part)
        self.inst.purge.tick()
        self.assertEqual(self.body(part), sealed)
        if correction:
            self.assertTrue(self.sql("SELECT 1 FROM serving.a_rewrite WHERE segment_id=%s", (part.identity,)))
            with self.assertRaises(UpmsError) as blocked:
                self.build_tier(REBUILD, "A", version)
            self.assertEqual(blocked.exception.fields.get("reason"), "purge_priority")
        else:
            self.assertEqual(self.state_of(identity), "purge_failed")
        request = new_id()
        self.assertEqual(self.ok(self.owner, "rebuild", tier="A", request_id=request)["state"], "pending")
        self.resume("A", version)
        self.assertEqual(self.ok(self.owner, "rebuild", tier="A", request_id=request, status=True)["state"], "published")
        self.finish_purge()
        self.assert_part_discarded(part)
        self.assertTrue(survivors <= self.published(self.b, "A"))
        self.assertNotIn(target, self.published(self.b, "A"))
        if not correction:
            self.assert_target_purged(target, identity)

    def pinned_rollback(self, version):
        target, survivors, part, _ = self.population(version, "A")
        self.break_body(part, "authentication")
        sealed = self.body(part)
        identity = self.delete_target(target)
        self.inst.purge.tick()
        with patch.object(archive, "pinned", return_value=True):
            self.inst.purge.tick()
        self.assertEqual(self.body(part), sealed)
        self.assertEqual(self.state_of(identity), "purging")
        interrupted = delivery.Failpoints({"purge.mid_rewrite": "fail"})
        with patch.object(self.inst, "failpoints", interrupted):
            with self.assertRaises(delivery._Injected):
                self.inst.purge.tick()
        self.assertEqual(interrupted.fired, ["purge.mid_rewrite"])
        self.assertEqual(self.body(part), sealed)
        self.assertEqual(self.sql("SELECT state FROM canonical.key_inventory WHERE subject_ref=%s",
                                  (part.identity,)), [("live",)])
        self.assertEqual(self.sql("SELECT rewrite_segments ? %s FROM canonical.deletion WHERE deletion_id=%s",
                                  (part.identity, identity)), [(True,)])
        self.finish_purge()
        self.assert_part_discarded(part)
        self.assert_target_purged(target, identity)
        self.drain_append(version)
        self.assertTrue(survivors <= self.published(self.b, "A"))

    def correct_in(self, scope, target):
        caller = self.peer if scope == self.a else self.ids["owner"]
        result = self.inst.logged.run(principal=caller, request_id=new_id(), operation="correction",
                                     args={"target_revision": target, "replacement": "Corrected inventory note.",
                                           "actor_session": None})
        self.assertEqual(result.outcome, "committed", result)
        self.inst.logged.handlers["correction"].finish(result)

    def correction_turns(self, version, *, other_scope):
        self.configure(version)
        first = self.add("First correction with an unreadable wrap.")
        blocked = self.build_tier(APPEND, "A", version)
        saved = self.damage_wrap(blocked)
        scope = self.a if other_scope else self.b
        second = self.put_spans(scope, 1, 21, "Second correction with a sound wrap.")
        following = self.builder().build(scope, APPEND, tier="A", embedding_version=version)
        self.correct_in(self.b, first)
        self.correct_in(scope, second)
        self.assertEqual(set(self.sql("SELECT segment_id FROM serving.a_rewrite")),
                         {(blocked.identity,), (following.identity,)})
        with redirect_stderr(io.StringIO()) as log:
            self.assertTrue(self.inst.purge.tick())
            self.assertEqual(self.sql("SELECT count(*) FROM serving.a_rewrite"), [(2,)])
            self.inst.purge.tick()
            self.assert_part_discarded(following)
            self.assertEqual(self.sql("SELECT segment_id FROM serving.a_rewrite"), [(blocked.identity,)])
            if other_scope:
                healthy = self.put_spans(scope, 1, 22, "Healthy scope can still index this note.")
                built = self.builder().build(scope, APPEND, tier="A", embedding_version=version)
                self.assertIn(healthy, built.span_ranges)
                self.correct_in(scope, healthy)
            self.assertTrue(self.inst.purge.tick())  # the first item was tried again
        self.assertEqual(log.getvalue().splitlines(), [
            f"upmsd: correction_rewrite_retry kind=UpmsError scope={self.b} tier=A segment={blocked.identity}"
            " code=payload_unavailable reason=key"])
        if other_scope:
            self.assertTrue(self.sql("SELECT 1 FROM serving.a_rewrite WHERE segment_id=%s", (built.identity,)))
        self.set_wrap(blocked, saved)
        self.finish_purge()
        self.assert_part_discarded(blocked)

    def deletion_turns(self, version):
        self.configure(version)
        first = self.add("First deletion with a lasting key failure.")
        blocked = self.build_tier(APPEND, "A", version)
        first_wrap = self.damage_wrap(blocked)
        second = self.add("Second deletion with a transient key failure.")
        following = self.build_tier(APPEND, "A", version)
        second_wrap = self.damage_wrap(following)
        first_id = self.delete_target(first)
        controller = self.inst.purge
        controller.tick()
        controller.tick()
        self.assertEqual(self.state_of(first_id), "purge_failed")
        second_id = self.delete_target(second)
        with patch.object(controller, "_live", wraps=controller._live) as work:
            controller.tick()
        self.assertEqual(work.call_args_list[0].args[0], second_id)
        controller.tick()
        self.assertEqual(self.state_of(second_id), "purge_failed")

        target = self.put_spans(self.a, 1, 21, "Correction after both deletion failures.")
        corrected = self.builder().build(self.a, APPEND, tier="A", embedding_version=version)
        self.correct_in(self.a, target)
        self.set_wrap(following, second_wrap)
        for _ in range(3):
            self.delete_target(self.add("Fresh deletion arrives while failed work is due."))
        for _ in range(6):
            controller.tick()
        self.assert_target_purged(second, second_id)
        self.assert_part_discarded(corrected)
        self.assertEqual(self.state_of(first_id), "purge_failed")
        self.assertTrue(self.body(blocked))
        healthy = self.put_spans(self.a, 1, 22, "A can still index the healthy scope.")
        self.assertIn(healthy, self.builder().build(self.a, APPEND, tier="A", embedding_version=version).span_ranges)

        self.set_wrap(blocked, first_wrap)
        self.finish_purge()
        self.assert_target_purged(first, first_id)

    def rebuild_before_cleanup(self, version):
        self.configure(version)
        target = self.add("Private staged note that will be corrected.")
        long = self.add("garden bread water " * 450)
        self.add("Unstaged surviving note.")
        prefix, = self.sql(
            "SELECT count(*) FROM canonical.span WHERE revision_id IN"
            " (SELECT revision_id FROM canonical.record WHERE home_scope=%s AND"
            " commit_position < (SELECT commit_position FROM canonical.record WHERE revision_id=%s))",
            (self.b, target))[0]
        request = new_id()
        self.assertEqual(self.ok(self.owner, "rebuild", tier="A", request_id=request)["state"], "pending")
        if prefix:
            self.jobs.batch_spans = prefix
            self.build_tier(REBUILD, "A", version)
        self.jobs.batch_spans, self.jobs.body_cap = 2, 6000
        first = self.build_tier(REBUILD, "A", version)
        self.assertIn(target, first.span_ranges)
        self.assertEqual(self.sql("SELECT continuation->>0, continuation->>1 FROM canonical.segment"
                                  " WHERE segment_id=%s", (first.identity,)), [(long, "0")])
        self.jobs.batch_spans, self.jobs.body_cap = 1, None
        tail = self.build_tier(REBUILD, "A", version)
        self.assertIn(long, tail.span_ranges)
        self.correct_in(self.b, target)
        staged = self.sql("SELECT s.segment_id FROM serving.a_rewrite r JOIN canonical.segment s USING (segment_id)"
                          " WHERE s.state='building'")
        self.assertEqual(staged, [(first.identity,)])
        self.jobs.batch_spans = 1000
        self.resume("A", version)
        self.assertEqual(self.ok(self.owner, "rebuild", tier="A", request_id=request, status=True)["state"], "published")
        with reads.read_snapshot(self.core_dsn) as conn:
            refs = {loc.revision for part in index.published(conn, self.tenant, self.b, "A")
                    for loc, _ in similarity.vectors(self.tenant, part, similarity.segment_body(conn, self.tenant, part),
                                                     self.jobs.segment_key(conn, part), self.jobs.clock)}
        self.assertNotIn(target, refs)
        self.assert_part_discarded(first)
        self.assert_part_discarded(tail)
        self.assertEqual(*self.vectors_for(long, version))
        self.assertEqual(self.sql("SELECT segment_id FROM serving.a_rewrite"), [(first.identity,)])
        self.finish_purge()

    def deletion_failure_log(self, version):
        target, _, part, _ = self.population(version, "E1")
        identity = self.delete_target(target)
        sealed = self.body(part)
        self.inst.purge.tick()

        def database_error(txn, *_):
            txn.conn.execute("SELECT private_fixture_marker FROM absent_fixture_relation")

        with redirect_stderr(io.StringIO()) as log:
            with patch.object(purge, "_rewrite", side_effect=database_error):
                for _ in range(3):
                    self.assertTrue(self.inst.purge.tick())
            self.assertEqual((self.status(identity, self.owner)["reason"], self.body(part)), ("database", sealed))
            with patch.object(purge, "_rewrite", side_effect=OSError("private_fixture_marker")):
                for _ in range(2):
                    self.assertTrue(self.inst.purge.tick())
        self.assertEqual(log.getvalue().splitlines(), [
            f"upmsd: deletion_rewrite_retry kind=UndefinedTable deletion={identity} reason=database",
            f"upmsd: deletion_rewrite_retry kind=OSError deletion={identity} reason=live_surface"])
        self.finish_purge()
        self.assert_target_purged(target, identity)

    def deferred_deletion(self, _version):
        first, second = [self.add(f"Deferred order {i}.") for i in range(2)]
        first_id, second_id = map(self.delete_target, (first, second))
        self.sql("UPDATE canonical.deletion SET state='requested', barrier_ack_at=NULL WHERE deletion_id=%s",
                 (first_id,))
        with patch.object(release, "wait_for_senders", side_effect=UpmsError("barrier_deadline_failed")):
            for _ in range(6):
                self.inst.purge.tick()
        self.assertEqual(self.state_of(first_id), "requested")
        self.assert_target_purged(second, second_id)
        self.finish_purge()
        self.assert_target_purged(first, first_id)

    def locked_deletion(self, _version):
        first, second = [self.delete_target(self.add(f"Worker lock order {i}.")) for i in range(2)]
        self.inst.purge.tick()
        with psycopg.connect(self.core_dsn) as conn:
            conn.execute("SELECT pg_advisory_xact_lock(%s)", (purge.worker_lock(self.tenant, self.b, "A"),))
            self.inst.purge.tick()
            self.assertEqual(self.state_of(first), "purging")
            self.inst.purge.tick()
            self.assertEqual(self.state_of(second), "purging")
        self.finish_purge()

    def productive_deletion(self, _version):
        first, second = [self.add(f"Productive order {i}.") for i in range(2)]
        first_id, second_id = map(self.delete_target, (first, second))
        self.inst.purge.tick()
        self.assertEqual(self.state_of(first_id), "purging")
        self.inst.purge.tick()
        self.assert_target_purged(first, first_id)
        self.assertEqual(self.state_of(second_id), "serving_blocked")
        self.finish_purge()

    def correction_waits_for_deletion(self, version):
        target, _, part, _ = self.population(version, "A")
        identity = self.delete_target(self.add("Deletion in the same scope."))
        self.correct_in(self.b, target)
        self.inst.purge.tick()
        self.assertEqual(self.state_of(identity), "purging")
        self.assertEqual(self.sql("SELECT segment_id FROM serving.a_rewrite"), [(part.identity,)])
        self.finish_purge()
        self.assert_part_discarded(part)

    def correction_database_error(self, version):
        target, _, part, _ = self.population(version, "A")
        self.correct_in(self.b, target)
        controller = self.inst.purge

        def database_error(txn, *_):
            txn.conn.execute("SELECT private_fixture_marker FROM absent_fixture_relation")

        with (patch.object(purge, "_rewrite", side_effect=database_error),
              patch.object(controller.outbox, "drain_ready", wraps=controller.outbox.drain_ready) as outbox,
              redirect_stderr(io.StringIO()) as log):
            self.assertTrue(controller.tick())
        outbox.assert_called_once_with(128)
        self.assertEqual(self.sql("SELECT segment_id FROM serving.a_rewrite"), [(part.identity,)])
        self.assertEqual(log.getvalue().splitlines(), [
            f"upmsd: correction_rewrite_retry kind=UndefinedTable scope={self.b} tier=A segment={part.identity}"])
        self.finish_purge()

    def failure_record_database_error(self, version):
        target, _, part, _ = self.population(version, "E1")
        identity = self.delete_target(target)
        controller = self.inst.purge
        controller.tick()
        original = self.inst.committer.internal

        def internal(operation):
            if operation.__name__ == "failed":
                return original(lambda txn: txn.conn.execute("SELECT 1 FROM absent_fixture_relation"))
            return original(operation)

        with (patch.object(purge, "_rewrite", side_effect=OSError("private_fixture_marker")),
              patch.object(self.inst.committer, "internal", internal),
              patch.object(controller.outbox, "drain_ready", wraps=controller.outbox.drain_ready) as outbox,
              redirect_stderr(io.StringIO()) as log):
            self.assertTrue(controller.tick())
        outbox.assert_called_once_with(128)
        self.assertEqual(self.state_of(identity), "purging")
        self.assertTrue(self.body(part))
        self.assertIn(f"deletion_failure_record_retry kind=UndefinedTable deletion={identity}", log.getvalue())
        self.finish_purge()

    def recurring_failure(self, version):
        self.configure(version)
        target = self.add("Deletion with two index surfaces.")
        for tier in ("E1", "A"):
            self.build_tier(APPEND, tier, version)
        identity = self.delete_target(target)
        self.inst.purge.tick()
        with redirect_stderr(io.StringIO()) as log:
            for i in range(2):
                with patch.object(purge, "_rewrite", side_effect=OSError("private_fixture_marker")):
                    self.assertTrue(self.inst.purge.tick())
                if i == 0:
                    self.inst.purge.tick()
        self.assertEqual(log.getvalue().splitlines(), [
            f"upmsd: deletion_rewrite_retry kind=OSError deletion={identity} reason=live_surface"] * 2)
        self.finish_purge()

    def controller_error_detail(self, version):
        target, _, part, _ = self.population(version, "A")
        self.correct_in(self.b, target)
        saved = self.damage_wrap(part)
        with redirect_stderr(io.StringIO()) as log:
            self.assertTrue(self.inst.purge.tick())
            self.set_wrap(part, saved)
            with patch.object(self.inst.kms, "available", False):
                self.assertTrue(self.inst.purge.tick())
                self.assertTrue(self.inst.purge.tick())
        prefix = f"upmsd: correction_rewrite_retry kind=UpmsError scope={self.b} tier=A segment={part.identity}"
        self.assertEqual(log.getvalue().splitlines(), [
            f"{prefix} code=payload_unavailable reason=key", f"{prefix} code=payload_unavailable reason=kms"])
        self.finish_purge()

    def daemon_error_detail(self, _version):
        errors = [UpmsError("payload_unavailable", reason="key")] * 2 + [
            UpmsError("payload_unavailable", reason="kms"), UpmsError("replica_unavailable", reason="kms"),
            UpmsError("replica_unavailable", reason="private_fixture_marker"), None,
            UpmsError("replica_unavailable", reason="private_fixture_marker")]
        outcomes = iter(errors)

        def tick(**_):
            if error := next(outcomes):
                raise error

        waits = iter([False] * len(errors) + [True])
        with (patch.object(self.d._stop, "wait", side_effect=lambda seconds: next(waits) if seconds == 0.25 else False),
              patch.object(self.inst.purge, "tick", side_effect=tick), redirect_stderr(io.StringIO()) as log):
            self.d._purge_deletions()
        prefix = "upmsd: purge_retry kind=UpmsError"
        self.assertEqual(log.getvalue().splitlines(), [
            f"{prefix} code=payload_unavailable reason=key", f"{prefix} code=payload_unavailable reason=kms",
            f"{prefix} code=replica_unavailable reason=kms", f"{prefix} code=replica_unavailable",
            f"{prefix} code=replica_unavailable"])

    def daemon_retry_delay(self, version):
        self.configure(version)
        first = self.add("Purge keeps failing on this deletion.")
        failed_deletion = self.build_tier(APPEND, "A", version)
        self.damage_wrap(failed_deletion)
        first_id = self.delete_target(first)
        self.inst.purge.tick()
        second = self.add("Fresh deletion behind a failed deletion.")
        second_id = self.delete_target(second)
        corrections = []
        for i in range(2):
            target = self.put_spans(self.a, 1, 21 + i, f"Correction turn {i}.")
            part = self.builder().build(self.a, APPEND, tier="A", embedding_version=version)
            corrections.append((target, part))
        for target, _ in corrections:
            self.correct_in(self.a, target)
        failed, healthy = [part for _, part in corrections]
        self.damage_wrap(failed)
        now = 0
        live_at, rewrite_at = [], []
        live, rewrite = self.inst.purge._live, purge._rewrite

        def wait(seconds):
            nonlocal now
            now += seconds
            return now > 2

        def observe_live(identity, *args):
            live_at.append((identity, now))
            return live(identity, *args)

        def observe_rewrite(txn, jobs, identity):
            rewrite_at.append((identity, now))
            return rewrite(txn, jobs, identity)

        with (patch.object(purge, "monotonic", lambda: now),
              patch.object(self.d._stop, "wait", side_effect=wait) as waits,
              patch.object(self.inst.purge, "_live", side_effect=observe_live),
              patch.object(purge, "_rewrite", side_effect=observe_rewrite)):
            self.d._purge_deletions()
        self.assertEqual(waits.call_args_list, [call(0.25)] * 9)
        self.assertEqual([t for ref, t in live_at if ref == first_id], [0.25, 1.5])
        self.assertEqual([t for ref, t in live_at if ref == second_id], [0.5, 0.75])
        self.assertEqual([t for ref, t in rewrite_at if ref == failed.identity], [0.25, 1.5])
        self.assertEqual([t for ref, t in rewrite_at if ref == healthy.identity], [0.5])
        self.assert_target_purged(second, second_id)
        self.assert_part_discarded(healthy)

    def scheduled_retry_delay(self, _version):
        first, second = [self.add(f"Scheduled retry {i}.") for i in range(2)]
        first_id, second_id = [self.drop({"plan": {"logical_id": self.logical(ref)}}, self.owner)["deletion_id"]
                               for ref in (first, second)]
        self.sql("UPDATE canonical.deletion SET execute_at=clock_timestamp() WHERE deletion_id=ANY(%s)",
                 ([first_id, second_id],))
        now = 0
        attempts = []
        controller = self.inst.purge
        execute = controller._execute

        def run(identity):
            attempts.append((identity, now))
            if identity == first_id:
                raise UpmsError("restore_unresolved")
            return execute(identity)

        with patch.object(purge, "monotonic", lambda: now), patch.object(controller, "_execute", side_effect=run):
            for now in (0.25, 0.5, 0.75, 1.0, 1.25, 1.5):
                controller.tick(retry_delay=purge.RETRY_DELAY)
        self.assertEqual([t for ref, t in attempts if ref == first_id], [0.25, 1.5])
        self.assertEqual([t for ref, t in attempts if ref == second_id], [0.25])
        self.assert_target_purged(second, second_id)

    def lost_rewrite_reply(self, version):
        self.configure(version)
        target = self.add("One deletion behind a lost commit reply.")
        self.build_tier(APPEND, "E1", version)
        self.build_tier(APPEND, "A", version)
        identity = self.delete_target(target)
        self.inst.purge.tick()
        pending, = self.sql("SELECT rewrite_segments FROM canonical.deletion WHERE deletion_id=%s", (identity,))[0]
        self.assertEqual(len(pending), 2)
        original = self.inst.committer.internal

        def lose_reply(operation):
            outcome = original(operation)
            if operation.__name__ == "step":
                raise psycopg.OperationalError("private_fixture_marker")
            return outcome

        with redirect_stderr(io.StringIO()) as log, patch.object(self.inst.committer, "internal", lose_reply):
            self.inst.purge.tick()
        self.assertEqual(log.getvalue().splitlines(), [
            f"upmsd: deletion_rewrite_retry kind=OperationalError deletion={identity} reason=database"])
        self.assertEqual(self.sql("SELECT state,rewrite_segments FROM canonical.deletion WHERE deletion_id=%s", (identity,)),
                         [("purging", pending[1:])])
        self.finish_purge()
        self.assert_target_purged(target, identity)

    def lost_batch_reply(self, _version):
        targets = [self.add(f"Cleanup batch unit {i}.") for i in range(3)]
        identity = self.drop(targets, self.owner)["deletion_id"]
        self.inst.purge.tick()
        original = self.inst.committer.internal

        def lose_reply(operation):
            outcome = original(operation)
            if operation.__name__ == "step":
                raise psycopg.OperationalError("private_fixture_marker")
            return outcome

        def pending_units():
            return self.sql("SELECT count(*) FROM canonical.deletion_unit WHERE deletion_id=%s AND pending",
                            (identity,))

        self.assertEqual(pending_units(), [(3,)])
        with (patch.object(purge, "CLEANUP_BATCH", 1),
              patch.object(self.inst.committer, "internal", lose_reply), redirect_stderr(io.StringIO()) as log):
            self.assertFalse(self.inst.purge.tick())
        self.assertEqual(pending_units(), [(2,)])
        self.assertEqual(self.state_of(identity), "purging")
        self.assertEqual(log.getvalue().splitlines(), [
            f"upmsd: deletion_rewrite_retry kind=OperationalError deletion={identity} reason=database"])
        self.finish_purge()
        for target in targets:
            self.assert_target_purged(target, identity)

    def preparation_error(self, _version, *, acknowledge):
        target = self.add("Failure before the purge step.")
        identity = self.delete_target(target)
        if acknowledge:
            self.sql("UPDATE canonical.deletion SET state='requested', barrier_ack_at=NULL WHERE deletion_id=%s",
                     (identity,))
            fault = patch.object(deletion, "finish", side_effect=psycopg.OperationalError("private_fixture_marker"))
        else:
            original = self.inst.committer.internal

            def lose_reply(operation):
                outcome = original(operation)
                if operation.__name__ == "<lambda>":
                    raise psycopg.OperationalError("private_fixture_marker")
                return outcome

            fault = patch.object(self.inst.committer, "internal", lose_reply)
        with fault, redirect_stderr(io.StringIO()) as log:
            self.assertTrue(self.inst.purge.tick())
        self.assertEqual(self.state_of(identity), "requested" if acknowledge else "purging")
        self.assertEqual(log.getvalue().splitlines(), [
            f"upmsd: deletion_prepare_retry kind=OperationalError deletion={identity} reason=database"])
        self.finish_purge()
        self.assert_target_purged(target, identity)


def add_vector_case(method, name, version, *args):
    # The fixture holds its database across methods. Each history starts clean.
    def run(self):
        method(self, version, *args)

    cls = f"Vector_{name}_{version}"
    globals()[cls] = type(cls, (WholeVectorStreams,),
                          {"__module__": __name__, f"test_{name}_{version}": run})


for configuration in (1, 2):
    add_vector_case(WholeVectorStreams.stage_loss_is_rechecked, "stage_loss_rechecked", configuration)
    add_vector_case(WholeVectorStreams.damaged_tier_offers_rebuild_only, "damaged_tier_offers_rebuild", configuration)
    for tail in (False, True):
        add_vector_case(WholeVectorStreams.recover_after_rebuild_drop, f"recover_rebuild_tail_{tail}",
                        configuration, tail)
    add_vector_case(WholeVectorStreams.recover_after_purge_drop, "recover_purge", configuration)
    add_vector_case(WholeVectorStreams.recover_same_position, "recover_same_position", configuration)
    add_vector_case(WholeVectorStreams.purge_drops_dependent_tail, "purge_prefix", configuration)
    for action in ("delete", "correct", "redact"):
        add_vector_case(WholeVectorStreams.purge_during_rebuild, f"purge_{action}", configuration, action)
    add_vector_case(WholeVectorStreams.purge_during_rebuild, "stage_body", configuration, "stage_body")
    add_vector_case(WholeVectorStreams.overlap_after_failed_rebuild, "overlap", configuration)
    add_vector_case(WholeVectorStreams.schedule_cleared_retry, "schedule_cleared_retry", configuration)
    for damage_kind in ("all", "prefix", "key", "summary"):
        add_vector_case(WholeVectorStreams.damage_during_failed_rebuild, f"damage_{damage_kind}",
                        configuration, damage_kind)

add_vector_case(WholeVectorStreams.filtered_stream_still_checks_hidden_owner, "filtered_stream", 2)
for exact_tier in ("E1", "E2"):
    for after_restore in (False, True):
        add_vector_case(WholeVectorStreams.recover_exact_purge,
                        f"recover_purge_{exact_tier}_restore_{after_restore}", 1, exact_tier, after_restore)


def add_lost_case(name, method, *args, **kwargs):
    def run(self):
        method(self, 2, *args, **kwargs)

    globals()[name] = type(name, (LostPurgeParts,),
                           {"__module__": __name__, f"test_X32_{name}": run})


for tier in ("E1", "E2", "A"):
    for damage in ("authentication", "format"):
        add_lost_case(f"{tier}_{damage}", LostPurgeParts.lost_bytes, tier, damage)
    add_lost_case(f"{tier}_key_refused", LostPurgeParts.refused_key, tier)
    add_lost_case(f"{tier}_lease_expired", LostPurgeParts.expired_key, tier)
add_lost_case("correction_damage", LostPurgeParts.damaged_correction)
add_lost_case("deletion_wrap", LostPurgeParts.damaged_wrap, correction=False)
add_lost_case("correction_wrap", LostPurgeParts.damaged_wrap, correction=True)
add_lost_case("pinned_rollback", LostPurgeParts.pinned_rollback)
add_lost_case("correction_turns", LostPurgeParts.correction_turns, other_scope=True)
add_lost_case("correction_turns_same_scope", LostPurgeParts.correction_turns, other_scope=False)
add_lost_case("deletion_turns", LostPurgeParts.deletion_turns)
add_lost_case("staged_correction", LostPurgeParts.rebuild_before_cleanup)
add_lost_case("failure_log", LostPurgeParts.deletion_failure_log)
add_lost_case("retry_delay", LostPurgeParts.daemon_retry_delay)
add_lost_case("lost_rewrite_reply", LostPurgeParts.lost_rewrite_reply)
add_lost_case("deferred_deletion", LostPurgeParts.deferred_deletion)
add_lost_case("locked_deletion", LostPurgeParts.locked_deletion)
add_lost_case("productive_deletion", LostPurgeParts.productive_deletion)
add_lost_case("correction_waits_for_deletion", LostPurgeParts.correction_waits_for_deletion)
add_lost_case("correction_database_error", LostPurgeParts.correction_database_error)
add_lost_case("failure_record_database_error", LostPurgeParts.failure_record_database_error)
add_lost_case("recurring_failure", LostPurgeParts.recurring_failure)
add_lost_case("controller_error_detail", LostPurgeParts.controller_error_detail)
add_lost_case("daemon_error_detail", LostPurgeParts.daemon_error_detail)
add_lost_case("lost_batch_reply", LostPurgeParts.lost_batch_reply)
add_lost_case("acknowledgement_error", LostPurgeParts.preparation_error, acknowledge=True)
add_lost_case("start_reply_lost", LostPurgeParts.preparation_error, acknowledge=False)
add_lost_case("scheduled_retry_delay", LostPurgeParts.scheduled_retry_delay)
