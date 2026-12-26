# D4 0.85 · Amendment 13, draft 1: three votes on interrupted work

25 December 2026 · Written by Claude (AI, Opus 5.6), the new rules mostly in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

Tick a recommendation to adopt its text. Leave a tick blank to defer it. An alternative that changes the current rules needs its own draft before adoption.

These are the votes 4, 6, 9 A and 9 B that were taken out of Amendment 12. The three votes below do not depend on each other or on Amendment 12. "Built" means that code exists; your yes accepts the text, not the code.

| Vote | Recommended | The price | If you leave it blank |
| --- | --- | --- | --- |
| **4. Language: find out the script.** You correct a note's language to Chinese. Shall the program then find out whether its characters are simplified, traditional or shared by both? | Yes. A short word such as "部署" is then found in the note, unless the note is clearly traditional. Not built | If the text cannot be read for a moment, the correction is refused and nothing changes. You send the same request again. New code | "部署" is not found in such a note, and the answer says "not evaluated". You have to know that you must correct to "simplified Chinese" instead |
| **9 A. Changes: say how far they came.** The key store or the second machine does not answer. What are you told about a change? | How far it came, as far as that is certain. Then you send the same request again; it is not carried out twice. Built in part, with open faults | Sometimes you are told only "not available", because no more is certain. A block on a text can already hold while the request still counts as pending. New code | The text leaves open what you are told. By its wording a passing refusal could even be kept as the final answer |
| **6 with 9 B. Restore: evidence decides, an outage waits.** A restore finds a change that was left open, or cannot read an entry for a moment. What happens? | The safety copy that is made first decides nothing. Checked evidence settles an open change; without it you decide. If the key store does not answer, the restore waits. Being built; two tests fail on purpose | The wait has no promised end. The memory can stay closed, and the wait counts toward the four-hour target after the loss of a protected site. The safety copy can take ten minutes longer. An area without evidence stays closed until you decide or evidence is found. New code | A restore can close an area, or call a text lost, only because the key store was away. And two rules contradict each other on whether the safety copy may carry out an old open change |

**The third vote is two old votes in one.** Votes 6 and 9 B travel together here. Together they let verified evidence settle an entry through replay and keep a manifest listing from closing an area by itself. Leaving both blank leaves the safety-start conflict and the present outage and closure rules in force. Taking either alone needs text that settles both rules.

**Words used.** The "key store" holds the keys to the sealed texts. The "second machine" holds a copy of the memory and, as a separate service, a copy of the log. The "log" lists removals, corrections and restrictions; a restore reads it. The "manifest" is the list of contents of an archive.

You need no more than this to vote. The choices with their alternatives follow.

# The choices in detail

A "release fence" checks that nothing affected is still being sent. A "reissue" does an old open request anew. "U4" is a ratified test of the restore. "Core question 1" is a question of the core's draft 6, which is before you now.

### 4. A note corrected to Chinese

**Today.** A note saved before its language was known has the script "unknown". It keeps that if you correct its language to Chinese and its characters are the shared kind: "部署" is not found, and the answer says "not evaluated". If the key store is away at that moment, this can happen to any Chinese note. Nothing repairs it by itself.

**1. Find out the script when you correct (recommended).** "部署" is found, as in other notes in shared or simplified characters. Clearly traditional notes still need three characters. A recorded simplified or traditional script stays; so does any script if the text is lost. **The price:** If a temporary read fault stops the script check before a new correction is logged, that attempt changes nothing. Retry with the same request ID after repair. A successful correction updates the search rules for that span. A scope closed to ordinary changes still refuses the correction.

**2. As now.** You have to know that you must correct to `zh-Hans` instead.

It works for notes and messages, not for additions to a note.

### 9 A. The key store or the second machine does not answer: a change

**Today.** While the key store is out of reach, reading is refused. The text does not say what you are told about a half-done change.

| The key store fails | The answer, and what you do |
| --- | --- |
| when the initial log step is blocked | "Not available." If we can prove the request never entered the log and had no effect, retry the same request after repair. If we cannot yet tell, the reply says unavailable without saying what happened. |
| after that, before the log holds the decision | "Pending", the number of the request, and the result if it is certain and you may know it. No confirmation. Send the same request again; it is not carried out twice |
| when only the stored answer to a decided change cannot be opened | You may be told the known outcome if you are allowed to know it. The details are unavailable. Retry the same request. |
| when a deletion is in force and out of every answer, and only the receipt cannot be written | Its number and state, and that the receipt is missing |
| when only the release fence is unfinished | If that lasts too long: that the deadline was missed. A decision in the log does not confirm a deletion, correction or redaction while its release fence is unfinished. Retry the same request. Any restriction already in force stays. |

If the data copy blocks the next step, the reply says so. Only a logged request still waiting for its decision is marked pending. After required data durability is known, a healthy log can finish the decision. If the log is blocked at that step, the reply names the log failure. Confirmation still needs the required copies and a clear release fence.

**1. Say how far it came (recommended).** You know whether to repeat a request. **The price:** New code. A restriction can already apply while a request is pending or its receipt is unavailable. A retry uses the same request and does not reset a missed fence deadline. If core question 1 takes effect, a saved replacement may still be waiting to open.

**2. As now.** The text leaves open what you are told.

### 6. The safety copy before a restore

**Today.** Before `upms restore` replaces your present memory by an older archive, if that memory is stopped, it starts it for a short time to write a safety archive of it. The log can hold an open change: asked for, but without a recorded result when the service ended. A normal start carries it out if still allowed, or voids it. The short start does the same, but a ratified test (U4) expects that it decides nothing. Both cannot hold.

**1. The short start decides nothing (recommended).** The safety copy preserves the old request without settling it. The restore can use a decision in its chosen log or a recorded outcome allowed for that replay. An outcome present only in the safety copy need not settle a restore from an older archive. Without usable evidence the affected area can stay closed. Later recovered evidence or your resolution can clear that hold. Other restrictions still apply. **The price:** that possible hold, new code and the wait below. If you abandon the restore before replacement, the next admitted ordinary start follows the current start rules. An earlier restore’s unresolved entries stay protected.

**2. The short start decides.** The start may carry out or void an old request before replacing the memory. Replay follows a recorded result that it is allowed to use. Other unresolved work can still need your decision. This option needs its own U4 text. Less code.

**The wait.** The default log-prefix wait can add ten minutes to the rest of the archive and restore work. If an operation in the prefix is deliberately left undecided, the otherwise successful archive waits to expiry and lists it as undecided. The wait counts against any restore time target.

### 9 B. The key store does not answer: a restore

**Today.** A restore may treat an entry that it cannot read just now as if it could never be read: the area is closed, or a text is called lost.

