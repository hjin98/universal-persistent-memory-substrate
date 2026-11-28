# UPMS Slice 1a-core Increment 11a Repairs Review, Round Twelve (Claude, not independent)

*Recorded by the implementing session from the reviewer subagent's final report, unedited in substance. The reviewer was a fresh Claude (Opus 5.5) subagent with a read-only brief; it is the implementer's model family, so this review is **not independent** (AGENTS.md).*

**Recommendation: NO-PASS for commit 56dbb5a within its stated scope.** R11-1 is repaired only for member routes. An owed or proposals-only window after a cursor still proposes, as "not an exact match", records that the **identifier route** released as exact in an earlier window (R12-1, High, blocking). R11-2 holds. R11-3 and R11-4 are partly repaired (R12-2, R12-4). The new query-vector cache does not meet core §14.2's plaintext-cache rule as stated (R12-3).

- **Reviewer:** Claude (Opus 5.5). This is the implementer's model family, so the review is **not independent** (AGENTS.md).
- **Method:** SSDP 7.2.1, read-only. I read code and inspected git. I ran no tests, mutants or Python probes, and wrote nothing to the repository.
- **Subject:** worktree `.dev/wt11a`, branch `upms-increment-11a`, HEAD `56dbb5a00e9d07d1e6e3fddcdd0971b6851c055a`.
  - Reviewed `git diff acce18d 56dbb5a` as a whole and `git diff 49f9d51 56dbb5a` in full.
  - Tracked files are unmodified. The untracked files are `.claude/`, `.mcp.json`, and an in-progress `tests/review_mutants_result_increment_11a_r12.md` written by another run.

**Owner-ruling items and whether they block:**
- **SC-R10-A / F-I11AR2-03 / R10-3** (Owner Questions 17 §2–3): block acceptance of the orientation class, not this commit.
- **SC-R10-B** (OQ17 §5): does not block. It decides whether the per-build cap and the inference-under-cap behaviour behind R12-2 and R12-4 are defects.
- **F-I11AR2-05 terminal case** (OQ17 §4): blocks acceptance until ratified (core §9.5). It is not a defect of this commit.

## SERIOUS CHALLENGES

None new. A note for the D4/D3 owners, not a challenge:
- Core 6.29 §10.1 says "Cache identity includes principal and rights context, scope, barrier epochs, …".
- D4 §10.9 allows query-embedding caches keyed by `(text, version)`.
- I read §10.1 as governing result caches, so the implementation follows D4. Its cross-principal effect is recorded under R12-3.

## Findings

### R12-1: High, blocking. Identifier-route exact items of earlier windows are proposed in owed and proposals-only windows

- **Owner:** D4 (§10.3 item 5; reading R-17; T141).
- **Locations:**
  - `src/upms/search.py:961–963`: identifier hits are clamped with `key > after`, so hits keyed at or before the cursor never enter `keys`.
  - `:1286`: the `keys` check.
  - `:1293–1295` and `_exact_elsewhere` `:1328–1350`: `_exact_elsewhere` evaluates only `compiled.members`, never `compiled.identifiers`.
- **Why:** `compile_request` (`:381–384`) puts an identifier unit into `identifiers` and leaves it out of every member's conjunction. A record matched only by the identifier route is exact (it is a hit with `hit.identifier = True`), but no member matches it.

**Trajectory 1 (no generation stop needed; the ordinary R11-2 path):**
1. Small population. R0 has revision id X and text "budget notes". The query is `query_text="X deployment"`, at orientation or with a slow model.
2. W1 (cursor None):
   - The identifier route finds R0 (exact) and the lexical member "deployment" finds R1..Rn.
   - The exact routes finish, but the inference exceeds what they left, so `_query_vector` returns `work_budget` and `proposals_owed = True`.
   - W1 is not capped or stopped, so the proposals-only branch (`:1869`) issues `c = stream_end, q = 1`.
3. W_po: `after = stream_end`.
   - `_identifiers` resolves X to R0, but R0's key is ≤ `after`, so `found` is never called and R0 is not in `keys` or `out.hits`.
   - The vector is computed. `similarity.best` has no score threshold (`similarity.py:140–151`), so with fewer than 50 chunks it returns every chunk, R0's included.
   - `_overlapping` returns None and `locator.revision in keys` is False, so R0 goes to `unconfirmed`.
   - `_exact_elsewhere` runs, because `after is not None`, but evaluates only the member "deployment", which does not match R0. Matched is empty and the evaluation is complete, so R0 is not withheld.
   - R0 is appended as a `Proposal`.
