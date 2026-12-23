# Search waiting spans and release accounting

22–23 December 2026 · SSDP 7.2.1 · Implementation candidate from the disposable `baa56b5` export. The D4 0.85, evidence 1.89 and D1 F-46.3 reading hashes matched the owner ratification. This report is implementation evidence for independent review. [D-209](UPMS_Owner_Ratification_D4_0_85_Evidence_1_89_2026-12-22.md)

## SERIOUS CHALLENGE for the D4 owner

D4 §10.5 and R-46 count a span when any of its bytes belong to an unpublished chunk. Under §9.7, a configuration-2 chunk can cross canonical spans. The A worker records a vector's owner from the first span it crosses. The published catalog records completed owners and partial-owner cursors. It cannot identify every later span crossed by an unpublished chunk. The PostgreSQL witness `test_partial_multispan_vector_catalog_cannot_establish_embedding_count` publishes a vector crossing spans 0 and 1 while only span 0 appears in the coverage catalog. Counting span 1 from that catalog alone would be false. In a scope with a partly published multi-span original, search reports the embedding count and age as unknown when the catalog cannot establish them. The exact count for that case needs a representation of coverage across spans or reconstruction from the payload and chunker. No schema work was undertaken.

## Changes

- [Search](../../src/upms/search.py) counts against canonical span rows and published E1 and A coverage at the evaluation snapshot, before candidate windows are cut. A deadline-bounded query uses the existing schema and work budget. It returns counts, oldest ages and up to ten names per kind per scope. The answer shows up to ten newest names overall per kind. Context retrieval skips this search-only aggregation. The text uses the established scopes for lower bounds and adds the embedding names beside absence.
- [Delivery](../../src/upms/delivery.py) and [release](../../src/upms/release.py) use one checked release for population-based search pages, recoveries and estimates. All effective scopes are on its right. A changed check rebuilds the answer. The release row and charge commit together, including a structure-only page. An excerpt keeps its actual byte range when the same span is also named. [Escalation](../../src/upms/escalation.py) creates a search approval reference in that transaction. [The direct CLI](../../src/upms/cli.py) sends a fenced envelope even when it has no body.
- The named T159 test keeps its original assertions. The expected failure and its explanatory comment were removed. The related tests now check the new waiting fields and the rights on search recovery envelopes. The owner tool has no source pin on a changed file.

## Evidence cases

The [case harness](../../tests/test_search_waiting_db.py) reads E0 and the fixture's published coverage receipts independently of the product query. The two-scope fixture uses PostgreSQL 16.15, retrieval configuration 2, and real index workers. It sets known commit dates and the evaluation clock and selects publication inputs. Session structure limits are 2,500, 6,000, and 12,000 reference tokens by class, plus 600 per additional scope. The class and sizing probes use fixture limits and fixed opaque token sizes to reach their required boundaries.

| Part | Result | Test and state checked |
| --- | --- | --- |
| Q4-7(a) | met | `test_Q4_7a`. Counts at 0, 1, 10, 11, 300 and 10,289, including tied commit positions. The 9,989 older additions change the totals without changing the selected names or oldest ages. |
| Q4-7(b) | met | `test_Q4_7b`. All four direct classes and an MCP orientation page with calibrated fixture room. Distinct lists and a rendering with its original vector already published. |
| Q4-7(c) | met | `test_Q4_7c`. The query vector runs, the exact group is empty, and absence includes “10 of 26.” |
| Q4-7(d) | met | `test_Q4_7d`. Embargoed and time-filtered input leaves two completed answers' waiting summaries equal. |
| Q4-7(e) | met | `test_Q4_7e`. One unknown scope, both unknown, the work cap after both counts, and a known zero beside an unknown scope. |
| Q4-7(f) | met | `test_Q4_7f`. The empty processor list leaves pending spans counted and labeled. |
| Q4-8(a) | met | `test_Q4_8a`. The recorded spans match the names and citations, including the answer with names alone. |
| Q4-8(b) | met | `test_Q4_8b`. Scoped read is withdrawn after assembly with known and unknown counts. Two builds and the fresh answer agree after withdrawal. |
| Q4-8(c) | met | `test_Q4_8c`. The same withdrawal moves the recovery from decision basis to recall, matching a fresh recovery within the re-issue sizing margin. |
| Q4-8(d) | met | `test_Q4_8d`. A real deletion fences the five answer forms and the unknown-scope repeat. The MCP server and daemon handler run in-process with a transport tap that sees only `release_revoked`. Each release gets a revoked control. |
| Q4-8(e) | met | `test_Q4_8e`. E1 and A publications update page and later-window counts. A publication that changes the proposals prevents reproduction. |
| Q4-8(f) | met | `test_Q4_8f`. One name fewer would fit. The answer instead sends the page-over-limits envelope under the fixed name limit. |
| Q4-8(g) | met | `test_Q4_8g` and `test_Q4_8g_crash_after_every_search_commit`. Scope withdrawal, independent token counts and two callers sharing one remaining page. A forked daemon handler is killed after each of the five observed commits through send completion. The release and its draw-down survive together. |
| Q4-8(h) | met | `test_Q4_8h`. Withdrawal causes a new estimate equal to the fresh answer without A. |

