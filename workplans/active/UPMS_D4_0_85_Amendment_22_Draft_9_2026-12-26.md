# D4 0.85, evidence 1.89 and core 6.34 (§§12.4, 12.7, 15) · Amendment 22, draft 9: the last question of a deletion

26 December 2026 · Written by Claude (AI, Opus 5.6), most new rules in Codex's (Sol's) words · **PROPOSED: not ratified.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

**One vote: when is a deletion finished?** A yes also changes the main design text.

**The price: a deletion is finished only when you say so.** An answer is needed even if no backup was ever made. If you cannot confirm, leave the question unanswered. The deletion can stay on the list indefinitely. Deletions already marked finished stay finished.

**Yes (recommended).** The program stops serving the deleted text when the deletion takes effect. Once it has dealt with the backup copies it tracks, you can open the list of deletions ready for a last question. To finish one, confirm that no other backup could still hold any of the deleted text or a saved key that can unlock it. Include copies moved elsewhere and leftover files from backup, restore or upgrade work that the program does not track, even in its own folders. The question concerns backups. People can still have text they already received.

**One answer can cover several deletions.** It covers only the ones shown. The program checks each one separately before recording its answer. A change or interruption can leave some waiting. The list shows which ones still need an answer. The program relies on you about copies it does not track. A mistaken answer can make a deletion look finished while a copy remains. You may be asked again if you answered too early or the program cannot tell what your earlier answer covered.

**No or blank.** Today's rule can finish a deletion without asking if no portable backup file was written while the deleted text existed. It can miss files left by failed backup work, so a copy can remain after the program reports the deletion finished.

The code must change.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence, with core 6.34 §§12.4, 12.7, B1 and T177 (D3), on everything ratified up to D-231. D-163, annex R11 and BK-5 keep every word. **Scientific record: none material.** Each old text stands once in its file, and no accepted amendment replaces it.

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |

**The split.** Which copies count as listed does not change here; that is Amendment 24. Either text can be adopted alone or first.

**Why the core changes** (F-A22-36, -43, -49, -58 and -59, SERIOUS CHALLENGES). Its places allow an unasked end and name the gate differently. D-163, refinement 2, forbids an early end and promises no unasked one.

## Text 1: core 6.34 (D3)

| Place | Old | New |
| --- | --- | --- |
| §12.4, `purged_live` | Every live store, index, cache, hub and adapter satisfied; backups that still hold the content are listed with their rotation dates | Every live surface has met its purge requirement. Status shows the listed copies, their applicable exit bases, any known rotation dates and the open dependent unresolved-copy entries. |
| §12.4, `managed_complete` | Every copy UPMS wrote has left, and the way each left is named (§12.7); untracked copies may remain, and the status says so | Live purge is complete, every listed copy has its required exit and no dependent unresolved-copy entry is open (D4 §12.6). Status warns that outside copies may remain. |
| §12.4, `complete` | The last listed backup has rotated or been verifiably purged, and no untracked copy can hold the content (§12.7) | The deletion has reached `managed_complete` under §12.7, and the tenant owner has given the outside-copy answer required there. Apply D4 §12.6's adoption rule to deletions already complete. |
| §12.4, "Backups" | a deletion is reported honestly as `purged_live` until the backups that hold it have rotated | after live purge, a deletion remains `purged_live` while any listed copy lacks its required exit, or any dependent unresolved-copy entry stays open (§12.7) |
| §12.7, "Archives and deletion" | `purged_live` lists every copy UPMS wrote that may hold the content, with how each one leaves: | After live purge, deletion status shows the listed copies and how they leave under D4 §12.6. The archive-target exits are as follows: |
| §12.7, same | When no copy is listed, the deletion is `managed_complete`. It becomes `complete` only when no untracked copy can hold the content: either no archive was written while the content existed, or the tenant owner attests that no copy made outside UPMS's targets remains. | Apply the `managed_complete` condition of §12.4. The deletion becomes `complete` only on the tenant owner's outside-copy answer under D4 §12.6, even when no archive was written while the content existed. |
| §12.7, same | "copies of archives made outside UPMS's targets may still hold it" | "Backup material outside UPMS's accounting may still contain some or all of the deleted content or its wrapped data key." |
| §15, B1 | deletion status lists every copy UPMS wrote | deletion status lists every copy the copy-accounting rules of §12.7 require and discloses the gaps covered by the outside-copy question |
| §15.1, T177 | With nothing listed, the deletion is | When every listed copy has its required exit and no dependent unresolved-copy entry remains open, the deletion is |
| §15.1, T177 | It becomes `complete` only on the owner's attestation that no outside copy remains, or when no archive was written while the content existed. | Verify that it remains `managed_complete` until the tenant owner's outside-copy answer under D4 §12.6, even in a separate run with no archive ever written, and that it then becomes `complete`. |

