# D4 0.85 · Amendment 15, draft 8: the clock, checked before each use

25 December 2026 · Written by Claude (AI, Opus 5.6) · SSDP 7.2.1 · **PROPOSED: not ratified, not built.** Much of the wording is Codex's, from its reviews 6 and 7. Codex found draft 7 to be two decisions. This is the first. Codex checks this draft, then you decide.

# For you

**Should the service start one clock of at most 60 seconds just before it first asks for or makes a key for stored material, or first uses such a key or an opened copy?**

It checks each new use and after a wait, even if the material is already in memory. Time spent asleep counts. A paused step that already passed its check can still run late. Old words can remain in a hung program. The two archive keys keep their archive jobs. A finished answer can still go out if sending is allowed, and a save that took effect stands. Slow work can be refused or retried. Search says what it could not check. A restore or upgrade can stay unfinished.

- **Yes (recommended)** adopts these rules for a future build.
- **No or blank** leaves today's clock rules in place.

**Not part of this vote:** what a deletion, a correction or a removal of words does to keys and opened copies in memory. Today's accepted rules on that stay word for word. Amendment 21 asks about them separately. You can vote on the two in either order, and on this one alone.

The cost and frequency of late work have yet to be measured. This vote changes the rules for a future build. The program changes only after implementation, testing and acceptance.

# The texts, for the reviewer

D3, D4 and evidence. A yes ratifies Texts 1 to 4 together. No meaning of D1 and no method of D2 changes. Apply either decision to its own clauses. Question 4 of D-223 comes into use only after its named annex, worker-end, D4 and evidence companions are ratified and its required checks pass. Each approved text needs its own implementation and acceptance before use.

Each Old text stands once in its file and is the present text. “**+**” keeps it and adds the words. “—” deletes it. “[…]” is all between the two ends; `\|` is `|`.

## Text 1: the core and the annex (D3)

| Place | Old | New |
| --- | --- | --- |
| Core Amendment 1, question 4, choice 1 | (recommended)** \| An attempt starts when the work sets its deadline, before requesting or making its first stored-content key. | (recommended)** \| An attempt starts when the work sets its deadline, immediately before its first covered key request, creation or use, including use of an opened copy. |
| Core Amendment 1, “Attempt” | \| Attempt \| An attempt starts when the work sets its deadline, before requesting or making its first stored-content key. | \| Attempt \| An attempt starts when the work sets its deadline, immediately before its first covered key request, creation or use, including use of an opened copy. |
| Core Amendment 1, §14.2 | Before first requesting or making a stored-content key, set the attempt deadline at most 60 seconds ahead. | An attempt starts immediately before it first requests, makes or uses a stored-content key or anything opened with one, a cache hit included. Its deadline is set then, at most 60 seconds ahead. |
| Same | Every opened copy and derivative keeps the earliest input deadline. Only independently reopened, currently authorized material in a new attempt gets a new lifetime. Check internal use, cache reuse, handoffs, durable effects and release. | Every opened copy and uncommitted derivative keeps the earliest of its attempt deadline and its applicable input deadlines. Only independently reopening currently authorized stored content under its governing publication or commit rule can renew protected work. Sealing, verification and committing an intermediate staging record renew nothing. Check every new covered use, handoff, submission and release. Only the exact fixed bytes that passed the finished-answer check may be handed on and sent without a further key-time check under D4 §15. |
| Same | A late committed effect stands and its recorded outcome governs retries. | At the boundary that accepts a covered submission, admission requires its own still-live check. A check made by the caller before a pause does not admit a later submission. An admitted effect may finish after the deadline if its other conditions still hold. Establish what actually happened under the commit and recovery rules. Preserve every proved lawful outcome. Finishing or recording a staging effect renews no input. |
| Same | Only the per-archive key and its recovery key may last for that archive operation. | Only the archive content key and the recovery private key are exempt from time and unreadable-clock refusals when used for their authorized archive operations. |
| Same | Work already handed to the host may finish. A later handoff needs its own check or the completed-answer exception. | — |
| Core Amendment 1, T180 | with all barrier and release checks still in force. | **+** At the deadline run the failed supervisor, blocked channel and stalled interpreter separately. Compare authorized restart with restore and upgrade holds and registry-session loss. Require an unrelated allowed request after an authorized restart. Observe expiry, any stop request, any exit, and first further use independently. |
| Annex R11, item 1 | caches (§14.2: at most 60 s) | caches (used and dropped under core §14.2) |

