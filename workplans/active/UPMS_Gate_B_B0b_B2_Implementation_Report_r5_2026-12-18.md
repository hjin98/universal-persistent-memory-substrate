# UPMS Gate B · B-0b revision 5 and B-2 revision 3 implementation

**Date** 18 December 2026 · **Protocol** SSDP 7.2.1 · **Base** `6a697e7a83fe123642ab4f5a181378f9145a9145`  
**Status** Implementation and fixture evidence for Claude integration and cross-family review. R is the repository root.

| Changed file relative to R | SHA-256 |
|---|---|
| `ops-draft/upms-luks.sh` | `272b5dd4f7bcbb63cd80233a59aed0480ef63669cd7de4232bbb60a7ea163e82` |
| `src/upms/gateb_lock.py` | `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9` |
| `src/upms/gateb_adapter.py` | `258db0c690e5c5226cb0cefe1fcc83e5a166bd5ac18e977b71a53ae8ad7aff9c` |
| `tests/test_gateb_owner.py` | `19f571574852c6e0f9f0fb8fe592752bde135c9a0b43759fe626b5acc005dae5` |
| `tests/test_gateb_lock.py` | `d990b124f27b3569ae859914804a5e65a57f0892bffa2041d82b7c5120746c44` |
| `tests/test_gateb_recovery.py` | `7176cf9a1267204e461861b93a4ccfe0ec98f57cb46b7c77a44f37d9cf94b4a9` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r4_2026-12-18.md` | `bd31953ce7c18ccaaa492d78123ed2a850325f55a6b6c88b37925ae9546175a8` |

Claude's governing delta review is bound by SHA-256 `4d210eb77984a75680b7ff7b553fd19e45d55e1a1c89273631f7cdc19b3ba1e7`. The bound ratified 0.42 text is `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86`. The model and its tests retain `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` and `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d`. [Claude review](UPMS_Gate_B_B2_R2_and_B4_Claude_Review_2026-12-18.md) [Owner ratification of 0.42](UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md)

## Changes

- **A1 applied.** AUTHORIZE and ACTIVATE check FIRST during planning and again before owner publication under the exclusive lifecycle acquisition. They admit an empty or verified stopped live cluster, with stage and custody empty, no reserved residue and the same setup-time persistent role inodes and current mount pins. The owner reads verified descriptor-relative files in-process. It checks PostgreSQL 16 and the native 64-bit layout, CRC32C, nonzero system identifier, `DB_SHUTDOWNED` and positive absence of `postmaster.pid`. Any PID file holds, including stale or ambiguous residue. The never-enrolled teardown still requires setup-only contents. The negative tests compare the unchanged owner state, publication journal, manifest, serials and ready marker.
- **A2 applied.** Fresh scratch formatting normalizes the formatter-created empty `lost+found` to service uid/gid and mode 0700 and syncs it before readiness. The formatter directory remains present so the fresh format path adds no scratch removal under §B3.2. FIRST requires service access on scratch. Never-enrolled teardown accepts the exact empty formatter directory for either supported ownership layout. The unprivileged stub represents formatter uid/gid 0:0 with a fixture xattr and sets literal 0700. The tests assert the ownership transition for all three scratch roles and verify that unexpected contents are preserved by a hold.
- **A3 applied.** The descriptor session exposes a read-only `pins` mapping. The adapter reads it and the owner tool binds the new lock-module digest.
- **B applied.** Producer Contracts r4 specifies the in-process stop and identity observation and its use by O AUTHORIZE/ACTIVATE and S E23 PREPARE. D1 r3 already requires the stopped-source proof and D3 r4 already requires actual proof and refusal before a legacy child or effect. Their existing inputs and entry boundaries suffice. E23 implementation and routing remain a later run. [Producer Contracts r4](UPMS_Gate_B_B0c_Producer_Contracts_r4_2026-12-18.md)
- **C applied.** B-2 adds an exact comparison to the R13 r6 table and behavioral probes for populated excluded directories, wrong object type and near-miss names. MN-5 remains Note N-B from the review. [R13 r6 T-5](UPMS_Gate_B_B0c_R13_Interfaces_r6_2026-12-18.md#recovery-copy-names-and-attempt-identity)

## Successor records

- **B-0d lock design input.** Two configs can share enrolled live while taking distinct endpoint locks. Instance-bound ledger serialization leaves namespace observations and copy effects in separate exclusion domains. Carry an owner-instance-keyed exclusion across all enrolled supervisor entries into B-0d's lock design before multi-entry M composition and B-5b writers.
- **Next R13 erratum.** A crashed stage can retain its own `postmaster.pid`. T-5 omits that name, so current inventory holds. The R13 owner can explicitly list the exact regular file or document the hold. B-2 r3 preserves and tests the revision 6 oracle.

## Fixture verification

Run with `nice -n 19 python -m tests` and the existing offline Python 3.12 / PostgreSQL 16.15 environment at `../env`. The owner positives use real `initdb` on private fixture directories, with host commands stubbed. The live-PID test supplies the PID of the running test process to the stopped fixture. A separate pre-enrollment fixture check compared the local PostgreSQL headers and the control bytes from a real `initdb` using `pg_controldata`.

| Selection | Result |
|---|---|
| `tests.test_gateb_owner tests.test_gateb_lock tests.test_gateb_host tests.test_gateb_adapter` | 171 passed in 922.170 s. |
| Focused A2 on the final tree | 2 passed in 4.709 s. |
| B-2 control, `tests.test_gateb_nonce tests.test_gateb_recovery tests.test_gateb_b2_classifiers` | 51 passed in 12.614 s. |
| Owner mutation control, focused M1–M15 and A1 oracles | 11 passed in 25.347 s. |
| Independent pending-prefix ACTIVATE control | 4 passed in 16.079 s. |
| Static checks | Shell syntax, whitespace, source hashes and unchanged model/test bytes verified. |

Each mutation changed a scratch copy of one implementation file and ran the calibrated test selection through the same runner. M3 and M13 also caused follow-on errors after the first incorrect teardown removed fixture artifacts. The primary refusal assertions supply those kills.

| Owner mutant | Guard removed or weakened | Killing observation |
|---|---|---|
| M1 | Owner restore history | W40a teardown exited 0 after the restore event. |
| M2 | Outstanding request file | W40a teardown exited 0 with the request present. |
| M3 | Setup mount-root contents | W40a teardown exited 0 with unaccounted setup residue. |
| M4 | Earlier key, backing or serial custody | E35 reached later guards, missing the custody refusal. |
| M5 | Backing exclusion before allocation intent | E35 reached the refusal after the allocation intent. |
| M6 | Required ext4 feature | E35 admitted a volume with no reported metadata checksum feature. |
| M7 | Feature-measurement UUID | E35 admitted a mismatched UUID. |
| M8 | Setup boot equality | W40a teardown exited 0 with a later boot ID. |
| M9 | Persisted store identity | E35 admitted the replacement store. |
| M10 | Pinned backing inode | E35 admitted the replacement backing. |
| M11 | Later or retired generation | W40c encountered a later filesystem mismatch, bypassing its designated refusal. |
| M12 | Tainted generation | W40a teardown exited 0 despite the taint. |
| M13 | Boot-unit identity | W40a teardown exited 0 with changed unit bytes. |
| M14 | Verified install buffer | E35 installed the source bytes changed after verification. |
| M15 | Existing key mode, link count and size | E35 accepted an existing key at mode 0600. |
| A1-PID | Allow a present PID file | W10a admitted the fixture with the running test process's PID in `postmaster.pid`. |
| A1-CTRL | Accept an unreadable control file | W10a admitted the fixture with `pg_control` mode 000. |
| A1-RES | Permit reserved names in populated live | W10a admitted nonce residue with valid stopped-cluster metadata. |
| A1-INO | Waive setup-role inode equality for FIRST | W10a admitted a replacement role containing the expected fixture contents. |

**Owner total** 15/15 historical and 4/4 new mutants killed. The same four A1 variants also each made ACTIVATE incorrectly return success after the exact pending prefix was created with the control owner tool.

| B-2 mutant | Guard removed or weakened | Killing observation |
|---|---|---|
| T1a | List widened with stage `postmaster.pid` | Exact-table comparison and the fixture inventory probe fail. |
| T1c | List widened with custody `lost+found` | Exact-table comparison and the fixture inventory probe fail. |
| T4 | Emptiness check dropped | All three populated scratch entries and populated stage `pg_tblspc` are wrongly accepted. |
| T5 | Type check dropped | Inventory wrongly accepts the directory at `postmaster.opts`. |

**B-2 total** 4/4 killed. There were 23 distinct single-change mutants and 27 mutant executions, including the four repeated at ACTIVATE. The first scratch control could not import the linked host-check helper because its repository-relative symlink target had not been copied. Restoring that target gave the clean control and all four counted runs.

## Evidence envelope and variants

This is inspection-ready fixture evidence. The examined boundary includes first owner publication, pending/active readback, teardown, the lock pins, host/adapter regressions and B-2 inventory refusal against the specified mutations. The inputs are the fixed repository fixture tests and the bound review. The evidence does not exercise live enrolled E23 or real M composition, real devices or privileged formatting, real postmaster start or stop, actual systemd, power loss, multi-config exclusion or B-0d. No sub-agents ran.

The A2 implementation considered removal and ownership normalization. The initial removal candidate ran in the focused 178-test selection. The protected-effect rule for enrolled boot led to the final ownership candidate. The mutation controls use the final candidate. The guard mutations target the original review's M1–M15 and T-5 survivors plus the four new A1 negatives. There is no held-out dataset and no cross-family re-review claim in this report.

The scoped work raised no new possible SERIOUS CHALLENGE.
