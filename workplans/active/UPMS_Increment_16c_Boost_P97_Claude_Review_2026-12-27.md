# UPMS increment 16c · P97 · review by Claude

27 December 2026 · SSDP 7.2.1 · Claude (AI, Opus 5.6); Codex wrote the piece · Probes: `scratch/rp97-probes`

**Verdict: NO-PASS.** No crossing was missed. But two ordinary events take the exact answer away from every search in a scope.

## Must

**F-RP97-01 · The index build cuts notes in two, and a cut note has no entry.** D4 §9.2: "one border entry per stored multi-span run"; §9.1: "in the segment that holds all spans of the run". `IndexJobs.begin` takes 256 spans and cuts inside a note. Such a run is possible for every spelling.
- 90 notes of three spans, after the one rebuild that README asks for: 89 entries. The absent word `zebra` gives "unknown" instead of "exact, 0". No work is due, so it stays. The same follows for every word that no other span decides. (`rp1`, b)
- One note of 300 spans does the same. (`rp1`, d)
- **It depends on hidden text.** Same readable notes, plus one hidden note of one span: "exact". With two hidden spans: "unknown" with the hint. W-110: "Hidden worlds do not differ at equal outcome." (`rp4`)

**F-RP97-02 · One deletion removes the entries of all other notes in the segment.** `purge._rewrite_exact` writes the segment again without `borders`. After deletion of an unrelated one-span note, 10 of 10 entries were gone, `zebra` went from "exact" to "unknown", and no rebuild was due. D2 §3.4 says: "Rebuild border entries from complete surviving runs." Its "otherwise" is safe, but here it is the normal case. (`rp1`, a)

**Repair of both, not applied:** `scratch/rp97-probes/repair.diff`, 30 lines added. A batch ends between notes; a longer note is a batch of its own up to the byte bound; whole surviving runs are sealed again for the new segment. In a private copy both cases, the 300-span note and the hidden pair stay "exact"; `test_p97`, `test_index` and `PureDeletion` pass. Four anchors of older faults must move. Each part needs a test and a fault: no P97 test builds two real segments or looks at the entries that survive a purge.

## Limits

- **F-RP97-03 · Names lose `#` and `@`.** `strip_mention` strips all punctuation. A note declared as `C#` is now an exact hit for `C`, and `#general` for the word `general`. If both `C` and `C#` are declared, neither resolves (by reading; before P97 they were distinct). Keep `#` and `@`.
- **F-RP97-04 · Cost grows with notes.** One evaluation with and without signs: 100 notes 26 and 7 ms, 300 notes 67 and 10, 600 notes 130 and 16. By extrapolation about 5,000 such notes use the 1 s of `recall`. More than half is one key query per run; take the lease once per segment. The builder's −1 ms came from 24 notes.
- **F-RP97-05 · `get_context`** shows the border hint but not the passage notice, also for an objective of two words (§10.3 step 10).
- **F-RP97-06 · Never covered, even after the repair:** a several-span note above 1 MiB, and an old redaction of a redaction. One such note withholds absence in its scope until borders are read.
- **F-RP97-07 · `test_Q4_7d`** now compares "unknown" with "unknown". Publish E1 first, as `Q4_7c` does. The other changes to old tests follow ratified sentences.
- **F-RP97-08 (wish)** The name backfill, every 0.25 s, now visits all declared names, not only those without a key.

## Answers

1. **No miss.** Own reference, 150 random notes, 20 segments and delta, single and double redactions, corrections, left-out spans, six formula shapes: 666 queries, 2,236 crossed spans, none called absent, none returned for `NOT`. Again with purges and the repair: 469 and 1,743.
2. No answer showed entry data. The binding is complete by reading; what does not fit is "possible". The purged note's entry goes. The leak is F-RP97-01.
3. Plain store up to 256 spans: 0%. Above it, or after a deletion: every query for an absent word. Of 99 paragraphs of three README files, 49 have several spans.
4. Votes 1, 4a, 4b, 4c and 4d hold, partly by the builder's tests, which I ran in the repaired copy. Vote 3 holds in `search`.
5. Both repairs work: 12 excerpts showed the match and were exact text. F-RP97-03 is the side effect.
6. By reading: other compilers' workers are refused; old and new segments mix only to "unknown". I ran no real upgrade.
7. **SC-P97-01 holds**, by reading. It is reachable: capture under containment, review, upgrade before detection ran. Not built is "needs a new review (§14.6)" for a released scope. The first proposed sentence is enough; §8.3 already says the second.
8. The change is compact. The faults that I read test their claims; I did not rerun them.

## Record

- **Realized results:** produced and examined as above. **Not examined:** whole other modules, restored stores, `begin_send` fences, merges after the repair, timing as a side channel, pilot size.
- **Variants:** one repair, corrected once after an existing test failed; two random seeds, both reported; no selection.
- **Tensions:** searched D1 1.22 F-46 and its review, D-208, D-209, D-248 and D2 1.18 §§3–4. Found F-D207-R3-01 (wording of D2 §10.8, not relevant). Hosted issues not reached.
- Not independent of the amendments: my model family wrote them.
