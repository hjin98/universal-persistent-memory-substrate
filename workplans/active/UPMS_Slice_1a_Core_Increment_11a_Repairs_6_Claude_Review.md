# UPMS Slice 1a-core Increment 11a Repairs Review, Round Six (Claude, not independent)

## 1. Reviewer, harness and date

- **Reviewer:** Claude (Anthropic), Opus 5.5 (`claude-opus-5-5`). The author of the repairs is also Claude, so under AGENTS.md this review is **not independent**. It cannot replace the Codex (Astra) pass that must come before any PASS of record.
- **Harness:** a Claude Code subagent, read-only. I used only `git log`, `git show`, `git diff`, `git status`, `git rev-parse`, `grep`, `sed -n`, `awk`, `tail`, `cat`, `ls` and `sha256sum`.
- **Date:** 27 November 2026.
- **Subject:** `3ef0bfc..789d083` (one commit) on `upms-increment-11a-r6`, in worktree `.dev/wt11a6`.
  - HEAD is `789d083ce913e74d5a5ca2a224aa02dacda2ceac`.
  - `git status --short` in the worktree is empty.
  - `e2.py` and `lexical.py` have the same hashes as in round five.
- **What I did not do:**
  - I created, changed or deleted no file.
  - I ran no test, mutant, database, server or repository code.
  - Every counterexample below is a static trace through the code at `789d083`. None was observed in a run.
- **Anchoring:**
  - I read the request and, for the R5 dispositions, the round-five record.
  - I rebuilt the contract from:
    - D4 0.51 §9.4, §10.1–§10.10 and §16;
    - D2 1.11 §4, §6, §7 and §12;
    - core 6.29 §9.5;
    - D1 1.22 F-46;
    - annex 6.28 R5 and T167.
  - Then I traced the code against that contract. I did not take the commit message's or I-207's account as true.

