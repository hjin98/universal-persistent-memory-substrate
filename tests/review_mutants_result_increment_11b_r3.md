# Mutant run: increment 11b at 4a37bd4, the round-four (third Claude review) discover repairs, Unix sockets, model and pinned tokenizer bound

- Time: 2026-11-28T03:47:50+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 8 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `d818dbaf67c166e8d55a8123d8e0c1ba95056cbbc35f6bc033cdba554156f1ae`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run in this shard (recorded by shard 1 of this run)
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c11b_r3_merge_request_only` | F-11B-R3-01: a narrowing's counts keep the root's filters | `upms/discover.py` | `eff9d0df6761` | `test_R3_01_a_narrowing_keeps_the_roots_filters_inside_its_cells` | `tests.test_increment11b_db.RepairsThree` | test_R3_01_a_narrowing_keeps_the_roots_filters_inside_its_cells (tests.test_increment11b_db.RepairsThree); test_R3_03_past_the_listed_cells_both_counts_are_offered (tests.test_increment11b_db.RepairsThree) | **killed** |
| `c11b_r3_earlier_start` | F-11B-R3-01: a merged time range starts at the later start | `upms/discover.py` | `1111b99f9eb7` | `test_R3_01_a_narrowing_takes_the_later_start_and_the_earlier_end` | `tests.test_increment11b_db.RepairsThree` | test_R3_01_a_narrowing_takes_the_later_start_and_the_earlier_end (tests.test_increment11b_db.RepairsThree) | **killed** |
| `c11b_r3_later_end` | F-11B-R3-01: a merged time range ends at the earlier end | `upms/discover.py` | `2e70034bf669` | `test_R3_01_a_narrowing_takes_the_later_start_and_the_earlier_end` | `tests.test_increment11b_db.RepairsThree` | test_R3_01_a_narrowing_keeps_the_roots_filters_inside_its_cells (tests.test_increment11b_db.RepairsThree); test_R3_01_a_narrowing_takes_the_later_start_and_the_earlier_end (tests.test_increment11b_db.RepairsThree) | **killed** |
| `c11b_r3_local_month` | F-11B-R3-01: cells are by UTC month | `upms/discover.py` | `f8e9e5708468` | `test_R3_01_months_are_utc_months` | `tests.test_increment11b_db.RepairsThree` | test_R3_01_months_are_utc_months (tests.test_increment11b_db.RepairsThree) | **killed** |
| `c11b_r3_absent_cell_exact` | F-11B-R3-01: a cell missing from a stopped narrowed count is unknown | `upms/discover.py` | `34daeb7299d4` | `test_R3_01_a_partly_stopped_narrowed_count_leaves_its_sizes_unknown` | `tests.test_increment11b_db.RepairsThree` | test_R3_01_a_partly_stopped_narrowed_count_leaves_its_sizes_unknown (tests.test_increment11b_db.RepairsThree) | **killed** |
| `c11b_r3_zero_unknown_dropped` | F-11B-R3-01: a cell left at 0 but not exact is still listed | `upms/discover.py` | `4448823f411d` | `test_R3_01_a_partly_stopped_narrowed_count_leaves_its_sizes_unknown` | `tests.test_increment11b_db.RepairsThree` | test_R3_01_a_partly_stopped_narrowed_count_leaves_its_sizes_unknown (tests.test_increment11b_db.RepairsThree) | **killed** |
| `c11b_r3_no_final_check` | F-I11AR2-01: discover's coordination count checks the deadline at its end | `upms/discover.py` | `689eaa68814a` | `test_F_I11AR2_01_trailing_hidden_rows_leave_a_stopped_count_unchanged` | `tests.test_increment11b_db.RepairsThreeHidden` | test_F_I11AR2_01_trailing_hidden_rows_leave_a_stopped_count_unchanged (tests.test_increment11b_db.RepairsThreeHidden) | **killed** |
| `c11b_r3_root_call_only` | F-11B-R3-03: both the root and the narrowed counts are offered | `upms/discover.py` | `2ba6a4c9d9ee` | `test_R3_03_past_the_listed_cells_both_counts_are_offered` | `tests.test_increment11b_db.RepairsThree` | test_R3_03_past_the_listed_cells_both_counts_are_offered (tests.test_increment11b_db.RepairsThree) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
