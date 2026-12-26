# D4 0.85 · Amendment 17, draft 4: a restore that meets unfinished work or a passing failure

25 December 2026 · Written by Claude (AI, Opus 5.6), the new rules mostly in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified, not built.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

**One vote on future restores.** Yes needs separate approval of Amendment 14, which changes outage replies, deletion order and when backups count. No or blank keeps today's restore rules for this vote. Today a safety backup can finish unfinished requests, and a temporary failure after replacement can close an area or be reported as a loss.

**Yes (recommended).** Before replacing your memory, UPMS pauses it, normally saves a safety backup and checks the replacement in private. If the service that unlocks your notes or a required copy of the list of changes is unavailable, UPMS waits for repair before it can replace your memory. Conflicting records stop the restore, including when you try an older backup. If the attempt stops before replacement, the safety backup may remain. The old memory can reopen with its old passwords if it still enforces every verified removal, restriction, cancellation and hold. A normal start can finish earlier work. Requests already waiting for your decision still wait.

After replacement or loss of the computer, memory can stay shut until repair, including repair of a required second machine. It may never reopen if there is no usable backup or a required check can never pass. For loss of a site protected by a second machine, time shut counts toward the four-hour recovery target. An archive restore replaces your passwords and service keys and invalidates links that rely on them.

Even a checked restore can lose newer work or answers it cannot rebuild. A known removal still blocks the original when the cleaned note cannot be brought back. You may have neither. If the old memory is permanently unreadable, proceeding needs separate approval. UPMS tells you whether a usable safety backup exists. Work and answers held only in the old memory may be lost. Every area then waits for your review, and earlier agent sessions end.

If recent changes cannot be proved, a separate question asks whether to replace your memory despite the gap. Deleted text can return and restrictions or evidence of a cancellation can disappear. Earlier agent sessions end. Review each affected area and give agents fresh permission.

After restore, an unfinished request with no provable outcome closes its area even to you until every such request there is settled. To use better records, run another checked restore. Setting a request aside can leave text you wanted changed or removed readable under current permissions. The restore cancels scheduled deletions that touch an area closed for review or have an unresolved cancellation, even if you still want them. Preview and confirm again, then wait the full delay for a bulk deletion. How often this happens and how long it lasts are unmeasured.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence. Nothing here is needed for the vote. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13 (D-209 to D-212, D-214 to D-216, D-219 to D-222, D-224, D-225) **and with Amendment 14, draft 6, which is not ratified.** This text requires 14 ratified. The rules of the core's amendment (D-223) are not in use yet, and nothing here uses them. No file is edited.

