# UPMS Slice 1a-core Increment 11a Repairs Review, Round Thirteen (Claude, not independent)

*Recorded by the implementing session from the reviewer subagent's final report, unedited in substance. The reviewer was a fresh Claude (Opus 5.5) subagent with a read-only brief; it is the implementer's model family, so this review is **not independent** (AGENTS.md).*

**Recommendation: PASS for commit a86cd4a within its stated scope, with two Medium findings to fix or state before Astra round three.** The simpler proposal rule holds on every shrink, resume, cap and page trajectory I traced. No window serves proposals twice, and no window proposes an exact item (by member or identifier route) of any window. The `w` replay that the commit offers as R12-2's repair does not work in real time, and I-204 overstates it (R13-1, Medium). Non-budget failures of the query vector are neither replayed nor stated as unserved (R13-2, Medium, pre-existing). Neither releases wrong content: each ends in a refusal or an inaccurate similarity label. Acceptance of 11a as a whole stays blocked by owner items that are already routed: F-I11AR2-03 / SC-R10-A / R10-3 (orientation size, unratified `plan_ref`, OQ17 §2–3), and the F-I11AR2-05 terminal case against core §9.5 (OQ17 §4). SC-R10-B (OQ17 §5) does not block by itself; it decides whether R13-1's uncapped page inference is acceptable.

- **Reviewer:** Claude (Opus 5.5). This is the implementer's model family, so the review is **not independent** (AGENTS.md).
- **Method:** SSDP 7.2.1, read-only. Code reading and git inspection only: no tests, mutants or Python probes, and nothing written to the repository.
- **Subject:** `.dev/wt11a`, HEAD `a86cd4a877449252963a68a68ed0fe62b4a4800e`. I reviewed `git diff acce18d a86cd4a` as a whole and `git diff 56dbb5a a86cd4a` in full.

## SERIOUS CHALLENGES

None new. SC-R10-A and SC-R10-B are routed in OQ17. OQ17 §5 and §7 still describe the withdrawn cache and proposals-only window; this staleness is known and not counted here.

## Verification of the simplified rule (no finding)

**Where proposals can be served.** A window serves proposals only when `later` is False (`search.py:863`):
- the first window (`c` None, `b` None), and its own pages;
- a window at `c` None with `b` and `q`.

**`q` is issued only at the first cursor.** It is issued only by `issue()`'s next-window branch with `extra["c"] is None` (`:1846`). Only the shrink branch issues a next window at `c` None, because the cap and resume branches need `next_cursor` not None.

**A shrinking window releases nothing and serves no proposals.**
- A shrink needs `first == 0`, which forces `budget_block == 0`, with `frontier = None`. So `out.hits` is emptied (`:1110ff`), and identifier hits go too.
- A shrink needs a budget stop, so `clock() >= deadline`. `_query_vector` then returns `work_budget` at `left <= 0` (`:670`), or `model_unbound` / `internal_tokens` before that.
- Its `proposals_owed` therefore holds whenever a model is bound. The `q` window has no earlier release to collide with.

**The `q` window cannot propose an exact item.**
- `_identifiers` runs at `after` None, so every identifier target enters `keys` (`found`), and `locator.revision in keys` excludes it even after clamping.
- Member matches of later windows are confirmed by `_exact_elsewhere` whenever the window is capped or stopped.

**Twice-served is impossible.**
- `proposals_owed` requires `not out.proposals`.
- A window that served proposals had no exact-route budget stop, so it is complete or capped, and its successor has `c` set and is `later`.
- Chains: shrink→shrink keeps `q`; shrink→resume/cap gives `x` (`unserved_next = unserved_in or proposals_owed`, `:1845`). A `q` window that served gives no mark, so later windows report `first_window_only`.
- Pages copy `q`, `x` and `v`/`w` from the outcome (`:1839`), and the fingerprint binds `owed` and `unserved`.

**Termination.** Each shrink strictly lowers the first block (half the groups of `blocks[0]` total fewer than `allowed` items), and each resume or cap moves the cursor. `q` and `x` never affect progress.

