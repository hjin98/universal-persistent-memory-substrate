# Claude mechanical recheck of B-0d amendment draft r7 and owner-tool amendment draft r3

**Date** 20 December 2026
**Protocol** SSDP 7.2.1 (software-design, Independent Review contract, scoped to a mechanical recheck)
**Reviewer** Claude (Anthropic, Opus 5.5), subagent of the integrating session
**Author of the subject** GPT-6.2 Sol (Codex, OpenAI)

**Independence.** This is a cross-family check. I wrote neither draft nor the author report. The delta check these drafts answer is Claude's, from an earlier session. The integrating brief and the D4 disposition of the author's Serious Challenge are also Claude's. This recheck is therefore not independent of that framing. I checked the disposition against kernel source rather than taking it as given.

R is the repository root. W is `R/.dev/wt16m`, read as committed bytes at HEAD `b5842f80ae4ce511e3047d90da83d52d2e6d178b`. W's working tree has uncommitted edits by another run. D is `R/.dev/wip/i16c/b0d5`. I wrote only this file. I ran no Git writes and touched nothing on the host.

## Inputs

| File | SHA-256 |
|---|---|
| `D/UPMS_Gate_B_B0d_D4_Amendment_Draft_r7_2026-12-20.md` | `1fa94d71845fd937716001e2094019ec7361369de2338dba5ba428f3b765f250` |
| `D/UPMS_Gate_B_Owner_Tool_Amendment_Draft_r3_2026-12-20.md` | `18e6cf82819dac648dc780d6bd31a0b47675e1ce5bdedfa2d3d4d5f29ed0f61a` |
| `D/findings-r7.md` | `fbc0bfc050e184cda76effbca7e2f172b9e16f573104766c9edfe123335269f6` |
| `R/.dev/runs/s16cb0d7/brief.md` | `04c632d722f56716bc49d811291c6a12435151521654c6997bce42ee1de8414c` |
| `D/UPMS_Gate_B_B0d_R6_and_Owner_Tool_R2_Claude_Delta_Check_2026-12-20.md` | `25101b08ccaa5bce6f08b40b84235e45910e10b6e7a90096635d4162ce0ac54e` |
| `D/UPMS_Gate_B_B0d_D4_Amendment_Draft_r6_2026-12-20.md` | `57589763603f250891cc1af2a4ba568423a177f377cdf2d8a496fa785e4fb80d` |
| `D/UPMS_Gate_B_Owner_Tool_Amendment_Draft_r2_2026-12-20.md` | `69fb6e27cb084f1f7317e27c0291ff16901a31ea533fddbb6c8812feb2ac036d` |
| `W/workplans/active/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md` (HEAD) | `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b` |

Kernel evidence: upstream Linux v6.8, fetched fresh from the `v6.8` tag for this check. `fs/ext4/ioctl.c` `90bd5ef0…`, `fs/quota/dquot.c` `d2f7c21a…`, `fs/ext4/xattr.c` `f968586b…`, `fs/ext4/ialloc.c` `4b3d7f83…`, `kernel/cgroup/cgroup.c` `81c9d3db…`. I did not check Ubuntu patches.

## Verdicts

| Draft | Verdict |
|---|---|
| B-0d D4 amendment draft r7 | **PASS with repairs** |
| Owner-tool amendment draft r3 | **PASS with repairs** |

Counts: 0 new serious challenges. 0 High, 2 Medium, 3 Low. All six F-B0D7 findings are closed as the brief decided. The author's Serious Challenge is correct on the kernel facts. The drafts match the integrating session's disposition in substance but still carry the old hold wording (SC check below).

## Serious Challenge disposition check

