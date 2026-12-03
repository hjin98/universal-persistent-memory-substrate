"""Single-change behavior mutants for study machinery. Run as tools.study.mutants."""
from __future__ import annotations

import argparse
import hashlib
import importlib.abc
import importlib.machinery
import os
from pathlib import Path
import subprocess
import sys
import unittest
from dataclasses import dataclass


@dataclass(frozen=True)
class Mutant:
    module: str
    before: str
    after: str
    test: str


MUTANTS = {}


def add(name, module, before, after, test):
    MUTANTS[name] = Mutant("tools.study." + module, before, after, "tests.test_study_" + test)


add("category_floor", "plant", 'minimum = category_minimum if split == "held_out" else 0',
    "minimum = 0", "plant.PlantCases.test_6_1_category_coverage_and_split")
add("language_weights", "plant", "weights=(40, 30, 30)", "weights=(60, 30, 10)",
    "plant.PlantCases.test_6_6_seeded_draws_and_nine_fact_kinds")
add("day_bounds", "plant", "randomizer.randint(14, 56)", "randomizer.randint(13, 55)",
    "plant.PlantCases.test_6_6_seeded_draws_and_nine_fact_kinds")
add("fact_count_bounds", "plant", "randomizer.randint(10, 40)", "randomizer.randint(10, 39)",
    "plant.PlantCases.test_6_6_seeded_draws_and_nine_fact_kinds")
add("missing_fact_kind", "plant", "randomizer.choice(tuple(KINDS))",
    'randomizer.choice(tuple(kind for kind in KINDS if kind != "deletion"))',
    "plant.PlantCases.test_6_6_seeded_draws_and_nine_fact_kinds")
add("missing_distractor", "plant", "enumerate(alternatives):", "enumerate(alternatives[:-1]):",
    "plant.PlantCases.test_6_6_seeded_draws_and_nine_fact_kinds")
add("question_omitted", "plant", "\n    for index, category in enumerate(categories):",
    "\n    for index, category in enumerate(categories[:-1]):",
    "plant.PlantCases.test_6_6_seeded_draws_and_nine_fact_kinds")
add("rounded_down_absence", "plant", "math.ceil(len(candidates) / 10)", "len(candidates) // 10",
    "plant.PlantCases.test_6_6_seeded_draws_and_nine_fact_kinds")
add("raw_turn_capture", "plant", 'operation = "upms_save_note"', 'operation = "capture_turn"',
    "plant.PlantCases.test_6_6_products_match_capture_and_distractors")
add("surface_answer_marker", "plant", 'text += f" ({issue})"',
    'text += f" ({issue})" + (" [reference]" if relative == 0 else "")',
    "plant.PlantCases.test_6_6_products_match_capture_and_distractors")
add("shared_episode_seed", "plant", "int(digest([seed, GENERATOR, split, index]), 16)", "seed",
    "plant.PlantCases.test_6_1_category_coverage_and_split")
add("hash_order", "plant", "lang, sorted(group), absent[index], bench",
    "lang, list(group), absent[index], bench", "plant.PlantCases.test_6_3_process_and_hash_seed_stability")
add("bench_structured_share", "plant", "math.ceil(0.4 * 4 * count)", "math.ceil(0.2 * 4 * count)",
    "plant.PlantCases.test_6_10_structured_bench_targets_and_language")
add("bench_evidence_offsets", "plant", '"start_byte": start,', '"start_byte": 0,',
    "plant.PlantCases.test_6_10_structured_bench_targets_and_language")
add("omit_distractor_acts", "plant", "if kind in tuple(KINDS)[:5]:", "if relative == 0 and kind in tuple(KINDS)[:5]:",
    "plant.PlantCases.test_6_9_acts_include_other_workstreams")
add("correction_targets_latest_note", "plant", 'values = [fact["prior_capture"], fact["value"]]',
    'values = [fact["span"]["event"], fact["value"]]',
    "plant.PlantCases.test_6_6_lifecycle_sources_and_same_label_scope_foils")
add("scope_foils_use_different_labels", "plant", 'if "scope_isolation" in categories:',
    "if False:", "plant.PlantCases.test_6_6_lifecycle_sources_and_same_label_scope_foils")
add("audit_failure_ignored", "plant", '"void_version": bool(failures)', '"void_version": False',
    "plant.PlantCases.test_6_3_human_audit_self_contained_and_void")
