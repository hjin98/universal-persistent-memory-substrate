# Search waiting spans and index rebuild · Q1 R2

23 December 2026 · SSDP 7.2.1 · Codex · repair of the export after `6100052`

D-209 binds D4 0.85, evidence 1.89 and the D1 F-46.3 reading. Their file hashes match. I checked both dispositions and reproduced the rebuild defect before editing its implementation. The work is for independent recheck.

## Findings and checks

| Finding | Change and witness |
| --- | --- |
| F-SWSR1-01 | Search projects the known counts from the eligibility snapshot and coverage deltas even when retrieval uses its cap. Only a mixed original's locator work runs under the remaining deadline. `test_waiting_counts_survive_spent_route_cap` spends real engine time in the query-vector route over one and two scopes. `test_spent_route_cap_stops_only_locator_count` proves that indexing stays exact when the mixed embedding count stops. |
| F-SWSR1-02 | A rebuild checks its own staged coverage from the start of the cut before it can publish. When A publishes with a recorded hole, it keeps old parts that can contain the record. In `test_index_rebuild_db`, R1 lost chunks 0–2 when the append crossed the cut and chunks 0–5 when it ended inside the cut, in both A versions. E1 and E2 also lost the rebuilt coverage mark. The two lasting-failure cases lost the old prefix on R1. The repaired cases read the stored bodies and the public waiting count. The interleaving tests recreate the coordinator before finishing the rebuild. |
| F-SWSR1-03 | The checked build re-estimates and tries to reserve the fresh budget. For a still-live offer, consumption and reservation share a transaction. For a race after consumption, a short reservation is returned. An identical unaffordable follow-up binds its approval to the original plan and the fresh budget. Without an estimate the checked envelope offers the ordinary plan reissue with the same task. The spent-offer, fresh-reservation, plain-search and epoch tests exercise those paths. |
| F-SWSR1-04 | Mixed-record counting checks the clock as each chunk is returned and once before accepting the result. The locator-loop test observes the stop in both the vector and chunk loops. One in-flight authenticated read, decrypt or chunk-generator step can finish before control returns to the loop. |
| F-SWSR1-05 | The register and cases cover locator custody, representation and version, filtered siblings, missing bodies, a stopped locator count, scope epochs, and the offer lifecycle. The special branch for `embedding_input_too_long` is gone. Its exclusion marker still counts. A continuation alone no longer triggers locator work when the entire record waits. Its prefix still participates in a mixed-record count. The overlapping-window and pointer-only tests cover those cases. |

## Rebuild rule and limits

Use the seek point to find work. Before declaring the batch set complete, check from the start of the cut against the staged ranges for its version and key, including the current output. A cursor and an empty retry list cannot establish coverage. Scheduling and batch selection use the same fallback, so the job can find a missing span behind the cursor. Publication may account for an uncovered span as a hole only under the existing repeated and isolated failure rule. The transaction checks those retry rows again after writing its own failure records.

A completed A owner has every chunk from the start of that rebuild's stream through the owner's end. The worker resumes only from continuations of the set it is building. An append can finish a separate published stream and delete a shared retry entry. Coverage certification uses the rebuild's stream. On a partial A swap, the old parts for a hole's revision stay published, including a part whose only receipt for that revision is a pointer. Parts past the cut also stay. The next successful retry can use the surviving prefix. In E1 and E2, a qualified hole follows the existing delta and retry path. Merge copies surviving A locators and leaves open pointer parts alone. The exact-tier merge keeps its inputs if a replacement fails.

The publication transaction checks the barrier, incumbent catalog, staged identities and key state before switching. A stale attempt leaves the incumbent in service. Restart reads the same receipts from PostgreSQL. A key rotation still waits for both exact tiers under the target key. An incumbent append invalidates readiness of its rotated tier, and a barrier invalidates an earlier stage. A recorded isolated hole can let an ordinary rebuild finish with exact coverage reporting. A full outage, a failure without a readable-stage witness, or an incomplete key rotation can keep the incumbent in service pending recovery.

On a previously damaged store the search count can detect a missing catalog mark. A surviving suffix with a complete mark can make the missing prefix invisible to normal search, scheduling and segment integrity checks. An idle append can leave either loss in place. A successful explicit `upms rebuild --tier A` for the served version reconstructs vectors from fidelity data. This was an index custody defect. The repair uses the existing ranges, continuations and retry rows.

## Changed paths

