# P29 · Worker custody, barrier timing and restore answers · 25 December 2026

SSDP 7.2.1, D4 implementation candidate for Claude review. Verified the hashes bound by D-209, D-210–212, D-214–216 and D-219–221 for D4 0.85, evidence 1.89, Amendments 1–6, 8, 9 draft 5 and 10 draft 3. The scope is F-B18-01 through -07 from the P19 Sol review and the authority check of F-B13-05 from the P11 Sol review. The patch uses the existing schema and release-right fields.

Review inputs match these SHA-256 digests.

- `UPMS_Increment_16c_Boost_P19_Sol_Review_2026-12-25.md` · `347714f0feb65afefda45ab53d80b179a776afe48a95e2d8eb9c8f4e513a21f6`
- `UPMS_Increment_16c_Boost_P11_Sol_Review_2026-12-25.md` · `060b64aedf6801cb957c7a887fe78b870697fd1947f107773e32608f884a2fed`
- `UPMS_Increment_16c_Boost_P26_Report_2026-12-25.md` · `fa3ecbc9de86f762581a8ba32fe69c0c93b7218b51c0c11b35f1df466986e363`

| Finding | Repair and evidence |
| --- | --- |
| F-B18-01 | The first key could arrive before any watch was armed. Staging now arms the conservative bound before requesting a key, applies the unwrap deadline before decoding, clears the key reply from the reader, and keeps the watch through cleanup. Cleanup keeps a closed transport closed and retries closure of a residual reader. The no-barrier process test stalls the first reply, receipt, reader cleanup and final cleanup. Cooperation and confirmed exit remain separate ways to clear custody. |
| F-B18-02 | Per-scope statements sampled different starts, and a refused commit could publish an end. A single final marking statement uses one monotonic reading for the whole commit. Right-end evidence is sampled after confirmation. The fixture checks both scopes and rolls back an attempted right end. |
| F-B18-03, -07 | A later waiter could replace the first durable answer. Each scope uses its own clock and writes the first outcome once under row locking. A short poll can return while the fence is still open and the barrier still has time. The durable rows supply the answer on retry. The end path records a right once, without scanning every cached barrier. The tests check both waiter orders, different deadlines, an early purge poll, and a restart before the first answer. |
| F-B18-04 | A caller could supply a saved yes through its answer callback. The restore verifies the owner, displays the authenticated head and reads the terminal itself. It rechecks the file and bytes, then consumes the decision in the matching tenant's loading restore. The library fixture uses identical bytes in two files and independently prompts for each. The private upgrade proof stays in its unpublished source stage. |
| F-B18-05, -06 | The supervisor could block in a log write after a readiness check. A dedicated thread writes from a 32-line queue and the restart loop drops lines when it fills. The parent suppresses the specific threaded-fork warning on the fork path so that it cannot write to the blocked diagnostic stream. The process test blocks the writer and runs enough replacements to fill the queue. A second fixture checks the 300-second per-lane report. The README records its age, reset and blind spots. |

**Open scope.** F-B13-05 (P23) needs owner text binding replacement children to the supervisor's original serving generation. Amendment 8 §5.4 binds the serving process to its own session. Amendment 9 A15 directs replacement after a lease-related exit. Merged P26 guards the child's operations, and the supervisor can launch a fresh admission if 124 wins before the child's guard observes session loss. The separate backoff trajectory has the same missing supervisor binding. The existing real worker session-loss tests passed, including the exit-based release of its remaining leases. The generation-wide repair remains with the D4 owner. Persisting per-right end times across restart or exposing a new per-lane contact status would also go beyond the selected repair.

The timing caches retain known ends and unresolved verdicts in the process, pruning at 600 seconds as new entries arrive. The waiter can return even under a database stall. A verdict can take up to 50 ms of bounded write time past the wait cutoff, with the clearance deadline fixed. If the database could not record a timeout, a local marker requires the retry to record through the same durable first-answer path. The global silence calculation stays because lane phase times omit idle scheduling contacts. Watchdog enforcement depends on its thread being scheduled.

