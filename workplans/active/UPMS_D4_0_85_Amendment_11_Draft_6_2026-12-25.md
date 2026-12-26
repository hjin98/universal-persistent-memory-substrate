# Core 6.34 and D4 0.85 · Amendment 11, draft 6: warn, fetch nothing

25 December 2026 · Written by Claude (AI, Opus 5.6), the new rules mostly in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified, not reviewed, not built.** An author cannot accept its own text. Drafts 1 to 5 did not pass; this draft needs a new review before you vote.

# For you

One vote: choose 1, 2 or 3. Blank counts as 3.

**The case.** You remove words from a note; UPMS keeps a cleaned note. Later you go back to a backup file that holds only the old one. Another file may hold the cleaned one. This morning you decided that recovery must try to fetch it from there.

**1. Take that part of the decision back (recommended).** Recovery only warns you, every time, that a backup may leave out cleaned notes. It cannot say whether yours does. You can stop and start again with another whole file.

*The price.* If you go on, a cleaned note can stay out though another file holds it. That file may be damaged, need another key, bring back the fault, or tell a different history. Routine backup replacement can remove the last copy. The test you accepted changes. The rule still needs code and checks.

**2. Keep the decision; ask for more design and tests.** Recovery would fetch the exact cleaned note while you keep your chosen file.

*The price.* It needs proof of the note, of the shared history and of who may read it; without proof the note stays out. You may wait longer for the memory. Today's rules apply until it is built; five drafts have failed.

**3. Neither.** Today's rules stay, and this morning's stays unused. If its log of removals shows this one and the cleaned note is not there, UPMS calls it missing, even if another file holds it. Nothing warns you before. The accepted test stays unmet.

**With every choice:**

- Work newer than the file can be lost, with answers to earlier requests. Changing files later loses later work too.
- UPMS applies the removals and access limits it can prove. If it cannot prove its log complete, it stays closed until you accept the gap. Then deleted words or notes can return, and a deletion, its cancellation or a change of who may read can be missing. Your agents wait until you have checked each area.
- Your password and those of the services are replaced.
- Checks and cleanup can keep the memory closed past a four-hour target.
- Older files keep removed words until replaced.
- Corrected notes are not fetched.

Not measured: how often this happens.

# The texts, for the reviewer

SSDP 7.2.1 · D3, then D4 and evidence, for choice 1. Not needed for the vote. The base is the core 6.34 with D-223, and D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13. No file is edited.

**SERIOUS CHALLENGES.** D-223's question 2 demands a recovery from other copies that five drafts could not specify safely (F-A11-32, F-B11-05). Text 1 changes that D3 rule by the owner's vote; Texts 2 and 3 hold only with it. **SC-P36R-01** stays open: Amendment 17 owns it.

**"Old" and "New", or a row of a table:** the old text stands exactly once in the named file, and no accepted amendment replaces it.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_Core_6_34_Amendment_Draft_6_2026-12-25.md` | `86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4` | its new texts of §§12.4 and 12.5 |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§5.2, 14.1, 14.4 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | T04, X12, BK-1, C-14.4-13; new rows C-14.4-35 and W-42 |
| `UPMS_D4_0_85_Amendment_6_Draft_2_2026-12-24.md` | `530e708b59207f6f44001d493cec6673dc1230376be56546a82ae32af946a12f` | its row T04 |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` | its case U4, two places |

**Scientific record: none material:** rules for recovery; no meaning of D1 or method of D2 changes.

## Text 1: the core (D3)

Old (question 2, §12.4):
> - **A surviving copy of a redaction's replacement** is what this rule accepts. Make bounded checks of known eligible sources, including any safety archive made for this restore, and recover the exact committed replacement before service whenever a verified copy is found. Record unchecked sources, and keep service closed if a missing check prevents required proof, containment, the promised recovery point or minimum service. Use the committed record at its replay position, or verify its exact binding to that position and history from a donor. Accept separate bytes and a usable key only when they verify against that binding. A donor does not move the restore cut or supply later rights or state.

New:
> - **A redaction's replacement.** A restore does not fill an absent redaction replacement record from another copy or reconstruct it from the original. Recover that replacement only as part of the selected recovery state, under its committed record and the replayed controls. Another archive requires a new whole restore. Before an archive restore loads anything, warn the owner that the archive may leave out cleaned notes. Recovery-log sources, required proof, known-record payload repair, containment, recovery point, minimum service and pre-service purge still follow their own rules.

| Place | Old | New |
| --- | --- | --- |
| Question 2, §12.4 | **A payload without such a binding** is not a surviving copy | **A payload without its committed record** is not that replacement |
| Question 2, §12.4, "What the restore reports" | An unverified surviving payload does not establish loss. If the text was not recovered and an unchecked source could still supply it, mark the gap and report “not recovered”. A found but unverified text keeps its own label. Service stays closed | Classify a committed redaction's replacement here, after replay, and not under the general rule on missing records above. An absent replacement with no effective later removal is not recovered. Independently established loss is missing. Unavailable text for a known record, unverified text encountered during normal validation and effective removal keep their own outcomes. A restore need not search for unverified text. Service stays closed |
| Question 3, §12.4 | Check known eligible sources, record any that could not be checked, and recover any verified copy needed for the selected history before service. | This rule changes no source or replacement eligibility. The whole-archive redaction rule asks no optional-copy question and records no continue-without-copy decision. Questions, waits and related tests for an optional copy apply only where a separately accepted recovery rule provides one. Required proof and elapsed-time rules still apply. |
| Question 1, §12.5 | A donor is another copy from which a restore takes single records. An eligible donor supplies only state proved for the restored revision. | Preserve a proved pending revision carried in the selected recovery state as pending. Applicable opening and archive work remain subject to their fences. |

