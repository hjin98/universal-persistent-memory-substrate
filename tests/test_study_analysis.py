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


from tools.study.analysis import (_bench_result, _compare, _compare_development, bench_comparative, calibration, clopper_pearson,
                                  comparative, error_sample_size, paired_condition, planning, validate_condition)
from tools.study import diagnostics, plant
from tools.study.plant import CATEGORIES
from tools.study.qualification import (IneligibleGenerator, _check_boundary_result, _freeze_prerequisites, _paired_history,
                                      _qualifying_comparison_freeze,
                                      _verify_held_out_roster, comparison_draw_plan, freeze,
                                      initialize_paired_lineage, prepare_comparison, register_bench,
                                      register_comparison, submit_bench, submit_comparison)
from tools.study.records import digest, parse_packet, read, write
from tests.test_study_qualification import plan_pack
from upms.refsize import ReferenceTokens


BUDGET = {"reference_tokens": 300}
SEEDS = [501, 502, 503]
PER_CATEGORY = 40
PROFILE_BINDING = {
    "profile_revision": "0.61",
    "profile_authority": {
        "D-243": "8036b95f20c842ccba42a077ddf1d82751d4fc232ca1737e30828fd0da374971",
        "D-244": "19d63eaaef4010f7a0850829980285dc62224fe6bb905f587cb7fb3be0e85c43",
    },
}


