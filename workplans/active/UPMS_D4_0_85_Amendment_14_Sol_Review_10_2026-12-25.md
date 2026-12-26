# Amendment 14, draft 10 · Sol review 10 · SSDP 7.2.1

1. **Split.** The row split follows review 9. All 49 archive and copy replacement rows left. The disable, restore and retry rows, bulk cancellation and live-order runs stayed. The §14.2 replacement is exact. W-66 retains a copy check whose expected result needs to be stated.
2. **Standalone.** Yes for applying the rules through D-225. The explanation overstates what today's archive failure and upgrade paths guarantee. Copy accounting remains in force when a deletion passes an open entry.
3. **Changed and retained text.** One clash. The archive explanation reads as a universal rule even though retained §14.5 expressly allows a reserve refusal with no record change. The new §14.2 sentence fits §§12.6 and 14.5. The rules on live decisions, restart and replay fit at the split.
4. **Owner page.** No. It blurs which outage allows a deletion to pass earlier work and drops conditions for a safe repeat. The two choices need those facts in plain words.

**Owner ratification · NO-PASS.**

## SERIOUS CHALLENGE

**D4 and evidence.** The shortened vote can be read as allowing a deletion to pass work stalled by the second machine, though §14.2 grants the exception for a key-service block after the required earlier log positions are durable. The candidate also presents a narrow upgrade-source check as a guarantee for old clear receipts. Resolve these claims at D4 before putting the split text to the owner.

## Must

**F-A14J-01 · must · State what the owner is voting to allow.** In “For you”, “that service” follows both the service that unlocks texts and a copy on the second machine. An outage of a required copy can prevent the proof that lets the deletion go first. The retry paragraph now implies that the number alone identifies a repeat. D-225 Text S requires the same logical arguments and authorized identity, and §14.7 replaces credentials at restore. An owner can otherwise retry the wrong request or mistake a refused old credential for a lost request.

> Replace “One vote on future behavior” and its paragraph with “**One vote on future behavior.** If the service that unlocks your texts stops answering, or the program cannot reach a required copy on the second machine, should the program say which step is blocked and what it can verify and tell you, whenever it can save the required record of the reply? A yes also lets a deletion go ahead while the service that unlocks your texts is holding up an unrelated change. All earlier entries in the list of changes must already be safely saved on the required copies, and the deletion must pass its own checks. The second machine can hold copies of your data and the list of changes.”
>
> Under “Yes”, keep the first sentence and add “A correction can also block access to the old text before you get a reply.” Replace the retry paragraph with “To repeat a request, use the same request number, the same details and the same authorized account or session. Use replacement credentials if a restore replaced them. The repeat may wait. A saved answer may be temporarily unreadable, or only a short record of the answer may survive a restore. If a restore loses both an unlogged change and its saved request number, the repeat can act as new.”

**F-A14J-02 · must · State the existing archive and receipt boundaries accurately.** The archive bullet's “every … failure” reads as requiring a sealed result even for the disk-reserve refusal, where §14.5 and C-14.5-8 say no record changes. Its “cannot get its sealed result” can also mean that a result exists but cannot be opened, though the retained §14.2 allows a decision from sufficient durable facts. The old-plaintext bullet says upgrade refuses the old receipts as a class. `upgrade_source.py` checks for sealed results in the selected local archive's publication suffix, specifically `staged`, `verified` and `current`. The check leaves earlier clear rows outside its scope. `committer.py` can keep clear fields for committed archive transitions beyond those three, and for a deletion barrier. D-219 §2 and Amendment 8 §5.4 point 3 and U5 give no general rule to convert or admit the four old receipts. Ordinary content-free log and restore receipts still follow §§14.1 and 14.4 and D-225 Text S.

> In “Why no result needs an exception to sealing”, replace the Archive copies bullet with “**Archive copies.** Archive operations keep the current rules in §§6.2, 14.2 and 14.5. A recorded archive transition still requires a sealed operation result. The deletion marker gives archives no sealing exception. An already recorded result need not be opened to finish a decision when §14.2's durability and outcome checks are met. For a refusal at the disk reserve, §14.5 specifies no record change.”
>
> Replace the old-receipts bullet with “**Earlier clear result rows.** This amendment gives them no new acceptance or conversion rule. The current upgrade-source check refuses an unsealed result in the selected archive's publication suffix. The ordinary content-free receipts in §§14.1 and 14.4 keep their existing meanings and follow the applicable reply and retry rules.”
>
> In “For you”, replace the first two sentences under “Not part of this vote” with “Today's rules still say when a backup counts and when copies keep a deletion unfinished. This vote adds no way to record a failed backup when its answer cannot be saved. Any change to those backup rules needs a separate vote.”

