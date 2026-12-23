# UPMS Gate B R13 r12 · Part B round 4

23 December 2026 · SSDP 7.2.1 · Codex author candidate from the PB3 export. The owner record binds r12 at `0358bb4cf0e8f7ee0880969bf8159aa5c19bde0f5cab887c926f7193dd2e9733`. I applied r12 §§5, 14, 15 and 17 and carried r2 §11. [Ratification](UPMS_Owner_Ratification_Gate_B_R13_Scratch_Scope_r12_2026-12-20.md) · [PB3 review](UPMS_Gate_B_R13_r12_PB3_Claude_Review_2026-12-23.md) · [Disposition](UPMS_Gate_B_R13_r12_PB3_Review_Disposition_2026-12-23.md)

| Finding | Change and witness |
|---|---|
| F-PB3-01 | Only EDQUOT and ENOSPC in the cause chain settle the errno question. The fixed PostgreSQL messages supply the other evidence. A short write uses the verified scope view and follows the ENOSPC path if the scope still has room. The verifier stops and drains before recording a classified fault. `test_T14_postgres_diagnostics_keep_quota_and_independent_write_fault_apart` and `test_T14_verifier_writer_fault_stops_before_its_record` exercise the errno and stage paths. `pb4-postgres16-catalog.log` lists the formats extracted from both pinned 16.15 builds and marks their parser treatment. |
| F-PB3-02 | Fit, WAL sampling, connect, temp, received folders and archive validation retain `ScratchMismatch`. Classification walks the cause chain in one place. `test_T14_mismatch_type_survives_wal_sample_connect_and_temp_check` and `test_T14_selection_boundary_and_received_folder_record_the_mismatch` assert the type and subject. The native anchor witness also checks a refused socket-folder receipt. |
| F-PB3-03 | `test_T14_enrolled_faults_reach_the_ledger_and_keep_the_fence` runs four classes through the real helper channel and append on an enrolled owner STUB. The failed-append witness checks the note, the unchanged ledger and the launch, health and phase refusals. `test_T14_anchor_restore_records_after_real_stop_and_post_stop_sample` observes client drain, postmaster exit, stopped control and the stopped WAL sample before the row, with charged residue retained. The separate WAL test takes block and inode charges below, at and above the full limit. |
| F-PB3-04 | The physical fit gives a whole-disk refusal no scope. The enrolled custody-phase test asserts the exact unscoped record. |
| F-PB3-05 | The first fault latches on both sides of the helper. A subsequent restore reuses the refusal. The enrolled tests compare the full ledger before and after re-entry. |
| F-PB3-06 | Installed-caller limit under O-8. The attempt must be the model's number. A pending phase intent followed by this row makes the model hold with `phase_intent_prefix_unproved`. The READER ledger reserve still owes this row in its normal-record count. |
| F-PB3-07 | The six witnesses cover unscoped-phase scope fit, an exhausted scope after ENOSPC, bounded retry, a directory becoming a file, and both changed-directory paths in strict copy inventory. `test_T6_unscoped_phase_still_checks_each_scope`, `test_T14_scope_fit_keeps_the_limit_mismatch_and_rechecks_space` and `test_T14_deep_inventory_retries_only_within_mutable_trees` force those conditions. |

**T14.** Met in the author fixture across the four §15 classes. Part B remains unbound. The fault facts keep the existing fence, policy chain and owner records. The PB3 review's second write-phase edit, `b6`, actually moves recording ahead of the verifier stop. Its witness checks that order on the ledger append.

**Limits.** F-PB2-08 remains open for the installed join between mounted geometry and the storage record. The three F-PB3-06 points remain open. T15 remains separately held. Quota exhaustion was imitated by PostgreSQL messages and errno. The fixture used real PostgreSQL stops and Unix sockets. Ext4 quota enforcement, cross-project isolation and crash durability still require T15. Installed setup, open, teardown, restore and initializers remain held. So do `verify-restore`, READER, lines 112–113, scratch control and registration writers, spool and diag, line 115 co-residence, non-discriminating views and same-boot markerless readiness resumption.

## Runs and edits

Four native restore cases ran on the delivered runtime. Each used a 44,008,452-byte dump for two successful anchor restores. All runners used `nice -n 19` and actual Unix sockets where required.

