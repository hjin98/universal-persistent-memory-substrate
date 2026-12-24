# UPMS increment 16c: closure tests, part 1 and V-16 · second repairs

- Date: 24 December 2026. Author: Claude (Opus 5.6), as D4 implementer. Not reviewed; the author does not accept it.
- Answers `UPMS_Increment_16c_Closure_Tests_1_Sol_Recheck_2026-12-24.md` (F-S1R-08 to -14). Method: SSDP 7.2.1.
- Case texts: evidence 1.89 and D4 0.85 with Amendments 1 to 5.
- Only tests, the mutant list and `tests/README.md` changed. `src` and `tools` are identical to commit 2d9c9d0.

## Result in short

All seven findings are true in substance. Five are repaired in full; F-S1R-08 and F-S1R-12 are repaired up to a limit named below. One test stays red on purpose (cached key copies, F-S1-01). There is no new product finding.

| Finding | State |
| --- | --- |
| F-S1R-08 ENC-1 (g) | Exact key, version and holder. Worker lease, replica and physical copies are left |
| F-S1R-09 T148/T167 | Repaired |
| F-S1R-10 X25 | Repaired, with the host-volume cut |
| F-S1R-11 V-16, publication | Repaired |
| F-S1R-12 V-16, origin | Repaired. A commit record that itself crosses a boundary is tested offline only |
| F-S1R-13 V-16, timing | Repaired |
| F-S1R-14 V-16, daily cut | Repaired |

**The stand-in.** This sandbox refuses Unix sockets. All replica tests ran in a throwaway copy where loopback TCP replaces the sockets. The PostgreSQL servers, the archive command, the backup worker and the files are real. **None of these results is D-215 evidence for V-16.** That needs real sockets, `UPMS_V16_FULL_WINDOW=1` and an owner's decision about the host.

## Per finding

**F-S1R-11** (`DurableNames`, `wal_outcome`, `WalOutcomes`).
- A time now belongs to one state of a file (device, inode, size, modification time). `wal_outcome` asks for the state of the very file whose bytes it compared. The file must be synced before the sync of its directory begins.
- The reviewer's trajectory is an offline test: wrong bytes durable at 10 s, the right ones visible at 899 s give "publication not confirmed", and after the sync at 901 s "late".

**F-S1R-12** (`SecondaryWal.verified_start`, used by the timed cases and by `SecondaryWalPath`).
- The origin comes from the primary's own log: from the end of the base backup to the product's mark at the recovery cut. The published descriptor must name exactly these segments and this end.
- The four files of the base must be durable, the segments whole and durable, and the opened base must pass `pg_verifybackup`.
- The four older mutants now begin after the base is published, so they fail at the outcome of the commits and not in the setup.
- A new commit begins in one segment and ends in the next. Mutant `s7_v16_filled_segment_omitted` leaves out the first of the two: only this commit is "missing".
- Each commit is recorded with its timeline and the start and end of its commit record.

**F-S1R-13** (`begin`, `masks`, `settle`).
- PostgreSQL says in its log, at level `debug1`, that a switch came from its timer. The fixture sets this level on the primary. A switch without this line makes the case inconclusive. `SecondaryWalPath` shows that the fixture's four forced switches are counted as forced; the timed runs show that the timer's are recognized. The comparison is by number, not switch by switch.
- The steady stimulus ends after 600 s at the latest. If the timer has stopped, the missing segments are then reported.
- The worker must be alive at the end, with a pass completed in the last 60 s. A throwaway product whose worker stops after 700 s delivered everything in time and failed here in all three cases.
- Activity is counted from the first commit to the actual end. Build, settings, archive command, secondary target, restart and workload are printed before the first commit, and the settings must be the same at the end.

