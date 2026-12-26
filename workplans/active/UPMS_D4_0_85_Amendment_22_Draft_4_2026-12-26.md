# D4 0.85 · Amendment 22, draft 4: when a deletion is finished while backups exist

26 December 2026 · Written by Claude (AI, Opus 5.6), after three reviews by Codex (Sol), mostly in the reviewer's words · **PROPOSED: not ratified.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

**One vote: when is a deletion finished, if backups were made?**

**Yes (recommended).** Once a deletion takes effect, the program stops serving the text. A backup counts once it could have copied your text, even if it never finished. Once the program has settled its own copies, it asks you to confirm that no copy made outside its backup places still exists if a backup could have copied the text or the backup records cannot rule that out. One confirmation can cover all deletions shown. A separate confirmation says that the copies at one lost place were destroyed.

**What you take on.**
- **Old folders and old text.** When this rule starts, every former work folder is unverified. Even connecting a clean old disk may leave a deletion waiting. It can end when the program proves that it has the original storage and finds the folders clear, or when you can honestly say that the copies there were destroyed. Text kept from before the start needs your confirmation if backups were set up then. Failed backups and restores add questions too.
- **Your word is not checked.** A wrong confirmation makes a deletion look finished while a copy exists. Confirming a destruction can also take that backup out of the choice for an upgrade. If the copy turns up later, the deletion may stay finished.
- **Waits without a limit.** A running job, an unknown file or a failure that cannot be recorded can hold a deletion open. If backup records are lost and a used place is gone, a wait can have no end. The status shows the cause.
- **Your hands.** The program removes only its own leftovers. Only you may remove an older installation kept after a restore; that is final.

**No or blank.** Today's rules stay. They ask about outside copies in some cases, but do not settle failed backups or leftovers in work folders. A deletion can be called finished too early.

The code must still change. Nothing has been measured.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 to 17, 19 and 20 (up to D-231). D-163 (refinement 2), the core, annex R11, T177 and BK-5 keep every word. **Scientific record: none material:** rules for backups only. Each old text stands exactly once in the named file, and no accepted amendment replaces it.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§12.6, 14.5 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | BK-2, C-12.6-27, C-14.5-8; new C-12.6-33 and W-91 |
| `UPMS_D4_0_85_Amendment_14_Draft_11_2026-12-25.md` | `2e1f2b201049fc785170f15316ccec469779ef6bafd912718d83a3fdf27c0410` | its paragraph "Archive copies" |

**The idea.** Whatever UPMS may still hold becomes a *listed copy*. The rules for listed copies then apply unchanged: `purged_live` lists them, `managed_complete` waits for their exits (core §12.7, D4 §12.6), and a key is `destroyed` only when the last one leaves (§15). The live cleanup and its 24 h do not wait for them.

## Text 1: D4 §14.5

Old:
> - **Staging.** The archive is staged inside the instance's allocation. If staging would breach the disk reserve (§16), archiving fails with `archive_failed{disk_reserve}` and no record changes.

