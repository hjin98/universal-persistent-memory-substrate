# UPMS increment 16c · Acceptance map (case W-22)

24 December 2026 · SSDP 7.2.1 · D4 evidence · **Prepared by Claude (AI, Opus 5.6); not reviewed; closes no case**

W-22 asks that every acceptance obligation of core §16 and annex R17 for Slice 1a-core is mapped to executable cases. The code and tests are those of commit `c3a776c`.

## 1. Result

**The map is not complete, and W-22 is not ready to close.** Of 114 obligations:

| Group | Rows | Mapped and executed | Mapped, the test does less | Mapped, no test | Not mapped |
| --- | --- | --- | --- | --- | --- |
| Core §16, invariants | 30 | 23 | 7 | 0 | 0 |
| Core §16, scenarios | 26 | 22 | 4 | 0 | 0 |
| Core §16, other closure items | 5 | 2 | 1 | 2 | 0 |
| Annex R17, invariants | 13 | 8 | 5 | 0 | 0 |
| Annex R17, scenarios | 23 | 17 | 6 | 0 | 0 |
| Annex R17, delivery parts | 17 | 11 | 5 | 0 | 1 |
| **Total** | **114** | **83** | **28** | **2** | **1** |

The rows overlap. One weak test can lower several of them: T97 lowers H1, TE-12 and T97.

**How to read the states**

- **Mapped and executed:** the evidence specification names a case, a test at `c3a776c` contains its check, and the integration reports record that the tests passed. I ran no test. No whole-suite run at `c3a776c` exists. The last recorded one ran on the uncommitted tree of closure tests part 3: 254 test units, 3,141 tests, 3 skipped, 7 units not passing. That report explains the 7 and what was repaired. Later changes were run by module only.
- **The test does less:** a test exists, but a stated part, size or measurement is missing. A row is also here if it depends on such a case.
- **No test:** the evidence names a study or measurement that has not run.
- **Not mapped:** I found no case that names the obligation.
- The state is my judgement, not an acceptance. It does not say that a case is closed. The closure status and Sol's reviews apply stricter rules to several cases.

**Basis:** R = I read the test bodies that carry the row. P = I read some of them and checked the others by name.

**Test names:** `16c8b_db.RetrievalCases.T143` means class `RetrievalCases` in `tests/test_increment16c8b_db.py`, tests whose name contains `T143`. `index.Exactness` is in `tests/test_index.py`. "Row T14" points to the tests of that row.

## 2. Findings

| ID | Finding | Rows | Owner |
| --- | --- | --- | --- |
| **F-W22-01** | **The studies have not run.** Core §16 asks for a matched recall and continuity evaluation, and for coordination-record capture "measured, not assumed". Evidence §8 maps them to §§6.6, 6.8 and 6.9. Only tests of the study tools exist. The error rates of §§6.7 and 6.8 are missing too. The closure status places these at increment 20 | two items of table 4.3; RT6, RT7 | Evidence owner; increment 20 |
| **F-W22-02** | **Five cases run far below their size.** T97: 200 events a month and no burst, where Amendment 4 point 6 asks for 100,000 events and a burst of 1,000 deletions. T145: 12 F-ENV records. T155: at most 900 simulated seconds on a small store. T159: 240 of 100,000 F-ENV records. T168: 8 deletions, not the burst of D-128 | T97, T145, T155, T159, T168; H1, TE-12, RT3, RT10, RT11; purge evidence; R6, R11, R14 | Implementation |
| **F-W22-03** | **TE-02 does not show every surface.** The tests cover search, expand, overview, context and later pages. Amendment 4 point 8 also names retried results that carry content and an archive round trip, each with a bound that fits and one just too small. I found no test for these | TE-02 | Implementation |
| **F-W22-04** | **T16(a) is tested on parts only.** Interruption, atomic steps and unknown versions are tested on the migration module. The upgrade of old records needs a predecessor tree (`UPMS_PREDECESSOR_TREE`). The production command `upms upgrade` refuses pending migrations. The migration contract is not ratified as a whole | T16(a), O2 | D4 owner, then implementation |
| **F-W22-05** | **Nothing has run with the real Codex build.** I-1 to I-6 are unexecuted. I-2 carries D1 and F5, I-3 the bound share of T150, I-6 and an evaluated task T173. Evidence row T150 does not name I-3 | D1, F5, T150, T173, R7.2 | Evidence owner; integration |
| **F-W22-06** | **O4 and T149 have no test of their own.** O4: single tests cover an unavailable payload, unprocessed spans, a delta over the cap, n-gram only, a cut walk and "not found". "Unscreened" is only a fixed sentence. No test builds the set and shows that none is reported as "not found". T149: CM-2 and one expand test show that a text is sent again after a resume; neither shows a compaction | O4, T149, R9 | Implementation |
| **F-W22-07** | **No core text places a part of T56.** Core §16 lists T56 whole for this slice, with its 50 scopes. The evidence T56 row and §9 item 4 leave the 50 scopes to Slice 1a-team. The 1a-team row of core §16 does not list T56 | T56 | D3 owner (core) |
| **F-W22-08** | **The lists disagree.** (a) Core §15 gives B1, C1, C2 and DL2 "first slice 1a-core"; the 1a-core row of §16 omits them. (b) T20 and T174 to T179 stand in no slice row of §16. (c) Evidence §8 maps B1 and T174 to T179, but not C1, C2, DL2 or T20. (d) §8 has no row for T169 to T173. See section 6 | outside the count | D3 owner (core); evidence owner |
| **F-W22-09** | **R13 has no case.** "An acknowledged commit does bounded work under the bound workload" is a part of R17 for this slice. No row of evidence §8 or Appendix B names R13. X25 tests queue order and X6 sweeping; neither measures the work before an acknowledgement | R13 | Evidence owner |
| **F-W22-10** | **Stale parents.** Evidence §8.1 names D4 0.41 and Appendix B names D4 0.50; D4 0.85 is binding. Core §15 says the annex adds "RT1 to RT12 and T141 to T162"; the annex goes to RT14 and T168. The binding texts are clear from the owner records, so nothing changes in the map | none | Text owners, next revision |
| **F-W22-11** | **Two ratified product changes are not built.** Amendment 4 (D-214) point 1 makes `upmsd` revoke worker keys at a barrier and wait for the workers. Point 2 makes `upms restore` ask the owner about a surviving log. The only later commit in `src` is `c171385`, which repairs something else. I found no revocation or drop acknowledgement in `index_jobs.py` and `worker.py`, and no such question in the restore code. No §16 row names these cases (S-7, ENC-1 (i), BK-3 (viii)), so no state changes, but the barrier and the restore proof rest on them | next to D1, T02, T13, restore evidence | Implementation |

