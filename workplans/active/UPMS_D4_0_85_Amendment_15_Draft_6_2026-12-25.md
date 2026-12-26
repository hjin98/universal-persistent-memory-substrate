# D4 0.85 · Amendment 15, draft 6: what a removal stops, and the check before each use

25 December 2026 · Written by Claude (AI, Opus 5.6) · SSDP 7.2.1 · **PROPOSED: not ratified, not built.** It replaces drafts 1 to 5, which did not pass review. Codex checks this draft, then you decide.

# For you

**One vote, on rules for a future build.** You delete a note, correct it, or remove words from it. Once this is saved, the service starts nothing new with the old words, apart from the exceptions below. But a helper inside the service may be paused just then. It had already been allowed to do one calculation with words that it holds. **May it still do that one calculation, if the result is thrown away?**

| | 1. Yes (recommended) | 2. No. A blank counts as 2 |
| --- | --- | --- |
| **What it means** | The removal takes effect without waiting for paused helpers. Each may still do its one calculation, perhaps much later. Nothing may use, save or send the result | No helper may start such a calculation. Nobody has shown how to ensure that without making your removal wait for a paused helper |
| **The 60 seconds** | Also adopted: the program checks before each use that the work with a key began less than 60 seconds ago | This check waits too |
| **What it costs** | Slow work is refused or begins again. A very long note can stay out of the index; search then says what it did not check. Saves, removals, restores and upgrades can take longer or stay unfinished | Today's rules stay, and so do the known gaps in today's program. A stricter design has to be found first |

**With either choice, by the rules:**

- An answer that is already being sent can finish. What has left cannot be called back. An answer with the old words that was only ready to be sent is stopped.
- The service may say "done" only when its helpers have let go of the words and no such sending is under way. Choice 1 adds helpers that today's rules do not name. If a helper hangs, "done" may never come. The removal still holds.
- A corrected note stays in its history, beside the correction. Backups, restores and the cleanup itself still handle stored copies, under their own rules.
- A hanging program can keep old words in memory, and the computer can write memory to its disk.

**With choice 1,** one step that was already checked can also run after the 60 seconds, if the computer pauses at that point.

**Not measured:** how often and how long such late calculations run; how much time the checks add; whether the largest index pieces and key changes fit into 60 seconds. Under an older rule two whole index runs took 71 and 232 seconds.

Choice 1 approves rules. It changes nothing in the program until that is built, tested and accepted.

# The texts, for the reviewer

D3, then D4 and evidence. Choice 1 ratifies Texts 1 to 4 together. D-223 requires them before question 4 of the core's Amendment 1 may be used. Choice 2 or a blank ratifies none. No meaning of D1 and no method of D2 changes.

**SERIOUS CHALLENGE to D3, decided by the vote.** Core §12.4 and invariant D1 forbid every new derivation after a barrier. No mechanism is shown that keeps a stopped helper from starting a calculation it has already checked, unless the commit waits for it. Text 1 says what counts as a derivation there.

Each Old text stands once in its file and is the present text. “**+**” keeps it and adds the words. “[…]” is all between the two ends; `\|` is `|`.

## Text 1: the core and the annex (D3)

Old (core §9.4):
> Restricted cleanup and audit transitions remain possible without re-serving content.

New:
> **+**
>
> **What a removal stops.** Once a deletion, redaction or correction has committed, nothing that it withdraws may be newly opened, installed in a cache or index, handed to another holder, published, released or made durable. The section on that removal says what it withdraws, and from which use. A key or content that arrives after the commit on an earlier request is discarded unused. Work that another section authorizes on withdrawn material (history, cleanup, merge, archive, backup, restore, upgrade) keeps that section's conditions, eligibility and closures included. This paragraph neither widens nor narrows them.
>
> **What may still finish.** The commit waits for no helper. A helper that does not yet know of the commit may start or finish the one private calculation that it had checked before, unsealing included, on keys and bytes already in its own memory. The output stays there and is discarded unused. A helper that knows of the commit starts nothing more on that material. Work discarded in this way is no use, indexing or derivation in §§9.2, 10.1 and 12.4 (`serving_blocked`), invariant D1, Amendment 1 (question 4) and annex R5. Both fences must still clear before the removal is confirmed.

