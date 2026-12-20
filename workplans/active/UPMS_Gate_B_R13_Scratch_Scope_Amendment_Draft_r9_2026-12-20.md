# UPMS Gate B R13 scratch scope amendment, draft r9

**Date** 20 December 2026 · **Protocol** SSDP 7.2.1 · **Author** Claude (Anthropic, Opus 5.5), drafting subagent of the integrating session · **Status** D4 interface amendment candidate with a capacity erratum. Revises r8 after GPT-6.2 Sol's r8 delta NO-PASS (three blockers). It simplifies rather than patches. For Sol's delta review, then product owner ratification. The author cannot accept this text.

**Domain.** D4 work on R13 and B-3 Rule 4, plus one capacity erratum that the owner's Q1 direction requires. It does not reopen D3 contract 0.42. That contract places recovery copies "on their verified allocations" (§B3.5 item 5) and delegates layout (§B3.2).

**Shape, unchanged.** Each scratch mount root keeps the inherit flag clear and project ID 0. PREPARE keeps its physical sample there. At a fresh scratch generation the owner tool makes a fixed set of scope directories. It tags each one and sets its hard limits before it records any identity. Writer trees sit one level down, with their basenames unchanged.

**What r9 changes.** It removes the pending-S5-journal exception that r7 and r8 added, and it moves the scope gate.
- §6.2 drops the exception, its resolution table and the superseding exit. The owner-tool r4 §4 recovery is restored: `load` completes a forward scratch `publish_generation` journal as at W, with all its serial, operation and projection checks.
- The §6.2 live replay check now gates S6 (the v2 storage record) and S7 (readiness). It no longer gates S5. S5 only publishes a projection of private state verified at S3 and S4.
- New §6.4 checks every consumer at `66012cd`. It shows that a public `current` without readiness and v2 confers nothing for scratch. Two explicit rules cover what code alone does not show.
- §6.3 states the exits from that state. They are the existing W and D2 r2 rules. A same-boot verified-absent mapping holds. It does not account `abandoned-open`.
- §§1, 6.1, 7.1, 9.3, 9.4, 17, 18, 19 and 21 follow. T1d and T1e are replaced.

Everything else is r8 text, unchanged. r8 changed only Sol's r7 blocker, F-SCR7-01, by a superseding exit for the pending S5 journal. r7 changed only Sol's r6 blocker, F-SCR6-01, by the pending-S5 exception. r9 removes both. r6 changed only Sol's two r5 blockers:
- F-SCR5-01: the §3 restore-sample row defers to the §5 phase rules; T15 gains an interrupted-restore boundary case.
- F-SCR5-02: the S4–S6 replay check in §6.2 adds the exact mount-root names, live accounting and enforcement, and both hard limits with zero soft limits; T2 gains two negatives.

r6 kept r5 text otherwise. r5 itself changed only Sol's four r4 blockers and one citation:
- F-SCR4-01: §5 applies the 288 MiB / 384-inode sample rule in the admitted phase only.
- F-SCR4-02: §5 compares the verifier with an occupancy envelope built from its line 181 terms.
- F-SCR4-03: §11.1 gives `source-config` its own parser row; §§9.4 and 11.2a fix the leaf check order; §10.4 rebinds the final recheck.
- F-SCR4-04: §§6.2, 9.3 and 18 make the S4 and S5 replay use private rows, with v2 first needed at S6.
- The checker citation is corrected to `upms-luks.sh` 1978–2057.

Everything else is r4 text, unchanged. r4 itself changed only the three r3 blockers and Sol's Q4 note:
- F-SCR3-01: §5 gives one WAL qualification rule for both clusters and explicitly replaces the applicable Q8 peak clause.
- F-SCR3-02: §§8 and 9 bind the permitted observation for each consumer.
- F-SCR3-03: §§10.1 and 11 bind descendant identities and a type-appropriate operand check, and separate the configuration probe from the postmaster.
- The line references into `upms-luks.sh` are moved to the new HEAD.

Everything else is r3 text, unchanged. r3 itself: the owner chose Q1 (a), one cap; option (b) is dropped; the Q2 co-residence path is closed.

## 1. Bound inputs

W is `R/.dev/wt16m` at committed HEAD `66012cd9c1202e81d5680aad484c6882dbd10f32`, unchanged since r4. r9 adds these input rows:

| Input | SHA-256 |
|---|---|
| `R/.dev/wip/i16c/scope/UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r8_2026-12-20.md` | `297bfa3974212de15de88124bd2b50f141ff8504e95a594d84e723749efa79af` |
| `R/.dev/wip/i16c/scope/UPMS_Gate_B_R13_Scratch_Scope_Amendment_r8_Sol_Review_2026-12-20.md` | `98efa744697143c405ebc5e91980ab80702628d695e7564b422d7f4e666b6ab3` |
| `src/upms/gateb_lock.py` (HEAD) | `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9` |
| `src/upms/gateb_adapter.py` (HEAD) | `836e3706a72e656974edc0727253d818e35524b09312c7aa058c581eb383a9b4` |
| `src/upms/gateb_owner_records.py` (HEAD) | `f29877f42975419cc1fd66baa218b6d839ecbd7a451fb993f4aed9b7598382b9` |
| `src/upms/gateb_protocol.py` (HEAD) | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `src/upms/gateb_nonce.py` (HEAD) | `ce92b7f879ba42af7d0a9cc65a18412aef8965c99d862a93c43704ac1cd473e8` |

The §§6.2–6.4 citations also use files already bound: `ops-draft/upms-luks.sh` (`1f343ade…`), `src/upms/gateb_entry.py` (`591ca6ca…`), `src/upms/gateb_host.py` (`607599a9…`), `src/upms/gateb_storage.py` (`37a041c2…`), `src/upms/gateb_b3_glue.py` (`dd3a417a…`) and D2 r2 (`8743d3a9…`). r8's path bindings in `upms-luks.sh` are kept as citations only.

r8's input rows, carried:

| Input | SHA-256 |
|---|---|
| `R/.dev/wip/i16c/scope/UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r7_2026-12-20.md` | `c335014d595a138b21eaf658b308c206e193bb7544df0ab3679d6a404735529a` |
| `R/.dev/wip/i16c/scope/UPMS_Gate_B_R13_Scratch_Scope_Amendment_r7_Sol_Review_2026-12-20.md` | `4ce32a021d0a4d99512c33411544a5f2b345137c7555a01cb0208680624bd8ad` |

r7's input rows, carried:

| Input | SHA-256 |
|---|---|
| `R/.dev/wip/i16c/scope/UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r6_2026-12-20.md` | `a4e53c2c525aa0007073e4720276d34567b6daa282905eede37ef873176db3e5` |
| `R/.dev/wip/i16c/scope/UPMS_Gate_B_R13_Scratch_Scope_Amendment_r6_Sol_Review_2026-12-20.md` | `028e7d7f64c8ea6c1d79b2349a754da08e3ba0a603e624dbbbfebcf70bfabf05` |

r6's input rows, carried:

| Input | SHA-256 |
|---|---|
| `R/.dev/wip/i16c/scope/UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r5_2026-12-20.md` | `3df2d14e9b965813714bf2cc615bdd1be56b5ca0d0447397076b0e6e672038e3` |
| `R/.dev/wip/i16c/scope/UPMS_Gate_B_R13_Scratch_Scope_Amendment_r5_Sol_Review_2026-12-20.md` | `a4320f7a6992cc973ac293cae036f64f4e196a1f6cf7782d7c6fc34f4f1c507c` |

r5's input rows, carried:

| Input | SHA-256 |
|---|---|
| `R/.dev/wip/i16c/scope/UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r4_2026-12-20.md` | `476503a3e3b6ed4ea54ebba31ad5fe71175e5edae24c3f76f13219916d69504d` |
| `R/.dev/wip/i16c/scope/UPMS_Gate_B_R13_Scratch_Scope_Amendment_r4_Sol_Review_2026-12-20.md` | `0cb1799a6d92a8a511767d1a5bd348c48c8b3f58f66a4369074e4ac2480586bf` |

r4's binding text follows, carried. Since r3's `c87cec4`, Codex's B1 repair changed `ops-draft/upms-luks.sh`, `src/upms/gateb_storage.py`, four test files and `workplans/README.md`, and added a B1 r2 report. Every W row and line number binds committed bytes at `66012cd`. The `upms-luks.sh` repair adds two lines inside the preflight at 1003. Every reference before line 1003 is unchanged. Every later one moves by two. r4 uses the new numbers.

All rows of r1 §1, r2 §1 and r3 §1 are carried, except these three, which are rebound:

| Input | Was | Now (`66012cd`) |
|---|---|---|
| `ops-draft/upms-luks.sh` | `cdf03138…` | `1f343adecec75cb2261b3a67614e633e89d182aa46e77fe072b624747a1b5fd2` |
| `src/upms/gateb_storage.py` | `c6607ff5…` | `37a041c211b03afe8ba225532a2682f4a4f11a1bff53dcf459f7ac288ec1b24d` |
| `W/workplans/README.md` | `5ba085e2…` | `38c6a601e576a8ffd1f4c40b5f07ebcece17f3c7f0bb672950c004114dfacaf9` |

The `gateb_storage.py` change adds the `64bit` feature and a comment. No r4 clause depends on it. New rows:

| Input | SHA-256 |
|---|---|
| `R/.dev/wip/i16c/scope/UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r3_2026-12-20.md` | `3e658887b631dcb8daf5d85f37fe662ff9d0d585f41d5f9a72749a3f05f7e4aa` |
| `R/.dev/wip/i16c/scope/UPMS_Gate_B_R13_Scratch_Scope_Amendment_r3_Sol_Review_2026-12-20.md` | `9a758cabbc56b643f5d0c35f689db1980b80199601a46179a501450efdfbe85a` |
| `src/upms/gateb_b3_capacity.py` (HEAD) | `71fa923c81be2438b1ab1085d9bc88efd9557201b2d34c05a39ba3e4b9127592` |

r3's new rows, carried:

