# Gate B sparse transaction status, draft r1

**NO-PASS.** SSDP 7.2.1, D3 layout and pilot capacity. GPT-6.2 Sol reviewed Claude's draft across model families. The proposed exception covers a real refusal. Its file rule admits names PostgreSQL cannot
produce, another lawful status file still holds, and its capacity change leaves the resident credit ambiguous.

Subject SHA-256 `8aaf67b0cae7ffdb6d294da772807afcc8a4fe21b08aff30046b39aa6504a91f`, in the supplied export of a7b1a30. The draft, F-L1-01 review, layout r5, capacity r6 and both owner
ratifications were checked by SHA-256. The last two bind the layout and capacity hashes quoted in the draft. R means the repository's .dev directory.

## Findings

**F-SP-01 · SERIOUS CHALLENGE upheld · D3 and capacity.** Layout r5 §4.1:83 says “no file is sparse”. Capacity r6 §2:38 holds “sparse regular data”. My 16.15 fixture recovered after an immediate
stop, saw all 5,000 rows, and stopped cleanly. `pg_subtrans/0000` was 40,960 bytes long, 16,384 allocated, with a hole starting at 8,192. It fails the predicates in `check_live_project` and
`fixture_first_live`. I reproduced the file and clean stop. Claude's F-L1-01 probed the entry refusals with files of the same shape.

- The mechanism is right. SUBTRANS has no WAL of its own. Startup zeroes the range from the oldest active XID to next XID, then SLRU writes at the page's offset. With no prepared transactions
  these can be the same page. An earlier unwritten page can remain a hole. This can also happen when starting from an advanced XID after upgrade. Truncation depends on the oldest transaction
  horizon and checkpoints. Neither the loop counts nor an extra 65,000 transactions give a general threshold or repair deadline.
- The supplied four cases support existence and persistence across one further clean run. Loop counts are neither XID counts nor independent SLRU workloads. The script tests block totals, lacks an
  extent check and does not assert the second stop result. The ext4 claim is consistent with the fixture filesystem report but the supplied log does not record it. The log does not establish the
  whole UPMS envelope or an installed entry.
