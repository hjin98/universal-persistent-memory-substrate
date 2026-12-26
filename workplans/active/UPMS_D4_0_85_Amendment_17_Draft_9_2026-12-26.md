# D4 0.85 · Amendment 17, draft 9: a restore that meets unfinished work

26 December 2026 · Written by Claude (AI, Opus 5.6), the rules in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified, not built.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

**One vote on how your memory is put back from a backup.** It needs no other vote.

**Yes (recommended).**

- **A check stalls as the program reapplies past changes.** Today a stalled check here can be treated as damage or loss. After a yes, the pause rule applies while the program reapplies recorded changes and checks what survived, what must be erased and which access restrictions must be put back. It tells you when one of those required checks is blocked. It can name the cause when it knows it. You cannot use the restored memory while it waits. A stalled check alone does not make a note lost or a request failed. Once the check works, the same restore can continue if its progress can be verified.
- **If you ask to try an unfinished edit again after the restore.** If the program temporarily cannot open the saved edited text, it does not count that text as lost. The affected area keeps its existing restrictions.
- **Two tests.** To back up a stopped installation before replacing it, the program starts it. That start already settles an ordinary half-finished request today. One test will check this. The other loses that installation first. A request whose result cannot be known must then stay unresolved.

**What it costs.** Code must change. How long a wait lasts has not been measured.

**No or blank.** The current text stays in force.

**Not part of this vote.**

- A way past a lasting block, or a way to resume after the program is interrupted.
- The question you get when recent changes cannot be verified. You still decide separately whether to accept the gap. Deleted notes can then reappear, and changes or access restrictions may be missing.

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
| D4 §14.4 step 3 | The log is processed once, in position order, against it: | The log is processed once, in position order, against it. **A blocked check.** While carrying out this restore's step 3, pause at a required check whose result cannot yet be established because a read or write is blocked. This includes required checks at the final classification, purge and barrier gates before step 4. A later `restore resolve --reissue` follows its own rule below. The block establishes neither an outcome nor absence, damage, loss or inability to apply. Time elapsed is no proof. Keep the restored instance closed and report the block. Preserve independently established decisions, holds and restrictions. On continuing the same replay, first verify the effect of any write whose result is uncertain. Continue in position order, completing only work still needed. Until verified, neither repeat that write nor advance past it. Finish replay, the required purge and the barriers before step 4. Step 5 still requires the completed restore record. The branches: |
| D4 §14.4 step 3 | conflicts with a decision entry or cannot be read contains the scope. If no row is present, its outcome | conflicts with a decision entry or is damaged contains the scope. If the row is proved absent, its outcome |
| D4 §14.4 step 3, after the refusal of `--reissue` | and corrects, redacts or deletes it by a new request. | and corrects, redacts or deletes it by a new request. A blocked check of a replacement proves no loss. Before disposition, report the blocked prerequisite, leave the entry unresolved and preserve its scope hold. Make no disposition on that cause. If a disposition is already durable, preserve it and report separately any block on the new request. Retry any existing new request by its own identity. The block itself changes no restriction and does not close other scopes. |
| D4 §14.4 step 3, last paragraph | is in neither the restored state nor the log is applied all the same | is proved absent from both the restored state and the log is applied all the same |
| D4 §14.4 step 3, last paragraph | missing since restore ⟨id⟩" (core §12.4, restore closure). | missing since restore ⟨id⟩" (core §12.4, restore closure). A redaction's replacement counts as absent, too, only when it is proved absent from both the restored state and the log. |
| D4 §14.4 step 3, last paragraph | An entry that authenticates but cannot be applied keeps its scope closed. | An entry that authenticates but is proved unable to be applied for a reason independent of any blocked check keeps its scope closed. |
| D4 §18, after `restore_unresolved` | because an operation entry's outcome could not be established (§14.4) \| | because an operation entry's outcome could not be established (§14.4) \|<br>\| `restore_incomplete{restore_id, cause?}` \| Replay has entered §14.4 step 3 and a required check is blocked. The owner’s authorized restore command reports this code and restore identity. While step 2 awaits acknowledgment, preserve `restore_unproven{restore_id, interval}`. Preserve specific refusals at their own checks. At a reachable memory endpoint, refuse the request before memory admission, using this code after ordinary authentication and authorization. Apply §13.1 size-only accounting to the daemon’s envelope. If it cannot commit, return `release_unavailable` alone. Name the established cause as `key_store`, `log`, `database` or `storage`, or omit it. The identity and cause carry no raw diagnostic, path or payload. The restore identity grants no access. \| |