| Input | SHA-256 |
|---|---|
| `R/.dev/wip/i16c/scope/UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r2_2026-12-20.md` | `4b239f12845b2647c6d51ac625e930dc3b78570c8cdeae185929e06c6f968ecc` |
| `R/.dev/wip/i16c/scope/UPMS_Gate_B_R13_Scratch_Scope_Amendment_r2_Sol_Review_2026-12-20.md` | `86104e2ab3741d8f8d3ce85c94f0d305536b5ea753e37018f19592e73db25e75` |
| `R/.dev/wip/i16c/scope/OWNER-DECISION-Q1-2026-12-20.md` | `7de32e497a8a9ea3dc570b5b251bf07fed61b6017266af79ae613669c80fa0f3` |
| `W/workplans/active/UPMS_Owner_Binding_Gate_B_Round_A_2026-12-20.md` | `77b5c7e794d0eb8984f0b55c6c9c974bb99d8edcdf888c82c7290e94744c0fa8` |
| `W/workplans/active/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md` | `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b` |
| `W/workplans/active/UPMS_Gate_B_Owner_Tool_Amendment_Draft_r4_2026-12-20.md` | `737f851863eeac298e190ea3cf6efbc6f34b11e6927e58dfb2d2dea3bd96e5b5` |
| `W/workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r8_2026-12-20.md` | `2f904b80c6629d5486c8891db1ed442eaebfeafbf5b34e34804f4ddaa7c265eb` |
| `W/workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r8_2026-12-20.md` | `fb6338c2f97c92e9c9497b53f45c6cc049e57ff5ed1fcec2ffd4013c2702a326` |
| `W/workplans/active/UPMS_Owner_Ratification_Gate_B_Package_2026-12-20.md` | `5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51` |
| `src/upms/archive.py` (HEAD) | `4e9fc45b70dbb16c008d0b86a1575d344b4a1307880618428aa540eb1da98718` |
| `src/upms/gateb_storage.py` (HEAD) | rebound above |
| `ops-draft/upms-luks.sh` (HEAD) | rebound above |
| `src/upms/gateb_b3_workload.py` (HEAD) | `d4080d5d2310641191de732dbf91a9511179aa455bf6d0e7d4857ad1d31cf2a7` |
| `src/upms/gateb_b3_helper.py` (HEAD) | `9134ecd8f1aa5534e1773085846c82c9097993198f3825a65fb54839fc8b09f6` |

Code hashes record current behaviour. They are not new code bindings. When implementation returns, every changed producer, caller, witness and manifest row is rebound (§10.4).

## 2. Authority this decision would incorporate

r2 §2 is carried verbatim. In short: ratification incorporates only R13 r7 line 136 and lines 138–152 and 154–165, as amended here. The rest of R13 r7 stays reviewed baseline. The carry sources for B-3 Rule 4, the sidecar and the staging manifest are as r2 §2 lists.

Ratification would also adopt the capacity erratum in §5. The owner's Q1 record gives the direction. It ratifies no text.

## 3. Resolved clause map

r2 §3 is carried, with these changes:

| Source | Lines | Disposition |
|---|---|---|
| D4 witness table r7 | W22b (line 288) | The refusal of a WAL link stays. Option (b) is not pursued. |
| B-3 r5 | 57–59 | Birth cwd and operands follow §11.1. "Starts from the scratch pin" becomes "is born in its held data-directory pin under `scope-verifier`". |
| B-3 r8 | 167–176 (anchor restore sampling) | Kept, except the hold. "Hold above 288 MiB sampled allocated WAL" becomes: "Apply the §5 phase rules to every restore sample, including the end-of-restore boundary. In the admitted phase, a sample whose WAL charge exceeds 288 MiB or 384 inodes is the first trigger of a hold, and it is an admitted-phase failure. Once any hold has started the stop tail, compare every later sample, including the end-of-restore boundary sample, with the full sub-budget of 384 MiB and 512 inodes. A later sample within it adds no WAL failure. The original hold keeps its fence and its failure attribution." The sampler successor is a D4 obligation (§5). |
| Capacity r6 | 107, 110, 193 | Replaced by §5. Line 189 is read as §5 states. Lines 181, 183 and 197 are unchanged. |
| Capacity r6 | Q8 (line 423) | Its peak clause is replaced for the anchor WAL sub-budget by §5. Unchanged for Gate C. |
| Capacity r6 | 115 | No writer. The co-residence path is closed (§13). |
| Owner tool at W | `check_setup_roots` (`upms-luks.sh` 1978–2057) | Successor specified in §8. |

## 4. The fixed scope mapping

### 4.1 One table

One module holds this table as a constant. The owner tool (through its pinned loader), the storage reader, the host reader, the entry, the inventory, the conflict check, the B-3 workload and helper, `archive.validate`, B-0d launch and the tests import it. A second copy is a defect.

| Role | Scope | ID | Exact children | Child creator | Admitted writers | Hard MiB | Hard KiB | Hard inodes | Capacity r6 lines |
|---|---|---:|---|---|---|---:|---:|---:|---|
| `scratch:verify` | `scope-anchor` | 11 | `anchor-data` (option (a)) | B-3 helper | anchor `initdb` (held, SC-R5-INIT), anchor postmaster | 2,688 | 2,752,512 | 93,536 | 106–108 |
| `scratch:verify` | `scope-verifier` | 12 | `<stem>.verify` (copy form) | verification copy owner (B-5b, not built) | verifier `initdb` (held), verifier postmaster | 2,816 | 2,883,584 | 95,072 | 109–111 |
| `scratch:verify` | `scope-selection` | 13 | `archive-selection` (option (a)) | B-3 helper | key holder (§11.5) | 1,216 | 1,245,184 | 16,000 | 117 |
| `scratch:verify` | `scope-sockets` | 14 | `source-socket`, `verify-socket`, `anchor-socket` (option (a)) | B-3 helper | the producers in §12 only | 60 | 61,440 | 1,000 | 114, part |
| `scratch:verify` | `scope-tmp` | 15 | none | owner tool only | none admitted (§11.2) | 4 | 4,096 | 24 | 114, part |
| `scratch:decompress` | `scope-spool` | 21 | `<stem>.staging` (copy form) | supervisor image reader (B-5b, not built) | held (§13) | 896 | 917,504 | 2,056 | 119–120 |
| `scratch:diag` | `scope-diag` | 31 | `<stem>.diag` (copy form, regular file) | supervisor diagnostic copy owner | held (§13) | 256 | 262,144 | 4,096 | 123–125 |

Every scope directory: type directory; owner and group the service account; permission bits exactly 0700; its ID with `FS_XFLAG_PROJINHERIT` set; the hard limits above; both soft limits zero. Scratch limits never change during a generation. Scratch has no exchange, no A/B IDs and no between-attempts route. Each fresh filesystem uses only never-used IDs.

Lines 112, 113, 115 and the reserves (116, 121, 126) belong to no scope. The physical proof at the mount root still charges every line.

**Scope root deduction.** Each scope root is charged once, inside its own limit: one inode and its own `st_blocks × 512` bytes. That charge is an explicit deduction. The admitted writers in a scope may use at most the limit minus the root charge. The writer lines are planning bounds. Admission uses the live project-view headroom, which already excludes the root (§9.4).

**Arithmetic.** Verify scopes: 2,688 + 2,816 + 1,216 + 60 + 4 = 6,784 MiB and 93,536 + 95,072 + 16,000 + 1,000 + 24 = 205,632 inodes. Adding lines 112 (512 / 16,000), 113 (64 / 16,000), 115 (128 / 1,024) and 116 (64 / 1,024) gives 7,552 MiB and 239,680 inodes, the line total. Decompress: 768 + 128 = 896 MiB and 8 + 2,048 = 2,056 inodes. Diag: 128 + 64 + 64 = 256 MiB and 2,048 + 1,024 + 1,024 = 4,096 inodes. Hard KiB is MiB × 1,024. These are planning sums, not fit results.

### 4.2 to 4.4

r2 §§4.2–4.4 are carried verbatim: the T-5 successor names at each root, the mount-root rule and the recovery-copy rows. One change in §4.3: the nonce publisher is the only project-0 writer, and the owner's setup and teardown checks hold on the nonce (§8).

## 5. Capacity erratum (anchor and verifier WAL)

This text is for ratification with the amendment. It follows the owner's Q1 direction: one hard project quota per cluster. r4 replaces all of r3 §5.

