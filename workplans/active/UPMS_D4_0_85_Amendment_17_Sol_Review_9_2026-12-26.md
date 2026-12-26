# Amendment 17 draft 9 · Sol review 9 · SSDP 7.2.1

1. **Repairs and departures confirmed.** F-A17-70 reached X17 and V-61. Replay must distinguish a damaged row from an absent one. F-A17-71 to -73 reached W-68. It checks verification before a retry or advance, accepts an omitted cause, and checks the exact protected replacement list with Amendment 11 choice 1. F-A17-74 reached the first owner bullet. F-A17-75 and -76 reached Limits. The departure table accurately describes the wording, placement and evidence changes.
2. **The joined text fits in both vote orders.** The 24 unconditional anchors and the conditional gate anchor each matched once where applied. The two joined orders give the same wording. Step 3 covers final classification, purge and barriers. The reissue addition leaves the permanent-loss passage intact. With choice 1, proved absence and independently established loss remain separate. U4 keeps the two safety-copy branches, a separate unknown-proof branch with its own held scope, and a separate store-loss control. The gate takes effect on the second vote.
3. **The owner page is decision-ready.** It keeps F-A17-60, -67 and -74. It says when the pause applies, what the person can learn and use, and when the same restore can continue. It explains the effect on a requested edit retry and the affected area's restrictions. It distinguishes the two tests, the separate decision to accept a gap and its risks, the work still needed, the unmeasured wait, and what a blank vote does. It can be read on its own.

**PASS for owner ratification.** The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13 through D-225. D-223's core rules are inactive on that base.

## SERIOUS CHALLENGE

No new serious challenge. Draft 9 supplies the text answer to SC-P36R-01 and F-B29-01. The owner decision and command evidence are still due. F-B11-05 stays open on the current base under D-220 and D-225. With both votes, the joined gate removes the donor obligation and still requires the stopped-instance witness.

## Findings

No musts or wishes. The following are the material limits from the text, splice, hash and source checks.

**F-A17-77 · limit · Damaged-row wording.** In §14.4 step 3, “whose outcome conflicts with a decision entry or is damaged” can put the damage on the outcome. X17 and V-61 make the row itself the unit of the check and distinguish it from absence. To make the sentence equally clear, in the **New** cell for that splice replace “conflicts with a decision entry or is damaged contains the scope. If the row is proved absent, its outcome” with “conflicts with a decision entry contains the scope. A damaged row also contains the scope. If the row is proved absent, its outcome”.

**F-A17-78 · limit · Local-log proof.** BK-10(c) can use acknowledgment in the store-loss control. That run still tests the lost-store history. BK-3 supplies direct evidence for local-log proof. To make the coverage pointer exact, in evidence C-14.4-29 replace the case cell with “BK-3 (i), (iv), (v), (viii); BK-10 (c) only when local-log proof is used”.

**F-A17-79 · limit · Earlier recovery gaps.** The conflicting-decision clause remains in the branch for an entry with no decision. For a prior restore hold, the explicit rule is §14.2(d), witnessed by BK-10(h). Interruption, lasting blockage, replacement order and incomplete dispositions remain with §§14.4–14.7, Amendment 9 A8, `scratch/DESIGN_NOTE_ORDER_OF_REPLACEMENT.md` and `scratch/DESIGN_NOTE_UNFINISHED_REQUESTS.md`. Draft 9's Limits already record these boundaries.

**F-A17-80 · limit · Implementation and command evidence.** The stopped-instance guard calls ordinary start in `src/upms/restore_command.py`. The exact pause, status and accounted refusal still need implementation evidence. See `src/upms/restore.py` and `src/upms/committer.py`. C-18-27a stays open until W-68 runs, and the U4 command cases still have to run.

## What I examined and what I did not

This is static evidence for the owner's text decision. I examined the affected clauses, their neighbors, the relevant owner records, the Draft 8 to 9 changes, the two vote orders and the brief source paths above. Local checks confirmed the three input hashes, both lineage hashes and the Amendment 11 hash. No agents or product tests ran. I produced or reviewed no realized product results. Raw run records, fault injection, restored state, live authentication and accounting, interruption and outage behavior, timing, and implementation acceptance were outside the check. I used the other proposals only for the specified joins and the error-row handoff to Amendment 17.

One ballot, Claude's Draft 9, fixed by the brief. I compared two lineage revisions, Drafts 8 and 9, against Review 8 and checked the owner facts in Reviews 6 to 8. I examined three text compositions of Draft 9: alone and with Amendment 11 draft 8 choice 1 in each order. The criteria were matching anchors, consistent rules and distinguishable test results. No executable variants or candidate edits followed the checks. Reuse of Sol's wording limits independence on those passages.

No consequential judgment relies on accepted D1 or D2. I checked D1 F-45 and F-46, the D-209 reading and `history/SEMANTIC_EVOLUTION.md` for absence, coverage and recovery tensions. D-209 concerns unprocessed spans. D-84 and D-150 identify the recovery history, including the distinction between intact start and replay. I found no further tension in that slice. Branch history, private records and external records were outside reach.

**Subject SHA-256** · `UPMS_D4_0_85_Amendment_17_Draft_9_2026-12-26.md` · `17f8472a305f338c87581ad11d854a18ad0697aaaeb3d949309a5e06495d6d71`