def boundary_support(margin=Fraction(0)):
    def points(atoms):
        return [{"difference": str(value), "probability": str(weight)} for value, weight in atoms]

    rare = Fraction(1, 20)
    mixed_loss = (margin + Fraction(1, 10)) / (4 * (1 - margin))
    return {
        "spread": points([(-1, (1 - margin) / 4), (margin, Fraction(1, 2)), (1, (1 + margin) / 4)]),
        "rare_full_loss": points([((margin - rare) / (1 - rare), 1 - rare), (1, rare)]),
        "mixed": points([(Fraction(-1, 10), Fraction(1, 4)), (margin, Fraction(3, 4) - mixed_loss),
                         (1, mixed_loss)]),
    }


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
                submit_comparison(root, registration_digest=registered["registration_digest"], episodes=rows)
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
            settings["reference_tokenizer_path"] = token_path()
            with patch.object(diagnostics, "SHORTCUT_CELL_MINIMUM", 1):
                shortcut = diagnostics.shortcut_check(seed=seed + 100, context_budget=300, tokenizer_path=token_path(),
                                                      attempt_level="1/40", draw_sink=lambda *_: None)
            shortcut["passes"] = True  # a fixture of a passing record; the small draw decides nothing
            plan = {"improvement": [200], **{f"overall/{b}": [200] for b in ("B0", "B1", "B2")},
                    **{f"{category}/{b}": [32, 40] for category in CATEGORIES for b in ("B0", "B1", "B2")}}
            settings["validation_plan"] = plan
            validation = {
                "conditions": {key: [{"unit_count": n} for n in sizes] for key, sizes in plan.items()},
                "controls": {"improvement": "pass", "decrease": "fail", "null": "inconclusive"},
                "whole_gate": {"samples": 1, "passes": 0},
            }

            def save(name, payload):
                path = root / name
                write(path, payload)
                return {"path": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}

            records = {"analysis_validation": validation, "shortcut_check": shortcut,
                       **{name: {"kind": name, "disposition": disposition, "recorded_by": "fixture",
                                 "evidence_digest": digest(name)} for name, disposition in (
                           ("planning_shown_to_owner", "shown"), ("generator_human_audit", "approved"),
                           ("invariant_suite", "pass"), ("independence", "established"))}}
            audit_items, audit_episodes = [], {}
            for lang in ("en", "zh", "mixed"):
                questions = [{"id": f"{lang}-{cls}", "class": cls} for cls in sorted({cls for _, cls in CATEGORIES.values()})]
                audit_episodes[lang] = {"episode": lang, "language": lang, "questions": questions}
                audit_items += [{"episode": lang, "language": lang, "question": q, "key": {"question": q["id"]},
                                 "spans": [], "same_subject": [], "wrong": False, "ambiguous": False, "leaked": False}
                                for q in questions]
            sheet = {"version": plant.GENERATOR, "size": 3, "items": audit_items, "episodes": audit_episodes,
                     "episodes_digest": digest(audit_episodes), "item_manifest": digest(plant._audit_material(audit_items))}
            records["generator_human_audit"].update(audit=plant.audit_result(sheet), sheet=sheet,
                                                    evidence_digest=digest(sheet))
            entries = {name: save(name, payload) for name, payload in records.items()}

            def check(entries):
                # Full 20,000-draw retention is checked separately on one condition.
                with (patch("tools.study.qualification._check_boundary_result") as verify,
                      patch.object(diagnostics, "verify_shortcut_report") as check_shortcuts):
                    _freeze_prerequisites({**settings, "freeze_prerequisites": entries})
                check_shortcuts.assert_called_once_with(shortcut, root / "draws", tokenizer_path=token_path())
                return verify.call_count

            self.assertEqual(check(entries), sum(map(len, plan.values())))
            with self.assertRaisesRegex(ValueError, "path and SHA-256"):
                check(dict.fromkeys(entries, "0" * 64))
            for name in records:
                with self.subTest(name=name), self.assertRaisesRegex(ValueError, "digest mismatch"):
                    check({**entries, name: {**entries[name], "sha256": "0" * 64}})
            for key, value in (("passes", False), ("method", "other"), ("generator", "other"), ("alpha", [1, 80])):
                entry = save(f"shortcut-{key}", {**shortcut, key: value})
                with self.subTest(key=key), self.assertRaises(ValueError):
                    check({**entries, "shortcut_check": entry})

            for name in ("planning_shown_to_owner", "generator_human_audit", "invariant_suite", "independence"):
                with self.subTest(empty=name), self.assertRaisesRegex(ValueError, name):
                    check({**entries, name: save(f"empty-{name}", {})})
            altered_audit = deepcopy(records["generator_human_audit"])
            altered_audit["audit"]["items"] = [*audit_items, audit_items[0]]
            with self.assertRaisesRegex(ValueError, "must approve this generator"):
                check({**entries, "generator_human_audit": save("altered-audit", altered_audit)})
            for mode, expected_error in (("omitted", "every planned comparison condition"),
                                         ("size", "validation sizes"), ("repeated_size", "validation sizes")):
                altered = deepcopy(validation)
                target = f"{next(iter(CATEGORIES))}/B2"
                if mode == "omitted":
                    del altered["conditions"][target]
                else:
                    altered["conditions"][target][0]["unit_count"] = 1 if mode == "size" else 40
                with self.subTest(mode=mode), self.assertRaisesRegex(ValueError, expected_error):
                    check({**entries, "analysis_validation": save(mode, altered)})
            wrong_plan = {**plan, "overall/B0": [199]}
            smaller_report = deepcopy(validation)
            smaller_report["conditions"]["overall/B0"][0]["unit_count"] = 199
            with (patch("tools.study.qualification._check_boundary_result"),
                  patch.object(diagnostics, "verify_shortcut_report"),
                  self.assertRaisesRegex(ValueError, "validation sizes.*overall/B0")):
                _freeze_prerequisites({**settings, "validation_plan": wrong_plan, "freeze_prerequisites": {
                    **entries, "analysis_validation": save("smaller-overall", smaller_report)}})

            for seeds in ([seed + 1, seed], []):
                entry = save(f"shortcut-seeds-{len(seeds)}", {**shortcut, "seeds": seeds})
                with self.subTest(seeds=len(seeds)), self.assertRaises(ValueError):
                    check({**entries, "shortcut_check": entry})

            # A failed but correctly hashed check must also be refused by freeze preparation.
            attempt_settings = {**settings, "analysis_use": "qualification", "d4_revision": "0.86",
                                "evidence_revision": "1.90", **PROFILE_BINDING,
                                "reference_tokenizer_path": token_path(), "generator_seeds": {"held_out": seed},
                                "freeze_prerequisites": {**entries, "shortcut_check":
                                                         save("failed-shortcut", {**shortcut, "passes": False})}}
            lineage = root / "lineage"
            initialize_paired_lineage(lineage, study_lineage=settings["study_lineage"], kind="comparative",
                                      attempt_schedule=settings["attempt_schedule"],
                                      development={"episodes": [], "origins": []})
            with (patch("tools.study.qualification.require_eligible_generators"),
                  patch("tools.study.qualification._check_boundary_result"),
                  patch.object(diagnostics, "verify_shortcut_report")):
                with self.assertRaisesRegex(ValueError, "prerequisite did not pass"):
                    prepare_comparison(lineage / "00000001", settings=attempt_settings)
            self.assertFalse((lineage / "00000001").exists())

    def test_6_5_the_texts_in_force_are_bound(self):
        settings = {**generator_settings((1 << 128) + 77, ReferenceTokens(token_path()).identity),
                    "d4_revision": "0.86", "evidence_revision": "1.90", **PROFILE_BINDING,
                    "reference_tokenizer_path": token_path()}

        def bound(**changed):
            with (patch("tools.study.qualification.require_eligible_generators"),
                  patch("tools.study.qualification._freeze_prerequisites")):
                try:
                    _qualifying_comparison_freeze({**settings, **changed})
                except ValueError:
                    return False
            return True

        self.assertTrue(bound())
        for field, value in (("d4_revision", "0.77"), ("d4_revision", "0.85"), ("evidence_revision", "1.79"),
                             ("evidence_revision", "1.89"), ("profile_revision", "0.60"),
                             ("profile_authority", {}),
                             ("profile_authority", {"D-243": PROFILE_BINDING["profile_authority"]["D-243"]})):
            with self.subTest(field=field, value=value):
                self.assertFalse(bound(**{field: value}))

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
                        "analysis_use": "qualification", "d4_revision": "0.86", "evidence_revision": "1.90",
                        **PROFILE_BINDING, "generator_seeds": {"held_out": seed}}
            with self.assertRaises(IneligibleGenerator):
                prepare_comparison(root / "attempt", settings=settings)
            with self.assertRaises(IneligibleGenerator):
                register_comparison(root / "attempt", settings=settings,
                                    generator_record=root / "missing", b2_applicable={})
            for version in ("f-plant/3", "f-plant/4", plant.GENERATOR):
                with self.subTest(version=version), self.assertRaises(IneligibleGenerator):
                    freeze({**settings, "generator_versions": {"f-plant": version}})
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
        # Exercise the pre-draw guard independently of the generator's own refusal.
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

    def test_6_6_absent_shares_are_reported_and_do_not_decide(self):
        rows = fixed_scores("positive")
        record = frozen(rows)["freeze_record"]
        for row in rows:
            row["split"] = "held_out"
        for index, item in enumerate(record["comparative_roster"]):
            # One absent question of 40 in the first category, all in the absence category, none elsewhere.
            absent = index == 0 or "absence_and_abstention" in item["questions"]
            item.update(split="held_out", absent_categories=list(item["questions"]) if absent else [])
        report = _compare(rows, record, qualifying=True)
        self.assertEqual(report["status"], "pass")
        shares = {category: panel["absent_share"] for category, panel in report["categories"].items()}
        self.assertEqual(shares, {**dict.fromkeys(CATEGORIES, 0), next(iter(CATEGORIES)): 1 / PER_CATEGORY,
                                  "absence_and_abstention": 1})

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
        with patch("tools.study.analysis._capital", return_value={"rejected": True, "max_log_k": 999}):
            report = validate_condition(margin=0, alpha="1/40", n=1, seed=23, samples=20000,
                                        populations=boundary_support())
        self.assertFalse(report["passes"])
        self.assertTrue(all((p["n"], p["rejections"], p["upper_99"]) == (20000, 20000, 1)
                            for p in report["reports"].values()))

    def test_6_6_boundary_shapes_are_checked_before_sampling(self):
        for bad_shape in ("spread", "rare_full_loss", "mixed"):
            populations = boundary_support()
            populations[bad_shape] = [{"difference": 0, "probability": 1}]
            with (self.subTest(population=bad_shape),
                  patch("tools.study.analysis._capital",
                        side_effect=AssertionError("sampling began before boundary shape validation")),
                  self.assertRaisesRegex(ValueError, bad_shape)):
                validate_condition(margin=0, alpha="1/40", n=1, seed=23, samples=20000,
                                   populations=populations)
        populations = boundary_support()
        populations["rare_full_loss"] = populations["mixed"]
        with self.assertRaisesRegex(ValueError, "rare_full_loss"):
            validate_condition(margin=0, alpha="1/40", n=1, seed=23, samples=20000, populations=populations)
        populations = boundary_support()
        populations["mixed"] = [{"difference": "-1/9", "probability": "9/10"},
                                {"difference": 1, "probability": "1/10"}]
        with (patch("tools.study.analysis._capital", side_effect=AssertionError("invalid mixed support was sampled")),
              self.assertRaisesRegex(ValueError, "mixed")):
            validate_condition(margin=0, alpha="1/40", n=1, seed=23, samples=20000, populations=populations)
        populations = boundary_support()
        populations["spread"] = list(reversed(populations["mixed"]))
        with (patch("tools.study.analysis._capital",
                    side_effect=AssertionError("sampling began with a repeated population")),
              self.assertRaisesRegex(ValueError, "distinct population")):
            validate_condition(margin=0, alpha="1/40", n=1, seed=23, samples=20000, populations=populations)

    def test_6_6_boundary_gate_checks_draw_counts_and_exact_upper_bound(self):
        generator = "fixture"
        with patch("tools.study.analysis._capital", return_value={"rejected": False, "max_log_k": 0}):
            report = validate_condition(margin=0, alpha="1/40", n=1, seed=23, samples=20000,
                                        populations=boundary_support(), generator=generator, condition="improvement")
        expected = {"margin": Fraction(0), "alpha": Fraction(1, 40), "n": 1,
                    "generator": generator, "condition": "improvement"}
        _check_boundary_result(report, **expected)
        panel = report["reports"]["spread"]
        different = next(row for row in panel["items"] if row["indices"] != panel["items"][0]["indices"])
        first = panel["items"][0]
        panel["items"][0] = different
        with self.assertRaisesRegex(ValueError, "draw identities or order"):
            _check_boundary_result(report, **expected)
        panel["items"][0] = first
        row = panel["items"].pop()
        panel["n"] -= 1
        panel["upper_99"] = clopper_pearson(0, 19999, 0.01, "upper")
        with self.assertRaisesRegex(ValueError, "20,000 complete draws"):
            _check_boundary_result(report, **expected)
        panel["items"].append(row)
        panel["n"] += 1
        with self.assertRaisesRegex(ValueError, "inconsistent counts"):
            _check_boundary_result(report, **expected)
        panel.update(upper_99=clopper_pearson(0, 20000, 0.01, "upper"), rejections=1)
        with self.assertRaisesRegex(ValueError, "inconsistent counts"):
            _check_boundary_result(report, **expected)
        panel["rejections"] = 0
        clean_row = panel["items"][0]
        panel["items"][0] = {**clean_row, "max_log_k": 4}
        with self.assertRaisesRegex(ValueError, "complete draws"):
            _check_boundary_result(report, **expected)
        panel["items"][0] = clean_row
        for name, value in (("unit_count", 2), ("margin", [1, 20]), ("alpha", [1, 80]), ("generator", "other"),
                            ("condition", "overall/B0")):
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "differs from the planned condition"):
                _check_boundary_result({**report, name: value}, **expected)
        panel.update(items=[{**row, "rejected": True, "max_log_k": 4} for row in panel["items"]],
                     rejections=20000, upper_99=1)
        with self.assertRaisesRegex(ValueError, "exceeds the planned level"):
            _check_boundary_result(report, **expected)

    @staticmethod
    def planning_packet():
        rows = fixed_scores("positive")[:200]
        settings = frozen(rows)["freeze_record"]
        draw = {"episodes": rows, "roster": settings.pop("comparative_roster")}
        advantages = ("1/20", "1/10", "3/20")
        return {"scenarios": [{"advantage": value, "draws": [deepcopy(draw)]} for value in advantages],
                "settings": settings, "cohort_inventory": {value: [digest(draw["roster"])] for value in advantages},
                "development_digest": digest("fixture"), "simulation_version": "fixture", "seed": 24}

    def test_6_6_planning_uses_the_whole_development_rule(self):
        result = planning(**self.planning_packet())
        self.assertEqual([item["passes"] for item in result["results"]], [0, 0, 0])
        self.assertEqual([item["items"][0]["primary"]["outcome"] for item in result["results"]], ["shown"] * 3)

    def test_6_6_planning_does_not_count_a_cohort_with_a_missing_run(self):
        packet = self.planning_packet()
        packet["scenarios"][0]["draws"][0]["episodes"][0]["systems"]["UPMS"].pop()
        with self.assertRaisesRegex(ValueError, "every applicable system and repetition"):
            planning(**packet)

    def test_6_6_planning_and_scoring_refuse_wrong_repetition_inventory(self):
        rows = fixed_scores("positive")[:1]
        settings = frozen(rows)["freeze_record"]
        packet = self.planning_packet()
        for seeds in ([501], [501, 501, 503], [501, 502, 503, 504], [True, 502, 503]):
            with self.subTest(seeds=seeds):
                with self.assertRaisesRegex(ValueError, "exactly three distinct answer seeds"):
                    _compare_development(rows, {**settings, "answer_seeds": seeds})
                packet["settings"]["answer_seeds"] = seeds
                with (patch("tools.study.analysis._compare_development",
                            side_effect=AssertionError("scoring began before seed validation")),
                      self.assertRaisesRegex(ValueError, "exactly three distinct answer seeds")):
                    planning(**packet)
        # A caller supplying exactly the wrong number of planned repetitions
        # must still be refused, even when every supplied seed has a judgment.
        for row in rows:
            row["systems"] = {name: runs[:1] if isinstance(runs, list) else runs
                              for name, runs in row["systems"].items()}
        with self.assertRaises(ValueError):
            _compare_development(rows, {**settings, "answer_seeds": [SEEDS[0]]})

    def test_6_6_comparison_submission_keeps_incomplete_packet_and_slot_free(self):
        rows = fixed_scores("positive")[:3]
        settings = frozen(rows)["freeze_record"]
        registration = {"settings": settings, "kind": "comparative", "generator_digest": digest("fixture")}
        token = digest(registration)
        short = deepcopy(rows)
        short[0]["systems"]["UPMS"].pop()
        wrong = deepcopy(rows)
        wrong[0]["question_ids"] = {}
        with (TemporaryDirectory() as folder,
              patch("tools.study.qualification.comparison_registration", return_value=registration)):
            root = Path(folder)
            for packet, identity in ((rows[1:], rows[0]["episode"]), (short, "UPMS"), (wrong, rows[0]["episode"])):
                with self.subTest(identity=identity), self.assertRaisesRegex(ValueError, identity):
                    submit_comparison(root, registration_digest=token, episodes=packet)
                self.assertFalse((root / "results.json").exists())
            saved = [read(path)["episodes"] for path in (root / "submissions").glob("*.input.json")]
            self.assertCountEqual(saved, [rows[1:], short, wrong])
            rows[0]["invariants_pass"] = False
            submit_comparison(root, registration_digest=token, episodes=rows)
            self.assertEqual(comparative(root)["status"], "fail")

    def test_6_6_final_incomplete_comparison_is_retained_without_a_partial_test(self):
        rows = fixed_scores("negative")[:4]
        for row in rows:
            row["split"] = "held_out"
        rows[1]["invariants_pass"] = False
        rows[2]["systems"]["B2"] = {"not_applicable_reason": "Full history does not fit"}
        settings = frozen(rows)["freeze_record"]
        settings["analysis_use"] = "qualification"
        for episode in settings["comparative_roster"]:
            episode["absent_categories"] = []
        reason = "Provider version unavailable"
        missing_episode = rows[0]["episode"]
        incomplete = deepcopy(rows[1:])
        missing_seeds = [run["seed"] for run in incomplete[0]["systems"]["UPMS"][1:]]
        del incomplete[0]["systems"]["UPMS"][1:]
        gaps = [{"episode": missing_episode, "reason": "missing_episode"}] + [
            {"episode": rows[1]["episode"], "system": "UPMS", "seed": seed, "reason": "missing_repetition"}
            for seed in missing_seeds]
        identities = {"episodes": [row["episode"] for row in rows], "origins": [["seed", "lost"]]}
        registration = {"settings": settings, "kind": "comparative", "generator_digest": digest("fixture"),
                        "identities": identities}
        token = digest(registration)
        contradiction = deepcopy(incomplete)
        contradiction[0]["systems"]["UPMS"][0]["outcomes"].clear()
        wrong_fit = deepcopy(incomplete)
        wrong_fit[0]["systems"]["B2"] = ({"not_applicable_reason": "Contradicts the plan"}
                                         if settings["comparative_roster"][1]["b2_applicable"]
                                         else wrong_fit[0]["systems"]["B1"])
        with (TemporaryDirectory() as folder,
              patch("tools.study.qualification.comparison_registration", return_value=registration)):
            lineage = Path(folder) / "lineage"
            initialize_paired_lineage(lineage, study_lineage=settings["study_lineage"], kind="comparative",
                                      attempt_schedule=settings["attempt_schedule"], development={"episodes": [], "origins": []})
            root = lineage / "00000001"
            root.mkdir()
            write(root / "registration.json", registration)
            for packet, declaration, error in ((rows, reason, "complete submission"), ({}, reason, "sequence"),
                                                (incomplete, " ", "nonblank reason"),
                                                (contradiction, reason, "question inventory"),
                                                (wrong_fit, reason, "B2 applicability")):
                with self.assertRaisesRegex(ValueError, error):
                    submit_comparison(root, registration_digest=token, episodes=packet,
                                      final_incomplete_reason=declaration)
                self.assertFalse((root / "results.json").exists())
            receipt = submit_comparison(root, registration_digest=token, episodes=incomplete, final_incomplete_reason=reason)
            self.assertEqual(receipt["missing_results"], gaps)
            self.assertFalse(receipt["qualification_allowed"])
            self.assertEqual(read(root / "results.json")["missing_results"], gaps)
            report = comparative(root)
            self.assertEqual(report["status"], "inconclusive")
            self.assertTrue(report["invariant_failure"])
            self.assertNotIn("primary", report)
            self.assertEqual(report["items"], incomplete)
            self.assertEqual(read(root / "assessment.json"), report)
            self.assertEqual(report["missing_results"], gaps)
            self.assertEqual(report["final_incomplete_reason"], reason)
            with self.assertRaises(FileExistsError):
                submit_comparison(root, registration_digest=token, episodes=rows)
            next_record = {**settings, "attempt_number": 2, "attempt_level": "1/80"}
            history = _paired_history(lineage / "00000002", next_record, "comparative",
                                      {"episodes": ["fresh"], "origins": [["seed", "fresh"]]})
            self.assertEqual(history[0]["status"], "inconclusive")
            with self.assertRaisesRegex(ValueError, "reuses previous"):
                _paired_history(lineage / "00000002", next_record, "comparative",
                                {"episodes": [missing_episode], "origins": []})

    def test_6_6_planning_refuses_changed_cohort_before_scoring(self):
        for change, reason in (("reordered_roster", "frozen cohort inventory"),
                               ("duplicate_draw", "duplicate simulated cohort"),
                               ("different_episodes", "complete planned comparative cohort")):
            packet = self.planning_packet()
            draws = packet["scenarios"][-1]["draws"]
            if change == "reordered_roster":
                draws[0]["roster"].reverse()
            elif change == "duplicate_draw":
                draws.append(deepcopy(draws[0]))
                packet["cohort_inventory"]["3/20"] *= 2
            else:
                draws[0]["episodes"][0]["episode"] = "outside the roster"
            with (self.subTest(change=change),
                  patch("tools.study.analysis._compare_development",
                        side_effect=AssertionError("scoring began before cohort validation")),
                  self.assertRaisesRegex(ValueError, reason)):
                planning(**packet)


