# Round Sixteen Addendum (Claude, not independent): repairs at 263a629

**Reviewer:** Claude, the same agent as round sixteen and the same model family as the author, so this review is **not independent**.
**Subject:** `.dev/wt11a`, diff `4f73e41..263a629`. HEAD is `263a629db7c877dd6aad1c80f01d8bb14894eb0c`, and `src/` and `tests/` have no differences from it.
**Mode:** read-only. No repository file was edited. The database suite was not run. The one Python run was a recomputation of the source-tree digest in `$TMPDIR`.

## Files relied on (SHA-256)

| File | SHA-256 |
| --- | --- |
| `src/upms/search.py` | `cb01cd2f30e6553052952353de92b440db3c0d9566fd6a13daeb48f630f2ce3d` |
| `tests/test_increment11a_db.py` | `7092045fe3775d4a8aab08ebd6c32bdf53dc6c8340c52ef43fddd0405ec40fd0` |
| `tests/review_mutants.py` | `d1f1f15f9bc5a9f890e793cec524752272ae46135604c389fa476ef82299020c` |
| `src/upms/README.md` | `c3030e79f5cc783375f8ff9a1b2abff1e5bf11d5d59c615f229a1cb48e58ce47` |
| `tests/README.md` | `b5cf5e2be1f8445bdb6068a35bff92eb25acf6a2b6394c110327d0a9b0438cfe` |
| `tests/review_mutants_result_increment_11a_r17.md` | `d7e4ce70c6c3da754a6184ce195eb70c7f7e3306171209f400208a4c34443d03` |
| `.dev/logs/i11r_r17_mod.log` | `8b88da53ff433536414d4edca643fd40876d185bebdece05132d9a0050968fff` |

**Evidence binding checked.**
- I recomputed `tree_digest` over `.dev/wt11a/src` and got `cf3576f0…3abd`, which matches the r17 mutant record. Its header says "4f73e41+wt", meaning the tree before the commit, which is consistent because the digests match.
- The log reads `Ran 80 tests … OK`.
- The r17 record lists 10 mutants, all **killed**. Each new `c11a_r16_*` mutant is killed by its intended test.

## Dispositions

- **R16-1: resolved.**
  - `reached.add(scope)` now sits at the top of the row loop and after the loop ends normally. A key or body failure raised on the lazy first `next()` now leaves the scope unreached.
  - I checked the remaining paths:
    - a failure after some vectors stays reached, so the window is `partial`, which is correct;
    - a budget `return` at the 256th row stays reached;
    - the segment-level budget `break` comes before any reading, so the scope is not reached;
    - a segment with zero eligible rows reaches the scope through the post-loop line, as a vacuous evaluation, which is accurate.
  - `test_R16_1_…` imitates the lazy failure in the real way (a generator that raises on its first `next()`), and `c11a_r16_reached_before_read` is killed.
- **R16-2: resolved, apart from the residue below.**
  - (1) The segment-level case where every covering segment is missing is tested, and `c11a_r16_reached_before_problem` is killed.
  - (2) Matches-only fingerprinting is tested. `AstraThreeMatches` builds a second A segment between pages while the status stays `evaluated` and the proposals stay empty, so only `"matches"` changes. `c11a_r16_matches_unbound` is killed.
  - (3) Partial with proposals served is tested (`AstraThreeServed`, `similar=3`, which asserts `similarity_only` is non-empty), and `c11a_r16_partial_only_without_proposals` is killed.
  - (4) The multi-mark verifier remains untested, as the author states. It is defence in depth on MAC'd tokens.
  - (5) The two redundant conditions are not addressed. This is informational only.
- **R16-3: resolved by narrowing the documentation.** I-207 now says that a window whose proposals the budget cut, and which served none, is stated as unevaluated past the first cursor even if it compared vectors (the conservative R12-1 rule). This matches the code (`unserved_next` includes `proposals_owed`, and `partial_next` requires `not unserved_next`).
- **R16-4: resolved.**
  - The fingerprint binds `outcome.replay` when it is set, otherwise the raw reason.
  - In the original window, `out.replay` is the normalized reason.
  - On its page, `replay` is that normalized value, which is in `REPLAY_REASONS`, so `out.replay` comes out the same. Status and reason now agree for any raw reason.
  - Later windows have `replay` None and a reason fixed by the token, so they are unaffected.
  - It is untested, as stated; no reachable reason falls outside the set.

## New findings

**R16A-1 — Low: the post-loop `reached.add(scope)` has no test.**
- **Location:** `search.py`, `execute` → `rows()`, the line after the row loop.
- **Counterexample (mutant):** deleting that line survives every listed test.
- **Effect if it were deleted:** a window like this would be stated as `unevaluated` (`x`) instead of `partial` (`y`):
  - one scope has a ready segment that covers the population but yields zero eligible vectors (for example, every locator fails `survives` or `eligible`);
  - every other scope has a problem;
  - the window served no proposals.
- **Direction:** this is the conservative direction, so it is Low.
- **Bounded repair:** pick one.
  - Add a test in which `published_vectors` yields the native segment with an empty row iterator, followed by a `missing` segment, and assert that later windows are `partial / first_window_partial`.
  - Or list the mutant as accepted-surviving with that reason.

**Observation, not a finding.** Binding `"matches"` means a background A-tier build between pages of the proposal window refuses the page with `search_projection_changed`. I-204's wording ("matched other chunks … is refused") covers this. How often it happens under continuous ingestion is unmeasured.

## Recommendation

- **F-I11AR3-01: PASS** within its scope, with R16A-1 as a Low follow-up.
- **F-I11AR3-02: PASS** within its scope.

These are recommendations only. Acceptance stays with the owner, after independent (Astra) review. SC-R10-A and the terminal window remain open owner items.

## Disclosures

- **Material findings, including from any tools or agents launched:** R16A-1 (Low) only. No agents were launched.
- **Realized results:** yes, for review.
  - Examined: the author's r17 module log and r17 mutant record, with the source digest recomputed.
  - Null envelope: no test, mutant or `execute` run was executed by me. The R16-1 path analysis is by code reading, building on round sixteen's lazy-raise probe. Not re-examined: rendering text, delivery reassembly, and test modules other than `test_increment11a_db.py`.
- **More than one variant evaluated:** no executed variants. By analysis only, I considered 6 hypothetical variants:
  - the post-loop add deleted;
  - an add before the loop;
  - an add before the problem check;
  - the fingerprint with `replay` against the raw reason;
  - a failure after some vectors;
  - the 256-row budget return.
