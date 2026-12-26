# D4 0.85, evidence 1.89 and core 6.34 (§§12.4, 12.7, 15) · Amendment 22, draft 14: the last question of a deletion

26 December 2026 · Written by Claude (AI, Opus 5.6), most new rules in Codex's (Sol's) words · **PROPOSED: not ratified.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

**One vote: when is a deletion finished?** A yes also changes the main design text.

**The price: a deletion is finished only when you say so.** An answer is needed even if no backup was ever made. If you cannot confirm, leave the question unanswered. The deletion can stay on the list indefinitely. If the program already marked a deletion finished, this change alone leaves that label in place and asks no new question.

**Yes (recommended).** The program stops serving the deleted text when the deletion takes effect. Once it has dealt with the backup copies it tracks, you can open the list of deletions ready for a last question. The status shows how each tracked copy was cleared. A backup provider's stated retention period can clear a tracked copy even if the program has not verified its removal. To finish one, confirm that no other backup could still hold any of the deleted text or any part of the key saved in the backup for that text, even a piece that cannot unlock it alone. Include copies moved elsewhere and leftovers from backup, restore or upgrade work, even in the program's own folders or in folders whose location it no longer knows. The recovery key for opening a whole backup is separate and not meant. People can still have text they already received.

**One answer can cover several deletions.** It covers only the ones shown. The program checks each deletion separately before recording its answer and reports what happened for each one. A change or interruption can leave some waiting. The list you open to give an answer shows the deletions ready for one. If the program has evidence that a copy covered by this question remains, it refuses the answer. Your answer also covers untracked copies the program has not checked, including copies it cannot reach. A mistaken answer can make a deletion look finished while a copy remains. You may be asked again if you answered too early or the program cannot tell what your earlier answer covered.

**No or blank.** Today's rule can finish a deletion without asking if no portable backup file was written while the deleted text existed. It can miss files left by failed backup work, so a copy can remain after the program reports the deletion finished.

The code must change.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence, with core 6.34 §§12.4, 12.7, B1 and T177 (D3), on everything ratified up to D-231. D-163, annex R11 and BK-5 keep every word. **Scientific record: none material.** Each old text stands once in its file, and no accepted amendment replaces it.

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |

**What is counted.** Which copies count as listed does not change here. The outside-copy question covers everything that the accounting leaves out, whatever that is on the day.

**Why the core changes** (F-A22-36, -43, -49, -58 and -59, SERIOUS CHALLENGES). Its places allow an unasked end and name the gate differently. D-163, refinement 2, forbids an early end and promises no unasked one.

## Text 1: core 6.34 (D3)

| Place | Old | New |
| --- | --- | --- |
| §12.4, `purged_live` | Every live store, index, cache, hub and adapter satisfied; backups that still hold the content are listed with their rotation dates | Every live surface has met its purge requirement. Status shows the listed copies, their applicable exit bases, any known rotation dates and the open dependent unresolved-copy entries. |
| §12.4, `managed_complete` | Every copy UPMS wrote has left, and the way each left is named (§12.7); untracked copies may remain, and the status says so | Live purge is complete, every listed copy has its required exit and no dependent unresolved-copy entry is open (D4 §12.6). Status warns that outside copies may remain. |
| §12.4, `complete` | The last listed backup has rotated or been verifiably purged, and no untracked copy can hold the content (§12.7) | The deletion has reached `managed_complete`, and the tenant owner has given the outside-copy answer that D4 §12.6 requires. Its adoption rule governs deletions already complete. |
| §12.4, "Backups" | a deletion is reported honestly as `purged_live` until the backups that hold it have rotated | after live purge, a deletion remains `purged_live` while any listed copy lacks its required exit, or any dependent unresolved-copy entry stays open (§12.7) |
| §12.7, "Archives and deletion" | `purged_live` lists every copy UPMS wrote that may hold the content, with how each one leaves: | After live purge, deletion status shows the listed copies and how they leave under D4 §12.6. The archive-target exits are as follows: |
| §12.7, same | When no copy is listed, the deletion is `managed_complete`. It becomes `complete` only when no untracked copy can hold the content: either no archive was written while the content existed, or the tenant owner attests that no copy made outside UPMS's targets remains. | Apply §12.4 and D4 §12.6 for managed completion, the owner's outside-copy answer, and retention of already recorded completion. |
| §12.7, same | "copies of archives made outside UPMS's targets may still hold it" | "Backup material outside UPMS's accounting may still contain some or all of the deleted content or its wrapped data key." |
| §15, B1 | deletion status lists every copy UPMS wrote, and `complete` is never reported while an untracked copy may hold the content | deletion status lists every copy required by §12.7 and discloses the gaps covered by the outside-copy question. Report `complete` only under D4 §12.6, including its adoption rule |
| §15.1, T177 | With nothing listed, the deletion is | When every listed copy has its required exit and no dependent unresolved-copy entry remains open, the deletion is |
| §15.1, T177 | It becomes `complete` only on the owner's attestation that no outside copy remains, or when no archive was written while the content existed. | Verify that it remains `managed_complete` until the tenant owner's outside-copy answer under D4 §12.6, even in a separate run with no archive ever written, and that it then becomes `complete`. |

