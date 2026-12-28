# UPMS increment 16c: boost, piece T1 · tests that evidence 1.89 asks for

- Date: 24 December 2026. Author: Claude (Opus 5.6), as D4 implementer. Not reviewed; the author does not accept it.
- Base: an export of commit d0a90b4. Method: SSDP 7.2.1. In force: D4 0.85 and evidence 1.89 with Amendments 1 to 6.
- Only tests, the mutant list and `tests/README.md` changed. Every file under `src` and `tools` has its old SHA-256.

## Result in short

| Item | State |
| --- | --- |
| 1. T148/T167 case B | Already settled by closure tests 1 and its two repairs. No new test |
| 2. X25 | New test on a running `upmsd`. One product finding, F-T1-01 |
| 3. X3 | The killed daemon and the restart existed. The manifests are now compared in full |
| 4. V-16 | The 60 s gap no longer applies (D-215). A commit record that itself crosses a segment boundary is now tested |
| 5. BK-10 (i) and the base backup | New test of the owner's command at a terminal. The folder of the base is checked. A restore now needs the archived log. One product finding, F-T1-02 |
| 6. W-18 | Settled in one process by closure tests 2. A short run with separate processes is new. It is no evidence for W-18 |

**Two new tests fail, on purpose.** They show F-T1-01 and F-T1-02. The product code is untouched.

**The stand-in.** This sandbox refuses Unix sockets. The process and replica tests ran in a throwaway copy in which loopback TCP replaces the sockets. The programs, PostgreSQL, the files and the archive command are real. These results are not evidence with real sockets. The list to run outside is at the end.

## Findings

**F-T1-01: an embedding can start while refused indexing still waits.** Minor.
- Rule: D4 §16, processing queue: "Priority order: barriers and purge; capture; indexing; embedding." X25: "capture before indexing before embedding".
- Course: the worker takes one list of jobs per pass (`worker._serve_lane`). A capture is at work, so each indexing job is refused with `processing_deferred`. The capture ends before the worker asks for the embedding. The embedding then starts, and the indexing waits for the next pass.
- Evidence: `QueueOrder.test_X25_no_embedding_starts_before_the_indexing_that_a_capture_held_back` fails each time. The end of the capture is placed by the test, so this shows that the order is possible, not how often it happens.
- Effect: the indexing is late by one embedding job and one pause of the worker. Nothing is lost.
- Reading: the test takes the order as strict within one pass. If D4 means only the order of the list, the sentence needs to say so.

**F-T1-02: after a restore the owner can be locked out by two rules that wait for each other.** Material.
- Rule: D4 §14.5: "Disabling the replica is accepted during an outage, when the local log is complete." The only exception named for a restored instance is the wait for its continuity attestation. In the test that attestation is given.
- Course: the online replica was enabled. The machine is lost, and an archive and the log copy survive. One log entry has no decision, so its scope is contained. There is no replacement standby.
- `upms restore resolve` is refused: `replica_unavailable{replacement_standby_required}`.
- Switching the replica off is refused: `restore_unresolved`. The entry of the switch is admitted against the owner's scope, which is the contained one (`logged.py`, admission by `result_scope`).
- The schema allows one scope for each owner. So on an instance with one user, any unresolved entry blocks the switch.
- All other calls but `ping`, `status`, `backup_status` and the plain inventory are refused in this state. A replacement standby may be the way out. I did not test that.
- Evidence: `UnresolvedRestoreWithoutStandby` fails with `restore_unresolved`. The refusal of `resolve` was seen in a probe run (`bk10probe.log`); the test does not assert it, since a repair could allow either step.
- I read this as a defect of the product and not of the text. D4 §14.4 closes the scope, and the backup configuration belongs to no scope. If the owner of D4 reads it otherwise, §14.4 and §14.5 need a sentence. I raise no SERIOUS CHALLENGE.

**F-T1-03: a boundary case of V-16 was unsteady.** Test defect, repaired. `SecondaryWalPath` filled a segment and expected the next commit to cross the boundary. On the busy host another writer sometimes wrote about 350 kB first, probably autovacuum (not traced). The case failed in two of five runs on this loaded host, before the repair. It now tries up to five times and still asserts the crossing.

## What is now checked

**1. T148/T167 case B.** `test_T148_T167_case_B_...` compares counts, estimates, offers and sizes with the clean world and with the clean world stopped at the same point. I read it and ran it again. Left as before: only the coordination route is cut, and similarity search is off.

**2. X25** (`test_increment16c8c_db.QueueProcesses`). `upmsd`, `upms add` and `upms-worker --once` are processes of their own.
- A real capture waits in its commit, because the test holds a table lock. Both lanes start nothing. `upms status` shows the capture and the deferral.
- The capture commits first. The next pass starts the waiting jobs in the order of the queue, with the embedding last in the ordinary lane.
- A capture goes through while an index job is held in the middle.
- Only the host volume is reported full, by a wrapper around `os.statvfs`. Captures, indexing and embedding get `disk_reserve`. Records and stored bytes stay the same. Work goes on once there is room.

