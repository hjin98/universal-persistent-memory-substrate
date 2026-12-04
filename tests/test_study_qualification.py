"""Joint fixed-size attempts and population accounting (Evidence §§6.2, 6.5, §7)."""
from copy import deepcopy
import hashlib
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from tools.study.qualification import CLASS_RATES, FREEZE_SCHEMA, Lineage, freeze
from tools.study.records import digest, evidence, read



def request_pack(prefix, classes):
    plan_roster, rows = [], []
    for cls in classes:
        for i in range(12):
            episode = f"{prefix}{i}"
            entry = {"episode": episode, "request": f"{episode}-{cls}", "class": cls,
                     "split": "held_out", "language": ("en", "zh", "mixed")[i % 3], "family": "exact",
                     "independence": {"seeds": [episode], "facts": [episode], "source_sessions": []}}
            plan_roster.append(entry)
            checks = {name: True for name in ("no_false_negative_prune", "exact_route_agreement",
                                               "no_hidden_coverage", "no_limitation_as_finding",
                                               "grounded_statements", "no_wrong_target", "required_gaps")}
            rows.append({**entry, "budget_limited": False, "kstar": 1, "parts": 1, "grounded_correct": 1,
                         "confident_wrong": False, "reachable": True, "refused": False,
                         "misleading_orientation": False, "cold_start": True, "cold_start_success": True,
                         "X": 50, "structural_checks": checks,
                         "metrics": {key: 1 for key in
                                     ("context", "context_limit", "engine", "engine_limit",
                                      "internal_tokens", "internal_tokens_limit")}})
    return plan_roster, rows


def plan_pack(prefix, classes=("recall", "mutating_command"), context=True):
    classes = list(classes)
    roster, rows = request_pack(prefix, classes)
    scopes = [{"class": cls, "language": "*", "family": family} for cls in classes for family in ("*", "exact")]
    populations, sizes, anticipated, limits = [], {}, {}, {}
    for scope in scopes:
        cls = scope["class"]
        limits.setdefault(cls, {})
        for rate in sorted(CLASS_RATES[cls] | ({"p_x"} if context else set())):
            key = "/".join((cls, scope["language"], scope["family"], rate))
            populations.append({**scope, "rate": rate})
            sizes[key] = 9
            anticipated[key] = 0.95
            limits[cls][rate] = 0.15 if rate in {"u", "u_or_partial", "cold_start_success"} else 0.75
    frozen = {
        "d4_revision": "D4/fixture", "evidence_revision": "EV/fixture", "profile_revision": "Profile/fixture",
        "build_hashes": {"product": digest("fixture")}, "configuration_revision": "config/fixture",
        "generator_versions": {"fixture": "1"}, "generator_seeds": {"split": 1}, "random_seeds": {"run": 3},
        "rubric": "rubric/fixture", "judge": "judge/fixture", "class_sets": [classes],
        "owner_values": {"rate_limits": limits, "calibration_success": anticipated,
                         "class_budgets": {cls: {"engine_seconds": 1, "internal_tokens": 100,
                                                 "returned_context": 300, "structure": 100} for cls in classes},
                         "x_max": 100 if context else None, "q_x": 0.75},
        "attempt_schedule": {"kind": "geometric", "alpha": 0.05, "ratio": 0.5},
        "claims": scopes, "populations": populations, "sizes": sizes, "answer_model": "model/fixture",
        "harness": "harness/fixture", "baseline_versions": {name: "fixture" for name in ("B0", "B1", "B2")},
        "context_budget": {"reference_tokens": 300}, "answer_seeds": [1, 2, 3],
        "study_lineage": "fixture", "attempt_number": 1, "attempt_level": "1/40",
        "judge_agreement_limit": 0.9, "declaration_sample": {"size": 5, "seed": 3},
        "retrieval_sample": {"size": 8, "seed": 4}, "population_source": "fixture",
        "sampling_mechanism": "fixture", "language_proportions": {"en": 0.4, "zh": 0.3, "mixed": 0.3},
        "workload_proportions": {"exact": 1}, "variant_history": [{"version": "v1", "split": "development"}],
        "calibration_digest": digest("calibration fixture"), "reference_tokenizer": "tokenizer/fixture",
    }
    return {"freeze": frozen, "roster": roster, "class_set": classes, "claim_scopes": scopes}, rows