**1. The restore waits (recommended).** It stops at that step, says so, and goes on there later. The outage alone closes no area and calls no text lost. A truly lost text is still reported.

**2. As now.** No such wait, with the risks named below.

**The price and the way out.** There is no promised end to the pause. Service can stay closed indefinitely, and the whole wait counts toward the four-hour target after loss of a replica-protected site. Repair the dependency and retry, or abandon this restore and start a new authorized attempt that meets the same proof, deletion and admission rules. Continuing under the old wording can fail or open with containment or a premature report of loss. A pause may be recorded as a diagnostic. If your area also awaits review after an unproven restore, you can use authorized direct entry once the unresolved entries are cleared. Your agents need a fresh grant after the review.

The pause applies to blocked replay and to a blocked reissue step. In a reissue, an old request already set aside stays set aside if the replacement cannot be used. A replacement with a recorded outcome keeps that outcome. Unrelated lawful service can continue during reissue. Earlier restrictions and ordinary log ordering still apply.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence. Nothing here is needed for a vote. The old text is that of D4 0.85, evidence 1.89 and Amendments 1 to 10; no file is edited.

**Three kinds of change.**
- **"Old" and "New":** the old text stands exactly once in the named file.
- **"Whole":** one clear new text for a whole stretch. New words stand in ⟦n·…⟧; the marks and numbers are not part of the text. "Taken out at" gives what stood at each place before (⏎ is a new line). Everything outside the marks is unchanged.
- **«4: …», «9 A: …», «6 with 9 B: …»:** the words inside stand only if that vote is taken. The marks are not part of the text.

**‡ marks words of mine for which Codex gave none.** Such joining words inside Codex's text are listed under Limits.