## Text 2: D4 §§12.6 and 14.1

Before "**Completion**", add:
> **Copies.** For deletion, a backup copy is material kept or made for backup, recovery or upgrade that could hold memory content or its wrapped data key, whole or in part. This includes a portable archive, a physical backup, a secondary's retained standby or payload mirror, a provider-held version or residual, a non-serving restored or kept instance, an upgrade image, and any part of one. The live surfaces above keep their own rules. A listed copy is whatever the Surfaces and copy-exit rules count as a copy. An outside copy for a deletion is backup material that the copy-accounting rules do not cover for that deletion and that could hold any part of an affected unit's content or its wrapped data key. Coverage decides whether a copy is outside, even if it shares a folder with listed copies. Removing a target from configuration does not change that accounting. Provider-held copies and residuals follow their own exit rules.

| Place | Old | New |
| --- | --- | --- |
| "Completion" | when every listed backup and archive copy has an exit basis | when every listed copy has an exit basis |
| "Completion" | It becomes `complete` in one of two ways: | A deletion already recorded as `complete` when Amendment 22 takes effect retains that state on adoption and needs no new answer. The new completion conditions apply to all other deletions. Such a deletion becomes `complete` in one way only: |
| "Completion" | "copies of archives made outside UPMS's targets may still hold it" | "Backup material outside UPMS's accounting may still contain some or all of the deleted content or its wrapped data key." |
| "Status" | the archive copies with their states and exit bases, | the listed copies with their states and exit bases, |
| §14.1, `attestation` | `attest_no_outside_copies` (deletion) | `attest_no_outside_copies` (deletion as its only subject, with evidence of the bound claim and required state under §12.6) |

Old (both ways):
> - no archive was written while the content existed;
> - the tenant owner attests, with `upms deletion attest-no-outside-copies ⟨deletion_id⟩`, that no copy made outside UPMS's targets remains.

New:
> - the tenant owner attests, with `upms deletion attest-no-outside-copies ⟨deletion_id⟩`, that no outside copy for this deletion remains, including any moved or copied out of UPMS's custody. The question expressly includes unaccounted backup material left by the service's backup, restore or upgrade work. It names known work folders that may hold such material and says that other work folders may be unknown. For either form of the command, show the claim and its coverage for each deletion before asking the tenant owner to confirm. `--waiting` offers every deletion ready for the answer. Bind a yes only to the shown deletions and their shown claims. For each deletion use one content-free `attest_no_outside_copies` operation under §§14.1–14.2. The entry names the deletion and records evidence of the bound claim and the required state. Recheck at that deletion's canonical commit that it still needs the answer, meets the managed completion conditions and the claim is unchanged. Skip an item that fails before append. If a recheck fails after append, decide that item `void` and apply no attestation. A retry or restart follows §14.2 for each entry. Report each item's outcome or that it is still pending. Count an earlier answer only if its durable record proves that the owner gave it at `managed_complete` and that it covers the same claim.

## Text 3: evidence

| Place | Old | New |
| --- | --- | --- |
| T84 | so `complete` follows rotation (archive copies are BK-5's) | so `managed_complete` follows rotation (archive copies are BK-5's) |
| T84 | then confirm; run to completion; rotate backups with the clock | then confirm, let live purge finish, and rotate backups with the clock. Observe `managed_complete` before sending the owner's `attest-no-outside-copies` answer. Then send that answer and observe `complete`. |
| T84 | then `complete` after rotation | then `managed_complete` after rotation, and `complete` only after `attest-no-outside-copies` |
| V-58 | → `requested, serving_blocked, purging, purged_live, complete` | → `requested, serving_blocked, purging, purged_live, managed_complete`, and `complete` after the owner's answer |
| C-12.6-27 | `complete` only without any archive written while the content existed, or after `attest-no-outside-copies` \| BK-5 \| | `complete` only after `attest-no-outside-copies` at `managed_complete`, also if no archive was ever written; a deletion `complete` before Amendment 22 stays so. Bind each shown claim and recheck eligibility at its own commit. Reuse only a proved earlier answer to the same claim \| BK-5, T84, W-91 \| |

