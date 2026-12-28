# Increment 16c boost P18 · 25 December 2026

SSDP 7.2.1. Base: snapshot F22 (seventeen pieces). Measured against D4 0.85 §§9.6, 10, 10.8, 11.1, 14.4, 16 with Amendments 1 to 6 and 8. Written by Claude. Review by another model family and the owner's acceptance are open. No file of P16, P12b, P17 or P14 was edited.

## Repairs

| Finding | What was wrong | What changed |
|---|---|---|
| F-B8-01 | One hub line or hit longer than a page stopped the walk. A line with more than 64 sources was left out. | Such a line names 4, 2, 1 or no rivals and counts the others. If it is still too long, its index form takes its place, with its conflict marks, its key and the `upms_expand` call. A long hit names fewer rivals in the same way. A line past 64 sources is served and says `more_sources`. |
| F-B8-01, second part | My first repair still lost walks. It measured a line with one sealed token and served it with another. Each sealing differs in size, so a line at the edge could fail. | A page keeps the token that it was measured with. |
| F-B8-02 | Any cancelled statement counted as an ended key and ran again. | Only `lexical.LeaseEnded`, raised by the lease that the step used, repeats a step. Another cancellation reaches the caller as it is. |
| F-B8-03 | E1 and E2 checked a key once and then used it several times. | The age is checked before each decode and each keyed term, in both. |
| F-B8-04 | The scratch check's tests used a step set that Amendment 8 refuses. | They use an admitted set (43 without 41). A set with a hole (40 without 36) is refused on both ways before a load. The later-row witness stays. |
| F-RP13-01 | A built tier was reported as `a_unbuilt`. | That row is gone. A tier that is truly absent is still stated. |
| F-RP13-02 | The page token listed every damaged part. | It holds one number for each reason in each scope. A store with many damaged parts serves its hits page by page. |
| F-RP13-03 | A later page took its scopes from the token. | It takes them from what the caller may read now. See F-P18-01 for the limit. |
| F-RP13-04 | No test held the count of a record with several spans. | New test. |
| F-RP13-05 | The scan's child process could outlive a stopped test. | The child ends itself after 300 s. |
| F-RT5-01 | A test asserted a moment that load can move. | That assertion is gone. The demand on the result stays. |
| F-RT5-02 | `replacement_standby_required` is the program's word, not the text's. | Kept. A comment says so. |
| X21 reused hub lines | Long random words left 0 to 37 tokens beside the hub line. | Shorter fixture texts leave 52 to 86. The demand is unchanged. |

**A way to every rival of a key.** Walk `get_overview` at level L1 with detail `excerpt` over the key's scope to its end. Every open record there has its own line with its `key_id`, and a locator keeps it. Limits: only records that the caller may read, and only while the 200 ms scan budget holds. Past it the hub is stale and partial (D4 §11.3). Ordinary lines at detail `index` carry no key.

## Findings

- **F-P18-01, open, for the owner of `release.py` and `authz.py`.** A withdrawn scope can still be named. `release.py:436` stores a release record in the scope that sorts first, and the reader owns that record. D4 §7.1 item 1 gives an owner `read` on their record, and `require_record_scope` then admits the whole scope to `effective_scope`. So after a withdrawal the scope is named or not named according to the random order of the scope identities. Evidence: five runs that printed the order and the records. In 3 of 3 failures the other scope sorted first and held the reader's release record. In 2 of 2 passes it did not. The program follows the text here, so I changed no right. The new test fixes the order so that no right is left, and says why; **it does not cover the other order.** Question for the owner: does a reader's own release record keep its scope in `effective_scope`?
- **F-RP13-06, left open.** After indexing goes on, `get_context` refuses its next page with `context_projection_changed`. D4 §10.3 step 7 and R-28 speak of a `search` window only, and no D4 or evidence text names that reason. Proposed sentence for §10.8: "A page of `get_context` whose first page had no query vector states that window's reason again, without a new inference, as a page of `search` does (§10.3 step 7)."
- No SERIOUS CHALLENGE.

## Weak points

- A line past 64 sources shows the classes and tags of its first 64 only, and says so. Two older R3 tests demanded that such a line be left out. The brief demands delivery, so I rewrote both. **This changes what a test asks, so the reviewer should judge it.** An offline test (D123) passed an empty line, which no longer exists. It now passes a line that the compact page cannot use, with the same demand.
- A hit can name fewer rivals than the usual index item. Amendment 2 calls the complete index item the smallest form. The marks and the counts stay.
- The expand call still names at most eight rivals.
- Lines about a restore's coverage can still make a page too large. The caller then gets `page_over_limits`.
- The workers' build code and `similarity.py` do not yet check a key before each use.
- `QueryCanceled` can now reach callers, the job loops included, that saw `payload_unavailable` before.
- The cost of the extra size check was not measured.

## What the runs showed on the way

- **The token fault.** The whole module failed after the two hub tests had passed alone. Same database, 25 walks each: without the second repair 8 walks stopped, at a checkpoint line whose page takes 1,464 to 1,496 of 1,500 tokens. With it none stopped. My first guess, the records with long keys, was wrong: their pages stay below 1,455.
- **A test that proved nothing.** The first test for F-RP13-03 never reached the repaired branch, and its mutant survived. It now builds tier A, as the review did, and the mutant fails.
- **A weakened mutant.** Moving the anchor of `p10_unknown_overflow_uncounted` had made it harmless in the fixture. It is repaired and fails again.
- The hub tests share a database. One now skips the other's records.

