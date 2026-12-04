"""Fixed statistical controls (Evidence §§6.2, 6.6 and D2 §§7.2, 10.6)."""
from copy import deepcopy
from decimal import Decimal, localcontext
from math import comb
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from statistics import NormalDist
from unittest import TestCase

import numpy as np

from tools.study.analysis import _compare_development, bca, calibration, clopper_pearson, comparative, error_sample_size
from tools.study import plant
from tools.study.plant import CATEGORIES
from tools.study.qualification import register_comparison, submit_comparison
from tools.study.records import digest, read, write
from tests.test_study_qualification import plan_pack


BUDGET = {"reference_tokens": 300}
SEEDS = [501, 502, 503]


def frozen(rows, *, bootstrap=128):
    record = deepcopy(plan_pack("comparative")[0]["freeze"])
    record.update(analysis_use="development", answer_seeds=SEEDS, bootstrap_seed=bootstrap, context_budget=BUDGET)
    for row in rows:
        row.setdefault("question_ids", {cat: f"{row['episode']}/{cat}" for cat in row["questions"]})
    record["comparative_roster"] = [
        {**{k: deepcopy(row[k]) for k in ("episode", "split", "questions", "question_ids")},
         "b2_applicable": isinstance(row["systems"].get("B2"), list)}
        for row in rows
    ]
    return {"freeze_record": record, "freeze_digest": digest(record)}


def perform(rows):
    return _compare_development(rows, frozen(rows)["freeze_record"])


def set_scores(row, system, category, score):
    for i, repetition in enumerate(row["systems"][system]):
        repetition["outcomes"][category] = ["correct_grounded" if i < score else "wrong"]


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
            rows.append({"episode": str(len(rows)), "split": "development", "invariants_pass": True,
                         "context_budget": BUDGET, "questions": {category: 1}, "systems": systems})
    return rows


def registered_null_rows(settings):
    rows = []
    for entry in settings["comparative_roster"]:
        row = {field: entry[field] for field in ("episode", "split", "questions", "question_ids")}
        row.update(invariants_pass=True, context_budget=settings["context_budget"], systems={
            name: [{"seed": seed, "outcomes": {category: ["wrong"] * count
                                              for category, count in entry["questions"].items()}}
                   for seed in settings["answer_seeds"]] for name in ("UPMS", "B0", "B1")
        })
        row["systems"]["B2"] = {"not_applicable_reason": "fixed fixture fit"}
        rows.append(row)
    return rows


