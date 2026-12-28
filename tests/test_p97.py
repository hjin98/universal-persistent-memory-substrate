"""D-246 witnesses and CH conformance cases from the ratified text."""
import json
from dataclasses import replace
import random
from time import perf_counter_ns
import unittest
import unicodedata

import regex
from types import SimpleNamespace
from unittest.mock import patch

from upms import authz, borders, capture, discover, eq, index, lang, lexical, reads, referents, search, restore, tokens
from upms.errors import UpmsError
from upms.ids import new_id
from . import test_increment16c8a_db


PASSAGE = ("Words that must occur together, and NOT, are checked in one passage at a time. "
           "A new language or script starts a new passage. So a note can hold all the words "
           "and be missed, or hold x and be returned for NOT x.")
ABSENCE_HINT = ("The plan may miss lookalikes, parts of names or intended words written together. "
                "Try the intended words separately.")


class Rules(unittest.TestCase):
    def test_F_CH_03_names_and_identifiers_beside_punctuation(self):
        ident = new_id()
        caller = authz.Caller("owner", None)
        for spelling, alias in (("金丝雀计划？", ("金丝雀计划",)), ("「金丝雀计划」", ("金丝雀计划",)),
                                 ('"Canary plan"', ("canary", "plan")),
                                 ("第２期計画", ("第2期計画",)), ("한글", ("한글",))):
            with self.subTest(spelling=spelling):
                request = search.check({"query_text": spelling}, SimpleNamespace(count=len))
                compiled = search.compile_request(request, caller, {alias: ident})
                self.assertEqual(compiled.identifiers, [ident])
        for spelling in (ident + "。", ident + "？", f"（{ident}）", f"[{ident}]"):
            with self.subTest(spelling=spelling):
                request = search.check({"query_text": spelling}, SimpleNamespace(count=len))
                self.assertEqual(search._literal_identifiers(request), {ident})
                self.assertEqual(search.compile_request(request, caller, resolved_ids={ident}).identifiers, [ident])
        self.assertEqual(capture.mention_words("「第２期計画」"), ("第2期計画",))

    def test_F_CH_04_excerpt_keeps_the_late_match(self):
        for pre in ("议程讨论" * 20, "请在 15 " + "议程讨论" * 20):
            with self.subTest(pre=pre[:8]):
                body = (pre + "支付网关已经延期" + "议程讨论" * 20).encode()
                start = len(pre.encode())
                end = start + len("支付网关".encode())
                span = lexical.Span("r", 0, 1, "p", 0, len(body), "zh", "Hans")
                hit = search.Hit("r", "s", {span.ref: [{"member": "query_text", "match_ranges": [(start, end)]}]})
                outcome = search.Outcome(1, ["s"], spans={span.ref: span})
                texts, ranges = search._page_texts(None, SimpleNamespace(read=lambda *_: body), outcome,
                                                   [hit], [], SimpleNamespace(count=len))
                self.assertIn("支付网关", texts["r"])
                _, lo, hi = ranges["r"]
                self.assertEqual(texts["r"].encode(), body[lo:hi])
                self.assertLessEqual(len(texts["r"]), 40)

    def test_W_109_language_ranges_and_intersection(self):
        tags = ("zh", "zh-Hans", "zh-Hant", "en", "und", "zhx")
        spans = [lexical.Span("r", n, 1, "p", n, n + 1, tag, None) for n, tag in enumerate(tags)]
        meta = {"r": {"kind": "note"}}
        for tag, wanted in (("ZH", tags[:3]), ("zh-hans", ("zh-Hans",)), ("z", ()), ("und", ("und",))):
            with self.subTest(tag=tag):
                found = search._filter_spans(None, None, spans, {"languages": [tag]}, meta=meta)
                self.assertEqual(tuple(s.language for s in found), wanted)
        broad, narrow = {"languages": ["zh", "en"]}, {"languages": ["ZH-HANS", "und"]}
        for a, b in ((broad, narrow), (narrow, broad)):
            self.assertEqual(discover.merge(a, b), {"languages": ["zh-hans"]})

    def test_W_109_full_width_formula_signs_and_positions(self):
        for wide, ascii_ in (("（部署 OR 回滚） AND 数据库", "(部署 OR 回滚) AND 数据库"),
                             ("＂a b＂", '"a b"'), ("path：src/a.py", "path:src/a.py")):
            with self.subTest(wide=wide):
                try:
                    parsed = search.parse_formula(wide)
                except UpmsError as error:
                    self.fail(f"valid width variant was refused: {error.fields}")
                self.assertEqual(parsed, search.parse_formula(ascii_))
        self.assertEqual(search._structural_atom("path：src/a.py", None), eq.Structural("path", "src/a.py"))
        for expr, value in (('"a＂b"', "a＂b"), ('＂a"b＂', 'a"b'), ('"「a」 “b”"', "「a」 “b”")):
            try:
                parsed = search.parse_formula(expr)
            except UpmsError as error:
                self.fail(f"the opening quote must also close the phrase: {error.fields}")
            self.assertEqual(parsed, lexical.Phrase(value))
        self.assertEqual(search.parse_formula("函数：x"), lexical.Term("函数：x"))
        for expr, position in (("“a b”", 0), ("「a」", 0), ("a😀“b”", 2), ("e\u0301「a」", 2)):
            with self.subTest(expr=expr), self.assertRaises(UpmsError) as caught:
                search.parse_formula(expr)
            self.assertEqual(caught.exception.fields, {"reason": "quotation_mark", "position": position})

    def test_V_10_sentence_stops_and_reference_values(self):
        value = "Moved docs/v1.2/notes.txt to https://wiki.example.org/a.html?lang=en!draft. Restart is not needed."
        _, sentences = lang._undivided(value)
        cut = value.index("Restart")
        self.assertEqual(sorted(sentences), [(0, cut), (cut, len(value))])
        found = {(f.kind, f.value) for f in eq.extract(value.encode(), ("witness", 0))}
        self.assertIn(("path", "docs/v1.2/notes.txt"), found)
        self.assertIn(("url", "https://wiki.example.org/a.html?lang=en!draft"), found)
        self.assertNotIn("I-12/v2 ", lang.version())


