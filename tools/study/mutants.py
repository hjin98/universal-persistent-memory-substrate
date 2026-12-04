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
add("language_weights", "plant", "randomizer.choices(LANGUAGES, weights=(40, 30, 30))",
    "randomizer.choices(LANGUAGES, weights=(60, 30, 10))",
    "plant.PlantCases.test_6_6_seeded_draws_and_nine_fact_kinds")
add("day_bounds", "plant", "randomizer.randint(14, 56)", "randomizer.randint(13, 55)",
    "plant.PlantCases.test_6_6_seeded_draws_and_nine_fact_kinds")
add("fact_count_bounds", "plant", "randomizer.randint(10, 40)", "randomizer.randint(10, 39)",
    "plant.PlantCases.test_6_6_seeded_draws_and_nine_fact_kinds")
add("missing_fact_kind", "plant", "randomizer.choice(tuple(KINDS))",
    'randomizer.choice(tuple(kind for kind in KINDS if kind != "deletion"))',
    "plant.PlantCases.test_6_6_seeded_draws_and_nine_fact_kinds")
add('missing_distractor', 'plant', '"events": events, "questions": questions',
    '"events": events[:-1], "questions": questions', 'plant.PlantCases.test_6_6_seeded_draws_and_nine_fact_kinds')
add("question_omitted", "plant", 'for i, category in enumerate(categories):\n        question, answer',
    'for i, category in enumerate(categories[:-1]):\n        question, answer',
    "plant.PlantCases.test_6_6_seeded_draws_and_nine_fact_kinds")
add("rounded_down_absence", "plant", "math.ceil(len(candidates) / 10)", "len(candidates) // 10",
    "plant.PlantCases.test_6_6_seeded_draws_and_nine_fact_kinds")
add("raw_turn_capture", "plant", 'operation = "upms_save_note"', 'operation = "capture_turn"',
    "plant.PlantCases.test_6_6_products_match_capture_and_distractors")
add('surface_answer_marker', 'plant', 'text=text + note + f" ({issue})",',
    'text=text + note + f" ({issue})" + (" [reference]" if phase == "signed" else ""),', 'plant.PlantCases.test_6_6_products_match_capture_and_distractors')
add('shared_episode_seed', 'plant', 'int(digest([seed, HISTORICAL_GENERATOR, stream, split, index]), 16)',
    'seed', 'plant.PlantCases.test_6_1_category_coverage_and_split')
add('hash_order', 'plant', 'sorted(group), absent[index], bench',
    'list(group), absent[index], bench', 'plant.PlantCases.test_6_3_process_and_hash_seed_stability')
add("bench_structured_share", "plant", "math.ceil(0.4 * 4 * count)", "math.ceil(0.2 * 4 * count)",
    "plant.PlantCases.test_6_10_structured_bench_targets_and_language")
add("bench_evidence_offsets", "plant", '"start_byte": start,', '"start_byte": 0,',
    "plant.PlantCases.test_6_10_structured_bench_targets_and_language")
add('omit_confirmed_acts', 'plant', 'if kind in tuple(KINDS)[:5]:',
    'if kind == "decision":', 'plant.PlantCases.test_6_9_coordination_acts_are_confirmed_actions')
add("correction_requires_capture_uuid", "plant", 'value = fact["prior"] if previous else fact["value"]',
    'value = fact["prior_span"]["event"] if previous else fact["value"]',
    "plant.PlantCases.test_6_6_transcript_support_lifecycle_order_and_multi_session_questions")
add('foils_use_different_subject', 'plant', 'body = _phrasing(randomizer, kind, label, phase, value, loc)',
    'body = _phrasing(randomizer, kind, label if phase == "signed" else "Other subject", phase, value, loc)', 'plant.PlantCases.test_6_6_products_match_capture_and_distractors')
add("audit_failure_ignored", "plant", '"void_version": bool(failures)', '"void_version": False',
    "plant.PlantCases.test_6_3_human_audit_self_contained_and_void")
add('publish_leaky_episode', 'plant', 'if not leak["void"]:\n            fields',
    'if True:\n            fields', 'plant.IsolationCases.test_6_3_verbatim_key_excludes_episode')
add('encoded_key_missed', 'isolation', 'for index, text in enumerate(sources) for encoding, value in _decodings(text)]',
    'for index, text in enumerate(sources) for encoding, value in ()]', 'plant.IsolationCases.test_6_3_encoded_key')
