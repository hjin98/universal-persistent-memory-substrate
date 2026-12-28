"""A rebuild owns the coverage proof for the parts it will publish."""
from collections import Counter
from contextlib import redirect_stderr
from dataclasses import replace
from concurrent.futures import ThreadPoolExecutor
import io
from types import SimpleNamespace
import unittest
from unittest.mock import call, patch

import psycopg

from upms import (archive, authz, capture, chunks, crypto, deletion, delivery, e2, embedding, index, index_jobs, lang, lexical,
                  purge, reads, release, search, similarity, worker)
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

        if tier == "A" and not lasting:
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
            self.assertEqual(self.sql("SELECT attempts,reason FROM serving.index_retry WHERE revision_id=%s",
                                      (record,)), [(2, "payload_io")])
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

    def fail_text_open(self, target):
        payload, = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id=%s", (target,))[0]
        read = lexical.payload

        def unavailable(store, tenant, ref, *args):
            if ref == payload:
                raise UpmsError("payload_unavailable", reason="payload_io")
            return read(store, tenant, ref, *args)

        return patch.object(lexical, "payload", unavailable)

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
        with self.fail_text_open(failed):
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
        with self.fail_text_open(long):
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
        self.jobs._retrieval.clear()    # what the searches above reached would bring these notes back by another way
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
        self.assert_part_discarded(first)           # with the correction, and the tail that depends on it (D4 §15, U12)
        self.assert_part_discarded(tail)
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
        self.assertEqual(log.getvalue().splitlines(), [
            f"upmsd: correction_rewrite_retry kind={kind} scope={self.b} tier=A segment={part.identity}"
            f" code=payload_unavailable reason={reason}" for kind, reason in (("UpmsError", "key"), ("KmsUnavailable", "kms"))])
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


