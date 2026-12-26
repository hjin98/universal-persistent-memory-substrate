# D4 0.85 · Amendment 21, draft 1: what a removal stops, and the one private act

25 December 2026 · Written by Claude (AI, Opus 5.6) · SSDP 7.2.1 · **PROPOSED: not ratified, not built.** Much of the wording is Codex's, from its reviews 6 and 7 of Amendment 15. Codex found draft 7 of that text to be two decisions. This is the second; the clock is Amendment 15. Codex checks this draft, then you decide.

# For you

When a deletion, correction or removal of words takes effect, ordinary use of the withdrawn material stops. **Should a paused part of the service be allowed to run one already checked calculation on material it already holds, before it learns of the change?** It must throw the result away privately. The removal takes effect without waiting for this part.

Today's rules call for dropping affected working copies of keys and opened data when a removal takes effect or before another release, depending on the copy. With this choice the service refuses any new check on those old copies at once. The copies may stay in memory until the parts holding them can clear them. **So the accepted rule becomes looser on emptying memory and stricter on use.**

A send already allowed to start may finish within its limits. An affected send still waiting to start is stopped. The service confirms the removal only after the decision is durable, affected holders have cleared their working material or exited, and no affected send is still running or able to begin. A hung part can hold up confirmation while the removal stays in force. Authorized history, backups and cleanup keep their own rules. Words already sent cannot be called back.

- **Yes (recommended)** adopts these rules for a future build.
- **No or blank** keeps today's removal rules.

**Not part of this vote:** the clock of at most 60 seconds (Amendment 15). You can vote on the two in either order.

The cost and frequency of late work have yet to be measured. This vote changes the rules for a future build. The program changes only after implementation, testing and acceptance.

# The texts, for the reviewer

D3, D4 and evidence. A yes ratifies Texts 1 to 4 together, Text 1 before the D4 text that realizes it. No meaning of D1 and no method of D2 changes. Apply either decision to its own clauses. Question 4 of D-223 comes into use only after its named annex, worker-end, D4 and evidence companions are ratified and its required checks pass. Each approved text needs its own implementation and acceptance before use. This text is no condition of question 4.

**SERIOUS CHALLENGE to D3, decided by the vote.** Core §12.4 and invariant D1 forbid every new affected derivation after a barrier. Stop a holder just after its final check and before the calculation, and commit the removal while it is stopped: on resumption the check alone cannot stop that calculation. No mechanism is shown that does, unless the commit waits. Text 1 permits one discarded act and nothing else. A path that can prevent the late start without delaying the commit may do so.

Each Old text stands once in its file and is the present text. “**+**” keeps it and adds the words. “[…]” is all between the two ends; `\|` is `|`.

## Text 1: the core and the annex (D3)

Old (Core §9.4):
> Restricted cleanup and audit transitions remain possible without re-serving content.

New:
> **+**
>
> **What a removal stops.** After commit, authorize each act against the current restriction for that act's purpose. Except for the strictly local act below, material withdrawn from that purpose cannot be newly opened, installed, handed on, published, released or made durable for it. Discard a late reply whose act is no longer authorized. Work expressly authorized for another purpose keeps its own eligibility, custody, time, closure and output rules. Its authority does not follow its inputs or outputs into a different use.
>
> **What may still finish.** For deletion, redaction and correction in Slice 1a-core, the commit does not wait for affected holders to stop or clear. A holder may start or finish at most one private act on affected material already in its own memory if it passed the final checks for that exact act and those exact inputs before commit. This act may unseal bytes locally with a key already in that memory. It grants no fresh acquisition or acceptance of a reply withdrawn for that act. No act under this permission may start once the holder learns of the commit or has acknowledged clearance. A late act can neither change shared state nor supply input to another act, an outside processor, a handoff, a reply, an index or a durable record. Discard its output privately at the first safe opportunity. Only for the affected-input rules of §§9.2, 10.1 and 12.4, invariant D1 and annex R5 does this act count as no new use or derivation. This permission changes only the removal check for that one private act. All applicable time, wait, session, restore and other checks still apply. It grants no new check, holder, input or effect. Confirmation still requires both clearances.