> **§4 line 107 replacement row.**
>
> `| Verify · anchor WAL | Sized replica WAL envelope with imposed pauses. A measured sub-budget inside the anchor cluster's single hard project quota, which also encloses the anchor data and temporaries lines. No WAL-only kernel limit. | 384 | 512 |`
>
> **§4 line 110 replacement row.**
>
> `| Verify · verifier WAL | Minimal WAL with a separately bounded metadata schedule. A structural sub-budget inside the verifier cluster's single hard project quota, which also encloses the verifier data and temporaries lines. No WAL-only kernel limit. | 512 | 2,048 |`
>
> **§4 line 193 replacement paragraphs.**
>
> Keep this line as a measured sub-budget of 384 MiB and 512 inodes inside the anchor cluster's hard project quota. That quota is 2,688 MiB and 93,536 inodes. It covers lines 106 to 108 together. No kernel limit applies to WAL alone.
>
> *WAL charge.* The WAL charge is two numbers, read on one basis for run-time samples and for qualification peaks. The WAL set is the `pg_wal` directory, its `archive_status` and any `summaries` directory, every regular file in `pg_wal` (segments, `xlogtemp.*` temporaries, partial and history files), and every entry in `archive_status` and `summaries`. Each inode counts once, by device and inode number. A still-charged unlinked WAL inode is a file unlinked from the WAL set but still open in a cluster process. The block charge is the sum of `st_blocks × 512` over the WAL set and every still-charged unlinked WAL inode. The inode charge is the count of those inodes. An entry of any other type holds.
>
> *Phases.* The admitted phase runs from postmaster birth until the stop tail starts. The stop tail starts at the earlier of the first hold of any cause and the supervisor's shutdown request after the last admitted read. It ends at positive stopped-state classification.
>
> *Ceiling.* Every WAL charge in the admitted phase must be at most 288 MiB and 384 inodes, three quarters of the sub-budget. This covers sampled values, transient peaks between samples, the longest checkpoint and the largest single statement or in-flight burst.
>
> *Through-stop allowance.* Every WAL charge in the stop tail must be at most 384 MiB and 512 inodes. The allowance of 96 MiB and 128 inodes starts only when the stop tail starts. It never credits the admitted phase. An ordinary shutdown is a stop tail. Its shutdown checkpoint, recycling and removal count.
>
> *Run time.* Sample the WAL charge at 1 MiB of input progress and at every boundary, in both phases. The 288 MiB / 384-inode sample rule applies only in the admitted phase. There, hold when a sample exceeds 288 MiB or 384 inodes. That crossing sample is an admitted-phase qualification failure, and its hold starts the stop tail. On a hold, send no new input, keep output draining and stop the cluster under the existing fence. Samples taken in the stop tail are compared with the full sub-budget, 384 MiB and 512 inodes. A stop-tail sample above 288 MiB that stays within the full sub-budget passes. A stop-tail sample above the full sub-budget is a failed stop.
>
> *Missed transients.* Samples can miss a transient. Qualification closes that gap. The fixture's transient-peak observer records creation, growth and removal between samples on the same basis. A transient above the ceiling in the admitted phase fails qualification, even if no sample saw it. A transient in the stop tail is compared with the full sub-budget.
>
> *Failed stop.* A stop tail that exceeds 384 MiB or 512 inodes, hits the cluster quota, or does not reach positive stopped state fails qualification. Keep the fence, positive drain, stopped-state evidence and charged residue. A recovery start needs separate authority under line 234. A sampled crossing gives no guarantee that shutdown can finish normally.
>
> *Qualification content.* Qualify sharp expansion, low-fill and heavily split indexes, the longest checkpoint, the largest in-flight burst and indivisible statement, both restore boundaries, both read phases, ordinary shutdown and failure through stop. Record LSN distances and the WAL charge peaks of each phase. On any failure above, correct and requalify the schedule or resize the line. A pause must be confirmed before it earns credit.
>
> *Line 189 reading.* Its qualification high water of 288 MiB is the admitted-phase ceiling above, on the WAL charge basis, transients included. The planned 288 MiB peak, including its 64 MiB for queued work, checkpoint WAL and overshoot, lies inside the admitted phase. It is not the through-stop allowance. The pacing arithmetic of line 189 is unchanged.
>
> **§4 inserted after line 193: fault containment.**
>
> The cluster quota bounds the anchor as a whole, not WAL alone. Between samples, WAL can grow past its ceiling or its sub-budget. The excess then uses the same cluster's data and temporaries headroom. The first write to fail at the quota may be a data, temporaries or WAL write. The kernel does not report which line overran. The supervisor attributes an overrun from its samples and the stop observation. An overrun it cannot attribute is a qualification failure of lines 106 to 108 together.
>
> Other projects keep their own quota headroom in every case. Other admitted writers keep their physical space only when the physical-fit proof of the adopted line 228 and line 232 errata holds at admission. That proof charges each directly writing tree at its hard block and inode limits, with the held lines and the untouched reserve. Without that proof, an anchor overrun up to its cap can reduce free space at the shared mount root. Line 234 applies at the cluster quota. A failed WAL write there can make PostgreSQL panic. The crashed cluster and its residue stay charged, and the fence, positive drain and stopped-state evidence are required.
>
> **Verifier.** The verifier WAL line stays structural. Line 181's sizing, line 183's maximum-cost metadata ledger, the closed schedule, the per-operation proof and the fixed launch and stop charges are unchanged. No three-quarter ceiling applies. Q8 names the comparison database, which is the anchor, and Gate C writers. The cluster quota is 2,816 MiB and 95,072 inodes. It covers lines 109 to 111.
>
> *Terms.* Each line 181 term must fit its own bound: the stopped segment pool at most 128 MiB; residual restore and read WAL at most 256 MiB, proved by the line 183 ledger; initialization, startup, commit, abort, checkpoint and shutdown WAL at most 64 MiB; segment edges, temporary segment files and namespace charges at most 64 MiB. The inode charges fit line 181's guard. A term above its own bound fails qualification, even when the total fits.
>
> *Envelope.* The verified occupancy envelope is the sum of the term bounds that the successor verifies for the admitted schedule, on the line 193 basis. It never exceeds line 181's terms and is capped at 512 MiB and 2,048 inodes. An initializer's WAL peak before the postmaster starts is charged in the same guard. Files that survive from it count once, in the pool.
>
> *Comparison.* Every sampled or transient WAL charge, in the admitted phase and the stop tail, and the initializer's pre-postmaster peak, is compared with that envelope. A charge above it fails qualification.
>
> *Successor.* The held verifier-restore successor derives its sampling cadence and its hold and stop threshold from this envelope, so that the stop tail stays inside it.
>
> **Q8 replacement, anchor.** For the anchor WAL sub-budget, replace "with peaks at or below three quarters of the applicable limits, including the longest checkpoint and largest single statement" with this. Every WAL charge in the admitted phase, sampled or transient, must be at or below three quarters of the sub-budget, 288 MiB and 384 inodes. That includes the longest checkpoint and largest single statement. Every charge in the stop tail must be at or below the full sub-budget, 384 MiB and 512 inodes. Both use the line 193 basis. In Q8, "backed by hard quotas" means the enclosing cluster quota for the anchor. Q8 stays as written for Gate C writers. Line 197 is unchanged.

**D4 obligation: sampler successor.** The committed sampler (`gateb_b3_capacity.py` 93–127) has three gaps:
- It sums allocated blocks of named segment and `xlogtemp` files only.
- It counts no inode, no WAL directory, no `archive_status` or `summaries` entry, no other regular file and no still-charged unlinked WAL inode.
- It opens `anchor-data` from the mount root.

D4 owes a successor sampler on the line 193 basis, opened through the `scope-anchor` pin, with its own witness. Unlinked WAL inodes are found through the cluster processes' open descriptors, counted once by device and inode. If they cannot be read, the sample holds. The qualification transient-peak observer uses the same basis. Until both bind, no WAL qualification evidence counts. Positive READER and full-bound qualification stay held as before.

What the owner gives up, stated plainly: with no WAL-only limit, a fast burst between samples can take anchor data or temporaries headroom before the sampler sees it. The cap on the whole cluster still holds. Other projects keep their quota headroom. Other writers keep their physical space when the physical-fit proof holds.

## 6. Owner tool: order, durability and the prefix classifier

### 6.1 Fresh scratch generation

This applies to every fresh scratch generation formatted by the shared `open_all` path, from `setup` or `open`. It runs in one owner process under exclusive O and the existing scratch use exclusion.

- **S1.** Existing steps: opening intent with boot, intended generation number and filesystem UUID; mapping; format; `mount_intent`; mount; `lost+found` check; mount-root owner and mode.
- **S2.** For each scope in table order: exclusive `mkdir` at the held mount-root descriptor, mode 0700; `fchown` to the service account; read the ID's usage and limits as zero and the new directory as ID 0, flag clear and empty; recheck policy; tag (`FS_IOC_FSSETXATTR`) and read the tag back; recheck policy; set limits (`Q_SETQUOTA`) and read them back (`Q_GETQUOTA`); require usage of exactly one inode and the root's own `st_blocks × 512` bytes from `fstat` on the held descriptor. Require the mount root's `st_blocks` unchanged, or charge its growth once in the physical proof.
- **S3. Namespace and quota durability.** `fsync` each scope descriptor, then the mount-root descriptor. Then `quotactl_fd(Q_SYNC)` for project quotas on the root descriptor. Then `syncfs` on the root descriptor. Then read back again on the held descriptors: ID and flag, limits, usage. Any error or difference holds.
- **S4. Private scope rows.** Write the rows into the generation's private owner state with the existing atomic state write (temporary, file sync, rename, parent sync). Read the bytes back and compare. Each row has the §9.1 fields. The rows are bound to the boot, generation number, filesystem UUID, mapped device and opening intent. This is the first durable claim of any scope identity.
- **S5.** Existing generation publication, by the existing forward journal `publish_generation-<name>` (`upms-luks.sh` 44–55, 737–764, 1834–1836). The existing syncs of the mount path and mapper at that edge (`upms-luks.sh` 1769–1777) stay. S5 only publishes a projection of private state verified at S3 and S4. It needs no live replay check, because a public `current` without readiness and v2 confers nothing for scratch (§6.4).
- **S6.** After the §6.2 replay check, the existing readiness publication (`upms-luks.sh` 1784–1792): write the version 2 storage record, derived from the private rows, then read it back. The existing `replace_file` syncs file and parent.
- **S7.** After the replay check again and v2 equality, the ready marker, last. The existing `boot-settled` publication (1793–1794) lies between S6 and S7.

Policy is rechecked before each quota effect, as owner-tool r4 §3 requires. A violation takes the existing refusal and incident routes. The post-seal hold on `open` is unchanged.

### 6.2 Classifier for a present current-boot generation

These rows apply only to a present generation under verification: current boot, mapping and mount present. Other states keep D2 r2 §B7.4 exactly:
- A durable interrupted close is classified first and keeps its exact scope.
- An interrupted opening of the current boot with verified mapping absence accounts `abandoned-open`.
- An earlier-boot generation follows the earlier-boot row. `restart` is accounted only at a later boot on verified absence.

| Last durable step | `setup` or `open` (authorized) | `status` |
|---|---|---|
| S1–S3 effects, S4 not durable | Hold `scratch_scope_unproved`. This is D2 r2's current-boot "identified incomplete" cell. | Reports held. |
| S4 durable, S5 not | Roll forward to S5 under the existing exact-prefix rules. No replay check and no v2 record. | Reports absent readiness. No scratch step. The existing `load` recovery completes an interrupted S5 journal (below). |
| S5 durable, S6 not | The replay check below, with no v2 record. Then roll forward to S6. Otherwise hold. | Reports absent readiness. No scratch step. |
| S6 durable, S7 not | The replay check again, plus v2 equality with the private rows (§9.2), then S7. Otherwise hold. | Reports absent readiness. No scratch step. |
| S6 readback ambiguous or differs | Hold. | Reports held. |
| S7 durable | Readiness is adopted only after §7.2. | Verifies read-only (§9.4) and reports. |

