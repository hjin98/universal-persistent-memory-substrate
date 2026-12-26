# D4 0.85 · Amendment 15, draft 5: the 60 seconds are a check before each use

25 December 2026 · Written by Claude (AI, Opus 5.6), most of the rule in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified, not built.** An author cannot accept its own text. Codex's reviews did not pass drafts 1 to 4; it checks this draft, then you decide.

# For you

**One vote for a future build. Once the service stops showing old words because you deleted a note, corrected it or removed a passage, may a paused helper inside the service still do the one calculation it already checked?**

**1. Allow that step (recommended).** Every helper that already passed its check may do one private step with words it already has. It can start much later and can run for an unknown time. The service throws the result away before it can use, save or send it. The removal can take effect without waiting for those helpers. A send that was already allowed can finish. The service confirms the removal only after it proves that affected helpers have let go and affected sends have ended. It may never be able to confirm. The removal still holds.

This choice also adopts a check before each use of stored words or their keys, and after each wait. The 60 seconds start before the first use or key request, and include sleep. A pause can still delay one checked step. Unfinished work may have to start over. Saves and removals may take longer, and words can still be read before the removal takes effect. A save already sent to storage can finish. A saved change still counts if the reply is lost. Ask with the same request number. The answer may still be pending or unknown. A finished reply can go out later only if the service still allows it.

Searches can give less. Long notes may remain out of the index. Search checks their text where it can and says where it could not. Rebuilding an index, replacing a key or cleaning up a removal can stay unfinished. Recovery or upgrade can keep the service closed longer. The two keys used only to open or seal an archive can outlast the time limit. Ordinary words opened during that work still have a limit.

**2. Keep the strict rule. Blank counts as 2.** No new step may start after removal takes effect. A way to enforce that without waiting for a stopped helper has yet to be shown. The build may need a change to where work runs or may have to drop a feature. The new time checks wait meanwhile. Today's written safeguards and the gaps in today's program remain.

Neither choice changes today's program. Under either choice, a stuck program can retain old words, the computer may write memory to disk, and copies already sent cannot be taken back.

# The texts, for the reviewer

SSDP 7.2.1 · D3, then D4 and evidence. Nothing here is needed for the vote. Choice 1 ratifies Texts 1–4 together and supplies the written follow-on for D-223 question 4. It authorizes no running implementation, accepts no code and closes no evidence. Choice 2 or blank ratifies none of these texts. It leaves question 4 awaiting the required texts. The other D-223 questions retain their separate conditions. The base is the core 6.34 with its Amendment 1 (D-223), and D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13. 

**"Old" and "New", or a row of a table:** the old text stands exactly once in the named file, and no accepted amendment replaces it. In a table row `\|` is the character `|`, “[…]” is everything between the two ends, and “**+**” leaves the old text and adds the words after it.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` | §§9.2, 9.4, 10.1, 12.4 and 15 (D1), D3 |
| `UPMS_Core_6_34_Amendment_Draft_6_2026-12-25.md` | `86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4` | question 4: the reason, §14.2 and T180, D3 |
| `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` | R5 and R11 item 1, D3 |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§9.6, 10.3, 12.7, 13.2, 15 and 24 (R-14) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | §§2.3, 8 (D1, T180), 8.1, S-7, KMS-1, ENC-1, C-3.2-9, -10, C-9.6-1a, -5a, C-15-4, -11, -13, -13a; the new row T180 in §4.5 |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` | point 1, four places |
| `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` | A15 and W-41 |
| `UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md` | `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad` | the row for §18 |
| `UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` | “Key cache” |

**Scientific record: none material:** no meaning of D1 or method of D2 changes.

**SERIOUS CHALLENGES to D3.** (1) *The moment a removal takes effect* (F-A15-24, -34). The core forbids a new local derivation after the cut; no shown mechanism prevents one in a paused helper without making the removal wait. The vote decides it. (2) *Progress* stays open: a long span can fail on every attempt (“Limits”).

## Text 1: the core (D3)

Old (core §9.4, end of the paragraph on barrier commits):
> Restricted cleanup and audit transitions remain possible without re-serving content.

