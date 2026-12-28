# Increment 16c, boost P9 — 25 December 2026

Implementer’s record, SSDP 7.2.1, D4 0.85 and evidence 1.89 through Amendment 6. One supplied tree, no migration or contract change. Independent review and owner acceptance remain open.

## Repairs and checks

1. **F-T1-02, RL-1.** A decision about the replica inherited its receipt scope's containment. The owner can now turn an active replica off under §14.5 before settling the entries. Reauthentication, authorization, the continuity gate, log checks and the refusal to execute an unresolved retry still apply. The socket restore reaches a committed resolution. The in-process test uses a stand-in for replica mode control and checks that containment still blocks other changes.
2. **F-T1-01, X25.** Capture could end after refusing indexing and before the next embedding request. The ordinary connection remembers that refusal until its next schedule. The reserved sweep has its own lane. Both the forced interleaving and the real process case passed.
3. **P2 §6.2, R-14.** Tier A kept the original plaintext across fresh unwraps. The worker checks headroom before the first split, watches the earlier of the two source deadlines, drops the chunker, reloads the fields and payload, and skips consumed windows on replay. A simulated clock gives 39 s to split and 8 then 4 s to embed. Each of two windows of the same chunk reaches the model once. The megabyte fixture retained all 197 passages across six segments. A second copy without progress fails the unit. A step that blocks to expiry still ends the worker. Splitting again can cost time on a large input.
4. **Elapsed time.** The common connection builder starts core, worker and administrative sessions in UTC. On a database set to New York, an interval of one day across spring forward was 23 hours in the control and 24 in all three product sessions. This covers the session dependency of purge, bulk confirmation, waiting spans and release.

## Checks and limits

The pinned environment and inputs were one level above the stated paths. A short alias for the scratch directory made Unix sockets fit. At most two concurrent test runs, each at nice 19. Only the test fixtures and synthetic inputs were used.

**720 distinct cases passed** across 25 modules, counting a repeated case once. The table lists modules and selected classes by log.

| Log | Results |
| --- | --- |
| backup | 115 backup and 21 logged passed. Long socket names caused eight restore errors and 62 skips. All those cases ran again below. |
| switches | 137 passed. Replica, restore assembly, logged, the contained switch and long capture. The restore used real Unix sockets. |
| sessions | 133 passed. Daemon, release, deletion, index E2, increments 16c7 and 16c8c, capture times, queue process and long-span cases. |
| regression and full-two | 138 passed plus one opt-in skip. The skipped pair of 10 MiB inputs passed separately with the full switch. Restore versus restart, contained restore, 16c8c database, index rebuild and long-text modules. |
| worker-final | 82 passed. Index, 16c database, 16c8a and long spans. The earlier worker log had one setup error in the new plan stub. |
| tier-a and replay | 63 and 65 passed. Increment 10b database, restore, serving exclusion, index sequence, chunk storage, scope keys, worker custody, model-bound restore and terminal resolution. |

Both sockets and the in-process restore path ran. Larger stress profiles such as the full environment prefix and pilot burst were outside these runs. The calendar check exercises the shared session setting. The four consumers were not each driven over their own clock change. The runs cover the affected modules and selected adjacent process classes. Other transitive consumers of daemon fixtures and the complete repository suite remain unmeasured.

Six P9 mutations of this candidate ran separately in source overlays against the named tests. Removing the containment exception raised `restore_unresolved`. Forgetting the capture let embedding pass waiting indexing. Removing initial headroom, keeping the copy, or replaying a window each failed the lease test. Inheriting server time gave 23 h for all three roles. Anchor check: 2360 mutant definitions, 0 invalid anchors. Logs are named by run and mutant.

**Findings and null envelope.** I produced, ran and inspected the above development results. The four reported product defects are the material findings. No agents or independent reviewer participated. No pilot corpus, acceptance threshold fit, production restore, real key custody, whole-file 10 MiB Tier A timing or general scheduling guarantee beyond the tested pass. No held-out selection or gate claim.

**Variants and authority.** One product line on the supplied base and six deliberate single-defect descendants. At least three subsequent fixture states on this line, for explicit replica state, the Tier A selection list and passage duration. Early errors included long socket paths, an unset simulated log-conflict flag and a missing selection list. The clock fixture changed from two 8 s calls to 8 s and 4 s so the final step stays above the renewal margin. The expected two distinct windows and the 60 s bound stayed fixed. The independent expectations came from D4 §§3.2, 9.6, 14.4–14.5, 16, R-14 and the elapsed-time rules. I searched the active records and semantic history for recorded D1/D2 conflicts on containment, processing priority, decrypted-copy life and elapsed time. T1 and P2 record implementation conflicts with D4. I found no contrary D1/D2 finding there. Only the supplied tree was reachable for this review. I could reach the D1 context-frame rule and an older local D2 priority text. The current D2 1.18 text was unavailable as a separate file. I used D4 for the order and copy rules.

## Changed files

| Product or evidence file | SHA-256 |
| --- | --- |
| `src/upms/config.py` | `74a12753568031019b257c66ee54391a2776dd3f67624bb03e510dd1eee28706` |
| `src/upms/daemon.py` | `e5631a9945a57c7085c68f4e855a42dd7d1714613ba487990df3fccd75802302` |
| `src/upms/logged.py` | `5392d809c0cac743d2b037ba4af2822dc4244f81c4a6ed270e6c22a3b7372a46` |
| `src/upms/worker.py` | `d65a9434b555d4221287339c2743ebc6a1cbb352e7849ef8a641b3f44ce9e977` |
| `src/upms/README.md` | `df6238c67a43f4476f95edb04349851f81fa0390b4f944f49c8cfbd8a4a88876` |
| `tests/README.md` | `733972d304391c1d75a99bc2e21ad0111e702c25f186f4ae0aed3947398df725` |
| `tests/review_mutants.py` | `18d2595bd96a9a6ff2ac451ad1ade082ca302f663578f272275d49e71b4b8f9a` |
| `tests/test_backup.py` | `2b4eecdc80965f427c682b4623ff442fe1984cc20ea1ea1b2ab12dfd31e82927` |
| `tests/test_daemon.py` | `82fd6e3bebec8deeb528bded42470302d1e20e86d1a0048c1cf5e92469ea0af5` |
| `tests/test_long_text_index_db.py` | `a484aefa08f2eefd5c60632adc14402d19c7f7738a568b5485eaf897396fd55e` |