## 2. Files read and their SHA-256

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a_Repairs_6.md` | `83a3cf8486f362382eeb09a812c446c0dcf1e9690fe684434d09d29753466735` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a.md` (hash only; scope taken from the request) | `b8259f7766fc30daa71461ea7fc442035fc7e94e4508d71c2eb90e850bd06c76` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_5_Claude_Review.md` | `dce65c4e6746158de3d9b983c35084c1082a25147e1c8e786ab5c7c86ecb75f2` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` (§9.4, §9.6 in part, §10, §16) | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` (§4–§7, §12) | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` (§9.5) | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` (R5, T167, by grep) | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` (F-46; grep for "tension") | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `.dev/wt11a6/src/upms/search.py` (`_lexical_tokens`, `Outcome`, `_complete`, `_skipped`, `_matches`, `_largest`, `_bm25`, `_coordination_population`, `_span_key`, `_blocks`, `execute` through BM25, `_identifiers`, `_unknown_so_far`, `_total`, `_content` continuation issuance, serialization of `skipped`) | `c7862c1f7c48e632eed699879294653e711c073944915f21eea360bf08281848` |
| `.dev/wt11a6/src/upms/index.py` (`Part`, `Execution`, `positive_atoms`, `_tokens`, `_keyed`, `_applicable_rules`, `pruned_matches`, the fact helpers, `Snapshot.__init__`, `evaluate`, `_present_renderings`, `_evaluate`, `term_statistics`, `_unavailable`, `published`) | `9973406c17c11575abcd1149fe93e0dffc4c18ff279f522e5e610795ab8f35dc` |
| `.dev/wt11a6/src/upms/e2.py` (`lookup`, `ExactExecution`, `evaluate`) | `58428b18dd9d259b0e62f57b16fb1789a0ed86b39175b8a6494db067d94cd960` |
| `.dev/wt11a6/src/upms/lexical.py` (`Path`, `Atom`, `_paths`, `compile_plan`) | `261a62d176482d15568b2bb7af0ad6703ae95765a692bc7331fb020d752af2e6` |
| `.dev/wt11a6/src/upms/analyzer.py` (`rule`, `_word_ranges`, `analyze`, `query_analyses`) | `4e7b5d06ab201327bd4a953c089e7c6271af5cd71e60351c1db0cf187c462192` |
| `.dev/wt11a6/src/upms/index_jobs.py` (`evaluate`, lines 205–219; segment ranges by grep) | `a4b8cae8a3558ab84cb7c883a83f94229682a2e4a50000e675c5778ce9b44c2f` |
| `.dev/wt11a6/src/upms/authz.py` (`readable`, `require_scope`) | `3e986dceadb64e116239b241e7cf0a9bcba87c5cf4dd7ab4a70c10d5230507bc` |
| `.dev/wt11a6/src/upms/reads.py` (`readable_scopes`) | `3b1b76d5b86abf6f6b0e57a6a39e1ed8c8cd793398b52f9f5fd5bef2722802cd` |
| `.dev/wt11a6/src/upms/README.md` (I-89, I-91 and I-103 by grep; I-200 and I-207) | `238dc7bf55c1996604b7c9d975ecec6a118a7dc9de7ee105760901eed88c893c` |
| `.dev/wt11a6/tests/test_increment11a.py` (`Ranking`) | `4e480e4aa49f6fc672dbd6dad22351c3891e463280860618719e2d305ffe9ba7` |
| `.dev/wt11a6/tests/test_increment11a_db.py` (`SearchCase`, `RepairsOne` diff, `RepairsFive`) | `ebfbc49baa336e175c30aba26ee087efa7aad8646126b0b6b0cf0b680e485a47` |
| `.dev/wt11a6/tests/review_mutants.py` (diff; `run_suite`; module selection in `main`) | `f6732fa8f401f547b042b16cd159234d6a24ff880fb1d7559e11df9288dafa2e` |
| `.dev/wt11a6/tests/README.md` (round-six table) | `c02a62b10ab40e3c814adf1a5097e34a0687d7ae9555286f78fa8074c03d7e8a` |
| `.dev/wip/oq16/draft.md` (§9) | `ee127ea45098b7452233afc075382b60475db196072f5bc6aa10021cab28b8b8` |
| `.dev/logs/wt11a6_t1.log` | `e1efc298226537541c8452e88965c5fb9c027ac312e654f4e703e868c87f57ff` |
| `.dev/logs/wt11a_unix5.log` (in progress when read) | `ebc5cc51e60b5eaeee2538144a8836987e147384956cd995ade6c556b1933ea5` |

**Logs:**
- `wt11a6_t1.log` reads "Ran 54 tests … OK, exit 0" and does not name its commit.
- `wt11a_unix5.log` has no summary line yet and no `FAIL` or `ERROR` lines.
- No `.dev/logs/m11a10_s*.log` exists, so no mutant outcome at `3ef0bfc` or `789d083` is evidenced.

## 3. SERIOUS CHALLENGES

**No new SERIOUS CHALLENGE.**
- Every finding below is an implementation or documentation defect against unchanged accepted text, and each has a bounded repair.
- The author has already routed R5-1's residue to the owner and D3 as a stated limit with an owner question. I assess how accurate that statement is under R6-4. It is not a challenge of mine.
- SC-I11A-01, -02 and -03 remain with their owners. I did not re-assess them.

## 4. Disposition of R5-1 to R5-6

