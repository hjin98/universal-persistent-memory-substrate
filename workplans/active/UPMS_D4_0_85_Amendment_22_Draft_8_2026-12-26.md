# D4 0.85, evidence 1.89 and core 6.34 (§§12.4, 12.7, T177) · Amendment 22, draft 8: the last question of a deletion

26 December 2026 · Written by Claude (AI, Opus 5.6), most new rules in Codex's (Sol's) words · **PROPOSED: not ratified.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

**One vote: when is a deletion finished?** A yes also changes the main design text.

**The price: every deletion that takes effect needs one last answer from you to finish, even if no backup was ever made.** Without it the deletion stays unfinished. One yes can answer all deletions shown. Deletions already marked finished stay finished.

**Yes (recommended).** Deleted text is no longer served. When the program has settled the backup copies it tracks, it asks whether any other backup copy that could hold the deleted text still exists, including one that someone moved elsewhere. Only your confirmation that none remains finishes the deletion.

**What else you take on.**
- **Your word counts.** The program cannot check it. A mistaken answer makes a deletion look finished while a copy remains.
- **Asked again.** An earlier answer may not count if it came too soon or its record is unclear.
- **Work folders.** The program does not yet keep full account of files that backup work left in its own folders. Your answer must cover them too; the question says so.

**No or blank.** Today's rule can finish a deletion without asking if no portable backup file was written while the deleted text existed. It can miss files left by failed backup work, so a copy can remain after the program reports the deletion finished.

The code must change.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence, with core 6.34 §§12.4, 12.7 and T177 (D3), on everything ratified up to D-231. D-163, annex R11 and BK-5 keep every word. **Scientific record: none material.** Each old text stands once in its file, and no accepted amendment replaces it.

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |

**The split.** Which copies count as listed does not change here; that is Amendment 24. Either text can be adopted alone or first.

**Why the core changes** (F-A22-36, -43 and -49, SERIOUS CHALLENGES). Its three places allow an unasked end and name the gate differently. D-163, refinement 2, forbids an early end and promises no unasked one.

## Text 1: core 6.34 (D3)

| Place | Old | New |
| --- | --- | --- |
| §12.4, `purged_live` | Every live store, index, cache, hub and adapter satisfied; backups that still hold the content are listed with their rotation dates | Every live surface has met its purge requirement. Status shows the listed copies, their applicable exit bases, any known rotation dates and the open dependent unresolved-copy entries. |
| §12.4, `managed_complete` | Every copy UPMS wrote has left, and the way each left is named (§12.7); untracked copies may remain, and the status says so | Live purge is complete, every listed copy has its required exit and no dependent unresolved-copy entry is open (D4 §12.6). Status warns that outside copies may remain. |
| §12.4, `complete` | The last listed backup has rotated or been verifiably purged, and no untracked copy can hold the content (§12.7) | The deletion has reached `managed_complete` under §12.7, and the tenant owner has given the outside-copy answer required there. Apply D4 §12.6's adoption rule to deletions already complete. |
| §12.4, "Backups" | a deletion is reported honestly as `purged_live` until the backups that hold it have rotated | after live purge, a deletion remains `purged_live` while any listed copy lacks its required exit, or any dependent unresolved-copy entry stays open (§12.7) |
| §12.7, "Archives and deletion" | `purged_live` lists every copy UPMS wrote that may hold the content, with how each one leaves: | After live purge, deletion status shows the listed copies and how they leave under D4 §12.6. The archive-target exits are as follows: |
| §12.7, same | When no copy is listed, the deletion is `managed_complete`. It becomes `complete` only when no untracked copy can hold the content: either no archive was written while the content existed, or the tenant owner attests that no copy made outside UPMS's targets remains. | Apply the `managed_complete` condition of §12.4. The deletion becomes `complete` only on the tenant owner's outside-copy answer under D4 §12.6, even when no archive was written while the content existed. |
| §12.7, same | "copies of archives made outside UPMS's targets may still hold it" | "A backup copy outside UPMS's accounting may still hold the deleted content." |
| §15.1, T177 | With nothing listed, the deletion is | When every listed copy has its required exit and no dependent unresolved-copy entry remains open, the deletion is |
| §15.1, T177 | It becomes `complete` only on the owner's attestation that no outside copy remains, or when no archive was written while the content existed. | Verify that it remains `managed_complete` until the tenant owner's outside-copy answer under D4 §12.6, even in a separate run with no archive ever written, and that it then becomes `complete`. |

## Text 2: D4 §12.6

Before "**Completion**", add:
> **Copies.** For deletion, a backup copy is material kept or made for backup, recovery or upgrade that could hold memory content or its wrapped data key, whole or in part. This includes a portable archive, a physical backup, a secondary's retained standby or payload mirror, a provider-held version or residual, a non-serving restored or kept instance, an upgrade image, and any part of one. The live surfaces above keep their own rules. A listed copy is whatever the Surfaces and copy-exit rules count as a copy. An outside copy is backup material outside that accounting, including a copy moved or made outside that accounting and one kept in a tracked folder independently of the service's custody. Removing a target from configuration does not change that accounting. Provider-held copies and residuals follow their own exit rules.