New:
> **+** **The private step.** A deletion, correction or redaction barrier in Slice 1a-core may race with one already checked local act per affected helper. A helper is a worker, its child process or a daemon thread. Before commit it must have passed the final time, authority and input checks for that exact act with those exact inputs. Only a private calculation on material already held in memory may start after commit, before the helper observes that commit. A check grants no batch or second act. It is invalid once the helper learns of the cut, acknowledges disposal or is fenced for another reason. It permits no fresh acquisition, cross-thread or process handoff, use of a processor outside the helper, release or durable effect. It does not waive any other permission, closure or purge rule.
>
> Keep the act and output in that helper's private scratch memory. It must not change shared state or leave output in a cache, file, log, trace, counter, reply or later calculation. Discard it at the first safe opportunity and before any other use or handoff. Unreachable bytes may remain in memory or be paged by the host. The barrier commits without waiting for that act. Confirmation requires proved helper and send clearance. Several helpers may each have such an act, and a stopped helper has no bound on when it resumes.

| Place | Old | New |
| --- | --- | --- |
| Core §9.2 | Asynchronous indexing, extraction, screening and overview work use only eligible inputs and permitted processors. | **+** §10.1 says how the private step of §9.4 stands to this. |
| Core §10.1 | Timing and resource side channels are measured separately; no constant-time claim is made. | **+** The private step in §9.4 is discarded work. It can feed no candidate, ranking, estimate, count, explanation, continuation, processor input or answer. Apply the ordinary eligibility rules to every continuing read and all its inputs. The exception supplies no permission during quarantine, restricted restore, registry fencing or another closure. |
| Core §12.4, state `serving_blocked` | No later release or new UPMS derivation can use the target; | No later release can use the target, and no new UPMS derivation except the private step of §9.4; |
| Core §15, invariant D1 | later affected release and UPMS derivation, | later affected release and, apart from the private step of §9.4, every later UPMS derivation, |
| Core Amendment 1, question 4, the reason | blocks new affected releases and derivations. | blocks new affected releases and, apart from the private step of §9.4, new affected derivations. |
| Core Amendment 1, question 4, §14.2 | expired or the clock is unreadable. | expired or the clock is unreadable, except for use of the per-archive key and its recovery key solely for that archive operation. The exception gives no permission to use ordinary opened content or the keys that protect it. |
| Core Amendment 1, question 4, T180 | Observe late start and late finish of […] and release checks still in force. | **+** Where the private step of §9.4 is used, observe its start after a commit in each kind of helper and its disposal before any other use, and no start once the helper has learned of the cut or acknowledged disposal. |
| Annex 6.32, R5 | Timing side channels are measured separately; no constant-time claim is made (§10.1). | **+** §10.1 also covers the private step of §9.4. |
| Annex 6.32, R11 item 1 | caches (§14.2: at most 60 s) | caches (used and dropped under the rule of §14.2) |

Eligibility, release, recovery, and evidence duties stay in force except at the edits named here.

## Text 2: the rule

Insert the rule immediately before the unchanged final KMS bullet of D4 §15 (“- KMS unavailable: new unwraps are denied, …”):