| Item | Disposition |
| --- | --- |
| **R5-1** an unordered window offers no continuation | **Repaired in the common case; residue stated. The repair causes R6-2 and R6-3 and weakens R6-6.**<br>**What holds.** `_blocks` (search.py:741) yields blocks of 1, 2, 4, … groups, capped at `BLOCK_ITEMS` items, and never cuts inside a group (it yields only on a new group, and group identity is `item[1]`).<br>• A stop in block k > 0 draws every `lowest` entry from block k: the block-start key, that block's coordination checkpoint, or `undecided`, which is reset for each block and built only from the block's spans.<br>• So `first ≥ start(block k) > 0`, and `frontier ≥ end(block k−1) > after`. The chain always progresses, and `starts[...]` cannot raise `KeyError`.<br>**Traces in a fresh database.** `five()` gives the blocks [r0], [r1, r2], [r3, r4]. A stop at read 1, 2, 3 or 4 keeps, respectively, r0; r0 and r1; r0 to r2; r0 to r3. Each continues.<br>**R5-1(a)**, the cut delta scan: it can no longer make a window unordered unless the delta lies in block 0.<br>**R5-1(b)**, unordered and capped: an unordered window is never trimmed (`trimmed = … and not unordered`, search.py:999), so `candidate_cap` is never recorded without a continuation.<br>**Residue.** A stop before block 0 or inside block 0 still yields an unordered window with no continuation. I-207 states this, and the owner question puts it to the owner.<br>Not trimming creates a cap overrun: R6-5. The stated condition is inaccurate: R6-4. |
| **R5-2** never-decidable keys clamp the window | **Repaired across executions; residue within one execution (R6-4, Low).**<br>Line 916 now clamps only executions with a `work_budget` part. Round five's two-scope trace (B unbuilt) no longer clamps.<br>I checked that the work_budget reason still surfaces for stops in:<br>• the delta;<br>• a segment;<br>• the incident rescan;<br>• the rendering route (`_skipped` recurses);<br>• E2 lookups and lexical leaves (`_skipped` recurses into `ex.e1`).<br>**Double release or skip.** A key left undecided for another reason is passed by the frontier, never released, and reported in `skipped` with its reason. `_unknown_so_far` then carries `u`, so the final total is `unknown`. I found no double release and no dishonest total or absence.<br>**Residue.** `unevaluated()` still returns every undecided ref of a budget-stopped execution, including that execution's `uncovered_range` gap spans, `atom_not_representable` spans and E2-delta spans. Those still clamp. The effect is only reduced progress, because a stop in block k > 0 still keeps block k−1. |
| **R5-3** the incident rescan left pruned rows decided | **Repaired.** `out.evaluated.difference_update(...)` (index.py:614) runs before the rescan, so a halted rescan leaves the rows undecided and they clamp.<br>**Conservative nit.** A row already confirmed in the same execution stays in `checked`, so the rescan does not re-add it to `evaluated`.<br>• This happens under I-89's lowest-watermark delta, where rows of appended segments are also delta rows.<br>• Such a row then looks undecided after a complete rescan.<br>• This only lowers the clamp. It is never dishonest. |
| **R5-4** n-gram positions each counted | **Repaired.**<br>• `_bm25` now sums positions only when `stream == "word"` and takes the best n-gram for `bigram`/`trigram` paths. The fallback `database` case returns to max(1.48f, 1.99f), and a single Chinese word counts one bigram.<br>• **Latin words inside a zh-ruled span** are also emitted into the `bigram` stream as whole words. That path now counts one word, but the word path's sum still wins the max, so phrases are unaffected.<br>• **Residual ordering-quality effect** (not a defect): an unspaced CJK run in a fallback-ruled span scores one trigram, while a zh-ruled span scores the sum of its jieba words. For multi-word CJK runs, zh spans outrank fallback spans by about the word count. I-200's claim ("n-gram spans do not outrank word-analyzed ones for that reason") is accurate. It does not state the reverse bias. That is for the bench (D2 §6). |
| **R5-5** an oversized group loses its later hits | **Repaired as stated.** `inside` sets `next_cursor = last` (search.py:1014), and the next window evaluates the rest of the group.<br>**Consequence I-207 does not name.** `_present_renderings` (index.py:385) presents a satisfied rendering as `via: rendering_insertion` with empty ranges whenever its source is not matched in the same execution. In the continuation, the group's later renderings that match only in copied text are therefore released as separate items labeled `rendering_insertion`.<br>Insertion matches are still decided correctly, because `confirm` reads the source through `render_input`.<br>The trigger needs more than 200 matching renderings of one source, so the severity stays Low. |
| **R5-6** probabilistic group-cut test | **Not repaired, and weaker than before (R6-6).** |