| Final-code run | Ran | Skipped | Result | Log |
|---|---:|---:|---|---|
| B-3 glue after the witness revision | 134 | 0 | OK | `pb4-final-glue-recheck.log` |
| Earlier B-3 test scope on the same runtime | 134 | 0 | OK | `pb4-final-glue.log` |
| Two further native restore cases | 2 | 0 | OK, one test per run | `pb4-final-native-1.log`, `pb4-final-native-2.log` |
| B-3 capacity, recovery and nonce | 61 | 0 | OK | `pb4-final-capacity-recovery.log` |
| Upgrade matrix, serving exclusion and index | 63 | 0 | OK | `pb4-final-extra.log` |
| Archive, backup, replica and both restore modules | 293 | 0 | OK | `pb4-final-archive.log` |
| Host observation with a canonical temporary path | 56 | 0 | OK | `pb4-final-host-canonical.log` |
| B0d, layout, enablement, adapter, locks, classifiers and ledger with a canonical temporary path | 153 | 0 | OK | `pb4-final-gateb-canonical.log` |
| Storage observation with a canonical temporary path | 48 | 0 | OK | `pb4-final-storage-canonical.log` |
| Increment group A | 142 | 1 | One standby startup error | `pb4-final-increments-a.log` |
| Isolated round-2 module retry | 8 | 0 | OK | `pb4-final-round2-retry.log` |
| Increment group B | 143 | 0 | OK | `pb4-final-increments-b.log` |
| Increment group C | 140 | 1 | One intermittent exact-tier rebuild error | `pb4-final-increments-c.log` |
| Credentials, keys, deletion, migration and upgrade neighbors | 185 | 0 | OK | `pb4-final-neighbors.log` |
| Upgrade and routing | 124 | 0 | OK | `pb4-final-routing.log` |
| Capacity, recovery, nonce, integration and scope A2 sweep | 149 | 0 | OK | `pb4-final-entry.log` |
| Standalone final integration | 52 | 0 | OK | `pb4-final-integration.log` |
| Broad owner and protocol sweep with a descriptor-alias temp path | 557 | 0 | 121 failure entries, 48 errors | `pb4-final-owner.log` |
| L0 kit with a canonical temporary path | 11 | 0 | Nine failures under the Git-ancestor check | `pb4-final-l0-kit.log` |

The entry sweep started before the final fault-helper refinements. Capacity, recovery, nonce and integration ran again on the delivered runtime. The L0 kit requires an evidence directory outside a Git checkout. This export's allowed write root has a Git ancestor. The owner sweep also started before the last helper refinements. Its host, storage, upgrade and routing failures cleared in canonical-path module reruns. The extra L0 sentinel in the sweep came from its guard intercepting a write to a fixture policy path because the path used the descriptor alias. The module lists are in `pb4-module-runs.log`.

The standby startup error occurred during data-directory sync and passed in the fresh module run. After legacy archive restore, increment group C hit `revision_conflict` at index publish. Isolated PB4 runs also hit `purge_priority` at index begin. The same-path sequence was PB4 failure, PB3 pass, PB4 pass. A fresh uninstrumented PB4 retry passed. This call uses the unchanged legacy validation branch. The original publish refusal's reason was unavailable. The increment skips were the compatibility ABI and the second kernel UID subcases. See `pb4-final-tier-retry.log`, `pb4-pb3-tier-control.log`, `pb4-tier-pair-*.log` and `pb4-final-tier-confirm.log`.

All 23 F-PB3-03 edits and all six F-PB3-07 edits failed their witnesses. Each replay applied one edit to the final code in its own tree. The selected test first passed on the unchanged code. Ten distinct controls passed with zero skips. After splitting the quota and WAL witness, both revised controls passed and all 15 edits selected by those controls were caught again in `pb4-mutants-recheck.log`. Two narrower edits isolated helper-side mismatch classification and fit-side scope retention. Both were caught with their controls in `pb4-mutants-narrow.log`. The pin was rebound for the broader scratch mismatch scope edit. See `pb4-mutants-small.log`, `pb4-mutants-joined.log` and the individual `pb4-mut-<id>.log` files.

| Edits | Passing control |
|---|---|
| a01–a06, a22–a23, a26–a28 | Enrolled faults, actual append and subsequent launch, health and write-phase requests. |
| a07, a08, a24 | Selection pass and lost mismatch type, fit with the correct limit, and the WAL, connect and temp boundaries. |
| a11–a12, a13, a20, b4, b7 | WAL at and around the full limit, a successful native anchor restore and the stopped anchor's fault row. |
| a14–a15, b6 | Bound head and external ledger, then refusal on a changed binding. A stage failure records after the stop handler. |
| a10, a16–a19, b2 | Scope limits and project/physical fit, mutable directory retry and strict copy inventory. |

