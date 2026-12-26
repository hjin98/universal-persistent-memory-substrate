# Core 6.34 and D4 0.85 · Amendment 11, draft 8: warn, fetch nothing

25 December 2026 · Written by Claude (AI, Opus 5.6), the new rules in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified, not reviewed, not built.** An author cannot accept its own text. Drafts 1 to 7 did not pass; this draft needs a new review before you vote.

# For you

Vote 1, 2 or 3. Blank counts as 3.

**The case.** You remove words from a note; UPMS keeps a cleaned note. Later you restore a backup holding only the old one. This morning you approved a rule that would try to bring the cleaned note across from another backup. It is not in use yet.

**1. Take back the rule about searching other backups (recommended).** Before you agree to use the file, UPMS warns that it may leave out cleaned notes. It cannot tell from that check which ones. If the list of changes used in the restore says your removal took effect, UPMS keeps the old words from being shown. If the cleaned note should still be there but could not be brought back, UPMS tells you afterwards if it can prove you may see that information. *The price:* if you go on, a cleaned note can stay out although another backup holds it. You can cancel and choose another whole backup. That file might be damaged or bring back the fault. The test changes. The new rule still needs code and testing.

**2. Keep this morning's decision and ask for more design and testing.** A future restore would try to bring back the exact cleaned note while keeping your chosen backup. If no usable copy can be proved to belong to that same history, or UPMS cannot prove who may see it, the note stays out. The wait may be longer. Today's rules apply until the new rules are approved and built.

**3. Keep today's restore rules.** This morning's change stays approved and unused, and the accepted test stays unmet. If the log used for the restore records the removal but the cleaned note is absent, today's rules report it missing, even if another file holds it. No cleaned-note warning comes first. If the list of changes used for the restore leaves out your removal, there may be no notice about that note. You still get the existing warning if you are asked to go on without proof that the list is complete.

**With every choice:**

- Each time, work newer than the backup can be lost, with answers to earlier requests.
- If UPMS cannot prove its log complete, it stays closed until you accept the gap. Then deleted words can return, and deletions, cancellations or access changes can be missing. Old sessions end and agents need fresh permission after you review their areas.
- Your and the services' sign-in secrets are replaced. The old ones stop working.
- After loss of a site protected by a second running copy, the target is four hours from loss of service until basic service is checked and working. It includes your waits and the cleanup, and can be missed.
- Old backups may keep removed words until replaced, and routine replacement can remove the last cleaned copy.
- If the backup leaves out a correction, these choices give you no way to bring that correction in from another file while keeping your first restore.

Not measured: how often.

# The texts, for the reviewer

SSDP 7.2.1 · D3, then D4 and evidence, for choice 1. Not needed for the vote. The base is the core 6.34 with D-223, and D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13. No file is edited.

**SERIOUS CHALLENGES.** D-223's question 2 demands a recovery from other copies that the drafts could not specify safely (F-A11-32, -40, F-B11-05). Text 1 changes that D3 rule by the owner's vote; Texts 2 and 3 hold only with it. **SC-P36R-01** stays open: Amendment 17 owns it.

**"Old" and "New", or a row of a table:** the old text stands exactly once in the named file, and no accepted amendment replaces it. "From … to …" means everything from the first quoted words to the last, both included. In a table row `\|` is the character `|`.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_Core_6_34_Amendment_Draft_6_2026-12-25.md` | `86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4` | questions 1 to 3, its lists of what goes together, must follow and is kept, its limits |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§5.2, 14.1, 14.4 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | T04, X12, BK-1, C-14.4-13; new rows C-14.4-35 and W-42 |
| `UPMS_D4_0_85_Amendment_6_Draft_2_2026-12-24.md` | `530e708b59207f6f44001d493cec6673dc1230376be56546a82ae32af946a12f` | its row T04 |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` | its case U4, two places |

**Scientific record: none material:** rules for recovery; no meaning of D1 or method of D2 changes.

## Text 1: the core (D3)

