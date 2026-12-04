# Increment 16c-5 mutation results

- Implementation evidence by GPT-6.2 Sol (OpenAI).
- Source tree SHA-256 `8f9b90fd9f89d1f0e68bfa60c306b618296b6549ea6a17567202a9e054020a7b`.
- Each mutant ran its intended case in a disposable source copy.
- Control and mutation log paths are recorded in the increment handoff.

| Mutant | Claim | Owner | Edit digest | Case | Outcome |
| --- | --- | --- | --- | --- | --- |
| c16c5_parts_missing_or_reordered | Q4-1 authenticate the manifest's count, order and digest | upms/recovery_log.py | 4e5d906dc368 | test_Q4_1_part_order_digest_and_corruption | killed |
| c16c5_parts_offsite_lag | Q4-1(l) every part is durable before the owner entry | upms/recovery_log.py | 0eb4347d729c | test_Q4_1_replica_parts_durable_before_owner_entry | killed |
| c16c5_parts_as_pending | Q4-1(g,h) orphan parts have no outcome | upms/restore.py | ec659493e535 | test_Q4_1_restore_part_prefix_undecided_commit_and_corruption | killed |
| c16c5_large_barrier_loses_last_unit | BULK-1/T84 the set commits whole under one barrier | upms/deletion.py | 9aeffd2243df | test_Q4_1_restore_part_prefix_undecided_commit_and_corruption | killed |
| c16c5_unit_key_kept | Q4-2 live purge removes wrapped unit material | upms/purge.py | a89e3aed2805 | test_Q4_2_stalls_keep_wrapped_key_and_later_archives_rotate | killed |
| c16c5_key_exits_under_pin | Q4-2 archive pins hold live material until purge can run | upms/purge.py | 1caa0e7fceac | test_Q4_2_stalls_keep_wrapped_key_and_later_archives_rotate | killed |
| c16c5_physical_rewrite_omitted | Q4-2 physical base pages exclude removed wrapped forms | upms/db/migrations/0030_wrapped_key_custody.sql | d3521a34f2fc | test_Q4_2_encrypted_bases_before_and_after_key_exit | killed |
| c16c5_repair_accepts_archive_digest | Q4-3 compare every repair candidate with its live digest | upms/restore_command.py | 658b95dbfaa3 | test_Q4_3_cli_validates_before_repair_and_skips_tombstones | killed |
| c16c5_restore_applies_redaction_without_barrier | T04/X12 deletion applies when replacement is missing | upms/lifecycle.py | ce379f840854 | test_T04_X12_A3_missing_replacement_keeps_redaction_barrier | killed |
| c16c5_restore_holds_future_units | B11 restore-wide holds apply only to eligible older units | upms/reconcile.py | d4db7dd7aed4 | test_B11_restores_hold_only_preexisting_units | killed |
| c16c5_queue_accepts_over_limit | Q4-6 B13 saturated rebuild admits no work | upms/index_jobs.py | 6ac5c0cebac0 | test_Q4_6_B13_saturated_rebuild_starts_nothing | killed |
| c16c5_scope_key_rotates_after_year | B10 scope wrapper rotates at the 365-day default | upms/archive_ops.py | 7a95a9deb5e7 | test_B10_scope_key_rotation_uses_365_days | killed |
| c16c5_reissue_scope_config_loses_quota | BK-10 child uses the recovered scope configuration | upms/restore.py | 5263df4feac4 | test_BK10_reissue_scope_config_creates_new_request | killed |
| c16c5_hidden_dependent_refuses | Q4-6 B8 hidden authored dependents leave the preview stable | upms/deletion.py | e679932ebbb0 | test_X11_hidden_authored_dependent_does_not_change_confirmation | killed |
| c16c5_cancel_peer_session | B30 peer session is refused indistinguishably | upms/deletion.py | 43c3410e02a6 | test_BULK1_V57_requester_session_cancels_and_peer_cannot | killed |
| c16c5_replacement_ignores_quota | Q4-6 B7 replacement correction is admitted whole | upms/lifecycle.py | d86798c0456c | test_C01_replacement_refused_unlogged_but_restrictions_apply_at_quota | killed |
| c16c5_copy_closure_lost | BK-5(f) inventory closure is read from the replayed entry | upms/backup.py | 697c7ba538b4 | test_BK5_undecided_and_legacy_unknown_survive_replay_and_failed_removal | killed |
| c16c5_hidden_provider_residual_dropped | BK-5(b) listing cannot prove earlier provider versions absent | upms/reconcile.py | 3d88c4aaf4e1 | test_BK5_existing_target_hidden_version_requires_reconciliation | killed |
| c16c5_quota_reservation_races_capture | B7 charge the replacement while reserving its stage | upms/lifecycle.py | 2300cc71d109 | test_Q4_6_B7_capture_between_quota_check_and_reservation | killed |
| c16c5_restore_loses_cancel | X12 restore replays the cancellation of a scheduled deletion | upms/deletion.py | 6c9e66a26630 | test_X12_schedule_and_cancellation_survive_restore | killed |
| c16c5_repair_reopens_containment | Q4-3 the repaired object does not open the scope | upms/restore_command.py | 54a37938d213 | test_Q4_3_repair_leaves_unproven_containment_in_force | killed |
| c16c5_restore_accepts_conflicting_cut_outcome | X17 a contradictory row keeps its scope closed | upms/restore.py | 770c1a2e7dc3 | test_X17_conflicting_cut_outcome_contains_its_scope | killed |

22/22 mutants failed their intended test.
