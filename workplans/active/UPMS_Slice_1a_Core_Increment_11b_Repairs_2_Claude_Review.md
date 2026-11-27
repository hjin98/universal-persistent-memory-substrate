# UPMS Slice 1a-core Increment 11b Repairs Review, Round Three (Claude, not independent)

27 November 2026. This is a read-only review of the repairs `f54727c..5fee060`, and of the whole increment `acce18d..5fee060` where the repairs reach. Branch `upms-increment-11b`, worktree `.dev/wt11b`. The request is `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11b_Repairs_2.md`, and I verified its SHA-256 as `fe97d3803543bc052751366b26008a1468a592386e6338709f6bb069e86d4ae4`.

**This review is not independent.** The author and the reviewer are both Claude, and AGENTS.md says same-model-family review is not independent review. This record is a recommendation only. It accepts nothing and is not a PASS of record. An independent Codex pass must follow.

**The worktree moved while I worked.** The author committed `c0b0547` ("Record 11b's round-three evidence and strengthen the language test") at 15:01 CST.
- It changes only `tests/test_increment11b_db.py`, `tests/README.md` and two mutant result files. No source file changed.
- My subject stays `5fee060`. I looked at `c0b0547` only as far as it bears on F-11B-R3-01.

## 1. Model and harness

- **Model:** Claude Opus 5.5 (`claude-opus-5-5`).
- **Harness:** a Claude Code subagent (Claude Agent SDK) with a Bash sandbox. I used only `git log/show/diff/status/rev-parse`, `sha256sum`, `grep`, `sed -n`, `awk`, `cat` and file reads.
- **Not done:** I ran no tests, databases, mutants or repository code, and I launched no subagents.
- **Method:** every counterexample below is a hand trace of the code, and none was executed. All token sizes are estimates.

## 2. Files read, with SHA-256

**Authority and coordination** (paths from the repository root):

| File | SHA-256 | Read |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | whole |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11b_Repairs_2.md` | `fe97d3803543bc052751366b26008a1468a592386e6338709f6bb069e86d4ae4` | whole |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11b_Repairs_Claude_Review.md` (round two) | `f4c63437ac09b4e180c03afbc90bed622406221560657e55f99ff749f25693c2` | whole |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11b_Claude_Review.md` (round one) | `15071ceccc1900824ccba4d493a30133003527a0541c630ff2ac20fc9b0f8c94` | hash only |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a.md` | `b8259f7766fc30daa71461ea7fc442035fc7e94e4508d71c2eb90e850bd06c76` | hash only (authority paths) |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | §9.7, §10.4–§10.10, §13.2, §16, §19 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | rows T159, T17, V-46, X31(n), CM-6, EXP-1, C-10.7-1 to -5, C-10.8-1 to -9 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` | R5, R14, T148, T159, T167 |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` | F-46, F-49, F-54, Definition 16.7 |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` | §7.3 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` | grep for scope limits |
| `workplans/active/UPMS_Owner_Questions_16_2026-11-27.md` | `33bd1e7780f8ec32053f2fe2cf9e875f705e59675cc506b84016c115265db160` | grep: F-46, F-54, orientation, discover |
| `.dev/wip/oq17/draft.md` | `47b8b428160f23a896888af7cee5b47b5014402adae22d5331a9f2833de35d2e` | SC-11B-01 and the orientation observation |

**Code at `5fee060`** (paths under `.dev/wt11b/`):

