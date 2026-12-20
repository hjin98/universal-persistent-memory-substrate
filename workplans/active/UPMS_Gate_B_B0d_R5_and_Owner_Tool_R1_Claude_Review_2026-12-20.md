# Claude review of B-0d amendment draft r5 and owner-tool amendment draft r1

**Date** 20 December 2026
**Protocol** SSDP 7.2.1 (software-design, Independent Review contract)
**Reviewer** Claude (Anthropic, Opus 5.5), subagent of the integrating session
**Author of the subject** GPT-6.2 Sol (Codex, OpenAI)

**Independence.** This is a cross-family review. I wrote none of the two drafts or the findings file. Some authority inputs in the chain were written by Claude in earlier sessions: the capacity R5 delta check and R6 mechanical recheck, the L0 Kit R1 review and R2 delta check, and the B-3 glue reviews. This review is not independent of those inputs. I used them as cited evidence only and re-derived the kernel facts from source.

R is the repository root. W is `R/.dev/wt16m`, branch `upms-increment-16c-merged`, HEAD `7ded8acc52a5fc4eb543033a9a625d0c80dffaa1`. I wrote nothing in W and ran no Git writes.

## Inputs

| File | SHA-256 |
|---|---|
| `R/.dev/wip/i16c/b0d5/UPMS_Gate_B_B0d_D4_Amendment_Draft_r5_2026-12-20.md` | `c0011694bd7ff23e46d68e87c49bfebedf0d83dd005cd31bbb2bfff4f76c8e4e` |
| `R/.dev/wip/i16c/b0d5/UPMS_Gate_B_Owner_Tool_Amendment_Draft_r1_2026-12-20.md` | `ad016eea9babb703504da150ac280d2fd5f44b86512efab379fbb2322349f456` |
| `R/.dev/wip/i16c/b0d5/findings.md` | `f4d041d705e04c30eebb26bfd2de7568a878ac3a6be9431a42c7320fcad3074a` |
| `R/.dev/runs/s16cb0d5/brief.md` | `de0b2e87ae7ca79527ec217b8f3bb8cece36cc0aed338fca59efd57c3f270a29` |
| `W/workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r5_2026-12-20.md` | `c732490bb304e89267c37d304b4387716568f136e124dcb283c6d42b1f1a7b1b` |
| `W/workplans/active/UPMS_Owner_Decision_Gate_B_E24_Key_Free_Launch_Helper_2026-12-19.md` | `9792606869501bda66c1add2727023f81c4d0233241dff2ddd32c1c73b4eebb0` |
| `W/src/upms/gateb_entry.py` | `7a15ecae6026cfcc9aec6a8290ad8b0358b1095d88a746b12728359f17fcbd52` |
| `W/src/upms/gateb_lock.py` | `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9` |

I checked every hash row in both drafts against W. All 27 rows in B-0d r5 §6 and all 23 rows in owner-tool r1 §6 match. These include the r4 ratification record, contract 0.42, capacity r6 and its R5 and R6 checks, B-3 r6, the owner tool, `gateb_host.py` and `gateb_b3_helper.py`.

Kernel evidence: upstream Linux v6.8 `fs/ext4/super.c`, `fs/ext4/ioctl.c`, `fs/ext4/namei.c`, `fs/ioctl.c` and `fs/quota/quota.c`, read as text. The host runs Ubuntu 22.04.5 with kernel 6.8.0-149-generic, systemd 249, e2fsprogs 1.46.5 and cryptsetup 2.4.3. I did not check Ubuntu's patches to these files. I ran no mount, mkfs, quota or cgroup write.

## Verdicts

| Draft | Verdict | Readiness |
|---|---|---|
| B-0d D4 amendment draft r5 | **PASS with repairs** | Not ready now. Ready for owner ratification after one revision for F-B0D6-01 to -05 and -10, a mechanical recheck, and only if the owner answers yes to capacity r6 Q2 and Q3. §1 alone (F-R4-05 and F-R5-10 rows, with F-B0D6-02 and -03) could be ratified separately now. |
| Owner-tool amendment draft r1 | **PASS with repairs** | Not ready now. Ready after one revision for F-B0D6-01 and -06 to -12 and a mechanical recheck, and only with Q3 yes. |

Counts: 0 serious challenges confirmed. 1 High, 7 Medium, 4 Low.

