# Amendment 20 draft 1 · Sol review · 25 December 2026

**NO-PASS for owner ratification.** SSDP 7.2.1, D4 and evidence review of Claude's draft. The basis is D4 0.85 and evidence 1.89 through D-225, with D-223 dormant. The earlier Sol review supplied part of Text 1, limiting independence on that wording.

| Question | Judgment |
| --- | --- |
| 1. Five corrections | **1:** Missing history is real. Keep the time duty where the facts are known, and tighten W-53/W-54. **2:** The display gap is real. W-79 and the page need to state the cost of a stale list. **3:** The new reason is warranted. W-80 must preserve refusal accounting and test a newly available vector. **4:** The hint is wrong for traditional Chinese. The fixed hint is minimal, and W-56/W-58 cover it. **5:** The missing code is real. The row and W-81 are too broad. |
| 2. P33R and clocks | Text 1 adopts the P33R rule in substance. W-53 exercises a false exact age, a vanished paused job and a gap in poll history. W-54 exercises a false zero after restart. W-53 still admits false uncertainty, and W-54 leaves the first report's coverage undefined. Clock steps can remain a stated limit of the claim and witness. |
| 3. Old text and surviving rules | All 12 Old fragments match once in their named owner-bound files and are current at their targets. Surviving collisions and precedence are listed in F-A20-03 to -05. D4 §10.5 and evidence C-10.5-10 still measure the oldest span counted by search from its commit. §20 measures a different thing. Core §§9.2, 9.5 and 17.2 permit the proposed owner display alongside ordinary coverage. |
| 4. One vote | Give Text 2 its own choice. Five minutes is the default between checks. An I/O stall can keep the list stale indefinitely, even while status answers. The remaining price of Text 1 is more explicit uncertainty. |
| 5. Restore waiting for the log | If proof has failed and acknowledgment is outstanding, both surfaces owe `restore_unproven{restore_id, interval}`. If the position was proven or the warning accepted and replay is now blocked, `restore_incomplete` is the right status and `restore_unproven` gives the wrong reason. Text 5 should draw that boundary. The policy for resuming or abandoning a blocked replay belongs in separate restore work. |
| 6. Left out | Leave F-P36R3-01 with the code owner, and same-day backup retries and offer re-delivery coverage for separate decisions. The latter still owes an honest limitation when it matters. See F-A20-07. |
| 7. Owner page | The five examples are readable. The page understates the stale-list price, calls an offer refusal a failed save, and hides the difference between an unfinished restore and a busy instance. See F-A20-02 and -06. |

**Severability.** The five edits have disjoint targets. Texts 1–4 can go without Text 5 after their own musts close. Dropping Text 5 alone would leave this draft blocked. Text 4 is ready on its own.

## SERIOUS CHALLENGE

**SC-A20-01 · must · D4 §20 and evidence W-53/W-54, carried from P33R.** Amendment 10 requires exact observations that the retained records cannot always supply. A restart can erase the observation of a worker's last poll and of a lease exit. A later recorded rebuild can also mask an older lost part. Two histories can then look identical to the service and require different exact answers. The D4 repair is to keep paused work visible and report exact values where supported, bounds where supported, and unknown otherwise. Text 1 takes that approach. Close F-A20-01 before treating it as the answer to the challenge.

## Must

**F-A20-01 · Text 1, §20 and W-53/W-54.** A service that labels every supported age "at least" can pass W-53's final oracle. The rule on polling can also be read to mark silence forever after a restart, even after a worker has been seen asking. W-54 needs to say what the first empty report covers and which reason belongs to a partial count. A correct bound with an older unknown cause must retain the largest supported age.

Replace the last two sentences of §20's *Age* with the following.
> Give the exact oldest age when all outstanding ages of that kind are established. Otherwise give the greatest established age or lower bound as a lower bound, or say unknown if neither exists.

Use this wording for *Last asking*.
> Use the last observed request for that kind if there is no gap after it. If it is certain no worker has ever asked, use when its first work became outstanding. Show a known silence from 60 s on. If a gap prevents knowing the last request, give only uninterrupted observed silence of at least 60 s as a lower bound, or say unknown. A new observed request ends this uncertainty.

Replace the first sentence of *Ends* with the following. Delete the detached phrase “with the last reason (`null` at zero),” from the §20 list and keep one comma before `coverage statistics`.
> For each kind, count lease ends in the reported portion of the preceding 300 s and give the last reported reason, or null if no end was reported. A report must establish the interval it covers. An empty report alone does not establish coverage of earlier time.

Use the first block below for W-53 **Pass**. Add the second block to W-54 **A gap**.

> In status data and text, require exact ages when supported and the greatest supported lower bound when an older age is unknown. Fail an unmarked value for an unrecorded cause even if it happens to equal the reference age. At 59 s of known silence require no silence line; at 60 s require it. After the restart case observe a new request, and 60 s later require an exact 60 s for that kind alone. Fail a mutant that marks every known age as a bound.