| File | SHA-256 | Read |
| --- | --- | --- |
| `src/upms/discover.py` | `cd56c21db24333dffd4cbda603244d5920b35721b9c2e5a719210bc196129ec4` | whole; repair diff |
| `src/upms/search.py` | `f04318b4fc52b8181ecd96016b8e6c4cd64b3163ec3dbc5f53812a899bc38d1d` | `_filters`, `check`, `Outcome`, `_population`, `_coordination_population`, `execute` (deadline, watermarks, return), `record_plan`, `_refined`, `load_plan`, `search`, `_common`, `_exact_item`, `_total`, `_content`, `_memory_result`, `_rendering`; repair diff |
| `src/upms/reads.py` | `cc09b898822942fe4bc03198579c1ee25ad1325fa24d3b01a140e92b5257a558` (unchanged since `90fd222`) | `check_args`, `_chunks`, `_section`, `_around`, `_target_units`, `expand`, `fit_page`; increment diff |
| `src/upms/mcp.py` | `f7c2a98526ba1cfbaf6f57900a7ba09c5e246c20a6e737fa5831ca61e1b02065` | `_READ_OPTIONS`, `TOOLS`, `tool_args`; increment diff |
| `src/upms/README.md` | `3b8fc7109b0edff73377fcfc28ec0b1ef92c5ffd8ab4e24ab5a89188bc51abba` | I-210, I-211 |
| `src/upms/delivery.py` | `b9a8855c2cf7c822ae2c369ce5c08f50ee12a9a2547d14ff2a60ad4ab4625b84` | `read`, `envelope_only` |
| `src/upms/release.py` | `f28e60e1987fc0769d0ce933e3f5a16fa8d34d626df664f6f677043163eff3c7` | `hold`, `commit`, `_commit`, `fence`, `wait_for_senders` |
| `src/upms/committer.py` | `f06f6a5dd66a7dd02b316a7d06d52f4af7381eb832a249410be7d788ae3bf276` | `advance_epoch`, `internal` (the commit lock) |
| `src/upms/index.py` | `9973406c17c11575abcd1149fe93e0dffc4c18ff279f522e5e610795ab8f35dc` | `Snapshot` |
| `src/upms/tokens.py` | `e4b8454a7c182c5190e21affc3405827383c8351d5ac0c92e3580a9af3b08005` | `issue`, `verify` |
| `src/upms/refsize.py` | `6057ca272fa4859e235809617ec54e57521c9c356a72cc1ea304e4c60a70cb05` | whole |
| `src/upms/embedding.py` | `7cdf25c1ddd12bdece0f745e64dc18df93b18001fa2e5b746403ff97bdfc0df8` | `Version.identity`, `VERSIONS`, `serve` |
| `src/upms/similarity.py` | `7ae39a9d505e855c0f0c5769e5876741855f9fa00df7808c897f11d707ba4b45` | `Locator`, `vector_inputs` |
| `src/upms/coordination.py` | `bf63c584e94ad291a8d666c8de91a3d716b3f99aa6fdb7b612e8deda8a701494` | `load_key` |
| `src/upms/daemon.py` | `0e1e3ad3c144c01e75da13e6902ec9fa773df6f6c27c953d2a3caa571d0ce909` | `op_discover` (increment diff) |
| `tests/test_increment11b_db.py` | `034db896c23be4d81043a96000d6a2757b501964057377b0a53423d21f874ecb` (`39588964…` at `c0b0547`) | whole; the `c0b0547` diff |
| `tests/test_increment11a_db.py` | `b04a853b756fac58dae8cfcb04e654561e73b4cd26e05b76cc2f7bc048572ee9` | `SearchCase` |
| `tests/review_mutants.py` | `07f4132a59374e148579375e426ec18a40932891575e7f13a28b4a577085a5bf` | the `c11b_` entries |
| `tests/README.md` | `0aabe1580f7d205b2bfdcbb4d9ff5052a0130cb14cc5511e1b6429ad5e020c82` (`7c0f9a91…` at `c0b0547`) | the 11b sections |
| `tests/test_skeleton.py` | `e57d3c9abe9bb278ed954ad3e94fa24f5944ccb05370f43fa470ad7d21e3ec05` | tool list; CM-7 (stand-in proxy and `Tokenizer`) |
| `tests/test_overview.py` | `52979055c6fc6d8da734083840561055eff2ef954e7e50945bdbe47c80e393f7` | increment diff |

**Realized results I reviewed** (I ran none of them):

| File | SHA-256 |
| --- | --- |
| `.dev/logs/wt11b_t1.log` (24 tests, OK) | `ca8a84aa8a7a6bf842896b85bc898e86c85f278a47a6b9a1d358febc1054b9ee` |
| `.dev/logs/wt11b_t2.log` (282 tests, OK) | `b8c9cc1b77730752cc7b5a3f27aea68b0de391b14b6ed6e6aef3c06a7ba77163` |
| `.dev/logs/m11b4.log` (final: 19 of 20 killed) | `1ae311673beed34be915b2e4a9eca0eac1da8cd358267fab77de36f58a076805` (I also read an earlier partial copy at 9 of 20) |
| `.dev/logs/m11b3.log` | `5e074d280353f02e382522b2ff66388d3c5b63a1605ad82308fefd15c5e1b47f` |
| `.dev/wt11b/tests/review_mutants_result_increment_11b_r2.md` (at `c0b0547`) | `c67b2c29a9fbc030a99e7f9b9a4915ca8c1968bb9d633838f4eca12f379789be` (hash only) |
| `.dev/wt11b/tests/review_mutants_result_increment_11b_r2b.md` (at `c0b0547`) | `270a929dbbcbef1e23acc20737b63f387728295f7b6e1a86540b2ead80effdf8` |