I raise no SERIOUS CHALLENGE. F-W22-07 and F-W22-08 are gaps between lists. Core §15 still says that "every applicable invariant must hold", so B1, C1, C2 and DL2 bind this slice even though §16 omits them.

## 3. Texts used

I computed each SHA-256 and compared it with the owner record. All agree.

| Text | SHA-256 | Owner record |
| --- | --- | --- |
| D4 specification 0.85 | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | D-209 |
| Evidence specification 1.89 | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | D-209 |
| Amendment 1 | `ba80a79eac29ed06bd129aa750cc21ba120576aa5f628c822437503fff796820` | D-210 |
| Amendment 2, draft 4 | `2ab45d85ae7f554bb49e78e1e6ce75930690cef3c8b631f47a1cee99764e7c9c` | D-211 |
| Amendment 3, draft 4 | `62ecb59b56471b890db9d2a37e4b0814bf34c61eb8ef6fbb3849514dc76af826` | D-212 |
| Amendment 4, draft 6 | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` | D-214 |
| Amendment 5, draft 4 (evidence only) | `89d6ffb651de1db49183c12db98289339b2d10816acf33188c0234de530a49af` | D-215 |
| Amendment 6, draft 2 | `530e708b59207f6f44001d493cec6673dc1230376be56546a82ae32af946a12f` | D-216 |
| D3 architecture core 6.34 | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` | D-208 |
| Retrieval-and-scale annex 6.32 | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` | D-206 |
| D1 formulation 1.22 | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` | ratification of 9 November 2026 |
| D2 retrieval method 1.18 | `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d` | D-208 |

The closure status at `940e88f` and the reports of closure tests 1 to 5 served as pointers only. They are assessments, not authority.

## 4. Core §16, Slice 1a-core

Every obligation of this section stands in the row "Slice 1a-core / Gate 1a-core" (core line 1665). The second column gives the line of its definition in core §15 or §15.1.

### 4.1 Invariants

