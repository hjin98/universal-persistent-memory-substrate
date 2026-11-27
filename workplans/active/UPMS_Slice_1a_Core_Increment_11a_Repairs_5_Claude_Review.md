# UPMS Slice 1a-core Increment 11a Repairs Review, Round Five (Claude, not independent)

## 1. Reviewer, harness and date

- **Reviewer:** Claude (Anthropic), Opus 5.5 (`claude-opus-5-5`). The author of the repairs is also Claude, so under AGENTS.md this review is **not independent**. It cannot stand in for the Codex (Astra) pass that must come before any PASS of record.
- **Harness:** Claude Code subagent, read-only. I used only `git log`, `git show`, `git diff`, `git status`, `git rev-parse`, `grep`, `sed -n`, `awk`, `tail`, `head`, `ls` and `sha256sum`.
- **Date:** 27 November 2026.
- **Subject:** `11141cb..3ef0bfc` (one commit) on `upms-increment-11a`, worktree `.dev/wt11a`.
  - HEAD is `3ef0bfcee8fac587f5896873b4ad18e418ddc159`.
  - `git status --short` shows only the untracked `.claude/` and `.mcp.json`.
  - `e2.py` and `lexical.py` are unchanged in the range; their hashes equal the round-four record's.
- **What I did not do:**
  - I created, changed or deleted no file.
  - I ran no test, mutant, database, server or Python code.
  - Every counterexample below is a static trace through the code at `3ef0bfc`. None was observed in a run.
- **Anchoring:**
  - I read the request and the round-four record (R4-1 to R4-8). I did not read the Astra review or the round-two and round-three records.
  - I rebuilt the contract from D4 0.51 §9.4, §10.3–§10.5, §10.9 and §16, D2 1.11 §6 and §7.4, core 6.29 §9.5 and D1 1.22 F-46, then traced the code against it.

## 2. Files read and their SHA-256

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a_Repairs_5.md` | `5948d68c7b8a05b6b49c290bbee9c03d2ba28a792d11500218f39ea584292f92` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a.md` (hash only; scope taken from the request) | `b8259f7766fc30daa71461ea7fc442035fc7e94e4508d71c2eb90e850bd06c76` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_4_Claude_Review.md` | `ecd5274c57ef359022aac0dbc5db64aec0298ea0ac951417454c128f19a2968e` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` (§9.4, §9.6 in part, §10.3–§10.7, §10.9, §16) | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` (§6, §7.4) | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` (§9.5) | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` (grep for "continuation"; R5 line, T167) | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` (F-46) | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `.dev/wt11a/src/upms/search.py` (`_bm25`, `_span_key`, `_blocks`, `execute`, `_identifiers`, `_complete`, `_skipped`, `_matches`, `_total`, `_unknown_so_far`, `_content`, `_memory_result`, `_rendering`, continuation intake) | `ae552bfbcb73d65f8ae5e4f210fd29ac8f4361120ffe959599d386f7861ad3c7` |
| `.dev/wt11a/src/upms/index.py` (`Execution`, `positive_atoms`, `_tokens`, `_applicable_rules`, `Snapshot.evaluate`, `_present_renderings`, `_evaluate`, `term_statistics`, `_unavailable`) | `5f97200659efa8d20d6a72390045114435e3c5f25daf0ffd2903f46a0b9bf815` |
| `.dev/wt11a/src/upms/e2.py` (`ExactExecution`, `evaluate`) | `58428b18dd9d259b0e62f57b16fb1789a0ed86b39175b8a6494db067d94cd960` |
| `.dev/wt11a/src/upms/lexical.py` (`Path`, `Atom`, `_paths`, `compile_plan`) | `261a62d176482d15568b2bb7af0ad6703ae95765a692bc7331fb020d752af2e6` |
| `.dev/wt11a/src/upms/analyzer.py` (`rule`, `analyze`, `query_analyses`; not hashed) | — |
| `.dev/wt11a/src/upms/index_jobs.py` (`evaluate`, lines 206–220; not hashed) | — |
| `.dev/wt11a/src/upms/README.md` (I-200, I-207 diff) | `aee8b6d7210f53b8124a9dd985126b3c2dfced26214dac37dfc24809f44e034c` |
| `.dev/wt11a/tests/test_increment11a.py` (diff) | `823d00db541525b67184dbdcd94821acf3668b907947871c7da48869dd699773` |
| `.dev/wt11a/tests/test_increment11a_db.py` (RepairsFour, RepairsFive, `SearchCase` helpers) | `ea710b7b27bcb6998d24486939bb8fd8ef3c1f316e5734bda1a73d69454cda60` |
| `.dev/wt11a/tests/review_mutants.py` (diff) | `8d86ff27eb678d87e593cbc0d26f12736315ca4a0443afa076335cde6928f599` |
| `.dev/wt11a/tests/README.md` (round-five table) | `791acf16a4e9ef3e103c65c8d6e9ffa386ad10de61db3cad67c49acc03f0a6ce` |
| `.dev/logs/wt11a_t11.log` | `3a40429d2d3e2def45c8b4a169eb3b90b4cd89b55b6f505c6bb6647600a224d8` |
| `.dev/logs/wt11a_unix5.log` (in progress when read) | `8c1c7ebd978ed900d395eba6fb3b05c3b7915600346e6adf9e518b559ac1e3d8` |