**F-S1R-14** (`ReplicaDailyBases`).
- Each simulated day has a new capture before its base. Descriptor, key inventory and payloads are opened and compared with the records up to that cut, the payloads byte for byte.
- At seven days the test compares the exact identities, each with its state, and all files including `cut.age`.
- Mutants: a stale payload snapshot, a stale key snapshot, a stale descriptor, and a descriptor that outlives its base.

**F-S1R-09** (`MatchedWorlds`, `WithheldKeys`, `DeliveryAndCoverage`).
- `content_ref` is counted from the excerpts, once as they stand in the JSON and once as in the text. `structure_ref` is the rest (D4 10.10). `WithheldKeys` checks the sizes too.
- The submitted key ID may appear once, in the plan's repetition of the question, and nowhere else.
- Both identifier controls compare the worlds with no segment open and with all open. The number of opened segments must agree; only the measured milliseconds are left out.

**F-S1R-10** (`QueueCases`, new class `QueueOrder`).
- Two scopes wait for the same kind of indexing. The worker's starts are compared, job by job, with the queue at the release.
- New test for the host volume: the allocation has room and only the volume is full. Capture, indexing and embedding are refused, and every record and stored payload is unchanged.

**F-S1R-08** (`KeyCopies`).
- The red test compares key, version and holder. D4 gives no form for the holder's identity, so the test uses the daemon's name in D4 3.1, `upmsd`. The finding asks for an identity bound to the live daemon; no text asks for that. If the repair chooses another identity, a reading has to say so and the test follows.
- With a simulated repair the test passes for `upmsd` and fails for an invented holder.

## Still not covered

- ENC-1 (g): the worker's lease, copies in the replica and in physical backups. ENC-1 (h) and the barrier part of (i).
- V-16: durability of the name of the base's own folder; a real commit record across a boundary (it is a few dozen bytes, and the range arithmetic is tested offline); a file sync that ends during the directory sync (excluded by the order in the code, without a test); restoring from a base.
- T148/T167: only the coordination route is cut, and case B runs with similarity search off.
- X25: one of the waiting jobs always belongs to the other lane, so two scopes compete in one kind of indexing only.
- X10: the pending entry under an unknown schema (**SERIOUS CHALLENGE F-S1-04 stands**). BK-10: the prompt over the real command and socket. X3: exact membership of the manifests.

## Must still run with real sockets

- `test_replica`: `SecondaryWalInRealTime` (with the full window), `SecondaryWalPath`, `ReplicaDailyBases`, `ReplicaBackups`, `ReplicaCases`, `ReplicaArchiveCase`, `ReplicaNodeLoss`, `ReplicaMirrorCases`, `ReplicaSpoolCustody`, `ReplicaHistoricalBase`.
- `test_increment16c8a_db`: `CrashStorage`, `RecoveryOrdering`, `DaemonFencing`, `RetiredNamesMirror`.
- `test_increment16c6c_db`: `VoidAfterProcessDeath`, `RoundTwoMirror` (this file did not change in this round and was not run).

## Runs

`nice -n 19`, at most six test processes. Every changed module ran completely on the final code.

| Run | Result |
| --- | --- |
| `test_replica`, stand-in, full window | 69 tests, passed, 1416 s |
| `test_replica`, native | 69 tests, 36 skipped, the rest passed |
| `test_increment16c8a_db` | 36 tests, 5 skipped, 1 error: `RetiredNamesMirror`, needs a Unix socket |
| `CrashStorage`, stand-in | 2 tests, passed |
| `test_increment16c8c_db` | 27 tests, passed |
| `test_increment16c8d_db` | 13 tests; only the red cache test fails, in two states |
| T148/T167 classes and `QueueOrder`, three times side by side | 3 of 3 passed |
| `SecondaryWalPath`, stand-in, three times side by side | 3 of 3 passed |
| Mutants: 15 new, 14 from the earlier rounds, 3 `c15b` ones of the daily bases | All 32 fail, each at an assertion of the test it names |
| `review_mutants.py --check-anchors` | 2178 definitions, 0 invalid |

