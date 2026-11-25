"""Increment 11a: ``search`` (D4 §§10.1–10.5) through the registered daemon handler."""
from __future__ import annotations

import json
import unittest
from unittest.mock import patch

from upms import delivery, search, tokens
from upms.ids import new_id
from upms.reads import CAPTURE_GAP, SCOPE_NOTE

from .test_increment10b import MODEL_DIR, NO_MODEL
from .test_increment10b_db import EmbeddingCase


def word(prefix="w"):
    return prefix + "".join(c for c in new_id().lower() if c.isalpha())[-8:]


@unittest.skipUnless(MODEL_DIR, NO_MODEL)
class SearchCase(EmbeddingCase):
    def search(self, conn=None, **args):
        """The released answer: (envelope, MemoryResult or None, text rendering or None)."""
        out = self.send(conn or self.mcp, "search", **args)
        envelope = self.envelope(out)
        result = json.loads(out["result"]) if out.get("result") else None
        return envelope, result, out.get("content")

    def refusal(self, **args):
        envelope, _, _ = self.search(**args)
        self.assertIsNotNone(envelope["error"], envelope)
        return envelope["error"]

    def embargo(self, revision):
        out = self.ok(self.owner, "add_restriction_tag", request_id=new_id(), target=revision, tag="embargo")
        self.assertEqual(out["outcome"], "committed", out)