| Place | Old | New |
| --- | --- | --- |
| Core Amendment 1, §14.2 | Before first requesting or making a stored-content key, set the attempt deadline at most 60 seconds ahead. | An attempt starts immediately before it first requests, makes or uses a stored-content key or anything opened with one, a cache hit included. Its deadline is set then, at most 60 seconds ahead. |
| Same | Reject if expired or the clock is unreadable. | Reject if expired or the clock is unreadable. Only the two archive keys named below are exempt, each in its own archive operation. |
| Same | Every opened copy and derivative keeps the earliest input deadline. | Every opened copy, and every derivative until it is committed, keeps the earliest input deadline, even when sealed. Verifying or sealing it again renews nothing. |
| Core Amendment 1, T180 | with all barrier and release checks still in force. | **+** Hold a checked calculation across a removal's commit: the commit does not wait, and the output reaches nothing. Where a path prevents the late start, prove that instead. |
| Annex R11, item 1 | caches (§14.2: at most 60 s) | caches (used and dropped under core §14.2) |

## Text 2: D4 §15

Old (D4 §15, end of the item on the recovery key pair):
> A new recovery key pair applies to later archives only, and the earlier ones keep their key.

New:
> **+**
> - **Use of keys and opened content.** Core §14.2 (Amendment 1) gives the check, the one start of the 60 s and what renews them. Core §9.4 gives what a removal stops. UPMS keeps both as follows.
>   - **Covered** are every key that protects stored memory or anything derived from it, and all that is opened with one, in every process, restore, archive and upgrade included: protected fields, registry values, stored plans and results too. A key is not covered in its use to wrap other keys, to authenticate the log, the server or tokens, or to sign archives. A caller's input has no deadline of its own.
>   - **One check for each act.** Before each use, and again after each wait, the holder checks that the deadline lies ahead and that current authority and epochs still allow every input. A check covers one act and no later handoff or submission. Work that needs more than 60 s consists of several attempts. Each opens its inputs again, or takes a cached copy with the deadline that the copy already has. It carries over only what is committed.
>   - **Bound inputs.** Every key, cached copy, lease, derivative, and stored plan or result carries the identities and epochs of all its inputs. A result whose own key is alive is refused when one of its inputs is withdrawn from that use. While it is unknown whether a removal has committed, the check treats it as committed. Only its proved rollback ends that, never a reuse of its position.
>   - **Effects.** Each effect that core §9.4 names is ordered against the commit itself, as leases are in §13.2; an earlier check is not enough. No stopped helper, and no wait for a key store or a worker, may hold up that ordering. An effect submitted before the commit or the deadline keeps its proved outcome.
>   - **A finished answer** has all its bytes and sources fixed, and a check after that was in time. The deadline then no longer applies to it. Rights, the session and fences do (§§5.4, 13.2).
>   - **A refusal for time** is `payload_unavailable{reason:key_deadline}`. An operation with another refusal for a failed step uses that one, with this reason. It says only that a step was not done. It proves no absence, loss or damage, decides no entry and clears no hold. Before its entry the request has bound nothing; a known entry stays pending; a committed result and its receipt stand (§§6.2, 14.2). Reads keep their coverage reply.

## Text 3: small places