## 5. New findings

### R6-1 — Medium, blocking: the coordination-population stop counts records the reader may not read

**Location:**
- `search._coordination_population`, search.py:684–690: `"records": len(rows) - number`, added in this range.
- `rows` is selected by scope, archive state and bound only (search.py:678–681). `authz.readable` and `rendering.inactive` are applied per row after the stop check.

**Accepted text contradicted:**
- D1 1.22 F-46 item 2: "Coverage speaks only of records the reader may know exist … Hidden records are never counted".
- D2 1.11 §7.2 item 3: "no displayed number … is computed from hidden content".
- Annex 6.28 T167: in the same-resource-outcome case, coverage must be identical.

**Counterexample:**
1. Caller C can read scope S. S holds coordination records X and Y, in commit order. X carries a restriction tag that denies C read; Y is readable.
2. C searches. The budget passes while eligibility is fixed for a large span population, so `budget_only()` already returns `work_budget`.
3. `_coordination_population` then halts at row 0 and appends `{"part": "coordination records", "records": 2, "reason": "work_budget"}`.
4. That part is serialized unchanged into `coverage.execution.skipped` (search.py:1742).
5. In the world without X, the same stop point yields `records: 1`.
6. **Result:** the difference is a count of hidden records.

**Bounded repair:**
- Restore `records: None` for this part.
- Or count only rows that pass the same readability and activity filter before the stop. For example, filter readable rows first in SQL or in a cheap pass, and checkpoint over that list.
- **Test:** an embargoed coordination record with a frozen clock that passes before the population loop. Assert that `records` is null or equals the readable count.

### R6-2 — Medium, non-blocking (liveness and cost): identifier hits keyed ahead trigger the in-loop cap after a one-group block, so the chain advances one group per window

**Location:**
- `execute`: `_identifiers(..., found ... if key > after ...)` (search.py:870–872) fills `out.hits` with every identifier target after the cursor.
- The in-loop check `if len(out.hits) >= CANDIDATE_CAP and index_of_block + 1 < len(blocks)` (search.py:956) counts all of them.
- After the loop, hits keyed past `frontier` are dropped.

**Counterexample:**
1. A coordination key K has 250 readable records, committed after 5,000 other items. The query names K.
2. **Window 1:** block 0 holds one group (g0). After it, `len(out.hits) ≥ 250 ≥ 200`, so the window is capped and stops.
   - Only hits keyed ≤ end(g0) are kept, which is zero or one item.
   - `next_cursor = frontier = end(g0)`, and `candidate_cap` is recorded.
3. **Window 2:** identifiers are resolved again with `key > end(g0)`, and the same thing happens at g1.
4. **Result:** about 4,750 windows, each releasing nothing, each re-paying eligibility, the coordination population and identifier resolution, before any of K's records is reached.
   - In practice the targets are unreachable within a 1-hour token.
   - Each window is honest: total `lower_bound`, with a continuation.
5. **Before this round:** at pilot scale the single 20,000-item block never triggered the in-loop check, the trim released 200 per window, and progress was at least one 20,000-item block.
6. Round five already noted the side effect ("progress is at least one block"). With one-group first blocks it becomes this collapse.

**Bounded repair:**
- Count toward the in-loop cap only hits keyed ≤ `block[-1][:3]`, for example `sum(keys[r] <= block[-1][:3] for r in out.hits) >= CANDIDATE_CAP`.
- **Test:** `CANDIDATE_CAP = 2`, six plain records, then three records under one key. Assert that the first window covers more than one group, or that the walk finishes in at most about three windows.

