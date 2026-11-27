# UPMS Review Request: Slice 1a-core Increment 11b (Claude reviewer)

27 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for a review by a fresh Claude reviewer, read-only. **This review is not independent:** the author and the reviewer are both Claude (AGENTS.md). An independent Codex pass follows before any PASS of record.

**Please review increment 11b and decide as stated in §4.**

## 1. Scope and authority

Increment 11b builds two of the reads D4 0.51 §10.7 and §10.8 specify on top of 11a's `search`:
- **`expand`'s section rule and chunks:** D4 §10.8 and §9.7 item 4; evidence EXP-1 and CM-6.
- **`discover` and narrowing by `refines_plan`:** D4 §10.7; annex R14 items 1, 3 and 4; evidence T159, V-46, X31(n), T17 and C-10.7-1 to -5.

The accepted authority is named in `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a.md` (D4 0.51, evidence 1.53, D2 1.11, core 6.29 with annex 6.28, D1 1.22).

**Out of scope (11c):** budgets, escalation and `upms approve` (§10.6); `get_context`'s 75% retrieval share (§10.8, X21); `next_calls[]` escalation entries; the CLI `search`, `discover` and `approve`.

## 2. What changed

The subject is `acce18d..d33326e` on branch `upms-increment-11b` (worktree `.dev/wt11b`). `acce18d` is 11a's tip, which is awaiting its own independent review. The commit message of `d33326e` lists the changes; `src/upms/README.md` section "Increment 11b" states the parts and the readings I-210 and I-211; `tests/README.md` section "Increment 11b" maps cases to tests and mutants.

## 3. Results so far

- **11b's tests together with 11a's and the modules the change touches** (`test_overview`, `test_coordination`, `test_lifecycle`, `test_skeleton`, `test_session_capture`, `test_daemon`): 269 tests, of which one failed. It was the skeleton test that pins the exact tool list, which now includes `upms_discover`. With that test fixed, `test_skeleton` alone passed 37 tests (`.dev/logs/wt11b_t2.log`, `.dev/logs/wt11b_t3.log`). The `test_skeleton` run includes the pinned-tokenizer bound on the tool definitions.
- **Mutants:** the eight `c11b_` mutants are running (`.dev/logs/m11b1.log`).
- **The whole suite at `d33326e`:** not yet run.

## 4. What to falsify, and the output

1. **`expand`.** Falsify:
   - the section rule (the innermost section; "fits the content bound");
   - the neighbour rule and its counting in chunks;
   - chunk identity against the A tier's chunks for both embedding versions;
   - continuations;
   - the behaviour without a model;
   - the layer fallbacks;
   - eligibility and confidentiality on every new path.

   Is reading I-210 sound?
2. **`discover`.** Falsify:
   - that the counts cover eligible records only (annex R5; F-46 item 2; T148/T167);
   - the cells and units;
   - the snapshot;
   - the unknown-structure count;
   - the empty proposal list (reading I-211);
   - the recorded plan.
3. **`refines_plan`.** Check:
   - that only the caller's own plan can be refined;
   - the unexplored cells with their sizes (R14 item 4);
   - what a narrowing by other filters reports.
4. **Regressions** in `search`, the MCP tool list, the tool-definition bound (D4 §19, CM-7) and `test_overview`.
5. **Tests and mutants:** do they discriminate what they claim?

Return a review record in Markdown, and nothing else, titled `# UPMS Slice 1a-core Increment 11b Review (Claude, not independent)`, with:
1. your model and harness;
2. the files you read, with SHA-256;
3. any SERIOUS CHALLENGE;
4. findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
5. a recommendation, **PASS or NO-PASS for increment 11b within its stated scope** (not a PASS of record).

Also answer:
- your material findings, or that you have none;
- whether you produced, ran or reviewed realized results, with your null envelope;
- whether you evaluated more than one variant;
- what you searched for recorded tensions against the relied-on D1 and D2 authority.
