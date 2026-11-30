# UPMS Increment 11c (Recovery Fit) Review, Round Four, Claude (Independent for Sol's Code)

29 November 2026 · review by a Claude subagent (AI, Opus 5.5), recorded verbatim by Claude (AI, Opus 5.5) · read-only review record. The code reviewed was written by GPT-6.2 Sol (OpenAI family), so this review is cross-family and counts as independent for the code. It follows round three (`UPMS_Slice_1a_Core_Increment_11c_Claude_Independent_Review_3.md`, sha `e760130c819d1411408d468e11faff70dcee6758c8ebb81bad2b7b979dae3e43`).

**Reviewer:** Claude Opus 5.5 (`claude-opus-5-5`, Anthropic), a Claude subagent. I am Claude reviewing code written by GPT-6.2 Sol (OpenAI family). This review is cross-family and counts as independent for the code.

**What I did and did not do:**
- I edited no repository file, changed no git state and ran no tests.
- I used only read-only `git diff`, `git show`, `git ls-tree`, `git log`, `git status`, `grep`, `sed` and `sha256sum`.
- I ran three small `python3 -I` computations:
  - `tree_digest` recomputed from git objects, following symlinks as `os.walk` does;
  - a byte comparison of the worktree with HEAD;
  - a mapping of the mutant JSONL verdicts to their labels.
- Disclosure: while comparing file lists I wrote two scratch listings, `$TMPDIR/fs.txt` and `$TMPDIR/git.txt`. They are outside the repository. The brief said to create no file, so I report them here.

## Inputs read

**Code** (worktree `.dev/wt11c4`, branch `upms-increment-11c-r4`, HEAD `3d58c86`; `src/` and `tests/` clean and byte-identical to HEAD):
- The whole diff `e3c6b06..3d58c86`: 9 files, +132/−29.
- Read in full at `3d58c86`:
  - `NothingFits` (`delivery.py:124-145`) and its single caller, `Delivery.read` (`delivery.py:300-330`);
  - `history.get`'s page and recovery block (`history.py:92-131`);
  - `overview.pack` (`overview.py:540-650`), `overview.get`'s call setup and scan-expiry path (`:300-444`), `partial_page` and `Line.public`;
  - `reads.fit_page`, `first_page_size`, `later_page_size` and `_minimum_page_size` (`reads.py:164-218`).
- All `NothingFits(` raise sites, by grep:
  - `history.py:127`;
  - `overview.py:435` and `:639`;
  - `deletion.py:390` and `:991`;
  - `coordination.py:794`;
  - `discover.py:446`, `search.py:2046` and `reads.py:575`.
- Tests and docs:
  - the changed tests in `tests/test_increment11c_db.py` (`:600-660`, `:843-877`);
  - `tests/test_overview.py:776-813`;
  - the three new mutants (`tests/review_mutants.py:4994-5012`) and the two re-anchored ones;
  - `tests/review_mutants_result_increment_11c.md`;
  - both README diffs, including the new I-214 Open note (`src/upms/README.md:659`).

**Logs** (`.dev/wt11c4/.dev/wip/s11c/r6/`):
- the header and tail of every `.log`;
- all seven `mutant-*.jsonl`;
- `scoped.sh`, `run-tests.sh`, `run-mutants.sh`, `run-all.sh` and `classified-driver.py`.

**Authority and claims** (main checkout, hashed by me):

