# Mutant run: increment 11b over c6c4371, the owner's ruling D-196, Unix sockets, model and pinned tokenizer bound

- Time: 2026-11-29T07:44:45+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 2 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `00668363beea148666dcb9ee28b14dc8b79e3aabcdc67a9ba79bae167c24aebe`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run in this shard; the control is the module run beside it, .dev/logs/i11b_d196_mod.log
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c11b_d196_proposal_served` | D-196: no similarity proposal without query text | `upms/discover.py` | `a56d6fc05608` | `test_X31_n_no_proposal_over_many_similar_spans_and_get_overview_named_as_hub` | `tests.test_increment11b_db.OwnerD196` | test_X31_n_no_proposal_over_many_similar_spans_and_get_overview_named_as_hub (tests.test_increment11b_db.OwnerD196) | **killed** |
| `c11b_d196_hub_dropped` | D-196: get_overview named, labeled, as hub orientation | `upms/discover.py` | `1aebc2fbf457` | `test_X31_n_no_proposal_over_many_similar_spans_and_get_overview_named_as_hub` | `tests.test_increment11b_db.OwnerD196` | test_X31_n_no_proposal_over_many_similar_spans_and_get_overview_named_as_hub (tests.test_increment11b_db.OwnerD196) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
- `c11a_r7_hidden_count` (R6-1, R7-1): Checking the coordination scan's deadline at every row, hidden ones too, instead of once before the rows and at readable rows: since F-I11AR2-01 the scan checks once more at its end, and the deadline is a monotonic clock, so a stop at a hidden row answers as the original's stop at the next readable row or at the end (no readable row passes in between, and hidden rows add nothing). Only the number of clock reads differs. The answer's independence from hidden rows is still tested by `RepairsSix.test_R6_1_R7_1_...` and `AstraTwo`.
