# D4 0.85 · Amendment 11, draft 4: a cleaned note that only another backup file holds

25 December 2026 · Written by Claude (AI, Opus 5.6), partly in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified, not reviewed, not built.** An author cannot accept its own text. Drafts 1 to 3 did not pass; this draft needs a new review before you vote.

# For you

One vote. Yes accepts the text, not code. No or blank keeps today's rules.

**The case.** You remove words from a note. UPMS deletes the old note and keeps a cleaned one. Later something breaks and you go back to an older backup file. That file holds only the old note. UPMS blocks it, because its log of removals proves what you removed. But it then reports the cleaned note as missing, even if a newer backup file still holds it.

**The question.** Should going back to a backup also look for the cleaned note in your other backup files, and bring it back?

*Recommended: yes.* The cleaned note returns with the restrictions it had and every later one in the log. If you deleted it since, it stays deleted.

*The price.*

- **Only whole backup files are searched,** and only those that can be reached and opened with a key you supply. A cleaned note that exists only elsewhere, such as on a second machine, is not brought back.
- **It may be gone without UPMS saying so.** UPMS then says "not recovered", never "lost". Your normal backup rotation can meanwhile delete the only file that holds it.
- **You may wait without the memory.** If a cleaned note is not found, UPMS asks you for another file. Until you answer, nothing works, without a time limit. You can go on without the note, or cancel and keep the old state if it still works.
- **Sometimes it does not ask.** If you use a second machine, service should be back within four hours, your answers included. UPMS then searches for at most 30 minutes and opens without the note.
- **Finding the file later means going back again.** Notes saved in between can be lost.
- **A newer file can bring newer removals.** If its log goes further, those deletions and restrictions apply too.
- **Files can tell different histories.** UPMS may then stop until you choose a file, or shut out your agents until you have checked each area.
- **Not covered:** a corrected note whose new text only a newer file holds. It stays "missing", as today.

*Not measured:* how long the search takes (each file is read in full), and how often this happens. The 30 minutes are my estimate.

*Unchanged either way.* Older backup files keep the removed words until they are rotated out. If UPMS cannot prove that its log is complete, deleted content can return; it warns you first.

*No or blank.* The cleaned note is reported as missing even when a backup file holds it. The removed words stay blocked as today. An accepted test that demands the cleaned note stays unmet.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence. Nothing here is needed for the vote. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13 (D-209 to D-212, D-214 to D-216, D-219 to D-222, D-224, D-225) and the core 6.34 with its Amendment 1 (D-223). No file is edited; this text is read with them.

**This text brings the core's questions 2 and 3 into use,** and no other of its five. Until it is ratified, neither is in use.