4. Result: R0 is an exact item in W1 and a similarity-only proposal "not an exact match" in W_po. With an identifier-only query (`members == []`), `_exact_elsewhere` matches nothing at all.

**Trajectory 2:** R11-1's own trajectory (W1 budget-resumed, owed W2 after the frontier), with an identifier in the query.

**Tests and mutants:**
- `AstraTwoProposals` queries `w` only, with no identifier, so neither the tests nor `c11a_r12_owed_window_unconfirmed` cover this path.
- README rows "Candidate windows" and I-207 ("confirms each proposal against the exact plan so that no exact item of an earlier window is proposed") are false for this path.

**Bounded repair:**
- In every proposal-serving window with `after is not None`, compute the identifier route's target revisions without the cursor clamp, as `_identifiers` does at cursor None, and add them to `exact_later`. Equivalently, have `_exact_elsewhere` take `compiled.identifiers` and resolve them against `full`.
- Add a DB test: an A tier built, a query `"<revision id> <word>"`, the vector cut in W1 (`cutting(1)`), and a walk asserting `assert_never_both`, the identifier target included. Add a mutant that drops the identifier set.

### R12-2: Medium, not blocking (depends on SC-R10-B). Paging reproduces a window whose vector was cut, but not one whose vector was served once the cache entry has expired

- **Owner:** D4.
- **Locations:** `search.py:671–676` (expiry fixed at insertion, not renewed on a hit), `:692`, `:1188–1194`, `issue` `:1831–1843` (only `vector_cut` is carried); fingerprint `:1599–1605`.

**Trajectory A:**
1. W1 page 1 at t = 0: the exact routes take 0.6 s of recall's 1.0 s, and the inference succeeds in 0.3 s. The vector is cached until t = 60, and proposals are non-empty.
2. Page 2 at t = 75, which is ordinary when an agent reads between pages. The token is valid for 1 h, and its rebuild has no `v`.
3. The cache misses. The rebuild's exact routes take 0.8 s and the inference is cut, so proposals are `[]` and the events gain `work_budget`.
4. The fingerprint differs, so the page is refused with `search_projection_changed`.

**Trajectory B:** principal A searches text T at t = 0, and B searches T at t = 58. B's W1 hits the cache with little or no budget left and serves proposals. B's page 2 at t = 62 recomputes and is cut. The reproducibility window can therefore be seconds long.

**README claims:** I-204's "so paging reproduces the window (R11-3)" holds only for the cut direction, or within the remaining life of the cache entry.

**Bounded repair:**
- Carry a "vector served" mark in page tokens (`w`).
- On a `w` page, compute the vector without the cap's `remaining`, bounded by `FOREGROUND_SECONDS`, since the window's inference already ran within its cap. Record this as a reading under SC-R10-B.
- Or have pages bypass the TTL only through a keyed-digest cache (see R12-3).

### R12-3: Medium, not blocking. `_VECTORS` does not meet the stated 60 s limit, has no barrier invalidation or lock, and couples readers' outcomes to other principals' queries

- **Owner:** D4 (with D3 §14.2).
- **Location:** `search.py:648–692`.

**Retention.** Entries are evicted only when a later `_query_vector` call gets past the token-count check (`:673`).
- If no further similarity-serving search follows, the asker's plaintext query text (the dict key) and its embedding stay in process memory indefinitely.
- Core 6.29 §14.2 says "Plaintext and key caches ≤ 60 s TTL plus barrier invalidation before any new release".
- The project's own key cache treats "an expired copy is never served, but it is still held, so it is still a copy" (`crypto.py`, F-I7P-03). Its `purge_expired` exists but I found no caller, so that residue predates this commit.
- The code comment "lives at most this long" and README "kept for at most 60 s" are therefore inaccurate. The plan seals the same text under its own key (README "Plan record"), so the cache holds in the clear what the plan protects.

**Barriers.** Nothing invalidates the cache on a barrier commit. I could not establish whether any barrier can target a plan's text (see Evidence limits).