class Serving(test_increment16c8a_db.FragmentCase):
    def answer(self, **args):
        envelope, result, text = self.search(**args)
        self.assertIsNone(envelope["error"], envelope)
        return result, text

    def test_W_107_passage_notice_only_for_admitted_multiple_spans(self):
        note = self.put("Dockerコンテナの移行", (("Docker", "en", "Latn"), ("コンテナ", "ja", "Kana"),
                                                     ("の移行", "ja", "Hira")))
        for tier in ("E1", "E2", "A"):
            self.build(tier=tier)
        single = self.put("A standalone English passage.")
        for formula, expected in (("Docker AND コンテナ", False), ("NOT Docker", True)):
            with self.subTest(formula=formula), self.only(note, single):
                result, text = self.answer(query_text=formula, routes={"lexical": formula})
                self.assertEqual(note in result["groups"]["exact"], expected)
                self.assertIn(PASSAGE, result["plan"].values())
                self.assertIn(PASSAGE, text)
        for options in ({"query_text": "Docker"},
                        {"query_text": "NOT Docker", "routes": {"lexical": "NOT Docker"}, "filters": {"languages": ["en"]}}):
            with self.only(note, single):
                result, text = self.answer(**options)
            self.assertNotIn(PASSAGE, result["plan"].values())
            self.assertNotIn(PASSAGE, text)
        self.embargo(note)
        with self.only(note, single):
            result, text = self.answer(query_text="NOT Docker", routes={"lexical": "NOT Docker"})
        self.assertNotIn(PASSAGE, result["plan"].values())
        self.assertNotIn(PASSAGE, text)

    def test_W_95_absence_hint_in_both_outputs_only_with_absence(self):
        self.put("This setup requires JAVA_HOME and several other environment variables.")
        for tier in ("E1", "E2", "A"):
            self.build(tier=tier)
        result, text = self.answer(query_text="HOME")
        self.assertIsNotNone(result["absence"])
        self.assertIn(ABSENCE_HINT, result.values())
        self.assertIn(ABSENCE_HINT, text)
        self.assertEqual(result.get("checkpoint_absence_note"), "Reference lists of checkpoints are not searched.")
        self.assertIn(result["checkpoint_absence_note"], text)
        result, text = self.answer(query_text="JAVA_HOME")
        self.assertIsNone(result["absence"])
        self.assertNotIn(ABSENCE_HINT, result.values())
        self.assertNotIn(ABSENCE_HINT, text)
        self.assertNotIn("checkpoint_absence_note", result)

    def test_W_95_lookalikes_and_joined_words_in_delta_and_built_tiers(self):
        self.put("A baseline with a completed embedding and lexical index.")
        for tier in ("E1", "E2", "A"):
            self.build(tier=tier)
        cases = (("数\ufe00据库", "数据", True), ("数\u200b据库", "数据", True), ("⽤户", "用户", True),
                 ("部署 与 回滚 的 计划", "部署回滚计划", True), ("数据库", "数据", False), ("用户", "用户", False),
                 ("部署 与 回滚 的 计划", "部署 回滚 计划", False), ("部署 与 回滚 的 计划", "部", False))
        fixtures = [(self.put(body, ((body, "zh", "Hani"),)), query, absent) for body, query, absent in cases]
        for phase in ("delta", "segment"):
            for ref, query, absent in fixtures:
                with self.subTest(query=query, absent=absent, phase=phase), self.only(ref):
                    got, shown = self.answer(query_text=query)
                    self.assertEqual(got["absence"] is not None, absent)
                    self.assertEqual(got.get("absence_hint"), ABSENCE_HINT if absent else None)
                    self.assertEqual(ABSENCE_HINT in shown, absent)
                    if query == "部":
                        self.assertEqual(got["coverage"]["execution"]["total"]["status"], "unknown")
                    elif not absent:
                        self.assertIn(ref, got["groups"]["exact"])
            if phase == "delta":
                for tier in ("E1", "E2", "A"):
                    self.build(tier=tier)

    def test_W_109_served_discover_ranges_and_narrowings(self):
        term = "zirconium"
        tags = ("zh", "zh-Hans", "zh-Hant", "en", "und")
        revision = {}
        for tag in tags:
            body = f"{term} {tag} marker"
            revision[tag] = self.put(body, ((body, tag, "Latn"),))
        mixed = self.put(term + " 混合例", ((term + " ", "en", "Latn"), ("混合例", "zh-Hans", "Hans")))
        self.build(tier="E1")

        def root(tag):
            out = self.send(self.mcp, "discover", filters={"languages": [tag], "kinds": ["event"]})
            return json.loads(out["result"])

        def count(data):
            return sum(cell["count"]["value"] for cell in data["counts"] if cell["kind"] == "event")

        # No other case uses these language tags in this class before this method.
        self.assertEqual((count(root("zh")), count(root("z"))), (4, 0))
        for left, right, unexplored in (("ZH", "zh-hans", 1), ("zh-hans", "ZH", 0)):
            with self.subTest(left=left, right=right):
                result, _ = self.answer(query_text=term, filters={"languages": [right]}, refines_plan=root(left)["plan_ref"])
                self.assertEqual(result["groups"]["exact"], [revision["zh-Hans"]])
                self.assertNotIn(mixed, result["groups"]["exact"])
                self.assertEqual(result["coverage"]["execution"]["unexplored"]["cells_total"], unexplored)

    def test_V_10_new_capture_records_the_path_and_url(self):
        text = "Moved docs/v1.2/notes.txt to https://wiki.example.org/a.html?lang=en!draft. Restart is not needed."
        old_version = lang.version().replace("I-12/v3", "I-12/v2")
        with patch.object(capture, "DETECTOR_VERSION", old_version):
            old = self.put(text, (("Moved docs/v1.", "en", "Latn"), (text[len("Moved docs/v1."):], "en", "Latn")))
        self.assertEqual(self.sql("SELECT program_version FROM canonical.processing "
                                  "WHERE output_ref=%s AND processing_kind='language_tags'", (old,)), [(old_version,)])

        def spans(ref):
            return self.sql("SELECT byte_start, byte_end, language, analysis_generation FROM canonical.span"
                            " WHERE revision_id=%s ORDER BY span_no", (ref,))

        previous = spans(old)
        new = self.capture_text(text)
        self.assertIn(tuple((start, end) for start, end, *_ in spans(new)),
                      (((0, len(text)),), ((0, text.index("Restart")), (text.index("Restart"), len(text)))))
        self.build(tier="E2")
        with self.only(new):
            for atom in ("path:docs/v1.2/notes.txt", "url:https://wiki.example.org/a.html?lang=en!draft"):
                result, _ = self.answer(query_text=atom, routes={"structural": [atom]})
                self.assertEqual(result["groups"]["exact"], [new])
        self.assertEqual(spans(old), previous)

    def test_W_56_outer_underscore_in_delta_and_tiers(self):
        self.put("The deployment is complete.")
        for tier in ("E1", "E2", "A"):
            self.build(tier=tier)
        examples = (("请检查 id_用户 的值", "_用户"), ("请检查 变量__名 的值", "变量_"),
                    ("变量_数据库 已改名", "_数据"), ("请检查 id＿用户 的值", "_用户"),
                    ("请核查 id_用户 的权限", "＿用户"), ("用户名称 2026 已经改名", "_用户"))
        notes = {}
        for tag in ("zh-Hans", "zh"):
            for body, atom in examples:
                revision = self.put(body, ((body, "zh", "Hani"),))
                if tag == "zh-Hans":
                    self.assertIsNone(self.mutate("correct", revision, conn=self.owner,
                                                  language_tag={"span": 0, "tag": tag})["error"])
                notes[tag, body, atom] = revision
        for place in ("delta", "segment"):
            for key, revision in notes.items():
                tag, body, atom = key
                with self.subTest(place=place, tag=tag, atom=atom, body=body):
                    self.assertEqual(self.ask(f'"{atom}"', revision), ({revision}, False, set(), "exact"))
                    self.assertEqual(self.ask(f'NOT "{atom}"', revision), (set(), True, set(), "exact"))
                    if body.startswith("用户名称"):
                        for other in ("_回滚", "2026_"):
                            self.assertEqual(self.ask(f'"{other}"', revision), (set(), True, set(), "exact"))
            if place == "delta":
                for tier in ("E1", "E2", "A"):
                    self.build(tier=tier)

    def test_W_110_T147_crossing_does_not_claim_exact_zero(self):
        self.put("A reference world with stable searchable content.")
        self.build(tier="E1")
        text = "Dockerコンテナの移行"
        note = self.put(text, (("Docker", "en", "Latn"), ("コンテナ", "ja", "Kana"), ("の移行", "ja", "Hira")))
        for phase in ("delta", "segment"):
            for formula in ('"コンテナの移行"', "コンテナの移行", 'NOT "コンテナの移行"'):
                with self.subTest(phase=phase, formula=formula):
                    got, shown = self.answer(query_text=formula, routes={"lexical": formula})
                    self.assertEqual(got["coverage"]["execution"]["total"]["status"], "unknown")
                    self.assertIsNone(got["absence"])
                    self.assertIn("Some phrases or references can be missed", shown)
                    if formula.startswith("NOT"):
                        # The Docker passage may still satisfy NOT by itself once the sign is available.
                        selected = [item["selected_span"]["span"] for item in got["items"]
                                    if item["revision_ref"] == note and "proposal_ref" not in item]
                        self.assertEqual(selected, [] if phase == "delta" else [[note, 0]])
                    else:
                        self.assertNotIn(note, got["groups"]["exact"])
            if phase == "delta":
                self.build(tier="E1")

    def test_W_110_only_a_complete_run_can_exclude(self):
        text = "Lionコンテナの移行"
        spans = (("Lion", "en", "Latn"), ("コンテナ", "ja", "Kana"), ("の移行", "ja", "Hira"))
        revision = self.put(text, spans)
        self.build(tier="E1")
        absent = '"zulu zebra"'

        def run(filters=None):
            options = {} if filters is None else {"filters": filters}
            data, shown = self.answer(query_text=absent, routes={"lexical": absent}, **options)
            return data["coverage"]["execution"], data["coverage"]["processing"], shown

        with self.only(revision):
            execution, processing, shown = run()
            self.assertEqual(execution["total"], {"value": 0, "unit": "item", "status": "exact"})
            self.assertNotIn("border_note", processing)
            execution, processing, shown = run({"languages": ["ja"]})
            self.assertEqual(execution["total"]["status"], "unknown")
            self.assertIn("border_note", processing)
            self.assertIn("Some phrases or references can be missed", shown)
            self.corrected(revision, "de")
            self.assertEqual(run()[0]["total"]["status"], "unknown")

    def test_W_110_encrypted_entry_binding_and_legacy(self):
        revision = self.put("the forest", (("the ", "en", "Latn"), ("forest", "en", "Latn")))
        self.build(tier="E1")
        with reads.read_snapshot(self.core_dsn) as conn, self.inst.committer.reading({self.scope}):
            segment, = index.published(conn, self.tenant, self.scope)
            stats_sealed = index.body(conn, self.tenant, segment)[2]
            key = self.jobs.index_key(conn, self.scope, segment.key_version).use(self.jobs.clock)
            stats = index.decode(self.tenant, segment, index.STATISTICS, key, stats_sealed)
            self.assertNotIn(b"forest", stats_sealed)
            self.assertEqual(stats["border_comparison"], borders.IDENTITY)
            end, sealed = stats["borders"][revision]["0"]
            self.assertEqual(end, 1)
            sign = index.decode(self.tenant, segment, index._border_purpose(revision, 0, 1), key, bytes.fromhex(sealed))
            self.assertEqual(sign, [["the", True, "fore"]])
            stats["border_comparison"] = ["old comparison"]
            old = index.encode(self.tenant, segment, index.STATISTICS, key, stats)
            del sign, key
        self.sql("UPDATE serving.e1_body SET statistics=%s WHERE segment_id=%s", (old, segment.identity))
        self.sql("UPDATE canonical.segment SET stats_ref=%s WHERE segment_id=%s", (index.digest(old), segment.identity))
        with self.only(revision):
            legacy, _ = self.answer(query_text="wolfram")
        self.assertEqual(legacy["coverage"]["execution"]["total"]["status"], "unknown")
        self.sql("UPDATE serving.e1_body SET statistics = %s WHERE segment_id=%s",
                 (b"damaged entry container", segment.identity))
        # A damaged entry alongside a completed within-span negative check cannot make it exact.
        with self.only(revision):
            result, _ = self.answer(query_text="wolfram")
        self.assertEqual(result["coverage"]["execution"]["total"]["status"], "unknown")
        self.assertEqual(result["coverage"]["processing"].get("border_note"), borders.NOTICE)

    def test_W_110_a_run_split_over_two_segment_descriptors_stays_possible(self):
        revision = self.put("the forest", (("the ", "en", "Latn"), ("forest", "en", "Latn")))
        self.build(tier="E1")
        snapshot = self.snap({(revision, 0), (revision, 1)})
        segment, = snapshot.segments

        def candidates():
            with self.inst.committer.reading({self.scope}):
                return snapshot.border_candidates(snapshot.spans, {"wolfram"}, index_key=self.jobs.index_key,
                                                  clock=self.jobs.clock, stop=None)

        self.assertEqual(candidates(), {})
        first, second = (replace(segment, span_ranges={revision: [[0, 1]]}),
                         replace(segment, identity=new_id(), span_ranges={revision: [[1, 2]]}))
        snapshot.segments = (first, second)
        self.assertEqual(candidates(), {(revision, 0): {"wolfram"}, (revision, 1): {"wolfram"}})
        snapshot.segments = (first,)
        self.assertEqual(candidates(), {(revision, 0): {"wolfram"}, (revision, 1): {"wolfram"}})

    def test_W_110_unfinished_exact_candidate_adds_the_hint(self):
        self.put("A seed with built lexical coverage.")
        self.build(tier="E1")
        revision = self.put("the forest", (("the ", "en", "Latn"), ("forest", "en", "Latn")))
        snapshot = self.snap({(revision, 0), (revision, 1)})
        compiled = search.Compiled([search.Member("formula", "lexical", lexical.Term("wolfram"))], [], [], [])
        outcome = search.Outcome(snapshot.position, [self.scope])
        proposed = [(0.0, SimpleNamespace(revision=revision, rendering=None))]
        with self.inst.committer.reading({self.scope}):
            matched, unknown, reasons = search._exact_elsewhere(
                {self.scope: snapshot}, {self.scope: snapshot.spans}, self.jobs, compiled, {}, proposed, outcome, None)
        self.assertEqual((matched, unknown, reasons), (set(), {revision}, {"span_border"}))
        self.assertTrue(outcome.border_notice)

    def test_W_110_border_work_is_charged_to_the_search_cap(self):
        note = self.put("the forest", (("the ", "en", "Latn"), ("forest", "en", "Latn")))
        self.build(tier="E1")
        snapshot = self.snap({(note, 0), (note, 1)})
        snapshot.border_remaining = lambda: 0
        with self.inst.committer.reading({self.scope}):
            result = self.jobs.evaluate(snapshot, snapshot.compile(lexical.Term("wolfram"), "und"))
        self.assertEqual(result.unavailable, "work_budget")
        self.assertFalse(result.absence)

    def test_W_110_physical_purge_removes_border_entry(self):
        gone = self.put("Gone forest", (("Gone ", "en", "Latn"), ("forest", "en", "Latn")))
        self.put("Keep cedar", (("Keep ", "en", "Latn"), ("cedar", "en", "Latn")))
        self.build(tier="E1")
        with reads.read_snapshot(self.core_dsn) as conn, self.inst.committer.reading({self.scope}):
            before, = index.published(conn, self.tenant, self.scope)
            key = self.jobs.index_key(conn, self.scope, before.key_version).use(self.jobs.clock)
            stats = index.decode(self.tenant, before, index.STATISTICS, key, index.body(conn, self.tenant, before)[2])
            self.assertIn(gone, stats["borders"])
            del key
        self.finish_purge(self.drop([gone])["deletion_id"])
        self.assertFalse(self.sql("SELECT 1 FROM serving.e1_body WHERE segment_id=%s", (before.identity,)))
        self.assertFalse(self.sql("SELECT 1 FROM canonical.event WHERE revision_id=%s", (gone,)))
        with reads.read_snapshot(self.core_dsn) as conn, self.inst.committer.reading({self.scope}):
            for segment in index.published(conn, self.tenant, self.scope):
                key = self.jobs.index_key(conn, self.scope, segment.key_version).use(self.jobs.clock)
                stats = index.decode(self.tenant, segment, index.STATISTICS, key,
                                     index.body(conn, self.tenant, segment)[2])
                self.assertNotIn(gone, stats.get("borders", {}))
                del key

    def test_W_110_repeated_redaction_does_not_admit_an_old_gap(self):
        raw = "bobcatX dog"
        original = self.put(raw, (("bobcatX", "en", "Latn"), (" dog", "en", "Latn")))
        self.build(tier="E1")
        start, = self.sql("SELECT segment_id FROM serving.e1_body WHERE scope_id=%s", (self.scope,))[0]
        first = self.applied("redact", original, conn=self.owner, remove_spans=[{"byte_start": 6, "byte_end": 7}])
        second = self.applied("redact", first["revision_id"], conn=self.owner,
                              remove_spans=[{"byte_start": 0, "byte_end": 3}])
        latest = second["revision_id"]
        offsets, = self.sql("SELECT redaction_offsets FROM canonical.event WHERE revision_id=%s", (latest,))[0]
        self.assertEqual(offsets, {"offsets": [[0, 7, 3]], "gaps": [3]})
        self.build(tier="E1")
        self.assertEqual(self.sql("SELECT 1 FROM serving.e1_body WHERE segment_id=%s", (start,)), [])
        with self.only(latest):
            got, shown = self.answer(query_text="cat dog", routes={"lexical": '"cat dog"'})
        self.assertEqual(got["coverage"]["execution"]["total"], {"value": 0, "unit": "item", "status": "exact"})
        self.assertNotIn("Some phrases or references can be missed", shown)

    def test_W_110_references_keep_outer_punctuation_in_both_polarities(self):
        revision = self.put("Ticket #42", (("Ticket #", "en", "Latn"), ("42", "en", "Latn")))
        for tier in ("E1", "E2"):
            self.build(tier=tier)
        with self.only(revision):
            for formula in ("issue:#42", "NOT issue:#42"):
                result, shown = self.answer(query_text=formula, routes={"lexical": formula})
                self.assertEqual(result["groups"]["exact"], [])
                self.assertEqual(result["coverage"]["execution"]["total"]["status"], "unknown")
                self.assertIn("Some phrases or references can be missed", shown)
        recorded = self.put("A ticket #42 was recorded")
        self.build(tier="E2")
        with self.only(recorded):
            result, _ = self.answer(query_text="issue:#42", routes={"lexical": "issue:#42"})
            self.assertEqual(result["groups"]["exact"], [recorded])
        both = self.put("Ticket #42 and #42", (("Ticket #42 and #", "en", "Latn"), ("42", "en", "Latn")))
        for tier in ("E1", "E2"):
            self.build(tier=tier)
        with self.only(both):
            result, _ = self.answer(query_text="issue:#42", routes={"lexical": "issue:#42"})
            self.assertEqual(result["groups"]["exact"], [both])
            self.assertEqual(result["coverage"]["execution"]["total"]["status"], "unknown")
            result, _ = self.answer(query_text="NOT issue:#42", routes={"lexical": "NOT issue:#42"})
            self.assertEqual(result["groups"]["exact"], [])
            self.assertEqual(result["coverage"]["execution"]["total"]["status"], "unknown")

    def test_W_110_T167_hidden_borders_leave_visible_answer_equal(self):
        first = self.put("A cedar marker stands here.", (("A cedar marker ", "en", "Latn"),
                                                        ("stands here.", "en", "Latn")))
        second = self.put("A cedar marker stands there.")
        self.build(tier="E1")

        def answer():
            with patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0)):
                answer, shown = self.answer(query_text="cedar", page_size=1)
            self.assertEqual(answer["coverage"]["execution"]["total"]["status"], "exact")
            self.assertNotIn("border_note", answer["coverage"]["processing"])
            self.assertEqual(answer["plan"].get("timing"), None)
            self.assertNotIn("Some phrases or references can be missed", shown)
            return {key: answer[key] for key in ("groups", "absence", "coverage", "budget")}

        observed_at, = self.sql("SELECT statement_timestamp()")[0]
        waiting = search._waiting_scope

        def same_time(conn, tenant, scope, spans, version, evaluated_at, deadline, **kwargs):
            return waiting(conn, tenant, scope, spans, version, observed_at, deadline, **kwargs)

        with patch.object(search, "_waiting_scope", same_time):
            clean = answer()
            hidden = self.put("A cedar crossing", (("A ce", "en", "Latn"), ("dar crossing", "en", "Latn")))
            self.embargo(hidden)
            self.build(tier="E1")
            with patch.object(index, "decode", wraps=index.decode) as opened:
                self.assertEqual(answer(), clean)
            border_fields = [call.args[2] for call in opened.call_args_list if call.args[2].startswith("border/")]
            self.assertTrue(any(first in purpose for purpose in border_fields))
            self.assertTrue(all(hidden not in purpose for purpose in border_fields))
        self.assertIn(clean["groups"]["exact"][0], (first, second))
        native = authz.readable_revisions
        now = [0.0]

        def cutoff(conn, caller, revisions, *args, **kwargs):
            admitted = native(conn, caller, revisions, *args, **kwargs)
            if hidden in revisions:
                self.assertNotIn(hidden, admitted)
                now[0] = search.WORK_BUDGET * 2
            return admitted

        with (patch.object(search, "time", SimpleNamespace(monotonic=lambda: now[0])),
              patch.object(authz, "readable_revisions", side_effect=cutoff),
              patch.object(search, "_query_vector", return_value=(None, "embedding_model", 0))):
            t0 = perf_counter_ns()
            envelope, result, rendered = self.search(query_text="cedar", page_size=1)
            elapsed_ms = (perf_counter_ns() - t0) / 1e6
        self.assertEqual(envelope["status"], "budget_limited")
        self.assertIn("work_budget", result["coverage"]["execution"]["events"])
        self.assertEqual(result["coverage"]["scope_note"], clean["coverage"]["scope_note"])
        self.assertNotIn("border_note", result["coverage"]["processing"])
        self.assertNotIn(hidden, json.dumps(result))
        self.assertNotIn(hidden, rendered)
        print(f"W-110/T167 injected eligibility cutoff: elapsed_ms={elapsed_ms:.3f}, "
              f"simulated_seconds={now[0]:g}, status={envelope['status']}", flush=True)

    def test_F_CH_03_legacy_and_normalized_declared_mentions_through_search(self):
        target = self.put("The release checklist is complete.")
        result = self.ok(self.mcp, "save_note", request_id=new_id(), text="Names for the release checklist.",
                         declarations=[{"kind": "referent", "mention": "金丝雀计划", "referent_ref": target},
                                       {"kind": "referent", "mention": "한글", "referent_ref": target}])
        declaring = self.envelope(result)["result"]["revision_id"]
        self.store_legacy_mentions(declaring)
        self.assertIn(target, self.answer(query_text="「金丝雀计划」")[0]["groups"]["exact"])
        with self.inst.committer.reading({self.scope}):
            self.assertIsNotNone(referents.backfill(self.inst.committer))
        self.assertIn(target, self.answer(query_text="한글？")[0]["groups"]["exact"])
        self.assertIn(target, self.answer(query_text=f"（{target}）")[0]["groups"]["exact"])

    def store_legacy_mentions(self, revision):
        key = self.inst.committer.content_key()
        for no, words in enumerate((("金丝雀计划",), ("한글",))):
            self.sql("UPDATE canonical.declaration SET mention_key=%s WHERE revision_id=%s AND declaration_no=%s",
                     (capture.mention_digest(key, words, legacy=True), revision, no))

    def test_W_109_earlier_compiler_is_refused_and_reissue_is_current(self):
        self.put("A cedar clue in the first note")
        self.put("Another cedar clue in the second note")
        self.build(tier="E1")
        with patch.object(search, "COMPILER_VERSION", "4"):
            old, _ = self.answer(query_text="cedar", page_size=1)
        self.assertIsNotNone(old["continuation_token"])
        refused = self.refusal(continuation_token=old["continuation_token"])
        self.assertEqual(refused, {"error": "position_unsatisfied", "reason": "compiler_changed"})
        fresh, _ = self.answer(plan_ref=old["plan_ref"])
        self.assertEqual(fresh["projection_versions"]["compiler"], search.COMPILER_VERSION)


    def test_W_109_old_discover_continuation_and_reissue(self):
        self.put("A cedar clue for discover.")
        with patch.object(search, "COMPILER_VERSION", "4"):
            old = json.loads(self.send(self.mcp, "discover")["result"])
        fields, = self.sql("SELECT fields FROM canonical.plan WHERE plan_id=%s", (old["plan_ref"],))[0]
        continuation = tokens.issue(
            self.inst.server_key, kind="continuation", tenant=self.tenant, principal=fields["principal"],
            bind=fields["session"], scopes=fields["scopes"], position=fields["snapshot_position"],
            extra={"op": "discover", "o": 0, "p": old["plan_ref"]})
        reply = self.send(self.mcp, "discover", continuation_token=continuation)
        self.assertEqual(self.envelope(reply)["error"], {"error": "position_unsatisfied", "reason": "compiler_changed"})
        current = json.loads(self.send(self.mcp, "discover", plan_ref=old["plan_ref"])["result"])
        version, = self.sql("SELECT compiler_version FROM canonical.plan WHERE plan_id=%s", (current["plan_ref"],))[0]
        self.assertEqual(version, search.COMPILER_VERSION)

    def test_W_109_reissued_formula_keeps_original_refusal_position(self):
        with (patch.object(search, "COMPILER_VERSION", "4"),
              patch.object(search, "parse_formula", return_value=lexical.Term("cedar"))):
            old, _ = self.answer(query_text="cedar", routes={"lexical": "e\u0301“cedar”"})
        self.assertEqual(self.refusal(plan_ref=old["plan_ref"]),
                         {"error": "plan_invalid", "reason": "quotation_mark", "position": 2})


