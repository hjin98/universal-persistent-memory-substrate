# D4 0.85 · Amendment 13, draft 2: three votes on interrupted work

25 December 2026 · Written by Claude (AI, Opus 5.6), the new rules mostly in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

Tick a recommendation to adopt its text. Leave a tick blank to defer it. The three votes do not depend on each other or on Amendment 12. **Vote 4 is complete by itself and can be decided first.** Your yes accepts the text, not code.

| Vote | Recommended | The price | If you leave it blank |
| --- | --- | --- | --- |
| **4. Language: find out the script.** You correct a note's language to Chinese. Shall the program then find out whether its characters are simplified, traditional or shared by both? | Yes. Finds 部署 in evaluated shared or simplified spans. A saved traditional label stays even when the letters look shared. Not built | New code. The span is reindexed, and some mixed or one-character fragments can lose exact hits and be reported as not evaluated. A temporary read refusal changes nothing. Retry the same request after repair. Permanently unavailable text keeps its saved script and its coverage warning. | "部署" is not found in such a note, and the answer says "not evaluated". You have to know that you must correct to "simplified Chinese" instead |
| **9 A. Changes: say how far they came.** The key store or the second machine does not answer. What are you told about a change? | How far it came, as far as that is certain. Then you send the same request again; it is not carried out twice. Built in part, with open faults | New code. The decision, both fences, the receipt and delivery can finish at different times. You can have a durable change and still wait for its answer. The outage does not reset the deadline. If nothing can be sealed, the number and state of an archive are stored unsealed; an upgrade that meets this stops, and you repeat it | The text leaves open what you are told. Unless you take another vote here, a passing refusal could even be kept as the final answer |
| **6 with 9 B. Restore: evidence decides, an outage waits.** A restore finds a change that was left open, or cannot read an entry for a moment. What happens? | The safety copy that is made first decides nothing. Checked evidence settles an open change; without it you decide. If the key store does not answer, the restore waits. The reported U4 checks still fail when the safety start decides old work and when a surviving copy is needed for the replacement. | New code. The wait has no promised end, and the safety copy can take ten minutes longer. A durable set-aside can stand while the new request waits or refuses. A new restore to use recovered evidence needs normal proof and admission, including a ready secondary where required. A wait can miss the four-hour target. The safety archive may also fail before replacement. | A restore can close an area, or call a text lost, only because the key store was away. Two rules contradict each other on whether the safety copy may carry out an old open change |

**What stays open.** If 9 A is left blank, step 4 can say to acknowledge before both fences clear, and a log-copy failure on a part can say pending before the operation entry. If the restore pair is left blank, the short-start and manifest conflicts and the risk of premature loss or closure remain. With or without the pair, surviving replacement text can still be listed as lost. Core question 2 must settle which other copies can supply it. The applied deletion or redaction still keeps the original blocked.

**Words used.** "Key store": holds the keys to the sealed texts. "Second machine" or "secondary": holds copies of the memory and of the log. "Log": the list of removals, corrections and restrictions that a restore reads; large entries come in "parts". "Fence": checks that nothing affected is still being sent or worked on. "Short start": starts a stopped memory only for the safety copy. "Manifest": an archive's list of contents. "Set aside": not carry out an open change. "U4": a ratified test of the restore. "Core question 2": in the core's draft 6, which is before you now.

You need no more than this to vote. The choices with their alternatives follow.

# The choices in detail

An alternative that changes the current rules needs its own draft before adoption.

### 4. A note corrected to Chinese

**Today.** A note saved before its language was known has the script "unknown". It keeps that if you correct its language to Chinese and its characters are the shared kind. If the key store is away at that moment, this can happen to any Chinese note. Nothing repairs it by itself.

**1. Find out the script when you correct (recommended).** With the effects and the price above. Clearly traditional notes still need three characters. It works for notes and messages, not for additions to a note. A scope closed to ordinary changes still refuses the correction.

**2. As now.** You have to know that you must correct to `zh-Hans` instead.

### 9 A. The key store or the second machine does not answer: a change

**1. Say how far it came (recommended).** In every case you send the same request again; it is not carried out twice.

| How far it came | What you are told |
| --- | --- |
| Not in the log, or not yet known | "Not available", and which service is away. Only if absence is proved does a fresh attempt start |
| In the log, not decided | "Pending" and the number of the request; the outcome if it is certain. No confirmation |
| Decided, but a fence is not clear | The outcome, no confirmation. After two seconds: that the deadline was missed. A restriction already holds |
| Decided, fences clear, only the answer cannot be sealed or opened | Number and state, and that the receipt is not available. It follows later under the same number |

If several services are away, you are told the first that blocks. Nothing is claimed that is not certain, and nothing is lost.

**2. As now.** The text leaves open what you are told.

### 6 with 9 B. A restore

These two votes of Amendment 12 are one here, because each alone would need a text that settles both.

**Today.** Before `upms restore` replaces your present memory by an older archive, it writes a safety archive of it. If that memory is stopped, it starts it for a short time. The log can hold an open change: asked for, but without a recorded result. The short start carries it out or voids it, but the test U4 expects that it decides nothing. And a restore may treat an entry that it cannot read just now as if it could never be read.

**1. Evidence decides, an outage waits (recommended).** The safety copy keeps the open change as it is. The restore uses a decision or a recorded outcome from the source you chose. Without one, the area stays closed until you decide. Found evidence alone never opens an area. To use it, run a newly authorized restore, or use a permitted resolution. If the key store is away and a check needs it, the restore waits at that step and goes on there; other faults keep their own rules. The outage alone closes no area and calls no text lost.

Before you confirm a set-aside, you are told that it applies neither the correction nor the redaction, whether the original can be served again, and which new correction, redaction or deletion you may ask for. Restrictions and purges stay. After a restore that could not prove the newest log, your agents need a new grant after your review.