> Make the first empty report cover a nonempty interval after restart. Require the partial mark in data and text. Also replace only the worker while keeping earlier reports. Retain the observed ends and mark any interval the reports do not cover.

**F-A20-02 · Text 2, §8.2 and W-79.** P42's sweep can stop at a hanging read before it checks the list. "A few minutes old" is therefore misleading. W-79's last-look equality also fails a correct immediate kit repair between looks. A read that returns wrong bytes cannot establish recovery. The cached display must preserve §8.2's repair eligibility and present loss as a past observation.

Use the first block below for the added §8.2 text and the second for W-79's list checks.
> For the owner, status labels the repair list as last checked and shows it without opening payloads. Recheck in the background at an initial interval of five minutes. A stalled check can leave the list stale until a check completes. Remove a listed payload after verified repair or a recheck that reads the recorded bytes. Only still-eligible entries may be repaired.

> Compare status to the harness's last successful observations, updated immediately for verified kit repairs. Hold a recheck beyond five minutes and require status to answer with the cached list without opening a payload for it. A read of the wrong bytes must leave the item listed. Release the held check and verify the updated list. Check the reported limit alongside the hanging-read counts. Hold one deferred read before its wait expires and require it to count only after the service gives up waiting.

**F-A20-03 · Text 3, §18 and W-80.** An absent vector was never among the vectors actually compared. The present wording can miss that case, including the named key, although W-80 requires it. A literal "no log entry" can also reject or suppress the agent refusal's required size-only accounting (D4 §§10.10, 13.1, evidence C-13.1-7/8). D-225 Text S preserves release rules and allows content-free attempt accounting. The safeguard belongs to first offers under §12.1 item 1, with retry bounds and the authorized comparison set.

Use this wording for the sentences added to §18.
> For a new key offer (§12.1 item 1), prepare the comparison again if, at commit, an eligible candidate or the named key has a usable stored label-vector version the attempt did not compare, including a vector that was absent at preparation. If this happens on every attempt within the finite retry limit, return processing_deferred with reason comparison_changed. Commit no offer, terminal request binding or result, offer release, or recovery-log operation for the attempt. The same request ID and logical arguments may be sent again under §6.2. Apply the normal rules for sending and accounting for the refusal (§§10.10, 13.1).

Use this wording for the W-80 repeated-change case.
> On separate copies exhaust the bounded retries by publishing or replacing a readable candidate's usable vector, and then the named key's, between each preparation and its commit check. Verify the refusals create no offer, terminal request binding or result, offer release, or recovery-log operation. Through an agent session require the normal size-only entry before sending the refusal. Keep the same-request retry and hidden-only control.

**F-A20-04 · Text 5, error precedence and evidence.** "A check stopped" can swallow the specific archive errors in §§14.4 step 1 and 18, and the amended `schema_unsupported` and `fenced` rules (D-219 §5.4/§18 and X10 U6). It also covers the still-unproven branch of §§14.4 step 2 and 18, BK-3 and D-214 point 2. W-81's generic second start conflicts on its face with T10(e), C-6.1-1 and C-18-7. T10(e)'s actual fixture uses a distinct endpoint and a successor generation. W-81 must hold the same endpoint and leave the existing writer live. Core §§9.1, 12.4, 12.7 and 13 preserve fencing and closed-before-replay. A contained scope after opening still follows §14.6.

Use this wording for Text 5's added error meaning.
> Use this code when unfinished load or replay prevents service, or a restore stops at a check with no more specific refusal. A request arriving while a live instance is quiesced for replacement receives reason replacing_instance. A start, init or ordinary restore blocked by another process holding the required endpoint lock receives reason instance_running. A stale or fenced process still returns fenced. If the latest position cannot be proven and the owner has not acknowledged the unproven interval, report restore_unproven under §14.4 step 2. Once proof or acknowledgment exists, an unfinished replay still prevents service under §14.4 step 3.

Use this wording for the W-81 second-start and restore-state cases.
> With a live writer holding the same endpoint lock, try a second upmsd, init and an ordinary restore separately. Each refuses with restore_incomplete and reason instance_running. The original writer still serves and commits. Keep the distinct-endpoint stale-generation witness in T10(e). On one restore, fail proof and leave acknowledgment outstanding. Require restore_unproven with the same identity and interval on status and a refused memory request. On separate copies block replay after proof and after acknowledgment. Require restore_incomplete in status and on refused memory requests, and verify that no memory is served.

In T10(e), make its existing setup explicit in the stimulus. Keep its expected outcome.
> (e) with a stale first writer, let a second upmsd take the next committer generation through a distinct endpoint for the same tenant and database, then let the first attempt a commit;

**F-A20-05 · Text 5, public fields and mapping.** The proposed closed field list omits the `recovery` diagnosis and `sqlstate` that the CLI already renders. The separate status object carries `state`. W-81's path-marker check would pass if every useful diagnosis were stripped. Preserve safe diagnostics and place the new duty in Appendix B, whose inventory covers each normative clause.

