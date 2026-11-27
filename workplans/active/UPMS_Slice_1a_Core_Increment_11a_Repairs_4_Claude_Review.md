# UPMS Slice 1a-core Increment 11a Repairs Review, Round Four (Claude, not independent)

## 1. Reviewer, harness and date

- **Reviewer:** Claude (Anthropic), Opus 5.5 (`claude-opus-5-5`). The author of the repairs is also Claude, so under AGENTS.md this review is **not independent**. It cannot stand in for the Codex (Astra) pass that has to come before any PASS of record.
- **Harness:** Claude Code subagent. I inspected files read-only, using `git log`, `git show`, `git diff`, `grep`, `sed -n`, `tail` and `sha256sum`.
- **Date:** 27 November 2026.
- **Subject:** `94b567a..11141cb` on branch `upms-increment-11a`, worktree `.dev/wt11a`. HEAD is `11141cb74c1a8dd04a6d9c2b111a33ba9bcb5f0c`. `git status --short` shows only the untracked `.claude/` and `.mcp.json`; no tracked file is modified.
- **What I did and did not do:**
  - I created, modified, renamed or deleted no file.
  - I ran no test, mutant, database, server or Python snippet.
  - Every counterexample below is a static execution trace through the code at `11141cb`. None was observed in a run.
- **Anchoring:**
  - I read the request and the round-three record (R3-1 to R3-10), so I am anchored on their framing.
  - I did not read the Astra review or the round-two Claude record.
  - I rebuilt the contract from D4 0.51 §9.4, §10.1–§10.10 and §16, D2 1.11 §6 and §7, core 6.29 §9.5, and D1 1.22 F-46. I then traced the code against that contract.

## 2. Files read and their SHA-256

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a_Repairs_4.md` | `43fc80b7a11134ad223940ec0d038d32e3cc673fef1a94954f1501cd6b031d7f` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a.md` (§1–§4) | `b8259f7766fc30daa71461ea7fc442035fc7e94e4508d71c2eb90e850bd06c76` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_3_Claude_Review.md` | `ce9bd37f67efe82339763c09cc1c70a358b96bcdf82aaf66ac86cb247d5bc5e3` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` (§9.4, §9.6, §10.1–§10.10, §16) | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` (§6, §7.1–§7.4) | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` (§9.5) | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` (hash only, text not re-read) | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` (F-46, by grep) | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `.dev/wt11a/src/upms/search.py` | `787807c67e62bad5dbdee752106e635775cfa017e9ed0ebd9dba98c3a7622f9f` |
| `.dev/wt11a/src/upms/index.py` (`Snapshot`, `evaluate`, `_present_renderings`, `_evaluate`, `positive_atoms`, `_tokens`) | `8f888278706d245d8360041dd4d707622dd476a49f1e3d34642c338302839a00` |
| `.dev/wt11a/src/upms/e2.py` (`lookup`, `evaluate`, `ExactExecution`) | `58428b18dd9d259b0e62f57b16fb1789a0ed86b39175b8a6494db067d94cd960` |
| `.dev/wt11a/src/upms/lexical.py` (`Atom`, `compile_plan`, `Span`, `spans`) | `261a62d176482d15568b2bb7af0ad6703ae95765a692bc7331fb020d752af2e6` |
| `.dev/wt11a/src/upms/index_jobs.py` (`evaluate`, lines 206–220 only) | `a4b8cae8a3558ab84cb7c883a83f94229682a2e4a50000e675c5778ce9b44c2f` |
| `.dev/wt11a/src/upms/ids.py` | not hashed (read for ID ordering: 128-bit random base32) |
| `.dev/wt11a/src/upms/README.md` (I-200 to I-209) | `7be6e0bd0ba36274930864720c8ac036ec54d1478de4124fb789f495126631d4` |
| `.dev/wt11a/tests/test_increment11a.py` (diff) | `49642491752e0eb89f600a3466eae0d1d2f4f2f97e35be9193794cf33876581b` |
| `.dev/wt11a/tests/test_increment11a_db.py` (diff; F03; T143 budget block) | `a63f9e47edc75a1594526f703c04b025571585dc090c6251b9440896f4c9611a` |
| `.dev/wt11a/tests/review_mutants.py` (diff) | `8a51342ef69354c7cbd850b4e9d93aed6f2366f8546f4a861810f9a663f5aa37` |
| `.dev/wt11a/tests/README.md` (round-four table) | `64f9a56a35400151bdade9837f4c27c95c41d51a2254578782d48c023aa2222a` |
| `.dev/logs/wt11a_t11.log` | `357775a1443d4d8f0bb9f8b55bc4c1e9447ca20088be8ca0f1b74ddbc47e670a` |
| `.dev/logs/wt11a_unix4.log` (in progress when read) | `be439744b9f4c273cf3cb6f0cc547763f30c2d75f67b251cde346e7f182dffb5` |

