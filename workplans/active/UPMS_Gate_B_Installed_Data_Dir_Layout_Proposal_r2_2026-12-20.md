# UPMS Gate B: installed data-directory layout, proposal r2

**Date** 20 December 2026 · **Protocol** SSDP 7.2.1 · **Domain** D3, Gate B allocations layout, with named D4 consequences · **Author** Claude (Anthropic, Opus 5.5), design subagent of the integrating session · **Status** proposal. It is a candidate for independent review by GPT-6.2 Sol and for the owner's decision. It is not accepted. The author cannot accept it.

**What r2 is.** r2 revises r1 after Sol's review, which found NO-PASS for r1 as a ratification package. Sol upheld SC-RB1R34-1 and endorsed layout A as the direction. r2 keeps layout A. It replaces r1's loose amendments with an exact clause map, and makes several other changes:
- a persistent inventory grammar for each phase, which replaces the R13 r7 T-5 rows that the R13 r12 ratification incorporated;
- explicit pin and path classes;
- the source's diagnostic output kept on its existing bounded capture;
- an adoption boundary for each phase, and a held adoption sequence.

Everything that would need a new writer, copy transition, lock, protection boundary or budget is listed as a named open item for its owner (§13). It is not decided here. The change map against Sol's findings is §16.

W is the worktree on `upms-increment-16c-merged` at `ecbbd4f2e7b905ccc772b19fba997d964c126ca5`. R is the repository root. I made no writes in W and no Git writes.

## 1. Bound inputs

These are new or changed relative to r1. Every r1 §1 row stands as bound there, and Sol recomputed all 36. W files are at `ecbbd4f`.

| File | SHA-256 |
|---|---|
| R `.dev/wip/i16c/layout/UPMS_Gate_B_Installed_Data_Dir_Layout_Proposal_r1_2026-12-20.md` (predecessor) | `754b19429657e34ade4eb262b8fdcf72ed7318641f04753362dafaf1cfeff30c` |
| R `.dev/wip/i16c/layout/UPMS_Gate_B_Installed_Data_Dir_Layout_r1_Sol_Review_2026-12-20.md` | `8e2d7959211d6f10cbb87f9ea1293af0b0d62cb4c980a81577470de190dfd6b9` |
| W `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r7_2026-12-18.md` (lines 136, 138–152 and 154–165 incorporated by the R13 r12 ratification) | `ad6bdf57dbbea3072182400b730c82d97a3debdf7422293a7f70cd60189a08b5` |
| W `workplans/active/UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r12_2026-12-20.md` (ratified) | `0358bb4cf0e8f7ee0880969bf8159aa5c19bde0f5cab887c926f7193dd2e9733` |
| W `workplans/active/UPMS_Owner_Ratification_Gate_B_R13_Scratch_Scope_r12_2026-12-20.md` | `6bfa80dd8a43203e5cdfb2b788934d9cc1494acc495bb63a4783ab05f28881d6` |
| W `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r8_2026-12-20.md` (ratified) | `fb6338c2f97c92e9c9497b53f45c6cc049e57ff5ed1fcec2ffd4013c2702a326` |
| W `workplans/active/UPMS_Gate_B_R13_Socket_Sidecar_Amendment_Draft_r5_2026-12-20.md` (ratified) | `03a9a8ab608f5a32ddf814e6ebbef0a75fae0c6cf429f77f79820a46e0899c22` |
| W `workplans/active/UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md` (ratified) | `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661` |
| W `src/upms/gateb_first_write.py` | `9862f3d3b6470a14d588127f2eb1a0d4302bae921fbf60ceecf66901796d7cef` |
| W `src/upms/gateb_storage.py` | `37a041c211b03afe8ba225532a2682f4a4f11a1bff53dcf459f7ac288ec1b24d` |
| W `src/upms/gateb_b3_helper.py` | `9134ecd8f1aa5534e1773085846c82c9097993198f3825a65fb54839fc8b09f6` |
| W `src/upms/cli.py` | `45943d0e37dd3953c54c2d98339a873b8e1b3a0a31b20aa196ad1d3ae78c1d4e` |
| W `src/upms/upgrade_custody.py` | `856617442918d37612764e55ca1ca303d0d145c8dc4eabf2950d125d6105d148` |
| W `src/upms/restore.py` | `35193d3348644b115061861dc136a622d43aeb21b53e5d5074e570d85781dc21` |
| W `src/upms/refsize.py` | `6057ca272fa4859e235809617ec54e57521c9c356a72cc1ea304e4c60a70cb05` |
| W `tests/test_gateb_integration.py` | `b3b718d591e781c51607f652c1800c99cb91b7b859c9a6b721159250b79b2bfb` |
| W `tests/test_gateb_routing.py` | `8665f0d47376b11b8a1c68652f2dfce873f72fcb07d2dd92781e866b421e5fc9` |