CM-8 covers the stalled and failed size-only commits for a write acknowledgement, a spent non-search read and a request-only search refusal. The write retry verifies the same stored outcome and result. Q4-4 and Q4-7(c) cover C-10.4-4. Q4-7 and Q4-8 cover C-10.5-10 and the Q4-7 text checks cover C-10.5-15. C-10.10-5 follows evidence 1.89 through T17, V-49 and Q4-8(g). CM-8 and Q4-8 exercise the C-13.1-7 accounting routes. For F-085-05, `test_F085_05_partial_estimate_is_recorded_as_exposure` observes the real MCP sender's partial output and process exit over a Unix socket. Its empty-span release is still covered by the session group's exposure history.

## Timing

PostgreSQL 16.15. Median elapsed milliseconds from three same-fixture calls per cell. The fixture used one matching record, a separate 300-span record and then one with 9,700 more spans, under the production 2-second decision-basis engine cap. End-to-end times include the release transactions and delivery.

| Waiting spans | Export | Candidate |
| --- | ---: | ---: |
| 0 | 90.1 | 95.2 |
| 300 | 406.3 | 416.1 |
| 10,000 | 2085.6 | 2086.4 |

At 300 the export returned only `page_over_limits` and the candidate delivered a page. At 10,000 both returned budget-limited pages. The [samples](../../scratch/logs/timing-context-final.log) include every measurement.

## D4 0.78 read-only checks

- §9.7 is partial. [`chunks._structure`](../../src/upms/chunks.py) recognizes the unquoted fence tested in [`PinnedModel.test_CH1_regions_sections_citations_and_determinism`](../../tests/test_increment10b.py). The [quoted-fence probe](../../scratch/logs/inspect-078.log) gave one ordinary region where the contract requires a separate fenced region.
- §14.4 follows the lost-text rule. [`RestoreResolution.prepare`](../../src/upms/restore.py) refuses re-issue before disposition, [the CLI](../../src/upms/cli.py) states what setting aside does, and [`test_F09_missing_replacement_can_be_set_aside`](../../tests/test_increment16c5_round1.py) checks correction and redaction.

## Findings, scope and variants

The material findings are the A-catalog gap and the quoted-fence mismatch. Orientation fixtures needed recovery or a calibrated test page. Regression testing exposed a duplicate span range, and call-site inspection found extra aggregation in context retrieval. Both candidate defects have regression coverage. The anchor audit found three historical definitions already invalid in the export and no newly invalid definitions among the 282 historical definitions targeting changed source. [Anchor audit](../../scratch/logs/d209-final-anchors.log)

No agents were launched. The evidence covers the synthetic PostgreSQL retrieval, publication, release transactions, two-scope read changes, process exits and bounded timings described above. It leaves production load and latency qualification, actual trained estimates, cross-family review, and the rest of the merged suite to their own evidence. Owner acceptance remains a separate gate.

Eight product snapshots were exercised locally. The lineage runs from the export through the initial count and release change, CLI and scope-check corrections, the A-coverage guard, plan finalization, exact citation accounting, the excerpt-range repair and the search-only guard for the shared retrieval engine. The ratified behavior and retained regressions determined which changes stayed. The mutant runs exercised 44 distinct D-209 edit sets for 37 behaviors, including seven superseded edits, plus three older Q4-4 edits. Anchor moves and direct failure of the named oracle determined which mutant definitions stayed. The timing uses one fixture family and does not select a limit.

## Verification runs