## 3. SERIOUS CHALLENGE

**None new.** SC-11B-01, on `discover`'s query-less similarity sample and hub orientation, stays with the owner.

The orientation-size observation is not a SERIOUS CHALLENGE on the evidence I have (see F-11B-R3-07):
- The result's size is dominated by encoding choices of the implementation: opaque tokens and repeated version maps.
- I found no proof that a minimal conforming `MemoryResult` exceeds D2 §7.3's 1,500 tokens.
- It would become one only if a measured minimal encoding with the pinned tokenizer still does not fit.

## 4. Findings

Severity scale:
- **Blocking:** the answer contradicts accepted text. Stated as High or Medium.
- **Non-blocking:** a stated limit or a quality issue.

I found **no blocking defect** in the repairs.

### F-11B-R3-01 — Medium, non-blocking (test quality): several repair claims are still not discriminated

**What is now true.**
- `m11b4.log` shows `[12/20] c11b_r2_language_case: survived`. I had predicted this by trace before the run reached it: the `5fee060` root had no `languages`, so `merge` copied `["EN"]` without folding, and `_population` lowercases anyway.
- `c0b0547` gives the root `languages: ["en"]`. By trace, the mutant's identity fold then gives `{"en"} & {"EN"} = []`, so cells are left out. That kills it, and `…_r2b.md` records it killed.

**What remains** (at `c0b0547`, by trace):
1. **The "filtered root" claim in `test_R2_05_a_narrowing_inside_a_filtered_root_and_utc_months`.**
   - A mutant `merge = lambda a, b: b` survives.
   - The kept count under `{languages: ["EN"]}` alone gives the same 2026-11 event cell as the root, because `languages` already excludes coordination records. So `cells_total` stays 0.
2. **The "UTC months" claim.**
   - The second record ("english") is committed today, 2026-11-27, so `"2026-11" in months` holds whatever `_month` does with the late record.
   - Even alone, 2026-11-01 06:00 UTC stays in November in any session time zone at or east of −06:00.
   - So dropping `.astimezone(timezone.utc)` survives.
3. **F-11B-R2-03 (one engine deadline)** has neither a test nor a mutant.
   - `SearchCase` patches every engine cap to 60 s.
   - So `deadline = time.monotonic() + cap` (dropping `- outcome.elapsed`), or calling `discover.unexplored` without `stop`, survives.
4. **F-11B-R2-04's partial paths are not exercised.** The test's stop always fires, so `whole` is empty and only skipped-scope cells are built. These mutants survive:
   - `"unknown" if kept_limited else "exact"` → `"exact"`;
   - `if left > 0 or status != "exact"` → `if left > 0`.
5. **The search-side `bound=outcome.position`** in the `unexplored` call: dropping it survives, because no test commits into a left-out cell between pages.
6. **F-11B-R2-09** (`key_unavailable`) has no test.
7. **EXP-1 branches that remain untested:**
   - a chunk in a section that does not fit;
   - a chunk target on a revision that has become unreadable;
   - chunk identity under embedding version 2.
8. **`tests/README.md`'s row "R2-05 a filtered root, UTC months, case-blind languages"** claims all three. After `c0b0547` only the case fold is discriminated.

**Bounded repair.**
- Give the R2-05 root a `kinds` filter that the narrowing does not imply, with a coordination record or rendering outside it, so `merge = b` changes `cells_total`. Add mutants for `merge = b` and for the time max/min.
- Date only records whose UTC and local months differ, with no other record in the asserted month. Add a mutant dropping `astimezone`.
- Add an injected-clock test of the shared deadline. Add a test where only the narrowed count stops partway, so `kept_limited` and `left ≤ 0` are exercised.
- Add a test that commits into a left-out cell between pages, and a `key_unavailable` test. Each needs a mutant.
- Correct the README row.