| Place | Old | New |
| --- | --- | --- |
| Core §9.4 | A release either crosses the controlled boundary before the barrier, or revalidates after it and is rejected if affected. | An affected send admitted before the barrier may finish under its existing limits. The barrier fences older affected rights that have not begun sending, and permits no new affected send under those rights. |
| Core §12.4, `serving_blocked` | No later release or new UPMS derivation can use the target; | The barrier rejects new affected releases and new affected derivations subject to §9.4's rules on admitted sends and the one discarded private act; |
| Core §15, invariant D1 | Barriers reject every later affected release and UPMS derivation, including | The barrier rejects new affected releases and new affected derivations subject to §9.4's rules on admitted sends and the one discarded private act, including |
| Core Amendment 1, question 4, the reason | When a removal’s barrier commits, the service blocks new affected releases and derivations. | The barrier rejects new affected releases and new affected derivations subject to §9.4's rules on admitted sends and the one discarded private act. |
| Core Amendment 1, T180 | Keep the existing retry rules for a restored cut. | **+** At a removal, observe the exact checked act starting or finishing after the cut, or prove prevention on that path without delaying the commit. Observe private disposal and no output to shared state, egress or durable records. Invoke both fences alone and together. At the shared deadline require `barrier_deadline_failed` from a live responder. For a stopped or dead responder, independently observe no acknowledgement and prove the pending restriction on retry or restart, while one holder remains. Reject a wrong holder or epoch acknowledgement and an unresolved old reply. Confirm only after observed lawful clearance. Run the failed supervisor, blocked channel and stalled interpreter separately while clearance is pending. |
| Annex R5 | Timing side channels are measured separately; no constant-time claim is made (§10.1). | **+** The discarded private act in core §9.4 supplies nothing to retrieval or its coverage. |

## Text 2: D4 §15

Old (D4 §15, end of the item on purge):
> until the KMS is qualified (R11 item 3; profile §3.6).

New:
> **+**
> - **Removals and opened material.** Core §9.4 gives what a removal stops, for which purpose, and the one private act.
>   - **The common rule.** Bind every protected input to its identity and applicable epoch. Check current authority at the boundary for the exact act. Preserve the recorded outcome of every proved lawful effect. On uncertainty reconcile under the existing rules before retrying.
>   - **Authority for each act.** It covers every input on which a UPMS-derived result depends. Authored provenance alone does not withdraw an authored record. Refresh or refuse a stale authorization. While a relevant cut is unresolved, refuse acts that it would prohibit. Resume those acts only after proving that the same cut rolled back and checking again. A reused position is no proof.
>   - **The one private act.** Resuming after a pause at a checked instruction may use its one allowance. Returning from a wait that requires a new check cancels the old allowance. This exception changes only removal authority. Apply the key and opened-content lifetime and eviction rules already in force, including any later ratified clock rule. No holder clearance grants a new right to send.
>   - **Cached entries.** At commit, invalidate the existing cache entries for the affected unit's data keys, the scope's index and hub keys, and the keys and decrypted copies of segments holding its affected representations. These entries may remain resident until the holder can discard them. They admit no new use. A still-authorized use of an affected key needs a fresh authorized unwrap. This changes no independent authority to handle a separately kept copy. Prove holder clearance separately before confirmation. Only core §9.4's exact prechecked private act may use an invalidated entry already held.
>   - **Effects.** Order the effective authorization of each opening, installation, handoff, publication, release and durable effect at the boundary that can enforce it against the barrier. A private-act check cannot admit an effect. Submission before a barrier never licenses an effect that the barrier disallows at that boundary. After submission determine its actual outcome under the existing commit and recovery rules. Preserve a proved lawful outcome. Uncertainty licenses no repeat or contrary decision. Ordering a prepared effect against the barrier does not wait for holder clearance. All existing preparation, regeneration, durability and post-commit confirmation steps still apply.

## Text 3: small places

