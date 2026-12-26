# Amendment 14, draft 4 · Sol review 4 · SSDP 7.2.1

1. **Review 3 closure · Incomplete.** Most wording arrived. Three evidence cuts are misplaced or impossible as written. The change map overstates closure.
2. **Joined text · Inconsistent.** Text S's first-result rule and narrow marker exception fit. Cancellation, backup retention, and the reply and evidence rules still need repair.
3. **Three open points · Limits of the contract.** The attempt record's location is delegated. A missing scope key and a start during an outage remain outside the new live guarantee. The owner needs to see both limits.
4. **For you · Needs correction.** The question sounds like a vote on messages alone. The page also overstates when a deletion can proceed and what warning can be sent.

**Owner ratification · NO-PASS.**

## SERIOUS CHALLENGE

**D3 core 6.34 §12.7 and D4 §14.5.** Core says a failed or interrupted backup leaves earlier copies intact. Draft 4 can call an attempt interrupted after it unlinks an earlier copy. Preserve the core guarantee by closing successful publication before starting separate retention work. See F-A14D-02.

**F-B33-01 remains open in code under either vote.** `committer.py:602–641` writes a clear result body for committed archive transitions on a key-service outage or missing scope key, and for a deletion barrier on a typed outage. The draft requires a marker without a result body for the latter and a sealed archive result. Amendment 8's upgrade refusal still applies. SC-P36R-01, F-B29-01 and F-B11-05 remain with their existing owners.

## Must

**F-A14D-01 · must · Judge a cancellation at admission.** §14.2 preserves a timely admitted cancellation across the due time but tells the builder to decide it under ordinary rules. §12.6 still requires the move to `cancelled` before that time, and §18 still says the deletion proceeds after it. The read-through's explanation is outside the amendment. The live path checks commit time (`deletion.py:779–785`). A timely cancellation can therefore be held, rejected after repair and followed by an irreversible deletion.

> In §12.6's bulk paragraph and by reference in §18's `deletion_too_late` row: “A cancellation is timely if its authenticated entry was admitted before `execute_at`, even if applied later. Reconcile uncertain admission under §14.2 before returning `deletion_too_late`. Recheck the other preconditions before applying the cancellation. The controller waits for any earlier timely cancellation to be decided and executes only if the deletion is still eligible.”

**F-A14D-02 · must · End publication before retention.** In §14.5 the new current copy must be durable before unlink, but W-66 treats a crash after unlink as an interrupted backup. One status can therefore contradict the core. “Every recorded … failure” can also send an attempt-only failure back through the archive writer. The attempt record already provides the separate durable fact.

> In §14.5, replace the retained “Every recorded write …” sentence with: “Each copy transition has an `archive_copy` entry and inventory row. Attempt failures without a copy transition use the attempt record.”
>
> In §14.5, after the new sealing paragraph: “Publication succeeds when the verified current transition, its sealed result and its required decision are durable. A failed or interrupted publication leaves earlier copies intact. Record rotation after successful publication as a separate retention attempt. If it is interrupted after unlink, retain the publication success and report the interrupted retention and the old copy's last recorded and observed states.”
>
> In BK-2, BK-6 and W-66 Archive: “Check an empty target and a seeded target. An interrupted publication on the empty target gives no verified protection. On the seeded target the verified predecessor survives until publication succeeds. Cut the separate retention attempt after unlink and before the removal record. Require the new publication to remain the last verified success and the old copy to remain listed until verified exit.”

**F-A14D-03 · must · Use reachable ordering cuts.** W-66 orders a logged archive whose result is still being sealed, although §14.5 now seals before its entry. KMS-1 and X22 inherit that fixture. The cancellation and grant cases remain meaningful. X22's original copy-order check and RL-1(n)'s dependent-entry control belong in their original branches.

> In W-66 Order, replace “stall sealing for a logged archive” with “For the archive run, prepare the sealed success result and admit the transition durably. Then fail its target recheck and stall sealing of the resulting void while the log and the barrier's other prerequisites remain usable.”
>
> In W-66 Order, after the live bypass check: “After repair, restart ordinarily. On a separate restore whose log includes the barrier's durable decision, verify the same restriction and one total effect. Preserve any restore hold on the earlier entry.”

