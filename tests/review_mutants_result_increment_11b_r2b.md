# Mutant run: increment 11b at 5fee060 with the strengthened language test (c11b_r2_language_case), Unix sockets, model and pinned tokenizer bound

- Time: 2026-11-27T21:01:26+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 1 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `9ec95d850be21b15d30062a10e1d205c41b6096a324f4677b8ac410e602592dd`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run in this shard (recorded by shard 1 of this run)
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c11b_r2_language_case` | F-11B-R2-08: languages are compared case-blind in a narrowing | `upms/discover.py` | `96bf12296dff` | `test_R2_05_a_narrowing_inside_a_filtered_root_and_utc_months` | `tests.test_increment11b_db.RepairsTwo` | test_R2_05_a_narrowing_inside_a_filtered_root_and_utc_months (tests.test_increment11b_db.RepairsTwo) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