Neither draft silently changes ratified B-0d r4 or contract 0.42. One unannounced effect on an r4-bound file is recorded in F-B0D6-09.

## Serious challenges

### SC-B0D5-01 · Narrowed. Not a serious challenge. Kept as High finding F-B0D6-01.

**The kernel fact is real.** In Linux 6.8, `ext4_statfs` first fills physical values. `f_blocks` is the block count less overhead. `f_bfree` is free clusters less dirty (delayed-allocation) clusters. `f_bavail` also subtracts reserved blocks and the reserved-cluster holdback. `f_files` and `f_ffree` come from the superblock. Then, only if the inode behind the descriptor has `EXT4_INODE_PROJINHERIT` **and** project-quota limits are enabled (`sb_has_quota_limits_enabled(sb, PRJQUOTA)`, which needs the `prjquota` mount option), it calls `ext4_statfs_project` (super.c:6835-6838).

`ext4_statfs_project` (super.c:6765-6804) takes `limit = min_not_zero(soft, hard)`. If that limit is non-zero and smaller than physical `f_blocks`, it **replaces** `f_blocks` with the limit and sets `f_bfree = f_bavail = limit − (curspace + rsvspace)`, floored at zero. It does the same for `f_files` and `f_ffree` with the inode limit. glibc derives `f_favail` from `f_ffree`. It does not take a minimum with the physical values. So a project view can report more space than physically exists. The author's 8 MiB physical versus 100 MiB project example is correct. The project view also still satisfies `f_bavail ≤ f_bfree ≤ f_blocks`, so the shape check in `gateb_host.require_capacity` cannot see it.

The counterexample is also concrete in today's code, not only in theory. `gateb_entry.py:471` checks instance capacity on `pins["custody"]`, which is the `instance/custody` subdirectory, not the mount root. The owner-tool r1 project map gives the supervisor's direct writers their own inherited project. Once that is applied, the PREPARE instance check would read the custody project's headroom.

**Why it is not a serious challenge.** Contract 0.42 §B5.2 asks for "available blocks and available inodes from `statvfs`" per allocation. A descriptor on the allocation's mount root, with no inherit flag, gives exactly that, with project quotas active. §B5 stays realizable and true. Quota headroom is an additional check that capacity r6 and both drafts already add. Capacity r6 §4 (line 228) is imprecise, not false. It says "on held descriptors" without saying which. It also says "Check `f_blocks` and `f_files` as geometry inputs". If that check is bound as equality with the generation's mounted geometry, it refuses a project view by itself, because the project branch replaces `f_blocks` only when the limit is below the physical value. So this is a D4 binding gap plus a one-sentence text repair in candidate capacity r6. No contract or D3 ruling is needed. Both drafts already state the right rule in principle (B-0d r5 §3 ¶4, owner-tool r1 §1 last ¶). What they lack is the concrete check and the named consumer. See F-B0D6-01.

### SC-B0D5-02 · Rejected. The record already answers it. Residue kept as Low finding F-B0D6-02.

The author says a literal §B3.2 reading puts every allocation-using child in an attempt leaf, but capacity r6 puts the helper in the control leaf.

The helper is not a §B3.2 child. It is part of the supervisor, and the record says so three times:
- The E24 owner decision (`9792606…`), item 2, says the helper "holds, or receives …, the endpoint, instance and lifecycle exclusions that a launch needs." §B3.2 requirement 2 forbids any child to hold the lifecycle lock or a use lock. So the owner's own design makes the helper a supervisor actor.
- B-3 r5 rule 8 (carried by r6, which carries r5 except where revised): "The helper is the key-free launch part of the supervisor under §B3.2. It runs outside `upms-alloc` … Its open descriptors and mappings count in the last-use census. Allocation-using workloads are its children and run inside the one attempt group."
- The B-3 r5 review closed F-R5-05 on that text.

The code agrees. `_Producer.provision` takes shared S launch-barrier and use locks as actor "S" (`gateb_b3_helper.py:172-176`). The helper creates workloads only through `DraftSupervisor.start_postgres`. §B3.2's "Scope" list (readers, decompressor, verification cluster, tools, source postmaster) does not include it. The supervisor itself also writes inside allocations from outside `upms-alloc`. §B3.2 governs children, not supervisor writes.