**F-A14J-03 · must · Give the retained copy check a pass condition.** W-66 Order keeps “Keep copy accounting conservative” after its archive case left. Both retained unrelated-entry runs can use an instance with no archive holding the target. They can pass while a deletion taking the new path skips its ordinary copy listing or reports completion too early. The test can use a copy already recorded under today's rules. It needs no proposed staging, publication or retention behavior.

> In W-66 Order, replace “Keep copy accounting conservative” with “In one of the unrelated-entry runs, start with a recorded archive that holds the deletion target. While the earlier entry is still blocked, verify that the barrier takes effect once and the archive remains listed under §§12.6 and 14.5. After the live surfaces are cleared, require neither `managed_complete` nor `complete` while that archive has no recorded exit basis.”

## Limits

**F-A14J-04 · limit · An open archive entry can hold cleanup or completion.** The retained rule orders the live barrier after its own prerequisites. The archive pin can still delay purge or key destruction, and an open unresolved-copy record after restore can still delay completion. An open ordinary archive decision and a restore's unresolved-copy record are different records. The moved W-66 archive run leaves no dedicated open-archive fault test here. BK-1 and BK-5 still check the pin and ordinary copy accounting. The known gap in preserving evidence of earlier possible writes after cleanup is outside this vote (§§12.6 and 14.5, review 9 F-A14I-01, `deletion.py` `_archives_written`).

> In “Why no result needs an exception to sealing”, replace the open-archive bullet with “**A deletion that meets an open archive entry.** Apply §14.2 to the live barrier. Keep the existing archive pin, copy listing and completion rules in §§12.6, 14.5 and 15. In particular, a pin can still delay purge or key destruction and a dependent unresolved-copy record from a restore can still prevent completion. W-66 checks live ordering with earlier grants and cancellations. BK-1 and BK-5 retain their archive checks.”

**F-A14J-05 · limit · Today's failure-record gap stays open.** D4 §14.5 gives the reserve refusal and its no-record outcome, and separately calls for logging archive failures and recording a shutdown failure. BK-2, BK-7 and C-14.5-8 reflect those requirements. No accepted clause here supplies an independent attempt record for a failed attempt whose required result cannot be sealed. The split need not invent one.

> In Limits, after “Backups are outside this text”, add “The disk-reserve refusal and the recorded shutdown failure still follow §14.5 and BK-2 and BK-7. Today's text supplies no independent attempt record for a failure whose required result cannot be sealed.”

## What I examined and what I did not

I prepared static evidence for owner ratification. I checked all 47 supplied diff hunks against both drafts, matched the 80 surviving small-place anchors and five input hashes, and read the affected clauses and test expectations through D-225. I inspected the cited receipt and copy-accounting code paths. The findings above include the material tool findings. No agents contributed. This also checks some wording inherited from the earlier Sol review, so it provides limited independence for those words.

I produced, ran and reviewed no realized product results. The evidence covers the split and the changed test expectations. It excludes actual replies, outages, deadlines, restart, restore, backup and deletion behavior, old on-disk receipt instances and product conformance. I did not review Amendment 19 or reopen the nine earlier reviews of untouched clauses. I ran no product tests.

I compared three text states: the accepted baseline through D-225, Claude's draft 9 and its successor draft 10. Draft 10 was the fixed subject. The criteria were fidelity to review 9's split and correctness against the surviving rules. There was no edited candidate or executed product variant.

No consequential judgment here relies on accepted D1 or D2 authority. I used D4, evidence and the relevant D3 rules for the changed boundary. I made no fresh D1 or D2 tension search. Private and external records were outside this review.

Subject `UPMS_D4_0_85_Amendment_14_Draft_10_2026-12-25.md` · SHA-256 `19a9a09a36072db4387d4a46b0bff9a515dc7098bd9d8d05f85b6a879eba4aa4`
