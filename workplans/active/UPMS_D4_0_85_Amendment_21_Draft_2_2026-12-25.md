# D4 0.85 · Amendment 21, draft 2: what a removal stops, and the one private act

25 December 2026 · Written by Claude (AI, Opus 5.6) · SSDP 7.2.1 · **PROPOSED: not ratified, not built.** Much of the wording is Codex's, from its reviews 6 and 7 of Amendment 15 and its review 1 of this text. The clock is a separate text, Amendment 15. Codex checks this draft, then you decide.

# For you

When a deletion, correction or removal of words takes effect, ordinary use of the withdrawn material stops. **Should a paused part of the service be allowed to run one already checked calculation on material it already holds, before it learns of the change?** It must throw the result away privately. The removal takes effect without waiting for this part.

Today's rules call for dropping affected working copies of keys and opened data when a removal takes effect or before another release, depending on the copy. With this choice the service refuses any new check on those old copies at once. The copies may stay in memory until the parts holding them can clear them. **So the accepted rule becomes looser on emptying memory and stricter on use.**

A send that already has permission to go may finish, even if it has sent no bytes yet. The service stops sends that were still waiting for permission in the affected part of the collection, even when the material in one of those sends would otherwise still be readable. The service confirms the removal only after the decision is durable, affected holders have cleared their working material or exited, and no affected send is still running or able to begin. A hung part can hold up confirmation while the removal stays in force. Authorized history, backups and cleanup keep their own rules. Words already sent cannot be called back.

- **Yes (recommended)** adopts these rules for a future build.
- **No or blank** keeps today's removal rules.

**Not part of this vote:** the clock of at most 60 seconds. A separate proposal deals with it. You can decide this one on its own.

The cost and frequency of late work have yet to be measured. This vote changes the rules for a future build. The program changes only after implementation, testing and acceptance.

# The texts, for the reviewer

D3, D4 and evidence. A yes ratifies Texts 1 to 4 together, Text 1 before the D4 text that realizes it. No meaning of D1 and no method of D2 changes. Apply either decision to its own clauses. Question 4 of D-223 comes into use only after its named annex, worker-end, D4 and evidence companions are ratified and its required checks pass. Each approved text needs its own implementation and acceptance before use. This text is no condition of question 4.

**SERIOUS CHALLENGE to D3, decided by the vote.** Core §12.4 and invariant D1 forbid every new affected derivation after a barrier. Stop a holder just after its final check and before the calculation, and commit the removal while it is stopped: on resumption the check alone cannot stop that calculation. No mechanism is shown that does, unless the commit waits. Text 1 permits one discarded act and nothing else. A path that can prevent the late start without delaying the commit may do so.

Each Old text stands once in its file and is the present text. A text without an Old goes in at the place named. “**+**” keeps the Old text and adds the words. “[…]” is all between the two ends; `\|` is `|`.

## Text 1: the core and the annex (D3)

Old (Core §9.4):
> Restricted cleanup and audit transitions remain possible without re-serving content.

New:
> **+**
>
> These rules apply to deletion, redaction and correction in Slice 1a-core.
>
> **What a removal stops.** After commit, authorize each act against the current restriction for that act's purpose. Except for the strictly local act below, material withdrawn from that purpose cannot be newly opened, installed, handed on, published, released or made durable for it. Discard a late reply whose act is no longer authorized. Work expressly authorized for another purpose keeps its own eligibility, custody, time, closure and output rules. Its authority does not follow its inputs or outputs into a different use.
>
> **What may still finish.** The commit does not wait for affected holders to stop or clear. A holder may start or finish the single act for which it held a final check at the cut, on those exact inputs already in its own memory at the cut. This includes local unsealing only when both the bytes and the key were already in that holder's memory. A path may instead prevent the late start without waiting for holder clearance. The check is spent by that act, and cannot survive a wait requiring another check, loss of its session, restart or restore. It grants no fresh acquisition or acceptance of a reply withdrawn for that act. No act under this permission may start once the holder learns of the commit or has acknowledged clearance. A late act can neither change shared state nor supply input to another act, an outside processor, a handoff, a reply, an index or a durable record. Discard its output privately at the first safe opportunity. Only for the affected-input rules of §§9.2, 10.1 and 12.4, invariant D1 and annex R5 does this act count as no new use or derivation. This permission changes only the removal check for that one private act. All applicable time, wait, session, restore and other checks still apply. It grants no new check, holder, input or effect. Confirmation still requires both clearances.