Old (question 2, §12.4): from
> - **A surviving copy of a redaction's replacement** is what this rule accepts.

to
> Never rebuild the replacement from the original.

New:
> - **A redaction's replacement.** A restore does not fill an absent redaction replacement record from another copy or reconstruct it from the original. Recover that replacement only as part of the selected recovery state, under its committed record and the replayed controls. Another archive requires a new whole restore. Recovery-log sources, required proof, known-record payload repair, containment, recovery point, minimum service and pre-service purge still follow their own rules.
> - **The first confirmation.** Before the first confirmation to restore a selected archive into service, privately validate that archive and show its verified identity, cut, creation time and the fixed warning. Confirm before loading canonical state, making a safety archive, replacing credentials or changing the live instance. If the selection or cut changes, ask again. Decline or end of input stops before any of those actions. Preparing this confirmation consults no other archive and uses no live-instance data. A test restore and a base-backup restore have no such confirmation. The live owner's authentication and required proof or separate acknowledgement keep their own rules.
> - **In the replay.** Replay controls in order and apply containment. Purge the original from the restored live surfaces before service. The ordinary live purge target still applies outside this restore.

Old (question 2, §12.4, "What the restore reports"):
> An unverified surviving payload does not establish loss. If the text was not recovered and an unchecked source could still supply it, mark the gap and report “not recovered”.

New:
> An unverified surviving payload does not establish loss, and a restore need not search for unverified text. Classify a committed redaction's replacement here, after replay, and not under the general rule on missing records above. This exception governs the replacement reference and every projection of it. For a still-needed replacement absent after replay, record not recovered unless loss is independently established under D-205 A3. In that case record missing instead. A later effective removal leaves no replacement gap. A distinct needed reference to the same identity still follows its own rule and confers no right to disclose a protected replacement gap. A present record whose text is unavailable follows the ordinary unavailable-text rule. Keep the request's result and receipt and the unproven-interval warning under their own rules.

Old (question 3, §12.4): from
> **Questions during a restore** are asked as early and as few times as possible,

to
> New evidence about the log always follows the proof rules.

New:
> **Questions during a restore.** Questions are asked as early and as few times as possible. Work that does not depend on an answer goes on. The elapsed-time rule, required proof or allowed acknowledgement, containment, recovery point and minimum service still apply. This redaction rule asks no optional-copy question and records no decision to continue without one. If a separately accepted rule provides an optional copy, only an untimed archive restore may wait for it or record an express choice to go on without it. Otherwise the prompt closes when the required work and proof are complete. Classify any resulting gap under the rule in force. An untimed archive restore is one whose protection and profile set no time target for the incident.

| Place | Old | New |
| --- | --- | --- |
| Question 2, §12.4 | **A payload without such a binding** is not a surviving copy | **A payload without its committed record** is not that replacement |
| Question 2, "Changes below" | from "D4 §§14.4, 14.1 (the entry of a redaction) and 5.2 (`restore_record`), T04" to "an unchecked copy; purge before service." | Use amended question 2 with D4 §§5.2, 14.1 and 14.4 and evidence T04, X12, U4, BK-1 and W-42, adopted together. These cases check the selected recovery state, the applied log and purge before service. The evidence stays open until witnessed. |
| "What must follow", row 2 | from "D4 §14.4, D4 §14.1 (the entry of a redaction), T04" to "D-205 (A3) and core §1 can stand" | the same three sentences |
| Question 1, §12.5 | A donor is another copy from which a restore takes single records. An eligible donor supplies only state proved for the restored revision. | Preserve a proved pending revision carried in the selected recovery state as pending. Applicable opening and archive work remain subject to their fences. |
| Question 3, "Two kinds of questions" | from "The other kind is new in Amendment 11:" to "Only this one can be skipped." | This redaction rule adds no question about other copies. The optional-copy rule below applies only to a separately accepted recovery rule that provides one. |
| Question 3, choice 1 | from "Once the required work is done, a timed restore stops" to "An untimed archive restore may wait for the optional copy." | the same two sentences |
| Question 3, "Recovery time" | Only the optional question about another copy may be skipped at opening. | An optional question may be skipped only under the separately accepted rule that provides it. |
| Question 3, "Changes below" | an unchecked copy, a newer log found late. Amendment 11, Q1: its option 1 becomes possible for untimed restores from archives. | a newer log found late. Test optional-copy waits only if a separately accepted rule supplies an optional copy. |
| Several yes votes | Q means question, a donor is another copy that a restore draws on | Q means question |
| Several yes votes | from "Q2 sets copy eligibility and" to "donor work under the same fences." | Q2 governs redaction replacement recovery. Q3 governs questions and time and changes no eligibility. If Q1 also takes effect, preserve a proved pending revision in the selected recovery state as pending. Q4's fences apply to opening and archive work where Q4 is in force. |
| Several yes votes, the sentence on Q5 and what follows it | from "Q5 preserves Q1’s unchecked coverage for entitled readers. Report the gap" to "The individual votes need no new dependency." | Q5 preserves Q1’s unchecked coverage for entitled readers. The individual votes need no new dependency. |
| "What is kept", row 2 | The outcomes of the restore, and unchecked copies | The recovery outcome and the fixed warning. Show a replacement gap only on established entitlement. |
| Limits | Keep Amendment 11 F-A11-14–17 and -20 and W-42 open. | Keep W-42 open. |

