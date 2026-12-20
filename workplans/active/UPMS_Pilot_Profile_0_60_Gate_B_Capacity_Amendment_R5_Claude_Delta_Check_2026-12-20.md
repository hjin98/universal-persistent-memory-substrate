# Gate B capacity amendment r5 · Claude cross-family delta check

**Date** 20 December 2026
**Protocol** SSDP 7.2.1 (no task or workplan assigns another version)
**Reviewer** Claude (Anthropic, Opus 5.5), a review subagent of the integrating session
**Subject** `UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r5_2026-12-20.md`, SHA-256 `101f33233efd4b0f6480525c6978d0c7c4f7dd85c9ccaeeeebf16fa4148bdd05` (matches the brief)
**Author** GPT-6.2 Sol (Codex). This check is cross-family. I worked from the read-only snapshot S of commit `8e8294e`, the bound PostgreSQL 16.15 source and a scratch format of empty files. I did not use the author's reasoning or the live worktree.
**Scope** A narrow delta check: closure of F-CAP4-01 to F-CAP4-04, the arithmetic, filesystem fit, the verifier's minimal-WAL route, the anchor's pacing and the owner questions.

## Verdict: PASS with repairs

All four r4 findings are closed. Every total, slack figure and derivation in r5 reproduces exactly. All 65 input bindings match S. The schema-44 manifest hash reproduces.

The verifier's minimal-WAL route is sound in PostgreSQL 16.15. The anchor's pacing is sound as a recycling mechanism. r5 is right that pacing alone does not bound WAL, so the anchor stays on the measured route.

One High finding: **`instance` does not fit its real filesystem.** The owner tool puts a 16 MiB LUKS2 header in front of the instance filesystem. ext4 then spends 228 MiB on metadata and holds back another 16 MiB from ordinary writers even with `-m 0`. Usable space is 7,931.76 MiB. The budget is 7,944 MiB. It is 12.24 MiB short. The repair is mechanical. I recommend a separate ceiling on relation pages, `H_max = 98,304` (768 MiB). That sets the source line to 1,024 MiB and the instance total to 7,624 MiB, with 307.76 MiB of real margin.

There are also three Low findings. An r6 that applies the High repair and the Low text repairs needs only a mechanical recheck by the integrating session.

## Findings

### F-CAP5-01 · High · `instance` exceeds its usable space after the LUKS2 header and ext4 overhead

**Location:** r5 §4 "Physical space" (nominal table and slack paragraph); §4 source WAL paragraph (the 1,344 MiB line); §2 counter table (`H` ceiling); author findings, "Summary" last bullet.

**What r5 assumes.** r5 compares 7,944 MiB with a nominal 8,192 MiB. It estimates that the old rough 210 MiB metadata allowance would leave 38 MiB. It defers the real check to B-3.

**What the owner tool builds.** In S `ops-draft/upms-luks.sh`:
- `fallocate -l 8G` makes the backing file.
- For `instance` only, `cryptsetup luksFormat --type luks2` uses the default header. With cryptsetup 2.4.3 the data offset is 16 MiB. I checked this by formatting an empty scratch file. So the instance filesystem device is 8,176 MiB. The scratch roles use plain dm-crypt with no header, so their devices are the full size.
- `mkfs.ext4 -q -L … -U … -m 0` passes no `-i`, `-N`, `-I`, `-J` or `-T`. So the host's `/etc/mke2fs.conf` defaults apply: 4 KiB blocks, inode ratio 16 KiB, 256-byte inodes, 64 MiB journal, `resize_inode`, `flex_bg`, `metadata_csum`.

**Filesystem-fit computation.** I ran `mkfs.ext4 -q -m 0 -F` from e2fsprogs 1.46.5 on sparse scratch files of each size and read the geometry with `dumpe2fs`. I did not mount them. I took statfs from the kernel 6.8 ext4 rules: `f_blocks` = blocks minus metadata overhead; `f_bavail` = free blocks minus the reserved clusters, which are min(2%, 4,096 clusters) = 16 MiB even with `-m 0`. PostgreSQL runs without root, so `f_bavail` is what it can use.