**Logs:**
- `wt11a_t11.log` reads "Ran 52 tests … OK, exit 0" and does not name its commit.
- `wt11a_unix5.log` had no summary line yet, and no `FAIL` or `ERROR` lines.
- No `.dev/logs/m11a10_s*.log` existed when I looked, so no round-five mutant outcome is evidenced.

## 3. SERIOUS CHALLENGES

**No new SERIOUS CHALLENGE.** The findings below are implementation defects against unchanged D4, D2 and core text, and each has a bounded repair.

R5-1 has one residue that may need D3. It arises only if the repair cannot guarantee progress, that is, when the fixed per-window work or the first group alone exceeds the engine cap. A continuation token at the same cursor would then repeat itself, and core §9.5's "a continuation token" could not be met usefully. I do not raise this as a challenge because it is not shown to occur at the cap values.

I did not re-assess SC-I11A-01, -02 or -03; they remain with their owners.

## 4. Disposition of R4-1 to R4-8

| Item | Disposition |
| --- | --- |
| **R4-1** a stop in the first block discarded checked matches | **Partly repaired.**<br>**What holds.** The round-four counterexample now keeps r3 and r4 (the `unordered` branch). For a stop inside a route part, the clamp at `starts[min(lowest)[:2]]` keeps exactly the groups before the smallest undecided key of the stop block. I traced it for:<br>• a halt before a segment;<br>• a halt mid-scan;<br>• a halt during the rendering route;<br>• an E2 three-valued `unknown`;<br>• a coordination stop (every 256 records);<br>• a stop at a block start (k = 0 and k > 0);<br>• two members and two scopes.<br>`frontier > after` always holds when `first > 0`, so the chain cannot loop. `starts[...]` cannot raise `KeyError`: every undecided ref comes from the block's own spans.<br>**Residues:**<br>• the unordered branch issues no continuation, contradicting core §9.5 and D4 §16 (R5-1);<br>• keys that can never be decided clamp the frontier and block progress (R5-2);<br>• a pruning-incident rescan cut by the budget leaves rows counted as decided (R5-3). |
| **R4-2** identifiers lost below the cursor | **Repaired.**<br>• Round four's trace (X before a1–a3, `BLOCK_ITEMS = 1`, stop at block 2) now releases X in window 0 (X ≤ frontier = key(a1)), and window 1's `key > after` filter prevents a second release.<br>• Combined with the cap, an identifier hit past the frontier is dropped and found again, because its key exceeds the next cursor.<br>• An identifier stop always leads to a block-0 stop, so the window is unordered and keeps what it found.<br>• I found no double release and no loss, apart from R4-4's key movement.<br>Side effect: identifier hits keyed far ahead count toward the in-loop cap check. That only shortens windows; progress is at least one block. |
| **R4-3** cap trim inside a group | **Repaired when every group is at most the cap.** I checked every `next_cursor` assignment:<br>• the frontier (a block end, or `items[first-1]`, the last item of the preceding group);<br>• `group_end` of the last kept hit;<br>• the budget block's end.<br>Each is a group end. A rendering is therefore always evaluated in the same window as its source.<br>**Residue:** when one group holds more hits than the cap, the cursor jumps to the group's end and its remaining hits are never released (R5-5, Low). |
| **R4-4** rendering key moves with source eligibility | **Accepted as a stated limit** (I-207). |
| **R4-5** phrases scored by the best token | **Repaired for word paths.** "database migration" under the `en` rule now sums its two words.<br>**But the change makes a word's trigrams (and a CJK word's bigrams) each count**, which contradicts the new I-200 text (R5-4). |
| **R4-6** fields present on some entries only | **Repaired.** At the end of `execute`, every skipped part gets `records` and `chunks`, and the similarity status gets `withheld_as_exact_elsewhere`. All appends happen before that point (including `_exact_elsewhere`).<br>Nit: the `coordination`/`coordination records` stop part in `_coordination_population` carries `records: null`, although `len(rows) - index` is known. |
| **R4-7** `u` over-reports | **Accepted as a stated, conservative limit** (I-207). |
| **R4-8** tests did not reach the failing shapes | **Largely addressed.** New tests cover:<br>• a stop in the only block;<br>• a stop inside the only block;<br>• identifiers with a budget stop and with the cap;<br>• a source and rendering at a cap cut;<br>• a two-word phrase.<br>`test_R3_8` now asserts the kept match and its continuation.<br>**Residues** (R5-6):<br>• the R4-3 mutant is killed only with probability 15/16;<br>• no test reaches R5-1 to R5-5;<br>• no round-five mutant outcome is recorded;<br>• the whole-suite run is unfinished. |

