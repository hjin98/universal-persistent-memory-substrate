# Review-repair mutant run

- Time: 2026-11-23T12:24:29+00:00
- Runner: `tests/review_mutants.py` (definitions there)
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `26d3c5b1452f87c7d7623d90063ae0e222b0b33c078416e679e7c424e7319d25`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: passed, 448 tests
- Tests run per mutant: `tests.test_index`

| Mutant | Finding | File | Edits digest | Intended test | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- |
| `c9_worker_core_connection` | S-1 V-67: the real worker logs in as upms_worker | `upms/config.py` | `a61fc2de219b` | `test_S1_live_worker_SQL_role_and_CLI_rebuild` | test_S1_live_worker_SQL_role_and_CLI_rebuild (tests.test_index.WorkerRole) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
