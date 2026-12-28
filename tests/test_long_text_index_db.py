"""Exact indexing beside very long texts (F-CT2-01; D4 §§8.2, 9.2, 9.3 and 15).

A declared file may hold 10 MiB in one span. No step of its indexing may outlive a key's 60 s, its postings
are those of the whole analysis, and the spans after it get their turn while it waits or fails.

``UPMS_LARGE_FULL=1`` adds two files of 10 MiB with a note. It takes several minutes."""
import base64
from contextlib import closing, nullcontext
from dataclasses import asdict, replace
import json
import os
from pathlib import Path
import random
import socket
import subprocess
import sys
import tempfile
import weakref
from threading import Thread
from time import monotonic, sleep
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import psycopg
from cryptography.exceptions import InvalidTag

from upms import analyzer, capture, config, crypto, daemon, e2, eq, index, index_reference, lang, lexical, physical_restore, process
from upms import authz, reads, release, similarity, worker
from upms.errors import UpmsError
from upms.ids import new_id
from upms.index_jobs import APPEND, MERGE, REBUILD, VERSION_FIELD, VERSIONS
from upms.objectstore import ObjectStore, ObjectUnavailable

from .test_daemon import PG_BIN, UNIX
from .test_increment11a_db import SearchCase
from .test_increment16c_db import BatchFixture
from .test_index import LocalIndexer
from .test_restore_assembly import ProcessFixture, init, released

MIB = 1 << 20
FILE = 10 * MIB                                                    # the largest declared file (D4 §8.2)
FULL = os.environ.get("UPMS_LARGE_FULL") == "1"
KEY = bytes(range(32))


