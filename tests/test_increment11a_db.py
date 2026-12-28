"""Increment 11a: ``search`` (D4 §§10.1–10.5) through the registered daemon handler."""
from __future__ import annotations

from dataclasses import replace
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
    def setUp(self):
        super().setUp()
        # A test that is not about the work budget gets a generous one, so machine load never
        # turns a complete answer into a budget-limited one. The budget tests set their own.
        for patcher in (patch.object(search, "WORK_BUDGET", 60.0),
                        patch.dict(search.CLASS_CAPS, {name: (60.0, tokens_, content)
                                                        for name, (_, tokens_, content) in search.CLASS_CAPS.items()})):
            patcher.start()
            self.addCleanup(patcher.stop)

    def search(self, conn=None, **args):
        """The released answer: (envelope, MemoryResult or None, text rendering or None)."""
        out = self.send(conn or self.mcp, "search", **args)
        envelope = self.envelope(out)
        result = json.loads(out["result"]) if out.get("result") else None
        return envelope, result, out.get("content")

    @staticmethod
    def one_block():
        """Generation in a single block: for tests of a checkpoint inside one block, not of the
        block layout (blocks grow from one group, R5-1)."""
        return patch.object(search, "_blocks", lambda items, first=None: iter([list(items)] if items else []))

    def bounded(self, limit=40):
        """A continuation walk that never ends is a failure, not a hang (R3-7)."""
        self._walks = getattr(self, "_walks", 0) + 1
        self.assertLess(self._walks, limit, "the continuation chain does not end")
        return True

    def refusal(self, **args):
        envelope, _, _ = self.search(**args)
        self.assertIsNotNone(envelope["error"], envelope)
        return envelope["error"]

    def embargo(self, revision):
        out = self.ok(self.owner, "add_restriction_tag", request_id=new_id(), target=revision, tag="embargo")
        self.assertEqual(out["outcome"], "committed", out)


class Search(SearchCase):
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
        self.assertEqual(result["groups"]["exact"][0], first, result["coverage"]["execution"])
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
        while result["continuation_token"] and self.bounded():
            _, result, _ = self.search(query_text="ignored", continuation_token=result["continuation_token"])
            self.assertEqual(result["coverage"]["execution"]["total"]["value"], 7)
            seen += result["groups"]["exact"]
        self.assertEqual(sorted(seen), sorted(revisions))
        self.assertEqual(len(seen), 7)

    def test_CAP_1_candidate_cap_stops_generation_and_its_continuation_reaches_every_item(self):
        w = word()
        revisions = {self.put(f"{w} capped {k}") for k in range(5)}
        self.build()
        with patch.object(search, "CANDIDATE_CAP", 2), patch.object(search, "BLOCK_ITEMS", 1):
            _, result, _ = self.search(query_text=w)
            execution = result["coverage"]["execution"]
            self.assertEqual(execution["total"]["status"], "lower_bound")
            self.assertIn("candidate_cap", execution["events"])
            self.assertNotIn("page_limit", execution["events"])
            self.assertIsNone(result["absence"])
            # Generation stopped: the rest of the population is reported unevaluated for the cap.
            self.assertTrue(any(s["reason"] == "candidate_cap" for s in execution["skipped"]), execution)
            seen = list(result["groups"]["exact"])
            self.assertLessEqual(len(seen), 2)
            windows = 0
            while result["continuation_token"] and self.bounded():
                windows += 1
                _, result, _ = self.search(query_text="ignored", continuation_token=result["continuation_token"])
                seen += result["groups"]["exact"]
        self.assertGreaterEqual(windows, 2)
        self.assertEqual(sorted(seen), sorted(revisions))
        self.assertEqual(len(seen), len(set(seen)))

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


    def test_p81_a_corrected_or_redacted_item_that_was_put_away_stays_out_of_current_searches(self):
        """D4 §12.4 (F-CC-02): the suppression holds for the item, until it is lifted."""
        for operation, w in (("correct", word()), ("redact", word())):
            with self.subTest(operation):
                first = self.put(f"SECRET {w} a note put away")
                self.assertIsNone(self.mutate("suppress", first, conn=self.owner)["error"])
                args = {"replacement": f"{w} a mended note"} if operation == "correct" else {
                    "remove_spans": [{"byte_start": 0, "byte_end": 7}]}
                second = self.mutate(operation, first, conn=self.owner, **args)["result"]["revision_id"]
                self.build()
                found = {}
                for state in ("suppressed", "lifted"):
                    for intent in ("current_state", "task_continuation", "historical_recall"):
                        _, result, _ = self.search(query_text=w, intent=intent)
                        found[state, intent] = [(item["revision_ref"], item["correction_or_deletion_status"])
                                                for item in result["items"] if item.get("revision_ref") is not None]
                    self.assertIsNone(self.mutate("lift_suppression", second, conn=self.owner)["error"])
                status = found["lifted", "current_state"][0][1]
                self.assertNotEqual(status, "suppressed")
                self.assertEqual(found, {
                    ("suppressed", "current_state"): [], ("suppressed", "task_continuation"): [],
                    ("suppressed", "historical_recall"): [(second, "suppressed")],
                    **{("lifted", intent): [(second, status)]
                       for intent in ("current_state", "task_continuation", "historical_recall")}})


class SimilaritySearch(SearchCase):
    def test_T143_exact_answer_absence_and_the_recorded_plan(self):
        w = word()
        revision = self.put(f"The {w} rollback plan is ready.")
        self.build()
        self.build(tier="A")
        envelope, result, text = self.search(query_text=f"{w} rollback")
        self.assertEqual(result["groups"]["exact"], [revision])
        item = result["items"][0]
        self.assertEqual((item["revision_ref"], item["via"]), (revision, "original"))
        # With the A tier built, the overlapping chunk adds a similarity route match (R-17).
        self.assertIn("lexical", {m["route"] for m in item["exact_facts"]["route_matches"]})
        self.assertEqual(result["coverage"]["execution"]["total"], {"value": 1, "unit": "item", "status": "exact"})
        self.assertIsNone(result["absence"])
        self.assertTrue(text.startswith(delivery.DATA_NOTICE))
        for limitation in (SCOPE_NOTE, CAPTURE_GAP, "execution: exact"):
            self.assertIn(limitation, text)
        plan = result["plan_ref"]
        fields, = self.sql("SELECT fields FROM canonical.plan WHERE plan_id = %s", (plan,))[0]
        self.assertEqual((fields["compiler_version"], fields["ordering_version"], fields["configuration"]),
                         (search.COMPILER_VERSION, 1, 1))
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
        # The exact work itself is reported as skipped for the budget (here the population was never
        # fixed), and so is the similarity tier, never claimed evaluated over nothing.
        skipped = limited["coverage"]["execution"]["skipped"]
        self.assertTrue(any(s["reason"] == "work_budget" and s["route"] in ("query_text", "population")
                            for s in skipped), limited["coverage"])
        self.assertNotEqual(limited["coverage"]["execution"]["similarity"]["status"], "evaluated")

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
        for field in ("selected_span", "modality", "act_state", "source_refs", "archive_state"):
            self.assertIn(field, proposal)
        facts = proposal["exact_facts"]
        self.assertEqual((facts["population_member"], facts["route_matches"][0]["match"]), (True, "similarity_only"))
        self.assertIn("eligible_at", facts)
        self.assertRegex(text, r"similarity proposal \S+: record \S+ chunk \d+ spans \d+")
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

    def test_F01_ordinary_scheduling_builds_and_search_reads_the_served_version(self):
        from upms import embedding
        w = word()
        self.put(f"{w} configured similarity text")
        self.build()
        work = [job for job in self.jobs.schedule(tier="A") if job["scope"] == self.scope]
        self.assertEqual(work[0]["embedding_version"], 2, work)
        self.builder().run_scheduled(**work[0], lane="ordinary")
        _, result, _ = self.search(query_text=w, semantic_text="configured similarity text")
        self.assertEqual(result["coverage"]["execution"]["similarity"]["status"], "evaluated", result["coverage"])
        matches = [m for m in result["items"][0]["exact_facts"]["route_matches"] if m["route"] == "similarity"]
        self.assertTrue(matches, result["items"][0])
        self.assertEqual(matches[0]["versions"]["embedding"], embedding.VERSIONS[2].identity)

    def test_R2_M5_status_reads_the_served_version(self):
        from upms import embedding
        self.assertIs(embedding.served(self.tenant), embedding.VERSIONS[2])
        status = self.ok(self.owner, "status")
        self.assertEqual(status["coverage"]["embedding_version"], embedding.VERSIONS[2].identity)

    def test_ORD_1_configuration_2_records_its_versions_and_reports_at_session_open(self):
        from upms import embedding
        w = word()
        self.put(f"{w} configured")
        self.build()
        _, result, _ = self.search(query_text=w)
        fields, = self.sql("SELECT fields FROM canonical.plan WHERE plan_id = %s", (result["plan_ref"],))[0]
        self.assertEqual((fields["configuration"], fields["ordering_version"], fields["embedding_version"]),
                         (2, 1, embedding.VERSIONS[2].identity))
        self.assertFalse(fields["evaluation_ordering"])      # ordering 1 is configuration 2's own
        self.assertEqual(result["projection_versions"]["ordering"], 1)
        reply = self.call(self.connection("mcp"), "session_open", request_id=new_id(),
                          integration={"name": "codex", "build": "t"})
        self.assertEqual(reply["result"]["result"]["retrieval_configuration"], 2)


