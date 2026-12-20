# Gate B capacity amendment r2 · Claude cross-family review

**Date** 20 December 2026
**Protocol** SSDP 7.2.1 (no task or workplan assigns another version)
**Reviewer** Claude (Anthropic, Opus 5.5), a review subagent of the integrating session
**Subject** `UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r2_2026-12-20.md`, SHA-256 `1cff5e9b10d840ef83ed81a44fbea2c0316965209f0fe9fb86aa75a6e56756ff` (matches the brief)
**Author** GPT-6.2 Sol (Codex). This review is cross-family. Claude wrote r1, so this reviewer's family wrote the predecessor. I reconstructed the rules from the governing texts and the code, not from the author's reasoning.

## Verdict: NO-PASS (close)

The structure is sound and most of r1's findings are closed. The manifest arithmetic is exact. The PREPARE and READER split now matches Q-1 and r8 §1.1. The counters are well defined. The ledger formula is right. The memory approach and the traversal recommendation point the right way.

One High finding remains. As drafted, the READER check includes content bounds that nothing can measure on a stopped source: dump bytes, row size, encoded keys and two identifier shapes. Positive READER is therefore unreachable, and the owner questions do not name this. There are also four Medium budget and enforcement gaps. Each has a bounded repair. An r3 with those repairs needs only a delta check, not a full re-review.

## Serious challenge

### SC-CAP-02 · Evidence sequence · I agree it is a true serious challenge

**Route to:** the product owner, as owner of 0.42 §B5 and of successor C2. It relates to SC-8 and should be decided together with it.

**Why it is genuine.** Read literally, the ratified texts give no order in which a positive B-5b READER can happen:
- 0.42 §B5.3 requires "a measured failure-state amplification (forensic guard, retained original)", measured on fixtures.
- Q-1, r8 §1.1 and the C2 B-5b row require the full §B5 demand, including failure amplification, at READER.
- Witness table r7 W28 and SC-8 place the real corrected-stage writer at Gate C. No forensic-guard writer exists in the code at 9b18b69. A grep finds only a `forensic_only` refusal in `archive.py` and a model label in `gateb_protocol.py`.
- The no-spill clarification holds B-5b's READER until the §B5.3 bounds are ratified.

So the measured amplification of the written-target states can only exist after Gate C, and Gate C comes after B-5b. That is a cycle, not a gap in r2. SC-8 already covers the W28 writer witness, but SC-8 does not cover READER's dependence on that measurement.

**Is the proposal lawful under C2?** It is lawful as a proposal. It is not lawful for any agent to adopt. The proposal reserves the Gate C footprint at READER instead of measuring it, and measures it later. That changes the reading of §B5.3's word "measured" for B-5b. Only the owner can make that change, as with Q-1. r2 keeps positive READER held until then, which is correct.

**Two refinements for the owner decision:**
1. Frame it as a reading in the same style as Q-1: "the failure amplification of states created by target writes is reserved at READER at the profile's stated ceilings, enforced by writer guards, and measured before the first target write." The decision then sits naturally beside Q-1.
2. Name where an attempt stops if the Gate C measurement exceeds the reserve: before WRITE, with the PREPARED or START record held, and with lawful exit only through Gate A ABANDON or RESCIND. r2 says "hold all target writes" but does not name the resting state or the exit.

## Findings

### F-CAP2-01 · High · READER content bounds have no lawful producer

**Location:** r2 §4 "Independent limits" (dump ≤ 320 MiB, 8 MiB per payload, log ≤ 32 MiB, keys ≤ 4 MiB); §5 option (b) "Prove the row bound from the stopped cut"; §2 "Treat these as checked profile inputs" (the identifier shapes); Owner question 2.

**Failure scenario.** Q-1 and r8 §1.1 require every READER input to come from the stopped source or from existing immutable artifacts. r2 agrees and rules out SQL after launch. But four of r2's READER predicates depend on database contents:
- **Dump bytes ≤ 320 MiB.** The B-3 helper's data dump is uncompressed: `gateb_b3_workload.py` passes `uncompressed=True`, which becomes `--compress=none`. Its size follows the de-TOASTed row text. TOAST compression ratios can be tens to hundreds to one, so the physical heap size gives no useful bound. No stopped reader decodes heap and TOAST pages.
- **Row ≤ 1 MiB.** This is the same problem.
- **Encoded keys ≤ 4 MiB.** The key set comes from `_key_refs` (SQL) and the key holder. Neither is a stopped producer.
- **`revision_id` and `key_id` shapes.** Schema 44 declares both as unconstrained `text` (`0001_canonical.sql`). The code checks only `unit` and `digest` in `_payloads`. Nothing checks the other two before launch.

