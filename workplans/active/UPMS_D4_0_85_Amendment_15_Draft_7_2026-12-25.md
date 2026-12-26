# D4 0.85 · Amendment 15, draft 7: what a removal stops, and the check before each use

25 December 2026 · Written by Claude (AI, Opus 5.6) · SSDP 7.2.1 · **PROPOSED: not ratified, not built.** Much of the wording is Codex's, from its review 6. It replaces drafts 1 to 6, which did not pass review. Codex checks this draft, then you decide.

# For you

**One vote, on rules for a future build.** When a deletion takes effect, the old note stops being available for ordinary use. A correction stops ordinary use of the old version as the current note. Removing part of a note stops ordinary use of the original and leaves the retained words in a replacement. A paused part of the service may already hold the affected material and have passed the checks for one calculation. **May that calculation still run before it learns of the change, with its result kept private and thrown away?**

- **1 = yes (recommended).** The removal need not wait for paused parts. The price of the new checks: work can be slower or refused. A very long note can stay out of the index; search then says what it did not check. Restores and upgrades can stay unfinished.
- **2 = no. A blank counts as 2.** Nobody has shown how to stop such a calculation without making your removal wait. All the new rules wait, the clock too. Today's rules and known gaps stay.

For choice 1, start one clock just before the first request for a key, making a key or using a key or opened copy, even if it is already in memory. Check before each use and again after waiting. The clock runs while the machine sleeps. The two archive keys may still do their archive jobs without that check. A checked act may start or finish late if paused. A finished answer may still go out if current checks allow sending. A save that has already committed stands.

**With either choice.** A send already cleared to begin can finish within its existing limits. A ready answer on a now-blocked send right is stopped. The service confirms only once the decision is saved and it has proof that the parts of the service still holding the withdrawn material have let it go or stopped, and that no affected send is still going on. A corrected version may still be read in authorized history. Authorized backups and cleanup follow their own rules.

Bytes already sent cannot be called back. A hanging program can keep old words in memory.

**Not measured:** how often or how long such calculations run late, and what the checks cost.

Choice 1 changes no program until it is built, tested and accepted.

# The texts, for the reviewer

D3, then D4 and evidence. Choice 1 ratifies Texts 1 to 4 together. D-223 requires them before question 4 of the core's Amendment 1 may be used. Choice 2 or a blank ratifies none. No meaning of D1 and no method of D2 changes.

**SERIOUS CHALLENGE to D3, decided by the vote.** Core §12.4 and invariant D1 forbid every new derivation after a barrier. No mechanism is shown that keeps a stopped helper from starting a calculation it has already checked, unless the commit waits for it. Text 1 permits one discarded act and nothing else. A path that can prevent the late start without delaying the commit may do so.

Each Old text stands once in its file and is the present text. “**+**” keeps it and adds the words. “[…]” is all between the two ends; `\|` is `|`.

## Text 1: the core and the annex (D3)

Old (core §9.4):
> Restricted cleanup and audit transitions remain possible without re-serving content.

New:
> **+**
>
> **What a removal stops.** After commit, authorize each act against the current restriction for that act's purpose. Except for the strictly local act below, material withdrawn from that purpose cannot be newly opened, installed, handed on, published, released or made durable for it. Discard a late reply whose act is no longer authorized. Work expressly authorized for another purpose keeps its own eligibility, custody, time, closure and output rules. Its authority does not follow its inputs or outputs into a different use.
>
> **What may still finish.** For deletion, redaction and correction in Slice 1a-core, the commit does not wait for affected holders to stop or clear. A holder may start or finish at most one private act on affected material already in its own memory if it passed the final checks for that exact act and those exact inputs before commit. This act may unseal bytes locally with a key already in that memory. It grants no fresh acquisition or acceptance of a reply withdrawn for that act. No act under this permission may start once the holder learns of the commit or has acknowledged clearance. A late act can neither change shared state nor supply input to another act, an outside processor, a handoff, a reply, an index or a durable record. Discard its output privately at the first safe opportunity. Only for the affected-input rules of §§9.2, 10.1 and 12.4, invariant D1 and annex R5 does this act count as no new use or derivation. The clock, other fences and closures, and confirmation after both clearances still apply.

