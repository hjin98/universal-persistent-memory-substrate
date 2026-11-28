# UPMS Slice 1a-core Increment 11a Repairs Review, Round Sixteen (Claude, not independent)

**Reviewer:** Claude, a fresh agent. It is the same model family as the author, so this review is **not independent**.
**Subject:** `.dev/wt11a`, branch `upms-increment-11a`, diff `8a53773..4f73e41`. HEAD is `4f73e41a8c805e7399b9d6c2b06bf8705ec2868f`, and `src/` and `tests/` have no differences from it.
**Mode:** read-only. No repository file was edited. The database suite was not run. Two pure-Python probes ran in `$TMPDIR` using `.dev/env/bin/python -I`, with no database and no sockets.
**Scope:** the repairs for F-I11AR3-01 and F-I11AR3-02 only. SC-R10-A and the terminal window are owner items, remain open, and are not decided here.

## 1. Files read

| File (worktree `.dev/wt11a` unless stated) | SHA-256 |
| --- | --- |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_3_Astra_Review.md` (repo root; §4 read) | `ced325b6158cad8cc2d284d2bb70c512d50b1c3a21cb1841802a1afb73431ee5` |
| `src/upms/search.py` | `6c2683acc1f0ec5c33aa82be399f47ab276b9113e56b5d4be01eab95b9414eb6` |
| `src/upms/similarity.py` (`best`, `published_vectors`, `_eligible_vectors`, `vectors`) | `7ae39a9d505e855c0f0c5769e5876741855f9fa00df7808c897f11d707ba4b45` |
| `src/upms/embedding.py` (`LocalModel.get`, `Model`, `request_vector`) | `69cdc7df5726d8e757ba7657db958f78a41ee8cde71983613e6413dfe9167e2c` |
| `src/upms/resources.py` (`Disk.require`, `enter`) | `64c075f4814f9bd064b256d768f54b093ffb045bb3a513d863b6571031cedae5` |
| `src/upms/README.md` (I-204, I-207) | `6ae745215a1b65bdccd70377f505ecb229c00ae5c69e865df3e637964b77814e` |
| `tests/test_increment11a_db.py` | `c5334d18a7c892d1a63e686eba8f5f12c95190dcb6a0982715dc1098bc1cb3c1` |
| `tests/review_mutants.py` | `694a1b7577c3c1aecfde4f3a2000867d07ad642bffe20955c36187188e2d20eb` |
| `tests/README.md` (end) | `2daffbaad012b646f8b10fa13c890c9ed8e9fcb3f10bb17d628e412b467f4443` |
| `tests/review_mutants_result_increment_11a_r16.md` | `3b2ad7480bcd6b70366f7932e997ba6c369445831b4d1cee2e3f0c59ff1e0235` |
| `tests/review_mutants_result_increment_11a_r16b.md` | `d2e89e34124eb8ed422794b65e106787abf1aac4134d0b0238676f6f809d706f` |
| `.dev/logs/i11r_r16b_mod.log` | `8a984aa51c77fed2f7cea5cfff20bd4012681a7b5d193c1e38de918a1b0b5813` |
| `.dev/logs/i11r_r16_mod.log` | `ac2d8054a84986f52f51d8161b4b7b9db529168690d337419a70063f8166d6f5` |

**Evidence binding checked.** I recomputed `tree_digest` from `tests/review_mutants.py` over `.dev/wt11a/src`. It gives `93df8a15…c7f9`, the source digest in both the r16 and r16b mutant records, so they bind the code under review.
- `i11r_r16b_mod.log`: `Ran 76 tests … OK`.
- `i11r_r16_mod.log`: one failure, R4-1 in `RepairsFive`. This is the module-run failure the move to `RepairsFiveAlone` addresses.

## 2. Findings

### R16-1 — Medium, blocking for the F-I11AR3-01 repair: `reached` is set before a segment's vectors are read, so a segment that fails while being read counts as evaluated

**Location:** `search.py`, `execute` → `rows()`. The line `reached.add(scope)  # a segment of its A tier is read` runs before `for locator, vec in segment_rows:`.

