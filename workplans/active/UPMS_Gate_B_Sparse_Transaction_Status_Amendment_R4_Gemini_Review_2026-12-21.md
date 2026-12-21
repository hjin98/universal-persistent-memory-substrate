# Independent review: sparse `pg_subtrans` amendment, draft r4

**Verdict: PASS with repairs**

Reviewing model: Gemini Helium (cross-family review of a draft written by Claude Opus 5.5).  
Protocol: SSDP 7.2.1.  
Subject: `workplans/active/UPMS_Gate_B_Sparse_Transaction_Status_Amendment_Draft_r4_2026-12-21.md`, SHA-256 `4e7b62d5f1487f8298ce9f41357d3269dbf6dcaf1d50243f94f5832f9091e069` (verified).

The core rule proposed in §4 (SP-1 to SP-4) is sound, minimal, and safe for Gate B's stopped-source scope. I found no new `SERIOUS CHALLENGE` against SP-1 to SP-4. I **uphold the existing `SERIOUS CHALLENGE` F-L1-01** against the two ratified texts: layout r5 §4.1 line 83 ("no file is sparse") and capacity r6 §2 line 38 ("sparse regular data").

Draft r4 should not be ratified verbatim until the wording and evidence inaccuracies in F-SP4-01 through F-SP4-03 (and the small note in F-SP4-05) are repaired or explicitly put to the owner. F-SP4-04 is optional for ratification; F-SP4-06 can wait for D4 implementation.

---

## Findings

### Must repair (or clarify for the owner) before ratification

#### F-SP4-01 · Medium · §2 misstates why `probe3` kept the counter ahead, and omits evidence for the 400,000-subtransaction run
- **Where:** `UPMS_Gate_B_Sparse_Transaction_Status_Amendment_Draft_r4_2026-12-21.md`, §2 bullets 2 and 4.
  - Bullet 2: "with a 10-second WAL writer delay, one open transaction with 400,000 subtransactions left pages up to number 163 on disk, and the counter came back on page 0. Those pages were dense."
  - Bullet 4: "An earlier attempt of mine (probe 3) found no page ahead of the counter, but its settings did not hold the WAL writer back."
- **Concrete case:** `review-evidence/probe3.py` line 23 *does* set `wal_writer_delay=10s`, along with `wal_writer_flush_after=0` (which makes the WAL writer flush immediately when it runs rather than deferring). Its two runs lasted 3 s and 7 s and committed 1,430,570 and 3,296,910 top-level transactions (`review-evidence/probe3.log`). Because `pg_xact` carries `group_lsn`, evicting a dirty `pg_xact` page triggers `XLogFlush(max_lsn)` (`review-evidence/pg-16.15/src/backend/access/transam/slru.c:806`), flushing WAL and keeping the recovered transaction counter ahead of `pg_subtrans`. That is why `probe3` did not leave `pg_subtrans` pages ahead of the counter. Separately, the 400,000-subtransaction run cited in bullet 2 has no script, log, or hash in `review-evidence/`; it appears only as prose in the non-independent Claude check of r3.
- **Reproduced or reasoned:** Verified directly in `probe3.py`, `probe3.log` (hashes match r4), and `slru.c`. Not re-run.
- **Smallest repair:** Correct bullet 4 to state that `probe3` set `wal_writer_flush_after=0` and ran over a million top-level commits (triggering `XLogFlush` through `pg_xact` eviction). In bullet 2, either include the script and log hash or mark it clearly as an external run reported in the r3 Claude check without attached artifacts in this package.

#### F-SP4-02 · Medium · §5 is incomplete and understates the risk of a dense copy on an unproved sparse source
- **Where:** `UPMS_Gate_B_Sparse_Transaction_Status_Amendment_Draft_r4_2026-12-21.md`, §5 table, row 5 "Way in", and owner point 2.
  - Row 5: "A data directory copied by a tool that makes holes | Nothing shows where the holes came from. | Same, or a dense copy made by the owner with the service stopped, before enrollment".
  - Owner point 2: "The adoption procedure (OI-3) must then decide, for `pg_commit_ts`, `pg_wal`, `pg_serial` and relation files, whether it may make a dense copy or must refuse the source."
