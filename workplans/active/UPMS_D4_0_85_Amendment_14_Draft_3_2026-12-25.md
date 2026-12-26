# D4 0.85 · Amendment 14, draft 3: an outage during a change

25 December 2026 · Written by Claude (AI, Opus 5.6), the new rules mostly in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

One vote (9 A), for future code.

"Key store": holds the keys to your texts. "Change record": lists changes before they take effect.

**During a change the key store, or the change record or data copy on your second machine, stops answering. What should you be told?**

**Yes (recommended).** The step that is blocked, and only what is certain and you may see. Repeat with the same request number, details and sign-in. If the program cannot tell whether it started, the repeat may wait. If a final answer is saved, you ask for that.

**The price.** A change can take effect before you get an answer. If older answers or keys are still in use after two seconds, the program reports a missed deadline and keeps the restriction. Parts already sent can still reach someone. After a restore, the old answer may be only a short record. If the restore lost an unrecorded change and its request number, the repeat can run as new. Without the key store, no backup counts as finished. The status shows a failed attempt and may list a backup already removed. The next run after repair counts the backup or replaces it. How often is not measured.

**No or blank.** Today's rules can call a change waiting before it is recorded, and are silent on backups without the key store.

**Still open either way.** A deletion can wait behind an earlier change that the key store blocks. The backup before a restore can settle unfinished changes. A passing failure during it can close part of your memory or count as loss. A cleaned text kept only in another copy can be called lost.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence. Nothing here is needed for the vote. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13 (D-209 to D-212, D-214 to D-216, D-219 to D-222, D-224, D-225). The five rules of the core's amendment (D-223) are not in use yet, and nothing here uses them. No file is edited.

**"Old" and "New", or a row of a table "Small places":** the old text stands exactly once in the named file, and no accepted amendment replaces it. Three places name Amendment 13: they change words that D-225 put into D4 and evidence. In a table row `\|` is the character `|`.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§14.2, 14.3, 14.4 step 3, 14.5, 15, 18 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | KMS-1, RL-1, RETRY-1, Q4-1, BK-2, BK-10, C-12.3-5, C-13.2-14, C-14.2-9, C-14.3-7, -9, C-14.5-14, C-15-10, C-18-22, -26, -33; the new rows W-66 and W-67 in §4.10 |
| `UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md` | `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad` | its words in §14.2 (outage), §18 and C-6.2-8 |
| `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` | its rows `payload_unavailable` and `replica_unavailable`, and W-39 |

Read with them, unchanged: `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md`, `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485`, its two fences; `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md`, `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03`, its §5.4 on the publication check.

**What is stored as a result, and what a retry gets,** is settled by Text S of Amendment 13 (§§6.2, 13.1, 14.2). Nothing here repeats it.

**Scientific record: none material,** because these are rules for access and recovery; no meaning of D1 or method of D2 changes.

