# D4 0.85 · Amendment 15, draft 3: the 60 seconds are a check before each use

25 December 2026 · Written by Claude (AI, Opus 5.6), most of the rule in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified, not built.** An author cannot accept its own text. Codex's reviews did not pass drafts 1 and 2; it checks this draft, then you decide.

# For you

**One vote: adopt the detailed text?** Yes adopts the detailed rules for a later build. Before working with stored notes or the keys that open them, the service sets a deadline at most 60 seconds away. It checks before each use. The exceptions below are part of the vote.

**Time.** Work that runs out of time is thrown away. Saves, corrections and searches can take longer, fail or return less. We do not know how often work will need a retry. An answer finished in time can still be sent later.

**Removals.** Old words can stay readable while a removal waits to take effect. After it takes effect, no new step can start using them. A step already started can finish inside the service and its withdrawn output is dropped. A send already allowed to go ahead can finish under the existing rules. If the service cannot confirm within two seconds after that moment that its helpers have let go and the affected sends have ended, it reports the removal as unconfirmed and keeps the restriction.

A computer pause can let one checked step start or finish late under the time rule. A saved change still counts. If the reply was lost, the same request can say what was saved if that can be proved. It may still be pending, or its outcome may still be unknown after recovery.

**Long notes** may stay out of the search index indefinitely. Search either checks their text directly or says what it could not check.

**Upkeep.** An index rebuild, a key replacement or cleanup after removal can also stay unfinished. An archive's own two keys can last for that operation. Notes opened in it still have a time limit. Recovery or upgrade can keep the service closed longer.

**A stuck program** can retain old text, and the computer can copy it to disk.

**No or blank** keeps today's written safeguards and leaves the new 60-second rule waiting for its detailed texts. The current program has known gaps under today's safeguards. Either choice leaves the running program as it is today.

# The texts, for the reviewer

SSDP 7.2.1 · one line of D3, D4 and evidence. Nothing here is needed for the vote. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13 (D-209 to D-212, D-214 to D-216, D-219 to D-222, D-224, D-225). This text brings question 4 of the core's amendment (D-223) into use, and none of its other questions. No file is edited.

**"Old" and "New", or a row of a table:** the old text stands exactly once in the named file, and no accepted amendment replaces it. In a table row `\|` is the character `|`.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` | R11 item 1 (D3, decided in this vote) |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§9.6, 13.2, 15 and 24 (R-14) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | §§2.3, 8, 8.1, S-7, KMS-1, ENC-1, C-3.2-9, -10, C-9.6-1a, -5a, C-15-4, -11, -13, -13a; the new row T180 in §4.5 |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` | point 1, two places |
| `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` | A2 (§18), A15 and W-41 |
| `UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` | “Key cache” |

**Scientific record: none material,** because these are rules for the use of keys and opened content; no meaning of D1 or method of D2 changes.

**SERIOUS CHALLENGES to D3 (review 2), open.** (1) *Order.* D-223 allows one late act for time and keeps the cut for withdrawals. Where the actual start cannot be ordered against the cut without waiting for stopped work, the owner at D3 must decide whether the stopped act may start after withdrawal. (2) *Progress.* A long span can fail on every attempt (“Limits”). This text decides neither and makes no exception.

## Text 1: the rule

Insert the rule immediately before the unchanged final KMS bullet of D4 §15 (“- KMS unavailable: new unwraps are denied, …”):

