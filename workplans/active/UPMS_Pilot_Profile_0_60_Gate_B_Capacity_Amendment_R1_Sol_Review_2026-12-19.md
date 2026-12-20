# Gate B capacity amendment r1 cross-family review

**Verdict: NO-PASS.** Governing protocol SSDP 7.2.1. Reviewer: Codex (OpenAI, GPT-6.2 Sol per the brief). Claude authored r1. The reviewer family previously authored the B-3 r3 comparator. The verdict covers this capacity draft and its interfaces. Option A remains a reasonable scope for testing.

## Serious challenges

### F-CAP-01 · Blocker · The payload boundary is impossible with the bound sealer

**Location:** r1 §§4, 6.1 and 6.5. Source no-spill decision point 3. At e13f8ff, `upgrade_capture.py:304–311` and `upgrade_image.py:31, 90–93, 113`.

**Failure:** A capture emits one manifest descriptor per payload. Each descriptor contains a 64-byte hex digest. At 100,000 payloads, the digests alone take 6,400,000 bytes. The entire manifest is capped at 4,194,304 bytes. The sealer will return `image_capacity` even with ample blocks and inodes. It can already have written a partial image. The actual ceiling is below 65,536 payloads because names, sizes, the binding and other components also take space. This is a static lower bound on encoded size.

**Repair:** Bind an upper bound for the full encoded manifest over the admitted population. Include the cut binding, all component descriptors, and the largest allowed metadata and sizes. Lower P_max to a proven value and exercise a real capture at that boundary. A sealer or format change belongs to its owner and requires a new binding and review. Another volume or more memory cannot fix this limit.

### F-CAP-02 · Blocker · PREPARE and READER give different outcomes

**Location:** r1 §§6.1, 6.4 and 6.5. Q-1. Producer contracts r8 §1.1. Successor C2 B-3 and L3 rows.

**Failure:** Suppose pre-launch files fit and the source has too many payloads. Section 6.1 refuses before PREPARE and leaves service unchanged. Q-1 permits the pre-launch path and requires the full check at READER. A failing READER check leaves the PREPARED fence and ordinary admission held pending lawful Gate A ABANDON. These are different durable states. A second conflict arises if the implementation starts PostgreSQL to count relations. Even a read-only SQL session requires a postmaster that can write startup files and WAL. READER's check is due before that launch.

**Repair:** Use Q-1's pre-launch envelope at PREPARE plan and apply through INVENTORY. Bind the full byte, object, phase and remaining-demand check to READER before any allocation-using write. Name the stopped-source producer for R and bind it to the exact pinned state and exclusion. An already qualified read-only inspector or a fresh owner-bound count could supply it if its applicability is proven. Hold if there is no lawful producer. Any change to the read or write ordering needs the owning contract revised. Change W26 refusal cases to assert the correct prefix and fence at each boundary. An optional advisory sample does not replace either check.

### F-CAP-03 · Blocker · The capacity rule has no defensible upper bound or lawful evidence sequence

**Location:** r1 §§4–6.5. 0.42 §B5. Successor C2 W26 and W28. Witness table r7 W26–W29.

**Failure:** One small fixture writes a compressible image and has little restore spill. Its measured ratios satisfy §6.2. A different admitted source has the same allocated bytes and counts but a larger logical dump, a larger resident backup, or a larger in-flight index build. It can exhaust the allocation even if it passes the formula. The draft also asks B-3/B-5b to measure an interrupted corrected build and a retained original. The real stage writer and written selection belong to Gate C. OD-5 limits recovery-copy disposition. A failed pre-START verification cannot create the post-migration forensic guard. B-5b cannot grant itself a positive READER to obtain evidence that READER must already have.