class RepairsOne(SearchCase):
    """Round-one review repairs (F-I11A-01 to F-I11A-11, SC-I11A-02), written by Claude under D-147."""

    def test_F05_suppression_leaves_current_state_but_explicit_recall_labels_it(self):
        w = word()
        revision = self.put(f"{w} suppressed note")
        self.build()
        self.assertIsNone(self.mutate("suppress", revision, conn=self.owner)["error"])
        for intent in ("current_state", "task_continuation"):
            _, result, _ = self.search(query_text=w, intent=intent)
            self.assertNotIn(revision, result["groups"]["exact"], intent)
        for intent in ("historical_recall", "prior_discussion", "explanation"):
            _, result, _ = self.search(query_text=w, intent=intent)
            self.assertEqual(result["groups"]["exact"], [revision], intent)
            self.assertEqual(result["items"][0]["correction_or_deletion_status"], "suppressed")

    def test_F06_coordination_records_are_found_by_revision_key_and_text(self):
        w = word()
        created = self.create(key=f"label {w}", kind="commitment", value=f"deliver the {w} report")
        revision, key_id = created["revision_id"], created["key_id"]
        for query in (revision, key_id, f"{w} report"):
            with self.subTest(query=query):
                _, result, text = self.search(query_text=query)
                self.assertIn(revision, result["groups"]["exact"], result["coverage"]["execution"])
                item = next(i for i in result["items"] if i.get("revision_ref") == revision)
                self.assertEqual((item["modality"], item["act_state"]), ("commitment", "open"))
        self.assertIsNone(self.close_record(revision, to_status="withdrawn")["error"])
        _, result, _ = self.search(query_text=revision)
        self.assertEqual(result["items"][0]["act_state"], "withdrawn")

    def test_F07_source_classes_use_the_canonical_vocabulary(self):
        w = word()
        self.put(f"{w} authored text")
        self.build()
        _, result, _ = self.search(query_text=w, filters={"source_classes": ["R"]})
        self.assertEqual(result["groups"]["exact"], [])
        _, result, _ = self.search(query_text=w, filters={"source_classes": ["A"]})
        self.assertEqual(len(result["groups"]["exact"]), 1)
        self.assertEqual(self.refusal(query_text=w, filters={"source_classes": ["U"]}),
                         {"error": "plan_invalid", "reason": "filter_source_classes"})

    def test_F03_the_work_budget_stops_inside_a_route(self):
        w = word()
        self.put(f"{w} seed")
        self.build()
        for k in range(6):
            self.put(f"{w} delta {k}")             # unindexed: scanned canonically, span by span
        # The clock passes the deadline on the first canonical read, which is in the delta scan
        # (scanned before the segments), so the stop must come from the scan's own checkpoint.
        now = [0.0]
        fake = type("Clock", (), {"monotonic": staticmethod(lambda: now[0])})
        native = self.jobs.read

        def read(conn, span):
            now[0] = 10 ** 6
            return native(conn, span)
        with patch.object(search, "time", fake), patch.object(search, "WORK_BUDGET", 1.0), self.one_block(), \
                patch.object(self.jobs, "read", read):
            envelope, result, _ = self.search(query_text=w)
        skipped = result["coverage"]["execution"]["skipped"]
        inside = [s for s in skipped if s["reason"] == "work_budget" and s["part"] == "E1 delta"]
        self.assertTrue(inside, skipped)
        self.assertEqual(envelope["status"], "budget_limited")
        self.assertEqual(result["coverage"]["execution"]["total"]["status"], "lower_bound")

    def test_F08_continuations_keep_their_snapshot_and_refuse_a_later_floor(self):
        w = word()
        for k in range(4):
            self.put(f"{w} paged {k}")
        self.build()
        _, first, _ = self.search(query_text=w, page_size=2)
        token = first["continuation_token"]
        self.assertIsNotNone(token)
        before = tokens.verify(self.inst.server_key, first["snapshot_position"], kind="snapshot",
                               tenant=self.tenant, principal=self.ids["owner"]).position
        self.put(f"unrelated {word()}")              # a later, nonmatching commit
        _, second, _ = self.search(query_text="ignored", continuation_token=token)
        after = tokens.verify(self.inst.server_key, second["snapshot_position"], kind="snapshot",
                              tenant=self.tenant, principal=self.ids["owner"]).position
        self.assertEqual(after, before)
        ahead = tokens.issue(self.inst.server_key, kind="snapshot", tenant=self.tenant, principal=self.ids["owner"],
                             scopes=[self.scope], position=before + 1)
        error = self.refusal(query_text="ignored", continuation_token=token, min_position=ahead)
        self.assertEqual((error["error"], error["reason"]), ("position_unsatisfied", "restart_required"))

    def test_F11_this_session_resolves_and_a_term_without_letters_is_refused_with_its_position(self):
        w = word()
        _, result, _ = self.search(query_text=f"what {w} did this session record")
        self.assertIn({"mention": "this session", "resolved_to": "calling_session", "basis": "this session",
                       "member": "query_text"}, result["plan"]["resolved"])
        self.assertEqual(result["plan"]["unresolved"], [f"what {w} did record"])
        # An em dash yields no term under any analyzer (punctuation like "!!!" is a fallback trigram).
        error = self.refusal(query_text="x", routes={"lexical": f"{w} AND —"})
        self.assertEqual(error, {"error": "plan_invalid", "reason": "no_lexical_terms", "position": len(w) + 5})
        # In natural text such a unit is no term to search, and is left out of the conjunction.
        _, natural, _ = self.search(query_text=f"{w} —")
        self.assertEqual(natural["plan"]["unresolved"], [w])

    def test_F09_SC02_without_a_query_vector_the_tier_is_named_and_absence_is_not_stated(self):
        w = word()
        self.put(f"{w} nothing to find here")
        self.build()
        with patch.object(self.inst.committer, "label_model", None):
            _, result, text = self.search(query_text=f"{w} quokka")
        self.assertEqual(result["groups"]["exact"], [])
        self.assertIsNone(result["absence"])
        self.assertIn({"route": "similarity", "scope": None, "part": "A", "spans": None, "reason": "model_unbound",
                       "parts": None, "records": None, "chunks": None, "candidates": None},
                      result["coverage"]["execution"]["skipped"])
        self.assertIn("similarity A: model_unbound", text)
        self.assertGreater(result["coverage"]["processing"]["unprocessed"]["embedding"]["total"], 0)
        self.assertEqual(result["coverage"]["availability"]["unavailable_bytes"]["status"], "not_evaluated")

    def test_I203_a_chinese_query_finds_the_chinese_span(self):
        revision = self.put("北京大学的研究进展", tags=(("北京大学的研究进展", "zh-Hans", "Hans"),))
        self.build()
        _, result, _ = self.search(query_text="北京大学")
        self.assertIn(revision, result["groups"]["exact"])


class RepairsSimilarity(SearchCase):
    def test_F04_a_small_page_never_exceeds_its_size_and_both_groups_continue(self):
        w = word()
        exact = {self.put(f"{w} small {k}") for k in range(3)}
        for k in range(4):
            self.put(f"unrelated filler sentence number {k}")
        self.build()
        self.build(tier="A")
        for size in range(1, 6):
            with self.subTest(size=size):
                task = f"page-size-{size}"
                _, result, _ = self.search(query_text=w, page_size=size, task_ref=task)
                seen, proposals = set(), set()
                while True:
                    shown = len(result["groups"]["exact"]) + len(result["groups"]["similarity_only"])
                    self.assertLessEqual(shown, size)
                    seen |= set(result["groups"]["exact"])
                    proposals |= set(result["groups"]["similarity_only"])
                    if not result["continuation_token"]:
                        break
                    _, result, _ = self.search(query_text="ignored", continuation_token=result["continuation_token"],
                                               task_ref=task)
                self.assertEqual(seen, exact)
                self.assertTrue(proposals)

    def test_T143_an_incomplete_exact_route_states_no_absence_even_with_similarity_evaluated(self):
        # The structural route over the unbuilt E2 tier is unevaluated; similarity is evaluated.
        self.put(f"{word()} filler for the A tier")
        self.build()
        self.build(tier="A")
        _, result, text = self.search(query_text="nowhere/zz_missing.py")
        self.assertEqual(result["coverage"]["execution"]["similarity"]["status"], "evaluated")
        self.assertEqual(result["groups"]["exact"], [])
        self.assertIsNone(result["absence"])
        self.assertTrue(any(s["part"].startswith("E2") for s in result["coverage"]["execution"]["skipped"]))


class RepairsTwo(SearchCase):
    """Fixes from Claude's own bug hunt before Astra's second review (H1 to H3, M1 to M5)."""

    def test_R2_H1_multi_span_records_and_an_overlapping_alternative_are_each_reached_once(self):
        w = word()
        revisions = {self.put(f"{w} first half. {w} second half {k}.",
                              tags=((f"{w} first half. ", "en", "Latn"), (f"{w} second half {k}.", "en", "Latn")))
                     for k in range(5)}
        self.build()
        with patch.object(search, "CANDIDATE_CAP", 2), patch.object(search, "BLOCK_ITEMS", 1):
            _, result, _ = self.search(query_text=w, alternatives=[f"{w} half"])
            seen = list(result["groups"]["exact"])
            # The cap never switches ranking statistics off (H3).
            self.assertFalse([s for s in result["coverage"]["execution"]["skipped"]
                              if s["part"] == "BM25 statistics"], result["coverage"]["execution"]["skipped"])
            while result["continuation_token"] and self.bounded():
                _, result, _ = self.search(query_text="ignored", continuation_token=result["continuation_token"])
                seen += result["groups"]["exact"]
        self.assertEqual(sorted(seen), sorted(revisions))
        self.assertEqual(len(seen), len(set(seen)))

    def test_R2_F03_statistics_and_E2_lookups_stop_at_the_checkpoint(self):
        from upms import analyzer, e2, eq
        w = word()
        for k in range(3):
            self.put(f"{w} see src/app/main{k}.py for details")
        self.build()
        self.build(tier="E2")
        snap = self.snap()
        halt = lambda refs=(): "work_budget"
        stats = snap.term_statistics({w}, analyzer.ORIGINAL, set(), index_key=self.jobs.index_key,
                                     read=self.jobs.read, clock=self.jobs.clock, stop=halt)
        self.assertEqual((stats.documents, stats.stopped), (0, "work_budget"))
        self.assertGreater(stats.uncounted, 0)
        lookup = e2.lookup(snap, eq.Structural("path", "src/app/main0.py"), self.jobs, stop=halt)
        segments = {name: part for name, part in lookup.parts.items() if name != "delta"}
        self.assertTrue(segments)
        self.assertTrue(all((p.status, p.reason) == ("unevaluated", "work_budget") for p in segments.values()),
                        segments)
        self.assertFalse(lookup.satisfied)
        # An atom the segment does not hold: only the checkpoint before the segment stops it.
        absent = e2.lookup(snap, eq.Structural("path", "src/app/absent.py"), self.jobs, stop=halt)
        segments = {name: part for name, part in absent.parts.items() if name != "delta"}
        self.assertTrue(segments and all((p.status, p.reason) == ("unevaluated", "work_budget")
                                         for p in segments.values()), segments)

    def test_R2_F08_a_later_matching_commit_stays_out_of_a_continuation(self):
        w = word()
        for k in range(4):
            self.put(f"{w} paged {k}")
        self.build()
        _, first, _ = self.search(query_text=w, page_size=2)
        later = self.put(f"{w} committed after the first page")
        coordination = self.create(key=f"label {w} later", kind="commitment", value=f"{w} later commitment")
        seen = list(first["groups"]["exact"])
        result = first
        while result["continuation_token"] and self.bounded():
            _, result, _ = self.search(query_text="ignored", continuation_token=result["continuation_token"])
            seen += result["groups"]["exact"]
        self.assertNotIn(later, seen)
        self.assertNotIn(coordination["revision_id"], seen)
        self.assertEqual(len(seen), 4)


class RepairsTwoSimilarity(SearchCase):
    def test_R2_H2_proposals_never_cross_a_window_boundary(self):
        w = word()
        exact = {self.put(f"{w} windowed {k}") for k in range(5)}      # more than cap + 1 (N-3)
        for k in range(3):
            self.put(f"other unrelated filler {k}")
        self.build()
        self.build(tier="A")
        with patch.object(search, "CANDIDATE_CAP", 2), patch.object(search, "BLOCK_ITEMS", 1):
            _, result, _ = self.search(query_text=w)
            seen, proposed = list(result["groups"]["exact"]), [p.split(":")[0] for p in result["groups"]["similarity_only"]]
            while result["continuation_token"] and self.bounded():
                _, result, _ = self.search(query_text="ignored", continuation_token=result["continuation_token"])
                seen += result["groups"]["exact"]
                proposed += [p.split(":")[0] for p in result["groups"]["similarity_only"]]
                if result["groups"]["exact"]:      # a later window, not a page of the first
                    self.assertIn(result["coverage"]["execution"]["similarity"]["status"],
                                  ("first_window_only", "evaluated", "partial"))   # never re-run unevaluated
        self.assertEqual(sorted(seen), sorted(exact))
        self.assertFalse(set(proposed) & exact, (proposed, exact))

    def test_R2_F05_suppressed_records_leave_the_similarity_group_too(self):
        w = word()
        target = self.put("the overnight deployment stalled during the night shift")
        self.put(f"{w} anchor text")
        self.build()
        self.build(tier="A")
        self.assertIsNone(self.mutate("suppress", target, conn=self.owner)["error"])
        _, current, _ = self.search(query_text=w, semantic_text="the deployment stalled overnight",
                                    intent="current_state")
        refs = current["groups"]["exact"] + [p.split(":")[0] for p in current["groups"]["similarity_only"]]
        self.assertNotIn(target, refs)
        _, recall, _ = self.search(query_text=w, semantic_text="the deployment stalled overnight",
                                   intent="prior_discussion")
        refs = recall["groups"]["exact"] + [p.split(":")[0] for p in recall["groups"]["similarity_only"]]
        self.assertIn(target, refs)