| Place | Old | New |
| --- | --- | --- |
| Amendment 4, point 1 | `upmsd` accepts a drop acknowledgement only from […] a signal sent is not enough. | Register each holder before it can receive or open a covered key or protected content, and order that authorization against the barrier. This applies even without a lease. Bind clearance to the holder's identity and the affected barrier epoch. Accept clearance only after that holder has discarded the affected keys and content, cancelled its unused affected checks and prevented use or installation of late replies, or after its own confirmed exit. A parent's exit proves only the parent's clearance. The send fence alone covers fixed send-only bytes bound to a particular release right. Those bytes may only be sent under that right. They cannot be rebound, reused for computation or used to create a reply. A fenced right can never send them. The same holder's source bytes and private acts stay under the holder fence. Until both fences clear, continue the applicable restriction on affected releases across retries and restart. `upmsd` may end the process. A closed connection or a signal sent is not enough. |
| Amendment 4, point 1 | for the send owners and for the workers. | for the send owners and for the holders, workers included. |
| D4 §9.6, A | The cache is also dropped at shutdown and, for a segment, at any barrier affecting it | The cache is also dropped at shutdown, and a barrier immediately invalidates the entry of an affected segment (§15, “Cached entries”) |
| D4 §10.3, step 1 | Estimates, counts and continuation offers use only eligible statistics (D2 §7.2 item 3). | **+** The discarded private act in core §9.4 supplies nothing to retrieval or its coverage. |
| D4 §15 | drops from the cache, before any new release, the unwrapped index and hub keys of its scope and the keys of every segment holding a representation of it (core §14.2: "barrier invalidation before any new release"). | immediately invalidates the cached index and hub keys of its scope and the keys and decrypted copies of every segment holding a representation of it (core §14.2; “Cached entries” below). |
| D4 §15 | and drops them at any barrier on their unit (core §14.2). | and a barrier on their unit immediately invalidates them (core §14.2; “Cached entries” below). |
| D4 §15 | Nothing reads a purged unit, and each earlier backup | The live instance never uses the purged unit's key. A separately saved copy may be handled only under the authorized backup, isolated verification or closed-restore rules for that copy. Each earlier backup |
| D4 §24, R-45 | Nothing reads such a key, and a backup that holds | The live instance never uses the purged unit's key. A separately saved copy may be handled only under the authorized backup, isolated verification or closed-restore rules for that copy. A backup that holds |

**Kept:** R-45's condition for reopening and the purge and inventory steps; core §14.2's “barrier invalidation before any new release”, which speaks of use and release and not of emptying memory; D4 §13.2 whole, with its fence “over an affected scope” and its transition for a right still in `held`; every rule on 60 s.

## Text 4: evidence

| Place | Old | New |
| --- | --- | --- |
| S-7 | and are dropped at any barrier on their unit; | and a barrier on their unit immediately invalidates affected cache entries (D4 §15, “Cached entries”); |
| S-7, exercise | and across a barrier; | and across a barrier. Before holder clearance, prove new checks reject the old affected entries, including on an otherwise eligible survivor that shares a key. After clearance prove the permitted survivor reopens with a fresh unwrap, the withdrawn use is refused, and the wrapped key survives where required; |
| S-7, mutant | a key cache without the barrier drop; | A new check admits an invalidated entry, or its old private check admits any second act or effect; |
| ENC-1 (e), oracle | the affected segment dropped from the cache at the barrier; | Before holder clearance, prove new checks reject the old affected entries, including on an otherwise eligible survivor that shares a key. After clearance prove the permitted survivor reopens with a fresh unwrap, the withdrawn use is refused, and the wrapped key survives where required; |
| ENC-1 (i), oracle | the barrier removes the scope's index and hub keys and the affected segments' keys from every cache before the next release while their wrapped forms remain, | the barrier immediately invalidates the scope's index and hub keys and the affected segments' keys in every cache. Before holder clearance, prove new checks reject the old affected entries, including on an otherwise eligible survivor that shares a key. After clearance prove the permitted survivor reopens with a fresh unwrap, the withdrawn use is refused, and the wrapped key survives where required, |
| ENC-1, mutants | a cache surviving a barrier; | A new check admits an invalidated entry, or its old private check admits any second act or effect; |
| ENC-1, mutants | a derived key kept through a barrier; | a derived key used on a new check after a barrier that invalidated it; |
| §8, D1 | \| T02, I-2, T13, T156 \| | \| T02, I-2, T13, T156, W-90 \| |
| §8.1 | T13 (c), BK-1, BK-8, BK-11 \| | T13 (c), BK-1, BK-8, BK-11, W-90 \| |
| C-3.2-9 | Workers receive data keys only for units their job names \| S-7 \| | Workers receive data and derived keys only for their attempt's named inputs \| S-7 and ENC-1(i), as amended \| |
| C-9.6-5b | Cache dropped at shutdown and, per segment, at a barrier | Cache dropped at shutdown; affected entries invalidated at once by a barrier, proved before and after holder clearance as in ENC-1(e) |
| C-15-4 | dropped at any barrier on the unit | affected entries invalidated at once by a barrier on the unit, proved before and after holder clearance as in S-7 |
| C-15-11 | dropped from caches by a barrier on a unit of their scope before any new release, | affected cache entries invalidated at once by a barrier on a unit of their scope, proved before and after holder clearance as in ENC-1(i), |