So READER either admits on an unproven condition or holds forever. r2 says these bounds "require a stopped-cut producer or an independently proved bound from the supported data shape". Neither exists, and a shape-based bound would be far too loose to use. Owner question 2 approves only the catalog observer and the payload inventory, so these predicates would be ratified with no producer and no owner.

**Repair.** Add an owner question and pick one route:
- **(recommended)** Treat these as content-admission checks at the first phase whose writes depend on them. Run them after the source starts and before the first image byte, using streaming aggregates with no sort under the no-spill settings. A refusal keeps the same PREPARED hold as a READER refusal. This is lawful only if the owner reads Q-1 and §B5.4 that way. The writes the source makes before the check (startup, WAL and control files) are already reserved at READER by the "source postmaster" line, so no unreserved write happens first.
- Or commission a stopped heap and TOAST reader. I do not recommend this. It is a large, unqualified D4 component.

Also name the check point and the refusal label for the identifier shapes. `key_version` is `integer CHECK (key_version >= 1)`, so it has at most 10 digits. The 19-digit allowance in r2 is conservative and harmless.

### F-CAP2-02 · Medium · The archive opener's line cannot hold an admitted archive

**Location:** r2 §4, "Decompress · archive opener", 1,024 MiB.

**Failure scenario.** `archive.open` (`archive.py`, around lines 930–960) decrypts the whole archive to `archive.tar.zst`. It then extracts every member into `parts/` and unlinks the compressed file only in `finally`. So the compressed file and all the extracted parts exist at the same time.

Take an admitted archive at its 512 MiB cap. The payloads are encrypted and so incompressible. The extracted parts are then at least about 512 MiB. Rounding 10,000 payload files to 4 KiB blocks adds up to 39 MiB. The peak is at least 1,063 MiB, which is over 1,024. If any part compresses well, the extracted size has no bound at all: the opener has no byte or member limiter, and the manifest that lists part sizes is itself inside the tar, so it cannot be checked first. r2 says "Validate its pinned metadata and expansion limits before use", but the current code has no point where that can happen.

**Repair.** Make a decompressed-byte and member-count limiter in the opener an explicit D4 code obligation, with its own cap. Set the line to the compressed cap, plus the decompressed cap, plus per-file rounding at P_max, plus directories. As an illustration, 512 + 640 + 40 + 16 is about 1,208 MiB. The decompress allocation has 2,112 MiB of nominal slack, so this fits.

### F-CAP2-03 · Medium · The restore lines on `scratch:verify` are not derived from L

**Location:** r2 §4, "Verify · anchor PostgreSQL data" (768 MiB), "verifier PostgreSQL data" (1,024 MiB), and option (c)'s 64 MiB per-backend temp cap.

**Failure scenario.** `_projection` requires the anchor's rows to equal the source's rows except for a small four-table delta. So the anchor holds about as much as the source's PostgreSQL data. L caps the whole live tree, but not the PostgreSQL share of it. An admitted source with few payloads and little WAL can hold about 900 MiB of heap and index. A fresh restore is usually smaller than the live tree, but nothing proves that. The anchor line of 768 MiB can therefore be exceeded at an admitted bound, which §B5.4 makes a qualification failure. Similarly, the verifier's `pg_restore --single-transaction` builds indexes with `maintenance_work_mem`. One index sort on a large table can need more than 64 MiB of temporary files, so the option (c) cap can refuse verification at the bound.

**Repair.** Derive each restore line from an admission term. Either add a separate stopped counter for PostgreSQL bytes (`L_pg`, from the same walk), or charge each cluster at L plus fill and index slack. Derive the verification temp cap from the largest admitted index build, or raise `maintenance_work_mem` within the memory budget. The verify allocation has 3,904 MiB of nominal slack, so this costs nothing real.