**Defect:**
- `segment_rows` is the lazy generator `similarity._eligible_vectors`. Its first `next()` does three things: calls `jobs.segment_key(...)`, which can raise `payload_unavailable/kms`; runs the `eligible_spans` query; and calls `similarity.vectors`. That last call checks the body digest, the catalog and the AEAD tags, and raises `payload_unavailable/embedding_segment` on any failure.
- The outer `except UpmsError` turns that exception into a `problem`, but `reached` already holds the scope.
- So the criterion "set only after a segment is read with no problem" is not what the code does. `reached` is set after the pre-read checks (version, missing, processor) and before any vector is decrypted.

**Probe (executed):**
- `inspect.isgeneratorfunction(similarity._eligible_vectors)` is `True`.
- Creating the generator with a `jobs.segment_key` that raises does not raise.
- The first `next()` raises `payload_unavailable {'reason': 'kms'}`.

**Counterexample (by code path; `execute` was not run, since it needs the database):**
- One readable scope. Its A tier is ready, and its only covering segment has a corrupt body or an unavailable segment key. The query vector succeeds. `CANDIDATE_CAP=2`, page size 1, six exact matches.
- First window: status `partial`, skipped `embedding_segment` (or `kms`), zero vectors compared, zero proposals. `reached_any` is True, so `never_served` is False, `partial_first` is True, and the token carries `y`.
- Every later window then reports `partial / first_window_partial`, which claims part of the population was evaluated. Nothing was. The correct answer is `unevaluated / first_window_unevaluated` (`x`).
- This contradicts the repair's own comment ("no A segment was read (each scope's tier was unbuilt, ineligible, failed or cut before it)") and Astra's requested criterion ("whether the proposal window actually evaluated the similarity population, including downstream failures").
- The consequence is milder than F-I11AR3-01: the state is not silent and not `first_window_only`. But it is exactly the over-claim of coverage that question 1 asks about, on a realistic integrity failure.

**Bounded repair:**
- Mark the scope reached when a vector has actually been read: put `reached.add(scope)` at the top of the `for locator, vec in segment_rows:` body.
- Also mark it after that loop completes without an exception. That case is a vacuous but real evaluation, where every row was ineligible.
- Add a test with a successful vector in which `similarity.vectors`, or `jobs.segment_key`, raises `UpmsError` while the only scope is being iterated, over three or more exact windows. Assert that later windows are `unevaluated / first_window_unevaluated`.
- Add a mutant that restores the current placement.

### R16-2 — Low: test and mutant gaps in the new branches

1. **Segment-level "read nothing" is untested.** `AstraThree…unbuilt…` reaches `x` only through a scope-level `continue` (patched `ready_scopes`). No test has a ready scope whose every covering segment returns a pre-read problem (`missing` or `version`). A mutant moving `reached.add` above `if problem is not None: continue` would survive. README I-207 names "missing" as a cause of `x`.
2. **The `"matches"` field of the fingerprint is not discriminated.** The only test, `AstraThreePage`, changes the status from evaluated to unevaluated. A mutant deleting only the `"matches"` line, or only the reason, survives; `c11a_r15_fingerprint_without_similarity` deletes both lines.
   - A realistic case where only the matches change: an A segment is published between pages for records within the bound, with every hit overlapping an exact item. I-204 claims this case ("matched other chunks … is refused").
   - Repair: a page test that changes the A tier, or the vector, between pages while the status stays `evaluated`.
