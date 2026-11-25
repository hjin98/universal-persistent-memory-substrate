# Mutant rerun: the 26 mutants whose intended tests the 16b round-two fixture fixes touch, Unix sockets, shard 4 of 4

- Time: 2026-11-25T06:20:27+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 6 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `8e01e11437098b0711b6a1f9e6317f9387839844b4394c7a57ce7ce33e1d7a43`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run by the driver (UPMS_CONTROL=0). The whole suite ran alone just before at `467510f` over Unix sockets and passed, 1 skipped (`.dev/logs/wt16b2_unix2.log`)
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c13a_r4_drop_task_from_expand_hint` | F-I13AR3-A01 expansion retry preserves the named task | `upms/overview.py` | `ed6dbb58a1e6` | `test_R4_expand_budget_hint_executes_under_the_named_allowance` | `tests.test_overview.MissingCoordinationRelationships` | test_R4_expand_budget_hint_executes_under_the_named_allowance (tests.test_overview.MissingCoordinationRelationships) | **killed** |
| `c16b_preview_hides_cut` | X5/T17: traversal cut is stated | `upms/deletion.py` | `b9fbe05b9cad` | `test_X5_preview_cut_keeps_unreached_derived_units_covered_by_barrier` | `tests.test_increment16b_db.DaemonBranches` | test_X5_preview_cut_keeps_unreached_derived_units_covered_by_barrier (tests.test_increment16b_db.DaemonBranches) | **killed** |
| `c16b_host_no_manual_refresh` | HC-1(b): owner command refreshes the report | `upms/hostcheck.py` | `526b612683aa` | `test_HC1_start_manual_periodic_unknown_and_once_only_notices` | `tests.test_increment16b.HostWiring` | test_HC1_malformed_finding_yields_all_unknown_and_supervisor_restarts (tests.test_increment16b.HostWiring); test_HC1_manual_request_returns_all_unknown_when_scheduler_cannot_publish (tests.test_increment16b.HostWiring); test_HC1_partial_reply_times_out_and_next_request_respawns (tests.test_increment16b.HostWiring); test_HC1_request_during_stalled_run_keeps_completed_findings (tests.test_increment16b.HostWiring); test_HC1_retired_supervisor_reaps_its_real_pending_child (tests.test_increment16b.HostWiring); test_HC1_start_manual_periodic_unknown_and_once_only_notices (tests.test_increment16b.HostWiring) | **killed** |
| `c16b_evidence_hides_ancestry_cut` | T17: evidence states an ancestry cut without exposing endpoints | `upms/history.py` | `92988699d1c8` | `test_X5_preview_cut_keeps_unreached_derived_units_covered_by_barrier` | `tests.test_increment16b_db.DaemonBranches` | test_X5_preview_cut_keeps_unreached_derived_units_covered_by_barrier (tests.test_increment16b_db.DaemonBranches) | **killed** |
| `c16br1_reserve_blocks_narrowing` | C09/C-16-6: restrictive permissions bypass reserve | `upms/daemon.py` | `7b8c6ba96551` | `test_W18_X25_X31_disk_reserve_blocks_capture_and_indexing_but_not_restrictions` | `tests.test_increment16b_db.DaemonBranches` | test_W18_X25_X31_disk_reserve_blocks_capture_and_indexing_but_not_restrictions (tests.test_increment16b_db.DaemonBranches) | **killed** |
| `c16br2_retired_checker_abandons_pending_children` | A02: EOF or a broken report pipe retains pending-child duty | `upms/_hostcheck_tool.py` | `936d9e42496f` | `test_HC1_retired_supervisor_reaps_its_real_pending_child` | `tests.test_increment16b.HostWiring` | test_HC1_retired_supervisor_reaps_its_real_pending_child (tests.test_increment16b.HostWiring) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