| Place | Old | New |
| --- | --- | --- |
| Core §9.4 | A release either crosses the controlled boundary before the barrier, or revalidates after it and is rejected if affected. | An affected send admitted before the barrier may finish under its existing limits. The barrier fences older affected rights that have not begun sending, and permits no new affected send under those rights. |
| Core §12.4, `serving_blocked` | No later release or new UPMS derivation can use the target; | The barrier rejects new affected releases and new affected derivations subject to §9.4's rules on admitted sends and the one discarded private act; |
| Core §15, invariant D1 | Barriers reject every later affected release and UPMS derivation, including | The barrier rejects new affected releases and new affected derivations subject to §9.4's rules on admitted sends and the one discarded private act, including |
| Core Amendment 1, question 4, the reason | When a removal’s barrier commits, the service blocks new affected releases and derivations. | The barrier rejects new affected releases and new affected derivations subject to §9.4's rules on admitted sends and the one discarded private act. |
| Core Amendment 1, question 4, choice 1 | (recommended)** \| An attempt starts when the work sets its deadline, before requesting or making its first stored-content key. | (recommended)** \| An attempt starts when the work sets its deadline, immediately before its first covered key request, creation or use, including use of an opened copy. |
| Core Amendment 1, “Attempt” | \| Attempt \| An attempt starts when the work sets its deadline, before requesting or making its first stored-content key. | \| Attempt \| An attempt starts when the work sets its deadline, immediately before its first covered key request, creation or use, including use of an opened copy. |
| Core Amendment 1, §14.2 | Before first requesting or making a stored-content key, set the attempt deadline at most 60 seconds ahead. | An attempt starts immediately before it first requests, makes or uses a stored-content key or anything opened with one, a cache hit included. Its deadline is set then, at most 60 seconds ahead. |
| Same | Every opened copy and derivative keeps the earliest input deadline. Only independently reopened, currently authorized material in a new attempt gets a new lifetime. | Every opened copy and uncommitted derivative keeps the earliest of its attempt deadline and its applicable input deadlines. Only independently reopening currently authorized stored content under its governing publication or commit rule can renew protected work. Sealing, verification and committing an intermediate staging record renew nothing. |
| Same | Only the per-archive key and its recovery key may last for that archive operation. | Only the archive content key and the recovery private key are exempt from time and unreadable-clock refusals when used for their authorized archive operations. |
| Core Amendment 1, T180 | with all barrier and release checks still in force. | **+** Observe the exact checked act starting or finishing after the cut, or prove prevention on that path without delaying the commit. Observe private disposal and no output to shared state, egress or durable records. Invoke both fences alone and together. At the shared deadline require `barrier_deadline_failed` from a live responder. If it cannot answer, observe no acknowledgement and verify the pending fence after restart while one holder remains. Reject a wrong holder or epoch acknowledgement and an unresolved old reply. Confirm only after observed lawful clearance. Run the failed supervisor, blocked channel and stalled interpreter separately. Compare authorized restart with restore and upgrade holds and registry-session loss. Require an unrelated allowed request after an authorized restart. Observe expiry, any stop request, any exit, and first further use independently. |
| Annex R5 | Timing side channels are measured separately; no constant-time claim is made (§10.1). | **+** The discarded private act in core §9.4 supplies nothing to retrieval or its coverage. |
| Annex R11, item 1 | caches (§14.2: at most 60 s) | caches (used and dropped under core §14.2) |

## Text 2: D4 §15

Old (D4 §15, end of the item on the recovery key pair):
> A new recovery key pair applies to later archives only, and the earlier ones keep their key.

