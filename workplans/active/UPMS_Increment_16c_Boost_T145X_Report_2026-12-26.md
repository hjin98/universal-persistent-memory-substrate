# UPMS increment 16c: test T145 after review B61

- Date: 26 December 2026. Author: Claude (Opus 5.6), as D4 implementer. Not reviewed; the author does not accept it. Method: SSDP 7.2.1. Base: F127.
- Measure: row and note T145 of evidence 1.89, as Amendment 7 draft 6 (`db5830d0…`, D-222) gives them. Review: `UPMS_Increment_16c_Boost_T145W_P49U_P33R6_P57_Sol_Review_2026-12-26.md`, F-B61-01 and -02 only.
- Only the test and the mutant list changed, not the product.

## Result

- Both findings were reproduced on the unchanged test first, with the review's two programs rebuilt as planted faults. Both are repaired.
- The small part agrees: 160 plans at each comparison, no disagreement, no ranking gap. No wrong product answer was found.
- **(a) and (c) stay open** until their full run on the final frozen commit. Neither ran with this version, not even as a trial.

| Finding | What was done |
| --- | --- |
| -01 | A read counts for a job when it has succeeded, and the fields of E2 when their last page has arrived. An analysis counts when the job has taken all of it, including the last part of a long span. The identity of a field object no longer matters. |
| -02, attempts | What an attempt opened or analysed counts only if that attempt completes. What one evaluation did pays for no other. |
| -02, confirmation | Each span that the postings selected, and each hit, must be read and analysed to the end by its own route, in the evaluation that selected it. |
| -02, ranking | What the ranking reads is judged like any other read. The evaluator's result is checked for undecided spans by itself, for renderings too. The ranking's own stop and uncounted spans still leave the exact outcome, but the run prints them and the record lists each one with its plan and reason. |

**Removed:** the identity test on the inputs of E2, the ranking as a "route" of its own with its exception, and the separate set of opened bodies. One set now holds what was tried and one what succeeded. **Added:** one tap, on the function that repeats an attempt with a new key lease. The test has 784 lines, 45 more than before (90 in, 45 out).

**Found besides, and repaired:** (1) a selected span could be passed over on the word of an earlier evaluation; (2) a segment under a plan without a positive restriction could be neither looked up nor scanned; (3) a rendering that the evaluator left undecided was not noticed if the search called the result complete. No wrong answer comes from any of them in the product.

## Limits

1. **Equal entries kept in memory (accepted).** A job that reads and analyses everything afresh, and then publishes equal entries of an older job, passes. The postings and hits are compared with the reference independently, so a wrong entry of this store is refused. They cannot show that the fresh inputs produced the published entries. That includes fields that this fixture lacks (tags and declarations) and values that would differ on other data.
2. **The same now holds for the fields of E2.** A job that asks for them afresh and then uses an older job's equal object was refused before and passes now. The review's lawful control cannot be told from it. A job that does not ask, or whose request fails, is refused.
3. **Texts keep the identity test.** An older job's text object is refused, because D4 9.6 ends that copy with its lease. A new copy of an older text, made after a fresh read, passes.
4. **Confirmation is seen for each span,** not for each place in it.
5. **Attempts** are seen where the product repeats them, in `index.renewing`. A repeat written elsewhere would need its own tap.
6. **A ranking that reads the text of a published span that is no candidate is refused.** Today's ranking reads waiting spans only.
7. **Ranking gaps** do not fail the test. For the full run they must be none, or each must be explained.
8. E2 has one route for originals and renderings. The taps name product functions.

## Runs

Test `dcc50ea7…`, product digest `69c4cfc2…`, seed 164805, manifest `0d1e17c4…` (unchanged). Record of the small part: `51993c9c…`; 909 matches, 1,330 and 1,423 prunes, ranking gaps none.

| Program | New test | Test of T145W |
| --- | --- | --- |
| **B61 control:** 108 freshly fetched empty fields become one constant | passes | fails, 735 |
| **B61 fault:** an extra read under the ranking (82 reads in this run) | fails, 82 plans | passes (review: 164 reads) |
| `t145x_` a read, or the request for the fields, fails, and copies of older inputs are used (2) | both fail, 780 | both pass |
| `t145x_` an analysis is begun and given up for older entries: E1, E2 (2) | both fail, 780 | both pass |
| `t145x_` the prune, the postings or the places of E2 come from a discarded attempt (3) | fail; 115, 82, 40 plans | all pass |
| `t145x_` a scan after a discarded attempt that opened the postings | fails, 6 plans | passes |
| `t145x_` a hit, or a selected span, is not confirmed again (2) | fail; 79, 7 plans | both pass |
| `t145x_` the ranking reads a published span that is no candidate | fails, 82 plans | passes |
| `t145x_` a rendering is left undecided, and the search calls it complete | fails, 120 plans | passes |
| the same, told only by the ranking's count | fails, 120 plans; the gaps are printed | passes |
| a scan without a positive restriction passes spans over | fails, 7 cases | passes |
| two late faults of the exact part, each beside a ranking gap | both fail | not run again |
| controls: the lease ends after each choice, E1 and E2; one constant for empty fields; a discarded choice whose spans are all judged | all 4 pass | the lease controls pass, the constant fails, the last passes |
| the 7 controls of T145W | all pass | not run again |
| the 4 accepted faults of limit 1 | all pass | not run again |
| limit 2: fields asked for afresh, older equal ones used | passes | fails, 735 |

The 45 earlier planted faults (27 `a7_`, 5 `t145u_`, 8 `t145v_`, 5 `t145w_`) all fail on this version, and so do the 12 new ones in the list. The numbers are lines of the test, or plans (summed over both comparisons).

Anchors: 3,879 definitions, 0 invalid.

## Statements

- **Material findings:** no wrong product answer. F-B61-01 and -02 are confirmed and repaired; the three points above were weaknesses of the test.
- **Realized results:** I produced and read results on synthetic stores: the small part, the planted faults and controls named above, and the review's two programs. Not examined: (a), (b), (c), other seeds, the full suite, Unix-socket runs, a real worker process.
- **Variants:** two forms of the test ran, on the same seed, nothing held out. The first lacked the check of selected spans. I added it because a planted fault that I had thought wrong passed; that program turned out to be lawful and is now a control. The second form is kept, and every number of the new test above is from it.
- **Tensions:** I relied on D2 1.18 §3.3 through the note only. I searched the boost records of 26 December and the acceptance map W22 r2 for challenges that name §3.3, pruning or T145, and read the search that B61 records. I found no recorded challenge against §3.3. External issues and private records were not reached.

## Files

| File | SHA-256 |
| --- | --- |
| `tests/test_t145_db.py` | `dcc50ea7e5feaf38a43ea7288e3e6f36a1a48bb781467c7772569c3e4531745c` |
| `tests/review_mutants.py` | `2a201303b60b69ba3bcb61f544d54156fa97cb407afef74a8d9df4b1306c8988` |

`scratch/` holds the run scripts and is not for merging.
