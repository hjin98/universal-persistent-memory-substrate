"""16c-2 cases over the real scheduler, commit owner, and daemon entry point."""
from __future__ import annotations

from contextlib import nullcontext
import hashlib
import os
from pathlib import Path
import selectors
import shutil
import signal
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import psycopg

from upms import _hostcheck_tool, cli, config, daemon, delivery, embedding, index, lexical, purge, resources, similarity, worker
from upms.errors import UpmsError
from upms.ids import new_id
from upms.index_jobs import APPEND, MERGE, REBUILD, table, worker_lock

from .test_daemon import PG_BIN, UNIX, use_synchronous_disk_sample
from .test_increment11a_db import SearchCase
from .test_deletion import DeletionFixture
from .test_index import LocalIndexer
from .test_restore_assembly import ProcessFixture


class BatchFixture(DeletionFixture):
    def catalog(self, tier="E1", state="published"):
        with psycopg.connect(self.core_dsn) as conn:
            return index.segments(conn, self.tenant, self.scope, tier, state)

    def run_due(self, mode, tier="E1", lane="ordinary"):
        return self.builder().run_scheduled(self.scope, mode, tier=tier, lane=lane)


class Ranges(BatchFixture):
    def test_F01_split_commit_has_no_delta_after_bounded_append(self):
        self.jobs.batch_spans = 2
        parts = [("ordinary ", "en", "Latn")] * 6 + [("needle", "en", "Latn")]
        self.put("".join(part[0] for part in parts), parts)
        for _ in range(4):
            try:
                self.run_due(APPEND)
            except UpmsError as error:
                self.fail(f"bounded append ended before covering the capture: {error.code}")
        snap = self.snap()
        self.assertEqual(sorted(len(rows) for rows in index.coverage(snap.spans, snap.segments)[0].values()),
                         [1, 2, 2, 2])
        with patch.object(self.jobs, "read", wraps=self.jobs.read) as reads:
            result = self.evaluate(snap.compile(lexical.Term("needle"), "en"), snap)
        self.assertEqual((result.delta.spans, reads.call_count, len(result.matches)), (0, 1, 1))


class WriterExclusion(BatchFixture):
    def test_F03_writer_excludes_purge_after_daemon_lease_loss(self):
        self.put("Writer exclusion fixture.")
        worker = self.builder()
        insert = worker._insert_body
        observed = []

        def interrupted(conn, seg, parts):
            worker.client.connection.index_lock.close()
            with psycopg.connect(self.core_dsn, autocommit=True) as other:
                observed.append(other.execute("SELECT pg_try_advisory_lock(%s)",
                                              (worker_lock(self.tenant, self.scope, "E1"),)).fetchone()[0])
            insert(conn, seg, parts)

        with patch.object(worker, "_insert_body", interrupted), self.assertRaises(UpmsError) as refused:
            worker.run_scheduled(self.scope, APPEND, lane="sweep")
        self.assertEqual(observed, [False])
        self.assertEqual(refused.exception.fields.get("reason"), "index_lease")
        self.assertFalse(self.catalog())


