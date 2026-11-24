# Mutant rerun: the two strengthened 15a mutants at the 15b tip, Unix sockets

- Time: 2026-11-24T14:06:38+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 2 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `4c98ab7827fcc3cdd469996b0355df45427220e55bfe462d3e98ce2ec0296d79`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run by the driver. The whole suite ran beside it at the same tree (`b379a29`) over Unix sockets: 729 tests, OK, 1 skipped (`.dev/logs/wt15b_unix7.log`)
- Tests run per mutant: the modules defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c15a_wrong_release_refusal` | RL-1(b,c): a failed release commit returns release_unavailable | `upms/release.py` | `2feb92dad563` | `test_RL1b_c_standby_and_shared_outages_withhold_acknowledgement_and_release` | `tests.test_replica` | test_RL1b_c_standby_and_shared_outages_withhold_acknowledgement_and_release (tests.test_replica.ReplicaCases) | **killed** |
| `c15a_restart_omits_log_resync` | BK-6: re-enabling copies the gap through another restart | `upms/logged.py` | `716c7069c109` | `test_BK6_restart_resynchronizes_but_core_is_not_full_protection` | `tests.test_replica` | test_BK6_frame_boundary_media_loss_stops_serving_on_position_conflict (tests.test_replica.ReplicaCases); test_BK6_restart_resynchronizes_but_core_is_not_full_protection (tests.test_replica.ReplicaCases) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
