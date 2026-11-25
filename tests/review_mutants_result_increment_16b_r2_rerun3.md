# Mutant rerun: the 26 mutants whose intended tests the 16b round-two fixture fixes touch, Unix sockets, shard 3 of 4

- Time: 2026-11-25T06:19:28+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 6 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `8e01e11437098b0711b6a1f9e6317f9387839844b4394c7a57ce7ce33e1d7a43`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run by the driver (UPMS_CONTROL=0). The whole suite ran alone just before at `467510f` over Unix sockets and passed, 1 skipped (`.dev/logs/wt16b2_unix2.log`)
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c13a_r3_omitted_conflict_loses_support` | F-I13AR2-A01 counted conflicts keep all sources | `upms/coordination.py` | `f6fd925072fe` | `test_R3_ninth_claim_supports_expansion_and_inherits_into_a_note`, `test_R3_counted_relationships_keep_the_ninth_peers_sources` | `tests.test_overview.LineLogic`, `tests.test_overview.MissingCoordinationRelationships` | test_R2_large_population_caps_relationships_sources_and_tokenizer_inputs (tests.test_overview.LineLogic); test_R3_counted_relationships_keep_the_ninth_peers_sources (tests.test_overview.LineLogic); test_R3_ninth_claim_supports_expansion_and_inherits_into_a_note (tests.test_overview.MissingCoordinationRelationships); test_R3_overbound_coordination_line_is_omitted_as_a_unit (tests.test_overview.LineLogic); test_R4_expand_keeps_every_dependency_above_the_hub_limit (tests.test_overview.LineLogic) | **killed** |
| `c16b_disk_indexing_admitted` | X25: indexing cannot start below the reserve | `upms/index_jobs.py` | `92ba5dd6898a` | `test_W18_X25_X31_disk_reserve_blocks_capture_and_indexing_but_not_restrictions` | `tests.test_increment16b_db.DaemonBranches` | test_W18_X25_X31_disk_reserve_blocks_capture_and_indexing_but_not_restrictions (tests.test_increment16b_db.DaemonBranches) | **killed** |
| `c16b_host_no_daily_run` | HC-1(b): report every 24 hours | `upms/hostcheck.py` | `98a1dc1cf457` | `test_HC1_start_manual_periodic_unknown_and_once_only_notices` | `tests.test_increment16b.HostWiring` | test_HC1_start_manual_periodic_unknown_and_once_only_notices (tests.test_increment16b.HostWiring) | **killed** |
| `c16b_capture_bypasses_disk` | W-18: reserve is an ingestion admission condition | `upms/capture.py` | `4599504d30a3` | `test_W18_X25_X31_disk_reserve_blocks_capture_and_indexing_but_not_restrictions` | `tests.test_increment16b_db.DaemonBranches` | test_W18_X25_X31_disk_reserve_blocks_capture_and_indexing_but_not_restrictions (tests.test_increment16b_db.DaemonBranches) | **killed** |
| `c16br1_host_reuses_stalled_monitor` | C08: a stalled report retires its supervisor | `upms/hostcheck.py` | `2fe7d0721792` | `test_HC1_partial_reply_times_out_and_next_request_respawns` | `tests.test_increment16b.HostWiring` | test_HC1_malformed_finding_yields_all_unknown_and_supervisor_restarts (tests.test_increment16b.HostWiring); test_HC1_partial_reply_times_out_and_next_request_respawns (tests.test_increment16b.HostWiring); test_HC1_retired_supervisor_reaps_its_real_pending_child (tests.test_increment16b.HostWiring) | **killed** |
| `c16br2_host_kills_retired_supervisor` | A02: retirement preserves the child collection owner | `upms/hostcheck.py` | `c100f66f7bb6` | `test_HC1_retired_supervisor_reaps_its_real_pending_child` | `tests.test_increment16b.HostWiring` | test_HC1_retired_supervisor_reaps_its_real_pending_child (tests.test_increment16b.HostWiring) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