**Tokens.**
- Fields `q`, `x`, `v`, `w` are validated to be 1, `v`∧`w` is refused, and `b ≥ 1`.
- `q`∧`x` is not refused, but no path issues both (`at_first` decides between them) and tokens are authenticated.
- Replaying a token re-fetches the same window.

## Findings

### R13-1: Medium, not blocking. The `w` replay does not make a served window's pages reproducible in real time; it only lets the page's inference run up to 1 s past the cap

- **Owner:** D4 (with SC-R10-B).
- **Code:** `search.py:1182–1183` (`query(None)`); `:1215–1221` (`rows()` checks the same `deadline` for every scope); fingerprint `:1600`.
- **README:** I-204 (`src/upms/README.md:574`): "so paging reproduces the window unless that recomputation fails".
- **Test:** `tests/test_increment11a_db.py:1334–1353`.

**Trajectory** (recall, cap 1.0 s):
1. W1 page 1: exact routes 0.7 s, inference 0.2 s (served within the 0.3 s left), A scan before the deadline. Proposals P ≠ [].
2. Page 2 (`w`): the exact routes re-run in 0.75 s. The inference runs under the 1 s foreground limit only and takes 0.3 s, ending at 1.05 s.
3. The vector is computed, but `rows()` finds `budget_only()` set for every scope. Proposals become [] and the events gain `work_budget`.
4. The fingerprint differs, so the page is refused with `search_projection_changed`.

