# D4 0.85 · Amendment 15, draft 4: the 60 seconds are a check before each use

25 December 2026 · Written by Claude (AI, Opus 5.6), most of the rule in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified, not built.** An author cannot accept its own text. Codex's reviews did not pass drafts 1 to 3; it checks this draft, then you decide.

# For you

**One question: when a removal takes effect, may a helper that already passed its check still take that one step?** Helpers are the parts of the service that open and index your notes. They check before each step. The computer can pause one in between.

**1. Allow one limited step (recommended).** A helper that already passed its check may start that one step before it learns about the removal. So old words may still be worked on inside the service for a moment after the removal takes effect. Nothing of it is kept or sent: the result is thrown away before that. The removal does not wait for the helper. A stopped helper can hold the old words, and take its step late, with no limit of time. The computer can copy them to disk.

You also adopt the 60-second rules for a later build: work with stored notes, or the keys that open them, gets at most 60 seconds, checked before each use.

**2. Keep the strict rule.** No such step may start. Nobody has shown how to prevent it without waiting for a stopped helper; it may require moving where work runs or withdrawing a feature. Until a way is shown, the 60-second rules wait and today's written safeguards stay, with known gaps in the running program. **Blank counts as 2.** Neither choice changes the program today.

**The price of 1.** Unfinished work can be thrown away and tried again. Searches can return less, and saves or removals can take longer or need another try. Until a removal takes effect, the old words stay readable. A pause can let one step that passed its time check start or finish late. A save already sent to storage may finish, and a saved change counts even if no reply arrives. Ask again with the same request; the outcome may still be pending or unknown. A finished answer can go out later if the service still permits it, and a send already allowed can finish. A removal can stay unconfirmed indefinitely if the service cannot prove that its helpers have let go; its restriction stays in force. Copies already sent out cannot be retrieved.

Long notes may stay out of the search index indefinitely; search then checks their text directly or says what it could not check. An index rebuild, a key replacement or cleanup after removal can also stay unfinished. Recovery or upgrade can keep the service closed longer. An archive's own two keys may outlast the 60 seconds.

# The texts, for the reviewer

SSDP 7.2.1 · D3, then D4 and evidence, for choice 1. Nothing here is needed for the vote. With choice 2 nothing here is adopted. The base is the core 6.34 with its Amendment 1 (D-223), and D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13 (D-209 to D-212, D-214 to D-216, D-219 to D-222, D-224, D-225). This text brings question 4 of the core's amendment (D-223) into use, and none of its other questions. No file is edited.

**"Old" and "New", or a row of a table:** the old text stands exactly once in the named file, and no accepted amendment replaces it. In a table row `\|` is the character `|`.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` | §§9.4, 12.4 and 15 (D1), D3 |
| `UPMS_Core_6_34_Amendment_Draft_6_2026-12-25.md` | `86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4` | question 4: the reason and T180, D3 |
| `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` | R11 item 1 (D3, decided in this vote) |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§9.6, 13.2, 15 and 24 (R-14) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | §§2.3, 8 (D1, T180), 8.1, S-7, KMS-1, ENC-1, C-3.2-9, -10, C-9.6-1a, -5a, C-15-4, -11, -13, -13a; the new row T180 in §4.5 |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` | point 1, two places |
| `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` | A15 and W-41 |
| `UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md` | `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad` | the row for §18 |
| `UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` | “Key cache” |

**Scientific record: none material,** because these are rules for the use of keys and opened content; no meaning of D1 or method of D2 changes.

**SERIOUS CHALLENGES to D3.** (1) *The moment a removal takes effect* (F-A15-24). The accepted core forbids a new local derivation after the cut, and no mechanism is shown that prevents its start in a paused helper without making the removal wait. The vote decides it: choice 1 changes the core by Text 1. With choice 2, question 4 remains awaiting its implementing texts, and lease registration and clearance after commit do not witness actual start. (2) *Progress* stays open: a long span can fail on every attempt (“Limits”).

## Text 1: the core (D3)

