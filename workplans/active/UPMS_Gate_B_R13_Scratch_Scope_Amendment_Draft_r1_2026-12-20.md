# UPMS Gate B R13 scratch scope amendment, draft r1

**Date** 20 December 2026 · **Protocol** SSDP 7.2.1 (no task or workplan assigns another version) · **Author** Claude (Anthropic, Opus 5.5), drafting subagent of the integrating session · **Status** D4 interface amendment candidate. For cross-family review by GPT-6.2 Sol, then product owner ratification. The author cannot accept this text.

**Independence.** The SC-B1-1 disposition that proposed this fix was also written by Claude (a review subagent). This draft is therefore same-family with that proposal. Sol's review is the first independent check of both.

**Domain.** This is D4 specification work on the R13 interface and on B-3 Rule 4. It does not reopen the D3 allocation contract 0.42. Contract 0.42 §B3.2 delegates these details. It places recovery copies "on their verified allocations" (0.42 §B3.5 item 5), not at a mount root.

## 0. Summary

Each scratch allocation keeps its mount root. The mount root keeps the inherit flag clear and project ID 0. PREPARE keeps its physical sample there. The owner tool adds a fixed set of scope directories at the mount root of each fresh scratch generation at boot `open`. It tags each one and sets its hard limits before it records any identity. Every existing scratch tree and sidecar moves one level down into its scope, with its basename unchanged. The R13 entry keeps the mount-root pin and adds one pin per scope. B-3 creates its trees under the scope pins. Owner-tool r4, B-0d r8 and capacity r6 with its errata keep their text.

## 1. Bound inputs

W is `R/.dev/wt16m` at committed HEAD `afce68bd143d553d4c81aaf4eb5453944f2dc4f5`. W had uncommitted edits to `ops-draft/upms-luks.sh`, `src/upms/gateb_storage.py` and four test files when this draft was written. Code rows below bind the committed bytes at HEAD, not the working tree. I made no writes in W.

