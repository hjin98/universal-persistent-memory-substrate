# Amendment 17 draft 7 · Sol review 7 · SSDP 7.2.1

1. **Repairs and departures · Incomplete.** F-A17-55 to -62 all reached the named places. The §18 row and the limits carry over. The U4, evidence and owner-page departures need the corrections below.
2. **Fit with the surrounding text · Needs repair.** The affected anchors apply in either vote order. The joined U4 still asks for a held scope the new stopped-start fixture no longer supplies. The evidence and one containment sentence also need repair on the current base.
3. **Owner page · Needs repair.** The two tests, the separate decision to accept a gap, the conditional continuation and the cost survive F-A17-60. The page promises an explanation that the rule lets the program omit.

**NO-PASS for owner ratification.** Base is D4 0.85 and evidence 1.89 through D-225. D-223's core rules are inactive.

## SERIOUS CHALLENGE

**D4 and evidence · SC-P36R-01 and F-B29-01.** The ordinary admitted start can decide the extra operation before publishing the safety archive. The joined unknown-witness run then has no held scope of its own to probe. A replay that waits for purge but skips an unfinished barrier can also still pass the new pause witness. Repair the fixtures and containment rule before closing either challenge or counting command evidence.

## Must

**F-A17-63 · must · Give the joined unknown-witness run its own held scope.** Amendment 11 Text 3 requires continued refusal in an unresolved scope after separate acknowledgment. Draft 7 makes the safety start decide the only extra operation named for that purpose. The separate store-loss control cannot supply an observation in the replacement run. Leave the two safety-copy runs and the loss control distinct. Dropping “that one among them” is right.

> In Amendment 17's U4 edits, replace the retained sentence “Once more, answer "unknown".” with “In a separate stopped-instance replacement run, answer 'unknown' and withhold all other proof of the latest position. Include an operation in its own scope that an earlier restore had already left unresolved. Carry its authentic operation entry and earlier restore hold in the applied log, with no outcome row at the selected cut and no decision. It is distinct from the ordinary pending operation that the safety start decides.” Keep the U4 expected results in force for this run, including the existing separate acknowledgment and scope checks when Amendment 11 choice 1 applies.

> At the end of U4, use `> - **U5, refused inputs.**` as the insertion anchor, including its quote prefix. Put the separate loss control in a quoted continuation paragraph of U4, beginning `>   **Separate loss control.**`, then retain the original quoted U5 line. The literal line break in draft 7 otherwise leaves U5 outside the quote.

**F-A17-64 · must · Cover final checks and keep containment for established failures.** The pause says “During replay”. Amendment 11 puts redaction-gap classification after replay, still in step 3. If the required replacement check stalls there, §18 calls it a blocked step 3 check but the new pause can be read as already over. Also, “established to be inapplicable” can mean the entry does not apply at all. An authentic, applicable entry that definitively cannot be applied still owes scope containment.

> At the start of D4 §14.4 step 3, replace the first sentence under “A blocked check” with “While carrying out this restore's step 3, pause at a required check whose result cannot yet be established because a read or write is blocked. This includes required checks at the final classification, purge and barrier gates before step 4. A later `restore resolve --reissue` follows its own rule below.”

> In the last paragraph of D4 §14.4 step 3, use “An entry that authenticates but is proved unable to be applied for a reason independent of any blocked check keeps its scope closed.” In evidence C-14.4-14 use “An entry that authenticates but is proved unable to be applied for a reason independent of any blocked check keeps its scope closed. For the distinct blocked-check case see C-18-27a”.

**F-A17-65 · must · Separate the damaged-row X17 run from refusal of a corrupt log.** The new stimulus follows the corrupt-log case as an unnumbered instruction. The retained oracle still assigns outcomes to only three cases. Putting damage in the corrupt-log run can produce global refusal before the row is reached.

> In X17's stimulus, after “a mid-chain entry with a corrupt authentication code” add “; in a fourth, separate run, verify the operation and its scope and establish that its outcome row is present, then damage only that row”. At the end of the oracle add “. The fourth run contains the scope as `restore_unresolved`, records no new historical outcome for that operation, and keeps the scope closed until resolved”. In the mutant column add “; treating the damaged row as absent”. Keep V-61's new distinction between damage and a temporary block.

**F-A17-66 · must · Make W-68 detect a skipped barrier and a repeated uncertain write.** C-18-27a promises a barrier gate, but W-68 only holds a purge. W-68 also names no broken variant as required by evidence §1, principle 4. An end-state comparison alone can miss a second write attempt that the storage layer absorbs.