**"Old" and "New", or a row of a table with those columns:** the old text stands exactly once in the named file, and no accepted amendment and no text of Amendment 14 replaces it. In a table row `\|` is the character `|`.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§5.2, 12.6, 14.1, 14.2, 14.4 to 14.7, 24 (R-20) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | T13, X17, X30, V-61, BULK-1, RL-1, BK-3, BK-10, BK-11, the C-rows of the two tables; the new rows W-61 and W-68 in §4.10 |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` | its new text of §14.2, and U4 |
| `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` | its A8, and W-38 |
| `UPMS_D4_0_85_Amendment_14_Draft_6_2026-12-25.md` | `0ce7d062eadb8e9e36da12a758cf6b13c7fef9c93447dc101acdcb7adf06fc31` | joined, not changed |
| `UPMS_D4_0_85_Amendment_11_Draft_8_2026-12-25.md` | `8ee44cbf30bd9c5355a3be5e6221df0272d6bec255acff91bd6e18276b42f9e5` | not ratified; this text works with each of its three choices |

**Scientific record: none material,** because these are rules for recovery; no meaning of D1 or method of D2 changes.

**SERIOUS CHALLENGES that stay open until the owner decides:** SC-P36R-01 (the safety start of §14.2 decides the request that U4 needs open) and F-B29-01 (§14.4 step 3 treats a passing outage like a row that can never be read). F-B11-05 stays with D-223 question 2 and the separate Amendment 11 decision.

## Text 6 with 9 B

**i. The safety archive decides nothing.**

Old (Amendment 8, its new text of D4 §14.2):
> and the rules above, against the state at that start.

New:
> and the rules above, against the state at that start. Any start first makes the check of §14.4 step 1 ‘Safe return’.
>
> **The safety archive** of §14.4 step 1 is not such a start. Use the safety writer of §14.5, which resolves nothing. If it cannot be made, nothing is replaced, except where §14.4 step 1 lets the owner go on beside a lost store.

Old (D4 §14.5, "Copy policy and inventory"):
> - Each deletion is verified by listing.

New:
> - Each deletion is verified by listing.
> - **The safety archive.** A safety archive uses this separate local publication and accounting rule. It runs no ordinary current transition, next-run resolution or retention. Seal any result under the existing rule. Before publishing, durably record its identity, cut and intended placement. Use that accounting in §12.6 to list possible and verified safety copies across abandonment, restart and replacement until verified removal. Count each identity once. Configured targets and their protection status stay as they are.

Old (D4 §14.5 step 4):
> The deadline covers every wait and extension.

New:
> The deadline covers every wait and extension. The safety copy takes H after steps 1 to 3, uses P = H and skips the wait and extension steps. Its manifest lists exactly the operations without decisions in that prefix.

**ii. Before and after the exchange (§14.4 step 1).** "Exchange" is the moment at which the restored instance takes the place of the existing one.

Old (D4 §14.4 step 1):
> 1. **Node or site loss:** promote the secondary's standby;

New:
> 1. **For every fault class:**
>    - **Approval and safety copy.** Before replacing any existing instance require the applicable owner authorization under §14.7 and a usable safety archive under §14.5, except on the stated permanent-loss path. A test restore uses only private state and leaves live service alone (§14.5).
>    - **One change of instance.** With an existing instance, running or stopped, first freeze its writes, resolvers, scheduled execution and archive triggers. Stage all local checks privately. Allow only the safety-copy bookkeeping and a durable restart fence on the old side. Stage no writes to a real peer, target, mirror or provisioned credential. Keep a single writer. Before exchange, durably bind the old and staged identities, the verified inputs, consent and remaining obligations to one recoverable cutover record. On restart establish which instance was installed before releasing either. An unpublished attempt may be discarded. Remove its opened material and pending files before retry. After exchange, finish the remaining obligations once under the same restore identity before serving. This includes the unresolved-copy record for an archive, required log copies, credential publication where applicable, live purges and both applicable fences. Apply the existing replica admission gate. A newly reachable conflicting copy blocks completion. Do not overwrite it to make the gate pass.
>    - **Safe return.** Bind the frozen instance's log, relevant outcome rows and outstanding holds to this attempt. Before reading other histories or outcomes for replacement, durably fence the frozen instance. Compare every available authenticated copy and verify that a row belongs to the same operation and history. A missing required read stops the attempt. Release the fence only after establishing that the old state enforces every applicable control and hold established by the attempt, or after checked replacement enforces them. If this check was interrupted, complete it before releasing service, resolvers, processors or the controller. A fault on the staged side alone can still allow safe old return.
>    - **A store that is lost for good.** A temporary or indeterminate failure permits no bypass. On established permanent loss, the owner may authorize recovery beside the retired instance, durably fenced from use, as step 2 says. Acknowledgement waives no known control or hold and no authorization or proof required for this path.
>    - **Conflict and damage.** Conflict between authenticated histories refuses. Damage to an item needed to decide an outcome or enforce a control blocks recovery unless independent verified evidence supplies that fact. With nothing to replace, contain only where the affected scopes and their protections can be enforced, otherwise refuse. A contained disputed control cannot be set aside as though its outcome were unknown.
>    - **With nothing to replace.** Retry an incomplete load from an authorized source. Once a verified load is durable, keep it closed at a temporary failure and resume from the last verified point. Report the blocked step and release opened material. Permanent refusal requires a new authorized attempt or a repaired source. Keep the new-owner prompt sequence and permit authorized status and repair while closed.
>
>    **Node or site loss:** promote the secondary's standby;

Old (D4 §14.4 step 1, "Archive"):
>    - Over a live instance whose positions are later than the archive's, this needs the owner's confirmation, and a local archive of the live instance is written first.
>    - Every archive restore writes

New:
>    - Every archive restore writes

**iii. One log, one question (§14.4 step 2).**

Old (D4 §14.4 step 2):
> Verify their chains, and **prove that one holds the latest position**:

New:
> Verify their chains. Two authenticated copies that differ at a position that both hold are a conflict (step 1). Otherwise the longest is the chosen log, which alone does not prove it the latest. **Prove that one holds the latest position**:

Old (D4 §14.4 step 2):
> Step 3 then runs with the latest available log

New:
> Keep archive choice, the local-log witness and replica continuity questions distinct from gap consent. Before replay, ask once about the named gap. Before the answer say that yes authorizes replacement if all checks pass, that evidence of a cancellation may be missing and that the restore cancels affected schedules. Bind the answer to the archive and cut, chosen log and head, proof and gap. If any changes, ask again. No, invalid input or end of input ends that attempt. §14.7 says which credential answers. **For a lost store,** record acknowledgement of lost old-store outcome evidence separately from log-head proof, bound to the retired instance and the verified recovery inputs. Show the gap and safety-copy status before consent. Contain every scope under §14.6 and separately hold every identifiable undecided entry, even when the head is proved. Require the existing recovery authorization and any required live authorization. If either cannot be established, refuse. Step 3 then runs with the chosen log

**iv. The replay (§14.4 step 3).**

Old (D4 §14.4 step 3):
> The log is processed once, in position order, against it:

New:
> The log is processed once, in position order, against it. **Two rules go before every sentence of this step,** also where one names a missing record or a lost text without a condition:
>    - **Blocked, absent or lost.** Reassert a verified committed barrier from its verified replay facts. Read result bytes only where required for the operation at hand. Report a reference missing only on proved absence from the required state. A required read or apply blocked for now reports the actual cause and records no absence, loss or hold for that cause. A permanent failure follows the conflict rule above. This step governs the redaction row in §14.1. Enforce a verified redaction and purge its original before service. If Amendment 11 choice 1 is ratified, apply its post-replay classification and entitlement rule to the replacement and all its projections. Otherwise, including choices 2 and 3, use the existing missing-since-restore marker for proved absence from the required recovery state. Assert loss only when independently established. A blocked required check establishes neither absence nor loss. This rule authorizes no search of other backups.
>    - **Dispositions and holds.** A row or disposition alone clears nothing. Match the old entry, R, scope, choice and binding on the authenticated history. Independently establish R's successful canonical outcome, then finish any missing matching decisions under the required durability rules. Keep the historical operation and its hold in place until both decisions are durable and the disposition is installed. Ordinary start may finish those records for an independently established matching R. It never executes or decides a held historical request. A held historical request leaves its hold only under the disposition rule or when a new checked restore applies its verified historical outcome. See §14.6. A conflicting or damaged R follows the conflict rule and cannot authorize a child. On repeat, identify R and any child first. An authorized repeat of an admitted R or child follows §14.2 for its own binding and renews no identity. Before admitting a fresh R for reissue, check any required replacement. Proved loss gives `payload_unavailable{reason: reissue_replacement_lost}`. A temporary block gives its cause under §14.2. A fresh child starts only after both matching decisions of R are durable. If R is durable and an unadmitted child is blocked, preserve the disposition and report only the child's established facts. Gate all receipts and results on current release checks. A surviving result blocked at opening gives a delivery refusal. Only proved absence gives the missing-result receipt.
>
>    The branches:

Old (D4 §14.4 step 3):
> is replayed like any committed operation: its own idempotency row

New:
> is replayed like any committed operation. Recover the result record only when it survives. Recreate the bound idempotency row and receipt separately: the row

Old (D4 §14.4 step 3):
> `dispositioned` gives `disposition`, with no effect applied, and a `disposition` decision with the receipt is appended; a row whose outcome conflicts with a decision entry or cannot be read contains the scope. If no row is present,

New:
> `dispositioned` applies no effect and follows the rule on dispositions. If the row is proved absent,

Old (D4 §14.4 step 3, `--reissue`):
> If the replacement text of a correction or redaction can no longer be recovered, `--reissue` is refused with `payload_unavailable{reason: reissue_replacement_lost}` and changes nothing: the entry stays unresolved and its scope contained until the owner sets it aside. Setting it aside applies neither the correction nor the redaction. The owner is told that the original stays in force, and that its text can be served again once its payload is available, and corrects, redacts or deletes it by a new request.

New:
> A refusal at the check of the replacement comes before R is logged and changes nothing: the entry stays unresolved and its scope contained. *Before a set-aside is confirmed,* say that the old request will not be carried out, whether the original can be served when available under current restrictions, and which new request the owner may make.

Old (D4 §14.4 step 3, "Containment"):
> A scope stays contained until every unresolved entry in it is dispositioned. This containment is restore's rule only: ordinary start-up resolution (§14.2 (d)) runs against the latest committed state and decides such an entry `void` (D-150).

New:
> A scope stays contained until every unresolved entry in it has left its hold under the rule on dispositions.

Old (D4 §14.4 step 3):
>    - Permission, configuration and grant state is applied only when its revision number is newer than the replay state's.

New:
>    - Permission, configuration and grant state is applied only when its revision number is newer than the replay state's.
>    - **Scheduled deletions.** Keep the scheduled-deletion controller closed until the restore's cancellations are durable and installed. Cancel each still-scheduled deletion that names or targets a restore-held or §14.6-contained scope, may overlap such a scope, or is named by a held cancellation. Replay the restore entry's cancellation list by deletion identity before admitting the controller, even on an older cut. Keep committed cancellations and barriers. This states no outcome for the earlier request. Record the reason ‘cancelled by restore’ and show it through authorized deletion status. To delete after a restore cancellation, make a new preview and confirmation and wait the full ordinary delay if bulk.

Old (D4 §14.4 step 3):
> Only after the whole log has been processed is the replay state made the serving state: tombstones then purge restored payloads and block their units, and barriers are established.

New:
> The replay state is made the serving state only after the whole log has been processed, tombstones have purged restored payloads and blocked their units, barriers are established and the remaining obligations of step 1 are finished.

Small places:

| Place | Old | New |
| --- | --- | --- |
| D4 §5.2, `restore_record` | SC-D446-01), `credentials_replaced?` | SC-D446-01), `cancelled_deletions[]` (§14.4 step 3), `lost_evidence_acknowledged?` (§14.4 step 2), `credentials_replaced?` |
| D4 §12.6, the controller | it, and only after `execute_at`. | it, and only after `execute_at`. After restore, the controller also waits for §14.4 step 3. |
| D4 §12.6, "Surfaces" | archive row whose cut lies | archive row, and every safety copy in the accounting of §14.5, whose cut lies |
| D4 §14.1, `restore` | it left unresolved, and `credentials_replaced` | it left unresolved, the identities of the deletions it cancelled with reason ‘cancelled by restore’, an acknowledged loss of old-store outcome evidence (§14.4 step 2), and `credentials_replaced` |
| D4 §14.2, its opening | A `disposition` resolves its entry without stating whether the operation historically committed. | Count a disposition as a decision only when §14.4's matching-decision rule is satisfied by the prefix and bound state. It establishes no historical commit or void. |
| D4 §14.2 (d) | not yet decided by a `disposition` is **not decided at start-up by any rule** | still held under the rule on dispositions of §14.4 step 3 is **not decided at start-up by any rule** |
| D4 §14.2 (d) | recorded outcome evidence for it is recovered (a decision entry or an outcome row from a copy found later) or the owner dispositions it | that rule ends the hold |
| D4 §14.2 (d) | a `disposition` decision is appended from the row's receipt | that rule applies |
| D4 §14.2 (d) | An entry that already has a `disposition` decision is resolved, and start-up runs nothing for it | For an entry that already has a `disposition` decision start-up runs nothing, and that rule says whether it is resolved |
| D4 §14.2 (d) | from R's replayable state (SC-D445-01). | from R's replayable state where that rule establishes R (SC-D445-01). |
| Amendment 9, A8 | is dispositioned, such a scope | has left its hold under the rule on dispositions there, such a scope |
| Amendment 9, A8 | the last disposition, a containment | that, a containment |
| D4 §14.4 step 3 | in neither the restored state nor | proved absent from both the restored state and |
| D4 §14.4 step 3 | cannot be applied keeps its scope closed. | can never be applied follows the conflict rule. |
| D4 §14.4 step 4 | Commit a **restore record** naming | Among the remaining obligations of step 1, commit a **restore record** naming |
| D4 §14.4 step 4 | with the unproven interval). | with the unproven interval), and separately an acknowledged loss of old-store outcome evidence. |
| D4 §14.4 step 4 | controls and objections (restore ⟨id⟩)". | controls and objections (restore ⟨id⟩)". It also says what step 2 says on cancellations. |
| D4 §14.4 step 5 | 5. Serve in R12's order: | 5. When these obligations are finished, serve in R12's order: |
| D4 §14.5 step 4 | copies a **decision-closed prefix**: a | seeks a **decision-closed prefix** within the limit below: a |
| D4 §14.5 step 4 | (§14.2), though it states no historical outcome. | only as the opening of §14.2 says. |
| D4 §14.5 step 4 | Restore contains those entries' scopes (§14.4 step 3), | A restore checks them under §14.4 step 3, |
| D4 §14.5, "Targets" | One archive is written to | The safety archive follows its own rule below. One archive is written to |
| D4 §14.6 | restore (§14.4) sets every scope's `containment` to its restore identity (§5.2). | restore, or an acknowledged loss of old-store outcome evidence (§14.4 step 2), sets every scope's `containment` to its restore identity (§5.2). What any text says of the state after an unproven restore, sessions included, holds for both, also when the log head is proved. |
| D4 §14.7, "Where the secrets go" | rename, when the load completes and before any prompt of §14.4 step 2. | rename: with nothing to replace, when the load completes and before any prompt of §14.4 step 2; over an existing instance, after the exchange. After exchange finish every required rename before authenticating with the new credentials. |
| D4 §14.7, "Where the secrets go" | after the load completes and before every rename, the restored | while renames are due and before every one is done, the installed |
| D4 §14.7, "Invalidation" | authenticating at the renames, since | authenticating at the renames after the exchange, since |
| D4 §14.7, "What it establishes" | with the new owner credential. | with the new owner credential once the restored instance is installed. Over an existing instance verify required pre-exchange owner answers with the live credential through the restore command while normal service is closed. Keep the answers with the attempt. Publish required proof and consent records with the installed restore. |
| D4 §24, R-20 | archive's cut is the exported snapshot's last visible commit. The log is copied through a decision-closed prefix, so entries after the cut are applied or skipped by their own decisions. An archive whose prefix did not close within the bound lists its undecided entries, and restore contains their scopes (§14.4 step 3) | archive cut is the exported snapshot's last visible commit. The ordinary writer seeks a decision-closed prefix within §14.5's bound. The safety writer takes H without waiting. Both list exactly the undecided entries through the copied prefix. Restore checks them under §14.4 step 3. |
| Evidence, T13 (c), (d) | decide every log entry before applying any, then apply the log | check and replay each position in order under §14.4 |
| Evidence, T13 (e) | the missing replacement is listed | the missing replacement, its absence proved, is listed |
| Evidence, T13 (g) | has neither a decision nor | is proved to have neither a decision nor |
| Evidence, X17 | code \| Each of the first two contains its scope as `restore_unresolved`, never voided, and the scope stays closed until resolved; the third refuses the restore, since the entry | code; separately a damaged row that decides an outcome, with and without independent verified evidence of that fact. Run all with nothing to replace, and the contradiction and the damage over an existing instance too \| Proved absence of an outcome row holds the unresolved entry: its scope is `restore_unresolved`, and it is never voided. A temporary required-read failure stops this attempt and creates no hold or missing record (W-68 (a)). Conflicting authenticated histories refuse. With no existing instance, contain a disputed row only if its affected scopes and protections are enforceable. Never set the dispute aside. Otherwise refuse. Redundant damage changes nothing when independent verified evidence supplies the needed fact. An unauthentic mid-chain entry still refuses, since it |
| Evidence, V-61 | X17: unreadable idempotency row → scope contained. | See X17 for damage and W-68 (a) for temporary read failure. |
| Evidence, RL-1 (l) | missing since restore, its receipt | proved missing since restore, its receipt |
| Evidence, RL-1 (m) | the entry is decided `void`, | a read of the row that is blocked for now decides nothing, and otherwise the entry is decided `void`, |
| Evidence, BULK-1 | deletions proceed at confirmation \| | deletions proceed at confirmation. For a restore's cancellation run W-68 (g) \| |
| Evidence, X30 | session's cancellation refused `not_found_or_unauthorized` \| | session's cancellation refused `not_found_or_unauthorized`. For a restore's cancellation run W-68 (g) \| |
| Evidence, BK-3 | shows core §12.7's warning first. | shows core §12.7's warning first. A load interrupted before verification starts again; a verified load waiting for repair stays closed and goes on. For refused, changed and pre-exchange answers run W-68 (d), for conflicting copies W-68 (e). |
| Evidence, BK-10 (b) | it contains those entries' scopes. | it with that log alone, and with no outcome row, contains those entries' scopes. |
| Evidence, BK-10 (c) | when all its unresolved entries are dispositioned. | by the hold-exit rule of §14.4 step 3. In (c), (e) and (g): Check R's canonical outcome, both matching durable decisions, installed disposition and remaining scope holds separately from receipt or result delivery. Check delivery under §14.2. |
| Evidence, BK-10 (d) | and its closure is `undecided`. | and its closure is `undecided`. For the safety archive run W-61. |
| Evidence, BK-10 (f) | restores give O the outcome | restores match R and establish its commit, and give O the outcome |
| Evidence, BK-10 (h) | scopes stay `restore_unresolved` until dispositioned. | scopes stay `restore_unresolved` until the hold-exit rule applies. |
| Evidence, BK-10 (i) | that the original stays in force and that its text can be served again. | what §14.4 step 3 requires. This is the cut before R. The cut after R and before the child's admission is in (g), the one after its admission in W-68 (h). |
| Evidence, BK-11, C1 | as soon as the load completes, before any prompt; | on the loaded stage before replay, separately from any earlier selection or confirmation; |
| Evidence, BK-11 (e) | stop authenticating at the renames. | stop authenticating at the renames after the exchange. Run W-68 (d) with it. |
| Amendment 8, U4 | archive of the live instance (§14.4 step 1). | safety archive of the live instance, which decides nothing (§14.4 step 1; W-61). |
| Amendment 9, W-38 | → the owner is served; | → once the hold-exit rule of §14.4 step 3 applies, the owner is served; |
| Evidence, C-12.6-16 | or retry cannot execute early | or retry cannot execute early; after a restore the controller waits for its cancellations |
| Evidence, C-14.2-15 | a `disposition` for a `dispositioned` row | one only under §14.4 step 3's rule on dispositions |
| Evidence, C-14.2-16 | outcome evidence is recovered or it is dispositioned; | the hold-exit rule of §14.4 step 3 applies; |
| Evidence, C-14.4-6 | idempotency row: recorded outcome decides | idempotency row: recorded outcome decides, `dispositioned` only under the rule on dispositions |
| Evidence, C-14.4-7 | entry or unreadable: scope contained | entry, damaged or blocked for now: as X17 says |
| Evidence, C-14.4-8 | Undecided, no row: the scope | Undecided, row proved absent: the scope |
| Evidence, C-14.4-9 | Undecided, no row, preconditions fail: | Undecided, row proved absent, preconditions fail: |
| Evidence, C-14.4-11 | original result record, or receipt | original result record, or on proved absence receipt |
| Evidence, C-14.4-12 | processed; then tombstones purge restored payloads | processed, restored payloads purged and the remaining obligations of §14.4 step 1 finished |
| Evidence, C-14.4-13 | rendered "missing since restore" \| | rendered "missing since restore", on proved absence only \| |
| Evidence, C-14.4-14 | cannot be applied keeps its scope closed | can never be applied follows the conflict rule, as in X17 |
| Evidence, C-14.4-22 | a newer live instance needs confirmation and writes a local archive first | any existing instance needs its authorization and first writes a safety archive, except on the permanent-loss path; the old one returns only on established safe return |
| Evidence, C-14.4-25 | archive, proof and unproven interval; | archive, proof, unproven interval and, separately, acknowledged lost evidence; |
| Evidence, C-14.4-26 | when every unresolved entry is dispositioned | by the hold-exit rule of §14.4 step 3 |
| Evidence, C-14.4-34 | lost is refused and changes nothing; setting it aside applies neither the correction nor the redaction, and says so first | proved lost or blocked for now is refused before R with that cause and changes nothing; after R a blocked child leaves the disposition in force; a set-aside says first what §14.4 step 3 requires |
| Evidence, C-14.5-6 | Log copied to a head read after the dump; entries after the cut carry their decisions | Read H after steps 1–3 and copy through P under §14.5; entries after the cut carry their decisions or are listed as undecided |
| Evidence, C-14.5-14 | dated policies with verified removal; | dated policies with verified removal; the safety archive runs none of their transitions and has its own accounting; |
| Evidence, C-14.5-20 | restore contains their scopes \| | the safety archive does not wait; restore checks the listed entries under §14.4 step 3 \| |
| Evidence, C-14.7-3 | completes, before step 2's prompts | completes, before step 2's prompts, or over an existing instance after the exchange |
| Evidence, C-14.7-8 | the new owner credential \| | the new owner credential, and before an exchange with the live one \| |

Each C-row below gains the named case. Its status keeps `covered` for exercised behavior and becomes "covered; open: ⟨that case⟩".

| C-rows | Case, open |
| --- | --- |
| C-12.6-15, -16 | W-68 (g) |
| C-14.2-15 | BK-10 (e), W-68 (h) |
| C-14.2-16 | BK-10 (h), W-68 (f), (h) |
| C-14.4-3, -23 | W-68 (e) |
| C-14.4-4, -12, -19 | W-68 (b) |
| C-14.4-6 | W-68 (h) |
| C-14.4-7, -14 | X17, W-68 (a), (e) |
| C-14.4-8, -9, -13 | W-68 (c) |
| C-14.4-11 | BK-10 (g), W-68 (h) |
| C-14.4-22 | W-61, W-68 (a), (d), (e) |
| C-14.4-24, -25 | BK-3, W-68 (d), (e) |
| C-14.4-26 | BK-10 (c), W-68 (h) |
| C-14.4-31 | BK-10 (f), W-68 (h) |
| C-14.4-32, -34 | BK-10 (g), (i), W-68 (h) |
| C-14.5-6, -14, -20 | W-61 |
| C-14.6-1, -3 | W-68 (e) |
| C-14.7-3, -8 | BK-11 (e), W-68 (b), (d) |

Evidence §4.10 adds:

> | W-61 | §§12.6, 14.2, 14.4 step 1, 14.5; U4, BK-10 | The safety archive before a restore | **Safety path,** over an instance that was running and over one that was stopped. Seed one open entry and one open archive entry. Check the frozen positions in each enabled log and in the old store. The copy has P = H without a wait, the exact undecided list and its own name. Its accounting is separate, and no ordinary current transition, retention or configured target changes. Kill after copy publication and before the inventory write. Require exactly one accounted surviving copy or verified removal, including after successful exchange. On repair, run ordinary start and, for the archive entry, its next ordinary writer run. Check one outcome and one decision per entry. Fail the copy, and separately keep the key store out: nothing is replaced. Block the required log copy separately from the key store. Require no exchange and the exact blocked step. After a successful exchange and restart, an extant safety copy appears once in deletion status even when the chosen cut never held its inventory row. **Ordinary archive,** separately: put an identifiable append after payload and key collection and before the actual H read, and require it in the prefix. Keep the separately bound old-row control. Use BK-10 (a)/(b)/(d) for extension and expiry |
> | W-68 | §§12.6, 14.2 (d), 14.4, 14.6, 14.7; X17, BK-3, BK-10, BK-11 | A restore that cannot make a check | Show that each fault fired, and keep separate absence, damage and conflict controls. **(a) Before the exchange.** Fault an actual required database row read and a separate required key or payload access. Show the exact blocked step. Compare old and new effects, decisions, holds, peer writes and approvals by identity. Of the attempt only the accounted safety copy may remain. Recover old service in the safe-return control. Separately kill after examining a later applicable control or hold and before the next check, then try old service, processor release and the due deletion. Require closure until safe return or replacement is established. After repair the result equals an undisturbed restore's, by identity and bytes. **(b) After it.** Block an actually remaining rename, log copy, fence, record or purge. In separate runs kill at exchange, between renames and between an installed effect and its progress mark. Require no old or new release across the unsafe interval. The next start completes each once before the first read. **(c) Nothing to replace.** Prove or acknowledge the head, then fault the replay: closed, no containment or missing reference for that cause, and the next start goes on. **(d) The question.** Exercise fresh and existing instances separately. Before exchange there are no changes to real logs, mirrors or provisioned credentials from the restore, apart from the specified safety bookkeeping and fence. Refusal, invalid input or EOF gives no replacement. An existing safety copy remains accounted. Changed inputs require the corresponding new answer. After exchange check required renames before first authentication and all remaining obligations before first service. **(e) History.** Require refusal on conflict, retry on a temporary required read, and fenced old service plus gap acknowledgement on permanent loss. Include a gathered-copy protection or hold found before a failed selection. Recover the matching old-only outcome into replay. Use two agreeing logs of different lengths. Require the longer and verify proof separately. With a proved head and permanently lost store, verify recorded consent and both kinds of containment. **(f) Later evidence.** Restore a newer archive that holds the row of a held entry: decided from the row, and the hold is gone after a restart. Retain the complete agreed suffix including the earlier restore, its hold and later controls. **(g) Scheduled deletions.** In a proved restore seed a held cancellation of a cross-scope target and a separate unaffected eligible schedule. The former cancels and the latter runs once. At the actual controller-admission boundary race a due schedule against restoration. Check exact cancellation identities, reason, zero barrier or purge for cancelled schedules, and preserve an already committed barrier. Restore an agreeing older cut and the full suffix, then compare installed schedules and effects. Keep a changed-authorization control. In a separate unproven restore whose gap hides a cancellation, every schedule cancels. **(h) R.** Kill before R's entry, after its canonical outcome, between its decisions and after both. Check both matching decisions and hold state at every cut, including a bare disposition at ordinary start, and no child before both are durable. Interrupt the already-admitted child, its retry and its result opening independently, and require one effect on repair. For live replies use BK-10 (g) and W-66. A wrong binding and a void R leave the entry held. Block the replacement text before R: no log entry, no row |

*Kept and shown* to the owner, with the vote: the open changes; where and why a restore stopped; the cancelled deletions; why an old instance stays closed; whether a usable safety copy exists.

## The joins

**Amendment 14, draft 6.** Bind the ratified successor hash and recheck the §14.2 insertion anchor. Use its timely-admission rule in §§12.6 and 18 and C-12.6-14a/-15. In §14.5 and C-14.5-14, BK-2 and BK-6 use its separate ordinary publication and retention and this amendment's safety-copy accounting. In §14.4 step 3's R, child and missing-result sentences apply §§14.2 and 18 to the actual blocked binding and wire fields. In BK-10(g) and C-14.4-32 keep intact live R opening, the pre-R cut's proved-absent receipt and the fresh pre-entry child as separate runs. W-68(h) adds the already-admitted child and restart-hold cuts. W-39 checks authenticated admission and its absence for the log-only reply. W-66 keeps its repaired archive ordering, restart and restore controls. W-66 and W-68 use the final reply accounting and deadline precedence, including the sole `release_unavailable` envelope when accounting cannot commit. Keep the log-only cuts in C-14.3-7 distinct from the replica cuts.

**Amendment 11, draft 8.** Under choice 1, the first archive confirmation comes before live-instance reads for the restore, canonical load or the safety copy. Require separate live authorization and any proof or gap consent. T04, X12, BK-1, U4, C-14.4-13/-35 and W-42 use the selected recovery state and applied log. U4 also uses W-61's stopped-instance safety cut. Without choice 1, retain the current offer and missing-reference evidence and leave the D-223 donor gate open. Under choice 1 the words "on proved absence only" in C-14.4-13 belong to its generic branch.

## The sweep

I searched the ratified texts, joined with Amendment 14 and this one, and read each hit as its builder or tester.

| Searched, with a restore | Fits, or points to the rule | Changed |
| --- | --- | --- |
| "undecided", "unresolved", "disposition" | §§14.1, 14.4 step 3, 18, R-11; Q4-1, RL-1 (n), T13 (g), BK-4; Amendment 8, U4 and V3 | §§14.2, 14.5 step 4, R-20; A8; BK-10, C-14.2-15, -16, C-14.4-26 |
| "missing", "lost" | §§6.2, 12.6, 14.2; RETRY-1, Q3-9. Governed by the first rule of step 3: its redaction clause (D-205 A3), T04, X12, BK-1 | §14.4 step 3; T13, RL-1, X17, V-61, C-14.4-7 to -14 |
| `execute_at`, `deletion_too_late`, "scheduled" | §§12.6 and 18 of Amendment 14, "still scheduled" included; C-12.6-14 to -15; X12, whose scopes no hold touches | §12.6, C-12.6-16 |
| "archive", "inventory", "copy", "failed" | §14.5 "Targets" step 4, BK-1, BK-2, BK-5 (f), BK-7: configured targets only | §§12.6, 14.5, C-14.5-6, -14, -20. The freeze names archive triggers, since an orderly stop would run an ordinary archive |
| "unproven", "acknowledge", "session" | Amendment 4's question; BK-4, C-14.4-28 to -30. By the last sentence added to §14.6: §§2, 12.6, 14.7, 18, C-14.6-1, C-14.7-5 | §§14.4 step 2, 14.6 |
| "credential", "rename", "serve", "start" | §§4.2, 14.3, R-25, R-26; T156, V-2, V-8, W-39, C-14.7-1, -4 to -7, -9; Amendment 8, §5.4 | §§14.4 steps 3 to 5, 14.7; BK-11, C-14.4-12, -22, C-14.7-3, -8 |

## Limits: what is not proved

- I ran no product test and measured nothing. W-61 and W-68 have not run. In the working tree a restore exchanges the instances first and replays afterwards.
- Time spent closed counts toward the existing replica-protected site-loss target of four hours. A missed target waives no required check. The separate D-223 rules await their downstream texts.
- Where the fence and the cutover record are stored is left to the builder. Restart checks precede service and work without the key store.
- If a permanent loss also takes what checks the live credential, the path beside the lost store refuses. A restore on a machine with nothing to replace is left.
- A lasting failure, after the exchange, in work that the staged copy had completed reopens the claim that this work can be staged.

## Where each finding stands, and what is not word for word

The map names the common rules and the places that use them. Open changes are listed below. Everything else in the review's quotation marks stands as written.

| Finding | Where | What differs, and why |
| --- | --- | --- |
| F-A17-12, -23, -28 | Step 1 owns the common rules. The lost store is in step 2 | Would stand twice: each text once, the other named places point. In X17 mine: the scope's state and "never voided" |
| -13, -26 | Step 3 owns hold exit and repeats | Would stand twice: §14.5's prefix loop points to §14.2, and BK-10 (i) to (g) of Amendment 14 for the cut after R and before the child |
| -14, -25 | Steps 1, 2, 4, 5; §14.7; W-68 (d) | Approval and safety archive stand with the rules for every fault class, since the old place is for archives only. §14.7 holds the live credential, W-68 (d) the outcomes; step 2, BK-3, BK-11 and the C-rows point. Mine: "archive triggers" in the freeze |
| -15, -22 | Step 3, first rule; the join with Amendment 11 | None |
| -16, -24 | §§12.6, 14.5, R-20; W-61 | Would stand twice: "Targets" points. Mine: configured targets and their protection status stay as they are |
| -17, -27 | Step 3 owns cancellation; §12.6; W-68 (g) | Timely admission stands once, in Amendment 14; here only the wait after a restore. The schedule that runs is in a proved restore, since a gap closes every scope |
| -18, -19, -29 | The join with Amendment 14; W-61, W-68 | "Covered" and "open" stand in one table for all C-rows |
| -20, -21, -30 | "For you"; Limits | Added: "(recommended)", and "Every area then … end", because -23 brings that loss to a proved log too |
| -31, -32 | This table; the cuts | The corrected rows are merged here. The lists of mutants are gone, as the outcomes reject them |

## Lineage

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_17_Draft_3_2026-12-25.md` (names the earlier ones) | `ed20810e23197b159023dd6946a87e41fc3984299d13afcb393c95637912b324` |
| `UPMS_D4_0_85_Amendment_17_Sol_Review_3_2026-12-25.md` | `ee380cf8649e7559732fcc759fa28aa0ad34f9e63b781b2f5b9fd9f8c612ecfa` |
| `UPMS_D4_0_85_Amendment_14_Sol_Review_5_2026-12-25.md` | `c99396fcd7cb182a07a40a8d078e27d6d68183500d8dfbda77d399d7c4b58017` |
