# UPMS Increment 11c (Recovery Fit) Review, Round Three, Claude (Independent for Sol's Code)

29 November 2026 · review by a Claude subagent (AI, Opus 5.5), recorded verbatim by Claude (AI, Opus 5.5) · read-only review record. The code reviewed was written by GPT-6.2 Sol (OpenAI family), so this review is cross-family and counts as independent for the code. It follows round two (`UPMS_Slice_1a_Core_Increment_11c_Claude_Independent_Review_2.md`, sha `aff6e36f6960c17ebc2d5d9b5c76155f8050930d476ee0bcb6f153a082960f32`).

**Reviewer:** Claude Opus 5.5 (`claude-opus-5-5`, Anthropic), a Claude subagent. I am Claude reviewing code written by GPT-6.2 Sol (OpenAI family), so this review is cross-family and counts as independent for the code.

**What I did and did not do:**
- I edited no repository file, changed no git state and ran no tests.
- I made only read-only shell reads and one `git archive` of `e3c6b06` into `$TMPDIR`, outside the repository.
- I ran two small Python computations: `tree_digest` over that archive and over the worktree, and a mapping of the mutant JSONL verdicts to their labels.

## Inputs read

**Code** (worktree `.dev/wt11c4`, branch `upms-increment-11c-r4`, HEAD `e3c6b06`; `src/` and `tests/` clean):
- The whole diff `3c09d87..e3c6b06`: 10 files, +269/−63.
- Read in full at `e3c6b06`:
  - `history.get`;
  - `reads.{fit_page, page_size, first_page_size, later_page_size, _minimum_page_size}`;
  - `NothingFits`;
  - the `deletion.preview_page` and `status_page` closures;
  - `coordination.offer_result`'s page closure.
- Other recovery sites found by the brief's grep, read around their `NothingFits`:
  - `reads.py:575`, event and coordination `expand`;
  - `discover.py:306-325` and `:420-450`;
  - `overview.py:305-336`, `:405-436` and `:590-638`;
  - `search.py:2040-2115`.
- Tests and docs: the new and changed tests in `tests/test_increment11c_db.py`, the `review_mutants.py` diff, `tests/review_mutants_result_increment_11c.md`, and both README diffs.

**Logs** (`.dev/wt11c4/.dev/wip/s11c/r5/`): the headers and tails of every `.log`, all `mutant-*.jsonl`, and the scripts `scoped.sh`, `run-tests.sh`, `run-all.sh`, `run-mutants.sh` and `classified-driver.py`.

**Authority and claims** (main checkout, hashed by me):

