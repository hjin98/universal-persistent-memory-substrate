# UPMS Review Request: Slice 1a-core Increment 11a, Repairs (Round Three, Claude reviewer)

27 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for a review by a fresh Claude reviewer, read-only. **This review is not independent:** the author and the reviewer are both Claude (AGENTS.md). The owner asked for Claude review rounds while the Codex account's usage refreshes; an independent Codex pass follows before any PASS of record.

**Please review the candidate-window redesign of increment 11a and decide as stated in §4.** The scope and authority are as in `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a.md`. The findings it answers are in `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_Claude_Review.md`: N-1 to N-10, with NO-PASS recommended on N-1, N-2, N-3 and N-5. The first-round findings are in `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Astra_Review.md`. Review the code as if you had not seen it, and falsify rather than confirm.

## 1. What changed

The subject is `596a818..94b567a` on branch `upms-increment-11a` (worktree `.dev/wt11a`). The commit message of `94b567a` lists the changes.

**In short, the candidate windows were redesigned:**
- Candidates are keyed `(commit position, revision)` across every scope.
- Generation runs over the population after the continuation's cursor, in key-ordered blocks of `BLOCK_ITEMS` (2,000) spans and coordination records. A revision is never split across blocks.
- Generation stops after the block that brings the candidates to the cap; what it did not reach is named in coverage.
- The cap applies to each member's combined result. A formula's leaves stop for the work budget only.
- The window keeps the first 200 by key. The continuation carries the last key kept (`c`) and the count released (`n`); no earlier window is evaluated again.
- Proposals are served with the first window only. While generation was cut short, each would-be proposal is checked against the exact plan first (`_exact_elsewhere`).

**Other fixes:**
- **N-4:** `index.Snapshot` checks the budget while fixing eligibility.
- **N-5:** structural members mark coordination records unevaluated.
- **N-8:** the evaluation ordering is recorded and reported.
- **N-9:** later windows compute no query vector.
- **Fast paths:** segments with no population rows are skipped in E1 and E2.

Readings I-207 to I-209 are revised.

## 2. Results so far

- **11a's tests** at the redesigned tree, before the documentation-only changes in `94b567a`: 39 tests OK (`.dev/logs/wt11a_t9.log`).
- **The whole suite alone at `94b567a`, then 39 `c11a` mutants:** running (`.dev/logs/wt11a_unix3.log`, `.dev/logs/m11a8_s*.log`).
- **The whole suite at `596a818`**, before the redesign: stopped at 816 tests with no failure.

## 3. What to falsify

1. **The cursor and blocks.**
   - Is every candidate reached exactly once across windows, for every population layout: segments, a delta, gaps, renderings, several scopes, coordination records and identifiers?
   - Can a key tie, a revision with spans in several scopes, a rendering whose key differs from its source, or a record that becomes ineligible between windows lose or repeat a candidate?
2. **The cap.**
   - Does generation stop at a bounded point?
   - Is the total's status honest?
   - Can the cap still act on a formula's leaves?
3. **Proposals.** Can an exact item still be proposed, or a proposal be wrongly suppressed? What does `_exact_elsewhere` cost, and is it under the budget?
4. **Regressions** from the engine fast paths (`index.py` `_evaluate`, `e2.lookup`): pruning-incident handling, coverage counts and absence.
5. **Confidentiality** on every new path.
6. **Tests and mutants.** Do they discriminate what they claim (`tests/README.md`, round three)?

## 4. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 11a Repairs Review, Round Three (Claude, not independent)`, followed by:
1. your model family and name, the harness and the date;
2. the files and SHA-256 hashes you read;
3. any SERIOUS CHALLENGE;
4. a disposition of N-1 to N-10;
5. new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then give your recommendation, **PASS or NO-PASS for increment 11a within its stated scope**; it is not a PASS of record. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
