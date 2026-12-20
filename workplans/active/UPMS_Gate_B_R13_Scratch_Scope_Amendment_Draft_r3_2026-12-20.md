# UPMS Gate B R13 scratch scope amendment, draft r3

**Date** 20 December 2026 · **Protocol** SSDP 7.2.1 · **Author** Claude (Anthropic, Opus 5.5), drafting subagent of the integrating session · **Status** D4 interface amendment candidate with a capacity erratum. Revises r2 after GPT-6.2 Sol's delta NO-PASS. For Sol's delta review, then product owner ratification. The author cannot accept this text.

**Domain.** D4 work on R13 and B-3 Rule 4, plus one capacity erratum that the owner's Q1 direction requires. It does not reopen D3 contract 0.42. That contract places recovery copies "on their verified allocations" (§B3.5 item 5) and delegates layout (§B3.2).

**Shape, unchanged.** Each scratch mount root keeps the inherit flag clear and project ID 0. PREPARE keeps its physical sample there. At a fresh scratch generation the owner tool makes a fixed set of scope directories. It tags each one and sets its hard limits before it records any identity. Writer trees sit one level down, with their basenames unchanged.

**What r3 changes.** The owner chose Q1 (a), one cap. Section 5 gives the exact capacity erratum. Option (b) is dropped. The Q2 co-residence path is closed. Sections 6 to 13 repair F-SCR2-01 to F-SCR2-07, -09 and -10. Where a piece cannot be bound without new design, r3 holds that writer or path by name.

## 1. Bound inputs

W is `R/.dev/wt16m` at committed HEAD `c87cec4bd7bbc4fe90234fe417369e1f3fb03710`. The only commit since `afce68b` adds the round A owner-binding record. W has uncommitted Codex edits, including `ops-draft/upms-luks.sh` and `src/upms/gateb_storage.py`. Every W row and line number binds committed bytes at HEAD. All 25 rows of r1 §1 and all 12 rows of r2 §1 are carried unchanged. Sol confirmed them; their bytes are unchanged at `c87cec4`. New rows:

| Input | SHA-256 |
|---|---|
| `R/.dev/wip/i16c/scope/UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r2_2026-12-20.md` | `4b239f12845b2647c6d51ac625e930dc3b78570c8cdeae185929e06c6f968ecc` |
| `R/.dev/wip/i16c/scope/UPMS_Gate_B_R13_Scratch_Scope_Amendment_r2_Sol_Review_2026-12-20.md` | `86104e2ab3741d8f8d3ce85c94f0d305536b5ea753e37018f19592e73db25e75` |
| `R/.dev/wip/i16c/scope/OWNER-DECISION-Q1-2026-12-20.md` | `7de32e497a8a9ea3dc570b5b251bf07fed61b6017266af79ae613669c80fa0f3` |
| `W/workplans/active/UPMS_Owner_Binding_Gate_B_Round_A_2026-12-20.md` | `77b5c7e794d0eb8984f0b55c6c9c974bb99d8edcdf888c82c7290e94744c0fa8` |
| `W/workplans/active/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md` | `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b` |
| `W/workplans/active/UPMS_Gate_B_Owner_Tool_Amendment_Draft_r4_2026-12-20.md` | `737f851863eeac298e190ea3cf6efbc6f34b11e6927e58dfb2d2dea3bd96e5b5` |
| `W/workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r8_2026-12-20.md` | `2f904b80c6629d5486c8891db1ed442eaebfeafbf5b34e34804f4ddaa7c265eb` |
| `W/workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r8_2026-12-20.md` | `fb6338c2f97c92e9c9497b53f45c6cc049e57ff5ed1fcec2ffd4013c2702a326` |
| `W/workplans/active/UPMS_Owner_Ratification_Gate_B_Package_2026-12-20.md` | `5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51` |
| `src/upms/archive.py` (HEAD) | `4e9fc45b70dbb16c008d0b86a1575d344b4a1307880618428aa540eb1da98718` |
| `src/upms/gateb_storage.py` (HEAD) | `c6607ff51fd1bd426df28d922795e0aae11da5e3717b6469ac28565feedaac1d` |
| `ops-draft/upms-luks.sh` (HEAD) | `cdf03138fef109ca196acf78da3668a58dd3736fda5ea542f962cfb4de31e7cf` |
| `src/upms/gateb_b3_workload.py` (HEAD) | `d4080d5d2310641191de732dbf91a9511179aa455bf6d0e7d4857ad1d31cf2a7` |
| `src/upms/gateb_b3_helper.py` (HEAD) | `9134ecd8f1aa5534e1773085846c82c9097993198f3825a65fb54839fc8b09f6` |

Code hashes record current behaviour. They are not new code bindings. When implementation returns, every changed producer, caller, witness and manifest row is rebound (§10.4).

## 2. Authority this decision would incorporate

r2 §2 is carried verbatim. In short: ratification incorporates only R13 r7 line 136 and lines 138–152 and 154–165, as amended here. The rest of R13 r7 stays reviewed baseline. The carry sources for B-3 Rule 4, the sidecar and the staging manifest are as r2 §2 lists.

Ratification would also adopt the capacity erratum in §5. The owner's Q1 record gives the direction. It ratifies no text.

## 3. Resolved clause map

r2 §3 is carried, with these changes:

| Source | Lines | Disposition |
|---|---|---|
| D4 witness table r7 | W22b (line 288) | The refusal of a WAL link stays. Option (b) is not pursued. |
| B-3 r5 | 57–59 | Birth cwd and operands follow §11.1. "Starts from the scratch pin" becomes "is born in its held data-directory pin under `scope-verifier`". |
| B-3 r8 | 167–176 (anchor restore sampling) | Kept. Each sample also reads the entry count of `pg_wal` and `pg_wal/archive_status` through the data-directory pin, without following links. Hold above 384 entries (§5). |
| Capacity r6 | 107, 110, 193 | Replaced by §5. |
| Capacity r6 | Q8 (line 423) | Read as §5 states. |
| Capacity r6 | 115 | No writer. The co-residence path is closed (§13). |
| Owner tool at W | `check_setup_roots` (`upms-luks.sh` 1976–2019) | Successor specified in §8. |