**Why `w` buys nothing.** Without `w` (mode None, cap-limited) the inference would be cut at 0.25 s, with the same refusal. In general a replay reproduces a served window exactly when its exact routes plus inference again finish before the deadline, and that condition is the same in both modes. `w` only adds up to `FOREGROUND_SECONDS` of uncapped engine time per page call (5× orientation's 0.2 s cap).

**Why the test passes.** Its stub cuts the inference only when `remaining is not None`. Under `remaining=None` it returns without advancing the fake clock, so the scan always passes. A real model that is slow enough to be cut under the cap is just as slow under the foreground limit. The test, and `c11a_r13_served_not_replayed`, check which argument is passed, not whether the window is reproduced. R12-2 (trajectory A, a page after any delay) is therefore unrepaired in effect.

**Bounded repair:**
- Either withdraw `w` and state the residual in I-204: a page of a served window reproduces only when its exact routes plus inference fit the cap again.
- Or make the replay independent of time: run a `w` page's inference **and** its A scan outside the deadline, bounded by the foreground limit and a stated scan bound, as a reading under SC-R10-B. Optionally avoid the inference by keeping the window's query vector sealed with the plan (D4 §10.9 permits `(text, version)` caches; sealing answers core §14.2's plaintext rule).
- Fix the stub so the fake clock advances by the inference's duration whatever `remaining` is.

### R13-2: Medium, not blocking. Non-budget failures of the query vector are neither replayed on pages nor stated as unserved by later windows

- **Owner:** D4.
- **Code:** `search.py:674–676`, `:1186–1188` (`vector_mode` None unless cut or served), `:1313–1315` (owed only for `work_budget`), `:1845–1846`; `embedding.py:195`; `resources.py:150–155`; `daemon.py:491–494`.
- **README:** "Candidate windows" row (`README.md:561`): "a later window of a search whose proposals were never served says so".

**Trajectory** (recall, 250 matches, page size 20):
1. A `capture_turn` is in flight on another connection while W1 runs.
2. `processing.enter("ordinary")` raises `capture_priority`. `remaining() > CUT_SLACK`, so `_query_vector` returns `(None, "capture_priority", count)`.
3. W1 reports similarity `unevaluated: capture_priority`, with `vector_mode` None and `proposals_owed` False.
4. Page 2's token carries neither `v` nor `w`, so the rebuild recomputes the vector under the cap. The capture has finished, the vector is served and proposals are non-empty, so the fingerprint differs and the page is refused.
5. A restart faces the same race.
6. W2 (`c` set, no `x`) reports `first_window_only`, although no window served proposals.

The same holds for `worker_saturated` (a concurrent search's inference, or a terminated inference thread still holding the lane), `embedding_inference` errors, `embedding_timeout` at the 2 s classes, and a shrunk W1 with `model_unbound` or `internal_tokens`, where W2 at `c` None reports `first_window_only`.

This predates the commit (pages always recomputed), but the commit's `v`/`w` design and the README row claim generality that the code does not have.

**Bounded repair:**
- Carry the window's non-served vector outcome in page tokens (a reason code from a closed set) and replay it without inference.
- Set `x`, or `x` with the reason, for later windows whenever the proposal window served none because similarity was not evaluated, whatever the cause.
- Correct the row.

### R13-3: Low, not blocking. Internal-token and timeout-classification residues (R11-4 / R12-4)

- **Code:** `search.py:665–676`; `embedding.py:195, 213–218`; I-204.

**Internal tokens.** `count` is reported for inferences that never ran: `capture_priority` and `worker_saturated` (raised before the thread starts) and a `disk.require()` refusal. This contradicts I-204's "reported only for an inference that ran".

**Classification.** The `CUT_SLACK` mapping turns *any* `UpmsError` within 5 ms of the deadline into `work_budget`, not only timeouts as I-204 says. At orientation and recall the wait limit is always `remaining` (< 1 s after any exact work), so every timeout ends at the deadline. A hung model is therefore always reported as the cap's stop, and `embedding_timeout` cannot occur at those classes. The README does not say so.

**Per-page T.** Page 1 of a cut window reports T = count, while its `v` pages report 0 (unstated).

**Repair:** report 0 when the inference was refused before it ran; restrict the mapping to `embedding_timeout`; state both consequences under SC-R10-B.

### R13-4: Low, not blocking. A `q` window can state absence while its total is `unknown`

- **Code:** `search.py:1827` (`absent` ignores `carried_unknown`), `:1875` (the shrink token's `u = _unknown_so_far(outcome)`), `_total` `:1804–1809`.
- **Trajectory:**
  1. W1 has a transient non-cap part (a coordination `payload_unavailable`) and a budget stop in block 0, and shrinks with `u = True`.
  2. W2 (`c` None, `b`, `q`) evaluates everything, is complete, has no events and evaluated similarity.
  3. W2 states absence with total `0 unknown`.
- **Assessment:** not a false absence, since W2 itself evaluated the whole population, but the projection is contradictory. The `q` window was introduced in this chain; before it, a shrunk W2 was `later` and never stated absence.
- **Repair:** a shrink token should carry `outcome.carried_unknown`, not the shrinking window's own parts: it released nothing, and the next window re-evaluates the same items.

### R13-5: Low, not blocking. Test and mutant coverage

**`x` beyond the second window.** `test_R12_1_past_…` walks exactly two windows (W2 finishes the stream and fits one page), so `x` is never tested past W2. The mutant `unserved_next = outcome.proposals_owed` would survive, and so would dropping `"x": outcome.unserved_in` from page marks, since no `x` window is paged.

**The `q` window.** It is never exercised with an A tier built. AstraTwoWindows' `five()` builds none, and its check `status != "first_window_only"` cannot tell a served window from an unevaluated one.

**Untested paths:** R13-1 is undetectable by the current stub; R13-2 (paging after a non-budget failure) has no test; `CUT_SLACK` is untested (stated); fixed-work stops in the coordination population and identifiers remain untested (stated).

**Recorded results.** None are recorded at a86cd4a: no module log, and the `c11a_r13_*` mutants have not been run. `tests/review_mutants_result_increment_11a_r12.md` is the 56dbb5a run (20/20).

Apart from R13-1 and R13-4, the other repairs have discriminating tests or mutants: `c11a_r10_no_final_check`, `c11a_r10_key_silent`, `c11a_r11_*`, `c11a_r10_no_shrink` / `_shrink_not_carried`, `c11a_r12_cut_not_replayed`, `c11a_r13_unserved_silent`, `c11a_r13_owed_past_first_cursor`, and the re-anchored `c11a_r3_*`.

## Disposition table

| Finding | Disposition at a86cd4a |
|---|---|
| F-I11AR2-01 | Repaired. I re-traced trailing and interleaved hidden rows with the final `else` check and the keyless part after the scan: same-stop worlds agree. |
| F-I11AR2-02 | Repaired: one aggregated part, `lower_bound`, no absence. |
| F-I11AR2-03 | Open, owner (SC-R10-A, OQ17 §2–3). Blocks orientation acceptance. |
| F-I11AR2-04 | Mechanism repaired (inference after the exact routes, within what they leave). Residues R13-1, R13-3; SC-R10-B. |
| F-I11AR2-05 | Implemented (halving, `before_first`, carried `b`; chains terminate). The terminal case is an owner item (OQ17 §4) and blocks acceptance. |
| R10-1 | Repaired. |
| R10-2 | Repaired as specified; the residues are stated. |
| R10-3 | Open, owner. |
| R10-4 | Repaired for budget cuts (`q` at the first cursor). Non-budget causes: R13-2. |
| R10-5 | Repaired. |
| R10-6 | Partly. The `CUT_SLACK` mapping is untested (stated); see R13-5. |
| R10-7 | Partly. The per-build cap is stated under SC-R10-B; page recompute: R13-1. |
| R11-1 | Closed by withdrawal: no window past the first cursor serves proposals, and the `q` window has no earlier release. |
| R11-2 | Withdrawn by design. The loss is disclosed: W1 `unevaluated: work_budget`, later windows `first_window_cut`. Starvation at orientation stays under SC-R10-B. |
| R11-3 | Cut direction repaired (`v`). Served direction: R13-1. Failure direction: R13-2. |
| R11-4 | Partly (`left <= 0` reports 0). Residues: R13-3. |
| R11-5 | The rows are corrected; new inaccuracies in I-204 and the Candidate-windows row (R13-1 to R13-3). The OQ17 §5/§7 staleness is known. |
| R11-6 | Partly; see R13-5. |
| R12-1 | Closed by withdrawal, for member and identifier routes alike. The identifier-only test kills the mutant through the status assertion. |
| R12-2 | Not repaired in effect (R13-1). |
| R12-3 | Closed by withdrawal (`_VECTORS` removed; nothing left over). |
| R12-4 | Partly. Cache-hit T is gone; classification breadth and pre-inference T remain (R13-3). |
| R12-5 | Falls away (no proposals-only window). |
| R12-6 | Partly; see R13-5. |

## Evidence limits

- **Method:** code reading only. No database suite, mutants or Python probes; every trajectory comes from tracing code paths.
- **Latency and concurrency:** inference latency and capture-concurrency frequency were not measured, so how often R13-1 and R13-2 occur is unknown.
- **Not reviewed:** `index.Snapshot`, E2 and `jobs.evaluate` internals, `similarity.best` / `published_vectors`, `tokens.py`. I assumed tokens are authenticated (D4 §10.9) and the model is deterministic.
- **Authority read in part:** D4 0.51 §10.1–§10.10 and §16 in full; D2 1.11 §2, §7.4 and §12; annex 6.28 rows T148 and T167; core 6.29 and D1 F-46 by reference to prior rounds' citations only.

## Commit bound and files read (SHA-256)

Commit: `a86cd4a877449252963a68a68ed0fe62b4a4800e`. Chain: 649e6b9, 49f9d51, 56dbb5a; base `acce18d`.

Repository root:

| File | SHA-256 |
|---|---|
| AGENTS.md | 11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744 |
| workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_Astra_Review.md | ff06b9a0b2890908ac997d619220325d3a2de5a00d545f3eb3326cd0c044d4fc |
| workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_10_Claude_Review.md | 070857940604d07ff78fea79694d6f8a340c57b22c4df2d13a011ad62667df18 |
| workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_11_Claude_Review.md | 5024f1bb65982f5e26f64dc16b33977d8f23424e16601dd286a31175a7037ea1 |
| workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_12_Claude_Review.md | 4910b338060f300c86a1fabe1488817f7828b5f6d86cb424b80eb97a48673a42 |
| workplans/active/UPMS_Owner_Questions_17_2026-11-28.md | 4c23be6cbbe9554a2f67f82f36d47c6d5dc75c7500fa7f60bad4bded90278809 |
| workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md | f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8 |
| workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md | 3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f |
| workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md | d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b |
| workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md | be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda |
| workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md | 6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26 |

Worktree `.dev/wt11a` at a86cd4a:

| File | SHA-256 |
|---|---|
| src/upms/search.py | 186173a1acb8e31d7bc61167a57e5a86dffc3f49b12654b907a4785fe38106ed |
| src/upms/embedding.py | 69cdc7df5726d8e757ba7657db958f78a41ee8cde71983613e6413dfe9167e2c |
| src/upms/delivery.py | b9a8855c2cf7c822ae2c369ce5c08f50ee12a9a2547d14ff2a60ad4ab4625b84 |
| src/upms/resources.py (`enter`) | 64c075f4814f9bd064b256d768f54b093ffb045bb3a513d863b6571031cedae5 |
| src/upms/README.md | c842ecec7d7c9bfb8b24a7f9a70c820b2fff07883482b6ba575a6ebdc4e23e48 |
| tests/README.md | 79909223b1c629a496c9d55d12eacee222ab927cf237cd11a06f6512da7857cc |
| tests/test_increment11a_db.py | 4d7a4bafe8ce8048c231493af07db5acf44af29d1c2b8c104d57ade1ca37c412 |
| tests/test_increment11a.py | 968aaaf2189ae2bcdb04887cbc92d379fea498600a6cbb4118b82d7745270837 |
| tests/review_mutants.py | 1173545c1b3dee1b0272a04b4c1608674f0279fb859cfea5767226822e995452 |
| tests/review_mutants_result_increment_11a_r12.md | 7fec126167d03b89188a7c92a12ad5c18f697948587dca1e62c18228a61b6ee1 |

Also read: `src/upms/daemon.py:485–497` (the capture lane).

## Required disclosures

**Material findings.** R13-1 (Medium): the `w` page replay is ineffective in real time; a served window's pages reproduce only when exact routes plus inference fit the cap again; `w` adds up to 1 s of uncapped engine time per page, and I-204 and the R12-2 test overstate it. R13-2 (Medium): non-budget vector failures (`capture_priority`, `worker_saturated`, model errors, timeouts at the 2 s classes) leave pages recomputing, so a recovered model refuses the walk, and later windows report `first_window_only` with nothing served. R13-3 to R13-5 (Low): token and timeout accounting; absence beside an `unknown` total in a `q` window; test and mutant gaps, with no results at a86cd4a. The simplified proposal rule: no counterexample found. No agents were launched; read-only shell commands only (git, grep, sed, awk, sha256sum).

**Realized results and gate evidence.** None produced or run; no gate evidence prepared. One recorded result reviewed, `tests/review_mutants_result_increment_11a_r12.md` (56dbb5a, 20/20 killed). Examined: the code paths of the proposal rule, the token fields and their validation, query-vector timing, the coordination scan, halving, re-issue and recovery, absence, termination, and the tests, mutants and README readings named above. Not examined: executed outcomes at a86cd4a, latency, concurrency in practice, database integration, E2/Snapshot/similarity internals, `tokens.py`, and the full T148/T167 realization.

**Variants.** No; the count is 0. Several hypothetical trajectories traced by code reading only (shrink, resume and cap chains; cut, served and failed vectors on pages; capture concurrency; the `q` window with an unknown carried in); none selected over data. No data, held-out or otherwise, was used, and there is no lineage beyond this review.
