# P71 · Amendment 18 long redactions

26 December 2026 · SSDP 7.2.1 · Codex implementation author · F141 · Claude review pending

D-238 binds draft 4 at SHA-256 `dd6c5fcc4d9fe3b6bd21371075ba99372fe4c52ce9b94236cf73beed3d0e1519`. The ratification record hashes to `22ae1f01cd8c807343f83a50f43f7cb9c57bd4f70a8056ee20f60c32b548ffe6`. I also matched D-223 and D-219 to the core amendment and the schema-upgrade text they name.

## SERIOUS CHALLENGE

W-93(c) requires **“Every other read and an export: the state, no byte of the text.”** D4 0.85 §1.2 excludes import and export from Slice 1a-core and assigns them to Slice 1a-team. D-238 supplies neither an export interface nor a scope change. The ordinary export witness is open at D4. The administrative archive cut is separately required by §14.5 and was exercised.

## Changes

F141 wrote all replacement spans inside the barrier transaction. P71 binds the cleaned payload, key, revision, offset map and packed plan in the transaction that blocks the original. A short replacement still writes its spans there. Step 49 adds the opening row and a shared span projection that excludes incomplete batches and assigns opened spans their publication position. Existing records need no opening rows.

The opening worker resumes from written spans, lets queued barriers and live purge steps go first and alternates with capture commits. It checks the saved payload and the complete plan before publishing the spans and emitting one outbox item. Purge clears the opening row and plan. The release path fences acknowledgements and refusals that expose waiting status. Search includes eligible waiting records in unevaluated coverage. Discover, overview and history use the opening state. Replay applies later language tags to the waiting plan and any written row. Preparing a reissue of a redaction can verify the waiting payload just as a new redaction can.

The net product change is **+752 lines**, including 40 generated schema-record lines. Plan construction, staging, publication and opening take 446 lines. Migration and its record take 76. Capture and daemon admission take 28. Fenced response delivery takes 59. Search and discover take 98. The other read, restore and purge paths take 45.

## Timing and evidence

The 10 MiB fixture used 182,909 mixed-script spans on a shared host. The three baseline probes recorded 2.193 s with the existing double-stage path, 1.527 s with single staging, and 27.363 s for all rows at once. The smallest probe used 0.915 s of Python CPU. In that probe, reading and checking the plan took 0.503 s, packing 0.235 s, staging 0.211 s, the canonical commit 0.096 s and publication and fencing 0.242 s. COPY alone took 24.734 s, with 23.700 s of PostgreSQL CPU. This cleared the measure-first gate for the two-step design.

| Product phase | Wall seconds | Python CPU seconds | PostgreSQL CPU seconds where measured |
| --- | ---: | ---: | ---: |
| Confirmed redaction through acknowledged release, by itself | 1.640 | 1.170 | |
| Build the plan with both I-5 deletion requests armed | 0.550 | 0.490 | 0.160 |
| Stage verified payload and preparation metadata | 0.190 | 0.115 | |
| First canonical commit | 0.100 | 0.023 | |
| Publish payload and clear the original's fence | 0.253 | 0.090 | |
| Record the acknowledgement release | 0.036 | 0.007 | |
| Confirmed redaction through acknowledged release, with deletion queued | 1.546 | 0.998 | 0.450 |
| Small deletion queued behind redaction | 0.360 | 0.119 | |
| Longest of 46 opening batches, including preparation | 1.001 | 0.452 | |
| Longest batch's underlying COPY, measured separately | 0.624 | 0.024 | 0.580 |
| Small deletion sent during the last batch | 0.728 | 0.072 | |
| Last payload and span check through the publication commit | 1.225 | 0.725 | |
| Acknowledgement through opening | 34.605 | 3.731 | |

A repeat measured the last check at 0.428 s and the last commit at 0.397 s. The repeat redaction and both small deletions acknowledged in 1.425 s, 0.305 s and 0.426 s respectively.

The CPU clock covers the Python process, including overlapping request threads. The PostgreSQL readings cover the named backend phases, or all fixture PostgreSQL processes for the marked acknowledgement. The timings are nested. The initial product path took 3.450 s. A revised preparation still persisted twice and took 2.799 s. Fusing plan checks, caching the text-free preparation until its first commit and reusing the worker plan removed the measured excess. Logs are `p71-gate-opening.log`, `p71-gate-optimized.log`, `p71-gate-copy.log`, `p71-product-first-final.log`, `p71-i5.log`, `p71-i5-split.log` and `p71-i5-replan.log`.

**SERIOUS CHALLENGE for D-223 question 1.** Draft 4 requires “It is made, and checked against the original's spans and the offset map, before the operation entry is appended; if those spans changed since, the first commit makes it again.” The forced language-generation change built the plan in 0.699 s and rebuilt it in 0.841 s. The request acknowledged in 2.930 s, using 2.158 s of Python CPU and 0.670 s of PostgreSQL CPU. This is a measured miss on the replan path. The ordinary first-commit gate passed. The replan result and question 1 remain for owner disposition.

