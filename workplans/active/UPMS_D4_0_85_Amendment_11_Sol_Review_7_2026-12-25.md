# Amendment 11 draft 7 · Sol review 7 · 25 December 2026

**NO-PASS for owner ratification.** SSDP 7.2.1. Choice 1 changes the D3 recovery rule and carries the matching D4 and evidence text.

| Question | Verdict |
| --- | --- |
| 1. Prior findings and deviations | The changes reached the named places. F-A11-40 and -44 are carried, with the U4 gate open. F-A11-41 and -42 reached the rules and rows, but see F-A11-47 and -48. F-A11-43 reached T04, X12, BK-1 and W-42, but see F-A11-48 and -49. F-A11-45 reached the owner page with consequential cuts. F-A11-46 reached “Kept and shown” and the limits. |
| 2. Joined text and evidence | The core edits and owner-record wording set aside the donor search and its cases. The D4 text and test oracles still need the repairs below. The archive, later-log and reader setups are feasible at the contract level. |
| 3. For you | The three choices are recognizable. Choice 1 makes the fixed warning sound like the whole response. The shared correction and recovery-time bullets can give the owner the wrong expectations. |

## SERIOUS CHALLENGES

- **D3 and owner · F-A11-32 / F-B11-05.** D-223 Q2's search and recovery requirement remains ratified and gated today. Choice 1 explicitly withdraws it and binds the replacement rule with its D4 and evidence. The old explanatory tables can remain as the record of the earlier decision. D-220's old U4 finding remains historical evidence. Questions 1, 3, 4 and 5 retain their own activation gates.
- **D4 · SC-P36R-01.** In `restore_command.py`, `_guard_stopped` calls ordinary `Instance.start()` before writing the safety archive. That start can decide the entry that U4 needs left open. Keep draft 7's U4 gate. Passing a warning check over a running instance would leave this path unproved.

## Must

**F-A11-47 · Give established loss its own visible outcome.** D4 §14.4 step 3 records an independently established loss as missing, then gives the entitled reader one sentence, “cleaned text not recovered at restore”. The same paragraph excepts this reference from the general rendering rule. A reader could get that sentence for both cases, or the generic missing-reference projection could bypass the entitlement check. D-205 A3 distinguishes loss of every copy from a failure to recover in this restore.

> In Text 2, step 3, replace the sentences from “Keep not-recovered identities” through “Do not expose the raw list” with: “Keep not-recovered identities in the protected restore record, outside `missing_references`. Record independently established loss in `missing_references`. For either outcome disclose details or counts only when current entitlement to the replacement and each disclosed field is established. To such a reader render ‘cleaned text not recovered at restore ⟨id⟩’ for not recovered and ‘cleaned text missing since restore ⟨id⟩’ for established loss. Without that entitlement the reader gets the same response as without the gap. Do not expose the raw list of protected gaps.”

> In C-14.4-35 and W-42(c), add: “Witness both labels, separately. With each label require its exact entitled response and the same unauthorized text, fields, counts and status as the view without that gap. For established loss use a separate fixture with evidence that every copy was lost.”

**F-A11-48 · Make W-42(a) witness the whole first confirmation.** A₁'s snapshot and log are different boundaries. A₁ can be built at `archive.after_snapshot`, with the decision committed before the writer takes its log head. The other old archive needs a log without the decision for the conditional-warning mutant. The row checks identity and cut but omits creation time and leaving the original yes bound to a changed selection. Either fault can pass the row as written.

> In W-42(a), replace the sentences from “Restore A₁” through “live metadata for it”, with: “Restore A₁, a separate older archive whose own and applied logs contain no redaction, A₁ over a live instance, and A₂. For every run expected to serve, prove the applied log or acknowledge the unproven interval separately where allowed. At the first archive confirmation compare the exact fixed warning and the verified archive identity, cut and creation time. Observe archive lookup and reads used to prepare the offer. The command consults only the selected archive and no live-instance data for the offer. Exercise a changed selection or cut before loading. Show the newly validated offer and require a fresh confirmation before any of the actions gated by the first yes.”

**F-A11-49 · Witness a donor fetch even if the report stays correct.** W-42(b)'s future schedule supplies a still-needed R, so fetching R and suppressing its gap would fail. A mutant that installs R but still reports the expected gap can pass. Later removal can also erase the evidence of an earlier import. Test a committed R with no later removal. The second redaction can be made on the source that has R and replayed over the older cut using the two committed decisions.

> In W-42(b), after “Supply each named decision in the applied history”, add: “Start with a branch in which N → R is committed and R is still needed. The selected cut holds N and lacks R. Verify that a reachable A₂ holds R's verified record and bytes. Restore the selected cut with the committed redaction in the applied log. Require R absent from the restored records, the exact protected gap for R outside `missing_references`, and no read of A₂ to obtain R's record or text. Hold the required purge of N and show that service stays closed. Release it and verify that N is purged from the live stores before opening, and that N and its old derivations are refused. Check log proof and repair of known records under their own rules.”