## Text 2: D4 §§12.6 and 14.1

Before "**Completion**", add:
> **Copies.** For deletion, a backup copy is material kept or made for backup, recovery or upgrade that could hold memory content or its wrapped data key, whole or in part. This includes a portable archive, a physical backup, a secondary's retained standby or payload mirror, a provider-held version or residual, a non-serving restored or kept instance, an upgrade image, and any part of one. The live surfaces above keep their own rules. A listed copy is whatever the Surfaces and copy-exit rules count as a copy. An outside copy for a deletion is backup material that the copy-accounting rules do not cover for that deletion and that could hold any part of an affected unit's content or its wrapped data key. Coverage decides whether a copy is outside, even if it shares a folder with listed copies. Removing a target from configuration does not change that accounting. Provider-held copies and residuals follow their own exit rules.

| Place | Old | New |
| --- | --- | --- |
| "Completion" | when every listed backup and archive copy has an exit basis | when every listed copy has an exit basis |
| "Completion" | It becomes `complete` in one of two ways: | A deletion already recorded as `complete` when Amendment 22 takes effect needs no new answer on adoption. The new answer requirement leaves its recorded completion and existing copy holds in place. The new completion conditions apply to all other deletions. Such a deletion becomes `complete` in one way only: |
| "Completion" | "copies of archives made outside UPMS's targets may still hold it" | "Backup material outside UPMS's accounting may still contain some or all of the deleted content or its wrapped data key." |
| "Completion" | Each attestation is an `attestation` log entry naming the deletion and the copy, with no payload. | Each of these answers uses the content-free `attestation` operation of §14.1. A listed-copy answer names the deletion and the copy. An outside-copy answer names the deletion as its only subject and carries evidence of the tenant owner's direct confirmation, the claim and coverage shown, and the required state. |
| "Status" | the archive copies with their states and exit bases, | the listed copies with their states and exit bases, |
| §14.1, `attestation` | `attest_no_outside_copies` (deletion) | `attest_no_outside_copies` (deletion as its only subject, with the evidence that §12.6 names) |

Old (both ways):
> - no archive was written while the content existed;
> - the tenant owner attests, with `upms deletion attest-no-outside-copies ⟨deletion_id⟩`, that no copy made outside UPMS's targets remains.

New:
> - the tenant owner attests, with `upms deletion attest-no-outside-copies ⟨deletion_id⟩`, that no outside copy for this deletion remains, including any moved or copied out of UPMS's custody. The question expressly includes unaccounted backup material left by the service's backup, restore or upgrade work. It names known work folders that may hold such material and says that other work folders may be unknown. For either form of the command, show the claim and its coverage for each deletion before asking the tenant owner to confirm. `--waiting` offers every deletion ready for the answer. When the service receives the owner's yes, check that each shown deletion is still at `managed_complete`, meets all the conditions of that state and still needs the answer. Refuse the yes for any deletion that fails this check and append no entry for it. With `--waiting`, report that deletion as skipped and continue. For each accepted yes, bind the deletion, its shown claim and coverage, and evidence of its state at confirmation. For each deletion use one operation under §§14.1–14.2. At its canonical commit, require that the deletion is still at `managed_complete`, meets all the conditions of that state and still needs the answer, that the claim and coverage match what the owner confirmed, and that the service has no current evidence that an outside copy remains. Make the same checks before append; a deletion that fails one of them there is refused or skipped in the same way. After append, a failed check decides that item `void` without applying the answer. Give a separate result or refusal for each item under §14.2, including on retry and restart. Report pending only when §14.2 establishes it. Retry an admitted item under its original request identity. Count an earlier answer only if its established commit and durable record prove that the tenant owner gave it at `managed_complete` and confirmed the same claim and coverage now required, and only if the deletion passes the checks required at canonical commit when the answer is used. Historical replay follows §14.4.

