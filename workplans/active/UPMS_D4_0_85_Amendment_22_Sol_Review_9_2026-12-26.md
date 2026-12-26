# Amendment 22 draft 9 · Sol review · 26 December 2026

1. **F-A22-58 to -62 · Partly repaired.** The outside-copy definition and both warnings agree. B1 still overpromises, the log subjects conflict, and the evidence and owner page need the changes below.
2. **Changes since draft 8 · New conflicts.** The deletion-only log subject conflicts with the retained sentence in §12.6. The new per-item reporting rule omits the refusal required when an append is uncertain. I found no collision with Amendment 24's edits in either order.
3. **W-91 · Partly sufficient.** (a) and (c) distinguish the faults once their no-backup fixture is declared. (b) and (d) are buildable and distinguish early acceptance and taking an unseen item. (e) can use the §14.2 cuts but needs a controlled change and exact retry checks. (f) can use the old handler and a planted leftover but currently conflates two checks on earlier answers.
4. **Owner page · Needs repair.** Keep the price first. The key fragment, the meaning of the ready list and the status of earlier completions need plain wording.

**NO-PASS for owner ratification.** SSDP 7.2.1. This verdict is for Draft 9.

## SERIOUS CHALLENGE

**F-A22-59 · must · D3. B1 still promises more than the new rule establishes.** Draft 9 replaces the list duty but retains “`complete` is never reported while an untracked copy may hold the content.” On adoption, a valid old `complete` with no archive on record keeps its state even if failed backup work left a fragment. For a new deletion the final step establishes what the owner answered. It cannot independently establish that the answer is true. D-163 refinement 2 still requires keeping completion open when the service has current evidence that an outside archive remains.

> In core §15 B1 replace the whole tail starting “deletion status lists every copy UPMS wrote” with “deletion status lists every copy required by §12.7 and discloses the gaps covered by the outside-copy question. Report `complete` only under D4 §12.6, including its adoption rule.” In core §12.7 replace the two new transition sentences with “Apply §12.4 and D4 §12.6 for managed completion, the owner's outside-copy answer, and retention of already recorded completion.”

> In the D4 §12.6 completion bullet replace the sentence starting “Recheck at that deletion's canonical commit” with “At each deletion's canonical commit, require that it is still at `managed_complete`, meets all the conditions of that state, and still needs the answer. Require the claim and coverage to match what the owner confirmed. Refuse the answer if the service has current evidence that an outside copy remains.”

## Musts

**F-A22-60 · must · D4. Make the subjects and interruption replies agree.** §12.6 still says each attestation entry names the deletion and the copy, but new §14.1 makes the deletion the only subject of the outside-copy entry. If the local append fails and reconciliation cannot establish whether an entry exists, Amendment 14 and §14.2 require a refusal without a pending claim. Draft 9 demands an outcome or pending even in that case.

> In §12.6 replace “Each attestation is an `attestation` log entry naming the deletion and the copy, with no payload.” with “Each of these answers uses the content-free `attestation` operation of §14.1. A listed-copy answer names the deletion and the copy. An outside-copy answer names the deletion as its only subject and carries evidence of the tenant owner's direct confirmation, the claim and coverage shown, and the required state.”

> In the new completion bullet replace the sentences from “Skip an item” through “still pending” with “Report an item as skipped if it fails a terminal check before append. After append, a failed terminal check decides that item `void` without applying the answer. Give a separate result or refusal for each item under §14.2, including on retry and restart. Report pending only when §14.2 establishes it. Retry an admitted item under its original request identity.”

**F-A22-61 · must · Owner page. Describe the key fragment and the two views.** A wrapped key on its own may be unable to unlock anything and still be in scope. An item skipped because another tracked copy appeared needs work before it will return to the ready list. A pending item may already have a recorded answer.

> In “The price” replace the last sentence with “Deletions already marked finished keep that label, even if they never had this check.” In “Yes” replace the sentence starting “To finish one” with “To finish one, confirm that no other backup could still hold any of the deleted text or any part of a saved key for it. Include keys and pieces of keys that cannot unlock the text on their own.”

> In “One answer can cover several deletions” replace the three sentences from “The program checks” through “still need an answer” with “The program checks each deletion separately before recording its answer and reports what happened for each one. A change or interruption can leave some waiting. The list you open to give an answer shows the deletions ready for one.”