In the §18 row use the following code and append the field rule. In W-81 add the next assertion. Add the final row after C-18-36 and update the inventory counts.
> restore_incomplete{restore_id?, step?, reason?, cause?, recovery?, sqlstate?}. Use registered values for step, reason, cause and recovery. If present, sqlstate is the five-character PostgreSQL code. Status for an unfinished restore gives its identity and state. No raw error message, path or payload is emitted.

> Hold a known failing check and a known PostgreSQL startup diagnostic. Assert the expected step and reason, the allowed recovery diagnosis or SQLSTATE when available, and no marker in any emitted field or line.

> | C-18-37 | Unfinished restore, replacement admission and endpoint contention give the specified typed refusal and safe fields | W-81 | covered | Designed witness for Amendment 20 |

**F-A20-06 · Owner page.** Replace rows 2, 3 and 5 and the common Yes/No lines with the following, in order.
> 2. Texts to repair. Status lists notes whose text failed its last check. A note can stay on the list after it comes back. Checks normally run every five minutes. A stuck disk can keep the list old until a check finishes. Status also counts unfinished text reads that the language detector stopped waiting for.
> 3. A refused comparison. Before saving an obligation or decision, the agent asks for similar keys. If their comparison keeps changing, it gets a refusal and can try again. No offer, obligation or decision is saved by the refused attempt.
> 5. Restore and startup messages. A message says when a restore is unfinished or the instance is busy. If the restore cannot prove what was saved most recently, status shows what might be missing. The owner must acknowledge that warning before the restored instance can open under restrictions.
> Yes to 1, 3, 4 and 5 as revised? Waiting work can show “at least” or “unknown,” and earlier worker exits can show as only partly counted. A clock change can still affect the ages. No or blank leaves the current rules in force.
> Separately, yes to 2? You get a repair list without waiting for its text checks. The list can be stale for as long as a check is stuck. No or blank leaves the current startup repair list rule and leaves the display and recheck policy open.

## Limits

**F-A20-07 · Omitted work.** F-P36R3-01 is a mismatch in `authz.containment`, observed in a service-owned test scope. Core §12.7 and D4 §14.6 already choose the tenant owner. A failed backup is a separate protection and resource decision. D4 §14.5, core §12.7 and BK-7 cover a run missed while down and require honest backup status. The missing-vector warning on repeat is separate from W-80's before-commit race. P42 and the P37R3 Sol review give reason to keep it open under D1 F-46.1/.2. Keeping a list of candidates is only one design. Replace “Until then both stay as they are” on the owner page and the last sentence under the scope-owner item.
> Those two questions remain open. The current failed-backup warning stays visible. A repeat of an offer can still leave out a warning that some labels could not be compared. A later rule must show a material limit without revealing hidden records.

> The code must use the tenant-owner rule. The mismatch has been shown in a service-owned test scope, and reach through the supported single-owner slice has not been shown.

**F-A20-08 · Clock and display boundaries.** F-B37-04 remains open for actual clock steps. W-53's reversed timestamp-order case can still catch taking the first position instead of the oldest known time. Core §9.5's scheduling duty and §10.5's search-age duty are independent of the owner work lines. Add this at the end of §20's work rules.
> These work lines describe owner status. Their ages assume a stable clock across the times used. A clock step can make the displayed subtraction wrong. The rules do not change dispatch or search coverage.

## What was examined and what was outside this review

- The findings above include the material results of the file, hash, text and source checks. No agents took part. All named subject inputs and lineage hashes matched. I read the governing owner records, targeted D4, evidence and core clauses, the P33R Sol review and the P42, P43 and P36R3 reports. The P33 Claude review was available in a sibling snapshot and matched its listed hash.
- This is ratification review evidence. I reviewed prior reported development observations for material effects on truth, authorization, restore safety and witness discrimination. I generated no product results and ran no product tests. Raw run logs, injected faults, a live restore, replica behavior, production load and implementation acceptance were outside the review.
- One candidate text was evaluated against the accepted baseline. No product, test or analysis variants ran, no candidate was selected from competing drafts, and the quoted repairs are proposals for a successor.
- D1/D2 check for coverage and the hint. I searched D1 1.22 F-46/F-49 and §11, D-209's waiting-span reading, D2 1.18 §§3 and 9.4 under D-208, W22 r2, W26, semantic history and the relevant piece reviews and owner dispositions. Claude/Sol's SC-16C8C-01/F-080-01 is settled for authorized waiting-span counts by D-209, and Sol's hidden-coverage F-A4-14 by D-214. Claude's F-W26-01 remains open on deletion markers, outside these edits. Sol's F-B33-07 and P42's repeat-offer observation leave the warning gap above. D2's independent-reference and legal-pruning requirements remain applicable to W-56. External issues, private deliberations and the complete predecessor objection trail were outside reach.

Subject SHA-256 (`UPMS_D4_0_85_Amendment_20_Draft_1_2026-12-25.md`)  
`43c0636b2e36626cb0ea561ee1b36a249ad3b1a99c16b5cc279dfc7ad81d4f2c`
