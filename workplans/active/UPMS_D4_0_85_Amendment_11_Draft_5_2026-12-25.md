# Core 6.34 and D4 0.85 · Amendment 11, draft 5: tell the owner, fetch nothing

25 December 2026 · Written by Claude (AI, Opus 5.6), partly in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified, not reviewed, not built.** An author cannot accept its own text. Drafts 1 to 4 did not pass. This draft takes another way and needs a new review before you vote.

# For you

One vote: choose 1, 2 or 3. Blank counts as 3.

**The case.** You remove words from a note, and UPMS keeps a cleaned note. Later you go back to an older backup file. It holds only the old note, which UPMS blocks, so you have neither. A newer backup file may still hold the cleaned note.

This morning you decided that recovery must fetch it. Four drafts failed to make that safe. **Choice 1 takes that part of your decision back.**

**1. Tell me, fetch nothing (recommended).** Before anything is replaced, UPMS tells you how many cleaned notes the chosen file is too old to hold, and which newer files it knows. You go on, or start again with one of those. A file is always restored whole.

*The price.* If you go on, the cleaned notes stay out, even if your safety copy holds them. UPMS says "not recovered", even if they are gone for good. A newer file can bring back the damage you want to escape. UPMS has not checked the files it names: one may be broken or need another key. Its count and list can be incomplete; after the loss of the computer it may show nothing. Backup rotation can delete the last file with the note. Changing files later loses the work done since. The accepted test changes.

**2. Keep this morning's decision and build the full search.** The note could return without your choosing.

*The price.* The last review left ten open demands, such as proof of a shared history, proof of who may read each note, and a safe switch of passwords. That means more drafts, code and tests, in an unknown amount. Until then choice 3 applies. Even then a note without its proof stays out, and you may wait longer without the memory.

**3. Neither.** Today's rules stay; this morning's stays unused. UPMS calls the note "missing" and does not tell you that a newer file may hold it. The accepted test stays unmet.

**With every choice:** the log of removals keeps removed words blocked. If UPMS cannot prove that log complete, they can return; it warns you first. Older files keep them until rotation. Going back to a file loses newer work and replaces the passwords. Corrected notes are not covered.

How often this happens is not measured. Choices 1 and 2 still need code.

# The texts, for the reviewer

SSDP 7.2.1 · D3, then D4 and evidence. Nothing here is needed for the vote. The texts are those of choice 1. The base is the core 6.34 with its Amendment 1 (D-223), and D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13. No file is edited.

**SERIOUS CHALLENGE, open until the owner decides (F-A11-21 to -25, F-B11-05).** Question 2 of D-223 demands that a restore recovers a verified replacement from another copy. That needs its own proof of history, of the record at its commit and of the cutover. Four drafts did not give it. Text 1 changes that D3 rule; Texts 2 and 3 follow from it and hold only with it.

**"Old" and "New", or a row of a table:** the old text stands exactly once in the named file, and no accepted amendment replaces it.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_Core_6_34_Amendment_Draft_6_2026-12-25.md` | `86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4` | its new text for §12.4 (questions 2 and 3) and §12.5 (question 1); its list of what must follow |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§5.2, 14.1, 14.4 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | T04, X12, BK-1, C-14.4-13; new rows C-14.4-35 and W-42 |
| `UPMS_D4_0_85_Amendment_6_Draft_2_2026-12-24.md` | `530e708b59207f6f44001d493cec6673dc1230376be56546a82ae32af946a12f` | its row T04 |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` | its case U4 |

**Scientific record: none material:** rules for recovery; no meaning of D1 or method of D2 changes.

## Text 1: the core (D3)

Old (question 2, new text of §12.4):
> - **A surviving copy of a redaction's replacement** is what this rule accepts. Make bounded checks of known eligible sources, including any safety archive made for this restore, and recover the exact committed replacement before service whenever a verified copy is found. Record unchecked sources, and keep service closed if a missing check prevents required proof, containment, the promised recovery point or minimum service. Use the committed record at its replay position, or verify its exact binding to that position and history from a donor. Accept separate bytes and a usable key only when they verify against that binding. A donor does not move the restore cut or supply later rights or state.