| Place | Old | New |
| --- | --- | --- |
| Core §9.4, the paragraph on barrier commits | Restricted cleanup and audit transitions remain possible without re-serving content. | Restricted cleanup and audit transitions remain possible without re-serving content. **One limited step.** A helper (a worker, its child process or a thread of the service) that already passed its check for one local act may start that one act before it learns of the barrier commit. Its result must be thrown away before it is stored, used again, passed on, published or sent. The restriction stays in force. Confirm only after the service proves that the helper has let go and the affected sends have ended. How long a stopped helper can hold the old text has no bound. A durable effect, a handoff and a release are no such act. |
| Core §12.4, state `serving_blocked` | No later release or new UPMS derivation can use the target; | No later release can use the target, and no new UPMS derivation except the one limited step of §9.4; |
| Core §15, invariant D1 | Barriers reject every later affected release and UPMS derivation, including | Barriers reject every later affected release and, apart from the one limited step of §9.4, every later UPMS derivation, including |
| Core Amendment 1, question 4, the reason | When a removal’s barrier commits, the service blocks new affected releases and derivations. | When a removal’s barrier commits, the service blocks new affected releases and, apart from the one limited step of §9.4, new affected derivations. |
| Core Amendment 1, question 4, T180 | Observe late start and late finish of the single checked act separately, with all barrier and release checks still in force. | Observe late start and late finish of the single checked act separately, with all barrier and release checks still in force. Hold a helper between its check and its act while a removal commits, and observe the one limited step of §9.4 and the disposal of its output. |
| Annex 6.32, R11 item 1 | caches (§14.2: at most 60 s) | caches (used and dropped under the rule of §14.2) |

**The other places where a removal acts, and why they stay:**

- **Core §14.2, new text of Amendment 1** ("Check before each covered act", "The clock exception cannot clear a barrier", worker and send clearance): the step follows a passed check and clears nothing. **§14.2, table row:** it speaks of new releases.
- **Core §2 (precedence: which restriction wins, not from which instant), §§7.3.6, 9.1, 9.5, 10.1, 12.3, 12.7 and 13, AC5, T02, T03, T13; D4 §§9.4, 12.3, 12.5, 12.6 and 14.4:** they speak of commits, releases, reads by a principal, derived representations already made, or an instance that is still closed. The step gives nothing to a reader and leaves no representation.
- **Core §9.8 (AD1, T35) and the other annexes:** later slices; nothing there is built.
- **Annex 6.32, R11 items 2 and following:** "stops serving at once". Nothing is served.
- **D1 1.22, F-45 and F-46:** they rule what an answer may say about absence and coverage. D1 §0.2 leaves deletion mechanics to the architecture. I found nothing there that forbids the step.
- **D4 §13.2 and evidence T02, X9 and C-13.2-1 to -14:** cached eligibility, rights and fences; the change for keys stands in Texts 2 and 3.
- **Amendment 4:** publication and lease authorization are fenced at the commit, and the acknowledgement comes after disposal. Its late reply is not a checked act, so it is still not used. **Amendments 9 (A15, W-41), 12 (Text 7) and 13 (Text S, T02 (b)):** restarts, the order of removals and saves, results and replies. None speaks of a start after the cut.

## Text 2: the rule

Insert the rule immediately before the unchanged final KMS bullet of D4 §15 (“- KMS unavailable: new unwraps are denied, …”):

