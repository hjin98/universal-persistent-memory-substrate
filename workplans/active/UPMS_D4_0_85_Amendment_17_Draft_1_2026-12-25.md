# D4 0.85 · Amendment 17, draft 1: a restore that meets unfinished work or a passing failure

25 December 2026 · Written by Claude (AI, Opus 5.6), partly in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified, not reviewed, not built.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

One vote (6 with 9 B). It needs Amendment 14 first. No or blank keeps today's rules. Yes accepts the text, not code; new code is needed.

"Open change": asked for, with no recorded result. "Safety backup": made of your present memory before an older backup takes its place.

**A restore meets an open change, or cannot read something for a moment. What happens?**

*Recommended.* The safety backup decides nothing. UPMS checks the whole restore beside your present memory first. If something cannot be read, the restore stops and your present memory stays as it was. If the latest changes cannot be proved, it warns and asks you again before it replaces anything. Only a recorded result, or you, settles an open change. Until then its area stays closed. A passing failure closes no area and calls no text lost.

*The price.*

- Restores take longer. A failure after the replacement, or after the loss of your computer, can keep memory closed past the four-hour target.
- If two records of changes contradict each other, UPMS refuses the restore.
- If the restore stops, the next normal start decides open changes and may carry them out.
- If you set a request aside, it does not happen. Text that you wanted deleted or changed can stay, readable wherever current rights allow it.
- A scheduled deletion in a closed area waits until an hour after the area opens. You can cancel it until then. If you set a cancellation aside, the deletion runs.
- A new request can still fail or wait after the old one is set aside.
- Separately choosing to open without proof of the latest changes can bring back deleted text, lose restrictions or cancellations, and leave work missing. Agents then need new permission after your review.

*No or blank.* Today's contradictory rules remain. A passing failure can still be treated as loss or close an area, after your present memory was replaced.

**Not measured:** how often, how much longer. **Open either way:** a cleaned text that survives only in another copy (Amendment 11).

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence. Nothing here is needed for the vote. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13 (D-209 to D-212, D-214 to D-216, D-219 to D-222, D-224, D-225) **and with Amendment 14 as in its draft 2, which is not ratified. If 14 is refused, this text waits:** its replies are those of 14's §14.2. The rules of the core's amendment (D-223) are not in use yet, and nothing here uses them. No file is edited.

