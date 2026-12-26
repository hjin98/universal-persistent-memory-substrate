# D4 0.85 · Amendment 22, draft 5: when a deletion is finished while backups exist

26 December 2026 · Written by Claude (AI, Opus 5.6), partly in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

**One vote: when is a deletion finished?**

**Yes (recommended).** Once a deletion takes effect, the text is no longer served. The program then settles its own copies, also in the folders where it makes and restores backups. Last, it asks you to confirm that no copy made outside its backup places remains. Only that finishes the deletion. You can also confirm that copies at a lost place were destroyed.

**What you take on.**
- **Every deletion asks this last question,** even if no backup was ever made. Unanswered, it stays unfinished. One yes can answer all deletions shown.
- **Old folders.** At the start every former work folder is unverified and can keep a deletion waiting, even with a clean old disk connected. The wait ends when the program proves that the disk is the original and finds it clear, or when you can honestly say that the copies there were destroyed.
- **Asked again.** A deletion still waiting may need a fresh answer if the earlier one came too soon or its record does not show what it covered.
- **Your word is not checked.** If it is wrong, a deletion looks finished while a copy exists, perhaps even after the copy turns up. Confirming a destruction can also take that backup out of the choice for an upgrade.
- **Waits without a limit.** A running job, an unknown file or a failed record can hold a deletion open, lost backup records for good. The status shows why.
- **Your hands.** Only you may remove an older installation kept after a restore. That is final.

**No or blank.** Today's rules stay. If no backup was written, a deletion finishes unasked. Failed backups and leftovers stay unsettled; it can finish too early.

The code must change. Nothing is measured.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 to 17, 19 and 20 (up to D-231). D-163, the core, annex R11, T177 and BK-5 keep every word. **Scientific record: none material.** Each old text stands exactly once, and no accepted amendment replaces it.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§12.6, 14.1, 14.5 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | T84, V-58, C-12.6-27; new C-12.6-33 and W-91 |

**The idea.** (1) A deletion ends only with the owner's outside-copy answer, so nothing has to be proved from the history of builds. (2) Whatever UPMS may still hold is a *listed copy* under today's rules: `managed_complete` waits for its exit, and a key is `destroyed` only when the last one leaves (§15). The live cleanup and its 24 h do not wait.

**May D4 drop the unasked end?** Yes. Core §12.7 says that a deletion becomes `complete` "only when no untracked copy can hold the content", and T177 "only on" the answer "or when no archive was written". Both say what `complete` needs at least; neither says that it must come unasked. D-163, refinement 2, promises no unasked end. I found no other owner decision or core sentence that asks for one. The standing line then also shows without any archive.

## Text 1: D4 §14.5

After the item "**Staging.**", add:
> - **On record first.** Before the first byte of an archive goes to a target, the copy is on record there with its cut (state `staged`), and so is each name before the service writes it. It stays a listed copy until it has an exit or is proved never to have been written. If the record cannot be made, nothing is sent; if the outcome cannot be recorded, the copy stays listed.
> - **Work places.** The service builds, sends, fetches, unpacks and restores backups in work folders in and beside its data directory. Backup copies there are archives and their parts, physical backups in the making, restored instances that do not serve, an older instance kept after a restore, and an upgrade's image. All work folders of one data directory, present or former, are together one listed copy (a **work place**) of each unit, unless durable records rule out that the unit was ever held there. Live staging, readable data and unwrapped keys keep their present rules and deadlines (§§12.6, 15).
>   - **Clear.** The service records which storage holds each of these folders, and keeps that binding through moves and restores. A work place leaves by `verified_removal` only after a fresh check of every folder on its original storage finds none of these copies. The storage must stay the same and unwritten until the exit is recorded. The service removes only its own leftovers; the owner removes the rest. New work there needs a new check.
>   - **Unknown.** If one folder cannot be checked, or its storage cannot be proved to be the original, the whole place is unknown. An empty folder proves nothing, nor does a mark without an earlier binding. An unknown place leaves when it can be checked and is clear, or by `attest-copy`. Before accepting that answer, check every folder on its original storage that can still be checked. Refuse while any checked folder holds a possible backup copy, while the service otherwise knows of a remaining managed copy at the work place, or while a writer could still create one there. Keep these checks valid through the exit record. The owner attests that the copies at the named place were destroyed.

## Text 2: D4 §§12.6 and 14.1

