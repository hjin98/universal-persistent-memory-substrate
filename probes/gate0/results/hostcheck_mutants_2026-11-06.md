# Host check mutant run, 6 November 2026

Run by Claude (AI, Opus 5.5) with `python3 -B tools/hostcheck/mutants.py` on the pilot host, Python 3.10.12, against:

- `tools/hostcheck/upms_hostcheck.py` `897082d62655b349822286d03097c398930f5ee92d55773d3e7881051a673dc5`
- `tools/hostcheck/test_upms_hostcheck.py` `c5e8e55579e349df7caf59508dee7e75f831753bae68e6a819e16166a23182d4`
- `tools/hostcheck/TEST_MATRIX.md` `69df0a0906ff0f7f8c77e2f5bfe32cb76fc65b573333496bcbd316cb935c898f`
- `tools/hostcheck/mutants.py` `ced371d25d581a4a0dbb88cea776c81525c4e6915c34242fb10a3190ee6e39b7`

Output, verbatim (exit status 0):

```
control: unchanged checker passes
killed: zram by basename, by test_zram_identified_by_number_not_name
killed: file named zram skips file branch, by test_file_named_like_zram_is_a_file
killed: ambiguous stack picks first, by test_ambiguous_stack_unknown
killed: longest prefix, first wins, by test_ambiguous_or_malformed_table_unknown, test_ambiguous_stack_unknown, test_ancestor_overmount_hides_descendant, test_stacked_mount_visible_one
killed: non-strict resolution, by test_inaccessible_link_unknown
killed: empty state as OK, by test_each_source_malformed, test_state_empty_or_odd_unknown
killed: malformed kexec as OK, by test_each_source_malformed, test_malformed_values_unknown
killed: check process not ended, by test_whole_check_process_stalled
killed: deadline too late, by test_acceptance_after_validation_crossing_deadline_rejected, test_late_result_rejected, test_one_deadline_for_all_checks, test_pending_termination_does_not_hold_the_report and 3 more
killed: unreadable marker ignored, by test_unreadable_marker_location_unknown
killed: primary group dropped, by test_admins_named_and_primary
killed: searched locations not listed, by test_none_info_lists_locations
killed: bytecode allowed, by test_bytecode_suppressed_first
killed: non-block node accepted, by test_real_nodes
killed: later duplicate result overrides, by test_first_result_kept_and_garbage_ignored
killed: actions not required, by test_every_warning_and_unknown_has_an_action
killed: backup limitation dropped, by test_backups
killed: acceptance not checked after validation, by test_acceptance_after_validation_crossing_deadline_rejected
killed: over-long message accepted, by test_oversized_messages_rejected
killed: over-full message accepted, by test_oversized_messages_rejected
killed: reaper start failure unhandled, by test_next_run_does_not_wait_for_a_still_pending_process, test_reaper_start_failure_keeps_report
killed: pending noted only with a timeout, by test_pending_after_every_result_is_noted
killed: uncollected processes never retried, by test_reaper_start_failure_keeps_report
killed: decoder failure aborts the report, by test_deeply_nested_message_rejected
killed: priority with repeated signs accepted, by test_malformed_rows_beside_reassuring_inputs
killed: extra mount fields accepted, by test_mount_row_extra_field_beside_reassuring_input
killed: swap row fields not validated, by test_malformed_rows_beside_reassuring_inputs
killed: extra account fields accepted, by test_malformed_rows_beside_reassuring_inputs
killed: empty dm identity read as plain, by test_dm_uuid_empty_unknown
killed: decoded messages not validated, by test_acceptance_after_validation_crossing_deadline_rejected, test_malformed_messages_rejected, test_oversized_messages_rejected
killed: message without action accepted, by test_malformed_messages_rejected
killed: finding identity not matched to envelope, by test_malformed_messages_rejected
killed (hung): reaping holds the report
killed: descriptors leaked on fork failure, by test_fork_failure_leaks_no_descriptor
killed: truncated swap header accepted, by test_each_source_malformed
killed: malformed mount row skipped, by test_each_source_malformed
killed: account identifiers not validated, by test_each_source_malformed
killed: unestablished device name ignored, by test_device_name_denied_or_malformed_unknown, test_device_name_unestablished_unknown
```