Other texts cited by line, with their r1 hashes:
- 0.42 (`8c6448e9…`);
- capacity r6 (`185dffbd…`);
- owner-tool r4 (`737f8518…`);
- B-0d r8 (`2f904b80…`);
- entry matrix r4 (`ae80e738…`);
- profile 0.60 (`5d459cbb…`) and its ratification (`d2dda304…`);
- R's D4 0.77 (`508e0426…`);
- W `config.py`, `gateb_entry.py`, `gateb_project_quota.py`, `upms-luks.sh`, `gateb_recovery.py`, `gateb_b3_workload.py`, `daemon.py`, `archive.py`, `archive_ops.py`, `resources.py`, `restore_command.py`, `backup_worker.py`, `crypto.py`, `recovery_log.py` and `physical_restore.py`.

## 2. The problem, as it now stands

SC-RB1R34-1 stands; Sol upheld it as F-LAY1-01.
- At a stopped READER cut, capacity r6 counts the real PostgreSQL tree, the keys, the local log and the payloads inside the pinned `live` tree (lines 28–40). Its corrected-stage line carries the rebuilt tree into `live` at exchange (line 101).
- D4 0.77 §14.5 line 820 also stages ordinary archives "inside the instance's allocation".
- R13 r12 lines 408–410 nevertheless have the source postmaster, the configuration probe and the stopped-control probes born in `live` as PostgreSQL's data directory (PGDATA).
- W derives PGDATA as `data_dir/pg` (`config.py:72–73,137–139`), and `_require_configured_live` requires `cfg.pg_data` to be the live inode (`gateb_entry.py:612–618`).
- With the existing role names and mount topology, no admissible configured data directory satisfies all of these. B1 r5 fixed how an alias is classified. It does not make the instance protected, measurable or exchangeable.

On the fixture's alias arrangement, the key store, archive build intermediates and local log have no LUKS coverage (`crypto.py:75–121`; `archive.py:40–44`; `recovery_log.py:3–6`). r1's remanence statement was an inference: no disk remanence was measured. An independently encrypted host volume would reduce the exposure. It would still leave the state outside the pinned quota, the stopped counts and the atomic exchange.

## 3. Layout A

The configured `data_dir` is the `live` role directory. PostgreSQL's data directory is the real child `live/pg`. The instance mount root keeps exactly `lost+found`, `live`, `stage` and `custody` (`upms-luks.sh:2003–2008`). No sub-project is created for `pg`, nothing is retagged at cutover, and no new publication edge appears. This keeps the derived configuration path, whole-root publication, one protected instance filesystem, PostgreSQL's physical copy boundary and the fixed role set (Sol, "What survives a counterexample").

**Instance name sets.** The phase table in §5 uses these.

| Set | Names at a role root | Type and rule |
|---|---|---|
| `I_req` | `pg`, `keys`, `objects`, `log` | Directories, service-owned, mode 0700. `keys` holds only `kms.json` (regular file, mode 0600). `objects` follows the object store's committed and staged grammar (D4, `objectstore.py`). `log` holds only `local.log`. |
| `I_opt` | `credentials`, `tokenizer`, `archive-staging`, `pg.log` | `credentials`: only if the owner chooses Q2(a) (§10). It holds the service credential files and the D-173 pending names of the existing credential grammar. `tokenizer`: the pinned tokenizer file only (`refsize.py:40`). `archive-staging`: empty, or only sealed archive artifacts in the archive writer's final-name grammar. A work directory or a partial artifact holds. The chosen ordinary archive may be one of them and is counted once in `L/N` (capacity r6 line 102). `pg.log`: stopped content only (§7). |
| `PG` | Beneath `pg` | Exactly the PostgreSQL 16 names in R13 r7 line 160. Files: `PG_VERSION`, `pg_hba.conf`, `pg_ident.conf`, `postgresql.auto.conf`, `postgresql.conf`, `postmaster.opts`. Directories: `base`, `global`, `pg_commit_ts`, `pg_dynshmem`, `pg_logical`, `pg_multixact`, `pg_notify`, `pg_replslot`, `pg_serial`, `pg_snapshots`, `pg_stat`, `pg_stat_tmp`, `pg_subtrans`, `pg_tblspc` (empty), `pg_twophase`, `pg_wal` (a real directory), `pg_xact`. `postmaster.pid` is admitted only while a lawfully launched postmaster runs. Any other name, including `backup_label`, `tablespace_map`, `recovery.signal`, `standby.signal` and `current_logfiles`, holds at a stopped observation. |
| `F` (fences) | `upgrade-launch.json`, `upgrade-launch.json.tmp`, `.restore-source-stage`, `.restore-retired` | They hold wherever found. They are not admitted content. |

