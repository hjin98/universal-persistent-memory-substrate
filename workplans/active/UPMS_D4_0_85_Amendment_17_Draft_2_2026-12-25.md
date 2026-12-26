# D4 0.85 · Amendment 17, draft 2: a restore that meets unfinished work or a passing failure

25 December 2026 · Written by Claude (AI, Opus 5.6), partly in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified, not built.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

One vote (6 with 9 B), for future code. It needs Amendment 14 first.

"Open change": asked for, with no recorded result. "Safety backup": made of your present memory before an older backup replaces it.

**You restore a backup. A change is still open, or something cannot be read for a moment. What should happen?**

**Yes (recommended).** The safety backup decides nothing. UPMS checks the chosen backup before it replaces your memory. If a check fails or records conflict, it stops, and your present memory can start again. Only proof, or you, settles an open change. A passing failure is never called a loss.

**The price.**

- Your memory is off during these checks. After the replacement, or if the computer is gone, a failure keeps it closed until repaired, perhaps past the four-hour target. Without a usable backup it never reopens.
- If your present memory lacks a later removal, restriction or cancellation, it stays closed until a restore succeeds.
- If the restore stops, the next start may carry out open changes. The safety backup stays.
- You get new passwords and service keys. Links made earlier stop working.
- Work can be missing in two ways. What neither the backup nor the record of changes holds is lost, even if every check passes. If that record cannot be proved complete, you are asked once: yes can bring back deleted text and lose restrictions. Agents then wait for your review. After that yes, backups of the old history can no longer replace this memory.
- An open change keeps its whole area closed, to you too, until all there are settled. One that you set aside does not happen: text you wanted removed can stay readable.
- Scheduled deletions in areas that wait for you are cancelled. You must ask again.
- A removal holds even if its cleaned text is lost. Then you have neither.

**No or blank.** Today's rules stay. The safety backup can settle an open change. A passing failure can close an area or count as loss, after your memory was replaced. Not measured: how often, how long.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence. Nothing here is needed for the vote. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13 (D-209 to D-212, D-214 to D-216, D-219 to D-222, D-224, D-225) **and with Amendment 14, draft 3, which is not ratified.** This text requires 14 ratified at the hash below; if 14 changes, the two are joined again. The rules of the core's amendment (D-223) are not in use yet, and nothing here uses them. No file is edited.

