# Claude mechanical recheck of B-0d amendment draft r8 and owner-tool amendment draft r4

**Date** 20 December 2026
**Protocol** SSDP 7.2.1 (software-design, Independent Review contract, scoped to a mechanical recheck)
**Reviewer** Claude (Anthropic, Opus 5.5), subagent of the integrating session
**Author of the subject** GPT-6.2 Sol (Codex, OpenAI)

**Independence.** This is a cross-family check. I wrote neither draft nor findings-r8. The recheck these drafts answer is Claude's, and so are the integrating brief and its decisions (the SC disposition and option (2) for F-B0D8-02). This recheck is therefore not independent of that framing. I checked the text against the brief, against capacity r6 and against Linux v6.8 source, not against the brief's own reasoning.

R is the repository root. W is `R/.dev/wt16m`, read as committed bytes at HEAD `b5842f80ae4ce511e3047d90da83d52d2e6d178b`. W's working tree has uncommitted edits by another run. D is `R/.dev/wip/i16c/b0d5`. I wrote only this file. I ran no Git writes and touched nothing on the host.

## Inputs

| File | SHA-256 |
|---|---|
| `D/UPMS_Gate_B_B0d_D4_Amendment_Draft_r8_2026-12-20.md` | `2f904b80c6629d5486c8891db1ed442eaebfeafbf5b34e34804f4ddaa7c265eb` |
| `D/UPMS_Gate_B_Owner_Tool_Amendment_Draft_r4_2026-12-20.md` | `737f851863eeac298e190ea3cf6efbc6f34b11e6927e58dfb2d2dea3bd96e5b5` |
| `D/findings-r8.md` | `392a56ae0498987b589c18c4fc5cf1e35bfe143bf104f89e09c0dd040549060c` |
| `R/.dev/runs/s16cb0d8/brief.md` | read; not bound by the drafts |
| `D/UPMS_Gate_B_B0d_R7_and_Owner_Tool_R3_Claude_Mechanical_Recheck_2026-12-20.md` | `519e2f9d157b0d0f4869a3d3c656e3dff3d429f046fc14841add29cd716e912c` |
| `D/UPMS_Gate_B_B0d_D4_Amendment_Draft_r7_2026-12-20.md` | `1fa94d71845fd937716001e2094019ec7361369de2338dba5ba428f3b765f250` |
| `D/UPMS_Gate_B_Owner_Tool_Amendment_Draft_r3_2026-12-20.md` | `18e6cf82819dac648dc780d6bd31a0b47675e1ce5bdedfa2d3d4d5f29ed0f61a` |
| `D/findings-r7.md` | `fbc0bfc050e184cda76effbca7e2f172b9e16f573104766c9edfe123335269f6` |
| `W/workplans/active/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md` (HEAD) | `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b` |

Kernel evidence: upstream Linux v6.8, fetched fresh from the `v6.8` tag. `fs/ext4/ioctl.c`, `fs/quota/dquot.c` and `kernel/cgroup/cgroup.c`. I did not check Ubuntu patches.

## Verdicts

| Draft | Verdict |
|---|---|
| B-0d D4 amendment draft r8 | **PASS** (one Low, F-B0D9-01, repairable in the ratification record) |
| Owner-tool amendment draft r4 | **PASS** (same Low) |
| findings-r8 capacity errata block | **Self-consistent.** One capacity-owner item, F-B0D9-02 |

Counts: 0 serious challenges. 0 High, 0 Medium, 2 Low. F-B0D9-02 is a capacity-owner item, not a draft defect. All five F-B0D8 findings and the hold-wording repairs are closed as the brief decided.

## Closure table

