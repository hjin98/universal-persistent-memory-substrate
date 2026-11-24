# Mutant rerun over Unix sockets: the two SocketBarrier mutants after the skip-probe fix

- Time: 2026-11-24T06:26:10+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 2 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `373e5c6a2ec97868dc5f3b08f25b3ae1e301ff4598be5ca2877311470a6a12e4`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: passed, 637 tests (the whole suite)
- Tests run per mutant: the modules defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c13b_wait_for_sending` | T02(b–d), X15: await sending and uncertain rights | `upms/lifecycle.py` | `06e0ed0bcfd3` | `test_T02b_X15_sending_deadline_pending_retries_after_send`, `test_T02d_X15_control_loss_waits_through_resumed_output_until_exit` | `tests.test_lifecycle` | test_T02b_X15_sending_deadline_pending_retries_after_send (tests.test_lifecycle.ReleaseBarrier); test_T02c_X15_owner_exit_aborts_after_partial_write (tests.test_lifecycle.SocketBarrier); test_T02d_X15_control_loss_waits_through_resumed_output_until_exit (tests.test_lifecycle.SocketBarrier) | **killed** |
| `c13b_uncertain_nonblocking` | T02(d), X15: control loss does not prove output stopped | `upms/release.py` | `8b6ff5e2ef44` | `test_T02d_X15_control_loss_waits_through_resumed_output_until_exit` | `tests.test_lifecycle` | test_T02d_X15_control_loss_waits_through_resumed_output_until_exit (tests.test_lifecycle.SocketBarrier) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
