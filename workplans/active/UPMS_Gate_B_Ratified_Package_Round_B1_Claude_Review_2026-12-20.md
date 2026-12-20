# UPMS Gate B ratified package, round B1: Claude cross-family review

**Date** 20 December 2026 · **Protocol** SSDP 7.2.1 · **Reviewer** Claude (Anthropic, Opus 5.5), review subagent of the integrating session · **Subject** commit `7223cac` (parent `7bac3ef`) on `upms-increment-16c-merged`, written by GPT-6.2 Sol (Codex)

**Independence.** Cross-family. I did not write any ratified draft or the B1 code. I rebuilt each item from the ratified text and the code, not from the implementation report. The integrating session (also Claude) recorded the ratification. So this review is independent of the author, but not of the recorder.

**Inputs verified.**
- Ratification record `workplans/active/UPMS_Owner_Ratification_Gate_B_Package_2026-12-20.md`: SHA-256 `5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51`. Matches.
- Owner-tool r4 `737f8518…`, B-0d r8 `2f904b80…`, capacity r6 `185dffbd…`, errata `findings-r8.md` `392a56ae…`, R13 sidecar r5 `03a9a8ab…`. All match the record.
- Export S (`R/.dev/wip/i16c/snap-impB1`). I compared eight changed files by SHA-256 against the commit and against W: `upms-luks.sh`, `gateb_host.py`, `gateb_policy.py`, `gateb_project_quota.py`, `gateb_storage.py`, `test_gateb_storage.py`, `gateb_quota_stub.py`, `test_gateb_owner.py`. All three copies are identical.
- W HEAD is `7223cac`. I made no writes in W or S and no Git writes.

## Verdict

**NO-PASS.** Most of the round conforms. The quota program, the kernel ABI, the shared parser, the formatter arguments and the record codec are sound. F-RA-02 is closed. But one change breaks a ratified rule. After a reboot, a policy violation at `open` no longer takes the existing incident route for the earlier boot's scratch generations (F-RB1-01, High). The parent records the incident. The candidate refuses with no record. I showed this with the same probe on both trees. The guard tests are also thin. Of 29 valid fresh single edits to new guards, 24 survived. At least 21 of these are real gaps (F-RB1-03).

SC-B1-1 is a real conflict in ratified text. It does not block this fixture round, because B1 provisions no scratch projects and holds the installed route. It blocks any quota-backed scratch writer.

## Serious Challenges

### SC-B1-1 · Sustained, narrowed and re-routed

**Disposition.** Codex is right that the ratified rules cannot all hold for the scratch writers. But the conflict is not in the D3 allocation contract 0.42, which delegates these details (§B3.2). It is also not in owner-tool r4, B-0d r8 or the capacity errata alone. Those three already describe the right shape. The physical sample is taken on a non-inheriting mount root. Writers work under separate pinned scope roots, each with its own project ("Bind each project's scope by role, directory identity, …", owner-tool r4 §2; "project-view `statfs` on each pinned inheriting scope root", B-0d r8 §3 (i); "Bind the new pin producer … and any revised R13 observer or readiness interface", B-0d r8 §5).

The conflict comes from three other ratified texts. Each fixes the direct-writer trees at the scratch generation root:
- R13 interfaces r7, recovery-copy table and T-5. `stem.verify`, `stem.staging` and `stem.diag` must sit at the "held scratch generation root". At that root, "every other name holds" except `.upms-nonce`, its temporary and `lost+found`.
- R13 sidecar r5, with owner decision D1 = (a). This adds `anchor-data`, `archive-selection` and `anchor-socket` at the `scratch:verify` root.
- B-3 r8 Rule 4. The helper "exclusively creates the anchor directory" during the attempt. The code does this at the mount-root pin (`gateb_b3_helper.py:195`).

The owner tool may not act inside an attempt: shared S excludes owner mutations, and the between-attempts route stays held after the seal. So the owner cannot tag these trees before their identity is recorded. With the mount root's inherit flag clear, they are created in project 0. Project 0 is shared and is not a disjoint per-writer limit. Yet capacity r6 line 230 and Q8 require hard project quotas on PostgreSQL trees, and the anchor WAL line (capacity r6 line 107) names "a hard quota". If the mount root inherits instead, its `statfs` becomes a quota view, and both owner-tool r4 §1 and erratum line 228 hold.

