# UPMS pilot profile 0.60 · Gate B capacity amendment, draft r3

**Unratified draft**
**Date** 20 December 2026
**Protocol** SSDP 7.2.1
**Author** Codex (OpenAI, GPT-6.2 Sol, as identified in the brief)

This proposes an addition to pilot profile 0.60 §3.4. Claude's cross-family review found r2 NO-PASS. This revision is for a delta check and product owner decision. The limits and readings below are proposals. Launch, write, cleanup and deployment each require their own authority.

## 1. Scope and open gates

The owner chose Option A. The first Gate B qualification uses a small database on the fast NVMe disk and four exclusive LUKS2-protected ext4 allocations. The backing sizes in the owner tool are 8 GiB for `instance`, 8 GiB for `scratch:verify`, 4 GiB for `scratch:decompress` and 4 GiB for `scratch:diag`. The mechanical disk at `/mnt/data` is excluded. D-127 continues to govern ordinary service with its own 64 GiB data-directory allocation and 12.8 GiB reserve.

PREPARE through INVENTORY registers and fences the stopped source. READER is the authorization for the capture and verification work before any allocation-using write on that route. After verification, the separate IMAGE and START boundaries govern entry to the later migration. The migration can proceed in place. A corrected recovery can build a separate stage and exchange it with the old tree at Gate C. These paths have different writers and retention obligations.

**SERIOUS CHALLENGE SC-CAP-02 · When to measure failure growth.** Q-1, r8 §1.1 and C2 require the full §B5 demand at READER. Contract 0.42 §B5.3 includes measured failure growth. The corrected stage writer, forensic guard, exchange and retained-original observations belong to Gate C under SC-8 and W28. Reading both duties literally makes READER depend on evidence from a later gate.

**Proposed reading for the owner, alongside Q-1 and SC-8.** At READER, reserve the full profile ceilings for states created by target writes. Use qualified guards for those writers. Measure the real failure growth with the Gate C writers on separately authorized fixtures before the first WRITE for the protected attempt. At READER still require measured evidence for the applicable capture and verification states. Synthetic B-3 loads give guard evidence only. The owner must bind this reading across 0.42 §§B5.3–B5.4, Q-1, r8 §1.1 and C2, and decide the W28 completion scope under SC-8. Positive READER stays held until the decision and its prerequisites bind.

If the applicable Gate C proof is missing or exceeds the reserve, stop **before WRITE**. On the protected route keep the settled PREPARED record and fence. Check before publishing START intent so the lawful no-write exit stays available. Leave the failed route only through Gate A ABANDON, or RESCIND on a prefix where rescission is still lawful. A separate START witness may already have a durable intent or START record. Hold that record and fence before WRITE as well. The current model bars ordinary ABANDON after durable START and limits RESCIND to eligible earlier prefixes. The owner must address that existing hold explicitly if applying this reading to an already-started leg.

**Open B-3 dependency SC-R4-1 · Archive comparison database.** Capture compares the source with a fresh database loaded from the selected ordinary archive. The proposal charges this database, called the anchor, on `scratch:verify` alongside the verifier. That line is conditional on a separate 0.42 §B3 decision. The §B3 and R13 owners must bind its sink, inventory, clients and key-free launch path. Keep E24 held pending that decision.

## 2. Counts, limits and their producers

Use binary byte units. Count the stopped `live` role on the pinned instance generation. A Gate B attempt uses a fresh measurement after the writer exclusion is held. An L0 advisory sample can identify an oversized instance early. It cannot stand in for READER.

| Counter | Proposed inclusive ceiling | Definition and producer at READER |
|---|---:|---|
| `L`, live allocated bytes | 1 GiB | Supervisor's pinned, read-only namespace walk. Sum `st_blocks × 512` once per distinct `(st_dev, st_ino)` in `live`, including the role directory, PostgreSQL and all its forks, `pg_wal`, keys, local log, payloads and any other admitted live entries. An admitted archive inside `live` contributes here. |
| `N`, live inode count | 80,000 | Count the distinct inodes of that same walk, including regular files, directories and an allowed link's inode where applicable. Multiple names of the same inode are counted once and their namespace blocks are charged. Ignore neither an empty file's inode nor a populated directory's blocks. |
| `R`, upper bound on cluster storage relations | 5,000 | In the same stopped walk, count distinct `(database directory, relfilenode)` regular main-fork files in `base/<database OID>/` and `global/`. Use one shared namespace for `global/`. Count decimal main-fork names, including zero-length files. Group numbered segments and auxiliary forks with the same stem and charge each file to `L/N`. |
| `P`, committed payload units | 10,000 | Count distinct canonical 26-character unit identifiers in the stopped payload store's committed `objects/<shard>/<unit>` namespace. The supervisor uses a pure read-only scan with the rules of `ObjectStore.recovery_inventory` on existing pinned directories. Later E24 must match the entire set to the authenticated source cut and selected archive, including the non-tombstoned bindings and digests. |

For the namespace walk, read entries relative to held descriptors without following links and check effective ownership, type and identity. Check the pins and stopped observation before and after. Hold for a changing or unknown entry, sparse regular data, unsupported links, a mount or alias across roles, external paths, or a PostgreSQL external tablespace. Explicitly charge allowed aliases by their true identity and charge all namespace blocks. Staging or publication residue contributes to bytes and inodes and blocks payload admission until resolved by its lawful owner. Instantiate no `ObjectStore` during the walk. Its normal constructor creates directories, changes modes and synchronizes the namespace. Reuse the inventory logic through a reviewed read-only entry over existing pins. Use an authenticated archive's held payload identifier list at READER where it is available through an authorized read-only input. The stopped physical count remains required. The authenticated cut match always gates E24 publication.