### F-CAP2-04 · Medium · The 2 GiB memory cap is not yet enforceable or derivable

**Location:** r2 §5, "Enforced child ceiling" and the paragraph after it.

**Failure scenario.**
1. **Delegation and topology.** To write `memory.max` on an attempt group, `memory` must be enabled in `cgroup.subtree_control` of `upms-alloc` and of every ancestor up to the delegation root. cgroup v2's "no internal processes" rule then forbids processes in any of those ancestors. If the supervisor, the key holder or the launch helper sits in the delegated root, enabling the controller fails with `EBUSY`. They must move to a sibling leaf. That is a B-0d topology choice, and B-0d r4 does not make it. No ratified text says who enables the controller: systemd `Delegate=`, the owner tool, or the supervisor. The owner tool does not create `upms-alloc` in installed form; `provision-b0d` is fixture-only.
2. **Unpinned memory settings.** The source packet does not set `shared_buffers`, `max_connections`, `maintenance_work_mem` or autovacuum. The source therefore inherits the live instance's own configuration. Three clusters (source, anchor and verifier) share one group. With swap off, shared memory cannot be reclaimed. So nothing derives the 2 GiB.
3. **Swap control.** If the kernel exposes no `memory.swap.max`, r2's rule "hold on inability" would hold forever, even though OD-2 already turns swap off for the whole host.

The breach handling itself is right: hold, stop new launches, block publication, prove drain through B-0d's `populated 0`, and revalidate on restart. B-3 glue's `_attempt_group` (the `mkdir` under the launch barrier) is the natural place to write and read back the values before the first birth.

**Repair.** Route the topology and controller-enable steps to the B-0d and B-3 owners as a named amendment. Pin `shared_buffers`, `max_connections`, `maintenance_work_mem` and `autovacuum` on the command line of all three clusters. Derive the cap as the sum of their shared buffers, plus backends times per-backend memory, plus a stated page-cache allowance. Let OD-2's verified host-wide no-swap state satisfy the swap control when the file is absent.

### F-CAP2-05 · Medium · Option (b) covers only two of the cut-sized source queries

**Location:** r2 §5, option (b), and the 4 MiB/1 choice.

**Failure scenario.** Option (b) replaces the whole-table sorts in `_projection` and `logical_digest`. Other source queries also scale with the cut and can hash or sort:
- `_payloads`: `event JOIN record` plus an `EXISTS` on `tombstone`, with no ordering.
- `_log_rows`: `idempotency LEFT JOIN result_record`.
- The `ORDER BY 1` queries in `_key_refs` (`upgrade_capture.py`, lines 201 and 209).

No counter bounds the number of events or records. At 4 MiB with multiplier 1, a hash join over about 40,000 or more rows batches to disk, which refuses under `temp_file_limit=0`. r2 says only "inventory residual source sorts and hashes". An inventory is not a remedy, and a refusal at the bound is a qualification failure.

**Repair.** In B-3 r5, require that every source query whose work grows with the cut has a verified plan with no spill (index nested loop, merge over indexes, or a streaming aggregate), or a bound proved from the READER counters. If neither is possible, allow a measured raise of `work_mem` inside the F-CAP2-04 budget.

Two smaller points for r5:
- UPMS runs `initdb --locale=C` (`cli.py`, `restore_command.py`), so a primary-key index order is bytewise and deterministic. r5 should check `datcollate = 'C'` at admission rather than assume it.
- A schema-44 table with no usable key needs a reviewed rule, not a hold. A hold at the bound is a qualification failure.

Changing the digest order needs a new `ORACLE` version (it is now `schema-44-logical-cut/v4`), as r2 says.

### F-CAP2-06 · Medium · The R producer is heavier than an admission ceiling needs

**Location:** r2 §2, the `R` row and the "named producer" paragraph.

**Failure scenario.** r2 proposes a new in-process reader of PostgreSQL catalog pages, with relation maps, visibility checks against `pg_xact` and multiple databases. It is to be checked against SQL reference counts. This is a large new D4 component with its own qualification. An admission ceiling only needs an upper bound. Counting is safe if it can only over-count.

