# UPMS Review Request: Slice 1a-core Increment 11b, Repairs (Round Four, Claude reviewer)

28 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for a review by a fresh Claude reviewer, read-only. **This review is not independent:** the author and the reviewer are both Claude (AGENTS.md). An independent Codex (Astra) pass follows before any PASS of record.

**Please review increment 11b's repairs of round three, and the merge of 11a into 11b where it touches 11b, and decide as stated in §4.** Round three is `workplans/active/UPMS_Slice_1a_Core_Increment_11b_Repairs_2_Claude_Review.md` (sha `5a128186baa730af47a54f9227d0d4ad9e17842e1207809b14fc4355fb3a79e1`). It recommended PASS within scope, with F-11B-R3-01 (Medium, tests) to be repaired before the independent pass, F-11B-R3-02 to -06 Low, and F-11B-R3-07 routed to 11a.

## 1. Scope and authority

**The authority changed since round three.** The owner ratified the D-186 package on 28 November (D-191, `workplans/active/UPMS_Owner_Ratification_Core_6_30_D2_1_14_D4_0_58_Evidence_1_60_2026-11-28.md`, sha `dea6863cde420e9c1726eeba9fc3d71d8e48e30e2c40f307661efd65b216cf61`). Accepted-current is now:
- D1 1.22;
- D2 1.14;
- core 6.30, with the retrieval-and-scale annex 6.28 and the anonymous-review annex 6.7;
- D4 0.58, with evidence 1.60;
- profile 0.60.

The record binds each text by hash; read the texts from it. 11b was built under D4 0.51. The change maps `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_52_Change_History.md` to `…_0_58_Change_History.md` say what changed (for 0.53, read `…_0_53_Change_History_Corrected.md`). The author has not checked them rule by rule against 11b. Reading R-33 states that other results count their whole content. It also says the reading reopens if a `discover` answer overflows its class's limit through its structure. Check 11b against 0.58, not 0.51.

**11a is accepted at `fdf9689` within its stated scope (D-192).** Its code came into 11b by the merge. Do not re-review 11a. Review the merge only where it combines with 11b.

Increment 11b builds:
- **`expand`'s section rule and chunks:** D4 §10.8 and §9.7 item 4; evidence EXP-1 and CM-6;
- **`discover`, and narrowing by `refines_plan`:** D4 §10.7; annex R14 items 1, 3 and 4; evidence T159, V-46, X31(n), T17 and C-10.7-1 to -5.

**Out of scope (11c):** budgets, escalation and `upms approve` (§10.6); `get_context`'s 75% retrieval share (§10.8, X21); `next_calls[]` escalation entries; the CLI `search`, `discover` and `approve`.

**Open with the owner, not for you to decide:** SC-11B-01 (Owner Questions 17 §1). D4 §10.7 and X31(n) ask for up to 5 similarity proposals. `discover` has no query text, so it returns none, stated as `not_evaluated` with reason `no_query_text` (I-211). Report whether anything else depends on that reading.

## 2. What changed

The subject is `c0b0547..8abdc0a` on branch `upms-increment-11b` (worktree `.dev/wt11b`):

| Commit | What |
| --- | --- |
| `4a37bd4` | F-11B-R3-01's `discover` items, F-11B-R3-03 (the offered `discover` calls), F-11B-R3-02 and -05 stated in I-211, F-I11AR2-01's last deadline check in `discover`'s coordination count |
| `9bbf4ec` | Mutant run record (8 of 8) |
| `5583336` | Merge of 11a at `fdf9689` (D-189). Its message lists the conflict resolutions |
| `e361e07` | F-11B-R3-01's search-side items: the shared engine deadline and the `bound` between pages. Also F-11B-R3-04 (a stop in the unexplored counts) and F-11B-R3-06 (count only the right's scopes). Test hygiene in `tests/base.py` and `tests/test_backup.py` |
| `8abdc0a` | F-11B-R3-01 item 7: the three EXP-1 branch tests |

I-211 in `src/upms/README.md` and the round-three to four rows of `tests/README.md` state the repairs.

## 3. Results

- **Whole suite at `e361e07`:** 1,022 tests OK (`.dev/logs/wt11b_r3s_unix.log`).
- **The affected modules at `e361e07`:** 457 tests OK (`.dev/logs/i11b_r3s_mod.log`).
- **`test_increment11b_db` at `8abdc0a`:** 38 tests OK (`.dev/logs/i11b_exp1_mod.log`).
- **Mutants:**
  - 8 of 8 `c11b_r3_` killed (`tests/review_mutants_result_increment_11b_r3.md`);
  - 12 of 12 for the search-side repairs (`…_11b_r3s.md`);
  - 2 of 2 for EXP-1 (`…_11b_exp1.md`).
- **Anchors:** 1,030 mutant definitions, none invalid.

## 4. What to falsify, and the output

1. **The round-three findings.** For each of F-11B-R3-01 to -06, is it resolved, partly resolved or open at `8abdc0a`? Falsify each repair, in particular:
   - the shared deadline (`cap − outcome.elapsed`);
   - the `bound` between pages;
   - R3-04's status and fields, and that the search's own `evaluated` and `events` are kept;
   - R3-06's `within` in `search`, in `discover` and in the unexplored counts. The unexplored counts' own `within` has no test of its own;
   - whether R3-02 and R3-05 are honestly stated limits.
2. **The merge.** Check where 11a and 11b combine:
   - `refines_plan` beside `plan_ref`;
   - a re-issue inheriting its plan's narrowing root;
   - `execute`'s window arguments with the unexplored count;
   - the single `key_unavailable` part;
   - the MCP schemas, and the tool-definition bound (D4 §19, CM-7).
3. **Conformance to D4 0.58 and evidence 1.60** for `expand` and `discover`, including:
   - the structure part of D-186 and R-33's stated limit;
   - the task reference's bound (R-37);
   - the recovery calls these reads offer.

   Is any new rule unrealized or misreported by 11b?
4. **Regressions** in `search`, `test_overview` and the teardown changes.
5. **Tests and mutants:** do they discriminate what they claim, including the three new EXP-1 tests?

Return a review record in Markdown, and nothing else, titled `# UPMS Slice 1a-core Increment 11b Repairs Review, Round Four (Claude, not independent)`, with:
1. your model and harness;
2. the files you read, with SHA-256;
3. any SERIOUS CHALLENGE;
4. findings, each with:
   - a severity;
   - the exact location;
   - a concrete counterexample;
   - a bounded repair;
5. a disposition of F-11B-R3-01 to -06;
6. a recommendation, **PASS or NO-PASS for increment 11b within its stated scope** (not a PASS of record).

Also answer:
- your material findings, including from any tools or agents you launched, or that you have none;
- whether your work produced, ran or reviewed realized results or prepared gate evidence, and if so your null envelope: what you examined and what material areas you did not;
- whether you evaluated more than one analysis, model or parameter variant, and if so count, kind, selection criterion and lineage;
- for any consequential judgment relying on accepted D1 or D2 authority: what you searched for recorded tensions against it, what you could not reach, and what you found (or none).