Every entry must be a regular file or a directory, service-owned, on the role's device and in the role's inheriting project. Hard links are admitted only within the scope, no file may be sparse, and there are no aliases (`gateb_project_quota.py:129–162`; capacity r6 line 38). A PostgreSQL name directly at a role root (the old shape) holds. So does a recovery-copy name at the wrong root (R13 r7 lines 156–165; `gateb_recovery.py:99–102,143–160`).

## 4. Clause map: the exact amendments

| ID | Text and lines | Now | Replacement |
|---|---|---|---|
| M1 | 0.42 §B1.1, line 119 | "`live` (the instance root), `stage` (the corrected stage)" | "`live` (the instance root: the configured data directory, holding a complete instance of the §3 shape with PostgreSQL's data directory as its real child `pg`), `stage` (the corrected stage: before a build, only its role marker and nonce state; at corrected publication, a complete instance of the same shape)". The rest of line 119 is unchanged. |
| M2 | 0.42 §B3.2, line 147 | "The source postmaster's working directory is the pinned source directory." | "The source postmaster's working directory is the held `pg` descendant pin of `live` (R13 r12 §10.1 as amended by M4)." |
| M3 | R13 r12 §11.1, lines 408–410 | The birth cwd for `source`, `source-config` and `source-clean-*` is "`live` (the source data directory)". | The birth cwd is "(`live`, `pg`), the source data directory". Operands, the later cwd and `TMPDIR` are as in the rows, recomputed by §10.2 from the deeper pin. |
| M4 | R13 r12 §10.1, lines 362–377 | A closed descendant set with scratch identities only. | Add the two persistent identities and the rules in §6.1. Bullets 1–3, the existing rows and §§10.2–10.3 and 11.2a (lines 379–387, 434–444) stay in force. |
| M5 | Capacity r6 §2, lines 34–35 (`R`, `H`) | `base/<database OID>/` and `global/` | "relative to the held (`live`, `pg`) pin at the stopped READER measurement. A Gate C observer of the stage uses (`stage`, `pg`) under Gate C's own proof." `L`, `N` and `P` (lines 32, 33, 36) stay on the entire stopped live tree, including the child's own blocks and inode. The R13 r12 §5 erratum is kept. |
| M6 | R13 r7 T-5, lines 154 (last sentence), 158 and 160, as incorporated by the R13 r12 ratification (line 31) | The `Live (nonce publisher only)` and `Stage` rows, including root-level PostgreSQL names in stage. | The phase grammar of §5. Line 159 (custody), lines 161–163 (scratch, as amended by r12) and line 165 are unchanged. |

M1–M4 and M6 change binding language. M5 fixes the path basis of an observer. All six need ratification by hash after independent review. Unchanged:
- rule 1 (`config.py`), rule 3 (symlinks hold) and rule 4 (the mount-root set);
- the B-0d r8 quota mechanism, owner-tool locks and readiness order;
- the entry matrix semantics;
- invariants I-1 to I-6 (§6.3);
- the D3 0.3 supplement.

## 5. Persistent inventory grammar by phase (replaces T-5 rows 158 and 160)

**Rule.** The phase comes from the durable records: the ledger head, authority, journal, stage marker and exchange records, read as 0.42 §B6 requires. It is never inferred from the names present. The observed names at each persistent role root must match that phase's row exactly. Names that match another phase or no phase hold. Restart applies the same rule to whatever the records show, and an ambiguous record holds. Gate B's registration, projections and exchange identity stay on the role roots. Gate C owns the publication proof and every corrected-build effect. These rows admit names; they authorize no writer.

Notation: `N` is `.upms-nonce` (with `.upms-nonce.tmp` only while its publisher runs, under its intent and pin checks). `M` is `marker` (with `.upms-b1-marker-<24 hex>.tmp` only as R13 r7 line 152 allows). Custody follows R13 r7 line 159 and the copy grammar throughout.