**"Old" and "New", or a row of a table "Small places":** the old text stands exactly once in the named file, and no accepted amendment and no text of Amendment 14 replaces it. In a table row `\|` is the character `|`.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§5.2, 12.6, 14.1, 14.2 (d), 14.4 steps 1 to 3, 14.5 step 4, 14.7, 24 (R-20) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | T13, X17, V-61, BK-10, BK-11, C-12.6-16, C-14.2-16, C-14.4-7, -12, -22, -31, -34, C-14.5-6, -20, C-14.7-3, -8; the new rows W-61 and W-68 in §4.10 |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` | its new text of §14.2 |

Read with them, unchanged: `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md`, `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485`, its question to the owner; `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md`, `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f`, its A8 and A9; `UPMS_D4_0_85_Amendment_14_Draft_3_2026-12-25.md`, `21aa72de68b02b744d3ee30b9b8434578220e78a82b5a803fe713c2b649a6ee7`.

**Scientific record: none material,** because these are rules for recovery; no meaning of D1 or method of D2 changes.

**SERIOUS CHALLENGES that stay open until the owner decides:** SC-P36R-01 (the safety start of §14.2 decides the request that U4 needs open) and F-B29-01 (§14.4 step 3 treats a passing outage like a row that can never be read). F-B11-05 (a cleaned text that survives only in another copy) belongs to Amendment 11.

## Text 6 with 9 B

**i. The safety archive decides nothing.**

Old (Amendment 8, its new text of D4 §14.2):
> and the rules above, against the state at that start.

New:
> and the rules above, against the state at that start.
>
> **The safety archive** of §14.4 step 1 is not such a start. Its path runs no resolution, also not through a target, the inventory or §14.5's rule on open archive entries. It changes no configured target. It writes one separately named local copy and records it, so that a deletion counts it (§12.6). Only this copy and its record may outlast an ended restore. They advance no earlier operation and alter none of its evidence. If this cannot be done, nothing is replaced.

**ii. Two parts (§14.4 step 1).**

Old (D4 §14.4 step 1):
>    - Over a live instance whose positions are later than the archive's, this needs the owner's confirmation, and a local archive of the live instance is written first.

New:
>    - Over a live instance whose positions are later than the archive's, this needs the owner's confirmation, and a local archive of the live instance is written first.
>    - **Over an existing instance,** running or stopped, and for every fault class, the restore has two parts. The instance's writes, resolvers and scheduled execution are frozen first.
>      - **Before the replacement, on a private staged copy:** the safety archive, the load, step 2, and every check, replay and purge of step 3. Apart from the safety copy's record, the log copies in use are read and not written. No deletion controller starts. The inputs are verified again at the end. A failed check, a no or an ended input ends the attempt and names the step and the cause. The staged copy and everything opened are removed, after a crash before the next restore. The existing instance may start again with its credentials.
>      - **After the replacement, with the new instance closed:** the renames of §14.7, the new log entries in every enabled copy, the restore record (step 4), and the purges and fences on the live surfaces. Only then does it serve. One durable record names the chosen log, the acknowledgement, the restore and what remains. If a step is blocked, the instance stays closed, and the next start completes what remains, once.
>    - **When the existing instance may not return.** If the chosen log holds a committed removal, restriction or cancellation that it lacks, it stays closed, also after a restart, until a restore succeeds.
>    - **If its log or its outcome rows cannot be read,** nothing is replaced. If this will not pass, the owner may confirm that the restore goes on as with nothing to replace. An entry whose outcome only those rows held is then held.
>    - **With nothing to replace,** as after the loss of the machine, an incomplete load is never served and is run again. From a complete load on, the instance stays closed at a blocked step of steps 2 to 4, and the next start goes on there.

**iii. One log, one question (§14.4 step 2).**

Old (D4 §14.4 step 2):
> Verify their chains, and **prove that one holds the latest position**:

New:
> Verify their chains. If two of them differ at a position that both hold, refuse the restore. Otherwise the longest is the chosen log, which alone does not prove it the latest. An outcome row of the existing instance is evidence for step 3 if it is bound to the same operation. Refuse before the replacement if the replay cannot account for each removal, restriction, cancellation and hold that this instance or a gathered copy is known to have. **Prove that one holds the latest position**:

Old (D4 §14.4 step 2):
> Step 3 then runs with the latest available log

New:
> Over an existing instance the owner acknowledges before the replacement. The prompt names the archive, the chosen log and its head, and says that yes also authorizes the replacement if the checks pass. If one of these changes, ask again. The acknowledgement waives only the unproven interval, never a known control or hold. Step 3 then runs with the chosen log

**iv. The replay (§14.4 step 3).**

Old (D4 §14.4 step 3):
> The log is processed once, in position order, against it:

New:
> The log is processed once, in position order, against it. **For every sentence of this step:**
>    - *Blocked for now.* Verify the entry, its binding and the outcome evidence that it needs. A required read or apply that is blocked for now records no decision, absence, loss or hold; step 1 says what happens. Absence and loss must be established, never inferred from a failed read.
>    - *Conflict or damage.* If evidence conflicts, a required row is proved damaged or an effect can never be applied, a restore over an existing instance is refused. With nothing to replace, contain the authenticated affected scopes, or refuse if they cannot be established.
>    - *A disposition needs its resolution.* A `disposition` decision or a `dispositioned` row counts only with R for the same old position, binding, scope and choice, authenticated in the chosen log, and with R's commit established. Then complete what is missing of `commit(R)` and the `disposition`. Otherwise the entry stays held.
>
>    The branches:

Old (D4 §14.4 step 3):
> ; a row whose outcome conflicts with a decision entry or cannot be read contains the scope. If no row

New:
> . If no row

Old (D4 §14.4 step 3, `--reissue`):
> If the replacement text of a correction or redaction can no longer be recovered, `--reissue` is refused with `payload_unavailable{reason: reissue_replacement_lost}` and changes nothing: the entry stays unresolved and its scope contained until the owner sets it aside. Setting it aside applies neither the correction nor the redaction. The owner is told that the original stays in force, and that its text can be served again once its payload is available, and corrects, redacts or deletes it by a new request.

New:
> A repeated `--reissue` goes on with the R and the new request that exist. A fresh one reads the replacement text of a correction or redaction before R is logged. If it cannot, it is refused with the cause (§14.2) and changes nothing; the cause is `reissue_replacement_lost` only when the loss is proved. The new request's identity is recorded with R, and it starts only after both decisions of R are durable. *Before a set-aside is confirmed,* say that the old request will not be carried out, whether the original can be served when available under current restrictions, and which new request the owner may make.

Old (D4 §14.4 step 3):
>    - Permission, configuration and grant state is applied only when its revision number is newer than the replay state's.

New:
>    - Permission, configuration and grant state is applied only when its revision number is newer than the replay state's.
>    - **Scheduled deletions.** Before the instance serves, every deletion still `scheduled` in a scope that this restore holds, or contains under §14.6, becomes `cancelled`, and nothing of it is deleted. The restore record and its log entry name it, so a later restore keeps it cancelled. Only a new preview and confirmation order it again (§12.6).

Old (D4 §14.4 step 3):
> Only after the whole log has been processed is the replay state made the serving state: tombstones then purge restored payloads and block their units, and barriers are established.

New:
> The replay state is made the serving state only after the whole log has been processed, tombstones have purged restored payloads and blocked their units, and barriers are established.

Small places:

| Place | Old | New |
| --- | --- | --- |
| D4 §5.2, `restore_record` | SC-D446-01), `credentials_replaced?` | SC-D446-01), `cancelled_deletions[]` (§14.4 step 3), `credentials_replaced?` |
| D4 §12.6 | a cancelled deletion never executes. | a cancelled deletion never executes. A restore cancels it too in a scope that it holds or contains (§14.4 step 3). |
| D4 §14.1, `restore` | the positions of the operation entries it left unresolved, and `credentials_replaced` | the positions of the operation entries it left unresolved, the deletions it cancelled, and `credentials_replaced` |
| D4 §14.2 (d) | and not yet decided by a `disposition` is **not decided at start-up by any rule** | and still without a durable decision is **not decided at start-up by any rule** |
| D4 §14.2 (d) | until recorded outcome evidence for it is recovered (a decision entry or an outcome row from a copy found later) or the owner dispositions it (§14.4 step 3; | until a new restore decides it from recorded evidence or the owner dispositions it (§14.4 step 3; |
| D4 §14.2 (d) | if it has a `dispositioned` outcome, a `disposition` decision is appended from the row's receipt and nothing runs | if it has a `dispositioned` outcome, nothing runs, and its `disposition` decision is appended if §14.4 step 3's rule on its resolution holds |
| D4 §14.4 step 3, "Containment" | A scope stays contained until every unresolved entry in it is dispositioned. | A scope stays contained until every unresolved entry in it has a completed disposition. Finding a copy changes nothing: only a new restore may decide the entry from it. A review that §14.6 requires remains. |
| D4 §14.5 step 4 | It copies a **decision-closed prefix**: a log | It seeks a **decision-closed prefix** within the limit below: a log |
| D4 §14.5 step 4 | The deadline covers every wait and extension. | The deadline covers every wait and extension. A safety archive (§14.4 step 1) takes `P = H` without waiting. |
| D4 §14.5 step 4 | Restore contains those entries' scopes (§14.4 step 3), and the archive's | A restore resolves them by §14.4 step 3 against the log that it chooses, and the archive's |
| D4 §14.7, "Where the secrets go" | each by one atomic rename, when the load completes and before any prompt of §14.4 step 2. | each by one atomic rename: with nothing to replace, when the load completes and before any prompt of §14.4 step 2; over an existing instance, directly after the replacement. |
| D4 §14.7, "What it establishes" | review) authenticates with the new owner credential. | review) authenticates with the new owner credential, and before a replacement with the live one. |
| D4 §24, R-20 | lists its undecided entries, and restore contains their scopes (§14.4 step 3) | lists its undecided entries, and a restore resolves them by §14.4 step 3 against the log that it chooses |
| Evidence, T13 (c), (d) | decide every log entry before applying any, then apply the log before serving | check and replay each position in order under §14.4 before serving |
| Evidence, X17 | a mid-chain entry with a corrupt authentication code \| Each of the first two contains | a mid-chain entry with a corrupt authentication code; separately a genuinely damaged required row; all with nothing to replace, and the second and fourth also over an existing instance, where they refuse the restore \| Each of the first two, and the damaged row, contains |
| Evidence, V-61 | "Cannot be read" branch not stimulated \| X17: unreadable idempotency row → scope contained. | Damage, established absence and a temporarily blocked check are separate cases (X17, W-68) \| X17: row proved damaged → scope contained. W-68: row that cannot be read for now → no containment. |
| Evidence, BK-10 (b) | ; restoring it contains those entries' scopes. | ; restoring it with that log alone, and with no outcome row, contains those entries' scopes. |
| Evidence, BK-10 (i) | the command says that the original stays in force and that its text can be served again. | the command says what §14.4 step 3 requires. |
| Evidence, BK-11 (e) | (e) only the re-authenticated confirmation proceeds | (e) C1 is read on the staged copy, before the replacement; only the re-authenticated confirmation proceeds |
| Evidence, C-12.6-16 | Schedule durable; restart or retry cannot execute early \| BULK-1 \| | Schedule durable; restart or retry cannot execute early; a restore cancels it in a scope that it holds or contains \| BULK-1, W-68 \| |
| Evidence, C-14.2-16 | until outcome evidence is recovered or it is dispositioned | until a new restore decides it from recorded evidence or it is dispositioned |
| Evidence, C-14.4-7 | Idempotency row conflicting with a decision entry or unreadable: scope contained \| X17, V-61 \| covered \| V-61 (1.3) exercises: "Cannot be read" branch not stimulated; | Conflicting evidence or a row proved damaged: refused over an existing instance, else scope contained. A check blocked for now records no outcome, loss or hold \| X17, V-61, W-68 \| covered \| Damage, established absence and a temporarily blocked check are separate cases; |
| Evidence, C-14.4-12 | Replay state served only after whole log processed; then tombstones purge restored payloads \| T13, RL-1 \| | Only durable replay, the restore record, credential publication, purges and fences permit service \| T13, RL-1, W-68 \| |
| Evidence, C-14.4-22 | needs confirmation and writes a local archive first \| BK-1 \| | needs confirmation and writes a local archive first. Required stage-local checks finish before the replacement; a failure after it keeps the new instance closed \| BK-1, W-61, W-68 \| |
| Evidence, C-14.4-31 | applies nothing, and recreates the row with the receipt \| BK-10 (f) \| | applies nothing, and recreates the row with the receipt, if the matching resolution is established \| BK-10 (f), W-68 \| |
| Evidence, C-14.4-34 | A re-issue whose replacement text is lost is refused and changes nothing; setting it aside applies neither the correction nor the redaction, and says so first \| BK-10 (i) \| | A re-issue whose replacement text cannot be read is refused before R is logged and changes nothing; a set-aside says first what §14.4 step 3 requires \| BK-10 (i), W-68 \| |
| Evidence, C-14.5-6 | Log copied to a head read after the dump; entries after the cut carry their decisions \| BK-10, BK-1 \| | Log copied through the prefix that begins with a head H read after steps 1 to 3; entries after the cut carry their decisions, or are listed as undecided \| BK-10, BK-1, W-61 \| |
| Evidence, C-14.5-20 | restore contains their scopes \| BK-10 (a), (b), (d), (f) \| | a safety archive does not wait; a restore resolves the listed entries by §14.4 step 3 \| BK-10 (a), (b), (d), (f), W-61 \| |
| Evidence, C-14.7-3 | renamed only when the load completes, before step 2's prompts \| BK-11 (a), (c), scan \| | renamed only when the load completes, before step 2's prompts, or over an existing instance after the replacement \| BK-11 (a), (c), (e), scan, W-68 \| |
| Evidence, C-14.7-8 | authenticates with the new owner credential \| BK-11 C3, C4 \| | authenticates with the new owner credential, and before a replacement with the live one \| BK-11 C3, C4, (e) \| |

Evidence §4.10 adds:

> | W-61 | §§12.6, 14.2, 14.4 step 1, 14.5 step 4; U4, BK-10 (b), (d), C-14.4-22, C-14.5-6, -20 | The safety archive before a restore | **Safety path,** over an instance that was running and over one that was stopped. Seed one open entry and one open archive entry. Record their positions and outcomes in both logs and the old store at the freeze. At the real target and inventory boundaries, and after an interruption there: no new effect, outcome or decision for either. The copy has P = H without a wait, the exact undecided list, its own name and an inventory record, and a deletion counts it also after an ended attempt. Fail it, and separately keep the key store out: nothing is replaced, and one ordinary start then decides each entry once. Control: the old store holds the matching row, and the replay takes that outcome. **Ordinary archive,** separately: put an identifiable append after payload and key collection and before the actual H read, and require it in the prefix. Keep the extension and expiry controls. Mutants: the path decides an entry, itself or through a later logged write; an early H; an unrecorded copy |
> | W-68 | §§12.6, 14.2 (d), 14.4 steps 1 to 3, 14.6, 14.7; T13, X17, V-61, BK-3, BK-10 (g), (i), BK-11, W-38, C-12.6-16, C-14.4-7, -12, -22, -31, -34, C-14.7-3 | A restore that cannot make a check | Fault required reads of verified inputs, show that each fault fired, and keep separate absence, damage and conflict controls. **(a) Before the replacement:** block the key store at the outcome row of an open entry, and at the apply of a logged correction; fail one payload read once. Each time: the step and the cause, no stage remnants, no new entry in the real log copies, no early release, and the old instance starts and authenticates as before. After repair the result equals an undisturbed restore's, by identity and bytes. **(b) After it:** block an actually remaining rename, log copy, fence, record or purge. Kill at the exchange, between renames, and between an effect and its progress mark. The instance stays closed, and the next start completes each once before the first read. **(c) Nothing to replace:** prove or acknowledge the head, then fault the replay: closed, no containment or missing reference for that cause, and the next start goes on. **(d) The question:** no, end of input, yes, and a changed head. **(e) History:** an agreeing longer log; two that conflict; a live log, and separately live outcome rows, that cannot be read; a protective row in the old store that the cut lacks. On a rolled-back old store prove a later committed deletion and cancellation, then fail an unrelated check: old reads and scheduled execution stay refused after a restart. **(f) Later evidence:** restore a newer archive that holds the row of a held entry, with the complete later log: decided from the row, the hold is gone after a restart, and later controls stand. **(g) Scheduled deletions,** each on its own copy: in a held scope, in a scope contained after an unproven restore whose gap hides a cancellation, and in an untouched scope. Pass `execute_at` and restart: the first two are `cancelled` with nothing deleted, the third runs once. Restore an older archive with that log: they stay cancelled. **(h) R:** killed replay before its admission, after its row, between its decisions and after both; a wrong binding and a void R leave the entry held. Block the replacement text before R: no log entry, no row. Repeat after R: the same R and the same new request, and one effect. Mutants: a blocked check read as absence; replaced first and checked after; the shorter log chosen; a row accepted without its R; a held schedule run; the new request started before R's second decision |

*Kept and shown:* the open changes; the step and the cause at which a restore ended; the cancelled deletions. *For* the owner: "What must I decide? Why did it stop?" *Ordered:* the open changes yes (D4 §14.4); the rest goes with the vote.

## The read-through

I read §§5.2, 12.6, 14.1, 14.2, 14.4 to 14.7, U4, BK-3, BK-10, BK-11, T13, W-38 and W-39 as they stand with Amendments 4, 8, 9, 13, 14 (draft 3) and this one.

- **Amendment 14** has every reply, R's and the new request's included, and W-66 tests them. Its §14.5 lets the next run settle an open archive entry; text i excepts the safety archive. Without the key store there is no safety archive, so nothing is replaced.
- **Amendment 11, draft 6,** is a separate proposal. No common place. With its choice 1, a replacement that the chosen archive lacks is "not recovered" and is sought in no other copy.
- **Kept, under the lead of text iv:** the sentences on a missing result, a needed record and an entry that cannot be applied; C-14.4-4 to -6, -8 to -11, -13, -14, -19, -26; T13 (e), (g). **Kept as they are:** Amendment 9's A8, since within one restored instance only a disposition ends the hold, and Amendment 4's question on the live log.

## Limits: what is not proved

- I ran no product test and measured nothing. W-61 and W-68 have not run; rows that name them stay open for the new cuts. In the working tree a restore exchanges the instances first and replays afterwards.
- Time spent closed counts toward the existing replica-protected site-loss target; an elapsed target waives no proof. D-223's new timing and donor rules await their specified downstream texts.
- A restore cancels every scheduled deletion of a held or contained scope, also one that nobody disputed.
- If the owner goes on without an old store that can never be read, a change whose outcome only it held is held, not known.
- A lasting failure, after the replacement, in work that the staged copy had completed reopens the claim that this work can be staged.

## Draft 1 to draft 2: where, and where I differ from the reviewer's words

| Finding | Where | What differs, and why |
| --- | --- | --- |
| F-A17-01 | ii, iii; W-68 (e) | An old instance that lacks a later control is closed whole, so no scope must be established. The required sources are its log and outcome rows; an unreachable log copy still leads to step 2's question. Mine: going on without a store that can never be read, since a damaged store is a reason to restore |
| -02 | iv; §14.2 (d); C-14.4-31; W-68 (h) | One rule, to which (d) points, instead of a text at each branch. C-14.4-26 and A8 keep their words |
| -03 | iv; X17, V-61, C-14.4-7 | One lead for the step instead of changes at each clause. Over an existing instance, conflict and damage refuse. §14.1's redaction row is Amendment 11's; the known decision with an unreadable result is Amendment 14's |
| -04, -05 | ii, iii; §14.7; BK-11, C-14.4-12, -22, C-14.7-3, -8; W-68 (a) to (d) | Joined in the two parts of step 1. The rules for a fresh unproven archive do not change and are not repeated |
| -06 | i; §14.5 step 4, R-20; W-61 | Shortened |
| -07 | iv; §§5.2, 12.6, 14.1; C-12.6-16; W-68 (g) | The schedule is cancelled, not blocked: `cancelled` exists, is final and durable, and needs no new state, race rule or late cancellation. So §12.6's times, X30, BULK-1, V-57 and A8 stay. It covers the whole held scope. Mine: also scopes contained after an unproven restore, where the gap can hide a cancellation |
| -08 | iv, `--reissue` | Only what Amendment 14 does not say |
| -09 | W-61, W-68 | Shortened. Live replies are W-66's; the controller race falls away with -07 |
| -10 | "For you" | Shortened to 360 words. Left out: the repeat with the same number (14's page), a missing second machine, and that a held change stays held after an ended restore |
| -11 | Limits | Shortened |

## Lineage

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_14_Draft_1_2026-12-25.md` | `52a06ccc58667af40dade9d5471f816b5ec381169ec7fa936cf8d19505433fba` |
| `UPMS_D4_0_85_Amendment_14_Sol_Review_1_2026-12-25.md` | `ac60792eabcca234b32a6b4e4645dfada36594b2c387f21ee6db5e03c268a465` |
| `UPMS_D4_0_85_Amendment_14_Draft_3_2026-12-25.md` | `21aa72de68b02b744d3ee30b9b8434578220e78a82b5a803fe713c2b649a6ee7` |
| `UPMS_D4_0_85_Amendment_17_Draft_1_2026-12-25.md` | `87ffe62f0ce48a7bafb20ddf2de7a7ef994cf425fbac99e19789342c7cde0db7` |
| `UPMS_D4_0_85_Amendment_17_Sol_Review_1_2026-12-25.md` | `6ec73e5dbf258ca603e1ddf3ccf861ce89ac448fee7ce381439120be7b067fdc` |
| `UPMS_D4_0_85_Amendment_11_Draft_6_2026-12-25.md` | `0d75a5bbe474bd36eb21d29ce5275d263cb76d8fa1a38b7d220b1af5e08202cb` |
| `UPMS_Increment_16c_Boost_P37R3_Sol_Review_2026-12-25.md` | `3bc802624d6acb9ee6709fa0ab270ed175a7634c1af20bb6acc17ccdad420610` |
