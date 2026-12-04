# Increment 16c-2 repair round four

- Time: 2026-12-04T06:44:05+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 2 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `d97652917e600608257768faa4b90e864fa9ff115a96cfd15397c8dd897dc64e`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run in this shard; Unchanged control: .dev/wip/s16c2/r4/final-16c.log. Intended test-body attribution: .dev/wip/s16c2/r4/mutants-bodies.json.
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c16c_r4_count_overlapping_spans_twice` | R3-01: only the first compatible segment owns a span | `upms/index.py` | `f4cafee86738` | `test_R3_01_retry_crossing_cut_has_one_owner` | `tests.test_increment16c_db.CoverageOwnership` | test_R3_01_retry_crossing_cut_has_one_owner (tests.test_increment16c_db.CoverageOwnership) | **killed** |
| `c16c_r4_treat_outage_failures_as_isolated` | R4: whole-store outage failures do not qualify as isolated holes | `upms/index_jobs.py` | `3f5bd111cc3a` | `test_R4_rebuild_publishes_local_hole_but_preserves_incumbent_in_outage` | `tests.test_increment16c_db.RebuildHoles` | test_R4_rebuild_publishes_local_hole_but_preserves_incumbent_in_outage (tests.test_increment16c_db.RebuildHoles) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
- `c11a_r7_hidden_count` (R6-1, R7-1): Checking the coordination scan's deadline at every row, hidden ones too, instead of once before the rows and at readable rows: since F-I11AR2-01 the scan checks once more at its end, and the deadline is a monotonic clock, so a stop at a hidden row answers as the original's stop at the next readable row or at the end (no readable row passes in between, and hidden rows add nothing). Only the number of clock reads differs. The answer's independence from hidden rows is still tested by `RepairsSix.test_R6_1_R7_1_...` and `AstraTwo`.
