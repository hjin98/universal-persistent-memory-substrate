# UPMS Gate B: installed data-directory layout, proposal r1

**Date** 20 December 2026 · **Protocol** SSDP 7.2.1 (no task or workplan assigns another version) · **Domain** D3, Gate B allocations layout, with D4 consequences · **Author** Claude (Anthropic, Opus 5.5), design subagent of the integrating session · **Status** proposal. It is a candidate for cross-family review by GPT-6.2 Sol and for the owner's decision. It is not accepted. The author cannot accept it, and no Claude review can make it independent.

**Subject.** The conditional Serious Challenge SC-RB1R34-1, as narrowed in the B1 r5 delta check, with F-RB1R5-01. W is the worktree on `upms-increment-16c-merged` at `ecbbd4f`. R is the repository root. I made no writes in W and no Git writes.

## 0. Summary

- **The conflict is real, and sharper than the delta checks say.** The five rules do force any admissible installed `data_dir` off every managed allocation. But ratified text is not silent about where the instance state belongs. Capacity r6, B-0d r8 and contract 0.42 place the key store, the local log and the payload store inside the `live` tree, which they treat as the whole instance. R13 r12 §11.1 and the Gate B code instead treat the `live` root as the PostgreSQL data directory. With `PGDATA = data_dir/pg`, both cannot hold without an alias, and aliases are held. So SC-RB1R34-1 stands as a contradiction between ratified texts, not as a gap.
- **Today's forced layout has costs no ratified text accepts.** The key store, payloads, local log, PostgreSQL log and archive staging sit outside LUKS and outside every hard quota. D4 §16 disk admission no longer counts the database at all. The capacity READER walk cannot lawfully reach the payloads it must count. A Gate C exchange of the live tree cannot carry the keys and payloads that the corrected stage contains.
- **Recommendation: layout A.** Make the `live` role directory the configured `data_dir`. PostgreSQL's data directory becomes the real child `live/pg`, reached through a held descendant pin. This matches most of the ratified text, the D4 restore exchange and the historical fixtures. It needs three small text amendments: a clarification of 0.42 §B1.1/§B3.2, an amendment of R13 r12 §11.1 (and a §10.1 pin), and a clarifying erratum for two capacity r6 rows. The rest is D4 plumbing with no new mechanism.
- **`OWNER_DIR/backup` stays off every allocation.** The E19 transfer entry must classify the instance's configured data directory, not the credential directory. It must not be required to classify the credential directory as protected.
- **`pg_wal` made by `initdb -X`** is a symlink inside a quota scope and holds under every layout. Installed PostgreSQL data must keep `pg_wal` as a real directory and `pg_tblspc` empty. That is a D4 and owner-procedure obligation, not a rule change.

## 1. Bound inputs

Hashes were computed on 20 December 2026. W files are at `ecbbd4f`. The three R files are on R's checked-out branch, because W's branch does not contain them. Their hashes equal the D-208 ratification's bindings.

