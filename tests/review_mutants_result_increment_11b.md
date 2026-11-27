# Mutant run: increment 11b at d33326e (c11b_ and the re-anchored c11a_configuration_not_recorded), Unix sockets, model and pinned tokenizer bound

- Time: 2026-11-27T20:16:49+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 9 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `9eeaf01902c6de66333815e6837be9b4118e0e942bec88df32f288c25e361647`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run in this shard (recorded by shard 1 of this run)
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c11a_configuration_not_recorded` | ORD-1: the plan records the served configuration's versions | `upms/search.py` | `75e7555990f4` | `test_ORD_1_configuration_2_records_its_versions_and_reports_at_session_open` | `tests.test_increment11a_db.ConfigurationTwo` | test_ORD_1_configuration_2_records_its_versions_and_reports_at_session_open (tests.test_increment11a_db.ConfigurationTwo) | **killed** |
| `c11b_section_never_chosen` | EXP-1: a section that fits is returned whole | `upms/reads.py` | `d178c784b1b5` | `test_EXP_1_a_span_in_a_section_that_fits_returns_the_section` | `tests.test_increment11b_db.Expand` | test_EXP_1_a_span_in_a_section_that_fits_returns_the_section (tests.test_increment11b_db.Expand) | **killed** |
| `c11b_section_fit_unchecked` | EXP-1: a section is returned only when it fits the content bound | `upms/reads.py` | `5dea61040a3e` | `test_EXP_1_a_section_that_does_not_fit_returns_the_target_with_its_neighbours` | `tests.test_increment11b_db.Expand` | test_EXP_1_a_section_that_does_not_fit_returns_the_target_with_its_neighbours (tests.test_increment11b_db.Expand); test_EXP_1_without_a_model_a_chunk_is_refused_and_spans_are_the_neighbours (tests.test_increment11b_db.Expand) | **killed** |
| `c11b_neighbors_ignored` | EXP-1: neighbors widens the target by chunks on each side | `upms/reads.py` | `9d6feff0cb58` | `test_EXP_1_a_section_that_does_not_fit_returns_the_target_with_its_neighbours` | `tests.test_increment11b_db.Expand` | test_EXP_1_a_continuation_keeps_the_first_pages_range (tests.test_increment11b_db.Expand); test_EXP_1_a_section_that_does_not_fit_returns_the_target_with_its_neighbours (tests.test_increment11b_db.Expand) | **killed** |
| `c11b_chunk_ignored` | EXP-1: a chunk target is the served version's chunk | `upms/reads.py` | `eb07ba0ca065` | `test_EXP_1_a_proposal_chunk_expands_to_its_section_and_its_bytes` | `tests.test_increment11b_db.Expand` | test_EXP_1_a_proposal_chunk_expands_to_its_section_and_its_bytes (tests.test_increment11b_db.Expand) | **killed** |
| `c11b_coordination_uncounted` | T159: coordination records are counted | `upms/discover.py` | `5e213641c929` | `test_T159_counts_by_scope_month_and_kind_with_units_and_a_snapshot` | `tests.test_increment11b_db.Discover` | test_T159_a_narrowing_search_reports_the_unexplored_cells_with_their_sizes (tests.test_increment11b_db.Discover); test_T159_counts_by_scope_month_and_kind_with_units_and_a_snapshot (tests.test_increment11b_db.Discover) | **killed** |
| `c11b_counts_ignore_eligibility` | T159: counts are over eligible records only | `upms/discover.py` | `21e41ceac043` | `test_T159_counts_only_eligible_records` | `tests.test_increment11b_db.Discover` | test_T159_counts_only_eligible_records (tests.test_increment11b_db.Discover) | **killed** |
| `c11b_unexplored_empty` | R14 item 4: unexplored cells are reported with their sizes | `upms/discover.py` | `14c11806d1a2` | `test_T159_a_narrowing_search_reports_the_unexplored_cells_with_their_sizes` | `tests.test_increment11b_db.Discover` | test_T159_a_narrowing_search_reports_the_unexplored_cells_with_their_sizes (tests.test_increment11b_db.Discover) | **killed** |
| `c11b_refine_any_plan` | C-10.7-5: only the caller's own plan is refined | `upms/search.py` | `0f423d8afea9` | `test_C_10_7_5_only_the_callers_own_plan_can_be_refined` | `tests.test_increment11b_db.Discover` | test_C_10_7_5_only_the_callers_own_plan_can_be_refined (tests.test_increment11b_db.Discover) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
