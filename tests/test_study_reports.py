"""Sample frames, adjudication and release accounting (Evidence §§6.6–6.9, D2 §10.7)."""
from copy import deepcopy
import unittest

from tools.study import reports
from tools.study.records import digest


def judgment(first, second, *, resolved=None, **fields):
    return {**fields, "first": {"adjudicator": "h1", "value": first},
            "second": {"adjudicator": "h2", "value": second},
            **({"resolution": {"adjudicator": "h3", "reason": "reviewed together", "value": resolved}}
               if resolved is not None else {})}


class DeclarationCases(unittest.TestCase):
    @staticmethod
    def duplicate_frames():
        row = {"split": "qualification", "write": "w", "language": "en", "context": "fixture",
               "mentions": [{"id": "m", "text": "it", "declared": "ref"}]}
        return ([row, row], [{**row, "mentions": row["mentions"] * 2}])

    def test_6_7_duplicate_declarations_refused_before_draw(self):
        for frame in self.duplicate_frames():
            with self.subTest(frame=frame), self.assertRaisesRegex(ValueError, "duplicate"):
                reports.declaration_sample(frame, size=1, seed=1)

    def test_6_7_duplicate_sampled_declarations_refused_in_report(self):
        refs = [judgment("ref", "ref", write="w", mention="m")]
        for frame in self.duplicate_frames():
            with self.subTest(frame=frame), self.assertRaisesRegex(ValueError, "duplicate"):
                reports.declaration_report({"items": frame}, refs, versions={})

    def test_6_7_sample_references_blinded_and_ambiguous_denominator(self):
        writes = [
            {"split": "qualification", "write": lang, "language": lang, "context": {"fixture": True},
             "mentions": [{"id": "mention", "text": "it", "declared": "ref"}]}
            for lang in ("en", "zh", "mixed")
        ]
        sample = reports.declaration_sample(writes, size=3, seed=42)
        self.assertTrue(all("declared" not in row["mentions"][0] for row in sample["blind_sheet"]))
        refs = [judgment("ref", "ref", write="en", mention="mention"),
                judgment("another", "another", write="zh", mention="mention"),
                judgment("one", "two", resolved="ambiguous", write="mixed", mention="mention")]
        result = reports.declaration_report(sample, refs, versions={"rules": "fixture"})
        self.assertEqual(result["breakdown"]["all"]["counts"], {"correct": 1, "wrong": 1, "ambiguous": 1})
        self.assertEqual(result["breakdown"]["all"]["wrong_denominator"], 2)
        self.assertAlmostEqual(result["breakdown"]["all"]["wrong_upper_95"], 0.95**0.5)
        self.assertEqual(result["breakdown"]["mixed"]["disagreement_rate"], 1)
        self.assertIsNone(result["breakdown"]["mixed"]["wrong_upper_95"])
        self.assertNotIn("pass", result)


class JudgeCases(unittest.TestCase):
    def test_6_6_judge_identity_reconciles_sample_and_references(self):
        row = {"item": "q", "split": "held_out", "language": "en", "category": "continuation",
               "consequential_authorization_or_attribution": True, "material": {},
               "model_scores": {"1": "correct_grounded"}}
        with self.assertRaisesRegex(ValueError, "duplicate judge item"):
            reports.judge_sample([row, row], seed=1)
        ref = judgment("correct_grounded", "correct_grounded", item="q", part="1")
        other = {**ref, "item": "unused"}
        with self.assertRaisesRegex(ValueError, "duplicate sampled judge item"):
            reports.judge_report({"forced": [row], "items": [row]}, [ref], owner_limit=1, versions={})
        with self.assertRaisesRegex(ValueError, "differs from sampled parts"):
            reports.judge_report({"forced": [row], "items": []}, [ref, other], owner_limit=1, versions={})

    def test_6_6_forced_and_stratified_human_judge_sample(self):
        questions = [
            {"split": "held_out", "item": i, "language": "mixed" if i in {5, 6} else "en",
             "category": "continuation", "consequential_authorization_or_attribution": i == 0,
             "material": {"opaque": i}, "model_scores": {"1": "correct_grounded"}} for i in range(7)
        ]
        sample = reports.judge_sample(questions, seed=54)
        self.assertEqual([row["item"] for row in sample["forced"]], [0])
        self.assertEqual(len(sample["items"]), 2)
        self.assertTrue(all("model_scores" not in row for row in sample["blind_sheet"]))
        identities = [row["item"] for row in sample["blind_sheet"]]
        refs = [judgment("correct_grounded", "wrong", resolved="wrong", item=0, part="1")]
        refs += [judgment("correct_grounded", "correct_grounded", item=i, part="1") for i in identities[1:]]
        result = reports.judge_report(sample, refs, owner_limit=0.85, versions={"rubric": "fixture"})
        self.assertEqual(result["breakdown"]["all"]["agreement"], 2 / 3)
        self.assertFalse(result["judge_usable"])
        self.assertEqual(result["breakdown"]["en"]["disagreements"], 1)

    def test_6_6_adjudicators_and_resolution_are_required(self):
        one = judgment("right", "wrong")
        with self.assertRaises(ValueError):
            reports.adjudication(one, values=None)
        one["second"]["adjudicator"] = one["first"]["adjudicator"]
        one["resolution"] = {"adjudicator": "third", "reason": "fixture", "value": "wrong"}
        with self.assertRaises(ValueError):
            reports.adjudication(one, values=None)


