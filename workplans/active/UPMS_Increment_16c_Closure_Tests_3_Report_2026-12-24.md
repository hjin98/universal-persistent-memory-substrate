# UPMS increment 16c: closure tests, part 3 (BULK-1, BK-4, Q4-6, W-4)

- Date: 24 December 2026. Author: Claude (Opus 5.6), as D4 implementer. Not reviewed; the author does not accept it.
- Method: SSDP 7.2.1. Base: export of commit 0b95421.
- Case texts: evidence 1.89 and D4 0.85, with Amendments 1 to 5. The proposed Amendment 6 is not used.
- Only tests, the mutant list and `tests/README.md` changed. `src` and `tools` are identical to 0b95421, compared file by file.

## Result in short

| Case | State |
| --- | --- |
| BULK-1 | Passes, with 1,000 real events per deletion |
| BK-4 | Passes, on the trajectory of BK-3's acknowledged restore. Two points of D4 are open |
| Q4-6 | **One test fails, and should.** The product keeps the last English word of a search in memory (F-CT3-01). The other parts pass |
| W-4 | The scanner and the hook of the whole-suite run are built and proved on a part of the suite. **The scan of the whole suite is still to be run** |

## What each case checks now

**BULK-1** (`tests/test_bulk_delay_db.py`).
- Time moves by an injected database clock. Only the daemon's own purge loop executes a deletion. No stored time is changed with SQL.
- The four plan-selected deletions cover 1,000 events each. They use two sets of 1,000 real events; the second set is previewed again for the third and fourth deletion.
- The first is confirmed again before and after a restart. One second before its hour all 1,000 texts are read and all payload objects exist. After the hour one barrier covers all of them, and the payloads leave.
- The second is cancelled after 30 minutes and never executes. The third ends `cancelled` with `preview_changed` and a fresh preview, because a matching record was added. The fourth executes, and at `execute_at` it is too late to cancel.
- An explicit deletion of three revisions proceeds at confirmation.
- Boundaries, each confirmed separately: a plan that matches 3, exactly 101, and a whole scope of 5 wait and can be cancelled. Exactly 100, and 5 of a larger scope, proceed.

**BK-4** (`tests/test_contained_restore_db.py`).
- The trajectory is BK-3's: archive A, then a deletion, a revoked grant, a tag and no eligible processor; machine and log lost; A restored without a log; the owner acknowledges. All background loops of the daemon run.
- The second person gets `not_found_or_unauthorized`. So does the owner's session for the tagged target and for an absent identity, and the whole answers are equal. Only the readable target gives `scope_contained{restore_id}`.
- The owner's direct entry captures two notes, tagged `und`. The direct search finds both, although the exact index covers neither.
- A record that came back with the restore is deleted again. Before the purge the test finds it on every live surface that can hold it. After the purge it is on none, and the deletion's status agrees.
- An observer sees every call of the language identifier and of the embedding model. There is none during the refusals and the purge, and none when the test tries to start one.
- One scope is reviewed and the other is not. The other stays contained, and so do sessions from before the review.
- In a second test, a review leaves a `restore_unresolved` scope closed, also after a restart. Only the owner's decision on the open log entry opens it.

**Q4-6** (`Residue` in `tests/test_increment16c8d_db.py`, controls in `tests/test_increment16c8d.py`).
- After an abandoned label and after a search, the test looks for the text and its vector in every table of every schema, every file of the cluster and of the instance, every open file, standard error and the process memory. A control test plants a copy in each kind of place on disk and finds it.
- The memory scan runs in a process whose allocator overwrites freed memory. What it finds is therefore live.
- This explains the earlier unexplained copies. The embedded and standalone copies after a search were freed memory; under this allocator only the copy of F-CT3-01 remains. The occasional incomplete scan came from the heap shrinking while it was read; such a scan is repeated.
- The other parts of the case (duplicate key, hidden dependent, quota, full queue) already had tests. I did not change them.

**W-4** (`tests/log_custody.py`, `tests/test_log_custody.py`, hook in `tests/__main__.py`).
- Every `python -m tests` run now records what UPMS writes to standard error, in the run's own process and in its Python children, and the logs of all PostgreSQL servers it starts. It also records every string that clients send and every text that the daemon seals.
- At the end it compares the two and prints one line. If a log holds payload, it names the line and the run fails.
- Payload is a word or three words in a row that the product's own source does not hold, or an unkeyed hash of a text or of a word (MD5, SHA-1, SHA-256, SHA-512, BLAKE2b; hex or Base64).
- One test runs a search this way and must be clean. Another leaks on purpose into the daemon's log, the adapter's log, the log of a child that nobody reads, and the PostgreSQL log. All four are found.

## What stays uncovered

