# UPMS Gate B R13 scratch scope amendment, draft r12

**Date** 20 December 2026 · **Protocol** SSDP 7.2.1 · **Author** Claude (Anthropic, Opus 5.5), drafting subagent of the integrating session · **Status** D4 interface amendment candidate with a capacity erratum. Revises r11 after GPT-6.2 Sol's r11 NO-PASS (one High, F-SCR11-01, and three Lows, F-SCR11-02..04). It keeps the invariant structure. For Sol's delta review, then product owner ratification. The author cannot accept this text.

**Domain.** D4 work on R13 and B-3 Rule 4, plus one capacity erratum that the owner's Q1 direction requires. It does not reopen D3 contract 0.42. That contract places recovery copies "on their verified allocations" (§B3.5 item 5) and delegates layout (§B3.2).

**Shape, unchanged.** Each scratch mount root keeps the inherit flag clear and project ID 0. PREPARE keeps its physical sample there. At a fresh scratch generation the owner tool makes a fixed set of scope directories. It tags each one and sets its hard limits before it records any identity. Writer trees sit one level down, with their basenames unchanged.

**What r12 changes.** Only Sol's four r11 findings:
- F-SCR11-01: I-6, the S7 row, §7.2 and §18 state the reach of a failed adoption verdict. It holds owner adoption only. Ordinary admission and the routine sidecar checks keep their existing gates. A live writer or an unproved stop is re-checked after a lawful drain. Persistent unsupported residue holds owner adoption until a lawful exit.
- F-SCR11-02: A1 and A2 key their assertions to the actual journal and marker outcome.
- F-SCR11-03: A4 uses three distinct boot IDs. New control C6 is a valid ready state for A5's enrolled positives and for A10.
- F-SCR11-04: the nonce wording and I-3's classification wording.

Every section not named in §19 is r11 text, unchanged. The revision history before r11 is in the r9, r10 and r11 headers, all bound.

## 1. Bound inputs

W is `R/.dev/wt16m` at committed HEAD `66012cd9c1202e81d5680aad484c6882dbd10f32`, unchanged since r4. r12 adds these rows:

| Input | SHA-256 |
|---|---|
| `R/.dev/wip/i16c/scope/UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r11_2026-12-20.md` | `9a71fc7ed3fa6c9d787872ccd94d5cb6bcb2435c0420c94730af14722b4d3801` |
| `R/.dev/wip/i16c/scope/UPMS_Gate_B_R13_Scratch_Scope_Amendment_r11_Sol_Review_2026-12-20.md` | `6fc4c3c345ad149e463302b8b4df7b0b26071696f84f321f459cfb285c194ed8` |

r11 §1 is carried in full, by reference to the bound r11 bytes. It carries r10 §1 the same way, and r10 carries r9 §1. Contract 0.42 (`8c6448e9…`), R13 r7 (`ad6bdf57…`) and the capacity errata in `findings-r8.md` (`392a56ae…`) are bound from r1. Code hashes record current behaviour. They are not new code bindings. When implementation returns, every changed producer, caller, witness and manifest row is rebound (O-12).

## 2. Authority and normative scope

r9 §2 is carried. Ratification incorporates only R13 r7 line 136 and lines 138–152 and 154–165, as amended here. It also adopts the §5 erratum, under the owner's Q1 direction.

**Normative for ratification.** Only these:
- the scope layout and limits (§4), including the line 114 split (Q4);
- the single authoritative scope mapping (the §4.1 table), and the nonce exception at the mount root (§4.3, I-1);
- who creates and tags the scopes, and in what order, under the owner provisioning authority (§6.1);
- the stable pins, lock lifetimes, exact placements and operand identities (§§10.1–10.3 and 11);
- the §5 erratum;
- the replay predicate at S6 and S7 (§6.2);
- the exits under D2 r2 §B7.4 (§6.3);
- the hold on unplaced scratch writers (§13, Q3);
- invariants I-1 to I-6 (§6.4), including the adoption condition (I-6).

**D4 obligations.** Everything else is D4 specification that implements the normative content: the prefix rows (§6.2), the adoption walk (§7, realizing I-6), §4.1's module and import arrangement, §10.4's caller and hash list, the checker (§8), the v2 grammar and reads (§9), the producers, inventory, faults and migration (§§12, 14–16), the known-path list (§6.5) and the acceptance obligations (§17). They bind the implementation. They change by D4 review, as long as the normative content still holds. The known-path list is not claimed to be exhaustive. Where it misses a path, I-1 to I-6 govern.

## 3. Resolved clause map

r2 §3 is carried, with these changes:

| Source | Lines | Disposition |
|---|---|---|
| D4 witness table r7 | W22b (line 288) | The refusal of a WAL link stays. Option (b) is not pursued. |
| B-3 r5 | 57–59 | Birth cwd and operands follow §11.1. "Starts from the scratch pin" becomes "is born in its held data-directory pin under `scope-verifier`". |
| B-3 r8 | 167–176 (anchor restore sampling) | Kept, except the hold. "Hold above 288 MiB sampled allocated WAL" becomes: "Apply the §5 phase rules to every restore sample, including the end-of-restore boundary. In the admitted phase, a sample whose WAL charge exceeds 288 MiB or 384 inodes is the first trigger of a hold, and it is an admitted-phase failure. Once any hold has started the stop tail, compare every later sample, including the end-of-restore boundary sample, with the full sub-budget of 384 MiB and 512 inodes. A later sample within it adds no WAL failure. The original hold keeps its fence and its failure attribution." The sampler successor is a D4 obligation (§5). |
| Capacity r6 | 107, 110, 193 | Replaced by §5. Line 189 is read as §5 states. Lines 181, 183 and 197 are unchanged. |
| Capacity r6 | Q8 (line 423) | Its peak clause is replaced for the anchor WAL sub-budget by §5. Unchanged for Gate C. |
| Capacity r6 | 115 | No writer. The co-residence path is closed (§13). |
| Owner tool at W | `check_setup_roots` (`upms-luks.sh` 1978–2057) | Successor specified in §8. |

## 4. The fixed scope mapping

### 4.1 One table

This table is the single authoritative mapping. A second authoritative copy is a defect. Which module holds it, and which consumers import it, is D4 (O-11).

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

r2 §§4.2–4.4 are carried verbatim: the T-5 successor names at each root, the mount-root rule and the recovery-copy rows. One change in §4.3: the scratch-root nonce publisher is the one bounded runtime project-0 writer (I-1). The owner's setup and teardown checks and the replay predicate hold on a nonce (§§6.2, 8).

## 5. Capacity erratum (anchor and verifier WAL)

This text is for ratification with the amendment. It follows the owner's Q1 direction: one hard project quota per cluster. r4 replaces all of r3 §5.

