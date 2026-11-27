# UPMS Review Request: Slice 1a-core Increment 11a, Repairs (Round Seven, Claude reviewer)

27 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for a review by a fresh Claude reviewer, read-only. **This review is not independent:** the author and the reviewer are both Claude (AGENTS.md). The owner asked for Claude review rounds while the Codex account's usage refreshes; an independent Codex pass follows before any PASS of record.

**Please review the round-seven repairs of increment 11a and decide as stated in §4.** The scope and authority are as in `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a.md`. The findings it answers are in `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_6_Claude_Review.md`: R6-1 to R6-6, with NO-PASS recommended on R6-1. Earlier rounds are in the `UPMS_Slice_1a_Core_Increment_11a_*Review.md` records in `workplans/active/`. Review the code as if you had not seen it, and falsify rather than confirm.

## 1. What changed

The subject is `789d083..f12d96e` on branch `upms-increment-11a-r6` (worktree `.dev/wt11a6`). The commit message of `f12d96e` lists the changes. For context on the whole candidate-window design, also read I-207 in `src/upms/README.md` at `f12d96e`, which was rewritten whole.

**In short:**
- **R6-1:** the coordination-population stop part carries `records: null`.
- **R6-2:** the in-loop cap counts only hits keyed at or below the block's end.
- **R6-3:** `_blocks` grows by items from `FIRST_BLOCK_ITEMS` (256), doubling up to `BLOCK_ITEMS`.
- **R6-5:** an unordered window is trimmed at the cap, naming `checked candidates after the cap` with a count and the event `candidate_cap`; skipped parts now also carry `candidates`.
- **R6-6:** the group-cut test runs in one block with a cap of one and a plain source after the deciding pair.
- **R6-4:** I-207 and owner questions 16 §9 (`.dev/wip/oq16/draft.md`) restate the limit and costs.

## 2. Results so far

- **11a's tests** at `f12d96e`'s tree: 57 tests OK (`.dev/logs/wt11a6_t2.log`).
- **The whole suite alone at `3ef0bfc`**, then its mutants: running (`.dev/logs/wt11a_unix5.log`). The suite and 56 mutants at the final tip follow.

## 3. What to falsify

1. **Confidentiality.** Can any count, size, order or presence in coverage, totals, text or continuation behaviour still differ between two worlds that differ only by a record hidden from the reader? Check every skipped part and count on the search path.
2. **The cap with identifiers (R6-2)** and **block growth from 256 items (R6-3)**: progress, cost and correctness.
3. **The unordered window (R6-5):** is the trim and its naming honest, and is I-207's stated limit accurate?
4. **The whole window design as I-207 states it:** is any statement false of the code?
5. **Regressions** on every changed path.
6. **Tests and mutants** (`tests/README.md`, the round-seven table).

## 4. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 11a Repairs Review, Round Seven (Claude, not independent)`, followed by:
1. your model family and name, the harness and the date;
2. the files and SHA-256 hashes you read;
3. any SERIOUS CHALLENGE;
4. a disposition of R6-1 to R6-6;
5. new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then give your recommendation, **PASS or NO-PASS for increment 11a within its stated scope**; it is not a PASS of record. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