## Text 3: evidence

| Place | Old | New |
| --- | --- | --- |
| T84 | so `complete` follows rotation (archive copies are BK-5's) | so `managed_complete` follows rotation (archive copies are BK-5's) |
| T84 | then confirm; run to completion; rotate backups with the clock | then confirm, let live purge finish, and rotate backups with the clock. Observe `managed_complete` before sending the owner's `attest-no-outside-copies` answer. Then send that answer and observe `complete`. |
| T84 | then `complete` after rotation | then `managed_complete` after rotation, and `complete` only after `attest-no-outside-copies` |
| V-58 | → `requested, serving_blocked, purging, purged_live, complete` | → `requested, serving_blocked, purging, purged_live, managed_complete`, and `complete` after the owner's answer |
| C-12.6-27 | `complete` only without any archive written while the content existed, or after `attest-no-outside-copies` \| BK-5 \| | `complete` only after `attest-no-outside-copies` at `managed_complete`, also if no archive was ever written. Adopting Amendment 22 leaves a previously recorded completion and existing copy holds in place. Check readiness when the yes arrives. Bind the shown claim and coverage and recheck both and eligibility at each commit. Reuse an earlier answer only under §12.6, with proof of its commit, the required state and the same claim and coverage, and with current eligibility. Apply §14.2 to each item's result \| BK-5, T84, W-91 \| |
| C-12.6-28 | Standing line about untracked copies until `complete` \| BK-5 \| | Standing line about untracked copies until `complete` \| BK-5, W-91 \| |

In §4.10, after its last row, add:
> | W-91 | D4 §12.6; core §12.4, T177; C-12.6-27, -28 | The last question of a deletion | **(a) No backup.** Mode `none`. Create a new installation with no prior restore or upgrade, no target and no backup ever made. Delete X. Require `managed_complete` with the standing line, then `complete` only after the owner's answer. **(b) Too early.** After live purge, keep one otherwise eligible managed copy open. Send the same outside-copy answer and require refusal and no applied attestation. Clear that copy and observe `managed_complete`. Require refusal of a direct answer that has no confirmed question. Then confirm the shown question and require success. On a separate run, show the question while the deletion is ready. Add a listed hold before the service receives the yes. Keep the hold through receipt of the yes and clear it before pre-append validation. Require refusal, no operation entry and a fresh confirmation. **(c) Adoption.** Mode `none`. Start under the old rule and observe `complete` with no outside-copy answer, then adopt. Require it to remain `complete` without another question. Repeat with a recorded completion and a copy hold already visible in status. Require the recorded completion and visible hold to survive adoption without a new answer. **(d) Several.** Show two deletions with `--waiting`; let a third reach `managed_complete` before the yes. Require `complete` for the two only. **(e) Changed item.** Show two ready deletions and confirm. With both still eligible, require two distinct committed operations, one for each deletion. On separate, otherwise eligible runs, interrupt one item (1) after its operation append and before its canonical commit, and (2) after that commit and before its decision. In (1) use a fixture hook to add a listed hold for that item after its entry is durable and before restart resolves it. Observe the hold before resolution. Retry with the same per-item request identity and require one operation entry, one void decision and no applied answer. In (2) require one operation entry, one commit decision and one applied answer after restart and the same retry. In a separate run keep the item at `managed_complete` and change the disclosed coverage after its entry is durable. Require a void and a fresh question. In an uninterrupted run disqualify one item before its append and leave one eligible. Require no entry and a skipped result for the first and completion of the second. In a separate run make append uncertain with no matching authenticated entry yet established. Require the §14.2 refusal without a pending claim or an outcome. **(f) Earlier answer and coverage.** Adopt over a still-waiting deletion with an early answer in its old record. Clear all managed holds and require a fresh question. In separate durable-record fixtures, give one earlier answer with the same claim but proved too early, and one proved timely but limited to copies outside the configured targets. Leave both deletions waiting at adoption. In both cases require a fresh answer. In separate adopt-over-waiting fixtures, give one earlier answer with the same words but narrower disclosed coverage, and one with the same claim and coverage and a durable void decision. In both cases require a fresh answer. Put a fragment holding only X's wrapped data key in a known work folder outside the accounting. While the service has no evidence of the fragment, require the shown claim to include that folder and any unknown work folders outside the accounting. Confirm the shown question to simulate a mistaken yes. In one run establish current evidence of the fragment after confirmation and before append, and require refusal with no operation entry. In another run establish it after append and before canonical commit, and require one void decision and no applied answer. In both runs keep X at `managed_complete` and keep the shown claim and coverage unchanged. In each run, remove the fragment and establish through the same evidence path that it is gone. Keep the deletion at `managed_complete` and the shown claim and coverage unchanged. Require success with a fresh confirmation. *Mutants:* no archive on record ends the deletion unasked; the answer is accepted at `purged_live`; readiness is first checked before append; adoption asks again; the yes covers whatever waits; one operation per yes, use eligibility from display, count every earlier answer, leave work folders or key-only material out of the question, reuse an answer to a narrower claim or coverage, reuse a voided answer, ignore current evidence before append or at the commit, use the old claim after coverage changes, append again on retry, claim pending on an uncertain append |