The last-use proof does not depend on the helper's cgroup. It rests on §B3.2 requirement 4's positive descriptor and mapping census, and B-3 r5 rule 8 puts the helper's descriptors in that census. Placing the helper in a sibling control leaf changes nothing here. The open part (the installed actor boundary and its first-access and census evidence) is already held under the installed E24 hold. No route to the §B3.2 owner is needed.

## Findings

### F-B0D6-01 · High · Bind the availability descriptor and its discriminating check

**Location.** B-0d r5 §3 ¶4 and §5. Owner-tool r1 §1 last ¶ and §6. Capacity r6 §4 line 228 (candidate). `W/src/upms/gateb_entry.py:471`. `W/src/upms/gateb_host.py:934-953`.

**Evidence.** See SC-B0D5-01. The drafts say "a verified allocation-level descriptor whose `statvfs` is outside the project view". They do not say how it is verified. They also do not name the existing consumer that passes a subtree descriptor (`pins["custody"]`).

**Required repair.**
1. B-0d r5 §3: the physical reading comes from a held descriptor on the allocation's mount root. On that same descriptor, require (a) `FS_IOC_FSGETXATTR` shows `FS_XFLAG_PROJINHERIT` clear (no privilege needed), and (b) `f_blocks`, `f_files` and `f_frsize` equal the generation's bound mounted geometry. Hold on any difference. Check (b) alone refuses a project view whose limit is below physical size.
2. Read project headroom separately (see F-B0D6-10). Require both comparisons, each with its own reserve rule, as the drafts already say.
3. B-0d r5 §5: name the change at `gateb_entry.py:471`. The instance reading must move from `pins["custody"]` to an instance-root pin. The custody project's headroom becomes a separate project check. Bind `gateb_entry.py` in §6.
4. Capacity owner: add one sentence to capacity r6 §4 line 228 in r7, or as an erratum in the Q2/Q3 decision record. It should say the `f_bavail`/`f_favail` descriptor is the allocation root, checked as above, and quota headroom is read separately. No contract 0.42 change.
5. Owner-tool r1 §5 item 2 already lists both shortage directions. Add case (b) above: a project-inherit descriptor passed as the allocation descriptor must refuse on the geometry mismatch. This needs the kernel-backed fixture of item 5. A loop-free backend can only simulate it.

### F-B0D6-02 · Low · Replace the SC-B0D5-02 dependency with citations

**Location.** B-0d r5 §1 ¶ after the table ("Resolve SC-B0D5-02 in findings before giving an installed helper that placement") and owner question 3. Findings SC-B0D5-02.

**Evidence.** See SC-B0D5-02.

**Required repair.** Cite the E24 owner decision item 2 and B-3 r5 rule 8 as the helper's §B3.2 status. Bind both by hash in §6. Drop the SC. Keep the installed E24 hold and the open installed-actor and census evidence, as B-3 already holds them. Owner question 3 can then be reduced to "bind the installed helper actor and census under installed E24", or removed.

### F-B0D6-03 · Low · Two caller-row details

**Location.** B-0d r5 §1, row `Pin`, `acquire`, `allocation`.

**Evidence.** The row is headed "B-3 helper uses". `LaunchHelper` is the key holder's client class. `start_public_helper` returns it to the caller (`gateb_b3_helper.py:772`). So `LaunchHelper.write_phase` (`:663-672`), which calls `acquire` and `allocation`, runs in the key-holder supervisor process. The helper process calls `Pin` and `acquire` in `_Producer.provision`. Separately, the table replaces the r4 F-R-06 row. B-3 glue also imports `Reference`, `component`, `identity` and `CLONE_INTO_CGROUP` from B-0d (`gateb_b3_glue.py:15-17`). This is not a regression, because r4 did not list those either. The F-R4-05 and F-R5-10 text itself is exact and matches the code (`upms-luks.sh:394-417`, `:1682-1684`; `gateb_b3_helper.py:18-22`, `:728-750`).

**Required repair.** Split the row into helper (`Pin`, `acquire` in provisioning) and key holder (`acquire`, `allocation` in `write_phase`). Say the table is the F-R-06 replacement, not a complete B-0d caller map.

### F-B0D6-04 · Medium · Control-cap ownership and the systemd 249 delegation step

**Location.** B-0d r5 §2 first and second bullets.