- **Concrete case:**
  1. `pg_xact` (referenced in §§7 and 10) and `pg_multixact` (and other PostgreSQL directories) are omitted from both the §5 table and owner point 2.
  2. Row 5 implies that every hole made by a copy tool holds, but a sparse `pg_subtrans` segment produced by a copy tool actually *passes* SP-3 (which is safe for PostgreSQL on a clean stop with empty `pg_twophase`, just inconsistent with the wording).
  3. Saying "A dense copy damages nothing" holds only when the input copy was faithful (holes represented real zeros). If a copy tool dropped blocks or a file was damaged with holes, `cp --sparse=never` turns missing bytes into allocated zero bytes and defeats the sparse-file check. In PostgreSQL, an all-zero relation page is treated as a valid empty page even with `data_checksums=on`, so zero-filled damage in a relation file is not guaranteed to be caught by checksums. Listing a dense copy by the owner as a "Way in" for row 5 without that warning can mislead the owner.
  4. Owner point 2 omits row 5 and `pg_xact`/`pg_multixact`, even though OI-3 must decide adoption policy for all sparse cases.
- **Reproduced or reasoned:** Reasoned from draft r4, the PG 16.15 source excerpt (note: `PageIsNew` handling is outside the included excerpt), and a grep of `src/` and `ops-draft/` confirming UPMS never enables `track_commit_timestamp`, `wal_init_zero=off`, `serializable`, or hash indexes.
- **Smallest repair:** Add `pg_xact` and `pg_multixact` (or a catch-all row for other status and cluster files) to §5 and to owner point 2; note that a sparse `pg_subtrans` segment from a copy tool still passes SP-3; and state plainly that a dense copy turns holes into allocated zeros and therefore masks missing data if the hole came from a broken copy or corruption rather than a faithful sparse copy.

#### F-SP4-03 · Low · §1, §3, and SP-4 compress PostgreSQL write timing, the role of `pg_twophase`, and `SYNC_HANDLER_NONE`
- **Where:** `UPMS_Gate_B_Sparse_Transaction_Status_Amendment_Draft_r4_2026-12-21.md`, §1 paragraph 2, §3 bullets 1–2, and SP-4.
- **Concrete case:**
  1. §1 says "At startup PostgreSQL zeroes only the pages from the oldest active transaction to the next one, and writes them at their proper offset." In `subtrans.c:249-277` and `slru.c:280-313`, `StartupSUBTRANS` only zeroes those pages in shared memory; they are written to disk later by eviction (`SlruSelectLRUPage`) or checkpoint/shutdown (`CheckPointSUBTRANS` → `SimpleLruWriteAll`, `slru.c:1166-1213`).
  2. §3 says "`pg_subtrans` matters only to transactions still running or prepared. A cleanly stopped cluster with an empty `pg_twophase` has neither". Even with prepared transactions present, PostgreSQL reconstructs their `pg_subtrans` entries from `pg_twophase` (`twophase.c:2085,2271`). Requiring `pg_twophase` empty is still good and right, because it ensures `oldestActiveXID == nextXid` at startup (`xlog.c:5528`)—so startup zeroes only the single page of `nextXid`—and enforces `capacity r6`'s no-prepared-transactions rule.
  3. `pg_subtrans` initializes with `SYNC_HANDLER_NONE` (`subtrans.c:196`), so `slru.c:892,1211` never fsyncs it. On ext4 with delayed allocation, right after a clean stop and before kernel writeback, dirty pages written by `SimpleLruWriteAll` (up to 32 pages / 256 KiB for `NUM_SUBTRANS_BUFFERS`) can transiently show fewer `st_blocks` than will be allocated when flushed. Likewise, if an 8 KiB page is half-allocated on a 4 KiB-block filesystem (one 4 KiB block allocated, one 4 KiB hole), SP-4's phrase "not already allocated" is slightly ambiguous about the remaining 4 KiB.