| Run | Tests | Skips | Result |
| --- | ---: | ---: | --- |
| [D-209 evidence and context isolation](../../scratch/logs/search-context-final.log) | 22 | 0 | OK |
| [T159 and CM-8 at the final source](../../scratch/logs/shipped-t159-cm8.log) | 2 | 0 | OK |
| [T17 accounting and T159 before context isolation](../../scratch/logs/final-t17-t159.log) | 9 | 0 | OK |
| [Release-range and orientation regressions](../../scratch/logs/reg-final-range-tap.log) | 5 | 0 | OK |
| [Final benchmark](../../scratch/logs/timing-context-final.log) | 1 | 0 | OK |
| [Mutant launcher](../../scratch/logs/reg-launcher-final.log) | 5 | 0 | OK |
| [`test_archive_ops`](../../scratch/logs/final-test_archive_ops.log) | 32 | 0 | OK |
| [`test_coordination`](../../scratch/logs/final-exact-short-test_coordination.log) | 20 | 0 | OK |
| [`test_daemon`](../../scratch/logs/final-exact-short-test_daemon.log) | 34 | 0 | OK |
| [`test_deletion`](../../scratch/logs/final-exact-short-test_deletion.log) | 38 | 0 | OK |
| [`test_increment10b`](../../scratch/logs/final-exact-short-test_increment10b.log) | 18 | 0 | OK |
| [`test_increment10b_db`](../../scratch/logs/final-exact-tail-test_increment10b_db.log) | 37 | 0 | OK |
| [`test_increment11a`](../../scratch/logs/final-exact-short-test_increment11a.log) | 12 | 0 | OK |
| [`test_increment11a_db`](../../scratch/logs/final-exact-test_increment11a_db.log) | 90 | 0 | OK |
| [`test_increment11b_db`](../../scratch/logs/final-exact-test_increment11b_db.log) | 57 | 0 | OK |
| [`test_increment11c_db`](../../scratch/logs/final-exact-tail-test_increment11c_db.log) | 40 | 0 | OK |
| [`test_increment11e_db`](../../scratch/logs/final-shipped-test_increment11e_db.log) | 17 | 0 | OK |
| [`test_increment11e_repair2_db`](../../scratch/logs/final-shipped-test_increment11e_repair2_db.log) | 11 | 0 | OK |
| [`test_increment11e_repair3_db`](../../scratch/logs/final-exact-short-test_increment11e_repair3_db.log) | 4 | 0 | OK |
| [`test_increment11e_repair_db`](../../scratch/logs/final-shipped-test_increment11e_repair_db.log) | 19 | 0 | OK |
| [`test_increment16b`](../../scratch/logs/final-exact-short-test_increment16b.log) | 38 | 1 | OK (skipped=1) |
| [`test_increment16b_db`](../../scratch/logs/final-more-test_increment16b_db.log) | 24 | 0 | OK |
| [`test_increment16c5_db`](../../scratch/logs/final-exact-test_increment16c5_db.log) | 21 | 0 | OK |
| [`test_increment16c5_round1`](../../scratch/logs/final-exact-tail-test_increment16c5_round1.log) | 12 | 0 | OK |
| [`test_increment16c5_round2`](../../scratch/logs/final-exact-tail-test_increment16c5_round2.log) | 8 | 0 | OK |
| [`test_increment16c6a_db`](../../scratch/logs/final-exact-test_increment16c6a_db.log) | 69 | 0 | OK |
| [`test_increment16c6b_db`](../../scratch/logs/final-more-test_increment16c6b_db.log) | 18 | 0 | OK |
| [`test_increment16c6c`](../../scratch/logs/final-exact-short-test_increment16c6c.log) | 10 | 0 | OK |
| [`test_increment16c6c_db`](../../scratch/logs/final-shipped-test_increment16c6c_db.log) | 83 | 0 | OK |
| [`test_increment16c7_db`](../../scratch/logs/final-more-test_increment16c7_db.log) | 13 | 0 | OK |
| [`test_increment16c8a_db`](../../scratch/logs/final-exact-test_increment16c8a_db.log) | 32 | 0 | OK |
| [`test_increment16c8b_db`](../../scratch/logs/final-exact-test_increment16c8b_db.log) | 88 | 0 | OK |
| [`test_increment16c8c`](../../scratch/logs/final-exact-fixtures-test_increment16c8c.log) | 5 | 0 | OK |
| [`test_increment16c8c_db`](../../scratch/logs/final-exact-pilot-test_increment16c8c_db.log) | 22 | 0 | OK |
| [`test_increment16c8d_db`](../../scratch/logs/final-more-test_increment16c8d_db.log) | 10 | 0 | OK |
| [`test_increment16c8e_db`](../../scratch/logs/final-more-test_increment16c8e_db.log) | 13 | 0 | OK |
| [`test_increment16c8f_db`](../../scratch/logs/final-more-test_increment16c8f_db.log) | 17 | 1 | OK (skipped=1) |
| [`test_increment16c_db`](../../scratch/logs/final-more-test_increment16c_db.log) | 24 | 0 | OK |
| [`test_index`](../../scratch/logs/final-exact-tail-test_index.log) | 42 | 0 | OK |
| [`test_index_e2`](../../scratch/logs/final-register-final-test_index_e2.log) | 23 | 0 | OK |
| [`test_keys`](../../scratch/logs/final-parallel-test_keys.log) | 24 | 0 | OK |
| [`test_lifecycle`](../../scratch/logs/final-parallel-test_lifecycle.log) | 24 | 0 | OK |
| [`test_logged`](../../scratch/logs/final-parallel-test_logged.log) | 21 | 0 | OK |
| [`test_migration_contract`](../../scratch/logs/final-parallel-test_migration_contract.log) | 44 | 0 | OK |
| [`test_overview`](../../scratch/logs/final-parallel-test_overview.log) | 48 | 0 | OK |
| [`test_release`](../../scratch/logs/final-exact-short-test_release.log) | 13 | 0 | OK |
| [`test_replica`](../../scratch/logs/final-parallel-test_replica.log) | 62 | 0 | OK |
| [`test_restore_assembly`](../../scratch/logs/final-restore-repeat-test_restore_assembly.log) | 44 | 0 | OK |
| [`test_serving_exclusion_db`](../../scratch/logs/final-parallel-test_serving_exclusion_db.log) | 16 | 0 | OK |
| [`test_session_capture`](../../scratch/logs/final-parallel-test_session_capture.log) | 39 | 0 | OK |
| [`test_skeleton`](../../scratch/logs/final-exact-short-test_skeleton.log) | 38 | 0 | OK |
| [`test_study_kstar`](../../scratch/logs/final-exact-short-test_study_kstar.log) | 20 | 0 | OK |
| [`test_upgrade_matrix_db`](../../scratch/logs/final-parallel-test_upgrade_matrix_db.log) | 5 | 0 | OK |
| [`test_write_tap`](../../scratch/logs/final-exact-fixtures-test_write_tap.log) | 93 | 0 | OK |