| File | SHA-256 |
| --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_68.md` | `e448aef878211790cf590b697f4cba8e8cb12f48c44fe4c6de64dcfd5eb186b1` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_70.md` | `8dbfe48077d907d21d7cba41d22d69438e0f8501b03427e3b4857ecb40deeb90` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11c_Claude_Independent_Review_3.md` | `e760130c819d1411408d468e11faff70dcee6758c8ebb81bad2b7b979dae3e43` |
| `.dev/runs/s11c6/brief.md` | `664f26399ef34de8e271af66ab01e817dc2d5f2497a6aff4f691fe750ac96d0c` |
| `.dev/runs/s11c6/report.md` | `d0d907cd637f922120e263e4537f7630cdd2e9f2ea994b8cc0a03b6f1cd1d8ff` |

- **D4 read:** §10.10 "Recovery of the other operations" and "A way forward, or why there is none", R-40 and R-41.
- **Evidence read:** the C-10.10-21 row, the Q3-9 references in the diff, and the mutant result file.
- **Not re-read in full:** D4 §10.3, §12.1, §12.6 and §24, and evidence rows C-10.3-22, C-12.1-25 and C-12.6-31. This delta touches none of the code those rows govern beyond the shared `NothingFits.recovery`.

## SERIOUS CHALLENGE

**None.** F-11C-R4-01 below records a tension inside R-41 for one edge case, and routes it to D4 as an optional clarification. R-41's order is unambiguous and the code follows it, so it is not a material contradiction.

## Decision table for `NothingFits.recovery` (falsification item 1)

Notation: `m` is the smallest first page, `L` the smallest page at the current later row, `r` the remaining allowance and `C` the class limit. The code is at `delivery.py:134-145`:
- `later = L if L <= C else 0`;
- escalate if `r < max(m, later)`, with estimate `later if r < later else m`;
- otherwise `page_over_limits` if `m > C or L > C`;
- otherwise offer the restart with estimate `m`.

| # | First page vs `r` | `L` vs `C` | `L` vs `r` | Answer | R-41 check |
| --- | --- | --- | --- | --- | --- |
| 1 | `r < m` | `L ≤ C` | `r < L` | escalate, estimate `L` | Correct. The allowance bullet applies. When `L < m`, estimate `L` is still the amount that lets the held continuation proceed. |
| 2 | `r < m` | `L ≤ C` | `r ≥ L` | escalate, estimate `m` | Correct. This is the literal first-page bullet. Here the continuation was kept out only by an explicit `max_content`. |
| 3 | `r < m` | `L > C` | any | escalate, estimate `m` (no longer `L > C`) | Conforms to R-41's order. See F-R4-01. |
| 4 | `r ≥ m` | `L ≤ C` | `r < L` | escalate, estimate `L` | Correct. This is F-R2-01's repair, kept. |
| 5 | `r ≥ m` | `L > C` | any | `page_over_limits` | Correct. This is F-R3-01's repair: "no permitted page … fits within the class's limits". |
| 6 | `r ≥ m`, `m > C` | `L ≤ C` | `r ≥ L` | `page_over_limits` | Correct. |
| 7 | `r ≥ m`, `m ≤ C` | `L ≤ C` | `r ≥ L` | restart, estimate `m` | Correct, apart from F-R3-03's disclosed residual. |
| 8 | `r` is `None` | any | — | `page_over_limits` if `m > C or L > C`, else restart | Correct. |

**Layer consistency of `later_minimum` at every raise site:**
- **`history.py:127`:**
  - With the index step-down, `need` and `row` are both index figures, and `retry["detail"] = "index"`.
  - Without it, both are at the requested layer, which is the retry's layer.
  - Evidence has no layers.
- **`overview.py:639`:**
  - At `detail != index` with calls, both figures come from the inner index re-pack. The offered `budget_next_calls` are index calls.
  - At `index`, both are measured at index.
- **`overview.py:435`:** `partial_page` packs from `start=0`, so its `later_minimum` is 0 by definition. Dropping it there is correct.
- **`deletion.py:390` and `:991`, `coordination.py:794`:** these have a single layer. The restart re-delivers the same projection.
- **`discover`, `search`, `reads.expand`:** these pass no `later_minimum` (default 0). They are unchanged from what round three reviewed.

## Findings

### F-11C-R4-01 · Low (D4 clarification; not a code defect) · A short allowance at a later row over the class limit buys an approval that delivers nothing new

**Location:** `src/upms/delivery.py:136-140`, case 3 of the table. It is pinned by `tests/test_increment11c_db.py:855-866`.

**Problem:** When `r < m` and `L > C`, the answer is the owner escalation with the first-page estimate. R-41 and C-10.10-21 require exactly this: "where the task allowance … cannot hold the smallest first page, the owner's escalation". But after the approval, the retry falls into case 5 and answers `page_over_limits`. The restart could only re-send rows the agent already holds. That sits uneasily with R-41's "never offers a call that cannot progress". The same tension exists at the first page when `m > C` and `r < m`, which D4 resolves explicitly for `search` ("whatever else keeps the page out").

**Counterexample** (the `oversized_evidence_first_page` fixture):
1. Row 0 is a span page of about 300 tokens. Row 1 is about 6,800 tokens, over the recall limit of 4,000.
2. Set remaining to 1. The continuation answers `escalate` with an estimate of about 300 (line 866).
3. The owner approves 300. The retried continuation answers `page_over_limits` (line 858's behavior). One approval was spent for no new content.

**Bounded repair:** None is due in the code under D4 0.68 as written. For the owner or D4 (optional):
- R-41 could say that at a later page whose row no permitted page or layer can hold within the class's limits, `page_over_limits` precedes the allowance judgment;
- or it could accept the wasted approval as the cost of an allowance-first rule.

In either case, add a note to I-214.

### F-11C-R4-02 · Low (evidence) · The F-R3-04 repair is pinned at unit level only, and its `start` argument has no reverting mutant

**Location:**
- `tests/test_overview.py:776-812`;
- `tests/review_mutants.py:5007-5011`;
- `src/upms/overview.py:634`.

**Problem:**
- `c11c_r6_overview_ignores_later_line` reverts only the `later_minimum=row` on the outer raise. It is killed first by `assertGreater(failure.later_minimum, allowance)` at line 803, an attribute of the exception. The behavioral `recovery(...)` equalities at lines 807-812 follow it.
- The other half of the repair is the inner index re-pack's `start` in place of `0`. No mutant reverts it.
- By my reading, a `start` → `0` reversion would be caught by line 812: the inner `later_minimum` becomes 0, so `recovery(400, 1500)` offers the restart rather than the expected escalation. That was not run.
- The case calls `overview.pack` and `NothingFits.recovery` directly, never `get_overview`, `get_context` or the envelope. The tests README describes it truthfully as "a projection unit test".

**Reachability, for the record:** in real projections the window is wide.
- `Line.public` at index unions the tags of every source, up to `LINE_DEPENDENCY_LIMIT` = 64 sources, each with up to 8 tags.
- Only `partial_page` caps tag characters, at 256.
- So an index line can far exceed L0's 1,500-token limit.

**Counterexample:** a mutation replacing `stale, start, None, "index"` with `stale, 0, None, "index"` at `overview.py:634` reintroduces F-R3-04 for the excerpt fallback. No recorded mutant run shows it killed.

**Bounded repair (optional):** add a mutant `c11c_r6_overview_index_repack_from_zero` with that edit and intended test `test_R3_04_later_overview_and_context_line_controls_recovery`.

### No other findings

- **F-R3-02 step-down (item 2):**
  - The step-down at `history.py:118-126` is now unconditional once `need > limit or row > limit`.
  - `_revisions(..., "index")` yields an empty `Body()`, so every index page is no larger than the full or excerpt page of the same rows. It also carries the same token.
  - So the index answer is never more terminal than the full answer: index `L > C` implies full `L > C`.
  - Its escalation estimate is never larger.
  - It offers an index restart only where the full layer could not fit `min(C, r)`. There the full answer could only escalate or be terminal, and §10.10 lists a fallback to a smaller layer as a permitted recovery.
  - After an approval at the index estimate, a retried full continuation steps down again and gets the index restart. That is one approval and progress.
  - The 150-remaining case asserts exactly the measured index later-page size as the estimate (`test_increment11c_db.py:615-634`).
- **F-R3-04 inner re-pack (item 3):**
  - `need` inside the inner `pack` is `page(end, 0, measure=True)`, independent of `start`, so the first-page figure is unchanged.
  - The offered restart is `budget_next_calls` from `overview.get`, which carries no token, so it starts at the first page (R-40).
  - Passing `start` is validated by `fit_page`'s `0 ≤ start ≤ total` against the same `total`, since `selected` does not depend on `detail`.
  - The fingerprint check is skipped (`expected=None`).
  - The inner call cannot succeed: its bound is 0, and every page carries `DATA_NOTICE`, so `fit_page` always returns `None`. A `ScanExpired` from `check()` propagates as before.

## Disposition of the round-three findings

| ID | Disposition | Basis |
| --- | --- | --- |
| F-11C-R3-01 (Medium) | **Repaired** | See below. |
| F-11C-R3-02 (Low) | **Repaired** | See below. |
| F-11C-R3-03 (Low) | **Repaired by option (a), as disclosure; owner acceptance pending** | See below. |
| F-11C-R3-04 (Low) | **Repaired** | See below. |
| F-11C-R3-05 (Low, evidence) | **Repaired** | See below. |

**F-11C-R3-01: repaired.**
- The guard at `delivery.py:136` is exactly round three's bounded repair. Case 5 now answers `page_over_limits` and case 4 still escalates with `L`.
- `test_R3_01_over_limit_evidence_row_cannot_use_more_allowance` (`:868-877`) puts the allowance at 3,000, between the first page (about 300) and the over-limit row (about 6,800), with 3,000 < 4,000.
- The restored line-866 assertion is `assertLess(estimate, CLASS_LIMITS["recall"])`, the first-page minimum, as recommended.
- Mutant `c11c_r6_escalates_for_over_class_later_row` is killed by FAIL in both tests (shard 4 JSONL).

**F-11C-R3-02: repaired.**
- The step-down is unconditional at `history.py:125-126`.
- Mutant `c11c_r6_history_keeps_full_escalation_estimate` restores the conditional and is killed by FAIL in both history tests (shard 0).

**F-11C-R3-03: repaired by option (a), as disclosure; owner acceptance pending.**
- The I-214 Open note (`src/upms/README.md:659`) is true to the code. The allowance check uses `max(m, L)`, with `L` the current row's page alone. A restart can re-spend earlier rows before the next continuation escalates. This is under R-40's reopen trigger.
- It is stated as open for owner review, not as accepted.

**F-11C-R3-04: repaired.**
- `overview.py:631` and `:637-639` now carry the index later-line size.
- The unit test reaches the window for both operations and both layers. The mutant gap is F-R4-02.

**F-11C-R3-05: repaired.**
- Every r6 log binds src `225c103a…` and tests `655d882b…`: control, overview, coordination, lifecycle, deletion, owner-history, skeleton, restore, focused, anchors, mutants 0-4 and restore0-1. The mutant result file binds the same digests.
- I recomputed `tree_digest` from git objects, following the `src/upms/_hostcheck_tool.py` symlink as `os.walk` does:
  - `3d58c86`: src `225c103a9815bbda…`, tests `655d882b6fe214b7…`, which matches;
  - `e3c6b06`: src `7f55833598ddc41f…`, tests `627718acbf4aaab0…`, which matches round three's figures and validates the method.
- The logs' "HEAD e3c6b06, dirty 8" fits the uncommitted tree. The ninth committed file, the mutant result `.md`, is not part of the digest.
- 74 `c11c_` labels ran (15+15+14+14+14+1+1), each with at least one FAIL on its intended test.

## Regressions checked (item 5)

- **R2 repairs:**
  - R2-01: case 4 is unchanged, and `test_R2_01_evidence_…` is still killed by `c11c_r5_evidence_ignores_later_allowance`. In `test_R2_01_full_history_…`, the remaining-1 estimate is now correctly the index figure (below 1,100).
  - R2-02: the terminal-pair sizing is untouched.
  - R2-03 and R3-05: logs bind digests.
  - R2-04: the preview, status and offer wide-row fixtures have `L ≤ C`, so they are unaffected by the guard. Their mutants are killed (shards 1-3).
- **C01-C08:**
  - The C01 evidence case is `page_over_limits` at ample allowance and an escalation with `m` at remaining 1.
  - The C01 history step-down still holds at ample allowance (`c11c_r4_history_steps_down_only_for_first_page` killed).
  - The other C repairs are untouched by this delta.
- **Overview and context at `start = 0`:** `later_page_size` returns 0, so first-page behavior is unchanged. The overview control ran 48/48 on the committed tree.
- I found no regression.

## Simplicity (item 6)

- The delta removes machinery: history's two-clause condition is gone, and the guard is one line.
- One small redundancy: `overview.py:631` measures `row` at the richer layer even when the inner index re-pack overwrites it. That is harmless, since `later_page_size` is bounded to at most two page renders.
- Round three's optional `reads.recovery_sizes` helper was not taken. It is still optional.
- No needless machinery was added.

## Recommendation

**PASS for 11c at `3d58c86` against D4 0.68 and evidence 1.70 as written** (conditional on their ratification).
- Every round-three finding is repaired, or for F-R3-03 disclosed for owner decision as round three allowed.
- The recovery decision table matches R-41's order in every combination.
- The logs bind the committed tree.
- F-11C-R4-01 (an optional D4 clarification) and F-11C-R4-02 (an optional mutant) are follow-ups, not blockers.
- Not examined, and to be confirmed separately: a whole-repository suite at `3d58c86`. The only whole-suite log I saw, `.dev/logs/wt11c_split.log`, is for `e3c6b06` in another worktree and was still running.

## Examined and not examined

**Examined:** everything under "Inputs read", the decision table and the digest recomputation.

**Not examined:**
- Test outcomes beyond the logs (I ran none).
- A whole-repository suite at `3d58c86`.
- `test_restore_assembly` internals.
- The `search`, `discover` and `expand` internals beyond their raise sites.
- 11a and 11b code outside this delta.
- The change-map files.
- D4 §10.3, §12.1, §12.6 and §24, and evidence rows C-10.3-22, C-12.1-25 and C-12.6-31, beyond what the delta touches.
- Whether the stand-in tokenizer's sizes in `test_R3_04` match the pinned tokenizer.
- Timing side channels.
- Production, deployment and assembled mode.

## Closing answers

- **Material findings:** F-11C-R4-01 (Low, D4 clarification) and F-11C-R4-02 (Low, evidence), as above. No SERIOUS CHALLENGE. I launched no agents. My tools were the read-only shell and git commands, three small Python computations, and two scratch listings in `$TMPDIR` (disclosed above).
- **Realized results or gate evidence:** I produced none and ran no tests. I reviewed the implementer's realized test and mutant logs, and recomputed the source and test digests of `3d58c86` and `e3c6b06` from git objects. My null envelope is "Examined and not examined" above. Material areas not examined: the whole-repository suite, restore-fixture internals, the `search`, `discover` and `expand` internals, code outside the delta, and production or deployment.
- **Variants:** I evaluated none myself. From the logs and the report, the implementer ran one unmutated source and test state (src `225c103a…`, tests `655d882b…`) for every control and the focused run. They ran 74 mutant labels, each once against that state. The selection criterion was an intended assertion failure on pinned synthetic fixtures. No held-out data exists or was reused. Lineage: `e3c6b06`, then the working tree in `.dev/wt11c4`, committed as `3d58c86`, whose digests match.
- **Accepted D1/D2 authority:** No judgment relied on reinterpreting accepted D1 or D2. I used D4 0.68's §10.10, R-40 and R-41, and evidence 1.70's C-10.10-21, which cite D2 only through D4. I made no search for recorded tensions against D1/D2 and could not reach any such record within this scope. I found none. The only tension I record, F-R4-01, is inside D4's R-41.