The P71 controls cover the threshold, atomicity, held senders, authorization changes, source-generation changes, partial-span reads, search markers and negation, time and language filters, restart, purge, alternating admission, further redaction, rendering and tag refusal, payload and row repair. Archive restores exercise cuts before the redaction, between batches and after opening. They check the first cut's gap, the middle cut's unresolved hold, byte-identical opening with replayed tags on both sides of the batch boundary, and a later deletion. The restore fixture injects the hold into the unresolved-scope map. The required-copy fixture uses a disposable synchronous standby and injects both log-copy and data-replica failures before and after the canonical commit. It checks the exact refusal, original eligibility and retry through one durable operation.

The whole lifecycle group passed 112 tests across `test_lifecycle`, `test_release`, `test_outbox`, `test_capture` and `test_daemon` (`p71-adjacent-lifecycle.log`). An earlier combined run exposed a regression when opening counts were collected after similarity spent the engine budget. Counting openings before that work preserves counts already established at the selected snapshot. All 70 cases of the final `test_search_waiting_db` and the affected narrow-search case in `test_increment11b_db` passed (`p71-search-final.log`, `p71-copy-and-refinement.log`).

The combined reading run covered `test_index` (48), `test_index_e2` (27), `test_overview` (94), `test_increment11b_db` (62) and `test_migration_contract` (45). Its seven stale search errors passed the final search and narrow-search runs above. The same combined run reported six predecessor row-digest mismatches. Its fixture was counting the empty new table as a data change. With that fixed, `test_upgrade_matrix_db` passed eight cases, including 48 to 49 with zero opening rows. `UpgradeOfPredecessorRecordsDb.test_predecessor_records_stay_readable_through_an_interrupted_upgrade` was skipped because the schema-40 tree was unavailable (`p71-adjacent-reading.log`, `p71-upgrade-final.log`).

All 26 `test_language_worker` cases passed. The combined run found one old `test_deletion` payload I/O fixture that constructed a target without the new field. Both error paths passed with the fixture fixed, along with the selected purge and search controls. All 86 tests in the final `test_deletion` run passed (`p71-final-controls.log`, `p71-priority-final.log`, `p71-deletion-module-final.log`).

The final combined run passed 23 P71 controls and 35 `test_daemon` controls, including the daemon's Unix socket cases (`p71-controls-final.log`). The initial 61-case `test_restore` run failed only in `SourceVersionStage`. Its schema-44 replay profile explicitly gated new builds and still named 48. The candidate binds that profile to 49 and uses the legacy span update during schema-44 replay. Its compatibility fixture replays a language correction before running the migration.

The 35-case `test_upgrade_one_transaction` run passed the recorded-schema and migration controls. Three cases passed their upgrade assertions and then errored when their schema-40 fixture tried to expand a note with the new reader. All three passed after the fixture supplied the old span-read semantics (`p71-schema-final.log`, `p71-predecessor-controls.log`).

All ten `SourceVersionStage` controls and all 19 `test_upgrade_source` cases passed after the profile repair (`p71-source-compatibility.log`). The image fixture needed a shorter runtime socket path and its verifier requires Unix sockets. With those settings, all 46 `test_upgrade_image` cases passed, including the schema-44 database, log, key and payload round-trip (`p71-image-final.log`).

All eleven final P71 mutants failed at their intended assertions. They exercise the barrier wait, false absence, hidden counts, early span reads, batch positions, reliance on original rows, a skipped final check, barrier priority, deletion before publication, replayed tags on the row alone and a separately committed opening row. The exact early-acknowledgement fault bypassed the release-admission wait as well as the ordinary fence waits. The first wait-only mutant survived the test, and the next two changed the refused reply without letting it acknowledge. The catalogue has 3,959 definitions, zero invalid anchors and zero Python syntax errors (`p71-anchors-final.log`). The runner summaries are `p71-mutants.log` and `p71-mutant-fence-exact.log`, with an assertion log named for each fault. The five affected mutants also failed their final rerun (`p71-mutants-final.log`).

The historical-cut witness checks the shared search population and lexical projection. A continued public search through segments built during opening, sustained daemon capture/opening load and completion of a first opening during preparation of a second redaction still need separate witnesses. Independent Claude review, reconciliation after the adjacent P-series merges and owner acceptance remain open.

## Scope of evidence

The realized evidence is synthetic software behavior, database transactions, fault injection, archive restore and timing. The null envelope covers scientific results, owner data, actual remote outages, host-wide idle timing, production qualification and owner acceptance. I produced, ran and reviewed the fixture results. No other agent ran.

I evaluated six measured source and fixture variants in one lineage: the F141 COPY baseline, two first-commit prototypes derived from it, and three instrumented P71 revisions culminating in the submitted path. I also evaluated the eleven final single-fault scenarios and three earlier fence mutants. The latter established which independent waits still prevented an early acknowledgement.