| Phase | Live slot root | Stage slot root | Next lawful effect this row admits |
|---|---|---|---|
| P0 · setup, never enrolled | Empty, owner-provisioned; then, after the held adoption copy (§9), `I_req` ∪ a typed subset of `I_opt`, with stopped `PG` under `pg` | Empty | FIRST (`authorize` through `check_setup_roots(first=True)`, `upms-luks.sh:1874–1877`). Disposable teardown still requires every role root empty (`:2074–2081`, unchanged). |
| P1 · PREPARE through settled `prepared` | P0 content + `N` | `M` + `N`. No `pg`, no instance names | Registration and nonce publication, and READER. Operations that need (`stage`, `pg`) hold (§6.1). |
| P2 · READER through verification (source launches) | As P1. Source writes stay beneath `pg`. No `pg.log` writer (§7) | As P1 | Capture, image and verification under existing authority. |
| P3 · Gate C corrected build (held) | As P1 | `M` + `N` + a partial or complete instance of the §3 shape. A `<stem>.stage` copy directory may be present only as R13 r7 line 149 allows. | None here. Gate C owns it. A failed build keeps its bytes charged (capacity r6 line 129) and holds publication. Disposition only by Gate C under OD-5. |
| P4 · immediately before the move | As P1 | `M` + `N` + a complete instance: all of `I_req`; a complete, cleanly stopped `PG`; every `I_opt` name the configuration requires (`credentials` if `service_dir` is inside, Q2(a)); **no** recovery-copy name | The exchange, only with this proof. If `<stem>.stage` or any other copy name is present, the exchange holds (§5.1). |
| P5 · after the observed move, before attestation | Tree B: P4 stage content (`M` + `N` of B + instance) | Tree A in the retained-original slot the authority records (0.42 §B1.3 line 121): P1 live content | Attestation only. Both stay fenced and only scratch accounting proceeds (0.42 line 121). |
| P6 · attested, before release | As P5 | As P5, under retained-original custody. The OD-5 fence holds: nothing removed (0.42 line 176). | Release under 0.42 §B6.3 (line 234). |
| P7 · after release | Tree B without `M` (the stage marker is cleared, 0.42 line 234) | Tree A kept until lawful disposal (B-0d r8 line 65) | Ordinary entry only as §8 and Q4 allow. |

### 5.1 The `*.stage` copy relation

`<stem>.stage` (R13 r7 line 149) is a copy-owner destination: a directory under the stage role root. The exchange candidate is the stage role root itself. They are distinct objects.
- If a copy name were carried into the live slot by the move, it would be a recovery-copy name at the wrong root, which holds.
- So P4 requires positive absence, under the inventory, of every copy-grammar name under the stage root, together with the copy owner's recorded disposition of `<stem>.stage`.
- How that directory is used and disposed of, and whether the corrected build uses it at all, is a copy transition. It is Gate C's to bind under OD-5 (open item OI-1).
- Until it is bound, an exchange with a present or unaccounted `<stem>.stage` holds.

## 6. Pin and path classes

### 6.1 M4 text: the persistent descendant pins

Add to the closed set at R13 r12 lines 362–377:

| Identity | Kind | Pin required |
|---|---|---|
| (`live`, `pg`) | directory | For `source`, `source-config` and `source-clean-*`. Also for the stopped-source and first-write reads (`gateb_first_write.py:59–116,150`). From pre-use through the last-use census. |
| (`stage`, `pg`) | directory | Only for operations Gate C binds, and only once the child exists. A stage holding only `M` and `N` has no `pg`: an operation that needs it holds, and registration, projection and nonce operations use the role pin alone. |

Rules for both:
- Open `pg` by that fixed name from the held role pin, with `O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC`.
- It must be the same object as the role pin's path plus `/pg`. It must be a direct child of the role pin. It must have the role pin's mount ID (`fdinfo`), the role's project ID with the inherit flag (`FS_IOC_FSGETXATTR`), and the service UID as owner.
- Hold it in the same descriptor session. The held cwd, last-use census and post-launch first-access check cover it (§10.2).
- §11.2a's walk applies from the deeper birth cwd. The first `..` step lands on the held role pin and must be that object. File leaves and exact operand identity keep their rules.
- `cfg.data_dir` must be the same object as the live role pin. `cfg.pg_data` must be the same object as (`live`, `pg`). The actual `-D .` or `.` operand of each launch or control operation is born in that child.
- **Identity stays split.** The role inode, generation, nonce, lock key and `aid-1` stay on `live` or `stage`. Allocation locks stay keyed by role (lines 362–363, unchanged). The PostgreSQL system identifier is read beneath `pg` wherever the existing phase needs one, including `Directory.object_id` (R13 r7 line 136). No allocation identity is ever derived from the child's inode.

### 6.2 Path classes