**Kernel claim. Correct.** In v6.8, `ext4_ioctl_setproject` (`ioctl.c` lines 712–796) calls `__dquot_transfer` (`dquot.c` lines 1974–2094) when the project ID changes. The transfer adds `inode_usage` inodes and `__inode_get_bytes` plus `__inode_get_rsv_space` bytes to the target project and removes them from the source. `inode_usage` starts at 1. ext4's `ext4_get_inode_usage` (`xattr.c` line 863) adds only EA-inode references. A new directory under a non-inheriting parent starts in project 0 (`ialloc.c` lines 979–983). So tagging an empty root moves one inode and the root's own allocated blocks into the A/B ID. A literal post-tag zero cannot pass.

**Wrong line anchors (F-B0D8-05).** findings-r7 cites `ioctl.c#L665-L738` and `dquot.c#L1858-L1918`. In v6.8 those ranges hold flag handling and reserved-space accounting. The functions are at the lines above.

**Drafts against the disposition.** The accepted disposition is: zero block and inode usage under the free ID before tagging; after tagging and before recording any identity, usage equal to exactly the new empty root's own charge, plus ID, inherit flag and unchanged limits. The kernel-backed witness stays a fixture-qualification gate.

- B-0d r7 §3 ¶4 and owner-tool r3 §2 ¶5 already say this. Zero before tagging. Post-tag readback of ID, flag, usage and unchanged limits before any identity. Usage reconciled to the new root alone, its inode and any charged directory blocks, with zero prior or descendant charges. This matches.
- The capacity r6 line 232 erratum in findings-r7 says "usage attributable only to the new root". That is looser than the drafts. Use the drafts' wording there.
- The hold can now be lifted to the witness. The text needs these changes. Each is mechanical:
  1. B-0d r7 header ¶ and owner-tool r3 header ¶: replace "Later-root reuse also needs D4 disposition of the zero-usage challenge" with "Later-root reuse is held pending the kernel-backed fixture witness".
  2. B-0d r7 §3 ¶4 and owner-tool r3 §2 ¶5: drop "proposed" from "The proposed post-tag check". Replace "Hold later-root reuse pending D4 disposition of the zero-usage challenge" with "Hold later-root reuse until the kernel-backed fixture witness in owner-tool §5 item 5 passes".
  3. Owner-tool r3 §4 `open` row: replace "after D4 disposition of the zero-usage challenge" with "after the kernel-backed witness".
  4. Owner-tool r3 §5 item 4: drop "After disposition of the challenge". The loop-free backend witnesses control flow only.
  5. Owner-tool r3 §5 item 5: add the pre-tag zero reading and the post-tag own-charge reading to the kernel-backed list. Today item 5 does not name it, so the gate the drafts point to does not exist in the plan.
  6. findings-r7 SC section last ¶ and the line 232 erratum's last sentence: same change as item 1.
- **Optional precision.** Bind the comparator as exactly one inode and the root's own `st_blocks × 512` from `fstat` on the held root descriptor, with zero reserved space. That is what the kernel transfers. "Directory blocks" omits an external xattr block. That omission fails closed (an extra charge holds), so it is not a defect.

If the integrating session prefers not to revise the drafts for this alone, the ratification record can bind the disposition and state the narrower hold. The two Medium findings below need text anyway, so a revision is the simpler route.

## Closure of F-B0D7 findings

