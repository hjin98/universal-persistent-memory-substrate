# UPMS Gate B: sparse `pg_subtrans` files, amendment draft r5

**Unratified draft**
**Date** 21 December 2026 · **Protocol** SSDP 7.2.1 · **Domain** D3 (layout) and pilot profile capacity
**Author** Claude (Anthropic, Opus 5.6, the integrating session; drafts r1 to r4 by Opus 5.5)

This replaces draft r4 (SHA-256 `4e7b62d5f1487f8298ce9f41357d3269dbf6dcaf1d50243f94f5832f9091e069`). Gemini Helium reviewed r4 across model families: **PASS with repairs**, no new challenge to the proposed rule (`UPMS_Gate_B_Sparse_Transaction_Status_Amendment_R4_Gemini_Review_2026-12-21.md`, SHA-256 `95473065ae276f9a167b93d19a253ef7497c7869c1b500152cd33a04c96cbee0`). r5 makes those repairs; §7 lists them. The rule itself changes in one word: SP-4 now says "fully allocated". The review did not see r5.

It answers the SERIOUS CHALLENGE F-L1-01 of `UPMS_Gate_B_Installed_Data_Dir_Layout_L1_Claude_Review_2026-12-21.md`, which Codex and Gemini both upheld. Earlier: Codex reviewed r1 as NO-PASS (`…_R1_Sol_Review_2026-12-21.md`), OpenAI's content filter stopped its review of r2, and a Claude agent checked r3 (`…_R3_Claude_Check_2026-12-21.md`, not independent). It needs the owner's ratification.

## 1. The problem

Two ratified texts refuse every sparse file in the stopped `live` tree:

| Text | SHA-256 | Words |
|---|---|---|
| Layout r5 §4.1, line 83 | `16d9e8b1ba2447de15329045f63b59860f4e37ba4b68466da22e9dda834e6e10` | "no file is sparse, and there are no aliases" |
| Capacity r6 §2, line 38 | `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b` | "Hold for a changing or unknown entry, sparse regular data, …" |

PostgreSQL 16 breaks that rule in ordinary use. `pg_subtrans` has no WAL of its own. At startup PostgreSQL zeroes, in memory, only the pages from the oldest active transaction to the next one. Eviction, a checkpoint or the clean stop later writes them at their proper offset. Pages before them that were never written stay a hole.

A copy restored from a physical backup gets the same hole after its first start and clean stop, because the backup leaves out the contents of `pg_subtrans`.

So an ordinary crash and recovery, or a physical restore, can make a healthy database fail enrollment, PREPARE and the source launch. It fails closed. No step that Gate B now authorizes removes the hole.

## 2. Evidence

PostgreSQL 16.15, ext4, checksums on, no prepared transactions. Each row is one cluster: checkpoint, *n* committed transactions, SIGKILL, start, clean stop. It then ran 6,000 more transactions, a vacuum, a checkpoint and a clean stop; then 9,000 more, SIGKILL, start and clean stop. Every stop was confirmed by exit status and `pg_control`. Every regular file that a walk of the data directory yields was examined. (The log names the filesystem `ext2/ext3`, the label that `stat -f` gives ext4; the mount table says ext4.) The table gives the data extents of `pg_subtrans/0000` in KiB; the rest is hole.

| *n* | After the first recovery | After 6,000 more and a clean stop | After the second crash and recovery |
|---:|---|---|---|
| 3,000 | dense | dense | 0–40, 72–80 |
| 12,000 | 0–8, 48–56 | 0–8, 48–80 | 0–8, 48–80, 104–112 |
| 40,000 | 0–8, 152–160 | 0–8, 152–184 | 0–8, 152–184, 216–224 |

- **No existing hole was filled in these runs.** The file only grew at its end. Transaction numbers only advance, so PostgreSQL has no cause to write an earlier page again.
- **A hole ahead of the counter was not seen, but is not ruled out.** Status pages can reach the disk ahead of the recovered transaction counter: with a 10-second WAL writer delay, one open transaction with 400,000 subtransactions left pages up to number 163 on disk, and the counter came back on page 0. Those pages were dense. This run is the Claude check's, not the main script's (script `78969cf5ceb7c5b0e2f95165a3deda9d409b46743e4dc50281d0ed1e77c1c546`, output `5adb1203fe1b062bec46a525db6785f05169135d8dd824ab961e20e7f921203a`; the script hash is of its last saved form). It was seen once: the check's first run left no page past 0 on disk (output `22f96332eef4a72ead5b04d1cc731f3318822e7227f9d1587a146214f89afa0f`). A failure of the whole machine was not tested. §3 does not depend on this.
- No other file was sparse in these runs, and `pg_twophase` was empty each time.
- An earlier attempt of mine (probe 3) found no page ahead of the counter, but that shows nothing. It set a 10-second WAL writer delay together with `wal_writer_flush_after=0`, which makes the writer flush at once. It also ran more than a million separate commits, and writing out an old commit-status page flushes the WAL too. Script `4afe60b012b93e2937cb83912bb0f58b7f478e308292b1494bb404f797a32c25`, output `6dd933bdb3a981bccfdd29a102797a8e412347ef1b0248e2239d46a9a47576df`.
- Main script SHA-256 `6136e93c32456b32e0bcd64ed93f120d15920e4d1980a4a745e58b64e0b811bb`, output SHA-256 `022b986ae7ef6ab8e56949436fa66044b1490b37a17d4e28e141bfb8cc5e4618`. Codex's own fixture shows the same shape. The backup, restore, subtransaction and prepared-transaction cases are in the Claude check, one run each.

