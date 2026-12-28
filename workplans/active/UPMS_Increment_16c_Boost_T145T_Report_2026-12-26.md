# UPMS increment 16c: test T145 after review B47

- Date: 26 December 2026. Author: Claude (Opus 5.6), as D4 implementer. Not reviewed; the author does not accept it. Method: SSDP 7.2.1. Base: F96.
- Measure: row and note T145 of evidence 1.89 (Amendment 7, D-222). Review: `UPMS_Increment_16c_Boost_T145S_Sol_Review_2026-12-26.md`, part A, F-B47-01 to -05.
- Only the test and the mutant list changed, not the product. The sentence table below replaces the one of the T145S report, which stays as it was.

## Result

- All five findings are repaired. The small part agrees on F96: 160 plans at each of the two comparisons, no disagreement, no ranking gap.
- **(a) and (c) stay open.** They need a full run on the final frozen commit. The small part closes nothing.
- No wrong product answer was found.
- The test has 786 lines, 56 more than before (the limit was 60).

## Findings

| Finding | What changed |
| --- | --- |
| -01 | The state of the exact stage is taken before the first ranking statistics are read: complete, capped, stopped, events, skipped parts. Only this state is judged. A later gap is recorded. A plan without a ranking is judged at its end. |
| -02 | The test takes the result of the E1 or E2 selector itself: segment, representation, chosen spans and, in E2, the places. A judgment must follow that selection. An E2 place must also be one that the reference finds. A prune needs a decision to prune. The source of a rendering is the span that the real lookup returned. |
| -03 | In a rebuild, every entry in the sealed body must be an object that this job made, and the published bytes must be those that it sealed. The record now holds the dictionary and all postings: each span's entries once, and each segment's list of spans. |
| -04 | Every look, so also each comparison, reads the canonical edits and tags again. The rendering is built again from its source and the canonical edit. Expected hits use that edit. |
| -05 | See the table. |

**Where the review could ask for more than the row.** The row has no words for these, so they are limits:

- A ranking-only control that stays in the suite. The note says only: "incomplete exact result fails". I ran the control; the mutant list holds faults only.
- Shares. The note says they "may" be used; this run has none.
- Part (b) "closes at increment 20".

## Sentence table

Lines of `tests/test_t145_db.py`. "By construction" means that the fixed schedule supplies it and no line tests it separately.

| Sentence of the note | Line | State |
| --- | --- | --- |
| Records and deletions of (a) and (c) | `PARTS`; 262 compares the store with the ledger | by construction |
| Number of plans, a quarter for each group | 609, 619 | tested |
| (a): the same plan matches more than 100 at both comparisons | 653 | tested, in (a) only |
| (c): all three rules | 657 | tested |
| Neighbours apart; each batch indexed; the last waits for E1 only | 433, 435, 669 | tested |
| Inserted word nowhere else | 634 | tested |
| Deletions in three segments; hold after the barrier, before the purge | 746; 753 to 755 | tested |
| Each merge input holds its held deletion | 758, 766 | tested |
| Seed, schedule and generator fixed before the comparison | `schedule`, called before the first capture; manifest in the record | by construction |
| Versions | 339, 701 | tested |
| Plans distinct, of the right kind, representable; a fifth empty; some name a deleted record | 609 to 621 | tested |
| Deletion-only term and issue; insertion probes; both hits in one plan | drawn by `draw`; 629, 634, 636 | tested |
| Every E1 and E2 segment is found | 647, 650 | tested |
| Eligible spans, edits and fields from canonical state at each comparison | 247 to 262, 666 | tested; texts are read back once |
| Complete hits per route: representation, provenance, ranges | 538, 555 | tested |
| Exact groups before the page | 553 | tested |
| Skipped, cut or incomplete exact result fails | 542 | tested, before the ranking |
| Lawful prunes, one or more at each comparison | 572, 573, 689 | tested |
| Prune, selection by postings, or delta scan | 563, 576 to 588 | tested |
| Each span read or judged is permitted; cited source | 581, 584; reads and source lookup in `faults` | tested |
| Each purge and merge commit; survivors; others unchanged | 320 to 347, 396 to 400, 766, 767 | tested |
| Fresh complete rebuild from fidelity inputs | 777 to 783 | tested |
| Dictionaries, postings, positions, types | 386, 388 | tested |
| Record: manifest, seeds, versions, deletions, content of every segment | written by `save`; 700 asks for the file in (a) and (c) | written; no line reads the file again |

## Runs

Final test `2f0c1c1d…`, product digest `927c8059…`, seed 164805, manifest `0d1e17c4…` (unchanged). Record of the small part: `61ee1b398dc832077e7429c9908b841cbff3ee2c163ed08a1da540d3b3f80441`.

| New planted fault | New test | Old test |
| --- | --- | --- |
| exact stage incomplete, ranking degraded too | fails on 160 plans at the exact stage | fails, for either cause |
| **only** the ranking degraded (control) | passes | fails on 83 plans |
| another span looked up as source | fails, 9 plans | passes |
| identifier confirmed at another place | fails, 26 plans | passes |
| rebuild analyses, but publishes cached E1 entries | fails at the rebuild | passes |
| the same for E2 | fails at the rebuild | not run |
| canonical edit changes after the first read | fails at the next look | passes |

- Of the 34 T145 mutants, 22 were run: the six new or rewritten ones and 16 earlier ones that touch the changed places. All fail at their own check. Ten of them ran on the final test, 12 on the version before; only one tap differs between the two. The other 12 were not run.
- The reviewers' faults extra read, byte range and wrong key are caught. The reversed order passes, as the row allows.
- Anchors: 3,560 definitions, 0 invalid.
- `a7_rebuild_reads_and_copies` now fails because the published body is not the one its job made. This closes the remark that the copy itself was never shown.

## Weak points

- The selector's result is read from the closure of the product's `renewing` call. If the product renames `segment` or `rows` there, the test fails loudly and needs an edit.
- The delta scan has no selector. It is seen by the judged spans, the count and the status.
- "Made in this job" is shown for the entries, not for each token before them. A job that fed old tokens into new entries would pass if they were right.
- My own first version of one tap could create an empty E2 term. It only had an effect under one mutant. I corrected it and repeated the runs that it touches.
- One of my first runs was refused for lack of disk space and is not counted.

**Not run:** (a), (b), (c), the full suite, other seeds. **Variants:** one design; three states of the test ran (one refused for disk space, then the version before, then the final one). I kept the last because it corrects the tap. No check changed because of a disagreement.

| Changed file | SHA-256 |
| --- | --- |
| `tests/test_t145_db.py` | `2f0c1c1d52ffcbfa5c79c594752784738a47bbc49f0747d33a1f9034b60d5bf7` |
| `tests/review_mutants.py` | `efbdaa76f8131ef9e9cbc1d0167a11d99338a0045b7105ecf8b0a39b5a227b0d` |
