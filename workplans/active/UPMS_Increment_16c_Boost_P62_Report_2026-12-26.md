# P62 · Amendment 22 in code · 26 December 2026

SSDP 7.2.1, D4 implementation against F126. D-233 binds Amendment 22 draft 14 at `37307b642dba00f51cf9335d111834d7627a2c3b5f8767fb46f5f35e2019456c`. Its last independent text review matched `15dab21ea0c2c86d402fee5c3de422a03155b2105f0ea47ad6990911c62676c7`. The implementation awaits independent review.

## Change and material findings

F126 inferred completion without an answer from its archive-write history, accepted an outside-copy answer as early as `purged_live`, and recomputed the displayed state of a row already marked `complete`. Failed backup work could leave wrapped-key material without a recorded archive write. P62 removes the archive-write shortcut. Deletion status labels the existing copy rows as listed copies, with their states and exit bases. The standing notice remains until completion. Previously recorded completion stays visible alongside any holds.

The owner CLI shows the claim and coverage before asking. It binds the shown deletion identities and a digest of each exact question to separate request identities. One readiness snapshot checks the items when the yes arrives. The existing attestation operation checks readiness, coverage and current work evidence just before the local append and in the canonical transaction. An append-time refusal has no operation entry. A canonical refusal after append is decided void. The durable answer stores the confirmation state, purge position, time and question digest. Retry uses the same request identity and the existing authenticated log and result rules. Historical replay respects recorded completion and decided effects. The legacy answer record by itself supplies no proof of the required claim and state.

Product Python grew **201 net lines** (267 added, 66 removed). The schema and migration registry stay at 47. The operation and decision use the existing log path. The question digest keeps displayed folder names out of the log. The evidence check uses the existing service work-custody observations. Those observations cannot establish what exists in unknown folders or all reachable folders.

## Evidence and scope

Whole modules ran as `nice -n 19 python -m tests`, with up to two test runners. The long checkout path required a short alias into the fixture scratch directory. Disposable PostgreSQL used TCP where selected by the fixture, and the daemon and replica tests could use Unix sockets through the short path. The text logs use the `p62-test_*` and `p62_*` names.

| Whole module | Result |
| --- | --- |
| `test_deletion` | 83 run, 82 pass. The named mirror-status failure remains. |
| `test_archive_custody` | 14 pass |
| `test_archive_ops` | 41 pass |
| `test_increment16c8a_db` | 46 pass |
| `test_increment16c8b_db` | 90 run, four failed assertions. BK-6 archive status, both BK-11g scratch-restore checkpoint arms, and the rotated-secrets fixture path check. |
| `test_increment16c8e_db` | 21 run, 20 pass. The named BK-6 remote status failure remains. |
| `test_restore` | 59 pass |
| `test_p47` | 54 pass |
| `test_migrate` | 17 pass |
| `test_upgrade_one_transaction` | 35 pass |
| `test_backup_work` | 72 pass |
| `test_increment16c5_db` | 23 pass |
| `test_increment10b_db` | 59 pass |
| `test_replica` | 85 run, eight failed assertions and three errors. They concern two protection-status cases, five path-sensitive assertions or errors, and four WAL setup or delivery cases. |

The focused P62 control passed 12 tests. CLI help showed the deletion ID, waiting selection and retry token forms. The file-only replica class passed all 23 tests under the native scratch path after the short-path run hit alias-sensitive file checks. The physical T84/V-58 case passed through rotation, the managed-completion notice, and the final owner answer. The three status exceptions from the brief were `test_p42r_the_status_shows_what_the_mirror_task_saw_last_and_when`, `test_BK6_archive_status_and_hub_agree_for_old_verified_and_failed_latest` and `test_BK6_remote_failure_and_staleness_reach_cli_status_and_budgeted_l0`. In 16c8b, BK-11g missed `restore.mid_load` in both arms. P53R previously recorded the same miss on its baseline. The rotated-secrets test passed its assertions when the scratch diagnostic normalized the fixture's allow-list and scan-root paths. The original whole-module failure remains in the results. The diagnostic's W-4 scanner separately matched four PostgreSQL listen lines containing the short socket path and the command returned nonzero. The first deletion run also exposed four too-narrow repair-state assertions in my test edit. The corrected run permits `purging` or `purged_live` during the hold and passed those cases.