| Class | Members | Rule |
|---|---|---|
| Role pins | `live`, `stage`, `custody`, scratch mount roots | Allocation identity, locks, nonce, projections. Unchanged. |
| Descendant pins | r12 §10.1 scratch rows, plus §6.1 | Closed set. Opened only as stated. |
| File leaves (never pins) | `postgresql.conf`, `pg_hba.conf`, `PG_VERSION`, `global/pg_control` | Read through held parents (§11.2a; `gateb_first_write.py:59–80`). |
| Enrolled B-3 source endpoints | `scratch:verify/scope-sockets/source-socket` with its HBA, and `scope-tmp` | Unchanged: r12 §§10.3, 11.2 and 11.3, including the peer and mount checks and the 107-byte pathname bound. Zero source spill and empty `temp_tablespaces` (capacity r6 line 265). No general-purpose temp writer. |
| Ordinary endpoints and private runtime | `socket`, `pg_socket_dir`, the runtime and configuration directories, `owner_dir` (with `backup/`) | Outside every managed tree. On an enrolled instance, one that resolves into any allocation refuses. |
| Service credentials | `service_dir` | Q2: (a) typed `live/credentials`, or (b) an explicit path outside every allocation with its activation rule. Never a generic "reserved names" exception. |

### 6.3 Invariants

With these joins, I-1 to I-6 (R13 r12 §6.4, lines 213–228) hold unchanged:
- **I-1** still classifies every existing and prospective target before its effect.
- **I-2** and **I-3** keep the host-wide S6, settled-boot and S7 order.
- **I-4** keeps restricted readers free of scratch pins.
- **I-5** keeps S5 as journal recovery, with no readiness grant.
- **I-6** keeps scratch adoption's positive attribution and drain.
- Instance FIRST and the setup and open checks stay separate from scratch adoption. The missing-marker and unmapped-disposition branches are kept.

## 7. Source diagnostic output (r1 item 8 dropped)

- The enrolled B-3 source postmaster runs with `logging_collector=off` and `log_destination=stderr` (`gateb_b3_workload.py:370–384`). Its output stays on the existing pipe capture, which keeps a bounded 16,384-byte private tail in memory (`gateb_b3_helper.py:438–467`), and on the qualified sinks 0.42 §B3.2 binds (lines 139–149, 154–158).
- No Gate B writer appends to `data_dir/pg.log`. The source line (capacity r6 line 96 and lines 171–177) gets no diagnostic allowance.
- A `pg.log` left by ordinary service (`daemon.py:2369–2377`) is admitted at P0 only as stopped content. It must be a service-owned regular file with link count 1, typed, and counted in `L/N`. Nothing appends to it in P1–P6.
- A persistent diagnostic writer, or any widening of its scope, budget or failure path, belongs to its owner (OI-6). `scratch:diag` writers stay held (R13 r12 §13).
- The ordinary `pg_ctl -l` writer after release is part of the ordinary serving boundary (OI-2, Q4).

## 8. Capacity and disk admission

- **Budgets unchanged.** The five ceilings and the 7,624 MiB / 184,144-inode instance envelope stand, provided the §3 shape and every admitted writer fit. Capacity r6 lines 95–105, 129 and 217–234, with B-0d r8 lines 59–76, govern physical and project headroom.
- **Quota domains.** "Same quota domain" for publication inside one tree means the same inheriting project. The exchange stays on the one LUKS filesystem with two distinct A/B IDs and non-inheriting exchange and retention parents. The old tree keeps its ID and live limit. The new live keeps its stage limit through the attempt. Later changes need the ratified custody, zero-charge and kernel witnesses.
- **Whether the corrected-stage line covers the optional names** (1,536 MiB / 90,000 inodes; `credentials`, `tokenizer`, an empty `archive-staging`) is for the capacity owner (OI-2). The line names "restored data, WAL, payloads, keys, indexes".
- **D4 §16 measurement (F-LAYOUT-02).** This is a real D4 defect on the alias layout. A real child fixes only the traversal. `tree_size` sums apparent sizes (`archive.py:269–281`). `free_bytes` samples the configured directory's filesystem (`archive.py:342–348`). Startup compares free space with `allocation − size + reserve` (`resources.py:61–70`). None of these equals ext4 allocated blocks, inode use, deleted-open charges or a per-project sample. D4 must verify the three views independently.
- **Serving after release.** `INSTANCE_PROJECTS` gives the initial live tree 2,816 MiB and the stage 1,536 MiB (`gateb_storage.py:18–19`). So an exchanged live tree can hold less than the 2 GiB §16 reserve floor, and capping `allocation_bytes` at the current limit can leave no ingestion headroom. Ordinary startup and serving on a Gate B layout therefore stays held. That covers between-attempt promotion and the 64 GiB D-127 profile, until the capacity and serving owners bind it (OI-2, Q4). Do not waive §16 or raise a quota to pass a witness.

## 9. Adoption boundary and sequence

