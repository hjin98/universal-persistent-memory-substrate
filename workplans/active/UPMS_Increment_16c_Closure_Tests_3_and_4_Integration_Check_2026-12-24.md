# UPMS increment 16c: closure tests, parts 3 and 4: integration check

- Date: 24 December 2026. Author: Claude (Opus 5.6), as integrator. Same model family as the author of the tests, so this is **not an independent review**, and no case is counted as closed.
- Subjects: `UPMS_Increment_16c_Closure_Tests_3_Report_2026-12-24.md` (15 files) and `UPMS_Increment_16c_Closure_Tests_4_Report_2026-12-24.md` (7 files, built on part 3), on commit 0b95421. `src` and `tools` are unchanged.
- The reports are kept as they were written. Where this record says more, this record is the later one. The hashes in the reports are those of the hand-over; the changes below came after.

## What is committed, and what is held back

- **Changed after the hand-over.** The run with real sockets showed three faults of the tests, not of the product:
  - The log scan counted the random names of the servers' own test directories as payload (26 lines, all from PostgreSQL's "listening on" and `cp` messages). `log_custody.py` now leaves out the words of the directories in which a server keeps its log. A new control test covers this.
  - The log scan's own files were counted as writes of the command line (`test_increment16c6c_db`, 26 writes). The test now leaves out that one directory.
  - The memory scan of Q4-6 sometimes read a heap that shrank under it. The heap no longer shrinks there. Before: 1 of 8 runs failed. After: 16 of 16 passed. The held-back test still fails.
- **Held back:** `Residue.test_Q4_6_no_last_word_of_a_search_stays_in_memory`. It fails, and it should: it shows F-CT3-01. It goes in with the repair, as the key-inventory test of part 1 does. Its text:

```python
    @with_freed_memory_overwritten
    def test_Q4_6_no_last_word_of_a_search_stays_in_memory(self):
        query, _ = self.searched("searched text {}")
        self.assertEqual(live_copies([query]), [0], "a live native allocation holds the query's last word")
```

## Tests, run with real Unix sockets

**Whole suite, on the tree of part 3 as handed over** (without the held-back test, before the changes above): 254 units, 3,141 tests, 3 skipped. 247 units passed and 7 did not:

| Unit | What failed | Cause |
| --- | --- | --- |
| `test_increment16c8b_db`, `test_restore_assembly`, `test_increment16c8e_db`, `test_increment16c6c_db.RoundTwoPromotion` | the log scan at the end, 26 lines; every test passed | the scan's false alarm; repaired |
| `test_increment16c6c_db.RoundTwoProcesses` | 1 test | the scan's own files; repaired |
| `test_increment16c8d` | 1 test | the shrinking heap; repaired |
| `test_gateb_b3_glue` | 2 tests | F-CT3-03, the host's new C library; **still failing** |

**The changed units again, on the committed tree** (parts 3 and 4, after the changes above): 12 units, 245 tests, 2 skipped. 11 units passed at once: `test_credentials`, `test_increment16c6c_db.RoundTwoProcesses` and `.RoundTwoPromotion`, `test_increment16c8a_db`, `test_increment16c8b_db`, `test_increment16c8d`, `test_increment16c8d_db`, `test_increment16c8e_db`, `test_increment16c8f_db`, `test_log_custody` and `test_upgrade_matrix_db`. In `test_restore_assembly` 1 of 44 tests failed once (F-CT3-04); the unit passed when repeated. The log scan found no payload in any of them.

So the whole suite did **not** run in one piece on the committed tree. The committed tree differs from the tree of the whole run in 11 files under `tests`.

**Mutants, part 3.** All 13 `o3_` mutants fail at an assertion of every test they name, and so do the older mutants that now name these tests (2 for BULK-1, 3 for BK-4, 1 for W-4). The other older mutants of these cases were not run again here.

**Mutants, part 4.** The 5 mutants that need Unix sockets ran here. Each breaks the test it names: 4 at an assertion, and `o4_bk11_live_restore_keeps_service_hashes` with the error `unauthenticated`, because the new service credentials do not work under it. The 12 others were run by the author only.

**Reading.** Part 3: the scanner, the clock, both new test modules, the scanner's tests, the mutants, and most of the changes to the older modules. Part 4: the observation of child processes, the changes to `test_credentials`, most of those to `test_increment16c8b_db`, and the upgrade tests. `UpgradeOfPredecessorRecordsDb` ran here against an export of d623bf4; it was not skipped. The removed older tests are replaced by stronger ones for the same case texts.

## Findings

**F-CT3-01, confirmed (product, low).** The analyzer's stemmer keeps the last English word of a search in memory until the same thread stems another word. Q4-6 allows the query text only in its encrypted plan. Run with real sockets, the held-back test finds one live copy.

