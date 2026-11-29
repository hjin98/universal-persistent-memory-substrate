# UPMS Increment 11c Repairs Review, Claude (Independent for Sol's Code), Round Two

29 November 2026 · review by a Claude subagent (AI, Opus 5.5), recorded verbatim by Claude (AI, Opus 5.5) · read-only review record. The code reviewed was written by GPT-6.2 Sol (OpenAI family), so this review is cross-family and counts as independent for the code. It follows round one (`UPMS_Slice_1a_Core_Increment_11c_Claude_Independent_Review.md`, sha `eb305326ea5d91ca20070ebde920bf4ada9243c069c295248624671fe35425be`).

**Reviewer:** Claude Opus 5.5 (`claude-opus-5-5`, Anthropic). The code was written by GPT-6.2 Sol (OpenAI family), so this review is cross-family and counts as independent for the code. I edited no files, changed no git state and ran no tests. I made only read-only shell reads, plus two small Python computations: the tree digest, and a mapping of the mutant verdict JSONL to the mutant labels.

## Inputs read

**Code:**
- Worktree `.dev/wt11c`, branch `upms-increment-11c`, HEAD `3c09d87` (its `src/` and `tests/` are clean).
- I read the whole diff `15872cb..3c09d87`: 14 files, +405/−125.
- Code read in full: `src/upms/{coordination,daemon,deletion,delivery,history,overview,reads,restore_coverage}.py`, both READMEs, `tests/test_increment11c_db.py`, `tests/test_overview.py` and `tests/review_mutants.py`.
- Unchanged code read around the diff:
  - `history.get`, `coordination.offer_result`, `deletion.{referenced_preview,preview_page,_released_preview,Operation.prepare}`;
  - `Delivery.read`, `NothingFits`, `overview.{get,Scan,partial_page,pack}`, `reads.fit_page`;
  - `committer` binding creation, `purge._clean_fields`, `daemon._budget_task`, and migrations 0016 and 0024.

**Tree digest:** I computed `tree_digest("src")` myself, with the same algorithm as `tests/review_mutants.py`. It is `2eb5d7136357e450…` for both `.dev/wt11c` and `.dev/wt11c4`, which matches the mutant report and all ten shard reports.

**Logs:** the logs are in `.dev/wt11c4/.dev/wip/s11c/r4/`; `.dev/wt11c` has no `r4` folder. I read:
- `commands.log`, `run-tests.sh`, `run-mutants.sh`, `classified-driver.py`;
- the tails of every `.log`, the FAIL and ERROR blocks of `related.log` and `control.log`;
- all `mutant-*.jsonl` and `.log` files, file timestamps, and `anchors.log` / `mcp-tokens.log`.

**Prior record and implementer claims** (SHA-256 prefixes):
- the round-one review, `UPMS_Slice_1a_Core_Increment_11c_Claude_Independent_Review.md` (`eb305326…`), read in full;
- `.dev/runs/s11c4/brief.md` (`ad70c958…`) and `report.md` (`ff3056da…`), read as claims;
- `tests/review_mutants_result_increment_11c.md` (`a3b3d635…`).

**Authority** (main checkout, hashed by me):

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_68.md` | `e448aef878211790cf590b697f4cba8e8cb12f48c44fe4c6de64dcfd5eb186b1` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_70.md` | `8dbfe48077d907d21d7cba41d22d69438e0f8501b03427e3b4857ecb40deeb90` |

- **D4 read:** §10.5, §10.10 (all of it), §11.3, §16 (the scan-budget row), §12.6 (preview and re-delivery), R-36 to R-41, and §24's reopen list.
- **Evidence read:** the Q3-9 row (cases, oracles, mutants) and the revision notes for 1.64 to 1.70. I did not re-read §12.1 beyond what Q3-9 and §10.10 cite.

## SERIOUS CHALLENGE

**None.** F-11C-R2-01 below sits between R-41's allowance rule ("cannot hold the smallest first page") and its last bullet ("never offers a call that cannot progress"). Escalation realizes the second without contradicting the first, so it is an implementation defect, with an optional D4 clarification. It is not an upstream defect.

## Disposition of F-11C-C01 to C08

| ID | Disposition | Basis |
| --- | --- | --- |
| C01 | **Repaired as asked** (class-limit case) | See below. |
| C02 | **Repaired** (option a) | See below. |
| C03 | **Repaired** | See below. |
| C04 | **Repaired** | See below. |
| C05 | **Repaired for the NULL-binding branch** | See below. |
| C06 | **Repaired** | See below. |
| C07 | **Repaired** | See below. |
| C08 | **Repaired** | See below. |