In §4.10, after its last row, add:
> | W-91 | D4 §12.6; core §12.4, T177; C-12.6-27, -28 | The last question of a deletion | **(a) No backup.** Create a new installation with no prior restore or upgrade, no target and no backup ever made. Delete X. Require `managed_complete` with the standing line, then `complete` only after the owner's answer. **(b) Too early.** After live purge, keep one otherwise eligible managed copy open. Send the same outside-copy answer and require refusal and no applied attestation. Clear that copy, observe `managed_complete`, and require the fresh answer to succeed. **(c) Adoption.** Adopt the rule over a deletion that validly reached `complete` without an outside-copy answer under the old rule. Require it to remain `complete` without another question. **(d) Several.** Show two deletions with `--waiting`; let a third reach `managed_complete` before the yes. Require `complete` for the two only. **(e) Changed item.** Show two ready deletions and confirm. With both still eligible, require two distinct committed operations, one for each deletion. In a separate run for each cut, interrupt one item after its operation append and before its canonical commit, or after that commit and before its decision. Check the item's operation and applied answer through restart and retry. In the first run, introduce a managed hold for that item before commit. Require a void and no applied answer for the held item. In the second, require exactly one committed answer for the item. In an uninterrupted run with one displayed item disqualified and one still eligible, require the eligible one alone to finish and report the other as skipped. **(f) Earlier answer and coverage.** Adopt over a still-waiting deletion with an early answer in its old record. Clear all managed holds and require a fresh question. In a setup without Amendment 24 that leaves possible backup material in a known work folder, require the question to name that folder, cover unknown folders and include material holding only the wrapped key. *Mutants:* no archive on record ends the deletion unasked; the answer is accepted at `purged_live`; adoption asks again; the yes covers whatever waits; one operation per yes, use eligibility from display, count every earlier answer, leave work folders or key-only material out of the question |

## The code

Read by search. `_archives_written` ends a deletion unasked, and the answer is accepted from `purged_live` on. **Change:** always ask, at `managed_complete`; the standing line; `--waiting`; the claim in the entry and its recheck at the commit. A recorded `complete` already stays.

## Beside Amendment 24

Once it is in force, one phrase reads differently, rightly in both states. "Every listed copy" and "the listed copies" (core §§12.4, 12.7, T177; D4 §12.6) then also cover work places. The outside-copy question continues to cover backup material that Amendment 24 does not count.

## Review 8, finding by finding

All texts are taken as given. On the page, four sentences of -61 stand first, because the owner reads the price first; the heading is mine.

| Finding | Place |
| --- | --- |
| F-A22-58 (SERIOUS CHALLENGE) | Text 2, "Copies" and the claim; both standing lines |
| F-A22-59 (SERIOUS CHALLENGE) | Text 1, B1 |
| F-A22-60 | Text 2, the claim and §14.1 |
| F-A22-61 | Text 2, the claim; "Beside Amendment 24"; page |
| F-A22-62 | W-91 (e), (f); C-12.6-27 |
| F-A22-63, -64 | Limits |

## Limits

- No text says what happens if a copy returns after a valid exit or a finished deletion, or ends the wait for a lost used target (F-A22-63).
- The archive pin can still delay live purge (F-A22-64; T168, D-217).
- F-B33-01, F-B11-05 and D-172's limits remain outside this vote. Nothing is measured.

## Lineage

Draft 8: `UPMS_D4_0_85_Amendment_22_Draft_8_2026-12-26.md`, SHA-256 `53a5370b804891f689c1254523ed7c648e99c294006a86a6f6fed255ef090464`. Its review 8: `UPMS_D4_0_85_Amendment_22_Sol_Review_8_2026-12-26.md`, SHA-256 `7328fefebd3d9e1a29130f451c3e5dd36596987d2dedcd76138921712072f387`.