| Place | Old | New |
| --- | --- | --- |
| Core §9.4 | A release either crosses the controlled boundary before the barrier, or revalidates after it and is rejected if affected. Before acknowledging | In Slice 1a-core the send is admitted by the transition to `sending` under D4 §13.2, even if it has written no bytes. An admitted send may finish under its existing limits. At commit, fence every older right in `held` or `committed` over any affected scope. Confirm only when the applicable decision is durable and both holder clearance and send clearance are proved. A `sending` or `uncertain` right over an affected scope still blocks confirmation under §13.2. Elsewhere a release either crosses the controlled boundary before the barrier, or revalidates after it and is rejected if affected. Outside the Slice 1a-core rule above, before acknowledging |
| Core §12.4, `serving_blocked` | No later release or new UPMS derivation can use the target; | The barrier rejects new affected releases and new affected derivations subject to §9.4's rules on admitted sends and the one discarded private act; |
| Core §15, invariant D1 | Barriers reject every later affected release and UPMS derivation, including after a restore that proves its log position; | Barriers reject new affected releases and derivations, including after a restore that proves its log position. Apply §9.4's admitted-send and private-act rules at a live barrier. Neither a send right nor a private check from before restore can be resumed under those rules; |
| Core Amendment 1, question 4, the reason | When a removal’s barrier commits, the service blocks new affected releases and derivations. | The barrier rejects new affected releases and new affected derivations subject to §9.4's rules on admitted sends and the one discarded private act. |
| Core Amendment 1, question 4, the reason | Confirmation waits until both checks show that the worker has cleared the material and that no affected send remains inside the service. | Confirmation requires proof of holder clearance and of send clearance under core §9.4 and D4 §13.2. |
| Core Amendment 1, “Controlled boundary, fences” | An answer that has crossed the boundary is already being sent. | **+** For Slice 1a-core use the admission and clearance rules of core §9.4. |
| Core Amendment 1, question 1, choice 1 | Releases that already crossed the controlled boundary can finish. | **+** For Slice 1a-core use the admission and clearance rules of core §9.4. |
| Core Amendment 1, §14.2 | prove worker clearance and send clearance separately. | prove holder clearance, workers included, and send clearance separately. |
| Annex R5 | Timing side channels are measured separately; no constant-time claim is made (§10.1). | **+** The discarded private act in core §9.4 supplies nothing to retrieval or its coverage. |

Core §15.1, a new row after T02:

> | T02 R | The removal witness W-90 runs under the removal rules in force, without the clock test. Observe the exact checked act starting or finishing after the cut, or prove prevention without delaying the commit. Observe disposal and absence of any other effect. Exercise each fence alone and both together. With a live responder able to answer, require the applicable deadline failure and pending outcome. With a stopped or dead responder, observe no acknowledgement, then verify the pending restriction on retry or restart. Keep one holder uncleared through restart. Run failed supervisor, blocked channel and stalled interpreter separately. Confirm only after lawful clearance and the ordinary durability and reply checks. |

## Text 2: D4 §15

Old (D4 §15, end of the item on purge):
> until the KMS is qualified (R11 item 3; profile §3.6).

New:
> **+**
> - **Removals and opened material.** Core §9.4 gives what a removal stops, for which purpose, and the one private act.
>   - **Authority for each act.** It covers every input on which a UPMS-derived result depends. Authored provenance alone does not withdraw an authored record. Refresh or refuse a stale authorization. While a relevant cut is unresolved, refuse acts that it would prohibit. Resume those acts only after proving that the same cut rolled back and checking again. A reused position is no proof.
>   - **The one private act.** Resuming after a pause at a checked instruction may use its one allowance. Returning from a wait that requires a new check cancels the old allowance. This exception changes only removal authority. Apply the key and opened-content lifetime and eviction rules already in force, including any later ratified clock rule. No holder clearance grants a new right to send.
>   - **Cached entries.** At commit, invalidate existing entries for the barrier unit's data keys, its scope's index and hub keys, and the keys and opened copies of every segment holding a representation of the unit, including a segment with surviving material. These entries may remain resident until the holder can discard them. They admit no new use. A still-authorized use of an affected key needs a fresh authorized unwrap. This changes no independent authority to handle a separately kept copy. Prove holder clearance separately before confirmation. Only core §9.4's exact prechecked private act may use an invalidated entry already held.
>   - **Effects.** Order the effective authorization of each opening, installation, handoff, publication, release and durable effect at the boundary that can enforce it against the barrier. The only exception for an opening is the local unsealing expressly allowed in core §9.4. That check cannot authorize any other opening or effect. A private-act check cannot admit an effect. Submission before a barrier never licenses an effect that the barrier disallows at that boundary. After submission determine its actual outcome under the existing commit and recovery rules. Preserve a proved lawful outcome. Uncertainty licenses no repeat or contrary decision. Ordering a prepared effect against the barrier does not wait for holder clearance. All existing preparation, regeneration, durability and post-commit confirmation steps still apply.

