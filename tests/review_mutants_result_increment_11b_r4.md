# Mutant run: increment 11b over 8abdc0a, the repairs of the fourth Claude review and two re-anchored mutants, Unix sockets, model and pinned tokenizer bound

- Time: 2026-11-28T21:32:14+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 9 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `1c09c63b134e23665da2d95b24b82de1f3dc4ec34ae1c4bfcb94662e55512f0e`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run in this shard; the control is the module run beside it, .dev/logs/i11b_r4_mod.log
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c11b_r3_root_call_only` | F-11B-R3-03: both the root and the narrowed counts are offered | `upms/discover.py` | `6ca5a02082c3` | `test_R3_03_past_the_listed_cells_both_counts_are_offered` | `tests.test_increment11b_db.RepairsThree` | test_R3_03_past_the_listed_cells_both_counts_are_offered (tests.test_increment11b_db.RepairsThree) | **killed** |
| `c11b_r3s_unbounded` | F-11B-R3-01: later pages count the unexplored parts to the first page's position | `upms/search.py` | `d9454634194b` | `test_R3_01_a_write_between_pages_leaves_the_unexplored_size_unchanged` | `tests.test_increment11b_db.RepairsThreeSearch` | test_R3_01_a_write_between_pages_leaves_the_unexplored_size_unchanged (tests.test_increment11b_db.RepairsThreeSearch) | **killed** |
| `c11b_r4_unexplored_no_task` | F-11B-R4-01: a narrowing's unexplored calls keep the search's task (D4 §10.3) | `upms/search.py` | `f865cf6db0f5` | `test_R4_01_a_narrowings_unexplored_calls_keep_the_task` | `tests.test_increment11b_db.RepairsFour` | test_R4_01_a_narrowings_unexplored_calls_keep_the_task (tests.test_increment11b_db.RepairsFour) | **killed** |
| `c11b_r4_template_no_task` | F-11B-R4-01: discover's narrowing template keeps the task | `upms/discover.py` | `de940b225d1f` | `test_R4_01_discover_offers_its_template_and_continuation_with_the_task` | `tests.test_increment11b_db.RepairsFour` | test_R4_01_discover_offers_its_template_and_continuation_with_the_task (tests.test_increment11b_db.RepairsFour) | **killed** |
| `c11b_r4_recovery_no_task` | F-11B-R4-01: discover's recovery keeps the task | `upms/discover.py` | `8a2dd317b5f4` | `test_R4_01_a_recovery_keeps_the_task` | `tests.test_increment11b_db.RepairsFour` | test_R4_01_a_recovery_keeps_the_task (tests.test_increment11b_db.RepairsFour) | **killed** |
| `c11b_r4_no_margin` | F-11B-R4-02: discover's recovery allows the re-issue margin (R-36) | `upms/discover.py` | `3f37719a6a5e` | `test_R4_01_a_recovery_keeps_the_task` | `tests.test_increment11b_db.RepairsFour` | test_R4_01_a_recovery_keeps_the_task (tests.test_increment11b_db.RepairsFour) | **killed** |
| `c11b_r4_allowance_ignored` | F-11B-R4-02: a page the task allowance cannot hold is the owner's escalation | `upms/discover.py` | `8880974b6a0e` | `test_R4_02_a_page_the_task_allowance_cannot_hold_is_the_owners_escalation` | `tests.test_increment11b_db.RepairsFour` | test_R4_02_a_page_the_task_allowance_cannot_hold_is_the_owners_escalation (tests.test_increment11b_db.RepairsFour) | **killed** |
| `c11b_r4_over_class_offered` | F-11B-R4-02: a page over the class limit has no executable call | `upms/discover.py` | `a074d89985e3` | `test_R4_02_a_page_over_the_class_limit_offers_no_call` | `tests.test_increment11b_db.RepairsFour` | test_R4_02_a_page_over_the_class_limit_offers_no_call (tests.test_increment11b_db.RepairsFour) | **killed** |
| `c11b_r4_unexplored_within` | F-11B-R4-03: the unexplored counts stay within the held right's scopes | `upms/search.py` | `c3763f03a652` | `test_R4_03_a_narrowings_unexplored_counts_stay_within_the_held_right` | `tests.test_increment11b_db.RepairsFour` | test_R4_03_a_narrowings_unexplored_counts_stay_within_the_held_right (tests.test_increment11b_db.RepairsFour) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
- `c11a_r7_hidden_count` (R6-1, R7-1): Checking the coordination scan's deadline at every row, hidden ones too, instead of once before the rows and at readable rows: since F-I11AR2-01 the scan checks once more at its end, and the deadline is a monotonic clock, so a stop at a hidden row answers as the original's stop at the next readable row or at the end (no readable row passes in between, and hidden rows add nothing). Only the number of clock reads differs. The answer's independence from hidden rows is still tested by `RepairsSix.test_R6_1_R7_1_...` and `AstraTwo`.
