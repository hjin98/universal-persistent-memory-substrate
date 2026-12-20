# Claude delta check of B-0d amendment draft r6 and owner-tool amendment draft r2

**Date** 20 December 2026
**Protocol** SSDP 7.2.1 (software-design, Independent Review contract, scoped to a delta check)
**Reviewer** Claude (Anthropic, Opus 5.5), subagent of the integrating session
**Author of the subject** GPT-6.2 Sol (Codex, OpenAI)

**Independence.** This is a cross-family check. I wrote neither draft nor the author report. I did write the predecessor review that these drafts answer, in an earlier Claude session. This check is therefore not independent of that review's framing. Where I now think the review's framing was incomplete, I say so (F-B0D7-01). The integrating brief is also Claude's. Some chain inputs (capacity R5 and R6 checks, B-3 reviews) are Claude's too. I used them as cited evidence only.

R is the repository root. W is `R/.dev/wt16m`, branch `upms-increment-16c-merged`, HEAD `b5842f80ae4ce511e3047d90da83d52d2e6d178b`. D is `R/.dev/wip/i16c/b0d5`. I wrote nothing in W and ran no Git writes. I ran nothing on the host beyond read-only file reads and version queries.

## Inputs

| File | SHA-256 |
|---|---|
| `D/UPMS_Gate_B_B0d_D4_Amendment_Draft_r6_2026-12-20.md` | `57589763603f250891cc1af2a4ba568423a177f377cdf2d8a496fa785e4fb80d` |
| `D/UPMS_Gate_B_Owner_Tool_Amendment_Draft_r2_2026-12-20.md` | `69fb6e27cb084f1f7317e27c0291ff16901a31ea533fddbb6c8812feb2ac036d` |
| `D/findings-r6.md` | `c591e16cdef69d3f0a1c51ca12135346792b5a8d305e322e9c87130c10c70547` |
| `R/.dev/runs/s16cb0d6/brief.md` | `9a3de8840aea5a2c76cebcb10eb996e5e33ce9dfca4095474144dc73395295ad` |
| `D/UPMS_Gate_B_B0d_D4_Amendment_Draft_r5_2026-12-20.md` | `c0011694bd7ff23e46d68e87c49bfebedf0d83dd005cd31bbb2bfff4f76c8e4e` |
| `D/UPMS_Gate_B_Owner_Tool_Amendment_Draft_r1_2026-12-20.md` | `ad016eea9babb703504da150ac280d2fd5f44b86512efab379fbb2322349f456` |
| `D/UPMS_Gate_B_B0d_R5_and_Owner_Tool_R1_Claude_Review_2026-12-20.md` | `31c97687a5f7a05c11dbc27b98a659d8e08cbeb25fcab71ca8230231113d2100` |
| `W/workplans/active/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md` | `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b` |
| `W/src/upms/gateb_entry.py` (HEAD) | `7a15ecae6026cfcc9aec6a8290ad8b0358b1095d88a746b12728359f17fcbd52` |
| `W/ops-draft/upms-luks.sh` (HEAD) | `c6365c3c3d5a28fb69fcde271a55ceb832cafc29fc32a3fe0a2f61dc745c7692` |

**Working-tree note.** W has uncommitted edits by another session while this check ran. They touch `gateb_b3_helper.py`, `gateb_b3_capacity.py`, `gateb_b3_workload.py`, `archive.py`, `upgrade_capture.py`, `upgrade_source.py` and two tests. The working-tree `gateb_b3_helper.py` hash is `c451546e…`, not the bound `c1715130…`. I therefore checked every W row against committed bytes at HEAD. W HEAD `b5842f8` differs from the drafts' stated `7ded8ac` only in `workplans/README.md` and one new review file. No bound file changed between them.

Kernel evidence: a local text copy of upstream Linux v6.8 `fs/ext4/super.c`, `fs/ext4/ioctl.c`, `fs/ext4/namei.c`, `fs/ioctl.c` and `fs/quota/quota.c`, fetched for the predecessor review. I did not re-fetch it or check it against Git. Host: systemd 249 (249.11-0ubuntu3.23), kernel 6.8.0-149-generic.

## Verdicts and readiness

| Draft | Verdict | Readiness |
|---|---|---|
| B-0d D4 amendment draft r6 | **PASS with repairs** | §1 alone is ready for owner ratification now (see below). The whole amendment is ready after one text revision for F-B0D7-01 to -03, -05 and -06 and a mechanical recheck. It then still needs yes to capacity r6 Q2 and Q3 and the owner's answers to the three choices. |
| Owner-tool amendment draft r2 | **PASS with repairs** | Ready after one text revision for F-B0D7-02, -04 and -05 and a mechanical recheck. It then still needs yes to Q3 (and Q2 for the control handoff) and the owner's answers to its questions. |

