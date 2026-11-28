"""Increment 11a offline development evidence: configuration, ordering version 2 and guidance."""
from __future__ import annotations

import json
import unittest

from upms import config, mcp, search

from .test_skeleton import SIZER


def hit(revision, *, lexical=None, structural=False, similarity=()):
    h = search.Hit(revision, "scope")
    facts = []
    if lexical is not None:
        facts.append({"route": "lexical", "member": "query_text"})
        h.members["query_text"] = lexical
    if structural:
        facts.append({"route": "structural", "member": "structural:1"})
    h.spans[(revision, 0)] = facts
    h.similarity_scores = list(similarity)
    return h


class OrderingVersion2(unittest.TestCase):
    def test_ORD_1_fusion_equals_the_reference_with_version_1_ties(self):
        first = [hit("r1", lexical=1.0), hit("r2", lexical=3.0, similarity=(0.2,)), hit("r3", structural=True),
                 hit("r4", lexical=2.0, structural=True, similarity=(0.9,)), hit("r5", similarity=(0.5,))]
        got = [h.revision for h in search.fuse(first)]
        # Reference: ranks per route group from 1, key = sum 1/(60 + rank); version-1 position breaks ties.
        position = {h.revision: i for i, h in enumerate(first)}
        lexical = sorted([h for h in first if "query_text" in h.members],
                         key=lambda h: (-h.members["query_text"], position[h.revision]))
        structural = [h for h in first if any(f["route"] == "structural" for f in h.spans[(h.revision, 0)])]
        similar = sorted([h for h in first if h.similarity_scores],
                         key=lambda h: (-max(h.similarity_scores), position[h.revision]))
        key = {}
        for group in (lexical, structural, similar):
            for rank, h in enumerate(group, 1):
                key[h.revision] = key.get(h.revision, 0) + 1 / (60 + rank)
        self.assertEqual(got, sorted(position, key=lambda r: (-key[r], position[r])))
        self.assertEqual(got[0], "r4")              # in all three groups

    def test_ORD_1_equal_keys_keep_version_1_order(self):
        # Each is first in its only group, so both keys are 1/61: version 1's order decides.
        first = [hit("b", structural=True), hit("a", lexical=1.0)]
        self.assertEqual([h.revision for h in search.fuse(first)], ["b", "a"])


class Configurations(unittest.TestCase):
    def test_ORD_1_an_unspecified_configuration_is_refused_at_start(self):
        base = dict(tenant="t", data_dir="/d", socket="/d/s", pg_socket_dir="/d/p", pg_bin="/b",
                    owner_dir="/o", service_dir="/v")
        self.assertEqual(config.parse(config.render(**base)).retrieval_configuration, 1)
        self.assertEqual(config.parse(config.render(**base, retrieval_configuration=2)).retrieval_configuration, 2)
        raw = config.render(**base).replace(b"schema = ", b"retrieval_configuration = 3\nschema = ")
        with self.assertRaises(config.ConfigError):
            config.parse(raw)
        # D4 §9.7 item 6: configuration 2 is embedding 2, ordering 1, guidance (F-I11A-01).
        self.assertEqual({c.number: (c.embedding, c.ordering, c.guidance) for c in search.CONFIGURATIONS.values()},
                         {1: (1, 1, False), 2: (2, 1, True)})
        # Ordering version 2 serves only when the instance names it, for evaluation.
        self.assertEqual(config.parse(config.render(**base, retrieval_ordering=2)).retrieval_ordering, 2)
        self.assertEqual(search.served(2, 2).ordering, 2)
        with self.assertRaises(config.ConfigError):
            config.parse(config.render(**base).replace(b"schema = ", b"retrieval_ordering = 3\nschema = "))

    def test_SRCH_1_guidance_only_under_configuration_2_and_the_tools_fit(self):
        one = {t["name"]: t for t in mcp.tools(1)}["upms_search"]["description"]
        two = {t["name"]: t for t in mcp.tools(2)}["upms_search"]["description"]
        self.assertNotIn("semantic_text", one)
        for phrase in ("filters", "alternatives", "semantic_text"):
            self.assertIn(phrase, two)
        # The binding bound is the pinned tokenizer's (``test_skeleton.Tokenizer``); the stand-in is a proxy.
        for configuration in (1, 2):
            defs = json.dumps(mcp.tools(configuration), ensure_ascii=False, separators=(",", ":"))
            self.assertLessEqual(SIZER.count(defs), 2400)


class Budgets(unittest.TestCase):
    def test_N10_the_work_budget_and_class_caps_are_the_specified_values(self):
        # D4 §16 and §10.6: the work budget is 2 s; D2 §7.3's proposed class defaults.
        self.assertEqual(search.WORK_BUDGET, 2.0)
        self.assertEqual(search.CANDIDATE_CAP, 200)
        self.assertEqual(search.CLASS_CAPS, {"orientation": (0.2, 2_000, 1_500), "recall": (1.0, 6_000, 4_000),
                                             "explanation": (2.0, 20_000, 8_000),
                                             "decision_basis": (2.0, 50_000, 8_000)})