New:
> - **Staging.** The archive is staged inside the instance's allocation. If staging would breach the disk reserve (§16), archiving fails with `archive_failed{disk_reserve}`. A refusal proved to come before the snapshot records no outcome and leaves no note.
> - **Which units a build covers.** A build covers a unit once its snapshot could have been taken, unless durable records prove it took no snapshot or could not have held the unit. Count a snapshot from the unit's creation up to, but excluding, the cut at which both its payload and its live wrapped key had left the live stores. For the outside-copy question count an archive used to restore the instance if it could hold the unit. Also count any gap in build history that could hide a covering snapshot, including a gap left by a restore. Count the gap even when no record of the build survives. A gap does not make a known later snapshot cover the unit. For deletion, "an archive was written while the content existed" (§12.6, core §12.7, T177) means that a build covers the unit or that the restore or a gap counts under this rule.
> - **Where a gap is.** Build history has a gap in three cases. After a restore: from the restored position until the instance serves again. Before this rule was in force: the whole time, except while the recorded configuration shows no archive target. At a broken record: from the last sound build record to the next, where a note, an outcome or a log entry names a build whose other records are missing or cannot be read. A gap could hide a covering snapshot of each unit that was in the live stores at any time in it.
> - **The note.** Before its snapshot can be taken, each build leaves a durable note. The note is not an outcome. It stays, and the build is a listed copy of each unit that it covers, until the outcome is durably recorded, with its cut if known, and as "cut unknown" only if the cut cannot be established, even if its files are gone. A build that failed and is proved to have written nothing to a target then leaves no copy to list, but it still covers its units.
> - **Work places.** The service builds, sends, fetches, unpacks and restores backups in work folders in and beside its data directory. Backup copies there are archives and their parts, physical backups in the making, restored instances that do not serve, an older instance kept after a restore, and an upgrade's image. All work folders of one data directory, present or former, are together one listed copy (a **work place**) of each unit, unless durable records rule out that the unit was ever held there. Live staging, readable data and unwrapped keys keep their present rules and deadlines (§§12.6, 15).
>   - **Clear.** The service records which storage holds each of these folders, and keeps that binding through moves and restores. A work place leaves by `verified_removal` only after a fresh check of every folder on its original storage finds none of these copies. The storage must stay the same, and nothing may write there, until the exit is recorded. The service removes only its own leftovers; the owner removes the rest. New work there needs a new check.
>   - **Unknown.** If one folder cannot be checked, or its storage cannot be proved to be the original, the whole place is unknown. An empty folder proves nothing, nor does a mark without an earlier binding. An unknown place leaves when it can be checked and is clear, or by `attest-copy`. Before accepting that answer, check every folder on its original storage that can still be checked. Refuse while any of them holds a possible backup copy, or while a writer could still create one at the place. Keep these checks valid through the exit record. The owner attests that the copies at the named place were destroyed.

## Text 2: D4 §12.6

| Place | Old | New |
| --- | --- | --- |
| "Surfaces" | whose cut lies after the unit's creation and before its payload and its wrapped key left the live stores (§15), with its state and how it leaves (§14.5). A later archive holds neither, so it is not a copy; | whose build covers the unit (§14.5), unless the copy is proved never to have been written, with its state and how it leaves (§14.5), and the builds without a recorded outcome and the work places that §14.5 lists; |
| "Completion", the first way | - no archive was written while the content existed; | - no archive was written while the content existed (§14.5, "Which units a build covers"); |
| "Status" | the archive copies with their states and exit bases, | the archive copies with their states and exit bases, what holds the deletion back (its path or file name only to the tenant owner by direct entry), |

Old ("Completion", the second way):
> - the tenant owner attests, with `upms deletion attest-no-outside-copies ⟨deletion_id⟩`, that no copy made outside UPMS's targets remains.

New:
> - the tenant owner attests, with `upms deletion attest-no-outside-copies ⟨deletion_id⟩`, that no copy made outside UPMS's targets remains. This is accepted only while the deletion is `managed_complete` and still needs the answer. For a deletion still waiting, an earlier answer counts only if its record proves the required state and covers the same claim. `--waiting` asks for all deletions that need it.

Old ("Completion", its end):
> Each attestation is an `attestation` log entry naming the deletion and the copy, with no payload.

New:
> Each attestation is an `attestation` log entry naming the deletion and the copy, with no payload. Show what a yes states, every deletion it affects and, for a copy, its identity and bound place. Bind the question to the custody it covers. Recheck that custody, its eligibility and the affected deletions through the commit that records the answer. If any has changed, record nothing and show the question again. If they still match, record one entry per confirmed deletion or copy.
>
> **Lost targets.** Removing a target from the configuration changes no copy's custody, and open unresolved-copy entries and provider-held residuals keep their rules (§14.5). A recorded copy that the service cannot find at a removed or unavailable target counts as one on a target that it can no longer reach (core §12.7). It may leave by `attest-copy` without a rescan or a change of its state first; `--target ⟨target⟩` offers all such copies there. The service first looks at the original place if it can. It refuses while it sees the file there, while a writer could still create it, or while a provider's rule still holds the copy. An attestation ends only the copy shown, for every deletion that lists it.

