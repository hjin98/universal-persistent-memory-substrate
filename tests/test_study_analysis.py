"""Fixed statistical controls (Evidence §§6.2, 6.6 and D2 §§7.2, 10.6)."""
from copy import deepcopy
from decimal import Decimal, localcontext
from fractions import Fraction
import hashlib
from math import comb, log
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch


from tools.study.analysis import (_compare_development, bench_comparative, calibration, clopper_pearson,
                                  comparative, error_sample_size, paired_condition, planning, validate_condition)
from tools.study import diagnostics, plant
from tools.study.plant import CATEGORIES
from tools.study.qualification import (IneligibleGenerator, _freeze_prerequisites, _paired_history,
                                      _verify_held_out_roster, comparison_draw_plan, freeze,
                                      initialize_paired_lineage, prepare_comparison, register_bench,
                                      register_comparison, submit_bench, submit_comparison)
from tools.study.records import digest, read, write
from tests.test_study_qualification import plan_pack
from upms.refsize import ReferenceTokens


BUDGET = {"reference_tokens": 300}
SEEDS = [501, 502, 503]
PER_CATEGORY = 40


def token_path():
    return str(Path(os.environ["UPMS_TOKENIZER_DIR"]) / "tokenizer" / "o200k_base.tiktoken")


def generator_input(seed, budget):
    return {"purpose": "comparative", "seed": seed, "context_budget": budget, "tokenizer_path": token_path()}


def generator_settings(seed, tokenizer):
    return {**plan_pack("registration")[0]["freeze"], "analysis_use": "development",
            "generator_versions": {"f-plant": plant.GENERATOR}, "generator_seeds": {"development": seed},
            "reference_tokenizer": tokenizer}


