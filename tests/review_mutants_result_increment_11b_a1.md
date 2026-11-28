# Mutant run: increment 11b over a6662e7, the repairs of Astra's independent round one and one re-anchored mutant, Unix sockets, model and pinned tokenizer bound

- Time: 2026-11-28T21:57:28+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 6 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `475a3f20667cc60e57ef495957bac17a2bae7b3f875a4a80089cc392ea3293c9`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run in this shard; the control is the module run beside it, .dev/logs/i11b_a1_mod.log
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c11b_r2_unindexed_not_unknown` | F-11B-11, R2-05: spans not yet indexed have unknown structure | `upms/discover.py` | `bd433434f546` | `test_R2_05_unknown_structure_counts_spans_not_yet_indexed` | `tests.test_increment11b_db.RepairsTwo` | test_R2_05_unknown_structure_counts_spans_not_yet_indexed (tests.test_increment11b_db.RepairsTwo) | **killed** |
| `c11b_a1_recovery_copies_filters` | F-I11B-01: discover's recovery names the plan, not a copy of its filters | `upms/discover.py` | `838773012296` | `test_I11B_01_a_recovery_fits_the_envelope_whatever_the_filters` | `tests.test_increment11b_db.RepairsAstraOne` | test_I11B_01_a_recovery_fits_the_envelope_whatever_the_filters (tests.test_increment11b_db.RepairsAstraOne) | **killed** |
| `c11b_a1_plan_any_session` | F-I11B-01: a plan reference names a discover plan of the caller's session | `upms/discover.py` | `ce3a847004d2` | `test_I11B_01_a_plan_reference_names_a_discover_plan_of_the_session_by_itself` | `tests.test_increment11b_db.RepairsAstraOne` | test_I11B_01_a_plan_reference_names_a_discover_plan_of_the_session_by_itself (tests.test_increment11b_db.RepairsAstraOne) | **killed** |
| `c11b_a1_watermark_only` | F-I11B-02: unknown structure counts records the served version excluded | `upms/discover.py` | `18a0d1ced736` | `test_I11B_02_a_record_the_served_version_excluded_is_unknown_structure` | `tests.test_increment11b_db.RepairsAstraOne` | test_I11B_02_a_record_the_served_version_excluded_is_unknown_structure (tests.test_increment11b_db.RepairsAstraOne) | **killed** |
| `c11b_a1_no_final_check` | F-I11B-03: the count's last check runs on every path | `upms/discover.py` | `24f4389cc6d6` | `test_I11B_03_an_event_only_count_past_its_deadline_is_budget_limited` | `tests.test_increment11b_db.RepairsAstraOne` | test_I11B_03_an_event_only_count_past_its_deadline_is_budget_limited (tests.test_increment11b_db.RepairsAstraOne) | **killed** |
| `c11b_a1_no_loop_check` | F-I11B-03: the count checks its deadline while counting | `upms/discover.py` | `cdc3bd6ac1cd` | `test_I11B_03_the_count_checks_its_deadline_while_counting` | `tests.test_increment11b_db.RepairsAstraOne` | test_I11B_03_the_count_checks_its_deadline_while_counting (tests.test_increment11b_db.RepairsAstraOne) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
- `c11a_r7_hidden_count` (R6-1, R7-1): Checking the coordination scan's deadline at every row, hidden ones too, instead of once before the rows and at readable rows: since F-I11AR2-01 the scan checks once more at its end, and the deadline is a monotonic clock, so a stop at a hidden row answers as the original's stop at the next readable row or at the end (no readable row passes in between, and hidden rows add nothing). Only the number of clock reads differs. The answer's independence from hidden rows is still tested by `RepairsSix.test_R6_1_R7_1_...` and `AstraTwo`.
