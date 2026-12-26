# D4 0.85 · Amendment 14, draft 1: an outage during a change, and a restore that meets unfinished work

25 December 2026 · Written by Claude (AI, Opus 5.6), the new rules mostly in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

Two votes; neither needs the other. Tick to adopt. No or blank keeps today's rules. Yes accepts the text, not code; both need new code.

"Key store": holds the keys to your sealed texts. "Second machine": holds copies of your memory and its list of changes. "Open change": asked for, with no recorded result.

**Vote 9 A. The key store or second machine is away during a change. What are you told?**

*Recommended.* What blocks, and only what is established. If it is proved that nothing began, you may try again. Otherwise the program checks the original request first.

*The price.* A change can be in force while you still wait for its answer. The two-second limit for stopping older answers still runs; missing it undoes no restriction. If a restore lost an answer, you may receive only its receipt. If the key store cannot seal an archive-copy update, its inventory number and state are kept in the clear, even for a successful copy. An upgrade using such a receipt stops before changing anything; repeat it with a fresh archive.

*No or blank.* A change can be called pending before it is recorded. Several outages at once have no rule. The working code already keeps archive numbers in the clear, against the text.

**Vote 6 with 9 B. May the safety copy before a restore, or an outage, decide an open change?**

*Recommended.* No. Recorded evidence settles it; without any, its area stays closed until you decide. If the key store blocks a required check, the restore waits.

*The price.*

- The wait has no promised end and can miss the four-hour target. The safety copy can take ten minutes longer; if it fails, nothing is replaced.
- If you give up before replacement, the next normal start decides open changes, except those an earlier restore holds.
- A deletion, correction or redaction that you set aside does not happen. The original may be served again, even if your new request then waits or is refused.
- Evidence found later counts only through a new, fully checked restore.
- If a redaction's new text is proved missing, the original is still removed; neither text is left.
- A restore accepted without proof of the latest changes may lack deletions or restrictions. Once an area's changes are settled, you can use it before your review; agents need a new grant afterwards.

*No or blank.* The rules contradict each other on what the safety copy may decide. An outage can close an area or call a text lost.

**Not measured:** how often, how long. **Open either way:** a new text that survives only in another copy can be listed as lost.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence. Nothing here is needed for a vote. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13 (D-209 to D-212, D-214 to D-216, D-219 to D-222, D-224, D-225). The five rules of the core's amendment (D-223) are not in use yet, and nothing here uses them. No file is edited.

**"Old" and "New", or a row of a table "Small places":** the old text stands exactly once in the named file, and no accepted amendment replaces it. In a table row `\|` is the character `|`. Text T goes with either vote and is adopted once.