**For the new owner record:** "Choice 1 supersedes D-223 Q2's cross-copy search, donor outcomes and donor cases, including the recommended choice's description, and updates its activation list as stated in Text 1. D-220's U4 finding records the former test. D-223 questions 1, 3, 4 and 5 keep their separate gates."

## Text 2: D4

Old (§14.4, step 1):
> The archive's cut and creation time are shown before the owner confirms.

New:
> **The first confirmation.** Before the first confirmation to restore a selected archive into service, privately validate that archive and show its verified identity, cut, creation time and the fixed warning. Confirm before loading canonical state, making a safety archive, replacing credentials or changing the live instance. If the selection or cut changes, ask again. Decline or end of input stops before any of those actions. Preparing this confirmation consults no other archive and uses no live-instance data. A test restore and a base-backup restore have no such confirmation. The live owner's authentication and required proof or separate acknowledgement keep their own rules. The fixed warning is the same whatever the archive or any log holds: *"This backup may leave out cleaned notes. This check cannot tell whether any are kept elsewhere or whether all removals are known. It has checked no other backup. You can cancel and start a separate restore with a file you choose. That restore checks its own history and may ask you to accept a gap. If a safety backup of the present instance is made, it reflects what that instance held and may contain the fault you are trying to escape."*

Old (§14.4, step 3):
> A redaction whose replacement is in neither still applies: the original's barrier is established and its payload purged before serving, and the replacement is listed as missing, so removed text never returns and the retained text is stated as lost (D-205 A3).

New:
> **An absent replacement of a committed redaction** follows this rule and not the general one before it. This exception governs the replacement reference and every projection of it. Establish the original's barrier and purge restored live surfaces before service. Classify after replay. For a still-needed replacement absent after replay, record not recovered unless loss is independently established under D-205 A3. In that case record missing instead. A later effective removal leaves no replacement gap. A distinct needed reference to the same identity still follows its own rule and confers no right to disclose a protected replacement gap. A present record whose text is unavailable follows the ordinary unavailable-text rule (§8.2). A short or unchecked log does not establish loss. Keep not-recovered identities in the protected restore record, outside `missing_references`. Record independently established loss in `missing_references`. For either outcome disclose details or counts only when current entitlement to the replacement and each disclosed field is established. To such a reader render ‘cleaned text not recovered at restore ⟨id⟩’ for not recovered and ‘cleaned text missing since restore ⟨id⟩’ for established loss. Without that entitlement the reader gets the same response as without the gap. Do not expose the raw list of protected gaps. Keep the request's result and receipt (§6.2, Amendment 13 Text S) and the unproven-interval warning under their own rules.

