# UPMS Gate B: installed data-directory layout, proposal r3

**Date** 20 December 2026 · **Protocol** SSDP 7.2.1 · **Domain** D3, Gate B allocations layout, with named D4 consequences · **Author** Claude (Anthropic, Opus 5.5), design subagent of the integrating session · **Status** proposal. It is a candidate for independent review by GPT-6.2 Sol and for the owner's decision. It is not accepted. The author cannot accept it.

**What r3 is.** Sol's review of r2 found NO-PASS for r2 as a ratification package and again endorsed layout A. It named the smallest coherent ratification scope, and r3 takes exactly that scope:
- layout A for the stopped-source and qualification design;
- FIRST, and the enrollment, PREPARE and registration prefixes, stated as inventory predicates bound to the durable records;
- the existing no-move and release-fence contract, unchanged;
- corrected build, exchange, attestation, corrected selection and release of the corrected tree all **held**. Their prerequisites are named in §2.2, not solved.

So r3 removes from the clause map and the cut table every phase that this scope does not admit:
- the (`stage`, `pg`) pin;
- instance content in the stage;
- r2's P3 to P7 and its `*.stage` publication rule.

The whole installed adoption procedure is held before its first effect (§10). The change map is §17. Where in doubt, r3 holds the effect and names the owner.

W is the worktree on `upms-increment-16c-merged` at `ecbbd4f2e7b905ccc772b19fba997d964c126ca5`. R is the repository root. I made no writes in W and no Git writes.

## 1. Bound inputs

W files are at `ecbbd4f`. The r1 and r2 manifests stand; Sol recomputed all their rows. The table repeats every input that r3 cites by line.