### F-11B-R3-02 — Low, non-blocking: a budget-limited `discover` page can be refused although nothing changed, so I-211's "only an eligibility change refuses it" is false

**Location:** `discover.discover` → `build`.
- `count(..., bound=position)` runs under `_cap()`, which is 0.2 s.
- The page's fingerprint covers each cell's `count`, including its status.
- A mismatch raises `position_unsatisfied{discover_projection_changed}`.

**Counterexample.**
1. A scope holds several thousand spans. `index.Snapshot` calls `authz.readable` per span and checks `stop` every 256 spans, so at 0.2 s page 1 stops at, say, checkpoint 2,048. Its cells are `lower_bound`, and it has a continuation.
2. Page 2 is counted under slightly different load and stops at checkpoint 2,304. Its rows differ, so its fingerprint differs.
3. The page is refused, with no eligibility change and no write.

A budget-limited `discover` also offers no narrower call. The tests cannot show this, because they patch the cap to 60 s. The refusal is honest, which is why this is Low.

**Bounded repair**, either of:
- Bind the continuation to the counted extent: the scopes completed and the stop checkpoint per scope. Count later pages to that extent and fingerprint only that.
- Or state the limit in I-211 and, when the counts are `lower_bound`, offer narrower `upms_discover` calls in `next_calls`, per scope or per time range.

### F-11B-R3-03 — Low, non-blocking: the offered `upms_discover` does not return "the full list" of unexplored parts, and it is not an envelope next call

**Location:** `discover.unexplored` returns `next_calls: [{"tool": "upms_discover", "args": {"filters": root_filters}}]` inside `coverage.execution.unexplored`. `_content` puts only the continuation in the envelope's `next_calls`. I-211 says the call is offered "for the full list".

**Counterexample.**
1. An unfiltered root covers 1 scope × 12 months × 3 kinds.
2. A narrowing with `languages: ["de"]` leaves all 36 cells partly unexplored. Five cells are listed, and the summary is by scope and kind.
3. The offered `upms_discover{}` returns each cell's root count, for example 30 for (A, 2026-10, event). The unexplored size of that cell is 30 less its `de` records.
4. So no offered call yields the per-cell unexplored sizes beyond the five listed.

The call does give the right sizes for a time-only narrowing. R14 item 4 is still met by the totals per scope and kind, which is why this is Low.

**Bounded repair.**
- Offer both `upms_discover{root}` and `upms_discover{merge(root, request)}` and say the unexplored part is their difference per cell, or page the cell list with its own continuation.
- Put the call in the envelope's `next_calls`.
- Correct I-211's wording.

### F-11B-R3-04 — Low, non-blocking: a budget stop in the unexplored counts is not reflected in the envelope status or events, and its skipped entries lack fields

**Location:** `search.search` → `build`, which does `outcome.skipped.extend(outcome.unexplored["skipped"])` after `execute` returns.

What follows:
- `_content`'s status is `budget_limited` only for `LIMITING_EVENTS` in `outcome.events`, so it stays `complete`.
- `coverage.execution.events` and `budget.omissions` have no `work_budget`.
- `execution.evaluated` turns `lower_bound` although the search evaluated everything.
- The new entries have 5 keys, without `records`, `chunks` or `candidates`. `execute` adds those keys to its own entries before returning (D4 §10.5 "every field present"; R4-6).

**Counterexample.** A recall narrowing where `execute` takes 0.95 s of its 1 s cap:
- both counts stop at once, and every scope's size is `unknown`;
- the envelope still says `complete`, with `events: []`;
- only `skipped` and the text's `skipped:` list name the stop.

F-46 is met, since the stop is stated. The signals are inconsistent with 11a's own convention and with D2 §7.3 ("answered as budget-limited").

**Bounded repair.**
- Add the three keys with null values.
- Carry `unexplored.status` (`complete` or `budget_limited`), and either mark the envelope `budget_limited` without making the hit total `lower_bound`, or state that reading in I-211.

### F-11B-R3-05 — Low, non-blocking (a limit to state): the unexplored summary is bounded in cells but grows with readable scopes, and `key_unavailable` entries grow with records

**Location:**
- `unexplored`'s `by_scope_kind` has up to 4 entries per readable scope, the fourth for a scope the root count never reached.
- `_rendering` prints every one of them.
- `_coordination_population` appends one `key_unavailable` entry per such record.