New:
> **+**
> - **Use of keys and opened content.** Core §14.2 (Amendment 1) gives the check, the one start of the 60 s and what renews them. Core §9.4 gives what a removal stops, for which purpose.
>   - **Covered** are every key that protects stored memory or anything derived from it, and all that is opened with one, in every process, restore, archive and upgrade included: protected fields, registry values, stored plans and results too. A key is not covered in its use to wrap other keys, to authenticate the log, the server or tokens, or to sign archives. A caller's input has no deadline of its own.
>   - **One check for each act.** Before each use, and again after each wait, the holder checks the deadline and the authorization of the act (“Bound inputs”). A check covers one act and no later handoff or submission. Work that needs more than 60 s consists of several attempts. Each reopens its inputs, or takes a cached copy with the deadline that the copy already has.
>   - **Bound inputs.** Bind each covered input to its identity and applicable epoch. Check current authorization for the particular act, including every input on which a UPMS-derived result depends. Authored provenance alone does not withdraw an authored record. Refresh or refuse a stale authorization. While a relevant cut is unresolved, refuse acts that it would prohibit. Resume those acts only after proving that the same cut rolled back and checking again. A reused position is no proof.
>   - **Cached entries.** A barrier immediately invalidates affected cache entries for that use. Prove actual holder clearance separately before confirmation. A delayed drop is no permission to use an invalid entry.
>   - **Effects.** Order the effective authorization of each opening, installation, handoff, publication, release and durable effect at the boundary that can enforce it against the barrier. At submission admit each covered effect only on its own final check that the deadline still lies ahead. A private-act check cannot admit an effect. Submission before a barrier never licenses an effect that the barrier disallows at that boundary. After submission determine its actual outcome under the existing commit and recovery rules. Preserve a proved lawful outcome. Uncertainty licenses no repeat or contrary decision. An effect may finish late once admitted before its deadline, subject to the barrier ordering. The barrier's ordering does not wait for a helper, a key store or a worker to answer.
>   - **A finished answer.** Once all bytes and sources are fixed, the answer becomes send-only after a successful check of the still-live attempt and all input deadlines. Later handoff and send of those exact bytes need no key-time check. They still need current rights, a live session, applicable registry authority and §13.2 admission and fences.
>   - **A refusal for time.** A time refusal alone adds reason `key_deadline`. If no entry exists it binds no request. If an entry exists it leaves the request pending until the existing decision rules can run. If entry existence is unknown, reconcile it before claiming no binding or retrying an effect. After commit it preserves the result and receipt identities and reports blocked delivery when needed. In `--reissue` use the dependency refusal for the blocked step, retain the unresolved hold and never claim the replacement is lost on this ground. In `upms upgrade` use `schema_unsupported{reason:key_deadline}` for a pre-commit time refusal and keep the batch and recovery-mark rules. In Amendment 3's lost-part check leave the part and job in place for retry.

## Text 3: small places

| Place | Old | New |
| --- | --- | --- |
| Amendment 4, point 1 | `upmsd` accepts a drop acknowledgement only from […] a signal sent is not enough. | Register each holder before it can receive or open a covered key or protected content, and order that authorization against the barrier. This applies even without a lease. Bind clearance to the holder's identity and the affected barrier epoch. Accept clearance only after that holder has discarded the affected keys and content, cancelled its unused affected checks and prevented use or installation of late replies, or after its own confirmed exit. A parent's exit proves only the parent's clearance. The send fence alone covers fixed send-only bytes bound to a particular release right. The same holder's source bytes and private acts stay under the holder fence. Until both fences clear, continue the applicable restriction on affected releases across retries and restart. `upmsd` may end the process. A closed connection or a signal sent is not enough. |
| Amendment 4, point 1 | for the send owners and for the workers. | for the send owners and for the holders, workers included. |
| Amendment 4, point 1 | held for at most the key-cache bound of 60 s and revoked | used under §15 and revoked |
| Amendment 4, point 1 | A lease ends with its use, and […] key or its plaintext then exits. | A lease ends with its use, at its own earlier limit or at the deadline of §15, whichever is first. The worker then drops the key and its plaintext at the first safe opportunity, or exits. |
| D4 §9.6, index keys | cached unwrapped for at most 60 s, like a data key (§15) | cached unwrapped and used like a data key (§15) |
| D4 §9.6, A | **Every decrypted copy expires at most 60 […] (§24 reading R-14); | **Every decrypted copy is used under §15, “Use of keys and opened content”**, however often it is used. After its deadline a segment is used again only by unwrapping its key anew and decrypting it again; |
| D4 §9.6, A | The cache is also dropped at shutdown and, for a segment, at any barrier affecting it | The cache is also dropped at shutdown, and a barrier immediately invalidates the entry of an affected segment for that use |
| D4 §10.3, step 1 | Estimates, counts and continuation offers use only eligible statistics (D2 §7.2 item 3). | **+** The discarded private act in core §9.4 supplies nothing to retrieval or its coverage. |
| D4 §14.4 step 3, `--reissue` | and a new `execute_at` for a bulk deletion. | **+** “A refusal for time” (§15) applies to each step. |
| D4 §9.6, process memory | Unwrapped keys and decrypted copies live at most 60 s (§15; the cache above). | §15 limits the use of unwrapped keys and decrypted copies, not their presence in memory. |
| D4 §15 | are cached unwrapped for at most 60 s from their unwrap like data keys | are cached unwrapped and used like data keys |
| D4 §15 | drops from the cache, before any new release, the unwrapped index and hub keys of its scope and the keys of every segment holding a representation of it (core §14.2: "barrier invalidation before any new release"). | immediately invalidates for that use the cached index and hub keys of its scope and the keys of every segment holding a representation of it (core §14.2; “Cached entries” below). |
| D4 §15 | caches unwrapped keys for at most 60 s and drops them at any barrier on their unit (core §14.2). | caches unwrapped keys under “Use of keys and opened content” below; a barrier on their unit immediately invalidates them for that use (core §14.2). |
| D4 §15 | Nothing reads a purged unit, and each earlier backup | The live instance never opens a purged unit's key for serving. A saved copy may be handled only by the authorized backup, verification or closed-restore path for that copy. Each earlier backup |
| D4 §15, last item | - KMS unavailable: new unwraps are denied, so new reads of affected payloads | - If the key store is unavailable, a step that needs a fresh unwrap gets the applicable dependency refusal with reason `kms`. Already opened authorized material follows the ordinary time and barrier checks. A finished answer follows the release rules above. Reads that need such an unwrap |
| D4 §15, last item | purge may remain incomplete and is reported (core §13). | every committed barrier stays in force and incomplete purge is reported (core §13). A new restriction and its result follow §14.2. |
| D4 §18, `payload_unavailable`, end (Amendment 13) | For a bare-zh correction, §12.3 gives the retryable classification refusals and their reasons. | **+** `key_deadline`: a refusal for time (§15). |
| Amendment 8, §18 | A refusal of `upms upgrade` adds `reason` | A refusal of `upms upgrade` adds `reason`, `key_deadline` for time (§15) |
| D4 §24, R-14 | Core §14.2's "≤ 60 s TTL" applies […] with the latency cost reported | Core §14.2's 60 s limit the use of keys and copies, not their presence, and count from the start of the attempt (§15). A background refresh is a new attempt that reopens its source. A finished answer follows D4 §15 and the release rules it cites \| A key withdrawn by the KMS goes out of use; absence from memory cannot be promised \| None beyond §15 |
| D4 §24, R-45 | Nothing reads such a key, and a backup that holds | The live instance never opens a purged unit's key for serving. A saved copy may be handled only by the authorized backup, verification or closed-restore path for that copy. A backup that holds |
| Amendment 9, A15, reason | §9.6 makes a worker exit that still holds a key past its time. | D4 §15 ends use at the lease deadline. This rule resumes work after the process is proved to have exited. |
| Profile 0.60, “Key cache” | At most 60 s, with barrier | Used under D4 §15, with barrier |

