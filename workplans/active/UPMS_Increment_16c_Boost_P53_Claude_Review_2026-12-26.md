# P53 · Which archive copies a deletion waits for · Claude review

**NO-PASS.** 26 December 2026 · SSDP 7.2.1 · Reviewer: Claude (AI, Opus 5.6), from the other model family than the builder (Codex, GPT-6.2 Sol). This review accepts nothing. No SERIOUS CHALLENGE to a text.

The readings are right and the shared comparison is a good design. Four things must change first: an existing store cannot be upgraded, one kind of deletion never ends, two queries become far too slow, and the new code cannot write on an older schema, which stops the upgrade tests.

## Findings

**F-RP53-01 · must · No existing store can be upgraded with this piece.**
Place: `src/upms/db/recorded_schema.json` (not in the diff). `upms upgrade` reads it before it writes anything (`upgrade_in_place.apply`) and refuses unless it was made for exactly the code's steps.
How seen: `tests.test_upgrade_one_transaction.RecordedSchema` gives 1 failure and 3 errors here, `schema_unsupported` / `schema_record_missing`; on the base all 6 pass. The report does not mention it.
Repair: run `tools/record_schema.py` after the final number and text of the migration. In a scratch copy the 6 tests then pass. Do it again at the merge, after the renumbering with P35S.

**F-RP53-02 · must · A deletion whose memory is missing from the restored store never ends.**
Place: `archive_unit_window` in 0046. With no key row, `bool_and` is NULL and the window has no end. With no record row it has no start. Every archive ever made then counts, also each new one.
For the owner: capture a memory, delete it, lose the machine before the next archive, restore the last archive with the full log. Replay applies the deletion although its memory is not there (`needed_refs` is empty). From the first later archive on, the deletion shows `purged_live`, for good, because a daily archive always exists.
How seen: I replayed the real log entry with an absent revision. Before a later archive: `complete`. After one: `purged_live` over recorded `complete`, that archive listed. The base says `complete` both times. D4 §12.6 excludes this: "A later archive holds neither, so it is not a copy".
Repair: when no key row exists, end the window at the purge position of the deletion that names the unit (`deletion_unit` joined to `deletion.purged_position`). The start stays unknown, so older archives still count. Tried in a scratch copy: `complete`. Add this case as a test; the present test for a missing creation keeps the key row and so misses it.