class StagedParts(waiting.WaitingFixture):
    """Each part of the index is checked in the commit that publishes it (D4 §15 with Amendment 27, part A; U3, U12)."""

    build_tier = RebuildCoverage.build_tier
    body = LostPurgeParts.body
    delete_target = LostPurgeParts.delete_target
    finish_purge = WholeVectorStreams.finish_purge
    assert_part_discarded = LostPurgeParts.assert_part_discarded
    assert_target_purged = LostPurgeParts.assert_target_purged

    def setUp(self):
        super().setUp()
        self.grant(False)
        self.jobs.served, self.jobs.batch_spans = embedding.VERSIONS[1], 1000

    def add(self, text, scope=None):
        return self.put_spans(scope or self.b, 1, 20, text)

    def state(self, part):
        return self.sql("SELECT state FROM canonical.segment WHERE segment_id=%s", (part.identity,))[0][0]

    def staged(self, tier, scope=None):
        return {ref: set(ranges) for ref, ranges in self.sql(
            "SELECT segment_id, span_ranges FROM canonical.segment WHERE state='building' AND tier=%s AND scope_id=%s",
            (tier, scope or self.b))}

    def stage(self, tier, *, rotation=False):
        """One staged part with a private note and its neighbour; a later note waits for the next batch."""
        self.finish_purge()
        private, neighbour = self.add("Private note on issue #7001."), self.add("Neighbour on issue #7002.")
        self.finish(tier, APPEND)
        later = self.add("Later note on issue #7003.")
        if rotation:
            self.jobs.rotate(self.b, new_id())
        else:
            self.jobs.queue(self.b, new_id(), tier)
        with reads.read_snapshot(self.core_dsn) as conn:
            spans = len(lexical.spans(conn, self.tenant, self.b, 1, 2**63 - 1))
        with patch.object(self.jobs, "batch_spans", spans - 1):
            part = self.build_tier(REBUILD, tier, 1)
        self.assertEqual(self.state(part), "building")
        self.assertTrue({private, neighbour} <= part.span_ranges.keys())
        self.assertNotIn(later, part.span_ranges)
        return private, neighbour, later, part

    def finish(self, tier, mode=REBUILD, scope=None):
        """All batches of the tier that are due."""
        for _ in range(12):
            if mode not in {job["mode"] for job in self.jobs.schedule(tier=tier) if job["scope"] == (scope or self.b)}:
                return
            self.builder().build(scope or self.b, mode, tier=tier, embedding_version=1)
        self.fail("the tier did not end its work")

    def correct(self, ref):
        self.applied("correct", ref, conn=self.owner, replacement="Corrected note.")

    def test_U12_no_staged_part_is_published_after_a_removal_of_its_note(self):
        for tier in ("E1", "E2", "A"):
            for remove in (self.delete_target, self.correct):
                with self.subTest(tier=tier, remove=remove.__name__):
                    private, neighbour, later, part = self.stage(tier)
                    identity = remove(private)
                    self.assert_part_discarded(part)            # with the removal's own commit, before any purge
                    if identity or tier == "A":                 # a correction of vectors has its rewrite first
                        self.finish_purge()                     # after a purge no row names the removal's parts
                    if identity:
                        self.assert_target_purged(private, identity)
                    self.finish(tier)
                    self.assertEqual(self.state(part), "retired")
                    self.assertNotIn(private, self.published(self.b, tier))
                    self.assertTrue({neighbour, later} <= self.published(self.b, tier))

    def test_U12_a_tag_that_bars_a_tier_ends_its_staged_parts(self):
        """Amendment 27: restrictions are checked too. Only E1 takes a text whose tag nobody can satisfy (R8-2)."""
        for tier, stays in (("E1", True), ("E2", False), ("A", False)):
            with self.subTest(tier=tier):
                private, neighbour, later, part = self.stage(tier)
                self.ok(self.owner, "add_restriction_tag", request_id=new_id(), target=private, tag="nobody")
                self.assertEqual(self.state(part), "building" if stays else "retired")
                read, opened = lexical.payload, []
                with patch.object(lexical, "payload", side_effect=lambda store, tenant, ref, *args: (
                        opened.append(ref), read(store, tenant, ref, *args))[1]):
                    self.finish(tier)
                self.assertEqual(self.state(part), "published" if stays else "retired")
                found = self.published(self.b, tier)
                self.assertTrue({neighbour, later} <= found)
                refs = dict(self.sql("SELECT payload_ref, revision_id FROM canonical.event"))
                self.assertEqual(private in {refs.get(ref) for ref in opened}, False)       # covered without a word of it

    def test_U12_a_removal_in_another_scope_ends_the_batch_that_names_it(self):
        for mode in (APPEND, REBUILD):
            for staged in (False, True) if mode == REBUILD else (False,):
                with self.subTest(mode=mode, staged=staged):
                    target, note = self.add("Target in the other scope."), self.add("A note that names it.", self.a)
                    self.sql("INSERT INTO canonical.declaration (revision_id,declaration_no,tenant_id,commit_position,"
                             "committed_at,declaration_kind,referent_ref,sealed) SELECT revision_id,0,tenant_id,"
                             "commit_position,committed_at,'referent',%s,''::bytea FROM canonical.record"
                             " WHERE revision_id=%s", (target, note))
                    if mode == REBUILD:
                        self.jobs.queue(self.a, new_id(), "E2")
                    build = self.builder().build
                    if staged:
                        self.add("A note for the next batch.", self.a)
                        with reads.read_snapshot(self.core_dsn) as conn:
                            spans = len(lexical.spans(conn, self.tenant, self.a, 1, 2**63 - 1))
                        with patch.object(self.jobs, "batch_spans", spans - 1):
                            part = build(self.a, mode, tier="E2")
                        self.assertEqual(self.state(part), "building")
                        self.assertIn(note, part.span_ranges)
                        identity = self.delete_target(target)
                        self.assert_part_discarded(part)
                    else:
                        deleted = []
                        with self.assertRaises(UpmsError) as refused:
                            build(self.a, mode, tier="E2", before_publish=lambda _: deleted.append(self.delete_target(target)))
                        self.assertEqual(refused.exception.fields.get("reason"), "e1_barrier")
                        identity, = deleted
                    self.finish_purge()
                    self.assert_target_purged(target, identity)
                    for m in (APPEND, REBUILD):
                        self.finish("E2", m, self.a)
                    self.assertIn(note, self.published(self.a, "E2"))
                    self.assertFalse(self.terms_of(target, self.a))

    def tagged(self, ref):
        (home,), = self.sql("SELECT home_scope FROM canonical.record WHERE revision_id=%s", (ref,))
        done = self.inst.logged.run(principal=self.peer if home == self.a else self.ids["owner"], request_id=new_id(),
                                    operation="restriction_tag", args={"target": ref, "tag": "nobody"})
        self.assertEqual(done.outcome, "committed")

    def test_p77_a_tag_bars_the_referent_from_the_parts_of_other_scopes(self):
        """Amendment 27, part A: E2 referents are checked in every contributing scope, against removals and restrictions."""
        for staged in (False, True):
            with self.subTest(staged=staged):
                target, note = self.add("Target in the other scope."), self.add("A note that names it.", self.a)
                self.sql("INSERT INTO canonical.declaration (revision_id,declaration_no,tenant_id,commit_position,"
                         "committed_at,declaration_kind,referent_ref,sealed) SELECT revision_id,0,tenant_id,"
                         "commit_position,committed_at,'referent',%s,''::bytea FROM canonical.record"
                         " WHERE revision_id=%s", (target, note))
                self.jobs.queue(self.a, new_id(), "E2")
                self.add("A note for the next batch.", self.a)
                with reads.read_snapshot(self.core_dsn) as conn:
                    spans = len(lexical.spans(conn, self.tenant, self.a, 1, 2**63 - 1))
                with patch.object(self.jobs, "batch_spans", spans - 1):
                    if staged:
                        part = self.builder().build(self.a, REBUILD, tier="E2")
                        self.assertIn(note, part.span_ranges)
                        self.assertTrue(self.terms_of(target, self.a))
                        self.tagged(target)
                        self.assertEqual(self.state(part), "retired")
                    else:
                        with self.assertRaises(UpmsError) as refused:
                            self.builder().build(self.a, REBUILD, tier="E2", before_publish=lambda _: self.tagged(target))
                        self.assertEqual(refused.exception.fields.get("reason"), "e1_barrier")
                self.finish("E2", REBUILD, self.a)
                self.assertIn(note, self.published(self.a, "E2"))
                self.assertFalse(self.terms_of(target, self.a))

    def test_p79_index_requests_bind_ordinary_writes_and_replay_before_eligibility(self):
        """§6.2 reserves both job kinds before a separate write can use the identity."""
        client = self.connection("cli")
        self.add("Inputs for the rotation and rebuild.")
        rotation, rebuild = new_id(), new_id()
        self.jobs.rotate(self.b, rotation)
        self.jobs.queue(self.b, rebuild, "A")
        for request in (rotation, rebuild):
            reply = self.call(client, "capture_direct", request_id=request, text="Same request, different operation.")
            self.assertEqual(reply.get("error"), "idempotency_conflict")
        with patch.object(embedding, "policy", return_value=None):
            replay = self.call(client, "rebuild", request_id=rebuild, tier="A")
            self.assertEqual(replay.get("result"), {"state": "pending"}, replay)
            with self.assertRaises(UpmsError) as refused:
                self.jobs.queue(self.b, new_id(), "A")
            self.assertEqual(refused.exception.code, "processor_ineligible")
        for tier in ("E1", "E2", "A"):
            self.finish(tier)
        self.assertEqual(self.jobs.rotate(self.b, rotation)["state"], "published")
        self.assertEqual(self.jobs.request_status(self.b, rebuild, "A"), "published")

    def test_rp79_a_repeat_after_a_restore_queues_the_lost_job_again(self):
        """D4 §6.2: the canonical binding outlives the serving job, which no archive carries (F-RP79-01)."""
        self.add("A note.", self.a)
        request = new_id()
        self.jobs.queue(self.a, request, "E1")
        self.sql("TRUNCATE serving.e1_rebuild")
        for _ in range(2):
            self.jobs.queue(self.a, request, "E1")
        self.assertEqual(self.sql("SELECT count(*) FROM serving.e1_rebuild WHERE request_id = %s", (request,)), [(1,)])
        with self.assertRaises(UpmsError) as error:
            self.jobs.queue(self.a, request, "E2")
        self.assertEqual(error.exception.code, "idempotency_conflict")
        self.finish("E1", REBUILD, self.a)
        self.assertEqual(self.jobs.request_status(self.a, request, "E1"), "published")
        with patch.object(self.jobs.committer, "pending_request", return_value=True):   # an entry of the log has it
            with self.assertRaises(UpmsError) as error:
                self.jobs.queue(self.a, new_id(), "E1")
        self.assertEqual(error.exception.code, "idempotency_conflict")

    def test_rp79_a_purged_link_bars_no_rendering(self):
        """A reader may still have a rendering whose linked rendering is deleted, so the index keeps it (F-RP79-02)."""
        source, other = self.add("The first source."), self.add("The second source.")
        link = self.applied_rendering(source)
        ref = self.applied_rendering(other, link=link)
        self.delete_target(link)
        self.finish_purge()
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.rendering WHERE revision_id = %s", (link,)), [(0,)])
        with reads.read_snapshot(self.core_dsn) as conn:
            self.assertTrue(authz.readable(conn, authz.Caller(self.ids["owner"]), ref))
            for tier in ("E2", "A"):
                self.assertEqual(index_jobs.barred_units(conn, self.tenant, tier, [ref, other]), set(), tier)
            # A walk that its bound cuts short names a barred unit, never an allowed one.
            with patch.object(index_jobs.graph, "NODES", 1):
                self.assertEqual(index_jobs.barred_units(conn, self.tenant, "E2", [ref, other]), {ref})

    def test_p79_tag_reaches_an_indirect_rendering_name(self):
        """Amendment 27 A covers every contributing scope, including indirect rendering links."""
        source, ordinary = self.add("The restricted source."), self.add("Ordinary source.")
        first = self.applied_rendering(source, link=ordinary)       # only as its source does it name the tagged text
        linked = self.applied_rendering(ordinary, link=first)
        note = self.add("This note names the second rendering.", self.a)
        self.sql("INSERT INTO canonical.declaration (revision_id,declaration_no,tenant_id,commit_position,"
                 "committed_at,declaration_kind,referent_ref,sealed) SELECT revision_id,0,tenant_id,"
                 "commit_position,committed_at,'referent',%s,''::bytea FROM canonical.record WHERE revision_id=%s", (linked, note))
        self.jobs.queue(self.a, new_id(), "E2")
        self.add("The last note needs another batch.", self.a)
        with reads.read_snapshot(self.core_dsn) as conn:
            spans = len(lexical.spans(conn, self.tenant, self.a, 1, 2**63 - 1))
        with patch.object(self.jobs, "batch_spans", spans - 1):
            part = self.builder().build(self.a, REBUILD, tier="E2")
        self.assertEqual(self.state(part), "building")
        self.assertIn(part.identity, self.terms_of(linked, self.a))
        self.tagged(source)
        self.assertEqual(self.state(part), "retired", "a staged indirect name survived the tag")
        self.finish("E2", REBUILD, self.a)
        self.assertIn(note, self.published(self.a, "E2"))
        self.assertFalse(self.terms_of(linked, self.a), "a new part indexed the indirect name")

    def test_p79_a_repeated_tag_fences_without_retiring_a_staged_part(self):
        """Amendment 27 A keeps the part built under the already-effective tag."""
        target = self.add("This source is already barred.")
        self.tagged(target)
        note = self.add("A note whose referent is omitted.", self.a)
        self.sql("INSERT INTO canonical.declaration (revision_id,declaration_no,tenant_id,commit_position,"
                 "committed_at,declaration_kind,referent_ref,sealed) SELECT revision_id,0,tenant_id,"
                 "commit_position,committed_at,'referent',%s,''::bytea FROM canonical.record WHERE revision_id=%s", (target, note))
        self.jobs.queue(self.a, new_id(), "E2")
        self.add("The last note needs another batch.", self.a)
        with reads.read_snapshot(self.core_dsn) as conn:
            spans = len(lexical.spans(conn, self.tenant, self.a, 1, 2**63 - 1))
        with patch.object(self.jobs, "batch_spans", spans - 1):
            part = self.builder().build(self.a, REBUILD, tier="E2")
        self.assertEqual(self.state(part), "building")
        self.assertIn(note, part.span_ranges)
        self.assertFalse(self.terms_of(target, self.a))
        before, = self.sql("SELECT barrier_epoch FROM canonical.epoch WHERE scope_id = %s", (self.a,))
        self.tagged(target)
        self.assertEqual(self.state(part), "building", "a tag already in force retired the staged part")
        self.assertEqual(self.sql("SELECT barrier_epoch FROM canonical.epoch WHERE scope_id = %s", (self.a,)),
                         [(before[0] + 1,)])
        self.finish("E2", REBUILD, self.a)
        self.assertEqual(self.state(part), "published")

    def test_rb71_the_identity_of_a_request_for_another_scope_is_refused(self):
        """D4 §6.2: one request has one operation and one scope."""
        self.sql("DROP INDEX canonical.scope_one_personal")
        self.addCleanup(self.sql, "CREATE UNIQUE INDEX scope_one_personal ON canonical.scope (tenant_id, owner)"
                                  " WHERE scope_type = 'personal'")
        self.sql("UPDATE canonical.scope SET owner = %s WHERE scope_id = %s", (self.ids["owner"], self.a))
        self.addCleanup(self.sql, "UPDATE canonical.scope SET owner = %s WHERE scope_id = %s", (self.peer, self.a))
        rotated = new_id()
        self.jobs.rotate(self.a, rotated)
        for tier in ("E1", "E2"):
            queued = new_id()
            self.jobs.queue(self.a, queued, tier)
            self.jobs.queue(self.a, queued, tier)           # the same request again
            for request in (queued, rotated):
                with self.subTest(tier=tier, rotated=request == rotated), self.assertRaises(UpmsError) as refused:
                    self.jobs.queue(self.b, request, tier)
                self.assertEqual(refused.exception.code, "idempotency_conflict")
        for request in (queued, rotated):
            with self.subTest(request == rotated), self.assertRaises(UpmsError) as refused:
                self.jobs.rotate(self.b, request)
            self.assertEqual(refused.exception.code, "idempotency_conflict")
        for tier in ("E1", "E2"):                           # leave nothing due for the other tests
            self.finish(tier, REBUILD, self.a)

    def test_rb71_what_names_a_rendering_of_a_barred_text_is_fenced_and_leaves_the_name_out(self):
        """A rendering is barred with its source: also as a referent, in every scope (Amendment 27, part A)."""
        source, note = self.add("The text itself."), self.add("A note that names its rendering.", self.a)
        rendered = self.applied_rendering(source)
        self.sql("INSERT INTO canonical.declaration (revision_id,declaration_no,tenant_id,commit_position,"
                 "committed_at,declaration_kind,referent_ref,sealed) SELECT revision_id,0,tenant_id,"
                 "commit_position,committed_at,'referent',%s,''::bytea FROM canonical.record"
                 " WHERE revision_id=%s", (rendered, note))
        with self.assertRaises(UpmsError) as refused:       # the batch at work when the tag comes
            self.builder().build(self.a, APPEND, tier="E2", before_publish=lambda _: self.tagged(source))
        self.assertEqual(refused.exception.fields.get("reason"), "e1_barrier")
        self.finish("E2", APPEND, self.a)
        self.assertIn(note, self.published(self.a, "E2"))
        self.assertFalse(self.terms_of(rendered, self.a))

    def test_p77_a_rendering_is_barred_with_what_it_depends_on(self):
        self.grant(True)
        self.jobs.served = embedding.VERSIONS[2]
        for tier in ("E2", "A"):
            for barred in ("source", "link"):
                with self.subTest(tier=tier, barred=barred):
                    while any(job["scope"] == self.b for job in self.jobs.schedule(tier=tier)):
                        self.builder().build(self.b, APPEND, tier=tier, embedding_version=2)
                    refs = {"source": self.add("He fixed it yesterday."), "link": self.add("The basis of it.", self.a)}
                    rendering = self.applied_rendering(refs["source"], link=refs["link"])
                    with self.assertRaises(UpmsError) as refused:       # the batch at work when the tag comes
                        self.builder().build(self.b, APPEND, tier=tier, embedding_version=2,
                                             before_publish=lambda _: self.tagged(refs[barred]))
                    self.assertEqual(refused.exception.fields.get("reason"), "e1_barrier")
                    job = self.jobs.begin(self.b, APPEND, tier, 2)
                    self.assertEqual(set(job.excluded), {rendering, *([refs["source"]] if barred == "source" else [])})

    def test_p77_no_credit_before_the_bodies_retired_since_the_purge_commit_are_gone(self):
        """Amendment 27: they leave before any deletion in their scope reaches ``purged_live``. The standby has to replay
        their removal too. Each step reads the durable row, as after a restart."""
        self.add("A note beside the target.")
        old = [self.build_tier(APPEND, "E1", 1)]
        self.add("Another note.")
        old.append(self.build_tier(APPEND, "E1", 1))
        identity = self.delete_target(self.add("The target."))
        parts = [part.identity for part in old]

        def step():
            committer, hook = self.inst.committer, lambda _: None
            with psycopg.connect(committer.conninfo, autocommit=True) as conn:
                proof = purge._prepare_mirror(committer, deletion.work_row(conn, committer.tenant_id, identity), hook)
            committer.internal(lambda txn: purge._step(
                txn, self.jobs, self.inst.store, deletion.work_row(txn.conn, txn.tenant_id, identity), hook, proof))
            (state, position, surfaces), = self.sql("SELECT state,purged_position,surfaces FROM canonical.deletion"
                                                    " WHERE deletion_id=%s", (identity,))
            standby, = (s for s in surfaces if s["surface"] == "standby")
            self.assertEqual(standby["position"], position)
            left, = self.sql("SELECT count(*) FROM serving.e1_body WHERE segment_id=ANY(%s)", (parts,))[0]
            return state, standby["state"], left, position

        with patch.object(purge.mirror, "pending_copy", return_value=object()), patch.object(purge.mirror, "purge"), \
                patch.object(index_jobs, "BODY_BATCH", 1):
            *first, purged = step()
            self.assertEqual(first, ["purging", "pending", 2])
            self.sql("UPDATE canonical.segment SET state='retired' WHERE segment_id=ANY(%s)", (parts,))
            for left in (1, 0):
                *seen, position = step()
                self.assertEqual(seen, ["purging", "pending", left])
                self.assertGreater(position, purged)
                purged = position
            self.assertEqual(step(), ("purged_live", "complete", 0, purged))

    def test_p77_a_correction_rewrites_the_vectors_of_other_scopes(self):
        """D4 §9.4: a correction of the link rejects the rendering through ancestry, and its vector is purged."""
        self.grant(True)
        self.jobs.served = embedding.VERSIONS[2]
        source, link = self.add("A source that stays."), self.add("The basis of one insertion.", self.a)
        rendering = self.applied_rendering(source, link=link)
        part = self.builder().build(self.b, APPEND, tier="A", embedding_version=2)
        self.assertIn(rendering, part.span_ranges)
        self.inst.logged.run(principal=self.peer, request_id=new_id(), operation="correction",
                             args={"target_revision": link, "retraction": True, "actor_session": None})
        self.assertEqual(self.sql("SELECT scope_id,segment_id FROM serving.a_rewrite"), [(self.b, part.identity)])
        self.assertEqual(set(self.sql("SELECT scope_id FROM serving.a_cleanup")), {(self.a,), (self.b,)})
        self.finish_purge()
        self.assertEqual(self.sql("SELECT 1 FROM serving.a_body WHERE segment_id=%s", (part.identity,)), [])
        self.assertEqual(self.sql("SELECT 1 FROM serving.a_rewrite UNION ALL SELECT 1 FROM serving.a_cleanup"), [])

    def test_p77_the_proof_of_a_partial_rebuild_opens_nothing_from_a_snapshot_before_the_removal(self):
        """D4 §15: a new use needs an unwrap that is ordered after the barrier."""
        self.sql("DELETE FROM serving.index_retry")             # what an earlier test left waiting
        self.stage("E1")
        job = self.jobs.begin(self.b, REBUILD, "E1")
        committer, unwrap, readable, seen = self.inst.committer, self.inst.kms.unwrap, self.jobs._readable_stage, []

        def removed(conn, pending):
            self.assertFalse(committer._commit_lock._is_owned(), "the staged proof must run outside the commit lock")
            refs = [ref for part in pending for ref in part.span_ranges]
            with ThreadPoolExecutor(1) as pool:
                pool.submit(committer.internal, lambda txn: deletion.fence_removal(
                    txn, {self.b}, self.ids["owner"], refs)).result(20)
            seen.append(set(refs))
            return readable(conn, pending)

        def observed(wrapper, wrapped, context):
            if seen:
                seen.append(context)
            return unwrap(wrapper, wrapped, context)

        with patch.object(self.jobs, "_readable_stage", removed), patch.object(self.inst.kms, "unwrap", observed), \
                self.assertRaises(UpmsError):
            self.jobs.publish(job, failed=[(*ref, "payload_io") for ref in job.selected])
        refs, *contexts = seen
        self.assertTrue(refs)
        self.assertEqual([c for c in contexts if any(ref.encode() in c for ref in refs)], [])

    def test_W38_four_texts_lost_after_staging_do_not_stop_every_attempt(self):
        revisions = sorted(new_id() for _ in range(5))
        part = SimpleNamespace(tier="E1", scope=self.b, first=1, last=9,
                               span_ranges={ref: [[0, 1]] for ref in revisions})
        tried, lost, clock, delay = [], set(revisions[:4]), [0.0], [0.0]

        def read(_, span):
            tried.append(span.revision)
            clock[0] += delay[0]
            if span.revision in lost:
                raise OSError("fixture lost text")

        with patch.object(index_jobs, "barred_units", return_value=False), patch.object(self.jobs, "read", read), \
                patch.object(self.jobs, "clock", lambda: clock[0]), \
                patch.object(index_jobs.lexical, "spans", lambda *_, revision, **__: [SimpleNamespace(revision=revision)]):
            self.assertTrue(self.jobs._readable_stage(None, [part]), "four fast failures leave a turn for the fifth")
            self.assertEqual(tried, revisions)
            tried.clear()
            delay[0] = 0.4
            lost.update(revisions)
            self.assertFalse(self.jobs._readable_stage(None, [part]), "an outage holds the switch back")
            self.assertEqual(tried, revisions[:4], "four slow failures end the check")
            tried.clear()
            lost.remove(revisions[-1])
            self.assertTrue(self.jobs._readable_stage(None, [part]), "the next check resumes beyond those failures")
            self.assertEqual(tried, revisions[-1:])

    def terms_of(self, referent, scope):
        """The bodies of E2 in ``scope``, in whatever state, that hold the keyed term of ``referent``."""
        found = []
        with reads.read_snapshot(self.core_dsn) as conn:
            parts = {part.identity: part for state in ("published", "building")
                     for part in index.segments(conn, self.tenant, scope, "E2", state)}
            for ref, body in conn.execute("SELECT segment_id, postings FROM serving.e2_body WHERE scope_id=%s", (scope,)):
                self.assertIn(ref, parts)
                key = self.jobs.index_key(conn, scope, parts[ref].key_version).use(self.jobs.clock)
                postings = index.decode(self.tenant, parts[ref], index.POSTINGS, key, body)
                if e2.term_hash(key, "referent", referent, parts[ref].version) in postings:
                    found.append(ref)
        return found

    def test_U12_a_staged_part_without_its_body_is_not_published(self):
        for tier in ("E1", "E2"):
            with self.subTest(tier=tier):
                private, neighbour, later, part = self.stage(tier)
                # Before the next batch, and in the last moment before its commit.
                for before in (True, False):
                    lose = lambda *_: self.sql(f"DELETE FROM serving.{tier.lower()}_body WHERE segment_id=%s",
                                               (part.identity,))
                    if before:
                        lose()
                        with patch.object(self.jobs, "batch_spans", len(part.span_ranges)):
                            part = self.build_tier(REBUILD, tier, 1)
                        self.assertEqual(self.state(part), "building")
                    else:
                        with self.assertRaises(UpmsError) as refused:
                            self.builder().build(self.b, REBUILD, tier=tier, before_publish=lose)
                        self.assertEqual(refused.exception.fields.get("reason"), "index_selection")
                self.finish(tier)
                self.assertTrue({private, neighbour, later} <= self.published(self.b, tier))
                with reads.read_snapshot(self.core_dsn) as conn:
                    parts = index.published(conn, self.tenant, self.b, tier)
                    self.assertFalse(similarity.unbacked_parts(conn, self.tenant, parts))

    def test_a_failed_note_is_tried_again_whole_and_then_span_by_span(self):
        self.finish("E1", APPEND)
        note, other = self.put_spans(self.b, 3, 20, "Three spans of one note. "), self.add("Another note.")
        seal, turns = index.Builder.seal, []

        def sealed(built, *args):
            turns.append(sum(hi - lo for runs in built.segment.span_ranges.values() for lo, hi in runs))
            if any(lo <= 1 < hi for lo, hi in built.segment.span_ranges.get(note, ())):
                raise MemoryError
            return seal(built, *args)

        with patch.object(index.Builder, "seal", sealed), redirect_stderr(io.StringIO()):
            for _ in range(8):
                self.sql("UPDATE serving.index_retry SET retry_at=retry_at - interval '1 hour'")
                self.build_tier(APPEND, "E1", 1)
        self.assertEqual((turns[0], sorted(turns[1:3]), set(turns[3:])), (4, [1, 3], {1}))
        self.assertIn(other, self.published(self.b, "E1"))
        self.assertEqual(self.sql("SELECT revision_id, span_no FROM serving.index_retry"), [(note, 1)])

    def test_p77_the_sweep_does_not_pass_over_a_span_between_two_that_failed(self):
        self.finish("E1", APPEND)
        note = self.put_spans(self.b, 3, 20, "Three spans of one note. ")
        for number in (0, 2):
            self.sql("INSERT INTO serving.index_retry (tenant_id,scope_id,tier,program,revision_id,span_no,reason,attempts,isolated,"
                     "retry_at) VALUES (%s,%s,'E1',%s,%s,%s,'index_input',1,false,'-infinity')",
                     (self.tenant, self.b, index.analyzer.VERSION, note, number))
        for numbers in ((1,), (0, 2)):
            job = self.jobs.begin(self.b, APPEND, sweep=True)
            self.assertEqual(job.selected, tuple((note, number) for number in numbers))
            self.jobs.publish(job, failed=[(*ref, "index_input") for ref in job.selected])

    def test_U12_a_switch_of_keys_checks_the_bodies_of_both_tiers(self):
        private, _, later, _ = self.stage("E1", rotation=True)
        self.finish("E1")
        self.sql("DELETE FROM serving.e1_body WHERE segment_id=%s", (next(iter(self.staged("E1"))),))
        served = self.published(self.b, "E1")
        self.finish("E2")
        self.assertEqual(self.published(self.b, "E1"), served)      # nothing was switched
        self.finish("E1")
        self.assertFalse(self.staged("E1") or self.staged("E2"))
        for tier in ("E1", "E2"):
            self.assertTrue({private, later} <= self.published(self.b, tier))

    def left(self, tier="E1"):
        return {ref for ref, in self.sql(f"SELECT segment_id FROM serving.{tier.lower()}_body b WHERE NOT EXISTS (SELECT 1"
                                         " FROM canonical.segment s WHERE s.segment_id=b.segment_id"
                                         " AND s.state IN ('published','building'))")}

    def switched(self, parts):
        """A switch of E1 in the peer scope that has more old bodies than one commit removes."""
        named = self.add("Note in the peer scope.", self.a)
        for i in range(parts):
            self.add(f"Old part {i} of issue #7001.", self.a)
            self.builder().build(self.a, APPEND, tier="E1")
        old = {ref for ref, in self.sql("SELECT segment_id FROM canonical.segment WHERE scope_id=%s AND tier='E1'"
                                        " AND state='published'", (self.a,))}
        self.jobs.queue(self.a, new_id(), "E1")
        self.finish("E1", scope=self.a)
        self.assertFalse(old & {ref for ref, in self.sql("SELECT segment_id FROM canonical.segment WHERE state='published'")})
        return named, old

    def test_U12_a_switch_leaves_old_bodies_that_a_restart_and_a_deletion_remove(self):
        from upms import index_jobs

        with patch.object(index_jobs, "BODY_BATCH", 1):
            _, old = self.switched(5)
            left = self.left()
            self.assertEqual((len(left), left < old), (4, True))            # one batch went with the switch
            restarted = purge.Controller(self.inst.logged, self.jobs, self.inst.store)
            with patch.object(self.inst.committer, "barrier_pending", return_value=True):
                restarted.tick()
            self.assertEqual(self.left(), left)                             # a removal that waits comes first
            for count in (3, 2):
                restarted.tick()
                self.assertEqual(len(self.left()), count)

            # A deletion in the other scope whose target this scope names: no live copy is reported gone before they are.
            target = self.add("Target of the deletion.")
            note, = self.sql("SELECT revision_id FROM canonical.record WHERE home_scope=%s AND kind='event'"
                             " ORDER BY commit_position LIMIT 1", (self.a,))[0]
            self.sql("INSERT INTO canonical.declaration (revision_id,declaration_no,tenant_id,commit_position,"
                     "committed_at,declaration_kind,referent_ref,sealed) SELECT revision_id,9,tenant_id,"
                     "commit_position,committed_at,'referent',%s,''::bytea FROM canonical.record"
                     " WHERE revision_id=%s", (target, note))
            identity = self.delete_target(target)
            seen = []
            with patch.object(restarted, "_retired_bodies"):                # by the steps of the deletion alone
                for _ in range(20):
                    seen.append((len(self.left()), self.state_of(identity) in ("serving_blocked", "purging")))
                    if not seen[-1][1]:
                        break
                    restarted.tick()
            self.assertEqual(seen[-1], (0, False))
            self.assertIn((1, True), seen)
            self.assertNotIn(True, [count > 0 and not waits for count, waits in seen])

    def test_U12_an_unrelated_removal_leaves_the_staged_parts(self):
        """U12: "Pass 60 s after staging": "Unchanged parts publish atomically without reopening them"."""
        keys, publish, attempts = self.inst.committer.key_cache, self.jobs.publish, []
        clock, passed = keys.clock, [0.0]

        def published(job, *args, **options):
            attempts.append(job.attempt)
            return publish(job, *args, **options)

        for owner, name, value in ((keys, "clock", lambda: clock() + passed[0]), (self.jobs, "publish", published),
                                   (self.jobs, "clock", lambda: clock() + passed[0])):
            self.enterContext(patch.object(owner, name, value))
        for rotation in (False, True):
            with self.subTest(rotation=rotation):
                gone = self.add("Unrelated note.")
                private, _, later, part = self.stage("E1", rotation=rotation)
                attempts[-1].check()                            # the time of the batch that staged the part, and its end
                passed[0] += crypto.KEY_CACHE_SECONDS
                with self.assertRaises(crypto.LeaseEnded):
                    attempts[-1].check()
                other = self.add("Written after the stage.")
                identity = self.delete_target(other)
                self.finish_purge()
                self.assert_target_purged(other, identity)
                self.applied("correct", private, conn=self.owner, language_tag={"span": 0, "tag": "de"})
                self.assertEqual(set(self.staged("E1")), {part.identity})
                read, opened = lexical.payload, []
                with patch.object(lexical, "payload", side_effect=lambda store, tenant, ref, *args: (
                        opened.append(ref), read(store, tenant, ref, *args))[1]):
                    self.build_tier(REBUILD, "E1", 1)
                refs = dict(self.sql("SELECT payload_ref, revision_id FROM canonical.event"))
                self.assertIn(later, {refs.get(ref) for ref in opened})
                self.assertNotIn(gone, {refs.get(ref) for ref in opened})
                self.finish("E1")
                if rotation:
                    self.finish("E2")
                self.assertEqual(self.state(part), "published")
                self.finish("E1", APPEND)
                self.assertTrue({private, later, gone} <= self.published(self.b, "E1"))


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
