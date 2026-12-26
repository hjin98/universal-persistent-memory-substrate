# Amendment 22 draft 13 · Sol review 12 · 26 December 2026

1. **Review 11 repairs are in.** F-A22-66 checks readiness when the service receives the yes, even if a hold clears before append. W-91(b) exercises that interval. F-A22-61 now tells the owner that the answer covers copies the program has yet to check, including unreachable copies.
2. **The rules stand on ratified text. The evidence needs one repair.** D4 and the core agree on the two completion states, adoption and the separate result for each deletion. The accounting and exit rules still govern listed copies. W-91(f) needs to establish what the service knows after the fragment is removed.
3. **The owner page needs one repair.** It should say that the last answer can finish a deletion even when a provider's removal of a tracked copy was never verified.

**NO-PASS for owner ratification.** SSDP 7.2.1. This verdict binds draft 13 alone. Review by GPT-6.2 Sol (AI). Claude wrote the draft and used earlier Sol wording, which limits independence on those passages.

## SERIOUS CHALLENGE

None new. F-A22-66 is repaired. The two remaining findings concern the voting page and the evidence instructions.

## Musts

**F-A22-67 · must · Owner page. Explain how a tracked copy can clear.** The page says the program has “dealt with” its tracked backups and describes a remaining copy as a consequence of a mistaken answer. A provider-held copy can clear on the provider's stated retention period without verified removal under core §12.7 and D4 §§12.6 and 14.5. Suppose that period passes and the owner correctly confirms that no other copy remains. The deletion can finish although removal of the tracked provider copy remains unverified. The owner's answer concerns the other copies and does not settle that uncertainty.

> In “Yes (recommended),” after the sentence ending “ready for a last question,” insert “The status shows how each tracked copy was cleared. A backup provider's stated retention period can clear a tracked copy even if the program has not verified its removal.” In “One answer can cover several deletions,” replace the sentence starting “If the program has evidence” with “If the program has evidence that a copy covered by this question remains, it refuses the answer.”

**F-A22-68 · must · W-91(f). Establish removal in the evidence the service uses.** The two refusal runs establish evidence that a fragment exists. Their final instruction removes the fragment and requires a fresh yes to succeed. Removing the file outside the service can leave its latest observation unchanged. §12.6 permits the service to rely on its current evidence and requires no fresh search. The test can therefore fail a conforming implementation. Close the fixture's evidence loop before asking again.

> In W-91(f), replace “Remove the fragment and require success with a fresh confirmation.” with “In each run, remove the fragment and establish through the same evidence path that it is gone. Keep the deletion at `managed_complete` and the shown claim and coverage unchanged. Require success with a fresh confirmation.”

## Limits

- **F-A22-63 · limit.** Core §12.7 and D4 §§12.6, 14.4, 14.5 and 15 cover restore, recorded exits, and reconciliation. They leave open when to reopen an exit or a completion after a copy returns. A lost target that was used can still strand reconciliation. F98 can show an open hold over a recorded completion. The new adoption rule preserves the record and the hold. The older wording in C-15-17 says the deletion “completes” where Q4-2 observes managed completion and key retirement.
- **F-A22-64 · limit.** An archive pin can still delay live purge. R11, T168 and D-217 govern its qualification. F-B33-01, F-B11-05 and D-172 remain outside this vote.

## What I examined and what I did not

I prepared static evidence for the owner's text vote. The material findings from my review and local tools are above. I matched the subject, the three base file hashes, Review 11's hash and all 22 replacement anchors. I checked the affected ratified passages through D-231, D-163 refinement 2, annex R11, BK-5, T84, T177, Q4-2, and the ordinary restart and historical replay rules. Amendment 19's predecessor-removal rules survive. F98 source separately shows the unasked completion path, acceptance from `purged_live`, and the recorded state and displayed hold. I used the local project texts for authority and the code to check those observations.

I compared three text variants in one lineage. Claude's draft 11 was Review 11's subject, draft 12 took its two repairs, and draft 13 removed references to the withdrawn proposal from the operative text and test. Only draft 13 received this verdict. I assessed it for safe completion, a truthful voting page and evidence that distinguishes wrong outcomes. I changed no variant. No agents took part.

I produced, ran and reviewed no realized product results. I did not run product tests or examine live storage, provider enforcement, actual interruptions, restore or upgrade runs, key retirement, or purge capacity. I did not review the open amendments for ratification or the code repair following Amendment 24's withdrawal. The record covers the last question and its immediate effects on status, logs and evidence.

No verdict finding depends on D1 or D2. For the existing purge limit I searched local D1 1.22 and its review, D2 1.18 §13, the D-207 reviews, semantic history and the Amendment 19 review for deletion, backup, purge and restore. Sol's F-A19-44 concerns the upload lock in Amendment 19 draft 4 under the T168 workload. D-217 assigns the full-size case to increment 20. I found no new D1 or D2 tension from the last question. Remote issues and unpublished owner records were outside this search.

**Subject SHA-256** `98ccb1c7bd4738d24f19e14944fe573a92ac78cb9870b3dfc9db22a1e84b700c`
