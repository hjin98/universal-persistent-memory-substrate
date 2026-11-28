# UPMS Review Request: Slice 1a-core Increment 11b (Independent Round One)

28 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review increment 11b and decide as stated in §4.** Claude wrote all of 11b. Four Claude review rounds preceded this one, and none is independent (AGENTS.md). **Your review is the independent one.** You have not reviewed 11b before.

## 1. Scope and authority

**Accepted-current authority.** It is what the owner ratification record `workplans/active/UPMS_Owner_Ratification_Core_6_30_D2_1_14_D4_0_58_Evidence_1_60_2026-11-28.md` (D-191) binds by hash:
- D1 1.22;
- D2 1.14;
- core 6.30, with annexes 6.28 (retrieval and scale) and 6.7;
- D4 0.58, with evidence 1.60;
- profile 0.60.

You reviewed that package, as candidates, in your rounds four to nine of 11a.

**The base.** Increment 11a is accepted at `fdf9689` within its stated scope (D-192), and 11b merged it (D-189). Treat `fdf9689` as the accepted base, and do not re-review 11a. Review 11b's code where it changes or calls 11a's.

**Increment 11b builds:**
- **`expand`'s section rule and chunks:** D4 §10.8 and §9.7 item 4; evidence EXP-1 and CM-6.
- **`discover`, and narrowing a search by `refines_plan`:** D4 §10.7; annex R14 items 1, 3 and 4; D1 F-54; evidence T159, V-46, X31(n), T17 and C-10.7-1 to -5.

**Out of scope (increment 11c):**
- budgets, escalation and `upms approve` (§10.6);
- `get_context`'s 75% retrieval share (§10.8, X21);
- `next_calls[]` escalation entries beyond the recovery;
- the CLI `search`, `discover` and `approve`.

**Open with the owner. Report what depends on these; do not decide them:**
- **SC-11B-01** (Owner Questions 17 §1). D4 §10.7 and X31(n) ask for up to 5 similarity proposals. `discover` has no query text, so it returns none, stated as `not_evaluated` with reason `no_query_text` (I-211). X31(n) and C-10.7-3 are not evidenced until the owner rules.
- **The size of caller-supplied filters.** They are echoed in a `discover` answer and bounded only in number. Filters alone can put every page over orientation's limit, which is R-33's reopen condition (I-211).
- **Owner Questions 19 §3.** The pre-existing recovery defects of other operations (C-10.3-22), among them event `expand`'s recovery, which 11b extends with `chunk`.

## 2. The subject

- **Branch and worktree:** branch `upms-increment-11b`, worktree `.dev/wt11b`, tip `a6662e7`.
- **11b's own change:** `git diff fdf9689 a6662e7`. In `src`, it touches `discover.py` (new), `reads.py`, `search.py`, `mcp.py`, `daemon.py` and `README.md` (I-210, I-211). Tests are in `tests/test_increment11b_db.py`, with mutants in `tests/review_mutants.py` (`c11b_`) and the claims table in `tests/README.md`.
- **History:** `acce18d..a6662e7`, with the merge at `5583336`.
- **The Claude rounds:**
  - `workplans/active/UPMS_Slice_1a_Core_Increment_11b_Claude_Review.md` (round one);
  - `…_11b_Repairs_Claude_Review.md` (round two);
  - `…_11b_Repairs_2_Claude_Review.md` (round three);
  - `…_11b_Repairs_3_Claude_Review.md` (round four, NO-PASS on F-11B-R4-01, now repaired).

## 3. Evidence

| Commit | Run | Result | Log or record |
| --- | --- | --- | --- |
| `e361e07` | the whole suite | 1,022 tests OK | `.dev/logs/wt11b_r3s_unix.log` |
| `8abdc0a` | `test_increment11b_db`; the EXP-1 mutants | 38 tests OK; 2 of 2 killed | `.dev/logs/i11b_exp1_mod.log`, `tests/review_mutants_result_increment_11b_exp1.md` |
| `a6662e7` | the affected modules; the round-four mutants | 466 tests OK; 9 of 9 killed by their intended tests | `.dev/logs/i11b_r4_mod.log`, `tests/review_mutants_result_increment_11b_r4.md` |
| `a6662e7` | the whole suite | running when this request was filed; the log ends with `unix exit` and the test count when it is done. Read it if it is complete, and say whether it was | `.dev/logs/wt11b_r4_unix.log` |
| earlier | `c11b_`, `c11b_r2_`, `c11b_r3_`, `c11b_r3s_` mutants | as recorded | `tests/review_mutants_result_increment_11b*.md` |

## 4. What to falsify, and the output

1. **`expand`.** Falsify:
   - the section rule, which picks the innermost section and requires that it fit the content bound;
   - the neighbour rule, and its counting in chunks;
   - chunk identity against the A tier's chunks, for both embedding versions (I-210);
   - continuations;
   - the behaviour without a model;
   - the layer fallbacks;
   - eligibility and confidentiality on every new path.
2. **`discover`.** Falsify:
   - that the counts cover eligible records only (annex R5; D1 F-46 item 2; T148 and T167);
   - the cells and units;
   - the snapshot and its pages;
   - the unknown-structure count;
   - the recovery and the calls it offers;
   - the recorded plan;
   - the engine cap (D-188).
3. **`refines_plan`.** Check:
   - that only the caller's own plan can be refined;
   - the unexplored cells and their sizes (R14 item 4, F-54), counted after the right is held, within the remaining engine time and the held right's scopes;
   - that their stops are reported;
   - that the search's own coverage is kept.
4. **Conformance to D4 0.58 and evidence 1.60.** Check:
   - D-186's structure part and R-33's stated limit;
   - §10.3's "next calls keep the task", for every call `discover` and a narrowing offer;
   - R-34's scope note;
   - R-36's re-issue margin;
   - R-37's task-reference bound.
5. **The merge with 11a.** Check:
   - `refines_plan` beside `plan_ref`;
   - a re-issue inheriting its narrowing root;
   - the single `key_unavailable` part;
   - the MCP schemas and the tool-definition bound (D4 §19, CM-7).
6. **Tests and mutants.** Do they discriminate what `tests/README.md` claims?

Return a review record in Markdown, and nothing else, titled `# UPMS Slice 1a-core Increment 11b Review, Independent Round One (Astra)`. It should have:
- your model and harness;
- the files you read, with SHA-256;
- any SERIOUS CHALLENGE;
- findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
- **a recommendation: PASS or NO-PASS for increment 11b at `a6662e7` within its stated scope**, under the accepted authority.

Also answer:
- your material findings, or that you have none;
- whether you produced, ran or reviewed realized results, with your null envelope;
- whether you evaluated more than one variant;
- what you searched for recorded tensions against the relied-on D1 and D2 authority.