| File | SHA-256 |
|---|---|
| W `workplans/active/UPMS_Gate_B_Ratified_Package_Round_B1_r5_Claude_Delta_Check_2026-12-20.md` | `40113b099ccfd68cc8cf7f47be9e421cbfb5dcbdaa6585e196f8043e59919be3` |
| W `workplans/active/UPMS_Gate_B_Ratified_Package_Round_B1_r3_r4_Claude_Delta_Check_2026-12-20.md` | `f72abea96cdd753036b1e800c3e2e2467e424ad9f06c6fa6d379176b2b3a5a3a` |
| W `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` (ratified, OD-8) | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| W `workplans/active/UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md` | `cb24d4f9360701151409d53a5530a97a5e45c9dbf2091485d1552255efba7fdc` |
| W `workplans/active/UPMS_Owner_Ratification_Gate_B_Package_2026-12-20.md` | `5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51` |
| W `workplans/active/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md` (ratified) | `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b` |
| W `workplans/active/UPMS_Gate_B_Owner_Tool_Amendment_Draft_r4_2026-12-20.md` (ratified) | `737f851863eeac298e190ea3cf6efbc6f34b11e6927e58dfb2d2dea3bd96e5b5` |
| W `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r8_2026-12-20.md` (ratified) | `2f904b80c6629d5486c8891db1ed442eaebfeafbf5b34e34804f4ddaa7c265eb` |
| W `workplans/active/UPMS_Gate_B_B0c_D3_Entry_Matrix_r4_2026-12-18.md` | `ae80e738a2018afb5e4fe2420094e1eb86c47673cbf8862587170afc842c040e` |
| W `workplans/active/UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r12_2026-12-20.md` (ratified) | `0358bb4cf0e8f7ee0880969bf8159aa5c19bde0f5cab887c926f7193dd2e9733` |
| W `workplans/active/UPMS_Owner_Ratification_Gate_B_R13_Scratch_Scope_r12_2026-12-20.md` | `6bfa80dd8a43203e5cdfb2b788934d9cc1494acc495bb63a4783ab05f28881d6` |
| W `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` (accepted-current) | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| W `workplans/active/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| W `workplans/active/UPMS_Increment_16c_Recovery_Image_D3_0_3_Review_Disposition.md` (ratified with D3 0.3) | `f74e25bd282b4fd8aba7ecaa0ada3803ef4af1fc9646e213e345ef35cad141e2` |
| W `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| W `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| R `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md` (accepted, D-208) | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` |
| R `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_34.md` (accepted-current, D-208) | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| R `workplans/active/UPMS_Owner_Ratification_D207_Package_2026-12-03.md` | `ebaf42714532f18198b534394ca44f55d1fd9afa1869d4b970a19b8209d166f0` |
| R `AGENTS.md` | `af69fa7430787541bcac1d455a9683c01564a4f0a9c57261cbe4ed20fa431f5b` |
| W `src/upms/config.py` | `e8f90f23721bf20a4bb5a4ce9c8ec35f9bfb18f57c7b0a72f9175fb909396b63` |
| W `src/upms/gateb_entry.py` | `e5033e5c8c59571b4bf9c2c3275f7be6465a294b44df210afb24852d6800fe64` |
| W `src/upms/gateb_project_quota.py` | `2b0080ddf42f227b82582ef0bcfccbd2960d9829ceb55b2e644becbffbc7158f` |
| W `ops-draft/upms-luks.sh` | `6a0fe10799b6c65922fb72685ff4f3705db7e407a6c6f717f3ffa2b8eec30c7e` |
| W `src/upms/archive_ops.py` | `52f0958b339234057f513035d2f3701f911a6e967ad70561e5e21d840a70c502` |
| W `src/upms/restore_command.py` | `55cc2e000f6e8afd22e471afc6f1d352e3aeaaf8bfbdad2aa25fb3e8541b7dbd` |
| W `src/upms/daemon.py` | `e02b60fca910e34520d06b67f18ea60d53d95cdd46706b43557021eb529c87f2` |
| W `src/upms/archive.py` | `4e9fc45b70dbb16c008d0b86a1575d344b4a1307880618428aa540eb1da98718` |
| W `src/upms/resources.py` | `0198114517093e90aa9845384cb7c018713af37a58aefbd7e449de6d0c812957` |
| W `src/upms/crypto.py` | `fd89c3545de579f4b68a1e55bc6d818f13ed56cfb0aaf8b73a7feb18f96917a4` |
| W `src/upms/recovery_log.py` | `0583fc543756c9b29e31127178c5f9696f9999d3df4c9b58f9a01cf64cdfe506` |
| W `src/upms/gateb_b3_workload.py` | `d4080d5d2310641191de732dbf91a9511179aa455bf6d0e7d4857ad1d31cf2a7` |
| W `src/upms/gateb_recovery.py` | `42b42b43fcd39f3ae36991d5868c1dbe0c2ea86244fbd167f0142092a9a24e41` |
| W `src/upms/physical_restore.py` | `e75af92d8b5fe47478e2b8fcd539519c3a70b8e1977fae7ddc02d533270b102c` |
| W `src/upms/backup_worker.py` | `fb00988d9025d7ecc6d72528276d79412aa1bc3fd4a0fe52a0bfafa429b373f9` |
| W `src/upms/README.md` | `8e6777e983e3b21bd8bd5d8f148c86a7a82f241ee6d33bf2159af3364ac0cc6a` |

