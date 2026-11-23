"""Increment 9 development checks for the lexical serving plane (evidence 1.53)."""
from __future__ import annotations

import hashlib
import hmac
import os
import random
import select
import subprocess
import sys
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from unittest.mock import patch

import psycopg

from upms import analyzer, authz, capture, index, index_reference, lang, lexical, reads, worker
from upms.errors import UpmsError
from upms.ids import new_id
from upms.index_jobs import APPEND, MERGE, REBUILD, IndexJobs
from upms.objectstore import ObjectStore
from upms.restore import Places

from .test_daemon import DaemonCase, UNIX
from .test_restore import RestoreCase

from upms.lexical import And, Not, Or, Phrase, Term, compile_plan


class Analyzer(unittest.TestCase):
    def test_ML1_normalization_and_English_original_offsets(self):
        text = "ＦＯＯ can’t Straße running e\u0301 ｶﾞ ﬃ"
        raw = text.encode()
        tokens = analyzer.analyze(text, "en-US")
        words = {(t.text, t.position): raw[t.start:t.end].decode() for t in tokens}
        for term, pos, original in (("foo", 0, "ＦＯＯ"), ("can’t", 1, "can’t"), ("strasse", 2, "Straße"),
                                    ("running", 3, "running"), ("run", 3, "running"), ("é", 4, "e\u0301"),
                                    ("ガ", 5, "ｶﾞ"), ("ffi", 6, "ﬃ")):
            self.assertEqual(words.get((term, pos)), original)

    def test_T60_Chinese_words_Han_bigrams_and_shared_Latin(self):
        t = "研究生命起源 Running"
        tokens = analyzer.analyze(t, "zh-Hans")
        self.assertEqual(tokens, analyzer.analyze(t, "zh", "Hans"))
        word = {(x.text, x.position) for x in tokens if x.stream == "word"}
        bigrams = [(x.text, x.position) for x in tokens if x.stream == "bigram" and x.start < 18]
        self.assertIn(("研究", 0), word)
        self.assertIn(("生命", 2), word)
        self.assertIn(("run", 6), word)
        self.assertEqual(bigrams, [("研究", 0), ("究生", 1), ("生命", 2), ("命起", 3), ("起源", 4)])
        self.assertEqual(analyzer.rule("zh-Hant", "Hans"), "fallback")

    def test_T60_fallback_and_und_query_union(self):
        text = "한국어 Latin слова λέξεις"
        tokens = analyzer.analyze(text, "ko")
        terms = {(x.text, x.stream) for x in tokens}
        self.assertTrue({("한국어", "trigram"), ("latin", "word"), ("слова", "word"), ("λέξεισ", "word")} <= terms)
        self.assertEqual(len(analyzer.query_analyses("running 北京大学 한국어", "und")), 3)

    def test_T145_independent_reference_fixed_offsets_and_boundaries(self):
        raw = "··ＦＯＯ running 北京大学".encode()
        lo, mid = len("··".encode()), len("··ＦＯＯ running ".encode())
        en = lexical.Span("fixture", 0, 1, "", lo, mid, "en", "Latn")
        zh = lexical.Span("fixture", 1, 1, "", mid, len(raw), "zh-Hans", "Hans")
        fixture = (en, zh)
        self.assertEqual(index_reference.match(compile_plan(Phrase("foo run"), "en"), fixture, lambda _: raw),
                         {en.ref: ((lo, mid - 1),)})
        self.assertEqual(index_reference.match(compile_plan(Term("京大"), "zh-Hans"), fixture, lambda _: raw),
                         {zh.ref: ((mid + 3, mid + 9),)})
        self.assertEqual(index_reference.match(compile_plan(Phrase("running 北京"), "und"), fixture, lambda _: raw),
                         {})
        gap = b"alpha middle bravo"
        one = lexical.Span("fixture", 0, 1, "", 0, len(gap), "en", "Latn")
        self.assertEqual(index_reference.match(compile_plan(Phrase("alpha bravo"), "en"), (one,), lambda _: gap),
                         {})

    def test_keyed_terms_bind_version_representation_and_scope(self):
        key = bytes(32)
        expected = hmac.digest(key, b"1\0original\0example", hashlib.sha256)[:16]
        self.assertEqual(analyzer.keyed_term(key, "example"), expected)
        self.assertNotEqual(analyzer.keyed_term(key, "example", version="2"), expected)
        self.assertNotEqual(analyzer.keyed_term(key, "example", representation="rendering"), expected)
        self.assertNotEqual(analyzer.keyed_term(b"\xff" * 32, "example"), expected)

    def test_S1_worker_disables_dumps_in_its_own_process(self):
        source = ("import ctypes, resource; from upms.worker import disable_dumps; disable_dumps(); "
                  "assert resource.getrlimit(resource.RLIMIT_CORE) == (0, 0); "
                  "assert ctypes.CDLL(None).prctl(3, 0, 0, 0, 0) == 0")
        result = subprocess.run([sys.executable, "-B", "-c", source], capture_output=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr.decode())

    def test_S1_dump_protection_failure_exits_before_loading_configuration(self):
        with patch.object(worker, "disable_dumps", side_effect=RuntimeError), patch.object(worker.config, "load") as load:
            with patch.object(sys, "stderr"):
                self.assertEqual(worker.main(["--config", "unused", "--once"]), 2)
            load.assert_not_called()