> - **Use of keys and opened content.** It limits use, not how long something stays in memory.
>   - **Attempt and deadline.** Set the deadline before the first covered acquisition or use, including a cache hit, at most 60 s ahead on a clock that also runs during suspension. The attempt has expired when the deadline is reached. Requesting, generating or installing another key never extends an existing lifetime. Apply the earlier of this attempt's deadline and every inherited deadline. Every opened copy and every uncommitted derivative, including a sealed intermediate, keeps the earliest deadline of the inputs that made it. Sealed bytes may wait within that deadline. On expiry abandon the work, drop its usable references before reacquiring, and discard its temporary output under the operation's cleanup rules. Begin again by independently reopening authorized stored inputs and rebuilding the output. Reverification or resealing of the expired output does not renew it. Independently reopening a previously published record follows that record's own authorization and lifetime rules.
>   - **What is covered.** Cover every key that protects stored memory or a stored derivative, including protected fields, registry values, stored plans and results, and every opened copy or derivative. A key used solely for scope wrapping, log authentication, server authentication, control tokens or archive signing is outside the stored-content rule in that role. Every covered key or content item it opens remains covered. Fresh caller input acquires the earliest covered deadline when combined with covered material. A copy delivered outside UPMS is beyond this clock. Only the archive content key and recovery private key may continue past expiry. The two archive exceptions apply only to their own archive operation and give no exception to ordinary content.
>   - **Check.** One deadline and withdrawal rule serves all covered operations. Check before acquisition, each distinct local act, and each handoff or externally effective step. Check after every wait before accepting or using its result. Refuse if the attempt has expired or the clock cannot be read. A stop or suspension may delay the start or finish of one checked act past the deadline. This exception is for time only. Check again before accepting a returned value or producing a further effect. Workers, their children, maintenance, restore, upgrade and UPMS front ends check at their own boundaries. Drop expired cache entries at the first safe opportunity.
>   - **Withdrawal.** Bind every key and covered derivative to the authority snapshot, source identities and affected epochs of all its inputs. At every covered boundary check current authority and all source identities and epochs, including for a stored result whose own key survives. This holds for cached keys, stored plans and results, registry and coordination values, returned fields and worker leases. No stale input or dependent output may be newly used, cached, handed off, finished or published after the applicable barrier or purge cut. While a cut is unresolved, refuse all affected admissions, including use of cached or returned material. Identify each tentative cut independently. Clear only that cut on proof of rollback, or replace it with the proved committed cut before admitting work. A position alone is insufficient. Keep the committed cut or an equivalent authoritative check for every older snapshot, process and outstanding reply, including across restart under §5.4. A currently authorized surviving source can open from a fresh snapshot. Clear a worker fence only on bound acknowledgement of disposal and exclusion of late replies, or confirmed exit. Deadline, signal and connection loss alone clear nothing. The withdrawal sets of this section and §13.2 stay.
>   - **Admission of conflicting work.** Order the actual start of a local act or its submission to the host against the applicable cut. A check, reservation or lease registration alone does not start the act. Only work already started or handed to the host may finish that one act. Discard its withdrawn result. Close admission at a short boundary that cannot be held by a stopped opener or by a database, key-store or worker wait. Bring any path that cannot meet this rule to D3 before offering it. Keep queued removals ahead of saves under §16 and keep the admitted removal's changed-preview rule. Release any old snapshot, open material and lock before waiting or retrying. Apply the operation's existing wait limit. This check adds no wait for unrelated work. Keep the two fences and their shared deadline from the barrier commit.
>   - **Result of a restriction.** An independent result starts its own deadline before requesting or making a covered key. A dependent result keeps its earliest input deadline. Required preparation, sealing and durability can delay a restriction before commit. Expiry before commit neither establishes a terminal result nor authorizes a void. After commit keep the restriction and original result identity. Preserve a recorded decision or finish its authorized recording from established facts. Apply §§6.2 and 14.2, this section's outage rule and both fences. A failed seal or unavailable clock creates no receipt exception.
>   - **Finished answer.** An answer qualifies only after all protected bytes, sizes, marks and source dependencies for one release are fixed and a check then establishes that it finished in time. Later validation may refuse the fixed answer or require a new checked build. Release of that fixed answer follows current rights, session and applicable fences through the controlled send boundary of §13.2. The exception gives no new lifetime to material used to build the answer.
>   - **Refusal and retry.** When a covered time check proves a request refused before entry and the operation calls for a payload refusal, return `payload_unavailable{reason:key_deadline}`. Record no terminal binding or result. Keep earlier limits and each read's existing coverage reply. Apply §§6.2, 14.2 and 14.4 to uncertain, pending, decided and restored requests. Preserve the first terminal result and its receipt. Apply the recorded script on decided replay under §§12.3 and 14.1 and W-58. An undecided retry keeps the confirmed target set or asks for confirmation again.

