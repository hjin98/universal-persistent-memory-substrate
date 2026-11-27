# UPMS Slice 1a-core Increment 11a Repairs Review, Round Seven (Claude, not independent)

## 1. Reviewer, harness and date

- **Reviewer:** Claude (Anthropic), Opus 5.5 (`claude-opus-5-5`). The repairs were also written by Claude. Under AGENTS.md this review is therefore **not independent**, and it cannot stand in for the Codex (Astra) pass that must come before any PASS of record.
- **Harness:** a Claude Code subagent working read-only. I used only `git log`, `git show`, `git diff`, `git status`, `git rev-parse`, `grep`, `sed -n`, `tail`, `ls` and `sha256sum`. I launched no agents.
- **Date:** 27 November 2026.
- **Subject:** `789d083..f12d96e` (one commit) on `upms-increment-11a-r6`, in worktree `.dev/wt11a6`.
  - HEAD is `f12d96e76d4dc52fd5096dbeedf6503786f8e8f5`.
  - `git status --short` in the worktree is empty.
- **What I did not do:**
  - I created, changed or deleted no file.
  - I ran no test, mutant, database, server or repository code.
  - Every counterexample below is a static trace through the code at `f12d96e`. None was observed in a run.
- **Anchoring:** I read the request, and the round-six record for the R6 dispositions only. I rebuilt the contract from the accepted text (D4 0.51 §10.3–§10.10 and §16; D2 1.11 §4–§7; core 6.29 §9.5; D1 1.22 F-46; annex 6.28 R5, T148 and T167). Then I traced the code against that contract. I did not take the commit message, I-207 or the round-six conclusions as true.

