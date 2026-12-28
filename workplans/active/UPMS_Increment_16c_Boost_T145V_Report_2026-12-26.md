# UPMS increment 16c: test T145 after review B54

- Date: 26 December 2026. Author: Claude (Opus 5.6), as D4 implementer. Not reviewed; the author does not accept it. Method: SSDP 7.2.1. Base: F104.
- Measure: row and note T145 of evidence 1.89, as Amendment 7 draft 6 (`db5830d0…`, D-222) gives them. Review: `UPMS_Increment_16c_Boost_T145U_P49S_Sol_Review_2026-12-26.md`, F-B54-01 to -03. The findings on P49S are not part of this piece.
- Only the test and the mutant list changed, not the product.

## Result

- All three findings are repaired. The test has 740 lines, 48 fewer than before (97 in, 145 out).
- The small part agrees on F104: 160 plans at each comparison. One run of part (c) agreed too, with 400 plans at each comparison. No wrong product answer was found.
- **(a) and (c) stay open** until their full run on the final frozen commit. (a) has not run with this version.

## What changed

| Finding | Before | Now |
| --- | --- | --- |
| -01 | The last rebuild was a marked one, so normal word positions and names were never published in it | **The rebuild of the sequence is an ordinary one.** Its dictionaries, postings and answers are compared as they are. After the last comparison comes a second rebuild, the **probe**: the store hands each job another text, in which every digit, letter and ideograph has moved on. The published segments must hold exactly what the reference finds in the text given to that job. Text, tokens, entries or segments from before that job fail. |
| -02 | The state was read before the ranking and at the end, and a ranking gap excused the end | The ranking runs, but the test clears the gaps that its statistics report before the search sees them. So whatever is still incomplete, stopped, cut or skipped at the end belongs to the exact part, and it fails. |
| -03 | Nine taps, among them the selector's closure variables, read counts, places and lookups of the source's metadata | Two sets for each plan. **Opened:** bodies that decoded. **Read or judged:** spans and records, noted before the attempt, over the whole exact part. Each must wait in the delta, be a candidate by the postings, or be the cited source of one. What the ranking opens or reads is left out. |

**What went,** because no sentence of the note asks for it: one physical read for each logical read; the place at which an identifier is confirmed; the lookup of a source's metadata; the order of selection and judgment; the count of ranking gaps; the changed E1 positions and E2 names. Two planted faults went with them (`a7_source_of_another_span`, `a7_e2_confirms_another_place`). The note permits both programs, and both now pass as controls.

## Which assertion serves which sentence

Lines of `tests/test_t145_db.py`.

| Sentence of the note | Line | Left open |
| --- | --- | --- |
| Records and deletions of (a) and (c) | `PARTS`; 256 | their number is set by construction |
| Sequence: neighbours, batches, waiting spans, three segments, held deletions, merge inputs | 428 to 434, 626, 703, 710 to 715, 723 | nothing known |
| Plans: distinct, representable, quarters, a fifth empty, deleted names | 566 to 578 | nothing known |
| Held term and issue; inserted words; both hits of a rendering; every segment found | 586 to 593, 604, 607 | nothing known |
| (a) over 100 records; (c) all three rules | 610; 614 | the small part does not test the first |
| Versions; seed, schedule, generator | 333, 658; `schedule` | the order is by construction |
| Reference: eligible spans and edits from canonical state | 241 to 256, 623, 629 | no fixture record has a tag or declaration |
| Agreement: hits per route; exact groups | 505; 518, 520 | nothing known |
| Skipped, cut or incomplete exact result fails | 496, 499, 508, 528 | an exact fault that the product reports only as a gap in the ranking statistics |
| One or more lawful prunes; each prune sound | 646; 537, 538 | see "Weak points" |
| Each span: prune, selection by postings, or delta scan | 537 to 544 | the postings are seen per plan, not per route |
| Each span read or judged is permitted; cited source | 494 | see "Weak points" |
| Each purge and merge commit; survivors; others unchanged | 314 to 341, 394 to 398, 721 to 724 | nothing known |
| Fresh, complete rebuild from fidelity inputs | 736, 737; 384, 386 in the probe | the probe is another rebuild than the one compared |
| No deleted input; membership and delta | 398, 626 | nothing known |
| Dictionaries, postings, positions, offsets, types | 384, 386 | nothing known |
| Record | `save`, 657 | no line reads the file again |
| Part (b), shares | 656 refuses (b) | not part of this run |

