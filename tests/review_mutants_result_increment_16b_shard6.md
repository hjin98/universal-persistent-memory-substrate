# Mutant run: increment 16b (c16b_), Unix sockets, shard 6 of 6

- Time: 2026-11-25T00:20:22+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 6 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `caaf73bc6ab5618309bf960c69d30d999984adcdb03031412ce09c2ebd0f1aae`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run by the driver (UPMS_CONTROL=0 in every shard). The whole suite ran beside the shards at `dddff56` over Unix sockets: 794 tests, 2 failures (`.dev/logs/wt16b_unix1.log`). One was load-sensitive and passes alone. The other, X23's `config apply` route, failed without any mutation, so the kills recorded here for mutants whose intended test was X23 are not evidence; see `review_mutants_result_increment_16b_rerun.md`
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c16b_file_wrong_source_class` | T64: declared files are class R | `upms/capture.py` | `0c605287eee3` | `test_C1_T64_declared_file_accepts_above_inline_and_keeps_only_R` | `tests.test_increment16b_db.DaemonBranches` | test_C1_T64_declared_file_accepts_above_inline_and_keeps_only_R (tests.test_increment16b_db.DaemonBranches); test_X23_V66_owner_command_routes_to_authenticated_handlers (tests.test_increment16b_db.DaemonBranches) | **killed** |
| `c16b_disk_ignores_allocation` | W-18: actual data-directory size limits admission | `upms/archive.py` | `1de880246c17` | `test_W18_V37_real_directory_and_independent_volume_reserve` | `tests.test_increment16b.CliAndResources` | test_W18_V37_real_directory_and_independent_volume_reserve (tests.test_increment16b.CliAndResources) | **killed** |
| `c16b_disk_indexing_admitted` | X25: indexing cannot start below the reserve | `upms/index_jobs.py` | `92ba5dd6898a` | `test_W18_X25_X31_disk_reserve_blocks_capture_and_indexing_but_not_restrictions` | `tests.test_increment16b_db.DaemonBranches` | test_W18_X25_X31_disk_reserve_blocks_capture_and_indexing_but_not_restrictions (tests.test_increment16b_db.DaemonBranches); test_X23_V66_owner_command_routes_to_authenticated_handlers (tests.test_increment16b_db.DaemonBranches) | **killed** |
| `c16b_preview_frontier_escapes_barrier` | X5: every byte-copy derivative is covered | `upms/deletion.py` | `490c55f7e0f0` | `test_X5_preview_cut_keeps_unreached_derived_units_covered_by_barrier` | `tests.test_increment16b_db.DaemonBranches` | test_X23_V66_owner_command_routes_to_authenticated_handlers (tests.test_increment16b_db.DaemonBranches); test_X5_preview_cut_keeps_unreached_derived_units_covered_by_barrier (tests.test_increment16b_db.DaemonBranches) | **killed** |
| `c16b_host_agent_exposure` | HC-1(f): agent cannot read host findings | `upms/daemon.py` | `3c966ae08114` | `test_HC1_owner_only_host_report_and_status` | `tests.test_increment16b_db.DaemonBranches` | test_HC1_owner_only_host_report_and_status (tests.test_increment16b_db.DaemonBranches); test_X23_V66_owner_command_routes_to_authenticated_handlers (tests.test_increment16b_db.DaemonBranches) | **killed** |
| `c16b_index_staging_ignores_falling_space` | X25: disk rechecked before staging | `upms/index_jobs.py` | `bf2e2eebc065` | `test_X25_stage_rechecks_capacity_after_index_key_work_started` | `tests.test_increment16b_db.DaemonBranches` | test_X23_V66_owner_command_routes_to_authenticated_handlers (tests.test_increment16b_db.DaemonBranches); test_X25_stage_rechecks_capacity_after_index_key_work_started (tests.test_increment16b_db.DaemonBranches) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