| Item | `instance` (8,176 MiB device) | `scratch:verify` (8,192 MiB) | 4 GiB scratch |
|---|---:|---:|---:|
| Block count (4 KiB) | 2,093,056 | 2,097,152 | 1,048,576 |
| Inode tables | 523,264 × 256 B = 127.75 MiB | 128.00 MiB | 64.00 MiB |
| Journal | 64 MiB | 64 MiB | 64 MiB |
| Reserved GDT blocks (×9 backup groups) | 1,021 × 9 = 35.89 MiB | 1,023 × 9 = 35.96 MiB | 511 × 8 = 15.97 MiB |
| Superblocks, descriptors, bitmaps | 146 blocks = 0.57 MiB | about 0.57 MiB | about 0.30 MiB |
| Root, `lost+found` and resize-inode block | 6 blocks | 6 blocks | 6 blocks |
| Free blocks after format | 2,034,627 = 7,947.76 MiB | 2,038,641 = 7,963.44 MiB | 1,011,634 = 3,951.70 MiB |
| ext4 reserved clusters | 16 MiB | 16 MiB | 16 MiB |
| **Usable by PostgreSQL (`f_bavail`)** | **7,931.76 MiB** | **7,947.44 MiB** | **3,935.70 MiB** |
| Budget | 7,944 MiB | 7,552 MiB | 960 (decompress), 320 (diag) |
| **Margin** | **−12.24 MiB** | **+395.44 MiB** | +2,975.70 and +3,615.70 MiB |
| Free inodes (`f_favail`) | 523,253 | 524,277 | 262,133 |
| Inode budget | 184,144 (2.84× spare) | 239,680 (2.19× spare) | 3,080 and 5,120 |

`f_blocks` for `instance` is 7,947.79 MiB. Even against that, the margin is only 3.79 MiB. Adding the project-quota feature for Q3 (`-O quota,project`) costs 6 more blocks and one inode. Total loss against the nominal 8,192 MiB on `instance` is 16 + 228.24 + 16 = 260.24 MiB.

Inodes fit everywhere with a wide margin. Bytes fit on all three scratch roles.

**Failure scenario.** READER checks `available ≥ remaining demand`. At READER the stopped tree is resident, so the check passes only if `L ≤ 7,931.76 − (7,944 − 1,024) = 1,011.76 MiB`. A source with `L` between 1,011.76 and 1,024 MiB is inside the admitted ceiling but is refused. B-5b's planned witness of `H` at its maximum jointly with `L` cannot pass. The refusal is fail-closed, but the amendment's central claim, that its writers fit their allocation at the admitted bound, is false for `instance`. The nominal slack of 248 MiB in the table and in the author findings misleads the owner.

**Repair options compared.**

| Option | Change | `instance` total | Margin to 7,931.76 | Other effects |
|---|---|---:|---:|---|
| (i) Lower `L_max` to 512 MiB under option A | Stopped tree 512. `H ≤ 65,536`, so source line `640 + 16 + 32 + 16 = 704`. | **6,792** | **1,139.76** | `scratch:verify` falls to 6,528 (anchor and verifier data `512 + 512 = 1,024` each), margin 1,419.44. Halves the admitted database. Changes the headline ceiling that B-3 r5, B-5b and Q1 cite. Needs an owner answer. |
| (ii-a) **Separate relation-page ceiling `H_max = 98,304` (768 MiB)**, `L` unchanged | Source line `98,304 × 10 KiB = 960`, plus `16 + 32 + 16`, gives **1,024 MiB**. | **7,624** | **307.76** (nominal 568) | Keeps the single-epoch structural proof. Keeps `L`, `N`, `P`, all verify rows and all other packets unchanged. Refuses a source whose relation files exceed 768 MiB, even with `L ≤ 1 GiB`. |
| (ii-b) Pace source checkpoints with a small `max_wal_size` | WAL on disk bounded by pacing, as for the anchor. | Depends on pacing | Measured only | Breaks r5's one-image-per-page proof, because each new redo point re-arms one image per page. Moves the source onto Q8's measured route. Adds checkpoint writes into the protected live tree during capture. Not recommended. |
| (ii-c) Credit recycled future WAL segments proved in the stopped walk | New WAL fills existing segment files first. | Up to about 7,880 | Small and not guaranteed | The live default `min_wal_size=80MB` leaves at most a few future segments. Not enough alone. |
| (iii) Raise the owner tool's `instance` size to 9 GiB | +1,024 MiB nominal | 7,944 | about 1,020 | Changes the ratified owner tool and B-0d scope. Avoid. |

