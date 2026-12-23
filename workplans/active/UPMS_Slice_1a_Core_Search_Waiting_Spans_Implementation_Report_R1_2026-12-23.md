# Search waiting spans · Q1 R1 implementation report

23 December 2026 · SSDP 7.2.1 · Codex · Candidate repair of export `7235ea8`

The D4 0.85, evidence 1.89 and D1 F-46.3 reading hashes match D-209. The supplied D2 1.18 and core 6.34 match D-208. The review's code hashes match the repair inputs. This report supplies evidence for independent review.

## Findings and checks

| Finding | Repair and witness |
| --- | --- |
| F-SWS-01 | A completed owner no longer waits merely because a published segment retains its resume pointer. `test_two_default_embedding_batches_finish_the_scope` uses a note with 3 spans and 400 real vectors. The test authenticates both batches' stored vectors, sees the first pointer still present and the worker report no further work, then reads exact 0 at the normal recall cap. |
| F-SWS-02 | Removed the span-by-part SQL join before exact matching. Search uses the E1 and A deltas it already computes and aggregates them after the retrieval routes. It keeps exact indexing if only embedding runs out of time. The count ordinarily reads only the processor policy and exclusion rows. It takes the first 10 names by position and tie order and uses the database evaluation timestamp. |
| F-SWS-03 | An unaffordable self-service offer stays unconsumed and enters the ordinary checked build. That build makes the estimate again, checks all current scopes and commits the refusal and new offer on the same release path. If a fresh estimate is unavailable, it uses the request's own sizing when that alone requires escalation, or returns a checked `coverage_unavailable`. `test_spent_escalation_is_reestimated_and_reservation_refusal_survives_rebuild` spends the budget and withdraws A between assembly and commit. The rebuilt refusal carries B's estimate, has a content release and a right over B. |
| F-SWS-04 | A failed reservation is refunded once and remains a refusal across builds. The second branch of the same test spends the allowance after consumption, then withdraws A before the refusal commits. Both builds refuse and the ledger retains exactly the competing draw. |
| F-SWS-05 | The six `WaitingPublication` cases exercise the span cap, body cap, vector cap and failure paths that can split a record. Subsequent batches finish those cases, including a rendering cursor. APPEND retry and isolated REBUILD publication can leave a hole across batches. The filtered-neighbour test makes a later owner fail twice, publishes an incomplete rebuild, checks the exact count, checks `unknown` with a missing key, and recovers to zero after the successful retry. For a mixed original the count checks stored locator identities against the expected chunks. The overlapping-window test makes one published window cover bytes of another window that is still missing. Its two spans keep waiting. |
| F-SWS-06 | `test_Q4_8c` fixes the opaque tokens and identity sizes at the sizer. It still proves both sides of the recall boundary and compares the rebuilt offer to a fresh offer. The same case passed 40 consecutive runs. |
| F-SWS-07 | Cases cover current analysis, predecessor renderings, exclusions, filtered siblings, the native database clock, the original page bound, proposal and further-match citations, a pre-commit barrier, suppression fencing, position refusal accounting, budget-bound approvals and two-scope refusal limits. The register binds each edit to its case. |

This candidate closes the catalog gap raised in the first report. The covered owner catalog plus locators and deterministic chunking implement §§9.7 and 10.5. I found no new contradiction requiring owner action. Core 6.34 §14.2 and D2 1.18 §7 bound the existing work cap. I checked the F-46.3 reading and its counterarguments, D-209, the supplied parent texts, semantic history and the review disposition for tensions. The recorded orientation structure constraint remains open under D4 §22. The native issue tracker and Git history are outside this export.

## Timing

Ten calls per version in each cell, on the same store in one process. The pair order alternated, the class caps were the defaults, and the query vector was withheld for both sides as in the review. Other test runners stayed paused during timings. The latency includes the direct daemon reply and release accounting. Cells give hits out of 10 and median ms, old `baa56b5` → R1. Cloned sizes count the added spans. The target, template and fixture baseline were real. Other records, events, spans and E1/A catalog rows were cloned without segment bodies.

| Store and added spans | Orientation | Recall | Decision basis |
| --- | --- | --- | --- |
| clones 1,000 | 10 → 10 (247.5 → 251.2) | 10 → 10 (753.0 → 746.2) | 10 → 10 (744.2 → 770.8) |
| clones 3,000 | 10 → 10 (259.2 → 269.1) | 10 → 10 (1058.1 → 1065.9) | 10 → 10 (2059.7 → 2066.7) |
| clones 8,000 | 4 → 5 (296.6 → 299.4) | 10 → 10 (1107.0 → 1106.4) | 10 → 10 (2105.1 → 2105.1) |
| clones 15,000 | 0 → 0 (301.3 → 304.9) | 10 → 10 (1146.9 → 1142.4) | 10 → 10 (2147.2 → 2147.5) |
| clones 25,000 | 0 → 0 (305.6 → 296.8) | 10 → 10 (1243.5 → 1247.2) | 10 → 10 (2245.1 → 2246.3) |
| real 19,712 | 0 → 2 (327.0 → 325.1) | 10 → 10 (720.7 → 724.9) | 10 → 10 (732.8 → 727.3) |