In the whole replica run, `test_BK6_marker_targets_stay_exclusive_through_archive_rotation` expected `none` and saw `unknown`. `test_p42r4_archive_uses_eligible_check_when_another_finishes_after_cut` expected an observation time in `nothing acknowledged`. The native-path rerun passed the file-only class, including `test_T84_incomplete_secondary_scan_blocks_custody_if_hold_write_fails`, both arms of `test_T84_secondary_listing_error_preserves_holds_and_allows_custody`, `test_V16_cut_publication_waits_for_wal_after_the_insert_frontier` and `test_V16_spool_durability_collision_and_secondary_uses_encryption`. Three arms of `test_V16_every_commit_is_durable_on_the_secondary_within_900_seconds` failed at the initial verified-base check. `test_V16_the_delivery_neither_drops_shortens_keeps_nor_delays_a_segment` saw no archive-command acknowledgement. With only the fixture spool locator normalized, the delivery case and the verified-start checkpoint both passed. This recheck leaves the real-time WAL window unqualified.

### Mutants

All 3,847 anchors validated. Earlier write-evidence mutants now assert the archive inventory evidence independently of deletion completion. The old `p53r_always_ask` change inverted the removed shortcut and was retired. Each P62 result below refers to a separate single-fault run and its named assertion.

| Witness | Mutants | Result |
| --- | --- | --- |
| No unasked finish, early refusal, adoption | `p62_no_archive_ends_unasked`, `p62_offer_at_purged_live`, `p62_check_only_before_append`, `p62_ask_completed_deletion` | Killed |
| Frozen selection and independent operations | `p62_confirm_whatever_is_waiting`, `p62_one_operation_per_yes`, `p62_append_by_display_eligibility` | Killed |
| Earlier proof, claim and coverage, and void | `p62_every_earlier_answer_counts`, `p62_earlier_timely_answer_needs_no_coverage`, `p62_count_a_voided_answer` | Killed |
| Work folders, wrapped fragments and evidence at each boundary | `p62_hide_work_folders`, `p62_omit_key_fragments`, `p62_ignore_evidence_before_append`, `p62_ignore_evidence_at_commit` | Killed |
| Post-append coverage, restart retry and uncertain append | `p62_use_old_coverage_at_commit`, `p62_retry_appends_again`, `p62_uncertain_is_pending` | Killed |

Realized results were produced, run and reviewed on disposable PostgreSQL, recovery-log, filesystem and CLI fixtures. The null envelope excludes live tenant data, actual backup providers, deployed owner credentials, arbitrary uncooperative filesystem writers, power loss, site-loss qualification and purge or restore capacity. Large waiting batches remain subject to the CLI frame limit. The W-91(c) historical state and replay cases use seeded F126-format completions. An adoption run starting from a separate old executable was outside this tree. For a historical no-answer completion, the restored cut must contain its canonical state. An older log without that recorded state supplies no evidence of when the old unlogged transition happened. F-A22-63 and F-A22-64 remain open, including a returning copy, the lost used target and an archive pin delaying purge. Independent code review remains due.

I evaluated one delivery candidate descended from F126 and 18 single-fault variants of P62. Seventeen are in the final block. The development probe that substituted a new request identity on retry was superseded by the duplicate-append fault. The implementation findings and test exceptions include tool-assisted findings. No agents participated.

I searched the local D1 1.22 ratification, formulation and reviews for F-31, F-46.3 and F-53, and local semantic history and prior reviews for restrictive-control loss, exact targets, and D2 1.18 coverage and rebuild tensions. The F62-07 and R-14 recovery lineage concerns loss and latestness under older restore rules. D-209 resolves the F-46.3 waiting-span tension from SC-16C8C-01 and F-080-01. D1's F-D122-01 is editorial. Local reviews record that D-208 answered SC-D205-R3-01 and carried F-D207-R3-01 as a D2 §10.8 editorial residue. I found no D1 or D2 conflict that changes this deletion gate. The native D2 authority package, hosted issues, private discussions and exhaustive predecessor history were outside the folder and outside this search.