## Text 4: evidence

| Place | Old | New |
| --- | --- | --- |
| §2.3 | `barrier.before_ack`, | `barrier.before_ack`, `use.in_wait`, `use.after_check` (before the act starts or is submitted), `use.mid_act`, `use.after_submit`, each armed for one named act, |
| S-7 | unwrapped keys live at most 60 s and are dropped at any barrier on their unit; | unwrapped keys pass no check after their deadline, and a barrier on their unit immediately invalidates affected cache entries for that use (D4 §15); actual holder clearance is proved separately before confirmation; |
| S-7, mutant | a key cache without the barrier drop; | a cached key used after a barrier that withdraws that use; |
| ENC-1 (e) | a refresh whose decryption is stalled 50 s after its unwrap and the KMS revoked 1 s after the unwrap; | hold the refresh across the measured attempt deadline and run a separate in-time control, the KMS revoked 1 s after the unwrap; |
| ENC-1 (e), oracle | the affected segment dropped from the cache at the barrier; | a barrier immediately invalidates affected cache entries for that use, and actual holder clearance is proved separately before confirmation; |
| ENC-1 (e), oracle | every decrypted copy gone within 60 s […] is used only until that deadline; | a live hit uses its unchanged deadline; after expiry a new check refuses and the entry leaves at the first safe opportunity; fresh use after expiry needs an independently authorized reopen, whose unwrap the KMS logs; with the KMS revoked, a refresh that ends late is discarded and one that ends in time is used under its own deadline; |
| ENC-1 (i), oracle | no cached copy of any derived key is […] from every cache before the next release while | a live hit uses its unchanged deadline; after expiry a new check refuses and the entry leaves at the first safe opportunity (introspection); a denied refresh installs nothing and extends no deadline; the barrier immediately invalidates the scope's index and hub keys and the affected segments' keys in every cache for that use, a delayed drop is no permission to use an invalid entry, and holder clearance is proved separately before confirmation, while |
| ENC-1, mutants | a copy used after its unwrap's deadline; | a new check accepts expired material; |
| ENC-1, mutants | a derived key cached indefinitely while refreshed periodically; | a refresh extends an existing copy's deadline; |
| ENC-1, mutants | a cache surviving a barrier; | an invalidated cache entry used after a barrier; |
| ENC-1, mutants | a derived key kept through a barrier; | a derived key used through a barrier that withdraws that use; |
| KMS-1 | Stop the KMS; read payloads; commit a deletion barrier; restart the KMS | Commit a barrier before the outage. During the outage require refusal of a needed fresh unwrap, successful authorized use of a live independent hit, refusal of a new check after its deadline, continued enforcement of the committed barrier, and incomplete purge reporting. After recovery require a fresh authorized success. Mark these duties specified until exercised. A new barrier during full outage remains open under F-B33-01 and requires its own setup and oracle; until then “still commits” in the next cell means that this earlier commit stands |
| KMS-1, mutant | Serving cached plaintext past 60 s; | A new check accepts expired plaintext; |
| C-15-10 | \| C-15-10 \| | \| C-15-10 \| Specified until exercised, in place of “covered”; the barrier is committed before the outage (KMS-1), and a new barrier during full outage remains open under F-B33-01. |
| Amendment 9, W-41 | one process ends at its lease's deadline, one at a barrier, | expire one lease, prove its next use refused, then make the process exit and observe that exit before reassignment; one process ends at a barrier, |
| §8, D1 | \| T02, I-2, T13, T156 \| | \| T02, I-2, T13, T156, T180 \| |
| §8.1 | \| S-7, KMS-1, T13 (c), BK-1, | \| S-7, KMS-1, T180, T13 (c), BK-1, |
| C-3.2-9 | Workers receive data keys only for units their job names \| S-7 \| | Workers receive data and derived keys only for their attempt's named inputs \| S-7 and ENC-1(i), as amended \| |
| C-3.2-10 | Worker-held data keys live at most 60 s | Worker-held keys are used under §15 (T180) |
| C-9.6-1a | Index key cached unwrapped ≤ 60 s from its unwrap | Index key used under §15 (T180) |
| C-9.6-5a | Each decrypted copy expires ≤ 60 […] reuse needs a fresh unwrap | A live hit uses its unchanged deadline (T180); access never extends it; late decryptions discarded; fresh use after expiry needs an independently authorized reopen |
| C-9.6-5b | Cache dropped at shutdown and, per segment, at a barrier | Cache dropped at shutdown; affected entries invalidated at once by a barrier |
| C-15-4 | Unwrapped-key cache ≤ 60 s, dropped at any barrier on the unit | Unwrapped keys used under §15 (T180); affected entries invalidated at once by a barrier on the unit |
| C-15-11 | cached ≤ 60 s from unwrap, dropped from caches by a barrier on a unit of their scope before any new release, | used under §15 (T180), affected cache entries invalidated at once by a barrier on a unit of their scope, clearance proved before confirmation, |