**Evidence.** The draft says to "Keep management of the control cap and the ancestor chain under the installed owner's authority." In cgroup v2, a new cgroup's interface files belong to the creator's fsuid (`cgroup_kn_set_ugid`, for any non-root creator). A control leaf that the service account creates in its delegated subtree is therefore one whose `memory.max` the service account can rewrite. The host runs systemd 249. `DelegateSubgroup=` arrived in systemd 254. With `Delegate=yes`, the unit's main process starts in the delegated root. That root must be empty of processes before `memory` can be enabled in its `cgroup.subtree_control`. The draft requires that state but names no step that produces it.

**Required repair.** Choose and bind one:
- (a) the root-owned unit creates `upms-control` as root and chowns only its `cgroup.procs` to the service account, so `memory.*` stay root-owned; or
- (b) bound the joint control and work ceiling at the unit (`MemoryMax=`), and treat the leaf cap as a readback-guarded setting under §B0.3, which trusts same-UID processes.

Bind the ordering: the main process migrates itself into `upms-control`, then memory is enabled at the delegated root and at `upms-alloc`, then readback, then intake. Name the systemd version the unit is written for.

### F-B0D6-05 · Medium · `memory.oom.group=1` on the control leaf makes the both-dead cut the only OOM outcome

**Location.** B-0d r5 §2 second bullet and the holder-loss ¶. Capacity r6 §5 line 252 (candidate value).

**Evidence.** With group OOM on the control leaf, any memory-cgroup OOM there kills the supervisor, the key holder and the helper together. Their locks drop. B-3 r6 rules 7 and 8 rely on "holder death still keeps exclusion and watches the parent". That path then never happens under OOM. The draft sees the consequence ("A group kill can lose both holder and helper"). It requires "a crash-surviving hold or an equivalent existing durable prefix" but does not identify which. It does not compare `memory.oom.group=0`, where the kernel kills one task and the existing single-death paths apply. Contract §B3.2 requirement 6 already covers a supervisor death with a populated parent. The hard case is an empty parent.

**Required repair.** Add the comparison and an owner question (with the capacity owner, since r6 sets the value). If `1` is kept, say that the durable pre-intake hold is mandatory, and name the existing durable prefix (fence and READER records) if it suffices, or say a new record and a model rebind are needed. If `0` is chosen, keep the both-dead witness for host-level kills.

### F-B0D6-06 · Medium · Project IDs are not root-only. State the guard's real scope.

**Location.** B-0d r5 §3 ¶1-2. Owner-tool r1 §2 ¶2-3 ("Refuse arrangements that let a work process escape into an uncharged domain").

**Evidence.** In the initial user namespace, an inode's owner can change its project ID and `PROJINHERIT` flag with `FS_IOC_FSSETXATTR`. `vfs_fileattr_set` asks only `inode_owner_or_capable` (`fs/ioctl.c:679`). `fileattr_set_prepare` restricts project changes only inside user namespaces (`:603-622`). `ext4_ioctl_setproject` adds no capability check (`ext4/ioctl.c:712-797`). A service-account writer can therefore move its own files to project 0 or to an unlimited project. Contract §B0.1 and §B0.3 exclude hostile same-UID action, so this is outside the fault model. The drafts word the guard as if it were enforced against escape.

**Required repair.** Say the hard quota bounds accidental overrun by writers that do not change project attributes, under §B0.1 and §B0.3. Add a readback of project ID and inherit flag on every scope root at each §B5 boundary. Optionally, the residue walk can check project IDs. Note that the service account could tag its own new directories without root. Only limits need root. That may simplify provisioning for scratch trees created during an attempt.

### F-B0D6-07 · Medium · Retagging existing inodes changes ctime and can stop part-way

**Location.** Owner-tool r1 §2 ¶4 ("Verify or set project IDs for existing inodes"). B-0d r5 §3 ¶1 ("Tag and reconcile existing descendants under exclusion").

**Evidence.** `ext4_ioctl_setproject` calls `inode_set_ctime_current` and `__dquot_transfer` (`ext4/ioctl.c:771-786`). The transfer checks the destination's limits and can fail with `EDQUOT`. Recorded identities in this code base include `st_ctime_ns`: `gateb_nonce.py:23`, `gateb_ledger.py:123`, `gateb_first_write.py:35`, `gateb_lock.py:51`, `gateb_b3_glue.py:57`, `gateb_entry.py:177`. Retagging an adopted generation would change those identities and hold later checks. That fails closed, but the draft presents it as a working adoption route. Tagging into a project whose limit is already set can also stop part-way.

