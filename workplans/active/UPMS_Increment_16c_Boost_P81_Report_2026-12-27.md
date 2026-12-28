# P81 · repairs of F-CC-01 to F-CC-05 · 2026-12-27

Author: Claude (Opus 5.6), as D4 implementer. Not reviewed by anyone else yet. Method: SSDP 7.2.1. Authority: D4 0.86,
evidence 1.90 and core 6.34. No schema step, no change of a contract, no new option. All five findings were right.

## What was wrong and what changed

**F-CC-01. A correction reopened a closed coordination record.** `correct` did not read the status, so a new text
made a closed record open again. Core §6.9 has no way back to `open`. A new text on a record that is not open is now
refused with `revision_conflict`, with the same `current_revision` as a refused closing (`lifecycle._may_replace`).
The check runs before the log and again under the commit lock. So a closing that commits in between wins, and the log
entry becomes void.

*One difference from the brief.* A retraction (`correct` without a new text) of a closed record still works. It
changes no status, and core §6.3 gives the author the right to retract.

**F-CC-02. A redaction or correction ended a suppression.** The check looked for a suppression of exactly this
revision, and the replacement is a new one. The check now asks for the last act on any revision with the same
`logical_id` (`lifecycle.suppressed`, and the list form in `authz._BATCH_INPUTS`). Search, contexts, overview,
`expand`, coordination lines and history all use one of these two. Nothing new is written, so there is nothing that a replay
or a restore could lose, and data from before this change is right too. I did not build the other way, a control for
the replacement: it needs a new write in three commit paths.

`lift_suppression` on the present revision ends it. A deliberate suppression after the change works as before.

*What the owner sees in `get_history`.* While the item is put away, every revision that is neither redacted nor
deleted reads `suppressed`. An old revision then does not read `corrected`, but its correction stays in its
`controls`. The suppression stays listed at the revision that it named. The new revision has no control of its own, so
its line does not say where the suppression was set. After the lift the old revision reads `corrected` again and the
present one `active`.

**F-CC-03. `correct` superseded another author's record without `curate`.** Such an attempt is now recorded as
`coordination_action` with `applied = false`, and the answer is `status: conflict`, as for a closing. The record stays
open and its line names the conflict. The attempt carries the tags of the record. It adds no text and no correction, so it is
committed without a log entry (`logged.Unlogged`), and a repeat gets the stored answer. If the right ends between the
log and the commit, the answer is `forbidden`. A caller without the right is not told that the record is closed.
A retraction by such a caller is recorded the same way, as `withdrawn`.

**F-CC-04. Restore could not search a folder.** `upms restore --archive` now also takes a local folder or
`remote:folder`. It validates every archive there with `backup.discover`, prints the archive found and the rejected
names, and goes on as if the owner had named that archive: validated again alone, shown with cut and creation time,
warned about and confirmed once. Without a valid archive it prints `{"archive": null, "rejected": {...}, "state":
"no_valid_archive"}` and ends with exit code 1. No option was added. `discover` now removes the opened files of every archive that it does not
offer. Before, a folder with many archives needed the room of all of them at once.

`restore test` and `repair-payloads` still need the name of an archive. They ask for no confirmation, which §14.5
requires for an offer. A remote folder that does not exist reads as an empty one, because rclone's listing does not
tell them apart here.

**F-CC-05. The entry for a provider-held copy did not say so.** `deletion_status` now has a `notice` in that entry,
with the sentence of §14.5. It is absent when the entry has expired, and for a file that the listing shows.

## Texts that need the owner of D4

- **T-1, possible SERIOUS CHALLENGE, not worked around.** §14.4 step 1: "Preparing this confirmation consults no other
  archive", and the fixed warning says that no other backup was checked. §14.5 has discovery validate every candidate and show the offer
  "before confirmation". I read discovery as the choice of the archive, before the preparation begins. The warning is
  unchanged, so an owner who used a folder reads that no other backup was checked although others were validated.
  Nobody looked in them for removed notes, which is what the warning is about. One sentence in §14.4 would settle it.
- **T-2.** §12.4 speaks of "suppressed items" but the operation takes a `target_revision`. I followed the brief and core
  §6.6. One sentence, "a suppression holds for the item through later revisions until it is lifted", would settle it.
- **T-3.** §12.1 item 4 speaks of superseding and closing, not of a retraction. My two readings on retractions are above.
- **§§19 and 20.** No sentence there stands against F-CC-04. §14.4 writes `--archive <path | remote:path>`.