The READER implementation owns this observer. Under the clean stopped-source proof and the pinned PostgreSQL 16.15 layout, every supported storage relation has a main fork. This covers mapped catalogs, templates and non-connectable databases, TOAST, indexes, sequences and materialized views. Orphaned and rewritten files can add to the count. They cannot lower it. Hold for an unrecognized layout, an external tablespace or a fork or segment with no main file. Account for fixed non-relation files by the checked layout. Bind the count to the source identity, clean cut, pins, enrollment, boot, attempt and acquisition. After lawful launch reconcile against the exact storage-relation OID count for the connectable databases and shared catalogs, including mapped catalogs. For each fixed non-connectable template, bind the reviewed reference count from the exact supported template layout, proved by SQL in isolated fixtures, and check the pinned template identity. An unrecognized non-connectable database holds. Never change live connection flags for counting. Require the combined exact count to be at most the stopped count and account for surplus file stems. An undercount or unexplained discrepancy holds publication. Qualify the file rule and reconciliation on fixtures covering mapped catalogs, orphan residue, empty relations, segments and rewrites. [PostgreSQL 16 file layout](https://www.postgresql.org/docs/16/storage-file-layout.html)

Independently bound the catalog and schema used by the workload. The D4 owner must bind the supported schema-44 registry, database and object inventory, role and configuration shapes, and caps for non-storage metadata used by dumps or catalog queries. A compliant `R` does not establish those limits. Reconcile the stopped file and payload observations against the same admitted cut when the source is legally launched. A mismatch holds publication.

### Manifest limit and derivation of P

The sealer in `upgrade_image.py` caps the complete canonical JSON manifest at `4 << 20 = 4,194,304` bytes. The four-byte length footer is outside that cap and inside the plaintext stream ceiling. `_Plaintext` writes one `{name, sha256, size}` descriptor per component. `capture_prepared` supplies three fixed components (`keys`, `log`, `database`) and one `payload/<unit>` component per unit. The same unit also appears in `binding.cut.payloads`, serialized by `_cut_binding` from the five fields of `upgrade_source.Payload`.

The image and decoded stream each have a 760 MiB byte ceiling in §4. A component size has at most nine decimal digits. B-3 r5 and the capture producer must check `unit`, `revision_id` and `key_id` against the repository ID grammar (26 ASCII characters). Check the 64 lowercase hex digest and positive `key_version` in the same pass. Schema 44 limits `key_version` to ten digits. This calculation keeps r2's conservative 19-digit allowance.

| Canonical JSON contribution | Maximum bytes |
|---|---:|
| One payload descriptor with a 34-character name, 64-character digest and nine-digit size | 138 |
| One cut payload entry with three 26-character IDs, one 64-character digest and 19-digit version | 228 |
| One comma per entry in each of the two arrays, allowing an extra first comma | 2 |
| Per payload total | **368** |
| Everything else, with an empty cut payload list and only the three fixed component descriptors | **16,384** |

The fixed allowance covers the purpose and all JSON framing, the three fixed descriptors (108, 107 and 112 bytes, plus delimiters), the cut's position, timestamp, log position, log head, log digest and archive ID, instance, tenant, attempt, enrollment and profile, source cluster identity, build, PostgreSQL version, oracle, catalog and logical digests, source registry and migration plan, ordinary archive locator fields and original log identity. D4 must bound the complete empty-payload template from the actual codec before READER. Allow up to 64 entries across registry and plan with unsigned 32-bit version and 64-hex digest per entry. Use at most 512 encoded bytes for the source cluster object, 128 encoded bytes per other identity field, 128 for the archive basename, 64 for the timestamp, unsigned 64-bit positions and log file identity values, and the exact fixed oracle. Use the largest valid encoding of every field that will only be known after launch. An encoded length includes quotes and escaping where applicable. Hold if the exact field shape or a bound for it is unavailable. Check the actual canonical template and row shapes before opening an image output. Compute and check the planned descriptor sizes and bounded manifest shape then. Validate the completed manifest again before publication. Generate or conservatively bound the fixed bytes without using compression. The sealer's own cap still applies.

Using `canonical.dumps`'s encoder rules, the byte counts are the lengths of these ASCII JSON objects with no whitespace:

```text
{"name":"payload/<26 ASCII>","sha256":"<64 hex>","size":796917760}
{"digest":"<64 hex>","key_id":"<26 ASCII>","key_version":9223372036854775807,"revision_id":"<26 ASCII>","unit":"<26 ASCII>"}
```

The angled markers stand for strings of the indicated lengths. The proven ceiling under these input contracts is `floor((4,194,304 − 16,384) / 368) = 11,353` payloads. Choose `P_max = 10,000`. The bound is `16,384 + 10,000 × 368 = 3,696,384` bytes. The manifest has at least **497,920 bytes** of margin (about 11.9%). The manifest and the four-byte footer still compete with the component stream for its own byte budget. B-5b owes a real full capture and verification at `P_max`, plus a separate READER refusal at `P_max + 1` with the other checks satisfied.

## 3. Where capacity can refuse

**PREPARE plan and apply, through INVENTORY.** Use Q-1 and r8 §1.1. The stopped-source proof still applies. Compute the normal pre-launch write demands from the exact canonical payloads and identities. On `instance` budget the three 32-byte persistent role nonces, prepared J and A projections, and stage marker. On each scratch allocation budget its 32-byte nonce. Include pending registrations and renewal at the applicable intent boundary. For each outstanding file charge its rounded payload, one namespace fragment and one inode. Credit only the already verified items r8 permits. Apply the external ledger calculation below. Use `host.require_capacity` separately on each pinned role and the external ledger parent, at plan and again at apply and the prescribed intent rechecks. The ordinary capacity refusal is `prepare_capacity_unproved` before the attempted effect. A plan or initial apply refusal leaves the prior prefix. A renewal refusal leaves the already committed prefix and fence. Keep the existing diagnostic for a failed pin or stopped-source proof. This check uses only pre-launch writes.

**READER, before the first allocation-using write or child on this route.** Check `L,N,R,P`, the lawful stopped and immutable inputs, and full remaining demand and reserves on each pinned allocation and ledger parent. Reserve the source-start and shutdown allowance and the full writer charges in §4. Apply only the failure evidence reading the owner adopts for SC-CAP-02. An absent, stale or over-limit input holds with no READER effect and no launch. Keep the settled PREPARED-through-INVENTORY prefix, fence and ordinary admission hold. Gate A ABANDON remains subject to its proofs.

**Proposed reading of Q-1, 0.42 §B5.4 and r8 §1.1 · Before the first image byte.** READER reserves the full disk demand before startup. Checks on database content follow as soon as the private source starts read-only, on its fixed snapshot and before opening any image output. Recheck the appropriate writer budgets and pins before opening or restoring the archive anchor. PostgreSQL startup, WAL, control files and shutdown are already charged at READER. B-3 r5 and the E24 capture producer own the following checks. The owner must first approve this reading.

- Use bounded scans and streaming aggregates with no sort to check expanded row and encoded field sizes. Check every captured and compared row shape, including values the dump or comparison expands. Cap each materialized row at 1 MiB and an active comparison batch at 8 MiB. Check the identifier grammar in §2 for every emitted binding and its input IDs before building the manifest. Use `capture_identifier_unproved` for an identifier or version shape refusal.
- Count the exact uncompressed custom data dump from the pinned `pg_dump` to a pipe and discard its bytes. Run it on the same exported snapshot and with the same options as the actual image stream. Enforce 320 MiB, including the dump's framing, and require successful completion. Do this before the first seal output. Check expanded field bounds before the count pass. Recheck the cap during sealing. Bind both passes to the same tool, snapshot and format settings and hold on any mismatch in the counted size. A heap-size estimate cannot bound the dump.
- Stream the live, pending and destroyed key reference checks with the existing key holder. Count the exact proposed canonical key encoding, including the log key and framing, within 4 MiB. Check the original log up to 32 MiB. Check payload apparent bytes with held inventory and exact cut reconciliation. Keep key material inside its existing custody boundary. Record sizes and refusal labels without values. Use `capture_content_capacity_unproved` for an exceeded or unavailable content bound other than the named identifier refusal.
- Even the rejection path must be bounded. Check per-field limits before de-TOASTing or casting an entire unbounded value when possible. Require reviewed length checks or bounded decoding for types without a safe shortcut. Prove bounded buffering of the database, client and serializer and enforce the same limits on the actual reader. Catalog and settings checks precede these scans.

On refusal stop new launches, drain and prove stopped state and account for any authorized startup or scratch residue. Publish no image, IMAGE or START. Leave the same settled PREPARED fence and ordinary-service hold as a READER refusal. Record this as a post-launch content check and preserve what actually ran. Missing clean-stop or last-use proof holds dependent effects and Gate A exit. No refusal grants cleanup authority.

**Before each allocation and write phase.** Repeat the check against the current identities and remaining incremental worst case, including growth of visible objects and possible transient duplicates. Count existing blocks or inodes already charged by the filesystem once. Credit verified residents within their planned line only. Include any existing permitted residue, and hold if the next lawful phase plus that residue would exceed its guard. Retry only under the governing acquisition, inventory and retention rules.

## 4. Proposed storage budgets and enforcement

The numbers below are absolute planning ceilings for the admitted population, inclusive of fragment rounding and the writer's namespace overhead. They are independent of a compression or amplification ratio. Reserve the sum of reachable writer peaks, with no overlap credit for released space except where the transition and held identity prove it. Use the sums shown as conservative ceilings even if some listed sub-peaks occur at different times.

| Allocation · writer or resident | First phase that needs the budget and high-water charge | MiB | Inodes |
|---|---|---:|---:|
| Instance · stopped live tree | READER baseline. Carries into the old/retained tree budget. | 1,024 | 80,000 |
| Instance · source postmaster | Capture startup through stopped confirmation. Increment for WAL, control/checkpoint writes, namespace, shutdown and guard-crash residue. Source executor spill bytes are zero. | 256 | 2,048 |
| Instance · in-place target | Gate C after authorized write. Additional WAL, rewritten and old files, build temporaries and failed-target residue. | 768 | 10,000 |
| Instance · image sealer | Capture, including an interrupted seal. One bounded ciphertext inode in the partial/final hard-link cut, plus namespace and parent costs. | 768 | 8 |
| Instance · image copy writer | Capture/verification or resumed custody when authorized. One independent working copy including its publication state. | 768 | 8 |
| Instance · forensic guard writer | Gate C on the failed written target. Independent envelope including a partial guard and its publication costs. | 1,024 | 16 |
| Instance · corrected-stage writer | Gate C build including failed build. Includes restored data, WAL, payloads, keys, indexes, rewrites and build spill. The same tree is live after exchange. | 1,536 | 90,000 |
| Instance · chosen ordinary archive | From READER if resident outside live. Covers its bounded encrypted artifact and namespace. Count an archive under live in `L/N` once and check its own size cap there as well. | 520 | 16 |
| Instance · supervisor publishers | Custody, nonce and authority/journal projections, directory metadata, simultaneous predecessor and temporary, exchange and retention records. Q-1 governs the PREPARE calculation. | 128 | 1,024 |
| Instance · untouched reserve | All phases. | 64 | 1,024 |
| **Instance total** | Old tree growth, separate stage, both image copies, guard, archive and publishers. | **6,856** | **184,144** |
| Verify · anchor PostgreSQL data | Archive restore and verification. Charge `L_max` plus 512 MiB for initialization, heap and index growth and overlap. | 1,536 | 92,000 |
| Verify · anchor WAL | Anchor restore, checkpoint and residue. | 384 | 512 |
| Verify · anchor PostgreSQL temporaries | One temp-producing backend, including index work and later checks. | 768 | 1,024 |
| Verify · verifier PostgreSQL data | Image restore and verification. Charge `L_max` plus the same 512 MiB allowance. | 1,536 | 92,000 |
| Verify · verifier WAL | Start, restore, checkpoints and failure residue. | 512 | 2,048 |
| Verify · verifier PostgreSQL temporaries | One temp-producing backend, including index work and later checks. | 768 | 1,024 |
| Verify · payload publisher | Image restore. Committed units, shard directories, staged and publish copies including the largest live temporary. | 512 | 16,000 |
| Verify · keys and log writer | Anchor and image verification, including each resident key or log copy, replacements and residue. | 64 | 16,000 |
| Verify · helper/supervisor sidecars | Both socket roots, controls and registrations, and namespace charges. | 64 | 1,024 |
| Verify · admitted earlier residue | Dedicated allowance for one explicitly inventoried, legally co-resident scratch remainder. The fresh destinations are still required. | 128 | 1,024 |
| Verify · untouched reserve | All phases. | 64 | 1,024 |
| **Verify total** | Anchor and verifier can coexist. | **6,336** | **223,680** |
| Decompress · image reader | Verification. Full protected decoded image spool including manifest, footer, namespace and its possible failed write. | 768 | 8 |
| Decompress · archive opener | Anchor preparation. The decrypted `.tar.zst` and all extracted parts coexist. Includes the anchor's dump while consumed. May overlap the image spool. | 1,216 | 16,000 |
| Decompress · supervisor and admitted residue | Registration and staging directories, protected intermediates and inventoried residue. | 128 | 2,048 |
| Decompress · untouched reserve | All phases. | 64 | 1,024 |
| **Decompress total** | Includes both decoded streams. | **2,176** | **19,080** |
| Diag · supervisor output | All launch or writer phases. Bounded stderr, diagnostic files and failure copies allowed by §B3. | 128 | 2,048 |
| Diag · diagnostic publishers | Registration, namespace, replacement and temporary files. | 64 | 1,024 |
| Diag · admitted earlier residue | Existing accounted failures, subject to the disposition rules. | 64 | 1,024 |
| Diag · untouched reserve | All phases. | 64 | 1,024 |
| **Diag total** | Includes transient publication and reserve. | **320** | **5,120** |

For the full corrected path the old and new trees are each counted once across exchange only if the held identity and inventory prove those same two trees were exchanged. A failed verification before START has no forensic guard or corrected stage. A failed written target after START can coexist with its guard and a partial corrected stage. Charge all such retained bytes until their actual lawful disposition. Allow no retry copies outside the stated count, no new resident archive generation in this budget and no cleanup credit based on a pending OD-5 reading. A writer that requires another co-resident copy or a larger term needs a rebound plan and capacity proof.

**Image stream.** Set `maximum_bytes = 796,917,760` (760 MiB) at the sealer and verifier. Apply it to both the plaintext stream and the sealed image. Each image, copy or decoded spool has a 768 MiB physical charge, with 8 MiB for block rounding, extents and namespace. Verify that allowance on the pinned ext4 geometry. The independent content ceilings are 384 MiB apparent committed payload bytes, 8 MiB per payload, 32 MiB original log, 4 MiB encoded keys and 320 MiB data dump. The four component ceilings sum to 740 MiB. The manifest and footer bring the plaintext to less than 744 MiB. Qualify the pinned framing and encryption overhead within 760 MiB. Check apparent payload bytes and file shape in the stopped walk, then reconcile the set at capture. The other content checks follow §3.

**Archive and opener.** Limit the ordinary sealed archive to 512 MiB apparent bytes before use. The physical line is 520 MiB. At the peak the opener still holds its decrypted compressed file, up to 512 MiB, while the extracted files are all present. Reserve 640 MiB for decompressed tar bytes, 40 MiB for rounding at most 10,032 regular files to 4 KiB blocks, and 24 MiB for metadata, directories and compressed-file overhead. That is `512 + 640 + 40 + 24 = 1,216 MiB`. Qualify the fragment and extent allowances on the actual geometry or rebind the charge.

The D4 archive owner must implement limits before the manifest can be trusted. Bound the decrypted compressed output. Count decompressed bytes at the decoder boundary before the tar parser can read them. Enforce 640 MiB including headers, padding and trailing decoded bytes. Bound the decoder window and parser buffers. Allow up to 11,000 tar headers including extension headers, 10,032 regular files, 1,000 distinct directories including implicit parents, and `P_max` payload files. Count and check each entry before creation. Refuse a member whose declared size or actual stream would exceed the remaining allowance. Charge namespace, the open file and failure residue, and retain the existing signature and manifest validation. Use bounded streaming for archive dump inspection, including inner decompression, and for any commands that report its contents. Apply the row and batch limits to the anchor inputs. `archive.validate` at the pinned head keeps the compressed file until extraction ends and needs these limits. A valid outer compressed size alone proves no decoded size.

**Restore and index work.** For each of the anchor and verifier, budget 1,536 MiB for non-WAL persistent PostgreSQL data. Use `L_max = 1,024 MiB` as the entire possible source data share. Add 128 MiB for initialization, catalogs and the governed archive/capture delta. Add 384 MiB for heap and index fill, new indexes, rewrites and retained build residue. The inode line uses `N_max + 12,000` for restored forks, segments, catalogs, directories and new index files. Anchor equivalence constrains its rows, with the governed archive delta. It gives no physical size theorem. The D4 restore owner must substantiate the allowances for both loads using admitted relation and row shapes, restore order, fill factors and the number and size of rebuilt relations. Bind and check those inputs before the applicable restore. Require full-bound completion and hold qualification if an admitted load exceeds either allowance. WAL and temporaries have separate charges.

For each cluster allow one temp-producing backend at a time, with serial restores and index builds, no explicit temporary tables and all temp storage on `scratch:verify`. Allow 640 MiB of live backend temp files plus 128 MiB for rounding, namespace and failed work. The restore owner must bound the largest admitted index sort using entry inflation, row/tuple counts, per-tuple/run overhead and peak overlap. Use a 320 MiB run-set budget and at most two simultaneous complete sets, totaling 640 MiB. Prove both bounds for the pinned sort schedules before using the allowance. Apply the same peak ceiling to other permitted verification plans. Verify `temp_file_limit = 655360` KiB and maintenance settings on the actual sessions. Keep a hard cluster-tree guard for residue and other transient files. Raising this allowance or using parallel workers requires a rebound budget. A 320 MiB dump size is an input to the restore proof. Index keys and sort records need their own bound.

**Physical space.** Verify exclusive preallocated backing and allocation identity, ext4 geometry and zero reserved blocks on each actual generation. Use `f_blocks × f_frsize` and `f_files` for usable totals, and `f_bavail × f_frsize` and `f_favail` for available space, on held descriptors. Check whole-filesystem use for metadata, delayed allocation and deleted but open files. Avoid double-charging overhead already reflected by those counters.

| Allocation | Nominal MiB | Budget MiB | Nominal slack MiB | Budget inodes |
|---|---:|---:|---:|---:|
| `instance` | 8,192 | 6,856 | 1,336 | 184,144 |
| `scratch:verify` | 8,192 | 6,336 | 1,856 | 223,680 |
| `scratch:decompress` | 4,096 | 2,176 | 1,920 | 19,080 |
| `scratch:diag` | 4,096 | 320 | 3,776 | 5,120 |

All four byte totals fit their nominal backing. B-3 must check usable bytes and inode geometry for each actual generation and then recheck current availability at admission. If the formatter cannot supply the required inodes, bind and qualify revised geometry or rebind the profile with the owner. For each resource require `available ≥ incremental worst-case demand + untouched reserve`. Round up and include work through the worst authorized stop. Credit only verified residents against their own budget.

**Hard writer guards.** Use bounded byte streams and bounded file creation for controlled publishers. Charge physical bytes, inode use and simultaneous retained names. Use hard ext4 project block and inode quotas for PostgreSQL trees and other writers that can issue filesystem writes directly. Enforce the applicable application limits as well. The D4 allocation and owner-tool owners must specify and qualify the exact mechanism under §B5. The owner tool, with the required root privilege for quota setup, provisions the filesystem project/quota features, sets inherited project IDs and hard bounds, and verifies limits and accounting on the pinned generation under owner exclusion. The supervisor reads back the effective scope and limits before a writer can start. The current formatter's `-m 0` controls reserved blocks and supplies no project quota. Verify limits for both blocks and inodes, with existing data already counted.

Keep all paths participating in an atomic rename, link or exchange in the same quota domain. Different inherited project IDs can cause `EXDEV`. This covers ObjectStore stage-to-publish, the sealer's partial-to-final hard link, ledger temporary-and-rename on its own filesystem, and the live/stage exchange and retained-original move. Where domains must be grouped, set the hard limit from the measured resident charge plus the bounded active-writer allowance for that phase. Enforce narrower writer limits in code or prove serialization and immutability of the other writers. If independently writing processes can consume one another's budget, the owner must approve a reviewed equivalent with enforceable isolation before launch. The ledger still needs its independent file and namespace guard on its actual filesystem.

A hard limit can make a WAL write fail and PostgreSQL panic. Keep the crashed source, WAL and other residue charged to the source line. Keep the fence, block publication, and require positive drain and stopped-state classification. An automatic restart could run crash recovery and write more WAL. Any recovery start needs a separately lawful phase, a fresh bound and enough usable headroom inside its approved guard. An unknown crash state holds. `max_wal_size` alone supplies no hard limit. Qualify ordinary shutdown, quota-triggered crash, restart refusal and any authorized recovery separately. [PostgreSQL 16 disk full behavior](https://www.postgresql.org/docs/16/disk-full.html)

**External ledger.** Its trusted parent has its own pinned capacity sample and writer exclusion. At PREPARE use the exact r8 route through INVENTORY. At READER and later, enumerate every remaining lawful normal record and the maximum lawful recovery tail, including applicable renewal, owner projections in the ledger, restart/accounting and Gate A records. Use the canonical record codec, maximum admitted identities and record sizes. Reserve the worst append over those paths. With fragment size `u`, visible size `v0`, peak predecessor `p` and its replacement `f`, the additional requirement is `ceil(f/u) + ceil(p/u) − ceil(v0/u) + 1` fragments and one fresh inode for a single publisher. The extra fragment covers namespace cost. Keep a separate budget for any concurrently permitted publisher, or prove serialization. Existing orphan temporaries consume measured space. Recompute from the new prefix on each separately authorized renewed route. Bind a finite remaining-record bound for that route and hold when it is unknown. The independent POLICY append writer keeps its own check and failure behavior under r8. Charge any intervening POLICY prefix in the next sample and verify reserved space for applicable policy recording before accepting secrets. A sampled reserve is conditional on continued headroom. A ledger write failure cannot license further effects or the use of instance space as a substitute.

When a precheck fails, hold at its boundary without removing unrelated objects. When an admitted real writer exceeds its envelope, record a qualification failure and hold. When an independently injected `ENOSPC` strikes a writer with capacity proved available, record the write fault. Capture enough evidence for the distinction even if recording on the ledger must itself fail closed.

## 5. Memory and bounded source queries

### Placement and controls

Use a cgroup v2 delegation with an empty internal parent. Put the supervisor, key holder and key-free launch helper in one control leaf. Make that leaf a sibling of `upms-alloc` under the delegated parent. Keep each attempt in its existing `upms-alloc/<boot>:<attempt>` leaf. Source, anchor, verifier and their allocation-using children are born in that leaf. The attempt's PostgreSQL clients and tool children share its cap. Keep the helper control process separate from its children and keep it key-free.

The memory controller must be available and be enabled in `cgroup.subtree_control` through the required ancestor chain. Every internal domain node that distributes it must have no direct processes under cgroup v2's no-internal-process rule. The control leaf must also stay outside `upms-alloc`: B-0d checks `upms-alloc/cgroup.events` for recursive `populated 0`. A control leaf under that parent would defeat last-use and close proof. Retain those checks and the native `CLONE_INTO_CGROUP` birth. [Linux cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)

This needs a B-0d text amendment. Route it to the B-0d and owner-tool owners for delegation, control placement and the installed provisioning and verification actor. Propose that the service manager delegate `memory` in a root-owned unit and that the owner provision and check the empty internal nodes and control leaf before protected admission. The B-3 r5 owner sets and reads back the attempt controls at `_attempt_group`, under the launch barrier, before the first birth. Verify effective ancestor limits and headroom, pinned parent and leaf identities, and membership. The current owner-tool provisioning is fixture-only and does not establish this topology.

Set `memory.max=2147483648` and `memory.oom.group=1` on the attempt leaf. Set and read back `memory.swap.max=0` when exposed. If the file is genuinely absent on the pinned cgroup, use current verified host-wide zero active swap under OD-2. The bound applied-check record reports earlier host state. It does not serve as this attempt's fresh evidence. Carry that evidence across eligibility checks and revalidate on restart. Any active swap, failed read of an exposed control or lost policy proof holds. Give the control leaf a separate combined 1 GiB qualification budget, including retained key, log and archive buffers and cache charged there. Require at least 1 GiB of further measured host and ancestor headroom. Keep the existing OD-2 key-lifetime controls.

### PostgreSQL launch settings and memory budget

Pin these settings on all three cluster command lines. Check effective values on all actual connections and tool sessions. Reject overrides from database, role, session or callable-function settings. Bind the supported configuration and extensions. Do not alter the stopped source catalog.

| Scope | Proposed settings and execution limits |
|---|---|
| All three clusters | `shared_buffers=128MB`, `wal_buffers=16MB`, `max_connections=8`, `superuser_reserved_connections=1`, `maintenance_work_mem=64MB`, `autovacuum=off`, `temp_buffers=8MB`, `huge_pages=off`, `jit=off`. Disable explicit temp tables, replication senders and workers, background extensions and parallel query and maintenance workers. Pin `max_wal_senders=0`, `max_worker_processes=0`, `max_logical_replication_workers=0`, `max_parallel_workers=0`, `max_parallel_workers_per_gather=0` and `max_parallel_maintenance_workers=0`. Check anti-wraparound vacuum eligibility before using the bound. |
| Source | Read-only sessions. `temp_file_limit=0`, empty `temp_tablespaces`, `work_mem=4MB` to start, `hash_mem_multiplier=1`. At most four active memory-using statements, with at most four simultaneously live budgeted work-memory operations per statement. Allow up to 8 MiB only in a reviewed B-3 r5 packet after proof and measurement. Never raise the source temp-file limit. |
| Anchor and verifier, each | `work_mem=4MB`, `hash_mem_multiplier=1`, `temp_file_limit=655360` KiB and empty `temp_tablespaces`. At most four active memory-using statements with at most four work-memory operations each, or one serial 64 MiB maintenance operation run on its own. Permit only one temp-producing backend at a time. Bind launch concurrency and verify that all temporary files remain in the assigned `scratch:verify` tree. |

The source client's `TMPDIR` remains on `scratch:verify` under the existing decision. Pin every launch and client setting named in the no-spill packet and this amendment. Check the fixed memory and parallel settings in the catalog override checks as well as the effective checks. A forced source spill must refuse without writing spill bytes under the accepted clarification. In a full-bound positive there must be no temporary file on the source. [PostgreSQL 16 resource settings](https://www.postgresql.org/docs/16/runtime-config-resource.html)

| Attempt-wide component | MiB | Basis |
|---|---:|---|
| PostgreSQL shared and WAL buffers | 432 | Three times (128 + 16) MiB. |
| Base process memory apart from the listed buffers and query/maintenance work | 504 | Up to 14 server processes per cluster (eight connections and six postmaster or auxiliary processes), at 12 MiB each. |
| Query and index work | 256 | Source up to `4 × 4 × 8 = 128` MiB. Anchor and verifier up to 64 MiB each under the serial maintenance or query rule. |
| Launched tools and data transfer buffers | 256 | All applicable simultaneous clients and tools under the attempt leaf. Bound piped output and client buffering as well as the database work. |
| Charged file cache and kernel memory | 512 | Includes dirty pages and kernel charges on the admitted concurrent writer schedule. |
| Other overhead | 88 | Shared-memory overhead, plan and expression memory above the work-memory allowances, accounting margin and transient overlap. |
| **Attempt cap** | **2,048** | No overlap credit between the three clusters. |

These are qualification allowances. The cgroup supplies the hard ceiling. PostgreSQL's settings alone do not cap total memory. B-3 r5 must demonstrate the process counts, plan concurrency, full data and client buffering, charged cache and other overhead on the admitted concurrent path. An admitted workload that reaches allocation failure or exceeds an allowance needs a corrected proof and qualification. The control-leaf workers have their own budget and evidence.

On pressure or breach, observe available peak and current charges, baseline and final `memory.events`, ancestor pressure and child exits. Stop launching and block publication or later authorization on allocation failure, OOM or missing control evidence. Preserve fence and inventory. Require B-0d's positive `populated 0` and last-use proof under exclusion before protected effects. A kill or a supervisor exit supplies no drain proof. Reacquire and revalidate on restart. Keep an admitted bound failure distinct from an injected stress fault.

### B-3 r5 source query obligations

Replace both full-row sorts with one reviewed deterministic traversal across source, anchor and verifier. Verify `datcollate = 'C'` at admission on all three and check the collation used by the selected indexes. Bind a total row order including composite keys and ties. Preserve full projected-row, duplicate, missing-row, sequence and snapshot checks. Give every supported table a reviewed bounded traversal, including tables without a usable unique key. Such tables need an exact bounded multiset comparison or another proved deterministic enumeration that preserves duplicate counts. A refusal on a supported table at the admitted bound fails qualification. If the logical digest byte order changes, version `schema-44-logical-cut/v4` and keep older images on their bound oracle.

| Source query family | Required B-3 r5 bound |
|---|---|
| `upgrade_source._projection` and `upgrade_capture.logical_digest` | Replace whole-row sorts with the reviewed traversal. Bound catalog relation enumeration and the sequence reads as well. |
| `upgrade_source._payloads` | Bound the event/record join and the correlated tombstone lookup, including historical rows and removed units. Stream the rows and bound removed-unit state. Batch the deletion residue lookup over removed subjects and verify indexed key-inventory and pending-deletion probes. `P` caps the committed units only. |
| `upgrade_source._log_rows` | Use an indexed or otherwise bounded idempotency/result join. Stream client rows. Bound the authenticated log comparison and its retained row state or perform a bounded ordered comparison. |
| `upgrade_capture._key_refs` | Bound pending, destroyed and lifecycle scans, the `UNION` deduplication, purposes/versions join and both `ORDER BY 1` queries. Use an indexed merge or bounded probes and deduplication, with bounded result and key-holder buffers. |
| Archive suffix and log checks | Verify bounded plans for `backup.current_config` and the suffix's latest backup revision, `backup._personal_scope` and its scope/principal sort, `_publication_result` and `Committer.open_result` including the result/key join. Bound suffix key and backup inventory probes and `upgrade_log.verify_contents`'s per-entry replayable revision lookup. Keep point lookups and their output shapes checked. |
| Catalog, identity and file settings | Cover relation/extension ordering, `admit_source_catalog`'s role and function setting scans, and `role_database_digest`'s roles, membership joins, settings joins, file-settings ordering, and database/role/tablespace join. Prove bounds from the admitted catalog, config and metadata shapes. Bound the tenant row cardinality and encoded identity fields. |
| Tool and content-check SQL | Cover all SQL issued by schema-only and data-only `pg_dump`, including catalog loads, relation dependencies and COPY. Cover r5's added row, key and relation reconciliation scans and any per-database connections. Check expanded rows and fields, server plans, and client-side buffering for both the counting pass and sealing pass. |

Use plans with bounded indexed joins, ordered index scans, streaming aggregates or a proved bound on a sort/hash and its client-side state. Existing whole-result fetches and in-memory maps need bounded streaming replacements or proofs of their maximum resident bytes. Rows rendered as an unbounded value in a sizing query fail this obligation. Inspect plans at the effective settings and qualified population extremes. Cover every executed query and tool-generated query in the bound path, including replacements for the calls listed here. A new plan that has no no-spill proof blocks the route. A measured increase within the cap is allowed only with the reviewed packet and renewed no-spill and memory evidence. A named server cursor alone only bounds fetches to the client. B-3 r4 owes the isolated negative controls under the clarification. B-5b and L3 owe the admitted full captures after r5.

## 6. Evidence order and record

1. **Draft and decision.** The arithmetic gives proposed ceilings. The owner must decide the two readings, anchor destination and enforcement owners. An independent delta check and ratification precede use of this proposal.
2. **B-3 named fixtures.** Exercise the Q-1 pre-launch leg with fragment and inode shortages and exact surviving prefixes. Qualify the stopped file observers, parent/leaf placement, controller readback and no-swap fallback, sink and key-free checks, forced no-spill and override refusals, hard quotas, rename/link domains, WAL-guard crash, and fail-closed restart. Check filesystem geometry, ledger replacements and peak co-resident files. Use isolated, equivalent workloads to characterize writer guards and capture/verification failure residue before relying on them. Synthetic stage loads give guard credit only.
3. **B-5b once READER is lawfully open.** Use genuine settled PREPARED and INVENTORY. Test independent stopped-count refusals just above `L,N,R,P`, with other checks controlled. Test independent content refusals after source startup and before the first image byte. Include dump, maximum row, encoded keys, log and ID shape. Show identical fence status at both refusal boundaries and inventory any startup or scratch residue. Test actual admitted joint maxima and separate boundary fixtures where maxima cannot coexist. Include a full capture and verification at `P_max`, largest supported row and index build, incompressible image, archive extraction peak, WAL and temporary pressure, and meaningful simultaneous sessions. Exercise W26, W27 and W29 on the actual writers. Separate block and inode envelope breaches from injected write faults. Observe transient peaks before publication or unlink, the failed stops and restart/reacquisition. Keep genuine IMAGE and START on their prescribed distinct branch.
4. **L3 separately authorized.** Repeat applicable checks on the real pinned NVMe generations and ledger parent. Bind actual counts, source no-spill proof, current availability, peaks and retained inventory. The live cut need not be inflated to fixture ceilings. If Gate C evidence is still open, require an explicit owner disposition before live READER.
5. **Gate C and SC-8.** On separately authorized Gate C fixtures, exercise the actual interrupted corrected build, failed in-place target, forensic guard, exchange and retained original. Exercise W28's real stage writer and reconcile both sides of exchange, index/temp overlap and custody through release. Bind measured co-resident blocks and inodes to the protected route's applicable envelope before its WRITE. Forecasts, quota probes and synthetic loads supply no real-writer measurement. If evidence is absent or the reserve is exceeded, follow §1's hold, with ABANDON or RESCIND only at a prefix where the corresponding Gate A proof is lawful. Keep the OD-5 and disposition holds.

For each allocation and each reached cut retain initial occupied bytes and inodes, peak simultaneous totals, signed growth against the admitted live footprint, the per-writer component counts and peaks, and exact retained inventory. For nonzero `L` and `N`, also report each allocation's measured peak bytes divided by `L` and peak inodes divided by `N`, with baseline occupancy and absolute peak beside the ratios. Report phase and failure-state maxima separately, for the instance, three scratch roles and external ledger parent. Record window, pins, fragment size, transient capture method, stop/restart state and missing observations. A sampled ratio cannot replace a per-writer limit or an independent resident charge. An excess or unmeasured required branch holds qualification. Lowering or raising a ceiling needs a newly derived bound and applicable witness reruns under owner ratification.

The product owner and reviewer need to see which limit refused, how much space or memory the last lawful attempt used, and what is retained. Within this proposal the existing refusal and evidence surfaces record phase, counter, ceiling, observation, and fence effect, without exposing secrets or decrypted content. The projected per-phase and failure-state history is a qualification report. A new persistent telemetry surface is outside this amendment.

## 7. Change map from r2

| Finding | r3 change |
|---|---|
| F-CAP2-01 | §§2–3 give the dump, row, key and identifier checks a bounded producer after read-only startup and before sealing. READER reserves the full disk demand. The safe hold and proposed reading go to Owner question 4. |
| F-CAP2-02 | §4 charges 1,216 MiB for the compressed file and all extracted parts together. It gives the archive D4 owner byte, header, member, decoder and parser limits. |
| F-CAP2-03 | §4 derives both 1,536 MiB data lines and both 92,000-inode lines from the admitted live bounds and restore allowances. It adds 768 MiB of temp space per cluster, including a largest-index-build proof, and retotals all four allocations. |
| F-CAP2-04 | §5 proposes a control leaf outside the launch subtree, routes a B-0d text amendment, pins all three launch packets and derives the 2 GiB memory budget. Verified OD-2 no-swap evidence covers an absent swap control. |
| F-CAP2-05 | §5 inventories cut-sized source work and binds bounded plans and buffers to B-3 r5. It adds collation and keyless-table duties and a measured 8 MiB maximum in a reviewed source packet. |
| F-CAP2-06 | §2 replaces the stopped catalog decoder with main-fork counting and keeps later exact count reconciliation and layout qualification. |
| F-CAP2-07 | §4 sets `maximum_bytes` to 760 MiB and leaves 8 MiB for physical overhead on each image line. It also separates the ordinary archive's 512 MiB file cap from its 520 MiB physical line. |
| F-CAP2-08 | §4 routes hard quota setup to the owner tool. It preserves whole rename/link/exchange domains, specifies grouped guard conditions, and charges source WAL panic and residue. |
| F-CAP2-09 | §§1 and 4 keep the anchor charge conditional. Owner question 5 asks for a separate §B3 decision on its destination and key-free children. |
| SC-CAP-02 | §§1 and 6 propose a Q-1-style reading with SC-8. Reserve the later writes at READER, measure the actual Gate C writers on authorized fixtures before protected WRITE, and keep the safe PREPARED hold before START intent on the no-write branch. Positive READER stays held pending the owner's decision. |

## 8. Bound inputs

`R` is the repository root. Paths beginning with `R/` are relative to that root. All other paths below are relative to the authority checkout `R/.dev/wt16m`, branch `upms-increment-16c-merged`, commit `9b18b690a3e8f4915c10c7fcfffc851ad3f66925`. The hashes identify the inputs. The named ratifications and decisions supply authority within their stated scope.

| Input | SHA-256 |
|---|---|
| `R/.dev/wip/i16c/capacity/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r2_2026-12-20.md` | `1cff5e9b10d840ef83ed81a44fbea2c0316965209f0fe9fb86aa75a6e56756ff` |
| `R/.dev/wip/i16c/capacity/s16ccap2-author-findings.md` | `b1a9b5336b31e73a290bf7b3bc7abd66a6bc82b55469b84050e62061fe7bad71` |
| `R/.dev/wip/i16c/capacity/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_R2_Claude_Review_2026-12-20.md` | `0c696f116cba7006d775d25e78e3d87ad8a6118256b824bd360b2496656d25c1` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_OD2_Host_Memory_Policy_2026-12-19.md` | `15dbb9f4cadb66a58fa925de81aa4f6f98d9749f187e8cc7eb37be3cc1580166` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_OD2_Applied_Check_2026-12-19.md` | `d0c53ff0d9c1797805fa95d7002e8fbe6aa33aa54ccf731fe8d8e38e62828653` |
| `workplans/active/UPMS_Gate_B_B0c_Exit_Trace_r3_2026-12-18.md` | `677401a0a09eb7aa4bc5b1130d9e4d4c417b0f559ad83eb88c122ddd07795f10` |
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r2_2026-12-19.md` | `ab734c5d047e078bb34acaec31db5ed356e271e752a8c5f5aaa163fc05d842a7` |
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r3_2026-12-19.md` | `f093195651e521d03864d5523c2064d4ec83726aa6015899409d1eac60b9314c` |
| `workplans/active/UPMS_Gate_B_B0d_Mechanism_Design_r3_2026-12-19.md` | `e18bade9c676d412b8ca2a0ff1ba13d9e548a2ed88fccb9d1df8995aabcd82ef` |
| `src/upms/db/migrations/0001_canonical.sql` | `ab6b2c941cdccc28bd9a576c779f592d201dc767570e2c2a371c806eef5acf03` |
| `src/upms/cli.py` | `45943d0e37dd3953c54c2d98339a873b8e1b3a0a31b20aa196ad1d3ae78c1d4e` |
| `src/upms/restore_command.py` | `55cc2e000f6e8afd22e471afc6f1d352e3aeaaf8bfbdad2aa25fb3e8541b7dbd` |
| `src/upms/upgrade_log.py` | `71bea91a5410c56f13b8e8537ccf25f9dfce0af1a7907d117849e4c532b6b99f` |
| `src/upms/upgrade_roles.py` | `e0028017e68317743e400d8d5fee10d0979bc6f9e37497ca0f93c68ca3adc739` |
| `src/upms/committer.py` | `9e6adfd246a4da7463881f76b4d5e29fcbe5d187251c2d26432a9ff062b92767` |
| `src/upms/backup.py` | `51e7c04cb660873e07096542de76fe21ab651c892ec30882c20bea68a5c32e8b` |
| `R/.dev/wip/i16c/capacity/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r1_2026-12-19.md` | `6a5e5e9577cd7c8c50819c76b785262bc4842b5fc74df08e7c133cddc1ce68dd` |
| `R/.dev/wip/i16c/capacity/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_R1_Sol_Review_2026-12-19.md` | `4a519d6e2005d60a428a91a39aeb12ce6d28e0aa8743d09b246a6ab24d8924ac` |
| `workplans/active/UPMS_Gate_B_B0d_R4_and_B3_Glue_R3_Claude_Review_2026-12-19.md` | `2ababaee1b214a105c976c30a1b7e81f642951f4de673ccb8caae4819d4eec43` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md` | `cb24d4f9360701151409d53a5530a97a5e45c9dbf2091485d1552255efba7fdc` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `workplans/active/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r8_2026-12-18.md` | `b0ce99c3258d5806322e92df1b3167dc131b7e35346a72d4d717e131f955e41f` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_PREPARE_Capacity_2026-12-18.md` | `3fe0b9733577faa0830ccaba9bc9d1ffd4d4a428707ba505678cb01f49aa4458` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Successor_Workplan_Candidate_2_2026-12-19.md` | `4f7b7507583b70eb3586ddbeb0bf1f0294f7611749a12aea065f905181248e9c` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_B0d_and_Successor_C2_2026-12-19.md` | `c95aec3a870207fd03d93241c1b7e3d2316c8cc91c703ae52726c94b0e302e8b` |
| `workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r7_2026-12-18.md` | `f525ff2c8a2a1cac4641d010c6523c9239e4a7f8858f17c99e14926959a6b5ae` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_2026-12-19.md` | `029741fca703422645b8a177479afcee65a36c1f8a3a55901a8e7841134a97a1` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_Clarifications_2026-12-19.md` | `e799c9964fcc3e658cacbc503557f3c40f61996230a1035d06ad6fdacfea81f0` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_E24_Key_Free_Launch_Helper_2026-12-19.md` | `9792606869501bda66c1add2727023f81c4d0233241dff2ddd32c1c73b4eebb0` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_B0d_R4_2026-12-20.md` | `a9f8e8b035d15e06505853bcac81209bb7998fdbc6a8461ad3f9436ccb78e669` |
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r4_2026-12-19.md` | `0fa52c46f464251e0fb14526b512566bc842236a87124e3531d53dab45beca27` |
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r4_2026-12-19.md` | `0fb7936aad2378558fea367326fef5980daae751a6eee0d9f4e1c05ac142d429` |
| `src/upms/upgrade_image.py` | `7e2b95679e675ac6e8c7fd9d470f2fdfc220ab2cd9b570def1c7fad87030d826` |
| `src/upms/upgrade_source.py` | `f0883ba462df225dc9dabf0fde8f531f7dec810594d874e99fb64055c60f4952` |
| `src/upms/upgrade_capture.py` | `712b5189d418041b8d1852c22a1bfe8ecfdb111e82a8a5e7e3b987e4d205bafe` |
| `src/upms/gateb_b3_workload.py` | `dad988751a6d91028f792b346c9c9af4065fdb150426d50148904e39262e1cfb` |
| `src/upms/gateb_b3_helper.py` | `6d3b325f7c397a164a42370ff86bebb2551fd3450382461ccbeb99b8c2861293` |
| `src/upms/gateb_b0d_launch.py` | `c9da1463aafa4b11df02fe4c841627ed73285d651f23bea518c7580f3729401d` |
| `src/upms/canonical.py` | `c5324b29d2479acf384538fd295133217172b49a89641aef6ae26320296f0a0a` |
| `src/upms/objectstore.py` | `4fa6c69324907ea35ff8932081375d77e71caceee4bd1d3f6f2db55f4e6b9527` |
| `src/upms/archive.py` | `d478bb90412e4c8cfe74b1df11ac8a4e4527b99c18735319bec4288b8fac536b` |
| `src/upms/gateb_b0d_cutover.py` | `bc74c222c2bd6b98f324d614621a1c011b0194e16b54ba92a39e97f8f1ef2373` |
| `src/upms/upgrade_custody.py` | `856617442918d37612764e55ca1ca303d0d145c8dc4eabf2950d125d6105d148` |
| `src/upms/gateb_b0d_birth.c` | `190c7257ce64f5cfd916f6097a9c00faaaeda6b9c2d64519731dba05125de9eb` |
| `ops-draft/upms-luks.sh` | `c6365c3c3d5a28fb69fcde271a55ceb832cafc29fc32a3fe0a2f61dc745c7692` |
| `src/upms/ids.py` | `8a33a3228898177e2d9aa98b526bdf2eb368f1e507a24457a937b6f3959c82fe` |
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r7_2026-12-18.md` | `ad6bdf57dbbea3072182400b730c82d97a3debdf7422293a7f70cd60189a08b5` |
| `src/upms/gateb_b0d_lock.py` | `5445e112e543ba93c5acf1ed7a211711dd52f41380d34781c561c16665b0ab51` |
| `src/upms/gateb_b3_glue.py` | `8c245c8646ba4d7dea8845e4da3e49533d4fb257b0652c88420fcd5a5535eb2d` |
| `workplans/active/UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r4_2026-12-19.md` | `ac927284828917bc86b2c0b866b6511d6acb7833effb9769583ff71aa2272143` |

## Owner questions

1. **Can the source read its data without writing temporary files?** Recommend requiring B-3 r5 to use bounded reads for every source query and to test them at full size. Start at 4 MiB per work operation and allow a measured increase up to 8 MiB inside the memory cap. The verification databases may use bounded temporary files on their own disk.
2. **Who should check and enforce the limits?** Recommend that the supervisor count files on the stopped source and that the launch and storage owners enforce the limits. This requires reviewed B-0d rules for where processes run and owner-tool rules for setting and checking disk quotas.
3. **Can the fixture reserve space now for recovery steps measured later?** Recommend yes, together with SC-8. Reserve the later footprint at READER. Measure it with the real writers on approved Gate C fixtures before the protected attempt can write to its target. If it does not fit, keep the attempt fenced before WRITE and preserve the lawful no-write exit. A live READER needs its own decision if Gate C evidence is still open.
4. **Can we check the dump, row, key and identifier sizes just after read-only startup?** Recommend yes as a reading of Q-1 and r8 §1.1. READER reserves all the disk space up front. The running source supplies the content checks before the first image byte, and a refusal leaves the same fence in place.
5. **May the archive comparison database run on `scratch:verify` under the key-free helper?** Recommend yes as a separate §B3 decision. It authorizes that specific destination and its approved child processes, and requires them to appear in the protected inventory.