**Is there a reading that settles it at D4?** No. Per-writer scope directories under a non-inheriting mount root are the natural layout. The exchange trees on `instance` already use it (`mounts/instance/<role>`). But for scratch, that layout adds root names that R13 r7 T-5 refuses. It also moves the recovery copies away from their declared root. Both changes alter ratified R13 text. Writers could tag their own new trees: the kernel allows an inode owner in the initial user namespace to do so. But that would change the tagging actor, and owner-tool r4, B-0d r8 and capacity line 230 all give tagging to the owner tool.

**Earliest owner.** The R13 interface (B-0c R13 r7 and sidecar r5), together with B-3 r8 Rule 4 placement. Owner-tool r4 is consulted for the tag-before-limit route on fresh scratch. These are ratified D4 specification texts, so the change needs review and owner ratification. D3 0.42 does not reopen.

**Minimal fix.**
1. An R13 successor adds a fixed set of owner-provisioned scope directories at each scratch root. Examples are one each for anchor data, anchor WAL and temp (if separated), verifier, archive selection, decompress spool and diagnostics. The existing basenames move one level down, unchanged, and the declared root becomes the scope root.
2. Owner-tool `open` provisions these on each fresh scratch generation at boot. This is already lawful: "A lawful boot may provision a newly reserved scratch generation under the same checks" and "apply tag before limit there". It tags each directory before its limits and before recording any identity.
3. The R13 entry keeps the mount-root pin for the physical sample and nonce. It adds one pin per scope root, with `FS_IOC_FSGETXATTR` readback at each §B5 boundary.
4. B-3 Rule 4 creates `anchor-data`, the selection and the verifier destination under their scope pins.

No change to owner-tool r4, B-0d r8 or capacity text is needed. Until this lands, keep the B1 hold: no scratch project rows, and installed setup/open held.

## Answers to the review questions

**1. SC-B1-1.** See above.

**2. Conformance.**
- *Formatter inputs and geometry record (D-OT-1).* `format_args` passes `-b 4096 -I 256 -i 16384 -J size=64 -m 0`, the explicit block count, `-T default`, `-O none,<closed set>` and `quotatype=prjquota`. The fixture pins the binary, version and `mke2fs.conf` digest, and binds them to the setup prefix. `verify_mapping_geometry` checks the kind, sector size, offset (LUKS2 16 MiB, plain 0) and length before format. `qualify_fs` checks the feature set, block count, sizes, zero reserved blocks, a 16,384-block journal and the project quota inode. `measure_storage` takes `f_blocks`, `f_files` and `f_frsize` on the mount-root descriptor after `check_mount` has shown the inherit flag clear. It requires `f_files` to equal the superblock inode count. The record is written, synced and read back before `phase = ready`. Gap: the closed feature set drops `64bit` from the sampled baseline profile (F-RB1-02).
- *Project-quota program (Python, in process).* For roots other than stage, the code tags before setting limits (`apply`, fresh path). Soft limits are written as zero (`valid = QIF_LIMITS`, soft fields zero). Stage reads zero limits and zero usage, sets the stage limits, reads them back with zero usage, then tags. It then checks the exact root charge (`st_blocks × 512`, one inode). On adopted generations, `apply(fresh=False)` only verifies: tag, descendants, limits and usage. There is no `Q_SETQUOTA` on that path. A part-tagged root or a non-zero prior limit on a fresh path holds, with no repair. Nothing resets counters or raises a limit. The initial limits match capacity r6 §4: live 1,024 + 1,024 + 768 = 2,816 MiB and 80,000 + 2,048 + 10,000 = 92,048 inodes. Stage is 1,536 MiB and 90,000 inodes. Custody is 768 + 768 + 520 + 128 = 2,184 MiB and 1,056 inodes. Custody groups independent writers under one project. Codex already lists this as open. The erratum requires owner approval or narrower code limits for it before launch.
- *Pre-write order.* `locked()` runs `preflight_boot()` before acquisition. `run_locked` repeats it under O before the store, the directories or any publication. There are further rechecks before key creation, `luksFormat`, mapping, `mke2fs` and each instance tag. A fresh refusal leaves only the `/run` lock. `test_locked_policy_recheck_leaves_only_runtime_lock` and W23a show this. The incident split is wrong for one ratified case (F-RB1-01).
- *Shared parser (D-OT-3).* The owner loads a pinned copy of `gateb_policy.py` by SHA-256. The host imports the same module and adds the local `dumpable` and `core_limit` checks. The owner keeps its own core-limit guard in `main()`. The L0 kit parity cases now agree on both entries. The changed verdicts adopt the shipped host predicates, as owner-tool r4 §3 asks.
- *F-RA-02.* The witness now passes `provision-b0d --owner-user fixture-owner`. Codex's D01 mutant (last-argument check) is killed. Closed.
- *`mounted_geometry`.* `bind_storage` fills `CurrentGeneration.mounted_geometry` and `storage_root_inode` from the record. `test_publication_reaches_model_current_generation_and_chain` shows the owner's values reaching `ChainObservation`. No test runs PREPARE on owner-produced geometry. The PREPARE-pass tests in `test_gateb_integration` still inject a fixed geometry (F-RB1-05).