**Pass** against the one-call allowance. The largest hit shortfall was 0 across the 15 cloned cells. The real fixture built 19,712 additional spans in 548.2 s with the normal workers and E5 model. The workers published 79 E1 bodies (9,043,983 stored bytes), 78 E2 bodies (14,272 bytes) and 78 A bodies (32,412,924 bytes). The source text and span assignments were synthetic. The normal capture and publication paths produced the catalog and bodies.

Count-only medians from three calls per version below. R0 is the count query in `7235ea8`. The R1 column excludes the coverage layout already paid for by retrieval. All measurement snapshots had zero waiting spans.

| Fixture spans | Eligibility ms | Reused E1/A layout ms | R0 count ms | R1 count ms |
| ---: | ---: | ---: | ---: | ---: |
| 1,002 | 33.64 | 3.04 | 65.59 | 0.56 |
| 5,002 | 114.16 | 14.75 | 217.77 | 1.12 |
| 10,002 | 257.03 | 28.47 | 393.29 | 1.77 |
| 20,002 | 431.51 | 78.96 | 966.24 | 3.23 |
| 40,002 | 852.73 | 180.23 | 3392.57 | 8.32 |
| 80,002 | 1695.29 | 426.56 | 10019.89 | 14.86 |
| 19,714 real | 168.09 | 51.80 | 544.07 | 4.52 |

- Cloned pairs load, 1/5/15 min, 11.91–12.48/12.53–12.93/13.25–13.56.
- Real pairs load, 1/5/15 min, 12.28/13.19/13.68.
- Cloned counts load, 1/5/15 min, 11.69–12.03/12.28–12.45/13.04–13.16.
- Real count load, 1/5/15 min, 12.28/13.19/13.68.

Raw samples are in `r1-clones.log`, `r1-count.log` and `r1-real.log`. The generated stores and mutant copies were removed. The timing window is recorded in `r1-timing-between.log`.

## Final tests

PostgreSQL 16.15, Unix sockets, `nice -n 19`, up to six concurrent test launchers. The test fixture reported zero real-host probes. Test counts include skips.

Across 30 modules, 959 tests passed and one was skipped. Logs use `r1-module-<module>.log`. The 40 separate stability calls are in `r1-q4-8c-40.log`. Both Unix-socket cases named in the review passed.

| Module | Run | Skipped | Result |
| --- | ---: | ---: | --- |
| `test_coordination` | 20 | 0 | OK |
| `test_increment11a` | 12 | 0 | OK |
| `test_increment11a_db` | 90 | 0 | OK |
| `test_increment11b_db` | 57 | 0 | OK |
| `test_increment11c_db` | 40 | 0 | OK |
| `test_increment11e_db` | 17 | 0 | OK |
| `test_increment11e_repair2_db` | 11 | 0 | OK |
| `test_increment11e_repair3_db` | 4 | 0 | OK |
| `test_increment11e_repair_db` | 19 | 0 | OK |
| `test_increment16b_db` | 24 | 0 | OK |
| `test_increment16c6a_db` | 69 | 0 | OK |
| `test_increment16c6b_db` | 18 | 0 | OK |
| `test_increment16c6c` | 10 | 0 | OK |
| `test_increment16c6c_db` | 83 | 0 | OK |
| `test_increment16c7_db` | 13 | 0 | OK |
| `test_increment16c8a_db` | 32 | 0 | OK |
| `test_increment16c8b_db` | 88 | 0 | OK |
| `test_increment16c8c_db` | 22 | 0 | OK |
| `test_increment16c8d_db` | 10 | 0 | OK |
| `test_increment16c8e_db` | 13 | 0 | OK |
| `test_increment16c8f_db` | 17 | 1 | OK |
| `test_increment16c_db` | 24 | 0 | OK |
| `test_index_e2` | 23 | 0 | OK |
| `test_release` | 13 | 0 | OK |
| `test_restore` | 41 | 0 | OK |
| `test_search_waiting_db` | 34 | 0 | OK |
| `test_skeleton` | 38 | 0 | OK |
| `test_study_kstar` | 20 | 0 | OK |
| `test_upgrade_matrix_db` | 5 | 0 | OK |
| `test_write_tap` | 93 | 0 | OK |