**Required repair.** Allow "set" only before any identity is recorded on the generation (fresh setup, new scratch generation). Make it "verify only" on adopted generations, and hold on a mismatch. Order: tag first, then set limits from measured usage plus allowance. Treat a part-tagged tree as a hold. If the live PostgreSQL tree is ever tagged, do it before any stopped-source identity is recorded.

### F-B0D6-08 · Medium · The EXDEV rule is narrower than the drafts assume

**Location.** Owner-tool r1 §2 ¶3 ("Group paths that require atomic link, rename or exchange"). B-0d r5 §3 ¶2. Capacity r6 §4 line 232 (candidate).

**Evidence.** ext4 returns `EXDEV` for link, rename and exchange only when the **destination parent** has `PROJINHERIT` and its project ID differs from the moved inode's (`ext4/namei.c:3507-3510`, `:3824-3827`, `:4068-4074`). Two tree roots with different project IDs can be exchanged under a parent without the inherit flag. Each keeps its own project, and later files inherit from their own tree. Forced grouping of live, stage and retained trees into one project costs the independent budgets that r6 lists separately (in-place target, corrected stage, forensic guard).

**Required repair.** State the exact kernel rule. Prefer per-tree project roots under non-inheriting exchange parents for the live, stage and retained-original exchange. Keep a shared project only for renames inside one tree (ObjectStore staging to publication, sealer partial to final in one directory). Account for the parent's own namespace charges in the root-namespace line. Send the text note to the capacity owner.

### F-B0D6-09 · Medium · The setup lock precondition is over-specified and touches an r4-bound file

**Location.** Owner-tool r1 §3 ¶2 and §4 rows `setup` and `provision-b0d`. §6 change map. B-0d r5 §5.

**Evidence.** The L0 Kit r1 review, item (c), found durable residue: `/var/lib/upms-luks`, `/etc/upms-luks`, serials, journal, owner state and manifest. The lock directory and inode that the legacy O acquisition creates (`gateb_lock.py:107-114`) live under `/run`, which is tmpfs, so they do not survive a reboot. They are also the namespace every later actor uses. Owner-tool r1 requires "an existing, trusted, separately provisioned lifecycle namespace" and a "non-creating exclusive acquisition". The only creator today is actor O in `gateb_lock.acquire`. Since `/run` is cleared at every boot, a per-boot provisioner would be needed. No such provisioner is named. A non-creating O mode would change `gateb_lock.py`, an r4-bound file shared with the host and supervisor. Neither r1 §6 nor B-0d r5 §5 lists it. Also, the `provision-b0d` row says the installed tool "refuses before … creating a lock namespace". Today the tool takes the legacy acquisition first and refuses at `upms-luks.sh:411-412`. That is a code change, while the §6 change map calls the row "text" only.

**Required repair.** Preferred: drop the provisioned-lock precondition. Keep the pure preflight before the first durable write, and recheck under the existing acquisition before the first durable write. Treat the `/run` lock as permitted non-durable residue. Otherwise, name the per-boot provisioner and add `gateb_lock.py` to the expected binding changes, with caller review. Move the `provision-b0d` early refusal into the change map as a code change.

### F-B0D6-10 · Medium · The privileged observer was not compared with unprivileged readings

**Location.** B-0d r5 §3 ¶3 and owner question 2. Owner-tool r1 §2 ¶5. Findings variant table row 2.

**Evidence.** `Q_GETQUOTA` and `Q_XGETQUOTA` for `PRJQUOTA` need `CAP_SYS_ADMIN` (`quota.c:40-48`). The author's claim is correct. But `Q_GETINFO`, `Q_XGETQSTAT` and `Q_XGETQSTATV` need no privilege (`quota.c:32-38`) and report project accounting and enforcement state. `quotactl_fd` exists in 6.8 (`quota.c:973`). A `statfs` on a project-inherit directory reports `min_not_zero(soft, hard)` as `f_blocks` and `f_files`, with live headroom, whenever limits are enabled and below physical size. Only three cases need the privileged read: telling a hard limit from a soft one, a missing limit, and a limit at or above physical size. The findings file compares only "direct unprivileged `Q_GETQUOTA`" with "root observer".

**Required repair.** Add the variant to the owner question. Option (i): the owner tool reads limits with privilege under exclusion at setup and open, with soft limits set to zero. At each recheck the supervisor reads enforcement through `Q_XGETQSTATV` and project headroom through `statfs` on each scope root. It requires `f_blocks` and `f_files` to equal the bound limits as a tripwire. Option (ii): keep the root observer but restrict it to project `Q_GETQUOTA`/`Q_XGETQUOTA` reads on the bound mount. Either way, keep "no exclusive O under shared S". The owner chooses.