**3. Kernel ABI.** I fetched `include/uapi/linux/{fs,quota,dqblk_xfs}.h` at tag v6.8 and compiled a probe against them. The host headers are 5.15, so I did not use them.

| Fact | v6.8 UAPI | Code |
|---|---|---|
| `FS_IOC_FSGETXATTR` / `FSSETXATTR` | `0x801C581F` / `0x401C5820` | same |
| `struct fsxattr` | 28 bytes, `fsx_projid` at 12 | `=IIIII8s`, 28 bytes |
| `FS_XFLAG_PROJINHERIT` | `0x200` | same |
| `Q_GETQUOTA` / `Q_SETQUOTA` / `Q_XGETQSTATV` | `0x800007` / `0x800008` / `0x5808` | same |
| `QCMD(cmd, PRJQUOTA)` | `cmd << 8 \| 2` | same |
| `quotactl_fd` x86-64 | 443 | same |
| `if_dqblk` | 72 bytes, `dqb_curspace` at 16, `dqb_valid` at 64 | ctypes 72, same offsets |
| `QIF_LIMITS` / `QIF_LIMITS\|QIF_USAGE` | `0x5` / `0xF` | `LIMITS` / `READBACK` |
| `fs_quota_statv` | 160 bytes, `qs_flags` at 2, `qs_pquota` at 56 | ctypes 160, 2, 56 |
| `FS_QUOTA_PDQ_ACCT\|PDQ_ENFD` | `0x10\|0x20` | `0x30` |
| Block limit unit | `QIF_DQBLKSIZE` 1,024 bytes; `curspace` in bytes | KiB (`blocks_4k × 4`); usage compared in bytes |

All correct. One branch cannot work on a real kernel. The "." symlink alias opens with `O_PATH`, and `ioctl` on an `O_PATH` descriptor fails with `EBADF` (F-RB1-06). It fails closed.

**4. B-3 initializer rerun.** In `run.jsonl`, item 141 ran `tests.test_gateb_b3_glue tests.test_gateb_b3_capacity` and exited 1. The log `b1-b3.log` ends in `Held: b3_initializer_shell_unproved`. Item 145 then showed `/usr/bin` and `/usr/bin/dash` owned by `nobody:nogroup`, which is UID remapping. Item 151/157 ran the identical command to `final-b3.log` and passed (101 tests). No B-3 source, test or fingerprint file changed between the runs. The intervening edits touched only `upms-luks.sh`, `test_gateb_owner.py` and `test_gateb_l0_kit.py`. The commit does not touch `gateb_b3_*`, `test_gateb_b3_*` or `gateb_b3_initializer_fingerprints.json`. `final-b3.log` has no `initializer_shell_unproved`. So no product or test check was weakened or bypassed. Limit: `run.jsonl` does not record the sandbox mode or the approval. I infer from the pass that the rerun ran without UID remapping (F-RB1-07).

**5. Mutants.** 31 fresh single edits: 30 numbered, plus one replacement (M27b) for an invalid edit (M27). 29 are valid. 5 were killed and 24 survived. See the table and F-RB1-03.

**6. Binding changes.** See the section below.

## Findings

**F-RB1-01 · High · `ops-draft/upms-luks.sh:981-1010` (`preflight_boot`, `check_exposure`).**
*Evidence.* I set up the fixture, simulated a reboot, set `core_pattern` to `|handler` and ran `open`. I used the same probe on the parent tree and on S.
- Parent `7bac3ef`: refuses with "core pattern" and records the incident. `policy_sample` lists `[scratch:verify 1, scratch:decompress 1, scratch:diag 1]`, and `policy_guard` is true.
- Candidate: refuses with the same reason, but `policy_sample` and `policy_guard` are absent.

