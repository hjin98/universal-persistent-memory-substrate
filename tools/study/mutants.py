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
add("resize_attempt", "qualification", 'if not roster.keys() <= observed.keys():',
    "if False:", "qualification.QualificationCases.test_10_6_incomplete_packet_does_not_claim_the_attempt")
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
add("r1_retry_after_interruption", "qualification", '            if input_path.exists():\n'
    '                raise ValueError("attempt already received an input")',
    '            input_path.unlink(missing_ok=True)',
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
    'write(Path(root) / "results.json", packet)\n    return {"registration_digest": registration_digest, "rows_digest"',
    '(Path(root) / "results.json").write_bytes(canonical(packet))\n    return {"registration_digest": registration_digest, "rows_digest"',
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
    "plant.PlantCases.test_6_6_shortcut_rules_cell_size_exemptions_and_strict_ceiling")
add("r4_shortcut_small_cells_decide", "diagnostics", "n >= SHORTCUT_CELL_MINIMUM and not exempt",
    "n > 0 and not exempt", "plant.PlantCases.test_6_6_shortcut_rules_cell_size_exemptions_and_strict_ceiling")
add("r4_shortcut_absence_exemption_spreads", "diagnostics",
    "exempt = category == ABSENCE", 'exempt = category == ABSENCE or name == "always_absent"',
    "plant.PlantCases.test_6_6_shortcut_rules_cell_size_exemptions_and_strict_ceiling")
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
    '            if (result.get("passes") is not True', '            if (False',
    "analysis.ComparativeCases.test_6_5_prerequisite_files_bind_digest_and_pass_identity")