**D1 and D2.** Searched the local W22 map, semantic history and predecessor reviews for D1 F-43/F-46 disclosure and recovery gaps, D2 exact/delta coverage, resource bounds and comparison accounting. D-209 settles SC-16C8C-01/F-080-01 through the F-46.3 counts reading. The W22 map records F-A4-14/21 as settled by D-214, with SC-16C7-01 routed to D4 and F-D122-01 editorial. In the parent checkout, matched D2 1.18 to D-208 (SHA-256 `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d`) and checked its exact-route, estimation and study restrictions. D-186/D-188 settle SC-R10-A/B, and D-208 answers SC-D205-R3-01 and carries F-D207-R3-01 as editorial. Found no new tension with accepted D1 or D2. Private decisions, external issues, and the full predecessor history were outside this read-only search.

**Realized results.** Produced, ran and reviewed synthetic engineering results on fixture data. Scientific or operational results produced, run or reviewed: zero. The null envelope excludes owner data, retrieval-quality or method comparisons, production recovery, host or power-cut qualification, and deployment and acceptance. No agents or independent reviewer participated. The test and mutation dispositions below describe alternate product variants separately from timing and fault stimuli.

## Runs

Tests ran with Python 3.12.16 and PostgreSQL 16.15 over local Unix sockets, at niceness 19 with up to two runners. The environment and downloads were at `../../../../env/bin` and `../../../../downloads`, one level above the paths in the brief. The final release, worker, deletion and lifecycle repeats used the early-poll correction.

| Run | Result |
| --- | --- |
| Merged input, `test_restore_assembly.PhysicalCutYes` | 1 passed. The instance served with proof `proven` and source `surviving_in_place`. `canonical.restore_record` held the matching restore ID, `proven`, and local-log answer `yes`. P29 retained this P19 result. |
| `PhysicalCutYes`, `test_restore`, `test_increment16c8e_db.SurvivingLogAnswer` | 57 passed, including the canonical record and the copied-file challenge. |
| `test_release` and the worker timeout, restart and overlapping-barrier regressions | 20 passed after correction of the fault-injection seam and the verdict-write bound. |
| Focused release, lease, restart and structural controls | 47 passed. The later release and custody runs below exercised their final paths. |
| `test_committer`, `test_deletion`, `test_lifecycle`, `test_bulk_delay_db` | 101 passed, including the real socket barriers and the thousand-event bulk fixture. |
| Final `PhysicalCutYes`, `test_credentials`, `test_upgrade_serving`, and `CopiedLogCommand` | 30 passed. |
| Final closed-reader and threaded-fork controls | 2 passed. |
| Final `test_worker_leases_db`, `test_increment16c8a`, `test_increment16c7` | 67 passed, including the Unix peer, crash recovery, and restart/cleanup paths. |
| `RoundThreeTypedVoid`, `EnvelopeArchive`, `test_serving_exclusion_db`, `test_migration_contract` | 73 run. One stale serving fixture expected a null inventory where the merged row has zero leases. The selected restore cases and the remaining serving cases passed. |
| Final `test_serving_exclusion_db` and `UnprovenCoverage` | 29 passed, including the exact empty inventory after serving-session loss. |
| `test_restore_assembly`, `test_contained_restore_db` | 54 passed. The physical credential and answer matrix, canonical record, replica replay and continuity, and both TE-02 archive bounds passed. |
| `test_long_text_index_db`, `test_index`, `test_index_e2`, `test_index_rebuild_db`, `test_increment16c_db`, `test_increment16c8c_db` | 245 run. Three `ContextShares` methods had seven assertion failures, all reproduced on the merged control. `test_long_text_index_db.WorkerProcess.test_two_10_MiB_files_and_a_note_are_indexed_within_2_GiB` was skipped at default settings. The other 241 tests passed, including the real-worker two-file test. |
| `test_daemon`, `test_increment10b_db`, `test_increment16b_db`, `test_increment16c5_db`, `test_increment16c8d` | 143 run, 138 passed, including the 100,000-event deletion barrier. `SetAsideAtATerminal` reproduced the merged control's quoted-text failure. Four `NativeScanControls` cases could not read their own process memory under the sandbox. |
| `test_increment16c8e_db`, `test_increment16c7_db`, `test_increment16c8d_db`, `test_increment16c8b_db` | 155 passed. This covers logical and physical proof, key custody, barrier retries, rebuild and the seeded exact-index sequence. |
| `test_increment16c8f_db` and opt-in two-file 2 GiB case | 19 run, 17 passed, one namespace skip. The opt-in case indexed both files and the note in three passes at 496 MiB peak. The live S7 deletion exposed the early-poll verdict and passed on the final rerun. |
| `test_archive_ops`, `test_replica`, `test_increment16c6c_db` | 193 run. 192 passed, including the live WAL cases and the 16 interrupted correction/deletion cases. The process-boundary test saw the worker exit 125. The unchanged case passed once in isolation on each product. The initial exit remains unexplained. |
| Final `test_release` | 17 passed, including the poll-before-cutoff regression and the existing check that newer rights cannot hold up a barrier. |
| Final `WorkerCustodyProcesses`, `test_deletion`, `test_lifecycle` | 77 passed, including S7 with its original assertions. |