> - **Use of keys and opened content.** It limits use, not how long something stays in memory.
>   - **Attempt and deadline.** Set the deadline before the first covered acquisition or use, including a cache hit, at most 60 s ahead on a clock that also runs during suspension. The attempt has expired when the deadline is reached. Requesting, generating or installing another key never extends an existing lifetime. Apply the earlier of this attempt's deadline and every inherited deadline. Every opened copy and every uncommitted derivative, including a sealed intermediate, keeps the earliest deadline of the inputs that made it. Sealed bytes may wait within that deadline. On expiry abandon the work, drop its usable references before reacquiring, and discard its temporary output under the operation's cleanup rules. Begin again by independently reopening authorized stored inputs and rebuilding the output. Reverification or resealing of the expired output does not renew it. Independently reopening a previously published record follows that record's own authorization and lifetime rules.
>   - **What is covered.** Cover every key that protects stored memory or a stored derivative, including protected fields, registry values, stored plans and results, and every opened copy or derivative. A key used solely for scope wrapping, log authentication, server authentication, control tokens or archive signing is outside the stored-content rule in that role. Every covered key or content item it opens remains covered. Fresh caller input acquires the earliest covered deadline when combined with covered material. A copy delivered outside UPMS is beyond this clock. The archive content key and recovery private key, used solely for their own archive operation, may be used after expiry or when the clock is unreadable. Neither exception permits a covered use of ordinary content.
>   - **Check.** One deadline and withdrawal rule serves all covered operations. Check before acquisition, each distinct local act, and each handoff or externally effective step. Check after every wait before accepting or using its result. Refuse if the attempt has expired or the clock cannot be read, except as stated for the two archive keys. A stop or suspension may delay the start or finish of one checked act past the deadline. This exception is for time only. Check again before accepting a returned value or producing a further effect. Workers, their children, maintenance, restore, upgrade and UPMS front ends check at their own boundaries. Drop expired cache entries at the first safe opportunity.
>   - **Withdrawal.** Bind every key and covered derivative to the authority snapshot, source identities and affected epochs of all its inputs. At every covered boundary check current authority and all source identities and epochs, including for a stored result whose own key survives. This holds for cached keys, stored plans and results, registry and coordination values, returned fields and worker leases. No stale input or dependent output may be newly used, cached, handed off or published after the applicable barrier or purge cut, subject to core §9.4 only at a covered barrier commit and to the restricted cleanup rule below. While the cut is unresolved, refuse every new affected check and any acceptance, installation, handoff, publication or release of affected material. A prior check for private computation gives no authority for any of those effects. Identify each tentative cut independently. Clear only that cut on proof of rollback, or replace it with the proved committed cut before admitting work. A position alone is insufficient. Keep the committed cut or an equivalent authoritative check for every older snapshot, process and outstanding reply, including across restart under §5.4. A currently authorized surviving source can open from a fresh snapshot. The worker fence of §13.2 covers every affected helper. The withdrawal sets of this section and §13.2 stay.
>   - **Restricted cleanup** may reopen a mixed segment under current cleanup authority and the ordinary time checks. Exclude withdrawn entries from the surviving representation and publish only against the current cut. Keep cleanup inputs private and dispose of them without serving them. This is cleanup under core §9.4 and annex R11.2, outside the late-step exception. Building, checking or restoring an archive keeps the rules of §§14.4 and 14.5 for units withdrawn since its snapshot.
>   - **Admission of conflicting work.** An affected act already started or submitted may finish that act. Only the one local step defined in core §9.4 may start late because of a committed barrier. The exception supplies no other permission. Discard withdrawn output before acceptance, installation, caching, handoff, publication or release. Order any durable effect itself against the cut. Close admission at a short boundary that cannot be held by a stopped helper or by a database, key-store or worker wait. Bring any path that cannot meet this rule to D3 before offering it. While waiting for a cut or retrying after it, first release any old snapshot, open material and lock held by that attempt. Keep the operation's other wait and recheck rules. This check adds no wait for unrelated work.
>   - **Result of a restriction.** An independent result starts its own deadline before requesting or making a covered key. A dependent result keeps its earliest input deadline. Required preparation, sealing and durability can delay a restriction before commit. Expiry before commit neither establishes a terminal result nor authorizes a void. After commit keep the restriction and original result identity. Preserve a recorded decision or finish its authorized recording from established facts. Apply §§6.2 and 14.2, the outage rule below and both fences. Apply any specifically authorized §14.2 result-sealing exception under that section's own conditions.
>   - **Finished answer.** An answer qualifies only after all protected bytes, sizes, marks and source dependencies for one release are fixed and a check then establishes that it finished in time. Later validation may refuse the fixed answer or require a new checked build. Release of that fixed answer follows current rights, session and applicable fences through the controlled send boundary of §13.2. The exception gives no new lifetime to material used to build the answer.
>   - **Refusal and retry.** Where the operation uses a payload refusal, `payload_unavailable{reason:key_deadline}` identifies a covered time check that refused a required step. Only a proved pre-entry refusal with no binding permits a fresh attempt as a new admission. After entry use the pending, uncertain or delivery rules for the established phase (§§6.2, 14.2 and 14.4), preserve the original binding and any decision, and apply the applicable fence and accounting rules. A time refusal gives no authority to defer sealing or report a terminal error, absence or loss. Keep earlier limits and each read's existing coverage reply. Preserve the first terminal result and its receipt. Apply the recorded script on decided replay under §§12.3 and 14.1 and W-58. An undecided retry keeps the confirmed target set or asks for confirmation again.

The whole row R-14 of D4 §24 becomes:

> | R-14 | Core §14.2's 60 s are measured from attempt start, before the first covered acquisition or use (§15). A refresh independently reopens authorized inputs under §15. A KMS denial of fresh unwrap is separate from a committed barrier and from the allowed late start or finish of one checked act. Only an immutable answer proved finished in time qualifies for the §15 release exception | The row limits use; absence from memory cannot be promised (core 6.34, Amendment 1) | None beyond §15 |