D4 §15, a new top-level item at its end, put in once whichever ballot passes first:

> - **The common rule.** Bind every protected input to its identity and applicable epoch. Check current authority at the boundary for the exact act. Preserve the recorded outcome of every proved lawful effect. On uncertainty reconcile under the existing rules before retrying.

## Text 3: small places

| Place | Old | New |
| --- | --- | --- |
| Amendment 4, point 1 | `upmsd` accepts a drop acknowledgement only from […] a signal sent is not enough. | Register each holder before it can receive or open a covered key or protected content, and order that authorization against the barrier. This applies even without a lease. Bind clearance to the holder's identity and the affected barrier epoch. Clearance covers the holder's entire affected custody for that epoch, including material it received, opened or inherited without a lease. If a separate recipient can use a key or opened content, register that recipient before the transfer can take effect. Accept clearance only after that holder has discarded the affected keys and content, cancelled its unused affected checks and prevented use or installation of late replies, or after its own confirmed exit. A parent's exit proves only the parent's clearance. The send fence alone covers fixed send-only bytes bound to a particular release right. Those bytes may only be sent under that right. They cannot be rebound, reused for computation or used to create a reply. A fenced right can never send them. The same holder's source bytes and private acts stay under the holder fence. Until both fences clear, continue the applicable restriction on affected releases across retries and restart. `upmsd` may end the process. A closed connection or a signal sent is not enough. |
| Amendment 4, point 1 | for the send owners and for the workers. | for the send owners and for the holders, workers included. |
| D4 §9.6, A | The cache is also dropped at shutdown and, for a segment, at any barrier affecting it | The cache is also dropped at shutdown, and a barrier immediately invalidates the segment entries specified in §15, “Cached entries” |
| D4 §10.3, step 1 | Estimates, counts and continuation offers use only eligible statistics (D2 §7.2 item 3). | **+** The discarded private act in core §9.4 supplies nothing to retrieval or its coverage. |
| D4 §15 | drops from the cache, before any new release, the unwrapped index and hub keys of its scope and the keys of every segment holding a representation of it (core §14.2: "barrier invalidation before any new release"). | immediately invalidates the cached index and hub keys of its scope and the keys and decrypted copies of every segment holding a representation of it (core §14.2; “Cached entries” below). |
| D4 §15 | Their wrapped forms survive and are unwrapped again on next use, so | Their wrapped forms survive. A new use requires a fresh authorized unwrap ordered after the barrier, and a fresh decryption if it needs opened bytes. Reject a held reply tied to the invalidated authorization, even for a use that would be allowed on fresh material. So |
| D4 §15 | and drops them at any barrier on their unit (core §14.2). | and a barrier on their unit immediately invalidates them (core §14.2; “Cached entries” below). |
| D4 §15 | Nothing reads a purged unit, and each earlier backup | The live instance never uses the purged unit's key. A separately saved copy may be handled only under the authorized backup, isolated verification or closed-restore rules for that copy. Each earlier backup |
| D4 §24, R-45 | Nothing reads such a key, and a backup that holds | The live instance never uses the purged unit's key. A separately saved copy may be handled only under the authorized backup, isolated verification or closed-restore rules for that copy. A backup that holds |

**Kept:** R-45's condition for reopening and the purge and inventory steps; core §14.2's “barrier invalidation before any new release”, which speaks of use and release and not of emptying memory; D4 §13.2 whole, with its fence “over an affected scope” and its transition for a right still in `held`; every rule on 60 s.

## Text 4: evidence