class BorderOracle(unittest.TestCase):
    @staticmethod
    def normalized(text):
        # The comparison in §9.1, with independently built source intervals.
        # These fixtures use no half-width kana. The width map includes ASCII and U+3000.
        cooked = []
        cursor = 0
        for cluster in regex.findall(r"\X", text):
            end = cursor + len(cluster.encode())
            raw = unicodedata.normalize("NFC", cluster).casefold()
            raw = "".join(" " if c == "\u3000" else chr(ord(c) - 65248) if "！" <= c <= "～" else c
                          for c in raw)
            for c in unicodedata.normalize("NFC", raw).casefold():
                if regex.fullmatch(r"\p{White_Space}", c):
                    if cooked and cooked[-1][0] == " ":
                        cooked[-1] = (" ", cooked[-1][1], end)
                        continue
                    c = " "
                cooked.append((c, cursor, end))
            cursor = end
        return cooked

    def test_W_110_T147_signs_cover_independent_random_crossings(self):
        seed = 970110
        random_ = random.Random(seed)
        alphabet = list("ab猫\u0301\u0308한🇦🇧🇨🇩🇪🇫🧑💻\u200d Ａ\u001c\u2005\u0085\u202f")
        selection = random.Random(seed + 1)
        count = 0
        for _ in range(10000):
            text = "".join(random_.choices(alphabet, k=random_.randint(3, 12)))
            cut_points = sorted(random_.sample(range(1, len(text)), random_.randint(1, len(text) - 1)))
            cuts = [len(text[:at].encode()) for at in cut_points]
            signs = borders.signs(text.encode(), cuts)
            bounds = [0, *cuts, len(text.encode())]
            kept = [n for n in range(len(bounds) - 1) if selection.randrange(4)]
            spans = [lexical.Span("r", n, 1, "p", bounds[n], bounds[n + 1], "und", None) for n in kept]
            adjacent = {bounds[n] for n in kept if n - 1 in kept}
            self.assertEqual({s.end for run in borders.runs(spans, ()) for s in run[:-1]}, adjacent)
            for left, right in ((0, len(text)), sorted(random_.sample(range(len(text) + 1), 2))):
                query = "".join(c for c, *_ in self.normalized(text[left:right])).strip(" ")
                if not query:
                    continue
                normalized = self.normalized(text)
                full = "".join(c for c, *_ in normalized)
                for at in range(len(normalized)):
                    if not full.startswith(query, at):
                        continue
                    lo, hi = normalized[at][1], normalized[at + len(query) - 1][2]
                    for cut, sign in zip(cuts, signs, strict=True):
                        if lo < cut < hi:
                            count += 1
                            self.assertTrue(borders.possible(sign, query), (seed, text, cut, query, sign))
        self.assertGreater(count, 18000)
        print(f"W-110/T147 oracle: seed={seed}, texts=10000, exact_crossings={count}, missed=0", flush=True)

    def test_W_110_whitespace_clusters_three_spans_and_outer_reference(self):
        for whitespace in regex.findall(r"\p{White_Space}", "".join(map(chr, range(0x3100)))):
            raw = ("cedar" + whitespace + "猫").encode()
            cuts = [len("cedar".encode()), len(raw) - len("猫".encode())]
            for sign in borders.signs(raw, cuts):
                self.assertTrue(borders.possible(sign, borders.spelling("cedar 猫")))
        self.assertFalse(borders.possible(borders.signs(b"a\x1c" + "猫".encode(), [2])[0], "a 猫"))
        self.assertTrue(borders.possible(borders.signs(b"a\x1c" + "猫".encode(), [2])[0], "a\x1c猫"))
        for text, cut, query in (("a\u0301", 1, "á"), ("🧑\u200d💻", 4, "🧑\u200d💻"),
                                 ("🇦🇧🇨🇩🇪🇫", 4, "🇧🇨🇩"), ("kilo\u0308羊", 4, "kilö羊")):
            self.assertTrue(borders.possible(borders.signs(text.encode(), [cut])[0], query))
        for sign in borders.signs("bobcat猫".encode(), [6, 6]):
            self.assertTrue(borders.possible(sign, "cat猫"))
            self.assertFalse(borders.possible(sign, "dog猫"))
        ref = borders.spelling("#42", reference=True)
        self.assertEqual(ref, "#42")
        self.assertTrue(borders.possible(borders.signs(b"#42", [1])[0], ref))
        self.assertEqual(borders.redaction_map([[0, 6, 0]], [3]), {"offsets": [[0, 6, 0]], "gaps": [3]})

    def test_V_10_restore_review_requires_the_new_version(self):
        from upms.bootstrap import DEFAULT_SESSION_GRANT
        binding = lang.binding()
        previous = {**binding, "version": binding["version"].replace("I-12/v3", "I-12/v2")}
        args = {"scope_id": new_id(), "restore_id": new_id(), "eligible_processors": ["upms.lang"],
                "entries": [{"who": "owner", "rights": "rwcm"}, {"who": "other", "rights": "----"}],
                "default_session_grant": DEFAULT_SESSION_GRANT, "language_binding": previous}
        with self.assertRaises(UpmsError) as caught:
            restore.RestoreReview().validate(args)
        self.assertEqual(caught.exception.fields.get("reason"), "review_language_binding")
        entry = {"replayable_state": {"review_scope": args["scope_id"], "config": {"language_binding": previous}}}
        def unexpected_sql(*_):
            self.fail("a stale restore review reached the canonical write path")

        txn = SimpleNamespace(conn=SimpleNamespace(execute=unexpected_sql))
        with self.assertRaises(UpmsError) as caught:
            restore.RestoreReview().apply_live(txn, entry)
        self.assertEqual(caught.exception.fields.get("reason"), "review_language_binding")
        self.assertEqual(restore.RestoreReview().validate({**args, "language_binding": binding})["language_binding"],
                         binding)
