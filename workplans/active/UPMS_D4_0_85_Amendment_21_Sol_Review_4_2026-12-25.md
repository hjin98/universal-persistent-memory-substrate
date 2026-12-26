# Amendment 21 draft 4 · Sol review 4

1. **Repairs in, with one departure needing repair.** F-A21-20 is in D4 §§11.2 and 13.2, §15 “Effects,” and KMS-1's new-deletion run. The placement after the fence sentence and the explicit subject “The barrier” work. Its evidence consequences still need F-A21-30.
   - F-A21-21 is in R2 and R4. T02 R and the retained S-7 and ENC-1(i) lease controls call R2's restart cut. Sharing the custody and restart wording works. The dead-responder change correctly allows the responder's exit to clear the last holder while still checking the restriction that survives the cut.
   - F-A21-22 is in S-7 and KMS-1, with C-15-4 calling S-7. The unit key has only a withdrawn-use control. The shared-key cases have both controls. S-7 supplies immediate eviction's proof, and the post-clearance fresh unwrap runs with the key store back.
   - F-A21-23 is in R1 and W-90's combined U2 run. The serial writer still owes a refusal at its reachable cut and must preserve a proved lawful effect. F-A21-24 is in both R3 cells. The new subject of the last sentence is right. Leaving out the local proof is sound once §4 is narrowed as in F-A21-31.
   - F-A21-25 is in W-90 and R4, with the separate silent and accounting runs intact. R5 still asks healthy admitted sends to finish. F-A21-26 is on the owner page, including notice, ordinary commit prerequisites and an uncleared holder's effect on confirmation. Naming the step and the part and shortening the other sentences preserve those repairs. F-A21-27 to -29 are in “One base,” “Kept” and “Limits.”
2. **Evidence §4 needs a narrower rule.** Proof of an unavailable internal cut may stand for that cut. Draft 4 lets that proof stand for a run that also tests reachable duties. See F-A21-31.
3. **Both Appendix B rows contradict the amended D4.** C-11.2-3 still demands a replacement before the next release. C-13.2-10 still demands regeneration at the barrier. See F-A21-30 for both replacement rows and the OV2 check they need.
4. **NO-PASS for owner ratification after Amendments 14 and 15.** The musts below remain. The vote assumes the exact draft 11 of each prerequisite is ratified. SSDP 7.2.1, authority through D-225, with D-223's conditions. Claude wrote Draft 4 and reused wording from my prior review. This recheck gives limited independent scrutiny of that reused wording.

## SERIOUS CHALLENGE · D3

The existing challenge stands. Pause a holder after its final check and before it acts. Commit the removal. The check alone cannot prevent a late start when the holder resumes. Text 1 gives the owner a coherent choice at D3. It permits one private act on the held inputs, with disposal, no other effect, and no start after notice. A design that prevents that start without waiting for clearance also fits. This is a paper trace. The owner settles the challenge through the vote on the repaired text.

## Must

**F-A21-30 · must · Test withdrawal at the cut and rebuilding when possible.** With an eligible deletion, an affected line, no prepared replacement, the key store down and required durability usable, §13.2 requires the barrier to commit and the line to be withdrawn at that cut. The two Appendix B rows would fail that lawful outcome. OV2's existing “before the next release” check can pass if a healthy service defers withdrawal until the next read. KMS-1 checks the outage branch only. Mark the changed checks pending.

In Text 4 add the following full Appendix B row replacements. Delete the “Limits” bullet that leaves these two rows for the next check.

> | C-11.2-3 | A correction, deletion or redaction barrier withdraws every affected hub line at commit. A prepared replacement may be published there if authorized. If required inputs or keys are unavailable, leave the old line withdrawn and regenerate any line still due from currently authorized inputs when possible. An eligible deletion barrier proceeds without waiting for that regeneration. | OV2, T36, KMS-1 | specified pending exercise | T36 retains its exact replacement check with usable inputs. |
> | C-13.2-10 | At commit publish the restriction, advance the affected epoch, invalidate cached eligibility, withdraw affected hub lines and fence older held or committed rights over affected scopes. Confirm after the applicable durability, holder clearance and send clearance checks in §13.2. | T02, OV2, KMS-1, W-66, W-90 | specified pending exercise | Prior coverage applies to unchanged duties. |

In Text 4 replace OV2's Required cell with the following.

> For correction, deletion and redaction, observe withdrawal at the barrier before any read or outbox work can supply it. A replacement published at that cut must be authorized there. For the session grant narrowing, affected lines are removed or regenerated before the next release.