## Existing tests adjusted

- `test_deletion` · `test_T154_distinct_unit_keys_and_objects`, `test_T168_overdue_target_is_failed_and_admission_throttles`, `test_KMS1_outage_does_not_prevent_the_barrier` and `test_BK1_pin_defers_payload_purge_and_key_destruction` stop at managed custody and still check purge or key retirement. `test_BK2_archive_copy_delays_keys_until_recorded_exit` answers the shown question after its copy exits. `test_p42r_a_text_that_is_purged_during_its_publication_does_not_come_back` checks that an active repair still prevents managed completion.
- `test_archive_custody` · `test_incomparable_cut_and_missing_creation`, `test_replayed_missing_unit_excludes_later_archive`, `test_pre_restore_archive_excludes_new_unit_but_legacy_covering_cut_counts` and `test_build_preserves_history_through_staging_and_publication` check archive accounting at managed completion. `test_missing_history_requires_the_answer` checks the standing notice while waiting. `test_old_states_two_targets_and_independent_staging` seeds the already-completed state and verifies its visible holds. `test_unasked_end_send_after_purge_and_no_send` becomes `test_p62_asked_after_both_an_attempted_send_and_no_send`. It checks historical write evidence separately and asks in both cases.
- `test_archive_ops.test_BK5_unknown_provider_copy_waits_for_owner_and_standing_attestation` and `test_increment16c8b_db.test_BK5_managed_copy_exits_compose_for_one_deletion` now answer after the separate listed-copy exits. `test_p47.test_RP47_no_outside_copy_attestation_waits_without_holding_another_barrier` shows the question before the KMS interruption. `test_increment16c5_db.test_Q4_2_stalls_keep_wrapped_key_and_later_archives_rotate` answers after archive rotation and `test_Q4_2_encrypted_bases_before_and_after_key_exit` stops at managed custody.
- `test_increment10b_db` · `test_earlier_identity_delete`, `test_earlier_identity_redact` and `test_current_identity_purge_control` share the managed-completion wait before checking retired indexes. The correction in the same helper follows its own existing path.
- `test_replica` · `test_BK5_pre_enable_deletion_keeps_recorded_state_and_exits_only_standby` seeds an older completion and keeps its holds visible. `test_V16_T84_matched_physical_cut_and_rotation` observes the V-58 states and sends the answer after rotation. `test_BK5_side_effect_result_key_follows_disabled_standby_custody`, `test_BK5_side_effect_result_key_retires_after_verified_resynchronization`, `test_BK5_physical_residual_attestation_can_exit_unreachable_or_disabled_secondary`, `test_T84_incomplete_secondary_scan_holds_uncatalogued_custody`, `test_PURGE_M_removes_young_publication_residue_on_both_nodes`, `test_BK5_r2_post_disable_streamed_unit_holds_its_key`, `test_PURGE_M_D2_status_waits_for_mirror_and_standby`, `test_BK5_r1_disabled_secondary_leaves_by_verified_resynchronization`, `test_BK5_r2_disabled_secondary_leaves_only_by_owner_attestation`, and `test_T84_post_purge_physical_base_still_lists_historical_custody` use the managed state for the relevant purge, custody or exit. `test_BK5_effective_status_holds_all_copy_kinds_without_reversing_recorded_state` removes the extinct helper from its fixture.
- `test_backup_work` · `test_unrecorded_build_and_physical_work`, `test_private_payload_work_under_searchable_data_is_reclaimed`, `test_r2_sweep_pages_under_one_fence`, `test_r3_failed_deletion_does_not_hold_its_page_or_the_next`, `test_p54t_a_finished_deletion_is_judged_again_in_the_sweep_that_writes_it`, `test_r2_empty_former_parent_is_not_written`, `test_former_data_enoent_skips_only_the_data_directory`, `test_r3_former_link_names_the_owner_action_and_preserves_both_places`, `test_running_payload_repair_download`, `test_fence_extends_over_the_completion_commit`, `test_legacy_unmarked_sibling_allows_restore_but_holds_deletion`, `test_unlink_with_failed_directory_sync_is_pending`, `test_occupied_test_restore_name`, `test_former_local_target_is_governed_by_inventory`, `test_observed_current_local_alias_is_swept`, `test_r2_removed_local_backend_needs_an_inventory_hold` and `test_rclone_local_partial_holds_completion_without_ownership` use managed completion as the assertion for cleanup, continued holds, or recorded exits. The shared hold assertion also covers `test_unclaimed_attempt_name_holds_completion`, `test_held_upgrade_image_blocks_completion_without_disposition` and `test_a_marked_retained_instance_still_has_custody`.