class RepairsThree(SearchCase):
    """Fixes from the Claude review round (not independent): N-1, N-2, N-4, N-5, N-10."""

    def walk(self, **args):
        self._walks = 0
        _, result, _ = self.search(**args)
        seen = list(result["groups"]["exact"])
        while result["continuation_token"] and self.bounded():
            _, result, _ = self.search(query_text="ignored", continuation_token=result["continuation_token"])
            seen += result["groups"]["exact"]
        return seen

    def test_R3_N1_candidates_across_segments_and_the_delta_are_each_reached_once(self):
        from upms.index_jobs import APPEND
        w = word()
        revisions = [self.put(f"{w} first {k}") for k in range(3)]
        self.build()
        revisions += [self.put(f"{w} appended {k}") for k in range(2)]
        self.build(mode=APPEND)                      # a second segment
        revisions += [self.put(f"{w} delta {k}") for k in range(2)]     # and an unindexed delta
        with patch.object(search, "CANDIDATE_CAP", 2), patch.object(search, "BLOCK_ITEMS", 1):
            seen = self.walk(query_text=w)
        self.assertEqual(sorted(seen), sorted(revisions))
        self.assertEqual(len(seen), len(set(seen)))

    def test_R3_N2_a_structural_conjunction_under_the_cap_still_reaches_its_match(self):
        w = word()
        for k in range(3):
            self.put(f"{w} common {k}")
        target = self.put(f"{w} see src/n2/target.py now")
        self.build()
        self.build(tier="E2")
        with patch.object(search, "CANDIDATE_CAP", 2), patch.object(search, "BLOCK_ITEMS", 1):
            seen = self.walk(query_text="x", routes={"lexical": f"{w} AND path:src/n2/target.py"})
        self.assertIn(target, seen)

    def test_R3_N4_fixing_eligibility_stops_at_the_checkpoint(self):
        from upms import index, reads
        self.put(f"{word()} eligibility")
        with reads.read_snapshot(self.core_dsn) as conn:
            snapshot = index.Snapshot(conn, self.tenant, self.scope, caller=None, stop=lambda: "work_budget")
        self.assertEqual((snapshot.stopped, snapshot.spans), ("work_budget", ()))


class RepairsThreeSimilarity(SearchCase):
    def test_R3_N5_a_structural_member_withholds_absence_over_coordination_records(self):
        w = word()
        self.create(key=f"label {w}", kind="commitment", value=f"the {w} zebra report")
        self.put(f"{word()} filler for the A tier")
        self.build()
        self.build(tier="E2")
        self.build(tier="A")
        _, result, _ = self.search(query_text="x", routes={"lexical": f"{w} OR path:nowhere/n5.py"})
        self.assertIsNone(result["absence"])
        self.assertIn("structural_atom_not_evaluated",
                      {s["reason"] for s in result["coverage"]["execution"]["skipped"]})


class RepairsFour(SearchCase):
    """Fixes from the third (Claude) review round, not independent: R3-1 to R3-3."""

    def walk(self, **args):
        self._walks = 0
        _, result, _ = self.search(**args)
        seen, last = list(result["groups"]["exact"]), result
        while result["continuation_token"] and self.bounded():
            _, result, _ = self.search(query_text="ignored", continuation_token=result["continuation_token"])
            seen += result["groups"]["exact"]
            last = result
        return seen, last

    def test_R3_1_a_budget_stop_inside_a_block_never_skips_its_unsearched_keys(self):
        w = word()
        revisions = [self.put(f"{w} segment {k}") for k in range(3)]
        self.build()
        revisions += [self.put(f"{w} delta {k}") for k in range(2)]
        now = [0.0]
        fake = type("Clock", (), {"monotonic": staticmethod(lambda: now[0])})
        reads = [0]
        native = self.jobs.read

        def read(conn, span):
            reads[0] += 1
            if reads[0] == 3:
                now[0] = 10 ** 6        # the budget runs out after the third read
            return native(conn, span)
        # Blocks of two: [r0, r1], [r2, r3], [r4]. In the second block the delta (r3) is read
        # before the segment (r2), so the stop leaves the lower key r2 unsearched.
        with patch.object(search, "time", fake), patch.object(search, "BLOCK_ITEMS", 2), \
                patch.object(search, "WORK_BUDGET", 1.0), patch.object(self.jobs, "read", read):
            _, first, _ = self.search(query_text=w)
        self.assertIn("work_budget", first["coverage"]["execution"]["events"])
        self.assertNotIn(revisions[3], first["groups"]["exact"])     # past the last complete block
        self.assertIsNotNone(first["continuation_token"])
        seen = list(first["groups"]["exact"])
        result, self._walks = first, 0
        while result["continuation_token"] and self.bounded():
            _, result, _ = self.search(query_text="ignored", continuation_token=result["continuation_token"])
            seen += result["groups"]["exact"]
        self.assertEqual(sorted(seen), sorted(revisions))
        self.assertEqual(len(seen), len(set(seen)))

    def test_R3_2_an_earlier_window_left_unevaluated_keeps_the_last_total_unknown(self):
        w = word()
        broken = self.put(f"{w} unreadable")
        for k in range(4):
            self.put(f"{w} readable {k}")
        self.build()
        native = self.jobs.read

        def read(conn, span):
            if span.revision == broken:
                from upms.errors import UpmsError
                raise UpmsError("payload_unavailable", reason="object")
            return native(conn, span)
        with patch.object(search, "CANDIDATE_CAP", 2), patch.object(search, "BLOCK_ITEMS", 1), \
                patch.object(self.jobs, "read", read):
            seen, last = self.walk(query_text=w)
        self.assertNotIn(broken, seen)
        self.assertEqual(last["coverage"]["execution"]["total"]["status"], "unknown")

    def test_R3_3_a_rendering_is_generated_with_its_source(self):
        source = self.put("He fixed it yesterday at the office.")
        for k in range(3):
            self.put(f"{word()} filler between source and rendering {k}")
        rendering = self.rendering(source)
        self.build()
        with patch.object(search, "BLOCK_ITEMS", 1):
            seen, _ = self.walk(query_text="fixed yesterday")
        self.assertIn(source, seen)
        self.assertNotIn(rendering, seen)       # no insertion matched: the source alone stands


class RepairsFive(SearchCase):
    """Repairs from the third and fourth (Claude) review rounds, not independent: R3-6, R3-8,
    R4-1 to R4-3."""

    def frozen(self):
        now = [0.0]
        return now, type("Clock", (), {"monotonic": staticmethod(lambda: now[0])})

    def test_R3_6_a_proposal_whose_exactness_is_unknown_is_withheld_and_named(self):
        w = word()
        for k in range(4):
            self.put(f"{w} windowed {k}")
        target = self.put("the overnight deployment stalled during the night shift")
        self.build()
        self.build(tier="A")
        now, fake = self.frozen()
        native = search._exact_elsewhere

        def confirm(*args, **kwargs):
            now[0] = 10 ** 6        # the budget runs out as the proposals are confirmed
            return native(*args, **kwargs)
        with patch.object(search, "time", fake), patch.object(search, "WORK_BUDGET", 1.0), \
                patch.object(search, "CANDIDATE_CAP", 2), patch.object(search, "BLOCK_ITEMS", 1), \
                patch.object(search, "_exact_elsewhere", confirm):
            _, result, _ = self.search(query_text=w, semantic_text="the deployment stalled overnight")
        execution = result["coverage"]["execution"]
        proposed = [p.split(":")[0] for p in result["groups"]["similarity_only"]]
        self.assertNotIn(target, proposed)
        withheld = [s for s in execution["skipped"] if s["route"] == "similarity" and s["part"] == "proposals"]
        self.assertTrue(withheld and withheld[0]["reason"] == "work_budget" and withheld[0]["chunks"] >= 1,
                        execution["skipped"])
        self.assertEqual(execution["similarity"]["status"], "partial")
        self.assertIn("work_budget", execution["events"])

    def test_R3_8_coordination_matching_stops_at_the_checkpoint(self):
        w = word()
        authored = self.put(f"{w} authored text")
        self.build()
        created = self.create(key=f"label {w}", kind="commitment", value=f"deliver the {w} report")
        now, fake = self.frozen()
        native = search._matches

        def matches(execution):
            now[0] = 10 ** 6        # the budget runs out after the routes, before coordination records
            return native(execution)
        with patch.object(search, "time", fake), patch.object(search, "WORK_BUDGET", 1.0), \
                patch.object(search, "_matches", matches), self.one_block():
            _, result, _ = self.search(query_text=w)
        execution = result["coverage"]["execution"]
        stopped = [s for s in execution["skipped"] if s["part"] == "coordination records"]
        self.assertTrue(stopped and stopped[0]["reason"] == "work_budget" and stopped[0]["records"] >= 1,
                        execution["skipped"])
        self.assertNotIn(created["revision_id"], result["groups"]["exact"])
        self.assertNotEqual(execution["total"]["status"], "exact")
        # What was checked before the stop is kept, and the record waits for the next window (R4-1).
        self.assertIn(authored, result["groups"]["exact"])
        self.assertIsNotNone(result["continuation_token"])
        _, later, _ = self.search(query_text="ignored", continuation_token=result["continuation_token"])
        self.assertIn(created["revision_id"], later["groups"]["exact"])

    def stopping_reads(self, at):
        """A frozen clock that passes the deadline on read number ``at``."""
        now, fake = self.frozen()
        reads = [0]
        native = self.jobs.read

        def read(conn, span):
            reads[0] += 1
            if reads[0] == at:
                now[0] = 10 ** 6
            return native(conn, span)
        return fake, read

    def walk_from(self, first):
        seen, result, self._walks = list(first["groups"]["exact"]), first, 0
        while result["continuation_token"] and self.bounded():
            _, result, _ = self.search(query_text="ignored", continuation_token=result["continuation_token"])
            seen += result["groups"]["exact"]
        return seen, result

    def five(self, w):
        revisions = [self.put(f"{w} segment {k}") for k in range(3)]
        self.build()
        return revisions + [self.put(f"{w} delta {k}") for k in range(2)]

    def test_R5_1_a_stop_in_the_first_window_offers_a_continuation(self):
        w = word()
        revisions = self.five(w)
        # Blocks grow (here from one item), so wherever the budget runs out, an earlier block is
        # complete and the window resumes after it (R5-1): every read is a possible stop.
        for at in (1, 2, 3):
            with self.subTest(at=at):
                fake, read = self.stopping_reads(at)
                with patch.object(search, "time", fake), patch.object(search, "WORK_BUDGET", 1.0), \
                        patch.object(search, "FIRST_BLOCK_ITEMS", 1), patch.object(self.jobs, "read", read):
                    _, first, _ = self.search(query_text=w)
                    self.assertIn("work_budget", first["coverage"]["execution"]["events"])
                    self.assertIsNotNone(first["continuation_token"])
                    seen, _ = self.walk_from(first)
                self.assertEqual(sorted(seen), sorted(revisions))
                self.assertEqual(len(seen), len(set(seen)))

    def test_R5_1_a_stop_before_generation_keeps_what_it_found(self):
        w = word()
        target = self.put(f"{w} named record")
        self.build()
        now, fake = self.frozen()
        native = search._identifiers

        def identifiers(*args, **kwargs):
            native(*args, **kwargs)
            now[0] = 10 ** 6        # the budget runs out before the first block
        # A first block of one group: nothing of the stream was decided and there is no smaller
        # block to continue with, so the window keeps what it found and is budget-limited (a
        # stated limit, I-207; F-I11AR2-05 halves a first block of more groups).
        with patch.object(search, "time", fake), patch.object(search, "WORK_BUDGET", 1.0), \
                patch.object(search, "_identifiers", identifiers), patch.object(search, "FIRST_BLOCK_ITEMS", 1):
            _, result, _ = self.search(query_text=f"{w} {target}")
        execution = result["coverage"]["execution"]
        self.assertEqual(result["groups"]["exact"], [target])
        self.assertIn("work_budget", execution["events"])
        self.assertEqual(execution["total"]["status"], "lower_bound")
        self.assertIsNone(result["continuation_token"])
        for part in execution["skipped"]:                         # every field present (R4-6)
            self.assertTrue({"parts", "records", "chunks", "candidates"} <= part.keys(), part)
        self.assertIn("withheld_as_exact_elsewhere", execution["similarity"])

    def test_R4_2_an_identifier_below_the_cursor_is_released_after_a_budget_stop(self):
        w = word()
        target = self.put("a record without the search word")
        matches = [self.put(f"{w} match {k}") for k in range(3)]
        self.build()
        fake, read = self.stopping_reads(2)
        with patch.object(search, "time", fake), patch.object(search, "WORK_BUDGET", 1.0), \
                patch.object(search, "BLOCK_ITEMS", 1), patch.object(self.jobs, "read", read):
            _, first, _ = self.search(query_text=f"{w} {target}")
            seen, last = self.walk_from(first)
        self.assertIn(target, seen)
        self.assertEqual(sorted(seen), sorted([target] + matches))
        self.assertEqual(len(seen), len(set(seen)))

    def test_R4_2_an_identifier_keyed_past_a_capped_window_waits_for_its_window(self):
        w = word()
        matches = [self.put(f"{w} match {k}") for k in range(4)]
        target = self.put("a later record without the search word")
        self.build()
        with patch.object(search, "CANDIDATE_CAP", 2), patch.object(search, "BLOCK_ITEMS", 1):
            _, first, _ = self.search(query_text=f"{w} {target}")
            seen, _ = self.walk_from(first)
        self.assertEqual(sorted(seen), sorted(matches + [target]))
        self.assertEqual(len(seen), len(set(seen)))

    def test_R4_3_a_cap_cut_never_separates_a_rendering_from_its_source(self):
        # Sources with renderings that match only in copied text; pairs are made until one
        # rendering sorts after its source, then one more plain source follows. In one block with a
        # cap of one, every window trims after its first source, so a cut falls after each source
        # but the last: the rendering is left behind unless every cut ends its group (R6-6).
        sources, renderings = [], []
        while not any(r > s for s, r in zip(sources, renderings)):
            self.assertLess(len(sources), 30)
            sources.append(self.put(f"He fixed it yesterday at the office, case {len(sources)}."))
            renderings.append(self.rendering(sources[-1]))
        sources.append(self.put("He fixed it yesterday at the office, the last case."))
        self.build()
        with patch.object(search, "CANDIDATE_CAP", 1), self.one_block():
            _, first, _ = self.search(query_text="fixed yesterday")
            seen, _ = self.walk_from(first)
        self.assertEqual(sorted(seen), sorted(sources))
        self.assertFalse(set(seen) & set(renderings))

    def test_R6_2_identifier_hits_keyed_ahead_do_not_shorten_windows(self):
        w = word()
        plain = [self.put(f"{w} plain {k}") for k in range(6)]
        named = [self.put(f"a later named record {k}") for k in range(3)]
        self.build()
        with patch.object(search, "CANDIDATE_CAP", 2), patch.object(search, "FIRST_BLOCK_ITEMS", 1):
            _, first, _ = self.search(query_text=" ".join([w] + named))
            seen, _ = self.walk_from(first)
            windows = self._walks
        self.assertEqual(sorted(seen), sorted(plain + named))
        self.assertEqual(len(seen), len(set(seen)))
        # Two candidates per window: about five windows, not one per group.
        self.assertLessEqual(windows, 6, windows)

    def test_R6_5_an_unordered_window_keeps_the_cap_and_names_what_it_trims(self):
        named = [self.put(f"a named record {k}") for k in range(3)]
        self.build()
        now, fake = self.frozen()
        native = search._identifiers

        def identifiers(*args, **kwargs):
            native(*args, **kwargs)
            now[0] = 10 ** 6        # the budget runs out before the first block
        with patch.object(search, "time", fake), patch.object(search, "WORK_BUDGET", 1.0), \
                patch.object(search, "CANDIDATE_CAP", 2), patch.object(search, "_identifiers", identifiers), \
                patch.object(search, "FIRST_BLOCK_ITEMS", 1):       # a one-group first block: terminal
            _, result, _ = self.search(query_text=" ".join(named))
        execution = result["coverage"]["execution"]
        self.assertEqual(len(result["groups"]["exact"]), 2)
        self.assertIn("candidate_cap", execution["events"])
        trimmed = [s for s in execution["skipped"] if s["part"] == "checked candidates after the cap"]
        self.assertTrue(trimmed and trimmed[0]["candidates"] == 1, execution["skipped"])

    def test_R7_2_an_unordered_trim_counts_after_the_group_cut(self):
        plain = self.put("a plain named record")
        source = self.put("He fixed it yesterday at the office.")
        rendering = self.rendering(source)
        self.build()
        now, fake = self.frozen()
        native = search._identifiers

        def identifiers(*args, **kwargs):
            native(*args, **kwargs)
            now[0] = 10 ** 6        # the budget runs out before the first block
        # Keys: plain < source < its rendering, the last two one group. A cap of two falls inside
        # that group, so the cut keeps one and trims two (R7-2).
        with patch.object(search, "time", fake), patch.object(search, "WORK_BUDGET", 1.0), \
                patch.object(search, "CANDIDATE_CAP", 2), patch.object(search, "_identifiers", identifiers), \
                patch.object(search, "FIRST_BLOCK_ITEMS", 1):       # a one-group first block: terminal
            _, result, _ = self.search(query_text=f"{plain} {source} {rendering}")
        execution = result["coverage"]["execution"]
        self.assertEqual(result["groups"]["exact"], [plain])
        trimmed = [s for s in execution["skipped"] if s["part"] == "checked candidates after the cap"]
        self.assertTrue(trimmed and trimmed[0]["candidates"] == 2, execution["skipped"])