**The way out of a wait.** Repair the key store and repeat, or give this restore up and start a new one under the same rules. If you give up before the replacement, the next normal start decides open changes as today. The wait counts toward the four-hour target.

**2. As now.** No wait, with the risks named above. If you want the short start to decide, U4 needs its own new text.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence. Nothing here is needed for a vote. The old text is that of D4 0.85, evidence 1.89 and Amendments 1 to 10; no file is edited.

- **"Old" and "New", or a row of a table "Small places":** the old text stands exactly once in the named file. In a table row `\|` is the character `|`.
- **«9 A: …», «6 with 9 B: …»**, only in Text T: the words inside stand only if that vote is taken.
- **‡** marks words of mine for which Codex gave none; the sign is not part of the text. Joining words inside Codex's text are listed under Limits.

| File | SHA-256 | Where, and for which vote |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§5.2, 6.2 (any vote); §§9.1, 10.4, 12.3 (4); §14.2, its head (9 A or 6 with 9 B); §§14.2, 14.3, 15, 18 (9 A); §§14.2 (d), 14.4, 14.5, 18, R-20 (6 with 9 B) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | rows named below |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` | its §14.2 (6 with 9 B) |
| `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` | its rows `payload_unavailable` (any vote) and `replica_unavailable`, W-39 (9 A); its §14.6 (6 with 9 B) |

D4 and evidence are in force by D-209 with Amendments 1 to 10.

**Scientific record: none material,** because these are rules for recovery and access; no meaning of D1 or method of D2 changes.

**What goes with which vote.** Vote 4: Texts S and 4. Vote 9 A: Texts S, T and 9 A. Vote 6 with 9 B: Texts S, T and 6. S and T are adopted once; if vote 4 has already brought S, it stays as it is.

## Text S, with any of the three votes: what is stored

It settles D4 §6.2, which stores the first result of a change, an error too, against "send the same request again". Amendment 4's paragraph on the coordination cut follows "Result records" unchanged.

Old (D4 §6.2, "Result records"):
> The first result of every mutating call, success or error, is stored as

New:
> Store the first terminal operation result, including a terminal error, under its original binding. An attempt refusal, uncertain admission, pending decision, unfinished fence or failed delivery named by this section or an applicable operation, dependency or release rule never creates or replaces a terminal result. Keep the existing entry, outcome, result and receipt identity. After a known entry, complete or deliver that request under its own rules. When admission is uncertain, neither store a terminal answer nor start new work until serialized reconciliation establishes the binding or proves absence and rollback. Until then, use the applicable dependency refusal, without claiming that the request had no effect or acknowledging success. Unlogged work lost at the cut follows Amendment 4. The result is kept as

Old (D4 §6.2, "Result records"):
> A retry returns that record.

New:
> A retry follows the same binding and delivers the recorded result if available and authorized, subject to current release rules. If only the restore receipt survives, apply §14.4. Apply the dependency and fence rules in force when the result cannot be delivered. A retry uses the same tenant, authorized principal, request ID and logical arguments. Recheck authority before any new effect or disclosure. Staging and content-free attempt accounting may remain under their own rules.

Small places:

| Place | Old | New |
| --- | --- | --- |
| ‡ D4 §6.2 | Same `request_id` and same argument digest returns the first result; same | Same `request_id` and same argument digest follows the existing binding ("Result records", below); same |
| ‡ D4 §6.2 | is the same request: it returns the first result, delivered under | is the same request; its result is delivered under |
| D4 §5.2, `idempotency` | Same identity and digest returns the stored result; a different | Same identity and digest: Retry follows §6.2 under current limits and authority; a different |
| ‡ Amendment 9, A2, §18 | The refusal is not stored as the request's result (§6.2), so the same request may be sent again | The refusal is not stored as the request's result (§6.2), so the same request may be sent again. Which other refusals keep a request open, and their reasons, is said with each operation; the retry follows §6.2 |
| Evidence, C-6.2-1 | Same `request_id` and digest returns the first result | Retry follows §6.2 under current limits and authority |
| Evidence, C-6.2-6 | Retry returns first result under the current bounds of §10.10, current eligibility, paginated | Retry follows §6.2 under current limits and authority: the bounds of §10.10, eligibility, paginated |
| Evidence, C-6.2-8 | First result (success or error) of every mutating call stored as a result record | Keep the first terminal result and identity. Provisional and delivery failures do not replace it. RETRY-1(c) checks both the receipt and the unlogged cut-gap case |
| Evidence, C-6.2-8, note | V-20 (1.3) exercises: Error results of non-logged mutating calls are never retried; | V-20 exercises the stored quota refusal. W-37 exercises the unstored capture identifier refusals. Each operation's own row checks its attempt refusals. Run RETRY-1(e) with the current authorization, pagination and allowance checks; |
| Evidence, V-20 | \| V-20 \| C-6.2-8 \| Error results of non-logged mutating calls are never retried \| | \| V-20 \| C-6.2-8 \| Keep the first terminal result and identity. Provisional and delivery failures do not replace it. RETRY-1(c) checks both the receipt and the unlogged cut-gap case. \| |

## Text 4

Old (D4 §12.3):
> in place of a detection confidence, and history shows both.

New:
> in place of a detection confidence, and history shows both. On correction to bare `zh`, retain a recorded `Hans` or `Hant`. Otherwise, for available text with Han, use `Hans` or `Hant` when the versioned classifier distinguishes the form, and `Hani` when it does not. For text with no Han, or a payload established to be unavailable, retain the recorded script and report any applicable coverage limit. If a retryable read failure prevents classification of an admitted new correction, return `payload_unavailable{reason:kms}` for a key-store outage or `payload_unavailable{reason:payload_io}` for other retryable payload I/O. Refuse before logging and allow the same request to be retried under §6.2. This is an attempt refusal of §6.2. A later successful retry starts one generation. The classifier uses fixed character tables. It is not a processor. It may run for an otherwise admitted owner correction in §14.6 containment. An ordinary correction to a scope closed as `restore_unresolved` is refused under §14.4 and Amendment 9 A8. For a span moved to the Chinese route by this correction, a Han query fragment outside a single normalized run of at least two Han characters, ignoring outer punctuation and spaces, can miss present text. When that fragment has no confirmed hit and can affect the answer, report the eligible span as not evaluated even if its segment was pruned. Keep byte availability and read eligibility separate.

Small places:

| Place | Old | New |
| --- | --- | --- |
| D4 §9.1 | the share of spans tagged `und` and the spread of detection confidence. | the share of spans tagged `und` and the spread of detection confidence. Apply §12.3’s corrected-span coverage rule before asserting absence. |
| D4 §10.4 | Similarity and hub routes never support absence (RT2). | Similarity and hub routes never support absence (RT2). Apply §12.3’s corrected-span coverage rule before asserting absence. |

Evidence §4.10 adds:

> | W-58 | §§6.2, 9.1, 10.4, 12.3 | A correction to `zh` | Spans stored as `und`/`Zyyy`: "部署", "网络部署", "後續部署", "2026"; and "部署" stored with script `Hant`; the last three each in a scope of its own. Correct each to `zh` → `Hani`, `Hans`, `Hant`, `Zyyy`, `Hant`. After the rebuild "部署" finds the first two, and coverage names, scope by scope, the third and the fifth as not evaluated. A repeated request and a late result of the earlier generation (Q4-5) leave the corrected script. Keep a recorded `Hant` when the available bytes would otherwise classify as `Hans`. A note "完成，然后部署", fragment "成，然后": Compare that fragment before and after correction, with all tiers built and a pruned-segment branch. After correction require no absence claim from the miss, and no coverage contribution from a span the caller may not read. On separate copies block classification of a `Zyyy` Han span by the key store and by other retryable payload I/O. Require exactly `payload_unavailable{reason:kms}` and `payload_unavailable{reason:payload_io}`, unchanged tag, generation and log. Inspect result rows during refusal and after repair. Retry the same request after repair: `Hani`, one new generation, and the exact hit after rebuild. A permanent missing-payload control keeps its recorded script and its unavailable coverage. In a scope in §14.6 containment require the same tags and no identifier run. In one closed as `restore_unresolved` require that refusal and no read for classification, tag change, generation or log entry. Mutants: `Zyyy` kept for the first; `Hant` replaced by `Hani`; the outage stored as a final `Zyyy` or as the first result; any other code for either fault; absence claimed after a missed fragment |

*Kept and shown:* the script, old and new. *For* the owner: "Did my correction take effect?" *Ordered:* yes (core §17.2).

## Text T, with 9 A or 6 with 9 B: the states

‡ Old (D4 §14.2, its head):
> ### 14.2 Log first, then the canonical store (Contract)

New:
> ### 14.2 Log first, then the canonical store (Contract)
>
> **The states of a change.** Admission, decision, delivery and the disposition of a restore are separate states. Each needs its own proof, and none proves the next. For the cases named here the table goes before any other sentence of this section. «9 A: Every logged change.» «6 with 9 B: Each entry that a restore lists, each resolution R (§14.4) and the request that it reissues.»
>
> | State | What proves it | What the reply may say, to a caller authorized to know it | What the same request does next |
> | --- | --- | --- | --- |
> | 1. **Before admission** | Absence: no authenticated operation entry in either enabled log copy and no canonical outcome or effect, established under admission serialization. An uncertain append, or parts without their entry, prove neither absence nor admission | The refusal alone. While it is uncertain, nothing about the effect | An attempt refusal of §6.2: not stored, no new work before absence is proved |
> | 2. **Admitted** | The matching operation entry, authenticated in either enabled log copy | The refusal with `pending:true` and the request ID, while the durable decision is awaited; the canonical outcome only if independently established. No acknowledgement | Resumes the same binding; no second entry or effect |
> | 3. **Decided** | The canonical outcome, `committed` or `void`, and its decision durable in every required log copy | The outcome. No success or completion receipt before both fences are clear; past their deadline `barrier_deadline_failed` (§13.2) | Completes the fences and the delivery |
> | 4. **Delivered** | Decided, both fences clear, and the result opened and released (§13.1) | The result | Returns the same result |
> «6 with 9 B: | 5. **Restore hold ended** | For every listed entry of the scope: a durable `disposition`, or its verified outcome replayed by an authorized restore, with its effects and fences established. A manifest listing or a found copy proves nothing | Until then `restore_unresolved` | The old request returns its receipt. R and the reissued request each pass through states 1 to 4 (§14.4) |»
>
> **The refusal** names the service that blocks the next step: `recovery_log_unavailable` at a required append blocked by the log copy after 5 s, `payload_unavailable{reason:kms}` for the key store, `replica_unavailable` for the data replica.

## Text 9 A

Old (D4 §14.2, the outage of the log copy):
> A retry with the same `request_id` returns `pending` until the operation is resolved, and the stored result after.

New:
> A retry follows the table of states.
>
> **More than one service.** Use the first required phase that actually cannot proceed under log order and admission. Apply §§14.4–14.6 and the post-restore gate first. Honor authorized disable only under §14.5. Where more than one service is down, prove the next blocked phase from authenticated entry, canonical outcome and required durability separately. Once durability and the decision facts are established, finish the decision on a usable log without waiting for a replica or result read that the decision does not need. A void still needs its own durable reason and receipt. No success or completion receipt before the required decision copies and both fences. Keep the single two-second deadline from the barrier commit. Report an expired unfinished fence under §13.2 without waiting for a blocked log copy or result read. Unlogged work continues only if its own dependencies and release checks allow it.
>
> **A result that cannot be sealed or opened.** For a committed deletion whose result alone cannot be sealed, keep its authorized payload-free receipt identity, ID and state durably with the binding. With the decision durable and both fences clear, report `payload_unavailable{reason:kms}` with the authorized ID and state and receipt unavailable. Seal the same result on retry. For a decided result that cannot be opened, report `payload_unavailable{reason:kms}` and the independently established authorized outcome. Neither reply is a completion acknowledgement. ‡ As an exception to §6.2, the receipt of an `archive_copy` that cannot be sealed is stored with the copy's identity and state only.

Small places:

| Place | Old | New |
| --- | --- | --- |
| D4 §14.2 step 4 | append; **then** acknowledge the caller. | append. Deliver the result under §§6.2 and 13.2 and this section’s outage rules. |
| D4 §14.2 step 4 | is appended through step 2; and the caller gets that result. | is appended through step 2. Deliver the result under §§6.2 and 13.2 and this section’s outage rules. |
| D4 §14.2, outage | the caller gets `recovery_log_unavailable{pending, request_id}`, which is not an acknowledgement. | the caller gets `recovery_log_unavailable` by the table of states. |
| ‡ D4 §14.2, outage | operations that write no log entry commit and serve as usual, subject to the data replica (§14.3). | operations that write no log entry commit and serve as usual, subject to their own dependencies and release checks (§14.3). |
| D4 §14.3, log copy only | `pending`, never acknowledged until resolved | By the table of states and "More than one service" (§14.2) |
| D4 §14.3, data replica only | Wait or fail: their canonical commit needs the replica | By the table of states and "More than one service" (§14.2) |
| D4 §15 | return `payload_unavailable{kms}`; barriers still apply; | return `payload_unavailable{reason:kms}`; barriers still apply, and a change is answered by §14.2; |
| D4 §18 | §14.2; the operation is not acknowledged; it completes or is voided when the off-site copy is reachable | §14.2, its table of states: `pending` and `request_id` only for an admitted operation, which completes or is voided when the off-site copy is reachable |
| Amendment 9, A9, §18 | (§8.2, §14.3). Also, after a restore | (§8.2, §14.3). Also a change that the data replica blocks, by the table of states (§14.2). Also, after a restore |
| Amendment 9, W-39 | a correction gets `recovery_log_unavailable{pending, request_id}` | a correction gets `recovery_log_unavailable`, with `pending:true` and the request ID once its entry is authenticated in the local copy, and without them if stopped at a part |
| Evidence, KMS-1 | Stop the KMS; read payloads; | Stop new payload and receipt access while keeping the log path and required durability usable; read payloads; |
| Evidence, KMS-1 | return `payload_unavailable{kms}`; the barrier still commits and is enforced; | return `payload_unavailable{reason:kms}`; the barrier still commits and is enforced; the deletion's reply is that of §14.2 (W-66); |
| Evidence, RL-1 (a) | (a) log-writing operations return `pending` and are never acknowledged; | (a) log-writing operations are answered by the table of states (§14.2) and never acknowledged; |
| Evidence, RL-1 (b), (c) | nothing acknowledged or released without its copies; | nothing acknowledged or released without its copies, changes as in W-67; |
| Evidence, RETRY-1 (b) | (b) returns `pending`; | (b) returns `pending` while its admitted entry awaits the decision (§14.2); |
| Evidence, X22 | They resolve in position order; retries return their stored results | They resolve in position order; retries follow the table of states (§14.2) |
| Evidence, Q4-1 (l) | the entry is not appended before every part is durable in both copies. | the entry is not appended before every part is durable in both copies, and the reply until then has no `pending`. |
| Evidence, C-14.2-4 | `commit` decision appended through both copies before acknowledgement | `commit` decision appended through both copies, and both fences clear, before acknowledgement (§14.2) |
| Evidence, C-14.2-9 | Off-site no ack within 5 s: `recovery_log_unavailable{pending, request_id}` | Off-site no ack within 5 s: `recovery_log_unavailable`, its fields by the table of states (§14.2) |
| Evidence, C-14.2-12 | retry then returns stored result | retry then follows the table of states (§14.2) |
| Evidence, C-14.3-7 | Log-copy-only outage: log ops pending; | Log-copy-only outage: log ops by the table of states (§14.2); |
| Evidence, C-15-10 | KMS down: `payload_unavailable{kms}`; barriers apply; | KMS down: `payload_unavailable{reason:kms}`; barriers apply; a change is answered by §14.2 (W-66); |
| Evidence, C-18-26 | \| C-18-26 \| `recovery_log_unavailable{pending, request_id}` \| RL-1(a) \| | \| C-18-26 \| `recovery_log_unavailable`, its fields by the table of states (§14.2) \| RL-1(a), W-66 \| |
| Evidence, C-18-33 | \| C-18-33 \| `payload_unavailable{reason}` \| C-2, KMS-1 \| | \| C-18-33 \| `payload_unavailable{reason}` \| C-2, KMS-1, W-66 (exact fields) \| |

Evidence §4.10 adds:

> | W-66 | §§6.2, 13.2, 14.2, 14.3, 15, 18; KMS-1 | A change during an outage | `correct`, `redact`, `set_session_grant` and `delete_confirm`, stopped before the entry, between entry and commit, between commit and decision, and after the decision. Run each service alone, each pair, and all three down. Vary which phase is first blocked. Check the actual error and disclosure, both deadline outcomes, no-effect void, and one total effect after repair. Leave only the committed result unreadable while a healthy log can finish the decision. No additional unwrap is needed to finish that decision. Require parts-only, unknown-append and one-copy cuts with exact fields, no extra entry or effect, and the same-ID retry. Inspect result rows during refusal and after repair, including unknown append. Overlap a same-ID retry with a delayed append. Require conflict for changed arguments and refusal without phase disclosure to a caller no longer authorized. For deletion and separately for correction or redaction, put a prior right in `sending` or `uncertain`. Require no acknowledgement or completion receipt while it blocks. Cross the deadline on a separate copy and recheck after restart. Keep the independent worker-fence control from Amendment 4. With only the receipt's sealing blocked, require the exact fields, independent result availability, late sealing under the same ID, and no on-wire completion before both fences clear. ‡ Run an archive whose receipt cannot be sealed: the stored receipt has exactly the two fields, the attempt is on record as failed, and a later run succeeds. Mutants: `pending` left out; `pending` before the entry or on a part alone; an outcome before independent evidence of it; an attempt refusal stored as the result; a third field in the unsealed receipt |
> | W-67 | §§14.2, 14.3, 18; W-39 | A change while the data replica is out | Split the post-commit cases. In one, confirm replica durability before taking replica service away and finish the decision on the healthy log. Then fault the log separately at that cut and require the logged refusal. In the other, withhold required replica confirmation and require the replica refusal. Inspect independently recorded durability, decision and wire fields. Keep capture and W-39 without pending and exercise the log-copy-only control with recall still served. The retry checks of W-66 apply. Mutants that always emit pending, omit the request ID, or wait for the data replica when only the independent log decision remains must fail. |

"The request stays pending" in §§12.3 and 13.2, T02 and Amendment 4 means not confirmed; `pending:true` is another thing. *Kept and shown:* how far a change came; unsealed, an archive's identity and state, which its log entry already holds. *For* the owner or an agent: "Did it take effect? Send again?" *Ordered:* for corrections and deletions yes (core §17.2); else goes with the vote.

## Text 6 with 9 B

Open until the owner decides: SERIOUS CHALLENGE SC-P36R-01 (D4 §14.2 as Amendment 8 words it, against its test U4; §14.5 and R-20 against §14.4) and SERIOUS CHALLENGE F-B29-01 (§14.4 step 3 treats an outage that passes like a row that can never be read). F-B11-05 stays open with any vote: the parked Amendment 11 and core question 2. Nothing here proves a loss in general.

i. The start that only archives, and the archive.

Old (Amendment 8, its new text of D4 §14.2):
> and the rules above, against the state at that start.

New:
> and the rules above, against the state at that start. A start solely to take the required pre-restore safety archive is non-serving. It may verify and copy existing log evidence and record the archive under §§14.1–14.5. It does not execute, void, disposition or newly decide any pre-existing operation that lacks a decision, directly, in the background or while configuring or recording the archive. Preserve any recorded outcome and decision. Archive bookkeeping may not invoke ordinary resolution of an older open entry. If the required safety archive cannot be completed under the usual log, durability and publication rules, do not replace the instance. If restore is abandoned before cutover, the next ordinary admitted start follows §14.2.

Old (D4 §14.5 step 4):
> Restore contains those entries' scopes (§14.4 step 3), and the archive's **closure** is

New:
> A manifest listing is not a decision. Resolve listed entries under §14.4 using the authorized selected replay. The archive before a restore also follows §14.2's rule for that start. The archive's **closure** is

Small places:

| Place | Old | New |
| --- | --- | --- |
| ‡ D4 §14.5 step 4 | It copies a **decision-closed prefix**: a log | It seeks a **decision-closed prefix**: a log |
| D4 §24, R-20 | The log is copied through a decision-closed prefix, so entries after the cut are applied or skipped by their own decisions. An archive whose prefix did not close within the bound lists its undecided entries, and restore contains their scopes (§14.4 step 3) | Copy through the bounded prefix and list the exact undecided positions. Resolve listed entries under §14.4 using the authorized selected replay |
| Evidence, C-14.5-6 | Log copied to a head read after the dump; entries after the cut carry their decisions | Copy through the bounded prefix and list the exact undecided positions. Resolve listed entries under §14.4 using the authorized selected replay |
| Evidence, C-14.5-20 | restore contains their scopes | resolve listed entries under §14.4 using the authorized selected replay |
| Evidence, BK-10 (b) | ; restoring it contains those entries' scopes. | . A manifest listing is not a decision. Resolve the listed entries under §14.4. |

ii. Replay, outage and release.

Old (D4 §14.4 step 3):
> The log is processed once, in position order, against it:

New:
> The log is processed once, in position order, against it. At each position compare available authenticated decision and applicable outcome evidence before choosing a branch. Conflicting evidence or a genuinely damaged required row contains the scope. If a typed key-store outage prevents a required check and eligible independent evidence cannot settle it, pause without advancing or classifying it. With a usable decision or outcome, use it once in position order. With neither after the required checks, contain and list the entry without executing it. The branches:

Old (D4 §14.4 step 3):
> ; a row whose outcome conflicts with a decision entry or cannot be read contains the scope. If no row is present, its outcome

New:
> . If, after those checks, no row is present, its outcome

Old (D4 §14.4 step 3, "Both choices"):
> A retry of R with the same arguments returns R's result; with other arguments, it is

New:
> A retry of R with the same arguments follows "Interruption" below; with other arguments, it is

Old (D4 §14.4 step 3, `--reissue`):
> If the replacement text of a correction or redaction can no longer be recovered, `--reissue` is refused with `payload_unavailable{reason: reissue_replacement_lost}` and changes nothing: the entry stays unresolved and its scope contained until the owner sets it aside. Setting it aside applies neither the correction nor the redaction. The owner is told that the original stays in force, and that its text can be served again once its payload is available, and corrects, redacts or deletes it by a new request.

New:
> **Interruption.** Use `payload_unavailable{reason:reissue_replacement_lost}` only when eligible copies prove replacement loss. With absence of R established, a blocked replacement check or proved loss writes no operation or terminal result and leaves the hold. If admission is uncertain use §6.2. Once R is admitted, resume it under its own binding. Until both decisions are durable, report only the established authorized phase. Keep the hold and do not start the child. Persist the child's allocated identity in R's replayable state. After durable disposition preserve R's result and report the child's separate phase, even if R's protected copy cannot be opened. Resume any logged or decided child by its existing binding, without a second effect. An unavailable answer or proved loss before a fresh child starts cannot undo R or replace a child's recorded outcome. Report established phases with the typed cause. Repeat the same ID to resume. A different resolution of an already-dispositioned entry returns the first disposition without starting a child. **Notice.** Before confirming, say that set-aside applies neither the correction nor the redaction. Say whether the original can be served when available under current restrictions, and which new correction, redaction or deletion the owner may request. Keep existing restrictions and purges in force.

Old (D4 §14.4 step 3, "Containment"):
> A scope stays contained until every unresolved entry in it is dispositioned. This containment is restore's rule only: ordinary start-up resolution (§14.2 (d)) runs against the latest committed state and decides such an entry `void` (D-150).

New:
> Keep `restore_unresolved` until every unresolved entry has a durable disposition or is resolved through authorized, verified outcome evidence under §14.4 step 3, with its required effects and fences established. Ordinary start never decides a restore-unresolved entry. On an intact store only, a different undecided entry without a row and with failed preconditions is void under §14.2. A recovered source may resolve a restore hold through a new authorized restore that verifies proof and replays in order before serving. Until that replay or durable disposition, keep the hold. Another entry or §14.6 can still restrict the scope. If §14.6 also applies, once `restore_unresolved` clears the owner’s authorized direct entry may serve under §14.6. The scope’s separate containment clears at its review. An agent still needs a grant issued after that review.

Old (D4 §14.4 step 3):
> Only after the whole log has been processed is the replay state made the serving state: tombstones then purge restored payloads and block their units, and barriers are established.

New:
> Tombstones purge restored payloads and block their units. Publish the replay state only after replay is complete, barriers are effective and required tombstone and redaction purges have completed.

Old (D4 §14.4 step 3, its end):
> not by comparing canonical and log positions, which count different things.

New:
> not by comparing canonical and log positions, which count different things.
>
>    **Pause rule.** Pause the non-serving restore when a typed key-store outage blocks a required replay check, including a required check of a result or replacement. Retry the same authorized step and keep durable work. Missing log proof still requires §14.4 step 2. A missing standby or its key service after restore still follows Amendment 9 A9. A blocked reissue or reply on a serving instance follows §§6.2 and 14.4 without closing unrelated service. Other causes retain their own refusal or containment rules. Report the paused step and cause. The outage alone establishes neither containment nor missing or lost content. Use the missing case only after the applicable evidence shows absence.

Old (D4 §18, `restore_unresolved`):
> A scope contained after restore because an operation entry's outcome could not be established (§14.4)

New:
> A scope contained after restore because an operation entry's outcome could not be established (§14.4). A stopped reissue's refusal carries `resolution` and `reissue` for the two phases the owner is authorized to know. Omit a phase whose state is unknown. Use `not_admitted` only when absence is proved, `awaiting_decision` only for an authenticated entry without its required durable decisions, and `dispositioned` for R only after both decisions. Use `decided` for a durable void of R or a durable terminal child result with all its required log decisions. Report the authorized bound ID and independently established outcome for an admitted phase. Give result availability separately. These fields do not acknowledge the child or disclose protected text.

Small places:

| Place | Old | New |
| --- | --- | --- |
| D4 §14.4 step 3 | An entry that authenticates but cannot be applied keeps its scope closed. | An entry that authenticates but cannot be applied for another cause than a typed key-store outage keeps its scope closed. |
| D4 §14.2 (d) | until recorded outcome evidence for it is recovered (a decision entry or an outcome row from a copy found later) or the owner dispositions it (§14.4 step 3; | until the hold ends under "Containment" (§14.4 step 3; |
| Amendment 9, A8, §14.6 | From the end of §14.4 step 3 until its last unresolved entry is dispositioned, such a scope | From the end of §14.4 step 3 until the hold ends under its "Containment", such a scope |
| Amendment 9, A8, §14.6 | After the last disposition, a containment of this section | After the hold, a containment of this section |
| Evidence, BK-10 (c) | The scope's containment clears only when all its unresolved entries are dispositioned. | The scope's containment clears only under §14.4 step 3, for all its unresolved entries. |
| Evidence, BK-10 (h) | and their scopes stay `restore_unresolved` until dispositioned. | and their scopes stay `restore_unresolved` until the hold ends under §14.4 step 3. |
| Evidence, BK-10 (i) | Before each `--set-aside` is confirmed, the command says that the original stays in force and that its text can be served again. | Before each `--set-aside` is confirmed, the command gives the notice of §14.4. |
| Evidence, C-14.2-16 | until outcome evidence is recovered or it is dispositioned | until the hold ends under §14.4 step 3 |
| Evidence, C-14.4-26 | containment clears when every unresolved entry is dispositioned | containment clears under §14.4 step 3, for every unresolved entry |
| Evidence, C-14.4-7 | Idempotency row conflicting with a decision entry or unreadable: scope contained | Conflicting evidence or a genuinely damaged required row: scope contained; a typed key-store outage: pause (§14.4) |
| Evidence, V-61 | X17: unreadable idempotency row → scope contained. | X17: genuinely damaged idempotency row → scope contained; W-68: row behind a key-store outage → pause. |
| Evidence, C-14.4-11 | Retry after restore: original result record, or receipt | Retry after restore: original result record, or, once its absence is shown, receipt |
| Evidence, C-14.4-12 | Replay state served only after whole log processed; then tombstones purge restored payloads | Publish the replay state only after replay is complete, barriers are effective and required tombstone and redaction purges have completed |
| Evidence, C-14.4-13 | Missing needed record: entry applied | Needed record whose absence is shown: entry applied |
| Evidence, C-14.4-14 | An entry that authenticates but cannot be applied keeps its scope closed | An entry that authenticates but cannot be applied for another cause than a typed key-store outage keeps its scope closed |
| Evidence, C-14.4-32 | start-up completes a missing `disposition`; | start-up completes a missing `disposition`; a retry follows "Interruption" (§14.4); |
| Evidence, C-14.4-34 | A re-issue whose replacement text is lost is refused and changes nothing; setting it aside applies neither the correction nor the redaction, and says so first | A stopped re-issue follows "Interruption", and a set-aside gives the "Notice" first (§14.4) |

U4 and W-38 keep their words. Evidence §4.10 adds:

> | W-61 | §§14.2, 14.4, 14.5; U4 | The start that only archives | `upms restore` over a stopped instance with one entry that has no decision. Force the temporary-target and archive-recording paths. Inspect canonical effects and both log and verified manifest by identity before replay: `undecided` and the exact position. Interrupt the archive bookkeeping and show the old operations are still undecided. Use an older selected source with no other eligible evidence, and require containment. Use the recorded-outcome copy separately and require no hold for that entry. Fail the safety archive and require that the instance is not replaced. Keep U4’s independent donor, purge and admission checks. On a fresh copy abandon before cutover and require one ordinary resolution. Use a controlled clock for a frozen-prefix check at expiry: put the operation after the snapshot and assert its exact position, absence of a copied decision and the listed position independently. Mutants: the start decides the entry; a later logged write of that start decides it |
> | W-68 | §§14.2, 14.4, 14.6, 18; W-38, W-39, U4; C-14.4-4 to -14, -19, X17, T13 | A restore while the key store is out | Use a surviving sole replacement and independently gate receipt read, apply, post-commit/pre-advance, and reissue before and after disposition. While the outage persists, no serving from the paused restore, and the failed step adds no containment, lost reference or terminal decision solely for that cause. Resume and compare per-entry results, effective fences and bytes with a healthy control. Separate actual conflict, proved absence, blocked check, unauthentic entry and eligible alternate evidence. For a missing result require its original receipt by identity and never a recomputation. For an unreadable surviving result require temporary unavailability and successful delivery under the same binding after repair. For a proved missing reference require the notice and the still-effective operation. After a crash between apply and advance require one effect and completed purge before the first served read. On a separate ordinary-correction case require its authorized history to survive. Distinguish blocked proof, blocked replay and post-replay admission, including all three services unavailable and recovered one at a time. Exercise both orders of missing proof and KMS outage. Keep Amendment 9 A9's exact admission reasons and exceptions with no pending request. Resolve one of two entries by a new authorized restore from recovered evidence. Keep the scope closed until the other is resolved too, and require newer restrictive state to survive the authorized replay. Repeat with §14.6 also in force. Check owner direct entry before review, agent refusal both before review and after review without a new grant, and success with the new grant. Interrupt before R's append, after only its append, after R's canonical write, between R's two decisions, before the child append, after the child append, and after the child's canonical write or decision. At each cut retry R and the child where admitted, restart, check exact wire fields plus both log copies and canonical bindings, and require at most one child effect. Repeat with 9 A off, with log copy or standby also down, and with an out-of-scope caller, changed arguments and a second resolution. Inspect result rows during refusal and after repair, including a reissued child blocked after the parent completed. Require the fields of §18 with each value at its own cut, and none for an unknown phase. A source that an outage prevents checking does not prove loss. A reissue outage in one scope leaves unrelated lawful service available |

*Kept and shown:* the open change, in the archive's list and, if still open, the restore's; the paused step and its cause; the two phases of a stopped reissue. *For* the owner: "What must I decide? Why is it still closed?" *Ordered:* the open change yes (D4 §14.4); the rest goes with the vote.

## The read-through

I read §§5.2, 6.2, 9.1, 10.4, 12.3, 13.2, 14.2 to 14.6, 15 and 18 with Amendments 4, 8 and 9 as they stand after each set of votes. "The paragraph" is "What stays open" in "For you".

| Votes taken | Left open |
| --- | --- |
| None | SC-P36R-01; F-B29-01; §6.2 can keep a passing refusal as the final answer; the paragraph, all of it |
| 4 | SC-P36R-01; F-B29-01; the paragraph, all of it |
| 9 A | SC-P36R-01; F-B29-01; the paragraph from "If the restore pair" on |
| 6 with 9 B | The paragraph without its second sentence. An ordinary change in an outage keeps the old text; a resolution and its reissue follow Text T |
| 4 and 9 A | As with 9 A |
| 4 and 6 with 9 B | As with 6 with 9 B |
| 9 A and 6 with 9 B; all three | The paragraph from "With or without the pair" on |

The named ballot conflicts close only after these repairs. Donor eligibility remains open for every set. Amendment 2's retry allowance finding F-A2-12 also remains outside the ballot. The pending Amendment 12 coverage votes and core questions are separate decisions. If vote 1 of Amendment 12 is taken too, its rule for all Chinese spans includes that of Text 4 for corrected ones.

## Limits: what is not proved

- I ran no product test and measured nothing. All three votes need new code; no new row was run in this form. The F-B29 findings count as open in the built part: P37R3 reports repairs and is the source of the sentence on `archive_copy`, but Codex has not reviewed it.
- A set-aside or a wait during several outages has no wording of its own. The safe rule is the table's: nothing claimed, nothing lost, the same request again.
- `payload_io` is a new code; no accepted text has it.
- Not here: a live replay of evidence found later (F-A13A-07: it "would need its own design and evidence"); keys or opened texts held for more than a minute (core question 4; F-A12-01 to -04, F-B23-01 and -05); from report P39, a reissued bulk deletion that cannot be cancelled while its scope is closed (§14.6), and a reissue's new token that is unusable after `preview_changed` (§12.6).
- What would reopen it: an outage that keeps a restore closed although nothing is wrong with its texts.

**One statement for several.** For Codex to check:

| It stands once | And stands for |
| --- | --- |
| Table, row 1 | F-A13A-03 "Before the entry or while its presence is uncertain, use §6.2", its rule on parts, and "or log-copy refusal"; the exception of 9 A in draft 1's §6.2; the first half of F-A12E-06 |
| §12.3 "This is an attempt refusal of §6.2" | the exception of 4 in draft 1's §6.2 |
| Table, row 2, and "The refusal" | F-A13A-03, its first two sentences and "Resume the same binding"; draft 1's paragraph on the data replica (§14.3); F-A12E-06, "pending" |
| Table, rows 3 and 4 | F-A13A-03 "After decision use the delivery and fence rules"; F-A12E-06 on the barrier and its missed deadline |
| Table, row 5 | F-A12E-07 "A recovered copy alone does not open the scope" |
| §6.2, "Result records" | F-A12E-01: its sentence at the start of §6.2, "attempt-only", and the first three sentences of its admission paragraph |
| §14.2, 9 A | F-A13A-04 for §§14.3, 15, 18; F-A13A-05 for §§6.2, 15, 18. Those places refer to it |
| §14.4 step 3 | F-A13A-07 for §§14.2 (d), 14.6, C-14.2-16, C-14.4-26, BK-10 (c), (h); F-A13A-08 for §6.2, Amendment 9 A2, C-14.4-32, -34, BK-10 (i); F-A13A-09 for §14.6 and the rows; draft 1's "Pause rule" and "Before serving" |
| Amendment 8's text | F-A13A-09, the archive bookkeeping, for §14.5 |
| §14.5 step 4 | F-A12E-03, its paragraphs on the manifest |
| W-66 | F-A12E-05 for KMS-1; F-A13A-03 to -05 for the summary rows |
| W-68 | F-A13A-09 for W-39 |

**Rows that Codex names and that keep their words,** because they stay true: C-14.4-4, -6, -8, -9, -19, X17, T13, BK-10 (g) (W-68 now tests them); C-14.3-9 (it points to the row above it).

**Not word for word.** The owner's text on the pause and on the notice before a set-aside, in plain words; choice 4 points to the table instead of repeating it. "Inspect result rows" is divided between W-58, W-66 and W-68. Joining words of mine: §6.2 "The result is kept"; §14.4 "The branches", "If, after those checks", "Interruption", "Notice", "Pause rule"; the clause "for another cause than a typed key-store outage"; the shortened rows W-58, W-61, W-66 to W-68, whose sentences from earlier reviews I cut where a new one says the same.

## Change map: draft 1 to draft 2

| Finding | Where it went |
| --- | --- |
| F-A13A-01 | Text S |
| -02 | Text 4: §§12.3, 9.1, 10.4, W-58; "For you" |
| -03 | Text T; Text 9 A, its small places; W-66 |
| -04 | §14.2 "More than one service"; W-66 |
| -05 | §14.2 "A result that cannot be sealed or opened"; §15; W-66 |
| -06 | §14.4 step 3, its start and its cutover; W-68 |
| -07 | §14.4 "Containment"; W-68; choice 6 with 9 B |
| -08 | §14.4 "Interruption" and "Notice"; §18; W-68 |
| -09 | §14.4 "Pause rule"; §14.5; R-20; W-61, W-68 |
| -10 | "For you"; the read-through |
| -11 | BK-10 (b) |
| P37R3, question 1 | §14.2, the sentence on `archive_copy`; W-66; the price of 9 A |

## Lineage

Before these: drafts 1 to 5 of Amendment 12 and their reviews, with hashes in draft 1.

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_12_Draft_6_2026-12-25.md` | `633c50057b564359d45abb2c6f3d47e6e0fe6ed71a1405e4b89a1bb1144d009c` |
| `UPMS_D4_0_85_Amendment_12_Sol_Review_5_2026-12-25.md` | `e8d2b33bbaeabfb7d76b84a69534abd3256c53910343331a85e3be663a1fab66` |
| `UPMS_D4_0_85_Amendment_12_Draft_7_2026-12-25.md` | `05f3f342313d0da3c0c51b7dbdcc9ebbacb174e48766ea770596c6185f089291` |
| `UPMS_D4_0_85_Amendment_13_Draft_1_2026-12-25.md` | `5e8f574b55a40f2afda1f7e9be27720ffae210410b4342d986ca505f3f84c474` |
| `UPMS_D4_0_85_Amendment_13_Sol_Review_1_2026-12-25.md` | `1fc9f07baa3e26bdab3ae3a53ed405a1bd35f73a8636127976ec05d5c1eeb214` |
| `UPMS_Increment_16c_Boost_P39_Report_2026-12-25.md` | `c02b63964c4cc8152574e0ab71d1f3ee9b360a8849b9999ab4b61c936c27d826` |
| `UPMS_Increment_16c_Boost_P37R3_Report_2026-12-25.md` | `8b7875cd3bb7345a6b8094a7bdd14e8a8d5a1ae2f7307870506373385e6e50af` |
