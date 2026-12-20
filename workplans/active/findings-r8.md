# B-0d r8 and owner-tool r4 findings

20 December 2026 · SSDP 7.2.1 · Codex · Held proposals

The full B-0d amendment requires yes to capacity r6 Q2 and Q3. Owner-tool storage requires yes to Q3. Its control and installed admission handoff also requires yes to Q2. Both answers are pending. The exact successors require a mechanical recheck and owner ratification under C2. Claude's PASS with repairs covered B-0d r7 and owner-tool r3. [Capacity r6](UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md) · [Claude mechanical recheck](UPMS_Gate_B_B0d_R7_and_Owner_Tool_R3_Claude_Mechanical_Recheck_2026-12-20.md)

B-0d §1 can be ratified separately, including F-R4-05 and F-R5-10. If the committed `gateb_b3_helper.py` hash changes before ratification, rebind its row and recheck the callers. B-0d r4 governs pending ratification. Installed E24 remains held for actor, first-access and independent census proof. [Committed helper path](../../src/upms/gateb_b3_helper.py)

## Serious Challenge

No new Serious Challenge. The integrating D4 session disposed of the F-B0D7-02 post-tag zero challenge. The ext4 project-ID change transfers the tagged inode and its quota charges. The recheck confirmed that a literal post-tag zero would reject a clean reuse attempt. [ext4 project-ID change](https://github.com/torvalds/linux/blob/v6.8/fs/ext4/ioctl.c#L712-L796) · [Quota charge transfer](https://github.com/torvalds/linux/blob/v6.8/fs/quota/dquot.c#L1974-L2094)

Require zero block and inode usage under the free ID before tagging. After tagging and before recording any identity, require exactly one inode and the root's own `st_blocks × 512` bytes from `fstat` on the held descriptor. Verify ID, inherit flag and unchanged limits. Require zero prior or descendant charges and zero outstanding reservations. Later-root reuse is held pending the kernel-backed fixture witness in owner-tool §5 item 5.

## Bound inputs and outputs

W is `R/.dev/wt16m` at committed HEAD `b5842f80ae4ce511e3047d90da83d52d2e6d178b`. W was read only from committed bytes.

| File | SHA-256 |
|---|---|
| [B-0d r7](UPMS_Gate_B_B0d_D4_Amendment_Draft_r7_2026-12-20.md) | `1fa94d71845fd937716001e2094019ec7361369de2338dba5ba428f3b765f250` |
| [Owner-tool r3](UPMS_Gate_B_Owner_Tool_Amendment_Draft_r3_2026-12-20.md) | `18e6cf82819dac648dc780d6bd31a0b47675e1ce5bdedfa2d3d4d5f29ed0f61a` |
| [Claude mechanical recheck](UPMS_Gate_B_B0d_R7_and_Owner_Tool_R3_Claude_Mechanical_Recheck_2026-12-20.md) | `519e2f9d157b0d0f4869a3d3c656e3dff3d429f046fc14841add29cd716e912c` |
| [B-0d r8](UPMS_Gate_B_B0d_D4_Amendment_Draft_r8_2026-12-20.md) | `2f904b80c6629d5486c8891db1ed442eaebfeafbf5b34e34804f4ddaa7c265eb` |
| [Owner-tool r4](UPMS_Gate_B_Owner_Tool_Amendment_Draft_r4_2026-12-20.md) | `737f851863eeac298e190ea3cf6efbc6f34b11e6927e58dfb2d2dea3bd96e5b5` |

## Change map

| Finding | Repair |
|---|---|
| F-B0D7-02 · D4 disposition | Replace the D4-disposition hold with the kernel-backed fixture hold in both headers, B-0d §3, owner-tool §§2, 4 and 5, and the capacity erratum. Require exact usage before and after tagging. Owner-tool §5 item 4 covers control flow. Item 5 names both kernel readings. |
| F-B0D8-01 | B-0d §2 binds root's `+memory` write after self-migration for (a) and (a)+(b). §B0.3 readback checks UID 0 ownership and holds on a mismatch or failed proof. Update the basis of B-0d question 1 and add the fixture refusal. |
| F-B0D8-02 | Apply the integrating session's option (2) in B-0d §3 and owner-tool §§2, 4 and 5. Bind stage and live limits. Keep the limit fixed within an attempt. Permit only the proved stage-to-live increase or the zero-use return to stage between attempts. Charge each direct-writing tree at its current hard limits in the physical proof. Route the capacity-side text to the capacity owner below. |
| F-B0D8-03 | B-0d §3 and owner-tool §§2 and 4 apply r4's post-seal hold to the entire between-attempts route. Separate reviewed authority is required. The route fails closed meanwhile. |
| F-B0D8-04 | Restore owner approval in the line 232 erratum. Tighten the usage comparator and carry the kernel-backed fixture hold into that erratum. Carry forward line 228 and the line 252 dependency. |
| F-B0D8-05 | Correct the two Linux v6.8 anchors in the Serious Challenge record above. |

## Capacity r6 errata

For the capacity owner's Q2/Q3 decision record or a bound successor. Bind the stage and live limits from the applicable §4 writer and resident lines, including each stop tail. Verify both resource fits across exchange, retention and the next attempted use. Hold any phase with an unbound role limit or a physical misfit. [Capacity r6 §4](UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md#4-proposed-storage-budgets-and-enforcement)

> **§4 line 228 replacement.** At admission re-read each pinned generation’s backing and mapping identity, ext4 geometry and active quota features. Verify exclusive preallocation. Read physical `f_bavail × f_frsize` and `f_favail` from a held descriptor on the pinned allocation mount root. On that descriptor require `FS_IOC_FSGETXATTR` to show `FS_XFLAG_PROJINHERIT` clear, and require `f_blocks`, `f_files` and `f_frsize` to equal the generation’s bound mounted geometry. Read each project’s quota headroom separately. Apply the inequality below to the physical reading and, with its scope reserve, to each project reading.
>
> For each resource require `available ≥ incremental worst-case demand + untouched reserve`. The incremental demand excludes that reserve. Include delayed allocation and blocks held by open, deleted files. Avoid charging overhead twice when availability already reflects it. Round up and include work through the worst authorized stop. Credit only verified residents in their own writer line. Hold on stale geometry or misfit.
>
> **§4 line 232 replacement.** The ext4 project check returns `EXDEV` for a link, rename or exchange only when a destination parent has the project-inherit flag and a project ID different from the inode moving into it. Put the live/stage exchange and the retained-original move under non-inheriting parents. Give live and stage distinct projects and keep the old live project with the retained original. Charge the parents’ names to the root-namespace line. Provision exactly two exchange IDs, A and B, at instance setup. Bind the block and inode limits for each role, including residents, writer growth and the worst stop tail. At setup, set the initial live ID to the live limits. Set the stage limits on a free ID while its usage is zero, before tagging a fresh stage root. Keep other project limits fixed per generation at their scoped maxima.
>
> Share a project only for atomic operations inside one tree, such as ObjectStore stage-to-publish and the sealer’s partial-to-final link. Enforce narrower phase budgets in code, or prove serialization and immutability of the other writers. If independent writers can consume one another’s budgets, the owner must approve a reviewed equivalent with enforceable isolation before launch. Keep the ledger’s independent file and namespace guard on its own filesystem, including its temporary-file and rename path.
>
> Keep exchange ID limits fixed within each attempt, including after exchange. The newly live tree keeps the stage limits through that attempt. Only between attempts, under exclusive O and the required exclusive use and drain proofs, may the owner tool raise that ID to the bound live block and inode limits. Verify the completed exchange and absence of active writers. Read back both live limits before recording any identity for the next attempt that uses that tree as live. This role change cannot clear a refusal. Never enlarge a limit or reset counters to clear a refusal. The retained original keeps its live limits until lawful disposal. When its old ID reads zero usage, return it to the stage limits before reuse. Read back both stage limits while usage is zero.
>
> In the physical proof, charge each exchange tree that can write directly at its current hard block and inode limits. In the incremental inequality, credit only reconciled resident use already reflected in physical availability for that tree. A non-writing tree may be charged at reconciled resident use when exclusion and immutability are proved. Count each tree once through exchange and include the untouched reserve. Hold before a writer on physical misfit.
>
> Under the same exclusion between attempts, the owner tool may prepare a fresh empty stage root under a non-inheriting parent with the free A/B ID. Require lawful disposal of the retained original and any other charged residue before reuse. Verify zero block and inode usage and the bound stage limits before tagging. After tagging and before recording any identity of the new root, verify ID, inherit flag, unchanged hard limits, exactly one inode and the root's own `st_blocks × 512` bytes from `fstat` on the held root descriptor. Require zero prior or descendant charges and zero outstanding reservations. A later forensic-guard or other root follows the same pre-identity route with a free ID and limits already bound for its scope. Hold when a lawful route or free ID is unavailable. The entire between-attempts route is held for installed use after the seal pending separate reviewed authority under B-0d r4 and owner-tool §4. Later-root reuse is held pending the kernel-backed fixture witness.

Capacity r6 §5 line 252 must follow the owner’s F-B0D6-05 choice for control `memory.oom.group`. The attempt leaf keeps `memory.oom.group=1`.

## Owner questions and open items

**B-0d r8, after yes to Q2 and Q3**

1. **F-B0D6-04 and F-B0D7-01.** Choose (a) the root-created control leaf, (b) unit-level `MemoryMax=`, or (a)+(b). Recommend (a)+(b). Root writes `+memory` after self-migration to create UID 0 leaf files with direct-write protection. The root-owned unit adds a joint bound the service account cannot remove even if it recreates the leaf. All choices require leaf readback under §B0.3. For (a) and (a)+(b), verify UID 0 on the leaf controls there. Bind the systemd 249 self-migration and readback order.
2. **F-B0D6-05.** Choose control `memory.oom.group=1` with a mandatory durable pre-intake hold, or `0` with the single-death paths and the host-level both-dead witness. Recommend `0` to preserve the helper's survivor path for single-task OOM. Ask the capacity owner to reconcile §5 with that choice.
3. **Shared with owner-tool r4 · F-B0D6-10.** Choose (i) the unprivileged tripwire with privileged reads only at setup/open, or (ii) the restricted root observer. Recommend (i) if every exact project view is discriminating and the setup/open and lock proofs bind. Otherwise choose (ii). Record one answer for both drafts. Preserve the prohibition on exclusive O under shared S.

**Owner-tool r4**

1. **Q3 formatter.** Approve the explicit 4 KiB blocks, 256-byte inodes, 16 KiB inode ratio and 64 MiB journal with bound remaining defaults. Recommend yes, subject to exact tool and config identities and mounted quota measurements. A no holds the formatter path for a revised proposal.
2. **Generation disposition.** Keep legacy generations needing a feature retrofit or unsupported retagging held for separate owner disposition. Recommend yes. A no needs a separately reviewed disposition before adoption. Adopt only a lawful generation that verifies against the bound map under exclusion.
3. **Parser.** Approve one pinned parser shared by the owner and model-facing reader. Recommend yes, with both entry paths checked against the A–E fixtures and the R13 reader before any W23a attribution change. A no holds the parser repair for another reviewed parity proof.

The live quota observation choice is shared. Use the single [B-0d r8 question 3](UPMS_Gate_B_B0d_D4_Amendment_Draft_r8_2026-12-20.md#owner-questions) for both drafts.

The capacity owner still owes the errata and Q2/Q3 decision. The exact drafts still need an independent mechanical recheck and owner ratification. Later-root reuse needs the kernel-backed fixture witness. The installed route still needs separate authority and installed evidence. Real-writer and Gate C qualification remain gated.

## Material findings and scope

- The old fixed A/B limits would let the stage tree exceed its capacity line. The selected route holds the stage cap through the exchange attempt. Physical admission uses each direct-writing tree's actual hard limit. The cited capacity totals do not establish fit after a role change. The capacity owner owns that check. [Capacity r6 §4](UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md#4-proposed-storage-budgets-and-enforcement)
- The committed r4 rule holds this owner route after the seal. The draft adds no installed authority. [Ratified B-0d r4 text](UPMS_Gate_B_B0d_D4_Amendment_Draft_r4_2026-12-19.md)
- The input digests agree with the recheck's bindings for r7 and r3. B-0d §1 is byte-identical to r7. Owner-tool §1 is byte-identical to r3. The local checks found no additional material findings. No agents were launched.

This was text-only work. I produced, ran and reviewed no realized results and prepared no gate evidence. I read the drafts, the recheck, committed capacity and r4 text, and verified bindings and document bytes. Capacity measurements and kernel claims are cited inputs. Live quota and cgroup behavior, Ubuntu kernel patches, PostgreSQL and Gate C qualification were outside the envelope. No fixture was run.

I evaluated one directed text revision and ran zero data or executable variants. The bound Claude recheck compared three paper repairs for F-B0D8-02. The integrating D4 session selected its option (2) to preserve the hard stage guard and permit a proved between-attempts move to the live role. The other design choices carry forward from r7 and r3.

## Files for publication

Publish the three new files together to `workplans/active/` when authorized. Preserve the frozen predecessors.

- [B-0d r8](UPMS_Gate_B_B0d_D4_Amendment_Draft_r8_2026-12-20.md), [owner-tool r4](UPMS_Gate_B_Owner_Tool_Amendment_Draft_r4_2026-12-20.md) and `findings-r8.md`
- [B-0d r7](UPMS_Gate_B_B0d_D4_Amendment_Draft_r7_2026-12-20.md), [owner-tool r3](UPMS_Gate_B_Owner_Tool_Amendment_Draft_r3_2026-12-20.md), [Claude r7/r3 mechanical recheck](UPMS_Gate_B_B0d_R7_and_Owner_Tool_R3_Claude_Mechanical_Recheck_2026-12-20.md) and [findings-r7](findings-r7.md)
- [B-0d r6](UPMS_Gate_B_B0d_D4_Amendment_Draft_r6_2026-12-20.md) and [owner-tool r2](UPMS_Gate_B_Owner_Tool_Amendment_Draft_r2_2026-12-20.md)
- [Claude r6/r2 delta check](UPMS_Gate_B_B0d_R6_and_Owner_Tool_R2_Claude_Delta_Check_2026-12-20.md) and [findings-r6](findings-r6.md)
- [B-0d r5](UPMS_Gate_B_B0d_D4_Amendment_Draft_r5_2026-12-20.md), [owner-tool r1](UPMS_Gate_B_Owner_Tool_Amendment_Draft_r1_2026-12-20.md) and [Claude r5/r1 review](UPMS_Gate_B_B0d_R5_and_Owner_Tool_R1_Claude_Review_2026-12-20.md)

Preserve the [r5/r1 author findings](findings.md) with that review’s bound inputs.
