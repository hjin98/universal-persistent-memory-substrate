# B-0d r7 and owner-tool r3 findings

20 December 2026 · SSDP 7.2.1 · Codex · Held proposals

The full B-0d amendment requires yes to capacity r6 Q2 and Q3. The owner-tool storage amendment requires Q3. Its control and installed admission handoff also requires Q2. Both answers are pending. The exact successors need a mechanical recheck and owner ratification under C2. Claude’s PASS with repairs covered r6 and r2. [Capacity r6](UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md) · [Claude delta check](UPMS_Gate_B_B0d_R6_and_Owner_Tool_R2_Claude_Delta_Check_2026-12-20.md)

B-0d §1 can be ratified separately, including F-R4-05 and F-R5-10. If the committed `gateb_b3_helper.py` hash changes before ratification, rebind its row and recheck the callers. B-0d r4 governs pending ratification. Installed E24 remains held for actor, first-access and independent census proof. [Committed helper path](../../src/upms/gateb_b3_helper.py)

## Serious Challenge

**SERIOUS CHALLENGE · F-B0D7-02 later-root reuse.** Route to the integrating D4 session and the B-0d and owner-tool D4 owners. The instruction to read back literal zero project usage after tagging an empty root is unrealizable with ext4 project accounting active. Linux v6.8 transfers the tagged inode to the target project's quota. The transfer adds the inode usage and its allocated and reserved space. Even a directory with no entries has an inode. A literal post-tag zero gate therefore holds a clean reuse attempt. This is a candidate D4 conflict. It leaves the accepted r4 caller authority and contract 0.42 intact. [ext4 project-ID change](https://github.com/torvalds/linux/blob/v6.8/fs/ext4/ioctl.c#L665-L738) · [Quota charge transfer](https://github.com/torvalds/linux/blob/v6.8/fs/quota/dquot.c#L1858-L1918)

The drafts propose reading zero usage before tagging, then requiring post-tag usage to match the new root alone. Count its inode and any charged directory blocks. At that same readback verify ID, inherit flag and unchanged limits before recording any root identity. Keep later-root reuse held pending explicit D4 disposition and a kernel-backed witness. Carry the same disposition into the capacity owner’s erratum. Never recalculate usage or reset counters to make the reading pass.

## Bound inputs and outputs

W is `R/.dev/wt16m` at committed HEAD `b5842f80ae4ce511e3047d90da83d52d2e6d178b`.

| File | SHA-256 |
|---|---|
| [B-0d r6](UPMS_Gate_B_B0d_D4_Amendment_Draft_r6_2026-12-20.md) | `57589763603f250891cc1af2a4ba568423a177f377cdf2d8a496fa785e4fb80d` |
| [Owner-tool r2](UPMS_Gate_B_Owner_Tool_Amendment_Draft_r2_2026-12-20.md) | `69fb6e27cb084f1f7317e27c0291ff16901a31ea533fddbb6c8812feb2ac036d` |
| [Claude delta check](UPMS_Gate_B_B0d_R6_and_Owner_Tool_R2_Claude_Delta_Check_2026-12-20.md) | `25101b08ccaa5bce6f08b40b84235e45910e10b6e7a90096635d4162ce0ac54e` |
| [B-0d r7](UPMS_Gate_B_B0d_D4_Amendment_Draft_r7_2026-12-20.md) | `1fa94d71845fd937716001e2094019ec7361369de2338dba5ba428f3b765f250` |
| [Owner-tool r3](UPMS_Gate_B_Owner_Tool_Amendment_Draft_r3_2026-12-20.md) | `18e6cf82819dac648dc780d6bd31a0b47675e1ce5bdedfa2d3d4d5f29ed0f61a` |

## Change map

