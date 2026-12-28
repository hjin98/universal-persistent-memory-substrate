# Increment 16c, piece P8: index keys that end during a search, and the cost of the quota check

Written on 25 December 2026 by Claude Opus 5.6 (AI). Not reviewed. Base: tree F9.
Findings treated: F-T3-02 and F-T3-01 of the T3 report. F9 settles no part of either. It renews leases when index bodies are written, not when they are read, and `_quota` is as it was.
No contract, schema or migration changed. No SERIOUS CHALLENGE is raised.

## 1. F-T3-02: a key that ends during a structural search

**What was wrong.** A key may be used for at most 60 s after its unwrap (D4 §9.6). The structural search (`lookup` in `src/upms/e2.py`) asked for a new key only if the time ended around the SQL statement. If it ended while the segment was decrypted or a match was confirmed, the segment became `unevaluated` and its matches were left out. The answer said `incomplete`. It was honest, but a match was lost without need.

**What changed.**
- `src/upms/index.py`: the retry rule of the word search is now a function of the module, `renewing`. Its behavior for the word search is the same. This is the only change in that file.
- `src/upms/e2.py`: `lookup` uses the same function for the key check at the start, for each segment, and for each confirmation. Each step is done at most twice.
- **Changed behavior.** If a key is really gone in the middle of a segment, the matches confirmed before that moment now stay, as in the word search. Before, the whole segment was dropped. The answer still says `incomplete`.

**The vector route had the same gap.** A decrypted segment also ends 60 s after its unwrap. If it ended during a scan, the rest of the segment was lost. `src/upms/similarity.py` (`_eligible_vectors`) now drops the old copy, unwraps again, decrypts again and goes on at the next row. It does this once for a row. It checks the work bound first, and does not do it after a barrier. `src/upms/segment_cache.py` only gives the existing time comparison a name (`Copy.ended`). A copy whose key ends during the decryption itself is still discarded and reported.

**The delta has no such gap.** The structural search never reads the delta; it reports it as pending. The word search already renews there.

**Two more places have the gap and are not repaired.** Both are honest today.
- `term_statistics` in `src/upms/index.py` reads the inputs for ranking. A probe with a controlled clock ended the key at each of its 7 clock readings. At 4 of the 7 (the 4th to the 7th) the segment was not counted. The answer then names `statistics_unavailable`; matches are not lost, but their order can differ. `renewing` would fit here.
- `_missing_chunks` in `src/upms/search.py` counts waiting vectors. By reading only: the count would become unknown.

## 2. F-T3-01: the cost of the quota check

**Where the rule stands.** The brief names core 6.34 for R13. The sentence ("An acknowledged commit does bounded work under the bound workload") is in the retrieval-and-scale annex 6.32.

**What was wrong.** `_quota` in `src/upms/capture.py` looks up the record of every event of the store, one by one, to find its scope. A direct capture does this twice.

**The sum alone.** Synthetic rows, one scope, three record rows for each event. `EXPLAIN (ANALYZE, BUFFERS)`, median of 5, with statistics. Without statistics the plans read the same number of buffers within 5.

| Events | Old sum, warm | Join, warm | Sum over all scopes, warm | Old, cold | Join, cold | All scopes, cold |
| --- | --- | --- | --- | --- | --- | --- |
| 1,000 | 2.3 ms, 3,046 buffers | 0.9 ms, 143 | 0.2 ms, 42 | 19 ms | 20 ms | 7 ms |
| 10,000 | 16 ms, 40,507 | 8.6 ms, 1,411 | 1.1 ms, 418 | 103 ms | 48 ms | 14 ms |
| 100,000 | 197 ms, 404,342 | 52 ms, 14,191 | 15 ms, 4,169 | 975 ms | 311 ms | 91 ms |

**What changed.** `_quota` first adds up the bytes of all scopes. No event record is needed for that. This is never less than the bytes of one scope, because no byte count can be negative (the tables check it). If even this sum fits the quota, the capture is within the quota. If not, the old exact sum decides, unchanged. So every answer is the same as before. The check inside the commit is still there, under the lock that orders all commits of a tenant.