**F-CT3-02 (product, low).** A search in a contained scope loads the embedding model and embeds its query, although tier A is unavailable there (D4 §14.6). BK-3 says that the local model process loads nothing. The report leaves open whether D4 allows it. No reading of D4 needs that vector, so the repair satisfies all of them: embed a query only if a scope it searches can use the vector. The test's present allowance then goes.

**The second open point of the report needs no decision now.** D4 §14.4 calls a `restore_unresolved` scope "closed", and the product refuses every read there, the owner's too. The product agrees with the text. The next revision of D4 should say so in §14.6 in one sentence.

**F-CT4-01 and F-CT4-02** of the part 4 report are taken as reported. The second is repaired there: a failing test no longer prints a secret. The secrets it printed once were synthetic and belonged to throwaway instances.

**F-CT3-03 (host, Gate B).** Two tests of `test_gateb_b3_glue` fail since this morning, on this tree and on 0b95421 alike: `test_T14_anchor_restore_records_after_real_stop_and_post_stop_sample` and `test_supervisor_runs_both_postmasters_and_native_clients_in_one_attempt`.
- Ubuntu's automatic update of 24 December, 06:17, replaced `libc6` 2.35-0ubuntu3.19 by 3.20. Gate B pins the system loader and C library by fingerprint (D2, route (i)) and refuses with `b3_initializer_loader_unproved`. **The guard does what it was built for.** The installed files match the package's own checksums.
- The pins are in `tests/gateb_b3_initializer_fingerprints.json`, a file of the staging manifest r8. I did not change them. New values, for the owner's decision: loader `51ef4809d4bef7f5f3a521c2c5af682cd777554a52c3ddd7b1be3f492eca0ad1`, libc `c7d1c3f3650a75cfca10e5dc4878552620ee1d7599b6d6b3746845a655769ac5`.
- **Consequence for operation.** Under route (i) every update of the C library stops this Gate B step until the pins are approved again. Route (i′), where the package brings its own loader and C library, avoids that for these two files.
- The same update installed kernel 6.8.0-163. The Gate B host records name 6.8.0-149. The next reboot changes the kernel.

**F-CT3-04 (open, seen once, not explained).** `ArchiveRestoreCommands.test_BK11g_test_restore_loads_keys_replays_and_preserves_live_secrets` failed once on the committed tree. The process `upms restore test` did not reach the point `restore.mid_load` within the test's 30 s. It was alive and had printed no diagnostic.
- The test passed in the whole suite, and its file is unchanged.
- It did not come back in 40 further runs: 34 of this test alone and 6 of its whole unit. 5 of those 6 and all 34 had a limit of 150 s in place of 30 s.
- The step took 3.5 s alone, 6.4 to 6.9 s in 5 units side by side, and 9.5 to 11.1 s with 14 copies side by side. The code of 0b95421 took the same time (17 of the 34, and 2 of the 6), so the log scan does not slow it.
- So load of this kind does not explain a wait of more than 30 s. **A rare hang of the restore is not excluded.** If it comes back, the process's stack is needed; the test does not record it today.

## F-CT2-02, continued from part 2: the cause, and the time

**The cause is traced now.** Part 2 inferred it.

| Text being identified | Walk of a directory with 1,200 files beside it |
| --- | --- |
| none | 0.004 s |
| 16 KiB | 1.1 s |
| 64 KiB | 4.5 s |
| 256 KiB | 7.2 s |

- Identification makes thousands of short native calls that hold the interpreter lock. Each file system call of the disk monitor's walk waits for one of them. A sample is valid for 3 s.
- A single native call held the lock for at most 0.02 s on prose, and for 0.83 s on 32 KiB without sentence ends.

**Part 2 was too pessimistic about time.** It said that a repair would not shorten the identification.

- One core needs about 73 s per MiB of prose, in proportion to size. Text without punctuation needs about 21 s per MiB.
- The library's batch calls work in parallel. On 1,817 generated sentences they gave the same run boundaries as the serial calls, and the same first three languages with confidences equal to six decimals. With 8 threads they were 7 times as fast.
- For 1 MiB of prose the two main batches took 5.0 s and 2.2 s. The check at each clause boundary comes on top and was not measured in a batch. One to two minutes for 10 MiB is an **estimate**.
- So D4 §8.3 probably needs no amendment. If the repaired product takes several minutes for a permitted file, the question of part 2 returns.

## Limits

- Development host, synthetic text, other work running at the same time. The pilot host was not used.
- The walk was measured in one process with `lang.tag` in a second thread, not in a running `upmsd`.
- **Variants.** Timing: three text generators and sizes from 16 KiB to 1 MiB; all results are given or summarized here. No result was left out because of its value.
- **Null envelope.** I ran and read the results above. I did not examine the replaced older mutants, the physical copies of a real service, or any real UPMS data.
- **Tensions.** Nothing here rests on D1 or D2. I made no new search for recorded tensions; the reports name their own.
