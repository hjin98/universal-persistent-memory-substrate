# D4 0.85 · Amendment 14, draft 4: an outage during a change

25 December 2026 · Written by Claude (AI, Opus 5.6), the new rules in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

**One vote on future behavior.** If the key service or either copy on the second machine stops answering during a change, should the program tell you which required step is blocked and what it can verify and show you?

The key service unlocks your encrypted texts. The second machine holds a copy of your data and a copy of the list of changes.

**Yes (recommended).** A restriction starts when the change takes effect, even if the reply is delayed. If an older answer or the worker using its keys still has not stopped after two seconds, you get a deadline warning and the restriction stays. Bytes already sent can still arrive. Repeat with the same request number, details and authorized account or session, using replacement credentials after a restore. The repeat may wait while the program checks. If a restore loses both an unlogged change and its saved request number, the repeat can act as new. A saved answer can be temporarily unreadable or survive only as a short record. A deletion can take effect while its encrypted answer waits to be saved.

A deletion no longer waits behind an earlier change that only the key service blocks. An earlier change that can alter the deletion itself, such as its cancellation, still goes first, and the deletion waits for it.

**The backup cost.** If the program cannot save the encrypted answer for a backup step, that step does not count. Status shows the failed or interrupted attempt and the last verified success. A file may already have moved or been removed. An uncounted file may be restorable until cleanup removes and rebuilds it. Protection can grow older, and a restore or upgrade that needs a usable backup may have to wait. A lost key can stop new backups indefinitely. We have not measured how often this happens.

**No or blank.** Keep today's encrypted-answer rule and same-request protections. Today's replies can say ‘waiting’ before a change is recorded. Today's rules give no specific way to record a backup step that cannot save its encrypted answer. The current code sometimes saves answers without encryption, and can hold a deletion behind an earlier change. Both need repair either way.

**Still open.** The backup before restoring can settle unfinished changes. A temporary failure during restore can close part of the memory or be counted as loss. Which other copies can supply the only surviving cleaned text still needs a rule.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence. Nothing here is needed for the vote. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13 (D-209 to D-212, D-214 to D-216, D-219 to D-222, D-224, D-225). The five rules of the core's amendment (D-223) are not in use yet, and nothing here uses them. No file is edited.