## Runs

Test `bdcd6112…`, product digest `3fcd8075…`, seed 164805, manifest of the small part `0d1e17c4…` (unchanged). Records: small part `47498c13…`, part (c) `aba93d52…`.

| Part | Plans at each comparison | Matches | Prunes | Disagreements |
| --- | --- | --- | --- | --- |
| small | 160 | 909 | 1,330 / 1,423 | 0 |
| (c), one trial | 400 | 1,678 | 6,078 / 6,066 | 0 |

| New planted fault or control, small part | New test | Old test (T145U) |
| --- | --- | --- |
| **B54:** a rebuild drops position zero | fails in the ordinary rebuild: 10 terms missing | passes |
| a rebuild reads each text, but analyses the older one (E1; E2) | both fail in the probe | both pass |
| late stop of the exact part | fails, 83 plans | fails; passes if the ranking has a gap for the same reason |
| exact part incomplete, nothing named | fails, 83 plans | fails; passes if the ranking has a gap |
| a summary does not open, and the segment is ruled out | fails, 24 plans | passes |
| other spans judged from the text of a candidate | fails, 78 plans | fails |
| a record that is no candidate is read after the evaluator | fails, 152 plans | passes |
| **B54 control:** the cited source is read and analysed | passes | fails |
| controls: ranking gap alone; copy inside the job; the two retired faults | all pass | not run |

The two late faults were also run on the new test with a ranking gap beside them; both fail. All 36 earlier planted faults that stay (29 `a7_`, 7 `t145u_`) fail on this version. That covers each failure that the row names. Anchors: 3,672 definitions, 0 invalid.

**A fault of my own.** My first version of "drops position zero" survived. It asked for the bound of the rebuild, which a worker is not told, so it changed nothing. The version in the list drops the entries whenever a rebuild meets a span that an older job had indexed. The mutant list changed for that alone, after the other runs.

## Weak points

- The probe shows where the data come from, for a rebuild that follows the compared one. A program that copies only in the first rebuild, and copies correctly, passes.
- The probe changes the opened text. A worker that checked the text against a stored digest would fail it, although it is right. Today's worker does not. The E2 fields (tags, declarations) are not changed, and the fixture has none.
- The permitted set belongs to the plan. If the original route judged a source without a posting for it, while a rendering of that source is a candidate, the test would take it for the lawful confirmation. This concerns the two rendered records only.
- A prune counts if its summary decoded at some time in the same plan. The soundness of the prune is checked without that.
- The taps still name product functions. A path that uses none of the readers, the analyser or the store is not seen.

## Statements

- **Material findings:** no wrong product answer. In the test: F-B54-01 to -03 confirmed and repaired, and the inert fault above.
- **Realized results:** I produced and read results on synthetic stores: the small part, one run of (c), 44 planted faults, seven controls and combinations, and 11 runs of the old test. Not examined: (a), (b), other seeds, the full suite, Unix-socket runs, a real worker process.
- **Variants:** three of the test, on the same seed, nothing held out: one that noted reads only; one in which the probe always changes every digit; and the kept one, which also notes judging, because the ratified note says "read or judged". Only the kept one has complete runs. One planted fault had two forms (above). The criterion was the text of the note and the two programs of the review. For the completeness I weighed leaving the ranking out; I kept it running, so that its effect on the groups stays under test.
- **Tensions:** I relied on D2 1.18 §3.3 through the note. I searched the active work plans and the history for serious challenges that name §3.3 or T145, by text search. I read no new file in full; the review B54 records its own search, with no contradiction in D1 or D2. I found no recorded challenge against §3.3. External issues and private records were not reached.

## Files

| File | SHA-256 |
| --- | --- |
| `tests/test_t145_db.py` | `bdcd61129c2f5e3405bcffd957117d2cef5d63fa59959493ffbf0eae7030a9ca` |
| `tests/review_mutants.py` | `583ede9384061ff1a268265e4b11ad5b478b14e9788eb152cff3e7ba76a3d5c9` |

`scratch/` holds the run scripts and is not for merging.