| Item | State | Where and how |
|---|---|---|
| SC hold wording, items 1–6 of the r7/r3 recheck | Closed | Both headers say "is held pending the kernel-backed fixture witness". B-0d r8 §3 ¶5 and owner-tool r4 §2 ¶6 drop "proposed" and hold later-root reuse "until the kernel-backed fixture witness in owner-tool §5 item 5 passes". Owner-tool §4 `open` row ties tagging to the witness. §5 item 4 drops "after disposition" and covers control flow only. §5 item 5 names the pre-tag zero reading and the post-tag own-charge reading. findings-r8 SC section and the line 232 erratum carry the same hold. No stale "D4 disposition" or "zero-usage challenge" hold remains (only change-map labels). |
| SC comparator | Closed | All three texts bind exactly one inode and the root's own `st_blocks × 512` from `fstat` on the held root descriptor, zero prior or descendant charges and zero outstanding reservations, plus ID, inherit flag and unchanged hard limits, before any identity is recorded. This matches the brief. |
| F-B0D8-01 · Medium | Closed | B-0d r8 §2 (a): after self-migration root writes `+memory` to the delegated root's `cgroup.subtree_control` before setting the leaf values. (a)+(b) refers to it. The bullet after them adds UID 0 readback of `memory.max`, `memory.oom.group` and `memory.swap.max` when exposed, holding on a non-root owner or an unproved read. Question 1's basis is corrected. §5 adds a wrong-owner fixture witness. The kernel fact is right: v6.8 `cgroup_add_file` creates interface files with `current_fsuid()` and `current_fsgid()`. |
| F-B0D8-02 · Medium | Closed as option (2) | B-0d r8 §3 ¶3–4 and owner-tool r4 §2 ¶3–6. Stage and live role limits are bound separately. Setup sets the initial live ID to the live limits. Stage limits go on the free ID at zero usage, before tagging a fresh stage root. Exchange ID limits stay fixed within an attempt, including after exchange; they change only between attempts by this route. The raise to live limits needs exclusive O, use exclusion and drain proofs, a verified exchange and bound transition, no active writer, and readback before any identity of the next attempt. It is the only upward change and holds if it would lower either limit. The retained original keeps its live limits until disposal; its ID returns to stage limits only at zero usage. The distinction from "enlarge to clear a refusal" is stated in owner-tool r4 §2 ¶7 and the erratum. The safeguard is kept for every other case, including recalculation and resumed setup. Owner-tool §2 ¶3 no longer claims the limits "enforce" the envelope; it now says "check" and states the per-tree charge: each directly writing exchange tree at its current hard limits in the physical proof. Capacity text goes to the capacity owner in the errata. |
| F-B0D8-03 · Low | Closed | B-0d r8 §3 ¶5, owner-tool r4 §2 ¶6 and §4 `open` row. The whole between-attempts route, including role changes and a later forensic-guard root, falls under r4's post-seal hold. Until separate reviewed authority binds, it refuses without changing a limit or tagging a root. |
| F-B0D8-04 · Low | Closed | Line 232 erratum restores "the owner must approve". It carries the exact comparator and the witness hold. Line 228 and the line 252 note are unchanged from r7. |
| F-B0D8-05 · Low | Closed | findings-r8 cites `ioctl.c#L712-L796` and `dquot.c#L1974-L2094`. In v6.8 line 712 opens `ext4_ioctl_setproject` and line 796 closes it. Line 1974 opens `__dquot_transfer` and line 2094 closes it. |

## Mechanical checks

**Diff r7→r8 and r3→r4.** Every change traces to the brief's decisions or to file renames (r7→r8, r3→r4, findings-r7→findings-r8). Consequential edits are announced in the change maps: option (i)'s "rule fixing limits within the attempt"; owner-tool §1's "and the bound exchange-role changes below"; generation evidence binding each exchange ID's role and limit readback; the `setup` row's fresh-stage-root readings; §5 item 4's misfit check. One wording drop is not announced: owner-tool r3 "Include measured residents" became "Include residents" and moved to the role limits. It feeds F-B0D9-01. No numbers changed. The device, envelope, block, inode, writer-maximum and memory figures are as in r7/r3 and match capacity r6.

**§1 caller rows.** B-0d r8 §1 is byte-identical to r7 §1. Owner-tool r4 §1 is byte-identical to r3 §1. The committed `gateb_b3_helper.py` still matches its bound row.

**Hash rows.** All 40 rows in B-0d r8 §6 and all 35 rows in owner-tool r4 §6 match. Each draft adds three rows (r7, r3 and the r7/r3 recheck). D rows (10 each) were checked in D. W rows (30 and 25) were checked as committed bytes at HEAD. findings-r8 binds r7, r3, the recheck, r8 and r4 with hashes that match.

**Links and anchors.** All local links resolve in D or in W at HEAD. `findings-r8.md#capacity-r6-errata`, `#files-for-publication`, B-0d r8 `#owner-questions` and capacity r6 `#4-proposed-storage-budgets-and-enforcement` exist. findings-r8 "Files for publication" lists r8, r4, itself, the r7/r3 recheck and every linked predecessor.