| Place | Old | New |
| --- | --- | --- |
| §12.6, "Surfaces" | whose cut lies after the unit's creation and before its payload and its wrapped key left the live stores (§15), with its state and how it leaves (§14.5). | whose cut is unknown, or lies at or after the unit's creation and before both its payload and its wrapped key had left the live stores (§15), unless the copy is proved never to have been written, with its state and how it leaves (§14.5); and the work places that §14.5 lists. |
| §12.6, "Completion" | It becomes `complete` in one of two ways: | It becomes `complete` in one way only, also if no archive was ever written: |
| §12.6, "Status" | the archive copies with their states and exit bases, | the archive copies with their states and exit bases, what holds the deletion back (its path or file name only to the tenant owner by direct entry), |
| §14.1, `attestation` | `attest_copy` (deletion, copy); `attest_no_outside_copies` (deletion); | `attest_copy` (each confirmed copy, its bound custody and the affected deletions), `attest_no_outside_copies` (each confirmed deletion and its bound claim), using only identities and content-free evidence as §12.6 requires; |

Old (§12.6, both ways):
> - no archive was written while the content existed;
> - the tenant owner attests, with `upms deletion attest-no-outside-copies ⟨deletion_id⟩`, that no copy made outside UPMS's targets remains.

New:
> - the tenant owner attests, with `upms deletion attest-no-outside-copies ⟨deletion_id⟩`, that no copy made outside UPMS's targets remains. This is accepted only while the deletion is `managed_complete` and still needs the answer. For a deletion still waiting, an earlier answer counts only if its record proves the required state and covers the same claim. `--waiting` asks for all deletions that need it.

Old (§12.6, the end of "Completion"):
> Each attestation is an `attestation` log entry naming the deletion and the copy, with no payload.

New:
> Show what a yes states, every deletion it affects and, for a copy, its identity and bound place. Bind the question to the custody it covers. Recheck the bound custody, eligibility and affected deletions through the canonical commit. Record one content-free `attestation` operation under §§14.1–14.2 for the whole answer. Record one item per confirmed deletion for an outside-copy answer, or per confirmed copy with all its affected deletions for a copy answer. Apply and replay all items together. If a fact changed, apply no attestation or exit, decide any already appended operation `void` under §14.2, and show the new question.
>
> **Lost targets.** Removing a target from the configuration changes no copy's custody. Open unresolved-copy entries, provider-held inventory copies and provider-held residuals keep their existing rules and exits under §14.5. A recorded copy that the service cannot find at a removed or unavailable target counts as one on a target that it can no longer reach (core §12.7). It may leave by `attest-copy` without a rescan or a change of its state first; `--target ⟨target⟩` offers all such copies there. The service first looks at the original place if it can. It refuses while it sees the file there, or while a writer could still create it. This route ends custody of the target file only. It gives no exit to a provider-held inventory copy or a provider-held residual. An attestation ends only the copy shown, for every deletion that it names.

## Text 3: evidence

The first three ratified places below expect `complete` unasked. BK-5 already waits for the answer.

| Place | Old | New |
| --- | --- | --- |
| T84 | so `complete` follows rotation (archive copies are BK-5's) | so `managed_complete` follows rotation (archive copies are BK-5's) |
| T84 | then `complete` after rotation | then `managed_complete` after rotation, and `complete` only after `attest-no-outside-copies` |
| V-58 | → `requested, serving_blocked, purging, purged_live, complete` | → `requested, serving_blocked, purging, purged_live, managed_complete`, and `complete` after the owner's answer |
| C-12.6-27 | `complete` only without any archive written while the content existed, or after `attest-no-outside-copies` \| BK-5 \| | `complete` only after `attest-no-outside-copies` at `managed_complete`, also if no archive was ever written \| BK-5, T84, W-91 \| |

After the row C-12.6-32, add:
> | C-12.6-33 | A copy is on record before its first byte is sent; a work place leaves only when every folder is found clear on its original storage, or by the owner's attestation; a copy at a removed target can be attested without a rescan; one answer covers the custody shown and takes effect as a whole or not at all | W-91 | covered | Amendment 22 |

