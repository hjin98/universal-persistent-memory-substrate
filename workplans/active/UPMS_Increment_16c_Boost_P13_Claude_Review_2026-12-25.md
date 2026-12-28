# UPMS increment 16c, boost piece P13: review · 25 December 2026

**NO-PASS.** One material regression (F-RP13-01) and one material side effect of the new page mark (F-RP13-02).

Reviewer: Claude. Author of the piece: Codex. SSDP 7.2.1. Measured against D4 0.85 and evidence 1.89 with Amendments 1 to 6 and 8. This review accepts nothing. "Before" below means the merged tree with only P13's product changes taken out again.

## Findings, by weight

**F-RP13-01 · material · A search says "a_unbuilt" for a built tier and withholds a true absence.** `src/upms/search.py`, selection before the query vector: `elif not faults[scope]: faults[scope].append(("a_unbuilt", ()))`.
- What goes wrong: a scope whose tier A is built and healthy is reported as unbuilt when none of its A parts covers a span that the request's filters admit. The similarity status becomes `partial`, and the answer no longer states absence. By reading, one such scope among several is enough.
- Two everyday cases, both run before and after:

| Search without a hit, tier A built | Before | With P13 |
| --- | --- | --- |
| No filter | `evaluated`, absence stated | the same |
| Filter that admits nothing in the scope (`languages: de`) | `evaluated`, absence stated | `partial`, `a_unbuilt`, no absence |
| Time filter that admits only a note not yet embedded | `evaluated`, absence stated | `partial`, `a_unbuilt`, no absence |

- Text: D4 §10.4 says "Spans not yet embedded do not make the similarity tier unavailable", and reading R-46 rests on it. The reason itself is false.
- The new test runs the second case but checks only that no embedding tokens were spent.
- Shortest repair: delete the two lines. Tried in a copy: the three rows read as before, still with zero embedding tokens in rows 2 and 3, and the P13 tests of that module pass. Add the assertions on status, reason and absence to `test_P13_empty_missing_and_mixed_parts`, and the waiting case.

**F-RP13-02 · material in a damaged store · The page mark grows with every damaged part, until no hit is served.** `search.py`, `out.replay = {… [[cause, list(ids)] …]}`, carried in the continuation token.
- What goes wrong: the token holds the identity of every damaged A part. One answer with one item, embedding model failing, n parts missing:

| Missing parts | Token, reference tokens (before → P13) | `recall` (limit 6,000) with P13 |
| ---: | --- | --- |
| 0 | 308 → 303 | 1 item |
| 20 | 297 → 1,104 | 1 item, structure 3,439 |
| 80 | 303 → 3,442 | 1 item, structure 5,804 |
| 160 | 308 → 6,584 (seen at `explanation`) | **no item**, `budget_limited`; before: 1 item |

- So a store that lost much of tier A also loses its exact hits, which need no A part. The missing parts were simulated in the catalog; I did not measure how many parts a real scope has. The same mark is issued when every part is missing and no model runs.
- The identities serve only to count parts (`_group_skipped`).
- Shortest repair: carry the number of parts for each reason instead of the identities.

**F-RP13-03 · minor · Page two can name a scope that the caller may no longer read.** `search.py`, branch `vector is None and not unusable`: it lists `faults.items()` from the token without asking whether the scope is still readable. Run: two scopes, model failing, read right on the second withdrawn after page one. Page two leaves the scope out of `effective_scope` but still names it with `processor_ineligible` in the skipped parts and the text. Before, it did not. The caller knew the name from page one, so little is disclosed, but the report says that rights are rechecked. Repair: walk `scopes` and take `faults.get(scope, ())`, as the other branch in effect does; leave the stored mark unchanged, or the page would be refused. Not tried.

**F-RP13-04 · minor · Records with several spans are not tested in the paired count.** The paired count is right by reading: `seen` and `inside` live for the whole scope. But two wrong copies pass all 61 tests of `test_increment11b_db`: one forgets them at each batch and so counts a long record twice; the other credits the narrowing only when a record's first span matches. The report names these properties. Repair: one record with spans in two languages, a patched batch size of 1, a language filter, and exact sizes.

**F-RP13-05 · minor · Two tests can fail or hang on a correct product under load.**
- `test_P13_native_count_timeout…` allows 0.32 s for a nominal 0.2 s and needs the search to finish in what is left of 0.8 s. It passed here at load 25 to 30. A wider margin (cancelled well before the 1.5 s sleep ends) proves the same.
- `terminal_scan` forks a process with threads and waits without a limit. A deadlock in the child would hang the whole suite. Give the wait a limit and kill the child.

**F-RP13-06 · open, older than P13 · `get_context` still loses its next page after indexing.** Run: page one of `get_context` with tier A unbuilt, publish A, continue: one inference, then `position_unsatisfied/context_projection_changed`. The same before P13. F-B4-01 named `search`, so this is not a failure of the repair, but the cause is the same and the report does not say that this way stays open. Needs an owner's decision whether R-28 covers it.

## The five findings that P13 names

