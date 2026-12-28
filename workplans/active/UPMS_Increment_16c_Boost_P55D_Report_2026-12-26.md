# P55D: index work that ends in time, takes fresh notes first, and publishes nothing that was removed

27 December 2026 · SSDP 7.2.1 (no task assigns a version) · D4 · base F153 · by Claude (AI, Opus 5.6). Not independently reviewed. Under Amendment 27 draft 3, part A (D-239), read with Amendments 15, 21 and 22.

## In short

- The three leaks are closed, and a fourth that turned up on the way: a new restriction tag did not stop a staged part.
- A switch over 391 staged and 391 published parts (100,000 spans) now holds a removal for at most 0.8 s. It was 4.8 s. The target is 2 s.
- Fresh notes go first. This was the cause of the failed whole-suite test.
- A 10 MiB file without a language, or in German, is now indexed in about 40 s. Before, it failed at every try. English takes 13 s instead of 20 or more. **A 10 MiB Chinese file still fails, or passes by chance.**
- The time reserve stays at 15 s. It cannot be smaller.

## What was wrong, and what changed

| Point | What was wrong | What happens now |
| --- | --- | --- |
| 1a | The removal fenced only scopes with an indexed part. A batch at work in another scope, on a note that names the removed record, published the keyed name | The removal fences the scope of every record that names its target, indexed or not. The open batch is refused |
| 1b | A staged part that held the removed note was published after the barrier and before the purge | The removal discards the staged parts it concerns, with those that depend on them, in its own commit |
| 1c | Only tier A looked for a lost body before publishing | Every tier looks, in the publishing commit and at the start of each batch. A switch of keys looks at both exact tiers |
| New | A restriction tag that bars a text from E2 or A left it in the staged part, which was then published | The tag discards such a part. E1 takes every text, so its parts stay |
| 2 | Any barrier made a key rotation stage everything again. The switch removed all old bodies in one commit | Unrelated removals and language tags keep the staged parts. The switch retires the old rows and removes 16 bodies. Later commits and purge ticks remove the rest, 16 at a time |
| 3 | A file that failed and was due again went before a fresh note | Fresh first, then what failed, the longest due first |
| F-B64-03 | After a wait, some uses did not ask whether the time of the whole work was over | Each use of a key asks. E1, E2 and A ask again before a text or a score decides |
| F-B64-04 | Tier A looked at the time before the waits for a long text | It looks after them, with the true length |

**Why no migration.** A retired row together with its body is the record that a removal is due. It survives a restart by itself. A deletion clears the bodies in its scopes before it can be `purged_live`.

**Why the check at the switch is cheap.** All commits run one after another. A part that is still staged under the commit lock has met no removal and no barring tag since it was staged. So only the bodies must be looked at.

**Failures that name no culprit.** After a batch failed as a whole, each of its notes is tried alone, and after another failure each span alone. A healthy note fails at most once for another's sake. A note that had no turn, because another file took the time, now waits instead of failing. A merge takes all or fails.

## The failed whole-suite test

`RealWorker.test_two_10_MiB_files_and_a_note…` runs without a language identifier, so its files are `und`. The base cannot finish such a file in 60 s at all, even at load 10. After each failure the file was due again within seconds, while a pass takes 45 s. So the first file was always due and always first. The note and the second file never had a turn. It was the order, with the slow analysis as the root. It was not a shared failure, because a file over 1 MiB is a batch of its own.

Both causes are repaired. I ran the same case in process, with two real `und` files of 10 MiB and a note, at load 11 to 14. Now both files and the note are published in three batches and 77 s. The base covered nothing in six batches and 271 s. The test `SlowFiles` keeps the order for files that do fail: file, file, note, file, file. The base gives the first file all five turns. **The real test needs Unix sockets and must be run outside.**

## Speed

What makes it faster, with the same bodies byte for byte (compared with the base for E1 and E2 in English, `und` and Chinese; normalization over all code points):

- Each distinct term is hashed once per text, and each distinct character is normalized once per part.
- The four numbers of each token lie in one array instead of four.
- The dictionary and the statistics of a body are written as text directly, as the postings already were. For 3.5 million terms the statistics were one step of 8.3 s, longer than the 5 s kept for such a step. With the faster analysis this let the time run out in the middle of a step, and the watchdog ended the worker process. Now the longest step I measured is 3.2 s.