| Invariant | Line | Cases (evidence 1.89) | Tests today | State | Basis | Limits and later parts |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | 1450 | T25(a), S-3 | `16c6c_db.CanonicalCases.T25`, `16c6c_db.RoundThreeAuthority.T25`, `skeleton.McpServer.initialize` | executed | R |  |
| A2 | 1451 | T25(a), S-3 | as A1; `session_capture.Grants.GRANT1` | executed | R |  |
| AC1 | 1453 | T14, T148/T167 | rows T14, T148 | executed | R | Oversight clause: 1a-team. T148 case B cuts only the coordination route, with similarity off |
| AC6 | 1458 | T25(a), S-3 | as A1 | executed | R |  |
| AC7 | 1459 | AC7 | `16c6c_db.CanonicalCases.AC7`, `11e_db.Retrieval11e.V1_AC7` | executed | R | Overseer clause: 1a-team (core §15) |
| CO1 | 1496 | T46, T55, DEC-1 | rows T46, T55; `coordination.DecisionIntegrity.DEC1`, `11e_db.Retrieval11e.DEC_1`, `16c6a_db.AuditProjection.DEC_1` | executed | R |  |
| D1 | 1481 | T02, I-2, T13, T156 | rows T02, T13, T156 | **does less** | R | I-2 needs the real Codex client and has not run (F-W22-05) |
| D2 | 1483 | D2-status, PURGE-M, T84, T112, BK-5 | `replica.ReplicaMirrorCases.PURGE_M`, `archive_ops.ArchiveDeletion.T84_BK5`, rows T84, T112 | executed | P | BK-5 checked by name only |
| D3 | 1484 | T04 | row T04 | executed | R |  |
| DL1 | 1485 | T84, T03(a), T153 | rows T84, T03, T153 | executed | R | Preview and propagation only (core §16). `input_deleted` obligations: Slice 2. Markers: 1a-team |
| E1 | 1447 | E1/TE-01 | `16c8b_db.RetrievalCases.E1_TE01`, `16c6c_db.RoundTwoAuthority.H1_anc_S6_T112_E1_TE01` | executed | R | Full assessment: Slice 2 |
| F1 | 1461 | T63, H1-anc, F1-man | `10b_db.Manifest.F1_man`, `index_e2.ExtractionManifest.F1_man`, `16c8b_db.RetrievalCases.F1_man`, `capture.CaptureRepairs.f13`, rows T63, H1 | executed | R | Sharing: 1a-team |
| F3 | 1462 | T14, T62 | rows T14, T62 | executed | R |  |
| F5 | 1463 | T63, I-2 | row T63 | **does less** | R | I-2 has not run (F-W22-05) |
| H1 | 1445 | T97, H1-anc, T112 | `16c6c_db.RoundTwoAuthority.H1_anc`, rows T97, T112 | **does less** | R | T97 is small (F-W22-02) |
| ML1 | 1497 | ML-1, T60, T62 | `16c6b_db.Correction.ML1`, `index.Analyzer.ML1`, `index.Storage.ML1`, rows T60, T62 | executed | R | Storage only. Typed values: Slice 3 |
| O1 | 1490 | T10, RL-1 | row T10; `replica.ReplicaLogLogic.RL1a`, `replica.ReplicaCases.RL1a`, `16c6c_db.RoundThreeReplica.RL1` | executed | P | Next to it, F-S1-04 (SERIOUS CHALLENGE, X10) is open |
| O2 | 1491 | T16(a), T13 | rows T16, T13 | **does less** | P | T16(a) (F-W22-04) |
| O3 | 1492 | T17, T160 | rows T17, T160 | executed | R | Tool-mediated mode only; no assembled runtime is bound |
| O4 | 1493 | O4, T60 | `16c6a_db.AuditSearch.X24_known`, `11a_db.RepairsOne.F09`, `11a_db.RepairsOne.F03`, `overview.ReviewRepairs.F02`, rows T60, T143 | **does less** | R | No test builds the O4 case as one set (F-W22-06) |
| O6 | 1494 | T17 | `16c8c_db.AccountingCases.T17_capture_flood`, `16b_db.DaemonBranches.W18_X25` | executed | R | Low disk space is simulated. F-CT2-02 is open in the same rule |
| OV1 | 1471 | T36, T46, T56, OV2, T111 | rows T36, T46, T56 | executed | R | F-CT5A-01 (low) is open in the stored overview |
| OV2 | 1472 | T36, T46, T56, OV2, T111 | `lifecycle.HistoryAndVisibility.OV2`, `deletion.DeletionCase.OV2`, row T111 | executed | R | Quarantine and other scopes: later slices |
| OV3 | 1473 | T36, T46, T56, OV2, T111 | rows T36, T46; `11e_db.Retrieval11e.CM6_T160` | executed | R | Exact parts only. Narrative: Slice 4 |
| P1 | 1460 | T64, T64-sum, F1-man | row T64; `coordination.AgentWrites.T64_sum`, `session_capture.Turns.T64_sum`, row F1 | executed | R |  |
| R1 | 1480 | T02 | row T02 | executed | R |  |
| TE-01 | 1498 | E1/TE-01 | as E1 | executed | R | Standing: Slice 2 |
| TE-02 | 1499 | TE-02 | `16c8d_db.StatusSurvives`, `16c8d_db.ContextStatus`, `16c8b_db.RetrievalCases.TE02` | **does less** | R | Not every surface that Amendment 4 names (F-W22-03) |
| TE-11 | 1508 | T25(a), T64, T160 | rows T25, T64, T160 | executed | R |  |
| TE-12 | 1509 | T84, T97 | rows T84, T97 | **does less** | R | T97 is small (F-W22-02) |

