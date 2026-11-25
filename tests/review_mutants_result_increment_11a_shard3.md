# Mutant run: increment 11a (c11a_), Unix sockets, model bound, pinned tokenizer, shard 3 of 3

- Time: 2026-11-25T11:50:14+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 5 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `6857838045b4de6b412b882e8006a5a16adf20d2db39156da59e9f84abe8b577`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run in this shard (recorded by shard 1 of this run)
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c11a_absence_without_complete_execution` | T143: absence only when every part was evaluated and no cap reached | `upms/search.py` | `dbf895da658c` | `test_T143_exact_answer_absence_and_the_recorded_plan` | `tests.test_increment11a_db.Search` | test_T143_exact_answer_absence_and_the_recorded_plan (tests.test_increment11a_db.Search) | **killed** |
| `c11a_proposals_counted_as_exact` | T141/R4: similarity proposals are never counted in the exact total | `upms/search.py` | `61df79f60ac6` | `test_T141_similarity_only_hit_is_a_labeled_uncounted_proposal` | `tests.test_increment11a_db.SimilaritySearch` | test_T141_similarity_only_hit_is_a_labeled_uncounted_proposal (tests.test_increment11a_db.SimilaritySearch) | **killed** |
| `c11a_min_position_ignored` | POS-1: a position beyond the reached one is refused, never answered as current | `upms/search.py` | `3faaccafa076` | `test_POS_1_min_position_beyond_the_reached_position_is_refused` | `tests.test_increment11a_db.Search` | test_POS_1_min_position_beyond_the_reached_position_is_refused (tests.test_increment11a_db.Search); test_R11_1_hidden_records_never_order_visible_ones (tests.test_increment11a_db.Search) | **killed** |
| `c11a_v2_group_dropped` | ORD-1: ordering version 2 fuses the similarity group too | `upms/search.py` | `a49652583684` | `test_ORD_1_fusion_equals_the_reference_with_version_1_ties` | `tests.test_increment11a.OrderingVersion2` | test_ORD_1_fusion_equals_the_reference_with_version_1_ties (tests.test_increment11a.OrderingVersion2) | **killed** |
| `c11a_configuration_not_recorded` | ORD-1: the plan records the served configuration's versions | `upms/search.py` | `7c1ae44e89d1` | `test_ORD_1_configuration_2_records_its_versions_and_reports_at_session_open` | `tests.test_increment11a_db.ConfigurationTwo` | test_ORD_1_configuration_2_records_its_versions_and_reports_at_session_open (tests.test_increment11a_db.ConfigurationTwo) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