class Sweep(BatchFixture):
    def test_F04_and_F09_real_sweep_favors_uncovered_and_counts_window(self):
        old = self.put("Older covered span.")
        self.build()
        self.build(tier="E2")
        fresh = self.put("Oldest uncovered span.")
        self.jobs.queue(self.scope, new_id())
        now = [0.0]
        processing = resources.Processing(clock=lambda: now[0])
        with patch.object(self.d, "processing", processing):
            with processing.capture():
                ordinary = LocalIndexer(self)
                with self.assertRaises(UpmsError) as refused:
                    ordinary.call("index_begin", scope=self.scope, mode=REBUILD, lane="ordinary")
                self.assertEqual(refused.exception.fields.get("reason"), "capture_priority")
                now[0] = 360
                sweep = self.builder()
                stage = sweep._stage

                def observe(conn, seg):
                    self.assertEqual(set(seg.span_ranges), {fresh})
                    self.assertNotIn(old, seg.span_ranges)
                    now[0] = 600
                    window = processing.window()
                    self.assertEqual(window["sweep"], 240)
                    self.assertEqual(window["deferred"], 600)
                    self.assertEqual(window["sweep_share"], 0.2)
                    now[0] = 620
                    return stage(conn, seg)

                with (patch.object(sweep, "_stage", observe),
                      patch.object(worker, "IndexClient", return_value=nullcontext(sweep.client)),
                      patch.object(worker, "Worker", return_value=sweep)):
                    self.assertTrue(worker._serve_lane(self.inst.cfg, "sweep"))
            self.assertEqual(processing.window(end=600)["sweep"], 240)
            processing.assignment("ordinary", None)
            processing.assignment("sweep", self.scope)
            self.put("Waiting behind the writer.")
            with psycopg.connect(self.core_dsn, autocommit=True) as locked:
                locked.execute("SELECT pg_advisory_lock(%s)", (worker_lock(self.tenant, self.scope, "E1"),))
                self.assertIsNone(self.run_due(APPEND, lane="sweep"))
                now[0] = 630
                self.assertEqual(processing.window()["lock_wait"], 10)
                self.assertEqual(processing.status()["sweep_worker_seconds"], 260)
            receipt = self.drop([old])
            self.inst.purge.tick()
            with psycopg.connect(self.core_dsn, autocommit=True) as conn:
                held = purge.held_scopes(conn, self.tenant)
            self.assertIn(self.scope, held)
            processing.purge_scopes(held)
            now[0] = 660
            self.assertEqual(processing.window()["purge_refused"], 30)
            self.assertAlmostEqual(processing.window()["sweep_share"], 260 / 1170)
            self.assertEqual(processing.window()["lanes"]["sweep"]["lock_wait"], 10)
            self.finish_purge(receipt["deletion_id"])
            with psycopg.connect(self.core_dsn, autocommit=True) as conn:
                processing.purge_scopes(purge.held_scopes(conn, self.tenant))
            with patch("upms.daemon._log") as log:
                self.d._processing_windows(partial=True)
            self.assertTrue(log.call_args.kwargs["partial"])
            self.assertEqual(log.call_args.kwargs["sweep"], 20)


class Restart(BatchFixture):
    def test_X27_rebuild_resumes_each_exact_tier_after_worker_loss_and_restart(self):
        for _ in range(5):
            self.put("Restart fixture.")
        tiers = ("E1", "E2")
        prior = {tier: self.build(tier=tier) for tier in tiers}
        first, requests = {}, {}
        self.jobs.batch_spans = 2
        for tier in tiers:
            requests[tier] = new_id()
            self.jobs.queue(self.scope, requests[tier], tier)
            initial = self.builder()
            call = initial.client.call

            def confirmed(operation, **args):
                reply = call(operation, **args)
                if operation == "index_publish":
                    self.assertEqual(reply["state"], "staged")
                return reply

            with patch.object(initial.client, "call", confirmed):
                first[tier] = initial.run_scheduled(self.scope, REBUILD, tier=tier, lane="ordinary")
            peer = self.builder()

            def interrupted(_):
                peer.client.connection.closed()
                raise ConnectionError

            with self.assertRaises(ConnectionError):
                peer.build(self.scope, REBUILD, tier=tier, lane="ordinary", scheduled=True,
                           before_publish=interrupted)
            self.assertEqual([p.identity for p in self.catalog(tier)], [prior[tier].identity])
        old = self.inst
        old.close()
        restarted = daemon.Instance(self.cfg, core_conninfo=self.core_dsn)
        try:
            restarted.start()
            use_synchronous_disk_sample(restarted)
            restarted.index_jobs.batch_spans = 2
            with patch.object(self, "inst", restarted), patch.object(self, "d", daemon.Daemon(restarted)):
                self.d.recheck_configuration()
                for tier in tiers:
                    second = self.run_due(REBUILD, tier=tier)
                    self.assertGreater(second.first, first[tier].last)
                    self.assertEqual([s.identity for s in self.catalog(tier)], [prior[tier].identity])
                    third = self.run_due(REBUILD, tier=tier)
                    self.assertGreater(third.first, second.last)
                    self.assertEqual({p.identity for p in self.catalog(tier)},
                                     {first[tier].identity, second.identity, third.identity})
                    self.assertEqual(self.jobs.request_status(self.scope, requests[tier], tier), "published")
                    self.assertEqual(self.sql(f"SELECT count(*) FROM {table(tier, 'body')}"), [(3,)])
        finally:
            restarted.close()
            old.committer.acquire()