The cause is the new exposure test. It counts a prefix as exposed only if `ready` exists or a scratch item from this boot has a mount intent. The model's eligibility rule, `_policy_affected`, also counts every current scratch generation of any boot and any opening with intent. The old `policy()` used that rule. After a reboot, `ready` is gone and the old scratch is still current. So the unlocked preflight refuses before the incident route can run.
*Rule.* Owner-tool r4 §3: "Preserve existing incident accounting for already exposed generations."
*Consequence.* Generations the model treats as policy-uncertain are later retired as ordinary restart retirements, with no incident or guard. No test covers this case. My mutants M01 and M02, which alter the predicate, both survive.
*Fix.* Make the preflight exposure test match `_policy_affected` on the prior state: any `current` scratch item, or an `opening` item with intent, plus `ready`. Under the lock, decide with `model._policy_affected(self.snapshot(physical=False))`, as before. Add the probe as a witness: setup, reboot, violation, `open`, then check that the incident is recorded.

**F-RB1-02 · Medium · `src/upms/gateb_storage.py:12-14`, `:29-34`.**
*Evidence.* The closed set is `dir_index … sparse_super`, with no `64bit`. `-O none,` and `-T default` replace the profile's ext4 features. The host's sampled `mke2fs.conf` has digest `def9e1d4…`. That is the one owner-tool r4 §1 names, and its ext4 features include `64bit`. The r5 sample geometry used that profile plus `quota,project` (capacity r6 line 217).
*Rule.* Owner-tool r4 §1: "Use the r5 review geometry as the proposed baseline … Keep `metadata_csum` and add `quota,project` to the closed feature set." D-OT-1: "the remaining defaults bound". A default was changed, not bound, and no reason is given.
*Consequence.* The group descriptor size and reserved GDT layout differ from the measured baseline, so the 307.74 MiB margin no longer comes from the same format. The geometry is re-read at install, so this is not unsafe. But it departs from the ratified baseline without review.
*Fix.* Add `64bit` to `FEATURES` and the fixture feature line. Or record the deviation with its reason and a fresh sample, and have it reviewed.

**F-RB1-03 · Medium · tests for new guards (`tests/test_gateb_storage.py`, owner fixture).**
*Evidence.* 24 of 29 valid fresh single edits survive. Two are ABI-seam survivors (M19, M20), and one is redundant (M25). The other 21 are real gaps:
- superblock fields: reserved blocks (M03), project quota inode (M04), inode size (M05), duplicate header fields (M06);
- mounted against formatted inode count (M07);
- presence of storage evidence matching `fresh` (M08);
- duplicate mapping fields (M09);
- formatter version (M10), canonical manifest bytes (M11) and in-process formatter change (M12);
- descendant device (M15) and changed link count (M16);
- the usage bits in `READBACK` (M18);
- the upper bound on mounted `f_blocks` (M21) and on project `used_bytes` (M22);
- the record's generation count (M23). Without it, the model reader accepts extra rows, because `zip` truncates;
- missing final newline in `core_pattern` (M26);
- unresolved publication on the incident route (M27b);
- the tag check on the non-fresh readiness path (M29);
- the exposure predicate (M01, M02).

*Rule.* The brief says "every guard you add or change gets a test that fails when it is removed". The report says the 63-edit catalog covers every guard. It covers a different subset.
*Fix.* Add one negative fixture per row. Most are one fixture switch in the query shim or one record field.

**F-RB1-04 · Low · `run.jsonl` and `findings.md` status lines.** `findings.md` says "The candidate is uncommitted" and "The worktree remains at the original Git HEAD". Both were true for Codex's run. Since the integrator's commit `7223cac`, they are stale. Note this in the binding record.

**F-RB1-05 · Low · `tests/test_gateb_integration.py:127`, `:176-179`.** The PREPARE-pass witnesses inject `MountedGeometry(100000, 20000, 4096)` through a patched `_observe_chain`. They do not use the owner-produced record. The producer-to-`ChainObservation` path is tested separately. No test joins producer, reader and PREPARE. Add one fixture that runs PREPARE with the record's geometry and matching simulated `fstatvfs` counters.

