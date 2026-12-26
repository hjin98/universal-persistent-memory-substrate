# D4 0.85 · Amendment 11, draft 2: a cleaned text that only another copy holds

25 December 2026 · SSDP 7.2.1 · D4 and evidence · Written by Claude (AI, Opus 5.6) · **PROPOSED, not ratified, not reviewed, not built.** Draft 1 did not pass its outside review (`UPMS_D4_0_85_Amendment_11_Sol_Review_2026-12-25.md`). This draft needs a new review, the owner's answer to Q1 and the owner's ratification.

**The case.** You remove words from a note. The old text goes and a cleaned one takes its place. Later you restore an older backup. The log proves the removal, but the cleaned text is only in a newer copy. Core T04, X12 and U4 of Amendment 8 demand that such a copy is used. D4 §14.4 looks only in the restored state and the log, and the program lists the note as missing. **U4 stays unmet until this is built.**

**Changes:**

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §14.4, steps 1 and 3 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | new rows C-14.4-35 and W-42 |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` | its case U4 |

The two specifications are in force by D-209, with Amendments 1 to 6 and 8 to 10. No file is edited; this text is read with them. "Old" is the exact text, found once in the named file.

## Question for the owner

**Q1. A cleaned text was not found. When do you decide about it?**

| Option | What it means for your data |
| --- | --- |
| **1. Before the old instance is replaced (recommended; the text below)** | The restore stops and asks once. You name another copy, or you confirm that there is none, or you cancel. If the old instance still works, a cancel leaves it as it was. **If the machine is lost, there is no memory service until you have answered. One answer is enough.** If a copy exists but you cannot open it today, you can wait. If you confirm all the same, the note is listed as missing, and this service will not fetch it later |
| **2. Open first, fetch later** | The restore goes on under all its other rules, and the note is shown as unavailable for now. A second command, with its own checks against everything that happened since, brings the text in later. This needs more text, code and tests |

I recommend 1: it is smaller, and no text is given up without your word. The parents leave the moment open. They fix only that a text is not called missing while a copy of it survives.

## Changes of D4 §14.4

**B1. Looking for the text (step 1, a new last point).**

Old:
>    - Every archive restore writes an unresolved-copy entry (§14.5).

New:
>    - Every archive restore writes an unresolved-copy entry (§14.5).
>
>    **Cleaned texts in another copy** (core T04). In each of the three cases this is the last part of the load, which completes only when it has ended. A test restore leaves it out.
>    - **What is needed.** The restore chooses the log for step 3 and makes that step's decisions over the restored state, which is still isolated. Needed is the replacement of every redaction that applies, if no later entry that applies redacts it or deletes it or its event, and if the restored state lacks its text. No copy is asked before this is known, and then only for these identities.
>    - **Where it is read.** First in the instance that is being replaced, if it opens. It takes no more writes, and the programs that hold its keys (§3.2) give the texts to the restore over an inherited pipe and serve nothing else. Then in each copy that the owner names: an archive with its own kit, opened as above but with nothing loaded or replaced; a retained secondary; a payload mirror. The text and its data key may come from different copies. A copy does not give a text that it holds as deleted or redacted.
>    - **What proves it.** The redaction's log entry names the replacement's identity and the removed ranges. The text must open with the data key of that identity, with the identity as associated data (§15). Where the original's length is known, it must be that length less the removed ranges.
>    - **What is taken.** The text alone. Its offset map follows from the removed ranges and its record from the original's, as §12.5 makes them. Only if the restored state lacks the original's record too, the replacement's own record comes from the copy, with its spans, context frame, ancestry edges and restriction tags; a session that the restored state does not know is stated as unknown.
>    - **A later log.** If the authenticated log of a named archive reaches further than the chosen one, it is one of the copies of step 2. The log is then chosen again and the need is judged again.
>    - **The question.** If texts are still not found, the restore names their notes and each copy that it tried, with the reason why it could not be read. It then asks once: "These cleaned texts were not found. Name another copy, or confirm that there is none." After a named copy it asks again only for what is still not found. A copy that could not be read is not a loss by itself. A confirmation is recorded in the restore record beside the missing references. No answer or "cancel" ends the restore: nothing is published, and a replaced instance stays as it was.
>    - **Keeping them.** The found texts and the confirmation are stored, sealed, in the restored instance before it is published. One atomic step publishes all of it. After a restart the restore uses them and asks nobody. They are kept until the restore has ended, and an instance in which one of them is gone or does not open is not served.

**B2. Using the text (step 3).**

Old:
> A redaction whose replacement is in neither still applies: the original's barrier is established and its payload purged before serving, and the replacement is listed as missing, so removed text never returns and the retained text is stated as lost (D-205 A3).

New:
> A redaction whose replacement is in neither still applies: the original's barrier is established and its payload purged before serving. If step 1 found the text, the replacement is made at the redaction's own place in the log, and every later entry acts on it. If a later entry that applies redacts or deletes the replacement or its event, it is not listed as missing; where the original's record is there, it gets its record without a text. Otherwise the replacement is listed as missing. It is never rebuilt from the original, so removed text never returns and the retained text is stated as lost (D-205 A3).

*Why this order.* §14.7 activates the new credentials "when the load completes and before any prompt of §14.4 step 2". As the last part of the load, this step ends before any credential changes, and §14.7 stays word for word. An interrupted load is already never served and is run again (§14.7).

*Why this proof.* The log entry holds the target, the replacement's identity and the removed ranges, but **no digest of the text**. The digest is only in the event's row, which is written after the entry. It is not needed: an identity is allocated once and its text never changes (§5.1), and the text is encrypted with a key of its own and bound to that identity. A text that opens under both is the one that the redaction made. So the history of the archive that gives it does not matter, and there is no rule about forks.

## Changes of the evidence

**B3. U4.**

Old (Amendment 8):
> Once with that copy kept, and once with every copy of the replacement destroyed after it is written and before the replay.

New:
> Once with that copy and the live instance kept, and once with every copy of the replacement destroyed after it is written and before the restore looks for it; there the owner confirms that there is none (§14.4 step 1).

The expected result of U4 and the row X12 stay word for word.

**B4. New rows.** After the row C-14.4-34, add:

> | C-14.4-35 | The text of a needed replacement is taken from the replaced instance or a copy that the owner names, proved by its identity and key, and published with the restored instance; it is listed as missing only after the owner's confirmation | W-42 | covered | added for Amendment 11 |

After the row W-41 (Amendment 9), add:

> | W-42 | §14.4 steps 1 and 3 | A cleaned text that only another copy holds | **Snapshots.** Archive A₁ holds notes N and P. N is then redacted to R; archive A₂ under a new recovery key holds R. In A₁, valid in itself, one retained letter of N differs, so that a rebuilt text is recognized. Each case starts from its own copy and restores A₁; the test records every identity that is read from another copy. **(a) Live instance there** → R is served without a question. **(b) Later entries**, each alone and each past its deadline: R redacted to R₂; R deleted; its event deleted; R's deletion scheduled, looked at before and after its time; a redaction of R that is void → read are R₂; nothing; nothing; R; R. Served are R₂; nothing; nothing; R and then nothing; R. No superseded text is listed as missing. **(c) Machine lost**, the log from the off-site copy with both witnesses of step 2: no answer; cancel → nothing is published and no credential changes. A₂ with a kit of another signing key; with the wrong recovery key; with a flipped byte; at a target that cannot be reached → the reason each time, the question stays, nothing is listed as missing. A₂ with its kit → R served. Confirmation → R is missing, and the record holds the confirmation. **(d) As (c), N written after A₁**; in A₂ R has a restriction tag, and there is a grant that only A₂ holds → R is served with the tag, its unknown session stated as unknown, without the grant. **(e) As (c), an archive A₃ whose log reaches further** and deletes R → the log is chosen again; R is not read and not served. **(f) Other copies**: only a retained secondary; the payload in the mirror and its key in the replaced instance; the payload alone → served; served; reported as not readable. **(g) Kill** before the publication → the old instance is unchanged, and after the next restore or start nothing decrypted is left. Kill after it, within the replay, and before the purge, with every other copy removed → as (a). One kept text damaged → not served. **(h) "Unknown"** to step 2, with a restart before the acknowledgement → nothing is served before it, then R. **In every serving case** a read of the original before its purge is refused, P is served, and the missing references equal those derived independently. Mutants, each failing its own case: always missing (a); a rebuilt text (a); a copy read before the need is known (b); a void entry counted (b); an unreadable copy taken as a loss (c); a grant taken over (d); the later log ignored (e); the text looked for again after a restart (g) |

## Limits

- Nothing is built, measured or tested. The time for a further archive is unknown; it is decrypted and checked in full.
- An archive with a damaged part fails its signature as a whole, even if the text in it is intact.
- A payload whose data key no copy holds cannot be read. X12's "where a copy of its payload survives" is met only with a key.
- Only the replacement of a redaction is covered. A correction whose text only a later copy holds stays listed as missing.
- An instance that is not served because a kept text is damaged has no way out yet except a new restore, which the program does not start over an instance that it cannot open.

## Change map

| Finding | Where it is answered |
| --- | --- |
| F-A11-01 | B1: no list from the inventory; every copy that the owner names, mirror and retained secondary included; key and text from different copies; one question. X12 is no longer changed |
| F-A11-02 | B1 "what is needed", "a later log"; B2: superseded texts are not called missing. Tags in a record that comes from a copy are kept |
| F-A11-03 | B1: the log and the identities first, then a private pipe; no transfer key, no file |
| F-A11-04 | B1: a failed check is a reason, not a loss; the history of the giving archive takes no part, except a log that reaches further |
| F-A11-05 | B1 is part of the load, before credentials and publication; one atomic step; kept until the end. The confirmation belongs to one restore; a new restore asks anew |
| F-A11-06 | Q1 |
| F-A11-07 | W-42, B3 |
| F-A9-01, -17, -18, -19 | B1, B2, W-42; payload repair (§8.2 step 7, Q4-3) is unchanged |
| L15 of the open text points (SERIOUS CHALLENGE, P12b) | B1 and B2 bring §14.4 into line with core T04; the core does not change |

## What would reopen it

The answer 2 to Q1; a way by which one identity can get two texts; a change of core §12.5 that commits a redaction before its replacement (question 5 of Amendment 10, not decided).