3. **"Partial with proposals served" is probably untested.** `corpus(w)` with `similar=0` matches every record exactly, and the first window asserts skipped `["missing"]` only. So the partly-read test most likely serves zero proposals; I inferred this from reading and did not run it. A mutant `partial_first = … and not out.proposals …` would then survive, although I-207 says "whether or not it served proposals". Repair: repeat the partly-read test with `similar>0` and assert `similarity_only` is non-empty in the first window.
4. **The verifier's "at most one of q/x/y" check is untested.** The author states this. Tokens are MAC'd and issuance cannot produce two marks, so this is defence in depth.
5. **Two redundant conditions, which are equivalent mutants and not defects.** `partial_first`'s `and not out.never_served` is already covered by `partial_next`'s `and not unserved_next`. Likewise `"y": … and not owe`, because `owe` implies `unserved_next`. Either can be dropped or listed as equivalent.

### R16-3 — Low: I-207 says a partly read window is `partial` "whether or not it served proposals", but a budget-cut partial window that served none is `unevaluated` past the first cursor

**Location:** `out.proposals_owed`, `unserved_next = … or outcome.proposals_owed …`, `partial_next = … and not unserved_next`.

**Counterexample:**
- The vector succeeds. The first scope's segment is read and more than 255 vectors are compared, after which the 256-row budget check returns `work_budget`. All hits overlap exact items, so no proposals are served.
- `proposals_owed` is True. At a shrunk first cursor the next window gets `q` and re-evaluates, which is fine.
- Past the first cursor the next window gets `x`, and later windows say `unevaluated / first_window_unevaluated`, even though part of the A tier was compared.

This is the conservative direction (it understates coverage) and is the existing R12-1 rule, not a regression. But the new README sentence states the opposite.

**Bounded repair:** pick one.
- Narrow I-207: "…except a proposal window whose proposals the budget cut and which served none: later windows state it as unevaluated (R12-1)".
- Or set `x` from `proposals_owed` only when `not reached_any`, with `y` otherwise.

### R16-4 — Low: the fingerprint binds the raw similarity reason, but a page replays a normalized reason

**Location:** `out.replay = reason if reason in REPLAY_REASONS else "query_vector_unavailable"`, and the fingerprint's `"similarity": [status, reason]`.

**Defect:**
- When a window's vector failure reason is outside `REPLAY_REASONS`, the window's `similarity.reason` is the raw reason.
- Its pages replay `query_vector_unavailable`. The status matches, the reason does not, so an honest page of an unchanged window is refused with `search_projection_changed`.
- Before this diff, the reason was not bound and the page was accepted.

**Probe (executed):** `search._query_vector` with `label_model = embedding.LocalModel(None)` returns `(None, 'processor_ineligible', 0)`. `processor_ineligible` is not in `REPLAY_REASONS`.

**Reachability:** with the daemon's wiring (`label_model` is set only when `embedding_model_dir` is set, and the disk, lane and model codes are all in the set), I found no reachable reason outside the set. So this is latent and becomes live with any new error code.

**Bounded repair:** pick one.
- Fingerprint the normalized reason (`out.replay` when the vector is None).
- Or set the window's own `similarity.reason` to the normalized value.
- Or assert at import that every reason `_query_vector` can return is in the set.

## 3. Answers to the five questions

1. **Over-claimed coverage.**
   - Yes for R16-1: a segment that fails while being read leaves later windows saying `partial` when nothing was compared.
   - Otherwise none found. I traced:
     - partial with proposals → `y`;
     - `unconfirmed_withheld` with `exact_status_unknown` → `y`;
     - `unconfirmed_withheld` with `work_budget` and none served → `q` at a shrunk first cursor, `x` past it;
     - budget-cut partial with `proposals_owed` → `q` or `x` (R16-3: conservative);
     - a shrunk `b` window at the first cursor after partial-with-proposals → `y`, and after nothing-read without budget → `x`;
     - a `q` window → re-evaluates;
     - later windows' pages → keep their mark through `*_in`;
     - pages of the proposal window → re-evaluate (no mark is needed), with `v` replay where there was no vector;
     - a reassembled first-window build → issues tokens from its own outcome, and is unfingerprinted since `expected` is None.
   - Marks are mutually exclusive by construction.