**Repair.** Produce R as the number of distinct `(database directory, relfilenode)` main-fork files from the same pinned namespace walk that already yields L and N, under `base/` and `global/`. After the shutdown checkpoint, every storage-bearing relation has a main-fork file. Orphaned or leftover files only make the count larger, so a wrong answer can only refuse. Keep the exact SQL count after a lawful launch as reconciliation evidence, as r2 already requires before publication.

### F-CAP2-07 · Low · `maximum_bytes` leaves no room for metadata in the 768 MiB lines

**Location:** r2 §4, "Bind `maximum_bytes = 805,306,368`", and the sealer, copy and image-spool lines at 768 MiB, and the 512 MiB archive line.

**Failure scenario.** A file of exactly 768 MiB on ext4 needs at least six 128 MiB extents. That needs an extent index block, plus a namespace entry. Its physical charge is therefore just over 768 MiB. r2 also says "the effective writer limit is the lesser of the code ceiling and the role charge", which makes the bound value ambiguous.

**Repair.** Bind `maximum_bytes` at 760 MiB (796,917,760). That is still above the 744 MiB need. Or raise those lines by 4 MiB each. Treat the 512 MiB archive line the same way.

### F-CAP2-08 · Low · Hard writer guards: constraints the D4 owner must meet

**Location:** r2 §4, "Physical space", the paragraph on the per-writer hard guard.

**Failure scenario.** The likely mechanism is ext4 project quotas. They have three consequences:
- Setting the limits needs `CAP_SYS_ADMIN`, which means the owner tool.
- `rename` and `link` across directories with different project IDs fail with `EXDEV`. That would break the ObjectStore stage-to-publish rename, the sealer's partial-to-final hard link and the ledger's temp-and-rename, if a guard boundary split them.
- When PostgreSQL hits a hard limit while writing WAL, it panics. A guard on the live tree can crash the source. Crash recovery at its next start then writes to the live tree.

**Repair.** State that guard boundaries must not split a rename or link domain. Name the owner tool as the actor that sets limits. Add "source crashed at its guard" as a failure state with its residue charged to the source line.

### F-CAP2-09 · Low · Owner question 2 bundles a §B3 decision

**Location:** r2 Owner question 2.

**Failure scenario.** Resolving SC-R4-1 puts decrypted archive rows on `scratch:verify` and adds a new child under the helper. That is an amendment to 0.42 §B3's sink and children lists. A "yes" to a capacity question could be read as also deciding it.

**Repair.** Split it into its own owner question, routed to the §B3 owner. Keep r2's budget line for the anchor as conditional on that decision.

## Closure of earlier findings