The whole row R-14 of D4 §24 becomes:

> | R-14 | Core §14.2's 60 s are measured from attempt start, before the first covered acquisition or use (§15). A refresh independently reopens authorized inputs under §15. A KMS denial of fresh unwrap is separate from a committed barrier and from the allowed late start or finish of one checked act. Only an immutable answer proved finished in time qualifies for the §15 release exception | The row limits use; absence from memory cannot be promised (core 6.34, Amendment 1) | None beyond §15 |

## Text 2: every other place points to §15

| Place | Old | New |
| --- | --- | --- |
| Annex 6.32, R11 item 1 (D3) | caches (§14.2: at most 60 s) | caches (used and dropped under the rule of §14.2) |
| D4 §9.6, index keys | cached unwrapped for at most 60 s, like a data key (§15) | cached unwrapped and used like a data key (§15) |
| D4 §9.6, A | **Every decrypted copy expires at most 60 s after the KMS unwrap of the key that decrypted it**, and so at most 60 s after its own decryption (core §14.2: "Plaintext and key caches ≤ 60 s TTL plus barrier invalidation before any new release"), however often it is used: access never extends its life, and a decryption that completes after its unwrap's deadline is discarded unused. A segment is used again after expiry only by unwrapping its key anew and decrypting it again, so after the KMS revokes a key no copy decrypted under it is used more than 60 s later. A response already assembled from a copy before its deadline is released under §13.2's ordinary rules; UPMS makes **no claim** that no such result is sent after a revocation (§24 reading R-14);  | **Every decrypted copy follows “Use of keys and opened content” (§15)**, however often it is used;  |
| D4 §9.6, process memory | Unwrapped keys and decrypted copies live at most 60 s (§15; the cache above). | §15 limits the use of unwrapped keys and decrypted copies, not their presence in memory. |
| D4 §13.2 | invalidates cached eligibility, | invalidates cached eligibility, withdraws keys and all that depends on them (§15, “Withdrawal”), |
| D4 §15 | are cached unwrapped for at most 60 s from their unwrap like data keys, | are cached unwrapped and used like data keys, |
| D4 §15 | `upmsd` caches unwrapped keys for at most 60 s and drops them at any barrier on their unit (core §14.2). | `upmsd` caches unwrapped keys and drops them at any barrier on their unit (core §14.2). “Use of keys and opened content” below limits their use. |
| D4 §15, introspection | (kind, key identity, version, unwrap time; no key material) | (kind, key identity, version, unwrap time, deadline, boundary decisions and opaque identities; no key or protected bytes) |
| Amendment 4, point 1, row for §3.2 | held for at most the key-cache bound of 60 s and revoked at a barrier (§13.2) | used under §15 and revoked at a barrier (§13.2) |
| Amendment 4, point 1 | A lease ends with its use, and at the latest 60 s after the unwrap that authorized it; a worker that still holds the key or its plaintext then exits. | A worker lease ends when its use ends or when its §15 deadline is reached, whichever comes first. At the first safe opportunity the worker discards the material or exits. Keep the existing barrier and clearance rules. |
| Amendment 9, A15, new text | When a worker process ends over its leases (§§9.6, 13.2) | When a worker process ends over its leases (§§13.2, 15) |
| Amendment 9, A15, reason | §9.6 makes a worker exit that still holds a key past its time. | §15 lets a worker exit at expiry in place of discarding the material. Expiry itself is no proof of exit. |
| Amendment 9, A2, as Amendment 13 has it (§18) | `worker_saturated` (nothing was started), | `key_deadline` (a covered time check refused the request before entry, §15); `worker_saturated` (nothing was started), |
| Profile 0.60, “Key cache” | At most 60 s, with barrier invalidation before any new release (core §14.2) | Used under D4 §15, with barrier invalidation before any new release (core §14.2) |

**Nothing changes in** D4 §3.2 (its row on the KMS is replaced by Amendment 4, above), §5.4 with Amendment 8, §§14 and 16 and the profile's row on swap: none sets a time for a key or an opened text. Amendment 3 ("Lost parts") fits as it is.

## Text 3: evidence