> - **Use of keys and opened content.** It limits use, not how long something stays in memory.
>   - **Attempt and deadline.** Set the deadline before the first covered acquisition or use, including a cache hit, at most 60 s ahead on a clock that also runs during suspension. The attempt has expired when the deadline is reached. Requesting, generating or installing another key never extends an existing lifetime. Apply the earlier of this attempt's deadline and every inherited deadline. Every opened copy and every uncommitted derivative, including a sealed intermediate, keeps the earliest deadline of the inputs that made it. Sealed bytes may wait within that deadline. On expiry abandon the work, drop its usable references before reacquiring, and discard its temporary output under the operation's cleanup rules. Begin again by independently reopening authorized stored inputs and rebuilding the output. Reverification or resealing of the expired output does not renew it. Independently reopening a previously published record follows that record's own authorization and lifetime rules.
>   - **What is covered.** Cover every key that protects stored memory or a stored derivative, including protected fields, registry values, stored plans and results, and every opened copy or derivative. A key used solely for scope wrapping, log authentication, server authentication, control tokens or archive signing is outside the stored-content rule in that role. Every covered key or content item it opens remains covered. Fresh caller input acquires the earliest covered deadline when combined with covered material. A copy delivered outside UPMS is beyond this clock. The archive content key and recovery private key, used solely for their own archive operation, may be used after expiry or when the clock is unreadable. Neither exception permits a covered use of ordinary content.
>   - **Check.** One deadline and withdrawal rule serves all covered operations. Check before acquisition, each distinct local act, and each handoff or externally effective step. Check after every wait before accepting or using its result. Refuse if the attempt has expired or the clock cannot be read, except as stated for the two archive keys. A stop or suspension may delay the start or finish of one checked act past the deadline. This exception is for time only. Check again before accepting a returned value or producing a further effect. Workers, their children, maintenance, restore, upgrade and UPMS front ends check at their own boundaries. Drop expired cache entries at the first safe opportunity.
>   - **Withdrawal.** Bind every key and covered derivative to the authority snapshot, source identities and affected epochs of all its inputs. At every covered boundary check current authority and all source identities and epochs, including for a stored result whose own key survives. This holds for cached keys, stored plans and results, registry and coordination values, returned fields and worker leases. No stale input or dependent output may be newly used, cached, handed off or published after the applicable barrier or purge cut, apart from the one limited step below. While a cut is unresolved, refuse all affected admissions, including use of cached or returned material. Identify each tentative cut independently. Clear only that cut on proof of rollback, or replace it with the proved committed cut before admitting work. A position alone is insufficient. Keep the committed cut or an equivalent authoritative check for every older snapshot, process and outstanding reply, including across restart under §5.4. A currently authorized surviving source can open from a fresh snapshot. Clear a worker fence only on bound acknowledgement of disposal and exclusion of late replies, or confirmed exit. Deadline, signal and connection loss alone clear nothing. The withdrawal sets of this section and §13.2 stay.
>   - **Admission of conflicting work.** An affected act already started or submitted may finish that act. **One limited step:** a helper (a worker, its child process or a thread of `upmsd`) that already passed its check for one local act may start that one act before it learns of the cut (core §9.4). A lease registration, reservation or disposal acknowledgement permits no start. Discard withdrawn output of either before acceptance, installation, caching, handoff, publication or release. Order any durable effect itself against the cut. Close admission at a short boundary that cannot be held by a stopped helper or by a database, key-store or worker wait. Bring any path that cannot meet this rule to D3 before offering it. While waiting for a cut or retrying after it, first release any old snapshot, open material and lock held by that attempt. Keep the operation's other wait and recheck rules. This check adds no wait for unrelated work. Keep the two fences and their shared deadline from the barrier commit.
>   - **Result of a restriction.** An independent result starts its own deadline before requesting or making a covered key. A dependent result keeps its earliest input deadline. Required preparation, sealing and durability can delay a restriction before commit. Expiry before commit neither establishes a terminal result nor authorizes a void. After commit keep the restriction and original result identity. Preserve a recorded decision or finish its authorized recording from established facts. Apply §§6.2 and 14.2, the outage rule below and both fences. Expiry and unreadable time never authorize deferred sealing. Apply any specifically authorized §14.2 result-sealing exception under that section's own conditions.
>   - **Finished answer.** An answer qualifies only after all protected bytes, sizes, marks and source dependencies for one release are fixed and a check then establishes that it finished in time. Later validation may refuse the fixed answer or require a new checked build. Release of that fixed answer follows current rights, session and applicable fences through the controlled send boundary of §13.2. The exception gives no new lifetime to material used to build the answer.
>   - **Refusal and retry.** When a covered time check proves a request refused before entry and the operation calls for a payload refusal, return `payload_unavailable{reason:key_deadline}`. Record no terminal binding or result. Keep earlier limits and each read's existing coverage reply. Apply §§6.2, 14.2 and 14.4 to uncertain, pending, decided and restored requests. Preserve the first terminal result and its receipt. Apply the recorded script on decided replay under §§12.3 and 14.1 and W-58. An undecided retry keeps the confirmed target set or asks for confirmation again.

The whole row R-14 of D4 §24 becomes:

> | R-14 | Core §14.2's 60 s are measured from attempt start, before the first covered acquisition or use (§15). A refresh independently reopens authorized inputs under §15. A KMS denial of fresh unwrap is separate from a committed barrier and from the allowed late start or finish of one checked act. Only an immutable answer proved finished in time qualifies for the §15 release exception | The row limits use; absence from memory cannot be promised (core 6.34, Amendment 1) | None beyond §15 |

## Text 3: every other place points to §15