**SERIOUS CHALLENGE F-B33-01** (§§6.2 and 15 ask for sealed results; the working code keeps results of archive copies and deletions in the clear while the key store is out). Draft 2 asked for an exception. This draft asks for none: the ratified text stands, and the code needs a repair, with either answer. **SC-P36R-01** (the safety start of §14.2 against U4), **F-B29-01** (§14.4 step 3 treats a passing outage like a row that can never be read) and **F-B11-05** (which other copies may supply a lost text) stay open with either answer. The first two are the subject of Amendment 17.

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
> On a dependency refusal include both `pending:true` and the request ID only if an authorized matching entry is authenticated and its required decision is still outstanding. Otherwise omit both fields from the refusal details. The protocol reply identifier is separate. An authorized matching entry still awaiting a decision without a dependency refusal returns `pending` with its request ID. Disclose an `outcome` only if independently established for that binding and currently authorized. The separate request ID on a blocked result opening identifies delivery of an already decided result.
>
> **The deadline.** Track both applicable fences from the barrier commit while resolving decisions and delivery. If either fence is unfinished at the original two-second deadline, return `barrier_deadline_failed` without waiting for an append or result read. A retry with that deadline past and a fence still unfinished gets the same refusal without another wait. Once both fences are proved clear, apply the remaining decision and delivery checks on retry. Keep the restriction throughout. Pending in the fence rules (§§12.3, 13.2, Amendment 4, T02) describes unfinished work. Wire fields follow this section.
>
> **More than one service.** Apply §§14.4–14.6 and the post-restore gate first. Honor authorized disable only under §14.5. A local commit alone does not prove required replica durability. A decision cannot proceed without that proof while the replica is required. Once durability and the decision facts are established, finish the decision on a usable log without waiting for a replica or result read that the decision does not need. A void still needs its own durable reason and receipt.
>
> **A result that cannot be sealed or opened.** No result is kept in the clear. Only a typed key-store outage at result sealing for a committed `deletion_barrier` lets the operation commit before its result is sealed (§15). A schedule or cancellation alone does not qualify. Under the original binding and result and receipt identities, the result record then says only that its result is not sealed yet. The result is the original `deletion_id` and the `status` that this commit gave. Both follow from the bound log entry, never from the deletion's later state. After the decisions are durable and both fences clear, if the result is still unsealed return `payload_unavailable{reason:kms}` with just those authorized result fields and `result_available:false`. This is a delivery refusal and carries no operation acknowledgement. On retry seal that same result under its original identity. If sealing is then blocked for a different reason, report that cause. Later deletion progress is read through deletion status.
>
> For a surviving decided result blocked at opening, report the applicable cause, `result_available:false`, and the authorized request ID and independently established outcome where known. Only established absence since restore gives the §14.4 missing-result receipt. Inaccessible and unsealed surviving rows follow the applicable refusal above.
>
> **Existence by authenticated presence.** An entry exists if

Old (D4 §14.5, "Copy policy and inventory"):
> with retention `unknown`, it stays `provider_held` until the owner attests otherwise.

New:
> with retention `unknown`, it stays `provider_held` until the owner attests otherwise.
>
> **A transition whose result cannot be sealed** is refused before its log entry, with that cause (§14.2). The inventory keeps the copy's last recorded state. Once sealing works again, the next run makes the transition or ends the copy as after an interrupted run. An entry already in the log stays open until its result can be sealed. The next run settles it first, and no deletion barrier waits for it (§15). Until a later attempt is recorded, the protection statement shows the refusal as the latest attempt, failed (core §12.7).

Small places:

| Place | Old | New |
| --- | --- | --- |
| D4 §14.2, outage of the log copy | the caller gets `recovery_log_unavailable{pending, request_id}`, which is not an acknowledgement. | the caller gets the reply of ‘The refusal’ below, which is not an acknowledgement. |
| D4 §14.2, outage of the log copy | commit and serve as usual, subject to the data replica (§14.3). | continue only if their own durability, key access and release rules allow it (§§13, 14.3 and 15). |
| Amendment 13, D4 §14.2, outage of the log copy | A retry with the same `request_id` follows §6.2. While a known entry is unresolved, return `pending` under current authority. After log resolution, apply §§6.2, 13.1 and 13.2. | Same-request retry follows §6.2 and ‘The refusal’. A fence or delivery failure does not change the operation result. |
| D4 §14.3, log copy only | \| `pending`, never acknowledged until resolved \| | \| Follow §14.2; never acknowledged until resolved \| |
| D4 §14.3, data replica only | Wait or fail: their canonical commit needs the replica | Follow §14.2; their canonical commit needs the replica |
| D4 §14.3, both | \| Both (for example a shared transport) \| As above \| As above \| As above \| | \| Both (for example a shared transport) \| Follow §14.2 \| As in data-replica-only outage \| As in data-replica-only outage \| |
| D4 §14.4 step 3, "Both choices" | A retry of R with the same arguments returns R's result; with other arguments, it is `idempotency_conflict` (§6.2). | A retry of R uses §6.2 and §§13.1, 13.2 and 14.2. Different logical arguments for the same request ID conflict. Each receipt or disposition that this step returns on a repeat is delivered under current authorization and the delivery rules of §§6.2, 13.1, 13.2 and 14.2. |
| D4 §14.4 step 3, `--reissue` | A crash before or after it leaves the disposition in force, and the new request is retried by its own identity. | A crash before or after it leaves the disposition in force, and the new request is retried by its own identity. On interruption, apply §14.2 to the binding of the step actually blocked. Proof about R does not establish admission, outcome or fences for the new request. A refusal of that request does not undo a durable disposition. |
| D4 §14.4 step 3, last paragraph | returns the original result record when it survives; when it is missing since restore, the retry returns the receipt | returns the original result record when it survives. Deliver it if available under §§6.2, 13.1 and 13.2. A blocked opening follows §14.2. Use the missing-since-restore receipt only on established absence: the retry then returns the receipt |
| D4 §15 | return `payload_unavailable{kms}`; barriers still apply; | return `payload_unavailable{reason:kms}`; barriers still apply; log-writing requests follow §14.2; |
| D4 §18 | \| `barrier_deadline_failed` \| §13.2 \| | \| `barrier_deadline_failed` \| §13.2. §14.2 gives the fields and precedence \| |
| D4 §18 | \| `recovery_log_unavailable{pending, request_id}` \| | \| `recovery_log_unavailable` \| |
| Amendment 13, D4 §18 | This is not an acknowledgement. Same-request retry follows §§6.2 and 14.2. | This is not an acknowledgement. Same-request retry follows §§6.2 and 14.2. `pending` is a provisional status (§14.2). §14.2 governs the optional fields and deadline precedence. |
| Amendment 9, A2, §18 | §8.2, §15. Also a capture that the language identifier did not serve: | §8.2, §15. For a blocked result, §14.2 gives the fields and precedence. Also a capture that the language identifier did not serve: |
| Amendment 9, A9, §18 | (§8.2, §14.3). Also, after a restore | (§8.2, §14.3). Also a log-writing request that the data replica blocks (§14.2). Also, after a restore |
| Amendment 9, W-39 | a correction gets `recovery_log_unavailable{pending, request_id}` | a correction gets `recovery_log_unavailable`. Run the corresponding live W-66 or W-67 request with its earlier durable facts established. Compare exact fields, including required omissions. Keep the capture and release controls under their own dependencies |
| Evidence, KMS-1 | return `payload_unavailable{kms}`; the barrier still commits and is enforced; purge reports incomplete work; | return `payload_unavailable{reason:kms}`. With log and required data durability usable, the deletion barrier commits and is enforced and incomplete purge is reported. For the deletion's unsealed result, result opening and missing-result branches run W-66. Then, |
| Evidence, RL-1 (a) to (c) | (a) log-writing operations return `pending` and are never acknowledged; | (a) to (c) no log-writing operation is acknowledged while blocked. Run the corresponding live W-66 or W-67 request with its earlier durable facts established. Compare exact fields, including required omissions. Keep the capture and release controls under their own dependencies. (a) |
| Evidence, RL-1 (k) | the stored retry result is that error, | the interrupted void-decision reply before repair follows §14.2, the stored retry result is that error, |
| Evidence, RETRY-1 (b) | (b) returns `pending`; | (b) run both a resolver still working without a dependency refusal, which returns `pending` with the request ID, and an authenticated pending entry with a dependency refusal, as in W-66 or W-67. Compare exact fields, including required omissions; |
| Evidence, Q4-1 (l) | the entry is not appended before every part is durable in both copies. | the entry is not appended before every part is durable in both copies. Run the corresponding live W-66 request with its earlier durable facts established. Compare exact fields, including required omissions. |
| Evidence, BK-2 | At the reserve: `archive_failed{disk_reserve}`, with no record changed. | At the reserve: `archive_failed{disk_reserve}`, with no record changed. Use W-66 for a transition whose result cannot be sealed. |
| Evidence, BK-10 (g) | then with O2 as its target, then with the choice `reissue`. | then with O2 as its target, then with the choice `reissue`. For interrupted live delivery and reissue admission use W-66. |
| Evidence, C-12.3-5 | stuck right gives `barrier_deadline_failed`, pending \| T02 \| | stuck right: deadline refusal and unfinished fence under §§13.2 and 14.2 \| T02, W-66 \| |
| Evidence, C-13.2-14 | Right still sending/uncertain at deadline: `barrier_deadline_failed`, pending, not acknowledged \| T02(b), T02(d) \| | Right still sending/uncertain at deadline: deadline refusal and unfinished fence under §§13.2 and 14.2, not acknowledged \| T02(b), T02(d), W-66 \| |
| Evidence, C-14.2-9 | Off-site no ack within 5 s: `recovery_log_unavailable{pending, request_id}` \| RL-1(a) \| | Off-site no ack within 5 s gives the §14.2 log refusal, subject to the barrier deadline taking priority. Compare exact fields, including required omissions \| RL-1(a), W-66 \| |
| Evidence, C-14.3-7 | Log-copy-only outage: log ops pending; captures and recall continue \| RL-1(a) \| | Log-copy-only outage: log ops follow §14.2; captures and recall continue \| RL-1(a), W-66, W-67 \| |
| Evidence, C-14.3-9 | Both unreachable: as replica-only \| RL-1(c) \| | Both unreachable: log ops follow §14.2; captures and recall as replica-only \| RL-1(c), W-66, W-67 \| |
| Evidence, C-14.5-14 | every step an `archive_copy` entry and inventory row \| BK-2 \| | every step an `archive_copy` entry and inventory row; one whose result cannot be sealed is refused before its entry and shown as a failed attempt \| BK-2, W-66 \| |
| Amendment 13, evidence, C-6.2-8 | RETRY-1(c) checks both the receipt and the unlogged cut-gap case | RETRY-1(c) checks both the receipt and the unlogged cut-gap case. W-66 checks the unsealed result of a deletion, the blocked opening and late sealing under the same binding |
| Evidence, C-15-10 | KMS down: `payload_unavailable{kms}`; barriers apply; incomplete purge reported \| KMS-1 \| | KMS down: `payload_unavailable{reason:kms}`; barriers apply; incomplete purge reported \| KMS-1, W-66 \| |
| Evidence, C-18-22 | \| C-18-22 \| `barrier_deadline_failed` \| T02 \| | \| C-18-22 \| `barrier_deadline_failed` \| T02, W-66 \| |
| Evidence, C-18-26 | \| C-18-26 \| `recovery_log_unavailable{pending, request_id}` \| RL-1(a) \| | \| C-18-26 \| `recovery_log_unavailable`, with the fields of §14.2 \| RL-1(a), W-66, W-67 \| |
| Evidence, C-18-33 | \| C-18-33 \| `payload_unavailable{reason}` \| C-2, KMS-1 \| | \| C-18-33 \| `payload_unavailable{reason}` \| C-2, KMS-1, W-66 \| |

