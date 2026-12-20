# UPMS Gate B R13 scratch scope amendment, draft r2

**Date** 20 December 2026 · **Protocol** SSDP 7.2.1 · **Author** Claude (Anthropic, Opus 5.5), drafting subagent of the integrating session · **Status** D4 interface amendment candidate. Revises r1 after GPT-6.2 Sol's NO-PASS review. For Sol's delta review, then product owner ratification. The author cannot accept this text.

**Domain.** This is D4 work on R13 and B-3 Rule 4. It does not reopen D3 contract 0.42. That contract places recovery copies "on their verified allocations" (§B3.5 item 5) and delegates layout (§B3.2).

**Shape, unchanged from r1.** Each scratch mount root keeps the inherit flag clear and project ID 0. PREPARE keeps its physical sample there. At boot `open` of a fresh scratch generation, the owner tool makes a fixed set of scope directories. It tags each one and sets its hard limits before it records any identity. Writer trees sit one level down, with their basenames unchanged. The integrator's D4 steer for r2 was followed unless stated otherwise.

## 1. Bound inputs

W is `R/.dev/wt16m` at committed HEAD `afce68bd143d553d4c81aaf4eb5453944f2dc4f5`. W has uncommitted Codex edits. Every W row binds committed bytes at HEAD. All 25 inputs of r1 §1 are carried with the hashes r1 lists. Sol confirmed they match. New or rebound inputs:

| Input | SHA-256 |
|---|---|
| `R/.dev/wip/i16c/scope/UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r1_2026-12-20.md` | `f2dbc3dc28c754ba96b22da7da898fbe0201c364ae1e1a9c48ff1dd9d4c4f829` |
| `R/.dev/wip/i16c/scope/UPMS_Gate_B_R13_Scratch_Scope_Amendment_r1_Sol_Review_2026-12-20.md` | `599fab2d61d3d21c2867a4d3476ca3352a7fbccb02c17cb3883a57c6bcf117fb` |
| `W/workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r7_2026-12-20.md` | `b4227eba70ec41b3d16be2fd0049b1acc99011ae5fa297c16db48438934121b6` |
| `W/workplans/active/UPMS_Gate_B_R13_Socket_Sidecar_Amendment_Draft_r3_2026-12-20.md` | `1bbe4b0a8dea7ce56534d85f99971e1ec58bf95624ee19b3c9da691456cb1744` |
| `W/workplans/active/UPMS_Gate_B_Staging_Manifest_r8_2026-12-20.md` | `79b83798b6e0a05f6167587d546f788de6097986026c5129b43d87776b99cbb0` |
| `W/workplans/active/UPMS_Gate_B_B0c_D2_Owner_Producers_r2_2026-12-18.md` | `8743d3a9d8165d7a42464d49b0463ace888e54c9dba635be9ed96517bc9e5e12` |
| `W/workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r7_2026-12-18.md` | `f525ff2c8a2a1cac4641d010c6523c9239e4a7f8858f17c99e14926959a6b5ae` |
| `W/workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r8_2026-12-18.md` | `b0ce99c3258d5806322e92df1b3167dc131b7e35346a72d4d717e131f955e41f` |
| `src/upms/gateb_b0d_launch.py` (HEAD) | `c9da1463aafa4b11df02fe4c841627ed73285d651f23bea518c7580f3729401d` |
| `src/upms/gateb_b0d_lock.py` (HEAD) | `5445e112e543ba93c5acf1ed7a211711dd52f41380d34781c561c16665b0ab51` |
| `src/upms/gateb_b3_glue.py` (HEAD) | `dd3a417aa000cfb27f5bfa829954e550cbfcbc05d0d80f88ce71c9e59f29a705` |
| `src/upms/gateb_host.py` (HEAD) | `607599a99a70c5f5ae898c7e90bbf491ae1237265abf0185d16de88a8190b542` |

Code hashes record current behaviour. They are not new code bindings. When implementation returns, every changed producer and caller row is rebound. That includes the B-3 helper, whose W bytes (`9134ecd8…`) differ from the ratification's rebind (`758bdf4a…`) under B-0d r8 §1.

## 2. Authority this decision would incorporate

No owner record ratifies R13 r7 as a whole. r1's claim that it was accepted-current was wrong (F-SCR1-04). Ratifying this amendment would incorporate only these clauses of R13 r7 (SHA-256 `ad6bdf57dbbea3072182400b730c82d97a3debdf7422293a7f70cd60189a08b5`), as amended here:
- line 136, Directory observation: the path-to-pin check, descriptor-session issue and continuity rules, which the scope pins use;
- lines 138–152, recovery-copy names and attempt identity;
- lines 154–165, T-5.

All other R13 r7 text stays reviewed baseline pending explicit owner authority. This decision does not ratify it.