**Boundary.** P0 is the admitted adoption state of §5. The mount root stays `lost+found`, `live`, `stage`, `custody`. Disposable teardown still needs empty roots. The owner provisions the role root, mode 0700, and tags it before any identity is recorded (owner-tool r4 lines 43–55). Copied content inherits the project; nothing is retagged afterwards. The service account can initialize or copy `pg` as its own mode-0700 child: PostgreSQL does not require the parent to be empty. `upms init` cannot be used on an existing role root, because it refuses an existing directory (`cli.py:59–61`). After the copy, the owner reconciles block, inode, ownership, mount and inheritance positively. PostgreSQL's configuration files, stopped markers, override restrictions and sockets are proved separately. Unsupported retrofit or retagging holds (D-OT-2).

**Sequence (reviewed candidate, held).** r1 §4.3 is withdrawn.

| Step | Effect | Hold on |
|---|---|---|
| S0 | Stop the source instance and fence it. Its directory stays untouched and independently recoverable until S7. | Unclean stop, any fence in `F`, a sibling `.upgrade-custody` (`upgrade_custody.py:19`) or restore sibling |
| S1 | Owner `setup` (authorized, never enrolled) provisions the generation and the tagged empty role roots. | Existing owner-tool r4 refusals |
| S2 | The service account copies `pg` (verified clean stop, real `pg_wal`, empty `pg_tblspc`), `I_req` and the chosen `I_opt` into `live`. `owner_dir` and `backup/` are not copied. Transient residue is not copied: a source carrying any `F` name holds. | Hard link out of scope, sparse data, an alias, wrong owner or mode |
| S3 | Sync. Compare the `pg_control` system identifier and clean state, the key-store and local-log digests, and the payload inventory (`ObjectStore.recovery_inventory` rules) with the source. The owner reads usage back. | Any mismatch |
| S4 | Write the new configuration: `data_dir` = the live path, ordinary endpoints outside, `service_dir` as Q2 chooses. | Path class violation (§6.2) |
| S5 | Start the destination, commit its configuration revision (`upms config apply` needs a running endpoint on the new file, `daemon.py:1087–1096`; `config.py:253–282`), then stop it. | **Held: no reviewed owner route authorizes this pre-enrollment launch with the required exclusion (OI-3).** Interrupted states: the file changed but no revision committed (pending, `daemon.py:47–49`); the revision committed but not stopped. Each must be bound on both sides, and ambiguity holds. |
| S6 | Verify the clean stop again on (`live`, `pg`), then FIRST, `authorize` and `activate` under the existing gates. | Existing gates |
| S7 | Release the source copy only after the configuration and cut agree. That is an owner decision outside Gate B. | — |

Owner and application acquisitions must be sequenced so the application never starts under a conflicting exclusive lifecycle lock. No evidence shows an enrolled tree to migrate. Installed `setup` and `open` stay held.

## 10. `OWNER_DIR/backup`, service credentials and E19

- **Placement.** `OWNER_DIR/backup` and its private snapshots stay outside every managed allocation in this profile. D4 requires private, off-data-directory placement and exclusion from archives (D4 0.77 lines 121, 835; profile line 144). The stronger off-allocation placement is this layout's choice. File modes govern access and make no volume-protection promise. A credential path that resolves into a protected allocation refuses independently. An off-allocation credential path grants no launch permission.
- **E19 operand.**
  - Both production callers derive `OWNER_DIR/backup/rclone.conf` (`archive_ops.py:112–119`; `restore_command.py:307–324`). Worker `start` and `main` classify only its parent (`backup_worker.py:98–123,230–264`). The fixtures hand in a live path (`test_gateb_integration.py:1116,1130`; `test_gateb_routing.py:1021`).
  - Repair (D4): the parent passes a production-derived route subject (the configured instance and its PGDATA). The child entry verifies the same subject, joined to its invocation and transfer endpoints. A missing, unrelated or ambiguous enrolled subject holds.
  - Classify before the socketpair, the spawn and any earlier namespace or snapshot effect, including the restore-reader lock file at `restore_command.py:319`.
  - A prospective restore target may lack PGDATA. It uses the exact existing-or-prospective rule, without weakening the strict existing-PGDATA guard for path-only entries.
  - Distinct-target and unenrolled behaviour is kept. Replica stays outside the archives-only profile.
- **Classification is kept, not replaced by equality.** A protected alias, or an overlap with stage, custody or scratch, still triggers the gate. Admission as the installed live owner additionally needs the §6.1 real-child relation. Keep B1 r5's two operands, both switch states and the P4 negative. Keep the alias, wrong-mount, wrong-project, missing or non-directory child, replaced child and endpoint-mismatch negatives, with reason and no-first-effect assertions.
- **Service credentials (Q2).** `upms init` defaults `service_dir` to `data_dir/credentials` (`cli.py:77–98`). Restore stages replacements relative to it (`restore_command.py:405–407,480–502`).
  - Option (a): typed `live/credentials`, which moves with the instance at exchange.
  - Option (b): an explicit path outside every allocation, with its activation rule.
  - Either way, D-173's pending-to-active order and credential custody stay under the existing selection and release fences. Their relation to the stage at Gate C is OI-5.

