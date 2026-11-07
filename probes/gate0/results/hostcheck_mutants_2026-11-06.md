# Host check mutant run, 6 November 2026

Run by Claude (AI, Opus 5.5) with `python3 -B tools/hostcheck/mutants.py` on the pilot host, Python 3.10.12, against:

- `tools/hostcheck/upms_hostcheck.py` `897082d62655b349822286d03097c398930f5ee92d55773d3e7881051a673dc5`
- `tools/hostcheck/test_upms_hostcheck.py` `c5e8e55579e349df7caf59508dee7e75f831753bae68e6a819e16166a23182d4`
- `tools/hostcheck/TEST_MATRIX.md` `69df0a0906ff0f7f8c77e2f5bfe32cb76fc65b573333496bcbd316cb935c898f`
- `tools/hostcheck/mutants.py` `d741ae8b7c9e9cca50c827716f130ef3bbbdbc08a023e6b4e752dca2a72c7338`

Output, verbatim (exit status 0). Each scored line lists every failure as test, kind, phase (setup, body or teardown) and exception; a hang is shown as `caught (hung)`.

```
control: unchanged checker passes (110 tests)
classifier ok: a module import failure (unittest names it _FailedTest) -> harness: a module failed to load
classifier ok: a syntax error in the checker -> harness: no outcome was recorded
classifier ok: a missing test asset (only the matrix test fails) -> harness: no failure inside a behavioral test body (test_matrix_names_real_tests in body)
classifier ok: a setup failure before the checker is called, count kept -> harness: no failure inside a behavioral test body (test_zram_identified_by_number_not_name in setup)
classifier ok: a teardown failure after the test passed, count kept -> harness: no failure inside a behavioral test body (test_zram_identified_by_number_not_name in teardown)
classifier ok: a genuine behavioral failure (zram by basename) -> caught
classifier ok: a checker exception inside a test body -> caught
caught: zram by basename; 110 tests ran; test_zram_identified_by_number_not_name FAIL in body (AssertionError)
caught: file named zram skips file branch; 110 tests ran; test_file_named_like_zram_is_a_file FAIL in body (AssertionError)
caught: ambiguous stack picks first; 110 tests ran; test_ambiguous_stack_unknown FAIL in body (AssertionError)
caught: longest prefix, first wins; 110 tests ran; test_ambiguous_or_malformed_table_unknown FAIL in body (AssertionError); test_ambiguous_stack_unknown FAIL in body (AssertionError); test_ancestor_overmount_hides_descendant FAIL in body (AssertionError); test_stacked_mount_visible_one FAIL in body (AssertionError)
caught: non-strict resolution; 110 tests ran; test_inaccessible_link_unknown FAIL in body (AssertionError)
caught: empty state as OK; 110 tests ran; test_state_empty_or_odd_unknown FAIL in body (AssertionError); test_each_source_malformed FAIL in body (AssertionError)
caught: malformed kexec as OK; 110 tests ran; test_malformed_values_unknown FAIL in body (AssertionError); test_each_source_malformed FAIL in body (AssertionError)
caught: check process not ended; 110 tests ran; test_whole_check_process_stalled FAIL in body (AssertionError)
caught: deadline too late; 110 tests ran; test_acceptance_after_validation_crossing_deadline_rejected FAIL in body (AssertionError); test_late_result_rejected FAIL in body (AssertionError); test_one_deadline_for_all_checks FAIL in body (AssertionError); test_pending_termination_does_not_hold_the_report FAIL in body (AssertionError); test_reaper_start_failure_keeps_report FAIL in body (AssertionError); test_supervisor_delayed_past_deadline_accepts_nothing FAIL in body (AssertionError); test_whole_check_process_stalled FAIL in body (AssertionError)
caught: unreadable marker ignored; 110 tests ran; test_unreadable_marker_location_unknown FAIL in body (AssertionError)
caught: primary group dropped; 110 tests ran; test_admins_named_and_primary FAIL in body (AssertionError)
caught: searched locations not listed; 110 tests ran; test_none_info_lists_locations FAIL in body (AssertionError)
caught: bytecode allowed; 110 tests ran; test_bytecode_suppressed_first FAIL in body (AssertionError)
caught: non-block node accepted; 110 tests ran; test_real_nodes FAIL in body (AssertionError)
caught: later duplicate result overrides; 110 tests ran; test_first_result_kept_and_garbage_ignored FAIL in body (AssertionError)
caught: actions not required; 110 tests ran; test_every_warning_and_unknown_has_an_action FAIL in body (AssertionError)
caught: backup limitation dropped; 110 tests ran; test_backups FAIL in body (AssertionError)
caught: acceptance not checked after validation; 110 tests ran; test_acceptance_after_validation_crossing_deadline_rejected FAIL in body (AssertionError)
caught: over-long message accepted; 110 tests ran; test_oversized_messages_rejected FAIL in body (AssertionError)
caught: over-full message accepted; 110 tests ran; test_oversized_messages_rejected FAIL in body (AssertionError)
caught: reaper start failure unhandled; 110 tests ran; test_next_run_does_not_wait_for_a_still_pending_process ERROR in body (RuntimeError); test_reaper_start_failure_keeps_report ERROR in body (RuntimeError)
caught: pending noted only with a timeout; 110 tests ran; test_pending_after_every_result_is_noted FAIL in body (AssertionError)
caught: uncollected processes never retried; 110 tests ran; test_reaper_start_failure_keeps_report FAIL in body (AssertionError)
caught: decoder failure aborts the report; 110 tests ran; test_deeply_nested_message_rejected ERROR in body (RecursionError)
caught: priority with repeated signs accepted; 110 tests ran; test_malformed_rows_beside_reassuring_inputs FAIL in body (AssertionError)
caught: extra mount fields accepted; 110 tests ran; test_mount_row_extra_field_beside_reassuring_input FAIL in body (AssertionError)
caught: swap row fields not validated; 110 tests ran; test_malformed_rows_beside_reassuring_inputs FAIL in body (AssertionError)
caught: extra account fields accepted; 110 tests ran; test_malformed_rows_beside_reassuring_inputs FAIL in body (AssertionError)
caught: empty dm identity read as plain; 110 tests ran; test_dm_uuid_empty_unknown FAIL in body (AssertionError)
caught: decoded messages not validated; 110 tests ran; test_acceptance_after_validation_crossing_deadline_rejected FAIL in body (AssertionError); test_malformed_messages_rejected ERROR in body (KeyError); test_oversized_messages_rejected FAIL in body (AssertionError)
caught: message without action accepted; 110 tests ran; test_malformed_messages_rejected FAIL in body (AssertionError)
caught: finding identity not matched to envelope; 110 tests ran; test_malformed_messages_rejected FAIL in body (AssertionError)
caught (hung): reaping holds the report
caught: descriptors leaked on fork failure; 110 tests ran; test_fork_failure_leaks_no_descriptor FAIL in body (AssertionError)
caught: truncated swap header accepted; 110 tests ran; test_each_source_malformed FAIL in body (AssertionError)
caught: malformed mount row skipped; 110 tests ran; test_each_source_malformed FAIL in body (AssertionError)
caught: account identifiers not validated; 110 tests ran; test_each_source_malformed FAIL in body (AssertionError)
caught: unestablished device name ignored; 110 tests ran; test_device_name_denied_or_malformed_unknown ERROR in body (AttributeError); test_device_name_unestablished_unknown ERROR in body (AttributeError)
```