| File | SHA-256 | Where, and for which vote |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§5.2, 6.2 (any vote); §12.3 (4); §§14.2, 14.3, 15 (9 A); §§14.2 (d), 14.4, 14.5, R-20 (6 with 9 B) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | C-6.2-1, -6, -8, V-20 (any vote); KMS-1, RL-1, C-14.2-12, C-14.3-9, C-15-10 (9 A); BK-10, V-61, C-14.2-16, C-14.4-7, -11, -13, -14, -26, -34, C-14.5-6, -20 (6 with 9 B); new rows W-58 (4), W-66, W-67 (9 A), W-61, W-68 (6 with 9 B) in §4.10 |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` | its §14.2 (6 with 9 B) |
| `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` | its row `payload_unavailable` (any vote); `replica_unavailable` (9 A); its §14.6 (6 with 9 B) |

D4 and evidence are in force by D-209 with Amendments 1 to 10.

**Scientific record: none material,** because these are rules for recovery and access; no meaning of D1 or method of D2 changes. Each block says what is kept and shown, for whom, and whether the owner ordered it. "Goes with the vote" means: it binds only with a yes; a review cannot accept it.

## Text S, with any of the three votes: the first result

It settles D4 §6.2, which stores the first result of a change, an error too, against "send the same request again". Amendment 4's addition at the end of "Result records" stays there; the new paragraphs follow it.

Whole (D4 §6.2, from "Every mutating call carries `request_id` (client" to "(core §12.4: what outlives deletion carries no payload)."):
> Every mutating call carries `request_id` (client-chosen, unique per principal) and, where it changes an existing record, `expected_revision`. ⟦1·A same-ID, same-argument retry follows the existing binding and returns the first recorded result when established and authorized, under the current delivery bounds and release checks. Where an applicable rule makes an earlier reply provisional or attempt-only, that reply does not become the first result. The same⟧ `request_id` with a different digest returns `idempotency_conflict` (core §4.3). A stale `expected_revision` returns `revision_conflict` with the current revision, if the caller may read it.
>
> **Logical arguments and delivery context.** The argument digest covers only a call's **logical arguments**: the fields that define the operation, its targets and its preconditions (for `delete_confirm`, the confirmation token; for `record_coordination`, kind, key choice, value, due date, supersession, decision fields and declarations; and so on for each operation), in a canonical serialization. It never covers **delivery context**: `detail`, `max_content`, `task_ref` for budgeting, the page or continuation token of a result, and the transport. A retry with the same `request_id` and logical arguments but a different delivery context ⟦2·is the same request under the rule above; its result is delivered under⟧ the current bounds of §10.10 (its content charged again to the current task allowance, its envelope always sent), with current eligibility checked at release (§13.1), paginated if the content bound does not hold it. A delivery that releases no content (`budget_limited`, `release_unavailable`) is returned without changing the operation's recorded outcome or result record, and a later retry can still receive that result.
>
> **Result records.** ⟦3·The first result of every mutating call, success or error, except for the provisional and attempt-only replies expressly named in this section or §18, is stored⟧ as a **result record**: a protected record (its own deletion unit, encrypted like any payload) holding the complete structured result, including content-bearing fields such as a fresh preview or a key offer. ⟦4·A retry follows the same binding and delivers the recorded result if available and authorized, subject to current release rules. If only the restore receipt survives, apply §14.4. Apply the dependency and fence rules in force when the result cannot be delivered.⟧ Deleting content a result record shows deletes it from the record too, under the ordinary lifecycle; the record's identity, outcome and error code survive (core §12.4: what outlives deletion carries no payload).⟦5·
>
> A retryable refusal expressly exempted below is a reply for this attempt. It does not become the request’s first result. «4: It applies to a new bare-zh correction refused before logging because a retryable read blocked classification under §12.3.» «9 A: It applies to a key-store or data-replica refusal under §14.2 or §14.3 before any authenticated operation entry exists in either enabled log copy and before any canonical outcome or effect for that request.» «6 with 9 B: It applies to a `--reissue` that a key-store outage blocks, by its two phases in §14.4. A `--reissue` refused before disposition because its replacement is lost stores nothing either.»
>
> Before offering a fresh attempt, establish those conditions under normal admission serialization. Honor any existing request binding, including in-flight work. If absence or rollback is uncertain, reconcile first. Until then, use the applicable dependency refusal, without claiming that the request had no effect or acknowledging success. A retry uses the same tenant, authorized principal, request ID and logical arguments. A bound ID with different arguments conflicts. An existing entry or canonical outcome follows the existing-request path without another effect. Recheck authority before any new effect or disclosure. Staging and content-free attempt accounting may remain under their own rules.⟧

Taken out at:
- 1: "Same `request_id` and same argument digest returns the first result; same"
- ‡ 2: "is the same request: it returns the first result, delivered under"
- 3: "The first result of every mutating call, success or error, is stored"
- 4: "A retry returns that record."
- 5: nothing

‡ Old (D4 §5.2, `idempotency`):
> Same identity and digest returns the stored result; a different digest

New:
> Same identity and digest follows §6.2; a different digest

Old (Amendment 9, A2, §18):
> so the same request may be sent again |

New:
> so the same request may be sent again. «4: For a bare-zh correction, the retryable classification refusals and their reasons are in §12.3.» «9 A: Also a change during a key-store outage, by the cases of §14.2; for its retry, §6.2.» «6 with 9 B: A reissue blocked by the key store returns `payload_unavailable{reason:kms}` and reports the two authorized phases separately under §14.4.» |

Old (Evidence, C-6.2-8):
> First result (success or error) of every mutating call stored as a result record

New:
> Store the first terminal success or error, subject to the explicit exceptions in §6.2 and §18. Check original identity and no repeated effect on retries. Use RETRY-1(c) for the missing-since-restore receipt

Old (Evidence, C-6.2-8, note):
> V-20 (1.3) exercises: Error results of non-logged mutating calls are never retried;

New:
> V-20 exercises the stored quota refusal. W-37 exercises the unstored capture identifier refusals. «4: W-58 checks its classification refusal.» «9 A: W-66 and W-67 check their dependency refusals and provisional phases.» «6 with 9 B: W-68 checks the blocked reissue.»;

Old (Evidence, V-20):
> | Error results of non-logged mutating calls are never retried |

New:
> | Store the first terminal success or error, subject to the explicit exceptions in §6.2 and §18. Check original identity and no repeated effect on retries. Use RETRY-1(c) for the missing-since-restore receipt. |

‡ Old (Evidence, C-6.2-1):
> Same `request_id` and digest returns the first result |

New:
> Same `request_id` and digest returns the first recorded result, by the rule of §6.2 |

‡ Old (Evidence, C-6.2-6):
> Retry returns first result under the current bounds

New:
> Retry returns the first recorded result, by the rule of §6.2, under the current bounds

## Text 4

Old (D4 §12.3):
> in place of a detection confidence, and history shows both.

New:
> in place of a detection confidence, and history shows both. On correction to bare `zh`, retain a recorded `Hans` or `Hant`. Otherwise, for available text with Han, use `Hans` or `Hant` when the versioned classifier distinguishes the form, and `Hani` when it does not. For text with no Han, or a payload established to be unavailable, retain the recorded script and report any applicable coverage limit. If a retryable read failure prevents classification of an admitted new correction, return `payload_unavailable{reason:kms}` for a key-store outage or `payload_unavailable{reason:payload_io}` for other retryable payload I/O. Refuse before logging and allow the same request to be retried under §6.2. A later successful retry starts one generation. The classifier uses fixed character tables. It is not a processor. It may run for an otherwise admitted owner correction in §14.6 containment. An ordinary correction to a scope closed as `restore_unresolved` is refused under §14.4 and Amendment 9 A8.

Evidence §4.10 adds:

> | W-58 | §§9.1, 12.3 | A correction to `zh` | Spans stored as `und`/`Zyyy`: "部署", "网络部署", "後續部署", "2026"; and "部署" stored with script `Hant`; the last three each in a scope of its own. Correct each to `zh` → `Hani`, `Hans`, `Hant`, `Zyyy`, `Hant`. After the rebuild "部署" finds the first two, and coverage names, scope by scope, the third and the fifth as not evaluated. A repeated request and a late result of the earlier generation (Q4-5) leave the corrected script. In addition to the stated copies, keep a recorded `Hant` when the available bytes would otherwise classify as `Hans`. On another copy fail only the key-store read of a `Zyyy` Han span. Assert unchanged tag, generation and log. Restore access and retry the same request. Assert `Hani`, one new generation, and the exact hit after rebuild. A permanent missing-payload control keeps its recorded script and its unavailable coverage. Run the outage and same-ID retry with 9 A declined. Take a scope in §14.6 containment and one closed as `restore_unresolved`. Exercise those two scopes separately. In the former require the same tags and no identifier run. In the latter require `restore_unresolved` and no read for classification, tag change, generation or log entry for the request. Also block classification with retryable non-key-store I/O and require the same unchanged state and one generation on same-ID retry. Require exactly `payload_unavailable{reason:kms}` in the key-store case and `payload_unavailable{reason:payload_io}` in the other, an unstored refusal and one generation after repair, with 9 A declined. Mutants: `Zyyy` kept for the first; `Hant` replaced by `Hani`; the outage stored as a final `Zyyy`; any other code for either fault |

*Kept and shown:* the script, old and new. *For* the owner: "Did my correction take effect?" *Ordered:* yes (core §17.2).

## Text 9 A

i. The key store.

Whole (D4 §14.2 step 4, from "4. **Decide.** Append a `commit` decision entry" to "and the caller gets that result."):
> 4. **Decide.** Append a `commit` decision entry naming the operation entry, the canonical commit position and the result record's identity, through step 2's local-then-off-site ⟦1·append. Deliver the result under §§6.2 and 13.2 and this section’s outage rules.⟧ If step 3 fails any precondition or other terminal validation (a changed revision, changed authorization, an absent target, a changed preview, an unsupported schema), the operation's canonical transaction does not commit; a separate canonical transaction writes the idempotency row with outcome `void` and the result record holding the matching error (`revision_conflict`, `forbidden`, `not_found_or_unauthorized`, `preview_changed`, `schema_unsupported`) with its fresh state or preview; a `void` decision entry with the reason class and the terminal receipt ⟦2·is appended through step 2. Deliver the result under §§6.2 and 13.2 and this section’s outage rules.⟧

Taken out at:
- 1: "append; **then** acknowledge the caller."
- 2: "is appended through step 2; and the caller gets that result."

Whole (D4 §14.2, the outages, from "**Outage of the log copy** (while the online" to "until the operation is resolved, and the stored result after."):
> **Outage of the log copy** (while the online replica is enabled). The owner may disable the replica, which completes pending entries with local durability (§14.5). If the off-site copy does not acknowledge within 5 s at step 2 or step 4, the caller gets `recovery_log_unavailable{pending, request_id}`, which is not an acknowledgement. Positions are monotone and the off-site copy accepts `p + 1` only after `p`, so later log-writing operations queue behind it; operations that write no log entry commit and serve as usual, subject to the data replica (§14.3). A resolver retries until the copy is reachable, then completes the pending step. A retry with the same `request_id` returns `pending` ⟦1·until the operation is resolved, and the stored result after, under the rules that follow.
>
> **Outage of the key store.** With a blocked initial step use the §6.2 admission and absence checks. If those show no entry and no effect, return `payload_unavailable{reason:kms}` as an attempt-only refusal. While they are inconclusive, return that code without claiming absence or disclosing an unestablished phase. An authenticated entry in either enabled copy follows the logged path. For an authenticated logged request whose durable decision the outage prevents, add `pending:true` and `request_id`. Include the canonical `outcome` only when independently established and authorized for this caller. As with an undecided request during a log-copy outage, this reply is not an acknowledgement. Retry with the same ID and logical arguments under §6.2.
>
> A log decision alone cannot acknowledge a barrier. Apply §13.2 before acknowledging or returning a completion receipt. If the fence missed its deadline, report `barrier_deadline_failed` under that section with its original deadline and restrictions. Where only a decided result is inaccessible during an outage, use `payload_unavailable{reason:kms}` with the authorized recorded outcome when independently established. Preserve the receipt identity and apply the ordinary release checks. For a deletion with a durable decision and clear fence, give its authorized ID and status if only receipt sealing fails. An absence of a logged entry may be asserted only after the §6.2 pre-entry checks.⟧

Taken out at:
- 1: "until the operation is resolved, and the stored result after."

‡ Old (D4 §15):
> barriers still apply;

New:
> barriers still apply, and a change is answered by §14.2;

Old (Evidence, KMS-1):
> | Stop the KMS; read payloads; commit a deletion barrier; restart the KMS | New reads of affected payloads return `payload_unavailable{kms}`; the barrier still commits and is enforced; purge reports incomplete work; after restart reads resume |

New:
> | Stop new payload and receipt access while keeping the log path and required durability usable. Read payloads; commit a deletion barrier; restart the KMS. Require the deletion barrier and purge accounting to stand. On separate copies, block the initial log step and hold a release fence past its deadline after a durable decision. Require no acknowledgement at either cut, no added effect where admission is proved absent, and an unchanged restriction and deadline where the barrier committed. Retry the same binding after repair and check one effect. Test an unknown append and the authenticated one-copy control separately. | When only payload and receipt access is blocked, new affected reads return `payload_unavailable{reason:kms}`. The deletion commits with a usable log and required data copies, its clear fence is proved, and incomplete purge is reported. An initial append blocked with absence proved adds no effect. An uncertain append discloses no phase until established. A durable decision with an expired fence gives `barrier_deadline_failed` and keeps the original restriction and deadline. After repair a same-ID retry adds at most one effect. Eligible reads resume under current restrictions. |

‡ Old (Evidence, C-15-10):
> KMS down: `payload_unavailable{kms}`; barriers apply;

New:
> KMS down: `payload_unavailable{kms}`; barriers apply; a change is answered by §14.2;

‡ Old (Evidence, C-14.2-12):
> retry then returns stored result

New:
> retry then delivers the stored result under §6.2

ii. The second machine.

Old (D4 §14.3):
> | Data replica only | Wait or fail: their canonical commit needs the replica | Not acknowledged: `replica_unavailable` (core §13, "Capture or payload cannot commit") | Not released: `release_unavailable` (core §13, "Release record cannot commit") |
> | Both (for example a shared transport) | As above | As above | As above |
>
> The profile binds the two services to separate endpoints

New:
> | Data replica only | If required data durability is unconfirmed, use the cases below. After durability is established, a healthy log can finish the decision even while the data replica is down. | Not acknowledged: `replica_unavailable` (core §13, "Capture or payload cannot commit") | Not released: `release_unavailable` (core §13, "Release record cannot commit") |
> | Both (for example a shared transport) | Keep the capture and release restrictions of the data-replica-only row. For a change, report the dependency that blocks its next required phase. At a required log step blocked by the log copy, use §14.2. At a canonical step blocked by the data replica, or while that replica prevents confirmation of required durability before the decision, use the data-replica rule. A change cannot be acknowledged without every required copy and a clear release fence. | As above | As above |
>
> If the data replica blocks a change, return `replica_unavailable`. Add `pending:true` and the request ID only for an authenticated operation entry still awaiting a durable decision because of this fault. Add the authorized canonical outcome only if established. Apply the existing capture, release, log-copy and post-restore admission rules to their own cases.
>
> The profile binds the two services to separate endpoints

Old (Amendment 9, A9, §18):
> (§8.2, §14.3). Also, after a restore

New:
> (§8.2, §14.3). Also a change that the data replica blocks, by the cases of §14.3; for its retry, §6.2. Also, after a restore

Old (Evidence, C-14.3-9):
> Both unreachable: as replica-only

New:
> Keep the capture and release restrictions of the data-replica-only row. For a change, report the dependency that blocks its next required phase. At a required log step blocked by the log copy, use §14.2. At a canonical step blocked by the data replica, or while that replica prevents confirmation of required durability before the decision, use the data-replica rule. A change cannot be acknowledged without every required copy and a clear release fence.

Old (Evidence, RL-1):
> (b) and (c) captures `replica_unavailable` and recall `release_unavailable`, nothing acknowledged or released without its copies;

New:
> (b) and (c) captures `replica_unavailable` and recall `release_unavailable`, nothing acknowledged or released without its copies. Split the post-commit cases. In one, confirm replica durability before taking replica service away and finish the decision on the healthy log. Then fault the log separately at that cut and require the logged refusal. In the other, withhold required replica confirmation and require the replica refusal. Inspect independently recorded durability, decision and wire fields. Preserve the capture, recall and W-39 controls;

Evidence §4.10 adds (W-66 for i, W-67 for ii):

> | W-66 | §§6.2, 13.2, 14.2, 15, 18; KMS-1 | A change while the key store is out | `correct`, `redact`, `set_session_grant` and `delete_confirm`, with the outage at the initial log step, between entry and commit, between commit and decision, and after the decision. Cross the cuts on fresh copies with independently checked log copies, canonical rows and fence state. Include uncommitted, committed and void outcomes, a committed deletion with its fence held, and a clear fence with only receipt sealing failed. Retry under the same authorized binding, with wrong arguments and a caller no longer authorized as controls. Check one operation and one effect where committed and no effect for void. Attempt a new release after the restrictive commit and require refusal of the affected text. For deletion and separately for correction or redaction, put a prior right in `sending` or `uncertain`. Require no acknowledgement or completion receipt while it blocks. Cross the deadline on a separate copy and recheck after restart. When the fence clears, retry the same binding and require one total effect. Keep the independent worker-fence control from Amendment 4. Stop new payload and receipt access while keeping the log path and required durability usable. Require the deletion barrier and purge accounting to stand. On separate copies, block the initial log step and hold a release fence past its deadline after a durable decision. Require no acknowledgement at either cut, no added effect where admission is proved absent, and an unchanged restriction and deadline where the barrier committed. Retry the same binding after repair and check one effect. Test an unknown append and the authenticated one-copy control separately. For W-66 and W-67: Retry the pre-entry refusal with the same ID after repair and assert one entry and one effect. Also overlap a same-ID retry with a delayed append. Require one entry and at most one effect, conflict for changed arguments of a bound request, and refusal without phase disclosure to a caller no longer authorized. An unconfirmed append with an authenticated entry in one copy follows the logged path. Mutants: `pending` left out; `pending` before the entry; an outcome before independent evidence of that outcome, including a valid void with no applied change; the refusal before the entry stored as the result |
> | W-67 | §§14.2, 14.3, 18; W-39 | A change while the data replica is out | With the log copy and key store healthy, take the data replica down before append and after append but before confirmed canonical durability. Derive the phase from authenticated entry, canonical outcome and durable decision separately. Split the post-commit cases. In one, confirm replica durability before taking replica service away and finish the decision on the healthy log. Then fault the log separately at that cut and require the logged refusal. In the other, withhold required replica confirmation and require the replica refusal. Inspect independently recorded durability, decision and wire fields. Preserve the capture, recall and W-39 controls. Keep capture and W-39 without pending and exercise the log-copy-only control with recall still served. Retry to one effect. The retry checks of W-66 apply. Mutants that always emit pending, omit the request ID, or wait for the data replica when only the independent log decision remains must fail. |

"The request stays pending" in §§12.3 and 13.2, T02 and Amendment 4 means not confirmed; the log's `pending` is another thing. *Kept and shown:* how far a change came. *For* the owner or an agent: "Did it take effect? Send again?" *Ordered:* for corrections and deletions yes (core §17.2); else goes with the vote.

## Text 6 with 9 B

SERIOUS CHALLENGE SC-P36R-01, open until the owner decides: D4 §14.2 as Amendment 8 words it, against its test U4; §14.5 and R-20 against §14.4. SERIOUS CHALLENGE F-B29-01, open until the owner decides: D4 §14.4 step 3 treats an outage that passes like a row that can never be read. F-B11-05 stays open: the parked Amendment 11 and core question 2.

i. The start that only archives, and the archive.

Old (Amendment 8, its new text of D4 §14.2):
> and the rules above, against the state at that start.

New:
> and the rules above, against the state at that start. A start solely to take the required pre-restore safety archive is non-serving. It may verify and copy existing log evidence and record the archive under §§14.1–14.5. It does not execute, void, disposition or newly decide any pre-existing operation that lacks a decision, directly, in the background or while configuring or recording the archive. Preserve any recorded outcome and decision. The manifest records which decisions the copied prefix lacks. Resolve each entry by §14.4 step 3 from usable outcome and decision evidence allowed for the selected replay. A manifest entry alone does not establish containment. Preserve conflict and unreadability handling. Absent conflict or unreadability, leave the entry unresolved only when the selected replay lacks both usable outcome and decision evidence. If restore is abandoned before cutover, the next ordinary admitted start follows §14.2.

Old (D4 §14.5 step 4):
> It copies a **decision-closed prefix**: a log position `P` such that every operation entry at or before `P` has its decision at or before `P` (SC-D443-01).

New:
> The writer seeks a decision-closed prefix. At expiry it copies the frozen prefix and lists every operation position for which that prefix contains no decision. A prefix is decision-closed at a log position `P` when every operation entry at or before `P` has its decision at or before `P` (SC-D443-01).

‡ Old (D4 §14.5 step 4):
> Restore contains those entries' scopes (§14.4 step 3), and

New:
> Restore decides those entries under §14.4 step 3 from the evidence allowed for the selected replay, and

Old (D4 §24, R-20):
> The log is copied through a decision-closed prefix, so entries after the cut are applied or skipped by their own decisions. An archive whose prefix did not close within the bound lists its undecided entries, and restore contains their scopes (§14.4 step 3)

New:
> The writer seeks a decision-closed prefix. At expiry it copies the frozen prefix and lists every operation position for which that prefix contains no decision. The copied prefix can include operations absent from the snapshot. Apply or skip them under §14.4 step 3, using the selected replay’s evidence. Listing an operation does not supply its decision. The manifest records which decisions the copied prefix lacks. Resolve each entry by §14.4 step 3 from usable outcome and decision evidence allowed for the selected replay. A manifest entry alone does not establish containment. Preserve conflict and unreadability handling. Absent conflict or unreadability, leave the entry unresolved only when the selected replay lacks both usable outcome and decision evidence.

Old (Evidence, C-14.5-6):
> Log copied to a head read after the dump; entries after the cut carry their decisions

New:
> Copy the prefix fixed under §14.5 step 4. It carries the decisions within that prefix and lists the operations it leaves undecided

Old (Evidence, C-14.5-20):
> restore contains their scopes

New:
> The manifest records which decisions the copied prefix lacks. Resolve each entry by §14.4 step 3 from usable outcome and decision evidence allowed for the selected replay. A manifest entry alone does not establish containment. Preserve conflict and unreadability handling. Absent conflict or unreadability, leave the entry unresolved only when the selected replay lacks both usable outcome and decision evidence

Old (Evidence, BK-10 (b)):
> restoring it contains those entries' scopes.

New:
> for restoring it: The manifest records which decisions the copied prefix lacks. Resolve each entry by §14.4 step 3 from usable outcome and decision evidence allowed for the selected replay. A manifest entry alone does not establish containment. Preserve conflict and unreadability handling. Absent conflict or unreadability, leave the entry unresolved only when the selected replay lacks both usable outcome and decision evidence.

ii. Replay, outage and release.

Whole (D4 §14.4 step 3, from "3. **Decide in order over a replay state, then apply**" to "not by comparing canonical and log positions, which count different things."):
> 3. **Decide in order over a replay state, then apply** (core §12.4: apply the log before serving). A **replay state** is a non-serving copy of the restored canonical state. The log is processed once, in position order, against it:
>    - an operation entry with a `commit` decision has its effect applied to the replay state from its replayable state and allocated identities, unless the replay state already contains it (its idempotency row is present at the cut), in which case its restrictions are re-asserted idempotently;
>    - an operation entry with a `void` decision is not applied;
>    - an operation entry with a `disposition` decision is not applied, and its idempotency row is recreated with outcome `dispositioned` and the disposition receipt, so a retry of the old request returns that receipt. The `restore_resolution` entry R that caused it is replayed like any committed operation: its own idempotency row and result record are recreated from its request binding and decision, or, if the result record is missing since restore, from its receipt (SC-D445-01);
>    - every entry this step leaves unresolved is listed in the restore record's `unresolved_entries` and in its `restore` log entry (step 4), so the classification survives process restarts and later restores, and start-up never decides it (§14.2 (d));
>    - an operation entry with no decision is decided against the replay state **as it stands at that position**, so every earlier committed effect is already in it. If its idempotency row is present, its **recorded outcome** decides it: `committed` gives `commit`; `void` gives `void`, with no effect applied, and a `void` decision with the terminal receipt is appended; `dispositioned` gives `disposition`, with no effect applied, and a `disposition` decision with the receipt is appended; a row whose outcome conflicts with a decision entry ⟦1·or cannot be read for another cause than a key-store outage contains the scope (pause rule below).⟧ If no row is present, its outcome cannot be established from an earlier state, whether or not its preconditions hold there: its **scope is contained** (closed, `restore_unresolved`, listed for the operator), and the entry is never decided `commit` or `void` against an earlier state (SC-D442-01). The owner may disposition it with `upms restore resolve ⟨position⟩ --set-aside | --reissue`, by re-authenticated direct entry, after being shown the entry's kind and targets (F-D443-02):
>    - **Both choices** are an ordinary logged request R of kind `restore_resolution` (§14.1), with its own request identity, binding and allocated identities (SC-D445-01):
>      - R's canonical transaction writes R's idempotency row and result record, and the old request's idempotency row with outcome `dispositioned` and the receipt `unresolved_historical, dispositioned by ⟨R⟩`.
>      - The log then receives `commit(R)` and the old entry's `disposition` decision, which names R.
>      - R is acknowledged only once both are durable.
>      - Neither choice records a historical `commit` or `void` for the old entry. A retry of the old request returns its receipt, never success. A retry of R with the same arguments returns R's result; with other arguments, it is `idempotency_conflict` (§6.2).
>    - **`--reissue`** then constructs a **new request** of the same kind over the same targets through the ordinary path: a new request identity and allocated identities, the operation's full validation, a fresh preview and confirmation where the operation needs them (§12.6), and a new `execute_at` for a bulk deletion. ⟦2·If key-store unavailability blocks `--reissue` before disposition, leave the original entry unresolved and its scope contained. After a durable disposition, keep it and resume the new request with its preallocated identity and ordinary validations and fences. Report both phases. Refuse with `payload_unavailable{reason:reissue_replacement_lost}` only when no usable replacement survives under the applicable copy and proof rules. Before disposition, refusal leaves the original entry unresolved and its scope contained until a permitted outcome or disposition is recorded. After disposition, keep the recorded disposition and report it separately from refusal of the new request. If the new request already has a recorded outcome, use its existing-request path and report result availability separately. Neither refusal applies the replacement or reverses any restriction or purge already in force. Before confirming set-aside, tell the owner that it applies neither the correction nor the redaction. If the original is otherwise eligible, say it stays in force and may be served when its payload is available. Existing restrictions and purges still govern. State the lawful next actions. State the authorized effect on the original and the available next actions.⟧ The new request is linked to the old entry and commits log-first (§14.2) like any other. A crash before or after it leaves the disposition in force, and the new request is retried by its own identity.
>    - **Containment.** A repeated resolution of the same entry returns the first disposition. ⟦3·Keep `restore_unresolved` until every unresolved entry has a durable disposition or is resolved through authorized, verified outcome evidence under §14.4 step 3, with its required effects and fences established. A recovered copy alone does not open the scope. If §14.6 also applies, once `restore_unresolved` clears the owner’s authorized direct entry may serve under §14.6. The scope’s separate containment clears at its review. An agent still needs a grant issued after that review. The `restore_unresolved` containment is restore's rule only:⟧ ordinary start-up resolution (§14.2 (d)) runs against the latest committed state and decides such an entry `void` (D-150).
>    - Permission, configuration and grant state is applied only when its revision number is newer than the replay state's.
>
>    For every decided entry the replay state's idempotency rows are recreated from the request binding and the decision's terminal receipt, so a retry after restore returns the original result record when it survives; when it is missing since restore, the retry returns the receipt (outcome, error code, the identities it names) with the result record listed as missing since restore ⟨id⟩, never a recomputed result. Only after the whole log has been processed is the replay state made the serving state: tombstones then purge restored payloads and block their units, and barriers are established. An entry whose needed record is in neither the restored state nor the log is applied all the same, and the record is listed in the restore record's `missing_references`; every projection that would render it says "⟨kind⟩ missing since restore ⟨id⟩" (core §12.4, restore closure). A redaction whose replacement is in neither still applies: the original's barrier is established and its payload purged before serving, and the replacement is listed as missing, so removed text never returns and the retained text is stated as lost (D-205 A3). ⟦4·An entry that authenticates but cannot be applied for another cause than a key-store outage keeps its scope closed.⟧ An entry that does not authenticate cannot name its scope reliably, so unless it is a torn tail that §14.2 discards or replaces, the restore is refused and nothing is served from it (D-205 B29). The cut is bound to log decisions by the idempotency rows it contains, not by comparing canonical and log positions, which count different things.⟦5·
>
>    **Missing, or only out of reach.** In the replay, for a missing result, a missing reference and a lost replacement: Use the missing case only after the applicable evidence shows absence. If a typed outage blocks a required check and no other eligible evidence settles it, use the pause rule. A retry on a serving instance follows §6.2.
>
>    **Pause rule.** At any replay step blocked by a typed key-store outage, keep the instance closed to serving and report the paused step and cause. Retry the same logical step after repair, preserving any durable effects and positions. The outage alone establishes neither containment nor missing or lost content. Preserve the existing containment, refusal and proved-loss rules for conflicting, damaged, unauthentic or genuinely missing evidence. Before serving, enforce the applied log’s barriers and complete the pre-serving purge required by §14.4 step 3 for tombstoned units, including originals of redactions that require purge. Preserve the ordinary history and eligibility rules for corrections.⟧

Taken out at:
- 1: "or cannot be read contains the scope."
- 2: "If the replacement text of a correction or redaction can no longer be recovered, `--reissue` is refused with `payload_unavailable{reason: reissue_replacement_lost}` and changes nothing: the entry stays unresolved and its scope contained until the owner sets it aside. Setting it aside applies neither the correction nor the redaction. The owner is told that the original stays in force, and that its text can be served again once its payload is available, and corrects, redacts or deletes it by a new request."
- ‡ 3: "A scope stays contained until every unresolved entry in it is dispositioned. This containment is restore's rule only:"
- 4: "An entry that authenticates but cannot be applied keeps its scope closed."
- ‡ 5: nothing

Old (D4 §14.2 (d)):
> until recorded outcome evidence for it is recovered (a decision entry or an outcome row from a copy found later) or the owner dispositions it (§14.4 step 3;

New:
> until released under §14.4 after verified replay (of a decision entry or an outcome row from a copy found later) or durable disposition (§14.4 step 3;

Old (Amendment 9, A8, §14.6):
> From the end of §14.4 step 3 until its last unresolved entry is dispositioned, such a scope is closed to every ordinary read, capture and change, the owner's direct entry included. The commands of the restore, the new request of a `--reissue`, and the barriers, purges and restrictions already committed go on there. After the last disposition, a containment of this section stays until the scope's review.

New:
> From the end of §14.4 step 3 such a scope is closed to every ordinary read, capture and change, the owner's direct entry included. The commands of the restore, the new request of a `--reissue`, and the barriers, purges and restrictions already committed go on there. Keep `restore_unresolved` until every unresolved entry has a durable disposition or is resolved through authorized, verified outcome evidence under §14.4 step 3, with its required effects and fences established. A recovered copy alone does not open the scope. If §14.6 also applies, once `restore_unresolved` clears the owner’s authorized direct entry may serve under §14.6. The scope’s separate containment clears at its review. An agent still needs a grant issued after that review.

Old (Evidence, BK-10 (c)):
> The scope's containment clears only when all its unresolved entries are dispositioned.

New:
> Keep `restore_unresolved` until every unresolved entry has a durable disposition or is resolved through authorized, verified outcome evidence under §14.4 step 3, with its required effects and fences established. A recovered copy alone does not open the scope. If §14.6 also applies, once `restore_unresolved` clears the owner’s authorized direct entry may serve under §14.6. The scope’s separate containment clears at its review. An agent still needs a grant issued after that review.

Old (Evidence, BK-10 (h)):
> and their scopes stay `restore_unresolved` until dispositioned.

New:
> and their scopes stay `restore_unresolved`. Keep `restore_unresolved` until every unresolved entry has a durable disposition or is resolved through authorized, verified outcome evidence under §14.4 step 3, with its required effects and fences established. A recovered copy alone does not open the scope. If §14.6 also applies, once `restore_unresolved` clears the owner’s authorized direct entry may serve under §14.6. The scope’s separate containment clears at its review. An agent still needs a grant issued after that review.

Old (Evidence, C-14.2-16):
> until outcome evidence is recovered or it is dispositioned

New:
> until released under §14.4 after verified replay or durable disposition

Old (Evidence, C-14.4-26):
> containment clears when every unresolved entry is dispositioned

New:
> Keep `restore_unresolved` until every unresolved entry has a durable disposition or is resolved through authorized, verified outcome evidence under §14.4 step 3, with its required effects and fences established. A recovered copy alone does not open the scope. If §14.6 also applies, once `restore_unresolved` clears the owner’s authorized direct entry may serve under §14.6. The scope’s separate containment clears at its review. An agent still needs a grant issued after that review

Old (Evidence, C-14.4-7):
> Idempotency row conflicting with a decision entry or unreadable: scope contained

New:
> Idempotency row conflicting with a decision entry, or unreadable for another cause than a key-store outage: scope contained

Old (Evidence, V-61):
> X17: unreadable idempotency row → scope contained.

New:
> X17: idempotency row unreadable for another cause than a key-store outage → scope contained.

Old (Evidence, C-14.4-11):
> Retry after restore: original result record, or receipt "missing since restore", never recomputed

New:
> Retry after restore: original result record, or receipt "missing since restore", never recomputed. Use the missing case only after the applicable evidence shows absence. If a typed outage blocks a required check and no other eligible evidence settles it, use the pause rule

Old (Evidence, C-14.4-13):
> Missing needed record: entry applied, listed in `missing_references`, rendered "missing since restore"

New:
> Missing needed record: entry applied, listed in `missing_references`, rendered "missing since restore". Use the missing case only after the applicable evidence shows absence. If a typed outage blocks a required check and no other eligible evidence settles it, use the pause rule

‡ Old (Evidence, C-14.4-14):
> An entry that authenticates but cannot be applied keeps its scope closed

New:
> An entry that authenticates but cannot be applied for another cause than a key-store outage keeps its scope closed

Old (Evidence, C-14.4-34):
> A re-issue whose replacement text is lost is refused and changes nothing; setting it aside applies neither the correction nor the redaction, and says so first

New:
> Proved replacement loss before disposition writes nothing. After disposition it leaves the old disposition in force. A recorded replacement outcome is kept. Set-aside gives the prior notice required by §14.4

U4 and W-38 keep their words. Evidence §4.10 adds:

> | W-61 | §§14.2, 14.4, 14.5; U4 | The start that only archives | `upms restore` over a stopped instance with one entry that has no decision. Force the temporary-target and archive-recording paths. Inspect canonical effects and both log and verified manifest by identity before replay. With no outcome or decision, require `undecided` and the exact position, then `restore_unresolved` and refusal in that scope after replay. Recorded-outcome copy: Verify that the safety snapshot holds the outcome and its manifest lists the undecided position. In a separately authorized replay with that archive selected as the source, require the recorded outcome once and no unresolved entry at that position. With an older source selected, put the outcome only in the safety snapshot and withhold the decision from the selected log. Require the older source to remain selected and the entry to stay unresolved unless another outcome source is authorized by the governing restore rules. Keep U4’s independent donor, purge and admission checks. On a fresh copy abandon before cutover and require one ordinary resolution. Use a controlled clock for a frozen-prefix check at expiry: put the operation after the snapshot and assert its exact position, absence of a copied decision and the listed position independently. Mutants: the start decides the entry; a later logged write of that start decides it |
> | W-68 | §14.4; W-38, U4 | A restore while the key store is out | Use a surviving sole replacement and independently gate receipt read, apply, post-commit/pre-advance, and reissue before and after disposition. While the outage persists, no serving from the paused restore, and the failed step adds no containment, lost reference or terminal decision solely for that cause. Resume with the same restore or request identity and compare per-entry results, effective fences and bytes with a healthy control. Keep a genuine loss control with every eligible copy absent, a conflicting row and an unauthentic entry. After a pause, require the applied redaction’s original to remain withheld and purged before serving. On a separate ordinary-correction case require its authorized history to survive. Exercise the reissue outage separately on an admitted serving instance and require unrelated lawful service, including with 9 A declined. Test one of two entries resolved from recovered evidence and the other still unresolved. Keep the scope closed until the latter is resolved too. Repeat with §14.6 also in force. With two entries, verify that each exit counts only after replay or disposition is durable. When both entries are resolved, exercise owner access before review and agent refusal until the post-review grant on the doubly contained copy. Test established loss before and after disposition. On the latter copy require the old disposition to survive and no new replacement effect. After a durable replacement outcome, block its result read. On same-ID retry require the same identity and outcome, no extra effect, and a reply distinguishing the old disposition from the unavailable result. A source that an outage prevents checking does not prove loss. A reissue outage in one scope leaves unrelated lawful service available. |

BK-10 (i) stays, as the control for a loss known before the disposition. *Kept and shown:* the open change, in the archive's list and, if still open, the restore's; the paused step and its cause, perhaps as a diagnostic. *For* the owner: "What must I decide? Why is it still closed?" *Ordered:* the open change yes (D4 §14.4); the pause goes with the vote.

## The read-through

I read §§6.2, 12.3, 14.2 to 14.6 and 18 with Amendments 4, 8 and 9 and searched D4 and evidence for the terms of each rule. Found beyond Codex's list and repaired:

- **§6.2 and the reissue.** A reissue that an outage blocks is a change too. Without an exception its refusal would be stored as the final answer. So "Text S" goes with any of the three votes, not only with 4 or 9 A.
- **Summaries that still said the old rule:** §5.2, C-6.2-1 and -6; C-14.2-12 and C-15-10 (9 A); C-14.4-14 (6 with 9 B).

What still contradicts itself, for each set of votes:

| Votes taken | Left open, all of it in the accepted text |
| --- | --- |
| 4 | SC-P36R-01; F-B29-01; §14.2 step 4 acknowledges right after the decision, though §13.2 also asks for a clear fence |
| 9 A | SC-P36R-01; F-B29-01 |
| 6 with 9 B | §14.2 step 4 against §13.2. What is told about an ordinary change in an outage stays unsaid; for a reissue §14.4 says it |
| 4 and 9 A | As with 9 A |
| 4 and 6 with 9 B | As with 6 with 9 B |
| 9 A and 6 with 9 B | None found. A corrected note can keep the script "unknown": a gap, no contradiction |
| All three | None found |
| Any set | F-B11-05: §14.4 looks for a missing text only in the restored state and the log, U4 also in surviving copies |

## Limits: what is not proved

- I ran no product test and measured nothing. New code is needed for all three votes; no new row was run in this form. F-B29-01 to -06 stay open in the built part.
- **Replaced as a whole:** §6.2 without its heading; §14.2 step 4 and the outage paragraphs; §14.4 step 3. Elsewhere single replacements are shorter.
- **Mine, beside ‡:** the two pages "For you" and these joining words. §6.2: "It applies" for Codex's "With question 4, this applies" and "With question 9 A, it applies", since the marks now name the vote; the sentences for 6 with 9 B there and in the note of C-6.2-8. §14.2: "under the rules that follow"; Codex's new opening of the key-store rule replaces the two sentences that stood there in draft 6. §14.2 (d): "of a decision entry or an outcome row from a copy found later", kept from the old text. §14.4: only in place 5, the heading "Missing, or only out of reach", its opening words, so that one sentence serves three places, and "A retry on a serving instance follows §6.2". §14.5: "A prefix is decision-closed … when", the old definition kept. BK-10 (b): "for restoring it:". KMS-1: the old steps inside Codex's. W-58: Codex's demand put as a sentence, and the last mutant.
- Codex asked in its fourth review for the retry rule at two places of §6.2. As §6.2 is now one text, it stands there once, and the second place points to it.
- **Not said by any accepted text, and not here:** the command by which evidence that is found after the restore is replayed into an instance that already serves. §14.4 now says when it counts, not how it is started.
- `payload_io` is a new code; no accepted text has it.
- Not here: keys or opened texts held for more than a minute (core question 4; F-A12-01 to -04, F-B23-01 and -05 stay open); questions of newer reports, not reviewed (P37R3, P32R2).
- Coming later, from report P39, which Codex has not seen: the field `resolution` of a stopped reissue (§18); a reissued bulk deletion that cannot be cancelled while its scope is closed (§14.6); a reissue's new token that is unusable after `preview_changed` (§12.6).
- What would reopen it: an outage that keeps a restore closed although nothing is wrong with its texts.

## Change map: draft 6 of Amendment 12 to this draft

| Finding | Where it went |
| --- | --- |
| F-A12E-01 | Text S: §6.2, C-6.2-8, V-20 |
| -02 | 4: §12.3, W-58; row `payload_unavailable` |
| -03 | R-20, C-14.5-6, W-61 |
| -04 | 6 and 9 B are one vote; "For you"; the detail of 6 |
| -05 | KMS-1, W-66 |
| -06 | §14.2, the outage of the key store; the detail of 9 A |
| -07 | §§14.4, 14.6, 14.2 (d), BK-10 (c), (h), C-14.4-26, C-14.2-16, W-68; the detail of 9 B |
| -08 | §14.4, row `payload_unavailable`, C-14.4-34, W-68 |

## Lineage

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_12_Draft_1_2026-12-25.md` | `c244aba2dba3d6ac42a745bec5ff0a81af1a8dac6efee21540f6a7fd47a180fd` |
| `UPMS_D4_0_85_Amendment_12_Sol_Review_1_2026-12-25.md` | `92469895af78b1673d380d919fe3378ea40496dc27cb0b413a3d58da633f1785` |
| `UPMS_D4_0_85_Amendment_12_Draft_2_2026-12-25.md` | `24c89e2954e969f70db5467ee2972791ec7c6507b04367b97b38649a01da296f` |
| `UPMS_D4_0_85_Amendment_12_Sol_Review_2_2026-12-25.md` | `253a74d397b982a382b337fe19c47ea19e3b003777aed45dded04e0b8e47cbf8` |
| `UPMS_D4_0_85_Amendment_12_Draft_3_2026-12-25.md` | `f971f65c3ff36b5c018c0a392abda022878e1eb2e5e41e7ebc733fa728e1079d` |
| `UPMS_D4_0_85_Amendment_12_Sol_Review_3_2026-12-25.md` | `4bf14f6fd21f1f4496d716ddf9ccd9c22e17183f7b037a916591d71c061ac135` |
| `UPMS_D4_0_85_Amendment_12_Draft_4_2026-12-25.md` | `d9d780ca199e9ee69c55ed28c0b21c31d89bda9b39444ca2c875c8c77eaf0bc4` |
| `UPMS_D4_0_85_Amendment_12_Sol_Review_4_2026-12-25.md` | `3156bce9e48325c1172633dbc9af0a7d69d0c10fd6e6ca2986c57bfa7ed38431` |
| `UPMS_D4_0_85_Amendment_12_Draft_5_2026-12-25.md` | `50ab51801b6a79fb45ae28a90af4368843a41c6eaf6f25fbf4a846c85d06ddba` |
| `UPMS_D4_0_85_Amendment_12_Sol_Review_5_2026-12-25.md` | `e8d2b33bbaeabfb7d76b84a69534abd3256c53910343331a85e3be663a1fab66` |
| `UPMS_D4_0_85_Amendment_12_Draft_6_2026-12-25.md` | `633c50057b564359d45abb2c6f3d47e6e0fe6ed71a1405e4b89a1bb1144d009c` |
| `UPMS_D4_0_85_Amendment_12_Draft_7_2026-12-25.md` | `05f3f342313d0da3c0c51b7dbdcc9ebbacb174e48766ea770596c6185f089291` |
| `UPMS_Increment_16c_Boost_P39_Report_2026-12-25.md` | `c02b63964c4cc8152574e0ab71d1f3ee9b360a8849b9999ab4b61c936c27d826` |
