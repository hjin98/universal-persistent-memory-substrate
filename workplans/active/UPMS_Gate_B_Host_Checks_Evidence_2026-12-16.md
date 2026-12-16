# UPMS Gate B host checks implementation evidence

16 December 2026 · GPT-6.2 Sol (OpenAI family, implementation) · SSDP 7.2.1 · Owner option A. This record supports review of the owner-free D4 host helpers. The product owner retains acceptance, and Claude retains integration and arrangement of independent review.

## Possible SERIOUS CHALLENGES and required disposition

- **D4 proposal 0.19 §B3.3 and the recorded swap decision.** This workstation still has active swap and an apport pipe. It offers hibernation with an active platform mode. Its probe process was dumpable, with a zero soft core limit and an unlimited hard limit. A readiness assertion for this host would contradict the sample. The named operating interval also starts before privileged scratch creation and crosses executed child boundaries. The 0.19 review's G3 remains open. Gate B needs an owner-bound host and verified controls in every secret-bearing process, plus continuous operation under those controls. The sampler observes the calling process and host at the time of the call.
- **D4 proposal 0.19 §§B7.1–2, B7.4, under D3 0.3 protected custody.** If a successful readiness sample authorizes a later write without lifecycle exclusion, an owner operation can change the mapper or withdraw readiness in between. Rechecking both publications detects some changes during the sample. It cannot establish continuity, including an identical republication. Revision 3 does not implement the host-wide lock. The 0.20 handoff needs to bind exclusion or an equivalent owner-controlled handoff from observation through use. No caller was wired in this round.
- **Carried outside this scope.** The 0.19 review's G1 case can replay a nonce into a recreated directory during registration if the inode is reused. For registration, settlement and replay, the coordinator needs its own authorized state and witnesses. The review's instance-only rollback counterexample remains outside the measured surface. OD-4 places supported restores behind an owner tool that records provenance and forces a hold. Revision 3 does not realize that procedure. The executable durable prefix model is a separate work item.

## Binding and mutation boundary

The initial checkout at `R/.dev/wt16m` was clean at `b8c5a37acbf8c8f664714d2fef75193c67765e60` on `upms-increment-16c-merged`. Dirty counts in run headers include concurrent files when present. Source inspection of `require_current_source` in `upgrade.py` confirms the pending-schema pre-write refusal on this checkout. That entry point was outside this round's runtime test surface.