Counts: 0 serious challenges. 0 High, 3 Medium, 3 Low. All 12 F-B0D6 findings are closed. The three owner-choice findings are presented as owner choices with both options.

**§1 separate ratification.** The §1 rows match the committed code at HEAD (`Tool.locked` and `Tool.observe_readiness` in `upms-luks.sh`; `_Producer.provision`, `LaunchHelper.write_phase` and the bootstrap in `gateb_b3_helper.py`). §1 says installed `provision-b0d` refuses. That is true today, after acquisition. The earlier refusal is a later code change in §5. No new finding touches §1. One condition: the uncommitted `gateb_b3_helper.py` edit adds a new `write_phase` caller. It does not change the B-0d calls in the rows. If it lands before ratification, rebind that row's hash and recheck the rows.

**Silent changes.** None to ratified B-0d r4 or contract 0.42. The new geometry-equality hold tightens §B5.2 without replacing its `statvfs` reading. One unannounced removal from owner-tool r1 is recorded as F-B0D7-04.

## Closure of F-B0D6 findings

| Finding | State | Where and how |
|---|---|---|
| F-B0D6-01 · High | Closed | B-0d r6 §3 ¶4 and owner-tool r2 §1 ¶4 bind the mount-root descriptor, the unprivileged `FS_IOC_FSGETXATTR` inherit-flag check and equality of `f_blocks`, `f_files` and `f_frsize` with the bound mounted geometry. Project headroom is separate. B-0d r6 §5 names `_prepare_capacity` at about line 471 and the instance mount-root pin. Owner-tool r2 §5 items 2 and 5 carry both fixture cases. The erratum sentence is in findings-r6 (see check 5). Note: current pins use `O_RDONLY|O_DIRECTORY`, so the ioctl works on them. The new mount-root pin must not be `O_PATH`. |
| F-B0D6-02 · Low | Closed | §1 cites E24 item 2 and B-3 r5 rule 8. Both are bound by hash. SC-B0D5-02 is gone. The installed E24 hold stays. |
| F-B0D6-03 · Low | Closed | §1 splits helper (`Pin`, `acquire` in `_Producer.provision`) and key holder (`acquire`, `allocation` in `write_phase`). "Its scope is the F-R-06 repair" states it is not a full caller map. |
| F-B0D6-04 · Medium | Closed as an owner choice | §2 gives (a) and (b), targets systemd 249, and binds self-migration before enabling `memory`. Owner question 1 has both options. The comparison's rationale needs a correction: F-B0D7-01. |
| F-B0D6-05 · Medium | Closed as an owner choice | §2 compares `memory.oom.group` 1 and 0. With 1 it makes the durable pre-intake hold mandatory and names the existing PREPARED fence and READER records, with the proof they must meet, else a new record and model rebind. With 0 it keeps the both-dead witness. Owner question 2 has both options and routes §5 to the capacity owner. |
| F-B0D6-06 · Medium | Closed | Both drafts scope the guard to accidental overrun under §B0.1 and §B0.3, state that inode owners can set project attributes, and add `FS_IOC_FSGETXATTR` readback at each §B5 boundary. |
| F-B0D6-07 · Medium | Closed | "Set" only before any identity is recorded, including the stopped-source identity. Verify only on adopted generations. Tag first, then limits. Part-tagged trees hold. Owner-tool r2 §4 `open` row and §5 item 4 carry it. See F-B0D7-02 for a consequence. |
| F-B0D6-08 · Medium | Closed | Both drafts state the directional rule correctly and use per-tree projects under non-inheriting exchange parents, with a shared project only inside one tree. Follow-ups: F-B0D7-02 and -03. |
| F-B0D6-09 · Medium | Closed | The provisioned-lock precondition is gone. Pure preflight, then recheck under the existing acquisition, before the first durable write. The `/run` lock is permitted non-durable residue. The early `provision-b0d` refusal is a code change in both change maps. `gateb_lock.py` is unchanged. |
| F-B0D6-10 · Medium | Closed as an owner choice | Both drafts give (i) and (ii) with "no exclusive O under shared S". Option (i) is stated correctly (see check 4). |
| F-B0D6-11 · Low | Closed | Limits are set once per generation at the maximum across phases. Narrower phase budgets are in code. |
| F-B0D6-12 · Low | Closed | Owner-tool r2 §2 proposes the in-tree `upms-project-quota` program (`FS_IOC_FSSETXATTR`/`FS_IOC_FSGETXATTR`, `quotactl_fd` with `Q_SETQUOTA`, `Q_GETQUOTA` and `Q_XGETQSTATV`) and its provenance bindings. It assumes no quota package. |