Effective carry sources for the texts amended here:
- **B-3 Rule 4:** r5 lines 39–113, r6 lines 28–70, r7 lines 29–80, r8 lines 28–81, under the carry rules of r6 ("Carry r5 except where the rules below revise it"), r7 and r8 ("Carry r6 where this draft and r7 make no revision").
- **Sidecar:** r2 lines 20–56, carried by r3 lines 19–30, r4 lines 15–26 and r5 lines 5–16.
- **Staging manifest r8** and its 54 ratified code and test rows.

## 3. Resolved clause map

Each superseded sentence is superseded in every revision where it appears. That removes any dependence on how the carry rules resolve.

| Source | Lines | Disposition |
|---|---|---|
| R13 r7 recovery-copy table | 144–146, 149 | Kept. |
| R13 r7 recovery-copy table | 147, 148, 150 | Replaced by §4.4 rows. |
| R13 r7 | 140 (stem grammar), 152 sentences 2–3 and 5 onward (wrong-root hold, copy-owner obligations, no alternate basenames, foreign and legacy forms, B-1 temporaries) | Kept, for all allocations. |
| R13 r7 | 152 sentence 1 | Amended: "…on all §B3.5 allocations, including every scope root of each scratch allocation, and require each at its declared root. For a scratch form the declared root is its scope." |
| R13 r7 | 152 sentence 4 | Amended: "role-scoped paths" becomes "role- and scope-qualified paths". |
| R13 r7 T-5 | 154 (nonce names in all six roots), 156–160, 165 sentences 1–3 (`lost+found`, expected types) | Kept. The scratch nonce stays at the mount root. |
| R13 r7 T-5 | 161–163 | Replaced by §4.2. |
| R13 r7 T-5 | 165 last sentence | Amended: applies separately at each mount root and each scope root. |
| Sidecar r2 | 24–27 | Replaced by §4.2 rows. |
| Sidecar r2 | 31 | "at the verification root" becomes "at the `scope-sockets` root". Rest of 31–40 kept. |
| Sidecar r2 | 44 | Kept, adding "in its scope": the option (a) directories are on the verification device, in their scopes. |
| Sidecar r2 | 47 | Kept. "Another inventory root" now includes the mount root and every other scope. |
| Sidecar r2 | 49–50 | "exclusive `mkdir` at the verification root" becomes "exclusive `mkdir` at its scope root". |
| Sidecar r2 | 51–55 | Kept: existing directory holds, drain, §B3.2.4 removal, no creation or cleanup authority. |
| Sidecar r3 19–30, r4 15–26 | Option gate and limited inventory check | Kept. One explicit amendment to r4 lines 20–21: the check is "type, identity, owner, device, mode and project ID equal to its scope's ID". |
| B-3 r5 | 41–42 | "directly under its held `scratch:verify` pin" becomes "under the held `scope-sockets` pin". |
| B-3 r5 | 47 | "Recheck the scratch pin" becomes "Recheck the mount-root pin and the scope pin". |
| B-3 r5 | 57–59 | "The verifier starts from the scratch pin and uses the exact held verification destination" becomes "The verifier starts from the `scope-verifier` pin and uses the exact held verification destination in it". The cwd readback is governed by §8.1. |
| B-3 r5 | 63–64 | "through the held pin" means the held data-directory pin. Unchanged in effect. |
| B-3 r5 | 68–70 | Creation "under the same verification scratch pin" becomes "each under its scope pin (§4.2)". |
| B-3 r6–r8 Rule 4 | r8 30–35 | Kept: option (a) activation, refusal at every other root, synthetic fixture binding. |
| B-3 r6–r8 Rule 4 | r8 37–40 | "rechecks the directory identity, owner, mode and mount against the scratch pin" becomes "…against the `scope-selection` pin and the mount-root pin". |
| B-3 r6–r8 SC-R5-INIT | r8 51–52 | "exclusively creates the anchor directory" becomes "…under `scope-anchor`". "Held verifier destination" means the one under `scope-verifier`. All initializer route conditions kept. |
| B-3 r5–r8 | All other Rule 4 and SC-R5-INIT text | Kept. |
| D4 witness table r7 | W22a–c (lines 287–289) | Kept as written at allocation level. Each adds a scope assertion: staging only in `scope-spool`, verification trees only in their scopes, diagnostics only in `scope-diag`, temp and work dirs per §8. W22b's refusal of a WAL link stays unless Q1(b) is chosen. |
| Producer contracts r8 | Line 179, copy discovery | Kept. "The fixed R13 suffix and role" reads "the fixed R13 suffix, role and scope (§4.4)". |

Owner-tool r4, B-0d r8, capacity r6 and its errata keep their text. Q1 option (a) would add one capacity erratum.

## 4. The fixed scope mapping

### 4.1 One table

This table is the single mapping. One module holds it as a constant. The owner tool (through its pinned loader), the host reader, the entry, the inventory, the conflict check, the B-3 workload and helper, B-0d launch and the tests all import it. A second copy is a defect.