**F-RB1-06 · Low · `src/upms/gateb_project_quota.py:137-138`.** The "." symlink branch opens with `O_PATH`. On Linux, `ioctl` on an `O_PATH` descriptor fails with `EBADF`, so on a real kernel this branch raises and holds. The quota stub instead returns the inherited tag, so the fixture shows a behavior the kernel will not give. Either remove the branch, so any symlink holds, or mark it for the kernel-backed fixture.

**F-RB1-07 · Low (inspectability) · `R/.dev/runs/s16cimpB1/run.jsonl`.** The B-3 rerun's approval and sandbox mode are not in the log. Only the identical command and the pass show it. Record escalated or approved reruns in the findings with the command item ID.

**F-RB1-08 · Info · `ops-draft/upms-luks.sh` `measure_storage`; `src/upms/gateb_host.py` `_observe_chain`.** `root_inode` is the ext4 root inode, which is always 2. The new root-inode check therefore adds no identity on a real filesystem. The filesystem UUID carries the identity. This is harmless.

Carried from Codex (agreed): custody's aggregate project; installed formatter, dependency and kernel quota qualification; the kernel-backed later-root witness; B2 items.

## Mutants

Method: a fresh copy of S per edit, in a uniquely named temporary folder that was deleted afterwards. For an edit to a module the owner tool pins, I refreshed only that pin digest in the copy. The oracle is `tests.test_gateb_storage` (30 tests; baseline on S: OK, 45.8 s). Where marked, two owner policy tests or `tests.test_gateb_l0_kit` were added. Two controls (Codex O13 and O14) were killed through the same harness, so the harness reaches the owner code.

| ID | File | Edit | Result |
|---|---|---|---|
| M01 | owner | exposure: drop `item["boot"] == self.boot` | SURVIVED |
| M02 | owner | exposure: drop `self.ready.exists() or` | SURVIVED |
| M03 | owner | `Reserved block count == "0"` → true | SURVIVED |
| M04 | owner | `Project quota inode > 0` → true | SURVIVED |
| M05 | owner | `Inode size == 256` → true | SURVIVED |
| M06 | owner | `len(matches) == 1` → `>= 1` | SURVIVED |
| M07 | owner | drop mounted/formatted inode equality | SURVIVED |
| M08 | owner | `fresh == (saved is None)` → true | SURVIVED |
| M09 | owner | drop duplicate mapping-field hold | SURVIVED |
| M10 | owner | formatter version check → true | SURVIVED |
| M11 | owner | canonical manifest bytes check → true | SURVIVED |
| M12 | owner | drop in-process formatter-change check | SURVIVED |
| M13 | quota | usage bound `× 1024` → `× 4096` | KILLED |
| M14 | quota | drop `check_mount()` in `apply` | KILLED |
| M15 | quota | drop descendant `st_dev` check | SURVIVED |
| M16 | quota | link-count change → never | SURVIVED |
| M17 | quota | `PROJECT_ACTIVE` `0x30` → `0x10` | KILLED |
| M18 | quota | `READBACK` `0xf` → `0x5` | SURVIVED |
| M19 | quota | quota type `PRJQUOTA` → 0 | SURVIVED (ABI seam) |
| M20 | quota | wrong `FSSETXATTR` number | SURVIVED (ABI seam) |
| M21 | storage | drop `f_blocks` upper bound | SURVIVED |
| M22 | storage | drop `used_bytes` upper bound | SURVIVED |
| M23 | storage | drop generation-count check | SURVIVED |
| M24 | storage | `-m 0` → `-m 5` | KILLED |
| M25 | host | `bind_storage` ready guard → true | SURVIVED (redundant: callers already gate) |
| M26 | policy | drop `core_pattern` newline check | SURVIVED |
| M27 | owner | delete incident-route publication `require` | INVALID (empty block) |
| M27b | owner | same `require` → true | SURVIVED |
| M28 | quota | root charge inode count → any | KILLED |
| M29 | owner | non-fresh `check_tag` → pass | SURVIVED |

The two ABI-seam survivors are expected. The quota double imports the same constants, so only the static header check guards them, and I repeated that check. Codex's 63-edit catalog is a separate set. I did not replay it.

## Binding changes

The old rows are the 20 December ratified rows. The middle column is round A, as bound by the round A reports. I recomputed every hash from the commits.