> **§4 line 107 replacement row.**
>
> `| Verify · anchor WAL | Sized replica WAL envelope with imposed pauses. A measured sub-budget inside the anchor cluster's single hard project quota, which also encloses the anchor data and temporaries lines. No WAL-only kernel limit. | 384 | 512 |`
>
> **§4 line 110 replacement row.**
>
> `| Verify · verifier WAL | Minimal WAL with a separately bounded metadata schedule. A structural sub-budget inside the verifier cluster's single hard project quota, which also encloses the verifier data and temporaries lines. No WAL-only kernel limit. | 512 | 2,048 |`
>
> **§4 line 193 replacement paragraphs.**
>
> Keep this line as a measured sub-budget of 384 MiB and 512 inodes inside the anchor cluster's hard project quota. That quota is 2,688 MiB and 93,536 inodes. It covers lines 106 to 108 together. No kernel limit applies to WAL alone.
>
> *WAL charge.* The WAL charge is two numbers, read on one basis for run-time samples and for qualification peaks. The WAL set is the `pg_wal` directory, its `archive_status` and any `summaries` directory, every regular file in `pg_wal` (segments, `xlogtemp.*` temporaries, partial and history files), and every entry in `archive_status` and `summaries`. Each inode counts once, by device and inode number. A still-charged unlinked WAL inode is a file unlinked from the WAL set but still open in a cluster process. The block charge is the sum of `st_blocks × 512` over the WAL set and every still-charged unlinked WAL inode. The inode charge is the count of those inodes. An entry of any other type holds.
>
> *Phases.* The admitted phase runs from postmaster birth until the stop tail starts. The stop tail starts at the earlier of the first hold of any cause and the supervisor's shutdown request after the last admitted read. It ends at positive stopped-state classification.
>
> *Ceiling.* Every WAL charge in the admitted phase must be at most 288 MiB and 384 inodes, three quarters of the sub-budget. This covers sampled values, transient peaks between samples, the longest checkpoint and the largest single statement or in-flight burst.
>
> *Through-stop allowance.* Every WAL charge in the stop tail must be at most 384 MiB and 512 inodes. The allowance of 96 MiB and 128 inodes starts only when the stop tail starts. It never credits the admitted phase. An ordinary shutdown is a stop tail. Its shutdown checkpoint, recycling and removal count.
>
> *Run time.* Sample the WAL charge at 1 MiB of input progress and at every boundary, in both phases. The 288 MiB / 384-inode sample rule applies only in the admitted phase. There, hold when a sample exceeds 288 MiB or 384 inodes. That crossing sample is an admitted-phase qualification failure, and its hold starts the stop tail. On a hold, send no new input, keep output draining and stop the cluster under the existing fence. Samples taken in the stop tail are compared with the full sub-budget, 384 MiB and 512 inodes. A stop-tail sample above 288 MiB that stays within the full sub-budget passes. A stop-tail sample above the full sub-budget is a failed stop.
>
> *Missed transients.* Samples can miss a transient. Qualification closes that gap. The fixture's transient-peak observer records creation, growth and removal between samples on the same basis. A transient above the ceiling in the admitted phase fails qualification, even if no sample saw it. A transient in the stop tail is compared with the full sub-budget.
>
> *Failed stop.* A stop tail that exceeds 384 MiB or 512 inodes, hits the cluster quota, or does not reach positive stopped state fails qualification. Keep the fence, positive drain, stopped-state evidence and charged residue. A recovery start needs separate authority under line 234. A sampled crossing gives no guarantee that shutdown can finish normally.
>
> *Qualification content.* Qualify sharp expansion, low-fill and heavily split indexes, the longest checkpoint, the largest in-flight burst and indivisible statement, both restore boundaries, both read phases, ordinary shutdown and failure through stop. Record LSN distances and the WAL charge peaks of each phase. On any failure above, correct and requalify the schedule or resize the line. A pause must be confirmed before it earns credit.
>
> *Line 189 reading.* Its qualification high water of 288 MiB is the admitted-phase ceiling above, on the WAL charge basis, transients included. The planned 288 MiB peak, including its 64 MiB for queued work, checkpoint WAL and overshoot, lies inside the admitted phase. It is not the through-stop allowance. The pacing arithmetic of line 189 is unchanged.
>
> **§4 inserted after line 193: fault containment.**
>
> The cluster quota bounds the anchor as a whole, not WAL alone. Between samples, WAL can grow past its ceiling or its sub-budget. The excess then uses the same cluster's data and temporaries headroom. The first write to fail at the quota may be a data, temporaries or WAL write. The kernel does not report which line overran. The supervisor attributes an overrun from its samples and the stop observation. An overrun it cannot attribute is a qualification failure of lines 106 to 108 together.
>
> Other projects keep their own quota headroom in every case. Other admitted writers keep their physical space only when the physical-fit proof of the adopted line 228 and line 232 errata holds at admission. That proof charges each directly writing tree at its hard block and inode limits, with the held lines and the untouched reserve. Without that proof, an anchor overrun up to its cap can reduce free space at the shared mount root. Line 234 applies at the cluster quota. A failed WAL write there can make PostgreSQL panic. The crashed cluster and its residue stay charged, and the fence, positive drain and stopped-state evidence are required.
>
> **Verifier.** The verifier WAL line stays structural. Line 181's sizing, line 183's maximum-cost metadata ledger, the closed schedule, the per-operation proof and the fixed launch and stop charges are unchanged. No three-quarter ceiling applies. Q8 names the comparison database, which is the anchor, and Gate C writers. The cluster quota is 2,816 MiB and 95,072 inodes. It covers lines 109 to 111.
>
> *Terms.* Each line 181 term must fit its own bound: the stopped segment pool at most 128 MiB; residual restore and read WAL at most 256 MiB, proved by the line 183 ledger; initialization, startup, commit, abort, checkpoint and shutdown WAL at most 64 MiB; segment edges, temporary segment files and namespace charges at most 64 MiB. The inode charges fit line 181's guard. A term above its own bound fails qualification, even when the total fits.
>
> *Envelope.* The verified occupancy envelope is the sum of the term bounds that the successor verifies for the admitted schedule, on the line 193 basis. It never exceeds line 181's terms and is capped at 512 MiB and 2,048 inodes. An initializer's WAL peak before the postmaster starts is charged in the same guard. Files that survive from it count once, in the pool.
>
> *Comparison.* Every sampled or transient WAL charge, in the admitted phase and the stop tail, and the initializer's pre-postmaster peak, is compared with that envelope. A charge above it fails qualification.
>
> *Successor.* The held verifier-restore successor derives its sampling cadence and its hold and stop threshold from this envelope, so that the stop tail stays inside it.
>
> **Q8 replacement, anchor.** For the anchor WAL sub-budget, replace "with peaks at or below three quarters of the applicable limits, including the longest checkpoint and largest single statement" with this. Every WAL charge in the admitted phase, sampled or transient, must be at or below three quarters of the sub-budget, 288 MiB and 384 inodes. That includes the longest checkpoint and largest single statement. Every charge in the stop tail must be at or below the full sub-budget, 384 MiB and 512 inodes. Both use the line 193 basis. In Q8, "backed by hard quotas" means the enclosing cluster quota for the anchor. Q8 stays as written for Gate C writers. Line 197 is unchanged.

**D4 obligation: sampler successor.** The committed sampler (`gateb_b3_capacity.py` 93–127) has three gaps:
- It sums allocated blocks of named segment and `xlogtemp` files only.
- It counts no inode, no WAL directory, no `archive_status` or `summaries` entry, no other regular file and no still-charged unlinked WAL inode.
- It opens `anchor-data` from the mount root.

D4 owes a successor sampler on the line 193 basis, opened through the `scope-anchor` pin, with its own witness. Unlinked WAL inodes are found through the cluster processes' open descriptors, counted once by device and inode. If they cannot be read, the sample holds. The qualification transient-peak observer uses the same basis. Until both bind, no WAL qualification evidence counts. Positive READER and full-bound qualification stay held as before.

What the owner gives up, stated plainly: with no WAL-only limit, a fast burst between samples can take anchor data or temporaries headroom before the sampler sees it. The cap on the whole cluster still holds. Other projects keep their quota headroom. Other writers keep their physical space when the physical-fit proof holds.

## 6. Owner tool: order, durability and the prefix classifier

### 6.1 Fresh scratch generation

This applies to every fresh scratch generation formatted by the shared `open_all` path, from `setup` or `open`. It runs in one owner process under exclusive O and the existing scratch use exclusion.

**Owner provisioning authority.** S1–S7 are owner effects of authorized `setup` or `open` under owner-tool r4 §§2 and 4. They are not service or workload admission, so I-1 does not govern them. They are limited to the effects listed here: mapping, format, mount, `lost+found`, mount-root owner and mode (`upms-luks.sh` 1353–1368, 1808–1819), and the scope roots, tags, limits and records of S2–S7. They admit no writer.

- **S1.** Existing steps: opening intent with boot, intended generation number and filesystem UUID; mapping; format; `mount_intent`; mount; `lost+found` check; mount-root owner and mode.
- **S2.** For each scope in table order: exclusive `mkdir` at the held mount-root descriptor, mode 0700; `fchown` to the service account; read the ID's usage and limits as zero and the new directory as ID 0, flag clear and empty; recheck policy; tag (`FS_IOC_FSSETXATTR`) and read the tag back; recheck policy; set limits (`Q_SETQUOTA`) and read them back (`Q_GETQUOTA`); require usage of exactly one inode and the root's own `st_blocks × 512` bytes from `fstat` on the held descriptor. Require the mount root's `st_blocks` unchanged, or charge its growth once in the physical proof.
- **S3. Namespace and quota durability.** `fsync` each scope descriptor, then the mount-root descriptor. Then `quotactl_fd(Q_SYNC)` for project quotas on the root descriptor. Then `syncfs` on the root descriptor. Then read back again on the held descriptors: ID and flag, limits, usage. Any error or difference holds.
- **S4. Private scope rows.** Write the rows into the generation's private owner state with the existing atomic state write (temporary, file sync, rename, parent sync). Read the bytes back and compare. Each row has the §9.1 fields. The rows are bound to the boot, generation number, filesystem UUID, mapped device and opening intent. This is the first durable claim of any scope identity.
- **S5.** Existing generation publication, by the existing forward journal `publish_generation-<name>` (`upms-luks.sh` 44–55, 737–764, 1834–1836). The existing syncs of the mount path and mapper at that edge (`upms-luks.sh` 1769–1777) stay. S5 only publishes a projection of private state verified at S3 and S4. It needs no live replay check, because a public `current` without readiness and v2 grants nothing for scratch (I-1, I-5).
- **S6.** After the §6.2 replay check, the existing readiness publication (`upms-luks.sh` 1784–1792): write the version 2 storage record, derived from the private rows, then read it back. The existing `replace_file` syncs file and parent.
- **S7.** After the replay check again and v2 equality, the ready marker, last. The existing `boot-settled` publication (1793–1794) lies between S6 and S7.