**C01, the class-limit case.**
- `reads.later_page_over_limit` (`reads.py:211-213`) measures the one-row page at `start`.
- `history.py:114-128`: full history steps down to `index` when that row is over the limit, then re-checks the index row. `get_evidence` and history at index answer `[]`, which becomes `page_over_limits`.
- The first-page `need` remains the allowance and escalation figure.
- The same check is applied at `deletion.py:389`, `:990` and `coordination.py:792`.
- Tests: `test_C01_history_later_full_row_over_limit_steps_down` (follows the index retry to both revisions) and `test_C01_later_evidence_row_over_limit_is_terminal` (also escalation at remaining 1).
- Mutants `c11c_r4_history_steps_down_only_for_first_page` and `c11c_r4_later_page_not_measured` are killed by FAIL.
- Residuals:
  - the allowance-side analogue is not covered (F-R2-01);
  - an edge at `start == total-2` (F-R2-02);
  - the preview, status and offer sites have neither a test nor a mutant (F-R2-04).

**C02.**
- `overview.py:431-432` passes the real `bound` to `partial_page` for targeted reads.
- On a measured overflow, `NothingFits(index_calls or [])` gives `page_over_limits` only when `minimum > class_limit`, or when no fallback exists.
- The test was renamed. At class limit 4000 it asserts a served stale/partial index page with `content_ref > 0`; at class limit 1 it asserts `page_over_limits`. The I-214 row is updated.
- The reverting mutant `c11c_r4_targeted_partial_forced_to_zero` is killed by FAIL. `c13a_r4_expired_expand_refuses` was re-anchored.

**C03.**
- `restore_coverage.required(..., retry_query_cancel=True)` re-raises `QueryCanceled` in the main snapshot only, so `restore_lines` stays `None` and the independent 200 ms retry runs.
- Every other caller keeps `CoverageUnavailable`.
- Test `test_C03_gap_query_timeout_retries_in_an_independent_snapshot` checks both the order (`["scan", "200ms"]`) and the coverage carried. Mutant `c11c_r4_gap_timeout_skips_retry` is killed.

**C04.**
- `NothingFits.recovery` (`delivery.py:133-142`) adds `estimated_content_ref: minimum` to escalations and to recovery or fallback calls. `explain_access` states 0.
- The shared `recovery()` helper asserts an int ≥ 0 and an envelope of at most 256 tokens. (a), (l) and (o) assert a value > 1.
- Two mutants are killed.
- Note: the figure is the first-page minimum, a lower bound on what the follow-up releases (F-R2-04).

**C05.**
- Test `test_C05_legacy_preview_needs_a_release_then_redelivers_and_confirms`:
  1. NULLs `deletion_binding` and the release links;
  2. checks that both the reference route and confirmation refuse alike, with no change to deletion state;
  3. re-publishes by retrying the original request;
  4. then re-delivers and confirms.
- Two mutants are killed.
- The legacy *complete* binding branch (a binding without `requires_release`, served without a release) is still unexercised (F-R2-04).

**C06.**
- Every reverting mutant the record listed is present (lines 4876-4951) and killed.
- The result file records FAIL or ERROR per test.
- I checked the JSONL myself. Four labels were first killed by ERROR only: `c11c_r2_offer_replay_unaccounted`, `c11c_r3_discover_ignores_margin`, `c11c_r2_offer_replay_writes_record` and `c11c_r3_omits_terminal_reason`. On rerun (`mutant-retry1` to `-3`), each was killed by FAIL, after two mutant corrections (`result.replayed` changed to `by_reference`) and two assertion refinements (`envelope.get(...)`).
- So two round-three "kills" were crashes. That corrects my round-one statement that every mutant would be killed by an assertion.

**C07.** `_budget_task` now runs directly after the argument-set check (`daemon.py:1326`). Test `test_C07_explain_access_refusal_accounts_to_validated_task` and its mutant are killed.

**C08.**
- The unreachable default `calls` is removed (`pack(..., budget_next_calls=())`). The only caller left on the default is `partial_page`, whose `NothingFits` is re-wrapped in `get`. A tuple serializes as `[]`.
- The docstring is fixed. The efficiency note and the continuation `next_call` for overview and context are listed as open in I-214.