| File | Before SHA-256 | R2 SHA-256 |
| --- | --- | --- |
| `src/upms/search.py` | `4a882740ea03dd8e09face30a1da44e17ff0c5379933cad0ae44bc764de5f0fb` | `fdcb805d1870e2b887ab1b60a46902ae2a05ee0f725b77061ae1895c0e3e49f0` |
| `src/upms/escalation.py` | `b0d0adbfb2af0a597b87ff2b1fcb20cb235607a72bd3adafbceb022cb3f80dc3` | `1bd186f98746c138e37bb85c15b0af63ce5d3ea76f1a09270e1d3ecb8167d92f` |
| `src/upms/index_jobs.py` | `a176aae5e13da5c1abd4710900e4b8f356b505b6bff93130b41e236b3576f8e8` | `4e320721bfda8e4c4f69ceef0dba79f0fbd8f3df1cdbaa01df51b5c3e8780b21` |
| `tests/test_search_waiting_db.py` | `1380a0eaabbd47983b7c002100257fa78c91f880763af34225ca979e3ca3160f` | `eadb0c40d204d931c78cd7d4356c9d07ca0a79c4885ba7f5fa94a4c3b31843f8` |
| `tests/review_mutants.py` | `2dc1a5f857eb6c68429295db96eeedcacf65ac7889803778a000b94fe2c1fcf3` | `27796697280c67220aed568a222226a489e1e79b6300dbab53a7b3740d8caca1` |
| `tests/test_index_rebuild_db.py` | New | `f04b15b7294759b2d7d08ce1ffcad9199a897ac4b06a62920a8ecf7418657cc1` |

The owner tool has no matching file digest pin for these paths.

## Timings

Old is `baa56b5`. R1 is the search code reviewed at `8d7543a`. Each engine took turns on the same fixture in each cell at the class caps. Hits mean the target was returned in the exact group. Cells give hits and calls, median wall time in ms, then indexing and embedding statuses. **E** means exact, **U** unknown, **B** lower bound, **L** a legacy per-scope number without status, **N** a legacy list, **—** a number was unstated, and **Ø** the response had no result body. A letter followed by a count gives the number of calls with that status.

### Cloned stores

The added records and segment catalog were cloned without bodies. The query vector was withheld. The measured cells ran with no other R2 tests active and a one-minute host load of 5.0–6.4. The captured-store case mistakenly followed the clones in the same test class on the first attempt. I stopped it before its first timing and gave it a fresh fixture. The raw cloned results are in `r2-timing.log`.

| Store | Class | Old | R1 | R2 |
| --- | --- | --- | --- | --- |
| clones 3000 | orientation | 20/20, 242, —/L | 20/20, 249, U/U | 20/20, 260, E/E |
| clones 5000 | orientation | 20/20, 257, —/L | 20/20, 262, U/U | 20/20, 270, E/E |
| clones 6500 | orientation | 20/20, 274, —/L | 20/20, 276, U/U | 20/20, 282, E/E |
| clones 8000 | orientation | 11/20, 281, —/L | 16/20, 287, U/U | 15/20, 289, E/E |
| clones 25000 | recall | 10/10, 1200, —/L | 10/10, 1196, U/U | 10/10, 1240, E/E |
| clones 25000 | decision_basis | 10/10, 2198, —/L | 10/10, 2202, U/U | 10/10, 2250, E/E |
| clones 40000 | recall | 10/10, 1351, —/L | 10/10, 1355, U/U | 10/10, 1387, E/E |
| clones 40000 | decision_basis | 10/10, 2340, —/L | 10/10, 2360, U/U | 10/10, 2382, E/E |
| clones 60000 | recall | 0/10, 1369, —/L | 0/10, 1369, U/U | 0/10, 1354, U/U |
| clones 60000 | decision_basis | 10/10, 2574, —/L | 10/10, 2575, U/U | 10/10, 2634, E/E |

R2 met the hit-rate measure in all ten cloned cells. At 60,000 spans in recall, the eligibility scan stopped before fixing the population, so both R2 counts were unknown. R1 also dropped counts when eligibility was established and the engine cap expired by the time it reached the waiting-count step.

### Captured stores

The fixture used normal capture and publication for E1, E2 and A. For background text it supplied fixed random unit vectors, while the target and any requested query vector used the pinned model. The timed cells ran apart from the regression and mutation runs. The one-minute load during the cells ranged from 7.6 to 12.7. The raw results are in `r2-timing-real.log`.