## Cost on the search path

20,000 items, every tenth with two revisions, every hundredth put away. Old and new query in turn on one connection,
load average 16 to 18. Median wall time, and processor time of the database per call:

| Records asked at once | Old | New |
|---|---|---|
| 50 | 2.77 ms / 1.8 ms | 2.85 ms / 2.3 ms |
| 1,000 | 46.7 ms / 40.7 ms | 47.7 ms / 42.7 ms |
| 20,000 | 1,070 ms / 950 ms | 1,061 ms / 936 ms |
| One record, `lifecycle.suppressed` | 0.146 to 0.152 ms | 0.121 to 0.122 ms |

Processor time is read in steps of 10 ms, so its values for 50 records are rough. The other population, without
replaced records, showed no difference above 3 %. **My first form of the query was wrong here:** with 20,000 records it took
1,926 ms, because the database paired every suppression with every record. The measurement showed it, the join is
now ordered, and a test counts the rows of the plan, so it does not depend on load.

## Tests and planted faults

Eleven new tests, all with `p81` in the name. Nine of them were run on a copy with the old source, and all nine failed there. The
plan test (`test_lookup_plans_db`) was checked with its planted fault instead. The eleventh needs Unix sockets and **has never run**:
`tests.test_restore_assembly.ArchiveRestoreCommands.test_p81_a_restore_from_a_folder_goes_on_with_its_newest_archive`.

