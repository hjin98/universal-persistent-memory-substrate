# UPMS Gate B B-0d D4 amendment draft r5

20 December 2026 · SSDP 7.2.1 · Codex · Held proposal

**This draft binds only if the product owner answers yes to both Q2 and Q3 in capacity r6, and ratifies a cross-family-reviewed exact successor under C2. Both answers are pending.** A no to Q2 drops the control leaf, its installed provisioning and readback, and the new control-loss mechanism in §2. Existing key and fence rules still apply. A no to Q3 drops §3 and the associated formatter, quota and admission bindings. The affected capacity path stays held for a revised owner decision. In either case the caller corrections in §1 can be reviewed and ratified separately. B-0d r4 governs in the meantime.

This is a delta to ratified B-0d r4 under contract 0.42 §§B3.2 and B5. It defines the future mechanism for a bounded Gate B pilot. This drafting round is text only. Any subsequent work under this proposal starts in isolated fixtures. Installed controls require separate installed authority and evidence.

## 1. Rule 1 and helper caller repairs

Add to r4 rule 1: `provision-b0d` exists only in the fixture build and refuses in the installed tool. The fixture still requires the `STUB` build, an unsealed legacy inode, the configured account and a closed switch. Preserve the r4 post-seal owner action table.

Use the following caller rows in place of the r4 F-R-06 row. The entries describe the bound sources. They carry no permission to enter a held route.

| B-0d interface | Callers and scope |
|---|---|
| `acquire(verifier=…)` | Host, enrolled entry and owner tool. On the sealed path, `Tool.locked` supplies `self.verify_readiness` to exclusive owner lifecycle acquisition. On the legacy path it supplies that verifier to the legacy acquisition. B-3 helper acquisitions described below omit the verifier. |
| `observe_readiness` and private `_ReadinessScope` | Host, adapter, entry, upgrade reconciliation and owner tool. `Tool.observe_readiness` uses the selected helper and the held acquisition. B-0d uses its private scope adapter for the legacy-format marker read. |
| `endpoint_key` | Daemon endpoint acquisition, ledger writer and the B-3 helper bootstrap. |
| `endpoint_matches` | Recovery and ledger token matching. |
| `Cutover` and `empty_parent` | B-3 helper bootstrap. It checks the pinned work parent for emptiness before the fixture fork. The helper stages its fixture cutover before constructing `DraftSupervisor`. |
| `Supervisor` | B-3 helper uses it through `DraftSupervisor`. The helper starts named children through the B-3 producer and its B-0d launch path. |
| `Pin`, `acquire`, `allocation` | B-3 helper uses B-0d pins. The provisioning phase takes shared S launch-barrier and verification-use locks under the held lifecycle scope. `LaunchHelper.write_phase` takes its own shared S lifecycle and use locks and normalizes roles with `allocation`. |

The latter rows carry F-R5-10 from B-3 r5 through r6. Keep B-3 r6's fixture boundary, holder-death watch, channel-loss handling and installed E24 hold. Its helper can hold pins and create named setup entries under S exclusion. The current fixture helper forks and performs those actions outside the work leaf. Resolve SC-B0D5-02 in findings before giving an installed helper that placement. Bind the intended supervisory actor, its scope and independent last-use proof with the §B3.2 and B-3 owners. The helper gets no recovery key.

## 2. Rule 2 addition · Control memory and fencing

Use the following cgroup v2 shape. The leaf name `upms-control` is proposed. The exact installed unit and identities must be bound by the owner.

```text
delegated parent                   empty of direct processes
  upms-control                     supervisor, key holder, key-free launch helper
  upms-alloc                       empty of direct processes
    <boot>:<attempt>               source, anchor, verifier and all workload children
```