class LocalIndexer:
    """Drive the authenticated socket protocol handlers without requiring a Unix socket."""
    def __init__(self, case):
        from upms.daemon import Connection, Peer
        self.connection = Connection(case.d, Peer(os.getpid(), os.geteuid(), os.getegid()))
        self.connection.hello({"op": "indexer_hello", "credential": case.secret["indexer"].hex()})

    def call(self, operation, **args):
        response = self.connection.handle({"id": 1, "op": operation, "args": args})
        if "error" in response:
            raise UpmsError(response["error"], **{k: v for k, v in response.items() if k not in ("id", "error")})
        return response["result"]


class ServingCase(DaemonCase):
    @property
    def scope(self):
        return self.ids["scope"]

    @property
    def jobs(self):
        return self.inst.index_jobs

    def put(self, text, tags=None):
        if tags is None:
            tags = ((text, "en", "Latn"),)
        spans, start = [], 0
        for part, tag, script in tags:
            end = start + len(part.encode())
            spans.append((start, end, "A", lang.TaggedSpan(start, end, tag, script, 0.9 if tag != "und" else 0.6)))
            start = end
        # Controlled tag output, real canonical capture and encrypted payload publication.
        with patch.object(capture, "spans_for", return_value=spans):
            out = capture.capture_direct(self.inst.committer, self.inst.store, principal=self.ids["owner"],
                                         scope=self.scope, request_id=new_id(), text=text.encode(),
                                         input_modes=[capture.ClassRun(0, start, "A")])
        self.assertEqual(out.outcome, "committed")
        return out.result["revision_id"]

    def builder(self):
        return worker.Worker(self.tenant, self.worker_dsn, self.inst.store, LocalIndexer(self))

    def build(self, mode=REBUILD, **kwargs):
        return self.builder().build(self.scope, mode, **kwargs)

    def snap(self, pop=None):
        c = reads.read_snapshot(self.core_dsn)
        self.addCleanup(c.close)
        return index.Snapshot(c, self.tenant, self.scope, pop)

    def evaluate(self, plan, snapshot=None, **kwargs):
        snapshot = snapshot or self.snap()
        if not kwargs:
            return self.jobs.evaluate(snapshot, plan)
        return snapshot.evaluate(plan, index_key=kwargs.pop("index_key", self.jobs.index_key),
                                 read=kwargs.pop("read", self.jobs.read), clock=self.jobs.clock, **kwargs)

    def same_as_reference(self, snap, plan):
        expected = index_reference.match(plan, snap.spans, lambda s: self.jobs.read(snap.conn, s))
        self.assertEqual(self.evaluate(plan, snap).matches, expected)


