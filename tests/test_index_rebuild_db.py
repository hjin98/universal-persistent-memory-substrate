"""A rebuild owns the coverage proof for the parts it will publish."""
from dataclasses import replace
from unittest.mock import patch

from upms import chunks, embedding, index, lexical, reads, search, similarity, worker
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
            self.assertEqual(self.sql("SELECT state FROM canonical.segment WHERE segment_id=%s",
                                      (prefix.identity,)), [("published" if lasting else "retired",)])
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