**Contract 0.42 and ratified B-0d r4.** No silent change. The role change needs last use proven under exclusion, as contract §B0 item 5 requires for any owner change to an allocation. r4 rule 1's post-seal hold is applied, not relaxed. §B5.2's `statvfs` availability stays the physical reading. §1 is unchanged.

**Kernel and systemd facts.** No wrong fact found. The `+memory` ownership claim and the two anchors are confirmed above. Raising or lowering a project hard limit with `Q_SETQUOTA` is ordinary quota behaviour and needs no transfer. No new systemd claim was made.

## Check 4 · Physical fit under option (2)

I used capacity r6 §4 lines. The stage role is the corrected-stage line: 1,536 MiB and 90,000 inodes. The live role is the old tree's lines: stopped live tree 1,024 / 80,000, source postmaster 1,024 / 2,048 and in-place target 768 / 10,000, so 2,816 MiB and 92,048 inodes. The other instance lines are sealer 768 / 8, copier 768 / 8, guard 1,024 / 16, archive 520 / 16, publishers 128 / 1,024 and reserve 64 / 1,024, so 3,272 MiB and 2,096 inodes. Usable instance space is 7,931.76 MiB, about 7,931.74 after the quota sample. Usable inodes are 523,253, about 523,252 after the quota sample.

**Within one attempt, through exchange: fits.** The old live tree carries live limits. The stage tree, and the same tree after exchange, carries stage limits. The hard-limit charge is `2,816 + 1,536 + 3,272 = 7,624 MiB`, exactly the §4 total. Margin is `7,931.74 − 7,624 = 307.74 MiB`. Inodes are `92,048 + 90,000 + 2,096 = 184,144`, well inside 523,252. Option (2) restores the §4 envelope for every phase §4 describes.

**Next attempt after promotion, retained original disposed: fits.** The promoted tree at live limits plus a fresh stage at stage limits is again 7,624 MiB.

**Next attempt after promotion, retained original still resident: misfit at worst case.** The promoted tree writes directly at 2,816 MiB. The retained original is a failed written target; its worst reconciled resident use is 2,816 MiB. The charge is `2,816 + 2,816 + 3,272 = 8,904 MiB`. That exceeds usable space by `8,904 − 7,931.74 = 972.26 MiB`. Without the guard tree the sum is 7,880 MiB, which fits by 51.74 MiB. It also fits if the retained original's reconciled resident use is at most `2,816 − 972.26 = 1,843.74 MiB`. Inodes fit in every case (186,192). The drafts hold this case before a writer, so it fails closed. §4 does not define this population. See F-B0D9-02.

**Role ordering.** On these lines the stage role is below the live role in both resources: 1,536 < 2,816 MiB and 90,000 < 92,048 inodes. So "the only upward change" and "hold if it would lower either limit" can both be met. The inode margin is only 2,048. If the capacity owner binds a live role without the 768 / 10,000 in-place line, live inodes are 82,048, below stage, and every promotion holds.

## New findings

### F-B0D9-01 · Low · The initial live root's limit has two definitions

**Location.** B-0d r8 §3 ¶1 ("For initial roots other than a fresh stage root, tag before setting limits from measured use plus allowance") against §3 ¶3 ("At setup, set the initial live ID to the live limits"). Owner-tool r4 §2 ¶5 against ¶4. Erratum line 232 ¶1.

**Evidence.** The initial live root is an initial root other than a fresh stage root. So ¶1 gives it measured use plus allowance. ¶3 gives it the bound live role limits. The promotion route later raises another ID to "the bound live limits", which reads as a role constant. findings-r8's errata preamble binds those from the §4 lines. The two values can differ. A setup value below the stage inodes would also make the later return-to-stage an upward change, against "the only upward change". This form predates r8 (r7 had "measured use plus allowance" beside "per-tree maximum"). It fails closed. Owner-tool r3's "measured residents" was dropped without a change-map entry.

**Repair.** One clause in each draft, or in the ratification record: the initial live root takes the bound live role limits, and its measured resident use is reconciled within them. Keep "measured use plus allowance" for the other initial roots.