In §4.10, after its last row, add:
> | W-91 | §§12.6, 14.1, 14.5; C-12.6-27, -33 | A deletion and the copies that remain | No scheduled run; a fresh state for each branch. **(a) The last question.** On an instance that never had a target, delete X → `managed_complete`, and `complete` only after the owner's answer. Separately hold the lifecycle at `purged_live` after live cleanup, then try the otherwise valid answer and require refusal and no attestation record. *Mutant:* no archive on record ends the deletion unasked. **(b) The first byte.** Kill the service after the first byte of an archive of X has reached a target and before any verification; keep that target out of reach after the start, and delete X → the copy is listed and withholds `managed_complete`. *Mutant:* the copy is first recorded after verification. **(c) A disk that is gone.** Put one work folder on its own mount, with its binding recorded, and the data directory on another. Leave a fetched archive of X in it, and let the archive at the target leave with a verified exit. Take the mount away before the first check, leaving an empty folder, and delete X. Keep the data-directory storage recognizable and settle every other managed hold. Require this place to be the reason X stays at `purged_live`, shown to the owner. While the mount is missing, leave a visible copy of X in a second bound folder; in a separate branch let the program positively identify a managed copy in a work folder whose original storage it cannot prove. Offer the unknown-place answer in each and require refusal and no exit. In one branch return the mount and clear it → `verified_removal`; in another destroy the missing copy outside the service, clear the other folders and attest destruction → `attested`; then `managed_complete`. *Mutant:* the recognized data directory clears the whole place. **(d) A lost target.** Publish a dated copy of X at a local target, remove the target and its folder without a rescan, delete X → the `current` row holds X until its recorded `attested` exit. *Mutant:* a `current` row is refused. **(e) The answer.** Show two absent copies with `--target`, both eligible. Add a deletion that now lists one of them and confirm on the old display. Require no entry in force, no exit for either copy, and a fresh question naming the new deletion. Independently change the custody of an unknown work place by adding an unavailable bound folder. Keep the listed place and the affected deletions the same and an attestation still available on a fresh display. The old answer gives no attestation or exit and shows a new question. In a two-copy branch change custody after the operation entry is durable but before the canonical commit. Require a void and no applied answer after replay. On an unchanged answer interrupt recording and retry or replay. The items take effect together, once. *Mutants:* the displayed identities are compared and custody is ignored; each copy gets its own operation |

## What the code does, and what must change

Read in F80 to F87; nothing run.

- `copy_state` ends a deletion unasked if `_archives_written` finds nothing, and the answer is accepted from `purged_live` on, for one deletion. **Change:** always ask, the later moment, `--waiting`.
- An absent or empty former folder counts as clear. **Change:** a recorded binding for each folder's storage, the work place as a listed copy, its attestation. The check under exclusion and its holds exist (`backup_work.custody`).
- A `current` row at a removed target is refused. **Change,** with `--target`.
- One attestation names one deletion and one copy. **Change:** several items, the bound custody, its recheck.
- `publish` already records the copy and claims each name before it writes.

The binding may need a new field.

## Review 4, must by must

| Finding | Answer |
| --- | --- |
| F-A22-28 (SERIOUS CHALLENGE) | Gone with the shortcut |
| F-A22-29 | Repaired: Text 1, "Unknown"; W-91 (c) |
| F-A22-30 | Gone with the note. "On record first" covers a target copy without an outcome; a build stopped earlier leaves files only in a work place, so today's reserve words stay |
| F-A22-31 | Repaired: Text 2, "Completion", §14.1; W-91 (e) |
| F-A22-32 | Repaired: Text 2, "Lost targets" |
| F-A22-33 | History and reserve branches: gone. The others: W-91 (c), (e) |
| F-A22-34 | Old text: gone. Fresh answer: "For you" |
| F-A22-35 | Limits |

## Limits

- **Waits with no end** (F-A22-35): an open unresolved-copy entry if a used target is gone and `--none` would be untrue; an unknown place with neither proof nor an honest answer.
- **A copy that returns.** Neither today's texts nor this one say what happens to an exit, a finished deletion or a destroyed key.
- **Deletions already `complete`** stay so.
- **Unchanged:** the recorded failure at shutdown (BK-7); verification by listing; `replaced` as an exit; the exclusivity of targets (D-171); who must sign in again.
- **Not tested by W-91:** a copied mark, kept installations, a disabled replica's former folders, a long upload, pins (T168, D-217).
- No product test ran. F-B33-01, F-B29-01, F-B11-05, SC-P36R-01 and the limits of D-172 stay open.
- Drafts 8 of Amendment 11 and 5 of Amendment 21 share no old text with this one.

## Lineage

Draft 4: `UPMS_D4_0_85_Amendment_22_Draft_4_2026-12-26.md`, SHA-256 `7e37c6bb8bcdd4d1c05c401807463301f53f25db3584f41e1852619071402bc1`. Its review 4: `UPMS_D4_0_85_Amendment_22_Sol_Review_4_2026-12-26.md`, SHA-256 `c2ebb826a10ddec1b4bddcb9a69761048c98e9dacbca2ebf59b22665572c878c`.

Fallen away: "Which units a build covers", "Where a gap is", "The note", the edits to "Staging", BK-2, C-14.5-8 and Amendment 14.
