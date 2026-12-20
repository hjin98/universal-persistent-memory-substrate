# UPMS Gate B B-0d D4 amendment draft r7

20 December 2026 · SSDP 7.2.1 · Codex · Held proposal

**Held. Ratification of the full amendment requires yes to Q2 and Q3 in [capacity r6](UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md), a mechanical recheck of the repaired drafts and owner ratification of the exact successor under C2.** Both answers are pending. A no to Q2 drops §2 and its installed provisioning, readback and control-loss mechanism. Existing key and fence rules apply. A no to Q3 drops §3 and the corresponding formatter, quota and admission bindings. Hold the affected capacity path for a revised owner decision. The §1 caller rows and associated F-R4-05 text, including the F-R5-10 repairs, can be ratified separately. If the committed `gateb_b3_helper.py` hash changes before that decision, rebind its row and recheck the caller rows. The capacity owner must resolve the [proposed errata](findings-r7.md#proposed-capacity-r6-errata) in the Q2/Q3 decision record or a bound successor. Later-root reuse also needs D4 disposition of the [zero-usage challenge](findings-r7.md#serious-challenge). B-0d r4 governs pending ratification.

This is a delta to ratified B-0d r4 under contract 0.42 §§B3.2 and B5. It defines the future mechanism for a bounded Gate B pilot. This drafting round is text only. Any subsequent work under this proposal starts in isolated fixtures. Installed controls require separate installed authority and evidence.

## 1. Rule 1 and helper caller repairs

Add to r4 rule 1: `provision-b0d` exists only in the fixture build and refuses in the installed tool. The fixture still requires the `STUB` build, an unsealed legacy inode, the configured account and a closed switch. Preserve the r4 post-seal owner action table.

This table replaces the r4 F-R-06 caller row. Its scope is the F-R-06 repair. The entries describe the bound sources. Held routes still require their own permits.

| B-0d interface | Callers and scope |
|---|---|
| `acquire(verifier=…)` | Host, enrolled entry and owner tool. On the sealed path, `Tool.locked` supplies `self.verify_readiness` to exclusive owner lifecycle acquisition. On the legacy path it supplies that verifier to the legacy acquisition. B-3 helper acquisitions described below omit the verifier. |
| `observe_readiness` and private `_ReadinessScope` | Host, adapter, entry, upgrade reconciliation and owner tool. `Tool.observe_readiness` uses the selected helper and the held acquisition. B-0d uses its private scope adapter for the legacy-format marker read. |
| `endpoint_key` | Daemon endpoint acquisition, ledger writer and the B-3 helper bootstrap. |
| `endpoint_matches` | Recovery and ledger token matching. |
| `Cutover` and `empty_parent` | B-3 helper bootstrap. It checks the pinned work parent for emptiness before the fixture fork. The helper stages its fixture cutover before constructing `DraftSupervisor`. |
| `Supervisor` | B-3 helper uses it through `DraftSupervisor`. The helper starts named children through the B-3 producer and its B-0d launch path. |
| `Pin`, `acquire` | In the helper process, `_Producer.provision` uses B-0d pins and takes shared S launch-barrier and verification-use locks under the held lifecycle scope. |
| `acquire`, `allocation` | In the key-holder supervisor process, `LaunchHelper.write_phase` takes shared S lifecycle and use locks and normalizes roles with `allocation`. |

E24 item 2 assigns the helper the endpoint, instance and lifecycle exclusions needed for launch. B-3 r5 rule 8 identifies it as the key-free launch part of the §B3.2 supervisor outside `upms-alloc`. Its descriptors and mappings count in the positive last-use census. Its allocation-using workload children run in the attempt leaf. These rows carry F-R5-10 from B-3 r5 through r6. Keep B-3 r6's fixture boundary, holder-death watch and channel-loss handling. Installed E24 stays held pending the exact installed actor and scope, first-access proof and independent census evidence. [E24 owner decision item 2](UPMS_Owner_Decision_Gate_B_E24_Key_Free_Launch_Helper_2026-12-19.md) [B-3 r5 rule 8](UPMS_Gate_B_B3_Glue_Amendment_Draft_r5_2026-12-20.md)

## 2. Rule 2 addition · Control memory and fencing

Use the following cgroup v2 shape. The leaf name `upms-control` is proposed. The exact installed unit and identities must be bound by the owner.

```text
delegated parent                   empty of direct processes
  upms-control                     supervisor, key holder, key-free launch helper
  upms-alloc                       empty of direct processes
    <boot>:<attempt>               source, anchor, verifier and all workload children
```

- Target systemd 249 with `Delegate=yes`. The unit's main process starts in the delegated root. This version lacks `DelegateSubgroup=`. Bind the exact root-owned unit and bootstrap for one of the following choices.
  - **(a) Root-created control leaf.** The root provisioning actor creates `upms-control` and grants the service account ownership of its `cgroup.procs` only. Keep the control leaf's `memory.*` root-owned. The service main process moves itself into that leaf via the delegated migration files. Root ownership protects the leaf files against direct writes. The service account can still disable `memory` in its delegated `cgroup.subtree_control` after clearing downstream enablement, or move out and recreate the leaf. The separate leaf cap relies on §B0.3 readback.
  - **(b) Unit-level ceiling.** Bind a root-owned unit `MemoryMax=` for the joint scope. Require the effective unit ceiling to accommodate the two caps and capacity r6's further headroom after competing charges. The main process creates and moves itself into `upms-control` using its delegated permissions. The service configures the separate 1 GiB leaf cap under §B0.3. The unit’s own `memory.max` is a joint bound the service account cannot write or remove.
  - **(a)+(b) Both controls.** Use the root-created leaf and root-owned unit ceiling together. Bind root to set the leaf controls after controller enablement.
- All three choices need leaf readback under §B0.3. Perform self-migration before enabling `memory` in the delegated root. Then enable it at the delegated root and `upms-alloc`, and set and read back the exposed controls before private intake. Bind who installs each setting. Verify controller availability and enablement at every distributing ancestor, domain type, empty internal nodes, and correct migration and delegation permissions. Hold until the unit and bootstrap produce this ordering. The fixture `provision-b0d` command supplies no installed authority.
- The B-3 owner creates the attempt leaf in `_attempt_group` under the launch barrier. Set and read back `memory.max=2147483648` and `memory.oom.group=1` there. Require `memory.max=1073741824` on the control leaf and read back the owner's selected `memory.oom.group` setting. The control cap covers joint resident processes, charged cache and key, archive and log buffers. Keep native `CLONE_INTO_CGROUP` placement for all allocation-using workload children. Verify both leaf identities, membership and the closed launch paths.
- Before private intake and any first control write, verify the control membership, pins, limits and effective ancestor headroom. Before each workload birth and authorized write phase, recheck the applicable control and attempt proofs under the existing acquisition, pins and barrier. Check both leaf caps, no OOM-immune control or workload participants, and at least 1 GiB of additional measured headroom at the host and effective common ancestors after allowing for the two caps and competing charges. A changed, unavailable or ambiguous sample holds. The planned total is 4 GiB. Qualification measures both leaves on the admitted schedules.
- On both leaves require `memory.swap.max=0` when the control is present. A positively absent control on the pinned leaf requires fresh host-wide zero active swap under OD-2. Recheck on restart. An exposed but unreadable control, active swap or unknown policy holds. Keep core, hibernation, crash-kernel and key-lifetime checks.
- The control leaf is a sibling of `upms-alloc`. Keep the exact fixed work parent's recursive `cgroup.events` `populated 0` as a necessary last-use and re-entry check. Keep the separate process-reference checks. A surviving control process that holds allocation pins still counts in the applicable last-use proof.

On holder death, control-leaf OOM or authenticated channel loss, stop further input, births and writes. Hold image publication and START. Preserve the settled record, fence and charged residue. Keep B-3 r6's child stop path. Treat in-flight effects as part of the failed prefix until positively classified. Bind where each long-running writer checks control liveness and stops. A surviving helper keeps its exclusion and watches the work parent through drain.

With control `memory.oom.group=1`, as proposed by capacity r6 §5, a control-leaf OOM kills the non-immune supervisor, holder and helper together and their locks can drop. A durable operational hold before private intake is mandatory. Use the existing settled PREPARED fence and durable READER records only if the successor binds their exact producers and proves that re-entry reads them as a refusal before intake or writes, even with an empty work parent and lost locks. If that prefix fails the proof, a new durable record and a model rebind are required before admission. Bind the failure cuts and rely on no final write by a dying process.

With control `memory.oom.group=0`, a single-task OOM can leave a survivor and use B-3's single-death handling. Keep the both-dead and empty-parent restart witness for host-level kills. Require proof that the fenced hold survives that cut.

A populated or unreadable work parent holds new entry and last use. After an empty sample obtain fresh exclusion, positive drain and stopped-state proof, and the applicable last-use and custody proofs. Reconcile partial output and incident accounting before any governed exit. Do not restart the helper after private intake. Use the existing owner incident and key-exposure routes. Death alone proves neither successful drain nor key exposure. Keep restart supervision from re-entering the failed attempt. [Linux 6.8 cgroup v2 reference](https://www.kernel.org/doc/html/v6.8/admin-guide/cgroup-v2.html)

## 3. Rule 2 and §B5 addition · Hard storage guards

The root owner tool provisions pinned ext4 generations under exclusive owner lifecycle and required exclusive use exclusion. Prove drain and applicable last use. Set project IDs and inherit flags only before recording any identity of the inodes being tagged, including a stopped-source identity for those inodes. Fresh setup and newly reserved scratch must tag before actual mounted generation and inode identity capture. Keep the pre-format reservation and opening intent for the intended number and UUID. Tag initial roots before setting limits from measured use plus allowance. An adopted generation verifies recorded trees and limits. The separate between-attempts route below applies to a new empty root. Hold any mismatch or part-tagged tree. Reconcile physical blocks and inodes, count hard-linked inodes once and include retained, open-deleted and delayed-allocation charges. Bind mapping, formatter and quota evidence together. [Owner-tool r3](UPMS_Gate_B_Owner_Tool_Amendment_Draft_r3_2026-12-20.md)

Hard quotas bound accidental overrun by writers that leave project attributes intact, under contract §B0.1 and §B0.3. An inode owner in the initial user namespace can set its own project attributes. At each §B5 boundary use `FS_IOC_FSGETXATTR` on every pinned project scope root to read back the project ID and inherit flag. Hold on a mismatch or unknown. Cover PostgreSQL, WAL, temp, sockets, diagnostics, failure paths and each direct writer, including archive opening, decoded spool and publication. Preserve code budgets for bounded streams and file creation. Keep the ledger's independent guard on its actual filesystem.

The ext4 project check returns `EXDEV` for a link or rename when the destination parent has `PROJINHERIT` and its project ID differs from the linked or moved inode’s. For exchange it checks both movements against their respective destination parents. Provision exactly two exchange project IDs, A and B, at instance setup. Live and stage have distinct projects. Stage becomes live after exchange and the retained original keeps the old live project. Move both roots under non-inheriting parents. Each moved root keeps its project and its descendants’ inheritance. Charge the parents’ names to the root-namespace line. Share a project only for atomic publication inside one tree, including ObjectStore stage-to-final and partial-to-final custody. Set both A/B hard limits once at setup to the per-tree maximum for blocks and inodes across every supported role and phase the tree can hold, including live, stage and retention. Include residents and stop tails. Keep the limits fixed for the generation. Enforce narrower phase budgets in code and preserve independent concurrent writer and allocation bounds.

Between attempts the owner tool may prepare a fresh stage root only under exclusive O and the required exclusive use and drain proofs. Select the A/B ID with no tree or retained residue. Any retained original under that ID must first be lawfully disposed of and its charges released. Before tagging, read back zero charged blocks and inodes and the unchanged limits for that ID. Create a new empty root under a pinned, non-inheriting parent. Tag it with the free ID and set its inherit flag. Read back the ID, flag, usage and unchanged hard limits before recording any identity of the new root. The proposed post-tag check reconciles usage to the new root alone, including its inode and any charged directory blocks. Require zero prior or descendant charges. A literal zero counter after tagging cannot pass on the referenced ext4 path. Hold later-root reuse pending D4 disposition of the [zero-usage challenge](findings-r7.md#serious-challenge). A later forensic-guard or other root follows the same route with a free ID already bound for its scope. Keep the guard and exchange trees in independent projects when they can coexist. With no lawful route or free ID, the attempt holds.

Read `f_bavail × f_frsize` and `f_favail` with `statvfs` on a held, ioctl-capable directory descriptor for the pinned allocation mount root. On that same descriptor require `FS_IOC_FSGETXATTR` to show `FS_XFLAG_PROJINHERIT` clear and require `f_blocks`, `f_files` and `f_frsize` to equal the generation's bound mounted geometry. Use the mounted physical totals after filesystem overhead. Hold on any mismatch, failed read or unproved root. Compare physical availability with co-resident incremental worst-case demand plus the untouched allocation reserve. Read project headroom separately. Compare each project's usable headroom with its incremental demand through its worst authorized stop, preserving any required scope reserve. Apply both block and inode comparisons. Round conservatively and count existing charges once. Ext4 can substitute project availability for physical availability on an inheriting descriptor. Keep both proofs at admission. On the external ledger’s independently pinned parent, require the same inherit-flag readback before sampling physical capacity. Hold if the flag is set or the read is unproved. Keep the ledger’s separate file, namespace and writer-exclusion proof on its own filesystem. [Linux 6.8 ext4 statfs](https://raw.githubusercontent.com/torvalds/linux/v6.8/fs/ext4/super.c)

The owner chooses between these observation paths.

- **(i) Unprivileged tripwire.** At setup and open the owner reads effective hard limits with privilege under exclusion and verifies zero soft limits for blocks and inodes. At each live recheck the supervisor uses `Q_XGETQSTATV` for active project accounting and enforcement and project-view `statfs` on each pinned inheriting scope root for current headroom. Require `f_blocks` and `f_files` to equal the bound hard limits in the verified units. For each resource require a positive limit strictly below the bound physical total and exact representability in the project view. Hold if the view cannot discriminate the bound limit. The setup/open proof and unchanged-limit rule carry the hard versus soft distinction.
- **(ii) Restricted root observer.** Bind a read-only observer to the verified acquisition, pinned allocation mount and approved project IDs. Limit the privileged operation to project `Q_GETQUOTA` or `Q_XGETQUOTA` for limits and usage. Verify active accounting and enforcement separately. Include outstanding reservations in the headroom proof. Bind its allowed inputs, units and caller. Give it no quota mutation or recovery key access.

For either choice, never acquire exclusive O under shared S. Require fresh kernel readings under the current pin and acquisition. A saved receipt supplies generation binding only. Denied, stale, conflicting or unknown proof holds. [Linux 6.8 quota permissions](https://raw.githubusercontent.com/torvalds/linux/v6.8/fs/quota/quota.c)

Recheck at each §B5 boundary and before a writer starts, under the corresponding admission locks. A preflight misfit holds before the effect. An admitted overrun or quota-triggered write failure holds and fails qualification. Preserve crash residue and confirm drain and stopped state. Restart or recovery needs separate lawful authority and a fresh bound. Record an independently injected write fault distinctly. Keep the existing Gate C, START-intent, disposition and external ledger holds.

## 4. Change map and retained r4 rules

| Finding | r6 → r7 |
|---|---|
| F-B0D7-01 | §2 explains direct-write protection and the joint unit ceiling. Offer both together and require leaf readback for all choices. |
| F-B0D7-02 | §3 binds two fixed exchange IDs, retention and the pre-identity new-root route. Hold reuse pending the zero-usage disposition. |
| F-B0D7-03 | Route the two §4 replacements and the §5 OOM setting to the capacity owner. |
| F-B0D7-05 | Fix published links and list the package files needed with the drafts. |
| F-B0D7-06 | §§3 and 5 guard the independent ledger parent sample with inherit-flag readback. |

- Rule 1 keeps the isolated fixture tree, real-operation/classifier distinction, owner layout, exact legacy seal, switch, selector and inner gate. Only `status`, `authorize` and `activate` can reach their existing admission checks after sealing.
- Rule 2 keeps the fixed role map, one mount per allocation, descriptor and path continuity, native birth, lock lifetimes, key-free envelope, authorized pipes, signal hygiene and sibling first-access checks. Post-creation failure still holds through positive drain.
- Rule 3 keeps `upms-posix-b0d`, root-owned legacy seal and namespace, shared lock inodes, lifecycle and host-wide use scopes, stable instance identity and borrowed versus new acquisitions.
- Rules 4–6 keep the exact mount pin, natural drain and last use under exclusion, the ratified 10-second monotonic close admission cutoff, the execution fence, sync and exact attribution, same-acquisition completion, and fresh-O fence retirement. The cutoff does not claim a bound on an already-stalled kernel call.
- Rules 7–8 keep restart accounting only from verified absence where already lawful, readiness published last, the §B7.2 projection exception, Q-1 READER proof, staged hashes, exact legacy seal, independent closed/open probes and expiring fixture permit. Keep the current model transitions.
- Carry F-R-07's held-acquisition seal regression and B-3's open cross-UID MX4 witness. L-act owns F-R-10's configured service UID, directory group and primary group or setgid proof. Carry N-1 and N-4 in B-3 and N-2 and N-3 in B-4. Preserve OD-2 and its reboot addendum requirement before L0, OD-5, the §B3.5 erratum, SC-5/OD-7 before L6b, SC-8/W28 at Gate C and separate live fault and reboot approvals.

## 5. Later implementation and hash impact

Bind the exact unit and delegation setup, installed owner provisioning entry, boot and before-privilege fence, cgroup readback and holder-loss producer, and their fixture equivalents. Bind `gateb_b0d_launch.py` (`Parent`, pin checks and `Supervisor` admission), B-3 `gateb_b3_glue.py` (`_attempt_group`, birth and post-birth checks), the actual backend and `gateb_b3_helper.py` bootstrap, channel, drain and write guards. Carry the native birth source and bind its exact compiled artifact and installed first-access producer.

Bind `ops-draft/upms-luks.sh` and its staged payload. The later changes include pure setup preflight and a locked recheck before durable writes, and the installed `provision-b0d` refusal before acquisition. Keep the existing `gateb_lock.py` acquisition. Bind formatter and project-map inputs, the owner-tool quota program and the chosen live observation path. [Owner-tool r3](UPMS_Gate_B_Owner_Tool_Amendment_Draft_r3_2026-12-20.md)

Bind physical and quota observation in [gateb_host.py](../../src/upms/gateb_host.py). In [gateb_entry.py](../../src/upms/gateb_entry.py), change `_prepare_capacity` at about line 471 to use an instance mount-root pin in place of `pins["custody"]` for physical capacity. Read the custody project's headroom separately. Apply the same allocation-root rule to scratch. Keep `ledger.parent` as the external ledger capacity descriptor. Before using it to derive fragment size or available capacity, require `FS_IOC_FSGETXATTR` to show `FS_XFLAG_PROJINHERIT` clear on that same held parent. A set flag or unavailable read holds PREPARE. Preserve the ledger’s independent parent and demand checks. Bind the new pin producer and revalidation, B-3 and later actual-writer consumers, and any revised R13 observer or readiness interface.

Add focused owner, host, B-0d and B-3 fixture witnesses and bind their manifest. Witness missing controller, wrong membership or limits, both-dead/empty-parent restart refusal, independent block and inode shortages, a set or unreadable inherit flag on the ledger parent, and crash, residue and restart refusal. Keep the kernel-backed quota witness and W28 real-writer qualification separately gated.

For the proposed implementation, expect replacements for the r4 bindings of `ops-draft/upms-luks.sh`, `src/upms/gateb_b0d_launch.py` and `tests/test_gateb_b0d.py`. Carry the current `gateb_b0d_birth.c`, `gateb_b0d_close.py`, `gateb_b0d_cutover.py`, `gateb_b0d_lock.py`, `gateb_lock.py`, `gateb_protocol.py` and model test bindings if the exact bytes still implement the retained rules. Reopen any of those bindings if the implementation touches their producer or behavior. In particular, a change to cutover or the lock reader needs a new binding and renewed caller review. Publish a new mechanism design, implementation report, witness record and staging manifest. The r4 design/report and inherited R13 and witness rows remain historical inputs and require successor rows where their claims change. Preserve all 31 original r4 bindings as history. This draft binds no new code bytes as an implementation and supplies no installed permit.

## 6. Bound inputs

W is `R/.dev/wt16m` at committed HEAD `b5842f80ae4ce511e3047d90da83d52d2e6d178b`. W inputs use committed bytes at that HEAD. The r4 owner decision binds r4 and its 31 original dependencies. B-3 r6 and capacity r6 are proposal inputs. The companion is [owner-tool r3](UPMS_Gate_B_Owner_Tool_Amendment_Draft_r3_2026-12-20.md). [Findings](findings-r7.md) binds both successor drafts by SHA-256.

The earlier drafts, reviews and findings are from this working package. Move the [listed package files](findings-r7.md#files-for-publication) with these drafts to `workplans/active/`. The other workplan and code bindings are from W.

| Input file | SHA-256 |
|---|---|
| [UPMS_Gate_B_B0d_D4_Amendment_Draft_r6_2026-12-20.md](UPMS_Gate_B_B0d_D4_Amendment_Draft_r6_2026-12-20.md) | `57589763603f250891cc1af2a4ba568423a177f377cdf2d8a496fa785e4fb80d` |
| [UPMS_Gate_B_Owner_Tool_Amendment_Draft_r2_2026-12-20.md](UPMS_Gate_B_Owner_Tool_Amendment_Draft_r2_2026-12-20.md) | `69fb6e27cb084f1f7317e27c0291ff16901a31ea533fddbb6c8812feb2ac036d` |
| [UPMS_Gate_B_B0d_R6_and_Owner_Tool_R2_Claude_Delta_Check_2026-12-20.md](UPMS_Gate_B_B0d_R6_and_Owner_Tool_R2_Claude_Delta_Check_2026-12-20.md) | `25101b08ccaa5bce6f08b40b84235e45910e10b6e7a90096635d4162ce0ac54e` |
| [findings-r6.md](findings-r6.md) | `c591e16cdef69d3f0a1c51ca12135346792b5a8d305e322e9c87130c10c70547` |
| [UPMS_Gate_B_B0d_D4_Amendment_Draft_r5_2026-12-20.md](UPMS_Gate_B_B0d_D4_Amendment_Draft_r5_2026-12-20.md) | `c0011694bd7ff23e46d68e87c49bfebedf0d83dd005cd31bbb2bfff4f76c8e4e` |
| [UPMS_Gate_B_Owner_Tool_Amendment_Draft_r1_2026-12-20.md](UPMS_Gate_B_Owner_Tool_Amendment_Draft_r1_2026-12-20.md) | `ad016eea9babb703504da150ac280d2fd5f44b86512efab379fbb2322349f456` |
| [UPMS_Gate_B_B0d_R5_and_Owner_Tool_R1_Claude_Review_2026-12-20.md](UPMS_Gate_B_B0d_R5_and_Owner_Tool_R1_Claude_Review_2026-12-20.md) | `31c97687a5f7a05c11dbc27b98a659d8e08cbeb25fcab71ca8230231113d2100` |
| [src/upms/gateb_entry.py](../../src/upms/gateb_entry.py) | `7a15ecae6026cfcc9aec6a8290ad8b0358b1095d88a746b12728359f17fcbd52` |
| [src/upms/gateb_lock.py](../../src/upms/gateb_lock.py) | `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9` |
| [UPMS_Owner_Decision_Gate_B_E24_Key_Free_Launch_Helper_2026-12-19.md](UPMS_Owner_Decision_Gate_B_E24_Key_Free_Launch_Helper_2026-12-19.md) | `9792606869501bda66c1add2727023f81c4d0233241dff2ddd32c1c73b4eebb0` |
| [ops-draft/upms-luks.sh](../../ops-draft/upms-luks.sh) | `c6365c3c3d5a28fb69fcde271a55ceb832cafc29fc32a3fe0a2f61dc745c7692` |
| [src/upms/gateb_b0d_cutover.py](../../src/upms/gateb_b0d_cutover.py) | `bc74c222c2bd6b98f324d614621a1c011b0194e16b54ba92a39e97f8f1ef2373` |
| [src/upms/gateb_b0d_launch.py](../../src/upms/gateb_b0d_launch.py) | `c9da1463aafa4b11df02fe4c841627ed73285d651f23bea518c7580f3729401d` |
| [src/upms/gateb_b0d_lock.py](../../src/upms/gateb_b0d_lock.py) | `5445e112e543ba93c5acf1ed7a211711dd52f41380d34781c561c16665b0ab51` |
| [src/upms/gateb_b3_glue.py](../../src/upms/gateb_b3_glue.py) | `dd3a417aa000cfb27f5bfa829954e550cbfcbc05d0d80f88ce71c9e59f29a705` |
| [src/upms/gateb_b3_helper.py](../../src/upms/gateb_b3_helper.py) | `c1715130f28ae5ea2294fad9de3c862625d4ae7106a7b31c79da9a4b01f0462c` |
| [src/upms/gateb_host.py](../../src/upms/gateb_host.py) | `df22e205f1cb53ecc8706951755ce431f9f4bc59cae844eb3a3eab2c5e116832` |
| [src/upms/gateb_protocol.py](../../src/upms/gateb_protocol.py) | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| [UPMS_Gate_B_B0d_D4_Amendment_Draft_r2_2026-12-19.md](UPMS_Gate_B_B0d_D4_Amendment_Draft_r2_2026-12-19.md) | `ab734c5d047e078bb34acaec31db5ed356e271e752a8c5f5aaa163fc05d842a7` |
| [UPMS_Gate_B_B0d_D4_Amendment_Draft_r3_2026-12-19.md](UPMS_Gate_B_B0d_D4_Amendment_Draft_r3_2026-12-19.md) | `f093195651e521d03864d5523c2064d4ec83726aa6015899409d1eac60b9314c` |
| [UPMS_Gate_B_B0d_D4_Amendment_Draft_r4_2026-12-19.md](UPMS_Gate_B_B0d_D4_Amendment_Draft_r4_2026-12-19.md) | `0fa52c46f464251e0fb14526b512566bc842236a87124e3531d53dab45beca27` |
| [UPMS_Gate_B_B0d_Implementation_Report_r4_2026-12-19.md](UPMS_Gate_B_B0d_Implementation_Report_r4_2026-12-19.md) | `ea92887d16fe529bba2bb3408f66b124334daca152c8a24aed3a8363e99a3b4b` |
| [UPMS_Gate_B_B0d_Mechanism_Design_r3_2026-12-19.md](UPMS_Gate_B_B0d_Mechanism_Design_r3_2026-12-19.md) | `e18bade9c676d412b8ca2a0ff1ba13d9e548a2ed88fccb9d1df8995aabcd82ef` |
| [UPMS_Gate_B_B0d_Mechanism_Design_r4_2026-12-19.md](UPMS_Gate_B_B0d_Mechanism_Design_r4_2026-12-19.md) | `f017324436f486ed45e9eb9082e8412eff811bc98c6641f354f20596fe6384bc` |
| [UPMS_Gate_B_B0d_R4_and_B3_Glue_R3_Claude_Review_2026-12-19.md](UPMS_Gate_B_B0d_R4_and_B3_Glue_R3_Claude_Review_2026-12-19.md) | `2ababaee1b214a105c976c30a1b7e81f642951f4de673ccb8caae4819d4eec43` |
| [UPMS_Gate_B_B3_Glue_Amendment_Draft_r5_2026-12-20.md](UPMS_Gate_B_B3_Glue_Amendment_Draft_r5_2026-12-20.md) | `c732490bb304e89267c37d304b4387716568f136e124dcb283c6d42b1f1a7b1b` |
| [UPMS_Gate_B_B3_Glue_Amendment_Draft_r6_2026-12-20.md](UPMS_Gate_B_B3_Glue_Amendment_Draft_r6_2026-12-20.md) | `d5b1921fb0b7c82ca0ac90e5cda2cc2cf8912005a8bf21ece698f04947f7cca8` |
| [UPMS_Gate_B_B3_Glue_R4_and_R13_Sidecar_R1_Claude_Review_2026-12-20.md](UPMS_Gate_B_B3_Glue_R4_and_R13_Sidecar_R1_Claude_Review_2026-12-20.md) | `df040da0aa1757ebb71d06611fb4d2121636cdc7dbc06fc1c9bccda3c4d2fbd6` |
| [UPMS_Gate_B_B3_Glue_R5_and_R13_Sidecar_R2_Claude_Review_2026-12-20.md](UPMS_Gate_B_B3_Glue_R5_and_R13_Sidecar_R2_Claude_Review_2026-12-20.md) | `37a8b95d3067b565c8c225933862d6746973427afc194bf570ed7c7e94e5205f` |
| [UPMS_Increment_16c_Gate_B_Successor_Workplan_Candidate_2_2026-12-19.md](UPMS_Increment_16c_Gate_B_Successor_Workplan_Candidate_2_2026-12-19.md) | `4f7b7507583b70eb3586ddbeb0bf1f0294f7611749a12aea065f905181248e9c` |
| [UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md](UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md) | `cb24d4f9360701151409d53a5530a97a5e45c9dbf2091485d1552255efba7fdc` |
| [UPMS_Owner_Ratification_Gate_B_B0d_R4_2026-12-20.md](UPMS_Owner_Ratification_Gate_B_B0d_R4_2026-12-20.md) | `a9f8e8b035d15e06505853bcac81209bb7998fdbc6a8461ad3f9436ccb78e669` |
| [UPMS_Owner_Ratification_Gate_B_B0d_and_Successor_C2_2026-12-19.md](UPMS_Owner_Ratification_Gate_B_B0d_and_Successor_C2_2026-12-19.md) | `c95aec3a870207fd03d93241c1b7e3d2316c8cc91c703ae52726c94b0e302e8b` |
| [UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md](UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md) | `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b` |
| [UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_R5_Claude_Delta_Check_2026-12-20.md](UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_R5_Claude_Delta_Check_2026-12-20.md) | `90ae3a473ebd7a21aaf7c9942bbd499eb53ced39f6c5361ede48fcf8545fc214` |
| [UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_R6_Claude_Mechanical_Recheck_2026-12-20.md](UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_R6_Claude_Mechanical_Recheck_2026-12-20.md) | `871d08d26362d8bc1a16dd20124abbaab9485c4e7110d1646bd56d64a98177d0` |
| [UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md) | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |

## Owner questions

After capacity r6 Q2 and Q3, decide these choices for the joint package.

1. **F-B0D6-04 and F-B0D7-01.** Choose (a) the root-created control leaf, (b) unit-level `MemoryMax=`, or (a)+(b). Recommend (a)+(b) for direct-write protection of the leaf files and a joint unit bound the service account cannot remove. All choices require leaf readback under §B0.3. Bind the systemd 249 self-migration and readback order.
2. **F-B0D6-05.** Choose control `memory.oom.group=1` with a mandatory durable pre-intake hold, or `0` with the single-death paths and the host-level both-dead witness. Recommend `0` to preserve the helper's survivor path for single-task OOM. Ask the capacity owner to reconcile §5 with that choice.
3. **Shared with owner-tool r3 · F-B0D6-10.** Choose (i) the unprivileged tripwire with privileged reads only at setup/open, or (ii) the restricted root observer. Recommend (i) if every exact project view is discriminating and the setup/open and lock proofs bind. Otherwise choose (ii). Record one answer for both drafts. Preserve the prohibition on exclusive O under shared S.