## 5. New findings

### R5-1 — Medium, blocking: an unordered window offers no continuation, contradicting core §9.5 when the delta scan is cut, and D4 §16 when the window is also capped; trimmed checked candidates are then dropped unnamed

**Location:** `search.py` `execute`, specifically:
- `else: frontier, unordered = None, True`;
- the trim `ordered_keys = ordered_keys[:cut or CANDIDATE_CAP]`;
- `if unordered: out.next_cursor, out.resume = None, None`;
- the similarity step `elif locator.revision in keys …: continue`.

In `index._evaluate`, the delta is scanned before the segments.

**Counterexample (a): a cut delta scan.** This is the shape of `RepairsFive.test_R4_1_a_stop_in_the_only_block…` with the budget passing one read earlier (`stopping_reads(1)`).
1. One scope has segment g (r0–r2) and delta r3, r4, all containing `w`. Default `BLOCK_ITEMS`, so there is one block.
2. `scan(delta)` confirms r3. Before r4, `stop` returns `work_budget`, giving `E1 delta: work_budget`. `evaluate_segment(g)` halts at once.
3. `undecided = {r0, r1, r2, r4}`, so `min(lowest)` is r0 (or an older span of g), at stream index 0. The window is unordered.
4. **Result:** exact = {r3}, total `lower_bound`, `budget_limited`, `continuation_token = null`, `next_calls = []`.
5. Core 6.29 §9.5 says the overlay scan, "if it cannot cover the gap, … returns explicit partial coverage **and a continuation token**". Here the delta scan did not cover the gap and no token is issued.
6. At pilot scale (under 20,000 items after the cursor, one block) this is every first-window stop that falls inside the delta scan. The delta scan reads every delta span canonically, and `DELTA_SPAN_TARGET = 10_000`.

**Counterexample (b): unordered and capped.**
1. Two lexical members (two alternatives) over one block of 5,000 spans. Member 1 completes with 300 matches. The budget passes before member 2 starts.
2. Every evaluation by member 2 stops immediately, so its whole block is undecided and the window is unordered.
3. The 300 hits are trimmed to 200 at a group end: `out.capped = True` and the event `candidate_cap` is noted. Then `next_cursor` is set to `None`.
4. **Result:**
   - `candidate_cap` is recorded without a continuation, contradicting D4 §16 ("coverage records the event `candidate_cap` with a continuation");
   - the 100 checked matches past the trim appear in no skipped part (the "population after the cap" part is appended only by the in-loop cap);
   - a similarity chunk on any of them is silently suppressed by `locator.revision in keys` (the R-17 rule assumes a later window, but none exists) and is not counted in `withheld_as_exact_elsewhere`;
   - F-46 item 3 ("Known losses … are listed") is only partly met.