**Concurrency.** The daemon serves each connection on its own thread (`daemon.py:1734`). `_VECTORS` has no lock, and its eviction runs outside the `try`:
- Two threads can compute the same stale list; the second `del` (`:674`) then raises `KeyError`.
- An insert during the comprehension can raise `RuntimeError` ("dictionary changed size during iteration").
- Either exception escapes `execute` as a non-`UpmsError` and fails the search.

**Growth.** The cache is unbounded within 60 s (one entry per distinct text).

**Coupling.** The cache is process-global by `(text, version)`. Whether reader B's similarity is `evaluated` or `unevaluated: work_budget` near the cap can depend on whether another principal searched the same text within 60 s. This is a T167-style resource-outcome residual that is neither recorded nor measured.

**Tests.** The cache is cleared only where a test counts inferences. Under patched `search.time`, entries carry fake-clock expiries such as 1e6 + 60, which can outlive real-clock tests in the same process. I found no effect on an assertion, because texts are mostly random words.

**Bounded repair:**
- Add a lock.
- Use `pop(k, None)` and sweep on every call, including the early returns, plus a periodic sweep.
- Bound the entry count.
- Key by a keyed digest (HMAC) of the text rather than the plaintext, or drop entries at barrier commits.
- State the cross-principal residual under T167.

### R12-4: Low, not blocking. R11-4 residues: T on a cache hit, timeout classification, per-page T

- **Owner:** D2/D4 (§7.4, D4 §10.6).
- **Locations:** `search.py:675–676`, `:686–690`, `:1188–1195`.
- **T on a cache hit:** a hit returns `count`, so `internal_tokens` reports T for an inference that did not run. The docstring and I-204 ("reported only for an inference that ran") are false for hits.
- **Timeout classification:** at orientation and recall, `left < FOREGROUND_SECONDS` (1.0) always holds after any exact work. Every embedding timeout there is therefore classed `work_budget`, including a hung or overloaded model. That owes proposals and triggers a proposals-only retry, and `embedding_timeout` can never be reported at those classes.
- **Per-page T:** page 1 of a cut window reports `count` (the inference ran and timed out), while its `v` pages report 0. One window shows two T values. They are not in the fingerprint, so nothing is refused.

**Bounded repair:**
- Return 0 on a hit.
- Classify `work_budget` only when `left` is less than the model's measured latency bound, or keep `embedding_timeout` when `left ≥` some floor. Record the choice under SC-R10-B.
- Optionally carry the window's T in page tokens.

### R12-5: Low, not blocking. Proposals-only window: the absence that is never stated, and the repeat at cursor None

- **Owner:** D4 (§10.4; I-205 / SC-I11A-02).
- **Location:** `search.py:1825`, `:948–949`, `:1869–1875`.
- **Never stated:** suppose a zero-hit search (non-empty stream) has its vector cut in W1. W_po then evaluates similarity with every exact part evaluated, but `cursor` is not None, so absence is never stated. W_po reports total `exact` 0, no absence, and nothing unevaluated. This is conservative (no false absence), but the answer neither states absence nor names what was not evaluated, and D4 §10.4 asks for one of the two.
- **Repeat at cursor None:** when W1's stream is empty, `stream_end` is None and W_po re-runs W1 at cursor None (exact work repeated once). Absence there is computed correctly. The repeat is bounded at one by `owed_in and empty_stream`.
- **What I confirmed holds:**
  - W_po cannot repeat beyond one window.
  - It cannot be offered after a generation stop.
  - `n = answered + len(ordered)` is issued only on the window's last page, so `answered` is not double-counted.
  - Proposals are never offered twice, because `proposals_owed` requires `not out.proposals`.
  - No exact item is skipped, because `stream_end` is the global last key at the bound.
- **Bounded repair:** state W_po's absence reading (owner, with SC-I11A-02), or carry an "exact absence established" bit from W1 in the W_po token.

### R12-6: Low, not blocking. Test and mutant coverage

- **What is caught:**
  - `c11a_r12_owed_window_unconfirmed` is discriminated by R11-1's test: W2 is final and unstopped (the read stop fires once), and every chunk belongs to an earlier exact item.
  - `c11a_r12_no_proposals_only` is caught by the `split` StopIteration and the assertions.
  - `c11a_r12_proposals_only_unbounded` is caught by the "cut again" `reason == work_budget` assertion.
  - `c11a_r12_cut_not_replayed` is caught by the `search_projection_changed` error.