### R6-3 — Medium, non-blocking (cost; unmeasured; stated text wrong): block growth multiplies per-block fixed work by about log₂ of the groups in a window

**Location:**
- `_blocks` and its docstring ("about log2 of the block count"), search.py:741.
- I-207's R3-4 limit ("about `segment spans / BLOCK_ITEMS` times per member and window").
- `index_jobs.evaluate`, which opens a new `psycopg.connect` per E1 evaluation (index_jobs.py:214).
- `Snapshot._evaluate`, which runs the index-key check and, for each touched segment, `select_candidates`: it fetches and decodes the summary (the whole dictionary) and the statistics, then the whole postings.

**Cost:**
- A window over G groups now has ⌈log₂(G+1)⌉ blocks (for up to 32,767 groups) instead of one.
- Every block repeats, for every member and every touched scope (twice when the block holds renderings): a new connection with the pruning-incident query, the key check, and a whole-segment decode.
- **Example:** a rare-term query with 9 lexical members (`query_text` plus 8 alternatives) over one scope with one 10,000-span segment.
  - Before: 9 decodes and 9 connections.
  - Now: 14 blocks, so about 126 of each.
- **Not a contradiction of accepted text:** budgets stop the work honestly.
- **Material risks:**
  - D2 §12 keeps core §14.2's pilot target (p95 ≤ 500 ms warm) in force, and this multiplies the D2 §7.1 terms `W_route` and `W_exec`.
  - Budget-limited answers and first-block stops (the R5-1 residue) become more likely, above all under orientation's 0.2 s cap.
- In cap-limited windows, small first blocks reduce overshoot, so the net effect depends on the workload. It needs a bench measurement.

**Bounded repair:**
- Within one `execute` call, cache each segment's decoded dictionary and postings per plan across blocks (in memory only, not at rest; D4 §9.6 concerns storage). Read `e1_pruning_incident` once per window.
- Or start the doubling at a block of a few hundred items.
- Correct the docstring and I-207's R3-4 sentence either way, and measure at the bench.

### R6-4 — Low (documentation and owner-question accuracy): the stated R5-1 limit and the R5-2 sentence misdescribe their conditions, and draft §9 is stale

**Location:**
- I-207 (README.md:577);
- `.dev/wip/oq16/draft.md` §9;
- `execute` line 916.

**Problems:**
1. **"its first group alone exhausts the engine cap."** Block 0's cost is mostly independent of the group's size. It is every member's evaluation over every segment the group touches (connection, key check, whole-segment decode; R6-3). With nine alternatives over a large segment and a 0.2 s cap, block 0 may routinely exceed the cap.
   - The draft's "nearly always keeps an earlier block" is unmeasured.
   - The owner should be told the condition is "the first block's evaluation", and that its frequency is unmeasured.
2. **The owner question's options omit some consequences.**
   - The no-continuation window is also never trimmed (R6-5).
   - Page continuations are still issued when more than `page_size` items remain. Those re-run the window at the same cursor, which weakens "a token at the same cursor would only repeat".
3. **Draft §9 "What the implementation does" is stale.**
   - It still says "blocks of 20,000 items"; blocks now grow from one group.
   - It still says a stop "ends the window at the last complete block"; it now ends before the group of the smallest undecided key.
   - Its "Stated limits" list omits R3-8, R4-4, R4-7, R5-3 and R5-5, which I-207 now carries.
4. **I-207's "parts left undecided for another reason … do not hold the window back"** is true only across executions (R5-2 residue).

**Repair:**
- Restate the condition as "the fixed work or the first block's evaluation", and state the per-block fixed costs.
- Refresh draft §9 from I-207.
- Narrow the R5-2 sentence, or clamp only on refs of `work_budget` parts: the part's rows minus `evaluated` and `matches`.

### R6-5 — Low: an unordered window can release more than `CANDIDATE_CAP` candidates without the `candidate_cap` event