**Not a contradiction:**
- The work-budget row of D4 §16 and D2 §7.4 require only "keeps what it checked … with the unevaluated part", which the unordered window does.
- I-207 states the no-continuation rule, but that is an unratified implementation reading. It cannot set aside core §9.5 or D4 §16.

**Bounded repair:** make progress in key order possible, so that the unordered case almost never occurs.
- Let the first block of every window be small and grow geometrically (for example 1, 2, 4, … groups, up to `BLOCK_ITEMS`). A stop in block k > 0 then always has a complete earlier block. The decode factor of R3-4 becomes about log₂ of the block count.
- Additionally, or alternatively, scan a block's segments before its delta, so that a stop leaves a decided key prefix for one member.
- In the remaining unordered case:
  - append a skipped part for trimmed checked candidates (`candidate generation` / `checked candidates after the cap`, with their count, reason `candidate_cap`);
  - never trim without a continuation; for example, refuse the trim and report `candidate_cap` with the extra items cut by the ordering of §6.
  - If a first group still cannot be decided within the cap, state that residue and route it to D3 (see §3).
- **Tests:**
  - (a) with `stopping_reads(1)`;
  - (b) with two members and a stop before the second;
  - one asserting a skipped part, or a continuation, whenever `candidate_cap` is an event.

### R5-2 — Medium (or a stated limit): keys that no window can decide clamp a budget-stopped window, so the chain ends although progress was possible

**Location:** `execute`.
- `undecided |= unevaluated(execution, spans)` is collected for every incomplete execution, whatever its reason.
- `lowest += [keyed(...) for ref in undecided …]` then clamps on all of them.

**Cause.** `unevaluated()` also returns spans that are undecided for reasons no later window removes:
- a scope whose E1 is unbuilt or whose index key is unavailable (`_unavailable`: `evaluated` stays empty);
- `atom_not_representable` spans;
- `uncovered_range` gaps;
- E2-delta spans that are `unknown` at query time (I-204).

In a window without a stop these are reported and generation passes them. In a stop block they become the smallest undecided key.

**Counterexample:**
1. Two readable scopes in one block. Scope B has no E1 segment yet and holds b at position 1. Scope A (built) holds a0–a2 at positions 2–4, all containing `w`.
2. `by_scope` evaluates B first: `e1_unbuilt`, so b is undecided.
3. A's segment scan confirms a0 and a1, then the budget passes before a2.
4. `lowest = {key(b), key(a2)}`, and `min` is b at index 0, so the window is unordered.
5. **Result:** a0 and a1 are returned and no continuation is offered.
6. Without B, the window would resume at a1 and the next window would find a2. b is never decidable by any window, so nothing was gained by stopping at it.
7. The same holds in a multi-block chain: once such a key is the first group after the cursor, every later budget stop in its block ends the chain.

**Bounded repair:**
- For E1, clamp only on refs that the stop itself left undecided: the rows of parts whose reason is `work_budget` or `candidate_cap`, minus `evaluated` and `matches`, plus the stopped coordination record.
- For E2, clamp on `unevaluated_spans` only when one of its lookups or leaves stopped for the budget; otherwise clamp on none.
- Alternatively, state the limit in I-207.
- Test: the two-scope trace above.

### R5-3 — Low: a pruning-incident rescan cut by the budget leaves the previously pruned rows counted as decided

**Location:** `index._evaluate`.
- `select_candidates` adds a pruned segment's rows to `out.evaluated` (`out.evaluated.update(...)` before `return Part("pruned", …)`).
- After an incident, `scan(rows, "pruning_disabled")` rescans them, but a `halt` returns without removing them.