| Place | Old | New |
| --- | --- | --- |
| D4 §9.6, index keys | cached unwrapped for at most 60 s, like a data key (§15) | cached unwrapped and used like a data key (§15) |
| D4 §9.6, A | **Every decrypted copy expires at most 60 s after the KMS unwrap of the key that decrypted it**, and so at most 60 s after its own decryption (core §14.2: "Plaintext and key caches ≤ 60 s TTL plus barrier invalidation before any new release"), however often it is used: access never extends its life, and a decryption that completes after its unwrap's deadline is discarded unused. A segment is used again after expiry only by unwrapping its key anew and decrypting it again, so after the KMS revokes a key no copy decrypted under it is used more than 60 s later. A response already assembled from a copy before its deadline is released under §13.2's ordinary rules; UPMS makes **no claim** that no such result is sent after a revocation (§24 reading R-14);  | **Every decrypted copy follows “Use of keys and opened content” (§15)**, however often it is used;  |
| D4 §9.6, process memory | Unwrapped keys and decrypted copies live at most 60 s (§15; the cache above). | §15 limits the use of unwrapped keys and decrypted copies, not their presence in memory. |
| D4 §13.2 | invalidates cached eligibility, | invalidates cached eligibility, withdraws keys and all that depends on them (§15, “Withdrawal”), |
| D4 §15 | are cached unwrapped for at most 60 s from their unwrap like data keys, | are cached unwrapped and used like data keys, |
| D4 §15 | `upmsd` caches unwrapped keys for at most 60 s and drops them at any barrier on their unit (core §14.2). | `upmsd` caches unwrapped keys and drops them at any barrier on their unit (core §14.2). “Use of keys and opened content” below limits their use. |
| D4 §15, introspection | (kind, key identity, version, unwrap time; no key material) | (kind, key identity, version, unwrap time, deadline, boundary decisions and opaque identities; no key or protected bytes) |
| Amendment 4, point 1, row for §3.2 | held for at most the key-cache bound of 60 s and revoked at a barrier (§13.2) | used under §15 and revoked at a barrier (§13.2) |
| Amendment 4, point 1 | A lease ends with its use, and at the latest 60 s after the unwrap that authorized it; a worker that still holds the key or its plaintext then exits. | A worker lease ends at the earliest of the end of its use, its own earlier limit and the §15 deadline. At the first safe opportunity the worker discards the material or exits. Keep the existing barrier and clearance rules. |
| Amendment 9, A15, new text | When a worker process ends over its leases (§§9.6, 13.2) | When a worker process ends over its leases (§§13.2, 15) |
| Amendment 9, A15, reason | §9.6 makes a worker exit that still holds a key past its time. | §15 lets a worker exit at expiry in place of discarding the material. Expiry itself is no proof of exit. |
| D4 §18, `payload_unavailable{reason}`, the end that Amendment 13 gave it | For a bare-zh correction, §12.3 gives the retryable classification refusals and their reasons. | For a bare-zh correction, §12.3 gives the retryable classification refusals and their reasons. For any operation with a payload refusal, `key_deadline` reports a proved refusal before operation entry under §15. Follow §6.2 for uncertain admission, decided results and blocked delivery. |
| Profile 0.60, “Key cache” | At most 60 s, with barrier invalidation before any new release (core §14.2) | Used under D4 §15, with barrier invalidation before any new release (core §14.2) |

**Nothing changes in** D4 §3.2 (its row on the KMS is replaced by Amendment 4, above), §5.4 with Amendment 8, §§14 and 16 and the profile's row on swap: none sets a time for a key or an opened text. Amendment 3 ("Lost parts") fits as it is.

## Text 4: evidence