## 4. The fixed scope mapping

### 4.1 One table

One module holds this table as a constant. The owner tool (through its pinned loader), the storage reader, the host reader, the entry, the inventory, the conflict check, the B-3 workload and helper, `archive.validate`, B-0d launch and the tests import it. A second copy is a defect.

| Role | Scope | ID | Exact children | Child creator | Admitted writers | Hard MiB | Hard KiB | Hard inodes | Capacity r6 lines |
|---|---|---:|---|---|---|---:|---:|---:|---|
| `scratch:verify` | `scope-anchor` | 11 | `anchor-data` (option (a)) | B-3 helper | anchor `initdb` (held, SC-R5-INIT), anchor postmaster | 2,688 | 2,752,512 | 93,536 | 106–108 |
| `scratch:verify` | `scope-verifier` | 12 | `<stem>.verify` (copy form) | verification copy owner (B-5b, not built) | verifier `initdb` (held), verifier postmaster | 2,816 | 2,883,584 | 95,072 | 109–111 |
| `scratch:verify` | `scope-selection` | 13 | `archive-selection` (option (a)) | B-3 helper | key holder (§11.5) | 1,216 | 1,245,184 | 16,000 | 117 |
| `scratch:verify` | `scope-sockets` | 14 | `source-socket`, `verify-socket`, `anchor-socket` (option (a)) | B-3 helper | the producers in §12 only | 60 | 61,440 | 1,000 | 114, part |
| `scratch:verify` | `scope-tmp` | 15 | none | owner tool only | none admitted (§11.2) | 4 | 4,096 | 24 | 114, part |
| `scratch:decompress` | `scope-spool` | 21 | `<stem>.staging` (copy form) | supervisor image reader (B-5b, not built) | held (§13) | 896 | 917,504 | 2,056 | 119–120 |
| `scratch:diag` | `scope-diag` | 31 | `<stem>.diag` (copy form, regular file) | supervisor diagnostic copy owner | held (§13) | 256 | 262,144 | 4,096 | 123–125 |

Every scope directory: type directory; owner and group the service account; permission bits exactly 0700; its ID with `FS_XFLAG_PROJINHERIT` set; the hard limits above; both soft limits zero. Scratch limits never change during a generation. Scratch has no exchange, no A/B IDs and no between-attempts route. Each fresh filesystem uses only never-used IDs.

Lines 112, 113, 115 and the reserves (116, 121, 126) belong to no scope. The physical proof at the mount root still charges every line.

**Scope root deduction.** Each scope root is charged once, inside its own limit: one inode and its own `st_blocks × 512` bytes. That charge is an explicit deduction. The admitted writers in a scope may use at most the limit minus the root charge. The writer lines are planning bounds. Admission uses the live project-view headroom, which already excludes the root (§9.4).

**Arithmetic.** Verify scopes: 2,688 + 2,816 + 1,216 + 60 + 4 = 6,784 MiB and 93,536 + 95,072 + 16,000 + 1,000 + 24 = 205,632 inodes. Adding lines 112 (512 / 16,000), 113 (64 / 16,000), 115 (128 / 1,024) and 116 (64 / 1,024) gives 7,552 MiB and 239,680 inodes, the line total. Decompress: 768 + 128 = 896 MiB and 8 + 2,048 = 2,056 inodes. Diag: 128 + 64 + 64 = 256 MiB and 2,048 + 1,024 + 1,024 = 4,096 inodes. Hard KiB is MiB × 1,024. These are planning sums, not fit results.

### 4.2 to 4.4

r2 §§4.2–4.4 are carried verbatim: the T-5 successor names at each root, the mount-root rule and the recovery-copy rows. One change in §4.3: the nonce publisher is the only project-0 writer, and the owner's setup and teardown checks hold on the nonce (§8).

## 5. Capacity erratum (anchor and verifier WAL)

This text is for ratification with the amendment. It follows the owner's Q1 direction: one hard project quota per cluster.

> **§4 line 107 replacement row.**
>
> `| Verify · anchor WAL | Sized replica WAL envelope with imposed pauses. A measured sub-budget inside the anchor cluster's single hard project quota, which also encloses the anchor data and temporaries lines. No WAL-only kernel limit. | 384 | 512 |`
>
> **§4 line 110 replacement row.**
>
> `| Verify · verifier WAL | Minimal WAL with a separately bounded metadata schedule. A measured sub-budget inside the verifier cluster's single hard project quota, which also encloses the verifier data and temporaries lines. No WAL-only kernel limit. | 512 | 2,048 |`
>
> **§4 line 193 replacement paragraph.**
>
> Keep this line as a measured sub-budget under the anchor cluster's hard project quota, subject to Q8. That quota is 2,688 MiB and 93,536 inodes and covers lines 106 to 108 together. No kernel limit applies to WAL alone. The sub-budget is 384 MiB and 512 inodes. Hold above 288 MiB of sampled allocated WAL. Hold above 384 sampled entries in `pg_wal` and `pg_wal/archive_status`, three quarters of 512. On a hold, send no new input, keep output draining and stop the cluster under the existing fence. Qualify the peak from the crossing sample through completed stop, including the shutdown checkpoint. That peak must be at most 384 MiB and 512 inodes. The 96 MiB between 288 and 384 MiB is the qualified overshoot allowance through stop. Qualify sharp expansion, low-fill and heavily split indexes, the longest checkpoint, the largest in-flight burst and indivisible statement, both restore boundaries, both read phases and failure through stop. Record LSN distances and actual allocated WAL peaks. Use a transient-peak observer that accounts for creation and removal between samples. If an admitted fixture exceeds 288 MiB or 384 entries at a sample, or 384 MiB or 512 inodes through stop, record a qualification failure. Then correct and requalify the schedule or resize the line. At the cluster quota, fail closed and record a qualification failure. A pause must be confirmed before it earns credit.
>
> **§4 inserted after line 193: fault containment.**
>
> The cluster quota bounds the anchor as a whole, not WAL alone. Between samples WAL can exceed 384 MiB or 512 inodes. The excess then uses the same cluster's data and temporaries headroom. The first write to fail at the quota may be a data, temporaries or WAL write. The kernel does not report which line overran. The supervisor attributes an overrun from its samples and the stop observation. An overrun it cannot attribute is a qualification failure of lines 106 to 108 together. Other projects, the mount root and other allocations keep the protection a WAL-only limit would give. Line 234 applies at the cluster quota. A failed WAL write there can make PostgreSQL panic. The crashed cluster and its residue stay charged, and the fence stays.
>
> **Verifier.** The same rule applies to the verifier at its 2,816 MiB and 95,072-inode quota, which covers lines 109 to 111. Its sampled ceilings under Q8 are 384 MiB and 1,536 entries. Its peaks through stop must be at most 512 MiB and 2,048 inodes. The full verifier restore stays held. This qualification belongs to its successor.
>
> **Q8 reading.** In Q8, "sized WAL limits backed by hard quotas" means a measured WAL sub-budget inside the enclosing cluster quota above. It does not mean a WAL-only kernel limit. The measured qualification obligations of Q8 are unchanged.