| Finding | State | Where and how |
|---|---|---|
| F-B0D7-01 · Medium | Closed | B-0d r7 §2 lines 40–43 and question 1. Three options: (a), (b), (a)+(b). (a) is direct-write protection only; the service can disable `memory` in its delegated `cgroup.subtree_control` after clearing downstream enablement, or move out and recreate the leaf. (b) is a joint unit bound the service cannot write or remove. All three need §B0.3 readback. Recommends (a)+(b). See F-B0D8-01 for a kernel fact that limits (a). |
| F-B0D7-02 · Medium | Closed as decided, SC raised and disposed | B-0d r7 §3 ¶3–4. Owner-tool r3 §2 ¶4–5, §4 `setup` and `open` rows, §5 item 4. Two exchange IDs A and B at setup, both limited once at the per-tree maximum and never changed. Stage becomes live. The retained original keeps the old live ID. The fresh stage root takes the free ID after disposal of any retained original. The pre-identity rule is narrowed to the inodes being tagged. Forensic-guard and other roots follow the same route with an ID already bound for their scope. No route or no free ID holds. The literal post-tag zero was correctly raised as a Serious Challenge. See F-B0D8-02 for a consequence of the fixed A/B limits. |
| F-B0D7-03 · Medium | Closed | findings-r7 "Proposed capacity r6 errata" gives the line 228 and line 232 replacements in one block. Line 252 is noted as following the owner's OOM choice. See check 5 and F-B0D8-04. |
| F-B0D7-04 · Low | Closed | Owner-tool r3 §2 ¶6 restores "Never reset counters or enlarge a limit to clear a refusal", widened to quota-usage recalculation and resumed setup. Change-map entry present. §5 item 4 tests it. |
| F-B0D7-05 · Low | Closed | Code links use `../../src/upms/…` and `../../ops-draft/…`; all resolve in W at HEAD. Workplan links use bare names; all resolve in D or in W `workplans/active/`. Anchors to findings-r7 and capacity r6 §4 exist. findings-r7 "Files for publication" lists every linked D predecessor plus `findings.md`. |
| F-B0D7-06 · Low | Closed | B-0d r7 §3 ¶5 and §5 ¶3 require `FS_IOC_FSGETXATTR` to show `FS_XFLAG_PROJINHERIT` clear on the held ledger parent before fragment size or availability is derived. A set flag or failed read holds PREPARE. §5 ¶5 adds the refusal witness. |

Other brief items: owner-tool question 4 and B-0d question 3 are merged into B-0d question 3, and owner-tool r3 points to it. Both headers keep the held status, the Q2/Q3 conditions and the separate §1 ratification note with the helper-hash rebind condition.

## Mechanical checks

**Hash rows.** All 37 rows in B-0d r7 §6 and all 32 rows in owner-tool r3 §6 match. D rows were checked in D (7 each). W rows were checked as committed bytes at HEAD (30 and 25). findings-r7 binds r7 and r3 with the hashes above, which match.

**§1.** Byte-identical to r6 §1. The committed `gateb_b3_helper.py` still hashes to the bound `c1715130…`. The working-tree copy is `c451546e…` (uncommitted, another run). The rebind condition in both headers covers this.

**Numbers.** Unchanged from r6 and r2. All still match capacity r6. The only numeric differences between r6/r2 and r7/r3 are hash fragments. Device blocks 2,093,056, 2,097,152 and 1,048,576. Envelopes 7,624, 7,552, 960 and 320 MiB give 1,951,744, 1,933,312, 245,760 and 81,920 blocks. Inodes 184,144, 239,680, 3,080 and 5,120. Writer maxima after the 64 MiB and 1,024-inode reserve: 7,560/183,120, 7,488/238,656, 896/2,056 and 256/4,096. Instance margin 307.76 MiB, about 307.74 after the quota sample. Memory caps 2,147,483,648 and 1,073,741,824 bytes, 4 GiB planned.

**Silent changes.** None to ratified B-0d r4 or contract 0.42. §1 is unchanged. The A/B route, the ledger inherit check and the narrowed tagging rule are additive to r4. The one drop is in the proposed capacity erratum (F-B0D8-04).

## Check 5 · The proposed capacity r6 errata

**Line 228 replacement. Correct.** It carries the delta check's text exactly. It keeps every r6 sentence except "Check `f_blocks` and `f_files` as geometry inputs", which becomes geometry equality, and "Include the actual quota headroom", which becomes the separate project reading. It matches B-0d r7 §3 ¶5 and owner-tool r3 §1 ¶5.

**Line 232 replacement. Correct with three edits.** The EXDEV rule, the two-tree projects, A/B at setup with fixed per-tree maxima, the shared-project limit and the ledger guard all match both drafts. Edits:
1. Restore "the owner must approve" before "a reviewed equivalent with enforceable isolation" (F-B0D8-04).
2. Replace "usage attributable only to the new root" with the drafts' wording (SC check above).
3. Replace the last sentence with the witness hold (SC check above).

