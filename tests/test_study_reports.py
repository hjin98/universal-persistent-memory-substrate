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
                     "statements": [{"adjudicator": "h", "supported": True, "citations": []},
                                    {"adjudicator": "h", "supported": True, "citations": ["two"]},
                                    {"adjudicator": "h", "supported": False, "citations": ["three"]}]}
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
        output = reports.coordination_report([self.fixture()], versions={"rubric": "fixture"})
        result = output["breakdown"]["mixed"]["decision"]
        self.assertEqual(result["capture_rate"], 0.5)
        self.assertEqual(result["denominator"], 4)
        self.assertEqual(set(result["counts"].values()), {1})

    def test_6_9_one_to_one_links(self):
        bad = self.fixture()
        bad["matches"][1]["record"] = bad["matches"][0]["record"]
        with self.assertRaises(ValueError):
            reports.coordination_report([bad], versions={"rubric": "fixture"})

    def test_6_9_second_review_changes_census_visibly(self):
        episode = self.fixture()
        sample = reports.coordination_sample([episode], size=2, seed=15)
        self.assertEqual(len(sample["items"]), 2)
        first = {"record": "o0", "value_matches": True}
        second = {"record": "o0", "value_matches": False}
        episode["second_review"] = [judgment(first, second, resolved=second, act="r0")]
        answer = reports.coordination_report([episode], versions={"rubric": "fixture"})
        summary = answer["breakdown"]["mixed"]["decision"]
        self.assertEqual(summary["second_review_denominator"], 1)
        self.assertEqual(summary["disagreement_rate"], 1)
        self.assertEqual(summary["capture_rate"], 0.25)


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
        return tasks, sessions

    def test_10_7_release_with_envelope_and_first_task_push_and_separate_setup(self):
        tasks, sessions = self.fixture()
        result = reports.context_report(tasks, sessions, versions={"tokenizer": "fixture"})
        units = result["tasks"]
        self.assertEqual([row["X"] for row in units], [60, 30, 60, 30])
        self.assertEqual([row["S"] for row in result["setup_by_session"]], [100, 70])
        self.assertTrue(all("S" not in row for row in units))
        self.assertEqual(result["inputs"]["tasks"], digest(tasks))
        self.assertEqual(len(result["setup_by_session"]), 2)
        for row in result["breakdown"]:
            self.assertEqual(row["n_comp"], {"known": 1, "unknown": 1, "median": 0, "p95": 0})
            self.assertEqual(row["n_call"], {"known": 1, "unknown": 1, "median": 1, "p95": 1})
        self.assertEqual(units[0]["X_mod"], "unknown")

    def test_10_7_duplicate_release_and_changed_matched_budget_rejected(self):
        tasks, sessions = self.fixture()
        bad = deepcopy(tasks)
        bad[1]["releases"] = bad[0]["releases"]
        with self.assertRaises(ValueError):
            reports.context_report(bad, sessions, versions={"tokenizer": "fixture"})
        tasks[1]["budget"] = {"reference_tokens": 120}
        with self.assertRaises(ValueError):
            reports.context_report(tasks, sessions, versions={"tokenizer": "fixture"})