## The code

Read by search. `_archives_written` ends a deletion unasked, and the answer is accepted from `purged_live` on. **Change:** always ask, at `managed_complete`; the standing line; `--waiting`; the claim in the entry and its recheck at the commit; refusal on current evidence. A recorded `complete` already stays.

## Change map

**Draft 14, for review 12.** F-A22-67 (page) and F-A22-68 (W-91 (f)) are taken as worded. One word more on the page, forced by -67: the answer covers "untracked" copies the program has not checked, since a tracked copy that a provider's period cleared is not part of the question. Nothing else changed.

**Draft 13.** Amendment 24 was withdrawn as a text for the vote; its rules are a repair of the code under the ratified text. Every reference to it is taken out: "The split" (now "What is counted"), "Beside Amendment 24" and the two conditions in W-91 (f). Nothing else changed.

**Draft 12, for review 11:**

| Finding | Place | Changed against the given wording |
| --- | --- | --- |
| F-A22-66 (SERIOUS CHALLENGE) | Text 2, the last bullet; W-91 (b) | None. Forced by it: the check before append refers to the same refusal instead of repeating it; C-12.6-27 names the check; one mutant |
| F-A22-61 | Page | None |
| F-A22-63, -64 | Limits | None |

The three moments stand once each, in the last bullet of Text 2: the yes received, before append, the canonical commit. The rule on earlier answers refers to the last.

## Limits

- No text says what happens if a copy returns after a valid exit or a finished deletion, or ends the wait for a lost used target (F-A22-63).
- The archive pin can still delay live purge (F-A22-64; T168, D-217).
- F-B33-01, F-B11-05 and D-172's limits remain outside this vote. Nothing is measured.

## Lineage

Draft 13: `UPMS_D4_0_85_Amendment_22_Draft_13_2026-12-26.md`, SHA-256 `98ccb1c7bd4738d24f19e14944fe573a92ac78cb9870b3dfc9db22a1e84b700c`. Its review 12: `UPMS_D4_0_85_Amendment_22_Sol_Review_12_2026-12-26.md`, SHA-256 `964c3f5ef0112f5bd4a6318b460f4c2124b0cdb459dcf4fc7f22403d94566f1d`. Draft 12: `UPMS_D4_0_85_Amendment_22_Draft_12_2026-12-26.md`, SHA-256 `6589f88734b8c2f30f11e1f707f931943b123a9934c7db734956519aa5e49c09`. Draft 11: `UPMS_D4_0_85_Amendment_22_Draft_11_2026-12-26.md`, SHA-256 `11d6aef9b3d660ef5fcba53b79037602e0d3e96004dc63e7e5ab1ffc861a6a00`. Review 11, of draft 11: `UPMS_D4_0_85_Amendment_22_Sol_Review_11_2026-12-26.md`, SHA-256 `644b4ad286b500bfbb202a4137f9172685726b71affec46d59d17dbc022465d7`.