| Role | Scope | ID | Exact children | Child creator | Writers | Hard MiB | 4 KiB blocks | Hard inodes | Capacity r6 lines |
|---|---|---:|---|---|---|---:|---:|---:|---|
| `scratch:verify` | `scope-anchor` | 11 | `anchor-data` (option (a)) | B-3 helper | anchor `initdb`, anchor postmaster | 2,688 | 688,128 | 93,536 | 106–108 (Q1 a) |
| `scratch:verify` | `scope-verifier` | 12 | `<stem>.verify` (copy form) | verification copy owner (B-5b, not built) | verifier `initdb`, verifier postmaster | 2,944 | 753,664 | 96,096 | 109–111, 115 (Q2) |
| `scratch:verify` | `scope-selection` | 13 | `archive-selection` (option (a)) | B-3 helper | key holder | 1,216 | 311,296 | 16,000 | 117 |
| `scratch:verify` | `scope-sockets` | 14 | `source-socket`, `verify-socket`, `anchor-socket` (option (a)) | B-3 helper | helper (`pg_hba.conf`), three postmasters (socket and lock) | 60 | 15,360 | 1,000 | 114, part (Q4) |
| `scratch:verify` | `scope-tmp` | 15 | none; must be empty at every inventory and last-use check | owner tool only | any child temp consumer (none expected) | 4 | 1,024 | 24 | 114, part (Q4) |
| `scratch:decompress` | `scope-spool` | 21 | `<stem>.staging` (copy form) | supervisor image reader (B-5b, not built) | image reader and its registration | 896 | 229,376 | 2,056 | 119–120 |
| `scratch:diag` | `scope-diag` | 31 | `<stem>.diag` (copy form, regular file) | supervisor diagnostic copy owner | supervisor output and diagnostic publishers | 256 | 65,536 | 4,096 | 123–125 |

Under Q1 (b), `scope-anchor` becomes 2,304 MiB / 589,824 blocks / 93,024 inodes, and a new `scope-anchor-wal` (ID 16) holds 384 MiB / 98,304 blocks / 512 inodes. Under Q2 = no, `scope-verifier` becomes 2,816 MiB / 720,896 blocks / 95,072 inodes. Lines 112, 113 and the reserves (116, 121, 126) belong to no scope. The physical proof at the mount root still charges every line.

Every scope directory: type directory; owner and group the service account; mode exactly 0700; its ID with `FS_XFLAG_PROJINHERIT` set; the hard limits above; both soft limits zero. Scratch limits never change during a generation. Scratch has no exchange, no A/B IDs and no between-attempts route. Each fresh filesystem uses only never-used IDs, so the held later-root reuse route does not arise.

**Arithmetic.** Sol checked r1's sums. Verify: 2,688 + 2,944 + 1,216 + 60 + 4 = 6,912 MiB and 93,536 + 96,096 + 16,000 + 1,000 + 24 = 206,656 inodes, as in r1. Adding lines 112–113 and the reserve gives 7,552 MiB and 239,680 inodes. Decompress and diag are as in r1. These are planning sums, not fit results.

### 4.2 Names at each root (T-5 successor)

| Root | Exact non-copy names |
|---|---|
| `scratch:verify` mount root | `.upms-nonce`, `.upms-nonce.tmp`, empty `lost+found`, `scope-anchor`, `scope-verifier`, `scope-selection`, `scope-sockets`, `scope-tmp` |
| `scratch:decompress` mount root | `.upms-nonce`, `.upms-nonce.tmp`, empty `lost+found`, `scope-spool` |
| `scratch:diag` mount root | `.upms-nonce`, `.upms-nonce.tmp`, empty `lost+found`, `scope-diag` |
| `scope-anchor` | `anchor-data`, **active only while `_OPTION_A_OWNER_DECISION_SHA256` binds the owner record choosing option (a)** |
| `scope-selection` | `archive-selection`, **same option (a) gate** |
| `scope-sockets` | `source-socket`, `verify-socket`; `anchor-socket` **under the same option (a) gate** |
| `scope-verifier`, `scope-spool`, `scope-diag` | none; copy forms only |
| `scope-tmp` | none; any entry holds |

Every scope must be present with its recorded identity whenever readiness is current. A missing scope holds. At each root every other name holds unless the copy grammar for that root matches.

### 4.3 The mount root

Inherit flag clear and ID 0. The only permitted project-0 writer is the supervisor nonce publisher: 32 bytes, one temporary, rename within the root. The scope names fit in the root directory's existing format-time block. The owner checks that the root's `st_blocks` does not change when it creates the scopes. If it grows, the growth is charged once in the physical proof. Each scope's own inode and blocks are charged once, to its own project, inside its line.

### 4.4 Recovery-copy rows (replace R13 r7 lines 147, 148, 150)