class RepairsFiveAlone(SearchCase):
    """R4-1 in a tenant of its own: no other test's record holds a lower key, so the first
    undecided key is this test's, and a clamp at the block start is told apart (round fourteen)."""

    frozen = RepairsFive.frozen
    stopping_reads = RepairsFive.stopping_reads
    walk_from = RepairsFive.walk_from
    five = RepairsFive.five
    bounded = SearchCase.bounded

    def test_R4_1_a_stop_inside_a_block_resumes_at_the_first_undecided_key(self):
        w = word()
        revisions = self.five(w)
        # Reads: r3, r4 (delta), then r0, r1; the budget runs out on the fourth, leaving r2.
        fake, read = self.stopping_reads(4)
        with patch.object(search, "time", fake), patch.object(search, "WORK_BUDGET", 1.0), \
                patch.object(self.jobs, "read", read):
            _, first, _ = self.search(query_text=w)
            # The tenant holds only these records, so r2 is the first undecided key: the first
            # window is r0, r1, and the walk reaches everything once.
            self.assertTrue(set(first["groups"]["exact"]) <= set(revisions[:2]), first["groups"]["exact"])
            self.assertIsNotNone(first["continuation_token"])
            # The groups decided before the first undecided key are released, not re-found by a
            # halved first block: clamping at the block start would release nothing (R4-1; since
            # F-I11AR2-05 a stop at the block start halves it).
            self.assertTrue(first["groups"]["exact"], first)
            seen, _ = self.walk_from(first)
        self.assertEqual(sorted(seen), sorted(revisions))
        self.assertEqual(len(seen), len(set(seen)))


class RepairsSix(SearchCase):
    """Repairs from the sixth and seventh (Claude) review rounds, not independent: R6-1, R7-1.
    A class of its own, so its tenant holds no other coordination record."""

    def stopped_search(self, w):
        now = [0.0]
        fake = type("Clock", (), {"monotonic": staticmethod(lambda: now[0])})
        native = search._population

        def population(*args, **kwargs):
            out = native(*args, **kwargs)
            now[0] = 10 ** 6        # the budget runs out before the coordination population
            return out
        with patch.object(search, "time", fake), patch.object(search, "WORK_BUDGET", 1.0), \
                patch.object(search, "_population", population):
            _, result, text = self.search(query_text=w)
        execution = result["coverage"]["execution"]
        parts = [s for s in execution["skipped"] if s["route"] == "coordination"]
        return parts, execution["coordination_records"], text

    def test_R6_1_R7_1_a_stopped_coordination_population_shows_nothing_of_hidden_records(self):
        w = word()
        self.put(f"{w} authored text")
        self.build()
        without = self.stopped_search(w)
        hidden = self.create(key=f"label {w}", kind="commitment", value=f"deliver the {w} report")
        self.embargo(hidden["revision_id"])
        with_hidden = self.stopped_search(w)
        # The two worlds differ only by a record this reader may not read: coverage is the same,
        # its presence, scope, count and status alike (F-46 item 2, D2 §7.2 item 3, T167).
        self.assertEqual(without[0], with_hidden[0])
        self.assertEqual(without[1], with_hidden[1])
        self.assertTrue(without[0] and without[0][0]["scope"] is None and without[0][0]["records"] is None,
                        without[0])


    def test_R8_2_a_tagged_record_no_reader_may_read_leaves_coverage_unchanged(self):
        readable = self.put("deployment notes for #42")
        self.build()
        self.build(tier="E2")

        def answer():
            _, result, text = self.search(query_text="deployment #42")
            execution = result["coverage"]["execution"]
            return (result["groups"]["exact"], [s for s in execution["skipped"] if s["route"] != "similarity"],
                    execution["total"], execution["evaluated"], result["absence"])
        without = answer()
        hidden = self.put("deployment draft for #42, embargoed")
        self.embargo(hidden)
        self.build()
        self.build(tier="E2")           # one segment now holds the readable and the embargoed record
        # A record whose tags no reader can satisfy stays out of E2, so the segment stays usable and
        # the two worlds answer alike (R8-2; F-46 item 2, D2 §7.2 item 3, T148).
        self.assertEqual(answer(), without)
        self.assertIn(readable, without[0])
        manifest, = self.sql(
            "SELECT m.input_coverage FROM canonical.processing p"
            " JOIN canonical.input_manifest m ON p.input_manifest_ref = m.manifest_id"
            " WHERE p.processing_kind = 'e2_rule_extraction' ORDER BY m.commit_position DESC LIMIT 1")[0]
        self.assertIn(hidden, [e["revision_id"] for e in manifest.get("excluded", [])], manifest)


class AstraTwo(SearchCase):
    """Repairs from the independent (Astra) round two review of 11a: F-I11AR2-01 to -05.
    A class of its own, so its tenant holds no other coordination record."""

    frozen = RepairsFive.frozen
    stopping_reads = RepairsFive.stopping_reads
    walk_from = RepairsFive.walk_from
    five = RepairsFive.five

    def coverage_when_the_open_passes_the_deadline(self, w):
        """Search with the clock passing the deadline as the readable record's value is opened."""
        now, fake = self.frozen()
        native = search.coordination._open

        def opened(conn, committer, revision, kind, sealed):
            out = native(conn, committer, revision, kind, sealed)
            if kind == "coordination":
                now[0] = 10 ** 6
            return out
        with patch.object(search, "time", fake), patch.object(search, "WORK_BUDGET", 1.0), \
                patch.object(search.coordination, "_open", opened):
            envelope, result, _ = self.search(query_text=w)
        execution = result["coverage"]["execution"]
        return (envelope["status"], execution["events"], execution["coordination_records"], execution["total"],
                [s for s in execution["skipped"] if s["route"] == "coordination"], result["absence"],
                result["continuation_token"] is None)

    def test_F_I11AR2_01_trailing_hidden_rows_leave_a_stopped_population_unchanged(self):
        w = word()
        self.create(key=f"label {w}", kind="commitment", value=f"deliver the {w} report")
        without = self.coverage_when_the_open_passes_the_deadline(w)
        # 256 records this reader may not read, after the readable one: the scan's 256th-row check
        # falls among them. The deadline was passed at the same readable operation, so the
        # coverage must not show whether that check ran (F-46 item 2, T167; F-I11AR2-01).
        for k in range(256):
            # Written by direct entry, which no task allowance bounds (§10.10), so the session's
            # allowance is left for the searches.
            hidden = self.create(self.owner, key=f"hidden {w} {k}", kind="commitment", value=f"hidden {k}")
            self.embargo(hidden["revision_id"])
        with_hidden = self.coverage_when_the_open_passes_the_deadline(w)
        self.assertEqual(without, with_hidden)
        self.assertEqual(without[2]["status"], "lower_bound", without)
        parts = without[4]
        self.assertTrue(parts and parts[0]["scope"] is None and parts[0]["records"] is None, parts)