add("publish_leaky_episode", "plant", 'if not leak["void"]:\n            available.append(public)',
    "if True:\n            available.append(public)", "plant.IsolationCases.test_6_3_verbatim_key_excludes_episode")
add("encoded_key_missed", "isolation", "for mode, target in forms.items():",
    'for mode, target in forms.items():\n            if mode.startswith("base64"):\n                continue',
    "plant.IsolationCases.test_6_3_encoded_key")
add("split_key_missed", "isolation", "for i, j in _split_hits(stream, needle):", "for i, j in ():",
    "plant.IsolationCases.test_6_3_split_key")
add("legitimate_fact_voided", "isolation", "keys.append((key, forms))",
    'forms["legitimate"] = oracle["facts"][0]["statement"]\n        keys.append((key, forms))',
    "plant.IsolationCases.test_6_3_legitimate_fact_is_not_leak")
add("input_digest_omitted", "__main__", '"input_sha256": hashlib.sha256(raw).hexdigest()',
    '"input_sha256": "missing"', "plant.IsolationCases.test_6_3_generator_command_retains_private_run_manifest")
add("nested_oracle", "isolation", "if _overlaps(product, oracle):", "if False:",
    "plant.IsolationCases.test_6_3_store_nesting_refused")
add("oracle_read_access", "isolation", "[[str(path) for path in readable], [str(path) for path in writable]]",
    "[[str(path) for path in [*readable, oracle]], [str(path) for path in writable]]",
    "plant.IsolationCases.test_6_3_process_boundary_all_three_roles")
add("telemetry_override_omitted", "isolation", 'env={**env, "ORT_DISABLE_TELEMETRY": "1"}', "env=env",
    "plant.IsolationCases.test_6_3_process_boundary_all_three_roles")
add("summed_shared_spans", "kstar", "for span in bundle - active_spans", "for span in bundle",
    "kstar.KStarCases.test_6_4_seven_parts_share_100_token_fragment")
add("first_bundle_only", "kstar", "*(part.bundles for part in selected)", "*(part.bundles[:1] for part in selected)",
    "kstar.KStarCases.test_6_4_alternative_bundle_costs")
add("broad_before_exact", "kstar",
    'yield {"kind": "exact_identifiers", "identifiers": sorted(union)}\n                yield from runner.alternatives(names, bundle_ids)',
    'yield from runner.alternatives(names, bundle_ids)\n                yield {"kind": "exact_identifiers", "identifiers": sorted(union)}',
    "kstar.KStarCases.test_6_4_fast_exact_before_slow_broad")
add("engine_failure_counted_as_proof", "kstar", "unresolved_larger = True", "unresolved_larger = False",
    "kstar.KStarCases.test_6_4_failed_larger_witness_is_unknown")
add("incomplete_inventory_counted_as_proof", "kstar", "bundle_inventory_complete and not unresolved_larger",
    "not unresolved_larger", "kstar.KStarCases.test_6_4_incomplete_inventory_cannot_prove_infeasibility")
add("task_structure_missing", "kstar", "cost.returned_context + cost.structure <= task_context",
    "cost.returned_context <= task_context", "kstar.KStarCases.test_6_4_joint_structure_charge")
add("witness_set_unchecked", "kstar",
    'and len(observed["settled"]) == len(names)\n            and set(observed["settled"]) == set(names)',
    "and True", "kstar.KStarCases.test_6_4_grounded_witness_required")
add("witness_budget_unchecked", "kstar", 'and not Cost(**observed["size"]).exceeds(budget.size)',
    "and True", "kstar.KStarCases.test_6_4_measured_token_budget_rejects_floor_feasible_witness")
add("bad_integer_bound", "kstar", "len(selected) + remaining[index] < target",
    "len(selected) + remaining[index] <= target", "kstar.KStarCases.test_6_4_all_integer_candidates_against_independent_enumeration")
add("tokenizer_undercount", "kstar", "supplied = measured if", "supplied = max(0, measured - 1) if",
    "kstar.KStarCases.test_6_4_profile_tokenizer_identity_and_exact_counts")
add("only_single_span_inventory", "kstar", "range(1, len(eligible_spans) + 1)", "range(1, 2)",
    "kstar.KStarCases.test_6_4_inventory_checks_nonplanted_joint_bundles")
add("stratum_dropped", "records", "math.ceil(fraction * len(group))", "int(fraction * len(group))",
    "kstar.KStarCases.test_6_4_stratified_second_adjudicator_and_visible_resolution")
