# UPMS Review Request: Slice 1a-core Increment 11a, Repairs (Round Six, Claude reviewer)

27 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for a review by a fresh Claude reviewer, read-only. **This review is not independent:** the author and the reviewer are both Claude (AGENTS.md). The owner asked for Claude review rounds while the Codex account's usage refreshes; an independent Codex pass follows before any PASS of record.

**Please review the round-six repairs of increment 11a and decide as stated in §4.** The scope and authority are as in `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a.md`. The findings it answers are in `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_5_Claude_Review.md`: R5-1 to R5-6, with NO-PASS recommended on R5-1. Earlier rounds are in the `UPMS_Slice_1a_Core_Increment_11a_*Review.md` records in `workplans/active/`. Review the code as if you had not seen it, and falsify rather than confirm.

## 1. What changed

The subject is `3ef0bfc..789d083` on branch `upms-increment-11a-r6` (worktree `.dev/wt11a6`; it will fast-forward `upms-increment-11a` once that branch's running suite ends). The commit message of `789d083` lists the changes.

**In short:**
- **R5-1:** `_blocks` grows each window's blocks from one group, doubling up to `BLOCK_ITEMS` items, so a budget stop nearly always keeps an earlier complete block. When the window's fixed work or first group alone exhausts the cap, the window keeps what it found, is never trimmed, and offers no continuation; I-207 states this as a limit and owner questions 16 put it to the owner and D3.
- **R5-2:** only executions with a `work_budget` part contribute undecided keys to the clamp.
- **R5-3:** a pruning incident removes earlier pruned rows from `evaluated` before their rescan.
- **R5-4:** BM25 units carry each path's stream; word paths sum their positions, n-gram paths take their best n-gram.
- **R5-5:** a cut inside one group over the cap resumes at the last kept key.
- **R5-6:** the group-cut test makes pairs until a rendering sorts after its source.
- Two tests of checkpoints inside one block now generate in one block (`SearchCase.one_block`).

## 2. Results so far

- **11a's tests** at `789d083`'s tree: 54 tests OK (`.dev/logs/wt11a6_t1.log`).
- **The whole suite alone at `3ef0bfc`** (the parent), then 51 `c11a` mutants: running (`.dev/logs/wt11a_unix5.log`, `.dev/logs/m11a10_s*.log`). The suite and 53 mutants at `789d083` follow.

## 3. What to falsify

1. **Block growth (R5-1).** Can a budget stop still leave no complete earlier block in a case other than the stated one? Do growing blocks break the cap check, the frontier or group ends? What do they cost (R3-4)?
2. **The clamp (R5-2).** Can a key undecided for another reason now be skipped by the cursor, or released twice, so that the chain's total or absence becomes dishonest?
3. **The incident rescan (R5-3)** and **the oversized group (R5-5).**
4. **BM25 (R5-4)** for word, bigram and trigram paths, CJK runs, phrases and alternatives.
5. **The stated limit.** Is I-207's statement accurate and is the owner question well posed?
6. **Regressions and confidentiality** on every changed path.
7. **Tests and mutants** (`tests/README.md`, the round-six table).

## 4. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 11a Repairs Review, Round Six (Claude, not independent)`, followed by:
1. your model family and name, the harness and the date;
2. the files and SHA-256 hashes you read;
3. any SERIOUS CHALLENGE;
4. a disposition of R5-1 to R5-6;
5. new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then give your recommendation, **PASS or NO-PASS for increment 11a within its stated scope**; it is not a PASS of record. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