**What this vote supersedes.** This vote supersedes the cross-copy search and recovery in D-223 question 2, including the recommended choice's description, the two-copy cases and the reports of unchecked donor copies, wherever the core amendment repeats them: the "Changes below" of questions 2 and 3, the paragraph on several yes votes, and the rows 2 of "What must follow" and "What is kept". Use amended question 2 only with D4 §§5.2, 14.1 and 14.4 and aligned T04, X12, U4, BK-1 and W-42, adopted together here. Evidence remains open until checked. D-205 A3's established-loss label stays. D-220's U4 finding describes the former test. Questions 1, 3, 4 and 5 keep their separate gates.

## Text 2: D4

Old (§14.4, step 1):
> The archive's cut and creation time are shown before the owner confirms.

New:
> The archive's cut and creation time are shown before the owner confirms. The same confirmation always shows this fixed warning, whatever the archive or any log holds: *"This backup may leave out cleaned notes. This check cannot tell whether any are kept elsewhere or whether all removals are known. It has checked no other backup. You can cancel and start a separate restore with a file you choose. That restore checks its own history and may ask you to accept a gap. If a safety backup of the present instance is made, it reflects what that instance held and may contain the fault you are trying to escape."* It shows no number, names no note and no other file, and reads nothing of a live instance. If the chosen file or cut changes, ask again. Decline or end of input leaves the instance and credentials as they were.

Old (§14.4, step 3):
> A redaction whose replacement is in neither still applies: the original's barrier is established and its payload purged before serving, and the replacement is listed as missing, so removed text never returns and the retained text is stated as lost (D-205 A3).

New:
> **An absent replacement of a committed redaction** follows this rule and not the general one before it. Apply its original barrier and purge restored live surfaces before service. Classify after replay. If a later applied redaction or effective deletion removes the replacement, omit its gap. A present replacement record follows ordinary release rules and §8.2 for unavailable bytes. An absent replacement is not recovered, outside `missing_references`, unless loss is independently established and is then reported as missing (D-205 A3). A short or unchecked log does not establish loss. Keep not-recovered identities in the protected restore record. Project details and counts only when current entitlement to the affected replacement and its disclosed fields can be established; such a reader sees "cleaned text not recovered at restore ⟨id⟩". An ordinary reader without that entitlement gets the same response as without the gap. Do not expose the raw list. Keep the original request's binding, result and receipt under §6.2 and Amendment 13 Text S; a notice of the gap never supplies that result. Keep proof and unproven-interval notices separately.

| Place | Old | New |
| --- | --- | --- |
| D4 §5.2, `restore_record` | `acknowledged_at?`, `missing_references[]`, | `acknowledged_at?`, `missing_references[]`, `replacements_not_recovered[]` (protected identities; shown only as §14.4 step 3 allows), |
| D4 §14.1, `redaction` | where no copy of the replacement survives, §14.4 lists it as missing (D-205 A3) | an absent replacement is an exception to the general rule on missing records and is reported as §14.4 step 3 states (D-205 A3) |

## Text 3: the evidence

| Place | Old | New |
| --- | --- | --- |
| Evidence, T04 | purge the original; restore an old backup \| | purge the original; restore an old backup, using one cut that holds the verified replacement and one that predates it, with its commit in the applied log \| |
| Evidence, T04 | Retained spans survive only via the replacement, byte-identical; removed | Retained spans survive only via the replacement, byte-identical; where it is absent and still needed, its exact identity is not recovered; with the purge held before opening, the old revision and old derivations stay refused; removed |
| Amendment 6, T04 | a replacement that survives in a copy is kept; one that is lost is listed as missing and not reconstructed | a replacement that the selected cut holds is kept; one that it lacks and that is still needed is not recovered, taken from no other copy and not reconstructed. No gap is required for a redaction absent from the applied history |
| Evidence, X12 | its replacement is re-established where a copy of its payload survives, and is otherwise listed as missing since the restore | with the redaction's decision independently proved to be in the applied log, its replacement is the exact gap of §14.4 step 3, outside `missing_references` |
| Evidence, BK-1 | and their missing replacement payloads are listed as `missing_references` | the correction's missing replacement is listed in `missing_references`, and the redaction's is the gap of §14.4 step 3, checked as in X12 |
| Amendment 8, U4 | Once with that copy kept, and once with every copy of the replacement destroyed after it is written and before the replay. | Once with that archive holding the only copy of the replacement, and once with that archive unavailable after its publication; the selected cut and the applied log are the same in both. |
| Amendment 8, U4 | The replacement is served where a copy survives and is listed as missing where none does. | The same replacement is not recovered in both; check the exact missing references, this gap and the result receipt separately. |
| Evidence, C-14.4-13 | Missing needed record: entry applied, | Missing needed record, other than a redaction's replacement (C-14.4-35) and a missing result (C-14.4-11): entry applied, |