The explanations beside question 4 say “Work already handed to the computer may finish after expiry”. Read them with the rule on admission above.

## Text 2: D4 §15

Old (D4 §15, end of the item on the recovery key pair):
> A new recovery key pair applies to later archives only, and the earlier ones keep their key.

New:
> **+**
> - **Use of keys and opened content.** Core §14.2 (Amendment 1) gives the check, the one start of the 60 s and what renews them.
>   - **Covered** are every key that protects stored memory or anything derived from it, and all that is opened with one, in every process, restore, archive and upgrade included: protected fields, registry values, stored plans and results too. A key is not covered in its use to wrap other keys, to authenticate the log, the server or tokens, or to sign archives. A caller's input has no deadline of its own.
>   - **The common rule.** Bind every protected input to its identity and applicable epoch. Check current authority at the boundary for the exact act. Preserve the recorded outcome of every proved lawful effect. On uncertainty reconcile under the existing rules before retrying.
>   - **One check for each act.** Before each use, and again after each wait, the holder checks the deadline and the authorization of the act. A check covers one act and no later handoff or submission. Start another attempt only as the operation's existing atomicity and comparison rules permit. Reopen its inputs or take a still-live cached copy without extending its deadline. Refuse work that cannot finish under those rules.
>   - **Effects.** At the boundary that accepts a covered submission, admission requires its own still-live check. A check made by the caller before a pause does not admit a later submission. An admitted effect may finish after the deadline if its other conditions still hold. Establish what actually happened under the commit and recovery rules. Preserve every proved lawful outcome. Finishing or recording a staging effect renews no input.
>   - **A finished answer.** Once all bytes and sources are fixed, the answer becomes send-only after a successful check of the still-live attempt and all input deadlines. Later handoff and send of those exact bytes need no key-time check. Reassembly, substitution, or a change in the sources requires a new in-time check. The answer still needs current rights, a live session, applicable registry authority and §13.2 admission and fences.
>   - **A refusal for time.** A time refusal alone adds reason `key_deadline`. If no entry exists it binds no request. If an entry exists it leaves the request pending until the existing decision rules can run. If entry existence is unknown, reconcile it before claiming no binding or retrying an effect. After commit it preserves the result and receipt identities and reports blocked delivery when needed. In `--reissue` use the dependency refusal for the blocked step, retain the unresolved hold and never claim the replacement is lost on this ground. In `upms upgrade` use `schema_unsupported{reason:key_deadline}` for a pre-commit time refusal and keep the batch and recovery-mark rules. In Amendment 3's lost-part check the deadline alone leaves the segment and job in place. Report the failed surface and prove that an authorized retry can rewrite it.
>   - **Removals.** Expiry and a completed answer give no new authority after a removal. Apply the existing barrier, cache-drop, send and holder-clearance rules, with any later ratified changes.

## Text 3: small places