What the owner gives up, stated plainly: with no WAL-only limit, a fast burst between samples can take anchor data or temporaries headroom before the sampler sees it. The cap on the whole cluster still holds. No other writer or allocation can lose space to it.

## 6. Owner tool: order, durability and the prefix classifier

### 6.1 Fresh scratch generation

This applies to every fresh scratch generation formatted by the shared `open_all` path, from `setup` or `open`. It runs in one owner process under exclusive O and the existing scratch use exclusion.

- **S1.** Existing steps: opening intent with boot, intended generation number and filesystem UUID; mapping; format; `mount_intent`; mount; `lost+found` check; mount-root owner and mode.
- **S2.** For each scope in table order: exclusive `mkdir` at the held mount-root descriptor, mode 0700; `fchown` to the service account; read the ID's usage and limits as zero and the new directory as ID 0, flag clear and empty; recheck policy; tag (`FS_IOC_FSSETXATTR`) and read the tag back; recheck policy; set limits (`Q_SETQUOTA`) and read them back (`Q_GETQUOTA`); require usage of exactly one inode and the root's own `st_blocks × 512` bytes from `fstat` on the held descriptor. Require the mount root's `st_blocks` unchanged, or charge its growth once in the physical proof.
- **S3. Namespace and quota durability.** `fsync` each scope descriptor, then the mount-root descriptor. Then `quotactl_fd(Q_SYNC)` for project quotas on the root descriptor. Then `syncfs` on the root descriptor. Then read back again on the held descriptors: ID and flag, limits, usage. Any error or difference holds.
- **S4. Private scope rows.** Write the rows into the generation's private owner state with the existing atomic state write (temporary, file sync, rename, parent sync). Read the bytes back and compare. Each row has the §9.1 fields. The rows are bound to the boot, generation number, filesystem UUID, mapped device and opening intent. This is the first durable claim of any scope identity.
- **S5.** Existing generation publication. The existing syncs of the mount path and mapper at that edge (`upms-luks.sh` 1767–1775) stay.
- **S6.** Existing readiness publication (`upms-luks.sh` 1782–1790): write the version 2 storage record, derived from the private rows, then read it back. The existing `replace_file` syncs file and parent.
- **S7.** Ready marker, last.

Policy is rechecked before each quota effect, as owner-tool r4 §3 requires. A violation takes the existing refusal and incident routes. The post-seal hold on `open` is unchanged.

### 6.2 Classifier for a present current-boot generation

These rows apply only to a present generation under verification: current boot, mapping and mount present. Other states keep D2 r2 §B7.4 exactly:
- A durable interrupted close is classified first and keeps its exact scope.
- An interrupted opening of the current boot with verified mapping absence accounts `abandoned-open`.
- An earlier-boot generation follows the earlier-boot row. `restart` is accounted only at a later boot on verified absence.

| Last durable step | `setup` or `open` (authorized) | `status` |
|---|---|---|
| S1–S3 effects, S4 not durable | Hold `scratch_scope_unproved`. This is D2 r2's current-boot "identified incomplete" cell. | Reports held. |
| S4 durable, S5 not | If every scope verifies (§9.3) and passes the empty-scope check (§7.1), roll forward to S5 under the existing exact-prefix rules. Otherwise hold. | Reports absent readiness, held. No step. |
| S5 durable, S6 not | Same check, then roll forward to S6. | Same. |
| S6 durable, S7 not | Same check, plus record-to-rows equality (§9.2), then S7. | Same. |
| S6 readback ambiguous or differs | Hold. | Reports held. |
| S7 durable | Readiness is adopted only after §7.2. | Verifies read-only (§9.4) and reports. |

Roll-forward happens only in authorized `setup` or `open`. `status` grants no open, publication or repair, as owner-tool r4 §4 states. It reports an unpublished prefix as absent or held, even when its private rows verify.

This binds the fail-closed classifier within owner-tool r4 §2 ("Hold if the ordering is unproved") and D2 r2 §B7.4 line 78. It needs no D2 or owner-tool text change.

**Dependency.** The F-RB1-01 repair stays a dependency. The preflight at `upms-luks.sh` 981–1010 keeps the earlier-boot exposure defect from Claude's B1 review. Installed `setup` and `open` stay held until that repair binds.

### 6.3 Exits and accounting

r2 §5.2's exit and accounting text is carried: `abandoned-open` only on D2 r2's exact condition; `restart` at a later boot only after verified mapping absence; copy disposition separate under 0.42 §B4.4. Never reset counters, recalculate usage, change a limit, retag, reformat or remove a scope to make progress.