**Counterexample:**
1. Segment g1 is pruned. Later in the same execution, g2 yields `false_negative_prune` (an incident).
2. The rescan of g1 halts at its first row with `work_budget`.
3. `unevaluated()` excludes g1's rows, so `lowest` may be empty and `frontier` becomes the block's end, or the clamp lands above g1.
4. **Result:** the continuation resumes past g1, whose rows the incident had made untrusted. Coverage shows `E1 segment: work_budget` for g1, but no window re-evaluates it.
5. The final total is `unknown` (through `pruning_disabled` and `u`), so no false exactness results. This is close to R3-5's stated limit, but that text covers only earlier blocks.

**Repair:** discard the rows from `out.evaluated` before the rescan (`out.evaluated.difference_update(s.ref for s in rows)`), or widen R3-5's statement.

### R5-4 — Medium (ordering only; non-blocking): R4-5's per-position sum makes each trigram of one word count, so n-gram-ruled spans outrank `en` spans, and I-200's new text is false

**Location:**
- `search._bm25`: `max over paths of sum over positions`;
- `index.positive_atoms`;
- `analyzer.analyze`: under the fallback rule, `trigram` stream tokens sit at one position per character.

**Cause.** An `und` query compiles each atom with the paths of all three rules. The fallback trigram path of `database` has six positions (dat, ata, tab, aba, bas, ase). Every span tagged with a language other than `en` or `zh-Hans`, `und` included, is fallback-ruled and carries trigram frequencies. `en` spans carry none.

**Counterexample:**
1. Query `database` over 10 spans of equal length:
   - E (`en`, contains "database");
   - U (`und`, contains "database");
   - eight `en` spans without it.
2. df(database) = 2, so idf ≈ 1.48. Each trigram of U has df 1, so idf ≈ 1.99.
3. Score(E) = 1.48f. Score(U) = max(1.48f, 6 × 1.99f) ≈ 11.9f, where f is the common tf factor.
4. U outranks E by about 8×, against 1.35× before this round. A two-word phrase sums about 16 trigram terms against 2 word terms.
5. A single Chinese word likewise counts twice through its two bigrams.
6. I-200 now says "A word's folded form, stem, bigrams or n-grams therefore never count twice". As implemented, that is not so.
7. `test_R4_5_units_are_built_from_the_compiled_plan` checks only that some path has length 2, so it cannot see this.

**Bounded repair:**
- Sum over a path's positions only for word streams; for an n-gram stream take the maximum (or the mean) over positions. Alternatively, score each query word range once by its best form across streams.
- Add a test with one `en` and one `und` span.

### R5-5 — Low: a single group with more hits than the cap loses its remaining hits

**Location:** `execute`: `cut or CANDIDATE_CAP`, then `next_cursor = group_end.get(last[:2], last)`.

**Counterexample:**
1. With `CANDIDATE_CAP` patched to 1: S matches, and its rendering R is an insertion match with R > S.
2. `ordered_keys = [S, R]`, so `cut = 0` and the window keeps [S]. `next_cursor` is the group's end, at or above R.
3. **Result:** R is never released, and the chain total omits it without a stated loss.
4. At cap 200 this needs at least 200 matching renderings of one source, which is unlikely. I-207's "is cut inside" implies the rest continues.

**Repair:** when cutting inside a group, set `next_cursor = last` (accepting a decision without the source for that group, stated), or keep the whole group.

### R5-6 — Low (tests and evidence)

- **`c11a_r5_cursor_inside_group` is probabilistic.** It is killed only if one of the first four renderings sorts after its source.
  - The cuts in all three subtests fall after S1–S4, and the same records are reused across subtests, so survival is (1/2)⁴ = 1/16, not the 1/32 the comment implies.
  - Repair: force R > S (generate until the ID order holds), or use more sources.
- **No test reaches** R5-1(a), R5-1(b), R5-2, R5-3, R5-4 or R5-5.
  - `test_R4_1_a_stop_in_the_only_block…` encodes the missing continuation (`assertIsNone(continuation_token)`).
- **Evidence:** no `m11a10` mutant log exists, and `wt11a_unix5.log` is unfinished.

**Confidentiality:** I found no leak on the changed paths.
- `lowest`, `frontier`, `group_end` and `starts` are computed from the caller's eligible stream.
- Cursors travel only inside the authenticated, encrypted token.
- BM25 statistics stay over eligible spans.
- The unordered branch releases only eligible hits keyed after the cursor, so nothing is counted twice across windows.