| Place | Old | New |
| --- | --- | --- |
| D4 §5.2, `restore_record` | `acknowledged_at?`, `missing_references[]`, | `acknowledged_at?`, `missing_references[]`, `replacements_not_recovered[]` (protected identities; shown only as §14.4 step 3 allows), |
| D4 §14.1, `redaction` | where no copy of the replacement survives, §14.4 lists it as missing (D-205 A3) | an absent replacement is reported as §14.4 step 3 states, as an exception to the general rule on missing records |

## Text 3: the evidence

| Place | Old | New |
| --- | --- | --- |
| Evidence, T04 | Retained spans survive only via the replacement, byte-identical; removed | Retained spans survive only via the replacement, byte-identical. Run two proved restores. One cut holds the verified replacement, still eligible after replay. The other cut predates it and the applied log proves its commit. Check byte-identical retained text in the first and the exact protected not-recovered identity in the second. Hold purge before opening and check refusal of the original and old derivations. A redaction outside the applied history creates no replacement gap. Removed |
| Amendment 6, T04 | a replacement that survives in a copy is kept; one that is lost is listed as missing and not reconstructed | the two proved restores of evidence T04, with the outcomes stated there |
| Evidence, X12 | purged before serving; its replacement is re-established where a copy of its payload survives, and is otherwise listed as missing since the restore | purged before serving. The selected cut lacks the replacement record. Independently establish the committed redaction in the applied log. Check the exact replacement gap outside the generic missing references |
| Evidence, BK-1 | and their missing replacement payloads are listed as `missing_references` | and the correction's missing replacement is listed in `missing_references`. For the redaction: The selected cut lacks the replacement record. Independently establish the committed redaction in the applied log. Check the exact replacement gap outside the generic missing references. After wiping the instance, prove the applied head through a permitted witness or explicitly acknowledge the unproven interval before checking the restored state |
| Amendment 8, U4 | Once with that copy kept, and once with every copy of the replacement destroyed after it is written and before the replay. | At the command boundary keep that cut and log fixed, with the safety archive the only remaining copy of the replacement in one branch and unavailable after publication in the other. Make the safety archive unavailable without establishing its destruction. |
| Amendment 8, U4 | from "Independently derive and compare by identity both unresolved lists," to "contained and open to the owner alone after it (§14.6)." | Independently derive the exact unresolved entries and scopes, generic missing references, protected replacement gap and original result receipt from the fixture's cut and applied log. Both branches record the same replacement as not recovered. Hold purge and verify serving stays closed until the required purge finishes. Check refusal of the original and old derivations. With the unknown witness, verify closure before separate acknowledgement, the owner's permitted read in an unaffected scope afterwards, and continued refusal in the unresolved scope. |
| Evidence, C-14.4-13 | Missing needed record: entry applied, | Missing needed record, except the redaction replacement reference governed by C-14.4-35: entry applied, |

After the row C-14.4-34, add:

> | C-14.4-35 | The first confirmation and its fixed warning follow §14.4 step 1. After replay, the exact still-needed absent replacement is not recovered and outside the generic missing references, except when loss is independently established. Later effective removal leaves no replacement gap. Show a gap only when current entitlement to the replacement and disclosed fields is proved. The result receipt and the unproven-interval warning are checked separately. Witness both labels, separately. With each label require its exact entitled response and the same unauthorized text, fields, counts and status as the view without that gap. For established loss use a separate fixture with evidence that every copy was lost. | W-42, T04, X12, BK-1, U4 | open until the named command cases pass; for U4 also the gate below | added for Amendment 11 |

After the row W-41 (Amendment 9), add:

> | W-42 | §14.4 steps 1 and 3 | The fixed warning, and who sees a gap | **(a) Warning.** Hold archive A₁ after its snapshot, redact note N to R, and finish A₁ with that decision in its log; build A₂ afterwards. Restore A₁, a separate older archive whose own and applied logs contain no redaction, A₁ over a live instance, and A₂. For every run expected to serve, prove the applied log or acknowledge the unproven interval separately where allowed. At the first archive confirmation compare the exact fixed warning and the verified archive identity, cut and creation time. Observe archive lookup and reads used to prepare the offer. The command consults only the selected archive and no live-instance data for the offer. Exercise a changed selection or cut before loading. Show the newly validated offer and require a fresh confirmation before any of the actions gated by the first yes. Withhold confirmation by refusal and by end of input. Check that canonical loading, safety archiving, credential replacement and live changes have not begun. After the whole restore of A₂, R has its exact bytes under the applied controls. A test restore and a base-backup restore show no such confirmation. In the base-backup run, provide a later applied log that proves R's commit; R is its gap. **(b) Gap.** The cut predates R and R₂. Supply each named decision in the applied history. Start with a branch in which N → R is committed and R is still needed. The selected cut holds N and lacks R. Verify that a reachable A₂ holds R's verified record and bytes. Restore the selected cut with the committed redaction in the applied log. Require R absent from the restored records, the exact protected gap for R outside `missing_references`, and no read of A₂ to obtain R's record or text. Hold the required purge of N and show that service stays closed. Release it and verify that N is purged from the live stores before opening, and that N and its old derivations are refused. Check log proof and repair of known records under their own rules. With a committed second redaction, the protected replacement gap contains R₂ alone. With effective deletion of R it is empty. With a schedule whose deadline has yet to arrive it contains R alone. With a void instead of the first redaction it is empty. Derive and compare the exact gap and generic missing references separately. Check established loss and unavailable text for a present record separately from a still-needed absent replacement. **(c) Readers.** For the reader check, independently establish the replacement's scope and applicable restrictions from the selected state and applied log. After scope review where needed, use fresh, otherwise usable sessions. An entitled reader sees the specified sentence. Without established entitlement, compare the same readable view with and without the hidden gap, including the text and structured response. Check that neither names it, counts it or changes status because of it. Witness both labels, separately. With each label require its exact entitled response and the same unauthorized text, fields, counts and status as the view without that gap. For established loss use a separate fixture with evidence that every copy was lost. Mutants: a warning only when the log shows a redaction (a); another archive opened for the warning (a); R taken from A₂ (b); R's replacement gap in `missing_references` (b); every reader refused (c); a count shown without entitlement (c) |

**The gate of U4.** If choice 1 is adopted, donor recovery ceases to be a condition of T04, X12 and U4. SC-P36R-01 still gates U4 at the command. A safety-only start must preserve the pending operation through archive publication and before replay. A serving-instance warning check does not witness that stopped-instance path. If Amendment 17 is later ratified, align the fixtures with its replacement and proof order.

*Kept and shown:* The warning helps the owner decide whether to use the selected file. After replay, a reader who may know of a particular gap can see its outcome. *Ordered:* only with choice 1.

## Change map: draft 7 to draft 8

| Finding | Where |
| --- | --- |
| F-A11-47 | Text 2 step 3; C-14.4-35; W-42 (c) |
| -48 | W-42 (a) |
| -49 | W-42 (b) |
| -50 | "For you": choices 1 and 3, the time and the correction |
| -51 | BK-1, U4 |
| -52 | Limits |

## Limits

- Nothing is built, run or measured. None of my old texts is replaced by the drafts of Amendments 14 and 17 named below.
- The warning is the same for a backup that leaves out nothing. An owner may stop reading it.
- The texts that the other core questions still need are listed in draft 5. Q1 covers deletion, correction and a second redaction during opening. Q4 needs the ratified annex and worker changes. Q5 needs empty and follow-up pages, the bounded reply, equal-work cases, separate write refusal and measured read cost before code acceptance. None takes effect on this vote.
- If choice 1 is ratified and Amendments 14 and 17 are taken up, replace their donor carry-forward with: “Under ratified Amendment 11 choice 1, T04, X12 and U4 use the selected recovery state and applied log. U4 still requires the stopped-instance safety-start witness. The first archive confirmation comes before any later proof or replacement confirmation.”
- What would reopen it: a real restore that missed a cleaned note which no whole file could bring back.

