# UPMS increment 16c: closure tests, part 5A (V-60, CM-1, CM-6, W-23, V-3, T55)

- Date: 24 December 2026. Author: Claude (Opus 5.6), as D4 implementer. Not reviewed; the author does not accept it.
- Method: SSDP 7.2.1. Base: export of commit 0721a6c.
- Case texts: evidence 1.89 and D4 0.85 with Amendments 1 to 6 (D-216).
- Only tests, the mutant list and `tests/README.md` changed. `src` and `tools` are identical to the base, compared by SHA-256.

## Result in short

| Case | State |
| --- | --- |
| V-60, C-13.2-11 | Passes |
| CM-1, CM-6, T17 (points 1, 2) | Pass. The texts disagree on `explain_access` (F-CT5A-03) |
| W-23 | Passes, **with a zh-Hans tag set by the owner's correction**. The real splitter alone does not give it (F-CT5A-02) |
| V-3 | **One test fails, and should.** The stored projection is an hour off across a clock change (F-CT5A-01). The rest passes |
| T55 | Passes. The named pair scores 0.8856 against 0.85 |

## What each case checks now

**V-60 with C-13.2-11** (`test_increment16c8c_db.AccountingCases`, three tests `test_V60_*`).
- The pinned tokenizer counts the parts of each MCP write. Content is held against the class limit and the requested limit, structure against its own limit (zero outside `search`), both together against the allowance, and the envelope against 1 to 256.
- Made to decide, one at a time: a structure larger than the content cap; a page of structure only; an allowance that holds either part but not both; an allowance of zero.
- Content exactly at its bound keeps its whole envelope.
- X15's writes before, during and after a redaction keep the same bounds. A revoked right writes only the error.

**CM-1, T17** (same class).
- `expand`, `get_evidence`, `get_history` and `deletion_status` state 4,000. A new test gives each more than that to show, with 50,000 tokens left: each page is cut at 4,000 and continues.
- Every call checks `detail`: the mapped layer if content was sent, null for an envelope alone and for operations outside the layer table (key offer, preview, acknowledgement, deletion status).

**CM-6** (`test_increment16c8b_db.RetrievalCases`).
- All mappings run with room, then again at a zero allowance, where the answer is the envelope alone with `detail: null`. A `search` page of structure only states `index`.

**W-23** (`test_increment16c8a_db.MixedQuery`).
- Records "部署", "deployment", "部署 deployment", and one more, "检查部署情况". Real splitter, real analyzer.
- Both orders: the compiled plan holds the analyses of both languages, nothing is skipped or cut, and there is no exact hit. With the alternative, both ways round, all are exact. Similarity is checked in its own group.

**V-3** (`test_increment16c8a_db.CaptureTime`).
- `observed_at` is null exactly when the precision is `unknown`. The October filter leaves the November and unknown records out.
- Events at the cutoff and one microsecond before it, with observed time now, 400 days ago, a year ahead, and unknown. Checked in the served overview and the stored projection, projected at once and late.
- `reference_overview.recent` now names D-216 instead of a proposal.

**T55** (`DerivedCustody.test_T55_*`).
- `db-choice`, then `database`, both decisions. The offer shows the first key before the second write. Then each key carries the cue for the other, and no conflict is reported. Criterion `label_embedding`, score 0.8856, threshold 0.85.

## What stays uncovered

- X15's cancelled right, loss of control and stalled pipe stay in their existing tests. Those need Unix sockets. I neither changed nor ran them.
- Timing with the larger answers of point 7 is not measured.
- W-23 covers one word pair. T55 covers the one named pair; it says nothing about the error rate of the threshold.
- V-3's clock change is tested for one zone, New York, in both directions.

## Findings

**F-CT5A-01. Product defect: "recent" is seven calendar days in the stored projection, not 168 hours (V-3).** `overview.py`, `_project_events`, uses SQL `interval '7 days'`, which PostgreSQL reckons in the session's time zone. I found no place where the product sets that zone. With the database in New York time, the projection at 4 November 2026 still holds all 5 events from before the cutoff; at 17 March 2027 all 5 events at the cutoff are missing. The served overview uses UTC and is right. Failing test, kept: `CaptureTime.test_V3_a_clock_change_in_the_database_zone_leaves_168_hours`. `interval '168 hours'` would probably repair it; not tried.

**F-CT5A-02. SERIOUS CHALLENGE to the text of W-23: the real splitter does not make "部署" a zh-Hans record.** Both Chinese scripts write this word alike, so the splitter gives `zh` with script `Hani`. D4 §9.1 then uses n-grams. The uncorrected record is not found exactly by "部署", neither alone nor with the alternative; the answer reports the span as `atom_not_representable`. In use, a short Chinese note of script-neutral characters is missed by an exact search for a two-character word. The answer says that a part was skipped. The owner should decide whether the case means a corrected tag, as tested, or whether D4 §§8.3 and 9.1 should treat such text differently.