**Authority note.** W's `AGENTS.md` still names core 6.29, D4 0.51 and the profile 0.60 as accepted-current. R's `AGENTS.md` names core 6.34, D4 0.77 and profile 0.60 (D-208). W's tree does not contain D4 0.77, core 6.34 or the D-208 record. I read them from R and checked their hashes. For every D4 clause cited here, 0.51 and 0.77 have the same wording (checked for §16's disk-admission row and §14.5's rclone row). Core 6.34 says nothing about where the data directory, key store or payload store live, or about disk encryption.

## 2. Verified problem statement

### 2.1 The five rules, checked at source

| # | Rule | Where it binds (verified) |
|---|---|---|
| 1 | PGDATA is `data_dir/pg` | `config.py:72–73` (`pg_data_path`), `config.py:137–139` (`Config.pg_data`); also used by `gateb_entry.route` (`gateb_entry.py:752`) |
| 2 | PGDATA is the owner-pinned `live` root | Text: R13 r12 §11.1, lines 408–410 (`source`, `source-config` and `source-clean-*` are born in "`live` (the source data directory)" with `-D .`); 0.42 §B3.2, line 147 ("the pinned source directory"). Code: `gateb_entry._require_configured_live` (`gateb_entry.py:612–618`, `samestat(cfg.pg_data, live pin)`); owner-tool adoption reads `PG_VERSION` and `global/pg_control` at the live root (`upms-luks.sh:2029–2034`, `269–295`); `gateb_b3_workload.PostgresEndpoint` requires the source data path to be the live role path (`gateb_b3_workload.py:224–226`); the stage inventory lists PostgreSQL names at the stage root (`gateb_recovery.py:33–46`) |
| 3 | Any symlink in a live, stage or custody quota scope holds | `gateb_project_quota.py:136–138` (B1 r3); only regular files and directories are admitted (`:139–140`). Text: capacity r6 line 38 ("Hold for ... unsupported links, a mount or alias across roles, external paths") |
| 4 | The instance mount root admits only `lost+found`, `live`, `stage` and `custody` | `upms-luks.sh:2003–2008` |
| 5 | Path-only entries classify the configured target | `gateb_entry.route` adds the data directory and passes the resolved `data_dir/pg` to `_classify` (`gateb_entry.py:748–753`, B1 r5). Text: entry matrix r4 line 82 ("Classify the exact target and transaction before its first effect") |

### 2.2 Why the rules force an off-allocation `data_dir`

I rebuilt the case analysis from the code. It agrees with the r3/r4 check:

- `data_dir = live`: PGDATA is `live/pg`, which is not the live root, so rule 2 refuses. Making it the root needs `pg -> .`, which rule 3 holds.
- `data_dir` = the instance mount root: `pg`, `keys` and the rest would be root entries, which rule 4 holds. The r3/r4 check's v2 probe saw this: "unaccounted setup root content".
- `data_dir` inside stage or custody: reaching the live root needs a symlink in a quota scope, which rule 3 holds.
- `data_dir` off every allocation, with `pg` an alias to the live root: admitted. This is the B1 r4/r5 fixture layout.

So in every admissible installed layout, `data_dir/keys/kms.json` (`config.py:126–127`), `data_dir/objects` (`config.py:130–131`), `data_dir/log` (`config.py:68–69`), `data_dir/archive-staging` (`archive_ops.py:133`), `data_dir/pg.log` (`daemon.py:2375`) and `data_dir/tokenizer` (`refsize.py:40`) sit outside the LUKS instance and outside every hard quota.

### 2.3 Ratified text places that state inside `live`

The delta checks say no ratified text states the intended relation. I found text that does:

| Ratified text | What it says |
|---|---|
| 0.42 §B1.1, line 119 | "`live` (the instance root)". Custody is "outside both exchanged directories". |
| 0.42 §B5.3, line 193 | Bounds on "instance bytes and instance object count (payload files, relations)", with the co-resident footprint on `instance` counting "live, stage, ...". |
| Capacity r6 §2, line 32 (`L`) | The live walk sums blocks "in `live`, including the role directory, PostgreSQL and all its forks, `pg_wal`, keys, local log, payloads and any other admitted live entries. An admitted archive inside `live` contributes here." |
| Capacity r6 §2, line 36 (`P`) | Counts units in "the stopped payload store's committed `objects/<shard>/<unit>` namespace" from the same pinned walk. |
| Capacity r6 §4, line 101 | The corrected-stage writer "includes restored data, WAL, payloads, keys, indexes ... The same tree is live after exchange." |
| Capacity r6 §4, line 102 | An ordinary archive "under live" is counted in `L/N`. |
| Capacity r6 §4, line 232 | Keep "ObjectStore stage-to-publish ... and the live/stage exchange" in one quota domain. |
| B-0d r8 §3, line 63 | "Share a project only for atomic publication inside one tree, including ObjectStore stage-to-final". |
| Owner-tool r4 §2, line 43 | The project scopes include "payload, key/log" writers. |

The D4 code agrees with this reading:
- The ordinary restore exchanges the whole data directory, keys and payloads included, with one `renameat2(RENAME_EXCHANGE)` (`restore_command.py:634–654`).
- The physical-restore stage builds keys and objects under its own data directory (`physical_restore.py:191–198`).
- `_remove_stage` refuses a symlinked `pg` (`restore_command.py:589–591`).
- The fixtures before B1 r4 used `data_dir = live` (r3/r4 check, F-RB1R34-01).

**Finding.** Ratified Gate B text treats `live` as the whole instance data directory (§2.3). R13 r12 §11.1 and the Gate B code treat it as the PostgreSQL data directory (§2.1, rule 2). With rule 1, the two readings meet only through an alias, and rules 3 and 4 hold every alias. This is a contradiction between ratified texts, which AGENTS.md routes as a Serious Challenge rather than a patch. I uphold SC-RB1R34-1 in this sharper form.

One sentence points the other way. Capacity r6 line 12 says "D-127 continues to govern ordinary service with its own 64 GiB data-directory allocation". In context, that sentence separates the small qualification instance from ordinary service sizing. It does not place the data directory off the instance. The same amendment's `L` and `P` rows place it inside.

### 2.4 Consequences of the layout the rules force today

**Encryption at rest.** The profile 0.60 guarantee (D-143, line 42) is application-level. Payloads and protected columns are encrypted per unit, "the host disk is **not** required to be encrypted", and an encrypted volume is "an optional extra layer". Gate B adds, through 0.42 §B0.4 (line 114) and §B2.1 (line 129), that the first profile "admits only a LUKS2-protected instance". Under the forced layout:
- The key store keeps scope keys unwrapped, as hex in a mode-0600 JSON file (`crypto.py:75–121`), on the unencrypted host disk next to the ciphertext payloads.
- The wrapped data keys live in the database, which is on LUKS. But each archive build stages the database part, wrapped key inventory included, in `data_dir/archive-staging` (`archive.py:40–44`; README I-18, line 281). That is the same unencrypted disk. Deleted staging blocks can remain readable there.
- So someone who reads the host disk offline can, after any archive build, recover scope keys, wrapped data keys and ciphertext payloads without the LUKS key. For payload confidentiality the LUKS instance then adds nothing.
- The local log is plaintext canonical JSON with identities, times and access metadata, authenticated by HMAC but not encrypted (`recovery_log.py:3–6`). It is also off LUKS.

This does not break D-143 as written. It does empty Gate B's LUKS-only profile of its purpose for keys, payloads and metadata, and no ratified text accepts that.

**Quota and capacity.**
- None of this state is under a hard ext4 project quota or an exclusive allocation (0.42 §B5.1, line 191).
- The capacity READER walk must count keys, log and payloads "in `live`", and it holds on "external paths" (capacity r6 line 38). Under the forced layout it cannot count them lawfully. Positive READER therefore cannot pass as written. That is a separate realizability failure of the forced layout.

**D4 §16 disk admission under-counts.** `tree_size` walks the data directory with `os.walk` without following links and sums `lstat` sizes (`archive.py:269–281`; used by `resources.Disk.refresh`, `resources.py:36`). With `pg` an alias, the whole PostgreSQL cluster is left out of "the measured size of its data directory" (D4 0.77 §16, line 930). I confirmed this with a two-file walk: a file behind a directory alias is not counted. `statvfs(data_dir)` (`archive.py:347`) then samples the host volume, not the instance allocation.