| Place | Old | New |
| --- | --- | --- |
| §2.3 (common) | `barrier.before_ack`, | `barrier.before_ack`, `use.in_wait`, `use.after_check` (before the act starts or is submitted), `use.mid_act`, `use.after_submit`, each armed for one named act, |
| T02 (a) | the barrier fences the right and acknowledges; | the barrier fences the right and acknowledges when every applicable fence clears. For a sender that also holds affected source material or an affected check, run W-90 R4 before crediting holder clearance; |
| S-7 | and are dropped at any barrier on their unit; | and a barrier on their unit immediately invalidates affected cache entries (D4 §15, “Cached entries”); |
| S-7, exercise | and across a barrier; | and across a barrier. Hold an old affected entry in a registered holder across the barrier. Before it clears, try a new check on that entry for the withdrawn use and for an eligible survivor, using a shared key and, in (e), a segment with surviving bytes. Identify the old entry separately from a fresh entry. After clearance, verify the fresh unwrap and, in (e), the fresh decryption. Repeat the withdrawn use with its wrapped key still available and require refusal. Run W-90 R1, R2 and R4 for the independent holder and removal effects. Before holder clearance, prove new checks reject the old affected entries, including on an otherwise eligible survivor that shares a key. After clearance prove the permitted survivor reopens with a fresh unwrap, the withdrawn use is refused, and the wrapped key survives where required; |
| S-7, mutant | a key cache without the barrier drop; | A new check admits an invalidated entry, or its old private check admits any second act or effect; |
| ENC-1 (c) (common) | (c) the KMS unavailable; | (c) the KMS unavailable and no live authorized copy for the routes exercised; |
| ENC-1 (e), setup | then a barrier on a cached segment; | then a barrier on a cached segment. Hold an old affected entry in a registered holder across the barrier. Before it clears, try a new check on that entry for the withdrawn use and for an eligible survivor, using a shared key and, in (e), a segment with surviving bytes. Identify the old entry separately from a fresh entry. After clearance, verify the fresh unwrap and, in (e), the fresh decryption. Repeat the withdrawn use with its wrapped key still available and require refusal. Run W-90 R1, R2 and R4 for the independent holder and removal effects; |
| ENC-1 (i), setup | then a barrier on a unit of their scope and a shutdown, | then a barrier on a unit of their scope and a shutdown (Hold an old affected entry in a registered holder across the barrier. Before it clears, try a new check on that entry for the withdrawn use and for an eligible survivor, using a shared key and, in (e), a segment with surviving bytes. Identify the old entry separately from a fresh entry. After clearance, verify the fresh unwrap and, in (e), the fresh decryption. Repeat the withdrawn use with its wrapped key still available and require refusal. Run W-90 R1, R2 and R4 for the independent holder and removal effects), |
| ENC-1 (e), oracle | the affected segment dropped from the cache at the barrier; | Before holder clearance, prove new checks reject the old affected entries, including on an otherwise eligible survivor that shares a key. After clearance prove the permitted survivor reopens with a fresh unwrap, the withdrawn use is refused, and the wrapped key survives where required; |
| ENC-1 (i), oracle | the barrier removes the scope's index and hub keys and the affected segments' keys from every cache before the next release while their wrapped forms remain, | the barrier immediately invalidates the scope's index and hub keys and the affected segments' keys in every cache. Before holder clearance, prove new checks reject the old affected entries, including on an otherwise eligible survivor that shares a key. After clearance prove the permitted survivor reopens with a fresh unwrap, the withdrawn use is refused, and the wrapped key survives where required, |
| ENC-1, mutants | a cache surviving a barrier; | A new check admits an invalidated entry, or its old private check admits any second act or effect; |
| ENC-1, mutants | a derived key kept through a barrier; | a derived key used on a new check after a barrier that invalidated it; |
| KMS-1, setup and result (common) | Stop the KMS; read payloads; commit […] after restart reads resume | Commit a barrier while the key store is available. Hold required purge unfinished and hold the survivor's invalidated entry in a registered holder. Stop the key store before that holder clears. Try a withdrawn use, an eligible survivor that shares that key, and an independently authorized live hit on an entry unaffected by the barrier. Read that entry again once the lifetime in force has ended. Recover the key store and repeat the reads \| The restriction stays enforced and purge remains incomplete. The survivor cannot reuse the invalidated entry and the needed fresh unwrap returns the applicable KMS refusal. The independent live hit succeeds within the lifetime already in force, and not after it. After recovery the permitted survivor succeeds on a fresh unwrap and the withdrawn use is still refused. A new barrier during full outage has its own test under F-B33-01. |
| KMS-1, mutants (common) | skipping barriers while the KMS is down | the survivor served from the invalidated entry; the restriction forgotten after recovery. For the pending test under F-B33-01: skipping barriers while the KMS is down |
| C-15-10, claim to status (common) | KMS down: `payload_unavailable{kms}`; barriers apply; incomplete purge reported \| KMS-1 \| covered | During key-store outage a committed restriction still applies, required fresh unwrap is refused and incomplete purge is reported; the existing new-barrier duty has separate evidence pending under F-B33-01 \| KMS-1 \| specified pending exercise |
| §8, D1 | \| T02, I-2, T13, T156 \| | \| T02, I-2, T13, T156, W-90 \| |
| §8.1 | T13 (c), BK-1, BK-8, BK-11 \| | T13 (c), BK-1, BK-8, BK-11, W-90 \| |
| C-3.2-9 | Workers receive data keys only for units their job names \| S-7 \| structural | Workers receive data and derived keys only for their attempt's named inputs \| S-7, ENC-1(i), W-90 R4 \| structural; the new duties specified pending exercise |
| C-9.6-5b | Cache dropped at shutdown and, per segment, at a barrier | Cache dropped at shutdown; affected entries invalidated at once by a barrier, proved before and after holder clearance as in ENC-1(e) |
| C-15-4 | dropped at any barrier on the unit | affected entries invalidated at once by a barrier on the unit, proved before and after holder clearance as in S-7 |
| C-15-11 | dropped from caches by a barrier on a unit of their scope before any new release, | affected cache entries invalidated at once by a barrier on a unit of their scope, proved before and after holder clearance as in ENC-1(i), |