| Place | Old | New |
| --- | --- | --- |
| Amendment 4, point 1 | From the commit, affected new releases are blocked until both fences clear. | **+** For this fence a worker is every holder of affected keys or opened content: a worker process, its child, and a thread of `upmsd`. Each is registered before it opens anything. It clears by discarding all of it, or by its own proved exit; a parent's exit does not prove its child's. Only the fixed bytes of an answer that are bound to a release right and serve nothing else belong to the send fence alone. |
| Amendment 4, point 1 | held for at most the key-cache bound of 60 s and revoked | used under §15 and revoked |
| Amendment 4, point 1 | A lease ends with its use, and […] key or its plaintext then exits. | A lease ends with its use, at its own earlier limit or at the deadline of §15, whichever is first. The worker then drops the key and its plaintext at the first safe opportunity, or exits. |
| D4 §9.6, index keys | cached unwrapped for at most 60 s, like a data key (§15) | cached unwrapped and used like a data key (§15) |
| D4 §9.6, A | **Every decrypted copy expires at most 60 […] (§24 reading R-14); | **Every decrypted copy is used under §15, “Use of keys and opened content”**, however often it is used. After its deadline a segment is used again only by unwrapping its key anew and decrypting it again; |
| D4 §9.6, process memory | Unwrapped keys and decrypted copies live at most 60 s (§15; the cache above). | §15 limits the use of unwrapped keys and decrypted copies, not their presence in memory. |
| D4 §15 | are cached unwrapped for at most 60 s from their unwrap like data keys | are cached unwrapped and used like data keys |
| D4 §15 | caches unwrapped keys for at most 60 s and drops them | caches unwrapped keys, uses them as stated below and drops them |
| D4 §24, R-14 | Core §14.2's "≤ 60 s TTL" applies […] with the latency cost reported | Core §14.2's 60 s limit the use of keys and copies, not their presence, and count from the start of the attempt (§15). A background refresh is a new attempt. A finished answer follows §13.2 alone \| A key withdrawn by the KMS goes out of use; absence from memory cannot be promised \| None beyond §15 |
| Profile 0.60, “Key cache” | At most 60 s, with barrier | Used under D4 §15, with barrier |

## Text 4: evidence

| Place | Old | New |
| --- | --- | --- |
| §2.3 | `barrier.before_ack`, | `barrier.before_ack`, `use.in_wait`, `use.after_check` (before the act starts or is submitted), `use.mid_act`, `use.after_submit`, each armed for one named act, |
| S-7 | unwrapped keys live at most 60 s and are | unwrapped keys pass no check after their deadline (D4 §15) and are |
| ENC-1 (e), oracle | every decrypted copy gone within 60 s […] is used only until that deadline; | no decrypted copy passes a check after its deadline, however often used, and it leaves the cache at the first safe opportunity; a later use needs a fresh unwrap that the KMS logs; with the KMS revoked, a refresh that ends late is discarded, and one that ends in time passes checks only until its deadline; |
| ENC-1 (i), oracle | no cached copy of any derived key is […] leaves the key absent from the cache, | no derived key passes a check after its deadline, and an expired one leaves the cache at the first safe opportunity (introspection); a denied refresh installs nothing and extends nothing, |
| Amendment 9, W-41 | one process ends at its lease's deadline, | one process is made to exit at its lease's deadline, |
| §8, D1 | \| T02, I-2, T13, T156 \| | \| T02, I-2, T13, T156, T180 \| |
| §8.1 | \| S-7, KMS-1, T13 (c), BK-1, | \| S-7, KMS-1, T180, T13 (c), BK-1, |
| C-3.2-10 | Worker-held data keys live at most 60 s | Worker-held keys are used under §15 (T180) |
| C-9.6-1a | Index key cached unwrapped ≤ 60 s from its unwrap | Index key used under §15 (T180) |
| C-9.6-5a | Each decrypted copy expires ≤ 60 […] after revocation; | Each decrypted copy is used under §15 (T180); access never extends it; late decryptions discarded; |
| C-15-4 | Unwrapped-key cache ≤ 60 s, dropped | Unwrapped keys used under §15 (T180), dropped |
| C-15-11 | cached ≤ 60 s from unwrap, dropped | used under §15 (T180), dropped |

In these five rows “covered” and “structural” hold for the unchanged duties only. T180 is specified, not exercised. Evidence §4.5 adds:

> | T180 USE-60 | Core §§9.4, 14.2, 15.1; D4 §§13.2, 15 | Parts U1 to U10 below, with real processes and one injected elapsed clock, separate from SQL time | As stated with each part. Every gate is shown to have fired. Effects are counted from bytes and durable records. A control that must succeed stands beside each refusal. A missing reply is no success | As stated there |