New:
> - **A redaction's replacement.** Before a restore from an archive loads or replaces anything, tell the owner how many replacements the selected archive is too old to hold, and which newer archives are known. The owner may restore such an archive instead, whole. A restore takes no single record, text or key from another copy. A replacement that the restored state does not hold is reported as "not recovered", even where another copy may hold it. Required proof, containment, the promised recovery point and minimum service govern opening as before.

| Place | Old | New |
| --- | --- | --- |
| Question 2, §12.4 | **A payload without such a binding** is not a surviving copy | **A payload without its committed record** is not the replacement |
| Question 3, §12.4 | Check known eligible sources, record any that could not be checked, and recover any verified copy needed for the selected history before service. | A redaction's replacement that the selected archive cannot hold is handled by the rule on it above. |
| Question 1, §12.5 | A donor is another copy from which a restore takes single records. An eligible donor supplies only state proved for the restored revision. | A restore takes no single record from another copy. |
| "What must follow", row 2 | the new outcomes, the safety archive as the only source, purge before service (F-D3-50) | the new outcomes, the notice before the restore, purge before service (F-D3-50) |

The rest of question 2 stays: the replay in order, the purge before service, the separate labels, no rebuilding from the original, and the core's T04 "whose recovery outcome is reported under §12.4". The cases for a donor that question 2 names fall away. **With this vote question 2, so changed, comes into use.** Questions 1, 3, 4 and 5 do not.

## Text 2: D4

Old (§14.4, step 1):
> The archive's cut and creation time are shown before the owner confirms.

New:
> The archive's cut and creation time are shown before the owner confirms. The same confirmation shows, before anything is loaded or replaced, **the cleaned notes that this archive cannot hold** (core §12.4):
>      - *How many.* From the archive's log, and any surviving local log that can be read and authenticated then, count the redactions whose `commit` names a canonical position after the archive's cut. Leave out those whose replacement a later committed entry redacts or deletes. Say that the number is what the log known now shows. Name no note. If there are none, show nothing of this.
>      - *Where else.* List the archives whose recorded cut is at or after such a position, with target, time and how many of these replacements each is new enough to hold. They come from the `archive_copy` entries of those logs, without copies recorded as gone, and from a listing of the targets named there. One known only by its name in a listing is shown with the time in that name and "cut not known". A target that gives no listing within 30 s (initial default) is shown as not reached. No listed archive is opened. The list is a hint and says so: it does not show that an archive is whole, opens with the owner's kit or has the same history.
>      - *A live instance.* Say that the archive written of it first (below) is meant to hold them too, and that restoring that one brings back the live state with whatever is wrong with it.
>      - *The choice.* The owner confirms the archive shown, or does not. Without a confirmation, the end of the input included, nothing is loaded, replaced or renamed. To use another archive the owner starts the restore with that one, under every rule of this section. This adds no further question and no wait. Here only log entries, names, cuts and times are read; no text and no content key is opened. A test restore, and a restore from anything but an archive, shows none of this.

Old (§14.4, step 3):
> A redaction whose replacement is in neither still applies: the original's barrier is established and its payload purged before serving, and the replacement is listed as missing, so removed text never returns and the retained text is stated as lost (D-205 A3).

New:
> A redaction whose replacement is in neither still applies: the original's barrier is established and its payload purged on the restored live surfaces before serving. The replacement is taken from no other copy and never rebuilt from the original. It is classified after the replay as `not_recovered`, outside `missing_references` and in place of the notice above, and not as lost, since the restore establishes no loss. If a later applied entry redacts or deletes it, that entry governs and there is no such report. A record in the restored state whose text is unavailable follows §8.2. A reader entitled to know of the entry reads "cleaned text not recovered at restore ⟨id⟩". Where entitlement to its identity, scope, time or count cannot be established, only the operator of the restore gets a general notice of a gap. The result of the original request follows §6.2. So removed text does not return by what the applied log holds (D-205 A3).

