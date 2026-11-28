# UPMS Review Request: Slice 1a-core Increment 11b (Independent Round Two, Delta)

28 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please re-review the delta since your round one and decide as stated in §3.** Your round one (`workplans/active/UPMS_Slice_1a_Core_Increment_11b_Independent_Astra_Review.md`, sha `fe8f63ffccf4cd744f0e6c73e8b5701f174c4d417cfeae6aee3ef1794d82d15e`) recommended NO-PASS for 11b at `a6662e7` on F-I11B-01 to -03. Claude wrote every change below; **your review is the independent one.** The scope and authority are those of the round-one request (`workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11b_Independent.md`).

## 1. The delta

The subject is `a6662e7..f5386cb` on branch `upms-increment-11b` (worktree `.dev/wt11b`).

| Finding | Repair | Where |
| --- | --- | --- |
| F-I11B-01 | `discover` takes `plan_ref`, a re-issue of a recorded `discover` plan of the caller's session, by itself. It is refused alike for an absent, foreign or other plan, a malformed reference, or one beside filters or a continuation token (`plan_invalid`, `plan_ref`). The recovery is now `upms_discover{plan_ref, max_content, task_ref}`. The reference fits the envelope whatever the filters are, where a copy of them did not. The re-issue counts afresh under a new plan and starts at the first page. **This is not in D4 0.58 §10.7.** It extends D-187's re-issue to `discover`, and is put to the owner for ratification. Judge whether it is the right repair, and whether anything else needs to change with it | `src/upms/discover.py` (`check`, `discover`, `_recovery`), `src/upms/mcp.py`, I-211 |
| F-I11B-02 | A span counts as not embedded in two cases, as `search` counts it (F-I11A-09): no published A segment of the served version covers its position, or the served version excluded its record in `serving.a_unprocessed` | `discover.count` |
| F-I11B-03 | The count checks its deadline every 256 spans, as a `counts` part with its scope. It checks once more at its end on every path, including one that skips the coordination records, as a `counts` part with no scope | `discover.count` |

The tests are in `RepairsAstraOne`, and `RepairsFour`'s recovery test is updated. The claims rows are in `tests/README.md`, under "Astra's independent round one".

## 2. Evidence

| Commit | Run | Result | Log or record |
| --- | --- | --- | --- |
| `f5386cb` | the affected modules; the `c11b_a1_` mutants and one re-anchored | 471 tests OK; 6 of 6 killed by their intended tests | `.dev/logs/i11b_a1_mod.log`, `tests/review_mutants_result_increment_11b_a1.md` |
| `f5386cb` | the whole suite | running when this request was filed; the log ends with `unix exit` and the test count when it is done. Read it if it is complete, and say whether it was | `.dev/logs/wt11b_a1_unix.log` |
| `a6662e7` | the whole suite | stopped unfinished when your findings arrived; no evidence | — |

## 3. What to falsify, and the output

1. Are F-I11B-01 to -03 resolved? Falsify each repair, including your own counterexamples.
2. Is the `plan_ref` re-issue sound? Check:
   - ownership;
   - the plan kind;
   - refusals that read alike;
   - task attribution;
   - envelope fit at the task reference's bound;
   - CM-7.
3. Anything else in the delta.

Return a review record in Markdown, and nothing else, titled `# UPMS Slice 1a-core Increment 11b Review, Independent Round Two (Astra)`. It should have:
- your model and harness;
- the files you read, with SHA-256;
- any SERIOUS CHALLENGE;
- dispositions of F-I11B-01 to -03;
- new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
- **a recommendation: PASS or NO-PASS for increment 11b at `f5386cb` within its stated scope**, under the accepted authority. If the `plan_ref` re-issue needs the owner's ratification, say so, and say whether your recommendation depends on it.

Also answer:
- your material findings, or that you have none;
- whether you produced, ran or reviewed realized results, with your null envelope;
- whether you evaluated more than one variant;
- what you searched for recorded tensions against the relied-on D1 and D2 authority.