Evidence §4.10 adds:

> | W-66 | §§6.2, 12.3, 13.2, 14.2 to 14.5, 15, 18; KMS-1, RL-1, RETRY-1, Q4-1, BK-2, BK-10, C-6.2-8, C-12.3-5, C-13.2-14, C-14.2-9, C-14.3-7, -9, C-14.5-14, C-15-10, C-18-22, -26, -33 | A change during an outage | **Cases.** `correct`, `redact`, `set_session_grant` and `delete_confirm`; the key store, the log copy and the data replica down alone, in pairs and all three. Name the operation, prior durable facts and first required blocked step for each reachable case. Install each fault only after the named earlier steps are proven. For a later fault that cannot be reached yet, assert no reach and then remove the earlier blocker. Compare the actual wire reply and durable state against the independent expected phase. Observe live replies before releasing a held append. Use separate killed runs for restart state. With a part but no operation entry, and with an unresolved append, omit the pending pair and any unproved outcome. With a proved authenticated entry and outstanding decision, require the pending pair even when the other copy is missing. After proven rollback and absence allow one new entry; after a present entry allow zero extra entries. Show zero effects for a void and one total effect for a successful request. Overlap a same-ID retry with a delayed append. Require conflict for changed arguments. Withdraw the operation right on a matching retry while retaining read access and require neither phase nor result disclosure. **Decision.** Leave only the committed result unreadable while a healthy log can finish the decision. No additional unwrap is needed to finish that decision. **Fences.** For deletion and separately for correction or redaction, put a prior right in `sending` or `uncertain`. In separate runs hold a sender and a worker across the actual barrier commit, with the decision append still blocked at two seconds. Read the deadline reply before unblocking the append. Retry before and after clearance and restart with no fresh deadline, no early completion and no second effect. Keep an on-time control and the independent worker-fence control from Amendment 4. **Results.** Use a non-bulk confirmation and, separately, an already due scheduled deletion whose controller commits the barrier. A confirmation that only schedules is a negative control. Fail only the sealing: the result record holds no part of the result, then the sealed result under the same identity. Change lifecycle status before sealing to catch a substituted status. From separate restored copies retry a surviving unsealed row, a surviving sealed row whose opening is blocked, and a proved missing row. Only the third gives the missing-since-restore receipt. Also interrupt delivery of R after both decisions and refuse an unadmitted reissue child without using R's phase as the child's. **Archive.** On a target with one recorded archive, inject the seal fault through the real writer, separately at the first record of a run, at `current` after the ordinary verification, and at the record of a removal. Require the cause without pending fields, no log entry, no changed row, nothing in the clear, and the failed attempt with its cause in the protection statement. A missing scope key gives the same with its own cause. Repair and run: every copy that the fault met has its transition or ended as after an interrupted run, and one complete archive was `current` throughout. Separately let the fault begin once the entry is durable: a deletion barrier behind it commits, and the next run settles the entry before it touches a target. Mutants: `pending` left out; `pending` before the entry or on a part alone; an outcome before independent evidence of it; the log error instead of the passed deadline; a result field in the clear; a later status sealed as the result; R's phase given for the child; an archive entry written although its result cannot be sealed; a barrier that waits for that entry; a refused attempt missing from the protection statement |
> | W-67 | §§14.2, 14.3, 18; W-39, RL-1, C-14.3-7, -9, C-18-26 | A change while the data replica is out | Name the operation, prior durable facts and first required blocked step for each reachable case. Install each fault only after the named earlier steps are proven. Split the post-commit cases. In one, confirm replica durability before taking replica service away and finish the decision on the healthy log. Then fault the log separately at that cut and require `recovery_log_unavailable` with the pending pair for the authorized admitted request while its decision is outstanding. With replica durability unconfirmed, require `replica_unavailable` and no durable decision. Capture and the post-restore gate expose neither pending field. Compare the actual wire reply and durable state against the independent expected phase. Keep W-39's log-copy-only control with recall still served and test the correction under the authenticated-entry rule. The retry checks of W-66 apply. Mutants that always emit pending, omit the request ID, or wait for the data replica when only the independent log decision remains must fail |