S5 is durable once the public manifest shows the generation `current`, whether the live publisher or the `load` recovery wrote it.

**Replay check.** Authorized `setup` and `open` run it from held descriptors before S6 and again before S7. S6 is the first publication that any scratch consumer can use (§6.4). It passes only if all of these hold:
- **Root names.** The mount root holds exactly `lost+found`, empty, and that allocation's scopes. A nonce or any other name holds, because no supervisor runs before readiness.
- **Identity.** Each scope passes the §9.5 identity checks against its exact private row.
- **Accounting and enforcement.** `Q_XGETQSTATV` shows project accounting and enforcement live on the generation.
- **Limits.** `Q_GETQUOTA` for each scope's ID shows the hard block and inode limits equal to the bound scope in verified units (hard KiB and hard inodes of §4.1), and both soft limits zero.
- **Usage.** The §7.1 privileged empty-scope proof: no entry, and usage exactly the recorded root charge.

Any difference, failed read or unknown holds before S6 or S7. No storage record, `boot-settled` or marker is then written. `status` runs no replay check and stays read-only for scope observation.

The v2 reader gate of §9.3 applies to readiness-bound consumers. It does not apply to the owner replay before S6, which uses only private rows and held descriptors. v2 equality first applies before S7.

Roll-forward happens only in authorized `setup` or `open`. `status` grants no open, readiness or repair, as owner-tool r4 §4 states. Its only scratch publication effect is the existing journal recovery below. It reports absent readiness, or held, even when the private rows verify.

**Interrupted S5 publication.** At W, scratch S5 is a forward journal publication. The publisher writes the journal, saves the successor owner state, replaces the manifest and clears the journal (`upms-luks.sh` 737–764). Every command enters `load` (463). `load` runs `recover_publication` and then the public check (579–581). This amendment leaves that recovery as owner-tool r4 §4 carries it:
- it verifies the journal's operation and successor projection (659–665, 705–707);
- it checks the serial document and the generation history beneath each serial (583–597, 703, 708);
- only then does it write the forward manifest (715–718), and it rechecks the public prefix after (719, 599–605).

So at the private-successor, public-predecessor cut, any command's `load` may publish the generation as `current` with no scope replay. No exception, skip or superseding journal applies. That state confers nothing for scratch (§6.4). Its only lawful continuations are the replay check before S6 and S7, or the §6.3 exits. The same public state is reachable at W without any recovery, by a crash after S5 completes and before S6. So the recovery creates no new state.

This stays within owner-tool r4 §§2 and 4 and D2 r2 §B7.4. It needs no D2 or owner-tool text change.

**Dependency.** The F-RB1-01 repair stays a dependency. The preflight at `upms-luks.sh` 981–1012 keeps the earlier-boot exposure defect from Claude's B1 review. Installed `setup` and `open` stay held until that repair binds.

### 6.3 Exits and accounting

r2 §5.2's exit and accounting text is carried: `abandoned-open` only on D2 r2's exact condition; `restart` at a later boot only after verified mapping absence; copy disposition separate under 0.42 §B4.4. Never reset counters, recalculate usage, change a limit, retag, reformat or remove a scope to make progress.

**A public `current` generation that never became ready.** The existing classifier at W handles every case. No new exit is needed. A durable interrupted close is classified first in each case.

| Boot of the generation | Mapping | Outcome at W | Source in `upms-luks.sh` |
|---|---|---|---|
| Current | Usable | The §6.2 replay check, then S6 and S7. On any failure, hold. | `open_all` 1745–1768; `publish_readiness` 1784–1797 |
| Current | Incomplete or ambiguous | Hold `unpublished_mapping_unverified`. | `boot_observations` 1556–1557 |
| Current | Verified absent | Hold `held: current scratch mapper absent in this boot`. No `abandoned-open`. | 1558–1559 |
| Earlier | Verified absent | `restart`, by the existing `record_restart_retirement` step. | 1553–1555; 1837–1838 |
| Earlier | Present or ambiguous | Hold `earlier_boot_mapping_present_or_ambiguous`. | 1553–1555 |

Only the current-boot verified-absent row differs from r8. D2 r2 §B7.4 gives `abandoned-open` to an interrupted intent. Once S5 is durable in owner state, the opening has finished. The generation is `current`, not an interrupted intent. So D2 r2 does not allow `abandoned-open` there. The rule is the existing hold. The generation leaves by `restart` after a real reboot. To reach this row in one boot, the scratch mapping must vanish without an owner close. The cost is a held host until reboot. It fails closed. No new rule is needed beyond binding this hold.

### 6.4 Public `current` without readiness and v2 confers nothing for scratch

Scratch consumers act only on readiness. Readiness-bound consumers also need the v2 record (§9.3). Each has one producer, inside `publish_readiness`: the storage record at `upms-luks.sh` 1791 and the marker at 1797. The public boot row turns `ready` only at `boot-settled` (1793–1794), between the two. All three follow the §6.2 replay check. A fresh scratch generation is published only while the owner phase is `booting`. The phase starts `booting` at setup (525) and at each new boot (1701). It turns `ready` only at 1793. The `open_all` early return needs readiness `current` (1751–1752). So a public `current` scratch generation without readiness sits under a `booting` boot row, or under an earlier boot's row.

Every consumer at `66012cd` that reads scratch state, and its outcome in that state:

| Consumer | Gate at `66012cd` | Outcome |
|---|---|---|
| Owner `status` | Prints `observe_readiness().status` (`upms-luks.sh` 469–470). `current` needs the marker and `verify_readiness`. | `absent`. No scratch step. |
| Owner `setup`, `open` | `open_all` returns early only with phase `ready`, the current boot and readiness `current` (1751–1752). Otherwise the boot loop runs (1756–1768). | Reaches readiness only through §6.2 and `publish_readiness`. Exits per §6.3. |
| Owner readiness verifier | `verify_readiness` needs the current boot and phase `ready` (1851–1854), the storage record equal to the private derivation (1866–1867) and `load_record` (1868). | Refuses. |
| Owner `authorize`, `activate` | Model AUTHORIZE and ENROLL need `_host_ready` (`gateb_protocol.py` 1942–1948, 1964–1965). `_host_ready` needs `state.readiness` equal to the generation set (1012–1015). The owner snapshot takes readiness from the observed marker and sets `booting` unless the phase is `ready` in this boot (`upms-luks.sh` 1623, 1629–1630). §8 also requires the v2 record first. | Refuses `first_enrollment_known_absence_required`, or holds earlier on the absent v2 record. |
| Owner `teardown` | Never-enrolled hosts only (966–968). The §8 checker runs first (2074–2081). | Disposal only. No writer. |
| Owner `policy-check`, `project-policy` | The affected set counts public `current` and opening rows (`gateb_owner_records.py` 46–58; `upms-luks.sh` 1006–1012). | A wider incident scope. No scratch effect. |
| Owner `disposition` | `disposition_proof` returns no proof (903–906). | Refuses `current_proof_required`. |
| Owner `restore` | Records a restore event and withdraws readiness (1951–1965). | Holds. No scratch effect. |
| Host readiness reader | `gateb_lock.observe_readiness` returns `absent` without the marker (`gateb_lock.py` 237–248). `gateb_host._verify_readiness` needs no openings (`gateb_host.py` 799–802), the boot row `(current boot, ready)` (819) and the marker bytes (820). | `absent` or `unproved`. |
| Host storage binding | `bind_storage` needs the boot row `ready` (518–521). `read_storage` and `read_manifest` bind only then (535–550). `read_manifest` has no caller at HEAD. | No binding. |
| `gateb_storage.load_record` | Called only from `bind_storage` (`gateb_host.py` 526) and owner `verify_readiness` (`upms-luks.sh` 1868). | Not reached. |
| `_Entry` default bind: `_target`, `ordinary`, `action` (PREPARE included), `_classify` | `_readiness` raises unless `current` (`gateb_entry.py` 234–238). `_bind` calls it (349). `_target` binds (410–411). PREPARE's capacity and attestation (463, 495–529) run only after `_target`. `_classify` uses it for device overlap (291). | Refuses `readiness_absent`. |
| `_Entry` restricted bind (`owner_policy`, `disposition_only`) | Needs readiness `absent` and an active enrollment (345–361). Executes only `RECORD_POLICY_WITNESS` (647) or `PROJECT_OWNER_DISPOSITION` (688), both ledger effects. Its model state has no readiness and `booting` true (`gateb_adapter.py` 265, 277). The model holds every other non-owner step while booting (`gateb_protocol.py` 1704–1706). `NoncePublisher.execute` has no caller at HEAD; the entry uses only `observed_inputs` (`gateb_entry.py` 608). | Reads public rows and the mount-root chain. Writes nothing on scratch. Rule R-1 binds the rest. |
| Supervisor policy witness | `_supervisor_policy_observer` pins the instance only (`gateb_entry.py` 533–575). | No scratch read. |
| READER handoff | `reader_handoff` always refuses (316–335). | Refuses `reader_full_demand_unproved`. |
| B-3 launch | `DraftSupervisor.start` is fixture-only (`gateb_b3_glue.py` 158–159). It needs its caller's `authorize` (168–169). No installed caller exists at HEAD. | Not reachable when installed. Rule R-2 binds the successor. |