## Changed files and SHA-256

| File | SHA-256 |
| --- | --- |
| `README.md` | `426bb29457f9b10af132efcb73726ffa642134aab6084409a25a8b68970ac2f4` |
| `src/upms/README.md` | `e7468115084d013ffa67d46b9ffaa637c61f64f16d53cb4faefee770108c8dc4` |
| `tests/README.md` | `e13931842b3359c31552bd5cd0b08c8ab21eb6ac73ef3663912c9d08cab5df36` |
| `src/upms/backup_work.py` | `8659af87dfa0b9b092a6036bef9138c9dcd7a9ae23db8676d40217c806985c15` |
| `src/upms/cli.py` | `715073ed61add1bfbf97cfe537796d0b7c72b9a04cee7180595b9b2bdb499aa2` |
| `src/upms/daemon.py` | `658084b33a7de9b1315e697b98addd0013f6455b9ed386253464a03918ff770b` |
| `src/upms/deletion.py` | `519ee5793b19cd90f411ca3c9512efec106b038b306c45063922f78825b4896b` |
| `src/upms/logged.py` | `091b37d29fa28f46f1961c416ab2524b743df2b57966baa7488a2cae1d12bfdd` |
| `src/upms/recovery_log.py` | `734599de11ddc458345b860f5a6e4bdd171886350879b1780ddf27e0b2171b60` |
| `src/upms/tokens.py` | `b050e8221a0e05c0ee6f41f95f16a9a7498f50465ba0886721feb89b67468361` |
| `tests/review_mutants.py` | `425a322238106c8ea5038afc30e19c3e13138c3456fb4ea993e37f8ee3d38a76` |
| `tests/test_archive_custody.py` | `610be3ec0c8b083c2fbdfd9281c3611b1247ddf37a5882745bc1d6e4141f994d` |
| `tests/test_archive_ops.py` | `a732f4b0eb547b78740faa06e6d78d3ada52267338894d313e7cae80762d484b` |
| `tests/test_backup_work.py` | `48365006f2a427615efa84b0e3775e2d2c60871323404f6b78570c20dcdc18dc` |
| `tests/test_deletion.py` | `9888893bebe8e4c46eb1a4c759bbdc2358d968d053ae2bbd9c86a9856bfb3859` |
| `tests/test_increment10b_db.py` | `2ad8ba13d57b491b46cc743c82fd30e87bbbfafebd5353ad51d3d8109c9f9fea` |
| `tests/test_increment16c5_db.py` | `ed2e2946c9f53f189164fc97b4f11afb9e58297ff75d34d96f962404985fa9f1` |
| `tests/test_increment16c8b_db.py` | `5dda9e5fdc0708ab161724ddbe3e65a9d24d77483f0e906bb86c277469555fb0` |
| `tests/test_p47.py` | `b5faab7768eebd3be49c8bf60eabf106c2daa06badd7471f67a6e52d03291a0a` |
| `tests/test_replica.py` | `857a159ca960e3e8d36b05a7c4304b04f940f6ef89a237af97390012f0ade92b` |