- The installed owner provisions the internal nodes and control leaf through a reviewed root-owned service unit. The service manager and the owner enable `memory` in `cgroup.subtree_control` at each distributing ancestor, including the delegated parent and `upms-alloc`. Verify the controller's availability at each handoff, the domain type and the absence of direct processes at the internal distributing nodes. Verify delegation and write permissions against the configured service account. Keep management of the control cap and the ancestor chain under the installed owner's authority. Start the control processes in their leaf before private intake or any writer. The owner tool's fixture `provision-b0d` command supplies no installed authority.
- The B-3 owner creates the attempt leaf in `_attempt_group` under the launch barrier. Set and read back `memory.max=2147483648` and `memory.oom.group=1`. The owner provisions `memory.max=1073741824` and `memory.oom.group=1` in the control leaf. Its limit covers the joint resident processes, charged cache and key, archive and log buffers. Keep native `CLONE_INTO_CGROUP` placement for allocation-using children, including clients and tools. Verify the leaf identities and membership, and prove workloads cannot take an alternate launch path.
- Before private intake and any first control write, verify the control membership, pins, limits and effective ancestor headroom. Before each workload birth and authorized write phase, recheck the applicable control and attempt proofs under the existing acquisition, pins and barrier. Check both leaf caps, no OOM-immune control or workload participants, and at least 1 GiB of additional measured headroom at the host and effective common ancestors after allowing for the two caps and competing charges. A changed, unavailable or ambiguous sample holds. The planned total is 4 GiB. Qualification measures both leaves on the admitted schedules.
- On both leaves require `memory.swap.max=0` when the control is present. A positively absent control on the pinned leaf requires fresh host-wide zero active swap under OD-2. Recheck on restart. An exposed but unreadable control, active swap or unknown policy holds. Keep core, hibernation, crash-kernel and key-lifetime checks.
- The control leaf is a sibling of `upms-alloc`. Keep the exact fixed work parent's recursive `cgroup.events` `populated 0` as a necessary last-use and re-entry check. Keep the separate process-reference checks. A surviving control process that holds allocation pins still counts in the applicable last-use proof.

On holder death, control-group out-of-memory kill, or loss of the authenticated control channel, stop further input, births and writes. Hold image publication and START. Preserve the settled record, fence and charged residue. Keep r6's existing child stop path. Treat any effect already admitted or in flight as part of the failed prefix until positively classified. Bind where each long-running writer checks control liveness and stops. A surviving helper keeps its exclusion and watches the work parent through drain. A group kill can lose both holder and helper and drop their locks. Require a crash-surviving hold or an equivalent existing durable prefix that makes an unreconciled attempt refuse on re-entry even after both processes die, including when the work parent is already empty. Bind the exact producer, ordering before private intake, reader, and cuts before admitting this mechanism. Do not depend on a final write by a dying process.