| File | SHA-256 |
| --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_68.md` | `e448aef878211790cf590b697f4cba8e8cb12f48c44fe4c6de64dcfd5eb186b1` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_70.md` | `8dbfe48077d907d21d7cba41d22d69438e0f8501b03427e3b4857ecb40deeb90` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11c_Claude_Independent_Review_2.md` | `aff6e36f6960c17ebc2d5d9b5c76155f8050930d476ee0bcb6f153a082960f32` |
| `.dev/runs/s11c5/brief.md` | `11e6fa018c65ce528ec6cbd2f197e76ed845333b8f8189ce33e7963cf496ea2f` |
| `.dev/runs/s11c5/report.md` | `adcd37ca8c9d756f69dc06eaf13a810ec137e0671f3bc62c4248b7915e757fb6` |

- **D4 read:** §10.10 "Recovery of the other operations" and "A way forward, or why there is none", and R-41.
- **Evidence read:** the Q3-9 (RF-1) row (cases (a)–(o), oracles and mutants), and rows C-10.3-22, C-10.10-21, C-12.1-25 and C-12.6-31.
- **Not re-read in full:** D4 §10.3, §12.1, §12.6 and §24, beyond what those rows cite.

## SERIOUS CHALLENGE

**None.**
- F-11C-R3-01 below breaks R-41's `page_over_limits` bullet and C-10.10-21 as they are written, so it is an implementation defect.
- It came from an imprecise bounded repair in the round-two review, which was a Claude review. Sol implemented that repair literally.
- An optional D4 clarification to R-41 is noted under F-R3-01.

## Findings

### F-11C-R3-01 · Medium · A later row over the class limit now gets an owner escalation that cannot help, where it used to get `page_over_limits` (regression)

**Location:**
- `src/upms/delivery.py:136-141` (`NothingFits.recovery`), reached from:
  - `history.py:128` (evidence, and history when no index step-down is taken);
  - `deletion.py:390` and `:991`;
  - `coordination.py:794`.
- The test codifies the behavior at `tests/test_increment11c_db.py:839`.

**Problem:** `recovery` escalates whenever `remaining < max(minimum, later_minimum)`, and this check runs before the class-limit check. When the later row is over the class limit, no allowance can ever serve it. Escalation is then a call that cannot progress, which R-41's last bullet forbids. Under R-41 as written, the allowance bullet applies only to "the smallest first page", and here the first page fits. That leaves "no permitted page … fits within the class's limits", so the answer must be `page_over_limits`, as C-10.10-21 states ("where none can help … `page_over_limits`"). At `3c09d87` this case was answered with `page_over_limits`.

**Counterexample** (`get_evidence`, the fixture of `test_C01_later_evidence_row_over_limit_is_terminal`):
1. Row 0 is a span whose page is about 300 tokens. Row 1 is a referent mention of about 6,800 tokens, over the 4,000 recall limit.
2. The named task has 3,000 remaining. Call 1 serves `[r0]`, cut. Remaining is now about 2,700.
3. The continuation fails with `need` ≈ 300 and `later_minimum` ≈ 6,800. Since 2,700 < 6,800, the answer is `escalate` with `estimated_content_ref` ≈ 6,800.
4. The owner approves about 4,100 more tokens, and the agent retries. Now `remaining` ≥ `later_minimum`, so the code goes on to `later_minimum > class_limit` and returns `page_over_limits`. The approval bought nothing.

The test at line 839, at remaining 1, now asserts an escalation estimate *greater than* the class limit. That codifies a figure no approval can make servable; before this round it asserted the first-page minimum. No test covers the case `need ≤ remaining < row` with `row > class_limit`, so the mutants cannot see this.

**Bounded repair:** Count the later row in the allowance judgment only when the class limit can hold it.
```python
later = self.later_minimum if self.later_minimum <= class_limit else 0
if remaining is not None and remaining < max(self.minimum, later):
    estimate = later if remaining < later else self.minimum
    ...escalate...
if self.minimum > class_limit or self.later_minimum > class_limit:
    return [], "page_over_limits"