| Place | Old | New |
| --- | --- | --- |
| Amendment 4, point 1 | held for at most the key-cache bound of 60 s and revoked | used under §15 and revoked |
| Amendment 4, point 1 | A lease ends with its use, and […] key or its plaintext then exits. | A lease ends with its use, at its own earlier limit or at the deadline of §15, whichever is first. The worker then drops the key and its plaintext at the first safe opportunity, or exits. |
| D4 §9.6, index keys | cached unwrapped for at most 60 s, like a data key (§15) | cached unwrapped and used like a data key (§15) |
| D4 §9.6, A | **Every decrypted copy expires at most 60 […] (§24 reading R-14); | **Every decrypted copy is used under §15, “Use of keys and opened content”**, however often it is used. After its deadline a segment is used again only by unwrapping its key anew and decrypting it again; |
| D4 §9.6, process memory | Unwrapped keys and decrypted copies live at most 60 s (§15; the cache above). | §15 limits the use of unwrapped keys and decrypted copies, not their presence in memory. |
| D4 §14.4 step 3, `--reissue` | and a new `execute_at` for a bulk deletion. | **+** “A refusal for time” (§15) applies to each step. |
| D4 §15 | are cached unwrapped for at most 60 s from their unwrap like data keys | are cached unwrapped and used like data keys |
| D4 §15 | caches unwrapped keys for at most 60 s | caches unwrapped keys under “Use of keys and opened content” below |
| D4 §15, last item | - KMS unavailable: new unwraps are denied, so new reads of affected payloads | - If the key store is unavailable, a step that needs a fresh unwrap gets the applicable dependency refusal with reason `kms`. Already opened authorized material follows the ordinary time and barrier checks. A finished answer follows the release rules above. Reads that need such an unwrap |
| D4 §15, last item | purge may remain incomplete and is reported (core §13). | every committed barrier stays in force and incomplete purge is reported (core §13). A new restriction and its result follow §14.2. |
| D4 §18, `payload_unavailable`, end (Amendment 13) | For a bare-zh correction, §12.3 gives the retryable classification refusals and their reasons. | **+** `key_deadline`: a refusal for time (§15). |
| Amendment 8, §18 | A refusal of `upms upgrade` adds `reason` | A refusal of `upms upgrade` adds `reason`, `key_deadline` for time (§15) |
| D4 §24, R-14 | Core §14.2's "≤ 60 s TTL" applies […] with the latency cost reported | Core §14.2's 60 s limit the use of keys and copies, not their presence, and count from the start of the attempt (§15). A background refresh is a new attempt that reopens its source. A finished answer follows D4 §15 and the release rules it cites \| A denied fresh unwrap makes no new copy. A previously opened, still-authorized copy keeps its existing deadline. A barrier withdrawing that use applies at once under its own rule. \| None beyond §15 |
| Amendment 9, A15, reason | §9.6 makes a worker exit that still holds a key past its time. | At the lease deadline, a new use check refuses. This rule resumes work after the process is proved to have exited. |
| Profile 0.60, “Key cache” | At most 60 s, with barrier | Used under D4 §15, with barrier |

**Kept word for word:** in D4 §9.6 A the drop “at any barrier affecting it”; in §15 the drop “before any new release” and “at any barrier on their unit”; the rest of Amendment 4 point 1; §13.2; and the matching words in S-7, ENC-1, C-9.6-5b, C-15-4 and C-15-11.

## Text 4: evidence