class RetrievalCases(unittest.TestCase):
    @staticmethod
    def fixture():
        episodes = [{"episode": "p", "split": "held_out", "language": "en",
                     "spans": {"one": "draft", "two": "current", "three": "other"},
                     "questions": [{"id": "q", "class": "explanation"}], "planted_reference": {"q": "two"}}]
        sample = reports.retrieval_sample(episodes, size=1, seed=4)
        judgments = [judgment(True, True, question="q", span="one"),
                     judgment(True, False, resolved=True, question="q", span="two"),
                     judgment(False, False, question="q", span="three")]
        execution = {"question": "q", "stage": "pre_pagination_within_budget",
                     "exact_plan": {"query_shape": "fixture"}, "within_budget_exact": ["three"],
                     "within_budget_similarity_only": ["two"],
                     "statement_ids": ["1", "2", "3"],
                     "statements": [{"id": "1", "adjudicator": "h", "supported": True, "citations": []},
                                    {"id": "2", "adjudicator": "h", "supported": True, "citations": ["two"]},
                                    {"id": "3", "adjudicator": "h", "supported": False, "citations": ["three"]}]}
        return sample, judgments, execution

    def test_6_8_fidelity_recall_and_supported_answer_are_separate(self):
        sample, judgments, execution = self.fixture()
        calls = []
        def matcher(plan, spans):
            calls.append((plan, set(spans)))
            return {"one", "three"}

        report = reports.retrieval_report(sample, judgments, [execution],
                                          reference_matcher=matcher, versions={"matcher": "fixture"})
        self.assertEqual(len(calls), 1)
        summary = report["breakdown"]["en"]
        self.assertEqual(summary["denominator"], 2)
        self.assertEqual(summary["counts"], {"plan_fidelity_matches": 1, "R_pass_exact": 0,
                                             "R_pass_with_similarity": 1})
        self.assertEqual(summary["disagreement_rate"], 1 / 3)
        self.assertEqual(summary["supported_answer_error"]["explanation"],
                         {"uncited": 1, "unsupported": 1, "denominator": 2, "rate": 0.5})

    def test_6_8_exhaustive_reference_and_measurement_stage_required(self):
        sample, judgments, execution = self.fixture()
        with self.assertRaises((KeyError, ValueError)):
            reports.retrieval_report(sample, judgments[1:], [execution], reference_matcher=lambda *_: [],
                                     versions={"matcher": "fixture"})
        execution["stage"] = "first_page"
        with self.assertRaises(ValueError):
            reports.retrieval_report(sample, judgments, [execution], reference_matcher=lambda *_: [],
                                     versions={"matcher": "fixture"})

    def test_6_8_statement_counts_require_the_released_inventory(self):
        sample, judgments, execution = self.fixture()
        def run(rows):
            return reports.retrieval_report(sample, judgments, [{**execution, "statements": rows}],
                                            reference_matcher=lambda *_: [], versions={})

        rows = execution["statements"]
        self.assertEqual([row["id"] for row in run(rows[::-1])["statements"]], execution["statement_ids"])
        with self.assertRaisesRegex(ValueError, "duplicate retrieval statement"):
            run([*rows, rows[-1]])
        with self.assertRaisesRegex(ValueError, "differ from the released statements"):
            run(rows[:-1])

    def test_6_8_retrieval_frame_rejects_duplicate_episodes_and_questions(self):
        sample, judgments, execution = self.fixture()
        episode = sample["items"][0]
        other = {**episode, "questions": [{**episode["questions"][0], "id": "different"}]}
        with self.assertRaisesRegex(ValueError, "duplicate retrieval episode"):
            reports.retrieval_sample([episode, other], size=1, seed=4)
        changed = {**episode, "questions": episode["questions"] * 2}
        with self.assertRaisesRegex(ValueError, "duplicate retrieval question"):
            reports.retrieval_report({"items": [changed]}, judgments, [execution],
                                     reference_matcher=lambda *_: [], versions={})