The line 252 note is right. The attempt leaf keeps `memory.oom.group=1` in both drafts.

## New findings

### F-B0D8-01 · Medium · Option (a)'s root ownership needs root to enable the controller

**Location.** B-0d r7 §2 option (a) ("Keep the control leaf's `memory.*` root-owned"), option (a)+(b) ("Bind root to set the leaf controls after controller enablement"), the bullet after them ("Then enable it at the delegated root"), and question 1's recommendation basis.

**Evidence.** In v6.8, `cgroup_add_file` (`cgroup.c` lines 4190–4219) creates each interface file with `current_fsuid()` and `current_fsgid()` of the task that enables the controller. The leaf's `memory.*` files do not exist until `memory` is enabled in the delegated root's `cgroup.subtree_control`. If the service account writes `+memory` there, the leaf's `memory.*` files are created owned by the service account. Root setting the values afterwards does not change that. Disabling and re-enabling by the service account recreates them under its UID. So option (a) gives direct-write protection only if root performs that enablement, and only until the service re-enables.

**Repair.** Under (a) and (a)+(b), bind root to write `+memory` to the delegated root's `cgroup.subtree_control` after self-migration, before it sets the leaf values. Add owner UID 0 of the leaf's `memory.max`, `memory.oom.group` and `memory.swap.max` to the §B0.3 readback. Hold on a non-root owner. Correct question 1's basis to match. (b) is unaffected: the unit's own `memory.*` files are created when systemd enables the controller in the parent.

### F-B0D8-02 · Medium · Fixed A/B per-tree maxima loosen the stage tree's hard guard

**Location.** B-0d r7 §3 ¶3. Owner-tool r3 §2 ¶3 ("Enforce the allocation envelopes through disjoint project limits … derive tighter scope limits") and ¶4. findings-r7 material finding 3.

**Evidence.** Each of A and B must be limited to the larger of its two roles. On my reading of capacity r6 §4, the old live tree carries at least the stopped live tree (1,024 MiB, 80,000 inodes) and the source postmaster increment (1,024 MiB, 2,048 inodes), and the in-place target growth (768 MiB, 10,000 inodes) if that is in the same tree. The stage line is 1,536 MiB and 90,000 inodes. So the stage tree's kernel limit is at least 2,048 MiB, and 2,816 MiB if the target growth is in the live tree. That is 512 to 1,280 MiB above its line. The instance physical margin is about 307.74 MiB. Capacity r6 line 230 relies on hard project quotas for PostgreSQL trees because code cannot bound them. With A/B fixed at the per-tree maximum, a stage PostgreSQL overrun is stopped by physical exhaustion, not by its quota. It can consume the untouched reserve and cause `ENOSPC` in co-resident writers. The sum of project limits no longer enforces the instance envelope, contrary to owner-tool §2 ¶3. The drafts do not compute the per-tree maxima or state this consequence. findings-r7 says concurrent use stays bounded by "the narrower writer and allocation proofs", but for PostgreSQL those proofs are measured qualification envelopes, not hard bounds. This fails closed only through owner-tool's "Hold when concurrent writers lack independent bounds", which the text does not connect to the stage writer.

**Repair.** The integrating D4 session chose (b), so it owns the choice. Options:
1. Keep (b). State the per-tree maxima. Count each A/B tree at its kernel limit, not its line, in the physical admission inequality whenever its writer is a direct writer. This probably shows a misfit, which then goes to the capacity owner.
2. Narrow "never changed": under exclusive O, with zero usage on the free ID, set its limit to the stage role's maximum before tagging. Raise it to the live role's maximum only under exclusive O between attempts with no active writer, before the next attempt records any identity. Keep "never enlarge a limit to clear a refusal".
3. Keep (b) as written and ask the owner to accept the wider stage guard. That weakens capacity r6's hard PostgreSQL guard, so it needs the capacity owner too.
In every case, correct owner-tool §2 ¶3 so it no longer claims the disjoint limits enforce the instance envelope.