class ComparativeCases(TestCase):
    def test_6_6_generate_register_submit_compare_cli(self):
        with TemporaryDirectory() as folder:
            base = Path(folder)

            def cli(action, packet, *args):
                input_path = base / f"{action}.json"
                output = base / action
                write(input_path, packet)
                arguments = args or (output,)
                process = subprocess.run([sys.executable, "-m", "tools.study", action,
                                          str(input_path), *map(str, arguments)],
                                         capture_output=True, check=False, timeout=30)
                self.assertEqual(process.returncode, 0, action)
                return read(output / "result.json")

            seed = (1 << 128) + 351
            cli("generate", {"purpose": "comparative", "seed": seed},
                base / "corpus", base / "oracle", "--questions", base / "questions",
                "--input-manifest", base / "generate")
            generator = base / "oracle" / "oracle.json"
            generated = read(base / "corpus" / "episodes.json")
            self.assertEqual(len(generated), 100)
            self.assertTrue(all(row["split"] == "development" for row in generated))
            settings = {**plan_pack("registration")[0]["freeze"], "analysis_use": "development",
                        "generator_versions": {"f-plant": plant.GENERATOR},
                        "generator_seeds": {"development": seed}}
            root = base / "comparison"
            registered = cli("register-comparison", {"root": str(root), "settings": settings,
                             "generator_record": str(generator),
                             "b2_applicable": {row["episode"]: False for row in generated}})
            self.assertFalse((root / "results.json").exists())
            rows = registered_null_rows(read(root / "registration.json")["settings"])
            bound = registered["registration_digest"]
            cli("submit-comparison", {"root": str(root), "registration_digest": bound, "episodes": rows})
            result = cli("compare", {"root": str(root)})
            self.assertEqual(result["registration_digest"], bound)
            self.assertEqual(result["generator_digest"], registered["generator_digest"])
            self.assertEqual(len(result["items"]), 100)
            self.assertEqual(result["status"], "inconclusive")
            self.assertEqual(result["result_kind"], "development")
            self.assertFalse(result["qualification_allowed"])

    def test_6_6_comparison_registration_and_result_slot(self):
        with TemporaryDirectory() as folder:
            base = Path(folder)
            seed = (1 << 128) + 351
            cohort = plant.episodes(seed, development=100, held_out=0, category_minimum=0)
            plant.write_stores(base / "corpus", base / "oracle", cohort, questions_dir=base / "questions",
                               seed=seed, configuration={"purpose": "comparative", "development": 100})
            generator = base / "oracle" / "oracle.json"
            settings = {**plan_pack("registration")[0]["freeze"], "analysis_use": "development",
                        "generator_versions": {"f-plant": plant.GENERATOR},
                        "generator_seeds": {"development": seed}}
            fits = {public["episode"]: False for public, _ in cohort}
            root = base / "comparison"
            with self.assertRaises(ValueError):
                register_comparison(root, settings={**settings, "analysis_use": "qualification"},
                                    generator_record=generator, b2_applicable=fits)
            registered = register_comparison(root, settings=settings, generator_record=generator,
                                             b2_applicable=fits)
            self.assertFalse((root / "results.json").exists())
            with self.assertRaises(FileExistsError):
                register_comparison(root, settings=settings, generator_record=generator, b2_applicable=fits)
            with self.assertRaises(ValueError):
                submit_comparison(root, registration_digest="swapped", episodes=[])
            opened = read(root / "registration.json")
            # A result row uses preregistered identities, not fields curated from its outcomes.
            rows = registered_null_rows(opened["settings"])
            submit_comparison(root, registration_digest=registered["registration_digest"], episodes=rows)
            report = comparative(root)
            self.assertEqual(report["result_kind"], "development")
            self.assertFalse(report["qualification_allowed"])
            self.assertEqual(report["status"], "inconclusive")
            with self.assertRaises(FileExistsError):
                submit_comparison(root, registration_digest=registered["registration_digest"], episodes=rows[:-1])
            with self.assertRaises(TypeError):
                comparative(rows, freeze_record=opened["settings"], freeze_digest=digest(opened["settings"]))
            with self.assertRaises(ValueError):
                register_comparison(base / "chosen", settings={**settings, "comparative_roster": []},
                                    generator_record=generator, b2_applicable=fits)
            for mode in ("short", "overfull", "duplicate_question"):
                source = read(generator)
                if mode == "short":
                    source["development_roster_source"] = source["development_roster_source"][:60]
                elif mode == "overfull":
                    source["episodes"] += source["episodes"][:30]
                else:
                    one, two = source["development_roster_source"][:2]
                    name = next(iter(two["question_ids"]))
                    two["question_ids"][name] = next(iter(one["question_ids"].values()))
                altered = base / f"{mode}.json"
                write(altered, source)
                with self.subTest(mode=mode), self.assertRaises(ValueError):
                    register_comparison(base / f"run-{mode}", settings=settings, generator_record=altered,
                                        b2_applicable=fits)

    def test_6_6_positive_negative_and_null(self):
        positive = perform(fixed_scores("positive"))
        self.assertEqual(positive["status"], "development_pass")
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
        result = perform(episodes)
        self.assertEqual(result["status"], "inconclusive")
        self.assertFalse(result["categories"][list(CATEGORIES)[-1]]["shown"])

    def test_6_6_missing_repetition_blocks_pass(self):
        episodes = fixed_scores("positive")
        episodes[3]["systems"]["UPMS"].pop()
        result = perform(episodes)
        self.assertFalse(result["complete"])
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
        # Concentrate the three-repetition gains into two paired units, with two
        # further category effects canceling inside a third unit. Every category
        # has a nonconstant difference and satisfies its descriptive bound.
        def row(episode, deltas):
            systems = {}
            for name in ("UPMS", "B0", "B1", "B2"):
                systems[name] = [
                    {"seed": seed, "outcomes": {
                        category: ["correct_grounded" if index < 1 + (delta if name == "UPMS" else 0) else "wrong"]
                        for category, delta in deltas.items()}}
                    for index, seed in enumerate(SEEDS)
                ]
            return {"episode": episode, "split": "development", "context_budget": BUDGET,
                    "questions": dict.fromkeys(deltas, 1), "systems": systems, "invariants_pass": True}

        categories = list(CATEGORIES)
        rows = [row(f"{category}-{i}", {category: 0}) for category in categories for i in range(48)]
        rows += [row("gain-one", dict.fromkeys(categories[:3], 1)),
                 row("gain-two", dict.fromkeys(categories[3:6], 1)),
                 row("cancel", {categories[6]: 1, categories[7]: -1})]
        report = perform(rows)
        self.assertTrue(all(category["shown"] for category in report["categories"].values()))
        self.assertGreater(report["primary"]["mean"], 0)
        self.assertEqual(report["primary"]["exact_interval"][0], [0, 1])
        self.assertEqual(report["status"], "inconclusive")

    def test_6_6_full_baseline_ties_use_totals_and_all_bounds(self):
        rows = fixed_scores("positive")
        category = next(iter(CATEGORIES))
        extra = deepcopy(rows[:16])
        for i, row in enumerate(extra):
            row["episode"] = "extra-" + str(i)
        rows = extra + rows
        for row in rows[:32]:
            for name in ("UPMS", "B0", "B2"):
                set_scores(row, name, category, 2)
        for i, value in ((0, 0), (1, 3)):
            for name in ("UPMS", "B0"):
                set_scores(rows[i], name, category, value)
            set_scores(rows[i], "B2", category, 3 - value)
        set_scores(rows[2], "B0", category, 3)
        set_scores(rows[3], "B0", category, 1)
        report = perform(rows)
        first = report["categories"][category]
        self.assertEqual(first["best"], ["B0", "B2"])
        self.assertLessEqual(first["baselines"]["B0"]["interval"][1], 0.05)
        self.assertGreater(first["baselines"]["B2"]["interval"][1], 0.05)
        self.assertEqual(report["status"], "inconclusive")

    def test_6_6_five_point_regression_limit(self):
        rows = fixed_scores("positive")
        category = next(iter(CATEGORIES))
        for row in rows[:16]:
            for name in ("UPMS", "B0"):
                set_scores(row, name, category, 2)
            row["systems"]["B2"] = {"not_applicable_reason": "fixture"}
        set_scores(rows[0], "B0", category, 3)
        set_scores(rows[1], "B0", category, 1)
        category_report = perform(rows)["categories"][category]
        self.assertGreater(category_report["upper_end"], 0.05)
        self.assertLessEqual(category_report["upper_end"], 0.10)
        self.assertFalse(category_report["shown"])

    def test_6_6_partial_b2_cannot_hide_full_b1_regression(self):
        rows = fixed_scores("positive")
        category = next(iter(CATEGORIES))
        for index, row in enumerate(rows[:16]):
            if index < 6:
                set_scores(row, "UPMS", category, 3)
                set_scores(row, "B2", category, 2 if index == 0 else 3)
                set_scores(row, "B1", category, 2)
            else:
                set_scores(row, "UPMS", category, 0)
                set_scores(row, "B1", category, 2)
                row["systems"]["B2"] = {"not_applicable_reason": "history does not fit"}
        report = perform(rows)
        first = report["categories"][category]
        self.assertEqual(first["best"], ["B1"])
        self.assertEqual(first["baselines"]["B2"]["n"], 6)
        self.assertGreater(first["baselines"]["B1"]["interval"][1], 0.05)
        self.assertEqual(report["status"], "inconclusive")

    def test_6_6_fully_applicable_b2_can_block(self):
        rows = fixed_scores("positive")
        category = next(iter(CATEGORIES))
        for row in rows[:16]:
            set_scores(row, "B2", category, 3)
        report = perform(rows)
        self.assertEqual(report["categories"][category]["best"], ["B2"])
        self.assertEqual(report["status"], "inconclusive")

    def test_6_6_category_minimum_applies_to_degenerate_interval(self):
        rows = fixed_scores("positive")
        rows = rows[:9] + rows[16:]
        report = perform(rows)
        self.assertFalse(report["categories"][next(iter(CATEGORIES))]["shown"])
        self.assertEqual(report["status"], "inconclusive")

    def test_6_6_constant_superiority_and_null_inconclusive(self):
        rows = fixed_scores("positive")
        for row in rows:
            category = next(iter(row["questions"]))
            for name in ("UPMS", "B0", "B1", "B2"):
                set_scores(row, name, category, 3 if name == "UPMS" else 0)
        self.assertEqual(perform(rows)["status"], "inconclusive")
        for row in rows:
            set_scores(row, "B1", next(iter(row["questions"])), 3)
        self.assertEqual(perform(rows)["status"], "inconclusive")

    def test_6_6_missing_frozen_episode_prevents_pass(self):
        rows = fixed_scores("positive")
        preregistration = frozen(rows)
        report = _compare_development(rows[:-1], preregistration["freeze_record"])
        self.assertFalse(report["complete"])
        self.assertEqual(len(report["missing_episodes"]), 1)
        self.assertEqual(report["status"], "inconclusive")

    def test_6_6_freeze_rejects_outcome_selected_inventory_and_seed(self):
        rows = fixed_scores("positive")
        preregistration = frozen(rows)
        missing = deepcopy(rows)
        category = next(iter(missing[0]["questions"]))
        missing[0]["questions"].pop(category)
        missing[0]["question_ids"].pop(category)
        with self.assertRaises(ValueError):
            _compare_development(missing, preregistration["freeze_record"])
        changed = deepcopy(rows)
        changed[0]["systems"]["B2"] = {"not_applicable_reason": "changed after results"}
        with self.assertRaises(ValueError):
            _compare_development(changed, preregistration["freeze_record"])
        missing = deepcopy(rows)
        missing[0]["question_ids"][category] = "substituted"
        with self.assertRaises(ValueError):
            _compare_development(missing, preregistration["freeze_record"])
        preregistration["freeze_record"]["analysis_use"] = "qualification"
        with self.assertRaises(ValueError):
            _compare_development(rows, preregistration["freeze_record"])

    def test_6_6_held_out_rows_rejected(self):
        rows = fixed_scores("positive")
        preregistration = frozen(rows)
        rows[0]["split"] = "held_out"
        with self.assertRaises(ValueError):
            _compare_development(rows, preregistration["freeze_record"])

    def test_6_6_abstained_is_not_correct_abstention(self):
        rows = fixed_scores("positive")
        for repetition in rows[0]["systems"]["UPMS"]:
            repetition["outcomes"][next(iter(rows[0]["questions"]))] = ["abstained"]
        self.assertEqual(perform(rows)["items"][0]["means"]["UPMS"], 0)

    def test_6_6_equal_weight_across_questions_in_an_episode(self):
        rows = fixed_scores("positive")
        other = tuple(CATEGORIES)[1]
        rows[0]["questions"][other] = 2
        for name, repetitions in rows[0]["systems"].items():
            for repetition in repetitions:
                repetition["outcomes"][other] = ["correct_grounded", "wrong"] if name == "UPMS" else ["wrong"] * 2
        self.assertAlmostEqual(perform(rows)["items"][0]["means"]["UPMS"], 1 / 3)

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
        bias = NormalDist().inv_cdf(sum((value < sum(scaled)) + 0.5 * (value == sum(scaled))
                                        for value in boot) / len(boot))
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