class Ranking(unittest.TestCase):
    def test_R11_1_a_query_unit_counts_once_whatever_its_forms(self):
        class Stats:
            documents, length_total, df = 10, 100, {"plans": 1, "plan": 1}
        both = search._bm25([(("word", (frozenset({"plans", "plan"}),)),)], {"plans": 1, "plan": 1}, 10, Stats)
        one = search._bm25([(("word", (frozenset({"plans"}),)),)], {"plans": 1}, 10, Stats)
        # A folded form and its stem are forms of one unit: never counted twice.
        self.assertAlmostEqual(both, one)

    def test_R4_5_a_phrase_counts_each_of_its_words(self):
        class Stats:
            documents, length_total, df = 10, 100, {"database": 2, "migration": 2}
        phrase = [(("word", (frozenset({"database"}), frozenset({"migration"}))),)]
        once = search._bm25(phrase, {"database": 1, "migration": 1}, 10, Stats)
        twice = search._bm25(phrase, {"database": 1, "migration": 3}, 10, Stats)
        # The second word's frequency orders spans too, not only the best single word.
        self.assertGreater(twice, once)
        word = search._bm25([(("word", (frozenset({"database"}),)),)], {"database": 1}, 10, Stats)
        self.assertGreater(once, word)

    def test_R4_5_units_are_built_from_the_compiled_plan(self):
        from upms import lexical
        plan = lexical.compile_plan(search.parse_formula('"database migration" OR NOT rollback'), "und")
        units = search._lexical_tokens(plan)
        self.assertEqual(len(units), 1)                       # the negated atom is not ranked
        self.assertTrue(any(stream == "word" and len(positions) == 2 for stream, positions in units[0]), units)

    def test_R5_4_an_ngram_path_counts_its_best_ngram_once(self):
        grams = ("dat", "ata", "tab", "aba", "bas", "ase")
        class Stats:
            documents, length_total, df = 10, 100, {"database": 2, **{g: 1 for g in grams}}
        unit = [(("word", (frozenset({"database"}),)), ("trigram", tuple(frozenset({g}) for g in grams)))]
        english = search._bm25(unit, {"database": 1}, 10, Stats)
        fallback = search._bm25(unit, {g: 1 for g in grams}, 10, Stats)
        one_gram = search._bm25([(("trigram", (frozenset({"dat"}),)),)], {"dat": 1}, 10, Stats)
        # A word's six trigrams are forms of one word: the span counts its best trigram only.
        self.assertAlmostEqual(fallback, one_gram)
        self.assertLess(fallback, 2 * english)



class Blocks(unittest.TestCase):
    def test_R5_1_blocks_grow_from_the_first_block_and_never_cut_a_group(self):
        from unittest.mock import patch
        items = [(k, k // 2, k) for k in range(40)]           # groups of two items
        with patch.object(search, "FIRST_BLOCK_ITEMS", 1):
            blocks = list(search._blocks(items))
        # Each block at least doubles the last, cut only at a group's end (R5-1).
        self.assertEqual([len(b) for b in blocks], [2, 2, 4, 8, 16, 8])
        for block in blocks:
            self.assertEqual(len({item[1] for item in block}) * 2, len(block))
        # A continuation's smaller first block starts the growth there (F-I11AR2-05).
        self.assertEqual([len(b) for b in search._blocks(items, 3)], [4, 6, 12, 18])


class StructureLimit(unittest.TestCase):
    """SC-D186R-A: the structure limit grows by a fixed amount per scope beyond the first."""

    def test_the_structure_limit_grows_per_scope(self):
        self.assertEqual(search.structure_limit("orientation", ["a"]), search.STRUCTURE_LIMITS["orientation"])
        self.assertEqual(search.structure_limit("recall", ["a", "b", "c"]),
                         search.STRUCTURE_LIMITS["recall"] + 2 * search.STRUCTURE_PER_SCOPE)
        self.assertEqual(search.STRUCTURE_PER_SCOPE, 600)
        self.assertEqual(search.structure_limit("recall", ["a", "b"], session=False), 1 << 30)


class ReissueMargin(unittest.TestCase):
    """F-I11AR6-01: the recovery's margin, judged over a page of fixed sizes."""

    class Sizer:
        def count(self, text):
            return len(text)

    def recover(self, remaining):
        from types import SimpleNamespace
        result, text, memory = "r" * 1000, "t" * 1000, 10        # structure 1,990
        plan = SimpleNamespace(plan_id="p")
        request = SimpleNamespace(consequence_class="recall")
        return search._recovery(self.Sizer(), lambda n: (result, text, None, None, 1, 0, memory), plan, request,
                                1, search.STRUCTURE_LIMITS["recall"], True, remaining, {})

    def test_the_margin_decides_between_a_reissue_and_the_escalation(self):
        need = 10 + 1990
        margin = search.reissue_margin(1990)
        self.assertEqual(margin, 1990 // 20 + 32)
        for remaining, call in ((need + 1, "escalate"), (need + margin - 1, "escalate"),
                                (need + margin, "upms_search"), (need + margin + 1, "upms_search")):
            with self.subTest(remaining=remaining):
                offered, = self.recover(remaining)
                self.assertEqual(offered.get("call") or offered.get("tool"), call, offered)