**Counterexample** (sizes estimated):
1. A session reads 30 scopes, each with events, renderings and coordination records left out. That gives about 90 entries.
2. Each entry is about 40 reference tokens of JSON plus about 15 of text, so about 5,000 tokens.
3. No page fits at recall (4,000), and the answer is envelope-only.

The pilot's default grant reads only the owner's personal scope, and the per-scope watermarks already grow this way. So this is a limit to state, not a defect.

**Bounded repair.**
- Cap the summary, for example the largest N scopes plus a "rest" total with its status.
- Aggregate `key_unavailable` into one entry with a count of readable records.
- State the bound in I-211.

### F-11B-R3-06 — Low, non-blocking (the same shape exists in 11a's `search`): `discover` counts scopes its release right may not hold

**Location:** `discover.discover`.
- `scopes = readable_scopes(...)` is read before the right is held, and `delivery.read(scopes=sorted(scopes))` holds the right over them.
- `build` counts over its own `readable_scopes`, `counted_scopes`.
- `_page` reports `scopes` while the snapshot token carries `counted_scopes`.

`release.fence` fences only rights whose `release_scope_set` contains the barrier's scope. The release has no items, so `commit` checks no item scope against the right.

**Counterexample.**
1. The owner grants the session `read` on scope C after the pre-check and before `build`.
2. `build` counts record R in C.
3. A deletion of R commits after `build`'s snapshot. It fences nothing, since C is not in the right's set, and its barrier is acknowledged.
4. The release commits and is sent with a count that includes R, after the acknowledged barrier (§13.2).

The window is narrow. `search` has the same shape: `_scopes_of` versus `execute`'s readable scopes.

**Bounded repair:** count only over the intersection of `counted_scopes` with the right's scope set, and report that set. Or refuse with `release_unavailable` when `counted_scopes` is not a subset of the right's scopes. Apply the same in `search`.

### F-11B-R3-07 — Medium, non-blocking for 11b (11a's `_content`; route to 11a's independent review): an orientation-class search that finds anything has no releasable page, and its only next call is invalid

**This is my judgment of the orientation-size observation in `tests/README.md` and `.dev/wip/oq17/draft.md`.**

**The mechanism, by trace.**
- `fit_page(sizer, bound, 0, 1, page)` tries only `page(1)`. If that one-item page is over the bound, it returns `None`, since there is no reduced rendering.
- `_content` then raises `NothingFits([{"tool": "upms_search", "args": {"page_size": 1}}])`.
- `delivery.read` answers envelope-only with `budget_limited`.

**The size of one hit for one scope** (my estimate; I could not measure):

| Part | Estimate |
| --- | --- |
| Opaque tokens (base64 of about 150 bytes each, so about 200 characters and about 70–100 tokens each): `snapshot_position`, each item's `exact_facts.eligible_at`, and three `index_watermarks` per scope once E1, E2 and A are published | about 350–500 |
| The version map, with the 64-hex `e5-1-…` identity, repeated in `projection_versions`, `processing.by_version` and every route match | about 150–220 |
| About 120 JSON keys with their values | about 600–750 |
| Ten or so 26-character identifiers | about 100–140 |
| The text rendering | about 200–250 |

That totals roughly 1,400–1,850 reference tokens.

**Verdict on the observation.**
- It is plausible, and likely under the stand-in sizer. Under `o200k_base` it is borderline and not established.
- I could not tell which sizer the observing run's daemon used. The mutant-run header says the pinned tokenizer was bound.
- Without published tiers (watermarks `null`) or with fewer route matches, one item may fit.

**Why it matters.**
- The offered next call lacks the required `query_text`, so it is invalid. It also cannot shrink the fixed part.
- §10.10's envelope-only case offers "a narrower request, a smaller layer, or escalation". This offers none of them.
- T17 ("`upms_search` in each class") would pass on the size check but would not show a usable orientation search.

**Bounded repair.**
- In 11a, measure the fixed part with the pinned tokenizer.
- Shrink it: one snapshot reference per result, with `eligible_at` pointing to it; versions by reference; shorter opaque tokens.
- Make the next call valid: a template with `requires: ["query_text"]`, or the same plan at `recall`, or escalation in 11c.
- If even the measured minimum does not fit, raise it to the owner as the draft frames it.

### Notes that are not defects

