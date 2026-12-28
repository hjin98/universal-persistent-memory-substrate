# T161 · Planted faults that no test caught

27 December 2026 · SSDP 7.2.1 (no `protocol_version` is assigned) · Claude, author of these test changes · for review by Codex

## Result

- The two lists hold 118 faults with a test line, and the coordinator added one more. All 119 are judged. **No product defect was found.**
- 30 were weak tests (case 1). In each of them the product keeps the rule today; the hole could have hidden a later change.
- Most of the others are kept twice by the product (case 2). The fault now breaks both places, or the place that the test can see.
- 10 faults were removed, because another fault makes the same change or because no rule in force asks for what they break. Two were unsteady and one was too slow for the runner (case 4).
- `tests/review_mutants.py`: 4,356 faults (4,365 before), 0 invalid anchors.
- Only `tests/` was changed. Some tests need Unix sockets or a second user. Their faults were judged by reading and are listed below for a run outside.
- The 19 `sws_` faults without a test line are left out, as instructed. The runner missed tests that a module makes at load time.

## Case 1: the test did not see the fault

| Fault | What the hole could have hidden | What the test does now, and how the fault fails |
| --- | --- | --- |
| `c16c_r1_undeclared_daemon_exec`, `c16c_hc_cache_at_import`, `c16c_r2_fork_without_exec` | HC-1(c). The fixture had replaced the launch of the host check, so nothing looked at the product's own. An undeclared program, a fork without exec or written bytecode would have passed. | `gateb_site/sitecustomize.py` runs the product's own command. Judged by reading; run outside. |
| `c14a_delete_skip_fence` | A purge could acknowledge a barrier while a send is still open. | The purge ticks while the send is open; the barrier must stay unacknowledged. |
| `c13a_r2_unbounded_conflicts` | The cap of eight was only seen where a page shows the conflicts. | The number collected per record must be 8. |
| `c7_inspection_failure_is_absence` | A staging folder that cannot be read could count as cleared, and the record of its attempt would go. | `lstat` itself is refused; before, the test replaced the very function that the fault changes. |
| `t5_02_rebound_still_effective` | A target whose binding changed could still count as effective. | The test asserts effective and rebound: `(False, True)`. |
| `s5_02_due_targets_only` | A second target could take the place of copies whose own target is not due, and delete them. The test's configuration was incomplete, so the run ended early for that. | The configuration has the form in which it is stored. The fault now looks at due targets only, as its name says. |
| `c10b_r8_failing_candidate_erases_matches` | One candidate that fails could erase the matches of the others. | The test's failure no longer happened, because the walk no longer reads the status column. The record is archived instead. |
| `c11b_r2_unindexed_not_unknown`, `c11b_r3_merge_request_only` | The number of texts whose structure is unknown was only asked to be at least 1, and missing vectors gave that too. The narrowed calls were not looked at. | The vectors are there, and the number is exactly 1, then 0 after indexing. Each narrowed call must hold the root's filters as well. |
| `c11e_r1_unchecked_checkpoint_processor` | A checkpoint's text could reach a processor that its policy forbids. Another gate had already stopped the model, so the test was always green. | A positive control calls the model first. Fails: "Expected '_query_vector' to not have been called". |
| `c16c7_skip_segment_key_barrier` | After a removal, the key of an affected part could stay in memory. | Both part keys are in the cache before the removal; before, neither was. |
| `c16c7_r2_keep_later_timer` | A key could stay past its end by up to one timer. | The late copy ends before the running timer looks again. |
| `c16c8c_context_fixed_half` | A checkpoint could take half of a context instead of its quarter. | New `test_X21_a_large_hub_takes_its_quarter_and_no_more_in_the_packer`. Fails: 1392 is above 720. |
| `p3_ct3_tokenizer_for_nothing` | A contained start could open the tokenizer files for nothing. | `LocalModel.count` is watched too. |
| `p8_e2_unconfirmed_match_is_absent` | A record that the index names and that cannot be opened could be reported as absent. | New `test_T145_a_match_that_cannot_be_confirmed_is_not_called_absent`: the span stays unevaluated. |
| `p8_release_ignores_a_change_during_the_search` | A removal between the last read and the release. The old test removed only during the read, where the dropped key already stops the search. | New `test_T145_a_removal_after_the_last_read_holds_at_the_release` (embargo, deletion, narrowed grant). The removed records are shown with the fault. |
| `p10_context_names_all_eight` | More names per hit than the text form takes. A small page shortened them anyway. | The test also reads level L1, where there is room. Fails: 8 names instead of 4. |
| `p27_hub_asks_for_each` | One question per record. The walk over open changes asked for all of them in one go. | The hub is projected first. Fails: 32 more questions, at most 8 are allowed. |
| `p32r3_later_page_of_a_stale_view_with_a_current_token` | A later page of a stale hub could carry a current token. The stale view had one page only. | 12 more records give it later pages, and the test asserts that there are some. |
| `p33r4_report_without_a_frame` | A cut report counted as whole. | A report that lacks only its last byte is added. |
| `p45r3_split_outlasts_the_budget` | Single writes after the time of the sweep. With no time at all, the deletions were never read, so no write was tried. | The queue of deletions comes first, and the test asserts that it was read. |
| `p47_unbound_result` | The sweep could seal a receipt for a request that the entry does not name. | The sweep's own call is tried too. |
| `p51_verify_once` | An old copy could go although the kept one was damaged after the first removal. | The kept copy is damaged under its name; before, only its absence was tried. |
| `p55b_archive_check_untimed` | The check of an archive could open a text after its key's time. | The time ends between key and text; before, it ended at the first key of all. |
| `p61b_retry_inherits_hidden_judgments` | The owner's two numbers could count a build for what an earlier one judged. | New `test_W75_a_late_build_does_not_answer_for_what_an_earlier_one_judged`. |
| `p73r_written_behind_damage` | With one copy only, a change could be acknowledged behind a damaged entry that no start can read. With two copies the start now recovers it, so the old test saw nothing. | New `test_RP73_nothing_is_written_behind_a_last_entry_that_no_longer_reads_well`, with one copy and with two. |
| `c16cm7_peer_unchecked` | Statements could be sent to a foreign server that sits at the private socket. A later check refused it after that. | The foreign server logs every statement; none may arrive. Run outside. |
| `c16cm7_sent_without_authorization` | Content could leave an adapter without a sending right. | New `test_a_loss_with_the_content_in_the_adapter_and_before_begin_send_withholds_it`. Run outside. |