In the C rows from C-3.2-9 to C-15-11, C-15-10 aside, “covered” and “structural” hold for the unchanged duties only. T180 is specified, not exercised. Evidence §4.5 adds:

> | T180 USE-60 | Core §§9.4, 14.2, 15.1; D4 §§13.2, 15 | Parts U1 to U10 below, with real processes and one injected elapsed clock, separate from SQL time | As stated with each part. Every gate is shown to have fired. Effects are counted from bytes and durable records. A control that must succeed stands beside each refusal. A missing reply is no success | As stated there |

> | Part | What is done | Required | Fault caught |
> | --- | --- | --- | --- |
> | U1 Clock | In a read, a save, a redaction and a worker step, hold each reachable wait (database, payload store, key store, replica). Begin one attempt with only a cache hit, one by making a key. Measure the start immediately before the first covered boundary, including a stalled first request. Check just before, at and after the earlier of the attempt and input deadlines. Make the clock unreadable | In time the work goes on. At the deadline, after it and without a clock the next use is refused | No check after a wait; a start at the unwrap; only one of the two deadlines counted |
> | U2 One act, one effect | Pass the deadline between the check and the act, and separately during the act. For the log append, the SQL commit and the publication do so before and after submission. Cross time and barrier cuts independently. Hold a submission made in time until after the barrier before the effect can take hold | Only that act runs late; the next is refused. Unsubmitted: no effect. Submitted: the outcome is established independently. Require refusal for an affected effect, and separately preserve a proved pre-barrier effect and a lawful effect that finishes after expiry | A check that covers two acts; a submission taken as permission; a lawful late commit called failed |
> | U3 Renewal | Let the earlier of two input deadlines pass; verify and reseal the output. A committed staging record is the renewal refusal control. Rebuild from reopened inputs, once with one input removed. Reopen a published record | The expired output is never published, the rebuilt one is, nothing of the removed input is, and the record opens | A new key, seal or staging commit renews old work |
> | U4 Removal | In a worker, its child and a daemon thread, hold a checked act before its start, and separately during it. Commit a removal, then resume. Try each affected effect of core §9.4, also from an old snapshot, a late key reply and a stored result with a live key. Lose the commit's reply; roll back and reuse the position; restart. Cross the cuts as in U2 | The observations of core T180, for each holder separately. Every affected effect is refused; the lawful effects of U2 are preserved. Acts that the cut would prohibit resume only after its proved rollback and a new check | A commit that waits; a second act; output kept; only the output's key looked at; a position taken as proof |
> | U5 Other purposes | After a removal: a history read of a corrected revision; search by vector after a language-tag correction; a note whose source is deleted; T145's merge with a purge held; the archive cuts of BK-1 and one between barrier and purge; the archive before a restore; Amendment 8's U3, U4 and comparison; a proved and an unproved restore. Repeat with opened material expired. Offer an output of each to ordinary reading | Require fresh authorized history and unaffected vectors after clearance. Require the authored note without the deleted source. Compare the full survivor merge and its pruning to T145. Verify both a cut already holding a blocked unit and a cut overtaken during copying, the pre-restore safety copy, and Amendment 8's private verification and comparison. Preserve each path's pins, exact comparison and closures on expiry. A proved restore purges the covered unit before serving. An unproved restore follows its existing containment rules | A rule that blocks authorized work, or carries its authority into another use |
> | U6 Holders | T02 (a) with a sender that holds only the fixed bytes, then one that also holds source text or an unused check. A thread without a lease; a holder that only receives a key; a child whose parent has exited, or proof that none outlives it | First case: confirmed, and `release_revoked`. Others: the observations of core T180 at the shared deadline, after restart and at clearance | The holder excused with its answer; a parent's exit counted for its child |
> | U7 Finished answer | Advance past expiry only after the completion check, deny fresh unwrap and require exactly the fixed bytes on an otherwise authorized send. Separately let a build begin in time and end late. Separately deny each missing authorization, refuse an affected unused right even after clearance, and allow a send already admitted under §13.2 to finish | As stated; the late build is refused | A start in time counted as a finish; an admitted send cut off |
> | U8 Refusal | Let only the time check fail: before the entry, with a known entry, with its existence unknown, after the commit; in `--reissue`; in `upms upgrade`; in the lost-part check of X32. Cross the torn and one-copy append, canonical commit and decision cuts with a stopped process | Require the named reply and independently compare the binding, entry, decision, result, receipt, hold and part where applicable. Require zero or one effect as the recorded outcome warrants | Expiry read as loss or as a decision; a claim of no binding without proof |
> | U9 Archive keys | Use each with time expired and with the clock unreadable; beside it, ordinary content | The two keys work; ordinary content is refused | The exemption spreads |
> | U10 Everywhere | Exercise every boundary of an independently made list, in front end, worker, restore and upgrade. Attended: suspend a host, and separately stop a process, past the deadline | None is missing; the next use is refused in both. Expiry, stop, exit and first further use are observed as core T180 says | A clock that stands still in sleep |