| Verified root | Exact basename | Model input |
|---|---|---|
| `scope-spool` on the held `scratch:decompress` generation | stem + `.staging` | `Scratch.capture_staging` attempt |
| `scope-verifier` on the held `scratch:verify` generation | stem + `.verify` (directory) | Verification copy-owner obligation |
| `scope-diag` on the held `scratch:diag` generation | stem + `.diag` (regular file) | Diagnostic copy-owner obligation |

## 5. Owner tool: creation, persistence order and replay

### 5.1 Fresh scratch generation

This applies to every fresh scratch generation formatted by the shared `open_all` path, whether reached from `setup` or `open`. It runs in one owner process under exclusive O and the existing scratch use exclusion. The order is:

1. Existing steps: opening intent with boot, intended generation number and filesystem UUID; mapping; format; `mount_intent`; mount; `lost+found` check; mount-root owner and mode.
2. For each scope in table order:
   - `mkdir` it exclusively at the held mount-root descriptor, mode 0700;
   - `fchown` it to the service account;
   - read the ID's usage and limits as zero, and the directory as ID 0, flag clear and empty;
   - recheck host policy, then tag it (`FS_IOC_FSSETXATTR`) and read the tag back;
   - recheck host policy, then set its limits (`Q_SETQUOTA`) and read them back (`Q_GETQUOTA`);
   - require usage of exactly one inode and its own `st_blocks × 512` bytes, from `fstat` on the held descriptor.
3. Write the scope rows into the owner's private state for this generation and sync. Each row has name, ID, limits, inode, inode generation, UID, GID, mode and reconciled usage. Bind the rows to the boot, generation number, filesystem UUID, mapped device and the opening intent. This is the first durable record of any scope identity.
4. Existing step: the model's generation publication (manifest `cur`).
5. Existing step at readiness: write the version 2 storage record (§6.1), sync and read it back. The ready marker is last.

Policy is rechecked before each new quota effect, as owner-tool r4 §3 requires. A violation takes the existing refusal and incident routes. The F-RB1-01 earlier-boot incident route is unchanged, because the scope steps come after the existing preflight and `policy()` and do not alter `_policy_affected`. The post-seal hold on `open` (owner-tool r4 §4) is unchanged.

### 5.2 No resume. Verify-only replay of a complete set

There is no resume route for a scope prefix (F-SCR1-02). This adds no write route. It needs no owner-tool or B-0d change.

| What a later `open`, `setup` or `status` finds for a current-boot generation | Result |
|---|---|
| Step 3 rows durable, and every scope verifies exactly against them (§6.2), with no other root name | Verify-only replay. No `FS_IOC_FSSETXATTR`, `Q_SETQUOTA`, `mkdir`, `chown` or removal. Continue from the first unpublished step 4 or 5 under the existing exact-prefix rules. |
| Step 3 rows absent, in any scope state (including none made) | Hold `scratch_scope_unproved`. |
| Rows durable but any scope differs, is missing, or an extra name exists | Hold `scratch_scope_unproved`. |
| Rows that disagree with the boot, generation, UUID, mapped device or opening intent | Hold. |

This narrows the D2 r2 §B7.4 current-boot "usable, exact mapper and mount" roll-forward cell. A generation without verified scope rows is not "exact", so it falls in the "identified incomplete" column and holds. That fits owner-tool r4 §2: "Hold if the ordering is unproved."

A held generation leaves current only by existing lawful routes:
- `abandoned-open`, only where D2 r2's exact condition holds: a current-boot interrupted intent with verified mapping absence. A mounted or mapped generation does not qualify.
- `restart` at a later boot, only after verified mapping absence. That records retirement and conditional key disposition. Copy disposition and release stay separate under 0.42 §B4.4.

Never reset counters, recalculate usage, change a limit, retag, reformat or remove a scope to make progress. The owner's accounting keeps the UIDs and GIDs, mismatches and residual charges it observed.

## 6. Storage record, identity and reads

### 6.1 Versioned record and its consumers

- **Record.** The storage record that owner-tool r4 §3 requires becomes version 2. Each scratch entry carries one row per scope in table order, in the same row shape as the instance rows, plus `inode_generation`, `uid`, `gid` and `mode`. The writer is the owner tool at step 5. The private copy comes from step 3.
- **Reader.** `gateb_storage.load_record` accepts version 2 only. It checks every scratch row against the fixed table. It returns geometry, the mount-root inode and the scope rows.
- **Host.** `gateb_host.bind_storage` carries the scope rows into the current-generation record. It no longer drops them.
- **Entry.** `_Entry._bind` uses those rows for the scope pins (§7).
- **Old records.** A version 1 record, or a version 2 record whose scope rows differ from the table, is refused (`HostUnknown`). That holds PREPARE and every quota-backed writer. An absent record keeps its existing meaning: legacy readiness with no geometry and no PREPARE authority.

### 6.2 Identity, continuity and same-boot verification