| File | SHA-256 |
|---|---|
| R `.dev/wip/i16c/layout/UPMS_Gate_B_Installed_Data_Dir_Layout_Proposal_r2_2026-12-20.md` (predecessor) | `36f706e4238fac20eafb64bf51d1d651910087d651621e7e060f4e41a28a306d` |
| R `.dev/wip/i16c/layout/UPMS_Gate_B_Installed_Data_Dir_Layout_r2_Sol_Review_2026-12-20.md` | `127bbe54aaf6b0d038ae2a1744a547766fc84866fb0a0536ba8fb7f8458e53c8` |
| R `.dev/wip/i16c/layout/UPMS_Gate_B_Installed_Data_Dir_Layout_r1_Sol_Review_2026-12-20.md` | `8e2d7959211d6f10cbb87f9ea1293af0b0d62cb4c980a81577470de190dfd6b9` |
| W `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` (**0.42**) | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| W `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md` (**0.15**) | `e73755e849c827b628f19f00ba6fed65e803897701620d0c2078d33c2560f417` |
| W `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r7_2026-12-18.md` (**R13 r7**; lines 136, 138–152 and 154–165 incorporated by the R13 r12 ratification) | `ad6bdf57dbbea3072182400b730c82d97a3debdf7422293a7f70cd60189a08b5` |
| W `workplans/active/UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r12_2026-12-20.md` (**R13 r12**, ratified) | `0358bb4cf0e8f7ee0880969bf8159aa5c19bde0f5cab887c926f7193dd2e9733` |
| W `workplans/active/UPMS_Owner_Ratification_Gate_B_R13_Scratch_Scope_r12_2026-12-20.md` | `6bfa80dd8a43203e5cdfb2b788934d9cc1494acc495bb63a4783ab05f28881d6` |
| W `workplans/active/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md` (**capacity r6**) | `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b` |
| W `workplans/active/UPMS_Gate_B_Owner_Tool_Amendment_Draft_r4_2026-12-20.md` (**owner-tool r4**) | `737f851863eeac298e190ea3cf6efbc6f34b11e6927e58dfb2d2dea3bd96e5b5` |
| W `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r8_2026-12-20.md` (**B-0d r8**) | `2f904b80c6629d5486c8891db1ed442eaebfeafbf5b34e34804f4ddaa7c265eb` |
| W `workplans/active/UPMS_Gate_B_B0c_D3_Entry_Matrix_r4_2026-12-18.md` (**entry matrix r4**) | `ae80e738a2018afb5e4fe2420094e1eb86c47673cbf8862587170afc842c040e` |
| W `workplans/active/UPMS_Gate_B_Ratified_Package_Round_B1_r5_Claude_Delta_Check_2026-12-20.md` (**B1 r5**) | `40113b099ccfd68cc8cf7f47be9e421cbfb5dcbdaa6585e196f8043e59919be3` |
| W `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` (**profile 0.60**) | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| R `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md` (**D4 0.77**, bound by D-208) | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` |
| W `src/upms/gateb_protocol.py` (normative model, equal to 0.42 line 56) | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| W `src/upms/gateb_ledger.py` | `bf30b3b4610860ac0f620cbad2a344847cc71cd6f60aae0ba9bfd4c2a0827792` |
| W `src/upms/gateb_recovery.py` | `42b42b43fcd39f3ae36991d5868c1dbe0c2ea86244fbd167f0142092a9a24e41` |
| W `src/upms/gateb_entry.py` | `e5033e5c8c59571b4bf9c2c3275f7be6465a294b44df210afb24852d6800fe64` |
| W `src/upms/gateb_first_write.py` | `9862f3d3b6470a14d588127f2eb1a0d4302bae921fbf60ceecf66901796d7cef` |
| W `src/upms/gateb_storage.py` | `37a041c211b03afe8ba225532a2682f4a4f11a1bff53dcf459f7ac288ec1b24d` |
| W `src/upms/gateb_project_quota.py` | `2b0080ddf42f227b82582ef0bcfccbd2960d9829ceb55b2e644becbffbc7158f` |
| W `src/upms/gateb_b3_helper.py` | `9134ecd8f1aa5534e1773085846c82c9097993198f3825a65fb54839fc8b09f6` |
| W `src/upms/gateb_b3_workload.py` | `d4080d5d2310641191de732dbf91a9511179aa455bf6d0e7d4857ad1d31cf2a7` |
| W `src/upms/config.py` | `e8f90f23721bf20a4bb5a4ce9c8ec35f9bfb18f57c7b0a72f9175fb909396b63` |
| W `src/upms/daemon.py` | `e02b60fca910e34520d06b67f18ea60d53d95cdd46706b43557021eb529c87f2` |
| W `src/upms/archive.py` | `4e9fc45b70dbb16c008d0b86a1575d344b4a1307880618428aa540eb1da98718` |
| W `src/upms/archive_ops.py` | `52f0958b339234057f513035d2f3701f911a6e967ad70561e5e21d840a70c502` |
| W `src/upms/resources.py` | `0198114517093e90aa9845384cb7c018713af37a58aefbd7e449de6d0c812957` |
| W `src/upms/credentials.py` | `0814d46a4570ef640cf7769a7e02503f92d67860c8fe7a37ea623c2abd980f53` |
| W `src/upms/restore_command.py` | `55cc2e000f6e8afd22e471afc6f1d352e3aeaaf8bfbdad2aa25fb3e8541b7dbd` |
| W `src/upms/backup_worker.py` | `fb00988d9025d7ecc6d72528276d79412aa1bc3fd4a0fe52a0bfafa429b373f9` |
| W `src/upms/crypto.py` | `fd89c3545de579f4b68a1e55bc6d818f13ed56cfb0aaf8b73a7feb18f96917a4` |
| W `src/upms/cli.py` | `45943d0e37dd3953c54c2d98339a873b8e1b3a0a31b20aa196ad1d3ae78c1d4e` |
| W `ops-draft/upms-luks.sh` | `6a0fe10799b6c65922fb72685ff4f3705db7e407a6c6f717f3ffa2b8eec30c7e` |
| W `tests/test_gateb_integration.py` | `b3b718d591e781c51607f652c1800c99cb91b7b859c9a6b721159250b79b2bfb` |
| W `tests/test_gateb_routing.py` | `8665f0d47376b11b8a1c68652f2dfce873f72fcb07d2dd92781e866b421e5fc9` |

## 2. Scope

### 2.1 Admitted

The admission is for design and qualification evidence only. Nothing here authorizes an installed effect (Q4).
- **Placement.** The configured `data_dir` is the `live` role directory. PostgreSQL's data directory is its real child `live/pg`.
- **Live inventory, and the record-bound cut predicates of §6**, for the following, each under its existing contract and its existing OD-5 condition:
  - the setup cases and FIRST;
  - pending and active enrollment;
  - the PREPARE prefixes and their rescission;
  - the per-role registration prefixes, including the OD-7 branches;
  - READER through capture, image and verification;
  - migration start and the first-write observation on `live`;
  - no-write abandonment and forward selection;
  - the terminal seal and release with fences on the no-move path;
  - cleanup.
- **The (`live`, `pg`) descendant pin and the path classes (§7).**
- **What each capacity observation proves (§9).**

### 2.2 Held, with named prerequisites

In this scope, the corrected route stops before its first effect. No producer of a corrected-build, exchange or corrected-selection input exists in this scope. The model therefore never receives one, and the attempt stays fenced at its last recorded cut under the existing rules (0.42 line 121; 0.15 lines 59–60). No hold reason, transition or record is added.

| ID | Held prerequisite | Owner |
|---|---|---|
| HP-1 | **Stage identity transition (F-LAY2-01).** A stage registered before any cluster exists carries the model's empty system identifier (R13 r7 line 136). The exact binding comparison (`gateb_protocol.py:810–818`; 0.42 line 124) cannot later accept the same root with a cluster's system identifier. A reviewed D3 and model rebind must define how the stage's allocation identity and the as-built cluster identity are proved across registration, interrupted build, move, selection and release. It must distinguish positive absence before the build from an unknown child, and keep the nonce, root continuity and exact proof-digest rules. Choosing a writer or adding an observation (OI-1) cannot settle this. | D3, as owner of the 0.42 model |
| HP-2 | **Exchange slot, selection and fence predicates (F-LAY2-03).** These must cover: authorized pre-move; a move awaiting sync and proof; an attested move with selection still owed; terminal prerequisites; release settlement with fences; and cleanup. The final marker and its clearing must follow the recorded allocation, and the retained original's intent must be kept. | D3 (0.42), with Gate C |
| HP-3 | **OD-5 disposition.** This is the product owner's D3 interpretation; Gate C cannot decide it implicitly. Until it is decided, no implementation removes recovery bytes after settled selection, and Gate C publishes no credential on its strength (0.42 lines 176, 233). | Product owner |
| HP-4 | **Corrected publication contract (the Gate C parts of F-LAY2-05).** This covers: the corrected-build writer and its trajectory; the lifecycle of `<stem>.stage`, with its disposition or never-created status proved from the bound copy-owner record; clean-target eligibility for publication; positive absence of publication temporaries that may not follow a tree across an exchange; fenced failure residue at a retained original; and separate capacity authority for a second complete tree or a build retry. | Gate C (OI-1); capacity owner for space |
| HP-5 | **Credential activation (F-LAY2-07),** for either placement (§11). | Gate C and the credential owner (OI-5) |
| HP-6 | **Corrected-stage fit,** and the stage's resident and writer set. | Capacity owner (OI-2) |

A successor that claims corrected publication needs HP-1, HP-2 and HP-3 before it can claim the route through terminal release.

## 3. The problem

SC-RB1R34-1 stands; Sol upheld it twice. Ratified texts conflict:
- Capacity r6 counts the real PostgreSQL tree, keys, local log and payloads inside the pinned `live` tree at a stopped READER cut (lines 28–40).
- D4 0.77 line 820 stages archives inside the instance allocation.
- R13 r12 lines 408–410 have the source postmaster and its probes born in `live` as PGDATA.
- W derives PGDATA as `data_dir/pg` (`config.py:72–73,137–139`), and `_require_configured_live` requires it to be the live inode (`gateb_entry.py:612–618`).

With the existing role names and mount topology, no configured data directory satisfies all of these. The fixture's alias arrangement leaves the key store, archive intermediates and local log outside LUKS, the pinned quota, the stopped counts and the exchange (`crypto.py:75–121`; `archive.py:40–44`). That is a source-based inference; no remanence was measured.

## 4. Layout A and the instance name sets

The configured `data_dir` is the `live` role directory, and PGDATA is its real child `live/pg`. The instance mount root keeps exactly `lost+found`, `live`, `stage` and `custody` (`upms-luks.sh:2003–2008`). No sub-project is created for `pg`, and nothing is retagged. Allocation identity stays on the role root.

| Set | Names at the live root | Type and rule |
|---|---|---|
| `I_req` | `pg`, `keys`, `objects`, `log` | Directories, service-owned, mode 0700. `keys` holds only `kms.json` (regular, mode 0600). `objects` follows the object store's committed and staged grammar (D4). `log` holds only `local.log`. |
| `I_opt` | `credentials`, `tokenizer`, `archive-staging`, `pg.log` | `credentials`: only under Q2(a). It holds only the active service credential files of the existing grammar (`credentials.py`). A D-173 pending name holds at every admitted cut (§11). `tokenizer`: the pinned tokenizer file only. `archive-staging`: empty, or only sealed artifacts in the archive writer's final-name grammar; a work directory or partial artifact holds. `pg.log`: stopped content only (§8). |
| `PG` | Beneath `pg` | Exactly the PostgreSQL 16 names of R13 r7 line 160, with `pg_wal` a real directory and `pg_tblspc` empty. `postmaster.pid` is admitted only while a lawfully launched postmaster runs. Any other name holds at a stopped observation, including `backup_label`, `tablespace_map`, `recovery.signal`, `standby.signal` and `current_logfiles`. |
| Reserved | `authority`, `journal`, `marker`, any `.upms-b1-` name, any recovery-copy name, and the fences `upgrade-launch.json`, `upgrade-launch.json.tmp`, `.restore-source-stage`, `.restore-retired` | Hold at the live root, as the existing stopped-source residue check does (`upms-luks.sh:2029–2033`). The nonce names follow §6 only. |

The entry rules are unchanged from r2: regular files or directories only, service-owned, on the role's device, in the role's inheriting project, hard links only within scope, no sparse files, no aliases (`gateb_project_quota.py:129–162`; capacity r6 line 38). A PostgreSQL name directly at a role root holds.

## 5. Clause map

| ID | Text and lines | Now | Replacement |
|---|---|---|---|
| M1 | 0.42 §B1.1, line 119 | "`live` (the instance root)" | "`live` (the instance root: the configured data directory, whose PostgreSQL data directory is its real child `pg`)". The rest of line 119 is unchanged, including "`stage` (the corrected stage)". The stage's content in this scope is fixed by M6. |
| M2 | 0.42 §B3.2, line 147 | "The source postmaster's working directory is the pinned source directory." | "The source postmaster's working directory is the held (`live`, `pg`) descendant pin (R13 r12 §10.1 as amended by M4)." |
| M3 | R13 r12 §11.1, lines 408–410 | The birth cwd for `source`, `source-config` and `source-clean-*` is "`live` (the source data directory)". | "(`live`, `pg`), the source data directory". Operands, the later cwd and `TMPDIR` are as in the rows, recomputed by §10.2 from the deeper pin. |
| M4a | R13 r12 §10.1, lines 362–377 | A closed descendant set with scratch identities only. | Add the single row of §7.1. Bullets 1–3, the existing rows, and §§10.2, 10.3 and 11.2a (lines 379–387, 432–444) stay in force. |
| M4b | R13 r7 line 136 (incorporated) | "Use the model's empty system identifier where inapplicable." | Append: "For `live`, the system identifier is read from `global/pg_control` beneath the held (`live`, `pg`) pin. For `stage`, the model's empty system identifier applies in the layout r3 scope; the stage identity transition is held (layout r3 HP-1)." |
| M5 | Capacity r6 §2, lines 34–35 (`R`, `H`) | `base/<database OID>/` and `global/` | "relative to the held (`live`, `pg`) pin at the stopped READER measurement". `L`, `N` and `P` (lines 32, 33, 36) stay on the whole stopped live tree, including the child's own block and inode. Measurement of a corrected stage is held (HP-6). The R13 r12 §5 erratum is kept. |
| M6 | R13 r7 T-5, lines 152, 154, 158 and 160, as incorporated (ratification line 31) | See the sub-rows below. | See the sub-rows below. |
| M6a | line 158, `Live (nonce publisher only)` | — | Unchanged. |
| M6b | after line 158 | — | New row: "Live (instance inventory) · the layout r3 §4 sets, observed by the stopped-source, FIRST, READER and first-write consumers under the layout r3 §6 cut predicates". A recovery-copy name at the live root remains a known form at the wrong root and holds. |
| M6c | line 160, `Stage` | `marker`, the nonce names, and root-level PostgreSQL 16 cluster files and directories | "`marker`, `.upms-nonce`, `.upms-nonce.tmp`". A PostgreSQL name, `pg` or any other instance name at the stage root holds until a corrected-publication successor (HP-1 to HP-4) rebinds this row. |
| M6d | line 154, last sentence | "The nonce, projection and stage cluster entries are observed independently by their own consumers." | "The nonce, projection and live instance entries are observed independently by their own consumers." |
| M6e | line 152, the stage marker temporary | `.upms-b1-marker-<24 lowercase hex>.tmp` "in stage" | "at the stage role root only, and only at cuts at or after a recorded stage-fence installation of the enrollment; before one, or at any other root or inside any instance tree, it holds". Its removal is not authorized here. |

Line 159 (custody), lines 161–163 (scratch, as amended by r12) and line 165 are unchanged. Also unchanged:
- `config.py`'s PGDATA rule;
- symlinks hold;
- the mount-root set;
- the B-0d r8 quota mechanism;
- owner-tool locks and readiness order;
- the entry-matrix semantics;
- the model;
- invariants I-1 to I-6 (§7.4).

## 6. Record-bound cut predicates

**Rule.** The cut comes from the durable records, read as 0.42 §B6 and the model require: the owner manifest line and state, ledger head, settled facts, authority, journal, stage marker, registration records and attestations. It is never inferred from names. At that cut, the names at each persistent role root must match the row for that cut. A mismatch holds the effects this table gates, and only those.

The gated effects are:
- FIRST (`authorize` and `activate`);
- PREPARE and its projections, or rescission;
- the registration effects;
- READER and source launches;
- migration start and WRITE;
- the no-move selections, the seal and release.

Every other owner effect keeps its existing gates and inventory reads: `status`, `policy-check`, `project-policy`, boot reconciliation, `open`, `disposition`, `restore`, `rekey`, de-enrollment and owner exits. No row grants readiness or replaces an R13 predicate. The model decides the next effect; a row only admits names. Restart applies the same rule to whatever the records show, and an ambiguous record holds.

Notation:
- `I` is a complete typed instance at the live root: `I_req`, the chosen `I_opt`, and `PG` beneath `pg`.
- `N(role)` is the role's nonce state as its registration records allow (0.42 line 122):
  - before its intent: no nonce name;
  - intent recorded, not yet `registered`: none, a recognized `.upms-nonce.tmp`, or the exact final with no temporary (the OD-7 first and renewed intents use the same recognized set);
  - `registered`: the exact final `.upms-nonce` only.
  - Any other combination is the model's uncertainty and holds.
- `M` is `marker`. `Mt` is the stage marker temporary under M6e.
- Custody follows R13 r7 line 159, the projection-temporary rule and the copy grammar, unchanged.

| Cut (from records) | Live root | Stage root | Effects admitted, when the model returns them |
|---|---|---|---|
| A · never enrolled, setup | One of the five adoption cases of §10; only case A5 is `I` | Empty | Case A1: disposable teardown (unchanged; every role root empty, `upms-luks.sh:2074–2081`). Case A5: FIRST `authorize`. Cases A1–A4: FIRST holds. |
| B · enrollment pending | `I`, as at A5 | Empty | `activate`. The FIRST scope is checked again (`upms-luks.sh:1874–1877`). |
| C · active, before PREPARE | `I` | Empty | PREPARE under the existing preflight (stopped source, lock, capacity). |
| D · PREPARE prefixes: `L`, `L+J`, `L+J+A`, `L+J+A+M`, settled `prepared` | `I`; no nonce name | Empty through `L+J+A`; `Mt` admitted from the interrupted stage-fence install; `M` from `L+J+A+M` | The model's projection order: journal, authority, stage fence, settle (`gateb_protocol.py:1351–1381`). At `L` or `L+J`, with positive no-write evidence, rescission: clear the journal, then `rescission_clean`, with the marker absent (0.42 line 232; `gateb_protocol.py:1793–1807`). `L+J` authorizes no reader launch, registration, entry or closure (0.42 line 237). |
| E · registration, in the order live, stage, custody, scratch | `I` + `N(live)` | `M` (+ `Mt`) + `N(stage)`, registered with the empty system identifier (M4b) | The next intent, nonce publication and `registered`, under the descriptor and OD-7 rules (`gateb_protocol.py:831–858`). |
| F · READER through capture, image and verification | `I` + `.upms-nonce`. `postmaster.pid` only while a lawfully launched source runs; source writes stay beneath `pg`; no `pg.log` writer (§8) | `M` (+ `Mt`) + `.upms-nonce` | Existing source, capture, image and verification authority. |
| G · migration intent, `migration_started`, first write on `live` | As F | As F | The existing intent and first-write rules (0.42 lines 214–216, 219). After a WRITE, the live tree is either a clean target or fenced failure residue (below). |
| H · no-move selection and terminal seal | As F | As F | No-write abandonment, only with proof that the attempt never durably entered `migration_started`; or forward selection of the original (`live`) allocation (0.15 lines 58–62, 65). Where the terminal seal would remove recovery bytes after settled selection, it waits for HP-3 (0.42 line 233). Corrected selection is not admitted. |
| J · release, no move | As F | As F until the marker is cleared | Ledger release, authority release and settlement, each with both fences intact (custody `journal`, stage `M`). Before settlement, a missing fence is uncertainty. After settlement, these fence states are admitted: both present, only the marker, or neither. Then the journal is cleared, then the marker, each revalidating the selected `live` allocation (0.42 line 234; `gateb_protocol.py:1394–1439`). The original's intent is kept. |
| K · after cleanup | `I` + `.upms-nonce` | `.upms-nonce` (+ `Mt` residue) | Ordinary serving stays held (Q4, OI-2). De-enrollment and later attempts follow their existing contracts. A later attempt re-registers by the existing route and uses rows D to J; later ID reuse stays held. |

**Clean target and failure residue (F-LAY2-05, within scope).** A matching name set is necessary at every live cut; it never proves cleanliness.
- **Clean source.** The cut is A5, B, C or F. The names match. A positive stopped-state proof on (`live`, `pg`) exists (`gateb_first_write.py:59–116`; `upms-luks.sh:269–295`).
- **Clean forward target.** After a WRITE record, the forward-validation proof of 0.15 line 65 binds the exact completed plan and clean stop.
- **Fenced failure residue.** Any other written live tree, including a suspect failure, an unproved completion or a tree without positive stopped-state evidence. It stays in its slot, fenced and charged to the live project. It is neither a clean source nor a selection target in this scope. Nothing removes it before OD-5 (0.42 line 176). Its corrected route is held (§2.2), so the attempt holds.
- **Unavailable stopped-state evidence** holds at every cut. Unknown first-write observation holds as 0.42 line 219 already requires.

## 7. Pins and paths

### 7.1 M4a text: the one persistent descendant pin

| Identity | Kind | Pin required |
|---|---|---|
| (`live`, `pg`) | directory | For `source`, `source-config` and `source-clean-*`, and for the stopped-source and first-write reads (`gateb_first_write.py:59–116`). From pre-use through the last-use census. |

Rules:
- Open `pg` by that fixed name from the held live role pin with `O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC`. It must be the same object as the role pin's path plus `/pg`, and a direct child of the role pin. It must have the role pin's mount ID, the live project ID with the inherit flag set (`FS_IOC_FSGETXATTR`), and the service UID as owner.
- Hold it in the same descriptor session. The held cwd, last-use census and post-launch first-access check cover it.
- §11.2a's walk applies from the deeper birth cwd; its first `..` step must land on the held role pin. File leaves and exact operand identity keep their rules.
- Identity stays split. Role inode, generation, nonce, lock key and `aid-1` stay on `live`. The system identifier is read beneath `pg` (M4b). No allocation identity is derived from the child.
- No (`stage`, `pg`) pin exists in this scope (HP-1, HP-4).

### 7.2 Admission of the configured path (F-LAY2-06)

**Classification is unchanged and comes first.** Every configured path and every actual and prospective target is classified before its effect. That includes `data_dir`, PGDATA, endpoints, `owner_dir`, `service_dir` and E19's operands. A protected alias still classifies as protected and triggers the gate: a symbolic link, a bind or alternate mount, or a relative route through a link. The prospective-target rule and the strict existing-PGDATA guard for path-only entries stay as they are (entry matrix r4 lines 80–84; R13 r12 lines 362–387, 432–444).

**Admission as the installed live owner** needs more than same-object equality:
- `cfg.data_dir` must be the path the owner state records for the live role: the approved instance mount followed by `live`. It must be absolute and normalized, with no `.` or `..` components.
- Walked component by component with `O_NOFOLLOW` from the filesystem root, it meets no symbolic link and enters the instance filesystem only at the held instance mount.
- It arrives at the object of the held live role pin. `cfg.pg_data` is then the §7.1 child, and each launch's `-D .` or `.` operand is born in that child.
- An alias of the configured live root itself refuses admission even when the child identity agrees. So does a second route through another mount or a link in any ancestor. In both cases the path is still classified as protected.

Operation-specific pins, exact file leaves, the source parser's independence from sockets, and the first-access and last-use checks are kept.

### 7.3 Path classes

| Class | Members | Rule |
|---|---|---|
| Role pins | `live`, `stage`, `custody`, scratch mount roots | Allocation identity, locks, nonce, projections. Unchanged. |
| Descendant pins | R13 r12 §10.1 scratch rows, plus (`live`, `pg`) | Closed set, opened only as stated. |
| File leaves | `postgresql.conf`, `pg_hba.conf`, `PG_VERSION`, `global/pg_control` | Read through held parents, never pinned. |
| Enrolled B-3 source endpoints | `scratch:verify/scope-sockets/source-socket` with its HBA, and `scope-tmp` | Unchanged (R13 r12 §§10.3, 11.2, 11.3). Zero source spill, empty `temp_tablespaces` (capacity r6 line 265). |
| Ordinary endpoints and private runtime | `socket`, `pg_socket_dir`, runtime and configuration directories, `owner_dir` with `backup/` | Outside every managed tree. On an enrolled instance, one that resolves into any allocation refuses. |
| Service credentials | `service_dir` | Q2(a) typed `live/credentials`. Q2(b) is not selectable until its contract binds (§11). |

### 7.4 Invariants

With these joins, R13 r12 §6.4's invariants I-1 to I-6 (lines 213–230) hold unchanged.
- **I-1** classifies before every actual and prospective effect. The exact readiness binding and the scratch nonce exception are kept. The deeper cwd is compatible with the relative walk. Cut A authorizes no pre-enrollment launch or scratch use.
- **I-2 and I-3** keep the host-wide S6, settled-boot and S7 order. No row of §6 grants readiness.
- **I-4** keeps restricted observers free of scratch pins. A global inventory mismatch never blocks their independently authorized effects or the owner's exits.
- **I-5** keeps R13's S5 as scratch journal recovery. The adoption labels in §10 are AR-n and A1–A5, not S-n.
- **I-6** keeps scratch adoption's positive drain and attribution. Instance FIRST uses its own owner proof (case A5). No partial-copy or layout observation substitutes for either.

## 8. Source diagnostic output

Unchanged from r2 §7; Sol closed it for Gate B source architecture.
- The enrolled source runs with `logging_collector=off` and stderr to the bounded 16,384-byte pipe capture and the qualified sinks (`gateb_b3_workload.py:370–384`; `gateb_b3_helper.py:438–467`; 0.42 §B3.2).
- No Gate B writer appends to `pg.log`. An existing `pg.log` is stopped content only: a service-owned regular file with link count 1, typed and counted in `L/N`.
- A persistent diagnostic writer belongs to OI-6, and `scratch:diag` writers stay held.

## 9. Capacity: what each observation proves (F-LAY2-08)

Budgets are unchanged. The five stopped-source ceilings and the 7,624 MiB / 184,144-inode instance totals remain the planning limits (capacity r6 lines 95–105, 129, 217–234; B-0d r8 lines 59–76). The A/B semantics are unchanged, and no sub-project is added.

| Observation | What it proves | What it cannot prove |
|---|---|---|
| Application allocation view (D4 §16: `tree_size`, `free_bytes`, `require_startup`; `archive.py:269–281,342–348`; `resources.py:61–87`) | The application's own accounting of the configured tree against `allocation_bytes`. On layout A the walk reaches the real child. | Allocated blocks, inodes, deleted-open charges, project charge or physical availability. `tree_size` sums apparent sizes. |
| Physical block and inode proof on the non-inheriting instance mount root | Physical availability of the filesystem, including filesystem-internal charges | Any project's charge or limit |
| Project charge and limit proof (owner-tool r4 §2, option (i) or (ii)), with project ID and inherit-flag readback on the scope root | The project's charged blocks and inodes and its hard limits | Physical availability |
| `statvfs` on an inheriting directory, such as `data_dir` = `live` | At most a project-view availability sample, and only with the ID, inherit flag and limit equality proved | A physical proof. It cannot serve as both. |

Charging:
- The stage marker, the nonces, the namespace entries, failed work (§6) and every admitted optional resident are charged to the effective project wherever they sit. That holds even where the filesystem budget also has a separate supervisor line.
- D4 must take the three proofs independently.

Holds:
- **Corrected-stage fit** stays held until owners bind the stage's resident and writer set (HP-6).
- **Ordinary serving** stays held until D4 §16 fits (OI-2, Q4). On the no-move path, `live` keeps its live limits (2,816 MiB, `gateb_storage.py:18–19`). After an exchange, the 1,536 MiB stage limit cannot keep a 2 GiB reserve, and the exchange is held anyway.
- **Any pre-enrollment launch** needs its own fit and writer proof (AR-2, AR-3).

## 10. Installed adoption: held before its first effect (F-LAY2-04)

The whole installed adoption procedure is held before its first effect. r2's S0–S7 sequence is withdrawn. Nothing here is an instruction.

The setup cut A has five distinct cases. Names alone cannot tell A3 from A5, because the configuration lives outside the instance. Any nonempty live root that is not positively proved to be A5 therefore holds.

| Case | What is present | Outcome |
|---|---|---|
| A1 · empty setup | Empty `live`, `stage`, `custody` | Disposable teardown, unchanged. FIRST holds: on this layout, an enrollment needs an instance. Today W's helper accepts an empty live root without its stopped-source check (`upms-luks.sh:2019`); D4 must change that for FIRST only (§15). |
| A2 · interrupted copy | A nonempty live root that is not a complete typed `I` | FIRST and teardown both hold. Recovery or disposition needs the reviewed owner procedure (AR-4). |
| A3 · configured, not applied | A complete copy; the configuration names `live` as `data_dir`, with no committed revision (pending, `daemon.py:47–49`) | FIRST holds. |
| A4 · applied, running or stop unproved | Revision committed; `postmaster.pid`, a socket, `pg.log` growth, or no positive stop | FIRST holds. |
| A5 · complete stopped cut | `I`; positive stopped state on (`live`, `pg`); a committed configuration revision bound to the recorded live path (§7.2); path classes met; no reserved name; positive block and inode fit | FIRST `authorize`, then `activate`, under the existing owner gates (owner-tool r4 §4). |

The A5 proof records are produced only by the reviewed owner procedure. So on the installed route FIRST is unreachable until OI-3 binds. In the authorized fixture build, a fixture may construct A5 in its private root and prove it by the same predicates, for fixture credit only.

**Requirements on the separately reviewed owner procedure (OI-3).** These labels are distinct from R13's S5–S7.
- **AR-1.** Keep the original's custody and exclusion across the configuration cut and the database cut. The original data directory stays untouched and independently recoverable until the procedure's own release.
- **AR-2.** Prove block, inode and worst stop-tail fit for the copy and for any launch.
- **AR-3.** Account for every startup writer and effect:
  - `pg_ctl -l` writing `pg.log` (`daemon.py:2366–2376`);
  - the socket directory;
  - `postmaster.pid`;
  - the pending configuration state;
  - `upms config apply` (`daemon.py:1087–1099`);
  - every WAL and temporary effect.
  The restriction on the pending-configuration API does not establish storage fit or exclude startup work.
- **AR-4.** Bind lawful recovery or disposition for an incomplete copy (A2). Disposable teardown still needs empty roots.
- **AR-5.** Produce the A5 records that FIRST consumes.
- **AR-6.** Keep owner-tool r4's tag-before-identity order. Unsupported retrofit or retagging holds (D-OT-2). A relocated-WAL cluster stays out (OI-7).

Any new writer, any surviving prefix with material state, or any authority change in that procedure returns to its D3 owner.

## 11. `OWNER_DIR/backup`, service credentials and E19

- **Placement.** `OWNER_DIR/backup` stays outside every managed allocation (D4 0.77 lines 121, 835; profile 0.60 line 144). A credential path that resolves into a protected allocation refuses independently. An off-allocation path grants no launch permission.
- **E19.** Unchanged from r2 §10; Sol closed it as a D3 requirement.
  - The parent passes a production-derived route subject (the configured instance and its PGDATA). The child verifies the same subject, joined to its invocation and transfer endpoints.
  - Classification happens before the work root, the lock file (`restore_command.py:319`), sweeps, the socketpair and the spawn.
  - Prospective targets use the exact existing-or-prospective rule.
  - Tests that substitute a live path earn no production-route credit (`test_gateb_integration.py:1116,1130`; `test_gateb_routing.py:1021`).
- **Service credentials (F-LAY2-07).**
  - **Location.** Q2(a) typed `live/credentials` is the intended location. It is the shipped default (`cli.py:77–98`), and restore stages relative to it (`restore_command.py:476–502`).
  - **Activation held.** In this scope, no effect activates, replaces, invalidates or publishes owner or service credentials on an enrolled instance, for either placement, across build, move, settlement and restart. A D-173 pending name (D4 0.77 §14.7) holds at every admitted cut.
  - **Classification.** Current and pending credential paths are classified before any effect.
  - **Corrected route.** Before release on a corrected route, Gate C's activation, invalidation and verification proof, bound to the attempt and the selection, is required (HP-5). Until then, any old credential-bearing tree stays in retained custody under the applicable rules (HP-2). OD-5 governs the boundary.
  - **Owner credential.** Under D-173, the owner's credential is a distinct external consumer for both placements.
  - **Q2(b).** It is not selectable until a bound outside-path and activation contract exists, including its external rename targets.

## 12. Key store

`live/keys/kms.json` is the proposed qualification placement, under LUKS and key access controls (`crypto.py:75–121`).
- Profile 0.60 line 96 is marked proposed, and D4 0.77 line 1067 points to it. The archive-mode wording and that reference go to the profile and D4 owners (OI-4).
- The profile that applies is 0.60 with capacity r6. Conformance to its KMS row stays unclaimed, and so does any archive-mode production conformance.
- The existing exclusion of any erasure claim is kept. So are the online-replica choice and D3 0.3's exclusion of credentials and key material from the recovery image.

## 13. WAL and tablespaces

Unchanged from r2 §12; Sol closed it as D3 scope.
- A real `pg_wal` directory in the same project, and an empty, checked `pg_tblspc`.
- A WAL symlink holds (`gateb_project_quota.py:129–162`; capacity r6 line 38).
- Four witnesses are owed by D4.
- A relocated-WAL conversion or rebuild is OI-7.
- SC-R5-INIT stays held.

## 14. Named open items

| ID | Item | Owner and effect on ratification |
|---|---|---|
| OI-1 | Corrected-build writer, the `<stem>.stage` lifecycle, the publication proof, and retained-original disposal | Gate C. This scope fences the whole corrected transition (§2.2). HP-1 needs the D3 model rebind, and OD-5 (HP-3) is the product owner's. |
| OI-2 | Corrected-stage fit; ordinary startup and serving on a Gate B layout (D4 §16 reserve, between-attempt promotion, 64 GiB D-127, the ordinary `pg.log` writer) | Capacity and serving owners. Both stay held; the qualification scope does not need them. |
| OI-3 | The installed adoption procedure (§10, AR-1 to AR-6), including any pre-enrollment launch | Owner tool and D4 realize an authorized prefix. A new writer, a material surviving prefix or an authority change returns to D3. |
| OI-4 | Archive-mode KMS wording and the D4 0.77 line 1067 reference | Profile and D4 owners. Qualification-only placement is the owner's Q3. |
| OI-5 | Activation for owner and service credentials under either placement, at Gate C | Gate C and the credential owner. Stays held. |
| OI-6 | Any persistent source diagnostic writer, including scratch diagnostics | Diagnostics owner. The existing bounded sinks stay. |
| OI-7 | Lawful conversion or rebuild of a relocated-WAL cluster | Separate owner procedure. The layout requires the compliant shape. |
| OI-8 | Correcting W's `AGENTS.md` authority index to D-208 | Repository-index owner. D-208 and the checked hashes govern this text. |

## 15. D4 obligations after ratification

D4 must bind each of the following, with its witness and manifest row:
- the exact source and first-write observers, and the capacity observers of §9 taken independently;
- the FIRST inventory as a predicate separate from teardown's empty-root check. That includes refusing FIRST on an empty live root and running the stopped-source check on (`live`, `pg`) (`upms-luks.sh:2003–2034`);
- the live-root inventory and the M6 stage row in the recovery inventory (`gateb_recovery.py:19–46,235–315`), including M6e;
- the path-only and configured entries with the §7.2 admission and its negatives (`gateb_entry.py:612–618,717–771`);
- the launcher and native helper;
- E19's actual operands and its first effects;
- the staged credentials and the archive inventory.

Fixtures must use a data directory that is the real live role, with a real `pg`. The external-alias fixture is retired. Cover:
- source-parser independence;
- replaced pins and a replaced child;
- an alias of the configured live root with an agreeing child;
- interrupted registration at each D and E prefix, including the OD-7 recognized temporaries;
- `L` and `L+J` rescission;
- the release fence combinations of row J;
- the cases A1–A5;
- separate block and inode pressure;
- no-first-effect assertions.

The ordinary-restore launch refusal before sibling work is kept (`restore_command.py:505–507`; E08–E16, E34). M1 authorizes no Gate C writer.

Held as their records require:
- SC-8/W28;
- formatter and dependency qualification;
- real topology and quota evidence;
- later ID reuse;
- installed `setup` and `open`;
- the initializers and the full verifier restore;
- installed READER;
- every fault and reboot approval.

## 16. Owner questions

The recommended answers are Sol's.

1. **Layout.** Endorse `data_dir = live`, with PGDATA the real child `live/pg`, M1–M6 and the §6 cut scope, for ratification of the exact texts by hash after independent review? *Recommended: yes.* Keep role-root allocation identity, whole-tree accounting and bounded source diagnostics.
2. **Credentials and E19.** Keep `OWNER_DIR/backup` off every allocation, with production-bound E19 in parent and child, and take Q2(a) typed `live/credentials` as the intended location? *Recommended: yes.* Activation stays held as in §11. Q2(b) needs a bound outside-path and activation contract before it can be selected.
3. **Key store.** Take `live/keys` as the qualification placement and route OI-4? *Recommended: yes.* Bind profile 0.60 with capacity r6, and keep the explicit conformance limit, including the existing exclusion of any erasure claim.
4. **Qualification only.** Choose this as a scope of design and evidence? *Recommended: yes.* Installed setup, adoption, `open`, a positive READER, ordinary serving, later ID reuse, the separately held writers, and fault and reboot approvals stay behind their own gates. No adoption step follows from this vote.

## 17. Change map from r2

| Finding | Change in r3 |
|---|---|
| SC-RB1R34-1 / F-LAY1-01 | Upheld; §3 restates it. Layout A is kept. The installed hold is kept. |
| F-LAY2-01 (High) | Not solved; held. Corrected build, exchange and release are out of scope (§2.1, §2.2). HP-1 names the D3 and model rebind and its required distinctions. The (`stage`, `pg`) pin and the stage instance rows are removed. M4b states that the stage keeps the empty system identifier in this scope. |
| F-LAY2-02 (High) | §6 replaces r2's P0–P2 with cuts bound to the records, which follow the model's prefixes: pending FIRST (B), active enrollment (C), `L`, `L+J`, `L+J+A`, `L+J+A+M` and settled (D), with rescission and its cleanup. Per-role `N(role)` follows the registration records, including the OD-7 recognized temporary and final branches (E). Unproved or stale residue holds. Inventory gates apply only to the listed effects; independent owner effects keep their scopes. |
| F-LAY2-03 (High) | r2's P4–P7 are removed. The existing no-move route is kept as rows G to K: no-write abandonment and forward selection, the seal under its OD-5 condition, release settlement with fences, the admitted fence states after settlement, and journal-then-marker cleanup against the selected `live` allocation. The exchange's slot, selection and fence predicates are HP-2; OD-5 is HP-3. |
| F-LAY2-04 (High) | §10: the whole installed adoption procedure is held before its first effect. The cases A1 to A5 are distinct, and only A5 admits FIRST, under existing owner gates. AR-1 to AR-6 state what the reviewed procedure must prove. r2's S0–S7 are withdrawn; the new labels do not reuse S-n. D4 must refuse FIRST on an empty live root (§15). |
| F-LAY2-05 (Medium) | §6 separates a clean source, a clean forward target and fenced failure residue, and says what happens without positive stopped-state evidence. M6e restricts the marker temporary to the stage root, at or after a recorded fence install. The Gate C parts are HP-4: publication temporaries across an exchange, `<stem>.stage` disposition, a residue at a retained original, and a second tree or retry. |
| F-LAY2-06 (Medium) | §7.2: classification first, unchanged. Admission as installed live owner needs the recorded live path, no link and no alternate mount on the route. The configured-root alias negative is added to §15. |
| F-LAY2-07 (Medium) | §11: activation is held for owner and service credentials under either placement, across build, move, settlement and restart. Current and pending paths are classified. Gate C's proof is HP-5. Q2(b) is not selectable until its contract binds. OI-5 is widened. |
| F-LAY2-08 (Medium) | §9 states what each observation proves, classes the inheriting-directory sample as a project view only, and charges every admitted resident to its effective project. The stage-fit, serving and pre-enrollment holds are kept. |
| Owner questions | §16 uses Sol's recommended answers. |

r2's §5 phase table, §5.1, the (`stage`, `pg`) row of §6.1 and the §9 sequence are withdrawn. r2's §7, §11 and §12 carry forward as §§8, 12 and 13.

## 18. Realized-record statement and scope

**O1.** None material. This is storage, security and deployment architecture. It produces, changes and exposes no scientific results or retained realized records. Product inspectability surfaces: none.

**Examined.**
- Sol's r2 review in full.
- 0.42 lines 117–125, 170–178 and 210–240.
- 0.15 lines 50–72.
- R13 r7 lines 134–166.
- R13 r12 lines 213–230 and 360–378.
- Owner-tool r4 lines 40–84.
- The model at `gateb_protocol.py:805–860, 1345–1385, 1394–1482, 1790–1810`.
- `gateb_ledger.py:17–35, 170–202`.
- `gateb_recovery.py:15–50`.
- `upms-luks.sh:1868–1910, 2000–2040, 2070–2085`.
- D4 0.77 lines 892–908.
- `restore_command.py:400–410, 476–505`.

**Not examined.**
- Real kernel, ext4, LUKS or PostgreSQL behaviour.
- Installed paths or the pilot configuration.
- The object store's and archive writer's exact name grammars.
- The credential grammar beyond `restore_command.py`.
- The B-3 glue r8 and socket-sidecar r5 bodies beyond the lines cited.

**Runs.** None.

**Independence.** Claude author. The integrating session is also Claude. Independent review by GPT-6.2 Sol is required before the owner decides.