class Rebuild(BatchFixture):
    def test_F05_purge_discards_only_affected_building_piece_and_append_runs(self):
        refs = [self.put("Rebuild fixture.") for _ in range(7)]
        prior = self.build()
        self.jobs.batch_spans = 2
        request = new_id()
        self.jobs.queue(self.scope, request)
        first = self.run_due(REBUILD)
        second = self.run_due(REBUILD)
        self.assertEqual([s.identity for s in self.catalog()], [prior.identity])
        addition = self.put("Arrival during replacement.")
        appended = self.run_due(APPEND, lane="sweep")
        self.assertIn(addition, appended.span_ranges)
        receipt = self.drop([refs[0]])
        self.finish_purge(receipt["deletion_id"])
        self.assertEqual({s.identity for s in self.catalog(state="building")}, {second.identity})
        self.assertFalse(self.sql("SELECT 1 FROM serving.e1_body WHERE segment_id = %s", (first.identity,)))
        for _ in range(4):
            if self.jobs.request_status(self.scope, request) == "published":
                break
            self.run_due(REBUILD)
        self.assertEqual(self.jobs.request_status(self.scope, request), "published")
        self.assertIn(appended.identity, {s.identity for s in self.catalog()})


class Obsolete(BatchFixture):
    def test_F12_obsolete_building_version_does_not_keep_bodies(self):
        for _ in range(3):
            self.put("Obsolete version fixture.")
        self.build()
        self.jobs.batch_spans = 1
        self.jobs.queue(self.scope, new_id())
        first = self.run_due(REBUILD)
        self.sql("UPDATE canonical.segment SET analyzer_version = %s WHERE segment_id = %s",
                 ("obsolete-fixture", first.identity))
        replacement = self.run_due(REBUILD)
        self.assertEqual([s.identity for s in self.catalog(state="building")], [replacement.identity])
        self.assertFalse(self.sql("SELECT 1 FROM serving.e1_body WHERE segment_id = %s", (first.identity,)))


class Poison(BatchFixture):
    def test_F06_poison_span_does_not_block_the_sweep(self):
        self.build()
        bad = self.put("Poison fixture.")
        good = self.put("Survivor fixture.")
        self.jobs.batch_spans = 1
        ref, = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id = %s", (bad,))[0]
        original = lexical.payload

        def read(store, tenant, payload_ref, lease, clock):
            if payload_ref == ref:
                raise UpmsError("payload_unavailable", reason="payload_integrity")
            return original(store, tenant, payload_ref, lease, clock)

        with patch.object(lexical, "payload", read):
            for _ in range(4):
                self.run_due(APPEND, lane="sweep")
        self.assertEqual(self.sql("SELECT attempts FROM serving.index_retry WHERE revision_id = %s AND tier = 'E1'",
                                  (bad,)), [(3,)])
        covered, delta = index.coverage(self.snap().spans, self.catalog())
        self.assertIn((good, 0), {span.ref for rows in covered.values() for span in rows})
        self.assertEqual([span.ref for span in delta], [(bad, 0)])


class StaleSchedule(BatchFixture):
    def test_F07_stale_rebuild_and_append_entries_preserve_the_catalog(self):
        self.put("Founding span.")
        self.build()
        request = new_id()
        self.jobs.queue(self.scope, request)
        rebuild, = self.jobs.schedule()
        self.run_due(REBUILD)
        with self.assertRaisesRegex(UpmsError, "processing_deferred") as refused:
            self.builder().run_scheduled(**rebuild, lane="ordinary")
        self.assertEqual(refused.exception.fields.get("reason"), "index_not_due")
        self.put("Arrival.")
        append, = self.jobs.schedule()
        self.run_due(APPEND)
        catalog = [seg.identity for seg in self.catalog()]
        with self.assertRaisesRegex(UpmsError, "processing_deferred") as refused:
            self.builder().run_scheduled(**append, lane="ordinary")
        self.assertEqual(refused.exception.fields.get("reason"), "index_not_due")
        self.assertEqual([seg.identity for seg in self.catalog()], catalog)


class Reserve(BatchFixture):
    def test_F08_disk_refusal_discards_building_bodies(self):
        for _ in range(4):
            self.put("Disk fixture.")
        incumbent = self.build()
        self.jobs.batch_spans = 1
        self.jobs.queue(self.scope, new_id())
        staged = self.run_due(REBUILD)
        self.assertEqual([s.identity for s in self.catalog(state="building")], [staged.identity])
        disk = self.inst.committer.disk
        with patch.object(disk, "_status", return_value={"state": "disk_reserve", "headroom_bytes": 0}):
            with self.assertRaisesRegex(UpmsError, "disk_reserve"):
                self.run_due(REBUILD)
        self.assertFalse(self.catalog(state="building"))
        self.assertEqual([seg.identity for seg in self.catalog()], [incumbent.identity])
        self.assertEqual(self.sql("SELECT segment_id FROM serving.e1_body"), [(incumbent.identity,)])


