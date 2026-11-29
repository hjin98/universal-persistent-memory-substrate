# UPMS Increment 11c (Recovery Fit) Review, Claude (Independent for Sol's Code)

29 November 2026 · review by a Claude subagent (AI, Opus 5.5), recorded verbatim by Claude (AI, Opus 5.5) · read-only review record. The code under review was written by GPT-6.2 Sol (OpenAI family), so this review is cross-family and counts as independent for the code. The texts it realizes, D4 0.68 and evidence 1.70, are Claude's; their independent review is Astra's.

**Reviewer:** Claude Opus 5.5 (`claude-opus-5-5`, Anthropic). I am reviewing code written by GPT-6.2 Sol (OpenAI family), so this review is cross-family. It is read-only: no file edits, no git state changes, and no tests run.

## Inputs read

**Code:** worktree `.dev/wt11c`, branch `upms-increment-11c`, HEAD `15872cb`. I read the diff `dce85c8..15872cb` (commits `8e463ea`, `2373bb4`, `15872cb`; 25 files, +1690/−159) in full for `src/upms/{deletion,delivery,release,committer,coordination,daemon,overview,history,reads,search,discover,restore_coverage,mcp}.py`, `db/migrate.py` and `db/migrations/0024_preview_release.sql`. I also read the surrounding unchanged code where needed: `purge._execute`, `deletion.Operation`, `Scan`, `fit_page`, `partial_page` and `reads.expand`.

**Tests:** `tests/test_increment11c_db.py` (all of it), the new restore classes in `tests/test_restore_assembly.py`, the diffs to `test_overview.py`, `test_increment11a_db.py`, `test_increment11b_db.py` and `test_coordination.py`, the `c11c_` entries in `tests/review_mutants.py`, `tests/review_mutants_result_increment_11c.md`, `tests/README.md`, and README reading I-214.

**Logs:** `.dev/wt11c/.dev/wip/s11c/r3/*` (tails of every log, and the mutant shard reports) and a listing of `r2`.

**Authority** (main checkout `workplans/active/`; hashes computed by me):

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_68.md` | `e448aef878211790cf590b697f4cba8e8cb12f48c44fe4c6de64dcfd5eb186b1` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_70.md` | `8dbfe48077d907d21d7cba41d22d69438e0f8501b03427e3b4857ecb40deeb90` |
| `UPMS_Owner_Decision_Recovery_Fit_Increment_2026-11-29.md` (D-199) | `ace3c099816ed1ad3957bd892c70bda1d619fbf3044ef6203d2a090e3f5dcf5e` |
| `..._0_62_Change_History.md` to `..._0_68_Change_History.md` | `5f70578a…`, `955cfd73…`, `591bdbf2…`, `56eedc69…`, `0b2a32d2…`, `290875db…`, `2ae24b30…` (hashed only, not read; I used the revision notes inside D4 0.68 instead) |

- **D4 sections read:** §5.2 (release row), §10.3, §10.5, §10.8, §10.10 (all of it), §11.3, §12.1, §12.6, §16 (scan-budget row), §19, and readings R-32, R-33, R-36 to R-41.
- **Evidence 1.70 read:** Q3-9 (a)–(o) with its mutants, and rows C-10.3-21, C-10.3-22, C-10.10-21, C-12.1-25, C-12.6-6, C-12.6-10, C-12.6-31, C-8.4-3 and C-19-8.
- **Implementer files, read as claims:** `.dev/runs/s11c{,2,3}/report.md` (`80e76a93…`, `3cb0ea8f…`, `f2c6ca9d…`). I did not read the briefs (`d3d6bed8…`, `edda435e…`, `cea22981…`) in full.

**Checks I made myself:**
- The tree digest of `src/` at `15872cb` is `15090b41…804d`, which matches the mutant report.
- CM-7, measured with the pinned tokenizer, is 1,858 and 1,884 reference tokens (under 2,000). The procedure prompt is 153.
- The bound task reference `'"'*29+'x'` measures 32 tokens.

These were two small Python computations, not tests.