The module runs and the 17 new search tests account for 1507 passes and 2 skips across 49 modules. The focused reruns, mutant launcher and timing run are reported separately above.

`test_profile_egress_counts_denied_abi_even_when_parent_consumes_child_status` skipped because compat syscall cannot reach the guard on this host.

`test_X31_d_second_kernel_uid_is_refused_before_authentication` skipped because X31(d) second kernel UID cannot run in this host namespace.

The first restore-assembly run executed 44 tests with zero skips. `test_BK5_BK1_crashed_staging_is_custody_until_startup_sweeps_it` missed its 30-second checkpoint deadline. The timeout and fixture are unchanged. [First restore run](../../scratch/logs/final-parallel-test_restore_assembly.log)

## Mutants

All 15 unmutated controls passed on the final source. The named tests rejected all 37 register variants. Individual logs record the failure in each test body. [Main campaign](../../scratch/logs/d209-delivery/) · [Refined variants](../../scratch/logs/d209-precise/)

| Part | Registered | Rejected | Logs |
| --- | ---: | ---: | --- |
| Q4-7(a) | 4 | 4 | [delivery](../../scratch/logs/mutants-delivery.log) |
| Q4-7(b) | 5 | 5 | [delivery](../../scratch/logs/mutants-delivery.log) |
| Q4-7(c) | 1 | 1 | [delivery](../../scratch/logs/mutants-delivery.log) |
| Q4-7(d) | 2 | 2 | [precise](../../scratch/logs/mutants-precise.log) |
| Q4-7(e) | 3 | 3 | [delivery](../../scratch/logs/mutants-delivery.log) |
| Q4-7(f) | 1 | 1 | [delivery](../../scratch/logs/mutants-delivery.log) |
| Q4-8(a) | 2 | 2 | [delivery](../../scratch/logs/mutants-delivery.log), [precise](../../scratch/logs/mutants-precise.log) |
| Q4-8(b) | 2 | 2 | [delivery](../../scratch/logs/mutants-delivery.log) |
| Q4-8(c) | 1 | 1 | [delivery](../../scratch/logs/mutants-delivery.log) |
| Q4-8(d) | 8 | 8 | [delivery](../../scratch/logs/mutants-delivery.log) |
| Q4-8(e) | 3 | 3 | [delivery](../../scratch/logs/mutants-delivery.log) |
| Q4-8(f) | 1 | 1 | [delivery](../../scratch/logs/mutants-delivery.log) |
| Q4-8(g) | 3 | 3 | [delivery](../../scratch/logs/mutants-delivery.log) |
| Q4-8(h) | 1 | 1 | [delivery](../../scratch/logs/mutants-delivery.log) |

