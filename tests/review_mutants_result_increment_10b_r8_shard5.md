# Mutant run: increment 10b after round eight (c10b_), Unix sockets, model bound, shard 5 of 6

- Time: 2026-11-25T12:37:18+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 10 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `f2cca722fab17e50f0f918082081a123ad2ba876ca0e154b4e81db807ef52f18`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run in this shard (recorded by shard 1 of this run)
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c10b_pack_splits_fitting_region` | CH-1: the maximum governs preservation of a fitting region | `upms/chunks.py` | `023d8a89b4b4` | `test_CH1_packing_preserves_fitting_units_beyond_target` | `tests.test_increment10b.PinnedModel` | test_CH1_packing_preserves_fitting_units_beyond_target (tests.test_increment10b.PinnedModel) | **killed** |
| `c10b_trim_header_leaf` | CH-2: shorten from the root | `upms/embedding.py` | `dad86524ee15` | `test_CH2_header_prunes_from_the_root_and_preserves_deep_heading` | `tests.test_increment10b.PinnedModel` | test_CH2_header_prunes_from_the_root_and_preserves_deep_heading (tests.test_increment10b.PinnedModel) | **killed** |
| `c10b_label_ignores_processor_policy` | V-15/T55: both label scopes bind the local processor | `upms/embedding.py` | `5cf79ec7914c` | `test_T55_V23_live_offer_and_reciprocal_duplicate_cues` | `tests.test_increment10b_db.CoordinationLabels` | test_T55_V23_live_offer_and_reciprocal_duplicate_cues (tests.test_increment10b_db.CoordinationLabels) | **killed** |
| `c10b_a_ignores_age` | X27: compact the A delta on age as well as span count | `upms/index_jobs.py` | `9a891e0c4ec6` | `test_X27_A_scheduler_honors_age_span_and_lane_admission` | `tests.test_increment10b_db.Scheduling` | test_X27_A_scheduler_honors_age_span_and_lane_admission (tests.test_increment10b_db.Scheduling) | **killed** |
| `c10b_r1_whole_job_refusal` | C01: ineligible revisions do not block a segment | `upms/index_jobs.py` | `81e3ca2da9b7` | `test_X27_C01_tagged_revisions_and_their_renderings_leave_other_vectors_publishable` | `tests.test_increment10b_db.RoundOneA` | test_X27_C01_tagged_revisions_and_their_renderings_leave_other_vectors_publishable (tests.test_increment10b_db.RoundOneA); test_X27_C03_merge_and_same_version_rebuild_reuse_prior_vectors (tests.test_increment10b_db.RoundOneA) | **killed** |
| `c10b_r1_label_input_precedes_manifest` | A04/F1-man: background label manifest commits before model input | `upms/label_index.py` | `8be74d4411b6` | `test_T55_F1_man_stored_labels_have_a_committed_manifest_before_inference` | `tests.test_increment10b_db.LabelManifest` | test_T55_F1_man_stored_labels_have_a_committed_manifest_before_inference (tests.test_increment10b_db.LabelManifest) | **killed** |
| `c10b_r1_late_cap_refusal` | C03: project bytes before embedding | `upms/worker.py` | `34b474e7d03a` | `test_X27_C03_projection_refuses_before_inference_and_append_fits` | `tests.test_increment10b_db.Projection` | test_X27_C03_projection_refuses_before_inference_and_append_fits (tests.test_increment10b_db.Projection) | **killed** |
| `c10b_r1_bare_model_binding` | C09: model hash is part of the processor identity | `upms/embedding.py` | `4f40f7e82b5f` | `test_CH2_C08_served_worker_fields_match_manifest_and_processor_hash` | `tests.test_increment10b_db.RoundOneA` | test_CH2_C08_served_worker_fields_match_manifest_and_processor_hash (tests.test_increment10b_db.RoundOneA) | **killed** |
| `c10b_r2_overcap_merge_commits` | R03: an over-cap MERGE is refused before any commit | `upms/index_jobs.py` | `ee50fbabf940` | `test_X27_R03_overcap_merge_is_refused_before_any_commit` | `tests.test_increment10b_db.RoundTwoCarry` | test_X27_R03_overcap_merge_is_refused_before_any_commit (tests.test_increment10b_db.RoundTwoCarry) | **killed** |
| `c10b_r6_named_key_alone_flags` | R6-A01: with no readable candidate the named key alone never flags | `upms/coordination.py` | `2d6d0095ef1e` | `test_T55_R6A01_named_key_flag_is_the_same_without_the_former_candidate` | `tests.test_increment10b_db.RoundSixLabels` | test_T55_R6A01_named_key_flag_is_the_same_without_the_former_candidate (tests.test_increment10b_db.RoundSixLabels) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