| Finding | State in r2 | Evidence and residue |
|---|---|---|
| F-CAP-01 (Blocker) | **Closed**, with residue in F-CAP2-01 and F-CAP2-07 | I recomputed from `canonical.dumps` rules: the descriptor is 138 bytes, the cut entry 228, plus 2 commas, which gives **368**. The fixed descriptors are 108, 107 and 112 bytes. floor((4,194,304 − 16,384) / 368) = **11,353**. At 10,000 units the total is 3,696,384, leaving a margin of **497,920** (11.87%). An empty array has 2 fewer bytes than the per-entry rate, so the 2-comma allowance is exact. A worst-case template I built under r2's own field caps is 8,278 bytes, well under 16,384. The shape checks for `revision_id` and `key_id` are new code with no pre-launch producer (F-CAP2-01). |
| F-CAP-02 (Blocker) | **Closed** in structure | The PREPARE route matches Q-1 and r8 §1.1 word for word: plan and apply, nonce rechecks, `prepare_capacity_unproved`, prefix kept. READER refusal keeps the PREPARED fence until ABANDON. SQL after launch is correctly excluded for R. The content bounds are still open (F-CAP2-01). |
| F-CAP-03 (Blocker) | **Partly closed**; the rest goes to SC-CAP-02 | Absolute byte and inode budgets are given. All four totals reproduce: 6,848 / 184,144; 4,288 / 75,680; 1,984 / 19,080; 320 / 5,120. Nominal slack is 1,344, 3,904, 2,112 and 3,776 MiB. My rough estimate of LUKS2 header, journal and inode tables is about 210 MiB on the 8 GiB allocations and 145 MiB on the 4 GiB ones; all still fit. The evidence sequence is ordered. Under-derived lines: F-CAP2-02 and F-CAP2-03. Measured Gate C amplification: SC-CAP-02. |
| F-CAP-04 (High) | **Partly closed** | The cap scope, swap, group OOM, kill domain and breach handling are now specified. Delegation topology and the pinned memory settings are open (F-CAP2-04). |
| F-CAP-05 (High) | **Closed** | L and N use distinct inodes from `st_blocks × 512` over a pinned walk, with sparse files, aliases and changes all holding. R's relkinds `r, i, S, t, m` are exactly the storage-bearing kinds in PostgreSQL 16, with shared catalogs counted once and mapped catalogs included. P counts committed units, with no `ObjectStore` constructor. Simplification: F-CAP2-06. |
| F-CAP-06 (High) | **Closed**, except the opener (F-CAP2-02) | The ledger formula `ceil(f/u) + ceil(p/u) − ceil(v0/u) + 1` plus one inode matches r8 §1.1. Publishers, diagnostics, WAL, copies and transient peaks are all charged. |
| F-CAP-07 (Medium) | **Closed** | 4 MiB/1 and all three parallel settings match `SOURCE_SETTINGS`. The catalog refusal covers `_CATALOG_SETTINGS`. Whether 4 MiB is enough depends on F-CAP2-05. |
| F-R4-01 (Medium) | **Routed, sound direction, open until B-3 r5** | Option (b) is a sound code obligation. With `--locale=C`, ordered primary-key traversal gives a deterministic digest once the oracle version changes. Capped verification spill stays inside §B3's `scratch:verify` sink and has budget lines. The scope gap is F-CAP2-05 and the temp cap is F-CAP2-03. |

## Answers to the brief's checks

1. **Arithmetic and field shapes.** These are covered in the closure table. The arithmetic is exact. The shapes are bounded only if new checks are added (F-CAP2-01).
2. **Budgets.** They are complete for each listed writer, and they sum within each allocation even with no overlap credit. Gaps: the opener peak (F-CAP2-02) and the restore lines (F-CAP2-03). Placing the anchor on `scratch:verify` fits by bytes: anchor plus verifier is 2,624 MiB, leaving 3,904 MiB of slack. The sink question is open (SC-R4-1, F-CAP2-09).
3. **Counters.** L, N and P are well defined and can lawfully be produced on the stopped source under Q-1. R can be produced too, but needs a heavy new reader; F-CAP2-06 gives a simpler option. Nothing r2 lists needs the helper or a launched source, except the content bounds in F-CAP2-01.
4. **Memory.** The design is right, but it cannot be enforced with the ratified B-0d alone: the topology and controller enable are missing, and the cap is not derivable while the memory settings are unpinned (F-CAP2-04). On a breach, r2 holds, fences, drains through `populated 0` and revalidates on restart. That is consistent with B-0d r4.
5. **4 MiB/1 and traversal.** Sound direction, but it must cover all cut-sized source queries (F-CAP2-05). Verification spill stays within §B3 and is budgeted, but the cap value is not derived (F-CAP2-03).
6. **SC-CAP-02.** It is a true serious challenge. The proposal is lawful as a proposal that awaits an owner decision. See above and the owner questions below.
7. **Conflicts and overreach.** I found no claim of authority r2 lacks. It says plainly that it grants no launch, write or anchor authority, and that positive READER stays held. One unmeasurable item: the content bounds (F-CAP2-01). One bundled decision: F-CAP2-09.

## Owner questions, with my recommendations

1. **Whole-table work on the source (r2 question 1).** *Should B-3 r5 replace the two big sorted reads with an ordered walk by key, keep the small 4 MiB memory setting for now, and let the verification side spill a capped amount into its own scratch?*
   **My recommendation: yes, with one condition.** Approve the ordered walk and the capped verification spill. Keep 4 MiB only if r5 shows that every other source query that grows with the data also runs without spilling (F-CAP2-05). If one cannot, allow a measured increase inside the memory cap rather than accept refusals at full size.

