# Mutant run: increment 16b (c16b_), Unix sockets, shard 5 of 6

- Time: 2026-11-25T00:20:26+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 6 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `caaf73bc6ab5618309bf960c69d30d999984adcdb03031412ce09c2ebd0f1aae`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run by the driver (UPMS_CONTROL=0 in every shard). The whole suite ran beside the shards at `dddff56` over Unix sockets: 794 tests, 2 failures (`.dev/logs/wt16b_unix1.log`). One was load-sensitive and passes alone. The other, X23's `config apply` route, failed without any mutation, so the kills recorded here for mutants whose intended test was X23 are not evidence; see `review_mutants_result_increment_16b_rerun.md`
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c16b_file_zip` | C-1: archives refused before storage | `upms/capture.py` | `df8ef596d8b4` | `test_C1_declared_file_limits_and_types`, `test_C1_T64_declared_file_accepts_above_inline_and_keeps_only_R` | `tests.test_increment16b.CliAndResources`, `tests.test_increment16b_db.DaemonBranches` | test_C1_T64_declared_file_accepts_above_inline_and_keeps_only_R (tests.test_increment16b_db.DaemonBranches); test_C1_declared_file_limits_and_types (tests.test_increment16b.CliAndResources); test_X23_V66_owner_command_routes_to_authenticated_handlers (tests.test_increment16b_db.DaemonBranches) | **killed** |
| `c16b_wrong_evidence_route` | V-66: evidence routes to get_evidence | `upms/cli.py` | `0b08c75c5a88` | `test_X23_V66_owner_command_routes_to_authenticated_handlers` | `tests.test_increment16b_db.DaemonBranches` | test_X23_V66_owner_command_routes_to_authenticated_handlers (tests.test_increment16b_db.DaemonBranches) | **killed** |
| `c16b_disk_essential_blocked` | X31(w): restrictive controls continue at the reserve | `upms/daemon.py` | `73f5f7bfe42f` | `test_W18_X25_X31_disk_reserve_blocks_capture_and_indexing_but_not_restrictions` | `tests.test_increment16b_db.DaemonBranches` | test_W18_X25_X31_disk_reserve_blocks_capture_and_indexing_but_not_restrictions (tests.test_increment16b_db.DaemonBranches); test_X23_V66_owner_command_routes_to_authenticated_handlers (tests.test_increment16b_db.DaemonBranches) | **killed** |
| `c16b_preview_hides_cut` | X5/T17: traversal cut is stated | `upms/deletion.py` | `b9fbe05b9cad` | `test_X5_preview_cut_keeps_unreached_derived_units_covered_by_barrier` | `tests.test_increment16b_db.DaemonBranches` | test_X23_V66_owner_command_routes_to_authenticated_handlers (tests.test_increment16b_db.DaemonBranches); test_X5_preview_cut_keeps_unreached_derived_units_covered_by_barrier (tests.test_increment16b_db.DaemonBranches) | **killed** |
| `c16b_host_raw_log` | HC-1(f): logs contain check names and levels only | `upms/hostcheck.py` | `47e4266e5205` | `test_HC1_start_manual_periodic_unknown_and_once_only_notices` | `tests.test_increment16b.HostWiring` | test_HC1_start_manual_periodic_unknown_and_once_only_notices (tests.test_increment16b.HostWiring) | **killed** |
| `c16b_capture_bypasses_disk` | W-18: reserve is an ingestion admission condition | `upms/capture.py` | `8a71b75cd073` | `test_W18_X25_X31_disk_reserve_blocks_capture_and_indexing_but_not_restrictions` | `tests.test_increment16b_db.DaemonBranches` | test_W18_X25_X31_disk_reserve_blocks_capture_and_indexing_but_not_restrictions (tests.test_increment16b_db.DaemonBranches); test_X23_V66_owner_command_routes_to_authenticated_handlers (tests.test_increment16b_db.DaemonBranches) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
