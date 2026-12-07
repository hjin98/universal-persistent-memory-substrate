# Twin mutants on the merged 16c tip (e35ee5d plus the twins)

- Time: 2026-12-07T10:47:51+00:00
- Runner: `.dev/wip/i16c/m8/mutdriver_merged2.py` over `tests/review_mutants.py`'s definitions and overlay rules
- Selection: two corrected twins of mutant-own-crash kills; shard 1 of 1: 2 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `d5cafd10cf91858515d13ad9ca1b7cd825f9f470147fbd7339a5bcfbb96a728b`; tests (`tests/*.py`) SHA-256: `b3ed933a5c160859d62fe1a85406a58e4fea068df806a9575f856a21e347c7a8`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control: the whole suite at e371d78 (.dev/runs/m23); src unchanged since
- Tests run per mutant: the test classes (by qualified identity) that run its intended tests; whole output per mutant in `logs/twins2/<label>.log`
- Outcomes: {'killed': 2}

| Mutant | Finding | File | Edits digest | Intended test | Classes | Intended failures: kind, raising line, exception | Other failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `c16cm_key_exits_under_pin_fixed` | Q4-2 archive pins hold live material until purge can run (the deletion's units lose their wrapped key while the archive is pinned) | `upms/purge.py` | `e66e08e6d0c7` | `test_Q4_2_stalls_keep_wrapped_key_and_later_archives_rotate` | `tests.test_increment16c5_db.ArchiveKeyExit` | FAIL `test_Q4_2_stalls_keep_wrapped_key_and_later_archives_rotate` at test_increment16c5_db.py:561: AssertionError: False is not true | 0 | **killed** |
| `c16cm_v15_ignores_embedding_binding_fixed` | V-15 unbound embedder gets no input (typed parameter) | `upms/embedding.py` | `f08ddc6a9a2e` | `test_V15_each_unbound_processor_has_zero_input_while_the_other_runs` | `tests.test_increment16c8a_db.DerivedCustody` | FAIL `test_V15_each_unbound_processor_has_zero_input_while_the_other_runs` at test_increment16c8a_db.py:522: AssertionError: Lists differ: [{'scope': '6tuiy2yw4no535g67n3so5ma4m', '[49 chars]: 1}] != [] | 0 | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
- `c11a_r7_hidden_count` (R6-1, R7-1): Checking the coordination scan's deadline at every row, hidden ones too, instead of once before the rows and at readable rows: since F-I11AR2-01 the scan checks once more at its end, and the deadline is a monotonic clock, so a stop at a hidden row answers as the original's stop at the next readable row or at the end (no readable row passes in between, and hidden rows add nothing). Only the number of clock reads differs. The answer's independence from hidden rows is still tested by `RepairsSix.test_R6_1_R7_1_...` and `AstraTwo`.
- `c16c5_physical_rewrite_omitted` (Q4-2): Dead at the merged tip: migration 0040 (16c-7) replaces upms_meta.rewrite_key_inventory after 0032 runs, and nothing calls it in between, so 0032's copy never executes. Killed on the 16c-5 tree; the live definition is mutated by `c16cm_0040_physical_rewrite_omitted`.
- `c16c5_r1_keep_staged_bytes` (F-01): Dead at the merged tip: migration 0040 (16c-7) replaces upms_meta.rewrite_key_inventory after 0032 runs, and nothing calls it in between, so 0032's copy never executes. Killed on the 16c-5 tree; the live definition is mutated by `c16cm_0040_keep_staged_bytes`.
- `c16c5_r1_ignore_idle_xid` (F-01): Dead at the merged tip: migration 0040 (16c-7) replaces upms_meta.rewrite_key_inventory after 0032 runs, and nothing calls it in between, so 0032's copy never executes. Killed on the 16c-5 tree; the live definition is mutated by `c16cm_0040_ignore_idle_xid`.
- `c16c5_r2_horizon_of_one_database` (F-16C5R1-02): Dead at the merged tip: migration 0040 (16c-7) replaces upms_meta.rewrite_key_inventory after 0032 runs, and nothing calls it in between, so 0032's copy never executes. Killed on the 16c-5 tree; the live definition is mutated by `c16cm_0040_horizon_of_one_database`.
- `c16c5_r2_standby_feedback_ignored` (F-16C5R2-01): Dead at the merged tip: migration 0040 (16c-7) replaces upms_meta.rewrite_key_inventory after 0032 runs, and nothing calls it in between, so 0032's copy never executes. Killed on the 16c-5 tree; the live definition is mutated by `c16cm_0040_standby_feedback_ignored`.
- `c16c5_r2_later_removal_ignored` (F-16C5R2-01): Dead at the merged tip: migration 0040 (16c-7) replaces upms_meta.rewrite_key_inventory after 0032 runs, and nothing calls it in between, so 0032's copy never executes. Killed on the 16c-5 tree; the live definition is mutated by `c16cm_0040_later_removal_ignored`.
- `c16c6a_mutable_release` (X23): Redundant at the merged tip: migration 0038 (16c-6c) revokes UPDATE, DELETE and TRUNCATE on canonical.release from upms_core again, so dropping 0033's revoke changes nothing. The live guard is mutated by `c16c6c_release_mutable` (killed).