The empty note of C-13.2-14 and a line under the table of §8 get: “The new holder and restart obligations are specified by the removal witness pending execution.” The witness is W-90. The existing sender cases still count for sender duties. In the C rows above “covered” and “structural” hold for the unchanged duties only. Evidence §4.10 adds:

> | W-90 | Core §§9.4, 12.4, 15 (D1), 15.1; D4 §§13.2, 15; Amendment 4 point 1; T02 | What a removal stops | The parts below, with real processes. The named points `use.after_check` (before the act starts or is submitted), `use.mid_act` and `use.after_submit` are each armed for one named act; §2.3 lists them, here if Amendment 15 has not | As stated with each part. Every gate is shown to have fired. Effects are counted from bytes and durable records. A control that must succeed stands beside each refusal. For a stopped or dead responder, independently observe no acknowledgement and prove the pending restriction on retry or restart. Success requires an observed lawful effect or confirmation at the named boundary | As stated there |

> | Part | What is done | Required | Fault caught |
> | --- | --- | --- | --- |
> | R1 Order at the boundary | Commit a barrier between the check and a private act, and during that act. For the log append, the SQL commit and the publication commit it before and after submission. Hold a submission until after the barrier before the effect can take hold | The one private act may run and is discarded; the next check refuses. Unsubmitted: no effect. Submitted: the outcome is established independently. Require refusal for an affected effect, and separately preserve a proved pre-barrier effect | A check that covers two acts; a submission taken as permission |
> | R2 Removal | In a worker, its child and a daemon thread, hold a checked act before its start, and separately during it, and hold one in a wait that requires a new check. Commit a removal, then resume. Try each affected effect of core §9.4, also from an old snapshot, a late key reply and a stored result with a live key. Lose the commit's reply; roll back and reuse the position; restart | The observations of core T180, for each holder separately. Refuse a new affected effect at its controlling boundary. Preserve a proved lawful pre-barrier effect and allow an already admitted send under its existing limits. The act after the wait is refused. Acts that the cut would prohibit resume only after its proved rollback and a new check | A commit that waits; a second act; output kept; only the output's key looked at; a position taken as proof |
> | R3 Other purposes | After a removal: a history read of a corrected revision; search by vector after a language-tag correction; a note whose source is deleted; T145's merge with a purge held; the archive cuts of BK-1 and one between barrier and purge; the archive before a restore; Amendment 8 T16(a) U3 and U4 and its comparison; a proved and an unproved restore. Offer an output of each to ordinary reading. When Amendment 15 also applies, repeat with opened material expired | Require fresh authorized history and unaffected vectors after clearance. Require the authored note without the deleted source. Compare the full survivor merge and its pruning to T145. Verify both a cut already holding a blocked unit and a cut overtaken during copying, the pre-restore safety copy, and Amendment 8's private verification and comparison. Preserve each path's pins, exact comparison and closures. Before serving, a proved restore purges units covered by restored deletion tombstones, including redaction originals, and applies restored corrections while preserving their authorized history. An unproved restore follows its existing containment rules | A rule that blocks authorized work, or carries its authority into another use |
> | R4 Holders | T02 (a) with a sender that holds only the fixed bytes, then one that also holds source text or an unused check. A thread without a lease; a holder that only receives a key; a child whose parent has exited, or proof that none outlives it | Refuse a new affected effect at its controlling boundary. Preserve a proved lawful pre-barrier effect and allow an already admitted send under its existing limits. Hold the fixed bytes alone under the now-fenced right and observe confirmation and zero affected bytes; the sender gets `release_revoked`. With source bytes or an unused check also held, require pending failure at the shared deadline and after restart until that holder clears. Present a wrong holder and a wrong epoch separately. Release a late reply and prove it is neither accepted nor installed. Observe disposal or the holder's own exit, then lawful confirmation | The holder excused with its answer; a parent's exit counted for its child; fixed bytes sent under another right |
> | R5 Rights | Remove a source of a finished answer: with its right unused, and with its send already admitted under §13.2. End a worker at the barrier (W-41) | The affected unused right is refused even after clearance; the admitted send finishes; the worker's own confirmed exit clears it | Clearance taken as a new right to send; an admitted send cut off |

