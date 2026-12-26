# Amendment 16 draft 5 · Sol review 5 · 25 December 2026

1. **Yes.** F-A16-29 reached Amendment 6 item 7, the file table, C-13.2-11 and W-77. F-A16-30 reached Text C and W-77. F-A16-31 reached §13.1 and W-77. F-A16-32 reached the read-through and lineage with Amendment 14 draft 5. F-A16-33 reached “For you”.
2. **The §6.2 change preserves the result on retry.** The notice is delivery material. Use wording that makes the storage rule independent of the status code. The wider search found an envelope-only rule in the core and a separate use of `budget_limited` in D4. See F-A16-34 and -35.
3. **Yes.** Text C and W-77 require a page that the standing core bounds sentence can forbid. The proposed §18 entry also needs to account for terminal search under the standing §16 rule. The §13.1 send right and W-77's barrier case fit §13.2.

**NO-PASS for owner ratification.** SSDP 7.2.1. D-223 question 5, D-224 votes 8a–8e, and D4 and evidence through D-225 govern this review.

## SERIOUS CHALLENGE

**D3 bounds and evidence · must.** D-223 §5 gives the notice its own fit rule. Core §10.4.2 item 2 still says to send the envelope alone when the requested allowance is too small for any item. At `max_content: 0` with a readable coordination hit and room for the notice and required search structure, W-77 requires `C_ref = 0` and `G_ref > 0`. The standing bounds sentence requires `G_ref = 0`. T169 uses the same undifferentiated “zero allowance”. Bind the specific exception into the core bounds and its test as part of bringing question 5 into use. The existing D1 disclosure rule can stand. F-B28-01 and -02 remain open in the product.

## Must

**F-A16-34 · Reconcile the core's envelope rule with the approved notice rule.** The draft searches D4 and its evidence and repairs V-60. That leaves the D3 bounds sentence and its associated test. The spent-task control still sends only the envelope. No task, excerpt or structure limit needs to rise.

- In core §10.4.2 item 2, replace the sentence beginning “When the allowance is zero” up to “Sizes are counted” with “When the task budget is spent or the requested limit excludes every item, return `budget_limited` with counts, the scope statement for a read of records and the applicable bounded recovery. Where the fixed-notice rule of §10.5.5 calls for a page and the notice and all required page material fit within their bounds in both forms, serve that page with no item. Otherwise send the envelope alone. Apply these same bounds and fit rules to a continuation, refetch or retry.”
- In T169, replace the clause from “at a zero allowance” to “and a write result” with “at a spent task allowance require the envelope alone. With task room and a requested content limit too small for any item, require the notice-and-recovery page wherever §10.5.5 calls for one and all bounds hold. Otherwise require the envelope alone. Check the `budget_limited` status, counts, scope statement for a read of records and applicable recovery in both cases. Apply the same rules to a continuation, refetch, retry and write result”.

**F-A16-35 · Keep terminal search distinct from a delivery that could fit no item.** D4 §16 and Q3-3 require `budget_limited` terminal search pages that still serve checked items and their page continuations. The local search builder also sets that status on a fitted page. The proposed §18 entry describes only the no-item fit branch. §6.2 has the right effect for a stored mutation result, but the parenthetical should describe delivery cases without making the status a test for whether an item was released.

- In D4 §6.2 replace the whole sentence beginning “A delivery that releases no content” with “A delivery refusal or a bounded delivery, including a page carrying only the fixed notice and required page material under §11.1, leaves the operation's recorded outcome and result record intact. A later retry may receive that result under the current authorization and release rules.”
- In D4 §18 and the rule cell of C-18-30 put “`budget_limited` is a response status. For a delivery with no item that fits, apply §§10.10 and 11.1. Send the bounded recovery with the notice page when required and it fits. Otherwise send the recovery envelope alone. For terminal search execution, apply §16 and serve checked items and their page continuations within the delivery bounds.” Add Q3-3 to the evidence references in C-18-30.

## Limits

**F-A16-36 · Carry the accepted sum of parts into the displayed checklist row.** The new C-13.2-11 patch changes the references and coverage cell only. The old rule cell still says “content bound plus envelope bound”. Amendment 6 item 7 already governs over that old wording. At zero excerpt allowance a notice page can have more structure than the envelope limit, so the stale cell can still mislead someone reading the checklist.

- In C-13.2-11 put “Send-owner write equals the sum of the exact released content, search structure and envelope sizes, each within its §10.10 bound. Apply the 1 s write timeout, then exit.” Keep the W-77 reference and the awaited status for the new case.

**F-A16-37 · Fix the remaining allowance in Q3-9 (m)'s fixture.** It requires ordinary re-issue from a zero-`max_content` search whose task balance covers the smallest full page and the margin. A search for a coordination record can meet that condition before its notice-only page is charged and miss it afterwards. The existing ordinary-search fixture can be chosen so the intended recovery still applies.

- In Q3-9 (m), after the setup of its zero-`max_content` cases put “Use a search whose first permitted item carries no readable coordination content for the ordinary re-issue case. W-77 checks the case where charging the notice page changes the recovery to owner escalation.”

## What I examined and what I did not

- **Material findings.** F-A16-34 to -37 are the findings from the local text, hash, anchor, overlap, and selected search source checks. No agents. All 37 exact anchors occurred once in their named files, and all 28 draft table and lineage hash entries matched. No full anchor or contiguous 28-character fragment matched Amendments 11 draft 8, 14 draft 5 or 15 draft 3. I checked their protection-status and budget references for overlap. This comparison establishes no joint timing result. Much of the amendment follows earlier reviewer wording, which limits independence on those passages.
- **Null envelope.** This is evidence for the owner's text vote. I examined the draft 4 to 5 diff, the joined clauses and adjacent oracles, and the reported P32R hidden-change observations and P32R2 checking times. I inspected the local search status branch. I produced and ran no product results and prepared no implementation gate evidence. I did not examine the raw runs, verify the P44 checkout, rerun the earlier whole-draft reviews, or assess timing, custody, restore or deployment.
- **Variants.** Two Amendment 16 text variants, draft 4 followed by Sol review 4 and Claude's draft 5. Draft 4 was the repair baseline. Only draft 5 was judged for ratification, by consistency with accepted clauses, testable oracles and accuracy for the owner. The three other drafts were overlap inputs only. No repair was applied or tested as a variant, and no experimental result drove a selection.
- **D1 and D2 tensions.** I matched the D1 1.22 hash to its owner record and read F-46.2. I searched local active and archived workplans and semantic history for F-46.2, SC-R2-01, F-B24-01, F-B28-01 and -02, and F-W26-01, then read the R2/R3 critiques, W22r2, W26, P32R and the relevant owner records. R3 records SC-R2-01 closed. P32R reports the earlier timestamp path repaired and the two hidden-change findings open. D-209 settles the separate waiting-span reading, and D-220 leaves F-W26-01 with D1. The remaining conflict is in D3 bounds and their test. Other branches, native issues and private owner records were outside this review. No consequential judgment relies on D2.

Subject `UPMS_D4_0_85_Amendment_16_Draft_5_2026-12-25.md` · SHA-256 `a7b7cd79a4a2c2cd98e98e06ce3de131fe29fd9cf2c85bfab4adb00e477424f3`.
