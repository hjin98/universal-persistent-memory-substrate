# UPMS Review Request: Slice 1a-core Increment 11a, Repairs (Round Nine, Claude reviewer)

27 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for a review by a fresh Claude reviewer, read-only. **This review is not independent:** the author and the reviewer are both Claude (AGENTS.md). The owner asked for Claude review rounds while the Codex account's usage refreshes; an independent Codex pass follows before any PASS of record.

**Please review the round-nine repairs of increment 11a and decide as stated in §4.** The scope and authority are as in `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a.md`. The findings it answers are in `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_8_Claude_Review.md`: R8-1 to R8-5 and observation O-2, with NO-PASS recommended on R8-2. Earlier rounds are in the `UPMS_Slice_1a_Core_Increment_11a_*Review.md` records in `workplans/active/`. Review the code as if you had not seen it, and falsify rather than confirm.

## 1. What changed

The subject is `f8a0d96..d0a94fe` on branch `upms-increment-11a` (worktree `.dev/wt11a`; the same commits are on `upms-increment-11a-r6` in `.dev/wt11a6`, which is where to read). Two commits; their messages list the changes.

**In short:**
- **`93a3939` (R8-4, the whole-suite failures at `3ef0bfc`, and four mutant survivors):** `session_open`'s retrieval fields move inside its result (F-I8A-04); the MCP adapter reads them there; `test_index_e2`'s fake takes `stop`; the stand-in proxy bound in two tests becomes 2,400 as in 11a, the binding 2,000 being the pinned tokenizer's (`test_skeleton.Tokenizer`); four tests strengthened; the mutant results at `3ef0bfc` recorded.
- **`d0a94fe` (round eight):**
  - **R8-2:** `index_jobs.begin` leaves out of E2 every record whose tags are not all in `authz.TAG_SEMANTICS` and lists them in the manifest (`tags_unsatisfiable`); `input_fields(None)` for E2 returns the excluded units; `worker._seal` skips them; `op_index_fields` accepts a unit-less call for E2. I-104 is revised; owner questions 16 §11 (`.dev/wip/oq16/draft.md`) asks D3 to confirm this reading of core §7.4. Three 10a tests register their tags as satisfiable.
  - **R8-1:** the coordination population checks the budget every 256th row counted over all rows.
  - **R8-3:** `similarity.published_vectors(covers=…)` skips an A segment before its version check and body fetch.

## 2. Results so far

- **11a's tests with `test_index_e2`, `test_index`, `test_increment10b_db`, `test_daemon` and `test_skeleton`** at `d0a94fe`'s tree: 231 tests OK (`.dev/logs/wt11a6_t5.log`). At `93a3939`, 11a with `test_index_e2`, `test_daemon`, `test_coordination`, `test_lifecycle` and `test_skeleton`: 195 tests OK (`.dev/logs/wt11a6_t4.log`).
- **The whole suite alone at `d0a94fe`, then 58 `c11a` mutants:** running (`.dev/logs/wt11a_unix7.log`, `.dev/logs/m11a12_s*.log`).

## 3. What to falsify

1. **R8-2.** Is the exclusion complete and safe? Consider REBUILD and APPEND, renderings of excluded sources and excluded renderings of readable sources, E2 deltas, the reference verification (`verify_against_reference`), caller-less evaluation, tag changes after a build, purge and deletion of excluded records, restore coverage, and whether anything else (E1, A, label index) still discloses a hidden tagged record in a reader's answer. Is the reading of core §7.4 sound, or is this a SERIOUS CHALLENGE?
2. **R8-1, R8-3:** bounded cost, no new disclosure.
3. **`93a3939`:** is moving the retrieval fields inside the result right for every consumer (MCP adapter, CLI, tests)? Is the tool-definition bound of D4 §19 shown in the pinned tokenizer?
4. **Regressions and confidentiality** on every changed path, including 10a's E2 and worker paths.
5. **Tests and mutants** (`tests/README.md`, the latest tables).

## 4. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 11a Repairs Review, Round Nine (Claude, not independent)`, followed by:
1. your model family and name, the harness and the date;
2. the files and SHA-256 hashes you read;
3. any SERIOUS CHALLENGE;
4. a disposition of R8-1 to R8-5 and O-2;
5. new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then give your recommendation, **PASS or NO-PASS for increment 11a within its stated scope**; it is not a PASS of record. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
