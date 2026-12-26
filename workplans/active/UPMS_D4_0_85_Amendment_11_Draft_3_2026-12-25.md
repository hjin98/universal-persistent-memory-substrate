# D4 0.85 · Amendment 11, draft 3: a cleaned text that only another copy holds

25 December 2026 · SSDP 7.2.1 · D4 and evidence · Written by Claude (AI, Opus 5.6), partly in the reviewer's wording · **PROPOSED, not ratified, not reviewed, not built.** Drafts 1 and 2 did not pass their outside reviews. This draft needs a new review, the owner's answer to Q1 and the owner's ratification.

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
| **1. Before the old instance is replaced (recommended; the text below)** | The restore stops and asks you. You supply a copy, wait, cancel, or confirm that no copy is left that can be recovered. If the old instance still works, a cancel leaves it as it was. **Waiting costs time without the memory service, and with a lost machine nothing else serves meanwhile.** The other questions of the restore still follow. With the online replica, the core allows four hours to be back after the loss of a site (X18). Option 1 holds only if the restore keeps to that, with your answer included |
| **2. Open first, fetch later** | The restore goes on under all its other rules, and the note is shown as unavailable for now, not as lost. A second command brings the text in later, with its own checks against everything that happened since. This needs more text, code and tests |

I recommend 1: it is smaller, and no text is given up without your word.

## Changes of D4 §14.4

**B1. Looking for the text (step 1, a new last point).**

Old:
>    - Every archive restore writes an unresolved-copy entry (§14.5).

New:
>    - Every archive restore writes an unresolved-copy entry (§14.5).
>
>    **Cleaned texts in another copy** (core T04). In each of the three cases this is the last part of the load, which completes only when it has ended. A test restore leaves it out.
>    - **What is needed.** The restore chooses the log for step 3 and makes that step's decisions over the restored state, which is still isolated. Needed is the replacement of every redaction that applies, if no later entry that applies redacts it or deletes it or its event, and if the restored state lacks its text. A scheduled deletion counts as applied once its time has come. Only then are other copies asked, and only for these identities.
>    - **Who may give it.** A copy of the same instance whose authenticated log agrees with the chosen one at every position that both hold, contains the redaction and its `commit`, and whose store holds the committed row of the replacement. A copy whose log conflicts is refused, whatever its length. A bare payload mirror gives bytes only for a row that the restored state or such a copy holds.
>    - **What is taken.** The payload, which must have the digest of that row (§8.2), and its data key. If the restored state lacks the row, also the row with its spans, context frame, ancestry edges and restriction tags. The offset map follows from the removed ranges in the log. A session that the restored state does not know is stated as unknown. Parts may come from different copies.
>    - **Which copies are asked.** First the instance that is being replaced, if it opens: it takes no more writes, and the programs that hold its keys (§3.2) give the texts over an inherited pipe. Then the other stores that the restore knows, offered by name: the archive that this step has just written, the archives that the chosen log lists, a retained secondary, a mirror. An archive is tried with the kits already given; otherwise the owner is asked for its kit. The owner may add others.
>    - **A longer log.** If the log of such a copy reaches further than the chosen one, the log is chosen again and the need is judged again. Texts that are no longer needed are dropped, and newly needed ones are looked for.
>    - **The question.** For texts still not found, the restore names their notes and each copy tried or offered, with the reason why it gave nothing, and asks: "Supply a copy, wait, cancel, or confirm that no recoverable copy remains for these texts. The other questions of the restore still follow." A copy that could not be read is not a loss by itself. A confirmation is refused while a known copy can give the text; it is recorded in the restore record beside the missing references. "Cancel", or the end of the input, ends the restore: nothing is published, and a replaced instance stays as it was.
>    - **Keeping the result.** The chosen log and its head, the found texts and the confirmation are stored, sealed, in the restored instance and published with it in one atomic step. Step 2 judges this head and no other. After a restart a pending proof or acknowledgement goes on, and this question is not repeated. If a stored text does not open, the load has failed: nothing is served, and the restore may be begun anew under the same authorization. What was opened of other copies is removed at the end of this part, or else at the next start of either instance or the next restore.

**B2. Using the text (step 3).**

Old:
> A redaction whose replacement is in neither still applies: the original's barrier is established and its payload purged before serving, and the replacement is listed as missing, so removed text never returns and the retained text is stated as lost (D-205 A3).

New:
> A redaction whose replacement is in neither still applies: the original's barrier is established and its payload purged before serving. A replacement found in step 1 is placed at the redaction's own place in the log, and every later entry acts on it. One that was not found is listed as missing, unless a later entry that applies redacts or deletes it or its event; the general rule on needed records stays. It is never rebuilt from the original, so removed text never returns and the retained text is stated as lost (D-205 A3).

*Why this order.* §14.7 activates the new credentials "when the load completes and before any prompt of §14.4 step 2". As the last part of the load, this step ends before any credential changes.

*Why the row is needed.* The log entry holds the target, the replacement's identity and the removed ranges, but no digest of the text. The digest is in the replacement's row, so the row of a copy with the same history is what binds the text. Draft 2 took the data key as proof; that is withdrawn.

## Changes of the evidence

**B3. U4.**

Old (Amendment 8):
> Once with that copy kept, and once with every copy of the replacement destroyed after it is written and before the replay.