| Finding | Judgment |
| --- | --- |
| F-B4-01 | Repaired for `search`. All four hits come, one a page, without inference; waiting counts refresh. Open: F-RP13-02, -03, -06. A window that had a vector is still refused after a publication; D4 §10.3 step 7 says so. |
| F-B4-02 | Repaired. One deadline from the start of the build; statements carry the time left; a late finish is seen; a spent second pass is skipped. The search's own eligibility step was not in question and is unchanged. |
| F-B4-03 | Repaired for missing, keyless and mixed parts, but it brought F-RP13-01. |
| F-B4-04 | Repaired. The scan runs in a fresh process, finds a planted copy, and now checks both vectors after the search. Not weaker than before. |
| F-B4-05 | Repaired. Both cases are walked to the last page. No reason was dropped; only empty fields and the implied tier. |

## Fit with P8 and P10 in `search.py`

- **P8 (key renewal):** fits. Only parts with a body and a live key reach the scan, and a key that ends during the scan is renewed there. The line that turned an unbacked part into `key` moved to the selection with the same result.
- **P10 (result texts):** fits. The merged text is P10's; P13 changes no line of it. The new rows go through the same text function.

## The two SERIOUS CHALLENGES

1. **R-28's closed list: a gap, not a contradiction.** D4 §10.3 step 7 already demands the behavior: a page of a window without a vector "states that window's reason again, without a new inference". R-28 only lists the causes, and "no part can use a vector" is missing. The proposed sentence is sound once F-RP13-01 is repaired; it should add that a scope with nothing to compare is not a skipped one. An owner's step; it need not hold up the code.
2. **Sizes under a stop: a gap in the evidence, not a contradiction.** D1 F-54 and annex R14 item 4 ask for *known* sizes, and D2 §7.4 lets a cap stop the count, so "unknown" with the part seen so far is allowed. D4 §10.7 and T159 say only "with their sizes" and give no expected result for a stopped count. The evidence owner must say what T159 needs to pass. The code's present answer is honest: each cell seen is `unknown`, and each readable scope has an entry.

## What can go

- `count()` and `estimated_t` both test `replay is None`; one is enough. In `unusable = (not selected and replay is None …)` that test is always true.
- `LocalModel.count`'s own tokenizer path: `upmsd` loads the model at its start, so this path runs only where no daemon started it. It then reads and checks the tokenizer file at each call. Harmless; it serves the tests' claim, not a user.
- "root counts" and "narrowed counts" are now one pass and always stop together; two rows say one thing.

## Runs

- P13's and neighbouring tests (`RepairsThreeSearch`, `PublicationWindow`, `SelectedParts`, `UsableScope`, `Residue`, `test_increment11e_repair3_db`, `test_search_waiting_db`): 94 run, 93 passed, 1 skipped (needs Unix sockets).
- Count speed, no time limit, median of the last three of four calls: 332 records 19.5 ms, before 25.4 ms with 335 records.
- Three edits of my own, not the planted ones: reasons of the window forgotten, detected (page two refused); records counted anew at each batch, **not detected**; a narrowing credited only by a record's first span, **not detected** (both in the 61 tests of `test_increment11b_db`; other modules not tried).
- One repaired copy (F-RP13-01).

## Not checked

The author's six edits and time table; the whole suite; large scopes (the count beyond about 330 records); real damage; Unix-socket cases; `T159` at scale; F-RP13-02 with real parts.

## Basis

Searched for recorded tensions: SC-16C8C-01 and reading R-46 (settled), D-188 (one cap), F-FS7-02 (sizes at scale, open), F-11B-R2-03 (shared deadline). Found the two gaps above. Not reached: review originals outside this tree. The ratified annex 6.32 and D2 1.18 were read in the main checkout.

## SHA-256

```
b41e1a51292abcef6fae9c2eb80a35d84d5efd62386a24b945f50dad6fdd3ba3  P13.diff
15cefbc7b8f717b1ecbdac8d55abacc619136cb7f5d9919c2af572be9513d463  UPMS_Increment_16c_Boost_P13_Report_2026-12-25.md
34ad08a147c7748708b2ab7e4268b199666620f63387a4517b73aa23c975f16a  src/upms/search.py (merged)
2b3fedd35381b2a14cb498a09071138fa773ed5dbdc3526dfabd54e43cef5a7f  src/upms/discover.py
53b55943671591c099e4f16a459eec86b8c0db15c29be1923dac9aa00cb1a64a  src/upms/embedding.py
1c4cc5958ecbdbf6ce870ad4d37911dca0435523ca0c13a613c3825ace8c9d46  tests/test_increment16c6a_db.py (merged)
f6b123c79957cd214170cb4fa4ec1949a3003e2f792abfa667b024028636c93d  tests/test_increment11b_db.py
2bdf7bddca90302fb278df18463139b014c0472a999686d0bf55efb53ea8aa32  tests/test_increment16c8d_db.py (merged)
f475959ad3ed124c6ee151bbbbbd9533f6f5e09789c08fe05549efbab8aa3606  tests/test_increment11e_repair3_db.py
98566a51677e740f10ae4884f7b782dc74d072db88ac81fe5baf7e3a25fe04fe  tests/test_search_waiting_db.py
4764226b025e3fd4c5a2cbef92bc0212529c465b95198c020483beea6aee07b2  tests/review_mutants.py (merged)
```