## Text 3: every other place points to §15

| Place | Old | New |
| --- | --- | --- |
| D4 §9.6, index keys | cached unwrapped for at most 60 s, like a | cached unwrapped and used like a |
| D4 §9.6, A | **Every decrypted copy expires at most 60 […] a revocation (§24 reading R-14);  | **Every decrypted copy follows “Use of keys and opened content” (§15)**, however often it is used;  |
| D4 §10.3 step 1 | the embedding comparison (core §10.1, R5). | the embedding comparison (core §10.1, R5, with its rule on the private step of core §9.4). |
| D4 §12.7 | A missed target is `purge_failed`, never hidden (T155, T168). | **+** “Restricted cleanup” (§15) governs its reads of mixed segments. |
| D4 §15, on purge | Nothing reads a purged unit, | Nothing reads a purged unit (“Restricted cleanup” below opens mixed segments, never such a unit), |
| D4 §9.6, process memory | Unwrapped keys and decrypted copies live at most 60 s (§15; the cache above). | §15 limits the use of unwrapped keys and decrypted copies, not their presence in memory. |
| D4 §13.2 | invalidates cached eligibility, | **+** withdraws keys and all that depends on them (§15, “Withdrawal”), |
| D4 §15 | are cached unwrapped for at most 60 s from their unwrap like data | are cached unwrapped and used like data |
| D4 §15 | caches unwrapped keys for at most 60 s and drops them at any barrier on their unit (core §14.2). | caches unwrapped keys and drops them at any barrier on their unit (core §14.2). “Use of keys and opened content” below limits their use. |
| D4 §15, introspection | identity, version, unwrap time; no key material) | identity, version, unwrap time, deadline, boundary decisions and opaque identities; no key or protected bytes) |
| Amendment 4, point 1, row for §3.2 | held for at most the key-cache bound of 60 s and revoked | used under §15 and revoked |
| Amendment 4, point 1 | A lease ends with its use, and […] key or its plaintext then exits. | A worker lease ends at the earliest of the end of its use, its own earlier limit and the §15 deadline. At the first safe opportunity the worker discards the material or exits. Keep the existing barrier and clearance rules. |
| Amendment 4, point 1, end of the registration paragraph | From the commit, affected new releases are blocked until both fences clear. | **+** For this rule the worker fence covers every affected helper that holds usable material or an outstanding allowance for the private act in core §9.4. Bind each holder and its allowance to the attempt and affected epoch before it can act. Clear it only on proved disposal and exclusion of stale replies and starts, or confirmed exit of that holder. A parent's exit does not prove a child's exit. Check all holders under the existing shared two-second deadline. Keep the restriction and block affected releases while either fence remains open, including on retry and restart. A fixed answer that holds a release right belongs to the send fence alone. |
| Amendment 4, point 1, its last reason | The work of such a worker is […] nothing that would have been kept. | The service discards withdrawn output even when the private step in core §9.4 runs. |
| Amendment 9, A15, new text | ends over its leases (§§9.6, 13.2) | ends over its leases (§§13.2, 15) |
| Amendment 9, A15, reason | §9.6 makes a worker exit that still holds a key past its time. | §15 lets a worker exit at expiry in place of discarding the material. Expiry itself is no proof of exit. |
| D4 §18, `payload_unavailable{reason}`, the end that Amendment 13 gave it | For a bare-zh correction, §12.3 gives the retryable classification refusals and their reasons. | **+** For any operation with a payload refusal, `key_deadline` identifies a covered time check that refused a required step. §15 gives the reply for each phase, before and after entry. |
| Profile 0.60, “Key cache” | At most 60 s, with barrier | Used under D4 §15, with barrier |

## Text 4: evidence