- **Reproduced or reasoned:** Verified in `review-evidence/pg-16.15/src/backend/access/transam/subtrans.c`, `slru.c`, `twophase.c`, and `xlog.c`. Delayed-allocation timing on ext4 is reasoned, not reproduced.
- **Smallest repair:** In §1 say "zeroes … in memory; eviction or checkpoint writes them at their proper offset"; in §3 state that empty `pg_twophase` bounds startup zeroing to `nextXid`'s page (as well as confirming no prepared transactions); note the `SYNC_HANDLER_NONE` / no-fsync caveat for resident bytes; and change SP-4 from "not already allocated" to "not already fully allocated".

#### F-SP4-05 · Low · `probe2.log` prints `ext2/ext3`, not `ext4`, and `probe2.py` follows symlinks via `os.stat`
- **Where:** Draft r4 §2 ("PostgreSQL 16.15, ext4 … Every file in the data directory was examined") vs `review-evidence/probe2.log:1` and `review-evidence/probe2.py:16-19`.
- **Concrete case:** `probe2.log:1` records `postgres (PostgreSQL) 16.15 | ext2/ext3` because `stat -f -c %T` reports `ext2/ext3` for ext4 on Linux (shared superblock magic). The log alone therefore does not prove ext4. `probe2.py` also calls `os.walk(pg)` without `onerror` and `os.stat(p)` rather than `lstat`.
- **Reproduced or reasoned:** Read directly from `probe2.py` and `probe2.log` (hashes match r4).
- **Smallest repair:** Add a brief parenthetical in §2 noting that `stat -f -c %T` prints `ext2/ext3` for ext4, and say "every regular file yielded by `os.walk`".

---

### Optional / can wait for implementation

#### F-SP4-04 · Low · SP-3 sets no cap on the number of sparse `pg_subtrans` segments
- **Where:** Draft r4 SP-3, bullets 2–3.
- **Concrete case:** Up to 65,536 sparse 256 KiB files (`0000`–`FFFF`) with zero allocated data blocks pass SP-3 and stay below `N = 80,000` inodes and `L = 1 GiB` allocated bytes, while carrying 16 GiB of apparent size. On a clean stop with no running transactions, `TruncateSUBTRANS` (`xlog.c:6943`, `subtrans.c:338-354`) normally leaves 1 segment (or 2 if `nextXid` sits at offset 0 of a segment). Because Gate B uses logical dump rather than physical copy, this does not threaten Gate B disk limits, though it could surprise a future physical-copy contract under SP-4 or slow directory walks.
- **Reproduced or reasoned:** Reasoned from `slru.h:33`, `subtrans.c:338-354`, `xlog.c:6943`, and `capacity r6` line 32.
- **Smallest repair:** Add one sentence in §9 or SP-4 noting that segment count is uncapped (apparent size up to 16 GiB across 65,536 files).

#### F-SP4-06 · Low (implementation) · Present service and FIRST checks do not yet enforce SP-3 in one pinned observation
- **Where:** `src/upms/gateb_recovery.py:46-56`, `src/upms/instance_layout.py:126`, `src/upms/gateb_entry.py:570-571`, `src/upms/gateb_b3_helper.py:248-249`, and `ops-draft/upms-luks.sh:2006-2012`.
- **Concrete case:** `check_live_project(live)` takes only `live` (no `pg` descriptor or stopped proof). `check_live_inventory` checks `empty=name == "pg_tblspc"` and does not check `pg_twophase`. Callers run `stopped_system_identifier`, `check_live_inventory`, and `check_live_project` sequentially without proving `pg_twophase` stayed empty or that `pg_subtrans` was not swapped. `fixture_first_live` still runs its own `os.fwalk` loop separate from `check_live_project`.
- **Reproduced or reasoned:** Read directly from source.
- **Smallest repair (at implementation):** Check `pg_twophase` emptiness, stopped proof, and `pg_subtrans` segment entries under pinned descriptors in the same observation; use strict ASCII `re.fullmatch(r"[0-9A-F]{4}", name, re.ASCII)`; share or parity-test FIRST and service logic (draft §10 witness 6); and consider adding witness cases for an all-hole segment (0 allocated bytes) and a half-allocated 8 KiB page.