| Place | Old | New |
| --- | --- | --- |
| §2.3 | `barrier.before_ack`, `segment.mid_publish` | `barrier.before_ack`, `use.before_acquire` (before the first covered key request), `use.in_wait` (in one database, payload-store, key-store or replica wait), `use.after_check` (after a check, before the act is admitted), `use.mid_act` (after its start or submission), `use.after_open`, `use.before_handoff`, `use.before_next` (after a handoff, before installation or the next use), `commit.before_send` (before the final covered check at the actual append, SQL commit or publication submission), `commit.before_reply` and `commit.before_reconcile` (after submission), each armed for one named act, `segment.mid_publish` |
| S-7 | unwrapped keys live at most 60 s and are dropped at any barrier on their unit | unwrapped keys are used under D4 §15 and are dropped at any barrier on their unit |
| S-7 | hold a key past 60 s and across a barrier; | hold a key past its deadline and across a barrier; |
| KMS-1, mutant | Serving cached plaintext past 60 s; | Newly using cached plaintext after its deadline; |
| ENC-1 (e) | a refresh whose decryption is stalled 50 s after its unwrap and the KMS revoked 1 s after the unwrap; | with the application clock of T180, the request time taken before the unwrap and every fresh unwrap then denied, a refresh whose decryption completes just before the deadline and one just after it; |
| ENC-1 (e), oracle | every decrypted copy gone within 60 s of the unwrap that authorized it however often used, each later use | no new use of a decrypted copy from its deadline on, however often used, and the copy dropped at the first safe opportunity, each later use |
| ENC-1 (e), oracle | with the KMS revoked, no copy decrypted under the key is used more than 60 s after revocation, the stalled refresh's decryption completing after its unwrap's deadline is discarded, and one completing before it is used only until that deadline; | the refresh that completes after the deadline is discarded, and the one that completes before it is used only until the deadline; |
| ENC-1 (i), oracle | no cached copy of any derived key is ever older than 60 s from its unwrap (introspection) | no cached derived key is given out from its deadline on, and it is dropped at the first safe opportunity (introspection) |
| ENC-1 (l), oracle | (kind, key identity, version, unwrap time) and contains | (kind, key identity, version, unwrap time, deadline, boundary decisions, opaque identities) and contains |
| ENC-1, mutant | a copy used after its unwrap's deadline; | a copy used after its deadline; |
| §8.1 | \| S-7, KMS-1, T13 (c), BK-1, BK-8, BK-11 \| | \| S-7, KMS-1, T13 (c), T180, BK-1, BK-8, BK-11 \| |
| Amendment 9, W-41 | one process ends at its lease's deadline, one at a barrier, then ends repeat | force one process to exit at its lease's deadline and one at a barrier, then repeat such exits |
| C-3.2-10 | Worker-held data keys live at most 60 s | Worker-held keys are used under §15 |
| C-9.6-1a | Index key cached unwrapped ≤ 60 s from its unwrap | Index key used under §15 |
| C-9.6-5a | Each decrypted copy expires ≤ 60 s after the unwrap that authorized it; access never extends it; late decryptions discarded; no copy used more than 60 s after revocation; reuse needs a fresh unwrap | Each decrypted copy is used under §15; use never extends its deadline; late decryptions discarded; reuse needs a fresh unwrap |
| C-15-4 | Unwrapped-key cache ≤ 60 s, dropped at any barrier on the unit | Unwrapped keys used under §15, dropped at any barrier on the unit |
| C-15-11 | cached ≤ 60 s from unwrap, dropped from caches | used under §15, dropped from caches |

Old (evidence §8):
> | T174 to T179 (core 6.29) | BK-1, BK-2, BK-3 with BK-4, BK-5, BK-6, BK-7 |

New:
> | T174 to T179 (core 6.29) | BK-1, BK-2, BK-3 with BK-4, BK-5, BK-6, BK-7 |
> | T180 (core §15.1) | T180 USE-60 |

**S-7, ENC-1 (e), (i) and (l), KMS-1 and the rows C-3.2-9, -10, C-9.6-1a, -5a, C-15-4, -11, -13 and -13a** also say:

> Keep Amendment 4's named-input, disposal, late-reply, race and restart checks and Amendment 9's child-process checks. Add T180 for the changed duties and mark them specified until exercised. A late decrypt may finish its admitted act. Its expired output is discarded before any next use or handoff. At the first safe opportunity verify eviction from usable caches. In KMS-1 make the affected read need a fresh unwrap and show the denial. Exercise a cached input and a barrier as separate cases. Introspection may show only the named metadata. Verify that it contains neither fixture keys nor protected fixture bytes in any supported encoding. Retain the production exclusion.

ENC-1 keeps its controlled denial of a fresh unwrap and its shutdown, inventory and cache-bound checks. W-41 keeps its restart, backoff and late-result witnesses.

Evidence §4.5 adds:

> | T180 USE-60 | Core §§14.2, 15.1; D4 §§13.2, 14.2, 15 | Parts K1 to K11 below. Each participating test process, real workers among them, uses the same injected elapsed-clock origin and deadline view, separate from SQL time. Inject unreadable time at the covered boundary as its own fault. Every gate is proved to have fired. Counts and positive controls come from actual work, bytes and durable records | As stated with each part. A stopped process or an absent reply is no success | As stated with each part |

> | Part | What is done | Required | Fault that it catches |
> | --- | --- | --- | --- |
> | K1 Waits | Hold the first covered key request past the original deadline. Independently gate database, payload-store, key-store and applicable replica waits after content is open. Release each before, at and after the deadline and with time unreadable | The before control proceeds. The other cases refuse the next covered boundary. Any already submitted durable effect is counted separately | No check after a wait; expiry only after the deadline; unreadable time taken as in time; the deadline set after the unwrap |
> | K2 One late act | Stop once before the checked act starts and once inside it. Record start, finish and the first attempted next use or handoff. Keep the withdrawal cases separate | Only that one act runs late | The next act runs without a check |
> | K3 Rebuild | Use different deadlines on two inputs and on the output key. Let the earliest input expire while the others are live. Try verification and resealing. Rebuild in time from reopened inputs, then repeat with one removed. Check real callers' usable references before reacquisition, including returned fields and suspended iterators | The old part is never published. The part rebuilt in time is, and no derivative of the removed input. No usable reference to the old material is left | Verification or resealing renews the part; only the output key's deadline counts; a retry holds the first copy |
> | K4 Withdrawal | Use two inputs and a distinct output key and withdraw one input. Hold both sides of handoff, including a registered worker reply before installation. Test cache hits and refills with old snapshots while unresolved and after commit and purge. Include a live result key with a withdrawn source and a current surviving-source control | No new use, installation, cache entry, handoff or publication from the withdrawn input. The result is refused while its own key lives. The surviving source opens from a fresh snapshot | Only one input bound; a refill from an old snapshot; only the result's own key looked at; a surviving source refused for ever |
> | K5 Order | Separately hold an act before actual admission and after submission. Commit while each is still held and let unrelated work progress. Exercise each fence alone and both together, a lost commit reply, and a rollback followed by a different commit at the reused position, with late-reply and restart checks under Amendment 4 | Refusal in the first case and discard of any returned withdrawn output in the second. The correct cut survives until proved | A check taken as the start; a restriction waits for an opener; the refusal outlives a rollback or ends without proof; a position alone taken as proof |
> | K6 Result of a restriction | Seal an independent result in time. Try a dependent expired preview. Stop a required seal before commit. Separately stall after submission | One committed restriction and one original durable result with the in-time independent seal. The preview is refused without a void. Before commit: the still-uncommitted restriction and the applicable attempt or dependency reply. After submission: the proven restriction, original outcome, both fences and eventual reply | A new key renews an expired input; expiry becomes a void; the reply stands for the restriction |
> | K7 Finished answer | Test a finish recorded before expiry and a build that starts on time but finishes late. Use a byte-identical success control. Separately lose the right, end the session and leave either fence uncleared | The finish in time is sent. No protected send for an unfinished answer, right loss, ended session or either uncleared fence | The clock stops a finished answer; a start in time counts as a finish; a fence is skipped |
> | K8 Commit | Pass the deadline at the pre-send gate, for the append, the SQL commit and the publication. Observe those effects outside the caller. Separately hold the reply and reconciliation gates after submission. Run committed and rolled-back branches and retry during uncertainty. After restore distinguish the surviving result, surviving receipt and unknown outcome. Use W-58 for a decided correction without a classification read and Amendment 4 for the unlogged cut case | No effect after a refused check. No second effect, no false success and the original outcome once proved | No check before the commit; a second effect; a late commit reported as failed |
> | K9 Archive | Use both archive-only keys separately with time expired and unreadable, in an operation that needs no ordinary content at that step. In matched cases try ordinary content under both faults and in time | The archive-only keys work. Ordinary content is refused under both faults and usable in time | The exception spreads to ordinary content; an archive key stops at the deadline |
> | K10 Boundaries | Map the independent inventory to real calls and observations of use, installation, handoff and durable publication. Exercise each boundary with a positive control, including front-end, worker, restore and upgrade paths | No boundary is missing | A path without a check |
> | K11 Attended | Suspend a dedicated host, resume and compare elapsed time and the next actual use. Separately stop a process without suspending the host | The next check refuses in both. The in-time control proceeds | A clock that stands still during suspension |