class CoordinationCases(unittest.TestCase):
    @staticmethod
    def fixture():
        return {"episode": "ep", "language": "mixed",
                "reference": [{"id": f"r{i}", "kind": "decision", "key": str(i), "value": "fixture"}
                              for i in range(4)],
                "observed": [{"id": "o0", "kind": "decision", "key": "0", "value": "fixture"},
                             {"id": "o1", "kind": "decision", "key": "new", "value": "fixture"},
                             {"id": "o2", "kind": "blocker", "key": "2", "value": "fixture"},
                             {"id": "o3", "kind": "decision", "key": "spurious", "value": "fixture"}],
                "matches": [{"act": f"r{i}", "record": f"o{i}", "adjudicator": "human", "value_matches": True}
                            for i in range(3)], "second_review": []}

    def test_6_9_capture_confusion_and_spurious_have_correct_denominator(self):
        output = reports.coordination_report([self.fixture()], roster=["ep"], versions={"rubric": "fixture"})
        result = output["breakdown"]["mixed"]["decision"]
        self.assertEqual(result["capture_rate"], 0.5)
        self.assertEqual(result["denominator"], 4)
        self.assertEqual(set(result["counts"].values()), {1})

    def test_6_9_episode_and_within_episode_identities(self):
        episode = self.fixture()
        with self.assertRaisesRegex(ValueError, "duplicate coordination episode"):
            reports.coordination_sample([episode, episode], size=2, seed=1)
        with self.assertRaisesRegex(ValueError, "duplicate coordination episode"):
            reports.coordination_report([episode, episode], roster=["ep"], versions={})
        episode["reference"].append(episode["reference"][0])
        with self.assertRaisesRegex(ValueError, "duplicate reference act"):
            reports.coordination_sample([episode], size=2, seed=1)

    def test_6_9_one_to_one_links(self):
        bad = self.fixture()
        bad["matches"][1]["record"] = bad["matches"][0]["record"]
        with self.assertRaises(ValueError):
            reports.coordination_report([bad], roster=["ep"], versions={"rubric": "fixture"})

    def test_6_9_second_review_changes_census_visibly(self):
        episode = self.fixture()
        sample = reports.coordination_sample([episode], size=2, seed=15)
        self.assertEqual(len(sample["items"]), 2)
        first = {"record": "o0", "value_matches": True}
        second = {"record": "o0", "value_matches": False}
        episode["second_review"] = [judgment(first, second, resolved=second, act="r0")]
        answer = reports.coordination_report([episode], roster=["ep"], versions={"rubric": "fixture"})
        summary = answer["breakdown"]["mixed"]["decision"]
        self.assertEqual(summary["second_review_denominator"], 1)
        self.assertEqual(summary["disagreement_rate"], 1)
        self.assertEqual(summary["capture_rate"], 0.25)

    def test_6_9_coordination_census_names_gaps_and_withholds_partial_rates(self):
        measured = self.fixture()
        failed = {**measured, "episode": "failed", "observed": [], "matches": []}
        del failed["second_review"]
        roster = ["ep", "failed"]
        full = reports.coordination_report([failed, measured], roster=roster, versions={})
        self.assertTrue(full["complete"])
        self.assertEqual(full["breakdown"]["mixed"]["decision"]["capture_rate"], 0.25)
        extra = {**measured, "episode": "extra"}
        partial = reports.coordination_report([measured, extra], roster=roster, versions={})
        self.assertFalse(partial["complete"])
        self.assertEqual((partial["missing_episodes"], partial["unplanned_episodes"]), (["failed"], ["extra"]))
        self.assertEqual(partial["episodes"], [measured, extra])
        panel = partial["breakdown"]["mixed"]["decision"]
        self.assertEqual(panel["denominator"], 4)
        self.assertIsNone(panel["capture_rate"])
        with self.assertRaisesRegex(ValueError, "duplicate planned coordination episode"):
            reports.coordination_report([measured], roster=["ep", "ep"], versions={})