| Where I differ from the reviewer's words | How, and why |
| --- | --- |
| F-A11-50, page, choice 1 | Added: "*The price:* if you go on, a cleaned note can stay out although another backup holds it." Without it the page no longer names the main loss that choice 1 accepts |
| Text 1, question 2 | Mine: "a restore need not search for unverified text" (review 5), joined to the sentence before; "Classify … here, after replay, and not under the general rule on missing records above", which binds the exception to the core's general sentence; the headings. The kept sentence "Never rebuild …" is out, as it would stand twice |
| Text 1, small places | "The same" stands for words that the row above gives. Mine: "a donor is …", "Amendment 11, Q1 …" and "Keep Amendment 11 F-A11-14–17 …" are taken out, because they ask for what is dropped |
| Texts 1 and 2, step 1 | The heading "The first confirmation" is mine |
| Text 2, step 3 | Joined with review 5's words. Its sentences on a later removal, a present record, established loss and the receipt are gone, since the new ones say the same. Mine: "Establish the original's barrier" |
| Amendment 6, T04 | Points to evidence T04, where the words stand; they would stand twice |
| U4 | One sentence of the new expected result stands with the runs that it describes. No word is changed |
| C-14.4-35 | For the warning it points to §14.4 step 1; the words stand there and in the core already |
| W-42 | Mine: the setup, the sentence on A₂ in (a), "R is its gap", the mutants. The sentence on the base-backup run stands with that run. "A₂ stays within reach" in (b) is out: the new words say it |
| Limits, F-A11-52 | "Amendments 14 and 17" for "those proposals" |
| "For you" | Shortened in draft 7: "It is not in use yet" for the sentence on instructions and checks; "Your and the services' sign-in secrets are replaced"; "If you accept a gap" is out, as the sentence before says it. New in draft 8: in choice 3 "No cleaned-note warning comes first" is kept from draft 7, since the new sentences do not say it |

## Lineage

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_11_Draft_7_2026-12-25.md` | `86c02d0bc578a6005c1e1b8f351c16fa99a8414a31b08a54d1d8969b3edf697f` |
| `UPMS_D4_0_85_Amendment_11_Draft_6_2026-12-25.md` (draft 5 names the earlier ones) | `0d75a5bbe474bd36eb21d29ce5275d263cb76d8fa1a38b7d220b1af5e08202cb` |
| `UPMS_D4_0_85_Amendment_11_Draft_5_2026-12-25.md` | `7496fc8f5d3160151a3f43adce127a5d930e3d70927fd6d1137a2c57f28b0805` |
| `UPMS_D4_0_85_Amendment_11_Sol_Review_5_2026-12-25.md` | `fe7d6671676f27c0bb85f5e273a67d59bbdf0115a2d6aa0fbadc7f7f114e8d8c` |
| `UPMS_D4_0_85_Amendment_11_Sol_Review_6_2026-12-25.md` | `7c490ba38e3c0632c340750b31731d45edd54bcec40fe1ef8f930b4cda5c6c47` |
| `UPMS_D4_0_85_Amendment_11_Sol_Review_7_2026-12-25.md` | `db1e605cb223184371193c08d8974cce30c840193639e505fecd5fc66e14bcba` |
| `UPMS_D4_0_85_Amendment_14_Draft_4_2026-12-25.md` (not ratified) | `93792f38e910244ebf6fcbbb3a09f14d4c592875b40426da8e702acc3bdfe78f` |
| `UPMS_D4_0_85_Amendment_17_Draft_2_2026-12-25.md` (not ratified; draft 3 is being written) | `977d612c2b3f2f085a8d5f5615726ec43783c77c8e8363a2bc497ac3b6a4d2a2` |
| `UPMS_Owner_Ratification_Core_6_34_Amendment_1_2026-12-25.md` (D-223) | `6d3df725bc2000679bf87eac571f4515cc4df767bcb6f8b91edcc686779d1de7` |