### 4.2 Scenarios

| Scenario | Line | Cases (evidence 1.89) | Tests today | State | Basis | Limits and later parts |
| --- | --- | --- | --- | --- | --- | --- |
| T02 | 1524 | T02 | `lifecycle.ReleaseBarrier.T02a`, `lifecycle.ReleaseBarrier.T02b`, `lifecycle.SocketBarrier.T02c`, `lifecycle.SocketBarrier.T02d`, `deletion.DeletionCase.T02` | executed | R | MCP stream, not a terminal |
| T03(a) | 1525 | T03(a) | `deletion.DeletionCase.T03`, `16c8b_db.RetrievalCases.X5_deletion` | executed | R | Part (a). Part (b): Slice 2 |
| T04 | 1526 | T04 | `deletion.DeletionCase.T04`, `16c5_db.RestoreRules.T04`, `16c8b_db.ArchiveCases.T04`, `16c8f_db.EmbeddingRestoreProcesses.T04` | executed | R |  |
| T10 | 1527 | T10 | `committer.Commits.same_request`, `capture.Capture.ingestion_identity`, `16c6c_db.WorkOwners.T10`, `16c8a_db.DaemonFencing.T10`, `16c8a_db.DeliveryAndCoverage.T10` | executed | R |  |
| T13 | 1529 | T13 | `replica.ReplicaNodeLoss.T13c`, `restore_assembly.PhysicalCorruptionCut.T13d_g`, `restore_assembly.PhysicalAppendWindow.T13f`, `restore_assembly.PromotedNodeLoss.T13g`, `16c8b_db.PromotionAuthorityCases.T13`, `16c8b_db.CorruptionCustodyCases.T13`, `16c6c_db.RoundTwoPromotion.T13` | executed | P | Access records, markers, quarantine, blocks, sealing and objections: the slices that bring them (evidence T13) |
| T14 | 1530 | T14 | `11a_db.Search.T14`, `16c6a_db.AuditReadAccess.T14`, `16c6a_db.AuditProjection.V13_T14` | executed | R |  |
| T16(a) | 1532 | T16(a) | `migrate.BatchedResume`, `migrate.DdlAtomic`, `migrate.UnknownVersion`, `upgrade_matrix_db.UpgradeOfPredecessorRecordsDb` | **does less** | P | Part (a) (F-W22-04). Part (b): 1a-team |
| T17 | 1533 | T17 | `16c8c_db.AccountingCases.T17`, `16c6a_db.AuditDelivery.T17`, `16c8b_db.RetrievalCases.T17` | executed | R |  |
| T25(a) | 1540 | T25(a) | `16c6c_db.CanonicalCases.T25`, `16c6c_db.RoundThreeAuthority.T25` | executed | R | Part (a). Part (b): 1a-team. No tool sets permissions, so the test calls the operation directly |
| T36 | 1547 | T36 | `overview_replay_db.RichMemory.T36`, `16c6a_db.AuditProjection.T36`, `overview.OverviewCases.T36` | executed | R | A scripted reader, as evidence T36 says |
| T46 | 1557 | T46 | `overview_replay_db.PausedOutbox.T46`, `overview.OverviewCases.T46` | executed | R |  |
| T55 | 1562 | T55 | `coordination.KeysAndConflicts.T55`, `10b_db.CoordinationLabels.T55`, `16c8a_db.DerivedCustody.T55` | executed | R | Single author. Several authors: 1a-team |
| T56 | 1563 | T56 | `overview.OverviewCases.T56` | **does less** | R | The gap is made by commits. The core places the 50 scopes in no later slice (F-W22-07) |
| T60 | 1566 | T60 | `16c8b_db.RetrievalCases.T60`, `16c6a_db.AuditSearch.T60`, `16c6a_db.AuditSearchWindows.T60`, `index.Multilingual.T60` | executed | R |  |
| T62 | 1567 | T62 | `16c8b_db.RetrievalCases.T62`, `11e_db.Retrieval11e.T62` | executed | R |  |
| T63 | 1568 | T63 | `16c6c_db.CanonicalCases.T63`, `16c6c_db.RoundTwoAuthority.T63`, `coordination.AgentWrites.T63`, `overview.OverviewCases.T63` | executed | R | Real compaction belongs to I-1, not run |
| T64 | 1569 | T64 | `16c6c_db.CanonicalCases.T64`, `16c6c_db.Orientation.T64`, `16c6a_db.AuditEventClasses.T64`, `16c6c.Terminal.T64` | executed | R |  |
| T84 | 1587 | T84 | `deletion.DeletionCase.T84`, `16c5_db.LargeDeletion.BULK1_T84`, `replica.ReplicaBackups.V16_T84` | executed | R | Without erasure obligations (core §16) |
| T97 | 1594 | T97 | `16c8c_db.PilotYear.T97`, `16c8b_db.RetrievalCases.T97` | **does less** | R | 200 events a month and no burst by default (F-W22-02) |
| T111 | 1602 | T111 | `16c6c_db.RoundTwoAuthority.T111`, `16c8a_db.DerivedCustody.T111` | executed | R | Vocabulary part: Slice 3. Adapter part: Slice 4 |
| T112 | 1603 | T112 | `16c6c_db.RoundTwoAuthority.S6_T112`, `16c6c_db.RoundTwoMirror.S6_T112`, `16c8a_db.RetiredNames.S6` | executed | R | Access records and markers: 1a-team. Objection grounds: Slice 2 |
| T169 | 1630 | T17, CM-1, CM-5 | row T17; `16c8b_db.RetrievalCases.CM_1` | executed | R | Not in §8 (F-W22-08) |
| T170 | 1631 | CM-2 | `16c8b_db.RetrievalCases.CM_2`, `skeleton.Expand.layers` | executed | R | Not in §8. Compaction is a resume with the same key |
| T171 | 1632 | CM-3 | `16c6a_db.AuditDelivery.T17_CM1_CM3` | executed | R | Not in §8. Ten write operations with their retries |
| T173 | 1634 | CM-5, I-6 | `16c6a_db.AuditDelivery.T17_CM1_CM3`, `study_reports.ContextCases` | **does less** | R | Not in §8. Sums are checked; no evaluated task has a cost beside its outcome (F-W22-05) |
| T172 | 1633 | CM-4 | `16c6a_db.AuditDelivery.CM4` | executed | R | Not in §8. No assembled runtime is bound; the mode is refused |

