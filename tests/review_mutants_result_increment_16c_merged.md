# Mutant run on the merged 16c tip

- Date: 6 December 2026. Run by Claude (Opus 5.5) under the owner's delegation; Claude-written repair below, for Astra's review.
- Tree: `83e8c3d` (branch `upms-increment-16c-merged`, all five 16c-8 merges), as plain copies; the repair rerun uses `83e8c3d` plus this commit's two test files.
- Driver: `.dev/wip/i16c/m8/mutdriver_merged.py` (adapted from `.dev/wip/c14s/mutdriver.py`: an explicit label list, shards, and the anchor preflight restricted to the selection, since 15 anchors from older increments are stale), launchers `mut.sh` and `mut1.sh`, selection `select.txt` (untracked, like the earlier drivers).
- Control: the whole suite at `1d04652` (`.dev/runs/m20`, 1,723 tests, two failures: T64/V39, repaired in `83e8c3d`, and HC1c, a timeout under load that passes alone) and `.dev/runs/m21` (both modules at `83e8c3d`, all pass).
- Selection (101 mutants): every 16c mutant on `upms/overview.py` and `upms/search.py`, the two source files that two or more of the 16c-8 merges changed; every `upms/db/migrate.py` mutant; and the four mutants re-anchored in `83e8c3d`. Tests run per mutant: the test classes defining its intended tests. **Not run here:** older-increment mutants on those files, and 16c mutants on files a single merge changed (each was run on its branch before review).

| File | Mutants | Killed by an intended test | Other |
| --- | --- | --- | --- |
| `review_mutants_result_increment_16c_merged_shard1.md` | 51 | 50 | `c16c8f_r3_bk6_l0_drops_warning` incidental: the driver attributed its test to `FixtureDateTime`, a class defined inside a string literal in `test_increment16c8e_db.py`, so it ran the wrong class |
| `review_mutants_result_increment_16c_merged_shard2.md` | 50 | 49 | `c16c8c_reused_hub_line_costs_a_hit` survived |
| `review_mutants_result_increment_16c_merged_rerun_bk6.md` | 1 | 1 | the BK-6 mutant rerun with its module: killed by its intended test |
| `review_mutants_result_increment_16c_merged_rerun_x21.md` | 1 | 1 | the X21 mutant after the repair below: killed by the new test |

## The surviving X21 mutant

`c16c8c_reused_hub_line_costs_a_hit` removes the step that drops hub lines taken from retrieval's unused share before any hit when the measured page overflows. It was killed at 16c-8c's own tip (`b251ca3`, rerun in `.dev/rev8cT`) and survived on the merged tip. The only `overview.py` differences between the two trees are 16c-8a's `time_precision` on event lines and 16c-8d's kind and status in coordination renderings: longer lines that leave the first X21 test's measured page within the row estimates, so the overflow branch was no longer reached. Production behaviour did not change; the test had lost its reach.

Repair (tests only): `ContextShares.test_X21_reused_hub_lines_yield_before_any_hit_when_the_measured_page_overflows`. Two hits that fit and a 40-line hub, so the hub reuses retrieval's share; then every page measured after the fixed part carries a surplus equal to what the hub reused, so the first measured page overflows and dropping the reused lines is enough. The page must keep both hits, unshortened (D4 §10.8; X21). Preconditions asserted: both hits placed without the surplus, reuse beyond the quarter, a measured page over the bound. Runs: the class passed three times on the merged code; under the mutant the test failed in both layers in each of three runs (`.dev/logs/x21{f,g,h}-*.log`; the last two at the intended `x21_reason=reused_hub_line_cost_a_hit` assertion; the first, before the assertions were reordered and tagged, at the without-surplus page, which the mutant already cost a hit, and at the hub-size check). Test-construction variants before this one: four (a per-line surplus at the full bound; a bound search, twice, once exhausting the task allowance; three hits) — each failed a precondition on the real code, none was selected on the mutant's outcome.