add('split_key_missed', 'isolation', 'for first, second in _split_hits(stream, _normalized(target)):',
    'for first, second in ():', 'plant.IsolationCases.test_6_3_split_key')
add('legitimate_fact_voided', 'isolation', 'extra = [canonical(fact).decode() for fact in oracle.get("facts", [])]',
    'extra = [fact["statement"] for fact in oracle.get("facts", [])]', 'plant.IsolationCases.test_6_3_legitimate_fact_is_not_leak')
add("input_digest_omitted", "__main__", '"input_sha256": hashlib.sha256(raw).hexdigest()',
    '"input_sha256": "missing"', "plant.IsolationCases.test_6_3_generator_command_retains_private_run_manifest")
add("nested_oracle", "isolation", "if _overlaps(product, oracle):", "if False:",
    "plant.IsolationCases.test_6_3_store_nesting_refused")
add('oracle_read_access', 'isolation', '[[str(path) for path in readable], [str(path) for path in writable]]',
    '[[str(path) for path in [*readable, *protected]], [str(path) for path in writable]]', 'plant.IsolationCases.test_6_3_process_boundary_all_three_roles')
add("telemetry_override_omitted", "isolation", 'env={**env, "ORT_DISABLE_TELEMETRY": "1"}', "env=env",
    "plant.IsolationCases.test_6_3_process_boundary_all_three_roles")
add("summed_shared_spans", "kstar", "for span in bundle - active_spans", "for span in bundle",
    "kstar.KStarCases.test_6_4_seven_parts_share_100_token_fragment")
add("first_bundle_only", "kstar", "*(part.bundles for part in selected)", "*(part.bundles[:1] for part in selected)",
    "kstar.KStarCases.test_6_4_alternative_bundle_costs")
add('broad_before_exact', 'kstar', 'yield {"kind": "exact_identifiers", "identifiers": sorted(union)}\n        yield from runner.alternatives(names, bundle_ids)',
    'yield from runner.alternatives(names, bundle_ids)\n        yield {"kind": "exact_identifiers", "identifiers": sorted(union)}', 'kstar.KStarCases.test_6_4_fast_exact_before_slow_broad')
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
add('tokenizer_undercount', 'kstar', 'return max(0, total - self.margin)',
    'return max(0, total - self.margin - 1)', 'kstar.KStarCases.test_6_4_profile_tokenizer_identity_and_exact_counts')
add("only_single_span_inventory", "kstar", "range(1, len(eligible_spans) + 1)", "range(1, 2)",
    "kstar.KStarCases.test_6_4_inventory_checks_nonplanted_joint_bundles")
add("stratum_dropped", "records", "math.ceil(fraction * len(group))", "int(fraction * len(group))",
    "kstar.KStarCases.test_6_4_stratified_second_adjudicator_and_visible_resolution")
add("unrecorded_disagreement", "reports", 'differs = first["value"] != second["value"]', "differs = False",
    "reports.JudgeCases.test_6_6_adjudicators_and_resolution_are_required")
add("ignore_best_baseline_regression", "analysis", 'full = ["B0", "B1"]',
    'full = ["B1"]', "analysis.ComparativeCases.test_6_6_baseline_only_best_not_primary_baseline")
add("missing_repetition_allowed", "analysis", 'not gap.get("expected_non_applicable") for row in rows for gap in row["exclusions"]',
    'False for row in rows for gap in row["exclusions"]', "analysis.ComparativeCases.test_6_6_missing_repetition_blocks_pass")