## Case 4: unsteady

- `c11a_r5a_no_reissue_margin`: caught in 3 of 10 runs, and then for a wrong reason (`KeyError`). The bound now lies midway between the cost with and without the margin. After that: 10 of 10 in both tests; 3 of 3 passes without the fault.
- `p37r3_first_error_ends_the_look`: it depended on the order in which the system lists a folder. The test now tries both orders. After that: 10 of 10.
- `o3_bulk_restart_executes_early` (ended by the time limit): not unsteady but too slow. With the fault, the early purge of 1,000 records takes longer than the runner waits. The three small BULK-1 cases now restart the service just before the hour, and the fault has the smallest of them as its test. Fails in 23 s: "'purged_live' != 'scheduled'". The large test stays as it was.

## Case 2: another place keeps the rule

The fault was moved to the place that decides, or planted in both.

| Fault | Second place, and what was done |
| --- | --- |
| `c10a_rebuild_ignores_redaction_edge` | A later migration (0036) replaced the function. Moved there. |
| `b5_missing_payload_skipped`, `r5_11_no_payload_set` | The archive's own check answers too. Both. |
| `r5_07_recovery_before_admission` | Two rules in one fault. Split; new `r5_07_attempt_not_admitted_whole`. |
| `w7_02_empty_attempt_cleaned_on_target` | Now `w7_02_empty_attempt_may_exist`. The branch in `backup.py` that it broke cannot be reached. |
| `c13a_r1_fit_deadline`, `c13a_r2_new_deadline_on_retry`, `c13a_r3_expand_missing_budget_hint` | The scan's own deadline or the later fit answers too. Both. |
| `c13b_proactive_filter` | The scalar and the batch check. Both; new `t161_scalar_suppression`, `t161_batch_suppression` for each alone. |
| `c13b_wait_for_sending` | `release.wait_for_senders` waits already. Moved there. Run outside. |
| `c14a_key_wrap_retained` | Two places in `keys.py`. Both. |
| `c11a_d186r_envelope_only_unstructured` | Now `c11a_d186r_refused_page_unstructured`; a search never reaches the old place. |
| `c11b_r3s_own_clock`, `c11c_r4_targeted_partial_forced_to_zero`, `c16cm2_w6_exception_keeps_worker_leases` | The same rule at two lines of one file. Both. |
| `sws_r5_m15` | Moved to the first block (`search.py`, about line 1640). The loop that it removed cannot be reached; see the candidates for removal. |
| `sws_r3_purge_loses_prefix` | The deletion's commit withdraws the staged part and its tail, before any purge. Moved to `index_jobs.withdraw_staged`. For published parts, `sws_r4_q07_purge_keeps_tail` and `a3_keep_dependent_tail` guard the old line. The new place is also that of `a3r3_reuse_stage_dependent`, which tests a correction; this one tests a deletion. |
| `c11c_r4_gap_timeout_skips_retry` | The scan turns the timeout into its own end. Moved to the second read. |
| `c11e_no_recovery_reference` | Moved to the search; new `t161_no_recovery_reference_beside_search` for the other answers. |
| `c16c_r1_purge_discards_whole_stage`, `c16c_r1_purge_keeps_affected_stage` | The deletion's commit withdraws the staged part, before any purge. Moved to `index_jobs.withdraw_staged`. |
| `c16c6c_r2_x28_reveal_stale_revision` | Coordination and the check of the reply. Both are wanted. Both. |
| `c16c6c_r2_t111_rendering_ignores_ancestry` | The scalar and the batch check. Both; new `t161_scalar_rendering_ancestry`. |
| `c16c8b_spent_continuation_status` | Moved to the search; new `t161_envelope_only_status`. |
| `c16c8b_r4_e1_raw_key_reason` | The attempt names the reason. Moved to `crypto.py`. |
| `c16cm5_fenced_hello_unauthenticated` | The answer and the handover. Both. |
| `p5_v3_projection_admits_by_calendar_week`, `p5_v3_projection_drops_by_calendar_week` | Every product session is pinned to UTC, so the fault did nothing. It now names a time zone of its own. |
| `o6_te02_restore_loses_status` | Readers take the status from the acts. The fault removes those. |
| `p6_deadline_from_the_wait` | An outer limit bounds the same wait. Both. |
| `p11_planned_stop_counts` | Asked before and after the wait. Both. |
| `p19_reason_not_told` | The parent takes the reason from the exit status. Moved there. |
| `p19_owner_of_another_tenant` | The caller compares the tenant too. Both. |
| `p37r2_outcome_hidden` | The logged request names the outcome itself. Moved to `logged.py`. |
| `p39_own_failure_forgotten` | The revision was already noted when the change completed. The fault now forgets it. |
| `p37r3_script_lost_to_the_disk`, `p43_read_error_has_no_name` | `capture.payload_io` names the error first. Moved to where it is let through, and to where it gets its name. |
| `p45r_former_permission_is_absence` | `presence` answered "unresolved" all the same. The fault now answers "absent". |
| `p47_marker_without_authority` | Two more checks of the same rights. All three. |
| `p47_void_result_blocks_barrier` | The error has its typed form now. The fault drops the whole condition. |
| `p47e_capture_mirror_refusal_skips_accounting`, `p55c_late_receipt_is_a_failure` | The reply path accounts for an agent's error on its way out. Both. The first: run outside. |
| `c16cm2_bk6_capture_blocked_after_post_success_failure` | The status needs the daemon's own writer. Run outside. |
| `p55_new_key_from_its_wrap` | `crypto.new_key` asks the attempt too. Both. |
| `p55b_transaction_without_an_attempt` | `internal` and `_transaction` each begin one. Both. |
| `p55b_entry_in_the_time_of_its_request` | Its anchor had moved to another line with the same text. Put back to `_resolve`. |
| `p55_late_reply_accepted` | For a kept key the cache asks once more. Now against `test_p55e_U11_…`, where the reply of the KMS comes late; before, that test let the time pass ahead of the request. |
| `p69r_key_time_at_fit_only` | The commit of the release asks too. The fault now makes the reply forget its key's time. |
| `p66_blocked_replay_hides_m5` | `start` asks again for an outage. Both are wanted: with a replica the first one alone decides. Both. |
| `p55e_later_page_begins_again` | Two more places refuse a late later page. The fault now does what its name says. |

