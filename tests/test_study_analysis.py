"""Fixed statistical controls (Evidence §§6.2, 6.6 and D2 §§7.2, 10.6)."""
from decimal import Decimal, localcontext
from math import comb
from statistics import NormalDist
from unittest import TestCase
from unittest.mock import patch

import numpy as np

from tools.study.analysis import bca, calibration, clopper_pearson, comparative, error_sample_size
from tools.study.plant import CATEGORIES


BUDGET = {"reference_tokens": 300}
SEEDS = [501, 502, 503]


def perform(rows):
    return comparative(rows, answer_seeds=SEEDS, bootstrap_seed=128,
                       expected_episodes=128, context_budget=BUDGET)


def fixed_scores(effect):
    rows = []
    for category in CATEGORIES:
        for index in range(16):
            variants = {"UPMS": 3 if index % 4 else 2, "B0": 0, "B1": index % 2, "B2": 0}
            if effect == "negative":
                variants["UPMS"], variants["B1"] = variants["B1"], variants["UPMS"]
            elif effect == "null":
                variants["B1"] = variants["UPMS"]
            systems = {
                name: [{"seed": seed, "outcomes": {category: [
                    "correct_grounded" if i < score else "wrong"]}} for i, seed in enumerate(SEEDS)]
                for name, score in variants.items()
            }
            rows.append({"episode": str(len(rows)), "split": "held_out", "invariants_pass": True,
                         "context_budget": BUDGET, "questions": {category: 1}, "systems": systems})
    return rows


class ComparativeCases(TestCase):
    def test_6_6_positive_negative_and_null(self):
        positive = perform(fixed_scores("positive"))
        self.assertEqual(positive["status"], "pass")
        self.assertGreater(positive["primary"]["interval"][0], 0)
        negative = perform(fixed_scores("negative"))
        self.assertEqual(negative["status"], "fail")
        self.assertLess(negative["primary"]["interval"][1], 0)
        null = perform(fixed_scores("null"))
        self.assertEqual(null["status"], "inconclusive")
        self.assertEqual(null["primary"]["mean"], 0)

    def test_6_6_degenerate_differences(self):
        for value in (0, 0.5, -0.3):
            result = bca([value] * 10, seed=128)
            self.assertIsNone(result["interval"])
            self.assertEqual(result["reason"], "zero_jackknife_variation")
        self.assertEqual(bca([], seed=128)["reason"], "too_few_units")

    def test_6_6_empty_category_blocks_pass(self):
        episodes = fixed_scores("positive")[:-16]
        result = comparative(episodes, answer_seeds=SEEDS, bootstrap_seed=128,
                             expected_episodes=len(episodes), context_budget=BUDGET)
        self.assertEqual(result["status"], "inconclusive")
        self.assertFalse(result["categories"][list(CATEGORIES)[-1]]["shown"])

    def test_6_6_missing_repetition_blocks_pass(self):
        episodes = fixed_scores("positive")
        episodes[3]["systems"]["UPMS"].pop()
        result = perform(episodes)
        self.assertEqual(result["status"], "inconclusive")
        self.assertEqual(result["primary"]["n"], 127)
        self.assertEqual(result["items"][3]["exclusions"][0]["reason"], "missing_repetition")

    def test_6_6_mandatory_invariant_blocks_pass(self):
        episodes = fixed_scores("positive")
        episodes[3]["invariants_pass"] = False
        self.assertEqual(perform(episodes)["status"], "fail")

    def test_6_6_baseline_only_best_not_primary_baseline(self):
        episodes = fixed_scores("positive")
        for row in episodes[:16]:
            category = next(iter(row["questions"]))
            # B0 is better than UPMS in the first category by > 5 points.
            for outcome in row["systems"]["B0"]:
                outcome["outcomes"][category] = ["correct_abstention"]
        result = perform(episodes)
        self.assertGreater(result["primary"]["interval"][0], 0)
        first = result["categories"][next(iter(CATEGORIES))]
        self.assertEqual(first["best"], ["B0"])
        self.assertGreater(first["upper_end"], 0.05)
        self.assertEqual(result["status"], "inconclusive")

    def test_6_6_gate_interval_touching_zero(self):
        interval = bca([0.1, 0.2, 0.3], seed=11)
        with patch("tools.study.analysis.bca", side_effect=lambda ds, seed: {
            **interval, "n": len(ds), "interval": [0.0, 0.2] if sum(ds) > 0 else [-0.2, -0.1],
        }):
            self.assertEqual(perform(fixed_scores("positive"))["status"], "inconclusive")

    def test_6_6_pairing_uses_episode_and_all_parts(self):
        rows = fixed_scores("positive")
        episode = rows[0]
        category = next(iter(episode["questions"]))
        episode["questions"][category] = 2
        for runs in episode["systems"].values():
            for run in runs:
                run["outcomes"][category].append("correct_ungrounded")
        result = perform(rows)
        self.assertEqual(result["items"][0]["means"]["UPMS"], 0)
        self.assertEqual(len(result["items"]), len(rows))

    def test_6_6_bca_acceleration_and_resampling_recipe(self):
        scaled = [-1, 0, 0, 1, 3, 4]
        sample = [value / 4 for value in scaled]
        result = bca(sample, seed=3184)
        self.assertEqual(result["resamples_executed"], 10000)
        self.assertEqual(result, bca(sample, seed=3184))
        boot = [sum(scaled[i] for i in indices) for indices in
                np.random.default_rng(3184).integers(6, size=(10000, 6))]
        bias = NormalDist().inv_cdf(sum(value < sum(scaled) for value in boot) / len(boot))
        jackknife = [(sum(scaled) - held) / 5 for held in scaled]
        influence = [sum(jackknife) / 6 - left_out for left_out in jackknife]
        accel = sum(value**3 for value in influence) / (6 * sum(value**2 for value in influence) ** 1.5)
        for index, nominal in enumerate((0.025, 0.975)):
            z = NormalDist().inv_cdf(nominal)
            level = NormalDist().cdf(bias + (bias + z) / (1 - accel * (bias + z)))
            self.assertAlmostEqual(result["adjusted_quantiles"][index], level, places=12)
            # Independently interpolate the order statistics of the exact integer sums.
            location = level * (len(boot) - 1)
            ranked = sorted(boot)
            low = int(location)
            expected = (ranked[low] + (location - low) * (ranked[low + 1] - ranked[low])) / 24
            self.assertAlmostEqual(result["interval"][index], expected)