**Findings and scope.** I checked PB3's findings against the code, the reviewed probes and recorded edits. My runs add evidence about errno masking, typed refusal propagation, the stopped sample, binding and fault aftermath. An early verifier draft broke the recoverable timeout control. Later tests exposed lost refusal strings and fixture setup gaps. I corrected those and kept their logs. No agent was launched. I found no rule requiring a SERIOUS CHALLENGE.

**Realized results and null envelope.** I ran and reviewed fixture outputs and prepared T14 gate evidence. I treated any change to admission, stopped proof, attribution, append or retained evidence as material. I examined the named r12 and carried r2 rules, the PB3 candidate evidence, the pinned diagnostics, the in-scope caller and ledger paths, and the runs above. The envelope excludes installed routes, real quotas, mount and crash-durability qualification, and independent review of the implementation or authority. The merged full run follows independent review. Owner binding follows that run.

**Choices and lineage.** I ran six successive product variants from PB3, followed by the 29 reviewer edits and two narrower single-edit checks of the delivered variant. The tier failure was compared on the PB3 baseline and PB4 at the same fixture path. The product sequence went from the initial diagnostic and type repair to the narrower verifier stop, explicit WAL mismatch handling and selection joins, the physical-shortfall observation, the expanded pinned diagnostic catalog, and the final stable refusal strings and received-socket stop. Fixture corrections addressed the STUB temp parent, keeping the original exec environment readable, matching the modeled root geometry, the host UID observation and the once-per-helper restore slots. A fixture-only revision separated the injected quota diagnostic from the extra WAL charge. I selected the delivered variant on the T14 controls and the native restore regression. The fixture varies only its kernel observations, injected writer diagnostic or append result at the fault boundary. The test harness uses an owner STUB and short descriptor paths to real Unix sockets. No held-out data applies.

## File hashes

`B0D_LAUNCH_SHA256` was rebound in the owner tool. All 14 owner pins match after rebinding. The new report has its own digest in `pb4-bound-hashes.log`.

| File | PB3 SHA-256 | PB4 SHA-256 |
|---|---|---|
| `ops-draft/upms-luks.sh` | `09eae708921c2bdf80775d87e8eba5c9fa19b27d63013a8ae32dcf337c7b2b4c` | `ef27d0530f32de6c698a486e083c57fa5f379d6e768594e90904f5692973afe7` |
| `src/upms/archive.py` | `4d04154283905570a05768652d0c3c7ae17a1450a8a16fb98ed403c65c8a487c` | `dff075942e4a43c05be26014373758465db58241c1690c2d49a0970850e27979` |
| `src/upms/gateb_b0d_launch.py` | `bacdc82c58e9b8dd2deb8602c14c49eaebad0053700cd7c9b2d8ea217b74897a` | `1fd48a1d35d573f2d419dbcceee5614263b7750b9d6a05bea6f98bda24349a84` |
| `src/upms/gateb_b3_capacity.py` | `b623f3c8c34e2d4fc1467b63575bd37edd35d71a7a30a92fd16c2e1cd9b80416` | `c7e5eb299fefe4641eae6489e57da93958461f418d5d92fe03348c683d781649` |
| `src/upms/gateb_b3_helper.py` | `d12c69df79b797dfa5008bad13239ffc3aa0a15346480b8213ee8ad819c585a3` | `4e22027e268b06a1afd0a0b099be1bf668e411a3015d732af055e60a892e4031` |
| `src/upms/gateb_b3_workload.py` | `3b347462383850c3b60d52eb959eb7fe8ea0fae83488ab87d084495264bce346` | `995157a097b537441d5fefb40e9c1cdc2fc6e082214c4811e4518dbb5f7552d4` |
| `tests/test_gateb_b3_capacity.py` | `8bbd24292a905dcb6460c80428466a9aace8ed717c6ac12577f18694353b752a` | `34b8fdd1548cbf7e016c89796174a7173f7628d0dd37a115165a6fbb4df1c2e0` |
| `tests/test_gateb_b3_glue.py` | `ee607b172232bfa39e39d50031e4f71ae0b49cb71a020c15dab9cb69adbed58c` | `d2dde0bb14785f9ad3c98a53c9538dff156061fc9820186513711ee3e26dcff0` |
| `tests/test_gateb_recovery.py` | `1592fa6e42d1e66e87f7cb2f1ebf5f0f1a70efadacfc32896520b3d48a0719cd` | `bb3cb0fde71f71469be3191d5a10ef17a81b60ff0e2a1c359e82c4d497c4cfed` |