After the row C-14.4-34, add:

> | C-14.4-35 | An archive restore shows the fixed warning before anything is loaded; a committed redaction's absent replacement is not recovered, outside `missing_references`, and shown only to a reader entitled to it | W-42, T04, X12, BK-1, U4 | open until the named command cases pass, for U4 SC-P36R-01 included | added for Amendment 11 |

After the row W-41 (Amendment 9), add:

> | W-42 | §14.4 steps 1 and 3 | The fixed warning, and who sees a gap | **(a) Warning.** Hold archive A₁ after its snapshot, redact note N to R, and finish A₁ with that decision in its log; build A₂ afterwards. Confirm restores of A₁, of an archive from before the redaction, and of A₁ over a live instance → the same words each time. Decline, and separately end the input → no load, safety archive, credential rename or live change. Then restore A₂ whole, with proof or a separate acknowledgement → R has its exact bytes under the applied controls. A test restore and a restore from a base backup show no warning; the latter, with the redaction in the replayed log, has R as its gap. **(b) Gap.** Finish A₁ with, each alone: R redacted to R₂; R deleted; R's deletion only scheduled; a void redaction instead → R₂; none; R; none. **(c) Readers.** Review the scope and issue fresh, otherwise usable sessions. Compare identical readable views with and without the hidden gap → without entitlement the same response; with it, the sentence. Mutants: a warning only when the log shows a redaction (a); R taken from A₂ (b); R in `missing_references` (b); a count shown without entitlement (c) |

*Kept and shown:* the warning; the cleaned notes not recovered. *For* the owner: "Do I go on? What is not back?" *Ordered:* only with choice 1.

## Change map: draft 5 to draft 6

| Finding | Where |
| --- | --- |
| F-A11-32 | Text 1 |
| -33 (SC-P36R-01) | Not here: Amendment 17 (draft 1). U4 stays open until it is settled. Where Amendments 14 (draft 2) and 17 keep T04, X12 and U4 open on a replacement that survives only in another copy, choice 1 supersedes that condition |
| -34, -35 | Dropped: count, list, remote listing, 30 s, data of the live instance. Only the fixed warning is left |
| -36, -37 | Texts 2 and 3; the line in step 4 is gone |
| -38, -39 | "For you"; Limits |

## Limits

- Nothing is built, run or measured. None of my old texts is replaced by Amendment 14 (draft 2) or 17 (draft 1).
- The warning is the same for a backup that leaves out nothing. An owner may stop reading it.
- The texts that the other core questions still need are listed in draft 5. Q1 covers deletion, correction and a second redaction during opening. Q4 needs the ratified annex and worker changes. Q5 needs empty and follow-up pages, the bounded reply, equal-work cases, separate write refusal and measured read cost before code acceptance. None takes effect on this vote.
- What would reopen it: a real restore that missed a cleaned note which no whole file could bring back.

| Where I differ from the reviewer's words | How |
| --- | --- |
| Text 1 | Mine: the sentence on the warning; "here, after replay, and not under the general rule on missing records above", in place of a change in the base core; the list of places superseded |
| Step 1 | F-A11-34 and -35 joined and shortened. Mine: "reads nothing of a live instance". The words of F-A11-33 stand in Amendment 17's form |
| Step 3 | The general sentence is excepted, not replaced. The operator's warning stands in step 1 alone |
| Text 3 | Shortened. Mine: C-14.4-13 and -35. W-42 has three controls; the undecided redaction and the live data before authentication are left out, since no count and no live data remain |
| "For you" | Shortened and plainer. Mine: the case, "Nothing warns you before", "five drafts have failed" |

## Lineage

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_11_Draft_5_2026-12-25.md` (names the earlier ones) | `7496fc8f5d3160151a3f43adce127a5d930e3d70927fd6d1137a2c57f28b0805` |
| `UPMS_D4_0_85_Amendment_11_Sol_Review_5_2026-12-25.md` | `fe7d6671676f27c0bb85f5e273a67d59bbdf0115a2d6aa0fbadc7f7f114e8d8c` |
| `UPMS_D4_0_85_Amendment_14_Draft_2_2026-12-25.md` (not ratified) | `458301ed8ee02476a1600001f2c378a0c6aa652607d44ba9d3b473747129c001` |
| `UPMS_D4_0_85_Amendment_17_Draft_1_2026-12-25.md` (not ratified) | `87ffe62f0ce48a7bafb20ddf2de7a7ef994cf425fbac99e19789342c7cde0db7` |
| `UPMS_Owner_Ratification_Core_6_34_Amendment_1_2026-12-25.md` (D-223) | `6d3df725bc2000679bf87eac571f4515cc4df767bcb6f8b91edcc686779d1de7` |