**Location:** `trimmed = len(ordered_keys) > CANDIDATE_CAP and not unordered` (search.py:999), together with unbounded identifier expansion: a coordination key resolves to all its records (search.py:1249–1255).

**Counterexample:**
1. The query names a key with 300 readable records.
2. Resolving them, or the eligibility fixing, exhausts the budget, so block 0 starts with the budget passed and the window is unordered.
3. **Result:** all 300 hits are kept, `out.capped` stays false, no `candidate_cap` event is recorded, and no window continuation exists. Pages still continue.
4. This exceeds D4 §16's "Candidate cap: 200 candidates" without the event the row requires.
5. tests/README acknowledges the shape ("needs more identifier hits than the cap") but states no limit for it.

**Repair:**
- Bound identifier expansion at `CANDIDATE_CAP`, recording `candidate_cap` and a skipped part (`identifier`/`identifiers after the cap`, with a count).
- Or trim the unordered window and add that part, and fold the case into the owner question.

### R6-6 — Low to Medium (tests and evidence): R5-6's repair makes `c11a_r5_cursor_inside_group` killable with probability at most ½, and never on a fresh class database

**Location:** `RepairsFive.test_R4_3_a_cap_cut_never_separates_a_rendering_from_its_source` (test_increment11a_db.py:871–886). The mutant `c11a_r5_cursor_inside_group` changes only the trimmed branch (search.py:1017).

**Trace:**
1. The loop stops at the first n ≥ 2 for which some pair has R > S. By construction every earlier pair has R < S, except pair 0 when n = 2. The guaranteed pair is the last source, and no hit follows it, so no cut ever falls after it.
2. A rendering that matches only copied text is not a hit alongside its source.
3. **Cap 1** never reaches the mutated branch under growing blocks. The in-loop cap after a block with one hit cuts at `frontier`, which is the group end. So the comment "with a cap of one, a cut falls after every source" is false.
4. **Cap 2** with two sources never trims.
5. **The only kill:** n = 2 with R0 > S0 (probability ½), and S0 and S1 in the same block, so that cap 1 trims there.
   - That second condition depends on how many groups earlier `RepairsFive` tests left in the class database.
   - It fails when S0 ends its block, for example as the first group of a fresh database.
6. Round five's kill probability was 15/16.

**Other gaps:**
- No test reaches R5-2, R5-3, R5-5, R6-1, R6-2 or R6-5. The round-six table is honest about the first three.
- No mutant log exists at `3ef0bfc` or `789d083`, and the whole-suite run is unfinished.

**Repair:**
- Build pairs until a pair with R > S exists, then add one more plain matching source.
- Run under `one_block()` with `CANDIDATE_CAP` set so the trim falls right after that pair's source. Or test the window cut offline on synthetic keys.
- Record the mutant outcomes.

**Other checks (no defect found):**
- **Confidentiality on the other changed paths:**
  - `_blocks`, `lowest`, `starts`, `group_end` and `inside` use only the eligible stream;
  - BM25 statistics remain eligible-only (`term_statistics`);
  - cursors travel only in the authenticated token.
- **Cap check, frontier and group ends under growth:** correct, apart from R6-2's counting.

## Recommendation

**NO-PASS for increment 11a within its stated scope.** This is not a PASS of record.

**What it rests on:** R6-1, a concrete trace.
- A budget stop in the coordination population reports `records` counted over rows not yet filtered for readability.
- Two worlds that differ only by a coordination record hidden from the reader show different coverage. That contradicts D1 F-46 item 2, D2 §7.2 item 3 and T167.
- The repair is one line.

**Other findings:**
- R6-2 and R6-3 do not contradict accepted text, but they are material regressions caused by R5-1's repair. They should be fixed or measured before the Astra pass.
- R6-4 to R6-6 are non-blocking.
- R5-1's residue is acceptably handled as a stated limit routed to the owner and D3 (D-147), once its statement is corrected (R6-4).

