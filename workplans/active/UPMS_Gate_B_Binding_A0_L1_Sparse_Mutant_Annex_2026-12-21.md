# UPMS Gate B · Mutant tables for the binding of A0, L1 and the sparse rule

21 December 2026 · SSDP 7.2.1 · Compiled by Claude (Opus 5.6) from the round logs, without a new run. Annex to `UPMS_Owner_Binding_Gate_B_Rounds_A0_L1_Sparse_2026-12-21.md`. It answers finding B-9 of the Gemini review of round A0.

"Killed" means that a test failed under the edit. The unmutated control passed in each set.

| Set | Code it ran on | Result |
|---|---|---|
| §1, round A0 | Round A0 at `1c382bd` (A0-R2) | 93 of 93 killed |
| §2, sparse rule | `5e0ee46` (R3) | 33 of 33 killed, 4 controls passed |
| Layout round L1 | `f60dc11` | 38 edits by the reviewer, in the L1 R2 recheck. Those no selected test noticed are its F-L1c-03. |

Limits: the A0 set was not repeated after layout round L1, the sparse rule and the repairs B-2 and B-5. The edits for B-2 and B-5 are in the runs of `aef1190` and not repeated here. An earlier A0 set of 40 edits at `cc6ec3f` left eight survivors at first; each was closed by a new test. The later set in §1 follows the first repairs.

Source logs (SHA-256): A0 `775411b3d1100bd4011d1f7a38e1689d02cc1e742d6ce0eb7c604842abbf73ac`; sparse `7ad83944bb3b21225093970687eb09920ceb93ef1860da783f030f639bea4222`.

## 1. Round A0

