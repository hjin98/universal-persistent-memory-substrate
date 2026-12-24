# Increment 16c archive history file repair

24 December 2026 · SSDP 7.2.1 · D4 implementation by Codex for Claude review. The base is the supplied export of `2d9c9d0` with closure tests overlaid. Authority is [D4 0.85 §14.3](UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md) and evidence V-16 as amended by [D-215](UPMS_Owner_Ratification_Evidence_1_89_Amendment_5_2026-12-24.md). This is implementation evidence pending independent review and owner acceptance.

## Findings

- **F-S5-01 · F-S1-05 repaired.** After the existing command admission check, exactly 24 uppercase hexadecimal digits, a dot, eight uppercase hexadecimal digits and `.backup` receive exit status zero without creating a spool entry. PostgreSQL 16.15 emits that form. The streamed base carries the `backup_label` read by PostgreSQL recovery. UPMS extracts that base and its streamed WAL, checks the manifest's single timeline, and requires each complete segment in the cut before publication and replay. The archive history file supplies no replay input. The segment grammar and durable spool path are unchanged. [PostgreSQL filename format](https://github.com/postgres/postgres/blob/REL_16_15/src/include/access/xlog_internal.h) · [Base backup](https://github.com/postgres/postgres/blob/REL_16_15/src/backend/backup/basebackup.c) · [Recovery](https://github.com/postgres/postgres/blob/REL_16_15/src/backend/access/transam/xlogrecovery.c)
- **F-S5-02 · Timeline change remains a recovery boundary.** With archiving active at a timeline switch, PostgreSQL queues `.history` with priority. At a mid-segment switch it can also queue the old timeline's `.partial` when the segment lacks a ready or done marker. Timeline history carries ancestry. Ordinary PostgreSQL archive replay asks for complete WAL names. In a disposable promotion probe, PostgreSQL failed three times on `00000002.history`, leaving a `.partial` and complete WAL queued. Both forms still block the archive when they reach the head of the queue. D4 §14.3 requires continuous WAL for protected recovery and specifies no multi-timeline archive mechanism. The code comment reserves timeline changes for a separate recovery boundary. UPMS disables archiving in its staged recovery and promotion. [Timeline source](https://github.com/postgres/postgres/blob/REL_16_15/src/backend/access/transam/timeline.c) · [Partial at timeline switch](https://github.com/postgres/postgres/blob/REL_16_15/src/backend/access/transam/xlog.c) · [Archiver retries and priority](https://github.com/postgres/postgres/blob/REL_16_15/src/backend/postmaster/pgarch.c)
- **F-S5-03 · PostgreSQL exposes the failure.** The command exits 1 without its own error message. The probe saw PostgreSQL's retry log and `pg_stat_archiver.failed_count` and `last_failed_wal`. UPMS `physical_backup` status reports the latest unexpired published cut and the daemon's in-memory `last_failure`. Missing WAL can leave a cut pending without an exception, so repeated archiver failures can leave `last_failure` empty or stale and produce no daemon `replica_backup_retry` message. D4 §14.3 specifies recovery behavior. The archive diagnostics remain with PostgreSQL. [PostgreSQL archiver statistics](https://www.postgresql.org/docs/16/monitoring-stats.html#MONITORING-PG-STAT-ARCHIVER-VIEW)
- **F-S5-04 · Closure-test coverage limit.** `SecondaryWalInRealTime.settle` stops observing once all required names are durable. D-215 says to keep the worker running through the final deadline. Early success measures the observed delivery ages and leaves the remainder of that observation interval uncovered. The supplied closure tests were preserved byte for byte.

## Verification

| Run | Result |
| --- | --- |
| New archive-command regression | Baseline failed on exit status 1. Repair passed and left the spool empty. |
| `ReplicaContinuityLogic`, `WalOutcomes`, `SecondaryWalPath`, `ReplicaDailyBases`, `ReplicaBackups`, `ReplicaSpoolCustody`, `ReplicaHistoricalBase` | 27 passed. |
| `PhysicalCorruptionCut`, `PromotedNodeLoss`, `PromotedSiteLoss` | 3 passed. |
| `SecondaryWalInRealTime` | Passed in 379.9 s. All 21 commits delivered with no masks reported. Maximum ages were 64.4 s for 18 steady commits, 306.7 s for the first commit after restart, and 45.8 s for two idle-case commits. The last commit took 17.3 s. |
| Three named `s5_v16_` mutants | Refusing backup history, spooling it under a segment name, and acknowledging unsupported names each failed the intended test. The clean control used that same focused test. |
| `python tests/review_mutants.py --check-anchors` | 2,163 definitions, zero invalid anchors. |

Tests ran at niceness 19 with native Unix sockets. The real-time fixture used 16 MiB WAL segments, a 60 s archive timer and a same-host secondary, and checked complete decrypted WAL through each timed commit. Its forced-switch neighbor removes backup-history ready markers and exercises downstream delivery.

## Disclosures

F-S5-01 through F-S5-04 are the material findings from source inspection and tools. No agents were used. I produced, ran and reviewed synthetic regression, mutation, PostgreSQL promotion and restore evidence and read the prior closure report. The null envelope is PostgreSQL 16.15 on one host with local fixture storage. Production loads, capacity, power failure, off-site transport and resuming multi-timeline archiving were outside it. The synthetic site-loss restore case does not establish site-loss RPO or RTO.

Two product variants were evaluated on one lineage, the supplied baseline and the exact-name repair. The three mutants branch independently from the repair. The prior closure report describes a separate temporary repair whose exact bytes were unavailable. The filename and replay contract, rather than measured timing, determined the implementation. No held-out data informed selection.

I searched local active and archived workplans, semantic history and the D-206/D-208 authority branch for D1 1.22 F-31 and F-46.3 and D2 1.18 recovery and evidence obligations. The Astra 6.25 ledger and 6.28 review record Fable's F62-07 and the R-14 recovery lineage, with Codex residuals and closure under synchronous recovery, and Codex's R64-04 dependency and erasure finding, still applicable to added archive surfaces in A.38. D-208 records the end of Astra's SC-D205-R3-01 comparative-study suspension and carries F-D207-R3-01 as editorial. D-215 records F-S1-02/03 under the former timing rule. No new tension against accepted D1 or D2 surfaced. Hosted issues, private discussions and exhaustive predecessor history were outside the search.

## Changed files

The owner tool's file pins were inspected statically. None names a changed file. The digests below compare the supplied snapshot with this repair. This new report has no predecessor and is excluded from its own digest table.

| File | SHA-256 before | SHA-256 after |
| --- | --- | --- |
| `src/upms/replica_backup.py` | `edb827bbb03f2c8e4581012450e5110526c6bec3033da4b4a080e5bd1a713899` | `3d76b40e69dfd75f65f9b292ff1ce10af550adc7d0d034cf1264a49f38596479` |
| `src/upms/README.md` | `cc6f01c4875dea4a20d774a4af144611ff3eab9df9527df151c2433ae403f0f0` | `68693235b92a261cbd23d0a0ce5aff0f4df7adedc9cb25f63f0de626539a0e67` |
| `tests/test_replica.py` | `a115b6b0cd0af48bf28cbb461a6f0061f1ecb618e5756779b6b53cc23229e3ea` | `012959f49f80a6b706ef51d071aea1785ff945c5f447f789bfec155a71b07e14` |
| `tests/review_mutants.py` | `76c23c00565c9c08685adea872b1f7ade3c7673f8d8d2da7b53911c44f36d047` | `3d5034e4a835a84d052b65880c1071ba836b870d5ff00fb14ebc6b6cec20cb95` |