## SERIOUS CHALLENGE

**None.** Question 5, the overview scan expiry, is answered below. In my reading D4 0.68 already settles the untargeted case. The targeted case is an implementation defect (F-11C-C02), with an optional D4 clarification. It is not an upstream defect the code cannot fix.

## Findings

### F-11C-C01 · Medium · A later-page recovery that cannot progress (regression for `get_history`; also `get_evidence`)

**Location:** `src/upms/history.py:114-123`. The same pattern appears at `deletion.py:387` and `:986` and `coordination.py:791`, but their rows are small and bounded, so it matters little there.

**Problem:** `need` is measured on the first page (`page(end, 0)`). The step-down to `index` happens only when that first-page `need` exceeds the class limit or the allowance. Before 11c, the code stepped down whenever `bound == recall` at a layer other than `index`.

**Counterexample:**
1. Take a logical record whose revision 1 is short and whose correction (revision 2) is a whole-revision text larger than 4,000 reference tokens.
2. Call `get_history{logical_id, detail: full}` with no `max_content`. Page 1 holds revision 1 and carries a continuation.
3. Follow the continuation. Revision 2 alone exceeds the recall limit, so `NothingFits`. `need` is page 1's small size, so no step-down: the recovery offered is `{logical_id, detail: full, max_content: 4000, task_ref}`.
4. Following that restarts at page 1, which again cuts before revision 2. The loop repeats, charging page 1 to the task each time, until the allowance runs out, then escalates, and repeats after any approval.

D4 §10.10 and R-41 say to step down to a smaller layer that fits (`index` here), or state `page_over_limits`, and "never offer a call that cannot progress". `get_evidence` has no smaller layer, so a later evidence row over the class limit should be `page_over_limits`. Instead it gets the same restart loop.

**Bounded repair:** When the failing page starts after row 0, also measure the one-row page at the current position (`page(start + 1)` with `first=start`). If it exceeds the class limit:
- `get_history` at a layer other than `index`: step down to `index` (this is the pre-11c behavior, without the continuation token);
- otherwise: `page_over_limits`.

Keep the first-page `need` for the allowance check (R-41 / R-40). Add an RF-1 case for history at `full` with a large second revision, and a mutant that restores the first-page-only test.

### F-11C-C02 · Medium · Targeted coordination `expand` scan expiry reports a false `page_over_limits`

**Location:** `src/upms/overview.py:431` (`0 if revision is not None else bound`), `:434`, and `delivery.py:139`. The behavior is codified in `tests/test_overview.py:497-500` (`test_R4_expired_targeted_expand_returns_only_a_budget_hint`, `detail=index`) and in I-214's row "targeted scan expiry".

**Problem:** For a targeted read the partial page is packed at bound 0, so it never fits. `nf.minimum` is the size of that empty partial page, which is tiny. Then `NothingFits([], minimum=small).recovery()` returns `([], "page_over_limits")`.

**Counterexample:** The fixture in that test: a three-record ownership claim whose relationship pass runs past `SCAN_SECONDS`, requested at `detail: index`. The envelope says `recovery_unavailable{reason: page_over_limits}`, yet nothing was measured over the class limit (the minimum is far below 4,000).

R-41 defines `page_over_limits` as "no permitted page or smaller layer fits within the class's limits". D4 §11.3, with §16's row "Read-time scan budget | Stale and partial lines (§11.3)", sets the scan-budget outcome as lines returned `stale: true, partial: true`.

**Bounded repair (pick one):**
- (a) Serve the targeted read's stale/partial index projection at the real `bound`, as the untargeted path does. That is realizable under §11.3.
- (b) If a targeted expand must never be partial, route a D4 clarification to add a terminal reason for scan exhaustion. Until it is ratified, do not label the condition `page_over_limits`.

Either way, update the test and the I-214 row, and add a mutant.

### F-11C-C03 · Low · A statement timeout during the main snapshot's gap read skips the documented coverage retry

**Location:** `overview.py:384` together with `restore_coverage.required` (`restore_coverage.py:13-17`) and the retry at `overview.py:418-427`.