V-16 in the full window, on a development machine that ran other tests at the same time:

| Case | Commits | Oldest age | Watched after the last commit |
| --- | --- | --- | --- |
| Steady, three timer switches | 18 | 61.9 s | 900 s |
| First commit after a restart | 1 | 304.9 s | 900 s |
| Last commit after idle | 2 | 44.4 s | 900 s |

All 21 commits were delivered, and nothing but the timer closed a segment.

## Statements

**Findings.** F-S1-01 and the SERIOUS CHALLENGE F-S1-04 stand. My tools and scripts gave no other material finding. No agents were used.

**Realized results.** I produced and read synthetic test results, the V-16 ages above, and those of two more timed runs of three cases each (next paragraph). I examined the logs of the runs above and, for each mutant, the failing assertion. I did not examine real sockets, the rest of the suite, a live host or real user data. Outside this list I make no statement.

**Variants.** All were judged by the same criterion: the case's words hold on the unchanged product, and the named mutant fails.
- V-16 timed cases: 2 versions of the test and 3 runs. The first version, without the full window, passed in 345 s with oldest ages of 65.2 s (steady), 305.3 s (restart) and 44.3 s (idle); its record of the last pass was slightly wrong and was corrected. The second is the final one. The third run is the product with the stopping worker: oldest ages 62.7, 305.3 and 44.1 s.
- Daily bases: 2 versions; the first had an error in a query.
- T148/T167: 3 versions; in the first two a control had no segment to open when it ran alone.
- X25 order and host volume: 2 versions each; the first expected every kind of indexing in one lane.
- Mutant `s7_x25_embedding_ignores_the_reserve`: 2 versions. The first removed one of two gates and survived, because the second gate still refused. The final one removes both.
- `s7_v16_base_backup_shortened`: the test's check became an assertion instead of an error.
No held-out data exists, and no product variant was selected.

**Recorded tensions with D1 or D2.** I relied on no text with an open tension against D1 or D2 that I know of. I made no new search; the review lists its own. F621-01 (T148) is answered in evidence 1.89 by the two cases, which I followed. The 60 s of the old V-16 is superseded by D-215.

## Changed files

| File | SHA-256 before | SHA-256 after |
| --- | --- | --- |
| `tests/README.md` | `9cf1986d10c5db3fbb809a198f375af22542c5807e7efd3cd5a16587ede90226` | `e0a803e3d7977837d06fccd156e7a51757747cc08bad75af5cbee341c6ebf2b6` |
| `tests/review_mutants.py` | `3d5034e4a835a84d052b65880c1071ba836b870d5ff00fb14ebc6b6cec20cb95` | `8b354559e987cbb5c143a98735e454b6e9cd6ca660bdd1ab91d3c4a53a7d3503` |
| `tests/test_increment16c8a_db.py` | `bcf00f04d619dbaab2e6c7b7c82356e8bbaeeb351b2578e6d0493f4a2542e42e` | `56880b14060200dad5ff83c73e6d3856c382bb3d1444c0bbc253ccd7a73ad879` |
| `tests/test_increment16c8c_db.py` | `2cd747f55dfecd3de12f1ebd51ee58e34a84d709762341fa7ffdeb7b56499147` | `463242274a4e0dea40452dec19ad0bd5eb3501dfc1d7e3b45e67c67324adf4cd` |
| `tests/test_increment16c8d_db.py` | `3a0728a0c006ed97e7310e5201972d42382f4d9cbdf1a5d3ab144fb9683dc819` | `cdda982e6b421136bd0f14d196892be3f7ea0f6fed15d1867bea97e523c2758e` |
| `tests/test_replica.py` | `2167c1e576a4e1374c2046ad6a9f27f6cd1f4f62795be584781f20cf4b4c65c6` | `c7a8ad9b040faa7a12e44267e1d2d24600a3463cf1fb527bbbab3cb542e7248c` |