| File | SHA-256 | Where, and for which vote |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §14.2, its head (either vote); §§14.2, 14.3, 15, 18 (9 A); §§14.2 (d), 14.4, 14.5, R-20 (6 with 9 B) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | KMS-1, RL-1, RETRY-1, Q4-1, C-14.2-9, C-14.3-7, -9, C-15-10, C-18-26; the new rows W-66, W-67 (9 A). T13, V-61, BK-10, C-14.2-16, C-14.4-4, -6 to -9, -11 to -14, -26, -34, C-14.5-6, -20; the new rows W-61, W-68 (6 with 9 B) |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` | its row `schema_unsupported` (9 A); its §14.2 (6 with 9 B) |
| `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` | its row `replica_unavailable` and W-39 (9 A); its §14.6 (6 with 9 B) |

Read with them, unchanged: `UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md`, `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad`, its Text S; `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md`, `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485`, its two fences.

**What is stored as a result, and what a retry gets,** is settled by Text S of Amendment 13 (§§6.2, 13.1, 14.2). Nothing here repeats it.

**Scientific record: none material,** because these are rules for recovery and access; no meaning of D1 or method of D2 changes.

**SERIOUS CHALLENGES that stay open until the owner decides:** F-B33-01 (§§6.2 and 15 against the unsealed archive receipt), with vote 9 A; SC-P36R-01 (the safety start of §14.2 against U4) and F-B29-01 (§14.4 step 3 treats a passing outage like a row that can never be read), with vote 6 with 9 B. F-B11-05 (which other copies may supply a lost text) stays open with any vote.

## Text T, with either vote: what proves how far a change came

Old (D4 §14.2, its head):
> ### 14.2 Log first, then the canonical store (Contract)

New:
> ### 14.2 Log first, then the canonical store (Contract)
>
> **What proves how far a logged change came.** Admission, decision, delivery and the disposition of a restore are separate states. Each needs its own proof, and none proves the next.
>
> | State | What proves it |
> | --- | --- |
> | Not admitted | Absence: no authenticated operation entry in either enabled log copy and no canonical outcome or effect, established under admission serialization. An uncertain append, or parts without their entry, prove neither absence nor admission |
> | Admitted | The matching operation entry, authenticated in either enabled log copy |
> | Decided | An independently established canonical outcome and all required durable decisions. A successful R (§14.4) also needs the old entry's durable disposition. A void of R needs only its own durable void and leaves the old hold |
>
> Resume the original binding, completing required operation-entry copies before any canonical effect. Never add a second operation entry or effect. Historical replay follows §14.4.

## Text 9 A

Old (D4 §14.2, after the paragraph on the outage of the log copy):
> **Existence by authenticated presence.** An entry exists if

New:
> **The refusal.** Report the first required step that is blocked. A required append blocked by the off-site copy at 5 s returns `recovery_log_unavailable`. A required key-store access blocked by an outage returns `payload_unavailable{reason:kms}`. A data-replica failure returns `replica_unavailable` where that replica blocks the required step. Only for an authorized matching authenticated entry still awaiting its required durable decision, add `pending:true` and the request ID to the dependency refusal, or return `pending` and the request ID when the resolver is still working without a dependency refusal. Disclose the canonical outcome only when independently established and authorized. If an actual barrier's send or worker fence is unfinished at its original deadline, `barrier_deadline_failed` takes priority even while the decision is pending. Keep the restriction and report no completion.
>
> **More than one service.** Apply §§14.4–14.6 and the post-restore gate first. Honor authorized disable only under §14.5. Once durability and the decision facts are established, finish the decision on a usable log without waiting for a replica or result read that the decision does not need. A void still needs its own durable reason and receipt. Keep the single two-second deadline from the barrier commit.
>
> **A result that cannot be sealed or opened.** For a committed deletion whose result alone cannot be sealed, keep its authorized payload-free receipt identity, ID and state durably with the binding. With the decision durable and both fences clear, report `payload_unavailable{reason:kms}` with the authorized ID and state and receipt unavailable. Seal the same result on retry. For a decided result whose opening is blocked by a typed key-store outage, report `payload_unavailable{reason:kms}`, the authorized request ID and independently established outcome where known, and that the protected result is unavailable. Use the applicable cause for other failures. For a result missing since restore, deliver the §14.4 receipt once absence is established.
>
> **The receipt of an archive copy.** If a typed key-store outage prevents sealing a committed `archive_copy` transition, durably keep an unsealed receipt with exactly `backup_id` and `state`, under the original `archive_copy` request and result identities. This is an exception to §6.2's encryption. The allowed states are `staged`, `verified`, `current`, `replaced`, `removed`, `provider_held`, `expired_by_provider_policy`, `attested_destroyed`, `unreachable` and `failed`. This receipt is distinct from a deletion receipt awaiting sealing. Authorized same-ID delivery returns the recorded transition after required durability and release checks. It changes no publication or retention check. Restore replays the inventory and applies the ordinary missing-result rule outside the cut. Upgrade encountering the unsealed receipt in its selected archive's publication suffix refuses before migration with `schema_unsupported{reason:recovery_profile_unavailable,check:archive_receipt_unsealed}`. Retry after repair with a fresh verified archive and sealed publication receipts.
>
> **Existence by authenticated presence.** An entry exists if

Small places:

| Place | Old | New |
| --- | --- | --- |
| D4 §14.2, outage of the log copy | the caller gets `recovery_log_unavailable{pending, request_id}`, which is not an acknowledgement. | the caller gets the reply of "The refusal" below, which is not an acknowledgement. |
| D4 §14.3, log copy only | \| `pending`, never acknowledged until resolved \| | \| Logged-change reply and fields follow §14.2; never acknowledged until resolved \| |
| D4 §14.3, data replica only | Wait or fail: their canonical commit needs the replica | Their canonical commit needs the replica. Logged-change reply and fields follow §14.2 |
| D4 §15 | return `payload_unavailable{kms}`; barriers still apply; | return `payload_unavailable{reason:kms}`; barriers still apply; logged-change reply and fields follow §14.2; |
| D4 §18 | \| `recovery_log_unavailable{pending, request_id}` \| | \| `recovery_log_unavailable` \| |
| Amendment 8, §18 | A refusal of `upms upgrade` adds `reason` \| | A refusal of `upms upgrade` adds `reason`, and `check` in the case that §14.2 names \| |
| Amendment 9, A9, §18 | (§8.2, §14.3). Also, after a restore | (§8.2, §14.3). Also a logged change that the data replica blocks (§14.2). Also, after a restore |
| Amendment 9, W-39 | a correction gets `recovery_log_unavailable{pending, request_id}` | a correction gets `recovery_log_unavailable`. Logged-change reply and fields follow §14.2 |
| Evidence, KMS-1 | return `payload_unavailable{kms}`; the barrier still commits and is enforced; purge reports incomplete work; | return `payload_unavailable{reason:kms}`. With log and required data durability usable, the deletion barrier commits and is enforced and incomplete purge is reported. Check the deletion's reply and later same-ID delivery under §14.2 and W-66; |
| Evidence, RL-1 (a) | (a) log-writing operations return `pending` and are never acknowledged; | (a) log-writing operations are never acknowledged. Logged-change reply and fields follow §14.2; |
| Evidence, RETRY-1 (b) | (b) returns `pending`; | (b) logged-change reply and fields follow §14.2; |
| Evidence, Q4-1 (l) | the entry is not appended before every part is durable in both copies. | the entry is not appended before every part is durable in both copies. Logged-change reply and fields follow §14.2. |
| Evidence, C-14.2-9 | Off-site no ack within 5 s: `recovery_log_unavailable{pending, request_id}` | Off-site no ack within 5 s: `recovery_log_unavailable`. Logged-change reply and fields follow §14.2 |
| Evidence, C-14.3-7 | Log-copy-only outage: log ops pending; | Log-copy-only outage: logged-change reply and fields follow §14.2; |
| Evidence, C-14.3-9 | Both unreachable: as replica-only | Both unreachable: captures and recall as replica-only. Logged-change reply and fields follow §14.2 |
| Evidence, C-15-10 | KMS down: `payload_unavailable{kms}`; barriers apply; | KMS down: `payload_unavailable{reason:kms}`; barriers apply; logged-change reply and fields follow §14.2 (W-66); |
| Evidence, C-18-26 | \| C-18-26 \| `recovery_log_unavailable{pending, request_id}` \| | \| C-18-26 \| `recovery_log_unavailable`. Logged-change reply and fields follow §14.2 \| |

Evidence §4.10 adds:

> | W-66 | §§6.2, 13.2, 14.2, 14.3, 15, 18; KMS-1, C-6.2-8, C-15-10, C-18-33 | A change during an outage | **Steps.** `correct`, `redact`, `set_session_grant` and `delete_confirm`, stopped before the entry, between entry and commit, between commit and decision, and after the decision. Run each service alone, each pair, and all three down. Vary which phase is first blocked. Check the actual error and disclosure, both deadline outcomes, no-effect void, and one total effect after repair. Require parts-only, unknown-append and one-copy cuts with exact fields, no extra entry or effect, and the same-ID retry. Overlap a same-ID retry with a delayed append. Require conflict for changed arguments and refusal without phase disclosure to a caller no longer authorized. **Decision.** Leave only the committed result unreadable while a healthy log can finish the decision. No additional unwrap is needed to finish that decision. **Fences.** For deletion and separately for correction or redaction, put a prior right in `sending` or `uncertain`. Require no acknowledgement or completion receipt while it blocks. Cross the deadline on a separate copy, once with the decision append blocked too, and recheck after restart. Keep the independent worker-fence control from Amendment 4. **Results.** Check receipt-only sealing failure on a committed deletion and blocked opening of a separate surviving result. Inspect the original result identity and exact reply fields. Retry each after repair, with no second effect, no new deadline and no completion ahead of either fence. **Archive.** Block sealing for a failed archive attempt and separately for an otherwise verified publication transition through `current`. Check the exact receipt, recorded state and same-ID delivery, with no additional fields and no change to retention eligibility. Require the named upgrade refusal on an unsealed selected publication receipt before migration, then a successful retry with a fresh sealed suffix after repair. Mutants: `pending` left out; `pending` before the entry or on a part alone; an outcome before independent evidence of it; the log error instead of the passed deadline; a third field in the archive receipt; an upgrade that accepts it |
> | W-67 | §§14.2, 14.3, 18; W-39 | A change while the data replica is out | Split the post-commit cases. In one, confirm replica durability before taking replica service away and finish the decision on the healthy log. Then fault the log separately at that cut and require the logged refusal. In the other, withhold required replica confirmation and require the replica refusal. Inspect independently recorded durability, decision and wire fields. Capture and W-39's post-restore admission refusals carry no pending fields. Keep W-39's log-copy-only control with recall still served and test the correction under the authenticated-entry rule. The retry checks of W-66 apply. Mutants that always emit pending, omit the request ID, or wait for the data replica when only the independent log decision remains must fail |

*Kept and shown:* how far a change came, in the reply; an archive copy's number and state, unsealed, which its log entry already holds. *For* the owner or an agent: "Did it take effect? Send again?" *Ordered:* for corrections and deletions yes (core §17.2); the rest goes with the vote.

## Text 6 with 9 B

**i. The safety start and the archive.**

Old (Amendment 8, its new text of D4 §14.2):
> and the rules above, against the state at that start.

New:
> and the rules above, against the state at that start. A start solely to take the required pre-restore safety archive is non-serving. It may verify and copy existing log evidence and record the archive under §§14.1–14.5. It does not execute, void, disposition or newly decide any pre-existing operation that lacks a decision, directly, in the background or while configuring or recording the archive. Preserve any recorded outcome and decision. If the required safety archive cannot be completed under the usual log, durability and publication rules, do not replace the instance. If restore is abandoned before cutover, the next ordinary admitted start follows §14.2.

Old (D4 §14.5 step 4):
> Restore contains those entries' scopes (§14.4 step 3), and the archive's **closure** is

New:
> A manifest listing is not a decision. Resolve listed entries under §14.4 using the authorized selected replay. The archive's **closure** is

**ii. The replay (D4 §14.4 step 3).**

Old (D4 §14.4 step 3):
> The log is processed once, in position order, against it:

New:
> The log is processed once, in position order, against it. At each position compare available authenticated decision and applicable outcome evidence before choosing a branch. Conflicting evidence or a genuinely damaged required row contains the scope. The pause rule below goes before every branch:

Old (D4 §14.4 step 3):
> ; a row whose outcome conflicts with a decision entry or cannot be read contains the scope. If no row is present, its outcome

New:
> . If no row is present after the required checks, its outcome

Old (D4 §14.4 step 3, `--reissue`):
> If the replacement text of a correction or redaction can no longer be recovered, `--reissue` is refused with `payload_unavailable{reason: reissue_replacement_lost}` and changes nothing: the entry stays unresolved and its scope contained until the owner sets it aside. Setting it aside applies neither the correction nor the redaction. The owner is told that the original stays in force, and that its text can be served again once its payload is available, and corrects, redacts or deletes it by a new request.

New:
> **Notice.** Before confirming, say that set-aside applies neither the correction nor the redaction. Say whether the original can be served when available under current restrictions, and which new correction, redaction or deletion the owner may request. Keep existing restrictions and purges in force. **The reply.** A blocked resolution R or reissue returns the applicable cause, including `payload_unavailable{reason:kms}` for a key-store outage and the proved-loss reason of §14.4 when applicable. Append the authorized `resolution` and `reissue` fields below to that reply, whatever its code. Apply the same rule before and after a durable disposition, including when opening R's or the child's result fails. An append blocked at 5 s returns `recovery_log_unavailable`. Include `pending:true` and the request ID only for an authenticated request awaiting its required decisions. This goes before §14.2's rule for an outage of the log copy. Omit a phase whose state is unknown. Use `not_admitted` only when absence is proved, `awaiting_decision` only for an authenticated entry without its required durable decisions, and `dispositioned` for R only after both decisions. Use `decided` for a durable void of R or a durable terminal child result with all its required log decisions. Report the authorized bound ID and independently established outcome for an admitted phase. Give result availability separately. These fields do not acknowledge the child or disclose protected text. **Interruption.** Use `payload_unavailable{reason:reissue_replacement_lost}` only when eligible copies prove replacement loss. With absence of R established, a blocked replacement check or proved loss writes no operation or terminal result and leaves the hold. While a successful resolution is awaiting either required decision, report only the established authorized phase. Keep the hold and do not start the child. A durable void terminates only R and keeps the old hold. Persist the child's allocated identity in R's replayable state. An unavailable answer or proved loss before a fresh child starts cannot undo R or replace a child's recorded outcome.

Old (D4 §14.4 step 3, "Containment"):
> A scope stays contained until every unresolved entry in it is dispositioned.

New:
> Keep `restore_unresolved` until every listed entry in the scope has either its durable disposition and the successful resolution that caused it, or its verified outcome replayed by an authorized restore. Establish required effects and fences before clearing the hold. A found copy does not clear it: a new authorized restore must verify the proof and replay in order before serving. A recovered historical outcome follows the original-result or missing-result rule of this step.

Old (D4 §14.4 step 3):
> Only after the whole log has been processed is the replay state made the serving state: tombstones then purge restored payloads and block their units, and barriers are established. An entry whose needed record is in neither the restored state nor the log is applied all the same, and the record is listed in the restore record's `missing_references`; every projection that would render it says "⟨kind⟩ missing since restore ⟨id⟩" (core §12.4, restore closure).

New:
> After the whole log has been processed, tombstones purge restored payloads and block their units. Publish the replay state only after replay is complete, barriers are effective and required tombstone and redaction purges have completed. Classify a needed record as missing only when the applicable checks establish absence. Apply or skip the entry according to its decision. For an applied entry list the absent needed record in `missing_references`; every projection that would render it says "⟨kind⟩ missing since restore ⟨id⟩" (core §12.4, restore closure).

The next sentence, on a redaction whose replacement is in neither place (D-205 A3), stays.

Old (D4 §14.4 step 3):
> An entry that authenticates but cannot be applied keeps its scope closed.

New:
> An authentic entry proved impossible to apply keeps its scope closed. **Pause rule.** If a typed key-store outage blocks a required check that eligible independent evidence cannot settle, pause at that check. Retry the same authorized step and keep durable work. Report the paused step and cause. For other causes follow the applicable refusal or containment rule. A blocked check alone proves neither absence nor permanent loss. Missing log proof still requires §14.4 step 2. A missing standby or its key service after restore still follows §18, `replica_unavailable`. A blocked reissue or reply on a serving instance closes no unrelated service.

Small places:

| Place | Old | New |
| --- | --- | --- |
| D4 §14.2 (d) | until recorded outcome evidence for it is recovered (a decision entry or an outcome row from a copy found later) or the owner dispositions it (§14.4 step 3; | until its hold clears under "Containment" (§14.4 step 3; |
| D4 §24, R-20 | lists its undecided entries, and restore contains their scopes (§14.4 step 3) | lists its undecided entries, which are resolved under §14.4 using the authorized selected replay |
| Amendment 9, A8, §14.6 | until its last unresolved entry is dispositioned, such a scope | until its `restore_unresolved` hold clears, such a scope |
| Amendment 9, A8, §14.6 | After the last disposition, a containment of this section | After the hold clears, a containment of this section |
| Evidence, T13 (c), (d) | decide every log entry before applying any, then apply the log before serving | check and replay each position in order under §14.4 before serving |
| Evidence, T13 (e) | the missing replacement is listed in `missing_references` | the replacement, once its absence is established, is listed in `missing_references` |
| Evidence, T13 (g) | the second has neither a decision nor an outcome row, so it is listed | after the proof checks of §14.4 step 3 the second has neither a decision nor an outcome row, so it is listed |
| Evidence, V-61 | "Cannot be read" branch not stimulated \| X17: unreadable idempotency row → scope contained. | Distinguish a proved damaged row from an outage that blocks checking it \| X17: proved damaged idempotency row → scope contained. W-68: row behind a key-store outage → pause. |
| Evidence, BK-10 (b) | ; restoring it contains those entries' scopes. | . A manifest listing is not a decision. Resolve listed entries under §14.4 using the authorized selected replay. |
| Evidence, BK-10 (g) | (g) After either crash, start-up completes R: | (g) After each interrupted append the reply follows "The reply" in §14.4. After either crash, start-up completes R: |
| Evidence, BK-10 (i) | the command says that the original stays in force and that its text can be served again. | the command gives the notice of §14.4. |
| Evidence, C-14.2-16 | until outcome evidence is recovered or it is dispositioned | until its hold clears under §14.4 step 3 |
| Evidence, C-14.4-4 | `commit`-decided entry applied, | After the proof checks of §14.4 step 3, `commit`-decided entry applied, |
| Evidence, C-14.4-6 | Undecided entry with idempotency row: | After the proof checks of §14.4 step 3, undecided entry with idempotency row: |
| Evidence, C-14.4-7 | Idempotency row conflicting with a decision entry or unreadable: scope contained | Conflicting evidence or a genuinely damaged required row: scope contained. A typed key-store outage: pause |
| Evidence, C-14.4-8 | Undecided, no row: the scope | After the proof checks of §14.4 step 3, undecided, no row: the scope |
| Evidence, C-14.4-9 | Undecided, no row, preconditions fail: | After the proof checks of §14.4 step 3, undecided, no row, preconditions fail: |
| Evidence, C-14.4-11 | Retry after restore: original result record, or receipt | Retry after restore: original result record, or, once its absence is established, receipt |
| Evidence, C-14.4-12 | Replay state served only after whole log processed; then tombstones purge restored payloads | Whole log processed, then tombstones purge restored payloads. Replay state published only after barriers are effective and required tombstone and redaction purges have completed |
| Evidence, C-14.4-13 | listed in `missing_references`, rendered | listed, once its absence is established, in `missing_references`, rendered |
| Evidence, C-14.4-14 | An entry that authenticates but cannot be applied keeps | An authentic entry proved impossible to apply keeps |
| Evidence, C-14.4-26 | containment clears when every unresolved entry is dispositioned | containment clears under "Containment" (§14.4) |
| Evidence, C-14.4-34 | A re-issue whose replacement text is lost is refused and changes nothing; setting it aside applies neither the correction nor the redaction, and says so first | A re-issue whose replacement is proved lost, or cannot be checked, is refused and changes nothing; before a set-aside the command gives the notice of §14.4 |
| Evidence, C-14.5-6 | Log copied to a head read after the dump; entries after the cut carry their decisions | Read H after the dump and the other steps required by §14.5 step 4. Copy through its bounded prefix, carrying decisions within it and listing the exact undecided positions at expiry. Resolve listed entries under §14.4 using the authorized selected replay |
| Evidence, C-14.5-20 | and lists `undecided[]`; restore contains their scopes | and lists `undecided[]`; listed entries are resolved under §14.4 using the authorized selected replay |

U4, W-38 and X17 keep their words. Evidence §4.10 adds:

> | W-61 | §§14.2, 14.4, 14.5; U4 | The safety start | `upms restore` over a stopped instance with one entry that has no decision. Force the temporary-target and archive-recording paths. Inspect canonical effects and both log and verified manifest by identity before replay: `undecided` and the exact position. Interrupt the archive bookkeeping and show the old operations are still undecided. Use an older selected source with no other eligible evidence, and require containment. Use the recorded-outcome copy separately and require no hold for that entry. Fail the safety archive and require that the instance is not replaced. Keep U4's independent donor, purge and admission checks. On a fresh copy abandon before cutover and require one ordinary resolution. After the snapshot and before the head read, append the operation. At expiry independently assert H, the actual copied end and operation position, absence of its decision in the prefix and the exact manifest position. An early head read or an omitted operation must fail. Mutants: the start decides the entry; a later logged write of that start decides it |
> | W-68 | §§14.2, 14.4, 14.6, 18; W-38, W-39, U4; C-14.4-4 to -14, -19, X17, T13 | A restore while the key store is out | **Pause.** Use a surviving sole replacement and independently gate receipt read, apply, post-commit/pre-advance, and reissue before and after disposition. While the outage persists, no serving from the paused restore, and the failed step adds no containment, lost reference or terminal decision solely for that cause. Resume and compare per-entry results, effective fences and bytes with a healthy control. After a crash between apply and advance require one effect and completed purge before the first served read. **Causes.** Separate actual conflict, proved absence, blocked check, unauthentic entry and eligible alternate evidence. For a missing result require its original receipt by identity and never a recomputation. For an unreadable surviving result require temporary unavailability and successful delivery under the same binding after repair. For a proved missing reference require the notice and the still-effective operation. Exercise both orders of missing proof and KMS outage, and all three services unavailable and recovered one at a time. Keep the exact admission reasons and exceptions of §18, `replica_unavailable`, with no pending request. **Hold.** Resolve one of two entries by a new authorized restore from recovered evidence. Keep the scope closed until the other is resolved too, and require newer restrictive state to survive the authorized replay. Repeat with §14.6 also in force. Check owner direct entry before review, agent refusal both before review and after review without a new grant, and success with the new grant. **Resolution.** Interrupt before R's append, after only its append, after R's canonical write, between R's two decisions, before the child append, after the child append, and after the child's canonical write or decision. At each cut retry R and the child where admitted, restart, check exact wire fields plus both log copies and canonical bindings, and require at most one child effect. Require the fields of "The reply" with each value at its own cut, and none for an unknown phase. Repeat with log copy or standby also down, and with an out-of-scope caller, changed arguments and a second resolution. Repeat a void of R and require the old hold. A reissue outage in one scope leaves unrelated lawful service available. Where authority leaves donor eligibility undecided, report what could be checked and leave donor qualification open. Mutants: an outage read as absence; an outage that closes the scope; the hold cleared by a found copy; the replay state published before a purge |

*Kept and shown:* the open change, in the archive's list and, if still open, the restore's; the paused step and its cause; the two phases of a stopped reissue. *For* the owner: "What must I decide? Why is it still closed?" *Ordered:* the open change yes (D4 §14.4); the rest goes with the vote.

## The read-through

I read §§6.2, 13.1, 13.2, 14.2 to 14.6, 15 and 18 with Amendments 4, 8, 9 and 13 as they stand after each set of votes.

| Votes taken | Left open |
| --- | --- |
| None | All four challenges above; `pending` can be said before the operation entry (§14.2, §18) |
| 9 A | SC-P36R-01; F-B29-01; F-B11-05 |
| 6 with 9 B | F-B33-01; F-B11-05; an ordinary change in an outage keeps the old text, a resolution and its reissue follow §14.4 |
| Both | F-B11-05 |

- **With Text S.** "A retry of R with the same arguments returns R's result" (§14.4) and "the caller gets that result" (§14.2 step 4) keep their words; §6.2 says when a result can be delivered.
- **With D-150.** The rule for an intact store keeps its words. BK-10 (c) and (h) keep "dispositioned", since there the entries end that way.
- **With the drafts of Amendment 11** (texts after a restore). Both change §14.4 step 3 and the row C-14.4-13, at different sentences. Its draft 4, as it stood while I wrote this, counts every wait into the four hours; the pause rule here has no end of its own.

## Limits: what is not proved

- I ran no product test and measured nothing. Both votes need new code. The merged working tree already keeps an unsealed `archive_copy` receipt of exactly two fields, without a check of the ten states, and also when the scope key is absent, which this text does not allow. An upgrade there refuses with the general check `archive_result`. The P37R3 Sol review reported NO-PASS, including F-B33-01 on the archive receipt.
- The wait can pass the four hours of core §14.2, which D2 1.18 repeats for the first tier of a restored memory. Whether a restore may wait for the owner inside them is an open question to D3 (F-A11-19); a wait for the key store is of the same sort.
- An upgrade can meet an unsealed receipt long after the outage. Then only a new archive helps; nothing seals the old receipt later.
- Outside both votes: Amendment 2's retry allowance (F-A2-12); a live replay of evidence found later; keys or opened texts held for more than a minute (core question 4).
- What would reopen it: an outage that keeps a restore closed although nothing is wrong with its texts.

**Not word for word, or left out, for Codex to check:**

| Finding | What differs, and why |
| --- | --- |
| F-A13B-02 | The lead with the two vote clauses, the reply and retry columns and row 4 are gone. The table now only defines proof, so it is the same for both votes. The replies stand once in "The refusal" (9 A) and "The reply" (the pair); the retry stands in §6.2 |
| -03 | §18: only the label changes, since D-225 gave the meaning. C-14.2-12 and X22 are left as D-225 words them |
| -04 | C-6.2-8, C-15-10 and C-18-33 are named in W-66 instead of repeating its oracle |
| -05 | Added: "This is an exception to §6.2's encryption", and `check` in §18 |
| -06 | Row 5 stands in "Containment". Its reply for ordinary access is the rule of Amendment 9, A8 |
| -07 | "even when 9 A is absent" became "This goes before §14.2's rule for an outage of the log copy". No pointer in Amendment 9's A2, whose row D-225 already points to "the applicable operation, dependency and release rules" |
| -08 | The sentence on a lost replacement (D-205 A3) keeps its words, which already purge the original before service; "Classify a needed record as missing only when …" now goes before it. The label "⟨kind⟩ missing since restore ⟨id⟩" is kept for "render it as missing since this restore". Added: "After the whole log has been processed", so that no purge comes before the last decision |
| -10 | "For you" uses its content in shorter words |
| Review 1, -04, -07, -08, -09 | Cut where Text S, D-150, Amendment 9 A8 or a sentence above says it: the "first required phase", no success before decision and fences, the retry of R and of the child, owner and agent access after the hold |

**Mine besides:** in §14.4 the headings, "The pause rule below goes before every branch", "after the required checks", "A found copy does not clear it", "closes no unrelated service"; the headings and mutants in W-61, W-66 and W-68, and there "once with the decision append blocked too" and "Repeat a void of R and require the old hold".

## Change map: Amendment 13, draft 2, to this draft

| Finding | Where |
| --- | --- |
| F-A13B-02 | Text T |
| -03 | §14.2 "The refusal", its small places; W-66, W-67 |
| -04 | §14.2 "A result that cannot be sealed or opened"; KMS-1; W-66 |
| -05 (F-B33-01) | §14.2 "The receipt of an archive copy"; §18; W-66; "For you" |
| -06 | §14.4 "Containment"; T13; V-61; C-14.4-4, -6, -8, -9 |
| -07 | §14.4 "Interruption" and "The reply"; BK-10 (g); W-68 |
| -08 | §14.4 step 3, needed records and "Pause rule"; C-14.4-11, -13, -14; T13 (e); W-68 |
| -09 | C-14.5-6; W-61 |
| -10 | "For you" |
| -11 | Limits |
| Settled by Amendment 13, so taken out | Text S; step 4 of §14.2; the retry sentence of the outage; C-14.2-4, -12; X22 |
| Taken out as not needed | "It copies a decision-closed prefix"; two places of KMS-1 and RL-1 (b), (c); C-14.4-32; BK-10 (c), (h); the row `restore_unresolved` of §18 |

## Lineage

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md` | `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad` |
| `UPMS_Owner_Ratification_D4_0_85_Amendment_13_2026-12-25.md` | `7727928c6a890931cb8b13a1dfa5d6361ae5593c8eaa7ad2aa69e2bb22016ef5` |
| `UPMS_D4_0_85_Amendment_13_Sol_Review_1_2026-12-25.md` | `1fc9f07baa3e26bdab3ae3a53ed405a1bd35f73a8636127976ec05d5c1eeb214` |
| `UPMS_D4_0_85_Amendment_13_Draft_2_2026-12-25.md` | `f2b87327e2f2c80ab09834a837eedeb4ee8629f28c158e8a1a6ffba67bfa0f67` |
| `UPMS_D4_0_85_Amendment_13_Sol_Review_2_2026-12-25.md` | `439e208030e60a53d6b08550ee475194df3aa525e1d24fc74980633193f53e18` |
| `UPMS_Increment_16c_Boost_P37R3_Sol_Review_2026-12-25.md` | `3bc802624d6acb9ee6709fa0ab270ed175a7634c1af20bb6acc17ccdad420610` |