**Problem:** `Scan.execute` sets `statement_timeout` to the time left in the scan. If the gap query is cancelled, `psycopg.errors.QueryCanceled` (a `psycopg.Error`) becomes `CoverageUnavailable` at once. The `except (ScanExpired, QueryCanceled)` retry, which exists for exactly the case "the main snapshot may have timed out before reading the gap", never runs. Before 11c, that timeout reached the retry.

**Counterexample:** Let the scan deadline fall while `gap_lines` is running. The answer is a terminal `coverage_unavailable`, where an independent 200 ms read could have read the coverage and served the stale/partial page. Existing tests mock `ScanExpired` only, so this path is untested.

**Bounded repair:** In the main snapshot, let `QueryCanceled` propagate (do not wrap it in `required` there). Keep `CoverageUnavailable` for the retry's own failure. Add a test that raises `QueryCanceled` from the first `gap_lines` call.

### F-11C-C04 · Low · Several next calls carry no estimated size

**Location:** `delivery.py:136` (the generic escalation) and the recovery and fallback calls at `deletion.py:327`, `deletion.py:948`, `history.py:123`, `coordination.py:750`, `overview.py:322/327/333` and `daemon.py:1350`.

D4 §10.5 says `next_calls[]` are "each with its estimated content size". Search, discover and event expand state one. The generic `escalate` notice and these recoveries do not, although `minimum` is known.

**Counterexample:** The (o) escalation for `get_history` or a preview carries only `{call, by}`, so the owner has no figure to approve.

**Bounded repair:** Add `estimated_content_ref: minimum` to each (about 8 tokens; it stays within the envelope), and assert it in Q3-9 (a), (l) and (o).

### F-11C-C05 · Low · Migration-24 legacy branches are untested

**Location:** `deletion.py:288-296` (a `delete_preview` result with `binding is None`, or with a binding that lacks `requires_release`) and `deletion.py:582-593` (the confirm path for a pre-24 preview finished after 24). No test touches migration 24 or a pre-24 record.

**Reading:** The branches are safe on reading:
- A preview completed before 24 is served on its binding.
- A preview left incomplete before 24 needs a release made after 24 that names the reference.
- The confirm path recomputes the binding only after proving a release.

They are still unexercised, and no mutant reverts them.

**Bounded repair:** Add one test that sets `deletion_binding` to NULL or to a binding without `actor_session`, and strips `deletion_preview_ref`, on a fixture preview. Cover re-delivery and confirmation, and add mutants that drop the `_released_preview` check.

### F-11C-C06 · Low · Mutant set: injections rather than reversions, and some repairs have no reverting mutant

**Location:** `tests/review_mutants.py` (the `c11c_` blocks).

About a dozen mutants inject a new fault rather than revert the 11c repair:
- `c11c_preview_reference_recommits`, `c11c_r2_preview_schedules_on_replay`, `c11c_r2_cancelled_preview_schedules_on_replay`, `c11c_r2_offer_replay_writes_record`, `c11c_preview_reference_before_accounting`
- `c11c_r3_offer_requires_declarations`, `c11c_r3_containment_before_reference_ownership`, `c11c_r3_terminal_repeats_request`
- `c11c_r3_allowance_before_unreadable_coverage`, which uses an arbitrary `remaining <= 1` threshold matched to the fixture's allowances.

They show the tests are sensitive, not that each repair is necessary. Repairs with no reverting mutant:
- the history step-down condition (which F-C01 shows is wrong and untested);
- the `entry_kind = 'content'` filter in `_admit_offer`;
- dropping the `requires_release` / `_released_preview` check in `referenced_preview`;
- the targeted scan-expiry branch;
- the `explain_access` `page_over_limits` at `index`;
- `release.account`'s `validate` re-raise.

The result table does not say whether each kill was an assertion failure or an error. Every mutant I read would be killed by a behavioral assertion if it ran.

**Bounded repair:** Add the reverting mutants listed, and record failure versus error in the mutant report.

### F-11C-C07 · Low · `explain_access` refusal attribution changed

