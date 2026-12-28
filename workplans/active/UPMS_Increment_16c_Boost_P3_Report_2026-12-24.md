# Increment 16c, boost piece P3: three search findings (F-CT3-02, F-CT6-02, F-FS7-02)

24 and 25 December 2026. Author: Claude (Opus 5.6), as implementer. Not reviewed. Base: commit `d0a90b4`. Authority: D4 0.85 and evidence 1.89 with Amendments 1 to 6. SSDP: no task assigns a version; the 7.2.1 package was used.

No contract, schema or migration changed. No SERIOUS CHALLENGE is raised.

## 1. What was wrong, and what changed

**F-CT3-02. A search in a contained scope ran the embedding model for nothing.** The search computed the query vector first and looked afterwards whether a scope could use it.

- Now it looks first. If no searched scope has a usable tier A, no model runs. A tier is not usable if the scope is contained, if no processor is eligible, or if the tier is not built.
- One usable scope is enough to compute the vector.
- The search also opened the model's files on every call, only to count tokens for an estimate. It now counts only where the number is used: for `semantic_text` (D4 §10.1 limits it in tokens) and for a task's allowance.
- Each scope still gets its own reason in the coverage, as before.
- If the cap is already spent, the answer still names the stop of the similarity route (`work_budget`). My first version lost this. The regression found it.

**F-CT6-02. The answer gave only the number of spans that n-grams alone serve.** `processing.unprocessed` now also has `n_gram_only_languages`, a sorted list.

- It is taken from the same spans as the count. These are already limited to what the reader may read and to the request's filters.
- `und` is in the list when such spans are counted. So is `zh` when its script is not known to be simplified.
- The names are in the answer's JSON, so they count in its size.
- Other surfaces: `search` is the only one that shows this count. D4 §10.5 asks for the names there. §10.7 asks for a count of unknown structure, not for names. §10.8 and Amendment 6 ask nothing about languages. So nothing else changed.

**F-FS7-02. A narrowing lost the sizes of its unexplored parts when the search used its whole time.**

- *The texts allow a share inside the cap.* D4 §10.7: the final answer lists the unexplored parts with their sizes. D4 §10.3 step 7 and D2 §7.4 set one cap for each build of a response. They do not say who gets the time first. A share outside the cap is not allowed, and I did not add one.
- The counts now run before the search, with at most a quarter of the cap. The search gets what they leave.
- If the counts did not finish, and the search leaves more time than that share, they run once more in that time.
- A stop is named as before: `status: budget_limited`, a skipped part, sizes `unknown`.
- **The quarter is my choice** (`UNEXPLORED_SHARE = 0.25`), a proposed default. No text fixes it.

## 2. What is checked

| Rule | Test |
| --- | --- |
| No model for a contained scope; its reason is named; no absence is stated | `test_contained_restore_db`, BK-4 (the earlier allowance is gone) |
| One usable scope is enough; none means no inference | `test_increment16c6a_db.UsableScope.test_CT3_02_*` |
| The languages are named | `CoverageConditions.test_T60_the_answer_names_the_languages_*` (the held test) |
| No hidden, filtered or analysed language is named; the names count in the size | `CoverageConditions.test_T60_only_languages_of_the_readable_population_*` |
| A search that uses its whole time still states exact sizes | `test_increment11b_db.RepairsThreeSearch.test_FS7_02_a_search_that_uses_*` |
| Counts and search stay in one cap; the share is bounded; a second count only with time left | `RepairsThreeSearch.test_FS7_02_the_counts_and_the_search_*` |

BK-4 allows one opening of the model's files when `upmsd` starts. That is not a search.

### Existing tests that I changed

Please look at these first. Most of them needed an inference although their scope had no tier A.

| Test | Change |
| --- | --- |
| `test_increment11a_db`, F-I11AR2-04 (what the embedding gets) | Tier A is built first |
| `test_increment11e_repair2_db`, R2-05 / X20 (recall over `T`) | Tier A is built first |
| `test_increment11e_repair3_db`, R3-01 (context pages) | Tier A is built first. See finding P3-01 |
| `test_increment16c6a_db`, P-RES (second person) | E1 and tier A are built first |
| `test_increment16c8d_db`, Q4-6 (no copy of the query text) | Tier A is built first |
| `test_increment11a_db`, F-I11AR3-01 (unbuilt tier) | Expected "inference ran"; now expects 0 internal tokens |
| `test_increment11e_repair_db`, F07, and `test_increment11e_repair2_db`, R2-07 (checkpoint text and the model) | The scope is presented as usable. Otherwise the new check alone stops the model, and the test no longer tests the checkpoint's own policy. The old mutant had survived; that showed it |
| `test_contained_restore_db`, BK-4 | Now asserts that no model runs |
| `test_increment11b_db`, R3-01 | Sets the counts' share to 0, so that it still tests the time that the search left. The new tests cover the share |
| `test_increment11b_db`, R3-04 | Checks both ways to complete counts: within the share, and in the time left |