**F-RP53-03 · must · The cost grows with destroyed keys times archives, and with units times archives.**
Places: `keys._RETIRE_STATES` (each minute's sweep and its commit) and `deletion._copies` with `archive_covers` (status and each completion check).
Measured on synthetic rows, archives cut after the purge, on a loaded host:

| Destroyed keys, archives, units of one deletion | Search for keys to retire | `_copies` | `deletion_status` |
| --- | --- | --- | --- |
| Base: 10,000, 300, 2,000 | 0.001 s | 0.002 s | 0.014 s |
| P53: 1,000, 100, 1,000 | 4.8 s | 2.8 s | 8.4 s |
| P53: 5,000, 100, 1,000 | 24.3 s | 2.9 s | 8.8 s |

Inventory rows stay after their copies have gone, so 100 rows are about three months of daily archives on one target. The sweep has a budget of 5 s and holds backup and restore out while it runs; one such query cannot be stopped by the budget. By reading: `_completion` repeats `_copies` for up to 16 deletions inside a commit, so other writes wait.
Repair, two small query changes: (a) in `_RETIRE_STATES` compare cheaply first (other history, no cut, or cut before `wrapped_removed_position`) and call the function only for the rest: 24.5 s became 0.14 s. (b) Join the windows of a deletion with `range_agg` into one multirange and read the current history once: 3.0 s became 0.006 s. A multirange keeps the gaps between units, so it is not the "one summary" fault. The rest of the status time is `_retirement_ready` for each key; ask its archive, staging and restore questions once per deletion. Add a test with a bound on calls or plan, not on seconds.

**F-RP53-04 · must · The new code cannot write or replay an archive on a schema before 46.**
Places: `archive.build` calls `upms_meta.archive_history`; the `archive_copy` handler always writes `cut_history` and `may_have_written`.
What breaks: (a) the source stage, which replays the log with today's handlers on schema 44 (question 4); (b) the fixture of `tests.test_upgrade_one_transaction`, which makes its old store at schema 40 with today's code. All its `UpgradeCase` classes use that one fixture, and they carry the evidence of D4 §5.4 (U1 to U5 of Amendment 8).
How seen: `U3Registries` fails here in the fixture with `UndefinedFunction` and `UndefinedColumn`; on the base it passes.
Repair: write and read the two columns and the history only where the schema has them, in one place in `backup.py` and one in `archive.py`; then run that module, `test_upgrade_source` and `test_upgrade_image`.

**F-RP53-05 · limit · After a restore, every older archive counts for memories written after the restore.**
Place: `archive_covers`: another history always counts. An archive from before the restore cannot hold a unit created after it.
How seen: archive, then a restore record, then capture and delete: `purged_live` with that archive listed; the base says `complete`. It ends when the old archives rotate out. For a provider's copy without a stated end it ends only by the owner's attestation. I do not call it a must, because the build note's rule 1 asked for it and the usual wait is bounded.
Repair in the same function: another history counts unless the unit's creation is later than the last restore record; unknown stays counted. I tried it together with the repair of F-RP53-02 in a scratch copy: the probe shows `complete`, and P53's nine tests pass.

**F-RP53-06 · limit · No test notices when the history gets lost on its way to the row.**
Three more planted faults pass all nine P53 tests: `Built.cut_history` always None; `publish` stores None; the staging row stores None. After a restore each would make every new archive count for ever. The tests write the history by hand.
Repair: one test that inserts a restore record, runs a real archive, and checks both rows and that the archive does not count for an older, finished deletion.

**F-RP53-07 · limit · The status lists the copy but not why it counts.**
An owner sees an archive from before a memory existed, or a `complete` that became `purged_live`, with no reason. Repair: a word on the copy, for example `counted_because`: `unknown_creation` or `before_restore`.

**F-RP53-08 · limit, for the merge · A stale hunk.**
The diff changes `tests/test_increment16c8b_db.py`, which the report does not list. It is not the builder's work: the base F98b received an edit there after the copy was made. Leave this hunk out, or F98b's edit is undone.

**F-RP53-09 · wish.** 0031's fallback to the deletion's own position still feeds the restore source and the physical backups (`custody_summary.created`). Every present writer gives a creation, so I found no way to reach it. Say so in the code or remove it.

## Answers

**1. Do the repairs follow from the text?** Yes, and I found no ratified sentence that forbids one, with one exception in rule 1.
- I read core 6.34 §§12.4, 12.7 and 15 B1 in the file bound by hash. The sentences that the builder took from 6.29 stand there in the same sense. Amendment 1 of the core and D4 Amendments 10, 14, 15, 17 and 19 do not change which copies count (searched by term, and the places read); 19 says so itself.
- *Rule 1.* A cut at the creation can hold the unit, so core §12.7 counts it. D4 §12.6 "after the unit's creation" describes the list and excludes only later archives. An unknown creation counts. The exception is F-RP53-02: there a ratified sentence does forbid the result.
- *Rule 5.* "No archive was written while the content existed" is one of two ways in which no untracked copy can hold the content. A send after the purge from an earlier cut can still write it, so the general condition of core §12.7 decides. Asking is right.
- *Rule 7.* `complete` holds only while no untracked copy can hold the content. Showing `managed_complete` and keeping the record is right.
- *Rule 8.* D4 §5.2 forbids `destroyed` while a copy survives. Showing `destroy_pending`, keeping the first position and never recreating the wrapped key is right.

**2. Is the comparison right?** For units with a record and a key: yes. Creation is the record's or result's position. The key row is written in the same commit. The end is the later of payload cleanup and removal of the last wrapped form, over all key versions. The history marks positions that a restore can use again.
- *Holds the content and is not counted:* none found. I looked at staged rows without a cut, results, cuts between payload and key, old rows after an earlier restore, replayed entries without a history, and failed sends.
- *Cannot hold it and is counted:* for ever in F-RP53-02; until rotation or attestation in F-RP53-05.
- `name_exists` from a remote `put` proves that nothing was sent: the listing comes before the copy command. Locally the file is created exclusively.

**3. Migration 0046.** One transaction, plain SQL. The two new columns with a default need no rewrite of the table, so its own cost does not grow with the store. Old rows then say: history unknown, read as "the original history"; every old archive attempt "may have written"; old destroyed keys "not checked again yet".
- Store without a restore: old cuts compare as before. An old refused attempt can bring one more question.
- Store with a restore behind it: all old cuts count until they leave, so finished deletions can go back to `purged_live`.
- Old destroyed keys that an old archive covered are checked once more, 64 in a commit.
- It cannot be used on an existing store until F-RP53-01 is repaired. The cost after the migration is F-RP53-03. After the renumbering change: the file name, `MIGRATIONS`, `ONE_TRANSACTION`, `UPGRADE_FROM`, the recorded schema, and the four places in `test_upgrade_one_transaction` that use 46 as a step this code does not know.

**4. "Binds build 45".** It is `_SOURCE_STAGE_BUILD_VERSION = 45` in `src/upms/restore.py`, checked by `_source_stage_registry()`. It guards the private stage that loads a schema-44 archive and replays the log there, for the recovery image. By my reading ordinary `upms upgrade` and ordinary restore do not use it.
- It must be renewed by hand for each migration, on purpose: "New builds need their own compatibility evidence". No earlier migration had to. The line came on 14 December (commit `2f00cfc`) already with 45, when 45 was the last step and changed only grants. The next step is the first case.
- Raising the number is not enough. I set it to 46 in a scratch copy: `test_upgrade_source` and `test_upgrade_image` then stop in setup (13 classes) with the errors of F-RP53-04. First let the code work on schema 44. Then set the number to the last step after the merge, P35S included, and run both modules and `test_restore.SourceVersionStage`, which stops in the same way here. If P35S also writes new columns in a replayed entry, it has the same duty.

**5. The tests.** The six planted faults fail on the right assertions (logs read, not run again). They are not in `tests/review_mutants.py`. To add, all with `tests.test_archive_custody.Custody`:

| Fault | File and change | Test |
| --- | --- | --- |
| separate key comparison | `keys.py`, `_archive_filter`: `archive_unit_window(...) @> cut`, without the history | `test_incomparable_cut_and_missing_creation` |
| one summary for all units | `keys.py`, `_archive_filter`: `range_merge(range_agg(...))` over the deletion's units | `test_cuts_and_two_units` |
| send time for the cut | `deletion.py`, `_copies`: `commit_position` for `lower(covered_positions)` | `test_unasked_end_send_after_purge_and_no_send` |
| clean-up read as never written | `backup.py`, update: `may_have_written = %s AND NOT %s` | the same |
| only the display changed | `keys.py`, `_RETIRE_STATES`: `false AND k.state = 'destroyed'` | `test_old_states_two_targets_and_independent_staging` |
| always ask | `deletion.py`, `_after_custody`: drop `not outside or` | `test_unasked_end_send_after_purge_and_no_send` |

Add the three of F-RP53-06 and the absent unit of F-RP53-02. The tests use no wall-clock limits that a slow host would break.

**6. What the owner will notice.** After a restore, finished deletions can return to `purged_live` until all older archives have left, and keys to `destroy_pending`. After a send that broke off, or a restore with an accepted gap, one more question comes for each deletion concerned, also for old ones shown as `complete`. The status names the copies and keeps the recorded state; it does not say why (F-RP53-07). With F-RP53-03 the status also answers in seconds.

## Evidence and limits

- **Material findings:** F-RP53-01 to -09.
- **Realized results:** I ran and read synthetic database tests and timings only. Examined: the full diff, the paths it uses, the base for each difference. Runs: P53's nine tests pass; `test_archive_ops` passes; `test_deletion` with `test_keys` has one failure in 97, a mirror status test that fails the same way on the base. `test_restore` with `test_migrate`: 64 run, one class stops in setup (`SourceVersionStage`, question 4). `test_increment16c8b_db`: 16 cases met the host's disk reserve; I ran their class again and it passes. Not examined: real targets or providers, a whole restore for F-RP53-02 (I replayed its log entry), the replica, a real owner's store, power loss, the full suite. `UpgradeCase` in `test_migration_contract` could not run here, because my sandbox refuses its folder.
- **Variants:** one candidate against its base; three sizes for timing; two versions of a trial repair, the first refused by an existing test; three added faults. No choice among results.
- **D1 and D2:** I relied on neither for a consequential judgment.

## SHA-256

| File | SHA-256 |
| --- | --- |
| `P53.diff` | `ade5d350cb5afa027e33421f4922717b71d4c6a15f41aad8d0240fb9cf40e2cf` |
| the builder's report | `f1bcb105bf84bc53db8ec0001a019cf9f20a9c31e0e486be40699edb264a684f` |
| core 6.34 as read | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |

The eight changed files have the values that the builder's report gives; I checked each.
