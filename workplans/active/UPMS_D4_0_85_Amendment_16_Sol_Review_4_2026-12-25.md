# Amendment 16 draft 4 · Sol review 4 · 25 December 2026

1. **Repairs landed with one material omission.** The named edits for F-A16-23 to -28 are present. Q3-9 (l) and C-13.1-7 are sound additions. F-A16-23 leaves a conflicting send-size oracle in Amendment 6. The overlap note needs the correction in F-A16-32.
2. **The joined text still contradicts itself.** Draft 4 requires a notice page in a case where the accepted send-size evidence requires the envelope alone. See F-A16-29.
3. **The owner's page is decision-sufficient.** It gives the recurring partial view and later-page refusal, the cost of the warnings, the timing uncertainty and the effect of a no vote. One phrase can be more exact about which direct replies carry the warning. See F-A16-33.

**NO-PASS for owner ratification.** Governing protocol SSDP 7.2.1. D-223 question 5, D-224 votes 8a–8e and D4 and evidence through D-225 govern this review.

## SERIOUS CHALLENGE

**D4 evidence · must.** The joined candidate gives two incompatible answers for the same bounded search. The notice and required search structure can fit with zero excerpt allowance, as D-223 §5 and draft 4 require. D-216's accepted text for C-13.2-11 and V-60 still requires an envelope alone at zero allowance. Resolve the conflict in the text put to the owner. D-223 and D1 F-46.2 can stand. F-B28-01 and -02 stay open in the product.

## Must

**F-A16-29 · Carry the notice rule through the send-size evidence.** Set `max_content: 0`, keep task and structure room for the notice and mandatory coverage, and put a readable coordination item first. The outgoing page has `C_ref = 0` and `G_ref > 0`. W-77 requires that page. Amendment 6 draft 2, item 7, says “At a zero allowance the envelope alone is sent.” CM-1 and C-18-30 now distinguish the cases. C-13.2-11 and V-60 still do not. Amended D4 §13.2's sum of parts already allows the page.

- In Amendment 6 item 7, for C-13.2-11 and V-60, replace that sentence with “At a spent task allowance, require a nonempty envelope alone. For `search` at `max_content: 0` with enough structure and task room, require the notice-and-recovery page when §11.1 calls for it. Check `C_ref = 0`, the actual `G_ref` of both forms and the full envelope at the send boundary. Otherwise apply §10.10.”
- Add to W-77 Fit “At the send boundary, check the zero-excerpt search with room for the notice and the spent-task control against V-60.” List Amendment 6 in the patch targets and mark the new part of the send-size evidence “awaited”.

## Limits

**F-A16-30 · Choose recovery using the balance the agent will have.** A notice-only page can spend the room that made its offered follow-up viable. Draft 4 says to choose charge and recovery together, which supports the following reading of §10.10. W-77 does not distinguish the balance before and after the notice charge.

- In Text C after its last sentence put “For a recovery call on a charged page, judge the task allowance after charging that page. Apply §10.10's existing order, margins and `task_ref` rule to that balance.” In W-77 put “Use a task balance that would permit the ordinary recovery without the notice charge but is too small after it. Require the owner's escalation when §10.10 calls for it.”

**F-A16-31 · Exercise the send fence on a notice-only page.** The §13.1 addition requires the recheck and W-77 exercises a read loss before release. The unchanged §13.2 fence operates on the scopes read. An explicit witness can distinguish tracking the scopes of the choice from tracking only the released rows, which can be empty.

- In §13.1 after the recheck sentence put “The release right covers the scopes of those inputs until send under §13.2.” In W-77 put “In a separate run commit a barrier on the displaced item after the notice-only release record commits and before `begin_send`. Require the send fence to withhold the committed reply.”

**F-A16-32 · Correct the comparison with the separate proposals.** All 34 exact anchors matched once in their named inputs. I found no full anchor or contiguous 28-character fragment in Amendments 11 draft 8, 14 draft 4 or 15 draft 3. Amendment 14 draft 4 extends the protection statement and retains the conditional L0 backup-warning line. It does not add the latest attempt as a required L0 field. Amendment 15 draft 3 calls for reconciliation before joint use. The literal search establishes neither shared timing semantics nor joint readiness.