| Place | Old | New |
| --- | --- | --- |
| §2.3 | `barrier.before_ack`, `segment.mid_publish` | `barrier.before_ack`, `use.before_acquire` (before the first covered key request), `use.in_wait` (in one database, payload-store, key-store or replica wait), `use.after_check` (after a check, before the act is admitted), `use.mid_act` (after its start or submission), `use.after_open`, `use.before_handoff`, `use.before_next` (after a handoff, before installation or the next use), `commit.before_send` (before the final covered check at the actual append, SQL commit or publication submission), `commit.before_reply` and `commit.before_reconcile` (after submission), each armed for one named act, `segment.mid_publish` |
| S-7 | unwrapped keys live at most 60 s and are | unwrapped keys are used under D4 §15 and are |
| S-7 | a key past 60 s and across | a key past its deadline and across |
| KMS-1, mutant | Serving cached plaintext past 60 s; | Newly using cached plaintext after its deadline; |
| ENC-1 (e) | a refresh whose decryption is stalled 50 s after its unwrap and the KMS revoked 1 s after the unwrap; | with the application clock of T180: the initial live material opened before fresh unwraps are denied, separate successful and denied rebuild cases, and a refresh whose decryption completes just before the deadline and one just after it; |
| ENC-1 (e), oracle | every decrypted copy gone within 60 s […] fresh unwrap that the KMS logs; | a live cache hit and an in-time output keep the inherited deadline; a new check at or after expiry is refused; the single already checked act under §15 is allowed, its late output discarded before any subsequent use; the copy is evicted at the first safe opportunity; a rebuild comes only from independently reopened, authorized inputs, its fresh unwrap logged by the KMS; |
| ENC-1 (e), oracle | with the KMS revoked, no copy decrypted […] is used only until that deadline; | with fresh unwraps denied no rebuild succeeds; |
| ENC-1 (i), oracle | no cached copy of any derived key is ever older than 60 s from its unwrap (introspection) | a cached derived key follows the oracle of (e): inherited deadline, refusal at expiry, eviction at the first safe opportunity (introspection) |
| ENC-1 (l), oracle | identity, version, unwrap time) and contains | identity, version, unwrap time, deadline, boundary decisions, opaque identities) and contains |
| ENC-1, mutant | a copy used after its unwrap's deadline; | a newly checked use after the deadline; |
| §8.1 | KMS-1, T13 (c), BK-1, BK-8, BK-11 | KMS-1, T13 (c), T180, BK-1, BK-8, BK-11 |
| Amendment 9, W-41 | one process ends at its lease's deadline, one at a barrier, then ends repeat | force one process to exit at its lease's deadline and one at a barrier, then repeat such exits |
| Amendment 9, W-41 | W-41 \| §§3.1, 9.6, 13.2 \| | W-41 \| §§3.1, 13.2, 15 \| |
| §8, D1 | \| T02, I-2, T13, T156 \| | \| T02, I-2, T13, T156, T180 \| |
| C-3.2-9 | Workers receive data keys only for units their job names \| S-7 \| structural | Workers receive data and derived keys only for an attempt's named inputs \| S-7, ENC-1 (with Amendment 4) \| structural |
| C-3.2-10 | C-3.2-10 \| Worker-held data keys live at most 60 s \| S-7 \| structural \|  | C-3.2-10 \| Worker-held keys are used under §15 \| S-7, T180 \| structural; T180 specified \|  |
| C-9.6-1a | \| Index key cached unwrapped ≤ 60 s from its unwrap \| ENC-1(i), S-7 \| covered \| | \| Index key used under §15 \| ENC-1(i), S-7, T180 \| covered; new duties specified \| |
| C-9.6-5a | \| Each decrypted copy expires ≤ 60 […] unwrap \| ENC-1(e) \| covered \| | \| A live cache hit uses its inherited deadline; at expiry a newly checked use is refused, late output discarded and the copy evicted; rebuild only from independently reopened, authorized inputs (§15) \| ENC-1(e), T180 \| covered; new duties specified \| |
| C-15-4 | \| Unwrapped-key cache ≤ 60 s, dropped at any barrier on the unit \| S-7 \| structural \| | \| Unwrapped keys used under §15, dropped at any barrier on the unit \| S-7, T180 \| structural; T180 specified \| |
| C-15-11 | cached ≤ 60 s from unwrap, dropped […] ENC-1(i), ENC-1(j), V-9 \| covered \| | used under §15, dropped from caches by a barrier on a unit of their scope before any new release, listed by kind and version \| ENC-1(g), ENC-1(i), ENC-1(j), V-9, T180 \| covered; new duties specified \| |
| C-15-13 | Test-only key-cache introspection exposes no key material \| ENC-1(l) \| covered \| | Test-only key-cache introspection shows the named metadata and excludes fixture keys and protected fixture bytes \| ENC-1(l), T180 \| covered; new duties specified \| |