## New findings

### F-11C-R2-01 · Medium · A later-page recovery under a short allowance cannot progress

**Location:** `history.py:114-128`, `deletion.py:388-390`, `deletion.py:989-991`, `coordination.py:791-794`, with `delivery.py:133-142`.

**Problem:** The later-page check compares the row at `start` with the **class limit** only. The allowance check compares `remaining` with the **first-page** `need` only. When `need ≤ remaining <` (the one-row page at `start`) `≤ class_limit`, the code offers the first-page restart, which cannot get past `start`.

**Counterexample** (`get_evidence`; `get_history` at full is the same, with the difference noted at the end):
1. Row 0 is a small span, so its page with token is about 300 tokens. Row 1 is a referent mention of about 2,900 tokens and is the last row. The named task has 3,000 remaining.
2. Call 1 has bound 3,000 and returns `[r0]`, cut. Charged 300; remaining 2,700.
3. The continuation's bound of 2,700 is below about 2,950, so `NothingFits`: `need` = 300, and `blocked` is false (2,950 ≤ 4,000). `recovery(2700, 4000)` offers `upms_get_evidence{item, max_content: 4000, task_ref}` with `estimated_content_ref: 300`.
4. Following it re-sends `[r0]` (remaining 2,400), and its continuation fails again. This repeats about eight times, burning the remaining allowance, until remaining < 300 and the code finally escalates.

For `get_history` at full, a step-down to `index` would progress at once, but it is not offered, because neither `blocked` nor `need > remaining` holds. This is the allowance-side twin of F-C01. It contradicts R-41's last bullet ("never offers a call that cannot progress"), and the offer's estimate misleads the agent.

**Bounded repair:** At `start > 0`, also measure `row = page_size(page(start+1))` (with the F-R2-02 terminal fix).
- If `remaining is not None and row > remaining`:
  - for history at a layer other than `index`, step down when the index one-row page fits `remaining`;
  - otherwise, escalate with `estimated_content_ref` = `row`. For example, raise with `minimum = max(need, row)` for the allowance judgment only.
- Add an evidence test and a history-at-full test with remaining between the first page and the later row, each with a mutant that drops the comparison.
- Optional D4 clarification in R-41: an allowance that cannot hold the later row it stopped at also gets the escalation.

### F-11C-R2-02 · Low · `later_page_over_limit` ignores the terminal two-row page

**Location:** `reads.py:211-213`.

**Problem:** `fit_page` (`reads.py:187-194`), when `end == total-1` fails, tries `page(total)`, which carries no continuation token (about 170 tokens). `later_page_over_limit` measures only `page(start+1)` with its token. `first_page_size` handles the same case for `total == 2`.

**Counterexample:** Evidence rows `[r0, r1, r2]`, with `start = 1` and an explicit `max_content: 3000`. `r1` + token > 4,000, but `r1 + r2` without a token ≤ 4,000 (`r2` tiny). The result is a false `page_over_limits`, although the restart at 4,000 plus its continuation would serve `[r1, r2]` through the terminal fallback. For history, it is an unnecessary step-down.

**Bounded repair:** When `start == total-2`, take the minimum of `page(start+1)` and `page(total)`, as `first_page_size` does. Add a unit test of the helper.

### F-11C-R2-03 · Low (evidence) · Test logs are not bound to the committed tree

**Location:** `.dev/wt11c4/.dev/wip/s11c/r4/`.

**Problem:**
- The mutant reports carry the tree digest (`2eb5d713…`, which matches `3c09d87`). The test logs carry none.
- By file timestamps and durations, `11a.log` (about 16:17 to 16:24), `11b.log`, `related.log` and `restore.log` (about 16:17 to 17:05) started before `control.log` failed at 16:21 (C01 evidence ERROR, C05 FAIL, R3 overview FAIL×2) and before `control-final.log` passed at 16:27. So whether they ran the final source cannot be shown.
- `related.log` failed two deadline tests while mutant shards ran concurrently. They passed in isolation, and `related-final` passed 116/116.
- Every mutant shard ran with `UPMS_CONTROL=0` ("control passed, 0 tests"). The unmutated control is therefore the separate `control-final`, `restore` and `terminal-control` / `mutation-controls` runs.

**Bounded repair:** Record the tree digest in each test log. Claude's whole-suite run at `3c09d87` cures this for the verdict.

### F-11C-R2-04 · Low · Residual test gaps and the meaning of the estimate

