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
| omit_distractor_acts | `tests.test_study_plant.PlantCases.test_6_9_acts_include_other_workstreams` | pass | killed |
| correction_targets_latest_note | `tests.test_study_plant.PlantCases.test_6_6_lifecycle_sources_and_same_label_scope_foils` | pass | killed |
| scope_foils_use_different_labels | `tests.test_study_plant.PlantCases.test_6_6_lifecycle_sources_and_same_label_scope_foils` | pass | killed |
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
| degenerate_interval_passable | `tests.test_study_analysis.ComparativeCases.test_6_6_degenerate_differences` | pass | killed |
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

**79/79 killed.** 55/55 targeted controls passed.

## Files under test

- `ffc074d892c07aa4c985e8f343e60f27a697af73c0ef11942150b0b029477ad2` `tools/study/__main__.py`
- `680ec60a077447c13dad1be4a2bc40e8b3b03d3fd32a50c94bfc17be15a50255` `tools/study/analysis.py`
- `25a6a227fcbf779ea568fbf0ef5ee993f9e4973bda26a7b8520e4aea11d00cb5` `tools/study/isolation.py`
- `acf474237a0ad3f904af7a5c1eec90bfbe5844e622cc15fd6840ab7679bb29c2` `tools/study/kstar.py`
- `62434560cb6fda3de76cc050c5c34ac9b7e050f8e43ecf829c5f6611fa715b3d` `tools/study/mutants.py`
- `e1db150ef26722d4c626f9b940681a552787162e5e175175a85d074b365bb759` `tools/study/plant.py`
- `6f3295ac4259b16dc3da2898a0106daf108369d4d27f7cda8ba827bf7decdfed` `tools/study/qualification.py`
- `125637f5911ad31fb83a2700c31027f353e9aa8ea84cf165f933c073bbdb32f3` `tools/study/records.py`
- `59d7fa864e6df46c7bbe2e09a36044efb8f873543ecece54ef59dff1c935917e` `tools/study/reports.py`
- `3fe10cd5d9971dcde26907a728c919cbfcbedcd12653873d370a217beaaffefd` `tests/test_study_analysis.py`
- `7f7dc756693b051724d132a3eeeddff3ec9dabed45881a701f9d49a54e1c7c7d` `tests/test_study_kstar.py`
- `8178a2c4b89647e4509a277c7dbc96372ebefe843755d2c4f613a75b7643ce12` `tests/test_study_plant.py`
- `caf20e79d7810c3d6231d38f4cd752b6b9456310deed34f8c23f7c9a3f2dd009` `tests/test_study_qualification.py`
- `7a5422d4fb78fcb06153e911b2c8fad8e0dff540dfe67d85d9db873f794b0574` `tests/test_study_reports.py`