**3. X3** (`CrashStorage`). Two notes and one record with a restriction tag are captured. The manifests of the killed attempt and of the retry must each name exactly the two notes with their classes and tags, list the tagged record as excluded, and hold the processor, the hashes of the model files on disk, the program version, the policy revision and a snapshot before the manifest's own commit. The retry's snapshot is later than the first.

**4. V-16** (`SecondaryWalPath`). A deferred trigger holds a capture just before its commit record. The segment is filled up to 16 bytes, and the commit is released. The record begins in one segment and ends in the next, and both must arrive whole. The clock is moved by the test, so this says nothing about time. The earlier real-socket run covers the 900 s; I read its log and did not repeat it.

**5. BK-10 (i)** (`test_increment16c5_db.SetAsideAtATerminal`). A correction and a redaction reach the log and nothing more. The machine is lost, and the originals are missing too. At a pseudo-terminal:
- `--reissue` is refused with `reissue_replacement_lost`. No canonical row and no byte of the log changes, and the scope stays contained.
- `--set-aside` shows entry and warning before the question. "no" decides nothing, "yes" resolves.
- After the review and `repair-payloads` both originals are served. A new redaction works.

**Base backup.** Each file of the base, and now its folder's name, must be durable before the inventory lists the base as current. **Restore from a base.** `PhysicalCorruptionCut` makes two captures after `pg_basebackup` and before the cut, in different segments. The segments come from PostgreSQL's own archive command. Both captures and their payloads must be there after the restore.

**6. W-18** (`ServedGrowth`). The same three programs grow the directory by 64 MiB to the reserve. Captures and indexing are then refused, while a suppression and a purge finish. The allocation is 4 GiB, not the row's 12 GiB. Most of the growth is PostgreSQL's log. The 12 GiB case (`FullGrowth`) was not repeated.

## Left open

- F-T1-01 and F-T1-02 need a decision or a repair.
- W-18 at 12 GiB with separate processes. Large files are still not indexed there (F-CT2-01).
- X25: the full volume is a report by the wrapper, not a full disk. Queue saturation is covered only by the older in-process cases.
- X3: `lineage_exclusions` and the `fields` of each input are not compared.
- BK-10 (i): the undecided entries are made by a failpoint after the local append, and the archive is built by the test.
- The wrapper of `pg_basebackup` runs in the test's process, as do the daemon and the backup worker of the replica tests.

## Mutants

Eleven new ones, prefix `t1_`, in one block at the end of the list. `--check-anchors`: 2294 definitions, 0 invalid. All eleven fail. `t1_v16_bundle_folder_not_synced` survived my first check, which asked only that the folder was durable in the end. The check now compares with the time of listing. `t1_t13d_restore_stops_at_the_base` fails because the product itself refuses the restore (`recovery_cut`), before the test looks for the captures. `t1_x25_sweep_before_the_queue` fails where the test waits for the first refusal.

Older mutants, run against the new tests too, all fail: `s7_x25_only_the_allocation_is_watched`, `s1_x25_embedding_ignores_capture`, `s1_bk10_no_warning_for_a_redaction`, `s1_bk10_disposition_before_refusal`, `s7_v16_filled_segment_omitted`, `o2_w18_captures_admitted`, `o2_w18_indexing_and_embedding_admitted`, `o2_w18_purge_waits_for_room`.

The two failing tests have no mutants: they fail already.

## Runs

Whole changed modules in the stand-in, 24 December, on a loaded host (load 5 to 98). Repeats on 25 December with a load of 3 to 13. Processor time is that of the test process alone.

| Module or class | Tests | Result | Time |
| --- | --- | --- | --- |
| `test_restore_assembly` | 45 | 3 failures: F-T1-02, and two restore cases that ran out of time. Both passed when repeated | 2706 s |
| `test_replica` | 69 | OK, with `SecondaryWalInRealTime` | 1522 s |
| `test_increment16c8b_db` | 85 | 1 error: BK11d | 1031 s |
| `test_increment16c8c_db` | 33 | 1 failure: F-T1-01 | 1020 s |
| `test_increment16c8a_db` | 32 | 1 failure: V2 | 886 s |
| `test_increment16c5_db` | 23 | OK | 318 s |
| `test_allocation_growth_db` | 4 | OK, `FullGrowth` skipped | 111 s |
| `test_increment16c5_round2` | 8 | OK | 34 s |
| Repeat: `SecondaryWalPath`, three times | 1 each | OK each time | 57 to 65 s, 3 s processor |
| Repeat: `QueueProcesses`, `SetAsideAtATerminal`, `CrashStorage`, `PhysicalCorruptionCut` | 5 | OK | 277 s, 86 s processor |
| In the tree itself, no stand-in: `test_increment16c5_round2`, `WalOutcomes`, `QueueOrder`, `QueueCases`, `ShortGrowth` | 17 | 1 failure: F-T1-01 | 206 s, 29 s processor |