## 7. Scratch adoption walk

This applies to scratch scopes only. The instance walk is unchanged. The ordinary launch and inventory sidecar checks (sidecar r2–r5) stay as they are. They are not adoption. The instance F-RB1-06 disposition stays separate.

### 7.1 Before readiness was ever published

No writer can have run. For a roll-forward from S4, S5 or S6, each scope must hold no entry. Its usage from `Q_GETQUOTA` must equal the recorded root charge exactly. Any entry or extra charge holds `scratch_scope_unproved`.

### 7.2 Adopted readiness

`setup` or `open` that finds S7 durable and would rely on it runs this walk first:
1. Hold exclusive O and the scratch use exclusion. The existing last-use census must show no live writer and no descriptor into the allocation other than the owner's pins.
2. `syncfs` on the root descriptor, so delayed allocation is settled.
3. From each held scope pin, walk depth first by name. `fstatat` each name without following links before any open.
4. Directory: open with `O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC`. Same object as the `fstatat` result. ID equal to the scope's, inherit flag set, `st_dev` equal to the generation device, descriptor mount ID equal to the root pin's. Link count equal to 2 plus its subdirectories.
5. Regular file: open with `O_RDONLY | O_NOFOLLOW | O_NONBLOCK | O_CLOEXEC`. Same object, same ID, device and mount ID. Link count exactly 1.
6. Any other type (socket, FIFO, character or block device, symbolic link): hold `scratch_adoption_unattributed`. Do not open it. Do not remove it.
7. The sum of `st_blocks × 512` over every entry and the root, and the entry count plus one, must equal the project's usage from `Q_GETQUOTA`. A difference holds. It may be an open-deleted file, a reservation or a hidden alias.
8. At each scope root apply §4.2 and the copy grammar. Deeper names are attributed by steps 4 to 7.

`status` may run steps 3 to 8 read-only. It uses project-view `fstatvfs` usage in place of `Q_GETQUOTA` and skips `syncfs`. It reports a difference as unproved. It never adopts, publishes or removes.

A surviving postmaster socket therefore blocks adoption. That generation leaves only by the §6.3 exits.

## 8. Setup and teardown checker

`check_setup_roots` (`upms-luks.sh` 1976–2019) gets an equivalent successor at the same authority boundary. Teardown consumes it before it withdraws readiness or deletes backing files. Enrollment `authorize` and `activate` reach it through `first_scope` (`upms-luks.sh` 1872–1875). For each scratch allocation with a mounted current generation:
- The root names must be exactly `lost+found` plus that allocation's scopes. A nonce or nonce temporary holds. Any other name holds.
- Each scope is opened by fixed name from the root descriptor with the existing directory flags. Its inode, inode generation, ID, flag, UID, GID and mode must equal the private row. It must be empty. Its usage from `Q_GETQUOTA` must equal the root charge.
- With `first`, each scope must also be the same object as the owner's held setup pin for it. The owner's pin set gains the scope pins.
- A generation without durable private rows holds here.
- A missing or unknown scope, any entry in a scope, or a retained copy holds before any teardown effect.

The existing enrolled, later or retired, and post-seal gates stay. The scope pins are owner descriptors. They enter the existing close accounting before unmount and the last-use census.

A crash during S2 or S3 in a disposable setup therefore leaves a held mounted generation. It leaves by the §6.3 exits.

## 9. Storage record version 2 and reads

### 9.1 Grammar

- **File.** `generation-storage-v2.json` in the owner's public directory, replacing the v1 name in `gateb_storage.RECORD`. Teardown's removal list (`upms-luks.sh` 2101) covers it.
- **Bytes.** Canonical: `gateb_storage.encode` (sorted keys, separators `,` and `:`, no NaN, one trailing newline). The reader requires `raw == encode(document)`.
- **Top level.** Keys exactly `version`, `boot`, `fixture`, `generations`. `version` is the integer 2. `generations` is a list in the exact `expected` order, one entry per allocation.
- **Entry.** The v1 key set exactly. The v1 checks of mapping, formatter, format argv, superblock and geometry are kept.
- **Instance `projects`.** The v1 rows and checks, unchanged.
- **Scratch `projects`.** An object whose keys are exactly that allocation's scope names in §4.1. Each row has exactly the keys `id`, `hard_kib`, `hard_inodes`, `root_bytes`, `root_inodes`, `inode`, `inode_generation`, `uid`, `gid`, `mode`. All are integers. `id`, `hard_kib` and `hard_inodes` equal the table. `root_bytes` is the S2 root charge in bytes: positive and a multiple of 4,096. `root_inodes` is 1. `inode` is positive. `inode_generation` is in 0 to 2^32 − 1. `uid` and `gid` are the service account's. `mode` is 448 (permission bits 0700).

`root_bytes` and `root_inodes` are the provisioning charge only. Fresh headroom is never read from the record. It comes from the live project view (§9.4).

### 9.2 Join

The owner derives the public record from the private rows. Before S7, and at every readiness check (`upms-luks.sh` 1863–1866), it requires the public bytes to equal the bytes derived from private state. Both bind the same boot, generation number and filesystem UUID. Readers see only the public record and check it against kernel facts.

### 9.3 Readers and consumers

- `gateb_storage.load_record` accepts version 2 only. A v1 record is refused.
- An absent or refused record makes the quota-backed path unproved: PREPARE, scope pins and every quota-backed writer hold (`HostUnknown`).
- Legacy readiness and the restricted `owner_policy` and `disposition_only` paths keep their own behaviour. They open no scope pin.
- `gateb_host.bind_storage` carries the scope rows into the current-generation record.
- `_Entry._bind` uses them for scope pins (§10).
- Owner `status` verifies and reports. `authorize` and `activate` require the v2 record, the join and §8 before any effect.

### 9.4 Allowed reads outside setup and open