Old (evidence §8):
> | T174 to T179 (core 6.29) | BK-1, BK-2, BK-3 with BK-4, BK-5, BK-6, BK-7 |

New:
> **+** | T180 (core §15.1) | T180 USE-60 |

**S-7, ENC-1 (e), (i) and (l)** also say:

> Keep Amendment 4's named-input, disposal, late-reply, race and restart checks and Amendment 9's child-process checks. Introspection may show only the named metadata. Verify that it contains neither fixture keys nor protected fixture bytes in any supported encoding. Keep the cache size, barrier-drop, inventory and shutdown checks. Retain the production exclusion (C-15-13a).

**KMS-1 and C-15-10.** This governs over “the barrier still commits and is enforced; purge reports incomplete work” (KMS-1) and “barriers apply; incomplete purge reported” (C-15-10), and C-15-10 is “covered” only without the open case:

> Test denial of a required fresh unwrap, continued enforcement of an already committed barrier, and reporting of incomplete purge separately. The case that commits a new deletion during a full key-store outage remains open under F-B33-01.

**T145** adds: "Test purge and the authorized merge of survivors with held deletions, including exact comparison and no withdrawn output."

Evidence §4.5 adds:

> | T180 USE-60 | Core §§14.2, 15.1; D4 §§13.2, 14.2, 15 | Parts K1 to K11 below. Each participating test process, real workers among them, uses the same injected elapsed-clock origin and deadline view, separate from SQL time. Inject unreadable time at the covered boundary as its own fault. Every gate is proved to have fired. Counts and positive controls come from actual work, bytes and durable records | As stated with each part. A stopped process or an absent reply is no success | As stated there |

