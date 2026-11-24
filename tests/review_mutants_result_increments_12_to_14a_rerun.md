# Mutant rerun: the six TCP survivors of the 12-to-14a run, after test strengthening

- Time: 2026-11-24T06:11:03+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 6 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `373e5c6a2ec97868dc5f3b08f25b3ae1e301ff4598be5ca2877311470a6a12e4`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport TCP 127.0.0.1
- Control run: passed, 637 tests (the whole suite)
- Tests run per mutant: the modules defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c10a_rendering_release_classes_dropped` | D4 §8.1: rendering inherits released classes | `upms/capture.py` | `4124ba9f2e6c` | `test_T163_inherits_released_classes_beyond_the_copied_span` | `tests.test_index_e2` | test_T163_inherits_released_classes_beyond_the_copied_span (tests.test_index_e2.RenderingSourceClasses) | **killed** |
| `c12_checkpoint_task_ref_in_accounting` | §5.2: keep the authored task reference out of release metadata | `upms/daemon.py` | `81026d622d08` | `test_checkpoint_MCP_ack_accounted_no_echo_and_retry` | `tests.test_session_capture` | test_checkpoint_MCP_ack_accounted_no_echo_and_retry (tests.test_session_capture.Checkpoints) | **killed** |
| `c12_lost_payload_invented` | C-2: a missing object returns payload_unavailable | `upms/reads.py` | `e85fb99bd82b` | `test_C2_loss_after_on_demand_publication_returns_object_unavailable` | `tests.test_session_capture` | test_C2_loss_after_on_demand_publication_returns_object_unavailable (tests.test_session_capture.Recovery) | **killed** |
| `c13a_context_overlay_cut` | COORD-1 changes since checkpoint | `upms/overview.py` | `365d15bc82c9` | `test_COORD1_latest_checkpoint_changes_and_opaque_watermark` | `tests.test_overview` | test_COORD1_latest_checkpoint_changes_and_opaque_watermark (tests.test_overview.OverviewCases) | **killed** |
| `c13a_overview_regeneration_hook` | T36 invalidate affected source | `upms/overview.py` | `19456ee13ecb` | `test_T36_regeneration_hook_with_existing_correction_metadata` | `tests.test_overview` | test_T36_regeneration_hook_with_existing_correction_metadata (tests.test_overview.OverviewCases) | **killed** |
| `c14a_authored_marker` | T150: a deleted declaration endpoint has a payload-free marker | `upms/history.py` | `5f109e4494b4` | `test_T03_T150_authored_descendant_remains_and_marks_deleted_input` | `tests.test_deletion` | test_CH3_link_only_rendering_is_preserved_and_marks_deleted_input (tests.test_deletion.DeletionCase); test_T03_T150_authored_descendant_remains_and_marks_deleted_input (tests.test_deletion.DeletionCase) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
