# Amendment 13 draft 5 · Outside review · SSDP 7.2.1 · 25 December 2026

1. **Carryover.** F-A13D-01 and -02 land in §14.2, T02(b) and RL-1. -03 lands in the D-214 binding, rights checks and T10(a), with one ordinary-retry check to restore. -04 to -06 land in one W-58 row. All 26 requested sentences are verbatim. The long-hit sentences moved within the row. -07 lands on the owner's page and -08 in Limits.
2. **Remaining retry rows.** C-14.2-12 states an unconditional rule and X22 gives that rule to the test. Both conflict with §14.2 when log resolution precedes fence clearance. RETRY-1(e) loses an explicit check on the last ordinary confirmation retry. The product rule and D-214's two branches still stand.
3. **Joined text and owner's page.** The outage paragraph also promises `pending` until a decision in a case where reconciliation can prove there is no entry to decide. I found no missing price. The page discloses both sorts of search loss, the wait after a change may have taken effect, current delivery charges and limits, deletion from saved answers, and the restore receipt and cut gap.

**Verdict for owner ratification · NO-PASS.**

## SERIOUS CHALLENGE

**D4 and evidence · F-A13E-01 and -02.** A correction or deletion can have a durable decision as the log copy comes back while a sender or worker still holds the fence. T02 and D-214 then forbid success. C-14.2-12 and X22 promise the stored answer after resolution alone. In the other direction, a failed append can leave no entry at all, and then the outage paragraph has no decision that can end its `pending` reply. F-B11-05, SC-P36R-01 and F-B29-01 stay open on the separate Amendment 14 route.

## Must

**F-A13E-01 · Text S, two evidence rows.** C-14.2-12 presents the promise as a clause. X22's outage setup does not establish fence clearance or permission to release. Its literal oracle can reject a correct refusal in the same reachable state. This cannot wait for code review because the vote would bind conflicting instructions on when an answer may cross the boundary. The fix states the rule. A test of the combined outage and fence can be considered later.

In evidence 1.89, replace the Clause cell of **C-14.2-12** with:
> The resolver completes the pending step for a known entry when the log copy returns. Retry follows §§6.2, 13.1 and 13.2.

In evidence 1.89, replace the Oracle cell of **X22 OUTAGE-ORDER** with:
> Operations resolve in position order. After resolution, retries deliver their stored results once applicable fences clear and current release checks pass (§§6.2, 13.1, 13.2).

List both in Text S's evidence changes.

**F-A13E-02 · Text S, §14.2 outage and §18.** A step-2 timeout can yield `pending` before there is a complete operation entry. Take RL-1(j)'s absent branch or a stopped append that left only orphan parts. Once absence and rollback are proved, §6.2 permits a new attempt. §14.2 still says retries return `pending` until the operation is resolved, which it defines as a durable decision for an entry. §18 likewise promises completion or a void. This cannot wait for tests because a strict reading can take away the owner's right to retry after a proved no-effect failure.

In Text S's **§14.2 outage** splice, use this full Old cell:
> A retry with the same `request_id` returns `pending` until the operation is resolved, and the stored result after.

Use this New cell:
> A retry with the same `request_id` follows §6.2. While a known entry is unresolved, return `pending` under current authority. After log resolution, apply §§6.2, 13.1 and 13.2.

In D4 **§18**, replace the explanation for `recovery_log_unavailable{pending, request_id}` with:
> §14.2. This is not an acknowledgement. Same-request retry follows §§6.2 and 14.2.

In the draft's read-through, replace from “Also D4 §14.2” to the end of that bullet with:
> An early `pending` may precede the operation entry. Retry distinguishes uncertain admission, proved absence and an existing entry. C-14.2-12 and X22 keep log resolution separate from delivery under §§6.2, 13.1 and 13.2.

## Limits for the code and test review

**F-A13E-03 · RETRY-1(e).** The added check restores an operation right on a separate copy. It does not observe the allowance charge on the last ordinary retry after failed delivery and spent allowance. Part (a) and V-5 exercise other routes. D-214 already requires no content charge for the coordination acknowledgement, and §6.2 still charges content actually delivered for the confirmation. Restore both checks.

In the New cell for **RETRY-1(e)**, insert after the sentence that keeps D-214's two branches:
> In the delivery-failure sequence, the final ordinary coordination retry returns the original acknowledgement and identities with one durable write and no content charge. The final ordinary confirmation retry returns the original void result and recorded preview under current eligibility and pagination, charges the content delivered to the current task allowance, and makes no deletion or new preview.

**F-A13E-04 · Fixture boundaries.** W-58 can make explicit that its restore log assertions apply to successful corrections. In W-58 **Restore**, replace “For each fixture assert” with “For each successful correction fixture, assert”. In D-219's **X10 V4**, add before the retries “In cases that withdrew the operation right, restore that right before the ordinary delivery checks.” Those are fixture details. D-219's refused-start rule and Text S's current-right check can both hold.

**F-A13E-05 · Implementation and authorship.** Local `lifecycle.py::_chinese_script` suppresses both a typed payload refusal and an `OSError`, and emits only `Hans` or `Hant`. P37R3's reported no-terminal-result fault controls ran on its own assembly. W-58 still needs the served-path tests. Claude used wording from earlier Codex reviews. This is an outside read of the joined text with that shared wording. I could not independently verify the exact Sol model label for this session.

## What I examined and what I did not

- The material tool findings are above. No agents. I matched draft 4 and review 4 to their lineage hashes, the base and accepted amendments to the owner records, and all 23 old anchors once each. I compared the changed clauses and rows, checked the fixture characters against the two codecs, and read the correction code. D-223's pending rules supplied no authority.
- This report is evidence for the owner's text decision. I read the reported P34/P34R fragment results and P37R3 correction fault results. I ran no product test. Outside that scope are raw-run reproduction, W-58 execution, real data and read faults, physical restores, production timing and scale, upgrade or replica qualification, and the Amendment 14 repairs.
- One candidate judged. Draft 4 was the baseline for its direct successor, draft 5. I ran or selected no product variant. P34R's source report compared four index states for size and missed strings and two coverage wordings, the second checked on the same data after seeing misses. P37R3's source review used one supplied control and eight one-edit descendants sampled for distinct fault checks. Neither was rerun here.
- For D1 1.22 F-44–46, including D-209's F-46.3 reading, I checked the bound texts and searched local D1 1.20/1.22 lineage, semantic history, W22/W26, amendments and P34/P34R/P37R3 records by clause, predecessor and finding ID for absence, pruning, hidden coverage and missing bytes. Sol's F-B21-02 and Claude's F-P34R-1 record fragment loss and false absence, addressed in D-224's text and still open in code. Sol's F-A4-14 concerns hidden coverage, addressed by D-214. Claude's F-CT5A-02 concerns W-23's script stimulus, addressed by D-221. Claude/Sol's SC-16C8C-01 and F-080-01 concern listing waiting spans, settled in text by D-209. Sol's F-B28-01/-02 on hidden work and Claude's F-W26-01 on deletion markers remain separately routed. None changes the D1 reading used here.
- I made no D2 method judgment. The bound D2 1.18 file, other branches, external issue records and private discussion were outside the review. No claim about pruning correctness in the current code follows from this review.

Subject `UPMS_D4_0_85_Amendment_13_Draft_5_2026-12-25.md` · SHA-256 `b72f76a581b50bcac9beae8c307fce02d37383f6f7fd232f97aaf2d98f9f7f43`
