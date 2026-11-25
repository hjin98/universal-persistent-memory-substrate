# Mutant run: increment 10b (c10b_), Unix sockets, model bound, shard 2 of 6

- Time: 2026-11-25T08:58:12+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 5 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `c6152a7adc4c5527ad113be4429bdf3d43276f6ba86b24df5888dcbe5b127003`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run by the driver (UPMS_CONTROL=0). The whole suite ran alone just before at `0b1d4b2` over Unix sockets with the model bound: 1,173 tests, 1 failure and 10 errors (`.dev/logs/wt10b_unix1.log`). Most intended tests here were among the seven `processor_ineligible` errors, a fixture defect repaired next, **so these kills are not evidence**; see `review_mutants_result_increment_10b_r1_shard*.md`
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c10b_v2_uses_span_windows` | CH-1: version 2 respects structural boundaries | `upms/chunks.py` | `74f8fb8592f4` | `test_CH1_regions_sections_citations_and_determinism` | `tests.test_increment10b.PinnedModel` | test_CH1_matches_independent_fixed_regions_on_1000_seeded_revisions (tests.test_increment10b.PinnedModel); test_CH1_packing_preserves_fitting_units_beyond_target (tests.test_increment10b.PinnedModel); test_CH1_regions_sections_citations_and_determinism (tests.test_increment10b.PinnedModel); test_CH2_header_prunes_from_the_root_and_preserves_deep_heading (tests.test_increment10b.PinnedModel) | **killed** |
| `c10b_ignore_tokenizer_digest` | CH-2: verify the pinned tokenizer before loading | `upms/embedding.py` | `825b9756b4c2` | `test_CH2_model_hash_and_tokenizer_hash_are_verified_before_use` | `tests.test_increment10b.PinnedModel` | test_CH2_model_hash_and_tokenizer_hash_are_verified_before_use (tests.test_increment10b.PinnedModel) | **killed** |
| `c10b_v2_rendering_labeled_original` | CH-3: preserve rendering attribution | `upms/similarity.py` | `a2f897004f69` | `test_CH2_independent_onnx_recomputation_prefix_header_and_renderings`, `test_CH3_V6_A_barrier_and_physical_purge_for_each_target` | `tests.test_increment10b.PinnedModel`, `tests.test_increment10b_db.Removal` | test_CH2_independent_onnx_recomputation_prefix_header_and_renderings (tests.test_increment10b.PinnedModel); test_CH3_V6_A_barrier_and_physical_purge_for_each_target (tests.test_increment10b_db.Removal) | **killed** |
| `c10b_a_attempt_can_read_unbound_fields` | F1-man: A input is restricted to the committed manifest | `upms/index_jobs.py` | `02563b6706a7` | `test_F1_man_CH2_manifest_precedes_fields_and_sealed_storage` | `tests.test_increment10b_db.Manifest` | test_F1_man_CH2_manifest_precedes_fields_and_sealed_storage (tests.test_increment10b_db.Manifest) | **killed** |
| `c10b_a_serves_retired_vectors` | CH-3: enforce source and rendering barriers before scoring | `upms/similarity.py` | `a9a0a3a49a11` | `test_CH3_V6_A_barrier_and_physical_purge_for_each_target`, `test_X3_X27_A_interrupted_attempt_and_purge_orphan_staging` | `tests.test_increment10b_db.Interrupted`, `tests.test_increment10b_db.Removal` | test_CH3_V6_A_barrier_and_physical_purge_for_each_target (tests.test_increment10b_db.Removal); test_X3_X27_A_interrupted_attempt_and_purge_orphan_staging (tests.test_increment10b_db.Interrupted) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