Two explicit rules hold the consumers whose code alone does not show the outcome:
- **R-1. A restricted bind admits nothing else.** At HEAD `_bind` returns early once bound (`gateb_entry.py` 346–347). So an `_Entry` first bound by `owner_policy` or `disposition_only` could reach a later default `_target` without `_readiness`. D4 records the bind mode. `ordinary`, `action` and any launch on an entry bound in a restricted mode refuse `readiness_unproved`. Only the restricted observer that made the bind may call `_target` (581–582, 680–682).
- **R-2. B-3 admits only from readiness and v2.** Every installed caller that supplies `authorize` to B-3 launch (§10.4) admits only from a default `_Entry` bind with readiness `current` and an accepted v2 record. Otherwise it holds before birth.

**The r6 concern is harmless by construction.** F-SCR6-01 said that `load` recovery could make a scratch generation public with the marker absent and no replay. It can. In that state every consumer above refuses, holds or acts outside scratch. The scope gate sits on the only producers of the storage record, the `ready` boot row and the marker. The same state is reachable at W without recovery (§6.2). So nothing in that state needs the replay.

## 7. Scratch adoption walk

This applies to scratch scopes only. The instance walk is unchanged. The ordinary launch and inventory sidecar checks (sidecar r2–r5) stay as they are. They are not adoption. The instance F-RB1-06 disposition stays separate.

### 7.1 Before readiness was ever published

No writer can have run (§6.4). Before S6 and before S7, each scope must hold no entry. Its usage from `Q_GETQUOTA` must equal the recorded root charge exactly. Any entry or extra charge holds `scratch_scope_unproved`.

### 7.2 Adopted readiness

`setup` or `open` that finds S7 durable and would rely on it runs this walk first:
1. Hold exclusive O and the scratch use exclusion. The existing last-use census must show no live writer and no descriptor into the allocation other than the owner's pins.
2. `syncfs` on the root descriptor, so delayed allocation is settled.
3. From each held scope pin, walk depth first by name. `fstatat` each name without following links before any open.
4. Directory: open with `O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC`. Same object as the `fstatat` result. ID equal to the scope's, inherit flag set, `st_dev` equal to the generation device, descriptor mount ID equal to the root pin's. Link count equal to 2 plus its subdirectories.
5. Regular file: open with `O_RDONLY | O_NOFOLLOW | O_NONBLOCK | O_CLOEXEC`. Same object, same ID, device and mount ID. Link count exactly 1.
6. Any other type (socket, FIFO, character or block device, symbolic link): hold `scratch_adoption_unattributed`. Do not open it. Do not remove it.
7. The sum of `st_blocks × 512` over every entry and the root, and the entry count plus one, must equal the project's usage from `Q_GETQUOTA`. A difference holds. It may be an open-deleted file, a reservation or a hidden alias.
8. At each scope root apply §4.2 and the copy grammar. Deeper names are attributed by steps 4 to 7.

`status` may run steps 3 to 8 read-only. It uses project-view `fstatvfs` usage in place of `Q_GETQUOTA` and skips `syncfs`. It reports a difference as unproved. It never adopts, publishes or removes.

A surviving postmaster socket therefore blocks adoption. That generation leaves only by the §6.3 exits.

## 8. Setup and teardown checker

`check_setup_roots` (`upms-luks.sh` 1978–2057) gets an equivalent successor at the same authority boundary. It has two callers at HEAD, and both are bound here:
- **Teardown** (`upms-luks.sh` 2074–2081) runs it before it withdraws readiness or deletes backing files.
- **Enrollment** `authorize` and `activate` run it through `first_scope` (`upms-luks.sh` 1874–1877), from the evidence function at 1889–1892.

**Observation.** Neither caller has `setup` or `open` authority. So the checker never calls `Q_GETQUOTA`. It uses only the §9.4 reads, under exclusive O and the existing scratch use exclusion, with the last-use census showing no writer. For each scope it first verifies the project view per §9.4: `f_blocks × f_frsize` and `f_files` equal the bound limits. A view that cannot discriminate holds. Root-only usage is then exact: `(f_blocks − f_bfree) × f_frsize` equals the recorded `root_bytes`, and `f_files − f_ffree` equals 1.

**Enrollment order.** The existing policy check at 1882 and 1891 keeps its incident route. Then `first_scope` runs the v2 record check (§9.3: `load_record`, the §9.2 join, and the scope rows against the kernel), then the checker. Both come before `validate` and before any enrollment state, journal or manifest write.

**Predicates, unchanged from r3.** For each scratch allocation with a mounted current generation:
- The root names must be exactly `lost+found` plus that allocation's scopes. A nonce or nonce temporary holds. Any other name holds.
- Each scope is opened by fixed name from the root descriptor with the existing directory flags. Its inode, inode generation, ID, flag, UID, GID and mode must equal the private row. It must be empty, by pinned enumeration. Its usage must equal the root charge, as observed above.
- With `first`, each scope must also be the same object as the owner's held setup pin for it. The owner's pin set gains the scope pins.
- A generation without durable private rows holds here.
- A missing or unknown scope, any entry in a scope, or a retained copy holds before any teardown effect.

The existing enrolled, later or retired, and post-seal gates stay. The scope pins are owner descriptors. They enter the existing close accounting before unmount and the last-use census.

A crash during S2 or S3 in a disposable setup therefore leaves a held mounted generation. It leaves by the §6.3 exits.

## 9. Storage record version 2 and reads

### 9.1 Grammar

- **File.** `generation-storage-v2.json` in the owner's public directory, replacing the v1 name in `gateb_storage.RECORD`. Teardown's removal list (`upms-luks.sh` 2103) covers it.
- **Bytes.** Canonical: `gateb_storage.encode` (sorted keys, separators `,` and `:`, no NaN, one trailing newline). The reader requires `raw == encode(document)`.
- **Top level.** Keys exactly `version`, `boot`, `fixture`, `generations`. `version` is the integer 2. `generations` is a list in the exact `expected` order, one entry per allocation.
- **Entry.** The v1 key set exactly. The v1 checks of mapping, formatter, format argv, superblock and geometry are kept.
- **Instance `projects`.** The v1 rows and checks, unchanged.
- **Scratch `projects`.** An object whose keys are exactly that allocation's scope names in §4.1. Each row has exactly the keys `id`, `hard_kib`, `hard_inodes`, `root_bytes`, `root_inodes`, `inode`, `inode_generation`, `uid`, `gid`, `mode`. All are integers. `id`, `hard_kib` and `hard_inodes` equal the table. `root_bytes` is the S2 root charge in bytes: positive and a multiple of 4,096. `root_inodes` is 1. `inode` is positive. `inode_generation` is in 0 to 2^32 − 1. `uid` and `gid` are the service account's. `mode` is 448 (permission bits 0700).

`root_bytes` and `root_inodes` are the provisioning charge only. Fresh headroom is never read from the record. It comes from the live project view (§9.4).

### 9.2 Join

The owner derives the public record from the private rows. Before S7, and at every readiness check (`upms-luks.sh` 1865–1868), it requires the public bytes to equal the bytes derived from private state. Both bind the same boot, generation number and filesystem UUID. Readers see only the public record and check it against kernel facts.

### 9.3 Readers and consumers

- `gateb_storage.load_record` accepts version 2 only. A v1 record is refused.
- For readiness-bound consumers, an absent or refused record makes the quota-backed path unproved: PREPARE, readiness-bound scope pins and every quota-backed writer hold (`HostUnknown`). The owner's replay before S6 (§6.2) does not read v2.
- Legacy readiness and the restricted `owner_policy` and `disposition_only` paths keep their own behaviour. They open no scope pin. Rule R-1 (§6.4) limits them further.
- `gateb_host.bind_storage` carries the scope rows into the current-generation record.
- `_Entry._bind` uses them for scope pins (§10).
- Owner `status` verifies and reports, using §9.4 reads for scope observation.
- `authorize` and `activate` require the v2 record, the join and §8 before any enrollment effect, in the order §8 states.

### 9.4 Allowed reads for scope observation outside setup and open

Scope observation by `status`, enrollment, the teardown checker, the entry and the supervisor may use only:
- `openat` with `O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC` from a held descriptor for directories;
- `openat` with `O_RDONLY | O_NOFOLLOW | O_NONBLOCK | O_CLOEXEC` from a held parent descriptor for regular files, after a no-follow `fstatat` shows a regular file: in the §7.2 walk, the bounded verified file reads below and the §11.2a leaf check;
- pinned enumeration: directory entries read from a held directory descriptor, never by path;
- bounded verified file reads: a no-follow open from a held parent descriptor, a type, owner, mode and link-count check on the opened descriptor, and a read capped at a fixed size (the public storage record, the readiness marker, `pg_hba.conf` in §11.2);
- `fstat` and `fstatat` without following links;
- `FS_IOC_FSGETXATTR`;
- `FS_IOC_GETVERSION` for the inode generation (`gateb_host.directory_object_witness`, lines 623–634);
- the descriptor mount ID from `fdinfo` and the existing `mountinfo` topology check;
- `EXT4_IOC_GETFSUUID` as used today;
- `fstatvfs` on a held scope descriptor for the project view, and on the held mount-root descriptor for the physical view;
- unprivileged `Q_XGETQSTATV` for active accounting and enforcement.

Scope observation makes no `Q_GETQUOTA` or `Q_SETQUOTA` call, no tag or limit change, no write in a scope and no `tempfile` call. Privileged limit reads stay at setup and open (D-B0d-3 option (i)).

This list governs scope observation only. It does not restrict `status`'s existing owner-history reconciliation (`upms-luks.sh` 579–581 and 691–722), which owner-tool r4 §4 carries with its own authority. That reconciliation may complete an interrupted scratch S5 publication. It publishes no storage record, `boot-settled` or marker, so it confers nothing (§6.4). The scratch roll-forward at S4–S7 stays with authorized `setup` and `open` (§6.2).

At each §B5 boundary and before each writer:
- the project view's `f_blocks × f_frsize` and `f_files` must equal the bound limits in verified units;
- each limit must be positive and below the bound mounted totals;
- check block headroom (`f_bavail × f_frsize`) and inode headroom (`f_favail`) separately against that scope's incremental demand through its worst authorized stop, including open-deleted and delayed-allocation charges;
- the physical proof at the mount root must also pass.

A view that cannot discriminate holds until the owner's option (ii) observer binds.