class BenchCases(TestCase):
    @staticmethod
    def fixture():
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
            queries = [{"id": f"{i}/{j}", "language": lang, "kind": kind}
                       for j, (lang, kind) in enumerate((("en", "planted_fact"), ("zh", "paraphrase"),
                                                         ("mixed", "identifier"), ("en", "identifier")))]
            settings["roster"].append({**episode, "queries": queries})
            measured = []
            for j, query in enumerate(queries):
                absent = j == 3
                observed = {**query, "incumbent_hits": 0, "challenger_hits": 0 if absent else 9,
                            "relevant": 0 if absent else 9}
                for name in ("incumbent", "challenger"):
                    observed[name] = {"components_ms": {
                        "warm": {"engine": 10 if absent else 6, "embedding": None if j == 2 else 2, "reranking": 1},
                        "cold": {"engine": 20, "embedding": None if j == 2 else 4, "reranking": 2}}}
                    if absent:
                        observed[name].update(exact_group_empty=name == "incumbent",
                                              proposals=0 if name == "incumbent" else 2)
                measured.append(observed)
            rows.append({**episode, "queries": measured})
        latency = {name: {"recall": {"warm_ms": 500, "cold_ms": 2000}} for name in ("incumbent", "challenger")}
        return settings, {"units": rows, "latency": latency}

    def held_out_fixture(self):
        settings, slot = self.fixture()
        settings.update(analysis_use="qualification", attempt_number=1, attempt_level="1/40",
                        bench_revision="1.10", independence_evidence=digest("fixture"),
                        generator_versions={"f-plant": "f-plant/6"})
        for unit in settings["roster"]:
            identity = unit["episode"]
            unit.update(split="held_out", language="en",
                        independence={"seeds": [f"s{identity}"], "facts": [f"f{identity}"]})
        for unit in slot["units"]:
            unit["split"] = "held_out"
        return settings, slot

    def test_6_10_bench_uses_unit_recall_and_one_attempt_level(self):
        settings, slot = self.fixture()
        rows = slot["units"]
        with TemporaryDirectory() as folder:
            root = Path(folder) / "bench"
            frozen = register_bench(root, settings=settings)
            submit_bench(root, registration_digest=frozen["registration_digest"], units=list(reversed(rows)),
                         latency=slot["latency"])
            report = bench_comparative(root)
            self.assertEqual(report["alpha"], [1, 80])
            self.assertEqual(report["status"], "development_confirmed")
            self.assertEqual(report["improvement"]["n"], len(rows))
            self.assertEqual(report["improvement"]["exact_improvement_mean"], [1, 1])
            self.assertEqual([item["unit"] for item in report["improvement"]["items"]],
                             [row["episode"] for row in rows])
            self.assertEqual(len(report["exclusions"]), len(rows))

    def test_6_10_bench_reports_absence_kind_and_component_denominators(self):
        settings, slot = self.fixture()
        report = _bench_result(settings, slot, qualifying=False)
        by_kind = report["measures"]["identifier"]
        self.assertEqual(by_kind["incumbent"]["absence"],
                         {"n": 60, "false_exact_matches": 0, "false_exact_rate": 0, "total_proposals": 0})
        self.assertEqual(by_kind["challenger"]["absence"],
                         {"n": 60, "false_exact_matches": 60, "false_exact_rate": 1, "total_proposals": 120})
        self.assertEqual(by_kind["challenger"]["R1"], {"units": 60, "queries": 60, "exact_mean": [1, 1]})
        cold = by_kind["challenger"]["components_ms"]["cold"]
        warm = by_kind["challenger"]["components_ms"]["warm"]
        self.assertEqual(warm["engine"], {"n": 120, "skipped": 0, "p50": 8, "p95": 10})
        self.assertEqual(cold["embedding"], {"n": 60, "skipped": 60, "p50": 4, "p95": 4})
        self.assertEqual(report["measures"]["en"]["challenger"]["absence"]["n"], 60)
        self.assertEqual(report["measures"]["paraphrase"]["challenger"]["absence"]["n"], 0)
        self.assertEqual(report["configurations"]["challenger"], settings["challenger"])

    def test_6_10_bench_refuses_unfrozen_kind_and_incomplete_observations(self):
        settings, slot = self.fixture()
        settings["roster"][0]["queries"][0]["kind"] = "undeclared"
        with TemporaryDirectory() as folder, self.assertRaisesRegex(ValueError, "bench query, language or kind"):
            register_bench(Path(folder) / "bench", settings=settings)
        settings["roster"][0]["queries"][0]["kind"] = "planted_fact"
        for field, value, reason in (
            ("kind", "paraphrase", "kind differs"), ("exact_group_empty", 1, "exact-group emptiness"),
            ("proposals", 6, "proposal count"), ("engine", -1, "component measurements"),
        ):
            changed = deepcopy(slot)
            query = changed["units"][0]["queries"][3]
            if field == "kind":
                query[field] = value
            elif field == "engine":
                query["challenger"]["components_ms"]["cold"][field] = value
            else:
                query["challenger"][field] = value
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, reason):
                _bench_result(settings, changed, qualifying=False)
        del slot["units"][0]["queries"][3]["challenger"]["exact_group_empty"]
        with self.assertRaisesRegex(ValueError, "exact-group emptiness"):
            _bench_result(settings, slot, qualifying=False)

    def test_6_10_bench_enforces_latency_for_both_configurations(self):
        settings, slot = self.fixture()
        slot["latency"]["incumbent"]["recall"]["cold_ms"] = 2001
        result = _bench_result(settings, slot, qualifying=False)
        self.assertFalse(result["latency_pass"])
        self.assertEqual(result["status"], "inconclusive")
        self.assertTrue(result["latency_by_configuration"]["challenger"]["passes"])
        self.assertEqual(result["latency_failures"], ["incumbent_latency_limit"])
        self.assertEqual(result["latency_by_configuration"]["incumbent"]["failures"],
                         [{"class": "recall", "measure": "cold_ms", "p95_ms": 2001, "limit_ms": 2000}])

    def test_6_10_components_report_p95_of_varied_measurements(self):
        settings, slot = self.fixture()
        for i, unit in enumerate(slot["units"]):
            unit["queries"][1]["challenger"]["components_ms"]["warm"]["engine"] = i
        reported = _bench_result(settings, slot, qualifying=False)["measures"]["paraphrase"]
        self.assertAlmostEqual(reported["challenger"]["components_ms"]["warm"]["engine"]["p95"], 56.05)

    def test_6_10_bench_keeps_refusals_and_admits_only_complete_results(self):
        settings, slot = self.held_out_fixture()
        bad_cold, missing_unit, missing_latency, bad_kind, missing_absence = [deepcopy(slot) for _ in range(5)]
        bad_cold["units"][7]["queries"][0]["incumbent"]["components_ms"]["cold"]["engine"] = None
        missing_unit["units"].pop()
        del missing_latency["latency"]["incumbent"]
        bad_kind["units"][7]["queries"][0]["kind"] = "typo"
        del missing_absence["units"][7]["queries"][3]["incumbent"]["exact_group_empty"]
        with TemporaryDirectory() as folder:
            lineage = Path(folder) / "bench"
            initialize_paired_lineage(lineage, study_lineage=settings["study_lineage"], kind="bench",
                                      attempt_schedule=settings["attempt_schedule"], development={"episodes": [], "origins": []})
            root = lineage / "00000001"
            token = register_bench(root, settings=settings)["registration_digest"]
            for packet, reason in ((bad_cold, "7/0.*incumbent cold engine"), (missing_unit, "missing bench units.*59"),
                                   (missing_latency, "latency.*incumbent"), (bad_kind, "7/0.*kind"),
                                   (missing_absence, "7/3.*incumbent")):
                with self.assertRaisesRegex(ValueError, reason):
                    submit_bench(root, registration_digest=token, **packet)
                self.assertFalse((root / "results.json").exists())
            self.assertEqual(len(list((root / "submissions").glob("*.refusal.json"))), 5)
            stored = [read(path) for path in (root / "submissions").glob("*.input.json")]
            self.assertIn({**bad_cold, "registration_digest": token}, stored)
            submit_bench(root, registration_digest=token, **slot)
            self.assertEqual(bench_comparative(root)["status"], "confirmed")
            with self.assertRaises(FileExistsError):
                submit_bench(root, registration_digest=token, **slot)

    def test_6_10_final_incomplete_bench_spends_the_attempt_and_roster(self):
        settings, slot = self.held_out_fixture()
        reason = "One measurement store was corrupted"
        bad = deepcopy(slot)
        bad["units"].pop()
        bad["units"][0]["queries"][0]["challenger"]["components_ms"]["cold"]["engine"] = None
        with TemporaryDirectory() as folder:
            lineage = Path(folder) / "bench"
            initialize_paired_lineage(lineage, study_lineage=settings["study_lineage"], kind="bench",
                                      attempt_schedule=settings["attempt_schedule"], development={"episodes": [], "origins": []})
            root = lineage / "00000001"
            token = register_bench(root, settings=settings)["registration_digest"]
            with self.assertRaisesRegex(ValueError, "complete submission"):
                submit_bench(root, registration_digest=token, **slot, final_incomplete_reason=reason)
            with self.assertRaisesRegex(ValueError, "cold engine"):
                submit_bench(root, registration_digest=token, **bad, final_incomplete_reason=reason)
            self.assertFalse((root / "results.json").exists())
            missing = slot["units"].pop()["episode"]
            expected = [{"episode": missing, "reason": "missing_unit"}]
            receipt = submit_bench(root, registration_digest=token, **slot, final_incomplete_reason=reason)
            self.assertEqual(receipt["missing_results"], expected)
            self.assertEqual(read(root / "results.json")["missing_results"], expected)
            report = bench_comparative(root)
            self.assertEqual(report["status"], "inconclusive")
            self.assertFalse("improvement" in report)
            self.assertEqual(report["items"], slot["units"])
            self.assertEqual(report["missing_results"], expected)
            self.assertEqual(report["final_incomplete_reason"], reason)
            self.assertEqual(read(root / "assessment.json"), report)
            with self.assertRaisesRegex(ValueError, "inventory differs"):
                _bench_result(settings, {**read(root / "results.json"), "missing_results": []}, qualifying=True)
            later = deepcopy(settings)
            later.update(attempt_number=2, attempt_level="1/80")
            for unit in later["roster"]:
                unit["episode"] += "-fresh"
                unit["independence"] = {kind: [value + "-fresh" for value in values]
                                        for kind, values in unit["independence"].items()}
            old_origin = settings["roster"][-1]["independence"]
            fresh_origin = later["roster"][-1]["independence"]
            later["roster"][-1]["independence"] = old_origin
            later_root = lineage / "00000002"
            with self.assertRaisesRegex(ValueError, "reuses previous"):
                register_bench(later_root, settings=later)
            later["roster"][-1]["independence"] = fresh_origin
            register_bench(later_root, settings=later)
            history = read(later_root / "registration.json")["earlier_attempts"]
            self.assertEqual([(item["attempt"], item["status"]) for item in history], [(1, "inconclusive")])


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
        rows = [{"pair": f"{f}/{i}", "split": "development", "family": f, "cpu_seconds": i + 1,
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
            calibration([{"pair": "p", "split": "held_out", "family": "f"}], expected_families=["f"])

    def test_7_2_duplicate_cost_pair_does_not_enable_fit(self):
        rows = [{"pair": f"run{i}", "split": "development", "family": "recall", "cpu_seconds": i,
                 "elapsed_seconds": 1 + i, "predicted_tokens": 10, "actual_tokens": 10} for i in range(2)]
        self.assertEqual(calibration(rows, expected_families=["recall"])["families"]["recall"]["fit"], "unknown")
        with self.assertRaisesRegex(ValueError, "duplicate development cost pair"):
            calibration(rows * 10, expected_families=["recall"])

    def test_7_2_interval_uses_and_reports_ratio_denominators(self):
        rows = [{"pair": f"run{i}", "split": "development", "family": "recall", "cpu_seconds": i,
                 "elapsed_seconds": 1 + i, "predicted_tokens": int(i != 0), "actual_tokens": 1} for i in range(100)]
        panel = calibration(rows, expected_families=["recall"])["families"]["recall"]
        self.assertEqual((panel["pairs"], panel["time_ratio_n"], panel["token_ratio_n"]), (100, 100, 99))
        self.assertEqual(panel["token_ratio_interval"], "unknown")

    def test_packets_refuse_duplicate_json_fields_and_paired_units(self):
        with self.assertRaisesRegex(ValueError, "duplicate JSON field"):
            parse_packet(b'{"items": [{"budget": 3, "budget": 8}]}')
        pairs = [("u", 0, 1), ("u", 1, 0)]
        with self.assertRaisesRegex(ValueError, "duplicate paired unit"):
            paired_condition(pairs, margin=0, alpha="1/40")
