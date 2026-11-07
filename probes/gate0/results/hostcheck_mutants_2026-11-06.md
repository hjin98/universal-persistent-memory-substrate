# Host check mutant run, 6 November 2026

Run by Claude (AI, Opus 5.5) with `python3 -B tools/hostcheck/mutants.py` on the pilot host, Python 3.10.12, against:

- `tools/hostcheck/upms_hostcheck.py` `897082d62655b349822286d03097c398930f5ee92d55773d3e7881051a673dc5`
- `tools/hostcheck/test_upms_hostcheck.py` `c5e8e55579e349df7caf59508dee7e75f831753bae68e6a819e16166a23182d4`
- `tools/hostcheck/TEST_MATRIX.md` `69df0a0906ff0f7f8c77e2f5bfe32cb76fc65b573333496bcbd316cb935c898f`
- `tools/hostcheck/mutants.py` `1d2a4f9ef4c077a4da183cfd161963ba3e274b3b4b7f2f79ba26dff81603e457`

Output, verbatim (exit status 0). Each line names the tests that failed; a hang is shown as `caught (hung)`.

```
control: unchanged checker passes (110 tests)
classifier ok: a module import failure (unittest names it _FailedTest) -> harness: a module failed to load
classifier ok: a syntax error in the checker -> harness: None tests ran, the control ran 110
classifier ok: a missing test asset (only the matrix test fails) -> harness: only the matrix test failed
classifier ok: a genuine behavioral failure (zram by basename) -> caught
caught: zram by basename; 110 tests ran; failed: test_zram_identified_by_number_not_name
caught: file named zram skips file branch; 110 tests ran; failed: test_file_named_like_zram_is_a_file
caught: ambiguous stack picks first; 110 tests ran; failed: test_ambiguous_stack_unknown
caught: longest prefix, first wins; 110 tests ran; failed: test_ambiguous_or_malformed_table_unknown, test_ambiguous_stack_unknown, test_ancestor_overmount_hides_descendant, test_stacked_mount_visible_one
caught: non-strict resolution; 110 tests ran; failed: test_inaccessible_link_unknown
caught: empty state as OK; 110 tests ran; failed: test_each_source_malformed, test_state_empty_or_odd_unknown
caught: malformed kexec as OK; 110 tests ran; failed: test_each_source_malformed, test_malformed_values_unknown
caught: check process not ended; 110 tests ran; failed: test_whole_check_process_stalled
caught: deadline too late; 110 tests ran; failed: test_acceptance_after_validation_crossing_deadline_rejected, test_late_result_rejected, test_one_deadline_for_all_checks, test_pending_termination_does_not_hold_the_report, test_reaper_start_failure_keeps_report, test_supervisor_delayed_past_deadline_accepts_nothing, test_whole_check_process_stalled
caught: unreadable marker ignored; 110 tests ran; failed: test_unreadable_marker_location_unknown
caught: primary group dropped; 110 tests ran; failed: test_admins_named_and_primary
caught: searched locations not listed; 110 tests ran; failed: test_none_info_lists_locations
caught: bytecode allowed; 110 tests ran; failed: test_bytecode_suppressed_first
caught: non-block node accepted; 110 tests ran; failed: test_real_nodes
caught: later duplicate result overrides; 110 tests ran; failed: test_first_result_kept_and_garbage_ignored
caught: actions not required; 110 tests ran; failed: test_every_warning_and_unknown_has_an_action
caught: backup limitation dropped; 110 tests ran; failed: test_backups
caught: acceptance not checked after validation; 110 tests ran; failed: test_acceptance_after_validation_crossing_deadline_rejected
caught: over-long message accepted; 110 tests ran; failed: test_oversized_messages_rejected
caught: over-full message accepted; 110 tests ran; failed: test_oversized_messages_rejected
caught: reaper start failure unhandled; 110 tests ran; failed: test_next_run_does_not_wait_for_a_still_pending_process, test_reaper_start_failure_keeps_report
caught: pending noted only with a timeout; 110 tests ran; failed: test_pending_after_every_result_is_noted
caught: uncollected processes never retried; 110 tests ran; failed: test_reaper_start_failure_keeps_report
caught: decoder failure aborts the report; 110 tests ran; failed: test_deeply_nested_message_rejected
caught: priority with repeated signs accepted; 110 tests ran; failed: test_malformed_rows_beside_reassuring_inputs
caught: extra mount fields accepted; 110 tests ran; failed: test_mount_row_extra_field_beside_reassuring_input
caught: swap row fields not validated; 110 tests ran; failed: test_malformed_rows_beside_reassuring_inputs
caught: extra account fields accepted; 110 tests ran; failed: test_malformed_rows_beside_reassuring_inputs
caught: empty dm identity read as plain; 110 tests ran; failed: test_dm_uuid_empty_unknown
caught: decoded messages not validated; 110 tests ran; failed: test_acceptance_after_validation_crossing_deadline_rejected, test_malformed_messages_rejected, test_oversized_messages_rejected
caught: message without action accepted; 110 tests ran; failed: test_malformed_messages_rejected
caught: finding identity not matched to envelope; 110 tests ran; failed: test_malformed_messages_rejected
caught (hung): reaping holds the report; not all tests ran
caught: descriptors leaked on fork failure; 110 tests ran; failed: test_fork_failure_leaks_no_descriptor
caught: truncated swap header accepted; 110 tests ran; failed: test_each_source_malformed
caught: malformed mount row skipped; 110 tests ran; failed: test_each_source_malformed
caught: account identifiers not validated; 110 tests ran; failed: test_each_source_malformed
caught: unestablished device name ignored; 110 tests ran; failed: test_device_name_denied_or_malformed_unknown, test_device_name_unestablished_unknown
```
