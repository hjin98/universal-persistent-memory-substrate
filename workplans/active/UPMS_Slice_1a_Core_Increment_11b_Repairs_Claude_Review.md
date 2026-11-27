# UPMS Slice 1a-core Increment 11b Repairs Review, Round Two (Claude, not independent)

27 November 2026 · a read-only review of the repairs `d33326e..90fd222`, and of the whole increment `acce18d..90fd222` where the repairs reach. Branch `upms-increment-11b`, worktree `.dev/wt11b`. The request is `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11b_Repairs.md`; I verified its SHA-256 as `f095ad3ea84ab00067988c8a3f0bfc50d6eb7c509cb8d79a0b5928440b816a90`.

**This review is not independent.** The author and the reviewer are both Claude, and AGENTS.md says same-model-family review is not independent review. This record is a recommendation only. It accepts nothing and is not a PASS of record. An independent Codex pass must follow.

**The worktree moved while I worked.** The author committed `f54727c` ("Record 11b's repair evidence and strengthen the chunk test") at 14:41 CST, after I had started.
- My subject stays `90fd222`. Every source file I cite has the same hash at both commits.
- `f54727c` changes only tests and records. I reviewed it only as far as it bears on F-11B-R2-05.

## 1. Model and harness

- **Model:** Claude Opus 5.5 (`claude-opus-5-5`).
- **Harness:** a Claude Code subagent (Claude Agent SDK) with a Bash sandbox. I used only `git log/show/diff/status/rev-parse`, `sha256sum`, `grep`, `sed -n`, `awk`, `cat` and file reads.
- **Not done:** I ran no tests, databases, mutants or repository code. I launched no subagents or other tools.
- **Method:** every counterexample below is a hand trace of the code. None was executed. Token sizes are estimates.

## 2. Files read, with SHA-256

**Authority and coordination** (repository root):

| File | SHA-256 | Read |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | whole |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11b_Repairs.md` | `f095ad3ea84ab00067988c8a3f0bfc50d6eb7c509cb8d79a0b5928440b816a90` | whole |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11b_Claude_Review.md` | `15071ceccc1900824ccba4d493a30133003527a0541c630ff2ac20fc9b0f8c94` | whole |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a.md` | `b8259f7766fc30daa71461ea7fc442035fc7e94e4508d71c2eb90e850bd06c76` | hash only (authority paths) |
| `workplans/active/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` | hash only |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | §9.7, §10.5–§10.10, §13.2, §16, §19 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | rows T159, T17, V-46, CM-6, CM-7, EXP-1, C-10.7-1 to -5, C-10.8-1 to -9 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` | R3 (head), R5, R14, T148, T159, T167 |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` | F-46, F-49, F-54 |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` | grep: §7.2 item 4, §7.3 |
| `.dev/wip/oq17/draft.md` | `53b828125881e583a6967bdc2bde7c2e1f9205669a376673e0701a4af14932be` | SC-11B-01 entry |

**Code at `90fd222`** (paths under `.dev/wt11b/`):