## The evidence

| Place | Old | New |
| --- | --- | --- |
| Amendment 8, U4 (SC-P36R-01) | which has an identity and a scope of its own. | which has an identity and a scope of its own. For each replacement run, use a valid selected archive and a schema-admitted stopped installation. The extra operation has no outcome row, no decision and no prior restore hold. The ordinary start for the safety archive decides it once against the intact store. Check that decision in the surviving log and the safety archive. In the replacement runs replay follows that decision and applies its effect at most once. Compare the exact unresolved entries and scopes from those runs independently. |
| Amendment 8, U4 | Every operation without either, that one among them, is `restore_unresolved` | Every operation without either is `restore_unresolved` |
| Amendment 8, U4, the unknown answer | Once more, answer "unknown". | In a separate stopped-instance replacement run, answer 'unknown' and withhold all other proof of the latest position. Include an operation in its own scope that an earlier restore had already left unresolved. Carry its authentic operation entry and earlier restore hold in the applied log, with no outcome row at the selected cut and no decision. It is distinct from the ordinary pending operation that the safety start decides. |
| Amendment 8, the end of U4 | > - **U5, refused inputs.** | ><br>>   **Separate loss control.** Fork the stopped state with the extra operation still undecided, before the safety start. Lose the canonical store and retain its authentic log with the entry but no decision. Restore the older archive to an empty destination. The replay state has no outcome row for that entry. Use a permitted proof, or obtain the separate §14.4 acknowledgment before replay. Independently check the exact `unresolved_entries` and corresponding `restore` log list and scopes. The extra operation is listed in both, its scope refuses even the owner’s ordinary access, and neither effect nor decision is made for it. Check these facts again after ordinary restart. This control makes no safety archive and has its own expected results.<br>> - **U5, refused inputs.** |
| BK-10 (c) | before its canonical commit, then restore an older archive with that surviving local log. | before its canonical commit. Then lose the old canonical store without an admitted start. Keep its authentic log with the entry still undecided. Restore the older archive to an empty destination with that log, using permitted proof or separate acknowledgment before replay. |
| X17, stimulus | a mid-chain entry with a corrupt authentication code \| | a mid-chain entry with a corrupt authentication code; in a fourth, separate run, verify the operation and its scope and establish that its outcome row is present, then damage only that row \| |
| X17, oracle | the third refuses the restore, since the entry cannot name its scope reliably \| | the third refuses the restore, since the entry cannot name its scope reliably. The fourth run contains the scope as `restore_unresolved`, records no new historical outcome for that operation, and keeps the scope closed until resolved. Observe which condition replay establishes for the row. Require present and damaged. An absent classification fails even if the scope remains closed \| |
| X17, mutants | \| Deciding `void` against the cut \| | \| Deciding `void` against the cut; treating the damaged row as absent \| |
| V-61 | "Cannot be read" branch not stimulated \| X17: unreadable idempotency row → scope contained. Mutant: unreadable treated as absent | Damaged-row branch and blocked check not stimulated \| Damage or block only the required outcome-row check. X17 verifies that replay establishes that the row is present and damaged and leaves the scope contained. A temporary block pauses replay without classifying the entry in W-68. Mutant: damaged or blocked treated as absent |
| C-14.4-7 | conflicting with a decision entry or unreadable: scope contained \| | conflicting with a decision entry or damaged: scope contained. For the distinct blocked-check case see C-18-27a \| |
| C-14.4-7, note | \| X17, V-61 \| covered \| V-61 (1.3) exercises: "Cannot be read" branch not stimulated | \| X17, V-61 \| covered \| V-61 (1.3) exercises: damaged-row branch not stimulated |
| C-14.4-12 | then tombstones purge restored payloads \| | then tombstones purge restored payloads. For the distinct blocked-check case see C-18-27a \| |
| C-14.4-13 | listed in `missing_references`, rendered "missing since restore" \| | listed in `missing_references`, rendered "missing since restore". For the distinct blocked-check case see C-18-27a \| |
| C-14.4-14 | An entry that authenticates but cannot be applied keeps its scope closed \| | An entry that authenticates but is proved unable to be applied for a reason independent of any blocked check keeps its scope closed. For the distinct blocked-check case see C-18-27a \| |
| C-14.4-19 | Tombstoned restored payload purged before serving \| | Tombstoned restored payload purged before serving. For the distinct blocked-check case see C-18-27a \| |
| C-14.4-34 | applies neither the correction nor the redaction, and says so first \| | applies neither the correction nor the redaction, and says so first. For the distinct blocked-check case see C-18-27a \| |
| After C-18-27 | \| C-18-27 \| `restore_unresolved` \| X17 \| covered \| closed by X17 (§4.8); was: S (X17) \| | \| C-18-27 \| `restore_unresolved` \| X17 \| covered \| closed by X17 (§4.8); was: S (X17) \|<br>\| C-18-27a \| Step 3 pause and resumption, required read, decision write, purge and barrier gate, no false loss, reissue prerequisite, owner report and accountable memory refusal (§§13.1, 14.4, 18) \| W-68 \| open until witnessed \| Amendment 17 \| |

