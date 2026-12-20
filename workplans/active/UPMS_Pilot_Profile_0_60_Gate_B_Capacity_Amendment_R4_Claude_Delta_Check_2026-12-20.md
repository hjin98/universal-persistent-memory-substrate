# Gate B capacity amendment r4 · Claude cross-family delta check

**Date** 20 December 2026
**Protocol** SSDP 7.2.1 (no task or workplan assigns another version)
**Reviewer** Claude (Anthropic, Opus 5.5), a review subagent of the integrating session
**Subject** `UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r4_2026-12-20.md`, SHA-256 `4f12773bfdfa22137cdd5e6349dad24de7b6296f49b083a1bc9d12203cbf5d61` (matches the brief)
**Author** GPT-6.2 Sol (Codex). This check is cross-family. I worked from the read-only snapshot S of commit `8e8294e`, not from the author's reasoning, and not from the live worktree.
**Scope** A narrow delta check: closure of F-CAP3-01 to F-CAP3-09, the arithmetic, the new WAL and lock content, and the owner questions. I did not re-review text that r3 already carried and my r3 check passed.

## Verdict: PASS with repairs

All nine r3 findings are closed. Every total, slack figure and derivation reproduces exactly. My own count of the schema-44 SQL gives the same 360 relations as r4. All 63 input bindings match S.

The new content has two Medium gaps. Both are about write-ahead log (WAL) growth. Neither needs a redesign of the budget:
- The pinned WAL settings set a target, not a bound. PostgreSQL does not slow a writer down when a checkpoint falls behind. So no static proof of the two WAL lines exists, and r4's obligation to "prove" one cannot be met as written (F-CAP4-01).
- The source cluster gets no WAL pins and no WAL derivation. The live instance is created with data checksums. So a read-only capture can write a full-page image for every page whose hint bits it sets. That can exceed the 256 MiB source line (F-CAP4-02).

There are also two Low findings. The lock pins are sound on paper, with real margin.

An r5 that carries these repairs needs only a mechanical recheck by the integrating session. That holds unless it picks the measured route in F-CAP4-01. That route needs an owner answer, so it adds one owner question.

## A correction to the brief's premise

The brief said WAL "cannot be recycled past the start of the oldest running transaction". That is not how PostgreSQL works. It has no undo log. A checkpoint may remove or recycle every segment before its own redo point, whatever transactions are open. In PostgreSQL 16.15, `KeepLogSeg` holds back older segments only for replication slots and `wal_keep_size` (`xlog.c`, lines 7569–7619). Archiving can also hold segments back, but r4 turns it off. r4 pins no slots, `wal_keep_size=0` and `archive_mode=off`. So one long restore transaction does not by itself pin WAL.

The brief's conclusion still stands, for a different reason. `max_wal_size` is soft because checkpoints can fall behind a fast writer. F-CAP4-01 covers this.

## Findings

### F-CAP4-01 · Medium · The verification WAL lines are targets; PostgreSQL gives no bound, and the "proof" owed is not achievable

**Location:** r4 §4 "Verification write-ahead log (WAL)", the WAL table and the two paragraphs after it; the "Verify · anchor WAL" and "Verify · verifier WAL" rows ("derived below"); §7 change map for F-CAP3-02 ("derives both verification lines"); the Gate C 768 MiB paragraph.

**What the pins do.** I checked them against PostgreSQL 16.15. The trigger distances are right: `(int)(8 / 1.5) = 5` and `(int)(12 / 1.5) = 8` segments, and `XLogCheckpointNeeded` fires at `CheckPointSegments − 1` segments past the redo segment. The recycling window is right too: `XLOGfileslop` clips recycled segments to between `min_wal_size` and `max_wal_size` past the last redo point. So the pins do bound when a checkpoint starts and how many spare segments are kept.

**What they do not bound.** WAL produced while a checkpoint runs. Segments are freed only when a checkpoint ends. Until then the files from the previous redo point stay on disk. Just before a checkpoint ends, the disk holds about `max(pool, distance between the last two redo points + WAL written during this checkpoint)`. When checkpoints run back to back, both terms equal the WAL written during one checkpoint. On the anchor, r4's 384 MiB allows about 352 MiB of live span once the 32 MiB edge term is taken out. So it holds only if each checkpoint finishes while the restore writes less than about 176 MiB. Nothing in PostgreSQL enforces that. Writers do not wait for the checkpointer. A spread checkpoint only paces its own buffer writes, and it writes at full speed once it falls behind.