- **W-4, the whole suite.** Run `python -m tests` outside the sandbox. The last lines hold the result. The tests that need Unix sockets, with real daemon, worker and adapter processes, are scanned only there.
- **W-4, limits of the scan.**
  - A single payload word that the product's source also uses is not found, only runs of three. Single words of up to three ASCII letters, plain numbers and UPMS identities are not counted either.
  - Not read: Python children that do not load the test site (`python -I` without the fixture entry, or a stripped environment), native libraries' own messages, the traceback of a thread that dies inside the test process, and a log removed by other means than `shutil.rmtree`.
  - UPMS's recovery log is not part of this scan. S-6 has its own tests for it.
- **BK-4.** The second person is inserted into the canonical tables, and the index that allows only one human is dropped for it. The daemon is driven without its socket. The socket path stays with `CopiedLogCommand` in `test_increment16c8e_db`, which needs Unix sockets. BK-3's non-local processor is not exercised, since this slice has none.
- **BULK-1.** One process, no socket. The cancellation by the requesting session stays in `test_deletion`.
- **Q4-6.** One process, no socket. Files outside the cluster and the instance are searched only if the process has them open. A copy in another encoding than UTF-8, or a vector in another form than those in `vector_forms`, would be missed.

## Places where D4 is open

1. **Does a direct search in a contained scope embed its query?** The product loads the local model and embeds the query text, although no embedding index is available there. D4 §14.6 admits no processor for the scope's content, and §9.2 treats a query as request content. BK-3 says that the local model process loads nothing. The test accepts the query text alone and nothing else. It does not decide the question.
2. **What is served in a `restore_unresolved` scope after its review?** The product refuses everything, also the owner's direct read. D4 §14.4 calls the scope closed; §14.6 serves the owner's direct entry in a contained scope. The test requires the refusal of an agent's read and of the owner's capture. It says nothing about the owner's read.

Neither is raised as a Serious Challenge. Each needs one sentence in D4.

## Findings

**F-CT3-01. The last English word of a search stays in memory (product, not repaired).**
- The analyzer keeps one stemmer per thread (`_LOCAL.stemmer` in `src/upms/analyzer.py`). Its native buffer holds the last word until the same thread stems another one.
- Q4-6 says that the query text is in its encrypted plan and nowhere else.
- Test: `Residue.test_Q4_6_no_last_word_of_a_search_stays_in_memory`. It finds one live copy where none is allowed. It failed in every run since its fixture was corrected.
- The test is not weakened. The whole suite therefore fails at this one test until the product or the text changes.

No defect was found in BULK-1, in BK-4 or in the logs, within what was run.

## Runs

| Run | Result | Duration |
| --- | --- | --- |
| `test_bulk_delay_db` | 5 passed | 544 s |
| `test_contained_restore_db` | 2 passed | 25 s |
| `test_increment16c8d`, `test_increment16c8d_db` | 22 run, 1 failure (F-CT3-01) | 178 s |
| `test_log_custody` | 4 passed, 1 skipped (it leaks on purpose) | 12 s |
| `test_deletion` | 37 passed | 40 s |
| `test_increment16c5_db` | 21 run, 3 skipped | 245 s |
| `test_increment16c8b_db` | 84 run, 16 skipped | 303 s |
| `test_increment16c8c_db.PilotYear` | 1 passed | 436 s |
| `test_increment16c8e_db` | 10 run, 5 skipped | 25 s |
| Anchor check | 2,214 definitions, 0 invalid | |

**The log scan on a part of the suite.** Five runs with the final scanner, together 29 modules or classes and 1,094 tests:

| Modules | Tests | Log lines | Fixture texts | Lines with payload |
| --- | --- | --- | --- | --- |
| Search and overview, daemon, session capture, recovery log (8) | 298 | 23 | 10,700 | 0 |
| `16c8a_db`, `16c8b_db`, BK-4, the scan's own tests (4) | 124 | 55 | 2,992 | 0 |
| Deletion, restore, backup, archive, replica, `16c5`, `16c6`, `16c8e` (10) | 471 | 84 | 103,569 | 0 |
| `16b`, capture, coordination, overview, index (6) | 196 | 30 | 1,971 | 0 |
| `16c8d_db.Residue` (Q4-6) | 5 | 37 | 126 | 0 |

- Seven other tests fail in these runs, in `test_increment16b` (4), `test_increment16c6c_db` (2) and `test_increment16c8a_db` (1). I did not change these files. Six need Unix sockets, which this sandbox refuses. The seventh is `EgressDevelopment` (x32), which also failed in the part 2 report; its cause is not established.
- Before that, an earlier state of the scanner ran over 70 modules and 2,110 tests in four runs. It reported 60 lines. Nine were lines of UPMS's recovery log, which was taken for a server log by its name. The other 51 were time stamps of PostgreSQL that matched a date in a fixture. None held payload.
- That run also had 25 errors in `test_upgrade_image`. For one of its classes I ran the original tests too, and all five of its tests failed there in the same way.