class AstraTwoOther(SearchCase):
    """F-I11AR2-02 to -04, in a tenant of their own (the -01 test adds 257 coordination records)."""

    frozen = RepairsFive.frozen

    def test_F_I11AR2_02_a_readable_record_whose_key_is_unreadable_is_never_a_silent_absence(self):
        w = word()
        made = self.create(key=f"label {w}", kind="commitment", value=f"deliver the {w} report")
        _, shown, _ = self.search(query_text=w)
        self.assertIn(made["revision_id"], shown["groups"]["exact"])
        key_revision, = self.sql("SELECT revision_id FROM canonical.key_registry_entry WHERE key_id = %s",
                                 (made["key_id"],))[0]
        self.embargo(key_revision)
        other = self.create(key=f"other {w}", kind="commitment", value=f"the second {w} report")
        other_key, = self.sql("SELECT revision_id FROM canonical.key_registry_entry WHERE key_id = %s",
                              (other["key_id"],))[0]
        self.embargo(other_key)
        envelope, result, text = self.search(query_text=w)
        execution = result["coverage"]["execution"]
        self.assertEqual(result["groups"]["exact"], [])
        self.assertIsNone(result["absence"])
        self.assertEqual(execution["total"]["status"], "unknown")        # incomplete, no cap (I-204)
        part = [s for s in execution["skipped"] if s["reason"] == "key_unavailable"]
        # Named without its scope or anything of the hidden key (F-I11AR2-02).
        self.assertEqual(part, [{"candidates": None, "chunks": None, "part": "coordination records", "reason":
                                 "key_unavailable", "records": 2, "route": "coordination", "scope": None,
                                 "spans": None, "parts": None}], execution["skipped"])
        self.assertEqual(execution["coordination_records"]["status"], "lower_bound")     # R10-5
        self.assertNotIn(f"label {w}", text)

    def test_F_I11AR2_04_the_query_embedding_gets_only_what_the_exact_routes_left(self):
        w = word()
        target = self.put(f"{w} note")
        self.build()
        self.build(tier="A")              # no query is embedded without a tier that can use it (F-CT3-02)
        now, fake = self.frozen()
        native = search.embedding.request_vector
        given = []

        def slow(binding, processing, text, version=None, remaining=None):
            given.append(remaining)
            out = native(binding, processing, text, version, remaining=None)
            now[0] += 0.8                 # longer than orientation's whole 0.2 s cap
            return out

        def cut(binding, processing, text, version=None, remaining=None):
            given.append(remaining)
            now[0] += remaining           # the inference runs out the remaining allowance
            raise search.UpmsError("processing_deferred", reason="embedding_timeout")
        caps = {**search.CLASS_CAPS, "orientation": (0.2, 2_000, 50_000), "recall": (1.0, 6_000, 50_000)}
        for cls, inference, reason in (("orientation", slow, None), ("orientation", cut, "work_budget"),
                                       ("recall", cut, "work_budget")):
            with self.subTest(cls=cls, reason=reason), patch.object(search, "time", fake), \
                    patch.object(search, "WORK_BUDGET", 2.0), patch.dict(search.CLASS_CAPS, caps), \
                    patch.object(search.embedding, "request_vector", inference):
                given.clear()
                envelope, result, _ = self.search(query_text=w, consequence_class=cls)
            execution = result["coverage"]["execution"]
            # The exact routes ran first under the whole cap and found the record; the inference
            # was given only what they left, and what it spent stops the similarity route alone
            # (D2 §7.4; F-I11AR2-04, R10-1).
            self.assertIn(target, result["groups"]["exact"], execution)
            self.assertTrue(given and 0 < given[0] <= caps[cls][0], given)
            self.assertIn("work_budget", execution["events"])
            self.assertEqual(envelope["status"], "budget_limited")
            if reason is not None:
                self.assertEqual(execution["similarity"]["reason"], reason)

    def test_F_I11AR2_03_a_page_no_item_fits_offers_a_call_that_obtains_it(self):
        w = word()
        target = self.put(f"{w} note")
        self.build()
        # With orientation's structure limit below a one-item answer's structure (about 1,950,
        # measured), the recovery call re-issues the recorded plan by reference, at the smallest
        # class whose limits hold the page, and states the page's memory text (I-212, D-186).
        with patch.dict(search.STRUCTURE_LIMITS, {"orientation": 1_500}):
            envelope, result, _ = self.search(query_text=w, consequence_class="orientation", page_size=1)
        self.assertIsNone(result)
        self.assertEqual(envelope["status"], "budget_limited")
        call, = envelope["next_calls"]
        self.assertEqual(call["tool"], "upms_search")
        self.assertEqual(set(call["args"]), {"plan_ref", "page_size", "consequence_class"})
        self.assertEqual(call["args"]["consequence_class"], "recall")
        envelope, result, _ = self.search(**call["args"])
        self.assertEqual(result["groups"]["exact"], [target], envelope)
        self.assertEqual(envelope["bounds"]["class_limit"], search.CLASS_CAPS["recall"][2])
        self.assertEqual(envelope["sizes"]["content_ref"], call["estimated_content_ref"])
        plan, = self.sql("SELECT fields FROM canonical.plan WHERE plan_id = %s", (result["plan_ref"],))[0]
        self.assertEqual(plan["reissue_of"], call["args"]["plan_ref"])
        # A max_content below the page's memory text: the re-issue at the class's own limits.
        envelope, result, _ = self.search(query_text=w, page_size=1, max_content=1)
        self.assertIsNone(result)
        call, = envelope["next_calls"]
        self.assertNotIn("consequence_class", call["args"])
        envelope, result, _ = self.search(**call["args"])
        self.assertEqual(result["groups"]["exact"], [target], envelope)
        # A re-issue changes only the class and page size, of a plan this session recorded.
        self.assertEqual(self.refusal(plan_ref=call["args"]["plan_ref"], query_text=w),
                         {"error": "plan_invalid", "reason": "plan_ref"})
        self.assertEqual(self.refusal(plan_ref=new_id()), {"error": "plan_invalid", "reason": "plan_ref"})



class AstraTwoWindows(SearchCase):
    """F-I11AR2-05, in a tenant of its own so its stream holds only these tests' records."""

    frozen = RepairsFive.frozen
    stopping_reads = RepairsFive.stopping_reads
    walk_from = RepairsFive.walk_from
    five = RepairsFive.five

    def test_F_I11AR2_05_a_stop_in_the_first_group_continues_with_a_smaller_first_block(self):
        w = word()
        revisions = self.five(w)
        # The budget runs out on the first read (the delta's first span): every group of the first
        # block is left undecided, the first group too. The window releases nothing and continues
        # at the same place with half the block's groups, so the walk reaches everything once.
        fake, read = self.stopping_reads(1)
        with patch.object(search, "time", fake), patch.object(search, "WORK_BUDGET", 1.0), \
                patch.object(self.jobs, "read", read):
            _, first, _ = self.search(query_text=w)
            execution = first["coverage"]["execution"]
            self.assertIn("work_budget", execution["events"])
            self.assertEqual(first["groups"]["exact"], [])
            self.assertIsNotNone(first["continuation_token"])
            # The first window served no proposals (the budget had run out), so the next window,
            # at the same place, is the proposal window (R10-4).
            self.assertEqual(execution["similarity"]["reason"], "work_budget")
            _, second, _ = self.search(query_text="ignored", continuation_token=first["continuation_token"])
            self.assertNotEqual(second["coverage"]["execution"]["similarity"]["status"], "first_window_only")
            seen, _ = self.walk_from(first)
        self.assertEqual(sorted(seen), sorted(revisions))
        self.assertEqual(len(seen), len(set(seen)))

    def test_F_I11AR2_05_every_window_stopping_in_its_first_group_still_ends(self):
        w = word()
        revisions = self.five(w)
        # Every window stops on its first read: a stop in the first group halves the first block,
        # a later stop resumes with that smaller block, so the chain ends, never repeating a window.
        now, fake = self.frozen()
        native = self.jobs.read

        def read(conn, span):
            now[0] += 10 ** 6
            return native(conn, span)
        tokens_seen, first_blocks, execute = [], [], search.execute

        def spied(*args, **kwargs):
            first_blocks.append(kwargs.get("first_block"))
            return execute(*args, **kwargs)
        with patch.object(search, "time", fake), patch.object(search, "WORK_BUDGET", 1.0), \
                patch.object(self.jobs, "read", read), patch.object(search, "execute", spied):
            _, result, _ = self.search(query_text=w)
            seen = list(result["groups"]["exact"])
            while result["continuation_token"] and self.bounded(30):
                tokens_seen.append(result["continuation_token"])
                _, result, _ = self.search(query_text="ignored", continuation_token=result["continuation_token"])
                seen += result["groups"]["exact"]
        self.assertIsNone(result["continuation_token"])
        self.assertEqual(sorted(seen), sorted(revisions))
        # Once a first block was halved, every later window starts with a set first block: a
        # resumed window keeps the smaller block rather than the default (no cap stop here).
        shrunk = [b is not None for b in first_blocks]
        self.assertIn(True, shrunk, first_blocks)
        self.assertNotIn(False, shrunk[shrunk.index(True):], first_blocks)

    def test_R10_2_a_stop_in_the_fixed_work_is_not_halved(self):
        w = word()
        self.five(w)
        now, fake = self.frozen()
        native = search._population

        def population(*args, **kwargs):
            out = native(*args, **kwargs)
            now[0] = 10 ** 6        # eligibility uses up the cap, before any block is evaluated
            return out
        with patch.object(search, "time", fake), patch.object(search, "WORK_BUDGET", 1.0), \
                patch.object(search, "_population", population):
            _, result, _ = self.search(query_text=w)
        execution = result["coverage"]["execution"]
        # A smaller first block costs the same fixed work, so halving would not progress: the
        # window is the terminal, budget-limited one that I-207 states (R10-2).
        self.assertIn("work_budget", execution["events"])
        self.assertIsNone(result["continuation_token"])
        self.assertEqual(execution["total"]["status"], "lower_bound")