**What I checked:**
- `_blocks`: growth, group integrity and the item and group caps.
- Every `budget_block` and `lowest` site (block start, route parts, coordination checkpoint), against the frontier and `starts`.
- Unordered detection, the trim, `inside`, every `next_cursor` path, and continuation issuance in `_content`.
- Identifiers against the in-loop cap and later windows.
- `unevaluated()` against E1 `evaluated`/`matches`: delta, segments, pruning, incident rescan, gaps, `_unavailable`, the rendering route, `_present_renderings`.
- E2 three-valued unknown.
- R5-2's reason test across part kinds.
- `_total` and `_unknown_so_far`.
- BM25 across word, bigram and trigram streams, zh Latin runs, CJK runs, phrases, alternatives, negation and E2 literals.
- Confidentiality of every changed line.
- All changed tests, and the five changed or new mutants.

## Disclosures

- **Material findings:**
  - blocking: R6-1 (Medium);
  - non-blocking: R6-2 and R6-3 (Medium), R6-4 and R6-5 (Low), R6-6 (Low to Medium);
  - residues recorded under R5-2, R5-3 and R5-5.
  - I launched no agents or tools beyond the read-only shell commands in §1.
- **Realized results and null envelope:**
  - I produced only hash and Git observations and static traces.
  - I reviewed the tails of `wt11a6_t1.log` (54 tests OK, commit not named) and `wt11a_unix5.log` (in progress, no FAIL or ERROR lines), and found that no `m11a10` mutant logs exist.
  - I ran nothing and prepared no gate evidence.
  - I establish nothing about:
    - suite or mutant outcomes at either commit;
    - latency, or the real cost of R6-3 (the decode and connection counts are derived from the code path, not measured);
    - how often first-block stops occur at the real caps;
    - retrieval quality;
    - concurrency.
  - I did not examine:
    - `similarity.py`, `rendering.py` (beyond calls), `coordination.py`;
    - `_exact_elsewhere`'s body, `_memory_result` and `_rendering` (beyond the skipped serialization);
    - the daemon and MCP wiring;
    - `index_jobs.py` beyond `evaluate` and its segment ranges;
    - the SC-I9 watermark readings behind I-89 (I treated them as standing).
- **Variants:**
  - I evaluated no variant by execution.
  - By reasoning only, I traced:
    - `BLOCK_ITEMS` at its default and at 1; `CANDIDATE_CAP` at 1, 2 and 200;
    - fresh and shared class databases; one and two scopes; 1 and 9 members;
    - stops before generation, at a block start (k = 0 and k > 0), in the delta, mid-segment, in the incident rescan, in the rendering route, at the coordination checkpoints and in the coordination population;
    - identifier counts of 1 and of more than the cap;
    - rendering ID order R > S and R < S;
    - the `en`, `zh` and fallback BM25 paths.
  - Nothing was selected on results.
- **Recorded tensions against D1 and D2:**
  - I read D1 1.22 F-46; D2 1.11 §4, §6, §7 and §12; D4 0.51 §9.4, §10 and §16; core 6.29 §9.5; annex 6.28 R5 and T167.
  - I grepped `workplans/active/` for "F-46", "SERIOUS CHALLENGE", "SC-I11A" and "candidate_cap"/"continuation" in owner decision files:
    - F-46 appears only in the 11a review records and requests;
    - no owner decision mentions continuation or the candidate cap.
  - I did not read the D1 tension maps (W, X), the full owner decision records or the standing SERIOUS CHALLENGE records, so I cannot exclude a tension recorded there.
  - I found none against F-46 item 2, D2 §7.2 item 3 or §7.4, D4 §16 or core §9.5's continuation sentence.
  - **What each finding relies on:**
    - R6-1: F-46 item 2, D2 §7.2 item 3 and T167;
    - R6-3: D2 §7.1 and §12 (with core §14.2, read through D2);
    - R6-5: D4 §16;
    - R5-4: D2 §6 and the unratified I-200.