| Place | Old | New |
| --- | --- | --- |
| §2.3 | `barrier.before_ack`, | `barrier.before_ack`, `use.in_wait`, `use.after_check` (before the act starts or is submitted), `use.mid_act`, `use.after_submit`, each armed for one named act, |
| S-7 | unwrapped keys live at most 60 s | unwrapped keys pass no new use check after their deadline (D4 §15) |
| S-7, exercise | inspect the production build's interfaces and symbols for the introspection | inspect the production build's interfaces and symbols for the introspection. With an independently timed attempt, observe a live hit succeeding, then refuse a new check at expiry on the same cached entry. Observe disposal separately at the first safe opportunity |
| ENC-1 (c) | (c) the KMS unavailable; | (c) the KMS unavailable and no live authorized copy for the routes exercised; |
| ENC-1 (e) | a refresh whose decryption is stalled 50 s after its unwrap and the KMS revoked 1 s after the unwrap; | hold the refresh across the measured attempt deadline and run a separate in-time control, the KMS revoked 1 s after the unwrap; |
| ENC-1 (e), oracle | every decrypted copy gone within 60 s […] is used only until that deadline; | a live hit uses its unchanged deadline; after expiry a new check refuses and the entry leaves at the first safe opportunity; fresh use after expiry needs an independently authorized reopen, whose unwrap the KMS logs; with the KMS revoked, a refresh that ends late is discarded and one that ends in time is used under its own deadline; |
| ENC-1 (i), oracle | no cached copy of any derived key is […] leaves the key absent from the cache, | a live hit uses its unchanged deadline; after expiry a new check refuses and the entry leaves at the first safe opportunity (introspection); a denied refresh installs nothing and extends no deadline, |
| ENC-1, mutants | a copy used after its unwrap's deadline; | a new check accepts expired material; |
| ENC-1, mutants | a derived key cached indefinitely while refreshed periodically; | a refresh extends an existing copy's deadline; |
| KMS-1, setup and result | Stop the KMS; read payloads; commit […] after restart reads resume | Commit a barrier. Hold a required purge step unfinished and then stop the key store. Try a read that needs a fresh unwrap, a live hit and the expired copy. Recover the key store \| A read that needs a fresh unwrap returns `payload_unavailable{kms}`. An independent authorized live hit succeeds and a new check on the expired copy refuses. The earlier barrier stays enforced and the held purge is reported incomplete. After recovery a fresh authorized read succeeds. A new barrier during full outage needs its own test under F-B33-01. |
| KMS-1, mutant | Serving cached plaintext past 60 s; | A new check accepts expired plaintext; |
| C-15-10, claim to status | KMS down: `payload_unavailable{kms}`; barriers apply; incomplete purge reported \| KMS-1 \| covered | KMS down: a read that needs a fresh unwrap returns `payload_unavailable{kms}`; an independent authorized live hit succeeds until its deadline; the earlier barrier stays enforced; incomplete purge reported; a new barrier during full outage needs its own test (F-B33-01) \| KMS-1 \| specified pending exercise |
| Amendment 9, W-41 | one process ends at its lease's deadline, one at a barrier, | expire one lease, prove its next use refused, then make the process exit and observe that exit before reassignment; one process ends at a barrier, |
| Amendment 13, W-58 | A further retry delivers the same result and changes none of those counts. | **+** On time refusal before a new bare-zh correction commits, require `payload_unavailable{reason:key_deadline}`, no correction effect and the existing binding and retry rules. |
| §8.1 | \| §15 keys \| S-7, KMS-1, | \| §15 keys \| S-7, KMS-1, T180, |
| C-3.2-10 | Worker-held data keys live at most 60 s | Worker-held keys are used under §15 (T180) |
| C-9.6-1a | Index key cached unwrapped ≤ 60 s from its unwrap | Index key used under §15 (T180) |
| C-9.6-5a | Each decrypted copy expires ≤ 60 […] reuse needs a fresh unwrap | A live hit uses its unchanged deadline (T180); access never extends it; late decryptions discarded; fresh use after expiry needs an independently authorized reopen |
| C-15-4 | Unwrapped-key cache ≤ 60 s, | Unwrapped-key cache used under §15 (T180), |
| C-15-11 | cached ≤ 60 s from unwrap, | used under §15 (T180), |

In the C rows, C-15-10 aside, “covered” and “structural” hold for the unchanged duties only. T180 is specified, not exercised. Evidence §4.5 adds:

> | T180 USE-60 | Core §§14.2, 15.1; D4 §15 | The parts below, with real processes and one injected elapsed clock, separate from SQL time | As stated with each part. Every gate is shown to have fired. Effects are counted from bytes and durable records. A control that must succeed stands beside each refusal. For a stopped or dead responder, independently observe no acknowledgement and prove the pending restriction on retry or restart. Success requires an observed lawful effect or confirmation at the named boundary | As stated there |

