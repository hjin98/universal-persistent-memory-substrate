# UPMS Slice 1a-core Increment 11b Review (Claude, not independent)

27 November 2026 · read-only review of `acce18d..d33326e` (branch `upms-increment-11b`, worktree `.dev/wt11b`, HEAD verified as `d33326e903fffb99e521889ddea13f566945eda6`) against the request `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11b.md` (SHA-256 verified: `6ff6939757818b83a5e46b16de73ebae47a2342419a0d437bd235895b770a6ea`).

**This review is not independent.** The author and the reviewer are both Claude (AGENTS.md: same-model-family review is not independent review). It is a recommendation only. It accepts nothing and is not a PASS of record. An independent Codex pass must follow.

## 1. Model and harness

- **Model:** Claude Opus 5.5 (`claude-opus-5-5`).
- **Harness:** a Claude Code subagent (Claude Agent SDK) with a Bash sandbox. I worked strictly read-only: `git log/show/diff`, `sha256sum`, `grep`, `sed -n`, `cat` and file reads.
- **Not done:** I ran no tests, databases, mutants or repository code, and launched no subagents or other tools.
- **Method:** I traced the code by hand and built each counterexample on paper. None was executed.

## 2. Files read, with SHA-256

**Authority and coordination** (repository root):

| File | SHA-256 | Read |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | whole |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11b.md` | `6ff6939757818b83a5e46b16de73ebae47a2342419a0d437bd235895b770a6ea` | whole |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a.md` | `b8259f7766fc30daa71461ea7fc442035fc7e94e4508d71c2eb90e850bd06c76` | §1–§2 |
| `workplans/active/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` | binding table |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` (matches the ratification) | §9.1, §9.7, §10.1–§10.10, §19 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` (matches) | rows T159, T17, X31(n), V-46, CM-6, CM-7, EXP-1, C-10.7-1 to -5, C-10.8-1 to -9 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` | R3, R5, R14, T148, T159, T167, R17 |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` | F-45 to F-49, F-54 |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` | grep only (discovery, §7.2) |
| `workplans/active/UPMS_Owner_Decisions_Retrieval_Critique_2026-11-05.md` | `2a971426b0f3c631be7b9760540471046d65f7f930088a0d2b7123ef0002c951` | D-117 row |
| `workplans/active/UPMS_Owner_Decisions_Retrieval_Translation_Economy_2026-11-05.md` | `34aef9d97785c9f2b861cf27074bd9679d78071723453fda1a620e043eab739c` | D-116 row |

**Code at `d33326e`** (paths under `.dev/wt11b/`):

| File | SHA-256 | Read |
| --- | --- | --- |
| `src/upms/reads.py` | `7986a758d3c8a999d522d6286cbcd2a670e1d08a393bf34ba0c94f7f735559e2` | whole |
| `src/upms/discover.py` | `ffd590e45e1244cd5aff41f27e35ea5fb0b364d59545456dc5342f436f5da0cb` | whole |
| `src/upms/search.py` | `62f5fedf2d1b74d75af7aeb8926613b3c5286822a233e9ce46a3cd05c02d018d` | diff, plus `_filters`, `Outcome`, `_population`, `_coordination_population`, `record_plan`, `_refined`, `load_plan`, `search`, `_content`, `_memory_result`, `_rendering` |
| `src/upms/daemon.py` | `0e1e3ad3c144c01e75da13e6902ec9fa773df6f6c27c953d2a3caa571d0ce909` | diff, `op_index_fields` |
| `src/upms/mcp.py` | `e3c0dcb638ab1c80342322f61a9ba56179c3ef26d55aa32372c289a6df7bafd2` | diff, `_READ_OPTIONS`, the `tools/call` path |
| `src/upms/README.md` | `cd4ec22442f00658ecdd75d9427176d4715fdb1e6395b7428592efecd5056f92` | section "Increment 11b" |
| `src/upms/chunks.py` | `f76b0b241cc99043928f168b15b7b13415ab5180c823df5d0b1aa6cbc7384784` | whole |
| `src/upms/similarity.py` | `7ae39a9d505e855c0f0c5769e5876741855f9fa00df7808c897f11d707ba4b45` | `Locator`, `vector_inputs` |
| `src/upms/worker.py` | `c302e37973352dc5d67d571d77746f72faaca0af17fc7ddfa5fd218e5bcd95f3` | `_embedding_inputs` |
| `src/upms/index_jobs.py` | `997d0bb3185bd4c304cba52ba203bc807d5bd08872eedc0483d1ebaa5368439d` | `_a_fields` |
| `src/upms/index.py` | `9973406c17c11575abcd1149fe93e0dffc4c18ff279f522e5e610795ab8f35dc` | `published`, `Snapshot` |
| `src/upms/delivery.py` | `b9a8855c2cf7c822ae2c369ce5c08f50ee12a9a2547d14ff2a60ad4ab4625b84` | `Content`, `NothingFits`, `read`, `envelope_only` |
| `src/upms/embedding.py` | `7cdf25c1ddd12bdece0f745e64dc18df93b18001fa2e5b746403ff97bdfc0df8` | `Version`, `VERSIONS`, `served`, `Model`, `LocalModel` |
| `src/upms/lexical.py` | `261a62d176482d15568b2bb7af0ad6703ae95765a692bc7331fb020d752af2e6` | `spans`, `SURVIVING` |
| `src/upms/coordination.py` | `bf63c584e94ad291a8d666c8de91a3d716b3f99aa6fdb7b612e8deda8a701494` | `load_key` |
| `src/upms/capture.py` | `39f4fdaa2df4272868f33eeb90ef41cbaea2cb5dad25510850ae72d336889e1c` | `spans_for` |
| `src/upms/tokens.py` | `e4b8454a7c182c5190e21affc3405827383c8351d5ac0c92e3580a9af3b08005` | `issue` |
| `src/upms/ids.py` | `8a33a3228898177e2d9aa98b526bdf2eb368f1e507a24457a937b6f3959c82fe` | `new_id` |
| `tests/test_increment11b_db.py` | `90f7c25bea1a3fc3d356352c23f98736d6bad42afe9182d7f4dd8b7b71be2581` | whole |
| `tests/review_mutants.py` | `efc84becfd61e6bd0071922b7927f9c99dfeaee9d0d1382bb6114671a64b1f98` | diff (`c11b_` entries, `c11a_configuration_not_recorded`) |
| `tests/README.md` | `8cbbbbb97b4deb379100510851038865fe7601032ac0a19c83cdc1acd16a3ebf` | section "Increment 11b" |
| `tests/test_overview.py` | `52979055c6fc6d8da734083840561055eff2ef954e7e50945bdbe47c80e393f7` | diff only |
| `tests/test_skeleton.py` | `e57d3c9abe9bb278ed954ad3e94fa24f5944ccb05370f43fa470ad7d21e3ec05` | diff only |

**The author's logs** (paths under `.dev/logs/`, reviewed only):

| File | SHA-256 |
| --- | --- |
| `wt11b_t2.log` | `c2e1f8ce8e0439cc82b5dc2de063bb858629e883991dc9e9b0b913113d63e8db` |
| `wt11b_t3.log` | `8f7440433b9af6e88bff8954b816dc8718d69da75389fbd8ad0773af9049c99f` |
| `m11b1.log` | `56b5da615a93abf878b7d5a3dd9802935aa0fe89ed13ee19ede0b037f6e9b87a` |

## 3. SERIOUS CHALLENGE

**SC-11B-01 — `discover`'s similarity sample and hub orientation are not defined by accepted text.** Route to D4 0.51 §10.7, with the annex R14 owner (D3).

1. **The required sample.** D4 §10.7 says `discover{filters}` returns "at most 5 similarity proposals, labeled". Annex R14 item 1 says "a small sample of similarity proposals [is] added, labeled". Evidence X31(n) runs "`discover` over a population with many similar spans" and expects "at most 5 proposals, labeled". C-10.7-3 is marked covered by T159 and X31(n).
2. **Why it cannot be built from that text.** D4 defines a similarity proposal only relative to a query vector (§10.3 items 4–5: "compare the query vector…"). `discover{filters}` carries no query text. Nothing accepted says what a query-less "sample of similarity proposals" is: medoids, a random eligible sample, near-duplicate clusters or something else.
3. **What the code does.** The implementation returns none (reading I-211). That satisfies "at most 5" only vacuously. X31(n)'s stimulus ("many similar spans") presupposes a nonempty sample, so C-10.7-3 cannot be closed honestly by an implementation reading.
4. **A related tension.** D4 §10.7 says it returns "the broad step of R14 item 1". R14 item 1 includes "Hub orientation", and D-116 says the investigator "sees the overview". Yet §10.7's list omits the hub, and I-211 leaves it to `get_overview`.
5. **What I ask.** The owner should either revise D4 §10.7 and X31(n) to say "no proposals without query text, stated as not evaluated", or define the query-less sample and its eligibility (R5). In the same decision, say whether the hub belongs in `discover`.
6. **Until then.** I-211's empty list is a reasonable stated limit. It is not evidence for C-10.7-3.

## 4. Findings

Severity scale:
- **Blocking:** the answer contradicts accepted text. Severity is High or Medium as stated.
- **Non-blocking:** a stated limit or a quality issue.

### F-11B-01 — High, blocking: a second narrowing loses every unexplored part

**Authority:** T159 ("`discover` over F-ENV; then narrow twice … the final answer lists unexplored parts with sizes"); R14 items 3–4; D1 F-54.

**Location:**
- `src/upms/discover.py` `unexplored`: `if fields.get("operation") != PLAN_KIND: return []`.
- `src/upms/search.py` `search()`: `extra = {"refines_plan": …, "unexplored": discover.unexplored(refined, request.filters)}`.

**What goes wrong.** A search plan's fields have no `operation` key (`record_plan`), and nothing carries the previous plan's `unexplored` forward.

**Counterexample.**
1. `discover` records P0 with cells (S, 2026-10, event, 5), (S, 2026-11, event, 3) and (S, 2026-11, coordination, 2).
2. `search{query_text, filters: {time: {from: "2026-11-01T00:00:00+00:00"}}, refines_plan: P0}` records P1. P1's unexplored is [(S, 2026-10, event, 5)].
3. `search{query_text, filters: {kinds: ["event"], time: {...}}, refines_plan: P1}` records P2. `unexplored(P1.fields, …)` returns `[]`, because P1 is not a discover plan.
4. P2 is T159's final answer. It reports `unexplored: []`, although October's 5 events and November's 2 coordination records were never searched. That treats them as searched, which F-54 forbids.

**Bounded repair.**
- Each refining plan stores its root discover plan (`root_plan`, or the root's cells).
- A refinement computes unexplored against the root's cells under the conjunction of its own filters, and unions the result with the refined plan's `unexplored`.
- Add a test that narrows twice, and a mutant that drops the carry.

### F-11B-02 — Medium, blocking: parts excluded inside a cell are never reported as unexplored, and the month comparison ignores time zones

**Authority:** D1 F-54 ("the parts of the population a later step did not pursue are unexplored. The final answer reports them, with their known sizes"); R14 item 4.

**Location:**
- `src/upms/discover.py` `unexplored`: `month < time_filter["from"][:7]` and `month > time_filter["to"][:7]`; only `kinds` and time are considered.
- `_month`: `at.strftime("%Y-%m")` in the connection's time zone.

**Counterexamples.**
- **(a) Mid-month bound.** `filters.time.from = "2026-10-15T00:00:00+00:00"`. The cell (S, 2026-10, event, 10) is not excluded, since `"2026-10" < "2026-10"` is false. The records of 1–14 October are not searched and not reported.
- **(b) Other filters.** `filters.channels = ["task_checkpoint"]` over a cell of 6 notes and 4 checkpoints. If nothing matches, execution is complete, absence is stated and unexplored is `[]`. The 6 notes were never pursued.
  - I-211 and the `unexplored` docstring say these filters "narrow inside a cell, which the narrowing search's own coverage reports".
  - That is false. `_memory_result` reports only the post-filter `population`, and nothing about what the filters removed.
- **(c) Time zones.** The filter `to = "2026-10-31T23:00:00-10:00"` (2026-11-01T09:00Z) takes the prefix "2026-10". The UTC cell "2026-11" is then wholly "excluded", although its first 9 hours were searched. The reverse case under-reports in the same way.

**Bounded repair.**
- Compare instants, not string prefixes, with months computed in UTC and stated as such.
- Classify each root cell as excluded, partial or included under every filter.
- Report partial cells with a bounded size (an upper bound of the cell count, status `bounded`), or count the complement exactly from E0 at the narrowing's snapshot under current eligibility.
- Correct I-211 and the docstring.

### F-11B-03 — Medium, blocking: unexplored sizes are stale counts that are not revalidated, and their status is dropped

**Authority:**
- F-46 item 2 ("Coverage speaks only of records the reader may know exist … Hidden records are never counted").
- Annex R5 (eligibility on "discovery counts … continuation tokens and caches").
- R4 ("every count names its unit and its status"); D-117.

**Location:**
- `src/upms/discover.py` `record_plan` stores only `r["count"]["value"]`.
- `unexplored` emits `_n(value, "record")`, whose status defaults to `exact`.
- `src/upms/search.py` `_refined` checks only the principal and session. Compare the continuation path, which refuses when `token.scopes != readable_scopes(...)`.

**Counterexamples.**
- **(a) A scope becomes unreadable.**
  1. Session S runs `discover` while scopes A and B are readable. The cells include (B, 2026-11, event, 7).
  2. The owner narrows S's session grant to exclude B.
  3. S runs `search{refines_plan: P, filters: {kinds: ["coordination"]}}`. Its coverage lists (B, 2026-11, event, size 7) for a scope S can no longer read.
  4. A restriction tag added later to a record in A is still counted the same way.
- **(b) A lower bound becomes "exact".** A budget-limited `discover` reports its cells as `lower_bound`. The narrowing search reports the same sizes as `exact`.

**Bounded repair.**
- Recompute the excluded cells' sizes from E0 at the narrowing search's snapshot under the caller's current eligibility, using `discover.count` with the complement filters.
- Failing that, at least drop cells whose scope is not in the search's `readable_scopes`, store and emit each cell's status, and label the sizes with the discover snapshot.

### F-11B-04 — Medium, blocking: the agent's text rendering omits the unexplored parts

**Authority:**
- §10.5 rendering rule: the text "carries, in text, every limitation its consequence class requires (D1 F-49)".
- F-49: a lower class "never omits one that could change the reader's use of the answer".
- F-54: the final answer reports the unexplored parts.

**Location:** `src/upms/search.py` `_rendering`. Only `_memory_result`'s JSON carries `refines_plan` and `unexplored`.

**Counterexample.** In F-11B-01's step 2 with no exact hit, the text reads, in full:
- "No item of the population satisfies the plan at these versions.";
- `[execution: exact; … skipped: none; …]`.

It says nothing about the 5 unexplored October events. The agent reads this text (§10.5), and the answer makes no statement there that October was not searched.

**Bounded repair.** When `unexplored` is nonempty, add a line such as `[unexplored after narrowing plan P: <scope> <month> <kind> <n> (<status>); …]`, summarized under the class limit. Keep the absence sentence verbatim. Add a test and a mutant.

### F-11B-05 — Medium, blocking: `neighbors` is miscounted for chunk targets under embedding version 1, the served configuration

**Authority:** D4 §10.8 ("the target with `neighbors` chunks on each side"); EXP-1 (`neighbors` 0, 1 and 2, with "ignoring `neighbors`" as the named failure).

**Location:** `src/upms/reads.py` `_around`: `inside = [i for i, (a, b) in enumerate(units) if a < target_hi and b > target_lo]`.

**What goes wrong.** Version 1's chunker (`span_windows`) emits windows of at most 256 tokens overlapping by 32 (`chunks._windows`). So a window's byte range overlaps its neighbours, and `inside` for a chunk target holds k−1, k and k+1.

**Counterexample.**
1. Capture yields one span per language and source-class run (`capture.spans_for`). Take a one-span English note of about 600 tokens with no heading.
2. Its windows are c0 (tokens 0–256), c1 (224–480) and c2 (448–600). `_section` returns None, so the neighbour rule applies.
3. `expand{chunk: 1, neighbors: 0}` returns c0.start to c2.end, the whole note, as `rule: "neighbors"`.
4. `neighbors: 1` returns the same range. In general one extra chunk is returned on each side.

The 11b test does not see this: every paragraph is its own span of about 105 tokens, so no windows overlap.

**Bounded repair.**
- For a chunk target, set `first = chunk - n` and `last = chunk + n` over chunk numbers.
- For a span target, use the first and last chunk whose `spans` cite it.
- Add a test of a long single-span note under version 1 with `neighbors` 0, 1 and 2.

### F-11B-06 — Low, blocking: `expand{chunk, detail: full}` is refused

**Authority:** D4 §10.8 ("at `full`, the whole revision"); EXP-1 ("expand a proposal's chunk … with `detail: full` … `full` returns the revision").

**Location:** `src/upms/reads.py` `build`, branch `elif detail == "full" or not spans:` followed by `if chunk is not None: raise UpmsError("plan_invalid", reason="chunk")`.

**Counterexample.** `expand{revision: R, chunk: 0, detail: "full"}` on a readable revision returns `plan_invalid{reason: chunk}` instead of the whole revision. A caller can work around it by omitting `chunk`.

**Bounded repair.** Refuse `chunk` only when `not spans`. At `full`, return the whole revision; checking that the chunk number is in range is optional. Add the EXP-1 subcase.

### F-11B-07 — Medium, blocking: `discover` cannot page, and beyond about 20 cells it offers a call that can never be served

**Authority:** §10.10 (with zero allowance, `next_calls[]` gives "a narrower request, a smaller layer, or escalation"; §10.5: "the cheapest calls that obtain what was left out"); T17 (every agent-facing result, `upms_discover` included; "a cut result reports `returned` against its total with a continuation").

**Location:** `src/upms/discover.py` `build`:
- `if need > bound: raise NothingFits([{"tool": "upms_discover", "args": {"filters": filters, "max_content": need}, …}])`;
- `class_limit=search.CLASS_CAPS["orientation"][2]`, which is 1,500.

**Counterexample.** These sizes are my estimate, not measured.
- Each row costs roughly 60 reference tokens across JSON and text: a 26-character base32 scope identifier, the row's JSON, and its text line.
- The fixed part (data notice, snapshot token, coverage, plan reference) is a few hundred tokens.
- So an MCP session's 1,500-token bound fits about 20 rows.
- One scope with three kinds over seven months gives 21 cells. Every `discover` then returns an envelope-only `budget_limited` result.
- The offered `max_content: need` exceeds 1,500 and is clamped back to it by `Delivery.read` (`bound = min(class_limit, max_content, remaining)`). Following the offer gives the same answer forever.

**Bounded repair.**
- Page the rows with an authenticated continuation (bound to the session, plan and snapshot) and report rows returned against the total.
- Or offer narrower `next_calls`, for example a commit-time range per group of months or per scope.
- Record `discover`'s consequence class (orientation) as a reading; it is not in I-211.

### F-11B-08 — Low: `upms_discover` advertises `detail: {"enum": ["index"]}`

**Location:** `src/upms/mcp.py` line 166. Every other read advertises `["index", "excerpt", "full"]`.

**Problem.** The server does not enforce the enum, so `excerpt` is answered at `index` correctly. But a schema-validating MCP client cannot send `excerpt` or `full`, so CM-6's matrix ("every read … with each of `index`, `excerpt` and `full`") cannot be run through such a client.

**Repair:** use `_READ_OPTIONS["detail"]`.

### F-11B-09 — Low: the next call `discover` suggests is invalid as given

**Location:** `src/upms/discover.py`: `"next_calls": [{"tool": "upms_search", "args": {"refines_plan": plan_id}}]`.

**Problem.** `upms_search` requires `query_text`, so this call is refused as written.

**Repair:** mark it as a template that needs `query_text`, or put it in guidance rather than `next_calls`.

### F-11B-10 — Low: `expand`'s no-fit next call drops the target

**Location:** `src/upms/reads.py` around line 523: `"args": {"revision": revision, "detail": detail, "max_content": need}`.

**Problem.** The call drops `span`, `chunk` and `neighbors`, so following it expands span 0. This already existed for `span` before 11b; 11b extends it to the new `chunk` target.

**Repair:** carry the target arguments.

### F-11B-11 — Low: unrecorded readings in `discover`'s counts

**Location:** `src/upms/discover.py` `count`; `search._coordination_population`, which `discover` reuses.

- **(a) Unembedded spans.** The unknown-structure count covers only spans not yet in E1, spans tagged `und`, and fallback-only spans. §10.5 defines `processing.unprocessed` as spans "not yet indexed or embedded". With E1 built and A not built, `unknown_structure` is 0 for `en` spans.
- **(b) Uncounted coordination records.**
  - A readable coordination record whose key-registry entry is unreadable (`load_key` returns None) is silently not counted, while the count stays `exact`.
  - Counting also decrypts every coordination payload. When a payload cannot be opened, the counts become `lower_bound`, although counting needs no payload.

**Repair:** record readings (a) and (b), or count records without opening payloads and include unembedded spans.

### F-11B-12 — Medium, non-blocking (test quality): the tests do not discriminate several claims, and `tests/README.md` maps them as covered

**Location:** `tests/test_increment11b_db.py`; `tests/README.md` "Increment 11b".

- **V-46 is not realized.** Its row asks for "3 months × 2 kinds, each cell vs reference. Mutant: month dropped". The test creates records in one month and asserts only `len(c["month"]) == 7`.
  - A mutant `_month = lambda at: "unknown"` survives, because `len("unknown") == 7`.
- **`unknown_structure` is never asserted for its value.** A mutant setting `unknown += 0` survives.
- **No test covers:**
  - two narrowings (F-11B-01);
  - unexplored cells under a time filter (F-11B-02);
  - version 2 chunk identity (the request asks for both embedding versions);
  - long-span neighbours under version 1 (F-11B-05);
  - `chunk` at `full` (F-11B-06);
  - a continuation whose first page fell back from a section to its neighbours; dropping `fixed` would recompute the range from the tail. The author states this gap.
- **Weak containment check.** The chunk test checks only that the chunk lies inside the returned range. It would pass for any wrong chunk number whose bytes fall in the same "## Risks" section.

**Repair:**
- Realize V-46 with three months, two kinds and reference cells.
- Assert the unknown-structure count against a reference.
- Add the cases above with matching mutants.
- Mark V-46 and X31(n) unrealized in `tests/README.md`.

### Notes that are not defects

- **Chunk identity (I-210) holds while the served version is unchanged.** `_chunks` uses:
  - the same `chunks.split`;
  - the same `(span_no, byte_start, byte_end)` rows ordered by `span_no` (`index_jobs._a_fields` against `reads.target`);
  - the same decrypted payload bytes;
  - the same tokenizer file hash;
  - `embedding.served(tenant)`;
  - and the regex-version guard under version 2.

  A rendering proposal's handle names the original revision's chunk (`similarity.vector_inputs`, `Locator.revision = original`), so `expand` on that handle reads the matching original bytes.
- **Section rule.** The innermost section ("a heading with its subsections"), with headings inside code fences skipped, matches §9.7 item 4. "Fits" is measured on the exact JSON plus text rendering. That reading is sound.
- **Eligibility on the new `expand` paths** is checked before any chunking: `_eligible`, then `target` inside `build`.
- **`_refined`** refuses another session's plan and a malformed identifier in the same way.
- **`discover`'s counts** come from `index.Snapshot(caller=…)` and `_coordination_population(caller)`, under one repeatable-read snapshot whose position is the issued snapshot token.
- **Minor reading.** `refines_plan` accepts any of the session's plans, not only "the last" (§10.7).

### Answers to §4's questions

| Item | Verdict |
| --- | --- |
| §4.1 `expand` | **I-210 is sound in identity and in the fit reading, and unsound in neighbour counting** (F-11B-05). `full` with `chunk` is wrong (F-11B-06). Behaviour without a model, the layer fallback (`index` → `excerpt`) and continuation range-keeping are correct by trace. |
| §4.2 `discover` | **Counts cover eligible records only:** yes by trace (T148/T167, with the work-budget status difference permitted by T167's boundary). Cells and units are as stated. The snapshot is consistent. Unknown structure has an unrecorded reading (F-11B-11). The empty proposal list is the subject of SC-11B-01. The recorded plan loses count statuses (F-11B-03). The result does not scale under the bound (F-11B-07). |
| §4.3 `refines_plan` | **Only the caller's own plan can be refined:** yes. **Unexplored cells with their sizes:** defective (F-11B-01 to -04). **What a narrowing by other filters reports:** nothing, contrary to I-211's own claim (F-11B-02b). |
| §4.4 Regressions | **None found by trace.** Searches without `refines_plan` gain two coverage keys (`refines_plan: null`, `unexplored: []`). The MCP tool list and `test_overview`'s new expected reason are consistent. I did not re-measure the 2,000-token tool-definition bound (CM-7). The author's `wt11b_t3.log` shows `test_skeleton` at 37 tests, OK, with no skip markers. |
| §4.5 Tests and mutants | **They discriminate what they directly assert:** `m11b1.log` shows 9 of 9 killed by their intended tests. **They do not cover the gaps in F-11B-12.** |

## 5. Recommendation

**NO-PASS for increment 11b within its stated scope.** This is a recommendation, not a PASS of record.

- **Blocking:** F-11B-01 (High); F-11B-02, -03, -04, -05 and -07 (Medium); F-11B-06 (Low).
- **SC-11B-01** goes to the owner (D4 §10.7 / R14 item 1). It does not block 11b's other parts, but C-10.7-3 and X31(n) cannot be counted as evidence until it is answered.

## Required answers

- **Material findings.** Those of §4 and SC-11B-01. No tools or agents were launched besides my own read-only commands.
- **Realized results, and my null envelope.**
  - I produced and ran no results and prepared no gate evidence.
  - I reviewed the author's realized logs `wt11b_t2.log`, `wt11b_t3.log` and `m11b1.log`: their summaries, failure lines and progress markers only.
  - Not examined:
    - the whole-suite run at `d33326e`, which has not been run;
    - any run under embedding version 2;
    - the actual pinned-tokenizer sizes of the tool definitions and of `discover` results; F-11B-07's sizes are estimates;
    - the mutant driver's internals and any other logs.
- **More than one variant.** None. I evaluated no analysis, pipeline, preprocessing, model or parameter variants.
- **Recorded tensions against relied-on D1/D2 authority** (F-46, F-49, F-54; D2 1.11 §4.2, §7.2).
  - **Searched:**
    - `workplans/active/` for "F-54", "F-46", "refines_plan", "discover" and SERIOUS CHALLENGEs naming discovery, unexplored parts or similarity proposals;
    - `UPMS_D1_1_22_Astra_Review.md` and `UPMS_D4_0_51_Evidence_1_53_Astra_Review.md` for F-46/F-54;
    - `history/SEMANTIC_EVOLUTION.md`;
    - `UPMS_Owner_Questions_16_2026-11-27.md` and the D-116/D-117 decision rows;
    - D2 1.11 for discovery text.
  - **Found:** no recorded tension against F-46, F-49 or F-54. D-117 supports labeled count statuses. D2 1.11 has no discovery-specific text.
  - **Not reached:** the full text of earlier owner-question files 10–15, and the pending independent review of 11a.