**Location:** `deletion.py:292-296`, `:389`, `:990`; `coordination.py:792`; `delivery.py:141`.

**Problem:**
- A legacy complete binding (present, with no `requires_release`) is served and confirmed without a release, and no test covers it.
- The new later-row checks at preview, status and offer have no test or mutant. The rows there are small, so the impact is low.
- `estimated_content_ref` on a restart at `max_content: 4000` states the first-page minimum, while the call may release up to 4,000. D4 §10.5 calls it the "estimated content size".

**Bounded repair:** Add one fixture with a binding that lacks `requires_release`, and one mutant per later-row site. Either state in I-214 that the figure is the first page's measured minimum, or route a D4 wording note.

## Regressions checked (none found beyond the above)

- **`NothingFits.recovery` precedence** is unchanged (escalation, then class limit, then calls, then `page_over_limits`), with only the estimate added.
- **Targeted partial page.** It is index-only, has no continuation token (`enumerated` is set) and carries restore coverage. It is charged and validated through `_accounting_check`. Untargeted behavior is unchanged.
- **`deletion` scoping.** The `class_limit` hoist has no shadowing; `build` never assigns it.
- **Calling `page(start+1)`** issues HMAC tokens only, with no state, as `first_page_size` already did.
- **Refusal order in `explain_access`.** With both an invalid `task_ref` and a non-id `target`, the refusal is now `plan_invalid{task_ref}` instead of `not_found_or_unauthorized`. This matches the other operations and leaks nothing.
- **CM-7** measures 1,858 and 1,884 tokens (log). The anchor check reports 1,122 definitions and 0 invalid anchors.

## Recommendation

**NO-PASS for 11c at `3c09d87` against D4 0.68 and evidence 1.70 as written.**
- F-C01 to F-C08 are repaired as their bounded repairs ask.
- F-11C-R2-01 is a reachable offer of a call that cannot progress, the same R-41 defect class as F-C01, which round one graded Medium and blocking. Its repair is local: one comparison per site, two tests and a mutant. With it, and with the whole suite passing, I would expect a PASS.
- If the owner instead reads R-40's accepted restart cost ("restarts observed to exhaust task allowances" is only a reopen trigger) as covering this case, F-R2-01 drops to Low, and my recommendation would be PASS with F-R2-01 to -04 as follow-ups.

Either verdict depends on the owner ratifying D4 0.68 and evidence 1.70, which are still candidates, and on the whole suite passing at `3c09d87`, which Claude is running.

## Examined and not examined

**Examined:** everything under Inputs.

**Not examined:**
- Test outcomes beyond the logs (I ran no tests).
- Whether the earlier `11a`, `11b`, `related` and `restore` logs ran the final source (F-R2-03).
- `test_restore_assembly` internals and the restore-mutant fixtures.
- `search` and `discover` beyond their estimate fields.
- The 11a and 11b code outside this diff.
- The change-map files.
- D4 §12.1 in full.
- Timing side channels.
- Production, deployment and assembled mode.

## Closing answers

- **Material findings:** F-11C-R2-01 (Medium) and F-11C-R2-02 to -04 (Low), as above. No SERIOUS CHALLENGE. I launched no agents. My tools were read-only shell commands and two small Python computations (the tree digest, and the JSONL-to-label mapping).
- **Realized results or gate evidence:** I produced none and ran no tests. I reviewed the implementer's realized test and mutant logs and recomputed the source digest. My null envelope is the "Examined and not examined" section: test outcomes beyond the logs, the restore fixtures, search and discover internals, code outside the diff, and production or deployment are not examined.
- **Variants:** I evaluated none myself. From the logs, the implementer ran 68 mutant executions over 66 distinct mutated sources for 64 labels:
  - four labels were rerun after seeing ERROR-only kills (two mutant corrections and two assertion refinements);
  - the tests themselves were revised after a failing control (`control.log` to `control-final.log`);
  - the selection criterion was an intended assertion failure on the pinned synthetic fixtures;
  - no held-out data exists or was reused;
  - lineage: baseline `15872cb`, then the working tree in `.dev/wt11c4`, committed as `3c09d87`.
- **Accepted D1/D2 authority:** No judgment relied on reinterpreting accepted D1 or D2. I used D4 0.68's §10.10 and R-40/R-41, which cite D2 §2 and §7.3 only through D4. I made no search of recorded tensions against D1/D2, could not reach any such record within this scope, and found none.
