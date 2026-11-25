# Mutant run: increment 10b (c10b_), Unix sockets, model bound, shard 4 of 6

- Time: 2026-11-25T08:56:31+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 5 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `c6152a7adc4c5527ad113be4429bdf3d43276f6ba86b24df5888dcbe5b127003`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run by the driver (UPMS_CONTROL=0). The whole suite ran alone just before at `0b1d4b2` over Unix sockets with the model bound: 1,173 tests, 1 failure and 10 errors (`.dev/logs/wt10b_unix1.log`). Most intended tests here were among the seven `processor_ineligible` errors, a fixture defect repaired next, **so these kills are not evidence**; see `review_mutants_result_increment_10b_r1_shard*.md`
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c10b_regions_drop_trailing_bytes` | CH-1: the last region includes trailing bytes | `upms/chunks.py` | `8833989cec05` | `test_CH1_regions_sections_citations_and_determinism`, `test_CH1_X27_exact_windows_and_utf8_overlong_lines` | `tests.test_increment10b.PinnedModel` | test_CH1_X27_exact_windows_and_utf8_overlong_lines (tests.test_increment10b.PinnedModel); test_CH1_matches_independent_fixed_regions_on_1000_seeded_revisions (tests.test_increment10b.PinnedModel); test_CH1_packing_preserves_fitting_units_beyond_target (tests.test_increment10b.PinnedModel) | **killed** |
| `c10b_drop_header` | CH-2: v2 passages include the permitted context header | `upms/embedding.py` | `a1e9e8cd2d33` | `test_CH2_independent_onnx_recomputation_prefix_header_and_renderings` | `tests.test_increment10b.PinnedModel` | test_CH2_independent_onnx_recomputation_prefix_header_and_renderings (tests.test_increment10b.PinnedModel) | **killed** |
| `c10b_exclusive_label_threshold` | V-23: the threshold includes 0.85 | `upms/coordination.py` | `4cd3ccfacc03` | `test_V23_inclusive_threshold_and_three_exact_criteria` | `tests.test_increment10b.Contracts` | test_V23_inclusive_threshold_and_three_exact_criteria (tests.test_increment10b.Contracts) | **killed** |
| `c10b_a_no_publication_failpoint` | X27: exercise interruption in the publication transaction | `upms/index_jobs.py` | `ed251bfadd3e` | `test_X27_atomic_A_rebuild_uses_served_version_and_cleans_staging` | `tests.test_increment10b_db.Publication` | test_X27_atomic_A_rebuild_uses_served_version_and_cleans_staging (tests.test_increment10b_db.Publication) | **killed** |
| `c10b_a_cleanup_leaves_staging` | X27: purge removes abandoned temporary A writes | `upms/purge.py` | `ea3e4f449c42` | `test_X3_X27_A_interrupted_attempt_and_purge_orphan_staging` | `tests.test_increment10b_db.Interrupted` | test_X3_X27_A_interrupted_attempt_and_purge_orphan_staging (tests.test_increment10b_db.Interrupted) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