Seven older mutants have new anchors, because their lines moved. Their meaning is the same.

## 3. Measurements

A narrowing over five or six months of synthetic records. The product's own caps applied. The content limit was raised, so that the answer fits one page. Old and new code ran at the same time on 240 large records (961 spans). The host was busy (load 30 to 67 on 32 processors).

| 240 large records, query that matches all | Old code | New code |
| --- | --- | --- |
| Explanation (cap 2 s): sizes of the three months left out | none, 3 of 3 runs | exact (40, 40, 40), 3 of 3 |
| Recall (cap 1 s): the same | none, 3 of 3 | exact, 3 of 3 |
| Time of the counts | stopped at once | 0.08 to 0.11 s |
| Wall time, explanation | 2.35 to 3.57 s | 2.19 to 3.46 s |
| Wall time, recall | 2.22 to 2.31 s | 2.23 to 2.41 s |
| Records evaluated, explanation | 249, 249, 120 | 249, 120, 120 |

Processor time of the whole runs: 219 s old, 216 s new. They include building the store.

With 4,000 small records (16,001 spans) the two versions did not run in the same minutes, so their times do not compare. One full count costs about 1.1 to 1.3 s there. A quarter of 2 s is not enough. In all 3 explanation runs of the query that matches all, the counts stopped and were named, and the sizes stayed `unknown`. For the query that matches nothing, the second count finished in 1 of 3 runs.

F-CT3-02, old against new code, eight searches (tier not built, built, no eligible processor; with and without a match): the whole coverage and the absence statement are the same. Only the internal tokens differ. They are now 0 where no inference ran (before: 2 or 3). This comparison leaves out the new field with the languages and the waiting ages.

## 4. Findings and open points

- **P3-01, not caused by this change.** A default `get_context` page with a scope whose tier A is not built has a fixed part of 508 to 509 reference tokens. The test's limit is 500, a third of the page. The old code gives 509 in the same state. The test never saw it, because it simulated a failing model. The row that names the scope costs about 17 tokens. The changed test measures the state that it measured before. The unbuilt state has no test.
- **P3-02, not caused by this change.** With large records a search overruns its cap, in both versions: about 2 s at orientation (cap 0.2 s), 2.1 s at recall (cap 1 s), up to 3.4 s at explanation (cap 2 s). My repair does not cure this. It is also why the counts run first: time reserved at the end would be used up.
- **F-FS7-02 is repaired only in part.** The counts grow with the store. Beyond roughly 1,500 to 2,000 small records at explanation (estimated from the numbers above), a quarter of the cap is too short, and the answer again says `unknown`. The full size of T159 (100,000 records) stays far out of reach. A cheaper count would help more than a larger share: one narrowing fixes the eligible population three times.
- **The price.** The search gets less time by what the counts use, at most a quarter. If the counts need more than the share but would have fitted in the time after a cheap search, the first attempt is wasted. Some narrowings that finished before may now not finish.
- **Orientation.** The share is 0.05 s. The counts of 240 large records did not fit in it.
- **F-CT3-02, visible differences.** A failure of the model or of its resources no longer appears when nothing could have used the vector. A query over the token limit no longer reports `internal_tokens` there. The scopes' own reasons appear instead.
- `semantic_text` still opens the tokenizer in a contained scope, since D4 §10.1 limits it in tokens. No inference runs.
- **T60 wording.** Evidence and §9.1 speak of `degraded: n-gram only`. The answer uses the two fields of `processing.unprocessed`, not that string. The number of names has no bound in the texts, and I set none.
- **Q4-6 residue.** While its search made no vector, the residue test looked for the vector of the label offer after the search and found one copy in the process. The old code shows the same copy when the test looks for the same vector at the same moment. I did not find out whether the product or the test itself keeps it (P3-03, open). Now the search makes its own vector, as the test intends, and that vector leaves no copy.
- `search.py` line 793 (the age of the oldest waiting span across a clock change) belongs to another piece. I left it alone.

## 5. Runs

TCP only, at `nice 19`. Logs are in the working logs of this piece, not in the tree.

| Run on the final product code | Result |
| --- | --- |
| `test_increment11a_db` | 90 passed |
| `test_increment11b_db`, `test_contained_restore_db`, `test_increment16c6a_db` | 135 passed |
| `test_increment11e_repair_db`, `test_increment11e_repair2_db` | 30 passed |
| `test_increment11e_repair3_db` and `test_increment16c6a_db.AuditReadAccess` | passed (in a run of 23 with `repair2`) |
| `test_increment11e_db`, `test_increment16c8c_db.DiscoverEnvironment`, `test_index_rebuild_db` | passed (in a run of 138; its 3 failures were the fixtures of R2-05 and R3-01, repaired since) |
| `test_increment16c8d_db`, `test_increment16c8f_db`, `test_increment16c8b`, `test_increment16c8c`, `test_index` | 84 run, 17 skipped, 1 failure: the Q4-6 fixture. Repaired; the class `Residue` then passed (4) |

