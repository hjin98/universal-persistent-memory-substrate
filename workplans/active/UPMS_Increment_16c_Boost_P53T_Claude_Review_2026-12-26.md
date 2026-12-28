# P53T · Review of the bounded retirement search

26 December 2026 · SSDP 7.2.1 · reviewer Claude (Opus 5.6), cross-family · state F123

## Verdict: NO-PASS, one must, older than P53T

P53T's search gives the plain rule's answers for unit keys, and the slow case of the last review is gone. The must is older code in the same functions: other kinds of key are still compared by position alone. It counts because this round stays open for "a key destroyed too early".

## Findings

**F-RP53T-01 · must · After a restore, a scope key is destroyed while an archive that holds it exists.**
*Place:* `keys._archive_filter`, the branch without a unit.
*Seen with a real restore:* archive A cut at 9, archive B at 37, both on one local target. A was restored with the whole log. The new store stood at 18, because internal commits are not in the log. Reconciliation closed. The scope key was rotated (retired at 23); I removed A. `destroy_scope_key` then returned `destroyed` and removed the key from the key store, while B, listed as existing, holds it.
*Weight:* D4 §§5.2 and 15 forbid it. No data was lost: B carries its own copy and still restores. No deletion's state depends on it. Index, hub and segment keys use the same branch (read, not run).
*Repair:* use `archive_covers` there too, with `int8range(created, removed)` as the window. Tried: the key stays `retired` with `archive_copies`; `test_keys` (26), `test_archive_custody` (13) and the ENC-1(g) inventory test pass.

**F-RP53T-02 · limit · Two shapes still cost keys × archives, with nothing due.**
*Place:* the exact probe in `_RETIRE_STATES`. It reads every cut in the window of a long-lived unit.
*Seen:* the `wide` rows below, in each sweep.
*Repair (not tried):* after a full pass with nothing due, remember the newest archive write and skip the search for destroyed keys until a newer one exists.

**F-RP53T-03 · limit · The custody tests miss six of seven faults that I planted in the search.**
For example: no unknown-cut shortcut; unmarked cuts dropped; the window's first position left out. Such a fault only skips or repeats the recheck of a key already destroyed; the shown state is computed separately.
*Repair:* one table test of `_retirement_batch`.

## Answers

**1. Equal to the plain rule?** Yes, for unit keys. My own simulation of store lives records what each archive file really holds. It covers repeated restores, lost log ends, replayed units, equal and unknown cuts, staged and unmarked archives. In 3,985 stores (2,814 restored, 1,004 more than once) the due keys, the plan, one real `destroy_retired` and the shown state agreed. No key was finished while a file held its unit. Once all copies had left, one sweep ended the work in every store. A lost target still holds until its copy is recorded as gone.

**2. The shortcuts.** Safe alone and together. An unknown cut counts for every unit; another history's cut counts for every unit not born after the restore. The simulation failed when I removed either one.

**3. Cost.** 5,000 keys, 1,000 archives:

| Shape | Search | Page with judgment |
| --- | ---: | ---: |
| wide: old cuts inside every window | 0.34 s | 0.33 s |
| wide: another history's rows renewed later | 1.07 s | 1.06 s |
| 1,000 newer unknown cuts | 0.01 s | 1.37 s, 64 due |
| after a restore, old archives exist | 0.01 s | 1.38 s, 64 due |

In the two held shapes the sweeps judge the same keys again until the archives leave (F-RP53R-02), each within its 5 s budget.

**4. Migration 47.** File, digest and schema record agree. Passed: `test_upgrade_one_transaction` 35, `test_upgrade_source` 18, `test_migrate` 17. `SourceVersionStage` with `OlderSchemas`: 18.

**5. Planted faults.** All four fail at the assertion that they name.

## Not checked

Real providers, power loss, real store sizes, `test_upgrade_image`, `test_deletion`, `test_archive_ops`, `test_replica`, the rest of `test_restore`. The simulation uses synthetic rows. D1 and D2 were not relied on.

## SHA-256

| File | SHA-256 |
| --- | --- |
| `scratch/P53T.diff` | `6403cb90c15b4a6609ed05723114b3e59e3265274e53ccbbd0f445245207b6f9` |
| P53T report | `95836315424ecdb98de8eea6a04882ae82baf627c2308c6c0a99ed3b0f0815e4` |
| `src/upms/keys.py` | `f72d4af116f2b22d5f2ae4d1da1149ac44d2e827c7c28be1498e4d1762f525c8` |