| Place | Old | New |
| --- | --- | --- |
| D4 §14.4, step 4 | After a credential replacement it adds | If replacements are `not_recovered`, it adds "⟨n⟩ cleaned notes not recovered", counted for this reader. After a credential replacement it adds |
| D4 §5.2, `restore_record` | `acknowledged_at?`, `missing_references[]`, | `acknowledged_at?`, `missing_references[]`, `replacements_not_recovered[]` (identities only), |
| D4 §14.1, `redaction` | where no copy of the replacement survives, §14.4 lists it as missing (D-205 A3) | a replacement that the restored state does not hold is reported as §14.4 step 3 states (D-205 A3) |

## Text 3: the evidence

| Place | Old | New |
| --- | --- | --- |
| Evidence, T04 | Retained spans survive only via the replacement, byte-identical; removed | Retained spans survive only via the replacement, byte-identical; a replacement that the old backup does not hold is `not_recovered` (D4 §14.4); removed |
| Amendment 6, T04 | a replacement that survives in a copy is kept; one that is lost is listed as missing and not reconstructed | a replacement that the restored state holds is kept; any other is `not_recovered`, never called lost, taken from no other copy and not reconstructed |
| Evidence, X12 | its replacement is re-established where a copy of its payload survives, and is otherwise listed as missing since the restore | its replacement, which the cut lacks, is `not_recovered`, and is neither called lost nor listed in `missing_references` |
| Amendment 8, U4 | The replacement is served where a copy survives and is listed as missing where none does. | The replacement is `not_recovered` in both runs, and nothing is taken from the archive that the restore wrote. |
| Evidence, BK-1 | and their missing replacement payloads are listed as `missing_references` | the correction's missing replacement is listed in `missing_references`, and the redaction's is `not_recovered` |
| Evidence, C-14.4-13 | Missing needed record: entry applied, | Missing needed record, other than a redaction's replacement (C-14.4-35): entry applied, |

After the row C-14.4-34, add:

> | C-14.4-35 | Before an archive restore loads anything, the confirmation shows how many cleaned notes the archive is too old to hold and which newer archives are known; a replacement that the restored state lacks is `not_recovered`, and the original is blocked and purged | W-42, U4, X12 | open until these cases run through the command | added for Amendment 11 |

After the row W-41 (Amendment 9), add:

> | W-42 | §14.4 steps 1, 3 and 4 | Cleaned notes that the chosen archive is too old to hold | **Setup.** Ordinary archives of one history: A₁ holds the notes N and P in scopes of their own; N is then redacted to R; A₂ holds R. Derive expected numbers and lists from log and archives, apart from the program. **(a) Machine lost;** A₁'s log reaches past the redaction → the confirmation shows one cleaned note, and A₂ with its time and "1 of 1"; until then no payload and no content key was opened. Confirm and acknowledge → R is `not_recovered`, the restore line counts it, the owner reads P. **(b) Not confirmed,** and separately the end of the input → nothing loaded. Then restore A₂ → no notice, R is read with its exact bytes. **(c) Over a live instance,** its log proven: the notice, with the sentence on the archive to be written. Confirm → R is `not_recovered`, though that archive holds it; restored whole afterwards, it serves R. On a copy, do not confirm → the live instance serves with its old credentials. **(d) The number,** each alone: R redacted to R₂; R deleted; a void redaction; an undecided one; R's deletion only scheduled → 1, 0, 0, 0, 1, and after the restore no report names R where R₂ or a deletion governs. **(e) The list.** A₂ only in a listing; recorded as gone; its target hanging; A₂ damaged → "cut not known"; not shown; "not reached" within the limit, and the confirmation still comes; shown, and refused by its own restore. A log that ends before the redaction → no notice, restore unproven. **(f) Who sees it.** With valid sessions, a reader entitled to N's entry reads the sentence; one without the right sees no difference and no count. **(g) A base backup** from before the redaction → no notice, R `not_recovered`. **Wherever the redaction is applied** hold the purge: nothing is served. After opening, N's revision and its old derived forms are refused and gone from the restored live stores. Mutants: R fetched from another archive (c); rebuilt from N (a); listed in `missing_references` (a); a scheduled deletion counted as done (d); a hanging target blocking the confirmation (e); a count shown without the right (f) |