| Mutant | Result | Tests that failed |
|---|---|---|
| control (unmutated) | passed ran=32 |  |
| route_guard | killed ran=26 | test_A5_unenrolled_init_refuses_scratch_before_its_first_directory test_U0_entry_that_vanishes_during_the_scan_does_not_hide_the_next test_U0_every_unenrolled_operand_and_placement_refuses test_U0_given_path_with_two_leading_slashes_is_the_same_path test_U0_host_without_slots_needs_no_mount_table test_U0_links_and_mounts_inside_the_directories_are_operands test_U0_names_held_on_scratch_refuse_when_they_resolve_outside test_U0_only_the_mount_on_the_slot_names_the_allocation_device test_U0_path_only_entry_classifies_the_pgdata_of_its_data_directory test_U0_rename_during_a_reading_is_read_again test_U0_scratch_device_is_known_under_both_names_of_a_linked_mount_root test_U0_scratch_device_mounted_away_from_its_slot_refuses test_U0_serving_stop_logs_the_refusal_reason_and_no_path test_U0_slot_is_reserved_under_both_names_of_a_linked_mount_root test_U0_unenrolled_daemon_endpoint_on_scratch_precedes_its_first_creation test_U0_unenrolled_restore_refuses_before_locks_sweeps_and_work test_U0_unreadable_scratch_mapping_is_not_an_absent_one test_U0_unresolved_relation_refuses_only_beside_a_mounted_allocation |
| route_guard_on_enrolled_host | killed ran=26 | test_U0_enrolled_host_keeps_its_verdicts_for_scratch_operands |
| given_path_only | killed ran=26 | test_A5_unenrolled_init_refuses_scratch_before_its_first_directory test_U0_every_unenrolled_operand_and_placement_refuses |
| resolved_path_only | killed ran=26 | test_A5_unenrolled_init_refuses_scratch_before_its_first_directory test_U0_every_unenrolled_operand_and_placement_refuses test_U0_given_path_with_two_leading_slashes_is_the_same_path test_U0_names_held_on_scratch_refuse_when_they_resolve_outside test_U0_slot_is_reserved_under_both_names_of_a_linked_mount_root |
| given_path_not_normalized | killed ran=26 | test_U0_names_held_on_scratch_refuse_when_they_resolve_outside |
| slot_name_only | killed ran=26 | test_U0_scratch_device_is_known_under_both_names_of_a_linked_mount_root test_U0_slot_is_reserved_under_both_names_of_a_linked_mount_root |
| slot_resolved_only | killed ran=26 | test_U0_slot_is_reserved_under_both_names_of_a_linked_mount_root |
| parent_not_classified | killed ran=26 | test_U0_names_held_on_scratch_refuse_when_they_resolve_outside |
| target_not_classified | killed ran=32 | test_U0_a_target_repointed_during_the_build_fails_alone test_U0_disable_marker_on_scratch_is_retried_and_reaches_the_other_targets test_U0_links_and_mounts_inside_the_directories_are_operands test_U0_path_only_entry_classifies_the_pgdata_of_its_data_directory test_U0_remote_that_resolves_to_scratch_is_unavailable_to_restore test_U0_rename_during_a_reading_is_read_again test_U0_serving_stop_logs_the_refusal_reason_and_no_path test_U0_startup_test_job_sweep_classifies_its_own_root test_U0_unresolved_relation_refuses_only_beside_a_mounted_allocation |
| mount_below_slot_counts | killed ran=26 | test_U0_only_the_mount_on_the_slot_names_the_allocation_device |
| absent_slot_read | killed ran=26 | test_U0_host_without_slots_needs_no_mount_table |
| no_mount_shortcut_removed | killed ran=26 | test_U0_links_and_mounts_inside_the_directories_are_operands test_U0_unresolved_relation_refuses_only_beside_a_mounted_allocation |
| relative_accepted | killed ran=26 | test_U0_remote_that_resolves_to_scratch_is_unavailable_to_restore test_U0_unresolved_relation_refuses_only_beside_a_mounted_allocation |
| device_test_removed | killed ran=26 | test_A5_unenrolled_init_refuses_scratch_before_its_first_directory test_U0_every_unenrolled_operand_and_placement_refuses test_U0_external_ledger_classifies_its_parent_before_lease_and_publication test_U0_links_and_mounts_inside_the_directories_are_operands test_U0_only_the_mount_on_the_slot_names_the_allocation_device test_U0_scratch_device_is_known_under_both_names_of_a_linked_mount_root test_U0_scratch_device_mounted_away_from_its_slot_refuses test_U0_startup_test_job_sweep_classifies_its_own_root |
| unresolved_passes | killed ran=26 | test_A5_unenrolled_init_refuses_scratch_before_its_first_directory test_U0_host_without_slots_needs_no_mount_table test_U0_remote_that_resolves_to_scratch_is_unavailable_to_restore test_U0_rename_during_a_reading_is_read_again test_U0_serving_stop_logs_the_refusal_reason_and_no_path test_U0_unreadable_scratch_mapping_is_not_an_absent_one test_U0_unresolved_relation_refuses_only_beside_a_mounted_allocation |
| slot_omitted | killed ran=26 | test_A5_unenrolled_init_refuses_scratch_before_its_first_directory test_U0_every_unenrolled_operand_and_placement_refuses test_U0_external_ledger_classifies_its_parent_before_lease_and_publication test_U0_operands_outside_the_configuration_refuse_before_creation |
| stores_omitted | killed ran=26 | test_U0_every_unenrolled_operand_and_placement_refuses test_U0_rename_during_a_reading_is_read_again |
| data_dir_omitted | killed ran=26 | test_U0_links_and_mounts_inside_the_directories_are_operands |
| path_only_pgdata_omitted | killed ran=26 | test_U0_links_and_mounts_inside_the_directories_are_operands |
| temporary_unclassified | killed ran=26 | test_U0_implicit_temporary_directories_refuse_before_the_probe |
| temporary_probe_first | killed ran=26 | test_U0_implicit_temporary_directories_refuse_before_the_probe |
| temporary_cached_ignored | killed ran=26 | test_U0_implicit_temporary_directories_refuse_before_the_probe |
| temporary_error_fatal | killed ran=26 | test_U0_implicit_temporary_directories_refuse_before_the_probe |
| ledger_lease | killed ran=26 | test_U0_external_ledger_classifies_its_parent_before_lease_and_publication |
| ledger_publication | killed ran=26 | test_U0_external_ledger_classifies_its_parent_before_lease_and_publication |
| sweep | killed ran=26 | test_U0_startup_test_job_sweep_classifies_its_own_root |
| continuity_tree | killed ran=26 | test_U0_implicit_temporary_directories_refuse_before_the_probe |
| archive_socket | killed ran=26 | test_U0_implicit_temporary_directories_refuse_before_the_probe |
| physical_socket | killed ran=26 | test_U0_implicit_temporary_directories_refuse_before_the_probe |
| target_put | killed ran=32 | test_U0_operands_outside_the_configuration_refuse_before_creation |
| target_move | killed ran=32 | test_U0_operands_outside_the_configuration_refuse_before_creation |
| target_delete | killed ran=32 | test_U0_operands_outside_the_configuration_refuse_before_creation |
| returned_copy_staging | killed ran=26 | test_U0_operands_outside_the_configuration_refuse_before_creation |
| daemon_mirror | killed ran=26 | test_U0_operands_outside_the_configuration_refuse_before_creation |
| daemon_replica_kms | killed ran=26 | test_U0_operands_outside_the_configuration_refuse_before_creation |
| daemon_replica_backups | killed ran=26 | test_U0_operands_outside_the_configuration_refuse_before_creation |
| wal_spool | killed ran=26 | test_U0_operands_outside_the_configuration_refuse_before_creation |
| replica_log_socket | killed ran=26 | test_U0_operands_outside_the_configuration_refuse_before_creation |
| e19_missing_pgdata_accepted | killed ran=26 | test_E19_refuses_a_fresh_off_allocation_data_directory_on_an_enrolled_host |
| replica_log_file | killed ran=26 | test_U0_operands_outside_the_configuration_refuse_before_creation |
| f1_no_repeat | killed ran=26 | test_U0_rename_during_a_reading_is_read_again |
| f1_two_readings | killed ran=26 | test_U0_rename_during_a_reading_is_read_again |
| f1_four_readings | killed ran=26 | test_U0_rename_during_a_reading_is_read_again |
| f1_repeat_everything | killed ran=26 | test_U0_rename_during_a_reading_is_read_again |
| f1_persistent_admits | killed ran=26 | test_A5_unenrolled_init_refuses_scratch_before_its_first_directory test_U0_host_without_slots_needs_no_mount_table test_U0_links_and_mounts_inside_the_directories_are_operands test_U0_remote_that_resolves_to_scratch_is_unavailable_to_restore test_U0_rename_during_a_reading_is_read_again test_U0_serving_stop_logs_the_refusal_reason_and_no_path test_U0_unreadable_scratch_mapping_is_not_an_absent_one test_U0_unresolved_relation_refuses_only_beside_a_mounted_allocation |
| f3_links_missed | killed ran=26 | test_U0_entry_that_vanishes_during_the_scan_does_not_hide_the_next test_U0_links_and_mounts_inside_the_directories_are_operands test_U0_serving_stop_logs_the_refusal_reason_and_no_path |
| f3_mounts_missed | killed ran=26 | test_U0_links_and_mounts_inside_the_directories_are_operands |
| f3_data_dir_not_followed | killed ran=26 | test_U0_links_and_mounts_inside_the_directories_are_operands |
| f3_owner_not_followed | killed ran=26 | test_U0_entry_that_vanishes_during_the_scan_does_not_hide_the_next test_U0_links_and_mounts_inside_the_directories_are_operands test_U0_serving_stop_logs_the_refusal_reason_and_no_path |
| f3_service_not_followed | killed ran=26 | test_U0_links_and_mounts_inside_the_directories_are_operands |
| f3_pgdata_not_followed | killed ran=26 | test_U0_links_and_mounts_inside_the_directories_are_operands |
| f3_tablespaces_not_followed | killed ran=26 | test_U0_links_and_mounts_inside_the_directories_are_operands |
| f3_unread_admits | killed ran=26 | test_U0_links_and_mounts_inside_the_directories_are_operands |
| f3_unread_refuses_everywhere | killed ran=26 | test_U0_links_and_mounts_inside_the_directories_are_operands test_U0_unresolved_relation_refuses_only_beside_a_mounted_allocation |
| f4_mapping_ignored | killed ran=26 | test_U0_scratch_device_mounted_away_from_its_slot_refuses |
| f4_only_at_slot | killed ran=26 | test_U0_scratch_device_mounted_away_from_its_slot_refuses |
| f8_relative_kept | killed ran=26 | test_U0_implicit_temporary_directories_refuse_before_the_probe |
| f9_configured_slot_device_only | killed ran=26 | test_U0_scratch_device_is_known_under_both_names_of_a_linked_mount_root |
| f9_first_candidate_only | killed ran=26 | test_U0_implicit_temporary_directories_refuse_before_the_probe |
| f6_restore_unchecked | killed ran=26 | test_U0_restore_archive_and_key_on_scratch_refuse_before_they_are_read |
| f6_repair_unchecked | killed ran=26 | test_U0_restore_archive_and_key_on_scratch_refuse_before_they_are_read |
| f6_archive_omitted | killed ran=26 | test_U0_restore_archive_and_key_on_scratch_refuse_before_they_are_read |
| f6_remote_archive_as_path | killed ran=26 | test_U0_restore_archive_and_key_on_scratch_refuse_before_they_are_read |
| f5_remote_unchecked | killed ran=32 | test_U0_disable_marker_on_scratch_is_retried_and_reaches_the_other_targets |
| f5_local_unchecked | killed ran=32 | test_U0_disable_marker_on_scratch_is_retried_and_reaches_the_other_targets |
| f5_locator_path_only | killed ran=32 | test_U0_disable_marker_on_scratch_is_retried_and_reaches_the_other_targets |
| f5_provider_as_path | killed ran=32 | test_U0_disable_marker_on_scratch_is_retried_and_reaches_the_other_targets |
| f2_preflight_unchecked | killed ran=32 | test_U0_a_remote_over_scratch_is_refused_before_the_build test_U0_scratch_targets_alone_are_recorded_without_a_build test_U0_unproved_targets_alone_are_recorded_without_a_build |
| f2_builds_for_none | killed ran=32 | test_U0_a_remote_over_scratch_is_refused_before_the_build test_U0_scratch_targets_alone_are_recorded_without_a_build test_U0_unproved_targets_alone_are_recorded_without_a_build |
| f2_any_stops_all | killed ran=32 | test_U0_a_target_on_scratch_fails_alone_in_either_order |
| f2_attempt_unrecorded | killed ran=32 | test_U0_scratch_targets_alone_are_recorded_without_a_build |
| f2_repointed_unchecked | killed ran=32 | test_U0_a_target_repointed_during_the_build_fails_alone |
| f2_target_code | killed ran=32 | test_U0_operands_outside_the_configuration_refuse_before_creation test_U0_remote_that_resolves_to_scratch_is_unavailable_to_restore |
| marker_reader_unchecked | killed ran=26 | test_U0_remote_that_resolves_to_scratch_is_unavailable_to_restore |
| remote_archive_unchecked | killed ran=26 | test_U0_remote_that_resolves_to_scratch_is_unavailable_to_restore |
| n1_read_unresolved_refused | killed ran=32 | test_U0_remote_that_resolves_to_scratch_is_unavailable_to_restore |
| n1_read_unproved_refused | killed ran=32 | test_U0_remote_that_resolves_to_scratch_is_unavailable_to_restore |
| n1_local_read_unproved_passes | killed ran=32 | test_U0_remote_that_resolves_to_scratch_is_unavailable_to_restore |
| n1_read_never_refused | killed ran=32 | test_U0_remote_that_resolves_to_scratch_is_unavailable_to_restore |
| n1_written_unproved_passes | killed ran=32 | test_U0_disable_marker_on_scratch_is_retried_and_reaches_the_other_targets test_U0_remote_that_resolves_to_scratch_is_unavailable_to_restore |
| n1_written_unproved_local_passes | killed ran=32 | test_U0_disable_marker_on_scratch_is_retried_and_reaches_the_other_targets test_U0_remote_that_resolves_to_scratch_is_unavailable_to_restore |
| n1_marker_not_read | killed ran=32 | test_U0_remote_that_resolves_to_scratch_is_unavailable_to_restore |
| n1_archive_not_read | killed ran=32 | test_U0_remote_that_resolves_to_scratch_is_unavailable_to_restore |
| n2_slashes_kept | killed ran=26 | test_U0_given_path_with_two_leading_slashes_is_the_same_path |
| n4_reason_dropped | killed ran=26 | test_U0_serving_stop_logs_the_refusal_reason_and_no_path |
| n4_all_fields_logged | killed ran=26 | test_U0_serving_stop_logs_the_refusal_reason_and_no_path |
| n5_no_build_only_for_unadmitted | killed ran=32 | test_U0_unproved_targets_alone_are_recorded_without_a_build |
| n5_preflight_skips_remote_class | killed ran=32 | test_U0_a_remote_over_scratch_is_refused_before_the_build |
| n5_scan_stops_at_first_vanished_entry | killed ran=32 | test_U0_entry_that_vanishes_during_the_scan_does_not_hide_the_next |
| n5_node_error_means_unmapped | killed ran=32 | test_U0_unreadable_scratch_mapping_is_not_an_absent_one |
| n5_unread_forgets_on_scratch_answer | killed ran=32 | test_U0_links_and_mounts_inside_the_directories_are_operands test_U0_unresolved_relation_refuses_only_beside_a_mounted_allocation |
| r2_given_path_lost_in_preflight | killed ran=32 | test_U0_a_remote_over_scratch_is_refused_before_the_build |
| r2_recheck_uses_resolved_path | killed ran=32 | test_U0_a_target_repointed_during_the_build_fails_alone |