### 9.5 Identity

r2 §6.2 is carried: real descriptors, the full identity check, the existing `mountinfo` refusal of second mounts and submounts, and the continuity witness (filesystem UUID, generation number, boot, inode, inode generation, ID). Scope pins are never model `Directory` observations.

## 10. Entry and launch pins: the scratch specialization of retained Rule 2

B-0d r8 §5 (lines 103–111) commissions the new pin producer, launcher and glue rebindings and a revised R13 interface. B-0d r8 line 95 retains Rule 2. This section binds the exact scratch specialization of that rule. It changes no lock, lifetime, mount or first-access rule. So it needs no B-0d text.

### 10.1 Descendant pins

- Allocation locks stay keyed by the original roles. `gateb_b0d_lock.allocation` is unchanged. Scope and child names never become lock targets.
- The canonical allocation pin stays the role pin. For scratch it is the mount root, with ID 0 and the flag clear. PREPARE's physical read stays on it.
- Launch gains one closed set of permitted descendant identities, fixed by §4.1. A pin is required only for an operation that uses the target, and only once the target exists. Children are made on demand, so an operation that creates a child uses its scope pin as the parent.

| Identity | Kind | Pin required |
|---|---|---|
| (role, scope) for each §4.1 scope | directory | Always, on the readiness-bound path. |
| (`scratch:verify`, `scope-anchor`, `anchor-data`) | directory | For anchor operations, after the helper creates it. |
| (`scratch:verify`, `scope-verifier`, `<stem>.verify`) | directory | For verifier operations, after its creator makes it. |
| (`scratch:verify`, `scope-selection`, `archive-selection`) | directory | From `prepare_selection` until release. |
| (`scratch:verify`, `scope-sockets`, each socket directory) | directory | For that cluster's postmaster and connected clients, after the helper creates it. |
| (`scratch:decompress`, `scope-spool`, `<stem>.staging`) | directory | Held (§13). |
| (`scratch:diag`, `scope-diag`, `<stem>.diag`) | regular-file destination | Never a directory pin. Its creator holds it as a file destination. Held (§13). |

  Each descendant's path equals its parent pin's path plus the fixed name. It is opened by that name from the held parent pin and must be the same object. Scopes pass §9.5. Children pass the existing B-3 child checks under their scope pin. Regular-file leaves (`postgresql.conf`, `pg_hba.conf`) are never pins. §11.2 checks them through their held parents.
- The entry opens scope pins only on the readiness-bound `_bind` path, into the same descriptor session. Paths without a marker open none, as r2 §7 states.

### 10.2 Operands

Every operand except the socket address is derived as today: `os.path.relpath` from the birth-cwd pin to a reachable pin (`gateb_b0d_launch.py` 176), plus a fixed leaf name for a file operand. The reachable set now includes the descendant pins that the operation requires. A birth cwd may be a descendant pin. The held cwd, last-use census and post-launch first-access check cover descendant pins as they cover role pins.

### 10.3 Connections

- **Child libpq clients** (`pg_dump`, connected `pg_restore`): §11.3 chain checks and the existing peer check run immediately before birth.
- **In-process libpq** (`launcher.connect`, for example the checkpoint session at `archive.py` 1240): the same chain checks and peer check run immediately before connect. After connect, `SO_PEERCRED` on the connection's socket must give the postmaster's PID and the service UID.
- **Selection streaming** (`selection-event`, `selection-tombstone`: `pg_restore -f -` reading the dump from the selection descriptor) opens no connection. It takes no socket operand.

### 10.4 Callers to rebind

Each of these is rebound with its witness and manifest row when implementation returns:
- `gateb_b0d_launch.py`: pin checks, descendant set, `Supervisor` admission;
- `gateb_b3_glue.py`: birth, post-birth and `observed_cwd` checks;
- `gateb_b3_workload.py`: the `PostgresEndpoint` direct-parent checks at 224–237 (the data and verification pins sit under their scope pins, not the role pin); `launch_inputs` cwd and operand rules (§11.1); the final `recheck` (414–420), which today calls `_socket()` for any `postgres` invocation and must call it for the postmaster but not for a parser probe;
- `gateb_b3_helper.py`: creation (around line 194) and `prepare_selection` (682–698);
- `gateb_b3_capacity.py`: the WAL sampler (93–127), which must open `anchor-data` through the `scope-anchor` pin and follow §5;
- `archive.py`: `validate` (1068–1075) and its consumers (§11.5);
- `gateb_recovery.py`, `gateb_entry.py`, `gateb_host.py`, `gateb_storage.py`, `upms-luks.sh` as §§8, 9 and 14 state.

## 11. B-3 placement clause

### 11.1 Birth cwd, operands and temp, per operation

The rule: every program that acts on an existing cluster directory is born in that directory's held pin, with `-D .`. PostgreSQL's only cwd change is to its data directory, which is then the birth cwd. So each relative operand resolves to the same object at birth and at every later use.

| Operations | Birth cwd (held pin) | Operands | Later cwd | `TMPDIR` |
|---|---|---|---|---|
| `source` (postmaster) | `live` (the source data directory) | `-D .` as today; `hba_file` = relpath to `scope-sockets/source-socket/pg_hba.conf` | same object | relpath to `scope-tmp` |
| `source-config` (`postgres -C data_directory`) | `live` | parser only: `-D .`; `-C data_directory`; `config_file=postgresql.conf`; `data_directory=.`; `shared_preload_libraries=` | none: it exits before PostgreSQL's `chdir` | relpath to `scope-tmp` |
| `source-clean-*` (`pg_controldata`) | `live` | `.` | none | relpath to `scope-tmp` |
| `anchor`, `verify` postmasters | `anchor-data` / `<stem>.verify` | `-D .`; `config_file=postgresql.conf`; `data_directory=.`; `hba_file=../../scope-sockets/<dir>/pg_hba.conf` | same object | `../../scope-tmp` |
| `anchor-config`, `verify-config-*` (`postgres -C data_directory`) | the data-directory pin | parser only: `-D .`; `-C data_directory`; `config_file=postgresql.conf`; `data_directory=.`; `shared_preload_libraries=` | none: it exits before PostgreSQL's `chdir` | `../../scope-tmp` |
| `anchor-clean-*`, `verify-clean-*` (`pg_controldata`) | the data-directory pin | `.` | none | `../../scope-tmp` |
| `anchor-init`, `verify-init` | the empty data-directory pin, made by its creator | `-D .` and the existing options | held: SC-R5-INIT | `../../scope-tmp` |
| `pg_dump`, connected `pg_restore`, selection streaming | `scope-tmp` | libpq host = the absolute socket directory (§11.3), where connected | none | `.` |
| `verify-restore` | held (unchanged) | — | — | — |

**Configuration probe.** `source-config`, `anchor-config` and `verify-config-*` are parser invocations, distinct from the postmaster. It takes no `hba_file`, no `unix_socket_directories`, no socket chain and no peer check. It does not depend on a socket directory or HBA file made for a later postmaster launch. It may run before any socket directory exists. This keeps the HEAD probe route (`gateb_b3_workload.py` 365–369; `gateb_b3_helper.py` 49–52 and 239–243) apart from the postmaster route, through the final recheck too (§10.4).

**initdb.** Both initializers stay held under SC-R5-INIT. The capacity Q7 proof of every program `initdb` starts and its first file access must also show those programs keep the birth cwd. Until then they stay held. This adds no new open item.

**No cwd change elsewhere.** D4 proves from the pinned PostgreSQL 16.15 sources that `pg_dump`, `pg_restore`, `pg_controldata` and `postgres -C` make no `chdir`, and that the postmaster's only `chdir` targets its data directory. The existing post-launch cwd witness checks it: the process cwd must be the birth pin. A mismatch holds.

**Executor spill.** `temp_tablespaces` stays empty. PostgreSQL's executor spill (`base/pgsql_tmp`) stays inside the data directory, in its cluster's project, charged to line 108 or line 111. It never uses `TMPDIR`.

### 11.2 The temp sink

`scope-tmp` is the only `TMPDIR` target. The sink admits no temp writer. The sink exists so that an unexpected consumer writes into a bounded, inventoried scope, not outside the allocation. It must be empty at every inventory and last-use check. Any entry holds. Its 4 MiB and 24-inode limit stops such a write without touching another scope.

The supervisor and helper make no `tempfile` call on the attempt path. There is no write probe. D4 checks the absence of `tempfile` calls statically and by test.

### 11.2a Operand check, read-only

Before birth, the supervisor checks each relative operand, including `TMPDIR`, with §9.4 reads only:
1. **Directory steps.** Every component except a regular-file leaf is a directory step, including `..`. Walk them one at a time from the held birth-cwd descriptor with `openat` and `O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC`. A step that lands on a permitted identity whose pin is held must be the same object as that pin. For a directory operand, the last directory must be the same object as the target pin. For a file operand, it must be the same object as the leaf's held parent pin.
2. **Regular-file leaves.** In this order, before birth:
   - From the held parent pin, `fstatat` the leaf without following links. It must be a regular file with the service UID, permission bits 0600, link count 1 and the parent's device.
   - Open it from the held parent descriptor with `O_RDONLY | O_NOFOLLOW | O_NONBLOCK | O_CLOEXEC` (§9.4).
   - `fstat` the opened descriptor. Its device and inode must equal the `fstatat` result. Its `fdinfo` mount ID must equal the parent pin's.
   - For `pg_hba.conf`, also apply the existing HBA identity check (`_check_hba`, `gateb_b3_workload.py` 274–282): recorded identity, device, mode, UID, link count and exact bounded content.
   - Close the descriptor before birth.
3. **Anything else holds.** A missing leaf, a symbolic link, another file type, or a directory where a leaf is expected holds before birth.

The `.` operand is the birth cwd itself. The absolute socket operand keeps its own chain and peer checks (§§10.3, 11.3).

### 11.3 Socket address