| File | SHA-256 at `90fd222` | Read |
| --- | --- | --- |
| `src/upms/discover.py` | `b9956ecf11dacee256c97cd61549281de52a29282030194329495ef41cf30de0` | whole; `d33326e`'s `discover()` for comparison |
| `src/upms/reads.py` | `cc09b898822942fe4bc03198579c1ee25ad1325fa24d3b01a140e92b5257a558` | `check_args`, `target`, `_n`, `_chunks`, `_section`, `_around`, `_target_units`, `expand`, `fit_page` |
| `src/upms/search.py` | `cc7d18ddfbe62901886cb1f1cb7dcc5c42e9b8c8f80fe447da94817d5dbe868e` | `_filters`, `_population`, `_coordination_population`, `record_plan`, `_refined`, `load_plan`, `search`, `_content`, `_memory_result`, `_rendering`; repair diff |
| `src/upms/mcp.py` | `4a3c5642882a7118746831b066d8a1bd13bfe5c8516fb41a4e25eafe946f57fb` | `TOOLS`, `_READ_OPTIONS`, `tool_args`; increment diff |
| `src/upms/daemon.py` | `0e1e3ad3c144c01e75da13e6902ec9fa773df6f6c27c953d2a3caa571d0ce909` | `op_discover`, embedding serving setup |
| `src/upms/README.md` | `9ebe77e7f93c1dcca6ffe82ab605539653ef465588ed0445a0518701a2bf8899` | I-210, I-211 |
| `src/upms/chunks.py` | `f76b0b241cc99043928f168b15b7b13415ab5180c823df5d0b1aa6cbc7384784` | whole |
| `src/upms/similarity.py` | `7ae39a9d505e855c0f0c5769e5876741855f9fa00df7808c897f11d707ba4b45` | `Locator`, `vector_inputs` |
| `src/upms/worker.py` | `c302e37973352dc5d67d571d77746f72faaca0af17fc7ddfa5fd218e5bcd95f3` | `_embedding_inputs` |
| `src/upms/index_jobs.py` | `997d0bb3185bd4c304cba52ba203bc807d5bd08872eedc0483d1ebaa5368439d` | `_a_fields` |
| `src/upms/index.py` | `9973406c17c11575abcd1149fe93e0dffc4c18ff279f522e5e610795ab8f35dc` | `Snapshot` |
| `src/upms/delivery.py` | `b9a8855c2cf7c822ae2c369ce5c08f50ee12a9a2547d14ff2a60ad4ab4625b84` | `read`, `envelope_only` |
| `src/upms/release.py` | `f28e60e1987fc0769d0ce933e3f5a16fa8d34d626df664f6f677043163eff3c7` | `hold`, `commit` docstring |
| `src/upms/embedding.py` | `7cdf25c1ddd12bdece0f745e64dc18df93b18001fa2e5b746403ff97bdfc0df8` | `serve`, `served` |
| `src/upms/coordination.py` | `bf63c584e94ad291a8d666c8de91a3d716b3f99aa6fdb7b612e8deda8a701494` | `load_key` |
| `src/upms/db/migrations/0001_canonical.sql` | `ab6b2c941cdccc28bd9a576c779f592d201dc767570e2c2a371c806eef5acf03` | span constraints |
| `tests/test_increment11b_db.py` | `774e2d42a16c098bbaddcef4832e3ac6ba09bc042bf9ff63ede69027ade1bf6e` (`c9f563aa…` at `f54727c`) | whole; `f54727c` diff |
| `tests/review_mutants.py` | `fd4173a0a3bf6212806d57313d97f27b37d0d50d0eaf4f7fc9367a27365b8a0e` | the `c11b_` entries and their diff |
| `tests/README.md` | `28583d10d872d5f30f9dcf30ff99ac4b07c7997670e5e047b6bcf32dd51a9d0b` (`8ef343e9…` at `f54727c`) | the 11b sections |
| `tests/review_mutants_result_increment_11b.md` | `5a9f33cf1eb7a41187403c396e843dc4eebb0007d74d1459371f280e65602d5d` | table |
| `tests/test_overview.py` | `52979055c6fc6d8da734083840561055eff2ef954e7e50945bdbe47c80e393f7` | increment diff, `ReviewRepairs.test_F01` |
| `tests/test_skeleton.py` | `e57d3c9abe9bb278ed954ad3e94fa24f5944ccb05370f43fa470ad7d21e3ec05` | increment diff; grep for the 2,000 bound (line 864) |

**Realized results I reviewed** (I did not run them):