## 2. Sparse rule

Each line gives the check of the expected result, the edit, the exit status, the number of tests and the failing tests.

```text
ok  control-u0 rc 0 ran 2 []
ok  prepared rc 1 ran 6 ['test_sparse_segment_needs_its_owner_and_no_prepared_transaction']
ok  change-time-ignored rc 1 ran 6 ['test_sparse_segment_changed_and_restored_during_the_check_holds']
ok  mode-ignored rc 1 ran 6 ['test_sparse_segment_changed_within_one_step_of_the_clock_holds']
ok  size-ignored rc 1 ran 6 ['test_sparse_segment_changed_within_one_step_of_the_clock_holds']
ok  blocks-ignored rc 1 ran 6 ['test_sparse_segment_changed_within_one_step_of_the_clock_holds']
ok  pg-state-ignored rc 1 ran 6 ['test_sparse_segment_changed_and_restored_during_the_check_holds']
ok  prepared-state-ignored rc 1 ran 6 ['test_sparse_segment_changed_and_restored_during_the_check_holds']
ok  any-owner rc 1 ran 6 ['test_sparse_segment_needs_its_owner_and_no_prepared_transaction']
ok  charge-size rc 1 ran 3 ['test_layout_a5_over_budget_refuses_before_enrollment']
ok  walk-errors-skipped rc 1 ran 6 ['test_sparse_walk_refuses_a_directory_it_cannot_read']
ok  first-not-compared rc 1 ran 3 ['test_sparse_first_admits_only_a_status_segment']
ok  other-cluster rc 1 ran 6 ['test_sparse_walk_visits_the_held_cluster']
ok  control-unit rc 0 ran 6 []
ok  service-one-reading rc 1 ran 6 ['test_sparse_segment_changed_and_restored_during_the_check_holds', 'test_sparse_segment_changed_during_the_check_holds', 'test_sparse_segment_changed_within_one_step_of_the_clock_holds']
ok  service-not-compared rc 1 ran 6 ['test_sparse_segment_changed_and_restored_during_the_check_holds', 'test_sparse_segment_changed_during_the_check_holds', 'test_sparse_segment_changed_within_one_step_of_the_clock_holds']
ok  first-one-reading rc 1 ran 3 ['test_sparse_first_admits_only_a_status_segment']
ok  first-no-last-stop rc 1 ran 3 ['test_sparse_first_admits_only_a_status_segment']
ok  still-dense rc 1 ran 5 ['test_sparse_first_admits_a_recovered_cluster', 'test_sparse_first_admits_only_a_status_segment', 'test_sparse_prepare_admits_a_recovered_cluster', 'test_sparse_prepare_agrees_with_first', 'test_sparse_prepare_needs_the_stop_after_the_walk']
ok  launch-no-second-stop rc 1 ran 1 ['test_layout_source_rechecks_inventory_and_stop_after_the_probe']
ok  control-glue rc 0 ran 1 []
ok  dangling-absent rc 1 ran 2 ['test_U0_unreadable_scratch_mapping_is_not_an_absent_one']
ok  durable-unchecked rc 1 ran 2 ['test_U0_external_ledger_classifies_its_parent_before_lease_and_publication']
ok  serialize-unchecked rc 1 ran 2 ['test_U0_external_ledger_classifies_its_parent_before_lease_and_publication']
ok  append-reads-first rc 1 ran 2 ['test_U0_external_ledger_classifies_its_parent_before_lease_and_publication']
ok  append-no-last-check rc 1 ran 2 ['test_U0_external_ledger_classifies_its_parent_before_lease_and_publication']
ok  name-prefix rc 1 ran 5 ['test_sparse_first_admits_only_a_status_segment', 'test_sparse_prepare_agrees_with_first']
ok  any-name rc 1 ran 5 ['test_sparse_first_admits_only_a_status_segment', 'test_sparse_prepare_agrees_with_first']
ok  lower-hex rc 1 ran 5 ['test_sparse_first_admits_only_a_status_segment', 'test_sparse_prepare_agrees_with_first']
ok  half-page-unit rc 1 ran 5 ['test_sparse_first_admits_only_a_status_segment', 'test_sparse_prepare_agrees_with_first']
ok  part-page rc 1 ran 5 ['test_sparse_first_admits_only_a_status_segment', 'test_sparse_prepare_agrees_with_first']
ok  any-path rc 1 ran 5 ['test_sparse_first_admits_only_a_status_segment', 'test_sparse_prepare_agrees_with_first']
ok  33-pages rc 1 ran 5 ['test_sparse_first_admits_only_a_status_segment', 'test_sparse_prepare_agrees_with_first']
ok  links rc 1 ran 5 ['test_sparse_first_admits_only_a_status_segment', 'test_sparse_prepare_agrees_with_first']
ok  control rc 0 ran 5 []
ok  service-walk-dropped rc 1 ran 5 ['test_sparse_prepare_agrees_with_first', 'test_sparse_prepare_needs_the_stop_after_the_walk']
ok  prepare-no-last-stop rc 1 ran 5 ['test_sparse_prepare_needs_the_stop_after_the_walk']
all as expected
```
