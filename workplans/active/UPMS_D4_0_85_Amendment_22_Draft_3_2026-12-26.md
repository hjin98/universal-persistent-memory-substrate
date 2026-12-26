# D4 0.85 · Amendment 22, draft 3: when a deletion is finished while backups exist

26 December 2026 · Written by Claude (AI, Opus 5.6), after two reviews by Codex (Sol) · **PROPOSED: not ratified.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

**One vote: when may the program call a deletion finished, if backups were made?**

**Yes (recommended).** Once a deletion takes effect, the program stops serving the text, as today. A backup counts once it could have copied your text, even if it never finished. When the program has settled its own copies, it asks you to confirm that no copy made outside its backup places still exists. One confirmation can cover all the deletions shown. A separate confirmation says that the copies shown at one lost place were destroyed.

**What you take on.**
- **More questions,** after failed backups and after restores.
- **Your word is not checked.** A wrong confirmation makes a deletion look finished while a copy exists. A confirmed destruction can also take that backup out of the choice for an upgrade. If the copy turns up later, the deletion may stay marked as finished.
- **Waits without a limit.** A running job, an unknown file or a failure that cannot be recorded can hold a deletion open. So can an old work folder after a move: even a clean old disk stays unknown if the program cannot prove that it is the original. The wait then lasts until you can honestly say that the copies there were destroyed. If backup records are lost and a used place is gone, a wait can have no end. The status shows what holds each deletion.
- **Your hands.** In its work folders the program removes only its own leftovers. An older installation kept after a restore only you may remove, and that is final.

**No or blank.** Today's rules stay. They already ask about outside copies in some cases. They leave open whether a failed backup counts and say nothing about leftovers in the work folders. A deletion can then be called finished too early.

The code still has to be changed. Nothing has been measured.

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
> - **Which units a build covers.** A build covers a unit from the moment when its snapshot could have been taken, whatever became of the build, unless durable records rule out that the snapshot held the unit. A snapshot holds a unit from the unit's creation until its payload and its live wrapped key have both left the live stores. An unknown cut or a missing record rules nothing out, nor does any record for a unit older than a restore of this instance. For a deletion, "an archive was written while the content existed" (§12.6, core §12.7, T177) means that a build covers the unit.
> - **The note.** Before its snapshot can be taken, each build leaves a durable note. The note is not an outcome. It stays, and the build is a listed copy of each unit that it covers, until the outcome is durably recorded, with its cut or as "cut unknown", even if its files are gone. A build that failed and is proved to have written nothing to a target then leaves no copy to list, but it still covers its units.
> - **Work places.** The service builds, sends, fetches, unpacks and restores backups in work folders in and beside its data directory. Backup copies there are archives and their parts, physical backups in the making, restored instances that do not serve, an older instance kept after a restore, and an upgrade's image. All work folders of one data directory, present or former, are together one listed copy (a **work place**) of each unit, unless durable records rule out that the unit was ever held there. Live staging, readable data and unwrapped keys keep their present rules and deadlines (§§12.6, 15).
>   - **Clear.** The service records which storage holds each of these folders, and keeps that binding through moves and restores. A work place leaves by `verified_removal` only after a fresh check of every folder on its original storage finds none of these copies. The storage must stay the same, and nothing may write there, until the exit is recorded. The service removes only its own leftovers; the owner removes the rest. New work there needs a new check.
>   - **Unknown.** If one folder cannot be checked, or its storage cannot be proved to be the original, the whole place is unknown. An empty folder proves nothing, nor does a mark without an earlier binding. An unknown place leaves only when it can be checked and is clear, or by `attest-copy`: the owner attests that the copies at the named place were destroyed.

## Text 2: D4 §12.6

| Place | Old | New |
| --- | --- | --- |
| "Surfaces" | whose cut lies after the unit's creation and before its payload and its wrapped key left the live stores (§15), with its state and how it leaves (§14.5). A later archive holds neither, so it is not a copy; | whose build covers the unit (§14.5), unless the copy is proved never to have been written, with its state and how it leaves (§14.5), and the builds without a recorded outcome and the work places that §14.5 lists; |
| "Completion", the first way | - no archive was written while the content existed; | - no archive was written while the content existed (§14.5, "Which units a build covers"); |
| "Status" | the archive copies with their states and exit bases, | the archive copies with their states and exit bases, what holds the deletion back (its path or file name only to the tenant owner by direct entry), |