**F-A14D-04 · must · Give each refusal one exact wire answer.** §14.2's deadline promises one code, its release exception gives no code, and §13.1 also requires size-only accounting for envelopes. W-67 can demand `replica_unavailable` with fields even at a cut where that accounting cannot commit. W-66 also says an unresolved append omits the pair even when it is the *decision* append and the authenticated operation entry survives. C-14.3-7 puts the replica-outage cut in a log-copy-only row.

> At the end of §14.2 “The deadline”: “Once the barrier commits, hold provisional and lower-priority dependency replies while either fence remains open, up to the original deadline. At that deadline the fence refusal has only its code and the protocol reply identifier. Apply §13.1 to each reply, including size-only accounting. If the required record cannot commit, the only reply is `release_unavailable` with the protocol reply identifier. Authorization and post-restore admission still come first.”
>
> In W-66 and W-67: “With reply accounting usable, require the operation-specific code and exactly the §14.2 fields. Omit the pending pair on uncertain operation admission without an authenticated entry. Require it on a dependency refusal for an authenticated entry still awaiting its decision, subject to fence precedence. Separately fail the required release or accounting record and require only `release_unavailable` and the protocol reply identifier.”
>
> In C-14.3-7 replace “W-67's confirmed replica cut included” with “use the two log-copy cuts in W-39.” Keep the confirmed and unconfirmed replica cuts in C-14.3-8 and -9.

**F-A14D-05 · must · Split the restored receipt and the live result in BK-10(g).** The fixture restores a snapshot from before R. That branch cannot supply R's surviving sealed body to the new opening fault. The outcome row acknowledges R after both decisions but omits the applicable current delivery checks. The lost-replacement check in (i) and C-14.4-34 still has its own purpose.

> In BK-10(g), replace the stimuli and outcomes after the two crash cuts: “On the intact copy finish both decisions. Block opening R's surviving result on an authorized live same-ID retry and require the §14.2 delivery refusal. Repair and require the original result under current release checks. On a separate copy restore the pre-R snapshot and require the missing-result receipt on proved absence. With R's request ID, changing the target to O2 or the choice to reissue gives `idempotency_conflict`. O2 stays unresolved. On a fresh copy of the contained state choose reissue with recoverable replacement material where needed. Block its child before the child's operation entry. Require a refusal under the child's binding, with neither R's admission nor R's outcome. The durable disposition stays in force.” Keep C-14.4-32 pointed to these branches.

**F-A14D-06 · must · Put the operational choice on the owner's page.** The new definitions and recommendation are fine. “Both need repair either way” implies the owner already approved the ordering change. The page also makes an unconditional two-second promise and omits the startup and missing-key limits. Replace the body of “For you” with:

> **One vote on future behavior.** During an outage, should the program tell you which step is blocked and what it can verify, let eligible deletions pass unrelated blocked changes, and count backups only after it has saved their encrypted answer? The key service unlocks your texts. The second machine can hold copies of your data and the list of changes.
>
> **Yes (recommended).** A restriction can take effect before you get a reply. If an earlier answer is still being sent or a worker is still holding keys it was told to give up two seconds after the restriction starts, the program reports a missed deadline. If it cannot record the sending of that reply, it can only say the reply is unavailable. Bytes already sent can still arrive. An earlier change that affects a deletion still goes first. A timely cancellation can hold a scheduled deletion throughout the outage. A genuinely missing key can still stop a deletion, and startup during an outage can leave the service closed.
>
> Repeat with the same request number, details and authorized account or session. Use replacement credentials if a restore replaced them. The repeat may wait. A saved answer can be temporarily unreadable or survive only as a short record. If a restore loses both an unlogged change and its saved request number, the repeat can act as new.
>
> A deletion can take effect while its encrypted answer waits to be saved. A backup counts only once its verified copy and encrypted answer are recorded. Status separates failed or interrupted attempts from the last verified success. A file may already have moved and may be usable before it counts. An interrupted cleanup can leave the old copy missing or uncertain after a new backup succeeds. Protection can grow older, and a restore or upgrade that needs a usable backup may wait. A missing key can stop new backups indefinitely. We have not measured how often this happens.
>
> **No or blank.** Keep today's encrypted-answer and retry rules. A log refusal can say a request is waiting before admission is proved. Today's rules leave the backup failure record unsettled. The code sometimes saves answers in the clear. That needs repair either way.

