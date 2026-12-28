# P111 round 2 · Slow or busy secondary storage

SSDP 7.2.1 · D4 0.86 with ratified amendments · schema 51

| Finding | Disposition |
|---|---|
| F-RP111-01 | Confirmed. Sync ciphertext every 128 MiB and verify the complete file and final name. Reserve base and WAL destinations before transfer. Transfer and verification run outside commit, backup-work and spool exclusions. |
| F-RP111-02 and lead | Confirmed. Productive work can keep a patient caller waiting. A critical-section timeout leaves custody unproved and refuses attestation. Ordinary captures stage before the transaction. Purge verifies a batch off-lock and checks its binding and epoch when recording the exit. |
| F-RP111-03 | The supplied copy lacks the lead's independent listings. The review probe reproduced 326 retained stages among 399 reported clean removals. Directory enumeration was left as supplied. |
| F-RP111-04 to -06 | Empty shards refresh scan progress. Expiry keeps its cutoff through clock rollback. Failed worker creation frees its slot. An independent binding probe removes the parked publisher's hand-over. |
| Frozen standby | A 0.5 s client query deadline closes the connection. The existing 2 s replay deadline credits only an answered matching head. |

| Path | Limit |
|---|---|
| Startup, enable and retry | 0.5 s for the initial and logged enable samples. Startup samples once and leaves an unproved target gated. Retry uses 15 s per step outside the log lock and records the binding before copying. |
| Capture and release | 0.5 s for the binding check and position-bound staging in the transaction. Ordinary staging and publication syncs get 15 s per step. Status and inventory read recorded evidence. |
| Recovery, expiry, resync and purge | 15 s per step for reads, listings and sync. Naming and unlinking under the commit fence get 0.5 s. The deletion barrier keeps its 2 s deadline. |
| Repository and attestation | 15 s per step for catalogue, base, WAL and rotation outside exclusions. Naming, custody inspection and reachability under a lock get 0.5 s. A duplicate tick skips the busy producer. |
| Disable and shutdown | Disable uses local proof. Shutdown bounds caller waits and defers descriptor closure until the workers drain. |

Fifteen seconds allows about 10 s for spin-up and margin over a 1–3 s operating step.
The mirror allows one active data worker and one short name probe. The repository allows one worker.
A timed-out install is undone before data readmission. **SERIOUS CHALLENGE (D3).** An issued syscall can
still take effect after timeout. Custody stays listed until removal is verified there or the owner attests for that target.

**Measurements.** On NVMe, 3,000 MiB went from 0/3 publications to 1/1 in 9.79 s. At modeled 150 MB/s,
320 MiB went from 0/3 to 1/1 in 2.88 s. Across 100 fast captures each, median latency was 540.3 then
533.8 ms and p95 was 591.5 then 601.5 ms. With 2 s syncs and 1 s listings, the entry tree refused
every first request at 1, 4 and 8 clients. All 13 captures completed with the repair. Refusals were
0/1, 1/5 and 6/14, all key deadlines. **SERIOUS CHALLENGE (D4 §15).** A healthy queue can reach the
60 s key deadline. The service preserves it and the same request can finish on retry.
Virtual-clock tests finished purge, 200-object resync, 320 MiB base and WAL. Disable stopped a late link.
Busy and slow repositories refused attestation.

**Verification.** Source +456/−231 against entry. All 564 whole-module cases passed with Unix sockets.
Modules were test_p106, test_p111, test_replica, test_restore_assembly, test_logged, test_objectstore,
test_deletion, test_backup, test_archive_custody and test_gateb_layout. All 14 operational Gate B pins
match F175, including layout b8e4026a…. Older dated hashes identify their commit snapshots. All 5,132
mutant anchors hold. The 18 new and 28 legacy faults died on intended cases. The index names the
updated purge, catalogue, cut and startup witnesses with their rules. [Fault index](../../scratch/logs/r2-fault-index.log)

**Closing.** Material findings were the two musts, the absent listing repair, the frozen standby query,
the repeated startup probe and the key deadline under load. Three variants were assessed. The review
diff preceded the single-lane repair and the final split. The entry tree was the control. The remaining
Gate B modules, live secondary mounts, power loss, real owner actions and full V-16 observation window
were outside the run. The tension search covered D4 custody, replay and deadlines, core §§12.7 and 14.2,
Gate B and P106/P110. F-P106-01/-02, F-RP106-05/-07 and F-RP110-03 remain open. D1 and D2 were outside scope.
