# UPMS Review Request: Slice 1a-core Increment 11a, Repairs (Round Four, Claude reviewer)

27 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for a review by a fresh Claude reviewer, read-only. **This review is not independent:** the author and the reviewer are both Claude (AGENTS.md). The owner asked for Claude review rounds while the Codex account's usage refreshes; an independent Codex pass follows before any PASS of record.

**Please review the round-four repairs of increment 11a and decide as stated in §4.** The scope and authority are as in `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a.md`. The findings it answers are in `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_3_Claude_Review.md`: R3-1 to R3-10, with NO-PASS recommended on R3-1, R3-2 and R3-3. Earlier rounds are in `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Astra_Review.md` and `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_Claude_Review.md`. Review the code as if you had not seen it, and falsify rather than confirm.

## 1. What changed

The subject is `94b567a..11141cb` on branch `upms-increment-11a` (worktree `.dev/wt11a`). The commit message of `11141cb` lists the changes.

**In short:**
- **R3-1:** a budget stop ends the window at the last complete block. Hits keyed after it are dropped, and the continuation resumes there (`Outcome.resume`).
- **R3-2:** a part an earlier window left unevaluated for a reason other than a cap is carried in the continuation token (`u`), and the final total is then `unknown`.
- **R3-3:** candidate keys are now `(position, group, revision)` (`_span_key`). A rendering whose source is in the population takes its source's position and group, so the two are generated in one block. Blocks are never cut inside a group. `BLOCK_ITEMS` is 20,000.
- **R3-6:** proposals withheld because their exactness is unknown are counted, named as a skipped `similarity proposals` part and make the similarity status `partial`.
- **R3-8:** coordination matching checks the budget every 256 records.
- **R3-9:** stop parts count coordination records as well as spans.
- **Stated limits:** R3-4, R3-5, R3-10 and the population sort are stated in I-207.
- **R3-7:** continuation walks in tests are bounded; F03 requires the delta-scan stop; N-5 builds E2.
- **R11-1:** BM25 counts each query unit once, by its best-scoring form. Before, a word's folded form and stem both scored, which made an ordering test fail intermittently.

## 2. Results so far

- **11a's tests** at `11141cb`'s tree: 45 tests OK (`.dev/logs/wt11a_t11.log`).
- **The whole suite alone at `11141cb`, then 45 `c11a` mutants in four shards:** running (`.dev/logs/wt11a_unix4.log`, `.dev/logs/m11a9_s*.log`).
- **Earlier:** the whole suite at `94b567a` was stopped at 715 tests with no failure.

## 3. What to falsify

1. **The budget cut (R3-1).** Can any key below the next cursor be left unsearched? Consider a stop in block 0, in the identifier route, in coordination matching, in the similarity route, and a stop while the window is also capped. Is the continuation always issued when something is left, and never when nothing is?
2. **The carried unknown (R3-2).** Does `u` survive every page and window boundary? Can it be set wrongly, so that a complete chain ends `unknown`?
3. **Rendering keys (R3-3).** Can a rendering and its source still land in different windows or blocks? What if the source is outside the population (ineligible, filtered, another scope), or several renderings share one source? Is the cursor comparison still a total order, with no ties?
4. **BM25 units (R11-1).** Are units built correctly for phrases, negations, alternatives and E2 literals? Does any other consumer of the old token set remain?
5. **R3-6 and R3-8.** Do the new coverage entries reach the answer, and are they honest?
6. **Regressions and confidentiality** on every changed path.
7. **Tests and mutants.** Do they discriminate what they claim (`tests/README.md`, the round-four table)?

## 4. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 11a Repairs Review, Round Four (Claude, not independent)`, followed by:
1. your model family and name, the harness and the date;
2. the files and SHA-256 hashes you read;
3. any SERIOUS CHALLENGE;
4. a disposition of R3-1 to R3-10;
5. new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then give your recommendation, **PASS or NO-PASS for increment 11a within its stated scope**; it is not a PASS of record. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