Old ("Completion", the second way):
> - the tenant owner attests, with `upms deletion attest-no-outside-copies ⟨deletion_id⟩`, that no copy made outside UPMS's targets remains.

New:
> - the tenant owner attests, with `upms deletion attest-no-outside-copies ⟨deletion_id⟩`, that no copy made outside UPMS's targets remains. This is accepted only while the deletion is `managed_complete` and still needs the answer. An earlier answer counts only if its record shows that this held. `--waiting` asks for all deletions that need it.

Old ("Completion", its end):
> Each attestation is an `attestation` log entry naming the deletion and the copy, with no payload.

New:
> Each attestation is an `attestation` log entry naming the deletion and the copy, with no payload. The question shows what a yes states, each deletion that it affects and, for a copy, its place. One yes covers exactly what was shown, with one entry for each deletion or copy. This is checked through the commit that records it: if anything shown has changed or is no longer eligible, nothing is recorded and the question is shown again.
>
> **Lost targets.** Removing a target from the configuration changes no copy's custody, and open unresolved-copy entries and provider-held residuals keep their rules (§14.5). A recorded copy that the service cannot find at a removed or unavailable target counts as one on a target that it can no longer reach (core §12.7). It may leave by `attest-copy` without a rescan or a change of its state first; `--target ⟨target⟩` offers all such copies there. The service first looks at the original place if it can. It refuses while it sees the file there, while a writer could still create it, or while a provider's rule still holds the copy. An attestation ends only the copy shown, for every deletion that lists it.

## Text 3: evidence, and one pointer

| Place | Old | New |
| --- | --- | --- |
| BK-2 | At the reserve: `archive_failed{disk_reserve}`, with no record changed. | At the reserve, refused before the snapshot is exported: `archive_failed{disk_reserve}`, with no recorded outcome and no note left (after the snapshot: W-91 (a)). |
| C-12.6-27 | `complete` only without any archive written while the content existed, or after `attest-no-outside-copies` \| BK-5 \| | `complete` only if no build covers the content, failed builds included, or after `attest-no-outside-copies` at `managed_complete` \| BK-5, W-91 \| |
| C-14.5-8 | Staging beyond the disk reserve fails `archive_failed{disk_reserve}`; no record changes \| BK-2 \| | Staging beyond the disk reserve fails `archive_failed{disk_reserve}`; before the snapshot no outcome and no note; after it the recorded failure, or the note until it can be recorded \| BK-2, W-91 \| |
| Amendment 14, "Archive copies" | For a refusal at the disk reserve, §14.5 specifies no record change. | For a refusal at the disk reserve, §14.5 says what is recorded. |

After the row C-12.6-32, add:
> | C-12.6-33 | A work place leaves only when every folder is found clear on its original storage, or by the owner's attestation; a copy at a removed target can be attested without a rescan; one yes covers exactly what was shown | W-91 | covered | Amendment 22 |

In §4.10, after its last row, add:
> | W-91 | §§12.6, 14.5; C-12.6-27, -33, C-14.5-8 | A deletion while backups exist | No scheduled run; a fresh state for each branch. **(a) A build that failed.** Write X, and wait until a build has exported its snapshot with a known cut. Before any target write, let it fail, once for a missing payload of X and once at the disk reserve. Require the recorded failure with that cut, no listed target copy and no note. Delete X → `managed_complete`, and `complete` only after the owner's answer; an answer sent at `purged_live` is refused. Y, written after the failure and deleted → `complete` unasked. *Mutant:* the failed build counts as never written. **(b) A disk that is gone.** Put one work folder on its own mount, with its binding recorded, and the data directory on another. Leave a fetched archive of X in it, and let the archive at the target leave with a verified exit. Take the mount away before the first check, so that an empty folder stands there, and delete X → `purged_live`, and the owner reads the unknown place. In one branch return the mount and clear it → `verified_removal`; in another attest its destruction → `attested`; then `managed_complete`. *Mutant:* the recognized data directory clears the whole place. **(c) A lost target.** Publish a dated copy of X at a local target, remove the target and its folder without a rescan, delete X → the `current` row holds X until its recorded `attested` exit. A removed target with no write, row, open entry or residual holds nothing. *Mutant:* a `current` row is refused. **(d) The yes.** Show two absent copies with `--target`. In one branch return one file before the yes. In another leave both files absent and add a deletion that one exit affects → each time no entry and no exit for either copy, and a new question. Unchanged → one entry for each copy. *Mutant:* only the identities of the copies are compared |