`status`, the entry and the supervisor may use only:
- `openat` with `O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC` from a held descriptor, and `O_RDONLY | O_NOFOLLOW | O_NONBLOCK | O_CLOEXEC` for regular files in §7.2;
- `fstat` and `fstatat` without following links;
- `FS_IOC_FSGETXATTR`;
- `FS_IOC_GETVERSION` for the inode generation (`gateb_host.directory_object_witness`, lines 623–634);
- the descriptor mount ID from `fdinfo` and the existing `mountinfo` topology check;
- `EXT4_IOC_GETFSUUID` as used today;
- `fstatvfs` on a held scope descriptor for the project view, and on the held mount-root descriptor for the physical view;
- unprivileged `Q_XGETQSTATV` for active accounting and enforcement.

No `Q_GETQUOTA`, no `Q_SETQUOTA`, no write and no `tempfile` call. Privileged limit reads stay at setup and open (D-B0d-3 option (i)).

At each §B5 boundary and before each writer:
- the project view's `f_blocks × f_frsize` and `f_files` must equal the bound limits in verified units;
- each limit must be positive and below the bound mounted totals;
- check block headroom (`f_bavail × f_frsize`) and inode headroom (`f_favail`) separately against that scope's incremental demand through its worst authorized stop, including open-deleted and delayed-allocation charges;
- the physical proof at the mount root must also pass.

A view that cannot discriminate holds until the owner's option (ii) observer binds.

### 9.5 Identity

r2 §6.2 is carried: real descriptors, the full identity check, the existing `mountinfo` refusal of second mounts and submounts, and the continuity witness (filesystem UUID, generation number, boot, inode, inode generation, ID). Scope pins are never model `Directory` observations.

## 10. Entry and launch pins: the scratch specialization of retained Rule 2

B-0d r8 §5 (lines 103–111) commissions the new pin producer, launcher and glue rebindings and a revised R13 interface. B-0d r8 line 95 retains Rule 2. This section binds the exact scratch specialization of that rule. It changes no lock, lifetime, mount or first-access rule. So it needs no B-0d text.

### 10.1 Descendant pins

- Allocation locks stay keyed by the original roles. `gateb_b0d_lock.allocation` is unchanged. Scope and child names never become lock targets.
- The canonical allocation pin stays the role pin. For scratch it is the mount root, with ID 0 and the flag clear. PREPARE's physical read stays on it.
- Launch gains one closed set of descendant pins, fixed by §4.1: each (role, scope), and each (role, scope, child) for the exact children. Each descendant's path equals its parent pin's path plus the fixed name. It is opened by that name from the held parent pin and must be the same object. Scopes pass §9.5. Children pass the existing B-3 child checks under their scope pin.
- The entry opens scope pins only on the readiness-bound `_bind` path, into the same descriptor session. Paths without a marker open none, as r2 §7 states.

### 10.2 Operands

Every operand except the socket address is derived as today: `os.path.relpath` from the birth-cwd pin to a reachable pin (`gateb_b0d_launch.py` 176). The reachable set now includes the descendant pins. A birth cwd may be a descendant pin. The held cwd, last-use census and post-launch first-access check cover descendant pins as they cover role pins.

### 10.3 Connections

- **Child libpq clients** (`pg_dump`, connected `pg_restore`): §11.3 chain checks and the existing peer check run immediately before birth.
- **In-process libpq** (`launcher.connect`, for example the checkpoint session at `archive.py` 1240): the same chain checks and peer check run immediately before connect. After connect, `SO_PEERCRED` on the connection's socket must give the postmaster's PID and the service UID.
- **Selection streaming** (`selection-event`, `selection-tombstone`: `pg_restore -f -` reading the dump from the selection descriptor) opens no connection. It takes no socket operand.

### 10.4 Callers to rebind

Each of these is rebound with its witness and manifest row when implementation returns:
- `gateb_b0d_launch.py`: pin checks, descendant set, `Supervisor` admission;
- `gateb_b3_glue.py`: birth, post-birth and `observed_cwd` checks;
- `gateb_b3_workload.py`: the `PostgresEndpoint` direct-parent checks at 224–237 (the data and verification pins sit under their scope pins, not the role pin); `launch_inputs` cwd and operand rules (§11.1);
- `gateb_b3_helper.py`: creation (around line 194) and `prepare_selection` (682–698);
- `archive.py`: `validate` (1068–1075) and its consumers (§11.5);
- `gateb_recovery.py`, `gateb_entry.py`, `gateb_host.py`, `gateb_storage.py`, `upms-luks.sh` as §§8, 9 and 14 state.

## 11. B-3 placement clause

### 11.1 Birth cwd, operands and temp, per operation

The rule: every program that acts on an existing cluster directory is born in that directory's held pin, with `-D .`. PostgreSQL's only cwd change is to its data directory, which is then the birth cwd. So each relative operand resolves to the same object at birth and at every later use.

| Operations | Birth cwd (held pin) | Operands | Later cwd | `TMPDIR` |
|---|---|---|---|---|
| `source`, `source-config` | `live` (the source data directory) | `-D .` as today; `hba_file` = relpath to `scope-sockets/source-socket/pg_hba.conf` | same object | relpath to `scope-tmp` |
| `source-clean-*` (`pg_controldata`) | `live` | `.` | none | relpath to `scope-tmp` |
| `anchor`, `verify` postmasters | `anchor-data` / `<stem>.verify` | `-D .`; `config_file=postgresql.conf`; `data_directory=.`; `hba_file=../../scope-sockets/<dir>/pg_hba.conf` | same object | `../../scope-tmp` |
| `anchor-config`, `verify-config-*` (`postgres -C`) | the data-directory pin | as the postmaster row | same object | `../../scope-tmp` |
| `anchor-clean-*`, `verify-clean-*` (`pg_controldata`) | the data-directory pin | `.` | none | `../../scope-tmp` |
| `anchor-init`, `verify-init` | the empty data-directory pin, made by its creator | `-D .` and the existing options | held: SC-R5-INIT | `../../scope-tmp` |
| `pg_dump`, connected `pg_restore`, selection streaming | `scope-tmp` | libpq host = the absolute socket directory (§11.3), where connected | none | `.` |
| `verify-restore` | held (unchanged) | — | — | — |