| Finding | Repair |
|---|---|
| F-B0D7-01 | B-0d §2 and question 1 describe direct-write protection in (a), the removable leaf cap under delegation, and the joint unit bound in (b). Offer (a)+(b) and recommend it. All three require leaf readback. |
| F-B0D7-02 | B-0d §3 and owner-tool §§2, 4 and 5 bind two fixed exchange IDs, the old live ID through retention, and the pre-identity fresh-root path. Retained or unproved use holds the attempt. The literal post-tag zero requirement is routed above. |
| F-B0D7-03 | Give the capacity owner both §4 replacements in one block. Line 252 follows the owner’s OOM decision. |
| F-B0D7-04 | Owner-tool §2 restores the r1 safeguard. It covers quota-usage recalculation and resumed setup. §§4–5 carry it through command and fixture requirements. |
| F-B0D7-05 | Code links use `../../src/upms/…` and `../../ops-draft/…`. Workplan links use bare names. Preserve the linked predecessors as listed below. |
| F-B0D7-06 | B-0d §§3 and 5 add the inherit-flag check to the pinned external ledger parent before its physical availability reading. Add a refusal witness. |
| Shared F-B0D6-10 | B-0d question 3 holds the one live quota choice. Owner-tool r3 points to that question. |

## Proposed capacity r6 errata

