# Mutant rerun: the 26 mutants whose intended tests the 16b round-two fixture fixes touch, Unix sockets, shard 2 of 4

- Time: 2026-11-25T06:19:28+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 7 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `8e01e11437098b0711b6a1f9e6317f9387839844b4394c7a57ce7ce33e1d7a43`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run by the driver (UPMS_CONTROL=0). The whole suite ran alone just before at `467510f` over Unix sockets and passed, 1 skipped (`.dev/logs/wt16b2_unix2.log`)
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c13a_overview_no_catch_up` | T46 serve changes despite outbox lag | `upms/overview.py` | `b30f6a97afd8` | `test_T46_catches_up_same_result_before_and_after_outbox` | `tests.test_overview.OverviewCases` | test_COORD1_latest_checkpoint_changes_and_opaque_watermark (tests.test_overview.OverviewCases); test_T36_regeneration_hook_with_existing_correction_metadata (tests.test_overview.OverviewCases); test_T46_catches_up_same_result_before_and_after_outbox (tests.test_overview.OverviewCases); test_T63_overview_releases_exact_lines_and_revisions (tests.test_overview.OverviewCases); test_V13_line_union_withholds_when_older_source_is_restricted (tests.test_overview.OverviewCases); test_X21_grant_change_appears_with_opaque_identity (tests.test_overview.OverviewCases) | **killed** |
| `c16b_disk_essential_blocked` | X31(w): restrictive controls continue at the reserve | `upms/daemon.py` | `73f5f7bfe42f` | `test_W18_X25_X31_disk_reserve_blocks_capture_and_indexing_but_not_restrictions` | `tests.test_increment16b_db.DaemonBranches` | test_W18_X25_X31_disk_reserve_blocks_capture_and_indexing_but_not_restrictions (tests.test_increment16b_db.DaemonBranches) | **killed** |
| `c16b_host_no_start` | HC-1(b): report on each startup | `upms/hostcheck.py` | `8e6c89cde76e` | `test_HC1_start_manual_periodic_unknown_and_once_only_notices` | `tests.test_increment16b.HostWiring` | test_HC1_start_manual_periodic_unknown_and_once_only_notices (tests.test_increment16b.HostWiring) | **killed** |
| `c16b_host_raw_log` | HC-1(f): logs contain check names and levels only | `upms/hostcheck.py` | `47e4266e5205` | `test_HC1_start_manual_periodic_unknown_and_once_only_notices` | `tests.test_increment16b.HostWiring` | test_HC1_start_manual_periodic_unknown_and_once_only_notices (tests.test_increment16b.HostWiring) | **killed** |
| `c16br1_host_bad_finding_accepted` | C08: malformed findings are rejected inside the supervisor boundary | `upms/hostcheck.py` | `a528b74aaac6` | `test_HC1_malformed_finding_yields_all_unknown_and_supervisor_restarts` | `tests.test_increment16b.HostWiring` | test_HC1_malformed_finding_yields_all_unknown_and_supervisor_restarts (tests.test_increment16b.HostWiring) | **killed** |
| `c16br1_deleted_authored_input_unmarked` | C09/X5: authored descendant evidence labels a deleted input | `upms/history.py` | `1b630deeb0d8` | `test_X5_preview_cut_keeps_unreached_derived_units_covered_by_barrier` | `tests.test_increment16b_db.DaemonBranches` | test_X5_preview_cut_keeps_unreached_derived_units_covered_by_barrier (tests.test_increment16b_db.DaemonBranches) | **killed** |
| `c16br2_host_exchange_budget_before_ready` | N2: report budget excludes supervisor initialization | `upms/hostcheck.py` | `1ea9f328eaab` | `test_HC1_exchange_deadline_begins_after_supervisor_ready` | `tests.test_increment16b.HostWiring` | test_HC1_exchange_deadline_begins_after_supervisor_ready (tests.test_increment16b.HostWiring) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