Evidence §4.10 adds:

> | W-68 | §§13.1, 14.4 step 3, 18; X17, T13 (e), BK-10 (h) | A restore that is blocked for now | Restore an archive to an empty destination. In a separate proof-withheld run check `restore_unproven` and its identity and interval before acknowledgment. After acknowledgment, in separate runs block a required read of a present outcome row, the required opening of a surviving sealed receipt, the append of its recovered decision, the check for a needed and surviving redaction replacement, and the purge of a restored tombstoned payload. In a separate run, complete the required purge and block establishment of a required barrier. Verify that neither the completed restore record nor serving is allowed until that barrier is established. Inject at the reached check before its result is established. For the append also lose the reply after durable writing. Observe attempted decision writes as well as durable entries. Require verification of the first write before any second attempt or any advance past it. When verification shows that the first write is durable, require one attempt in total. Require the authorized restore report to carry `restore_incomplete` and the same restore identity. If it gives a cause, require the established cause from the allowed set. Reject any raw diagnostic, path or payload. Require no hold, missing reference or new outcome inferred from the block. Require no completed restore record and no serving while blocked. On a reachable, authenticated and authorized memory path, check the accounted typed refusal, then separately fail only its accounting commit and require `release_unavailable` alone. Continue the same replay and compare effects, decisions, holds, missing references and purge with the undisturbed run, mapping restore identities. When Amendment 11 choice 1 is in force, use a replacement in the selected recovery state that remains eligible after replay. Check that a blocked read does not classify it as not recovered. Compare the exact protected `replacements_not_recovered[]` identities with the undisturbed run. Use separate controls for a proved absent outcome row, a damaged outcome row with a verified entry and scope, and a still-needed redaction replacement proved lost from every copy. Require `restore_unresolved` with no decision for each of the two rows, and the lost replacement in `missing_references`, with its original blocked and purged. Separately block a surviving replacement read before `--reissue` disposition and check the old hold, no new disposition or loss claim, and successful retry after repair. Mutants: treat a blocked check as absence, retry an already durable decision after a lost reply, or open with a required barrier unfinished. Further mutants: open with the required purge unfinished, refuse the blocked `--reissue` as `reissue_replacement_lost`, or send the typed refusal although its accounting failed. Joint mutant: record the blocked replacement as not recovered. |

The count sentence of Appendix B stays: it counts the base rows, and C-18-27a comes beside them.

## Does a ratified sentence promise that the request stays open?

I searched the base, the ratification records and the core for "undecided", "unresolved", the live instance and its archive. **None does, except U4 itself.**