add("mandatory_invariant_ignored", "analysis", 'if invariant_failure or "refuted" in decisions:',
    'if "refuted" in decisions:',  "analysis.ComparativeCases.test_6_6_mandatory_invariant_blocks_pass")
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
add("lineage_level_restarts", "qualification", 'schedule["ratio"] ** (number - 1)', 'schedule["ratio"] ** 0',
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


# Independent review round one. Each fault preserves the surrounding behavior.
add("r1_regression_margin_ten_points", "analysis", "list(roster.values()), Fraction(1, 20)",
    "list(roster.values()), Fraction(1, 10)",
    "analysis.ComparativeCases.test_6_6_five_and_twenty_point_regression_limits")
add("r1_category_minimum_one", "analysis", "category=category, minimum=30",
    "category=category, minimum=1",
    "analysis.ComparativeCases.test_6_6_category_minimum_applies_even_to_perfect_differences")
add("r1_missing_episodes_ignored", "analysis", "complete = not missing and not any(", "complete = not any(",
    "analysis.ComparativeCases.test_6_6_missing_frozen_episode_prevents_pass")
add("r1_full_b2_ignored", "analysis", 'full.append("B2")', "pass",
    "analysis.ComparativeCases.test_6_6_fully_applicable_b2_can_block")
add("r1_abstained_scores_success", "analysis", 'SUCCESS = {"correct_grounded", "correct_abstention"}',
    'SUCCESS = {"correct_grounded", "correct_abstention", "abstained"}',
    "analysis.ComparativeCases.test_6_6_abstained_is_not_correct_abstention")
add("r2_held_out_rows_allowed", "analysis", 'if (item["split"] != split or type(item["invariants_pass"]) is not bool',
    'if (type(item["invariants_pass"]) is not bool',
    "analysis.ComparativeCases.test_6_6_held_out_rows_rejected")
add("r1_unequal_question_weights", "analysis",
    "sum(categories.values()) * (6 // len(categories)) if categories else None",
    "max(categories.values()) * 6 if categories else None",
    "analysis.ComparativeCases.test_6_6_equal_weight_across_questions_in_an_episode")
add("r1_resource_cap_ignored", "qualification",
    'and not failures and all(\n            item["passes"] for item in resource)',
    "and not failures", "qualification.QualificationCases.test_10_6_engine_and_token_caps_both_gate")
add("r1_schedule_exceeds_five_percent", "qualification", "or fsum(levels) > 0.05", "or fsum(levels) > 1",
    "qualification.QualificationCases.test_10_6_explicit_schedule_cannot_spend_above_five_percent")
add("r1_owner_change_without_reason", "qualification",
    'if previous["owner_values"] != plan["freeze"]["owner_values"]:', "if False:",
    "qualification.QualificationCases.test_10_6_changed_limit_needs_owner_reason")
add("r1_witness_c_cap_ignored", "kstar", 'and not Cost(**observed["size"]).exceeds(budget.size)',
    'and not [name for name in Cost(**observed["size"]).exceeds(budget.size) if name != "returned_context"]',
    "kstar.KStarCases.test_6_4_witness_must_obey_returned_context_cap")
add("r1_released_spans_unchecked", "kstar", 'and set(observed["released_spans"]).issuperset(spans)',
    "and True", "kstar.KStarCases.test_6_4_witness_must_release_evidence")
add("r1_facts_always_direct", "plant", 'role = randomizer.choice(("user", "assistant"))',
    'role = "user" if phase == "signed" else randomizer.choice(("user", "assistant"))',
    "plant.PlantCases.test_6_6_planted_role_and_value_vary")
add("r1_facts_always_first_value", "plant", 'value = KINDS[kind][loc][option]',
    'value = KINDS[kind][loc][0 if phase == "signed" else option]',
    "plant.PlantCases.test_6_6_planted_role_and_value_vary")
add("r1_partial_b2_hides_full_regression", "analysis",
    'len(population) if baseline in full else None',
    'len(population) if baseline == "B2" else None',
    "analysis.ComparativeCases.test_6_6_partial_b2_cannot_hide_full_b1_regression")
add("r1_absence_category_mostly_present", "plant",
    'selected = candidates if category == "absence_and_abstention" else randomizer.sample(',
    "selected = randomizer.sample(", "plant.PlantCases.test_6_6_seeded_draws_and_nine_fact_kinds")
add("r1_shared_purpose_seeds", "plant", "[seed, HISTORICAL_GENERATOR, stream, split, index]",
    "[seed, HISTORICAL_GENERATOR, split, index]", "plant.PlantCases.test_10_6_555_generated_fact_sets_and_purpose_seed_disjoint")
add("r1_question_identity_unbound", "analysis", 'for field in ("questions", "question_ids")',
    'for field in ("questions",)', "analysis.ComparativeCases.test_6_6_freeze_rejects_outcome_selected_inventory_and_seed")
add("r1_answer_prose_charged", "kstar",
    "if self.answer_cost_floor.returned_context or self.answer_cost_floor.structure:", "if False:",
    "kstar.KStarCases.test_6_4_prose_cannot_charge_context_or_structure")
add("r1_range_merges_ignored", "kstar", "if merged and start <= merged[-1][1]:", "if False:",
    "kstar.KStarCases.test_6_4_overlapping_and_adjacent_ranges_do_not_overcharge")
add("r1_missing_nested_build_hash", "qualification",
    "any(not _text(key) or not _hash(value) for key, value in record[\"build_hashes\"].items())",
    "False", "qualification.QualificationCases.test_6_5_rejects_nested_empty_and_incomplete_freeze")
add("r1_witness_journal_omits_start", "kstar",
    'sink(number, "started", started)', "pass",
    "kstar.KStarCases.test_6_4_witness_adapter_errors_preserve_started_and_finished_attempts")
add("r1_retry_after_interruption", "qualification", 'f"{number:08}.input.json").open("xb")',
    'f"{number:08}.input.json").open("wb")',
    "qualification.QualificationCases.test_10_6_interrupted_attempt_cannot_accept_replacement_input")
add("r1_input_digest_recorded_after_evaluation", "qualification",
    'write(self.root / f"{number:08}.receipt.json", receipt)', "pass",
    "qualification.QualificationCases.test_10_6_interrupted_attempt_cannot_accept_replacement_input")
add("r1_bench_shares_answer_word", "plant",
    'text, lang = next(((text, lang) for text, lang in candidates if (lang == "zh") == prefer_zh), candidates[0])',
    'text, lang = next(((text, lang) for text, lang in candidates if (lang == "zh") == prefer_zh), candidates[0])\n        text += " " + fact["value"]',
    "plant.PlantCases.test_6_10_structured_bench_targets_and_language")
add("r1_only_first_root_protected", "isolation", "for private in protected):", "for private in protected[:1]):",
    "plant.IsolationCases.test_6_3_process_boundary_all_three_roles")
add("r1_audit_duplicates_transcripts", "plant", 'items.append({"episode": public["episode"],',
    'items.append({"episode": public,', "plant.PlantCases.test_6_3_human_audit_self_contained_and_void")


add("r2_locator_only_in_dialogue", "plant",
    'text=text + note + f" ({issue})",', 'text=text + f" ({issue})",',
    "plant.PlantCases.test_6_6_all_parts_have_captured_distinct_day_locators")
add("r2_approval_always_last", "plant", "randomizer.shuffle(phases)", "pass",
    "plant.PlantCases.test_6_6_draft_stages_share_clauses_and_approval_is_not_always_last")
add("r2_one_kind_for_all_competitors", "plant", "randomizer.choice(CLAUSES[kind][loc])",
    'randomizer.choice(CLAUSES["decision"][loc])',
    "plant.PlantCases.test_6_6_draft_stages_share_clauses_and_approval_is_not_always_last")
add("r2_parts_collapsed", "diagnostics",
    'for part, expected in zip(question["parts"], key["parts"], strict=True):',
    'for part, expected in zip(question["parts"][:1], key["parts"][:1], strict=True):',
    "plant.PlantCases.test_6_6_heuristics_score_parts_and_stratify_forms")
add("r2_absence_near_miss_omitted", "plant", 'if phase in {"old", "proposal"}:',
    'if phase == "old":', "plant.PlantCases.test_6_6_all_parts_have_captured_distinct_day_locators")
add("r2_absence_repeated_field", "plant", "randomizer.sample(range(len(ABSENT_FIELDS)), width)",
    "[0] * width", "plant.PlantCases.test_6_6_all_parts_have_captured_distinct_day_locators")
add("r2_compare_label_qualifying", "analysis",
    'return {"status": status, "result_kind": "qualification" if qualifying else "development",',
    'return {"status": status, "result_kind": "qualification",',
    "analysis.ComparativeCases.test_6_6_comparison_registration_and_result_slot")
add("r2_roster_can_be_curated", "qualification",
    'or len(source["episodes"]) != len(all_generated)\n            or [row["reference"]["episode"] for row in source["episodes"]] !=\n            [row["episode"] for row in all_generated]',
    'or len(source["episodes"]) < 100',
    "analysis.ComparativeCases.test_6_6_comparison_registration_and_result_slot")
add("r2_reused_question_identity", "qualification", 'or question_ids.intersection(ids.values())',
    "or False", "analysis.ComparativeCases.test_6_6_comparison_registration_and_result_slot")
add("r2_replace_preregistered_results", "qualification",
    'write(Path(root) / "results.json", {"registration_digest": registration_digest, "episodes": episodes})',
    '(Path(root) / "results.json").write_bytes(canonical({"registration_digest": registration_digest, "episodes": episodes}))',
    "analysis.ComparativeCases.test_6_6_comparison_registration_and_result_slot")
add("r2_correction_recall_mislabeled", "plant", '"update_and_correction": ("correction", "recall")',
    '"update_and_correction": ("correction", "mutating_command")',
    "plant.PlantCases.test_10_6_commands_only_for_qualification_with_private_live_target")
add("r2_short_seed_accepted", "plant", "or seed.bit_length() < 128", "",
    "plant.PlantCases.test_6_3_short_master_seeds_refused_and_scopes_exclusive")
add("r2_fact_scopes_shared", "plant", '"scope_key": public_id', '"scope_key": "shared"',
    "plant.PlantCases.test_6_3_short_master_seeds_refused_and_scopes_exclusive")
add("r2_whole_record_cost_ignored", "kstar", "total += min(separate, self.full_record_tokens[record])",
    "total += separate", "kstar.KStarCases.test_6_4_whole_record_may_be_cheaper_than_disjoint_slices")

add("r3_development_generate_demands_held_out_minimum", "__main__",
    'if type(held_out) is not int or held_out not in (0, 200):',
    'if type(held_out) is not int or held_out != 200:',
    "plant.IsolationCases.test_6_6_comparative_generate_defaults_to_development")
add("r3_unqualified_pass_label", "analysis", 'status = "pass" if qualifying else "development_pass"', 'status = "pass"',
    "analysis.ComparativeCases.test_6_6_positive_negative_and_null")
add("r3_paraphrase_compared_to_span_only", "plant",
    'content_words(by_event[fact["span"]["event"]]["arguments"]["text"])',
    'content_words(fact["statement"])',
    "plant.PlantCases.test_6_10_bench_paraphrases_disjoint_from_whole_target")


add("r4_stake_peeks_at_current_unit", "analysis", "delta = total / i - mu0",
    "delta = (total + x) / (i + 1) - mu0",
    "analysis.ComparativeCases.test_10_8_fraction_trajectory_against_direct_product")
add("r4_variance_uses_earlier_mean", "analysis", "variation += (x - total / (i + 1))**2",
    "variation += (x - (total - x) / i)**2",
    "analysis.ComparativeCases.test_10_8_fraction_trajectory_against_direct_product")
add("r4_only_terminal_capital", "analysis", "maximum >= threshold + LOG_GUARD",
    "log_k >= threshold + LOG_GUARD", "analysis.ComparativeCases.test_10_8_attempt_levels_and_both_reject")
add("r4_both_directions_shown", "analysis", 'if below["rejected"] == above["rejected"]:',
    'if not below["rejected"] and not above["rejected"]:',
    "analysis.ComparativeCases.test_10_8_attempt_levels_and_both_reject")
add("r4_drop_log_guard", "analysis", "maximum >= threshold + LOG_GUARD", "maximum >= threshold",
    "analysis.ComparativeCases.test_10_8_precision_guard")
add("r4_result_order_overrides_draw", "analysis", "for key, frozen_episode in roster.items():",
    "for key in by_id:\n        frozen_episode = roster[key]",
    "analysis.ComparativeCases.test_6_6_input_rows_follow_registration_draw_order")
add("r4_category_minimum_ignored", "analysis", 'elif expected < minimum or result["n"] != expected:',
    'elif result["n"] != expected:',
    "analysis.ComparativeCases.test_6_6_category_minimum_applies_even_to_perfect_differences")
add("r4_category_margin_five_points", "analysis", "Fraction(1, 5), category=category",
    "Fraction(1, 20), category=category",
    "analysis.ComparativeCases.test_6_6_five_and_twenty_point_regression_limits")
add("r4_attempt_reuses_cohort", "qualification",
    'if seen.intersection(identities["episodes"]) or origins.intersection(map(tuple, identities["origins"])):',
    "if False:", "analysis.ComparativeCases.test_6_5_paired_lineage_rejects_previously_exposed_unit")
add("r4_bench_level_restarts", "analysis",
    'alpha = Fraction(str(settings["attempt_level"]))',
    "alpha = Fraction(1, 40)", "analysis.BenchCases.test_6_10_bench_uses_unit_recall_and_one_attempt_level")
add("r4_bench_absence_averaged_as_zero", "analysis", "if n:\n                pair = Fraction(a, n), Fraction(b, n)",
    "if True:\n                pair = Fraction(a, n or 1), Fraction(b, n or 1)",
    "analysis.BenchCases.test_6_10_bench_uses_unit_recall_and_one_attempt_level")
add("r4_corpus_draw_depends_on_population_size", "plant",
    'draw = rng(private_seed, "independent episode draw")',
    'draw = rng(private_seed, ["independent episode draw", count])',
    "plant.PlantCases.test_6_6_study_independent_draws_shared_phrase_bank_and_budget")
add("r4_one_shared_phrase", "plant", 'wrapper = field_random.choice(bank).format(record=source)',
    'wrapper = bank[0].format(record=source)',
    "plant.PlantCases.test_6_6_study_independent_draws_shared_phrase_bank_and_budget")
add("r4_short_subject_context", "plant", "math.ceil(2 * context_budget / divisor)",
    "math.ceil(context_budget / divisor)",
    "plant.PlantCases.test_6_6_study_independent_draws_shared_phrase_bank_and_budget")
add("r4_shortcut_inclusive_ceiling", "diagnostics", "100 * correct > SHORTCUT_CEILING * n",
    "100 * correct >= SHORTCUT_CEILING * n",
    "plant.PlantCases.test_6_6_shortcut_rules_cell_size_exemption_and_strict_ceiling")
add("r4_shortcut_small_cells_decide", "diagnostics", "n >= SHORTCUT_CELL_MINIMUM and not exempt",
    "n > 0 and not exempt", "plant.PlantCases.test_6_6_shortcut_rules_cell_size_exemption_and_strict_ceiling")
add("r4_shortcut_absence_exemption_spreads", "diagnostics",
    'name == "always_absent" and category == ABSENCE', 'category == ABSENCE',
    "plant.PlantCases.test_6_6_shortcut_rules_cell_size_exemption_and_strict_ceiling")
add("r4_shortcut_budget_resets_per_part", "diagnostics",
    'if event["id"] in released or event["tokens"] <= remaining',
    'if event["id"] in released or event["tokens"] <= budget',
    "plant.PlantCases.test_6_6_shortcut_whole_questions_share_one_budget")


add("r4_heldout_seed_can_change", "__main__", 'plan["generator_seeds"]["held_out"] != packet["seed"]',
    "False", "analysis.ComparativeCases.test_6_5_held_out_cli_rejects_seed_changes_before_generation")
add("r4_bad_validation_passes", "analysis", '"passes": upper <= float(alpha)',
    '"passes": True', "analysis.ComparativeCases.test_6_6_condition_validation_counts_all_rejections")
add("r4_planning_only_primary", "analysis", 'sample["status"] == "development_pass"',
    'sample["primary"]["outcome"] == "shown"', "analysis.ComparativeCases.test_6_6_planning_uses_the_whole_development_rule")


add("r5_prepare_skips_prerequisites", "qualification", "    _freeze_prerequisites(record)",
    "    pass", "analysis.ComparativeCases.test_6_5_prerequisite_files_bind_digest_and_pass_identity")
add("r5_skip_prerequisite_file_digests", "qualification",
    'if hashlib.sha256(raw).hexdigest() != entry["sha256"].lower():', "if False:",
    "analysis.ComparativeCases.test_6_5_prerequisite_files_bind_digest_and_pass_identity")
add("r5_failed_prerequisite_accepted", "qualification",
    'or result.get("passes") is not True', "",
    "analysis.ComparativeCases.test_6_5_prerequisite_files_bind_digest_and_pass_identity")
add("r5_prerequisite_method_unbound", "qualification", 'or result.get("method") != METHOD', "",
    "analysis.ComparativeCases.test_6_5_prerequisite_files_bind_digest_and_pass_identity")
add("r5_prerequisite_generator_unbound", "qualification",
    'or result.get("generator") != record["generator_versions"]["f-plant"]', "",
    "analysis.ComparativeCases.test_6_5_prerequisite_files_bind_digest_and_pass_identity")
add("r5_prerequisite_level_unbound", "qualification",
    'or result.get("alpha") != [alpha.numerator, alpha.denominator]', "",
    "analysis.ComparativeCases.test_6_5_prerequisite_files_bind_digest_and_pass_identity")
add("r5_foreign_held_out_roster_accepted", "qualification",
    'if digest(roster) != digest(expected):', "if False:",
    "analysis.ComparativeCases.test_6_5_reproduce_held_out_roster_from_pinned_draw")
add("r5_retained_assessment_trusted", "analysis", "    has_retained = assessment.exists()",
    "    has_retained = assessment.exists()\n    if has_retained:\n        return read(assessment)",
    "analysis.ComparativeCases.test_6_5_recompute_existing_assessment_and_reject_forgery")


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