The empty note of C-13.2-14 and a line under the table of §8 get: “The new holder and restart obligations are specified by the removal witness pending execution: W-90 R4, specified pending exercise.” The existing sender cases still count for sender duties. In the other C rows above “covered” and “structural” hold for the unchanged duties only. Evidence §4.10 adds:

> | W-90 | Core §§9.4, 12.4, 15 (D1), 15.1; D4 §§13.2, 15; Amendment 4 point 1; T02 | What a removal stops | The parts R1 to R5 below, with real processes. Use `use.in_wait`, `use.after_check` before the act starts or is submitted, `use.mid_act` and `use.after_submit`. Arm each for one named act. Every gate is shown to have fired. Effects are counted from bytes and durable records. A control that must succeed stands beside each refusal. For a stopped or dead responder, independently observe no acknowledgement. On authorized retry or restart, prove the binding, effect and applicable restriction at that cut. Prove a pending restriction only in a case with a restriction already in force. Success requires an observed lawful effect or confirmation at the named boundary. In the runs that need a holder still there at the deadline, keep the service from ending it; its confirmed exit has its own run. A holder inside the daemon ends with the daemon, so the runs through a restart use a holder in another process. Mutants: as stated with each part |

> | Part | What is done | Required | Fault caught |
> | --- | --- | --- | --- |
> | R1 Order at the boundary | Commit a barrier between the check and a private act, and during that act. For the log append, the SQL commit and the publication commit it before and after submission. Hold a submission until after the barrier before the effect can take hold. Pass an unaffected submission through the same cuts | The one private act may run and is discarded; the next check refuses. The unaffected submission succeeds. Unsubmitted: no effect. Submitted: the outcome is established independently. Require refusal for an affected effect, and separately preserve a proved pre-barrier effect | A check that covers two acts; a submission taken as permission |
> | R2 Removal | In a worker, its child and a daemon thread, hold a checked act before its start, and separately during it, and hold one in a wait that requires a new check. Commit a removal, then resume. Try each affected effect of core §9.4, also from an old snapshot, a late key reply and a stored result with a live key. Lose the commit's reply; roll back and reuse the position; restart. Run loss of reply after a proved commit and rollback before commit in separate runs. Keep an affected check refused while the outcome is uncertain and after a proved commit. For rollback, prove that the original cut rolled back despite reuse of its position, then show a fresh authorized check succeeding | Require the removal observations from core §15.1 for each holder separately. The commit completes while the holder is still held. Refuse a new affected effect at its controlling boundary. Preserve a proved lawful pre-barrier effect and allow an already admitted send under its existing limits. The act after the wait is refused. Acts that the cut would prohibit resume only after its proved rollback and a new check. Where the removal path reaches restore or upgrade holds or registry-session loss, exercise each separately and prove the restriction remains in force. On authorized restart, also require an unrelated allowed request to succeed | A commit that waits; a second act; output kept; only the output's key looked at; a position taken as proof |
> | R3 Other purposes | After a removal: a history read of a corrected revision; search by vector after a language-tag correction; a note whose source is deleted; T145's merge with a purge held; the archive cuts of BK-1 and one between barrier and purge; the archive before a restore; Amendment 8 T16(a) U3 and U4 and its comparison; a proved and an unproved restore. Offer an output of each to ordinary reading. When the clock rule also applies, run these cases with expired material as well; its own U5 tests time without a removal | Require fresh authorized history and unaffected vectors after clearance. Require the authored note without the deleted source. Compare the full survivor merge and its pruning to T145. Verify both a cut already holding a blocked unit and a cut overtaken during copying, the pre-restore safety copy, and Amendment 8's private verification and comparison. Preserve each path's pins, exact comparison and closures. Before serving, a proved restore purges units covered by restored deletion tombstones, including redaction originals, and applies restored corrections while preserving their authorized history. An unproved restore follows its existing containment rules. For each output, require ordinary reading to pass its own current eligibility and release checks. Refuse the withdrawn input and any output whose only authority was the special-purpose path. Separately observe lawful ordinary reading of the unaffected authored note, eligible vectors and complete survivor merge. If a discarded private act leaves eligible search work unchecked, report that work as unevaluated. Its output contributes no result, count, estimate, completeness or absence claim | A rule that blocks authorized work, or carries its authority into another use |
> | R4 Holders | T02 (a) with a sender that holds only the fixed bytes, then one that also holds source text or an unused check. A thread without a lease; a holder that only receives a key; a child whose parent has exited, or proof that none outlives it. Race registration and receipt or opening for a holder without a lease, including a child where one can inherit custody. Show either registered custody included in the fence or refusal before any material becomes usable. Try a partial discard and acknowledgement, then complete the discard and prove clearance. | Refuse a new affected effect at its controlling boundary. Preserve a proved lawful pre-barrier effect and allow an already admitted send under its existing limits. Hold the fixed bytes alone under the now-fenced right and observe confirmation and zero affected bytes; the sender gets `release_revoked`. With source bytes or an unused check also held, require pending failure at the shared deadline and after restart until that holder clears. Present a wrong holder and a wrong epoch separately. Release a late reply and prove it is neither accepted nor installed. Observe disposal or the holder's own exit, then lawful confirmation | The holder excused with its answer; a parent's exit counted for its child; fixed bytes sent under another right; a partial discard taken as clearance |
> | R5 Rights | Remove a source of a finished answer: with its right unused, and with its send already admitted under §13.2. End a worker at the barrier (W-41). Hold an admitted send before its first byte and separately after the first byte. Allow each to finish within its limits and withhold confirmation until send clearance. Fence a held right and a committed right in separate runs, including a right over the affected scope whose source survives. After clearance ask again for that source | The affected unused right is refused even after clearance; each admitted send finishes and confirmation comes only after it; each fenced right sends nothing; the surviving source is served under a new right; the worker's own confirmed exit clears it | Clearance taken as a new right to send; an admitted send cut off, or confirmed over; a surviving source blocked for good |