**Gate C exchange.** The corrected stage contains payloads and keys and "is live after exchange" (capacity r6 line 101). If `live` is only PostgreSQL's directory, one exchange cannot carry the keys and payloads with the database. A crash between two exchanges would leave a database whose wrapped keys and payloads do not match the key store.

## 3. Admissible layouts compared

Four candidates, plus one dismissed:
- **A.** `data_dir` = the `live` role directory, with PGDATA the real child `live/pg`. The live pin moves to `data_dir`, and PostgreSQL launches from a held descendant pin `live/pg`.
- **B.** `data_dir` on its own managed allocation (a new persistent role). PGDATA stays the live root, which needs a new `pg_data` setting (configuration schema 2).
- **C.** `data_dir` off-allocation with stated protection: today's forced layout, with `pg` an alias outside every quota scope.
- **D.** `data_dir` = PGDATA = the live root, with UPMS's own directories inside PostgreSQL's data directory.
- **E (dismissed).** A bind mount of `live` at `data_dir/pg`. 0.42 §B2.2 requires "no mount below" an allocation and "no other mount of the allocation device in the namespace", and capacity r6 line 38 holds "a mount or alias across roles".

| | A | B | C | D |
|---|---|---|---|---|
| **Keys, objects, log, staging at rest** | On LUKS, with the database | On LUKS if the new role is on `instance` | Off LUKS; scope keys unwrapped on the host disk; staging remanence exposes wrapped data keys (§2.4) | On LUKS |
| **Hard quota** | Live project covers everything; `L/N/P` as ratified | A second project; exchange needs two roots | None for keys, objects, log or staging | Live project covers everything |
| **Ratified text changed** | 0.42 §B1.1 and §B3.2 clarified; R13 r12 §11.1 rows and a §10.1 pin; capacity r6 `R`/`H` rows read under `pg` (§4.1) | 0.42 §B1 roles, nonce order, identity and manifest; capacity r6 §2 and §4; owner-tool r4 §2 roles; D4 §17 schema; a multi-root exchange in 0.42 §B1.3 | Capacity r6 §2 (`L`, `P`, external paths), §4 lines 101, 102, 232; B-0d r8 §3; 0.42 §B1.1, §B5.1; a new protection statement; a new Gate C exchange protocol | Config derivation (D4); 0.42 stage inventory; D4 §15 key-copy accounting |
| **Capacity numbers** | Unchanged: r6 already charges keys, log, payloads and `pg_wal` in `L` | New lines for the new role; instance totals re-derived | Instance lines lose keys, log and payloads; D4 §16 must follow the alias | Unchanged |
| **Atomic cutover** | One exchange swaps database, keys and payloads together (as the D4 restore does) | Lost: `renameat2` swaps one pair, so a new two-root commit protocol is needed | Lost for keys and payloads (§2.4) | One exchange |
| **Migration** | Copy the stopped `data_dir` whole into `live`; one configuration revision (§4.3) | Copy into two roles; schema migration | None | Rebuild the cluster around UPMS's directories |
| **Implementation cost** | Moderate path plumbing, no new mechanism (§4.2) | High: new role, new exchange protocol | High: READER walk of external paths, D4 §16 fix, Gate C protocol, protection statement | Moderate code, but pervasive risk |
| **Main risk** | One more pin level, which a same-UID rename could disturb (outside §B0.1's fault model; detected by the pin check) | Split-brain between the two trees after a crash | LUKS profile without its purpose; READER unrealizable | See below |

**Option D's risks.**
- PostgreSQL base backups (D4 §14.3 replica mode) and `physical_restore._promote`'s copy of a source PGDATA (`physical_restore.py:161`) would carry the unwrapped key store and every payload into physical copies. That breaks the D4 §15 key-copy inventory (0.77 line 915).
- `initdb` needs an empty directory.
- PostgreSQL's own default log directory name (`log`) collides with UPMS's `log` directory if the logging collector is ever enabled.

**Rejected:** B (it breaks atomic cutover), C (it voids the LUKS profile, makes READER unrealizable and needs a new exchange protocol) and D (it puts the key store into physical database copies).

## 4. Recommendation: layout A

### 4.1 Minimum amendments to ratified text

| ID | Text | Change |
|---|---|---|
| M1 | 0.42 §B1.1, line 119 | Clarification: "`live` (the instance root: the configured data directory, whose child `pg` is PostgreSQL's data directory); `stage` (the corrected stage, a complete instance data directory of the same form)". |
| M2 | 0.42 §B3.2, line 147 | "The source postmaster's working directory is the pinned PostgreSQL data directory `pg`, a descendant pin of `live`." |
| M3 | R13 r12 §11.1, lines 408–410 | For `source`, `source-config` and `source-clean-*`, the birth cwd becomes "the `pg` descendant pin of `live` (the source data directory)". Relative operands are recomputed from that pin. The §11.1 rule itself, "born in that directory's held pin, with `-D .`", is unchanged. |
| M4 | R13 r12 §10.1 | The live `pg` descendant pin is opened relative to the held live pin with no-follow and directory flags. Its identity is checked, it is held from pre-launch verification until the cluster's cgroup is empty, and the post-launch cwd witness compares against it. |
| M5 | Capacity r6 §2, lines 34–35 (`R`, `H`) | Erratum: `base/<database OID>/` and `global/` are read under `live/pg` and `stage/pg`. `L`, `N` and `P` are unchanged. |

Rules 1, 3, 4 and 5 stay as they are. Rule 2 changes from "PGDATA is the live pin" to "`data_dir` is the live pin, and PGDATA is its `pg` descendant pin". M3 and M4 change normative R13 r12 content (its §§10.1–10.3 and 11 are ratified), so they need the owner's ratification after cross-family review. M1, M2 and M5 are clarifications that remove the contradiction. Nothing in owner-tool r4, B-0d r8, the entry matrix or the D3 0.3 supplement needs to change.

### 4.2 D4 obligations (bind the implementation, change by D4 review)

1. **Entry.**
   - `_require_configured_live` requires `samestat(cfg.data_dir, live pin)` and `samestat(cfg.pg_data, pg descendant pin)`.
   - Keep B1 r5's resolved-PGDATA classification in `route`. It becomes a direct case and stays as defence in depth.
   - Negatives: `data_dir = live` with `pg` a symlink holds; with `pg` missing it refuses; with `pg` a regular file it refuses.
   - Add F-RB1R5-02's P4 case.
2. **Owner tool (`upms-luks.sh:2003–2034`, `269–295`).**
   - Adoption runs the stopped-source checks on `live/pg`.
   - The live root admits a closed name set: `pg`, `keys`, `objects`, `log`, `archive-staging`, `pg.log` and `tokenizer`. After enrollment, Gate B's own reserved names are also admitted. Any other name holds.
   - The existing reserved-residue check stays.
   - Ownership and mode checks extend to the named children.
3. **B-3 launch.** `PostgresEndpoint` (`gateb_b3_workload.py:224–240`) and the helper's role checks (`gateb_b3_helper.py:754`) use the `pg` descendant pin for the source. The post-launch cwd witness compares the process cwd with that pin.
4. **Inventory.** The `gateb_recovery` name sets (`:33–46`, `:288`) move the PostgreSQL names under `pg/` for stage and live. UPMS's own names sit at the root. Copy-name classification is unchanged.
5. **Identity.** The system identifier is read from `pg/global/pg_control` under the descendant pin, in `gateb_host`, `upgrade.py` and the owner tool.
6. **Special files.** The quota walk refuses anything other than regular files and directories (`gateb_project_quota.py:139–140`). So on an enrolled instance, `socket`, `pg_socket_dir`, `owner_dir` and `service_dir` must resolve outside `live`. Add a configuration check that refuses otherwise.
7. **D4 §16 against the hard quota.** On an enrolled instance, `allocation_bytes` must not exceed the live hard block limit, so that the application reserve acts before the kernel quota. On the small qualification instance, the 2 GiB reserve floor will stop nonessential ingestion. That is acceptable while the instance is fenced. Production sizing needs its own capacity amendment (capacity r6 line 12).
8. **PostgreSQL log.** `data_dir/pg.log` (`daemon.py:2375`) is inside `live`. Either charge its growth within the source-postmaster line (capacity r6 line 96) or route the source postmaster's stderr to the supervisor's capture, as 0.42 §B3.2 does for the verification cluster.
9. **Fixtures.**
   - Rebuild the integration and routing fixtures on `data_dir = live` with a real `pg`, and remove the external-alias layout of B1 r4/r5.
   - Restore production operands everywhere, E19 included (§5).
   - Keep F-RB1R34-01's alias negative as a hold case.
10. **Ordinary restore.** The ordinary restore names its stage as a sibling of `data_dir` (`restore_command.py:505–507`). Under layout A that is the instance mount root, which rule 4 holds. It stays refused on an enrolled instance, as an allocation-using launch (entry matrix r4 line 84; rows E08–E11). Any later lawful use must target the `stage` role. Record this as carried.

### 4.3 Migration

No ratified record I found shows an enrolled instance. Installed `setup` and `open` stay held (package ratification "Effect"; R13 r12 ratification "Holds that stay"). So no installed live tree needs migrating. The one-time adoption, as an owner procedure under the owner tool's exclusion, is:

1. Stop the instance cleanly.
2. Copy the whole `data_dir` into `live`. Preserve hard links. Write no sparse files (capacity r6 line 38). Leave no symlinks: `pg_wal` must be real and `pg_tblspc` empty (§6).
3. Change `data_dir` in the configuration file and apply it by `upms config apply`. That makes a new instance configuration revision (D4 §17). PGDATA follows by derivation.
4. Verify a clean `pg_control`, the payload inventory and the key-store digest against the source.
5. Keep the original until verification passes.

### 4.4 Non-goals and reopen triggers

**Non-goals.** No change to the hard-quota mechanism, the nonce protocol, the exchange IDs or the capacity numbers. No production-size Gate B instance.

**Reopen** if:
- a PostgreSQL program is shown to resolve its data directory other than through the birth pin;
- the descendant pin cannot be held through a launch;
- any UPMS writer is found that creates a symlink, socket or FIFO under `data_dir`.

## 5. `OWNER_DIR/backup` and the E19 transfer entry

**Placement.** `OWNER_DIR/backup` holds the cloud target credential `rclone.conf`.
- It stays outside the data directory and off every allocation, on the host disk, in a mode-0700 directory with a mode-0600 file.
- Three accepted texts already require "outside the data directory", and D4 also says never in an archive: D4 0.77 §3, line 121; D4 0.77 §14.5, line 835; profile 0.60 line 144 (D-172). README line 231 repeats it.
- Putting it in `live` would carry the credential into the exchanged tree, the retained original and every forensic copy.
- Custody and scratch admit only their own class of content (0.42 §B3.2).
- Its protection at rest is file permission, as for the owner and service credentials (D4 §4.2). Profile D-143 accepts that.

**E19 classification.**
- Today `backup_worker.start` and `main` classify only `dirname(config)` (`backup_worker.py:98–100`, `240–241`). That fails open when the credential directory is off-allocation (F-RB1R5-01, probe P11).
- The entry matrix makes the transfer "an allocation-using launch" of the enrolled instance (r4 line 84, row E19). So the classification target is the instance, not the credential directory.

Requirement:
- The daemon passes the production-derived instance data directory (`cfg.data_dir`, scope `data_dir=`) to the worker's admission. The worker classifies that data directory and its PGDATA, in addition to `dirname(config)`.
- Under layout A this classifies as `live` and refuses on a closed switch, which is the intended E19 result. Under layout C the r5 PGDATA classification gives the same refusal.
- E19 must **not** require `OWNER_DIR/backup` to classify as protected. It should classify as unmanaged. If it ever resolves into an allocation, it classifies as protected and refuses, which is safe.
- `restore_command._transfer` (`:312`) reaches the same file and needs the same operand rule.

## 6. The `pg_wal` case (`initdb -X`) and tablespaces

- `initdb -X` makes `pg_wal` a symlink inside PGDATA. PGDATA lies inside a quota scope in every admissible layout: the live root today, `live/pg` under A. So the adoption walk holds it (`gateb_project_quota.py:137–138`), and the READER walk holds it as an unsupported link to an external path (capacity r6 line 38). Its WAL would also sit outside LUKS and outside the quota.
- `upms init` (README I-72) never passes `-X` or `--waldir`. No `src/` call does. The `-X` at `restore_command.py:167` is `psql`'s "no startup file" flag.
- **Requirement:** installed PostgreSQL data keeps `pg_wal` as a real directory and `pg_tblspc` empty. Capacity r6 already holds external tablespaces, and the stage inventory requires an empty `pg_tblspc` (`gateb_recovery.py`).
- An existing cluster made with `-X` is converted before adoption: stop it cleanly, move the WAL segments into a real `pg_wal`, start it, verify, stop it.
- **Witness:** a fixture with a `pg_wal` symlink holds adoption with the quota-scope symlink reason, and holds READER.
- No rule change is needed. The r5 report's carried constraint is then met: "the configured target used by path-only entries must classify as the protected allocation".

## 7. Other findings

- **F-LAYOUT-01 · High · D3 contradiction (SC-RB1R34-1 upheld).** §2.3. Route to the D3 owner of the Gate B allocations layout, which here is the owner after cross-family review.
- **F-LAYOUT-02 · Medium · D4 §16 measurement.** §2.4. `tree_size` does not follow the `pg` alias, so under the current fixture layout disk admission leaves out the database. Layout A removes the cause. If C were chosen, this would be a D4 blocker.
- **F-LAYOUT-03 · Medium · profile 0.60 KMS row against the code.**
  - Profile 0.60 line 96 (archive mode, D-163) describes "a file-based key store ... holding scope keys and the log key wrapped under a host key in a file of mode 0600 outside the data directory". The row's status is "Proposed for archive mode".
  - The code keeps scope keys unwrapped, as hex, at `data_dir/keys/kms.json` (`crypto.py:107–121`, `config.py:126–127`), and has no host key.
  - Capacity r6, ratified later as a profile 0.60 amendment, charges "keys" inside `live`.
  - I found no review record of this gap. Route to the profile and D4 owners. It does not block the layout choice.
- **F-LAYOUT-04 · Low · authority index drift.** W's `AGENTS.md` names older accepted texts than R's (§1). The next W change to `AGENTS.md` should align them.

## 8. Owner questions

1. **Layout.** Adopt layout A, with amendments M1–M5 and the §4.2 obligations? *Recommended: yes.* Layouts B, C and D each break atomic cutover, the LUKS profile's purpose or the key-copy accounting.
2. **Credential directory and E19.** Keep `OWNER_DIR` (with `backup/`) off every allocation, and make E19 classify the instance's configured data directory rather than the credential directory? *Recommended: yes.*
3. **Key store.** Keep the key store at `data_dir/keys` inside `live`, and send the profile KMS row's "host key, outside the data directory" wording (F-LAYOUT-03) to the profile and D4 owners as a separate item? *Recommended: yes.*

## 9. Realized-record statement (SSDP O1)

None material. This is storage, security and deployment architecture for the memory service. It produces, changes and exposes no scientific results, analyses or retained realized records. Product inspectability surfaces: none. The installed placement of the recovery log and payload store changes only their storage protection, not what is retained or exposed.

## 10. Author's scope

**Examined.**
- Both delta checks.
- 0.42 §§B0–B5 and B9, with its ratification record.
- The 20 December package ratification.
- Capacity r6 §§1, 2 and 4.
- Owner-tool r4 §2.
- B-0d r8 §3.
- Entry matrix r4, lines 78–120.
- R13 r12 §§2, 10–11 and its ratification record.
- Profile 0.60 rows on encryption at rest, KMS, capacity and backup.
- D4 0.77 §§3, 14.5, 15, 16, 17 and 23 (with spot checks against D4 0.51).
- A keyword scan of core 6.34.
- The D3 0.3 disposition.
- The code sites cited above.

**Not examined.**
- Real kernel, ext4 or LUKS behaviour.
- Installed paths and the pilot's actual installed `data_dir` location.
- The B-3 glue r8 and R13 socket-sidecar r5 texts beyond keyword scans.
- The full R13 r12 D4 body.
- Whether `upgrade_capture.py` reads keys, log and payloads by `cfg` paths throughout.

**Runs.** One negligible probe of `os.walk` semantics (§2.4) in the sandbox temporary directory. No test suites, no owner tool and no privileged commands.

**Independence.** I am a Claude agent. I wrote neither delta check. The integrating session that asked for this proposal is also Claude. Cross-family review by GPT-6.2 Sol is required before the owner decides.