r2 §8.2 is carried: the absolute socket directory comes from the held mount-root pin's path, plus `scope-sockets`, plus the socket-directory basename. The visible chain is revalidated level by level immediately before each birth and each in-process connect (§10.3). The complete socket pathname, including `.s.PGSQL.<port>`, must be at most 107 encoded bytes. The lock pathname is checked too.

### 11.4 Creation

The helper creates the three socket directories and `anchor-data` under their scope pins, and `archive-selection` under `scope-selection`. It uses the existing exclusive `mkdir`, mode 0700, exclusion and hold rules. Each new directory inherits its scope's ID and flag from the kernel. The helper reads both back on a real directory descriptor before first use. Writers never tag.

### 11.5 Archive selection join

- `archive.validate` (1068–1075) requires `workdir` to equal the `scope-selection` pin's path plus `archive-selection`. Any other path refuses.
- `prepare_selection` (`gateb_b3_helper.py` 682–698) compares the received descriptor with `archive-selection` opened from the `scope-selection` pin. It requires the same mount ID as that pin and the scope's ID from `FS_IOC_FSGETXATTR`. It returns that path.
- `_validate` writes the compressed intermediate and extracted parts only through `launcher.selection_fd` (`archive.py` 1078–1136). It never uses the path to write.
- Every downstream reader uses that same descriptor: part rereads (`archive.py` 735–755), selection streaming (957) and the dump feed for connected restore. A reader whose descriptor differs from `launcher.selection_fd` refuses, as line 738 does today.

## 12. Line 114 producers

These are the only producers in `scope-sockets`. Each is bounded before its effect:

| Producer | Live output | Failed output | Bound |
|---|---|---|---|
| Helper, per socket directory | the directory; one `pg_hba.conf` | a partial `pg_hba.conf` | The helper writes the fixed file once, before the postmaster's birth, as a bounded byte stream of at most 4 KiB. It then never writes there again. |
| Each postmaster, in its own socket directory | one socket inode; one lock file | a stale socket or lock after a crash | PostgreSQL 16.15 creates the lock with `O_EXCL` and replaces only a stale lock, so at most one lock file exists at a time. It removes an old socket before `bind`, so at most one socket exists. The lock file is one block. |

Bound: 1 scope root + 3 directories + 3 `pg_hba.conf` + 3 sockets + 3 lock files = 13 inodes. Blocks: 4 directory blocks + 3 file blocks + 3 lock blocks = 10 blocks, 40 KiB. Writes are serialized per directory: the helper finishes before the postmaster starts. Postmasters use separate directories.

Line 114 also names controls and registrations. The ratified text has no such writer on `scratch:verify`. Any control or registration writer there holds (§13).

The 60 MiB / 1,000-inode limit keeps line 114's total. It exceeds the bound above by a wide margin. That margin is headroom inside line 114, not credit for any other writer. The scope's hard limit is the guard that protects other scopes before the effect. The inventory check only detects an extra entry after the fact, and then holds.

`scope-tmp` has no admitted producer (§11.2). Its 4 MiB / 24 inodes is line 114's remainder after `scope-sockets`.

## 13. Unplaced writers, serialization and the closed residue path

- **Q3 hold, narrowed.** On the three scratch allocations only, hold any writer that no §4.1 scope or child admits. That includes the line 112 image-restore payload publisher and any independent scratch key or log copy (line 113). It does not touch writers this text assigns, or operations outside scratch. Lines 112–113 keep their physical budget. Before such a writer is admitted, a successor must give its scope, its actual-writer trace and its failure path.
- **Archive trace.** Capacity r6 lines 133–151 charge the sealed key part and framed log to line 117. W writes them through the selection descriptor (§11.5). Unwrapped keys and log verification stay in process (`archive.py` 735–755, 1333–1336). Restored SQL data, including wrapped-key rows, is charged to the anchor cluster's lines. This trace supports placement only.
- **Spool and diag.** Their writers stay held until B-5b binds each path, plus either a narrower per-worker budget in code or a serialization proof covering registrations, replacements, temporary output, children's output and residue. A common supervisor process is not such a proof.
- **Line 115, closed.** No residue co-residence credit is granted in any scope. Any entry left in `scope-verifier` by an earlier attempt makes the next verifier admission fail its fit check and hold. Line 115 stays in the physical proof with no writer. A future co-residence route needs a bound legal survivor, positive immutability of the old tree and an exact fresh admission. That is new design, not part of this decision.

## 14. Inventory and conflicts

r2 §9 is carried verbatim: inventory at every mount root and scope root, `Copy.scope`, unchanged basename validation, the two-way conflict rule and table-driven reconstruction.

## 15. Faults during an attempt

r2 §11 is carried: unproved preflight, a verified mismatch at a §B5 boundary, an admitted writer at its hard limit, and an injected `ENOSPC` with capacity proved are distinct. One addition: an anchor or verifier quota hit is attributed by §5. An unattributed hit is a qualification failure of the cluster's lines together. No owner mutation happens inside an attempt. This adds no incident type.

## 16. Migration

r2 §12 is carried, with two changes:
- An absent v2 record makes the quota-backed path unproved (§9.3). A v1 record is refused.
- Same-boot generations without durable private rows hold under §6.2. D-OT-2 applies: no retrofit and no retagging.

No host observation was made. The statement that no installed generation exists rests on the recorded installed-route hold.

## 17. D4 acceptance tests

Every negative starts from a passing control and changes one condition. It asserts the exact refusal, the earliest blocked effect, the surviving records and the fence. Each guard has a reachable single-edit mutant that a test kills. Redundant checks get separate controls. Equivalent mutants are explained. Fixture ioctl and quota doubles prove control flow only. They cannot qualify kernel behaviour or crash durability.

| # | Area | Required evidence |
|---|---|---|
| T1a | `setup` cuts | For each scratch role, cut before and after each effect: `mkdir`, `fchown`, tag, limit write, each readback, each S3 sync, S4 write, rename and parent sync, S5, S6, S7. Assert the exact durable state and the next `setup` result per §6.2. |
| T1b | `open` cuts | The same cuts on boot `open`. |
| T1c | `status` after each cut | Reports only. It takes no scratch step and writes no storage record, `boot-settled` or marker, including when S4 rows verify. At the S5 journal cut its existing `load` recovery completes the publication (T1d). |
| T1d | Legacy S5 completion, then every consumer, through the actual `load` path | Cut each scratch `publish_generation` after the successor owner state is durable and before the manifest replacement. Run `status`. The existing recovery completes the publication: the manifest equals the journal's after-manifest, the journal is cleared, readiness is `absent`, and no storage record, `boot-settled` or marker exists. From that state, each §6.4 consumer through its actual call path has exactly its listed outcome: owner `status`, `verify_readiness`, `authorize` and `activate`, teardown, `policy-check`, `disposition` and `restore`; `gateb_lock.observe_readiness` with the host verifier; `bind_storage` and `load_record`; the `_Entry` default bind through `ordinary`, `action(PREPARE)` and `_classify`; the `owner_policy` and `disposition_only` paths, which write nothing on scratch, and a later `ordinary` or `action` on that entry, which refuses `readiness_unproved` (R-1); the B-3 caller, which holds before birth (R-2). The existing recovery negatives keep their coverage and also run with a scratch `publish_generation` journal: missing serial document; mismatched serial document; history missing beneath a serial; wrong operation binding; wrong successor projection; a manifest equal to neither the before nor the after projection. Each holds before any state or manifest write. A durable interrupted close keeps its existing priority. |
| T1e | Exits and the scope gate from the T1d state, through the actual `open_all` path | (a) Current boot, usable mapping: authorized `open` passes the replay check and publishes S6 and S7. From the same control, a scope identity mismatch, and separately a hard-limit mismatch, hold before S6, and no storage record, `boot-settled` or marker is written. A cut after S6, then a v2 mismatch, holds before S7. (b) Fixture reboot with verified earlier-boot mapping absence: authorized `open` accounts `restart` by `record_restart_retirement` and keeps generation numbers, serials, restore history and dispositions. Earlier-boot mapping present, and separately ambiguous, holds `earlier_boot_mapping_present_or_ambiguous` with records unchanged. (c) Same boot, verified mapping absence: authorized `open` holds `held: current scratch mapper absent in this boot` with records unchanged and accounts no `abandoned-open`. After a fixture reboot it accounts `restart`. A durable interrupted close is classified first in each case. |
| T2 | Classifier | Exact roll-forward; partial rows; swapped rows between roles; mixed roles; rows with the wrong boot, UUID, device or intent; torn or differing S6 readback; pending close classified first; abandoned opening with verified absence; mapped current; earlier boot present, absent and ambiguous. The missing-rows hold applies only to a present generation. A cut after durable S4 rolls forward to S5 with no replay check and no v2 record. Positive replay with no v2 record: a cut after durable S5, rolled forward to S6 by authorized `setup` and by `open` from private rows and held descriptors; `status` after each cut takes no scratch step. Independent replay negatives, each from that passing control: an extra mount-root name with every scope exact; a wrong hard block limit, then separately a wrong hard inode limit and a nonzero soft limit, with correct scope identity and usage. Each holds before S6, and again before S7 from a cut after S6. The S5-durable controls include the legacy-completed state of T1d. |
| T3a | Preflight reboot witness | The F-RB1-01 earlier-boot incident, before any scope effect. Kept as a dependency test. |
| T3b | Same-boot policy | Violation injected before each tag and each limit write. The existing refusal. |
| T4 | Record and consumers | v2 negatives: non-canonical bytes, extra or missing key, version 1 or 3, wrong cardinality, wrong unit, wrong root charge, private/public mismatch, absent record. Consumers, each through its actual call path: `load_record`, `bind_storage`, `_bind`, PREPARE, owner `status`, `authorize` and `activate` through `enroll` and `first_scope`, teardown, launch admission. A refused record blocks enrollment before `validate` and before any enrollment state, journal or manifest write. The existing policy incident route is unchanged. The `owner_policy` and `disposition_only` branches open no scope pin and keep their behaviour. |
| T5 | Identity and read allowlist | r2 T5 cases. A fixture syscall trace on the actual call paths of `status`, `authorize`, `activate`, teardown, the entry and the supervisor shows scope observation uses only §9.4 reads, including pinned enumeration and bounded file reads: no `Q_GETQUOTA`, no tag or limit change, no write in a scope, no `tempfile`. `status`'s existing history reconciliation still runs where authorized. `status` takes no scratch step and writes no storage record or marker. Its only S5 effect is the existing journal recovery. |
| T6 | Fit | r2 T6 cases, plus the scope root deduction. |
| T7 | Adoption | §7.1: any entry or extra charge before readiness holds. §7.2: directories and files pass; a socket, FIFO, device or symbolic link holds without being opened; a file with two links; a usage difference; a wrong mount ID; a subdirectory with the flag cleared; a file with another ID. `status`'s scope observation reports and changes nothing. |
| T8 | Inventory and owner checker | r2 T8 cases. §8, through the actual teardown and `enroll` call paths: a disposable positive; a populated scope refuses before any teardown effect; nonce; missing scope; extra name; a prefix without rows; root-only usage exceeded by one block and by one inode; a project view that cannot discriminate holds; no `Q_GETQUOTA` call. |
| T9 | Conflicts | r2 T9 cases. |
| T10 | Option (a) and archive join | r2 T10 cases. `archive.validate` refuses any other workdir. `prepare_selection` refuses a same-name directory under the mount root or another scope. Part rereads, streaming and restore feed use the verified descriptor; a different descriptor refuses. |
| T11 | Launch | For each §11.1 row: actual argv, env, birth cwd and post-launch cwd. `TMPDIR` and every relative operand resolve to the target from the birth cwd and from the post-launch cwd. No temp fallback: with `scope-tmp` full or replaced, nothing is written outside it and the operation holds. Reachable controls, each passing before its negatives: **file** (valid `postgresql.conf` and `pg_hba.conf` leaves pass; a symbolic-link leaf, a replaced leaf, wrong mode, two links, wrong HBA content, a directory at the leaf name each refuse before birth); **directory** (a valid walk with `..` passes; a symbolic-link component, a replaced scope or child, a walk landing on another object each refuse); **probe** (each of `source-config`, `anchor-config` and `verify-config-*` passes, through `launch_inputs` and the final `recheck`, with no socket directory and no HBA file present, and takes no socket or HBA operand; the postmaster without its socket directory refuses). An operation that creates a child passes with only its scope pin. Descendant pins come from role pins. Endpoint parent checks use scope pins. In-process connections run the chain and peer checks. |
| T12 | Socket length | On the generated server operand and the client host, for each route: the full socket name at 107 encoded bytes passes; 108 refuses before birth or connect. The lock name is checked. |
| T13 | Closed residue | An entry left in `scope-verifier` holds the next verifier admission. A fresh empty scope passes. |
| T14 | Fault classes | The §15 cases, each with its own record, the fence kept, and positive drain and stopped state wherever an admitted failure requires them. |
| T15 | Kernel-backed (separately authorized) | Real socket birth, then the adoption hold; block and inode exhaustion per scope; same-project publication; `EXDEV` across mismatched inheriting parents; other scopes progressing; physical mount-root view against scope views; S3 and S4 crash durability; the §12 bound. For §5: the successor sampler witness on the full WAL charge basis (directories, `archive_status` and `summaries` entries, temporaries, still-charged unlinked WAL inodes); the transient-peak observer on the same basis; the admitted-phase ceiling, with the crossing sample failing; a passing sampled ordinary shutdown whose stop-tail sample is above 288 MiB or 384 inodes but within 384 MiB and 512 inodes; a failing stop above the full sub-budget, with the fence, drain and stopped-state evidence; an interrupted restore: an unrelated hold starts the stop tail, then the end-of-restore boundary sample during drain reads above 288 MiB or 384 inodes but within 384 MiB and 512 inodes, and the outcome keeps the original fence and failure attribution with no added WAL failure (no `b3_anchor_wal_peak_exceeded`). For the verifier successor: a term above its own bound with the total inside the envelope fails; a charge above the envelope fails; the initializer's pre-postmaster peak and surviving pool files are counted once. Measure real project and physical observations and cross-scope isolation. |