> | Part | What is done | Required | Fault caught |
> | --- | --- | --- | --- |
> | U1 Clock | In a read, a save, a redaction and a worker step, hold each reachable wait (database, payload store, key store, replica). Begin one attempt with only a cache hit, one by making a key. Make the clock unreadable | In time the work goes on. At the deadline, after it and without a clock the next use is refused. Both attempts have their deadline before that first use | No check after a wait; a start at the unwrap |
> | U2 One act | Pass the deadline between the check and the act, and separately during the act. Do so at the log append, the SQL commit and the publication, before and after submission | Only that act runs late; the next is refused. Unsubmitted: no effect. Submitted: its outcome, established independently, stands once | A check that covers two acts; a late commit called failed |
> | U3 Renewal | Let the earlier of two input deadlines pass; verify and reseal the output. Then rebuild from reopened inputs, once with one input removed. Reopen a published record | The expired output is never published, the rebuilt one is, nothing of the removed input is, and the record opens | A new key or seal renews old work |
> | U4 Removal | In a worker, its child and a daemon thread, hold a checked calculation before its start, and separately during it. Commit a removal, then resume. Try each effect of core §9.4, also from an old snapshot, a late key reply and a stored result with a live key. Lose the commit's reply; roll back and reuse the position; restart | The commit does not wait. One late run for each helper is shown, or its prevention proved; none starts once the helper knows. The output is found nowhere. Every effect is refused. Use returns only after a proved rollback | A commit that waits; output kept; only the output's key looked at; a position taken as proof |
> | U5 Other work | After a removal: a fresh history read of a corrected revision; search by vector after a language-tag correction; a note whose source is deleted; T145's merge with a purge held; an archive cut between barrier and purge, and BK-1; the safety copy; Amendment 8's U3, U4 and comparison. Repeat with opened material expired | What each section requires, as without this rule. The historical answer is newly built. No withdrawn entry returns to service. Expiry gives a refusal or a new attempt; copies and holds stay | A rule that blocks authorized work, or lets withdrawn entries through with it |
> | U6 Fences | T02 (a) with a sender that holds only the fixed bytes, then one that also holds source text. A thread without a lease; a child whose parent has exited, or proof that none outlives it. Each with any supervisor dead, its channel blocked, and the interpreter stalled after the check | First case: confirmed, and `release_revoked`. Others: `barrier_deadline_failed` and blocked releases, after a restart too, until that holder clears; then confirmed | The holder excused with its answer; a parent's exit counted for its child |
> | U7 Finished answer | Pass the deadline after the answer is finished; separately let a build begin in time and end late. End the right, the session, or the serving process's registry session; commit a removal | The finished answer leaves only with right, session and fences in order. All others are refused, and after a removal also once the fences clear | A start in time counted as a finish |
> | U8 Refusal | Let only the time check fail: before the entry, with a known entry, after the commit; in `--reissue`; in `upms upgrade`; in the lost-part check of X32 | The reason `key_deadline`. The durable record of that phase is unchanged: no void, loss or second effect. Hold, rollback, part and job stay | Expiry read as loss or as a decision |
> | U9 Archive keys | Use each with time expired and with the clock unreadable; beside it, ordinary content | The two keys work; ordinary content is refused | The exemption spreads |
> | U10 Everywhere | Exercise every boundary of an independently made list, in front end, worker, restore and upgrade. Attended: suspend a host, and separately stop a process, past the deadline | None is missing; the next use is refused in both | A clock that stands still in sleep |

## The rule against the ten cases

| Case | Result |
| --- | --- |
| Fresh history read of a corrected revision | Allowed: §12.3 withdraws it from current use, not from history |
| Language-tag correction, vectors | Usable: §12.3 withdraws only older analysis entries |
| Authored note, source deleted | Readable: §12.6 does not withdraw it; the source stays closed |
| Archive cut between barrier and purge | §14.5 governs; a restore purges the unit before serving |
| Mixed segment merged while a purge is held | §9.3 governs: it opens the segment and builds only from surviving input |
| Offline upgrade's comparison | Amendment 8 governs; long reading takes several attempts |
| Safety copy before a restore | §14.4 step 1 governs, with §14.5 for the archive |
| Send-only answer, same process holds source bytes | The answer under the send fence, the source bytes under the worker fence. Both must clear |
| Daemon thread as holder | Registered, and under the worker fence (Text 3) |
| Key service fails during a use | Opened content may be used until its deadline; a new key is refused with `kms`; a finished answer may leave |

The idea carries all ten. The two cases on holders needed sentences of their own in Text 3.

## The findings