Open each scope with `O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC`, relative to the held mount-root descriptor and by its fixed name. `O_PATH` is not used, because the attribute ioctl fails on it. Check:
- `fstatat` of the visible name without following links, compared with `fstat` of the held descriptor;
- nonzero link count, UID, GID and exact mode;
- `st_dev` equal to the generation device;
- descriptor mount ID equal to the mount-root pin's mount ID;
- inode and inode generation equal to the recorded row;
- `FS_IOC_FSGETXATTR`: the recorded ID and the inherit flag set.

The existing `mountinfo` check (`gateb_host.py`, mount observation) already refuses a second mount of the allocation device and any submount below its target. That covers same-device bind mounts.

The continuity witness is (filesystem UUID, generation number, boot, inode, inode generation, ID). It proves continuity only within one generation. As R13 r7 line 136 already accepts for `Directory`, a replacement that reproduces every field can alias it. Scope pins are never model `Directory` observations.

### 6.3 Quota reads and per-scope fit

D-B0d-3 is option (i):
- **Setup and open** may use `Q_GETQUOTA`: they prove exact hard limits, zero soft limits and units.
- **`status`, the entry and the supervisor** use only `FS_IOC_FSGETXATTR`, `fstat`/`fstatat`, unprivileged `Q_XGETQSTATV` for active accounting and enforcement, and project-view `statfs` on each scope descriptor. `status` does not call `Q_GETQUOTA`. No new quota privilege follows from the scope move.

At each §B5 boundary and before each writer:
- require the view's `f_blocks` and `f_files` to equal the bound limits in verified units;
- require each limit to be positive and below the bound mounted totals;
- check separate block and inode headroom (`f_bavail × f_frsize`, `f_favail` in the project view) against that scope's incremental demand through its worst authorized stop, including open-deleted and delayed-allocation charges;
- also require the physical proof at the mount root.

Equality of totals alone proves nothing about fit. A view that cannot discriminate holds until the owner's option (ii) observer is bound.

## 7. Entry and launch pins

- **Entry.** `_Entry._bind` keeps one pin per role. For scratch roles that pin stays the mount root. On the readiness-bound path only, it also opens each scope pin per §6.2 and enters it into the same descriptor session. The paths without a marker (`owner_policy`, `disposition_only`) open no scope pin and behave as today. The supervisor-first POLICY witness stays anchored as R13 r7 lines 179–188 state. A mounted, readiness-absent disposition is still refused (`scratch_mapping_absence_unproved`), so this adds no residue observation route. The all-unmapped disposition stays instance-only.
- **Mount-root pin.** Existing checks, plus ID 0 and the flag clear. PREPARE's physical read stays on it (B-0d r8 §5).
- **B-0d launch.** Allocation locks stay keyed by the original roles. `gateb_b0d_lock.allocation` is unchanged and scope names never become lock targets. Launch keeps `reachable` as role pins. It gains one closed, fixed set of descendant pins, keyed by (role, scope), each from the §4.1 table. Each descendant pin must have path equal to its role path plus the scope name. Its fixed name, opened from the held role pin, must be the same object. It must pass §6.2. Birth paths and first-access entries include the descendant pins. A birth cwd may be a descendant pin. B-0d r8 §5 already commissions rebinding `gateb_b0d_launch.py` (pin checks and `Supervisor` admission) and `gateb_b3_glue.py`. Those rows and their post-launch witnesses are rebound when implementation returns. No B-0d text changes.

## 8. B-3 placement clause

### 8.1 Birth cwd, operands and temp per operation

All operands except the socket address are relative to held pins (0.42 §B3.2).

| Operations | Birth cwd | Operands | Post-exec cwd relied on | `TMPDIR` |
|---|---|---|---|---|
| `source`, `source-config`, `source-clean-*` | live pin (unchanged) | `.` as today; `hba_file` relative path to `scope-sockets/source-socket/pg_hba.conf` | `source`: the live pin (unchanged) | relative path from the live pin to `scope-tmp` |
| `anchor-init`, `verify-init` | `scope-anchor` / `scope-verifier` | `-D anchor-data` / `-D <stem>.verify` | none | `../scope-tmp` |
| `anchor`, `verify` postmasters | `scope-anchor` / `scope-verifier` | `-D`, `config_file`, `data_directory` = the basename; `hba_file` = `../scope-sockets/<dir>/pg_hba.conf` | the data-directory pin (existing `observed_cwd` check in `gateb_b3_glue.py`) | `../../scope-tmp`, relative to the data directory |
| `anchor-config`, `verify-config-*` | the scope pin | the basename | none | `../scope-tmp` |
| `anchor-clean-*`, `verify-clean-*` | the scope pin | the basename | none | `../scope-tmp` |
| All `pg_dump` and `pg_restore` clients | `scope-tmp` | libpq host = the absolute socket directory (§8.2) | none | `.` |
| `verify-restore` | held (unchanged) | — | — | — |

