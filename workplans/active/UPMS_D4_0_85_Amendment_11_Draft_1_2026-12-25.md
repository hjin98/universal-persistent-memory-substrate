# D4 0.85 · Amendment 11, draft 1: a cleaned text that only another copy holds

25 December 2026 · SSDP 7.2.1 · D4 and evidence · Written by Claude (AI, Opus 5.6) · **PROPOSED, not ratified, not reviewed, not built.** It needs an outside review, the owner's answer to the question below, and the owner's ratification.

**The case.** You remove words from a note. The old text goes and a cleaned one takes its place. Later you restore an older backup. The log proves the removal, but the cleaned text is only in a newer copy. Core T04, X12 and U4 of Amendment 8 demand that such a copy is used. D4 §14.4 step 3 looks only in the restored state and the log, and the program always lists the note as missing. **U4 stays unmet until this is built.**

**The idea.** The instance that is being replaced still runs when the restore begins, and it has the cleaned text open. It hands the text over directly, so in the usual case no second recovery key is needed. Other archives are read only if you name them. Everything is settled before the old instance is replaced.

**Changes:**

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§5.2, 14.1, 14.4, 18, 20 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | X12; new rows C-14.4-35 and W-42 |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` | its case U4 |

Read, not changed: core 6.34 (`UPMS_Architecture_Manual_Review_Candidate_6_34.md`, `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6`), §§12.4, 12.5, 12.7, T04. The two specifications are in force by D-209, with Amendments 1 to 6 and 8 to 10 (Amendment 9 by D-220, Amendment 10 by D-221). No file is edited; this text is read with them. "Old" is the exact text, found once in the named file. Amendments 9 and 10 change none of the texts quoted as "Old"; their change in §20 is in the same paragraph as B6 but at another place, and both hold.

## Question for the owner

**Q1. A newer archive holds the cleaned text, but its key is not at hand. What should the restore do?** This arises only when the old instance cannot hand the text over, for example after the machine is lost.

| Option | What it means for your data |
| --- | --- |
| **1. Wait (recommended; the text below)** | The restore names the archives that hold the text and stops before it replaces or opens anything. You bring the key, or you say that the archive can never be read again, or you end the restore. Nothing is given up without your word. The price: no memory service until you have decided. If you say "never" by mistake, the note is listed as missing, and the text is only in that archive for as long as it is kept |
| **2. Open now, fetch later** | The service opens at once and shows the note as unavailable for now. A second command brings the text in when you have the key. The price: more code and tests, and an exception to the rule that a later repair adds no records (§8.2 step 7, Q4-3) |

I recommend 1. It is much smaller, and the case should be rare. Option 2 can be added later without undoing anything. The parents leave this open: core T04 only forbids calling a text missing while a copy of it survives.

## Changes of D4

**B1. Where the text is looked for (§14.4, a new step before step 3).**

Old:
> 3. **Decide in order over a replay state, then apply** (core §12.4: apply the log before serving).

New:
> 2a. **Read the cleaned texts that only another copy holds** (core T04). This is done before the restored instance takes the place of another or first opens. A test restore skips it and says so.
>    - **What is sought.** The replacement of every `redaction` that is committed in the log chosen in step 2, by its `commit` decision or by a committed row at the cut, if the restored state lacks its record and no later committed entry of that log redacts it or deletes it or its event.
>    - **Which copies.** First, the instance that the restore replaces, whenever it can still be opened. Where step 1 writes its archive, this comes after that archive is verified. It hands over every such replacement that it could still serve, and nothing else. Second, every archive that the owner names besides the selected one, each with its own kit. A copy is one that holds the record, its data key and its payload; an encrypted payload whose key is lost is no copy.
>    - **Keys.** The hand-over needs no kit. It is sealed to a key pair made for this one transfer, whose private half exists only in the memory of `upms restore`. The recovery private key of a named archive is held in memory only while that archive is read. Neither is stored or logged. Everything decrypted from a named archive, and the hand-over, is removed before step 3, or by the next restore after an interruption.
>    - **Checks of a named archive.** In this order: its kit names the instance of the selected archive, the outer signature, the decryption, the identities and the digest of every part, as in step 1. It is read alone. Nothing of it is installed, no credential is replaced and no archive is written. A kit that does not fit and a target that cannot be reached are reported as that, never as damage, and leave the archive undecided.
>    - **History.** The log of a named archive takes part in step 2 as the archive's log does. It cannot prove the latest position, and a head beyond the surviving log's withholds the proof. An archive whose log contradicts the chosen one is of another history: it is not used, supplies no entry and does not refuse the restore, but its authenticated head still counts. A replacement is taken only from a copy whose log holds the redaction and its commit at the same positions as the chosen log.
>    - **Checks of a replacement.** Its payload has the recorded digest and opens with its key, its identity is the one that the log entry names, and its offset map leaves out exactly the byte ranges of that entry. A copy that fails a check is named as damaged and not used; the others are still read. If two copies pass with different digests, the restore stops.
>    - **What is taken.** The retained bytes and the offset map. Everything else is made from the original's record in the replay state, as §12.5 makes it. If the replay state lacks the original too, the replacement's own record, spans, context frame and ancestry edges come from the copy. A session that only the copy knows comes as its identity, ended and without a grant. No other permission, grant, configuration, credential, decision, tag or index is taken. The bytes get a new data key under the restored scope key. They are never made from the original.
>    - **Binding.** For each replacement the restore stores, sealed in the restored instance, the text, the log position, the identity, the source (the replaced instance, or the archive's identity), its instance and cut, and the verified digest. The replay uses this alone. After a restart it is the same, and no copy is read again.
>    - **If a text is still not found.** The restore names every copy that may hold it and is undecided, that is, not yet shown to lack it, to be damaged or to be of another history: each archive that the chosen log lists as verified, by an entry after the redaction's commit; the archive that step 1 wrote; the replaced instance, if it did not open; the standby, if the log came from the replica (it is read by promoting it, step 1). For each, the owner names it with its kit, or states that it can never be read again, or ends the restore. No answer ends it. An ended restore has replaced and opened nothing. A statement is recorded with the restore, and a later restore that finds it in its log does not ask for that copy again; the owner may still name it. Only when no such copy is left does step 3 list the text as missing.
> 3. **Decide in order over a replay state, then apply** (core §12.4: apply the log before serving).

*Why:* core T04 lets a text be called missing only where no copy survives. The replaced instance is the newest copy, and its own keys open it, so a changed recovery key does not matter. The outer signature covers the whole encrypted archive. Checked first, it tells a wrong key from damage. Archives are listed by their place in the log, because commit positions (the cut) start again from the old cut after a restore, and log positions do not.

**B2. Order against blocking, purge and later entries (§14.4 step 3).**

Old:
> A redaction whose replacement is in neither still applies: the original's barrier is established and its payload purged before serving, and the replacement is listed as missing, so removed text never returns and the retained text is stated as lost (D-205 A3).

New:
> A redaction whose replacement is in neither still applies: the original's barrier is established and its payload purged before serving. A replacement bound in step 2a is placed in the replay state together with that barrier, at the redaction's own position, and is not listed as missing. Every later entry then acts on it as on any record, so a later deletion or redaction wins. It is served only after the whole log is processed and the purges are done, and only to whom §§7 and 14.6 allow. A scope with an unresolved entry stays closed, to the owner too (§14.6 as Amendment 9 writes it), and with the online replica enabled nothing is served before the new secondary is ready (`replica_unavailable`, §18). If the bound text does not open, the instance stays closed. Any other replacement that is in neither is listed as missing and never rebuilt from the original, so removed text never returns and the retained text is stated as lost (D-205 A3).

*Why:* the replay state serves nobody, so its own order settles which entry wins. No second rule is needed. After an unproven restore nothing changes: closed until the acknowledgement, then the owner alone.

**B3. The restore record (§5.2).**

Old:
> `missing_references[]`, `unresolved_entries[]`

New:
> `missing_references[]` (for a replacement sought in §14.4 step 2a, with the copies that the owner stated can never be read again), `unresolved_entries[]`

**B4. The log entry of a restore (§14.1).** The program already writes the missing references there.

Old:
> the positions of the operation entries it left unresolved, and `credentials_replaced` when §14.7 ran

New:
> the positions of the operation entries it left unresolved, its `missing_references`, `recovered_references` (each replacement placed by §14.4 step 2a, with the identity and the cut of its source), and `credentials_replaced` when §14.7 ran

**B5. Errors (§18).**

Old:
> | `archive_signature_invalid`, `recovery_key_mismatch` | An archive restore whose signature does not verify against the kit, or whose key does not decrypt it (§14.4) |

New:
> | `archive_signature_invalid`, `recovery_key_mismatch` | An archive restore whose signature does not verify against the kit, or whose key does not decrypt it (§14.4). For an archive named in step 2a the answer names that archive |
> | `restore_incomplete{reason: cleaned_text_undecided}` | A restore that ended in §14.4 step 2a, with the replacements and the copies that are not decided. Nothing was replaced or opened |

**B6. The command (§20).**

Old:
> `restore` (with `--archive`, `test`,

New:
> `restore` (with `--archive`, any number of `--also <path | remote:path> --also-recovery-key <file> --also-kit <file>` for §14.4 step 2a, `test`,

## Changes of the evidence

**B7. X12.**

Old (evidence):
> its replacement is re-established where a copy of its payload survives, and is otherwise listed as missing since the restore

New:
> its replacement is re-established where a copy survives that holds its record, its key and its payload (D4 §14.4 step 2a), and is otherwise listed as missing since the restore

**B8. U4.**

Old (Amendment 8):
> Once with that copy kept, and once with every copy of the replacement destroyed after it is written and before the replay.

New:
> Once with the copies kept, and once with every copy of the replacement destroyed, the one in the live instance included, after that archive is written and before the restore reads any of them; there the owner states for each copy that the restore names that it can never be read again (§14.4 step 2a).

The expected result of U4 stays word for word. No third outcome is needed, because an open question ends the restore before it serves.

**B9. New rows.** After the row C-14.4-34, add:

> | C-14.4-35 | A committed redaction's replacement that the restored state lacks is taken from the replaced instance or a named archive, checked and bound before the change of places, placed at the redaction's position, and listed as missing only when no copy is left undecided | W-42, X12 | covered | added for Amendment 11 |

After the row W-41 (Amendment 9), add:

> | W-42 | §14.4 steps 2a and 3 | A cleaned text that only another copy holds | **Fixture.** Archive A₁ under key K₁ holds note N and an unrelated note P. Then: N is redacted to R, committed; the recovery key becomes K₂; archive A₂; the recovery key becomes K₃. In a test build the original in A₁ differs from R in one retained letter, so a text rebuilt from it is recognized. Each case runs on a fresh copy and restores A₁ with a true "yes" to step 2, unless it says otherwise. **(a)** Only K₁ given → R served, source: the replaced instance; no question, no other kit asked. **(b)** R's payload is made unreadable in the live instance. No further archive → the restore names A₂ and its own archive G, ends with `cleaned_text_undecided`, and the old instance starts as before. A₂ with K₃ → `recovery_key_mismatch` naming A₂, never damage. A₂ with K₂ → R served, source A₂. G with a flipped byte and A₂ with K₂ → G named as damaged, R served. A₂ unreachable → undecided, not missing; after the owner's statements for A₂ and G → R listed as missing with both; a second restore of A₁ does not ask for them again, and with A₂ and K₂ named it serves R. **(c)** A named archive whose log differs from the chosen one at one position → another history, not used. A named archive with a later head than the surviving log → not proven. **(d)** After A₂: R redacted again to R₂; R deleted; its event deleted; R's deletion scheduled. A₂ is named with K₂ each time → R is not served in the first three, R₂ is served in the first, R is served until its time in the last. **(e)** Kill after the binding and before the change of places → the old instance is as before, and a new run gives the result of (a). Kill after the change of places, within the replay, and between the restore record and the purge, each time with all other copies then removed → the next start gives the result of (a). Damage the bound text → closed. **(f)** Answer "unknown" → nothing is served before the acknowledgement; then R to the owner alone. Leave the redaction without a decision → its scope is closed, to the owner too, and R is neither sought nor listed. **(g)** N written after A₁ and then redacted, the machine lost, the log from the replica, the standby gone, A₂ named with K₂, and afterwards a new secondary made ready → until then `replica_unavailable`; then R served in its scope with its restriction tags, its unknown session ended and without a grant, N listed as missing. **(h)** A corruption restore from the base backup, once with the replaced instance readable → as (a); once with it unreadable → it is named as an undecided copy. **In every serving case:** before the first answer the original and its derived forms are blocked and purged; P is served; the missing references and missing results equal those derived independently from the cut, the log and the copies; permissions, grants, configuration and credentials are those that the log and §14.7 give; the restore's log entry names the source; no kit's private key, transfer key, hand-over or decrypted part is left in a file or log. Mutants: always missing; rebuilt from the original; a grant taken from A₂; a wrong kit reported as damage; an undecided copy listed as missing; bytes placed after the later deletion; served before the purge; the source not bound and looked for again after a restart; K₂ stored |

## Limits

- Nothing is built, measured or tested. The time for reading further archives is unknown; each is decrypted and checked in full.
- Covered is the replacement of a **redaction**. A correction whose new text only a later copy holds stays listed as missing, as today.
- A suppression, or a language tag that the identifier set after the cut, is not in the log and is not taken from a copy. This is as for every other note.
- A mistaken "it can never be read again" is trusted, like the operator elsewhere in §14.4. The way back is another restore, which has its own losses.
- I did not count the coverage totals in the evidence's Appendix B again.

## Change map

| Finding | Where it is answered |
| --- | --- |
| F-A9-01: rotated key, damaged copy, missing kit, no archive written by step 1, another surviving copy, restart, second redaction or deletion | B1 (copies, keys, binding), B2; W-42 (a), (b), (d), (e), (h) |
| F-A9-17: no blanket closure; step 3's "missing"; the invariant of the payload repair; X12 and U4 | B2 closes nothing extra; B1 decides before serving, so payload repair (§8.2 step 7, Q4-3, C-8.2-17) stays as it is, and X12 and U4 need no third outcome. The finding's repair, an unavailable revision or a separate owner command, is option 2 of Q1 |
| F-A9-18: each copy alone with its own kit; binding before the change of places; inaccessible is not damaged; divergence apart from damage | B1 (checks, history, binding, "still not found"), B5; W-42 (b), (c), (e) |
| F-A9-19: proven and unproven; later deletion; origin of the bytes; unrelated note; kit after a later deletion | B2; W-42 (d), (f) and "in every serving case". The late kit cannot occur under option 1 |
| L15 of the open text points: §14.4 step 3 against core T04, X12 and U4 (reported as SERIOUS CHALLENGE by P12b) | B1 and B2 bring D4 into line with the core; the core does not change |
| Notes, rule 2, "whose keys" | The replaced instance is asked first, without a kit; new against the notes |
| Notes, ways (a) and (b) | Neither; see Q1 |

## What would reopen it

The answer 2 to Q1; a change of core §12.5 that blocks the original before the replacement is committed (question 5 of Amendment 10, D-221, not decided), since a committed redaction could then have no replacement yet; a parent text that forbids the replaced instance to hand over a text during a restore; a restore in which the replaced instance opens but may not be trusted to name its own replacement (the checks of B1 are then the only guard).