## Who ends each wait

| Wait | Its end |
| --- | --- |
| Work place in use, or with a leftover | The job ends or the owner stops it, and a check finds the place clear |
| Unknown file, kept installation, upgrade image | The owner removes it; the next check |
| Unknown place | It is proved original and clear, or the owner attests. **If neither is honestly possible, the wait stays** |
| Build without a recorded outcome | The service records it when it can. **Until then the wait stays** |
| Copy at a target | Verified removal, the provider's stated time, or the owner's attestation |
| Open unresolved-copy entry | Only as §14.5 says. **If a used target is gone and the owner cannot say that none was used, there is no end today**, and this text gives none |
| The last answer | The owner |

## What the code does, and what must change

Read by search in F80 to F84; nothing was run.

- An early build failure or a recovered interruption can be recorded with cut 0, although the pin knows the cut. A build stopped at the reserve skips its record. `_archives_written` does not count failed builds. **Change** all three.
- The note exists (`archive_staging`), and so do the check under exclusion and the hold on `managed_complete` and `destroyed` (`backup_work.custody`).
- An absent or empty former folder counts as clear. **Change:** a recorded binding for each folder's storage, the work place as a listed copy, its attestation. Folders used before have no binding and start as unknown.
- A `current` row at a removed target is refused. **Change.**
- The last answer is accepted at `purged_live`, one deletion at a time. **Change:** the later moment, `--waiting`, `--target`, the check of what was shown.

Where the binding is kept, and whether today's records suffice for it, is for the implementation to show.

## Review 2, must by must

| Finding | Place |
| --- | --- |
| F-A22-14 (SERIOUS CHALLENGE) | Text 1, "Work places", "Clear", "Unknown"; W-91 (b) |
| F-A22-15 | Text 1, "Staging", "Which units a build covers", "The note"; Text 2, "Surfaces"; Text 3, Amendment 14 |
| F-A22-16 | Text 2, the second way and the end of "Completion" |
| F-A22-17 | Text 2, "Lost targets" |
| F-A22-18 | Text 1, last sentence of "Which units a build covers"; Text 2, "Lost targets". **No edit of the core:** its governing words are "only when no untracked copy can hold the content", and the reading here only asks more often. A copy that is not found at a removed target is one that UPMS "can no longer reach", so T177 and BK-5 stand too |
| F-A22-19 | BK-2, C-14.5-8, W-91 |
| F-A22-20 | "For you" |
| F-A22-21 | "Who ends each wait"; Limits |

## Limits

- **A copy that returns.** Today's texts do not say what happens to an exit, a finished deletion or a destroyed key when a file is found again. This text does not say it either (F-A22-21).
- **Today's rules, unchanged:** outcomes at a target after a crash and the recorded failure at shutdown (§14.5, BK-7); verification by listing; `replaced` as an exit; the exclusivity of targets (D-171); who must sign in again for an attestation.
- **Not tested by W-91:** a hold for an outcome that cannot be recorded, a copied mark, kept installations, a disabled replica's former folders, a long upload. Repeated pins stay with T168 (F-A22-12).
- No product test ran, and nothing is measured. F-B33-01, F-B29-01, F-B11-05, SC-P36R-01 and the limits of D-172 stay open.
- Draft 8 of Amendment 11 and draft 5 of Amendment 21 share no old text with this one.

## Lineage

Draft 2: `UPMS_D4_0_85_Amendment_22_Draft_2_2026-12-26.md`, SHA-256 `38ff5b347c5970caa27bf924e34c1480d729b3cffb168ee824a021137d7ccc23`. Its review 2: `UPMS_D4_0_85_Amendment_22_Sol_Review_2_2026-12-26.md`, SHA-256 `316919c92b6489753fc7418954eceef279f91374fcb6586a39f68c75af1a7a8d`. The answers to review 1 stand in draft 2.