**initdb.** Both initializers stay held under SC-R5-INIT. The capacity Q7 proof of every program `initdb` starts and its first file access must also show those programs keep the birth cwd. Until then they stay held. This adds no new open item.

**No cwd change elsewhere.** D4 proves from the pinned PostgreSQL 16.15 sources that `pg_dump`, `pg_restore`, `pg_controldata` and `postgres -C` make no `chdir`, and that the postmaster's only `chdir` targets its data directory. The existing post-launch cwd witness checks it: the process cwd must be the birth pin. A mismatch holds.

**Executor spill.** `temp_tablespaces` stays empty. PostgreSQL's executor spill (`base/pgsql_tmp`) stays inside the data directory, in its cluster's project, charged to line 108 or line 111. It never uses `TMPDIR`.

### 11.2 The temp sink

`scope-tmp` is the only `TMPDIR` target. No temp writer is admitted. The sink exists so that an unexpected consumer writes into a bounded, inventoried scope, not outside the allocation. It must be empty at every inventory and last-use check. Any entry holds. Its 4 MiB and 24-inode limit stops such a write without touching another scope.

**Supervisor comparison, read-only.** Before birth, the supervisor resolves each relative operand, including `TMPDIR`, one component at a time from the held birth-cwd descriptor. It uses `openat` with `O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC`. The final descriptor must be the same object as the target pin. The supervisor and helper make no `tempfile` call on the attempt path. There is no write probe. D4 checks the absence of `tempfile` calls statically and by test.

### 11.3 Socket address

r2 §8.2 is carried: the absolute socket directory comes from the held mount-root pin's path, plus `scope-sockets`, plus the socket-directory basename. The visible chain is revalidated level by level immediately before each birth and each in-process connect (§10.3). The complete socket pathname, including `.s.PGSQL.<port>`, must be at most 107 encoded bytes. The lock pathname is checked too.

### 11.4 Creation

The helper creates the three socket directories and `anchor-data` under their scope pins, and `archive-selection` under `scope-selection`. It uses the existing exclusive `mkdir`, mode 0700, exclusion and hold rules. Each new directory inherits its scope's ID and flag from the kernel. The helper reads both back on a real directory descriptor before first use. Writers never tag.

### 11.5 Archive selection join

- `archive.validate` (1068–1075) requires `workdir` to equal the `scope-selection` pin's path plus `archive-selection`. Any other path refuses.
- `prepare_selection` (`gateb_b3_helper.py` 682–698) compares the received descriptor with `archive-selection` opened from the `scope-selection` pin. It requires the same mount ID as that pin and the scope's ID from `FS_IOC_FSGETXATTR`. It returns that path.
- `_validate` writes the compressed intermediate and extracted parts only through `launcher.selection_fd` (`archive.py` 1078–1136). It never uses the path to write.
- Every downstream reader uses that same descriptor: part rereads (`archive.py` 735–755), selection streaming (957) and the dump feed for connected restore. A reader whose descriptor differs from `launcher.selection_fd` refuses, as line 738 does today.

## 12. Line 114 producers

These are the only producers in `scope-sockets`. Each is bounded before its effect:

| Producer | Live output | Failed output | Bound |
|---|---|---|---|
| Helper, per socket directory | the directory; one `pg_hba.conf` | a partial `pg_hba.conf` | The helper writes the fixed file once, before the postmaster's birth, as a bounded byte stream of at most 4 KiB. It then never writes there again. |
| Each postmaster, in its own socket directory | one socket inode; one lock file | a stale socket or lock after a crash | PostgreSQL 16.15 creates the lock with `O_EXCL` and replaces only a stale lock, so at most one lock file exists at a time. It removes an old socket before `bind`, so at most one socket exists. The lock file is one block. |

Bound: 1 scope root + 3 directories + 3 `pg_hba.conf` + 3 sockets + 3 lock files = 13 inodes. Blocks: 4 directory blocks + 3 file blocks + 3 lock blocks = 10 blocks, 40 KiB. Writes are serialized per directory: the helper finishes before the postmaster starts. Postmasters use separate directories.

Line 114 also names controls and registrations. The ratified text has no such writer on `scratch:verify`. Any control or registration writer there holds (§13).

The 60 MiB / 1,000-inode limit keeps line 114's total. It exceeds the bound above by a wide margin. That margin is headroom inside line 114, not credit for any other writer. The scope's hard limit is the guard that protects other scopes before the effect. The inventory check only detects an extra entry after the fact, and then holds.

`scope-tmp` has no admitted producer (§11.2). Its 4 MiB / 24 inodes is line 114's remainder after `scope-sockets`.

## 13. Unplaced writers, serialization and the closed residue path

- **Q3 hold, narrowed.** On the three scratch allocations only, hold any writer that no §4.1 scope or child admits. That includes the line 112 image-restore payload publisher and any independent scratch key or log copy (line 113). It does not touch writers this text assigns, or operations outside scratch. Lines 112–113 keep their physical budget. Before such a writer is admitted, a successor must give its scope, its actual-writer trace and its failure path.
- **Archive trace.** Capacity r6 lines 133–151 charge the sealed key part and framed log to line 117. W writes them through the selection descriptor (§11.5). Unwrapped keys and log verification stay in process (`archive.py` 735–755, 1333–1336). Restored SQL data, including wrapped-key rows, is charged to the anchor cluster's lines. This trace supports placement only.
- **Spool and diag.** Their writers stay held until B-5b binds each path, plus either a narrower per-worker budget in code or a serialization proof covering registrations, replacements, temporary output, children's output and residue. A common supervisor process is not such a proof.
- **Line 115, closed.** No residue co-residence credit is granted in any scope. Any entry left in `scope-verifier` by an earlier attempt makes the next verifier admission fail its fit check and hold. Line 115 stays in the physical proof with no writer. A future co-residence route needs a bound legal survivor, positive immutability of the old tree and an exact fresh admission. That is new design, not part of this decision.