The review's question-3 gap (subcommands `teardown`, `restore`, `disposition`, `rekey`) is closed in owner-tool r2 §4 last ¶.

## Mechanical checks

**Hash rows.** All 33 rows in B-0d r6 §6 and all 28 rows in owner-tool r2 §6 match. D files were checked in D. W files were checked as committed bytes at HEAD, under the W root or `workplans/active/`.

**Numbers.** All match capacity r6. Envelopes 7,624, 7,552, 960 and 320 MiB give 1,951,744, 1,933,312, 245,760 and 81,920 blocks. Inodes 184,144, 239,680, 3,080 and 5,120. Each has a 64 MiB and 1,024-inode reserve. Writer maxima 7,560/183,120, 7,488/238,656, 896/2,056 and 256/4,096. Device blocks 2,093,056, 2,097,152 and 1,048,576. Instance margin `8,176 − 228.24 − 16 = 7,931.76`, `7,931.76 − 7,624 = 307.76`, about 307.74 after the quota sample. Memory caps 2,147,483,648 and 1,073,741,824 bytes, 4 GiB in total with headroom.

**Kernel facts.** All stated correctly.
- EXDEV: link checks the destination directory (`namei.c:3507`). Rename checks the new parent against the moved inode (`:3824`). Exchange checks both parents against the inode moving into each (`:4068-4074`). A non-inheriting destination never returns this EXDEV. Rename does not change the project ID.
- `FS_IOC_FSGETXATTR`: `vfs_fileattr_get` has no permission check. ext4 reports the inherit flag for directories and the project ID when the feature is on.
- statfs project branch: needs the inherit flag on the descriptor's inode and project limits enabled. It replaces totals only when `min_not_zero(soft, hard)` is strictly below the physical total. The block limit is shifted to filesystem blocks, so exact representability matters, as option (i) says.
- `Q_XGETQSTATV` needs no privilege. Project `Q_GETQUOTA` needs `CAP_SYS_ADMIN`.
- systemd 249 has no `DelegateSubgroup=`. The main process starts in the delegated root, which must be empty before `memory` is enabled in its `cgroup.subtree_control`.
- `memory.oom.group=1` kills every task in the group except those at `oom_score_adj` −1000. "Non-immune" is right.

## Check 5 · The proposed capacity r6 §4 erratum

The sentence in findings-r6 is **correct**. It fixes the ambiguity in capacity r6 §4 line 228. It is **sufficient for that line** with two small additions, so a reader cannot apply the inequality to a project-view reading or read "geometry inputs" loosely:

> Read physical `f_bavail × f_frsize` and `f_favail` from a held descriptor on the pinned allocation mount root. On that descriptor require `FS_IOC_FSGETXATTR` to show `FS_XFLAG_PROJINHERIT` clear, and require `f_blocks`, `f_files` and `f_frsize` to equal the generation's bound mounted geometry. Read each project's quota headroom separately. Apply the inequality below to the physical reading and, with its scope reserve, to each project reading.

It is **not sufficient for capacity r6 as a whole**. Line 232 still contradicts both drafts (F-B0D7-03). Line 252 sets control `memory.oom.group=1` and must follow the owner's F-B0D6-05 answer.

## Check 6 · Links

Workplan links use bare file names. They will work in `workplans/active/` if the linked drafts, the review and `findings-r6.md` move with them. Kernel and documentation links are absolute and fine. Code links do not work there (F-B0D7-05).

## New findings

### F-B0D7-01 · Medium · Owner question 1 overstates what option (a) protects

**Location.** B-0d r6 §2 option (a) and owner question 1 ("Recommend (a) to protect the 1 GiB setting at its own leaf"). Also the framing of my predecessor review, F-B0D6-04.

**Evidence.** Under both options the service account owns the delegated root directory and, with `Delegate=yes` and `User=`, its `cgroup.subtree_control`. §2 itself has the service enable `memory` there. So under (a) the service account can still disable `memory` at the delegated root (after clearing it in `upms-alloc`, which it also owns), or move out, `rmdir` and recreate `upms-control`. Either removes the root-owned `memory.max` without writing it. (a) therefore guards the leaf files against direct writes only. The leaf cap still rests on readback under §B0.3. Under (b), the unit's `MemoryMax=` sits on the delegated root's own `memory.max`, which the service account cannot write or remove. (b) gives a root-protected joint ceiling. It does not give a separate control ceiling.