*Kept and shown:* how far a change came, in the reply; that a deletion's result is not sealed yet; a refused backup attempt, in the status. *For* the owner or an agent: "Did it take effect? Send again? Do I have a backup?" *Ordered:* for corrections and deletions yes (core §17.2), and the failed attempt (core §12.7); the rest goes with the vote.

## Why no result needs an exception to sealing

- **Archive copies.** A refused transition leaves what a crash at the same point leaves, and §14.5 and BK-2 already provide for that: an earlier copy goes only after the new one is recorded `current`, and after a crash a retry publishes. In the working code the inventory also names what a copy may write before anything is written, and the next run cleans up. Three things did not follow from the ratified text, and the new paragraph says them. An entry in the log ahead of a deletion would hold up its barrier, so the refusal comes before the entry. The next run would act on a state that an open entry is about to change. And the owner would not hear of the failure, which core §12.7 requires. Refusing at the disk reserve without a record is ratified practice (§14.5).
- **Deletions.** §15 and KMS-1 already let the barrier commit. The deletion's row (§5.2) already holds its number and state. So the result can be sealed later from the log entry, and no copy of it is needed.
- **Receipts that earlier code left in the clear** get no rule: no instance with real data runs, and an upgrade refuses them today.

## The read-through

I read §§6.2, 12.3, 13.2, 14.2 to 14.5, 15 and 18 and the changed evidence rows as they stand with Amendments 4, 8, 9, 12, 13 and this one. There is one vote, so there is one resulting text.