One 10 MiB file, E1, the whole build under the 60 s limit, through the real worker code and database, in wall seconds. The computer was shared, load 13 to 27. The base ran right after the two new runs.

| Text | Base | Now, two runs |
| --- | --- | --- |
| English | 27.6 (20.4 at load 11) | 12.5, 12.8 |
| `und` (detection off) | fails, analysis cut off at 45 s | 38.3, 39.4 |
| German | fails, the same | 40.3, 38.0 |
| Chinese, some characters far more frequent (1/rank) | fails | **fails (67.7)**, 55.1 |
| Chinese, all characters equally frequent | fails | **fails (72.4), fails (65.6)** |

E2 takes 1 to 3 s for each and needed no change. The texts are random words and characters, not real prose. English and German use the same words with another language tag. Equally frequent Chinese characters are worse than real text, since almost every pair is a new term.

**What still fails, plainly.**
- A 10 MiB Chinese file. The analysis takes 26 to 34 s and passes. Sealing and storing about 500 to 600 MB then take 28 to 35 s more. It passes by chance at best.
- `und` and German have about 15 s of room in the analysis, so a computer that is half as slow again would use it up. They passed in every run at loads from 10 to 20. **I could not measure them at the load of 25 with six test modules at once.**
- A file that fails is tried again and fails again, but it no longer holds up notes.

**The time reserve cannot be smaller.** For `und` and German, sealing, storing and publishing took 9 to 13 s after the analysis. With less than 15 s the work would be lost at the end instead of stopped early.

So part B is not needed for English, `und` or German at these loads. For Chinese at 10 MiB, part B or a limit on the size is still needed.

## The switch at 100,000 spans

Three deletions arrive during the last batch. Load 15 to 27.

| Case | Commit of the switch, base / now | Slowest deletion, request to reply, base / now | Old bodies gone |
| --- | --- | --- | --- |
| Key rotation | 3.80 / 0.26 s | 4.76 / 0.69 s | 14 ticks, 7.2 s |
| Rebuild of E1 | 1.38 / 0.23 s | 1.76 / 0.66 s | 14 ticks, 3.5 s |

An earlier rebuild run without staged parts gave 0.79 s. The parts are synthetic and small. Large bodies would take longer to remove; the number in one commit is bounded, not their size.

## Tests and planted faults

| Module | Tests | Result |
| --- | --- | --- |
| `test_bulk_delay_db` | 15 | OK |
| `test_contained_restore_db` | 11 | 1 failure, a race in the test; repaired, the test alone passes |
| `test_contained_restore_db.BlockedReissue` | 1 | OK |
| `test_deletion` | 89 | OK |
| `test_increment10b_db` | 60 | OK |
| `test_increment11a_db` | 90 | 1 error: `test_T143_exact_answer_absence…`, the crash in `search.py` that is repaired in the merged tree. The base fails the same |
| `test_increment16c6a_db` | 84 | OK |
| `test_increment16c6b_db` | 22 | 3 errors: view `canonical.open_span` (Amendment 18) blocks a `DROP COLUMN` in `test_F16C6B01_…`. **The base fails the same** |
| `test_increment16c7_db` | 17 | OK |
| `test_increment16c8a_db` | 46 | 1 error: a Unix socket is refused here. The base fails the same |
| `test_increment16c8b_db` | 91 | 1 failure: `test_T145_a_new_key_releases_nothing…`, `barrier_deadline_failed`. **The base fails the same** |
| `test_increment16c8c_db` | 78 | OK (skipped=2) |
| `test_increment16c8c_db.DueSince` | 32 | OK |
| `test_increment16c_db` | 24 | OK (skipped=1) |
| `test_index` | 49 | OK (skipped=1) |
| `test_index_e2` | 28 | OK |
| `test_index_rebuild_db` | 92 | OK |
| `test_index_rebuild_db.StagedParts` | 8 | OK |
| `test_lifecycle` | 29 | OK (skipped=2) |
| `test_long_text_index_db` | 39 | OK (skipped=2) |
| `test_lookup_plans_db` | 8 | OK |
| `test_migrate` | 17 | 1 failure: `test_version_and_tables` does not know the table `opening`. **The base fails the same** |
| `test_save_work_db` | 19 | OK (skipped=9) |
| `test_search_waiting_db` | 70 | OK (skipped=1) |
| `test_t145_db` | 1 | OK |
| `test_worker_leases_db` | 66 | OK |