| Place | Old | New |
| --- | --- | --- |
| §2.3 | `barrier.before_ack`, `segment.mid_publish` | `barrier.before_ack`, `use.before_acquire` (before the first covered key request), `use.in_wait` (in one database, payload-store, key-store or replica wait), `use.after_check` (after a check, before the act is admitted), `use.mid_act` (after its start or submission), `use.after_open`, `use.before_handoff`, `use.before_next` (after a handoff, before installation or the next use), `commit.before_send` (before the final covered check at the actual append, SQL commit or publication submission), `commit.before_reply` and `commit.before_reconcile` (after submission), each armed for one named act, `segment.mid_publish` |
| S-7 | unwrapped keys live at most 60 s and are dropped at any barrier on their unit | unwrapped keys are used under D4 §15 and are dropped at any barrier on their unit |
| S-7 | hold a key past 60 s and across a barrier; | hold a key past its deadline and across a barrier; |
| KMS-1, mutant | Serving cached plaintext past 60 s; | Newly using cached plaintext after its deadline; |
| ENC-1 (e) | a refresh whose decryption is stalled 50 s after its unwrap and the KMS revoked 1 s after the unwrap; | with the application clock of T180, the request time taken before the unwrap and every fresh unwrap then denied, a refresh whose decryption completes just before the deadline and one just after it; |
| ENC-1 (e), oracle | every decrypted copy gone within 60 s of the unwrap that authorized it however often used, each later use preceded by a fresh unwrap that the KMS logs; | a live cache hit uses its inherited deadline; at expiry a newly checked use is refused, late output is discarded before the next use or handoff and the copy is evicted at the first safe opportunity; a rebuild comes only from independently reopened, authorized inputs under §15, its fresh unwrap logged by the KMS; the live-hit control, successful rebuild and denied fresh-unwrap cases are separate; |
| ENC-1 (e), oracle | with the KMS revoked, no copy decrypted under the key is used more than 60 s after revocation, the stalled refresh's decryption completing after its unwrap's deadline is discarded, and one completing before it is used only until that deadline; | the output of the refresh that completes after the deadline is discarded, and the one that completes before it is used only until the deadline; |
| ENC-1 (i), oracle | no cached copy of any derived key is ever older than 60 s from its unwrap (introspection) | a cached derived key follows the oracle of (e): inherited deadline, refusal at expiry, eviction at the first safe opportunity (introspection) |
| ENC-1 (l), oracle | (kind, key identity, version, unwrap time) and contains | (kind, key identity, version, unwrap time, deadline, boundary decisions, opaque identities) and contains |
| ENC-1, mutant | a copy used after its unwrap's deadline; | a copy used after its deadline; |
| §8.1 | \| S-7, KMS-1, T13 (c), BK-1, BK-8, BK-11 \| | \| S-7, KMS-1, T13 (c), T180, BK-1, BK-8, BK-11 \| |
| Amendment 9, W-41 | one process ends at its lease's deadline, one at a barrier, then ends repeat | force one process to exit at its lease's deadline and one at a barrier, then repeat such exits |
| Amendment 9, W-41 | \| W-41 \| §§3.1, 9.6, 13.2 \| | \| W-41 \| §§3.1, 13.2, 15 \| |
| §8, D1 | \| D1 \| T02, I-2, T13, T156 \| | \| D1 \| T02, I-2, T13, T156, T180 \| |
| C-3.2-9 | \| C-3.2-9 \| Workers receive data keys only for units their job names \| S-7 \| structural \|  \| | \| C-3.2-9 \| Workers receive data and derived keys only for an attempt's named inputs \| S-7, ENC-1 (with Amendment 4) \| structural \|  \| |
| C-3.2-10 | \| C-3.2-10 \| Worker-held data keys live at most 60 s \| S-7 \| structural \|  \| | \| C-3.2-10 \| Worker-held keys are used under §15 \| S-7, T180 \| structural; T180 specified \|  \| |
| C-9.6-1a | \| Index key cached unwrapped ≤ 60 s from its unwrap \| ENC-1(i), S-7 \| covered \| | \| Index key used under §15 \| ENC-1(i), S-7, T180 \| covered for unchanged duties; the rest specified \| |
| C-9.6-5a | \| Each decrypted copy expires ≤ 60 s after the unwrap that authorized it; access never extends it; late decryptions discarded; no copy used more than 60 s after revocation; reuse needs a fresh unwrap \| ENC-1(e) \| covered \| | \| A live cache hit uses its inherited deadline; at expiry a newly checked use is refused, late output discarded and the copy evicted; rebuild only from independently reopened, authorized inputs (§15) \| ENC-1(e), T180 \| covered for unchanged duties; the rest specified \| |
| C-15-4 | \| Unwrapped-key cache ≤ 60 s, dropped at any barrier on the unit \| S-7 \| structural \| | \| Unwrapped keys used under §15, dropped at any barrier on the unit \| S-7, T180 \| structural; T180 specified \| |
| C-15-11 | cached ≤ 60 s from unwrap, dropped from caches by a barrier on a unit of their scope before any new release, listed by kind and version \| ENC-1(g), ENC-1(i), ENC-1(j), V-9 \| covered \| | used under §15, dropped from caches by a barrier on a unit of their scope before any new release, listed by kind and version \| ENC-1(g), ENC-1(i), ENC-1(j), V-9, T180 \| covered for unchanged duties; the rest specified \| |
| C-15-13 | \| Test-only key-cache introspection exposes no key material \| ENC-1(l) \| covered \| | \| Test-only key-cache introspection shows the named metadata and excludes fixture keys and protected fixture bytes \| ENC-1(l), T180 \| covered for unchanged duties; the rest specified \| |