| Path | Ratified row | Round A (`7bac3ef`) | B1 (`7223cac`) |
|---|---|---|---|
| `ops-draft/upms-luks.sh` (owner-tool r4 §6, B-0d r8 §6) | `c6365c3c…` | `7697bcc6…` | `cdf03138fef109ca196acf78da3668a58dd3736fda5ea542f962cfb4de31e7cf` |
| `src/upms/gateb_host.py` (owner-tool r4 §6, B-0d r8 §6) | `df22e205…` | `95da24d8…` | `607599a99a70c5f5ae898c7e90bbf491ae1237265abf0185d16de88a8190b542` |
| `tests/test_gateb_l0_kit.py` (L0 owner binding note manifest) | `da536d48…` | `da536d48…` | `790a3b8ad9d97a923457efe49c4e4ae823b2d73dc7eb534256f3674db5e6d592` |

New, not yet bound: `src/upms/gateb_policy.py` `42137528…`, `src/upms/gateb_storage.py` `c6607ff5…`, `src/upms/gateb_project_quota.py` `5b0d0ecb…`, `tests/gateb_quota_stub.py` `f6728cb6…`, `tests/test_gateb_storage.py` `efafa28a…`. Changed but unbound: `tests/test_gateb_owner.py` `bc3f7cc2…` → `51c7d399…` and `workplans/README.md` `39aa5b88…` → `7cad7a28…`. `src/upms/gateb_owner_records.py` is unchanged (`f29877f4…`). These match Codex's table. The L0 owner run binds its own commit, so the `test_gateb_l0_kit.py` change does not alter L0's evidence. The L0 manifest row is superseded only at this branch head.

## Readiness

**Not ready for a binding record.** First repair F-RB1-01, with the reboot witness, and add the F-RB1-03 negatives. Then decide F-RB1-02, either by adding `64bit` or by recording a reviewed deviation. Then rerun the affected modules: `test_gateb_storage`, `test_gateb_owner`, `test_gateb_l0_kit`, `test_gateb_integration` and `test_gateb_host`. A delta check can close this. SC-B1-1 goes to the R13 and B-3 owners for a successor and owner ratification before any quota-backed scratch writer. It does not block binding the B1 fixture code, which keeps the scratch hold.

The integrating session's 21-module suite on S had not finished when I wrote this (`impB1-snap-suite.log`, no `.DONE`). I did not use it.

## Appendix

**Commands I ran.** `sha256sum` on authority files and S/W/commit copies. `git diff`, `git show` and `git archive` on W (read-only). `tests.test_gateb_storage` on a copy of S. A one-test reboot probe (`Owner` fixture: setup, reboot, `|handler`, open) on copies of `7bac3ef` and S. 31 mutant runs and 2 controls. A C probe compiled against v6.8 UAPI headers fetched from `raw.githubusercontent.com` (tag v6.8). All tests used `nice -n 19` and `PYTHONPATH=src:.`. I ran no owner tool against the host, and no `sudo`, `mkfs`, `mount`, `losetup`, `cryptsetup`, `tune2fs`, `chattr` or `setquota`.

**Probe result.**
- Parent: `policy_sample = [<id>, [[scratch:verify, 1], [scratch:decompress, 1], [scratch:diag, 1]]]`, guard true.
- Candidate: `policy_sample = None`, guard `None`.
- Both refuse with "host memory policy violated or unknown (core pattern)".

**Null envelope.** I examined the B1 diff; the four new modules; the ratified owner-tool r4, B-0d r8 §§3 and 5, the capacity r6 §4 lines and errata, R13 r7 recovery-copy and T-5 tables, R13 sidecar r4/r5 and B-3 r8 Rule 4; the R13 entry `_bind` and `_prepare_capacity`; the B-3 helper's scratch creation; Codex's run log for item 4; the ABI against v6.8 headers; and the storage module and the probe on fixtures. I did not examine:
- full `test_gateb_owner`, `test_gateb_integration`, `test_gateb_upgrade` or the 21-module suite on S;
- real kernel behavior of quotas, `statfs` substitution or ext4 format;
- `gateb_owner_records.py` beyond its unchanged hash;
- the 63-edit catalog's logs;
- installed paths.

**Materiality basis.** Owner-tool r4 §§1–6, B-0d r8 §3, the capacity errata and the brief's guard-test rule.
