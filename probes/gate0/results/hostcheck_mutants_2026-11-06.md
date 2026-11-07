# Host check mutant run, 6 November 2026

Run by Claude (AI, Opus 5.5) with `python3 -B tools/hostcheck/mutants.py` on the pilot host, Python 3.10.12, against:

- `tools/hostcheck/upms_hostcheck.py` `897082d62655b349822286d03097c398930f5ee92d55773d3e7881051a673dc5`
- `tools/hostcheck/test_upms_hostcheck.py` `c5e8e55579e349df7caf59508dee7e75f831753bae68e6a819e16166a23182d4`
- `tools/hostcheck/TEST_MATRIX.md` `69df0a0906ff0f7f8c77e2f5bfe32cb76fc65b573333496bcbd316cb935c898f`
- `tools/hostcheck/mutants.py` `2b3fb8f817f5b364f40cd3765095229f6d64dd160339df6d7c875bb7b8d16892`

Output, verbatim (exit status 0). Each scored line names the tests whose body failure recurred against the mutant and vanished against the unchanged checker, then lists every failure of the full run as test, kind, phase, exception and the last line of its traceback; a hang is shown as `caught (hung)`.

```
control: unchanged checker passes (110 tests)
classifier ok: a module import failure (unittest names it _FailedTest) -> harness: a module failed to load
classifier ok: a syntax error in the checker -> harness: no outcome was recorded
classifier ok: a missing test asset (only the matrix test fails) -> harness: no failure inside a behavioral test body (test_matrix_names_real_tests in body)
classifier ok: a setup failure before the checker is called, count kept -> harness: no failure inside a behavioral test body (test_zram_identified_by_number_not_name in setup)
classifier ok: a teardown failure after the test passed, count kept -> harness: no failure inside a behavioral test body (test_zram_identified_by_number_not_name in teardown)
classifier ok: a skipped body followed by a teardown failure -> harness: no failure inside a behavioral test body (test_zram_identified_by_number_not_name in teardown)
classifier ok: a one-time fixture failure inside the body, unchanged checker -> harness: no body failure recurs, with the same kind and exception, against the mutant while absent against the unchanged checker
classifier ok: a one-time fixture failure inside the body, before the checker is called, with a mutant -> harness: no body failure recurs, with the same kind and exception, against the mutant while absent against the unchanged checker
classifier ok: a fixture failure inside the body that occurs with the unchanged checker too -> harness: no body failure recurs, with the same kind and exception, against the mutant while absent against the unchanged checker
classifier ok: a genuine behavioral failure (zram by basename) -> caught by test_zram_identified_by_number_not_name
classifier ok: a genuine behavioral failure followed by a teardown failure -> caught by test_zram_identified_by_number_not_name
classifier ok: a checker exception inside a test body -> caught by test_absent_sources_unknown, test_each_source_denied, test_each_source_malformed, test_malformed_values_unknown, test_mount_row_extra_field_beside_reassuring_input, test_no_write_or_process, test_ptrace, test_ptrace_missing_unknown, test_valid_baseline
caught by test_zram_identified_by_number_not_name: zram by basename; 110 tests ran; test_zram_identified_by_number_not_name FAIL in body (AssertionError: + ['WARN'])
caught by test_file_named_like_zram_is_a_file: file named zram skips file branch; 110 tests ran; test_file_named_like_zram_is_a_file FAIL in body (AssertionError: + ['WARN'])
caught by test_ambiguous_stack_unknown: ambiguous stack picks first; 110 tests ran; test_ambiguous_stack_unknown FAIL in body (AssertionError: + UNKNOWN)
caught by test_ambiguous_or_malformed_table_unknown, test_ambiguous_stack_unknown, test_ancestor_overmount_hides_descendant, test_stacked_mount_visible_one: longest prefix, first wins; 110 tests ran; test_ambiguous_or_malformed_table_unknown FAIL in body (AssertionError: + UNKNOWN); test_ambiguous_stack_unknown FAIL in body (AssertionError: + UNKNOWN); test_ancestor_overmount_hides_descendant FAIL in body (AssertionError: + WARN); test_stacked_mount_visible_one FAIL in body (AssertionError: + WARN)
caught by test_inaccessible_link_unknown: non-strict resolution; 110 tests ran; test_inaccessible_link_unknown FAIL in body (AssertionError: ?   ++++ ^^)
caught by test_each_source_malformed, test_state_empty_or_odd_unknown: empty state as OK; 110 tests ran; test_state_empty_or_odd_unknown FAIL in body (AssertionError: + ['UNKNOWN'] : ''); test_each_source_malformed FAIL in body (AssertionError: AssertionError: 'UNKNOWN' not found in ['OK'] : /sys/power/state)
caught by test_each_source_malformed, test_malformed_values_unknown: malformed kexec as OK; 110 tests ran; test_malformed_values_unknown FAIL in body (AssertionError: ?              ++++ ^^); test_each_source_malformed FAIL in body (AssertionError: AssertionError: 'UNKNOWN' not found in ['INFO', 'OK'] : /sys/kernel/kexec_crash_loaded)
caught by test_whole_check_process_stalled: check process not ended; 110 tests ran; test_whole_check_process_stalled FAIL in body (AssertionError: AssertionError: True is not false)
caught by test_acceptance_after_validation_crossing_deadline_rejected, test_late_result_rejected, test_one_deadline_for_all_checks, test_pending_termination_does_not_hold_the_report, test_reaper_start_failure_keeps_report, test_supervisor_delayed_past_deadline_accepts_nothing, test_whole_check_process_stalled: deadline too late; 110 tests ran; test_acceptance_after_validation_crossing_deadline_rejected FAIL in body (AssertionError: AssertionError: False is not true); test_late_result_rejected FAIL in body (AssertionError: + ['UNKNOWN']); test_one_deadline_for_all_checks FAIL in body (AssertionError: AssertionError: 1.510569799997029 not less than 0.9); test_pending_termination_does_not_hold_the_report FAIL in body (AssertionError: AssertionError: 1.7030883189945598 not less than 1.0); test_reaper_start_failure_keeps_report FAIL in body (AssertionError: AssertionError: 1.7035383190013818 not less than 1.0); test_supervisor_delayed_past_deadline_accepts_nothing FAIL in body (AssertionError: AssertionError: False is not true); test_whole_check_process_stalled FAIL in body (AssertionError: AssertionError: 3.013185729003453 not less than 1.5)
caught by test_unreadable_marker_location_unknown: unreadable marker ignored; 110 tests ran; test_unreadable_marker_location_unknown FAIL in body (AssertionError: AssertionError: 'UNKNOWN' not found in ['OK', 'INFO'])
caught by test_admins_named_and_primary: primary group dropped; 110 tests ran; test_admins_named_and_primary FAIL in body (AssertionError: AssertionError: 'bob' not found in 'Other accounts in the sudo, wheel or admin group: alice')
caught by test_none_info_lists_locations: searched locations not listed; 110 tests ran; test_none_info_lists_locations FAIL in body (AssertionError: AssertionError: '/tmp/claude-1000/hchomemag_medm/no-such-records' not found in 'No session records of the known agent ru)
caught by test_bytecode_suppressed_first: bytecode allowed; 110 tests ran; test_bytecode_suppressed_first FAIL in body (AssertionError: ?                           ^^^)
caught by test_real_nodes: non-block node accepted; 110 tests ran; test_real_nodes FAIL in body (AssertionError: AssertionError: '1:3' is not None)
caught by test_first_result_kept_and_garbage_ignored: later duplicate result overrides; 110 tests ran; test_first_result_kept_and_garbage_ignored FAIL in body (AssertionError: + ['first'])
caught by test_every_warning_and_unknown_has_an_action: actions not required; 110 tests ran; test_every_warning_and_unknown_has_an_action FAIL in body (AssertionError: AssertionError: ValueError not raised)
caught by test_backups: backup limitation dropped; 110 tests ran; test_backups FAIL in body (AssertionError: AssertionError: 'not excluded' not found in '')
caught by test_acceptance_after_validation_crossing_deadline_rejected: acceptance not checked after validation; 110 tests ran; test_acceptance_after_validation_crossing_deadline_rejected FAIL in body (AssertionError: AssertionError: False is not true)
caught by test_oversized_messages_rejected: over-long message accepted; 110 tests ran; test_oversized_messages_rejected FAIL in body (AssertionError: Diff is 65564 characters long. Set self.maxDiff to None to see it.)
caught by test_oversized_messages_rejected: over-full message accepted; 110 tests ran; test_oversized_messages_rejected FAIL in body (AssertionError: Diff is 726 characters long. Set self.maxDiff to None to see it.)
caught by test_next_run_does_not_wait_for_a_still_pending_process, test_reaper_start_failure_keeps_report: reaper start failure unhandled; 110 tests ran; test_next_run_does_not_wait_for_a_still_pending_process ERROR in body (RuntimeError: RuntimeError: can't start new thread); test_reaper_start_failure_keeps_report ERROR in body (RuntimeError: RuntimeError: can't start new thread)
caught by test_pending_after_every_result_is_noted: pending noted only with a timeout; 110 tests ran; test_pending_after_every_result_is_noted FAIL in body (AssertionError: AssertionError: False is not true)
caught by test_reaper_start_failure_keeps_report: uncollected processes never retried; 110 tests ran; test_reaper_start_failure_keeps_report FAIL in body (AssertionError: AssertionError: 6491 unexpectedly found in {6491})
caught by test_deeply_nested_message_rejected: decoder failure aborts the report; 110 tests ran; test_deeply_nested_message_rejected ERROR in body (RecursionError: RecursionError: maximum recursion depth exceeded while decoding a JSON array from a unicode string)
caught by test_malformed_rows_beside_reassuring_inputs: priority with repeated signs accepted; 110 tests ran; test_malformed_rows_beside_reassuring_inputs FAIL in body (AssertionError: + ['UNKNOWN'] : /dev/mapper/cryptswap partition 1024 0 --2)
caught by test_mount_row_extra_field_beside_reassuring_input: extra mount fields accepted; 110 tests ran; test_mount_row_extra_field_beside_reassuring_input FAIL in body (AssertionError: + UNKNOWN)
caught by test_malformed_rows_beside_reassuring_inputs: swap row fields not validated; 110 tests ran; test_malformed_rows_beside_reassuring_inputs FAIL in body (AssertionError: + ['UNKNOWN'] : /dev/mapper/cryptswap partition not-a-size 0 -2)
caught by test_malformed_rows_beside_reassuring_inputs: extra account fields accepted; 110 tests ran; test_malformed_rows_beside_reassuring_inputs FAIL in body (AssertionError: + ['UNKNOWN'] : sudo:x:27::alice)
caught by test_dm_uuid_empty_unknown: empty dm identity read as plain; 110 tests ran; test_dm_uuid_empty_unknown FAIL in body (AssertionError: + UNKNOWN)
caught by test_acceptance_after_validation_crossing_deadline_rejected, test_malformed_messages_rejected, test_oversized_messages_rejected: decoded messages not validated; 110 tests ran; test_acceptance_after_validation_crossing_deadline_rejected FAIL in body (AssertionError: AssertionError: False is not true); test_malformed_messages_rejected ERROR in body (KeyError: KeyError: 'findings'); test_oversized_messages_rejected FAIL in body (AssertionError: Diff is 726 characters long. Set self.maxDiff to None to see it.)
caught by test_malformed_messages_rejected: message without action accepted; 110 tests ran; test_malformed_messages_rejected FAIL in body (AssertionError: + ['good'])
caught by test_malformed_messages_rejected: finding identity not matched to envelope; 110 tests ran; test_malformed_messages_rejected FAIL in body (AssertionError: + ['good'])
caught (hung): reaping holds the report
caught by test_fork_failure_leaks_no_descriptor: descriptors leaked on fork failure; 110 tests ran; test_fork_failure_leaks_no_descriptor FAIL in body (AssertionError: AssertionError: 16 != 6)
caught by test_each_source_malformed: truncated swap header accepted; 110 tests ran; test_each_source_malformed FAIL in body (AssertionError: AssertionError: 'UNKNOWN' not found in ['OK'] : /proc/swaps)
caught by test_each_source_malformed: malformed mount row skipped; 110 tests ran; test_each_source_malformed FAIL in body (AssertionError: AssertionError: 'UNKNOWN' not found in ['OK', 'INFO'] : /proc/self/mountinfo)
caught by test_each_source_malformed: account identifiers not validated; 110 tests ran; test_each_source_malformed FAIL in body (AssertionError: AssertionError: 'UNKNOWN' not found in ['INFO'] : /etc/passwd)
caught by test_device_name_denied_or_malformed_unknown, test_device_name_unestablished_unknown: unestablished device name ignored; 110 tests ran; test_device_name_denied_or_malformed_unknown ERROR in body (AttributeError: AttributeError: 'NoneType' object has no attribute 'startswith'); test_device_name_unestablished_unknown ERROR in body (AttributeError: AttributeError: 'NoneType' object has no attribute 'startswith')
```