Old (evidence §8):
> | T174 to T179 (core 6.29) | BK-1, BK-2, BK-3 with BK-4, BK-5, BK-6, BK-7 |

New:
> | T174 to T179 (core 6.29) | BK-1, BK-2, BK-3 with BK-4, BK-5, BK-6, BK-7 |
> | T180 (core §15.1) | T180 USE-60 |

C-15-13a keeps the production exclusion and its S-7 witness.

**S-7, ENC-1 (e), (i) and (l) and KMS-1** also say:

> Keep Amendment 4's named-input, disposal, late-reply, race and restart checks and Amendment 9's child-process checks. A late decrypt may finish its admitted act. In KMS-1 make the affected read need a fresh unwrap and show the denial. Test denial of a fresh unwrap and the barrier separately, with a cached input as a case of its own. Until the sealing conflict is settled, record the full-outage barrier witness as open under F-B33-01. Introspection may show only the named metadata. Verify that it contains neither fixture keys nor protected fixture bytes in any supported encoding. Keep the cache size, barrier-drop, inventory and shutdown checks. Retain the production exclusion.

Evidence §4.5 adds:

> | T180 USE-60 | Core §§14.2, 15.1; D4 §§13.2, 14.2, 15 | Parts K1 to K11 below. Each participating test process, real workers among them, uses the same injected elapsed-clock origin and deadline view, separate from SQL time. Inject unreadable time at the covered boundary as its own fault. Every gate is proved to have fired. Counts and positive controls come from actual work, bytes and durable records | As stated with each part. A stopped process or an absent reply is no success | As stated with each part |

> | Part | What is done | Required | Fault that it catches |
> | --- | --- | --- | --- |
> | K1 Waits | Hold the first covered key request past the original deadline. In an actual read, save, redaction and worker step with covered material open, independently gate each reachable database, payload-store, key-store and replica wait. Release each before, at and after the deadline and with time unreadable | Each held wait is shown. The before control proceeds. The other cases refuse the next covered boundary. Any already submitted durable effect is counted separately | No check after a wait; expiry only after the deadline; unreadable time taken as in time; the deadline set after the unwrap |
> | K2 One late act | Hold past expiry once after the last check but before actual start, and once after actual start. Attempt the next use and handoff. Keep the withdrawal cases separate | One late start and one late finish, in separate runs. Refusal before the next use or handoff takes effect. Retained unused material is observed separately from use | The next act runs without a check |
> | K3 Rebuild | Use different deadlines on two inputs and on the output key. Let the earliest input expire while the others are live. Try verification and resealing. Rebuild in time from reopened inputs, then repeat with one removed. Check real callers' usable references before reacquisition, including returned fields and suspended iterators | The old part is never published. The part rebuilt in time is, and no derivative of the removed input. No usable reference to the old material is left | Verification or resealing renews the part; only the output key's deadline counts; a retry holds the first copy |
> | K4 Withdrawal | Use two inputs and a distinct output key and withdraw one input. Hold both sides of handoff, including a registered worker reply before installation. Test cache hits and refills with old snapshots while unresolved and after commit and purge. Ask for a stored result with its own key live and again after that key is purged. Include a current surviving-source control | Apart from the one limited step of K5, no new use from the withdrawn input, and no installation, cache entry, handoff or publication. The stored result is refused both times. The surviving source opens from a fresh snapshot | Only one input bound; a refill from an old snapshot; only the result's own key looked at; a surviving source refused for ever |
> | K5 One limited step | In a worker, a child and a daemon thread, separately hold an act before actual start and after submission. At the pre-start hold show that the final check has passed and the local act has yet to start. Commit the removal while each is still held, let unrelated work progress, then resume. Resume one helper only after it has learned of the cut. Try a durable effect at the same hold. Exercise each fence alone and both together, a lost commit reply, and a rollback followed by a different commit at the reused position, with late-reply and restart checks under Amendment 4 | The commit does not wait. Actual starts are observed as well as outputs: at most that one act starts, and none in the helper that has learned of the cut. Its output is never stored, used again, passed on, published or sent, and the durable effect is refused. For each fence alone and both together: the deadline refusal while held, and authorized confirmation after proved clearance. After proved rollback a fresh-snapshot success. After a lost reply the cut stays until the exact commit is proved | A restriction waits for a helper; a second act starts; withdrawn output is kept or sent; confirmation while a helper is held; the refusal outlives a rollback or ends without proof; a position alone taken as proof |
> | K6 Result of a restriction | Seal an independent result in time. Try a dependent expired preview. Stop a required seal before commit. Separately stall after submission | One committed restriction and one original durable result with the in-time independent seal. The preview is refused without a void. Before commit: the still-uncommitted restriction and the applicable attempt or dependency reply. After submission: the proven restriction, original outcome, both fences and eventual reply | A new key renews an expired input; expiry becomes a void; the reply stands for the restriction |
> | K7 Finished answer | Advance past expiry after the positive answer is fixed and proved in time, and deny fresh unwrap. Separately let a build start on time and finish late. Lose the right, end the session and leave either fence uncleared, each at the corresponding boundary | Exactly those bytes are sent under current rights, session and cleared fences. No protected send in any other case | The clock stops a finished answer; a start in time counts as a finish; a fence is skipped |
> | K8 Commit | Pass the deadline at the pre-send gate, for the append, the SQL commit and the publication. Advance past expiry separately at both post-submission gates. Run committed and rolled-back branches. Retry during uncertainty and after proof, including the restored result, receipt and unknown branches. Use W-58 for a decided correction without a classification read and Amendment 4 for the unlogged cut case | Effects, bindings and decisions are checked independently, outside the caller. No effect after a refused check. A proved commit stands once. Only proved rollback and absence permit a new effect after uncertainty | No check before the commit; a second effect; a late commit reported as failed |
> | K9 Archive | Use both archive-only keys separately with time expired and unreadable, in an operation that needs no ordinary content at that step. In matched cases try ordinary content under both faults and in time | The archive-only keys work. Ordinary content is refused under both faults and usable in time | The exception spreads to ordinary content; an archive key stops at the deadline |
> | K10 Boundaries | Map the independent inventory to real calls and observations of use, installation, handoff and durable publication. Exercise each boundary with a positive control, including front-end, worker, restore and upgrade paths | No boundary is missing | A path without a check |
> | K11 Attended | Pass the original deadline during each suspension or stop with an opened fixture still held: suspend and resume a dedicated host; separately stop a process without suspending the host | Elapsed time is shown, and refusal of the next actual use in both, with the matching in-time control | A clock that stands still during suspension |