For the capacity owner’s Q2/Q3 decision record or a bound successor. Route the later-root clause through the D4 disposition above. [Capacity r6 §4](UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md#4-proposed-storage-budgets-and-enforcement)

> **§4 line 228 replacement.** At admission re-read each pinned generation’s backing and mapping identity, ext4 geometry and active quota features. Verify exclusive preallocation. Read physical `f_bavail × f_frsize` and `f_favail` from a held descriptor on the pinned allocation mount root. On that descriptor require `FS_IOC_FSGETXATTR` to show `FS_XFLAG_PROJINHERIT` clear, and require `f_blocks`, `f_files` and `f_frsize` to equal the generation’s bound mounted geometry. Read each project’s quota headroom separately. Apply the inequality below to the physical reading and, with its scope reserve, to each project reading.
>
> For each resource require `available ≥ incremental worst-case demand + untouched reserve`. The incremental demand excludes that reserve. Include delayed allocation and blocks held by open, deleted files. Avoid charging overhead twice when availability already reflects it. Round up and include work through the worst authorized stop. Credit only verified residents in their own writer line. Hold on stale geometry or misfit.
>
> **§4 line 232 replacement.** The ext4 project check returns `EXDEV` for a link, rename or exchange only when a destination parent has the project-inherit flag and a project ID different from the inode moving into it. Put the live/stage exchange and the retained-original move under non-inheriting parents. Give live and stage distinct projects and keep the old live project with the retained original. Charge the parents’ names to the root-namespace line. Provision exactly two exchange IDs, A and B, at instance setup. Set both hard limits once at setup to the per-tree maximum for blocks and inodes across all their supported roles and phases, including the stop tail. Keep the limits fixed for the generation. Set other project limits once per generation at their scoped maxima.
>
> Share a project only for atomic operations inside one tree, such as ObjectStore stage-to-publish and the sealer’s partial-to-final link. Enforce narrower phase budgets in code, or prove serialization and immutability of the other writers. If independent writers can consume one another’s budgets, require a reviewed equivalent with enforceable isolation before launch. Keep the ledger’s independent file and namespace guard on its own filesystem, including its temporary-file and rename path.
>
> Under exclusive O and the required use exclusion between attempts, the owner tool may prepare a new empty stage root under a non-inheriting parent using the free A/B ID. Disposal of any retained original or other charged residue must be lawful and complete before reuse. Verify zero prior block and inode usage and the fixed limits before tagging. Before recording any identity of the root, verify ID, inherit flag, unchanged limits and usage attributable only to the new root. A new forensic-guard or other root follows the same pre-identity route with a free ID already bound for its scope. Hold when a lawful route or free ID is unavailable. Keep later-root reuse held pending D4 disposition of the post-tag reading.

Capacity r6 §5 line 252 must follow the owner’s F-B0D6-05 choice for control `memory.oom.group`. The attempt leaf keeps `memory.oom.group=1`.

## Owner questions and open items

**B-0d r7, after yes to Q2 and Q3**

1. Control cap. Choose (a) a root-created leaf, (b) root-owned unit `MemoryMax=`, or (a)+(b). Recommend (a)+(b) for leaf direct-write protection and the joint unit ceiling. Verify the separate leaf cap on every route.
2. Control-leaf OOM. Choose `1` with the mandatory durable pre-intake hold, or `0` with single-death handling and the host-level both-dead restart witness. Recommend `0` for the helper’s survivor path. The capacity owner aligns line 252.
3. Shared quota observation. Choose (i) the unprivileged tripwire with zero soft limits and privileged reads at setup/open, or (ii) the restricted root observer. Recommend (i) when both resources in every project view discriminate the limits and the setup/open proof binds. Otherwise use (ii). Keep exclusive O out of shared S. Record one answer for both drafts.

**Owner-tool r3**

1. Formatter under Q3. Approve the stated 4 KiB blocks, 256-byte inodes, 16 KiB ratio, 64 MiB journal and pinned defaults, or hold for another geometry proposal. Recommend approval subject to exact identities and mounted quota measurements.
2. Legacy generations. Hold retrofit and unsupported retagging for separate disposition, or commission a separately reviewed adoption route. Recommend holding.
3. Parser. Approve a shared pinned parser with A–E and R13 parity proof, or hold for another reviewed parity route. Recommend the shared parser. Use B-0d question 3 for quota observation.

The D4 owners still owe the zero-usage disposition. The capacity owner still owes the errata and Q2/Q3 decision. The exact drafts still need independent mechanical recheck. The future owner-tool fixtures, kernel-backed quota witness, installed-generation evidence and real-writer qualification retain their own gates.

## Material findings and scope

- Committed PREPARE passes `ledger.parent` through the same capacity path as allocation descriptors. The path reads fragment size and availability using `fstatvfs`. The ledger inherit-flag check must precede both readings. The instance sample currently comes from the custody descriptor. [PREPARE](../../src/upms/gateb_entry.py) · [Capacity reader](../../src/upms/gateb_host.py)
- The committed tool refuses installed `provision-b0d` after acquisition. Early refusal remains a proposed code change. The committed helper still matches the §1 binding. §1 is byte-for-byte unchanged from r6. [Owner tool](../../ops-draft/upms-luks.sh) · [B-3 helper](../../src/upms/gateb_b3_helper.py)
- The two fixed exchange limits must accommodate either tree in its later roles. Concurrent use remains bounded by the narrower writer and allocation proofs.
- The local check matched all 37 B-0d and 32 owner-tool hash rows. The kernel source check found the inode-charge conflict routed above. No agents were launched.

No realized results were produced, run or reviewed. No gate evidence was prepared. The scope was draft and review text, committed source, bound hashes and upstream Linux source for the charge-transfer question. Capacity measurements are inherited as cited inputs. Raw measurements, installed kernel behavior, live quota and cgroup behavior, PostgreSQL and Gate C qualification were outside this work.

Seven paper alternatives were compared across three choices. Three control-cap arrangements came from F-B0D7-01. The recommendation protects the leaf files against direct writes and supplies a root-controlled joint ceiling. Two root provisioning routes came from F-B0D7-02. The integrating session chose (b) to permit new empty roots between attempts while keeping the two limits fixed. Two zero-usage readings were considered for that route. Ext4 inode charging rules out literal post-tag zero. Zero before tagging plus exact root-only usage afterward is proposed and held for D4 disposition. OOM and quota observer choices carry forward from r6 and r2. No data or executable variants were run.

## Files for publication

Move both new drafts and this findings file together to `workplans/active/` when authorized. The following linked predecessors must accompany them. Keep frozen predecessor bytes. The old code links in findings-r6 remain historical.

- [B-0d r6](UPMS_Gate_B_B0d_D4_Amendment_Draft_r6_2026-12-20.md) and [owner-tool r2](UPMS_Gate_B_Owner_Tool_Amendment_Draft_r2_2026-12-20.md)
- [Claude r6/r2 delta check](UPMS_Gate_B_B0d_R6_and_Owner_Tool_R2_Claude_Delta_Check_2026-12-20.md) and [findings-r6](findings-r6.md)
- [B-0d r5](UPMS_Gate_B_B0d_D4_Amendment_Draft_r5_2026-12-20.md), [owner-tool r1](UPMS_Gate_B_Owner_Tool_Amendment_Draft_r1_2026-12-20.md) and [Claude r5/r1 review](UPMS_Gate_B_B0d_R5_and_Owner_Tool_R1_Claude_Review_2026-12-20.md)

Preserve the [r5/r1 author findings](findings.md) with that review’s bound inputs.