Policy is rechecked before each quota effect, as owner-tool r4 §3 requires. A violation takes the existing refusal and incident routes. The post-seal hold on `open` is unchanged.

### 6.2 Replay predicate and readiness prefixes

**Replay predicate.** Authorized `setup` and `open` evaluate it from held descriptors before writing S6, and again before S7. Its facts come from private rows and live observations, never from a stored v2 record. S7 also needs v2 equality with the private rows (§9.2). The predicate passes only if all of these hold:
- **Root names.** The mount root holds exactly `lost+found`, empty, and that allocation's scopes. A nonce or any other name holds, because nonce publication cannot precede readiness (I-1).
- **Identity.** Each scope passes the §9.5 identity checks against its exact private row.
- **Accounting and enforcement.** `Q_XGETQSTATV` shows project accounting and enforcement live on the generation.
- **Limits.** `Q_GETQUOTA` for each scope's ID shows the hard block and inode limits equal to the bound scope in verified units (hard KiB and hard inodes of §4.1), and both soft limits zero.
- **Usage.** The §7.1 privileged empty-scope proof: no entry, and usage exactly the recorded root charge.

A failure before S6 writes no readiness publication. A failure before S7 writes no marker. The prefix already committed stays, and I-2 classifies it. `status` never evaluates the predicate.

**Prefixes.** These rows realize I-2 and I-3 for a present generation in the current boot, with its mapping and mount present. Other states follow §6.3, which keeps priority. A durable interrupted close is classified first.

| Durable prefix | Authorized `setup` or `open` | `status` |
|---|---|---|
| S1–S3 effects, S4 not durable | Hold `scratch_scope_unproved`. This is D2 r2's "identified incomplete" cell. | Reports `absent`. |
| S4 durable, S5 not | Roll forward to S5 under the existing exact-prefix rules. No predicate and no v2. | Reports `absent`. |
| This role's S5 durable; another role, or the instance, not yet ready | Continue lawful per-role boot work for the other allocations (I-2). No storage read and no S6. | Reports `absent`. |
| Complete verified set and every readiness gate; boot row `booting` | One stable classification of the existing storage file under O (I-3). With no file, a proved predecessor, or current-boot bytes equal to the private derivation: the predicate, S6 and its readback, `boot-settled`, the predicate with v2 equality, S7. With ambiguous bytes, or current-boot bytes that differ: hold. | Reports `absent`. |
| `boot-settled` journal not committed | The existing rollback to `booting` (W04i, `tests/test_gateb_owner.py` 1728–1739). The row above then applies. | Reports `absent`. |
| `boot-settled` committed, marker absent, same boot | Readiness resumption holds `held: readiness is unavailable`, as at W (I-2). No marker is written. | Reports `absent`. |
| S7 durable | Owner adoption under I-6 (§7.2). A failed verdict holds owner adoption only. Ordinary admission and the routine sidecar checks keep their existing gates. | Verifies read-only (§9.4) and reports. |

`status` reports readiness only. At W the marker reader returns `absent` before any verifier (`gateb_lock.py` 231–260). Any scope diagnosis is a separately authorized observation (§9.4). S5 is durable once the public manifest shows the generation `current`, whether the live publisher or the `load` recovery wrote it (I-5). A crash after S6 and before the `boot-settled` commit leaves the boot row `booting`, and the whole readiness publication is retried. At W a committed `boot-settled` with no marker is handled like a same-boot readiness withdrawal (`upms-luks.sh` 1751–1752, 1799–1803). So readiness resumption holds there. It leaves by §6.3 after a real reboot.

**Interrupted S5 publication.** Scratch S5 is the existing forward journal `publish_generation-<name>` (`upms-luks.sh` 44–55, 737–764). Its recovery in `load` is unchanged (I-5). It checks the operation, the successor projection, the serial document and the history before any write (579–581, 583–605, 659–665, 691–722). So `status` may complete S5. The same prefix follows an uninterrupted S5 and a crash before S6, so recovery adds no new state.

**F-RB1-01.** The exposure predicate repair is present at W (`upms-luks.sh` 1002–1012). Its independent binding and the separate installed authority are still owed. Installed `setup` and `open` stay held until both bind. T3a stays.

### 6.3 Exits and accounting

r2 §5.2's exit and accounting text is carried: `abandoned-open` only on D2 r2's exact condition; `restart` at a later boot only after verified mapping absence; copy disposition separate under 0.42 §B4.4. Never reset counters, recalculate usage, change a limit, retag, reformat or remove a scope to make progress.

**A public `current` generation that never became ready.** The existing classifier at W handles every case. No new exit is needed. A durable interrupted close is classified first in each case.

| Boot of the generation | Mapping | Outcome at W | Source in `upms-luks.sh` |
|---|---|---|---|
| Current | Usable | The §6.2 replay check, then S6 and S7. On any failure, hold. | `open_all` 1745–1768; `publish_readiness` 1784–1797 |
| Current | Incomplete or ambiguous | Hold `unpublished_mapping_unverified`. | `boot_observations` 1556–1557 |
| Current | Verified absent | Hold `held: current scratch mapper absent in this boot`. No `abandoned-open`. | 1558–1559 |
| Earlier | Verified absent | `restart`, by the existing `record_restart_retirement` step. | 1553–1555; 1837–1838 |
| Earlier | Present or ambiguous | Hold `earlier_boot_mapping_present_or_ambiguous`. | 1553–1555 |

D2 r2 §B7.4 gives `abandoned-open` to an interrupted intent. Once S5 is durable in owner state, the opening has finished. The generation is `current`, not an interrupted intent. So D2 r2 does not allow `abandoned-open` there. The rule is the existing hold. The generation leaves by `restart` after a real reboot. To reach this row in one boot, the scratch mapping must vanish without an owner close. The cost is a held host until reboot. It fails closed. No new rule is needed beyond binding this hold.

A same-boot `boot-settled` prefix without a marker holds readiness resumption (§6.2). After a real reboot it takes the earlier-boot rows. These exits come before any I-2 readiness work.

### 6.4 Invariants

These govern every path, listed in §6.5 or not.

- **I-1. Service and workload admission.** This governs service and workload admission: the entry, legacy direct admission, B-3 launch and supervisor writers, enrolled or not. Every affected target, including every target the operation will create, is classified before the first effect. An unresolved possible scratch target holds. A target is a scratch target if it resolves at or below a scratch allocation's mount path, or lies on a scratch allocation's device. A scratch target is admitted only after a default bind has proved readiness `current` and an exact current-boot v2 record. The proof is frozen under the current acquisition and held, with its pins, through use. The target must also be a §4.1 scope or child that admits the writer. Before enrollment no default bind exists, so a scratch target refuses. Admission outside scratch is unchanged. Two cases lie outside I-1:
  - the owner provisioning authority of §6.1, which is separate owner authority;
  - the scratch-root nonce publisher, the one bounded runtime project-0 case. It writes only `.upms-nonce` and `.upms-nonce.tmp` at a scratch mount root, under its existing readiness, intent and pin checks (0.42 §B1.4; R13 r7 154–165).

  The I-4 lifecycle effects keep their own gates. The `_Entry` methods and call-site wiring are D4.
