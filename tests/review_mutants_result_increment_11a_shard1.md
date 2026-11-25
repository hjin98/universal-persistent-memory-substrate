# Mutant run: increment 11a (c11a_), Unix sockets, model bound, pinned tokenizer, shard 1 of 3

- Time: 2026-11-25T11:50:31+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 6 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `6857838045b4de6b412b882e8006a5a16adf20d2db39156da59e9f84abe8b577`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run in this shard (recorded by shard 1 of this run)
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c11a_population_not_bound_to_caller` | T14/R5: the population is fixed under the caller's eligibility before any route | `upms/search.py` | `82c288a6be4a` | `test_T14_tagged_record_never_reaches_the_reader` | `tests.test_increment11a_db.Search` | test_T14_tagged_record_never_reaches_the_reader (tests.test_increment11a_db.Search) | **killed** |
| `c11a_budget_skip_unreported` | T143/T166: a route left for the work budget is reported, never silently skipped | `upms/search.py` | `9a5bbd4bbea4` | `test_T143_exact_answer_absence_and_the_recorded_plan` | `tests.test_increment11a_db.Search` | test_T143_exact_answer_absence_and_the_recorded_plan (tests.test_increment11a_db.Search) | **killed** |
| `c11a_identifier_not_resolved` | P-RES: an exact record identifier resolves deterministically | `upms/search.py` | `b9f03ce7f642` | `test_P_RES_mentions_resolve_by_rule_and_identifiers_are_exact` | `tests.test_increment11a_db.Search` | test_P_RES_mentions_resolve_by_rule_and_identifiers_are_exact (tests.test_increment11a_db.Search) | **killed** |
| `c11a_continuation_restarts` | T165/PG-1: a continuation pages on from where the last page ended | `upms/search.py` | `27a22a417be5` | `test_T165_pages_continue_and_totals_hold` | `tests.test_increment11a_db.Search` | test_T165_pages_continue_and_totals_hold (tests.test_increment11a_db.Search) | **killed** |
| `c11a_guidance_always` | SRCH-1: the search guidance appears only under configuration 2 | `upms/mcp.py` | `52ca0d7d776b` | `test_SRCH_1_guidance_only_under_configuration_2_and_the_tools_fit` | `tests.test_increment11a.Configurations` | test_SRCH_1_guidance_only_under_configuration_2_and_the_tools_fit (tests.test_increment11a.Configurations) | **killed** |
| `c11a_plan_text_in_clear` | D4 §5.2: the asker's text is sealed in the plan, never stored in the clear | `upms/search.py` | `9d9f3016b996` | `test_T143_exact_answer_absence_and_the_recorded_plan` | `tests.test_increment11a_db.Search` | test_T143_exact_answer_absence_and_the_recorded_plan (tests.test_increment11a_db.Search) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