The coverage named here is specified, not exercised. *Kept and shown:* nothing new.

## What the code does today

Found by search, not by a full reading.

- **Clock.** Keys, leases and copies use a clock that stands still during suspension, and the 60 s begin after the unwrap (`crypto.py`).
- **Withdrawal.** Cached keys are dropped inside the barrier's transaction, before its commit can be seen. Only the overview compares anything with that, and it compares the start of the read, not its snapshot. So an old snapshot can fill the cache again. The cache of decrypted segments already compares barrier epochs.
- **Use.** `lexical.py::open_copy` holds the first copy while it fetches a new key. Direct reads, search, coordination and the archive check use opened content after its last check. I found no check directly before a commit of the committer.
- **Long index parts.** `worker.py` fetches a new index key when the old one runs out, and goes on with the sealed output that it has. The rule ends this. A part for search by meaning is closed at 256 passages or a size limit, not by time.

## The read-through

- **With Amendment 13, Text S:** §15 sends uncertain, pending, decided and restored requests there. The conflict between a required protected result and deletion during a key-store outage remains for Amendment 14 or its successor to settle, in §14.2.
- **With Amendment 4:** the clearance rules, both fences and their shared 2 s after the commit stay.
- Amendments 11, 14 and 16 are separate proposals. Reconcile recovery handoff, outage receipts and any earlier work budget before using their adopted rules together. No retry resets an earlier budget.

## Limits: what is not proved

- No product test was run; Gate B's code was not read.
- **Order at the actual start.** I know two kinds of path without it in today's code: an act in `upms-worker` or its child processes, which run outside `upmsd` and learn of a cut only from it, and an opening in a thread of `upmsd`, where I found nothing that orders it against the barrier's commit.
- **Long texts.** P2 measured whole passes (71 and 232 s for two made-up 10 MiB files, under the older lease rule), with no separate time from the first key to publication. The time to embed one part is not measured. Existing rules allow smaller complete segments: publish them while authorized, then reopen each under current authority when needed. Keep source dependencies, atomic segment metadata, exact full-span matching and the atomic rebuild switch. A large span that fits no complete segment needs a faster build or a new design. Independent fragments within that span need an owner decision at D3 (annex R6). The bound-workload target of §9.3 stays, and nothing here claims that it is met.
- **Long single transactions.** A new key for a scope or an index wraps or hashes everything again in one transaction. Whether this fits into 60 s for a large scope is not measured.
- **State of the earlier findings.** Ruled in §15: F-A12-01 (Check; K2), F-A12-02 (Attempt; K1), F-B23-01 (Check; K1), F-B23-05 (the clock; K11), F-B35-01 (Withdrawal, Admission; K4, K5), F-B35-02 (Attempt; K3). F-D3-51 is met by the annex line and Amendments 4 and 9. F-A12-04 has its separate proofs in T180, specified only. F-A12-03 needs nothing: this rule needs no restart. All stay open in the code.
- What would reopen it: a covered boundary that cannot check; a save of ordinary size that comes near 60 s; a key store on another machine.