A populated or unreadable work parent holds new entry and last use. After an empty sample obtain fresh exclusion, positive drain and stopped-state proof, and the applicable last-use and custody proofs. Reconcile partial output and incident accounting before any governed exit. Do not restart the helper after private intake. Use the existing owner incident and key-exposure routes. Death alone proves neither successful drain nor key exposure. Keep restart supervision from re-entering the failed attempt. [Linux 6.8 cgroup v2 reference](https://www.kernel.org/doc/html/v6.8/admin-guide/cgroup-v2.html)

## 3. Rule 2 and §B5 addition · Hard storage guards

The root owner tool provisions the pinned ext4 generations under exclusive owner lifecycle and required exclusive use exclusion. Prove writer drain and the applicable last use for the affected paths. Bind and verify the mapping, formatter, mounted project-quota enforcement, project IDs, inherited project flags and hard block and inode limits as one owner-tool package. Tag and reconcile existing descendants under exclusion before readiness. Changing only a directory's project setting is insufficient for existing inodes. Charge each actual inode once, with its physical blocks and namespace. Verify retained, open-unlinked and delayed-allocation charges and unsupported aliases. Hold on an unexplained difference or any unsupported existing state. The companion owner-tool r1 defines the setup and the allocation totals.

PostgreSQL (live/source, anchor, verifier and the authorized later target and stage) and each other direct-writing scope need a hard block and inode guard. Follow each actual writer's data, WAL, temp, socket, diagnostic and failure paths. Cover the direct archive opener, decoded spool and any direct-writing publisher. A bounded stream or bounded creation still keeps its code limits. Keep byte and inode scopes across legal rename, link and exchange, including object stage/publication, image partial/final and live/stage/retained original. Bind the external ledger's separate file and namespace guard on its own filesystem. Keep disjoint quotas where concurrent writers need independent budgets. Where an atomic path requires one project ID, prove bounded individual consumption or exclude competing writers for the entire phase. A project ID gives one inode one quota domain. A nested pathname supplies no nested charge.

The unprivileged supervisor reads project identity and inheritance on pinned scope directories. It verifies a fresh effective enforcement, hard-limit and usage readback from a reviewed root-owned read-only kernel observer, bound to the same mount and acquisition. Call this observer without acquiring exclusive owner lifecycle underneath a shared supervisor acquisition. Bind its exact privilege and allowed requests. Keep it free of key material and quota mutation. A stored owner setup receipt or an owner status string cannot supply the live kernel limit proof. Denied, stale, conflicting or unknown readback holds. [Linux 6.8 quota permissions](https://raw.githubusercontent.com/torvalds/linux/v6.8/fs/quota/quota.c)

Read raw ext4 geometry and physical `f_bavail × f_frsize` and `f_favail` from a verified allocation-level descriptor whose `statvfs` is outside the project view. Check project headroom independently from the live quota reading. Compare physical availability with the incremental worst-case demand across co-resident scopes plus untouched reserve. Separately compare each project's headroom with its incremental demand and stop tail. Use inode checks at both levels. Round charges conservatively and avoid duplicate deductions for space already charged. A project-inherit directory can return project-derived `f_blocks`, `f_files` and availability on ext4. Capacity r6 §4 and contract §B5 need the explicit readback distinction in findings SC-B0D5-01 before positive installed admission. [Linux 6.8 ext4 statfs](https://raw.githubusercontent.com/torvalds/linux/v6.8/fs/ext4/super.c)

Recheck at each §B5 boundary and before a writer starts, under the corresponding admission locks. A preflight misfit holds before the effect. An admitted overrun or quota-triggered write failure holds and fails qualification. Preserve crash residue and confirm drain and stopped state. Restart or recovery needs separate lawful authority and a fresh bound. Record an independently injected write fault distinctly. Keep the existing Gate C, START-intent, disposition and external ledger holds.

## 4. Change map and retained r4 rules

| r4 locus | r5 delta |
|---|---|
| Rule 1 and F-R-06 | Carry both F-R4-05 repairs. Add F-R5-10 caller rows from the r6 code. |
| Rule 2 through the r3 role map | Add control and attempt memory settings, actor ownership and pre-writer readback. Add fail-closed holder-loss and restart proof. |
| Rule 2 and contract §B5 producer | Add generation-bound quota provisioning and the supervisor's independent scope, availability and limit checks. Refer formatter details to owner-tool r1. |
| Rules 3 through 8 and exact bindings | Retain the lock and close rules. Require successor bindings and evidence for changed mechanisms and installed artifacts. |

- Rule 1 keeps the isolated fixture tree, real-operation/classifier distinction, owner layout, exact legacy seal, switch, selector and inner gate. Only `status`, `authorize` and `activate` can reach their existing admission checks after sealing.
- Rule 2 keeps the fixed role map, one mount per allocation, descriptor and path continuity, native birth, lock lifetimes, key-free envelope, authorized pipes, signal hygiene and sibling first-access checks. Post-creation failure still holds through positive drain.
- Rule 3 keeps `upms-posix-b0d`, root-owned legacy seal and namespace, shared lock inodes, lifecycle and host-wide use scopes, stable instance identity and borrowed versus new acquisitions.
- Rules 4–6 keep the exact mount pin, natural drain and last use under exclusion, the ratified 10-second monotonic close admission cutoff, the execution fence, sync and exact attribution, same-acquisition completion, and fresh-O fence retirement. The cutoff does not claim a bound on an already-stalled kernel call.
- Rules 7–8 keep restart accounting only from verified absence where already lawful, readiness published last, the §B7.2 projection exception, Q-1 READER proof, staged hashes, exact legacy seal, independent closed/open probes and expiring fixture permit. Keep the current model transitions.
- Carry F-R-07's held-acquisition seal regression and B-3's open cross-UID MX4 witness. L-act owns F-R-10's configured service UID, directory group and primary group or setgid proof. Carry N-1 and N-4 in B-3 and N-2 and N-3 in B-4. Preserve OD-2 and its reboot addendum requirement before L0, OD-5, the §B3.5 erratum, SC-5/OD-7 before L6b, SC-8/W28 at Gate C and separate live fault and reboot approvals.

## 5. Later implementation and hash impact

Bind the exact unit and delegation setup, installed owner provisioning entry, boot and before-privilege fence, cgroup readback and holder-loss producer, and their fixture equivalents. Bind `gateb_b0d_launch.py` (`Parent`, pin checks and `Supervisor` admission), B-3 `gateb_b3_glue.py` (`_attempt_group`, birth and post-birth checks), the actual backend and `gateb_b3_helper.py` bootstrap, channel, drain and write guards. Carry the native birth source and bind its exact compiled artifact and installed first-access producer.

Bind `ops-draft/upms-luks.sh` and its staged payload, geometry and project-map inputs, root readback observer, `gateb_host.py` physical and quota observation, and the `gateb_entry.py`, B-3 and later actual-writer gates that consume it. Bind any revised R13 observer or readiness interface and its callers. Add focused witnesses in `tests/test_gateb_b0d.py`, the owner, host and B-3 suites, and the isolated fixture manifest. Witness missing controller, wrong membership or limits, OOM including the both-dead/empty-parent cut, and actual block and inode exhaustion, including crash, residue and restart refusal. Keep W28 real-writer qualification at its separate gate.

For the proposed implementation, expect replacements for the r4 bindings of `ops-draft/upms-luks.sh`, `src/upms/gateb_b0d_launch.py` and `tests/test_gateb_b0d.py`. Carry the current `gateb_b0d_birth.c`, `gateb_b0d_close.py`, `gateb_b0d_cutover.py`, `gateb_b0d_lock.py`, `gateb_lock.py`, `gateb_protocol.py` and model test bindings if the exact bytes still implement the retained rules. Reopen any of those bindings if the implementation touches their producer or behavior. In particular, a change to cutover or the lock reader needs a new binding and renewed caller review. Publish a new mechanism design, implementation report, witness record and staging manifest. The r4 design/report and inherited R13 and witness rows remain historical inputs and require successor rows where their claims change. Preserve all 31 original r4 bindings as history. This draft binds no new code bytes as an implementation and supplies no installed permit.

## 6. Bound inputs

W is `R/.dev/wt16m`, branch `upms-increment-16c-merged`, HEAD `7ded8ac` as specified in the brief. The r4 owner decision binds r4 and its 31 original dependencies. The current file bytes matched all 31. B-3 r6 and capacity r6 are proposal inputs. The companion text is `UPMS_Gate_B_Owner_Tool_Amendment_Draft_r1_2026-12-20.md`. The run findings bind both new drafts by SHA-256.

| File relative to W | SHA-256 |
|---|---|
| `ops-draft/upms-luks.sh` | `c6365c3c3d5a28fb69fcde271a55ceb832cafc29fc32a3fe0a2f61dc745c7692` |
| `src/upms/gateb_b0d_cutover.py` | `bc74c222c2bd6b98f324d614621a1c011b0194e16b54ba92a39e97f8f1ef2373` |
| `src/upms/gateb_b0d_launch.py` | `c9da1463aafa4b11df02fe4c841627ed73285d651f23bea518c7580f3729401d` |
| `src/upms/gateb_b0d_lock.py` | `5445e112e543ba93c5acf1ed7a211711dd52f41380d34781c561c16665b0ab51` |
| `src/upms/gateb_b3_glue.py` | `dd3a417aa000cfb27f5bfa829954e550cbfcbc05d0d80f88ce71c9e59f29a705` |
| `src/upms/gateb_b3_helper.py` | `c1715130f28ae5ea2294fad9de3c862625d4ae7106a7b31c79da9a4b01f0462c` |
| `src/upms/gateb_host.py` | `df22e205f1cb53ecc8706951755ce431f9f4bc59cae844eb3a3eab2c5e116832` |
| `src/upms/gateb_protocol.py` | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r2_2026-12-19.md` | `ab734c5d047e078bb34acaec31db5ed356e271e752a8c5f5aaa163fc05d842a7` |
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r3_2026-12-19.md` | `f093195651e521d03864d5523c2064d4ec83726aa6015899409d1eac60b9314c` |
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r4_2026-12-19.md` | `0fa52c46f464251e0fb14526b512566bc842236a87124e3531d53dab45beca27` |
| `workplans/active/UPMS_Gate_B_B0d_Implementation_Report_r4_2026-12-19.md` | `ea92887d16fe529bba2bb3408f66b124334daca152c8a24aed3a8363e99a3b4b` |
| `workplans/active/UPMS_Gate_B_B0d_Mechanism_Design_r3_2026-12-19.md` | `e18bade9c676d412b8ca2a0ff1ba13d9e548a2ed88fccb9d1df8995aabcd82ef` |
| `workplans/active/UPMS_Gate_B_B0d_Mechanism_Design_r4_2026-12-19.md` | `f017324436f486ed45e9eb9082e8412eff811bc98c6641f354f20596fe6384bc` |
| `workplans/active/UPMS_Gate_B_B0d_R4_and_B3_Glue_R3_Claude_Review_2026-12-19.md` | `2ababaee1b214a105c976c30a1b7e81f642951f4de673ccb8caae4819d4eec43` |
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r5_2026-12-20.md` | `c732490bb304e89267c37d304b4387716568f136e124dcb283c6d42b1f1a7b1b` |
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r6_2026-12-20.md` | `d5b1921fb0b7c82ca0ac90e5cda2cc2cf8912005a8bf21ece698f04947f7cca8` |
| `workplans/active/UPMS_Gate_B_B3_Glue_R4_and_R13_Sidecar_R1_Claude_Review_2026-12-20.md` | `df040da0aa1757ebb71d06611fb4d2121636cdc7dbc06fc1c9bccda3c4d2fbd6` |
| `workplans/active/UPMS_Gate_B_B3_Glue_R5_and_R13_Sidecar_R2_Claude_Review_2026-12-20.md` | `37a8b95d3067b565c8c225933862d6746973427afc194bf570ed7c7e94e5205f` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Successor_Workplan_Candidate_2_2026-12-19.md` | `4f7b7507583b70eb3586ddbeb0bf1f0294f7611749a12aea065f905181248e9c` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md` | `cb24d4f9360701151409d53a5530a97a5e45c9dbf2091485d1552255efba7fdc` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_B0d_R4_2026-12-20.md` | `a9f8e8b035d15e06505853bcac81209bb7998fdbc6a8461ad3f9436ccb78e669` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_B0d_and_Successor_C2_2026-12-19.md` | `c95aec3a870207fd03d93241c1b7e3d2316c8cc91c703ae52726c94b0e302e8b` |
| `workplans/active/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md` | `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b` |
| `workplans/active/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_R5_Claude_Delta_Check_2026-12-20.md` | `90ae3a473ebd7a21aaf7c9942bbd499eb53ced39f6c5361ede48fcf8545fc214` |
| `workplans/active/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_R6_Claude_Mechanical_Recheck_2026-12-20.md` | `871d08d26362d8bc1a16dd20124abbaab9485c4e7110d1646bd56d64a98177d0` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |

## Owner questions

These are additional decisions after capacity r6 Q2 and Q3.

1. Should the installed owner bind the control leaf through the existing service manager and require a durable hold before private intake? Recommend yes. Require a reviewed restart witness in which both control processes die and the work parent is already empty.
2. Should the quota observer be a narrowly privileged, read-only owner service with separate allocation and project readings? Recommend yes. Bind the interface with the capacity and contract owners, and prove it can read fresh limits without taking O underneath S.
3. Should the installed B-3 helper's direct control actions be bound explicitly under §B3.2? Recommend yes. List its pins, setup writes and lock lifetimes. Keep every named workload child in the work leaf and hold installed E24 until the owner approves the boundary and its evidence.