## A test taken off a list, because another one catches the fault for the right reason

`b5_unverified_current`, `r5_12_decryption_not_checked`, `s5_06_no_write_checks`, `t5_sc_cleanup_before_build`, `c15a_operation_without_remote_ack`, `c11a_r3_window_not_by_key`, `c16c8c_reused_hub_line_costs_a_hit`, `sws_r5_m09`, `sws_r2_seek_proves_rebuild`, `p12b_answer_after_the_loss`, `p37r3_damaged_key_exported`, `p37r3_attempt_needs_its_receipt`, `p37r3_lost_key_stops_the_record`, `p42_same_second_collides`, `p49u_pending_page_unjudged`.

- `c15b_r1_purge_leaves_publication_temps`: the batch path is now a fault of its own, `t161_purge_batch_leaves_publication_temps` (run outside).
- `tap_pending_survives_task_exit`: the case of a reused PID is now `t161_tap_pending_credited_to_a_later_task`.
- `c16cm6_daemon_ignores_record`: its test never had a record at the start. Two tests that do are named instead (run outside).
- `c15a_stored_result_without_standby_proof` is now `c15a_commit_ack_without_standby_proof` and breaks both confirmations (run outside).

## Removed faults

| Fault | Why |
| --- | --- |
| `c9_reuse_other_version`, `c9_authenticated_old_version_prunes`, `c9_snapshot_refreshes_catalog` | The `c16cm2_w6_` faults of the same names break both places. |
| `c11a_min_position_ignored` | `c16cm_min_position_ignored_both`, `c16cm2_min_position_early_only`, `c16cm2_min_position_late_only`. |
| `c16c_r1_a_ignores_containment` | `c16cm_a_ignores_containment_both`, `c16cm2_containment_bind_only`. |
| `c9_exception_keeps_worker_leases` | Same change as `c16cm2_w6_exception_keeps_worker_leases`. |
| `c15a_commit_ack_before_standby_proof` | Same change as `p65_unreplayed_commit_is_decided`. |
| `c16c8f_r2_x31_accept_other_uid` | Same change as `c8a_peer_uid_ignored`, which `test_daemon` catches. X31(d) itself needs a second user and was skipped each time. |
| `p37r3_wrong_key_exported` | Same change as `p41_skip_cut`. |
| `t1_x25_sweep_before_the_queue` | No rule. D4 §16 orders capture, indexing and embedding, and gives the sweep a share of its own. Review F-B3-01 said that no serial order of the two lanes is specified, and the test has allowed both since. |

