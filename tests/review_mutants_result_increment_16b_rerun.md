# Mutant rerun: c16b_ mutants aimed at the split X23 route tests, Unix sockets

- Time: 2026-11-25T01:27:07+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 3 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `caaf73bc6ab5618309bf960c69d30d999984adcdb03031412ce09c2ebd0f1aae`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run by the driver (UPMS_CONTROL=0). The control is `tests.test_increment16b_db` passing at `ea7fa9b` just before this run, and the whole suite at `ea7fa9b` alone over Unix sockets: 805 tests, OK, 1 skipped (`.dev/logs/wt16b_unix2.log`)
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c16b_init_ignores_xdg_data` | X23: init uses the XDG data default | `upms/cli.py` | `ff59ec40e7b9` | `test_X23_init_defaults_align_with_config_lookup` | `tests.test_increment16b.CliAndResources` | test_X23_init_defaults_align_with_config_lookup (tests.test_increment16b.CliAndResources) | **killed** |
| `c16b_no_direct_expand` | V-66: the built expansion has an owner connection | `upms/daemon.py` | `05be2cff2cb1` | `test_X23_V66_owner_expand_route` | `tests.test_increment16b_db.DaemonBranches` | test_V66_direct_expand_follows_the_wire_continuation (tests.test_increment16b_db.DaemonBranches); test_X23_V66_owner_expand_route (tests.test_increment16b_db.DaemonBranches) | **killed** |
| `c16b_wrong_evidence_route` | V-66: evidence routes to get_evidence | `upms/cli.py` | `0b08c75c5a88` | `test_X23_V66_owner_evidence_route` | `tests.test_increment16b_db.DaemonBranches` | test_X23_V66_owner_evidence_route (tests.test_increment16b_db.DaemonBranches) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