**A whole small capture**, 10 for each figure, two rounds, old and new in turn in the same minutes. "Old" is the old statement, called by the probe in the place of `_quota`. A run of the old statement in the product at 100,000 events gave the same picture (1,017 ms, 466 ms):

| Events | Old: wall, server processor time | New | No quota check at all |
| --- | --- | --- | --- |
| 1,000 | 509 and 577 ms, 25 and 25 ms | 509 and 648 ms, 20 and 22 ms | 567 and 593 ms, 17 and 19 ms |
| 10,000 | 673 and 625 ms, 55 and 66 ms | 701 and 616 ms, 28 and 23 ms | 678 and 586 ms, 22 and 18 ms |
| 100,000 | 996 and 1,019 ms, 423 and 495 ms | 607 and 638 ms, 59 and 62 ms | 641 and 615 ms, 28 and 19 ms |
| 100,000, first after cold (1 capture) | 1,831 ms, 650 ms | 716 ms, 80 ms | not measured |

At 1,000 and 10,000 events the wall times do not differ beyond the noise. At 100,000 the old check cost about 0.4 s for each capture, and the new one is not visible in the wall time.

**Weak points.**
- **The work still grows with the store.** At 100,000 events the new sum takes about 15 ms warm instead of 197 ms, and a direct capture still does it twice: 30 to 45 ms of processor time more than with no check. R13 in the sense "does not grow" is still not met. Only the design in section 3 meets it.
- If all scopes together hold more than the quota of the capturing scope, both sums run. The capture then costs a little more than before. A scope near its own quota is always in this case. This case was tested for its result, not timed.
- The plain join is about four times faster than the old sum. I did not take it for the exact sum. The old form with `OFFSET 0` came with commit 4729179, which replaced a join. Its message gives no reason for this line, so I left it.
- "Cold" means: PostgreSQL's buffers were filled with other tables and the files of the database were dropped from the system's cache. The drive's own cache was not controlled.
- The host was loaded (25 to 32 on 32 cores). Buffer counts of whole captures come from late counters and are not used here.
- The rows were made by SQL, with one scope and small payloads.

## 3. The smallest design whose cost does not depend on the store (not built)

One row for each scope holds the bytes in use: a table `canonical.scope_usage (scope_id primary key, tenant_id, used_bytes bigint check (used_bytes >= 0))`. The check reads one row. The commit that changes bytes changes the row in the same transaction. All canonical commits of a tenant are ordered by one row lock, so the row adds no new waiting and the check in the commit stays exact.

**It needs a schema step.** Plain SQL is enough: create the table, grant the rights, and fill it by one `INSERT … SELECT` with the present sums. No existing row changes. The fill reads the store once. The step number and the archive format need their owner's decision.

**What each path must do.** The net change belongs in the same transaction as the rows.

| Path | Duty |
| --- | --- |
| Direct capture, note, author rendering, checkpoint, captured turn (`capture.py`) | Add `payload_bytes` of the new event |
| Correction and redaction copies (`lifecycle.py`, `_event` and `_coordination`) | Add the bytes of the replacement |
| Reservation for a pending replacement (`lifecycle_stage`) | Add `reserved_bytes` when it is stored; take them off when it is used or expires. Use and new event stand in one commit, so only the difference counts |
| Coordination records and new keys (`coordination.py`) | Add the bytes of both rows |
| Purge (`purge.py`, `_clean_fields`) | Take off the bytes of deleted events, coordination records and stages, and of keys set to 0, grouped by scope. Take them from the rows really changed (`RETURNING`), so that a repeated step takes nothing twice |
| Restriction, retraction, suppression, and a deletion before its purge | Nothing. The bytes count until the purge, as today |
| New scope | Insert a row with 0 |
| Restore and test restore | `pg_restore` loads rows with triggers off, so a trigger cannot keep the row. Recompute it after the load. `lifecycle_stage` is not in the archive, so the row must not simply be copied |
| Upgrade | The schema step fills it. The upgrade copy of the whole database carries it |
| Replay of the recovery log | Nothing extra if it uses the same commit functions; to be checked |

