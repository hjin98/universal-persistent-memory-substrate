# Mutant run: increment 10b (c10b_), Unix sockets, model bound, shard 6 of 6

- Time: 2026-11-25T08:56:24+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 4 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `c6152a7adc4c5527ad113be4429bdf3d43276f6ba86b24df5888dcbe5b127003`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run by the driver (UPMS_CONTROL=0). The whole suite ran alone just before at `0b1d4b2` over Unix sockets with the model bound: 1,173 tests, 1 failure and 10 errors (`.dev/logs/wt10b_unix1.log`). Most intended tests here were among the seven `processor_ineligible` errors, a fixture defect repaired next, **so these kills are not evidence**; see `review_mutants_result_increment_10b_r1_shard*.md`
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c10b_chinese_semicolon_ignored` | CH-1: Chinese semicolon is a sentence boundary | `upms/chunks.py` | `fabdf2410324` | `test_CH1_packing_preserves_fitting_units_beyond_target` | `tests.test_increment10b.PinnedModel` | test_CH1_packing_preserves_fitting_units_beyond_target (tests.test_increment10b.PinnedModel) | **killed** |
| `c10b_a_plaintext_body` | CH-2: vectors and locators are protected at rest | `upms/similarity.py` | `462a3dbbe459` | `test_CH2_vector_encryption_binds_version_and_expires_at_lease` | `tests.test_increment10b.Contracts` | test_CH2_vector_encryption_binds_version_and_expires_at_lease (tests.test_increment10b.Contracts) | **killed** |
| `c10b_a_accepts_unknown_restriction_tags` | Core §7.4 and F1-man: processor policy must satisfy tags | `upms/index_jobs.py` | `2273d1099b5d` | `test_F1_man_CH2_manifest_precedes_fields_and_sealed_storage` | `tests.test_increment10b_db.Manifest` | test_F1_man_CH2_manifest_precedes_fields_and_sealed_storage (tests.test_increment10b_db.Manifest) | **killed** |
| `c10b_a_bypasses_lane` | X25/X6: A uses the reserved worker lanes | `upms/daemon.py` | `5c4febbf7bd1` | `test_X27_A_scheduler_honors_age_span_and_lane_admission` | `tests.test_increment10b_db.Scheduling` | test_X27_A_scheduler_honors_age_span_and_lane_admission (tests.test_increment10b_db.Scheduling) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