*n* counts loop commits with asynchronous commit, so a crash can lose the last of them. Neither *n* nor any number of later transactions is a threshold.

## 3. Why the rule exists, and why this case is safe

- **Damage.** A hole reads as zeros. In a table, index, commit-status or WAL file that can mean lost data. `pg_subtrans` matters only to transactions still running or prepared. A cleanly stopped cluster with an empty `pg_twophase` has neither: a clean stop writes every prepared transaction to that directory. The next start then zeroes only the page of the next transaction number.
- **Capacity.** A hole can hide demand if it fills later or is copied out in full. Here neither matters. Holes behind the transaction counter are not written again. If a hole ever lay ahead of it, a later write there would allocate one 8 KiB page, the same as a page added at the end. That is ordinary growth of a running server, about 8 KiB for each 2,048 transactions, and it belongs to the write demand of the step that runs the server. Gate B captures by logical dump and builds the stage from that dump; it does not copy the live directory byte for byte. Ordinary physical restore does copy a standby's directory, but not `live` and not within Gate B. So allocated bytes are the true resident use, and `L` keeps its ratified definition.

## 4. Proposed text

**SP-1 (layout r5 §4.1, line 83).** Replace the whole bullet with:

> - no file is sparse, except a `pg_subtrans` segment under SP-3 (capacity r6 line 38), and there are no aliases (`gateb_project_quota.py:129–162`);

**SP-2 (capacity r6 §2, line 38).** Replace "sparse regular data" with:

> sparse regular data other than a `pg_subtrans` segment under layout rule SP-3

**SP-3 (new; layout §4.1, after the entry rules).**

> At a stopped observation of the pinned PostgreSQL 16 cluster, a `pg_subtrans` segment may be sparse (allocated bytes below its size, `st_blocks × 512 < st_size`) when all of these hold in the same observation:
> - the positive stopped proof of §4.5 holds, and `live/pg/pg_twophase` is empty;
> - the file is directly in `live/pg/pg_subtrans`, and its name is exactly four characters from `0–9` and `A–F`;
> - it is a regular file with link count 1, and its size is 1 to 32 whole pages of 8,192 bytes;
> - every other entry rule holds for it.
>
> A sparse file that fails any of these holds. Dense files keep their existing rules.

**SP-4 (new; same place).**

> The resident use of such a file is its allocated bytes. A step that runs a server on `live` counts each status page that it may write and that is not already fully allocated, whether the page lies inside the file or past its end. A contract that copies the live directory physically must charge these files at full size in its own demand.

## 5. Sparse files that still hold

The rule looks only at files as they are when observed. These stay refused while they are sparse. Every sparse file that SP-3 does not name is refused, whether or not it has a row here:

| Case | Why it holds | Way in |
|---|---|---|
| `pg_commit_ts`, when `track_commit_timestamp` was turned on later | Its contents can matter after a restart, so a hole needs its own proof. UPMS never sets this option. | Restore from an ordinary logical backup into a new cluster |
| `pg_wal`, when `wal_init_zero` was off | A hole may be in needed WAL. UPMS uses the default, which is on. | Same |
| `pg_serial` | UPMS uses no serializable transactions. | Same |
| A relation file with a hash index, or any other relation file | `H` needs dense files. UPMS has no hash index. | Same |
| `pg_xact`, `pg_multixact` and any other cluster file | These hold commit and lock state, so a hole can be lost data. None was seen in the runs of §2. | Same |
| A data directory copied by a tool that makes holes | Nothing shows where the holes came from. A `pg_subtrans` segment in such a copy still passes if it meets SP-3, which is safe for the reason in §3. | Same. A dense copy also passes, with the risk below. |