**Recommended repair: (ii-a).**
- Add `H_max = 98,304` pages to the §2 counter table as its own inclusive ceiling, checked at READER beside `L`. Keep `H ≤ L / 8 KiB` as a consistency check.
- Re-total the source line: `98,304 × 10 KiB = 960 MiB`; `960 + 16 + 32 + 16 = 1,024 MiB`. WAL segments: `(960 + 16 + 32) / 16 = 63`; inodes `63 + 1,985 = 2,048`. Size-trigger check: `2 + (960 + 16) / 16 + 2 = 2 + 61 + 2 = 65` segments, below 169.
- Re-total `instance`: `1,024 + 1,024 + 768 + 768 + 768 + 1,024 + 1,536 + 520 + 128 + 64 = 7,624 MiB`, 184,144 inodes.
- Replace the nominal-slack text with the measured geometry: device 8,176 MiB after the LUKS2 header; usable 7,931.76 MiB; margin 307.76 MiB. `scratch:verify` usable 7,947.44 MiB, margin 395.44 MiB.
- State that `-m 0` does not remove ext4's 16 MiB reserved clusters, and that `f_bavail` is the governing figure.
- Pin the formatter inputs that set geometry: the e2fsprogs version and the effective `mke2fs.conf` (or explicit `-b 4096 -I 256 -i 16384 -J size=64`). Bind the LUKS2 data offset as well.
- 768 MiB keeps `H` consistent with the 320 MiB dump cap and the restore allowances (`L_max + 512`). If the owner wants more margin, `H_max = 65,536` gives a 704 MiB source line, an instance total of 7,304 MiB and a margin of 627.76 MiB.

### F-CAP5-02 · Low · Anchor pacing: the burst after each pause falls right after a new redo point

**Location:** r5 §4 "Anchor", both paragraphs; §6 item 2; author obligation 4.

**Failure scenario.** The supervisor pauses input and requests a checkpoint. Its redo point is set when it starts. The rows already in flight are then processed after that redo point. Each first touch of a heap or index page after redo writes a full 8 KiB image. The archive dumps are `-Fc` with default compression (S `archive.py`, line 373), so the in-flight data is decompressed rows. Rows with random keys into several indexes can each touch new leaf pages. For example, about 1 MiB of in-flight rows at 200 bytes, with two random-key indexes, can write about 80 MiB of images. That is more than the 64 MiB that r5 leaves for queued work and checkpoint WAL. More frequent pauses re-arm images more often, so tighter pacing does not reduce this term.

Also, at `max_wal_size=128MB` PostgreSQL's own size trigger is `(int)(8 / 1.5) − 1 = 4` segments, or about 64 MiB from the redo segment. That is the same as the supervisor's 64 MiB trigger. A supervisor request that arrives during an automatic checkpoint gets a second checkpoint after it.

r5 already keeps this line as a measured envelope under Q8, with a hard quota and fail-closed overrun. So this is a fixture and text gap, not a budget defect.

**Repair.**
- Name a fixture with random-key inserts into the anchor's widest set of indexes, with the first rows after each new redo point. Measure the bytes in flight between pause and acknowledgement (pipe, `pg_restore` buffers, client and socket buffers).
- Measure the trigger from the new checkpoint's redo LSN, not only from the last completed baseline. Cover the case where an automatic checkpoint is already running.
- Bind the privilege the checkpoint session needs (`pg_checkpoint` or superuser) inside the peer-checked, counted connection.
- Optional, for the B-3 owner: a structural route may exist for the anchor too. At `wal_level=minimal`, a `TRUNCATE` of the empty target tables inside the same data-only restore transaction gives the heaps and their indexes new relfilenodes, so `RelationNeedsWAL` is false and the COPY skips WAL. That would need a change to the restore shape, and I did not test it. If it can be bound, Q8 would apply only to Gate C.