## Limits

**F-A14D-07 · limit · What arrived and what can go.** F-A14C-01 reached §14.2, §14.5 disable, KMS-1, X22, C-14.2-10 and -13, C-15-10 and W-66. Reusing W-66 is sound once its cut is fixed. F-A14C-02 reached all six §14.5 places, BK-2/BK-6, the four C rows and W-66. Adapting reserve, shutdown and status was needed. The retained “recorded … failure” needs F-A14D-02. F-A14C-03's short §6.2 exception and full §14.2 transaction, §§12.6 and 14.1, W-66 and unchanged T02(b) identity check fit Text S. The publication refusal remains in Amendment 8. F-A14C-04's four cross-references and both §18 pointers arrived. Sharing the fence test is sound once its reply is exact. F-A14C-05 reached §14.4, W-39, RL-1, Q4-1, BK-10 and the cited C rows. The BK-10 pointers and the controller observation in place of a live reply are sound. F-A14C-06 arrived with the listed edits. The move to “Yes” is right subject to F-A14D-06.

> In the change map replace “Everything else in the review's quotation marks stands as written, at the place that it names” with “The map identifies where each earlier finding is addressed, including shared rules and tests.”

**F-A14D-08 · limit · Three open points.** Keep the storage choice with the builder. The attempt must survive ordinary restart, be writable without the key service, and precede target work. A missing key is distinct from an unavailable service (`crypto.py:70–90`). It gets no deferred-sealing exception. Ordinary startup still reconciles before serving. Neither limit needs a new behavior in this vote. The “Still open” material about restore and surviving replacement text can go below the vote as a separate note. The earlier clear-result floors, new upgrade diagnostic and duplicate test descriptions can stay out. No wish findings.

## What I examined and what I did not

I prepared static evidence for text ratification. The findings above include the material results of the document checks and source reads. I used no agents and ran no product tests. The tools found 62 table anchors and three standalone anchors, each once in its named source. The subject's named file hashes checked out. I read the joined clauses and affected evidence, and sampled the live deletion, result, backup and upgrade paths. I read the inherited P37R3 finding on clear results and corroborated it in source. I did not inspect raw witnesses, run or review a new realized product result, qualify W-66/W-67, measure timing or backup frequency, perform a restore, or examine actual owner data. Amendment 17, donor eligibility and broader code qualification were outside the check. Review 3 supplied wording and limits this review's independence on those passages.

Three static text states were compared: the accepted baseline and that baseline with Claude's draft 3 or draft 4. Draft 3 and Review 3 supplied lineage and closure criteria. The criterion was whether the joined rules and evidence could admit a wrong effect, report or owner choice. The static counterexamples are review cases. No subject edits, executable variants or result-driven selection.

I checked ratified D1 1.22 F-31, F-45/46 and F-53 against its owner record and predecessor 1.20. I searched local semantic history, owner decisions and reviews for restore-gap disclosure, restrictive replay, known absence, hidden disclosure and changed targets. Owner decisions D-65 and D-84 preserve gap disclosure and restrictive replay. Sol's Amendment 13 Review 2 and the Amendment 11 notes still record F-B11-05 against T04/X12/U4 for surviving replacement text. It remains open. I found no permission to bypass the confirmed target or authorization recheck. No judgment depends on D2. The D-208 record, D2 1.18, external issues and private decisions were outside reach.

Subject `UPMS_D4_0_85_Amendment_14_Draft_4_2026-12-25.md` · SHA-256 `93792f38e910244ebf6fcbbb3a09f14d4c592875b40426da8e702acc3bdfe78f`