These ten are in `RETIRED` with their reasons. Seven more (`c16c5_physical_rewrite_omitted`, `c16c5_r1_keep_staged_bytes`, `c16c5_r1_ignore_idle_xid`, `c16c5_r2_horizon_of_one_database`, `c16c5_r2_standby_feedback_ignored`, `c16c5_r2_later_removal_ignored`, `c16c6a_mutable_release`) were still planted although `EQUIVALENT` already lists them as dead; their rows are gone. Three were renamed (see case 2 and the lists above).

## Code that no test can miss: candidates for removal, not removed

- `index.py`, about line 788: the inner check of the analyzer version.
- `search.py`, about line 1787: `for scope in scopes: if scope not in snapshots: problem(scope, "work_budget")`. A scope lacks a snapshot only when the time is spent. Then no part is selected and no query vector is computed, so this branch is not entered. The block at about 1640 names such scopes.
- `backup.py`, `recover`: the branch for an attempt that was "interrupted between its two records".
- `overview.py` 826: `retry_query_cancel=True`; the scan turns that error into its own first.
- `overview.py` 797: `result.validate = lambda txn: crypto.check()`; the commit of the release asks last.
- `overview.py` 968: the refusal of a late later page; the second read would end in the same refusal. It saves that read.
- `overview.py`: the inner deadline check that is given to `reads.fit_page`.
- `lifecycle.py` 261: `except OSError`; `capture.payload_io` has named the error before.
- `lifecycle.py` 682: the wait for senders in `finish`; the logged request waits already.
- `delivery.envelope_only`: its structure fields; a search does not reach them.
- `purge.py`: the branch for a part in the state `building`; the deletion's commit has withdrawn it.
- `replica.py` 235: the confirmation before the transaction. Only a reading; the comment gives it a purpose of its own.
- `committer.unit_key`: the first `cache.timed(make)`; the row's own check follows.

