# UPMS increment 16c: test T145 after review B58 (closing round)

- Date: 26 December 2026. Author: Claude (Opus 5.6), as D4 implementer. Not reviewed; the author does not accept it. Method: SSDP 7.2.1. Base: F117.
- Measure: row and note T145 of evidence 1.89, as Amendment 7 draft 6 (`db5830d0…`, D-222) gives them. Review: `UPMS_Increment_16c_Boost_T145V_P49T_Sol_Review_2026-12-26.md`, F-B58-01 to -04. Its findings on P49T are not part of this piece.
- Only the test and the mutant list changed, not the product.

## Result

- The test has 739 lines, one fewer than before (72 in, 73 out).
- The small part agrees on F117, and so does one trial of part (c). No wrong product answer was found.
- **(a) and (c) stay open** until their full run on the final frozen commit. (a) has not run with this version.

| Finding | Answer | What was done |
| --- | --- | --- |
| -01 | **Repaired, with one limit** | The probe with altered texts is gone. The check is now at the rebuild that is compared. For each published segment, its own job must have read every record from the store, analysed every span and, for E2, asked for the fields. An input that an older job already used does not count; a copy that the job makes for itself does. The job may open no older postings. |
| -02 | **Repaired** | No text is altered, so a worker that checks digests passes. A span may be evaluated more than once. The reason that a completed part gives is no longer judged. |
| -03 | **Repaired for the route; the attempt is a limit** | Each opened body and each span read or judged carries its E1 route, which the evaluator's call names. The original route gets no credit for the source of a rendering. A prune or a lookup counts only by a body that its own route opened. |
| -04 | **Limit, made visible** | The evaluator's own completeness was asserted already (495, 524, 538, 542), and the group stage's completeness for records is added (504). A cut of exact work that the product reports only inside the ranking statistics cannot be told from a ranking gap. The record now counts these gaps for each comparison. |

## Which assertion serves which sentence

Lines of `tests/test_t145_db.py`. Rows of the T145V table that are not named here kept their assertions; only their line numbers moved.

| Sentence of the note | Line |
| --- | --- |
| Agreement: hits per route; exact groups | 501; 514, 516 |
| "Any skipped exact-route input, cut …, or incomplete exact result fails" | 493, 495, 504, 524 |
| "observe a sound prune, use of that segment's postings …, or an exact delta scan" | 533 to 542 |
| "each logical span and representation read or judged for confirmation must be permitted"; cited source | 491 |
| "Observe a fresh, complete rebuild from fidelity inputs" | 735, 737; complete: 624 |
| "Compare exact dictionaries and postings" | 368, 370 |

## Limits

1. **Entries swapped after the work is done.** A rebuild job that reads and analyses everything afresh, and then publishes entries that an older job kept in memory, passes. The published content is the same. Four planted faults of this kind failed on the old probe and pass now: `a7_rebuild_publishes_a_cache`, `a7_rebuild_publishes_cached_identifiers`, `t145u_rebuild_indexes_old_tokens` and `t145u_rebuild_indexes_old_identifiers`. They left the mutant list and are named here. To catch them needs observers on every builder and seal. A cache that saves the reading or the analysis is caught.
2. **An old input that is copied again** after a fresh read in the same job counts as new.
3. **Attempts.** A route that opened a body, discarded it and then decided by something else is seen only if it judges a span that is no candidate, or if a hit or a prune is wrong.
4. **E2 has one route** for originals and renderings. There, the source of a permitted rendering is permitted without telling who examined it.
5. **Exact work hidden in the ranking.** See -04. What the ranking reads is not judged. **For the full-size run: "ranking gaps" in the record must be 0; any other number must be explained before the part is closed.**
6. The fixture has no tags or declarations. That the fields are fresh is seen by the request for them, not by content.
7. The taps name product functions. A worker that reads the store by another function would be refused, and the tap would need its name.

## Runs

Test `88a9bdfb…`, product digest `fe6f4cd7…`, seed 164805, manifest of the small part `0d1e17c4…` (unchanged). Records: small part `d4517dc5…`, part (c) `5e4f4686…`.

| Part | Plans at each comparison | Matches | Prunes | Disagreements | Ranking gaps |
| --- | --- | --- | --- | --- | --- |
| small | 160 | 909 | 1,330 / 1,423 | 0 | 0 |
| (c), one trial | 400 | 1,678 | 6,078 / 6,066 | 0 | 0 |

| Program | New test | Old test (T145V) |
| --- | --- | --- |
| **B58:** the certified rebuild gets cached bytes | fails at 735, in E1 | passes (review) |
| **B58:** the original route reads the cited source | fails, 2 plans | passes (review) |
| **B58 control:** a worker that checks digests | passes | fails (review) |
| `t145w_` a rebuild reuses the texts of E1; of E2 | both fail at 735 | fail in the probe only |
| `t145w_` a rebuild reuses the fields of E2 | fails at 735 | passes |
| `t145w_` the original route judges the source of a rendering | fails, 114 plans | fails, 112 plans |
| `t145w_` the rendering route prunes on what the original route opened | fails, 24 plans | passes |
| control: each member evaluated twice | passes | fails |
| control: a permitted scan gives a reason | passes | fails, 2 plans |
| controls: cited source read and analysed; copy inside the job; ranking gap alone; two retired faults | all pass | not run here |

The review's programs ran with one change: the parameter for the probe is gone. The 40 earlier planted faults that stay (27 `a7_`, 5 `t145u_`, 8 `t145v_`) all fail on this version. They cover each failure that the row names. Two late faults of the exact part also fail with a ranking gap beside them. Anchors: 3,784 definitions, 0 invalid.

## Statements

- **Material findings:** no wrong product answer. F-B58-01 to -03 are confirmed and repaired as stated; -04 stays a limit.
- **Realized results:** I produced and read results on synthetic stores: the small part, one run of (c), 45 planted faults in the list, the four of limit 1, seven controls and two combinations beside them, the three programs of the review, and seven runs of the old test. Not examined: (a), (b), other seeds, the full suite, Unix-socket runs, a real worker process.
- **Variants:** two forms of the test ran, on the same seed, nothing held out. The first checked every rebuild and restored the sets after the ranking. The kept one checks the certified rebuild alone and marks the ranking as a route of its own; it is shorter. By reasoning only, I weighed marks in the values (they hide faults that depend on a value, F-B54-01) and a second text in the store (it is not the ordinary stored text).
- **Tensions:** I relied on D2 1.18 §3.3 through the note. I repeated a text search for §3.3 over the work plans of 25 and 26 December, after the wider one of T145V, and read the search that B58 records. I found no recorded challenge against §3.3. External issues and private records were not reached.

## Files

| File | SHA-256 |
| --- | --- |
| `tests/test_t145_db.py` | `88a9bdfb647a2f4b8b6d2b8d680ec2d2100c7e2da107f0008945090e06f6c305` |
| `tests/review_mutants.py` | `b5485fd9d0471e00b6601e486e3d45d477b3525a547ddc80be0ab1ecaf29dfc8` |

`scratch/` holds the run scripts and is not for merging.