add("r5_prerequisite_method_unbound", "qualification", '                    or result.get("method") != METHOD\n', "",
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


# Evidence 1.90 §6.6 and §7 (S90).
def s90(name, module, before, after, test):
    add("s90_" + name, module, before, after, test)


_FIELDS = "plant.PlantCases.test_6_6_every_category_draws_its_fields_from_one_list_whatever_the_answer"
_ABSENT = "plant.PlantCases.test_6_6_absence_is_always_absent_and_the_rest_with_probability_30_percent"
_PHRASES = "plant.PlantCases.test_6_6_every_phrase_of_a_question_is_captured_and_in_the_transcript"
_STUDY = "plant.PlantCases.test_6_6_study_independent_draws_shared_phrase_bank_and_budget"
_CELLS = "plant.PlantCases.test_6_6_shortcut_rules_cell_size_exemptions_and_strict_ceiling"
_SCORES = "plant.PlantCases.test_6_6_shortcut_counts_right_values_and_scores_answering_programs_on_present_questions"
_DRAWS = "plant.PlantCases.test_6_6_shortcut_check_draws_its_own_episodes_until_the_counts_suffice"
_PREREQUISITES = "analysis.ComparativeCases.test_6_5_prerequisite_files_bind_digest_and_pass_identity"
s90("absent_fields_differ", "plant", "field = COLUMNS[fact[\"column\"]][loc]",
    "field = COLUMNS[1 if missing else fact[\"column\"]][loc]", _FIELDS)
s90("category_has_its_own_field", "plant", "field = COLUMNS[fact[\"column\"]][loc]",
    "field = COLUMNS[0 if category == \"team_coordination\" else fact[\"column\"]][loc]", _FIELDS)
s90("absent_column_is_filled", "plant", "column = columns[i] ^ int(i in missing)", "column = columns[i]", _FIELDS)
s90("absence_has_its_own_facts", "plant", "if study and ABSENCE in categories:", "if False:", _FIELDS)
s90("absence_question_may_be_present", "plant",
    "if category == ABSENCE or draw.randrange(100) < ABSENT_PERCENT}", "if draw.randrange(100) < ABSENT_PERCENT}", _ABSENT)
s90("absent_share_half", "plant", "ABSENT_PERCENT = 30", "ABSENT_PERCENT = 50", _ABSENT)
s90("absent_share_ten_percent", "plant", "ABSENT_PERCENT = 30", "ABSENT_PERCENT = 10", _ABSENT)
s90("absence_drawn_per_episode", "plant",
    "absent = {category for category in group\n                          if category == ABSENCE or draw.randrange(100) < ABSENT_PERCENT}",
    "low = draw.randrange(100) < ABSENT_PERCENT\n                absent = {category for category in group if category == ABSENCE or low}",
    _ABSENT)
s90("entries_not_captured", "plant", "a {FIRST_ENTRY[0]}, a trial record and a {VALID_ENTRY[0]}.", "several entries.",
    _PHRASES)
s90("question_word_points_at_the_answer", "phrasebank", "the accepted update", "the valid update", _PHRASES)
s90("follow_up_names_no_subject", "plant", "names, locator_loc, j)", "None, locator_loc, j)", _STUDY)
s90("answering_program_exempt_nowhere", "diagnostics", "exempt = category == ABSENCE",
    "exempt = category == ABSENCE and name == \"always_absent\"", _CELLS)
s90("answering_programs_scored_on_absent", "diagnostics",
    "if key[\"verdict\"] == \"absent\" and name != \"always_absent\":", "if False:", _SCORES)
s90("always_absent_only_on_absent", "diagnostics",
    "if key[\"verdict\"] == \"absent\" and name != \"always_absent\":",
    "if (key[\"verdict\"] == \"absent\") != (name == \"always_absent\"):", _SCORES)
s90("citation_decides", "diagnostics",
    "parts = [observed[\"value\"] == (None if expected[\"value\"] is None else str(expected[\"value\"]).casefold())",
    "parts = [observed[\"value\"] == (None if expected[\"value\"] is None else str(expected[\"value\"]).casefold())"
    " and (not expected[\"bundles\"] or observed[\"citation\"] == expected[\"bundles\"][0][0][\"event\"])", _SCORES)
s90("one_step_only", "diagnostics", "if all(cell[\"decides\"] or cell[\"exempt\"] for cell in cells):", "if True:", _DRAWS)
s90("score_ends_the_drawing", "diagnostics", "if all(cell[\"decides\"] or cell[\"exempt\"] for cell in cells):",
    "if all(cell[\"decides\"] or cell[\"exempt\"] for cell in cells) or any(cell[\"over_ceiling\"] for cell in cells):",
    _DRAWS)
s90("steps_share_a_seed", "diagnostics", "seeds.append(seed + step)", "seeds.append(seed)", _DRAWS)
s90("half_steps", "diagnostics", "SHORTCUT_STEP = 100", "SHORTCUT_STEP = 50", _DRAWS)
s90("draw_not_kept", "diagnostics", "        draw_sink(step + 1, pairs)\n", "", _DRAWS)
s90("study_seed_reused", "qualification", "set(result[\"seeds\"]) & set(record[\"generator_seeds\"].values())", "False",
    _PREREQUISITES)
s90("old_texts_bound", "qualification", "(\"0.86\", \"1.90\", \"0.61\")", "(\"0.77\", \"1.79\", \"0.61\")",
    "analysis.ComparativeCases.test_6_5_the_texts_in_force_are_bound")
s90("supplementary_generator_eligible", "qualification", "(\"f-plant/3\", \"f-plant/4\", \"f-plant/5\")",
    "(\"f-plant/4\", \"f-plant/5\")", "analysis.ComparativeCases.test_6_5_current_generator_refused_for_qualification")
s90("absence_floor_returns", "analysis", "elif complete and all(",
    "elif complete and (not qualifying or all(10 * panel[\"absent_questions\"] >= panel[\"population\"]\n"
    "                                            for panel in category_reports.values())) and all(",
    "analysis.ComparativeCases.test_6_6_absent_shares_are_reported_and_do_not_decide")
s90("unchecked_protection_refused", "records", "\"declared_only\", \"none\", \"unknown\"}", "\"declared_only\", \"none\"}",
    "qualification.EvidenceCases.test_7_protection_that_could_not_be_checked_is_recorded_unclaimed")

p102_validation = "analysis.ComparativeCases.test_6_5_prerequisite_files_bind_digest_and_pass_identity"
p102_boundary = "analysis.ComparativeCases.test_6_6_boundary_gate_checks_draw_counts_and_exact_upper_bound"
p102_seeds = "analysis.ComparativeCases.test_6_6_planning_and_scoring_refuse_wrong_repetition_inventory"
p102_bench = "analysis.BenchCases.test_6_10_bench_refuses_unfrozen_kind_and_incomplete_observations"
add("p102_repeat_write", "reports", '    unique_index(writes, lambda row: row.get("write"), "declaration write")\n', "",
    "reports.DeclarationCases.test_6_7_duplicate_declarations_refused_before_draw")
add("p102_repeat_mention", "reports", '        unique_index(mentions, lambda row: row.get("id"), "mention within declaration write")',
    "        pass",
    "reports.DeclarationCases.test_6_7_duplicate_declarations_refused_before_draw")
add("p102_repeat_sample", "reports", '    _check_declaration_identities(sample["items"])\n', "",
    "reports.DeclarationCases.test_6_7_duplicate_sampled_declarations_refused_in_report")
add("p102_unpaired_context", "reports", ' if coverage[key[0]]["eligible"]]', "]",
    "reports.ContextCases.test_10_7_only_complete_frozen_rosters_enter_comparison")
add("p102_single_atom", "analysis", "        if not valid:\n", "        if False:\n",
    "analysis.ComparativeCases.test_6_6_boundary_shapes_are_checked_before_sampling")
add("p102_reused_boundary_population", "analysis", "        if identity in seen:\n", "        if False:\n",
    "analysis.ComparativeCases.test_6_6_boundary_shapes_are_checked_before_sampling")
add("p102_missing_condition", "qualification", "if conditions.keys() != plan.keys() or plan.keys() != observed.keys():",
    "if conditions.keys() != plan.keys():", p102_validation)
add("p102_wrong_validation_size", "qualification", 'or sorted(row["unit_count"] for row in reports) != sorted(sizes)',
    "or False", p102_validation)
add("p102_short_validation", "qualification", "len(items) < 20000", "len(items) < 19999", p102_boundary)
add("p102_omit_validation_label", "qualification", 'or result.get("condition") != condition', "or False", p102_boundary)
add("p102_empty_disposition", "qualification", '    if (result.get("kind") != name',
    '    if not result:\n        return\n    if (result.get("kind") != name', p102_validation)
add("p102_old_profile", "qualification", '("0.86", "1.90", "0.61")', '("0.86", "1.90", "0.60")',
    "analysis.ComparativeCases.test_6_5_the_texts_in_force_are_bound")
add("p102_profile_without_authority", "qualification", 'or record.get("profile_authority") != PROFILE_AUTHORITY',
    "or False", "analysis.ComparativeCases.test_6_5_the_texts_in_force_are_bound")
add("p102_unfrozen_bench_kind", "qualification", 'or query.get("kind") not in BENCH_QUERY_KINDS', "or False", p102_bench)
add("p102_drop_bench_kind_check", "analysis", 'if query.get("kind") != frozen["kind"]:', "if False:", p102_bench)
add("p102_drop_absence_type_check", "analysis", 'type(observation.get("exact_group_empty")) is not bool',
    '"exact_group_empty" not in observation', p102_bench)
add("p102_ignore_false_exact_matches", "analysis", 'exact = sum(not query[config]["exact_group_empty"] for query in absent)',
    "exact = 0", "analysis.BenchCases.test_6_10_bench_reports_absence_kind_and_component_denominators")
add("p102_skips_are_measurements", "analysis", "values = [value for value in samples if value is not None]",
    "values = [0 if value is None else value for value in samples]",
    "analysis.BenchCases.test_6_10_bench_reports_absence_kind_and_component_denominators")
add("p102_incumbent_latency_ignored", "analysis", 'all(panel["passes"] for panel in latency_status.values())',
    'latency_status["challenger"]["passes"]',
    "analysis.BenchCases.test_6_10_bench_enforces_latency_for_both_configurations")
add("p102_scorer_accepts_wrong_seeds", "analysis", "    check_answer_seeds(answer_seeds)\n", "", p102_seeds)
add("p102_planner_accepts_wrong_seeds", "analysis", '    check_answer_seeds(settings["answer_seeds"])\n', "", p102_seeds)
add("p102_changed_plan_roster", "analysis", ' or [digest(draw["roster"]) for draw in draws] != cohort_inventory[str(_fraction(scenario["advantage"]))]',
    "", "analysis.ComparativeCases.test_6_6_planning_refuses_changed_cohort_before_scoring")

r2_judge = "reports.JudgeCases.test_6_6_judge_identity_reconciles_sample_and_references"
r2_coordination = "reports.CoordinationCases.test_6_9_episode_and_within_episode_identities"
r2_kstar = "kstar.KStarCases.test_6_4_review_identities_and_first_judgments_are_bound"
r2_key = "plant.PlantCases.test_6_6_answer_and_part_identity_control_key_order"
r2_push = "reports.ContextCases.test_10_7_unknown_first_stream_reserves_push_for_first_task"
r2_shortcut = "plant.PlantCases.test_6_6_shortcut_replays_retained_draws_and_reconciles_cells"
r2_retrieval = "reports.RetrievalCases.test_6_8_statement_counts_require_the_released_inventory"
r2_audit = "plant.PlantCases.test_6_3_audit_rejects_a_repeated_episode_and_an_omitted_item"
r2_packet = "analysis.CalibrationCases.test_packets_refuse_duplicate_json_fields_and_paired_units"
add("p102r2_duplicate_judge_draw", "reports", '    unique_index(questions, lambda row: row.get("item"), "judge item")\n',
    "", r2_judge)
add("p102r2_duplicate_judge_report", "reports",
    '    unique_index(sampled, lambda row: row.get("item"), "sampled judge item")\n', "", r2_judge)
add("p102r2_unused_judge_reference", "reports",
    'if refs.keys() != {(row["item"], part) for row in sampled for part in row["model_scores"]}:', "if False:", r2_judge)
add("p102r2_repeated_coordination_episode", "reports",
    'for episode in unique_index(episodes, lambda row: row.get("episode"), "coordination episode").values():',
    "for episode in episodes:", r2_coordination)
add("p102r2_repeated_coordination_act", "reports",
    'unique_index(episode["reference"], lambda row: row.get("id"), "reference act")',
    '{row["id"]: row for row in episode["reference"]}', r2_coordination)
add("p102r2_repeated_kstar_case", "kstar", '    unique_index(rows, lambda row: row.get("request"), "kstar request")\n',
    "", r2_kstar)
add("p102r2_repeated_kstar_review", "kstar",
    'reviews = unique_index(rows, lambda row: row.get("request"), "kstar review")',
    'reviews = {row["request"]: row for row in rows}', r2_kstar)
add("p102r2_changed_kstar_first_review", "kstar",
    'if any(row["first"]["value"] != expected[row["request"]]["kstar"] for row in assessed):', "if False:", r2_kstar)
add("p102r2_repeated_cost_pair", "analysis",
    'for row in unique_index(rows, lambda row: row.get("pair"), "development cost pair").values():',
    "for row in rows:", "analysis.CalibrationCases.test_7_2_duplicate_cost_pair_does_not_enable_fit")
add("p102r2_repeated_development_request", "qualification",
    'for row in unique_index(rows, lambda row: row.get("request"), "development request").values():',
    "for row in rows:", "qualification.QualificationCases.test_6_2_development_request_cannot_be_counted_twice")
add("p102r2_positional_question_key", "plant", "    for identity, question in public.items():\n        key = private[identity]",
    "    for question, key in zip(public.values(), answers, strict=True):", r2_key)
add("p102r2_positional_part_key", "plant", "[answer_parts[part] for part in parts]", "list(answer_parts.values())", r2_key)
add("p102r2_charge_push_to_later_task", "reports",
    'if session["push"] is not None and any(item["release"] == session["push"]["release"] for item in release):',
    "if False:", r2_push)
add("p102r2_unknown_first_task_looks_measured", "reports", 'total, model_total = "unknown", "unknown"',
    "total, model_total = 0, 0", r2_push)
add("p102r2_skip_shortcut_packet_replay", "qualification",
    '            verify_shortcut_report(result, Path(entry["path"]).parent / "draws",\n'
    '                                   tokenizer_path=record["reference_tokenizer_path"])\n', "",
    p102_validation)
add("p102r2_trust_shortcut_cells", "diagnostics", '"population_digest": digest(episode_digests), "cells": cells, "items": items,\n'
    '               "passes":', '"population_digest": digest(episode_digests), "cells": result["cells"], "items": items,\n'
    '               "passes":', r2_shortcut)
add("p102r2_unbound_shortcut_order", "diagnostics",
    'or oracle["seed"] != plant.study_episode_seed(seed, "shortcut_check", "development", index)', "or False", r2_shortcut)
add("p102r2_shadow_json_field", "records", "if len(fields) != len(pairs):", "if False:", r2_packet)
add("p102r2_repeated_paired_unit", "analysis",
    'for identity, left, right in unique_index(pairs, lambda row: row[0], "paired unit").values():',
    "for identity, left, right in pairs:", r2_packet)
add("p102r2_repeat_retrieval_statement", "reports",
    'statements_by_id = unique_index(answer["statements"], lambda row: row.get("id"), "retrieval statement")',
    'statements_by_id = {row["id"]: row for row in answer["statements"]}', r2_retrieval)
add("p102r2_missing_retrieval_statement", "reports",
    '                raise ValueError("support judgments differ from the released statements")',
    "                statement_ids = {identity: None for identity in statement_ids if identity in statements_by_id}",
    r2_retrieval)
add("p102r2_duplicate_retrieval_episode", "reports",
    '    unique_index(episodes, lambda row: row.get("episode"), "retrieval episode")\n', "",
    "reports.RetrievalCases.test_6_8_retrieval_frame_rejects_duplicate_episodes_and_questions")
add("p102r2_missing_audit_item", "plant", "reviewed.keys() != expected.keys()", "False", r2_audit)
add("p102r2_unbound_human_audit", "qualification", 'or canonical(audit) != canonical(audit_result(result["sheet"]))',
    "or False", p102_validation)
add("p102r2_dilute_resource_percentile", "qualification", 'groups.setdefault((row["request"] in counted,',
    "groups.setdefault((True,", "qualification.QualificationCases.test_10_6_extra_requests_cannot_dilute_roster_resource_percentile")
add("p102r2_duplicate_boundary_draw", "qualification",
    'if any(row["indices"] != draw for row, draw in zip(items, draws, strict=True)):', "if False:", p102_boundary)
add("p102r2_ratio_denominator_all_pairs", "analysis", 'results[measure + "_ratio_n"] = len(ratios)',
    'results[measure + "_ratio_n"] = len(samples)', "analysis.CalibrationCases.test_7_2_interval_uses_and_reports_ratio_denominators")
add("p102r2_repeated_witness_bundle", "kstar", 'len(set(map(frozenset, bundles))) != len(bundles)',
    "False", "kstar.KStarCases.test_6_4_repeated_bundle_and_construction_cannot_add_a_retry")
add("p102r2_retry_same_construction", "kstar", "if identity in seen:", "if False:",
    "kstar.KStarCases.test_6_4_repeated_bundle_and_construction_cannot_add_a_retry")
add("p102r2_unchecked_capture_order", "diagnostics", "        _capture_pairs(public)\n", "",
    "plant.PlantCases.test_6_6_shortcut_rejects_reordered_capture_stream")
add("p102r2_shadow_leak_check_question", "isolation",
    '    questions = unique_index([*public.get("questions", []), *public.get("commands", [])],\n'
    '                             lambda row: row.get("id"), "public leak-check question")',
    '    questions = {row["id"]: row for row in [*public.get("questions", []), *public.get("commands", [])]}',
    "plant.IsolationCases.test_6_3_leak_check_cannot_shadow_a_question")

r3_bench = "analysis.BenchCases.test_6_10_bench_keeps_refusals_and_admits_only_complete_results"
r3_comparison = "analysis.ComparativeCases.test_6_6_comparison_submission_keeps_incomplete_packet_and_slot_free"
r3_coordination = "reports.CoordinationCases.test_6_9_coordination_census_names_gaps_and_withholds_partial_rates"
r3_context = "reports.ContextCases.test_10_7_extra_only_condition_and_median_denominator"
add("rp102_bench_unchecked_slot", "qualification",
    "            _bench_packet(record[\"settings\"], packet, require_complete=True)", "            pass", r3_bench)
add("rp102_comparison_unchecked_slot", "qualification",
    '            _comparison_rows(episodes, record["settings"], qualifying=use == "qualification", require_complete=True)',
    "            pass", r3_comparison)
add("rp102_rate_claims_before_validation", "qualification",
    "                assessment = self._evaluate(plan, rows)\n                canonical(assessment)",
    "                write_bytes(input_path, raw)\n                assessment = self._evaluate(plan, rows)\n"
    "                canonical(assessment)",
    "qualification.QualificationCases.test_10_6_incomplete_packet_does_not_claim_the_attempt")
add("rp102_allocate_before_encoding", "records",
    '    write_bytes(path, canonical(value) + b"\\n")',
    '    with Path(path).open("xb") as stream:\n        stream.write(canonical(value) + b"\\n")',
    "qualification.QualificationCases.test_6_5_invalid_slot_records_leave_names_free")
add("rp102_freeze_claims_malformed_bench", "qualification",
    '    identity = digest(registration)\n    root.mkdir(mode=0o700)\n    write(root / "registration.json", registration)',
    '    root.mkdir(mode=0o700)\n    identity = digest(registration)\n    write(root / "registration.json", registration)',
    "qualification.QualificationCases.test_6_5_invalid_slot_records_leave_names_free")
add("rp102_corpus_claims_before_validation", "plant",
    "    separate(public_dir, questions_dir)\n    available,",
    "    separate(public_dir, questions_dir)\n    public_dir.mkdir(mode=0o700)\n    available,",
    "plant.PlantCases.test_6_3_bad_corpus_packet_leaves_all_store_names_free")
add("rp102_partial_coordination_rate", "reports", '"capture_rate": captured / n if n and complete else None',
    '"capture_rate": captured / n if n else None', r3_coordination)
add("rp102_unplanned_coordination_omitted", "reports", '"unplanned_episodes": extra',
    '"unplanned_episodes": []', r3_coordination)
add("rp102_blame_challenger_for_incumbent_latency", "analysis", 'f"{config}_latency_limit" for config, panel',
    '"challenger_latency_limit" for config, panel', "analysis.BenchCases.test_6_10_bench_enforces_latency_for_both_configurations")
add("rp102_median_planned_count_is_known", "reports", '"planned": planned,',
    '"planned": len(known),', r3_context)
add("rp102_overall_size_changed", "qualification", "(margin != Fraction(1, 5) and sizes != [200])",
    "False", p102_validation)
add("rp102_rejection_flag_unbound", "qualification", 'or row["rejected"] != (row["max_log_k"] >= threshold)',
    "", p102_boundary)
add("rp102_upper_bound_ignored", "qualification", "or upper > float(alpha) or",
    "or", p102_boundary)
add("rp102_incomplete_planning_counts", "analysis", 'if not all(sample["complete"] for sample in samples):',
    "if False:", "analysis.ComparativeCases.test_6_6_planning_does_not_count_a_cohort_with_a_missing_run")
add("rp102_extra_only_context_included", "reports", '"eligible": condition in conditions and not (missing or extra)',
    '"eligible": condition in conditions and not missing', r3_context)
add("rp102_p90_reported_as_p95", "analysis", '"p95": float(np.quantile(values, 0.95)) if values else None,',
    '"p95": float(np.quantile(values, 0.90)) if values else None,', "analysis.BenchCases.test_6_10_components_report_p95_of_varied_measurements")
add("rp102_shortcut_stops_too_early", "diagnostics", "!= (number == len(paths))",
    "and (number != len(paths))", "plant.PlantCases.test_6_6_shortcut_replays_retained_draws_and_reconciles_cells")
add("rp102_audit_allows_missing_language", "plant", 'raise ValueError("audit is missing required language or class coverage")',
    "pass", "plant.PlantCases.test_6_3_audit_result_needs_all_languages_even_with_complete_remaining_items")
add("rp102_two_atom_mixed_support", "analysis", "len(values) >= 3 and -1 < min(values)",
    "len(values) >= 2 and -1 < min(values)", "analysis.ComparativeCases.test_6_6_boundary_shapes_are_checked_before_sampling")

r4_comparison = "analysis.ComparativeCases.test_6_6_final_incomplete_comparison_is_retained_without_a_partial_test"
r4_bench = "analysis.BenchCases.test_6_10_final_incomplete_bench_spends_the_attempt_and_roster"
r4_rate = "qualification.QualificationCases.test_10_6_final_incomplete_rate_assessment_allows_fresh_attempt_only"
add("rp102r4_complete_can_be_declared_incomplete", "analysis", "    if not missing:\n"
    '        raise ValueError("a complete submission cannot be finalized as incomplete")',
    "    if False:\n        pass", r4_comparison)
add("rp102r4_blank_closeout_reason", "analysis", "if not isinstance(reason, str) or not reason.strip():",
    "if not isinstance(reason, str):", r4_comparison)
add("rp102r4_ignore_invalid_retained_repetition", "analysis", '        for run in runs:\n'
    '            if set(run["outcomes"]) != set(questions):',
    '        for run in runs if set(used) == set(answer_seeds) else []:\n'
    '            if set(run["outcomes"]) != set(questions):', r4_comparison)
add("rp102r4_one_seed_per_system", "analysis", 'for seed in gap.get("seeds_missing", [])])',
    'for seed in gap.get("seeds_missing", [])[:1]])', r4_comparison)
add("rp102r4_nonapplicable_baseline_counts_as_missing", "analysis",
    'for seed in gap.get("seeds_missing", [])])', 'for seed in gap.get("seeds_missing", [None])])', r4_comparison)
add("rp102r4_compare_final_closeout_as_partial", "analysis",
    'if "final_incomplete_reason" in results or "missing_results" in results:', "if False:", r4_comparison)
add("rp102r4_bench_final_closeout_as_partial", "analysis",
    'if "final_incomplete_reason" in result_slot or "missing_results" in result_slot:', "if False:", r4_bench)
add("rp102r4_trust_claimed_missing_inventory", "analysis", 'if digest(packet.get("missing_results")) != digest(missing):',
    "if False:", r4_bench)
add("rp102r4_reuse_missing_bench_origin", "qualification",
    '        origins.update(map(tuple, previous["identities"]["origins"]))\n        history.append',
    '        if not assessment.get("final_incomplete_reason"):\n'
    '            origins.update(map(tuple, previous["identities"]["origins"]))\n        history.append', r4_bench)
add("rp102r4_rate_closeout_claims_failure", "qualification", 'return {**incomplete, "status": "inconclusive"',
    'return {**incomplete, "status": "fail"', r4_rate)
add("rp102r4_rate_loses_missing_input_inventory", "qualification",
    'raw = canonical({**packet, "missing_results": assessment["missing_results"]})',
    'raw = canonical({**packet, "missing_results": []})', r4_rate)
add("rp102r4_reuse_missing_rate_episode", "qualification",
    '            seen_episodes.update(previous["identities"]["episodes"])\n'
    '            seen_origins.update(map(tuple, previous["identities"]["origins"]))',
    '            if previous["attempt"] < 1:\n'
    '                seen_episodes.update(previous["identities"]["episodes"])\n'
    '                seen_origins.update(map(tuple, previous["identities"]["origins"]))', r4_rate)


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
             "SSDP 7.2.1 · synthetic implementation evidence.",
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