- **I-2. Readiness publication.** S6, `boot-settled` and S7 are host-wide. Only authorized `setup` or `open` writes them, in that order. Before S6, the complete verified current-boot set and every existing readiness gate must hold (0.42 §B7.1; D2 r2 line 59; `gateb_protocol.py` 1020–1034). Every scratch scope must also pass the replay predicate. Until then, lawful per-role boot work continues. Before S7 the predicate must pass again, with v2 equality. A failure before S6 writes no readiness publication. A failure before S7 forbids the marker and preserves the committed prefix. The existing journal rules classify that prefix: an uncommitted `boot-settled` rolls back to `booting` (`tests/test_gateb_owner.py` 1728–1739). A committed `boot-settled` with no marker holds readiness resumption in the same boot (`upms-luks.sh` 1751–1752; `tests/test_gateb_owner.py` 1855–1866). The §6.3 exits keep priority.
- **I-3. Storage record.** Under O, before S6, authorized `setup` or `open` makes one stable classification of the existing storage file. No scope evidence is derived from it. An earlier record is recognized only when its exact historical generation set and owner provenance are proved, including across intervening boots that never reached S6. Stale bytes confer no scope evidence and never authorize a consumer. Only a lawful S6 replaces them. Ambiguous bytes, or current-boot bytes that differ from the private derivation, hold. The read mechanics, the proof and the encoding are D4.
- **I-4. Restricted effects.** The restricted `owner_policy` and `disposition_only` observers get no scratch admission and no scope pin. An entry bound by one of them admits no other operation. Their effects stay the existing incident, disposal and history effects under their existing gates. So do the owner tool's policy, taint, disposition, restore and teardown effects. Copy-dependent decisions need the positive evidence of 0.42 §§B3.5 and B7.2 and D2 r2 lines 62 and 65–66. Copy evidence that cannot be obtained without a scope pin holds the operation that needs it.
- **I-5. S5 recovery.** The existing forward journal recovery of scratch `publish_generation` is unchanged (owner-tool r4 §4). A public `current` that it produces grants nothing beyond I-1 to I-4.
- **I-6. Owner adoption.** Owner adoption is authorized `setup` or `open` relying on readiness it finds durable. Before it, every scratch writer must be stopped. Every charge in each scope must be positively attributed to an admitted object. A failed verdict holds owner adoption only. Ordinary admission and the routine sidecar checks stay governed by their existing gates. A failure is one of two kinds:
  - **A live writer or an unproved stop.** Owner adoption may be checked again after a lawful drain.
  - **A stopped generation with persistent unsupported residue:** a surviving socket, FIFO, device, symbolic link or other unattributed special inode, or an unattributed charge. Owner adoption stays held until a lawful §6.3 exit.

  Independently authorized lifecycle effects keep their own gates. A durable interrupted close keeps priority. The walk, the verdict representation and the wiring are D4 (§7.2).

### 6.5 D4 obligations: known paths

The implementation must cover these known paths. Line numbers are at `66012cd`. The list is not claimed to be exhaustive. I-1 to I-6 govern any path it misses.

| # | Path | Obligation |
|---|---|---|
| O-1 | Legacy direct admission. `route` classifies only an enrolled host (`gateb_entry.py` 204–213, 721–746). `admit_direct` proceeds without `ordinary` when there is no entry (758–776). `cli.init` creates directories through it (`cli.py` 64–85). Scratch mount roots are owned by the service account (`upms-luks.sh` 1367–1368). | Classify every affected target in `route`, including targets the operation creates, before the legacy return. Refuse or hold per I-1 before the first effect. Keep legacy admission outside scratch unchanged. |
| O-2 | Default bind. `_readiness` (`gateb_entry.py` 234–238), `_bind` (345–349), `_target` (410–411), `ordinary` and `action` (615–636), PREPARE capacity and attestation (463, 495–529), `_classify` (283–293). | Put the I-1 boundary here for enrolled scratch targets, with the current-boot v2 record (§9.3), the proof frozen under the acquisition, and the pins held through use. Cover preparation, child launch, the missing-marker short-circuit and outside-scratch controls. |
| O-3 | Restricted observers. The restricted `_bind` (345–361), `_owner_policy_observer` (580–590), `_observed` and recovery inventory (606–610; `gateb_recovery.py` 235–255, 264–299), the unmapped disposition branch (680–682), the mounted disposition `_target` (686), `reconcile_policy` (638–649). The cached bind returns early (346–347). The supervisor-first instance-only route (533–561). | For each restricted operation, keep its actual evidence and gates. `RECORD_POLICY_WITNESS` uses the incident scope, policy and history, and needs no general scratch inventory (`gateb_protocol.py` 1057–1075). Disposition keeps the exact owner row, enrollment, policy, fence and copy evidence where required, on both the mounted and the verified-unmapped branch. Hold dependent conclusions on unknown copy facts. Use an operation-specific bind that cannot be reused in either direction across default and restricted modes (I-4). |
| O-4 | Owner readiness producers. `open_all` (`upms-luks.sh` 1745–1768), `publish_readiness` (1784–1804), `begin_boot` (1693–1702), which keeps the storage file. The file path (336) is replaced at S6 (1790–1792) and removed at teardown (2103). | Implement the §6.2 rows, I-2 and I-3, including the complete-set precondition and both failure outcomes. |
| O-5 | Readiness readers. `gateb_lock.observe_readiness` (`gateb_lock.py` 231–260) returns before the verifier when the marker is absent. `gateb_host._verify_readiness` (`gateb_host.py` 789–830). `bind_storage`, `read_storage` and `read_manifest` (518–550). Owner `verify_readiness` (`upms-luks.sh` 1848–1872). | A v2-only reader bound to the current boot (I-3). No readiness-dependent callee is entered when the marker is absent. |
| O-6 | Enrollment. `enroll` (`upms-luks.sh` 1879 onwards), `first_scope` (1874–1877), model AUTHORIZE and ENROLL (`gateb_protocol.py` 1942–1948, 1964–1965). | The §8 order: v2 record, join and checker before `validate` and before any enrollment write. |
| O-7 | Owner effects outside admission. Policy incident and taint persistence (`upms-luks.sh` 1030–1073, 1054–1064), `project-policy` (1075–1114), `disposition` (903–940), `restore` (1951–1965), teardown with its checker, close and delete (2059–2103, 2074–2094). | Keep the existing gates. Admit no writer (I-4). |
| O-8 | B-3 launch. `DraftSupervisor.start` (`gateb_b3_glue.py` 155–169) needs its caller's `authorize`. No installed caller exists at HEAD. | Every installed caller's `authorize` goes through the I-1 boundary. |
| O-9 | S5 recovery. `load` and `recover_publication` (`upms-luks.sh` 579–605, 659–665, 691–722). | No change (I-5). |
| O-10 | Owner provisioning. `make_mapping` and the mount-root owner and mode (`upms-luks.sh` 1353–1368), `open_mapping` (1808–1819). | Limit to the §6.1 effects. Admit no writer. |
| O-11 | The §4.1 table's home. | One module holds it as a constant. The owner tool (through its pinned loader), the storage reader, the host reader, the entry, the inventory, the conflict check, the B-3 workload and helper, `archive.validate`, B-0d launch and the tests import it. |
| O-12 | Callers to rebind. §10.4. | Rebind each with its witness and manifest row. |
| O-13 | Nonce publisher. `NoncePublisher` (`gateb_nonce.py` 92–240); `execute` has no caller at HEAD. | Bind its runtime effect to I-1's nonce case, with its readiness, intent and pin checks. |
| O-14 | Adopted readiness. §7.2. | Realize I-6. |

## 7. Scratch adoption walk

This applies to scratch scopes only. The instance walk is unchanged. The ordinary launch and inventory sidecar checks (sidecar r2–r5) stay as they are. They are not adoption. The instance F-RB1-06 disposition stays separate.

### 7.1 Before readiness was ever published

No writer can have run (I-1). Before S6 and before S7, each scope must hold no entry. Its usage from `Q_GETQUOTA` must equal the recorded root charge exactly. Any entry or extra charge holds `scratch_scope_unproved`.

### 7.2 Adopted readiness

This walk is the D4 realization of I-6. `setup` or `open` that finds S7 durable and would rely on it runs it first:
1. Hold exclusive O and the scratch use exclusion. The existing last-use census must show no live writer and no descriptor into the allocation other than the owner's pins.
2. `syncfs` on the root descriptor, so delayed allocation is settled.
3. From each held scope pin, walk depth first by name. `fstatat` each name without following links before any open.
4. Directory: open with `O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC`. Same object as the `fstatat` result. ID equal to the scope's, inherit flag set, `st_dev` equal to the generation device, descriptor mount ID equal to the root pin's. Link count equal to 2 plus its subdirectories.
5. Regular file: open with `O_RDONLY | O_NOFOLLOW | O_NONBLOCK | O_CLOEXEC`. Same object, same ID, device and mount ID. Link count exactly 1.
6. Any other type (socket, FIFO, character or block device, symbolic link): hold `scratch_adoption_unattributed`. Do not open it. Do not remove it.
7. The sum of `st_blocks × 512` over every entry and the root, and the entry count plus one, must equal the project's usage from `Q_GETQUOTA`. A difference holds. It may be an open-deleted file, a reservation or a hidden alias.
8. At each scope root apply §4.2 and the copy grammar. Deeper names are attributed by steps 4 to 7.

`status` may run steps 3 to 8 read-only. It uses project-view `fstatvfs` usage in place of `Q_GETQUOTA` and skips `syncfs`. It reports a difference as unproved. It never adopts, publishes or removes.

A surviving postmaster socket therefore holds owner adoption until a lawful §6.3 exit. A live writer or an unproved stop holds it only until a lawful drain and a fresh walk. Neither changes ordinary admission or the routine sidecar checks (I-6).

## 8. Setup and teardown checker