## 11. Key store

- `live/keys/kms.json` is the recommended Gate B location for the admitted implementation, under LUKS and key access controls.
- Profile 0.60 line 96 describes a store wrapped under a host key, "outside the data directory". That row is marked proposed. D4 0.77 line 1067 points to it. The code has no host-wrapper layer (`config.py:126–127`; `crypto.py:75–121`).
- The archive-mode key-protection wording and the D4 reference go to the profile and D4 owners for a bound disposition before any claim of conformance to that row (OI-4).
- The online-replica choice is unchanged. So is D3 0.3's exclusion of credentials and signing or server key material from the recovery image. No erasure claim follows from this placement.

## 12. WAL and tablespaces

- `initdb -X` makes `pg_wal` a symlink even when its target is on the encrypted filesystem. The symlink holds at adoption (`gateb_project_quota.py:129–162`) and at READER (capacity r6 line 38). `upms init` passes no `-X` (`cli.py:98`).
- Requirement: a real `pg_wal` directory in the same project, and an empty, checked `pg_tblspc` (R13 r7 line 160).
- Witnesses: a WAL symlink pointing out of the instance, one pointing back into it, external tablespace residue, and a normal stopped cluster.
- An existing relocated-WAL cluster stays out until a separately lawful stopped conversion or rebuild, with a verified restart and stop (OI-7). r1's short move step is withdrawn: it had no interrupted-prefix or fallback authority.
- SC-R5-INIT stays for the anchor and verifier initializers (r12 line 420).

## 13. Named open items (not decided here)

| ID | Item | Owner |
|---|---|---|
| OI-1 | Corrected-build writer, the lifecycle of `<stem>.stage` relative to the exchange candidate (§5.1), the publication proof and retained-original disposal under OD-5 | Gate C / D3 |
| OI-2 | Whether the corrected-stage line covers the optional names. The ordinary startup and serving envelope on a Gate B layout after release: §16 reserve against the stage limit, between-attempt promotion, 64 GiB D-127, the ordinary `pg.log` writer. | Capacity and serving owners |
| OI-3 | An authorized pre-enrollment launch with the required exclusion, for the adoption configuration revision (§9 S5) | Owner tool and D4 |
| OI-4 | Archive-mode KMS wording (host key, "outside the data directory") and the D4 0.77 line 1067 reference | Profile and D4 |
| OI-5 | D-173 credential activation relative to the stage at Gate C, if Q2(a) is chosen | Gate C and D4 |
| OI-6 | Any persistent diagnostic writer for the source | Diagnostics (R13 r12 §13 holds) |
| OI-7 | The lawful conversion of a relocated-WAL cluster | Owner procedure, separate review |
| OI-8 | Correcting W's `AGENTS.md:8` to D-208 (core 6.34, D4 0.77) | Repository authority index |


## 14. D4 obligations after ratification

Rebind, each with its witness and manifest row:
- **Inventories and observers:** the owner payload, source and stage inventory (`gateb_recovery.py:21–46,235–315`, to the §5 grammar), and the capacity observers (M5).
- **Stopped source and first write:** the stopped-source and first-write producers, including replacement and reacquisition (`gateb_first_write.py`).
- **Entry and launch:** both B1 entry paths (`gateb_entry.py:217–238,290–316,612–618,717–771`), the launcher and native helper, and the adoption and ancestor pins (`upms-luks.sh:269–295,1978–2034`).
- **Configuration and credentials:** the configuration and credential consumers.
- **Fixtures and evidence:** G01, W12 and E19 rebuilt to match the architecture, on `data_dir = live` with a real `pg`; the external-alias layout retired; the I-1 to I-6 regressions; and fault cuts for adoption and exchange.

Cover:
- the role-root versus pre-PREPARE distinction;
- parser versus postmaster birth and the actual cwd;
- the socket and HBA join.

Keep the ordinary-restore launch refusal before any sibling work is created (its sibling would sit at the mount root, `restore_command.py:505–507`), with E08–E16 and E34 coverage. M1 authorizes no Gate C writer. A missing call site stays D4. A new class of writer, scope, storage authority or surviving prefix goes to its owning review.

Held as their records require:
- SC-8/W28;
- formatter and dependency qualification;
- real topology and quota evidence;
- later ID reuse;
- installed `setup` and `open`;
- the initializers and the full verifier restore;
- installed READER;
- every separate fault and reboot approval.

