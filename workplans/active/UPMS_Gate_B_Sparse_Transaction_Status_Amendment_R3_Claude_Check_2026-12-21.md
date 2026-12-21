# Sparse `pg_subtrans` amendment, draft r3: check

**Claude check, not an independent review: the same model family wrote the draft.** Claude Opus 5.5, SSDP 7.2.1, 21 December 2026.

Subject: `UPMS_Gate_B_Sparse_Transaction_Status_Amendment_Draft_r3_2026-12-21.md`, SHA-256 `d224115ca9fc016e614cd62bd84a1609adc83eb4188db21e3610c92519507cb5`. R is the repository's `.dev` directory. Texts and code were read in the export of a7b1a30.

## Verdict: PASS with repairs

The rule itself (SP-1 to SP-3) holds. I found nothing unsafe that it admits. Two statements the owner would rely on are wrong or incomplete (F-SP3-01, F-SP3-02); repair them before ratification. The other four are small. No new SERIOUS CHALLENGE. F-L1-01 against layout r5 line 83 and capacity r6 line 38 is real: I reproduced the hole on PostgreSQL 16.15.

## Findings

**F-SP3-01 · Medium · §2: "I tried to force that by delaying the WAL writer as far as the settings allow … Both times the recovered counter was ahead of every page on disk."**
- The third script sets `wal_writer_flush_after=0`. That makes the WAL writer flush at once; the largest value is what delays it. So the test did not do what the text says.
- The state is easy to reach. One open transaction made 400,000 subtransactions (temporary-table inserts) with only `wal_writer_delay=10s`, then every server process was killed. Status pages were on disk up to page 163; the recovered counter was 731, on page 0. With default settings the counter stayed ahead.
- Reproduced, once. The pages ahead were dense. I made one attempt at a hole ahead of the counter and it also came out dense, so "not seen, but not ruled out" stays true. §3 does not depend on this.
- Repair: replace the two sentences with this result, and drop "as far as the settings allow".

**F-SP3-02 · Medium · §5: "The product owner accepts that a database in one of these states is refused."**
- The check sees only the shape of a file. A dense copy removes the holes and the same database then passes, with no proof of the kind §5 asks for.
- Case: a cluster with `track_commit_timestamp` turned on later holds. After `cp -a --sparse=auto` it still holds; after `cp -a --sparse=never` the predicate admits it and it starts. Reproduced with my own copy of the predicate, not the product check.
- This matters because layout r5 §7 describes adoption as a copy into `live` (case A2, "a complete copy"). The copying tool would decide the outcome. §5 offers the dense copy only in its last row.
- The copy keeps every byte, so this is not data damage. It is an exclusion the owner would think is firm and is not.
- Repair: say that the exclusion applies to files that are sparse when observed, that a dense copy clears every row, and that OI-3 must decide whether adoption may do that for `pg_commit_ts`, `pg_wal`, `pg_serial` and relation files.

**F-SP3-03 · Low · SP-4: "counts each status page it may write as newly allocated, whether the page lies inside the file or past its end".**
- The current page is normally allocated already. In my pinned source run the allocation stayed at 16,384 bytes. Capacity r6 line 87 says to count blocks already charged once, so SP-4 double counts that page and conflicts with it.
- Repair: "counts each status page it may write that is not already allocated".

**F-SP3-04 · Low · §1 and §3 leave out physical backup and restore.**
- `pg_basebackup` leaves out the contents of `pg_subtrans`. A restored copy then made a 90,112-byte segment with 8,192 bytes allocated after its first start and clean stop, with no crash of that copy. Reproduced. SP-3 admits it, correctly.
- `physical_restore.py` also copies a halted standby's directory whole (`_promote`, `shutil.copytree`). It is ordinary restore, outside Gate B, and it does not copy `live`. So §3's sentence about Gate B is true, but SP-4's "a later contract" reads as if no such copy exists today.
- Repair: one sentence naming both.

**F-SP3-05 · Low · wording that carries authority outside §4.**
- §5 states the owner's acceptance as a fact and puts a duty on OI-3. Neither is in the proposed text of §4. Repair: put both to the owner as part of the question.
- §8 (d) says Gate B "only reads" the directory. Layout r5 §4.5 admits the source server's writes under `pg`. Repair: "it needs a new writer on `live/pg`, which nothing authorizes".

**F-SP3-06 · Low · SP-3 and §10.**
- "Sparse" is not defined. The code and capacity r6 line 42 use `st_blocks × 512 < st_size`. Repair: say so in SP-3.
- §10 has no negative for a valid sparse segment whose stop is unproved (PID file present, or control state not shut down), and none that runs FIRST and the service check on the same trees. F-L1-03 shows those two already differ. Repair: add both.

## Answers

