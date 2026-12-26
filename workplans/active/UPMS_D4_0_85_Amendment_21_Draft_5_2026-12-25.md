# D4 0.85 · Amendment 21, draft 5: what a removal stops, and the one private act

25 December 2026 · Written by Claude (AI, Opus 5.6) · SSDP 7.2.1 · **PROPOSED: not ratified, not built.** Much of the wording is Codex's, from its reviews. Codex checks this draft, then you decide.

# For you

When a deletion, correction or removal of words takes effect, the service blocks new ordinary work on the withdrawn material. It can record and enforce the change without waiting for paused parts to clear their copies. The usual steps needed to record the change still have to succeed. **Should each paused part be allowed to finish one step it already checked, or start that step if it has not begun?** Once a part learns of the change, it cannot start that step. If it has already started, it can finish only under the same private limits. A part that can prevent a late start without delaying the change may do so. The step can use only the exact material the part already holds, including opening a copy only if it holds both copy and key. The part must throw away the result, and cannot pass it on, save it or use it elsewhere.

Today's rules drop affected working copies at once or before another answer goes out. This choice lets unused copies stay in memory until cleared, but immediately rejects new checks on them. Even a still-readable item sharing an affected key needs a fresh opening. An affected overview line is withdrawn when the change takes effect. If its replacement still needs an unavailable input or key, the line can stay missing until it can be rebuilt.

A sender already cleared to begin can finish within its limits, even with nothing written. Earlier answers still waiting for that clearance are stopped in the affected part of the collection. A still-readable source needs a new check. The service confirms only after the decision is recorded, affected parts clear their material or exit, and affected earlier sends finish or can no longer send. A hung part can delay confirmation for as long as it remains uncleared while the restriction stays in force. Authorized history, backups and cleanup keep their own rules. Sent words cannot be called back.

- **Yes (recommended)** adopts this for a future build, to be tested and accepted.
- **No or blank** keeps the rules as they then stand.

This vote builds on your two earlier ones, on outages and the clock. How often late work happens is unmeasured.

# The texts, for the reviewer

**One base.** This text comes to the vote only after Amendments 14 and 15 are ratified. Every Old text is the text that these two leave, applied to the accepted ones:

| Applied first | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_14_Draft_11_2026-12-25.md` | `2e1f2b201049fc785170f15316ccec469779ef6bafd912718d83a3fdf27c0410` |
| `UPMS_D4_0_85_Amendment_15_Draft_11_2026-12-25.md` | `044e9d82ac010bfc9e6be0b7f01a0d2bdba1950b1d45ff81d7dfc229121dc382` |

Apply Amendment 15's joint cells with Amendment 14 first. This amendment's Text 4 then changes KMS-1 and keeps C-15-10. This ordered reading replaces Amendment 15's reference to applying shared cells in either order and to an Amendment 21 joint table. If either is refused or changed, this text is rewritten first. It has no reading without them.

A yes ratifies Texts 1 to 4 together, Text 1 before the D4 text that realizes it. No meaning of D1 and no method of D2 changes. The text needs its own implementation and acceptance before use. It is no condition of question 4 of D-223.

**SERIOUS CHALLENGE to D3, decided by the vote.** Core §12.4 and invariant D1 forbid every new affected derivation after a barrier. Stop a holder just after its final check and before the calculation, and commit the removal while it is stopped: on resumption the check alone cannot stop that calculation. No mechanism is shown that does, unless the commit waits. Text 1 permits one discarded act and nothing else. A path that can prevent the late start without delaying the commit may do so.

Each Old text stands once in that base. A text without an Old goes in at the place named. “**+**” keeps the Old text and adds the words. “[…]” is all between the two ends; `\|` is `|`.

## Text 1: the core and the annex (D3)

Old (Core §9.4):
> Restricted cleanup and audit transitions remain possible without re-serving content.

New:
> **+**
>
> These rules apply to deletion, redaction and correction in Slice 1a-core.
>
> **What a removal stops.** After commit, authorize each act against the current restriction for that act's purpose. Apply the admitted-send rule below through completion of a send under that same right. Apart from that send and the strictly local act below, material withdrawn from a purpose cannot be newly opened, installed, handed on, published, released or made durable for it. Discard a late reply whose act is no longer authorized. Work expressly authorized for another purpose keeps its own eligibility, custody, time, closure and output rules. Its authority does not follow its inputs or outputs into a different use.
>
> **What may still finish.** The commit does not wait for affected holders to stop or clear. A holder may start or finish the single act for which it held a final check at the cut, on those exact inputs already in its own memory at the cut. This includes local unsealing only when both the bytes and the key were already in that holder's memory. A path may instead prevent the late start without waiting for holder clearance. The check is spent by that act, and cannot survive a wait requiring another check, loss of its session, restart or restore. It grants no fresh acquisition or acceptance of a reply withdrawn for that act. No act under this permission may start once the holder learns of the commit or has acknowledged clearance. A late act can neither change shared state nor supply input to another act, an outside processor, a handoff, a reply, an index or a durable record. Discard its output privately at the first safe opportunity. Only for the affected-input rules of §§9.2, 10.1 and 12.4, invariant D1 and annex R5 does this act count as no new use or derivation. This permission changes only the removal check for that one private act. All applicable time, wait, session, restore and other checks still apply. It grants no new check, holder, input or effect. Confirmation still requires both clearances.

| Place | Old | New |
| --- | --- | --- |
| Core §9.4 | A release either crosses the controlled boundary before the barrier, or revalidates after it and is rejected if affected. Before acknowledging | In Slice 1a-core the send is admitted by the transition to `sending` under D4 §13.2, even if it has written no bytes. An admitted send may finish under its existing limits. At commit, fence every older right in `held` or `committed` over any affected scope. Confirm only when the applicable decision is durable and both holder clearance and send clearance are proved. A `sending` or `uncertain` right over an affected scope still blocks confirmation under §13.2. At the applicable deadline an unfinished fence leaves the restriction in force and the work pending. Use the applicable D4 reply rule. Elsewhere a release either crosses the controlled boundary before the barrier, or revalidates after it and is rejected if affected. Outside the Slice 1a-core rule above, before acknowledging |
| Core §12.4, `serving_blocked` | No later release or new UPMS derivation can use the target; | The barrier rejects new affected releases and new affected derivations subject to §9.4's rules on admitted sends and the one discarded private act; |
| Core §15, invariant D1 | Barriers reject every later affected release and UPMS derivation, including after a restore that proves its log position; | Barriers reject new affected releases and derivations, including after a restore that proves its log position. Apply §9.4's admitted-send and private-act rules at a live barrier. Neither a send right nor a private check from before restore can be resumed under those rules; |
| Core Amendment 1, question 4, the reason | When a removal’s barrier commits, the service blocks new affected releases and derivations. | The barrier rejects new affected releases and new affected derivations subject to §9.4's rules on admitted sends and the one discarded private act. |
| Core Amendment 1, question 4, the reason | Confirmation waits until both checks show that the worker has cleared the material and that no affected send remains inside the service. | Confirmation requires proof of holder clearance and of send clearance under core §9.4 and D4 §13.2. |
| Core Amendment 1, “Controlled boundary, fences” | An answer that has crossed the boundary is already being sent. The fences are two checks: that the worker has cleared the material, and that no affected send remains inside the service | The answer crosses the boundary when written. In Slice 1a-core a send is admitted when its right enters sending. Confirmation needs both proof that affected holders have cleared and proof of send clearance under core §9.4. |
| Core Amendment 1, question 1, choice 1 | Releases that already crossed the controlled boundary can finish. | **+** For Slice 1a-core use the admission and clearance rules of core §9.4. |
| Core Amendment 1, §14.2 | prove worker clearance and send clearance separately. | prove holder clearance, workers included, and send clearance separately. |
| Annex R5 | Timing side channels are measured separately; no constant-time claim is made (§10.1). | **+** The discarded private act in core §9.4 supplies nothing to retrieval or its coverage. |

Core §15.1, a new row after T02:

> | T02 R | The removal witness W-90 runs under the removal rules in force, without the clock test. Evidence §4's rule on unreachable states applies. Observe the exact checked act starting or finishing after the cut, or prove prevention without delaying the commit. Observe disposal and absence of any other effect. Exercise each fence alone and both together. With a live responder able to answer, require the applicable deadline failure and pending outcome. With a stopped or dead responder, observe no acknowledgement, then verify on retry or restart any restriction that the cut leaves in force. Run the restart cut of W-90 R2. Run failed supervisor, blocked channel and stalled interpreter separately. Confirm only after lawful clearance and the ordinary durability and reply checks. |

## Text 2: D4 §15

Old (D4 §15, end of the item on purge):
> until the KMS is qualified (R11 item 3; profile §3.6).

New:
> **+**
> - **Removals and opened material.** Core §9.4 gives what a removal stops, for which purpose, and the one private act.
>   - **Authority for each act.** It covers every input on which a UPMS-derived result depends. Authored provenance alone does not withdraw an authored record. Refresh or refuse a stale authorization. While a relevant cut is unresolved, refuse acts that it would prohibit. Resume those acts only after proving that the same cut rolled back and checking again. A reused position is no proof.
>   - **The one private act.** Resuming after a pause at a checked instruction may use its one allowance. Returning from a wait that requires a new check cancels the old allowance. This exception changes only removal authority. Apply the key and opened-content lifetime and eviction rules already in force. No holder clearance grants a new right to send. A private act must satisfy both applicable rules, this one and the clock, on the same check. Neither permission grants a second act.
>   - **Cached entries.** At commit, invalidate existing entries for the barrier unit's data keys, its scope's index and hub keys, and the keys and opened copies of every segment holding a representation of the unit, including a segment with surviving material. These entries may remain resident until the holder can discard them. They admit no new use. A still-authorized use of an affected key needs a fresh authorized unwrap. This changes no independent authority to handle a separately kept copy. Prove holder clearance separately before confirmation. Only core §9.4's exact prechecked private act may use an invalidated entry already held.
>   - **Effects.** Order the effective authorization of each opening, installation, handoff, publication, release and durable effect at the boundary that can enforce it against the barrier. For a send, the ordering point against the barrier is admission under §13.2. The write under that same right may follow the barrier, within the right's existing limits. The only exception for an opening is the local unsealing expressly allowed in core §9.4. That check cannot authorize any other opening or effect. A private-act check cannot admit an effect. A submission must pass the clock rule at admission and the removal rule at the controlling effect boundary. A timely admission cannot carry a withdrawn authorization through that boundary. Submission before a barrier never licenses an effect that the barrier disallows at that boundary. After submission determine its actual outcome under the existing commit and recovery rules. Preserve a proved lawful outcome. Uncertainty licenses no repeat or contrary decision. Ordering a prepared effect against the barrier does not wait for holder clearance. Apply the governing preparation, regeneration, durability and post-commit confirmation rules, including §13.2's synchronous withdrawal.

## Text 3: small places

| Place | Old | New |
| --- | --- | --- |
| D4 §2, Send owner | A release has crossed the boundary only when its send owner has written it (§13) | A release has crossed the boundary only when its send owner has written it (§13). Admission against a barrier occurs at the transition to `sending`, which can precede the first byte. Existing bounds and completion and exit rules still apply. |
| D4 §2, Release right | barriers wait for older release rights | barriers fence older held and committed rights over the affected scope and wait for clearance of older sending or uncertain rights over that scope |
| D4 §13.2 | A release crosses the controlled boundary only when its **send owner** writes it (§2). | **+** Admission against a barrier occurs at the transition to `sending`, which can precede the first byte. Existing bounds and completion and exit rules still apply. |
| D4 §13.2 | regenerates affected hub lines synchronously (§11.2) | synchronously withdraws every affected hub line (§11.2) |
| D4 §13.2 | then waits until no such right is `sending` or `uncertain`. | **+** The barrier may publish a prepared replacement hub line at the same cut if publication is authorized at that cut. If required inputs or keys are unavailable, keep the old line withdrawn and regenerate any line still due from currently authorized inputs under §15 when possible. Do not delay an eligible deletion barrier for that regeneration. |
| D4 §11.2 | the projection runs synchronously for barrier commits (§13.2) and for suppression and its lifting, not only through the outbox. | withdrawal is synchronous at a barrier (§13.2). Regenerate under that section. The projection still runs synchronously for suppression and its lifting. |
| Amendment 4, point 1 | `upmsd` accepts a drop acknowledgement only from […] a signal sent is not enough. | Register each holder before it can receive or open a covered key or protected content, and order that authorization against the barrier. This applies even without a lease. Bind clearance to the holder's identity and the affected barrier epoch. Clearance covers the holder's entire affected custody for that epoch, including material it received, opened or inherited without a lease. If a separate recipient can use a key or opened content, register that recipient before the transfer can take effect. Accept clearance only after that holder has discarded the affected keys and content, cancelled its unused affected checks and prevented use or installation of late replies, or after its own confirmed exit. A parent's exit proves only the parent's clearance. The send fence alone covers fixed send-only bytes bound to a particular release right. Those bytes may only be sent under that right. They cannot be rebound, reused for computation or used to create a reply. A fenced right can never send them. The same holder's source bytes and private acts stay under the holder fence. Until both fences clear, continue the applicable restriction on affected releases across retries and restart. `upmsd` may end the process. A closed connection or a signal sent is not enough. |
| Amendment 4, point 1 | for the send owners and for the workers. | for the send owners and for the holders, workers included. |
| D4 §9.6, A | The cache is also dropped at shutdown and, for a segment, at any barrier affecting it | The cache is also dropped at shutdown, and a barrier immediately invalidates the segment entries specified in §15, “Cached entries” |
| D4 §10.3, step 1 | Estimates, counts and continuation offers use only eligible statistics (D2 §7.2 item 3). | **+** The discarded private act in core §9.4 supplies nothing to retrieval or its coverage. |
| D4 §15 | drops from the cache, before any new release, the unwrapped index and hub keys of its scope and the keys of every segment holding a representation of it (core §14.2: "barrier invalidation before any new release"). | immediately invalidates the cached index and hub keys of its scope and the keys and decrypted copies of every segment holding a representation of it (core §14.2; “Cached entries” below). |
| D4 §15 | Their wrapped forms survive and are unwrapped again on next use, so | Their wrapped forms survive. A new use requires a fresh authorized unwrap ordered after the barrier, and a fresh decryption if it needs opened bytes. Reject a held reply tied to the invalidated authorization, even for a use that would be allowed on fresh material. So |
| D4 §15 | and drops them at any barrier on their unit (core §14.2). | and a barrier on their unit immediately invalidates them (core §14.2; “Cached entries” below). |
| D4 §15 | Nothing reads a purged unit, and each earlier backup | The live instance never uses the purged unit's key. A separately saved copy may be handled only under the authorized backup, isolated verification or closed-restore rules for that copy. Each earlier backup |
| D4 §15, “Removals” (Amendment 15) | Apply the barrier, cache-drop, send and holder-clearance rules in force at the time of use. | Apply the removal, cache, send and holder-clearance rules in force. |
| D4 §18, `release_revoked` | before its send owner began sending | before the right entered `sending` |
| D4 §24, R-45 | Nothing reads such a key, and a backup that holds | The live instance never uses the purged unit's key. A separately saved copy may be handled only under the authorized backup, isolated verification or closed-restore rules for that copy. A backup that holds |

**Kept:** R-45's condition for reopening and the purge and inventory steps; core §14.2's “barrier invalidation before any new release”, which speaks of use and release and not of emptying memory; D4 §13.2's existing state transitions and scope-wide fence. A search right remains bound to every effective scope through its send or clearance. Apply §13.2 for barrier admission and clearance. Amendment 14's reply and accounting rules and its matching evidence edits govern. The clock rules are those of Amendment 15.

## Text 4: evidence

Evidence §4, a new paragraph after its opening one:

> **Unreachable states.** For T02 R, S-7, ENC-1, KMS-1, C-15-4 and W-90, replace only a cut or state that a design satisfying the contract excludes, and show why it cannot occur. Keep every applicable reachable check and its controls, using a reachable cut to show the same required behavior where one exists. A missing test hook, an unexercised path or a failure to reach a state the contract requires gives no credit. No run requires a particular internal design.

| Place | Old | New |
| --- | --- | --- |
| T02 (a) | the barrier fences the right and acknowledges; | the barrier fences the right and acknowledges when every applicable fence clears. For a sender that also holds affected source material or an affected check, run W-90 R4 before crediting holder clearance; |
| S-7 | and are dropped at any barrier on their unit; | and a barrier on their unit immediately invalidates affected cache entries (D4 §15, “Cached entries”); |
| S-7, exercise | and across a barrier; | and across a barrier. **Cache control.** First prove a hit on the named live entry. Commit the barrier while the entry would otherwise still be live. Before holder clearance, show locally that a new check cannot use that exact entry for the withdrawn use and, where a key serves both purposes, for an otherwise eligible survivor using that key. Exercise the survivor control for shared index, hub and mixed-segment entries. A deleted unit's own data key needs the withdrawn-use control. Record invalidation separately from any refusal to release. If the implementation removes the entry at commit, prove it is already unreachable there. After clearance, refuse the withdrawn use while its wrapped key is still available. For the shared-key fixtures, also verify a fresh authorized unwrap on the survivor. Run W-90 R1, R2 and R4; |
| S-7, mutant | a key cache without the barrier drop; | A new check admits an invalidated entry, or its old private check admits any second act or effect; |
| Amendment 4, evidence, S-7 and ENC-1 (i) | on a retry and after a restart of the daemon, until clearance is proven. | **+** For the restart apply the restart cut of W-90 R2. |
| ENC-1 (e), setup | then a barrier on a cached segment; | then a barrier on a cached segment with the cache control of S-7. Use a mixed segment and also verify fresh decryption; |
| ENC-1 (i), setup | then a barrier on a unit of their scope and a shutdown, reading the test-only key-cache introspection of `upmsd` and every worker throughout; | then a barrier on a unit of their scope with the cache control of S-7, reading the test-only key-cache introspection of `upmsd` and every worker throughout. Then exercise shutdown and verify that nothing remains cached; |
| ENC-1 (e), oracle | (e) results equal across the cache states, | (e) Results match the reference for the current eligible population at each cache state, |
| ENC-1 (e), oracle | the affected segment dropped from the cache at the barrier; | the oracle of that cache control before and after clearance; |
| ENC-1 (i), oracle | the barrier removes the scope's index and hub keys and the affected segments' keys from every cache before the next release while their wrapped forms remain, | the oracle of that cache control before and after clearance, in every cache, for the scope's index and hub keys and the affected segments' keys, |
| ENC-1, mutants | a cache surviving a barrier; | an invalidated entry admitted on a new check; |
| ENC-1, mutants | a derived key kept through a barrier; | a derived key used on a new check after a barrier that invalidated it; |
| KMS-1, setup (joint cell of Amendment 15) | In both runs: Before the barrier, prove the target readable. | In a removal run commit a barrier while the key store is available. Use a survivor that needs a key invalidated by this barrier. Prove a hit on the named entry before the barrier, then apply S-7's cache control at the cut while the entry would otherwise be live. Stop the key store before trying a survivor read that needs a fresh authorized unwrap. Keep it down through the refusal. Run the part of that control after clearance once the key store is back. Clear the applicable fences with the KMS still down, then try an otherwise eligible survivor read requiring a fresh unwrap. Keep authorization and reply accounting usable. In a separate unaffected scope use an independently authorized entry with a proved live copy. In each run: Before the barrier, prove the target readable. |
| KMS-1, setup, new-deletion run (joint cell of Amendment 15) | observe commit, enforcement and purge. | **+** Include an affected hub line with no replacement prepared. Verify its immediate withdrawal and its lawful regeneration after recovery where a line is still due. |
| KMS-1, result (joint cell of Amendment 15) | In both runs: The surviving unit is read after a fresh unwrap. | In the removal run require the applicable KMS refusal, continued enforcement of the restriction and a report of the held incomplete purge. Require the live hit, then require refusal of a new check on that copy when its lifetime ends. In each run: The surviving unit is read after a fresh unwrap. |
| KMS-1, mutants (joint cell of Amendment 15) | an earlier barrier forgotten after recovery; | an earlier barrier forgotten after recovery; the survivor served from the invalidated entry; |
| §8, D1 | \| T02, I-2, T13, T156 \| | \| T02, I-2, T13, T156, W-90 \| |
| §8.1 | T13 (c), BK-1, BK-8, BK-11 \| | T13 (c), BK-1, BK-8, BK-11, W-90 \| |
| OV2, Required | Affected lines are removed or regenerated before the next release | For correction, deletion and redaction, observe withdrawal at the barrier before any read or outbox work can supply it. A replacement published at that cut must be authorized there. For the session grant narrowing, affected lines are removed or regenerated before the next release. |
| C-3.2-9 | Workers receive data keys only for units their job names \| S-7 \| structural | Workers receive data and derived keys only for their attempt's named inputs \| S-7, ENC-1(i), W-90 R4 \| structural; the new duties specified pending exercise |
| C-9.6-5b | Cache dropped at shutdown and, per segment, at a barrier | Cache dropped at shutdown; affected entries invalidated at once by a barrier, proved before and after holder clearance as in ENC-1(e) |
| C-15-4 | dropped at any barrier on the unit | affected entries invalidated at once by a barrier on the unit, proved before and after holder clearance as in S-7 |
| C-15-11 | dropped from caches by a barrier on a unit of their scope before any new release, | affected cache entries invalidated at once by a barrier on a unit of their scope, proved before and after holder clearance as in ENC-1(i), |

In Appendix B two whole rows are replaced.

> | C-11.2-3 | Line with corrected/deleted/redacted source regenerated before next release (synchronous) | OV2, T36 | covered |  |

becomes

> | C-11.2-3 | A correction, deletion or redaction barrier withdraws every affected hub line at commit. A prepared replacement may be published there if authorized. If required inputs or keys are unavailable, leave the old line withdrawn and regenerate any line still due from currently authorized inputs when possible. An eligible deletion barrier proceeds without waiting for that regeneration. | OV2, T36, KMS-1 | specified pending exercise | T36 retains its exact replacement check with usable inputs. |

and

> | C-13.2-10 | Barrier: restriction, epoch advance, eligibility cache invalidation, sync hub regeneration, fence, wait | T02, OV2 | covered |  |

becomes

> | C-13.2-10 | At commit publish the restriction, advance the affected epoch, invalidate cached eligibility, withdraw affected hub lines and fence older held or committed rights over affected scopes. Confirm after the applicable durability, holder clearance and send clearance checks in §13.2. | T02, OV2, KMS-1, W-66, W-90 | specified pending exercise | Prior coverage applies to unchanged duties. |

The empty note of C-13.2-14 and a line under the table of §8 get: “For holder, restart and clearance duties use W-90 R4. Specified pending exercise.” The existing sender cases stay. In the other C rows above “covered” and “structural” hold for the unchanged duties only. §2.3, ENC-1 (c), C-15-10 and the common rule at the end of §15 already read as this text needs. Evidence §4.10 adds:

> | W-90 | Core §§9.4, 12.4, 15 (D1), 15.1; D4 §§13.2, 15; Amendment 4 point 1; T02 | What a removal stops | The parts R1 to R5 below, with real processes. Use `use.in_wait`, `use.after_check` before the act starts or is submitted, `use.mid_act` and `use.after_submit`. Arm each for one named act. Show that every gate used fired. Where the checked-but-not-started state cannot be reached, observe the controlling check and act boundary independently and prove that ordering prevents the late start while the barrier can commit. Effects are counted from bytes and durable records. A control that must succeed stands beside each refusal. For a silent cut, stop or kill the responder before any reply is admitted, and independently verify that no acknowledgement reaches the caller. For an admitted send whose sender and output are usable, let it finish within §13.2's bounds and observe what it writes. For an interrupted send, observe the bytes actually written, if any, and the right's state. Withhold confirmation until that right finishes or its sender's exit is confirmed under §13.2. On authorized retry or restart, prove the binding, effect and any restriction that the named cut leaves in force. Success requires an observed lawful effect or confirmation at the named boundary. For combined evidence, first vary the time and removal cuts independently, then apply both to the same act and observe the applicable outcome. Run U2 of T180 with R1 and in its orderings, and U7 with R5. Mutants: as stated with each part |

> | Part | What is done | Required | Fault caught |
> | --- | --- | --- | --- |
> | R1 Order at the boundary | Commit a barrier between the check and a private act, and during that act. For the log append, SQL commit and publication, exercise each reachable ordering of admission, effect and barrier. Where a submitted effect can still be ordered after the barrier, hold it across the cut and refuse it if withdrawn. Where serialization excludes that ordering, independently prove the ordering and exercise refusal on the reachable pre-admission cut. Pass an unaffected submission through the applicable cuts | Observe the permitted act and its disposal, or independently prove prevention without delaying the barrier. The next check refuses. The unaffected submission succeeds. Refusal at admission has no effect. Establish a submitted effect's outcome independently. Refuse a withdrawn effect whose controlling boundary follows the barrier. Preserve a proved lawful pre-barrier effect | A check that covers two acts; a submission taken as permission |
> | R2 Removal | For each custody kind of R4, hold a checked act before its start, and separately during it, and hold one in a wait that requires a new check. Commit a removal, then resume. Try each affected effect of core §9.4, also from an old snapshot, a late key reply and a stored result with a live key. Restart. Run loss of reply after a proved commit and rollback before commit in separate runs. Keep an affected check refused while the outcome is uncertain and after a proved commit. For rollback, prove that the original cut rolled back despite reuse of its position, then show a fresh authorized check succeeding | For each holder kind, exercise the reachable live cuts. With the removal's ordinary commit prerequisites usable, observe commit and enforcement while the holder is still held. If a registered holder can survive the daemon restart, keep one uncleared through it and prove continued restriction and no confirmation until clearance. Otherwise prove that restart establishes each affected holder's exit or discard before confirmation. Include loss of connection without proof of exit as a separate live cut. A daemon thread's confirmed process exit counts as clearance for that thread only. Refuse a new affected effect at its controlling boundary. Preserve a proved lawful pre-barrier effect and allow an already admitted send under its existing limits. The act after the wait is refused. Separately, where the checked act can still be unstarted when the holder learns of the commit, give it that notice with its inputs still held and its other checks usable. On resumption show that the old check cannot start the act. If that cut is unreachable, show why under §4. Acts that the cut would prohibit resume only after its proved rollback and a new check. Where the removal path reaches restore or upgrade holds or registry-session loss, exercise each separately and prove the restriction remains in force. On authorized restart, also require an unrelated allowed request to succeed | A commit that waits; a second act; output kept; only the output's key looked at; a position taken as proof |
> | R3 Other purposes | After a removal: a history read of a corrected revision; search by vector after a language-tag correction; a note whose source is deleted; T145's merge with a purge held; the archive cuts of BK-1 and one between barrier and purge; the archive before a restore; Amendment 8 T16(a) U3 and U4 and its comparison; a proved and an unproved restore. Offer an output of each to ordinary reading. Keep the successful controls in time. In a separate post-removal run expire a covered input at a reachable ordinary use check in each applicable path. If a path has no such check, run its lawful sealed-only or exempt control under U5 and U9 of T180. U5 keeps its own clock-only runs | Require fresh authorized history and unaffected vectors after clearance. Require the authored note without the deleted source. Compare the full survivor merge and its pruning to T145. Verify both a cut already holding a blocked unit and a cut overtaken during copying, the pre-restore safety copy, and Amendment 8's private verification and comparison. Preserve each path's pins, exact comparison and closures. Before serving, a proved restore purges units covered by restored deletion tombstones, including redaction originals, and applies restored corrections while preserving their authorized history. For both restores, apply every restriction held in the restored log and refuse ordinary reading of the corresponding withdrawn inputs. In a separate unproved-interval case omit the later removal from the available log. Verify closure and the gap warning before acknowledgement. After acknowledgement verify the recorded gap and apply the containment and tier rules. Judge ordinary reading against the restored restriction and caller's current rights. Refuse outputs that have only special-purpose authority. In the current live state, separately observe lawful ordinary reading of the unaffected authored note, eligible vectors and complete survivor merge. At a required expired check refuse the covered act. Keep the applicable pin, closure and single-transaction rules. Require the positive use and complete comparison on the in-time control or when the act is exempt. If a discarded private act leaves eligible search work unchecked and a lawful search reply can still be released, report that work as unevaluated. Otherwise use the applicable refusal or silence rule. The discarded act's output contributes no result, count, estimate, completeness or absence claim | A rule that blocks authorized work, or carries its authority into another use |
> | R4 Holders | T02 (a) with a sender that holds only the fixed bytes, then one that also holds source text or an unused check. Exercise each reachable custody kind, including custody without a lease. For a named kind the implementation excludes, show that it cannot receive, open or inherit protected material. Where clearance can be claimed by acknowledgement, reject a claim of partial discard, a wrong holder and a wrong epoch. Where the path clears by exit alone, prove those claims cannot clear custody. Race registration and receipt or opening for a holder without a lease, including a child where one can inherit custody. Show either registered custody included in the fence or refusal before any material becomes usable. | Refuse a new affected effect at its controlling boundary. Preserve a proved lawful pre-barrier effect and allow an already admitted send under its existing limits. Hold the fixed bytes alone under the now-fenced right and observe confirmation and zero affected bytes; on a live, otherwise usable `begin_send` for the fenced right, require `release_revoked`. Hold an applicable fence open through the original deadline. With a live authorized responder and usable reply accounting, require the applicable deadline reply. In the stopped-responder run require no acknowledgement. After an authorized retry or restart, prove continued enforcement and no confirmation while the fence remains open. Keep the independent W-66 accounting-failure control and require its exact `release_unavailable` envelope there. Release a late reply and prove it is neither accepted nor installed. Observe disposal or the holder's own exit, then lawful confirmation | The holder excused with its answer; a parent's exit counted for its child; fixed bytes sent under another right; a partial discard taken as clearance |
> | R5 Rights | Remove a source of a finished answer: with its right unused, and with its send already admitted under §13.2. End a worker at the barrier (W-41). Hold an admitted send before its first byte and separately after the first byte. Allow each to finish within its limits and withhold confirmation until send clearance. Fence a held right and a committed right in separate runs, including a right over the affected scope whose source survives. After clearance ask again for that source | The affected unused right is refused even after clearance; each admitted send finishes and confirmation comes only after it; each fenced right sends nothing; the surviving source is served under a new right; the worker's own confirmed exit clears it | Clearance taken as a new right to send; an admitted send cut off, or confirmed over; a surviving source blocked for good |

The F-A12-04 and F-D3-14 mappings and executions remain due before qualification.

## The rule against ten cases

| Case | Result |
| --- | --- |
| Fresh history read of a corrected revision | Allowed after clearance under current authorization: §12.3 withdraws current use, not history |
| Language-tag correction, vectors | Usable: §12.3 withdraws only older analysis entries |
| Authored note, source deleted | Readable: provenance does not withdraw it; the source stays closed |
| Archive cut between barrier and purge | Its purpose is authorized by §14.5. Before serving, a proved restore applies tombstones and purges the covered originals, applies corrections and keeps authorized history. An unproved restore follows §14.6 and the applicable closure rules. A removal absent from an unproved log can fall in the warned-about gap. |
| Mixed segment merged while a purge is held | §9.3 authorizes it: built only from surviving input |
| Offline upgrade's comparison | Amendment 8 authorizes it, in its one transaction |
| Safety copy before a restore | §14.4 step 1 authorizes it |
| Send-only answer, same process holds source bytes | The answer under the send fence, the source bytes under the holder fence. Both must clear |
| Daemon thread as holder | Registered without a lease; clears by its own discard |
| Survivor that shares an index key with a deleted note | Usable after a fresh authorized unwrap ordered after the barrier, not from the old entry or a held reply |

## The findings of review 4

Review 4, SHA-256 `cc20e5d37a74ba239dc0fce8eba421b8bb6357c9bd032362a334c6f5da1b1b09`; draft 4, SHA-256 `6bb5273414c962d045c2e0834f66331e2ff90e24ceeeace80525b174073f8b4b`. All four repairs stand word for word; nothing else in the texts or on the page has changed since draft 4.

| F-A21 | Answer |
| --- | --- |
| -30 | OV2, Required; the rows C-11.2-3 and C-13.2-10; the bullet on them in Limits is gone |
| -31 | Evidence §4 |
| -32 | W-90 R2, Required |
| -33 | "For you" |
| -34 | A limit: Amendment 15's T180 opening gives no coverage of an interrupted delivery; W-90 does |

## The findings of review 3

| F-A21 | Answer |
| --- | --- |
| -20 | D4 §§11.2, 13.2; “Effects”; KMS-1, new-deletion run |
| -21 | T02 R; R2; R4; S-7 and ENC-1 (i), lease controls |
| -22 | S-7; KMS-1. C-15-4 follows S-7 |
| -23 | R1; W-90, the run with U2 |
| -24 | R3 |
| -25 | W-90; R4 |
| -26 | “For you” |
| -27 to -29 | “One base”; “Kept”; Limits |

**Departures.** The rest is word for word, fitted only to the sentence or cell around it.

| Place | What | Reason |
| --- | --- | --- |
| Evidence §4 | One general rule on unreachable states for all the changed tests; T02 R points to it | The coordinator's decision, against a fault that came back in -21 to -25 |
| KMS-1 (-22) | “If the implementation evicts the entry at commit …” is left out | S-7's control, run there, says it |
| R3 (-24) | “prove why and” is left out | The general rule says it |
| R2, R4 (-21) | The custody text stands in R4 and R2 uses its kinds. The restart text stands in R2; T02 R, S-7 and ENC-1 (i) run it | It would stand twice and four times |
| R3, last sentence | “Its output” became “The discarded act's output” | The new sentence before it changed what “Its” means |
| D4 §13.2 (-20) | The three sentences on replacement and regeneration stand after the sentence on the fence; “It” became “The barrier”, with “hub line” added | They would split that sentence |
| “For you” | “It can use … it already holds” now names the step and the part. Some sentences that the review left alone are shorter | The new words before it changed what “It” means; length |

**One pass through the tests.** For each step of W-90, R1 to R5, T02 R, S-7, ENC-1, KMS-1 and C-15-4 I asked whether a correct service can still pass that evicts at once, keeps no children, serializes its writer or has no holder of a key alone. Beyond the review, two steps failed:

| Place | Fault | Now |
| --- | --- | --- |
| T02 R | “the pending restriction” after a dead responder: where its end also clears the last holder, nothing need be pending | “any restriction that the cut leaves in force”, as in W-90 |
| KMS-1 | S-7's control ends with a fresh unwrap after clearance, which no service can do while the key store is down | That part runs once the key store is back |

The tables on the earlier reviews stand in drafts 2 and 3.

## Limits

- After the edits a script built the base, found every Old once in it and put the New texts in. It does not place texts without an Old. A few sentences stand twice, all as in draft 3. I read D4 §13.2 with §15 as one piece. I did not read the rest again, apart from the pass through the tests.
- No product test was run and no code was read. W-90 is specified only. F-A12-01, -02, F-B23-01 and -05 stay open in the code.
- **What would reopen it:** a shown way to prevent the late start without delaying the commit; a boundary that cannot order an effect against the barrier; a holder that cannot be registered before it opens content.
- The current lifetime obligations still apply. Holder clearance is evidence of custody ending. Physical erasure remains unproved. The new-deletion rule remains in force. KMS-1 and W-66 specify its checks, and F-B33-01 stays open until that evidence passes.
- At qualification show that no late private act can start on a check that lost its required session or registry authority or was invalidated by restart or restore. Where this cannot be shown, use a path that prevents the late start.
- **Other proposals.** In the latest drafts of 11, 16, 17, 19 and 20, listed below, a search for runs of five words found no shared Old text. Check the exact drafts and reconcile shared rules and evidence before a combined vote.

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
| `UPMS_D4_0_85_Amendment_21_Draft_3_2026-12-25.md` | `69db1c1469a2deed7934d74943bd803de88962e72e57fd3ba2353287534dc81e` |
| `UPMS_D4_0_85_Amendment_21_Sol_Review_3_2026-12-25.md` | `6223854e5fa5bece179d6a80f0c3e5fc11e2a22fc22ae5044573f3957aa1109b` |
| `UPMS_D4_0_85_Amendment_11_Draft_8_2026-12-25.md` | `8ee44cbf30bd9c5355a3be5e6221df0272d6bec255acff91bd6e18276b42f9e5` |
| `UPMS_D4_0_85_Amendment_16_Draft_11_2026-12-25.md` | `ab2f902843644ebd627a31bc55b72738cc498e0ad5f944d283ae445e40cef2dc` |
| `UPMS_D4_0_85_Amendment_17_Draft_4_2026-12-25.md` | `2adaae9248ff4f242ff37f1ffbfad4468b98b68d4b56ddc9d94421c458b12479` |
| `UPMS_D4_0_85_Amendment_19_Draft_4_2026-12-25.md` | `841ea67404dbcd4c8797d1740ecab64f5f6a83e6070ff969cc363c9c76e8236d` |
| `UPMS_D4_0_85_Amendment_20_Draft_4_2026-12-25.md` | `c52d3afd65a0b09151eb177188dfc109720ead477d7070cf549ea20ec1964fb9` |