class Storage(ServingCase):
    def test_ML1_keyed_storage_and_citation(self):
        text = "ＦＯＯ running e\u0301 uniqueword"
        rev = self.put(text)
        seg = self.build()
        self.assertIsNotNone(seg)
        snap = self.snap({(rev, 0)})
        row = snap.spans[0]
        self.assertEqual(self.jobs.read(snap.conn, row), text.encode())
        result = self.evaluate(compile_plan(Phrase("foo run"), "en"), snap)
        self.assertEqual(result.matches, {(rev, 0): ((0, len("ＦＯＯ running".encode())),)})
        stable = snap.segments[0]
        postings, summary, stats = index.body(snap.conn, self.tenant, stable)
        for part in (postings, summary, stats):
            self.assertNotIn(b"uniqueword", part)
        key = self.jobs.index_key(snap.conn, self.scope, seg.key_version).use(self.jobs.clock)
        keyed = analyzer.keyed_term(key, "uniqueword").hex()
        self.assertNotIn(keyed.encode(), postings)
        listing = index.decode(self.tenant, stable, index.POSTINGS, key, postings)
        lo = len("ＦＯＯ running e\u0301 ".encode())
        self.assertEqual(listing[keyed], [[rev, 0, [["word", [3], [1], [[lo, len(text.encode())]]]]]])
        self.assertIn(keyed, index.decode(self.tenant, stable, index.SUMMARY, key, summary))
        self.assertEqual(index.decode(self.tenant, stable, index.STATISTICS, key, stats)
                         ["document_frequencies"][keyed], 1)
        for supplied in (lexical.Lease(b"W" * 32, self.jobs.clock() + 10),
                         lexical.Lease(key, self.jobs.clock() - 1), None):
            def key_provider(*args):
                if supplied is None:
                    raise UpmsError("payload_unavailable", reason="key")
                return supplied
            with patch.object(self.jobs, "read", side_effect=AssertionError("plaintext fallback")):
                bad = self.evaluate(compile_plan(Term("uniqueword"), "en"), snap, index_key=key_provider)
            self.assertEqual((bad.unavailable, bad.matches, bad.absence), ("index_key", {}, False))
        self.assertEqual(self.sql("SELECT key_kind, key_version, octet_length(wrapped_key)"
                                  " FROM canonical.key_inventory WHERE subject_ref = %s", (self.scope,))[0][:2],
                         ("scope_index", 1))


class Multilingual(ServingCase):
    def test_T60_und_union_and_degraded_coverage(self):
        en = self.put("running")
        zh = self.put("北京大学", (("北京大学", "zh-Hans", "Hans"),))
        ko = self.put("한국어", (("한국어", "ko", "Hang"),))
        und = self.put("Ωµα", (("Ωµα", "und", "Grek"),))
        self.build()
        self.assertEqual(set(self.evaluate(compile_plan(Term("run"), "und")).matches), {(en, 0)})
        self.assertEqual(set(self.evaluate(compile_plan(Term("北京大学"), "und")).matches), {(zh, 0)})
        out = self.evaluate(compile_plan(Term("한국어"), "und"))
        self.assertEqual(set(out.matches), {(ko, 0)})
        self.assertEqual(out.degraded, {(ko, 0): "degraded: n-gram only", (und, 0): "degraded: n-gram only"})
        self.assertEqual(out.und_share, 0.25)
        self.assertEqual(out.confidence_range, (0.6, 0.9))
        self.assertIn((ko, 0), out.cross_language)


