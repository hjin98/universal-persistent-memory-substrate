# Mutant run: increment 16b (c16b_), Unix sockets, shard 4 of 6

- Time: 2026-11-25T00:18:03+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 7 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `caaf73bc6ab5618309bf960c69d30d999984adcdb03031412ce09c2ebd0f1aae`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run by the driver (UPMS_CONTROL=0 in every shard). The whole suite ran beside the shards at `dddff56` over Unix sockets: 794 tests, 2 failures (`.dev/logs/wt16b_unix1.log`). One was load-sensitive and passes alone. The other, X23's `config apply` route, failed without any mutation, so the kills recorded here for mutants whose intended test was X23 are not evidence; see `review_mutants_result_increment_16b_rerun.md`
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c16b_file_unlimited` | C-1: 10 MiB declared file cap | `upms/capture.py` | `4f068f936ee7` | `test_C1_declared_file_limits_and_types` | `tests.test_increment16b.CliAndResources` | test_C1_declared_file_limits_and_types (tests.test_increment16b.CliAndResources) | **killed** |
| `c16b_no_direct_expand` | V-66: the built expansion has an owner connection | `upms/daemon.py` | `05be2cff2cb1` | `test_X23_V66_owner_command_routes_to_authenticated_handlers` | `tests.test_increment16b_db.DaemonBranches` | test_V66_direct_expand_follows_the_wire_continuation (tests.test_increment16b_db.DaemonBranches); test_X23_V66_owner_command_routes_to_authenticated_handlers (tests.test_increment16b_db.DaemonBranches) | **killed** |
| `c16b_ignore_persisted_allocation` | W-18/§17: use configured allocation | `upms/config.py` | `6cbfe4bc57cd` | `test_W18_allocation_is_versioned_with_legacy_default` | `tests.test_increment16b.CliAndResources` | test_W18_allocation_is_versioned_with_legacy_default (tests.test_increment16b.CliAndResources) | **killed** |
| `c16b_saturation_queues_forever` | X25: additional optional work is refused at saturation | `upms/index_jobs.py` | `275b79fc72b7` | `test_X25_rebuild_queue_saturation_keeps_existing_identity_and_reports_it` | `tests.test_increment16b_db.DaemonBranches` | test_X23_V66_owner_command_routes_to_authenticated_handlers (tests.test_increment16b_db.DaemonBranches); test_X25_rebuild_queue_saturation_keeps_existing_identity_and_reports_it (tests.test_increment16b_db.DaemonBranches) | **killed** |
| `c16b_host_notice_repeats` | HC-1(e): notices shown once | `upms/hostcheck.py` | `d08a31f1e9b5` | `test_HC1_start_manual_periodic_unknown_and_once_only_notices` | `tests.test_increment16b.HostWiring` | test_HC1_start_manual_periodic_unknown_and_once_only_notices (tests.test_increment16b.HostWiring) | **killed** |
| `c16b_egress_destination_port_lost` | Profile §3.1: endpoint address and port bind the allowlist | `upms/egress.py` | `1ebedd8a87a4` | `test_profile_egress_roles_use_exact_address_and_port` | `tests.test_increment16b.EgressDevelopment` | test_profile_egress_roles_use_exact_address_and_port (tests.test_increment16b.EgressDevelopment) | **killed** |
| `c16b_evidence_hides_ancestry_cut` | T17: evidence states an ancestry cut without exposing endpoints | `upms/history.py` | `92988699d1c8` | `test_X5_preview_cut_keeps_unreached_derived_units_covered_by_barrier` | `tests.test_increment16b_db.DaemonBranches` | test_X23_V66_owner_command_routes_to_authenticated_handlers (tests.test_increment16b_db.DaemonBranches); test_X5_preview_cut_keeps_unreached_derived_units_covered_by_barrier (tests.test_increment16b_db.DaemonBranches) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
