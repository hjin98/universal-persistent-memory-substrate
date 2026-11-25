# Mutant run: increment 10b (c10b_), Unix sockets, model bound, shard 5 of 6

- Time: 2026-11-25T08:56:35+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 4 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `c6152a7adc4c5527ad113be4429bdf3d43276f6ba86b24df5888dcbe5b127003`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run by the driver (UPMS_CONTROL=0). The whole suite ran alone just before at `0b1d4b2` over Unix sockets with the model bound: 1,173 tests, 1 failure and 10 errors (`.dev/logs/wt10b_unix1.log`). Most intended tests here were among the seven `processor_ineligible` errors, a fixture defect repaired next, **so these kills are not evidence**; see `review_mutants_result_increment_10b_r1_shard*.md`
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c10b_pack_splits_fitting_region` | CH-1: the maximum governs preservation of a fitting region | `upms/chunks.py` | `023d8a89b4b4` | `test_CH1_packing_preserves_fitting_units_beyond_target` | `tests.test_increment10b.PinnedModel` | test_CH1_packing_preserves_fitting_units_beyond_target (tests.test_increment10b.PinnedModel) | **killed** |
| `c10b_trim_header_leaf` | CH-2: shorten from the root | `upms/embedding.py` | `dad86524ee15` | `test_CH2_header_prunes_from_the_root_and_preserves_deep_heading` | `tests.test_increment10b.PinnedModel` | test_CH2_header_prunes_from_the_root_and_preserves_deep_heading (tests.test_increment10b.PinnedModel) | **killed** |
| `c10b_label_ignores_processor_policy` | V-15/T55: both label scopes bind the local processor | `upms/coordination.py` | `0fadd6482e4a` | `test_T55_V23_live_offer_and_reciprocal_duplicate_cues` | `tests.test_increment10b_db.CoordinationLabels` | test_T55_V23_live_offer_and_reciprocal_duplicate_cues (tests.test_increment10b_db.CoordinationLabels) | **killed** |
| `c10b_a_ignores_age` | X27: compact the A delta on age as well as span count | `upms/index_jobs.py` | `9a891e0c4ec6` | `test_X27_A_scheduler_honors_age_span_and_lane_admission` | `tests.test_increment10b_db.Scheduling` | test_X27_A_scheduler_honors_age_span_and_lane_admission (tests.test_increment10b_db.Scheduling) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