### 4.3 Other closure items

| Item | Line | Cases (evidence 1.89) | Tests today | State | Basis | Limits and later parts |
| --- | --- | --- | --- | --- | --- | --- |
| Recoverable payload and tombstone state | 1665 | C-2, T13, RL-1 | `session_capture.Recovery.C2`, `replica.ReplicaMirrorCases.C2`, row T13 | executed | P |  |
| Purge evidence | 1665 | T155, T168, PURGE-M | `replica.ReplicaMirrorCases.PURGE_M`, rows T155, T168 | **does less** | R | T155 and T168 are small (F-W22-02) |
| Restore evidence | 1665 | T13, RL-1 | row T13; `16c6c_db.RoundThreeReplicaVoid.RL1k`, `restore.ArchiveOnly`, `restore.SurvivingLog` | executed | P | BK-3 (viii) is not credited (F-W22-11) |
| Matched recall and continuity evaluation | 1665 | §6.6 with §6.8, §6.9 | only tests of the study tools: `study_reports.JudgeCases`, `study_reports.RetrievalCases` | **no test** | R | The study has not run (F-W22-01) |
| Coordination-record capture measured, not assumed | 1665 | §6.9 | only a test of the report: `study_reports.CoordinationCases` | **no test** | R | The measurement has not run (F-W22-01) |

## 5. Annex R17, Slice 1a-core

Every obligation of this section stands in the row "Slice 1a-core" of R17 (annex line 264). The second column gives the line of its definition in R16.

### 5.1 Invariants

| Invariant | Line | Cases (evidence 1.89) | Tests today | State | Basis | Limits and later parts |
| --- | --- | --- | --- | --- | --- | --- |
| RT1 | 212 | T141, T142 | rows T141, T142 | executed | R |  |
| RT2 | 213 | T141, T142 | row T141 | executed | R |  |
| RT3 | 214 | T144–T147 | rows T144 to T147 | **does less** | R | T145 is small (F-W22-02) |
| RT4 | 215 | T143 | row T143 | executed | R |  |
| RT5 | 216 | T14, T148/T167 | rows T14, T148 | executed | R | Same limit as AC1 |
| RT6 | 217 | T160, §6.8 | row T160 | **does less** | R | The supported-answer error is not measured (F-W22-01) |
| RT7 | 218 | T142, T150, T163, §6.7 | rows T142, T150, T163 | **does less** | R | Declaration error rates are not measured (F-W22-01). Model extraction: Slice 2 |
| RT8 | 219 | P-RES | `11a_db.Search.P_RES`, `11e_db.Retrieval11e.P_RES`, `16c6a_db.AuditReadAccess.P_RES` | executed | R | Deterministic subset. Processor resolution: Slice 2 |
| RT9 | 220 | T153 | row T153 | executed | R |  |
| RT10 | 221 | T159 | row T159 | **does less** | R | F-W22-02. Facets: Slice 3 |
| RT11 | 222 | T154, T155, T168 | rows T154, T155, T168 | **does less** | R | F-W22-02 |
| RT13 | 224 | T163 | row T163 | executed | R |  |
| RT14 | 225 | T164, T165 | rows T164, T165 | executed | R |  |