```
This keeps R-41's first-page escalation, which applies whatever else holds, and keeps F-R2-01's repair for rows that fit the class limit.
- Change line 839 back to `assertLess(..., CLASS_LIMITS["recall"])`, which is the first-page minimum.
- Add one evidence case with the remaining allowance between the first page and an over-limit row, expecting `page_over_limits`, and a mutant that drops the `<= class_limit` guard.
- Optional D4 note for R-41: the allowance judgment at a later page also covers the row the page stopped at, when the class limit holds that row.

### F-11C-R3-02 · Low · History's conditional step-down overstates the escalation and is needless machinery

**Location:** `src/upms/history.py:117-127`.

**Problem:** At `start > 0`, the code steps down to `index` only when both `index_need` and `index_row` fit `limit = min(class_limit, remaining)`. Otherwise it keeps the full layer's `need` and `row`, and the escalation states the full row.

**Counterexample:** Full row ≈ 6,800 (over the limit), `index_row` ≈ 200, remaining 150.
1. Neither layer fits, so no step-down happens. The answer escalates with `estimated_content_ref` ≈ 6,800.
2. After an approval of about 200, the retry would step down to index and progress. The owner was asked for roughly 34 times what is needed.

The `start == 0 and index_need < need` clause exists only to keep the old start-0 behavior, so the two paths are inconsistent. An index page is never larger than the full or excerpt page of the same rows, because it carries a subset of their fields.

**Bounded repair:** Restore the step-down that `3c09d87` made whenever it was triggered: when `need > limit or row > limit`, always take `need, row = index_need, index_row` and `retry["detail"] = "index"`. Then let `NothingFits.recovery`, with F-R3-01's guard, choose between escalation, `page_over_limits` and the restart. The `c11c_r5_history_ignores_later_allowance` test still pins the fitting case. Add an assertion that the escalation estimate at remaining 150 is the index figure.

### F-11C-R3-03 · Low · The per-row allowance test is necessary, not sufficient: one restart can still fail to reach the row

**Location:** the same four sites, plus `history.py:128`.

**Problem:** A later-page restart is offered only when an explicit `max_content` on the continuation keeps the row out. The code compares `remaining` with the row alone, but the restart must first send the earlier rows again (R-40).

**Counterexample** (`get_evidence`):
- Row 0 page with token ≈ 300; row 1 alone ≈ 2,900; both rows as the terminal page ≈ 3,150.
- After `[r0]`, the remaining allowance is 3,100. The agent follows the continuation with `max_content: 1000`.
- The answer offers `{item, max_content: 4000, task_ref}`, because 3,100 ≥ 2,900.
- The restart, at bound 3,100, serves `[r0]` only and leaves 2,800. The next continuation escalates.
- So one offered call could not get past row 1. The loop is now bounded to one wasted restart, but at offer time the call "cannot progress" in R-41's sense.

**Bounded repair (pick one):**
- **(a)** The owner accepts this under R-40, whose "restarts observed to exhaust task allowances" is a reopen trigger, and I-214 states it.
- **(b)** At `start > 0`, judge the allowance against the measured size of reaching the row, approximated by `need + row`. When that exceeds `remaining`, escalate.

### F-11C-R3-04 · Low · Overview and context at `index` still restart at the same layer without measuring the later line

**Location:**
- `src/upms/overview.py:328-334`, where an index request with `page_token` gets `index_calls` at the same layer;
- `:625-638`, where only the first-page `need` is passed.

This was not introduced by this delta, and it is outside the four sites F-C01 named. The brief asks for any other site.

**Problem:** A cut overview at `index`, continued, fails at a line larger than `min(LEVEL_LIMITS[level], remaining)`. It is then offered the index restart, which stops at the same line. This is F-R2-01's pattern, and F-C01's pattern when the line is over the level limit.

**Reachability:** Index lines are bounded: metadata only, `LINE_DEPENDENCY_LIMIT` sources, and at most 8 tags of 256 characters per source. So the window is narrow, on the order of the size difference between lines. I could not show a concrete fixture within it without running anything.

**Bounded repair:** In `pack`, at `start > 0`, pass `later_minimum=reads.later_page_size(sizer, start, total, lambda end: page(end, measure=True))` to the `NothingFits` at line 638. Add one test or mutant, or list it as open in I-214.

### F-11C-R3-05 · Low (evidence) · Three control logs ran on an earlier test tree

**Location:** `.dev/wt11c4/.dev/wip/s11c/r5/{overview,coordination,lifecycle}.log`.

**Problem:**
- Their source digest `7f558335…` matches `e3c6b06`, but their test digests are `56b15fb4…` (overview) and `2dcd1756…` (coordination, lifecycle), not the committed `627718ac…`.
- So the report's "final controls 47/47, 20/20, 24/24" did not run on the committed test tree.
- Mitigation: `test_overview.py`, `test_coordination.py`, `test_lifecycle.py` and the modules they import are unchanged in this delta, and none of them imports the changed `test_increment11c_db.py`. The difference is very probably the offer-fixture fix the report describes.

**Bounded repair:** Rerun those three modules at `e3c6b06`. Claude's whole-suite run would also cure this.

### Simplicity

- `_minimum_page_size` is a good single helper for first-page and later-page sizing.
- Each of the four sites repeats the same three lines: `need = first_page_size(...)`, `row = later_page_size(...)`, then `raise NothingFits(..., minimum=need, later_minimum=row)`. One `reads.recovery_sizes(sizer, start, total, page)` returning `(need, row)` would remove that duplication, but it is optional.
- History's two-clause condition is the only needless machinery (F-R3-02).

## Disposition of the round-two findings

| ID | Disposition | Basis |
| --- | --- | --- |
| F-11C-R2-01 | **Repaired, over-broadly** | See below. |
| F-11C-R2-02 | **Repaired** | See below. |
| F-11C-R2-03 | **Mostly repaired** | See below. |
| F-11C-R2-04 | **Repaired** | See below. |

**F-11C-R2-01: repaired, over-broadly.**
- All four sites now pass `later_minimum`. `recovery` escalates when `remaining < max(need, row)`, with the row as the estimate when the row is short. The round-two counterexample now escalates on the first failed continuation.
- History at full steps down only when the index first page and the index row both fit `min(class, remaining)`. That answers the brief's question: yes, it steps down only then, plus the start-0 legacy clause.
- Precedence: coverage, allowance, class limits, zero `max_content`, then `page_over_limits`. It matches R-41 except for the over-limit row (F-R3-01).
- Residuals: F-R3-01 (Medium) is a regression the literal repair introduced. F-R3-02 and F-R3-03 are Low.
- Tests: `test_R2_01_evidence_…` and `test_R2_01_full_history_…` are each killed by FAIL by their mutants `c11c_r5_evidence_ignores_later_allowance` and `c11c_r5_history_ignores_later_allowance`.

**F-11C-R2-02: repaired.**
- When `total - start == 2`, the minimum of `page(start+1)` (with its token) and `page(total)` (without one) is taken. That is exactly the pair `fit_page` tries.
- No non-terminal page is undersized: when three or more rows remain, `page(start+1)` carries its token.
- The unit test checks both the helper and `fit_page`'s agreement with it. Mutant `c11c_r5_later_measurement_ignores_terminal_pair` is killed by FAIL.

**F-11C-R2-03: mostly repaired.**
- Every log begins with HEAD (`3c09d87`, with 9 dirty paths, before Claude committed), the source digest and the tests digest.
- I recomputed `tree_digest` over `git archive e3c6b06`: src `7f55833598ddc41f…`, tests `627718acbf4aaab0…`.
- These match `control-final` (37/37), `deletion`, `owner-history`, `skeleton`, `restore` (38/38), `anchors-final` (1,129 definitions, 0 invalid) and all seven mutant shards.
- The exception is the three logs in F-R3-05.
- Runs were serial and under `MemoryMax=10G`. The mutant shards still run with `UPMS_CONTROL=0`, so the unmutated control is `control-final`.

**F-11C-R2-04: repaired.**
- **Legacy complete binding:** `test_R2_04_complete_legacy_preview_needs_no_reference_release` removes `requires_release`, clears every `deletion_preview_ref` release link, then re-delivers (same items, a confirmation token, no deletion-state change) and confirms. That is exactly what the finding asked for. Mutant `c11c_r5_legacy_complete_requires_reference_release` is killed by FAIL.
- **Later-row sites:** the preview, status and offer tests use wide second rows under a remaining allowance of 1,100. Each of the three per-site mutants (`…preview_ignores_later_row`, `…status_ignores_later_row`, `…offer_ignores_later_row`) reverts a real repair and is killed by FAIL on an assertion. I checked the JSONL-to-label mapping myself.
- **Mutant kills:** all 71 `c11c_` labels have at least one FAIL. `c11c_inspection_continuation_only_in_call` also has one ERROR. `call["tool"]` was changed to `call.get("tool")` so that recovery-shape mismatches fail rather than error. The two re-anchored mutants (`c11c_r4_history_steps_down_only_for_first_page` and `c11c_r4_later_page_not_measured`) still revert the C01 class-limit side.
- **I-214 wording:** it is true to the code. Recovery and fallback calls state the minimum of the page the call starts at, and escalation states "the page that needs more allowance". Its decision-order paragraph also describes F-R3-01's ordering, so the README matches the code but not R-41.

## Regressions checked

- **C01 to C08 repairs:**
  - C01 class-limit step-down still holds whenever `remaining` ≥ the index sizes. The evidence `page_over_limits` case at ample allowance is unchanged.
  - C02, C03, C05, C07 and C08 code is untouched by this delta.
  - C04's estimate is now `estimate`, with its mutant re-anchored and killed.
  - The F-R3-01 regression is the only one found.
- **Unchanged sites:** `search`, `discover`, `expand` and `overview` pass no `later_minimum`, which defaults to 0, so their behavior is unchanged.
  - `search` already measures the current window's item.
  - `discover`'s cells are near-uniform in size, so the R-36 margin covers the difference.
  - `expand` serves a one-character prefix at any later offset.
- **Token issuance during measurement:** calling `page(start+1)` and `page(total)` issues only stateless HMAC tokens, as `first_page_size` already did. The index measurement in history uses tokens whose selection names `full`, which is used for sizing only and never sent.

## Recommendation

**NO-PASS for 11c at `e3c6b06` against D4 0.68 and evidence 1.70 as written** (conditional on their ratification).
- F-11C-R3-01 is a regression against R-41 and C-10.10-21. A reachable over-limit later row, with an allowance between the first page and that row, now gets an owner escalation that no approval can satisfy, where `3c09d87` gave `page_over_limits`.
- The repair is one guard in `NothingFits.recovery`, one reverted assertion, one test and one mutant.
- With it, with F-R3-02's simplification (recommended, Low), and with the whole suite passing at the repaired commit, I would expect a PASS. F-R3-03 to F-R3-05 can be follow-ups or owner-accepted.
- If the owner instead reads R-41 as putting allowance before class limits for later rows too, F-R3-01 drops to Low, because it is only a misleading estimate. My recommendation would then be PASS, with F-R3-01 to -05 as follow-ups.

## Examined and not examined

**Examined:** everything under "Inputs read".

**Not examined:**
- Test outcomes beyond the logs (I ran none).
- The full repository suite.
- `test_restore_assembly` internals.
- The `search` and `discover` internals beyond their recovery functions.
- 11a and 11b code outside this delta.
- The change-map files.
- D4 §10.3, §12.1, §12.6 and §24 beyond the rows cited.
- Whether an overview index line can in practice fall inside F-R3-04's window.
- Timing side channels.
- Production, deployment and assembled mode.

## Closing answers

- **Material findings:** F-11C-R3-01 (Medium) and F-11C-R3-02 to -05 (Low), as above. No SERIOUS CHALLENGE. I launched no agents. My tools were read-only shell commands, one `git archive` into `$TMPDIR`, and two small Python computations: the tree digest, and the JSONL-to-label mapping.
- **Realized results or gate evidence:** I produced none and ran no tests. I reviewed the implementer's realized test and mutant logs and recomputed the source and test digests of `e3c6b06`. My null envelope is "Examined and not examined" above. Not examined: test outcomes beyond the logs, the full suite, the restore fixtures, the `search` and `discover` internals, code outside the delta, and production or deployment.
- **Variants:** I evaluated none myself. From the logs and the report, the implementer ran:
  - two unmutated source states: the focused run (src `7e9c5edb…`) and the final source (`7f558335…`);
  - three test-tree states (`c1f98d3d…`, `56b15fb4…` and `2dcd1756…`, then `627718ac…`), revised after `control.log` failed (offer fixture collision, `2 != 1`);
  - 71 mutant labels, each run once against the final source and tests.

  The selection criterion was an intended assertion failure on pinned synthetic fixtures. No held-out data exists or was reused. Lineage: `3c09d87`, then the working tree in `.dev/wt11c4`, committed as `e3c6b06`.
- **Accepted D1/D2 authority:** No judgment relied on reinterpreting accepted D1 or D2. I used D4 0.68's §10.10 and R-41 and evidence 1.70's C-10.10-21, which cite D2 only through D4. I made no search for recorded tensions against D1/D2, could not reach any such record within this scope, and found none.