**This is not a firm exclusion.** A dense copy (for example `cp --sparse=never`) turns every hole into stored zeros, and the same database then passes. Adoption is itself a copy into `live`, so the copying tool would decide.
- If the holes stood for real zeros, the dense copy reads the same and nothing is lost.
- If the holes came from a broken copy or damage, the dense copy **hides the missing data** from this check. PostgreSQL may not notice either: it accepts an all-zero table page as an empty page, even with checksums on.

Two points for the owner, as part of ratification:
1. Is it acceptable that a database in one of these states is refused while the file is sparse?
2. The adoption procedure (OI-3) must then decide, for every sparse file that SP-3 does not admit, whether it may make a dense copy or must refuse the source, and what proof of the source it needs first. Until it does, installed adoption stays held.

## 6. What stays the same

`L`, `N`, `R`, `H` and `P` and all their limits; the fit at FIRST, PREPARE and READER; quota comparisons; the resident credit; the stopped proof; layout M5; the ratified errata; HP-6; every other hold.

## 7. Answers to the reviews

**Gemini review of r4**

| Finding | Answer |
|---|---|
| F-SP4-01, probe 3 and the 400,000-subtransaction run | Accepted. §2 gives the real reason and names the script and output of that run. |
| F-SP4-02, §5 incomplete, dense copies | Accepted. §5 has a row for every other file, states the risk of a dense copy, and owner point 2 covers every case. |
| F-SP4-03, write timing, `pg_twophase`, "fully allocated" | Accepted, except one point. The review reasoned that ext4 may show fewer allocated bytes until the kernel writes a page out. A test shows it does not: 8,192 bytes were reported while the extent was still marked `delalloc`, and 8,192 after `fsync`. |
| F-SP4-04, number of segments | Accepted as a limit, §9. |
| F-SP4-05, filesystem label and file walk | Accepted, §2. |
| F-SP4-06, checks in one pinned observation | Accepted for implementation, §10. |

**Codex review of r1**

| Finding | Answer |
|---|---|
| F-SP-01, challenge upheld; evidence limits | Accepted. §1 gives the mechanism; §2 has extents, transaction order, stop checks, a second crash and the filesystem. SP-3 is tied to the stopped pinned cluster and requires `pg_twophase` to be empty. |
| F-SP-02, commit timestamps, WAL, copies, other status files | Accepted in part: §5 names each case and its way in. The refusal applies to files that are sparse when observed; what a copy may do is left to OI-3. |
| F-SP-03, segment names and sizes | Accepted for sparse files. Not extended to dense files: they pass today, and a dense odd file does no harm that this amendment creates. |
| F-SP-04, unclear charge | r1's charge is withdrawn. §3 shows that allocated bytes are the true resident use, and SP-4 assigns any later page to the step that writes it. |
| F-SP-05, change map | SP-1 replaces the whole bullet and separates the two citations. With no charge, line 32 and M5 need no change. |

## 8. Options considered

| Option | Verdict |
|---|---|
| (a) Admit `pg_subtrans` only, no extra charge | **Proposed.** |
| (b) The same, charged at full size (r1) | Withdrawn. It changes the counters at several ratified consumers and adds no protection that SP-4 lacks. |
| (c) Limit the dense rule to relation files | Rejected. It would accept a hole in `pg_xact` or `pg_wal`. |
| (d) Rewrite the file densely before the check | Rejected. It needs a new writer on `live/pg`, which nothing authorizes. |

## 9. Limits

The evidence covers one PostgreSQL version, one filesystem and simple workloads. It does not prove that no other file can become sparse in UPMS use. Such a file would hold and need its own evidence. SP-3 does not limit the number of sparse segments. In principle 65,536 of them, 16 GiB in apparent size, could pass; a clean stop normally leaves one or two. Only a physical copy at full size would be affected, and SP-4 charges that.

## 10. Implementation and witnesses after ratification

Change `check_live_project` in the service and the resident walk used by FIRST. The stopped proof, the empty `pg_twophase` and the segment entries are checked under held descriptors in the same observation. Witnesses:
1. A real data directory after crash, recovery and clean stop passes at FIRST, PREPARE and the source launch, inside a full instance.
2. The same hole in `pg_xact`, `pg_commit_ts`, `pg_wal`, a relation file and a payload each holds.
3. For a sparse file in `pg_subtrans`: names `00000`, `000a` and `junk`, a size that is not whole pages, 33 pages, a second link, and a file in `pg_twophase` each hold.
4. A source run over a sparse directory ends within its write demand, with the holes behind the transaction counter unchanged.
5. A valid sparse segment with an unproved stop (a PID file present, or a control state other than shut down) holds.
6. A segment that is all hole passes, and so does one with a half-allocated page.
7. FIRST and the service check give the same answer on the same trees for every case above.

## 11. Authority content

Material realized record: none new; the existing counters are unchanged. Reader: the owner and later maintainers. Product inspectability surface: none.