## Runs (last result on the final product code)

| Tests | Result |
|---|---|
| `test_overview` | 50 passed |
| `test_increment16c8d_db` | 28 passed; `HubReachesItsEnd` and `NamedRivals` again after the last test edits |
| `test_increment16c8c_db` | 34 run, 1 skipped, passed |
| `test_increment16c8b_db` | 91 run, 16 skipped, passed; `IndexSequenceCases` again after the last test edit |
| `test_increment16c6a_db` | 78 passed |
| `test_increment11e_repair2_db`, `_repair3_db`, `test_coordination` | 11, 5 and 20 passed |
| `test_increment11b_db` | 62 run, 1 failure in the count test's timing; margin repaired, its class of 10 passed. The whole module was not repeated. |
| `test_search_waiting_db` | 70 run, 1 skipped, passed, before the second part of F-B8-01 |
| `test_index`, `test_index_e2` | 66 run, 1 skipped, passed, before the second part of F-B8-01, which does not touch them |
| `test_restore.OlderSchemas`, the three changed or related tests | 3 passed |

**Not run:** the full suite, `test_increment16b_db`, and everything that needs Unix sockets, which the sandbox refuses: the 17 skips above (restore, rclone, and `QueueProcesses`), and `test_restore_assembly.UnresolvedRestoreWithoutStandby`, where only a comment changed. Run these outside.

**Mutants.** 2,568 definitions, 0 invalid anchors. All 19 with the prefix `p18_` fail at a named assertion. The two scratch-check mutants of P10 now have a passing control and fail. The 21 other older mutants that I ran also fail. One of them, `c9_ephemeral_expiry_ignored`, stops on a `TypeError` of its test's stub, not on an assertion. I did not check whether it does so on F22.

**Process limit.** For a few minutes I ran three test processes, not two: a batch was still running beside paired repeats. One batch was stopped by its task id and may have left test folders in the temporary directory.

## The four questions

- **(a) Findings.** F-P18-01 and F-RP13-06 above. No agents were used.
- **(b) Realized results.** Only synthetic test runs and the probes above. Examined: hub and context paging, key leases, the page mark, the scratch check. Not examined: real stores, speed, the socket tests, other callers of a cancelled statement.
- **(c) Variants.** Several, a known lower bound of eight, all changed after seeing results: three forms of the hub repair (page size, own count, kept token), three fixture texts for X21, two margins for the count test. Also three forms of the X7 test, two of the edge test, and corrected expectations in two other tests. Selected by the texts' demand and the failing run. No held-out data. The base is F22.
- **(d) D1 and D2.** I relied on D1 F-46.3, F-49 and F-54 only as the reviews cite them. I searched those reviews and the D4 text and found no recorded tension against them. I did not read D1 1.22, D2 1.18, native issues or records on other branches.

## SHA-256

- `src/upms/coordination.py` — `acd40215f3651bdde4ed226ce10a3b3804ce8d0f7144fe698de075d1d677d77b`
- `src/upms/e2.py` — `cc772bdb2cf09517f382a44900fc73540d9cba71c9e7c3f5915f950f7ab0abbe`
- `src/upms/index.py` — `5217fda70156dad4eeff78a5f9b6e3afcab1173b089521bcb5e219d4676c1103`
- `src/upms/lexical.py` — `022678a60f019f3aa74a6d6faac0d9e11b349db07b9f3cb7f7b11949b68ee691`
- `src/upms/overview.py` — `6128e7273af5f1d51da7bd2e40fca4ed5784a56f67cdf66c10ef93a1a5bff588`
- `src/upms/README.md` — `ab69fc544ee26e120a8610707e69c167f6b08c6361b5371e8c65cc2e3b6031d9`
- `src/upms/search.py` — `76ddd9bd8b036209d246299ce57f6c76f743f77752b7dd758ec4ca14fb49b445`
- `tests/README.md` — `2161db2a4ae1b0d322bc21e4227afcbc537a19da7f61a4d5264d69d97739456d`
- `tests/review_mutants.py` — `aedafe9bead615f2e3c644931e852c67367fff8f24b77aa6b97fe18e3d1c46a5`
- `tests/test_increment11b_db.py` — `8b89a69ffe3474f79420c39a1e192dbef9d823875d9d71364d2721d1aeb039ee`
- `tests/test_increment16c6a_db.py` — `0f62e0089e34eb70f36cf97b7aec3b80cd79fa26acfbd65306b1cf871be8bfbb`
- `tests/test_increment16c8b_db.py` — `dc1c73f64d96520586bd1216ebdd94c0493292e8b5291d6e09d2545c3378de5f`
- `tests/test_increment16c8c_db.py` — `ea40b024e392d66824d453698d845a7af7c2fa076f6cd7317c330cce75c74fcc`
- `tests/test_increment16c8d_db.py` — `c100a771f3bf99710af87dfa9250fde11a7bd027796adb7f65eeeea50ea4af08`
- `tests/test_overview.py` — `f9bae820bcaaf02c99ec32fcf6990af9d064bad158cd4ac5048ca56ee3a5f3c2`
- `tests/test_restore_assembly.py` — `7e62c5d29c66e686629025c827b7fa2741839acc84841911031bd5b8527264fd`
- `tests/test_restore.py` — `999e09335640281d5f70f8361661f4f1a7fc54c3dcf8b14e7020a3198053e1f2`