| Run before the last product line changed (the spent cap) | Result |
| --- | --- |
| `test_increment11a`, `test_increment11c_db` | passed |
| `test_increment16c8a_db`, `test_increment16c8b_db`, `test_search_waiting_db`, `test_increment10b_db` | passed, except the socket test below |

Not run here: `test_increment16c8a_db.RetiredNamesMirror.test_S6_offsite_authenticated_log_excludes_names_from_purged_frame` needs a Unix socket, which the sandbox refuses. 39 further tests were skipped in the first round, for the same or their own stated reasons. The full suite was not run. T159 ran at its reduced size of 240 records with the test's own raised cap, and passed.

## 6. Mutants

13 new mutants, in one block with the prefix `p3_`: 5 for F-CT3-02, 3 for F-CT6-02, 5 for F-FS7-02. All 13 fail at an intended assertion. In the first run three named a wrong test and one failed by a crash; these four were corrected and run again.

Older mutants, run again because their anchor, their test or the code under them changed: 22. All fail. `c11e_r1_unchecked_checkpoint_processor` survived at first and fails again after the change to its test. Two (`c11a_r10_inference_unbounded`, `c11a_r11_inference_unbounded_in_execute`) fail with a `TypeError` inside the assertion's comparison, not with an assertion message; I left them.

`--check-anchors`: 2,296 definitions, 0 invalid.

## 7. Questions of the brief

- (a) Material findings: P3-01, P3-02, P3-03 and the limits in section 4. No other agent was launched.
- (b) The work produced test results and timings on synthetic stores. No gate evidence. Examined: the search path, the narrowing, the languages in the coverage, old against new code. Not examined: full-size stores, Unix-socket paths, several readable scopes with unequal tiers beyond one test, the whole suite.
- (c) Variants: two designs for F-FS7-02 were considered (count first; reserve time at the end). One was built. The choice rests on the old code's overrun. One value of the share (0.25) was tried and not tuned. The product code changed once after a result (the spent cap, found by the regression). Test fixtures changed after failures: the changed-test rows above, and in my own new tests the fake clock (once) and the class (once). All data are synthetic; there is no held-out set.
- (d) I relied on D2 §7.4 (accepted, 1.18) for the one cap for each build. I searched this tree's review records, the README readings and the full-size report for tensions. Found: F-11B-R2-03 (Claude review: the counts belong in the engine cap; repaired, and still kept), SC-R10-B (does the cap cover the query embedding, and is it for each build; decided by the owner in D-188, stated in D4 0.85), F-FS7-02 itself (Claude: whether "unknown" satisfies T159 is for the owner of the text). Not reached: records outside this tree.

## 8. Changed files (SHA-256)

| File | SHA-256 |
| --- | --- |
| `src/upms/search.py` | `bdff73417ee5156a231ef4a3ab5925db9d08137679617e081f9e2d91a52d7b9e` |
| `src/upms/README.md` | `e704b27f1e3d9d4bedee8773c43d289e19787a280ab4271f13e17fb07e980ab3` |
| `tests/README.md` | `d740a2b67133b50cb79e1eeb720220ef9263497d254713784b567306d91d1ba7` |
| `tests/review_mutants.py` | `bfc1d1fb1f815149f88002d9d5b944896f3db2b7ea20aca9b7d0d216e1eebe3b` |
| `tests/test_contained_restore_db.py` | `e0604930ec6e4e509debe2151069e535823dd473893d030843704ccdd64b4e6e` |
| `tests/test_increment11a_db.py` | `8ee7cbdc970e18c3bc018c8d4e5cf0f1734d158ef28941ed819134d09a40079a` |
| `tests/test_increment11b_db.py` | `a22d0b4a615055466df885c0ff0fb3109527314fce849cbc5e349ef7825c2fcf` |
| `tests/test_increment11e_repair_db.py` | `4a149d0c2d84bad68ec4ba71b011ad4420fac1fa05470d68b000df62edb84201` |
| `tests/test_increment11e_repair2_db.py` | `044968fe4b07182785013be04dd289b89114ce4df94b38d32a6f06291576c365` |
| `tests/test_increment11e_repair3_db.py` | `339e364fa2b369c692ac4b12cf77556fdb67305c6d860c3b7273376f6d275649` |
| `tests/test_increment16c6a_db.py` | `b73a87aca24c9d086c765b511f41f1898034b135d76a238c5d561f7ea57f7b83` |
| `tests/test_increment16c8d_db.py` | `bf4b3f3f0286b62f97ad5ccf5d5a6c999fae16fc642ac4fbfedf98cb32d5b619` |

