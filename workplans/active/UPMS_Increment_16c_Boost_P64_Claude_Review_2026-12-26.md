# P64 (Amendment 11, choice 1, in code) · cross-family review · 26 December 2026

Reviewer: Claude (Opus 5.6). Author: Codex (GPT). Object: merged state F132. Rule: Amendment 11, draft 8 (D-236).

**Verdict: NO-PASS, for two musts.** Replay, purge and the disclosure guard hold.

## Findings

**F-RP64-01, must. The offer acts before the host admits the restore.** `cli._restore_job` now skips `admit_direct`, and `main` enters `_confirmed_selection` before `_restore_work`. The scratch check of `main` leaves out the kit, because that admission used to cover it. Gate B's rule I-1 classifies every target before the first effect.
- A kit on a scratch slot, and an enrolled target: F130 refuses both with no effect. F132 makes the work folder beside the data and goes on to read the kit; the decrypted archive would follow.
- `test_gateb_routing` is red: 3 of 69 tests fail (F130 passes). Two fail in the new `cli` condition, one on the new `selection` argument. Neither the author nor the lead's F132 list has it.

*See:* `probe_gateb.py`, `routing-F132.log`.
*Repair:* remove the `cli` exception and the `selection` argument, and admit once in `main` before the offer. An ordinary host takes no lock.

**F-RP64-02, must. After a second redaction the entitled owner is not told.** N → R → R₂, cut before both. The record rightly holds R₂ alone. The owner's history of N says `private source`: the control of R₂ targets R, which has no row. After a correction C that is then redacted, history says `replacement missing since restore`, and the lost cleaned text is not named. W-42 (b) names this state, but the tests check only the record there, not the reader.
*See:* `probe_chain.py`.
*Repair:* `redaction_gap` follows applied redactions to the last replacement and requires each control to be readable. History asks it first for corrections, too.

Both repairs (`repair-sketch.diff`: 18 lines in, 15 out) were tried in a scratch copy: both probes come out right, and `test_gateb_routing`, `RedactionGap` and the W-42 (a) test pass.

**F-RP64-03, limit. The merged tree has one more red test, not from P64.** `test_p54x_the_fence_of_a_reissued_request…` passes in F128 and fails from F129 on: P63 added a second query, and the mock gives both the same row.
*Repair:* two rows.

**F-RP64-04, limit. "Established loss" has a reader and no writer.** Its label is tested on a row written by hand, so W-42 (c) and C-14.4-35 stay open for it.

**F-RP64-05, limit. Gaps recorded by older restores lose their notice.** Those entries carry no `control`, so an entitled reader now sees `private source`. Read, not run.

**F-RP64-06, wish.** Drop the file comparison before the prompt; the one after the yes suffices.

## Answers

1. **The offer.** Before live work, in the exact fixed words. The restore uses the private copy that was validated and shown; a swap before the yes brings a new offer. An unreadable archive gets no offer. A no or the end of input leaves the instance alone; lock files and a folder remain beside it. Test and base-backup restores are not asked. The fault: 01.
2. **Replay.** Each gap is judged after all entries: void, later deletion, pending schedule and second redaction come out right. A crash before opening leaves the state `replaying`: nothing is served, and the replay runs again.
3. **Who learns.** I found no leak in status, history, counts, errors or the command's output. The generic list can name R when another entry needs it, as the amendment allows; only the owner's restore output shows it. The entitled reader can miss it: 02.
4. **The SERIOUS CHALLENGE.** The lead is right. "Not recovered" stays true when a loss is merely unproved, and the amendment says that a short log proves none. It is a limit, not a contradiction for D3.
5. **U4.** By reading, all three cases match the joint gate: the stopped start decides the operation once, its archive holds the decision, and the expected gap comes from the fixture. The two archive branches hold the purge on both sides. Missing: the store-loss control runs below the command, and only one label is witnessed.
6. **Merge.** For P64's eight code files, the change from F130 to F131 equals the author's; the others' changes survive. Both recorded digests of 0047 match the file. Red tests: 01 and 03.
7. **Size.** No much smaller form. The repair of 01 removes the `selection` plumbing.

## What was run

Six probe cases on F132 and on the repair; the two for Gate B also on F130. `test_gateb_routing` whole on F130, F132 and the repair. Two Gate B integration tests pass. This sandbox has no Unix sockets, so the U4 command cases and the command half of W-42 were skipped here. In the lead's F132 run `test_upgrade_serving` passes whole, and `test_restore_assembly` fails only on 03. I ran no mutant, remote archive or real crash.