| Store | Class | Old | R1 | R2 |
| --- | --- | --- | --- | --- |
| real 2560+300 waiting, vector | orientation | 10/10, 257, —/L | 10/10, 260, U/U | 10/10, 260, E/E |
| real 2560+300 waiting, vector | recall | 10/10, 522, N/L | 10/10, 515, E/E | 10/10, 515, E/E |
| real 2560+300 waiting, vector | decision_basis | 10/10, 515, N/L | 10/10, 518, E/E | 10/10, 514, E/E |
| real 5120, vector | orientation | 10/10, 244, —/— | 10/10, 249, U/U | 10/10, 245, E/E |
| real 5120, no vector | orientation | 10/10, 253, N9 —1/— | 10/10, 254, U9 B1/U | 10/10, 253, E/E |
| real 10240, vector | orientation | 10/10, 275, —/— | 10/10, 279, U/U | 10/10, 273, E/E |
| real 10240, vector | recall | 10/10, 491, N/— | 10/10, 494, E/E | 10/10, 496, E/E |
| real 10240, no vector | orientation | 10/10, 277, —/— | 10/10, 276, U/U | 10/10, 276, E/E |
| real 20224, vector | orientation | 0/10, 328, —/— | 0/10, 327, U/U | 0/10, 330, E/E |
| real 20224, vector | recall | 10/10, 931, N/— | 10/10, 947, U1 E9/U1 E9 | 10/10, 952, E/E |
| real 20224, vector | decision_basis | 10/10, 936, N/— | 10/10, 936, E/E | 10/10, 931, E/E |
| real 20224, no vector | orientation | 0/10, 329, —/— | 0/10, 329, U/U | 0/10, 339, E/E |
| real 20224, no vector | recall | 10/10, 780, N/— | 10/10, 789, E/E | 10/10, 778, E/E |
| real 20224+300 waiting, vector | orientation | 0/10, 342, —/L | 0/10, 336, U/U | 0/10, 348, E8 U2/E8 U2 |
| real 20224+300 waiting, vector | recall | 10/10, 1090, —/L | 10/10, 1102, U/U | 10/10, 1106, E/E |
| real 20224+300 waiting, vector | decision_basis | 10/10, 1325, N/L | 10/10, 1289, E/E | 10/10, 1290, E/E |

R2 found the target at least as often as old in every cell across both fixtures, with 300 calls per engine. Each exact R2 number in the captured cells was 0 with a fully published fixture or 300 with the late spans. The only captured R2 unknowns were both numbers in two orientation calls at 20,224 plus 300 waiting. Both calls logged population stops under the cap. None of the timed R2 unknowns arose after eligibility was established. The mixed-record tests separately cover an unknown embedding number when a required locator scan stops or its source is unavailable.

## Random histories

I ran seeds 1–20 in each configuration for 60 steps per configuration. The oracle re-cut canonical text and read authenticated stored locators. It also compared the aggregate status, age and named spans. IDs can differ on a rerun, so a seed fixes the operation draws and leaves the ID order variable.

| Configuration | Seeds | Per-scope numbers checked | Exact | Unknown with an injected fault | Wrong | Later pages checked |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 20 | 6,392 | 6,392 | 0 | 0 | 398 |
| 2 | 20 | 5,436 | 5,378 | 58 | 0 | 159 |

All 58 unknowns were embedding numbers. A further 33 continuations were refused with `search_projection_changed`. Logs are named `r2-walk-1.log` through `r2-walk-20.log`.

Six additional V2 mixed-record histories checked 2,880 per-scope numbers. All were exact and correct. They exercised 455 locator counts across 592 record examinations. The first seed 2 run stopped on an expired lease in the oracle. Its rerun used a fresh oracle lease. Logs are named `r2-mixed-1.log` through `r2-mixed-6.log` and `r2-mixed-2-initial.log`.

## Final regression tests

PostgreSQL 16.15 over Unix sockets, with up to eight test launchers at `nice -n 19`. The final code ran **1,337 tests across 43 modules**, with **two skips and zero failures or errors**. The incumbent-retention and overlapping-window cases passed on rerun. The study sandbox case passed when it used the physical scratch path. The offsite authenticated-log socket case passed.