1. **SP-3.** Exact and checkable. FIRST and the service both check the PostgreSQL version, catalog version and shut-down state, then walk the tree. The new part is to list `pg_twophase` in the same observation; `check_live_project` receives only `live` today. Four hex digits and 1 to 32 pages match PostgreSQL's 65,536 numbers per segment.
   - **Empty `pg_twophase`:** yes, it is proof at a clean stop. While running, the directory was empty although a transaction was prepared. The shutdown checkpoint wrote the file. After the commit and another clean stop it was empty. A start with `max_prepared_transactions=0` refused and left the file in place. Reproduced.
   - **Lawful cases refused:** a sparse segment beside a prepared transaction. From my knowledge of the source, PostgreSQL rebuilds that status at startup, so it would be safe. UPMS does not use prepared transactions and the source launch pins them to 0, so the refusal costs nothing. A segment with a partial last page after a disk-full or power failure would also hold; not tested.
2. **Capacity.** True for Gate B, by reading: capture and comparison use `pg_dump`; the image working copy copies the image, not `live`; exchange and retention move names; release clears fences; teardown of a filled instance is refused. Corrected-stage, in-place and retained-original writers are held, so I could read only their texts. No existing figure is contradicted apart from F-SP3-03. The source line's 16 MiB for control and other non-WAL growth covers the one current page. `tree_size` in `archive.py` counts apparent size and is a separate, more cautious figure.
3. **Answers to F-SP-01 to -05.** True, with two limits. F-SP-02's exclusion is weaker than stated (F-SP3-02). F-SP-03 is accepted in part, and the draft says so.
4. **Exclusions.** The code sets neither commit timestamps nor `wal_init_zero=off`, uses no serializable isolation, and has no hash index in its migrations. The logical restore builds a new cluster with `initdb`, so that way in exists as code; it still ends at held adoption, as §5 says.
5. **Replacements.** Both quoted passages match lines 83 and 38 of the files with the bound hashes. "sparse regular data" occurs once in capacity r6. I found no other ratified sentence that forbids sparse files. Capacity r6 line 42 (dense relation files) stays consistent, and M5 needs no change.
6. **Evidence.** The script and log hashes match, and the table matches the log. Only F-SP3-01 is overstated. The logs name the filesystem "ext2/ext3" because the tool cannot tell them from ext4; it is ext4.
7. **Simplest rule.** Nearly. SP-1 to SP-3 are enough for the refusal. SP-4's first sentence repeats `L`; the rest is a useful reminder. The `pg_twophase` condition is not strictly needed but is cheap. I would keep the shape of the rule.

## Examined and not examined

- **Read:** the draft; layout r5 §§2 to 10 and its ratification; capacity r6 §§1 to 4, the package ratification and the adopted errata; the L1 review; the Codex review of r1; the scripts and logs; the stopped proofs, inventory and project walks, source launch, FIRST, physical restore and backup code at the relevant places.
- **Run:** PostgreSQL 16.15 over TCP, one cluster at a time: prepared transactions, pages ahead of the counter, a pinned source run with a dump over a sparse tree (holes unchanged), backup and restore, dense copy, and GiST, GIN, TOAST and vacuum load with two crashes (no other sparse file). Script and four logs: `R/runs/sparse3rev/`. Script SHA-256 `78969cf5ceb7c5b0e2f95165a3deda9d409b46743e4dc50281d0ed1e77c1c546`. All servers are stopped and the data directories deleted.
- **Not run, probes stopped at the coordinator's request to free the CPUs:** a second attempt at a hole ahead of the counter; repeats of any case; UPMS's own schema and restore commands.
- **Not examined:** product tests; FIRST, PREPARE or the source launch with a sparse tree; real quotas, LUKS or a machine failure; the PostgreSQL source itself (statements about it are from knowledge, or from the Codex review).

## Closing statements

- **Material findings:** the six above, from my reading and probes. No other tool or model gave findings, and I started no agents.
- **Realized results or gate evidence:** I produced and reviewed fixture evidence for a design question. It is not gate evidence for an installed system, and no scientific results were involved. What I examined and did not is listed above.
- **Variants:** one draft was judged. The pages-ahead case ran under two settings, default and `wal_writer_delay=10s`, and both are reported. Its first version is discarded, because the loop gave out no subtransaction numbers. One index-load run failed on a type error and was rerun. The criterion was fixed beforehand: does the state occur, and does SP-3 admit it. Runs 1 to 4 are kept in order.
- **Recorded tensions:** I searched the export's work plans, history, code and tests for sparse or dense file rules, `pg_subtrans`, commit timestamps and F-L1-01. I found F-L1-01 (open), F-L1-03, the Codex findings, HP-6, OI-3, and R2-04 on commit timestamps in a logical restore. I could not reach private records, and I did not search Git history, GitHub issues or the tree being edited by another program.
