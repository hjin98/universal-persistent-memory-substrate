# D4 0.85 · Amendment 17, draft 6: a restore that meets unfinished work

26 December 2026 · Written by Claude (AI, Opus 5.6), partly in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified, not built.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

**One vote on future restores.** It needs no other vote.

**Yes (recommended)** changes one rule and one test.

- **A failure that passes.** During a restore, a service it needs can stop answering. Today's rules can treat that like damage or loss: an area closes until you decide, or a text is listed as missing. After a yes the restore stops at that point and says what is blocked. It goes on when the block ends.
- **A test.** Before replacing a newer installation, the program backs it up. If it was stopped, it is started first. That finishes or cancels a half-done request, as every start does. One test expects the request to stay open. After a yes the test follows the rule.

**What it costs.** Your memory stays closed as long as the block lasts. Nothing is measured, and code must change.

**No or blank.** Both faults stay.

**Not part of this vote.** What happens if the program itself is interrupted during that work, or if the block never ends. Two notes give the options.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13 (up to D-225). D-223's rules are not in use. This text needs no proposed amendment. **Scientific record: none material:** rules for recovery only.

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` |

Each old text stands exactly once in the named file, and no accepted amendment replaces it. In a table row `\|` is the character `|`, and `<br>` is a line break.

**SERIOUS CHALLENGES that this text answers, open until the vote:** SC-P36R-01 (U4 against the start rule of D4 §14.2) and F-B29-01 (§14.4 step 3 treats a passing block like a row that can never be read).

## The rule (F-B29-01)

| Place | Old | New |
| --- | --- | --- |
| D4 §14.4 step 3 | The log is processed once, in position order, against it: | The log is processed once, in position order, against it. **A blocked read or write.** This rule goes before every sentence of this step, its purge and barriers included. Distinguish a blocked required check from proved absence or damage. A temporary block on a required read or write establishes no outcome, no absence, damage or loss, and not that an entry cannot be applied. Never infer loss from elapsed time. The restore stops there, keeps the instance closed and reports what is blocked. For that cause it records no hold, decision or missing reference. When the block ends and the same restore is continued, it takes up the blocked check again. Proved absence and damage keep the branches below: |
| D4 §14.4 step 3 | conflicts with a decision entry or cannot be read contains the scope. | conflicts with a decision entry or is damaged contains the scope. |
| D4 §18, after `restore_unresolved` | because an operation entry's outcome could not be established (§14.4) \| | because an operation entry's outcome could not be established (§14.4) \|<br>\| `restore_incomplete{restore_id, cause?}` \| The instance is closed because §14.4 step 3 is not finished. While step 2 still requires acknowledgment, use `restore_unproven`. `cause` names what blocks the step: `key_store`, `log`, `database` or `storage`. Omit it when unknown. Emit no raw diagnostic, path or payload in these fields. If accounting cannot commit, send the §13.1 refusal \| |

## The evidence

| Place | Old | New |
| --- | --- | --- |
| Amendment 8, U4 (SC-P36R-01) | and one operation with neither outcome nor decision, which has an identity and a scope of its own. | and one operation with neither outcome nor decision, which has an identity and a scope of its own. In each branch the instance is stopped. The start for its own archive decides that one once under §14.2, and that archive's log holds the decision. |
| Amendment 8, U4 | Every operation without either, that one among them, is `restore_unresolved`, and its scope is closed. | That one keeps the decision of the start and is not decided again. Every operation still without either is `restore_unresolved`, and its scope is closed. On a separate copy, lose the old store before any start, keep its log, and restore to the empty destination, with the position proven or acknowledged. There that one is `restore_unresolved`, and its scope is closed. |
| BK-10 (c) | then restore an older archive with that surviving local log. | then lose the old store without starting it, and restore an older archive with that surviving local log. |
| V-61 | X17: unreadable idempotency row → scope contained. Mutant: unreadable treated as absent | X17: damaged idempotency row → scope contained. Mutant: damaged treated as absent. For a temporary block run W-68 |
| C-14.4-7 | conflicting with a decision entry or unreadable: scope contained \| X17, V-61 \| | conflicting with a decision entry or damaged: scope contained; a blocked read settles nothing (open: W-68) \| X17, V-61, W-68 \| |
| C-18-27 | `restore_unresolved` \| X17 \| | `restore_unresolved`; `restore_incomplete` (open: W-68) \| X17, W-68 \| |

Evidence §4.10 adds:

> | W-68 | §14.4 step 3, §18; X17, T13 (e), BK-10 (h) | A restore that is blocked for now | Restore an archive to an empty destination and acknowledge the unproven interval. The log holds an undecided entry whose outcome row is in the cut, a redaction whose replacement is in the cut, and a deletion with a restored payload to purge. In separate runs block the database read of that row, the key store, and the purge. Inject each fault after its check becomes reachable. Require a closed instance, the named cause, and no hold, decision or missing reference for it. Where authentication and accounting are usable, a memory request gets `restore_incomplete` with the restore's identity. Elsewhere check the restore's own message. Separately deny accounting and check §13.1. End the block and continue the same restore. Compare effects, decisions, holds and missing references with an undisturbed restore of the same inputs. Map the newly allocated restore identity. Controls on separate copies: the row proved absent → BK-10 (h); the row damaged → X17; the replacement proved absent → T13 (e) |

## Does a ratified sentence promise that the request stays open?

I searched the base, the ratification records and the core for "undecided", "unresolved", the live instance and its archive. **None does, except U4 itself.**

| Text | Reading |
| --- | --- |
| Amendment 8, §14.2 | The next admitted start decides open entries against the state at that start. It names no exception for a backup |
| D4 §14.2 (d) | An entry that an earlier restore left unresolved stays so at every start. This text keeps that |
| D4 §14.4 step 3 (SC-D442-01) | No decision against an *earlier* state. The start uses the latest one |
| D4 §14.4 step 1; core §12.7; BK-1 | An archive of the live instance comes first. Nothing on open requests |
| Amendment 8, §5.4 | A row that does not fit "leaves an existing instance as it was". That speaks of the load. The ordinary start and its archive come under their own rules |
| BK-10 (c) | "Surviving" log: the store is gone. The new words say so |

## Beside the open proposals

No old text here overlaps one of Amendments 11, 14, 15, 16, 19, 20 or 21, so the order of the votes does not matter.

- **Amendment 11, draft 8,** changes two other places of U4, and they fit in either order. One sentence there, under "The gate of U4", says that a safety-only start must keep the request open. It does not fit this text and must go if both are ratified.
- **Amendment 20, draft 5,** leaves the row of `restore_incomplete` to this text (F-A20-24) and changes nothing near it.

## Review 5, finding by finding

| Finding | Result |
| --- | --- |
| F-A17-43, -44, -45 | No longer apply: no new fence, login timing or safety location. Options in `DESIGN_NOTE_ORDER_OF_REPLACEMENT.md` |
| -46 | No longer applies: the backup before a restore uses the ordinary writer |
| -47 | No longer applies: the ordinary start records the old store's outcomes in the log, as today. Its rule on a lone disposition: `DESIGN_NOTE_UNFINISHED_REQUESTS.md` |
| -48 | Limit below; options in the first note |
| -49 | Answered for step 3. Proof, load and the lasting block: first note |
| -50 | Answered with the two fields that step 3 needs |
| -51 | W-61 is gone. W-68 is reworked; V-61, C-14.4-7 and C-18-27 mark the new case open |
| -52 | Page rewritten for the smaller text |
| -53 | Its gaps stay as they are |
| -54 | No hand-over file is cited any more |

**Departures from the reviewer's words.** -49 covers load, proof and recording too; here only step 3, where the fault is. "Contain proved damage only when …, otherwise refuse" is left out: today's branches stay. -50 names seven steps, three reasons, seven causes and four next actions; this rule needs four causes. From -51, W-68 uses acknowledgment only, since no proof is needed to reach the fault. Mine: the frame of both tables, and the reading of U4 and BK-10 (c).

## Limits

- No product test ran; nothing is measured.
- **An interruption in the middle (F-A17-48).** Today's texts do not say how a restored instance starts when the program stops during step 3 or before the restore record. This text does not settle it. See the first note.
- A block that never ends keeps the instance closed. No command ends such a restore.
- The program also uses `restore_incomplete` for a load, an exchange and a busy instance. Those uses still have no row.

## Lineage

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_17_Draft_5_2026-12-26.md` (names the earlier ones) | `91db49582eb53774f50371c05fb4c36842e275fca0da8674cf2ba2a5819eb1e7` |
| `UPMS_D4_0_85_Amendment_17_Sol_Review_5_2026-12-26.md` | `b87bb4a314a8f9e0c34d26db72ce0bdd054fc245f293093898f803eb3d566a11` |
