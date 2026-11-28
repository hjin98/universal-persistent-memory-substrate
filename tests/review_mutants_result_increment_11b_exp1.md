# Mutant run: increment 11b over e361e07, the three EXP-1 branches of the third Claude review, Unix sockets, model and pinned tokenizer bound

- Time: 2026-11-28T21:12:35+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 2 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `3b4ecc98a996401c47e637c90473b7fe01c5eced0a5406b136dce700376356d2`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run in this shard; the control is the module run at the same tree, .dev/logs/i11b_exp1_mod.log
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c11b_r3s_chunk_version_one` | F-11B-R3-01 item 7: a chunk is numbered by the served embedding version (I-210) | `upms/reads.py` | `d25a34b21772` | `test_EXP_1_chunk_identity_follows_the_served_embedding_version` | `tests.test_increment11b_db.Expand` | test_EXP_1_chunk_identity_follows_the_served_embedding_version (tests.test_increment11b_db.Expand) | **killed** |
| `c11b_r3s_chunk_section_always` | F-11B-R3-01 item 7: a chunk whose section does not fit gets its neighbours | `upms/reads.py` | `2ac0c05c6076` | `test_EXP_1_a_chunk_in_a_section_that_does_not_fit_returns_the_chunk_with_its_neighbours` | `tests.test_increment11b_db.Expand` | test_EXP_1_a_chunk_in_a_section_that_does_not_fit_returns_the_chunk_with_its_neighbours (tests.test_increment11b_db.Expand); test_EXP_1_chunk_identity_follows_the_served_embedding_version (tests.test_increment11b_db.Expand) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
- `c11a_r7_hidden_count` (R6-1, R7-1): Checking the coordination scan's deadline at every row, hidden ones too, instead of once before the rows and at readable rows: since F-I11AR2-01 the scan checks once more at its end, and the deadline is a monotonic clock, so a stop at a hidden row answers as the original's stop at the next readable row or at the end (no readable row passes in between, and hidden rows add nothing). Only the number of clock reads differs. The answer's independence from hidden rows is still tested by `RepairsSix.test_R6_1_R7_1_...` and `AstraTwo`.