### 5.2 Scenarios

| Scenario | Line | Cases (evidence 1.89) | Tests today | State | Basis | Limits and later parts |
| --- | --- | --- | --- | --- | --- | --- |
| T141 | 231 | T141 | `11a_db.SimilaritySearch.T141` | executed | R |  |
| T142 | 232 | T142, X16 | `16c6a_db.AuditSearch.T142`, `index_e2.StructuralStorage.T142` | executed | R | By rule extraction. The polarity case needs model extraction: Slice 2 |
| T143 | 233 | T143, CAP-1 | `11a_db.SimilaritySearch.T143`, `11a_db.RepairsSimilarity.T143`, `16c8b_db.RetrievalCases.T143` | executed | R |  |
| T144 | 234 | T144 | `index.Publication.T144`, `index.PublicationFences.T144`, `16c6a_db.AuditSearch.T144` | executed | R |  |
| T145 | 235 | T145 | `16c8b_db.IndexSequenceCases.T145_small` | **does less** | R | 12 F-ENV records, not the corpus (F-W22-02) |
| T146 | 236 | T146 | `index.Exactness.T146` | executed | R |  |
| T147 | 237 | T147 | `index.Exactness.T147`, `index.Analyzer.T147` | executed | R |  |
| T148 | 238 | T148 | `16c8a_db.DeliveryAndCoverage.T148`, `16c8a_db.WithheldKeys.T148`, `16c6a_db.AuditBudget.T148` | executed | R | Same limit as AC1 |
| T149 | 239 | T149 | `16c8b_db.RetrievalCases.CM_2`, `skeleton.Expand.layers` | **does less** | R | No test of its own; a resume stands in for compaction (F-W22-06) |
| T150 | 240 | T150, I-3 | `coordination.AgentWrites.T150`, `session_capture.Turns.T150` | **does less** | R | The bound share of missing declarations is I-3, not run (F-W22-05). `record_inference` and review obligations: Slice 2 |
| T153 | 243 | T153 | `deletion.DeletionCase.T153` | executed | R |  |
| T154 | 244 | T154 | `deletion.DeletionCase.T154` | executed | R |  |
| T155 | 245 | T155 | `16c8c_db.PurgeWorkload.T155`, `16c8b_db.RetrievalCases.T155` | **does less** | R | At most 900 simulated seconds on a small store (F-W22-02) |
| T156 | 246 | T156 | `index.Restore.T156`, `16c8b_db.ArchiveCases.T04_T156`, `restore_assembly.ArchiveRestoreCommands.BK1_BK11e_T156` | executed | R |  |
| T158 | 248 | T158 | `11e_db.Retrieval11e.T158` | executed | R | The estimate is patched |
| T159 | 249 | T159 | `11b_db.Discover.T159`, `16c8c_db.DiscoverEnvironment.T159` | **does less** | R | 240 of 100,000 F-ENV records (F-W22-02) |
| T160 | 250 | T160 | `16c8b_db.RetrievalCases.T160`, `11e_db.Retrieval11e.CM6_T160` | executed | R |  |
| T163 | 253 | T163 | `11e_db.Retrieval11e.T62_T163`, `index_e2.RenderingIndex.T163` | executed | R |  |
| T164 | 254 | T164 | `11e_db.Retrieval11e.T164` | executed | R | The tool result carries the gap; no agent reply is tested |
| T165 | 255 | T165 | `11a_db.Search.T165`, `16c6a_db.AuditPages.T165` | executed | R |  |
| T166 | 256 | T166 | `11e_db.Retrieval11e.T166` | executed | R | The clock is patched |
| T167 | 257 | T167 | as T148 | executed | R | Same limit as AC1 |
| T168 | 258 | T168 | `16c8c_db.PurgeWorkload.T168` | **does less** | R | 8 deletions, not the burst of D-128 (F-W22-02) |

### 5.3 Delivery parts

R17 also lists parts of the annex. Evidence §8 does not list them. The second column gives the line of the part. I name a case only where the annex itself links the part to an invariant or scenario, or where an evidence row names the part or its D4 clause.