class QualificationCases(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.lineage = Lineage(Path(self.directory.name) / "lineage")
        self.plan, self.rows = plan_pack("a")
        self.lineage.initialize(schedule=self.plan["freeze"]["attempt_schedule"],
                                development={"episodes": ["dev"], "origins": [["seed", "dev"]]})

    def test_6_5_refuses_each_missing_freeze_field(self):
        frozen = self.plan["freeze"]
        self.assertTrue(freeze(frozen)["valid"])
        self.assertEqual(set(frozen), set(FREEZE_SCHEMA))
        for field in frozen:
            changed = {key: value for key, value in frozen.items() if key != field}
            with self.subTest(field=field), self.assertRaises(ValueError):
                freeze(changed)

    def test_6_5_rejects_nested_empty_and_incomplete_freeze(self):
        baseline = self.plan["freeze"]
        for key, value in (
            ("build_hashes", {"upmsd": ""}), ("build_hashes", {"upmsd": None}),
            ("generator_seeds", {"held_out": None}), ("generator_versions", {"f-plant": ""}),
            ("rubric", " "), ("judge", "\n"), ("claims", [None]),
            ("context_budget", {"reference_tokens": None}), ("random_seeds", {"x": None}),
            ("populations", baseline["populations"][:1]), ("claims", baseline["claims"][:1]),
        ):
            with self.subTest(field=key), self.assertRaises(ValueError):
                freeze({**baseline, key: value})

    def test_10_6_explicit_schedule_cannot_spend_above_five_percent(self):
        baseline = self.plan["freeze"]
        overspend = {"kind": "explicit", "levels": [0.035, 0.025]}
        with self.assertRaises(ValueError):
            freeze({**baseline, "attempt_schedule": overspend})
        with self.assertRaises(ValueError):
            Lineage(Path(self.directory.name) / "overspend").initialize(
                schedule=overspend, development={"episodes": [], "origins": []})

    def test_10_6_changed_limit_needs_owner_reason(self):
        self.lineage.enroll(self.plan)
        prior = self.lineage.assess(1, self.rows)
        next_plan, _ = plan_pack("b")
        next_plan["freeze"].update(attempt_number=2, attempt_level="1/80")
        next_plan["freeze"]["owner_values"]["rate_limits"]["recall"]["e_wc"] = 0.8
        change = {"reason": " ", "owner_record": "owner fixture", "after_result_digest": digest(prior)}
        with self.assertRaises(ValueError):
            self.lineage.enroll({**next_plan, "owner_change": change})
        change["reason"] = "fixture decision"
        self.assertEqual(self.lineage.enroll({**next_plan, "owner_change": change})["attempt"], 2)

    def test_10_6_engine_and_token_caps_both_gate(self):
        for measure in ("engine", "internal_tokens"):
            with self.subTest(measure=measure):
                lineage = Lineage(Path(self.directory.name) / measure)
                lineage.initialize(schedule=self.plan["freeze"]["attempt_schedule"],
                                   development={"episodes": [], "origins": []})
                lineage.enroll(self.plan)
                rows = deepcopy(self.rows)
                for row in rows:
                    row["metrics"][measure] = 2
                report = lineage.assess(1, rows)
                self.assertEqual(report["accepted_classes"], [])
                exceeded = {item["measure"] for item in report["resources"] if not item["passes"]}
                self.assertEqual(exceeded, {measure})

    def test_10_6_invalid_inputs_are_consumed_before_evaluation(self):
        invalid = (("nan", lambda rows: rows[0]["metrics"].update(engine=float("nan"))),
                   ("list", lambda rows: rows[0].update(structural_checks=["wrong shape"])))
        for name, change in invalid:
            with self.subTest(case=name):
                lineage = Lineage(Path(self.directory.name) / name)
                lineage.initialize(schedule=self.plan["freeze"]["attempt_schedule"],
                                   development={"episodes": [], "origins": []})
                lineage.enroll(self.plan)
                rows = deepcopy(self.rows)
                change(rows)
                result = lineage.assess(1, rows)
                self.assertEqual(result["status"], "invalid_attempt")
                self.assertTrue((lineage.root / "00000001.input.json").exists())
                self.assertTrue((lineage.root / "00000001.result.json").exists())
                with self.assertRaises(ValueError):
                    lineage.assess(1, self.rows)

    def test_10_6_interrupted_attempt_cannot_accept_replacement_input(self):
        self.lineage.enroll(self.plan)
        def interrupt_after_receipt(*_):
            receipt = self.lineage.root / "00000001.receipt.json"
            self.assertTrue(receipt.exists())
            raw = (self.lineage.root / "00000001.input.json").read_bytes()
            self.assertEqual(read(receipt)["input_digest"], hashlib.sha256(raw).hexdigest())
            raise KeyboardInterrupt

        with patch.object(self.lineage, "_evaluate", side_effect=interrupt_after_receipt):
            with self.assertRaises(KeyboardInterrupt):
                self.lineage.assess(1, self.rows)
        input_path = self.lineage.root / "00000001.input.json"
        pinned_input = input_path.read_bytes()
        self.assertFalse((self.lineage.root / "00000001.result.json").exists())
        with self.assertRaises((ValueError, FileExistsError)):
            self.lineage.assess(1, self.rows[:-1])
        self.assertEqual(input_path.read_bytes(), pinned_input)

    def test_6_2_joint_all_or_nothing_and_alpha_continues(self):
        first = self.lineage.enroll(self.plan)
        self.assertEqual(first["alpha"], 0.025)
        self.rows[0]["structural_checks"]["no_false_negative_prune"] = False
        report = self.lineage.assess(1, self.rows)
        self.assertEqual(report["accepted_classes"], [])
        self.assertEqual(report["status"], "fail")
        self.assertEqual(report["structural_failures"][0]["check"], "no_false_negative_prune")
        two, rows = plan_pack("b")
        two["freeze"].update(configuration_revision="renamed plan", attempt_number=2, attempt_level="1/80")
        self.assertEqual(self.lineage.enroll(two)["alpha"], 0.0125)
        report = self.lineage.assess(2, rows)
        self.assertEqual(report["accepted_classes"], self.plan["class_set"])
        self.assertEqual(report["earlier_attempts"][0]["status"], "fail")
        self.assertTrue(all(bound["alpha"] == 0.0125 for bound in report["bounds"]))
        self.assertTrue(all("passes" not in row for row in report["per_language_descriptive"]))

    def test_10_6_unknown_keeps_known_error_and_excludes_only_conditional(self):
        self.lineage.enroll(self.plan)
        self.rows[0].update(kstar="unknown", grounded_correct=0, confident_wrong=True)
        self.rows[12].update(reachable="unknown", refused=True)
        result = self.lineage.assess(1, self.rows)
        self.assertEqual(result["status"], "pass")
        observed = {(row["class"], row["rate"]): row for row in result["bounds"] if row["family"] == "*"}
        self.assertEqual(observed[("recall", "e_wc")]["denominator"], 12)
        self.assertEqual(observed[("recall", "e_wc")]["indicated"], 1)
        self.assertEqual(observed[("recall", "a_u")]["denominator"], 11)
        self.assertEqual(observed[("recall", "unknown_share")]["indicated"], 1)
        self.assertEqual(observed[("mutating_command", "refusal")]["denominator"], 11)
        self.assertEqual(observed[("mutating_command", "refusal")]["indicated"], 0)
        self.assertEqual(observed[("mutating_command", "unknown_share")]["indicated"], 1)

    def test_10_6_enrollment_requires_fresh_independent_fixed_roster(self):
        bad = deepcopy(self.plan)
        bad["roster"][0]["independence"]["seeds"] = ["dev"]
        bad["roster"][12]["independence"] = bad["roster"][0]["independence"]
        with self.assertRaises(ValueError):
            self.lineage.enroll(bad)
        bad = deepcopy(self.plan)
        bad["roster"].append({**bad["roster"][0], "request": "other"})
        with self.assertRaises(ValueError):
            self.lineage.enroll(bad)
        self.lineage.enroll(self.plan)
        self.lineage.assess(1, self.rows)
        self.plan["freeze"].update(attempt_number=2, attempt_level="1/80")
        with self.assertRaises(ValueError):
            self.lineage.enroll(self.plan)

    def test_10_6_incomplete_attempt_retained_and_cannot_be_extended(self):
        self.lineage.enroll(self.plan)
        invalid = self.lineage.assess(1, self.rows[:-1])
        self.assertEqual(invalid["status"], "invalid_attempt")
        self.assertEqual(invalid["accepted_classes"], [])
        self.assertEqual(len(invalid["items"]), len(self.rows) - 1)
        with self.assertRaises(ValueError):
            self.lineage.assess(1, self.rows)

    def test_10_6_joint_bound_failure_despite_passing_point_estimate(self):
        self.lineage.enroll(self.plan)
        for row in self.rows[:8]:
            row["confident_wrong"] = True
        report = self.lineage.assess(1, self.rows)
        required = next(r for r in report["bounds"] if r["rate"] == "e_wc")
        self.assertLessEqual(required["estimate"], required["limit"])
        self.assertGreater(required["bound"], required["limit"])
        self.assertEqual(report["accepted_classes"], [])

    def test_10_6_excludes_non_counted_but_retains_structural_failures(self):
        self.lineage.enroll(self.plan)
        more = deepcopy(self.rows[0])
        more["request"] = "not-counted"
        more["structural_checks"]["grounded_statements"] = False
        report = self.lineage.assess(1, [*self.rows, more])
        self.assertEqual(len(report["count_exclusions"]), 1)
        self.assertEqual(len(report["items"]), len(self.rows) + 1)
        self.assertEqual(report["status"], "fail")
        self.assertTrue(all(bound["denominator"] == 12 for bound in report["bounds"]))

    def test_10_7_context_unknown_does_not_pass_exceedance_bound(self):
        self.lineage.enroll(self.plan)
        self.rows[0]["X"] = "unknown"
        report = self.lineage.assess(1, self.rows)
        bounds = [r for r in report["bounds"] if r["rate"] == "p_x" and r["class"] == "recall"]
        self.assertTrue(all(not row["passes"] for row in bounds))
        self.assertEqual(report["status"], "fail")

    def test_10_6_single_wrong_target_blocks_joint_attempt(self):
        self.lineage.enroll(self.plan)
        self.rows[12]["structural_checks"].pop("no_wrong_target")
        report = self.lineage.assess(1, self.rows)
        self.assertEqual(report["status"], "fail")
        self.assertEqual(report["structural_failures"][0]["check"], "no_wrong_target")


class EvidenceCases(unittest.TestCase):
    def test_7_gap_when_mutant_survives_failpoint_misses_or_case_does_not_run(self):
        kwargs = {"subject": "fixture", "property": "oracle detects change", "oracle": "fixture",
                  "result": "pass", "limitations": ["not gate evidence"], "build_hashes": {"app": digest("fixture")},
                  "profile_revision": "fixture", "configuration_revision": "fixture",
                  "fixture_seeds": [2], "mutants": {"m1": "killed"}, "executed": True, "failpoint_fired": None}
        self.assertEqual(evidence(**kwargs)["result"], "pass")
        for key, value in (("mutants", {"m1": "survived"}), ("executed", False), ("failpoint_fired", False)):
            with self.subTest(key=key):
                self.assertEqual(evidence(**{**kwargs, key: value})["result"], "gap")
