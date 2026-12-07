# Mutant rerun: c16c8f_r3_bk6_l0_drops_warning in revM9

- Time: 2026-12-07T00:48:27+00:00
- Runner: `.dev/wip/i16c/m8/mutdriver_merged.py` (from `.dev/wip/c14s/mutdriver.py`) over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: rerun of c16c8f_r3_bk6_l0_drops_warning ; shard 1 of 1: 1 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `57491893a13772d7ea5852d3f8c8718b52957f0d435ab1eba1cf485ba074b568`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run in this shard; see the main merged-tip run
- Tests run per mutant: the modules defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c16c8f_r3_bk6_l0_drops_warning` | BK-6 L0 includes the single protection warning | `upms/overview.py` | `41991402deb4` | `test_BK6_remote_failure_and_staleness_reach_cli_status_and_budgeted_l0` | `tests.test_increment16c8e_db` | test_BK6_remote_failure_and_staleness_reach_cli_status_and_budgeted_l0 (tests.test_increment16c8e_db.RemoteProtectionConsumers) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
- `c11a_r7_hidden_count` (R6-1, R7-1): Checking the coordination scan's deadline at every row, hidden ones too, instead of once before the rows and at readable rows: since F-I11AR2-01 the scan checks once more at its end, and the deadline is a monotonic clock, so a stop at a hidden row answers as the original's stop at the next readable row or at the end (no readable row passes in between, and hidden rows add nothing). Only the number of clock reads differs. The answer's independence from hidden rows is still tested by `RepairsSix.test_R6_1_R7_1_...` and `AstraTwo`.