add("unrecorded_disagreement", "reports", 'differs = first["value"] != second["value"]', "differs = False",
    "reports.JudgeCases.test_6_6_adjudicators_and_resolution_are_required")
add("resample_count", "analysis", "RESAMPLES = 10000", "RESAMPLES = 9999",
    "analysis.ComparativeCases.test_6_6_bca_acceleration_and_resampling_recipe")
add("no_acceleration", "analysis", "denominator = 1 - acceleration * adjusted", "denominator = 1",
    "analysis.ComparativeCases.test_6_6_bca_acceleration_and_resampling_recipe")
add("degenerate_interval_passable", "analysis", 'result["reason"] = "too_few_units" if n < 2 else "zero_jackknife_variation"',
    'result["interval"] = [mean, mean]', "analysis.ComparativeCases.test_6_6_degenerate_differences")
add("touching_zero_passes", "analysis", "interval[0] > 0 and all(", "interval[0] >= 0 and all(",
    "analysis.ComparativeCases.test_6_6_gate_interval_touching_zero")
add("ignore_best_baseline_regression", "analysis", 'row["shown"] for row in category_reports.values()',
    "True for row in category_reports.values()", "analysis.ComparativeCases.test_6_6_baseline_only_best_not_primary_baseline")
add("missing_repetition_allowed", "analysis", 'not gap.get("expected_non_applicable") for row in rows for gap in row["exclusions"]',
    'False for row in rows for gap in row["exclusions"]', "analysis.ComparativeCases.test_6_6_missing_repetition_blocks_pass")
add("mandatory_invariant_ignored", "analysis", "if invariant_failure or complete and interval and interval[1] < 0:",
    "if complete and interval and interval[1] < 0:", "analysis.ComparativeCases.test_6_6_mandatory_invariant_blocks_pass")
add("any_part_suffices", "analysis", "sum(set(parts).issubset(SUCCESS) for parts in outcomes)",
    "sum(bool(set(parts) & SUCCESS) for parts in outcomes)", "analysis.ComparativeCases.test_6_6_pairing_uses_episode_and_all_parts")
add("plugin_point_estimate", "analysis", "if side == \"lower\":\n        return 1 - clopper_pearson",
    'return x / n\n    if side == "lower":\n        return 1 - clopper_pearson',
    "analysis.ExactBoundsCases.test_10_6_exact_tail_independent_decimal_summation")
add("wrong_tail_level", "analysis", "if binomial_cdf(x, n, mid) > alpha:", "if binomial_cdf(x, n, mid) > alpha * 2:",
    "analysis.ExactBoundsCases.test_10_6_d2_size_table_all_entries")
add("cost_fit_too_early", "analysis", "len(samples) >= 20", "len(samples) >= 19",
    "analysis.CalibrationCases.test_7_2_pair_minimums_and_measured_to_predicted_ratios")
add("cost_interval_too_early", "analysis", "len(ratios) >= 100", "len(ratios) >= 99",
    "analysis.CalibrationCases.test_7_2_pair_minimums_and_measured_to_predicted_ratios")
add("missing_freeze_field", "qualification", "for key, expected in FREEZE_SCHEMA.items():",
    'for key, expected in FREEZE_SCHEMA.items():\n        if key == "harness":\n            continue',
    "qualification.QualificationCases.test_6_5_refuses_each_missing_freeze_field")
add("lineage_level_restarts", "qualification", '** (number - 1)', "** 0",
    "qualification.QualificationCases.test_6_2_joint_all_or_nothing_and_alpha_continues")
add("any_requirement_passes", "qualification", 'all(rate["passes"] for rate in rates)',
    'any(rate["passes"] for rate in rates)', "qualification.QualificationCases.test_10_6_joint_bound_failure_despite_passing_point_estimate")
add("drop_known_error_when_unknown", "qualification", "result.update(e_wc=wc, a_u=None if unknown else kc < kstar)",
    "result.update(e_wc=wc and not unknown, a_u=None if unknown else kc < kstar)",
    "qualification.QualificationCases.test_10_6_unknown_keeps_known_error_and_excludes_only_conditional")
add("include_unknown_in_conditional_rate", "qualification", "a_u=None if unknown else kc < kstar",
    "a_u=False if unknown else kc < kstar", "qualification.QualificationCases.test_10_6_unknown_keeps_known_error_and_excludes_only_conditional")
add("heldout_reuse", "qualification",
    'if seen_episodes.intersection(identities["episodes"]) or seen_origins.intersection(\n                map(tuple, identities["origins"])):',
    "if False:", "qualification.QualificationCases.test_10_6_enrollment_requires_fresh_independent_fixed_roster")
