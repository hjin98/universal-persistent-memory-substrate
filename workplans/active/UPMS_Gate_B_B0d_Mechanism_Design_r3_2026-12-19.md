
# UPMS Gate B B-0d mechanism design r3

19 December 2026 · SSDP 7.2.1 · Codex · Draft delta

The D-147 reopening covers the allocation path and lock namespace defects.
Read this delta with the hash-bound [r2 design](UPMS_Gate_B_B0d_Mechanism_Design_r2_2026-12-19.md).
The [r3 amendment](UPMS_Gate_B_B0d_D4_Amendment_Draft_r3_2026-12-19.md) binds the code. The proposed installed callers
are part of the joint review. The [B-3 report](UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r2_2026-12-19.md) records both earlier stops, their owner decisions and the remaining joint gates.

## Allocation path and identity

Paths below are relative to the configured host root.

| Role | Path | Use lock |
|---|---|---|
| live | `mnt/upms/instance/live` | `use-instance` |
| stage | `mnt/upms/instance/stage` | `use-instance` |
| custody | `mnt/upms/instance/custody` | `use-instance` |
| scratch:verify | `mnt/upms/verify` | `use-scratch:verify` |
| scratch:decompress | `mnt/upms/decompress` | `use-scratch:decompress` |
| scratch:diag | `mnt/upms/diag` | `use-scratch:diag` |

O provisions these paths. The installed entry verifies one mount for each
allocation under §B2.2. Live, stage and custody share the instance mount.
The launcher checks the visible path and the held descriptor against
the captured device, inode and mount ID before creation. It derives each
relative operand from that same role map and pinned cwd. Close scope uses
the same role map. Preserve the existing single-mount rule. Retain the
shared lifecycle, host-wide launch barrier and per-allocation use locks
through the launch and its readback. [0.42](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md)

OD-6 retains its inode-generation check and residual risk. OD-7 retains its
persistent-role scope, fresh preflight and syncs. The launcher checks
current pins and supplies no nonce or continuation authority. The producer
still owns the setup and current mount proofs. [OD-6 and OD-7](UPMS_Owner_Decisions_Gate_B_OD6_OD7_2026-12-17.md)
[Producer contracts r8](UPMS_Gate_B_B0c_Producer_Contracts_r8_2026-12-18.md)

## Lock namespace and provisioning

Retain whole-file POSIX record locks. The process owns its locks from
creation onward. Shared locks use read-only descriptors. Exclusive
locks require write-capable descriptors. The seal identifies the old
protocol and has its own owner and group checks.

| Object | Owner and group | Mode | Creation and access |
|---|---|---|---|
| `run/upms-luks/lifecycle.lock` | root:root | 0644 before handoff, 000 after | O creates it via v7. The verifier seals the same inode under exclusive v7, with file and directory sync. Both new and stale v7 entries check the metadata. |
| `run/upms-luks/b0d` | root:service group | 0750 | O provisions the local directory before sealing v7. O and members of the configured group can open it. |
| `b0d/lifecycle` | root:service group | 0640 | O provisions once before the seal. O opens read/write for exclusive. H and S open read-only for shared. |
| `b0d/launch-barrier` and four `b0d/use-*` files | root:service group | 0660 | O provisions once before the seal. S uses the host-wide barrier and per-allocation use locks. O can open the use files for exclusive close exclusion. |
| `b0d/service` | service UID:service group | 0700 | O provisions the directory before the seal. |
| `b0d/service/cutover-*`, `lease-*`, `instance-*` | service UID:service group | 0600 | S creates each name on first acquisition. Endpoint paths derive the cutover and lease names. The inspected stable instance key derives the instance name. |

O must finish provisioning before a mode-000 seal can admit a B-0d caller.
Acquisition refuses a missing fixed inode, a different owner, group, mode
or inode, and nested reopening. Repeated provisioning checks already
created inodes. Interrupted provisioning with an incomplete file holds for
operator inspection. The fixture maps custodian and service to its test UID.
Production needs an independently verified service UID and group, with no
unrelated group members. The fixture-only owner command proposes the
provisioning step. The real boot handoff stays with later owner work.

Keep the r2 close fence and fresh-O retirement. Keep the absolute native
executable guard, signal reset, launch hold and host-wide exclusion. B-3
proposes the write-protected workload form and latches the hold before its
creation callback. This delta grants no stage handoff.

## Change map from r2

| Topic | Delta |
|---|---|
| §B3.2.1 and §B3.2.6 | Use the installed role paths and check the held and visible mount identity. |
| §B3.2.4 and §B3.2.5 | Reuse the same path map for the exact close pin. Carry the r2 effect and fence rules. |
| §B3.2.3 and cutover | Split legacy and new inode metadata. Provision fixed host locks and check shared and exclusive descriptor access separately. |
| Installed lock callers | The O, H and S candidate bindings and readiness observation are in the B-3 report. |
