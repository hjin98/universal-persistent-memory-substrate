# Mutant rerun over Unix sockets: the two Unix-only survivors of the 12-to-14a run

- Time: 2026-11-24T06:08:57+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 2 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `373e5c6a2ec97868dc5f3b08f25b3ae1e301ff4598be5ca2877311470a6a12e4`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: passed, 637 tests (the whole suite)
- Tests run per mutant: the modules defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c9_worker_core_connection` | S-1 V-67: the real worker logs in as upms_worker | `upms/config.py` | `a61fc2de219b` | `test_S1_live_worker_SQL_role_and_CLI_rebuild` | `tests.test_index` | test_S1_live_worker_SQL_role_and_CLI_rebuild (tests.test_index.WorkerRole) | **killed** |
| `c13b_uncertain_nonblocking` | T02(d), X15: control loss does not prove output stopped | `upms/release.py` | `8b6ff5e2ef44` | `test_T02d_X15_control_loss_waits_through_resumed_output_until_exit` | `tests.test_lifecycle` | OK (skipped=2) | **survived** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
