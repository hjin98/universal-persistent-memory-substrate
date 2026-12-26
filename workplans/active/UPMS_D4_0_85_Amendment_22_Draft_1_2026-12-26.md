# D4 0.85 · Amendment 22, draft 1: when a deletion is finished while backups exist

26 December 2026 · Written by Claude (AI, Opus 5.6) · **PROPOSED: not ratified.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

**One vote: when the program may call a deletion finished, if backups were made.** Deleted text is blocked at once with either answer. This is about the copies that backups leave behind.

**Yes (recommended).** The program looks into its own work folders and clears what backups and restores left there. Until they are clear, it does not say that its copies have gone. Every backup that had begun to copy your data counts, even if it failed, because a file could have been taken from it. After such a backup, or after a restore, the last step is yours: you confirm that no copy is left elsewhere. One yes can cover all the deletions shown to you. If a backup disk is lost for good, one yes can cover all backups on it. While a deletion waits, you can read what it waits for, where, and what ends the wait.

**What it costs.**
- **Questions.** With daily backups, nearly every deletion will ask you. Without your answer it is never called finished.
- **Trust in your word.** Nobody checks it. If you are wrong, a deletion is called finished while a copy exists.
- **Time.** Clearing the work folders has no 24-hour limit. A long upload, a restore question left open or an unknown file can hold a deletion until it ends or you act.
- **Your hands.** Some leftovers only you may remove. If that is an older installation kept after a restore, removing it is final.
- **Vanished folders.** If an old work folder is gone, for example with an unplugged disk, the program cannot look there. It tells you and relies on your word.
- **No early answer.** You can confirm only when the program's own copies have gone.

The code needs changes. Nothing has been measured.

**No or blank.** Today's rules stay. They do not say whether a failed backup counts, they do not name the work folders, and they give no end for some waits. A deletion can then be called finished too early, or wait for ever.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 to 17, 19 and 20 (up to D-231). D-163 (refinement 2), core §§12.4 and 12.7, T177 and annex R11 keep every word. **Scientific record: none material:** rules for backups only. Each old text stands exactly once in the named file, and no accepted amendment replaces it.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§12.6, 14.5 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | C-12.6-26, -27, C-14.5-8, -16; new C-12.6-33 and W-91 |

**The design.** This is design A of the design note, with one difference. The work area is cleared by looking, without a history of files, as design A says. But it holds back `managed_complete`, not `purged_live`. Core §12.7 lists copies that UPMS wrote at `purged_live` and lets them leave later. A long upload therefore takes nothing from the 24 h for the live stores, and no upload has to be stopped for them.

## Text 1: work areas, and what counts as written