> In W-68 after the purge stimulus add “In a separate run, complete the required purge and block establishment of a required barrier. Verify that neither the completed restore record nor serving is allowed until that barrier is established.” After the append-with-lost-reply stimulus add “Observe attempted decision writes as well as durable entries. Require verification of the first write before any advance past it, and no second attempt to write a decision already proved durable.” At the end add “Mutants: treat a blocked check as absence, retry an already durable decision after a lost reply, or open with a required barrier unfinished.”

**F-A17-67 · must · Say what the person can actually learn and do.** Section 18 allows the program to omit the cause. “Trying an unfinished change” also leaves the reader to infer who starts it and what must be reopened.

> In “For you” replace the first two Yes bullets with “**A check stalls while your notes are being put back.** Today a stalled check can be treated as damage or loss. After a yes, the program tells you the restore is paused. It can name the cause when it knows it. You cannot use the restored memory while it waits. A stalled check alone does not make a note lost or a request failed. Once the check works, the same restore can continue if its progress can be verified.” and “**If you ask to try an unfinished edit again after the restore.** If the program temporarily cannot open the saved edited text, it does not count that text as lost. The affected area keeps its existing restrictions.”

## Limits

**F-A17-68 · limit · Remaining joins and carry-forward.** The §5.4 qualification, proof or acknowledgment before BK-10(c) replay, separate reissue placement, proof of absence before either redaction classification, V-61's new mutant, the headings and the return to the replay branches fit their neighbors. Amendment 11's independent loss proof remains a separate requirement. The second vote applies the hash-bound gate replacement in either order. If choice 1 goes first, its original safety-only-start gate remains open until the second vote. It cannot count as a witness under the ordinary start rule. If Amendment 17 goes first, the donor question stays open under Amendment 6 T04, X12 and U4. See F-B11-05 and D-220.

**F-A17-69 · limit · Inherited and code gaps.** F-A17-61 and -62 are carried forward. For interruption, replacement and unfinished dispositions see §§14.4–14.7, Amendment 9 A8 and the two design notes named in draft 7. The current guard calls ordinary start in `src/upms/restore_command.py`. The exact pause, status fields and accounted refusal still require implementation evidence in `src/upms/restore.py` and `src/upms/committer.py`. BK-3 still owns the direct witness for local-log proof when BK-10(c) uses acknowledgment. No wishes.

## What I examined and what I did not

This report is static evidence for the owner's text decision. Material findings from local reads, the supplied diff, hashes, literal splices and the source spot checks are above. All 21 draft 7 Old anchors matched once, including the conditional gate. The three input, two lineage and Amendment 11 hashes matched. The touched D4 and evidence passages and U4 spliced identically in both orders. I checked their controlling passages and the related Amendment 20 draft 5 handoff of the error row. Reusing review 6's wording limits independence on those passages.

No agents or product tests ran. I produced and reviewed no realized product results. The evidence here covers wording, authority, adjacent clauses and whether the specified cases could distinguish the claimed behavior. It does not cover raw run records, restored data, control execution, fault injection, end-to-end accounting, real backups, recovery time, or implementation acceptance. I did not reopen the other proposals or inspect Amendment 11 outside its relevant joins and recorded review.

One ballot, Claude's draft 7, with draft 6 as the comparison and review 6 as the repair source. I examined three composition cases for draft 7. I read it on its own and joined with Amendment 11 draft 8 choice 1 in each vote order. Both orders gave the same splice. The ballot came from the brief. I checked the joins for consistent rules and observable evidence. No executable variants, result-driven selection or candidate edits.

The verdict relies on D4, recovery architecture and evidence. No consequential judgment depends on D1 or D2. As a bounded cross-check, I read D1 1.22 F-45 and F-46 and searched D-209, D-225, the local semantic history and the two relevant Sol review records for absence, coverage and restrictive replay. D-209's reading concerns unprocessed spans. D-65 and D-84 record disclosed gaps and restrictive replay, and D-150 distinguishes intact start from earlier-cut replay. The two subject challenges and F-B11-05 are recorded. I found no further material D1 tension in those passages. External issues, private records and branch history were outside reach.

**Subject SHA-256** · `UPMS_D4_0_85_Amendment_17_Draft_7_2026-12-26.md` · `d5a4bb8713dca0b5351ceae887b343d3f182e610d025a52702292abbd6effdfc`
