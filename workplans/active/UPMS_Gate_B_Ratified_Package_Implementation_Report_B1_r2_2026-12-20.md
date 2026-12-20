# UPMS Gate B ratified package implementation report B1 r2

20 December 2026 · SSDP 7.2.1 · Codex · D4 fixture candidate

The worktree is based on `afce68bd143d553d4c81aaf4eb5453944f2dc4f5`, which records Claude’s B1 NO-PASS on `7223cac245d527e06ed2dedf5dea0b7c98bbf7f0`. B1 r2 is a worktree delta for independent review. The owner ratification has SHA-256 `5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51`. The B1 review has SHA-256 `6f779bcb27b801e1a9635ef2d92dd435ca64655784095e516bfab0f7c194d630`. [Owner ratification](UPMS_Owner_Ratification_Gate_B_Package_2026-12-20.md) · [B1 review](UPMS_Gate_B_Ratified_Package_Round_B1_Claude_Review_2026-12-20.md)

During the fixture run, the integrating session advanced HEAD to `c87cec4bd7bbc4fe90234fe417369e1f3fb03710` by adding the Round A owner-binding record alone. That record binds `f0361df` within the fixture scope and keeps the PREPARE hold pending a reviewed geometry producer. The tested source and fixture bytes match the r2 hashes after the HEAD advance. [Round A owner binding](UPMS_Owner_Binding_Gate_B_Round_A_2026-12-20.md)

## Serious Challenge

**SC-B1-1 remains open with the R13 interface owner and B-3 Rule 4.** Quota-backed scratch writers require a reviewed and ratified R13 successor for scope roots. Every scratch quota row is empty in the fixture record. Scratch names retain their current placement. Installed setup and open remain held. The earlier B1 report remains the historical record of the original routing. [B1 implementation report](UPMS_Gate_B_Ratified_Package_Implementation_Report_B1_2026-12-20.md) · [B1 review](UPMS_Gate_B_Ratified_Package_Round_B1_Claude_Review_2026-12-20.md#serious-challenges)

## Change map

| Finding and authority | Repair and witness |
|---|---|
| F-RB1-01 · Owner-tool r4 §3 | The owner preflight and model snapshot use the same active scratch row. A current row of any boot or an opening row with recorded open intent qualifies, including an opening that has yet to write mount intent. A visible ready marker also routes to the incident fence. The locked incident path checks unresolved publication before any recovery and uses the model’s `_policy_affected` set when recording. The reboot witness fails on `7223cac` and passes with the repair. It verifies the private sample, published incident, guard, and absence of readiness for verify 1, decompress 1 and diag 1. A reserved row without open intent follows pure refusal. |
| F-RB1-02 · D-OT-1 and owner-tool r4 §1 | `64bit` is in both the explicit formatter feature set and ext4 readback fixture. The sampled host profile has SHA-256 `def9e1d4dbf51f44c51303349338086cf23d60c3cc7e9e99442ee554eb9f5de6`. The ratified clauses bind that format baseline. An ext4 report with the feature missing holds before mounting. |
| F-RB1-03 · Owner-tool r4 §§1–3 and 5 · D-OT-3 | Added discriminating input and state negatives for the reviewed guards. A static ABI expectation independently checks the ioctl number. A captured call at the libc seam checks the encoded quota command without issuing a quota syscall. Direct binding of a storage record still rejects a non-ready manifest. Production callers already gate that case, and the direct negative now covers the retained validator. The replay records the exact edit and oracle for each row. |
| F-RB1-05 · Capacity r6 §4 erratum and PREPARE | Enrolled CLI PREPARE reads geometry emitted by STUB setup through the production record reader and `ChainObservation`. The fixture supplies simulated kernel counters from its mount metadata and checks equality with the published record. A one-inode change in the sampled verify mount refuses PREPARE with the persisted stores unchanged. Matching counters allow PREPARE. |
| F-RB1-06 · Owner-tool r4 §§2 and 5 | The quota ioctl double refuses `O_PATH` with `EBADF` before consulting fixture xattrs. The verify-only adoption witness exercises a `.` alias and observes that errno. Two existing integration witnesses that reboot while expecting lawful adoption place their config-only PGDATA alias outside the live quota scope. The alias still resolves to the same pinned live directory. |
| F-RB1-04 and F-RB1-07 | The current binding and sandbox record is in `R/.dev/runs/s16cimpB1r2/findings.md`. The earlier B1 status lines describe the earlier run. |

## Review boundary

The regression exercises the unprivileged owner STUB, real file/schema publication, the model and CLI reader, descriptor checks on ordinary directories, sparse fixture files, and disposable PostgreSQL in relevant tests. Ext4 formatter and mapping effects, mount geometry, quota activation and kernel quota calls are simulated. The sample capacity margins are inherited authority inputs. Installed formatter and dependency pins, kernel-backed geometry and project-quota behavior, later-root reuse, custody writer isolation, B2, and any installed or Gate C authorization remain open. F-RB1-08 remains informational. The ext4 root inode check adds no filesystem identity beyond the UUID in the installed case.

## Verification and proposed bindings

| Module | Ran | Passed | Skipped | Seconds |
|---|---:|---:|---:|---:|
| `tests.test_gateb_storage` | 46 | 46 | 0 | 67.090 |
| `tests.test_gateb_owner` | 72 | 72 | 0 | 1112.449 |
| `tests.test_gateb_l0_kit` | 11 | 11 | 0 | 0.784 |
| `tests.test_gateb_integration` | 33 | 33 | 0 | 2149.922 |
| `tests.test_gateb_host` | 56 | 56 | 0 | 0.754 |
| `tests.test_gateb_upgrade` | 52 | 52 | 0 | 295.438 |
| **Total** | **270** | **270** | **0** | |

The final replay killed 28 applicable reviewer edits and all eight new probes. M01 is equivalent on r2 because the deleted same-boot condition is already absent. Its inverse, R01, fails the reboot witness. The invalid M27 deletion is represented by M27b, which was killed.

Run artifacts, the full mutant table, exact proposed SHA-256 deltas, variant lineage, and sandbox provenance are recorded in `R/.dev/runs/s16cimpB1r2/findings.md` and `R/.dev/logs/s16cimpB1r2/`.