> | Part | What is done | Required | Fault caught |
> | --- | --- | --- | --- |
> | U1 Clock | In a read, a save, a redaction and a worker step, hold each reachable wait (database, payload store, key store, replica). Begin one attempt with only a cache hit, one by making a key. Measure the start immediately before the first covered boundary, including a stalled first request. Check just before, at and after the earlier of the attempt and input deadlines. Make the clock unreadable | In time the work goes on. At the deadline, after it and without a clock the next use is refused | No check after a wait; a start at the unwrap; only one of the two deadlines counted |
> | U2 One act, one effect | Pass the deadline at three separate cuts: in a pause between the caller's check and admission; after admission, before the effect ends; between the check and a private act, and during that act. Do the first two for the log append, the SQL commit and the publication | Require refusal when expiry precedes admission, preserve a proved lawful outcome when expiry follows admission, and refuse the next check after the one late private act. Establish each outcome independently | A check that covers two acts; a caller's old check taken as admission; a lawful late commit called failed |
> | U3 Renewal | Let the earlier of two input deadlines pass; verify and reseal the output. A committed staging record is the renewal refusal control. Rebuild from reopened inputs, once with one input removed. Reopen a published record | The expired output is never published, the rebuilt one is, nothing of the removed input is, and the record opens | A new key, seal or staging commit renews old work |
> | U7 Finished answer | Advance past expiry only after the completion check, deny fresh unwrap and require exactly the fixed bytes on an otherwise authorized send. Separately let a build begin in time and end late. Reassemble, substitute and change a source after the check, once in time and once late. Separately deny each missing authorization, and allow a send already admitted under §13.2 to finish | As stated; the late build and each late change are refused | A start in time counted as a finish; an admitted send cut off; changed bytes sent on the old check |
> | U8 Refusal | Let only the time check fail: before the entry, with a known entry, with its existence unknown, after the commit; in `--reissue`; in `upms upgrade`; in the lost-part check of X32. Cross the torn and one-copy append, canonical commit and decision cuts with a stopped process | Before entry, require the applicable refusal and no binding. With an existing or uncertain entry, require the outcome warranted by reconciliation and no duplicate effect. A pre-commit upgrade returns `schema_unsupported{reason:key_deadline}` and preserves batch and mark semantics. Reissue returns the blocked step's dependency refusal with `key_deadline` and retains the unresolved hold. After commit, verify the same result and receipt identities, blocked delivery if applicable, and the recorded outcome on authorized same-request retry. In X32 the deadline alone leaves the segment and job in place. Report the failed surface and prove that an authorized retry can rewrite it | Expiry read as loss or as a decision; a claim of no binding without proof |
> | U9 Archive keys | Use each with time expired and with the clock unreadable; beside it, ordinary content | The two keys work; ordinary content is refused | The exemption spreads |
> | U10 Everywhere | Exercise every boundary of an independently made list, in front end, worker, restore and upgrade. Attended: suspend a host, and separately stop a process, past the deadline | None is missing; the next use is refused in both. Expiry, stop, exit and first further use are observed as core T180 says | A clock that stands still in sleep |

U4 to U6 left with the removal rule (Amendment 21). An injected elapsed clock by itself supplies no attended suspend proof. The F-A12-04 and F-D3-14 mappings and executions remain due before qualification.

## With other proposals

- **Amendment 21.** The two share no Old text. Their Old and New texts can be put in in either order. The common rule then stands once in §15. Combined time and removal cases run only when both rules apply.
- **Amendment 14, draft 11.** It replaces words in KMS-1 and C-15-10, which review 7 wants replaced whole here. Whichever is ratified second, these cells read, instead of its New text: KMS-1, setup, as above; result, as above with `{reason:kms}` and, in place of the last sentence, Amendment 14's words from “With log” to “run W-66.”; C-15-10, as above with `{reason:kms}`, “apply §14.2's prerequisite rule to live decisions” in place of the words on F-B33-01, tests KMS-1 and W-66. F-B33-01 stays open until its test has run.
- **All others.** In the drafts listed under “Lineage” a search for runs of five words found shared Old text only with Amendment 14. It covers those drafts only. Check the exact drafts and reconcile their effects before a combined vote.

## The findings of review 7