The writers here are heavy. The verifier restore at `wal_level=replica` logs every row, and each `CREATE INDEX` logs the whole index as page images in one statement. The anchor restore is `--data-only` into tables that `migrate.migrate` already built with all their indexes (S `archive.py`, lines 1121–1135; `gateb_b3_workload.py`, lines 300–303). Every index insert is logged. After each new redo point, the first touch of each index page writes a full 8 KiB image. How long a checkpoint takes depends on the device, LUKS, the cgroup's dirty-page limits and the restore's own I/O. It is a property of the host, not of the settings.

**Failure scenario.** At full bound on the real NVMe generation, a checkpoint's final sync takes long enough for the restore to write more than the allowance. Under the hard project quota that r4 proposes, the next WAL write fails and the cluster panics. That is a refusal at an admitted bound, so it fails qualification. It is safe, because it fails closed. But r4's own text (§4: "Prove how much a single restore transaction can write before the next effective guard or checkpoint. A checkpoint setting or periodic sample alone cannot supply that bound") sets an obligation that B-3 cannot meet by proof. Under the evidence standard in r4 §5 and my F-CAP3-04, a measurement does not count either. B-3 would be left with no lawful way to qualify the line.

My r3 repair (F-CAP3-02) said that pinning the settings would let these lines be derived. That was only half right, and r4 followed it faithfully.

**Repair.** Choose one route and say so in §4:
- **(a) Measured envelope under a hard quota.** Call the lines sized envelopes, not derived bounds. Say that the project quota enforces them, and that an overrun fails closed as a qualification failure. Require full-bound qualification on the pinned generation with a stated margin: the slowest observed checkpoint and the largest single-statement index build, with the measured peak span at most a stated fraction of the line. Because this accepts a measurement as the basis for a rate-dependent term, the owner must accept it explicitly. Add it as an owner question.
- **(b) A structural limit, owned by B-3 at D4.**
  - For the verifier: run its restore cluster at `wal_level=minimal` with `wal_skip_threshold=0`. Relations created in the restore transaction then skip WAL and are synced at commit. WAL then no longer grows with the load. r4 already pins `max_wal_senders=0` and `archive_mode=off`, which minimal needs.
  - For the anchor, minimal does not help, because its tables already exist. Instead, the supervisor already feeds the restore through a pipe (`child_output`). It can pause input when `pg_wal` passes a threshold, ask for a `CHECKPOINT` on a counted extra connection, and resume. This bounds WAL from COPY data. It does not bound a single `CREATE INDEX`, but the anchor restore builds no indexes.

Either way:
- Change "derived" to "sized" in the two table rows and the change map.
- Apply the same route to the Gate C in-place line.

### F-CAP4-02 · Medium · The source cluster's WAL is unpinned and underived; checksums make read-only capture write WAL

**Location:** r4 §4, row "Instance · source postmaster" (256 MiB, 2,048 inodes); §4 WAL paragraph ("Check the per-cluster WAL settings in §4 on the restore clusters"); §5 settings table (no WAL pins for the source).

**Failure scenario.** The live instance is created with `initdb --data-checksums` (S `src/upms/cli.py`, line 98; `restore_command.py`, line 130 for restores). With checksums on, the first time a page's hint bits are set after a redo point, PostgreSQL writes a full-page image (`XLogSaveBufferForHint`, `bufmgr.c` line 4715). The source starts read-only, so its first redo point is the shutdown checkpoint. Every page whose tuples have not been hinted gets one 8 KiB image when the traversal, the counting dump or the sealing dump first reads it. `default_transaction_read_only` does not stop this. Opportunistic pruning of dead tuples also writes WAL on reads.

The worst case is that every heap page is unhinted: up to about `L` = 1 GiB of images. That is exactly the state a full-bound fixture produces if it loads data, stops the cluster and captures. The source then runs with its own `postgresql.conf` WAL settings (`gateb_b3_workload.py`, line 280: `config_file=…/postgresql.conf`). `cli.py` sets no `max_wal_size`, so the default of 1 GB applies. The pre-existing segments in `L` are recycled first, but the increment can still be several hundred MiB. That is more than the 256 MiB line, which also covers control writes, shutdown and crash residue. Under the proposed hard quota the source panics. r4 already treats that as a crash with no automatic recovery. It is a qualification failure at the admitted bound, and only a live L3 run on a well-read source would be likely to miss it.