- **V2** (`RecoveryOrdering.test_V2_node_loss_installs_keys_...`) fails each time with `recovery_log_unavailable copy=offsite reason=unreachable`. With the unchanged tests it fails in the stand-in with the same message. So it is not from this piece. I take it for a limit of the stand-in; only a run with real sockets can show that.
- **BK11d** (`ArchiveCases.test_BK11d_real_daemon_refuses_connections_...`) fails with `connect_ex(): AF_INET address must be tuple, not str`. The stand-in does not replace that call. I did not run it with the unchanged tests.
- One earlier run in the tree had an error in `RewriteHorizon`: PostgreSQL needed more than 50 s to sync its files at a high load. The repeat passed.
- `ServedGrowth`: the peak was 0.3 to 16.6 MiB over the reserve boundary in the runs that reached the end. The allocation ends 2 GiB above that boundary.

**To run outside with real sockets:** `test_increment16c8c_db.QueueProcesses`, `test_increment16c5_db.SetAsideAtATerminal`, `test_increment16c8a_db.CrashStorage` and `RecoveryOrdering`, `test_increment16c8b_db.ArchiveCases`, `test_restore_assembly` (whole), `test_replica` (whole), `test_allocation_growth_db.ServedGrowth`.

## Questions of the brief

- **Findings.** F-T1-01, F-T1-02 and F-T1-03 above. I started no agents.
- **Realized results, null envelope.** I produced and read test results; no gate evidence. Examined: the six items, their rows, the D4 sections named here, the runs listed above, and the last real-socket log of V-16. Not examined: anything with real Unix sockets, the 12 GiB case, search quality, and rows outside the six items. Materiality: a wrong, lost or unreachable record, or a rule of D4 not kept.
- **Variants.** Yes, a lower bound of 18 changed states of tests after a result. X25 process test: 3. BK-10 (i): 5, among them two ways of making the entries that were dropped (a replica instance, which showed F-T1-02, and a second scope, which the schema refuses). W-18: 7, for the load (files, pauses, room), a wrong outcome name, a wrong argument, and a wait for the first finished jobs. V-16: 3. The criterion was that the course of the case really happens; no expected product answer was relaxed. The W-18 load was chosen by results on this host. There is no held-out data. All from this one session.
- **Accepted D1/D2 authority.** No judgment here rests on it. For the two product findings I searched the active workplans and `history/` for an earlier record and found none. I did not search other branches or the host's session logs.

## Changed files

| File | SHA-256 before | SHA-256 after |
| --- | --- | --- |
| `tests/README.md` | `3f139edee8c5f071174c91134d2ffb59ac285bbf5c8afac9b6af599ad16dfec4` | `e4e4bb680ef07c147033d99cb4c31e46b0303d2ffff40a3a9e06d6471715a493` |
| `tests/review_mutants.py` | `668f5f7a8da8978445366578507321aa88df3ff6b17f40eac1e51ee1862d765c` | `cdf51792f21bc2c4df7c111b76536d08759ee75547065c20e3772999a4eba4c0` |
| `tests/test_allocation_growth_db.py` | `3365b4fc1dedf052b92562627b3226101ad2bbd20ed674c34b862d711f56e932` | `94f861432af1500e02dc12773bb14044b9a4c4a637e5f8a4686268d42a61f0e2` |
| `tests/test_increment16c5_db.py` | `8980dc986b732cd723dfe9d108b120c1d58b2b2c88f57313ae9d47f6365a411b` | `56f3dc9e6bbd80f95bccbc073e6ca8dcd2462a6c876a6752828258d197318b00` |
| `tests/test_increment16c8a_db.py` | `e5b1b83d888bd8c9ed1461c4d6f28c555415231200f8d65329998049069cbae1` | `be77f304db23271be3d665ddbe820c285711525973b10a018e472aa3f472423e` |
| `tests/test_increment16c8b_db.py` | `f6bfe16a24d3669ec4ecac47a2e3260336f49ee52bba403c8371ec5946b36c6d` | `c4697b4d2a37a93a0947e4c2eddacf7dc2abbf33d135274e8ab0aa4a7a002466` |
| `tests/test_increment16c8c_db.py` | `eeda53c1a31fa457d230567218d0836efcafc8e20df1bad5d2b990982458b142` | `a5b00d889a37263bb4e1189631c0f7a71ded5a56bdb2007a8fe22c5118985b06` |
| `tests/test_replica.py` | `c7a8ad9b040faa7a12e44267e1d2d24600a3463cf1fb527bbbab3cb542e7248c` | `49e5d43aac2f8bf39abf164099e337277803686b726fa9b95b89be944c33d369` |
| `tests/test_restore_assembly.py` | `5452a1432b53422d6c8b0d66cff952de995bed6338e63c3bfd325d053bf89c60` | `8ea932db6e96369d0750480a627408853165b15aeb30aa803d625f5b50d8522f` |

The other 499 files under `src`, `tests` and `tools` are unchanged. No file was added or removed.