The F-A12-04 and F-D3-14 mappings and executions remain due before qualification.

## The rule against the ten cases

| Case | Result |
| --- | --- |
| Fresh history read of a corrected revision | Allowed after clearance under current authorization: §12.3 withdraws current use, not history |
| Language-tag correction, vectors | Usable: §12.3 withdraws only older analysis entries |
| Authored note, source deleted | Readable: provenance does not withdraw it (“Bound inputs”); the source stays closed |
| Archive cut between barrier and purge | Its purpose is authorized by §14.5; a proved restore purges the unit before serving, an unproved one follows §14.6 |
| Mixed segment merged while a purge is held | §9.3 authorizes it: built only from surviving input |
| Offline upgrade's comparison | Amendment 8 authorizes it, in its one transaction |
| Safety copy before a restore | §14.4 step 1 authorizes it |
| Send-only answer, same process holds source bytes | The answer under the send fence, the source bytes under the holder fence. Both must clear |
| Daemon thread as holder | Registered without a lease; clears by its own discard |
| Key service fails during a use | A live hit goes on until its deadline; a step that needs a fresh unwrap is refused with `kms`; a finished answer may leave |

## The findings

| F-A15 | Answer |
| --- | --- |
| -24, -25, -34 | “What may still finish”; the vote |
| -26, -38, -51 | “A refusal for time”; U8; budgets untouched |
| -27 | Not applicable: no sealing rule. A join check when one is adopted |
| -28, -36, -47 | The holder paragraph (Amendment 4); W-41; U6 |
| -29, -39, -49 | Core T180; U1 to U8; ENC-1 |
| -30, -37 | Exemption by key role, once, in the core; U9 |
| -31, -42, -52 | “For you” |
| -32, -43 | Limits; the challenge stays open |
| -33, -44, -53 | Cuts kept |
| -35, -45, -46 | The purpose-bound sentence; “Bound inputs”; U5 |
| -40, -50 | D4 §15, last item; KMS-1; C-15-10 |
| -41 | Rules only |
| -48 | One start; what renews; U1, U3 |
| -54 to -63 | Taken at the places named; departures below |
| -64, -65 | Limits |

