# UPMS Slice 1a-core increment 11a: review of the D-186 and D-187 realization (Claude, not independent)

28 November 2026 · reviewer: Claude (AI, Opus 5.5) subagent, not independent · method: SSDP 7.2.1, D4 implementation review

**Not independent.** The implementation under review was written by Claude. Same-model-family review is not independent review (AGENTS.md). This record is a design input. It accepts nothing, and its recommendation is only a recommendation.

## Inputs

Commit `a32291a842471544e936ee535396170e7fdd0f52` on branch `upms-increment-11a` (worktree `.dev/wt11a`), reviewed as the diff `ea0fc53707bd3526de485a7892d7b61f7b2e25ae..a32291a`. Each changed file's hash is `git show a32291a:<path> | sha256sum`:

| File at `a32291a` | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `38d84c87165c91dcfa6a69c4d979a8efa25550ce7734b6e86500618510c83a46` |
| `src/upms/db/migrate.py` | `2c091c947b2b799404e1b5d79791c4f21ad6329c3b6fc516ed26a86998daf70d` |
| `src/upms/db/migrations/0023_structure_size.sql` | `891fc9fdec23ae30bed2a0f9ad6591d563b7d0e6c6d8d265190089b3f187bd7c` |
| `src/upms/delivery.py` | `9182c1bfe4cacdd9f6ab132a9850ca485cbfb095bbabb56d089db4d48dd39376` |
| `src/upms/reads.py` | `e55e0da72974b0ac948527afd7d0ae03ed3b3a9476ac5198ec0eb88cf3e734ab` |
| `src/upms/release.py` | `b24500d0d427302921d4347a9f8c4754a5fc416bcbd16f8a2ea9f33324bfa80c` |
| `src/upms/search.py` | `2cebc0a2b0892ba6d648df412ca0fd4efdbe125b58f7ae5572498b4a73786cf2` |
| `tests/README.md` | `963a789e679cb53989bf6b6d34ccf0947a54676cd741357b62060df3fc6cada3` |
| `tests/review_mutants.py` | `0bec5449531f6d19f83ca2a0d07fd805af442efe6a13fbb0e9bece9da600d4b8` |
| `tests/review_mutants_result_increment_11a_d186.md` | `d4055b289b2971ac2ad16ba46ed9131e65a1825a6a3a50ee383b6116c6596731` |
| `tests/review_mutants_result_increment_11a_d186b.md` | `a1d0f73d47d93f84978ce4845e75cefbd0841237f367f880e66f3cc3b9835613` |
| `tests/test_increment11a_db.py` | `cfdc688071378a4b3b210ab370d7020590e85d306d16f7e6d44ef5c821258991` |

Reference texts (working tree of the main checkout, `workplans/active/`):