## Run outside

These need Unix sockets, a standby or a second user. No result of mine exists for them.

- `test_increment16c_db`: `test_HC1c_upmsd_startup_and_on_demand_are_confined_from_exec` for the three host-check faults, and the host tests of `test_increment16b` that replace `_spawn` (the fixture changed under them).
- `test_lifecycle`: `test_T02b…`, `test_T02d…` (`c13b_wait_for_sending`).
- `test_replica`: `test_RL1b_local_commit…`, `test_RL1f_g…`, `test_PURGE_M…`, `test_W66_W67_live_capture_cuts…`, `test_W67_a_commit_that_the_standby…`, `test_p73_a_request_before_the_repair…`.
- `test_increment16c8e_db`: `test_BK6_remote_failure…`.
- `test_migration_contract`: `test_a_session_whose_peer…`, the new `test_a_loss_with_the_content…`, `test_started_intent…`, `test_image_local_projection…`.
- `test_increment16c8a_db`: `test_V3…` again with a real socket, since the two faults survived only there.
- `test_increment16c8f…` X31(d), on a host with a second mapped user.

## Runs

All on PostgreSQL over TCP, at most two processes at once, single runs unless stated. The tree has no socket access.

| Run | Result |
| --- | --- |
| Each changed fault with each of its tests (115 pairs) | 103 fail through the fault. 9 were skipped (sockets). 3 failed only because the sandbox refuses `/tmp`; they prove nothing. |
| Again after later repairs: `o3_bulk_restart_executes_early`, `c14a_delete_skip_fence`, `p61b_retry_inherits_hidden_judgments`, `sws_r5_m15`, `sws_r3_purge_loses_prefix`, `p8_release_ignores_a_change_during_the_search`, `p8_e2_unconfirmed_match_is_absent`, `c11e_r1_unchecked_checkpoint_processor` | All fail. |
| Repeats with the fault | `p37r3_first_error_ends_the_look` 10 of 10, `p6_deadline_from_the_wait` 5 of 5, `c11a_r5a_no_reissue_margin` 10 of 10. |
| Changed tests alone, no fault (101) | All pass, except the skipped ones and the three that need `/tmp`. |
| Whole modules, no fault: `test_recovery_log`, `test_objectstore`, `test_write_tap`, `test_backup_p51_policy`, `test_backup_work`, `test_committer`, `test_p47`, `test_hidden_changes` (432 tests) | 2 failures: `test_CM8_…` (not mine, see question 1) and `test_W75_a_tag_…` (mine, repaired). |
| Whole changed classes, first half, with `test_deletion`, `test_hidden_changes` and `test_contained_restore_db` whole (244 tests) | 1 error: `test_F07_…` (mine, repaired). After the repair its module's three classes: 18 pass. |
| Whole changed classes, second half, with `test_backup` and `test_keys` whole (292 tests) | My two `test_T145_…` were wrong and are repaired. `LeaseAuthority`: PostgreSQL did not start again in time on the busy disk, and the later tests of the class failed after that. Both modules' classes again: 99 pass. |
| `test_bulk_delay_db.Classification` and `WholeScope` | Pass. `ThousandEvents` was not run to its end. |
| `python tests/review_mutants.py --check-anchors` | 4,356 faults, 0 invalid. |

The whole suite was not run.

## Weak points