| F-A15 | Answer |
| --- | --- |
| -65 | Core §14.2; “Effects”, “A finished answer”; U2, U7 |
| -66 | R-14; A15; “One check”; “A refusal for time”; S-7; U8; W-58 |
| -69 | KMS-1; C-15-10; ENC-1 (c); the T180 row. U5 and the restore sentence: Amendment 21 |
| -70 | This text is part (a), with its bridge, ballot and common rule |
| -71, -72 | Limits |
| -64, -67, -68 | Amendment 21 |

**Departures.** The rest is word for word, fitted only to the sentence or cell around it.

| Finding | Departure | Reason |
| --- | --- | --- |
| -65 | In the core the text on admission stands at the second sentence; the first is deleted | It would stand twice in one paragraph |
| -65 | The explanations beside question 4 get a reading | They keep the deleted sentence in other words; the review does not name them |
| -65 | U2 names the publication, the log append and the SQL commit; crossing with a barrier went to Amendment 21 | -70 |
| -69 | One sentence in KMS-1's setup names the reads that the result cell judges; C-15-10 carries the claim, not the procedure | The review gives one text for two cells and a claim |
| -69 | KMS-1 and C-15-10 share Old text with Amendment 14 | The review asks for whole cells “even if a later proposal needs a join”; the join is above |
| -70 | The supervisor cases of core T180 stand here at the deadline and in Amendment 21 at a removal | Both predicates need them |

## Read-through and limits

- I read this text whole once against the repairs, and the retained sentences around each Old text. Where the drop at a barrier stands beside a changed time rule, both still read as sentences.
- No product test was run and no code was read. F-A12-01, -02, F-B23-01 and -05 stay open in the code.
- **Outage.** Whether a new deletion can commit while the key store is down stays open (F-B33-01).
- **Progress.** P2's 71 s and 232 s (333 MB index body) are whole passes under an older rule, not times from first use to publication. It is not settled whether exact upgrade comparisons or the largest required publications can finish. If no authorized attempt can, refuse and preserve existing data, applicable holds and any proved committed outcome. Missing search work stays unevaluated. The closure, workload, atomicity and honest coverage duties stay. No partial durable checkpoint is authorized here.
- Neither a timeout nor eviction proves that the host erased copies.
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
| `UPMS_D4_0_85_Amendment_3_2026-12-23.md` | `221a74ab1c06411a1ea1c52a13d8bf2fca75754c47995e75ddfc1b382373b729` |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` |
| `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` |
| `UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md` | `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `UPMS_D4_0_85_Amendment_15_Draft_7_2026-12-25.md` | `9e838ac427f2381e566a0a254ca03ff7196f2f56d57d52ac37dd91dedfc71d76` |
| `UPMS_D4_0_85_Amendment_15_Sol_Review_7_2026-12-25.md` | `61f5a52961b7d76d356ed6a37458ad4a0dd635daa528b77b10e4b86808d93a4f` |
| `UPMS_D4_0_85_Amendment_11_Draft_8_2026-12-25.md` | `8ee44cbf30bd9c5355a3be5e6221df0272d6bec255acff91bd6e18276b42f9e5` |
| `UPMS_D4_0_85_Amendment_14_Draft_11_2026-12-25.md` | `2e1f2b201049fc785170f15316ccec469779ef6bafd912718d83a3fdf27c0410` |
| `UPMS_D4_0_85_Amendment_16_Draft_11_2026-12-25.md` | `ab2f902843644ebd627a31bc55b72738cc498e0ad5f944d283ae445e40cef2dc` |
| `UPMS_D4_0_85_Amendment_17_Draft_4_2026-12-25.md` | `2adaae9248ff4f242ff37f1ffbfad4468b98b68d4b56ddc9d94421c458b12479` |
| `UPMS_D4_0_85_Amendment_19_Draft_2_2026-12-25.md` | `4176257307c593d8ef5f3cdf1670dcd475d4b60581747792fbedfd13072918a0` |