`check_setup_roots` (`upms-luks.sh` 1978–2057) gets an equivalent successor at the same authority boundary. It has two callers at HEAD, and both are bound here:
- **Teardown** (`upms-luks.sh` 2074–2081) runs it before it withdraws readiness or deletes backing files.
- **Enrollment** `authorize` and `activate` run it through `first_scope` (`upms-luks.sh` 1874–1877), from the evidence function at 1889–1892.

**Observation.** Neither caller has `setup` or `open` authority. So the checker never calls `Q_GETQUOTA`. It uses only the §9.4 reads, under exclusive O and the existing scratch use exclusion, with the last-use census showing no writer. For each scope it first verifies the project view per §9.4: `f_blocks × f_frsize` and `f_files` equal the bound limits. A view that cannot discriminate holds. Root-only usage is then exact: `(f_blocks − f_bfree) × f_frsize` equals the recorded `root_bytes`, and `f_files − f_ffree` equals 1.

**Enrollment order.** The existing policy check at 1882 and 1891 keeps its incident route. Then `first_scope` runs the v2 record check (§9.3: `load_record`, the §9.2 join, and the scope rows against the kernel), then the checker. Both come before `validate` and before any enrollment state, journal or manifest write.

**Predicates, unchanged from r3.** For each scratch allocation with a mounted current generation:
- The root names must be exactly `lost+found` plus that allocation's scopes. A nonce or nonce temporary holds. Any other name holds.
- Each scope is opened by fixed name from the root descriptor with the existing directory flags. Its inode, inode generation, ID, flag, UID, GID and mode must equal the private row. It must be empty, by pinned enumeration. Its usage must equal the root charge, as observed above.
- With `first`, each scope must also be the same object as the owner's held setup pin for it. The owner's pin set gains the scope pins.
- A generation without durable private rows holds here.
- A missing or unknown scope, any entry in a scope, or a retained copy holds before any teardown effect.

The existing enrolled, later or retired, and post-seal gates stay. The scope pins are owner descriptors. They enter the existing close accounting before unmount and the last-use census.

A crash during S2 or S3 in a disposable setup therefore leaves a held mounted generation. It leaves by the §6.3 exits.

## 9. Storage record version 2 and reads

### 9.1 Grammar

- **File.** `generation-storage-v2.json` in the owner's public directory, replacing the v1 name in `gateb_storage.RECORD`. Teardown's removal list (`upms-luks.sh` 2103) covers it.
- **Bytes.** Canonical: `gateb_storage.encode` (sorted keys, separators `,` and `:`, no NaN, one trailing newline). The reader requires `raw == encode(document)`.
- **Top level.** Keys exactly `version`, `boot`, `fixture`, `generations`. `version` is the integer 2. `generations` is a list in the exact `expected` order, one entry per allocation.
- **Entry.** The v1 key set exactly. The v1 checks of mapping, formatter, format argv, superblock and geometry are kept.
- **Instance `projects`.** The v1 rows and checks, unchanged.
- **Scratch `projects`.** An object whose keys are exactly that allocation's scope names in §4.1. Each row has exactly the keys `id`, `hard_kib`, `hard_inodes`, `root_bytes`, `root_inodes`, `inode`, `inode_generation`, `uid`, `gid`, `mode`. All are integers. `id`, `hard_kib` and `hard_inodes` equal the table. `root_bytes` is the S2 root charge in bytes: positive and a multiple of 4,096. `root_inodes` is 1. `inode` is positive. `inode_generation` is in 0 to 2^32 − 1. `uid` and `gid` are the service account's. `mode` is 448 (permission bits 0700).

`root_bytes` and `root_inodes` are the provisioning charge only. Fresh headroom is never read from the record. It comes from the live project view (§9.4).

### 9.2 Join

The owner derives the public record from the private rows. Before S7, and at every readiness check (`upms-luks.sh` 1865–1868), it requires the public bytes to equal the bytes derived from private state. Both bind the same boot, generation number and filesystem UUID. Readers see only the public record and check it against kernel facts.

### 9.3 Readers and consumers

- `gateb_storage.load_record` accepts version 2 only. A v1 record is refused.
- For readiness-bound consumers, an absent or refused record makes the quota-backed path unproved: PREPARE, readiness-bound scope pins and every quota-backed writer hold (`HostUnknown`). A record from an earlier boot counts as refused (I-3). The owner's replay before S6 (§6.2) takes no facts from v2. Before S6 it only classifies the storage file (I-3) and derives no scope evidence from it.
- Legacy readiness and the restricted `owner_policy` and `disposition_only` paths keep their own behaviour. They open no scope pin. I-4 governs them.
- `gateb_host.bind_storage` carries the scope rows into the current-generation record.
- `_Entry._bind` uses them for scope pins (§10).
- Owner `status` verifies and reports, using §9.4 reads for scope observation.
- `authorize` and `activate` require the v2 record, the join and §8 before any enrollment effect, in the order §8 states.

### 9.4 Allowed reads for scope observation outside setup and open

Scope observation by `status`, enrollment, the teardown checker, the entry and the supervisor may use only:
- `openat` with `O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC` from a held descriptor for directories;
- `openat` with `O_RDONLY | O_NOFOLLOW | O_NONBLOCK | O_CLOEXEC` from a held parent descriptor for regular files, after a no-follow `fstatat` shows a regular file: in the §7.2 walk, the bounded verified file reads below and the §11.2a leaf check;
- pinned enumeration: directory entries read from a held directory descriptor, never by path;
- bounded verified file reads: a no-follow open from a held parent descriptor, a type, owner, mode and link-count check on the opened descriptor, and a read capped at a fixed size (the public storage record, the readiness marker, `pg_hba.conf` in §11.2);
- `fstat` and `fstatat` without following links;
- `FS_IOC_FSGETXATTR`;
- `FS_IOC_GETVERSION` for the inode generation (`gateb_host.directory_object_witness`, lines 623–634);
- the descriptor mount ID from `fdinfo` and the existing `mountinfo` topology check;
- `EXT4_IOC_GETFSUUID` as used today;
- `fstatvfs` on a held scope descriptor for the project view, and on the held mount-root descriptor for the physical view;
- unprivileged `Q_XGETQSTATV` for active accounting and enforcement.

Scope observation makes no `Q_GETQUOTA` or `Q_SETQUOTA` call, no tag or limit change, no write in a scope and no `tempfile` call. Privileged limit reads stay at setup and open (D-B0d-3 option (i)).

This list governs scope observation only. It does not restrict `status`'s existing owner-history reconciliation (`upms-luks.sh` 579–581 and 691–722), which owner-tool r4 §4 carries with its own authority. That reconciliation may complete an interrupted scratch S5 publication. It publishes no storage record, `boot-settled` or marker, so it confers nothing (I-5). The scratch roll-forward at S4–S7 stays with authorized `setup` and `open` (§6.2).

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
- Launch gains one closed set of permitted descendant identities, fixed by §4.1. A pin is required only for an operation that uses the target, and only once the target exists. Children are made on demand, so an operation that creates a child uses its scope pin as the parent.

| Identity | Kind | Pin required |
|---|---|---|
| (role, scope) for each §4.1 scope | directory | Always, on the readiness-bound path. |
| (`scratch:verify`, `scope-anchor`, `anchor-data`) | directory | For anchor operations, after the helper creates it. |
| (`scratch:verify`, `scope-verifier`, `<stem>.verify`) | directory | For verifier operations, after its creator makes it. |
| (`scratch:verify`, `scope-selection`, `archive-selection`) | directory | From `prepare_selection` until release. |
| (`scratch:verify`, `scope-sockets`, each socket directory) | directory | For that cluster's postmaster and connected clients, after the helper creates it. |
| (`scratch:decompress`, `scope-spool`, `<stem>.staging`) | directory | Held (§13). |
| (`scratch:diag`, `scope-diag`, `<stem>.diag`) | regular-file destination | Never a directory pin. Its creator holds it as a file destination. Held (§13). |

  Each descendant's path equals its parent pin's path plus the fixed name. It is opened by that name from the held parent pin and must be the same object. Scopes pass §9.5. Children pass the existing B-3 child checks under their scope pin. Regular-file leaves (`postgresql.conf`, `pg_hba.conf`) are never pins. §11.2 checks them through their held parents.
- The entry opens scope pins only on the readiness-bound `_bind` path, into the same descriptor session. Paths without a marker open none, as r2 §7 states.

### 10.2 Operands

Every operand except the socket address is derived as today: `os.path.relpath` from the birth-cwd pin to a reachable pin (`gateb_b0d_launch.py` 176), plus a fixed leaf name for a file operand. The reachable set now includes the descendant pins that the operation requires. A birth cwd may be a descendant pin. The held cwd, last-use census and post-launch first-access check cover descendant pins as they cover role pins.

### 10.3 Connections