### F-CAP5-03 · Low · The verifier's commit sync is a new long step inside an existing whole-child deadline

**Location:** r5 §4 "Verifier"; author obligation 3.

**Failure scenario.** Under `wal_level=minimal` with `wal_skip_threshold=0`, `smgrDoPendingSyncs` runs at commit. It flushes every dirty shared buffer of the new relations and then fsyncs every fork of each one. That is up to about 1.5 GiB of restored data and indexes. Under `replica` this work happened later at a checkpoint. Now it happens before `pg_restore` exits. S `gateb_b3_helper.child_output` applies one deadline to the whole child, 120 seconds by default, from first input to output end. On a slow LUKS device at full bound, the commit could push the restore past that deadline. The result would be a held refusal (`b3_helper_child_timeout`) at an admitted bound. r5 does say that saved WAL does not reduce sync time. It does not tie that to the deadline.

**Repair.** In obligation 3, require B-3 to size and qualify the restore deadline, including the commit sync at full bound on the pinned generation. Also list the stage database's `CREATE DATABASE` in the residual ledger. At `minimal`, PostgreSQL 16's default `WAL_LOG` strategy copies the template without WAL and syncs it (`RelationCopyStorageUsingBuffer`). The cost is small, but it is a fixed item in the schedule.

### F-CAP5-04 · Low · Owner-question and summary wording

**Location:** Owner questions 1, 4 and 8; author findings, "Summary" last bullet; §4 "Physical space" slack paragraph.

**Failure scenario.**
- If r6 adopts F-CAP5-01 (ii-a), Q1 asks the owner to count "pages" but does not state the new page ceiling. The owner would approve a counter without its limit.
- Q8's last sentence ("check real Gate C fit before START intent") repeats Q4. This is a small overlap, not a conflict.
- The "210 MiB" and "38 MiB" sentences rest on an estimate that this check replaces with measured geometry.

**Repair.**
- In Q1, name the ceilings: 1 GiB of space, 80,000 files, 5,000 storage files, 98,304 relation pages (768 MiB) and 10,000 payloads.
- In Q8, drop the START-intent clause or say "as in Q4".
- Replace the 210 MiB and 38 MiB sentences with the measured figures in F-CAP5-01.

## Closure of r4 findings

| Finding | State in r5 | Evidence |
|---|---|---|
| F-CAP4-01 (Medium) | **Closed** | The route follows the integrating decision. The verifier uses `wal_level=minimal` and `wal_skip_threshold=0`, with a structural cost ledger for the residual WAL. The anchor uses supervisor-paced checkpoints and stays a measured envelope under the quota, with Q8. Gate C uses the measured envelope under Q8. The rows now say "sized". Residue: F-CAP5-02, F-CAP5-03. |
| F-CAP4-02 (Medium) | **Closed** | The source has its own pins. `H` is counted from the stopped walk. Each page is charged at most one image plus one prune record. `wal_log_hints=off` is pinned on all three clusters, and checksum state is recorded for each. Read phases are named. The never-read-heap fixture is named. Residue: F-CAP5-01 (the larger line no longer fits). |
| F-CAP4-03 (Low) | **Closed** | §5 and the fixture cover both restore shapes. The 384 term is stated as plain margin. The checkpoint session counts as one of the four light connections. |
| F-CAP4-04 (Low) | **Closed** | Q4 explains READER, START intent and ABANDON in plain words. Q5 no longer repeats the reservation. One owner record governs Q6 and Q7 for all three packets. |

## Arithmetic recomputed

All figures in r5 reproduce exactly. I used pure Python.

