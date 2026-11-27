# Mutant run: increment 11b at 90fd222 with the strengthened chunk test (c11b_chunk_ignored), Unix sockets, model and pinned tokenizer bound

- Time: 2026-11-27T20:41:03+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 1 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `0f6cb7b1d57579a692c2d7a1cda14ef41ae0c801d2cb83f4e136c5a5a5c626b0`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run in this shard (recorded by shard 1 of this run)
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c11b_chunk_ignored` | EXP-1: a chunk target is the served version's chunk | `upms/reads.py` | `eb07ba0ca065` | `test_EXP_1_a_proposal_chunk_expands_to_its_section_and_its_bytes` | `tests.test_increment11b_db.Expand` | test_EXP_1_a_proposal_chunk_expands_to_its_section_and_its_bytes (tests.test_increment11b_db.Expand) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
