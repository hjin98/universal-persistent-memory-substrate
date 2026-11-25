# Mutant run: increment 10b (c10b_), Unix sockets, model bound, shard 3 of 6

- Time: 2026-11-25T08:57:26+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 5 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `c6152a7adc4c5527ad113be4429bdf3d43276f6ba86b24df5888dcbe5b127003`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run by the driver (UPMS_CONTROL=0). The whole suite ran alone just before at `0b1d4b2` over Unix sockets with the model bound: 1,173 tests, 1 failure and 10 errors (`.dev/logs/wt10b_unix1.log`). Most intended tests here were among the seven `processor_ineligible` errors, a fixture defect repaired next, **so these kills are not evidence**; see `review_mutants_result_increment_10b_r1_shard*.md`
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c10b_windows_omit_overlap` | CH-1/X27: fallback windows overlap by 32 embedding tokens | `upms/chunks.py` | `c1baa3ee1bfb` | `test_CH1_X27_exact_windows_and_utf8_overlong_lines` | `tests.test_increment10b.PinnedModel` | test_CH1_X27_exact_windows_and_utf8_overlong_lines (tests.test_increment10b.PinnedModel); test_CH1_token_overlap_landing_inside_utf8_scalar_preserves_bytes (tests.test_increment10b.PinnedModel) | **killed** |
| `c10b_wrong_passage_prefix` | CH-2: the two passage prefixes are version-bound | `upms/embedding.py` | `b33137dcf4ac` | `test_CH2_independent_onnx_recomputation_prefix_header_and_renderings` | `tests.test_increment10b.PinnedModel` | test_CH2_independent_onnx_recomputation_prefix_header_and_renderings (tests.test_increment10b.PinnedModel) | **killed** |
| `c10b_no_label_vectors` | T55/V-23: apply the fourth criterion in both owners | `upms/coordination.py` | `32e9d5fbd91a` | `test_T55_V23_pinned_label_pairs_and_cross_language_query_branch`, `test_T55_V23_live_offer_and_reciprocal_duplicate_cues` | `tests.test_increment10b.PinnedModel`, `tests.test_increment10b_db.CoordinationLabels` | test_T55_V23_live_offer_and_reciprocal_duplicate_cues (tests.test_increment10b_db.CoordinationLabels); test_T55_V23_pinned_label_pairs_and_cross_language_query_branch (tests.test_increment10b.PinnedModel) | **killed** |
| `c10b_a_reads_incompatible_version` | CH-1/X27: do not use a segment from another version | `upms/similarity.py` | `0b4575db212c` | `test_X27_atomic_A_rebuild_uses_served_version_and_cleans_staging` | `tests.test_increment10b_db.Publication` | test_X27_atomic_A_rebuild_uses_served_version_and_cleans_staging (tests.test_increment10b_db.Publication) | **killed** |
| `c10b_a_rewrite_keeps_retired_vectors` | CH-3/V-6: physically remove retired A vectors | `upms/similarity.py` | `b88932b0f903` | `test_CH3_V6_A_barrier_and_physical_purge_for_each_target` | `tests.test_increment10b_db.Removal` | test_CH3_V6_A_barrier_and_physical_purge_for_each_target (tests.test_increment10b_db.Removal) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