## Recommendation

**NO-PASS for increment 11a within its stated scope** (not a PASS of record).

It rests on R5-1, which has concrete traces:
- (a) a single-block first window whose delta scan is cut by the work budget returns no continuation token, against core 6.29 §9.5;
- (b) an unordered window that is also trimmed records `candidate_cap` without a continuation, against D4 §16, and its trimmed checked matches are dropped unnamed.

I-207's statement cannot turn either into a limit, because it would set aside accepted text; that needs the repair or an owner ruling.

R5-2 can instead be stated as a limit (D-147). R5-3 to R5-6 are non-blocking.

**What I checked:**
- Key construction, `_blocks`, and every `budget_block` and `lowest` site (block start, route parts, coordination checkpoint).
- `unevaluated()` against E1 `evaluated`/`matches` semantics (confirm, scan, select_candidates, pruning, incident rescan, gaps, `_unavailable`, rendering route, `_present_renderings`) and E2 three-valued `unknown`.
- `starts`/`group_end`, the frontier filter, `resume`, the trim and every `next_cursor` path, the unordered branch, and continuation issuance and intake (`u`, `n`, fingerprint).
- Identifier resolution before generation, with stops, the cap and later windows.
- `_total`, the envelope, `_memory_result` and `_rendering`.
- BM25 for words, phrases, alternatives, negation, E2 literals and each analyzer rule.
- The R4-6 field defaults.
- All new and re-anchored tests and the six new mutants.

## Disclosures

- **Material findings:**
  - blocking: R5-1 (Medium);
  - R5-2 (Medium, or a stated limit);
  - non-blocking: R5-4 (Medium, ordering only), R5-3, R5-5 and R5-6 (Low);
  - also the R4-6 nit on the coordination population stop part.
  - I launched no agents or tools beyond the read-only shell commands in §1.
- **Realized results and null envelope:**
  - I produced only hash and Git observations and static traces.
  - I reviewed the tails of `wt11a_t11.log` (52 tests OK, commit not named) and `wt11a_unix5.log` (in progress, no failures so far).
  - I ran nothing and prepared no gate evidence.
  - I establish nothing about:
    - suite or mutant outcomes at `3ef0bfc` (no `m11a10` logs exist);
    - latency, or how often budget stops fall in the delta scan or before a second member at the real caps (R5-1's frequency is argued from the code path, not measured);
    - the exact BM25 magnitudes beyond the arithmetic shown;
    - retrieval quality;
    - concurrency.
  - I did not examine `similarity.py`, `rendering.py` (beyond a grep), `authz.py`, the daemon or MCP wiring, `_exact_elsewhere`'s body, or `index_jobs.py` beyond `evaluate`.
- **Variants:**
  - I evaluated no variant by execution.
  - By reasoning only, I traced:
    - `BLOCK_ITEMS` at 1, 2 and 20,000, and `CANDIDATE_CAP` at 1, 2, 3 and 200;
    - one and two scopes, and one and two members;
    - stops before generation, at a block start (k = 0 and k > 0), in the delta scan, mid-segment, in the rendering route, during a pruning-incident rescan, in coordination matching and in identifiers, and stops combined with the cap;
    - rendering ID order R > S and R < S;
    - `en`, `zh` and fallback BM25 paths.
  - Nothing was selected on results.
- **Recorded tensions against D1 and D2:**
  - I read D2 1.11 §6 and §7.4, D1 1.22 F-46, D4 0.51 §10.3–§10.5, §10.9 and §16, and core 6.29 §9.5.
  - I grepped the retrieval annex 6.28 for "continuation", and listed which `workplans/active/` files contain "continuation token" (only older core candidates and annexes).
  - I did not read the D1 tension tables, the owner decision records or the standing SERIOUS CHALLENGE records, so I could not exclude a tension recorded there.
  - I found no recorded tension against D2 §7.4, D1 F-46 or core §9.5's continuation sentence.
  - R5-1 rests on core §9.5, D4 §16 and F-46 item 3. R5-2 rests on D2 §7.4 and core §9.5. R5-4 rests on D4 §10.3 item 6 and the unratified I-200.