A check that compares the row with the full sums belongs in the integrity check and in every test of these paths. A wrong row would refuse captures or let a scope pass its quota without any other sign. That is the price of this design.

A smaller change with a schema step would be an index that holds scope and bytes. It would make the sum cheaper, but the cost would still grow.

## 4. What is now checked

| Test | What it checks |
| --- | --- |
| `test_increment16c8b_db.IndexSequenceCases.test_T145_e2_matches_survive_a_key_that_ends_at_any_step` | The clock passes the end of the key at each of its readings in turn, within a segment and between segments. All matches stay. If the key is really gone, the answer names what is missing. No renewal after the work bound |
| `test_increment16c8b_db.RetrievalCases.test_T145_a_renewed_key_releases_nothing_past_a_barrier_or_a_removed_right` | An embargo, a deletion or a narrowed session right is committed at the moment the key ends. The record is not released (D4 §§9.6, 13.2) |
| `test_increment16c7_db.CopiesThatEnd.test_ENC1_a_copy_that_ends_during_a_scan_…` | The same method for a vector scan: no row lost, none twice, nothing after a barrier, no renewal after the work bound |
| `test_capture`: `test_quota_is_the_scopes_own_whatever_another_scope_holds` | Another scope with 1 TiB changes no decision |
| `test_capture`: `test_quota_holds_for_captures_that_pass_the_first_check_together` | Two captures pass the first check together and there is room for one: exactly one is committed |
| `test_capture`: `test_quota_reads_no_record_of_an_event_while_there_is_room` | The statement for the usual case does not name the record table. This checks the text of the SQL, not a time |

**The code before this piece fails the new tests.** F9's code was run under them. Structural search: 36 cases fail; 31 of these lose matches or do not name the reason with a key that could be renewed, 5 with a key that is gone. Vector scan: 18 cases fail. The barrier test passes on the old code too, because the release check holds there as well.

**Old tests changed.** `test_index_e2` (`test_T142_missing_wrong_key…`) gave a false key a lease of 10^12 seconds, which PostgreSQL refuses as a timeout. It now gives 60 s. `test_quota` uses the new helper `room`; its checks are the same.

## 5. Runs

Over TCP, two processes at most, on 25 December 2026. Logs: `.dev/logs/boost/P8`.

| Module, whole | Result |
| --- | --- |
| `test_index_e2`, `test_index`, `test_increment10b_db`, `test_increment11a_db` | passed (23, 43, 53 and 90 tests; 1 skipped) |
| `test_increment16c8b_db`, with T145 at its size here | passed, 87 tests, 16 skipped |
| `test_capture`, `test_lifecycle`, `test_session_capture`, `test_coordination`, `test_increment16c5_db` | passed (27, 24, 39, 20 and 23 tests; 7 skipped) |
| `test_increment16c7_db` | passed, 14 tests, in the last run; see below for two earlier runs |

**Two failures on the way, in `test_increment16c7_db`.**
- `test_ENC1_cache_hit_expiry…` failed because of my new test. It stood in the same class, ran first and left records in the shared store. My test now has a class of its own.
- `HubProjectionReview.test_F16C7_01…` failed once: the rewrite of the key tables was refused, and the code then returns nothing by design. I did not change this code. Alone, the class passed 4 times on the old code and 4 times on the new code. I did not find what refused the rewrite. **The test can fail now and then under load.**

Not run: the whole suite, `test_search_waiting_db`, and tests that need a Unix socket. I wrote no test that needs one.

## 6. Mutants

