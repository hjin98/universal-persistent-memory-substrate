# D4 0.85 · Amendment 17, draft 5: a restore that meets unfinished work

26 December 2026 · Written by Claude (AI, Opus 5.6), many rules in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified, not built.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

**One vote on future restores.** It counts only if you also say yes to Amendments 14 and 19.

**Yes (recommended)** changes two things.

1. **The safety backup.** Before a saved backup replaces an installation with newer data, the program first backs up that installation. Today this step can finish or cancel a request that was left half done. After a yes it leaves such requests as they are. The program pauses the installation. It replaces it only if the safety backup was saved and is still there.
2. **A failure that passes.** During a restore, the service that unlocks your texts can stop answering. Today's rules can treat that like lost data: an area closes until you decide, or a text is listed as missing. After a yes the program waits and says what is blocked.

**What it costs.** Once the old installation is replaced, your memory stays closed until the failure is repaired, however long that takes. No command skips the wait. If repair is impossible, you can restore a backup into an empty installation. You are warned first if recent changes cannot be proved. If damage prevents the safety backup, or the program cannot check your old owner login, the restore stops and the old installation stays in place. A request whose outcome cannot be proved still closes its area, to you too, until you settle it. Nothing is measured. The program must be changed.

**No or blank.** Today's rules stay, with both faults.