The F-A12-04 and F-D3-14 mappings and executions remain due before qualification.

## With other proposals

- **Amendment 15 first.** Put in every edit above as it stands; the two share no Old text. Leave out “The common rule”, which then already stands in §15, and the clause on §2.3 in W-90.
- **This text first.** Amendment 15 goes in later as it stands, without its “common rule”; its §2.3 row then lists the named points. Until then every clock rule, KMS-1, C-15-10 and the outage item of §15 stay as accepted.
- With both in force, run the combined time and removal cases too: U2 and R1, U7 and R5, R3 with expired material.
- **All others.** In the drafts listed under “Lineage” a search for runs of five words found no shared Old text. It covers those drafts only. Check the exact drafts and reconcile their effects before a combined vote.

## The rule against ten cases

| Case | Result |
| --- | --- |
| Fresh history read of a corrected revision | Allowed after clearance under current authorization: §12.3 withdraws current use, not history |
| Language-tag correction, vectors | Usable: §12.3 withdraws only older analysis entries |
| Authored note, source deleted | Readable: provenance does not withdraw it; the source stays closed |
| Archive cut between barrier and purge | Its purpose is authorized by §14.5. A proved restore purges before serving; an unproved one follows §14.6 |
| Mixed segment merged while a purge is held | §9.3 authorizes it: built only from surviving input |
| Offline upgrade's comparison | Amendment 8 authorizes it, in its one transaction |
| Safety copy before a restore | §14.4 step 1 authorizes it |
| Send-only answer, same process holds source bytes | The answer under the send fence, the source bytes under the holder fence. Both must clear |
| Daemon thread as holder | Registered without a lease; clears by its own discard |
| Survivor that shares an index key with a deleted note | Usable after a fresh authorized unwrap, not from the old entry |

## The findings of review 7

| F-A15 | Answer |
| --- | --- |
| -64 | The challenge; core §9.4; “The one private act” |
| -67 | “Cached entries”; §§9.6, 15; R-45; S-7; ENC-1; three C rows |
| -68 | “Effects”; Amendment 4 point 1; R2, R4; §8, C-13.2-14 |
| -69 | R3 (from U5); the W-90 row; core T180. The rest: Amendment 15 |
| -70 | This text is part (b), with its bridge, ballot and common rule |
| -71, -72 | Limits; “With other proposals” |
| -65, -66 | Amendment 15 |

**Departures.** The rest is word for word, fitted only to the sentence or cell around it.

| Finding | Departure | Reason |
| --- | --- | --- |
| -64 | Its sentences for “One check” stand in “The one private act” | “One check” is in Amendment 15, and this text must stand alone |
| -67 | “Cached entries” stands in full once; §9.6 and the other sentences of §15 carry the effect and point to it. The three C rows point to the proofs in S-7 and ENC-1 | It would stand four and six times |
| -67 | The second ENC-1 mutant is kept for derived keys | It is its own case there |
| -68 | R2 takes the two sentences of the Required text on effects and core T180 for the rest; R4 has it whole | R2 tests acts, R4 clearance |
| -69 | KMS-1, C-15-10 and the markers are changed only in Amendment 15; W-90 defines its markers if needed | One Old text cannot stand in both |
| -70 | The parts are R1 to R5 of a new row, W-90 | “their own removal witness”; U1 to U10 are T180's |

## From draft 7 to the two texts

Every edit, rule and test of draft 7 stands in Amendment 15, here, or in this table.