Skips

- test_X31_d_second_kernel_uid_is_refused_before_authentication (tests.test_increment16c8f_db.PeerUidProcesses.test_X31_d_second_kernel_uid_is_refused_before_authentication) 'X31(d) second kernel UID cannot run in this host namespace'

## Mutants

`r1-module-test_search_waiting_db.log` is the unmutated control for the new and D-209 edits. The 16c8b module is the unmutated control for its moved allowance edit. Each mutant ran alone against its named case on a fresh PostgreSQL fixture.

| Register entries | Run | Rejected by named assertion |
| --- | ---: | ---: |
| R1 review and refusal variants | 16 | 16 |
| Rebound D-209 variants | 9 | 9 |
| Rebound 16c8b allowance variant | 1 | 1 |

The first r15 edit caused a lookup error and did not count as a rejection. It was replaced by an edit that counts the later span while keeping the result well formed. The first unreadable-span edit also errored. Its replacement supplies the commit dates the count needs. The name-every-span edit failed the 11-span assertion. Its page-less larger cases produced errors. Logs are `r1-mutants-new.log`, `r1-mutants-remapped.log`, `r1-mutant-unreadable-final.log` and the register IDs with `.log`.

- r09 has no effect on the exercised search path. A real barrier already marks the held right fenced before the duplicate epoch guard. The pre-commit case requires the rebuild.
- r05 was the repair itself. The inverse edit restores the old permanent unknown.
- r17 was rejected by the reviewer’s wider controls. r06 was an invalid edit and r06b was already rejected.

## Scope and choices

The material findings are the seven rows and the timing and regression outcomes above. No agents were launched. The tools ran and reviewed realized engineering measurements for this repair and produced evidence for its independent review. The envelope covers synthetic PostgreSQL data, real worker publication and release boundaries, the supplied code and specifications, warm paired direct calls and the listed modules. Cold caches, mixed production traffic, fitted estimates, full merged-suite qualification and the known quoted-fence chunker defect lie outside these results. The latter belongs to the separate chunker repair.

I reused the per-snapshot deltas, gave retrieval priority over the count, and used exact chunk identities for the exceptional mixed originals. The tests cover fresh estimates with a fixture predictor. R1 uses the existing schema, ratified caps and existing chunker. The owner tool has no pin for a changed file. D4 permits `unknown` when a deadline or unreadable part prevents an exact count. Orientation can still return a recovery at its existing structure limit.

Four source variants were exercised or timed in this turn. The pre-change `baa56b5` was the search comparison, `7235ea8` supplied the original SQL count comparison, and two successive R1 implementations ran. The second R1 limited locator scans to parts that can contain the mixed revisions. The selection criterion was the accepted waiting-span rule and the brief’s paired hit test, with no corpus fitting or held-out selection. The register campaign used 26 distinct single changes with one extra trial each for r15 and the unreadable-span edit. Harness revisions corrected the worker receipt read, selected only the clock test’s own span, and isolated the partial rebuild from other tests’ records. The real-body benchmark also corrected its first receipt assertion before the timed build. Earlier run logs preserve those failures.

## SHA-256

| File | Export | R1 |
| --- | --- | --- |
| `src/upms/search.py` | `9c5d1de89e46206fd3d1b87ef78d4767cc7312308f8731c11fc2ef3cf0bad9dd` | `4a882740ea03dd8e09face30a1da44e17ff0c5379933cad0ae44bc764de5f0fb` |
| `src/upms/escalation.py` | `924e30ed2bf97d69caeb186de417c858315f69722951e96409a34b3efc7cacf4` | `b0d0adbfb2af0a597b87ff2b1fcb20cb235607a72bd3adafbceb022cb3f80dc3` |
| `tests/test_search_waiting_db.py` | `af76c9c81b214012364c1f29008a3e82b29668b4f1bb1ce1381060c1ea8d45bc` | `1380a0eaabbd47983b7c002100257fa78c91f880763af34225ca979e3ca3160f` |
| `tests/review_mutants.py` | `6b78fabea6468c06cd50071c9002ecba7c555fed46c8fd912cfd3b45c5aa09f5` | `2f5ce87914643c3df7a3d5123a45f1b826cefc9b50f6cd3c3c74e8d84e85aeb7` |
| `tests/test_increment16c8a_db.py` | `effdf497bb7d0a23f4a250b08ce9429c18f79528199eec08cdab8d3b88d324b7` | `22680addb39ac7c2929c5b91e464ca1970ce1720d049b3f262fbdbfe307f12ea` |