- **Weaknesses:**
  - In both R11-1 and R11-2 tests every record is exact, so W_po and W2 serve zero legitimate proposals. A regression that withholds all owed proposals would pass, and the "served" subtest's `status in (evaluated, partial)` cannot tell served from all-withheld.
  - Untested: the identifier route (R12-1); the served direction of paging (R12-2); cache expiry, concurrency and the hit-T value; the `left < FOREGROUND` mapping; paging of an owed window (the `same` → `q` branch); and dropping `not out.proposals`.
- **Mutant results:** none are recorded at 56dbb5a. An uncommitted, in-progress `tests/review_mutants_result_increment_11a_r12.md` lists 20 of 20 killed. I glanced at it and did not rely on it.

## Disposition table

| Finding | Disposition at 56dbb5a |
|---|---|
| F-I11AR2-01 hidden-row checkpoint | Repaired (unchanged by this commit). |
| F-I11AR2-02 unreadable key | Repaired. The test now uses 2 keyless records, so the aggregated part is discriminated. `c11a_r10_key_silent` is fixed to `pass`. |
| F-I11AR2-03 size and recovery | Open, owner (SC-R10-A, OQ17 §2–3). Blocks orientation acceptance. |
| F-I11AR2-04 embedding deadline | Mechanism repaired. Residues R12-2 and R12-4. Upstream reading SC-R10-B (OQ17 §5). |
| F-I11AR2-05 first-block continuation | Implemented. The terminal case is an owner item (OQ17 §4) and blocks acceptance. |
| R10-1 | Repaired. |
| R10-2 | Repaired as specified; the residues are stated. |
| R10-3 | Open, owner (OQ17 §3). |
| R10-4 | Mechanism repaired. Its R11-1 consequence is fixed for members only: R12-1. |
| R10-5 | Repaired; the test now discriminates aggregation. |
| R10-6 | Partly. The vacuous tokens-unique assertion is removed; the `b` page-token and `UpmsError` mapping paths are still untested. |
| R10-7 | Partly. Reassembly reuses the cached vector (the four-cap reading is stated under SC-R10-B); page recompute: R12-2. |
| R11-1 | Repaired for member routes. **Open for the identifier route (R12-1, blocking).** |
| R11-2 | Repaired: one proposals-only window, bounded. I-204 and I-207 corrected. Residue R12-5. |
| R11-3 | Partly. The cut direction is replayed (`v`, unforgeable, pages only); the served direction depends on cache life (R12-2). |
| R11-4 | Partly. `left <= 0` reports 0. Remaining: hit-T and the timeout classification breadth (R12-4). The open transaction is stated. |
| R11-5 | Repaired: rows corrected, challenges routed in OQ17. New inaccuracies in R12-1, R12-2, R12-3 and R12-4. |
| R11-6 | Partly: an A-tier test class, two keyless records. Gaps in R12-6. |

## Evidence limits

- **Method:** code reading only. No database suite, mutants or Python probes. Every trajectory is traced through code paths, not observed.
- **Latency:** not measured, so how often R12-2 and R12-4 occur at the class caps is unknown.
- **Internals not reviewed:** `index.Snapshot` and E2 evaluation, `similarity.published_vectors`, and `tokens.py`. I treated `q`/`v` as unforgeable, per D4 §10.9's authenticated encryption.
- **Assumptions:** whether a barrier can target a plan's query text is not established; I assumed one tenant per daemon; I assumed the model's `query` is deterministic.
- **Authority read in part:** D4 0.51 §10.3–§10.10; core 6.29 §9.5, the §10.1 cache sentence and the §14.2 table; annex T148 and T167 rows; D1 F-46 heading; D2 sections only as cited in prior rounds.

## Commit bound and files read (SHA-256)

Commit bound: `56dbb5a00e9d07d1e6e3fddcdd0971b6851c055a` (parent `49f9d51b004e2363a13424edb4a437be24c8c59a`, base `acce18d1ae2b0a236667adc28ffc1cf5a458f949`).

Repository root:

| File | SHA-256 |
|---|---|
| AGENTS.md | 11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744 |
| workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_Astra_Review.md | ff06b9a0b2890908ac997d619220325d3a2de5a00d545f3eb3326cd0c044d4fc |
| workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_10_Claude_Review.md | 070857940604d07ff78fea79694d6f8a340c57b22c4df2d13a011ad62667df18 |
| workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_11_Claude_Review.md | 5024f1bb65982f5e26f64dc16b33977d8f23424e16601dd286a31175a7037ea1 |
| workplans/active/UPMS_Owner_Questions_17_2026-11-28.md | 4c23be6cbbe9554a2f67f82f36d47c6d5dc75c7500fa7f60bad4bded90278809 |
| workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md | f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8 |
| workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md | 3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f |
| workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md | d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b |
| workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md | be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda |
| workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md | 6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26 |

Worktree `.dev/wt11a` at 56dbb5a:

| File | SHA-256 |
|---|---|
| src/upms/search.py | 2c36bad8e5c63230ed1a3edee1dc508c3811411dcb9e41337884be9b7b9a59ce |
| src/upms/embedding.py | 69cdc7df5726d8e757ba7657db958f78a41ee8cde71983613e6413dfe9167e2c |
| src/upms/delivery.py (read, envelope) | b9a8855c2cf7c822ae2c369ce5c08f50ee12a9a2547d14ff2a60ad4ab4625b84 |
| src/upms/README.md | 69b744d3a573d5f812f0a3e88ffbf061e0ef1dbe67499a7bbfc48dc297200fa3 |
| src/upms/crypto.py (key cache) | b8a7d49ef4b00ba751a816a65cfa98ab1a91d5a87bf26a4576e895ed6742fa0c |
| src/upms/index.py (Snapshot.compile) | 9973406c17c11575abcd1149fe93e0dffc4c18ff279f522e5e610795ab8f35dc |
| src/upms/similarity.py (best) | 7ae39a9d505e855c0f0c5769e5876741855f9fa00df7808c897f11d707ba4b45 |
| tests/test_increment11a_db.py | 48284c1572ae4c660581b6a4342cb614207d07ecef9f543256ba425df87b5e83 |
| tests/test_increment11a.py | 968aaaf2189ae2bcdb04887cbc92d379fea498600a6cbb4118b82d7745270837 |
| tests/review_mutants.py | 333449b943596335c05394d0a2897b352fe0ca020cda6748f8a6371e9cacc1be |
| tests/README.md | 18f1534f160243dc66cd22d56885d9544a046b9e259609a13a83d1c729054941 |
| tests/review_mutants_result_increment_11a_r11.md | 4250ce62ea5bdc4220306e557e49cb73df45abbeb330160902835c0b8c104c82 |

Also read: the `daemon.py` connection loop (`:1725–1734`), `deletion._selection`, and the in-progress, untracked `tests/review_mutants_result_increment_11a_r12.md`, which I glanced at and did not rely on.

## Required disclosures

**Material findings.** R12-1 (High, blocking): identifier-route exact items of earlier windows are proposed as similarity-only in owed and proposals-only windows. R12-2 (Medium): paging a window whose vector was served is refused once the 60 s cache entry has expired. R12-3 (Medium): `_VECTORS` retention, barrier, locking and cross-principal issues against core §14.2. R12-4 to R12-6 (Low): token accounting and timeout classification, absence in the proposals-only window, and test coverage. No agents were launched; the tools were read-only shell commands (git, grep, sed, awk, sha256sum).

**Realized results and gate evidence.** None produced or run, and no gate evidence prepared. Reviewed recorded results: only `tests/review_mutants_result_increment_11a_r11.md` (49f9d51, 14 of 15 killed), and a glance at the in-progress, uncommitted r12 mutant file, not relied on. Examined: the code paths of each repair, their tests and mutants, the README readings, and the authority sections listed. Not examined: executed outcomes at 56dbb5a, latency, concurrency in practice, E2/Snapshot/similarity internals, `tokens.py`, and barrier coverage of plan text.

**Variants.** No; the count is 0. Several hypothetical trajectories were traced by reading code only (identifier versus member routes, cut versus served vectors across the cache's life, the proposals-only window at an empty versus a non-empty stream, concurrent cache access); none was selected over data. No data, held-out or otherwise, was used, and there is no lineage beyond this review.