**F-A11-50 · Tell the owner what choice 1 does after the warning.** “Recovery only warns you” loses the later report and the effect of a known removal. “Corrected notes are not brought across” can sound like the selected backup's own corrections will be dropped. The four-hour line has no start or finish and can read like the expected duration.

> In “For you”, replace choice 1 and its price with: “**1. Take back the rule about searching other backups (recommended).** Before you agree to use the file, UPMS warns that it may leave out cleaned notes. It cannot tell from that check which ones. If the list of changes used in the restore says your removal took effect, UPMS keeps the old words from being shown. If the cleaned note should still be there but could not be brought back, UPMS tells you afterwards if it can prove you may see that information. You can cancel and choose another whole backup. That file might be damaged or bring back the fault. The test changes. The new rule still needs code and testing.”

> In choice 3, use: “If the list of changes used for the restore leaves out your removal, there may be no notice about that note. You still get the existing warning if you are asked to go on without proof that the list is complete.”

> In “With every choice”, replace the time and correction bullets with: “After loss of a site protected by a second running copy, the target is four hours from loss of service until basic service is checked and working. It includes your waits and the cleanup, and can be missed.” “If the backup leaves out a correction, these choices give you no way to bring that correction in from another file while keeping your first restore.”

## Limits

**F-A11-51 · Witness setup and the change map.** The deviation table accounts for the core shorthand, headings, the removal of repeated clauses, the T04 cross-reference, the split U4 sentence and the C-14.4-35 cross-reference. Dropping the old count, list and timing controls fits the fixed warning. The void case and ordinary replay checks remain. For W-42, the build sequence after the snapshot, the A₂ whole restore, the physical base-backup branch and the other named reader mutants are feasible. The physical branch needs a proved later local or replica log. A paired readable view catches an unauthorized count, and a positive authorized reader catches refusal of everyone. The shortened owner wording loses the distinctions in F-A11-50. A wiped BK-1 host cannot prove the latest head from the archive alone. In U4, published but unavailable must leave loss unproved.

> In BK-1's applying case, add: “After wiping the instance, prove the applied head through a permitted witness or explicitly acknowledge the unproven interval before checking the restored state.” In U4 after the two branches, add: “Make the safety archive unavailable without establishing its destruction.”

**F-A11-52 · Proposal clash.** Amendment 14 draft 3 “Left open” retains a donor-dependent T04, X12 and U4. Amendment 17 draft 2 still says the donor rules await downstream texts. Its proposed proof/replacement prompt follows the first archive prompt. Draft 7 keeps the existing U4 gate and puts it on the stopped command path.

> If choice 1 is ratified and those proposals are taken up, replace their donor carry-forward with: “Under ratified Amendment 11 choice 1, T04, X12 and U4 use the selected recovery state and applied log. U4 still requires the stopped-instance safety-start witness. The first archive confirmation comes before any later proof or replacement confirmation.”

## What I examined and what remains unexamined

Material findings are above, including the local text, hash and source checks. No agents ran. The tools found all 27 Old spans once in their named files and matched 11 of 12 listed hashes. Draft 5 was unavailable for rehashing. I found no accepted replacement of these spans and no accepted W-42 or C-14.4-35 row. Reusing the prior review's wording limits independence on those passages.

This is evidence for a text decision. I read P36R3's reported U4 results for the stopped-start and donor gates, including its F-P36R3-01 tenant-owner versus scope-owner discrepancy in a contained scope. I did not adjudicate that discrepancy. I read the command, archive build, physical restore and redaction replay source to check case feasibility. I did not run product tests or mutants, verify raw P36R3 runs, restore real backups, measure recovery time or qualify code or deployment. Amendments 14 and 17 were read for overlap only.

One candidate was judged for ratification. Draft 6 and review 6 are the baseline for draft 7. I compared its three written choices and inspected six proposed mutant designs for whether the stated observations distinguish their faults. I ran no executable variants and chose no result on measured grounds.

For absence and disclosure I checked hash-bound D1 1.22 F-45/F-46 and the D-209 F-46.3 reading. I searched local workplans and semantic history by those anchors, W22 and its revision, W26, and the Amendment 4 reviews. Sol's F-A4-14/-21 on hidden coverage is addressed by D-214. D-209 settles the waiting-span reading behind Claude's SC-16C8C-01 and Sol's F-080-01. W22 also records the hidden-preview finding in P14 as answered in code by P24. Claude's F-W26-01 on deletion status versus markers remains with D1 and gives no rule for a restore gap. No consequential judgment depends on changing or interpreting a D2 method. I did not reach external issue registers, private deliberations or branch histories.

Subject SHA-256 `86c02d0bc578a6005c1e1b8f351c16fa99a8414a31b08a54d1d8969b3edf697f` · `UPMS_D4_0_85_Amendment_11_Draft_7_2026-12-25.md`