add("resize_attempt", "qualification", 'if not roster.keys() <= {row["request"] for row in rows}:',
    "if False:", "qualification.QualificationCases.test_10_6_incomplete_attempt_retained_and_cannot_be_extended")
add("wrong_target_check_omitted", "qualification", 'required.add("no_wrong_target")', "pass",
    "qualification.QualificationCases.test_10_6_single_wrong_target_blocks_joint_attempt")
add("unknown_context_passes", "qualification", 'if claim["rate"] == "p_x" and exclusions:', "if False:",
    "qualification.QualificationCases.test_10_7_context_unknown_does_not_pass_exceedance_bound")
add("declared_target_seen", "reports", '{"id": item["id"], "text": item["text"]}', "dict(item)",
    "reports.DeclarationCases.test_6_7_sample_references_blinded_and_ambiguous_denominator")
add("ambiguous_in_wrong_denominator", "reports", 'm = len(group) - counts["ambiguous"]', "m = len(group)",
    "reports.DeclarationCases.test_6_7_sample_references_blinded_and_ambiguous_denominator")
add("omit_consequential_sample", "reports", 'forced = [row for row in held if row["consequential_authorization_or_attribution"]]',
    "forced = []", "reports.JudgeCases.test_6_6_forced_and_stratified_human_judge_sample")
add("ignore_judge_limit", "reports", "agreement >= owner_limit", "agreement >= 0",
    "reports.JudgeCases.test_6_6_forced_and_stratified_human_judge_sample")
add("plan_fidelity_uses_product_matches", "reports", '"plan_fidelity_matches": len(relevant & matched)',
    '"plan_fidelity_matches": len(relevant & exact)', "reports.RetrievalCases.test_6_8_fidelity_recall_and_supported_answer_are_separate")
add("ignore_similarity_group", "reports", '"R_pass_with_similarity": len(relevant & (exact | proposals))',
    '"R_pass_with_similarity": len(relevant & exact)', "reports.RetrievalCases.test_6_8_fidelity_recall_and_supported_answer_are_separate")
add("average_in_uncited", "reports", 'cited = [row for row in claims if not row["grounding_failure"]]', "cited = claims",
    "reports.RetrievalCases.test_6_8_fidelity_recall_and_supported_answer_are_separate")
add("incomplete_relevance_inventory", "reports",
    'for span in sorted(spans)]', 'for span in sorted(spans) if (key, span) in judged]',
    "reports.RetrievalCases.test_6_8_exhaustive_reference_and_measurement_stage_required")
add("wrong_retrieval_stage", "reports", 'if answer["stage"] != "pre_pagination_within_budget":', "if False:",
    "reports.RetrievalCases.test_6_8_exhaustive_reference_and_measurement_stage_required")
add("wrong_value_counted_captured", "reports", 'captured = counts["right_key"] + counts["different_or_new_key"]',
    'captured = counts["right_key"] + counts["different_or_new_key"] + counts["wrong_value_or_kind"]',
    "reports.CoordinationCases.test_6_9_capture_confusion_and_spurious_have_correct_denominator")
add("coordination_many_to_one", "reports", "or act in links or observed in used", "or act in links",
    "reports.CoordinationCases.test_6_9_one_to_one_links")
add("ignore_coordination_resolution", "reports", 'links[act] = {"act": act, **review["resolved"],',
    'links[act] = {"act": act, **review["first"]["value"],',
    "reports.CoordinationCases.test_6_9_second_review_changes_census_visibly")
add("no_control_envelope_cost", "reports", 'for key in ("C_ref", "G_ref", "E_ref")',
    'for key in ("C_ref", "G_ref")', "reports.ContextCases.test_10_7_release_with_envelope_and_first_task_push_and_separate_setup")
add("no_setup_push_attribution", "reports", 'if session_first and session["push"] is not None:',
    "if False:", "reports.ContextCases.test_10_7_release_with_envelope_and_first_task_push_and_separate_setup")
add("unknown_events_as_zero", "reports", 'known = [value for value in values if value != "unknown"]',
    'known = [0 if value == "unknown" else value for value in values]',
    "reports.ContextCases.test_10_7_release_with_envelope_and_first_task_push_and_separate_setup")