The coverage named here is specified, not exercised. *Kept and shown:* nothing new.

## What the code does today

Found by search, not by a full reading.

- **Clock.** Keys, leases and copies use a clock that stands still during suspension, and the 60 s begin after the unwrap (`crypto.py`).
- **Withdrawal.** Cached keys are dropped inside the barrier's transaction, before its commit can be seen. Only the overview compares anything with that, and it compares the start of the read, not its snapshot. So an old snapshot can fill the cache again. The cache of decrypted segments already compares barrier epochs.
- **Use.** `lexical.py::open_copy` holds the first copy while it fetches a new key. Direct reads, search, coordination and the archive check use opened content after its last check. I found no check directly before a commit of the committer.
- **Long index parts.** `worker.py` fetches a new index key when the old one runs out, and goes on with the sealed output that it has. The rule ends this. A part for search by meaning is closed at 256 passages or a size limit, not by time.

## The read-through

- **With Amendment 13, Text S:** §15 sends uncertain, pending, decided and restored requests there.
- **With Amendment 14:** draft 5 (SHA-256 `3d5616ea6a4341fce0d22887630aa33b2b27ffe95cbae668dc7b4059aec478db`) is a separate proposal. If adopted, its §14.2 deletion-barrier exception and reply precedence govern K6 and the full-outage branch of KMS-1. Keep the original result identity, both fences and their original deadline.
- **With Amendments 11 and 16,** separate proposals too: reconcile recovery handoff and any earlier work budget before using their adopted rules together. A fresh key attempt does not reset an operation limit. A permitted rebuild of an answer has the per-build engine budget of §10.3 step 7 and core §14.2. Task and release limits still apply.

## Limits: what is not proved