- Smallest repair. Qualify the exception on the stopped, pinned PG16.15 cluster, with prepared transactions excluded by the admitted profile and its independent proof. A shutdown control state
  alone can coexist with prepared transactions. Existing startup reconstructs their state. Keep the recovery and stop requirements and describe exhaustion of the authorized repair routes as a
  scope limit. [PostgreSQL 16.15 SUBTRANS](https://github.com/postgres/postgres/blob/REL_16_15/src/backend/access/transam/subtrans.c)

**F-SP-02 · SERIOUS CHALLENGE · D3 eligibility.** Draft §4:59 still mandates density everywhere else, and §6:74 defers other cases. After ordinary commits with default commit tracking off, I
stopped cleanly, started with `track_commit_timestamp=on`, read all 5,000 rows, wrote one and stopped cleanly. `pg_commit_ts/0000` was 90,112 bytes long, 8,192 allocated, with a hole from byte
zero. `ActivateCommitTs` creates only the current page if missing. Neither the checked capacity settings nor the R13 live name set excludes this setting or directory. SP-1/2 would still hold it.
Commit timestamps can matter after restart. The smallest repair is to bind a producer and stopped eligibility rule for commit timestamps, including existing file history, or define an explicit
owner-approved exclusion with an adoption path. Reproduced in PostgreSQL. Schema-44 and Gate B entry predicates were outside this probe. [PostgreSQL 16.15 commit timestamps](https://github.com/postgres/postgres/blob/REL_16_15/src/backend/access/transam/commit_ts.c)

- WAL. I reproduced a clean stop with a 16 MiB segment using 28,672 allocated bytes, with `wal_init_zero=off` and recycling off. Capacity r6 §4:159 pins zero initialization at the protected
  launch. A hold is sound for unproved WAL provenance. That setting does not establish how inherited WAL was made or densify it. The stopped-input producer needs a rule for WAL history. A hole in
  needed WAL and a hole in unused space have different effects. [PostgreSQL 16 WAL settings](https://www.postgresql.org/docs/16/runtime-config-wal.html#GUC-WAL-INIT-ZERO)
- Copy. A byte-for-byte checked sparse copy of the clean control made holes in catalog `_vm` forks, `global/pg_control`, `pg_xact`, both multixact subdirectories, `pg_subtrans`, an init cache and
  WAL. The copy still read shut down. `pg_xact/0000` went from dense to 8,192 bytes long and 4,096 allocated. An unproved producer warrants a hold. Proved byte equality establishes that the copy preserved the data. If adoption accepts such copies, bind a dense transfer or an equivalent content and fit proof before FIRST. Gate B stays read-only. PostgreSQL upgrades can transfer
  relation forks and copy transaction status or multixact state, and reset the new XID horizon. A logical restore builds fresh storage. I read those paths and ran no upgrade.
  [PostgreSQL 16 file layout](https://www.postgresql.org/docs/16/storage-file-layout.html), [PostgreSQL 16 pg_upgrade](https://www.postgresql.org/docs/16/pgupgrade.html)
- Other files, by source. `pg_xact` and multixact log extension, with startup trimming. Their ordinary recovery path gives no SUBTRANS-style exemption. `pg_serial` can start zeroing at a nonzero
  page in a segment when it first summarizes serializable transactions and leave that segment at checkpoint. Qualify or explicitly exclude that producer if in scope. `pg_notify` starts with an
  empty queue and extends in order. Spills and temp relations are cleaned at startup or orderly exit, with special crash handling. A crash cut itself fails the clean-stop proof. PG16 writes
  permanent stats sequentially, and ordinary relation extension uses allocated zero writes or fallocate. Unused hash buckets can be native holes in the main fork. Keep the separate H rule for the
  admitted relation set and bind the claimed hash exclusion to the catalog. I did not run these native cases, or test all recovery, temp and fork paths.

**F-SP-03 · High · SP-3: “four to six uppercase hexadecimal digits” and “a multiple of 8,192 bytes”.** By source and arithmetic, SP-3 accepts `00000`, `10000`, `FFFFFF` and length zero. Generic
SLRU scanning accepts 4–6 hex digits. SUBTRANS on the pinned build emits exactly the range `0000` through `FFFF`. PostgreSQL gets the segment number by dividing the 32-bit XID by 2,048 XIDs per page
and 32 pages per segment, then uses `%04X`. Extra spellings can be scanned as segment numbers, and a zero-length file is no completed page write. I found no complete lawful segment excluded by the 8–256 KiB
geometry. Other block-size builds are outside the bound profile.

- Smallest repair. Check every direct entry under the held `pg_subtrans` descriptor, dense or sparse. Require exactly four uppercase ASCII hex digits, a service-owned same-project single-link
  regular file and 1–32 complete 8 KiB pages. If the owner needs to admit empty crash remnants, bind that case as residue with its own evidence. Reject subdirectories, alternate paths and outside
  aliases. Bind the page size and stable stopped observation. Shape alone cannot establish the producer. The claim “less than 256 KiB” in §4:60 also fails for a shaped, entirely unallocated 256
  KiB file. Use an inclusive bound and include extent costs in any physical growth proof.

**F-SP-04 · High · SP-4 and §3:55, “wherever L or a fit against the live limits is computed”.** The max is a reasonable floor for the data charge. It is insufficient wording for all the fits. At
the measured 24 KiB difference, a tree with 1 GiB minus 8 KiB allocated passes the old READER byte limit and exceeds the new one by 16 KiB. Conversely, treating the 24 KiB as already resident when
crediting a hard-cap envelope can falsely make a tight mount fit. The first problem is arithmetic, the second is a counterexample to an ambiguous reading. Neither was run at real quota.

- Keep the inode-deduplicated allocated sum and the planning sum. For the latter apply `max(allocated, round_up(length, 4096))` per eligible segment. Compare kernel usage only with a verified
  allocated observation, including the existing reconciliation of reservations and open-deleted files. Credit only allocated, reconciled bytes against physical free space. Include any hole fill or
  dense transfer that an authorized writer can do in the remaining demand, including metadata and stop costs, once within its existing cap or as an explicit increment. If a tree is proved
  immutable with no copy, its resident physical charge is its reconciled allocated use.
- Name the limit at each consumer. FIRST's A5 fit in this export uses the live project's 2,816 MiB / 92,048 inodes, while READER's baseline is 1 GiB / 80,000. Keep the 1 GiB rule at READER under
  Q-1. PREPARE plan/apply and applicable nonce intent rechecks need both non-inheriting mount physical headroom and independent headroom for the projects that make the pre-launch writes. The
  external ledger has its own physical proof and predecessor growth. PREPARE does not fill these holes. A full custody project must refuse even with free mount blocks. The fixture implements the
  physical leg. The independent project leg remains due.
- Corrected-stage fit remains HP-6. The stage project's 1,536 MiB / 90,000 cap survives exchange through the attempt, and the retained original keeps its own cap. A future copy/build needs a
  producer-specific proof of bytes/inodes through stop and both physical and project fits. SP-4 for `live/pg` proves none of that.

**F-SP-05 · Medium · exact change map and evidence.** SP-1 and SP-2 match real substrings at layout r5:83 and capacity r6:38, and the cited hashes match. SP-4's insertion point is indeed r6:32.
Appending the sentence leaves the row headed “live allocated bytes” with a conflicting sum. Replace that definition and its label, explicitly amend layout M5:95 (“every counting rule stays”), and
cross-reference the fit and credit rules below. The parenthetical at layout :83 cites the project tag/link walker as if it imposed density. It does not. Layout r5 §7's A5 fit and the 20 December
ratification's F-B0D9-01 repeat the fit obligation. R13 r7 T-5 supplies the PG name set under M6 and has no independent blanket sparse ban. I found no third blanket sentence in the searched
authority.

- Draft §8:87 says “existing READER counters”. The full producer is held at B-5b. Bind evidence for allocated bytes, charge, identity and the first refusal at each consumer. Use one stopped walk
  for rule/charge parity, with the existing independent stop, mount, ownership, link, identity and project checks. Witness actual immutable and fill/copy cases, independent physical and project
  shortages, and the separate FIRST, PREPARE, READER and source-launch boundaries. A recovered PG-only tree cannot by itself prove those entry paths.

## Fit and usage map

- Capacity r6 §§2–4 and §6:320 (measurement evidence): L/N/R/H/P, H-to-L consistency, baseline and retained-original charge, limits/reserves and later fit. Apply the planned L to READER. Keep the
  allocated check for H and actual resident credit. Keep actual occupied bytes and measured growth on the allocated basis. Rebind the adopted §4:228/232 errata in `findings-r8.md` and the package
  ratification §§2–3, including F-B0D9-01/02, by explicit reference. The quota still uses kernel units.
- Layout r5 §4.2 M5, §§4.5, 6–7 and HP-6/OI-2, alongside the layout ratification. Bind the new stopped charge here and preserve the stage hold. Keep D4 0.77 §16 and :820, and profile 0.60
  §3.4/D-127/D-143 on application size and the independent reserve. Their held Gate B serving fit is a separate question.
- 0.42 §§B5.3–B5.4, Q-1, producer contracts r8 §1.1 and successor C2 put the full bound at READER, with PREPARE through INVENTORY on the pre-launch writes. B-0d r8 §3 and :107 and owner-tool r4
  §§1–2, 4–5 require physical and per-project readings, fit and quota/reuse reconciliation. B-0d's :107 supersedes the old custody-pin physical reading. Keep kernel units and stop tails. B-3 glue
  r8 Rule 6 repeats the source envelope and B-5b duty. R13 r12 §§5, 6, 8, 9 and its ratification keep scratch scope charges, quota reconciliation and WAL sub-budgets on their own bases.
- `upms-luks.sh` `fixture_first_live` does both an allocated resident sum and a project limit/usage check. Change only the planning fit operand. `check_setup_roots` invokes it for FIRST.
  Setup/open's `measure_storage`, `ProjectQuota.read/check_limits/apply/check_descendants` and `gateb_storage.validate_projects` verify actual quota, tag/link proofs, and receipt bounds. The STUB
  kernel double returns recorded usage. It is no real quota witness.
- `gateb_recovery.check_live_project` tests ownership and density and returns no byte count. `gateb_entry._require_stopped_live` supplies PREPARE/registration and the held READER handoff.
  `gateb_b3_helper` checks the source before launch. `gateb_first_write` currently checks inventory only, and the writer stays held. `_prepare_file_sizes`, `_require_prepare_capacity`,
  `_prepare_capacity` and `gateb_host.allocation_availability/physical_availability/require_capacity` compute incremental pre-launch demand and compare physical availability. The full L observer
  and independent project counterpart still need binding.
- `archive.tree_size` and `Admission.headroom/free_bytes/volume_headroom`, and `resources.Disk.refresh/require_startup/_status` use apparent application bytes and an inheriting-directory
  availability sample. They are separate from L. `gateb_b3_capacity._sample` counts allocated scratch anchor WAL for its sub-budget and has no live L role.

## Simpler rule

Keep one observed type-and-producer rule. Permit documented holes only in file classes whose read/restart behavior or independently verified provenance warrants them. Explicitly bound the
supported producer and adoption path for the other classes. Use the same planning formula for every admitted regular file and keep allocated bytes for the actual-use reconciliation. With the
current dense predicate the formula agrees with allocated bytes for the ordinary dense files on the bound geometry. Retain the separate relation rule and the WAL and status hold where provenance
is unknown. The allocation total is a screening test. Extent coverage and data integrity require their own proof. The F-L1-01 suggestion to exempt all non-relation files and count allocated bytes
would lose both protections.

## Evidence and limits

- Material findings appear above, including the tool-produced measurements and authority checks. No agents were launched. Fixture evidence was produced and reviewed for this design review. The
  acceptance question was eligibility of a clean, stopped source while preserving integrity screening and fit through authorized writes.
- Examined the subject and parents, bound capacity errata, per-entry walks and usage callers above, prior reviews, the supplied probe and output, pinned 16.15 source, and the disposable 16.15
  fixtures. No installed enrollment, owner tool execution, mounted quota test, product test suite, full production workload, all-SLRU sweep, major upgrade, standby restore, corrected stage or
  retained-tree qualification was exercised. The fixture evidence is limited to the reported settings, cases and filesystem.
- Variants. Four fresh local runs chosen before results: clean control, immediate-stop recovery, commit-timestamp activation after clean stop, and sparse WAL with zero initialization and recycling
  off. One paired sparse copy was made from the clean control. The socket path was corrected before the first run. No case was selected by outcome. The supplied four loop settings and F-L1-01's
  separate SIGKILL run are inherited evidence. I did not re-run or count them as my own trials. R/logs/s16csparse1 retains runner, log and server logs. Probe log SHA-256
  `b924380f7938e391e2a9f058ba254cfbe008728486b58ab5bff728b68085c4a3`.
- Searched export workplans, predecessor reviews, ratifications, owner decisions, findings and semantic history using the exact sparse predicates, file classes, version/line names, fit terms and
  finding IDs. Checked hash-bound D4 0.77 in the parent repository. Found Claude's open F-L1-01 against r5/r6 and the known publication/fit gaps in the L1 report, Sol's F-LAY3-07 observation split
  carried in layout r5 §6, and F-B0D8-02/F-B0D9-01 as carried into the owner errata and initial-live fit. HP-6, the full READER work and the ordinary serving hold remain open. No recorded
  resolution of F-L1-01 was found. Claude R2-04 (recovery-image D3 0.2 review, SHA-256 `8c8bdc52e20740833ad7e7d307721bc7f8a9edc6012af5738f2c9fa638409989`, lines 134–154) flagged commit-timestamp
  dependence in logical restore. The owner-bound 0.3 review carries it to D4. This is a related export-eligibility obligation. Git history/native issues, private records and the changing
  integration tree were outside the search.