## 14. Inventory and conflicts

r2 §9 is carried verbatim: inventory at every mount root and scope root, `Copy.scope`, unchanged basename validation, the two-way conflict rule and table-driven reconstruction.

## 15. Faults during an attempt

r2 §11 is carried: unproved preflight, a verified mismatch at a §B5 boundary, an admitted writer at its hard limit, and an injected `ENOSPC` with capacity proved are distinct. One addition: an anchor or verifier quota hit is attributed by §5. An unattributed hit is a qualification failure of the cluster's lines together. No owner mutation happens inside an attempt. This adds no incident type.

## 16. Migration

r2 §12 is carried, with two changes:
- An absent v2 record makes the quota-backed path unproved (§9.3). A v1 record is refused.
- Same-boot generations without durable private rows hold under §6.2. D-OT-2 applies: no retrofit and no retagging.

No host observation was made. The statement that no installed generation exists rests on the recorded installed-route hold.

## 17. D4 acceptance tests

Every negative starts from a passing control and changes one condition. It asserts the exact refusal, the earliest blocked effect, the surviving records and the fence. Each guard has a reachable single-edit mutant that a test kills. Redundant checks get separate controls. Equivalent mutants are explained. Fixture ioctl and quota doubles prove control flow only. They cannot qualify kernel behaviour or crash durability.

| # | Area | Required evidence |
|---|---|---|
| T1a | `setup` cuts | For each scratch role, cut before and after each effect: `mkdir`, `fchown`, tag, limit write, each readback, each S3 sync, S4 write, rename and parent sync, S5, S6, S7. Assert the exact durable state and the next `setup` result per §6.2. |
| T1b | `open` cuts | The same cuts on boot `open`. |
| T1c | `status` after each cut | Reports only. No step, publication or repair, including when S4 rows verify. |
| T2 | Classifier | Exact roll-forward; partial rows; swapped rows between roles; mixed roles; rows with the wrong boot, UUID, device or intent; torn or differing S6 readback; pending close classified first; abandoned opening with verified absence; mapped current; earlier boot present, absent and ambiguous. The missing-rows hold applies only to a present generation. |
| T3a | Preflight reboot witness | The F-RB1-01 earlier-boot incident, before any scope effect. Kept as a dependency test. |
| T3b | Same-boot policy | Violation injected before each tag and each limit write. The existing refusal. |
| T4 | Record and consumers | v2 negatives: non-canonical bytes, extra or missing key, version 1 or 3, wrong cardinality, wrong unit, wrong root charge, private/public mismatch, absent record. Consumers: `load_record`, `bind_storage`, `_bind`, PREPARE, owner `status`, `authorize`, `activate`, launch admission. The `owner_policy` and `disposition_only` branches open no scope pin and keep their behaviour. |
| T5 | Identity and read allowlist | r2 T5 cases. A fixture syscall trace shows `status`, entry and supervisor use only §9.4 reads: no `Q_GETQUOTA`, no write, no `tempfile`. |
| T6 | Fit | r2 T6 cases, plus the scope root deduction. |
| T7 | Adoption | §7.1: any entry or extra charge before readiness holds. §7.2: directories and files pass; a socket, FIFO, device or symbolic link holds without being opened; a file with two links; a usage difference; a wrong mount ID; a subdirectory with the flag cleared; a file with another ID. `status` reports and changes nothing. |
| T8 | Inventory and owner checker | r2 T8 cases. §8: a disposable positive; a populated scope refuses before any teardown effect; nonce; missing scope; extra name; a prefix without rows; `authorize` and `activate` through `first_scope`. |
| T9 | Conflicts | r2 T9 cases. |
| T10 | Option (a) and archive join | r2 T10 cases. `archive.validate` refuses any other workdir. `prepare_selection` refuses a same-name directory under the mount root or another scope. Part rereads, streaming and restore feed use the verified descriptor; a different descriptor refuses. |
| T11 | Launch | For each §11.1 row: actual argv, env, birth cwd and post-launch cwd. `TMPDIR` and every relative operand resolve to the target pin from the birth cwd and from the post-launch cwd. No temp fallback: with `scope-tmp` full or replaced, nothing is written outside it and the operation holds. A replaced config or socket directory refuses before birth. Descendant pins come from role pins. Endpoint parent checks use scope pins. In-process connections run the chain and peer checks. |
| T12 | Socket length | On the generated server operand and the client host, for each route: the full socket name at 107 encoded bytes passes; 108 refuses before birth or connect. The lock name is checked. |
| T13 | Closed residue | An entry left in `scope-verifier` holds the next verifier admission. A fresh empty scope passes. |
| T14 | Fault classes | The §15 cases, each with its own record, the fence kept, and positive drain and stopped state wherever an admitted failure requires them. |
| T15 | Kernel-backed (separately authorized) | Real socket birth, then the adoption hold; block and inode exhaustion per scope; same-project publication; `EXDEV` across mismatched inheriting parents; other scopes progressing; physical mount-root view against scope views; S3 and S4 crash durability; the §12 bound; the §5 WAL sub-budget through stop. Measure real project and physical observations and cross-scope isolation. |

## 18. Owner decisions

**Q1 · Decided: (a), one cap.** The owner's record directs it. Ratification adopts the §5 erratum text. Option (b) is not pursued.

**Q2 · Closed in this decision.** No residue co-residence path (§13). It is not an open question.

**Q3 · Unplaced scratch writers.** Hold, on scratch only, every writer that no §4.1 scope or child admits, including line 112–113 writers (§13).
*Recommend yes.* The ratified text has no such writer active.