D4 obligation: for each operation, prove every consumer that can read `TMPDIR` and the cwd it resolves against at use time. That includes PostgreSQL 16.15's change to the data directory at startup and the shell started by `initdb`. Before birth, resolve the operand from the held birth pin and require the same object as the `scope-tmp` pin. An unproved consumer or an alternate resolution holds that operation. The supervisor's `gettempdir` check compares against `scope-tmp`.

`scope-tmp` is the only temp sink. It is inventoried and must be empty at every inventory and last-use check. Any entry holds. Its 4 MiB / 24-inode limit bounds an unexpected write. Socket budget is never spent on temp.

### 8.2 Socket address

Derive the absolute socket directory from the held mount-root pin's path, plus the fixed `scope-sockets`, plus the socket-directory basename. This is the pin of the allocation that contains the socket directory, as item 2 of the 19 December exception requires.

Immediately before birth, revalidate the visible chain:
- the mount-root pin;
- `scope-sockets`, by `fstatat` without following links from the root descriptor, against its held pin;
- the socket directory against the identity the helper recorded at creation.

Check device, mount ID, inode, owner and mode at each level. Also `lstat` each component of the absolute path and compare. A same-device, same-mount replacement then fails. Peer checks, `requirepeer` and the single absolute socket operand are unchanged.

### 8.3 Creation

The helper creates the three socket directories, `anchor-data` and `archive-selection` under their scope pins, with the existing exclusive `mkdir`, mode 0700, exclusion and hold rules. Each new directory inherits its scope's ID and inherit flag from the kernel. The helper reads both back on a real directory descriptor before first use. Writers never tag.

`prepare_selection` (`gateb_b3_helper.py` lines 682–698) compares the received descriptor with `archive-selection` under the `scope-selection` pin, not the mount root.

**Socket scope proof (errata line 232).** The helper and three postmasters share `scope-sockets`. The ratified sidecar rule fixes their writes: per directory, one directory, one `pg_hba.conf`, one socket and one lock file. That is at most 12 inodes and a few blocks against a 60 MiB / 1,000-inode limit. Any other entry holds. So no writer can spend another's budget without first breaking the inventory rule.

## 9. Inventory and conflicts

- **Inventory.** It enumerates every mount root and every scope root of each scratch allocation, plus the existing instance roots. It probes expected names at their scope. It applies §4.2 at each level, with wrong-root refusal at every level.
- **Copy record.** `Copy` gains a `scope` field: none for instance roles, the table scope for scratch forms. `name` stays a basename. `_check_obligation` keeps validating the basename unchanged (`gateb_recovery.py` lines 176–181).
- **Conflicts.** `Inventory.conflicts` (lines 69–77) compares the removal path with `scope/name` in both directions. `.`, the scope alone (an ancestor), the exact copy path and any descendant path all conflict.
- **Reconstruction.** PREPARE/INVENTORY reconstruction, writers, descendant lookups and protected-removal checks all take the path from the §4.1 table.

## 10. Writers without a scope, and serialization

- **Lines 112–113.** Line 112 (payload publisher) belongs to image restore, which is held. Line 113 names anchor as well as image verification. Under the ratified B-3 text, anchor-side key and log bytes on disk are the extracted archive parts in `archive-selection`. Those are counted in line 117 (capacity r6 lines 133–151: sealed key part, framed log). The key holder keeps the unwrapped kit and keys in protected memory (B-3 r5 line 76). Reopened reads verify the same bytes (B-3 r8 lines 43–45). They do not write. So the ratified text has no separate anchor-side key/log writer.
- **Rule.** Any writer of payload, key or log bytes outside `archive-selection`, and any writer with no scope in §4.1, holds until a reviewed successor gives it a scope through a new R13 revision and the same boot route. Lines 112–113 keep their physical budget.
- **Spool and diag.** They have one scope each. A spool or diag writer may start only after B-5b binds its path and either a narrower code budget per worker or a serialization proof. That covers registrations, replacements, temporary output, children's output and residue. A common supervisor process is not such a proof. Until then those writers hold. They are not built at W.

## 11. Faults during an attempt

These cases are distinct:

| Case | Effect |
|---|---|
| Preflight evidence unproved (read fails, view not discriminating, stale record) | Hold before the effect. No qualification failure. |
| Verified mismatch at a §B5 boundary (changed inode, ID, flag, limit, owner or mode; mount root tagged) | Hold before the next writer. Keep the fence and residue. Require drain and stopped state before any governed exit. Record the observation for the owner. An unknown cause is not proof that a writer changed attributes. |
| Admitted writer hits its hard limit | Hold. Record a qualification failure (capacity r6 line 238). Keep crash residue charged. |
| Independently injected `ENOSPC` with capacity proved | Record a write fault, distinct from the above (line 238). |

No owner mutation happens inside an attempt. This adds no incident type.

## 12. Migration