**Repair:** Bind conservative phase budgets in bytes and inodes for each writer and each reachable retention state. Include fixed costs and independent inputs. Reachability and custody must justify every overlap credit. Use B-3 for the authorized fixture and pre-launch legs. Use a separately authorized, bounded fixture path for capacity characterization before the qualification claim. B-5b exercises the real capture and verification legs under the qualified guard, and L3 repeats the applicable checks on the real allocations. Keep stage and exchange observations at Gate C. If the full READER check cannot be justified while those legs are held, obtain a reviewed owner sequence or scope decision. Keep positive READER held in the meantime. A synthetic stage load can test the capacity guard without qualifying the stage writer.

### F-CAP-04 · High · No swap does not enforce a source memory budget

**Location:** r1 §6.3. 0.42 §§B3.2–B3.3. Source no-spill decision and clarifications.

**Failure:** A source can exceed 1 GiB without any kill when the host has free RAM. Under global or ancestor-cgroup pressure, an unrelated service or the supervisor can die first. A backend can also fail allocation or be killed while other children survive. A stopped supervisor alone gives no drain or publication proof.

**Repair:** Separate the no-swap key policy, the no-spill code obligation, and memory qualification. State whether 1 GiB is a qualification target or an enforceable cap and which processes and memory charges it covers. If a cap is required, bind and qualify the memory controller on the exact launch lineage. Preserve the ratified placement and drain rules. Keep the supervisor outside the workload kill domain and budget its own peak and ancestor headroom. Capture OOM and child exit evidence. Verify the held fence, actual drain, retained inventory and restart behavior before retry. A role or topology change goes to the mechanism owner. [Linux cgroup v2 memory controller](https://docs.kernel.org/admin-guide/cgroup-v2.html)

## Other findings

### F-CAP-05 · High · The four counters are underspecified

**Location:** r1 §§2, 4, 6.1 and 6.5.

**Failure:** `relfilenode <> 0` misses mapped system catalogs. A query in one database does not enumerate the cluster. A payload publication can occupy two inodes for a single logical unit. A sparse file costs little on the source and can expand if a writer materializes it. On an allocation metered in fragments, an exact one-byte excess may be unrepresentable.

**Repair:** Define the counted namespace and pin it under the writer fence. Sum allocated charges using `st_blocks × 512` once per distinct local inode. Include directories and recognized links. Refuse unsupported sparse files, cross-role aliases, external paths and ambiguous or unstable entries, or bind expanded lengths and charge them. Use filesystem-wide counters for actual use and headroom, including deleted files still open. State which databases and shared catalogs R covers. Count storage-bearing relation OIDs, including mapped catalogs, indexes, TOAST, sequences and materialized views when in scope. Count shared relations once. Exclude non-storage objects by a stated rule. If R is intended to bound SQL planning or catalog serialization, cover relevant non-storage metadata independently. Define P as distinct committed units matched to the frozen authoritative cut. Charge staging files, publish temporaries and shard directories to bytes and inodes. Refuse unknown entries and unresolved publications. Exercise the first representable allocation unit over the byte cap at the real reader. [PostgreSQL pg_class](https://www.postgresql.org/docs/16/catalog-pg-class.html) · [PostgreSQL file layout](https://www.postgresql.org/docs/16/storage-file-layout.html)

### F-CAP-06 · High · Headroom and peaks are incomplete

**Location:** r1 §§4, 5, 6.2, 6.4 and 9. 0.42 §B5.2–5.5. Producer contracts r8 §1.1.

**Failure:** A boundary sample after a sync and rename misses the peak where the predecessor and temporary both existed. The external ledger can run out of space at that same append even while all four Gate B filesystems have ample space. r1 defines only m_I, uses m_x for every allocation, and gives diagnostics no budget.

**Repair:** Use bytes and inodes for instance, verification, decompression, diagnostics and the separate ledger parent. Sample totals at provisioning and current unprivileged headroom on held pins at the relevant check. Use `f_bavail × f_frsize` and `f_favail` for available capacity. Verify preallocation, exclusivity, geometry and reserved blocks on the actual generations. The tool sets `-m 0` and leaves inode geometry to the host's formatter configuration. Treat 7.8 GiB and the inode counts as estimates. Specify and measure transient high water and failure residue. Include the external ledger's current prefix, growth of the visible predecessor, full replacement, namespace cost and fresh inode. Extend the reserve through the remaining lawful records, including applicable recovery appends. Avoid counting the same ledger or ext4 overhead twice. State where the extra 64 MiB and 1,024 inodes apply and who can consume them. [e2fsprogs formatter configuration](https://github.com/tytso/e2fsprogs/blob/master/misc/mke2fs.conf.5.in)

### F-CAP-07 · Medium · The source memory settings and evidence need one owner-bound binding

**Location:** r1 §§6.3 and 8. B-3 glue amendment r3 rule 5.

**Failure:** The draft would bind 64 MiB with multiplier 2 and only disable parallel gather. The B-3 packet uses 4 MiB with multiplier 1 and pins three parallel settings. A launch can use different effective settings from what the capacity evidence assumed. At 64/2, eight active hash operations have a combined nominal threshold of 1 GiB before shared buffers or any other memory.

**Repair:** Keep 4 MiB and 1 as the better supported fixture starting point. Bind the effective server and client settings, forbid catalog overrides as required by the owner, and reconcile all parallel settings with the packet. Measure the actual concurrent workload at the lawful object boundary. Include the source server and clients in the declared charge scope, or budget the clients separately. Account for shared buffers, backend and catalog memory, page cache where charged, and supervisor buffers for whole log, payload, manifest and key reads. Raise a bound setting only with evidence that it is needed for no-spill completion and fits the same measured budget. [PostgreSQL resource settings](https://www.postgresql.org/docs/16/runtime-config-resource.html)

## Answers to questions 1–6

### 1. What occupies instance?

Use O for the old allocation's footprint at the observed cut, S for the corrected stage or selected replacement, I for the sealed image, W for the actual working copy, G for the forensic guard, A for a resident ordinary archive, and C for custody and publisher costs. Each term needs both bytes and inodes.

| Reachable cut | What can occupy instance | What sets the size |
|---|---|---|
| Capture or interrupted seal | O + partial or I + any authorized W + A + C | O starts at L. Startup, control files, checkpoints and WAL can change it. The shown sealer publishes by hard link. During the dual-name cut, charge one data inode and the extra namespace entry. A partial before link can hold almost an entire image. |
| Verification failure before START | O + I + any retained W + A + C | The failed restore can leave verification and decompression residue on their own allocations. This cut has no failed-migration forensic guard or corrected stage. |
| After START, forward or failed in-place migration | O + held image artifacts + A + C | The original is the written target here. Its own WAL, rewrites, indexes and temporary files can grow. A stopped failed target can exceed its admission size L. |
| Corrected build, including an interrupted build | O + held image artifacts + G + partial or full S + A + C | On the corrected path the guard covers the failed source and is sealed before exchange. It is a separate forensic envelope, with a different cut and independent size. It can coexist with the stage. Include any guard publication transient, authenticated log copies, stage WAL, sort and index-build files, old and new relation files during rewrites, reconstructed payloads and keys, and pending credentials. |
| Exchange, then held before disposition | retained O + now-live S + held image artifacts + G + A + C | Exchange moves existing directories. It creates no third cluster. The corrected branch still holds the guard. Keep recovery artifacts charged until lawful disposition is positively established. |

0.11 §M7 supplies the historical distinction between the failed-source guard and the ordinary archive. The later 0.15 M3/M4/M7 path adds the separate attempt image and uses it for the corrected build. 0.42 §§B1, B3.5, B5.3 and B6.3 govern the Gate B roles and holds. r8 and R13 name W as a possible custody artifact. The inspected image reader operates directly on the sealed file. No producer or size proof here establishes W = I in every state. Charge an independent W when the qualified writer can produce it. Refuse unrecognized variants or residue rather than giving retry free space. Do not charge A twice when it already lies inside O. Charge a resident archive elsewhere on instance at its actual bound, including any lawful working form. A is an independent artifact and need not be the same size as I.

Section 5's own assumptions allow 5.2L before guard and custody. The inspected sealer wraps the component stream with encryption and framing. It adds no outer compression. The data dump can be compressed by the dump tool on the legacy path. The B-3 packet can use an uncompressed custom dump. The logical stream also contains payload bytes, the log, keys and variable manifest. Its size need not track source allocated blocks. G has no demonstrated fixed ratio either. Under a small capture with no W or resident archive, 5L can overestimate. For the worst corrected state, it can underestimate. The direction and magnitude for a particular instance require writer bounds. Stage and source growth have no proven 20% cap. Include object-store copies explicitly: publication writes a second file before removing the staged one. The publish temporary and final may be two names for one inode. On a serial restore, budget the extra largest staged object plus residue. If concurrency is admitted, budget all simultaneous copies. [PostgreSQL pg_dump](https://www.postgresql.org/docs/16/app-pgdump.html)

### 2. What occupies verification, decompression and diagnostics?

Verification holds an initialized cluster with restored heap, indexes, TOAST and catalogs, plus its payload and key stores. It also has WAL, spill, transient files, namespace use, launch files and any failure residue. Count any prerequisite anchor that really occupies the allocation. Pin and budget its own placement if elsewhere. A usable estimate has fixed initialization and WAL terms plus restored and transient terms. `max_wal_size` is a checkpoint target and a soft limit. A load can exceed it. The expression k_V ≈ 1 plus 1 GiB also mixes units. [PostgreSQL WAL configuration](https://www.postgresql.org/docs/16/wal-configuration.html)

Decompression scratch holds the protected plaintext spool used by the inspected verifier. It reads from that spool while writing the verification cluster, so both peaks can overlap in time on their respective allocations. Budget the full decoded representation and any additional intermediate the actual producer materializes. Add staging directories and failure residue. The inspected `open_verified` already accepts a maximum-byte ceiling for its plaintext output. Bind and qualify that ceiling at the actual role, with fragment rounding and inode demand. The stream can be larger than L. Streaming variants need their own producer evidence. For diagnostics, bind the maximum retained files and bytes, or prove zero new writes on each applicable path.

### 3. Do the four limits satisfy §B5.3?

The shape is right. Separate byte, inode, relation and payload ceilings can meet the independent admission requirement. The definitions, producers and witness inputs in r1 are insufficient. F-CAP-01 also makes the proposed P_max boundary unrealizable with the current sealer. As a fixture starting point, 1 GiB and 150,000 inodes are plausible. There is no qualification here for any of the four numbers. State the admissible maximal combinations for the exact schema and copy rules. If positive R_max is unreachable for that fixed schema, justify and bind the actual admissible ceiling. Exercise the smallest representable excess for each resource with the other checks satisfied or independently controlled. A relation is not a filesystem file. Its forks and segments contribute separately to filesystem demand.

### 4. Does the measurement and lowering rule work?

Use W26 measurements as checks on an explicit budget. A phase budget should add fixed costs, all newly allocated charges, and growth of already visible objects. Scale only terms with a justified dependence on the bound. A term may depend on L, N, R, P, the logical stream cap, the copy count, or an independent archive or WAL bound. At run time compare only the remaining incremental peak and reserve against current availability. Credit a resident footprint once after verifying it. Capture peaks during writes and before cleanup, including after an interrupted publisher. Fragment-aligned and metadata-heavy cases, large incompressible data, WAL and temp-heavy writers, and retention cuts need separate coverage where they do not coincide in one lawful fixture. A phase boundary is useful for reconciliation and can miss the peak.

A lowered limit is a new owner-reviewed profile proposal. Re-derive the budget and rerun the affected positive and negative witnesses on the exact revised envelope. Changing one limit cannot fix an independent fixed cost or a different allocation. Keep three outcomes distinct: a preflight refusal, an admitted writer exceeding the bound (qualification failure), and an injected write fault with capacity available. Preserve the fence and unrelated copies in the applicable failure paths. The full READER gate and W26 placements are as in F-CAP-02 and F-CAP-03.

### 5. Which memory settings and failure behavior are justified?

4 MiB with multiplier 1 has a nominal 4 MiB hash threshold. 64 MiB with multiplier 2 has a 128 MiB threshold, a 32-fold increase. More memory can prevent an otherwise necessary spill. Existing B-3 fixtures give only small-input support for 4/1. No evidence here establishes 64/2 as necessary or either pair as sufficient at a lawful maximum. Test the real queries, plans, simultaneous source sessions and largest metadata cases before choosing a final pair. Keep `temp_file_limit=0`, empty `temp_tablespaces`, exact client bindings and the catalog refusal. The PostgreSQL limit applies to executor files and has scope exceptions such as explicit temporary tables. The code obligation still matters. A zero-byte name during a forced spill refusal is allowed by the owner decision. Under-bound full capture must complete. An over-budget run, allocation error and OOM kill require explicit interpretation at the correct gate. [PostgreSQL resource settings](https://www.postgresql.org/docs/16/runtime-config-resource.html)

If 1 GiB becomes a hard cap, qualify `memory.max` under the admitted kernel and delegation. `memory.high` throttles and reclaims. `memory.oom.group` can contain a local group kill, subject to protected-task exceptions. Ancestor and global limits can still have wider effects. Read `memory.events` and a kernel-supported peak observation tied to the workload. A failure must refuse without licensing cleanup, publication or ordinary service. OD-2's no-swap and other secret-lifetime conditions remain required, including owner qualification before L0. [Linux cgroup v2 memory controller](https://docs.kernel.org/admin-guide/cgroup-v2.html)

### 6. What conflicts with authority?

F-CAP-01 breaks the owner's full-bound capture obligation. F-CAP-02 conflicts with Q-1's actual split and hold. F-CAP-03 conflicts with the assigned Gate C witness scope and gives no basis for 0.42 §B5's measured failure-state envelope. r1 §2 also treats corrected exchange as the general Gate B migration. The admitted path includes pre-write capture and verification and can later enter an in-place forward path. Corrected exchange, retained custody and release have separate proofs and scope. Use the exact phase language. The 64 GiB D-127 ordinary-running provision and its 12.8 GiB reserve remain separate from the proposed Gate B envelope. The owner quote recorded in r1 §7 supports a small test. It establishes no numerical limit, qualification or permission for real writer effects.

## Review disclosures

- **Material findings.** F-CAP-01 through F-CAP-07 are the material findings from read-only source inspection, SHA-256 checks, arithmetic and primary documentation. No agents were launched.
- **Realized results and null envelope.** This run produced a draft review and a static manifest-size counterexample. It ran no PostgreSQL tests, Gate B operations, mounts, live probes or capacity benchmarks. It reviewed the recorded small-fixture forced-sort and capture claims in the no-spill decision and the B-3 r3 report for applicability. It did not reproduce them or inspect their raw run outputs. They cover a forced-sort refusal and small fixture behavior. They leave the admitted-bound capture, manifest at the cap, filesystem high water, genuine READER at B-5b/L3, memory pressure, corrected build, exchange, retained copies and production custody unmeasured here. No scientific result was examined and no gate evidence was realized by this review. Materiality follows §B5, Q-1, the no-spill decisions and W26–W29.
- **Variants and lineage.** Two existing source-memory pairs were compared on paper. Claude r1 supplied 64 MiB/2. Codex B-3 r3 at e13f8ff supplied 4 MiB/1. The review favored the latter as a fixture starting point based on nominal concurrent cost and the scope of existing small-fixture evidence. It selected no final value and ran zero parameter trials. Section 7's two provisioning scopes were read as owner decision context. Option A is the owner's small-test choice recorded by Claude. Its underlying chat was outside this review. The earlier forced-sort record describes a baseline spill and a limit-zero rerun of the same workload. The B-3 r3 report also records 35 single-edit guard variants using reused fixture data. Those are historical guard checks, not capacity or memory-setting trials. No held-out data were used here. Earlier unrecorded tuning is unknown.

## Bound inputs

The subject hash matches the brief. Authority and code below are from `R/.dev/wt16m`, branch `upms-increment-16c-merged`, at `e13f8ff7c6efb29a73b04c699816cff94dd9c335`. Bare workplan names below are in `workplans/active/`. The external links above document platform behavior. The local identities below bind the review subject, authority, proposals and inspected implementation.

| Input | SHA-256 |
|---|---|
| `R/.dev/wip/i16c/capacity/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r1_2026-12-19.md` | `6a5e5e9577cd7c8c50819c76b785262bc4842b5fc74df08e7c133cddc1ce68dd` |
| `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md` | `cb24d4f9360701151409d53a5530a97a5e45c9dbf2091485d1552255efba7fdc` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `UPMS_Gate_B_B0c_Producer_Contracts_r8_2026-12-18.md` | `b0ce99c3258d5806322e92df1b3167dc131b7e35346a72d4d717e131f955e41f` |
| `UPMS_Owner_Decision_Gate_B_PREPARE_Capacity_2026-12-18.md` | `3fe0b9733577faa0830ccaba9bc9d1ffd4d4a428707ba505678cb01f49aa4458` |
| `UPMS_Increment_16c_Gate_B_Successor_Workplan_Candidate_2_2026-12-19.md` | `4f7b7507583b70eb3586ddbeb0bf1f0294f7611749a12aea065f905181248e9c` |
| `UPMS_Owner_Ratification_Gate_B_B0d_and_Successor_C2_2026-12-19.md` | `c95aec3a870207fd03d93241c1b7e3d2316c8cc91c703ae52726c94b0e302e8b` |
| `UPMS_Gate_B_B0c_D4_Witness_Table_r7_2026-12-18.md` | `f525ff2c8a2a1cac4641d010c6523c9239e4a7f8858f17c99e14926959a6b5ae` |
| `UPMS_Gate_B_B0c_R13_Interfaces_r7_2026-12-18.md` | `ad6bdf57dbbea3072182400b730c82d97a3debdf7422293a7f70cd60189a08b5` |
| `UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_2026-12-19.md` | `029741fca703422645b8a177479afcee65a36c1f8a3a55901a8e7841134a97a1` |
| `UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_Clarifications_2026-12-19.md` | `e799c9964fcc3e658cacbc503557f3c40f61996230a1035d06ad6fdacfea81f0` |
| `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_11.md` | `d26bf6a20928cbe57640ddfdac61b8acae4aec5ff279cea57605c22520f745f3` |
| `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md` | `e73755e849c827b628f19f00ba6fed65e803897701620d0c2078d33c2560f417` |
| `ops-draft/upms-luks.sh` | `c6365c3c3d5a28fb69fcde271a55ceb832cafc29fc32a3fe0a2f61dc745c7692` |
| `UPMS_Gate_B_B3_Glue_Amendment_Draft_r3_2026-12-19.md` | `84c1ad204f8ad0ae062d9c921ecfd08c11ced802a585672ddf1c46cdd67d797a` |
| `UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r3_2026-12-19.md` | `7803deba062ce14f409f28234f18d68f90c54ecbd368ce66c0f5999c88b10a88` |
| `src/upms/gateb_b3_workload.py` | `fabc9933fb6d8d214ca8d832d564c79e9f83ffe3725ca85ddb56bfa6e7afa1da` |
| `src/upms/gateb_recovery.py` | `0720c13f5da5b47ad4b0a5ccaa549799ff5be5cfe9a96725dd0e03a45c79f1e0` |
| `src/upms/upgrade_capture.py` | `d55413018c5c59bc2f3971c2059578d4b0347dd095e0a8763bceb0140a6c2f74` |
| `src/upms/upgrade_image.py` | `7e2b95679e675ac6e8c7fd9d470f2fdfc220ab2cd9b570def1c7fad87030d826` |
| `src/upms/objectstore.py` | `4fa6c69324907ea35ff8932081375d77e71caceee4bd1d3f6f2db55f4e6b9527` |