class Search(SearchCase):
    def test_T143_exact_answer_absence_and_the_recorded_plan(self):
        w = word()
        revision = self.put(f"The {w} rollback plan is ready.")
        self.build()
        envelope, result, text = self.search(query_text=f"{w} rollback")
        self.assertEqual(result["groups"]["exact"], [revision])
        item = result["items"][0]
        self.assertEqual((item["revision_ref"], item["via"]), (revision, "original"))
        self.assertEqual({m["route"] for m in item["exact_facts"]["route_matches"]}, {"lexical"})
        self.assertEqual(result["coverage"]["execution"]["total"], {"value": 1, "unit": "item", "status": "exact"})
        self.assertIsNone(result["absence"])
        self.assertTrue(text.startswith(delivery.DATA_NOTICE))
        for limitation in (SCOPE_NOTE, CAPTURE_GAP, "execution: exact"):
            self.assertIn(limitation, text)
        plan = result["plan_ref"]
        fields, = self.sql("SELECT fields FROM canonical.plan WHERE plan_id = %s", (plan,))[0]
        self.assertEqual((fields["compiler_version"], fields["ordering_version"], fields["configuration"]),
                         ("1", 1, 1))
        self.assertNotIn(w, json.dumps(fields))          # the asker's text is sealed, not in the clear
        self.assertEqual(self.sql("SELECT plan_ref FROM canonical.release WHERE release_id = %s",
                                  (envelope["release_record_ref"],)), [(plan,)])
        # A complete execution with an empty exact group states absence, in exactly these words.
        _, empty, text = self.search(query_text=f"{w} quokka")
        self.assertEqual((empty["groups"]["exact"], empty["absence"]), ([], search.ABSENCE))
        self.assertIn(search.ABSENCE, text)
        # A part left unevaluated for budget states no absence and reports the skip.
        with patch.object(search, "WORK_BUDGET", 0.0):
            envelope, limited, text = self.search(query_text=f"{w} quokka")
        self.assertIsNone(limited["absence"])
        self.assertNotIn(search.ABSENCE, text)
        self.assertEqual(envelope["status"], "budget_limited")
        self.assertIn("work_budget", limited["coverage"]["execution"]["events"])
        self.assertEqual(limited["coverage"]["execution"]["total"]["status"], "lower_bound")
        # The exact route itself is reported as skipped for the budget, not only the similarity route.
        self.assertTrue(any(s["reason"] == "work_budget" and s["route"] == "query_text"
                            for s in limited["coverage"]["execution"]["skipped"]), limited["coverage"])

    def test_P_RES_mentions_resolve_by_rule_and_identifiers_are_exact(self):
        w = word()
        revision = self.put(f"Notes on the {w} deployment.")
        self.build()
        _, result, _ = self.search(query_text=f"I {w} deployment")
        resolved = result["plan"]["resolved"]
        self.assertIn({"mention": "I", "resolved_to": "owner", "basis": "first person", "member": "query_text"},
                      resolved)
        self.assertEqual(result["plan"]["unresolved"], [f"{w} deployment"])
        self.assertEqual(result["groups"]["exact"], [revision])
        _, by_id, _ = self.search(query_text=revision)
        self.assertEqual(by_id["groups"]["exact"], [revision])
        self.assertEqual(by_id["items"][0]["exact_facts"]["route_matches"][0]["route"], "identifier")

    def test_Q2_P_RES_request_refusals_name_their_reason(self):
        long_text = " ".join(["word"] * 300)
        cases = [
            ({"routes": {"lexical": '"unbalanced'}}, {"error": "plan_invalid", "reason": "unbalanced_quote",
                                                      "position": 0}),
            ({"routes": {"lexical": "a AND"}}, {"error": "plan_invalid", "reason": "missing_operand", "position": 5}),
            ({"routes": {"lexical": "a"}, "alternatives": ["b"]},
             {"error": "plan_invalid", "reason": "alternatives_with_formula"}),
            ({"alternatives": [f"a{i}" for i in range(9)]}, {"error": "plan_invalid", "reason": "too_many_alternatives"}),
            ({"alternatives": [long_text]}, {"error": "plan_invalid", "reason": "alternative_too_long"}),
            ({"semantic_text": long_text}, {"error": "plan_invalid", "reason": "semantic_text_too_long"}),
            ({"consequence_class": "mutating_command"}, {"error": "plan_invalid", "reason": "consequence_class"}),
            ({"filters": {"time": {"axis": "valid"}}}, {"error": "plan_invalid", "reason": "valid_time_unavailable"}),
            ({"page_size": 31}, {"error": "plan_invalid", "reason": "page_size"}),
        ]
        for extra, expected in cases:
            with self.subTest(extra=extra):
                self.assertEqual(self.refusal(query_text="anything", **extra), expected)

    def test_R11_1_hidden_records_never_order_visible_ones(self):
        a, b = word("a"), word("b")
        first = self.put(f"{a} marker one")
        second = self.put(f"{b} marker two")
        third = self.put(f"{b} filler three")
        hidden = [self.put(f"{a} hidden {k}") for k in range(3)]
        self.build()
        # Corrected away, their prior text leaves the population but stays in the segment's
        # postings until the segment is rewritten.
        for k, revision in enumerate(hidden):
            self.assertIsNone(self.mutate("correct", revision, conn=self.owner,
                                          replacement=f"replaced text {k}")["error"])
        _, result, text = self.search(query_text=a, alternatives=[b])
        # Over the readable population df(a) = 1 < df(b) = 2, so the a-match ranks first; the
        # three corrected-away a-revisions would reverse that if they were counted.
        self.assertEqual(result["groups"]["exact"][0], first)
        self.assertEqual(set(result["groups"]["exact"]), {first, second, third})
        self.assertEqual(result["coverage"]["execution"]["total"]["value"], 3)
        for revision in hidden:
            self.assertNotIn(revision, text)

    def test_T14_tagged_record_never_reaches_the_reader(self):
        w = word()
        tagged = self.put(f"{w} confidential detail")
        self.embargo(tagged)
        self.build()
        envelope, result, text = self.search(query_text=w)
        self.assertEqual(result["groups"]["exact"], [])
        self.assertEqual(result["coverage"]["execution"]["total"]["value"], 0)
        self.assertNotIn(tagged, json.dumps(result))
        self.assertNotIn(tagged, text)
        self.assertNotIn(tagged, json.dumps(envelope))

    def test_T165_pages_continue_and_totals_hold(self):
        w = word()
        revisions = {self.put(f"{w} item {k}") for k in range(7)}
        self.build()
        envelope, result, _ = self.search(query_text=w, page_size=3)
        seen = list(result["groups"]["exact"])
        self.assertEqual(len(seen), 3)
        self.assertEqual(result["coverage"]["execution"]["total"], {"value": 7, "unit": "item", "status": "exact"})
        self.assertIn("page_limit", result["coverage"]["execution"]["events"])
        while result["continuation_token"]:
            _, result, _ = self.search(query_text="ignored", continuation_token=result["continuation_token"])
            self.assertEqual(result["coverage"]["execution"]["total"]["value"], 7)
            seen += result["groups"]["exact"]
        self.assertEqual(sorted(seen), sorted(revisions))
        self.assertEqual(len(seen), 7)

    def test_CAP_1_candidate_cap_is_a_lower_bound_not_a_page_limit(self):
        w = word()
        for k in range(5):
            self.put(f"{w} capped {k}")
        self.build()
        with patch.object(search, "CANDIDATE_CAP", 3):
            _, result, _ = self.search(query_text=w)
        execution = result["coverage"]["execution"]
        self.assertEqual(execution["total"], {"value": 3, "unit": "item", "status": "lower_bound"})
        self.assertIn("candidate_cap", execution["events"])
        self.assertNotIn("page_limit", execution["events"])
        self.assertIsNone(result["absence"])

    def test_POS_1_min_position_beyond_the_reached_position_is_refused(self):
        w = word()
        self.put(f"{w} position")
        _, result, _ = self.search(query_text=w)
        _, again, _ = self.search(query_text=w, min_position=result["snapshot_position"])
        self.assertIsNotNone(again)
        ahead = tokens.issue(self.inst.server_key, kind="snapshot", tenant=self.tenant,
                             principal=self.ids["owner"],
                             scopes=[self.scope], position=10 ** 12)
        error = self.refusal(query_text=w, min_position=ahead)
        self.assertEqual(error["error"], "position_unsatisfied")
        self.assertIn("reached", error)

    def test_Q2_2_an_alternative_in_the_other_language_is_an_exact_route_and_items_appear_once(self):
        w = word()
        english = self.put(f"The {w} rollback plan is ready.")
        chinese = self.put(f"{w} 回滚计划已经准备好", tags=((f"{w} ", "en", "Latn"), ("回滚计划已经准备好", "zh-Hans", "Hans")))
        both = self.put(f"{w} rollback plan 回滚计划",
                        tags=((f"{w} rollback plan ", "en", "Latn"), ("回滚计划", "zh-Hans", "Hans")))
        self.build()
        # Matching is per span, the citation unit: the alternative is the Chinese span's own term.
        _, result, _ = self.search(query_text=f"{w} rollback plan", alternatives=["回滚计划"])
        exact = result["groups"]["exact"]
        self.assertEqual(sorted(exact), sorted([english, chinese, both]))
        self.assertEqual(len(exact), len(set(exact)))      # one item each, whichever members matched
        members = {item["revision_ref"]: {m["member"] for m in item["exact_facts"]["route_matches"]}
                   for item in result["items"] if "proposal_ref" not in item}
        self.assertIn("alternative:1", members[chinese])
        self.assertIn("query_text", members[english])
        self.assertEqual(members[both], {"query_text", "alternative:1"})

    def test_CM_search_serves_the_index_layer_within_its_envelope(self):
        w = word()
        self.put(f"{w} layered")
        self.build()
        envelope, result, _ = self.search(query_text=w, detail="full")
        self.assertEqual((envelope["detail"], result["detail"]), ("index", "index"))
        self.assertLessEqual(envelope["sizes"]["envelope_ref"], delivery.ENVELOPE_LIMIT)


