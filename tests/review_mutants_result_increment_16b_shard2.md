# Mutant run: increment 16b (c16b_), Unix sockets, shard 2 of 6

- Time: 2026-11-25T00:14:48+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 7 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `caaf73bc6ab5618309bf960c69d30d999984adcdb03031412ce09c2ebd0f1aae`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run by the driver (UPMS_CONTROL=0 in every shard). The whole suite ran beside the shards at `dddff56` over Unix sockets: 794 tests, 2 failures (`.dev/logs/wt16b_unix1.log`). One was load-sensitive and passes alone. The other, X23's `config apply` route, failed without any mutation, so the kills recorded here for mutants whose intended test was X23 are not evidence; see `review_mutants_result_increment_16b_rerun.md`
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c16b_file_routed_inline` | C-1/T64: declared file uses its own wire branch | `upms/cli.py` | `d82f58d04e09` | `test_C1_X30_declared_file_preserves_bytes_and_uses_its_own_wire_limit`, `test_C1_T64_declared_file_accepts_above_inline_and_keeps_only_R` | `tests.test_increment16b.CliAndResources`, `tests.test_increment16b_db.DaemonBranches` | test_C1_T64_declared_file_accepts_above_inline_and_keeps_only_R (tests.test_increment16b_db.DaemonBranches); test_C1_X30_declared_file_preserves_bytes_and_uses_its_own_wire_limit (tests.test_increment16b.CliAndResources); test_X23_V66_owner_command_routes_to_authenticated_handlers (tests.test_increment16b_db.DaemonBranches) | **killed** |
| `c16b_no_terminal_requirement` | X30: pipe cannot confirm deletion | `upms/cli.py` | `cb3e0b3dd6d0` | `test_X30_delete_rejects_piped_confirmation_and_shows_bulk_delay` | `tests.test_increment16b.CliAndResources` | test_X30_delete_rejects_piped_confirmation_and_shows_bulk_delay (tests.test_increment16b.CliAndResources) | **killed** |
| `c16b_reserve_ignores_floor` | V-37: 2 GiB floor for small allocations | `upms/archive.py` | `0d75dd31a06d` | `test_W18_V37_real_directory_and_independent_volume_reserve` | `tests.test_increment16b.CliAndResources` | test_W18_V37_real_directory_and_independent_volume_reserve (tests.test_increment16b.CliAndResources) | **killed** |
| `c16b_sweep_newest_first` | X6: select by age | `upms/index_jobs.py` | `e1df9518d9b6` | `test_X6_X25_sweep_lane_reservation_and_capture_priority` | `tests.test_increment16b.CliAndResources` | test_X6_X25_sweep_lane_reservation_and_capture_priority (tests.test_increment16b.CliAndResources) | **killed** |
| `c16b_host_no_daily_run` | HC-1(b): report every 24 hours | `upms/hostcheck.py` | `98a1dc1cf457` | `test_HC1_start_manual_periodic_unknown_and_once_only_notices` | `tests.test_increment16b.HostWiring` | test_HC1_start_manual_periodic_unknown_and_once_only_notices (tests.test_increment16b.HostWiring) | **killed** |
| `c16b_host_omits_safe_detail` | HC-1(e): safe details reach the CLI text report | `upms/cli.py` | `67a7212f300c` | `test_HC1_cli_prints_owner_text_or_json_including_safe_detail` | `tests.test_increment16b.HostWiring` | test_HC1_cli_prints_owner_text_or_json_including_safe_detail (tests.test_increment16b.HostWiring) | **killed** |
| `c16b_daemon_never_starts_hostcheck` | HC-1(b/d): daemon starts supervision without gating service | `upms/daemon.py` | `f07f93f81dee` | `test_HC1_daemon_starts_checker_before_accepting_without_waiting_for_report` | `tests.test_increment16b.HostWiring` | test_HC1_daemon_starts_checker_before_accepting_without_waiting_for_report (tests.test_increment16b.HostWiring) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