The same applies to the verifier's read phase if its cluster has checksums. Every page the restore loaded is unhinted, so the first verification traversal images the whole heap. r4 does not say how the verifier cluster is created or whether it has checksums. The anchor's `initdb` call has no `--data-checksums` (`gateb_b3_workload.py`, line 292), so the anchor is not affected. That holds only while `wal_log_hints` stays off.

**Repair.**
- Pin the source's WAL settings on its command line, as for the restore clusters. `-c` overrides do not touch the stopped catalog.
- Derive the source's WAL increment. Count hint-bit images and prune records, bounded by the heap page count, which is at most `L / 8 KiB`, under that pool. Credit the recycled segments already charged in `L` only where the stopped walk proves them.
- Pin `wal_log_hints=off` on all three clusters. Record `data_checksums` for each one.
- Name read phases in B-3's per-phase WAL obligation, beside restores.
- Add a fixture that captures from a source whose heap was loaded and never read before stop.

### F-CAP4-03 · Low · The lock fixture names only one restore shape

**Location:** r4 §5 "Heavyweight lock table", third paragraph (the restore's "simultaneous old and new application OIDs"); "B-3 lock saturation fixture".

**Failure scenario.** The fixture runs "a full single-transaction restore". That matches the verifier (`upgrade_capture._restore_database`). The anchor is different. `migrate.migrate` builds it in about 37 separate DDL transactions. Then two `pg_restore --data-only --disable-triggers --single-transaction` runs load it. Each takes `SHARE ROW EXCLUSIVE` locks for the trigger changes and row locks on every index. Those counts fit the 1,408 allowance easily. But a fixture that runs only the verifier shape leaves the anchor shape without evidence. The basis for the extra 384 "old and new OIDs" is also not stated. A fresh-cluster restore has no old application OIDs.

**Repair.** Have the fixture run both shapes. State the basis of the 384 term, or call it plain margin.

### F-CAP4-04 · Low · Owner questions: Q6 and Q7 belong to the B-3 r5 packet too, and Q4 uses jargon

**Location:** Owner questions 4, 5, 6 and 7.

**Failure scenario.**
- Q6 (option (a)) and Q7 (initializer) are also B-3 r5 and R13 r2 decisions. If the owner answers them in two packets, the two answers could differ. Nothing then says which one governs.
- Q4 uses READER, START intent, Gate A ABANDON and SC-8 without plain explanations.
- Q5's "Reserve the startup and full writer space up front" repeats Q4's "Reserve the full amount at READER". This is a small overlap, not a conflict.

**Repair.** Say that one owner decision record answers Q6 and Q7 for both this amendment and B-3 r5 / R13 r2. In Q4, add short plain explanations. For example: READER = "the step that authorizes starting the stopped database to copy it"; START intent = "the formal mark that the migration has begun"; ABANDON = "the step that ends an attempt without changing the database". Drop the repeated reserve sentence from Q5.

## Closure of r3 findings

| Finding | State in r4 | Evidence |
|---|---|---|
| F-CAP3-01 (Medium) | **Closed** | The opener line (1,216 MiB, 16,000 inodes) is on `scratch:verify`. Verify is 7,552 MiB and 239,680 inodes; decompress is 960 MiB and 3,080 inodes, as I asked. Q6 names both sinks. This matches B-3 r5 (`archive-selection` under verification scratch), and the code's opener runs only there (`archive.py`, `_validate` caller). |
| F-CAP3-02 (Medium) | **Closed as asked; residue in F-CAP4-01 and F-CAP4-02** | Settings are pinned and the lines are sized from them, with segment rounding and an image burst. The deeper limit (checkpoint lag) and the unpinned source are new findings. |
| F-CAP3-03 (Medium) | **Closed** | `max_locks_per_transaction=640`, `max_prepared_transactions=0` and `autovacuum_max_workers=1` are pinned. The sizing formula matches PostgreSQL 16.15 (`postinit.c` line 567; `lock.c` `NLOCKENTS`, 10% margin at line 3595). The inventory matches my count. There is a per-session concurrency budget, an 8 MiB lock memory line per cluster and a saturation fixture. Residue: F-CAP4-03. |
| F-CAP3-04 (Low) | **Closed** | The source is fixed at 4 MiB and multiplier 1. Any raise reopens the D4 choice, with a proof at the admitted bound. "Measurements supplement that proof." The pre-granted 8 MiB is gone. |
| F-CAP3-05 (Low) | **Closed** | B-0d r5 is named, with the control leaf, controller enablement, installed actor, quota setup, formatter and both F-R4-05 repairs. It needs cross-family review and owner ratification. Enforcement stays fixture-only until then. |
| F-CAP3-06 (Low) | **Closed** | The check comes before START intent. On a misfit, the attempt holds at the settled PREPARED record, and ABANDON is the only exit. RESCIND no longer appears. `gateb_protocol.py` is bound at `7b1cad41…`. Q4 carries the plain sentence. |
| F-CAP3-07 (Low) | **Closed** | The 640 MiB derivation is given; the arithmetic is below. The opener's `archive_failed part=decompressed_size` maps to `capture_content_capacity_unproved` with the PREPARED fence. It is in §3's list. The archive writer (`archive.py` lines 648–656) writes only file members with integer mtime and short names. So an honest archive has about 10,032 headers, inside the 11,000 cap. |
| F-CAP3-08 (Low) | **Closed** | `memory.max=1073741824` and `memory.oom.group=1` are on the control leaf. Losing the key holder leads to a fenced hold with incident accounting. Drain and last-use proofs are required before any exit. |
| F-CAP3-09 (Low) | **Closed** | The source setting is now a note. The old Q2 is split into Q1 (counting), Q2 (memory) and Q3 (quotas). Residue: F-CAP4-04. |

## Arithmetic recomputed

All figures below reproduce exactly. I used pure Python.

| Allocation | MiB sum | Inode sum | Nominal | Slack |
|---|---:|---:|---:|---:|
| `instance` | 6,856 | 184,144 | 8,192 | 1,336 |
| `scratch:verify` | 7,552 | 239,680 | 8,192 | 640 |
| `scratch:decompress` | 960 | 3,080 | 4,096 | 3,136 |
| `scratch:diag` | 320 | 5,120 | 4,096 | 3,776 |

- **Decoded ceiling.** 384 + 192 + 32 + 8 + 8 = 624. Headers: 11,000 × (512 + 511) = 11,253,000 bytes, under 11 MiB (11,534,336 bytes). 624 + 11 + 1 + 4 = **640 MiB**.
- **Opener.** 512 + 640 + 40 + 24 = **1,216 MiB**. Rounding: 10,032 × 4 KiB = 39.1875 MiB, under 40. Inodes: 10,032 + 1,000 + 1 + 4,967 = **16,000**.
- **WAL.** 128 + 96 + 128 + 32 = **384** and 192 + 128 + 160 + 32 = **512**. Image terms: 128 MiB / 8 KiB = 16,384 pages and 160 MiB / 8 KiB = 20,480 pages. Trigger distances are 5 and 8 segments. Inodes: 24 + 488 = 512 and 32 + 2,016 = 2,048.
- **Memory.** 3 × 144 = 432; 3 × 14 × 12 = 504; 64 + 64 + 64 + 64 = 256; 432 + 504 + 256 + 256 + 512 + 88 = **2,048 MiB**. The 88 MiB splits as 24 for lock tables and 64 for the rest. Control 1 GiB + attempt 2 GiB + headroom 1 GiB = 4 GiB.
- **Lock table.** MaxBackends = 8 + 1 + 1 + 0 + 0 = 10, so 640 × 10 = 6,400 lock entries and 12,800 holder entries. Session budget: 1,024 + 1,024 + 1,408 + 1,024 + 4 × 128 + 256 = **5,248**, leaving 1,152 spare. Memory: (6,400 + 12,800) × 256 = 4,915,200 bytes. Adding 1 MiB and then 10% gives 6.256 MiB, under 6.26.
- **Schema-44 inventory (my own count).** I parsed the 37 migration files through 0044 and the `migrate.py` bootstrap. I stripped comments and split statements with dollar quoting in mind. Results:
  - 72 `CREATE TABLE` (no duplicates).
  - 55 `CREATE [UNIQUE] INDEX`, of which 3 are later dropped.
  - 67 `PRIMARY KEY`.
  - 15 `UNIQUE` constraints: 3 inside tables and 12 by `ALTER TABLE`.
  - 1 `EXCLUDE`.
  - 1 identity column, and no `SERIAL` or `CREATE SEQUENCE`.
  - 5 view statements over 2 distinct views.
  - No partitions, no materialized views and no dynamic DDL.
  - 8 functions, 3 triggers and 0 `COMMENT` or `OWNER TO`, so 128 non-relation tags per session is ample.

  72 + 55 + 67 + 15 + 1 + 144 + 1 + 5 = **360**. The SQL manifest hash reproduces as `d738a0b0…`. Note: the code version at this head is 45. Migration 0045 adds only grants, so the count is unchanged.
- **Manifest (unchanged).** 760 × 2^20 = 796,917,760. ⌊(4,194,304 − 16,384) / 368⌋ = 11,353. 16,384 + 10,000 × 368 = 3,696,384. Margin 497,920 bytes (11.9%). `temp_file_limit` 655,360 KiB = 640 MiB.

## Answers to the brief's new-content questions

**Do the pinned WAL settings bound WAL on disk during a single-transaction restore?** Not by themselves. They fix when a checkpoint starts and how many spare segments are kept. They do not limit WAL written while a checkpoint runs, and PostgreSQL never makes a writer wait for one. The open restore transaction is not the cause, because PostgreSQL does not keep WAL for open transactions. r4 admits a proof is owed but asks for one that cannot exist (F-CAP4-01). The source has no pins at all (F-CAP4-02).

**Do the lock pins cover a traversal, a dump and a restore running together?** Yes, on paper and with margin. The per-cluster budget charges all three, plus a fourth heavy reader, four light connections and auxiliary holders, all on one cluster: 5,248 against 6,400 lock entries and 12,800 holder entries. In the code these sessions are in fact spread over three clusters, so the real overlap per cluster is smaller. Holders of a shared object use one lock entry, so the lock-entry count is conservative too. r4 takes no credit for fast-path slots or for PostgreSQL's ability to grow these tables into spare shared memory. Both are extra margin. The only gap is evidence for the anchor's restore shape (F-CAP4-03).

## Owner questions, with my recommendations

The seven questions are mostly clear and do not overlap in substance. Q6 and Q7 are shared with the B-3 r5 packet, and Q4 needs plain explanations of its terms (F-CAP4-04).

1. **Count space, files, storage files and payloads while the source is stopped.** Clear. **Yes.** It is the only way to refuse an oversized instance before anything starts.
2. **A separate memory limit for the control processes.** Clear. **Yes.** It keeps a database spike from killing the key holder, and the attempt stays fenced if the key holder is lost. It comes back as B-0d r5 for ratification.
3. **Hard disk quotas set by the owner tool.** Clear. **Yes.** Note that a quota turns a WAL overrun into a database crash. That is safe, because the attempt stays fenced. But it is why the WAL lines must be qualified properly first (F-CAP4-01, F-CAP4-02).
4. **Reserve now, measure recovery writers at Gate C.** Clear once its terms are explained. **Yes, decided together with SC-8.** The check must come before the migration is marked as started, because after that point there is no exit without writing.
5. **Check content sizes just after read-only startup.** Clear. **Yes.** The startup writes are small and already reserved. A refusal leaves the same safe hold.
6. **Comparison database and unpacked archive on the verification disk.** Clear. **Yes**, as one decision shared with B-3 r5 and R13 r2. Both fit, with about 640 MiB of nominal slack, and the comparison inputs stay in one class.
7. **How to create the empty comparison database.** Clear in intent, but "public initializer" should say "PostgreSQL's standard `initdb` tool". **Prefer `initdb`** once its full program and file-access proof is done. The independently prepared empty database is a sound fallback. Decide it once, for both packets.

If r5 chooses route (a) in F-CAP4-01, add an eighth question: "May the WAL limits on the verification disk rest on full-size measurements with a safety margin, with a hard quota that stops the attempt safely if they are exceeded?" I would recommend yes only together with route (b) for the verifier, where that is cheap.

## Disclosures

1. **Material findings.** F-CAP4-01 and F-CAP4-02 (Medium), and F-CAP4-03 and F-CAP4-04 (Low). There is no new serious challenge. SC-CAP-02, SC-R4-1 and SC-R5-INIT are carried by r4 as the author states, and I did not re-review them. I also correct one premise of the brief: open transactions do not hold back WAL recycling in PostgreSQL. I launched no agents. My tools were file reads, grep, SHA-256, a small Python SQL statement counter and pure-Python arithmetic. I also unpacked four source files from the bound PostgreSQL 16.15 archive into a private scratch folder to read them.
2. **Realized results and gate evidence.** None. This is a static review. I ran no PostgreSQL, tests, cgroup or quota operations, mounts, sudo or owner-tool actions, and prepared no gate evidence.
   - **Examined:**
     - every r4 table total, slack figure and derivation listed above;
     - all 63 r4 input bindings against S, which all match, and six code files against commit `8e8294e`, which all match;
     - the schema-44 SQL, which I counted myself;
     - the PostgreSQL 16.15 sources: `KeepLogSeg`, `XLOGfileslop`, `XLogCheckpointNeeded`, `CalculateCheckpointSegments`, `InitializeMaxBackends`, the lock-table sizing and `XLogSaveBufferForHint`;
     - the B-3 launch arguments, the anchor and verifier restore paths, the archive tar writer and reader, and the live `initdb` flags.
   - **Not examined:**
     - real checkpoint durations, WAL volumes, lock peaks, memory use or filesystem geometry;
     - how the verifier cluster is created, and its checksum state;
     - B-3 r5's runtime traces;
     - r4 text carried unchanged from r3 beyond the questions asked;
     - the live worktree.
   - **Estimates, not measurements:**
     - the 176 MiB per-checkpoint tolerance and the source WAL worst case. Both come from PostgreSQL's recycling rules and the heap page bound, not from runs.
   - **Materiality basis:** 0.42 §§B3 and B5, Q-1, r8 §1.1, C2, the no-spill decision and B-0d r4, as bound by r4.
3. **Variants.** I evaluated no analysis variants on realized or held-out data. On paper I compared two repair routes for the WAL lines: a measured envelope under a quota, and structural limits (`wal_level=minimal` for the verifier, input pacing for the anchor). I compared them by realizability and by owner. I did not choose for the owner or the B-3 author. Earlier unrecorded work by others is unknown.

This check relies on ratified D3/D4 texts, not on D1 or D2 authority, so no D1/D2 tension search applies. It changes nothing that is retained or projected. This file is the only file I wrote in the repository.

## Inputs bound by SHA-256

`R` is the repository root. Paths without `R/` are in the read-only snapshot S (`R/.dev/wip/i16c/snap-b3r5`), an export of commit `8e8294e56b71ef8f142b8585ce727f003a4901a1`. The files below match that commit.

| Input | SHA-256 |
|---|---|
| `R/.dev/wip/i16c/capacity/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r4_2026-12-20.md` (subject) | `4f12773bfdfa22137cdd5e6349dad24de7b6296f49b083a1bc9d12203cbf5d61` |
| `R/.dev/runs/s16ccap4/findings.md` (author findings; identical copy at `R/.dev/wip/i16c/capacity/s16ccap4-author-findings.md`) | `ed3ffaef7ea543842653a01be2d74a8d4f9e652b8066ddc0aa8c74ed78340667` |
| `R/.dev/wip/i16c/capacity/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r3_2026-12-20.md` | `b8760d6b2dd56619f3c81a8696dd654478bc3134eb6b891fdc4fe57629fb149f` |
| `R/.dev/wip/i16c/capacity/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_R3_Claude_Delta_Check_2026-12-20.md` | `bca8e292809954ec719acbce0d31f2926cfb93d304896e69db4ca5575530194b` |
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r5_2026-12-20.md` | `c732490bb304e89267c37d304b4387716568f136e124dcb283c6d42b1f1a7b1b` |
| `src/upms/gateb_b3_workload.py` | `26b6f303acd166d8de0795d06061fa1d391afac4ab820d7d44d843244734170b` |
| `src/upms/archive.py` | `db9e6d61c63e5ceb7bfe9b7e0fb4d0da0e13ad070937946e0546ae81becb6fe1` |
| `src/upms/upgrade_capture.py` | `f7b2d9166b85585b217eedbe3225cd72ca9c268099669b4070a61894c132d3c0` |
| `src/upms/cli.py` | `45943d0e37dd3953c54c2d98339a873b8e1b3a0a31b20aa196ad1d3ae78c1d4e` |
| `src/upms/restore_command.py` | `55cc2e000f6e8afd22e471afc6f1d352e3aeaaf8bfbdad2aa25fb3e8541b7dbd` |
| `src/upms/db/migrate.py` | `180372f308baeda6f93f7fa8807f6566d1e75066469e4ea8887b011b05c21ee0` |
| `src/upms/gateb_protocol.py` | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| Schema-44 SQL manifest (37 files through 0044, r4 §8 construction) | `d738a0b0b1d189584c2463b375964c266d316558c3ced5f307b03f59b43681c0` |
| `R/.dev/fixtures/b3-pg-16.15/postgresql-16.15.tar.bz2` (read only: `xlog.c`, `bufmgr.c`, `postinit.c`, `lock.c`) | `c1575341fa7bd40f5274ea465b34390f4dc64cdd0770af327005caaeb9f6b7ed` |