| Part | Line | Cases (evidence 1.89) | Tests today | State | Basis | Limits and later parts |
| --- | --- | --- | --- | --- | --- | --- |
| R1 two planes | 7 | T156; Appendix B C-9.5-1, -2 (X27) | row T156; `16c8b_db.ArchiveCases.T04_rebuilt` | executed | P | X27 not read |
| R2 tiers and span unit | 18 | Appendix B C-9.2-1 to -14 | rows T141, T142, T147, T163 | executed | P | Not all 14 clauses followed to a test |
| R3 early subset | 33 | RT8: P-RES | row RT8 | executed | R |  |
| R4 response contract | 60 | RT5, RT14; X24 | `16c8c_db.SchemaCases.X24`, rows T164, T165 | executed | R |  |
| R5 eligibility | 95 | T14, T167 | rows T14, T167 | executed | R |  |
| R6 publication | 99 | RT3: T144–T147 | rows T144 to T147; `index.PruningIncident.SUMM1` for item 8 | **does less** | R | T145 (F-W22-02) |
| R7.1 context frames | 114 | FRAME-1 | `16c6c_db.CanonicalCases.FRAME1`, `16c8a_db.CaptureTime.FRAME1` | executed | P |  |
| R7.2 declarations | 118 | T150, I-3 | row T150 | **does less** | R | I-3 not run (F-W22-05) |
| R7.3 author renderings | 129 | T163 | row T163 | executed | R | Processor renderings: Slice 2 |
| Rule-based E2 extraction | 264 | T142 | row T142 | executed | R | Structured statements: Slice 3 |
| R8 commands | 141 | T153 | row T153 | executed | R |  |
| R9 budgets and reuse | 145 | T149, T158, T166 | rows T149, T158, T166 | **does less** | R | T149 (F-W22-06) |
| R10 storage economy | 154 | T154 | row T154 | executed | R | Tiers beyond one: Slice 4 |
| R11 deletion at scale | 161 | T154, T155, T168 | rows T154, T155, T168 | **does less** | R | F-W22-02 |
| R12 order of service | 169 | T156 | row T156 | executed | R | Order only; restore time is X18 |
| R13 write path | 177 | none | none. Nearest: C-6.3-1 to -3; X25 (`16c8c_db.QueueCases.X25`) | **not mapped** | P | No case bounds the work of an acknowledged commit (F-W22-09) |
| R14 items 1, 3, 4, 5 | 181 | T159 | row T159 | **does less** | R | F-W22-02. Item 2: Slice 3 |

## 6. Differences from evidence §8 and Appendix B

| Difference | Detail |
| --- | --- |
| In core §15 for this slice, not in §16 and not in §8 | C1 (committed input manifest): F1-man and `capture.CaptureRepairs.f13` check it. C2, memory part (impact recall): H1-anc, T84 and X5 come near; none states C2's "all seeded retained ancestry". DL2 (no payload outlives deletion): S-6 with T112 check it. These are my readings, not a mapping of the evidence |
| In core §15.1, in no slice row of §16 and not in §8 | T20 (processor check denies; revoked endorsement). T62, F1-man and the language-processor tests check the denial. I found no test for "telemetry", and none for the endorsement part, which needs assessments |
| In §8, not in core §16 | B1 and T174 to T179. BK-1 to BK-7 carry them. BK-1 runs with 24 events by default and is open in the closure status. I did not grade these rows |
| In core §16, not in §8 | T169 to T173 (cases in evidence §4.11 and §8.1); the delivery parts of R17 |
| §8 names a case that is not a contract case | I-2, §6.6, §6.7, §6.8, §6.9: integration cases and studies |
| Appendix B says "covered" | It means that a case text exists and names a mutant. It says nothing about a test. So Appendix B shows rows for T97, T145, T155, T159, T168, T16(a) and TE-02 as covered, where this map says "does less" |
| Appendix B, not covered, near rows of this map | Partial: C-10.3-13, C-10.10-15, C-15-16. Owner-blocked: C-10.6-2 (class values: T158, T159, T166), C-12.7-7 (segment size: T155, T168), C-14.3-10 (replica endpoints: T13). Later slice: C-9.7-11, C-12.6-24, C-16-17 |

## 7. Obligations that belong to a later slice

| Part | Later slice | Text that puts it there |
| --- | --- | --- |
| Overseer clauses of AC1 and AC7; T16(b); T25(b); T55 with several authors; deletion markers of DL1; access records | 1a-team | Core §16, row 1a-team (line 1666); core §15, column "First slice" |
| T03(b), `input_deleted` obligations; claims, objections, standing, full TE-02 set; full assessment of E1 | 2 | Core §16, row Slice 2 (line 1667); core §15 |
| Processor renderings, processor resolution, model extraction (RT7, RT8); T151, T152, T161, T162 | 2 | Annex R17, row Slice 2; R16.1 |
| Typed values of ML1; vocabulary part of T111 | 3 | Core §16, row Slice 3 (line 1668) |
| Structured statements in E2; facets (R14 item 2) and the facet part of T159 | 3 | Annex R17, row Slice 3 |
| Narrative part of OV3; adapter part of T111 | 4 | Core §16, row Slice 4 (line 1669) |
| Tiers beyond one (RT12, T157) | 4 | Annex R17, row Slice 4 |
| T56 across 50 scopes | 1a-team, by the evidence only | Evidence row T56 and §9 item 4. **No core text** (F-W22-07) |