class Publication(ServingCase):
    def test_T144_snapshot_and_interrupted_publication(self):
        a = self.put("alpha")
        first = self.build()
        pinned = self.snap({(a, 0)})
        self.assertEqual(pinned.position, self.sql("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                                                   (self.tenant,))[0][0])
        b = self.put("charlie")
        plan = compile_plan(Or((Term("alpha"), Term("charlie"))), "en")
        seen = []

        class Crash(Exception):
            pass

        def crash(seg):
            seen.append(seg)
            during = self.snap({(a, 0), (b, 0)})
            self.assertEqual([s.identity for s in during.segments], [first.identity])
            self.assertEqual(set(self.evaluate(plan, during).matches), {(a, 0), (b, 0)})
            self.assertEqual(self.evaluate(plan, during).delta.spans, 1)
            raise Crash

        with self.assertRaises(Crash):
            self.build(APPEND, before_publish=crash)
        self.assertEqual(self.sql("SELECT state FROM canonical.segment WHERE segment_id = %s", (seen[0].identity,)), [])
        self.assertEqual(self.sql("SELECT outcome FROM canonical.processing WHERE revision_id = %s",
                                  (seen[0].identity,)), [("uncertain",)])
        self.assertEqual(self.sql("SELECT count(*) FROM serving.e1_body WHERE segment_id = %s",
                                  (seen[0].identity,)), [(1,)])
        appended = self.build(APPEND)
        live = self.snap({(a, 0), (b, 0)})
        self.assertEqual({s.identity for s in live.segments}, {first.identity, appended.identity})
        self.assertEqual(self.evaluate(plan, live).delta.spans, 1)   # lowest, including overlap
        self.assertEqual(self.sql("SELECT count(*) FROM serving.e1_body WHERE segment_id = %s",
                                  (seen[0].identity,)), [(0,)])
        self.build(MERGE)
        self.assertEqual(set(self.evaluate(plan, pinned).matches), {(a, 0)})
        self.assertEqual(self.evaluate(plan, pinned).delta.spans, 0)
        self.same_as_reference(live, plan)
        self.same_as_reference(self.snap(), plan)

    def test_T144_failed_publication_transaction_leaves_the_old_set(self):
        self.put("old")
        first = self.build()
        self.put("new")
        record = self.jobs._record

        def interrupted(txn, job, identity, outcome):
            record(txn, job, identity, outcome)
            if outcome == "completed":
                raise RuntimeError("test interruption")

        with patch.object(self.jobs, "_record", side_effect=interrupted), self.assertRaises(RuntimeError):
            self.build(REBUILD)
        self.assertEqual([s.identity for s in self.snap().segments], [first.identity])
        self.assertEqual(len(self.evaluate(compile_plan(Term("new"), "en")).matches), 1)

    def test_T144_cadence_schedules_a_refresh_for_an_aged_low_watermark(self):
        self.put("alpha")
        self.assertEqual(self.jobs.schedule(), [{"scope": self.scope, "mode": REBUILD}])
        self.build()
        self.put("bravo")
        self.assertEqual(self.jobs.schedule(), [{"scope": self.scope, "mode": APPEND}])
        self.build(APPEND)
        self.assertEqual(self.jobs.schedule(span_trigger=1), [{"scope": self.scope, "mode": MERGE}])
        self.sql("UPDATE canonical.span SET committed_at = committed_at - interval '60s'")
        self.assertEqual(self.jobs.schedule(), [{"scope": self.scope, "mode": MERGE}])
        self.build(MERGE)
        self.assertEqual(self.jobs.schedule(), [])


class Exactness(ServingCase):
    def test_T145_merge_uses_all_surviving_inputs(self):
        a = self.put("alpha")
        dead = self.put("obsolete")
        first = self.build()
        b = self.put("bravo")
        second = self.build(APPEND)
        def delete(txn):
            txn.insert("tombstone", {"logical_or_revision_id": dead, "unit_kind": "event",
                                     "deleted_at": txn.committed_at, "request_id": new_id()})
            txn.advance_epoch(self.scope, barrier=True)
        self.inst.committer.internal(delete)
        merged = self.build(MERGE)
        self.assertEqual([s.identity for s in self.snap().segments], [merged.identity])
        self.assertEqual(self.sql("SELECT state FROM canonical.segment WHERE segment_id = ANY(%s)",
                                  ([first.identity, second.identity],)), [("retired",), ("retired",)])
        for text, expected in (("alpha", {(a, 0)}), ("bravo", {(b, 0)}), ("obsolete", set())):
            plan = compile_plan(Term(text), "en")
            self.assertEqual(set(self.evaluate(plan).matches), expected)
            self.same_as_reference(self.snap(), plan)

    def test_T146_wrong_version_is_scanned_under_current_analyzer(self):
        rev = self.put("older segments are searchable")
        seg = self.build()
        self.sql("UPDATE canonical.segment SET analyzer_version = 'legacy' WHERE segment_id = %s", (seg.identity,))
        out = self.evaluate(compile_plan(Term("searchable"), "en"))
        self.assertEqual(set(out.matches), {(rev, 0)})
        self.assertEqual(out.segments[seg.identity].reason, "analyzer_version")

    def test_T147_negation_pruning_and_span_boundaries(self):
        rev = self.put("alpha bravo", (("alpha ", "en", "Latn"), ("bravo", "en", "Latn")))
        seg = self.build()
        for expr, expected, status in (
            (Not(Term("absent")), {(rev, 0), (rev, 1)}, "evaluated"),
            (And((Term("absent"), Not(Term("alpha")))), set(), "pruned"),
            (Or((Term("absent"), Not(Term("alpha")))), {(rev, 1)}, "evaluated"),
            (Phrase("alpha bravo"), set(), "evaluated"),
            (Not(Or((Term("absent"), Not(Term("bravo"))))), {(rev, 1)}, "evaluated"),
        ):
            with self.subTest(status=status):
                plan = compile_plan(expr, "en")
                snap = self.snap({(rev, 0), (rev, 1)})
                out = self.evaluate(plan, snap)
                self.assertEqual(set(out.matches), expected)
                self.assertEqual(out.segments[seg.identity].status, status)
                self.assertEqual(out.absence, not expected)
                self.same_as_reference(snap, plan)
        separated = self.put("alpha middle bravo")
        self.build(REBUILD)
        snap = self.snap({(separated, 0)})
        plan = compile_plan(Phrase("alpha bravo"), "en")
        self.assertTrue(self.evaluate(plan, snap).absence)
        self.same_as_reference(snap, plan)

    def test_T147_keyed_collisions_are_checked_on_canonical_text(self):
        rev = self.put("alpha")
        with patch.object(analyzer, "keyed_term", return_value=b"C" * 16):
            self.build()
            snap = self.snap({(rev, 0)})
            self.assertEqual(self.evaluate(compile_plan(Term("bravo"), "en"), snap).matches, {})
            self.assertEqual(set(self.evaluate(compile_plan(Not(Term("bravo")), "en"), snap).matches),
                             {(rev, 0)})


class Damaged(ServingCase):
    def test_SUMM1_missing_corrupt_unknown_summary_and_statistics(self):
        rev = self.put("rareword")
        seg = self.build()
        snap = self.snap()
        postings, summary, statistics = index.body(snap.conn, self.tenant, snap.segments[0])
        key = self.jobs.index_key(snap.conn, self.scope, seg.key_version).use(self.jobs.clock)
        with patch.object(index, "FORMAT", 99):
            unknown = index.encode(self.tenant, seg, index.SUMMARY, key, [])
        plan = compile_plan(Term("rareword"), "en")
        for new_summary, new_stats, summary_ref in (
            (None, statistics, index.digest(summary)),
            (b"corrupt", statistics, index.digest(summary)),
            (unknown, statistics, index.digest(unknown)),
            (summary, b"corrupt", index.digest(summary)),
        ):
            self.sql("UPDATE serving.e1_body SET summary = %s, statistics = %s WHERE segment_id = %s",
                     (new_summary, new_stats, seg.identity))
            self.sql("UPDATE canonical.segment SET summary_ref = %s WHERE segment_id = %s",
                     (summary_ref, seg.identity))
            out = self.evaluate(plan)
            self.assertEqual(set(out.matches), {(rev, 0)})
            self.assertEqual(out.segments[seg.identity].reason, "segment_integrity")
        self.sql("DELETE FROM serving.e1_body WHERE segment_id = %s", (seg.identity,))
        out = self.evaluate(plan)
        self.assertEqual(set(out.matches), {(rev, 0)})
        self.assertEqual(out.segments[seg.identity].reason, "body_missing")


class PruningIncident(ServingCase):
    def test_SUMM1_false_negative_in_overlap_stops_dictionary_pruning(self):
        self.put("ordinary context")
        self.build()
        rev = self.put("raremark")
        seg = self.build(APPEND)
        snap = self.snap()
        key = self.jobs.index_key(snap.conn, self.scope, seg.key_version).use(self.jobs.clock)
        invalid = index.encode(self.tenant, seg, index.SUMMARY, key, [])
        self.sql("UPDATE serving.e1_body SET summary = %s WHERE segment_id = %s", (invalid, seg.identity))
        self.sql("UPDATE canonical.segment SET summary_ref = %s WHERE segment_id = %s",
                 (index.digest(invalid), seg.identity))
        result = self.evaluate(compile_plan(Term("raremark"), "en"))
        self.assertEqual(set(result.matches), {(rev, 0)})
        self.assertTrue(result.pruning_incident)
        self.assertEqual(result.segments[seg.identity].reason, "false_negative_prune")
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.e1_pruning_incident"), [(1,)])
        next_run = self.evaluate(compile_plan(Term("missing"), "en"), snap)
        self.assertTrue(all(part.status == "evaluated" and part.reason == "pruning_disabled"
                            for part in next_run.segments.values()))
        self.assertFalse(next_run.absence)


class Restore(RestoreCase):
    def test_T156_archive_keeps_E0_open_and_E1_unavailable_until_rebuild(self):
        # The source fixture already holds a committed record and its sealed object.
        rev, = self.sql("SELECT revision_id FROM canonical.event ORDER BY commit_position LIMIT 1")[0]
        jobs = IndexJobs(self.committer, self.store)
        scope = self.ids["scope"]
        # Stage and publish the source segment through the worker role.
        class FixtureClient:
            def __init__(self, service):
                self.service = service
                self.job = None

            def call(self, op, **args):
                if op == "index_begin":
                    self.job = self.service.begin(**args)
                    return self.job.descriptor()
                if op == "index_key":
                    lease = self.service.lease(self.job, args.get("unit"))
                    return {"key": lease.key.hex(), "deadline": lease.deadline}
                if op == "index_publish":
                    self.service.publish(self.job)
                    return {}
                raise AssertionError(op)

        worker.Worker(self.tenant, self.worker_dsn, self.store, FixtureClient(jobs)).build(scope, REBUILD)
        restored = self.restore(self.archive_cls())
        c, _, _, _ = self.opened(restored)
        with closing(ObjectStore(Places(restored["data"]).objects)) as store:
            service = IndexJobs(c, store)
            with reads.read_snapshot(restored["core"]) as conn:
                snap = index.Snapshot(conn, self.tenant, scope)
                plan = snap.compile(Term("improbablelexicalterm"), "en")
                self.assertEqual(plan.language, "und")
                self.assertTrue(snap.segments)
                before = snap.evaluate(plan, index_key=service.index_key, read=service.read, clock=service.clock)
                self.assertEqual((before.unavailable, before.absence), ("e1_unbuilt", False))
                t = reads.target(conn, authz.Caller(self.owner), self.tenant, rev)
                self.assertTrue(reads._text(c, store, t))       # the E0 targeted read
            worker_conn = psycopg.conninfo.make_conninfo(restored["core"], user="upms_worker")
            worker.Worker(self.tenant, worker_conn, store, FixtureClient(service)).build(scope, REBUILD)
            with reads.read_snapshot(restored["core"]) as conn:
                snap = index.Snapshot(conn, self.tenant, scope)
                after = snap.evaluate(plan, index_key=service.index_key, read=service.read, clock=service.clock)
                self.assertIsNone(after.unavailable)
                self.assertTrue(after.absence)


class WorkerRole(ServingCase):
    def test_S1_worker_role_and_attempt_scoped_keys(self):
        rev = self.put("restricted read")
        idx = LocalIndexer(self)
        self.assertEqual(self.call(self.connection("cli"), "index_schedule")["error"], "forbidden")
        with self.assertRaises(UpmsError):
            idx.call("index_key", unit=rev)
        idx.call("index_begin", scope=self.scope, mode=REBUILD)
        outside = self.put("committed after the attempt")
        with self.assertRaises(UpmsError) as error:
            idx.call("index_key", unit=outside)
        self.assertEqual(error.exception.code, "forbidden")
        key = idx.call("index_key", unit=rev)
        self.assertLessEqual(key["deadline"] - time.monotonic(), 60)
        idx.call("index_abort")
        for bad in ("SELECT witness_principal FROM canonical.event",
                    "SELECT wrapped_key FROM canonical.key_inventory",
                    "INSERT INTO canonical.record (revision_id) VALUES ('role-must-not-write')"):
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                self.sql(bad, dsn=self.worker_dsn)
        self.assertIsNotNone(self.build())

    @unittest.skipUnless(UNIX, "Unix-domain sockets unavailable")
    def test_S1_live_worker_SQL_role_and_CLI_rebuild(self):
        from upms import config

        self.put("run through the socket")
        cfg_path = os.path.join(self.root, "config.toml")
        settings = self.cfg.settings()
        settings.pop("schema")
        settings["binding"] = settings.pop("sessions")["binding"]
        with open(cfg_path, "wb") as f:
            f.write(config.render(**settings))

        self.d.bind()
        server = threading.Thread(target=self.d.serve_forever, daemon=True)
        server.start()
        self.addCleanup(server.join, 5)
        self.addCleanup(self.d.shutdown)

        # Retarget the configured worker connection to this test cluster. Preserve the
        # role from the production configuration and pause the real worker after staging.
        child = """
import sys
from psycopg.conninfo import make_conninfo
from upms import config, worker
connect = config.Config.worker_conninfo
build = worker.Worker.build
config.Config.worker_conninfo = lambda self: make_conninfo(
    connect(self), host=sys.argv[2], port=sys.argv[3], dbname=sys.argv[4])
def paused(self, scope, mode):
    def wait_for_release(_):
        print("staged", flush=True)
        sys.stdin.readline()
    return build(self, scope, mode, before_publish=wait_for_release)
worker.Worker.build = paused
raise SystemExit(worker.main(["--config", sys.argv[1], "--once"]))
"""
        pg = psycopg.conninfo.conninfo_to_dict(self.worker_dsn)
        commands = ([sys.executable, "-B", "-m", "upms.cli", "--config", cfg_path, "rebuild", "--tier", "E1"],
                    [sys.executable, "-B", "-c", child, cfg_path, pg["host"], pg.get("port", "5432"), self.dbname])
        with subprocess.Popen(commands[0], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as cli:
            try:
                end = time.monotonic() + 15
                while not self.sql("SELECT 1 FROM serving.e1_rebuild WHERE completed_at IS NULL"):
                    self.assertIsNone(cli.poll())
                    self.assertLess(time.monotonic(), end)
                    time.sleep(0.05)
                with subprocess.Popen(commands[1], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                      stderr=subprocess.PIPE, text=True) as proc:
                    try:
                        self.assertTrue(select.select([proc.stdout], [], [], 15)[0])
                        self.assertEqual(proc.stdout.readline().strip(), "staged")
                        self.assertEqual(self.sql("SELECT DISTINCT usename FROM pg_stat_activity"
                                                  " WHERE datname = %s AND usename = 'upms_worker'", (self.dbname,)),
                                         [("upms_worker",)])
                        self.assertEqual(self.sql("SELECT count(*) FROM serving.e1_rebuild WHERE completed_at IS NULL"),
                                         [(1,)])
                        proc.communicate("\n", timeout=15)
                        self.assertEqual(proc.returncode, 0)
                    finally:
                        if proc.poll() is None:
                            proc.kill()
                out, _ = cli.communicate(timeout=15)
                self.assertEqual((cli.returncode, out.strip()), (0, "E1 rebuild published"))
            finally:
                if cli.poll() is None:
                    cli.kill()


class Concurrent(ServingCase):
    def test_T145_seeded_exact_agreement_during_insert_merge_and_rebuild(self):
        size = int(os.environ.get("UPMS_INDEX_TRIALS", "12"))
        self.assertGreaterEqual(size, 4)
        limit = 20 + size        # each wait covers inserting the documents and evaluating every plan
        rng = random.Random(928_719)
        vocab = ("alpha", "beta", "charlie", "delta", "absent")
        docs, plans = [], []
        for _ in range(size):
            docs.append(" ".join(rng.choices(vocab[:-1], k=rng.randint(2, 8))))
            a, b, c = rng.sample(vocab, 3)
            plans.append(compile_plan(rng.choice((Term(a), Phrase(f"{a} {b}"), Not(Term(a)),
                                                  And((Or((Term(a), Not(Term(b)))), Term(c))))), "en"))
        self.put(docs[0])
        first = self.build()
        self.put(docs[1])
        second = self.build(APPEND)
        merge_staged, rebuild_staged = threading.Event(), threading.Event()
        merge_release, rebuild_release = threading.Event(), threading.Event()
        inserted, more = threading.Event(), threading.Event()

        def pause(staged, release):
            def hook(seg):
                staged.set()
                self.assertTrue(release.wait(limit))
            return hook

        def insert():
            self.assertTrue(merge_staged.wait(limit))
            self.put(docs[2])
            inserted.set()
            self.assertTrue(rebuild_staged.wait(limit))
            for text in docs[3:]:
                self.put(text)
            more.set()

        def rebuild():
            self.assertTrue(merge_staged.wait(limit))
            self.assertIsNone(self.build(REBUILD))     # actual contention on the scope's worker lock
            self.assertTrue(merge_release.wait(limit))
            deadline = time.monotonic() + limit
            while time.monotonic() < deadline:
                result = self.build(REBUILD, before_publish=pause(rebuild_staged, rebuild_release))
                if result is not None:
                    return
                time.sleep(0.01)
            self.fail("rebuild did not acquire the worker lock")

        with ThreadPoolExecutor(max_workers=3) as pool:
            inserted_future = pool.submit(insert)
            merge_future = pool.submit(self.build, MERGE, before_publish=pause(merge_staged, merge_release))
            rebuild_future = pool.submit(rebuild)
            try:
                self.assertTrue(inserted.wait(limit))
                during = self.snap()
                self.assertEqual({s.identity for s in during.segments}, {first.identity, second.identity})
                for plan in plans:
                    self.same_as_reference(during, plan)
                merge_release.set()
                self.assertTrue(more.wait(limit))
                merged = self.snap()
                self.assertEqual(len(merged.segments), 1)
                self.assertGreater(self.evaluate(plans[0], merged).delta.spans, 0)
                for plan in plans:
                    self.same_as_reference(merged, plan)
            finally:
                merge_release.set()
                rebuild_release.set()
            for future in (inserted_future, merge_future, rebuild_future):
                future.result(limit + 5)
        rebuilt = self.snap()
        self.assertEqual(len(rebuilt.segments), 1)
        self.assertNotEqual(rebuilt.segments, merged.segments)
        for plan in plans:
            self.same_as_reference(rebuilt, plan)
            self.same_as_reference(during, plan)       # pinned rows survived catalog replacement
        for postings, in self.sql("SELECT postings FROM serving.e1_body"):
            for term in vocab:
                self.assertNotIn(term.encode(), postings)