**Mutants.** 13 new with the prefix `o3_`: 4 for BULK-1, 6 for BK-4, 2 for Q4-6, 1 for W-4. Also run: 3 older ones for BULK-1, 3 for BK-4, 5 for Q4-6 and 1 for W-4. Each fails at an assertion of the tests run here. Three older mutants that repeated another edit were removed. Together they cover the wrong behaviours that the texts of BULK-1, BK-4 and W-4 name, and those of Q4-6 about label and query. The mutants for Q4-6's other parts were not run again.

## Required statements

- **Material findings:** F-CT3-01, and the two open places in D4. No other agent worked on this.
- **Realized results.** I produced and ran the results above, on synthetic data and temporary databases. I did not examine Unix sockets, separate daemon and worker processes, the pilot host, any real UPMS service, or a scan after the whole suite.
- **Variants, BULK-1.** One repair of the fixture (a loop that stalled) and one helper changed so that a mutant fails at an assertion. No expectation changed.
- **Variants, BK-4.** About seven states. Most repaired the fixture. Two changed what is asserted after I had seen results: model use by the query text is now allowed and reported as open, and the agent's read in the unresolved scope was added.
- **Variants, Q4-6.** Two states of the main test. The last-word test first passed by luck, because the stemmer had overwritten the ending of the word. I changed the fixture's word, and it failed from then on.
- **Variants, W-4.** Four states of the scanner. The first took UPMS's recovery log for a PostgreSQL log and counted plain dates as payload. Both were changed after I had seen the hits, and each hit was explained first. The third kept its record open, and the Q4-6 scan found it there; the fourth closes it.
- **Selection.** In all cases the text of the case decided, not whether a test passed. Some earlier states were not counted, so these numbers are lower bounds.
- **D1 and D2 tensions.** These tests rely on D4 and evidence 1.89, not directly on D1 or D2. I searched the newest 16c ledger, its closure status, `history/SEMANTIC_EVOLUTION.md` and the review records in `workplans/active` for the four cases and for the stemmer. The ledger lists the gaps closed here. An earlier Astra review already said that switching off the stemmer's cache does not prove how long a text lives. I found no recorded tension with D1 or D2. I did not search the other branches.

## Changed files

| File | SHA-256 |
| --- | --- |
| `tests/log_custody.py` (new) | `9487ada99589578bd56628751286b64db3665dd3032e6806ad24db7f444aa651` |
| `tests/test_log_custody.py` (new) | `e6dcab43389c2d4d2fb13a362d69a551d9c649347010d7556bcf5e0753aa1fdf` |
| `tests/dbclock.py` (new) | `5329217fed88e2a699297d69e36c4f50c820a314da237f1ad1d29a38bab5c83e` |
| `tests/test_bulk_delay_db.py` (new) | `e1b4eaa6b92a1395e3b7ab370646986ab35b182b03d05dd6718d36a7533bd13d` |
| `tests/test_contained_restore_db.py` (new) | `481d5a7c672a984e55550e135d8f159b4efdb8b3450a4c359169eeda510f4a4a` |
| `tests/__main__.py` | `5735cf706ad25df5c3c4fc1a9c03dc2d7485e47380dea7acd0f41a07354ff60f` |
| `tests/test_increment16c8d.py` | `fbd800eca26657e939fe98fddd07867de3c9d5008763efcccc52ed293383ccf6` |
| `tests/test_increment16c8d_db.py` | `b64d80ec59d9471ddedbccb35f9ae1f9bfb51a65c57003a130be0439111ba892` |
| `tests/test_increment16c8b_db.py` | `3c467ab7b0bd5a4268a5aa2b96e358ce28d8c86055cfe72987094e340a093251` |
| `tests/test_increment16c8c_db.py` | `783d672874dfbf8344587b08d36f5d3288e651f3f1abe85f3662e284c1b1c1ab` |
| `tests/test_increment16c8e_db.py` | `e20ca0c2f1e7df5af1ec330db9c13d286113e31b6321f6d14ba609c1fb15b422` |
| `tests/test_increment16c5_db.py` | `20114d7ce0717bde9be0d75ecefc29879b6d8616c34ac24774eeec098e3903d1` |
| `tests/test_deletion.py` | `08ec571c852fa873c7ac7839702fa071a8d580ec7ed6b62030a0fab5f9559e9e` |
| `tests/review_mutants.py` | `7bec713f78f90ba0273020b1831f01ec1f60f2cd6dd0b23434077d374680e72b` |
| `tests/README.md` | `94807e73c72668c98771d2dc3aaf29a7563b1377d4432550bbdb72de0a59b343` |