**Departures from review 6.** Everything else is word for word, fitted only to the sentence or cell around it.

| Finding | Departure | Reason |
| --- | --- | --- |
| -57 | The core's row “Attempt” takes the new start too; draft 6's exemption beside “Reject if expired” is gone | Same old words; the exemption would stand twice |
| -58 | “`upmsd` may end the process. A closed connection or a signal sent is not enough.” stays | Accepted, and stricter; the repair is silent on it |
| -59 | D4 §15's last item, KMS-1 and C-15-10 are changed around the words that Amendment 14 replaces. So “barriers still apply” and KMS-1's result cell stay, with their meaning fixed beside them | No shared Old text |
| -60 | Full text once, in §15; §§14.4 and 18 and Amendment 8 point to it. Amendment 3 needs no edit | It would stand four times |
| -61 | The barrier rule stands in full in §15; the rows carry the part that fits their cell. S-7's mutant, two more ENC-1 mutants, D4 §9.6 A and C-9.6-5b follow it | They kept the old drop |
| -62 | Its text stands in core T180; U4, U6 and U10 use it | It would stand four times |

**Two wordings that differ.**

| Accepted | Repair | Taken |
| --- | --- | --- |
| R-45 reopens on “A use of a purged unit's key by the live instance” | “never opens a purged unit's key for serving” (-55) | Both; the accepted condition is stricter and stays |
| A barrier “drops from the cache, before any new release” (D4 §15) | “immediately invalidates affected cache entries for that use”, clearance before confirmation (-61) | The repair, since it names this place for replacement. It is looser on when memory is emptied and stricter on use |
| D4 §13.2 fences rights “over an affected scope” | “older affected rights” (-56, core) | Both; D4 stays stricter |

## Read-through

I read this text whole, and in full the retained core §§9.4, 12.4, 14.2 and D1; annex R5; D4 §§5.4 (with Amendment 8), 10.3, 13.2, 14.4, 14.5, 15, R-14 and R-45; Amendment 4 point 1; KMS-1, S-7, ENC-1 and X9. The rest was searched by term (draft 6).

- **Changed because of it:** the places marked in “Departures”, and “workers” in Amendment 4's shared deadline.
- **Fits:** core §12.4's restore paragraph and §13; D4 §13.2's table (`held` to `committed` still revalidates or rejects), §14.4 step 3, the archive pin and the closure rules of §14.5, Amendment 8's one transaction and its registry session.
- **No sentence of D4 §§12.6, 14.1, 14.4 step 1 or 14.5 has to change.** This text depends there on: the archive pin, purge before serving, and the archive of the live instance before a restore.

## Limits

- No product test was run and no code was read. T180 is specified only. F-A12-01, -02, F-B23-01 and -05 stay open in the code.
- **Outage.** Whether a new deletion can commit while the key store is down stays open (F-B33-01). If Amendment 14 is later ratified, join its exact separate new-deletion and result-sealing cases at KMS-1 and C-15-10.
- **Progress.** P2's 71 s (repeated numbers) and 232 s (333 MB index body) are whole passes under an older rule, not times from first use to publication. Retry within each operation's existing atomicity and comparison rules. If no authorized attempt can finish, refuse and preserve existing data, applicable holds and any proved committed outcome. Missing search work stays unevaluated and the existing workload target stays. No partial durable checkpoint is authorized here.
- **Other proposals.** The text stands without Amendments 11, 14, 16, 17 and 19 and shares no Old text with the drafts listed below. Amendment 19 is still being written; its hash is that of the draft I compared. Recheck the named proposal versions at their verified hashes before combining texts. This vote leaves their independent conditions open.
- **What would reopen it:** a boundary that cannot check, an ordinary save near 60 s, a key store on another machine.

## Lineage

