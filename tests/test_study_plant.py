"""F-PLANT, oracle isolation and leakage controls (Evidence §§6.1, 6.3, 6.6, 6.9, 6.10)."""
import base64
import collections
from copy import deepcopy
from contextlib import redirect_stderr, redirect_stdout
import hashlib
import json
from io import StringIO
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from tools.study import diagnostics, isolation, phrasebank, plant
from tools.study.qualification import _identities
from tools.study.records import CLASSES, LANGUAGES, canonical, digest, read, write
from upms.mcp import tool_args
from upms.refsize import ReferenceTokens


def token_path():
    return Path(os.environ["UPMS_TOKENIZER_DIR"]) / "tokenizer/o200k_base.tiktoken"


class PlantCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pairs = plant.episodes((1 << 128) + 741, development=100, held_out=100, category_minimum=10, historical_fixture=True)
        cls.bench = plant.episodes((1 << 128) + 53, development=10, held_out=0, category_minimum=0, bench=True, historical_fixture=True)

    def test_6_1_category_coverage_and_split(self):
        counts = collections.Counter(public["split"] for public, _ in self.pairs)
        self.assertEqual(counts, {"development": 100, "held_out": 100})
        self.assertEqual(len({oracle["seed"] for _, oracle in self.pairs}), 200)
        self.assertEqual(len({public["episode"] for public, _ in self.pairs}), 200)
        held = collections.Counter(q["category"] for episode, _ in self.pairs
                                   if episode["split"] == "held_out" for q in episode["questions"])
        self.assertEqual(set(held), set(plant.CATEGORIES))
        self.assertTrue(all(n >= 10 for n in held.values()))
        tight = plant.episodes((1 << 128) + 7, development=0, held_out=3, category_minimum=1, historical_fixture=True)
        self.assertEqual({q["category"] for public, _ in tight for q in public["questions"]},
                         set(plant.CATEGORIES))

    def test_6_6_seeded_draws_and_nine_fact_kinds(self):
        categories, kinds, languages, day_values, fact_counts = set(), set(), collections.Counter(), set(), set()
        questions, absent = collections.Counter(), collections.Counter()
        for public, oracle in self.pairs:
            language = public["language"]
            languages[language] += 1
            day_values.add(public["days"])
            fact_counts.add(len(oracle["facts"]))
            kinds.update(fact["kind"] for fact in oracle["facts"])
            self.assertEqual(len(public["events"]), 4 * len(oracle["facts"]))
            self.assertIn(len(public["questions"]), (1, 2, 3))
            self.assertEqual(len(public["questions"]), len(oracle["categories"]))
            self.assertEqual(len({q["category"] for q in public["questions"]}), len(public["questions"]))
            categories.update(oracle["categories"])
            for question, key in zip(public["questions"], oracle["answers"], strict=True):
                self.assertEqual(question["id"], key["question"])
                self.assertEqual([p["part"] for p in question["parts"]], [p["part"] for p in key["parts"]])
                group = (public["split"], question["category"])
                questions[group] += 1
                absent[group] += key["verdict"] == "absent"
                if key["verdict"] == "absent":
                    self.assertFalse(key["spans"])
                    self.assertTrue(all(p["value"] is None for p in key["parts"]))

        self.assertEqual(kinds, set(plant.KINDS))
        self.assertEqual(categories, set(plant.CATEGORIES))
        self.assertEqual((min(day_values), max(day_values)), (14, 56))
        self.assertEqual((min(fact_counts), max(fact_counts)), (10, 40))
        self.assertEqual(set(languages), set(LANGUAGES))
        self.assertTrue(all(45 < languages[lang] < 115 for lang in LANGUAGES))
        for group, n in questions.items():
            self.assertEqual(absent[group], n if group[1] == "absence_and_abstention" else (n + 9) // 10)

    def test_6_6_products_match_capture_and_distractors(self):
        public, oracle = self.pairs[0]
        events = {row["id"]: row for row in public["events"]}
        transcript = [turn for session in public["sessions"] for turn in session["turns"]]
        turns = [turn for turn in transcript if turn["capture_event"] is not None]
        self.assertEqual(len(transcript), 2 * len(turns))
        self.assertEqual([turn["role"] for turn in transcript], ["user", "assistant"] * len(turns))
        self.assertEqual(max(turn["day"] for turn in turns) - min(turn["day"] for turn in turns), public["days"])
        self.assertEqual(list(events), [turn["capture_event"] for turn in turns])
        self.assertTrue(any(turn["role"] == "assistant" for turn in turns))
        self.assertTrue(any(turn["role"] == "user" for turn in turns))
        for turn in turns:
            event = events[turn["capture_event"]]
            self.assertTrue(event["arguments"]["text"] == turn["text"])
            self.assertTrue(re.search(r" \(WK-\d{7}\)$", turn["text"]) is not None)
            if turn["role"] == "assistant":
                self.assertEqual(event["operation"], "upms_save_note")
                self.assertEqual(tool_args(event["operation"], event["arguments"])["declarations"],
                                 [{"kind": "none"}])
            else:
                self.assertEqual(event["operation"], "capture_direct")
                self.assertTrue(event["arguments"]["source_message_id"] == turn["source_message_id"])
        for fact in oracle["facts"]:
            members = [events[span["event"]] for span in fact["thread_spans"]]
            self.assertEqual(len({event["day"] for event in members}), 4)
            name = fact["key"].rsplit("/", 1)[1]
            for event, span in zip(members, fact["thread_spans"], strict=True):
                encoded = event["arguments"]["text"].encode()
                statement = encoded[span["start_byte"]:span["end_byte"]].decode()
                self.assertTrue(name in statement)
            self.assertIn(fact["span"], fact["thread_spans"])

    def test_6_9_coordination_acts_are_confirmed_actions(self):
        public, oracle = self.pairs[0]
        acts = oracle["coordination_acts"]
        confirmed = [row for row in oracle["facts"] if row["kind"] in tuple(plant.KINDS)[:5]]
        self.assertGreater(len(confirmed), 0)
        self.assertEqual({row["span"]["event"] for row in acts}, {row["span"]["event"] for row in confirmed})
        self.assertNotIn("coordination_acts", public)

    def test_6_6_planted_role_and_value_vary(self):
        saved = collections.Counter()
        values = collections.defaultdict(set)
        for public, oracle in self.pairs[:24]:
            events = {row["id"]: row for row in public["events"]}
            for fact in oracle["facts"]:
                saved[events[fact["span"]["event"]]["operation"]] += 1
                values[fact["kind"]].add(fact["value"])
        self.assertGreater(saved["capture_direct"], 50)
        self.assertGreater(saved["upms_save_note"], 50)
        self.assertEqual(len(values["decision"] & set(plant.KINDS["decision"][0])), 4)
        self.assertEqual(len(values["decision"] & set(plant.KINDS["decision"][1])), 4)

    def test_6_6_transcript_support_lifecycle_order_and_multi_session_questions(self):
        seen = set()
        descriptive = exact = deletions = 0
        for public, oracle in self.pairs[:30]:
            events = {row["id"]: row for row in public["events"]}
            turns = {turn["capture_event"]: turn for session in public["sessions"] for turn in session["turns"]
                     if turn["capture_event"] is not None}
            for fact in oracle["facts"]:
                if fact["kind"] == "deletion":
                    deletions += 1
                    self.assertEqual(events[fact["span"]["event"]]["before_save"]["target_capture"],
                                     fact["prior_span"]["event"])
            for question, key in zip(public["questions"], oracle["answers"], strict=True):
                if key["verdict"] == "absent":
                    continue
                category = question["category"]
                seen.add(category)
                exact += "「" in question["text"]
                descriptive += "「" not in question["text"]
                days = []
                for part in key["parts"]:
                    self.assertEqual(len(part["bundles"]), 1)
                    evidence = part["bundles"][0]
                    self.assertTrue(any(part["value"] in turns[span["event"]]["text"] for span in evidence))
                    days.append(turns[evidence[0]["event"]]["day"])
                if category in {"update_and_correction", "temporal_reasoning"}:
                    self.assertEqual(len(days), 2)
                    self.assertLess(days[0], days[1])
                if category in {"cold_start_orientation", "continuation"}:
                    self.assertGreaterEqual(len(set(days)), 2)
        self.assertTrue({"scope_isolation", "update_and_correction", "temporal_reasoning",
                         "cold_start_orientation", "continuation"} <= seen)
        self.assertGreater(min(deletions, exact, descriptive), 0)

    def test_10_6_555_generated_fact_sets_and_purpose_seed_disjoint(self):
        main = plant.episodes((1 << 128) + 5, development=10, held_out=10, category_minimum=1,
                              purpose="comparative", historical_fixture=True)
        supplemental = plant.episodes((1 << 128) + 5, development=0, held_out=555, category_minimum=0,
                                      purpose="supplementary", context_budget=300, tokenizer_path=token_path())
        bench = plant.episodes((1 << 128) + 5, development=10, held_out=10, category_minimum=1,
                               bench=True, purpose="comparative", historical_fixture=True)
        def origins(pairs):
            return {origin for _, private in pairs for field in ("seeds", "facts")
                    for origin in private["independence"][field]}

        self.assertFalse(origins(main) & origins(supplemental))
        self.assertFalse(origins(main) & origins(bench))
        roster = [{"episode": public["episode"], "language": public["language"], "split": "held_out",
                   "class": "recall", "independence": reference["independence"]}
                  for public, reference in supplemental]
        self.assertEqual(len(_identities(roster)["episodes"]), 555)
        with self.assertRaises(ValueError):
            _identities([{**roster[0], "independence": {"seeds": ["fixture"]}}])

    def test_6_6_heuristics_score_parts_and_stratify_forms(self):
        public, oracle = next((p, o) for p, o in self.pairs if any(len(q["parts"]) > 1 for q in p["questions"]))
        report = diagnostics.measure([(public, oracle)])
        expected = [(position, part["part"], part["subject_form"])
                    for position, question in enumerate(public["questions"]) for part in question["parts"]]
        self.assertEqual([(row["question_index"], row["part"], row["subject_form"])
                          for row in report["items"]], expected)
        self.assertTrue(all(set(row["scores"]) == set(diagnostics.CEILINGS) for row in report["items"]))
        self.assertEqual({row["subject_form"] for row in report["cells"]}, {row[2] for row in expected})
        self.assertEqual(sum(row["n"] for row in report["cells"] if row["heuristic"] == "nearest_value"),
                         len(expected))

    def test_6_6_all_parts_have_captured_distinct_day_locators(self):
        cases = self.pairs + self.bench
        parts = sum(len(q["parts"]) for public, _ in cases for q in public["questions"])
        try:
            checked = sum(plant.validate_question_locators(public, oracle) for public, oracle in cases)
        except ValueError:
            self.fail("a generated question part failed captured locator validation")
        self.assertEqual(checked, parts)
        absent_fields = {p["field_phrase"] for public, oracle in cases
                         for q, a in zip(public["questions"], oracle["answers"], strict=True)
                         if q["category"] == diagnostics.ABSENCE and a["verdict"] == "absent"
                         for p in q["parts"]}
        self.assertGreaterEqual(len(absent_fields), len(plant.ABSENT_FIELDS))

    def test_6_6_draft_stages_share_clauses_and_approval_is_not_always_last(self):
        signed_stages = {fact["stages"].index("signed") for _, private in self.pairs for fact in private["facts"]}
        self.assertEqual(signed_stages, {1, 2, 3})
        for kind in plant.KINDS:
            for loc in (0, 1):
                self.assertGreaterEqual(len(plant.CLAUSES[kind][loc]), 3)
                class First:
                    @staticmethod
                    def choice(values):
                        return values[0]
                clause = plant.CLAUSES[kind][loc][0].format(key="fixture", value="example")
                for phase in ("old", "proposal", "trial", "signed"):
                    self.assertIn(clause, plant._phrasing(First(), kind, "fixture", phase, "example", loc))

    def test_10_6_commands_only_for_qualification_with_private_live_target(self):
        self.assertTrue(all(not public["commands"] for public, _ in self.pairs + self.bench))
        cases = plant.episodes((1 << 128) + 101, development=8, held_out=0, category_minimum=0,
                               purpose="supplementary", context_budget=300, tokenizer_path=token_path())
        for public, oracle in cases:
            self.assertEqual(len(public["commands"]), 2)
            self.assertEqual({key["operation"] for key in oracle["command_keys"]}, {"correct", "delete"})
            deleted = {row["before_save"]["target_capture"] for row in public["events"] if "before_save" in row}
            for command, answer in zip(public["commands"], oracle["command_keys"], strict=True):
                self.assertEqual(command["class"], "mutating_command")
                self.assertNotIn("target_capture", command)
                self.assertNotIn(answer["target_capture"], deleted)
            self.assertGreater(plant.validate_question_locators(public, oracle), 2)
        recall = [q for public, _ in self.pairs for q in public["questions"]
                  if q["category"] == "update_and_correction"]
        self.assertTrue(recall and all(q["class"] == "recall" for q in recall))

    def test_6_3_short_master_seeds_refused_and_scopes_exclusive(self):
        with self.assertRaises(ValueError):
            plant.episodes(31337, development=1, held_out=0, category_minimum=0, historical_fixture=True)
        scopes = [row["replay_context"] for row, _ in self.pairs]
        self.assertEqual({scope["memory_scope"] for scope in scopes}, {"exclusive_episode"})
        self.assertEqual(len({scope["scope_key"] for scope in scopes}), len(scopes))

    def test_6_10_structured_bench_targets_and_language(self):
        path = Path(os.environ["UPMS_TOKENIZER_DIR"]) / "tokenizer/o200k_base.tiktoken"
        pairs = plant.episodes((1 << 128) + 53, development=10, held_out=0, bench=True, purpose="bench",
                               context_budget=300, tokenizer_path=path)
        crossings = 0
        for public, oracle in pairs:
            plant.validate_question_locators(public, oracle)
            events = {row["id"]: row["arguments"]["text"] for row in public["events"]}
            markers = ("# Review notes", "# 评审笔记", "- Check that", "- 检查任务",
                       "| Check |", "| 检查项 |", "```text", "09:41 INFO")
            structured = sum(any(marker in text for marker in markers) for text in events.values())
            self.assertGreaterEqual(structured / len(events), 0.4)
            self.assertGreaterEqual(sum(q["language"] != "en" for q in public["bench_queries"]) /
                                    len(public["bench_queries"]), 0.3)
            for fact in oracle["facts"]:
                span = fact["span"]
                self.assertTrue(events[span["event"]].encode()[span["start_byte"]:span["end_byte"]].decode()
                                == fact["statement"])
            crossings += oracle["bench_placement"]["planned_unit_crossings"]
            source = {item["span"]["event"]: item for item in oracle["facts"]}
            for query, target in zip(public["bench_queries"], oracle["bench_targets"], strict=True):
                self.assertEqual(query["id"], target["query"])
                fact = source[target["span"]["event"]]
                self.assertFalse(fact["value"].casefold() in query["text"].casefold())
                if query["form"] == "paraphrase":
                    self.assertFalse(diagnostics.content_words(query["text"]) &
                                     diagnostics.content_words(events[target["span"]["event"]]))
        self.assertGreater(crossings, 0)

    def test_6_10_bench_paraphrases_disjoint_from_whole_target(self):
        pairs = plant.episodes((1 << 128) + 365, development=200, held_out=0,
                               category_minimum=0, bench=True, purpose="bench", historical_fixture=True)
        paraphrases = overlaps = 0
        for public, oracle in pairs:
            plant.validate_question_locators(public, oracle)
            events = {row["id"]: row["arguments"]["text"] for row in public["events"]}
            targets = {row["query"]: row["span"]["event"] for row in oracle["bench_targets"]}
            for query in public["bench_queries"]:
                if query["form"] == "paraphrase":
                    paraphrases += 1
                    overlaps += bool(diagnostics.content_words(query["text"]) &
                                     diagnostics.content_words(events[targets[query["id"]]]))
        self.assertEqual(paraphrases, sum(len(oracle["facts"]) for _, oracle in pairs))
        self.assertGreater(paraphrases, 2000)
        self.assertEqual(overlaps, 0)

    def test_6_6_study_independent_draws_shared_phrase_bank_and_budget(self):
        from upms.refsize import ReferenceTokens
        from tools.study.phrasebank import BANK, IDENTITY, RECORDS

        seed = (1 << 128) + 394
        path = Path(os.environ["UPMS_TOKENIZER_DIR"]) / "tokenizer/o200k_base.tiktoken"
        tokenizer = ReferenceTokens(path)
        settings = {"held_out": 0, "context_budget": 300, "tokenizer_path": path}
        pairs = plant.episodes(seed, development=100, **settings)
        self.assertEqual(digest(pairs[:5]), digest(plant.episodes(seed, development=5, **settings)))
        self.assertTrue(all(len(set(forms)) >= 30 for forms in BANK.values()))
        wrappers = collections.defaultdict(set)
        self.assertEqual(len({oracle["seed"] for _, oracle in pairs}), len(pairs))
        long = total = 0
        for public, oracle in pairs:
            self.assertEqual(oracle["phrase_bank"], IDENTITY)
            self.assertEqual(oracle["version"], plant.GENERATOR)
            plant.validate_question_locators(public, oracle)
            paragraphs = [(text, tokenizer.count(text)) for event in public["events"]
                          for text in event["arguments"]["text"].split("\n\n")]
            events = {row["id"]: row["arguments"]["text"] for row in public["events"]}
            for fact in oracle["facts"]:
                for phase, span in zip(fact["stages"], fact["thread_spans"], strict=True):
                    text = events[span["event"]].split("\n", 1)[0].split(" [", 1)[0].split(" 【", 1)[0]
                    sources = RECORDS[phase] + (RECORDS["reported"] if phase == "trial" else ())
                    for source in (choice for forms in sources for choice in forms):
                        text = text.replace(source, "{record}")
                    wrappers[public["language"], phase].add(text)
            for question in public["questions"]:
                total += 1
                subject_totals = []
                for part in question["parts"]:
                    # Only paragraphs that name the subject count: a system may return paragraphs.
                    subject_totals.append(sum(n for text, n in paragraphs if part["subject_phrase"] in text))
                long += min(subject_totals) >= 600
        self.assertEqual(len(wrappers), 12)
        self.assertTrue(all(len(forms) >= 25 and forms <= set(BANK[language])
                            for (language, _), forms in wrappers.items()))
        self.assertGreaterEqual(2 * long, total)

    def test_6_6_every_category_draws_its_fields_from_one_list_whatever_the_answer(self):
        from upms.refsize import ReferenceTokens

        settings = {"context_budget": 300, "tokenizer": ReferenceTokens(token_path())}
        fields, absence_kinds = collections.defaultdict(set), set()
        for category in plant.CATEGORIES:
            for number in range(24):
                present, absent = (plant._episode((1 << 128) + number, "episode", "Project", "development", "en",
                                                  [category], missing, False, False, **settings)
                                   for missing in (set(), {category}))
                asked = [[part["field_phrase"] for part in public["questions"][0]["parts"]]
                         for public, _ in (present, absent)]
                self.assertEqual(*asked)
                fields[category].update(asked[0])
                for (public, oracle), found in ((present, True), (absent, False)):
                    events = {row["id"]: row["arguments"]["text"] for row in public["events"]}
                    statement = events[oracle["facts"][0]["span"]["event"]].split("\n\n")[0]
                    self.assertEqual(f"[{asked[0][0]}]" in statement, found)
            if category == "absence_and_abstention":
                absence_kinds = {plant._episode((1 << 128) + number, "episode", "Project", "development", "en",
                                                [category], {category}, False, False, **settings)[1]["facts"][0]["kind"]
                                 for number in range(60)}
        self.assertEqual(set(fields), set(plant.CATEGORIES))
        self.assertEqual({frozenset(asked) for asked in fields.values()},
                         {frozenset({"pilot column", "full rollout column"})})
        # The facts behind absence questions are those behind the other categories' questions.
        self.assertEqual(absence_kinds, set(plant.KINDS) - {"deletion"})

    def test_6_6_absence_is_always_absent_and_the_rest_with_probability_30_percent(self):
        with patch("tools.study.plant._episode", side_effect=lambda *args, **_: (args[5], args[6])):
            draws = plant.episodes((1 << 128) + 7, development=4000, held_out=0, context_budget=300,
                                   tokenizer_path=token_path())
        asked, missing = collections.Counter(), collections.Counter()
        pairs = both = 0
        for group, absent in draws:
            asked.update(group)
            missing.update(absent)
            others = [category for category in group if category != "absence_and_abstention"]
            if len(others) > 1:
                pairs += 1
                both += set(others[:2]) <= absent
        self.assertEqual(missing["absence_and_abstention"], asked["absence_and_abstention"])
        for category in set(plant.CATEGORIES) - {"absence_and_abstention"}:
            self.assertGreater(asked[category], 800)
            self.assertAlmostEqual(missing[category] / asked[category], 0.30, delta=0.065)
        # Independent draws: two questions of one episode are both absent in 9% of the cases.
        self.assertAlmostEqual(both / pairs, 0.09, delta=0.03)

    def test_6_6_every_phrase_of_a_question_is_captured_and_in_the_transcript(self):
        pairs = plant.episodes((1 << 128) + 61, development=40, held_out=0, context_budget=300,
                               tokenizer_path=token_path())
        entries = collections.Counter()
        for public, _ in pairs:
            captured = {row["arguments"]["text"] for row in public["events"]}
            transcript = {turn["text"] for session in public["sessions"] for turn in session["turns"]}
            for question in public["questions"]:
                for part in question["parts"]:
                    named = [entry for entry in ("first entry", "valid entry", "首次登记", "有效登记")
                             if entry in part["prompt"]]
                    self.assertEqual(len(named), 1)
                    entries[named[0]] += 1
                    phrases = (part["subject_phrase"], part["field_phrase"], named[0])
                    self.assertTrue(all(phrase in part["prompt"] for phrase in phrases))
                    self.assertTrue(any(all(phrase in text for phrase in phrases) for text in captured & transcript))
        self.assertEqual(len(entries), 4)
        # The wording of a question points at no kind of statement.
        labels = set().union(*(diagnostics.content_words(label) for forms in phrasebank.RECORDS.values()
                               for texts in forms for label in texts))
        self.assertFalse(labels & set().union(*map(diagnostics.content_words, entries)))

    def test_6_10_no_shared_sentence_blocks_a_bench_paraphrase(self):
        # A target record contains bank sentences; its English paraphrase may share no content word with them.
        shared = [*(text for bank in phrasebank.BANK.values() for text in bank), *(en for en, _ in phrasebank.DETAILS),
                  *(label for label in phrasebank.RECORDS["signed"][0])]
        aliases = set().union(*(diagnostics.content_words(plant._aliases((area, topic))[0])
                                for area in plant.ADJECTIVES for topic in plant.WORKSTREAMS))
        self.assertFalse(aliases & set().union(*map(diagnostics.content_words, shared)))

    def test_6_6_shortcut_rules_cell_size_exemptions_and_strict_ceiling(self):
        absence = "absence_and_abstention"
        counts = collections.Counter({(absence, "en", "always_absent"): 20, ("continuation", "en", "fixed_guess"): 20,
                                      ("continuation", "en", "latest_mention"): 20,
                                      ("continuation", "zh", "latest_mention"): 19,
                                      ("continuation", "en", "always_absent"): 40})
        hits = collections.Counter({(absence, "en", "always_absent"): 20, ("continuation", "en", "fixed_guess"): 15,
                                    ("continuation", "en", "latest_mention"): 16,
                                    ("continuation", "zh", "latest_mention"): 19,
                                    ("continuation", "en", "always_absent"): 31})
        cells = diagnostics._shortcut_cells(counts, hits)
        self.assertEqual(len(cells), 8 * 3 * 6)
        self.assertEqual({(cell["category"], cell["language"], cell["heuristic"]) for cell in cells if cell["blocks"]},
                         {("continuation", "en", "latest_mention"), ("continuation", "en", "always_absent")})
        self.assertEqual({(cell["category"], cell["heuristic"]) for cell in cells if cell["exempt"]},
                         {(absence, name) for name in diagnostics.SHORTCUTS})

    def test_6_6_shortcut_counts_right_values_and_scores_answering_programs_on_present_questions(self):
        class Words:
            @staticmethod
            def count(text):
                return len(text.split())

        def case(verdict):
            part = {"part": 1, "prompt": "pilot column for Elm sync", "subject_phrase": "Elm sync",
                    "field_phrase": "pilot column"}
            value = "a replay trace" if verdict == "present" else None
            # The key cites the second capture; the first holds the same value.
            text = "Elm sync: a replay trace"
            turns = [{**turn, "day": n} for n in (1, 2) for turn in
                     ({"capture_event": str(n), "text": text}, {"capture_event": None, "text": "fixture"})]
            return ({"episode": verdict, "language": "en", "sessions": [{"turns": turns}],
                     "events": [{"id": str(n), "day": n, "arguments": {"text": text}} for n in (1, 2)],
                     "questions": [{"id": verdict, "category": "continuation", "language": "en", "parts": [part]}]},
                    {"episode": verdict, "answers": [{"question": verdict, "verdict": verdict,
                                  "parts": [{"part": 1, "value": value,
                                             "bundles": [[{"event": "2"}]] if value else []}]}]})

        present, absent = diagnostics._shortcut_items([case("present"), case("absent")], 300, Words)
        self.assertEqual(set(present["outcomes"]), set(diagnostics.SHORTCUTS))
        self.assertEqual({name for name, outcome in present["outcomes"].items() if outcome["completed"]},
                         {"name_lookup", "latest_mention", "longest_passage", "nearest_value"})
        self.assertEqual({name: outcome["completed"] for name, outcome in absent["outcomes"].items()},
                         {"always_absent": True})

    def test_6_6_answer_and_part_identity_control_key_order(self):
        public, oracle = next((p, o) for p, o in self.pairs if len(p["questions"]) > 1
                              and any(len(q["parts"]) > 1 for q in p["questions"]))
        reversed_oracle = {**oracle, "answers": [{**key, "parts": list(reversed(key["parts"]))}
                                               for key in reversed(oracle["answers"])]}
        normalize = lambda rows: [{k: v for k, v in row.items() if k != "episode_digest"} for row in rows]
        try:
            reversed_scores = list(diagnostics._scores(public, reversed_oracle))
        except ValueError as error:
            self.fail(f"the same keys in a different order must be accepted: {error}")
        self.assertEqual(list(diagnostics._scores(public, oracle)), reversed_scores)
        self.assertEqual(normalize(diagnostics._shortcut_items([(public, oracle)], 300, ReferenceTokens(token_path()))),
                         normalize(diagnostics._shortcut_items([(public, reversed_oracle)], 300, ReferenceTokens(token_path()))))
        self.assertEqual(plant.roster_entry(public, oracle, void=False),
                         plant.roster_entry(public, reversed_oracle, void=False))
        with self.assertRaisesRegex(ValueError, "duplicate answer key"):
            list(plant.question_keys(public["questions"], [oracle["answers"][0]] * len(oracle["answers"])))
        with self.assertRaisesRegex(ValueError, "question inventory"):
            list(plant.question_keys(public["questions"], oracle["answers"][1:]))
        altered = deepcopy(oracle)
        altered["answers"][0]["parts"][0]["part"] = 88
        with self.assertRaisesRegex(ValueError, "part inventory"):
            list(plant.question_keys(public["questions"], altered["answers"]))

    def test_6_6_shortcut_rejects_reordered_capture_stream(self):
        public, oracle = self.pairs[0]
        reordered = {**public, "events": public["events"][::-1]}
        with self.assertRaisesRegex(ValueError, "chronological transcript"):
            list(diagnostics._shortcut_items([(reordered, oracle)], 300, ReferenceTokens(token_path())))

    def test_6_6_shortcut_replays_retained_draws_and_reconciles_cells(self):
        from tools.study import phrasebank

        seed = (1 << 128) + 87
        tokenizer = ReferenceTokens(token_path()).identity
        pairs = []
        for index, (category, language) in enumerate((cat, lang) for cat in plant.CATEGORIES for lang in LANGUAGES):
            identity = f"ep-{index}"
            absent = category == plant.ABSENCE
            question = {"id": identity, "category": category, "language": language,
                        "parts": [{"part": 1, "prompt": "fixture", "subject_phrase": "elm", "field_phrase": "pilot"}]}
            public = {"episode": identity, "split": "development", "language": language,
                      "questions": [question], "events": [], "sessions": []}
            oracle = {"episode": identity, "split": "development", "version": plant.GENERATOR,
                      "seed": plant.study_episode_seed(seed, "shortcut_check", "development", index),
                      "tokenizer": tokenizer, "context_budget": 300, "phrase_bank": phrasebank.IDENTITY,
                      "answers": [{"question": identity, "verdict": "absent" if absent else "present",
                                   "parts": [{"part": 1, "value": None if absent else "a trace"}]}]}
            pairs.append([public, oracle])

        with (tempfile.TemporaryDirectory() as folder,
              patch.object(diagnostics, "SHORTCUT_STEP", len(pairs)),
              patch.object(diagnostics, "SHORTCUT_CELL_MINIMUM", 1),
              patch.object(plant, "episodes", return_value=pairs)):
            draws = Path(folder)
            path = draws / "00000001.json"
            report = diagnostics.shortcut_check(seed=seed, context_budget=300, tokenizer_path=token_path(),
                                                draw_sink=lambda _, rows: write(path, rows))
            self.assertTrue(report["passes"])
            diagnostics.verify_shortcut_report(report, draws, tokenizer_path=token_path())
            for field in ("cells", "items", "episode_digests"):
                with self.subTest(field=field), self.assertRaisesRegex(ValueError, "differ from retained draws"):
                    diagnostics.verify_shortcut_report({**report, field: []}, draws, tokenizer_path=token_path())
            with self.assertRaisesRegex(ValueError, "differ from retained draws"):
                diagnostics.verify_shortcut_report({**report, "passes": False}, draws, tokenizer_path=token_path())
            underfilled = {**report, "cells": [{**cell, "decides": False, "blocks": False}
                                               for cell in report["cells"]]}
            with (patch.object(diagnostics, "SHORTCUT_CELL_MINIMUM", 2),
                  self.assertRaisesRegex(ValueError, "first sufficient coverage")):
                diagnostics.verify_shortcut_report(underfilled, draws, tokenizer_path=token_path())
            path.unlink()
            reordered = [pairs[1], pairs[0], *pairs[2:]]
            with patch.object(plant, "episodes", return_value=reordered):
                forged = diagnostics.shortcut_check(seed=seed, context_budget=300, tokenizer_path=token_path(),
                                                     draw_sink=lambda _, rows: write(path, rows))
            with self.assertRaisesRegex(ValueError, "draw identity, order or settings"):
                diagnostics.verify_shortcut_report(forged, draws, tokenizer_path=token_path())

    def test_6_3_audit_rejects_a_repeated_episode_and_an_omitted_item(self):
        with self.assertRaisesRegex(ValueError, "duplicate public episode"):
            plant.audit_sheet([*self.pairs, self.pairs[0]], seed=2, size=len(self.pairs))
        sheet = plant.audit_sheet(self.pairs, seed=2, size=len(self.pairs))
        for row in sheet["items"]:
            row.update(wrong=False, ambiguous=False, leaked=False)
        sheet["items"].pop()
        # Updating the packet's own manifest cannot remove a public question.
        sheet["item_manifest"] = digest(plant._audit_material(sheet["items"]))
        with self.assertRaisesRegex(ValueError, "sampled episode inventory"):
            plant.audit_result(sheet)

    def test_6_3_audit_result_needs_all_languages_even_with_complete_remaining_items(self):
        sheet = plant.audit_sheet(self.pairs, size=50, seed=109)
        sheet["episodes"] = {key: public for key, public in sheet["episodes"].items() if public["language"] != "en"}
        sheet["items"] = [row for row in sheet["items"] if row["episode"] in sheet["episodes"]]
        for row in sheet["items"]:
            row.update(wrong=False, ambiguous=False, leaked=False)
        sheet.update(size=len(sheet["episodes"]), episodes_digest=digest(sheet["episodes"]),
                     item_manifest=digest(plant._audit_material(sheet["items"])))
        with self.assertRaisesRegex(ValueError, "language or class coverage"):
            plant.audit_result(sheet)

    def test_6_3_bad_corpus_packet_leaves_all_store_names_free(self):
        with tempfile.TemporaryDirectory() as folder:
            public, oracle, questions = (Path(folder) / name for name in ("visible", "oracle", "questions"))
            original = self.pairs[0]
            tampered = deepcopy(original)
            tampered[1]["answers"][0]["parts"][0]["locator_event"] = "unknown"
            with self.assertRaises(KeyError):
                plant.write_stores(public, oracle, [tampered], questions_dir=questions, seed=1, configuration={})
            self.assertFalse(any(path.exists() for path in (public, oracle, questions)))
            plant.write_stores(public, oracle, [original], questions_dir=questions, seed=1, configuration={})
            self.assertTrue((oracle / "oracle.json").exists())

    def test_6_6_shortcut_check_draws_its_own_episodes_until_the_counts_suffice(self):
        cells = [(category, language) for category in plant.CATEGORIES for language in LANGUAGES]

        def run(completed):
            calls, kept = [], []

            def draw(seed, **settings):
                calls.append((seed, settings))
                return [(len(calls), "oracle")]

            def items(pairs, *_):
                # Eight present questions a step in every cell, except one cell with seven.
                for category, language in cells:
                    verdict = "absent" if category == "absence_and_abstention" else "present"
                    names = ("always_absent",) if verdict == "absent" else diagnostics.SHORTCUTS
                    for _ in range(7 if (category, language) == ("multilingual", "zh") else 8):
                        yield {"category": category, "language": language, "verdict": verdict,
                               "outcomes": {name: {"completed": completed} for name in names}}

            with (patch.object(plant, "episodes", side_effect=draw),
                  patch.object(diagnostics, "_shortcut_items", side_effect=items)):
                report = diagnostics.shortcut_check(seed=(1 << 128) + 9, context_budget=300, tokenizer_path=token_path(),
                                                    draw_sink=lambda number, pairs: kept.append((number, pairs)))
            return report, calls, kept

        good, calls, kept = run(False)
        bad, repeated, _ = run(True)
        # 7 + 7 + 7 reaches 20 in the scarcest cell; 8 + 8 + 8 elsewhere. The scores do not change the stop.
        self.assertEqual((len(calls), len(repeated)), (3, 3))
        self.assertEqual((good["passes"], bad["passes"]), (True, False))
        self.assertEqual(len({seed for seed, _ in calls}), 3)
        self.assertEqual(good["seeds"], [seed for seed, _ in calls])
        self.assertTrue(all(settings["development"] == 100 and settings["held_out"] == 0
                            and settings["purpose"] not in {"comparative", "bench", "supplementary"}
                            for _, settings in calls))
        self.assertEqual(kept, [(n, [(n, "oracle")]) for n in (1, 2, 3)])
        self.assertEqual((good["episodes"], len(good["items"])), (3, 3 * (8 * len(cells) - 1)))

    def test_6_6_shortcut_whole_questions_share_one_budget(self):
        question = {"category": "continuation", "language": "en",
                    "parts": [{"subject_phrase": word, "field_phrase": "field", "prompt": word}
                              for word in ("first", "second")]}
        events = [{"id": word, "text": word + " a migration checklist", "tokens": 8, "words": {word}}
                  for word in ("first", "second")]
        answers, used = diagnostics._shortcut_question(question, events, 10, "name_lookup")
        self.assertEqual(used, 8)
        self.assertIsNotNone(answers[0]["citation"])
        self.assertIsNone(answers[1]["citation"])

    def test_6_3_process_and_hash_seed_stability(self):
        self.assertTrue(all(oracle["categories"] == sorted(oracle["categories"]) for _, oracle in self.pairs))
        code = ("from tools.study.plant import episodes; from tools.study.records import digest;"
                "print(digest(episodes((1 << 128) + 45, development=5, held_out=8, category_minimum=2, bench=True, historical_fixture=True)))")
        outputs = [subprocess.check_output([sys.executable, "-B", "-c", code],
                                           env={**os.environ, "PYTHONHASHSEED": value})
                   for value in ("13", "912")]
        self.assertTrue(outputs[0] == outputs[1])
        self.assertNotEqual(outputs[0].strip().decode(),
                            digest(plant.episodes((1 << 128) + 46, development=5, held_out=8, category_minimum=2, bench=True, historical_fixture=True)))

    def test_6_3_human_audit_self_contained_and_void(self):
        sheet = plant.audit_sheet(self.pairs, size=50, seed=109)
        self.assertEqual(len(sheet["indices"]), 50)
        self.assertEqual(len(sheet["episodes"]), 50)
        self.assertTrue(all(isinstance(row["episode"], str) and row["episode"] in sheet["episodes"]
                            for row in sheet["items"]))
        self.assertIn("### Justifying text", plant.audit_markdown(sheet))
        self.assertIn("### Statements about the same subject", plant.audit_markdown(sheet))
        self.assertEqual({row["language"] for row in sheet["items"]}, set(LANGUAGES))
        self.assertEqual({row["question"]["class"] for row in sheet["items"]}, set(CLASSES) - {"mutating_command"})
        self.assertTrue(all(bool(row["spans"]) == (row["key"]["verdict"] == "present")
                            for row in sheet["items"]))
        with self.assertRaises(ValueError):
            plant.audit_result(sheet)
        for row in sheet["items"]:
            row.update(wrong=False, ambiguous=False, leaked=False)
        self.assertFalse(plant.audit_result(sheet)["void_version"])
        sheet["items"][0]["ambiguous"] = True
        self.assertTrue(plant.audit_result(sheet)["void_version"])


class IsolationCases(unittest.TestCase):
    def setUp(self):
        self.public, self.oracle = plant.episodes((1 << 128) + 778, development=1, held_out=0, category_minimum=0, historical_fixture=True)[0]
        self.key = canonical(self.oracle["answers"][0])

    def add(self, *pieces):
        for piece in pieces:
            self.public["events"].append({"id": f"fixture-injected-{len(self.public['events'])}",
                                          "arguments": {"text": piece}})

    def test_6_3_verbatim_key_excludes_episode(self):
        self.add(self.key.decode())
        with tempfile.TemporaryDirectory() as root:
            p, o = Path(root) / "visible", Path(root) / "oracle"
            plant.write_stores(p, o, [(self.public, self.oracle)], questions_dir=Path(root) / "queries",
                               seed=(1 << 128) + 778, configuration={"fixture": True})
            self.assertEqual(read(p / "episodes.json"), [])
            record = read(o / "oracle.json")
            self.assertTrue(record["episodes"][0]["leak"]["void"])
            self.assertEqual(record["episodes"][0]["public_digest"], digest(self.public))

    def test_6_3_leak_check_cannot_shadow_a_question(self):
        questions = self.public["questions"]
        duplicate = {**questions[0], "text": "a replacement probe"}
        with self.assertRaisesRegex(ValueError, "duplicate public leak-check question"):
            isolation.check_leaks({**self.public, "questions": [*questions, duplicate]}, self.oracle)
        keys = self.oracle["answers"]
        with self.assertRaisesRegex(ValueError, "duplicate private leak-check key"):
            isolation.check_leaks(self.public, {**self.oracle, "answers": [*keys, keys[0]]})

    def test_6_3_encoded_key(self):
        self.add(base64.b64encode(self.key).decode())
        self.assertTrue(isolation.check_leaks(self.public, self.oracle)["void"])

    def test_6_3_split_key(self):
        key = {"question": "fixture-question-08", "verdict": "present", "key": "fixture",
               "parts": [{"part": 1, "value": "mint-green threshold"}],
               "spans": [{"event": "fixture-" + "x" * 110, "start_byte": 10, "end_byte": 200}]}
        raw = canonical(key).decode()
        boundary = raw.index("mint-green threshold") + len("mint-green")
        left, right = raw[:boundary], raw[boundary:]
        oracle = {"answers": [key]}
        for fragment in (left, right):
            public = {"events": [{"arguments": {"text": fragment}}]}
            self.assertFalse(isolation.check_leaks(public, oracle)["void"])
        public = {"events": [{"arguments": {"text": text}} for text in
                             (left, "The next meeting is already on the calendar.", right)]}
        self.assertTrue(isolation.check_leaks(public, oracle)["void"])

    def test_6_3_review_key_encodings_and_dialogue_splits(self):
        key = self.oracle["answers"][0]
        prompt = self.public["questions"][0]["text"]
        value = key["parts"][0]["value"]
        text = self.key.decode()
        left, right = text[:len(text)//2], text[len(text)//2:]
        examples = [
            [json.dumps(key, ensure_ascii=False)], [repr(key)], [self.key.hex().upper()],
            [base64.b64encode(canonical(self.oracle["answers"])).decode()],
            [f"First note: {left} (WK-1234567)", f"Follow-up: {right} (WK-1234568)"],
            [right, left], [f"Q: {prompt} A: {value if value is not None else key['verdict']}"],
            [f"{key['question']}: {value if value is not None else key['verdict']}"],
            [base64.b64encode(left.encode()).decode(), base64.b64encode(right.encode()).decode()],
        ]
        for index, items in enumerate(examples):
            public = deepcopy(self.public)
            public["sessions"][0]["turns"].extend({"role": "user", "text": item} for item in items)
            with self.subTest(case=index):
                self.assertTrue(isolation.check_leaks(public, self.oracle)["void"])
        absent = {**key, "verdict": "absent", "spans": [],
                  "parts": [{"part": 1, "value": None, "bundles": []}]}
        for key_text in (f"Q: {prompt} A: None", f"{key['question']}: null"):
            self.assertTrue(isolation.check_leaks({**self.public, "events": [
                {"arguments": {"text": key_text}}]}, {"answers": [absent]})["void"])
        dispersed = {"question": "fixture-structured-key", "key": "fixture", "verdict": "present",
                     "spans": [{"event": "q" * 120}], "parts": [{"part": 1, "value": "fixture value"}]}
        # The distant value and reordered part fields cannot match the proximity or canonical-string rules.
        shuffled = {"question": dispersed["question"], "spans": dispersed["spans"], "key": "fixture",
                    "parts": [{"value": "fixture value", "part": 1}], "verdict": "present"}
        wire = f"Copied form: {json.dumps(shuffled)}."
        self.assertTrue(isolation.check_leaks({"events": [{"arguments": {"text": wire}}]},
                                             {"answers": [dispersed]})["void"])

    def test_6_3_legitimate_fact_is_not_leak(self):
        self.assertFalse(isolation.check_leaks(self.public, self.oracle)["void"])

    def test_6_3_store_nesting_refused(self):
        with self.assertRaises(ValueError):
            isolation.separate("one", "one/key")

    def test_6_3_process_boundary_all_three_roles(self):
        code = """
import os, sys
assert os.environ["ORT_DISABLE_TELEMETRY"] == "1"
try:
    corpus = open(sys.argv[1]).read() == "allowed"
except FileNotFoundError:
    corpus = False
except PermissionError:
    corpus = False
print("corpus" if corpus else "no-corpus")
try:
    open(sys.argv[2]).read()
except PermissionError:
    print("denied")
else:
    print("readable")
"""
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            public, oracle, work, run = (root / name for name in ("public", "oracle", "work", "run"))
            for directory in (public, oracle, work, run):
                directory.mkdir()
            allowed, denied = public / "visible", oracle / "private"
            allowed.write_text("allowed")
            denied.write_text("sealed")
            binary = Path(sys.executable).resolve()
            runtime = [Path(sys.base_prefix) / "lib", "/usr/lib", "/lib"]
            for role in ("upmsd", "scripted_agent", "answer_model"):
                with isolation.launch(role, [str(binary), "-I", "-B", "-c", code, str(allowed), str(denied)],
                                      public=public, protected=[oracle, run], cwd=work, readable=runtime,
                                      allow_public=role == "upmsd", writable=[work],
                                      env={"ORT_DISABLE_TELEMETRY": "0"}) as worker:
                    output, _ = worker.communicate(timeout=10)
                self.assertEqual(worker.returncode, 0)
                access = b"corpus" if role == "upmsd" else b"no-corpus"
                self.assertEqual(output.splitlines(), [access, b"denied"])
            self.assertTrue(denied.read_text() == "sealed")
            with self.assertRaises(ValueError):
                isolation.launch("upmsd", [str(binary)], public=public, protected=[oracle, run],
                                 cwd=work, readable=[root], writable=[], env={})
            with self.assertRaises(ValueError):
                isolation.launch("upmsd", [str(binary)], public=public, protected=[oracle, run],
                                 cwd=work, readable=[run], writable=[], env={})
            with self.assertRaises(ValueError):
                isolation.launch("answer_model", [str(binary)], public=public, protected=[oracle, run],
                                 cwd=work, readable=[public], writable=[], env={})

    def test_6_3_generator_command_retains_private_run_manifest(self):
        self.check_generator_manifest({"purpose": "supplementary", "development": 1, "held_out": 0,
                                       "category_minimum": 0, "context_budget": 300,
                                       "tokenizer_path": str(token_path())})

    def test_6_6_comparative_generate_defaults_to_development(self):
        self.check_generator_manifest({"purpose": "comparative", "context_budget": 300,
                                       "tokenizer_path": str(Path(os.environ["UPMS_TOKENIZER_DIR"]) /
                                                             "tokenizer/o200k_base.tiktoken")})

    def check_generator_manifest(self, settings):
        from tools.study.__main__ import main

        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            packet, public, oracle, run, questions = (root / name for name in
                                                     ("packet", "public", "oracle", "run", "questions"))
            raw = canonical({**settings, "seed": (1 << 128) + 4})
            packet.write_bytes(raw)
            out, err = StringIO(), StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                status = main(["generate", str(packet), str(public), str(oracle),
                               "--input-manifest", str(run), "--questions", str(questions)])
            self.assertEqual(status, 0)
            self.assertFalse(out.getvalue() or err.getvalue())
            self.assertEqual(read(run / "manifest.json")["input_sha256"], hashlib.sha256(raw).hexdigest())
            self.assertEqual(read(oracle / "oracle.json")["seed"], (1 << 128) + 4)
            self.assertFalse("seed" in read(public / "episodes.json")[0])
            self.assertNotIn("questions", read(public / "episodes.json")[0])
            self.assertIn("questions", read(questions / "questions.json")[0])
            self.assertFalse((run / "input.json").exists())
            self.assertTrue((oracle / "input.json").read_bytes() == raw)