T159 and T97 ran their default prefixes of 240 and 2,400. T97 used a zero-deletion burst, T168 an eight-item burst, and `EnvelopeArchive` its default 24-record prefix. The production-scale variants of these fixtures were outside the run. The V-16 replica timing fixture used its default early termination after delivery, without the full 900-second observation window required for qualification.

**Material verification findings.** An early PostgreSQL restart exceeded the fixture's default wait during crash recovery and fenced later tests. With `PGCTLTIMEOUT=150` the crash test passed. The synthetic lease SQL fixture needed the current statement-timeout query's reply. The earlier worker rerun exposed a lost durable first failure when a restart followed the reply immediately. It also exposed the stale P26 connection patch, which targeted the plain psycopg factory. The bounded verdict write and corrected injection passed targeted reruns. The serving-exclusion fixture now checks the merged empty inventory, with count zero and no held keys. S7 passed on the merged input and failed in the initial P29 batch and isolated rerun. The trace showed purge's zero-wait poll recording failure about 40 ms after the mark. The worker exited and the right cleared about 1.09 s after the mark. P29 now lets that poll defer while reserving the durable verdict for the barrier's own deadline. This also exposed a test fixture that used an early probe as the authoritative first failure. Its retry setup now obtains the failed verdict after the barrier deadline while the old right still blocks, and preserves the original assertions. The initial post-fix release run failed at that fixture and cascaded to six later cases. All 17 passed on the final run. Initial attempts at two mutants encountered a missing SQL parameter cast and a test import. Both were corrected and rerun against their intended assertions.

**Variants and mutants.** The 15 named variants were the merged product, the delivered P29 repair, and 13 individually faulted descendants of the repair lineage. Earlier in-place runs exercised intermediate repairs before the verdict-write bound, the fork-diagnostic fix and the early-poll correction. The logs preserve those run results without individual source snapshots, so 15 is a lower bound. The ratified rules and their fixture assertions governed selection. Reruns reused the fixtures, with no held-out set or scientific variant comparison. All 13 `p29_` mutants failed their intended assertions, covering the request, cleanup and residual reader, clock and rolled-back end, racing first answers, independent deadlines and early polls, saved yes, blocked writer, queue capacity, fork warning, and expiry of a lane's reported ends. The anchor check reported 2,789 definitions and zero invalid anchors.