**F-CT5A-03. SERIOUS CHALLENGE to point 2: `explain_access`.** Its answer travels inside the envelope, so it is always "the envelope alone", which must state null. CM-6 still demands `index` for it. The product always states the layer, also at a zero allowance. The tests demand the layer with room, and accept the layer or null at zero.

## Runs

TCP PostgreSQL, sandbox, nice 19. Logs in `.dev/logs/c5a`.

| Run | Result |
| --- | --- |
| Baseline of the touched classes, before edits | All passed |
| `test_increment16c8a_db`, final | 33 run: 2 failures (both parts of F-CT5A-01), 1 error, 5 skipped |
| `test_increment16c8b_db`, final | 84 run, passed, 16 skipped |
| `test_increment16c8c_db`, final | 31 run, passed (629 s) |
| `test_overview_replay_db`, final | 2 run, passed |
| `review_mutants.py --check-anchors` | 2255 definitions, 0 invalid |

- The error is `RetiredNamesMirror.test_S6_…`: the sandbox refuses its socket. The skips need Unix sockets or `rclone`. **To be run outside.** None of the changed tests needs a Unix socket.
- An earlier full run of `16c8a` failed W-23. Its test counts all records of its scope, and other tests of the class had added some. It now has a class of its own.

## Mutants

- New, `o5_`: 24. Six for V-60, four for the class limits, four for the layer, two for W-23, five for V-3, three for T55. All fail at an intended assertion.
- Older mutants that named the replaced tests now name the new ones. All nine were rerun and fail.
- Two older mutants were sharpened: `c16c8a_v3_exact_for_unknown` (it stopped on a database error, not an assertion) and `c16c8a_t55_decision_duplicate_conflict` (it now adds the conflict and keeps the cue).
- After the last edit of `Tap`, the new mutants of `16c8c` and eight older ones were run again. The other older mutants of that module were not. The W-23 mutants were run again in the new class.

## Required statements

- **Findings.** The three above. No agents were launched.
- **Realized results; null envelope.** Only test results on synthetic data, and one similarity score. No gate evidence. Examined: the cases above, on the touched modules. Not examined: the rest of the suite, everything that needs Unix sockets, the timing of large answers, the quality of the similarity threshold.
- **Variants.** No product or parameter variant was compared. Tests were changed after seeing results at least 13 times: W-23 three times (script expectation, a fourth record and the tag correction after a probe, own class); T55 twice (field name; the score was measured, then recorded); V-60 twice (assertion, longer text); V-3 once (missing fields read as absent); the test of the four lookups four times (longer text, same connection, name of the continuation, reads spread over tasks); the accounting of `Tap` once. The criterion was always the text of the case. The pair of T55, its threshold and all limits were left as given. No held-out data. The count is a lower bound; it covers this one task only.
- **Accepted D1/D2 authority.** The verdicts rest on D4 and evidence 1.89. D-205's one-span rule (D2) is used for W-23 as Amendment 6 cites it. Searched by keyword: closure and review records in `workplans/active`, the owner's readings and `history/SEMANTIC_EVOLUTION.md`. Not searched: GitHub, other branches, the archive. Found: Amendment 6 itself records that the rule loses mixed notes (known limit, point 4; asserter: the draft's author, ratified by the owner). For the splitter, `UPMS_Slice_1a_Core_Increment_2_Astra_Review.md`, item 2, "Chinese routing" (asserter: Codex Astra), says that `zh` with `Hani` cannot reach the specified analyzer. I did not trace its later status.

## Changed files

| File | SHA-256 |
| --- | --- |
| `tests/README.md` | `f7e8edea8b954c1c6c19eaa7657653e9627f4ae1cdc5411ac586f4ae0fe87511` |
| `tests/reference_overview.py` | `2eb0bfbf92643e26137bfb3270cb76ef3da32f737568dc097c17bc1e4111db17` |
| `tests/review_mutants.py` | `16b3539999991c2ac26ff06c85e3a8db38570cf755e6dd4e98031677d6b5cf7f` |
| `tests/test_increment16c8a_db.py` | `088932aa200ddea1cf3415708f4d5b1f76ce48adc9c380b6adbb543b9b9d3454` |
| `tests/test_increment16c8b_db.py` | `f8daf9d763ca7d8f0394c8f3670fcd41f525951299f8765165000d81d24e333c` |
| `tests/test_increment16c8c_db.py` | `54fba008c15e2d663d777c14f652c72310de2516a1860b401e16a14d6fd78021` |
