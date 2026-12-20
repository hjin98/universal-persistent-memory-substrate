# UPMS pilot profile 0.60: Gate B capacity amendment, draft r1

**Date** 19 December 2026 · **Protocol** SSDP 7.2.1 · **Author** Claude (Anthropic, Opus 5.5, the integrating session) · **Status** PROPOSED. A candidate for cross-family review (GPT-6.2 Sol) and owner ratification. It binds nothing until the owner ratifies it.

R is the repository root. All paths are relative to it.

## 1. Why this amendment

Ratified 0.42 §B5.3 says: "The profile states independent admission bounds on instance bytes and instance object count (payload files, relations), and a measured failure-state amplification." Pilot profile 0.60 §3.4 states only D-127's 64 GiB data-directory allocation. It states no Gate B admission bound. Three places need one:

- Successor workplan candidate 2, B-3 row: "prove the profile envelope, per-role blocks/inodes, failure amplification and ledger reserve" (witness W26, at B-3/B-5b and L3).
- Producer contracts r8 §1.1: the full 0.42 §B5 bound at READER authorization, at B-5b and L3.
- The source no-spill clarifications (point 3): a full capture at the admitted object-count bound, at B-5b and L3.

The cross-family review `UPMS_Gate_B_B0d_R3_and_B3_Glue_R2_Claude_Review_2026-12-19.md` raised this as SC-R-1. The owner moved point 3 to B-5b/L3 and asked for this amendment (`UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_Clarifications_2026-12-19.md`).

This amendment adds a Gate B capacity section to the profile. It changes no other profile row. A later full profile revision should carry it.

## 2. What "migration" and "data directory contents" mean here

- A Gate B **migration** is an in-place upgrade of the live UPMS instance to a corrected build: capture a sealed image of the live data, verify the image in separate scratch, build the upgraded stage from it, exchange, and keep the original until it may be removed (0.42 §B3, §B6.3 and OD-5).
- **Data directory contents** (L, below) is everything under the live role at the moment an attempt is admitted: the PostgreSQL data directory including `pg_wal`, the payload store and every other file there. It is not the same as D-127's 64 GiB, which is the room reserved for the data directory to grow into during normal running, including local backups and a reserve. Gate B checks what is there when a migration starts, against the bounds below, every time.

## 3. Facts it starts from

| Fact | Source |
|---|---|
| The first Gate B profile admits only a LUKS2-protected instance. | 0.42 §B0.4 |
| Allocation sizes as provisioned by the owner tool: `instance` 8 GiB; `scratch:verify` 8 GiB; `scratch:decompress` 4 GiB; `scratch:diag` 4 GiB. These were a first working size in owner tool revision 4 (16 December 2026), chosen by an agent, not derived from D-127 or a measurement. | `ops-draft/upms-luks.sh`, `SIZES` |
| Each allocation is ext4, made with `mkfs.ext4 -m 0` and the default inode ratio (16 KiB per inode): about 524,288 inodes for 8 GiB and 262,144 for 4 GiB. | `ops-draft/upms-luks.sh`; mke2fs defaults |
| Co-resident on `instance`, each counted once in the worst case: live, stage, image and working copy, forensic guard, retained original, ordinary archive if resident, custody records. | 0.42 §B5.3 |
| Verification restores the whole verification cluster, its key store and payload store into `scratch:verify`, outside `instance`. | 0.42 §B3.2 |
| The source postmaster never spills; `work_mem` and `hash_mem_multiplier` are fixed at launch. | Source no-spill decision and clarifications |
| The host also has a larger mechanical disk, `/mnt/data`. The owner noted it is slow and is not used for this profile. | Owner, 19 December 2026 |

## 4. Definitions

- **L**: data directory contents at admission (section 2), in allocated blocks × block size, not apparent size.
- **N**: inodes under the live role at admission (files, directories and links).
- **R**: relations with a storage file in the source cluster (`pg_class.relfilenode <> 0`).
- **P**: objects in the payload store.
- **I**: the size of the sealed capture image. It is compressed and encrypted, so normally I < L; the estimate below uses I ≤ L.
- **k_I** (instance multiple): the measured worst case, over every attempt phase and every failure state, of the blocks in use on `instance` divided by L. **k_V** and **k_D** are the same for `scratch:verify` and `scratch:decompress`. **m_I** is the same in inodes on `instance`, divided by N.
- **A_x**: the usable blocks of allocation x after ext4 overhead, read from `statvfs` at provisioning (`f_blocks × f_frsize`), with zero reserved blocks.
- **Reserve**: the ledger reserve (0.42 §B5.2, producer contracts r8 §1.1) plus 64 MiB of free blocks and 1,024 free inodes per allocation, which no writer may plan to use.

## 5. Estimated multiple, item by item

This is an estimate, not a measurement. B-3 and B-5b measure the real value (section 6.2).