| Input | SHA-256 |
|---|---|
| `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_19_Gate_B_Allocations.md` §§B1, B2, B3.3, B5, B7 | `b85f1164b6234be95315821b63d89d123ace30ea1fb6a14fed8378448aa53a5d` |
| `UPMS_Migration_Contract_0_18_Gate_B_Sol_Review_2026-12-16.md` | `d55c3592a3d79d379c3688cc30cae5ce108592f698fbdacb4fd715c50b6936fb` |
| `UPMS_Migration_Contract_0_19_Gate_B_Sol_Review_2026-12-16.md` | `31c09e9beda781f7b7519fa8ce741d6f9de3c27b6e8469aa28e890affb39a59d` |
| `UPMS_Migration_Contract_Gate_B_Allocations_Review_Convergence_2026-12-16.md` | `177114f1d6c34cdad28eb320fcc8cdc33223c4a51a01fbb027790d5d8ddfa268` |
| `R/workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md` §16.1, parsing rules | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` |
| `UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md`, rules 3 and 6 and custody constraints | `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661` |
| `UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md` | `474e869aa5eb8b6a03a7eb52fd651d3ee458462bf4e07a2f0514322af0f96209` |
| `R/.dev/ops/upms-luks.sh`, revision 3 as observed | `c9d73b46ffc45b43bd10baa0b856c6e53ef381363bea5c4dd6267f3c32391a76` |

| Delivered repository path | SHA-256 or binding |
|---|---|
| `src/upms/gateb_host.py` | `685040d51f3171bd4589a47a71b84a57d5112e0b209ab36702f59ca30e516b3b` |
| `tests/test_gateb_host.py` | `400014cdb8e6072dbbd7c38cf18a6c8867e33b80d7ce5a17f505198ed92970d5` |
| `workplans/active/UPMS_Gate_B_Host_Checks_Evidence_2026-12-16.md` | This record. Integration can bind its digest externally. |

## Findings and proposed 0.20 readings

| Finding | Evidence from this round | Owed |
|---|---|---|
| G2, §B2 direct topology | The open descriptor supplies device and inode. The exact fdinfo mount ID selects a complete mountinfo row. The row must describe the approved ext4 mount root and actual block-device source. Opening the approved mount point independently must produce the same mount ID. Stacked mounts and submounts refuse. Sysfs binds exact mapper name, normalized cryptsetup UUID, one indexed loop slave and its backing path. A different mounted UUID refuses even when stale UUID metadata under the reused minor says the expected UUID. | A provisioned test host, live device/mapper/slave and cipher checks, loop backing provenance, and per-generation key provenance at creation/retirement. A plain mapper type alone leaves key handling undetermined. |
| Identity schema, §B1.6 | The `aid-1` value contains the ext4 filesystem UUID, manifest protection tuple (allocation, generation, kind, LUKS UUID where present, backing path), directory inode and SHA-256 of the 32-byte nonce. Device number and mount ID are separate observations. Fake renaming and deliberate re-enumeration from `253:0`/100 to `253:9`/400 preserved the same durable identity. | Real changed-device remount through all enrolled consumers and signed comparison. Slot enforcement, nonce registration and replay, enrollment and schema version adoption. |
| Host memory policy, §B3.3 | The sampler reports swap, resume, hibernation, crash kernel, core pipe, calling-process dumpability and core limits separately. Invalid or missing inspected settings yield `UNKNOWN`. Fixtures detected all seven policy violations. Real sample below. | Host controls before key creation and continuously through disposition. Enforce refusal before accepting a key, execution boundaries, later sampling, taint publication and custody behavior. |
| G5, §B5 accounting | Availability on an open allocation comes from `f_bavail` and `f_favail`, with `f_frsize` as the block unit. Fixture bound `(200 blocks, 2 inodes)` fits exactly. `(201, 1)` and `(1, 3)` refuse, with available blocks in the inode-short case. A subsequent test writer's injected `OSError(ENOSPC)` stays a write fault. | Admitted workload and failure peaks, preallocated backing, ext4 overhead, exclusive writer set, ledger and custody reserves, write-phase rechecks and actual writer exhaustion. |
| G7, §B7 readiness | Strict root-owned revision 3 TSV and marker intake. It compares boot ID and exact allocation-generation/UUID maps, independently observes all four visible chains, and rechecks publications with the root descriptors still open. Absent, delayed, partial, wrong and stale fixture states refuse. | Shared lifecycle exclusion, revised provisioning tool and coherent publication, normal entry and accounting consumers, changed-device remount and real fenced reboot with explicit scratch disposition. |

The following interpretations are **proposed for 0.20**.

- **B1/B2 UUID and mapper.** Use Linux `EXT4_IOC_GETFSUUID` through the open ext4 directory descriptor. It reads the UUID from the mounted filesystem and avoids a cache keyed by a reusable device number. The tested Linux x86-64 kernel supports this ioctl for UID 1000. An unavailable ioctl, malformed reply or manifest mismatch yields `UNKNOWN`. Pin the ext4 and kernel ABI surface to the profile and qualify it on the live Gate B mapper. Expect cryptsetup's exact revision-3 forms `CRYPT-LUKS2-<uuid without hyphens>-upms-<name>` and `CRYPT-PLAIN-upms-<name>`.
- **B1 nonce.** Take the future registration owner's exact nonce filename as a parameter. Read it relative to the held FD, opening only a regular final component without following links. Use the digest in the durable identity. The registering/registered owner must settle publications, compare the expected digest and account for temporary or extra files.
- **B2/B7 revision 3.** Require canonical lowercase UUIDs, ASCII decimal generation values, the writer's UTC and GiB formats, known roles and record tags, exact retirement reason, unambiguous current/backing/UUID facts, and a current successor for each retired row. Validate file ownership and mode on open. A complete marker and manifest must name all four allocations. Treat size and retirement rows as owner statements with further qualification owed. Adopt any future revision's added record types through an explicit reader revision.
- **B3.3 process and hibernation.** Interpret both soft and hard `RLIMIT_CORE` as zero. A known `power/state` without `disk` or the explicit `[disabled]` disk mode establishes hibernation unavailable or disabled. A selected active disk mode violates. An ambiguous or missing input yields `UNKNOWN`. Match a pipe by the first stored character of `core_pattern`. Carry denial for any required `UNKNOWN` into the integrating coordinator.
- **B5 demand.** The caller states the remaining worst case as nonnegative counts of fragments and inodes for each checked allocation. It includes owed reserves on that allocation. Admission uses the budget and availability at the sampled instant. Real or injected write exhaustion has its own evidence owner.
- **B7 handoff.** The readiness sample is valid inside a separately established owner lifecycle boundary. Keep the descriptors the coordinator will actually use through the protected operation, and revalidate the selected role and slot at its point of use.

### Proposed consumer migration for §B1.6

| Consumer and current binding | Proposed change |
|---|---|
| `upgrade.Server.cluster_identity` returns device/inode plus PostgreSQL system identifier. | Use the pinned live or stage directory FD to obtain the durable `aid-1` identity, retaining the PostgreSQL system identifier. Compare the durable identity for the authorized phase and path slot. Keep current device and mount observations session-local. |
| `upgrade_custody._parent`, `write_prepared` and `require_prepared` bind raw device/inode in the outside authority and compare the cluster device. | Keep the established FD ownership and outside-parent checks. Give the custody parent its own inode/nonce identity. Establish protection/filesystem sameness with live/stage from verified durable allocation fields and same-session topology. Bind it with the attempt under both leases. |
| `upgrade_capture.verify_prepared`, `_require_image_prepared` and image binding verify exact staged records. | Version the identity part of the prepared and signed records. Keep exact authentication of persisted bytes, including any historical observation. When checking a current allocation, compare the versioned durable fields and PostgreSQL system identifier. Drive a surviving real remount through both the prepared and signed binding comparisons. |
| `upgrade.checked_intent` accepts a version-1 launch record only on exact raw cluster identity match. | Add an explicitly versioned enrolled path once its transitions and slots are authorized. Hold old staged records under the legacy rules. Never synthesize a durable identity from a legacy device observation. Preserve the public pre-write refusal. |

## Runs and observations

Command for product test execution and each independent scratch variant:

```bash
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src:. nice -n 19 "$R/.dev/env/bin/python" -m tests tests.test_gateb_host
```

The test runner loaded only this module. PostgreSQL and privileged tooling were outside the run. There were no database clusters from these runs. Logs are under `R/.dev/wip/i16c/r22/`. Each starts with the base short commit, dirty-path count and tested-file digests. Counterfactual entries carry their own mutated source digest, focused diffs and the actual test failures. Mutated sources lived in a disposable scratch copy.

| Log in `r22/` | Result | SHA-256 |
|---|---|---|
| `gateb_host_tests.log` | 36 tests passed, exit 0 | `183136e65d7502a09f4ce694b3facaf57a8225bd8e10ea02070ff36488242e99` |
| `gateb_host_counterfactuals.log` | All 73 named assertions failed as expected on the scratch variants, harness exit 0 | `2a1419df8bc90b6d42b7d881777c703982dac4029d0b5969e0f7301ac5eab1aa` |
| `gateb_host_probe.log` | Read-only probes completed, exit 0. Readiness was `UNKNOWN`, and five policy checks reported violations. | `cc119930bf29321d00172e2425e3af072f29348b8b4237e796fad7f13dd4e382` |
| `gateb_host_intake_tests.log` | 35 of 36 passed, exit 1. The recreated fake marker inherited mode 0600. Setting the writer's actual 0644 mode exposed the intended delayed-mount case. | `fa8f72d19364d6431d6728b18f7825a5ba887d73ca86187bc5e4eb276986df73` |
| `gateb_host_counterfactual_setup.log` | Runner setup stopped before launching any variant because of an escaped source literal, exit 1. | `43881802fb56dc3d3966f15e8fdaaa4daf636fd7edeffb392fdd677a240b5173` |
| `gateb_host_counterfactual_import.log` | 73 launches stopped at import because the scratch runner omitted `PYTHONPATH`. Zero tests ran, exit 1. | `a384a3313b9cdf274d9a4e2bf59f61f047b2f964c48a40c82ea213e7289ef1b9` |
| `gateb_host_counterfactual_first.log` | First executing matrix detected 71 of 73 by named assertion, exit 1. One mutation was blocked by a second manifest guard, and one hit a different capacity refusal. | `652182922c5defde26ed86a98ca6bbeb74d2233cce391424275e186b881edb2d` |

The final counterfactual log records 30 pairings for descriptor, device, mount, UUID and nonce checks. It includes 14 manifest and owner-file pairings, 8 readiness pairings, 16 memory-policy pairings and 5 capacity pairings. A counterfactual counted when the named test reported an assertion failure. The injected post-admission `ENOSPC` used a fixture writer.

The read-only probe ran at 10:27 local time as UID 1000 on x86-64 Linux `6.8.0-149-generic`, with Python 3.12.16.

| Descriptor | Current device and mount ID | Descriptor UUID | `statvfs` at probe |
|---|---|---|---|
| `/`, ext4, root `/` | 259:5, 11485 | Read successfully and agreed with the cached UUID on this ordinary device | 4,096 bytes/fragment, 35,287,504 available blocks, 58,548,955 available inodes |
| `/mnt/data`, ext4, root `/` | 8:3, 13775 | Read successfully and agreed with the cached UUID on this ordinary device | 4,096 bytes/fragment, 206,049,945 available blocks, 121,904,463 available inodes |

The exact mount rows and sysfs device numbers agreed. An unrelated loop backing file was readable. This namespace exposed no device-mapper volumes, UPMS roots, manifest, marker, `/dev/mapper` or `/dev/disk/by-uuid`. The public helper reported readiness `UNKNOWN` on the missing manifest. The statvfs probes used zero demand to observe the interface.

| Policy check | Observation | Result |
|---|---|---|
| Swap | Active `/swapfile`, 67,108,860 KiB configured | `VIOLATION` |
| Resume | `0:0` | `OK` |
| Hibernation | `freeze mem disk`, selected `[platform]` | `VIOLATION` |
| Crash kernel | `0` | `OK` |
| Core pattern | Pipe to apport | `VIOLATION` |
| Dumpability | `PR_GET_DUMPABLE=1` in the probe interpreter | `VIOLATION` |
| Core limit | `(0, -1)` (zero soft, unlimited hard) in the probe interpreter | `VIOLATION` under the proposed two-limit reading |

## Inspectability and limits

The material findings are the fixture refusals and unprivileged ioctl result, the host-policy mismatches, and the lifecycle and consumer boundaries above. No sub-agents were launched. The live envelope covers read-only current-namespace observations on two ordinary mounted ext4 devices and one unrelated loop. The fake-tree envelope covers all helper entry points, isolated Linux metadata and syscall results, and simulated descriptor re-enumeration. It leaves live cryptsetup and LUKS topology, actual remount/reboot, workload peak/preallocation and real writer faults, secret-handling and continuity, product gate entry, retirement, rebuild, exchange, and restart accounting unexamined. This is evidence for the host-helper implementation gate.

Two versions of the test fixture executed against the same host-helper source. The second corrected the intake marker mode and was selected because it reproduced the revision 3 writer and exercised the intended guard. Two executing counterfactual matrices reused the same suite. Each evaluated 70 unique source digests across 73 guard/test pairings, with 67 source digests in common and 73 unique mutated sources across both matrices. Three mutations were refined after the first run to isolate the unknown-role, delayed-mount and invalid-counter cases. Selection required the named assertion to fail in the final scratch run. The earlier escape and import launches produced zero test results. Three ioctl requests were tried at intake on the ordinary root ext4 descriptor. The generic request and a differently encoded ext4 request returned `ENOTTY`. The chosen request matched the installed kernel header and returned the UUID, then succeeded on both real probe descriptors. Udev was used as a comparison and no by-UUID link tree was available. There was no held-out dataset or production configuration selection.

No consequential judgment here relies on accepted D1/D2 authority. The work concerns D3 custody and storage, proposed D4 host behavior, the revision 3 formats and observed Linux behavior. No D1/D2 tension search was undertaken.
