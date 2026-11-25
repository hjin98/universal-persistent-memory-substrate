# Mutant run: increment 16b (c16b_), Unix sockets, shard 1 of 6

- Time: 2026-11-25T00:14:39+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 7 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `caaf73bc6ab5618309bf960c69d30d999984adcdb03031412ce09c2ebd0f1aae`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run by the driver (UPMS_CONTROL=0 in every shard). The whole suite ran beside the shards at `dddff56` over Unix sockets: 794 tests, 2 failures (`.dev/logs/wt16b_unix1.log`). One was load-sensitive and passes alone. The other, X23's `config apply` route, failed without any mutation, so the kills recorded here for mutants whose intended test was X23 are not evidence; see `review_mutants_result_increment_16b_rerun.md`
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c16b_init_ignores_xdg_data` | X23: init uses the XDG data default | `upms/cli.py` | `ff59ec40e7b9` | `test_X23_init_defaults_align_with_config_lookup` | `tests.test_increment16b.CliAndResources` | test_X23_init_defaults_align_with_config_lookup (tests.test_increment16b.CliAndResources) | **killed** |
| `c16b_file_frame_open_to_ordinary_connections` | C-1 and §4: larger frames require the file transport | `upms/protocol.py` | `514fd57b38ee` | `test_C1_X30_declared_file_preserves_bytes_and_uses_its_own_wire_limit` | `tests.test_increment16b.CliAndResources` | test_C1_X30_declared_file_preserves_bytes_and_uses_its_own_wire_limit (tests.test_increment16b.CliAndResources) | **killed** |
| `c16b_reserve_ignores_percent` | V-37: 20 percent for larger allocations | `upms/archive.py` | `616248f7f688` | `test_W18_V37_real_directory_and_independent_volume_reserve` | `tests.test_increment16b.CliAndResources` | test_W18_V37_real_directory_and_independent_volume_reserve (tests.test_increment16b.CliAndResources) | **killed** |
| `c16b_capture_priority_ignored` | X25: ordinary indexing defers to capture | `upms/resources.py` | `80ed3325bdf1` | `test_X6_X25_sweep_lane_reservation_and_capture_priority` | `tests.test_increment16b.CliAndResources` | test_X6_X25_sweep_lane_reservation_and_capture_priority (tests.test_increment16b.CliAndResources) | **killed** |
| `c16b_host_no_start` | HC-1(b): report on each startup | `upms/hostcheck.py` | `8e6c89cde76e` | `test_HC1_start_manual_periodic_unknown_and_once_only_notices` | `tests.test_increment16b.HostWiring` | test_HC1_start_manual_periodic_unknown_and_once_only_notices (tests.test_increment16b.HostWiring) | **killed** |
| `c16b_host_unknowns_as_warnings` | HC-1(e): warning and unknown counts remain distinct | `upms/hostcheck.py` | `5a7c74b0fa13` | `test_HC1_supervisor_start_failure_reports_all_unknown` | `tests.test_increment16b.HostWiring` | test_HC1_supervisor_start_failure_reports_all_unknown (tests.test_increment16b.HostWiring) | **killed** |
| `c16b_egress_role_accepts_unbound_core_peer` | Profile §3.1: only core-tree member can change role | `upms/egress.py` | `c2bfc8a65a5c` | `test_profile_egress_backup_role_rejects_peers_outside_core` | `tests.test_increment16b.EgressDevelopment` | test_profile_egress_backup_role_rejects_peers_outside_core (tests.test_increment16b.EgressDevelopment) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
