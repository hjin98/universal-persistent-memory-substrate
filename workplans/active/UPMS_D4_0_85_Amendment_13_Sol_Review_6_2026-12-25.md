# Amendment 13 draft 6 · Sol confirmation · SSDP 7.2.1 · 25 December 2026

1. **Carryover · NO-PASS.** All eight passages in F-A13E-01 to -04 match the fifth review word for word. F-A13E-01 to -03 and W-58 Restore are in the right places. X10 V4 puts the grant restoration after the live retry. The owner's page is byte-for-byte identical. The rest of the diff is confined to the head, file table, limits, change map and lineage.
2. **Joined text · NO-PASS.** X10 V4 expects a stored reply from a retry made while the operation right is still withdrawn. The other replacements agree with the joined text. The outage rules let a proved absent request start again and require current release checks after a durable decision. RETRY-1(e) checks the charge on the final confirmation retry and zero content charge on the coordination retry. W-58 Restore checks successful corrections.

**Verdict for owner ratification · NO-PASS.**

## SERIOUS CHALLENGE

**D4 evidence · F-A13F-01.** The X10 V4 instructions and expected result conflict with the same-request authorization rule in Text S §6.2. A test requiring disclosure at that point would reject a correct refusal. The D-219 rule for a refused start can stand.

## Must

**F-A13F-01 · Amendment 8, X10 V4.** In V1, narrow the session grant and let the operation acquire a durable `void` and `forbidden` receipt. The joined V4 retries before restoring the grant. The proper reply is a current refusal without disclosure. Even if both replies say `forbidden`, the current refusal does not establish delivery of the stored receipt. Review 5 asked to restore the right before the retries. The disputed placement first appears in draft 6.

In Text S under **Small places**, replace the Old and New cells of **Amendment 8, X10, V4**. The rest of V4, beginning with *Expected:*, follows the splice.

**Old cell**

> For every decided case of V1 to V3, retry with the same identity on the live instance; then restore, once from an archive that holds the stored result and once from one that does not, and retry again.

**New cell**

> In cases that withdrew the operation right, restore that right before the ordinary delivery checks. For every decided case of V1 to V3, retry with the same identity on the live instance. Then restore, once from an archive that holds the stored result and once from one that does not. After each restore, restore the operation right if the restored grant lacks it, then retry with the same identity.

## What I examined and what I did not

- The findings above include the tool results. No agents. I compared both files, checked the fifth review's wording and the local owner-bound files, matched the table anchors, and read the affected passages in place. I found no other material defect in that scope. The source includes wording from earlier Sol reviews. I could not independently verify the exact model label for this session.
- This report is evidence for the owner's text decision. I examined the affected retry, outage, accounting, and restore rules and test instructions. The test was whether ratification would bind a false or contradictory rule or cost the owner a right or a deletion. I ran no product tests and reviewed no realized product results. Unexamined areas include the rest of the amendment, code, raw runs, physical restores, production behavior, and the Amendment 14 issues.
- One candidate judged. Draft 5 was the fixed baseline and draft 6 its supplied successor. I checked carryover against F-A13E-01 to -04 and judged the changed text against the governing clauses. I ran or selected no product variants.
- The consequential judgment uses D4 and evidence 1.89, including D-219. It does not rely on accepted D1 or D2 authority. I made no new D1 or D2 tension search. Other branches and external issue records were outside the review.

Subject `UPMS_D4_0_85_Amendment_13_Draft_6_2026-12-25.md` · SHA-256 `84d00cf35c88f9b05200157aca620d3ecf1bd1b118d844adbf6f1862219bcb3b`