- **Instance generations.** Unaffected.
- **Earlier-boot scratch generations.** They follow the existing earlier-boot column of D2 r2 §B7.4.
- **Same-boot generations without verified scope rows.** They hold under §5.2. D-OT-2 applies as written: no retrofit and no retagging. This draft grants no disposition. The only exits are those in §5.2. Their copies keep their existing 0.42 §B4.4 disposition duties.
- **B1 fixture records** (version 1, empty scratch maps). The version 2 reader refuses them.
- **Installed state.** The review made no host observation, and neither did I. The statement that no installed generation exists rests on the recorded B1 hold (installed setup and open held). It is a fixture-boundary statement, not an observation.

## 13. D4 acceptance tests

Every negative starts from a passing control and changes one condition. It asserts the exact refusal, the earliest blocked effect, the surviving records and the fence. Each guard has a reachable single-edit mutant that a test kills. Redundant checks get separate controls. Equivalent mutants are explained. Fixture ioctl and quota doubles prove control flow only.

| # | Area | Required evidence |
|---|---|---|
| T1 | Producers and cuts | Use the real `setup` and boot `open` paths across all three scratch roles. Interrupt at each of: `mkdir`, `fchown`, flag/ID set, limit write, each readback, step 3 sync, manifest publication, storage record, ready marker. Each cut before durable step 3 holds; a later cut replays verify-only. Assert no reformat, retag, limit write, removal, premature readiness or lost incident. |
| T2 | Replay cases | Exact complete replay; partial rows; swapped rows between roles; mixed roles (one complete, one held); rows with the wrong boot, UUID, device or intent; earlier boot present, absent and ambiguous; pending close; same-boot abandoned opening (absent mapping) versus mapped current. |
| T3 | Policy | Violation injected before each tag and each limit write. Assert the existing refusal, and the F-RB1-01 incident for earlier-boot current scratch. |
| T4 | Record to writer join | Owner record → `load_record` → `bind_storage` → entry and PREPARE → live writer admission. Version 1 and wrong-row records refused. |
| T5 | Identity | Change separately: UID, GID, mode, inode, inode generation, visible name, symlink at the name, same-device second mount, submount, ID, flag; mount root ID and flag. Each refuses. Uses real read-only, no-follow directory descriptors (§6.2), never `O_PATH`. |
| T6 | Fit | Live accounting or enforcement off; units; a non-discriminating view; physical misfit with project room; project misfit (bytes, then inodes) with physical room; open-deleted and delayed-allocation charges that exhaust a bound; stale evidence. |
| T7 | Adoption walk | Regular files and directories pass with the scope ID. A socket, FIFO, device, symlink or `.` alias anywhere in a scratch scope holds. The instance walk is unchanged. |
| T8 | Inventory levels | Scan all roots in both resolved and prospective forms. A copy form or sidecar at the mount root, in a wrong scope, or nested deeper gives the right wrong-root reason. Missing scope, extra root name and any entry in `scope-tmp` hold. Foreign and legacy forms are kept. Restricted instance-only disposition is unchanged. |
| T9 | Conflicts | Exact, ancestor (`scope-verifier`), descendant and `.` removal paths conflict. A scope/attempt mismatch is refused. Basename validation still rejects a slash-qualified name. |
| T10 | Option (a) | Disabled: all three option (a) names hold. Exact-owner enabled: they pass in their scopes only. All three socket names, `hba_file`, residue, temp output and failure drain are covered. The selection descriptor that the holder actually uses is the verified one. |
| T11 | Launch | For every operation in §8.1, inspect the actual argv, env, birth cwd and post-launch cwd. A replaced socket directory or config identity refuses before birth. Peer checks hold. A `TMPDIR` that resolves to another object after a cwd change refuses. |
| T12 | Socket length | On the generated server operand and the client host: 107 encoded bytes pass, 108 refuse, before birth. |
| T13 | Q2 residue | One identified immutable remainder at or below 128 MiB and 1,024 inodes passes, with a fresh destination and the fresh-writer budget at 2,816 MiB / 95,072. A second remainder, an oversized one, or a fresh writer over its budget holds. |
| T14 | Fault classes | The four cases of §11, each with its own record and the retained fence and residue. |
| T15 | Kernel-backed (separately authorized) | Real socket birth, then adoption hold; separate block and inode exhaustion per scope; permitted same-project publication; `EXDEV` across mismatched inheriting parents; other scopes progressing under adequate physical room; mount-root `statfs` physical while scope views show limits. The WAL, temp and residue qualifications run separately. |

## 14. Owner decision questions

**Q1 · The anchor WAL guarantee (capacity r6 line 107).** Choose one.
- **(a)** A capacity erratum: the anchor's hard project encloses its data, WAL and temp lines (2,688 MiB / 93,536 inodes). WAL keeps a bound, measured sub-budget of 384 MiB / 512 inodes. That sub-budget gets an overshoot and stop proof. The 288 MiB sampled ceiling stays as a qualification ceiling. The same erratum covers the verifier (lines 109–111).
  *Cost:* one capacity erratum, and no structural change. *What it gives up:* WAL above 384 MiB between samples is not stopped by the kernel. It eats the same cluster's data headroom and is bounded only by 2,688 MiB. Other scopes stay protected.
