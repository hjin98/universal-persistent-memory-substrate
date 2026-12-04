# Study machinery mutation controls

GPT-6.2 Sol (OpenAI) · SSDP 7.2.1 · synthetic implementation evidence.

Round five ran one full sweep and then reran the mutant cases affected by empty verdict strata.
The original sweep and focused results, with their source digests, are retained in
`.dev/wip/s16c1/r5/mutants-full.md` and `.dev/wip/s16c1/r5/mutants-focused.md`.
The focused run replaces only its corresponding rows below.

| Mutant | Behavioral case | Control | Mutant |
| --- | --- | --- | --- |
| category_floor | `tests.test_study_plant.PlantCases.test_6_1_category_coverage_and_split` | pass | killed |
| language_weights | `tests.test_study_plant.PlantCases.test_6_6_seeded_draws_and_nine_fact_kinds` | pass | killed |
| day_bounds | `tests.test_study_plant.PlantCases.test_6_6_seeded_draws_and_nine_fact_kinds` | pass | killed |
| fact_count_bounds | `tests.test_study_plant.PlantCases.test_6_6_seeded_draws_and_nine_fact_kinds` | pass | killed |
| missing_fact_kind | `tests.test_study_plant.PlantCases.test_6_6_seeded_draws_and_nine_fact_kinds` | pass | killed |
| missing_distractor | `tests.test_study_plant.PlantCases.test_6_6_seeded_draws_and_nine_fact_kinds` | pass | killed |
| question_omitted | `tests.test_study_plant.PlantCases.test_6_6_seeded_draws_and_nine_fact_kinds` | pass | killed |
| rounded_down_absence | `tests.test_study_plant.PlantCases.test_6_6_seeded_draws_and_nine_fact_kinds` | pass | killed |
| raw_turn_capture | `tests.test_study_plant.PlantCases.test_6_6_products_match_capture_and_distractors` | pass | killed |
| surface_answer_marker | `tests.test_study_plant.PlantCases.test_6_6_products_match_capture_and_distractors` | pass | killed |
| shared_episode_seed | `tests.test_study_plant.PlantCases.test_6_1_category_coverage_and_split` | pass | killed |
| hash_order | `tests.test_study_plant.PlantCases.test_6_3_process_and_hash_seed_stability` | pass | killed |
| bench_structured_share | `tests.test_study_plant.PlantCases.test_6_10_structured_bench_targets_and_language` | pass | killed |
| bench_evidence_offsets | `tests.test_study_plant.PlantCases.test_6_10_structured_bench_targets_and_language` | pass | killed |
| omit_confirmed_acts | `tests.test_study_plant.PlantCases.test_6_9_coordination_acts_are_confirmed_actions` | pass | killed |
| correction_requires_capture_uuid | `tests.test_study_plant.PlantCases.test_6_6_transcript_support_lifecycle_order_and_multi_session_questions` | pass | killed |
| foils_use_different_subject | `tests.test_study_plant.PlantCases.test_6_6_products_match_capture_and_distractors` | pass | killed |
| audit_failure_ignored | `tests.test_study_plant.PlantCases.test_6_3_human_audit_self_contained_and_void` | pass | killed |
| publish_leaky_episode | `tests.test_study_plant.IsolationCases.test_6_3_verbatim_key_excludes_episode` | pass | killed |
| encoded_key_missed | `tests.test_study_plant.IsolationCases.test_6_3_encoded_key` | pass | killed |
| split_key_missed | `tests.test_study_plant.IsolationCases.test_6_3_split_key` | pass | killed |
| legitimate_fact_voided | `tests.test_study_plant.IsolationCases.test_6_3_legitimate_fact_is_not_leak` | pass | killed |
| input_digest_omitted | `tests.test_study_plant.IsolationCases.test_6_3_generator_command_retains_private_run_manifest` | pass | killed |
| nested_oracle | `tests.test_study_plant.IsolationCases.test_6_3_store_nesting_refused` | pass | killed |
| oracle_read_access | `tests.test_study_plant.IsolationCases.test_6_3_process_boundary_all_three_roles` | pass | killed |
| telemetry_override_omitted | `tests.test_study_plant.IsolationCases.test_6_3_process_boundary_all_three_roles` | pass | killed |
| summed_shared_spans | `tests.test_study_kstar.KStarCases.test_6_4_seven_parts_share_100_token_fragment` | pass | killed |
| first_bundle_only | `tests.test_study_kstar.KStarCases.test_6_4_alternative_bundle_costs` | pass | killed |
| broad_before_exact | `tests.test_study_kstar.KStarCases.test_6_4_fast_exact_before_slow_broad` | pass | killed |
| engine_failure_counted_as_proof | `tests.test_study_kstar.KStarCases.test_6_4_failed_larger_witness_is_unknown` | pass | killed |
| incomplete_inventory_counted_as_proof | `tests.test_study_kstar.KStarCases.test_6_4_incomplete_inventory_cannot_prove_infeasibility` | pass | killed |
| task_structure_missing | `tests.test_study_kstar.KStarCases.test_6_4_joint_structure_charge` | pass | killed |
| witness_set_unchecked | `tests.test_study_kstar.KStarCases.test_6_4_grounded_witness_required` | pass | killed |
| witness_budget_unchecked | `tests.test_study_kstar.KStarCases.test_6_4_measured_token_budget_rejects_floor_feasible_witness` | pass | killed |
| bad_integer_bound | `tests.test_study_kstar.KStarCases.test_6_4_all_integer_candidates_against_independent_enumeration` | pass | killed |
| tokenizer_undercount | `tests.test_study_kstar.KStarCases.test_6_4_profile_tokenizer_identity_and_exact_counts` | pass | killed |
| only_single_span_inventory | `tests.test_study_kstar.KStarCases.test_6_4_inventory_checks_nonplanted_joint_bundles` | pass | killed |
| stratum_dropped | `tests.test_study_kstar.KStarCases.test_6_4_stratified_second_adjudicator_and_visible_resolution` | pass | killed |
| unrecorded_disagreement | `tests.test_study_reports.JudgeCases.test_6_6_adjudicators_and_resolution_are_required` | pass | killed |
| ignore_best_baseline_regression | `tests.test_study_analysis.ComparativeCases.test_6_6_baseline_only_best_not_primary_baseline` | pass | killed |
| missing_repetition_allowed | `tests.test_study_analysis.ComparativeCases.test_6_6_missing_repetition_blocks_pass` | pass | killed |
| mandatory_invariant_ignored | `tests.test_study_analysis.ComparativeCases.test_6_6_mandatory_invariant_blocks_pass` | pass | killed |
| any_part_suffices | `tests.test_study_analysis.ComparativeCases.test_6_6_pairing_uses_episode_and_all_parts` | pass | killed |
| plugin_point_estimate | `tests.test_study_analysis.ExactBoundsCases.test_10_6_exact_tail_independent_decimal_summation` | pass | killed |
| wrong_tail_level | `tests.test_study_analysis.ExactBoundsCases.test_10_6_d2_size_table_all_entries` | pass | killed |
| cost_fit_too_early | `tests.test_study_analysis.CalibrationCases.test_7_2_pair_minimums_and_measured_to_predicted_ratios` | pass | killed |
| cost_interval_too_early | `tests.test_study_analysis.CalibrationCases.test_7_2_pair_minimums_and_measured_to_predicted_ratios` | pass | killed |
| missing_freeze_field | `tests.test_study_qualification.QualificationCases.test_6_5_refuses_each_missing_freeze_field` | pass | killed |
| lineage_level_restarts | `tests.test_study_qualification.QualificationCases.test_6_2_joint_all_or_nothing_and_alpha_continues` | pass | killed |
| any_requirement_passes | `tests.test_study_qualification.QualificationCases.test_10_6_joint_bound_failure_despite_passing_point_estimate` | pass | killed |
| drop_known_error_when_unknown | `tests.test_study_qualification.QualificationCases.test_10_6_unknown_keeps_known_error_and_excludes_only_conditional` | pass | killed |
| include_unknown_in_conditional_rate | `tests.test_study_qualification.QualificationCases.test_10_6_unknown_keeps_known_error_and_excludes_only_conditional` | pass | killed |
| heldout_reuse | `tests.test_study_qualification.QualificationCases.test_10_6_enrollment_requires_fresh_independent_fixed_roster` | pass | killed |
| resize_attempt | `tests.test_study_qualification.QualificationCases.test_10_6_incomplete_attempt_retained_and_cannot_be_extended` | pass | killed |
| wrong_target_check_omitted | `tests.test_study_qualification.QualificationCases.test_10_6_single_wrong_target_blocks_joint_attempt` | pass | killed |
| unknown_context_passes | `tests.test_study_qualification.QualificationCases.test_10_7_context_unknown_does_not_pass_exceedance_bound` | pass | killed |
| declared_target_seen | `tests.test_study_reports.DeclarationCases.test_6_7_sample_references_blinded_and_ambiguous_denominator` | pass | killed |
| ambiguous_in_wrong_denominator | `tests.test_study_reports.DeclarationCases.test_6_7_sample_references_blinded_and_ambiguous_denominator` | pass | killed |
| omit_consequential_sample | `tests.test_study_reports.JudgeCases.test_6_6_forced_and_stratified_human_judge_sample` | pass | killed |
| ignore_judge_limit | `tests.test_study_reports.JudgeCases.test_6_6_forced_and_stratified_human_judge_sample` | pass | killed |
| plan_fidelity_uses_product_matches | `tests.test_study_reports.RetrievalCases.test_6_8_fidelity_recall_and_supported_answer_are_separate` | pass | killed |
| ignore_similarity_group | `tests.test_study_reports.RetrievalCases.test_6_8_fidelity_recall_and_supported_answer_are_separate` | pass | killed |
| average_in_uncited | `tests.test_study_reports.RetrievalCases.test_6_8_fidelity_recall_and_supported_answer_are_separate` | pass | killed |
| incomplete_relevance_inventory | `tests.test_study_reports.RetrievalCases.test_6_8_exhaustive_reference_and_measurement_stage_required` | pass | killed |
| wrong_retrieval_stage | `tests.test_study_reports.RetrievalCases.test_6_8_exhaustive_reference_and_measurement_stage_required` | pass | killed |
| wrong_value_counted_captured | `tests.test_study_reports.CoordinationCases.test_6_9_capture_confusion_and_spurious_have_correct_denominator` | pass | killed |
| coordination_many_to_one | `tests.test_study_reports.CoordinationCases.test_6_9_one_to_one_links` | pass | killed |
| ignore_coordination_resolution | `tests.test_study_reports.CoordinationCases.test_6_9_second_review_changes_census_visibly` | pass | killed |
| no_control_envelope_cost | `tests.test_study_reports.ContextCases.test_10_7_release_with_envelope_and_first_task_push_and_separate_setup` | pass | killed |
| no_setup_push_attribution | `tests.test_study_reports.ContextCases.test_10_7_release_with_envelope_and_first_task_push_and_separate_setup` | pass | killed |
| unknown_events_as_zero | `tests.test_study_reports.ContextCases.test_10_7_release_with_envelope_and_first_task_push_and_separate_setup` | pass | killed |
| charge_setup_per_task | `tests.test_study_reports.ContextCases.test_10_7_release_with_envelope_and_first_task_push_and_separate_setup` | pass | killed |
| surviving_mutant_gate_ignored | `tests.test_study_qualification.EvidenceCases.test_7_gap_when_mutant_survives_failpoint_misses_or_case_does_not_run` | pass | killed |
| missed_failpoint_gate_ignored | `tests.test_study_qualification.EvidenceCases.test_7_gap_when_mutant_survives_failpoint_misses_or_case_does_not_run` | pass | killed |
| unexecuted_case_gate_ignored | `tests.test_study_qualification.EvidenceCases.test_7_gap_when_mutant_survives_failpoint_misses_or_case_does_not_run` | pass | killed |
| r1_regression_margin_ten_points | `tests.test_study_analysis.ComparativeCases.test_6_6_five_and_twenty_point_regression_limits` | pass | killed |
| r1_category_minimum_one | `tests.test_study_analysis.ComparativeCases.test_6_6_category_minimum_applies_even_to_perfect_differences` | pass | killed |
| r1_missing_episodes_ignored | `tests.test_study_analysis.ComparativeCases.test_6_6_missing_frozen_episode_prevents_pass` | pass | killed |
| r1_full_b2_ignored | `tests.test_study_analysis.ComparativeCases.test_6_6_fully_applicable_b2_can_block` | pass | killed |
| r1_abstained_scores_success | `tests.test_study_analysis.ComparativeCases.test_6_6_abstained_is_not_correct_abstention` | pass | killed |
| r2_held_out_rows_allowed | `tests.test_study_analysis.ComparativeCases.test_6_6_held_out_rows_rejected` | pass | killed |
| r1_unequal_question_weights | `tests.test_study_analysis.ComparativeCases.test_6_6_equal_weight_across_questions_in_an_episode` | pass | killed |
| r1_resource_cap_ignored | `tests.test_study_qualification.QualificationCases.test_10_6_engine_and_token_caps_both_gate` | pass | killed |
| r1_schedule_exceeds_five_percent | `tests.test_study_qualification.QualificationCases.test_10_6_explicit_schedule_cannot_spend_above_five_percent` | pass | killed |
| r1_owner_change_without_reason | `tests.test_study_qualification.QualificationCases.test_10_6_changed_limit_needs_owner_reason` | pass | killed |
| r1_witness_c_cap_ignored | `tests.test_study_kstar.KStarCases.test_6_4_witness_must_obey_returned_context_cap` | pass | killed |
| r1_released_spans_unchecked | `tests.test_study_kstar.KStarCases.test_6_4_witness_must_release_evidence` | pass | killed |
| r1_facts_always_direct | `tests.test_study_plant.PlantCases.test_6_6_planted_role_and_value_vary` | pass | killed |
| r1_facts_always_first_value | `tests.test_study_plant.PlantCases.test_6_6_planted_role_and_value_vary` | pass | killed |
| r1_partial_b2_hides_full_regression | `tests.test_study_analysis.ComparativeCases.test_6_6_partial_b2_cannot_hide_full_b1_regression` | pass | killed |
| r1_absence_category_mostly_present | `tests.test_study_plant.PlantCases.test_6_6_seeded_draws_and_nine_fact_kinds` | pass | killed |
| r1_shared_purpose_seeds | `tests.test_study_plant.PlantCases.test_10_6_555_generated_fact_sets_and_purpose_seed_disjoint` | pass | killed |
| r1_question_identity_unbound | `tests.test_study_analysis.ComparativeCases.test_6_6_freeze_rejects_outcome_selected_inventory_and_seed` | pass | killed |
| r1_answer_prose_charged | `tests.test_study_kstar.KStarCases.test_6_4_prose_cannot_charge_context_or_structure` | pass | killed |
| r1_range_merges_ignored | `tests.test_study_kstar.KStarCases.test_6_4_overlapping_and_adjacent_ranges_do_not_overcharge` | pass | killed |
| r1_missing_nested_build_hash | `tests.test_study_qualification.QualificationCases.test_6_5_rejects_nested_empty_and_incomplete_freeze` | pass | killed |
| r1_witness_journal_omits_start | `tests.test_study_kstar.KStarCases.test_6_4_witness_adapter_errors_preserve_started_and_finished_attempts` | pass | killed |
| r1_retry_after_interruption | `tests.test_study_qualification.QualificationCases.test_10_6_interrupted_attempt_cannot_accept_replacement_input` | pass | killed |
| r1_input_digest_recorded_after_evaluation | `tests.test_study_qualification.QualificationCases.test_10_6_interrupted_attempt_cannot_accept_replacement_input` | pass | killed |
| r1_bench_shares_answer_word | `tests.test_study_plant.PlantCases.test_6_10_structured_bench_targets_and_language` | pass | killed |
| r1_only_first_root_protected | `tests.test_study_plant.IsolationCases.test_6_3_process_boundary_all_three_roles` | pass | killed |
| r1_audit_duplicates_transcripts | `tests.test_study_plant.PlantCases.test_6_3_human_audit_self_contained_and_void` | pass | killed |
| r2_locator_only_in_dialogue | `tests.test_study_plant.PlantCases.test_6_6_all_parts_have_captured_distinct_day_locators` | pass | killed |
| r2_approval_always_last | `tests.test_study_plant.PlantCases.test_6_6_draft_stages_share_clauses_and_approval_is_not_always_last` | pass | killed |
| r2_one_kind_for_all_competitors | `tests.test_study_plant.PlantCases.test_6_6_draft_stages_share_clauses_and_approval_is_not_always_last` | pass | killed |
| r2_parts_collapsed | `tests.test_study_plant.PlantCases.test_6_6_heuristics_score_parts_and_stratify_forms` | pass | killed |
| r2_absence_near_miss_omitted | `tests.test_study_plant.PlantCases.test_6_6_all_parts_have_captured_distinct_day_locators` | pass | killed |
| r2_absence_repeated_field | `tests.test_study_plant.PlantCases.test_6_6_all_parts_have_captured_distinct_day_locators` | pass | killed |
| r2_compare_label_qualifying | `tests.test_study_analysis.ComparativeCases.test_6_6_comparison_registration_and_result_slot` | pass | killed |
| r2_roster_can_be_curated | `tests.test_study_analysis.ComparativeCases.test_6_6_comparison_registration_and_result_slot` | pass | killed |
| r2_reused_question_identity | `tests.test_study_analysis.ComparativeCases.test_6_6_comparison_registration_and_result_slot` | pass | killed |
| r2_replace_preregistered_results | `tests.test_study_analysis.ComparativeCases.test_6_6_comparison_registration_and_result_slot` | pass | killed |
| r2_correction_recall_mislabeled | `tests.test_study_plant.PlantCases.test_10_6_commands_only_for_qualification_with_private_live_target` | pass | killed |
| r2_short_seed_accepted | `tests.test_study_plant.PlantCases.test_6_3_short_master_seeds_refused_and_scopes_exclusive` | pass | killed |
| r2_fact_scopes_shared | `tests.test_study_plant.PlantCases.test_6_3_short_master_seeds_refused_and_scopes_exclusive` | pass | killed |
| r2_whole_record_cost_ignored | `tests.test_study_kstar.KStarCases.test_6_4_whole_record_may_be_cheaper_than_disjoint_slices` | pass | killed |
| r3_development_generate_demands_held_out_minimum | `tests.test_study_plant.IsolationCases.test_6_6_comparative_generate_defaults_to_development` | pass | killed |
| r3_unqualified_pass_label | `tests.test_study_analysis.ComparativeCases.test_6_6_positive_negative_and_null` | pass | killed |
| r3_paraphrase_compared_to_span_only | `tests.test_study_plant.PlantCases.test_6_10_bench_paraphrases_disjoint_from_whole_target` | pass | killed |
| r4_stake_peeks_at_current_unit | `tests.test_study_analysis.ComparativeCases.test_10_8_fraction_trajectory_against_direct_product` | pass | killed |
| r4_variance_uses_earlier_mean | `tests.test_study_analysis.ComparativeCases.test_10_8_fraction_trajectory_against_direct_product` | pass | killed |
| r4_only_terminal_capital | `tests.test_study_analysis.ComparativeCases.test_10_8_attempt_levels_and_both_reject` | pass | killed |
| r4_both_directions_shown | `tests.test_study_analysis.ComparativeCases.test_10_8_attempt_levels_and_both_reject` | pass | killed |
| r4_drop_log_guard | `tests.test_study_analysis.ComparativeCases.test_10_8_precision_guard` | pass | killed |
| r4_result_order_overrides_draw | `tests.test_study_analysis.ComparativeCases.test_6_6_input_rows_follow_registration_draw_order` | pass | killed |
| r4_category_minimum_ignored | `tests.test_study_analysis.ComparativeCases.test_6_6_category_minimum_applies_even_to_perfect_differences` | pass | killed |
| r4_category_margin_five_points | `tests.test_study_analysis.ComparativeCases.test_6_6_five_and_twenty_point_regression_limits` | pass | killed |
| r4_attempt_reuses_cohort | `tests.test_study_analysis.ComparativeCases.test_6_5_paired_lineage_rejects_previously_exposed_unit` | pass | killed |
| r4_bench_level_restarts | `tests.test_study_analysis.BenchCases.test_6_10_bench_uses_unit_recall_and_one_attempt_level` | pass | killed |
| r4_bench_absence_averaged_as_zero | `tests.test_study_analysis.BenchCases.test_6_10_bench_uses_unit_recall_and_one_attempt_level` | pass | killed |
| r4_corpus_draw_depends_on_population_size | `tests.test_study_plant.PlantCases.test_6_6_study_independent_draws_shared_phrase_bank_and_budget` | pass | killed |
| r4_one_shared_phrase | `tests.test_study_plant.PlantCases.test_6_6_study_independent_draws_shared_phrase_bank_and_budget` | pass | killed |
| r4_short_subject_context | `tests.test_study_plant.PlantCases.test_6_6_study_independent_draws_shared_phrase_bank_and_budget` | pass | killed |
| r4_shortcut_inclusive_ceiling | `tests.test_study_plant.PlantCases.test_6_6_shortcut_rules_cell_size_exemption_and_strict_ceiling` | pass | killed |
| r4_shortcut_small_cells_decide | `tests.test_study_plant.PlantCases.test_6_6_shortcut_rules_cell_size_exemption_and_strict_ceiling` | pass | killed |
| r4_shortcut_absence_exemption_spreads | `tests.test_study_plant.PlantCases.test_6_6_shortcut_rules_cell_size_exemption_and_strict_ceiling` | pass | killed |
| r4_shortcut_budget_resets_per_part | `tests.test_study_plant.PlantCases.test_6_6_shortcut_whole_questions_share_one_budget` | pass | killed |
| r4_heldout_seed_can_change | `tests.test_study_analysis.ComparativeCases.test_6_5_held_out_cli_rejects_seed_changes_before_generation` | pass | killed |
| r4_bad_validation_passes | `tests.test_study_analysis.ComparativeCases.test_6_6_condition_validation_counts_all_rejections` | pass | killed |
| r4_planning_only_primary | `tests.test_study_analysis.ComparativeCases.test_6_6_planning_uses_the_whole_development_rule` | pass | killed |
| r5_prepare_skips_prerequisites | `tests.test_study_analysis.ComparativeCases.test_6_5_prerequisite_files_bind_digest_and_pass_identity` | pass | killed |
| r5_skip_prerequisite_file_digests | `tests.test_study_analysis.ComparativeCases.test_6_5_prerequisite_files_bind_digest_and_pass_identity` | pass | killed |
| r5_failed_prerequisite_accepted | `tests.test_study_analysis.ComparativeCases.test_6_5_prerequisite_files_bind_digest_and_pass_identity` | pass | killed |
| r5_prerequisite_method_unbound | `tests.test_study_analysis.ComparativeCases.test_6_5_prerequisite_files_bind_digest_and_pass_identity` | pass | killed |
| r5_prerequisite_generator_unbound | `tests.test_study_analysis.ComparativeCases.test_6_5_prerequisite_files_bind_digest_and_pass_identity` | pass | killed |
| r5_prerequisite_level_unbound | `tests.test_study_analysis.ComparativeCases.test_6_5_prerequisite_files_bind_digest_and_pass_identity` | pass | killed |
| r5_foreign_held_out_roster_accepted | `tests.test_study_analysis.ComparativeCases.test_6_5_reproduce_held_out_roster_from_pinned_draw` | pass | killed |
| r5_retained_assessment_trusted | `tests.test_study_analysis.ComparativeCases.test_6_5_recompute_existing_assessment_and_reject_forgery` | pass | killed |