- **Child libpq clients** (`pg_dump`, connected `pg_restore`): §11.3 chain checks and the existing peer check run immediately before birth.
- **In-process libpq** (`launcher.connect`, for example the checkpoint session at `archive.py` 1240): the same chain checks and peer check run immediately before connect. After connect, `SO_PEERCRED` on the connection's socket must give the postmaster's PID and the service UID.
- **Selection streaming** (`selection-event`, `selection-tombstone`: `pg_restore -f -` reading the dump from the selection descriptor) opens no connection. It takes no socket operand.

### 10.4 Callers to rebind

This list is D4 (§2, O-12). Each of these is rebound with its witness and manifest row when implementation returns:
- `gateb_b0d_launch.py`: pin checks, descendant set, `Supervisor` admission;
- `gateb_b3_glue.py`: birth, post-birth and `observed_cwd` checks;
- `gateb_b3_workload.py`: the `PostgresEndpoint` direct-parent checks at 224–237 (the data and verification pins sit under their scope pins, not the role pin); `launch_inputs` cwd and operand rules (§11.1); the final `recheck` (414–420), which today calls `_socket()` for any `postgres` invocation and must call it for the postmaster but not for a parser probe;
- `gateb_b3_helper.py`: creation (around line 194) and `prepare_selection` (682–698);
- `gateb_b3_capacity.py`: the WAL sampler (93–127), which must open `anchor-data` through the `scope-anchor` pin and follow §5;
- `archive.py`: `validate` (1068–1075) and its consumers (§11.5);
- `gateb_recovery.py`, `gateb_entry.py`, `gateb_host.py`, `gateb_storage.py`, `upms-luks.sh` as §§8, 9 and 14 state.

## 11. B-3 placement clause

### 11.1 Birth cwd, operands and temp, per operation

The rule: every program that acts on an existing cluster directory is born in that directory's held pin, with `-D .`. PostgreSQL's only cwd change is to its data directory, which is then the birth cwd. So each relative operand resolves to the same object at birth and at every later use.

| Operations | Birth cwd (held pin) | Operands | Later cwd | `TMPDIR` |
|---|---|---|---|---|
| `source` (postmaster) | `live` (the source data directory) | `-D .` as today; `hba_file` = relpath to `scope-sockets/source-socket/pg_hba.conf` | same object | relpath to `scope-tmp` |
| `source-config` (`postgres -C data_directory`) | `live` | parser only: `-D .`; `-C data_directory`; `config_file=postgresql.conf`; `data_directory=.`; `shared_preload_libraries=` | none: it exits before PostgreSQL's `chdir` | relpath to `scope-tmp` |
| `source-clean-*` (`pg_controldata`) | `live` | `.` | none | relpath to `scope-tmp` |
| `anchor`, `verify` postmasters | `anchor-data` / `<stem>.verify` | `-D .`; `config_file=postgresql.conf`; `data_directory=.`; `hba_file=../../scope-sockets/<dir>/pg_hba.conf` | same object | `../../scope-tmp` |
| `anchor-config`, `verify-config-*` (`postgres -C data_directory`) | the data-directory pin | parser only: `-D .`; `-C data_directory`; `config_file=postgresql.conf`; `data_directory=.`; `shared_preload_libraries=` | none: it exits before PostgreSQL's `chdir` | `../../scope-tmp` |
| `anchor-clean-*`, `verify-clean-*` (`pg_controldata`) | the data-directory pin | `.` | none | `../../scope-tmp` |
| `anchor-init`, `verify-init` | the empty data-directory pin, made by its creator | `-D .` and the existing options | held: SC-R5-INIT | `../../scope-tmp` |
| `pg_dump`, connected `pg_restore`, selection streaming | `scope-tmp` | libpq host = the absolute socket directory (§11.3), where connected | none | `.` |
| `verify-restore` | held (unchanged) | — | — | — |

**Configuration probe.** `source-config`, `anchor-config` and `verify-config-*` are parser invocations, distinct from the postmaster. It takes no `hba_file`, no `unix_socket_directories`, no socket chain and no peer check. It does not depend on a socket directory or HBA file made for a later postmaster launch. It may run before any socket directory exists. This keeps the HEAD probe route (`gateb_b3_workload.py` 365–369; `gateb_b3_helper.py` 49–52 and 239–243) apart from the postmaster route, through the final recheck too (§10.4).

**initdb.** Both initializers stay held under SC-R5-INIT. The capacity Q7 proof of every program `initdb` starts and its first file access must also show those programs keep the birth cwd. Until then they stay held. This adds no new open item.

**No cwd change elsewhere.** D4 proves from the pinned PostgreSQL 16.15 sources that `pg_dump`, `pg_restore`, `pg_controldata` and `postgres -C` make no `chdir`, and that the postmaster's only `chdir` targets its data directory. The existing post-launch cwd witness checks it: the process cwd must be the birth pin. A mismatch holds.

**Executor spill.** `temp_tablespaces` stays empty. PostgreSQL's executor spill (`base/pgsql_tmp`) stays inside the data directory, in its cluster's project, charged to line 108 or line 111. It never uses `TMPDIR`.

### 11.2 The temp sink

`scope-tmp` is the only `TMPDIR` target. The sink admits no temp writer. The sink exists so that an unexpected consumer writes into a bounded, inventoried scope, not outside the allocation. It must be empty at every inventory and last-use check. Any entry holds. Its 4 MiB and 24-inode limit stops such a write without touching another scope.

The supervisor and helper make no `tempfile` call on the attempt path. There is no write probe. D4 checks the absence of `tempfile` calls statically and by test.

### 11.2a Operand check, read-only

Before birth, the supervisor checks each relative operand, including `TMPDIR`, with §9.4 reads only:
1. **Directory steps.** Every component except a regular-file leaf is a directory step, including `..`. Walk them one at a time from the held birth-cwd descriptor with `openat` and `O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC`. A step that lands on a permitted identity whose pin is held must be the same object as that pin. For a directory operand, the last directory must be the same object as the target pin. For a file operand, it must be the same object as the leaf's held parent pin.
2. **Regular-file leaves.** In this order, before birth:
   - From the held parent pin, `fstatat` the leaf without following links. It must be a regular file with the service UID, permission bits 0600, link count 1 and the parent's device.
   - Open it from the held parent descriptor with `O_RDONLY | O_NOFOLLOW | O_NONBLOCK | O_CLOEXEC` (§9.4).
   - `fstat` the opened descriptor. Its device and inode must equal the `fstatat` result. Its `fdinfo` mount ID must equal the parent pin's.
   - For `pg_hba.conf`, also apply the existing HBA identity check (`_check_hba`, `gateb_b3_workload.py` 274–282): recorded identity, device, mode, UID, link count and exact bounded content.
   - Close the descriptor before birth.
3. **Anything else holds.** A missing leaf, a symbolic link, another file type, or a directory where a leaf is expected holds before birth.

The `.` operand is the birth cwd itself. The absolute socket operand keeps its own chain and peer checks (§§10.3, 11.3).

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