| Input | SHA-256 |
|---|---|
| `W/workplans/active/UPMS_Owner_Ratification_Gate_B_Package_2026-12-20.md` | `5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51` |
| `W/workplans/active/UPMS_Gate_B_Ratified_Package_Round_B1_Claude_Review_2026-12-20.md` | `6f779bcb27b801e1a9635ef2d92dd435ca64655784095e516bfab0f7c194d630` |
| `R/.dev/runs/s16cimpB1/findings.md` (Codex's SC-B1-1 statement) | `86834c363dba565ac77b6d015d247e0582ccdca60e853ce74971df53e49469f1` |
| `W/workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r7_2026-12-18.md` | `ad6bdf57dbbea3072182400b730c82d97a3debdf7422293a7f70cd60189a08b5` |
| `W/workplans/active/UPMS_Gate_B_R13_Socket_Sidecar_Amendment_Draft_r5_2026-12-20.md` | `03a9a8ab608f5a32ddf814e6ebbef0a75fae0c6cf429f77f79820a46e0899c22` |
| `W/workplans/active/UPMS_Gate_B_R13_Socket_Sidecar_Amendment_Draft_r4_2026-12-20.md` (carried by r5) | `ec09059e2329f80f041621062b7929cf13cf002bfba3c3e6a3859a570e85e8d2` |
| `W/workplans/active/UPMS_Gate_B_R13_Socket_Sidecar_Amendment_Draft_r2_2026-12-20.md` (T-5 text carried by r3–r5) | `9a50b2591169222221a2f34368e5936a64bb78f141bf662013d08c73dcb591ec` |
| `W/workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r8_2026-12-20.md` | `fb6338c2f97c92e9c9497b53f45c6cc049e57ff5ed1fcec2ffd4013c2702a326` |
| `W/workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r6_2026-12-20.md` (carry rule) | `d5b1921fb0b7c82ca0ac90e5cda2cc2cf8912005a8bf21ece698f04947f7cca8` |
| `W/workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r5_2026-12-20.md` (Rule 4 text carried where not revised) | `c732490bb304e89267c37d304b4387716568f136e124dcb283c6d42b1f1a7b1b` |
| `W/workplans/active/UPMS_Gate_B_Owner_Tool_Amendment_Draft_r4_2026-12-20.md` | `737f851863eeac298e190ea3cf6efbc6f34b11e6927e58dfb2d2dea3bd96e5b5` |
| `W/workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r8_2026-12-20.md` | `2f904b80c6629d5486c8891db1ed442eaebfeafbf5b34e34804f4ddaa7c265eb` |
| `W/workplans/active/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md` | `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b` |
| `W/workplans/active/findings-r8.md` (capacity errata) | `392a56ae0498987b589c18c4fc5cf1e35bfe143bf104f89e09c0dd040549060c` |
| `W/workplans/active/UPMS_Owner_Decision_Gate_B_B32_Socket_Path_Exception_2026-12-19.md` | `caa78e30e7b500fa9e74efa9e44c7c958e49bc3ae4cdbb0f64ac063d350a610d` |
| `W/workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `W/workplans/active/UPMS_Gate_B_M_R2_and_SC1_Claude_Review_2026-12-18.md` (R13 r7 acceptance) | `0e3811d0acebb75d4289170518310a9af5915bebd5e5166d2676512556cc6d73` |
| `W/workplans/README.md` | `5ba085e2e3a3eef73cdb55ab57ddc70307f096e81a6d32a40e52ff33d48a804b` |
| `src/upms/gateb_entry.py` (HEAD) | `591ca6cac46fd946c507d0bea7b818d0d2f0e69626938fcacaf706c91865a902` |
| `src/upms/gateb_b3_helper.py` (HEAD) | `9134ecd8f1aa5534e1773085846c82c9097993198f3825a65fb54839fc8b09f6` |
| `src/upms/gateb_b3_workload.py` (HEAD) | `d4080d5d2310641191de732dbf91a9511179aa455bf6d0e7d4857ad1d31cf2a7` |
| `src/upms/gateb_recovery.py` (HEAD) | `42b42b43fcd39f3ae36991d5868c1dbe0c2ea86244fbd167f0142092a9a24e41` |
| `ops-draft/upms-luks.sh` (HEAD) | `cdf03138fef109ca196acf78da3668a58dd3736fda5ea542f962cfb4de31e7cf` |
| `src/upms/gateb_storage.py` (HEAD) | `c6607ff51fd1bd426df28d922795e0aae11da5e3717b6469ac28565feedaac1d` |
| `src/upms/gateb_project_quota.py` (HEAD) | `5b0d0ecbc6fa63bc8997d014504d16f3bc83a0e70a5e8064afd054e7fe70c461` |

The code rows record current behaviour. They are not bindings of a candidate implementation.

## 2. Status of the texts this amends

- **R13 sidecar r5, B-3 r8** and the B-3 staging manifest r8 are owner-ratified (ratification record §4, with D1 = (a)).
- **R13 interfaces r7** is "current R13" in `W/workplans/README.md`. It was accepted by a cross-family Claude review (`UPMS_Gate_B_M_R2_and_SC1_Claude_Review_2026-12-18.md`, "R13 r7 (A-3): accepted"). No owner ratification record lists it in a hash table. Ratified owner-tool r4 binds it as an input, and ratified sidecar r5 amends it. The SC-B1-1 review calls it ratified. This draft treats it as current authority that only a reviewed and owner-ratified successor may change.
- **Owner-tool r4, B-0d r8, capacity r6 and the errata in `findings-r8.md`** are owner-ratified (record §§2–3). This draft changes none of them.

## 3. What this supersedes and what it leaves untouched

### 3.1 Superseded clauses

| File | Location | Superseded text (short) | Replacement |
|---|---|---|---|
| R13 r7 | Recovery-copy table, line 147 | `.staging` at the "Held `scratch:decompress` generation root" | §6.1 row: under `scope-spool` |
| R13 r7 | Recovery-copy table, line 148 | `.verify` at the "Held `scratch:verify` generation root" | §6.1 row: under `scope-verifier` |
| R13 r7 | Recovery-copy table, line 150 | `.diag` at the "Held `scratch:diag` generation root" | §6.1 row: under `scope-diag` |
| R13 r7 | Line 152, sentences 1 and 4 | "require each at its declared root"; "reconstructs these exact role-scoped paths" | The declared root of a scratch form is its scope. Reconstruction yields scope-qualified paths (§6.1). |
| R13 r7 | T-5 table, lines 161–163 | Scratch rows: nonce, temporary, empty `lost+found` | §6.2 mount-root rows plus the scope rows |
| R13 r7 | Line 165, last sentence | "Every other name holds unless it matches the role-scoped copy grammar above." | §6.2: applied separately at each mount root and each scope root |
| Sidecar r2, carried by r3–r5 | T-5 rows, lines 24–27 | Sidecars and option (a) names at the "Scratch verification" root | §6.2 rows for `scope-sockets`, `scope-anchor`, `scope-selection` |
| Sidecar r2, carried | Line 31 | "sidecars at the verification root" | sidecars at the `scope-sockets` root |
| Sidecar r2, carried | Lines 44 and 47 | option (a) directories "on the verification device"; "at another inventory root holds" | on the verification device, at their scope roots; the name at any other root, including the mount root, holds |
| Sidecar r2, carried | Lines 49–50 | "exclusive `mkdir` at the verification root" | exclusive `mkdir` at the applicable scope root (§8) |
| B-3 r5 Rule 4, where carried | Lines 41–42 and 47 | sockets "directly under its held `scratch:verify` pin"; "Recheck the scratch pin" | under the held `scope-sockets` pin; recheck the scope pin and the mount-root pin |
| B-3 r5 Rule 4, where carried | Lines 57–58 | "The verifier starts from the scratch pin and uses the exact held verification destination" | starts from the `scope-verifier` pin |
| B-3 r5 held proposal, now active under D1 = (a) | Lines 68–70 | creates `anchor-data`, `anchor-socket`, `archive-selection` "under the same verification scratch pin" | each under its scope pin (§8) |
| B-3 r8 Rule 4 | Lines 37–40 | holder "rechecks the directory identity, owner, mode and mount against the scratch pin" | against the `scope-selection` pin and the mount-root pin |
| B-3 r8 SC-R5-INIT | Lines 50–52 | "exclusively creates the anchor directory"; "held verifier destination" | under `scope-anchor`; the destination under `scope-verifier` |

The B-3 r5 rows apply only to the extent that r5's Rule 4 sentences survive the carry rules of r6 ("Carry r5 except where the rules below revise it") and r7–r8. Either way, the replacement governs.

### 3.2 Left untouched

- Owner-tool r4, all sections. This draft uses its existing scratch route: "A lawful boot may provision a newly reserved scratch generation under the same checks" (§2, line 32) and "Format only a separately lawful new scratch generation and apply tag before limit there" (§4, `open`, line 74).
- B-0d r8, all sections, including §3's mount-root physical read and per-scope readback, and §5's "Apply the same allocation-root rule to scratch".
- Capacity r6, every number, and the errata for lines 228 and 232. Q1 below asks the owner to confirm one reading of line 107. It changes no text.
- Contract 0.42, including §B3.2 (paths relative to pinned directories, `TMPDIR` "inside the class's scratch") and §B3.5 item 5.
- R13 r7 wire formats, manifest, serials, ready marker, nonce names and placement (line 154), `Directory` observation, supervisor storage, the lock helper and every other clause not listed in §3.1.
- Sidecar child checks: observing UID, mode 0700, the three allowed children, port grammar, link and device checks, exclusive creation, drain and §B3.2.4 removal.
- The option (a) activation constant, SC-R5-INIT, D2, the installed READER hold and every condition in the ratification record.
- The socket-path exception record. §8.3 states how it applies. Q4 asks the owner to confirm that reading.
- The model (`gateb_protocol.py`). The scratch role `Directory` stays the mount root.

## 4. Scope directories

### 4.1 Rule

A **scope directory** is a fixed-name directory directly under a scratch mount root. It roots exactly one project. It exists for the life of its generation. Writers create trees inside it. They never create names at the mount root, except the supervisor's nonce publisher.

Every scope directory has:
- type directory, owner the service account and its group, mode 0700 (as the instance role directories and the scratch `lost+found`);
- its bound project ID with `FS_XFLAG_PROJINHERIT` set;
- hard block and inode limits from the capacity lines in §4.6, with both soft limits zero;
- no limit change for the life of the generation. Scratch has no exchange, no A/B IDs and no between-attempts route.

The proposed project IDs are distinct across all four allocations, so that a read on the wrong mount cannot match. Instance keeps IDs 1–3 (`live`, `stage`, `custody`). The IDs are D4 constants; the implementation round may choose others if it keeps them distinct and fixed.

### 4.2 `scratch:verify`

| Scope | ID | Contents (basenames unchanged) | Creator of contents | Writers | Hard MiB | 4 KiB blocks | Hard inodes | Capacity r6 lines |
|---|---:|---|---|---|---:|---:|---:|---|
| `scope-anchor` | 11 | `anchor-data` | B-3 helper | anchor `initdb`, anchor postmaster | 2,688 | 688,128 | 93,536 | 106, 107, 108 |
| `scope-verifier` | 12 | `<stem>.verify` (directory) | verification copy owner (B-5b; not yet implemented) | verifier `initdb`, verifier postmaster | 2,944 | 753,664 | 96,096 | 109, 110, 111, 115 |
| `scope-selection` | 13 | `archive-selection` | B-3 helper | key holder (decrypt and extract) | 1,216 | 311,296 | 16,000 | 117 |
| `scope-sockets` | 14 | `source-socket`, `verify-socket`, `anchor-socket` | B-3 helper | helper (`pg_hba.conf`), the three postmasters (socket and lock) | 64 | 16,384 | 1,024 | 114 |

Arithmetic:
- `scope-anchor`: 1,536 + 384 + 768 = 2,688 MiB; 92,000 + 512 + 1,024 = 93,536 inodes. One project covers the whole anchor cluster tree, including `pg_wal` and `base/pgsql_tmp` (Q1).
- `scope-verifier`: 1,536 + 512 + 768 + 128 = 2,944 MiB; 92,000 + 2,048 + 1,024 + 1,024 = 96,096 inodes. It includes the admitted-residue line 115 (Q2).
- Capacity lines 112 (payload publisher, 512 MiB / 16,000) and 113 (keys and log, 64 MiB / 16,000) get no scope in this draft (Q3). Line 116 (untouched reserve) stays physical-only.
- Check: 2,688 + 2,944 + 1,216 + 64 + 512 + 64 = 7,488 MiB, which plus the 64 MiB reserve is 7,552 MiB (capacity line 118). Inodes: 93,536 + 96,096 + 16,000 + 1,024 + 16,000 + 16,000 = 238,656, plus 1,024 is 239,680. Both match the owner-tool r4 §2 maxima after reserve (7,488 MiB / 238,656).

### 4.3 `scratch:decompress`

| Scope | ID | Contents | Creator | Writers | Hard MiB | 4 KiB blocks | Hard inodes | Capacity r6 lines |
|---|---:|---|---|---|---:|---:|---:|---|
| `scope-spool` | 21 | `<stem>.staging` (directory) | supervisor (B-5b image reader; not yet implemented) | supervisor image reader and its registration | 896 | 229,376 | 2,056 | 119, 120 |

768 + 128 = 896 MiB; 8 + 2,048 = 2,056 inodes. This equals the owner-tool r4 §2 maximum after reserve for decompress. One project is lawful here because both lines belong to one serialized supervisor writer (errata, line 232 replacement: "prove serialization").

### 4.4 `scratch:diag`

| Scope | ID | Contents | Creator | Writers | Hard MiB | 4 KiB blocks | Hard inodes | Capacity r6 lines |
|---|---:|---|---|---|---:|---:|---:|---|
| `scope-diag` | 31 | `<stem>.diag` (regular file) | supervisor diagnostic copy owner | supervisor output and diagnostic publishers | 256 | 65,536 | 4,096 | 123, 124, 125 |

128 + 64 + 64 = 256 MiB; 2,048 + 1,024 + 1,024 = 4,096 inodes. This equals the owner-tool r4 §2 maximum after reserve for diag. All diag writers are the supervisor.

### 4.5 The mount root after the amendment

- Inherit flag clear and project ID 0 (owner-tool r4 §1 line 26; errata line 228 replacement).
- Allowed names: `.upms-nonce`, `.upms-nonce.tmp`, empty `lost+found`, and exactly that role's scope directories. Every other name holds.
- Project 0 on a scratch filesystem holds only the root directory, `lost+found`, the nonce and its temporary, and filesystem-internal inodes. The only permitted project-0 writer is the supervisor nonce publisher. It is a bounded code stream (32 bytes, one temporary, rename within the root). This meets owner-tool r4 §2 line 41: "Bind or exclude every permitted writer, including otherwise uncharged project-zero paths." The physical proof at the mount root charges these, as today (capacity r6 §3, scratch nonce).
- No child process may use the mount root as its working directory or `TMPDIR` (§8.2).

### 4.6 Where the numbers come from

Each scope limit is the sum of the capacity r6 §4 lines whose writer works in that scope. Each capacity line is used once. Lines 112, 113 and the three untouched-reserve lines (116, 121, 126) are not assigned to any scope. The per-allocation physical proof at the mount root still charges every line.

## 5. Owner tool: create, tag and verify

### 5.1 Fresh scratch generation at boot `open`

This runs for every newly reserved scratch generation that `open` lawfully formats. Owner-tool r4 §4 permits this. It runs under exclusive O and the existing scratch exclusions. It runs after the mount and the `lost+found` check. It runs before the generation's publication step and before any storage evidence records a scope identity. It runs before readiness.

For each scope, in the fixed table order:
1. `mkdir` the scope name at the held mount-root descriptor, exclusively, mode 0700. Set owner and group to the service account.
2. Read the target project ID: zero block and inode usage and zero limits. Read the new directory: project ID 0, inherit flag clear, empty.
3. Tag it with the bound ID and set the inherit flag (`FS_IOC_FSSETXATTR`). Read back with `FS_IOC_FSGETXATTR`.
4. Set the hard block and inode limits, soft limits zero (`Q_SETQUOTA`). Read back with `Q_GETQUOTA`.
5. Require usage of exactly one inode and the directory's own `st_blocks × 512` bytes, from `fstat` on the held scope descriptor.

Only after all scopes reach step 5 does the owner record the scope identities. Record each scope's name, ID, limits, inode, reconciled usage and the generation it belongs to in the storage record that owner-tool r4 §3 requires. Use the same row shape as the instance project rows. Sync and read back the record before readiness. Readiness stays last.

This is "tag before limit" and "tag before identity" exactly as owner-tool r4 §2 (lines 45–47) and B-0d r8 §3 (line 59) state for initial roots other than a fresh stage root. Because each scratch filesystem is new, every ID is unused. The held later-root reuse route does not apply.

### 5.2 Adopted scratch generation (same boot)

When `open` or `status` meets a scratch generation that already has recorded scopes, it only verifies. It makes no `FS_IOC_FSSETXATTR` or `Q_SETQUOTA` call. It checks, for each scope:
- the name resolves under the held mount root to the recorded inode, on the same device and mount;
- type, owner and mode;
- ID and inherit flag;
- exact hard limits and zero soft limits;
- usage within the limits;
- descendants carry the scope ID, and directories carry the inherit flag (as `ProjectQuota.check_descendants`).

The descendant walk must accept socket inodes inside the three socket directories of `scope-sockets`, at the positions the sidecar child rule allows. Elsewhere a socket, device, FIFO or unexpected link holds. The current walk refuses every non-regular, non-directory type. The implementation must narrow that refusal to this one exception.

It also checks the mount root: ID 0, inherit flag clear, allowed names only (§4.5). Any mismatch holds readiness. There is no repair.

### 5.3 After the seal

Owner-tool r4 §4 (line 81) holds `open` after the seal pending separate reviewed authority. This draft does not change that. Scope creation is part of `open` and shares its hold.

## 6. Replacement R13 tables

### 6.1 Recovery-copy names (replaces R13 r7 lines 147, 148, 150)

| Verified root | Exact basename | Model input |
|---|---|---|
| Held `custody` parent on instance | stem + `.upmsimg` | unchanged |
| Held `custody` parent on instance | stem + `.upmsimg.partial` | unchanged |
| Held `custody` parent on instance | stem + `.working` | unchanged |
| Held `scope-spool` on the held `scratch:decompress` generation | stem + `.staging` | `Scratch.capture_staging` attempt |
| Held `scope-verifier` on the held `scratch:verify` generation | stem + `.verify` (directory) | Verification copy-owner obligation |
| Held `stage` on instance | stem + `.stage` (directory) | unchanged |
| Held `scope-diag` on the held `scratch:diag` generation | stem + `.diag` (regular file) | Diagnostic copy-owner obligation |

Line 152 now reads, for scratch forms: enumerate recognized forms at each scratch mount root and each scope root, and require each at its declared scope. A known form at the mount root or in another scope holds (`recovery_copy_at_wrong_root`). INVENTORY's existing binding reconstructs the scope-qualified path, because scope names are fixed. Writers still may not supply alternate basenames. Everything else in line 152 stands.

### 6.2 T-5 non-copy names (replaces the scratch rows, lines 161–163, and the sidecar r2 rows)

| Verified root | Exact non-copy names |
|---|---|
| Scratch verification mount root | `.upms-nonce`, `.upms-nonce.tmp`, empty `lost+found`, `scope-anchor`, `scope-verifier`, `scope-selection`, `scope-sockets` |
| Scratch decompression mount root | `.upms-nonce`, `.upms-nonce.tmp`, empty `lost+found`, `scope-spool` |
| Scratch diagnostics mount root | `.upms-nonce`, `.upms-nonce.tmp`, empty `lost+found`, `scope-diag` |
| `scope-anchor` | `anchor-data` |
| `scope-verifier` | none (copy forms only) |
| `scope-selection` | `archive-selection` |
| `scope-sockets` | `source-socket`, `verify-socket`, `anchor-socket` |
| `scope-spool` | none (copy forms only) |
| `scope-diag` | none (copy forms only) |

Rules:
- Each scope directory must be present, with its bound identity, whenever readiness is current. A missing scope holds.
- At each mount root and at each scope root, every other name holds unless it matches the copy grammar for that root.
- The sidecar r2 paragraphs (lines 31–55, as carried) apply unchanged, with "the verification root" read as `scope-sockets` for the socket directories and as `scope-anchor` or `scope-selection` for the option (a) directories. Option (a) names at any other root, including the mount root, hold.
- Inventory checks for `anchor-data` and `archive-selection` stay as sidecar r4 states: type, identity, owner, device and mode. Add one check: the entry's project ID equals its scope's ID.

## 7. R13 entry pins

`_Entry._bind` keeps one pin per role as now. For a scratch role that pin stays the mount root. It also opens one pin per scope of that role. Logical names: `scratch:verify/anchor`, `scratch:verify/verifier`, `scratch:verify/selection`, `scratch:verify/sockets`, `scratch:decompress/spool`, `scratch:diag/diag`. Open each scope pin relative to the held mount-root pin by its fixed name, with `O_DIRECTORY | O_NOFOLLOW`. Enter all of them into the same descriptor session. Open scope pins whenever the mount-root pin is opened. The restricted disposition path with scratch unmapped opens neither.

Checks at bind and at every revalidation of the session:

| Pin | Check |
|---|---|
| Mount root (retained) | Existing chain, device and mount-ID checks. `FS_IOC_FSGETXATTR`: inherit flag clear and project ID 0. PREPARE's physical read stays on this descriptor (B-0d r8 §5). |
| Each scope | Directory type. `st_dev` equals the generation device. Mount ID equals the generation's mount ID. The fixed name under the held mount-root pin resolves to this pin (path-to-pin check, R13 r7 line 136). Inode equals the recorded scope row for this generation. Owner is the service account and mode is 0700. `FS_IOC_FSGETXATTR`: bound ID and inherit flag set. |

At each §B5 boundary and before a writer starts, re-read ID and inherit flag on every scope pin (B-0d r8 §3, line 61). Under the owner's D-B0d-3 choice (i), take the project-view `statfs` on each scope pin and require `f_blocks` and `f_files` to equal that scope's bound limits. Each limit here is positive and below the physical total, so the view discriminates.

The scope pins are descriptor-session pins, not model `Directory` observations. The model's scratch `Directory` stays the mount root, where the nonce lives. Model state, the v8 manifest and the ready marker do not change.

## 8. B-3 Rule 4 successor

### 8.1 Creation

The helper creates each tree under its scope pin, with the existing exclusive `mkdir`, mode 0700, exclusion and hold rules:
- `source-socket`, `verify-socket` and `anchor-socket` under `scope-sockets`;
- `anchor-data` under `scope-anchor`;
- `archive-selection` under `scope-selection`.

The verification copy owner creates `<stem>.verify` under `scope-verifier`. The helper still requires it to be empty before `verify-init`. Each new directory inherits its scope's project and inherit flag from the kernel. The helper reads back the ID and inherit flag on the new directory before first use. Writers never tag.

Rechecks that named "the scratch pin" now name the applicable scope pin and the mount-root pin. That includes the key holder's recheck of the selection descriptor (B-3 r8 lines 37–40).

### 8.2 Consequential path changes

These follow from the move. They change no other B-3 rule.
- A postmaster's working directory is the scope pin that holds its data directory. Its data-directory operand stays the unchanged basename relative to that pin. Rule 4's readback of the postmaster's actual data cwd applies to the scope pin.
- No child uses the mount root as its working directory or `TMPDIR`. Today the code sets `TMPDIR` to the verification mount root (`gateb_b3_workload.py` line 407) and client working directories to it (`gateb_b3_helper.py` line 263). Set both to `scope-sockets`. Any unexpected file there holds under the sidecar rule "Unknown children hold", and the 64 MiB limit bounds it. This keeps contract 0.42 §B3.2: `TMPDIR` stays inside the class's scratch, and the supervisor's `gettempdir` check compares against that scope.
- The `hba_file` path moves with its socket directory.

### 8.3 Socket path

The socket directory now sits under `scope-sockets`. The absolute socket path is derived from the held `scope-sockets` pin, which is a verified, held pin on the allocation that contains the socket directory. The supervisor rechecks that pin's identity (device and mount ID) and the mount-root pin's identity immediately before the child starts. This is how this draft reads items 2 and 3 of the socket-path exception record (Q4). The existing 107-byte check stays. The installed path `/mnt/upms/verify/scope-sockets/anchor-socket/.s.PGSQL.65535` is 59 bytes.

### 8.4 Unchanged

Everything else in B-3 r8 Rule 4 and SC-R5-INIT stays, including exclusive creation, "An existing directory holds", peer checks, `requirepeer`, the option (a) constant, the initializer routes and their holds.

## 9. Recovery and incident accounting

### 9.1 Interrupted creation at `open`

Each scope is in one of these states:

| State | Meaning |
|---|---|
| S0 | Absent. |
| S1 | Present and empty. Owner, group and mode as bound. ID 0, inherit flag clear. Target ID has zero usage and zero limits. |
| S1t | Present and empty. Bound ID and inherit flag set. Limits all zero. Usage exactly one inode and its own `st_blocks × 512` bytes. |
| S2 | Complete: S1t plus the exact hard limits and zero soft limits, read back. |

A resumed `open` of the same generation in the same boot may continue only if:
- no scope identity has been recorded yet;
- the scopes, in table order, are some S2, then at most one S1 or S1t, then only S0;
- no other name has appeared at the mount root.

Continue from the first incomplete step. This only completes the original tag-before-limit order. It never sets a limit on a scope that holds anything, never changes a limit that is already set, and never retags.

Any other state holds the generation with a named refusal (proposed label `scratch_scope_unproved`). Examples: a nonempty scope, usage above the root charge, one limit set but not the other, a wrong limit, an unbound ID, an inherit flag that disagrees with the ID, a missing scope after a recorded scope, or a recorded identity before S2.

For a held generation:
- Never reset counters, recalculate quota usage, enlarge or lower a limit, retag, or remove a scope directory to retry.
- Readiness is not published for it.
- It leaves current only by an existing lawful route: same-boot `abandoned-open` accounting where D2's observations permit it, or `restart` accounting after verified absence at a later boot. This draft adds no removal, retry or retirement route. Removing a scratch path stays a protected effect under 0.42 §B3.2 item 4.

### 9.2 Mismatch during an attempt

If a §B5 boundary or a pin revalidation finds a scope with a changed inode, ID, inherit flag or limit, or a mount root with the flag set or a nonzero ID:
- hold before the next writer or effect;
- keep all residue and the settled fence;
- record a qualification failure, as capacity r6 line 238 does for an envelope breach, because a contained writer has changed attributes that contract §B0.1 says it leaves intact;
- make no owner mutation. Shared S excludes owner actions inside an attempt.

This draft adds no incident type. The policy incident route is unchanged. The owner decides any disposition.

## 10. Migration

- **Instance generations.** Unaffected.
- **Scratch generations from an earlier boot.** Their plain key is gone. They already leave current by `restart` accounting. Nothing new.
- **A same-boot scratch generation made before the amendment** (no scope rows, or trees at the mount root). The owner tool does not retrofit scopes onto it. Owner-tool r4 lets `open` only verify an adopted generation, and D-OT-2 holds legacy generations that need a retrofit. Its known forms at the mount root hold as wrong-root. It serves no quota-backed scratch writer. It leaves current by the existing routes in §9.1. The next fresh generation gets scopes. No new owner disposition is needed for scratch, because those routes already exist.
- **Installed state.** None exists. The B1 hold keeps installed setup and open held and provisions no scratch project rows. This draft does not lift that hold.
- **Fixture evidence.** B1's records with empty scratch project maps and the tests that place trees at the mount root become pre-amendment evidence. The implementation round replaces them.

## 11. D4 acceptance tests

Each item must fail if its guard is removed. Each new guard needs a killing single-edit mutant (lesson of F-RB1-03).

1. Fresh scratch `open` creates exactly the scope set of §4 for each role: names, type, service owner and group, mode 0700, bound ID, inherit flag set, exact hard limits, zero soft limits, exact root charge. The mount root keeps ID 0, the flag clear and the allowed names only.
2. An effect trace shows, for each scope: zero-usage and zero-limit read, then tag, then limit, then readback, then root-charge check. Scope identities are recorded only after all scopes reach S2. Readiness is last.
3. Interruption after each step of §5.1 for each scope: resume continues only on the §9.1 prefix. Every other state holds with the named refusal. No limit write, retag, counter change or removal happens on a held generation.
4. Same-boot adopted `open` and `status` make no `FS_IOC_FSSETXATTR` or `Q_SETQUOTA` call. Each field of §5.2 fails independently when changed: inode, device, mount, owner, mode, ID, flag, each limit, usage, descendant ID, descendant flag.
5. The adopted descendant walk accepts a socket inode at an allowed sidecar position and refuses a socket anywhere else.
6. A same-boot pre-amendment generation (empty scope rows or a known form at the mount root) holds for every scratch writer and is never retrofitted.
7. `_bind` opens the mount-root pin and every scope pin. Revalidation refuses: a replaced scope directory, a symlink at a scope name, a scope on another device or mount, a wrong owner or mode, a wrong ID, a cleared inherit flag, a set flag or nonzero ID on the mount root.
8. PREPARE's physical read uses the mount-root descriptor. With the mount root's flag set, PREPARE holds `prepare_capacity_unproved`. With option (i), the project-view `statfs` on each scope pin equals its limits, and a non-discriminating view holds.
9. Inventory: a missing scope holds; an extra name at a mount root holds; a known copy form or option (a) name at the mount root holds `recovery_copy_at_wrong_root`; the same in the wrong scope holds; an unknown name at a scope root holds.
10. `prospective_copies` and the INVENTORY reconstruction give scope-qualified paths for `.staging`, `.verify` and `.diag`. A writer-supplied alternate path is refused.
11. B-3 fixture attempt: the helper creates the three socket directories, `anchor-data` and `archive-selection` under their scope pins. An existing name holds `b3_scratch_in_use`. Each created directory reads back its scope's ID and flag before first use. After a full attempt, the mount-root listing is unchanged.
12. The verifier destination is accepted only under `scope-verifier`. A destination at the mount root or in another scope is refused.
13. Postmaster working directories are the scope pins. No child has the mount root as working directory or `TMPDIR`. A `gettempdir` that resolves to the mount root is refused.
14. The socket path is derived from the `scope-sockets` pin. Identity mismatch of that pin or the mount-root pin just before birth refuses before the child exists. The 107-byte bound still refuses.
15. The key holder's selection recheck fails on a wrong scope pin, wrong mount, wrong owner or mode.
16. A scope mismatch injected between two §B5 boundaries holds the next writer, keeps residue and records the qualification failure, with no owner mutation.
17. Kernel-backed (separately authorized, as owner-tool r4 §5 item 5): new inodes in each scope charge only its ID; exhausting one scope's block or inode limit fails only its writer; a rename or link between two scopes returns `EXDEV`; no B-3 flow renames or links across scopes; the mount-root `statfs` stays physical while scope views show the limits.

Fixture tests 1–16 prove control flow and parsing only. They do not prove kernel enforcement.

## 12. Owner decision questions

**Q1 · One project per PostgreSQL cluster.** Capacity line 107 gives the anchor WAL "a hard quota". PostgreSQL 16 keeps `pg_wal` inside the data directory. With the pinned `temp_tablespaces=""`, temp files go to `base/pgsql_tmp` inside it too. A separate WAL project would need `initdb -X` and a `pg_wal` link to another scope. A separate temp project would need a temp tablespace. B-3 pins `temp_tablespaces` empty and uses no tablespaces. Do you accept one hard project per cluster tree (data, WAL and temp together), with the WAL line kept as the measured envelope inside it, enforced by B-3's sampled pauses and 288 MiB hold?
*Recommend yes.* This matches capacity line 230 ("hard ... quotas for PostgreSQL trees") and line 193 ("a measured envelope under the hard quota"), and the corrected stage's WAL share "inside its 1,536 MiB line" (line 197). A no needs a B-3 change for a linked WAL directory and a further R13 revision.

**Q2 · Residue allowance for `scratch:verify`.** Line 115 allows one inventoried earlier remainder. The anchor, selection and socket trees cannot leave co-resident residue, because their exclusive `mkdir` holds on an existing name. An earlier `<stem>.verify` can stay beside a new one, because the ordinal differs. Put the 128 MiB / 1,024-inode line in `scope-verifier`'s limit?
*Recommend yes.* The residue is immutable, so the shared project meets the errata's serialization-and-immutability condition. Without it, any verifier residue would block the next attempt's per-project check.

**Q3 · Payload and key/log writers on `scratch:verify`.** Capacity lines 112 and 113 have no R13 location today. The verifier restore is held (ratification record §4). Defer their scopes to the successor that lifts that hold?
*Recommend yes.* Reserving scopes now would bind names and writers that no reviewed text defines. That successor must add them through a new R13 revision and the same owner-tool boot route. Their capacity stays unassigned to any scope until then.

**Q4 · Socket-path exception.** Item 2 of the 19 December record requires the absolute path to come from "the same verified, held pin of the allocation that contains the socket directory". Do you accept that the held `scope-sockets` pin, rechecked together with the mount-root pin, is such a pin?
*Recommend yes.* It is a verified, held descriptor on that allocation, and the item 3 recheck still covers device and mount ID. A no needs a different socket placement, which this draft does not offer.

## 13. Findings on the proposed fix

The reviewer's fix has the right shape. I found no reading that avoids an R13 change. I agree that owner-tool r4, B-0d r8 and capacity text need no change, if the owner answers Q1 yes.

Gaps in the fix as stated, closed or routed above:
- **F-SC1-01 · Sockets need a scope.** B-0d r8 §3 requires coverage of "sockets". The review's examples omit them. Without a scope, three sidecars stay in project 0. Closed by `scope-sockets`.
- **F-SC1-02 · `TMPDIR` and working directories at the mount root.** Current code sets both to the verification mount root. A child's temp or relative write would land in project 0 and at a name T-5 refuses. Closed by §8.2.
- **F-SC1-03 · WAL and temp cannot be separate projects without further change.** See Q1.
- **F-SC1-04 · Two verify capacity lines have no location.** See Q3.
- **F-SC1-05 · Adopted verification would refuse sockets.** `ProjectQuota.check_descendants` refuses every type except regular files, directories and the "." alias. Closed by the narrow exception in §5.2.
- **F-SC1-06 · Authority status of R13 r7.** It is accepted-current by cross-family review and is bound by ratified texts, but no owner record lists its hash. Stated in §2. It does not change what the successor needs.
- **F-SC1-07 · Post-seal hold.** The review calls boot provisioning "already lawful". It is, before the seal. After the seal, owner-tool r4 still holds `open`. Stated in §5.3.

No SERIOUS CHALLENGE. The conflict SC-B1-1 found is real and sits in the R13 and B-3 texts. This draft is the routed repair.

## 14. Non-goals and reopen triggers

Non-goals: installed authority of any kind; lifting the B1 hold, the verifier restore hold, SC-R5-INIT or READER; placement of the payload and key/log writers; between-attempts routes; any change to instance layout, A/B exchange or custody grouping.

Reopen this amendment if:
- the owner answers no to Q1, Q2 or Q4;
- the successor that lifts the verifier restore hold places writers on `scratch:verify`;
- a kernel-backed fixture shows a scope view that does not discriminate, or an `EXDEV` in a B-3 flow;
- a writer needs a name at a mount root.

## 15. Change map

| Item | Change | Section |
|---|---|---|
| SC-B1-1 step 1 | Fixed scope set per scratch role; names one level down | §4, §6 |
| SC-B1-1 step 2 | Owner creates and tags at boot `open` of fresh scratch; verify-only on adopted | §5 |
| SC-B1-1 step 3 | One pin per scope; mount-root pin kept | §7 |
| SC-B1-1 step 4 | B-3 creates trees under scope pins | §8 |
| F-SC1-01 | `scope-sockets` | §4.2, §6.2, §8.1 |
| F-SC1-02 | Working directory and `TMPDIR` off the mount root | §8.2 |
| F-SC1-05 | Socket exception in the adopted descendant walk | §5.2 |
| Recovery | Interrupted creation and mid-attempt mismatch | §9 |
| Migration | Pre-amendment generations | §10 |
| Tests | 17 acceptance items | §11 |

## 16. Rationale

The physical read needs a non-inheriting root. Per-writer hard limits need inheriting roots. One directory cannot be both, so they must be different directories. The owner tool may tag only before any identity is recorded and never inside an attempt. So the inheriting roots must exist before readiness, which means fixed names made at boot. The instance already uses this layout (`mounts/instance/<role>`). This draft applies the same layout to scratch with the fewest new names: one scope per independent writer class on `scratch:verify`, and one each on decompress and diag, where a single serialized writer owns all lines. The model, the wire formats and the ratified capacity, owner-tool and B-0d texts stay as they are.

Alternatives considered and rejected:
- one project per whole scratch allocation: the anchor, verifier and key holder are independent writers, so the errata require separate limits on `scratch:verify`;
- writers tagging their own trees: this changes the tagging actor that owner-tool r4, B-0d r8 and capacity line 230 fix;
- an inheriting mount root: the physical read becomes a quota view, against errata line 228 and owner-tool r4 §1;
- one scope per capacity line: WAL and temp are not separable (Q1), and payload and key/log have no defined writer location (Q3).

## 17. Realized-record statement

None material, because this amendment places operational scratch trees and sets their storage limits. It produces, stores or projects no scientific result. Product inspectability surfaces: none. The storage record of §5.1 is operational evidence for the owner and reviewers.

## 18. Author's scope

- **Findings.** F-SC1-01 to F-SC1-07 in §13, plus Q1–Q4. No agents or tools beyond file reads, hashing and read-only Git were used.
- **Realized results.** None produced, run or reviewed. No gate evidence was prepared. I read the bound texts and the committed code. I ran no tests and no fixtures. Kernel behaviour is cited from the ratified texts and was not re-checked.
- **Variants.** One draft. On paper I compared four layouts (listed in §16) and two `TMPDIR` targets (a scope versus each cluster's own scope; I chose `scope-sockets` because one fixed target is simpler and is already bounded and inventoried). No data selected any choice.