> | Part | What is done | Required | Fault that it catches |
> | --- | --- | --- | --- |
> | K1 Waits | Hold the first covered key request past the original deadline. In an actual read, save, redaction and worker step with covered material open, independently gate each reachable database, payload-store, key-store and replica wait. Release each before, at and after the deadline and with time unreadable | Each held wait is shown. The before control proceeds. The other cases refuse the next covered boundary. Any already submitted durable effect is counted separately | No check after a wait; expiry only after the deadline; unreadable time taken as in time; the deadline set after the unwrap |
> | K2 One late act | Hold past expiry once after the last check but before actual start, and once after actual start. Attempt the next use and handoff. Keep the withdrawal cases separate | One late start and one late finish, in separate runs. Refusal before the next use or handoff takes effect. Retained unused material is observed separately from use | The next act runs without a check |
> | K3 Rebuild | Use different deadlines on two inputs and on the output key. Let the earliest input expire while the others are live. Try verification and resealing. Rebuild in time from reopened inputs, then repeat with one removed. Check real callers' usable references before reacquisition, including returned fields and suspended iterators | The old part is never published. The part rebuilt in time is, and no derivative of the removed input. No usable reference to the old material is left | Verification or resealing renews the part; only the output key's deadline counts; a retry holds the first copy |
> | K4 Withdrawal | Use two inputs and a distinct output key and withdraw one input. Hold both sides of handoff, including a registered worker reply before installation. Test cache hits and refills with old snapshots while unresolved and after commit and purge. Ask for a stored result with its own key live and again after that key is purged. Include a current surviving-source control | Apart from the private step of K5, no new use from the withdrawn input, and no installation, cache entry, handoff or publication. The stored result is refused both times. The surviving source opens from a fresh snapshot | Only one input bound; a refill from an old snapshot; only the result's own key looked at; a surviving source refused for ever |
> | K5 Private step | **Step.** In a worker, a child and a daemon thread, hold an act before actual start, with its final check shown as passed, and separately after submission. Hold two helpers across the same commit. Commit the removal, let unrelated work progress, then resume. Separately try one new durable effect or handoff using withdrawn input after commit. **Helpers.** Leave the send fence and all ordinary worker leases clear while an affected daemon thread, then a child whose parent has exited, still holds material; where a child cannot outlive its parent, prove that instead (W-41). Repeat after restart where a holder can survive. **Cut.** Exercise each fence alone and both together, a lost commit reply, and a rollback followed by a different commit at the reused position, with Amendment 4's late-reply and restart checks | **Step.** The commit does not wait. In the positive case that uses §9.4, one actual start after the commit in each named helper, and disposal before any other use; the two helpers are observed separately. If a path prevents that start, proof of prevention without delaying the commit. Zero starts after learning of the cut or acknowledging disposal. The new effect or handoff is refused. For a prior submission, observe where the effect itself was ordered and establish the committed or rolled-back outcome independently. Authorized recording of a previously committed decision goes on. **Helpers, fences.** The deadline refusal and blocked release until that holder or fence clears, then authorized confirmation. **Cut.** After proved rollback a fresh-snapshot success; after a lost reply the cut stays until the exact commit is proved | A restriction waits for a helper; a second act; withdrawn output kept or sent; confirmation while a holder without a lease is left; a parent's exit taken for its child's; the refusal outlives a rollback or ends without proof; a position alone taken as proof |
> | K6 Result of a restriction | Seal an independent result in time. Try a dependent expired preview. Stop a required seal before commit. Separately stall after submission. Let a time check refuse a required step in each of the three phases: before entry, after entry, after commit | One committed restriction and one original durable result with the in-time independent seal. The preview is refused without a void. Before commit: the still-uncommitted restriction and the applicable attempt or dependency reply. After submission: the proven restriction, original outcome, both fences and eventual reply. The reply and the durable record of each phase are checked separately; no terminal error, absence or loss is reported for time | A new key renews an expired input; expiry becomes a void; the reply stands for the restriction |
> | K7 Finished answer | Advance past expiry after the positive answer is fixed and proved in time, and deny fresh unwrap. Separately let a build start on time and finish late. Lose the right, end the session and leave either fence uncleared, each at the corresponding boundary. After a finished answer passes the time check, commit an affected barrier and prove both fences clear before attempting its release | The unwithdrawn control sends the fixed answer, byte for byte, only under current rights, session and release checks. No protected send in any other case; after the barrier the original bytes are refused | The clock stops a finished answer; a start in time counts as a finish; a fence is skipped; a cleared fence frees a withdrawn answer |
> | K8 Commit | Pass the deadline at the pre-send gate, for the append, the SQL commit and the publication. Advance past expiry separately at both post-submission gates. Run committed and rolled-back branches. Retry during uncertainty and after proof, including the restored result, receipt and unknown branches, and check the reply and record of each phase as in K6. Use W-58 for a decided correction without a classification read and Amendment 4 for the unlogged cut case | Effects, bindings and decisions are checked independently, outside the caller. No effect after a refused check. A proved commit stands once. Only proved rollback and absence permit a new effect after uncertainty | No check before the commit; a second effect; a late commit reported as failed |
> | K9 Archive | Use both archive-only keys separately with time expired and unreadable, in an operation that needs no ordinary content at that step. In matched cases try ordinary content under both faults and in time | The archive-only keys work. Ordinary content is refused under both faults and usable in time | The exception spreads to ordinary content; an archive key stops at the deadline |
> | K10 Boundaries | Map the independent inventory to real calls and observations of use, installation, handoff and durable publication. Exercise each boundary with a positive control, including front-end, worker, restore and upgrade paths | No boundary is missing | A path without a check |
> | K11 Attended | Pass the original deadline during each suspension or stop with an opened fixture still held: suspend and resume a dedicated host; separately stop a process without suspending the host | Elapsed time is shown, and refusal of the next actual use in both, with the matching in-time control | A clock that stands still during suspension |

The coverage named here is specified, not exercised.

## The read-through and the sweep

Amendments 11 draft 8, 14 draft 6 and 17 draft 3 are separate proposals. If later adopted, apply their own restore, sealing and reply rules together with §15. Under Amendment 14, a time refusal that is the first blocked required step uses `payload_unavailable{reason:key_deadline}` with that amendment's fields for the proved phase and its fence and authorization precedence. Its §14.2 prerequisites, typed seal-outage rule and KMS-1/W-66 oracles govern a deletion during a full key-store outage, and only its own conditions allow sealing that original result later. An expired attempt during restore proves no absence or loss and clears no hold. Reopen ordinary content under current authority before resuming its use. Leave archive-key use and a verified, already committed outcome under their own rules. A fresh key attempt does not reset an operation limit. A permitted answer rebuild has the per-build engine budget of §10.3 step 7 and core §14.2. Task and release limits still apply, and so does the 200 ms budget that Amendment 16 proposes.

**The sweep.** Searched in the joined accepted texts (D1 1.22, D2 1.18, core, annex, D4, evidence, profile, all amendments) with this draft applied: barrier, purge, quarantine, revoke, withdraw, lease, TTL, expire, deadline, evict, cache, stale, eligible, closure, unwrap, decrypt, reopen, 60 s.

