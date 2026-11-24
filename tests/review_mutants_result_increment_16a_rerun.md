# Mutant rerun: c16a_r2_test_restore_is_not_custody after its fixture fix, Unix sockets

- Time: 2026-11-24T22:31:18+00:00
- Runner: `.dev/wip/c14s/mutdriver.py` over `tests/review_mutants.py`'s definitions, preflight and suite runner
- Selection: labels c12_, c13a_, c13b_, c14a_, plus every mutant on a file changed since `1dd9fa6`, restricted to the labels listed in UPMS_MUTANT_ONLY: 1 mutants
- Source code (`src/**/*.py`, `*.sql`) SHA-256: `e0ba088a4136b4d233602d7af39f27f5a3ff0ec29e5781803498653575995866`
- Environment: Python 3.12.16, postgres (PostgreSQL) 16.15, test transport Unix socket
- Control run: not run in this shard (recorded by shard 1 of this run)
- Tests run per mutant: the test classes defining its intended tests (column)

| Mutant | Finding | File | Edits digest | Intended test | Modules | Failing tests | Outcome |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c16a_r2_test_restore_is_not_custody` | BK-5/BK-11(g): working test restores hold deletion completion | `upms/restore_command.py` | `cf5cf4f0074c` | `test_BK5_BK11g_crashed_test_restore_holds_deletion_until_swept` | `tests.test_restore_assembly.ArchiveRestoreCommands` | test_BK11g_test_restore_loads_keys_replays_and_preserves_live_secrets (tests.test_restore_assembly.ArchiveRestoreCommands); test_BK5_BK11g_crashed_test_restore_holds_deletion_until_swept (tests.test_restore_assembly.ArchiveRestoreCommands) | **killed** |

Equivalent mutants (cannot be killed):

- `i3_01_validate_first` (F-I3-01): Validating before looking up the pending entry: since F-I4-01 the committer itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; `i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as defence in depth.
- `i2_06_copy_entry` (F-I2-06): Copying the permission entry instead of rebuilding it: `validate` has already required exactly the keys `who` and `rights`, so the copy and the rebuild are equal.