### F-B0D6-11 · Low · Limits are fixed for the whole attempt

**Location.** Owner-tool r1 §2 ¶3 ("For a shared project bind the measured resident charge, active-writer bound and failure tail"). Capacity r6 §4 line 232 ("for that phase").

**Evidence.** Only the owner tool sets limits, and only under exclusive lifecycle. The supervisor holds shared lifecycle for the whole attempt. So limits cannot change between phases of one attempt.

**Required repair.** State that each project limit is set once per generation, before the attempt, to its largest value across phases. Narrower limits for individual phases are enforced in code. The r6 sums already fit this.

### F-B0D6-12 · Low · Name the quota-setting tool

**Location.** Owner-tool r1 §1 ¶1 and §2 ¶1.

**Evidence.** The host has `chattr` and `lsattr` from e2fsprogs 1.46.5. It has no `setquota`, `quotaon` or `repquota` (the `quota` package is not installed). The kernel preconditions the draft binds are correct. `prjquota` refuses without the `project` feature (`super.c:2615-2620`). Project IDs need inodes larger than 128 bytes (`ext4/ioctl.c:730`), which `-I 256` gives. The `quota` feature enables usage tracking at mount, and `prjquota` adds limit enforcement (`super.c:7079-7090`). The defaults in `/etc/mke2fs.conf` (SHA-256 `def9e1d4…`, which matches the draft) agree with the explicit `-b 4096 -I 256 -i 16384`. The default journal for these sizes is 64 MiB, so `-J size=64` matches too.

**Required repair.** Name how limits are set and read back: direct `quotactl` through the pinned loader, or a newly installed package with a pinned digest added to the formatter manifest.

## Answers to the review questions

1. **SC-B0D5-01.** The kernel behaviour is real and the author describes it correctly. The project branch needs `PROJINHERIT` on the descriptor's inode **and** project limits enabled. It replaces (it does not take a minimum) `f_blocks`, `f_bfree`, `f_bavail`, `f_files` and `f_ffree` whenever `min_not_zero(soft, hard)` is non-zero and below physical size. It is not a serious challenge. Minimal disposition: F-B0D6-01, which binds the root descriptor, the inherit-flag check and geometry equality, and names `gateb_entry.py:471`, plus one clarifying sentence in capacity r6 §4.
2. **SC-B0D5-02.** Rejected. The helper's §B3.2 status is already settled as part of the supervisor, outside `upms-alloc`, inside the census (E24 decision item 2, B-3 r5 rule 8, F-R5-05 closed). Minimal disposition: F-B0D6-02.
3. **Brief coverage.** Both drafts cover every brief item. That includes the conditional status and the drop-outs for Q2/Q3 no, the control leaf, ancestor enablement, the provisioning actor, readback, holder-loss fencing, hard quotas, the exact F-R4-05 text, the F-R5-10 rows (see F-B0D6-03), the change map, retained rules, code bindings and hash impact. The owner tool covers formatter geometry, mapping, quota setup, the write-before-check and parser citations (L0 Kit r1 item (c) and the R2 N4 classes A–E are cited correctly), a subcommand table and a five-step fixture plan. Gaps: the `gateb_lock.py` and `gateb_entry.py` binding impacts (F-B0D6-01, -09), the quota tool (F-B0D6-12), and the control-cap ownership mechanism (F-B0D6-04). The subcommand table leaves out `teardown`, `restore`, `disposition` and `rekey`. I read them as unchanged. The next revision should say so.
4. **Numbers.** All consistent with capacity r6. Device blocks are 8,176 × 256 = 2,093,056, 8,192 × 256 = 2,097,152 and 4,096 × 256 = 1,048,576. Envelopes are 7,624 → 1,951,744, 7,552 → 1,933,312, 960 → 245,760 and 320 → 81,920 blocks. Inodes are 184,144, 239,680, 3,080 and 5,120. After the 64 MiB / 1,024-inode reserve, the writer maxima are 7,560/183,120, 7,488/238,656, 896/2,056 and 256/4,096. The instance margin is 307.76 − 0.0234 ≈ 307.74 MiB. The inode count 8,176 MiB / 16 KiB = 523,264 matches the reported 523,253 free inodes plus 11 reserved.
5. **Feasibility.** `Q_GETQUOTA` on projects needs `CAP_SYS_ADMIN`. Enforcement-state reads do not (F-B0D6-10). The project feature needs `-O project` (with `quota` for hidden quota inodes) and inodes larger than 128 bytes. Enforcement needs `prjquota`. All of these are realizable on this host, but no quota tool is installed (F-B0D6-12). `chattr -p/+P` works for the inode owner, not only root (F-B0D6-06). It changes ctime and can fail with `EDQUOT` (F-B0D6-07). The sibling leaf and ancestor enablement are feasible under cgroup v2 (`memory` is available at the root), but need a self-migration step on systemd 249 and a chosen cap ownership (F-B0D6-04). Group OOM excludes tasks with `oom_score_adj = -1000`, and the draft already forbids OOM-immune participants. It kills the whole leaf, which removes the B-3 survivor paths (F-B0D6-05). Over-specified: the provisioned setup lock (F-B0D6-09), forced same-project grouping for exchange (F-B0D6-08), and possibly the always-on root observer (F-B0D6-10). Unrealizable as worded: owner-managed control caps inside a self-created delegated leaf (F-B0D6-04) and limits that change per phase within an attempt (F-B0D6-11).
6. **Silent changes from a lower domain.** None found. The control leaf sits inside §B3.2's "Everything else is B-0d's choice". Quotas add to §B5 without replacing `statvfs`. The added readiness checks for `status`, `authorize` and `activate` tighten r4 rule 1. They are announced through the owner-tool rebinding. The only unannounced effect on an r4-bound file is the non-creating acquisition, which would change `gateb_lock.py` (F-B0D6-09).