- **With Text S.** Its rule on the stored result keeps every word. Its short retry sentence in §14.2 said "return `pending`" for every known open entry, also where a dependency error or a passed deadline must be told; that sentence is replaced. C-14.2-12 and X22 keep D-225's wording.
- **With §14.4.** Only reply and retry rules for live requests change here. The replay, safety-copy and hold-exit rules remain for the later text.
- **Left open:** SC-P36R-01, F-B29-01 and F-B11-05, as the head says.

## Limits: what is not proved

- I ran no product test and measured nothing. W-66 and W-67 have not run. What I say of the code I read in the working tree.
- **An earlier open entry of another kind.** The working code settles every earlier open entry before a new log-writing request. So a grant change or a cancellation that the key store holds up after its entry also holds up a later deletion, although §15 and KMS-1 say that barriers still apply. I exempt only archive copies. A general exemption would be wrong: a deletion could then overtake its own logged cancellation. The texts do not settle this, and this amendment leaves it open.
- While the key store is out, the inventory can name as `current` a copy whose file is already deleted or missing, since that change is not recorded either. For deletion accounting this errs on the safe side: a copy is listed too long, never too short.
- A finished archive whose `current` record was refused may be deleted and built again by the next run; the working code does so. Restore can still find it on the target until then.
- A scope key that is lost for good ends the recording of backups. The status then keeps showing the failed attempt.
- T04, X12 and U4 remain open on a replacement surviving only in another copy. This amendment makes no new copy eligible. D-223 question 2 and its required D4 and evidence texts own donor qualification.
- Outside this vote: Amendment 2's retry allowance (F-A2-12); keys or opened texts held for more than a minute (core question 4).
- What would reopen it: a reply that an agent needs in an outage and that these fields do not give; a need to use an archive before its state can be recorded.

**Not word for word, for Codex to check:**

| Finding | What differs, and why |
| --- | --- |
| F-A14B-01 | The qualification of the three replies in §14.4 step 3 stands once, for "each receipt or disposition that this step returns on a repeat", instead of three times |
| -02 | "Pending describes unfinished work" stands once, in §14.2, with the four places named, instead of being added at each. The two §18 sentences are shortened to their row |
| -03 | "Keep exactly two clear result fields" and "atomically remove the live clear floor" are gone: nothing is kept in the clear. New: "No result is kept in the clear", the record's note, and where the two values come from. "A floor preserved by restore follows these same rules" is covered by "unsealed surviving rows". "Deliver under §12.6 and the current release rules" is left out; the head of §14.2 says it. "Keep the single two-second deadline" and "without using the floor as a complete result" went for the same reasons |
| -04 | Whole finding left out with the exception; §14.5 has the smaller rule. The places in §6.2, Amendment 8 and §14.1 are no longer needed |
| -05 | The archive part tests the smaller rule. The upgrade part, U5 and C-18-29 went with the exception. W-66 is named in BK-10 (g), which C-14.4-32 names, and not in the rows C-14.4-32 and -34, which Amendment 17 changes. The two sentences for the evidence rows are not repeated where a row names W-66 |
| -06 | The sentences on unencrypted answers are gone. Shortened to fit 280 words. "Recommended" stays, because you should see what I advise. New: the backup sentences, the end of "No or blank", and the first sentence under "Still open" |

**Mine besides:** the headings; the paragraph in §14.5; the section on sealing; the cells of §14.3 for one service; the pointer in §15; the list of mutants.

## Change map: draft 2 to draft 3

| Finding | Where |
| --- | --- |
| F-A14B-01 | §14.2, its head; §14.4 step 3; W-66, BK-10; read-through |
| -02 | §14.2 ‘The refusal’, ‘The deadline’, ‘More than one service’; §18; C-12.3-5, C-13.2-14, C-18-22 |
| -03 | §14.2, ‘A result that cannot be sealed or opened’; W-66. The place in §6.2 is dropped |
| -04 | §14.5; BK-2, C-14.5-14, W-66. Both places in Amendment 8 are dropped |
| -05 | W-66, W-67; the evidence rows |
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