## Text 3: evidence, and one pointer

| Place | Old | New |
| --- | --- | --- |
| BK-2 | Fill the allocation to the disk reserve and run an archive. | Force staging admission to refuse at the reserve before a snapshot can be taken, and prove that none was taken. |
| BK-2 | At the reserve: `archive_failed{disk_reserve}`, with no record changed. | At the reserve, proved to be before the snapshot could be taken: `archive_failed{disk_reserve}`, with no recorded outcome and no note left (after the snapshot: W-91 (a)). |
| C-12.6-27 | `complete` only without any archive written while the content existed, or after `attest-no-outside-copies` \| BK-5 \| | `complete` only if §14.5 rules out a covering snapshot, including in a failed build, a restore source or a gap in history, or after `attest-no-outside-copies` at `managed_complete` \| BK-5, W-91 \| |
| C-14.5-8 | Staging beyond the disk reserve fails `archive_failed{disk_reserve}`; no record changes \| BK-2 \| | Staging beyond the disk reserve fails `archive_failed{disk_reserve}`; before the snapshot no outcome and no note; after it the recorded failure, or the note until it can be recorded \| BK-2, W-91 \| |
| Amendment 14, "Archive copies" | For a refusal at the disk reserve, §14.5 specifies no record change. | For a refusal at the disk reserve, §14.5 says what is recorded. |

After the row C-12.6-32, add:
> | C-12.6-33 | A work place leaves only when every folder is found clear on its original storage, or by the owner's attestation; a copy at a removed target can be attested without a rescan; one yes covers exactly what was shown | W-91 | covered | Amendment 22 |

In §4.10, after its last row, add:
> | W-91 | §§12.6, 14.5; C-12.6-27, -33, C-14.5-8 | A deletion while backups exist | No scheduled run; a fresh state for each branch. **(a) A build that failed.** Write X, and wait until a build has exported its snapshot with a known cut. Keep outcome recording usable and verify that the intended fault fired. Before any target write, let it fail, once for a missing payload of X and once at the disk reserve. Require the recorded failure with that cut, no listed target copy and no note. Delete X → `managed_complete`, and `complete` only after the owner's answer. Separately hold the lifecycle at `purged_live` after live cleanup, then try the otherwise valid outside-copy answer and require refusal and no attestation record. Y, written after the failure and deleted → `complete` unasked. In a separate restored-history branch with no surviving build row for a possible covering snapshot, settle the managed holds and require the outside-copy answer. *Mutant:* the failed build counts as never written. **(b) A disk that is gone.** Put one work folder on its own mount, with its binding recorded, and the data directory on another. Leave a fetched archive of X in it, and let the archive at the target leave with a verified exit. Take the mount away before the first check, so that an empty folder stands there, and delete X → `purged_live`, and the owner reads the unknown place. Keep the data-directory storage recognizable and settle every other managed hold. Require this place to be the reason X stays at `purged_live`. While the mount is missing, leave a visible copy of X in a second bound folder in a separate branch. Require refusal of a work-place attestation and no exit. In one branch return the mount and clear it → `verified_removal`; in another destroy the missing copy outside the service, clear the other folders and attest destruction → `attested`; then `managed_complete`. *Mutant:* the recognized data directory clears the whole place. **(c) A lost target.** Publish a dated copy of X at a local target, remove the target and its folder without a rescan, delete X → the `current` row holds X until its recorded `attested` exit. A removed target with no write, row, open entry or residual holds nothing. *Mutant:* a `current` row is refused. **(d) The yes.** Show two absent copies with `--target`. In one branch return one file before the yes. Require no entry, no exit for either copy, and a new question. In another keep both copies absent and independently eligible, with unchanged copy identities and bindings. Add a deletion that now lists one of those copies and confirm on the old display. Require no entry and no exit for either copy, and a fresh question naming the new deletion. Unchanged → one entry for each copy. *Mutant:* only the identities of the copies are compared |