class AstraTwoProposals(SearchCase):
    """R11-1 to R11-3: owed proposals with an A tier built, in a tenant of its own."""

    frozen = RepairsFive.frozen
    stopping_reads = RepairsFive.stopping_reads
    bounded = SearchCase.bounded

    def corpus(self, w, n=6, similar=0):
        """``n`` records the query word matches, and ``similar`` like them that no exact route does."""
        revisions = [self.put(f"{w} deployment note {k}") for k in range(n)]
        for k in range(similar):
            self.put(f"deployment note about the staging rollout {k}")
        self.build()
        self.build(tier="A")
        return revisions

    def walk(self, first, **patches):
        windows, result, self._walks = [first], first, 0
        while result["continuation_token"] and self.bounded():
            _, result, _ = self.search(query_text="ignored", continuation_token=result["continuation_token"])
            windows.append(result)
        return windows

    def cutting(self, times):
        """An inference the cap cuts ``times`` times, then the model's own."""
        native, calls = search.embedding.request_vector, [0]
        now, fake = self.frozen()

        def inference(binding, processing, text, version=None, remaining=None):
            calls[0] += 1
            if calls[0] <= times:
                now[0] += remaining
                raise search.UpmsError("processing_deferred", reason="embedding_timeout")
            return native(binding, processing, text, version, remaining=None)
        return fake, inference

    def assert_never_both(self, windows, revisions):
        exact = [r for window in windows for r in window["groups"]["exact"]]
        proposed = {r.split(":")[0] for window in windows for r in window["groups"]["similarity_only"]}
        self.assertEqual(sorted(exact), sorted(revisions))
        self.assertFalse(proposed & set(exact), (proposed, exact))

    def test_R12_1_past_the_first_cursor_no_window_proposes_and_each_says_so(self):
        w = word()
        revisions = self.corpus(w)
        named = self.put("budget figures for the quarter")          # found by the identifier route only
        self.build()
        self.build(tier="A")
        fake, inference = self.cutting(1)
        # The cap cuts the first window's vector; a cap of two candidates and one item per page give
        # several windows past the first cursor, each paged. (A page of a window a read stop cut
        # re-runs without that stop and is refused, as I-207 states, so the cut is the vector's.)
        with patch.object(search, "time", fake), patch.object(search.embedding, "request_vector", inference), \
                patch.object(search, "CANDIDATE_CAP", 2):
            _, first, _ = self.search(query_text=f"{w} {named}", page_size=1)
            self.assertTrue(first["groups"]["exact"], first["coverage"]["execution"])
            self.assertEqual(first["coverage"]["execution"]["similarity"]["reason"], "work_budget")
            windows = self.walk(first)
        # The first window's proposals were cut, and every later window is past the first cursor:
        # none proposes, and each says that no window served proposals (R11-1, R12-1).
        # The first window's pages replay its cut; every page after them is a later window's.
        reasons = [window["coverage"]["execution"]["similarity"]["reason"] for window in windows]
        first_pages = next(k for k, reason in enumerate(reasons) if reason != "work_budget")
        self.assertGreaterEqual(len(windows) - first_pages, 3, reasons)        # later windows, paged
        for window in windows:
            self.assertEqual(window["groups"]["similarity_only"], [])
        for window in windows[first_pages:]:
            similarity = window["coverage"]["execution"]["similarity"]
            self.assertEqual((similarity["status"], similarity["reason"]), ("unevaluated", "first_window_unevaluated"))
        self.assert_never_both(windows, revisions + [named])

    def test_R12_1_a_window_whose_proposals_were_cut_ends_with_them_unevaluated(self):
        w = word()
        revisions = self.corpus(w)
        fake, inference = self.cutting(1)
        with patch.object(search, "time", fake), patch.object(search.embedding, "request_vector", inference):
            _, first, _ = self.search(query_text=w)
            windows = self.walk(first)
        # The window's pages (the content bound pages it) replay the cut; no window serves the
        # proposals afterwards, and the walk ends with every exact item (R11-2 withdrawn, R12-1).
        for window in windows:
            self.assertEqual(window["groups"]["similarity_only"], [])
            self.assertEqual(window["coverage"]["execution"]["similarity"]["reason"], "work_budget")
        self.assert_never_both(windows, revisions)

    def test_R13_2_a_vector_refused_for_another_cause_is_replayed_and_stated_by_later_windows(self):
        w = word()
        revisions = self.corpus(w, n=4)
        native, calls = search.embedding.request_vector, [0]

        def inference(binding, processing, text, version=None, remaining=None):
            calls[0] += 1
            if calls[0] == 1:          # a capture holds the ordinary lane during the first window
                raise search.UpmsError("processing_deferred", reason="capture_priority")
            return native(binding, processing, text, version, remaining=None)
        with patch.object(search.embedding, "request_vector", inference), patch.object(search, "CANDIDATE_CAP", 2):
            _, first, _ = self.search(query_text=w, page_size=1)
            self.assertEqual(first["coverage"]["execution"]["similarity"]["reason"], "capture_priority")
            self.assertEqual(first["budget"]["internal_tokens"]["value"], 0)    # refused before it ran
            windows = self.walk(first)
        # The window's second page replays the refusal rather than serving the vector now; every
        # later window says no window served proposals (R13-2).
        self.assertEqual(windows[1]["coverage"]["execution"]["similarity"]["reason"], "capture_priority")
        later = [window for window in windows if window["coverage"]["execution"]["similarity"]["reason"]
                 not in ("capture_priority",)]
        self.assertTrue(later)
        for window in later:
            self.assertEqual(window["coverage"]["execution"]["similarity"]["reason"], "first_window_unevaluated")
        self.assert_never_both(windows, revisions)

    def test_R13_5_a_shrunk_window_at_the_first_cursor_serves_the_cut_proposals(self):
        w = word()
        revisions = self.corpus(w, n=3, similar=3)
        revisions += [self.put(f"{w} deployment delta {k}") for k in range(2)]      # read on evaluation
        fake, read = self.stopping_reads(1)
        with patch.object(search, "time", fake), patch.object(search, "WORK_BUDGET", 1.0), \
                patch.object(self.jobs, "read", read):
            _, first, _ = self.search(query_text=w)
            self.assertEqual(first["groups"]["exact"], [])                      # shrunk: nothing released
            windows = self.walk(first)
        # The next window, still at the first cursor, serves the proposals the cap cut: records
        # like the matches that no exact route finds; and no later window serves any (R10-4).
        served = [k for k, window in enumerate(windows) if window["groups"]["similarity_only"]]
        self.assertTrue(served, [window["coverage"]["execution"]["similarity"] for window in windows])
        self.assertEqual(windows[served[0]]["coverage"]["execution"]["similarity"]["status"] in
                         ("evaluated", "partial"), True)
        self.assert_never_both(windows, revisions)

    def test_R11_3_the_pages_of_a_window_whose_vector_was_cut_replay_the_cut(self):
        w = word()
        revisions = self.corpus(w, n=3)
        fake, inference = self.cutting(1)
        with patch.object(search, "time", fake), patch.object(search.embedding, "request_vector", inference):
            envelope, first, _ = self.search(query_text=w, page_size=1)
            self.assertEqual(first["coverage"]["execution"]["similarity"]["reason"], "work_budget")
            # Page 2 would compute the vector now; it replays the cut instead, so it is not refused.
            envelope, second, _ = self.search(query_text="ignored", continuation_token=first["continuation_token"])
        self.assertIsNone(envelope["error"], envelope)
        self.assertEqual(second["coverage"]["execution"]["similarity"]["reason"], "work_budget")
        self.assertEqual(len(set(first["groups"]["exact"]) | set(second["groups"]["exact"])), 2)


class AstraThree(SearchCase):
    """Repairs from the independent (Astra) round three review of 11a: F-I11AR3-01 and -02.
    A class of its own, so its tenant holds only these records."""

    bounded = SearchCase.bounded
    corpus = AstraTwoProposals.corpus
    walk = AstraTwoProposals.walk
    assert_never_both = AstraTwoProposals.assert_never_both

    def walk_checked(self, first):
        """The walk, failing on the first refused call with its envelope."""
        windows, result, self._walks = [first], first, 0
        while result["continuation_token"] and self.bounded():
            envelope, result, _ = self.search(query_text="ignored", continuation_token=result["continuation_token"])
            self.assertIsNone(envelope["error"], (len(windows), envelope))
            self.assertIsNotNone(result, (len(windows), envelope))
            windows.append(result)
        return windows

    @staticmethod
    def similarity_of(window):
        execution = window["coverage"]["execution"]
        return (execution["similarity"]["status"], execution["similarity"]["reason"],
                [s["reason"] for s in execution["skipped"] if s["route"] == "similarity"])

    def test_F_I11AR3_01_an_unbuilt_A_tier_is_stated_by_every_later_window(self):
        w = word()
        revisions = [self.put(f"{w} deployment note {k}") for k in range(6)]
        self.build()
        # No ready A tier (other tests of this class build one): nothing could be compared, so no
        # inference runs (F-CT3-02), and the tier is named as unbuilt.
        with patch.object(search, "CANDIDATE_CAP", 2), \
                patch.object(search.similarity, "ready_scopes", lambda *args, **kwargs: set()):
            _, first, _ = self.search(query_text=w, page_size=1)
            self.assertEqual(self.similarity_of(first), ("partial", None, ["a_unbuilt"]))
            self.assertEqual(first["budget"]["internal_tokens"]["value"], 0)
            windows = self.walk(first)
        # Pages of the first window recompute it and name the unbuilt tier; every later window
        # says that the proposal window evaluated no similarity, never "first window only", down
        # to the last, complete exact window (F-I11AR3-01).
        states = [self.similarity_of(window) for window in windows]
        later = [s for s in states if s[0] != "partial"]
        self.assertGreaterEqual(len(later), 3, states)
        for state in states:
            self.assertIn(state, [("partial", None, ["a_unbuilt"]),
                                  ("unevaluated", "first_window_unevaluated", ["first_window_unevaluated"])], states)
        self.assertEqual(states[-1][0], "unevaluated", states)
        self.assert_never_both(windows, revisions)

    def test_F_I11AR3_01_a_partly_read_A_tier_is_stated_by_every_later_window(self):
        w = word()
        revisions = self.corpus(w)
        native = search.similarity.published_vectors

        def vectors(*args, **kwargs):
            yield from native(*args, **kwargs)
            yield replace(kwargs["catalog"][0], identity=new_id()), "missing", ()
        with patch.object(search, "CANDIDATE_CAP", 2), patch.object(search.similarity, "published_vectors", vectors):
            _, first, _ = self.search(query_text=w, page_size=1)
            self.assertEqual(self.similarity_of(first), ("partial", None, ["missing"]))
            windows = self.walk(first)
        # Part of the A tier was compared: later windows say the proposal window was partial.
        states = [self.similarity_of(window) for window in windows]
        later = [s for s in states if s[2] != ["missing"]]
        self.assertGreaterEqual(len(later), 3, states)
        for state in later:
            self.assertEqual(state, ("partial", "first_window_partial", ["first_window_partial"]), states)
        self.assert_never_both(windows, revisions)


    def test_R16_1_a_segment_that_fails_while_read_leaves_later_windows_unevaluated(self):
        w = word()
        revisions = self.corpus(w)
        native = search.similarity.published_vectors

        def vectors(*args, **kwargs):
            for segment, problem, rows in native(*args, **kwargs):
                def failing():
                    # The rows are read lazily: the segment's key or body fails before any vector.
                    raise search.UpmsError("payload_unavailable", reason="embedding_segment")
                    yield
                yield segment, problem, (rows if problem is not None else failing())
        with patch.object(search, "CANDIDATE_CAP", 2), patch.object(search.similarity, "published_vectors", vectors):
            _, first, _ = self.search(query_text=w, page_size=1)
            status, _, reasons = self.similarity_of(first)
            self.assertEqual((status, set(reasons)), ("partial", {"embedding_segment"}), first["coverage"]["execution"])
            windows = self.walk(first)
        # No vector was read, so every later window says that none was evaluated (R16-1).
        states = [self.similarity_of(window) for window in windows]
        later = [s for s in states if s[0] != "partial"]
        self.assertGreaterEqual(len(later), 3, states)
        for state in later:
            self.assertEqual(state, ("unevaluated", "first_window_unevaluated", ["first_window_unevaluated"]), states)
        self.assert_never_both(windows, revisions)

    def test_R16_2_every_covering_segment_missing_leaves_later_windows_unevaluated(self):
        w = word()
        revisions = self.corpus(w)
        native = search.similarity.published_vectors

        def vectors(*args, **kwargs):
            for segment, _, _ in native(*args, **kwargs):
                yield segment, "missing", ()       # a ready tier whose every covering body is missing
        with patch.object(search, "CANDIDATE_CAP", 2), patch.object(search.similarity, "published_vectors", vectors):
            _, first, _ = self.search(query_text=w, page_size=1)
            status, _, reasons = self.similarity_of(first)
            self.assertEqual((status, set(reasons)), ("partial", {"missing"}))
            windows = self.walk(first)
        states = [self.similarity_of(window) for window in windows]
        later = [s for s in states if s[0] != "partial"]
        self.assertGreaterEqual(len(later), 3, states)
        for state in later:
            self.assertEqual(state, ("unevaluated", "first_window_unevaluated", ["first_window_unevaluated"]), states)
        self.assert_never_both(windows, revisions)

    def test_R16A_1_a_segment_read_to_its_end_without_a_vector_is_partial_for_later_windows(self):
        w = word()
        revisions = self.corpus(w)
        native = search.similarity.published_vectors

        def vectors(*args, **kwargs):
            for segment, problem, rows in native(*args, **kwargs):
                # Read to its end, no row eligible: evaluated, if vacuously.
                yield segment, problem, (rows if problem is not None else iter(()))
            yield replace(kwargs["catalog"][0], identity=new_id()), "missing", ()
        with patch.object(search, "CANDIDATE_CAP", 2), patch.object(search.similarity, "published_vectors", vectors):
            _, first, _ = self.search(query_text=w, page_size=1)
            self.assertEqual(self.similarity_of(first), ("partial", None, ["missing"]))
            self.assertEqual(first["groups"]["similarity_only"], [])
            windows = self.walk_checked(first)
        # A segment read to its end counts as evaluated, so later windows say partial (R16A-1).
        states = [self.similarity_of(window) for window in windows]
        later = [s for s in states if s[1] is not None]
        self.assertGreaterEqual(len(later), 3, states)
        for state in later:
            self.assertEqual(state, ("partial", "first_window_partial", ["first_window_partial"]), states)
        self.assert_never_both(windows, revisions)