class Scale(SearchCase):
    def test_F01_F02_two_thousand_spans_have_bounded_query_and_arrival_reads(self):
        import numpy as np

        parts = [("ordinary ", "en", "Latn")] * 1999 + [("needle", "en", "Latn")]
        self.put("".join(part[0] for part in parts), parts)
        model = self.model_binding.get()
        vector = np.zeros(embedding.DIMENSIONS, dtype=np.float32)
        vector[0] = 1
        with patch.object(model, "passage", return_value=vector) as infer:
            for _ in range(8):
                self.builder().run_scheduled(self.scope, APPEND, tier="A", lane="sweep")
                self.builder().run_scheduled(self.scope, APPEND, lane="sweep")
            self.assertEqual(infer.call_count, 2000)
            self.assertEqual(self.jobs.schedule(tier="A"), [])
            arrival = self.capture_text("One fresh arrival.")
            infer.reset_mock()
            with patch.object(lexical, "payload", wraps=lexical.payload) as payload:
                self.builder().run_scheduled(self.scope, APPEND, tier="A", lane="sweep")
                self.assertEqual(payload.call_count, 1)
            self.assertEqual(infer.call_count, 1)
            self.assertEqual(self.jobs.schedule(tier="A", span_trigger=1, age_trigger=1), [])
        snap = self.snap()
        with patch.object(self.jobs, "read", wraps=self.jobs.read) as read:
            result = self.evaluate(snap.compile(lexical.Term("needle"), "en"), snap)
            self.assertEqual((result.delta.spans, read.call_count), (1, 2))
        with (patch.object(similarity, "eligible_spans", wraps=similarity.eligible_spans) as population,
              patch.object(model, "query", wraps=model.query) as query,
              patch.object(model, "passage", return_value=vector) as inference):
            _, result, _ = self.search(query_text="needle")
            self.assertIsNotNone(result)
            self.assertEqual(query.call_count, 1)
            self.assertEqual(inference.call_count, 0)
            self.assertEqual(population.call_count, 1)
            self.finish_purge(self.drop([arrival], self.owner)["deletion_id"])
            self.assertEqual(self.jobs.schedule(tier="A", span_trigger=1, age_trigger=1), [])
            inference.assert_not_called()


class ShadowRebuild(SearchCase):
    def test_F12_shadow_A_build_does_not_enqueue_rebuild_of_served_version(self):
        for _ in range(3):
            self.capture_text("Version transition fixture.")
        incumbent = self.build(tier="A")
        self.jobs.batch_spans = 1
        first = self.build(tier="A", embedding_version=2)
        with psycopg.connect(self.core_dsn, autocommit=True) as conn:
            building = index.segments(conn, self.tenant, self.scope, "A", "building")
        self.assertEqual([seg.identity for seg in building], [first.identity])
        self.assertEqual(self.jobs.schedule(tier="A"), [])
        self.assertEqual([seg.identity for seg in self.descriptors()], [incumbent.identity])