---

## Answers to the review questions

1. **Are the PostgreSQL claims true in the source?**  
   Largely yes. `subtrans.c`, `slru.c`, `slru.h`, `twophase.c`, `xlog.c`, and `basebackup.c` confirm:
   - `pg_subtrans` has no WAL and no fsync (`SYNC_HANDLER_NONE`);
   - `basebackup.c:160-161` excludes `pg_subtrans` contents;
   - `StartupSUBTRANS` zeroes `[oldestActiveXID .. nextXid]` in memory (not immediately on disk—F-SP4-03), and later eviction or checkpoint/shutdown writes dirty pages at `rpageno * 8192` (`O_RDWR | O_CREAT`, `pg_pwrite`), leaving earlier unwritten pages as holes;
   - on a clean shutdown (`DB_SHUTDOWNED`), `CheckPointGuts` calls `CheckPointTwoPhase(checkPoint.redo)` (`xlog.c:7127`), which writes every valid prepared transaction to `pg_twophase` (and if `max_prepared_xacts == 0`, none can exist). With `pg_twophase` empty, `PrescanPreparedTransactions` returns `nextXid` (`xlog.c:5528`), so `StartupSUBTRANS` zeroes only the page containing `nextXid`, and no running/prepared transaction needs older `pg_subtrans` contents;
   - later writes go to `nextXid`'s page and newer pages via `ExtendSUBTRANS`/`SubTransSetParent` (unless a hole lies ahead of `nextXid`, in which case writing that page allocates one 8 KiB page);
   - segment numbering uses 32-bit XIDs ÷ 2,048 XIDs/page ÷ 32 pages/segment = `0x0000`–`0xFFFF`, formatted with `%04X`, so 4 uppercase ASCII hex characters and 1–32 whole 8,192-byte pages are exact.  
   Note: `heapam_visibility.c` and `procarray.c` are not in `review-evidence/pg-16.15/`, so `TransactionXmin` advancement and snapshot-overflow callers were checked by knowledge/comments in `subtrans.c` rather than directly in the excerpt.

2. **Is SP-3 exact, checkable in one stopped observation, and enough?**  
   Yes, once implemented under pinned descriptors (F-SP4-06). It refuses sparse files everywhere except direct `0000`–`FFFF`, single-link, regular, 1–32 × 8,192-byte files in `live/pg/pg_subtrans` when §4.5's stopped proof holds and `pg_twophase` is empty. I found nothing unsafe admitted for Gate B (see F-SP4-04 on uncapped segment count, up to 16 GiB apparent size). A lawful sparse `pg_subtrans` segment beside a prepared transaction would be refused, which is harmless because UPMS forbids prepared transactions. A zero-byte file is not sparse (`0 < 0` is false) and keeps dense rules.