- `t1_x25_sweep_before_the_queue` was removed although no amendment withdrew it. The reason is review F-B3-01 and D4 §16, which gives no such order. Please look at this one.
- `test_T145_a_new_key_releases_nothing_past_a_barrier_or_a_removed_right` has no fault of its own now. It passes with the release's checks gone, because the dropped keys stop the search first.
- `logged.py` gives the switch of a replica an attempt of its own (`_resolve_before`). No fault covers that line. The old anchor of `p55b_entry_in_the_time_of_its_request` had landed there by accident.
- Some faults change two files' worth of behavior from one file, by replacing a name when the module loads (`c16c6c_r2_x28_reveal_stale_revision`). This is less plain than an edit.
- `p6_deadline_from_the_wait` fails by a narrow time: 3.22 s where 3.0 s is the limit.
- My runs use PostgreSQL over TCP. Behavior that depends on a Unix socket may differ, as `p5_v3_…` showed.
- **Five of my tests were wrong at first, and only whole classes showed it.** The tests of a class share one store.
  - `test_T02_delete_fences_…` read every deletion of the store. It failed, left a send open, and later tests failed after it. It now reads its own deletion.
  - `test_W75_a_late_build_…` left a checkpoint. After that `test_W75_a_tag_on_an_act_that_the_view_used_builds_it_again` failed in 6 of 14 runs (0 of 14 with the original file). It now has a class, and so a store, of its own.
  - `test_T145_a_removal_after_the_last_read_…` used the same words as the test before it. It now has its own.
  - `test_T145_a_match_that_cannot_be_confirmed_…` left a retired key, and five later tests failed. It now puts the key back and uses its own words.
  - `test_F07_checkpoint_text_…` needs vectors, and the scope of its class owed other index work. It now has a class of its own.
  - The runs of single tests do not show this. So all changed classes ran whole afterwards (see Runs).
- `test_T56…` creates 12 more records. I did not measure how much longer it takes.

## The four questions

1. **Findings.** No product defect. Two findings on tests that are not mine to repair: `test_p72s_only_a_removal_of_what_a_page_used_builds_it_again` is unsteady with the original files too (3 of 14 runs of its class; the page of `get_context` or `get_overview` gets one line more or less). `test_CM8_each_acknowledgement_waits_for_its_entry` always fails on F160: it gives one request ID to two operations (reported by T163 as F-T163-02). Further: the holes above; the anchor that had moved unnoticed; the runner's gap for tests made at load time, which the coordinator knew; the needless code above. No agents were started.
2. **Null envelope.** I ran and read synthetic test results. Examined: the 119 faults, their intended tests, the product code that each touches, and the rule behind it. Not examined: faults that were caught, whether each was caught for the right reason, the 19 left out, the whole suite, and everything that needs sockets.
3. **Variants.** 119 faults judged. 77 rows of the list were changed, 20 labels are gone (3 of them renamed), 11 are new (3 of them the renamed ones), 6 tests are new and about 30 tests were changed. Selection: a fault has to fail its test for the reason that the rule names, and the unchanged product has to pass. All data are the same fixtures; nothing was held out. Several repairs took more than one form after I saw a result (at least 12), and five were repaired again after whole classes had failed. One session, no delegated work.
4. **Authority.** No judgment here rests on D1 or D2 alone; the rules are of D4 0.85 and evidence 1.89 with their amendments. I searched `workplans/active` for the finding or rule behind each open case (X25, F-RP73-02, F-GB70-01, W-75) and found one recorded tension: F-B3-01 against the order that the X25 fault assumed. I did not search issue trackers or other branches. No SERIOUS CHALLENGE is raised.

## Changed files

