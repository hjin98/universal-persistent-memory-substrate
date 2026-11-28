# UPMS Slice 1a-core Increment 11a Repairs Review, Round Eleven (Claude, not independent)

*Recorded by the implementing session from the reviewer subagent's final report, unedited in substance. The reviewer was a fresh Claude (Opus 5.5) subagent with a read-only brief; it is the implementer's model family, so this review is **not independent** (AGENTS.md).*

**Recommendation: NO-PASS for commit 49f9d51 within its stated scope.** The R10-4 repair introduces a new High defect (R11-1): an owed proposal window after the first cursor can serve exact items of earlier windows as similarity-only proposals. The other repairs hold for the mechanisms they name: R10-1 (exact routes first), R10-2 (no halving before the first block) and R10-5 (aggregated `key_unavailable`). Their residues are R11-2 to R11-6.

- **Reviewer:** Claude (Opus 5.5). This is the implementer's model family, so the review is **not independent** (AGENTS.md).
- **Method:** SSDP 7.2.1, read-only. I read code and inspected git. No tests, mutants or probes were run, and nothing was written to the repository.
- **Subject:** worktree `.dev/wt11a`, branch `upms-increment-11a`.
  - HEAD `49f9d51b004e2363a13424edb4a437be24c8c59a`, parent `649e6b9d7a9c1063e2a67f4b187ee09542481d7a`, base `acce18d1ae2b0a236667adc28ffc1cf5a458f949`.
  - Only `.claude/` and `.mcp.json` are untracked.
  - Reviewed: `git diff acce18d 49f9d51` as a whole, and `git diff 649e6b9 49f9d51` in full.

**Owner-ruling items and whether I consider them blocking:**
- **SC-R10-A / F-I11AR2-03 / R10-3** (orientation size; unratified `plan_ref`; optional `query_text`): blocking for acceptance of the orientation class, not for this commit's implementation. They need a D4/D2 ruling.
- **SC-R10-B** (does the engine cap cover inference?): not blocking by itself. It decides whether R11-2 is a defect or an accepted consequence.
- **F-I11AR2-05 terminal outcome** (D3 owner question): blocking for acceptance, because it still violates core §9.5 ("explicit partial coverage and a continuation token") without ratification, as Astra ruled. It is not an implementation defect of this commit.

## SERIOUS CHALLENGES

No new ones. SC-R10-A and SC-R10-B are now named in README I-212 and I-204. However, no owner-question or challenge record in `workplans/active/` routes them: a grep finds them only in the round-ten review and `src/upms/README.md`. See R11-5.

## Findings

### R11-1: High, blocking. An owed proposal window after a cursor proposes exact items of earlier windows as "similarity proposal … not an exact match"

