# UPMS Gate B: B-2 revision 2 delta and B-4 (partial) cross-family review

**Reviewer** Claude (Anthropic, Opus 5.5, AI). Cross-family review of work by GPT-6.2 Sol (OpenAI).
**Date** 18 December 2026 · **Protocol** SSDP 7.2.1 · **Worktree HEAD** `9d7729f`, uncommitted diff.
**Status** Review record. It is evidence, not acceptance. Owner decisions stay with the owner. R is the repository root.

## Bound inputs

| Path relative to R | SHA-256 |
|---|---|
| `src/upms/gateb_nonce.py` | `ce92b7f879ba42af7d0a9cc65a18412aef8965c99d862a93c43704ac1cd473e8` |
| `src/upms/gateb_recovery.py` | `8d02bb6469fbe2c9c599e52267079d80d9cdd9059c1eb00c500f7406f73b13d5` |
| `tests/test_gateb_nonce.py` | `0ef2a7cc18456e6b9b5761a15c56afa1d69b025e6bb0911d2a616a76b64afc58` |
| `tests/test_gateb_recovery.py` | `e3d4eb2abda31b1f977caf8d8558c9d9949babf2e83cd3f165271c810e11efe7` |
| `src/upms/restore_command.py` | `d0549b8111191a42ebcc8d5e190b29c13291f6a2e62fa9e946a91e81cf375e32` |
| `tests/test_restore_assembly.py` | `d481fd8b0dbf5df646115d8ba4da0b8464c95faa5d542097a33a997a5df9b3b1` |
| `tests/test_gateb_routing.py` | `b2aa1be673aa7732486fd6c6948cc118906c356685c6e4be77bd95e4db2919ff` |
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r6_2026-12-18.md` | `0ded9d56ca201496ffd905a4f3bcaede6dfb5d1f7eb8818f69e76b539739e933` |
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r5_2026-12-18.md` | `2d77931c08ae8df01227333eb48d5dbbcffab9675612fbd7f7a81a0f887d2471` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r3_2026-12-18.md` | `bc336abbe9476270a8791cf525078041d8cb339a466ab67a1077a161b35cfc1c` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r2_2026-12-18.md` | `db51dffa1fca936802a5d76a0c049311f1ceb6aad3d2ba75f3f08094b8558d0f` |
| `workplans/active/UPMS_Gate_B_B2_Implementation_Report_r2_2026-12-18.md` | `ea8b61a2acc21746a1757c19f0113fbd3dac57697129bf6f5172428d48f902bd` |
| `workplans/active/UPMS_Gate_B_B4_Implementation_Report_2026-12-18.md` | `d8457d2cf828685731b8a96cb927c398926195b66ad9bded8db563c5ccb7b0b4` |
| `workplans/active/UPMS_Gate_B_B2_Claude_Review_2026-12-18.md` | `d38a0152e45667572f96971f3e983eae74128acbbfc1ab221ca0b14fbd90fd10` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md` | `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4` |
| `workplans/active/UPMS_Gate_B_B0c_D1_Operation_Contracts_r3_2026-12-18.md` | `9444d361ceb4ce799695aa8193d06856703358ac8668140e598998ecad053f3a` |
| `workplans/active/UPMS_Gate_B_B0c_D3_Entry_Matrix_r4_2026-12-18.md` | `ae80e738a2018afb5e4fe2420094e1eb86c47673cbf8862587170afc842c040e` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `ops-draft/upms-luks.sh` (B-0b, unchanged) | `a04634359995ff34f6477dadd99a84d9af089b0b1639ad72938e4b49fc7a3c9f` |
| `src/upms/gateb_adapter.py` (unchanged) | `31a0beb59cb639893eaa11b24821d0b1e69f3a701a7167eee9f748ca7d66c4c8` |
| `src/upms/gateb_host.py` (unchanged) | `9a29cc6b7f33efb33c83f012453a6230bd4cdcd83629aabe9ebff01cdebbe46b` |
| `src/upms/gateb_protocol.py` (normative model) | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |

- The model hash starts `7b1cad41`, and the model has no working-tree diff. It is untouched.
- Every hash in both of Sol's reports matches the bytes I read.
- The B-0b owner tool, adapter and host reader have no working-tree diff.

---

# Part 1: B-2 revision 2 delta

## 1.1 Verdict

**PASS with repairs. The repairs are test-only; no code change is needed.**

- MJ-1 is resolved. I reproduced positive absence on a lawfully populated root after full registration of all six roles (§1.4).
- MN-1, MN-2 and MN-5 are repaired in code. MN-3's survivors are all killed. MN-4 and the SC-1 erratum are recorded in Sol's report.
- New text duties in T-5 have no tests. Four of my mutants survive (§1.6):
  - the empty `lost+found` and empty `pg_tblspc` rule;
  - the expected object type;
  - the exactness of the closed list.
- The code implements those duties correctly; my scratch test kills all four mutants. Adding the tests (MN-A) closes the exit. A diff check and a rerun are enough; no further review round is needed.

## 1.2 Text verdicts

**R13 r5 → r6: accepted.** **Producer Contracts r2 → r3: accepted.**

The diff contains only these changes:
- the status line and the change map;
- SC-3:
  - three new grammar rows: stem `.verify` (directory) in `scratch:verify`, `.stage` (directory) in `stage`, `.diag` (regular file) in `scratch:diag`;
  - the INVENTORY-binding sentences;
  - "The writers may not supply alternate basenames";
  - Producer Contracts §3's "Bind every path … Do not accept another path from the writer";
- T-5: the frozen nonce names `.upms-nonce` and `.upms-nonce.tmp`, the per-root table, and the `lost+found` paragraph.

Nothing else changed.

**Name-by-name check against the code** (`gateb_recovery.py:17–43`, `gateb_nonce.py:107–112`):

| R13 r6 entry | Code | Result |
|---|---|---|
| Nonce final and temporary, all six roles | `NONCE_NAMES`. The publisher requires exactly these names (`gateb_nonce.py:111`). The inventory excludes them in every inventory root. | Match |
| Custody: `authority`, `journal` (regular) | `_NON_COPY["custody"]`, regular | Match |
| Stage: `marker`, plus 6 PostgreSQL files (regular) and 17 directories, `pg_tblspc` empty | `_NON_COPY["stage"]`. Empty is enforced for `pg_tblspc` (line 224). | Match. A real PostgreSQL 16.15 `initdb` here produced exactly these 17 directories and 5 files; `postmaster.opts` appears at first start. |
| Scratch ×3: empty `lost+found` (directory) | `_NON_COPY[scratch]`. Owner is root or the service uid; emptiness is enforced. | Match |
| Live: nonce only, publisher only | Live is not an inventory root (`_ROOTS`). | Match |
| Grammar: `.verify`, `.stage`, `.diag` with type and root | `_FORMS` | Match |
| "Every other name holds" | `_classify` raises `recovery_copy_name_unclassifiable` | Holds (§1.4) |

**Does deriving the names need a model round? No.**
- The model's INVENTORY append is `_append(state, "inventory", attempt, head.digest, _bound(history))` (model 2097–2101). Its envelope carries the attempt ordinal, and its data carries the prepared digest and the bound generation tuple.
- The owner line gives the tag. The fixed suffix and role give the basename. The bound generation gives the scratch root, and the pinned instance gives stage and custody.
- No model field is read or added. Destination copies stay out of `project()` (custody view only), so the model's inputs are unchanged.

**Erratum candidate (not blocking).**
- The stage list omits PostgreSQL's own crash residue, `postmaster.pid`.
- After a crash with a running stage cluster, the producer holds until the file is removed. This fails closed, but it is a liveness cost on the recovery path where inventory is most needed.
- Route to the R13 owner: either add `postmaster.pid` (regular, exact) to the stage list, or state the hold as intended.
- `backup_label`, `standby.signal` and `log/` are correctly unlisted. The stage is built by `initdb` plus a logical load (`restore_command.py:130`).

## 1.3 Repair table

| Item | Claimed repair | Verified | Evidence |
|---|---|---|---|
| MJ-1 / T-5 | Closed per-root non-copy list | Yes | §1.4 reproduction. Mutants T2 and T3 are killed. |
| SC-3 | Deterministic destination names | Yes | `prospective_copies` takes no names. `_check_obligation` refuses any non-grammar, foreign or nonce name (killed C18-eq). A `.verify` residue with no obligation is discovered with its ordinal (§1.4). |
| MN-1 | Nonce names disjoint from reserved grammars | Yes | `gateb_nonce.py:108–112`; `test_nonce_rejects_reserved_recovery_and_projection_names`. The equality to `NONCE_NAMES` makes the reserved-name test redundant but harmless. |
| MN-2 | Stage and custody pins tied to the observation | Yes | `gateb_recovery.py:193–196`. Mutant MN2 is killed. |
| MN-3 | Tests for C03–C06 and C18–C23 | Yes | All 10 re-applied survivors are killed (§1.6). |
| MN-4 | Weak ratings and the SC-1 erratum | Yes | Report r2, rows MN-4 and SC-1 |
| MN-5 | Nonce bytes from the plan, compared with the intent | Code yes, test no | `gateb_nonce.py:190–192`. Mutant MN5 survives. The adapter's `validate` and 11i make a divergent plan unreachable without forging a step, so this is defence in depth. Recorded as Note N-B. |

## 1.4 Reproductions

The scratch module subclasses `NonceFixture` and uses the real adapter, ledger, projections and nonce I/O. It drives every nonce operation through `reconcile_one` until the model reports `settled_protocol_state`, with all six roles `MARK_REGISTERED`. It then fills the roots:
- a real PostgreSQL 16 `initdb` cluster copied into `stage`, plus `postmaster.opts`;
- an empty `lost+found` in each scratch root.

Results:
- The populated roots are live `.upms-nonce`; stage nonce, `marker` and the cluster; custody nonce, `authority` and `journal`; each scratch nonce and `lost+found`. **`observe_inventory` returns `present == ()` and no unknown.** With the derived obligations for attempt 1, it returns `present == ()` and all 7 obligations.
- A stem `.verify` directory with no obligation is discovered as attempt 1. SC-3 is closed.
- **Unknown names still hold** (`name_unclassifiable`): `postmaster.pid`, `backup_label` and `log/` in stage; `marker` and `Authority` in custody; `lost+found2` in diag.
- A nonempty `lost+found` or `pg_tblspc` holds. A directory at `postmaster.opts` holds (`unreadable`). A `lost+found` at mode 0 holds (`unreadable`). Restoring the readable state gives absence again.

## 1.5 Tests

| Run | Result |
|---|---|
| Required: `tests.test_gateb_nonce tests.test_gateb_recovery tests.test_gateb_b2_classifiers tests.test_gateb_adapter tests.test_gateb_ledger` | **112 passed** (27.8 s) |
| Plus `tests.test_gateb_classifiers` (Sol's 118) | 6 passed; 118 in total, matching Sol |
| Mutation control (the three B-2 modules on the scratch copy) | 49 passed |
| Scratch reproduction (§1.4) | Passed |

## 1.6 Mutants

Each mutant is one change in a scratch copy, run against the three B-2 modules (49 tests).

| ID | Guard weakened | Result | Killing test |
|---|---|---|---|
| C03 | Publisher check that the session equals the plan's | Killed | `test_nonce_rechecks_descriptor_session_between_validation_and_effect` |
| C04 | `writer.check()` before the effect | Killed | `test_nonce_writer_lost_before_effect_holds_and_can_retry` |
| C05 | Endpoint locks need not be exclusive | Killed | `test_W44a_requires_exclusive_live_endpoint_locks` |
| C06 | Ordinal admits leading zeros | Killed | `test_W44a_leading_zero_ordinal_holds` |
| C18-eq | `_check_obligation` bypassed | Killed | `test_W44b_destinations_are_deterministic_and_reject_other_paths` |
| C19 | Scratch observation need not match its pin | Killed | `test_W44a_checks_persistent_and_scratch_observation_inodes` |
| C20 | Foreign final accepted by `verify_partial_alias` | Killed | `test_W46a_W46b_…` |
| C21 | Sync receipt not bound to file stamps | Killed | `test_W04e_same_bytes_new_temporary_inode_requires_resync` |
| C22 | Nonce read stability check | Killed | `test_nonce_rejects_object_change_during_read` |
| C23 | Endpoint lock liveness recheck | Killed | `test_W44a_released_endpoint_lock_holds_under_live_lifecycle` |
| MN2 | Persistent pin cross-check | Killed | `test_W44a_checks_persistent_and_scratch_observation_inodes` |
| MN5 | Nonce from the intent row, not the plan | **Survived** | Note N-B |
| **T1a** (widen) | Add `postmaster.pid` to the stage list | **Survived** | MN-A |
| T1b (widen, invalid) | Override of the custody entry; not a pure widening, so not counted | Killed by artifact | Superseded by T1c |
| **T1c** (widen) | Add `lost+found` to custody | **Survived** | MN-A (my scratch test does not kill it either) |
| **T2** (non-exact) | Prefix match on non-copy names | Killed | `test_W44a_populated_root_…` (`.upms-nonce.tmp.extra`) |
| **T3** (no root check) | Union of all roots' lists | Killed | same (`base` in custody, `authority` in stage, `marker` in diag) |
| T4 | Drop the empty check | **Survived** | MN-A (killed by my scratch test) |
| T5 | Drop the object-type check | **Survived** | MN-A (killed by my scratch test) |

- **MN-A (Minor, test-only).** Add tests to `tests/test_gateb_recovery.py`:
  - nonempty `lost+found` (each scratch root) and nonempty `pg_tblspc` hold;
  - a wrong object type at an excluded name holds, for example a directory at `postmaster.opts` or a file at `base`;
  - near-miss names per root hold: `postmaster.pid` in stage, `lost+found` in custody and stage;
  - or one assertion that `NONCE_NAMES` and `_NON_COPY` equal the R13 r6 table literally.
- **Earlier survivors:** all 10 re-applied are now killed. **My T-5 mutants:** 3 requested (T1, T2, T3) plus 2 extra (T4, T5); T2 and T3 are killed, and T1a, T1c, T4 and T5 survive.

## 1.7 W44a remainder (root-owned `lost+found`)

**It does not block B-2's exit. It is a held remainder under R14, but it needs a B-0b fix before M composes the producer, and at the latest before L1.**

- **Allocation.** Candidate 14 §3 makes B-2's exit isolated and unenrolled. D4 r3 W44a reads "B-2 producer; M composed", with the real path held to B-5b/L3.
- **Real-host behavior.** `mkfs.ext4` creates `lost+found` as root:root 0700. The owner tool only chowns the mount root (`upms-luks.sh:1183`). Its own `check_setup_roots` *requires* `lost+found` to be owned by the euid (root) with no group or other access (`upms-luks.sh:1704–1706`). The service account can therefore never list it, and `observe_inventory` holds on every real scratch root.
- **The fixture masks this.** The owner stub creates `lost+found` 0700 under the test uid (`tests/test_gateb_owner.py:143`). In the fixture, owner and supervisor share that uid. M's composed W44a positive would therefore pass in a fixture where the real host always holds.
- **Fix (B-0b revision with a Claude check; no R13 change, since T-5 already accepts a root- or service-owned empty `lost+found`):**
  - in `make_mapping` for scratch, chown `lost+found` to the service account at 0700, or remove it after format;
  - adapt `check_setup_roots` and the teardown scope to match;
  - make the stub mirror real ownership.
- **Safe to remove.** Scratch generations are plain-ephemeral and never fsck'd after format, so removing or re-owning the directory loses nothing.

---

# Part 2: B-4

## 2.1 Judgments on Sol's three possible SERIOUS CHALLENGEs

### SC-1 · Existing-source enrollment: **(b) local fixes within current authority. Not a model round, D3 change or owner decision.** Two parts.

**1a. The empty-scope requirement is not mandated by the bound text. It is a B-0b over-restriction, copied from the §B7.5 teardown rule.**

What the bound text requires for first authorization:
- **0.42 §B6.1 (line 199):** "First enrollment requires a positive owner authorization record for that instance and a provisioned empty ledger slot". §B6.3's enrollment bullet (line 235) says the same. Neither says the allocations must be empty.
- **D1 r3 FIRST (row 89):** "proves known absence with provisioned empty slot and actual S projections/ledger".
- **D1 r3 ENROLL (row 118):** "matching pending line, FIRST, clean ready set, known empty and no unresolved taint/request/attempt residue". Read with row 69, "known empty" is the known-empty *slot*.
- **Producer Contracts r3 FIRST (line 93):** "independently provisioned empty slot and observed clean initial prefix".
- **D2 r2 (line 56):** "external provisioned empty slot".
- **D3 r4 E35 enrollment (line 129):** first effect "Pending line publication"; refusal only on a closed switch.
- **Model AUTHORIZE (1942–1957) and ENROLL (1964–1972):** no enrollment, an empty ledger, host and persistent readiness, no authority, journal, stage marker or retained intent, no requests, no unresolved taint. Nothing about directory contents.

Where the empty-scope rule comes from:
- The owner tool's "only what setup created" rule is §B7.5's never-enrolled teardown scope. 0.42 line 251 reads: "every exposed allocation root containing only what setup created and no registration nonce".
- `first_scope()` reuses `check_setup_roots()` (`upms-luks.sh:1563–1566, 1667–1716`) for AUTHORIZE and for the ACTIVATE recheck.

It also contradicts the reviewed B-0c sequence:
- **D5 r2 M row (line 58):** "actual O AUTHORIZE, S ENROLL and O activation … Using E23, append real PREPARE".
- **D4 r3 W12/E23 (line 149):** the "Real CLI" PREPARE.
- The real CLI pins a stopped cluster (`upgrade.py:209–221`). Before B-0d, no cluster can be created or started on an enrolled instance (1b). The cluster must therefore exist at AUTHORIZE, and `first_scope()` refuses it. **D5's M sequence is unrealizable with B-0b as written.**

**1b. Sol is right about the status helpers.**
- 0.42 §B3.2 (line 145): "The children rule above governs every child the supervisor starts while an instance is enrolled: readers, decompressor, verification cluster, diagnostic and status tools, and the source postmaster".
- The B-0d gate (line 167) refuses any transaction that would "launch an allocation-using child" on an enrolled instance.
- `pg_ctl status` and `pg_controldata` read the live allocation, so on an enrolled instance they are gated children. So are `initdb` and the postmaster (D3 E01: "Refuse enrolled before either sweep or pg_start").
- Therefore:
  - **enrolling first and then initializing PostgreSQL is not lawful before B-0d**;
  - the PREPARE stopped-source proof (D1 r3 PREPARE check: "S verifies stopped source…") needs a producer that launches no child.

**Lawful route under current authority (recommended).** Initialize before enrollment, and narrow the first scope:

1. **B-0b revision (owner tool; Sol may not edit it in B-4; Claude check).** Replace `first_scope()` for AUTHORIZE and ACTIVATE with a FIRST-specific check:
   - stage and custody stay empty at their setup inodes, as now;
   - live may contain a PostgreSQL 16 cluster at its setup inode, with no `.upms-nonce*`, no `authority`/`journal`/`marker`, no `.upms-b1-*` and no recovery-copy names (`check_copy_names` already exists);
   - the owner measures the cluster stopped without a supervisor child: root reads `postmaster.pid` absence or staleness, and checks that no process has its cwd or open descriptors in the allocation.
   - The FIRST-specific scope and its stopped-source evidence keep §B3.2's containment premise sound: no allocation-using process may predate enrollment outside `upms-alloc`.
   - Keep `check_setup_roots()` unchanged for §B7.5 teardown.
2. **B-0c text revision (D2 owner producers FIRST row, and Producer Contracts PREPARE; Claude diff check).** State that:
   - O's FIRST evidence includes measured stopped-source state;
   - S's PREPARE stopped-source and identity producer runs in-process. It reads `global/pg_control` with CRC32C validation for the system identifier and `DB_SHUTDOWNED`, observes `postmaster.pid` absence, and holds the endpoint and lifecycle exclusions. On an enrolled target it never invokes `pg_ctl` or `pg_controldata`.
3. **Code.** The S producer belongs at the E23 route (B-4 enrollment path) or B-5a (the Gate B row up to the launch boundary). Until it exists, E23 on an enrolled target refuses `stopped_source_unproved` with classifier credit. It must never fall back to the legacy helpers.

**How M and L1 are then reached.**
- **M:** owner setup, then a fixture `initdb` on the still-unenrolled live (legacy, lawful), then stop, then AUTHORIZE, ENROLL, ACTIVATE, then E23 PREPARE with the in-process producer.
- **L1:** the same order. The operator runs `upms init` on the unenrolled setup and stops it before AUTHORIZE.
- **0.42 §B2.6** (line 134, "an already admitted LUKS2 instance with its existing host-managed unlock") is about unlock authority. The route keeps it.

**Owner note, no decision needed.** Only if the owner rejects the narrowed first scope does this become (c). Draft question for that case:

> "Gate B enrollment currently requires empty instance roots, and ratified §B3.2 forbids starting PostgreSQL tools on an enrolled instance before B-0d. Choose one:
> - **(A, recommended)** Enroll an instance whose live already holds a stopped PostgreSQL cluster. The owner tool's first-enrollment check admits that cluster and nothing else. The supervisor proves it stopped without launching tools. No ratified text changes.
> - **(B)** Keep empty-root enrollment, and amend §B3.2 with a carve-out allowing `initdb` and one server start on an enrolled, never-prepared instance before B-0d.
> - **(C)** Keep both, and defer E23's positive and L1's prepared route to the successor workplan."

### SC-2 · Socket-only target binding: **(a) for target classification; (b) for one real residual in the exclusion key. No missing D3 binding.**

**Target classification reuses existing bindings.**
- **The bound text already gives the obligations.**
  - D3 r4 E10 (line 97): "verify independent configuration/endpoint/paths/custody before sweep. Target cannot alias source allocation or either enrolled slot".
  - E19 (line 106): "On direct child entry refuse before its first allocation use or sweep".
  - 0.42 §B6.1 (line 199): entries "discover the ledger from the manifest by the instance's stable identity, never from the allocation being examined".
- **What is measurable now.**
  - In this profile there is exactly one owner instance per host: `read_owner_records` requires one `instance.tsv` line (`gateb_owner_records.py:168–190`), and the owner tool's names are fixed.
  - Its allocations are measured by the host reader under §B2.2: the FS UUID by ioctl on a held descriptor, and the R13 `Directory.object_id`.
  - An entry can therefore classify any path it will touch (config `pg_data`, `data_dir`, test root, staging, the transfer child's private config directory) by opening it, or its deepest existing ancestor, and comparing filesystem and inode with the measured allocations:
    - inside an enrolled allocation, or anywhere on the instance filesystem: enrolled target;
    - on another filesystem: not enrolled.
- **The endpoint-to-data binding already exists for served clusters.** `_service_cluster_running` refuses when `pg_listening_socket(cfg) != cfg.pg_socket_dir` (`daemon.py:2438–2444`), and §B3.2 already names the `postmaster.pid` plus `/proc/<pid>/cwd` check.
- **Socket-only effects need no independent binding at the caller.** The receiving daemon's own config-bound admission gates them: E27–E30 handlers, including `restore_prepare_live`.
- **E10 concrete rule.**
  - For a fresh target (`data_dir` absent), a busy target endpoint means another instance serves it, so the target aliases. On an enrolled host, refuse before `_stop_live` (`restore_command.py:744`). The legacy code would otherwise RPC-stop whatever serves `cfg.socket`.
  - A target path on the instance filesystem refuses.
  - The positive (L3) proceeds only on a measured different filesystem with its own launched postmaster.
- **E19 direct child.** Classify the private config directory and scratch as above. Its only allocation use is the snapshot sweep (`backup_worker.py:239–241`). If the classification is unprovable on an enrolled host, refuse.

**Residual (b): the exclusion key is per-config, not per-enrolled-instance.**
- R13 and D6 key the S namespace exclusion on `cfg.socket` (`.cutover` and `.lease`; `daemon.py:2448–2462`; `gateb_recovery.py:115–120`). Nothing binds the enrolled instance to one endpoint.
- Consequence: two configs (operator error, which is in the §B0.2 fault model) with the same `pg_data` and different sockets form two exclusion domains. The ledger writer lease is instance-bound, so ledger appends stay serialized. The inventory's "namespace exclusion" and later copy writers are not.
- **Fix (B-0c R13/D6 text revision with a Claude diff check, or folded into B-0d's lock design):** every S entry on an enrolled target also takes an instance-keyed lock derived from the owner's stable identity, under the one lock protocol (0.42 §B3.2 req. 3).
- No model field and no D3 change. It is needed before M composes multi-entry exclusion, and before B-5b writers.

### SC-3 · Formatter directory and the W20 feature bit

- **`lost+found`: (b).** This is the B-0b owner-tool fix in §1.7. R13 T-5 already says an unreadable `lost+found` holds, and the code does. It blocks the real-host W44a positive, not B-4 routing. Fix it before M (fixture realism) and at the latest before L1.
- **W20 `metadata_csum`: (a) not a defect.**
  - 0.42 §B1.4 (line 122) assigns the measurement to the owner: "`metadata_csum` measured by the owner on the exact verified device".
  - R13 carries it as the `cur` row flag.
  - The owner measures it with `dumpe2fs -h` on the exact mapper, bound to the FS UUID, on every `make_mapping` (`upms-luks.sh:1187–1192`). B-0b tests cover it (`tests/test_gateb_owner.py:728–729`).
  - The unprivileged supervisor cannot read the superblock. It binds the row to its descriptor by the FS UUID ioctl, and refuses a `no` flag (Sol's R19).
  - Optional D4 W20 wording erratum: "measured by O at open; consumed by S from the current `cur` row".

## 2.2 Verdict on what was delivered

**PASS with repairs for the delivered code, which is the test-restore admission fix. The B-4 exit is not met:** routing of the D3 entries is not delivered.

- **Admission is correct.**
  - The scratch branch now checks the launch record, journal and custody records under `.cutover` before `_test_work` creates the root, sweeps or makes a job (`restore_command.py:839–845`).
  - The direct `--restore-job` child reaches the same check.
  - A killed job is kept until the next admitted sweep.
- **The legacy change is intended** (candidate 14 B-4: "the test-restore admission fix"). A test restore now refuses while maintenance is pending, and while an upgrade or ordinary restore holds `.cutover` (`instance_running`). Daemon startup holds `.cutover` only at startup (`daemon.py:2561–2566`), so test restores beside a serving daemon still work.
- **One liveness regression** (F-1).

## 2.3 Findings

| ID | Severity | Where | Finding | Fix |
|---|---|---|---|---|
| F-1 | Minor | `src/upms/restore_command.py:839–842` with `:825` | `_test_work` takes the test-job lock *blocking* while `.cutover` is held. A second test restore that queues behind a running job holds `.cutover` for the whole first job. Meanwhile daemon startup (E01–E04) refuses `instance_running`, upgrade refuses `instance_busy` and ordinary restore refuses. Reproduced with a scratch test; HEAD does not show it. No safety loss. | Take the test lock non-blocking inside the cutover window and refuse busy. Or take it blocking *before* `.cutover`, then take `.cutover` non-blocking (deadlock-free, since daemon startup takes the test lock non-blocking). Add a test. |
| F-2 | Minor | `src/upms/restore_command.py:738–744` | Fresh distinct target (E10) with a busy endpoint calls `_stop_live` against whatever serves `cfg.socket`. | B-4 E10 routing: on an enrolled host, refuse before `_stop_live` when `data_dir` is absent (SC-2). |
| F-3 | Major (exit) | B-4 report routing ledger | Almost every entry is "held" on the three SCs, but none of them blocks routing as refusal or as classification (§2.4). | B-4 r2 routes as in §2.4. |
| F-4 | Minor | `tests/test_gateb_owner.py:143`, `ops-draft/upms-luks.sh:1183, 1704–1706` | The fixture `lost+found` is readable by S; the real one is not (§1.7). | B-0b revision (§1.7) |
| F-5 | Minor | `ops-draft/upms-luks.sh:1563–1566` | `first_scope()` refuses a stopped live cluster, so D5 r2's M sequence is unrealizable (SC-1a). | B-0b revision (SC-1, step 1) |
| F-6 | Minor | R13 r6 / D6 r2 | The exclusion key is per-config (SC-2 residual). | B-0c text revision or B-0d lock design |
| N-A | Note | `tests/test_restore_assembly.py:164` | The test proves the sweep runs under `.cutover`, and that `.cutover` is free in the body, through a patched `_sweep_test_jobs`. That is adequate. | — |

## 2.4 Routing plan: what can proceed now

**Shared composition (can be built now).**

1. Read owner records under the lifecycle shared acquisition, through the R13 reader and switch.
2. Classify the entry's target paths against the measured instance allocations (SC-2).
3. On an unenrolled or out-of-profile target, take the legacy path unchanged.
4. On an enrolled target, use the host reader for readiness (W11, W20) and then `adapter.ordinary(Target)` or `begin`.
5. Refuse every allocation-using launch or protected prefix before its first effect. This includes sweeps and the `.cutover`-window checks, which are already in place for E08–E15 and E34.

**Can route now, at the isolated exit with classifier credit for enrollment-dependent cases:**
- **Config-bound targets, unaffected by any SC:** daemon startup and serving E01–E05; worker E06–E07; in-place and shared restore E08, E09 and E11–E15; maintenance, deletion and keys E16–E18 and E20–E22; supervised-upgrade refusals and prefix classification E24–E26 (handle both the `Reconciliation` and legacy launch-record returns at E24); the restore and backup RPC and handlers E27–E33; E34 parent and child.
- **S ENROLL wiring** (`begin(ENROLL)` against a pending line). W10's real M enrollment on empty roots is reachable even under B-0b as written.
- **Production wiring of the host reader** at ordinary entry (W11, W20).

**Can route now as refusal only; the positive is blocked:**
- **E23 fresh PREPARE:** route through `begin(PREPARE)`. On an enrolled target, refuse `stopped_source_unproved` until the in-process producer exists. Never call `pg_ctl` or `pg_controldata`. The positive is blocked by SC-1 (B-0b and B-0c text, then M).
- **E10:** refuse on an enrolled host unless the target is measured on a different filesystem with an idle endpoint. The positive goes to L3.
- **E19:** parent placement as at E17 and E18. The direct child refuses when its private directory cannot be classified.

**Genuinely blocked, but not B-4 exit items:**
- the E23 durable positive and L1's prepared route (SC-1);
- the real-host W44a composed positive (SC-3 / §1.7);
- multi-config exclusion soundness before B-5b (SC-2 residual).

**Is Sol's hold justified?**
- Justified for: the E23 positive, the E10 positive and the E19 direct-child positive.
- Not justified for: everything else in the table. In particular, the enrolled-target refusals and the shared composition do not depend on any of the three challenges.

## 2.5 Tests and HEAD comparison

PostgreSQL could not start in this sandbox: "could not create Unix socket … Operation not permitted". `initdb` works. Database-backed cases therefore self-skip or error identically on both trees.

| Selection | HEAD (`git archive` scratch) | Working tree |
|---|---|---|
| `tests.test_restore_assembly` | 41 run: 16 ok, 25 skipped (socket) | 43 run: 18 ok, 25 skipped. The only differences are the renamed test and the 2 new tests. |
| `tests.test_restore_assembly.RestoreLogic` | — | 18 passed |
| `tests.test_daemon` | 6 `setUpClass` errors (socket), 1 failure (`FailedStart.test_a_failed_start_is_followed_by_a_stop`) | Identical |
| `tests.test_gateb_routing` | — | 5 passed |
| Scratch F-1 reproduction | `.cutover` stays free while the second test restore waits | `.cutover` refuses `instance_running` while the second test restore waits |

- Sol's database-backed results (41 passed and 2 skipped, with sockets) were not reproduced here.
- **B-4 mutants:** 4 single-change variants of the scratch branch were run against `RestoreLogic`. All 4 were killed:
  - remove the admission check;
  - admission after `_test_work`;
  - no `.cutover`;
  - `_test_work` outside `.cutover`.

---

## Scope and limits

**Read in full:**
- the B-2 r2 code diff and the full `gateb_recovery.py` and `gateb_nonce.py`;
- the R13 and Producer Contracts diffs;
- both of Sol's reports and the earlier B-2 review;
- the B-4 code and tests.

**Read at the relevant rows:**
- candidate 14 §3, the B-2, B-4, M and L1 rows, §5;
- D1 r3 FIRST, PREPARE, ENROLL and INVENTORY;
- D2 r2 enrollment line;
- D3 r4 preamble, E01, E10, E19, E23, E35 and E35 enrollment;
- D4 r3 W10a, W11, W12/E10, W12/E19, W12/E23, W14, W20, W44a;
- D5 r2 M and L rows;
- D6 r2 endpoint row;
- 0.42 §B1.1–1.7, §B2.6, §B3.2 scope and B-0d gate, §B6.1, §B6.3 enrollment bullet, §B7.5;
- owner tool `make_mapping`, `qualify_fs`, `first_scope`, `enroll` and `check_setup_roots`;
- model AUTHORIZE, ENROLL, PREPARE, INVENTORY and FIRST.

**Not reviewed or not executed:**
- database-backed suites (sandbox socket restriction);
- the full model;
- B-0b beyond the cited functions;
- the adapter beyond its use here;
- real hosts, real reboot or power loss;
- enrolled paths;
- performance.

**Read-only.** Nothing in the worktree was edited, staged or committed (`git status` is unchanged). All scratch work was under `$TMPDIR` and was deleted. No `upmspg*` directory or postgres process remains.

## Required statements

**Material findings.**
- B-2 r2: PASS with test-only repairs (MN-A; Note N-B for MN-5). The R13 r6 and Producer Contracts r3 texts are accepted, with an optional `postmaster.pid` erratum. W44a's `lost+found` is a held remainder needing a B-0b fix before M or L1.
- SC-1: (b). The B-0b `first_scope` over-restriction makes D5's M sequence unrealizable. §B3.2 gates the status helpers, so an in-process stopped-source producer is needed. A draft owner question is included only for the rejection case.
- SC-2: (a) for target classification; (b) for the per-config exclusion key.
- SC-3: (b) for `lost+found`; (a) for W20.
- B-4: F-1 (cutover held while blocking on the test lock, reproduced) and F-2 to F-6. The B-4 exit is not met. Most entries are routable now.
- I launched no agents.

**Realized results and gate evidence.** Yes.
- **What I ran:**
  - the required B-2 selection (112 passed) plus `test_gateb_classifiers` (6 passed);
  - a scratch full-registration reproduction with a real `initdb` cluster;
  - 19 B-2 mutant runs and 4 B-4 mutant runs;
  - B-4 selections on HEAD and the working tree;
  - one scratch lock-regression reproduction on both trees.
- This is inspection-ready evidence for the B-2 exit decision and a partial B-4 review, not acceptance.
- **Null envelope, examined:** the files and rows listed above.
- **Null envelope, not examined:** database-backed restore and daemon behavior; enrolled or installed paths; real ext4 ownership on a host (inferred from the code and `mkfs` defaults, not measured); the B-0d mechanism; performance. Absence of a finding there is not evidence.

**Variants evaluated.** Yes.
1. **B-2 mutants: 19 runs, 18 distinct counted variants.**
   - 10 re-applied earlier survivors, 2 repair mutants, and 6 T-5 mutants (T1a, T1c, T2, T3, T4, T5).
   - T1b was applied first and discarded as an invalid widening, because it overrode the custody entry. It was replaced by T1c after seeing its result.
   - The selection criterion was guard risk, fixed before any results, except T1c.
2. **The scratch reproduction:** re-run against 4 surviving mutants (T1a, T1c, T4, T5) to confirm discrimination.
3. **B-4 mutants:** 4 variants.
4. **Configurations:** HEAD and the working tree, for the B-4 selections and the F-1 reproduction.

- **Data:** fixed repository test modules and fixture roots. There is no held-out set and no reuse question.
- **Lineage:** no delegated or resumed work. Sol's own earlier mutants and runs (35 plus 10 plus 19, as reported) were not re-examined beyond these re-applications, so they lie outside this claim.