- **Q3 hold, narrowed.** On the three scratch allocations only, hold any writer that no §4.1 scope or child admits. That includes the line 112 image-restore payload publisher and any independent scratch key or log copy (line 113). It does not touch writers this text assigns, the scratch-root nonce publisher (I-1's bounded project-0 case), the §6.1 owner provisioning effects, or operations outside scratch. Lines 112–113 keep their physical budget. Before such a writer is admitted, a successor must give its scope, its actual-writer trace and its failure path.
- **Archive trace.** Capacity r6 lines 133–151 charge the sealed key part and framed log to line 117. W writes them through the selection descriptor (§11.5). Unwrapped keys and log verification stay in process (`archive.py` 735–755, 1333–1336). Restored SQL data, including wrapped-key rows, is charged to the anchor cluster's lines. This trace supports placement only.
- **Spool and diag.** Their writers stay held until B-5b binds each path, plus either a narrower per-worker budget in code or a serialization proof covering registrations, replacements, temporary output, children's output and residue. A common supervisor process is not such a proof.
- **Line 115, closed.** No residue co-residence credit is granted in any scope. Any entry left in `scope-verifier` by an earlier attempt makes the next verifier admission fail its fit check and hold. Line 115 stays in the physical proof with no writer. A future co-residence route needs a bound legal survivor, positive immutability of the old tree and an exact fresh admission. That is new design, not part of this decision.

## 14. Inventory and conflicts

r2 §9 is carried verbatim: inventory at every mount root and scope root, `Copy.scope`, unchanged basename validation, the two-way conflict rule and table-driven reconstruction.

The restricted observers follow I-4. Where their inventory needs a scope root that they cannot read without a scope pin, the operation that needs it holds (O-3).

## 15. Faults during an attempt

r2 §11 is carried: unproved preflight, a verified mismatch at a §B5 boundary, an admitted writer at its hard limit, and an injected `ENOSPC` with capacity proved are distinct. One addition: an anchor or verifier quota hit is attributed by §5. An unattributed hit is a qualification failure of the cluster's lines together. No owner mutation happens inside an attempt. This adds no incident type.

## 16. Migration

r2 §12 is carried, with two changes:
- An absent v2 record makes the quota-backed path unproved (§9.3). A v1 record is refused.
- Same-boot generations without durable private rows hold under §6.2. D-OT-2 applies: no retrofit and no retagging.

No host observation was made. The statement that no installed generation exists rests on the recorded installed-route hold.

## 17. Acceptance obligations

Every negative starts from a passing control and changes one condition. It asserts the exact refusal, the earliest blocked effect, the surviving records and the fence. Each guard has a reachable single-edit mutant that a test kills. Redundant checks get separate controls. Equivalent mutants are explained. Fixture ioctl and quota doubles prove control flow only. They cannot qualify kernel behaviour or crash durability.

**Controls.** Each is a separate valid state. One state cannot drive every path.
- **C1, first setup.** A never-installed, never-enrolled `setup` from an empty store. No storage file.
- **C2, installed fixture boot.** An installed, never-enrolled host after a fixture reboot (`tests/test_gateb_owner.py` 409–419), then `open`. The earlier-boot storage file is retained.
- **C3, active enrollment, mounted.** An enrolled host whose `open` has made every allocation `current`, with the marker absent. The mounted restricted observers need this state (`gateb_entry.py` 345–361).
- **C4, disposable teardown.** A never-enrolled setup host, then `teardown`.
- **C5, active enrollment, verified unmapped.** An enrolled host with every scratch mapping verified absent and an owner disposition row, for the unmapped disposition branch (`gateb_entry.py` 680–682).
- **C6, active enrollment, ready.** An enrolled host with readiness `current` and an exact current-boot v2 record, all writers stopped.

Each control has one actual-entry negative for each invariant that applies to it, and one outside-scratch control that still passes.

| # | Controls | Required evidence |
|---|---|---|
| A1 | C1, C2 | Cuts before and after each effect, for each scratch role: `mkdir`, `fchown`, tag, limit write, each readback, each S3 sync, S4 write, rename and parent sync, S5, the S6 file and parent sync, both sides of the `boot-settled` manifest rename while its journal survives, the marker write and rename, S7. Keep the W04i rollback assertions (`tests/test_gateb_owner.py` 1728–1739) and the W04j marker assertions (1855–1872). After the first scratch S5, the other roles continue and no storage read or S6 occurs (I-2). Key each assertion to the actual journal and marker outcome, and assert two things separately: the exact journal recovery, forward or rollback, with the durable owner state; and the marker verdict, `current` only where published marker bytes survive and verify, `absent` otherwise. Run `status` after each cut. It starts no S6, `boot-settled` or S7. Its lawful `load` recovery writes (S5 completion, `boot-settled` rollback or forward completion) are kept and asserted. Then assert the next authorized result per §6.2. |
| A2 | C1, C2 | I-5. At every S5 cut (successor state durable, manifest not replaced), `load` completes the journal forward exactly. Assert that recovery and the marker verdict (`absent`) separately. `status` starts no S6, `boot-settled` or S7. The malformed-journal negatives run at each cut: missing serial document; mismatched serial document; history missing beneath a serial; wrong operation; wrong successor projection; a manifest equal to neither projection. Each holds before any write. |
| A3 | C1 (`setup`), C2 (`open`) | I-2. From the passing control, independent predicate negatives at each edge: an extra mount-root name; a scope identity mismatch; accounting off; enforcement off; a wrong hard block limit; a wrong hard inode limit; a nonzero soft limit; a usage difference. Before S6 each writes no readiness publication. Before S7 each writes no marker and leaves the committed prefix, which then holds readiness resumption. A v2 mismatch before S7 does the same. After the `boot-settled` commit with the marker absent, same-boot `setup` (C1) and `open` (C2) hold `readiness is unavailable` and write no marker (as `tests/test_gateb_owner.py` 1855–1866). |
| A4 | C1, C2 | I-3. C1 has no file. C2 keeps the earlier-boot record through S5. A C2 variant uses three distinct boot IDs: the record's boot, an intervening boot that stopped before S6, and the current boot. W's fixture `reboot()` reuses one next ID (`tests/test_gateb_owner.py` 409–419), so the fixture sets each ID. Neither authorizes any consumer. Only a lawful S6 replaces the old bytes. A record without proved provenance, an unreadable or non-canonical file, and current-boot bytes that differ, each hold. |
| A5 | C1, C3, C6 | I-1. Positive owner provisioning in C1. Before readiness: legacy `admit_direct` through `cli.init` with a scratch target, and separately with a scratch target it would create, refuses before its first effect (C1); an unresolved possible scratch target holds; on markerless C3, default enrolled entry refuses as at W (`gateb_entry.py` 234–238, 345–349), and the refusal is asserted for `ordinary` and `action(PREPARE)` on a scratch target; the B-3 caller holds before birth (C3). With the marker absent, no readiness-dependent callee is entered. In C6: the nonce publisher writes only its two names at the mount root under its checks; an admitted scratch writer passes; an unplaced writer refuses. Outside-scratch controls: `cli.init` on non-scratch targets passes as at W (C1); the enrolled positive for ordinary admission outside scratch uses C6. |
| A6 | C3, C5 | I-4. Both restricted observers through their real entry points (`reconcile_policy`, `reconcile(project=True)`), mounted (C3) and verified unmapped (C5), and the supervisor-first instance-only route: only their existing effects occur; no scope pin opens; an operation needing copy evidence it cannot obtain holds; a later `ordinary` or `action` on the same entry refuses, and a default-bound entry cannot be reused for a restricted operation. |
| A7 | C2, C3 | §6.3 exits. Earlier-boot verified absence accounts `restart`, observed before any successor reservation advances the serial. Earlier-boot present, and separately ambiguous, holds. Same-boot verified absence after S5 holds, then accounts `restart` after a fixture reboot. A durable interrupted close is classified first. |
| A8 | C4 | Teardown. The §8 checker positive and negatives through the real call path. Its existing close and delete effects run under their existing gates. A markerless settled prefix does not block an otherwise eligible teardown. No writer is admitted. Outside-scratch control. |
| A9 | C1–C3 | I-4 owner effects. Policy incident and taint persistence, `project-policy`, `disposition` and `restore` keep their existing gates and admit no writer. |
| A10 | C6 | I-6. Owner adoption attempts after durable readiness. Positive: stopped writers and fully attributed charges. Persistent residue: a surviving socket, FIFO, device or symbolic link holds owner adoption without being opened; an unattributed charge holds; each stays held after a drain, until a lawful exit. Unproved stop, two separate cases: contention with a live S acquisition, which the owner cannot pass and may re-check after a lawful drain; and an orphan still visible to the last-use census with no live S acquisition, which holds owner adoption until drained and re-checked. In every case assert the next owner result, and that ordinary admission and the routine sidecar checks give their existing results. |

The kept rows:

| # | Area | Required evidence |
|---|---|---|
| T3a | Preflight reboot witness | The F-RB1-01 earlier-boot incident, before any scope effect. Kept as a dependency test. |
| T3b | Same-boot policy | Violation injected before each tag and each limit write. The existing refusal. |
| T4 | Record and consumers | v2 negatives: non-canonical bytes, extra or missing key, version 1 or 3, wrong cardinality, wrong unit, wrong root charge, private/public mismatch, absent record. Consumers, each through its actual call path: `load_record`, `bind_storage`, `_bind`, PREPARE, owner `status`, `authorize` and `activate` through `enroll` and `first_scope`, teardown, launch admission. A refused record blocks enrollment before `validate` and before any enrollment state, journal or manifest write. The existing policy incident route is unchanged. The `owner_policy` and `disposition_only` branches follow I-4 (A6). |
| T5 | Identity and read allowlist | r2 T5 cases. A fixture syscall trace on the actual call paths of `status`, `authorize`, `activate`, teardown, the entry and the supervisor shows scope observation uses only §9.4 reads, including pinned enumeration and bounded file reads: no `Q_GETQUOTA`, no tag or limit change, no write in a scope, no `tempfile`. `status`'s existing history reconciliation still runs where authorized. `status` takes no scratch step and writes no storage record or marker. Its only S5 effect is the existing journal recovery. |
| T6 | Fit | r2 T6 cases, plus the scope root deduction. |
| T7 | Adoption | §7.1: any entry or extra charge before readiness holds. §7.2: directories and files pass; a socket, FIFO, device or symbolic link holds without being opened; a file with two links; a usage difference; a wrong mount ID; a subdirectory with the flag cleared; a file with another ID. `status`'s scope observation reports and changes nothing. |
| T8 | Inventory and owner checker | r2 T8 cases. §8, through the actual teardown and `enroll` call paths: a disposable positive; a populated scope refuses before any teardown effect; nonce; missing scope; extra name; a prefix without rows; root-only usage exceeded by one block and by one inode; a project view that cannot discriminate holds; no `Q_GETQUOTA` call. |
| T9 | Conflicts | r2 T9 cases. |
| T10 | Option (a) and archive join | r2 T10 cases. `archive.validate` refuses any other workdir. `prepare_selection` refuses a same-name directory under the mount root or another scope. Part rereads, streaming and restore feed use the verified descriptor; a different descriptor refuses. |
| T11 | Launch | For each §11.1 row: actual argv, env, birth cwd and post-launch cwd. `TMPDIR` and every relative operand resolve to the target from the birth cwd and from the post-launch cwd. No temp fallback: with `scope-tmp` full or replaced, nothing is written outside it and the operation holds. Reachable controls, each passing before its negatives: **file** (valid `postgresql.conf` and `pg_hba.conf` leaves pass; a symbolic-link leaf, a replaced leaf, wrong mode, two links, wrong HBA content, a directory at the leaf name each refuse before birth); **directory** (a valid walk with `..` passes; a symbolic-link component, a replaced scope or child, a walk landing on another object each refuse); **probe** (each of `source-config`, `anchor-config` and `verify-config-*` passes, through `launch_inputs` and the final `recheck`, with no socket directory and no HBA file present, and takes no socket or HBA operand; the postmaster without its socket directory refuses). An operation that creates a child passes with only its scope pin. Descendant pins come from role pins. Endpoint parent checks use scope pins. In-process connections run the chain and peer checks. |
| T12 | Socket length | On the generated server operand and the client host, for each route: the full socket name at 107 encoded bytes passes; 108 refuses before birth or connect. The lock name is checked. |
| T13 | Closed residue | An entry left in `scope-verifier` holds the next verifier admission. A fresh empty scope passes. |
| T14 | Fault classes | The §15 cases, each with its own record, the fence kept, and positive drain and stopped state wherever an admitted failure requires them. |
| T15 | Kernel-backed (separately authorized) | Real socket birth, then the adoption hold; block and inode exhaustion per scope; same-project publication; `EXDEV` across mismatched inheriting parents; other scopes progressing; physical mount-root view against scope views; S3 and S4 crash durability; the §12 bound. For §5: the successor sampler witness on the full WAL charge basis (directories, `archive_status` and `summaries` entries, temporaries, still-charged unlinked WAL inodes); the transient-peak observer on the same basis; the admitted-phase ceiling, with the crossing sample failing; a passing sampled ordinary shutdown whose stop-tail sample is above 288 MiB or 384 inodes but within 384 MiB and 512 inodes; a failing stop above the full sub-budget, with the fence, drain and stopped-state evidence; an interrupted restore: an unrelated hold starts the stop tail, then the end-of-restore boundary sample during drain reads above 288 MiB or 384 inodes but within 384 MiB and 512 inodes, and the outcome keeps the original fence and failure attribution with no added WAL failure (no `b3_anchor_wal_peak_exceeded`). For the verifier successor: a term above its own bound with the total inside the envelope fails; a charge above the envelope fails; the initializer's pre-postmaster peak and surviving pool files are counted once. Measure real project and physical observations and cross-scope isolation. |

## 18. Owner decisions

**Q1 · Decided: (a), one cap.** The owner's record directs it. Ratification adopts the §5 erratum text. Option (b) is not pursued.

**Q2 · Closed in this decision.** No residue co-residence path (§13). It is not an open question.

**Q3 · Unplaced scratch writers.** Hold, on scratch only, every writer that no §4.1 scope or child admits, including line 112–113 writers (§13). The scratch-root nonce publisher is not such a writer. It stays the one bounded runtime project-0 case, under its existing readiness, intent and pin checks (I-1).
*Recommend yes.* The ratified text has no such writer active.

**Q4 · Split line 114.** `scope-sockets` 60 MiB / 1,000 inodes and `scope-tmp` 4 MiB / 24 inodes. The sink admits no temp writer.
*Recommend yes.* §11 fixes the cwd at each use and gives a lawful operand check. §12 names and bounds every producer. The split keeps line 114's total. T15 verifies the actual charges and failure residue.

**Consequences to accept with ratification.**
- A surviving socket or other unattributed special inode holds owner adoption of a ready scratch generation until a lawful exit (I-6). A live writer or an unproved stop holds it only until a lawful drain and a fresh check.
- **Reach of the adoption hold.** It is on owner adoption only: the owner's reliance on adopted readiness. Ordinary admission and the routine sidecar checks stay under their existing gates. A hold on all later scratch admission would need a fail-closed result visible across acquisitions, and review of its authority under 0.42 §B7.2. r12 does not propose it.
- A present current-boot generation that lacks verified durable S4 rows holds until a lawful exit. A durable interrupted close is classified first. An interrupted opening with verified current-boot mapping absence accounts `abandoned-open`. `restart` is accounted at a later boot only on verified absence. The existing `load` recovery completes an interrupted S5 journal. The generation may then be public `current` without readiness. That confers nothing (I-5). It reaches readiness only through the replay check, or it holds. If its mapping vanishes in the same boot, it holds until a real reboot and then accounts `restart`. `abandoned-open` does not apply to it (§6.3).
- Before enrollment, a legacy direct operation on a scratch target refuses (I-1).
- A same-boot `boot-settled` prefix with the marker missing holds readiness resumption until a real reboot, as at W. Same-boot resumption there would need a separate owner decision. An independently eligible never-enrolled teardown is unaffected (0.42 §B7.5; `upms-luks.sh` 966–968, 2059–2094).
- An earlier-boot v2 record may stay on disk until a lawful S6 replaces it. It confers no scope evidence and never authorizes anything (I-3).
- These are fail-closed by design.

## 19. Change map

r12 changes only what this map lists. The r11 and earlier maps stand for everything else.

| Finding | Disposition | Where |
|---|---|---|
| F-SCR11-01 · reach of a failed adoption | The smallest repair. A failed verdict holds owner adoption only, meaning the owner's reliance on adopted readiness. Ordinary admission and the routine sidecar checks keep their existing gates. A live writer or an unproved stop can be checked again after a lawful drain. A stopped generation with persistent unsupported residue keeps the hold until a lawful exit. Lifecycle effects keep their gates, and close keeps priority. Representation and wiring are D4. A broader hold is named and not proposed. | §§6.2 (S7 row), 6.4 (I-6), 7.2, 18 |
| F-SCR11-02 · status and journal witnesses | A1 and A2 key assertions to the actual journal and marker outcome. A1 runs both sides of the settled manifest rename while the journal survives. Recovery (forward or rollback) and the marker verdict are asserted separately. `status` starts no S6, `boot-settled` or S7, and its lawful recovery writes are kept. | §17 A1, A2 |
| F-SCR11-03 · fixture controls | A4 uses three distinct boot IDs. New C6 is a valid ready state. A5 asserts the markerless C3 refusal and uses C6 for its enrolled positives. A10 runs on C6 and separates live S-acquisition contention from an orphan seen by the last-use census. A6 stays on C3 and C5. | §17 |
| F-SCR11-04 · nonce wording and I-3 mechanics | The predicate says nonce publication cannot precede readiness, with the same exact root inventory. I-3 requires one stable classification of the existing file under O, with no scope evidence derived from it. The read mechanics are D4. | §§6.2, 6.4 (I-3), 9.3 |

## 20. Holds, non-goals and reopen triggers

**Held by name in this text:**
- `anchor-init` and `verify-init` (SC-R5-INIT);
- `verify-restore`;
- line 112–113 scratch writers, scratch control and registration writers;
- spool and diag writers;
- line 115 co-residence;
- any view that cannot discriminate;
- readiness resumption at a same-boot markerless settled prefix;
- installed `setup` and `open` until the F-RB1-01 repair's independent binding and the installed authority bind.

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

- **Findings.** None beyond Sol's. No agents were launched. I used only file reads, hashing and read-only Git.
- **Realized results.** None produced, run or reviewed. No gate evidence was prepared.
- **Variants.** One revision, following r11, limited to the four findings. For F-SCR11-01, two reaches were considered on paper, from Sol's repair text: hold owner adoption only, or hold all later scratch admission. The integrator directed the first, the smallest repair. The second is named in §18 and not proposed. No data selected either.

Realized-record statement: none material, because this text places operational scratch trees and sets their limits. No product inspectability surface.