- In the read-through put “Amendment 14 draft 4 shows the latest attempt separately in protection status. L0 keeps its backup-warning line when a warning holds. Amendment 15 draft 3 requires earlier work budgets to be reconciled before joint use and says no retry resets one.” Keep the sentence for copies without those drafts.

**F-A16-33 · Name the direct replies that carry the warning.** “Saved work entries” can be read to include an ordinary note. Text C is narrower.

- In “For you” put “Other replies that show a readable obligation, decision or similar coordination record warn about private status changes or conflicts.”

## Check of review 3

- **F-A16-23.** §10.10, §18, C-10.10-7 and -15, C-18-30, CM-1 and Q3-2 carry the repair, subject to F-A16-29. Moving the envelope-only condition out of the lead-in and joining C-10.10-15 to its recovery choices works. Q3-9 (l) preserves the key-offer recovery and confines the envelope-only oracle to a fixture where the notice cannot fit.
- **F-A16-24.** Keeping the full release rule in §13.1 and pointing to it from Text C works. “Any other” and C-13.1-7 exempt the notice page from size-only accounting without changing §10.5's search rule. W-77 adds both the charged `expand` and the pre-release rights change.
- **F-A16-25.** Text A and C-11.3-2 carry the generic refusal. W-75 compares all three caps on both kinds of pending page and retries the original call. Reusing the existing no-echo rule and removing the repeated cursor and retry words work. The source-walk assertion is present locally. The second named test is cited for P44 and was unavailable in this copy.
- **F-A16-26 and -27.** The owner's price, measurement and no-vote sentences carry the repairs. Limits correctly makes repeated partial answers depend on an unestablished count and repeated refusals on work still exceeding a cap. Keeping the measurement limit and the core decision needed to drop the count is accurate.
- **F-A16-28.** The three replacement draft hashes match and the caveat for a copy without them is present. F-A16-32 corrects the conclusion about the protection statement. The other listed deviations in this round are sound within the limits above.

## What I examined and what I did not

- Material findings from my text, exact-anchor, hash, overlap and selected source checks are F-A16-29 to -33. No agents. I checked the diff and joined clauses at the changed places, including the accepted Amendment 6 text, the recovery rules, the release path and the nearby test assertions. The 25 hash entries checked in the draft's tables matched. The reviewer supplied much of the wording through the earlier review, which limits independence on those passages.
- **Null envelope.** This report is evidence for the owner's text vote. I read the reported synthetic cutoff and close observations in the P32R review and the small checking-time observation in the P32R2 report. I ran no product tests or measurements and prepared no implementation gate evidence. I did not inspect raw logs, rerun the earlier full review, verify the P44 checkout or cover all endpoints, normal-use performance, restore or custody. The local `overview.py` hash differs from the P44 hash cited by the draft.
- **Variants.** Two Amendment 16 text versions, draft 3 followed by Sol review 3 and Claude's draft 4. I used draft 3 to trace repairs and judged only draft 4 for ratification, by compatibility with accepted rules, executable oracles and accuracy for the owner. Three other proposal versions were inputs to the overlap check only. The suggested wording was neither applied nor evaluated as a new candidate. No variant was selected or revised on the basis of experimental results.
- **D1 and D2 tensions.** I matched the owner-bound D1 1.22 hash and checked F-46.2. I searched local active and archived workplans and semantic history by that clause and the prior finding IDs, then checked the 1.20–1.22 lineage, R2/R3 critiques, W22r2, W26, P32R and the relevant owner records. Codex's SC-R2-01 is recorded closed by R3. Sol's F-B24-01 timestamp path was reported repaired in P32R and F-B28-01 and -02 remain product findings. D-209 settles the separate waiting-span reading SC-16C8C-01/F-080-01. D-220 leaves Claude's deletion-marker F-W26-01 with D1. I found no new tension requiring an upstream change. Native issues, other branch history and private owner records were outside this review. No consequential judgment relies on D2.

Subject `UPMS_D4_0_85_Amendment_16_Draft_4_2026-12-25.md` · SHA-256 `58d4597aaab50650bbd80667673363f07bd865ed5c62dcf0c7eb3be1666630a8`.