**Location:** `daemon.py:1318`, `:1331`.

`task` is now `None` until `_budget_task` runs. A refusal raised before it is accounted to the session's default task rather than the named one; that covers an unknown argument, a malformed `session_id`, and a non-id `target`. Before 11c, those refusals were attributed to the named task. NUL and non-UTF-8 references are now refused, which is consistent with the other operations.

**Bounded repair:** Run `_budget_task` first, right after the argument-set check, so every later refusal names the validated task.

### F-11C-C08 · Low · Cleanup and docstrings

- `overview.py:627`: the default `calls` (an index call without `task_ref`) can no longer be reached, since every caller passes `budget_next_calls` or `index`. Remove it, or make it carry `task_ref`.
- `Delivery.envelope_only`'s docstring still says "At a zero content allowance". It now also serves nothing-fits and coverage-unavailable answers.
- With the zero-bound early exit removed, a task with zero remaining still runs the whole build, including a full `search` plan under a held release right, only to escalate. R-41 needs the coverage read first, not the whole assembly. This is an efficiency note, not a conformance defect.
- Cut `get_overview` and `get_context` pages emit no continuation `next_call`; only the token is in the result. This predates 11c, but §10.5 asks for "the cheapest calls that obtain what was left out".

## Answers to the brief's questions

**1. Conformance and site inventory.** I enumerated the sites myself with the grep. Every call site I found is in I-214's table. Each recovery carries `task_ref`, fixed or bounded fields and one reference. None carries a continuation token or an argument list that varies in number, and each restarts at the first page. The tests measure the sent envelope with the pinned tokenizer and find it within 256 tokens. No site is missed, apart from the unreachable default noted in F-C08. The deviations from conformance are F-C01 (a recovery that cannot progress from a later page), F-C02 (a false reason) and F-C04 (missing estimates).

**2. `offer_ref` and `preview_ref`.**
- **`offer_ref`.** The argument set is checked before resolution (`daemon.py:1044`). Binding requires the idempotency principal, a release naming `key_offer_ref` to the caller's principal and session (a size-only recovery release counts), and the offer's own session. Every failure is the same `not_found_or_unauthorized`. Nothing is written but releases. Re-delivered content pages carry `key_offer_ref`, and `_admit_offer` counts content releases only. This is correct.
- **`preview_ref` and migration 24.** The column is nullable, with no backfill, a foreign key to `result_record (result_id, tenant_id)` like `key_offer_ref`'s in 0012, and a partial index. New previews bind at creation with `requires_release`. Older bindings are honored as above (F-C05).
- **Refusals.** Another session, another principal, an unknown reference, a non-preview result, a successful barrier result, or a result missing since restore all get `_absent()`. They are judged before containment, and arguments are judged first.
- **No new state.** There is no request_id, idempotency entry or result record (the test checks state on every page).
- **Tokens.** The confirmation token comes only on `final and issue`. Fresh previews keep `preview_changed`. The cancelled-scheduled route binds through the deletion row, and the requester's caller is also the controller's.
- **Leaks and replay.** I found no confidentiality leak and no path that issues a token for a preview not fully released. Continuations from the original route and the reference route share a selection only for the same result and task, and each page is checked as sent. Repeated tokens are harmless, because `_confirmed(preview_id)` makes confirmation idempotent.
- **Residual edge, no finding:** after a proven restore, a preview that survives while its release from after the cut is lost is refused as unknown. That is conservative and indistinguishable.

**3. Regressions.**
- **`search`:** now carries required restore coverage (`coverage.restore` and text lines, counted in structure). A failed coverage read is now `coverage_unavailable`. `max_content: 0` now gets the `plan_ref` re-issue. The final fallback changed from escalation to `[]` (I believe it cannot be reached).
- **`discover`:** gains restore coverage, a class-limit call at zero, and a forced re-issue from later pages.
- **Coordination `expand`:** at zero or a low `index` limit it now offers `index` at the class limit; scan expiry at `index` is F-C02.
- These all follow R-41 or §14.4 step 4, except F-C02, plus the history regression in F-C01.
- **`explain_access`:** see F-C07. The fallback envelope now states `task_remaining` and, at `index`, gives `page_over_limits` instead of repeating the request.
- **MCP tool definitions:** within budget; I measured 1,858 and 1,884 tokens.