## Where I differ from the reviewer's words

What review 2 found sound in draft 2's table (F-A15-23) stays and is not repeated.

| Finding | What differs | Why |
| --- | --- | --- |
| -12, -13, -14 | “Check again …” stands under “Check”. The result sentences have a paragraph of their own | One subject for each paragraph |
| -12, Limits | The clause is not repeated there; the paths are named | It would stand twice |
| -13 | Added: the list of what it holds for (from the finding's own text), and the binding and “no stale input …” from review 1 | The new sentences check a binding that must first be made |
| -13, -18 | The clearance of a worker fence stands in §15 only | Amendment 4 “keeps” it |
| -14 | “§15's outage rule” is “this section's”. The sentence on Amendment 14 stands in the read-through | A rule in force should not name a draft; §14.2 is the pointer |
| -16 | “For their one archive operation” is dropped; “at most 60 s ahead” and the clock are joined in | The new last sentence says it; one sentence on the deadline |
| -17, §18 | A short entry that points to §15 | The text would stand twice |
| -18 | The two W-41 sentences are edits of W-41 and A15. The §18 and A15 citations are mine | Each stands where it applies |
| -19 to -21 | Split into “done” and “required”; the gates are named in §2.3 and the instructions stand in the parts. The fault column is mine | They would stand twice |
| -22 | Left out: the two sentences on 71 and 232 seconds (now in Limits). Added: “Time”, headings. “Within two seconds after that moment” for “The two seconds start when …” | 350 words; discarded work and slower saves are losses that the new text did not name; a reader of the page alone does not know which two seconds |
| Removed as superfluous | From review 1: the barrier that commits without waiting, the refill sentence, the fixed bytes that cannot be edited, the limits across retries, the coverage of a missing input, “revalidate authority and preconditions” | The new sentences and §6.2 say it |

## Change map: draft 2 to draft 3

| Finding | Where |
| --- | --- |
| F-A15-12 | §15, Check and Admission of conflicting work; Limits; K5; challenge (1) |
| -13 | §15, Withdrawal; §13.2; K4, K5 |
| -14 | §15, Result of a restriction; the read-through; K6 |
| -15 | §15, Finished answer; R-14; §9.6 A; K7 |
| -16 | §15, Attempt and What is covered |
| -17 | §15, Refusal and retry; §18 through Amendment 9, A2 |
| -18 | Amendment 4, point 1; Amendment 9, A15 and W-41; evidence §8 and the shared text for the rows |
| -19 to -21 | §2.3, T180 |
| -22 | For you |
| -23 | The read-through; the claims on other drafts and the 22 seconds are gone |

## Lineage

The owner records and the older reviews are listed with their hashes in draft 1, the changes from draft 1 in draft 2.

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_15_Draft_1_2026-12-25.md` | `dd28e3732fad85d170ddee4bd4465f7fad99486fbeb1a79c4b12ce019af7ca9d` |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_1_2026-12-25.md` | `f0b6be0eff1299a3a9f043d583e56982505295d56c9fde910737bb469731cb06` |
| `UPMS_D4_0_85_Amendment_15_Draft_2_2026-12-25.md` | `4fcbea46b9ae6462a4fab5afaf50a84a452b5fb59e30380a799c85fc89b11631` |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_2_2026-12-25.md` | `62a7bdcd69dee11a28a92f4878ff13ac8fe9a92b7ea199c32302a13a0f324e26` |
| `UPMS_Core_6_34_Amendment_Draft_6_2026-12-25.md` | `86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4` |
| `UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md` | `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad` |
| `UPMS_Increment_16c_Boost_P2_Report_2026-12-24.md` | `dc228ea9aa15fe52a6e36bbeda1513d82be3acb82fa2791139459671b4f5ace6` |
| `UPMS_Increment_16c_Boost_P17_Report_2026-12-25.md` | `d6835c76c7e21b36e9107199d5c3844c6a6734eb7b85e600652e44187baf84a2` |
