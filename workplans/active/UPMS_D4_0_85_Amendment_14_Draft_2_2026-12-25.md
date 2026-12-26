# D4 0.85 · Amendment 14, draft 2: an outage during a change

25 December 2026 · Written by Claude (AI, Opus 5.6), the new rules mostly in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

One vote (9 A). No or blank keeps today's rules. Yes accepts the text, not code; new code is needed.

"Key store": holds keys to your protected texts. "Second machine": holds copies of your memory.

**The key store or second machine fails during a change. What are you told?**

*Recommended.* The first failure that blocks it, and only what is certain. If the program proves the request never took effect and never entered its record of changes, you can repeat the same request. If it cannot tell, it checks that request before starting anything new. Repeat it with the same number and details.

*The price.* An effective change can still have an unavailable answer. You can see only what your current rights allow. The two seconds to stop earlier answers still run. A miss does not undo a restriction. After a restore you may get only a short record of the old outcome. If the key store cannot protect a backup update's answer, the backup's inventory number and state are saved without encryption, even for a successful backup. So are a deletion's number and status, until the answer can be protected. An upgrade that needs that backup answer stops. Fix the key store, make a fresh verified backup and try again. How often is not measured.

*No or blank.* Today's rules can describe an outage as pending before the request is recorded. The text still requires protected results. This vote would authorize the backup exception that the working code already uses.

**Still open either way; a second text follows.** The safety backup before a restore may still decide unfinished changes. An outage during a restore can still close an area or call a text lost. A cleaned text that survives only in another copy can still be called lost.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence. Nothing here is needed for the vote. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13 (D-209 to D-212, D-214 to D-216, D-219 to D-222, D-224, D-225). The five rules of the core's amendment (D-223) are not in use yet, and nothing here uses them. No file is edited.