The older Q4-4 absence test passed as a control and rejected all three related waiting-list mutants. [Related run](../../scratch/logs/mutants-related-final.log)

## File hashes

| File | Export SHA-256 | Candidate SHA-256 |
| --- | --- | --- |
| `src/upms/cli.py` | `45943d0e37dd3953c54c2d98339a873b8e1b3a0a31b20aa196ad1d3ae78c1d4e` | `4c5ef4d5355190886a82a4ff4888dc0414ec5856ae9fad854dd359385dc4b1bd` |
| `src/upms/delivery.py` | `b1c4a6e3bb26fca2b8bfb58fcd963a73ef3266ae7936ad421d490d46872af70b` | `80648e8942d97792ae1ba4c8c3f107babf732ad006216bdf6b3e8c2edeaf8975` |
| `src/upms/escalation.py` | `bda7369401cb205f8e0aa8b0fff920326ec8a247ab292f278159d68114d3d1af` | `924e30ed2bf97d69caeb186de417c858315f69722951e96409a34b3efc7cacf4` |
| `src/upms/release.py` | `78c963d7a30803ca2dd0a7b0f78d231ae68f46f4b0f93024dde237af74630503` | `51f677924db455f91b697f0d87553f212817da97c8376fc1b6471c830e53edfe` |
| `src/upms/search.py` | `1c3f3d3ea6db239bc56109c7758a56775f833b9cdae7506305a615f7591770d5` | `9c5d1de89e46206fd3d1b87ef78d4767cc7312308f8731c11fc2ef3cf0bad9dd` |
| `tests/review_mutants.py` | `3d3d5f16a6ff14573ce8b8788a0262eec9ce0f9898a3f27bd5132cdfdcc3f77b` | `6b78fabea6468c06cd50071c9002ecba7c555fed46c8fd912cfd3b45c5aa09f5` |
| `tests/test_increment11a_db.py` | `8bf65a24aba1064c163ea04cee7c2b9f2beeffbb9fd48b567798c61b6282e6c8` | `f37a168e7eef6d338097f0bbd3e3858b67976442dff4763778c47f06fa4fb248` |
| `tests/test_increment11c_db.py` | `8a52b37818dfd7ab9707a72ea2b72ace6609a51e34bf185d7aba24927af505ea` | `e72ea9b7f675a42f09b51d707cd60ca2a93041c3af6ea567fa6397d8572e7dc7` |
| `tests/test_increment16c6a_db.py` | `a8f3955f2ae49536c6e607bace3007e2f4b7e677c3c29da88317ee3da58d484f` | `f4eef0b163a9298bc5f3690e7207df3e4e308f1823a10d3819572a8cc93833ac` |
| `tests/test_increment16c8a_db.py` | `4d3f282379f062cebaa21f5d115b3da1f65588dfa80ea81ebf14a54a5486b705` | `effdf497bb7d0a23f4a250b08ce9429c18f79528199eec08cdab8d3b88d324b7` |
| `tests/test_increment16c8c_db.py` | `e51f27ef5cd77c46c7cb27e3afc0ac5002968ace49d86a4dc7068cb094085829` | `736a77f183e2d936c203d11fecccce3bdaeb586b9be4c27215aaf6b62060c66e` |
| `tests/test_skeleton.py` | `84b90e71348b49f1d65a87823887285b66225cf2fd9b09a135da2f3b8c871048` | `05872cdb2e72b186cd712ad8c744565399e5934c7dba9e057e5c2827456a2ad8` |
| `tests/test_search_waiting_db.py` | New file | `af76c9c81b214012364c1f29008a3e82b29668b4f1bb1ce1381060c1ea8d45bc` |