| Text | Reading |
| --- | --- |
| Amendment 8, §14.2 | The next admitted start decides open entries against the state at that start. It names no exception for a backup |
| D4 §14.2 (d) | An entry that an earlier restore left unresolved stays so at every start. This text keeps that |
| D4 §14.4 step 3 (SC-D442-01) | No decision against an *earlier* state. The start uses the latest one |
| D4 §14.4 step 1; core §12.7; BK-1 | An archive of the live instance comes first. Nothing on open requests |
| Amendment 8, §5.4 | A row that does not fit "leaves an existing instance as it was". If a source row fails the §5.4 check, the command owes the existing-instance preservation that §5.4 states. U4’s safety-start expectation is for a valid source and an admitted start. |
| BK-10 (c) | "Surviving" log: the store is gone. The new words say so |

## Beside the open proposals

Amendment 17 stands on its own. The two proposals edit distinct U4 anchors. For their joint gate with Amendment 11 choice 1, apply the conditional row below.

| Valid only when | Old (Amendment 11, draft 8, SHA-256 `8ee44cbf30bd9c5355a3be5e6221df0272d6bec255acff91bd6e18276b42f9e5`) | New |
| --- | --- | --- |
| Amendment 17 and choice 1 of Amendment 11 are both ratified, in either order | **The gate of U4.** If choice 1 is adopted, donor recovery ceases to be a condition of T04, X12 and U4. SC-P36R-01 still gates U4 at the command. A safety-only start must preserve the pending operation through archive publication and before replay. A serving-instance warning check does not witness that stopped-instance path. If Amendment 17 is later ratified, align the fixtures with its replacement and proof order. | **The gate of U4.** With Amendment 11 choice 1 adopted, donor recovery ceases to be a condition of T04, X12 and U4. While Amendment 17 is unratified, SC-P36R-01 stays open and U4 cannot count as witnessed at the command. Once both are ratified, use Amendment 17’s stopped-instance start and separate store-loss control. The safety start decides the ordinary pending operation once and its safety archive contains the decision. The loss control publishes no safety archive. The two safety-copy branches retain Amendment 11’s exact protected replacement-gap and purge checks. The separate unknown-witness branch retains its acknowledgment check. Neither a serving-instance warning run nor the loss control substitutes for the stopped-instance witness. |

**For the owner record.** If Amendment 11 choice 1 takes effect first, the Amendment 17 ratification applies this replacement. If Amendment 17 takes effect first, the ratification of Amendment 11 choice 1 must adopt its gate with this replacement already applied. Until both take effect, Amendment 17 stands on its own and no wording from the other proposal is in force by virtue of this row.

No old text here overlaps one of Amendments 14, 15, 16, 19, 20 or 21. Amendment 20, draft 5, leaves the row of `restore_incomplete` to this text (F-A20-24).

## Review 8, finding by finding

| Finding | Place |
| --- | --- |
| F-A17-70 | X17's fourth run; V-61 |
| -71, -72 | W-68, two sentences |
| -73 | W-68, after the comparison with the undisturbed run and at the end |
| -74 | "For you", the first item |
| -75, -76 | Limits |

## Departures from the reviewer's words

| Place | What, and why |
| --- | --- |
| "For you" | The first two items stand as the reviewer wrote them. The rest gives its facts in shorter sentences, under the headings of draft 6. Mine: "(recommended)" and "It needs no other vote" |
| U4, expected result | "that one among them" goes: the replacement runs now decide that operation. The review does not name these words |
| Step 3, "is damaged" | Kept from draft 6. Without it, "cannot be read" would contradict the new rule |
| Step 3, `--reissue` | The addition comes after the whole passage on the refusal. Directly after the refusal it would cut "Setting it aside" off from its entry |
| Step 3, the replacement of a redaction | Choice 1 of Amendment 11 replaces the sentence "A redaction whose replacement is in neither …". So the proof of absence stands in a sentence of its own before it, which fits both versions |
| V-61; C-14.4-7, note | Mutant added in the new terms, for the old one. "Cannot be read" also goes from V-61's reason and from the note that repeats it |
| W-68, controls | The three controls had no expected result. They now have today's: BK-10 (h), X17's fourth run, and the reference listed as missing |
| W-68, further mutants | C-18-27a also names the purge, the reissue and the accounted refusal. Each had a run and no mutant |
| U4, the end | An empty quoted line stands before the loss control, so that it is a paragraph of U4 |
| Conditional row | The heading "The gate of U4." is kept |
| Frames | "The branches:" leads back to the list of step 3 |

