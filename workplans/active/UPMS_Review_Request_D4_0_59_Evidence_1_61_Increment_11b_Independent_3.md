# UPMS Review Request: D4 0.59, Evidence 1.61 and Slice 1a-core Increment 11b (Independent Round Three)

28 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review the two candidates and 11b's delta, and decide as stated in §4.** Your round two (`workplans/active/UPMS_Slice_1a_Core_Increment_11b_Independent_2_Astra_Review.md`, sha `354117da5569587e22368d4fdf0d8c91d5dd9c2c768600ddeb6c4e64818697ac`) found F-I11B-01 to -03 resolved, and recommended NO-PASS under the accepted authority, since D4 0.58 §10.7 has no `plan_ref` for `discover`. Claude wrote everything below; **your review is the independent one.**

## 1. What changed since your round two

**The owner ruled** (`workplans/active/UPMS_Owner_Decisions_Increment_11b_Discover_2026-11-28.md`, sha `21594763d9b53333316278093a5fff9e2b5a7a8a21a3855fa6e9b3c0eacff8f5`), answering Owner Questions 20 §1 and §2 "Ratify as recommended":
- **D-193:** `discover` takes `plan_ref`, as `search` does, as the items of your round-two list.
- **D-194:** caller-supplied filters are bounded at 256 reference tokens as echoed, refused beyond with `plan_invalid{reason: filters}`.

These rule on direction. The texts that state them are candidates until the owner ratifies them by hash.

**The candidates:**

| File | SHA-256 | Change map |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_59.md` | `47975c8489309a8920ea4eb76db60127e94686669285d5ee79c5f9e9d91d82e8` | `…_0_59_Change_History.md` (7 edits from 0.58) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_61.md` | `c46a9ef3940b85e39cc8c6009d5468a1cd564a40eba42ae670afcaa41d7d42a3` | `…_1_61_Change_History.md` (10 edits from 1.60) |

D4 0.59 changes §10.7 (arguments, filters, re-issue, pages, the recovery when no cell fits) and §24 (R-33's stated limit, the new R-38, R-37's shapes). Evidence 1.61 adds case Q3-8 and rows C-10.7-6 to -8, and extends C-10.3-21. Each change map replays its predecessor to its successor byte for byte.

**The code, `423fc9f..304c527`** on `upms-increment-11b` (worktree `.dev/wt11b`):
- `discover.filters_fit` and `FILTER_TOKENS = 256`. `check` refuses larger filters after `plan_ref` is judged.
- `unexplored` offers the merged-filter `upms_discover` call only within the bound; `search` passes its sizer.
- Tests: class `OwnerD193D194`. `RepairsAstraOne`'s recovery test now uses filters at the bound. `RepairsFour`'s over-the-class-limit test lowers the limit, since bounded filters no longer reach it.
- Mutants `c11b_d19_`. I-211 and `tests/README.md` are updated.

**Still open with the owner. Report what depends on these; do not decide them:**
- SC-11B-01, `discover`'s similarity proposals (Owner Questions 17 §1, 20 §3). X31(n) and C-10.7-3 stay unevidenced.
- Owner Questions 19 §3: the other operations' recovery defects (C-10.3-22).

## 2. Authority

- **Accepted-current (D-191):** D1 1.22, D2 1.14, core 6.30 with annexes 6.28 and 6.7, D4 0.58 with evidence 1.60, profile 0.60. 11a is accepted at `fdf9689` (D-192).
- **Directions ruled, text not yet ratified:** D-193, D-194.

## 3. Evidence

| Commit | Run | Result | Log or record |
| --- | --- | --- | --- |
| `423fc9f` | the whole suite | 1,036 tests OK | `.dev/logs/wt11b_a2_unix.log` |
| `304c527` | the affected modules; the `c11b_d19_` mutants and three over changed tests | 474 tests OK; after the fixture fix below, `test_increment11b_db` again, 52 tests OK (`.dev/logs/i11b_d194b_mod.log`); 9 of 9 killed by their intended tests, one on a rerun: `c11b_d19_filters_unbounded` first timed out, since the fixture growing filters to the bound looped without end once the bound was gone; the loop now stops at 64 entries (`tests/review_mutants_result_increment_11b_d194b.md`) | `.dev/logs/i11b_d194_mod.log`, `tests/review_mutants_result_increment_11b_d194.md` |
| `304c527` | the whole suite | running when this request was filed; its result is at the log's end | `.dev/logs/wt11b_d194_unix.log` |

## 4. What to falsify, and the output

1. **D4 0.59 and evidence 1.61.**
   - Do they state D-193 and D-194 completely and correctly, with the items of your round-two list?
   - Are they consistent with the rest of D4, D2 1.14 and core 6.30? Check §10.1's `search` re-issue, §10.3 step 9, §10.10 and readings R-32, R-33, R-36 and R-37.
   - Does any edit change more than the decisions require?
   - Does evidence 1.61 discriminate each new clause? Are Appendix B's counts right?
2. **The code.** Falsify:
   - the bound: the measure, what is measured, and its precedence after `plan_ref`;
   - the refusal before the operation runs;
   - the merged-filter offer;
   - whether any other path offers or accepts `discover` filters over the bound.
3. **The tests and mutants.** Do they discriminate what `tests/README.md` claims?

Return a review record in Markdown, and nothing else, titled `# UPMS D4 0.59, Evidence 1.61 and Increment 11b Review, Independent Round Three (Astra)`. It should have:
- your model and harness;
- the files you read, with SHA-256;
- any SERIOUS CHALLENGE;
- findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
- **two recommendations:**
  - (a) whether D4 0.59 and evidence 1.61 are fit for the owner to ratify, PASS or NO-PASS;
  - (b) PASS or NO-PASS for increment 11b at `304c527` within its stated scope, under the accepted authority with D4 0.59 and evidence 1.61 as ratified. Say what (b) depends on, SC-11B-01 included.

Also answer:
- your material findings, or that you have none;
- whether you produced, ran or reviewed realized results, with your null envelope;
- whether you evaluated more than one variant;
- what you searched for recorded tensions against the relied-on D1 and D2 authority.