- **`unknown_structure` on later `discover` pages** uses the current E1 and A marks while the snapshot token names the first page's position. It can change between pages without refusal. It is honest, but D-117's "the snapshot it counted" should say that it reflects indexing at read time.
- **`discover`'s `NothingFits` on a continuation page** offers a fresh `upms_discover{filters, max_content}`. That drops the token and restarts at page 1.
- **I-210** still omits the span-target rule: the chunks that cite the span, plus `neighbors` chunks.
- **An inherited crash:** `neighbors: null` still raises `TypeError` in `_around`. It predates 11b.
- **Continuations need the model:** a continuation of a chunk expansion still needs the model binding, although its range is fixed.
- **No hold race for counts.** `committer.internal` serializes `release.hold` and every barrier transaction under one commit lock. So the counts in `build`, which run after `hold` returns, either see a barrier or are fenced by it.

## 5. Disposition of F-11B-R2-01 to -09

| Finding | Disposition at `5fee060` |
| --- | --- |
| R2-01 (unbounded list) | **Resolved.** At most 5 cells, `cells_total`, `by_scope_kind` with sizes and statuses, a bounded text line, and `c11b_r2_unexplored_unbounded` killed. Residuals: F-11B-R3-03 and -05 |
| R2-02 (staleness, pre-hold counting, separate snapshot) | **Resolved by trace.** (a) Recounted on every page under current eligibility, and the plan keeps only `root_plan`. (b) The counts in `search` and in `discover` now run inside `build`, after `release.hold`. (c) `unexplored` runs on `execute`'s connection with `bound=outcome.position`. Only (a) is tested. Residual: F-11B-R3-06 |
| R2-03 (engine cap) | **Resolved by trace.** `discover` uses `_cap()` (0.2 s). The narrowing's two counts share one deadline of `cap − outcome.elapsed`. Untested (F-11B-R3-01) |
| R2-04 (silent budget stop) | **Resolved by trace for (a), (b) and (c):** skipped scopes become `unknown` cells; a cell missing from a budget-limited narrowed count is `unknown`; a cell with `left ≤ 0` that is not exact is kept; both stops are named in `skipped`. Residual: F-11B-R3-04. Partial paths untested (F-11B-R3-01) |
| R2-05 (test gaps) | **Partly resolved.** Killed now: `c11b_chunk_ignored`, the E1 clause of unknown structure, the `discover` refusal, and the language fold after `c0b0547`. The staleness case is tested, and the README mapping is corrected by a note. Remaining: F-11B-R3-01 |
| R2-06 (`discover` continuation) | **Partly resolved.** Later pages count to the first page's position, so a write no longer refuses a page (tested; two mutants killed). A budget-limited `discover` is still refusable without any change: F-11B-R3-02 |
| R2-07 (schema) | **Resolved:** `upms_discover` takes `**_READ_OPTIONS`, including `continuation_token`. I did not measure CM-7 (see the null envelope) |
| R2-08 (unit and case) | **Resolved:** I-211 states the record-level reading, and `merge` folds languages. It is discriminated only from `c0b0547` |
| R2-09 (key unreadable) | **Resolved in code** (11a's `search`): named as skipped, with `complete = False` and no hidden detail. A hidden key entry and an absent one read alike. Untested, and the entries grow with records (F-11B-R3-05) |

## 6. Answers to §4

| Item | Verdict |
| --- | --- |
| §4.1 `expand` | **No new defect found.** The innermost containing section is computed on headings with fences excluded, and it is chosen only when the whole JSON plus text fits the bound; otherwise the target with `neighbors` units. Neighbours count chunk numbers, and a span target uses the chunks that cite it. Chunk identity uses the same `chunks.split` over the same `canonical.span` rows at the served version; rendering vectors use the original's chunk numbers, so `revision:chunk` holds for both versions (untested under version 2). Continuations keep `range` and `rule`, closures included. Without a model, `chunk_unavailable` is returned and spans are the neighbours. `index` is served as `excerpt`; `full` gives the revision. `_eligible` runs before the text; argument refusals come first and read alike for hidden and absent revisions. **I-210 is sound**, apart from the omission noted |
| §4.2 `discover` | **Counts are eligible-only by trace.** They use `Snapshot(caller)` and `authz.readable` per coordination row; the 256-row checkpoints include hidden rows, the accepted R8-1 reading of T167. Cells are by UTC month, in records; pages are measured in `cell`. Each page's snapshot is a first-page position with current eligibility. The unknown-structure count is in spans, per I-211. The empty proposal list is a stated limit pending SC-11B-01. The recorded plan has filters, scopes, `root_plan`, the class and the position, and the release carries `plan_ref`. Residuals: F-11B-R3-02 and -06 |
| §4.3 `refines_plan` | **Only the caller's own plan can be refined:** principal and session must match, and a foreign or malformed identifier is refused alike. **Unexplored cells with sizes:** bounded, counted after the hold on the answer's snapshot (R14 item 4 met). Residuals: F-11B-R3-03 to -05. **Other filters:** kinds, channels, source classes, languages and time are merged as a conjunction, at record level as stated. A language or channel filter puts every coordination cell in the unexplored list, consistent with `search` |
| §4.4 Regressions | **None found by trace.** A search without `refines_plan` reports `unexplored: null` and `refines_plan: null`, with no text change. R2-09 changes 11a's coverage, deliberately. The MCP list adds `upms_discover`, and `test_skeleton`'s list matches. `test_overview`'s `plan_invalid{chunk}` is consistent. **CM-7:** I estimate roughly +80 stand-in tokens since 11a's 2,113, still under the 2,400 proxy; not measured |
| §4.5 Tests and mutants | **At `5fee060`, 19 of 20 were killed;** `c11b_r2_language_case` survived, matching my trace, and is killed at `c0b0547`. The claims listed in F-11B-R3-01 are still not discriminated |

## 7. Recommendation

**PASS for increment 11b within its stated scope.** This is a recommendation, not a PASS of record. I found no blocking defect.

- **F-11B-R3-01** should be repaired before the independent Codex pass, since the README claims evidence the tests do not give.
- **F-11B-R3-02 to -06** are Low.
- **F-11B-R3-07** goes to 11a's independent review and to the owner's observation.
- **SC-11B-01** stays with the owner.

## Required answers

**Material findings.** F-11B-R3-01 to -07 above. I launched no tools or agents beyond my own read-only commands.

**Realized results, and my null envelope.**
- I produced and ran no results and prepared no gate evidence.
- I reviewed the author's realized results:
  - `wt11b_t1.log`: 24 tests, OK.
  - `wt11b_t2.log`: 282 tests, OK.
  - `m11b4.log`, final: 19 of 20 killed, `c11b_r2_language_case` survived.
  - `m11b3.log`.
  - `…_r2b.md` at `c0b0547`: `c11b_r2_language_case` killed.
- **Not examined:**
  - which modules `wt11b_t2.log` covered;
  - whether the pinned-tokenizer `Tokenizer` CM-7 test ran;
  - which sizer the observing run's daemon used;
  - any run under embedding version 2;
  - any whole-suite run;
  - the mutant driver `.dev/wip/c14s/mutdriver.py`;
  - `…_r2.md`'s contents;
  - measured reference-token sizes, since every size here is an estimate;
  - timing under load.

**More than one variant.** None. I evaluated no analysis, pipeline, preprocessing, model or parameter variant. The mutant outcomes I cite are the author's. My trace predictions of mutant outcomes are not runs.

**Recorded tensions against relied-on D1/D2 authority** (D1 F-46, F-49, F-54; D2 1.11 §7.3).
- **Searched:**
  - `workplans/active/` for files naming F-46 or F-54, excluding candidate texts;
  - `UPMS_Owner_Questions_16_2026-11-27.md`;
  - the 11a repair-round 5 Claude review;
  - `history/SEMANTIC_EVOLUTION.md` for F-46, F-54 and SERIOUS CHALLENGE;
  - `.dev/wip/oq17/draft.md`;
  - D2 1.11 §7.3.
- **Found:** no recorded tension against F-46, F-49, F-54 or D2 §7.3.
  - Owner Questions 16 cites F-46 item 2 and T148 only for how E2 should carry restriction tags.
  - The oq17 draft records the orientation observation as a question of size, not as a tension with D2.
  - D2 §7.3's orientation limit is described there as "(the L0 hub)". That is relevant context for F-11B-R3-07, not a contradiction.
- **Not reached:**
  - the full texts of the annex candidates 6.18 to 6.26;
  - the independent reviews of candidates 6.18 to 6.25 that grep lists;
  - the pending independent reviews of 11a and 11b.