class AstraThreeServed(SearchCase):
    """R16-2: a partly read proposal window that served proposals, in a tenant of its own, so only
    the three similar records are proposed and the walk stays within the task allowance."""

    bounded = SearchCase.bounded
    corpus = AstraTwoProposals.corpus
    assert_never_both = AstraTwoProposals.assert_never_both
    walk_checked = AstraThree.walk_checked
    similarity_of = staticmethod(AstraThree.similarity_of)

    def test_R16_2_a_partly_read_window_that_served_proposals_is_partial_for_later_windows(self):
        w = word()
        revisions = self.corpus(w, similar=3)
        native = search.similarity.published_vectors

        def vectors(*args, **kwargs):
            yield from native(*args, **kwargs)
            yield replace(kwargs["catalog"][0], identity=new_id()), "missing", ()
        with patch.object(search, "CANDIDATE_CAP", 2), patch.object(search.similarity, "published_vectors", vectors):
            _, first, _ = self.search(query_text=w, page_size=1)
            windows = self.walk_checked(first)
        # A page of one gives its place to the exact items first, then to the proposals of the same window (D4 §10.10).
        self.assertTrue(any(window["groups"]["similarity_only"] for window in windows
                            if self.similarity_of(window) == ("partial", None, ["missing"])))
        # Proposals were served from part of the A tier: later windows still say it was partial.
        states = [self.similarity_of(window) for window in windows]
        later = [s for s in states if s[1] == "first_window_partial"]
        self.assertGreaterEqual(len(later), 3, states)
        for state in states:
            self.assertIn(state, [("partial", None, ["missing"]),
                                  ("partial", "first_window_partial", ["first_window_partial"])], states)
        self.assert_never_both(windows, revisions)


class AstraThreeEvaluated(SearchCase):
    """F-I11AR3-01's converse, in a tenant of its own: every similarity hit is an exact item."""

    bounded = SearchCase.bounded
    corpus = AstraTwoProposals.corpus
    walk = AstraTwoProposals.walk
    assert_never_both = AstraTwoProposals.assert_never_both
    similarity_of = staticmethod(AstraThree.similarity_of)

    def test_F_I11AR3_01_an_evaluated_first_window_without_proposals_stays_first_window_only(self):
        w = word()
        revisions = self.corpus(w, n=4)
        with patch.object(search, "CANDIDATE_CAP", 2):
            _, first, _ = self.search(query_text=w, page_size=1)
            self.assertEqual(self.similarity_of(first)[0], "evaluated")
            self.assertEqual(first["groups"]["similarity_only"], [])          # every hit is exact
            windows = self.walk(first)
        # A similarity tier evaluated with no proposals is not an omission (F-I11AR3-01).
        later = [self.similarity_of(window) for window in windows if self.similarity_of(window)[0] != "evaluated"]
        self.assertTrue(later)
        for state in later:
            self.assertEqual(state, ("first_window_only", None, []))
        self.assert_never_both(windows, revisions)


class AstraThreePage(SearchCase):
    """F-I11AR3-02, in a tenant of its own: every similarity hit is an exact item."""

    bounded = SearchCase.bounded
    corpus = AstraTwoProposals.corpus
    walk = AstraTwoProposals.walk
    assert_never_both = AstraTwoProposals.assert_never_both
    similarity_of = staticmethod(AstraThree.similarity_of)

    def test_F_I11AR3_02_a_page_whose_recomputed_vector_fails_is_refused_without_proposals(self):
        w = word()
        self.corpus(w, n=2)              # every similarity hit is one of the two exact items
        with patch.object(search, "CANDIDATE_CAP", 2):
            _, first, _ = self.search(query_text=w, page_size=1)
        self.assertEqual(self.similarity_of(first)[0], "evaluated")
        self.assertEqual(first["groups"]["similarity_only"], [])
        self.assertIsNotNone(first["continuation_token"])

        def inference(binding, processing, text, version=None, remaining=None):
            raise search.UpmsError("processing_deferred", reason="capture_priority")
        # Page two recomputes the served vector, and a capture now holds the lane: the exact items
        # and the (empty) proposals are unchanged, but its similarity projection is not, so the
        # page is refused rather than answered without its route matches (F-I11AR3-02, I-204).
        with patch.object(search, "CANDIDATE_CAP", 2), patch.object(search.embedding, "request_vector", inference):
            envelope, _, _ = self.search(query_text="ignored", continuation_token=first["continuation_token"])
        self.assertEqual(envelope["error"], {"error": "position_unsatisfied", "reason": "search_projection_changed"})


class AstraThreeMatches(SearchCase):
    """R16-2: a page whose exact items' similarity matches changed is refused, the status staying
    evaluated. A tenant of its own, so every similarity hit is one of the two exact items."""

    similarity_of = staticmethod(AstraThree.similarity_of)

    def test_R16_2_a_page_whose_similarity_matches_changed_is_refused(self):
        w = word()
        self.put(f"{w} deployment note 0")
        self.build()
        self.build(tier="A")
        self.put(f"{w} deployment note 1")
        self.build()                     # the second record has no A vector yet
        _, first, _ = self.search(query_text=w, page_size=1)
        self.assertEqual(self.similarity_of(first)[0], "evaluated", first["coverage"]["execution"])
        self.assertEqual(first["groups"]["similarity_only"], [])
        self.assertIsNotNone(first["continuation_token"])
        self.build(tier="A")             # now it has one: the window's route matches differ
        envelope, _, _ = self.search(query_text="ignored", continuation_token=first["continuation_token"])
        self.assertEqual(envelope["error"], {"error": "position_unsatisfied", "reason": "search_projection_changed"})


REAL_CAPS = {"orientation": (0.2, 2_000, 1_500), "recall": (1.0, 6_000, 4_000),
             "explanation": (2.0, 20_000, 8_000), "decision_basis": (2.0, 50_000, 8_000)}