## 15. Owner questions

1. **Layout.** Endorse layout A with M1–M6 and the §5 grammar, the paired role/PGDATA identities, the bound diagnostic sinks and the phase adoption boundary, for ratification of the exact revised texts by hash after independent review? *Recommended: yes.*
2. **Credentials and E19.** Keep `OWNER_DIR/backup` off every allocation. Classify the configured instance and every actual target before effects, with E19's production-operand repair in D4 and no credit for the substituted fixtures. For service credentials, choose (a) typed `live/credentials` or (b) an explicit off-allocation `service_dir` with its activation rule. *Recommended: yes, and (a)*. It is the shipped default, it is under LUKS, and it moves with the instance. OI-5 is still owed.
3. **Key store.** Keep the protected `live/keys` placement, and send the wrapping and location wording to the profile and D4 owners (OI-4)? Record which profile applies (0.60 with capacity r6) and that conformance to the profile's KMS row stays unclaimed. *Recommended: yes.*
4. **Qualification-only adoption.** Choose explicitly that the Gate B instance is adopted for qualification only, while ordinary serving sizing (OI-2) and the reviewed adoption prefix (OI-3) stay open, so no ordinary serving claim rests on this layout? *Recommended: yes.*

## 16. Change map from r1

| Finding | Change in r2 |
|---|---|
| F-LAY1-01 (High) | Accepted. §2 restates it and notes that no remanence was measured. Layout A is kept. |
| F-LAY1-02 (High) | M6 and §5: the T-5 Live and Stage rows are replaced by a phase grammar. Exact root names, `PG` one level under `pg`, the pre-cluster prepared stage, the complete same-shape instance at P4, and the `*.stage` relation in §5.1. Unknown or misplaced names, partial builds, retained-original custody and the OD-5 fence are kept. The inventory is shown for each phase and on restart. Gate C owns publication. |
| F-LAY1-03 (High) | §7: no Gate B `pg.log` writer. Source output stays on the bounded pipe capture and the qualified sinks. An ordinary `pg.log` is admitted only as typed, counted, stopped content. The writer question goes to OI-6 and OI-2. |
| F-LAY1-04 (High) | §4 gives exact lines for M1–M4. §6.1 amends the closed pin set at lines 362–377 with the child relation, mount and project proof, lifetime and pre-build exception. §6.2 sets out the path classes. §6.3 checks I-1 to I-6. The first-write consumer is in §14. |
| F-LAY1-05 (Medium) | M5 reworded. §8 keeps the envelope and A/B ID semantics, adds no sub-project, states the three D4 §16 views and the serving hold. OI-2 is named. |
| F-LAY1-06 (High) | §3 and §5 give the typed name sets and allowed content by phase, including `archive-staging` with a sealed archive. Each row names the next lawful owner effect. §9 gives the boundary and a held sequence that replaces r1 §4.3, with OI-3. |
| F-LAY1-07 (Medium) | §10: a production-derived route subject in parent and child, the restore-reader lock, prospective targets, classification kept alongside the real-child equality, and the full negative list. |
| F-LAY1-08 (Medium) | §11 and OI-4. |
| F-LAY1-09 (Low) | §12: four witnesses, r1's move step withdrawn, conversion as OI-7, SC-R5-INIT kept. |
| F-LAY1-10 (Low) | OI-8. |

r1's §4.2 obligations are superseded by §14, its §4.3 by §9, and its §8 by §15.

## 17. Realized-record statement and scope

**O1.** None material. This is storage, security and deployment architecture. It produces, changes and exposes no scientific results or retained realized records. Product inspectability surfaces: none.

**Examined.**
- Sol's review in full.
- R13 r7 lines 130–170.
- R13 r12 §§2, 10, 11, 14 and its ratification record.
- 0.42 §§B1, B3.2, B3.5, B5 and B6.
- Capacity r6 lines 10–40, 89–135 and 171–177.
- Owner-tool r4 §§2 and 4.
- B-0d r8 §3.
- D4 0.77 lines 818–822 and 1065–1068.
- The profile 0.60 ratification, lines 40–48.
- The W code sites cited.

**Not examined.**
- Real kernel, ext4, LUKS or PostgreSQL behaviour.
- Installed paths or the pilot's live configuration.
- The object store's and archive writer's exact name grammars. They are cited as D4-owned, not restated.
- The B-3 glue r8 and socket-sidecar r5 bodies beyond the lines cited.

**Runs.** None in this revision.

**Independence.** Claude author. The integrating session is also Claude. Independent review by GPT-6.2 Sol is required before the owner decides.