class ExactBoundsCases(TestCase):
    def test_10_6_d2_size_table_all_entries(self):
        limits = (0.01, 0.02, 0.03, 0.05, 0.10, 0.15)
        expected = [[299, 473, 555, 636, 715], [149, 236, 277, 317, 356],
                    [99, 157, 184, 210, 237], [59, 93, 110, 125, 141],
                    [29, 46, 54, 62, 69], [19, 30, 35, 40, 45]]
        levels = [(0.05, 0), (0.05, 1), (0.025, 1), (0.0125, 1), (0.00625, 1)]
        self.assertEqual([[error_sample_size(limit, alpha, x) for alpha, x in levels]
                          for limit in limits], expected)

    def test_10_6_exact_tail_independent_decimal_summation(self):
        def direct(k, n, p):
            q = 1 - p
            return sum(Decimal(comb(n, i)) * p**i * q**(n - i) for i in range(k + 1))

        with localcontext() as context:
            context.prec = 50
            for x, n, alpha in ((0, 9, 0.05), (4, 25, 0.025), (30, 98, 0.014), (7, 790, 0.00625),
                                (99, 100, 0.05)):
                upper = clopper_pearson(x, n, alpha, "upper")
                lower = clopper_pearson(x or 1, n, alpha, "lower")
                self.assertGreater(upper, 0)
                self.assertLess(upper, 1)
                self.assertGreater(lower, 0)
                self.assertLess(lower, 1)
                self.assertAlmostEqual(float(direct(x, n, Decimal(upper))), alpha, places=12)
                self.assertAlmostEqual(float(1 - direct((x or 1) - 1, n, Decimal(lower))), alpha, places=12)
        self.assertIsNone(clopper_pearson(0, 0, 0.05, "upper"))
        self.assertEqual(clopper_pearson(10, 10, 0.05, "upper"), 1)
        self.assertEqual(clopper_pearson(0, 10, 0.05, "lower"), 0)


class CalibrationCases(TestCase):
    def test_7_2_pair_minimums_and_measured_to_predicted_ratios(self):
        rows = [{"split": "development", "family": f, "cpu_seconds": i + 1,
                 "elapsed_seconds": 1 + 2 * (i + 1),
                 "predicted_tokens": 10, "actual_tokens": i % 3 + 10}
                for f, size in (("a", 19), ("b", 20), ("c", 99), ("d", 100))
                for i in range(size)]
        result = calibration(rows, expected_families=["a", "b", "c", "d", "e"])["families"]
        self.assertEqual(result["a"]["fit"], "unknown")
        self.assertAlmostEqual(result["b"]["fit"]["slope"], 2)
        self.assertAlmostEqual(result["b"]["fit"]["intercept"], 1)
        self.assertEqual(result["c"]["time_ratio_interval"], "unknown")
        self.assertEqual(result["d"]["time_ratio_interval"], [1.0, 1.0])
        self.assertEqual(result["d"]["token_ratio_interval"], [1.0, 1.2])
        self.assertEqual(len(result["d"]["items"]), 100)
        self.assertEqual(result["e"]["pairs"], 0)

    def test_7_2_fit_refuses_held_out_pairs(self):
        with self.assertRaises(ValueError):
            calibration([{"split": "held_out", "family": "f"}], expected_families=["f"])
