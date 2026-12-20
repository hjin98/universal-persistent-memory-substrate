# UPMS Gate B ratified package implementation report · B1 r3

**20 December 2026 · SSDP 7.2.1 · GPT-6.2 Sol (Codex) · D4 fixture candidate.** Claude's delta check of `66012cd9c1202e81d5680aad484c6882dbd10f32` returned **PASS with repairs**. The worktree started at `0248db8c0ec994bb9a11dbd99f2db48a8c07e347`, which records that review. During the run the branch advanced to `f88ccc0a7d3fddb7c17f78255f4b9552bba547e1` with R13 documents and a README update. The reviewed implementation and test bytes at those commits match. [Claude delta check](UPMS_Gate_B_Ratified_Package_Round_B1_Repair_Claude_Delta_Check_2026-12-20.md)

## Changes and findings

| Finding | r3 disposition |
|---|---|
| F-RB1R2-01 · Medium | Added eleven negatives. The owner shim emits wrong ext4 block size, wrong block count, one extra ext4 feature, `needs_recovery` at format time, wrong mapping sector size or wrong mapping length. A canonical formatter manifest supplies a different binary path. Four otherwise-valid published records supply zero mounted blocks, zero used project inodes, zero project root inode or zero allocation root inode. Each witness kills the corresponding reconstructed edit on r3. |
| F-RB1R2-02 · Low | `ProjectQuota.check_descendants()` rejects every symlink with `held: symlink in project quota scope` before opening the entry or requesting project attributes. The dot-alias adoption negative kills a reversion to the former `O_PATH` branch. The nested symlink negative expects the same reason. The quota stub's direct descriptor test still expects `EBADF`. The owner tool's `QUOTA_SHA256` pin follows the revised module. |
| F-RB1R2-03 · Info | Note only. N02 and N03 target the defensive locked policy branch with readiness visible, no exposed scratch and no unresolved publication. Claude's attempt reached the publication fence first. Replay and reachability work for those two edits were outside this repair. |
| F-RB1R2-04 · Info | Historical baselines below use bytes read from commits. The r3 values identify the proposed working-tree files. |

**Installed-layout constraint · PGDATA alias outside the live quota scope.** The owner-tool or host-configuration owner must establish and verify this placement before the installed route opens. A `pg` symlink created within the live project holds adoption, even when its target is `.`. The layout constraint is recorded here for that owner. Installed setup and open stay held.

**SC-B1-1 remains open with the R13 and B-3 Rule 4 owners.** The R13 successor is in review. Scratch quota project rows remain empty. Installed formatter and dependency qualification, kernel-backed quota and geometry evidence, later-root reuse and the remaining B2 work stay pending. This report supplies author-side fixture evidence for review and owner binding. The existing Round A fixture binding still governs its scope. [Gate B owner ratification](UPMS_Owner_Ratification_Gate_B_Package_2026-12-20.md) · [Owner-tool r4](UPMS_Gate_B_Owner_Tool_Amendment_Draft_r4_2026-12-20.md) · [Round A owner binding](UPMS_Owner_Binding_Gate_B_Round_A_2026-12-20.md)

## Regression and mutation results

| Module | Tests | Result | Seconds |
|---|---:|---|---:|
| `tests.test_gateb_storage` | 48 | OK, exit 0 | 104.639 |
| `tests.test_gateb_owner` | 72 | OK, exit 0 | 1270.540 |
| `tests.test_gateb_integration` | 33 | OK, exit 0 | 2229.251 |

12 of 12 mutations killed, including 11 of 11 Claude edits. 0 survived. 0 invalid. All module runs reported zero real-host probes.

The full change map, exact mutation replay, logs, and scope limits are recorded in `R/.dev/runs/s16cimpB1r3/findings.md` and `R/.dev/logs/s16cimpB1r3/`. The evidence covers owner fixture commands, the production record reader and quota adoption with a quota double. Installed behaviour and kernel-backed ext4 qualification are outside the evidence envelope.

## SHA-256 bindings

| Path | Committed baseline at `f88ccc0` | Proposed r3 file |
|---|---|---|
| `ops-draft/upms-luks.sh` | `1f343adecec75cb2261b3a67614e633e89d182aa46e77fe072b624747a1b5fd2` | `6a0fe10799b6c65922fb72685ff4f3705db7e407a6c6f717f3ffa2b8eec30c7e` |
| `src/upms/gateb_project_quota.py` | `5b0d0ecbc6fa63bc8997d014504d16f3bc83a0e70a5e8064afd054e7fe70c461` | `2b0080ddf42f227b82582ef0bcfccbd2960d9829ceb55b2e644becbffbc7158f` |
| `tests/test_gateb_owner.py` | `1f86af39d8d81308e1abfc63c7842872906ced4ca350685c1043af78fa70c9d2` | `d4e40d8682d8c511ff95549705e8d12095ef5ef342d578f101a7a53423341266` |
| `tests/test_gateb_storage.py` | `4f9179cc6cd1fe21e5d2c898574fbb0312c77fd49789c7516cd01537b46ea0e3` | `945b785358eaddfe95a02800d285eb4799c14e237cfb9debb1897329dd741a7d` |
| `workplans/README.md` | `879cacd9c59284a9b547ea41a202d563457e9c509465994a7a20e2e2364e834f` | `238383ccfe4bdc0f6555bc91eba452aa09b1d8528c2c12a0934cca0f6075534f` |

The committed README SHA-256 was `7cad7a28d6ca67afd65d012a48d05070df7b092e4e05919419367b1e974b653c` at `7223cac`, `38c6a601e576a8ffd1f4c40b5f07ebcece17f3c7f0bb672950c004114dfacaf9` at `66012cd` and `c039f49061c0e570e5ff0795bb6a4cd9690a7a525554fb6a7c6b49de212671a9` at `0248db8`. The r2 report at `66012cd` hashes to `1c064b4f0e11d4de767f878b6070440c83753672b3589811b0c443b39c382b65`. Claude's delta check at `0248db8` hashes to `cdead9d92df2cba79242eac7813ea0ecf1cc13f2ab90c25eab06020026f72c50`. [B1 r2 implementation report](UPMS_Gate_B_Ratified_Package_Implementation_Report_B1_r2_2026-12-20.md)