| Allocation | MiB sum | Inode sum | Nominal | Nominal slack |
|---|---:|---:|---:|---:|
| `instance` | 7,944 | 184,144 | 8,192 | 248 |
| `scratch:verify` | 7,552 | 239,680 | 8,192 | 640 |
| `scratch:decompress` | 960 | 3,080 | 4,096 | 3,136 |
| `scratch:diag` | 320 | 5,120 | 4,096 | 3,776 |

- **Source line.** `MaxHeapTuplesPerPage = (8,192 − 24) / (24 + 4) = 291`. Offset arrays `4 × 291 = 1,164` bytes (two 2-byte offsets per item at worst). Per page `8,192 + 1,164 + 2 × 128 = 9,612 < 10,240` bytes. `131,072 × 10 KiB = 1,280 MiB`. `1,280 + 16 + 32 + 16 = 1,344`. `1,344 − 256 = 1,088`, and `6,856 + 1,088 = 7,944`. Segments `(1,280 + 16) / 16 = 81` and `(1,280 + 16 + 32) / 16 = 83`. Inodes `83 + 1,965 = 2,048`. Size trigger `(int)(256 / 1.5) − 1 = 170 − 1 = 169`; worst position `2 + 81 + 2 = 85`, below it. The one-image-per-page argument matches `XLogSaveBufferForHint` (an image only while the page LSN is at or before redo). It needs the serialization r5 imposes.
- **Verifier line.** `128 + 0 + 256 + 64 + 64 = 512`. `(256 + 64) / 16 = 20`; `2 + 20 + 64 / 16 = 26`, below 169. `4,096 × 64 KiB = 256 MiB`. Inodes `32 + 2,016 = 2,048`.
- **Anchor pacing.** `3/4 × 384 = 288`. Runway `288 − 128 − 32 = 128`. Trigger `128 / 2 = 64`. Slice `64 / 8 = 8 MiB`. Envelope `128 + 64 + 64 + 32 + 96 = 384`. Planned peak `128 + 64 + 64 + 32 = 288`. Inodes `24 + 488 = 512`. The peak arithmetic is right. The 64 MiB post-pause term is measured, not derived (F-CAP5-02).
- **Gate C.** `512 + 256 = 768`; `3/4 × 512 = 384`; `3/4 × 256 = 192`; `384 + 192 = 576`.
- **Unchanged from r4 and rechecked.** Opener 1,216 MiB and 16,000 inodes; decoded ceiling 640 MiB; manifest 11,353 and 3,696,384 bytes; memory 2,048 MiB; lock budget 5,248 of 6,400.

## Answers to the brief's questions

**Is the verifier's minimal-WAL route sound in PostgreSQL 16.15?** Yes, with F-CAP5-03.
- `wal_skip_threshold=0` does not itself make a relation skip WAL. `wal_level=minimal` does. `RelationNeedsWAL` (`rel.h`, line 629) is false for a permanent relation whose `rd_createSubid` or `rd_firstRelfilelocatorSubid` is set in the current transaction. `RelationCreateStorage` adds such files to `pendingSyncs` when WAL is not needed (`storage.c`, line 172). The threshold only chooses what happens at commit. At 0, the test `total_blocks >= 0` is always true (`storage.c`, line 828), so every pending file is fsynced and none is copied into WAL as page images.
- The code's verifier restore is `pg_restore --single-transaction` of a full custom dump (schema and data) into a fresh database (S `upgrade_capture.py`, line 477; `gateb_b3_workload.dump_options`). Tables, TOAST tables, sequences and indexes (including those added after COPY by `ALTER TABLE … ADD CONSTRAINT`) are all created in that transaction. Their data pages write no WAL. Catalog changes are still logged, with first-touch images of catalog pages. r5's residual ledger covers that.
- Commit flushes each new relation's dirty buffers and fsyncs each fork. The cost is time, up to the full restored size of data and indexes, not space (F-CAP5-03).
- Yes, `minimal` requires `max_wal_senders=0`, whatever the archive setting (`postmaster.c`, line 933). `archive_mode` must also be off (same check, line 932). r5 pins both, plus `max_replication_slots=0`.