The last run of each module counts. All of them ran on the final product code, except the modules that ran before the last repair, of the purge tick: `test_increment11a_db`, `test_increment16c8c_db.DueSince`, `test_increment16c_db`, `test_index_rebuild_db`, `test_long_text_index_db`, `test_migrate`, `test_save_work_db`, `test_worker_leases_db`. The load was 13 to 28.

**What these runs found in my own work,** and what I repaired:
- The status and the ranking of scopes looked only at the next text in the new order, so a paused, older text was not counted. Both now take the oldest text.
- A purge tick that removed the last body stopped there, so the key of an abandoned tier A part stayed live until the next tick. The tick now goes on unless a batch was full.

**On the base** the new tests for the leaks fail (5 tests), and those for F-B64-03 (12 cases).

**Planted faults.** There are 27 with the prefix `p55d_`, and every one is caught. Two end in an error that the product raises, not in an assertion: `p55d_next_batch_trusts_the_stage` (`revision_conflict`) and `p55d_bad_span_takes_its_note` (`processing_deferred`). The same holds for three older faults whose anchors I moved: `p19_shared_end_not_divided`, `p11_never_alone` and `p11_new_note_passed_over`. The faults on the two last repairs, on the purge of old bodies and on the order ran on the final code or on code with only the purge tick changed since; the others ran before both repairs. All anchors of the list are valid.

**One test outside my files changed.** `BlockedReissue.test_C18_37_…` cuts a session "at delivery". The reply looks every 25 ms, and whether it looks after the log has the decision was chance. The base fails too when its commit takes 4 to 12 ms longer. My change made it a little longer. The test now waits for the state that it names; its assertions are the same.

**Changed expectations.** They follow from the new order and from "no turn is no failure", which the brief asks for:
- After a shared failure, batches shrink by note instead of to 16 spans. No text names the 16.
- A fresh note now goes before a text that was lost once.
- A file after the slow one is deferred, not failed.
- A staged part is discarded with the correction, not later by the purge (X32 (g)).
- After a restart, each note is covered exactly once; the strict order of X27 no longer holds.

Two old faults were retired, `c16c7_r2_stale_cutover_epoch` and `c16c7_r2_keep_old_stage_body`: they guarded the restart after any barrier, which part A removes.

**To be run outside (Unix sockets):** `test_long_text_index_db.RealWorker`, and the socket cases of `test_index`, `test_worker_leases_db` and `test_migration_contract`.

## Weak points and open questions

1. **A possible tension with D4 §15.** The processing queue gives "at least 20% of processing capacity" to a sweep by age. The sweep still picks the scope by its oldest text. Inside a scope, what failed now waits as long as fresh notes keep coming. The brief asks for this order. The owner of D4 §15 should say whether the sweep must also reach failed spans.
2. An open batch still starts again after any barrier in its scope. Only finished, staged parts are kept.
3. The correction of a record that a staged E2 part names discards that part, even if the name stays valid. This is safe but repeats work.
4. One commit removes at most 16 bodies for each call, in a few places two calls, so up to 32 for a tier.
5. When the time of a search part ends in a wait, the part is reported as `canonical_or_key_unavailable`. The finished answer is refused as before.
6. **P55B's limit stays:** each batch that goes on with a long text in tier A splits all of it again. No simple change removes it. The split keeps no point to go on from, and storing one needs a new field and a splitter that can start in the middle.

## Size

Product code: +295 −248 lines in 11 files, so +47 net, comments included. Tests and planted faults: +722 −125. No migration and no contract change.

Could be deleted: the columns `e1_epoch` and `e2_epoch` of `canonical.index_rotation`, which nothing reads or writes any more. That needs a migration. `_affected_segments` is a two-line wrapper with one caller left, in `similarity.py`.

## Four questions