## Evidence and null envelope

**Examined.** Both drafts and the findings file, line by line. The brief. Capacity r6 §§4–5 and its owner questions. Contract 0.42 §§B0, B3, B5. The r4 ratification record and the r4 F-R-06 row. B-3 r5 rule 8 and the B-3 r6 rules on helper status and holder death. The E24 owner decision. The F-R5-10 origin and closure. L0 Kit r1 item (c) and R2 N4. In W code: `gateb_host.require_capacity`, the PREPARE capacity caller in `gateb_entry`, the pin construction, the `gateb_b3_helper` bootstrap and provisioning, `_attempt_group`, the owner tool's `locked`, `make_mapping`, `observe_readiness` and `main`, and the legacy lock acquisition. All 50 draft hash rows. Upstream Linux v6.8 source for statfs, quota permissions, quota enablement, project ioctls and EXDEV. Read-only host facts: OS, systemd, e2fsprogs and cryptsetup versions, cgroup controllers, `/etc/mke2fs.conf` and the quota tools present.

**Not examined.** Ubuntu's kernel patches. The mke2fs source (I relied on the prior measured sample for quota-inode creation). Any real mount, quota, statfs-on-project or cgroup behaviour on this host. Raw predecessor measurement traces. R13 r7 grammar beyond the citations. The B-3 r6 code diff. PostgreSQL behaviour under `EDQUOT`. No tests were run.

**Realized results.** I produced no new realized results or gate evidence. I reused the prior measured format geometry as reported in capacity r6 and the R5 delta check, without re-running it. The materiality basis was anything that could change pre-writer refusal, quota-guard scope, held-prefix behaviour or which owner a question goes to.

**Variants.** No data or pipeline variants. On paper I compared five design pairs: (1) privileged observer versus unprivileged enforcement-state plus project-view readings, (2) `memory.oom.group` 1 versus 0 on the control leaf, (3) same-project grouping versus non-inheriting exchange parents, (4) provisioned setup lock versus allowing non-durable `/run` residue, (5) root-owned control leaf versus a unit-level `MemoryMax`. The criterion was agreement with kernel source and preservation of the ratified authority and fail-closed behaviour. Each is offered to the owner as an option, not chosen here. No earlier lineage of mine applies.

**Tensions.** I relied on contract 0.42 §§B0, B3.2 and B5 (D3/D4, not D1/D2) for these judgments. I searched the W `workplans/active/` files for helper status, F-R5-10, F-R4-05 and the L0 owner-tool items. I found no recorded tension against those sections beyond the carried items the drafts cite: SC-CAP-02, SC-R4-1 and SC-R5-INIT, which are unchanged here.