**Repair.** Correct the rationale. State that both options rely on leaf readback under §B0.3. State what each protects: (a) the leaf files against accidental writes; (b) a root-protected joint bound over control and work. Offer (a)+(b) together as a third choice. Leave the recommendation to the author, with the corrected basis.

### F-B0D7-02 · Medium · Tree projects across the exchange and later attempts

**Location.** B-0d r6 §3 ¶1 and ¶3. Owner-tool r2 §2 ¶3, ¶4 and ¶5 and §4 `open` row.

**Evidence.**
1. Both drafts say "Give live, stage and retained-original trees separate projects". But capacity r6 says the stage tree "is live after exchange", and the retained original is the old live tree. A moved root keeps its project. So there are two tree projects, not three. A third project with an inheriting retained-original parent would return `EXDEV` on the move. That fails closed, but the text invites it.
2. A project's limit follows its tree, not its path. The old live project must cover that tree's whole life through retention. The stage project must cover the build and then live use after exchange. Neither draft says this.
3. Tagging is allowed only before any identity is recorded on the generation, and limits are fixed per generation. The instance generation is persistent and adopted on later opens. So a project root created after the first recorded identity has no lawful tagging or limit route. Examples: a fresh stage or forensic-guard root for a later attempt, or any root after an exchange. This fails closed, but is not stated.

**Repair.** Say the exchange uses two tree projects and the retained original keeps the old live project. Map each project's limit to its tree's maximum across all roles it holds. Then choose one and state it: (a) every instance project root is created, tagged and limited at setup, and any later attempt that needs a fresh root holds for owner disposition; or (b) narrow the pre-identity rule to the inodes being tagged, and bind an owner-tool route that, under exclusive O between attempts, tags and limits a new empty root before its identity is recorded. This is a D4 choice for the author and integrating session, not an owner question.

### F-B0D7-03 · Medium · Capacity r6 line 232 still contradicts both drafts, and no text is proposed

**Location.** Capacity r6 §4 line 232 (candidate). findings-r6 "Also route F-B0D6-08 and -11".

**Evidence.** Line 232 says to keep the live/stage exchange and retained-original move "in the same quota domain" and to set grouped limits "for that phase". Both drafts now require separate tree projects under non-inheriting parents, and limits fixed at the maximum across phases. The ratification package needs Q3 yes on capacity r6. Ratified as-is, the accepted text would contradict itself. findings-r6 routes the issue but gives no replacement text. The §4 erratum covers only line 228.

**Repair.** Give the capacity owner exact replacement text for line 232, for the same Q2/Q3 decision record. Proposed:

> ext4 returns `EXDEV` for a link, rename or exchange only when a destination parent has the project-inherit flag and a project ID different from the inode moving into it. Put the live/stage exchange and the retained-original move under non-inheriting parents, keep each tree in its own project, and charge those parents' names to the root-namespace line. Share a project only for atomic operations inside one tree, such as ObjectStore stage-to-publish and the sealer's partial-to-final link. Set each hard limit once per generation at its maximum across phases. Enforce narrower phase budgets in code, or prove serialization and immutability of the other writers.

### F-B0D7-04 · Low · An r1 safeguard was dropped without a change-map entry

**Location.** Owner-tool r2 §2 ¶5. Owner-tool r1 §2 ("Never reset counters or enlarge a limit to clear a refusal").

**Evidence.** r2 omits the sentence. Verify-only adoption and fixed limits cover enlarging a limit on an adopted generation. They do not cover a quota-usage recalculation (a counter reset) or enlarging a limit during a resumed setup.

**Repair.** Restore the sentence in §2, or record the removal and its reason in the change map.

### F-B0D7-05 · Low · Code links will not work from `workplans/active/`

**Location.** B-0d r6 §5 ¶3 (`[gateb_host.py](src/upms/gateb_host.py)`, `[gateb_entry.py](src/upms/gateb_entry.py)`). findings-r6 (`src/upms/gateb_entry.py`, `ops-draft/upms-luks.sh`).

**Evidence.** Markdown resolves relative links against the file's own folder. From `workplans/active/` these point to `workplans/active/src/...`. The repository's working form is `../../src/upms/...`, used in 59 active workplans. The brief asked for `src/upms/...`, so this came from the brief.

