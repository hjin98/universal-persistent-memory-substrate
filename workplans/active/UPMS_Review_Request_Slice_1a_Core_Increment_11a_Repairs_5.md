# UPMS Review Request: Slice 1a-core Increment 11a, Repairs (Round Five, Claude reviewer)

27 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for a review by a fresh Claude reviewer, read-only. **This review is not independent:** the author and the reviewer are both Claude (AGENTS.md). The owner asked for Claude review rounds while the Codex account's usage refreshes; an independent Codex pass follows before any PASS of record.

**Please review the round-five repairs of increment 11a and decide as stated in §4.** The scope and authority are as in `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a.md`. The findings it answers are in `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_4_Claude_Review.md`: R4-1 to R4-8, with NO-PASS recommended on R4-1, R4-2 and R4-3. Earlier rounds are in `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Astra_Review.md`, `..._Repairs_Claude_Review.md` and `..._Repairs_3_Claude_Review.md`. Review the code as if you had not seen it, and falsify rather than confirm.

## 1. What changed

The subject is `11141cb..3ef0bfc` on branch `upms-increment-11a` (worktree `.dev/wt11a`). The commit message of `3ef0bfc` lists the changes.

**In short:**
- **R4-1:** a budget stop collects the keys the stop block left undecided (`unevaluated()`: an exact execution's `unevaluated_spans`; otherwise the block's refs minus `evaluated` and `matches`; and the coordination record where matching stopped). The window keeps every group before the smallest undecided key and resumes there. When even the first group after the cursor is undecided, the window keeps what it checked, is budget-limited and offers no continuation.
- **R4-2:** identifiers are resolved before generation. After any stop, hits keyed past the generation frontier (the last key generation covered) are dropped; a later window finds them again.
- **R4-3:** a window's cursor is the end of its last kept group (`group_end`); the cap trim never cuts inside a group unless one group alone exceeds the cap. An untrimmed capped window resumes at the frontier.
- **R4-5:** a BM25 unit is an atom's paths; it scores by its best path, summing the best form at each position.
- **R4-6:** every skipped part carries `records` and `chunks`, and every similarity status `withheld_as_exact_elsewhere` (null where they do not apply).
- **Stated limits** in I-207: R4-4, R4-7 and the R3-8 connection residue.

## 2. Results so far

- **11a's tests** at `3ef0bfc`'s tree: 52 tests OK (`.dev/logs/wt11a_t11.log`).
- **The whole suite alone at `3ef0bfc`, then 51 `c11a` mutants in four shards:** running (`.dev/logs/wt11a_unix5.log`, `.dev/logs/m11a10_s*.log`).

## 3. What to falsify

1. **The undecided clamp (R4-1).** Can a key below the next cursor be undecided yet missed by `unevaluated()`? Consider E1 executions that halt before a segment, pruning, incidents, gaps, renderings, an unavailable part, E2 formulas and coordination records. Can the clamp fail to make progress when progress was possible, or loop?
2. **The frontier and identifiers (R4-2).** Is every released hit at or below what generation covered, in every stop shape? Can an identifier be lost or released twice across windows?
3. **Group cuts (R4-3).** Are all cursors at group ends? Can a rendering still be decided without its source, including after a budget stop?
4. **The unordered fallback.** Is a window with no continuation honest (total, events, envelope, text)?
5. **BM25 (R4-5)** for phrases, alternatives, CJK runs and E2 literals.
6. **Regressions and confidentiality** on every changed path.
7. **Tests and mutants.** Do they discriminate what they claim (`tests/README.md`, the round-five table)?

## 4. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 11a Repairs Review, Round Five (Claude, not independent)`, followed by:
1. your model family and name, the harness and the date;
2. the files and SHA-256 hashes you read;
3. any SERIOUS CHALLENGE;
4. a disposition of R4-1 to R4-8;
5. new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then give your recommendation, **PASS or NO-PASS for increment 11a within its stated scope**; it is not a PASS of record. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
