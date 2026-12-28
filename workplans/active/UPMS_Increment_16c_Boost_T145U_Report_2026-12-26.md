# UPMS increment 16c: test T145 after review B50

- Date: 26 December 2026. Author: Claude (Opus 5.6), as D4 implementer. Not reviewed; the author does not accept it. Method: SSDP 7.2.1. Base: F100.
- Measure: row and note T145 of evidence 1.89 (Amendment 7, D-222). Review: `UPMS_Increment_16c_Boost_T145T_Walk_Tests_Sol_Review_2026-12-26.md`, F-B50-01 to -03.
- Only the test and the mutant list changed, not the product. The sentence table replaces the one of the T145T report, which stays as it was.

## Result

- All three findings are repaired. The test has 788 lines, two more than before (50 in, 48 out).
- The small part agrees on F100: 160 plans at each comparison, no disagreement, no ranking gap. No wrong product answer was found.
- **(a) and (c) stay open** until their full run on the final frozen commit.

## The common cause

The three gaps have one pattern: the test trusted a trace of the product's steps where it should have asked what went in and what came out. It asked which Python object was used, when the exact stage ended, and whether some judgment happened. It did not ask whether the content was new, whether the final answer was complete, and whether the span was allowed.

| Finding | Before | Now |
| --- | --- | --- |
| -01 | The identity of Python objects, and four more taps on builders, seals and decryption | **A mark in the values.** During the last rebuild the test changes what the analysis returns: E1 word numbers start a million later, and each E2 value has another name. The published body must hold exactly the marked reference. Nothing older has the mark, in whatever object it lies. A copy inside the job keeps it. Each job must also read each of its records from the store. |
| -02 | The state before the ranking only | The same check before the ranking **and at the end**. Only what the ranking names as its own gap is left out. |
| -03 | Judged spans were compared with the eligible ones only where these were expected | Every judged span must belong to the population of its call. A prune counts only if the selector opened that segment's summary, at the right version. A read that fails counts too. |

## Sentence table

Lines of `tests/test_t145_db.py`. The last column says what the check still leaves open.

| Sentence of the note | Line | Left open |
| --- | --- | --- |
| Records and deletions of (a) and (c) | `PARTS`; 260 compares the store with the ledger | their number is set by construction |
| Plans: number, quarters, distinct, representable, a fifth empty, deleted names | 613 to 625 | nothing known |
| (a) the same plan over 100 at both; (c) all three rules | 657; 661 | the small part does not test the first |
| Held term and issue; insertion probes; both hits; every segment found | 633, 638, 640, 651, 654 | nothing known |
| Sequence: neighbours, batches, waiting spans, held deletions, merge inputs | 433, 435, 673, 750, 757 to 762, 770 | nothing known |
| Seed, schedule, generator, versions | `schedule`; 337, 705 | the order is by construction |
| Reference: eligible spans, edits, fields from canonical state | 245 to 260, 670 | texts are read back once; no fixture record has a tag or declaration |
| Complete hits per route; exact groups | 542, 559; 557 | facts that the evaluator drops before its output |
| Skipped, cut or incomplete exact result fails | 546 | a lost flag that names no part, if the ranking has a gap of its own in the same plan |
| Lawful prunes, one or more at each comparison | 576, 577, 693 | nothing known |
| Prune, selection by postings, or delta scan | 567, 580 to 592 | the delta has no selector; it is seen by its judged spans, count and status |
| Each span read or judged is permitted; cited source | 537 to 541, 585, 588 | a path that uses neither the product's readers nor the store |
| Each purge and merge commit; survivors; others unchanged | 318 to 345, 396 to 400, 770, 771 | nothing known |
| Fresh complete rebuild from fidelity inputs | 386, 388 with the mark; 782 to 784 | see "Weak points" |
| Dictionaries, postings, positions, types | 386, 388 | nothing known |
| Record | written by `save`; 704 | no line reads the file again |
| Part (b), shares | 703 refuses (b) | not part of this run |

## Runs

Final test `a31b1b3b…`, mutant list `70f7ce52…`, product digest `824865d3…`, seed 164805, manifest `0d1e17c4…` (unchanged). Record of the small part: `dee796c11dba8f48b3a65e1cc9fcca183800639ddc2087032449e80e50d2ffd1`.

| New planted fault or control | New test | Old test |
| --- | --- | --- |
| rebuild indexes the tokens of an older job (E1) | fails: postings differ | passes |
| rebuild indexes the identifiers of an older job (E2) | fails: names differ | passes |
| skipped exact part noted after the ranking | fails, 83 plans | passes |
| cut of the exact part noted after the ranking | fails, 83 plans | passes |
| span of a held deletion read and judged | fails, 160 plans | passes |
| failing read of a span nobody asked for | fails, 160 plans | passes |
| prune before the summary is read | fails, 24 plans | passes |
| **control:** a job seals a copy of its fresh entries | passes | fails |
| **control:** only the ranking has a gap | passes | not run now |

- 18 of the 41 T145 mutants ran on the final test: the seven new ones and 11 earlier ones. All fail at their own check. Seven more earlier ones ran on the version before and failed. The other 16 were not run.
- Anchors: 3,615 definitions, 0 invalid.

## Variants

Two versions of the mark were tried. In the first, E2 kept its true entry and got a marked twin beside it. The planted fault `a7_rebuild_publishes_cached_identifiers` then passed, because old true entries could stand beside fresh twins. I kept the second version, in which every E2 entry carries the mark itself. I also rewrote that fault: it looked up old entries by the value of the fresh one, which the brief's rule allows. It now takes all entries of a span from an older job, and fails.

## Weak points

- After the last rebuild the index under test holds marked values. E1 word numbers are shifted by a constant, which changes no distance between words. For E2 the test also gives the marked name to the product's key function when the plans ask. The true values are checked in every segment before the rebuild.
- The mark proves that all indexed values come from the analysis in that rebuild. That the text was fresh is shown by the reads from the store, not by a mark.
- The selector's result is read from the closure of `renewing`. A renamed variable there makes the test fail loudly.

**Not run:** (a), (b), (c), the full suite, other seeds.

| Changed file | SHA-256 |
| --- | --- |
| `tests/test_t145_db.py` | `a31b1b3b8a261a60c22cd5eb43a9811183f0c2e68958ca82ed7c76868046a5e4` |
| `tests/review_mutants.py` | `70f7ce5257067bf8c9a7032f4274b2902718edd8d0353d9a1a13cd8ed5b0114c` |