## Limits

- No product test ran; nothing is measured. No case is qualified by this text review. The current stopped-instance guard calls ordinary start. Current replay, status, and reply code need their own tests for the exact pause, fields and accounting. See `src/upms/restore_command.py`, `src/upms/restore.py` and `src/upms/committer.py`.
- **An interruption in the middle (F-A17-48).** Today's texts do not say how a restored instance starts when the program stops during step 3 or before the restore record. This text does not settle it.
- A block that never ends keeps the instance closed. No command ends such a restore.
- Review 5’s login timing, replacement fence, uncertain selection, and safety-copy accounting stay open under §§12.6, 14.4 step 1, 14.5 and 14.7 (F-A17-43 to -45, -48). The ordinary writer and its prefix stay under §14.5 (-46). No outcome evidence is carried from the replaced store by a new rule. The lone disposition and general hold exit remain open under §14.4, Amendment 9 A8 and `DESIGN_NOTE_UNFINISHED_REQUESTS.md` (-47, -53). Load, proof, final recording, permanent failure and recovery after loss of all usable sources are outside the step 3 pause (-49; §§14.3–14.4, core §13). The code’s load, exchange and busy uses of `restore_incomplete` still have no row (-50). F-B11-05 remains with Amendment 6 T04, X12, U4 and the donor decision. A lost schedule cancellation can still leave the deletion due (§§12.6, 14.6). Standby promotion and permission to overwrite an unreadable store have separate open questions (-53). See `DESIGN_NOTE_ORDER_OF_REPLACEMENT.md` for replacement choices.
- Review 5's W-61 special-writer case was cut. Its absent handover files (-54) are no longer cited.
- The §5.4 qualification, proof or acknowledgment before BK-10(c) replay, separate reissue placement, proof of absence before either redaction classification, V-61's new mutant, the headings and the return to the replay branches fit their neighbors. Amendment 11's independent loss proof remains a separate requirement. The second vote applies the hash-bound gate replacement in either order. If choice 1 goes first, its original safety-only-start gate remains open until the second vote. It cannot count as a witness under the ordinary start rule. If Amendment 17 goes first, the donor question stays open under Amendment 6 T04, X12 and U4. See F-B11-05 and D-220.
- F-A17-61 and -62 are carried forward. For interruption, replacement and unfinished dispositions see §§14.4–14.7, Amendment 9 A8 and the two design notes named in draft 7. The current guard calls ordinary start in `src/upms/restore_command.py`. The exact pause, status fields and accounted refusal still require implementation evidence in `src/upms/restore.py` and `src/upms/committer.py`. BK-3 still owns the direct witness for local-log proof when BK-10(c) uses acknowledgment.
- Interruption, permanent blockage, replacement order and incomplete dispositions remain under §§14.4–14.7, Amendment 9 A8 and the two design notes named in draft 7. The older §14.4 step 3 text puts a conflicting decision under the branch for an entry with no decision and summarizes ordinary start too broadly. For a prior restore hold, follow the explicit §14.2(d) rule and BK-10(h). F-B11-05 stays open on the current base. With both votes, the joined gate drops the donor obligation and keeps the safety-start witness.
- The stopped guard calls ordinary start in `src/upms/restore_command.py`. The pause, status and accounted refusal still need implementation and command evidence. See `src/upms/restore.py` and `src/upms/committer.py`. BK-3 remains the direct witness for local-log proof when the loss control uses acknowledgment.

## Lineage

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_17_Draft_8_2026-12-26.md` (names the earlier ones) | `8ff711b8f718a93ecfaac9272b46bce04cdcc141fa0d9cabdc3c054535f3cad1` |
| `UPMS_D4_0_85_Amendment_17_Sol_Review_8_2026-12-26.md` | `2bc8c373c90c63dda58a8e6ae52a59d375362208b2ae884d204a6c22485e59e2` |