**Is the anchor pacing sound?** Yes, as a recycling mechanism. An open COPY transaction does not hold WAL in PostgreSQL 16. When a checkpoint completes, `RemoveOldXlogFiles` removes or recycles every segment before the new redo segment. `KeepLogSeg` holds segments back only for slots and `wal_keep_size`, and r5 turns both off. So a checkpoint during the open COPY frees the WAL written before its redo point. What pacing cannot bound is the WAL written after the pause by rows already in flight, and it is worst right after each redo point (F-CAP5-02). r5 correctly keeps the anchor on the measured route.

**Does `instance` fit after filesystem overhead?** No. It is 12.24 MiB short (F-CAP5-01). Inodes fit with 2.84× spare. The scratch roles fit.

## Owner questions, with my recommendations

The eight questions are clear. They do not overlap in substance. Q8 repeats Q4's START-intent check in one clause (F-CAP5-04).

1. **Count space, files, storage files, pages and payloads while the source is stopped.** **Yes**, with the page ceiling stated (98,304 pages, if r6 adopts F-CAP5-01 (ii-a)). It is the only way to refuse an oversized source before it starts.
2. **A separate memory limit for the control processes.** **Yes.** A database spike cannot then kill the key holder. A lost key holder leaves the attempt fenced.
3. **Hard disk and file-count quotas set by the owner tool.** **Yes.** The project-quota feature costs almost nothing on these filesystems (6 blocks and one inode). Bind the formatter's geometry inputs at the same time (F-CAP5-01).
4. **Reserve now, measure later recovery writers at Gate C.** **Yes, decided together with SC-8.** The fit check must come before START intent, because after that there is no exit without writing.
5. **Check content sizes just after read-only startup.** **Yes.** The startup writes are already reserved. A refusal leaves the same fence.
6. **Comparison database and unpacked archive on the verification disk.** **Yes**, in one decision record shared with B-3 r5 and R13 r2. `scratch:verify` fits with 395 MiB of real margin.
7. **How to create the empty comparison database.** **Prefer PostgreSQL's standard `initdb` tool**, once its full program and first-access proof is done. Use the independently prepared empty database as the fallback. Decide it once for all three packets.
8. **Measured WAL limits with hard quotas for the anchor and Gate C.** **Yes**, limited to those two. The verifier stays on the structural route. Peaks at or below three quarters of each limit are a sensible margin. The quota makes an overrun safe.

## Disclosures

1. **Material findings.** F-CAP5-01 (High): `instance` misses its usable space by 12.24 MiB. F-CAP5-02, F-CAP5-03 and F-CAP5-04 (Low). There is no new serious challenge. SC-CAP-02, SC-R4-1 and SC-R5-INIT are carried by r5, and I did not re-review them. I launched no agents. My tools were file reads, grep, SHA-256, pure-Python arithmetic, a read of eight files from the bound PostgreSQL 16.15 archive unpacked into a private scratch folder, and `mkfs.ext4`, `dumpe2fs` and `cryptsetup luksFormat`/`luksDump` on empty sparse scratch files. I deleted those files afterwards. Nothing was mounted, and no device was touched.
2. **Realized results and gate evidence.** I produced no realized results and prepared no gate evidence. I ran no PostgreSQL, tests, owner tool, sudo, cgroup, quota, mount or migration. The geometry figures come from formatting empty scratch files with this host's e2fsprogs 1.46.5 and cryptsetup 2.4.3. The statfs figures are computed from the kernel's ext4 rules, not read from a mounted filesystem.
   - **Examined:**
     - every r5 total, slack figure and derivation;
     - all 65 input bindings against S and the schema-44 manifest;
     - the owner tool's backing, LUKS and `mkfs.ext4` arguments;
     - ext4 geometry at 8,176, 8,192 and 4,096 MiB, with and without project quota;
     - the LUKS2 default data offset;
     - in PostgreSQL 16.15, `RelationNeedsWAL`, `RelationCreateStorage`, `smgrDoPendingSyncs`, the minimal-WAL startup checks, the `RelationCopyStorageUsingBuffer` WAL rule, `RemoveOldXlogFiles` and `KeepLogSeg`;
     - the verifier and anchor restore paths, the archive's dump options and `child_output`'s deadline.
   - **Not examined:**
     - real mounted statfs on the pinned generations;
     - the installed host's `mke2fs.conf` and e2fsprogs version, if they differ from this host;
     - real WAL volumes, checkpoint durations, in-flight bytes and commit-sync times;
     - how the verifier cluster and database are created;
     - text that r5 carries unchanged from r4 beyond the questions asked;
     - the live worktree.
   - **Estimates, not measurements:**
     - the 80 MiB burst example in F-CAP5-02;
     - the 1.5 GiB commit-sync size in F-CAP5-03.