| File | SHA-256 |
| --- | --- |
| `tests/README.md` | `32f215417c85b4fab3ec68905333aacbba88bff5c8f2f3f03acb6b0842d5ba28` |
| `tests/gateb_site/sitecustomize.py` | `421d90fd95258842b805168143c6c3e539959398278a5a0b457678c1050be614` |
| `tests/review_mutants.py` | `abcb1d359d58cdc7ec2de4e5155947f72940402320eee9e5eebb1a8b79ba6c31` |
| `tests/test_backup.py` | `2fd3864b9d08f1d97bb56f48aaeca9506c5752656a803e1bfae4a417d8b5bdbe` |
| `tests/test_backup_p51_policy.py` | `ac60db25553021adaad827c632661fd6da3a737898a16de09b57a75cbdec6a10` |
| `tests/test_backup_work.py` | `934046b1a2a2cdaca66456dad2f2cc59ffb23064c5e7704fc4a9281152bb3790` |
| `tests/test_bulk_delay_db.py` | `99a9cfb793089c4588fd9886d5be76b19a759bc43ab2d5a4cff24c7dfb08a510` |
| `tests/test_committer.py` | `1e980716a36d577f08e6287451dba8284d82601adca6ccd3033ff2d30ba86192` |
| `tests/test_contained_restore_db.py` | `b000b804a8b40a6ca9d9d5d290fde459710bac32d34db94399023b8bb5db623e` |
| `tests/test_deletion.py` | `e66a238cbf808fcc377fe8df488e08c301413fbeaca9fa4cf5deca7406e0ec33` |
| `tests/test_hidden_changes.py` | `aefcae0749f277b621a33a0c923d9c434998b44b7a8be6eb49fc4cc9ff5108c7` |
| `tests/test_increment10b_db.py` | `bdaf313ad0f126560922c17803f62968ad70272831b064cf0df1186bf6e4e82c` |
| `tests/test_increment11a_db.py` | `dfd6f42876974c86c21633a1a68f782f93d3670eed184fdadcce7e3b9de90851` |
| `tests/test_increment11b_db.py` | `b888a692bd3e0c623a7db59f0b22ff2975775c04bc72e85b289479a44343f6ab` |
| `tests/test_increment11e_repair_db.py` | `fd2512910a7b790a51dd254e753d0ddea969ef9897fc967bf7225919fe1f5d93` |
| `tests/test_increment16c6a_db.py` | `1a390fd5fa356f61bf0f0cffb1b5a4c1b330f33fd0cd86bfc2cbeda62ad388a1` |
| `tests/test_increment16c7.py` | `281ef76d6d2c96783a1522ee519602e9541b4b7dc42c54385e0d9319d77fbfcb` |
| `tests/test_increment16c7_db.py` | `9ddcee2715066fb14162d4c181074575d6be7ab61ac64055ae8802fcf1333ea1` |
| `tests/test_increment16c8b_db.py` | `cf91c431916903c48b4a046ade00404bd3c10064814f76cfc6cef27eb0d9031c` |
| `tests/test_increment16c8c_db.py` | `78c722ecaea078558ce8bd269fabba91297b58756808e6c663b68e23ca0a74ca` |
| `tests/test_increment16c8d_db.py` | `511d614b5455ec666ae5b1a8a8b8edef56756b900996a2e77b9748df8e6f6d33` |
| `tests/test_increment16c_db.py` | `e9b8d15115084f7c5a77ae63207e04cb46d6c4938f3c83d49be2e6960ce0ac20` |
| `tests/test_index.py` | `9e3b0860a992cb944ba7dffeebf462d63f5ded3c91f7e228f3aca42a62f57254` |
| `tests/test_keys.py` | `82390704daea4e7364c510a56e0aef3ffd345a612cb2c7fda238ff7dfaa9df7c` |
| `tests/test_migration_contract.py` | `6ddeb5578187ba5c3e543a55ccf0f01a2832f140e633c8507c6d0cd0641d7b5b` |
| `tests/test_objectstore.py` | `2389767abce6a6c27729b58d36169e75b8d2a203f64c3a6c60edf276c029cbff` |
| `tests/test_overview.py` | `c5b7588024e1720cb47a16b34ca20e2c6d6beaf4d54d9a53e274721bcc1f6155` |
| `tests/test_p47.py` | `603e7abc5bc5752749962b4cb107ea060a0a329e702191f21d98407092a893f6` |
| `tests/test_recovery_log.py` | `ef7e9d71789aca952c750b84e5f92d88e2d4f763114253f3d2ae16dc67a3b047` |
| `tests/test_replica.py` | `3f8358bd339e31382690bcb7ed83dccd35a081dcf1c3765102bdd80f1bd3663a` |
| `tests/test_worker_leases_db.py` | `b3610dd5712579038b449703014487e1b1a0ead1ebb92fba9ce87f6e67fa957d` |