class OwnerD186(SearchCase):
    """D-186 (SC-R10-A, option a): a search answer counts only its memory text as ``C_ref``; the
    structure around it has a per-class bound of its own, and the task allowance is charged
    with both (I-213). A tenant of its own, so each search finds only its own record."""

    def released(self, envelope):
        row, = self.sql("SELECT c_ref, g_ref, e_ref FROM canonical.release WHERE release_id = %s",
                        (envelope["release_record_ref"],))
        return row

    def test_D186_1_a_one_item_orientation_answer_is_served(self):
        w = word()
        target = self.put(f"{w} note")
        self.build()
        envelope, result, text = self.search(query_text=w, consequence_class="orientation", page_size=1)
        self.assertIsNotNone(result, envelope)
        self.assertEqual(result["groups"]["exact"], [target])
        sizes, bounds = envelope["sizes"], envelope["bounds"]
        self.assertEqual(bounds["class_limit"], search.CLASS_CAPS["orientation"][2])
        self.assertEqual(bounds["structure_limit"], search.structure_limit("orientation", result["effective_scope"]))
        self.assertEqual(envelope["scope_note"], delivery.SCOPE_STATEMENT)
        # The structure alone is over orientation's 1,500 (measured about 1,950): it was never
        # memory text, and now has its own bound.
        self.assertGreater(sizes["structure_ref"], search.CLASS_CAPS["orientation"][2])
        self.assertLessEqual(sizes["structure_ref"], search.STRUCTURE_LIMITS["orientation"])
        excerpt = result["items"][0]["excerpt"]
        sizer = self.sizer             # the instance's sizer
        # The memory text: the excerpt, once in the JSON and once in the rendering, quoted in both.
        self.assertEqual(sizes["content_ref"],
                         2 * sizer.count(json.dumps(excerpt, ensure_ascii=False)))
        self.assertEqual(sizes["content_ref"] + sizes["structure_ref"],
                         sizer.count(text) + sizer.count(json.dumps(result, sort_keys=True, ensure_ascii=False,
                                                                   separators=(",", ":"))))
        self.assertEqual(self.released(envelope), (sizes["content_ref"], sizes["structure_ref"], sizes["envelope_ref"]))

    def test_D186_2_the_task_allowance_is_charged_with_memory_text_and_structure(self):
        w = word()
        self.put(f"{w} note")
        self.build()
        task = new_id()
        first, _, _ = self.search(query_text=w, page_size=1, task_ref=task)
        second, _, _ = self.search(query_text=w, page_size=1, task_ref=task)
        spent = first["sizes"]["content_ref"] + first["sizes"]["structure_ref"]
        self.assertEqual(first["bounds"]["task_remaining"] - second["bounds"]["task_remaining"], spent)

    def test_D186_3_a_structure_over_its_limit_reissues_at_a_class_that_holds_it(self):
        w = word()
        target = self.put(f"{w} note")
        self.build()
        with patch.dict(search.STRUCTURE_LIMITS, {"orientation": 1_000}):
            envelope, result, _ = self.search(query_text=w, consequence_class="orientation", page_size=1)
            self.assertIsNone(result)
            self.assertEqual(envelope["status"], "budget_limited")
            call, = envelope["next_calls"]
            self.assertEqual(call["args"]["consequence_class"], "recall")
            envelope, result, _ = self.search(**call["args"])
        self.assertEqual(result["groups"]["exact"], [target], envelope)
        self.assertEqual(envelope["sizes"]["content_ref"], call["estimated_content_ref"])

    def test_D186_4_memory_text_over_the_class_limit_reissues_at_a_larger_class(self):
        w = word()
        target = self.put(f"{w} note")
        self.build()
        with patch.dict(search.CLASS_CAPS, {"orientation": (60.0, 2_000, 3)}):
            envelope, result, _ = self.search(query_text=w, consequence_class="orientation", page_size=1)
            self.assertIsNone(result)
            call, = envelope["next_calls"]
            self.assertEqual(call["args"]["consequence_class"], "recall")
            self.assertGreater(call["estimated_content_ref"], 3)
            envelope, result, _ = self.search(**call["args"])
        self.assertEqual(result["groups"]["exact"], [target], envelope)

    def test_D186_5_max_content_bounds_the_memory_text_only(self):
        w = word()
        target = self.put(f"{w} note")
        self.build()
        envelope, result, _ = self.search(query_text=w, page_size=1, max_content=100)
        self.assertEqual(result["groups"]["exact"], [target], envelope)
        self.assertLessEqual(envelope["sizes"]["content_ref"], 100)
        self.assertGreater(envelope["sizes"]["structure_ref"], 100)
        # Below the memory text, including zero: re-issue at the class's limits (R-41).
        for maximum in (0, 1):
            with self.subTest(maximum=maximum):
                envelope, result, _ = self.search(query_text=w, page_size=1, max_content=maximum)
                self.assertIsNone(result)
                call, = envelope["next_calls"]
                self.assertNotIn("consequence_class", call["args"])
                self.assertNotIn("max_content", call["args"])
                envelope, result, _ = self.search(**call["args"])
                self.assertEqual(result["groups"]["exact"], [target], envelope)


    def test_D186R_1_a_page_only_the_task_allowance_keeps_out_is_the_owners_escalation(self):
        w = word()
        self.put(f"{w} note")
        self.build()
        measured, _, _ = self.search(query_text=w, page_size=1, task_ref=new_id())
        memory, structure = measured["sizes"]["content_ref"], measured["sizes"]["structure_ref"]
        # The allowance holds the memory text but not the structure around it.
        with patch.object(self.inst.delivery, "initial_allowance", memory + structure // 2):
            envelope, result, _ = self.search(query_text=w, page_size=1, task_ref=new_id())
        self.assertIsNone(result)
        self.assertEqual(envelope["status"], "budget_limited")
        call, = envelope["next_calls"]
        self.assertEqual(call["call"], "escalate", call)
        self.assertEqual(call["estimated_content_ref"], memory)
        self.assertLess(abs(call["estimated_structure_ref"] - structure), structure // 20)
        # An envelope-only search answer states its structure fields and the scope note (D186R-4, R-34).
        self.assertEqual(envelope["sizes"]["structure_ref"], 0)
        self.assertEqual(envelope["bounds"]["structure_limit"], search.STRUCTURE_LIMITS["recall"])
        self.assertEqual(envelope["scope_note"], delivery.SCOPE_STATEMENT)


    def task_key(self, envelope):
        row, = self.sql("SELECT task_key FROM canonical.release WHERE release_id = %s",
                        (envelope["release_record_ref"],))
        return row[0]

    def test_F_I11AR4_01_a_recovery_keeps_the_callers_task(self):
        w = word()
        target = self.put(f"{w} note")
        self.build()
        # A task reference at its bound, counted as the envelope serializes it: the re-issue still
        # fits (SC-I11AR6-01).
        task = self.at_bound("\U0001f9ec")
        envelope, result, _ = self.search(query_text=w, page_size=1, max_content=1, task_ref=task)
        self.assertIsNone(result)
        call, = envelope["next_calls"]
        self.assertEqual(call["args"]["task_ref"], task, call)
        followed, result, _ = self.search(**call["args"])
        self.assertEqual(result["groups"]["exact"], [target], followed)
        # Both releases draw on the caller's task, not the session's default one.
        self.assertEqual(self.task_key(followed), self.task_key(envelope))
        self.assertNotEqual(self.task_key(followed), "default")

    def test_F_I11AR4_01_an_allowance_short_of_the_page_is_escalated_before_max_content(self):
        w = word()
        self.put(f"{w} note")
        self.build()
        measured, _, _ = self.search(query_text=w, page_size=1, task_ref=new_id())
        memory, structure = measured["sizes"]["content_ref"], measured["sizes"]["structure_ref"]
        with patch.object(self.inst.delivery, "initial_allowance", memory + structure // 2):
            envelope, result, _ = self.search(query_text=w, page_size=1, max_content=1, task_ref=new_id())
        self.assertIsNone(result)
        call, = envelope["next_calls"]
        self.assertEqual(call["call"], "escalate", call)

    def at_bound(self, unit):
        """The longest repetition of ``unit`` whose JSON string fits the task reference's bound."""
        task = unit
        while delivery.task_ref_fits(self.sizer, task + unit) and len(task) < 128:
            task += unit
        self.assertTrue(delivery.task_ref_fits(self.sizer, task))
        return task

    def test_SC_I11AR5_01_a_task_reference_over_its_token_bound_is_refused(self):
        # Dense text, and text the JSON string escapes: each is over the bound when serialized.
        for task in ("\U0001f9ec" * 128, '"' * 128, "\n" * 128, "\t" * 128):
            with self.subTest(task=task[:2]):
                self.assertFalse(delivery.task_ref_fits(self.sizer, task))
                self.assertEqual(self.refusal(query_text=word(), task_ref=task),
                                 {"error": "plan_invalid", "reason": "task_ref"})

    def test_SC_I11AR6_01_escaped_references_at_the_bound_keep_the_recovery_call(self):
        w = word()
        self.put(f"{w} note")
        self.build()
        for unit in ('"', "\n", "x"):
            with self.subTest(unit=repr(unit)):
                task = self.at_bound(unit)
                envelope, result, _ = self.search(query_text=w, page_size=1, max_content=1, task_ref=task)
                self.assertIsNone(result)
                call, = envelope["next_calls"]
                self.assertEqual(call["args"]["task_ref"], task)

    def test_F_I11AR6_02_an_expand_recovery_keeps_its_call_and_task(self):
        created = self.create(key=f"label {word()}", kind="commitment", value="distinct word " * 400)
        for task, refused in (("\U0001f9ec" * 128, True), ('"' * 128, True), (self.at_bound("\U0001f9ec"), False)):
            with self.subTest(task=task[:2], refused=refused):
                out = self.send(self.mcp, "expand", revision=created["revision_id"], detail="full", max_content=1,
                                task_ref=task)
                envelope = self.envelope(out)
                if refused:
                    self.assertEqual(envelope["error"], {"error": "plan_invalid", "reason": "task_ref"})
                    continue
                self.assertEqual(envelope["status"], "budget_limited", envelope)
                call, = envelope["next_calls"]
                self.assertEqual(call["args"]["task_ref"], task, call)

    def test_F_I11AR5_01_a_recovery_allows_for_the_reissued_page(self):
        w = word()
        self.put(f"{w} note")
        self.build()
        measured, _, _ = self.search(query_text=w, page_size=1, task_ref=new_id())
        memory, structure = measured["sizes"]["content_ref"], measured["sizes"]["structure_ref"]
        # The allowance holds the measured page, but not with the re-issue's margin: the call is the
        # owner's escalation, not a re-issue that may not fit. Midway, so that the few tokens by which
        # one build differs from the next reach neither edge.
        allowance = memory + structure + (structure // 20 + 32) // 2
        with patch.object(self.inst.delivery, "initial_allowance", allowance):
            envelope, result, _ = self.search(query_text=w, page_size=1, max_content=1, task_ref=new_id())
        self.assertIsNone(result)
        call, = envelope["next_calls"]
        self.assertEqual(call.get("call"), "escalate", call)

    def test_F_I11AR5_02_an_inference_refused_for_its_tokens_counts_none(self):
        w = word()
        self.put(f"{w} note")
        self.build()
        self.build(tier="A")
        native = search.embedding.request_vector
        calls = []

        def inference(*args, **kwargs):
            calls.append(1)
            return native(*args, **kwargs)
        with patch.object(search.embedding, "request_vector", inference):
            _, result, _ = self.search(query_text=" ".join(["word"] * 2001), routes={"lexical": w},
                                       consequence_class="orientation")
        self.assertEqual(calls, [])
        self.assertEqual(result["coverage"]["execution"]["similarity"]["reason"], "internal_tokens")
        self.assertEqual(result["budget"]["internal_tokens"]["value"], 0)

    def test_F_I11AR4_04_an_answer_without_memory_text_names_its_content_parts(self):
        envelope, result, _ = self.search(query_text=word("absent"))
        self.assertEqual(result["groups"]["exact"], [], envelope)
        self.assertEqual(envelope["sizes"]["content_ref"], 0)
        self.assertGreater(envelope["sizes"]["structure_ref"], 0)
        self.assertEqual(envelope["content_parts"], ["memory_result", "rendering"])


class OwnerD187(SearchCase):
    """D-187: a first group no budget decides ends its search with one re-issue at the class
    with the next larger engine cap, where one exists. A tenant of its own."""

    frozen = RepairsFive.frozen
    five = RepairsFive.five

    def terminal(self, w, cls, **extra):
        now, fake = self.frozen()
        native = search._population

        def population(*args, **kwargs):
            out = native(*args, **kwargs)
            now[0] = 10 ** 6        # eligibility uses up the cap, before any block is evaluated
            return out
        with patch.dict(search.CLASS_CAPS, REAL_CAPS), patch.object(search, "time", fake), \
                patch.object(search, "_population", population):
            return self.search(query_text=w, consequence_class=cls, **extra)

    def test_D187_1_a_terminal_window_reissues_at_the_next_larger_class(self):
        w = word()
        revisions = self.five(w)
        for cls, larger in (("orientation", "recall"), ("recall", "explanation")):
            with self.subTest(cls=cls):
                envelope, result, _ = self.terminal(w, cls)
                self.assertIn("work_budget", result["coverage"]["execution"]["events"])
                self.assertIsNone(result["continuation_token"])
                self.assertEqual(envelope["status"], "budget_limited")
                call, = envelope["next_calls"]
                self.assertEqual(call["args"], {"plan_ref": result["plan_ref"], "consequence_class": larger})
                envelope, again, _ = self.search(**call["args"])
                self.assertEqual(again["consequence_class"], larger, envelope)
                plan, = self.sql("SELECT fields FROM canonical.plan WHERE plan_id = %s", (again["plan_ref"],))[0]
                self.assertEqual(plan["reissue_of"], result["plan_ref"])
                self.assertTrue(set(again["groups"]["exact"]) <= set(revisions))

    def test_D187R_1_a_fixed_work_stop_with_nothing_ordered_is_terminal(self):
        w = word()
        self.five(w)
        now, fake = self.frozen()

        def population(*args, **kwargs):
            now[0] += 10 ** 6       # the cap runs out while the population is fixed, and it is empty
            return ()
        with patch.dict(search.CLASS_CAPS, REAL_CAPS), patch.object(search, "time", fake), \
                patch.object(search, "_population", population):
            envelope, result, _ = self.search(query_text=w, consequence_class="orientation")
        self.assertIn("work_budget", result["coverage"]["execution"]["events"])
        self.assertEqual(result["groups"]["exact"], [])
        self.assertIsNone(result["continuation_token"])
        call, = envelope["next_calls"]
        self.assertEqual(call["args"], {"plan_ref": result["plan_ref"], "consequence_class": "recall"})

    def test_D187R_2_only_a_terminal_windows_last_page_offers_the_reissue(self):
        named = [self.put(f"a named record {k}") for k in range(3)]
        self.build()
        # The database keeps the real limit of the class. The first search after a build is cold and can miss it.
        self.search(query_text=" ".join(named), consequence_class="recall")
        now, fake = self.frozen()
        native = search._identifiers

        def identifiers(*args, **kwargs):
            native(*args, **kwargs)
            now[0] += 10 ** 6       # the budget runs out before the first block, in every run of the window
        with patch.dict(search.CLASS_CAPS, REAL_CAPS), patch.object(search, "time", fake), \
                patch.object(search, "CANDIDATE_CAP", 2), patch.object(search, "_identifiers", identifiers), \
                patch.object(search, "FIRST_BLOCK_ITEMS", 1), \
                patch.dict(search.STRUCTURE_LIMITS, orientation=search.STRUCTURE_LIMITS["recall"]):
            envelope, first, _ = self.search(query_text=" ".join(named), consequence_class="orientation", page_size=1)
            self.assertEqual(len(first["groups"]["exact"]), 1, first["coverage"]["execution"])
            self.assertIsNotNone(first["continuation_token"])
            # Its continuation may be dropped from the envelope (I-77), but no re-issue is offered.
            self.assertFalse([c for c in envelope["next_calls"] if "plan_ref" in c.get("args", {})], envelope)
            # A dropped continuation is counted, and its token stays in the result (SC-I11AR8-01).
            if not [c for c in envelope["next_calls"] if "continuation_token" in c.get("args", {})]:
                self.assertGreaterEqual(envelope.get("next_calls_omitted", 0), 1, envelope)
            envelope, last, _ = self.search(query_text="ignored", continuation_token=first["continuation_token"])
        self.assertEqual(len(last["groups"]["exact"]), 1, envelope)
        self.assertIsNone(last["continuation_token"])
        self.assertEqual(len(envelope["next_calls"]), 1, (envelope, last["coverage"]["execution"]))
        call, = envelope["next_calls"]
        self.assertEqual(call["args"], {"plan_ref": first["plan_ref"], "consequence_class": "recall"})

    def test_F_I11AR4_01_a_terminal_reissue_keeps_the_callers_task(self):
        w = word()
        self.five(w)
        task = new_id()
        envelope, result, _ = self.terminal(w, "orientation", task_ref=task)
        call, = envelope["next_calls"]
        self.assertEqual(call["args"], {"plan_ref": result["plan_ref"], "consequence_class": "recall",
                                        "task_ref": task})

    def test_D187_2_a_terminal_window_at_the_largest_cap_offers_nothing(self):
        w = word()
        self.five(w)
        for cls in ("explanation", "decision_basis"):
            with self.subTest(cls=cls):
                envelope, result, _ = self.terminal(w, cls)
                self.assertIn("work_budget", result["coverage"]["execution"]["events"])
                self.assertIsNone(result["continuation_token"])
                self.assertEqual(envelope["next_calls"], [])