New:
> Once with that copy kept and the payload of the replacement in the live instance destroyed after it is written, so that this archive alone can give the text; and once with every copy of the replacement destroyed after it is written and before the restore looks for it, where the owner confirms that no recoverable copy remains (§14.4 step 1).

The expected result of U4 and the row X12 stay word for word.

**B4. New rows.** After the row C-14.4-34, add:

> | C-14.4-35 | The text of a needed replacement is taken from a copy with the same history, compared with the digest of its committed row, and published with the restored instance; it is listed as missing only after the owner's confirmation | W-42 | covered | added for Amendment 11 |

After the row W-41 (Amendment 9), add:

> | W-42 | §14.4 steps 1 and 3 | A cleaned text that only another copy holds | **Snapshots.** Archive A₁ holds notes N and P. A session is opened after it; N is then redacted to R, and archive A₂ under a new recovery key holds R. In A₁, valid in itself, one retained letter of N differs, so that a rebuilt text is recognized. Each case starts from its own copy and restores A₁. The identities given to the restore are recorded apart from the checking of whole archives. **(a) Live instance there** → R served without this question. **(b) Later entries**, each alone: R redacted to R₂; R deleted; its event deleted; R's deletion scheduled, before its time and, in a run of its own, after it; a void redaction of R → given are R₂; nothing; nothing; R; nothing; R, and the same is served. **(c) Machine lost**, replica enabled, the log from the off-site copy with both witnesses of step 2. End of input; cancel → nothing published, no credential changed. A₂ with a kit of another signing key; with a wrong recovery key; with a flipped byte; unreachable → the reason each time, and nothing is listed as missing. Confirm while the mirror and a row can give R → refused. A₂ with its kit → a read is refused with `replica_unavailable` until the new secondary is ready, then R is served. In another run with every copy destroyed, confirm → R missing, the confirmation in the record. **(d) As (c), N written after A₁** in the later session; R has a restriction tag, and a grant is only in A₂ → R served with the tag, its session unknown, without the grant. **(e) As (c), two needed texts R and S**: the mirror and a row give R; for S the owner names A₃, whose log reaches further and deletes R → the chosen head is A₃'s, R is dropped and has its tombstone, S is served. **(f) Histories**: an archive of equal length and one shorter, each with one conflicting entry; an archive of another instance with its own valid kit → all refused, and the question stays. **(g) A valid archive in which R's payload opens but does not have the digest of R's row** → refused; then A₂ → served. **(h) N → R → R₂**, only N in A₁, R's payload gone, R₂ restricted → R₂ served with its spans and restriction from its own row; no notice of a missing text for R. **(i) A corruption restore whose cut holds R's row but not its payload**, the payload in the mirror → served; the payload in the mirror without any row → not taken. **(j) Interruption.** Kill before the publication and start the old instance alone → unchanged, and nothing opened is left before any retry. Kill after it, within the replay, and before the purge, every other copy removed → as (a). "Unknown" to step 2 after a confirmation, with a restart before the acknowledgement → nothing served, the question not repeated; after it as confirmed. A stored text damaged → not served; a new restore under the same authorization, with the archive of step 1 → R served. **(k) Time**: a site-loss restore with one needed text and an answered question stays within the four hours of X18. **In every serving case** the text has the exact bytes of the giving copy, only those who may read R get it, a read of the original before its purge is refused, P is served, and the missing references equal those derived independently. Mutants, each failing its own case: always missing (a); a rebuilt text (a); a copy asked before the need is known (b); a void entry counted (b); an unreadable copy taken as a loss (c); a grant taken over (d); a superseded text kept (e); equal length taken as equal history (f); the key taken as proof (g); the archive of step 1 not offered (U4); the question repeated (j) |

## For the core (D3), not solved here

- Does a payload that survives with its key, but without its row in any copy, count as a surviving copy under T04? This draft does not take it.
- If waiting for the owner cannot fit into the four hours, that limit is the core's.

## Limits

- Nothing is built, measured or tested. The time for a further archive is unknown; it is decrypted and checked in full.
- An archive with a damaged part fails its signature as a whole, even if the text in it is intact.
- Only the replacement of a redaction is covered. A correction whose text only a later copy holds stays listed as missing.

## Change map

| Finding | Where it is answered |
| --- | --- |
| F-A11-08 | B1 "which copies are asked", "what is taken"; B3; W-42 (i) |
| F-A11-09 | B1 "who may give it", "a longer log"; W-42 (e), (f) |
| F-A11-10 | B1 "what is taken", B2; the proof by the key is withdrawn; W-42 (g), (h); first line for D3 |
| F-A11-11 | B1 "keeping the result"; W-42 (j) |
| F-A11-12 | Q1, B1 "the question"; W-42 (c), (k); second line for D3 |
| F-A11-13 | W-42, B3 |
| F-A11-01 to -07 | As in draft 2, with the changes above |
| F-A9-01, -17, -18, -19; L15 of the open text points | B1, B2, W-42; payload repair (§8.2 step 7, Q4-3) is unchanged |

## What would reopen it

The answer 2 to Q1; a restore that cannot keep to X18 with option 1; a change of core §12.5 that commits a redaction before its replacement (question 5 of Amendment 10, not decided).
