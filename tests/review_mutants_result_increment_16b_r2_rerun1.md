# Mutant rerun: the 26 mutants whose intended tests the 16b round-two fixture fixes touch, Unix sockets, shard 1 of 4

- Time: 2026-11-25T06:20:31+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 7 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `8e01e11437098b0711b6a1f9e6317f9387839844b4394c7a57ce7ce33e1d7a43`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run by the driver (UPMS_CONTROL=0). The whole suite ran alone just before at `467510f` over Unix sockets and passed, 1 skipped (`.dev/logs/wt16b2_unix2.log`)
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c13a_outbox_projection` | T46 persist outbox projection progress | `upms/overview.py` | `379975234df9` | `test_T46_catches_up_same_result_before_and_after_outbox` | `tests.test_overview.OverviewCases` | test_T46_catches_up_same_result_before_and_after_outbox (tests.test_overview.OverviewCases) | **killed** |
| `c14b_shutdown_closes_before_archive` | BK-7: serve while the final archive runs | `upms/daemon.py` | `97596c290f85` | `test_BK7_shutdown_retains_capture_until_attempt_returns` | `tests.test_archive_ops.ArchiveOpsLogic` | test_BK7_shutdown_retains_capture_until_attempt_returns (tests.test_archive_ops.ArchiveOpsLogic) | **killed** |
| `c16b_preview_frontier_escapes_barrier` | X5: every byte-copy derivative is covered | `upms/deletion.py` | `490c55f7e0f0` | `test_X5_preview_cut_keeps_unreached_derived_units_covered_by_barrier` | `tests.test_increment16b_db.DaemonBranches` | test_X5_preview_cut_keeps_unreached_derived_units_covered_by_barrier (tests.test_increment16b_db.DaemonBranches) | **killed** |
| `c16b_host_notice_repeats` | HC-1(e): notices shown once | `upms/hostcheck.py` | `d08a31f1e9b5` | `test_HC1_start_manual_periodic_unknown_and_once_only_notices` | `tests.test_increment16b.HostWiring` | test_HC1_start_manual_periodic_unknown_and_once_only_notices (tests.test_increment16b.HostWiring) | **killed** |
| `c16br1_bound_omits_default_effect` | C05: the cut text always describes treatment of omitted effects | `upms/deletion.py` | `2627a4b9ed31` | `test_W18_X25_X31_disk_reserve_blocks_capture_and_indexing_but_not_restrictions` | `tests.test_increment16b_db.DaemonBranches` | test_W18_X25_X31_disk_reserve_blocks_capture_and_indexing_but_not_restrictions (tests.test_increment16b_db.DaemonBranches) | **killed** |
| `c16br1_reserve_blocks_deletion_barrier` | C09/C-16-6: a non-bulk deletion barrier bypasses reserve | `upms/daemon.py` | `788a9b09922d` | `test_W18_X25_X31_disk_reserve_blocks_capture_and_indexing_but_not_restrictions` | `tests.test_increment16b_db.DaemonBranches` | test_W18_X25_X31_disk_reserve_blocks_capture_and_indexing_but_not_restrictions (tests.test_increment16b_db.DaemonBranches) | **killed** |
| `c16br2_host_one_budget_for_two_runs` | N2: an in-progress run and its successor get two report budgets | `upms/hostcheck.py` | `6cf099675354` | `test_HC1_request_during_stalled_run_keeps_completed_findings` | `tests.test_increment16b.HostWiring` | test_HC1_request_during_stalled_run_keeps_completed_findings (tests.test_increment16b.HostWiring) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