2. **The `reached` criterion.** Right in intent; wrong in placement (R16-1, which over-claims).
   - It under-claims in a minor way. A scope whose A segments hold none of the reader's population (`covers` false everywhere) is not reached. Next to a failed scope, the window is then `unevaluated`, although that scope was vacuously evaluated. A segment read with zero eligible rows does count as reached. The two vacuous cases are classified differently. Both are conservative or accurate, so no repair is needed beyond R16-1's "loop completed" rule, which makes them consistent if extended to the no-covering-segment case.
3. **Honest pages refused.**
   - `h.similarity` order is neutralized by `sorted(str(chunk))`. `similarity.best` is deterministic, with ties broken by `(-score, revision, chunk)` and by representation.
   - Later windows' pages have empty matches and a token-determined status. Pages carrying `v` replay the same status and reason, except R16-4.
   - Timing-dependent changes in a vector-served page were already bound through `events` (R13-1, a stated limit).
   - A new refusal case: the A tier changes between pages. That window has really changed, which is the intended refusal.
   - No other honest-page refusal found.
4. **Discrimination.** The six `c11a_r15_*` mutants are each killed in r16, and none is equivalent. The gaps are in R16-2: segment-level `x`, matches-only fingerprinting, partial with proposals, the multi-mark verifier, and two redundant conditions.
5. **Regressions.**
   - None found for R12-1 (`x` past the first cursor, unchanged), R13-2 (`never_served` still includes `unevaluated`, and `c11a_r14_never_served_ignored` is still killed), F-I11AR2-05 halving (the shrink branch is unchanged apart from marks; `c11a_r10_shrink_not_carried` is killed), and the `q`/`x` rules (`c11a_r11_owed_not_carried` and `c11a_r14_unserved_not_paged` are re-anchored and killed).
   - The R4-1 test moved to `RepairsFiveAlone` unchanged apart from comments, and its clamp mutant is killed there (r16b).
   - One behaviour change, not a regression: a never-served window from a non-budget cause (`a_unbuilt` and nothing read) now gives `x` to a shrunk first-cursor window, where before it gave nothing.

## 4. Recommendation

- **F-I11AR3-01: NO-PASS** within its scope. The carried-state derivation is sound for scope-level and pre-read failures. But its "nothing read" criterion counts a segment as read before any of its vectors is read (R16-1). The repair is one line plus one test. R16-2 (1, 3) and R16-3 should land in the same revision.
- **F-I11AR3-02: PASS** within its scope. The fingerprint now binds the similarity status, reason and per-item matches, and the all-overlap failure case is refused. R16-2 (2) and R16-4 are Low and nonblocking.

These are recommendations only. Acceptance is the owner's, after independent (Astra) review.

## 5. Required disclosures

- **Material findings, including from any tools or agents launched:** R16-1 (Medium, blocking for F-I11AR3-01), R16-2, R16-3 and R16-4 (Low). No agents were launched. The two probes confirmed R16-1's lazy-raise mechanism and R16-4's out-of-set reason.
- **Realized results:** yes, for review.
  - Examined: the author's realized evidence (the r16 and r16b mutant records with the recomputed source digest, and the r16 and r16b module-run logs), plus two pure-Python probes of library functions. No database run, no full `execute` run, and no test or mutant was re-run.
  - Null envelope: R16-1's end-to-end window chain and R16-2 (3)'s "zero proposals in the partly-read test" are inferred from code, not executed. I did not examine the rendering text of later windows, `_exact_elsewhere`'s internals, the delivery layer's reassembly path beyond `build`, or any test module other than `test_increment11a_db.py`.
- **More than one variant evaluated:** no executed variants. By analysis only, I considered about 12 hypothetical mutants (`reached` placement, matches-only and reason-only fingerprint deletion, proposals-gated `partial_first`, the two redundant conditions, `reached_any = bool(visited)`, the multi-mark verifier) and about 10 proposal-window states (listed in §3.1).