Old (D4 §14.5, step 5's list):
> - **Staging.** The archive is staged inside the instance's allocation. If staging would breach the disk reserve (§16), archiving fails with `archive_failed{disk_reserve}` and no record changes.

New:
> - **Staging.** The archive is staged inside the instance's allocation. If the disk reserve (§16) refuses the build before its snapshot, archiving fails with `archive_failed{disk_reserve}` and no record changes. If the reserve stops a build after its snapshot, the failure is recorded like any other.
> - **Work areas.** A work area is a place of this installation, outside every target, that holds temporary backup or restore material: archive builds, downloads and extracted parts, physical backups in the making (also those of a replica since disabled), restore stages, test restores, an older instance kept by a restore, and the images of an upgrade. The same places at a former data directory count too.
>   - No history of their files is kept. The service looks into each area, removes what it can prove to be its own leftover, and makes the removal durable. It looks after a job ends, at start, and at least hourly while a deletion waits (initial default).
>   - An area is **clear** only by a look that found no such material while no job could write there. The commit that relies on the look is made under the same exclusion. Later work in the area, a restart or a restore needs a new look.
>   - Until every area is clear, `managed_complete` is withheld and no data key is recorded `destroyed` (§15). `purged_live` does not wait for them. A running upload delays no live cleanup; only the archive pin does (step 2).
> - **What counts as written.** For §12.6 an archive is written once its build has taken its snapshot, whatever became of it.
>   - **Could hold.** It could hold a unit if its cut lies at or after the unit's creation and before the unit's payload and wrapped key left the live stores. If the cut is not on record, it could hold every unit that was in the live stores at any time from the start of the build until its end was recorded.
>   - **Also.** A restore of the live instance counts like such an archive for every unit created before it. A former data directory that is absent counts like one for every unit created while it was in use.
>   - **Record.** Before its snapshot the build is durably on record as begun, and with its cut before anything can leave the work area. The entry stays until the outcome for each target is recorded. If the failure or interruption cannot be recorded, because its result cannot be sealed (§14.2) or space is short, the entry stays, is shown as "interrupted, not yet recorded", and withholds `managed_complete`. The service records the outcome as soon as it can. Clearing the area does not remove the entry.
>   - **At a target.** Each name is on record before its first byte is sent. A target, configured or not, holds a deletion back only through these records. A row for which nothing was sent names no copy, but its build still counts as written.

## Text 2: the deletion

| Place | Old | New |
| --- | --- | --- |
| D4 §12.6, "Surfaces" | whose cut lies after the unit's creation and before its payload and its wrapped key left the live stores (§15), with its state and how it leaves (§14.5). | that could hold the unit (§14.5, "What counts as written"), with its state and how it leaves (§14.5), and the **work areas** (§14.5) as one more listed copy. |
| D4 §12.6, "Completion" | (`replaced` or `verified_removal`; | (`replaced`, only with the verified removal of the old file, or `verified_removal`; |
| D4 §12.6, "Completion" | and no unresolved-copy entry it depends on is open. | and every work area is clear (§14.5), and no begun build that could hold the content still lacks its recorded outcome, and no unresolved-copy entry it depends on is open. |
| D4 §12.6, the first way | - no archive was written while the content existed; | - no archive that could hold the content was written (§14.5, "What counts as written"); |
| D4 §12.6, "Status" | the archive copies with their states and exit bases, | the archive copies with their states and exit bases, each thing that holds the deletion back, with what ends it (the table above) and the time of the last look, |
| D4 §14.5, "Shutdown" | After that, shutdown continues and the attempt is recorded as failed. | After that, shutdown continues and the attempt is recorded as failed, at the next start if it cannot be recorded before. |

Old (D4 §12.6, the second way):
> - the tenant owner attests, with `upms deletion attest-no-outside-copies ⟨deletion_id⟩`, that no copy made outside UPMS's targets remains.

New:
> - the tenant owner attests, with `upms deletion attest-no-outside-copies ⟨deletion_id⟩`, that no copy made outside UPMS's targets remains. This is accepted only at `managed_complete`, since a copy can still be taken from what is listed. The question names every absent former data directory that counts for the deletion. With `--waiting` instead of an identity, the command shows every deletion that waits only for this answer, and one yes covers exactly those shown.

Old (D4 §12.6, the end of "Completion"):
> Each attestation is an `attestation` log entry naming the deletion and the copy, with no payload.

New:
> Each attestation is an `attestation` log entry naming the deletion and the copy, with no payload. One yes that covers several deletions or copies writes one entry for each. If the list has changed since it was shown, nothing is written and it is shown again.
>
> **What holds a deletion back, and what ends it.** After `purged_live`, nothing else does.
>
> | What waits | What ends it |
> | --- | --- |
> | A backup, upload or restore is working in a work area, or asks the owner something | It ends, or the owner answers or stops it |
> | A work area holds a leftover of the service | The service removes it, and tries again at every look |
> | A work area cannot be read, or holds something the service may not remove: a file it cannot prove to be its own, an older instance kept by a restore, an upgrade image | The owner makes it readable or removes the item; the next look confirms it. The status says what the item is before the owner removes it |
> | A begun build has no recorded outcome | The service records it once the key store and the disk allow |
> | A copy at a target that is configured and reachable | Its verified removal (§14.5) |
> | A copy held by the provider | The provider's stated time passes; with `unknown`, `attest-copy` |
> | A copy at a target that is unreachable or no longer configured | Its verified removal if the target is back, or `attest-copy` |
> | An open unresolved-copy entry | `upms backup reconcile` (§14.5) |
> | A physical backup, or a disabled secondary | Its rotation (§14.3), or as stated under "Surfaces" |
> | Only the owner's last answer is missing | `attest-no-outside-copies` |
>
> An absent former data directory is no hold of its own: nothing there can be looked at. It counts as written, so the last answer is needed. Absent means that its parent can be read and does not contain it, nor any work of this installation beside it, or that the parent is absent too. Every other failure to look is "cannot be read".
>
> **One yes for a lost target.** `upms deletion attest-copy --target ⟨target⟩` shows every archive copy at that target that a deletion lists and that may leave by attestation, with its name and time and the number of deletions it holds back. One yes attests that each is destroyed. It takes in no copy whose provider states a time. The service looks first where it can, and refuses for a file that it sees there. The exit of an archive copy counts for every deletion that lists it.
>
> **An exit ends one name at one place.** A new file, a look at another place or a changed path ends nothing for the old one. If a later look finds the file there again, it is listed again, whatever its exit was.
>
> Agents read that a backup work area or copy holds the deletion back. Places and file names go only to the tenant owner by direct entry, and never into a log.

## Text 3: evidence

| Place | Old | New |
| --- | --- | --- |
| C-12.6-26 | `managed_complete` only when every listed copy has an exit basis and no dependent unresolved-copy entry is open \| BK-5 \| | `managed_complete` only when every listed copy has an exit basis, every work area is clear, no begun build that could hold the content lacks its outcome, and no dependent unresolved-copy entry is open \| BK-5, W-91 \| |
| C-12.6-27 | `complete` only without any archive written while the content existed, or after `attest-no-outside-copies` \| BK-5 \| | `complete` only if no archive that could hold the content was written, failed builds and restores included, or after `attest-no-outside-copies` at `managed_complete` \| BK-5, W-91 \| |
| C-14.5-8 | Staging beyond the disk reserve fails `archive_failed{disk_reserve}`; no record changes \| BK-2 \| | Staging beyond the disk reserve fails `archive_failed{disk_reserve}`; no record changes before the snapshot, a recorded failure after it \| BK-2, W-91 \| |
| C-14.5-16 | Triggers: schedule, missed run at start, shutdown bound, deletion trigger, manual run \| BK-7, BK-5 \| | Triggers: schedule, missed run at start, shutdown bound with its failure recorded then or at the next start, deletion trigger, manual run \| BK-7, BK-5, W-91 \| |

After the row C-12.6-32, add:
> | C-12.6-33 | Each hold of §12.6's table is shown with its end and ends by it; one yes covers exactly what was shown; places go to the owner only | W-91 | covered | Amendment 22 |

In §4.10, after its last row, add:
> | W-91 | §§12.6, 14.5, 15; BK-2, BK-5, BK-7; C-12.6-26, -27, -33, C-14.5-8, -16 | A deletion while backups exist | X is captured first; unless a case says otherwise, one local `dated` target, no scheduled run, and no other build that could hold X. **(a) Failed build.** Fail a build after its snapshot and before any target write, then delete X → `managed_complete` with the standing line, `complete` only after the owner's answer. Y, captured after that failure was recorded, and deleted → `complete` without a question. Refuse a build at the reserve before its snapshot → it counts for nothing; stop one there after its snapshot → recorded, and it counts. **(b) Edge.** Take a cut exactly at X's creation → listed. **(c) No record possible.** Take the key store out after a build's snapshot and let the build fail. Separately kill the service after the snapshot, and separately pass the 120 s of a shutdown with the key store out; start again and hold the recording back. Let the area be cleared → the build is still shown as not yet recorded and `managed_complete` is withheld. Return the key store, or release the recording → the failure is recorded, `managed_complete` follows, and the question comes. **(d) New look.** After a clear look, fetch a listed archive of X for a test restore, kill the reader, and remove the archive at its target → no `managed_complete` while the fetched copy is there, and none while a live reader holds the area; it follows after the next look. **(e) Long upload.** On a remote target, stall the upload of an archive that holds X. Delete X and a note Z written after its cut → both reach `purged_live` within the live target while the upload stands; the status names the running job. Once it ends, Z becomes `complete`, and X waits for that archive only. **(f) Former folder.** Let the recorded configuration name a former data directory in use when X was written. Absent with a readable parent → X reaches `managed_complete`, and the question names the folder; a note written after the change becomes `complete` unasked. Present but unreadable → both wait and the owner sees the place; readable and empty → both go on. **(g) Lost target.** Remove a target that never got a byte, once a directory and once an rclone remote of type `local`, and take its folder away → nothing waits. Lose one with two archives that two deletions list, beside a second target with one archive and a third whose provider states a time → one yes for the lost target ends its two copies for both deletions and nothing else. Bring one file back and look → it is listed again. Ask while the file can be seen → refused. **(h) One yes for many.** Ask before `managed_complete` → refused. Show two waiting deletions and let a third arrive before the yes → nothing is written and three are shown; then one yes writes three entries. **(i) Foreign file.** Put an unmarked file into a work area → it stays; the owner reads its place, an agent and the logs do not; remove it → the wait ends at the next look. **Mutants:** only published archives count; an unknown cut recorded as 0; `>` in place of "at or after"; the entry of a begun build dropped with its folder; an earlier clear look reused; the work area counted among the live surfaces; an absent folder that needs no answer; a removed target held without a record; one yes that takes in what was not shown; a returned file ignored |

## What the code does, and what must change

Read by search in the merged tree F80 and in the unfinished repair P45R2; nothing was run.

| Subject | Today | Change |
| --- | --- | --- |
| Work areas | `backup_work.custody` looks under exclusion, clears, and withholds `managed_complete` and `destroyed`, not `purged_live`. P45R2 skips an absent former folder and lets a removed target hold only through its rows | None in the rule; the former folder must reach `_archives_written` |
| What counts | `_archives_written` counts copies that were published or may exist, and archive restores. A failed build whose area was cleared counts for nothing | Count every row that could hold the unit, and every restore |
| The cut | The staging entry gets its cut only after the build. A build that fails or is cut off is recorded with cut 0, so no deletion sees it | Write the cut at the snapshot; use it for the failure; treat a missing one as Text 1 says |
| Reserve | Any stop at the reserve leaves no record | Record one that comes after the snapshot |
| No sealing | `_failed_attempt` must succeed before the staging entry goes | None; check that clearing the area keeps the entry |
| Owner's answers | One deletion or copy at a time; the last answer is taken from `purged_live` on; a `current` copy at a removed target is refused | `--waiting`, `--target`, the later moment, the removed target |
| A file that returns | No way back from `attested_destroyed` or `removed` | One transition, to `unreachable` or `current` |
| Status | One reason at a time, with its place for the owner | All holds, their ends, the time of the look |

No new table, column, state or kind of log entry is needed. I estimate 150 to 250 changed lines without tests.

## Read-through

- **Amendment 14** settles question 4 of the design note in part: its deferred result belongs to the deletion barrier alone and gives archives no exception. Text 1 says only what is left: the begun build stays on record until its failure can be sealed.
- **Amendment 19** keeps its definitions. "Written" here decides only which archives a deletion must ask about, never which one protects. Its scope sentence leaves this to §12.6.
- **Core §12.7** says "no archive was written while the content existed". Text 1 gives that phrase its strictest reading. **Core §12.4** says for `managed_complete` that untracked copies may remain and the status says so; the absent former folder is such a place.
- **Annex R11, item 1:** the work areas are one named place for wrapped keys in backup material; no key is `destroyed` before they are clear.
- **BK-5, BK-7, T168 and T177** stand as they are. BK-5 already gives the last answer after nothing is listed.
- **Draft 8 of Amendment 11** (§§5.2, 14.1, 14.4) and **draft 5 of Amendment 21** (§§13.2, 15, R-45 and others) share no old text with this one. Draft 21's words on purged keys and Text 1 on `destroyed` fit together.

| Finding | Where |
| --- | --- |
| F-A19-34, -35 | Text 1, "Work areas", "Clear" |
| F-A19-36 | Falls away: no exception to D-163 is made |
| F-A19-37 | "Completion"; "Surfaces"; Text 1 on `destroyed` |
| F-A19-38 | "An exit ends one name at one place"; `replaced` |
| F-A19-41 | "Record"; "Shutdown"; "Staging" |
| F-A19-42, -43 | Fall away: they repair a claim rule of draft 4 that is not used. §14.2 and Amendment 19 govern open entries |
| F-A19-44 | The work area holds no live cleanup; W-91 (e). See Limits for the pin |
| F-A19-58, open half | All of Texts 1 and 2 |
| F-RP45R-03, -04, -07 | The table; the absent folder; targets by their records |

## Limits

- No product test ran, and nothing is measured: neither how many deletions will ask, nor how long they wait.
- The owner's answers are taken as given. A copy taken by hand from a work area or a target is covered only by that answer.
- An unplugged disk can look like an absent folder, or like an empty one if its mount point stays. An empty one is taken as clear.
- Builds that follow each other closely can each pin a payload for up to 2 h. No rule puts a waiting purge between them; T168 has to show the aggregate.
- Overlapping jobs can postpone a look for as long as they overlap. The status shows it.
- Rows that earlier code wrote with cut 0 are read as having no cut on record, so they ask more often than needed. An answer given earlier at `purged_live` stays recorded.
- The SERIOUS CHALLENGE of reviews 3 and 4 of Amendment 19 (leftovers in the work area, and the promise of a finished deletion) stays open until this or another text is accepted.
- F-B33-01, F-B29-01, F-B11-05, SC-P36R-01 and the limits of D-172 stay open.

## Lineage

First draft. Sources: `DESIGN_NOTE_DELETION_AND_BACKUPS.md` (25 December 2026), SHA-256 `b585c1f7cf65010c0b060348917e9867377385af438ee83d31ee192f7588a76e`; reviews 4 and 5 of Amendment 19; the reports and Claude reviews of P45 and P45R.