The F-A12-04 and F-D3-14 mappings and executions remain due before qualification.

## With other proposals

**With the clock, Amendment 15.** When both amendments apply, a submission must pass the clock rule at admission and the removal rule at the controlling effect boundary. A timely admission cannot carry a withdrawn authorization through that boundary. Use one copy of the shared evidence cells and marker list, and run U2 with R1, U7 with R5, and R3 with expired material.

- **This text alone.** Every clock rule stays as accepted. No test here needs T180 or a cell of Amendment 15.
- **Common places.** §2.3 and ENC-1 (c) read the same in both texts, and so does the common rule. Draft 9 of Amendment 15 still puts that rule inside its own item; in a joint reading only the copy at the end of §15 stands. The rows marked “common” are cells with independent removal and clock observations, applied once in either order. KMS-1 and C-15-10 then read:

| In force | KMS-1 | C-15-10 |
| --- | --- | --- |
| This text alone | As in Text 4. The mutant on plaintext past 60 s stays | As in Text 4 |
| With Amendment 15 | Two runs, each with its own fixture, observations and mutants: this text's cells as the removal run, Amendment 15's cells as the clock run. The sentence on a new barrier and F-B33-01 stands once | Amendment 15's claim. It says all that this one says, and adds the live hit |
| With Amendment 14 | The removal run with `payload_unavailable{reason:kms}` as the refusal. In place of its last sentence and the pending mutant, a second run. Setup: “In a separate run stop the key store before attempting a new authorized deletion. Keep the log and required data durability usable, hold a required purge step unfinished, and observe commit, enforcement and purge. Run the live-decision and result cases in W-66.” Result: “The new deletion barrier commits and is enforced and incomplete purge is reported. Apply §14.2's prerequisite rule to live decisions. For ordering, unsealed result, result opening and missing-result cases apply W-66. Require passing evidence before closing F-B33-01.” Mutant: skipping barriers while the KMS is down | This claim with, in place of its last clause, “An eligible new deletion commits and is enforced with required durability usable. Apply §14.2's prerequisite rule to live decisions.” Tests KMS-1, W-66 |
| With both | Amendment 15's joint cells with 14, and this text's removal run beside them with `{reason:kms}` and without its last sentence | Amendment 15's joint claim, tests and status |

  Checked against draft 9 of Amendment 15 and draft 11 of Amendment 14: each requirement of their KMS-1 and C-15-10 edits stands in the row that names them. The removal run is in neither.
- **All others.** Check the exact drafts and reconcile shared rules and evidence before a combined vote, including Amendment 14's outage and deadline replies. Keep the U8 omission with the clock review. It is repaired in draft 9 there. “The applicable deadline failure” in core §15.1 means the reply of §14.2 once Amendment 14 is in force. Outside the common places, a search for runs of five words found no shared Old text in the drafts listed under “Lineage”.

## The rule against ten cases

