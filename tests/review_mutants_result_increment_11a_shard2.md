# Mutant run: increment 11a (c11a_), Unix sockets, model bound, pinned tokenizer, shard 2 of 3

- Time: 2026-11-25T11:50:13+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 5 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `6857838045b4de6b412b882e8006a5a16adf20d2db39156da59e9f84abe8b577`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run in this shard (recorded by shard 1 of this run)
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c11a_bm25_counts_hidden_records` | R11-1: BM25 statistics count only the caller's eligible spans | `upms/index.py` | `d76090c6d4b1` | `test_R11_1_hidden_records_never_order_visible_ones` | `tests.test_increment11a_db.Search` | test_R11_1_hidden_records_never_order_visible_ones (tests.test_increment11a_db.Search) | **killed** |
| `c11a_candidate_cap_as_page_limit` | CAP-1: the candidate cap is its own event, never page_limit | `upms/search.py` | `89fec51833cf` | `test_CAP_1_candidate_cap_is_a_lower_bound_not_a_page_limit` | `tests.test_increment11a_db.Search` | test_CAP_1_candidate_cap_is_a_lower_bound_not_a_page_limit (tests.test_increment11a_db.Search) | **killed** |
| `c11a_formula_repaired` | P-RES: an invalid formula is refused with its position, never repaired | `upms/search.py` | `5a6a8e74bed1` | `test_Q2_P_RES_request_refusals_name_their_reason` | `tests.test_increment11a_db.Search` | test_Q2_P_RES_request_refusals_name_their_reason (tests.test_increment11a_db.Search) | **killed** |
| `c11a_v2_ties_ignore_version_1` | ORD-1: ordering version 2 breaks ties by version 1's order | `upms/search.py` | `f89a4afb8443` | `test_ORD_1_equal_keys_keep_version_1_order` | `tests.test_increment11a.OrderingVersion2` | test_ORD_1_equal_keys_keep_version_1_order (tests.test_increment11a.OrderingVersion2) | **killed** |
| `c11a_unspecified_configuration_accepted` | ORD-1: an unspecified configuration is refused at start | `upms/config.py` | `86d3a5f032ff` | `test_ORD_1_an_unspecified_configuration_is_refused_at_start` | `tests.test_increment11a.Configurations` | test_ORD_1_an_unspecified_configuration_is_refused_at_start (tests.test_increment11a.Configurations) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