| F-A15 | Answer |
| --- | --- |
| -24 | The vote; core §9.4 |
| -25 | “What may still finish”; the commit waits for no helper |
| -26 | Any operation can use the reason; no budget is touched |
| -27 | No longer applicable: no rule on sealing in an outage is made or changed |
| -28 | Lease keeps its own earlier limit; rows as edits |
| -29 | U1 to U7 |
| -30 | One exemption sentence; ENC-1 (e), (i); U9 |
| -31 | “For you”; “until it is committed” |
| -32, -43 | Limits, progress; the challenge stays open |
| -33, -44, -53 | The cuts are made |
| -34 | One checked calculation, own memory, output unused, none once the helper knows. Quarantine is not included |
| -35 | One definition in §9.4 for all named places; cleanup keeps its section |
| -36 | “Every holder”; U6 |
| -37 | The exemption stands once, in the core; U9 |
| -38 | “A refusal for time”, by phase; U8 |
| -39 | U4 (late run or proved prevention), U2, U7; ENC-1 (e) |
| -40, -50 | No longer applicable: the text changes nothing in an outage (Limits) |
| -41 | Rules only; other proposals: Limits |
| -42 | “For you” prices both choices |
| -45 | By the rule: each section says what it withdraws, and from which use; U5 |
| -46 | By the general sentence. “Nothing reads a purged unit” stays, since no permission is added; U5 |
| -47 | “Fixed bytes … serve nothing else”; own exit; U6 |
| -48 | One start and “until it is committed”, in the core; D4 points there; U1 to U3 |
| -49 | Core T180; ENC-1 (i); the five rows; U6 (supervisor) |
| -51 | “Proves no absence, loss or damage … clears no hold”; U8 |
| -52 | “For you”: being sent against ready, history, backups, rules only; other proposals: Limits |

## Sweep

Terms searched in core, annex, D4, evidence, Amendments 1 to 10, 12 and 13 and the core's, with raw hits: 60 s 69, TTL 7, expire 60, unwrap 44, decrypt 46, lease 24, derivation 24, eligible 157, at once 27, purged unit 4. Also removals near “never”, “nothing”, “no later”, “until”. I read the hits that concern a key, a cache, opened content or a removal.

- **Contradicted the rule; changed:** the places in Texts 1, 3 and 4.
- **Read through the definition in core §9.4:** core §§9.2, 10.1, 12.4, D1; annex R5; D4 §10.3 step 1.
- **Fits, untouched:** core §12.7 (“no new UPMS derivation” in containment stays strict); D4 §§9.3, 12.3, 12.6, 12.7, 13.2, 14.4, 14.5; KMS-1's mutant; Amendments 3, 7 and 8. Amendment 9, A15 gives an outdated reason (“§9.6 makes a worker exit”), but no contrary rule.

## Limits

- No product test was run and no code was read. T180 is specified only. F-A12-04 and F-D3-14 stay open until its parts are mapped and exercised; F-A12-01, -02, F-B23-01 and -05 stay open in the code.
- **Outage.** Whether a new deletion can commit while the key store is down is open (F-B33-01). KMS-1 and C-15-10 say yes; this text neither confirms nor changes them. Amendment 14 replaces those very texts.
- **Progress.** P2's 71 s (repeated numbers) and 232 s (333 MB index body) are whole passes, not times from first use to publication. Smaller complete segments can be published. If one span cannot finish in time, search uses the delta or reports the gap. A partial checkpoint would need a D3 decision. The workload target stays.
- **Other proposals.** The text stands without Amendments 11, 14, 16 and 17 and shares no Old text with the drafts listed below. Whichever is ratified later must be read against this one.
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
| `UPMS_D4_0_85_Amendment_11_Draft_8_2026-12-25.md` | `8ee44cbf30bd9c5355a3be5e6221df0272d6bec255acff91bd6e18276b42f9e5` |
| `UPMS_D4_0_85_Amendment_14_Draft_8_2026-12-25.md` | `d5787e5f2bb9c61e9098563ecab796dbc4e0e35f4b7d0eb0c1474a9b2dc779b5` |
| `UPMS_D4_0_85_Amendment_16_Draft_10_2026-12-25.md` | `a4868e1a570cf4f3413f02f45fdc1bf36da5e19121042aa164fb3548983d871e` |
| `UPMS_D4_0_85_Amendment_17_Draft_4_2026-12-25.md` | `2adaae9248ff4f242ff37f1ffbfad4468b98b68d4b56ddc9d94421c458b12479` |