| Case | Result |
| --- | --- |
| Fresh history read of a corrected revision | Allowed after clearance under current authorization: §12.3 withdraws current use, not history |
| Language-tag correction, vectors | Usable: §12.3 withdraws only older analysis entries |
| Authored note, source deleted | Readable: provenance does not withdraw it; the source stays closed |
| Archive cut between barrier and purge | Its purpose is authorized by §14.5. Before serving, a proved restore applies tombstones and purges the covered originals, applies corrections and keeps authorized history. An unproved restore follows §14.6 and the applicable closure rules. |
| Mixed segment merged while a purge is held | §9.3 authorizes it: built only from surviving input |
| Offline upgrade's comparison | Amendment 8 authorizes it, in its one transaction |
| Safety copy before a restore | §14.4 step 1 authorizes it |
| Send-only answer, same process holds source bytes | The answer under the send fence, the source bytes under the holder fence. Both must clear |
| Daemon thread as holder | Registered without a lease; clears by its own discard |
| Survivor that shares an index key with a deleted note | Usable after a fresh authorized unwrap ordered after the barrier, not from the old entry or a held reply |

## The findings of review 1

| F-A21 | Answer |
| --- | --- |
| -01 | Core §9.4, both added paragraphs; D1; “Effects” |
| -02 | Core §9.4, the send; Core Amendment 1, five places; “For you”; R5 |
| -03 | “Cached entries”; §§9.6, 15; S-7; ENC-1 (e), (i) |
| -04 | Amendment 4 point 1; T02 (a); R4; the note of C-13.2-14 |
| -05 | Core §15.1; §2.3; W-90; R2 |
| -06 | R3; the case of the archive cut |
| -07 | KMS-1; ENC-1 (c); C-15-10; the table of joint readings |
| -08 | S-7; ENC-1; C-3.2-9; the common rule at the end of §15; “With other proposals” |
| -09, -10 | Limits; “All others” |

**Departures.** The rest is word for word, fitted only to the sentence or cell around it.

| Place | What | Reason |
| --- | --- | --- |
| Core §9.4, first added paragraph (-01) | The scope stands once, before both paragraphs; “For deletion, redaction and correction …” is gone from the second | It would stand twice |
| Core §9.4, the send (-02) | The old first sentence stays for what is outside the slice rule | Quarantine would have no rule for a release after its barrier |
| W-90 (-05) | The words on the markers stand in §2.3 in the form of Amendment 15, and in the setup of W-90 in the review's form | One list, the same whichever comes first |
| KMS-1 (-07) | The words on the time-expiry control are carried out by the join: the clock run | It belongs to Amendment 15 |
| C-15-10 (-07) | One clause keeps the duty for a new barrier | “barriers apply” held it, as in Amendment 15 |
| W-90 | One row of four cells, the mutants with the parts | §4.10 has four columns; draft 1 had six, my mistake |

**Added after reading as an implementer and a tester.**

| Place | Added | Why |
| --- | --- | --- |
| Core Amendment 1, §14.2 | “holder clearance, workers included” | It still named the worker only |
| R1 | An unaffected submission through the same cuts | A service that refuses everything would pass |
| R2 | The commit completes while the holder is held | A commit that waits would pass |
| W-90 | The service is kept from ending the holder in the runs up to the deadline; the runs through a restart use a holder outside the daemon | A right service may end the holder, or lose it at the restart, then confirm, and fail the test |
| R5 | The surviving source is asked for again | A source blocked for good would pass |
| KMS-1 | The live entry read after its lifetime; the withdrawn use tried after recovery | The kept mutant on 60 s would escape; during the outage the read fails anyway |

## From draft 7 to the two texts

Every edit, rule and test of draft 7 stands in Amendment 15, here, or in this table.