class SimilaritySearch(SearchCase):
    def test_PG_1_a_similarity_hit_on_an_exact_item_is_a_route_match_never_a_proposal(self):
        w = word()
        exact = self.put(f"The {w} deployment stalled during the night.")
        self.build()
        self.build(tier="A")
        _, result, _ = self.search(query_text=w, semantic_text="the deployment stalled overnight")
        self.assertEqual(result["groups"]["exact"], [exact])
        self.assertFalse([p for p in result["groups"]["similarity_only"] if p.startswith(exact + ":")])
        routes = {m["route"] for m in result["items"][0]["exact_facts"]["route_matches"]}
        self.assertEqual(routes, {"lexical", "similarity"})
        self.assertEqual(result["plan"]["semantic_text"], "the deployment stalled overnight")
        self.assertEqual(result["coverage"]["execution"]["total"]["value"], 1)

    def test_T141_similarity_only_hit_is_a_labeled_uncounted_proposal(self):
        related = self.put("sessions stall during sign-in")
        self.build()
        self.build(tier="A")
        _, result, text = self.search(query_text="login timeout")
        self.assertNotIn(related, result["groups"]["exact"])
        refs = [p for p in result["groups"]["similarity_only"] if p.startswith(related + ":")]
        self.assertEqual(len(refs), 1, result["groups"])
        proposal = next(i for i in result["items"] if i.get("proposal_ref") == refs[0])
        self.assertEqual(proposal["label"], "similarity proposal")
        self.assertEqual(result["coverage"]["execution"]["total"]["value"], 0)
        self.assertIn("not an exact match", text)
        self.assertLessEqual(len(result["groups"]["similarity_only"]), search.PROPOSALS_MAX)


class ConfigurationTwo(SearchCase):
    @classmethod
    def setUpClass(cls):
        from upms import config
        render = config.render

        def two(*args, **kwargs):
            return render(*args, **{**kwargs, "retrieval_configuration": 2})
        with patch.object(config, "render", two):
            super().setUpClass()

    def test_ORD_1_configuration_2_records_its_versions_and_reports_at_session_open(self):
        from upms import embedding
        w = word()
        self.put(f"{w} configured")
        self.build()
        _, result, _ = self.search(query_text=w)
        fields, = self.sql("SELECT fields FROM canonical.plan WHERE plan_id = %s", (result["plan_ref"],))[0]
        self.assertEqual((fields["configuration"], fields["ordering_version"], fields["embedding_version"]),
                         (2, 2, embedding.VERSIONS[2].identity))
        self.assertEqual(result["projection_versions"]["ordering"], 2)
        reply = self.call(self.connection("mcp"), "session_open", request_id=new_id(),
                          integration={"name": "codex", "build": "t"})
        self.assertEqual(reply["result"]["retrieval_configuration"], 2)
