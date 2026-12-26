# Amendment 17 draft 8 · Sol review 8 · SSDP 7.2.1

1. **Repairs and departures · Needs repair.** F-A17-63 through -67 reached the named places, and -68 and -69 are carried forward. The departure about adding expected results is sound. The new mutants and their checks in X17, V-61 and W-68 still need the repairs below. The other departures fit their clauses.
2. **Joined text · Needs repair in the evidence.** The D4 and U4 passages join in both vote orders. The ordinary safety start decides the pending request. The separate unknown run has its own held scope and still needs acknowledgment. W-68 can miss a false replacement-gap classification under Amendment 11 choice 1.
3. **Owner page · Needs one repair.** The page keeps the conditional continuation, optional cause, affected area's restrictions, two tests, separate gap decision, risks and cost from F-A17-60 and -67. Its first bullet gives the pause a wider reach than the rule.

**NO-PASS for owner ratification.** Base is D4 0.85 and evidence 1.89 through D-225. D-223's core rules are inactive on this base.

## SERIOUS CHALLENGE

**D4 and evidence · SC-P36R-01 and F-B29-01.** Draft 8 gives the stopped start and store-loss control different histories and supplies the joined unknown run with its own held scope. F-B29-01's new evidence still allows a repeated uncertain write or a false replacement classification to pass. Keep the current challenges open pending the text decision and the required command evidence.

## Must

**F-A17-70 · must · X17 and V-61 cannot reject the damaged-as-absent mutant.** A proved absent row and a damaged row both yield a closed scope and no new historical outcome for an undecided entry. The mutant can return those same results. Evidence §1 principle 4 requires the named mutant to fail.

> In X17's fourth-run oracle, after “keeps the scope closed until resolved”, add “. Observe which condition replay establishes for the row. Require present and damaged. An absent classification fails even if the scope remains closed”.

> In V-61 replace “A damaged outcome row leaves the scope contained in X17.” with “X17 verifies that replay establishes that the row is present and damaged and leaves the scope contained.”

**F-A17-71 · must · W-68 permits a second attempt before checking the first.** A bad replay can retry the write, have storage absorb the duplicate, then verify the first write before advancing to the next entry. The oracle only rules out a repeat of a decision *already proved* durable.

> In W-68 replace “Require verification of the first write before any advance past it, and no second attempt to write a decision already proved durable.” with “Require verification of the first write before any second attempt or any advance past it. When verification shows that the first write is durable, require one attempt in total.”

**F-A17-72 · must · W-68 must allow the cause to be omitted.** The §18 row makes the cause optional. Requiring an expected cause can fail a conforming command that omits it.

> In W-68 replace “Require the authorized restore report with the same identity and the expected cause, no raw diagnostic, and no hold, missing reference or new outcome inferred from the block.” with “Require the authorized restore report to carry `restore_incomplete` and the same restore identity. If it gives a cause, require the established cause from the allowed set. Reject any raw diagnostic, path or payload. Require no hold, missing reference or new outcome inferred from the block.”

**F-A17-73 · must · W-68 needs the joined replacement-gap check.** Under Amendment 11 choice 1 a bad replay can put the surviving replacement in the protected not-recovered list after its read stalls. It can pass W-68's comparison of missing references because that list is separate. W-42's clean runs do not check that fault.

> In W-68, after the comparison with the undisturbed run, add “When Amendment 11 choice 1 is in force, use a replacement in the selected recovery state that remains eligible after replay. Check that a blocked read does not classify it as not recovered. Compare the exact protected `replacements_not_recovered[]` identities with the undisturbed run.” At the end add “Joint mutant: record the blocked replacement as not recovered.”

**F-A17-74 · must · Bound the first owner-page promise to the affected part of restore.** A check can stall while loading the backup or checking the latest log position. This vote's pause starts only in step 3, so the page could mislead someone waiting at either earlier stage.

> In “For you” replace the first Yes bullet with “**A check stalls as the program reapplies past changes.** Today a stalled check here can be treated as damage or loss. After a yes, the pause rule applies while the program reapplies recorded changes and checks what survived, what must be erased and which access restrictions must be put back. It tells you when one of those required checks is blocked. It can name the cause when it knows it. You cannot use the restored memory while it waits. A stalled check alone does not make a note lost or a request failed. Once the check works, the same restore can continue if its progress can be verified.”

## Limits

**F-A17-75 · limit · Existing recovery gaps.** Interruption, permanent blockage, replacement order and incomplete dispositions remain under §§14.4–14.7, Amendment 9 A8 and the two design notes in `scratch/`. The older §14.4 step 3 text puts a conflicting decision under the branch for an entry with no decision and summarizes ordinary start too broadly. For a prior restore hold, follow the explicit §14.2(d) rule and BK-10(h). F-B11-05 stays open on the current base. With both votes, the joined gate drops the donor obligation and keeps the safety-start witness.

**F-A17-76 · limit · Implementation and execution.** The stopped guard calls ordinary start in `src/upms/restore_command.py`. The pause, status and accounted refusal still need implementation and command evidence. See `src/upms/restore.py` and `src/upms/committer.py`. BK-3 remains the direct witness for local-log proof when the loss control uses acknowledgment. No wishes.

## What I examined and what I did not

This is static evidence for the owner's text decision. Material findings from local text, hash, splice and source checks appear above. All 24 unconditional anchors and the conditional gate anchor matched once. The three input hashes, two lineage hashes and Amendment 11 hash matched. The checked D4, evidence and U4 joins gave the same text in both orders. I checked the affected owner records and Amendment 20's handoff of the error row. Reuse of earlier Sol wording limits independence on those passages.

No agents or product tests ran. I did not produce or verify realized product results. I used reported prior observations as context for the named challenges. The review covers the affected text, both vote orders and whether the named evidence can detect the faults. It leaves out raw run records, fault injection, restored data, actual accounting, interruption and outage rehearsals, timing, implementation acceptance and full review of the other proposals.

One ballot, Claude's draft 8. I compared two revisions in its lineage, drafts 7 and 8, using review 7 as the repair source and review 6 for the owner-page facts. I examined three compositions of draft 8: alone and with Amendment 11 draft 8 choice 1 in both orders. The brief fixed the ballot. Consistent clauses and observable checks were the criteria. No executable variants, edits to the ballot or selection after product results.

No consequential judgment depends on accepted D1 or D2. I checked D1 F-45 and F-46, D-209 and the local semantic history for absence, coverage, restrictive replay and the distinction between intact start and replay. D-209 is about unprocessed spans. D-84 and D-150 record the relevant recovery history. I found no further D1 tension in that slice. External and private records and branch history were outside reach.

**Subject SHA-256** · `UPMS_D4_0_85_Amendment_17_Draft_8_2026-12-26.md` · `8ff711b8f718a93ecfaac9272b46bce04cdcc141fa0d9cabdc3c054535f3cad1`