add("charge_setup_per_task", "reports", 'unit = {"source": row, "X": total, "X_mod": model_total}',
    'unit = {"source": row, "X": total, "X_mod": model_total, "S": session["S"]}',
    "reports.ContextCases.test_10_7_release_with_envelope_and_first_task_push_and_separate_setup")
add("surviving_mutant_gate_ignored", "records", 'status != "killed" for status in mutants.values()',
    "False for status in mutants.values()", "qualification.EvidenceCases.test_7_gap_when_mutant_survives_failpoint_misses_or_case_does_not_run")
add("missed_failpoint_gate_ignored", "records", "or failpoint_fired is False or not mutants", "or not mutants",
    "qualification.EvidenceCases.test_7_gap_when_mutant_survives_failpoint_misses_or_case_does_not_run")
add("unexecuted_case_gate_ignored", "records", "gap = not executed or", "gap =",
    "qualification.EvidenceCases.test_7_gap_when_mutant_survives_failpoint_misses_or_case_does_not_run")


class ChangedLoader(importlib.machinery.SourceFileLoader):
    def __init__(self, module, path, selected):
        super().__init__(module, path)
        self.selected = selected

    def get_code(self, fullname):
        source = self.get_source(fullname)
        if source.count(self.selected.before) != 1:
            raise RuntimeError("mutant anchor missing or ambiguous")
        return compile(source.replace(self.selected.before, self.selected.after, 1), self.path, "exec")


class ChangedFinder(importlib.abc.MetaPathFinder):
    def __init__(self, selected):
        self.selected = selected

    def find_spec(self, fullname, path=None, target=None):
        if fullname != self.selected.module:
            return None
        spec = importlib.machinery.PathFinder.find_spec(fullname, path)
        spec.loader = ChangedLoader(fullname, spec.origin, self.selected)
        return spec


def _child(name, control):
    selected = MUTANTS[name]
    if not control:
        sys.meta_path.insert(0, ChangedFinder(selected))
    suite = unittest.defaultTestLoader.loadTestsFromName(selected.test)
    result = unittest.TestResult()
    suite.run(result)
    if result.errors or result.skipped or result.testsRun != 1:
        return 2
    if result.failures:
        return 1
    return 0


def _run(name, *, control=False):
    args = [sys.executable, "-B", "-m", "tools.study.mutants", "--child", name]
    if control:
        args.append("--control")
    try:
        return subprocess.run(args, env={**os.environ, "ORT_DISABLE_TELEMETRY": "1"},
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                              timeout=30, check=False).returncode
    except subprocess.TimeoutExpired:
        return 2


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--child", choices=MUTANTS)
    parser.add_argument("--control", action="store_true")
    parser.add_argument("--output", type=Path)
    parser.add_argument("names", nargs="*")
    args = parser.parse_args(argv)
    if args.child:
        return _child(args.child, args.control)
    names = args.names or list(MUTANTS)
    lines = ["# Study machinery mutation controls", "",
             "GPT-6.2 Sol (OpenAI) · SSDP 7.2.1 · synthetic implementation evidence.",
             "Each mutant runs in a fresh process. Only an assertion failure kills a mutant.",
             "No product witness, model, judge, human adjudication, or study ran.", "",
             "| Mutant | Behavioral case | Control | Mutant |",
             "| --- | --- | --- | --- |"]
    clean = {}
    killed = 0
    for name in names:
        selected = MUTANTS[name]
        if selected.test not in clean:
            clean[selected.test] = _run(name, control=True)
        control = clean[selected.test]
        code = _run(name) if control == 0 else None
        outcome = {0: "survived", 1: "killed", 2: "error", None: "not run"}.get(code, "error")
        killed += outcome == "killed"
        lines.append(f"| {name} | `{selected.test}` | {'pass' if control == 0 else 'fail'} | {outcome} |")
    lines += ["", f"**{killed}/{len(names)} killed.** {sum(code == 0 for code in clean.values())}/{len(clean)} targeted controls passed.",
              "", "## Files under test", ""]
    paths = sorted(Path("tools/study").glob("*.py")) + sorted(Path("tests").glob("test_study*.py"))
    lines += [f"- `{hashlib.sha256(path.read_bytes()).hexdigest()}` `{path}`" for path in paths]
    report = "\n".join(lines) + "\n"
    if args.output:
        args.output.write_text(report)
    print(f"{killed}/{len(names)} killed; {sum(code == 0 for code in clean.values())}/{len(clean)} controls passed")
    return 0 if killed == len(names) else 1


if __name__ == "__main__":
    sys.exit(main())
