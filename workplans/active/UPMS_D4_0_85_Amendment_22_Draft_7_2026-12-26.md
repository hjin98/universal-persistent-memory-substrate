# D4 0.85, evidence 1.89 and core 6.34 (§§12.4, 12.7, T177) · Amendment 22, draft 7: when a deletion is finished while backups exist

26 December 2026 · Written by Claude (AI, Opus 5.6), most new rules in Codex's (Sol's) words · **PROPOSED: not ratified.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

**One vote: when is a deletion finished?** A yes also changes the main design text.

**The price: every deletion that takes effect needs one last answer from you to finish, even if no backup was ever made.** One yes can answer all deletions shown. Finished deletions stay so.

**Yes (recommended).** Deleted text is no longer served. When the program has settled the copies it tracks, it asks whether a backup that could contain the deleted text is kept anywhere outside those places, including one someone moved or copied there. Only your confirmation that none remains finishes the deletion. If it cannot check a place, it may ask separately whether the copies there were destroyed.

**What else you take on.**
- **Old folders.** Checking the folders we can find may still leave a deletion waiting. If the program cannot tell where all earlier backup work was done, only your confirmation that all copies from that work were destroyed can end this wait. Otherwise it can last for good. (This concerns installations older than this rule and restored ones with gaps in their record.)
- **Long waits.** A running job, an unknown file, a missing folder or a storage provider's copy also holds a deletion open; lost records can do so for good.
- **Asked again.** An earlier answer may not count if it came too soon or its record is unclear.
- **Your word is not checked.** A wrong one makes a deletion look finished while a copy exists. A backup confirmed as destroyed no longer serves an upgrade.
- **Backup and restore work can stop.** If the program cannot first save a record of where it will write, it stops that work. This can also stop an upgrade that needs to make a recovery copy.
- **Your hands.** Only you may remove, for good, an old installation kept after a restore.

**No or blank.** Once the program has settled its own copies, today's rule can finish a deletion without that question if it never wrote a portable backup file while the deleted text existed. Failed backups and leftovers stay unsettled, so it can finish too early.

