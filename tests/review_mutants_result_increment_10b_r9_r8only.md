# Mutant run: increment 10b round-nine test repair (c10b_r8 only), Unix sockets, model bound

- Time: 2026-11-25T11:37:43+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 1 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `f2cca722fab17e50f0f918082081a123ad2ba876ca0e154b4e81db807ef52f18`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run in this shard (recorded by shard 1 of this run)
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c10b_r8_failing_candidate_erases_matches` | R8-A01: a failing candidate refuses the offer, never erases healthy matches | `upms/coordination.py` | `8981074025aa` | `test_T55_R8A01_failing_candidate_refuses_and_never_erases_a_healthy_match` | `tests.test_increment10b_db.RoundEightLabels` | test_T55_R8A01_failing_candidate_refuses_and_never_erases_a_healthy_match (tests.test_increment10b_db.RoundEightLabels) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
