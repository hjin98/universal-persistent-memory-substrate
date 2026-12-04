"""16c-2 cases over the real scheduler, commit owner, and daemon entry point."""
from __future__ import annotations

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

from upms import _hostcheck_tool, cli, config, daemon, delivery, embedding, index, lexical, resources, similarity
from upms.errors import UpmsError
from upms.ids import new_id
from upms.index_jobs import APPEND, MERGE, REBUILD, table, worker_lock

from .test_daemon import PG_BIN, UNIX, use_synchronous_disk_sample
from .test_increment11a_db import SearchCase
from .test_index import LocalIndexer, ServingCase
from .test_restore_assembly import ProcessFixture


class Batches(ServingCase):
    def published(self, tier):
        with psycopg.connect(self.core_dsn) as conn:
            return index.published(conn, self.tenant, self.scope, tier)

    def progress(self, tier):
        row, = self.sql("SELECT progress FROM serving.index_batch WHERE tier = %s", (tier,))
        return row[0]

    def test_X27_bounded_replacement_resumes_both_exact_tiers_after_abort_and_restart(self):
        prior = {tier: self.build(tier=tier) for tier in ("E1", "E2")}
        units = [self.put(f"Batch fixture {i}.") for i in range(5)]
        for tier in prior:
            with self.subTest(tier=tier), patch.object(self.jobs, "batch_spans", 2):
                request = new_id()
                self.jobs.queue(self.scope, request, tier)
                worker = self.builder()
                publication = []
                call = worker.client.call

                def record_reply(operation, **args):
                    reply = call(operation, **args)
                    if operation == "index_publish":
                        publication.append(reply["state"])
                    return reply

                with patch.object(worker.client, "call", record_reply):
                    first = worker.run_scheduled(self.scope, REBUILD, tier=tier, lane="sweep")
                self.assertEqual(publication, ["staged"])
                self.assertEqual([s.identity for s in self.published(tier)], [prior[tier].identity])
                self.assertEqual(self.progress(tier)["next"], first.last + 1)
                self.assertEqual(self.jobs.request_status(self.scope, request, tier), "pending")
                self.assertEqual(self.sql("SELECT count(*) FROM canonical.span WHERE commit_position BETWEEN %s AND %s",
                                          (first.first, first.last)), [(2,)])
                abandoned = self.builder()
                def interrupt(_):
                    abandoned.client.connection.closed()  # disappearance at the socket boundary
                    raise ConnectionError
                with self.assertRaises(ConnectionError):
                    abandoned.build(self.scope, REBUILD, tier=tier, lane="ordinary",
                                    scheduled=True, before_publish=interrupt)
                self.assertEqual(self.progress(tier)["next"], first.last + 1)
                self.assertEqual([s.identity for s in self.published(tier)], [prior[tier].identity])
                old = self.inst
                old.close()
                restarted = daemon.Instance(self.cfg, core_conninfo=self.core_dsn)
                try:
                    restarted.start()
                    use_synchronous_disk_sample(restarted)
                    restarted.index_jobs.batch_spans = 2
                    with patch.object(self, "inst", restarted), patch.object(self, "d", daemon.Daemon(restarted)):
                        self.d.recheck_configuration()
                        work, = restarted.index_jobs.schedule(tier=tier)
                        self.assertEqual(work["mode"], REBUILD)
                        second = self.builder().run_scheduled(**work, lane="ordinary")
                        self.assertEqual(second.first, first.last + 1)
                        self.assertEqual([s.identity for s in self.published(tier)], [prior[tier].identity])
                        third = self.builder().run_scheduled(**work, lane="sweep")
                finally:
                    restarted.close()
                    old.committer.acquire()
                self.assertEqual(third.first, second.last + 1)
                self.assertEqual({s.identity for s in self.published(tier)}, {first.identity, second.identity, third.identity})
                self.assertEqual(self.jobs.request_status(self.scope, request, tier), "published")
                self.assertEqual(self.sql(f"SELECT count(*) FROM {table(tier, 'body')}"), [(3,)])
        snap = self.snap()
        result = self.evaluate(snap.compile(lexical.Term("fixture"), "en"), snap)
        self.assertEqual({ref for ref, _ in result.matches}, set(units))
        tail = [self.put(f"Append fixture {i}.") for i in range(3)]
        for tier in prior:
            with patch.object(self.jobs, "batch_spans", 2):
                added = self.builder().run_scheduled(self.scope, APPEND, tier=tier, lane="ordinary")
                second = self.builder().run_scheduled(self.scope, APPEND, tier=tier, lane="sweep")
            self.assertEqual(second.first, added.last + 1)
            self.assertEqual(self.sql("SELECT count(*) FROM canonical.span WHERE revision_id = ANY(%s)"
                                      " AND commit_position BETWEEN %s AND %s",
                                      (tail, added.first, added.last)), [(2,)])

    def test_X6_bound_window_lock_wait_and_purge_priority(self):
        self.put("An aged pending span.")
        self.jobs.batch_spans = 1
        now = [0.0]
        progress = resources.Processing(clock=lambda: now[0])
        idx = LocalIndexer(self)
        binding = {"scope": self.scope, "mode": REBUILD, "lane": "sweep", "scheduled": True}
        with patch.object(self.d, "processing", progress):
            # Account the 20% boundary with both lanes active and capture
            # continuing past an already admitted ordinary job.
            progress.enter("ordinary")
            with progress.capture():
                with self.assertRaises(UpmsError) as refused:
                    idx.call("index_begin", **{**binding, "lane": "ordinary"})
                self.assertEqual(refused.exception.fields.get("reason"), "capture_priority")
                now[0] = 360.0
                idx.call("index_begin", **binding)
                now[0] = 600.0
                window = progress.window()
                self.assertEqual((window["sweep"], window["ordinary"], window["idle"]), (240.0, 600.0, 360.0))
                self.assertEqual(window["sweep"] / (2 * (window["end"] - window["start"])), 0.2)
                now[0] = 620.0
                idx.call("index_abort")
            progress.leave("ordinary", 620.0)
            self.assertEqual(progress.window(end=600.0), window)
            self.assertEqual(progress.window()["ordinary"], 600.0)

            with psycopg.connect(self.core_dsn, autocommit=True) as lock:
                lock.execute("SELECT pg_advisory_lock(%s)", (worker_lock(self.tenant, self.scope, "E1"),))
                with self.assertRaises(UpmsError) as refused:
                    idx.call("index_begin", **binding)
                self.assertEqual(refused.exception.fields.get("reason"), "worker_lock")
                now[0] = 620.25
                self.assertEqual(progress.window()["lock_wait"], 0.25)
            idx.call("index_begin", **binding)
            self.inst.committer.internal(lambda txn: txn.advance_epoch(self.scope, barrier=True))
            with self.assertRaises(UpmsError) as refused:
                idx.call("index_key")
            self.assertEqual(refused.exception.fields.get("reason"), "e1_barrier")
            idx.call("index_abort")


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
                first = self.builder().run_scheduled(self.scope, REBUILD, tier="A", lane="sweep")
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
            last = self.builder().run_scheduled(self.scope, REBUILD, tier="A", lane="sweep")
            self.assertEqual(last.first, first.last + 1)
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

            staged = self.builder().run_scheduled(self.scope, MERGE, tier="A", lane="sweep")
            self.assertEqual(self.sql("SELECT count(*) FROM serving.index_batch WHERE tier = 'A'"
                                      " AND NOT progress ? 'finished'"), [(1,)])
            removing = self.drop([refs[0]], self.owner)
            self.inst.purge.tick()
            self.assertEqual(self.state_of(removing["deletion_id"]), "purging")
            with self.assertRaises(UpmsError) as refused:
                self.builder().run_scheduled(self.scope, MERGE, tier="A", lane="sweep")
            self.assertEqual(refused.exception.fields.get("reason"), "purge_priority")
            self.assertEqual(self.d.processing.active["sweep"][0], "purge_refused")
            self.assertNotIn(refs[0], {loc.revision for loc, _ in self.rows(version)})
            self.finish_purge(removing["deletion_id"])
            self.assertEqual(self.sql("SELECT count(*) FROM serving.index_batch WHERE tier = 'A'"), [(0,)])
            self.assertEqual(self.sql("SELECT count(*) FROM serving.a_body WHERE segment_id = %s",
                                      (staged.identity,)), [(0,)])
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
                    self.builder().run_scheduled(self.scope, REBUILD, tier="A", lane="sweep")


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
        with subprocess.Popen([guard, script, sys.executable, "-B", "-m", "upms.daemon", "--config", self.path],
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
                self.await_line(traced, (b"upmsd: serving",))
                self.await_line(traced, (b"upmsd: host_check check=administrators ",))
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
            self.assertEqual(report["run"]["checker_sha256"], hashlib.sha256(script.read_bytes()).hexdigest())
            self.assertTrue(set(_hostcheck_tool.CHECKS) <= {f["check"] for f in report["findings"]})
            incomplete = [f["check"] for f in report["findings"]
                          if "did not finish" in f["summary"] or "check failed" in f["summary"]]
            self.assertEqual(incomplete, [])
            print("HC-1(c) tracer", stdout.decode().strip(), flush=True)