**"Old" and "New", or a row of a table "Small places":** the old text stands exactly once in the named file, and no accepted amendment replaces it. In a table row `\|` is the character `|`.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§5.2, 14.1, 14.3, 14.4 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | T04, X12, X18, BK-1, C-14.3-4, C-14.4-13; the new rows C-14.4-35, C-14.4-36 and W-42 |
| `UPMS_D4_0_85_Amendment_6_Draft_2_2026-12-24.md` | `530e708b59207f6f44001d493cec6673dc1230376be56546a82ae32af946a12f` | its row T04 |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` | its case U4, two places |

Read with them, unchanged: `UPMS_Core_6_34_Amendment_Draft_6_2026-12-25.md`, `86851467a4a78b4041ce66f913a08dc39c5f903397eaf2332f86c0e52de5d1c4`; `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md`, `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485`, its point 2; `UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md`, `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad`, its Text S, which alone rules what is stored as the result of a request and what a retry gets.

**Scientific record: none material,** because these are rules for recovery; no meaning of D1 or method of D2 changes.

**Why archives are enough.** An archive holds every payload and key version that a row of its snapshot names, or it is not published (§14.5, steps 2 and 3 of its content). So an archive whose snapshot holds the replacement's record also holds its text and its key. Record, text and key are therefore taken together from one archive, and never pieced together from several stores.

## Text 1: the search (D4 §14.4, step 1)

Old:
>    - Every archive restore writes an unresolved-copy entry (§14.5).

New:
>    - Every archive restore writes an unresolved-copy entry (§14.5).
>
>    **The search for cleaned texts** (core §12.4). In each of the three cases this is the last part of the load, which completes only when it has ended. A test restore (§14.5) leaves it out and reports how many texts it would look for.
>    - **Decide first, in isolation.** The restore chooses the log for step 3 from the copies that step 2 names (the *first log*) and makes that step's decisions over the restored state, which serves nothing. A text is *needed* if it is the replacement of a redaction that applies there, the restored state holds no record of it, and no barrier of an applied entry blocks it or its event. A scheduled deletion, due or not, is no barrier until its own barrier commits after §12.6's check; keep the original schedule and any cancellation. If nothing is needed, the search ends here.
>    - **Where it looks.** Only at archives, one at a time: first the one that this restore has written of the live instance; then those that a listing shows at the reachable targets that the chosen log names, newest first, whether or not the inventory holds them; then those that the owner names. They are opened with the kits given to the restore; `upms restore --fault-class` takes kits for this too. The search ends when nothing is needed or no archive is left. An archive that the inventory names and no listing shows, or that cannot be opened or read to its end, is recorded as not checked, with the reason. So is an enabled or retained secondary with its mirror, which this search never opens. None of this is evidence of a loss.
>    - **Which archive may give.** It passes the whole validation of step 1 with a kit of this instance. Its log agrees with the first log at every position that both hold. If the two conflict, the archive gives neither text nor log, whatever its length; its head still counts among the heads found in step 2.
>    - **A longer log.** The log of every archive opened here is a candidate for step 3, even if the archive holds no needed text. If it agrees and reaches further, it becomes the chosen log, and the search begins again from its first point: what was taken or answered before no longer counts. If an archive agrees with the first log but conflicts with a longer one adopted since, neither is taken for the true one: the restore refuses to choose and ends as on "cancel". The way on is a restore from the archive whose history is to count.
>    - **What is taken.** All of it from one archive: the committed record of the replacement, with its event if the restored state lacks that, and its spans, context frame, ancestry, owner, home scope and inherited restriction tags as the redaction's commit made them; its text; and its data key, wrapped anew. The archive's log holds the redaction and its `commit` at the same positions, the record fits both, and the text has the digest of that record (§8.2). If one of these does not fit, or the archive cannot tell the state at that commit from a later change, nothing is taken from it. Every later change comes only from the chosen log, in replay order, and never from the archive. A session that the restored state does not know is stated as unknown.
>    - **A text without its record** is not a copy, even if a key opens it. It is not taken, and no record or right is made up for it. If the restore meets one, it reports "unverified text found" to whoever is entitled to inspect the restore, and to no one else.
>    - **The question.** Only an untimed archive restore asks (step 4). If texts are still needed, it shows for each the identity and scope of its note and the time of the redaction, never any of its words, and each archive with its result. It then asks: *"These cleaned notes were not recovered. Name another backup file and its kit, go on without them, or cancel. Until you answer, the memory service does not run."* A named archive is checked and the question is asked again, as it is after an invalid answer. "Go on" is recorded as the owner's choice and does not state a loss. While the question is open, no opened text and no opened content key is held. Every other restore does not ask: its search ends at the latest 30 min after it began (initial default, not measured), what is unfinished is recorded as not checked, the owner's choice stays blank, and the restore goes on.
>    - **Cancel, or the end of the input.** Publish no replacement and no credentials, and release any usable old instance from the restore hold. Keep the archive that this restore wrote, and its records.
>    - **Keeping the result.** The chosen log with its head, the texts taken, the outcomes and the owner's choice are stored, sealed, in the restored instance and published with it in one atomic step. Step 2 judges this log and no other. After a restart the restore goes on from there, and an unchanged choice does not bring the question back. If a longer agreeing log is found before the instance opens, or a stored text does not open, serving stays closed and the restore is begun anew under the same authorization, with the archive of step 1 still among the sources. Whatever was opened of other archives is removed at the end of the search, or else at the next start of either instance or the next restore.

*Why this order.* §14.7 renames the new credentials when the load completes, before step 2's prompts. As the last part of the load the search ends before any credential changes and before a live instance is replaced.

## Text 2: the replay (D4 §14.4, step 3)

Old:
> A redaction whose replacement is in neither still applies: the original's barrier is established and its payload purged before serving, and the replacement is listed as missing, so removed text never returns and the retained text is stated as lost (D-205 A3).

New:
> A redaction applies whether or not its replacement was found: the original's barrier is established and its payload purged before serving. A replacement taken in step 1 is placed at the redaction's own position, and every later entry acts on it; if its scope cannot be applied safely, that scope is contained as below. A replacement that is not in the restored state and was not taken has the outcome `not_recovered` in the restore record. Unlike other needed records it is not listed in `missing_references`, and its loss is not claimed, since nothing in this slice establishes one. A reader entitled to know of it reads "cleaned text not recovered at restore ⟨id⟩"; any other reader sees no difference. A replacement that a later applied entry redacts or deletes is governed by that entry alone and gets no such notice. If the restored state holds the record and only its text is unavailable, §8.2 applies. The replacement is never rebuilt from the original, so removed text never returns (D-205 A3).

## Text 3: the time and the record (D4 §14.4, step 4)

Old:
> After a credential replacement it adds "credentials replaced at ⟨t⟩; earlier owner and service credentials no longer authenticate" (§14.7).

New:
> After a credential replacement it adds "credentials replaced at ⟨t⟩; earlier owner and service credentials no longer authenticate" (§14.7). If a replacement was not recovered, it adds "⟨n⟩ cleaned notes not recovered", counted for this reader, and the owner can list them with the archives checked and not checked.
>
>    **Recovery time** (core §12.4). An archive restore is *untimed* only if all of these hold: the newest `backup_config` of the chosen log has the online replica disabled, the profile in force names no time target for the incident, and the owner, asked when confirming the archive in step 1, does not say that the replica was in use when service was lost. Every other restore is treated as timed, and in doubt a restore is timed. After the loss of a replica-protected site the target is 4 h, also when an archive is used. It runs from the loss of service to verified minimum service (annex R12, item 1), with discovery, work, every wait and every answer included. The owner states the time of the loss, or it is `unknown`. The restore records `met`, `missed` or `unknown`, and `unknown` is never shown as met; a restore without a target records `none`. A missed target sets aside no other rule: proof or the allowed acknowledgement, containment, the recovery point and minimum service are required as before. An archive that was not checked keeps the service closed only if one of these needs it. A cleaned text found after opening needs a new restore.

Small places:

| Place | Old | New |
| --- | --- | --- |
| D4 §5.2, `restore_record` | `acknowledged_at?`, `missing_references[]`, | `acknowledged_at?`, `missing_references[]`, `replacement_outcomes[]` (replacement identity; `recovered` with its archive, `not_recovered` or `unverified`), `archives_checked[]` (archive or store identity, its result or the reason why it was not checked), `continued_without_at?` (only on the owner's express choice), `service_lost_at` (a time or `unknown`), `minimum_service_at?`, `recovery_target` (`met`, `missed`, `unknown`, `none`), |
| D4 §14.1, `redaction` | where no copy of the replacement survives, §14.4 lists it as missing (D-205 A3) | §14.4 steps 1 and 3 state how it is looked for and what is reported (D-205 A3). This entry holds no digest of the text and proves no copy |
| D4 §14.3, site loss | Canonical RPO ≤ 15 min, log RPO 0, RTO ≤ 4 h | Canonical RPO ≤ 15 min, log RPO 0, RTO ≤ 4 h, measured as §14.4 step 4 states |

## Text 4: the evidence

| Place | Old | New |
| --- | --- | --- |
| Evidence, T04 | Retained spans survive only via the replacement, byte-identical; removed | Retained spans survive only via the replacement, byte-identical; after the restore the replacement has the outcome of D4 §14.4 steps 1 and 3; removed |
| Amendment 6, T04 | a replacement that survives in a copy is kept; one that is lost is listed as missing and not reconstructed | a replacement in the restored state, or in an archive that §14.4 step 1 accepts, is served; any other is reported as `not_recovered`, never as lost, and is not reconstructed |
| Evidence, X12 | its replacement is re-established where a copy of its payload survives, and is otherwise listed as missing since the restore | its replacement is served where an archive that §14.4 step 1 accepts holds it, and is otherwise `not_recovered`; run it once each way, and once with only the text and its key left, which gives `not_recovered` too |
| Amendment 8, U4 | Once with that copy kept, and once with every copy of the replacement destroyed after it is written and before the replay. | Once with that copy kept as the only one that still holds the replacement, and once with every copy of the replacement destroyed after it is written and before the search of §14.4 step 1, where the owner goes on without it. |
| Amendment 8, U4 | The replacement is served where a copy survives and is listed as missing where none does. | The replacement is served from the archive that the restore wrote where that is kept, and is `not_recovered` where none is left. |
| Evidence, BK-1 | and their missing replacement payloads are listed as `missing_references` | the correction's missing replacement payload is listed in `missing_references`, and the redaction's replacement is `not_recovered` |
| Evidence, X18 | no plaintext found; RPO and RTO within §14.2 | no plaintext found; RPO within §14.2; the recovery time runs from the stop of service to verified minimum service, waits included, is within 4 h, and equals the one recorded (D4 §14.4 step 4) |
| Evidence, C-14.3-4 | \| C-14.3-4 \| Site loss: canonical RPO ≤ 15 min, log RPO 0, RTO ≤ 4 h \| X18 \| | \| C-14.3-4 \| Site loss: canonical RPO ≤ 15 min, log RPO 0, RTO ≤ 4 h from the loss of service to verified minimum service, waits included \| X18, W-42 (h) \| |
| Evidence, C-14.4-13 | Missing needed record: entry applied, | Missing needed record, other than a redaction's replacement (C-14.4-35): entry applied, |

After the row C-14.4-34, add:

> | C-14.4-35 | A needed replacement is taken whole from one archive of the same history, against its committed record, and published with the restored instance; otherwise it is `not_recovered`, never claimed as lost; the original is blocked and purged either way | W-42, U4, X12 | covered | added for Amendment 11 |
> | C-14.4-36 | Only an untimed archive restore asks for a further archive and waits; the recovery time includes every wait, and an unknown start is never shown as met | W-42 (c), (h) | covered | added for Amendment 11 |

After the row W-41 (Amendment 9), add:

> | W-42 | §14.4 steps 1, 3 and 4 | A cleaned text that only another archive holds | **Snapshots.** Archive A₁ holds the notes N and P. Later, in a new session, N is redacted to R, and archive A₂ holds R. In A₁, valid in itself, one retained letter of N differs, so that a text rebuilt from N is recognized. Every case starts from its own copy and restores A₁. Record apart from each other which archives are opened and which texts are taken. **(a) Live instance there,** the archive that the restore writes being the only one with R → R is served, and no question is asked. Again with the recovery key replaced after A₁ → the question with the reason "kit"; with the new kit, R is served. Again with N written after A₁ → R is served, its session unknown. **(b) What is needed,** each alone: R redacted to R₂; R deleted; its event deleted; R's deletion scheduled for later; due, with the requester's right unchanged; due, with it withdrawn, so that §12.6 cancels; cancelled in the log; a void redaction of N → taken are R₂; nothing; nothing; R; R; R; R; nothing. The clock crosses the due time during the load in one run. The controller alone decides the due ones after opening: the first is deleted, the second is cancelled with `preview_changed` and R stays. No notice names R where R₂ is served. **(c) Machine lost, untimed.** A₂ stands at a known target and not in the inventory → found, and R is served to the owner after the acknowledgement. In runs of their own A₂ is: under another kit; with a flipped byte; unreachable; of another instance; of a conflicting history, once shorter, once equally long, once longer → each refused with its reason, and nothing is called lost. Then name a good archive → served. Then "go on" → opens with R `not_recovered` and the choice recorded. Over a live instance, cancel and, separately, end the input → the old instance starts and serves as before, its credentials work, nothing was published, and the archive written stays listed. **(d) Binding.** A₂ in which R's text opens and does not have the digest of R's record; one whose record names another original → nothing taken. R's language corrected, a restriction tag set and a grant given after the redaction → each takes effect at its own place in the log and is not copied from A₂. Only R's text and key left, without a record → not taken; the operator reads "unverified text found", an agent and a reader without the right see nothing. **(e) Longer log.** R and a second text S are needed, and A₂ gives R: show that R is stored. Then name A₃, whose log agrees, reaches further, deletes R and holds S → the chosen head is A₃'s, R is dropped and has its tombstone, S is served. Again with an A₃ that holds neither text → its log is chosen all the same. If A₃ alone holds the later head → closed as unproven until the acknowledgement, then the owner alone reads. Two archives that agree with A₁ and conflict with each other → refused, nothing published. **(f) Interruption.** Kill before the publication and start the old instance alone → unchanged, and nothing opened is left. Kill after it, during the replay, and before the purge → the restore goes on without the question. A longer log appears during the proof; a stored text is damaged → nothing served, and a new restore under the same authorization serves R. **(g) Corruption restore from a base backup, replica in use,** R only in A₂: with the kit → served; without → no question, R `not_recovered`, the mirror and standby recorded as not checked. **(h) Time.** After the loss of a replica-protected site restore from A₁, with A₂ at a target that hangs → no question; the search ends by its limit, the owner's choice is blank, and service opens. Measure the whole path from the stop of service to verified minimum service. Give the answer that the proof needs late, not at all, and invalid; past four hours on a test clock → `missed`, and still closed until the proof or acknowledgement. Unknown start → `unknown`. The untimed restore of (c), left unanswered for longer than four hours → still waiting, target `none`. **(i) Test restore** → no search, the number is reported. **In every case that opens** a read of N before its purge is refused, no byte of N is in a live store before the first answer, P is served, and the outcomes equal those derived independently from the log and the archives. Where R is served, its bytes equal those of the giving archive, and only those who may read R get it. Mutants, each failing its own case: always `not_recovered` (a); rebuilt from N (a); an archive opened before the need is known (b); a due schedule taken as a deletion (b); an unreadable archive taken as a loss (c); a conflicting log accepted because it is longer (c); a grant copied (d); the key taken as proof (d); a text kept that the longer log deletes (e); the question repeated (f); waiting in a timed restore (h); the time counted from the start of the restore (h) |

*Kept and shown:* the outcome of each cleaned text, the archives checked and not checked, the time without service. *For* the owner: "What is gone, what is only not found, and how long was I without the memory?" *Ordered:* only with a yes to this vote.

## Where the core's questions 2 and 3 come into use

| Place that D-223 or its amendment names | Here |
| --- | --- |
| **Question 2:** D4 §14.4 | Texts 1 and 2 |
| D4 §14.1, the entry of a redaction | Small place of Text 3 |
| D4 §5.2, `restore_record` | Small place of Text 3 |
| T04 as Amendment 6 words it; T04 of the evidence | Text 4 |
| X12 and U4 together | Text 4; both now ask for the outcome of §14.4 |
| Cases: the safety archive as the only source; an unchecked copy; purge before service; a newer log with more restrictions; a pair that does not fit | U4 and W-42 (a); (c); every case; (e); (d) |
| Case: a pair from two copies | Not brought into use: no text is pieced together. The core allows such a pair; it does not say that every store must be searched for one |
| **Question 3:** D4 §§5.2, 14.3, 14.4 | Text 3; the question in Text 1 |
| D4 §§14.5, 14.6 | Read, no change needed: §14.5's listing and test restore are used as they are, and §14.6 begins only after the acknowledgement |
| X18, C-14.3-4 | Text 4 |
| T156, T176 (BK-3) | No word changes: their order of service and their acknowledgement stay. The late, missing and invalid answers, the unchecked copy and the newer log found late are in W-42 (c), (e), (f), (h) |

**What remains for the core's other questions** (named, not written; not in use):

| Question | Texts that must still follow |
| --- | --- |
| 1. A cleaned text saved before it can be read | D4 §§5.1, 5.2, 5.4, 10.4, 10.5, 12.5, 12.6, 13.2, 14.4, 14.5, 16, 18, 20; T04, T112, V-12, U4, I-5. Text 1 here then also has to say that a replacement which waits to open in the giving archive is taken as waiting |
| 4. The check of the 60 s before each use | Annex R11, item 1; Amendment 4's rule for the end of a worker; D4 §§3.2, 5.4, 9.6, 13.2, 14, 15, 16 and R-14; the profile's rules for the computer; S-7, ENC-1, T180. The keys used by Text 1 then fall under it |
| 5. What a hidden record may change | Amendment 10, §§11.1 and 12.2, and W-47; D4 §§11.1 to 11.3 and 12.1; T46, T56, OVL-1, C-11.3-1 and -2 |

## The read-through

I read §§5.2 (`restore_record`, `unresolved_copy`), 8.2, 12.5, 12.6, 14.1 to 14.7, 15 and 20, and T04, T13, T156, X12, X18, U4, BK-1 and BK-3 as they stand with Amendments 4, 6, 8, 9 and 13 and this one.

- **§8.2 and `repair-payloads`** are unchanged. A record in the restored state whose text is unavailable is not *needed* here; the owner repairs it as before. This keeps F-A11-17's first case out: one record, one digest.
- **Amendment 4, point 2:** the log is checked again before use, and the question about the live writer's log stays as it is, after the search.
- **Amendment 9, A8:** a scope with an entry left unresolved stays closed. A redaction without a decision is such an entry; its replacement is not needed here.
- **Amendment 13, Text S:** a retry of the old `redact` request follows it. This text stores no result of a request and changes none.
- **T13 (e)** removes a correction's replacement. It stays in `missing_references`.
- **SC-P36R-01** (Amendment 14): the start that writes the archive of the live instance may decide open entries. This text neither settles nor uses that. U4 can pass as a whole only when both are settled.

## Left out on purpose, and the price

| Left out | Price |
| --- | --- |
| Second machine, standby and mirror as sources | Without an archive that holds the text it stays `not_recovered`, although that machine may hold it |
| Record, text and key from different stores | The same, where no single archive holds all three |
| Any statement that a text is lost for good | A text that is really gone stays `not_recovered` |
| Corrections whose new text only a later archive holds | `missing since restore`, as today |
| Bringing a single text in after opening | Needs a new restore; work since then can be lost |

## Limits: what is not proved

- Nothing is built, run or measured. The 30 min are an estimate without data. Every archive opened is decrypted and checked in full, and disk room for one more archive is needed while it is open.
- The core asks for "bounded checks of known eligible sources" and leaves the list to D4. That archives alone meet this is my reading. The reviewer should test it.
- An archive with a damaged part fails as a whole, even if the text in it is intact.
- Conflicting histories arise in ordinary use: after an unproven restore the old archives go on where the new log does not. Such an old archive, if the search opens it and its head is higher, also withholds the proof in step 2, so the restore opens only as unproven, for the owner alone at first. With a live instance the archive just written is asked first and normally ends the search before that. How often either happens is not known.
- **Codex's words** are in "keep the original schedule and any cancellation", in "Cancel, or the end of the input", and in parts of "Where it looks", "What is taken" and W-42 (b), (e), (h). This limits its independence there. The rest is mine.
- What would reopen it: a real restore in which only a second machine held the text; a search that needs more than 30 min in a timed restore; an accepted rule for bringing in a single text later.

## Change map: draft 3 to draft 4

| Finding | Where | How |
| --- | --- | --- |
| F-A11-14 | Text 1, "Decide first"; W-42 (b) | Taken: only a committed barrier excludes a text |
| F-A11-15 | Text 1, "A longer log", "Keeping the result"; W-42 (e), (f) | Taken: every opened archive's log counts, with or without the text. A newer head found late: the restore is begun anew, which is smaller than choosing again inside it |
| F-A11-16 | Text 1, "Where it looks", "Cancel"; Text 2 | Unlisted archives at known targets are found by listing. Combinations are left out; instead no loss is ever claimed. The words on "cancel" are taken |
| F-A11-17 | Text 1, "What is taken"; Text 2 | Taken for a record from an archive. The case with a record in the cut stays under §8.2 |
| F-A11-18 | Text 1, "A text without its record"; Text 2 | Settled by the core, question 2 |
| F-A11-19 | Text 1, "The question"; Text 3; "For you" | Settled by the core, question 3. Option 2 of draft 3 is gone |
| F-A11-20 | Text 4 | Taken; the case of draft 3's (i) falls away with §8.2 |
| F-A11-01 to -13 | Texts 1 and 2 | As in draft 3. Of F-A11-08 the secondary and the mirror are given up, with the price above |
| F-B11-05 | Texts 1, 2 and 4 | Answered in the text; the code is not built |

## Lineage

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_11_Notes_2026-12-25.md` | `6626883768c079a910604396263ef4c75104bf1cbdedaf4f8ed763d69dd2f987` |
| `UPMS_D4_0_85_Amendment_11_Draft_1_2026-12-25.md` | `130e72cb167cce14e05008ba66dd1d7a090647d9a8bccb819d72710fdca85891` |
| `UPMS_D4_0_85_Amendment_11_Sol_Review_2026-12-25.md` | `e57b4f37182dbfe040189de3965318920ff8f4b89b34c914fcd06a2f9ec00c49` |
| `UPMS_D4_0_85_Amendment_11_Draft_2_2026-12-25.md` | `e5a078ca56fbd01c7a43ceb67bdc7abe4a50b4df40751e558e8a3f19d086029d` |
| `UPMS_D4_0_85_Amendment_11_Sol_Review_2_2026-12-25.md` | `96953b57be34c44297f39347782e48711f1dfa4d8570958ad9a6bef0c46d8c12` |
| `UPMS_D4_0_85_Amendment_11_Draft_3_2026-12-25.md` | `2be2f9fbae2265db8884b88a3c002d4abeb7a459a85a105108b0e1c7aff2a799` |
| `UPMS_D4_0_85_Amendment_11_Sol_Review_3_2026-12-25.md` | `89002f9f531db1bdf5e8b047fe6daf647caeab0038c39422b3296e7fc05025d0` |
| `UPMS_Owner_Ratification_Core_6_34_Amendment_1_2026-12-25.md` (D-223) | `6d3df725bc2000679bf87eac571f4515cc4df767bcb6f8b91edcc686779d1de7` |
| `UPMS_Owner_Ratification_D4_0_85_Amendment_13_2026-12-25.md` (D-225) | `7727928c6a890931cb8b13a1dfa5d6361ae5593c8eaa7ad2aa69e2bb22016ef5` |