| Module | Run | Skip | Module | Run | Skip |
| --- | ---: | ---: | --- | ---: | ---: |
| `test_coordination` | 20 | 0 | `test_increment16c8b_db` | 88 | 0 |
| `test_daemon` | 34 | 0 | `test_increment16c8c_db` | 22 | 0 |
| `test_deletion` | 38 | 0 | `test_increment16c8d_db` | 10 | 0 |
| `test_increment10b` | 18 | 0 | `test_increment16c8e_db` | 13 | 0 |
| `test_increment10b_db` | 37 | 0 | `test_increment16c8f_db` | 17 | 1 |
| `test_increment11a` | 12 | 0 | `test_increment16c_db` | 24 | 0 |
| `test_increment11a_db` | 90 | 0 | `test_index` | 42 | 0 |
| `test_increment11b_db` | 57 | 0 | `test_index_e2` | 23 | 0 |
| `test_increment11c_db` | 40 | 0 | `test_index_rebuild_db` | 8 | 0 |
| `test_increment11e_db` | 17 | 0 | `test_keys` | 24 | 0 |
| `test_increment11e_repair2_db` | 11 | 0 | `test_lifecycle` | 24 | 0 |
| `test_increment11e_repair3_db` | 4 | 0 | `test_release` | 13 | 0 |
| `test_increment11e_repair_db` | 19 | 0 | `test_restore` | 41 | 0 |
| `test_increment16b` | 38 | 1 | `test_search_waiting_db` | 43 | 0 |
| `test_increment16b_db` | 24 | 0 | `test_serving_exclusion_db` | 16 | 0 |
| `test_increment16c5_db` | 21 | 0 | `test_session_capture` | 39 | 0 |
| `test_increment16c6a_db` | 69 | 0 | `test_skeleton` | 38 | 0 |
| `test_increment16c6b_db` | 18 | 0 | `test_study_kstar` | 20 | 0 |
| `test_increment16c6c` | 10 | 0 | `test_study_plant` | 29 | 0 |
| `test_increment16c6c_db` | 83 | 0 | `test_upgrade_matrix_db` | 5 | 0 |
| `test_increment16c7_db` | 13 | 0 | `test_write_tap` | 93 | 0 |
| `test_increment16c8a_db` | 32 | 0 |  | |  |

- `test_profile_egress_counts_denied_abi_even_when_parent_consumes_child_status` skipped the compatibility ABI subcase because its syscall could not reach the guard on this host.
- `test_X31_d_second_kernel_uid_is_refused_before_authentication` skipped because the host namespace could not run a second kernel UID.

Module logs are named `r2-module-<module>.log` and `r2-final-<module>.log` for reruns. The final counts are in `r2-module-summary.log`.

## Mutants

| Selections | Rejected by intended cases | Matched controls |
| --- | ---: | ---: |
| R2 search and rebuild edits | 23 of 23 | 23 passed |
| Selected R1 refusal and continuation edits | 3 of 3 | 3 passed |
| Earlier edits whose source anchors moved | 5 of 5 | 5 passed |

Each selection ran its named tests on fresh fixtures in each arm, 35 tests per arm across the selections. The rendering mutant requires a part containing both the original and rendering, so the final fixture authenticates both locators in the same part. The seek-only mutant left three vectors missing with an exact 0 after the append crossed the cut. It left all six missing with an exact 1 when the append ended inside the cut. The two older stale search anchors `c11a_r16_reached_before_read` and `c11e_position_uses_commit_head` were already stale in the input and lay outside these selections. See `r2-mutation-summary.log`, the `r2-control-*.log` and `r2-mutant-*.log` pairs, and `r2-rebuild-red.log`.

## Scope and choices

I ran and reviewed realized results on disposable PostgreSQL 16 stores. The findings above include the tool results. I launched no agents. I treated lost vectors, wrong coverage, wrong budget or release behavior, and a hit shortfall beyond the disposition's allowance as material. Production stores, predictor fit, ranking quality, workload qualification and the merged full suite were outside this run. The evidence is for this implementation recheck.

I chose a full-cut fallback over rebuild-private retry state, because the staged ranges already record what the rebuild owns. I used the original plan reference for repeat refusals and for the ordinary follow-up. The production limits come from the existing contract. The fixture lowers caps to force stops. In the timing cells it uses the normal class caps and the same fixture for all three engines.

The timed variants were old, R1 and R2. I read Claude's trial as a hint. I tested three successive R2 rebuild implementations, including a correction to a publication variable binding and the narrowing of old-part retention to A after the existing E1 hole test failed. I refined the rendering fixture after its first mutant survived and corrected fixture cleanup and the epoch test hook. These checks used the same correctness criteria throughout. Forced mutants are separate controls. The runs used synthetic fixtures without model fitting.

I checked the relevant D1 reading, D2 cap rules, owner records, the recheck and semantic history for tensions. Sol raised F-080-01 against D4 0.80's reading of F-46.3. The owner settled it in D-209. The orientation structure limit remains a separate D3 question. Git history and native issue records were outside the export. I found no new contradiction requiring a Serious Challenge.