**Q4 · Split line 114.** `scope-sockets` 60 MiB / 1,000 inodes and `scope-tmp` 4 MiB / 24 inodes.
*Recommend yes.* §11 fixes the cwd at each use. §12 names and bounds every producer. The split keeps line 114's total.

**Consequences to accept with ratification.**
- A surviving socket or other special inode blocks adoption of a ready scratch generation until a lawful exit.
- A crash during scope creation leaves a held generation until a later-boot restart.
- These are fail-closed by design.

## 19. Change map

| Finding | Disposition | Where |
|---|---|---|
| SC-B1-1 (carried) | Repaired, pending ratification: two-level layout, writers under tagged scopes, mount root clear | §§4, 6–12 |
| F-SCR1-01 (carried) | Owner decided (a). Exact erratum text for lines 107, 110 and 193, with an inserted fault-containment paragraph and the Q8 reading. Byte and inode sub-budgets, bounded overshoot through stop, retained 288 MiB ceiling. Option (b) dropped. | §5, Q1 |
| F-SCR2-01 | Repaired: S1–S7 order, with namespace and quota durability (S3) before private rows (S4). Readbacks after each sync. Cut table by command. Roll-forward only in authorized `setup` or `open`. `status` only reports. Close priority, abandoned-open and earlier-boot rows kept. Rule scoped to a present generation. F-RB1-01 kept as a dependency. | §6 |
| F-SCR2-02 | Repaired: explicit scratch-only adoption walk with no-follow descriptors, project, flag, device and mount checks, link counts and an exact usage reconciliation. It holds on special inodes. Sidecar checks and the instance disposition stay separate. | §7 |
| F-SCR2-03 | Repaired: birth cwd is the data-directory pin with `-D .`, so every operand resolves the same before and after PostgreSQL's `chdir`. Read-only supervisor comparison. No `tempfile` or write probe. Executor spill stays in the cluster project. `initdb` stays under SC-R5-INIT. | §11.1–11.2 |
| F-SCR2-04 | Repaired: §10 is bound as the scratch specialization of retained Rule 2 under B-0d r8 §5. Original pins, locks, held cwd, census and first-access checks are kept. Exact operands for config probes. Connected restore separated from selection streaming. Chain checks extended to in-process libpq. Callers listed, including the endpoint direct-parent check. | §10 |
| F-SCR2-05 | Repaired: successor checker at the original boundary. Exact scope identity, empty contents, holds on nonce, unknown or missing scope and retained copy, before any teardown effect. Scope descriptors in close and last-use accounting. | §8, T8 |
| F-SCR2-06 | Repaired: archive entry, returned path, descriptor and downstream readers joined to the scoped selection. Q3 narrowed to unplaced scratch writers. Spool and diag stay held. | §§11.5, 13, Q3 |
| F-SCR2-07 | Repaired: canonical v2 grammar, units, order and cardinality; private-to-public join; v1 refused; absent record unproved for the quota-backed path; legacy and restricted paths unchanged; explicit read allowlist including `FS_IOC_GETVERSION`, `fdinfo` mount ID and `fstatvfs`; provisioning charge separated from headroom; owner consumers tested. | §9, T4–T5 |
| F-SCR2-08 | Closed by the owner's choice of (a). W22b's refusal of a WAL link stays. The verifier's WAL guarantee is stated. Measured qualification obligations are kept. | §5, §3 |
| F-SCR2-09 | Repaired: every line 114 producer is named and bounded. Controls and registrations are held. Each scope root is debited once with an explicit deduction. The 60/4 split is justified. The Q2 co-residence path is closed and the verifier scope is 2,816 MiB / 95,072 inodes. | §§4.1, 12, 13 |
| F-SCR2-10 | Repaired: tests split as Sol lists. T1 by command, T3 into preflight and same-boot cuts, T4–T7 extended, T8 and T10 extended to the checker and archive join, T11–T12 on real operands and full names, T13 bound to the closed path, T14 with drain and stop, T15 separate. | §17 |

Rebutted: none.

## 20. Holds, non-goals and reopen triggers

**Held by name in this text:**
- `anchor-init` and `verify-init` (SC-R5-INIT);
- `verify-restore`;
- line 112–113 scratch writers, scratch control and registration writers;
- spool and diag writers;
- line 115 co-residence;
- any view that cannot discriminate;
- installed `setup` and `open` until F-RB1-01 binds.

**Non-goals:**
- any installed authority;
- lifting the B1, verifier restore, SC-R5-INIT or READER holds;
- any change to instance layout or A/B exchange.

**Reopen this amendment if:**
- the owner answers no to Q3 or Q4;
- a successor places a new writer on scratch;
- the kernel fixture shows a non-discriminating view, an `EXDEV` in a B-3 flow, or a §12 bound exceeded;
- a PostgreSQL program is shown to change cwd other than to its data directory.

## 21. Author's scope

- **Findings.** Beyond Sol's: the S6 record at HEAD is already derived from private state and compared at each readiness check (`upms-luks.sh` 1863–1866). §9.2 reuses that join. Enrollment `authorize` and `activate` reach `check_setup_roots` through `first_scope`, so §8 covers them. The HEAD postmaster birth cwd is the scratch root, with `TMPDIR` relative to it. After PostgreSQL's `chdir`, that path resolves inside the data directory. §11.1 removes that mismatch. No agents were launched. I used only file reads, hashing and read-only Git.
- **Realized results.** None produced, run or reviewed. No gate evidence was prepared. Kernel and PostgreSQL behaviour is cited from Sol's review, the ratified texts and the committed code. I did not run it.
- **Variants.** One revision, following r2. The paper choices are: birth in the data-directory pin, instead of rederiving operands across a cwd change; an empty-scope check before readiness plus a full walk at adoption; and closing line 115 instead of designing co-residence. Review findings, the owner's Q1 direction and the integrator's steer selected them. No data selected them.

Realized-record statement: none material, because this text places operational scratch trees and sets their limits. No product inspectability surface.