### F-B0D8-03 · Low · The between-attempts route also sits under r4's post-seal hold

**Location.** B-0d r7 §3 ¶4. Owner-tool r3 §2 ¶5 and §4 `open` row.

**Evidence.** r4 rule 1 holds every owner action other than `status`, `authorize` and `activate` after the seal. Owner-tool r3 §4's last ¶ repeats that for `open`. B-0d attempts run after the seal. So the between-attempts route, and any later forensic-guard root, needs separate reviewed post-seal authority before installed use. The route text does not say so. This fails closed.

**Repair.** Add one sentence to the route: installed use after the seal needs the separate reviewed authority named in owner-tool §4.

### F-B0D8-04 · Low · The line 232 erratum drops owner approval

**Location.** findings-r7 line 232 replacement, ¶2.

**Evidence.** Capacity r6 says "the owner must approve a reviewed equivalent with enforceable isolation before launch". The erratum says "require a reviewed equivalent". That silently removes an owner gate from candidate capacity text.

**Repair.** Restore "the owner must approve".

### F-B0D8-05 · Low · Kernel line anchors in findings-r7 are wrong

**Location.** findings-r7 Serious Challenge section.

**Evidence.** See the SC check above.

**Repair.** Use `ioctl.c#L712-L796` and `dquot.c#L1974-L2094`.

## Owner questions

Both lists are short. Each question has options and a recommendation. There are no duplicates: live quota observation appears once, as B-0d question 3, and owner-tool r3 points to it. findings-r7 repeats the same lists. B-0d question 1's basis needs the F-B0D8-01 correction. F-B0D8-02 is a D4 choice for the integrating session, not an owner question, unless it takes option 3.

## Readiness

**(a) B-0d §1 caller rows alone: ready for owner ratification now.** §1 is byte-identical to r6 §1, which the delta check matched against committed code. The bound helper and owner-tool hashes still match HEAD. No finding touches §1. If the uncommitted `gateb_b3_helper.py` edit lands first, rebind that row and recheck the rows.

**(b) Whole package: not ready yet.** It needs one text revision (B-0d r8, owner-tool r4, findings) for the SC hold wording, F-B0D8-01 and -02 and the Lows, then a mechanical recheck. After that it is ready for ratification conditional on yes to capacity r6 Q2 and Q3, the capacity owner adopting the errata as amended above, and the owner's answers to B-0d questions 1–3 and owner-tool questions 1–3. Later-root reuse stays held for the kernel-backed fixture witness. Installed use stays held for its own authority and evidence.

## Evidence and null envelope

**Examined.** Both drafts and findings-r7 line by line. Line diffs r6→r7 and r2→r3, including numbers and §1. The brief. The delta check. Capacity r6 §4 rows and lines 228, 230, 232 and 252. All 69 hash rows. Every relative link and anchor. The committed and working-tree helper hashes. r4 rule 1. The v6.8 kernel functions named above.

**Not examined.** Ubuntu kernel patches. systemd 249 source. Live cgroup, quota, mount or statfs behaviour. Contract 0.42 text beyond what the drafts cite. The content of the uncommitted W edits. No tests were run. I did not re-verify the §1 rows against code beyond confirming the bytes and bound hashes are unchanged since the delta check did.

**Realized results.** None produced or reviewed. No gate evidence prepared. Capacity numbers are cited inputs. Materiality basis: anything that could change pre-writer refusal, a hard storage or memory guard, the owner's choice basis, or which owner a question goes to.

**Variants.** No data or pipeline variants. On paper I compared three repairs for F-B0D8-02. Nothing was selected.

**Tensions.** I relied on contract 0.42 §§B0, B3.2 and B5 and B-0d r4 (D3/D4), not on D1 or D2 authority. No new tension search.