**Merged control.** A local F40 source export matched the P29 source outside the eight listed source and README paths. With its original product files, the unchanged `ContextShares` test `test_X21_hub_reuses_what_a_few_hits_leave_after_an_oversized_checkpoint` also failed on both layers when the continuation retrieved another hit. The merged control reproduced the native overflow budget limit and four forced-overflow subcase failures. All seven subcases route to the hub/retrieval owner. A two-case restore control reproduced `SetAsideAtATerminal`'s bare-line assertion against quoted restored content and passed the TE-02 archive round trip. The quote assertion routes to the restore/rendering fixture owner.

**Coverage limits.** The four blocked `NativeScanControls` cases cover copy classification at a block boundary, incomplete reads, a short mapping tail, and a whole-process scan at an internal boundary. Unix socket fixtures ran. The host namespace skipped `PeerUidProcesses.test_X31_d_second_kernel_uid_is_refused_before_authentication` because a second kernel UID could not run. `test_increment16c8b.py` imports the reference tests excluded by the brief and was omitted.

## Changed files

The implementation adds 82 net Python lines against the merged control. It removes the caller answer callback, the per-scope marking round trips and the end-time scan across cached barriers. The retained timing cache and silence inference are accounted for above.

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `987d82b2767c4f24f4910b020bd475a0bf878951443c6099a6c2838931a594b4` |
| `src/upms/client.py` | `706896cbe2107d650030b0f0cfb25df4516117b39bd62b27cb68461eec3e8354` |
| `src/upms/committer.py` | `09205aec736fd9601a585e1393e325d3141bcc45c34b5478964cf7c96cd246ed` |
| `src/upms/physical_restore.py` | `4b820d40f7f922a335b629348a9870255cd8e3cce3b32f1f6a9d19099321775e` |
| `src/upms/release.py` | `0c1e549b4f43e1a7cecbbf9da15f6292f9df93d3e49fee0fbe47d58924ccbf02` |
| `src/upms/restore.py` | `0958deef8d3f66f879284aa4119e638f0fce9170738209137df802a5a3a91f79` |
| `src/upms/restore_command.py` | `b64aaf521080525e15f6e38403658d814d58e30c9b28d9bf5ecede189d350b21` |
| `src/upms/worker.py` | `408813a94aafb76d81015cd9525cd2c36ca52864d17504b610866693ae787d9f` |
| `tests/review_mutants.py` | `1c86fbf1d83b4f4936e5b4651ddbf1a23fd17c65c0929a0368c0f0129ffbc485` |
| `tests/test_credentials.py` | `898f05037f2ba755a0d38c61ad5dc7537cbf1fd7fca8d0721d29af2342f5d71f` |
| `tests/test_increment16c6c_db.py` | `20c575e9f20c3d7cb4135e28e4c6c63aec25aa5d936b1edc334d4282255ada38` |
| `tests/test_increment16c8a.py` | `9cd724c322a8c64ccc56712c3a49439c1181a4c33c821a6bae39124982b202d9` |
| `tests/test_increment16c8e_db.py` | `79fbbdc6cc02776cffddc5c9ef3830bac7222b24d86d1d4ee73047eefba78a50` |
| `tests/test_release.py` | `661c45aed74032ca9721cd10320e14a4c73a7db35ceed9bce19fc9639dc880e2` |
| `tests/test_restore.py` | `28a29a1d876917f6c7462a116251f1ef8f5fa6433e8edff8c0dc5941f4ca5f00` |
| `tests/test_serving_exclusion_db.py` | `b351e01037074b1db78d6c2efbda42a1a3cdf202c91a1720a9adb331929e86a6` |
| `tests/test_upgrade_serving.py` | `cf00cd8d4ab94e966acfeefff192bbe1958d9a81359e55c5e73a27b4b17c4cac` |
| `tests/test_worker_leases_db.py` | `d4a734a7977c2a7a14edb088a877140ac004b5742fd31dfab9139a0a941f72a4` |