*Kept and shown:* the notice, the list, and which cleaned notes were not recovered. *For* the owner: "Do I want this file or a newer one? What is not back?" *Ordered:* only with choice 1.

## What review 4 found, and what became of it

| Finding | Result |
| --- | --- |
| F-A11-21 | Text 1 changes the core's rule itself, by the owner's vote |
| -22 (SC-P36R-01) | In Amendment 14 (draft 1, not ratified). U4 stays open until it is settled |
| -23 | Falls away: no log and no text comes from another archive; step 2 is unchanged |
| -24 | Falls away: the notice belongs to the confirmation before the load and before §14.7 |
| -25 | Falls away: nothing is taken, so nothing has to be bound |
| -26 | Taken for outcomes, entitlement and Text S. The diagnostic for a text without a record falls away: nothing looks for one |
| -27 | Falls away: no new question, wait or time budget. Question 3 stays out of use |
| -28, -29 | Taken for W-42, BK-1, X12, U4 and an open C-14.4-35. X18, C-14.3-4, T156 and BK-3 stay as they are |
| -30, -31 | "For you"; the paragraph below |
| -01 to -20 | Fall away with the import, except the labels (-18) and the safety archive, now named to the owner (-08, -16) |

**What remains for the other core questions** (none in use). 1: its texts of F-D3-54, with the failed-fence retry and the hidden, withdrawn and deleted cases during opening. 3: D4 §§5.2, 14.3 to 14.6, X18, C-14.3-4, T156, T176. 4: annex R11, item 1, Amendment 4's rule for a worker's end, the two clearance checks, the deadline after the commit. 5: Amendment 10, §§11.1 and 12.2, W-47, the page and equal-work cases, the separate write refusal.

## The read-through

- **Positions.** The `commit` entry names a canonical position (§14.1), and the cut is one too (§14.5). The number compares these two and no log position. The report after the replay comes from the restored state, not from this number.
- **Amendment 14, draft 1,** changes other sentences of step 3 and another part of C-14.4-13. Its W-61 speaks of U4's "independent donor" and its W-68 of a "surviving sole replacement". With choice 1 neither can mean another archive; Amendment 14 has to say so.
- §14.4's `--reissue`, and T13 (e), a correction, are unchanged.

## Limits

- Nothing is built, run or measured. The 30 s are an estimate.
- After an unproven restore, archives of the abandoned history can appear in the list with fitting positions. The notice says that the history is not checked; choosing one goes through every check of a restore.
- The notice needs a log that reaches past the redaction. After the loss of a machine that is often not so: then nothing is shown, and the removed words can return after the acknowledgement (§14.4).
- **Codex's words** are in parts of Text 2, step 3, and of W-42, which limits its independence there.
- What would reopen it: a real restore in which going back whole to a newer file was impossible and a cleaned note was missed.

## Change map and lineage

From draft 4 the search, the import, the question and the time rules are gone. New: Text 1, the notice in the confirmation, the three choices.

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_11_Draft_4_2026-12-25.md` (names the earlier ones) | `5a9638877a7dc2ab717cd1b51ce31cc63d414d553c8245839acd5119595e296b` |
| `UPMS_D4_0_85_Amendment_11_Sol_Review_4_2026-12-25.md` | `fd7cd5e67f20ee78b56bf7aa4774e9ac75ca5153a8e53bd2958568178a8149fb` |
| `UPMS_D4_0_85_Amendment_14_Draft_1_2026-12-25.md` (not ratified) | `52a06ccc58667af40dade9d5471f816b5ec381169ec7fa936cf8d19505433fba` |
| `UPMS_Owner_Ratification_Core_6_34_Amendment_1_2026-12-25.md` (D-223) | `6d3df725bc2000679bf87eac571f4515cc4df767bcb6f8b91edcc686779d1de7` |