1. **Findings.** The four leaks above (closed). The order of the queue as the cause of the failed whole-suite test. Chinese files of 10 MiB still fail. The possible tension with D4 §15 in point 1 above. Three modules fail on the base in the same way and are not known to me as repaired: `16c6b`, `16c8b` and `test_migrate`. I started no agents.
2. **Results and what I did not look at.** I ran timings and tests, on synthetic text only. Examined: staging, publishing, retry order, purge, key time in E1, E2 and A, and the speed of builds at loads from 10 to 28. Not examined: runs over Unix sockets; `und` and German at load 25 with six modules at once; real prose; large bodies in the switch; a 10 MiB file in tier A with the real model; a computer that sleeps.
3. **Variants.** Five for speed: terms hashed once, characters normalized once, one array for each list, one short path for short lists, and direct text for the dictionary and the statistics. An interim form of the array was replaced. Two for how failed spans are separated; the first broke nine tests. A smaller time reserve was considered and not tried. The criterion was the same bytes in less time, on the same synthetic texts that the table reports. There was no held-out text. The two repairs from the test runs, and the one from the watchdog ending the worker, came after seeing results. The speed table and the switch table are from before the first two. These do not touch the build of a body or the ticks after a switch.
4. **Recorded tensions.** Not applicable: the work relies on D4 and the D3 core, not on D1 or D2, for its judgments.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/analyzer.py` | `39230f400e23beb4e67d7659f3aedb0653080241083ec682661a9c5c130432f3` |
| `src/upms/deletion.py` | `a7a7aae3b26cc89afe7d0fd68a0cafe2503582c31d7aded952271b530a434d89` |
| `src/upms/e2.py` | `d927caaafb0d13287879cf91c1bda3db46222c112c207f003df11c88752519a6` |
| `src/upms/index_jobs.py` | `8ea529f59c3afb18b96ef91dab6c9a58958be9f7c380c21d983cd166741d487f` |
| `src/upms/index.py` | `55786dc6415eab8bc1dcea59cbcbb4881825b9a9da96fd0b8d28a98ddfe42d93` |
| `src/upms/lexical.py` | `86574982a3b67a082470ffc1f3dc0eec154a43cdd13e983617fdffa79be59658` |
| `src/upms/lifecycle.py` | `2de717569c745f79462d76b1c8a836c79e0a74ad93b87eabfea1519a2356b92d` |
| `src/upms/purge.py` | `28a66fa6d3efea60292129c22af3aa51ac59d1088f6c73b7b7489825f1870727` |
| `src/upms/README.md` | `8ecb5527bc194c441e967afa10624d05311be0244a0e3c6f1bdf718dd703ef9a` |
| `src/upms/scope_controls.py` | `5a91a2f422da1761b11e032a3b0e6f6547a326b06591849e6712af992bd6378d` |
| `src/upms/similarity.py` | `14350345fc35584c89bacbd4d649ed66b77c38f4ff024620475b5ca0d79d3697` |
| `src/upms/worker.py` | `96eb04a1f9c3be5e3d96ebe6e33c66e4668537ff1ba48e8e19847ad64ab0f9f9` |
| `tests/review_mutants.py` | `488b898326464c702e75805d51d15a45b8be3604637c2e2dc7a8cbc38d488ec1` |
| `tests/test_contained_restore_db.py` | `515afe9df2729f03277eaffc213c2f3a6bcf254ac73457e672bfa44a84727d63` |
| `tests/test_increment16c7_db.py` | `f5fcbbc10aa985c106aa279b868eafda1a1d064cbb332bd9a5d8c413bd084a5c` |
| `tests/test_increment16c_db.py` | `5760194342e2465e6fcf33ba20f34d5fdbdc08275e4fd31943892893153f3ab8` |
| `tests/test_index_e2.py` | `1cea670ce35abcd1d1a28f75d93b7cfb5c8a2d985b45ed1c0e5cc1debc1cf19e` |
| `tests/test_index.py` | `4439ce75ff7d499ebf9ce281aceb8050968061a0311eae24c103046ff59e77e9` |
| `tests/test_index_rebuild_db.py` | `779fb675eca08631b2dc8cfbc20a816742a7015b5933c2a20b01f7f1b05fdba5` |
| `tests/test_long_text_index_db.py` | `c3097fc43cce1f112f3054ce95ecc98a7f63a0a093146f56bed1d73e30a7ed8f` |
| `tests/test_worker_leases_db.py` | `9dfc37c9e996264a7b9810fb669d89a9c36ff866b3518235c2811157dcdf0037` |