| On `instance` | Before exchange | After exchange |
|---|---|---|
| Old data (live before exchange; retained original after) | L | L |
| Upgraded stage (live after exchange); allow 20 % growth for new indexes | 1.2 L | 1.2 L |
| Sealed capture image | I | I |
| Working copy of the image, while present | I | I |
| Forensic guard, only after a failed attempt (in place of a successful stage's growth) | (counted in the failure margin) | — |
| Ordinary archive, if resident | I | I |
| Custody records | small | small |

With I ≤ L the worst case is about 2.2 L + 3 I ≤ 5.2 L. With a typical compression of one half it is about 3.7 L. **Estimate: k_I = 5** for setting the first bound. On `scratch:verify` the restored cluster is about L plus `pg_wal` (at most 1 GiB at the default `max_wal_size`): k_V ≈ 1 plus 1 GiB. On `scratch:decompress` the uncompressed stream is at most about L: k_D ≈ 1. Inodes: two full data directories on `instance`, so m_I ≈ 2.

## 6. The proposed binding

### 6.1 Admission bounds

An instance is admitted to a Gate B attempt only if all of these hold. Any failure refuses the attempt before PREPARE, as an ordinary bounded refusal, and changes nothing.

| Bound | Proposed value | Why |
|---|---|---|
| L ≤ L_max | **1 GiB** | `instance` has about 7.8 GiB usable. 7.8 GiB ÷ k_I 5 ≈ 1.56 GiB; 1 GiB leaves about one third as margin. `scratch:verify` then needs about 2 GiB of 8 and `scratch:decompress` about 1 GiB of 4. |
| N ≤ N_max | **150,000** | `instance` has about 524,000 inodes; two data directories need 2N, leaving a wide margin. |
| R ≤ R_max | **5,000** | A separate check on catalog size: each relation has several files, and source query memory grows with the catalog. |
| P ≤ P_max | **100,000** | Payload objects are files in the live role and in the restored payload store. Kept below N_max so the data directory's own files also fit. |

These are proposed defaults chosen by Claude. They are not measured.

### 6.2 Measured amplification

1. At B-3 and B-5b, fixture runs measure k_I, k_V, k_D and m_I. Each run must include the failure states that keep the most bytes: a failed verification with the image, working copy and guard all present; an interrupted stage build; a retained original after exchange.
2. The bounds hold only if, for each allocation x: L_max × k_x ≤ A_x − Reserve, and N_max × m_x ≤ inodes_x − Reserve inodes.
3. If a measured value breaks that rule, L_max or N_max is lowered to satisfy it. That is a profile revision for owner ratification, as is raising a bound.
4. An admitted bound that a real writer then exceeds is a qualification failure, recorded distinctly from an injected write failure (0.42 §B5.4).

### 6.3 Source memory

Under the no-spill decision, source memory is the capacity term that replaces spill. Proposed defaults, for B-3 to bind and B-5b to qualify:

- `work_mem` = 64 MiB on the source command line and in every source client's options;
- `hash_mem_multiplier` = 2;
- `max_parallel_workers_per_gather` = 0 on the source;
- a source peak memory budget of 1 GiB, measured at B-5b against R_max and the capture's actual queries.

The host has 62 GiB of memory (profile 0.60 §3.1). With no swap (OD-2), a source process that exceeds its memory is killed rather than spilling. That fails closed.

### 6.4 Rechecks

Before each allocation and each write phase, the supervisor compares remaining worst-case demand with `statvfs` availability (blocks and inodes) on every allocation, using the bounds and multiples above. It refuses without deleting anything unrelated (0.42 §B5.4). PREPARE checks only the pre-launch writes (owner decision Q-1, "Yes, (a)"). READER checks the full demand.

### 6.5 Witnesses

- **W26 at B-3:** per-role blocks and inodes measured on the fixture allocations; an instance one byte over L_max, one inode over N_max, one relation over R_max and one payload object over P_max each refused before PREPARE.
- **B-5b:** the measured k_I, k_V, k_D and m_I with the failure states in section 6.2; a full capture at the bounds with no temporary file on the source (no-spill point 3); the source peak memory within budget. A small test database at the bounds is enough.
- **L3:** the same on the real allocations, with the live instance's actual L, N, R and P recorded.

## 7. Owner choice: the first envelope

**Asked:** whether to keep a small first Gate B envelope on the current 8 GiB allocations, or to size the allocations for D-127's 64 GiB now (about 320 GiB of `instance` at k_I 5, which does not fit the fast disk).

**Owner's answer, 19 December 2026:** "If you are just doing a test, then using a small database to measure is good enough, i.e. option A." The owner also noted that `/mnt/data` is larger but a slow mechanical disk.

**Effect:** the first Gate B profile keeps the 8 GiB allocations on the fast disk and qualifies on a small database. A larger envelope, with larger allocations and remeasured multiples, is a later profile revision. D-127 stays the data directory's room for normal running. The live instance's actual size is measured read-only after the L0 sample; if it exceeds L_max, the attempt is refused at admission until such a revision.

## 8. Effect on other work

- B-3 binds section 6.3's source memory defaults and cites this amendment.
- B-3's W26 leg and B-5b's READER full-demand check use section 6.1 once ratified.
- The next full profile revision carries this section and the owner's choice in section 7.

## 9. Realized record and inspectability

- **Realized record:** for each attempt, L, N, R and P at admission; per-allocation blocks and inodes at each phase boundary; the measured multiples; each refusal with the bound it hit.
- **Reader and routine question:** the owner, asking "will this instance fit, and how close did the last attempt come to a limit?"
- **Inspectability surface:** the admission refusal names the bound and the measured value. **Within the requested deliverable.** A per-phase capacity history beyond the ledger is **beyond the requested deliverable**; it is answered through agent reports only.