**Repair.** Use `../../src/upms/...` and `../../ops-draft/...`. Move the r5, r1, review and findings files with the drafts, or the bare-name links to them break.

### F-B0D7-06 · Low · The external ledger parent keeps the old reading

**Location.** B-0d r6 §5 ¶3 ("preserve the external ledger's independent parent check"). `W/src/upms/gateb_entry.py:471-479`.

**Evidence.** The ledger parent's capacity comes from the same `require_capacity` `fstatvfs` call. If its filesystem has project limits enabled and the parent inherits, ext4 substitutes the project view there too. The drafts do not say why that cannot happen.

**Repair.** Either apply the inherit-flag check to the ledger parent descriptor, or state and verify that its filesystem has no project limits enabled.

## Owner questions as they now stand

All three are asked only after yes to capacity r6 Q2 and Q3, which remain pending.

**B-0d r6**
1. **Control-cap ownership (F-B0D6-04).** (a) A root-created control leaf whose `memory.*` files stay root-owned. (b) A root-owned unit `MemoryMax=` over control and work, with a readback-guarded leaf cap. Author recommends (a). Reviewer note (F-B0D7-01): both need leaf readback. Only (b) gives a bound the service account cannot remove. (a)+(b) is also possible.
2. **Control-leaf OOM (F-B0D6-05).** `memory.oom.group=1` with a mandatory durable pre-intake hold, or `0` with the single-death paths and a host-kill both-dead witness. Author recommends `0`. The capacity owner must align capacity r6 §5 with the answer.
3. **Live quota observation (F-B0D6-10).** (i) Unprivileged tripwire: privileged limit reads only at setup and open, zero soft limits, then `Q_XGETQSTATV` and an exact project-view `statfs` match. (ii) A restricted root observer for project `Q_GETQUOTA`/`Q_XGETQUOTA` only. Author recommends (i) when every project view discriminates its limit, else (ii). Either way, no exclusive O under shared S.

**Owner-tool r2** (question 4 is the same as B-0d question 3)
1. **Formatter.** Approve 4 KiB blocks, 256-byte inodes, a 16 KiB inode ratio and a 64 MiB journal, with bound defaults. Author recommends yes, subject to exact tool and config identities and mounted quota measurements.
2. **Legacy generations.** Hold any generation needing a feature retrofit or retagging for separate disposition. Author recommends yes.
3. **Parser.** One pinned parser shared by the owner tool and the model-facing reader. Author recommends yes, with the A–E fixtures and the R13 reader checked first.

## Process note

findings-r6 discloses that the author's first tool call searched the memory registry under `~/.codex`, which the brief excluded. The author says nothing from it was used. I found nothing in the drafts that depends on it. No draft repair is needed. The integrating session may want to record it.

## Evidence and null envelope

**Examined.** Both drafts and findings-r6 line by line. Line diffs r5→r6 and r1→r2. The brief. The predecessor review. Capacity r6 §§4–5 and its owner questions. In W at HEAD: `gateb_entry._prepare_capacity`, pin opening, `gateb_host.require_capacity` and `_open_directory`, `upms-luks.sh` `Tool.locked` and `observe_readiness`, and the `gateb_b3_helper.py` provisioning, write phase and bootstrap. All 61 hash rows. The kernel lines listed under Mechanical checks. The host systemd version.

**Not examined.** Ubuntu kernel patches. systemd 249 source for the exact list of delegated files it chowns (F-B0D7-01 relies on §2's own ordering and the documented `Delegate=` behaviour). Any live cgroup, quota, mount or statfs behaviour. Contract 0.42 and r4 text beyond what the drafts cite. The content of the uncommitted W edits, beyond confirming they do not change the §1 calls. No tests were run.

**Realized results.** None produced. No gate evidence prepared. I reused capacity r6's reported format geometry without re-running it. Materiality basis: anything that could change pre-writer refusal, quota-guard scope, held-prefix behaviour, the owner's choice basis, or which owner a question goes to.

**Variants.** No data or pipeline variants. On paper I re-compared control-cap options (a), (b) and (a)+(b) against kernel cgroup ownership rules. I offered two D4 options for F-B0D7-02. Nothing was selected here.

**Tensions.** I relied on contract 0.42 §§B0, B3.2 and B5 (D3/D4), not on D1 or D2 authority. I did no new tension search beyond the predecessor review's, which found none beyond the carried SC-CAP-02, SC-R4-1 and SC-R5-INIT.