| File | SHA-256 | Standing |
| --- | --- | --- |
| `UPMS_Owner_Decisions_Increment_11a_Search_2026-11-28.md` | `a1487fd28cb56dece75e4874a76613f46264adb91aa6bb430de59f22d5a83e7c` | owner decisions D-186 to D-190 |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_52.md` | `36424df9b0cf9a4d1ceafd54b582bd988cc435089adda03b0366bda878309948` | unratified candidate (accepted: D4 0.51) |
| `UPMS_Retrieval_Method_D2_Candidate_1_12.md` | `43d9d6ef548e6e67978b65190576cb0c8999dafcad126f5e6087c8e1bff625f6` | unratified candidate (accepted: D2 1.11) |

Measurements cited below come from `.dev/logs/i11r_measure.log`, the implementer's pinned-tokenizer log (not hashed here), and from one stand-in-sizer envelope computation that I ran (see "Null envelope").

## SERIOUS CHALLENGE

### SC-D186R-A. The structure part is not bounded per class: it grows with the number of readable scopes (D4 0.52 §10.10 and R-33; D2 1.12 §2 and §7.3)

**Owner:** D4, for the result shape (§10.5) and the structure limit (§10.10), and D2 1.12 for the form of the bound on `G`. Raised against candidate text, not against accepted authority.

**Claim challenged.** D2 1.12 §7.3 says "`G` is bounded per response by the class's structure limit". D4 0.52 §10.10 sets constant per-class structure limits (2,500 / 6,000 / 12,000), and the I-213 reading says "orientation holds one item". R-33 names its own reopening condition: "a result whose structure cannot be bounded per class".

**Why it may be materially false.** A search answer's structure has terms that grow with the number of readable scopes and not with the page:
- `index_watermarks` holds one entry per readable scope (`out.watermarks[scope]` is set for every scope whose population was fixed, `search.py` execute's scope loop). Each entry has three tiers (`E1`, `E2`, `A`), and each published tier is an opaque token of about 143 reference tokens (measured for `E1`).
- `effective_scope` holds one identity per scope, about 17 tokens each.
- `processing.unprocessed.embedding` and `coverage.execution.skipped` add per-scope entries (for example `a_unbuilt`, about 55 tokens).

**Counterexample (an estimate from the measured shape, not a run).** The measured one-scope, one-item answer has a structure of about 1,950 tokens, with one published tier. Each further fully indexed scope (three published tiers) adds about 17 + 17 + 3 × 143 ≈ 460 tokens, and the first scope's two other tiers add about 290. So:
- At **two** readable, fully indexed scopes, a one-item orientation answer's structure is about 1,950 + 290 + 460 ≈ 2,700 > 2,500. No orientation search returns any item. The recovery re-issues every such search at recall.
- At about 9 scopes, recall holds no item. At about 22 to 25 scopes, explanation's 12,000 cannot hold even a **zero-item** answer, since the per-scope terms are there with no items. `_recovery` then returns `[]`. The caller receives `budget_limited` with no next call, for every search at every class, absence included.

Before D-186 the whole answer was bound by 1,500 / 4,000 / 8,000, so this is not a regression. But D-186's premise, that identities, counts and coverage form "a bounded part of their own", fails for multi-scope sessions. The candidate texts state a per-class bound that the result shape cannot meet.

**Suggested routes (for D4/D2, not patched here):**
- (a) Make the per-scope watermarks a single opaque token over all readable scopes (they are opaque to the caller anyway). The structure is then nearly constant in the number of scopes, apart from the scope identities.
- (b) Give the structure limit a per-scope term, stated and bounded by the profile's scope count.
- (c) Page coverage, so per-scope detail moves behind a call.

Whichever is chosen, I-213 and R-33 should state the dependence on the number of scopes until it is removed. A test with two or more fully indexed readable scopes should pin it.

## Findings: D-186

### D186R-1 (Medium). The allowance branch of the recovery and `accept`'s whole-bound are untested

**Location:** `search.py` `_content.accept` (`bound.whole is None or whole <= bound.whole`); `_recovery`'s last return (`{"call": "escalate", "by": "owner_direct_entry", ...}`); `tests/test_increment11a_db.py`.

**Counterexample.** No test in `tests/` refers to `owner_direct_entry` or exercises a search whose memory text and structure fit the class limits but whose whole is over `task_remaining`.
- Mutant A: delete the `bound.whole` clause from `accept`. A page over the allowance is then accepted by `fit_page`, and `Delivery.read`'s `over` check refuses it as `release_unavailable` instead of the executable recovery. No D-186 test fails.
- Mutant B: change the escalate branch's condition, or swap its order with the `max_content` branch. No test fails.

**Repair.** Add a test that spends a task allowance down to between `C_ref` and `C_ref + G_ref` of a one-item page. Assert the envelope-only `budget_limited` answer and the escalate call. Add mutants for A and B.

### D186R-2 (Low). `estimated_content_ref` understates what the allowance escalation needs

**Location:** `search.py` `_recovery`, final branch; D4 0.52 §10.10 ("It states the page's `C_ref` as `estimated_content_ref`").

**Counterexample.** A task has `task_remaining` = 1,000, and the one-item page has memory 82 and structure 1,950. The recovery is `escalate` with `estimated_content_ref: 82`, but the commit draws 2,032 (`release.py` `_commit`). An owner who grants what the estimate says has not unblocked the call. The code matches the candidate text. The candidate text picked the quantity that matters for the class and `max_content` branches, but the allowance branch needs `C_ref + G_ref`.

**Repair (D4 wording first).** For the escalate call, state `C_ref + G_ref`, or add `estimated_structure_ref`. Then follow in code.

### D186R-3 (Low). `max_content` no longer caps what a search releases, and the step at zero is sharp

**Location:** `delivery.py` `read` (the `bound <= 0` check uses `max_content`; `Bounds.content` is `min(class_limit, max_content)`); test `OwnerD186.test_D186_5`.

**Counterexample.**
- `max_content: 1` with a page whose items' sources are unavailable (all `excerpt` None), or with any zero-item answer (absence), releases up to the full structure limit (2,500 to 12,000 tokens).
- `max_content: 0` returns the envelope alone.

D2 1.12 §7.3 says "the agent may ask for less in the call". After D-186 an agent can ask for less memory text, but not for less returned context. This follows D-186's wording ("bound by the class limit and `max_content`" for `C_ref`), so it is a realized design consequence, not a code defect.

**Repair.** State it as a limit in I-213 and D4 §10.10. Or, if the owner wants `max_content` to keep its protective sense, bound `C_ref + G_ref` by it too (D4/D2 decision).

### D186R-4 (Low). The envelope-only answers of a search do not state the structure fields

**Location:** `delivery.py` `envelope_only` and `_size_only` (they call `_fields` without `g_ref` or `structure_limit`).

**Counterexample.** A no-item-fits answer (`NothingFits`) or a zero-allowance answer of `search` carries `bounds.class_limit` but not `bounds.structure_limit`. D4 0.52 §10.10 says "The envelope of a `search` answer states `sizes.structure_ref` and `bounds.structure_limit`". The caller cannot see that the structure limit is what excluded the page.

**Repair.** Pass `structure_limit` (and `g_ref: 0`) through `envelope_only` when the result counts the two apart. Or narrow D4's sentence to content-bearing answers.

### D186R-5 (Low). The I-212 row contradicts itself after the edit

**Location:** `src/upms/README.md`, I-212.

**Counterexample.** The row's unchanged sentences still say that `estimated_content_ref` is "the one-item page's measured size", and that the re-issue names "the smallest class whose content limit holds it". The sentence appended later in the same row says that `estimated_content_ref` is the memory text and that the class must hold both limits.

**Repair.** Rewrite the earlier sentences rather than appending a correction.

### D186R-6 (Low). The meaning of `c_ref` changes at schema version 23 with nothing in the row to mark it

**Location:** `0023_structure_size.sql`; `canonical.release`.

**Counterexample.** A search release committed before version 23 has `c_ref` = its whole content and `g_ref` = 0. One committed after has `c_ref` = memory text only. The allowance sum `c_ref + g_ref` is right for both. But any evidence or bench query that reads `c_ref` as `C_ref` over a mixed history mixes two quantities, and an old search row and an unconverted non-search row are indistinguishable from a new zero-structure row. The migration comment says this, but the row does not.

**Repair.** Optional: record a size-semantics marker (for example in `size_unit` or a new column), or state in the evidence specification that `C_ref` is read only from version-23 rows.

### Checked and not found

- **Memory text outside `excerpt`.** The item fields come from `_common`, `_exact_item` and `_proposal_item`: attribution (principal identities), classes, spans, versions and ref identities. The plan echo (`semantic_text`, `alternatives`, `resolved`, `unresolved`) is caller-supplied query text, not memory text under D2 1.12 §2. A coordination item's text appears only as its excerpt (`record.text`'s last line).
- **JSON escaping.** The JSON copy is counted as `json.dumps(excerpt, ensure_ascii=False)`, which is what `render` emits (`ensure_ascii=False`). Escapes and quotes are counted, so the JSON copy is not under-counted. Boundary-token drift is a stated limit in I-213 and is absorbed by `G_ref = whole − C_ref`.
- **`accept` vs delivery.** Both compute `whole` from the same two strings, and `C_ref` from the same `memory`. The three bounds agree. Delivery additionally refuses `g_ref < 0`.
- **Direct entry.** `class_limit` and `structure_limit` are 1<<30 and `Bounds.whole` is None in delivery, and `_recovery` uses the same values (`session` False). So a no-session `NothingFits` arises only from `max_content`, and the recovery's branch matches.
- **Concurrency.** Delivery's pre-check (`whole > remaining`, outside the transaction) and `release._commit`'s locked check (`c_ref + g_ref > left`) compare the same quantity. `Overdrawn` reassembles under `MAX_REASSEMBLY`.
- **Migration.** `NOT NULL DEFAULT 0` with a check; old rows get 0; size-only rows are constrained to 0; `allowance_remaining` coalesces `c_ref`. There are no column-level grants on `canonical.release`, and no restore path lists release columns.
- **Envelope bound.** With the two added fields and a `plan_ref` next call, the stand-in sizer gives 155 to 215 tokens against 256. The pinned-tokenizer log shows 135 for an envelope with a one-argument call. No drop of the single next call is expected, but the pinned case with the added fields is unmeasured.
- **Recovery class choice.** `CLASS_CAPS[...][2]` and `STRUCTURE_LIMITS` are both nondecreasing in `CLASSES` order. So the chosen class is never smaller than the current one, and the explanation/decision-basis tie goes to explanation.

## Findings: D-187

### D187R-1 (High). A budget stop in the fixed work with an empty stream is terminal but offers no re-issue

**Location:** `search.py` `execute`. `out.terminal` is set only inside `if budget_block is not None:`, and `budget_block` is set only inside the block loop.

**What the texts say.** D4 0.52 §16 (work-budget row) makes "when the window's fixed work alone exhausted the cap" terminal, with one re-issue at the next larger engine cap. I-207 (README) adds: "and so is a stop before any scope's population is fixed, which leaves nothing to continue from".

**Counterexample.** A session reads scopes `[s1, s2]`, and `s1` holds no span that passes the request's filters (or no span past the cursor, in a later window) and no coordination record. The 0.2 s orientation cap passes while `s1`'s population is being fixed, so `s2` is skipped with `{"route": "population", ..., "reason": "work_budget"}`. Then:
- `items` is empty, so `_blocks` yields nothing and the block loop never runs.
- `budget_block` stays None and `terminal` stays False. `capped` is False and `resume`/`shrink` are None, so there is no continuation.
- `_content` offers `next_calls: []`.

The answer is `budget_limited` with `s2` unevaluated and no escalating re-issue, although recall exists. The same happens when the cap passes before the first scope's population is fixed. The existing D-187 tests reach `terminal` only through `before_first` with a non-empty stream (`OwnerD187.terminal` burns the clock after `_population` in a one-scope tenant with five records).

**Repair.** After the block loop, also mark the window terminal when a fixed-work stop left part of the population unevaluated (a `population` skipped part with `work_budget`, or `snapshot.stopped`) and nothing remains to continue from (no frontier, no resume, no shrink). Add a test with an empty first scope and a skipped second scope, and a mutant that removes the new assignment.

### D187R-2 (Medium). The "last page only" guard is untested

**Location:** `search.py` `_content` (`if cont is None and outcome.terminal and larger is not None`); `OwnerD187`.

**Counterexample.** Both D-187 tests produce terminal windows whose stream is never evaluated (`before_first`), so `ordered` is empty and the window has a single page. The mutant that drops `cont is None` survives. In a terminal window that kept more than one page of items (a single undecided group of more than `page_size` candidates, the `len(groups) == 1` path), that mutant replaces the first page's page continuation with the re-issue. The caller then cannot page through the items the window kept.

The `len(groups) == 1` route to `terminal` (one group, not `before_first`) is also not exercised by the D-187 tests.

**Repair.** Add a test with one group larger than `page_size` and a budget stop inside it. Assert that page 1 carries only the continuation and the last page only the re-issue. Add the `cont is None` mutant.

### D187R-3 (Low). The interplay with the no-item-fits recovery is unstated and untested

**Location:** `search.py` `_content` (`NothingFits` is raised before the D-187 call is built); I-207, I-212.

**Counterexample.** A terminal orientation window whose first page fits no item because of `max_content` gets the recovery `upms_search{plan_ref, page_size: 1}` at the same class. That re-issue is terminal again (same cap), and it offers the D-187 escalation only on its last page. The caller must page one item at a time through up to `CANDIDATE_CAP` items to reach it. The escalation call carries no `page_size`, so the escalated plan keeps `page_size: 1`.

**Repair.** State this in I-207 or I-212. Optionally, offer the escalation beside the recovery when the window is terminal (the envelope has room for two short `plan_ref` calls, though that is unmeasured under the pinned tokenizer).

### Checked and not found

- `terminal` is set exactly when `unordered` is set: first group undecided, and either a one-group first block or a stop before the first block. `unordered` clears `next_cursor` and `resume`, so on a terminal window's last page `cont` is None, and only there.
- `_escalation` picks by strictly larger engine seconds: orientation goes to recall, recall to explanation, and explanation and decision basis get nothing. This matches D4 0.52 §16 and the I-207 wording. The terminal stop is always a `work_budget` (engine-time) stop, so escalating by engine cap rather than by internal-token limit is the right axis.
- The re-issue argument set `{plan_ref, consequence_class}` is within `REISSUE_ARGUMENTS`. `load_plan` binds principal and session, direct entry included (session None). A re-issued plan's own terminal window offers a re-issue of the new plan, so chains end at explanation.
- Page continuations of a terminal window re-run the window, and a changed outcome is refused through the fingerprint (`events`, exact list). This is a stated limit in I-207.

## Test and mutant adequacy

- The twelve targeted mutants are meaningful, and each is killed by its intended test (the result files are read, not re-run).
- `review_mutants_result_increment_11a_d186.md` still names `c11a_d186_s_ref_unrecorded`. Its successor under the current name is in the `d186b` file, as `tests/README.md` explains.
- Gaps: D186R-1, D187R-1 and D187R-2.
- Every size assertion runs under the stand-in sizer. The limits' rationale (1,950) is a single one-scope pinned measurement, which is also why SC-D186R-A was not caught.

## Recommendation

**NO-PASS** (a recommendation only):
- D187R-1 is a reachable miss of the D-187 contract as D4 0.52 §16 and the implementation's own I-207 state it.
- SC-D186R-A should be routed to D4/D2 before D4 0.52 and D2 1.12 are offered for ratification with constant per-class structure limits.

D186R-1 and D187R-2 are test gaps to close in the same repair. The Low findings may be repaired or stated as limits.

## Required statements

**Material findings, including from any tools or agents launched.** SC-D186R-A, D187R-1 (High), D186R-1 and D187R-2 (Medium), and D186R-2 to D186R-6 and D187R-3 (Low), as above. I launched no agents. The only tool outputs I relied on are git diffs and `sha256sum`, the implementer's measurement log, and one stand-in-sizer envelope computation.

**Realized results, gate evidence and null envelope.** I reviewed realized code and the realized test and mutant result files. I prepared no gate evidence. Within the envelope below I found the material defects listed above.
- *Examined:* the diff `ea0fc53..a32291a` in full. The surrounding code in `search.py` (`execute`'s scope loop, block loop and terminal logic; `_content`, `_memory_result`, `_rendering`, `_exact_item`, `_proposal_item`, `_common`, `_page_texts`, `_record_rows`, `_reissued`, `load_plan`'s session check, `search`), `delivery.py` (`read`, `envelope`, `_fixed`, `_fields`, `envelope_only`, `_size_only`, `render`), `release.py` (`allowance_remaining`, `_commit`, `_release_row`), `reads.fit_page`, migration 0007 and 0023, and the grants in the migrations. The D4 0.52 sections §10.1, §10.10, §16 (work-budget row) and R-27 to R-33; D2 1.12 §2 and §7.3 to §7.4; the owner decisions D-186 to D-190; the I-77, I-207, I-212 and I-213 readings; the D-186/D-187 tests and mutant definitions; and both mutant result files.
- *I ran:* one stand-in-sizer computation of envelope sizes (`Delivery._fixed`, no database). I ran no tests and no mutants, as instructed.
- *Not examined:* the pinned-tokenizer sizes of the new envelope fields; any multi-scope measurement (SC-D186R-A's numbers are estimates from the one-scope log); `get_context`'s embedding of search items; the MCP schema text; D4 0.52 §10.3 step 7 beyond the D-188 reading; evidence 1.54; the whole-suite run in progress; whether the pilot profile bounds the number of readable scopes per session.

**More than one variant.** No. I evaluated the single implementation at `a32291a`. The mutants named here (A, B, the `cont is None` drop) are proposals, not run.