- No product test was run; Gate B's code was not read.
- **One limited step.** How long it lasts and how often it happens are not measured, and a stopped helper has no bound. I did not check every place in the code where its output could be kept.
- **Long work.** P2 measured whole passes under an earlier rule (71 and 232 s for two made-up 10 MiB files). They give no time from first covered use to publication. Smaller complete segments can be published and reopened under current authority. If one span still cannot finish in time, search must evaluate it in the delta or report the gap. No expiry permits a partial checkpoint. A durable fragment design needs a D3 decision. The bound-workload target still applies.
- **Long single transactions.** A new key for a scope or an index wraps or hashes everything again in one transaction. Whether this fits into 60 s for a large scope is not measured.
- **State of the earlier findings.** Ruled in §15: F-A12-01 (Check; K2), F-A12-02 (Attempt; K1), F-B23-01 (Check; K1), F-B23-05 (the clock; K11), F-B35-01 (Withdrawal, Admission; K4, K5; its removal between check and use is what choice 1 allows once), F-B35-02 (Attempt; K3). F-D3-51 is met with choice 1, by Text 1 and Amendments 4 and 9. F-A12-04 has its separate proofs in T180, specified only. F-A12-03 needs nothing: this rule needs no restart. All stay open in the code.
- What would reopen it: a covered boundary that cannot check; a save of ordinary size that comes near 60 s; a key store on another machine.

## Draft 3 to draft 4, and where I differ from review 3

| Finding | Where | What differs, with the reason where it affects behavior |
| --- | --- | --- |
| F-A15-24 | For you; Text 1; Admission; K5 | Both choices are on the page. The disposition is not “awaiting” but a vote. Mine: a helper that has learned of the cut, or acknowledged disposal, starts nothing; otherwise clearance would prove nothing. Durable effects, handoffs and releases are no such step |
| -25 | Withdrawal, Admission | “A checked act that has yet to start is governed by the actual-start rule” became the one limited step. Draft 3's actual-start sentences are gone |
| -26 | §18 through Amendment 13; read-through | None |
| -27 | Result of a restriction; read-through; KMS-1 | Draft 5 for draft 4. The paragraph is divided between the read-through and KMS-1, so that no rule in force names a draft |
| -28 | Amendment 4; W-41; the C rows | None. The rows carry the words |
| -29 | K1, K2, K4, K5, K7, K8, K11 | In K5 one start is allowed and must be seen, and a second is the fault (choice 1). Mine: the helper that has learned of the cut, and the durable effect |
| -30 | What is covered; ENC-1 (e), (i); C-9.6-5a | (i) points to (e). In Check, a half-sentence for the two archive keys: the two rules would contradict each other |
| -31 | For you | The last sentence falls away. “Stuck program” and “copy to disk” stand once, under choice 1; “clearance” is “that its helpers have let go”; under choice 1 the list “stored, used again, passed on, published” is “kept or sent”; the sentences on a lost reply, on sends and on copies already sent are shortened to keep the page near 400 words. Mine: old words stay readable until the removal takes effect |
| -32 | Limits | None |
| -33 | Admission; read-through; this table | The older differences that review 3 did not question are in draft 3 |

## Lineage

The owner records and the older reviews are listed with their hashes in draft 1, the changes to drafts 2 and 3 in those drafts.

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_15_Draft_1_2026-12-25.md` | `dd28e3732fad85d170ddee4bd4465f7fad99486fbeb1a79c4b12ce019af7ca9d` |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_1_2026-12-25.md` | `f0b6be0eff1299a3a9f043d583e56982505295d56c9fde910737bb469731cb06` |
| `UPMS_D4_0_85_Amendment_15_Draft_2_2026-12-25.md` | `4fcbea46b9ae6462a4fab5afaf50a84a452b5fb59e30380a799c85fc89b11631` |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_2_2026-12-25.md` | `62a7bdcd69dee11a28a92f4878ff13ac8fe9a92b7ea199c32302a13a0f324e26` |
| `UPMS_D4_0_85_Amendment_15_Draft_3_2026-12-25.md` | `ab224609db0913574a1bd84cc542d57ab53dd4e82033b0aa69c735bbd8b27da7` |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_3_2026-12-25.md` | `cf3a28060941c51fc0fe41311260cdaa58fda37986d20da95c7f968b16784cff` |
| `UPMS_Increment_16c_Boost_P2_Report_2026-12-24.md` | `dc228ea9aa15fe52a6e36bbeda1513d82be3acb82fa2791139459671b4f5ace6` |
| `UPMS_Increment_16c_Boost_P17_Report_2026-12-25.md` | `d6835c76c7e21b36e9107199d5c3844c6a6734eb7b85e600652e44187baf84a2` |
