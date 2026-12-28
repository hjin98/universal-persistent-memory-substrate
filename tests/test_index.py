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
from collections import defaultdict
from contextlib import closing, nullcontext
from dataclasses import replace
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch

import psycopg
import regex

from upms import analyzer, authz, capture, cli, crypto, index, index_reference, lang, lexical, mcp, reads, worker
from upms.errors import UpmsError
from upms.ids import new_id
from upms.index_jobs import APPEND, MERGE, REBUILD, IndexJobs
from upms.objectstore import ObjectStore
from upms.process import elapsed
from upms.restore import Places

from .test_daemon import DaemonCase, UNIX
from .test_restore import RestoreCase

from upms.lexical import And, Not, Or, Phrase, Term, compile_plan


def original_hits(predicate, language, span, raw, script=None):
    entries = defaultdict(lambda: defaultdict(list))
    for token in lexical.analyze_span(span, raw):
        entries[token.stream][token.position].append((token.text, token.advance, token.start, token.end))
    rule = analyzer.rule(span.language, span.script)
    truth, ranges = index._truth(compile_plan(predicate, language, script).root, rule, span.kind, entries)
    return ranges if truth else None


class Analyzer(unittest.TestCase):
    def test_P22_only_a_local_statement_timeout_is_a_refusal_for_time(self):
        from unittest.mock import Mock

        from upms import search

        for where, prior, now, diagnostic in (
                ("setup", 0, 61, None), ("body", 0, 59.9995, None), ("body", 0, 61, None),
                ("body", 10, 61, "timeout"), ("body", 60000, 61, "timeout"),
                ("body", 0, 2, "timeout"), ("cleanup", 0, 61, None)):
            with self.subTest(where=where, prior=prior, now=now):
                error = psycopg.errors.QueryCanceled()
                conn = Mock()
                conn.transaction.return_value = nullcontext()
                conn.execute.return_value.fetchone.return_value = (prior, "60s")
                if where == "setup":
                    conn.execute.side_effect = error
                if where == "cleanup":
                    from contextlib import contextmanager

                    @contextmanager
                    def cleanup(**kwargs):
                        yield
                        raise error
                    conn.transaction = cleanup
                with patch.object(lexical, "statement_timeout", return_value=bool(diagnostic)), \
                        self.assertRaises(psycopg.errors.QueryCanceled) as caught, \
                        lexical.statement_deadline(conn, 60, iter([0, 0, now]).__next__):
                    if where == "body":
                        raise error
                self.assertIs(caught.exception, error)

        conn.transaction = lambda **kw: nullcontext()
        conn.execute.side_effect = None
        deadline = search.accounting_clock() + 2
        with self.assertRaises(psycopg.errors.QueryCanceled), search._metadata_window(conn, deadline):
            raise error
        with self.assertRaises(psycopg.errors.QueryCanceled):
            worker._failure_reason(error)

    def test_W56_the_length_of_an_atom_is_that_of_its_normalized_text(self):
        """D4 §9.1: which atoms the Chinese rule and the fallback are sure to find. The product and the reference
        each decide it from the normalized text, without outer punctuation and white space (F-GP43-03)."""
        for text, zh, hant in (("部署", True, False), ("部", False, False), ("後續部署", True, True),
                               ("\uff76\uff9e部", False, False), ("カ\u3099部", False, False), ("ガ部署", False, True),
                               ("ß部", False, True), ("ß部。", False, True), ("ﬁ部", False, True), ("İ部", False, True),
                               ("\x1c部署", False, True), ("部署\x1f", False, True), ("\x1f部", False, False),
                               ("\x85部署", True, False), ("\u1680部署\u3000", True, False), ("（部署）", True, False),
                               ("deployment", True, True), ("カ\u3099", True, True)):
            with self.subTest(text=ascii(text)):
                found = analyzer.fragments(text)
                self.assertEqual(("zh" not in found, "Hant" not in found), (zh, hant), "the product")
                self.assertEqual(tuple(index_reference._surely_absent(text, mode) for mode in ("zh", "corrected-Hant")),
                                 (zh, hant), "the reference")

    def test_p43r2_one_truth_for_each_formula(self):
        """D2 §10.5, D4 §§9.1, 10.4 (F-B40-05, -09): the truth and the ranges come from one evaluation. Outside Chinese a
        part without a form for the span's rule leaves the formula open, unless a disjunction permits partial answers."""
        part, there, gone = Term("만"), Term("서울에서"), Term("부산에서")
        korean, chinese = ("서울에서 만나요", "ko", "Hang"), ("完成，然后部署", "zh", "Hans")
        for (text, language, script), predicate, expected in (
                (korean, there, (True, ((0, 12),))), (korean, gone, (False, ())), (korean, part, (None, ())),
                (korean, Not(there), (False, ())), (korean, Not(gone), (True, ())),
                (korean, Or((there, part)), (True, ((0, 12),))), (korean, Or((gone, part)), (None, ())),
                (korean, And((gone, part)), (None, ())), (korean, Not(Or((there, part))), (None, ())),
                (chinese, And((Term("回滚"), Term("部"))), (False, ())),
                (chinese, Or((And((Term("完成"), Not(Term("部")))), Term("然后部署"))), (True, ((9, 21),)))):
            with self.subTest(predicate=predicate):
                span = lexical.Span("r", 0, 1, "", 0, len(text.encode()), language, script)
                entries = index._canonical_entries(lexical.analyze_span(span, text.encode()), 0)
                self.assertEqual(index._truth(compile_plan(predicate, "und").root, analyzer.rule(language, script),
                                              span.kind, entries), expected)

    def test_P22_E1_checks_the_next_prepared_word(self):
        key = lexical.Lease(bytes(32), 60)
        span = lexical.Span("revision", 0, 1, "", 0, 7, "en", "Latn")
        segment = index.Segment("segment", "scope", 1, 1, 1, analyzer.VERSION)
        clock = iter((0, 61)).__next__
        with patch.object(analyzer, "keyed_term", wraps=analyzer.keyed_term) as hash_term, \
                self.assertRaises(lexical.LeaseEnded):
            index.Builder(segment).add(span, lexical.analyze_span(span, b"one two"), lambda: key.use(clock))
        self.assertEqual(hash_term.call_count, 1)

    def test_p77_a_run_of_ascii_is_normalized_like_its_graphemes(self):
        """D4 §9.3: normalization is applied within extended grapheme clusters, and each keeps its byte range."""
        run = "The Quick\t(brown) FOX, 42 e"
        for odd in ("\r", "\n", "\r\n", "\u0301", "\u200d", "\u0600", "é", "ＦＯ", "中", "İ", "\U0001F468\u200d\U0001F469", ""):
            text = run + odd + run + odd
            expected, at = ([], [], []), 0
            for cluster in regex.findall(r"\X", text):
                value, _, _ = analyzer.normalize(cluster)
                size = len(cluster.encode())
                for got, more in zip(expected, (value, [at] * len(value), [at + size] * len(value))):
                    got.extend(more)
                at += size
            with self.subTest(odd=ascii(odd)):
                self.assertEqual(tuple(map(list, analyzer.normalize(text))), expected)

    def test_p55d_a_key_ends_with_the_work_that_took_an_older_copy(self):
        """D4 §15 (F-B64-03): the key's own time would last until 60. The work took a copy opened at -30, so until 30."""
        now, key = 0, lexical.Lease(bytes(32), 60)
        with crypto.KeyCache(lambda: now).attempt() as attempt:
            attempt.check(-30)
            now = 29
            self.assertEqual(key.use(lambda: now), bytes(32))
            now = 30
            with self.assertRaises(lexical.LeaseEnded):
                key.use(lambda: now)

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
        for script in ("Hans", "Hani"):
            self.assertEqual(tokens, analyzer.analyze(t, "zh", script))
        word = {(x.text, x.position) for x in tokens if x.stream == "word"}
        bigrams = [(x.text, x.position) for x in tokens if x.stream == "bigram" and x.start < 18]
        self.assertIn(("研究", 0), word)
        self.assertIn(("生命", 2), word)
        self.assertIn(("run", 6), word)
        self.assertEqual(bigrams, [("研究", 0), ("究生", 1), ("生命", 2), ("命起", 3), ("起源", 4)])
        for language, script in (("zh-Hant", "Hans"), ("zh-Hant", "Hani"), ("zh", "Hant"), ("und", "Hani")):
            self.assertEqual(analyzer.rule(language, script), "fallback")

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
        self.assertEqual(index_reference.match(Phrase("foo run"), "en", fixture, lambda _: raw),
                         {en.ref: ((lo, mid - 1),)})
        self.assertEqual(index_reference.match(Term("京大"), "zh-Hans", fixture, lambda _: raw),
                         {zh.ref: ((mid + 3, mid + 9),)})
        self.assertEqual(index_reference.match(Phrase("running 北京"), "und", fixture, lambda _: raw),
                         {})
        self.assertIsNone(original_hits(Phrase("running 北京"), "und", en, raw))
        gap = b"alpha middle bravo"
        one = lexical.Span("fixture", 0, 1, "", 0, len(gap), "en", "Latn")
        self.assertEqual(index_reference.match(Phrase("alpha bravo"), "en", (one,), lambda _: gap),
                         {})

    def test_T147_words_and_ngrams_do_not_borrow_each_others_positions(self):
        for predicate, query_language, text, span_language in (
            (Term("then"), "und", "the hen", "en"),
            (Term("then"), "ko", "the hen", "ko"),
            (Term("band"), "ko", "ban and", "ko"),
            (Phrase("the hen"), "und", "then", "ko"),
        ):
            with self.subTest(predicate=predicate, language=query_language):
                raw = text.encode()
                span = lexical.Span("fixture", 0, 1, "", 0, len(raw), span_language, None)
                self.assertIsNone(original_hits(predicate, query_language, span, raw))
                self.assertEqual(index_reference.match(predicate, query_language, (span,), lambda _: raw), {})

    def test_T60_Chinese_digits_and_kana_consume_word_positions(self):
        text = "我们在2026年发布了3个版本"
        raw = text.encode()
        span = lexical.Span("fixture", 0, 1, "", 0, len(raw), "zh", "Hans")
        start = raw.index(b"2026")
        for query_language, script in (("und", None), ("zh", "Hans")):
            with self.subTest(language=query_language):
                expected = ((start, start + 4),)
                self.assertEqual(original_hits(Term("2026"), query_language, span, raw, script), expected)
                self.assertEqual(index_reference.match(Term("2026"), query_language, (span,), lambda _: raw,
                                                       script=script), {span.ref: expected})
        gap = "我们 2026 发布".encode()
        span = replace(span, end=len(gap))
        predicate = Phrase("我们 发布")
        self.assertIsNone(original_hits(predicate, "zh-Hans", span, gap))
        self.assertEqual(index_reference.match(predicate, "zh-Hans", (span,), lambda _: gap), {})

        kana = "東京タワー 参观".encode()
        span = replace(span, end=len(kana))
        start = len("東京".encode())
        end = len("東京タワー".encode())
        self.assertEqual(original_hits(Term("タワー"), "zh-Hans", span, kana), ((start, end),))
        self.assertEqual(index_reference.match(Term("タワー"), "zh-Hans", (span,), lambda _: kana),
                         {span.ref: ((start, end),)})

    def test_T145_oracle_does_not_use_the_production_query_compiler(self):
        raw = b"ordinary context"
        span = lexical.Span("fixture", 0, 1, "", 0, len(raw), "en", None)
        predicate = Not(Or((Not(Phrase("ordinary context")), Term("absent"))))
        with patch.object(lexical, "compile_plan", side_effect=AssertionError("production compiler")), \
                patch.object(analyzer, "analyze", side_effect=AssertionError("production analyzer")):
            self.assertEqual(index_reference.match(predicate, "en", (span,), lambda _: raw),
                             {span.ref: ((0, len(raw)),)})

    def test_S1_cli_dump_protection_failure_exits_before_loading_configuration(self):
        with patch.object(cli, "disable_dumps", side_effect=RuntimeError), \
                patch.object(cli.config, "load") as load, patch.object(sys, "stderr"):
            exit_code = cli.main(["--config", "unused", "ping"])
            load.assert_not_called()
            self.assertEqual(exit_code, 2)

    def test_S1_mcp_dump_protection_failure_exits_before_loading_configuration(self):
        with patch.object(mcp, "disable_dumps", side_effect=RuntimeError), \
                patch.object(mcp.config, "load") as load, patch.object(sys, "stderr"):
            exit_code = mcp.main(["--config", "unused"])
            load.assert_not_called()
            self.assertEqual(exit_code, 2)

    def test_S1_watchdog_exits_a_worker_with_a_stalled_store_read(self):
        child = """
import time
from contextlib import nullcontext
from unittest.mock import patch
from upms import index, lexical, worker
from upms.process import elapsed

class Store:
    def get(self, unit, digest):
        print("read entered", flush=True)
        time.sleep(15)
        raise AssertionError("the watchdog did not exit")

class Client:
    def call(self, operation, **args):
        if operation != "index_key":
            raise AssertionError(operation)
        life = 0.25 if "unit" in args else 3
        return {"key": bytes(32).hex(), "deadline": elapsed() + life, "lease": 1}

class Connection:
    timeout_installed = False

    def transaction(self, *, force_rollback=False):
        assert force_rollback
        return nullcontext()

    def execute(self, query, args):
        assert "statement_timeout" in query and 0 < args[0] == args[1] <= 3000
        self.timeout_installed = True
        return self

    def fetchone(self):
        return (0, "3000")

conn = Connection()
span = lexical.Span("revision", 0, 1, "revision:digest:run", 0, 1, "en", "Latn")
def load_spans(connection, *_, **__):
    assert connection.timeout_installed, "span read has no statement timeout"
    return [span]

with patch.object(lexical, "spans", side_effect=load_spans), patch.object(worker, "STEP_MARGIN", 1):
    worker.Worker("tenant", None, Store(), Client())._stage(
        conn, index.Segment("segment", "scope", 1, 1, 1, "1"))
"""
        with subprocess.Popen([sys.executable, "-B", "-c", child],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
            try:
                self.assertTrue(select.select([proc.stdout], [], [], 5)[0])
                entered = proc.stdout.readline()
                self.assertEqual(entered, b"read entered\n", proc.stderr.read().decode() if not entered else None)
                # The 0.25 s lease has scheduling headroom within the test timeout.
                self.assertEqual(proc.wait(timeout=1), 124)
            finally:
                if proc.poll() is None:
                    proc.kill()

    _S1_CHILD = """
import sys
import time
import weakref
from contextlib import nullcontext
from unittest.mock import patch
from upms import lexical, worker
from upms.errors import UpmsError
from upms.process import elapsed
from upms.objectstore import ObjectUnavailable

held = []

class CheckedWorker(worker.Worker):
    def _lease(self, unit=None):
        lease = super()._lease(unit)
        held.append(weakref.ref(lease))
        return lease

class Store:
    def get(self, unit, digest):
        assert len(held) == 2 and all(ref() is not None for ref in held)
        raise ObjectUnavailable(unit, "missing")

class Client:
    def call(self, operation, **args):
        if operation == "index_begin":
            return dict(identity="segment", scope="scope", first=1, last=1, key_version=1, version="1")
        if operation == "index_key":
            life = 0.4 if "unit" in args else 3
            return {"key": bytes(32).hex(), "deadline": elapsed() + life, "lease": 1}
        if operation == "index_publish":
            assert args["failed"] == [["revision", 0, "payload_integrity"]]
            assert all(ref() is None for ref in held)
            raise UpmsError("payload_unavailable", reason="payload_integrity")
        assert operation == "index_abort"
        assert all(ref() is None for ref in held)

class Connection:
    def transaction(self, *, force_rollback=False):
        self.cleanup_timeout = None
        self.writing = not force_rollback       # the worker's own write, not a bounded read
        return nullcontext()

    def execute(self, sql, params=()):
        if sql.startswith("SELECT pg_try_advisory_lock"):
            self.row = (True,)
            return self
        if "set_config('statement_timeout'" in sql:
            self.row = (0, "3000")
            self.cleanup_timeout = params if self.writing else None
            return self
        assert sql.startswith("DELETE FROM serving.e1_body")
        assert self.cleanup_timeout == ("5s",)
        assert sys.exception().code == "payload_unavailable"
        assert all(ref() is None for ref in held), "cleanup still holds a lease from the failure"
        print("cleanup entered", flush=True)
        assert sys.stdin.readline() == "release\\n"

    def fetchone(self):
        return self.row

span = lexical.Span("revision", 0, 1, "revision:digest:run", 0, 1, "en", "Latn")
with patch.object(worker, "connect", return_value=nullcontext(Connection())), \
        patch.object(worker, "STEP_MARGIN", 0.75), patch.object(worker, "SEAL_MARGIN", 0.5), \
        patch.object(lexical, "spans", return_value=[span]):
    try:
        CheckedWorker("tenant", None, Store(), Client()).build("scope", "rebuild")
    except UpmsError as exc:
        assert exc.to_dict() == {"error": "payload_unavailable", "reason": "payload_integrity"}
    else:
        raise AssertionError("typed refusal lost")
"""

    def _s1_child(self, child):
        with subprocess.Popen([sys.executable, "-B", "-c", child], stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE) as proc:
            try:
                self.assertTrue(select.select([proc.stdout], [], [], 5)[0])
                entered = proc.stdout.readline()
                self.assertEqual(entered, b"cleanup entered\n", proc.stderr.read().decode() if not entered else None)
                # The simulated lock wait outlasts the unit lease.
                time.sleep(0.6)
                self.assertIsNone(proc.poll())
                _, errors = proc.communicate(b"release\n", timeout=2)
                self.assertEqual(proc.returncode, 0, errors.decode())
            finally:
                if proc.poll() is None:
                    proc.kill()

    def test_S1_failed_worker_releases_leases_before_blocked_cleanup(self):
        self._s1_child(self._S1_CHILD)

    def test_S1_an_exception_escaping_seal_releases_its_frames_before_blocked_cleanup(self):
        """W6 (c16cm2_w6_exception_keeps_worker_leases): since per-unit failures are caught inside _seal, the
        child above no longer unwinds a lease-holding frame. Here Builder.seal raises after the
        unit failed, so the exception leaves _seal with its index lease on the traceback; the
        watchdog must release those frames before the blocked cleanup runs."""
        child = self._S1_CHILD.replace("from upms import lexical, worker", "from upms import index, lexical, worker")
        old = 'patch.object(lexical, "spans", return_value=[span]):'
        self.assertEqual(child.count(old), 1)
        child = child.replace(old, 'patch.object(lexical, "spans", return_value=[span]), patch.object(index.Builder, '
                              '"seal", side_effect=UpmsError("payload_unavailable", reason="payload_integrity")):')
        self._s1_child(child)

    def test_S1_an_exception_before_the_analysis_releases_its_frames_before_blocked_cleanup(self):
        """The index lease is then held by the frame of the failure alone."""
        child = self._S1_CHILD.replace("from upms import lexical, worker", "from upms import index, lexical, worker")
        old = 'patch.object(lexical, "spans", return_value=[span]):'
        self.assertEqual(child.count(old), 1)
        self._s1_child(child.replace(old, 'patch.object(lexical, "spans", return_value=[span]), patch.object(index, '
                                     '"coverage", side_effect=UpmsError("payload_unavailable", '
                                     'reason="payload_integrity")):'))

    def test_T60_disjunction_matches_a_representable_branch(self):
        raw = "서울에서 만나요".encode()
        span = lexical.Span("fixture", 0, 1, "", 0, len(raw), "ko", "Hang")
        segment = index.Segment("segment", "scope", 1, 1, 1, analyzer.VERSION)
        key = bytes(32)
        builder = index.Builder(segment)
        builder.add(span, lexical.analyze_span(span, raw), key)
        postings, summary, stats = builder.seal("tenant", key)
        segment = replace(segment, summary_ref=index.digest(summary), stats_ref=index.digest(stats))

        class Connection:
            def execute(self, sql, _params):
                if sql.startswith("SELECT summary"):
                    self.row = summary, stats
                elif sql.startswith("SELECT postings"):
                    self.row = (postings,)
                else:
                    raise AssertionError(sql)
                return self

            def fetchone(self):
                return self.row

        snap = index.Snapshot.__new__(index.Snapshot)
        snap.conn, snap.tenant, snap.scope, snap.position = Connection(), "tenant", "scope", 1
        snap.contained, snap.spans, snap.segments = False, (span,), [segment]
        snap.ready = (1, index.key_check(key, "tenant", "scope", 1))
        short, hit, miss = Term("서울"), Term("만나요"), Term("반가워")
        cases = (
            (Or((short, hit)), {span.ref: ((13, 22),)}, False),
            (Or((short, miss)), {}, True),
            (Or((miss, miss)), {}, False),
            (And((Or((short, hit)), hit)), {}, True),
            (Not(And((short, miss))), {}, True),
        )
        with patch.object(lexical, "statement_deadline", return_value=nullcontext()):
            for predicate, expected, incomplete in cases:
                with self.subTest(predicate=predicate):
                    out = snap.evaluate(snap.compile(predicate, "und"), read=lambda *_: raw,
                                        index_key=lambda *_: lexical.Lease(key, 60), clock=lambda: 0)
                    self.assertEqual(out.matches, expected)
                    self.assertEqual(out.unevaluated_spans,
                                     {span.ref: "atom_not_representable"} if incomplete else {})
                    self.assertEqual(out.absence, not expected and not incomplete)
                    self.assertEqual(index_reference.match(predicate, "und", (span,), lambda _: raw), expected)

    def test_increment_9_readings_are_one_table_after_I82(self):
        text = Path(index.__file__).with_name("README.md").read_text()
        rows = text.splitlines()
        start = next(i for i, line in enumerate(rows) if line.startswith("| I-82 |"))
        self.assertEqual([row.split(" | ")[0] for row in rows[start:start + 17]],
                         [f"| I-{number}" for number in range(82, 99)])

    def test_keyed_terms_bind_version_representation_and_scope(self):
        key = bytes(32)
        expected = hmac.digest(key, b"3\0original\0example", hashlib.sha256)[:16]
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


INDEX_CLIENT = worker.IndexClient       # a test may put a LocalIndexer in its place


class LocalIndexer:
    """Drive the authenticated socket protocol handlers without requiring a Unix socket.

    It shares the daemon's process and thread, so it can neither acknowledge a barrier nor exit. Its
    attempts carry the identity of a process that has exited, unless a test gives a live one."""
    def __init__(self, case, *, process_id=None):
        from upms.daemon import Connection, Peer
        self.connection = Connection(case.d, Peer(os.getpid(), os.geteuid(), os.getegid()),
                                     _process_id=process_id or f"{os.getpid()}:0:exited")
        inst = case.d.instance
        self.connection.hello({**INDEX_CLIENT(inst.cfg.socket, inst.places).greeting(),
                               "credential": case.secret["indexer"].hex()})

    def call(self, operation, **args):
        if operation == "index_begin":
            args.setdefault("attempt", new_id())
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

    def same_as_reference(self, snap, predicate, language="en"):
        result = self.jobs.verify_against_reference(snap, predicate, language)
        self.assertEqual(result.outcome, "agreement")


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
        snap = self.snap({(en, 0), (zh, 0), (ko, 0), (und, 0)})
        self.assertEqual(set(self.evaluate(compile_plan(Term("run"), "und"), snap).matches), {(en, 0)})
        self.assertEqual(set(self.evaluate(compile_plan(Term("北京大学"), "und"), snap).matches), {(zh, 0)})
        out = self.evaluate(compile_plan(Term("한국어"), "und"), snap)
        self.assertEqual(set(out.matches), {(ko, 0)})
        self.assertEqual(out.degraded, {(ko, 0): "degraded: n-gram only", (und, 0): "degraded: n-gram only"})
        self.assertEqual(out.und_share, 0.25)
        self.assertEqual(out.confidence_range, (0.6, 0.9))
        self.assertIn((ko, 0), out.cross_language)


    def test_T60_unrepresentable_short_hangul_atom_withholds_absence(self):
        text = "서울에서 만나요"
        rev = self.put(text, ((text, "ko", "Hang"),))
        seg = self.build()
        snap = self.snap({(rev, 0)})
        for query_language in ("und", "ko"):
            for predicate in (Term("서울"), Not(Term("서울"))):
                with self.subTest(language=query_language, predicate=predicate):
                    out = self.evaluate(compile_plan(predicate, query_language), snap)
                    self.assertEqual(out.matches, {})
                    self.assertEqual(out.unevaluated_spans, {(rev, 0): "atom_not_representable"})
                    self.assertEqual(out.segments[seg.identity].status, "unevaluated")
                    self.assertFalse(out.absence)


class Publication(ServingCase):
    def test_T144_snapshot_and_interrupted_publication(self):
        a = self.put("alpha")

        def staged(seg):
            self.assertEqual(self.sql("SELECT count(*) FROM serving.e1_body WHERE segment_id = %s",
                                      (seg.identity,)), [(1,)])

        first = self.build(before_publish=staged)
        pinned = self.snap({(a, 0)})
        self.assertEqual(pinned.position, self.sql("SELECT last_position FROM upms_meta.tenant WHERE tenant_id = %s",
                                                   (self.tenant,))[0][0])
        b = self.put("charlie")
        predicate = Or((Term("alpha"), Term("charlie")))
        plan = compile_plan(predicate, "en")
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
        self.assertEqual(self.evaluate(plan, live).delta.spans, 0)
        self.assertEqual(self.sql("SELECT count(*) FROM serving.e1_body WHERE segment_id = %s",
                                  (seen[0].identity,)), [(0,)])
        self.build(MERGE)
        self.assertEqual(set(self.evaluate(plan, pinned).matches), {(a, 0)})
        self.assertEqual(self.evaluate(plan, pinned).delta.spans, 0)
        self.same_as_reference(live, predicate)
        self.same_as_reference(self.snap(), predicate)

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

    def test_T144_cadence_schedules_only_uncovered_spans(self):
        self.put("alpha")
        self.assertEqual(self.jobs.schedule(), [{"scope": self.scope, "mode": APPEND}])
        self.build()
        self.put("bravo")
        self.assertEqual(self.jobs.schedule(), [{"scope": self.scope, "mode": APPEND}])
        self.build(APPEND)
        self.assertEqual(self.jobs.schedule(), [])
        self.sql("UPDATE canonical.span SET committed_at = committed_at - interval '60s'")
        self.assertEqual(self.jobs.schedule(), [])
        self.build(MERGE)
        self.assertEqual(self.jobs.schedule(), [])


class PublicationFences(ServingCase):
    def test_T144_publication_refuses_a_changed_prior_set(self):
        self.put("before")
        self.build()
        stale = self.builder()
        def interleave(_):
            # The daemon lease normally prevents this writer from changing
            # the set. Inject the conflicting catalog change at the commit owner.
            seg = self.snap().segments[0]
            self.sql("UPDATE canonical.segment SET state = 'retired' WHERE segment_id = %s", (seg.identity,))

        with self.assertRaises(UpmsError) as err:
            stale.build(self.scope, REBUILD, before_publish=interleave)
        self.assertEqual(err.exception.fields.get("reason"), "e1_publication")
        self.assertFalse(self.snap().segments)
        latest, = self.sql("SELECT outcome FROM canonical.processing ORDER BY commit_position DESC LIMIT 1")
        self.assertEqual(latest, ("uncertain",))

    def test_T144_publication_refuses_a_staged_job_after_barrier(self):
        self.put("before")
        first = self.build()

        def raise_barrier(_):
            self.inst.committer.internal(lambda txn: txn.advance_epoch(self.scope, barrier=True))

        with self.assertRaises(UpmsError) as err:
            self.build(REBUILD, before_publish=raise_barrier)
        self.assertEqual(err.exception.fields.get("reason"), "e1_barrier")
        self.assertEqual([s.identity for s in self.snap().segments], [first.identity])

    def test_T144_manifest_pins_inputs_before_publication(self):
        rev = self.put("manifest input")

        def check(segment):
            rows = self.sql("SELECT p.outcome, m.input_revisions, m.snapshot_position"
                            " FROM canonical.processing p JOIN canonical.input_manifest m"
                            " ON m.manifest_id = p.input_manifest_ref AND m.tenant_id = p.tenant_id"
                            " WHERE p.revision_id = %s", (segment.identity,))
            self.assertEqual(len(rows), 1)
            outcome, revisions, position = rows[0]
            self.assertEqual(outcome, "uncertain")
            self.assertGreaterEqual(position, segment.last)
            self.assertIn(rev, {r["revision_id"] for r in revisions})

        self.build(REBUILD, before_publish=check)

    def test_T144_evaluation_keeps_the_pinned_catalog_after_rebuild(self):
        rev = self.put("existing sample")
        first = self.build()
        snap = self.snap({(rev, 0)})
        newest = self.build(REBUILD)
        self.assertNotEqual(first.identity, newest.identity)
        result = self.evaluate(compile_plan(Term("existing"), "en"), snap)
        self.assertEqual(set(result.segments), {first.identity})
        self.assertEqual(set(result.matches), {(rev, 0)})

    def test_T144_cadence_coverage_does_not_change_exactness(self):
        self.put("already indexed")
        self.build()
        rev = self.put("unpublished sample")
        ref = (rev, 0)
        snap = self.snap({ref})
        committed = snap.spans[0].committed_at
        for predicate, expected in ((Term("unpublished"), {ref}), (Term("impossible"), set())):
            plan = compile_plan(predicate, "en")
            for seconds, missed in ((60, False), (61, True)):
                with self.subTest(predicate=predicate, missed=missed):
                    result = self.evaluate(plan, snap, now=lambda: committed + timedelta(seconds=seconds))
                    self.assertEqual(result.delta.spans, 1)
                    self.assertEqual(result.delta_age_seconds, seconds)
                    self.assertEqual(result.cadence_target_missed, missed)
                    self.assertEqual(set(result.matches), expected)
                    self.assertEqual(result.absence, not expected)

        self.build(APPEND)
        overlap = self.evaluate(compile_plan(Term("unpublished"), "en"), self.snap({ref}),
                                now=lambda: committed + timedelta(seconds=61))
        self.assertEqual((overlap.delta.spans, overlap.delta_age_seconds), (0, 0.0))
        self.assertFalse(overlap.cadence_target_missed)
        self.assertEqual(set(overlap.matches), {ref})

    def test_S1_evaluation_bounds_the_canonical_key_read(self):
        rev = self.put("delta candidate")
        self.build()
        snap = self.snap({(rev, 0)})
        snap.conn.execute("SET LOCAL statement_timeout = 0")

        def short_lease(conn, scope, version):
            lease = self.jobs.index_key(conn, scope, version)
            return lexical.Lease(lease.key, self.jobs.clock() + 3)

        def bounded_read(conn, span):
            milliseconds, = conn.execute("SELECT setting::int FROM pg_settings"
                                         " WHERE name = 'statement_timeout'").fetchone()
            self.assertGreater(milliseconds, 0)
            self.assertLessEqual(milliseconds, 3000)
            return self.jobs.read(conn, span)

        observed = self.evaluate(compile_plan(Term("candidate"), "en"), snap,
                                 index_key=short_lease, read=bounded_read)
        self.assertEqual(set(observed.matches), {(rev, 0)})
        self.assertEqual(snap.conn.execute("SHOW statement_timeout").fetchone(), ("0",))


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
        # The merge indexes every surviving span of both pieces itself; none is left to the delta scan.
        snap = self.snap()
        assigned, unassigned = index.coverage(snap.spans, snap.segments, analyzer.VERSION)
        self.assertEqual(unassigned, [])
        self.assertEqual({s.ref for s in assigned[merged.identity]}, {(a, 0), (b, 0)})
        self.assertEqual(self.sql("SELECT state FROM canonical.segment WHERE segment_id = ANY(%s)",
                                  ([first.identity, second.identity],)), [("retired",), ("retired",)])
        for text, expected in (("alpha", {(a, 0)}), ("bravo", {(b, 0)}), ("obsolete", set())):
            plan = compile_plan(Term(text), "en")
            self.assertEqual(set(self.evaluate(plan).matches), expected)
            self.same_as_reference(self.snap(), Term(text))

    def test_T146_wrong_version_is_scanned_under_current_analyzer(self):
        rev = self.put("older segments are searchable")
        seg = self.build()
        self.sql("UPDATE canonical.segment SET analyzer_version = 'legacy' WHERE segment_id = %s", (seg.identity,))
        out = self.evaluate(compile_plan(Term("searchable"), "en"), self.snap({(rev, 0)}))
        self.assertEqual(set(out.matches), {(rev, 0)})
        self.assertEqual(out.segments[seg.identity].reason, "analyzer_version")

    def test_W106_a_part_of_another_version_is_no_second_cause_of_a_gap(self):
        rev = self.put("both versions hold this")
        self.build()
        snap = self.snap({(rev, 0)})
        current, = snap.segments
        lost = self.put("a text that is lost")
        snap = self.snap({(rev, 0), (lost, 0)})
        snap.segments = [replace(current, identity=new_id(), version="legacy"), *snap.segments]
        read = self.jobs.read

        def reading(conn, span):
            if span.revision == lost:
                raise UpmsError("payload_unavailable", reason="payload_io")
            return read(conn, span)

        with patch.object(self.jobs, "read", reading):
            out = self.evaluate(compile_plan(Term("versions"), "en"), snap)
        self.assertEqual((out.delta.status, set(out.matches)), ("unevaluated", {(rev, 0)}))
        self.assertEqual(out.segments[snap.segments[0].identity], index.Part("evaluated", 0))

    def test_W106_each_old_part_reports_only_its_own_unread_delta(self):
        current = self.put("current version text")
        segment = self.build()
        readable = self.put("a readable old text")
        lost = self.put("a lost old text")
        snap = self.snap({(ref, 0) for ref in (current, readable, lost)})
        old = [replace(segment, identity=new_id(), version="legacy", span_ranges={ref: [(0, 1)]},
                       first=span.position, last=span.position)
               for span in snap.spans if (ref := span.revision) != current]
        old_by_ref = {next(iter(part.span_ranges)): part.identity for part in old}
        snap.segments += old
        read = self.jobs.read

        def reading(conn, span):
            if span.revision == lost:
                raise UpmsError("payload_unavailable", reason="payload_io")
            return read(conn, span)

        plan = compile_plan(Term("readable"), "en")
        for cause in ("canonical_or_key_unavailable", "work_budget"):
            with self.subTest(cause=cause), patch.object(self.jobs, "read", reading):
                stop = None if cause == "canonical_or_key_unavailable" else (
                    lambda matches: "work_budget" if (readable, 0) in matches else None)
                out = self.evaluate(plan, snap, stop=stop)
                self.assertEqual((out.delta.reason, out.delta.pending), (cause, {(lost, 0)}))
                self.assertEqual(set(out.matches), {(readable, 0)})
                self.assertEqual(out.segments[old_by_ref[readable]], index.Part("evaluated", 1, "analyzer_version"))
                self.assertEqual(out.segments[old_by_ref[lost]],
                                 index.Part("unevaluated", 1, "analyzer_version", frozenset({(lost, 0)})))

    def test_T146_authenticated_incompatible_segment_cannot_prune(self):
        rev = self.put("older spans searchable")
        seg = self.build()
        snap = self.snap({(rev, 0)})
        old = replace(seg, version="legacy")
        key = self.jobs.index_key(snap.conn, self.scope, old.key_version).use(self.jobs.clock)
        builder = index.Builder(old)
        span, = snap.spans
        builder.add(span, lexical.analyze_span(span, self.jobs.read(snap.conn, span)), key)
        postings, summary, stats = builder.seal(self.tenant, key)
        self.assertIn(analyzer.keyed_term(key, "searchable", version=old.version).hex(),
                      index.decode(self.tenant, old, index.SUMMARY, key, summary))
        self.sql("UPDATE serving.e1_body SET postings = %s, summary = %s, statistics = %s WHERE segment_id = %s",
                 (postings, summary, stats, old.identity))
        self.sql("UPDATE canonical.segment SET analyzer_version = %s, summary_ref = %s, stats_ref = %s"
                 " WHERE segment_id = %s", (old.version, index.digest(summary), index.digest(stats), old.identity))
        out = self.evaluate(compile_plan(Term("searchable"), "en"), self.snap({(rev, 0)}))
        self.assertEqual(set(out.matches), {(rev, 0)})
        self.assertEqual(out.segments[old.identity].reason, "analyzer_version")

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
                if expr == Phrase("alpha bravo"):
                    # D-248 §9.1 marks the two incident spans when the phrase could cross.
                    self.assertFalse(out.absence)
                    self.assertEqual(out.border_spans, {(rev, 0), (rev, 1)})
                    self.assertEqual(self.jobs.verify_against_reference(snap, expr, "en").outcome, "incomplete")
                else:
                    self.assertEqual(out.absence, not expected)
                    self.same_as_reference(snap, expr)
        separated = self.put("alpha middle bravo")
        self.build(REBUILD)
        snap = self.snap({(separated, 0)})
        plan = compile_plan(Phrase("alpha bravo"), "en")
        self.assertTrue(self.evaluate(plan, snap).absence)
        self.same_as_reference(snap, Phrase("alpha bravo"))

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
        rev = self.put("raremark")
        self.build()
        other = self.put("ordinary context")
        seg = self.build(APPEND)
        # Plant an authenticated conflicting coverage claim to exercise the
        # overlap branch even though normal append no longer claims old spans.
        from psycopg.types.json import Jsonb
        self.sql("UPDATE canonical.segment SET span_ranges = %s WHERE segment_id = %s",
                 (Jsonb(index.span_ranges([(rev, 0), (other, 0)])), seg.identity))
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



class PruningIncidentWithFragment(ServingCase):
    def test_SUMM1_an_incident_rescans_a_pruned_segment_that_a_fragment_left_open(self):
        """F-GP43-06 is not there: the prune is noted before the open fragment gives the segment its reason."""
        chinese = self.put("完成，然后部署", (("完成，然后部署", "zh-Hans", "Hans"),))
        first = self.build()
        rev = self.put("raremark")
        self.build(APPEND)
        other = self.put("ordinary context")
        last = self.build(APPEND)
        from psycopg.types.json import Jsonb
        self.sql("UPDATE canonical.segment SET span_ranges = %s WHERE segment_id = %s",
                 (Jsonb(index.span_ranges([(rev, 0), (other, 0)])), last.identity))
        snap = self.snap()
        key = self.jobs.index_key(snap.conn, self.scope, last.key_version).use(self.jobs.clock)
        invalid = index.encode(self.tenant, last, index.SUMMARY, key, [])
        self.sql("UPDATE serving.e1_body SET summary = %s WHERE segment_id = %s", (invalid, last.identity))
        self.sql("UPDATE canonical.segment SET summary_ref = %s WHERE segment_id = %s",
                 (index.digest(invalid), last.identity))
        snap, read, opened = self.snap(), self.jobs.read, []
        plan = compile_plan(Or((Term("raremark"), Term("部"))), "und")
        with patch.object(self.jobs, "read", side_effect=lambda conn, span: opened.append(span.ref) or read(conn, span)):
            result = self.evaluate(plan, snap)
        self.assertTrue(result.pruning_incident)
        self.assertEqual(set(result.matches), {(rev, 0)})
        self.assertIn((chinese, 0), opened, "the rescan reads the text of the pruned segment")
        self.assertEqual(result.segments[first.identity].reason, "atom_not_representable")
        self.assertEqual(set(result.unevaluated_spans), {(chinese, 0)})


class ReferenceIncident(ServingCase):
    def test_SUMM1_reference_detects_a_false_prune_with_empty_delta(self):
        rev = self.put("raremark")
        segment = self.build()
        prepared = self.snap()
        key = self.jobs.index_key(prepared.conn, self.scope, segment.key_version).use(self.jobs.clock)
        empty = index.encode(self.tenant, segment, index.SUMMARY, key, [])
        self.sql("UPDATE serving.e1_body SET summary = %s WHERE segment_id = %s", (empty, segment.identity))
        self.sql("UPDATE canonical.segment SET summary_ref = %s WHERE segment_id = %s",
                 (index.digest(empty), segment.identity))
        snap = self.snap()
        predicate = Term("raremark")
        plan = compile_plan(predicate, "en")
        before = self.evaluate(plan, snap)
        self.assertEqual(before.delta.spans, 0)
        self.assertEqual(before.segments[segment.identity].status, "pruned")
        self.assertEqual(before.matches, {})

        # D4 §15: a comparison that ended after its time gives no verdict.
        match, keys = index_reference.match, self.inst.committer.key_cache
        with keys.attempt() as attempt:
            def late(*args, **kwargs):
                out = match(*args, **kwargs)
                if "raw_truth" in kwargs:
                    attempt.started = attempt.clock() - crypto.KEY_CACHE_SECONDS
                return out

            with patch.object(index_reference, "match", late), self.assertRaises(crypto.LeaseEnded):
                self.jobs.verify_against_reference(snap, predicate, "en")
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.e1_pruning_incident"), [(0,)])

        check = self.jobs.verify_against_reference(snap, predicate, "en")
        self.assertEqual(check.outcome, "pruning_omission")
        self.assertFalse(check.execution.absence)
        self.assertEqual(set(check.expected), {(rev, 0)})
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.e1_pruning_incident"), [(1,)])
        safe = self.evaluate(plan, snap)
        self.assertEqual(safe.matches, check.expected)
        self.assertEqual(safe.segments[segment.identity].reason, "pruning_disabled")


class ReferenceDisagreement(ServingCase):
    def test_SUMM1_reference_reports_nonpruning_disagreement_separately(self):
        rev = self.put("citation sample")
        segment = self.build()
        snap = self.snap({(rev, 0)})
        with patch.object(index_reference, "match", return_value={(rev, 0): ((0, 1),)}):
            check = self.jobs.verify_against_reference(snap, Term("sample"), "en")
        self.assertEqual(check.outcome, "mismatch")
        self.assertEqual(check.execution.segments[segment.identity].status, "evaluated")
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.e1_pruning_incident"), [(0,)])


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
                    args.pop("attempt")  # this fixture calls the job service directly
                    self.job = self.service.begin(**args)
                    return self.job.descriptor()
                if op == "index_key":
                    lease = self.service.lease(self.job, args.get("unit"))
                    return {"key": lease.key.hex(), "deadline": lease.deadline, "lease": 1}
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
        self.assertLessEqual(key["deadline"] - elapsed(), 60)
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
worker.own_cluster = lambda cfg: None
config.Config.worker_conninfo = lambda self: make_conninfo(
    connect(self), host=sys.argv[2], port=sys.argv[3], dbname=sys.argv[4])
def paused(self, scope, mode, *, tier="E1", **options):
    if tier != "E1":
        return build(self, scope, mode, tier=tier, **options)
    def wait_for_release(_):
        print("staged", flush=True)
        sys.stdin.readline()
    return build(self, scope, mode, before_publish=wait_for_release, **options)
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
        docs, predicates = [], []
        for _ in range(size):
            docs.append(" ".join(rng.choices(vocab[:-1], k=rng.randint(2, 8))))
            a, b, c = rng.sample(vocab, 3)
            choices = (Term(a), Phrase(f"{a} {b}"), Not(Term(a)),
                       And((Or((Term(a), Not(Term(b)))), Term(c))))
            predicates.append(rng.choice(choices))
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
                for predicate in predicates:
                    self.same_as_reference(during, predicate)
                merge_release.set()
                self.assertTrue(more.wait(limit))
                merged = self.snap()
                self.assertEqual(len(merged.segments), 1)
                self.assertGreater(self.evaluate(compile_plan(predicates[0], "en"), merged).delta.spans, 0)
                for predicate in predicates:
                    self.same_as_reference(merged, predicate)
            finally:
                merge_release.set()
                rebuild_release.set()
            for future in (inserted_future, merge_future, rebuild_future):
                future.result(limit + 5)
        rebuilt = self.snap()
        self.assertEqual(len(rebuilt.segments), 1)
        self.assertNotEqual(rebuilt.segments, merged.segments)
        for predicate in predicates:
            self.same_as_reference(rebuilt, predicate)
            self.same_as_reference(during, predicate)       # pinned rows survived catalog replacement
        for postings, in self.sql("SELECT postings FROM serving.e1_body"):
            for term in vocab:
                self.assertNotIn(term.encode(), postings)