| Draft 7 | Now | Reason |
| --- | --- | --- |
| Page with one vote for both | Two ballots | -70 |
| “Choice 1 ratifies … D-223 requires them” | The sentences on D-223 | -70 |
| “At submission admit each covered effect …”; “An effect may finish late once admitted …” | The rule on admission (15) | -65 |
| “Work that needs more than 60 s consists of several attempts” | “One check” (15) | -66 |
| R-14 “A key withdrawn by the KMS goes out of use”; A15 “ends use at the lease deadline” | The new cells (15) | -66 |
| “The barrier's ordering does not wait for a helper, a key store or a worker” | “Effects”, end | -68 |
| “for that use” in the cache rows; “for serving” in §15 and R-45 | “Cached entries”; “never uses” | -67 |
| “Bound inputs”, first sentences | The common rule | -70 |
| KMS-1 and C-15-10 worked around Amendment 14 | Whole cells (15) | -69 |
| “A missing reply is no success” | The sentence on a stopped or dead responder | -69 |
| “Cross time and barrier cuts independently” | Combined cases only with both | -70 |
| U8 “independently compare the binding, entry, decision, result, receipt, hold and part where applicable. Require zero or one effect as the recorded outcome warrants” | **Missing in draft 8 of Amendment 15, by my mistake** | Review 7 (-66) adds to U8 and does not replace this. Draft 8 was already handed over, so I did not change it. The two sentences belong back in its next draft |
| Case “Key service fails during a use” | §15's outage item and KMS-1 (15); replaced above by the shared key | It is a clock case |
| Tables of findings -24 to -63, departures from review 6 | Not repeated; they stand in draft 7 | History |
| “shares no Old text with the drafts” | “Check the exact drafts …” | -72 |

## Read-through and limits

- I read this text whole once against the repairs, and the retained sentences around each Old text. A script put it in alone, and before and after Amendment 15: every edit applied, and both orders gave the same result. I read the rows that both texts touch in that result.
- No product test was run and no code was read. W-90 is specified only.
- D4 §13.2's fence is scope-wide and can stop a send whose own source is unaffected. Core §9.4's “older affected rights” is read so for this slice; D4 stays stricter.
- Neither a timeout nor eviction proves that the host erased copies.
- Whether a new deletion can commit while the key store is down stays open (F-B33-01). F-A12-01, -02, F-B23-01 and -05 stay open in the code.
- **What would reopen it:** a shown way to prevent the late start without delaying the commit; a boundary that cannot order an effect against the barrier; a holder that cannot be registered before it opens content.

## Lineage

| File | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |
| `UPMS_Core_6_34_Amendment_Draft_6_2026-12-25.md` | `86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4` |
| `UPMS_Owner_Ratification_Core_6_34_Amendment_1_2026-12-25.md` | `6d3df725bc2000679bf87eac571f4515cc4df767bcb6f8b91edcc686779d1de7` |
| `UPMS_D4_0_85_Amendment_3_2026-12-23.md` | `221a74ab1c06411a1ea1c52a13d8bf2fca75754c47995e75ddfc1b382373b729` |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` |
| `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` |
| `UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md` | `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad` |
| `UPMS_D4_0_85_Amendment_15_Draft_7_2026-12-25.md` | `9e838ac427f2381e566a0a254ca03ff7196f2f56d57d52ac37dd91dedfc71d76` |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_7_2026-12-25.md` | `61f5a52961b7d76d356ed6a37458ad4a0dd635daa528b77b10e4b86808d93a4f` |
| `UPMS_D4_0_85_Amendment_15_Draft_8_2026-12-25.md` | `68c3c15c6da2cb883512d570b4081b231461a4602dfad1d334b1dbb13cd22dce` |
| `UPMS_D4_0_85_Amendment_11_Draft_8_2026-12-25.md` | `8ee44cbf30bd9c5355a3be5e6221df0272d6bec255acff91bd6e18276b42f9e5` |
| `UPMS_D4_0_85_Amendment_14_Draft_11_2026-12-25.md` | `2e1f2b201049fc785170f15316ccec469779ef6bafd912718d83a3fdf27c0410` |
| `UPMS_D4_0_85_Amendment_16_Draft_11_2026-12-25.md` | `ab2f902843644ebd627a31bc55b72738cc498e0ad5f944d283ae445e40cef2dc` |
| `UPMS_D4_0_85_Amendment_17_Draft_4_2026-12-25.md` | `2adaae9248ff4f242ff37f1ffbfad4468b98b68d4b56ddc9d94421c458b12479` |
| `UPMS_D4_0_85_Amendment_19_Draft_2_2026-12-25.md` | `4176257307c593d8ef5f3cdf1670dcd475d4b60581747792fbedfd13072918a0` |
| `UPMS_D4_0_85_Amendment_20_Draft_1_2026-12-25.md` | `43c0636b2e36626cb0ea561ee1b36a249ad3b1a99c16b5cc279dfc7ad81d4f2c` |