**4. Way-forward precedence (R-41).** The order is implemented as:
1. `CoverageUnavailable`, raised during the build before sizing;
2. the allowance (`NothingFits.recovery`, and the margin-aware `_recovery` for search and discover);
3. the class limits;
4. zero-`max_content` recovery, including search's structure-only re-issue;
5. `page_over_limits`.

The older tests updated for it are 11a D186-5, 11b R4-01 and R4-02, `test_overview` DeadlineFallback, and QualifiedFallback (the last one codifies F-C02).

**5. Overview scan expiry.** D4 0.68 already settles the untargeted case: §11.3 and §16 make scan exhaustion a stale/partial page. `page_over_limits` is right only when the measured partial index page exceeds the limit, which the code does. For targeted coordination `expand`, the code withholds the partial page and labels the result `page_over_limits` without measuring an overflow. That is an implementation defect (F-C02). D4 needs a clarification only if the owner wants targeted reads never to be partial (R-41's reopen trigger, "a terminal reason not listed here").

**6. Tests and mutants.**
- (a)–(o) are realized with oracles derived from D4. The envelope is measured by the test's own pinned-tokenizer counter on the sent bytes; that counter is the same `refsize` code, which `test_skeleton` checks against tiktoken.
- Gaps: F-C01 (no later-page case over the class limit), F-C03 (no `QueryCanceled` case) and F-C05 (no legacy records).
- Mutants: see F-C06. The logs show controls of 70/70 tests (after one 69-test run with a failure) and 101/101, restore 1/1 each, and 51 of 51 mutants killed. The mutant source digest matches `15872cb`.

**7. Other.** The design adds little new machinery: one `minimum` on `NothingFits`, one release column, one by-reference path for each of the two operations. The README and docstrings are truthful, except for the points in F-C08.

## Recommendation

**NO-PASS for 11c at `15872cb` against D4 0.68 and evidence 1.70 as written.**
- F-C01 is a reachable regression that offers a call that cannot progress, contrary to R-41.
- F-C02 states a terminal reason that R-41 defines otherwise, and a test enshrines it.

Both repairs are bounded and local (history.py and overview.py, each with a test and a mutant). With them and F-C03, I would expect a PASS. The Low findings can follow.

Either verdict depends on D4 0.68 and evidence 1.70 being ratified by the owner, binding them by hash. They are still candidates.

## Examined and not examined

**Examined:** everything listed under Inputs.

**Not examined:**
- No tests run (by instruction). I did not verify kill types (failure versus error) or confirm test outcomes beyond the logs.
- The restore-fixture internals (`ReplicaArchiveContinuityBase`).
- `get_context`'s retrieval sub-assembly.
- The code of 11a and 11b outside this diff.
- The change-map files themselves, and the implementer briefs in full.
- Timing side channels of the refusals.
- Production, deployment and assembled mode.

## Closing answers

- **Material findings:** F-11C-C01 and F-11C-C02 (Medium), and F-11C-C03 to F-11C-C08 (Low), as above. No SERIOUS CHALLENGE. I launched no tools or agents beyond read-only shell and the two Python computations named above.
- **Realized results or gate evidence:** I produced none and ran no tests. I reviewed the implementer's realized test and mutant logs as evidence. My null envelope is the "Examined and not examined" section above.
- **Variants:** I evaluated no analysis, pipeline, model or parameter variants. I read the implementer's record of three implementation stages and 51 mutants, as claims; I did not re-evaluate them.
- **Accepted D1/D2 authority:** No judgment here relied on reinterpreting accepted D1 or D2. I used D2 §2 (`C` as memory text) and §7.3 (class limits) only as D4 0.68 cites them, through R-33 and §10.10. I made no search for recorded tensions against D1/D2 and could not reach any such record within this scope. I found none.