- **(b)** A WAL-specific hard guard: `initdb --waldir` into a new `scope-anchor-wal` (384 MiB / 512 inodes).
  *Cost:* a B-3 initializer change; a `pg_wal` link that D4 witness W22b now refuses ("Refuse … WAL link"); link rules in B-3 and the inventory; a new R13 scope; and an `EXDEV` and link-policy review.

*Recommend (a).* The allocation-level protection is the same in both options, and (a) needs far less change. If the owner treats line 107 as a per-WAL kernel guarantee, choose (b) and accept its cost.

**Q2 · Verify residue in `scope-verifier`.** Put line 115 in that scope, under these conditions: at most one identified, immutable remainder, at or below 128 MiB and 1,024 inodes; a fresh destination; and the fresh writer held to 2,816 MiB / 95,072 inodes, enforced at admission and in code.
*Recommend yes.* Under no, the scope is 2,816 MiB / 95,072 inodes, and any verifier residue blocks the next attempt in that scope.

**Q3 · Writers without a scope.** Hold every writer with no §4.1 scope, including the line 112–113 writers, until a reviewed successor places it (§10).
*Recommend yes.* The ratified text has no such writer active today.

**Q4 · Split line 114.** Give `scope-sockets` 60 MiB / 1,000 inodes and `scope-tmp` 4 MiB / 24 inodes.
*Recommend yes.* This gives temp its own inventoried sink and adds no capacity.

r1's Q4 (socket-path reading) is withdrawn. §8.2 derives the path from the allocation-root pin, as the exception states.

## 15. Change map

| Finding | Disposition | Where |
|---|---|---|
| F-SCR1-01 WAL guarantee | Owner question with two options | Q1, §4.1 |
| F-SCR1-02 resume is a new write route | Repaired: no resume; verify-only replay of a complete durable set; persistence order; existing exits only; `setup` and `open` both covered; policy rechecks, F-RB1-01 and post-seal hold kept | §5 |
| F-SCR1-03 socket adoption attribution | Repaired: any special inode or `.` alias in a scratch scope holds at adoption; scratch-only walk; instance unchanged | §6.2, T7 |
| F-SCR1-04 R13 r7 authority and carry | Repaired: r1 claim withdrawn; incorporated r7 clauses listed with hash; carry sources bound; rebind obligation named | §§1–2 |
| F-SCR1-05 clause map and inventory closure | Repaired: resolved map; one fixed table; `Copy.scope`; conflict rule; W22a–c and copy-discovery carry | §§3, 4.1, 9 |
| F-SCR1-06 cwd and temp | Repaired: per-operation table; `scope-tmp` sink; temp consumer proof named as a D4 obligation; B-0d lock roles unchanged; closed descendant pins | §§7, 8.1, Q4 |
| F-SCR1-07 identity and record | Repaired: real descriptors; full identity and continuity witness; version 2 record with reader, host and entry consumers; old-record refusal; status reads; per-scope fit | §6, §7 |
| F-SCR1-08 Q2/Q3 conditions | Repaired with Sol's Q2 conditions; Q3 path trace and hold; spool and diag serialization proof required | Q2, Q3, §10 |
| F-SCR1-09 socket path | Repaired: path from the allocation-root pin; chain revalidated; 107/108 tests | §8.2, T12 |
| F-SCR1-10 tests | Repaired: rewritten to Sol's table | §13 |

Rebutted: none. One limit to the repair: the F-SCR1-02 rule narrows D2 r2's current-boot roll-forward cell for scratch. I read that as fail-closed and within owner-tool r4 §2. The reviewer should confirm.

## 16. Non-goals and reopen triggers

Non-goals: any installed authority; lifting the B1 hold, verifier restore hold, SC-R5-INIT or READER; placing writers for lines 112–113; any change to instance layout or A/B exchange.

Reopen this amendment if:
- the owner chooses Q1 (b) or answers no to Q2–Q4;
- a successor places a new writer on scratch;
- the kernel fixture shows a non-discriminating view or an `EXDEV` in a B-3 flow;
- a `TMPDIR` consumer cannot be proved.

## 17. Author's scope

- **Findings.** Beyond Sol's ten: W22b already refuses a WAL link, which sets the cost of Q1 (b). D2 r2's roll-forward cell is narrowed (§15). No agents were launched. I used only file reads, hashing and read-only Git.
- **Realized results.** None produced, run or reviewed. No gate evidence was prepared. Kernel and PostgreSQL behaviour is cited from Sol's review and the ratified texts. I did not re-check it.
- **Variants.** One revision. The new paper choices are the temp sink (`scope-tmp` instead of `scope-sockets`) and no-resume instead of r1's prefix resume, both following review findings and the integrator's steer. No data selected them.

Realized-record statement: none material, because this places operational scratch trees and sets their limits. No product inspectability surface.