**F-A21-31 · must · Replace only the unreachable cut.** In §4, “a run whose cut or state the design cannot reach is replaced” can waive a whole run. For example, absence of a live invalidated entry immediately after commit can be proved by immediate eviction. That proof cannot show the KMS-1 refusal on a fresh unwrap, continued enforcement during outage or recovery. A service that simply fails to commit an otherwise eligible outage deletion has failed a required outcome. It cannot use that failure to make the post-commit check unreachable.

Replace Text 4's new evidence §4 paragraph with:

> **Unreachable states.** For T02 R, S-7, ENC-1, KMS-1, C-15-4 and W-90, replace only a cut or state that a design satisfying the contract excludes, and show why it cannot occur. Keep every applicable reachable check and its controls, using a reachable cut to show the same required behavior where one exists. A missing test hook, an unexercised path or a failure to reach a state the contract requires gives no credit. No run requires a particular internal design.

**F-A21-32 · must · Observe the stop on notice.** W-90 can pass with a holder that starts its one checked act after it has learned of the commit. R1 can run with an unaware holder, then see disposal and refusal of the next check. R2's wait needs a new check for a separate reason, and R4's clearance and late-reply cases do not show that notice itself stops the old check. The owner page now expressly relies on this stop.

In W-90 R2, Required, add the following after “The act after the wait is refused.”

> Separately, where the checked act can still be unstarted when the holder learns of the commit, give it that notice with its inputs still held and its other checks usable. On resumption show that the old check cannot start the act. If that cut is unreachable, show why under §4.

**F-A21-33 · must · Put the missing overview line on the owner page.** The vote also permits an overview line to stay absent while a replacement needs an unavailable input or key. A fresh opening for a still-readable item, already on the page, describes a different consequence. The owner should see the change to what the overview can show.

In “For you,” add the following after “Even a still-readable item sharing an affected key needs a fresh opening.”

> An affected overview line is withdrawn when the change takes effect. If its replacement still needs an unavailable input or key, the line can stay missing until it can be rebuilt.

## Limits

**F-A21-34 · limit · Keep the two send oracles in scope.** Amendment 15's T180 preamble still says to observe delivery if a send was admitted. W-90 now handles interrupted sends by actual outcome. The named combined U2 and U7 controls can run with usable output, so they do not require a failed channel to deliver. The broad T180 wording is inherited from the prerequisite and gives no coverage of interrupted delivery.

## What I examined and what I did not

- **Material findings.** F-A21-30 to -34 are the findings from local text searches, hash checks and paper traces. Fifteen available base and lineage entries matched. A16 draft 11, A17 draft 4, A19 draft 4 and A20 draft 4 were absent from the review copy. No agents were launched.
- **Null envelope.** This is text evidence for the owner vote. I compared Drafts 3 and 4, the word diff and review 3. I read the owner page and checked touched D3, D4 and evidence clauses, the A4 lease controls, and the A14/A15 joint KMS, clock and reply provisions. I traced outage, custody, notice, send and reachability cases on paper. I produced, ran and reviewed no realized product or scientific results. I did not examine code, timings, physical erasure, full Gate B evidence, unrelated clauses or combined votes with other proposals. W-90, F-A12-04, F-D3-14 and F-B33-01 still owe their stated qualification evidence.
- **Variants.** One candidate for the vote, A21 draft 4, descended from A21 draft 3 and Sol review 3. Two A21 text revisions compared for repair closure, with a single assembled base of A14 draft 11 then A15 draft 11. I chose paper cases that separate the barrier from clearance, an internal cut from a required outcome, and withdrawal from regeneration. No modified candidate was applied, and no result was selected or rerun.
- **D1/D2 tensions.** For R3's coverage judgment I checked D1 1.22 F-45, F-46 and F-53, D-209's F-46.3 reading and D2 1.18 §§3.4, 4, 7.2 and 7.4 against their ratifications. I searched local W22/W26, semantic history and predecessor reviews by coverage, absence, hidden or unevaluated work and finding ID. W22 records Claude's SC-16C8C-01 reading and Sol's F-080-01 as settled by D-209, and Sol's F-A4-14 as superseded by F-A4-21 under D-214. Sol's F-B21-02 and Claude's F-P34R-1 concern analyzer coverage and false absence, with code evidence still due. Those records support withholding credit for discarded or unchecked work and reporting it only in a lawful reply over eligible material. Confirmed targets remain exact. Hosted issues, off-copy discussions and branch histories were outside reach. The musts are D4 and evidence findings.

**Subject SHA-256** · `UPMS_D4_0_85_Amendment_21_Draft_4_2026-12-25.md` · `6bb5273414c962d045c2e0834f66331e2ff90e24ceeeace80525b174073f8b4b`