3. **Is SP-4 right that allocated bytes are the true resident use for every ratified or held Gate B step?**  
   Yes, with the small `SYNC_HANDLER_NONE` / delayed-allocation and half-allocated-page caveats in F-SP4-03. `L` already sums `st_blocks × 512`, `N` counts distinct inodes, and `H` covers only `base/*/` and `global/`. Gate B captures by logical dump rather than physical directory copy; `src/upms/physical_restore.py:156-161` (`_promote`, `shutil.copytree`) is ordinary restore outside Gate B and does not copy `live`. On the pinned source run, `StartupSUBTRANS` plus clean stop writes at most one 8 KiB page (`nextXid`'s page), well inside `capacity r6`'s 16 MiB non-WAL stop allowance. Held Gate C writers (in-place target, corrected stage) must account for any unallocated status page they write under SP-4, and any future physical-copy contract must charge full apparent size (note F-SP4-04).

4. **Is §5 complete and honest, including what it says about dense copies? What should the owner know before answering its two points?**  
   Not quite (F-SP4-02). Before answering points 1 and 2, the owner should know:
   - the same refusal applies to `pg_xact`, `pg_multixact`, and every other file outside SP-3, not only the rows named in §5;
   - a sparse `pg_subtrans` segment created by a copy tool still passes SP-3;
   - a dense copy (`cp --sparse=never`) turns holes into allocated zeros. For a faithful sparse copy (such as valid `pg_commit_ts`, `wal_init_zero=off` pre-allocation, or unused hash-index buckets), the bytes read identically as zeros. For a *broken* copy or corruption that left holes where real data belonged, a dense copy hides the holes from this check and proves nothing about integrity;
   - point 2 should cover all sparse file classes (including `pg_xact`, `pg_multixact`, and unproved sparse copies), not only the four named in the draft.

5. **Are SP-1 and SP-2 exact replacements, and does any other ratified text still contradict them?**  
   Yes. SP-1 matches `UPMS_Gate_B_Installed_Data_Dir_Layout_Proposal_r5_2026-12-20.md` line 83 exactly (and separates the two parenthetical citations). SP-2 matches `UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md` line 38 exactly ("sparse regular data" occurs once there). Searches across the ratified Gate B documents (`layout r5`, `capacity r6`, `B-0d r8`, `owner-tool r4`, `B-3 glue r8`, `R13 socket sidecar r5`, `0.42`, `R13 interfaces r7`, `R13 scratch scope r12`) found no other blanket ban on sparse files. `capacity r6` line 42 (`H`) and `B-3 glue r8` line 110 apply only to relation files, which remain dense.

6. **Does the evidence support each claim made from it?**  
   All six document SHA-256 hashes cited in r4 match the files in `workplans/active/`, and all four probe hashes match `review-evidence/`. Every number in §2's table matches `review-evidence/probe2.log`. Exceptions: the `probe3` explanation is wrong and the 400,000-subtransaction run is missing from `review-evidence/` (F-SP4-01); `probe2.log` prints `ext2/ext3` rather than `ext4` (F-SP4-05).

7. **Is this the simplest sufficient rule?**  
   Yes. Withdrawing r1's full-size charge was right. SP-1 to SP-3 are the smallest rule that resolves F-L1-01 without opening `pg_xact`, `pg_wal`, `pg_commit_ts`, or relation files to unproved holes. SP-4 mostly restates `L` and adds useful guidance for future physical copiers and writers.

---

## Comparison with prior reviews (read after forming my own view)

After reading the draft, ratified texts, code, and PostgreSQL 16.15 evidence and forming the findings above, I read `R1_Sol_Review` and `R3_Claude_Check`. Both confirm F-L1-01 and agree on the 4-hex-digit / 1–32 page geometry and on withdrawing r1's extra charge. Draft r4 fixed most of `R3_Claude_Check`'s points (F-SP3-01 to -06), except the `probe3` explanation slipped (F-SP4-01), §5 still omits `pg_xact`/`pg_multixact` and the corruption-masking caveat for row 5 (F-SP4-02), and SP-4 still says "not already allocated" instead of "not already fully allocated" (F-SP4-03).

---

## Examined, run, and not examined

- **Files read:** `workplans/active/UPMS_Gate_B_Sparse_Transaction_Status_Amendment_Draft_r4_2026-12-21.md`; `UPMS_Gate_B_Installed_Data_Dir_Layout_L1_Claude_Review_2026-12-21.md`; `UPMS_Gate_B_Installed_Data_Dir_Layout_Proposal_r5_2026-12-20.md`; `UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md`; `UPMS_Owner_Ratification_Gate_B_Installed_Data_Dir_Layout_r5_2026-12-21.md`; `UPMS_Owner_Ratification_Gate_B_Package_2026-12-20.md`; later, `UPMS_Gate_B_Sparse_Transaction_Status_Amendment_R1_Sol_Review_2026-12-21.md` and `UPMS_Gate_B_Sparse_Transaction_Status_Amendment_R3_Claude_Check_2026-12-21.md`. Code: `src/upms/gateb_recovery.py`, `src/upms/gateb_project_quota.py` (lines 100–162), `src/upms/instance_layout.py`, `src/upms/gateb_first_write.py` (lines 1–150), `src/upms/gateb_entry.py` (lines 540–595), `src/upms/gateb_b3_helper.py` (lines 230–265), `src/upms/gateb_b3_capacity.py` (lines 1–200), `ops-draft/upms-luks.sh` (lines 260–310, 1150–1185, 1975–2100). Evidence: `review-evidence/probe2.py`, `probe2.log`, `probe3.py`, `probe3.log`; PG 16.15 source files `subtrans.c`, `subtrans.h`, `slru.h`, `slru.c`, and cited sections of `xlog.c`, `twophase.c`, `basebackup.c`, `commit_ts.c`, and `predicate.c`.
- **Commands run (read-only):** `sha256sum`, `ls`, `find`, `grep`, `sed`. No scripts, tests, PostgreSQL instances, or owner tools were executed. No subagents were launched.
- **Not examined:** `UPMS_Gate_B_Sparse_Transaction_Status_Amendment_Draft_r3_2026-12-21.md` (hash checked only); `review-evidence/pg-16.15/` files `clog.c`, `multixact.c`, `varsup.c`, `copydir.c`, `fd.c`; PG 16.15 files outside the excerpt (`heapam_visibility.c`, `procarray.c`, `xact.c`); real ext4/LUKS/quota behavior; test suites; and external skill files outside the export directory (not read, per the brief's boundary limit).

---

## Closing statements

- **Material findings:** Six findings above (F-SP4-01 through F-SP4-06), plus upholding existing `SERIOUS CHALLENGE` F-L1-01 against layout r5 line 83 and capacity r6 line 38. No tools other than read-only file inspection/hashing were used, and no agents were launched.
- **Realized results and gate evidence:** No realized results were produced or run. I reviewed design-amendment text, PostgreSQL source excerpts, and previously recorded probe logs as evidence for a rule change (not installed gate evidence). Null envelope: examined only the files and excerpts listed above; did not run PostgreSQL probes, delayed-allocation tests, `PageIsNew` source verification, product test suites, quotas, LUKS, or installed adoption/recovery paths.
- **Variants:** One draft (r4) was reviewed. No alternate variants were generated or evaluated.
- **Recorded tensions against accepted authority:** Searched the export's ratified Gate B texts (`layout r5`, `capacity r6`, `B-0d r8`, `owner-tool r4`, `B-3 glue r8`, `R13 socket sidecar r5`, `0.42`, `R13 interfaces r7`, `R13 scratch scope r12`), `UPMS_Pilot_Profile_0_60*.md`, `history/SEMANTIC_EVOLUTION.md`, and `workplans/README.md` for `sparse`, `dense`, `pg_subtrans`, `pg_twophase`, `st_blocks`, and `F-L1-01`. Could not reach Git history, issue trackers, private records, or anything outside this export. Found open F-L1-01 against layout r5 line 83 and capacity r6 line 38 (and the related r1/r3 reviews listed in `workplans/README.md:892-898`); found no other contradicting sparse ban in the searched ratified texts.