3. **Variants.** I evaluated no analysis variants on realized or held-out data. On paper I compared five repairs for the instance misfit: (i), (ii-a), (ii-b), (ii-c) and (iii). I ranked them by whether they keep the structural proof, change other packets or owner-tool scope, and restore real margin. I recommend (ii-a) and give (i) and a tighter `H_max = 65,536` as alternatives for the owner. I also noted one untested structural alternative for the anchor (minimal WAL with an in-transaction `TRUNCATE`). I did not choose it for the B-3 owner. The geometry runs were single deterministic formats of empty files, with no tuning. Earlier unrecorded work by others is unknown.

This check relies on ratified D3/D4 texts, not on D1 or D2 authority, so no D1/D2 tension search applies. It changes nothing that is retained or projected. This file is the only file I wrote in the repository.

## Inputs bound by SHA-256

`R` is the repository root. Paths without `R/` are in the read-only snapshot S (`R/.dev/wip/i16c/snap-b3r5`), an export of commit `8e8294e56b71ef8f142b8585ce727f003a4901a1`. All 65 r5 bindings were rechecked and match. The rows below are the inputs this check relied on directly.

| Input | SHA-256 |
|---|---|
| `R/.dev/wip/i16c/capacity/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r5_2026-12-20.md` (subject) | `101f33233efd4b0f6480525c6978d0c7c4f7dd85c9ccaeeeebf16fa4148bdd05` |
| `R/.dev/wip/i16c/capacity/s16ccap5-author-findings.md` | `ba9afeea4b4272689eea7e0142472d847014c916ff64770e8434c36cd859c4be` |
| `R/.dev/wip/i16c/capacity/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_R4_Claude_Delta_Check_2026-12-20.md` | `f5182dabb03f61e36f9d82d72c86dddae24677fbeb328c407024e2937d011ef4` |
| `ops-draft/upms-luks.sh` | `c6365c3c3d5a28fb69fcde271a55ceb832cafc29fc32a3fe0a2f61dc745c7692` |
| `src/upms/upgrade_capture.py` | `f7b2d9166b85585b217eedbe3225cd72ca9c268099669b4070a61894c132d3c0` |
| `src/upms/gateb_b3_workload.py` | `26b6f303acd166d8de0795d06061fa1d391afac4ab820d7d44d843244734170b` |
| `src/upms/gateb_b3_helper.py` | `9a9f7eb842cd6ef2ffe66bc2d0a9325269d726f1f0720a606787fda57cd2c973` |
| `src/upms/archive.py` | `db9e6d61c63e5ceb7bfe9b7e0fb4d0da0e13ad070937946e0546ae81becb6fe1` |
| Schema-44 SQL manifest (37 files through 0044, r5 §8 construction) | `d738a0b0b1d189584c2463b375964c266d316558c3ced5f307b03f59b43681c0` |
| `R/.dev/fixtures/b3-pg-16.15/postgresql-16.15.tar.bz2` (read only: `rel.h`, `storage.c`, `postmaster.c`, `dbcommands.c`, `bufmgr.c`, `xlog.c`, `heapam.c`, `copyfrom.c`) | `c1575341fa7bd40f5274ea465b34390f4dc64cdd0770af327005caaeb9f6b7ed` |
| Host `/etc/mke2fs.conf` (e2fsprogs 1.46.5; cryptsetup 2.4.3; kernel 6.8) | `def9e1d4dbf51f44c51303349338086cf23d60c3cc7e9e99442ee554eb9f5de6` |