2. **Who measures what before the source starts, and who enforces limits (r2 question 2).** *Approve the read-only counters, and give the launch and storage owners the job of setting memory and disk limits?*
   **My recommendation: yes, with two changes.**
   - Count relations by counting their files, not with a new catalog reader. It is simpler and can only err on the safe side (F-CAP2-06).
   - Decide separately whether the archive comparison database may live on the verification scratch disk. That is a different rule (0.42 §B3), not a capacity choice (F-CAP2-09). I would say yes there as well, under the key-free helper.

3. **Order of evidence (r2 question 3).** *May the B-5b fixture run go ahead once it reserves the space that later recovery steps could need, even though those steps can only be measured at Gate C?*
   **My recommendation: yes, as a reading in the same style as Q-1.**
   - Reserve the later space now, with hard limits.
   - Measure the real numbers at Gate C before the first write to the target.
   - If the measurement does not fit, stop before that write and leave only by the lawful abandon route.
   - Decide this together with SC-8, so the two do not drift apart.

4. **New: content limits that only a running database can check (F-CAP2-01).** *Some limits (the size of the data dump, the largest row, the key list) cannot be measured while the database is stopped. May they be checked right after the source starts read-only, before the first byte of the recovery image is written, with a refusal leaving the same safe hold as a READER refusal?*
   **My recommendation: yes.** Starting the source writes only small amounts that READER already reserves. The alternative is a new tool that decodes the database's files directly. It would be large and risky, and nothing has qualified it.

## Disclosures

1. **Material findings.** SC-CAP-02 (agreed) and F-CAP2-01 to F-CAP2-09 above. I launched no tools or agents beyond my own reads, grep and small Python arithmetic.
2. **Realized results and gate evidence.** This is a static review. It produced no gate evidence and ran no tests, PostgreSQL, cgroup operations, mounts or owner-tool actions.
   - **Examined:** the manifest byte counts, recomputed with the real `canonical.dumps` encoder settings on synthetic maximal values; a worst-case empty-payload template under r2's field caps; all budget sums; the schema-44 types of the cut fields; the code paths for capture, verification, sealing, archive opening, launch, the attempt cgroup and the source settings; and the governing texts listed below.
   - **Not examined:** actual ext4 geometry and headroom on the host; host cgroup delegation; real query plans and memory use; real archive sizes; the B-3 r4 code beyond the parts that bear on capacity (`_attempt_group`, the workload settings and dump options); test suites; raw logs of earlier fixture runs.
   - **Estimates, not measurements:** the filesystem-overhead figures above, and the opener figure of at least 1,063 MiB.
   - **Materiality basis:** 0.42 §§B3 and B5, Q-1, r8 §1.1, C2 and W26–W29.
3. **Variants.** I evaluated no parameter or analysis variants on realized data. On paper I compared:
   - two producers for R: a catalog page reader against a file count;
   - two routes for the content bounds: a stopped decoder against a check after launch and before sealing.

   I chose by realizability and by which way each one errs. For the manifest I checked one boundary (11,353 against 11,354) and the array-delta exactness at n = 0 to 3. No held-out data were used. Earlier unrecorded work is unknown.

This review relies on ratified D3/D4 texts (0.42, Q-1, r8, C2, B-0d r4), not on D1 or D2 authority, so no D1/D2 tension search applies. This review changes nothing that is retained or projected; it is the only file written.

## Inputs bound by SHA-256

`R` is the repository root. Paths without `R/` are in the read-only snapshot of commit `9b18b690a3e8f4915c10c7fcfffc851ad3f66925`. I checked that the snapshot matches that commit for sampled files. All 36 bindings in r2 §8 match the snapshot.