def frozen(rows):
    record = deepcopy(plan_pack("comparative")[0]["freeze"])
    record.update(analysis_use="development", answer_seeds=SEEDS, context_budget=BUDGET)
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
        for index in range(PER_CATEGORY):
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
            cli("generate", generator_input(seed, 300),
                base / "corpus", base / "oracle", "--questions", base / "questions",
                "--input-manifest", base / "generate")
            generator = base / "oracle" / "oracle.json"
            generated = read(base / "corpus" / "episodes.json")
            self.assertEqual(len(generated), 100)
            self.assertTrue(all(row["split"] == "development" for row in generated))
            settings = generator_settings(seed, ReferenceTokens(token_path()).identity)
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
            cohort = plant.episodes(seed, development=100, held_out=0, context_budget=300,
                                    tokenizer_path=token_path())
            plant.write_stores(base / "corpus", base / "oracle", cohort, questions_dir=base / "questions",
                               seed=seed, configuration={**generator_input(seed, 300), "development": 100})
            generator = base / "oracle" / "oracle.json"
            settings = generator_settings(seed, ReferenceTokens(token_path()).identity)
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
                    source["roster_source"] = source["roster_source"][:60]
                elif mode == "overfull":
                    source["episodes"] += source["episodes"][:30]
                else:
                    one, two = source["roster_source"][:2]
                    name = next(iter(two["question_ids"]))
                    two["question_ids"][name] = next(iter(one["question_ids"].values()))
                altered = base / f"{mode}.json"
                write(altered, source)
                with self.subTest(mode=mode), self.assertRaises(ValueError):
                    register_comparison(base / f"run-{mode}", settings=settings, generator_record=altered,
                                        b2_applicable=fits)

    def test_6_5_prerequisite_files_bind_digest_and_pass_identity(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            tokenizer = ReferenceTokens(token_path()).identity
            seed = (1 << 128) + 77
            settings = generator_settings(seed, tokenizer)
            pairs = plant.episodes(seed, development=2, held_out=0, context_budget=300, tokenizer_path=token_path())
            shortcut = diagnostics.shortcut_check(pairs, context_budget=300, tokenizer_path=token_path(),
                                                  attempt_level="1/40")
            support = [{"difference": d, "probability": "1/2"} for d in (-1, 1)]
            validation = validate_condition(margin=0, alpha="1/40", n=1, seed=23, samples=20000,
                                            populations=dict.fromkeys(("spread", "rare_full_loss", "mixed"), support),
                                            generator=plant.GENERATOR)

            def save(name, payload):
                path = root / name
                write(path, payload)
                return {"path": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}

            records = {"analysis_validation": validation, "shortcut_check": shortcut,
                       **{name: {"development_fixture": name} for name in (
                           "planning_shown_to_owner", "generator_human_audit", "invariant_suite", "independence")}}
            entries = {name: save(name, payload) for name, payload in records.items()}
            _freeze_prerequisites({**settings, "freeze_prerequisites": entries})
            for name in records:
                with self.subTest(name=name), self.assertRaises(ValueError):
                    _freeze_prerequisites({**settings, "freeze_prerequisites": {
                        **entries, name: {**entries[name], "sha256": "0" * 64}}})
            with self.assertRaises(ValueError):
                _freeze_prerequisites({**settings, "freeze_prerequisites": dict.fromkeys(entries, "0" * 64)})
            for name in ("analysis_validation", "shortcut_check"):
                for key, value in (("passes", False), ("method", "other"), ("generator", "other"), ("alpha", [1, 80])):
                    entry = save(f"{name}-{key}", {**records[name], key: value})
                    with self.subTest(name=name, key=key), self.assertRaises(ValueError):
                        _freeze_prerequisites({**settings, "freeze_prerequisites": {**entries, name: entry}})

            # A failed but correctly hashed check must also be refused by freeze preparation.
            attempt_settings = {**settings, "analysis_use": "qualification", "d4_revision": "0.77",
                                "evidence_revision": "1.79", "profile_revision": "0.60",
                                "reference_tokenizer_path": token_path(), "generator_seeds": {"held_out": seed},
                                "freeze_prerequisites": {**entries, "shortcut_check":
                                                         save("failed-shortcut", {**shortcut, "passes": False})}}
            lineage = root / "lineage"
            initialize_paired_lineage(lineage, study_lineage=settings["study_lineage"], kind="comparative",
                                      attempt_schedule=settings["attempt_schedule"],
                                      development={"episodes": [], "origins": []})
            with patch("tools.study.qualification.require_eligible_generators"):
                with self.assertRaises(ValueError):
                    prepare_comparison(lineage / "00000001", settings=attempt_settings)
            self.assertFalse((lineage / "00000001").exists())

    def test_6_5_reproduce_held_out_roster_from_pinned_draw(self):
        seed = (1 << 128) + 77
        tokenizer = ReferenceTokens(token_path()).identity
        settings = {**generator_settings(seed, tokenizer), "reference_tokenizer_path": token_path(),
                    "generator_seeds": {"held_out": seed}}
        pairs = plant.episodes(seed, development=0, held_out=200, context_budget=300,
                               tokenizer_path=token_path(), purpose="comparative")
        roster = [plant.roster_entry(public, oracle, void=False) for public, oracle in pairs]
        _verify_held_out_roster(settings, roster)
        invented = deepcopy(roster)
        invented[0]["question_ids"][next(iter(invented[0]["questions"]))] = "invented"
        with self.assertRaises(ValueError):
            _verify_held_out_roster(settings, invented)
        with self.assertRaises(ValueError):
            _verify_held_out_roster(settings, list(reversed(roster)))

    def test_6_5_recompute_existing_assessment_and_reject_forgery(self):
        with TemporaryDirectory() as folder:
            from tools.study.analysis import _assess

            root = Path(folder)
            # Exercise retained-file integrity on the explicit development-only scorer.
            expected = {**perform(fixed_scores("null")), "registration_digest": digest("development fixture")}
            path = root / "assessment.json"
            write(path, expected)
            calculate = lambda: {**perform(fixed_scores("null")),
                                 "registration_digest": expected["registration_digest"]}
            clean = _assess(root, expected["registration_digest"], False, calculate)
            self.assertEqual(clean["status"], "inconclusive")
            self.assertFalse(clean["qualification_allowed"])
            path.unlink()
            write(path, {**expected, "status": "pass", "qualification_allowed": True})
            with self.assertRaises(ValueError):
                _assess(root, expected["registration_digest"], False, calculate)

    def test_6_5_current_generator_refused_for_qualification(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            seed = (1 << 128) + 77
            settings = {**generator_settings(seed, ReferenceTokens(token_path()).identity),
                        "analysis_use": "qualification", "d4_revision": "0.77", "evidence_revision": "1.79",
                        "profile_revision": "0.60", "generator_seeds": {"held_out": seed}}
            with self.assertRaises(IneligibleGenerator):
                prepare_comparison(root / "attempt", settings=settings)
            with self.assertRaises(IneligibleGenerator):
                register_comparison(root / "attempt", settings=settings,
                                    generator_record=root / "missing", b2_applicable={})
            with self.assertRaises(IneligibleGenerator):
                freeze(settings)
            with self.assertRaises(IneligibleGenerator):
                register_bench(root / "bench", settings={"analysis_use": "qualification",
                                                        "challenger": {"data": {"version": plant.GENERATOR}}})
            write(root / "draw-plan.json", settings)
            with self.assertRaises(IneligibleGenerator):
                comparison_draw_plan(root)
            write(root / "registration.json", {"kind": "comparative",
                                               "settings": {**settings, "comparative_roster": [{}] * 200}})
            with self.assertRaises(IneligibleGenerator):
                submit_comparison(root, registration_digest="unused", episodes=[])
            with self.assertRaises(IneligibleGenerator):
                comparative(root)

    def test_6_5_paired_lineage_rejects_previously_exposed_unit(self):
        with TemporaryDirectory() as folder:
            root = Path(folder) / "lineage"
            record = plan_pack("fixture")[0]["freeze"]
            initialize_paired_lineage(root, study_lineage=record["study_lineage"], kind="comparative",
                                      attempt_schedule=record["attempt_schedule"],
                                      development={"episodes": ["dev"], "origins": [["seed", "dev"]]})
            with self.assertRaises(ValueError):
                _paired_history(root / "00000001", record, "comparative",
                                {"episodes": ["dev"], "origins": []})

    def test_6_5_held_out_cli_rejects_seed_changes_before_generation(self):
        from tools.study.__main__ import _generate

        seed = (1 << 128) + 77
        packet = {**generator_input(seed + 1, 300), "held_out": 200, "paired_attempt": "fixture"}
        plan = {"generator_seeds": {"held_out": seed}, "context_budget": BUDGET,
                "reference_tokenizer_path": token_path()}
        # Exercise the pre-draw guard independently of the f-plant/4 block.
        with (patch("tools.study.qualification.require_eligible_generators"),
              patch("tools.study.qualification.comparison_draw_plan", return_value=plan),
              patch("tools.study.plant.episodes") as draw, patch("tools.study.plant.write_stores")):
            with self.assertRaises(ValueError):
                _generate(packet, None, None, None)
            draw.assert_not_called()

    def test_6_6_positive_negative_and_null(self):
        positive = perform(fixed_scores("positive"))
        self.assertEqual(positive["status"], "development_pass")
        self.assertEqual(positive["primary"]["outcome"], "shown")
        negative = perform(fixed_scores("negative"))
        self.assertEqual(negative["status"], "fail")
        self.assertEqual(negative["primary"]["outcome"], "refuted")
        null = perform(fixed_scores("null"))
        self.assertEqual(null["status"], "inconclusive")
        self.assertEqual(null["primary"]["mean"], 0)

    def test_10_8_attempt_levels_and_both_reject(self):
        def condition(differences, alpha):
            return paired_condition([(i, max(0, d), max(0, -d)) for i, d in enumerate(differences)],
                                    margin=0, alpha=alpha)
        first = condition([Fraction(-3, 100)] * 200, "1/40")
        self.assertEqual(first["outcome"], "shown")
        self.assertAlmostEqual(first["below"]["max_log_k"], 4.157656149044, places=10)
        self.assertEqual(condition([Fraction(-3, 100)] * 200, "1/80")["outcome"], "inconclusive")
        sample = [-1] * 8 + [1] * 192
        both = condition(sample, "1/40")
        self.assertTrue(both["below"]["rejected"] and both["above"]["rejected"])
        self.assertEqual(both["outcome"], "inconclusive")
        self.assertEqual(condition(sample, "1/80")["outcome"], "refuted")
        self.assertEqual(condition(list(reversed(sample)), "1/40")["outcome"], "refuted")
        self.assertLess(both["below"]["trajectory"][-1]["log_k"], both["below"]["threshold"])
        self.assertEqual(condition([], "1/40")["outcome"], "inconclusive")

    def test_10_8_precision_guard(self):
        # For eight full favorable losses the running maximum is rational
        # before the prescribed double-precision accumulation.
        sample = [(i, 0, 1) for i in range(8)]
        result = paired_condition(sample, margin=0, alpha="1/40")
        reference = result["below"]["max_log_k"]
        near_level = str(Decimal(str(reference - 5e-10)).exp() ** -1)
        threshold = paired_condition(sample, margin=0, alpha=near_level)["below"]
        self.assertGreater(threshold["max_log_k"], threshold["threshold"])
        self.assertFalse(threshold["rejected"])

    def test_6_6_empty_category_blocks_pass(self):
        episodes = fixed_scores("positive")[:-PER_CATEGORY]
        result = perform(episodes)
        self.assertEqual(result["status"], "inconclusive")
        self.assertFalse(result["categories"][list(CATEGORIES)[-1]]["shown"])

    def test_6_6_missing_repetition_blocks_pass(self):
        episodes = fixed_scores("positive")
        episodes[3]["systems"]["UPMS"].pop()
        result = perform(episodes)
        self.assertFalse(result["complete"])
        self.assertEqual(result["status"], "inconclusive")
        self.assertEqual(result["primary"]["n"], 8 * PER_CATEGORY - 1)
        self.assertEqual(result["items"][3]["exclusions"][0]["reason"], "missing_repetition")

    def test_6_6_mandatory_invariant_blocks_pass(self):
        episodes = fixed_scores("positive")
        episodes[3]["invariants_pass"] = False
        self.assertEqual(perform(episodes)["status"], "fail")

    def test_6_6_baseline_only_best_not_primary_baseline(self):
        rows = fixed_scores("positive")
        category = next(iter(CATEGORIES))
        for row in rows[:PER_CATEGORY]:
            set_scores(row, "UPMS", category, 1)
            set_scores(row, "B0", category, 3)
        result = perform(rows)
        self.assertEqual(result["primary"]["outcome"], "shown")
        first = result["categories"][category]
        self.assertEqual(first["best"], ["B0"])
        self.assertEqual(first["baselines"]["B0"]["outcome"], "refuted")
        self.assertEqual(result["status"], "fail")

    def test_6_6_five_and_twenty_point_regression_limits(self):
        report = perform(fixed_scores("positive"))
        for baseline in ("B0", "B1", "B2"):
            self.assertEqual(report["overall_regressions"]["baselines"][baseline]["margin"], [1, 20])
            for category in CATEGORIES:
                self.assertEqual(report["categories"][category]["baselines"][baseline]["margin"], [1, 5])

    def test_6_6_partial_b2_cannot_hide_full_b1_regression(self):
        rows = fixed_scores("positive")
        category = next(iter(CATEGORIES))
        for index, row in enumerate(rows[:PER_CATEGORY]):
            if index >= 6:
                row["systems"]["B2"] = {"not_applicable_reason": "history does not fit"}
            set_scores(row, "UPMS", category, 0)
            set_scores(row, "B1", category, 3)
        report = perform(rows)
        first = report["categories"][category]
        self.assertEqual(first["best"], ["B1"])
        self.assertEqual(first["baselines"]["B2"]["n"], 6)
        self.assertEqual(first["baselines"]["B2"]["outcome"], "descriptive")
        self.assertEqual(first["baselines"]["B1"]["outcome"], "refuted")
        self.assertEqual(report["status"], "fail")

    def test_6_6_fully_applicable_b2_can_block(self):
        rows = fixed_scores("positive")
        category = next(iter(CATEGORIES))
        for row in rows[:PER_CATEGORY]:
            set_scores(row, "UPMS", category, 0)
            set_scores(row, "B2", category, 3)
        rows[-1]["systems"]["B2"] = {"not_applicable_reason": "does not fit the last category"}
        report = perform(rows)
        self.assertEqual(report["overall_regressions"]["baselines"]["B2"]["outcome"], "descriptive")
        self.assertEqual(report["categories"][category]["best"], ["B2"])
        self.assertEqual(report["categories"][category]["baselines"]["B2"]["outcome"], "refuted")
        self.assertEqual(report["status"], "fail")

    def test_6_6_category_minimum_applies_even_to_perfect_differences(self):
        rows = fixed_scores("positive")
        rows = rows[:29] + rows[PER_CATEGORY:]
        report = perform(rows)
        first = report["categories"][next(iter(CATEGORIES))]
        self.assertEqual(first["baselines"]["B0"]["observed_outcome"], "shown")
        self.assertEqual(first["baselines"]["B0"]["outcome"], "inconclusive")
        self.assertEqual(report["status"], "inconclusive")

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

    def test_10_8_fraction_trajectory_against_direct_product(self):
        values = [Fraction(x, 11) for x in (-8, -7, 5, -8, 0, -9, 0, -5, -1, -1)] * 6
        margin = Fraction(1, 20)
        report = paired_condition([(i, max(x, 0), max(-x, 0)) for i, x in enumerate(values)],
                                  margin=margin, alpha="1/40")
        x = [(1 - v) / 2 for v in values]
        mu = (1 - margin) / 2
        capital = Fraction(1)
        for i, step in enumerate(report["below"]["trajectory"], 1):
            mean = (Fraction(1, 2) + sum(x[:i - 1])) / i
            var = (Fraction(1, 4) + sum(
                (observed - (Fraction(1, 2) + sum(x[:j])) / (j + 1))**2
                for j, observed in enumerate(x[:i - 1], 1))) / i
            wager = max(Fraction(), min(Fraction(3, 4) / mu, (mean - mu) / (var + (mean - mu)**2)))
            capital *= 1 + wager * (x[i - 1] - mu)
            self.assertEqual(Fraction(*step["stake"]), wager)
            self.assertAlmostEqual(step["log_k"], log(float(capital)), places=11)

    def test_6_6_input_rows_follow_registration_draw_order(self):
        rows = fixed_scores("positive")
        preregistration = frozen(rows)
        report = _compare_development(list(reversed(rows)), preregistration["freeze_record"])
        self.assertEqual([row["unit"] for row in report["primary"]["items"]],
                         [row["episode"] for row in rows])


    def test_6_6_condition_validation_counts_all_rejections(self):
        support = [{"difference": d, "probability": "1/2"} for d in (-1, 1)]
        populations = dict.fromkeys(("spread", "rare_full_loss", "mixed"), support)
        with patch("tools.study.analysis._capital", return_value={"rejected": True, "max_log_k": 999}):
            report = validate_condition(margin=0, alpha="1/40", n=1, seed=23, samples=20000,
                                        populations=populations)
        self.assertFalse(report["passes"])
        self.assertTrue(all((p["n"], p["rejections"], p["upper_99"]) == (20000, 20000, 1)
                            for p in report["reports"].values()))

    def test_6_6_planning_uses_the_whole_development_rule(self):
        rows = fixed_scores("positive")[:200]
        settings = frozen(rows)["freeze_record"]
        draw = {"episodes": rows, "roster": settings.pop("comparative_roster")}
        result = planning(scenarios=[{"advantage": value, "draws": [draw]} for value in ("1/20", "1/10", "3/20")],
                          settings=settings, development_digest=digest("fixture"), simulation_version="fixture",
                          seed=24)
        self.assertEqual([item["passes"] for item in result["results"]], [0, 0, 0])
        self.assertEqual([item["items"][0]["primary"]["outcome"] for item in result["results"]], ["shown"] * 3)


class BenchCases(TestCase):
    def test_6_10_bench_uses_unit_recall_and_one_attempt_level(self):
        with TemporaryDirectory() as folder:
            root = Path(folder) / "bench"
            config = {"factors": {"chunk": 1}, "models": {"model": "fixture"},
                      "tokenizer": "fixture", "data": "fixture"}
            settings = {"analysis_use": "development", "study_lineage": "bench fixture",
                        "attempt_number": 2, "attempt_level": "1/80",
                        "attempt_schedule": {"kind": "geometric", "alpha": 0.05, "ratio": 0.5},
                        "challenger": config, "incumbent": config, "delta": "1/20", "language_limit": "1/20",
                        "minimum_relevant_units": 60, "seeds": [1], "variant_history": ["fixture"],
                        "owner_record": "fixture", "planning_digest": digest("fixture"),
                        "latency_limits": {"warm_ms": 500, "cold_ms": 2000}, "served_classes": ["recall"],
                        "roster": []}
            rows = []
            for i in range(60):
                episode = {"episode": str(i), "split": "development"}
                queries = [{"id": f"{i}/{j}", "language": lang} for j, lang in
                           enumerate(("en", "zh", "mixed", "en"))]
                settings["roster"].append({**episode, "queries": queries})
                rows.append({**episode, "queries": [{**query, "incumbent_hits": 0,
                                                    "challenger_hits": 9, "relevant": 9}
                                                    for query in queries[:3]] +
                             [{**queries[3], "incumbent_hits": 0, "challenger_hits": 0, "relevant": 0}]})
            frozen = register_bench(root, settings=settings)
            submit_bench(root, registration_digest=frozen["registration_digest"], units=list(reversed(rows)),
                         latency={"recall": {"warm_ms": 500, "cold_ms": 2000}})
            report = bench_comparative(root)
            self.assertEqual(report["alpha"], [1, 80])
            self.assertEqual(report["status"], "development_confirmed")
            self.assertEqual(report["improvement"]["n"], len(rows))
            self.assertEqual(report["improvement"]["exact_improvement_mean"], [1, 1])
            self.assertEqual([item["unit"] for item in report["improvement"]["items"]],
                             [row["episode"] for row in rows])
            self.assertEqual(len(report["exclusions"]), len(rows))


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
