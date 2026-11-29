# UPMS Review Request: D4 0.60, Evidence 1.62 and Slice 1a-core Increment 11b (Independent Round Four, Delta)

28 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please re-review the delta since your round three and decide as stated in §3.** Your round three (`workplans/active/UPMS_D4_0_59_Evidence_1_61_Increment_11b_Independent_3_Astra_Review.md`, sha `cc7ca8295dc35aee966784590f96ff44698f8cc947a1c8e7384fd70655f752e0`) recommended NO-PASS for D4 0.59 with evidence 1.61, and for 11b at `304c527`, on F-I11BR3-01 to -04. Claude wrote every change below; **your review is the independent one.** The scope, the authority and the open owner questions are those of the round-three request (`workplans/active/UPMS_Review_Request_D4_0_59_Evidence_1_61_Increment_11b_Independent_3.md`).

## 1. The delta

**The candidates:**

| File | SHA-256 | Change map |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_60.md` | `e87c56c02c6c3924f24b877a8f3166d68d776616a0aa705e38ab172542c3a1be` | `…_0_60_Change_History.md` (4 edits from 0.59) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_62.md` | `f614735403548a28eefbeca99043bbb222f5abec72c481ff5807620bf76804d0` | `…_1_62_Change_History.md` (9 edits from 1.61) |

**The code:** `304c527..20ec19f` on `upms-increment-11b` (worktree `.dev/wt11b`).

| Finding | Repair | Where |
| --- | --- | --- |
| F-I11BR3-01 | `_recovery` judges the allowance against the one-cell page plus the margin, unclipped, as `search`'s recovery does. The class's limit clips only the `max_content` a re-issue asks for. D4 §10.7 already said so; the code is repaired | `discover._recovery`; `RepairsAstraThree` test 01 |
| F-I11BR3-02 | A continued or re-issued plan's stored filters are judged again, after the plan's identity and ownership, and refused with `plan_invalid{reason: filters}`. The unexplored part offers each call, the root's too, only within the bound. D4 0.60 §10.7 states both | `discover.discover`, `discover.unexplored`; test 02 |
| F-I11BR3-03 | Evidence 1.62 Q3-8 adds: (f) a record committed between a plan and its re-issue, and one embargoed before a second re-issue; (g) a re-issue under another task; (c) the recovery against pages near and over the class's limit; (h) stored filters over the bound. Each has a test, and a mutant except the eligibility step (see `tests/README.md`) | Q3-8, C-10.7-6 to -8; tests 03 |
| F-I11BR3-04 | The boundary test builds raw filters itself, with duplicates and JSON-escaped text, whose normalized JSON measures exactly 256 and exactly 257 pinned reference tokens. It fixes 256 itself. `c11b_a3_request_unchecked` removes the refusal at its consumer | `OwnerD193D194.test_D194_filters_at_the_bound_…` |

## 2. Evidence

| Commit | Run | Result | Log or record |
| --- | --- | --- | --- |
| `6475c9d` (code and tests) | the affected modules; the `c11b_a3_` and `c11b_d19_` mutants and three re-anchored | 478 tests OK (the module log's header reads `6475c9d+wt`, but the tree was clean at that commit); 13 of 14 killed by their intended tests; `c11b_d19_allowance_without_margin` survived, see the next row | `.dev/logs/i11b_a3_mod.log`, `tests/review_mutants_result_increment_11b_a3.md` |
| `20ec19f` (a widened allowance in one test, and the READMEs) | `test_increment11b_db`; the survivor `c11b_d19_allowance_without_margin` | 56 tests OK; the survivor killed | `.dev/logs/i11b_a3b_mod.log`, `tests/review_mutants_result_increment_11b_a3b.md` |
| `20ec19f` | the whole suite | running when this request was filed; its result is at the log's end | `.dev/logs/wt11b_a3_unix.log` |
| `304c527` | the whole suite | stopped unfinished when your round three arrived; no evidence | — |

## 3. What to falsify, and the output

1. Are F-I11BR3-01 to -04 resolved? Falsify each repair, including your own counterexamples.
2. Do D4 0.60 and evidence 1.62 change only what the findings require? Do the change maps replay?
3. Anything else in the delta.

Return a review record in Markdown, and nothing else, titled `# UPMS D4 0.60, Evidence 1.62 and Increment 11b Review, Independent Round Four (Astra)`. It should have:
- your model and harness;
- the files you read, with SHA-256;
- any SERIOUS CHALLENGE;
- dispositions of F-I11BR3-01 to -04;
- new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
- **two recommendations, as in round three:**
  - (a) whether D4 0.60 and evidence 1.62 are fit for the owner to ratify, PASS or NO-PASS;
  - (b) PASS or NO-PASS for increment 11b at `20ec19f` within its stated scope, under the accepted authority with D4 0.60 and evidence 1.62 as ratified. Say what (b) depends on, SC-11B-01 included.

Also answer:
- your material findings, or that you have none;
- whether you produced, ran or reviewed realized results, with your null envelope;
- whether you evaluated more than one variant;
- what you searched for recorded tensions against the relied-on D1 and D2 authority.