**F-A22-62 · must · Evidence. Isolate the new guards and use the declared fixture.** F-MODE otherwise supplies archive targets. A test that checks only one committed answer after retry can miss a second, void operation for the same item. A stale claim can pass all the held-copy runs if the item remains eligible. F95 can supply an early answer, but its old entry lacks proof of the expanded claim. That run alone cannot separate ignoring the time of the answer from ignoring its scope.

> In W-91 label (a) and (c) “Mode `none`.” In (c) start under the old rule, observe `complete` with no outside-copy answer, then adopt. In (b) after clearing the hold and observing `managed_complete`, also require refusal of a direct answer that has no confirmed question. Then confirm the shown question and require success.

> In W-91(e) replace the restart and subsequent run instructions with “Use the two named cuts on separate, otherwise eligible runs. In the first run use a fixture hook to add a listed hold for that item after its entry is durable and before restart resolves it. Observe the hold before resolution. Retry with the same per-item request identity and require one operation entry, one void decision and no applied answer. In the second run require one operation entry, one commit decision and one applied answer after restart and the same retry. In a separate run keep the item at `managed_complete` and change the disclosed coverage after its entry is durable. Require a void and a fresh question. In an uninterrupted run disqualify one item before its append and leave one eligible. Require no entry and a skipped result for the first and completion of the second. In a separate run make append uncertain with no matching authenticated entry yet established. Require the §14.2 refusal without a pending claim or an outcome.”

> In W-91(f) after the early-answer run add “In separate durable-record fixtures, give one earlier answer with the same claim but proved too early, and one proved timely but limited to copies outside the configured targets. Leave both deletions waiting at adoption. In both cases require a fresh answer. In the work-folder run, place a fragment holding only the wrapped key in a known folder outside the accounting and require the shown claim to cover both that folder and unknown folders. While current evidence establishes that the fragment remains, require refusal and no applied answer. Remove it and require success with a fresh confirmation.” Add “reuse an answer to a narrower claim, use the old claim after coverage changes, append again on retry, claim pending on an uncertain append” to the mutants. In C-12.6-27 replace the last two sentences with “Bind the shown claim and coverage and recheck both and eligibility at each commit. Reuse an earlier answer only with proof of the required state and the same claim. Apply §14.2 to each item's result.” In C-12.6-28 add W-91(a) and (f) beside BK-5.

## Limits

- **F-A22-63 · limit.** Copies that return after a valid exit or a finished deletion, and reconciliation for a lost used target, remain under core §12.7 and D4 §§12.6, 14.5 and 15. F95 can already show a hold over a stored `complete`. The adoption case concerns the change of rule itself.
- **F-A22-64 · limit.** An archive pin can still delay live purge. R11, T168 and D-217 govern that qualification. F-B33-01, F-B11-05 and D-172 remain outside this vote.

## What I examined and what I did not

I prepared static gate evidence for the owner's vote. The tool findings are above. I checked the three base hashes, the relevant ratified overlays through D-231, all 20 table anchors, and the Draft 8 and Review 8 hashes. I read the affected core, D4 and evidence clauses and selected F95 status, CLI, attestation and restart paths. No agents participated. No realized product results were produced, run or reviewed. I did not examine installed storage, provider behavior, actual crash and upgrade runs, key retirement qualification or purge capacity.

I compared two Claude revisions, Drafts 8 and 9, and judged Draft 9 alone. I traced five paths through current text, each amendment alone, and both in either order. I used Amendment 24 Draft 2 at shared clauses. I used truthful completion, safe retry and test discrimination as the criteria. There were no code variants or result-driven edits to the candidate. Reuse of the earlier Sol wording limits independence on those passages.

No verdict finding depends on a D1 or D2 judgment. I searched D1 1.22 on historical views, D2 1.18 §13, the local D-207 reviews and semantic history for deletion and backup tensions. D1's historical-gap disclosure still applies. D2 fixes the live-purge target at `purged_live`. Neither supplies a timing or completion promise for the outside-copy answer. The local archive-pin qualification is under R11 and D-217. Unpublished records and remote issues were outside the search.

**Subject SHA-256** `7c57bd08496fb780db30772b8cc5c60f2e36e04f6e2f305e615c1fa8ba3c8c3e`