12 new mutants, one block, prefix `p8_`. All fail at an intended assertion. `p8_quota_reads_every_record` first ended in a `ValueError` of the test; the test was corrected and it now fails at its assertion.
8 older mutants had their anchors moved to the changed code. All 8 fail at an assertion. `c10a_e2_wrong_key_looks_empty` first ended in the database error of the fixture named above.
6 more older mutants of the vector cache and the quota were run again. All fail; `c16c7_missing_decrypt_timing` ends in a `KeyError` and `i4_03_refusal_skips_publication` in an error, not at an assertion. I left these two.
`--check-anchors`: 2,429 definitions, 0 invalid.

## 7. Questions of the brief

- **Material findings.** F-T3-02 was right and is repaired, also in the vector route. F-T3-01 was right; the cost is now much smaller but still grows. Open: the ranking inputs and the waiting count (section 1), the hub test (section 5), the place of R13 (section 2). I launched no agent.
- **Realized results, null envelope.** I ran tests and timings on synthetic stores. No gate evidence. Examined: keys that end during the structural search and a vector scan; the quota sum with one scope up to 100,000 events. Not examined: real stores and drives, many scopes, a scope near its quota at full size (time), a store with many coordination records or keys, long payloads, long scans under load, replicas, and the design of section 3 beyond reading the code.
- **Variants.** Yes. At least these. Quota: three forms of the sum were measured (old, plain join, all scopes); the choice was by equal results first, then buffers. The measurement ran four times: two trial runs at 1,000 events, in which the store was not yet really cold, and the two shown. Key renewal: one design; no product change after a result except the merge onto F9. Tests: at least 8 corrections after seeing results (expected reasons, the start of the clock jumps, separate records, the moved class, one lease value, one assertion). The expected results come from D4, not from the product. The same generated data served for building and checking; nothing was held out.
- **Accepted D1 or D2 authority.** None was relied on for a consequential judgment. The work rests on D4 0.85 §§8.2, 9.6, 13.2 and 16 and on annex 6.32 R13. For R13 and the two findings I searched the boost reports and the review records in `workplans/active` of F9 by name. I found one tension: F-T3-01 itself (T3 report, Claude, AI; bound to R13; open), which asks whether R13 means "does not grow". I did not search the Git history or records outside the tree.

## 8. Changed files against F9 (SHA-256)

`capture.py` is also being changed by other pieces: here only `_quota` changed. In `index.py` only `renewing` and its call changed.

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `29637bf31dd8a61c316880ccfc7ee4d52c2eb6f6bd685937879f6cd42bf2dbfe` |
| `src/upms/capture.py` | `e3578e4552057518890a33d1cdaaebea65243b510a3fed5292a5006402a97a0b` |
| `src/upms/e2.py` | `4fa5c227804456a8d16e7050dc4806c66e82ad00dee92deeb125422b7ab1d088` |
| `src/upms/index.py` | `0a3e55d985a64bed52acd48be1f3cd7cea350f017abf69a79d328861eb230c72` |
| `src/upms/segment_cache.py` | `7b6a4ce6b60475625a28ec9ed73c88256085caca7871d0f3f53ba722805e5268` |
| `src/upms/similarity.py` | `af19d6c627c6686758f15d1783265e858cedb20446b22e40fe8f18db5438ea53` |
| `tests/review_mutants.py` | `aeb11b1e7af64e29eef071bba353e43d4f78a77cbd2fb70e663810e2e6a59124` |
| `tests/test_capture.py` | `5d440cbf406723add48e2eb5128f5775d992dc395834465fe78f8a6ef7658828` |
| `tests/test_increment16c7_db.py` | `bcb1351072e7b475b57a71df10d3f705c4d622121a6ee84d2e6f64fcc08bd506` |
| `tests/test_increment16c8b_db.py` | `f0116a569cecd1dce043aeb0cf8c31d92e62282e8a6e3a90c6e1457cc14b496b` |
| `tests/test_index_e2.py` | `a431afd4637e98231f6228d377f655dc2bf15620a63f2b15569328bf2795ba79` |