**"Old" and "New", or a row of a table "Small places":** the old text stands exactly once in the named file, and no accepted amendment and no text of Amendment 14 replaces it. In a table row `\|` is the character `|`.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§12.6, 14.2 (d), 14.4 steps 1 to 3, 14.5 step 4, 24 (R-20) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | T13, X17, V-61, BK-10, C-14.2-16, C-14.4-7, -12, -22, -32, -34, C-14.5-6, -20; the new rows W-61 and W-68 in §4.10 |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` | its new text of §14.2 |

Read with them, unchanged: `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md`, `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485`, its question to the owner; `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md`, `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f`, its A8 and A9; `UPMS_D4_0_85_Amendment_14_Draft_2_2026-12-25.md`, `458301ed8ee02476a1600001f2c378a0c6aa652607d44ba9d3b473747129c001`.

**Scientific record: none material,** because these are rules for recovery; no meaning of D1 or method of D2 changes.

**SERIOUS CHALLENGES that stay open until the owner decides:** SC-P36R-01 (the safety start of §14.2 decides the request that U4 needs open) and F-B29-01 (§14.4 step 3 treats a passing outage like a row that can never be read). F-B11-05 (a cleaned text that survives only in another copy) belongs to Amendment 11 and stays open here.

**The one idea.** A blocked check ends the attempt before anything is replaced. So there is no paused restore, nothing opened is kept while one waits, and no rule is needed for going on with one.

## Text 6 with 9 B

**i. The safety archive decides nothing.**

Old (Amendment 8, its new text of D4 §14.2):
> and the rules above, against the state at that start.

New:
> and the rules above, against the state at that start. A start solely to take the archive that §14.4 step 1 requires is non-serving. It may verify and copy existing log evidence and record the archive under §§14.1–14.5. It does not execute, void, disposition or newly decide any pre-existing operation that lacks a decision, including through temporary target setup, an archive inventory write or a background resolver. Preserve any recorded outcome and decision. Failure keeps the existing instance in place. If the restore ends before the replacement, the next ordinary admitted start follows this section.

**ii. Check before replacing (§14.4 step 1).**

Old (D4 §14.4 step 1):
>    - Over a live instance whose positions are later than the archive's, this needs the owner's confirmation, and a local archive of the live instance is written first.

New:
>    - Over a live instance whose positions are later than the archive's, this needs the owner's confirmation, and a local archive of the live instance is written first.
>    - **Check before replacing.** A restore that would replace an existing instance first chooses the log as in step 2 and makes every check of step 3 on the staged copy, isolated as in a test restore (§14.5). The load counts as complete (§14.7) only with the replacement. If the safety archive fails or a check cannot be made, the restore ends and names the step and the cause. The staged copy and everything opened are removed. The existing instance, its log and its credentials stay as they were. If step 2 would leave the restore unproven, it says so with core §12.7's warning and replaces only on a further confirmation; step 2's acknowledgement stays as it is.
>    - **After the replacement, or with nothing to replace.** If a check of step 3 cannot be made, the instance stays closed. The program ends and holds nothing opened. The next start goes on at that check.

**iii. One log (§14.4 step 2).**

Old (D4 §14.4 step 2):
> Verify their chains, and **prove that one holds the latest position**:

New:
> Verify their chains. If two of them differ at a position that both hold, the restore is refused and nothing is replaced. Otherwise the longest is the chosen log. The log of the instance to be replaced is always gathered, and no restriction, cancellation or unresolved entry that it still shows is dropped. **Prove that one holds the latest position**:

**iv. The replay (§14.4 step 3).**

Old (D4 §14.4 step 3):
> The log is processed once, in position order, against it:

New:
> The log is processed once, in position order, against it. **Before any branch,** compare decision and outcome evidence bound to the same operation. If they conflict or a required row is proved damaged, contain the authenticated affected scopes, or refuse if those scopes cannot be established. If a required check is blocked by a key-store outage or another read fault that can pass, step 1 says how the restore ends or waits. Write nothing for the blocked check. It is neither absence, damage nor loss. The branches:

Old (D4 §14.4 step 3):
> ; a row whose outcome conflicts with a decision entry or cannot be read contains the scope. If no row

New:
> . If no row

Old (D4 §14.4 step 3, `--reissue`):
> If the replacement text of a correction or redaction can no longer be recovered, `--reissue` is refused with `payload_unavailable{reason: reissue_replacement_lost}` and changes nothing: the entry stays unresolved and its scope contained until the owner sets it aside. Setting it aside applies neither the correction nor the redaction. The owner is told that the original stays in force, and that its text can be served again once its payload is available, and corrects, redacts or deletes it by a new request.

New:
> *A replacement text that cannot be read.* `--reissue` reads it before R is logged. If it cannot, `--reissue` is refused and changes nothing: the entry stays unresolved. The cause is that of §14.2, and `payload_unavailable{reason: reissue_replacement_lost}` only when the loss is proved. *Two requests, two replies.* R and the new request each have their own request ID, binding and reply (§§6.2, 14.2), and the command reports both. The new request starts only after both decisions of R are durable, and nothing that happens to it changes R. A retry of the command with the same arguments goes on with that same new request. *Before a set-aside is confirmed,* say that the old request will not be carried out, whether the original can be served when available under current restrictions, that a scheduled deletion runs if its cancellation is set aside, and which new request the owner may make. Existing restrictions and purges stay in force.

Old (D4 §14.4 step 3, "Containment"):
> This containment is restore's rule only: ordinary start-up resolution (§14.2 (d)) runs against the latest committed state and decides such an entry `void` (D-150).

New:
> This containment is restore's rule only. Ordinary start neither executes nor decides a held entry. On the intact store only, a different undecided entry with no row and failed preconditions follows D-150. Evidence found later opens no scope by itself: only a new restore, under every rule of this section, may decide the entry from it. **A scheduled deletion of a held scope** does not execute. It executes at `execute_at` or one hour after the hold clears, whichever is later, and can be cancelled until then (§12.6).

Old (D4 §14.4 step 3):
> Only after the whole log has been processed is the replay state made the serving state: tombstones then purge restored payloads and block their units, and barriers are established.

New:
> The replay state is made the serving state only after the whole log has been processed, tombstones have purged restored payloads and blocked their units, and barriers are established.

Small places:

| Place | Old | New |
| --- | --- | --- |
| D4 §14.2 (d) | and not yet decided by a `disposition` is **not decided at start-up by any rule** | and still without a durable decision is **not decided at start-up by any rule** |
| D4 §14.2 (d) | until recorded outcome evidence for it is recovered (a decision entry or an outcome row from a copy found later) or the owner dispositions it (§14.4 step 3; | until a new restore decides it from recorded evidence or the owner dispositions it (§14.4 step 3; |
| D4 §12.6 | only the controller executes it, and only after `execute_at`. | only the controller executes it, and only after `execute_at`, or later as §14.4 step 3 says for a held scope. |
| D4 §14.5 step 4 | It copies a **decision-closed prefix**: a log | It seeks a **decision-closed prefix** within the limit below: a log |
| D4 §14.5 step 4 | The deadline covers every wait and extension. | The deadline covers every wait and extension. In the start of §14.2 that only takes a safety archive it expires at once, since no decision can arrive. |
| D4 §14.5 step 4 | Restore contains those entries' scopes (§14.4 step 3), and the archive's | A restore resolves them by §14.4 step 3 against the log that it chooses, and the archive's |
| D4 §24, R-20 | lists its undecided entries, and restore contains their scopes (§14.4 step 3) | lists its undecided entries, and a restore resolves them by §14.4 step 3 against the log that it chooses |
| Evidence, T13 (c), (d) | decide every log entry before applying any, then apply the log before serving | check and replay each position in order under §14.4 before serving |
| Evidence, X17 | a mid-chain entry with a corrupt authentication code \| Each of the first two contains | a mid-chain entry with a corrupt authentication code; separately a genuinely damaged required row \| Each of the first two, and the damaged row, contains |
| Evidence, V-61 | X17: unreadable idempotency row → scope contained. | X17: row proved damaged → scope contained. W-68: row that cannot be read for now → no containment. |
| Evidence, BK-10 (b) | ; restoring it contains those entries' scopes. | ; restoring it with that log alone contains those entries' scopes. |
| Evidence, BK-10 (i) | the command says that the original stays in force and that its text can be served again. | the command says what §14.4 step 3 requires. |
| Evidence, C-14.2-16 | until outcome evidence is recovered or it is dispositioned | until a new restore decides it from recorded evidence or it is dispositioned |
| Evidence, C-14.4-7 | Idempotency row conflicting with a decision entry or unreadable: scope contained \| X17, V-61 \| | Conflicting evidence or a row proved damaged: scope contained. A check blocked for now: nothing written, and nothing replaced \| X17, V-61, W-68 \| |
| Evidence, C-14.4-12 | Replay state served only after whole log processed; then tombstones purge restored payloads \| T13, RL-1 \| | Replay state served only after the whole log is processed, restored payloads are purged and barriers are established \| T13, RL-1, W-68 \| |
| Evidence, C-14.4-22 | needs confirmation and writes a local archive first \| BK-1 \| | needs confirmation, writes a local archive first, and replaces nothing before every check of step 3 has been made \| BK-1, W-61, W-68 \| |
| Evidence, C-14.4-32 | other arguments are `idempotency_conflict` \| BK-10 (g) \| | other arguments are `idempotency_conflict`; the new request of a `--reissue` has its own reply \| BK-10 (g), W-68 \| |
| Evidence, C-14.4-34 | A re-issue whose replacement text is lost is refused and changes nothing; setting it aside applies neither the correction nor the redaction, and says so first \| BK-10 (i) \| | A re-issue whose replacement text is lost, or cannot be read for now, is refused before R is logged and changes nothing; a set-aside says first what §14.4 step 3 requires \| BK-10 (i), W-68 \| |
| Evidence, C-14.5-6 | Log copied to a head read after the dump; entries after the cut carry their decisions \| BK-10, BK-1 \| | Log copied through the prefix that begins with a head H read after the dump and the other steps before it; entries after the cut carry their decisions, or are listed as undecided \| BK-10, BK-1, W-61 \| |
| Evidence, C-14.5-20 | restore contains their scopes \| BK-10 (a), (b), (d), (f) \| | a safety archive does not wait; a restore resolves the listed entries by §14.4 step 3 \| BK-10 (a), (b), (d), (f), W-61 \| |

Evidence §4.10 adds:

> | W-61 | §§14.2, 14.4 step 1, 14.5 step 4; U4, C-14.4-22, C-14.5-6, -20 | The safety archive before a restore | **Stopped instance.** Seed one open entry before the start, then run `upms restore` over the instance. Inspect the real temporary-target and bookkeeping paths and both logs before the replay: no effect, no decision, the entry with its exact position in the verified manifest, and no wait for the 10 min. Interrupt the archive bookkeeping: the entry is still undecided. Fail the safety archive: nothing is replaced, and on that copy one ordinary start decides the entry once. On another copy the entry already has its row: the restore finds its outcome and holds nothing. **Serving instance.** Separately, on an ordinary archive, append after the dump and before the actual H read. Record H independently after steps 1 to 3, P, copied end and exact undecided positions. Assert every required prefix identity in the verified manifest and reject an early H or omitted operation. Mutants: the start decides the entry; a later logged write of that start decides it; an early H |
> | W-68 | §§12.6, 14.2 (d), 14.4 steps 1 to 3, 14.7; C-14.4-7, -12, -22, -32, -34, V-61, W-38 | A restore that cannot make a check | Name the operation, prior durable facts and first required blocked step for each case, and install each fault only after the earlier steps are proven. Show that the injected check was required and that the fault fired. **(a) Before the replacement,** over a live instance: block the key store at the row of an entry without decision, and separately at the application of a logged correction; separately let a payload read fail once. Each time the restore ends with the step and the cause; no new path serves, no staged copy, fixture secret or opened text remains, and the old instance serves the same records under its old credentials. Repeat after repair: the result equals that of an undisturbed restore, by identity and bytes. **(b) After the replacement, and with no instance to replace:** the same faults. The instance stays closed, and no containment, missing reference or decision is written for that cause. Repair and start: one durable effect by identity, and the purge is complete before the first read. **(c) Unproven:** answer the further confirmation with no, and separately end the input: nothing is replaced. **(d) Two logs** that differ at a common position: refused, nothing replaced. A log of the present instance that reaches further, with a cancellation, a narrowing and a deletion: all three are in force after the restore of an older archive. **(e) Later evidence.** An entry is held after a restore of A₁. Restore a newer archive of the same history that holds its row: it is decided from the row, later restrictions stay, and an ordinary restart does not hold it again. The found archive alone changes nothing. **(f) A held cancellation.** Let `execute_at` pass while the scope is held: nothing is deleted. Set the cancellation aside: the deletion runs no earlier than one hour later, and a new cancellation inside that hour stops it. **(g) Reissue.** Block the replacement text before R: refused, no log entry, no row. Block it after both decisions of R: R's result stands, the new request has its own reply, and a retry after repair gives one effect. Stop between R's two decisions: the scope stays held and no new request exists. A second resolution returns the first disposition. Mutants: a blocked check read as absence; replaced first and checked after; a containment written for an outage; the shorter log chosen; the deletion run while its cancellation is held; the new request started before R's second decision |

*Kept and shown:* the open change, in the archive's list and, if still open, the restore's; the step and the cause at which a restore ended; the reply of R and of the new request. *For* the owner: "What must I decide? Why did it stop? Is my memory still there?" *Ordered:* the open change yes (D4 §14.4); the rest goes with the vote.

## The read-through

I read §§12.6, 14.2, 14.4 to 14.7, U4, BK-3, BK-10, BK-11, T13, W-38 and W-39 as they stand with Amendments 4, 8, 9, 13, 14 (draft 2) and this one.

- **§14.7, BK-3 and BK-11 keep every word.** The check comes before the load counts as complete, so the order of credentials, prompts and acknowledgement does not move. A stop between the exchange of the instances and the renames is completed at start-up, as §14.7 says.
- **Kept, because the check now goes before them:** the sentence on a needed record "in neither the restored state nor the log", that on a lost replacement (D-205 A3), "An entry that authenticates but cannot be applied", C-14.4-4 to -6, -8 to -11, -13, -14, -19, -26, -31, T13 (e), (g), BK-10 (c), (g), (h), and Amendment 9's A8: within one restored instance only a disposition ends the hold.
- **With Amendment 11, draft 5.** No common place. None of the texts here needs a donor. They hold with each of its three choices; with its choice 2 a later search text would have to respect "Check before replacing".
- **Left open:** F-B11-05.

## Limits: what is not proved

- I ran no product test and measured nothing. W-61 and W-68 have not run. In the merged working tree a test restore already replays on a staged copy, and two logs that differ are already refused. A restore over an instance does not check first: it exchanges the instances, removes the replaced one once the safety archive exists, and replays afterwards.
- **After the replacement** the old memory exists only as the safety archive. An outage that begins just then keeps the new instance closed until it ends. The check has shown that the restore can be completed from this source, not that no fault follows.
- D-223 question 3 is decided. Its downstream timing and donor rules await ratification. A replica-protected site loss has a four-hour target even when recovery uses an archive. A blocked required check can keep service closed beyond it. The wait counts.
- **Refused for good.** After an unproven restore, an archive of the abandoned history can disagree with the new log. It cannot be restored over that instance.
- A cancellation lost in the gap of an unproven restore is not held: the deletion runs at its time. Only a held entry is protected here.
- T04, X12 and U4 remain open on a replacement surviving only in another copy. This amendment makes no new copy eligible.
- What would reopen it: a check that passes on the staged copy and then fails for a lasting reason after the replacement.

**Where this goes another way than review 1 of Amendment 14, for Codex to check:**

| Finding | What stands here instead, and why |
| --- | --- |
| F-A14A-04 | No fields for two phases. R and the new request have one reply each under §§6.2 and 14.2, so precedence, disclosure and deadline follow Amendment 14 |
| -05 | "Carry forward known restrictive entries" is met by one chosen log: the longest, with the present instance's own log among those compared, and refusal where two differ. Not taken: a separate check of a `dispositioned` row against R; R is acknowledged, and a new request starts, only with both decisions durable. A held cancellation is mine: review 1 asked that a known cancellation win, not what happens while it is unresolved |
| -06 | "Before any branch" has the reviewer's rule on conflict, damage and refusal. No independent evidence is searched to pass a blocked check; the attempt ends |
| -07 | The smaller way that the finding allows: "discard the unpublished attempt and retry from its authorized source". The credentials do not move, since the check goes before the load counts as complete |
| -08 | Taken. Added: a safety archive does not wait 10 min |
| -09 | Its limits are taken; no field `RECOVERY TIME` |
| -10 | Draft 5 replaced draft 4 of Amendment 11; see the read-through |
| -11 | Taken for W-61 and W-68 |
| -12 | Taken as far as it still applies. "Ten minutes" and "giving up before replacement" fall away |

**Codex's words** are in the texts i, iv and "Containment", in W-61 and W-68 (a), (b), and on the page; the rest is mine.

## Change map: draft 1 of Amendment 14 to this draft

| Earlier rule | Now |
| --- | --- |
| "Pause rule" | gone; "Check before replacing" |
| "Interruption", "The reply", the fields `resolution` and `reissue` | gone; "Two requests, two replies" |
| New "Containment" with a hold exit through replay in place | gone; a new restore or a disposition |
| The changed summary rows on proof | gone; the rows named above keep their words |
| "Notice"; the safety start; the prefix | kept, shorter |
| New | one chosen log; the further confirmation; the scheduled deletion of a held scope |

## Lineage

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_14_Draft_1_2026-12-25.md` | `52a06ccc58667af40dade9d5471f816b5ec381169ec7fa936cf8d19505433fba` |
| `UPMS_D4_0_85_Amendment_14_Sol_Review_1_2026-12-25.md` | `ac60792eabcca234b32a6b4e4645dfada36594b2c387f21ee6db5e03c268a465` |
| `UPMS_D4_0_85_Amendment_14_Draft_2_2026-12-25.md` | `458301ed8ee02476a1600001f2c378a0c6aa652607d44ba9d3b473747129c001` |
| `UPMS_D4_0_85_Amendment_11_Draft_5_2026-12-25.md` | `7496fc8f5d3160151a3f43adce127a5d930e3d70927fd6d1137a2c57f28b0805` |
| `UPMS_Increment_16c_Boost_P37R3_Sol_Review_2026-12-25.md` | `3bc802624d6acb9ee6709fa0ab270ed175a7634c1af20bb6acc17ccdad420610` |