### F-B0D9-02 · Low · Capacity owner · Post-promotion attempt with a retained original does not fit at worst case

**Location.** Capacity r6 §4 instance rows and its "full corrected path" paragraph. findings-r8 errata preamble and line 232 ¶4.

**Evidence.** See check 4. The next attempt that uses the promoted tree as live, with the retained original and guard still resident, charges 8,904 MiB against 7,931.74 MiB. §4 counts the old and new trees once across one exchange and has no line for that next attempt. The drafts hold the case, so this is not a draft defect. findings-r8 already says the capacity totals do not establish fit after a role change.

**Repair (capacity owner).** In the Q2/Q3 record or a successor, choose one: require lawful disposal of the retained original (and guard) before a post-promotion attempt; admit it only when the reconciled retained use fits (at most 1,843.74 MiB with the guard present); or rebind the budget. When binding the role limits, keep the live role at or above the stage role in both resources.

## Notes (no finding)

- The raise follows a completed exchange, not a refusal. A quota-triggered crash or refusal on that tree still holds under capacity r6's crash rules, which need separate authority. If wanted, the ratification record can say the raise does not release such a hold.
- Setup's fresh stage root uses the same post-tag comparator as later-root reuse but is not listed under the witness hold. Any kernel mismatch makes the equality fail, so setup holds. This fails closed.

## Check 6 · Owner questions and errata

**Owner questions.** Final, short and complete. The numbered items in findings-r8 are byte-identical to B-0d r8's three and owner-tool r4's three. Each has options and a recommendation. Live quota observation appears once, as B-0d question 3. B-0d question 1 carries the F-B0D8-01 basis. F-B0D8-02 was a D4 choice and correctly adds no owner question. F-B0D9-01 needs no owner question.

**Capacity errata block.** Self-consistent. Line 228 is unchanged from r7. Line 232's role limits, within-attempt fixing, between-attempt raise, return to stage at zero, current-limit physical charge, fresh-root route, post-seal hold and witness hold match B-0d r8 §3 and owner-tool r4 §2. The owner-approval gate is restored. The line 252 note is unchanged and matches both drafts. F-B0D9-01's live-limit wording applies to line 232 ¶1 too.

## Readiness

**(a) B-0d §1 caller rows alone: ready for owner ratification now.** §1 is byte-identical to r7 and r6. Its bound hashes still match HEAD. No finding touches §1. If the uncommitted `gateb_b3_helper.py` edit lands first, rebind that row and recheck the callers.

**(b) Whole package: ready for owner ratification, conditional.** Conditions: yes to capacity r6 Q2 and Q3; the capacity owner adopting the findings-r8 errata and resolving F-B0D9-02; the owner's answers to B-0d questions 1–3 and owner-tool questions 1–3; and F-B0D9-01 fixed by one clause in the drafts or bound in the ratification record. No further draft round is needed for the package to be ratifiable. Later-root reuse stays held for the kernel-backed fixture witness. The between-attempts route stays held after the seal for separate reviewed authority. Installed use stays held for its own authority and evidence.

## Evidence and null envelope

**Examined.** Both drafts and findings-r8 line by line. Word diffs r7→r8, r3→r4 and findings-r7→findings-r8 for the errata and owner lists. The brief. The r7/r3 recheck. Capacity r6 §4 in full. All 75 hash rows. Every local link and anchor. §1 byte comparisons. Contract 0.42 §B0 item 5 and §B5. Ratified B-0d r4 rule 1. The v6.8 kernel functions named above.

**Not examined.** Ubuntu kernel patches. systemd 249 source. Live cgroup, quota, mount or statfs behaviour. Contract 0.42 beyond the parts named. The uncommitted W edits. No tests or fixtures were run.

**Realized results.** None produced or reviewed. No gate evidence prepared. The fit arithmetic in check 4 uses capacity r6's planning lines and Claude's earlier format sample as cited inputs. Materiality basis: anything that could change pre-writer refusal, a hard storage or memory guard, the owner's choice basis, or which owner an item goes to.

**Variants.** No data or pipeline variants. No selection made. I compared three readings of the post-promotion population (retained original disposed, resident with guard, resident without guard) as arithmetic cases, not as candidates.

**Tensions.** I relied on contract 0.42 and B-0d r4 (D3/D4), not on D1 or D2 authority. No tension search was owed.
