# Review-repair mutant run

- Time: 2026-11-24T01:44:46+00:00
- Runner: `tests/review_mutants.py` (definitions there)
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `9b7ae7f7d6ea64505a049f5a334baf4d8e048ea5ff0631a1f667d34ed206c509`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport TCP 127.0.0.1
- Control run: passed, 470 tests
- Tests run per mutant: `tests.test_index_e2`

| Mutant | Finding | File | Edits digest | Intended test | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- |
| `c10a_rendering_release_classes_dropped` | D4 §8.1: rendering inherits released classes | `upms/capture.py` | `219ea20382d9` | `test_T163_inherits_released_classes_beyond_the_copied_span` | test_T163_inherits_released_classes_beyond_the_copied_span (tests.test_index_e2.RenderingSourceClasses) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