## Who ends each wait

| Wait | Its end |
| --- | --- |
| Work place in use, or with a leftover | The job ends or the owner stops it, and a check finds the place clear |
| Unknown file, kept installation, upgrade image | The owner removes it; the next check |
| Unknown place | It is proved original and clear, or the owner attests while no folder that can be checked holds a copy. **If neither is honestly possible, the wait stays** |
| Build without a recorded outcome | The service records it when it can. **Until then the wait stays** |
| Copy at a target | Verified removal, the provider's stated time, or the owner's attestation |
| Open unresolved-copy entry | Only as §14.5 says. **If a used target is gone and the owner cannot say that none was used, there is no end today**, and this text gives none |
| The last answer | The owner |

## What the code does, and what must change

Read by search in F80 to F84, with what review 3 reports of F86; nothing was run.

- An early build failure or a recovered interruption can be recorded with cut 0, although the pin knows the cut. A build stopped at the reserve skips its record. `_archives_written` does not count failed builds or gaps. **Change** all of these. The start of this rule has to be on record.
- The note exists (`archive_staging`), and so do the check under exclusion and the hold on `managed_complete` and `destroyed` (`backup_work.custody`).
- An absent or empty former folder counts as clear. **Change:** a recorded binding for each folder's storage, the work place as a listed copy, its attestation. Folders used before have no binding and start as unknown.
- A `current` row at a removed target is refused. **Change.**
- The last answer is accepted at `purged_live`, one deletion at a time. **Change:** the later moment, `--waiting`, `--target`, the check of the custody shown.

Where the binding is kept, and whether today's records suffice for it, is for the implementation to show.

## Review 3, must by must

| Finding | Place |
| --- | --- |
| F-A22-22 (SERIOUS CHALLENGE) | Text 1, "Unknown"; W-91 (b) |
| F-A22-23 | Text 1, "Which units a build covers", "The note"; C-12.6-27; W-91 (a) |
| F-A22-24 | Text 2, the second way and the end of "Completion" |
| F-A22-25 | BK-2, both places; W-91 (a), (b), (d) |
| F-A22-26 | "For you" |
| F-A22-27 (limit) | "Who ends each wait"; Limits |

The reviewer's texts stand as given. **Added by the author:** "Where a gap is", so that two readers find the same gaps. The time before the rule counts as a gap because older code could stop a build at the reserve without a record. The core, T177 and BK-5 keep their words, as review 3 accepts (F-A22-18).

## Limits

- **A copy that returns.** Today's texts do not say what happens to an exit, a finished deletion or a destroyed key when a file is found again. This text does not say it either (F-A22-21, -27).
- **Today's rules, unchanged:** outcomes at a target after a crash and the recorded failure at shutdown (§14.5, BK-7); verification by listing; `replaced` as an exit; the exclusivity of targets (D-171); who must sign in again for an attestation.
- **Not tested by W-91:** a hold for an outcome that cannot be recorded, a copied mark, kept installations, a disabled replica's former folders, a long upload. Repeated pins stay with T168 (F-A22-12).
- No product test ran, and nothing is measured. F-B33-01, F-B29-01, F-B11-05, SC-P36R-01 and the limits of D-172 stay open.
- Draft 8 of Amendment 11 and draft 5 of Amendment 21 share no old text with this one.

## Lineage

Draft 3: `UPMS_D4_0_85_Amendment_22_Draft_3_2026-12-26.md`, SHA-256 `7dd262027f0abadb0250284ce20afc3112dee80c54074e85c6cf9f73b7b1f5f4`. Its review 3: `UPMS_D4_0_85_Amendment_22_Sol_Review_3_2026-12-26.md`, SHA-256 `25c1c14e87bdc3c19dee8f7aa1271d411176a09e1e180ae8c82dae4b00a6b98e`. The answers to reviews 1 and 2 stand in drafts 2 and 3.