| Draft 7 | Now | Reason |
| --- | --- | --- |
| Page with one vote for both | Two ballots | -70 |
| Core T180, the removal observations | Core §15.1, a row of its own | F-A21-05 |
| U5 | Its time cases: U5 (15). Its removal cases: R3 | -76 of review 8 of Amendment 15 |
| Outage cells | KMS-1 and C-15-10 in both texts, with a joint reading | F-A21-07 |
| “Choice 1 ratifies … D-223 requires them” | The sentences on D-223 | -70 |
| “At submission admit each covered effect …”; “An effect may finish late once admitted …” | The rule on admission (15) | -65 |
| “Work that needs more than 60 s consists of several attempts” | “One check” (15) | -66 |
| R-14 “A key withdrawn by the KMS goes out of use”; A15 “ends use at the lease deadline” | The new cells (15) | -66 |
| “The barrier's ordering does not wait for a helper, a key store or a worker” | “Effects”, end | -68 |
| “for that use” in the cache rows; “for serving” in §15 and R-45 | “Cached entries”; “never uses” | -67 |
| “Bound inputs”, first sentences | The common rule | -70 |
| KMS-1 and C-15-10 worked around Amendment 14 | Whole cells | -69 |
| “A missing reply is no success” | The sentence on a stopped or dead responder | -69 |
| “Cross time and barrier cuts independently” | Combined cases only with both | -70 |
| U8 “independently compare the binding, entry, decision, result, receipt, hold and part where applicable. Require zero or one effect as the recorded outcome warrants” | U8 (15) | Draft 8 had lost it by my mistake; draft 9 has it again |
| Case “Key service fails during a use” | §15's outage item and KMS-1 (15); replaced above by the shared key | It is a clock case |
| Tables of findings -24 to -63, departures from review 6 | Not repeated; they stand in draft 7 | History |
| “shares no Old text with the drafts” | “Check the exact drafts …” | -72 |

## Read-through and limits

- I read this text whole once against the repairs and once as an implementer and a tester. I read again whole core §§9.4 and 12.4 and invariant D1; D4 §§9.6, 13.2 and 15; T02, S-7 and Amendment 4 point 1. What had to follow is in the tables above. D4 §13.2's sentence that a release crosses the boundary when its owner writes it can stay: admission is the transition to `sending`, and the bytes follow under that right. A script put in every edit, alone and before and after Amendment 15 draft 9. Outside the common cells both orders gave the same text.
- No product test was run and no code was read. W-90 is specified only.
- D4 §13.2's fence is scope-wide and can stop a send whose own source is unaffected. Core §9.4 now says the same for this slice.
- F-A12-01, -02, F-B23-01 and -05 stay open in the code.
- **What would reopen it:** a shown way to prevent the late start without delaying the commit; a boundary that cannot order an effect against the barrier; a holder that cannot be registered before it opens content.
- The current lifetime obligations still apply. This decision neither proves physical erasure nor settles a new deletion during full key-store outage.

## Lineage

| File | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |
| `UPMS_Core_6_34_Amendment_Draft_6_2026-12-25.md` | `86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4` |
| `UPMS_Owner_Ratification_Core_6_34_Amendment_1_2026-12-25.md` | `6d3df725bc2000679bf87eac571f4515cc4df767bcb6f8b91edcc686779d1de7` |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` |
| `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` |
| `UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md` | `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad` |
| `UPMS_D4_0_85_Amendment_15_Draft_7_2026-12-25.md` | `9e838ac427f2381e566a0a254ca03ff7196f2f56d57d52ac37dd91dedfc71d76` |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_7_2026-12-25.md` | `61f5a52961b7d76d356ed6a37458ad4a0dd635daa528b77b10e4b86808d93a4f` |
| `UPMS_D4_0_85_Amendment_21_Draft_1_2026-12-25.md` | `ee756f89a49c58e9dcd916c5399f47cf1df0e909f0c781ad46b95a75c77955b0` |
| `UPMS_D4_0_85_Amendment_21_Sol_Review_1_2026-12-25.md` | `70b1a5aa97e78fc33057ea69f0478de28ee4a71b187405b00cc88ccbe3462cdc` |
| `UPMS_D4_0_85_Amendment_11_Draft_8_2026-12-25.md` | `8ee44cbf30bd9c5355a3be5e6221df0272d6bec255acff91bd6e18276b42f9e5` |
| `UPMS_D4_0_85_Amendment_14_Draft_11_2026-12-25.md` | `2e1f2b201049fc785170f15316ccec469779ef6bafd912718d83a3fdf27c0410` |
| `UPMS_D4_0_85_Amendment_15_Draft_9_2026-12-25.md` | `d172e9bc39eaedd72e3a7229aa1c871e2ab456298d81989c913efef725e50102` |
| `UPMS_D4_0_85_Amendment_16_Draft_11_2026-12-25.md` | `ab2f902843644ebd627a31bc55b72738cc498e0ad5f944d283ae445e40cef2dc` |
| `UPMS_D4_0_85_Amendment_17_Draft_4_2026-12-25.md` | `2adaae9248ff4f242ff37f1ffbfad4468b98b68d4b56ddc9d94421c458b12479` |
| `UPMS_D4_0_85_Amendment_19_Draft_3_2026-12-25.md` | `a3913c2d751d820a689153c79bfc7ba2a8ad75561cf024dc44e4b230750d76c9` |
| `UPMS_D4_0_85_Amendment_20_Draft_2_2026-12-25.md` | `1461d4fc26b490753256e891927bffa6aa3ccf4af0dc6410b976584daf210b65` |