- **Changed or given a pointer:** the places in Texts 1 to 4.
- **Found 1.** §15 would have forbidden building, checking and restoring an archive that holds a unit deleted since its snapshot (D4 §§14.4, 14.5, BK-1). “Restricted cleanup” now says that those rules stay.
- **Found 2.** In T02 (a) a removal is confirmed while a sender still holds a fixed answer whose right is fenced. So a fixed answer belongs to the send fence alone (Amendment 4).
- **Fits:** core §§2, 7.3.6, 7.3.7, 9.1, 9.5, 12.3, 12.7, 13; annex R11.2, .3; D4 §§5.4, 6.2, 7.1, 9.2, 9.3, 11.2, 12.3 to 12.6, 14.2, 14.6; Amendments 3, 7, 8, 10, 12, 13; X9, I-5, C-13.2. They govern commits, readers, releases, results or closed instances.
- **D1 and D2** leave deletion mechanics to D3 and bind eligible populations, exact targets and honest gaps. Nothing there forbids the step.

## Limits: what is not proved

- No product test was run; Gate B's code was not read.
- **Private step.** Its length and frequency are not measured. I did not check every place in the code where its output could be kept.
- **Long work.** P2 reported whole worker passes of 71 seconds for the repeated-number input and 232 seconds for the input with a 333 MB index body, under an earlier rule. Neither measures time from first covered use to publication. Smaller complete segments can be published and reopened under current authority. If one span still cannot finish in time, search must evaluate it in the delta or report the gap. No expiry permits a partial checkpoint. A durable fragment design needs a D3 decision. The bound-workload target still applies.
- **Long single transactions.** A new key for a scope or an index redoes everything in one transaction. Whether a large scope fits into 60 s is not measured.
- **State of the earlier findings.** Ruled here: F-A12-01, F-A12-02, F-B23-01, F-B23-05, F-B35-01, F-B35-02 and F-D3-51. F-A12-04 has its proofs in T180, specified only. F-A12-03 needs nothing. All stay open in the code.
- What would reopen it: a covered boundary that cannot check; a save of ordinary size that comes near 60 s; a key store on another machine.

## Where I differ from review 4

Review 4's changes are applied at the named places. The departures that affect the rule or its proof:

| Finding | Departure | Reason |
| --- | --- | --- |
| F-A15-35 | The common reading stands in core §10.1; §9.2 and R5 point to it | It would stand three times |
| -35, -36 | Two sentences are mine: on archives, and on a fixed answer | “Found 1” and “Found 2” |
| -36, -39 | In K5, the case of a child that cannot outlive its parent | W-41 ends all processes of a killed worker, so the hold may be unreachable |
| -38 | §18 has the first sentence and a pointer. “Expiry … never authorize deferred sealing” is out | §15 has the full text, with the same rule |
| -39 | K5, K7 and ENC-1 carry its instructions in their cells, split into what is done and required; core T180 has a short form | Table form; the core does not name D4's parts |
| -40 | KMS-1 and C-15-10 get a sentence that governs, not an Old/New | Amendment 14 replaces the same old texts; so the order of adoption does not matter |
| -41 | Amendment 14 is draft 6; Amendment 16 is named | Newer draft; its budget is touched |
| -44 | Old texts of more than 20 words in tables show only both ends | Shorter; each end stands once in the hashed file |
| -43 | “a 333 MB index body” for “a 333 MB input” | P2: the input was 10 MiB of text, its index body 333 MB |

## Lineage

Earlier texts and reviews are listed in drafts 1 to 4.

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_15_Draft_4_2026-12-25.md` | `3b4b1d8c889fa12cd6ccdce0df045e43bb26bb1c4a2f9b598d9f8a4c9456ad94` |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_4_2026-12-25.md` | `dd3d6604dd39df489733704db28af2cf48e159620393eb0b96be11575c726d04` |
| `UPMS_D4_0_85_Amendment_14_Draft_6_2026-12-25.md` | `0ce7d062eadb8e9e36da12a758cf6b13c7fef9c93447dc101acdcb7adf06fc31` |
| `UPMS_Increment_16c_Boost_P2_Report_2026-12-24.md` | `dc228ea9aa15fe52a6e36bbeda1513d82be3acb82fa2791139459671b4f5ace6` |