class MultiSegment(SearchCase):
    def test_X27_A_mixed_set_brute_force_atomic_rebuild_and_purge(self):
        import numpy as np

        version = embedding.SERVED
        refs = [self.capture_text(f"Recovery procedure step {i}.") for i in range(4)]
        self.build()
        self.build(tier="E2")
        original = self.build(tier="A")
        _, single_answer, _ = self.search(query_text="how do I recover?")
        oracle = self.rows(version, physical=True)
        self.assertEqual(len(oracle), 4)
        query = self.model_binding.get().query("how do I recover?", version)

        def projected(rows):
            return [(loc.revision, loc.chunk, score) for score, loc in similarity.best(query, rows, 3)]

        expected = [(loc.revision, loc.chunk, float(np.dot(query, vector))) for loc, vector in oracle]
        expected.sort(key=lambda hit: (-hit[2], hit[0], hit[1]))
        self.assertEqual(projected(oracle), expected[:3])
        rid = new_id()
        self.jobs.queue(self.scope, rid, "A")
        with patch.object(self.jobs, "body_cap", 2400), patch.object(self.jobs, "batch_spans", 3):
            try:
                first = self.builder().run_scheduled(self.scope, REBUILD, tier="A", lane="ordinary")
                for _ in range(2):
                    self.builder().run_scheduled(self.scope, REBUILD, tier="A", lane="ordinary")
            except UpmsError as refused:
                self.fail(f"schedulable A batches cannot be refused: {refused.code}")
            self.assertEqual([seg.identity for seg in self.descriptors()], [original.identity])
            self.assertEqual(projected(self.rows(version)), expected[:3])
            self.assertEqual(self.jobs.request_status(self.scope, rid, "A"), "pending")
            self.assertEqual(self.sql("SELECT count(*) FROM serving.a_body"), [(4,)])
            self.inst.failpoints = delivery.Failpoints({"segment.mid_publish": "fail"})
            with self.assertRaises(delivery._Injected):
                self.builder().run_scheduled(self.scope, REBUILD, tier="A", lane="ordinary")
            self.assertEqual([seg.identity for seg in self.descriptors()], [original.identity])
            self.inst.failpoints = delivery.Failpoints()
            last = self.builder().run_scheduled(self.scope, REBUILD, tier="A", lane="ordinary")
            self.assertGreater(last.first, first.last)
            self.assertEqual(self.jobs.request_status(self.scope, rid, "A"), "published")
            self.assertEqual(len(self.descriptors()), 4)
            self.assertEqual(self.sql("SELECT count(*) FROM serving.a_body WHERE octet_length(postings) > 2400"), [(0,)])
            self.assertEqual(projected(self.rows(version)), expected[:3])
            _, mixed_answer, _ = self.search(query_text="how do I recover?")
            self.assertEqual(mixed_answer["groups"], single_answer["groups"])
            self.assertEqual(set(mixed_answer["groups"]["similarity_only"]),
                             {f"{revision}:{chunk}" for revision, chunk, _ in expected})

            tail = self.capture_text("A new recovery fixture.")
            appended = self.builder().run_scheduled(self.scope, APPEND, tier="A", lane="ordinary")
            self.assertGreater(appended.first, last.last)
            live = self.rows(version, physical=True)
            self.assertEqual({loc.revision for loc, _ in live}, set(refs + [tail]))
            scores = [(loc.revision, loc.chunk, float(np.dot(query, vector))) for loc, vector in live]
            scores.sort(key=lambda row: (-row[2], row[0], row[1]))
            self.assertEqual(projected(self.rows(version)), scores[:3])

            self.jobs.queue(self.scope, new_id(), "A")
            self.builder().run_scheduled(self.scope, REBUILD, tier="A", lane="ordinary")
            for _ in range(2):
                self.builder().run_scheduled(self.scope, REBUILD, tier="A", lane="ordinary")
            self.assertEqual(self.sql("SELECT count(*) FROM canonical.segment WHERE tier = 'A'"
                                      " AND state = 'building'"), [(3,)])
            removing = self.drop([refs[0]])
            self.inst.purge.tick()
            self.assertEqual(self.state_of(removing["deletion_id"]), "purging")
            with self.assertRaises(UpmsError) as refused:
                self.builder().run_scheduled(self.scope, APPEND, tier="A", lane="sweep")
            self.assertEqual(refused.exception.fields.get("reason"), "purge_priority")
            self.assertNotIn(refs[0], {loc.revision for loc, _ in self.rows(version)})
            self.finish_purge(removing["deletion_id"])
            self.assertEqual(self.sql("SELECT count(*) FROM canonical.segment WHERE tier = 'A' AND state = 'building'"), [(2,)])
            self.assertEqual({loc.revision for loc, _ in self.rows(version, physical=True)}, set(refs[1:] + [tail]))

            def oversized(output):
                self.sql("UPDATE serving.a_body SET postings = postings || %s WHERE segment_id = %s",
                         (bytes(2400), output.identity))

            retained = [s.identity for s in self.descriptors()]
            with self.assertRaisesRegex(UpmsError, "processing_deferred"):
                self.builder().build(self.scope, REBUILD, tier="A", lane="ordinary", scheduled=True,
                                     before_publish=oversized)
            self.assertEqual([s.identity for s in self.descriptors()], retained)

            with patch.object(self.inst.committer, "contained", {self.scope}):
                with self.assertRaisesRegex(UpmsError, "restore_unresolved"):
                    self.builder().run_scheduled(self.scope, REBUILD, tier="A", lane="ordinary")


