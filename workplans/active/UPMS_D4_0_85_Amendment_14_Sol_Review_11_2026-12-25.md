# Amendment 14, draft 11 · Sol review 11 · SSDP 7.2.1

1. **Five repairs — yes.** All five are word for word, in the requested places. The surrounding rules and evidence agree with them. The D4 rule text is identical to draft 10. W-66 adds the required archive case and its pass condition.
2. **Reason to withhold the text from the owner's vote — no.**

**Owner ratification — PASS.**

## SERIOUS CHALLENGE

None new. The Review 10 challenge is resolved. F-B33-01, the existing code defect involving clear archive and deletion results, remains open under §§6.2 and 15. The vote concerns the proposed text.

## Findings

No must or wish findings. The comparison confirmed all nine placements of the wording prescribed for the five findings.

| Review 10 finding | Confirmation in draft 11 |
| --- | --- |
| F-A14J-01 | “For you”, lines 7, 9 and 11. The ordering exception names the key service and requires earlier entries to be durable on the required copies. The correction and retry wording is exact. Draft 11 §14.2, D-225 Text S and §14.7 support those statements. |
| F-A14J-02 | “For you”, line 15, and “Why no result needs an exception to sealing”, lines 173 and 176. The reserve refusal makes no record change. §14.2 allows a decision to finish from sufficient durability and outcome facts while the saved result is unreadable. `upgrade_source.py` checks the selected local archive's `staged`, `verified` and `current` publication suffix. The wording gives earlier clear rows no new acceptance or conversion rule. |
| F-A14J-03 | W-66 Order, line 162. One run starts with a recorded archive holding the target, checks one barrier effect and continued listing while the earlier decision is blocked, then rules out both completion states while the archive lacks an exit basis after live cleanup. This matches §12.6 and C-12.6-25 to -27. |
| F-A14J-04 | “Why no result needs an exception to sealing”, line 174. The live-order rule applies to the barrier. The pin can still hold purge or key destruction and a dependent unresolved-copy record can still hold completion. BK-1 and BK-5 keep their checks. |
| F-A14J-05 | “Limits”, line 214. The reserve refusal and shutdown failure still follow §14.5, BK-2 and BK-7. The wording identifies the existing gap when a failure result cannot be sealed. |

### Limits

**F-A14K-01 · limit · Scope of the archive case.** W-66 covers a known archive while an unrelated grant or cancellation is blocked. The evidence has no dedicated live-order run with an open archive entry. The older question of retaining evidence of possible archive writes after cleanup also stays open. See §§12.6 and 14.5, Review 9 F-A14I-01 and `deletion.py` `_archives_written`.

If recording the limit in the draft, add after the archive-ordering bullet in “Why no result needs an exception to sealing”:

> W-66 uses an already recorded archive. It has no dedicated outage run with an open archive entry. Retaining evidence of possible archive writes after cleanup is outside this vote.

**F-A14K-02 · limit · Failed-attempt record.** The remaining case is a failed backup whose required result cannot be sealed. §14.5 supplies the reserve and shutdown rules. BK-2, BK-7 and C-14.5-8 cover their stated cases. The wording already in “Limits” states the boundary and needs no edit:

> The disk-reserve refusal and the recorded shutdown failure still follow §14.5 and BK-2 and BK-7. Today's text supplies no independent attempt record for a failure whose required result cannot be sealed.

## What I examined and what I did not

I prepared static evidence for the owner's text vote. I checked all 16 diff hunks against drafts 10 and 11, compared the exact repair wording and checked the affected D4 and evidence passages through D-225. I matched the draft's five source hashes and its two new lineage hashes. I spot-checked upgrade-source and deletion copy-accounting code. The tool checks are reflected above. No agents contributed. This confirms wording supplied by the same review lineage, which limits its independence on those passages.

The review covers the changed wording, its placement and the adjacent rules needed to judge it. I produced, ran and reviewed no realized product results. The review leaves actual replies, deadlines, outages, restart and restore, archive writes and deletion completion unverified. I ran no product tests. Amendment 19, the rest of the prior reviews' scope and production conformance were outside this review.

I compared two candidate variants, Claude's fixed drafts 10 and 11, against the accepted D4 and evidence baseline through D-225. Review 10 supplied the repair criteria. Draft 11 was the assigned subject. No edited candidate, executed product variant or selection based on realized results entered this review.

No consequential judgment relied on accepted D1 or D2 authority. I made no D1 or D2 tension search. External issue records and closed private folders were outside the review.

Subject `UPMS_D4_0_85_Amendment_14_Draft_11_2026-12-25.md` · SHA-256 `2e1f2b201049fc785170f15316ccec469779ef6bafd912718d83a3fdf27c0410`