**Logs:**
- `wt11a_t11.log` ends "Ran 45 tests … OK, exit 0". It does not name its commit.
- `wt11a_unix4.log` had no summary line yet.
- No `m11a9_s*.log` existed under `.dev/logs/` when I looked, so no round-four mutant outcome is evidenced.

## 3. SERIOUS CHALLENGES

**No new SERIOUS CHALLENGE.** The findings below are implementation defects against unchanged D4, D2 and core text. I did not re-assess the standing challenges SC-I11A-01, -02 and -03; they remain with their owners.

## 4. Disposition of R3-1 to R3-10

| Item | Disposition |
| --- | --- |
| **R3-1** cursor passes unevaluated population | **Partly repaired, and the repair introduces a regression.**<br>**What holds.** For a stop inside the block loop at block k > 0, `safe` is the last key of block k−1. Blocks never cut a group. Hits keyed after `safe` are dropped, and `resume = safe`. I traced four cases and found no key below the next cursor left unsearched:<br>• delta read before segment (the test's shape);<br>• two interleaved scopes;<br>• the coordination checkpoint;<br>• a stop followed by more than 200 surviving hits (`capped`, cursor at most `safe`).<br>A continuation is issued only when blocks or trimmed hits remain.<br>**Not repaired: the identifier route** (R4-2).<br>**Regression: a stop in block 0** throws away everything checked and issues no continuation (R4-1). |
| **R3-2** earlier windows' unknown | **Repaired.**<br>• `u` is computed from non-cap skipped reasons, excluding `similarity` and `ranking statistics`.<br>• It is carried unchanged on page tokens and recomputed onto window tokens.<br>• It is validated as `bool`, and `_total` honours it.<br>• I found no path that loses it.<br>Residue: it can over-report `unknown` (R4-7, Low). |
| **R3-3** rendering presentation depends on boundaries | **Partly repaired.**<br>• `_span_key` gives a rendering its source's position and group, so the two share a block. Several renderings of one source share one group, and the budget cut falls at a group end.<br>• Keys `(int, id, id)` are a total order with no ties: the revision is the third element, and each rendering has one cited source span.<br>• **But the window trim at the cap still cuts inside a group** (R4-3). |
| **R3-4** decode multiplication | **Accepted as a stated limit** (I-207). The factor is reduced by `BLOCK_ITEMS = 20_000` but not measured. That value feeds R4-1. |
| **R3-5** pruning incident per block | **Accepted as a stated limit** (I-207). |
| **R3-6** withheld proposals silent | **Repaired.**<br>• Withheld proposals are counted.<br>• A `similarity`/`proposals` skipped part names `work_budget` or `exact_status_unknown`.<br>• The similarity status becomes `partial`.<br>• The entry reaches `coverage.execution.skipped` and the text rendering.<br>Residue: field shape is inconsistent (R4-6). |
| **R3-7** tests | **Repaired as listed.**<br>• Walks are bounded at 40.<br>• F03 requires `E1 delta`.<br>• N-5 builds E2.<br>**Not addressed:**<br>• N-4's white-box test;<br>• no N-2 mutant;<br>• the 60 s fixture budget.<br>The round-four mutant run has no recorded outcome. |
| **R3-8** unchecked work | **Partly repaired.**<br>• The coordination checkpoint runs every 256 records and feeds `budget_block`.<br>• The population sort is stated as a limit.<br>• The connection opened per `jobs.evaluate` before its first checkpoint is neither repaired nor stated (Low). |
| **R3-9** records not counted | **Repaired.** `records` appears on `population blocks`, on `population after the cap` and on the coordination stop part. |
| **R3-10** eligibility changes between windows | **Stated as a limit** (I-207). The statement does not cover the rendering-key variant (R4-4). |

## 5. New findings

### R4-1 — High, blocking: a budget stop in the first block discards every checked match and issues no continuation; at pilot scale this is every budget stop

**Location:**
- `search.py` after the block loop: `safe = blocks[budget_block - 1][-1][:3] if budget_block > 0 else None`, then `out.hits = {… if safe is not None and keys[revision] <= safe}`.
- `BLOCK_ITEMS = 20_000`.
- The cap check `len(out.hits) >= CANDIDATE_CAP and index_of_block + 1 < len(blocks)`.

**Cause:**
- When `budget_block == 0`, `safe` is `None`. Every hit is dropped and `resume` stays `None`. Unless the window is capped, which it is not here, no window continuation is issued.
- A population after the cursor of fewer than about 20,000 items is a single block. The cap is then never checked inside it (`index_of_block + 1 < len(blocks)` is false). So the whole population is confirmed canonically, span by span, before any stop can keep anything.
- With a 0.2 s orientation cap or a 1 s recall cap, a common term over a few thousand spans exceeds the budget inside that one block. This is plausible from the per-span `read` + decrypt + analyze in `confirm`, but not measured.

**Counterexample** (the shape of `RepairsFour.test_R3_1…`, with default `BLOCK_ITEMS`):
1. One scope has a segment with r0, r1 and r2, then a delta with r3 and r4. All five contain `w`.
2. A read hook moves the frozen clock past the deadline on the second read.
3. Block 0 holds everything. The delta scan reads r3 and r4 and confirms both as matches. The segment part then stops with `work_budget`. `budget_block = 0`.
4. **Result:** `groups.exact = []`, total `{0, lower_bound}`, `budget_limited`, `continuation_token = null`. r3 and r4 were checked and matched, but are not returned.
5. At `94b567a` they were returned. Repeating the call reproduces the same empty answer.

**What it contradicts:**
- D2 §7.4 and D4 §10.3 item 7: "it stops, keeps what it checked, and reports execution as budget-limited".
- Core 6.29 §9.5: when the bounded scan "cannot cover the gap, it returns explicit partial coverage and a continuation token".
- I-207's "the continuation resumes there".

**Second effect:** in any later window, a block that cannot be evaluated within one budget becomes a permanent barrier. The window resumes at it, stops in it again with `budget_block = 0`, and the chain ends with every later key unreachable. `RepairsFive.test_R3_8…` already realizes this: its authored-text match is silently absent, and the test does not notice.

**Note:** this follows from round three's own suggested repair ("If no hit qualifies, issue no window continuation"), so that suggestion was itself defective.

**Bounded repair:**
- Clamp at the smallest key actually left unevaluated, not at the block boundary. Let each unevaluated part carry its rows (they are already in hand in `scan`, `evaluate_segment` and the E2 segment loop). Then `safe` = the largest key below the smallest unevaluated key, and hits up to it are kept.
- Failing that, when `budget_block == 0`:
  - keep the block's hits;
  - issue no window continuation and set no `capped` continuation;
  - report `work_budget` and `candidate_cap` honestly.
- Reduce `BLOCK_ITEMS`, or make it adaptive, so that a block normally fits the class cap.
- Add a test with one block and a stop after a confirmed match.

### R4-2 — High, blocking: the identifier route still loses candidates below the cursor (R3-1 not repaired there), and the chain ends `exact`

**Location:**
- `search.py`, the `_identifiers(...)` call after the block loop.
- `_identifiers`: `halt = stop()` per identifier, then `break`.
- The `found` lambda's `key > after` filter.
- `_unknown_so_far`, which excludes `work_budget`.

**Cause:**
- Identifiers are resolved after the block loop, over the whole population, and are not part of the key-ordered block stream.
- After a budget stop, `stop()` is already true, so every identifier is skipped. The same happens if the deadline passes after the cap is reached.
- The window continuation then resumes at `safe`, or at the 200th key. Later windows reject any identifier target keyed at or below `after`.

**Counterexample** (`BLOCK_ITEMS = 1`, frozen clock):
1. X (position 1, text without `alpha`) is followed by a1, a2 and a3 (positions 2–4, all containing `alpha`).
2. Query `alpha <X's revision id>`.
3. **Window 0:**
   - block 0 (X): no lexical match;
   - block 1: a1 is a hit;
   - block 2: the deadline passes and `budget_block = 2`;
   - `_identifiers` stops at once with `identifier/identifiers/work_budget`.
   Hits are {a1}, `resume = key(a1)`, and `u = False`, since the only reason is `work_budget`.
4. **Window 1** (fresh budget): a2 and a3 are hits. X's key `(1, X, X)` is not greater than `after`, so `found` returns `None`. The window is complete, uncapped and has no events.
5. **Result:** total `{3, exact}`, envelope `complete`. X, an exact identifier match, is never released.
6. The same loss occurs when the cap is reached in window 0 and the deadline passes during identifier resolution.

**What it contradicts:** D4 §10.5 (`exact` only when everything was evaluated), D2 §7.4, and D1 F-46 ("an exhausted budget is never reported as 'none found'").

**Bounded repair:**
- Resolve identifiers before the block loop. They are bounded by the query's units, at two indexed lookups each.
- Their keyed hits are then clamped by the same `safe` rule as block hits, and re-found by the next window when their key is greater than `safe`.
- An identifier stop then happens before block 0 and is handled by R4-1's rule.
- Add a test: identifier plus a budget stop in block k > 0, and identifier plus the cap.

### R4-3 — Medium, blocking (or a stated limit): the cap trim cuts inside a source's group, so a rendering is again presented as `rendering_insertion` depending on the window boundary

**Location:** `search.py` trim `ordered_keys = ordered_keys[:CANDIDATE_CAP]`, `next_cursor = ordered_keys[-1]`; `index.py` `_present_renderings` (`span.citation not in out.matches`) and `e2.py:365`, both over the block's subset.

**Cause:** keys within a group are `(S.pos, S, S)` for source S and `(S.pos, S, R)` for rendering R. The trim works on hit keys, and blocks never cut a group, but nothing stops the trim from cutting inside one. Revision IDs are random (`ids.new_id`), so R > S with probability ½.

**Counterexample:**
1. R is a rendering of S, and R's rendered text matches only in text copied from S, so R is satisfied but not matched.
2. S is the 200th hit by key in window 0, more blocks follow, and R > S as strings.
3. Window 0 evaluates S and R together: S matches, so R is not presented. The trim keeps S; `next_cursor = (S.pos, S, S)`.
4. Window 1's stream contains R (`(S.pos, S, R)` > cursor) without S. `_present_renderings` presents R with `via: rendering_insertion` and no ranges.
5. **Result:** the chain's total is 1 more than the uncapped answer, and an item is labeled as an insertion match where no inserted text matched (D4 §9.4, RT13).
6. The same happens when the 200th hit is a rendering R1 of S with R1 > S, and a sibling R2 > R1 falls in the next window.

**Bounded repair:**
- Decide presentation with the source present: when a block holds a rendering whose cited source is in `out.spans` but not in the block, add the source span to that execution's subset for the presentation decision only. Drop the source's own match when its key is at or below `after`.
- Alternatively, trim at a group boundary.
- Add a test with `CANDIDATE_CAP` patched so that S is the last kept hit, and R > S forced. For example, iterate until the IDs order that way, or construct the key check directly.

### R4-4 — Low (limit): a rendering's key moves when its source's eligibility changes between windows

**Location:** `_span_key` uses `out.spans`, which is recomputed each window.

**Counterexample:**
1. R (a real insertion match) is released in window 0 with key `(S.pos, S, R)`.
2. The cursor c satisfies c < R.pos.
3. Between windows, S becomes unreadable while R stays readable. `_rendering_eligible` admits R when `caller` is set, and a tag restriction on S does not make R inactive.
4. Window 1 keys R as `(R.pos, R, R)`, which is greater than c, and releases R again.
5. **Result:** R is a duplicate, and `n` over-counts.
6. The opposite change (S becomes eligible) moves an unreleased R below the cursor and skips it silently.

**Repair:** state this in I-207 next to R3-10, or carry released revisions' keys in the token.

### R4-5 — Low: BM25 "units" collapse a quoted phrase or an unspaced CJK run to its single best token

**Location:** `index.positive_atoms` (one `frozenset` per `lexical.Atom`) and `search._bm25` (a `max` per unit).

**Cause:** a `Phrase`, or a whitespace unit holding a CJK run, compiles to one `Atom` with several positions per path (`lexical._paths`).

**Counterexample:** the query `"database migration"`, or `数据库迁移`, is scored as `max(score(database), score(migration))` (or the best single bigram), not as a sum over its words. Two spans that differ only in how often the second word occurs are then ordered by the first word alone. I-200's "Each query unit counts once, by its best-scoring form" does not disclose this.

Ordering only; nothing is excluded. Round three's R11-1 test covers only the forms of one position.

**Bounded repair:** score an atom as the maximum over its paths of the sum over positions of the best form at each position, and add a two-word phrase test. Also, `index.positive_tokens` now has no caller: it is dead code.

### R4-6 — Low: new coverage fields are present on some entries only

**Location:**
- `records` on three kinds of skipped entry;
- `chunks` on the proposals entry;
- `withheld_as_exact_elsewhere` only in the evaluated-similarity branch, not in the `first_window_only`, `unevaluated` or `not_run` branches.

**Contradicts:** D4 §10.5 "serialized as JSON with every field present (`null` where empty)".

**Repair:** give every skipped entry `records` and `chunks` (`null` when they do not apply), and give every similarity status the withheld count.

### R4-7 — Low: `u` over-reports `unknown` after a transient failure in work that the next window re-evaluates

**Location:** `_unknown_so_far` counts every non-cap skipped entry of the window, including parts in the budget block (whose hits were dropped) and in the cap block after the cursor. The next window evaluates both again.

**Counterexample:**
1. Window 0 is capped at block k. A span keyed after the 200th hit reports `canonical_or_key_unavailable` once (a transient object-store error), so `u = True`.
2. Window 1 evaluates that span successfully, and everything else is complete.
3. **Result:** the final total is `unknown` although every key was evaluated.

This is conservative, not dishonest.

**Repair:** count only non-cap parts whose spans are keyed at or below the next cursor, which requires the row-carrying parts of R4-1.

### R4-8 — Medium (tests): the round-four tests do not reach the failing shapes

- **No test for:**
  - a budget stop in block 0 or in a single-block population (R4-1);
  - identifiers together with a budget stop or the cap (R4-2);
  - the cap trim falling between a source and its rendering (R4-3);
  - a multi-word phrase in BM25 (R4-5).
- **Tests that encode the regression or cannot see it:**
  - `RepairsFive.test_R3_8…` encodes R4-1: its authored-text hit is dropped, and the test asserts only on the coordination record.
  - F03 finds no match before its stop, so it cannot see R4-1 either.
- **Fixture budget:** the 60 s `WORK_BUDGET` fixture keeps every real-budget interaction with `BLOCK_ITEMS = 20_000` out of the suite.
- **Mutant outcomes:** no round-four mutant outcomes are recorded.

**Confidentiality:** I found no leak on the changed paths. The cursor, `u` and `n` sit inside the authenticated, encrypted continuation and are computed from eligible items. The `records` counts, withheld counts and rendering keys come from the caller's eligible population and eligible chunks. `u` exposes nothing beyond the skipped parts that the earlier window already reported to the same caller.

## Recommendation

**NO-PASS for increment 11a within its stated scope** (not a PASS of record).

It rests on three concrete counterexamples:
- **R4-1:** a stop inside the first block, which is every stop when the population after the cursor is under about 20,000 items, returns no item and no continuation although matches were checked. This contradicts D2 §7.4, D4 §10.3 item 7 and core §9.5.
- **R4-2:** an identifier target keyed below the cursor is never released after a budget stop or the cap, and the chain ends `exact` and `complete`.
- **R4-3:** the cap trim inside a group presents a rendering as an insertion match in the next window.

R4-3 could instead be stated as a limit (D-147), but R4-1 and R4-2 cannot: they make the answer contradict accepted text.

**What I checked:**
- Key construction (`_span_key`), the cursor filter, `_blocks`' group rule, the `budget_block` assignment at every site (block start, route parts, coordination checkpoint), `safe` and `resume`, the trim, `next_cursor` and the window-continuation condition.
- Stops before the loop, in block 0, in block k > 0, in coordination matching, in identifiers, in similarity and in ranking statistics, and a stop combined with the cap.
- `u`'s computation, transport and validation across pages and windows, and `_total`.
- Rendering keys with the source in or out of the population, in another scope, with several renderings per source, and under eligibility change.
- `_present_renderings` over block subsets.
- BM25 unit construction for terms, phrases, OR, NOT and E2 literals, and the remaining token-set consumers.
- The R3-6 and R3-8 coverage entries through `_memory_result` and `_rendering`.
- All new tests and the six new mutants, plus the two re-anchored mutants.

## Disclosures

- **Material findings:**
  - blocking: R4-1 and R4-2 (High), R4-3 (Medium, or a limit);
  - non-blocking: R4-8 (Medium, tests); R4-4, R4-5, R4-6 and R4-7 (Low);
  - also the R3-8 residue (connection before the first checkpoint, unstated).
  - I launched no agents or tools beyond the read-only shell commands listed in §1.
- **Realized results and null envelope:**
  - I produced only hash and Git observations and static traces.
  - I reviewed the tails of two logs: `wt11a_t11.log` (45 OK, commit not named) and `wt11a_unix4.log` (in progress).
  - I ran nothing and prepared no gate evidence.
  - I establish nothing about suite success at `11141cb`, mutant outcomes (no `m11a9` logs exist), latency, whether a 20,000-item block fits the class caps (R4-1's realism is argued from the code path, not measured), the R3-4 decode factor, retrieval quality or concurrency.
  - I did not examine `index_jobs.py` beyond `evaluate`, the daemon, MCP wiring, `similarity.py`, `rendering.py` or `authz.py`.
- **Variants:**
  - I evaluated no variant by execution.
  - By reasoning only, I traced:
    - `BLOCK_ITEMS` at 1, 2 and 20,000, and `CANDIDATE_CAP` at 1, 2 and 200;
    - one and two scopes; segment plus delta, and a single block;
    - stops before the loop, in block 0, in block k > 0, in coordination matching, in identifiers and after the cap;
    - rendering ID order R > S and R < S;
    - phrase, CJK-run and single-word BM25 units.
  - I compared against `94b567a` for R4-1.
  - Nothing was selected on results.
- **Recorded tensions against D1 and D2:**
  - I searched D2 1.11 §6 and §7.1–§7.4 (including "keeps what it checked", D1 F-46), D1 1.22 F-46 (by grep), D4 0.51 §9.4, §10.3 items 6–8, §10.4, §10.5, §10.9 and §16, and core 6.29 §9.5.
  - I grepped `workplans/active/` for "keeps what it checked" (found only in older D4 candidates repeating the rule).
  - I did not re-read annex 6.28, the D1 tension tables or the owner decision records.
  - I found no recorded tension against D2 §7.4 or D1 F-46.
  - R4-1 rests on D2 §7.4, D4 §10.3 item 7 and core §9.5. R4-2 rests on D4 §10.5, D2 §7.4 and D1 F-46. R4-3 rests on D4 §9.4 and §10.5. R4-5 rests on D4 §10.3 item 6 and the unratified I-200.