- **Owner:** D4 (D4 §10.3 item 5; reading R-17; T141).
- **Locations:** `src/upms/search.py:849` (`later` false for an owed window), `:1165` (vector computed), `:1250–1258` (`_overlapping` / `keys` only know this window's candidates), `:1263–1265` (`_exact_elsewhere` runs only `if out.capped or stopped_early`), and `:1798–1810` (`issue` adds `q`).

**Why the old invariant breaks.** Before R10-4, proposals were served only in the first window (cursor `None`). There, every exact candidate is in `out.hits`/`keys`, or else, when generation was cut, it is checked by `_exact_elsewhere` over `full`. An owed window with `after is not None` breaks that invariant:
- `keys` and `out.hits` contain only candidates keyed after the cursor. Identifiers are clamped with `key > after`, and blocks hold only items after it.
- Similarity still ranks every eligible chunk of the whole population: `snapshot.spans` is restored to `full` in the `finally` block.

**Trajectory** (recall class, A tier built):
1. W1 is budget-stopped in block k > 0. It releases its hits up to the frontier and sets `resume`.
2. The deadline has passed, so `_query_vector` returns `work_budget` (`:666`). `proposals_owed` is True (`:1284`).
3. The resume token carries `c = frontier` and `q = 1`. `same` is false at `:1806`, so `outcome.proposals_owed` is used.
4. W2 has `after = frontier` and `proposals_owed = True`, so `later = False`. W2 evaluates the rest of the stream and is the chain's last window: not capped, not stopped.
5. The vector is computed, and `similarity.best` returns the top 50 chunks over the full population. These are dominated by W1's released exact items, which contain the query words.
6. For each such chunk:
   - `_overlapping(out.hits, …)` is `None`, since they are not W2 hits.
   - `locator.revision in keys` is False.
   - They therefore go to `unconfirmed`.
   - `_exact_elsewhere` is skipped because neither `capped` nor `stopped_early` holds.
   - They are appended as `Proposal`s.
7. Result: the same record is an exact item in W1 and a similarity-only proposal in W2. The rendering states "not an exact match", which is false. This violates D4 §10.3 item 5 ("an item matched by any exact route is in exact") and the R-17 rule ("an exact candidate cut from this window, never a proposal").

This is the ordinary end of every budget-resumed chain, so it is not a corner case. When W2 is itself capped or stopped, `_exact_elsewhere` runs over `full` and withholds these items correctly. The shrink-owed window (cursor `None`, `b` set) is safe, because nothing was released before it.

**Tests:**
- The R10-4 test (`AstraTwoWindows.test_F_I11AR2_05_a_stop_in_the_first_group_…`) owes proposals only to a window at the same cursor (`None`).
- As far as I can tell, its tenant has no A tier built: `five()` calls only `self.build()`, while other tests call `build(tier="A")` explicitly.
- It asserts only `status != "first_window_only"`. Neither test nor mutant can detect this.

**Bounded repair:**
- In a window with `after is not None`, run `_exact_elsewhere` whenever proposals are being served. Equivalently, change the gate to `out.capped or stopped_early or after is not None`.
- Or exclude any locator whose revision (or rendering source) the exact plan matches with a key ≤ `after`.
- Add a DB test:
  - A tier built.
  - W1 budget-resumed with released hits.
  - Owed W2 as the final window.
  - Assert that no W1 exact revision appears in W2's `groups.similarity_only`, and that every walked revision is either exact or a proposal, never both.

### R11-2: Medium, not blocking (depends on SC-R10-B). Owed proposals are dropped when no next window exists, and at the class caps the similarity route can be starved systematically

- **Owner:** D4 with D2 (§7.3, §7.4).
- **Locations:** `search.py:1163–1178`, `:1284–1286`, `_content` `page()` `:1813–1846` (no branch issues a token for `proposals_owed` alone), and `_total` `:1772–1777`. README I-204 and I-207.

**Trajectory** (one window, or the last window of a chain):
1. The exact routes complete within the cap and leave less time than the inference needs. Example: orientation, 0.15 s of exact work, inference ≥ 0.05 s.
2. `request_vector` times out at `remaining`, and `_query_vector` maps this to `work_budget`. Events become `["work_budget"]`, `proposals_owed = True` and `complete = False`.
3. `page()` has no further pages, no `capped`/`resume`/`shrink`, so `extra = None` and there is no continuation.
4. The answer is `budget_limited`, with total `lower_bound` although every exact item was found. Similarity is `unevaluated: work_budget`, there is no next call, and absence can never be stated, since it requires similarity `evaluated`.
5. A repeated request reproduces the same timing.

At orientation (0.2 s), every search whose exact work plus inference exceeds 0.2 s never evaluates similarity and never states absence. This replaces R10-1's starvation of the exact route with starvation of the similarity route. That is the correct priority, but the outcome is undisclosed.

**What the README claims.** I-207 says a window whose proposals the budget stopped "passes them on: the next window (token `q`) is the proposal window". That holds only when a next window exists. I-204 says the total is `lower_bound` "when … the work budget stopped exact counting", but `_total` makes it `lower_bound` for any `work_budget` event, including a similarity-only cut. D4 §16's literal "work budget … the total is a lower bound" supports the code, not the gloss. The F-04 test dropped its `lower_bound` assertion.

**Bounded repair:**
- Either issue a proposals-only continuation when `proposals_owed` holds and no other token exists (a `q` token at the window's last key, served with `_exact_elsewhere` per R11-1), or state the loss as a limit under SC-R10-B.
- Correct I-204 and I-207.
- Measure inference latency against the orientation and recall caps.

### R11-3: Medium, not blocking. Page continuations re-run the inference after the exact routes, so a timing flip refuses the walk

- **Owner:** D4.
- **Locations:** `search.py:849` (a page continuation of W1 has cursor `None` and no `b`/`q`, so `later = False`), `:1165`; `search()` fingerprint `:1569–1575`.

**Trajectory:**
1. W1 page 1: the exact routes take 0.9 s of recall's 1.0 s and the inference is cut. Proposals are `[]` and events include `work_budget`.
2. Page 2 (token without `q`, since `owed_in` is False for W1) re-runs the exact routes, this time in 0.85 s, and the inference now succeeds. Proposals are non-empty, so the fingerprint differs and the call is refused with `search_projection_changed`.
3. The reverse flip also refuses.

Each of a 200-candidate window's ten pages is a fresh draw near the boundary. The walk can then become practically unfinishable, with restart as the only recovery, and the restart faces the same boundary.

Before acce18d the inference had its own allowance. At 649e6b9 its success depended only on inference latency. Now it depends on exact elapsed plus inference latency. R10-7 flagged the same class of problem, and it is not repaired.

**Bounded repair:** carry in page tokens whether the window's vector was cut. When it was, page re-runs skip the inference and reproduce the same `work_budget` part and event. Optionally, cache the query vector by `(text, version)`, as D4 §10.9 permits.

### R11-4: Low, not blocking. Deadline and T accounting residues

- **Owner:** D2/D4 (§7.4, D4 §10.6).
- **Locations:** `search.py:1556–1566`, `:660–670`, `:1166`; `delivery.py:235–276` (`MAX_REASSEMBLY = 4`); `embedding.py:215`.

**Residues:**
- **Reassembly.** "Each build … runs under the whole cap" (I-204), and each build re-runs the inference. A reassembled search can therefore spend up to 4 × the engine cap and run up to 4 inferences. This is against D2 §7.4: "Every search runs under hard caps on measured elapsed engine time and on internal tokens". `internal_tokens` reports a single build's count. The README states the per-build reading but does not mark it as an unratified reading of §7.4.
- **T reported without inference.** `_query_vector` returns `count` as `used` when `left <= 0` (`:666`), so `budget.internal_tokens` reports T for an inference that never ran. In an owed chain, T is reported once per attempting window.
- **Timeout classification.** A timeout is classified `work_budget` only if `remaining() <= 0` after `done.wait(limit)`. If the wait returns marginally before the monotonic deadline, a remaining-limited timeout is reported as `embedding_timeout`, and proposals are then not owed.
- **Open transaction.** The inference now runs while `execute`'s `read_snapshot` transaction is open, holding a connection for up to 1 s.

**Bounded repair:**
- Reuse the first build's vector across reassembly (D4 §10.9 cache), and either carry elapsed time across builds or record the per-build reading as an owner question under SC-R10-B.
- Report 0 internal tokens when no inference ran.
- Map a timeout to `work_budget` whenever `limit < FOREGROUND_SECONDS`.

### R11-5: Low, not blocking. README rows contradict the code, and the challenges are not routed

- **Owner:** D4 documentation; AGENTS.md routing.
- **Location:** `src/upms/README.md:559` ("Execution" row), which says "The query embedding is request-local and runs before candidates are read". It now runs after the exact routes and BM25.
- **Location:** `:561` ("Candidate windows" row), which has two problems:
  - It says "Similarity proposals are served with the first window only". That is false since R10-4.
  - It says "blocks of about 2,000 spans". That is stale: the blocks are 256 doubling to 20,000.
- **I-204 and I-207:** see R11-2.
- **Routing:** SC-R10-A and SC-R10-B appear only in the README. AGENTS.md requires routing them to the owning domain. They should be filed as an owner-question or challenge record.
- **Bounded repair:** correct the rows and file the record.

### R11-6: Low, not blocking. Test and mutant coverage of the new paths

**Owed proposals (R10-4):**
- No test serves owed proposals with an A tier built.
- No test checks that they are served exactly once, or that they exclude earlier exact items (R11-1).
- No test pages an owed window. If the `same` branch at `:1806` were replaced by `outcome.proposals_owed`, page 2 of a served owed W2 would lose `q`, giving `later = True` and an `owed` fingerprint mismatch, which is refused. No test would catch this.
- Dropping `not out.proposals` at `:1284` would serve proposals twice when W1 served some and has a similarity `work_budget` part. No test or mutant covers this.

**Aggregation (R10-5):** tested with one keyless record only, so one-part-per-record and one aggregated part are not distinguished.

**Fixed-work stop (R10-2):** the test charges time only in `_population`. It does not cover a stop in `_coordination_population` or `_identifiers`, and has no later-window (cursor-set) case.

**Unchanged from R10-6:**
- The tokens-unique assertion is still vacuous (it now sits beside a meaningful first-block spy).
- The `b` page-token path and the `UpmsError` → `work_budget` mapping remain untested, as the tests README states.

**Recorded results:**
- At 49f9d51: none. Logs `i11r_r11*` were being written by another run during this review, and I did not rely on them.
- At 649e6b9: 11 of 13 mutants killed (one incidental, one survivor), with 178 module tests OK (`.dev/logs/i11r_r10_mod.log`, tail read).

## Disposition table

| Finding | Disposition at 49f9d51 |
|---|---|
| F-I11AR2-01 hidden-row checkpoint | **Repaired.** The R10-5 change appends the `key_unavailable` part after the scan and counts only readable rows, so same-stop worlds still agree. `c11a_r10_no_final_check` is still apt. |
| F-I11AR2-02 unreadable key | **Repaired.** It is one aggregated part with a count of readable records, `records_complete = False` (so the count is `lower_bound`), total `unknown`, and no absence. `load_key` returns `None` alike for an absent and an unreadable key, so the count discloses nothing hidden. |
| F-I11AR2-03 response size and recovery | **Open, owner ruling** (SC-R10-A, now named; `plan_ref` and optional `query_text` unratified). Unchanged in code. Blocking for orientation acceptance. |
| F-I11AR2-04 query embedding deadline | **Repaired for the stated mechanism.** Inference runs inside the cap and after the exact routes. Residues: R11-2, R11-3, R11-4. The upstream reading is SC-R10-B. |
| F-I11AR2-05 first-block continuation | **Implementation as the round-ten reviewer suggested; contract exception remains** (owner/D3). Terminal at once on a fixed-work stop, including in later windows; the chain ends. Blocking for acceptance until ratified. |
| R10-1 zero-budget exact route | **Repaired.** The exact routes get the whole cap, and the F-04 test asserts the record is found (orientation slow/cut, recall cut). A regression would be caught: the target assertion discriminates, and `c11a_r11_inference_unbounded_in_execute` fails at `0 < None`. |
| R10-2 halving with fixed-cost stops | **Repaired as specified** (`before_first`; I-207 states the fixed-work, segment-decode and empty-stream residues). `c11a_r11_halve_before_first` is discriminated by the new test. The per-block segment-decode residue is stated, not fixed. |
| R10-3 unratified interface | **Open, owner.** I-212 now mentions `min_position` (R10-7 precision fixed). |
| R10-4 no proposals in shrink chains | **Mechanism repaired; introduces R11-1 (High).** Residue: R11-2. Mutants `c11a_r11_owed_ignored`/`_owed_not_carried` are discriminated only by the status inequality. |
| R10-5 key_unavailable accounting | **Repaired** (aggregated, counted, lower bound). Still not in `unavailable_coordination_records`, which is acceptable. Weak test (R11-6). |
| R10-6 test weaknesses | **Partly repaired** (F-04 asserts found; first-block spy; `Blocks` unit test; 649e6b9 results recorded). Remaining gaps listed in R11-6. |
| R10-7 deadline boundaries | **Changed, not closed.** Each build now gets a whole cap and the deadline starts in `execute`. Page re-runs still recompute the inference (R11-3), and reassembly multiplies the cap (R11-4). |

## Evidence limits

- **Method:** code reading only. No database tests, mutants or substituted-storage probes were run, because the brief forbade the database suite and another run was using the worktree. R11-1 to R11-3 are derived by tracing code paths, not observed.
- **Latency:** not measured, so how often R11-2 and R11-3 occur at the class caps is unknown.
- **Test fixture:** my statement that the R10-4 test fixture lacks an A tier is inferred from `five()` calling `self.build()` while other tests call `build(tier="A")`. I did not trace the worker's default tier.
- **Not reviewed:** the internals of `index.Snapshot`, `jobs.evaluate`/E2, `similarity.best`/`published_vectors` and `tokens.py`. `tokens.py` is unchanged since acce18d, and D4 §10.9 states tokens are authenticated encryptions, so I treated `q` as unforgeable.
- **Authority read in part:** core 6.29 §9.5 (not §7.4 in full), annex T148/T167 rows (not R3/R5 in full), D1 F-46 heading only, D4 §10.3–§10.6, §10.9, §16, and D2 §2, §7.3, §7.4, §12.
- **Logs:** the in-progress `.dev/logs/i11r_r11*.log` files were glanced at, not relied on.

## Commit bound and files read (SHA-256)

Commit bound: `49f9d51b004e2363a13424edb4a437be24c8c59a` (parent `649e6b9d…`, base `acce18d1…`).

Repository root:

| File | SHA-256 |
|---|---|
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_Astra_Review.md` | `ff06b9a0b2890908ac997d619220325d3a2de5a00d545f3eb3326cd0c044d4fc` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_10_Claude_Review.md` | `070857940604d07ff78fea79694d6f8a340c57b22c4df2d13a011ad62667df18` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` (§10.3–10.6, §10.9, §16) | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` (§2, §7.3, §7.4, §12) | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` (§9.5) | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` (T148, T167) | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` (F-46 heading) | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |

Worktree `.dev/wt11a` at 49f9d51:

| File | SHA-256 |
|---|---|
| `src/upms/search.py` | `3ae51e2d897c61ca7c86e70ca32fc6ca1e96e7ab540c9e858313434c6dc49808` |
| `src/upms/embedding.py` | `69cdc7df5726d8e757ba7657db958f78a41ee8cde71983613e6413dfe9167e2c` |
| `src/upms/mcp.py` | `dc84ddf042839cd71ad670e57412da0fe55d7328114eae1ee0afe708455b1197` |
| `src/upms/delivery.py` (`read`, `envelope`) | `b9a8855c2cf7c822ae2c369ce5c08f50ee12a9a2547d14ff2a60ad4ab4625b84` |
| `src/upms/coordination.py` (`load_key`) | `bf63c584e94ad291a8d666c8de91a3d716b3f99aa6fdb7b612e8deda8a701494` |
| `src/upms/README.md` (I-204, I-207, I-208, I-212, Execution and Candidate-windows rows) | `396f436b645877a4e936af3ad4b38be51c8fad536f467a15811c6235f0d6347d` |
| `tests/README.md` (11a round-two and round-ten paragraphs) | `d420664644d0e5981675369efa10a0c44bf5823c17299cd274877efb92d9d31d` |
| `tests/test_increment11a_db.py` (SearchCase header, `AstraTwoOther` F-02/F-04, `AstraTwoWindows`, `RepairsFive` helpers) | `8fe33d5cbe45c0390d40e65b4717ad27954afa0516c8588073c67c4c7b362556` |
| `tests/test_increment11a.py` (`Blocks`) | `968aaaf2189ae2bcdb04887cbc92d379fea498600a6cbb4118b82d7745270837` |
| `tests/review_mutants.py` (`c11a_r10_*`, `c11a_r11_*`, `c11a_r6_blocks_not_growing`) | `9a21ebea8e16668128f47f61cbe4cd40cdb4bce614fe7188d7e6a22db5348965` |
| `tests/review_mutants_result_increment_11a_r10.md` | `ad32bab2faddc441925cbf2bf7545cdffae00f991f2267eaa40f869db6115f9c` |

Also read: `git diff acce18d 49f9d51` (src and tests), `git diff 649e6b9 49f9d51` in full, the commit message, `tests/test_index.py:405–420` and `tests/test_increment10b_db.py:63–65` (fixture helpers), and the tail of `.dev/logs/i11r_r10_mod.log`.

## Required disclosures

**Material findings.** R11-1 is the material one: owed proposals in a window after a cursor re-serve earlier exact items as similarity-only proposals; it is High and blocking. Also material are R11-2 (owed proposals dropped with no next window, and similarity starved at the caps), R11-3 (page re-runs flip on inference timing and are refused), and R11-4 to R11-6 (accounting, documentation and test residues). No agents were launched. The tools were read-only shell commands: git, grep, sed and sha256sum.

**Realized results and gate evidence.** I produced and ran no realized results and prepared no gate evidence. I reviewed recorded results only as stated: the 649e6b9 mutant record (11 of 13 killed) and the 178-test module log tail. I glanced at in-progress round-eleven logs and did not rely on them.
- **Examined:** the code paths of every repair in both rounds, their tests and mutants, the README readings, and the authority sections listed above.
- **Not examined:** executed outcomes at 49f9d51, latency, token sizes, database integration, E2/Snapshot/similarity internals, `tokens.py`, and full T148/T167 realization.

**Variants.** No. The count is 0. I reasoned through several hypothetical trajectories by reading code only, and selected nothing over data: owed windows at different cursors; capped versus final windows; page re-runs near the cap boundary; reassembly; fixed-work versus in-block stops; keyless counts. No data, held-out or otherwise, was used, and there is no lineage beyond this review.