@unittest.skipUnless(UNIX and PG_BIN, "needs local Unix sockets")
class HostEntryPoint(ProcessFixture, unittest.TestCase):
    def safe_diagnostic(self, line):
        if line.startswith(b"hostcheck trace: "):
            reason = line.decode("ascii").strip()
            self.diagnostics.append(reason)
            return reason
        return ProcessFixture.safe_diagnostic(line)

    def test_HC1c_upmsd_startup_and_on_demand_are_confined_from_exec(self):
        compiler = shutil.which("cc")
        if not compiler:
            self.skipTest("HC-1(c) needs a local C compiler")
        root = tempfile.TemporaryDirectory(prefix="hc16c-")
        self.addCleanup(root.cleanup)
        work = Path(root.name)
        self.path = cli.init(data_dir=str(work / "d"), config_dir=str(work / "c"),
                             runtime_dir=str(work / "r"), pg_bin=PG_BIN, quota_bytes=1 << 30,
                             allocation_bytes=4 << 30)
        self.product_cfg = config.load(self.path)
        daemon.pg_start(self.product_cfg)
        self.addCleanup(daemon.pg_stop, self.product_cfg)
        source = Path(__file__).resolve().parents[1] / "tools/hostcheck/trace_upmsd.c"
        guard = work / "trace"
        subprocess.run([compiler, "-std=c11", "-O2", "-Wall", "-Wextra", "-Werror",
                        str(source), "-o", str(guard)], check=True)
        script = Path(_hostcheck_tool.__file__).absolute()
        self.diagnostics = []
        # Ptrace starts before execve of the interpreter that runs the daemon.
        command = [guard, script, Path(PG_BIN) / "pg_ctl", self.product_cfg.pg_data,
                   sys.executable, "-B", "-m", "upms.daemon", "--config", self.path]
        with subprocess.Popen(command,
                              env=self.child_env(), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              bufsize=0) as traced:
            self.proc = traced
            pid = None
            try:
                with selectors.DefaultSelector() as ready:
                    ready.register(traced.stdout, selectors.EVENT_READ)
                    self.assertTrue(ready.select(20), "no tracer readiness")
                    greeting = traced.stdout.readline().split()
                self.assertEqual(greeting[:1], [b"ready"], "ptrace launcher did not start")
                pid = int(greeting[1])
                checkpoints = (b"upmsd: serving", b"upmsd: host_check check=administrators ")
                first = self.await_line(traced, checkpoints)
                self.await_line(traced, tuple(mark for mark in checkpoints if mark not in first))
                with self.client() as client:
                    report = client.call("hostcheck")
            finally:
                if pid is not None:
                    try:
                        os.kill(pid, signal.SIGINT)
                    except ProcessLookupError:
                        pass
                try:
                    stdout, stderr = traced.communicate(timeout=25)
                except subprocess.TimeoutExpired:
                    traced.send_signal(signal.SIGUSR1)
                    try:
                        _, stderr = traced.communicate(timeout=1)
                    except subprocess.TimeoutExpired:
                        traced.kill()
                        _, stderr = traced.communicate()
                    for line in stderr.splitlines():
                        self.safe_diagnostic(line)
                    self.fail(f"tracer did not settle after daemon shutdown: {self.diagnostics}")
            counters = stdout.split()
            denials = self.diagnostics + [line.decode() for line in stderr.splitlines()
                                           if line.startswith(b"hostcheck trace: denied")]
            self.assertEqual(traced.returncode, 0, denials)
            self.assertEqual(counters[:4], [b"summary", b"1", b"2", b"0"])
            self.assertTrue(all(int(count) for count in counters[4:]))
            partial = [line for line in stderr.splitlines() if line.startswith(b"upmsd: processing_window ")]
            self.assertTrue(any(b"partial=True" in line for line in partial))
            self.assertEqual(report["run"]["checker_sha256"], hashlib.sha256(script.read_bytes()).hexdigest())
            self.assertTrue(set(_hostcheck_tool.CHECKS) <= {f["check"] for f in report["findings"]})
            incomplete = [f["check"] for f in report["findings"]
                          if "did not finish" in f["summary"] or "check failed" in f["summary"]]
            self.assertEqual(incomplete, [])
            print("HC-1(c) tracer", stdout.decode().strip(), flush=True)