**148/148 killed.** 98/98 distinct targeted controls passed.

## Files after the focused repair

- `6eeb563cc62a11673f118d6e6f5cf5b8df42baefe3782cf863609d78902ecfc0` `tools/study/__main__.py`
- `d9c54bbe498ff2a80fffcb4362a79567fc04b3f601bd6abf65a09134fb3f2ec1` `tools/study/analysis.py`
- `f2f439d13bb22fa0192c65b1247412de8e4004b68fc3c960e06f69756621aabe` `tools/study/diagnostics.py`
- `69f029374a79e3cda815ae915e0323109f3499fd67adcab0ca690b799b2c3a73` `tools/study/isolation.py`
- `7cf328ef9e7e770b47fe6f545248960718abf97115c9fa02a596d4be0e2d649c` `tools/study/kstar.py`
- `882049fc9ac1d1a28b2d00d7d36f1b5c505e39f18cdfcb4a340f90969e88131e` `tools/study/mutants.py`
- `cd28263a61908e31bab136de4c51537f013c4e5fff1f980fedb687be38d65c4f` `tools/study/phrasebank.py`
- `c043f7a2d035042dece751a168aaa227ecf810f15ae0881db707ed8455cad2d7` `tools/study/plant.py`
- `09a949f3b045b23766debbac08637a3cc47c27f8cffe9101dd9826d3162519bc` `tools/study/qualification.py`
- `907543f91fb4964b3ea765cc8c63d566904fbb81b7db8ca571a3bcca8f316dfe` `tools/study/records.py`
- `59d7fa864e6df46c7bbe2e09a36044efb8f873543ecece54ef59dff1c935917e` `tools/study/reports.py`
- `7cb594b9a8b255044ed93e7edbb66c678be88d08944f9cb51e35bbed4ab798c1` `tests/test_study_analysis.py`
- `0af671d07b70e1fee83146fd92cc8da08d1ebc684362089feb2ae2e7ac69b866` `tests/test_study_kstar.py`
- `3984f997f1614d451176a85976e00ca93ea9e68ae658f77e5436724817556754` `tests/test_study_plant.py`
- `f7dd550d4bf436dd90fa777871bb6d933017063c5eed4426786b58f809187d5f` `tests/test_study_qualification.py`
- `7a5422d4fb78fcb06153e911b2c8fad8e0dff540dfe67d85d9db873f794b0574` `tests/test_study_reports.py`