The code must change.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence, with core 6.34 §§12.4 and 12.7 and T177 (D3). The base is everything ratified up to D-231. D-163, annex R11 and BK-5 keep every word. **Scientific record: none material.** Each old text stands exactly once, and no accepted amendment replaces it.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§12.6, 14.1, 14.5 |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` | §§12.4, 12.7, 15.1 (T177) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | T84, V-58, C-12.6-27; new C-12.6-33 and W-91 |

**The words.** A *backup* is every kind: an archive (the portable file), a physical backup, a restored or kept instance, an upgrade's image, or a part of one. A *listed copy* is a backup or work place that UPMS tracks. An *outside copy* is a backup anywhere else.

**The idea.** Whatever UPMS may still hold is a listed copy, and `managed_complete` waits for its exit. Then only the owner's outside-copy answer ends the deletion. The live cleanup and its 24 h do not wait.

**Why the core changes** (F-A22-36 and -43, SERIOUS CHALLENGES). Core §12.7 and T177 give an unasked way to `complete`; §12.4 asks that the last backup rotated or was purged, though a copy may also leave by the owner's word. D-163, refinement 2, forbids an early end and promises no unasked one.

## Text 1: core 6.34 (D3)

| Place | Old | New |
| --- | --- | --- |
| §12.4, `complete` | The last listed backup has rotated or been verifiably purged, and no untracked copy can hold the content (§12.7) | The deletion has reached `managed_complete` under §12.7, and the tenant owner has given the outside-copy answer required there. |
| §12.4, "Backups" | a deletion is reported honestly as `purged_live` until the backups that hold it have rotated | after live purge, a deletion remains `purged_live` while any listed copy lacks its required exit, or any dependent unresolved-copy entry stays open (§12.7) |
| §12.7, "Archives and deletion" | It becomes `complete` only when no untracked copy can hold the content: either no archive was written while the content existed, or the tenant owner attests that no copy made outside UPMS's targets remains. | It becomes `complete` only after `managed_complete` and the tenant owner's answer under D4 §12.6 that no backup that could hold the content remains outside the places UPMS tracks. This answer is required even when no archive was written while the content existed. |
| §12.7, same | "copies of archives made outside UPMS's targets may still hold it" | "a backup outside the places UPMS tracks may still hold the deleted content" |
| §15.1, T177 | It becomes `complete` only on the owner's attestation that no outside copy remains, or when no archive was written while the content existed. | Verify that it remains `managed_complete` until the tenant owner's outside-copy answer under D4 §12.6, even in a separate run with no archive ever written, and that it then becomes `complete`. |

Amendment 19's edits to §12.7 and T177 stay. The core's Amendment 1 edits other sentences of §12.4.

## Text 2: D4 §14.5

After "**Staging.**", add:
> - **On record first.** Before the first byte of an archive goes to a target, the copy is on record there with its cut (state `staged`), and each destination name or reserved set of temporary names is covered by that record before the service or its transfer tool can write there. Treat every possible residue of the transfer, including an unfinished helper file, as part of that target copy. Do not record an exit based on the final name alone. The copy stays listed until it has an exit or is proved never to have been written. If the record cannot be made, nothing is sent. A staging-reserve refusal changes no record and sends nothing to a target; what is on record stays. Record a target-admission reserve failure under the rule in §18.
> - **Work places.** The service builds, sends, fetches, unpacks and restores backups in work folders in and beside its data directory. Backup copies there are archives and their parts, physical backups in the making, restored instances that do not serve, an older instance kept after a restore, and an upgrade's image. All work folders of one data directory, present or former, are together one listed copy (a **work place**) of each unit, unless durable records rule out that the unit was ever held there. Live staging, readable data and unwrapped keys keep their present rules and deadlines (§§12.6, 15).
>   - **Clear.** Before writing backup material to a work folder, durably record the folder as part of its work place and bind it to the storage that will receive the bytes. If that record cannot be made, do not write there. Keep the folder list and bindings through moves and restores. An empty replacement path supplies no proof about the original storage. Record `verified_removal` only after a fresh check on the original storage finds every folder clear of these copies. Keep the storage identities and prevent changes that could invalidate the checks until the exit is recorded. The service removes only its own leftovers; the owner removes the rest. New work there needs a new check.
>   - **Unknown.** A work place is unknown unless durable evidence accounts for every folder and its original storage from the first possible backup work there, including work before this rule and any interval lost in a move or restore. If such an interval cannot be accounted for, list the whole place as unknown even when no missing folder can be named. A current listing or a mark without an earlier binding supplies no proof of that history. A data directory created under this rule starts its record before any backup work; while intact, that record is such evidence. The place is also unknown while a folder cannot be checked. The place leaves by "Clear" only after its complete list and all bindings are proved and every folder can be checked. Otherwise it can leave only by `attest-copy`. Before accepting that answer, check every folder on its original storage that can still be checked. Refuse while any checked folder holds a possible backup copy, while the service otherwise knows of a remaining managed copy at the work place, or while a writer could still create one there. Keep these checks valid through the exit record. Show any period or folder history the program cannot account for. The owner attests that all backup copies at the named place were destroyed, including any from that missing history.

## Text 3: D4 §§12.6 and 14.1

| Place | Old | New |
| --- | --- | --- |
| §12.6, "Surfaces" | whose cut lies after the unit's creation and before its payload and its wrapped key left the live stores (§15), with its state and how it leaves (§14.5). | whose cut is unknown, or lies at or after the unit's creation and before both its payload and its wrapped key had left the live stores (§15), unless the copy is proved never to have been written, with its state and how it leaves (§14.5); and the work places that §14.5 lists. |
| §12.6, "Completion" | when every listed backup and archive copy has an exit basis | when every listed backup, archive copy and work place has an exit basis |
| §12.6, same | "copies of archives made outside UPMS's targets may still hold it" | "a backup outside the places UPMS tracks may still hold the deleted content" |
| §12.6, same | It becomes `complete` in one of two ways: | It becomes `complete` in one way only, also if no archive was ever written: |
| §12.6, "Status" | the archive copies with their states and exit bases, | the archive copies and work places with their states and exit bases, what holds the deletion back (its path or file name only to the tenant owner by direct entry), |
| §14.1, `attestation` | `attest_copy` (deletion, copy); `attest_no_outside_copies` (deletion); | `attest_copy` (each confirmed copy, its bound custody, the affected deletions and any provider hold that it leaves), `attest_no_outside_copies` (each confirmed deletion and its bound claim), using only identities and content-free evidence as §12.6 requires; |

Old (§12.6, both ways):
> - no archive was written while the content existed;
> - the tenant owner attests, with `upms deletion attest-no-outside-copies ⟨deletion_id⟩`, that no copy made outside UPMS's targets remains.

New:
> - the tenant owner attests, with `upms deletion attest-no-outside-copies ⟨deletion_id⟩`, that no backup (any backup copy that §14.5 names, whole or in part) that could hold the deleted content remains outside the places UPMS tracks, including any backup moved or copied out of those places. This is accepted only while the deletion is `managed_complete` and still needs the answer. For a deletion still waiting, an earlier answer counts only if its record proves the required state and covers the same claim. `--waiting` asks for all deletions that need it.

Old (§12.6, the end of "Completion"):
> Each attestation is an `attestation` log entry naming the deletion and the copy, with no payload.

New:
> Show what a yes states, every deletion it affects and, for a copy, its identity and bound place. Bind the question to the custody it covers. Recheck the bound custody, eligibility and affected deletions through the canonical commit. Record one content-free `attestation` operation under §§14.1–14.2 for the whole answer. Record one item per confirmed deletion for an outside-copy answer, or per confirmed copy with all its affected deletions for a copy answer. Apply and replay all items together. If a fact changed, apply no attestation or exit, decide any already appended operation `void` under §14.2, and show the new question.
>
> **Lost targets.** Removing a target from the configuration changes no copy's custody. Open unresolved-copy entries, provider-held inventory copies and provider-held residuals keep their existing rules and exits under §14.5. A recorded copy that the service cannot find at a removed or unavailable target counts as one on a target that it can no longer reach (core §12.7). It may leave by `attest-copy` without a rescan or a change of its state first; `--target ⟨target⟩` offers all such copies there. The service first looks at the original place if it can. It refuses while it sees the file or a residue of it there, or while a writer could still create it. This route ends custody of the target file only. If the provider may have received bytes, keep or record its separate hold under §14.5 unless a provider exit is already established. If the time of removal is unproved, count any stated retention from the recorded target-file exit. Record a new hold in the same operation as the exit, and show it with the question. Existing provider-held copies and residuals keep their own exits. An attestation ends only the copy shown, for every deletion that it names.

## Text 4: evidence

| Place | Old | New |
| --- | --- | --- |
| T84 | so `complete` follows rotation (archive copies are BK-5's) | so `managed_complete` follows rotation (archive copies are BK-5's) |
| T84 | then confirm; run to completion; rotate backups with the clock | then confirm, let live purge finish, and rotate backups with the clock. Observe `managed_complete` before sending the owner's `attest-no-outside-copies` answer. Then send that answer and observe `complete`. |
| T84 | then `complete` after rotation | then `managed_complete` after rotation, and `complete` only after `attest-no-outside-copies` |
| V-58 | → `requested, serving_blocked, purging, purged_live, complete` | → `requested, serving_blocked, purging, purged_live, managed_complete`, and `complete` after the owner's answer |
| C-12.6-27 | `complete` only without any archive written while the content existed, or after `attest-no-outside-copies` \| BK-5 \| | `complete` only after `attest-no-outside-copies` at `managed_complete`, also if no archive was ever written \| BK-5, T84, W-91 \| |

After the row C-12.6-32, add:
> | C-12.6-33 | A work folder and a target copy, with every possible residue, are on record before their first byte; a work place leaves only when its whole history is accounted for and every folder is found clear on its original storage, or by the owner's attestation; a copy at a removed target can be attested without a rescan, and a possible provider copy keeps its own hold; one answer covers the custody shown and takes effect as a whole or not at all | W-91 | covered | Amendment 22 |

In §4.10, after its last row, add:
> | W-91 | §§12.6, 14.1, 14.5; core §12.4, T177; C-12.6-27, -28, -33 | A deletion and the copies that remain | No scheduled run; a fresh state for each branch. **(a) The last question.** On an instance that never had a target, delete X → `managed_complete`, with the standing line, and `complete` only after the owner's answer. Separately, at `purged_live` after live cleanup, try the otherwise valid answer and require refusal and no attestation record. *Mutant:* no archive on record ends the deletion unasked. **(b) The first byte.** Kill the service after the first byte of an archive of X has reached a target and before any verification; keep that target out of reach after the start, and delete X → the copy is listed and withholds `managed_complete`. Hold the transfer before its first byte and check the durable staged record for the cut and destination claim. Repeat the interruption with a helper that leaves a temporary file covered by that claim. Check that the pre-write claim covers the actual helper name. Settle all other managed holds and require this target copy alone to keep X from `managed_complete`. *Mutant:* the copy is first recorded after verification. **(c) A disk that is gone.** Put one work folder on its own mount and the data directory on another. Fetch an archive of X into it; check before the first byte that the folder and its storage are on record. Leave the archive there, and let the archive at the target leave with a verified exit. Take the mount away before the first check, leaving an empty folder, and delete X. Keep the data-directory storage recognizable and settle every other managed hold. Require this place to hold X at `purged_live`, shown to the owner. While the mount is missing, leave a visible copy of X in a second bound folder; in a separate branch let the program positively identify a managed copy in a work folder whose original storage it cannot prove. Offer the unknown-place answer in each and require refusal and no exit; keep these copies until then. Then return the mount and clear it → `verified_removal`; or destroy the missing copy, clear the other folders and attest → `attested`; then `managed_complete`. In a separate run leave a gap in the folder record and clear every known folder: the place stays listed as unknown, and the question shows the gap. *Mutants:* the recognized data directory clears the whole place; clear known folders are taken as all. **(d) A lost target.** Publish a dated copy of X at a local target, remove the target and its folder without a rescan, delete X → the `current` row holds X until its recorded `attested` exit. Separately remove the target from configuration while its original storage remains reachable. Leave only a claimed helper residue there. Try the copy answer and require refusal and no exit. Remove the residue, keep all writers stopped and require a fresh answer to work. Repeat with an interrupted remote upload whose claimed name may have received bytes, with no provider row yet and with known retention. Make the target unreachable and attest destruction of the target file. Stop after the canonical commit and before the decision append. Before restart, require both the target-file exit and the separate provider hold from that one operation. On ordinary restart and retry require both once. With the removal time unproved, check the hold just before and at the recorded exit time plus the stated retention. The hold lasts until its retention ends. *Mutants:* a `current` row is refused; the hold follows in a second operation. **(e) The answer.** Show two absent, eligible copies with `--target`. Add a deletion that now lists one and confirm on the old display. Require no exit and a fresh question naming the new deletion. Independently change the custody of an unknown work place by adding an unavailable bound folder. Keep the listed place, the affected deletions and the right to a fresh answer the same. The old answer gives no attestation or exit and shows a new question. In a two-copy branch change custody after the operation entry is durable but before the canonical commit. Require a void and no applied answer after replay. If the checks exclude the change while the process is alive, stop at that cut, change custody while stopped, and restart ordinarily. Check the same void and zero exits. On an unchanged two-copy answer, first verify that one durable operation contains both items. In separate runs stop after its append before the canonical commit and after the canonical commit before the decision append. Inspect both exits at each cut before retry or replay. Require neither before the commit and both after it. After ordinary restart and retry, require one committed operation for the answer and one exit for each copy. *Mutants:* the displayed identities are compared and custody is ignored; each copy gets its own operation |

## What the code does, and what must change

Read in F80 to F89, partly by the reviewer.

- `_archives_written` ends a deletion unasked; the answer is accepted from `purged_live` on. **Change:** always ask, later, with `--waiting`.
- An absent former folder counts as clear. **Change:** a folder list with storage bindings, recorded before use (perhaps a new field).
- One attestation names one deletion and one copy, and refuses a `current` row. **Change:** several items, bound custody, `--target`, the provider hold. A claim also covers a helper's temporary name.

## Review 6, must by must (its texts stand, except for the fits named)

| Finding | Place |
| --- | --- |
| F-A22-43 (SERIOUS CHALLENGE) | Text 1, §12.4; scope, title |
| F-A22-44 | Text 2, "Unknown" (it replaces a sentence of "Clear"); W-91 (c); page. Fits: a new directory's record; "unknown while a folder cannot be checked"; a test |
| F-A22-45 | Text 2, "On record first" |
| F-A22-46 | Texts 1 and 3; page. Fit: core §12.7 makes the same claim as D4 |
| F-A22-47 | W-91 (b), (d) |

**One reading.** I compared every place that names a backup, archive or copy. "Completion" and the status now name work places. These agree and stay: core §12.4 `managed_complete`, B1 and T13; D4 §15; BK-5, Q4-2, C-12.6-26, C-12.6-28, C-15-17.

## Limits

- **Waits with no end** (F-A22-35): an open unresolved-copy entry if a used target is gone and `--none` would be untrue; an unknown place without proof or a truthful answer.
- **A copy that returns** after an exit, a finished deletion or a destroyed key: no text says what happens.
- **Unchanged:** late builds at the reserve; BK-7; verification by listing; `replaced` as an exit; D-171.
- **Not tested by W-91:** a copied mark, kept installations, a disabled replica's former folders, a long upload, pins (T168, D-217). Nothing is measured.
- Open: F-B33-01, F-B29-01, F-B11-05, SC-P36R-01, the limits of D-172.

## Lineage

Draft 6: `UPMS_D4_0_85_Amendment_22_Draft_6_2026-12-26.md`, SHA-256 `cc998d023f45632a240cedf32efbd5de16433d25ad592a0bc6ffcafc2cd3bc2c`. Its review 6: `UPMS_D4_0_85_Amendment_22_Sol_Review_6_2026-12-26.md`, SHA-256 `328d7850abec0879bc88a88a8e219c5dcd34d365d8f2e5a3049f40993cc11199`.