**"Old" and "New", or a row of a table "Small places":** the old text stands exactly once in the named file, and no accepted amendment replaces it. The places that name Amendment 13 change words that D-225 put into D4 and evidence. In a table row `\|` is the character `|`.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§6.2, 12.3, 12.6, 13.2, 14.1 to 14.3, 14.4 step 3, 14.5, 15, 18 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | KMS-1, RL-1, RETRY-1, Q4-1, BK-2, BK-6, BK-10, C-12.3-5, C-13.2-14, C-14.2-9 to -11, -13, C-14.3-7 to -9, C-14.4-32, C-14.5-8, -14, -16, -17, C-15-10, C-18-22, -26, -33; the new rows W-66 and W-67 in §4.10 |
| `UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md` | `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad` | its words in §14.2 (outage), §18, C-6.2-8, T02 (b) and X22 |
| `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` | its rows `payload_unavailable` and `replica_unavailable`, and W-39 |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` | its worker clause in point 1 |

Read with them, unchanged: `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md`, `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03`, its §5.4 on the publication check.

**What is stored as a result, and what a retry gets,** is settled by Text S of Amendment 13 (§§6.2, 13.1, 14.2). Its rule on the stored result gets one exception here: a committed deletion may record that its result still waits to be sealed.

**Scientific record: none material,** because these are rules for access and recovery; no meaning of D1 or method of D2 changes.

**SERIOUS CHALLENGE F-B33-01** (§§6.2 and 15 ask for sealed results; the working code keeps results of archive copies and deletions in the clear while the key store is out). The ratified text stands, and the code needs a repair, with either answer. **D4 ordering:** this text lets a deletion pass an earlier open entry. I searched the core for a rule against that and found none (§§12.4, 12.7 and 13); Codex names the same question. **SC-P36R-01** (the safety start of §14.2 against U4), **F-B29-01** (§14.4 step 3 treats a passing outage like a row that can never be read) and **F-B11-05** (which other copies may supply a lost text) stay open with either answer. The first two are the subject of Amendment 17.

## Text 9 A

Old (D4 §14.2, its head):
> ### 14.2 Log first, then the canonical store (Contract)

New:
> ### 14.2 Log first, then the canonical store (Contract)
>
> Use these proofs for requests of a log-writing kind, including before an entry. Admission means admission to the log. It is separate from a recorded outcome, delivery or removal of a restore hold.
>
> | State | What proves it |
> | --- | --- |
> | Not admitted | Serialized reconciliation proves no authenticated operation entry in either enabled copy, no canonical effect and no outstanding append that can still produce an entry. An uncertain append or a part by itself proves neither state. A stored terminal pre-entry result still follows §6.2 |
> | Admitted | The matching operation entry, authenticated in either enabled log copy |
> | Decided | The outcome independently established for this binding and every required decision durable. For a restore resolution R, both its commit and the old entry's disposition must be durable. A disposition establishes no historical commit or void for the old entry |
>
> For unresolved admission and existing results use §6.2. For delivery apply current authority, eligibility, bounds and §§13.1–13.2. For historical replay and hold exit use §14.4. Resume a matching admitted request only where §14.4 and §14.6 permit it. Complete the required entry copies before applying an effect that has not already occurred. A retry adds no second operation entry or effect.

Old (D4 §14.2, after the paragraph on the outage of the log copy):
> **Existence by authenticated presence.** An entry exists if

New:
> **The refusal.** Apply current authorization and the post-restore admission gate before disclosing any phase or result. Report the first required step that is blocked. For a blocked required local append or unresolved append reconciliation, use `recovery_log_unavailable` while the log blocks the request. An uncertain append makes no claim of absence. Keep the existing refusals for proved damage or failed authentication. A required append blocked by the off-site copy at 5 s returns `recovery_log_unavailable`. A required key-store access blocked by an outage returns `payload_unavailable{reason:kms}`. A data-replica failure returns `replica_unavailable` where that replica blocks the required step.
>
> On a dependency refusal include both `pending:true` and the request ID only if an authorized matching entry is authenticated and its required decision is still outstanding. The protocol reply identifier is separate. An authorized matching entry still awaiting a decision without a dependency refusal returns `pending` with its request ID. Disclose an `outcome` only if independently established for that binding and currently authorized. Include the pending pair if and only if the named condition is proved for this request. An unreconciled append without an authenticated matching operation entry gives neither field. A decided-result delivery refusal instead carries `result_available:false`, the authorized request ID and the independently proved outcome when disclosable. For a surviving unsealed deletion result, only the two authorized original result fields may accompany those delivery details. Add no pending pair.
>
> **The deadline.** Track both applicable fences from the barrier commit while resolving decisions and delivery. After an applicable barrier commits, hold a lower-priority dependency reply while either fence is open, up to the original deadline. The deadline reply has no pending pair or result fields. Authorization and restore admission take precedence over phase disclosure. If a required release record cannot be committed, send only the permitted content-free refusal, without protected details. If either fence is unfinished at the original two-second deadline, return `barrier_deadline_failed` without waiting for an append or result read. A retry with that deadline past and a fence still unfinished gets the same refusal without another wait. Once both fences are proved clear, apply the remaining decision and delivery checks on retry. Keep the restriction throughout.
>
> **More than one service.** Apply §§14.4–14.6 and the post-restore gate first. Honor authorized disable only under §14.5. A local commit alone does not prove required replica durability. A decision cannot proceed without that proof while the replica is required. Once durability and the decision facts are established, finish the decision on a usable log without waiting for a replica or result read that the decision does not need. A void still needs its own durable reason and receipt. Once every required earlier log position is durable, a key-service block on an earlier decision may delay a deletion barrier only if that earlier operation can change its authorization, confirmed targets or effects, schedule or cancellation, or required durability. Decide those prerequisites first under the ordinary rules. In particular, leave a scheduled deletion unexecuted while an earlier authenticated cancellation of that deletion is unresolved. An outage or the passage of its due time does not decide the cancellation. Resolve already committed prerequisites from durable outcome facts when they suffice. An open archive transition does not delay the barrier. Keep all possible copies listed until their exit is established. Preserve the original log order, restore holds and replay rules.
>
> **A result that cannot be sealed or opened.** No result is kept in the clear. Only a typed key-store outage at result sealing for a committed `deletion_barrier` lets the operation commit before its result is sealed (§15). A schedule or cancellation alone does not qualify. Deferred sealing does not delay enforcement, fencing or log decision. After the decisions are durable and both fences clear, if the result is still unsealed return `payload_unavailable{reason:kms}` with the two authorized original result fields, the `deletion_id` and the `status` of §14.1, and the delivery details above. This is a delivery refusal and carries no operation acknowledgement.
>
> Verify the authenticated entry and committed outcome against the surviving binding and result identity before deriving either field. Seal only that original result and replace the marker atomically. If the proof is unavailable or disagrees, use the applicable refusal and disclose no derived fields. Deliver the sealed result under current authorization, eligibility, release and bounds rules. If sealing is then blocked for a different reason, report that cause.
>
> For a surviving decided result blocked at opening, report the applicable cause with the delivery details above. Only established absence since restore gives the §14.4 missing-result receipt. Inaccessible and unsealed surviving rows follow the applicable refusal above.
>
> **Existence by authenticated presence.** An entry exists if

Old (D4 §14.5, "Copy policy and inventory"):
> with retention `unknown`, it stays `provider_held` until the owner attests otherwise.

New:
> with retention `unknown`, it stays `provider_held` until the owner attests otherwise.
>
> **When a result cannot be sealed.** Prepare a sealed result for the bound transition before its operation entry. A failure before append leaves no operation entry or inventory transition. If a later fault leaves an ordinary entry open, keep its binding and last recorded state. On the next run, settle it under §14.2 before touching the affected target, rechecking target facts needed for that transition. Eligible deletion barriers follow §14.2’s independent-decision rule. A restore-held entry still follows §§14.4 and 14.6. Never count a new copy or rotate its predecessor until the verified current transition and its sealed result and required decision are durable. Keep existing name claims and possible copies until verified exit. When an interruption leaves a previously recorded copy’s presence in doubt, show its last recorded state and its observed state, missing or unconfirmed. Neither counts as currently verified protection.

Small places:

| Place | Old | New |
| --- | --- | --- |
| D4 §6.2, "Result records" | including content-bearing fields such as a fresh preview or a key offer. | including content-bearing fields such as a fresh preview or a key offer. Only the committed deletion-barrier case of §14.2 can record an explicit deferred-sealing marker instead of a sealed body. |
| D4 §12.3 | yields `barrier_deadline_failed` with the request pending (R1, T02). | yields `barrier_deadline_failed` with the request pending (R1, T02). Pending here describes unfinished work. See §14.2 for the wire fields. |
| D4 §12.6, "Lifecycle" | The purge scheduler (§12.7) then cleans every surface. | The purge scheduler (§12.7) then cleans every surface. The original operation result and the current deletion state are separate. A delivery refusal is never an acknowledgment of either. |
| D4 §13.2 | the request stays pending and nothing is falsely acknowledged (core §9.4, T02). | the request stays pending and nothing is falsely acknowledged (core §9.4, T02). Pending here describes unfinished work. See §14.2 for the wire fields. |
| Amendment 4, point 1 | An unfinished fence is never acknowledged. | An unfinished fence is never acknowledged. Pending here describes unfinished work. See §14.2 for the wire fields. |
| D4 §14.1 | \| `deletion_barrier` \| Deletion identity, target unit identities \| | \| `deletion_barrier` \| Deletion identity, target unit identities. A committed barrier's original result is its bound deletion identity and status `requested`; later acknowledgement and purge state are delivery or lifecycle facts. A request that only refers to an earlier barrier creates no barrier and does not qualify for deferred sealing \| |
| D4 §14.2 step 3 | applies the operation and writes the idempotency row with the operation entry's position. | applies the operation and writes the idempotency row with the operation entry's position. Only the committed deletion-barrier case of §14.2 can record an explicit deferred-sealing marker instead of a sealed body. Commit the restriction, outcome, idempotency binding and original result and receipt identities with that marker in one transaction. The marker contains no result fields. |
| D4 §14.2, outage of the log copy | which completes pending entries with local durability (§14.5). | which completes pending entries with local durability (§14.5). Disable removes only the off-site durability requirement. Other prerequisites still apply. |
| D4 §14.2, outage of the log copy | the caller gets `recovery_log_unavailable{pending, request_id}`, which is not an acknowledgement. | the caller gets the reply of ‘The refusal’ below, which is not an acknowledgement. |
| D4 §14.2, outage of the log copy | commit and serve as usual, subject to the data replica (§14.3). | continue only if their own durability, key access and release rules allow it (§§13, 14.3 and 15). No later append passes a missing required copy position. After the prefix is durable, apply §14.2's prerequisite rule to live decisions. |
| Amendment 13, D4 §14.2, outage of the log copy | A retry with the same `request_id` follows §6.2. While a known entry is unresolved, return `pending` under current authority. After log resolution, apply §§6.2, 13.1 and 13.2. | Same-request retry follows §6.2 and ‘The refusal’. A fence or delivery failure does not change the operation result. |
| D4 §14.3, log copy only | \| `pending`, never acknowledged until resolved \| | \| Follow §14.2; never acknowledged until resolved \| |
| D4 §14.3, data replica only | Wait or fail: their canonical commit needs the replica | Follow §14.2; their canonical commit needs the replica |
| D4 §14.3, both | \| Both (for example a shared transport) \| As above \| As above \| As above \| | \| Both (for example a shared transport) \| Follow §14.2 \| As in data-replica-only outage \| As in data-replica-only outage \| |
| D4 §14.4 step 3, "Both choices" | A retry of R with the same arguments returns R's result; with other arguments, it is `idempotency_conflict` (§6.2). | A retry of R uses §6.2 and §§13.1, 13.2 and 14.2. Different logical arguments for the same request ID conflict. Each receipt or disposition that this step returns on a repeat is delivered under current authorization and the delivery rules of §§6.2, 13.1, 13.2 and 14.2. |
| D4 §14.4 step 3, `--reissue` | A crash before or after it leaves the disposition in force, and the new request is retried by its own identity. | A crash before or after it leaves the disposition in force, and the new request is retried by its own identity. On interruption, apply §14.2 to the binding of the step actually blocked. Proof about R does not establish admission, outcome or fences for the new request. A refusal of that request does not undo a durable disposition. |
| D4 §14.4 step 3, last paragraph | returns the original result record when it survives; when it is missing since restore, the retry returns the receipt | returns the original result record when it survives. Deliver it if available under §§6.2, 13.1 and 13.2. A blocked opening follows §14.2. Use the missing-since-restore receipt only on established absence: the retry then returns the receipt |
| D4 §14.4 step 3, `disposition` | and result record are recreated from its request binding and decision, or, if the result record is missing since restore, from its receipt (SC-D445-01); | is recreated from its request binding and decision. Deliver the surviving original result under §§6.2 and 14.2. On proved absence use the missing-result receipt below (SC-D445-01); |
| D4 §14.5, disable | Those operations then complete with local durability (§14.2), and the protection statement weakens at that position. | Those operations then complete with local durability (§14.2), and the protection statement weakens at that position. Disable removes only the off-site durability requirement. Other prerequisites still apply. |
| D4 §14.5, "Staging" | fails with `archive_failed{disk_reserve}` and no record changes. | fails with `archive_failed{disk_reserve}` before target work and without a copy transition. |
| D4 §14.5, "Copy policy and inventory" | Every write, verification, replacement, removal and failure is an | Every recorded copy transition uses the log and inventory. A refused or interrupted attempt uses the protection statement's attempt record. Every recorded write, verification, replacement, removal and failure is an |
| D4 §14.5, shutdown | shutdown continues and the attempt is recorded as failed. | shutdown continues. The attempt record shows the attempt as failed, or as interrupted if its failure could no longer be recorded. |
| D4 §14.5, "Protection statement" | compute it from the backup configuration and the inventory, as | compute it from the backup configuration, the inventory and the attempt record, as |
| D4 §14.5, "Protection statement" | counted within the L0 budget (§11.1). | counted within the L0 budget (§11.1). Before target work, durably record a content-free attempt ID, target and time independently of the transition result and of key access. Record the typed failure before reporting a failed attempt. An attempt left open by a crash is shown as interrupted with cause unknown until reconciled. Show the latest attempt separately from the last verified success and current protection. |
| D4 §15 | return `payload_unavailable{kms}`; barriers still apply; | return `payload_unavailable{reason:kms}`; barriers still apply; log-writing requests follow §14.2; |
| D4 §18 | \| `barrier_deadline_failed` \| §13.2 \| | \| `barrier_deadline_failed` \| §13.2. §14.2 gives the fields and precedence \| |
| D4 §18 | \| `recovery_log_unavailable{pending, request_id}` \| | \| `recovery_log_unavailable` \| |
| Amendment 13, D4 §18 | This is not an acknowledgement. Same-request retry follows §§6.2 and 14.2. | This is not an acknowledgement. Same-request retry follows §§6.2 and 14.2. `pending` is a provisional status (§14.2). §14.2 governs the optional fields and deadline precedence. |
| Amendment 9, A2, §18 | §8.2, §15. Also a capture that the language identifier did not serve: | §8.2, §15. For a blocked result, §14.2 gives the fields and precedence. Also a capture that the language identifier did not serve: |
| Amendment 9, A9, §18 | (§8.2, §14.3). Also, after a restore | (§8.2, §14.3). Also a log-writing request that the data replica blocks. §14.2 gives the fields and precedence for live log-writing requests. Also, after a restore |
| Amendment 9, W-39 | a correction gets `recovery_log_unavailable{pending, request_id}` | a correction with its authenticated local entry and absent off-site acknowledgement gets `recovery_log_unavailable` with the pending pair, and separately a cut without any authenticated operation entry gives it without the pair. Keep the capture and release controls under their own dependencies |
| Evidence, KMS-1 | return `payload_unavailable{kms}`; the barrier still commits and is enforced; purge reports incomplete work; | return `payload_unavailable{reason:kms}`. With log and required data durability usable, the deletion barrier commits and is enforced and incomplete purge is reported. Apply §14.2's prerequisite rule to live decisions, with the ordering cases of W-66. For the deletion's unsealed result, result opening and missing-result branches run W-66. Then, |
| Evidence, RL-1 (a) to (c) | (a) log-writing operations return `pending` and are never acknowledged; captures and the recall complete and are delivered; (b) and (c) captures | (a) to (c) no log-writing operation is acknowledged while blocked. (a) A correction with its authenticated local entry and absent off-site acknowledgement gets the log refusal with the pending pair, and separately a cut without any authenticated operation entry gives it without the pair; captures and the recall complete and are delivered, subject to each operation's own durability, key and release dependencies; (b) and (c) log-writing operations run W-67's confirmed and unconfirmed replica cuts; captures |
| Evidence, RL-1 (k) | the stored retry result is that error, | the interrupted void-decision reply before repair follows §14.2, the stored retry result is that error, |
| Evidence, RETRY-1 (b) | (b) returns `pending`; | (b) run both a resolver still working without a dependency refusal, which returns `pending` with the request ID, and an authenticated pending entry with a dependency refusal, as in W-66 or W-67. Compare exact fields, including required omissions; |
| Evidence, Q4-1 (l) | the entry is not appended before every part is durable in both copies. | the entry is not appended before every part is durable in both copies. Hold the final part's required copy before operation append. The live reply has no pending pair. Allow the operation entry and then block decision append. Require the pending pair. For the controller, which has no live client reply, check as W-66 says. |
| Evidence, BK-2 | At the reserve: `archive_failed{disk_reserve}`, with no record changed. | At the reserve: `archive_failed{disk_reserve}`, before target work and without a copy transition. The status shows a failed attempt with its cause and one cut off by a crash as interrupted, both apart from the last verified success. Use W-66 for a transition whose result cannot be sealed. |
| Evidence, BK-6 | Each statement matches its core §12.7 row; | Each statement matches its core §12.7 row; the latest attempt is shown separately from the last verified success and current protection, for an attempt left open by a crash too (W-66); |
| Evidence, BK-10 (g) | then with O2 as its target, then with the choice `reissue`. | then with O2 as its target, then with the choice `reissue`. After both decisions, block R's surviving result opening in a live same-ID retry, then repair and require its original result. In a separate branch actually choose reissue, establish recoverable replacement material if needed, and block the child before its operation entry. Its reply carries neither R's admission nor R's outcome. |
| Evidence, BK-10 (g), outcome | After the restore, R's own idempotency row and result record are recreated separately from O1's `dispositioned` row. The same-argument retry returns R's original result; | After the restore, R's own idempotency row is recreated separately from O1's `dispositioned` row. The same-argument retry returns R's original result where it survives and can be delivered, and the missing-result receipt on proved absence; |
| Evidence, BK-10 (i) | and a new redaction of one succeeds \| | and a new redaction of one succeeds. A temporary child dependency refusal follows W-66 and does not prove lost replacement text \| |
| Amendment 13, evidence, T02 (b) | never acknowledged. After the deadline and before clearing the held right, | never acknowledged. Pending here describes unfinished work. See §14.2 for the wire fields. After the deadline and before clearing the held right, |
| Amendment 13, evidence, X22 | once applicable fences clear and current release checks pass (§§6.2, 13.1, 13.2). | once applicable fences clear and current release checks pass (§§6.2, 13.1, 13.2). Keep the blocked-copy ordering oracle. On a separate run with the prefix durable, use the KMS ordering cases from W-66. |
| Evidence, C-12.3-5 | stuck right gives `barrier_deadline_failed`, pending \| T02 \| | stuck right: deadline refusal and unfinished fence under §§13.2 and 14.2 \| T02, W-66 \| |
| Evidence, C-13.2-14 | Right still sending/uncertain at deadline: `barrier_deadline_failed`, pending, not acknowledged \| T02(b), T02(d) \| | Right still sending/uncertain at deadline: deadline refusal and unfinished fence under §§13.2 and 14.2, not acknowledged \| T02(b), T02(d), W-66 \| |
| Evidence, C-14.2-9 | Off-site no ack within 5 s: `recovery_log_unavailable{pending, request_id}` \| RL-1(a) \| | Off-site no ack within 5 s gives the §14.2 log refusal, subject to the barrier deadline taking priority. Compare exact fields, including required omissions \| RL-1(a), W-66 \| |
| Evidence, C-14.2-10 | later log operations queue \| X22 \| | later log operations queue. No later append passes a missing required copy position. After the prefix is durable, apply §14.2's prerequisite rule to live decisions. \| X22, W-66 \| |
| Evidence, C-14.2-11 | Unlogged operations commit and serve during a log-copy outage \| | Unlogged operations commit and serve during a log-copy outage, subject to each operation's own durability, key and release dependencies \| |
| Evidence, C-14.2-13 | is decided `void` (D-150) \| RL-1(d)–(j), RL-1(n) \| | is decided `void` (D-150). Apply §14.2's prerequisite rule to live decisions \| RL-1(d)–(j), RL-1(n), W-66 \| |
| Evidence, C-14.3-7 | Log-copy-only outage: log ops pending; captures and recall continue \| RL-1(a) \| | Log-copy-only outage: log ops follow §14.2, W-67's confirmed replica cut included; captures and recall continue, subject to each operation's own durability, key and release dependencies \| RL-1(a), W-66, W-67 \| |
| Evidence, C-14.3-8 | recall `release_unavailable` \| RL-1(b) \| | recall `release_unavailable`; log ops at W-67's confirmed and unconfirmed replica cuts \| RL-1(b), W-67 \| |
| Evidence, C-14.3-9 | Both unreachable: as replica-only \| RL-1(c) \| | Both unreachable: log ops at W-67's confirmed and unconfirmed replica cuts; captures and recall as replica-only \| RL-1(c), W-66, W-67 \| |
| Evidence, C-14.5-14 | every step an `archive_copy` entry and inventory row \| BK-2 \| | every recorded copy transition an `archive_copy` entry and inventory row; a refused or interrupted attempt in the attempt record \| BK-2, W-66 \| |
| Evidence, C-14.5-16 | shutdown bound, deletion trigger, manual run \| BK-7, BK-5 \| | shutdown bound with its attempt shown as failed or interrupted, deletion trigger, manual run \| BK-7, BK-5, W-66 \| |
| Evidence, C-14.5-17 | including the L0 line within budget \| BK-6 \| | including the L0 line within budget; the latest attempt apart from the last verified success and current protection \| BK-6, W-66 \| |
| Evidence, C-14.4-32 | other arguments are `idempotency_conflict` \| BK-10 (g) \| | other arguments are `idempotency_conflict`; delivery of R and a blocked child follow §14.2 \| BK-10 (g), W-66 \| |
| Evidence, C-14.5-8 | Staging beyond the disk reserve fails `archive_failed{disk_reserve}`; no record changes \| | Staging beyond the disk reserve fails `archive_failed{disk_reserve}` before target work and without a copy transition \| |
| Amendment 13, evidence, C-6.2-8 | RETRY-1(c) checks both the receipt and the unlogged cut-gap case | RETRY-1(c) checks both the receipt and the unlogged cut-gap case. W-66 checks the unsealed result of a deletion, the blocked opening and late sealing under the same binding |
| Evidence, C-15-10 | KMS down: `payload_unavailable{kms}`; barriers apply; incomplete purge reported \| KMS-1 \| | KMS down: `payload_unavailable{reason:kms}`; barriers apply; apply §14.2's prerequisite rule to live decisions; incomplete purge reported \| KMS-1, W-66 \| |
| Evidence, C-18-22 | \| C-18-22 \| `barrier_deadline_failed` \| T02 \| | \| C-18-22 \| `barrier_deadline_failed` \| T02, W-66 \| |
| Evidence, C-18-26 | \| C-18-26 \| `recovery_log_unavailable{pending, request_id}` \| RL-1(a) \| | \| C-18-26 \| `recovery_log_unavailable`, with the fields of §14.2 \| RL-1(a), W-66, W-67 \| |
| Evidence, C-18-33 | \| C-18-33 \| `payload_unavailable{reason}` \| C-2, KMS-1 \| | \| C-18-33 \| `payload_unavailable{reason}` \| C-2, KMS-1, W-66 \| |

Evidence §4.10 adds:

> | W-66 | §§6.2, 12.3, 13.2, 14.2 to 14.5, 15, 18; KMS-1, RL-1, RETRY-1, Q4-1, X22, BK-2, BK-6, BK-10, C-6.2-8, C-12.3-5, C-13.2-14, C-14.2-9, -10, -13, C-14.3-7, -9, C-14.4-32, C-14.5-14, -16, -17, C-15-10, C-18-22, -26, -33 | A change during an outage | **Cases.** `correct`, `redact`, `set_session_grant`, `delete_confirm` and the controller's multipart barrier from Q4-1 (l); the key store, the log copy and the data replica down alone, in pairs and all three. Name the operation, prior durable facts and first required blocked step for each reachable case. Install each fault only after the named earlier steps are proven. For a later fault that cannot be reached yet, assert no reach and then remove the earlier blocker. Compare the actual wire reply and durable state against the independent expected phase. Observe live replies before releasing a held append. Use separate killed runs for restart state. With a part but no operation entry, and with an unresolved append, omit the pending pair and any unproved outcome. With a proved authenticated entry and outstanding decision, require the pending pair even when the other copy is missing. After proven rollback and absence allow one new entry; after a present entry allow zero extra entries. Show zero effects for a void and one total effect for a successful request. Overlap a same-ID retry with a delayed append. Require conflict for changed arguments. Withdraw the operation right on a matching retry while retaining read access and require neither phase nor result disclosure. **Order.** With all required copies usable, stall sealing for a logged archive, an unrelated grant and an unrelated cancellation in separate runs. An otherwise eligible deletion commits and takes effect once, including across ordinary restart and restore. In a separate run admit a timely cancellation of that very deletion, stall its sealing and cross its due time. No barrier or purge may start while the cancellation is open or after it succeeds. Show that an earlier grant affecting the barrier's authority is rechecked before any effect. Keep copy accounting conservative. **Decision.** Leave only the committed result unreadable while a healthy log can finish the decision. No additional unwrap is needed to finish that decision. **Fences.** For deletion and separately for correction or redaction, put a prior right in `sending` or `uncertain`. In separate runs hold a sender and a worker across the actual barrier commit, with the decision append still blocked at two seconds. Read the deadline reply before unblocking the append. Retry before and after clearance and restart with no fresh deadline, no early completion and no second effect. Keep an on-time control and the independent worker-fence control from Amendment 4. Fail the dependency immediately after a proven barrier commit and hold the fence across the original deadline. Observe no premature dependency reply and the exact deadline envelope. After clearance, verify the remaining dependency reply. **Results.** Use a non-bulk confirmation and, separately, an already due scheduled deletion whose controller commits the barrier. A confirmation that only schedules is a negative control. Fail only the sealing. For both barrier paths, crash before and after the canonical transaction and before and after the decision. Check that any committed restriction survives independent of the key store and the marker is atomic with it. Assert the exact delivery refusal and permitted fields. Retry with a different logical request using an already confirmed preview as a negative control for a new barrier. Corrupt or withhold the bound proof independently. The controller has no live client reply; observe its durable result and retry the same controller binding, and use the confirmation for the live wire check. Change lifecycle status before sealing to catch a substituted status. From separate restored copies retry a surviving unsealed row, a surviving sealed row whose opening is blocked, and a proved missing row. Only the third gives the missing-since-restore receipt. For R and its child run BK-10 (g). **Archive.** Inject the seal fault through the real writer, separately at the first record of a run, at `current` after the ordinary verification, and at the record of a removal. Start with both an empty and a seeded target. Kill separately before the failure is recorded, after the entry, after move but before current, and after unlink but before removal is recorded. After restart check the actual bytes, name claims, durable attempt, current protection and deletion copy listing. Require a real verified predecessor until the new current decision is durable. At a missing scope key require `payload_unavailable{reason:key}`, and at an outage require `payload_unavailable{reason:kms}`. Before append omit both pending fields. After append check the admitted cut separately. After repair exercise both completed transition and safe cleanup. Mutants: `pending` left out; `pending` before the entry or on a part alone; an outcome before independent evidence of it; the log error instead of the passed deadline; a dependency error while a fence is open before the deadline; a result field in the clear; a later status sealed as the result; R's phase given for the child; an archive entry written after its result failed to seal; a barrier that waits for an unrelated open entry; a barrier that overtakes its own cancellation; a cancellation voided by the due time; a failed or interrupted attempt missing from the protection statement; a copy of doubtful presence counted as protection |
> | W-67 | §§14.2, 14.3, 18; W-39, RL-1, C-14.3-7, -9, C-18-26 | A change while the data replica is out | Name the operation, prior durable facts and first required blocked step for each reachable case. Install each fault only after the named earlier steps are proven. Split the post-commit cases. In one, confirm replica durability before taking replica service away and finish the decision on the healthy log. Then fault the log separately at that cut and require `recovery_log_unavailable` with the pending pair for the authorized admitted request while its decision is outstanding. With replica durability unconfirmed, require `replica_unavailable` and no durable decision. For the replica-confirmed cut independently prove the log decision can complete while the result still cannot be released. Require no acknowledgement and no protected details when the release record cannot commit. Capture and the post-restore gate expose neither pending field. Compare the actual wire reply and durable state against the independent expected phase. Keep W-39's log-copy-only control with recall still served and test the correction under the authenticated-entry rule. The fence and retry checks of W-66 apply. Mutants that always emit pending, omit the request ID, or wait for the data replica when only the independent log decision remains must fail |

*Kept and shown:* how far a change came, in the reply; the mark that a deletion's result still waits to be sealed; one attempt record for each backup attempt and target, without content, and in the status the failed or interrupted attempt apart from the last verified success. *For* the owner or an agent: "Did it take effect? Send again? Do I have a backup?" *Ordered:* for corrections and deletions yes (core §17.2), and the failed attempt (core §12.7); the rest goes with the vote.

## Why no result needs an exception to sealing

- **Archive copies.** The result is sealed before the entry, so a failure there leaves neither an entry nor a row, and an earlier copy goes only after the new one's decision is durable. What the ratified text did not say is said now: where a failure is kept that has no entry and no row, what a crash leaves behind in the status, and that a copy of doubtful presence stays listed for deletions but does not count as protection.
- **Deletions.** §15 and KMS-1 already let the barrier commit. Its result is fixed at that moment: its number and `requested`. So only a mark is needed, and the result is sealed later from the bound entry.
- **Receipts that earlier code left in the clear** get no rule. An upgrade refuses them today, and that stays.

## The read-through

I read §§6.2, 12.3, 12.6, 13.2, 14.1 to 14.5, 15 and 18, KMS-1, W-66, W-67 and the other changed rows from the start as they stand with Amendments 4, 8, 9, 12, 13 and this one, as the one who has to build them. There is one vote, so there is one resulting text. What I found and settled:

- **§6.2 asked for a complete sealed result of every operation.** It now names the one exception.
- **Two sentences on the unsealed deletion disagreed:** one allowed "just" the two result fields, the other also the request ID and the outcome. The second holds.
- **§14.5 made every failure a log entry,** and the disk reserve changed "no record". Both now speak of copy transitions, and the attempt record takes the rest.
- **BK-10 (g) asked for a result record that its restored snapshot cannot hold.** It now separates the surviving result from the receipt.
- **A cancellation that arrived in time** is not refused because the due time passed while it was blocked. §12.6's `deletion_too_late` is for a call that comes after that time.
- **RL-1 (n)** keeps its two dependent entries, and T02 (b) its check of the original result. X22 keeps position order for the blocked copy.
- **Left open:** SC-P36R-01, F-B29-01 and F-B11-05, as the head says.

## Limits: what is not proved

- I ran no product test and measured nothing. W-66 and W-67 have not run. What I say of the code I read in the working tree.
- The working code settles every earlier open entry first and seals after the entry. It needs both repairs for this text.
- **At a start with the key store out** §14.2 still decides every open entry before the instance serves. The ordering rule speaks of live decisions. A start can therefore wait, with nothing served.
- Where the attempt record is stored is left to the builder. If it cannot be written, no target work begins.
- A cancellation that the key store blocks holds its deletion for as long as the outage lasts. The targets of a scheduled deletion are served meanwhile, as before it (§12.6).
- A scope key that is lost for good ends the recording of backups. The status then keeps showing the failed attempt.
- Deferred sealing is for an outage only. In the working code a deletion whose result cannot be sealed because its scope key is missing does not commit. No text that I read settles that case, and this one does not change it.
- T04, X12 and U4 remain open on a replacement surviving only in another copy. This amendment makes no new copy eligible. D-223 question 2 and its required D4 and evidence texts own donor qualification.
- Outside this vote: Amendment 2's retry allowance (F-A2-12); keys or opened texts held for more than a minute (core question 4).
- What would reopen it: a rule of the core that forbids a decision to pass an earlier open entry; a reply that an agent needs in an outage and that these fields do not give.

**Not word for word, for Codex to check.** Everything else in the review's quotation marks stands as written, at the place that it names.

| Finding | What differs, and why |
| --- | --- |
| F-A14C-01 | Would stand twice: the ordering cases stand in W-66, and KMS-1 names them. "Add the same pointer" uses the sentence "apply §14.2's prerequisite rule to live decisions" |
| -02 | Would contradict: the old sentence "Every write, …" stays, with "recorded" added, behind the two new ones. §14.5's "no record changes", "the attempt is recorded as failed" and "compute it from … the inventory", and C-14.5-8, are fitted to the attempt record. The heading in §14.5 is mine. The distinction in the shutdown trigger, BK-2, BK-6 and the C-rows is in my words, since the review gives none |
| -03 | Would stand twice: in §6.2 only the first sentence on the marker; all three stand in §14.2 step 3. Would contradict: "with just those authorized result fields" now names the delivery details too. Dropped as said by the new sentences: what the result is, "On retry seal that same result", and the pointer to deletion status |
| -04 | Would stand twice: the first half of the test is in W-66, the second in W-67, and W-67 runs the fence checks of W-66. The pointer stands at all four places, so the sentence on "pending" in §14.2 is gone. "Otherwise omit both fields" is gone, since "if and only if" says it |
| -05 | Would stand twice: the checks of R and its child stand in BK-10 (g), and C-14.4-32 names it; the sentence on a refused child stands in BK-10 (i), which C-14.4-34 names. BK-10 (g)'s old outcome is fitted in my words. Q4-1 (l) gets one sentence more, since the controller has no live reply |
| -06 | "(recommended)" is added, because you should see what I advise, and two sentences say what the key service and the second machine hold. The deletion behind an earlier change moved from "Still open" to "Yes", with what remains. That the code does otherwise today stands under "No or blank", so its last sentence reads "Both need repair" |

**Mine besides:** the headings; the lists of mutants; the section on sealing; the cells of §14.3 for one service.

## Change map: draft 3 to draft 4

| Finding | Where |
| --- | --- |
| F-A14C-01 | §14.2 ‘More than one service’, outage of the log copy; §14.5, disable; KMS-1, X22, C-14.2-10, -13, C-15-10, W-66 |
| -02 | §14.5, six places; BK-2, BK-6, C-14.5-8, -14, -16, -17, W-66 |
| -03 | §§6.2, 12.6, 14.1, 14.2 step 3 and ‘A result that cannot be sealed or opened’; W-66 |
| -04 | §§12.3, 13.2, 14.2 ‘The refusal’ and ‘The deadline’, 18; Amendment 4; T02 (b), W-66, W-67 |
| -05 | §14.4 step 3; W-39, RL-1, Q4-1, BK-10, C-14.2-11, C-14.3-7 to -9, C-14.4-32 |
| -06 | "For you" |
| -07 | Kept as it says |

## Lineage

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md` | `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad` |
| `UPMS_Owner_Ratification_D4_0_85_Amendment_13_2026-12-25.md` | `7727928c6a890931cb8b13a1dfa5d6361ae5593c8eaa7ad2aa69e2bb22016ef5` |
| `UPMS_D4_0_85_Amendment_13_Sol_Review_1_2026-12-25.md` | `1fc9f07baa3e26bdab3ae3a53ed405a1bd35f73a8636127976ec05d5c1eeb214` |
| `UPMS_D4_0_85_Amendment_13_Draft_2_2026-12-25.md` | `f2b87327e2f2c80ab09834a837eedeb4ee8629f28c158e8a1a6ffba67bfa0f67` |
| `UPMS_D4_0_85_Amendment_13_Sol_Review_2_2026-12-25.md` | `439e208030e60a53d6b08550ee475194df3aa525e1d24fc74980633193f53e18` |
| `UPMS_Increment_16c_Boost_P37R3_Sol_Review_2026-12-25.md` | `3bc802624d6acb9ee6709fa0ab270ed175a7634c1af20bb6acc17ccdad420610` |
| `UPMS_D4_0_85_Amendment_14_Draft_1_2026-12-25.md` | `52a06ccc58667af40dade9d5471f816b5ec381169ec7fa936cf8d19505433fba` |
| `UPMS_D4_0_85_Amendment_14_Sol_Review_1_2026-12-25.md` | `ac60792eabcca234b32a6b4e4645dfada36594b2c387f21ee6db5e03c268a465` |
| `UPMS_D4_0_85_Amendment_14_Draft_2_2026-12-25.md` | `458301ed8ee02476a1600001f2c378a0c6aa652607d44ba9d3b473747129c001` |
| `UPMS_D4_0_85_Amendment_14_Sol_Review_2_2026-12-25.md` | `f6eae5db0908e11dd35e3121a509111fb74c51058a92c2a4a0badae97596aa37` |
| `UPMS_D4_0_85_Amendment_14_Draft_3_2026-12-25.md` | `21aa72de68b02b744d3ee30b9b8434578220e78a82b5a803fe713c2b649a6ee7` |
| `UPMS_D4_0_85_Amendment_14_Sol_Review_3_2026-12-25.md` | `b027c939eefe76b939bd9dddd5548cbc5de28b774e5649f88af10667e10dcae1` |