## 8. Open product findings next to mapped rows

They come from the closure reports. The last commit that changes `src` is `c171385`, which is earlier than these reports or repairs another finding. So I take them as open. They do not change a state above.

| Finding | Touches |
| --- | --- |
| F-CT2-01: a batch of very large texts stops exact indexing of a scope | T144, RT3 |
| F-CT2-02: with the default configuration, texts of 64 KiB and more are refused as `disk_reserve` | O6, T17, capture |
| F-CT5A-01 (low): the stored overview counts seven calendar days, not 168 hours. It is an hour off across a clock change. Its test is held back | OV1, T36 |
| F-S1-04, SERIOUS CHALLENGE: X10 and D4 §5.4 disagree after a process death with an unknown schema | O1, T16(a) |
| SC-16C7-01 (keys that a worker holds at a barrier): settled in the text by D-214, not yet in the product (F-W22-11) | D1, D2 |

## 9. How to repeat this

1. Take core line 1665 and the first row of annex R17. Expand the ranges. That gives 30 + 26 + 5 and 13 + 23 + 17 rows.
2. Find each definition with `grep -nE '^\| T145 \|'` in the core, the annex and the evidence specification.
3. Find the tests with `grep -nE 'def test_.*T145' tests/test_*.py`. Read them. A name proves nothing.
4. For the sizes, read `EVENTS` and `BURST` (T97) and `PREFIX` (T159) in `tests/test_increment16c8c_db.py`.
5. For runs that depend on the environment, search `tests/` for `UPMS_PREDECESSOR_TREE`, `UPMS_BK1_F_ENV_LIMIT` and `skipUnless`. Tests of the replica, the overview replay and the restore commands need real Unix sockets.

A script checked that every class and test name in the tables exists at `c3a776c`.

## 10. Required statements

- **Material findings.** F-W22-01 to F-W22-11. I launched no agents. My scripts gave no other finding.
- **Null envelope.** I reviewed gate evidence but produced no realized result. Examined: core §§15 and 16; annex R1 to R18; evidence §§1, 4, 5, 6, 8, 9 and the Appendix B rows found by search; Amendments 2 to 6 where they touch these cases; the test bodies marked R; the closure reports. Not examined or only skimmed: Amendment 1 beyond its start; Appendix B row by row; the tests of BK-1 to BK-11 and most of RL-1; X27; the mutants; the suite logs. I did not verify that a passing test would fail with a broken product.
- **Variants.** One classification with four states. I set one rule after I had seen the rows: a row takes "does less" when a case that carries it does less. I then moved T149 and O4 from "executed" to "does less", because no test bears their name. No other variant was compared.
- **Tensions with D1 and D2.** This map relies on D1 and D2 only through the case texts. I searched `workplans/active` of this commit and of the main checkout, and `history/SEMANTIC_EVOLUTION.md`, for "SERIOUS CHALLENGE", "tension" and challenge numbers near D1 1.22 and D2 1.18. I could not reach GitHub issues, and I searched no other branch. Found:

| Record | Binding | Status in the records | Asserter, as the records state |
| --- | --- | --- | --- |
| SC-16C8C-01 and F-080-01 | D1 F-46 item 3, waiting spans | Settled by the reading that D-209 ratifies | Claude (AI) for the reading; Sol (AI) for F-080-01 |
| F-A4-14 | D1 F-46 item 2, skipped parts and hidden matches | Raised on draft 2 of Amendment 4. Its successor F-A4-21 passed in Sol's fourth review; D-214 ratified draft 6 | Sol (AI) |
| F-D122-01 | D1 1.22 F-39 | Editorial debt, open | Recorded by Claude (AI), repeated by Astra (AI) |
| SC-D205-R3-01 | D2 study rule | Answered by D-207 and D-208 | Astra (AI, Codex) |
| F-D207-R3-01 | D2 1.18 §10.8, a leftover phrase | Low, open until the next revision | Astra (AI); D-208 carries it forward |
| Known limit in Amendment 6 | D-205's rule that all words occur in one span; the evaluation of D2 §10 | Open, to be measured | Claude (AI); ratified with D-216 |

None changes a state in this map. RT3, RT5 and the study rows rest on these texts, so they carry these entries.