I searched accepted D1 1.22 F-44 through F-46 and F-54, the F-46.3 reading in D-209, D-223 question 5, F-080-01 and the local P20, P25 and P42R4 records for false absence, hidden counts and undisclosed waiting coverage. D-209's count-only reading is limited to unprocessed spans. D-223 and D-238 supply the separate authorized record count and names. I found the recorded hidden-count tension in D-223 question 5 and the F-080-01 listing question. I found no new contradiction with D1. The exact D2 1.18 text, its complete review chain and the copy of Amendment 18 review 1 containing F-A18-08 were absent from F141. The ratification names the review. I used the draft's Code line and traced additional span consumers in the tree.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/capture.py` | `fb29e8a5f3c70000282bada7841f55d669ad1dffdc4c6c3d117efa8523ee9dac` |
| `src/upms/daemon.py` | `17dfd08562e7ed3432f343d53383ff91eee0f14a336418174ad41d17e962e84c` |
| `src/upms/db/migrate.py` | `73ff8dc4fe083d471d150dacb943d29eed43fc6606514c198cee3eba3ea863d2` |
| `src/upms/db/migrations/0049_opening.sql` | `fd02e8b816d2de4cc215138e5bd04db4939dbc0e465f787ef66953492c21fef0` |
| `src/upms/db/recorded_schema.json` | `cf6ae307f752ecc05d8f16e06401df8aeee0c9d8c0b8ed22185cdc49fb8bf49b` |
| `src/upms/deferred_language.py` | `09339f254be6ba082171c2c94a1663537b18c45215da78f5e70828e422115260` |
| `src/upms/delivery.py` | `fdec5b19de5e5c51095688f05448539877b5ec896aa7346624802a503ef767d8` |
| `src/upms/discover.py` | `f52a70eb708c957cdd75057dd83bf28a8b3cca419f2b2e31fd36d41555500224` |
| `src/upms/history.py` | `8e6606056e6c42114582c8aae50fd40bc9fc4c0c6ad9c7ab9aa68819fd603d7b` |
| `src/upms/index_jobs.py` | `84fc106b0d2286ecb5639be6d90fc0550f81cb65dd69cb75cd035071c236bb29` |
| `src/upms/lexical.py` | `ad19562f42a587c29b00fd9f6c9955ec507f81e4d24b49734621c3e2948f5e6b` |
| `src/upms/lifecycle.py` | `e960dad5734988522527f7d3cbe64f665f304ed3c7f957981524dcca2cebeb52` |
| `src/upms/opening.py` | `034d1f751f09066feb9f6f44c7e8a61dfbd5eb29e81623b6a38b535fa5c49a9c` |
| `src/upms/outbox.py` | `650167e528f42854b91dfc37d637dbe333f821aa95904333a27982a10cadfab4` |
| `src/upms/overview.py` | `ba6a7207e558a2d6b2da57b2b6c07dd411625457f77a74d97a5265d78f53d004` |
| `src/upms/purge.py` | `4812a970193cc5ba53c9d1d346dd0f4432c335ed881c1fa1aff30cf1370b47f1` |
| `src/upms/reads.py` | `693cb3353b294ec4d8c66f73b197781d4a433ea9db9399583fa2d60efb827d92` |
| `src/upms/release.py` | `820e3a465d1cc540c0b7026130e7b02eb8624343ced9b3b960d030a2a6b30e21` |
| `src/upms/rendering.py` | `899545eb837a7f1914710a7931f024dc16071c80c3c114052b55257192947709` |
| `src/upms/restore.py` | `1c17d99abc444af88ade380b57658e85f0409022b2ada4f91a3f68bebeb589f7` |
| `src/upms/search.py` | `6dd613dc105ca70c5767b004300e60b0cbecc2757498b0a6ebc0119d9e2327c9` |
| `tests/review_mutants.py` | `9e76db63c0fb99248381e0485c24a4a91ac58c76fe8869e36ce13666810fc66d` |
| `tests/test_deletion.py` | `31d4aa2c58ffbb9d5a03a0a09c710c9fb1d1cc7cf03cb9da8670f9c47bbdbe24` |
| `tests/test_opening.py` | `6da5172f30b81357c7259f67993014841f973cf29fe4a0412cedc1564f132359` |
| `tests/test_restore.py` | `8fef42a78a260bb8fa1b4bf078aa4f4ffc4e242877f62d0675de587c0fdcf1b0` |
| `tests/test_upgrade_image.py` | `08fe82e780b84a4686b6c54e35bc31651afd5166ae0730ed81d34f7fcb665b27` |
| `tests/test_upgrade_matrix_db.py` | `86070ef4ca00b28ce249ccbabb4f93a43b97c354dc5549fb8fd88ba44ebf5ff6` |
| `tests/test_upgrade_one_transaction.py` | `e76427fb5e2cebe69dc102f3c89ab6dbd0f2c93c1f6ff1fe20c45c3a9ea80662` |
| `tests/upgrade_child.py` | `bc9ab4b3ed61b1711664ea32a67267a20aebc89714ce1cb11ca908b014fecd9a` |
