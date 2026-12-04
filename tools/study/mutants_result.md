# Study machinery mutation controls

GPT-6.2 Sol (OpenAI) · SSDP 7.2.1 · synthetic implementation evidence.
Each mutant runs in a fresh process. Only an assertion failure kills a mutant.
No product witness, model, judge, human adjudication, or study ran.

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
| resample_count | `tests.test_study_analysis.ComparativeCases.test_6_6_bca_acceleration_and_resampling_recipe` | pass | killed |
| no_acceleration | `tests.test_study_analysis.ComparativeCases.test_6_6_bca_acceleration_and_resampling_recipe` | pass | killed |
| constant_interval_missing | `tests.test_study_analysis.ComparativeCases.test_6_6_degenerate_differences` | pass | killed |
| touching_zero_passes | `tests.test_study_analysis.ComparativeCases.test_6_6_gate_interval_touching_zero` | pass | killed |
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
| r1_regression_margin_ten_points | `tests.test_study_analysis.ComparativeCases.test_6_6_five_point_regression_limit` | pass | killed |
| r1_category_minimum_one | `tests.test_study_analysis.ComparativeCases.test_6_6_category_minimum_applies_to_degenerate_interval` | pass | killed |
| r1_some_tied_baseline_enough | `tests.test_study_analysis.ComparativeCases.test_6_6_full_baseline_ties_use_totals_and_all_bounds` | pass | killed |
| r1_missing_episodes_ignored | `tests.test_study_analysis.ComparativeCases.test_6_6_missing_frozen_episode_prevents_pass` | pass | killed |
| r1_full_b2_ignored | `tests.test_study_analysis.ComparativeCases.test_6_6_fully_applicable_b2_can_block` | pass | killed |
| r1_abstained_scores_success | `tests.test_study_analysis.ComparativeCases.test_6_6_abstained_is_not_correct_abstention` | pass | killed |
| r1_development_rows_allowed | `tests.test_study_analysis.ComparativeCases.test_6_6_development_rows_rejected` | pass | killed |
| r1_unequal_question_weights | `tests.test_study_analysis.ComparativeCases.test_6_6_equal_weight_across_questions_in_an_episode` | pass | killed |
| r1_resource_cap_ignored | `tests.test_study_qualification.QualificationCases.test_10_6_engine_and_token_caps_both_gate` | pass | killed |
| r1_schedule_exceeds_five_percent | `tests.test_study_qualification.QualificationCases.test_10_6_explicit_schedule_cannot_spend_above_five_percent` | pass | killed |
| r1_owner_change_without_reason | `tests.test_study_qualification.QualificationCases.test_10_6_changed_limit_needs_owner_reason` | pass | killed |
| r1_witness_c_cap_ignored | `tests.test_study_kstar.KStarCases.test_6_4_witness_must_obey_returned_context_cap` | pass | killed |
| r1_released_spans_unchecked | `tests.test_study_kstar.KStarCases.test_6_4_witness_must_release_evidence` | pass | killed |
| r1_facts_always_direct | `tests.test_study_plant.PlantCases.test_6_6_planted_role_and_value_vary` | pass | killed |
| r1_facts_always_first_value | `tests.test_study_plant.PlantCases.test_6_6_planted_role_and_value_vary` | pass | killed |
| r1_partial_b2_hides_full_regression | `tests.test_study_analysis.ComparativeCases.test_6_6_partial_b2_cannot_hide_full_b1_regression` | pass | killed |
| r1_strict_bias_ties | `tests.test_study_analysis.ComparativeCases.test_6_6_bca_acceleration_and_resampling_recipe` | pass | killed |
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

**108/108 killed.** 77/77 targeted controls passed.

## Files under test

- `2395f00ec341daa42717123d52ba05715099acf061f4e828449a15e662a8af95` `tools/study/__main__.py`
- `fbc8083927ccdd248625209a62a031815474691701372e1246421159a95e3e9e` `tools/study/analysis.py`
- `b48783bfa570f6e4d6797d095590943497d0e845cb87ad850cabc01e7dd46ef1` `tools/study/diagnostics.py`
- `dd323995b2b73a5b43d025985026ed50e41a9c48cb5f77f3681076590d7bb6a3` `tools/study/isolation.py`
- `498bcc025333f3cb7d9dcb37ac4a76a608981394682f56752946361572539a2b` `tools/study/kstar.py`
- `84ab36414861bbe1abe12c9ffb786119ba23ae7b3159c6b98fb0888455828d2e` `tools/study/mutants.py`
- `83d3393b55de94be8d8879180a51df649f181f4b2f23c87fa0166b98377a0690` `tools/study/plant.py`
- `cf8cb677ac95a176bef95b4ca8e76a6d60ac127bcadd4efa76dce78893912eee` `tools/study/qualification.py`
- `0040db1491422cbca14f8dc59cf301efc066647d20d1576905d2b04f6b65b8e7` `tools/study/records.py`
- `59d7fa864e6df46c7bbe2e09a36044efb8f873543ecece54ef59dff1c935917e` `tools/study/reports.py`
- `9c3d4fa9b52ddbfa9525714cc056c22521927da8eb4a4702ef47b2dcbbaad772` `tests/test_study_analysis.py`
- `e395f89f1d26d55b2a6aeb092c468d4dcebd272958f04fb57190c01964d74034` `tests/test_study_kstar.py`
- `da419ec332bf40ea6545ff997c159509ff7abfe38596da83f6899a1924a15314` `tests/test_study_plant.py`
- `7b6ed81fef8a85807034211c5a81f4650d73d1e8cd39771d6e72c9c5ad6c68ba` `tests/test_study_qualification.py`
- `7a5422d4fb78fcb06153e911b2c8fad8e0dff540dfe67d85d9db873f794b0574` `tests/test_study_reports.py`