| File | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |
| `UPMS_Core_6_34_Amendment_Draft_6_2026-12-25.md` | `86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4` |
| `UPMS_Owner_Ratification_Core_6_34_Amendment_1_2026-12-25.md` | `6d3df725bc2000679bf87eac571f4515cc4df767bcb6f8b91edcc686779d1de7` |
| `UPMS_Core_6_34_Amendment_Sol_Review_1_2026-12-25.md` | `8c77b9971abc2c6008ac9e05433a7b2c716faa68b68845369f9798df99a6e3b7` |
| `UPMS_D4_0_85_Amendment_1_2026-12-23.md` | `ba80a79eac29ed06bd129aa750cc21ba120576aa5f628c822437503fff796820` |
| `UPMS_D4_0_85_Amendment_2_2026-12-23.md` | `f43a4a9a83fc3779fbf1f56822ee80b0009ab4d235965f2c23775e2e60dcfd60` |
| `UPMS_D4_0_85_Amendment_3_2026-12-23.md` | `221a74ab1c06411a1ea1c52a13d8bf2fca75754c47995e75ddfc1b382373b729` |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` |
| `UPMS_D4_0_85_Amendment_5_Draft_4_2026-12-24.md` | `89d6ffb651de1db49183c12db98289339b2d10816acf33188c0234de530a49af` |
| `UPMS_D4_0_85_Amendment_6_Draft_2_2026-12-24.md` | `530e708b59207f6f44001d493cec6673dc1230376be56546a82ae32af946a12f` |
| `UPMS_D4_0_85_Amendment_7_Draft_6_2026-12-25.md` | `db5830d0c79c4c853756b2244c6e94853a9af94edb41273a42f0aa4de2eefecc` |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` |
| `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` |
| `UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md` | `18c138b1ceff7b1f8ecda99062a984e4c0028a41d1de2b89939cbdaa7a88e681` |
| `UPMS_D4_0_85_Amendment_12_Draft_8_2026-12-25.md` | `82179327971d44b3d6b8f72eaa1f12280dbd46efaa188415380be343ca82a4e6` |
| `UPMS_D4_0_85_Amendment_12_Sol_Review_1_2026-12-25.md` | `92469895af78b1673d380d919fe3378ea40496dc27cb0b413a3d58da633f1785` |
| `UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md` | `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `UPMS_D4_0_85_Amendment_15_Draft_5_2026-12-25.md` | `4b5865724d9259ba8b7765c56a8c882c91d0cf65c7a44acd9f00bc5088239de5` |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_1_2026-12-25.md` | `f0b6be0eff1299a3a9f043d583e56982505295d56c9fde910737bb469731cb06` |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_2_2026-12-25.md` | `62a7bdcd69dee11a28a92f4878ff13ac8fe9a92b7ea199c32302a13a0f324e26` |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_3_2026-12-25.md` | `cf3a28060941c51fc0fe41311260cdaa58fda37986d20da95c7f968b16784cff` |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_4_2026-12-25.md` | `dd3d6604dd39df489733704db28af2cf48e159620393eb0b96be11575c726d04` |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_5_2026-12-25.md` | `f1fd124570bd2a86ce36af367299022313c6096d99af16424ab69cab4c0d390c` |
| `UPMS_D4_0_85_Amendment_15_Draft_6_2026-12-25.md` | `b6d9f5ecdbb0f033b92123b6f490482d8cc4ddd8f0e8998c4e66707c2fcd3ade` |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_6_2026-12-25.md` | `ab486195279f7efeb3b66786c244e84a0bbcf07b6c64cc84c0a12b305b2f4dd0` |
| `UPMS_D4_0_85_Amendment_11_Draft_8_2026-12-25.md` | `8ee44cbf30bd9c5355a3be5e6221df0272d6bec255acff91bd6e18276b42f9e5` |
| `UPMS_D4_0_85_Amendment_14_Draft_10_2026-12-25.md` | `19a9a09a36072db4387d4a46b0bff9a515dc7098bd9d8d05f85b6a879eba4aa4` |
| `UPMS_D4_0_85_Amendment_16_Draft_11_2026-12-25.md` | `ab2f902843644ebd627a31bc55b72738cc498e0ad5f944d283ae445e40cef2dc` |
| `UPMS_D4_0_85_Amendment_17_Draft_4_2026-12-25.md` | `2adaae9248ff4f242ff37f1ffbfad4468b98b68d4b56ddc9d94421c458b12479` |
| `UPMS_D4_0_85_Amendment_19_Draft_1_2026-12-25.md` | `a98876db968275dbd449e14fcf501d75ab1a5a8545466b4ee2ce6eceab3ef0cc` |