def words(size, seed=1):
    """Random lower-case words, one space between two, exactly ``size`` bytes."""
    choose = random.Random(seed)
    vocabulary = ["".join(choose.choices("bcdfghjklmnpqrtvwxz", k=choose.randint(3, 9))) for _ in range(5000)]
    text = " ".join(choose.choices(vocabulary, k=size // 4))
    return text[:size - 1] + "q"


def span_of(raw, language, number=0, start=0, end=None, **more):
    return lexical.Span("R" * 26, number, 1, "", start, len(raw) if end is None else end, language, None, **more)


class Steps(unittest.TestCase):
    """What the worker relies on: a long text's work stops at its caller every few characters."""

    def assert_steps(self, least, work):
        """``work(step)`` calls ``step`` at least ``least`` times, and ends at once when it raises."""
        class Stop(Exception):
            pass

        calls = []
        work(lambda *args: calls.append(1))
        self.assertGreaterEqual(len(calls), least)
        for last in {1, len(calls) // 2, len(calls)}:
            count = iter(range(1, last + 1))

            def step(*args):
                if next(count) == last:
                    raise Stop
            with self.assertRaises(Stop):
                work(step)
            self.assertIsNone(next(count, None), "the work went on after its step raised")

    def test_each_long_part_of_an_analysis_is_divided(self):
        prose, run = "ab " * 2000, "北京大学生活" * 1000                       # 6,000 characters each
        with patch.object(analyzer, "STEP", 100), patch.object(eq, "STEP", 100):
            for language in ("en", "und"):
                with self.subTest(language=language):
                    self.assert_steps(60, lambda step: next(analyzer.tokens(prose, language, None, step)))
            with self.subTest("a Chinese run has a normalization and a route"):
                self.assert_steps(120, lambda step: next(analyzer.tokens(run, "zh-Hans", None, step)))
            with self.subTest("extraction has a map of bytes and six searches"):
                self.assert_steps(66, lambda step: eq.extract(prose.encode(), ("r", 0), 0, step))
            with self.subTest("each match of a search"):
                self.assert_steps(2000, lambda step: eq.extract(b"#1 " * 2000, ("r", 0), 0, step))
            with self.subTest("E2 sources pass the step on"):
                fields = {"insertions": [], "tags": [], "declarations": []}
                self.assert_steps(66, lambda step: list(e2.sources([span_of(b"", "en", end=6000)], prose.encode(),
                                                                   fields, step)))

    def test_a_long_body_is_written_in_steps_and_is_the_one_of_a_single_encoding(self):
        """The body is that of ``encode`` over the same lists, wherever it is divided."""
        raw = ("aaa " * 500 + "bee cee #1 " * 100).encode()
        spans = [span_of(raw, "und", 0, 0, 1500), span_of(raw, "und", 1, 1500),
                 span_of(raw, "en", 2, 0, 1500, original_revision="o")]
        lists, entries = {}, {}
        for span in spans:
            for token in analyzer.analyze(raw[span.start:span.end].decode(), span.language):
                term = analyzer.keyed_term(KEY, token.text, representation=span.representation).hex()
                rows = lists.setdefault(term, [])
                if not rows or rows[-1][:2] != [*span.ref]:
                    rows.append([*span.ref, []])
                lane = next((lane for lane in rows[-1][2] if lane[0] == token.stream), None)
                if lane is None:
                    rows[-1][2].append(lane := [token.stream, [], [], []])
                lane[1].append(token.position)
                lane[2].append(token.advance)
                lane[3].append([span.start + token.start, span.start + token.end])
            for hit in eq.extract(raw[span.start:span.end], span.ref, span.start):
                entries.setdefault(e2.term_hash(KEY, hit.kind, hit.value), []).append([*span.ref, *hit.byte_range])
        self.assertGreater(len(entries), 0)

        def filled(tier):
            builder = (index if tier == "E1" else e2).Builder(index.Segment("s", "scope", 1, 1, 1, VERSIONS[tier], tier=tier))
            for span in spans:
                if tier == "E1":
                    builder.add(span, lexical.analyze_span(span, raw), KEY)
                    continue
                for item in e2.sources([span], raw, {"insertions": [], "tags": [], "declarations": []}):
                    builder.add(*item, KEY)
                builder.span_count += 1
            return builder

        def bodies(builder, key):
            with patch.object(crypto, "seal", lambda key, *binding: (key, *binding[:-1], bytes(binding[-1]))):
                return builder.seal("tenant", key)

        for tier, value, statistics in (
                ("E1", lists, {"document_frequencies": {term: len(rows) for term, rows in lists.items()}, "spans": 3}),
                ("E2", entries, {"identifiers": sum(map(len, entries.values())), "spans": 3})):
            segment = index.Segment("s", "scope", 1, 1, 1, VERSIONS[tier], tier=tier)
            with patch.object(crypto, "seal", lambda key, *binding: (key, *binding[:-1], bytes(binding[-1]))):
                expected = tuple(index.encode("tenant", segment, part, KEY, body) for part, body in (
                    (index.POSTINGS, value), (index.SUMMARY, sorted(value)), (index.STATISTICS, statistics)))
            for piece in (1, 7, 1 << 14):
                with self.subTest(tier=tier, piece=piece), patch.object(index, "PIECE", piece):
                    self.assertEqual(bodies(filled(tier), KEY), expected)
            size = len(expected[0][-1])
            with patch.object(index, "PIECE", 10), patch.object(index, "WRITE_STEP", 500):
                builder = filled(tier)
                self.assert_steps(size // 1000, lambda step: builder.seal("tenant", lambda: (step(), KEY)[1]))

    def test_long_texts_have_the_tokens_of_the_independent_analyzer(self):
        """The same tokens as the reference matcher, which reads each text whole and uses jieba's own cut."""
        import jieba

        choose = random.Random(3)
        with open(Path(jieba.__file__).with_name("dict.txt"), encoding="utf-8") as lines:
            chinese = [line.split()[0] for line in lines]
        mixed = [*"0123456789", "٣", "\u9fff", "\U00020000", "，", "ab ", "Ａ１", "\n"]
        texts = {
            "zh-Hans": ["".join(choose.choices(chinese, k=30_000)),
                        "".join(choose.choice(chinese) if choose.random() < .5 else choose.choice(mixed)
                                for _ in range(30_000)), "1" * 5000, "一" * 5000, "٣北1京" * 500,
                        "通海通，" * 500],            # 通海 and 海通 are equally frequent, so two routes are equal
            "en": [words(100_000), "running " * 5000], "und": [words(100_000), "Straße ｶﾞ 한국어 e\u0301 " * 2000]}
        for language, samples in texts.items():
            for number, text in enumerate(samples):
                with self.subTest(language=language, text=number):
                    raw = ("before. " + text).encode()
                    span = span_of(raw, language, start=8)
                    found = {(t.text, t.stream, t.position, t.position + t.advance, t.start, t.end)
                             for t in lexical.analyze_span(span, raw)}
                    self.assertTrue(found == set(index_reference._canonical_tokens(span, raw)))


def parts(items):
    """What ``items`` gives for each part of a long text, one after the other, and the number of parts."""
    place, found, number = analyzer.Place(), [], 0
    while place is not None:
        found.extend(items(place))
        place, number = place.next, number + 1
    return found, number


class Parts(unittest.TestCase):
    """F-B2-03: a long text is analyzed in parts, so that what is done need not be done again."""
    PIECES = ["the ", "can't ", "U.S.A. ", "3.5 ", "42", "北京大学", "生活", "。", "，", "、", "\n", "\r\n", " ", "é", "e\u0301",
              "한국어 ", "ｶﾞ", "Ａ１", "Straße ", "привет ", "αβγ ", "ไทยำ ", "עברית ", "🇩🇪🇫", "\u200d", "\u0301", "'",
              ":", "_", "-", "٣", "，3", "ŉ", "\u3000", "！", "a", "x1 ", "#1 ", "/a/b ", "5 kg ", "5", "kg ", "m/s ",
              "`f.g` ", "https://a.b/c ", "2020-01-02 "]

    def test_the_parts_of_a_text_have_the_tokens_and_identifiers_of_the_whole(self):
        choose, divided = random.Random(7), {}
        for _ in range(1500):
            text = "".join(choose.choices(self.PIECES, k=choose.randint(1, 60)))
            raw = ("so " + text).encode()
            with patch.object(analyzer, "PART", choose.randint(1, 12)):
                for language in ("en", "zh-Hans", "und"):
                    span = span_of(raw, language, start=3)
                    streams = {}, {}
                    found, number = parts(lambda place: lexical.analyze_span(span, raw, analyzer.no_step, place))
                    for tokens, by in zip((found, lexical.analyze_span(span, raw)), streams):
                        for token in tokens:
                            by.setdefault(token.stream, []).append(token)
                    self.assertEqual(*streams, (language, text))
                    divided[language] = divided.get(language, 0) + number - 1
                fields = {"insertions": [], "tags": ["one"], "declarations": [[0, "declared", "two"]]}
                span = span_of(raw, "en", start=3)
                found, number = parts(lambda place: e2.sources([span], raw, fields, analyzer.no_step, place))
                self.assertEqual(found, list(e2.sources([span], raw, fields)), text)
                divided["E2"] = divided.get("E2", 0) + number - 1
        self.assertGreater(min(divided.values()), 1000, divided)

    def test_no_letter_after_the_end_of_a_part_depends_on_what_is_before_it(self):
        """Each character of Unicode that may begin a part is the same with and without the space before it."""
        for number in (*range(0xD800), *range(0xE000, 0x110000)):
            letter = chr(number)
            if analyzer._PART_END.search(" " + letter):
                alone, after = analyzer.normalize(letter)[0], analyzer.normalize(" " + letter)[0]
                if after != " " + alone or not analyzer._PART_END.search(" " + alone):
                    self.fail(f"U+{number:04X}")


class Copies(unittest.TestCase):
    """F-B2-02: what a unit's key opened is gone when the work on the unit ends (D4 §9.6, R-14)."""

    def kept(self, tier, change=None, fault=None):
        """How many copies are alive when the next unit begins, when the body is encrypted, and
        when the attempt says that it dropped everything."""
        class Raw(bytes):
            alive = 0

            def __new__(cls, value):
                Raw.alive += 1
                return super().__new__(cls, value)

            def __del__(self):
                Raw.alive -= 1

        class Fields(dict):
            pass

        raw = (words(3000) + " #1 /a/b" * 200).encode()
        spans = [replace(span_of(raw, "en"), revision=unit * 26) for unit in "RS"]
        fields, seen, builder = [], {}, (index if tier == "E1" else e2).Builder

        def alive():
            # The exact path reads slices of the text too: a slice is dead with the iterator that made it.
            return Raw.alive + sum(ref() is not None for ref in fields)

        class Job(worker.Worker):
            def _lease(self, unit=None, *, prior=None):
                seen["left"] = max(seen.get("left", 0), alive())
                return worker._AttemptLease(KEY, process.elapsed() + 60, self.attempt)

            def _fields(self, unit, check):
                if unit is None:
                    return {"excluded": []}
                if fault == "fields":
                    raise UpmsError("payload_unavailable", reason="extraction_input")
                found = Fields(tags=[], insertions=[], declarations=[])
                fields.append(weakref.ref(found))
                return found

        class Iterator:
            """The tokens or identifiers of a text, which hold the text until they are closed."""
            def __init__(self, items, text):
                self.items, self.text = items, text

            def __iter__(self):
                return self

            def __next__(self):
                return next(self.items)

        def held(real):
            return lambda given, text, *rest: Iterator(iter(real(given, text, *rest)), text)

        def add(self, *args, real=builder.add):
            real(self, *args)
            if fault == "add":
                raise ValueError("fixture")
            if fault == "revoked":
                raise worker.Revoked()

        def seal(self, tenant, key):
            seen["sealing"] = alive()
            return b"postings", b"summary", b"statistics"

        class Dropped:
            def set(self):
                seen["dropped"] = alive()

            def is_set(self):
                return "dropped" in seen

        connection = SimpleNamespace(transaction=lambda **_: nullcontext(),
                                     execute=lambda *_: SimpleNamespace(fetchone=lambda: (0, "60000")))
        job = Job("tenant", None, None, None)
        job.attempt.dropped = Dropped()
        with (patch.object(lexical, "spans", return_value=spans),
              patch.object(lexical, "payload", lambda *_: Raw(raw)),
              patch.object(lexical, "analyze_span", held(lexical.analyze_span)),
              patch.object(e2, "sources", held(e2.sources)),
              patch.object(builder, "add", add), patch.object(builder, "seal", seal)):
            try:
                seen["failed"] = len(job._stage(connection, index.Segment("segment", "scope", 1, 1, 1, "1", tier=tier))
                                     .get("failed", ()))
            except worker.Revoked:
                seen["failed"] = "revoked"
        return seen

    def test_F_B2_02_no_copy_outlives_the_work_on_its_unit(self):
        gone = {"left": 0, "sealing": 0, "dropped": 0}
        for tier in ("E1", "E2"):
            for fault, failed in ((None, 0), ("add", 2), ("fields", 2)):
                if (tier, fault) != ("E1", "fields"):
                    with self.subTest(tier=tier, fault=fault):
                        self.assertEqual(self.kept(tier, fault=fault), {**gone, "failed": failed})
            with self.subTest(tier=tier, fault="revoked"):
                self.assertEqual(self.kept(tier, fault="revoked"), {"left": 0, "dropped": 0, "failed": "revoked"})


    def test_F_B7_04_a_vector_that_could_not_be_added_ends_with_its_unit(self):
        from upms import embedding, similarity

        vectors, unit = [], "R" * 26
        span = replace(span_of(b"ab", "en"), revision=unit)
        segment = index.Segment("segment", "scope", 1, 1, 1, embedding.SERVED.identity, tier="A")
        held = weakref.WeakSet()

        class Kept:
            """A vector as an object that can be counted."""

        def passage(*args):
            vectors.append(1)
            made = Kept()
            held.add(made)
            return made

        def refuse(*args):                              # a mock would keep its arguments
            raise ValueError("fixture")

        def fields(identity, check):
            return ({"body_cap": 1 << 16, "carry": [], "selected": [unit]} if identity is None else
                    {"revision": unit, "payload": "fixture", "spans": [[0, 0, 2]], "edits": []})

        locator = similarity.Locator(unit, 0, 0, 2, ((0, 0, 2),), 0, "original", 1)
        job = worker.Worker("tenant", None, None, None, model=SimpleNamespace(get=lambda: SimpleNamespace(passage=passage)))
        with (patch.object(job, "_lease", lambda *_, **__: lexical.Lease(KEY, process.elapsed() + 60)),
              patch.object(job, "_fields", fields), patch.object(lexical, "spans", return_value=[span]),
              patch.object(lexical, "payload", lambda *_: b"ab"),
              patch.object(similarity, "vector_inputs", lambda *_, **__: iter([(locator, "ab", ())])),
              patch.object(similarity.Builder, "add", refuse)):
            with patch.object(similarity.Builder, "seal", lambda *_: self.assertEqual(len(held), 0)):
                _, result = job._seal_a(None, segment)
            self.assertEqual((len(vectors), result), (1, {"failed": [[unit, 0, "index_input"]]}))
            # A revocation passes both handlers. Its frames, and the vector in them, end when the stage has unwound.
            previous = replace(segment, identity="previous", first=1, last=1)
            plans = {"unit": [], "carry": [asdict(previous)]}

            def revoked(*args):
                raise worker.Revoked()

            for name, carry in plans.items():
                with (self.subTest(revoked=name), patch.object(similarity.Builder, "add", revoked),
                      patch.object(job, "_fields", lambda identity, check: {**fields(identity, check), "carry": carry,
                                                                              "excluded": []}),
                      patch.object(similarity, "segment_body", return_value=()),
                      patch.object(similarity, "current_rendering", return_value=True),
                      patch.object(similarity.Locator, "survives", return_value=True),
                      patch.object(similarity, "vectors", lambda *_: iter([(locator, passage())]))):
                    with self.assertRaises(worker.Revoked):
                        job._seal_a(None, segment)


class LongSpans(unittest.TestCase):
    """The real worker over long texts, on a clock that the test moves. The keys of a batch, its copies of texts
    and its body all end 60 s after the first act of the batch (core §14.2; D4 §15, Amendment 15)."""

    LIFETIME = 60

    def stage(self, tier, texts, language, *, step, item, add, units=1, sealing=0):
        """Stage ``texts``, one span each, all in one unit or each in its own. A step of the analysis, the making of a batch of items
        and the adding of a batch take the given seconds, and so does the encryption of the body."""
        raw, spans, now = "".join(texts).encode(), [], 0.0
        for number, text in enumerate(texts):
            start = spans[-1].end if spans else 0
            spans.append(replace(span_of(raw, language, number, start, start + len(text.encode())),
                                 revision="RST"[number if units > 1 else 0] * 26))
        copies, late, held, leases, bodies, ends = [], set(), [None], {False: 0, True: 0}, [], []
        real_items = lexical.analyze_span if tier == "E1" else e2.sources
        builder = (index if tier == "E1" else e2).Builder

        def spend(seconds):
            nonlocal now
            now += seconds
            if held[0] is not None and now >= held[0]:
                late.add("a held lease")

        class Client:
            def call(self, operation, **args):
                if operation == "index_fields":
                    fields = {"tags": [], "insertions": [], "declarations": [], "excluded": []}
                    return {"chunk": json.dumps(fields).encode().hex(), "next_offset": None}
                leases["unit" in args] += 1
                ends.append(ends[0] if ends else now + LongSpans.LIFETIME)
                return {"key": KEY.hex(), "deadline": ends[0], "lease": 1}

        class Connection:
            def transaction(self, **options):
                return nullcontext()

            def execute(self, statement, args=()):
                return self

            def fetchone(self):
                return (0, "60000")

        def opened(store, tenant, ref, lease, clock):
            copies.append(lease.deadline)
            return raw

        def items(given, text, *rest):
            deadline = copies[-1]

            def slow(*args):
                spend(step)
                rest[-2](*args)
            for number, one in enumerate(real_items(given, text, *rest[:-2], slow, rest[-1])):
                if not number % worker.ITEM_STEP:
                    spend(item)
                if now >= deadline:
                    late.add("a copy of the text")
                yield one

        def adds(self, *args, real=builder.add):
            spend(add if tier == "E1" else add / worker.ITEM_STEP)
            real(self, *args)

        def seal(self, tenant, key):
            key()
            spend(sealing)
            key()
            bodies.append({term: "".join(self._entries(term)) for term in self.postings})
            return b"postings", b"summary", b"statistics"

        def limit(watchdog, deadline, real=worker._LeaseWatchdog.limit):
            held[0] = min(deadline, held[0] or deadline)
            real(watchdog, deadline)

        segment = index.Segment("segment", "scope", 1, 1, 1, "1", tier=tier)
        with (patch.object(worker, "ITEM_STEP", 400), patch.object(analyzer, "STEP", 1000), patch.object(eq, "STEP", 1000),
              patch.object(worker._LeaseWatchdog, "limit", limit), patch.object(worker.os, "_exit", late.add),
              patch.object(lexical, "spans", return_value=spans), patch.object(lexical, "payload", opened),
              patch.object(*(lexical, "analyze_span") if tier == "E1" else (e2, "sources"), items),
              patch.object(builder, "add", adds), patch.object(builder, "seal", seal)):
            try:
                result = worker.Worker("tenant", None, None, Client(), clock=lambda: now)._stage(Connection(), segment)
            except crypto.LeaseEnded:
                return None, len(copies), leases, now
        whole = builder(segment)
        for span in spans:
            if [*span.ref] in [ref[:2] for refs in result.values() for ref in refs]:       # failed or deferred
                continue
            if tier == "E1":
                whole.add(span, real_items(span, raw), KEY)
            else:
                for one in real_items([span], raw, {"insertions": [], "tags": [], "declarations": []}):
                    whole.add(*one, KEY)
        self.assertEqual(late, set())
        self.assertTrue(bodies == [{term: "".join(whole._entries(term)) for term in whole.postings}],
                        "the postings are not those of one analysis")
        return result, len(copies), leases, now

    LATE = "key_deadline"

    def test_p55b_a_text_that_needs_more_than_one_attempt_is_opened_once_and_fails(self):
        """Another key or copy renews nothing inside a batch. What was finished before the text is kept, and what
        follows it waits for another batch."""
        for name, tier, text, language, add in (("und", "E1", words(30_000), "und", 2), ("en", "E1", words(60_000), "en", 5),
                                                ("zh", "E1", "北京大学生活在那里" * 3000, "zh-Hans", 2),
                                                ("E2", "E2", "#1 /a/b " * 6000, "en", 5)):
            for units in (1, 3):
                with self.subTest(name, units=units):
                    step = 0.2 if tier == "E1" else 0.0008
                    result, copies, leases, took = self.stage(tier, ["the quokka ", text, " the wombat"], language,
                                                              step=step, item=0.05, add=add, units=units)
                    self.assertEqual(([(number, reason) for _, number, reason in result["failed"]],
                                      [number for _, number in result.get("deferred", ())]),
                                     ([(1, self.LATE), (2, self.LATE)], []) if units == 1 else ([(1, self.LATE)], [2]))
                    self.assertEqual((copies, leases), (min(units, 2), {False: 1, True: min(units, 2)}))
                    self.assertLess(took, self.LIFETIME)

    def test_a_text_in_parts_is_one_analysis_in_one_copy(self):
        """F-B2-03: the parts of a long text that fits."""
        for name, tier, text, language in (("und", "E1", words(30_000), "und"), ("en", "E1", words(30_000), "en"),
                                           ("E2", "E2", "#1 /a/b " * 6000, "en")):
            with self.subTest(name), patch.object(analyzer, "PART", 5000):
                result, copies, leases, _ = self.stage(tier, [text], language, step=0.001, item=0.05, add=0.1)
                self.assertEqual((result, copies, leases), ({}, 1, {False: 1, True: 1}))

    def test_p55b_a_body_is_encrypted_in_the_time_that_is_left_or_not_at_all(self):
        """About 24 s of the attempt are left after the analysis. Without time for the publication nothing is sealed."""
        for sealing, sealed in ((15, True), (20, False)):
            with self.subTest(sealing=sealing):
                result, _, leases, took = self.stage("E1", [words(6000)], "und", step=0.2, item=0.05, add=2, sealing=sealing)
                self.assertEqual((result, leases[False]), ({} if sealed else None, 1))
                self.assertLess(took, self.LIFETIME)

    def tier_a(self, *, split=30, embed=(8, 4), units=1, size=2, read=(0, 0, 0)):
        """R-14: 30 s to split a text, then 8 and 4 s to embed its two windows. What the batch says, embeds and seals."""
        from upms import embedding, similarity

        now, reads, embedded, keys = 0, [], [], []
        names = [letter * 26 for letter in "RST"[:units]]
        spans = [replace(span_of(b"ab", "en"), revision=unit, end=size) for unit in names]
        segment = index.Segment("segment", "scope", 1, 1, 1, embedding.SERVED.identity, tier="A")

        def lease(identity=None):
            keys.append(identity)
            return lexical.Lease(KEY, 60)

        def opened(store, tenant, ref, key, clock):
            nonlocal now
            now += read[len(reads)]
            reads.append(ref)
            return b"ab".ljust(size)

        def metadata(identity, check):
            if identity is None:
                return {"body_cap": 1 << 16, "carry": [], "selected": names}
            return {"revision": identity, "payload": identity, "spans": [[0, 0, 2]], "edits": []}

        def chunks(model, raw, unit, *args, **kwargs):
            nonlocal now
            now += split
            for chunk, text in enumerate("ab"):
                yield similarity.Locator(unit, chunk, 0, 2, ((0, 0, 2),), 0, "original", 1), text, ()

        def passage(text, *args):
            nonlocal now
            embedded.append(text)
            now += embed["ab".index(text)]
            return bytes(16)

        def seal(builder, key):
            key()
            return builder.count

        model = SimpleNamespace(passage=passage)
        job = worker.Worker("tenant", None, None, None, clock=lambda: now, model=SimpleNamespace(get=lambda: model))
        with (patch.object(job, "_lease", lease), patch.object(job, "_fields", metadata),
              patch.object(lexical, "spans", return_value=spans), patch.object(lexical, "payload", opened),
              patch.object(similarity, "vector_inputs", chunks), patch.object(similarity, "_seal_vector", return_value=b"x"),
              patch.object(similarity.Builder, "seal", seal)):
            sealed, result = job._seal_a(None, segment)
        self.assertEqual((keys.count(None), len(reads), len(set(reads))), (1, len(reads), len(reads)))
        self.assertLess(now, 60)
        return sealed, result, "".join(embedded)

    def test_p55b_tier_a_keeps_what_fits_and_goes_on_in_another_batch(self):
        """Core §14.2: no other key renews a batch. A text cut short goes on at its next passage; a text that has not
        begun waits; one whose split leaves no time for a passage fails, as nothing of it could be kept."""
        first, second = "R" * 26, "S" * 26
        self.assertEqual(self.tier_a(), (2, {}, "ab"))
        self.assertEqual(self.tier_a(embed=(18, 4)), (1, {"deferred": [[first, 0]], "continuation": [first, 0, 1]}, "a"))
        self.assertEqual(self.tier_a(units=2, embed=(9, 9)), (2, {"deferred": [[second, 0]]}, "ab"))
        self.assertEqual(self.tier_a(split=46), (0, {"failed": [[first, 0, self.LATE]]}, ""))
        # The split of a text of more than 1 MiB can take 39 s. It begins only with the time for it.
        long = dict(units=2, split=5, embed=(5, 6))
        self.assertEqual(self.tier_a(**long), (4, {}, "abab"))
        self.assertEqual(self.tier_a(**long, size=2 << 20), (2, {"deferred": [[second, 0]]}, "ab"))
        # The time is looked at after the waits for the text (F-B64-04). A slow read leaves the first text no split, and
        # does not cost the work on the one before it.
        self.assertEqual(self.tier_a(**long, size=2 << 20, read=(16, 0)), (0, {
            "failed": [[first, 0, self.LATE]], "deferred": [[second, 0]]}, ""))
        self.assertEqual(self.tier_a(**long, read=(0, 30)), (2, {"deferred": [[second, 0]]}, "ab"))

    def test_P22_E2_checks_each_identifier_before_hashing(self):
        calls = []
        original, use = e2.term_hash, lexical.Lease.use
        ended = []

        def hashed(*args):
            calls.append(args[1])
            return original(*args)

        def checked(lease, clock, **kw):
            # Cross the deadline after the first hash. Stop before another
            # identifier is processed even when it is in the same prepared batch.
            if calls and not ended:
                ended.append(lease)
                raise lexical.LeaseEnded("key_deadline")
            return use(lease, clock, **kw)

        with patch.object(e2, "term_hash", hashed), patch.object(lexical.Lease, "use", checked):
            self.stage("E2", ["PR #123 PR #456 PR #789"], "en", step=0, item=0, add=0)
        self.assertEqual(len(calls), 1)


class LongText(BatchFixture):
    """Long texts reach the store as declared files, with a fixed language tag: what this module is about begins
    after the capture."""

    def store(self, text, language="en"):
        raw = text.encode()
        tag = lang.TaggedSpan(0, len(raw), language, None, 0.9)
        with patch.object(capture, "spans_for", lambda text, runs: [(0, len(raw), runs[0].source_class, tag)]):
            reply = self.call(self.connection("cli"), "capture_direct", request_id=new_id(), file_type="text",
                              file_bytes=base64.b64encode(raw).decode())
        self.assertEqual(reply["result"]["outcome"], "committed", reply)
        revision = reply["result"]["result"]["revision_id"]
        self.assertEqual(self.sql("SELECT span_no, byte_start, byte_end FROM canonical.span WHERE revision_id = %s",
                                  (revision,)), [(0, 0, len(raw))])
        return revision

    def sizes(self, tier, state="published"):
        """The bytes of each span of each segment of ``tier``, in catalog order."""
        length = {(revision, number): size for revision, number, size in self.sql(
            "SELECT revision_id, span_no, byte_end - byte_start FROM canonical.span WHERE tenant_id = %s", (self.tenant,))}
        return [sorted(length[revision, number] for revision, runs in segment.span_ranges.items()
                       for start, end in runs for number in range(start, end))
                for segment in self.catalog(tier, state)]

    def waiting(self):
        """The spans whose last attempt failed: tier, reason and revision."""
        return self.sql("SELECT tier, reason, revision_id FROM serving.index_retry WHERE tenant_id = %s"
                        " AND scope_id = %s ORDER BY tier", (self.tenant, self.scope))

    def covered(self, tier):
        return {revision for segment in self.catalog(tier) for revision in segment.span_ranges}


class SlowFiles(LongText):
    def test_a_note_does_not_wait_for_two_files_that_do_not_end_in_time(self):
        """What a loaded computer does to files of 10 MiB: each batch over one ends at its time, and by the next pass of
        the worker the file is due again. The note has its turn after one of each file, and then so have they again."""
        for lane in ("ordinary", "sweep"):
            with self.subTest(lane=lane):
                self.two_files(lane)

    def two_files(self, lane):
        self.sql("UPDATE serving.index_retry SET retry_at = 'infinity'")        # what the other test left
        files = [self.store(words(3000, number)) for number in range(2)]
        note = self.store("the quokka crossed the harbour")
        self.jobs.batch_bytes = 2000
        analyze, shift = lexical.analyze_span, [0.0]
        clock = lambda: process.elapsed() + shift[0]

        def slow(span, *args):
            if span.revision in files:
                shift[0] += 50
            return analyze(span, *args)

        turns = []
        with (patch.object(lexical, "analyze_span", slow), patch.object(self.jobs, "clock", clock),
              patch.object(self.inst.committer.key_cache, "clock", clock)):
            for _ in range(5):
                self.sql("UPDATE serving.index_retry SET retry_at = retry_at - interval '50 seconds'")
                self.sql("UPDATE canonical.record SET committed_at = committed_at - interval '50 seconds'")
                builder = self.builder()
                builder.clock = clock
                (job,) = self.jobs.lane([job for job in self.jobs.work() if job.get("tier", "E1") == "E1"], "sweep")
                begin = self.jobs.begin
                with patch.object(self.jobs, "begin", lambda *args, begin=begin, **options: (
                        job := begin(*args, **options), turns.append({ref for ref, _ in job.selected}))[0]):
                    builder.run_scheduled(job["scope"], job["mode"], lane=lane)
        self.assertEqual(turns, [{files[0]}, {files[1]}, {note}, {files[0]}, {files[1]}])
        self.assertEqual(self.covered("E1") & {note, *files}, {note})
        self.assertLessEqual({("E1", "key_deadline", ref) for ref in files}, set(self.waiting()))

    def test_a_file_that_takes_the_time_of_a_batch_fails_alone(self):
        """The notes before it are published. Those after it had no turn, so they did not fail. A merge takes all or none."""
        before, slow, *after = [self.store(words(50, number)) for number in range(4)]
        analyze, shift = lexical.analyze_span, [0.0]
        clock = lambda: process.elapsed() + shift[0]

        def slowly(span, *args):
            if span.revision == slow:
                shift[0] += 50
            return analyze(span, *args)

        def build(mode):
            builder = self.builder()
            builder.clock = clock
            return builder.build(self.scope, mode, tier=tier)

        with patch.object(self.jobs, "clock", clock), patch.object(self.inst.committer.key_cache, "clock", clock):
            for tier, name, native in (("E1", "analyze_span", lexical), ("E2", "sources", e2)):
                analyze = getattr(native, name)
                late = (lambda span, *args: slowly(span, *args)) if tier == "E1" else (
                    lambda spans, *args: (shift.__setitem__(0, shift[0] + 50 * (spans[0].revision == slow)),
                                          analyze(spans, *args))[1])
                with self.subTest(tier=tier), patch.object(native, name, late):
                    self.assertIsNotNone(build(APPEND))
                    self.assertEqual(self.covered(tier), {before})
                    self.assertEqual([row for row in self.waiting() if row[0] == tier], [(tier, "key_deadline", slow)])
                    self.assertIsNotNone(build(APPEND))
                    self.assertEqual(self.covered(tier), {before, *after})
                    parts = {part.identity for part in self.catalog(tier)}
                    slow, first = before, slow
                    with self.assertRaises(UpmsError) as refused:
                        build(MERGE)
                    self.assertEqual(refused.exception.fields.get("reason"), "merge_input")
                    self.assertEqual({part.identity for part in self.catalog(tier)}, parts)
                    self.assertEqual({ref for lane, _, ref in self.waiting() if lane == tier}, {first, before, *after})
                    slow = first


class LostWorkers(LongText):
    def test_a_lost_worker_costs_its_batch_a_turn_only_the_second_time(self):
        first = self.store(words(50, 1))
        self.jobs.batch_spans = 1

        def begun_and_lost():
            client = LocalIndexer(self)
            job = client.call("index_begin", scope=self.scope, mode=APPEND, tier="E1")
            began, = self.sql("SELECT clock_timestamp()")[0]
            client.connection.closed()
            (retry_at, now), = self.sql("SELECT retry_at, clock_timestamp() FROM serving.index_retry WHERE tenant_id = %s"
                                        " AND revision_id = %s", (self.tenant, first))
            return set(job["span_ranges"]), retry_at - began, retry_at <= now

        taken, _, due = begun_and_lost()
        self.assertEqual((taken, due), ({first}, True))
        taken, wait, _ = begun_and_lost()
        self.assertEqual(taken, {first})
        self.assertGreaterEqual(wait.total_seconds(), 1)
        self.assertEqual({outcome for outcome, in self.sql(
            "SELECT outcome FROM canonical.processing WHERE processing_kind = 'e1_segment'")}, {"uncertain"})
        second = self.store(words(50, 2))
        self.sql("UPDATE serving.index_retry SET retry_at = 'infinity' WHERE tenant_id = %s", (self.tenant,))
        self.assertEqual(set(LocalIndexer(self).call("index_begin", scope=self.scope, mode=APPEND, tier="E1")
                             ["span_ranges"]), {second})


class Interruptions(LongText):
    def lost(self, *, alive=False, mode=APPEND):
        """The connection of an attempt that has begun ends, with its worker or without it."""
        client = LocalIndexer(self, process_id=process.identity(os.getpid()) if alive else None)
        client.connection.EXIT_SECONDS = 0.01
        client.call("index_begin", scope=self.scope, mode=mode, tier="E1")
        client.connection.closed()
        return self.history()

    def history(self):
        return self.sql("SELECT attempts, reason, isolated, extract(epoch FROM retry_at)::float8"
                        " FROM serving.index_retry WHERE tenant_id = %s", (self.tenant,))

    def test_F_B2_04_only_a_repeated_end_of_the_worker_counts_against_a_span_and_its_history_stays(self):
        self.store(words(50))
        stopped = patch.object(self.d, "stopping", return_value=True)
        with self.subTest("a lost connection"):
            self.assertEqual(self.lost(alive=True), [])
        with self.subTest("a planned stop"), stopped:
            self.assertEqual(self.lost(), [])
        with patch.object(index.Builder, "add", side_effect=ValueError):
            for _ in range(2):
                self.sql("UPDATE serving.index_retry SET retry_at = '-infinity' WHERE tenant_id = %s", (self.tenant,))
                self.run_due(APPEND)
        self.sql("UPDATE serving.index_retry SET retry_at = '2001-01-01' WHERE tenant_id = %s",
                 (self.tenant,))
        known = self.history()
        self.assertEqual(known[0][:3], (2, "index_input", False))
        for name, alive, plan in (("connection", True, nullcontext()), ("stop", False, stopped)):
            with self.subTest(name, history=True), plan:
                self.assertEqual(self.lost(alive=alive), known)
        first, = self.lost()
        self.assertEqual((first[0], first[2:]), (2, known[0][2:]), "the first end of a worker changed the history")
        self.assertIn("index_input", first[1])
        now, = self.sql("SELECT extract(epoch FROM clock_timestamp())::float8")[0]
        second, = self.lost()
        self.assertEqual((second[0], second[2]), (3, False))
        self.assertAlmostEqual(second[3] - now, 4, delta=2)
        self.assertIn("index_input", second[1])
        self.assertEqual({outcome for outcome, in self.sql(
            "SELECT outcome FROM canonical.processing WHERE processing_kind = 'e1_segment'"
            " AND outcome NOT IN ('failed', 'completed')")}, {"uncertain"})

    def test_F_B2_04_a_restart_settles_the_attempts_of_workers_that_are_gone_once(self):
        """Without the orderly end of a connection: upmsd was killed, or the host went down."""
        self.store(words(50))
        states = lambda: self.sql("SELECT right_id, state FROM canonical.release_right WHERE tenant_id = %s"
                                  " AND send_owner_connection LIKE 'worker:%%' ORDER BY state", (self.tenant,))
        for tier, owner in (("E1", None), ("E2", process.identity(os.getpid()))):
            client = LocalIndexer(self, process_id=owner)
            client.call("index_begin", scope=self.scope, mode=APPEND, tier=tier)
            client.connection.index_lock.close()
        self.assertEqual([state for _, state in states()], ["sending", "sending"])
        type(self).restart()
        settled = states()
        self.assertEqual([state for _, state in settled], ["aborted", "sending"], "a live worker's attempt was closed")
        count = self.sql("SELECT count(*) FROM canonical.processing WHERE outcome = 'uncertain'")
        type(self).restart()
        self.assertEqual((states(), self.history()), (settled, []))
        self.assertEqual(self.sql("SELECT count(*) FROM canonical.processing WHERE outcome = 'uncertain'"), count)
        self.assertIsNotNone(self.run_due(APPEND))


class LostInRebuild(LongText):
    lost, history = Interruptions.lost, Interruptions.history

    def test_b81_an_end_of_the_worker_is_no_failed_opening_in_a_rebuild(self):
        """D4 §§3.1, 9.5 (F-B81-09): two real failures to open a text in one rebuild stay two, whatever happens to a
        worker; its end is uncertain, and the text waits before the next one."""
        self.store(words(50))
        self.assertIsNotNone(self.run_due(APPEND))
        self.jobs.queue(self.scope, new_id())
        with patch.object(lexical, "payload", side_effect=UpmsError("payload_unavailable", reason="payload_integrity")):
            for _ in range(2):
                self.sql("UPDATE serving.index_retry SET retry_at = '-infinity' WHERE tenant_id = %s", (self.tenant,))
                self.run_due(REBUILD)
        due = "UPDATE serving.index_retry SET retry_at = '2001-01-01' WHERE tenant_id = %s"
        self.sql(due, (self.tenant,))
        known = self.history()
        self.assertEqual([row[:3] for row in known], [(2, "rebuild:payload_integrity", True)])
        with self.subTest("a lost connection"):
            self.assertEqual(self.lost(alive=True, mode=REBUILD), known)
        with self.subTest("a planned stop"), patch.object(self.d, "stopping", return_value=True):
            self.assertEqual(self.lost(mode=REBUILD), known)
        for _ in range(2):
            now, = self.sql("SELECT extract(epoch FROM clock_timestamp())::float8")[0]
            row, = self.lost(mode=REBUILD)
            self.assertEqual(row[:3], known[0][:3])
            self.assertAlmostEqual(row[3] - now, 4, delta=2)
            self.sql(due, (self.tenant,))
        self.assertIsNotNone(self.run_due(REBUILD))
        self.assertEqual(self.history(), [])


class SharedEnds(LongText):
    def test_F_B13_03_an_end_that_no_span_can_be_shown_to_cause_counts_against_none(self):
        """Two ends over the same 20 notes only divide them. The end over one note alone counts, and only for it."""
        for number in range(20):
            self.store(words(50 + number, number))
        now, = self.sql("SELECT extract(epoch FROM clock_timestamp())::float8")[0]
        for sharing in (20, 20):
            self.assertEqual(self.lost_batch(), sharing)
            self.assertEqual({attempts for _, attempts, _, _ in self.shared()}, {0})
            self.assertTrue(all(at <= now + 60 and not waits for _, _, at, waits in self.shared()), "a healthy note waits")
        self.assertEqual(self.lost_batch(), 1)
        self.assertEqual(sorted(attempts for _, attempts, _, _ in self.shared()), [0] * 19 + [1])
        self.assertEqual(sum(waits for *_, waits in self.shared()), 1)

    def shared(self):
        return self.sql("SELECT revision_id, attempts, extract(epoch FROM retry_at)::float8, retry_at > clock_timestamp()"
                        " FROM serving.index_retry WHERE tenant_id = %s", (self.tenant,))

    def lost_batch(self):
        client = LocalIndexer(self)
        client.connection.EXIT_SECONDS = 0.01
        client.call("index_begin", scope=self.scope, mode=APPEND, tier="E1")
        size = len(client.connection.index_job.selected)
        client.connection.closed()
        return size


class LateResult(LongText):
    def test_W41_the_late_result_of_an_ended_attempt_is_refused_after_the_work_was_given_out_again(self):
        """D4 §3.1 (Amendment 9 A15). The old attempt had stored its whole result; only its end stands against it."""
        first, second = self.store(words(50)), self.store(words(40, 1))
        old, new = LocalIndexer(self), LocalIndexer(self)
        old.connection.EXIT_SECONDS = 0.01
        published = lambda: self.sql("SELECT span_ranges FROM canonical.segment WHERE tenant_id = %s AND tier = 'E1'"
                                     " AND state = 'published'", (self.tenant,))

        def ended(_):
            old.connection.closed()
            self.assertEqual(new.call("index_begin", scope=self.scope, mode=APPEND, tier="E1")["span_ranges"].keys(),
                             {first, second})

        with self.assertRaises(UpmsError) as refused:
            worker.Worker(self.tenant, self.worker_dsn, self.inst.store, old, admit_staging=True).build(
                self.scope, APPEND, before_publish=ended)
        self.assertEqual(refused.exception.to_dict(), {"error": "forbidden", "reason": "index_attempt"})
        self.assertEqual(published(), [])
        new.call("index_abort")
        self.sql("UPDATE serving.index_retry SET retry_at = '-infinity' WHERE tenant_id = %s", (self.tenant,))
        self.assertIsNotNone(self.run_due(APPEND))
        self.assertEqual({ref for ranges, in published() for ref in ranges}, {first, second})


class RemovedBetweenTwoBuilds(LongText, SearchCase):
    def test_T180_U3_a_batch_rebuilt_after_its_time_has_nothing_of_a_removed_input(self):
        """§15: nothing renews an expired batch. It is built from inputs that are opened again, and the one that was
        removed meanwhile is not among them."""
        cache, shift = self.inst.committer.key_cache, [0.0]
        clock = lambda: process.elapsed() + shift[0]
        with patch.object(self.jobs, "clock", clock), patch.object(cache, "clock", clock):
            for number, tier in enumerate(("E1", "E2", "A")):
                with self.subTest(tier=tier):
                    texts = [f"PR #{4100 + number * 2 + n} " + words(50, 100 + 2 * number + n) for n in range(2)]
                    kept, removed = map(self.store, texts)
                    builder, staged, opened = self.builder(), [], []
                    builder.clock = clock

                    def late(segment):
                        staged.append(segment.span_ranges.keys())
                        shift[0] += 60

                    self.assertIsNone(builder.build(self.scope, APPEND, tier=tier, before_publish=late))
                    self.assertLessEqual({kept, removed}, set(staged[0]))
                    self.assertFalse({kept, removed} & self.covered(tier))
                    self.drop([removed], self.connection("cli"))
                    self.sql("DELETE FROM serving.index_retry WHERE tenant_id = %s", (self.tenant,))
                    unwrap = self.inst.kms.unwrap

                    def unwrapped(wrapper, wrapped, context):
                        opened.append(context)
                        return unwrap(wrapper, wrapped, context)

                    builder = self.builder()
                    builder.clock = clock
                    with patch.object(self.inst.kms, "unwrap", unwrapped):
                        rebuilt = builder.build(self.scope, APPEND, tier=tier)
                    self.assertIsInstance(rebuilt, index.Segment)
                    self.assertTrue(any(kept.encode() in context for context in opened), "the inputs were not opened again")
                    self.assertFalse(any(removed.encode() in context for context in opened))
                    self.assertIn(kept, self.covered(tier))
                    self.assertNotIn(removed, self.covered(tier))
                    with reads.read_snapshot(self.core_dsn) as conn:
                        segment = next(part for part in index.published(conn, self.tenant, self.scope, tier)
                                       if part.identity == rebuilt.identity)
                        if tier == "A":
                            lease = self.jobs.segment_key(conn, segment)
                            parts = similarity.segment_body(conn, self.tenant, segment)
                            refs = {loc.revision for loc, _ in similarity.vectors(
                                self.tenant, segment, parts, lease, clock)}
                        else:
                            postings, summary, statistics = conn.execute(
                                f"SELECT postings, summary, statistics FROM serving.{tier.lower()}_body"
                                " WHERE tenant_id = %s AND segment_id = %s", (self.tenant, segment.identity)).fetchone()
                            key = self.jobs.index_key(conn, self.scope, segment.key_version).use(clock)
                            entries = index.decode(self.tenant, segment, index.POSTINGS, key, postings)
                            self.assertEqual(set(index.decode(self.tenant, segment, index.SUMMARY, key, summary)),
                                             set(entries))
                            self.assertGreater(index.decode(self.tenant, segment, index.STATISTICS, key, statistics)
                                               ["spans"], 0)
                            refs = {row[0] for rows in entries.values() for row in rows}
                        self.assertIn(kept, refs, "the rebuilt body omits its surviving input")
                        self.assertNotIn(removed, refs, "the rebuilt body still names the removed input")
                        survivor = reads.target(conn, authz.Caller(self.ids["owner"]), self.tenant, kept)
                        self.assertEqual(reads._text(self.inst.committer, self.inst.store, survivor), texts[0].encode())


class OneAttempt(LongText, SearchCase):
    def test_p55b_U3_an_expired_batch_is_refused_and_the_rebuilt_one_is_published(self):
        """Core §14.2; D4 §15 (Amendment 15): the keys of a batch, its texts, its staged body and its publication have
        one deadline. The body is stored, and that renews nothing."""
        notes, shift, deadlines = {self.store(words(50, seed)) for seed in range(2)}, 0.0, []
        clock, native = lambda: process.elapsed() + shift, self.jobs.lease

        def lease(*args, **options):
            given = native(*args, **options)
            deadlines.append(given.deadline)
            return given

        def build(tier, late, mode=APPEND):
            builder = self.builder()
            builder.clock = clock

            def staged(segment):
                nonlocal shift
                shift += late
                if late == 60:                          # nor does another key come now
                    with self.assertRaises(UpmsError) as refused:
                        builder.client.call("index_key")
                    self.assertEqual(refused.exception.to_dict(), {"error": "payload_unavailable", "reason": "key_deadline"})

            try:
                return builder.build(self.scope, mode, tier=tier, before_publish=staged)
            except UpmsError as error:
                return error.to_dict()

        with (patch.object(self.jobs, "clock", clock), patch.object(self.inst.committer.key_cache, "clock", clock),
              patch.object(self.jobs, "lease", lease)):
            for tier, keys in (("E1", 3), ("E2", 3), ("A", 3)):
                with self.subTest(tier=tier):
                    self.assertIsNone(build(tier, 60))
                    self.assertEqual((len(deadlines), len(set(deadlines))), (keys, 1))
                    self.assertEqual(self.catalog(tier), [])
                    self.assertEqual({row for row in self.waiting() if row[0] == tier},
                                     {(tier, "key_deadline", note) for note in notes})
                    self.assertEqual(self.sql(f"SELECT count(*) FROM serving.{tier.lower()}_body WHERE tenant_id = %s",
                                              (self.tenant,)), [(0,)])
                    self.sql("DELETE FROM serving.index_retry WHERE tenant_id = %s", (self.tenant,))
                    deadlines.clear()
                    self.assertIsInstance(build(tier, 40), index.Segment)
                    self.assertEqual(self.covered(tier), notes)
                    self.assertEqual({row for row in self.waiting() if row[0] == tier}, set())
                    deadlines.clear()
                    # A rebuild too (F-B64-05). The part that it staged in time needs no second time (Amendment 27, U12).
                    published = self.catalog(tier)
                    self.jobs.queue(self.scope, new_id(), tier)
                    with patch.object(self.jobs, "batch_spans", 1):
                        self.assertIsInstance(build(tier, 40, REBUILD), index.Segment)
                        self.assertEqual(self.catalog(tier), published)
                        shift += 61
                        self.assertIsNone(build(tier, 60, REBUILD))
                        self.assertEqual(self.catalog(tier), published)
                        self.sql("DELETE FROM serving.index_retry WHERE tenant_id = %s", (self.tenant,))
                        self.assertIsInstance(build(tier, 40, REBUILD), index.Segment)
                    self.assertFalse({part.identity for part in published} & {part.identity for part in self.catalog(tier)})
                    self.assertEqual((len(self.catalog(tier)), self.covered(tier)), (2, notes))
                    deadlines.clear()


    def test_p55b_U5_the_check_of_each_restored_text_has_a_time_of_its_own(self):
        self.store(words(50))
        self.store(words(50, 1))
        shift, unwrap, given = 0.0, crypto.LocalKeyStore.unwrap, crypto.KeyCache.__init__.__defaults__[0]
        for seconds, refused in ((40, False), (60, True)):
            def slow(*args, seconds=seconds):
                nonlocal shift
                shift += seconds
                return unwrap(*args)

            with (self.subTest(seconds=seconds), tempfile.TemporaryDirectory() as directory,
                  psycopg.connect(self.core_dsn) as conn,
                  patch.object(crypto.KeyCache.__init__, "__defaults__", (lambda: given() + shift,)),
                  patch.object(crypto.LocalKeyStore, "unwrap", slow)):
                stage = SimpleNamespace(key_store=f"{directory}/keys/store", objects=f"{directory}/objects")
                try:
                    physical_restore._populate(conn, stage, self.tenant, self.inst.kms, self.inst.store, None)
                    found = None
                except UpmsError as error:
                    found = error.to_dict()
                self.assertEqual(found, {"error": "payload_unavailable", "reason": "key_deadline"} if refused else None)
        self.assertGreaterEqual(shift, 140)

    def test_p55c_U2_no_segment_is_committed_after_the_time_of_what_it_holds(self):
        """D4 §15 (Amendment 15, F-B64-01): the 61 s pass in the last statements before the COMMIT of an append, a merge,
        a rebuild and the cut of a rotation. After the COMMIT was accepted they change nothing."""
        committer, shift, wanted, armed = self.inst.committer, [0.0], [], []
        finish, admit, publish = committer._finish, crypto.admit, self.jobs.publish

        def clock():
            return process.elapsed() + shift[0]

        def passes(where, call):
            def slow(*args):
                out = call(*args)
                if armed == [where]:
                    armed.clear()
                    shift[0] += 61
                return out
            return slow

        def publishes(*args, **options):                    # the end of the worker's lease commits before it
            armed.extend(wanted)
            wanted.clear()
            return publish(*args, **options)

        def build(tier, mode, where):
            builder = self.builder()
            builder.clock = clock
            # Once failed, each note has its own batch. Here one takes them all again.
            self.sql("DELETE FROM serving.index_retry WHERE tenant_id = %s", (self.tenant,))
            wanted.append(where)
            try:
                return builder.build(self.scope, mode, tier=tier)
            except UpmsError as error:
                self.assertEqual((mode, error.to_dict()),
                                 (MERGE, {"error": "processing_deferred", "reason": "merge_input"}))
            finally:
                self.assertEqual((wanted, armed), ([], []), "the time did not pass there")

        steps = [(tier, mode) for mode in (APPEND, APPEND, MERGE, REBUILD) for tier in ("E1", "E2", "A")]
        with (patch.object(self.jobs, "clock", clock), patch.object(committer.key_cache, "clock", clock),
              patch.object(self.jobs, "publish", publishes),
              patch.object(committer, "_finish", passes("before", finish)), patch.object(crypto, "admit", passes("after", admit))):
            for number, (tier, mode) in enumerate(steps):
                if tier == "E1" and mode == APPEND:
                    note = self.store(words(50, number))
                if (tier, mode) == ("E1", REBUILD):
                    version = self.jobs.rotate(self.scope, new_id())["key_version"]
                    live = "SELECT DISTINCT index_key_version FROM canonical.segment WHERE state = 'published' AND tier <> 'A'"
                with self.subTest(tier=tier, mode=mode, number=number):
                    segments = "SELECT segment_id, state FROM canonical.segment WHERE tier = %s ORDER BY 1", (tier,)
                    before = self.sql(*segments)
                    self.assertIsNone(build(tier, mode, "before"))
                    self.assertEqual(self.sql(*segments), before)
                    self.assertIsNotNone(build(tier, mode, "after"))
                    self.assertNotEqual(self.sql(*segments), before)
                    self.assertIn(note, self.covered(tier))
                    if mode == REBUILD and tier != "A":
                        self.assertEqual((version,) in self.sql(live), tier == "E2", "the cut comes with the second tier")

    def test_p55c_U11_the_check_of_a_restore_keeps_a_verdict_and_nothing_opened(self):
        """D4 §15 (Amendment 26, part A). The check takes 40 s for each text, so all of it takes longer than 60 s. Text or
        key of one is gone before the next. The verdict is for the bytes that were read and for no other."""
        for number in range(3):
            self.store(words(50, number))
        opened, given = crypto.open_sealed, crypto.KeyCache.__init__.__defaults__[0]
        late = {"error": "payload_unavailable", "reason": "key_deadline"}
        for case, expected in (("control", None), ("deleted", None), ("expired", late), ("expired and damaged", late),
                               ("damaged", "payload_snapshot"), ("withdrawn", psycopg.OperationalError)):
            shift, alive, seen, units = [0.0], [0], [], []

            class Text(bytes):
                def __init__(self, _, alive=alive):
                    alive[0] += 1

                def __del__(self, alive=alive):
                    alive[0] -= 1

            with (self.subTest(case), tempfile.TemporaryDirectory() as directory,
                  psycopg.connect(self.core_dsn) as conn):
                stage = SimpleNamespace(key_store=f"{directory}/keys/store", objects=f"{directory}/objects")

                def slow(key, tenant, unit, purpose, sealed, case=case, shift=shift, seen=seen, units=units,
                         alive=alive, Text=Text, stage=stage, conn=conn):
                    seen.append(alive[0])
                    shift[0] += 60 if case.startswith("expired") and units else 40
                    if case.endswith("damaged") and units:
                        raise InvalidTag()
                    units.append(unit)
                    if case == "deleted" and len(units) == 2:
                        with closing(ObjectStore(stage.objects)) as store:
                            self.assertTrue(store.remove(units[0]))
                    if case == "withdrawn":
                        conn.close()
                    return Text(opened(key, tenant, unit, purpose, sealed))

                with (patch.object(crypto.KeyCache.__init__, "__defaults__", (lambda shift=shift: given() + shift[0],)),
                      patch.object(crypto, "open_sealed", slow)):
                    try:
                        physical_restore._populate(conn, stage, self.tenant, self.inst.kms, self.inst.store, None)
                        found = None
                    except UpmsError as error:
                        found = error.to_dict()
                    except psycopg.OperationalError:
                        found = psycopg.OperationalError
                self.assertEqual(found["part"] if case == "damaged" else found, expected)
                self.assertEqual((set(seen), alive), ({0}, [0]), "an opened text waited for the next one")
                if case == "control":
                    self.assertGreater(shift[0], 60)
                    with closing(ObjectStore(stage.objects)) as store:
                        path, digest = Path(store._committed_path(units[0])), self.digest(units[0])
                        self.assertTrue(store.get(units[0], digest))
                        path.chmod(0o600)
                        path.write_bytes(path.read_bytes()[:-1] + b"?")
                        with self.assertRaises(ObjectUnavailable):
                            store.get(units[0], digest)

    def digest(self, unit):
        (ref,), = self.sql("SELECT payload_ref FROM canonical.event WHERE revision_id = %s", (unit,))
        return capture.parse_payload_ref(ref)[1]


class ExplainedEnds(Interruptions):
    test_F_B2_04_a_restart_settles_the_attempts_of_workers_that_are_gone_once = None
    test_F_B2_04_only_a_repeated_end_of_the_worker_counts_against_a_span_and_its_history_stays = None

    def test_F_B13_03_a_stop_that_begins_while_the_exit_is_awaited_counts_for_nothing(self):
        self.store(words(50))
        client = LocalIndexer(self)
        client.call("index_begin", scope=self.scope, mode=APPEND, tier="E1")
        with patch.object(self.d, "stopping", return_value=False) as stopping:
            def exits():
                stopping.return_value = True
                return True

            with patch.object(client.connection, "_peer_exited", exits):
                client.connection.closed()
        self.assertEqual(self.history(), [])

    def test_F_B13_03_a_lost_serving_session_is_no_failure_of_the_batch(self):
        self.store(words(50, 2))
        lost = self.builder()
        with patch.object(index.Builder, "seal", side_effect=worker.Fenced), self.assertRaises(worker.Fenced):
            lost.run_scheduled(self.scope, APPEND)
        self.assertEqual(self.history(), [])
        lost.client.call("index_abort")         # in the product the process ends, and its attempt with it


class Neighbours(LongText):
    """F-B2-03: 20 notes, and one text that fails each time without a sign of which it was."""

    def rounds(self, bad, run, tier="E1"):
        """The batches until only ``bad`` waits. The clock goes on when nothing is due."""
        sizes = []
        while set(self.stored) - self.covered(tier) != {bad}:
            self.assertLess(len(sizes), 40, f"healthy notes still wait after batches of {sizes}")
            if not any(job["mode"] == APPEND for job in self.jobs.schedule(tier=tier)):
                self.sql("UPDATE serving.index_retry SET retry_at = '-infinity' WHERE tenant_id = %s", (self.tenant,))
            sizes.append(run(tier))
        return sizes

    def notes(self):
        """New notes, once everything before them is indexed."""
        self.sql("UPDATE serving.index_retry SET retry_at = '-infinity' WHERE tenant_id = %s", (self.tenant,))
        for tier in ("E1", "E2"):
            while any(job["mode"] == APPEND for job in self.jobs.schedule(tier=tier)):
                self.assertIsNotNone(self.run_due(APPEND, tier))
        self.stored = [self.store(words(50 + number, number)) for number in range(21)]
        self.bad = self.stored[3]

    def check(self, sizes):
        # Each healthy note failed once with the bad one, and then it had its own batch.
        self.assertEqual((sizes[0], set(sizes[1:])), (21, {1}))
        self.assertLessEqual(len(sizes), 23)

    def test_a_batch_that_fails_as_a_whole_is_divided_until_the_bad_span_is_alone(self):
        for tier, builder in (("E1", index.Builder), ("E2", e2.Builder)):
            for error in (MemoryError, ValueError) if tier == "E1" else (MemoryError,):
                self.notes()

                def seal(built, *args, real=builder.seal):
                    if self.bad in built.segment.span_ranges:
                        raise error
                    return real(built, *args)

                taken = []

                def begin(jobs, *args, real=self.jobs.begin, **options):
                    job = real(*args, **options)
                    taken.append(len(job.selected))
                    return job

                def run(tier):
                    try:
                        self.run_due(APPEND, tier)
                    except (ValueError, UpmsError) as ended:
                        self.fail(f"a batch that cannot be built ended the worker's pass: {type(ended).__name__}")
                    return taken[-1]

                with self.subTest(tier=tier, error=error.__name__), patch.object(builder, "seal", seal), \
                        patch.object(self.jobs, "begin", lambda *args, **options: begin(None, *args, **options)):
                    self.check(self.rounds(self.bad, run, tier))

    def test_a_batch_that_ends_its_worker_is_divided_until_the_bad_span_is_alone(self):
        def run(tier):
            client = LocalIndexer(self)
            job = client.call("index_begin", scope=self.scope, mode=APPEND, tier=tier)
            size = sum(end - start for runs in job["span_ranges"].values() for start, end in runs)
            bad = self.bad in job["span_ranges"]
            client.connection.closed() if bad else client.call("index_abort")
            if not bad:
                self.assertIsNotNone(self.run_due(APPEND, tier))
            elif size == 1:
                # Its wait is short at first. It must not end between a look at the next batch and its build.
                self.assertEqual(self.sql("UPDATE serving.index_retry SET retry_at = 'infinity' WHERE revision_id = %s"
                                          " AND retry_at > clock_timestamp() RETURNING attempts", (self.bad,)), [(1,)])
            return size

        self.notes()
        sizes = self.rounds(self.bad, run)
        self.assertEqual((sizes[:2], set(sizes[2:])), ([21, 21], {1}))      # one lost worker says nothing of the input
        self.assertLessEqual(len(sizes), 24)

    def test_a_new_note_goes_ahead_apart_from_a_failed_batch(self):
        """The seek point passes over a span on the retry list, and over no other."""
        self.notes()
        before = self.covered("E1")
        with patch.object(index.Builder, "seal", side_effect=MemoryError):
            self.run_due(APPEND)
        self.sql("UPDATE serving.index_retry SET retry_at = 'infinity' WHERE revision_id <> %s", (self.bad,))
        self.sql("UPDATE serving.index_retry SET retry_at = '-infinity' WHERE revision_id = %s", (self.bad,))
        new = self.store(words(80, 99))
        self.assertIsNotNone(self.run_due(APPEND))
        self.assertEqual(self.covered("E1") - before, {new})            # what failed does not hold up a fresh note
        self.assertIsNotNone(self.run_due(APPEND))
        self.assertEqual(self.covered("E1") - before, {self.bad, new})

    def test_what_failed_follows_the_fresh_notes_and_the_oldest_due_first(self):
        """In a rebuild too, whose first batch has no seek point yet."""
        for tier, builder in (("E1", index.Builder), ("E2", e2.Builder)):
            for mode in (APPEND, REBUILD):
                with self.subTest(tier=tier, mode=mode):
                    self.notes()
                    if mode == REBUILD:
                        self.run_due(APPEND, tier)
                        self.jobs.queue(self.scope, new_id(), tier)
                    with patch.object(builder, "seal", side_effect=MemoryError):
                        self.run_due(mode, tier)
                    order = self.stored[7], self.stored[2], self.stored[11]
                    self.sql("UPDATE serving.index_retry SET retry_at = 'infinity' WHERE tenant_id = %s", (self.tenant,))
                    for number, ref in enumerate(order):
                        self.sql("UPDATE serving.index_retry SET retry_at = '2001-01-01'::timestamptz"
                                 " + %s * interval '1 day' WHERE revision_id = %s", (number, ref))
                    fresh = self.store(words(80, 98))
                    batches = []
                    for _ in range(4):
                        job = self.jobs.begin(self.scope, mode, tier)
                        batches.append({ref for ref, _ in job.selected})
                        self.jobs.publish(job, failed=[(*ref, "index_input") for ref in job.selected])
                        self.sql("UPDATE serving.index_retry SET retry_at = 'infinity' WHERE revision_id = ANY(%s)",
                                 (list(batches[-1]),))
                    self.assertEqual(batches, [{fresh}, *({ref} for ref in order)])


class AgeSweep(LongText):
    """D4 §16: at least 20% sweeps the unprocessed spans by age. The regular lane keeps the fresh notes first."""
    notes = Neighbours.notes

    def test_p77_the_sweep_by_age_reaches_what_is_due_again_beside_new_notes(self):
        for tier, builder in (("E1", index.Builder), ("E2", e2.Builder)):
            for mode in (APPEND, REBUILD):
                with self.subTest(tier=tier, mode=mode):
                    if mode == APPEND:
                        self.notes()
                    else:
                        self.sql("UPDATE serving.index_retry SET retry_at = '-infinity'")
                        self.run_due(APPEND, tier)
                        # The sweep has a rebuild only where parts serve, and none in the present version.
                        self.sql(f"UPDATE canonical.segment SET {VERSION_FIELD[tier]} = 'older' WHERE tier = %s", (tier,))
                    with patch.object(builder, "seal", side_effect=MemoryError):
                        self.run_due(mode, tier)
                    waiting = self.store(words(80, 96))         # there before the text that failed is due again
                    self.sql("UPDATE serving.index_retry SET retry_at = CASE WHEN revision_id = %s THEN statement_timestamp()"
                             " ELSE 'infinity' END", (self.bad,))
                    fresh = [self.store(words(80, 97 + number)) for number in range(2)]
                    turns = []
                    with patch.object(self.jobs, "batch_spans", 1):
                        for sweep in (False, True, True, False):
                            job = self.jobs.begin(self.scope, mode, tier, sweep=sweep)
                            turns += [ref for ref, _ in job.selected]
                            self.jobs.publish(job, failed=[(*ref, "index_input") for ref in job.selected])
                    # The regular lane took the first note, so it is the failed text that has waited longest.
                    self.assertEqual(turns, [waiting, self.bad, *fresh])


class FullMemory(LongText):
    def test_a_batch_whose_body_does_not_fit_fails_and_the_next_has_its_turn(self):
        first, second = (self.store(words(50, seed)) for seed in (1, 2))
        self.jobs.batch_spans = 1
        for tier, builder, error, reason in (("E1", index.Builder, MemoryError, "index_input"),
                                             ("E2", e2.Builder, crypto.LeaseEnded("key_deadline"), "key_deadline")):
            with self.subTest(tier=tier):
                with patch.object(builder, "seal", side_effect=error):
                    try:
                        self.assertIsNone(self.run_due(APPEND, tier))
                    except (MemoryError, UpmsError):
                        self.fail("a batch that does not fit in the memory or its time ended the worker")
                self.assertIn((tier, reason, first), self.waiting())
                self.sql("UPDATE serving.index_retry SET retry_at = 'infinity' WHERE tenant_id = %s", (self.tenant,))
                self.run_due(APPEND, tier)
                self.assertEqual(self.covered(tier), {second})


class Batches(LongText):
    def test_a_batch_is_bounded_by_bytes_and_a_longer_span_is_alone(self):
        self.jobs.batch_bytes = 1000
        for size in (400, 600, 1, 5000, 100, 900):
            self.store(words(size, size))
        for tier in ("E1", "E2"):
            for mode, state in ((APPEND, "published"), (REBUILD, "building")):
                with self.subTest(tier=tier, mode=mode):
                    if mode == REBUILD:
                        self.jobs.queue(self.scope, new_id(), tier)
                    for expected in ([400, 600], [1], [5000]):
                        try:
                            self.run_due(mode, tier)
                        except UpmsError as refused:
                            self.fail(f"no batch for {expected}: {refused.code}")
                        self.assertEqual(self.sizes(tier, state)[-1], expected)
                    self.run_due(mode, tier)
                    self.assertEqual(self.sizes(tier), [[400, 600], [1], [5000], [100, 900]])
                    self.assertEqual(self.sizes(tier, "building"), [])


class Merges(LongText):
    def test_an_exact_merge_keeps_the_byte_bound(self):
        self.jobs.batch_bytes = 1000
        self.jobs.batch_spans = 1
        for size in (500, 500, 5000, 300, 301, 400):
            self.store(words(size, size))
            for tier in ("E1", "E2"):
                self.run_due(APPEND, tier)
        self.jobs.batch_spans = 256
        for tier in ("E1", "E2"):
            with self.subTest(tier=tier):
                for _ in range(2):
                    self.assertIsNotNone(self.builder().build(self.scope, MERGE, tier=tier))
                self.assertEqual(self.sizes(tier), [[500, 500], [5000], [300, 301], [400]])
                with self.assertRaises(UpmsError) as refused:
                    self.builder().build(self.scope, MERGE, tier=tier)
                self.assertEqual(refused.exception.fields.get("reason"), "merge_not_due")


# One pass of the real ``upms-worker --once`` in a process of its own. Its two lanes reach the real daemon
# handlers over inherited socket pairs, since a test host may refuse named sockets.
WORKER = r"""
import os, resource, socket, sys, time
from types import SimpleNamespace
from upms import client, config, index, lexical, worker

path, dsn, room, long, *pairs = sys.argv[1:]

class Given(socket.socket):
    def connect(self, address):
        pass

pairs = iter(pairs)
client.socket = SimpleNamespace(AF_UNIX=socket.AF_UNIX, SOCK_STREAM=socket.SOCK_STREAM,
                                socket=lambda *kind: Given(fileno=int(next(pairs))))
config.Config.worker_conninfo = lambda self: dsn
worker.own_cluster = lambda cfg: None      # the test cluster is not in the data directory
analyze = lexical.analyze_span

def exit_on_a_long_text(span, *rest):
    if span.end - span.start > int(long):
        os._exit(67)
    return analyze(span, *rest)

def stay(span, *rest):
    print("at work", flush=True)
    time.sleep(600)

if int(long):
    lexical.analyze_span = exit_on_a_long_text if int(long) > 0 else stay
if int(room):
    used = int(open("/proc/self/statm").read().split()[0]) * resource.getpagesize()
    resource.setrlimit(resource.RLIMIT_AS, (used + int(room),) * 2)
status = worker.main(["--config", path, "--once"])
print("peak", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, flush=True)
raise SystemExit(status)
"""


class WorkerProcess(LongText):
    def setUp(self):
        super().setUp()
        cfg = self.cfg
        self.path = Path(self.root, "worker.toml")
        self.path.write_bytes(config.render(
            tenant=cfg.tenant, data_dir=cfg.data_dir, socket=cfg.socket, pg_socket_dir=cfg.pg_socket_dir,
            pg_bin=cfg.pg_bin, owner_dir=cfg.owner_dir, service_dir=cfg.service_dir))
        self.path.chmod(0o600)

    def once(self, *, room=0, dies_over=0, timeout=900, at_work=None):
        """One worker process; ``room`` bounds the memory it may add to that of its start. With ``at_work`` its
        first analysis never ends, and that function is called while it holds the keys."""
        pairs = [socket.socketpair() for _ in range(3)]         # two lanes and the revocations
        numbers = [theirs.fileno() for _, theirs in pairs]
        child = subprocess.Popen(
            [sys.executable, "-B", "-W", "ignore", "-c", WORKER, str(self.path), self.worker_dsn, str(room),
             str(-1 if at_work else dies_over), *map(str, numbers)], pass_fds=numbers, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, env={**os.environ, "MALLOC_ARENA_MAX": "1"})
        # A socket pair names the process that made it, which is this one. The product's peer is the worker.
        peer = patch.object(daemon, "peer_credentials", lambda _: daemon.Peer(child.pid, os.geteuid(), os.getegid()))
        peer.start()
        servers = [Thread(target=self.d._serve_socket, args=(ours,)) for ours, _ in pairs]
        for server in servers:
            server.start()
        for _, theirs in pairs:
            theirs.close()
        try:
            if at_work:
                self.assertEqual(child.stdout.readline(), "at work\n")
                at_work(child)
            out, err = child.communicate(timeout=timeout)
        finally:
            child.kill()
            for server in servers:
                server.join(60)                                     # the daemon has noticed that the worker is gone
            peer.stop()
        return child.returncode, out, err

    def exactly_indexed(self, revision, term):
        """The note is served from published postings, not from a scan, and agrees with the reference."""
        snapshot = self.snap({(revision, 0)})
        result = self.jobs.verify_against_reference(snapshot, lexical.Term(term), "en")
        self.assertEqual((result.outcome, result.execution.delta.spans), ("agreement", 0))
        self.assertEqual(set(result.execution.matches), {(revision, 0)})

    def assert_needle(self, revision, text, needle):
        """The one posting of ``needle``: its place among the words and in the bytes of the text."""
        segment, = [part for part in self.catalog() if revision in part.span_ranges]
        snapshot = self.snap()
        body, _, _ = index.body(snapshot.conn, self.tenant, segment)
        key = self.jobs.index_key(snapshot.conn, self.scope, segment.key_version).use(self.jobs.clock)
        postings = index.decode(self.tenant, segment, index.POSTINGS, key, body)
        at = text.index(needle)
        self.assertEqual(postings[analyzer.keyed_term(key, needle).hex()],
                         [[revision, 0, [["word", [text.count(" ", 0, at)], [1], [[at, at + len(needle)]]]]]])
        self.assertEqual(self.sizes("E1").count([len(text)]), self.sizes("E2").count([len(text)]))

    def runs_until(self, revision, runs=12, **options):
        """Worker processes, one after another as a supervisor starts them, until the revision is covered."""
        seen = []
        for _ in range(runs):
            seen.append(self.once(**options))
            if all(revision in self.covered(tier) for tier in ("E1", "E2")):
                return seen
        self.fail(f"the note never had its turn: {[(status, err[-200:]) for status, _, err in seen]}")

    def nothing_waits(self):
        """Workers that survive do what the lost ones left."""
        deadline = monotonic() + 60
        while self.waiting() and monotonic() < deadline:
            self.assertEqual(self.once()[0], 0)
            sleep(0.5)
        self.assertEqual(self.waiting(), [])

    def open_leases(self):
        """The attempts that still hold a leased key, as the store shows them."""
        return {right for right, in self.sql(
            "SELECT right_id FROM canonical.release_right WHERE state IN ('sending', 'uncertain')"
            " AND jsonb_array_length(coalesce(barrier_epochs_at_check #> '{leases,held}', '[]')) > 0")}

    def test_a_worker_that_loses_its_registry_session_stops_at_once_and_its_keys_wait_for_its_exit(self):
        """T16(a) U6 (D4 §5.4, §13.2): it is inside an analysis that never ends, with the keys of its attempt."""
        note = self.store("the quokka crossed the harbour")
        committer, catalog = self.inst.committer, self.catalog()
        release.settle_exited(committer, [self.scope])      # what workers of earlier tests left
        others, mine = self.open_leases(), set()

        def lose(child):
            mine.update(self.open_leases() - others)
            self.assertTrue(mine)
            self.assertFalse(release.settle_exited(committer, [self.scope]), "a key was free while its worker ran")
            # Its registry session is the first that it opened.
            self.assertEqual(self.sql("SELECT pg_terminate_backend(pid, 5000) FROM (SELECT pid FROM pg_stat_activity"
                                      " WHERE usename = 'upms_worker' AND datname = current_database()"
                                      " ORDER BY backend_start LIMIT 1) first"), [(True,)])

        self.assertEqual(self.sql("SELECT pid FROM pg_stat_activity WHERE usename = 'upms_worker'"
                                  " AND datname = current_database()"), [])
        try:
            status, out, err = self.once(at_work=lose, timeout=30)
        except subprocess.TimeoutExpired:
            self.fail("the worker goes on without its registry session")
        self.assertEqual((status, out), (worker.FENCED_EXIT, ""), err)
        self.assertLessEqual(mine, self.open_leases())
        self.assertTrue(release.settle_exited(committer, [self.scope]))
        self.assertFalse(mine & self.open_leases())
        self.assertEqual(self.catalog(), catalog)
        self.runs_until(note)
        self.nothing_waits()

    def test_a_worker_that_lost_its_registry_session_sends_and_stores_nothing_more(self):
        """The same without the watch: at each place where its build would go on by itself."""
        analyze, catalog = lexical.analyze_span, self.catalog()
        for point in ("before the key", "before the staging", "once the staging is admitted", "at the write",
                      "before the publication"):
            with self.subTest(lost=point):
                note = self.store("the quokka crossed the harbour")
                bodies = self.sql("SELECT segment_id FROM serving.e1_body WHERE tenant_id = %s", (self.tenant,))
                guard, asked, indexer = worker.Guard(self.worker_dsn), [], LocalIndexer(self)
                call = indexer.call

                def lose(*_):
                    self.sql("SELECT pg_terminate_backend(%s, 5000)", (guard._conn.info.backend_pid,))
                    asked.clear()
                early = point.endswith("staging")
                hook = lose if point.endswith("publication") else None

                def asking(operation, **args):
                    asked.append(operation)
                    answer = call(operation, **args)
                    if (operation, point) in (("index_begin", "before the key"), ("index_stage", "once the staging is admitted")):
                        lose()                          # what comes next is the request for a key, or the write
                    return answer
                # Exercise the real worker client, with only its socket replaced by the local protocol peer.
                from upms import client, protocol
                transport = client.IndexClient.__new__(client.IndexClient)
                client.Client.__init__(transport, "", b"", b"")
                transport.guard = guard
                transport._sock, peer = socket.socketpair()
                transport._r, transport._w = transport._sock.makefile("rb"), transport._sock.makefile("wb")
                self.addCleanup(transport.close)
                self.addCleanup(peer.close)
                reader = peer.makefile("rb")
                self.addCleanup(reader.close)

                def receive(_):
                    frame = protocol.read_frame(reader, declared_files=True)
                    return {"id": frame["id"], "result": asking(frame["op"], **frame["args"])}

                analysis = (lambda *args: (lose(), analyze(*args))[1]) if early else analyze
                insert = worker.Worker._insert_body

                def inserting(*args):
                    if point == "at the write":         # the last answer was checked before
                        write = worker.Worker._write
                        lost = staticmethod(lambda *a, **o: (lose(), write(*a, **o)))
                        with patch.object(worker.Worker, "_write", lost):
                            return insert(*args)
                    return insert(*args)
                with patch.object(client, "read_frame", receive), patch.object(lexical, "analyze_span", analysis), \
                        patch.object(worker.Worker, "_insert_body", inserting), self.assertRaises(worker.Fenced):
                    worker.Worker(self.tenant, self.worker_dsn, self.inst.store, transport, hook=hook, guard=guard,
                                  admit_staging=True).build(self.scope, APPEND)
                indexer.connection.closed()                         # as when the process has gone
                self.assertEqual(asked, [])                         # no key either
                if not point.endswith("publication"):
                    self.assertEqual(self.sql("SELECT segment_id FROM serving.e1_body WHERE tenant_id = %s",
                                              (self.tenant,)), bodies)
                self.assertEqual(self.catalog(), catalog)
        self.runs_until(note)
        self.nothing_waits()

    def test_a_note_is_indexed_while_a_long_text_ends_its_worker_each_time(self):
        self.nothing_waits()                # what failed in another test was due before this note came
        self.jobs.batch_bytes = 1000
        large = self.store(words(5000))
        note = self.store("the quokka crossed the harbour")
        seen = self.runs_until(note, dies_over=1000)
        # The fresh note goes before the text that failed.
        self.assertEqual([status for status, _, _ in seen], [67, 0], seen)
        self.assertNotIn(large, self.covered("E1"))
        self.exactly_indexed(note, "quokka")
        # Its attempts stay uncertain (D4 §9.2), and it is indexed once a worker survives it.
        for _ in range(12):                 # the text comes again, among what other tests left
            states = self.sql("SELECT p.outcome FROM canonical.processing p JOIN canonical.input_manifest m"
                              " ON m.manifest_id = p.input_manifest_ref WHERE p.processing_kind = 'e1_segment'"
                              " AND m.input_revisions @> %s::jsonb", (json.dumps([{"revision_id": large}]),))
            if len(states) >= 2:
                break
            self.assertIn(self.once(dies_over=1000)[0], (0, 67))
        self.assertEqual({state for state, in states}, {"uncertain"})
        self.assertGreaterEqual(len(states), 2)
        self.nothing_waits()
        self.assertIn(large, self.covered("E1") & self.covered("E2"))

    def test_a_note_is_indexed_while_a_10_MiB_file_does_not_fit_in_the_workers_memory(self):
        large = self.store(words(FILE))
        note = self.store("the quokka crossed the harbour")
        seen = self.runs_until(note, room=64 * MIB)       # in parts it needs less than 192 MiB
        self.assertEqual({status for status, _, _ in seen}, {0}, seen)
        self.assertNotIn(large, self.covered("E1"))
        self.exactly_indexed(note, "quokka")
        self.assertIn(("E1", "index_input", large), self.waiting())

    def whole(self, count):
        """``count`` files of 10 MiB and a note, by one worker process after another, within 2 GiB each."""
        files = []
        for number in range(count):
            half = words(FILE // 2 - 16, number)
            text = half + " needleneedle " + words(FILE - len(half) - 14, number + 10)
            files.append((self.store(text), text))
        note = self.store("the quokka crossed the harbour")
        began = monotonic()
        seen = self.runs_until(note, room=2048 * MIB)
        self.assertEqual({status for status, _, _ in seen}, {0}, seen)
        self.assertEqual(self.waiting(), [])
        print(f"{count} files of 10 MiB: {len(seen)} passes, {monotonic() - began:.0f} s,"
              f" peak {max(int(out.split()[1]) for _, out, _ in seen) / 1024:.0f} MiB", flush=True)
        for revision, text in files:
            self.assertEqual(len(text.encode()), FILE)
            self.assert_needle(revision, text, "needleneedle")
        own = {note, *(revision for revision, _ in files)}
        self.assertEqual(sorted(sorted(own & set(segment.span_ranges)) for segment in self.catalog()
                                if own & set(segment.span_ranges)), sorted([revision] for revision in own))
        self.exactly_indexed(note, "quokka")

    def test_one_10_MiB_file_and_a_note_are_indexed_within_2_GiB(self):
        self.whole(1)

    @unittest.skipUnless(FULL, "set UPMS_LARGE_FULL=1: several minutes")
    def test_two_10_MiB_files_and_a_note_are_indexed_within_2_GiB(self):
        self.whole(2)


@unittest.skipUnless(UNIX and PG_BIN, "needs the real daemon and local PostgreSQL sockets")
class RealWorker(ProcessFixture, unittest.TestCase):
    """The same with the real daemon and ``upms-worker --once``, over their own socket and an unbound
    language identifier."""

    def test_two_10_MiB_files_and_a_note_with_the_real_processes(self):
        root = tempfile.TemporaryDirectory(prefix="ult-")
        self.addCleanup(root.cleanup)
        base = Path(root.name)
        self.path = init(data_dir=str(base / "d"), config_dir=str(base / "c"), runtime_dir=str(base / "r"),
                         pg_bin=PG_BIN, quota_bytes=1 << 30, allocation_bytes=16 << 30)
        self.product_cfg = config.load(self.path)
        self.addCleanup(self.stop)
        self.start()
        with self.client() as client:
            (scope, revision, quota, grant), = self.sql_target(
                "SELECT s.scope_id, c.revision_no, c.quota_bytes, c.default_session_grant FROM canonical.scope s"
                " JOIN canonical.scope_config c ON (c.tenant_id, c.scope_id, c.revision_no)"
                " = (s.tenant_id, s.scope_id, s.config_revision)")
            client.call("set_scope_config", request_id=new_id(), scope_id=scope, expected_revision=revision,
                        eligible_processors=[], quota_bytes=quota, default_session_grant=grant)
            for number in range(2):
                reply = client.call("capture_direct", request_id=new_id(), file_type="text",
                                    file_bytes=base64.b64encode(words(FILE, number).encode()).decode())
                self.assertEqual(reply["outcome"], "committed")
            note = client.call("capture_direct", request_id=new_id(), text="the quokka crossed the harbour")
        limited = ("import resource, sys; resource.setrlimit(resource.RLIMIT_AS, (4 << 30,) * 2);"
                   " from upms import worker; raise SystemExit(worker.main(sys.argv[1:]))")
        published = "SELECT tier, count(*) FROM canonical.segment WHERE state = 'published' GROUP BY tier ORDER BY tier"
        for _ in range(12):
            if self.sql_target(published) == [("E1", 3), ("E2", 3)]:
                break
            done = subprocess.run([sys.executable, "-c", limited, "--config", str(self.path), "--once"],
                                  env={**self.child_env(), "MALLOC_ARENA_MAX": "1"}, capture_output=True, timeout=900)
            # On a busy host a batch can reach the end of its lease; the next process takes the text up again.
            self.assertIn(done.returncode, (0, worker.DEADLINE_EXIT), done.stderr[-500:])
        self.assertEqual(self.sql_target(published), [("E1", 3), ("E2", 3)])
        with self.client() as client:
            answer = released(client, client.call("search", query_text="quokka", consequence_class="explanation"))
        self.assertEqual(answer["groups"]["exact"], [note["result"]["revision_id"]])
