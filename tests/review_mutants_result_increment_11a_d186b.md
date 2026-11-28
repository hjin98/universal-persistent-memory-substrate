# Mutant run: increment 11a, the renamed structure size (g_ref) over ea0fc53, with their mutants, Unix sockets, model and pinned tokenizer bound

- Time: 2026-11-28T11:06:38+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 3 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `c073348599598c64992b33d3461f50113f58f8b22eb74a34167e116df47ede35`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run in this shard; the control is the module run beside it, .dev/logs/i11r_d186c_mod.log
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c8b_allowance_unchecked` | §10.10: the task allowance is drawn down at the commit | `upms/release.py` | `653f66761434` | `test_the_task_allowance_bounds_what_one_task_releases` | `tests.test_skeleton.Expand` | test_the_task_allowance_bounds_what_one_task_releases (tests.test_skeleton.Expand) | **killed** |
| `c11a_d186_allowance_memory_only` | D-186: the task allowance is charged with memory text and structure | `upms/release.py` | `3c2c2585cd27` | `test_D186_2_the_task_allowance_is_charged_with_memory_text_and_structure` | `tests.test_increment11a_db.OwnerD186` | test_D186_2_the_task_allowance_is_charged_with_memory_text_and_structure (tests.test_increment11a_db.OwnerD186) | **killed** |
| `c11a_d186_g_ref_unrecorded` | D-186: the release record stores the structure part's size | `upms/release.py` | `a683338b8de5` | `test_D186_1_a_one_item_orientation_answer_is_served` | `tests.test_increment11a_db.OwnerD186` | test_D186_1_a_one_item_orientation_answer_is_served (tests.test_increment11a_db.OwnerD186); test_D186_2_the_task_allowance_is_charged_with_memory_text_and_structure (tests.test_increment11a_db.OwnerD186) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
- `c11a_r7_hidden_count` (R6-1, R7-1): Checking the coordination scan's deadline at every row, hidden ones too, instead of once before the rows and at readable rows: since F-I11AR2-01 the scan checks once more at its end, and the deadline is a monotonic clock, so a stop at a hidden row answers as the original's stop at the next readable row or at the end (no readable row passes in between, and hidden rows add nothing). Only the number of clock reads differs. The answer's independence from hidden rows is still tested by `RepairsSix.test_R6_1_R7_1_...` and `AstraTwo`.