## 2. Files read and their SHA-256

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a_Repairs_7.md` | `88520bb38ced7ba3b95e65c80b2bbe0e85f4bb14071076ac1d326c7d584390e4` (matches the request) |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a.md` (hash only; scope as the request states it) | `b8259f7766fc30daa71461ea7fc442035fc7e94e4508d71c2eb90e850bd06c76` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_6_Claude_Review.md` | `f6811aa3775e2db2e075367f1c810a07feea8579a9a464c6e8fd7bd809b95b46` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` (§10.1–§10.10, §16) | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` (§4–§7) | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` (§9.5, by grep) | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` (R5; T148 and T167) | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` (F-46) | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `.dev/wip/oq16/draft.md` (§9) | `d44956e11e4780657dd273ec9f22c98dd011e486c02c274fec16639935a290b7` |
| `.dev/wt11a6/src/upms/search.py` (`Outcome`, `_complete`, `_skipped`, `_coordination_population`, `_span_key`, `_blocks`, `execute` whole, `_exact_elsewhere`, `_identifiers`, `search`, `_unknown_so_far`, `_total`, `_content`, `_memory_result`, `_rendering`) | `938cd943782ce17e247dbf40b65151427815365c36980810e8967afc732f0d34` |
| `.dev/wt11a6/src/upms/index.py` (`Snapshot.__init__`, `_rendering_eligible`, stop sites by grep); unchanged since round six | `9973406c17c11575abcd1149fe93e0dffc4c18ff279f522e5e610795ab8f35dc` |
| `.dev/wt11a6/src/upms/README.md` (I-204 to I-209) | `c8369965877fe440632f806488369aea0c786ae766f2340c7bac48b163190716` |
| `.dev/wt11a6/src/upms/similarity.py` (`published_vectors`, `eligible_spans`, `_eligible_vectors`) | `a59ac5d2c8145ae57618c960f63399474c66b04cc12430f41098fe48eb1159e8` |
| `.dev/wt11a6/src/upms/authz.py` (`readable`) | `3e986dceadb64e116239b241e7cf0a9bcba87c5cf4dd7ab4a70c10d5230507bc` |
| `.dev/wt11a6/tests/test_increment11a_db.py` (helpers; the range's diff; `RepairsFive` new tests) | `87f0bd850599a52557ae646a5e4963d1f251b97d46bc7f676a222f4f829f040a` |
| `.dev/wt11a6/tests/review_mutants.py` (the range's diff; `c11a_r5_cursor_inside_group`) | `2ccb4b29364d1c13e6f330226f529372158e0ed7044311d45d79f84e27bdaa11` |
| `.dev/wt11a6/tests/README.md` (round-five and round-six tables) | `054e3bb40a34b390c6c578e61e6e782533602fcf078a3eb07466c2eea9e70b9b` |
| `.dev/logs/wt11a6_t2.log` (tail) | `0a254b1b6278fd6f3195869f7c0befb486b8224d76e9d6f0632a71829db07439` |
| `.dev/logs/wt11a_unix5.log` (tail; still in progress when read) | `0e26ac46ca6a9f85836c11396d7554b3ce19670ea74f8b3e7966a1e3062ddd2f` |

**What the logs show:**
- `wt11a6_t2.log` ends "Ran 57 tests … OK, exit 0". Its tail does not name the commit it ran.
- `wt11a_unix5.log` has no summary line yet and no `FAIL` or `ERROR` lines.
- No `.dev/logs/m11a7*` to `m11a1x*` mutant log exists, so no mutant outcome at `3ef0bfc`, `789d083` or `f12d96e` is evidenced.

## 3. SERIOUS CHALLENGES

**No new SERIOUS CHALLENGE.**
- R7-1 below is an implementation defect against unchanged accepted text, and it has a bounded repair.
- SC-I11A-01, -02 and -03 remain with their owners. I did not re-assess them.
- The R5-1 residue is stated in I-207 and routed to the owner and D3 as an owner question (draft §9). I assess only how accurate that statement is (R6-4, R7-3).

## 4. Disposition of R6-1 to R6-6

| Item | Disposition |
| --- | --- |
| **R6-1** the coordination-population stop counted hidden rows | **The count is repaired; the same path still leaks presence and scope (R7-1, blocking).**<br>`"records": None` (search.py:689) removes the count.<br>But the stop is still checked once per row before the readability filter, and the part carries the halting row's `scope`. So whether the part appears, the scope it names and the `coordination_records` status (`exact` or `lower_bound`) still depend on hidden rows. The new test, `test_R6_1_…`, checks one world only and cannot detect this. |
| **R6-2** identifier hits keyed ahead shortened windows to one group | **Repaired.**<br>The in-loop check (search.py:960) counts only hits keyed at or below `frontier`. Identifier hits keyed past it are clamped and resolved again by a later window.<br>I traced the R6-2 test with `CANDIDATE_CAP` 2 and `FIRST_BLOCK_ITEMS` 1:<br>• the code at `f12d96e` takes 5 windows (4 continuations, within the bound of 6);<br>• the mutant `c11a_r7_cap_counts_ahead` takes about 9 windows (8 continuations), so the test kills it.<br>Round six's 250-record coordination-key example now advances a whole block per window. I found no regression: the cap and the trim still bound releases at `CANDIDATE_CAP`. |
| **R6-3** block growth multiplied per-block fixed work | **Repaired as a bounded, stated cost. The formula in the docstring, I-207 and draft §9 is wrong for large windows (R7-3).**<br>`_blocks` (search.py:744) now grows by items: 256, 512, …, 16,384, then 20,000 per block. A group is never cut, so a block can exceed its allowance by one group.<br>• For a window of N ≤ 32,512 items there are ⌈log₂(N/256 + 1)⌉ blocks, at most 7.<br>• Beyond that there are 7 + ⌈(N − 32,512)/20,000⌉, about 6 more than the fixed-20,000 design.<br>• Round six's example (9 members, a 10,000-span segment) drops from about 126 decodes and connections to about 54, against 9 for fixed blocks.<br>• Progress under a budget stop still holds: a stop in block k > 0 keeps block k−1, which is at least 256 items.<br>Not a contradiction of accepted text; latency is for the bench (D2 §12). |
| **R6-4** stated limit, R5-2 sentence and draft §9 | **Mostly repaired; Low residue (R7-3).**<br>I-207 now:<br>• names "the evaluation of its first block";<br>• says page continuations still run;<br>• narrows the R5-2 sentence correctly;<br>• says the frequency is unmeasured.<br>The limit sentence slightly overstates the case, conservatively: with one member and one scope, a stop late in block 0 that leaves group 0 decided keeps earlier groups and does continue. With several members or scopes, the members evaluated after the stop leave the whole block undecided, so the statement holds.<br>Draft §9 still omits the R5-2 residue and R5-3 from its stated limits, and it does not mention the page continuations. |
| **R6-5** an unordered window could exceed the cap silently | **Repaired, but the trimmed count can be wrong (R7-2, Low).**<br>The trim now applies to every window (search.py:1003). An unordered window that is trimmed records `candidate_cap` (via `out.capped`) and the part `checked candidates after the cap`.<br>`next_cursor` is nulled afterwards, so it offers no window continuation, as I-207 states. Trimmed candidates are never proposed (the `keys` check in the similarity loop). |
| **R6-6** the group-cut test was probabilistic | **Repaired.**<br>The test uses one block with a cap of one, keeps making pairs until some rendering sorts after its source (R > S), and puts a plain source last. Each window trims after its first source.<br>Under `c11a_r5_cursor_inside_group` the cursor is `(pos, S, S)`. The next window then evaluates `(pos, S, R)` without its source, and `_present_renderings` releases R as `rendering_insertion`, so the test fails and the mutant is killed.<br>The kill is deterministic once the loop has found a pair. The loop's own failure chance is about 2⁻³⁰ (the `assertLess(…, 30)` bound), which has nothing to do with the mutant. |

## 5. New findings

### R7-1 — Medium, blocking: a stopped coordination population reveals hidden coordination records by the part's presence, its `scope` and the count status

**Location:**
- `search._coordination_population`, search.py:685–694. The `halt = stop()` check runs for every row of `rows` before `authz.readable` (line 695). The appended part uses the loop variable `scope`, and the function sets `out.records_complete = False`.
- That part goes unchanged into `coverage.execution.skipped` (search.py:1742) and into the text ("coordination coordination records in S: work_budget", `_rendering`).
- `records_complete` sets `coordination_records.status` (search.py:1748–1749).
- The check predates this range (`11141cb`). The R6-1 repair left it in place.

**Accepted text contradicted:**
- D1 1.22 F-46 item 2: "Coverage speaks only of records the reader may know exist".
- D2 1.11 §7.2 item 3: no displayed number, explanation or continuation is computed from hidden content.
- Annex T167, same-resource-outcome case: "the reader sees the same … coverage". T148 is the same.
- Under T167's resource-outcome boundary as well, neither world may show anything computed from hidden content.

**Counterexample (a): presence and count status.**
1. Reader C can read scope S. S holds exactly one active coordination record, X, which carries a restriction tag denying C read. S has event spans; coordination records carry none.
2. The budget runs out while eligibility is fixed for S (the `snapshot.stopped` path). That depends only on S's spans, so both worlds stop at the same point.
3. World with X: `rows = [X]`, so `stop()` returns `work_budget` at row 0. The result is the part `{"route": "coordination", "scope": "S", "part": "coordination records", …}` and `coordination_records: {value 0, status lower_bound}`.
4. World without X: `rows = []`, the loop never runs, no such part appears, and the status is `exact`.

**Counterexample (b): scope, even with readable records present.**
1. C can read S1 and S2. Y is readable in S1. X is hidden in S2 and is committed before Y.
2. The budget has passed before the population, as in (a).
3. `rows` is ordered by commit position across scopes, so the halt happens at X and the part says `scope: "S2"`.
4. Without X the halt happens at Y and the part says `scope: "S1"`. Everything else is equal.
5. **Result:** the reader learns that a hidden coordination record exists in S2, committed before every readable one.

**Bounded repair:**
- Check `stop()` once before iterating `rows`. If it returns a reason, append the part with `scope: None` and `records: None` whether or not any rows exist, set the flags and return.
- Inside the loop, report `scope: None`, or check the stop only at rows that have passed `authz.readable` and the inactivity filter, and name that row's scope.
- What remains is a stop at a hidden row after the deadline passed in the loop. That changes only the execution status, which is T167's permitted resource outcome.
- **Test:** two worlds under the frozen clock of `test_R6_1_…`, one with no coordination record and one with only an embargoed one; then two scopes with the embargoed record first. Assert that `coverage.execution.skipped` and `coordination_records` are identical across the worlds.

### R7-2 — Low: an unordered window's trim can under-count what it trims

**Location:** search.py:1004–1007 reports `"candidates": len(ordered_keys) - CANDIDATE_CAP`. The cut at lines 1012–1015 then moves back to a group's end, so it can keep fewer than `CANDIDATE_CAP`.

**Counterexample:**
1. `CANDIDATE_CAP = 2`. The query names identifiers A, S and R, where R is S's rendering and keys sort A < (S, S) < (S, R).
2. The budget passes after `_identifiers`, so the window is unordered.
3. `ordered_keys = [A, S, R]`. The cut moves back from 2 to 1 because S and R share a group. One item is kept and two are trimmed, but the part says `candidates: 1`.
4. The same happens at 200 whenever the 200th and 201st keys share a group, for example a source and a matching rendering found in block 0.
5. This understates a known loss (F-46 item 3; D4 §10.5 coverage). The `candidate_cap` event and the `lower_bound` status are still correct.

**Repair:**
- Compute the count after the cut: `len(all keys) − len(kept)`.
- **Test:** an unordered window whose cap boundary falls inside a source-and-rendering group.

### R7-3 — Low (documentation and owner-question accuracy)

**Location:**
- the `_blocks` docstring (search.py:745–751);
- I-207 (README.md:577);
- `.dev/wip/oq16/draft.md` §9.

**Problems:**
1. **"A window over N items has about log2(N / 256) + 1 blocks"** holds only up to about 32,512 items. Past that, blocks are 20,000 items each and their number grows linearly. At N = 1,000,000 there are 56 blocks, while the formula gives about 13.
   - Replace it with: "about log2(N/256)+1 up to ~32,500 items, then one per 20,000".
   - Rare-term queries over a whole population are exactly the long windows this affects.
2. **I-207: "nothing keyed past the last key generation covered is released"** is false for an unordered window. There the clamp is skipped (`stopped_early and not unordered`, search.py:990), and identifier hits keyed anywhere after the cursor are released, up to the cap. The limit paragraph says this implicitly ("keeps what it found"). The general sentence should name the exception.
3. **Draft §9's stated-limits list** omits the R5-2 residue (undecided spans of a budget-stopped evaluation hold the window back) and R5-3 (incident rescan), which I-207 carries.
   - Its question paragraph does not mention that page continuations of the unordered window still run. Each re-runs the window, so a different stop yields `search_projection_changed`.
   - Its "nothing can be kept in key order" slightly overstates the case (see the R6-4 row).

**Repair:** correct the three texts. None changes behaviour.

### R7-4 — Low (tests and evidence)

1. `test_R6_1_…` checks one world only. It kills `c11a_r7_hidden_count`, but neither counterexample of R7-1 can fail it.
2. `test_R6_5_…` uses three ungrouped identifiers, so it never reaches the group back-off (R7-2).
3. **Block growth:**
   - The 256-item first block itself is pinned by no test. Every growth test patches `FIRST_BLOCK_ITEMS` to 1, so a mutant that changes the default to 1 or 20,000 would survive. The difference is cost only, so this is acceptable if stated.
   - `c11a_r6_blocks_not_growing` checks only that growth starts. A mutant that stops the doubling, `allowed` kept constant, would most likely survive too. Also cost only.
4. **R5-2, R5-3 and R5-5 remain untested,** as the round-six table states.
5. **No mutant log exists at `f12d96e` (or `3ef0bfc` or `789d083`).** The whole-suite run `wt11a_unix5.log` has not finished.

### Observation O-1 (not in the range; severity not assessed)

**Location:**
- `similarity.published_vectors` (similarity.py:154–173) yields a problem (`version`, `missing`, `processor_ineligible`) for every published A segment of a readable scope, whether or not that segment holds any chunk eligible for the reader.
- `execute` turns each into an `A segment` skipped part with the segment's scope (search.py:1100–1107).

**Possible leak:** if an A segment can hold only records hidden from the reader, for example records hidden by own-record entitlements or by session grants rather than by tags, then whether such a part is present depends on hidden content, as in R7-1.

**What I did not establish:** whether such segments occur. That depends on the embedding policy and on how segments are cut. It should go to the Astra pass and to D4 R6/RT5.

### Other checks (no defect found)

**Confidentiality of the changed lines:**
- `candidates` counts only `out.hits`, which are eligible.
- The `remaining()` counts cover only the eligible stream.
- `_identifiers` admits only targets in the eligible population or in the readable coordination population.
- The in-block coordination checkpoint counts `coordinated`, which holds only readable records.
- Timing-only differences (eligibility checkpoints every 256 spans counted over all spans; similarity per-segment checks) fall under T167's resource-outcome boundary. Each world there reports only its own status.

**Window logic at `f12d96e`:**
- **Budget stop:** `lowest`/`starts`/`frontier` keep at least block k−1 after a stop in block k > 0. Unordered implies the stop came in block 0.
- **Cap:** the in-loop cap followed by the trim never releases more than `CANDIDATE_CAP`.
- **Cursors:** the three `next_cursor` paths are consistent, and nulling the cursor for unordered windows leaves no window token. Page tokens rely on `fingerprint`, so a re-run that differs is refused (`search_projection_changed`), never served silently.

**Totals:** `_total` and `_unknown_so_far` treat the new `candidate_cap` part as a cap, never as `unknown`.

**Serialization:** every skipped part now carries `records`, `chunks` and `candidates` (search.py:1191–1194). No part is appended after that step.

## Recommendation

**NO-PASS for increment 11a within its stated scope.** This is not a PASS of record.

**What it rests on:** R7-1, a concrete static trace.
- Two worlds that differ only by a coordination record hidden from the reader, and that stop at the same point, show different coverage:
  - whether the `coordination records` part appears;
  - the `scope` it names;
  - `coordination_records.status`, `exact` against `lower_bound`.
- That contradicts F-46 item 2, D2 §7.2 item 3 and T167/T148, the same accepted text R6-1 rested on.
- It is the incomplete half of R6-1, not a new design question, and the repair is a few lines.

**Non-blocking findings:** R7-2 to R7-4 (Low), plus O-1 for the independent pass.

**What looks sound:** R6-2, R6-3 (cost bounded and stated, measurement left to the bench), R6-5 and R6-6. Once R7-3 is corrected, I-207's limit, routed as an owner question, is an acceptable stated limit under D-147.

**What I checked:**
- `_blocks`: growth, the item caps and group integrity.
- Every `budget_block` and `lowest` site, against `starts` and `frontier`.
- The in-loop cap under identifier hits.
- The clamp, the trim and the group back-off, including the unordered path.
- All `next_cursor` paths and continuation issuance in `_content`.
- Fingerprint refusal for page re-runs.
- `_total` and `_unknown_so_far`.
- Every skipped part and count on the search path, for hidden-content dependence: population, eligibility, coordination population, identifiers, blocks, E1/E2 parts, coordination checkpoints, BM25 statistics, similarity.
- All changed tests and all four changed or new mutants.

## Disclosures

- **Material findings:** blocking R7-1 (Medium); non-blocking R7-2, R7-3 and R7-4 (Low); observation O-1 (not assessed). I launched no agents or tools beyond the read-only shell commands in §1.
- **Realized results and null envelope:**
  - I produced only hash and Git observations and static traces. I reviewed the tails of `wt11a6_t2.log` (57 tests OK; the tail does not name the commit) and `wt11a_unix5.log` (in progress, no FAIL or ERROR lines), and found that no mutant logs exist for rounds after `m11a6`.
  - I ran nothing and prepared no gate evidence.
  - I establish nothing about:
    - suite or mutant outcomes at any commit;
    - latency, or the real per-block cost (the block counts and decode counts are derived from the code path, not measured);
    - how often first-block stops happen at the class caps;
    - retrieval quality;
    - concurrency.
  - I did not examine:
    - `index.py`'s `_evaluate` body, `_present_renderings` or `term_statistics` (unchanged since round six, whose traces I did not repeat);
    - `e2.py`, `lexical.py`, `analyzer.py`, `index_jobs.py`;
    - `coordination.py`, `rendering.py`;
    - `similarity.py` beyond `published_vectors` and its helpers;
    - `_exact_item`, `_page_texts`;
    - the daemon and MCP wiring;
    - D4 §9.4 (renderings), beyond how the code uses it.
- **Variants:**
  - I evaluated no variant by execution.
  - By reasoning only, I traced:
    - worlds with and without a hidden coordination record (one scope, two scopes, hidden record first or alone);
    - `CANDIDATE_CAP` at 1, 2 and 200; `FIRST_BLOCK_ITEMS` at 1 and 256;
    - windows of 10,000, 20,000, 32,512, 100,000 and 1,000,000 items;
    - ordered and unordered windows, with and without a group straddling the cap boundary;
    - rendering ID order R > S and R < S, for the R6-6 mutant;
    - the R6-2 test under the code and under its mutant.
  - Nothing was selected on results.
- **Recorded tensions against D1 and D2:**
  - I read D1 1.22 F-46, D2 1.11 §4–§7 (§7.2 item 3 and §7.4 especially), annex R5, T148 and T167, D4 §10 and §16, and core §9.5.
  - I grepped `workplans/active/` for "SERIOUS CHALLENGE" lines naming 11a, F-46, continuation or candidate; the hits concern earlier core revisions and context modes.
  - I did not read the D1 tension maps, the full owner-decision records or the standing SERIOUS CHALLENGE records, so I cannot exclude a tension recorded there.
  - I found none against F-46 item 2, D2 §7.2 item 3, T167 or D4 §16.
  - **What each finding relies on:**
    - R7-1: F-46 item 2, D2 §7.2 item 3, T167 and T148;
    - R7-2: F-46 item 3 and D4 §10.5;
    - the R6-3 disposition: D2 §7.1 and §12.