| File | SHA-256 |
| --- | --- |
| `.dev/logs/wt11b_t1.log` | `6aa546bf8109346a1680ae0a76b5ee37faaebc8f2cc25b5c8b716e62633e8653` |
| `.dev/logs/wt11b_t2.log` | `5f88a866ac86012486efd114dc2d96d94b9c53af6eb1c210bcf7e0d9ffc45da9` |
| `.dev/logs/m11b2.log` | Read while it was being written: `5653cc…` (9 of 14), `eda676…` (10 of 14), `572c3d8f045e059afa65af7c5f43ef8428cf941cdcc32b93b1a9e114fb34a2c1` (last) |
| `.dev/wt11b/tests/review_mutants_result_increment_11b_r1.md` (at `f54727c`) | `b725541657a4fab28582c204dc834e7d96293120e7a8e4626af220b3367ba043` |
| `.dev/wt11b/tests/review_mutants_result_increment_11b_r1b.md` (at `f54727c`) | `d1c2b70e8287943f495456d587682379dc61b06ebb8cfe182b972f466888f5bb` |

## 3. SERIOUS CHALLENGE

**None new.** SC-11B-01 (`discover`'s query-less similarity sample and hub orientation) is unchanged and still the owner's (`.dev/wip/oq17/draft.md`). I-211 now states it, and says X31(n) and C-10.7-3 are not evidenced until it is answered. I found no contradiction within accepted authority behind any finding below: each can be repaired under the text as written.

## 4. Findings

Severity scale:
- **Blocking:** the answer contradicts accepted text. Severity is High or Medium as stated.
- **Non-blocking:** a stated limit or a quality issue.

### F-11B-R2-01 — Medium, blocking: a narrowing search's unexplored list is unbounded, so a narrowing over a broad discovery cannot be released

**Authority:**
- D4 §10.10 (content within the class limit) and §10.5 (`next_calls[]` are "the cheapest calls that obtain what was left out");
- T17 (every agent-facing result; a cut result has a continuation);
- R14 item 4 and F-54 (the unexplored parts are reported);
- T159 runs over F-ENV.

**Location:**
- `src/upms/search.py` `_memory_result`: `"unexplored": plan.fields.get("unexplored", [])` puts the whole list in the JSON of every page.
- `_rendering` adds up to 20 cells as text.
- `_content`: `fit = fit_page(...)`; if `fit is None`, it raises `NothingFits([{"tool": "upms_search", "args": {"page_size": 1}, …}])`.

**What goes wrong.** The repair now reports every root cell that has any part left out, so the list grows with scopes × months × kinds. The list is part of the page whatever the page size.

**Counterexample** (sizes estimated, not measured):
1. A root `discover` covers 1 scope × 12 months × 3 kinds = 36 cells.
2. `search{query_text, filters: {time: {from: "2026-11-01…"}}, refines_plan: P0, consequence_class: "orientation"}` leaves about 33 cells unexplored.
3. Each JSON entry is roughly 40 reference tokens (a 26-character scope identifier plus the size object), so about 1,300 tokens. The 20 text lines add about 400 more. A search result's fixed JSON and coverage are already several hundred tokens.
4. The total exceeds orientation's 1,500 even at `page_size` 1, so `fit_page` returns None. The answer is envelope-only `budget_limited`, with absence and hits withheld.
5. The offered call `{"page_size": 1}` lacks `query_text`, so it is invalid, and it would not shrink the list anyway. At recall (4,000) the same happens at roughly 60–80 cells, for example 3 scopes × 12 months × 2 kinds.

The 11b tests pass because they use at most a few cells.

**Bounded repair.**
- Carry a bounded summary in every page: the total unexplored records per kind and per scope, the number of cells, and the status.
- Page the cell list separately, for example with a continuation or with a `upms_discover` call whose filters are the complement, offered in `next_calls`.
- Keep the text summary with sizes per kind. That also covers F-49 for `decision_basis`, where cells beyond 20 now have no sizes in text.
- Add a test with more cells than fit, and a mutant that restores the unbounded list.

### F-11B-R2-02 — Medium, blocking: unexplored sizes (and `discover`'s own counts) are not computed at the release's eligibility check

**Authority:**
- F-46 item 2 ("Hidden records are never counted");
- annex R5 (eligibility on "discovery counts … continuation tokens and caches");
- D4 §10.9 (continuation tokens "are revalidated against current eligibility on use");
- D4 §13.2 (the right is `held` "at the eligibility check", recording the barrier epochs);
- R14 item 1 and D-117 (each count names "the snapshot it counted").

**Location:**
- (a) `search.search`: `discover.unexplored(...)` runs once, in the first-window branch, and its result is stored in the plan's `fields`. A continuation runs `load_plan` and serves `plan.fields["unexplored"]` unchanged. It checks only `token.scopes` against the readable scopes, and its fingerprint covers hits, proposals and events, not the unexplored cells.
- (b) The unexplored counts in `search.search`, and the counts in `discover.discover` (`count(...)` before `delivery.read`, on the first page and on every continuation), all run before `release.hold`. `delivery.read`'s contract is "assembles the content under the bound after the right is held". `discover`'s ordering predates the repairs (it is so at `d33326e`) but is within the increment.
- (c) The unexplored counts run on their own `read_snapshot`, not on `build`'s snapshot, where `execute` answers. Their position is discarded.

**Counterexamples.**
- **(a) A stale page.**
  1. S discovers P0, with cells (A, 2026-10, event, 4) and (A, 2026-11, event, 30).
  2. S runs `search{…, filters: {time: {from: 2026-11-01}}, refines_plan: P0, page_size: 5}`. Twelve November hits give a continuation. P1 stores `unexplored: [(A, 2026-10, event, 4, exact)]`.
  3. The owner adds `embargo` to one October event E, which S may not read.
  4. S continues. The scopes are unchanged and the fingerprint is unchanged, since E is not a hit.
  5. Page 2's JSON and text still report "A 2026-10 event 4 (exact)", which counts E, now hidden from S.
- **(b) A barrier race.**
  1. `discover`'s `count` reads deletion-pending record R in scope A at barrier epoch 5.
  2. R's deletion barrier commits, moves A to epoch 6 and finds no `held` right to fence. The barrier is acknowledged.
  3. `delivery.read` then holds a right at epoch 6. `build` pages the rows that count R, and `release.commit` sees no epoch change. Its `items` is `[]`, so nothing is revalidated.
  4. So a release after the acknowledged deletion carries a count that includes the deleted record. The same holds for a narrowing search's unexplored sizes.
- **(c) A missing record.** A record committed in an excluded October cell between the unexplored count and `execute`'s snapshot is in neither the answer nor the unexplored list. No snapshot is named for the sizes.

**Bounded repair.**
- Compute the unexplored parts inside `build`, on the same connection and snapshot as `execute`, on every page, first or continuation. Report them from the outcome, not from the plan's `fields`. The plan keeps `root_plan` only.
- In `discover`, run `count` inside `build`, after the right is held.
- State the counted snapshot with the unexplored sizes.
- Add tests: one that embargoes a record in an unexplored cell between pages, and one that holds a barrier between counting and release. Each needs a mutant.

### F-11B-R2-03 — Medium, blocking: the new counting runs outside the effective engine cap

**Authority:**
- D4 §10.6: "engine cap = min(class engine cap, 2 s)".
- D2 1.11 §7.3: "the effective engine cap of a plan is the smaller of its class's engine cap and the pilot profile's query limits … A plan that would need more is answered as budget-limited".
- D4 §16: "Work budget: 2 s of engine time".

**Location:**
- `src/upms/discover.py` `count(..., budget=search.WORK_BUDGET)` sets a fresh 2.0 s deadline on each call.
- `discover.discover` runs at `CLASS = "orientation"`, whose engine cap is 0.2 s (`CLASS_CAPS["orientation"][0]`).
- `discover.unexplored` calls `count` twice, each with its own 2 s, before `search`'s `execute`. `execute`'s `engine_cap = min(class cap, 2.0)` does not include that time.

**Counterexamples.**
- A `discover`, which I-211 says runs at the orientation class, may use 2 s of engine time: ten times its class cap.
- A `refines_plan` search at recall (cap 1.0 s) may use about 2 + 2 + 1 = 5 s of engine time in its first window.
- Its recorded plan still states `caps: {work_budget: 2.0, class: {engine_seconds: 1.0}}`, which is false for this plan.

**Note on scope.** The request puts "budgets, escalation and `upms approve` (§10.6)" in 11c. I read that as the task budget and escalation. The per-request engine cap is already enforced by 11a and recorded in every plan. If the owner reads it otherwise, this becomes a limit that I-211 must state; it does not state it now.

**Bounded repair.**
- Give `count` the plan's effective engine cap.
- In a narrowing search, share one deadline across the unexplored counts and `execute`. For example, pass `execute`'s `stop`, or charge the counts against `engine_cap` first and report any shortfall as `work_budget`.
- Add a test with an injected clock, and a mutant that restores the separate budget.

### F-11B-R2-04 — Medium, blocking: a budget stop in the unexplored counts is silently discarded

**Authority:**
- F-46 items 1 and 3 ("an exhausted budget is never reported as 'none found'"; "known losses … an exhausted budget … are listed");
- F-54;
- D4 §16 ("coverage records `work_budget` with the unevaluated part");
- annex R4, D-117 (every count names its status).

**Location:** `src/upms/discover.py` `unexplored`:
- `_, _, whole, _, _ = count(...)` and `_, _, kept, _, _ = count(...)` discard `skipped`;
- `inside = narrowed.get(key, _n(0, "record"))` defaults to an `exact` zero;
- `if left > 0:` drops what is not positive.

In `count`, a scope reached after the deadline is skipped whole (`continue`) and yields no rows.

**Counterexamples.**
- **(a) A silent under-report.** The deadline of the `whole` count passes after scope A, so scopes B and C are skipped. Their cells are absent from `whole`, so none of B's or C's left-out parts is reported. The search's coverage names no `work_budget` event for this, and the text has no unexplored line for B or C.
- **(b) A false `exact`.** The `whole` count completes, but the `kept` count's own deadline (independent; see F-11B-R2-03) passes before scope B. B's rows are missing from `kept`, so `inside` is the default `exact` zero. B's whole cell sizes are reported as unexplored with status `exact`, although part of B was searched.
- **(c) A dropped cell.** `kept` counts more than a budget-limited `whole` in the same cell, so `left ≤ 0` and the cell is dropped without a status.

**Bounded repair.**
- Propagate both counts' `skipped` lists into the search's coverage, as `work_budget` events naming the unexplored-count part.
- Give a cell missing from a budget-limited `kept` the status `unknown`, not `exact`.
- Report a scope skipped by the `whole` count as unexplored with `size: unknown`.
- Add a test with an injected clock.

### F-11B-R2-05 — Medium, non-blocking (test quality; at `90fd222`): `c11b_chunk_ignored` survived, and several repair claims are not discriminated

**Evidence:**
- `m11b2.log` line `[4/14] c11b_chunk_ignored: survived`;
- `tests/review_mutants_result_increment_11b_r1.md` (13 of 14 killed).

**Cause, by trace.** Under the mutant, the target becomes span 0. Its innermost section is the root `# Release plan`, which is over the bound, so the neighbour range is used. With neighbours now counted by chunk number, that range is still built around the chunk and widened to include span 0. So it contains `pieces[number]`, and the test asserted only containment.

**Disposition.** `f54727c` adds `assertEqual((rule, [a, b]), ("section", [lo, hi]))` for "## Risks". By trace that kills the mutant, and `…_r1b.md` records it killed. This is repaired outside the bound subject.

**Gaps that remain at `f54727c`** (mutants I expect to survive, by trace):
- **`merge` is untested with nonempty root filters.** Every root `discover` in the tests is unfiltered, so a mutant `merge = lambda a, b: b` survives, and so does breaking its time max/min.
- **Partial cells under a time filter, and the UTC conversion, are untested.** V-46 dates all records at `+00:00`, so dropping `.astimezone(timezone.utc)` is likely equivalent in the test database.
- **`unknown_structure`'s E1 and embedding clauses.** The F12 test builds both tiers, so deleting `span.position > lexical_mark or (embedded and span.position > vector_mark)` survives. Only the `und` clause is discriminated.
- **`discover`'s continuation refusal.** `if expected is not None and fingerprint != expected` → `if False` survives.
- **Untested paths:**
  - the staleness case (F-11B-R2-02(a));
  - chunk identity under version 2;
  - a continuation after the section fell back to neighbours.
- **`tests/README.md` mapping.**
  - It maps `c11b_counts_ignore_eligibility` to the F-11B-02/-03 row, but that mutant's intended tests do not include the F02 test.
  - The `Discover` row still claims X31(n), while the repair paragraph says X31(n) is unevidenced.

**Bounded repair:** add these cases with matching mutants, and correct the two README rows.

### F-11B-R2-06 — Low, non-blocking: `discover`'s continuation is bound to a fingerprint, not to the snapshot, so ordinary activity or a budget stop refuses page 2

**Location:** `src/upms/discover.py` `discover`:
- the token has `position=0` and `extra.f = fingerprint`;
- each page runs `count` at the current position;
- a mismatch raises `position_unsatisfied{discover_projection_changed}`.

**Authority:** D4 §10.9 binds continuations to "snapshot and page position". `search` binds `position` and answers continuations from the plan's snapshot.

**Counterexamples.**
- The agent saves a note into a readable scope between pages, which is ordinary during a task. Page 2 is refused.
- A budget-limited `discover` stops at a timing-dependent point. Every page's fingerprint then differs, so a budget-limited `discover` can never be paged, and its result offers no narrower call.

The refusal is honest, which is why this is Low.

**Bounded repair.**
- Count with `commit_position ≤` the first page's position under current eligibility, as `search` does, so that only eligibility changes refuse.
- When the counts are `lower_bound`, offer narrower time-range calls in `next_calls`.

### F-11B-R2-07 — Low, non-blocking: `upms_discover`'s schema omits `continuation_token`

**Location:** `src/upms/mcp.py`. `upms_discover`'s `properties` are `filters`, `detail`, `task_ref` and `max_content`. Its own `next_calls` use `{"continuation_token": …}`, and D4 §19 lists continuations among the read options.

**Problem.** A schema-following client or model may not send the token.

**Repair:** use `**_READ_OPTIONS`. Check that CM-7's 2,000-token bound still holds (`test_skeleton` line 864).

### F-11B-R2-08 — Low, non-blocking (an unrecorded reading): unexplored is counted in records, and `merge` intersects languages case-sensitively

**Location:**
- `discover.count` counts a record in a cell if any of its spans passes `_population`.
- `discover.merge` builds `sorted(set(a) & set(b))`, while `search._population` compares languages lowercased.

**Counterexamples.**
- **(a) Records, not spans.** Under `languages: ["de"]`, a record with one `de` span and one `en` span counts as pursued, although its `en` span was never searched. F-54 speaks of "parts". I-211 does not say the unit makes a partly pursued record count as pursued.
- **(b) Case.** Root `languages: ["en"]` and narrowing `["EN"]` give the intersection `[]`, so every root cell is reported unexplored with status `exact`, although the search did search the `en` spans.

**Repair:**
- State the record-level reading in I-211, or report a span-level remainder for span-level filters.
- Normalize languages in `merge` as `_population` does.

### F-11B-R2-09 — Low, non-blocking (inherited from 11a; route to 11a's search): a readable coordination record whose key the reader cannot read is skipped silently by `search`, so the narrowing treats it as searched

**Location:** `search._coordination_population`: `key = coordination.load_key(...)`, then `if key is None: continue`. That adds no `skipped` entry and leaves `complete` unchanged. `discover._coordination` now counts the record (the F-11B-11(b) repair).

**Counterexample.** A readable commitment whose key-registry entry lies in a scope the reader cannot read:
1. `discover` counts it, and so does the narrowing's `kept` count, so it is not unexplored.
2. The search never examined it, and its coverage says execution complete.

That conflicts with F-46 item 1 (a skipped part is never reported as complete).

**Repair (in 11a's search):** report such records as skipped with a reason that names no hidden detail, and count them as not evaluated.

### Notes that are not defects

- **`_target_units`' fallback is unreachable.** The fallback returns a span number as a chunk number. It cannot be reached: `canonical.span` has `CHECK (byte_end > byte_start)`, version 1 windows every nonempty span, and version 2's chunks cover every byte, so every span is cited. It should still not mix units.
- **An inherited crash.** `neighbors: null` passes `check_args` and raises `TypeError` in `_around` (`first - None`). The same code shape is at `acce18d` (`i - neighbors`), so it predates 11b.
- **A continuation needlessly needs the model.** A continuation of a chunk expansion is refused (`chunk_unavailable`) if the model binding is gone, although the range is fixed by the token.
- **I-210** should also state the span-target rule: the chunks that cite the span, plus `neighbors` chunks.

### Disposition of F-11B-01 to -12

| Finding | Disposition at `90fd222` |
| --- | --- |
| F-11B-01 (second narrowing loses its parts) | **Resolved by trace.** `root_plan` is carried, and unexplored is computed against the root under merge(root, request). Residuals: F-11B-R2-02 and -04 |
| F-11B-02 (inside a cell; time zones) | **Resolved by trace** for (a) the mid-month bound, (b) other filters and (c) time zones: instant comparisons, UTC months, per-cell subtraction. Residual: F-11B-R2-08 |
| F-11B-03 (stale, revalidation, status) | **Partly resolved.** The first window recounts under current eligibility, and statuses are carried. Not resolved: continuation pages and pre-hold counting (F-11B-R2-02), and the false `exact` (F-11B-R2-04) |
| F-11B-04 (text omits unexplored) | **Resolved.** A text line is added. Its >20-cell summary has no sizes (folded into F-11B-R2-01) |
| F-11B-05 (neighbour counting) | **Resolved** by trace and by `test_F05` |
| F-11B-06 (`chunk` at `full`) | **Resolved** |
| F-11B-07 (`discover` cannot page) | **Resolved for `discover`.** Residual F-11B-R2-06. The same shape recurs in `search` (F-11B-R2-01) |
| F-11B-08 (`detail` enum) | **Resolved.** Residual F-11B-R2-07 |
| F-11B-09 (invalid next call) | **Resolved:** the call is marked a template with `requires: ["query_text"]` |
| F-11B-10 (no-fit call drops target) | **Resolved** |
| F-11B-11 (unrecorded count readings) | **(a) Resolved. (b) Resolved in `discover`;** the search side remains (F-11B-R2-09) |
| F-11B-12 (tests) | **Partly resolved.** V-46 is realized and the unknown count is asserted; the chunk-test survivor is repaired in `f54727c`. Gaps remain (F-11B-R2-05) |

### Answers to §4

| Item | Verdict |
| --- | --- |
| §4.1 `expand` | **The section rule is sound:** innermost containing heading section, fences skipped, measured on the whole JSON plus text against the bound, with a fallback when it does not fit. **The neighbour rule is sound:** counted by chunk number; a span target uses the chunks that cite it; version 1's overlap is handled. **Chunk identity holds for both versions:** the same `chunks.split`, the same `canonical.span` rows by `span_no`, and the daemon's `embedding.serve` equal to the configuration's version. Under version 2 a regex mismatch makes `_chunks` return None, so chunk targets are refused and span targets fall back to neighbour spans. **Continuations** keep `range` and `rule`. **Without a model:** `chunk_unavailable`, neighbour spans. **Layers:** `index` → `excerpt`; `full` gives the revision. **Eligibility:** `_eligible` first, then `target` inside `build` after the right is held; argument refusals come before eligibility, alike for hidden and absent targets. **I-210 is sound** (see the note above). |
| §4.2 `discover` | **Eligible-only, by trace:** `Snapshot(caller)`, `authz.readable` on each coordination row, no maintained count. But counting precedes the release right (F-11B-R2-02(b)) and exceeds the class engine cap (F-11B-R2-03). **Cells and units:** record, UTC month; pages count in `cell`. **Snapshot:** one repeatable-read snapshot per page; pages are not bound to it (F-11B-R2-06). **Unknown structure:** as I-211 states; a span counts as processed when its position is at or below the newest published segment's mark. **The empty proposal list:** an acceptable stated limit pending SC-11B-01. **The recorded plan:** filters, scopes, `root_plan`, class; the release record carries `plan_ref`. |
| §4.3 `refines_plan` | **Only the caller's own plan:** yes. Principal and session must match, and a foreign or malformed identifier is refused alike. `_root` needs no session check, because the root identifier is server-written into a plan already checked. **Unexplored cells with sizes:** defective (F-11B-R2-01, -02, -04). **Other filters:** now reported per cell, at record granularity (F-11B-R2-08). |
| §4.4 Regressions | **None found by trace.** A search without `refines_plan` gains `refines_plan: null`, `root_plan` is absent, and `unexplored` is `[]`, with no text change. The MCP list adds `upms_discover`, and `test_overview`'s new reason is consistent. **CM-7:** `test_skeleton` line 864 asserts the 2,000 bound. I did not measure it, and `wt11b_t2.log` (276 tests, OK) does not show which modules ran. |
| §4.5 Tests and mutants | At `90fd222`, 13 of 14 were killed and 1 survived (repaired at `f54727c`). The claims listed in F-11B-R2-05 are not discriminated. |

## 5. Recommendation

**NO-PASS for increment 11b within its stated scope.** This is a recommendation, not a PASS of record.

- **Blocking:** F-11B-R2-01, -02, -03 and -04, all Medium. F-11B-R2-03 is blocking unless the owner places the per-request engine cap in 11c.
- **Non-blocking:**
  - F-11B-R2-05 should be repaired before the independent pass;
  - F-11B-R2-06, -07 and -08 are Low;
  - F-11B-R2-09 goes to 11a.
- **SC-11B-01** remains with the owner.

## Required answers

- **Material findings:** F-11B-R2-01 to -09 above. No tools or agents were launched beyond my own read-only commands.
- **Realized results, and my null envelope.**
  - I produced and ran no results and prepared no gate evidence.
  - I reviewed the author's realized results: the summaries of `wt11b_t1.log` (18 tests, OK) and `wt11b_t2.log` (276 tests, OK); `m11b2.log`, read while it ran (10 of 14 reached, `c11b_chunk_ignored` survived); and the result tables `…_r1.md` and `…_r1b.md` at `f54727c`.
  - Not examined:
    - any whole-suite run;
    - any run under embedding version 2;
    - which modules `wt11b_t2.log` covered;
    - the mutant driver (`.dev/wip/c14s/mutdriver.py`);
    - measured reference-token sizes, since all sizes in F-11B-R2-01 are estimates;
    - timing behaviour under load;
    - other logs.
- **More than one variant:** none. I evaluated no analysis, pipeline, preprocessing, model or parameter variant. The mutant outcomes I cite are the author's.
- **Recorded tensions against relied-on D1/D2 authority** (D1 F-46, F-49, F-54; D2 1.11 §7.2 item 4 and §7.3).
  - **Searched:**
    - `workplans/active/` for files naming F-46 or F-54;
    - `UPMS_D1_1_22_Astra_Review.md` and `UPMS_Owner_Questions_16_2026-11-27.md` for F-46, F-49, F-54, `discover` and `unexplored`;
    - `history/SEMANTIC_EVOLUTION.md` for F-46, F-54 and SERIOUS CHALLENGEs;
    - the SC-11B-01 draft;
    - D2 1.11 for the effective engine cap.
  - **Found:** no recorded tension against F-46, F-49, F-54 or D2 §7.3. Owner Questions 16 cites F-46 item 2 and T148 only for how E2 should carry restriction tags, not as a tension. D2 §7.3 directly supports F-11B-R2-03.
  - **Not reached:** the full texts of the older architecture change histories and candidate reviews that grep listed as naming F-46 or F-54 (6.18 to 6.25), and the pending independent reviews of 11a and 11b.