| Place | Old | New |
| --- | --- | --- |
| "Completion" | when every listed backup and archive copy has an exit basis | when every listed copy has an exit basis |
| "Completion" | It becomes `complete` in one of two ways: | A deletion already recorded as `complete` when Amendment 22 takes effect retains that state on adoption and needs no new answer. The new completion conditions apply to all other deletions. Such a deletion becomes `complete` in one way only: |
| "Completion" | "copies of archives made outside UPMS's targets may still hold it" | "A backup copy outside UPMS's accounting may still hold the deleted content." |
| "Status" | the archive copies with their states and exit bases, | the listed copies with their states and exit bases, |

Old (both ways):
> - no archive was written while the content existed;
> - the tenant owner attests, with `upms deletion attest-no-outside-copies ⟨deletion_id⟩`, that no copy made outside UPMS's targets remains.

New:
> - the tenant owner attests, with `upms deletion attest-no-outside-copies ⟨deletion_id⟩`, that no outside backup copy that could hold the deleted content remains, including any moved or copied out of UPMS's custody. The question names any backup work folders of the service that the accounting does not cover. The answer is accepted only while the deletion is `managed_complete` and still needs it. For a deletion still waiting, an earlier answer counts only if its record proves the required state and covers the same claim. `--waiting` asks for all deletions that need the answer and names each. A yes covers only the deletions shown. Each gets its own attestation entry after its own check; one that no longer qualifies gets none.

## Text 3: evidence

| Place | Old | New |
| --- | --- | --- |
| T84 | so `complete` follows rotation (archive copies are BK-5's) | so `managed_complete` follows rotation (archive copies are BK-5's) |
| T84 | then confirm; run to completion; rotate backups with the clock | then confirm, let live purge finish, and rotate backups with the clock. Observe `managed_complete` before sending the owner's `attest-no-outside-copies` answer. Then send that answer and observe `complete`. |
| T84 | then `complete` after rotation | then `managed_complete` after rotation, and `complete` only after `attest-no-outside-copies` |
| V-58 | → `requested, serving_blocked, purging, purged_live, complete` | → `requested, serving_blocked, purging, purged_live, managed_complete`, and `complete` after the owner's answer |
| C-12.6-27 | `complete` only without any archive written while the content existed, or after `attest-no-outside-copies` \| BK-5 \| | `complete` only after `attest-no-outside-copies` at `managed_complete`, also if no archive was ever written; a deletion `complete` before Amendment 22 stays so \| BK-5, T84, W-91 \| |

In §4.10, after its last row, add:
> | W-91 | D4 §12.6; core §12.4, T177; C-12.6-27, -28 | The last question of a deletion | **(a) No backup.** Create a new installation with no prior restore or upgrade, no target and no backup ever made. Delete X. Require `managed_complete` with the standing line, then `complete` only after the owner's answer. **(b) Too early.** After live purge, keep one otherwise eligible managed copy open. Send the same outside-copy answer and require refusal and no applied attestation. Clear that copy, observe `managed_complete`, and require the fresh answer to succeed. **(c) Adoption.** Adopt the rule over a deletion that validly reached `complete` without an outside-copy answer under the old rule. Require it to remain `complete` without another question. **(d) Several.** Show two deletions with `--waiting`; let a third reach `managed_complete` before the yes. Require `complete` for the two only. *Mutants:* no archive on record ends the deletion unasked; the answer is accepted at `purged_live`; adoption asks again; the yes covers whatever waits |

## The code

Read by search. `_archives_written` ends a deletion unasked, and the answer is accepted from `purged_live` on. **Change:** always ask, at `managed_complete`; the standing line; `--waiting`. A recorded `complete` already stays.

## Beside Amendment 24

Once it is in force, two places read differently, both rightly. "Every listed copy" and "the listed copies" (core §§12.4, 12.7, T177; D4 §12.6) then also cover work places. The question then names no uncovered work folder.

## Review 7, must by must

| Finding | Place |
| --- | --- |
| F-A22-49 (SERIOUS CHALLENGE) | Texts 1 and 2, without the work place in the definition and "Status" |
| F-A22-52 | Text 1, `complete`; Text 2; W-91 (c); page |
| F-A22-53, the answer | W-91 (a), (b), without "intact work-place record" |
| F-A22-54, first half | Page, shorter; "No or blank" as given |
| F-A22-50, -51, the rest of -53, -54 and -55 | Amendment 24 |

Own additions: the question names uncovered work folders; one entry per deletion, not one for the whole answer (F-A22-31), since each stands alone; W-91 (d).

## Limits

- No text says what happens if a copy returns after a finished deletion (F-A22-56).
- F-B33-01, F-B11-05 and D-172's limits remain outside this vote. Nothing is measured.

## Lineage

Draft 7: `UPMS_D4_0_85_Amendment_22_Draft_7_2026-12-26.md`, SHA-256 `6d974e61a4e878f90b9cf110a22a51823a7ecc75ad494d06d7aaea7438bb9870`. Its review 7: `UPMS_D4_0_85_Amendment_22_Sol_Review_7_2026-12-26.md`, SHA-256 `00921610776fdc33b99d1702125f113e5a7485f6beef7f8ea2a03771cb65ccb3`.