**Not part of this vote.** The old installation is still replaced before the list of changes is worked through. How you settle a half-done request also stays. Two short notes give the options.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13 (up to D-225) **and with Amendments 14 and 19 at the hashes below, voted first.** From 19 comes the word "published"; from 14 the replies, and the rule that a deletion waits for an earlier cancellation that is still open. If either text changes, check this one again before the vote. D-223's rules are not in use. **Scientific record: none material:** rules for recovery only.

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` |
| `UPMS_D4_0_85_Amendment_14_Draft_11_2026-12-25.md` (joined, not changed) | `2e1f2b201049fc785170f15316ccec469779ef6bafd912718d83a3fdf27c0410` |
| `UPMS_D4_0_85_Amendment_19_Draft_8_2026-12-25.md` (joined, not changed) | `b546ebc33dce34c1922243204e1e8757cc515c7fe0e92efa0906a47a2f738f6e` |

Each old text stands exactly once in the named file. No accepted amendment and no text of Amendments 14 to 16 and 19 to 21 replaces it. In a table row `\|` is the character `|`.

**SERIOUS CHALLENGES that this text answers, open until the vote:** SC-P36R-01 (the start for the safety backup decides the request that U4 needs open) and F-B29-01 (§14.4 step 3 treats a passing outage like a row that can never be read). F-B11-05 stays with D-223 question 2 and Amendment 11.

## The rules

| Place | Old | New |
| --- | --- | --- |
| D4 §14.2, "Existence by authenticated presence" | At start, before serving (with one copy, | For an ordinary start, the following rules apply. At start, before serving (with one copy, |
| D4 §14.2, its end | A canonical commit without its operation entry cannot occur, since step 3 follows step 2. | A canonical commit without its operation entry cannot occur, since step 3 follows step 2.<br><br>**Two starts are not ordinary.**<br>- **For the safety archive** (§14.4 step 1). For the non-serving safety archive start, apply the existing schema and upgrade-mark guards, authenticate the required log, and keep the required prefix durable. The start and any writes it invokes must leave earlier undecided operations, their effects, decisions and replay treatment as found. Do not touch a target whose open transition would have to be decided first. If any required prefix or write cannot be made durable under those conditions, refuse before replacement. An instance that is already running keeps to the same from its frozen boundary on.<br>- **Of an unfinished restore.** Until the restore record of §14.4 step 4 and the decision of its log entry are durable, every start of the restored instance continues §14.4 and decides entries by its step 3 only. It completes the log entries of this restore itself and never holds them as unresolved. |
| Amendment 8, its new text of D4 §14.2 | The next start whose schema check passes | The next ordinary start whose schema check passes |
| D4 §14.4 step 1, "Archive" | - Over a live instance whose positions are later than the archive's, this needs the owner's confirmation, and a local archive of the live instance is written first. | - **Over an existing instance.** The existing instance is the installation whose state would be replaced, even if it is stopped or unreadable. If either of its corresponding positions is later than the incoming archive's, or the comparison cannot be established, obtain the owner's confirmation (§14.7) and require a fresh published safety archive of the existing instance at a managed local location that survives replacement. Verify that same archive at cutover. This applies even when scheduled backups are off. If any required check or publication fails, report the reason and leave the installation in place. When no instance would be replaced, apply this section without this safety archive. Preserve any surviving recovery log and apply the ordinary proof, warning and containment rules.<br>- **From the safety cut to the replacement.** Fence new work and bring in-flight writes, resolvers, archive writers and scheduled execution to a verified frozen boundary before the safety cut. Keep that boundary until the replacement or the end of the attempt. The start is that of §14.2. Before the replacement, read the outcome rows of the existing instance's undecided entries and keep them with the restore for step 3. If the installed identity is uncertain, keep both instances closed. After exchange resume only the installed restore. Show the owner the safety archive's name and place. |
| D4 §14.4 step 3 | The log is processed once, in position order, against it: | The log is processed once, in position order, against it.<br>- **Blocked, absent or damaged.** This rule goes before every sentence of this step. A temporary block on a required read establishes no outcome. Neither does one on a required write, and neither shows absence, damage or loss. The restore stops there, reports the actual cause and records no hold, decision or missing reference for it. The restored instance stays closed. Once the block ends, the restore goes on from its last verified point, also after a restart. Absence counts only when the place was read and does not hold the record. Damage counts only when the bytes were read and fail their check, or when the loss of the last copy is established. Elapsed time establishes neither.<br>- **Outcomes known to a replaced instance.** Use a verified outcome row from the frozen old store (step 1) when it binds the same entry on the chosen history, even if the cut lacked it. Apply the historical outcome at the entry's position.<br><br>The branches: |
| D4 §14.4 step 3 | conflicts with a decision entry or cannot be read contains the scope. If no row is present, its outcome | conflicts with a decision entry or is damaged contains the scope. If the row is proved absent, its outcome |
| D4 §14.4 step 3, last paragraph | is in neither the restored state nor the log is applied all the same | is proved absent from both the restored state and the log is applied all the same |
| D4 §14.4 step 3, last paragraph | An entry that authenticates but cannot be applied keeps its scope closed. | An entry that authenticates but can never be applied keeps its scope closed. |
| D4 §14.5 step 4 | The deadline covers every wait and extension. | The deadline covers every wait and extension. The safety writer reads H after steps 1 to 3, takes P = H, and goes straight to the prefix copy and manifest. Only the ordinary writer waits or extends the prefix. |
| D4 §18, after `restore_unresolved` | because an operation entry's outcome could not be established (§14.4) \| | because an operation entry's outcome could not be established (§14.4) \|<br>\| `restore_incomplete{restore_id?, step?, reason?, cause?, recovery?, sqlstate?}` \| Use this code when unfinished load or replay prevents service, or a restore stops at a check with no more specific refusal. A request arriving while a live instance is quiesced for replacement receives reason `replacing_instance`. If the latest position cannot be proven and the owner has not acknowledged the unproven interval, report `restore_unproven` under §14.4 step 2. Once proof or acknowledgment exists, an unfinished replay still prevents service under §14.4 step 3. Use registered values for `step`, `reason`, `cause` and `recovery`. If present, `sqlstate` is the five-character PostgreSQL code. Status for an unfinished restore gives its identity and state. No raw error message, path or payload is emitted \| |

`<br>` is a line break in the file; the two items of step 1 stand at the indent of the old one.

## The evidence

| Place | Old | New |
| --- | --- | --- |
| V-61 | X17: unreadable idempotency row → scope contained. | X17: damaged idempotency row → scope contained. For a blocked read run W-68. |
| BK-1 | shows the archive's cut and writes a local archive first. | shows the archive's cut and publishes a safety archive first (W-61). |
| C-14.4-7 | conflicting with a decision entry or unreadable: scope contained \| X17, V-61 \| | conflicting with a decision entry or damaged: scope contained; a blocked read settles nothing \| X17, V-61, W-68 \| |
| C-14.4-22 | Restore over a newer live instance needs confirmation and writes a local archive first \| BK-1 \| | Restore over an existing instance that is newer, or cannot be compared, needs confirmation and first publishes a safety archive that decides nothing; otherwise it refuses \| BK-1, W-61 \| |
| C-14.5-20 | restore contains their scopes \| BK-10 (a), (b), (d), (f) \| | the safety writer takes `P = H` and does not wait; restore contains their scopes \| BK-10 (a), (b), (d), (f), W-61 \| |
| C-18-27 | `restore_unresolved` \| X17 \| | `restore_unresolved`; `restore_incomplete` \| X17, W-68 \| |

In these C-rows `covered` holds for the old cases only. The new cases are open until W-61 and W-68 have run.

Evidence §4.10 adds:

> | W-61 | §§14.2, 14.4 steps 1 and 3, 14.5 step 4; U4, BK-1 | The safety archive before a restore | **Open requests.** Kill two copies of an instance, each with one open entry: O1 appended and not applied, or O2 applied and its decision missing. Restore an older archive over each, with its own log in place and a true "yes" (Amendment 4). Check the earlier operation immediately before replay, after every configuration change, claim and publication used by the command. Require no change to its outcome, effects or decision. Repeat with a required prefix position unavailable and require refusal before replacement. The safety archive has P = H, waited for no decision and lists the open entry. After the replay O2 has one `commit` and one effect, and O1 is `restore_unresolved`. **Given up.** On a copy, end the command after publication and before the replacement, then start ordinarily → §14.2 decides the entry, once. **No safety archive.** Refuse replacement of a stopped newer installation that cannot publish its safety archive, and of an existing installation whose positions cannot be read and whose safety archive cannot be made. In each case preserve the existing installation. Reject a safety location lost in the exchange. Refuse as well when the publication's decision is missing, and when the published file is gone at cutover. Separately restore to an empty destination and check the proven and unproven opening rules. **Running.** Restore over a running instance. A write admitted before the boundary is in the safety archive's log. A request after it gets `restore_incomplete{reason: replacing_instance}`, and nothing is read or changed. **Exchange.** Kill just before and just after it → exactly one instance can start: the old one as in "Given up", or the restored one, which continues its restore |
> | W-68 | §§14.2, 14.4 step 3, 18; X17, T13, BK-3, BK-10 | A restore that is blocked for now | Restore to an empty destination, with proof and separately after acknowledgment. The log holds an undecided entry whose outcome row is in the cut, a redaction with its replacement, and a deletion with a payload to purge. **Blocked.** In separate runs block the database read of that row, the key store, and the purge. Require `restore_incomplete` with the actual step and cause in status and on refused memory requests. Require no memory served, and no hold, decision or missing reference for that cause. Restart while blocked: the same, and no start-up decision of §14.2. Release the block → the result equals that of an undisturbed restore of the same inputs, compared by identity. **Not blocked.** On separate copies the row is proved absent, and the row is damaged → BK-10 (h) and X17 hold. The replacement is proved absent → T13 (e) holds. **Its own entry.** Kill after the `restore` entry is appended and before its decision → the next start completes it once, and it is in no unresolved list. **Unproven.** Fail proof and leave acknowledgment outstanding. Require `restore_unproven` with the same identity and interval on status and a refused memory request. **Fields.** Put a marker word into the file paths and into the database's own message → no emitted field or line holds it |

## What is cut, and why

| Cut | Who has it, or what stays |
| --- | --- |
| Replies to R, its child and repeats; blocked results; admission of a cancellation in time | Amendment 14, §§12.6, 14.2 and 14.4 |
| When an archive counts; retention | Amendment 19, §14.5 |
| Exchange only after the replay; safe return; ending a blocked replay; a store that is lost for good; listing of safety copies for a deletion | `DESIGN_NOTE_ORDER_OF_REPLACEMENT.md`. Today's order and words stay |
| Hold exit and its proof; reissue; deletions cancelled by a restore | `DESIGN_NOTE_UNFINISHED_REQUESTS.md`. Today's words stay |
| `instance_running` in the new row of §18, and T10 (e) | A busy endpoint is no unfinished restore. It stays without a row and needs a text of its own |

## Review 4, finding by finding

| Finding | Answer |
| --- | --- |
| F-A17-33 | Freeze and uncertain exchange: step 1. An unfinished restore at a start: §14.2. Safe return, promotion of the standby: first note |
| -34 | The writer's rule: §14.5 step 4. Accounting of safety copies: first note |
| -35 | The live login: step 1, by §14.7. Acknowledged loss of the old store: first note; until then the restore refuses |
| -36 | No new containment and no restore cancellation, so nothing to carry on: second note |
| -37 | Blocked read and old-store outcomes: step 3. X17's "contain" stays. R and holds: second note |
| -38 | Nothing here depends on a choice of Amendment 11: this text names no donor and changes no label |
| -39 | Amendment 14, draft 11, is bound by hash; its places are not touched |
| -40 | New cases are open at W-61 and W-68, blocked and absent apart |
| -41 | "For you" says what this smaller text changes, the login included |
| -42 | Sweep, long map and repeated witnesses are gone |

From the hand-overs: F-A19-11, -12 and the safety half of -19 stand here; F-A20-04 and -05 stand in §18 and W-68.

## Departures from the reviewer's words

| Place | What, and why |
| --- | --- |
| Step 1, F-A19-11 | It stands in §14.4, not in §14.5: one place. So "apply §14.4 without" is "apply this section without"; "(§14.7)" is added. The core's bullet stays, since D4 only makes it exact |
| Step 1, -33 | "For an existing instance" is left out, as the item's head says it |
| Step 3, -37 | Conflicts and damage keep today's containment. Refusing instead is a change that no fault asks for |
| Step 3, -37, old store | Only for an archive restore over an existing instance. A corruption restore has no safety archive and a suspect store, and T13 (g) stays true |
| §18, F-A20-04 | Two sentences left out: `instance_running`, and `fenced` beside it |
| W-68, F-A20-05 | Merged with the blocked cases; the busy case and the mutants are left out |
| Mine | In §14.2 the last sentence of the first item and the whole second item; in step 1 the frozen boundary's end, the outcome rows and the name shown; in step 3 the sentences on writes, absence, damage and time, and its three short rows; the six evidence rows; the frame of W-61 and W-68 |

## Read once as one piece

I read the rules with §§12.6, 14.2 to 14.5, 14.7 and 18, crash by crash.

- **Before the exchange:** the old instance is in place, and an ordinary start decides its open entries.
- **After it, before step 4 is durable:** the restored instance is closed at every start and goes on. It is never shown as restored.
- **The old instance's outcomes:** without the rule on old-store rows, a request that had taken effect there would have become unresolved, since the start no longer records its decision.
- **A held cancellation:** Amendment 14 keeps the deletion from running while it is open.

## Limits

- No product test ran; nothing is measured. The code today starts the old instance ordinarily for the safety backup.
- An unfinished backup at the safety location itself makes the restore refuse. One ordinary start settles it.
- A key store or required log copy that is out also stops the safety backup, and so the restore over an existing instance.
- After a replacement, §14.5 lists the safety copy only when the owner names its place in `upms backup reconcile`. That is today's rule.

## Lineage

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_17_Draft_4_2026-12-25.md` (names the earlier ones) | `2adaae9248ff4f242ff37f1ffbfad4468b98b68d4b56ddc9d94421c458b12479` |
| `UPMS_D4_0_85_Amendment_17_Sol_Review_4_2026-12-25.md` | `576036ff47821173aa64aeb8d16fa4721215c721b4fb7b6dcb87385abc915258` |
| `UPMS_D4_0_85_Amendment_19_Sol_Review_2_2026-12-25.md` (F-A19-11, -12, -19) | `cddba12ee79b1d5751e69482b387eafa19e2ba7d3d722b3cfa7f4feea686edfa` |
| `UPMS_D4_0_85_Amendment_20_Sol_Review_1_2026-12-25.md` (F-A20-04, -05) | `1be1e2752b6c7ee30073a8eb0ed3f93c94b2cef90d95b281d15cd3f5ca60c516` |
