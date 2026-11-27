# UPMS Review Request: Slice 1a-core Increment 11a, Repairs (Round Eight, Claude reviewer)

27 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for a review by a fresh Claude reviewer, read-only. **This review is not independent:** the author and the reviewer are both Claude (AGENTS.md). The owner asked for Claude review rounds while the Codex account's usage refreshes; an independent Codex pass follows before any PASS of record.

**Please review the round-eight repairs of increment 11a and decide as stated in §4.** The scope and authority are as in `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a.md`. The findings it answers are in `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_7_Claude_Review.md`: R7-1 to R7-4 and observation O-1, with NO-PASS recommended on R7-1. Earlier rounds are in the `UPMS_Slice_1a_Core_Increment_11a_*Review.md` records in `workplans/active/`. Review the code as if you had not seen it, and falsify rather than confirm.

## 1. What changed

The subject is `f12d96e..f8a0d96` on branch `upms-increment-11a-r6` (worktree `.dev/wt11a6`). The commit message of `f8a0d96` lists the changes.

**In short:**
- **R7-1:** `_coordination_population` checks the budget once before its rows, then only at rows that passed `authz.readable` and the inactivity filter, and names its stop part with `scope: null` and `records: null`.
- **O-1:** the similarity route skips A segments that hold no span of the reader's population (`covers`), neither reading their vectors nor naming their problems.
- **R7-2:** an unordered window counts its trimmed candidates after the group cut.
- **R7-3:** I-207, the `_blocks` docstring and owner questions 16 §9 (`.dev/wip/oq16/draft.md`) corrected.
- **F03** passes the deadline on the first canonical read.

## 2. Results so far

- **11a's tests** at `f8a0d96`'s tree: 58 tests OK (`.dev/logs/wt11a6_t3.log`).
- **The whole suite alone at `3ef0bfc`**, then its mutants: running (`.dev/logs/wt11a_unix5.log`). The suite and 57 mutants at the final tip follow.

## 3. What to falsify

1. **Confidentiality, as a full sweep.** For every field of a `search` answer (coverage parts and counts, totals, statuses, events, absence, text rendering, continuation issuance, `next_calls`, timing-independent behaviour), can two worlds that differ only by records hidden from the reader, and that stop at the same point, differ? Consider the population and eligibility, the coordination population, identifiers, E1 and E2 parts and their pruning, BM25 statistics, similarity (segments, problems, proposals, `withheld_as_exact_elsewhere`), and renderings whose source is hidden.
2. **R7-1 and O-1:** are the repairs complete, and do they cost anything a reader can see?
3. **R7-2, R7-3:** correct counts and accurate texts.
4. **Regressions** on every changed path.
5. **Tests and mutants** (`tests/README.md`, the round-eight table).

## 4. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 11a Repairs Review, Round Eight (Claude, not independent)`, followed by:
1. your model family and name, the harness and the date;
2. the files and SHA-256 hashes you read;
3. any SERIOUS CHALLENGE;
4. a disposition of R7-1 to R7-4 and O-1;
5. new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then give your recommendation, **PASS or NO-PASS for increment 11a within its stated scope**; it is not a PASS of record. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