## 18. Owner decisions

**Q1 · Decided: (a), one cap.** The owner's record directs it. Ratification adopts the §5 erratum text. Option (b) is not pursued.

**Q2 · Closed in this decision.** No residue co-residence path (§13). It is not an open question.

**Q3 · Unplaced scratch writers.** Hold, on scratch only, every writer that no §4.1 scope or child admits, including line 112–113 writers (§13).
*Recommend yes.* The ratified text has no such writer active.

**Q4 · Split line 114.** `scope-sockets` 60 MiB / 1,000 inodes and `scope-tmp` 4 MiB / 24 inodes. The sink admits no temp writer.
*Recommend yes.* §11 fixes the cwd at each use and gives a lawful operand check. §12 names and bounds every producer. The split keeps line 114's total. T15 verifies the actual charges and failure residue.

**Consequences to accept with ratification.**
- A surviving socket or other special inode blocks adoption of a ready scratch generation until a lawful exit.
- A present current-boot generation that lacks verified durable S4 rows holds until a lawful exit. A durable interrupted close is classified first. An interrupted opening with verified current-boot mapping absence accounts `abandoned-open`. `restart` is accounted at a later boot only on verified absence. The existing `load` recovery completes an interrupted S5 journal. The generation may then be public `current` without readiness. That confers nothing (§6.4). It reaches readiness only through the replay check, or it holds. If its mapping vanishes in the same boot, it holds until a real reboot and then accounts `restart`. `abandoned-open` does not apply to it (§6.3).
- These are fail-closed by design.

## 19. Change map

r9 changes only what this map lists. The r8, r7, r6, r5, r4 and r3 maps stand for everything else, except the r7 and r8 rows for F-SCR6-01 and F-SCR7-01. r9 withdraws those two repairs.

| Finding | Disposition | Where |
|---|---|---|
| F-SCR8-01 · policy-check snapshot path | Closed by removal. The pending-cut handler and the `load` skip are gone. No command meets a public manifest that differs from owner state outside the existing journal recovery. The policy check and `snapshot`'s public check (`upms-luks.sh` 1030–1039, 1572–1582) run unchanged. | §6.2 |
| F-SCR8-02 · superseding-journal retry | Closed by removal. There is no superseding journal and no `s5_unpublished` marker. The exits are the existing W steps (§6.3). | §§6.2, 6.3 |
| F-SCR8-03 · skipped serial checks | Closed by removal. `load` runs `recover_publication` and the public check as at W. The serial, history, operation and projection checks all come before any write (583–605, 659–665, 697–719). | §6.2 |
| F-SCR7-01 · exits from the pending cut | Closed by removal. The pending cut is no longer a separate state. The `load` recovery makes the generation public `current`. §6.3 gives its exits from the existing classifier: `restart` at a later boot; a hold in the same boot on verified absence. | §6.3 |
| F-SCR6-01 · `load` completes S5 without replay | Closed by removal and by moving the gate. The replay check now gates S6 and S7, the only producers of the storage record, the `ready` boot row and the marker. §6.4 shows that public `current` without readiness and v2 confers nothing. Rules R-1 and R-2 cover what code alone does not show. | §§6.1, 6.2, 6.4, 7.1, 9.3, 9.4 |
| T1d, T1e | Replaced. T1d tests the legacy completion and every consumer's outcome. T1e tests the exits and the replay failures before S6 and S7. The existing recovery negatives keep their coverage. | §17 |

**Removed text.** From §6.2: the "Pending S5 journal" clause (the cut, the unauthorized-caller hold `scratch_publication_pending`, the authorized handling and the `load` public-check skip), its resolution table, the superseding exit and its five steps, the `s5_unpublished` marker, and the clause's "other journal states" and "interrupted close" bullets. The §6.3 superseding sentence. The §9.4 exception. The §18 superseding sentence. r8's T1d and T1e. The r8 §1 path paragraph, kept as citations only.

**Rebutted, in part.** The integrator's test list asked for a same-boot `abandoned-open` from the legacy-completed state. D2 r2 §B7.4 does not allow it. `abandoned-open` belongs to an interrupted intent, and after S5 the opening is complete. T1e asserts the hold instead. `abandoned-open` stays tested for an interrupted opening before S5 (T2).

## 20. Holds, non-goals and reopen triggers

**Held by name in this text:**
- `anchor-init` and `verify-init` (SC-R5-INIT);
- `verify-restore`;
- line 112–113 scratch writers, scratch control and registration writers;
- spool and diag writers;
- line 115 co-residence;
- any view that cannot discriminate;
- installed `setup` and `open` until F-RB1-01 binds.

**Non-goals:**
- any installed authority;
- lifting the B1, verifier restore, SC-R5-INIT or READER holds;
- any change to instance layout or A/B exchange.

**Reopen this amendment if:**
- the owner answers no to Q3 or Q4;
- a successor places a new writer on scratch;
- the kernel fixture shows a non-discriminating view, an `EXDEV` in a B-3 flow, or a §12 bound exceeded;
- a PostgreSQL program is shown to change cwd other than to its data directory.

## 21. Author's scope

- **Findings.** Two beyond Sol's. First, D2 r2 §B7.4 does not allow a same-boot `abandoned-open` from a legacy-completed S5. The existing hold at `upms-luks.sh` 1558–1559 is the rule (§6.3). Second, at HEAD `_Entry._bind` returns early once bound (`gateb_entry.py` 346–347). An entry first bound in a restricted mode could therefore reach a default `_target` without readiness. I found no HEAD path that does so outside the restricted observer itself, but code alone does not prove it. R-1 binds it. No agents were launched. I used only file reads, hashing and read-only Git.
- **Realized results.** None produced, run or reviewed. No gate evidence was prepared.
- **Variants.** One revision, following r8, that simplifies by removal. One route was evaluated: remove the exception and move the gate, as the integrator directed. The r8 superseding route was withdrawn, not compared. No data selected it.

Realized-record statement: none material, because this text places operational scratch trees and sets their limits. No product inspectability surface.