class ContextCases(unittest.TestCase):
    @staticmethod
    def fixture():
        def release(identity):
            return {"release": identity, "C_ref": 20, "G_ref": 7, "E_ref": 3, "model_tokens": "unknown"}
        sessions = [{"condition": condition, "session": "s", "first_task": "t1", "push": release("p"), "S": setup}
                    for condition, setup in (("UPMS", 100), ("B1", 70))]
        tasks = [{"condition": session["condition"], "session": "s", "task": task,
                  "class": "recall", "family": "exact", "language": "zh",
                  "mode": "tool-mediated", "runtime": "fixture",
                  "budget": {"reference_tokens": 90}, "releases": [release(task)],
                  "n_call": "unknown" if task == "t1" else 1,
                  "n_comp": "unknown" if task == "t1" else 0, "indicators": {"wc": 0}}
                 for session in sessions for task in ("t1", "t2")]
        roster = {"conditions": ["UPMS", "B1"], "tasks": {
            row["task"]: {key: row[key] for key in ("class", "family", "language", "budget")}
            for row in tasks if row["condition"] == "UPMS"}}
        return tasks, sessions, roster

    def test_10_7_release_with_envelope_and_first_task_push_and_separate_setup(self):
        tasks, sessions, roster = self.fixture()
        result = reports.context_report(tasks, sessions, roster=roster, versions={"tokenizer": "fixture"})
        units = result["tasks"]
        self.assertEqual([row["X"] for row in units], [60, 30, 60, 30])
        self.assertEqual([row["S"] for row in result["setup_by_session"]], [100, 70])
        self.assertTrue(all("S" not in row for row in units))
        self.assertEqual(result["inputs"]["tasks"], digest(tasks))
        self.assertEqual(len(result["setup_by_session"]), 2)
        for row in result["breakdown"]:
            self.assertEqual(row["n_comp"], {"known": 1, "unknown": 1, "planned": 2, "median": 0, "p95": 0})
            self.assertEqual(row["n_call"], {"known": 1, "unknown": 1, "planned": 2, "median": 1, "p95": 1})
        self.assertEqual(units[0]["X_mod"], "unknown")

    def test_10_7_duplicate_release_and_changed_matched_budget_rejected(self):
        tasks, sessions, roster = self.fixture()
        bad = deepcopy(tasks)
        bad[1]["releases"] = bad[0]["releases"]
        with self.assertRaises(ValueError):
            reports.context_report(bad, sessions, roster=roster, versions={"tokenizer": "fixture"})
        tasks[1]["budget"] = {"reference_tokens": 120}
        with self.assertRaises(ValueError):
            reports.context_report(tasks, sessions, roster=roster, versions={"tokenizer": "fixture"})

    def test_10_7_only_complete_frozen_rosters_enter_comparison(self):
        tasks, sessions, roster = self.fixture()
        roster["conditions"] += ["absent"]
        extra = {**tasks[1], "task": "unplanned", "releases": []}
        result = reports.context_report([tasks[0], extra, *tasks[2:]], sessions, roster=roster, versions={})
        self.assertEqual(result["coverage"], {
            "B1": {"missing": [], "extra": [], "eligible": True},
            "UPMS": {"missing": ["t2"], "extra": ["unplanned"], "eligible": False},
            "absent": {"missing": ["t1", "t2"], "extra": [], "eligible": False},
        })
        self.assertEqual([row["group"][0] for row in result["breakdown"]], ["B1"])
        self.assertEqual(result["breakdown"][0]["X"]["median"], 45)
        self.assertEqual([row["source"]["task"] for row in result["tasks"]], ["t1", "unplanned", "t1", "t2"])
        self.assertEqual(result["inputs"]["roster"], digest(roster))

    def test_10_7_unknown_first_stream_reserves_push_for_first_task(self):
        tasks, sessions, roster = self.fixture()
        tasks[0]["releases"] = "unknown"
        output = reports.context_report(tasks, sessions, roster=roster, versions={})
        self.assertEqual([row["X"] for row in output["tasks"]], ["unknown", 30, 60, 30])
        self.assertEqual(output["breakdown"][1]["X"]["unknown"], 1)
        tasks[1]["releases"] = [sessions[0]["push"]]
        with self.assertRaisesRegex(ValueError, "session push appears in a task release stream"):
            reports.context_report(tasks, sessions, roster=roster, versions={})

    def test_10_7_extra_only_condition_and_median_denominator(self):
        tasks, sessions, roster = self.fixture()
        tasks[0]["releases"] = "unknown"
        summary = reports.context_report(tasks, sessions, roster=roster, versions={})["breakdown"][1]["X"]
        self.assertEqual(summary, {"known": 1, "unknown": 1, "planned": 2, "median": 30, "p95": 30})
        unplanned = {**tasks[1], "task": "unplanned", "releases": []}
        output = reports.context_report([*tasks, unplanned], sessions, roster=roster, versions={})
        self.assertEqual(output["coverage"]["UPMS"], {"missing": [], "extra": ["unplanned"], "eligible": False})
        self.assertEqual([row["group"][0] for row in output["breakdown"]], ["B1"])