| Point | Checked |
|---|---|
| F-CC-01 | four closed states, by a session and by the owner; nothing in the log; a retraction still works; a closing between log and commit |
| F-CC-02 | note, checkpoint and coordination record, through one and two changes: list and single check, overview, context, `expand`, history, search in three intents; lift; a later suppression; completion from the log after a crash; restore of a change before and after the cut |
| F-CC-03 | new text and retraction, open and closed record, tags, repeat, the line's conflict; with `curate`; `curate` lost before the commit |
| F-CC-04 | local folder and remote folder (rclone's local backend): two bad and three good archives, one question, a named archive stays the one offered, no valid archive |
| F-CC-05 | the exact sentence, not on a listed file, gone after expiry |

`tests/reference_overview.py`, the independent model of the overview, had the same error as the program. It now follows core §6.6.

**Planted faults.** 19 with the prefix `p81_`; each failed at an intended assertion. The first run had one survivor (the opened files of a beaten
archive) and three that failed with a `KeyError`; the tests or the fault were sharpened and run again. Four older faults whose place
in the code moved were run again and are still caught, and `p68r_checks_read_every_suppression` too. All 4,500 anchors are valid.

**Regression**, whole modules, on the final source. Passed: `test_lifecycle` (35, 2 skipped), `test_coordination` (24), `test_overview` (99),
`test_overview_replay_db` (2), `test_hidden_changes` (55), `test_lookup_plans_db` (18), `test_increment11a_db` (91), `test_increment11c_db` (42),
`test_recovery_log` (36), `test_logged` (41), `test_backup` (148), `test_backup_p51` (32), `test_backup_work` (72, 1 skipped), `test_archive_custody` (15),
`test_archive_ops` (43), `test_restore` (63), `test_restore_assembly` (72, 34 skipped), `test_gateb_routing` (71), `test_increment16c8b_db` (93, 16 skipped),
`test_increment16c5_db` (23, 4 skipped), `test_increment16c6b_db` (22).

Not clean:
- **`test_deletion`: 99 run, 1 failure and 3 errors.** `ReplayDeletion.test_W66_archive_cut_restores_later_barrier_and_holds_earlier_cancellation`
  fails with `barrier_deadline_failed` in `release._wait_for_predecessor`. It fails in the same way with the old source, so it is not from this change. By
  reading, its child process takes the lease over while the parent still lives, and the program waits for the parent to end. I left it failing and did not
  touch that code. The 3 errors follow from it in the same class: alone, those tests pass.
- **`test_gateb_b3_glue`: 145 run, 6 errors.** All six are "Operation not permitted" when a Unix socket is made.

**To run outside the sandbox:** `test_restore_assembly` (with the new test), `test_gateb_b3_glue`, `test_increment16c8b_db`, `test_increment16c5_db`.

## Required answers

- **Material findings.** The five repairs above; T-1 to T-3; the slow first query; and that `discover` kept the opened
  files of all candidates. No tools or agents were launched that could add others.
- **Realized results, null envelope.** Local tests on throw-away PostgreSQL clusters with synthetic data, and the timing
  above. Beyond what is listed I saw one thing of note, the failing `test_W66…` test of the base. Not examined: anything over Unix sockets (daemon, `upms`
  and `upms-mcp` as processes), a real provider, real data, the full suite, the physical restore paths, and older
  planted faults other than those named.
- **Variants.** Four forms of the list query were timed: the old one, the first new one, the ordered one that is kept, and one that
  asks for the revisions of every record. Criterion: median time on the synthetic population above, one population,
  no held-out data. The last form was 2 to 5 % slower and gives the same answers. Two timing runs, both in the logs.
- **D1 and D2 authority.** No judgment here relies on it. I searched the conformity report, D4 0.86, evidence 1.90, their change
  map and core 6.34 by keyword for recorded tensions on suppression, correction and discovery, and found only those
  above. Not reached: hosted issues, private deliberations, and the piece reports outside this tree.

## Changed files

| File | Lines | SHA-256 |
|---|---|---|
| `src/upms/authz.py` | +20 / -7 | `b493c8b06d3307fc69c0cbb1e0f95535228140be27044f73ab8ed0652ca0286f` |
| `src/upms/backup.py` | +10 / -8 | `474557e20e6d8f0b232bbd248fdf1eecac7fdf4e90381333169a7cdbceaa0292` |
| `src/upms/coordination.py` | +20 / -15 | `b984395c9d0128086eb3df4af19f4eb1e3a849176a7881c8ea4046e90e61f1ab` |
| `src/upms/deletion.py` | +2 / -0 | `0be79c4944269a5e11ac03bc23f495dcd72519579a344c508564ce7ab351a642` |
| `src/upms/lifecycle.py` | +36 / -3 | `3ce5ebf66ac403aeadb9f455e272c56f3904c3bbf489d64d2bb18478e988e45b` |
| `src/upms/logged.py` | +17 / -3 | `d2be701c6799e91f2ca4fc54b23f36f5faca650639dbf82255efc7338f26a1a7` |
| `src/upms/reconcile.py` | +5 / -0 | `de12b10815ab90cef8d734f99f7e6157a4212d6bc6f62b735197ac82ad85052a` |
| `src/upms/restore_command.py` | +44 / -7 | `2a231286067191a019991918b008c5f6c59cba7d9090017eb6bca41576f9e589` |
| `src/upms/README.md` | +5 / -5 | `50c7d2472a80161c7bf052b01cf84620df8251a21db71858fc44ad93789997f8` |
| `tests/reference_overview.py` | +5 / -4 | `fb203fb7df0fa616638bd63d8bed049b303c1c77a36dde86b022bc0426caad0b` |
| `tests/review_mutants.py` | +76 / -6 | `eb1fd23362b5b050c92fef93024f56c60a64e0bfcf0e72208fa86a4d2ba9c59c` |
| `tests/test_archive_ops.py` | +44 / -1 | `678de177985a0bd1014239d7bcb146e0e92cc43e0e5a78ed2c60b516cbc36599` |
| `tests/test_backup.py` | +76 / -0 | `588245e231560f618f270f174e766f42ab8d8dacfc49132c11d5847f5e4b31e1` |
| `tests/test_increment11a_db.py` | +26 / -0 | `2de5fa27802b1ee49b044d7e696c314ec4e499c19fe4aa66ce50a560e18dcb1b` |
| `tests/test_lifecycle.py` | +153 / -1 | `d4813204aae73aad62d77dae5039908cb57f76a5339997489846cfb5561b0312` |
| `tests/test_lookup_plans_db.py` | +27 / -1 | `dd4194bbe7b066b589434f7b8f4910ae9fe7356d82845529cec044778dcd5a19` |
| `tests/test_restore.py` | +55 / -2 | `c8b66f6954f83351d297e6db0af1c6ffcb6a85d497ddecb7ba749f1804fe8b6c` |
| `tests/test_restore_assembly.py` | +17 / -0 | `fd9fd437ea3e34d9a704bd60ab5854fd563c1572262b28dc89c0a35aa81759d2` |

`scratch/` is no part of the change: `orig/` is the state before it, `time_suppression.py` the timing. The probes `test_cc_probe*.py`
assert the old behaviour, so they turn red with this change by design. I did not run them again.