| Input | SHA-256 |
|---|---|
| `R/.dev/wip/i16c/capacity/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r2_2026-12-20.md` (subject) | `1cff5e9b10d840ef83ed81a44fbea2c0316965209f0fe9fb86aa75a6e56756ff` |
| `R/.dev/wip/i16c/capacity/s16ccap2-author-findings.md` | `b1a9b5336b31e73a290bf7b3bc7abd66a6bc82b55469b84050e62061fe7bad71` |
| `R/.dev/wip/i16c/capacity/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r1_2026-12-19.md` | `6a5e5e9577cd7c8c50819c76b785262bc4842b5fc74df08e7c133cddc1ce68dd` |
| `R/.dev/wip/i16c/capacity/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_R1_Sol_Review_2026-12-19.md` | `4a519d6e2005d60a428a91a39aeb12ce6d28e0aa8743d09b246a6ab24d8924ac` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r8_2026-12-18.md` | `b0ce99c3258d5806322e92df1b3167dc131b7e35346a72d4d717e131f955e41f` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_PREPARE_Capacity_2026-12-18.md` | `3fe0b9733577faa0830ccaba9bc9d1ffd4d4a428707ba505678cb01f49aa4458` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Successor_Workplan_Candidate_2_2026-12-19.md` | `4f7b7507583b70eb3586ddbeb0bf1f0294f7611749a12aea065f905181248e9c` |
| `workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r7_2026-12-18.md` | `f525ff2c8a2a1cac4641d010c6523c9239e4a7f8858f17c99e14926959a6b5ae` |
| `workplans/active/UPMS_Gate_B_B0c_Exit_Trace_r3_2026-12-18.md` (SC-8) | `677401a0a09eb7aa4bc5b1130d9e4d4c417b0f559ad83eb88c122ddd07795f10` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_2026-12-19.md` | `029741fca703422645b8a177479afcee65a36c1f8a3a55901a8e7841134a97a1` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_Clarifications_2026-12-19.md` | `e799c9964fcc3e658cacbc503557f3c40f61996230a1035d06ad6fdacfea81f0` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_E24_Key_Free_Launch_Helper_2026-12-19.md` | `9792606869501bda66c1add2727023f81c4d0233241dff2ddd32c1c73b4eebb0` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_B0d_R4_2026-12-20.md` | `a9f8e8b035d15e06505853bcac81209bb7998fdbc6a8461ad3f9436ccb78e669` |
| `workplans/active/UPMS_Gate_B_B0d_R4_and_B3_Glue_R3_Claude_Review_2026-12-19.md` (F-R4-01, SC-R4-1) | `2ababaee1b214a105c976c30a1b7e81f642951f4de673ccb8caae4819d4eec43` |
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r4_2026-12-19.md` | `0fb7936aad2378558fea367326fef5980daae751a6eee0d9f4e1c05ac142d429` |
| `src/upms/upgrade_image.py` | `7e2b95679e675ac6e8c7fd9d470f2fdfc220ab2cd9b570def1c7fad87030d826` |
| `src/upms/upgrade_capture.py` | `712b5189d418041b8d1852c22a1bfe8ecfdb111e82a8a5e7e3b987e4d205bafe` |
| `src/upms/upgrade_source.py` | `f0883ba462df225dc9dabf0fde8f531f7dec810594d874e99fb64055c60f4952` |
| `src/upms/canonical.py` | `c5324b29d2479acf384538fd295133217172b49a89641aef6ae26320296f0a0a` |
| `src/upms/ids.py` | `8a33a3228898177e2d9aa98b526bdf2eb368f1e507a24457a937b6f3959c82fe` |
| `src/upms/archive.py` | `d478bb90412e4c8cfe74b1df11ac8a4e4527b99c18735319bec4288b8fac536b` |
| `src/upms/gateb_b0d_launch.py` | `c9da1463aafa4b11df02fe4c841627ed73285d651f23bea518c7580f3729401d` |
| `src/upms/gateb_b3_glue.py` | `8c245c8646ba4d7dea8845e4da3e49533d4fb257b0652c88420fcd5a5535eb2d` |
| `src/upms/gateb_b3_workload.py` | `dad988751a6d91028f792b346c9c9af4065fdb150426d50148904e39262e1cfb` |
| `src/upms/db/migrations/0001_canonical.sql` | `ab6b2c941cdccc28bd9a576c779f592d201dc767570e2c2a371c806eef5acf03` |
| `src/upms/cli.py` | `45943d0e37dd3953c54c2d98339a873b8e1b3a0a31b20aa196ad1d3ae78c1d4e` |
| `src/upms/restore_command.py` | `55cc2e000f6e8afd22e471afc6f1d352e3aeaaf8bfbdad2aa25fb3e8541b7dbd` |
| `ops-draft/upms-luks.sh` (read only; not run) | `c6365c3c3d5a28fb69fcde271a55ceb832cafc29fc32a3fe0a2f61dc745c7692` |