**"Old" and "New", or a row of a table "Small places":** the old text stands exactly once in the named file, and no accepted amendment replaces it. Three places name Amendment 13: they change words that D-225 put into D4 and evidence. In a table row `\|` is the character `|`.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§6.2, 14.2, 14.3, 15, 18 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | KMS-1, RL-1, RETRY-1, Q4-1, C-14.2-9, C-14.3-7, -9, C-15-10, C-18-26, -33; the new rows W-66 and W-67 in §4.10 |
| `UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md` | `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad` | its words in §14.2 (outage), §18 and C-6.2-8 |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` | its §5.4 point 3 and its row `schema_unsupported` |
| `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` | its row `replica_unavailable` and W-39 |

Read with them, unchanged: `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md`, `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485`, its two fences.

**What is stored as a result, and what a retry gets,** is settled by Text S of Amendment 13 (§§6.2, 13.1, 14.2). Nothing here repeats it.

**Scientific record: none material,** because these are rules for access and recovery; no meaning of D1 or method of D2 changes.

**SERIOUS CHALLENGE F-B33-01** (§§6.2 and 15 ask for sealed results; the working code keeps an archive receipt in the clear) stays open until the owner decides this vote. **SC-P36R-01** (the safety start of §14.2 against U4), **F-B29-01** (§14.4 step 3 treats a passing outage like a row that can never be read) and **F-B11-05** (which other copies may supply a lost text) stay open with either answer. The first two go to Amendment 17, which is not written yet.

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
> | Decided | An independently established canonical outcome and all required durable decisions |
>
> For unresolved admission and existing results use §6.2. For delivery apply current authority, eligibility, bounds and §§13.1–13.2. For historical replay and hold exit use §14.4. Resume an admitted request by its original binding and complete required entry copies before applying any effect. A retry adds no second operation entry or effect.

Old (D4 §14.2, after the paragraph on the outage of the log copy):
> **Existence by authenticated presence.** An entry exists if

New:
> **The refusal.** Report the first required step that is blocked. A required append blocked by the off-site copy at 5 s returns `recovery_log_unavailable`. A required key-store access blocked by an outage returns `payload_unavailable{reason:kms}`. A data-replica failure returns `replica_unavailable` where that replica blocks the required step. Only for an authorized matching authenticated entry still awaiting its required durable decision, add `pending:true` and the request ID to the dependency refusal, or return `pending` and the request ID when the resolver is still working without a dependency refusal. Disclose the canonical outcome only when independently established and authorized. If an actual barrier's send or worker fence is unfinished at its original deadline, `barrier_deadline_failed` takes priority even while the decision is pending. Report an unfinished fence at its original deadline without waiting for the append timeout or a result read. Keep the restriction. No completion precedes the required decisions and both fences.
>
> **More than one service.** Apply §§14.4–14.6 and the post-restore gate first. Honor authorized disable only under §14.5. Once durability and the decision facts are established, finish the decision on a usable log without waiting for a replica or result read that the decision does not need. A void still needs its own durable reason and receipt. Keep the single two-second deadline from the barrier commit.
>
> **A result that cannot be sealed or opened.** Only when a typed key-store outage blocks sealing of a committed deletion's result, keep its original result and receipt identities and the established `deletion_id` and `status` with the binding. After the decision is durable and both fences clear, return `payload_unavailable{reason:kms}` with the authorized `deletion_id` and `status` and `result_available:false`. This is no completion. Seal the original result under its original identity on retry. Do not substitute a later deletion status for the recorded one. For a surviving decided result blocked at opening, report the applicable cause, `result_available:false`, and the authorized request ID and independently established outcome where known. For a result missing since restore, deliver the §14.4 receipt once absence is established.
>
> **The receipt of an archive copy.** If a typed key-store outage prevents sealing a committed `archive_copy` transition, durably keep an unsealed receipt. The receipt contains only the established `backup_id` and one of the listed states. The allowed states are `staged`, `verified`, `current`, `replaced`, `removed`, `provider_held`, `expired_by_provider_policy`, `attested_destroyed`, `unreachable` and `failed`. Store it under the original identities, with no additional clear result fields. A missing or invalid scope key is not a key-store outage. This receipt is distinct from a deletion receipt awaiting sealing. For same-ID delivery verify the receipt against the bound operation and recorded transition. Treat an unverifiable legacy receipt as unavailable. The receipt changes no publication or retention check. Restore replays the inventory and applies the ordinary missing-result rule outside the cut.
>
> *Upgrade.* During the selected archive's publication-suffix check, a receipt of this form without a sealed result gives `schema_unsupported{reason:recovery_profile_unavailable,check:archive_receipt_unsealed}` before writing a migration mark or running a migration. An unsealed receipt is never publication proof. Other missing, unreadable or malformed results keep their existing refusals. Do not change archive selection, rewrite the old result or weaken publication verification. After repair, create and verify a fresh archive with sealed publication receipts, then run the upgrade again.
>
> **Existence by authenticated presence.** An entry exists if

Small places:

| Place | Old | New |
| --- | --- | --- |
| D4 §6.2, end of "Result records" | (core §12.4: what outlives deletion carries no payload). | (core §12.4: what outlives deletion carries no payload). The two §14.2 receipt exceptions are the only new exceptions to sealing. They do not relax binding, result identity, release or lifecycle rules. |
| D4 §14.2, outage of the log copy | the caller gets `recovery_log_unavailable{pending, request_id}`, which is not an acknowledgement. | the caller gets the reply of ‘The refusal’ below, which is not an acknowledgement. |
| D4 §14.2, outage of the log copy | commit and serve as usual, subject to the data replica (§14.3). | continue only if their own durability, key access and release rules allow it (§§13, 14.3 and 15). |
| Amendment 13, D4 §14.2, outage of the log copy | A retry with the same `request_id` follows §6.2. While a known entry is unresolved, return `pending` under current authority. After log resolution, apply §§6.2, 13.1 and 13.2. | Same-request retry follows §6.2 and ‘The refusal’. A fence or delivery failure does not change the operation result. |
| D4 §14.3, log copy only | \| `pending`, never acknowledged until resolved \| | \| Follow §14.2; never acknowledged until resolved \| |
| D4 §14.3, data replica only | Wait or fail: their canonical commit needs the replica | Follow §14.2; their canonical commit needs the replica |
| D4 §14.3, both | \| Both (for example a shared transport) \| As above \| As above \| As above \| | \| Both (for example a shared transport) \| Follow §14.2 \| As in data-replica-only outage \| As in data-replica-only outage \| |
| D4 §15 | return `payload_unavailable{kms}`; barriers still apply; | return `payload_unavailable{reason:kms}`; barriers still apply; log-writing requests follow §14.2; |
| D4 §18 | \| `recovery_log_unavailable{pending, request_id}` \| | \| `recovery_log_unavailable` \| |
| Amendment 13, D4 §18 | This is not an acknowledgement. Same-request retry follows §§6.2 and 14.2. | This is not an acknowledgement. Same-request retry follows §§6.2 and 14.2. §14.2 governs the optional fields and deadline precedence. |
| Amendment 8, §5.4 point 3 | Otherwise the command refuses and says what is missing or contradicts. | Otherwise the command refuses and says what is missing or contradicts; for an unsealed receipt of an archive copy §14.2, ‘Upgrade’, gives the refusal. |
| Amendment 8, §18 | A refusal of `upms upgrade` adds `reason` \| | A refusal of `upms upgrade` adds `reason`, and `check` in the case that §14.2 names \| |
| Amendment 9, A9, §18 | (§8.2, §14.3). Also, after a restore | (§8.2, §14.3). Also a log-writing request that the data replica blocks (§14.2). Also, after a restore |
| Amendment 9, W-39 | a correction gets `recovery_log_unavailable{pending, request_id}` | a correction gets `recovery_log_unavailable`. Assert the actual first blocked step and the exact §14.2 fields at the stated cut (W-66/W-67). Keep the capture and release controls under their own dependencies |
| Evidence, KMS-1 | return `payload_unavailable{kms}`; the barrier still commits and is enforced; purge reports incomplete work; | return `payload_unavailable{reason:kms}`. With log and required data durability usable, the deletion barrier commits and is enforced and incomplete purge is reported. W-66 checks the exact deletion floor, blocked read of a surviving result, and late sealing under the same binding. An established restore absence instead uses the §14.4 receipt. Then, |
| Evidence, RL-1 (a) to (c) | (a) log-writing operations return `pending` and are never acknowledged; | (a) to (c) no log-writing operation is acknowledged while blocked. Assert the actual first blocked step and the exact §14.2 fields at the stated cut (W-66/W-67). Keep the capture and release controls under their own dependencies. (a) |
| Evidence, RETRY-1 (b) | (b) returns `pending`; | (b) assert the actual first blocked step and the exact §14.2 fields at the stated cut (W-66/W-67); |
| Evidence, Q4-1 (l) | the entry is not appended before every part is durable in both copies. | the entry is not appended before every part is durable in both copies. Assert the actual first blocked step and the exact §14.2 fields at the stated cut (W-66/W-67). |
| Evidence, C-14.2-9 | Off-site no ack within 5 s: `recovery_log_unavailable{pending, request_id}` | Off-site no ack within 5 s: `recovery_log_unavailable`. Assert the actual first blocked step and the exact §14.2 fields at the stated cut (W-66/W-67). |
| Evidence, C-14.3-7 | Log-copy-only outage: log ops pending; captures and recall continue | Log-copy-only outage: captures and recall continue. Assert the actual first blocked step and the exact §14.2 fields at the stated cut (W-66/W-67). Keep the capture and release controls under their own dependencies. |
| Evidence, C-14.3-9 | Both unreachable: as replica-only | Both unreachable: captures and recall as replica-only. Assert the actual first blocked step and the exact §14.2 fields at the stated cut (W-66/W-67). Keep the capture and release controls under their own dependencies. |
| Amendment 13, evidence, C-6.2-8 | RETRY-1(c) checks both the receipt and the unlogged cut-gap case | RETRY-1(c) checks both the receipt and the unlogged cut-gap case. W-66 checks the exact deletion floor, blocked read of a surviving result, and late sealing under the same binding. An established restore absence instead uses the §14.4 receipt. |
| Evidence, C-15-10 | KMS down: `payload_unavailable{kms}`; barriers apply; incomplete purge reported | KMS down: `payload_unavailable{reason:kms}`; barriers apply; incomplete purge reported. W-66 checks the exact deletion floor, blocked read of a surviving result, and late sealing under the same binding. An established restore absence instead uses the §14.4 receipt. |
| Evidence, C-18-26 | \| C-18-26 \| `recovery_log_unavailable{pending, request_id}` \| RL-1(a) \| | \| C-18-26 \| `recovery_log_unavailable`. Assert the actual first blocked step and the exact §14.2 fields at the stated cut (W-66/W-67). \| RL-1(a), W-66, W-67 \| |
| Evidence, C-18-33 | \| C-18-33 \| `payload_unavailable{reason}` \| C-2, KMS-1 \| | \| C-18-33 \| `payload_unavailable{reason}`. W-66 checks the exact deletion floor, blocked read of a surviving result, and late sealing under the same binding. An established restore absence instead uses the §14.4 receipt. \| C-2, KMS-1, W-66 \| |

Evidence §4.10 adds:

> | W-66 | §§6.2, 13.2, 14.2, 14.3, 15, 18; Amendment 8, §5.4; KMS-1, RL-1, RETRY-1, Q4-1, C-6.2-8, C-14.2-9, C-14.3-7, -9, C-15-10, C-18-26, -33 | A change during an outage | **Cases.** `correct`, `redact`, `set_session_grant` and `delete_confirm`; the key store, the log copy and the data replica down alone, in pairs and all three. Name the operation, prior durable facts and first required blocked step for each reachable case. Install each fault only after the named earlier steps are proven. For a later fault that cannot be reached yet, assert no reach and then remove the earlier blocker. Compare the actual wire reply and durable state against the independent expected phase. Include negative cases for unauthorized and not admitted requests. Require parts-only, unknown-append and one-copy cuts with exact fields, no extra entry or effect, and the same-ID retry. Overlap a same-ID retry with a delayed append. Require conflict for changed arguments. Run void and repair-to-commit on separate bindings and assert zero and one canonical effects respectively. **Decision.** Leave only the committed result unreadable while a healthy log can finish the decision. No additional unwrap is needed to finish that decision. **Fences.** For deletion and separately for correction or redaction, put a prior right in `sending` or `uncertain`. Require no acknowledgement or completion receipt while it blocks. Require the deadline refusal while the append is still blocked, and a separate on-time fence control. Recheck after restart. Keep the independent worker-fence control from Amendment 4. **Results.** Check receipt-only sealing failure on a committed deletion and blocked opening of a separate surviving result. Inspect the original result identity and exact reply fields. Retry each after repair, with no second effect, no new deadline and no completion ahead of either fence. **Archive.** Inject the seal fault only, after the required archive checks, through the real writer for both `failed` and `current`. Inspect the stored and delivered receipt, forbid extra result data or keys, and assert unchanged retention checks. **Upgrade.** Show refusal without a new migration mark or migration work. Use distinct controls for missing key, malformed or missing result and a fresh verified sealed suffix. Mutants: `pending` left out; `pending` before the entry or on a part alone; an outcome before independent evidence of it; the log error instead of the passed deadline; a third field in the archive receipt; a missing scope key read as an outage; an upgrade that accepts the receipt |
> | W-67 | §§14.2, 14.3, 18; W-39, RL-1, C-14.3-7, -9, C-18-26 | A change while the data replica is out | Name the operation, prior durable facts and first required blocked step for each reachable case. Install each fault only after the named earlier steps are proven. Split the post-commit cases. In one, confirm replica durability before taking replica service away and finish the decision on the healthy log. Then fault the log separately at that cut and require the logged refusal. In the other, withhold required replica confirmation and require the replica refusal. Compare the actual wire reply and durable state against the independent expected phase. Capture and W-39's post-restore admission refusals carry no pending fields. Keep W-39's log-copy-only control with recall still served and test the correction under the authenticated-entry rule. The retry checks of W-66 apply. Mutants that always emit pending, omit the request ID, or wait for the data replica when only the independent log decision remains must fail |

*Kept and shown:* how far a change came, in the reply; an archive copy's number and state, unsealed, which its log entry already holds; a deletion's number and status, unsealed until the result is. *For* the owner or an agent: "Did it take effect? Send again?" *Ordered:* for corrections and deletions yes (core §17.2); the rest goes with the vote.

## The read-through

I read §§6.2, 14.2, 14.3, 15 and 18, §5.4 point 3 and the changed evidence rows as they stand with Amendments 4, 8, 9, 12, 13 and this one. There is one vote, so there is one resulting text.

- **With Text S.** Its rule on the stored result keeps every word. Its short retry sentence in §14.2 said "return `pending`" for every known open entry, also where a dependency error or a passed deadline must be told; that sentence is replaced. C-14.2-12 and X22 keep D-225's wording.
- **With §14.4.** Nothing in it changes. A resolution of a restore hold is a request of a log-writing kind, so ‘The refusal’ applies to it too. Its two phases get no field of their own here.
- **Left open:** SC-P36R-01, F-B29-01 and F-B11-05, as the head says.

## Limits: what is not proved

- I ran no product test and measured nothing. W-66 and W-67 have not run. In the merged working tree the storage fallback for an archive receipt has no state check of its own; the archive operation validates transitions. That fallback also takes a missing scope key for an outage, which this text forbids. An upgrade there refuses with the general check `archive_result`. The P37R3 Sol review reported NO-PASS, including F-B33-01 on the archive receipt.
- An upgrade can meet an unsealed receipt long after the outage. Then only a new archive helps; nothing seals the old receipt later.
- T04, X12 and U4 remain open on a replacement surviving only in another copy. This amendment makes no new copy eligible. D-223 question 2 and its required D4 and evidence texts own donor qualification.
- Outside this vote: Amendment 2's retry allowance (F-A2-12); keys or opened texts held for more than a minute (core question 4).
- What would reopen it: a reply that an agent needs in an outage and that these fields do not give.

**Not word for word, for Codex to check:**

| Finding | What differs, and why |
| --- | --- |
| F-A14A-01 | "With 9 A" and the sentence for 6 with 9 B are gone, since the text has one vote. In "Decided" the two sentences on a resolution R go to Amendment 17 with the rest of §14.4; "all required durable decisions" covers R's own rule there |
| -02 | "A dependency refusal carries the authorized request ID as a pending field only with proved admission and an outstanding decision" is not added: the sentence "Only for an authorized matching authenticated entry …" says it. The second evidence sentence, on captures and releases, stands only in rows that have such controls |
| -03 | The upgrade rule stands once in §14.2; §5.4 point 3 points to it |
| -11 | W-67 leaves out what W-66 says for both |
| -12 | Added on the page: the first sentence of the answer, a deletion's number and status, the sentence on what is not measured, and what stays open |

**Mine besides:** the headings; "durably keep an unsealed receipt"; "no log-writing operation is acknowledged while blocked"; the cells of §14.3 for one service; the pointers in §15 and in the rows of Amendments 8 and 9; the list of mutants.

## Change map: draft 1 to draft 2

| Finding | Where |
| --- | --- |
| F-A14A-01 | §14.2, its head |
| -02 | §14.2 ‘The refusal’ and the outage of the log copy; §§14.3, 18; RL-1, RETRY-1, Q4-1, W-39, C-14.2-9, C-14.3-7, -9, C-18-26; W-66 |
| -03 | §§6.2, 14.2; Amendment 8, §5.4 point 3; KMS-1, C-6.2-8, C-15-10, C-18-33; W-66; Limits |
| -04 to -10 | Amendment 17. Text 6 with 9 B, W-61, W-68 and every change of §§14.4 to 14.6 left this text |
| -11 | W-66, W-67; the rows they check name them |
| -12 | "For you" |
| -13 | Limits |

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
