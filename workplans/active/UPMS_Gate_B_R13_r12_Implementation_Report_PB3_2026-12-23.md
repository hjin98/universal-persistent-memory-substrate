# UPMS Gate B R13 r12 · Part B round 3

23 December 2026 · SSDP 7.2.1 · PB3 author candidate from the disposable PB2 export. Independent code review, the merged full run and the owner's binding follow in that order.

## Authority and findings

The ratification binds r12 at `0358bb4cf0e8f7ee0880969bf8159aa5c19bde0f5cab887c926f7193dd2e9733`. I used its carried r2 clauses, capacity r6 line 228 as amended, and the scratch-use exclusion disposition r7 with Erratum 1. The disposition resolves F-PB2-05 in favor of retaining the deep walk. [Ratification](UPMS_Owner_Ratification_Gate_B_R13_Scratch_Scope_r12_2026-12-20.md) · [PB2 review](UPMS_Gate_B_R13_r12_PB2_Claude_Review_2026-12-23.md) · [PB2 disposition](UPMS_Gate_B_R13_r12_PB2_Review_Disposition_2026-12-23.md) · [Erratum 1](UPMS_Gate_B_R13_r12_Scratch_Use_Exclusion_Disposition_r7_Erratum_1_2026-12-21.md)

| Finding | Change and witness |
|---|---|
| F-PB2-01 | The physical proof charges each scope's hard limits less that scope's verified block and inode use. It keeps lines 112, 113, 115 and 116 in the physical total and gives no credit for unrelated mount-root entries. `test_T6_each_verified_scope_credits_residents_at_exact_physical_fit` uses each of the five Verify scopes, with disk residents, exact modeled headroom and one-unit shorts. |
| F-PB2-02 | The same fit runs at write-phase entry, child provisioning, postmaster socket birth, anchor and verifier data birth, initialization, selection descriptor adoption and both restore births. Migration and verifier stage use write-phase entry. Database and phase checks use the full remaining scope budget. The fixed directory, HBA and socket creations use their bounded local cost under §9.4 while the physical proof still charges every scope's full remainder. Source data uses the existing LIVE_PG checks. Witnesses include `test_T6_final_birth_fit_checks_each_writer`, `test_T6_fits_child_publisher_and_second_sample_before_more_effects` and the native fixture. |
| F-PB2-03 | One handler covers migration, first WAL sample, restore child birth, stream, final boundary and loaded-cut check. It enters the stop tail, drains the client, samples, stops the anchor and checks the stopped state, then samples the stopped WAL when that state is proved. The first error survives failures in cleanup. `test_failed_anchor_restore_takes_stop_sample_before_success_boundary` also covers a false loaded-cut report, failed drain, failed readback and the stop deadline. |
| F-PB2-04 | The four classes are `preflight_unproved`, `verified_mismatch`, `qualification_failure` and `write_fault`. They use an attempt-bound `scratch_fault` fact in the existing external normal ledger under its supervisor lease. The policy chain and owner stores stay outside this write. Fixed C-locale PostgreSQL diagnostics and direct errno distinguish quota failure from ENOSPC. ENOSPC needs a fresh capacity proof. The pinned binary emits distinct WAL PANIC, relation write and allocation formats. Both clusters drain postmaster output before classifying the stopped writer. A failed append keeps the class on the refusal and the helper held. An anchor WAL sample over the full line proves line 107 was exceeded. Otherwise the record names 106–108 or 109–111 together when the samples do not identify a line. The fixed anchor and verifier configurations disable crash restart. See the T14 ledger and diagnostic tests and the native settings readback. |
| F-PB2-05 | The walk checks each name before looking it up. An ordinary name can vanish inside the two mutable trees. Directory replacement gets three bounded attempts. A vanished name still holds inside a recovery copy. The real PostgreSQL test drops a relation between listing and lookup, runs concurrent DDL during 50 inventories, then proves the deep wrong-root refusal. |
| F-PB2-06 | See the mutation results and row witnesses below. The mode guard is checked before the policy callback. The duplicate supervisor-policy check was removed. Mounted and unmapped dispositions still need different pin sets. The unscoped capacity lines now sit beside the scope table. |
| F-PB2-07 | The WAL sampler skips ENOENT at the opened process descriptor directory only after confirming process exit. `test_wal_list_enoent_requires_the_child_to_be_gone` forces that window with a real child and also checks a still-live child. An independent process probe got real ENOENT after collection in `pb3-wal-kernel-race.log`. |
| F-PB2-08 | Named limit. The B-3 fixture compares against observed mounted totals. Its installed caller still owes the storage-record geometry join under r12 O-8 and §9.4. |

I reproduced or inspected the PB2 mechanisms locally. The baseline fit credited only scope directory roots, the previous stop handler began inside the stream, and the previous inventory propagated a dropped descendant. An early attempt to observe later cwd through an extra pipe failed the existing four-pipe fixture check. The delivered witness uses the fixture's existing receipt and records real cwd after birth, after exec for the streaming clients, and when each postmaster is ready. Reading the pinned PostgreSQL binary exposed the diagnostic formats missing from my first parser. The exact formats are recorded in `pb3-postgres16-diagnostics.log`. All 14 owner pins match. I rebound `SCRATCH_SHA256` and `B0D_LAUNCH_SHA256`. No agents ran.

## Acceptance

R12 §20, SC-R5-INIT, the package ratification §4 and the scratch-use disposition's H-1 hold continue to govern installed use. They keep installed `setup`, `open`, `teardown`, restore and both initializers, `verify-restore`, READER, lines 112–113, spool, diagnostics, scratch control and registration writers, line 115 co-residence, non-discriminating project views and markerless same-boot readiness resumption held.

| Row | Fixture result | Evidence | Held by |
|---|---|---|---|
| A1 | Met in fixture | `test_A1_scope_and_publication_cuts`, the other-roles-before-storage loop, W04i/W04j. | Installed effects under §20 and H-1. |
| A2 | Met in fixture | `test_A2_forward_S5_and_exact_marker_absence` and malformed journal cases. | Installed effects under §20 and H-1. |
| A3 | Met in fixture | `test_A3_each_replay_edge_refuses_before_its_effect`. | Same-boot readiness resumption under §6.2 and §20. |
| A4 | Met in fixture | `test_A4_three_boots_and_predecessor_refusals`. | An earlier-boot record grants no authority under I-3 and §9.3. |
| A5 | Met in fixture | U0, `test_A5_markerless_prepare_rejects_a_named_scratch_operand_before_effect` and the enrolled W14/W16/W17/W18 nonce loop with a refused unplaced writer on each scratch role. | Installed B-3 caller under O-8 and §20. |
| A6 | Met in fixture | Mounted and unmapped policy/disposition controls, including `test_A6_policy_routes_open_no_scope_and_cannot_switch_mode`. | Copy-dependent operations without their needed scope pins under I-4 and O-3. |
| A7 | Met in fixture | `test_A7_C3_exit_and_close_priority` and W04i/W04k. | Exit gates under §6.3. |
| A8 | Met in fixture | `test_A8_T8_checker_holds_before_teardown`, the retry test and U7. | Installed teardown under §20 and the scratch-use disposition. |
| A9 | Met in fixture | W04h, W09, W34 and `test_A9_owner_effects_keep_their_gates_in_each_control`. | Existing I-4 owner gates. |
| A10 | Met in fixture | `test_A10_T7_adoption_and_readiness_are_separate`, the surviving socket case and the FIFO, link, modeled device and unattributed-charge matrix. | Kernel adoption and installed effects under T15 and H-1. |
| T3a | Met in fixture | `test_reboot_policy_violation_records_all_current_scratch_generations`. | Earlier-boot uncertainty under §6.3. |
| T3b | Met in fixture | `test_T3b_policy_is_sampled_at_every_tag_and_limit`. | Existing policy gate. |
| T4 | Met in fixture | V2 grammar, private and public row joins, enrolled PREPARE and the scratch nonce readiness comparison. | Installed writer-to-record join under O-8. |
| T5 | Met in fixture | Owner and entry traces, the supervisor's read-only quota trace, and `test_T5_entry_refuses_changed_bound_scopes` with 75 single-condition refusals across seven scopes and three roots. | Real allocation and active project quota qualification under T15. |
| T6 | Met in fixture | The per-scope, provision, postmaster, initializer, selection and write-phase cases listed above. | Bound mounted geometry under F-PB2-08 and real capacity qualification under T15. |
| T7 | Met in fixture | A3 prefix cases and A10 adoption cases. | Kernel-backed coverage under T15. |
| T8 | Met in fixture | Existing scoped inventory, deep PostgreSQL race, wrong-root controls and first-enrollment checker cases. | Installed effects under §20 and H-1. |
| T9 | Met in fixture | W47d present and prospective overlap plus scope, generation and basename refusals. | Existing recovery and disposition authority. |
| T10 | Met in fixture | PB1 option (a), selection descriptor witnesses and native anchor restores. | READER and installed restore under package §4 and §20. |
| T11 | Met in fixture | Scoped operands and replacement controls, full temp sink, native cwd after child birth and at ready postmasters, post-exec cwd for streaming clients, and eight traced short-lived commands in `pb3-final-short-cwd.log`. | Installed launch and initializers under O-8 and SC-R5-INIT. |
| T12 | Met in fixture | `test_socket_and_lock_path_limits_apply_before_creation_and_connect` plus native 107-byte addresses. | Kernel-backed scope and device evidence under T15. |
| T13 | Met in fixture | `test_scoped_launch_rows_keep_cwd_and_probes_need_no_socket` refuses verifier residue and passes with an empty directory. | Installed verifier and line 115 co-residence under §13 and §20. |
| T14 | Met in fixture | Anchor failure loop, verifier stop-before-record loop, four ledger facts, a live primary-diagnostic witness, both postmaster output pipes and ledger failure. | Kernel quota-triggered crash and full allowance qualification under §5 and T15. |
| T15 | Not run | The separately authorized capacity and crash-durability campaign did not run. | r12 §17, with §5 and §12 qualification. |

## Runs and mutations

On the delivered runtime hashes, 10 native attempts completed 20 anchor restores with zero skips. Every dump was 44,008,452 bytes. The fixture took 58.99 s before and 55.76 s after. The full case took 68.324 s and 63.228 s. Shared-host load and the interpreter wrapper differed. `pb3-before-native.log` and `pb3-native-delivered-summary.log` give the timings and runtime hashes. Two earlier PB3 cohorts each completed 10 attempts and 20 restores before the diagnostic repair. Six intermediate diagnostic runs passed before the unreadable-scope classification was tightened. All native runs used `nice -n 19` and real Unix sockets inside scratch.

| Module group | Ran | Skipped | Result | Log |
|---|---:|---:|---|---|
| Core Gate B, routing, upgrade, ledger and L0 | 422 | 0 | FAILED (failures=9) | `pb3-final-core.log` |
| B-3 glue and native workload on delivered code | 126 | 0 | OK | `pb3-final-b3-delivered.log` |
| B-3 capacity with Unix sockets | 6 | 0 | OK | `pb3-final-capacity.log` |
| Entry, recovery and nonce | 105 | 0 | OK | `pb3-final-entry.log` |
| Entry and ledger regressions on delivered code | 52 | 0 | OK | `pb3-final-integration-delivered.log` |
| Scope A2 and owner STUB, before the final scope-test edits | 145 | 0 | FAILED (failures=1) | `pb3-final-owners.log` |
| Scope A2 after the final test edits | 36 | 0 | OK | `pb3-final-scope-a2.log` |
| Archive operations, replica, restore and restore assembly with Unix sockets | 179 | 0 | OK | `pb3-final-archive-unix.log` |
| Backup with Unix sockets | 114 | 0 | OK | `pb3-final-backup-delivered.log` |
| Image/source/matrix upgrade, serving exclusion, deletion, credentials and keys | 154 | 0 | OK | `pb3-final-neighbors-delivered.log` |
| Affected increment fixtures | 397 | 2 | OK | `pb3-final-upgrades-neighbors.log` |
| Inherited restore archive fixtures | 18 | 0 | OK | `pb3-final-restore-inherited.log` |
| Restore dispositions and reactivation fixtures | 8 | 0 | OK | `pb3-final-restore-dispositions.log` |
| Compat egress subcase skip confirmed | 1 | 1 | OK | `pb3-final-egress-sandbox.log` |
| Second kernel UID skip confirmed | 1 | 1 | OK | `pb3-final-peer-uid-sandbox.log` |
| Classifiers, layout and lock modules | 28 | 0 | OK | `pb3-final-classifiers.log` |
| T5 entry identity cases | 1 | 0 | OK | `pb3-final-t5-identity.log` |
| T8 first-enrollment checker | 1 | 0 | OK | `pb3-final-t8.log` |
| T11 short-command cwd trace | 1 | 0 | OK | `pb3-final-short-cwd.log` |
| T14 PostgreSQL diagnostics and stop handling | 6 | 0 | OK | `pb3-final-postgres-faults.log` |

An early supervisor trace test acquired its own lock twice and reported three subcase errors. With the fixture corrected, 125 B-3 tests passed with zero skips before the diagnostic repair in `pb3-final-b3-complete.log`. The first-enrollment checker passed 1 test with zero skips in `pb3-final-t8.log`, including the missing private scope binding. The A9 owner-effect matrix passed in `pb3-final-owner-rows.log`. Its other test was the earlier T8 variant with an incorrect expectation for the absent public record. An early archive run's absolute temporary pathname exceeded local socket limits. Its 10 setup errors and 58 TCP skips are in `pb3-final-archive-related.log`. The Unix rerun uses a short descriptor path.

The 145-test combined scope and owner batch started before the scope test edits. Its only failure was the T8 absent-record expectation. The refusal included the required `held: readiness unproved` prefix. All 110 owner tests in that batch passed. The early entry, backup and neighboring module logs include a shell parse error after unittest and the zero-real-host sentinel returned. I had edited the scratch wrapper while their shell was still open. The test-process totals in the table are complete.

The core group completed 422 tests. The 411 tests outside the L0 kit passed. The L0 kit contributed 11 tests and nine failure entries, all in the evidence-directory control. It refuses evidence under a Git ancestor, which this export cannot avoid within the permitted write root. This is the same environment limit recorded in PB2. The earlier Unix archive compatibility run completed 293 tests with zero skips before the last PB3 runtime revisions. It is supplementary and is excluded from the final-code counts.

The compatibility ABI subcase of `test_profile_egress_counts_denied_abi_even_when_parent_consumes_child_status` skipped because the syscall could not reach the guard. `test_X31_d_second_kernel_uid_is_refused_before_authentication` skipped because the second UID could not run in this host namespace. The native restore, archive and capacity tests used real Unix sockets.

The archive and increment sweeps started before the two final B-3 diagnostic and scope-read refinements. They exercise existing archive routes. The delivered B-3, capacity, entry, backup and neighboring reruns cover the final runtime. The table retains the complete counts for each run.

The 21 PB2 edits are represented by 22 single edits because the two mutable-tree skips ran separately. Each failed its witness. The 17 other edits failed too. The full total is 39 killed, with no survivor in this set. Nine edits in the last paths touched were checked again or added on the delivered runtime. Each log contains the edit, selected test, refusal or changed effect, and test result.

| Single edit | Passing control and failing witness |
|---|---|
| g06, g07, postmaster-data, restore-data | Final birth fit for source, anchor and verifier sockets, scratch data births, both initializers and anchor restore. |
| g08, g09, g16 | Correct selection descriptor adoption, fresh anchor and selection provisioning, and the second observation after ENOSPC in the helper. |
| g11, g12, g13, g13b, credit-blocks, credit-inodes | Each Verify project at exact block and inode fit, individual shortages, and each project's resident deduction. |
| g20, g23, g24, whole-stop | Successful loaded cut, the bounded stop, failed drain and stopped-state notes, and holds outside streaming. |
| n03 | Current readiness for each scratch nonce role, with one stale projection. |
| r01a, r01s, r02, r07, strict-ddl | Real DDL churn, each mutable tree's wrong-root path, depth, and all three exact scope sets. |
| e05, e12, x01, x03, x04, mixed-mode | Each non-live allocation join and both real policy modes, with their pin sets and attempted mode changes. |
| wal-list-exit, class-ledger, class-quota, class-space, write-phase | The reaped-child branch, ledger append, quota classification, ENOSPC reproof, and write-phase preflight. |
| g10, g14 | Fresh selection rejected with unrelated residue, and active accounting and enforcement observation. |
| wal-diagnostic, postmaster-drain | Pinned WAL diagnostic in captured output of both cluster roles, and a failed output drain preserving the first error. |
| unreadable-fit | A passing fit and then one unreadable scope descriptor, across all five Verify scopes. |

The selection freshness and quota-mount edits were reachable. The second initializer emptiness check is redundant where operand admission already requires emptiness. On the admitted nonce path the role factory supplies the canonical allocation pin and the root inode/device comparison supplies identity. The supervisor-policy gate runs once before the callback. The adapter reread is redundant while the frozen readiness proof remains current and can itself fail if a later read is unavailable. Removing the explicit `Held` catch is equivalent because `Held` inherits `ValueError`. The `unreadable-fit` edit forwards the older refusal instead and the test kills it. These equivalences are limited to the named routes and conditions.

`pb3-mutant-result-index.log` names each counted edit and its checked result. Individual logs start with `pb3-mutant-`. The combined unedited control passed 17 tests with zero skips in `pb3-mutant-control.log`.

## Envelope and lineage

I produced and reviewed fixture results and prepared gate evidence. I examined the owner STUB, entry and supervisor controls, descriptor-relative inventory, actual PostgreSQL 16.15 launches and streaming, synthetic capacity and errno perturbations, and related modules. Real quota enforcement and crash durability, real cgroup placement, continuous transient WAL peaks, full-bound expansion and stop qualification, and installed custody and deployments remain outside this evidence. The native fixture models the allocation view and cgroup placement. Its synthetic server diagnostics establish classification rather than kernel exhaustion.

I evaluated the baseline, five intervening implementation checkpoints and the delivered product. The checkpoints introduced the resident credit and boundary fits, then the whole-stop and inventory repairs, then the fault record and stage handling, then the crash-restart pin and ENOSPC reproof, and then the pinned server diagnostic forms and stopped-output drain. The delivered revision classifies an unreadable scope descriptor as unproved preflight at the fit boundary. Separately I corrected fixture inputs after seeing test results, including the owner pin rebind, exact FIRST reasons and the native cwd receipt. The cwd witness had three variants, from the birth observation through the extra-pipe trial to the receipt. I also changed to short temporary paths for Unix sockets. The exact cohort comparison uses the original export and the delivered runtime hashes. Early in-progress module logs do not enter the delivered counts. The 40 valid single-edit variants each start from a PB3 revision. They include 39 test-killed edits and one confirmed equivalent catch removal. The selection criterion was the expected refusal, the earliest effect and the surviving state under the ratified rule.

## Changed file SHA-256

| File | PB2 export | PB3 |
|---|---|---|
| `ops-draft/upms-luks.sh` | `ac52112faff0878894ee4f6a792e20d2590e58f19aef10e50c7aa65902677103` | `09eae708921c2bdf80775d87e8eba5c9fa19b27d63013a8ae32dcf337c7b2b4c` |
| `src/upms/archive.py` | `68a76f8b48aa90781917614836ee8ea3ecd1f723a6bf53382a8bc249e2f7074a` | `4d04154283905570a05768652d0c3c7ae17a1450a8a16fb98ed403c65c8a487c` |
| `src/upms/gateb_b0d_launch.py` | `e3203f1f6372b867b9dc3196c57ac36f2354a6ba77d3d33fe72db0059bdfd36d` | `bacdc82c58e9b8dd2deb8602c14c49eaebad0053700cd7c9b2d8ea217b74897a` |
| `src/upms/gateb_b3_capacity.py` | `1a09a0837a1779ab11c1a1b08009f7e83267fd0d578049f07fce56651408f820` | `b623f3c8c34e2d4fc1467b63575bd37edd35d71a7a30a92fd16c2e1cd9b80416` |
| `src/upms/gateb_b3_glue.py` | `0df55746ebbaf08cbb04234efd490a3d3cf1770e9e56db7cfbc7d1e2e1ac6e17` | `6af9218d745bf43613b9e8736dc41a7493251c5003b84a2ac372f3539c534932` |
| `src/upms/gateb_b3_helper.py` | `e141ef862b63d543490e5f02f7bfd6e954d62d6e0d3d7471bc3ce8a81d44f7e8` | `d12c69df79b797dfa5008bad13239ffc3aa0a15346480b8213ee8ad819c585a3` |
| `src/upms/gateb_b3_workload.py` | `56d93f95ab8220b2faf1932f4e8a240adc962dc3bc432f020ddad8a889ea511d` | `3b347462383850c3b60d52eb959eb7fe8ea0fae83488ab87d084495264bce346` |
| `src/upms/gateb_entry.py` | `ed5cf9b88c6486675dd1200abc7b33eabd6e3731bca2eebbf80648060270aa80` | `2fb3f97a6867d6cfc091e4a29c312e7e9ecad5eb2cdff95c60fd7ba7124201f3` |
| `src/upms/gateb_recovery.py` | `68751420781004fae2d5084013cfd95ef5395790f4610cc9c0380a38376e079a` | `e90c750eb0111090a082820513d8fc3f7475e0aa5ecc1ea54e882872a7acd801` |
| `src/upms/gateb_scratch.py` | `5e61c1e5d202b27f3df7fb724a188fe49a12f1b62ebbb733721f2c758f9ae62f` | `6cec726a06d38b2d17e14e391b8aee0c68ab14b9e148f735995173442abc6877` |
| `tests/test_gateb_b3_capacity.py` | `6634f03557d9323a2da947980578d035e326e1751a8e77986cc4a8fe35c6982b` | `8bbd24292a905dcb6460c80428466a9aace8ed717c6ac12577f18694353b752a` |
| `tests/test_gateb_b3_glue.py` | `38797b4acaee43e08efe967c5ad5c626e31a3736abe5e89332c9b1dffb36084c` | `ee607b172232bfa39e39d50031e4f71ae0b49cb71a020c15dab9cb69adbed58c` |
| `tests/test_gateb_integration.py` | `b535580d783f6be191f036b56f8dbb097ed62532e4217f6566ad52e804aba8b6` | `3007b64d5dbf14259aba7b91a7c0b93a4523625552eba6fd923dc79fef0c00a4` |
| `tests/test_gateb_nonce.py` | `eab4e2cbea64ad43125b2c4540dcbdfe5dc1e2114ae74ad489ab6dba7d588b75` | `ea7476bd208cdd01eb313b003fdc8896a2c76d95a959f0b8bb447f270972b232` |
| `tests/test_gateb_recovery.py` | `94fe33367faedf12b950c23e845865e4e78c261bde756adaf4efd7ef6350372e` | `1592fa6e42d1e66e87f7cb2f1ebf5f0f1a70efadacfc32896520b3d48a0719cd` |
| `tests/test_gateb_scope_a2.py` | `477feb480c031bc51b88456a2681628b25847e078bdb7a981675c65ee23f19e5` | `c04d40e5f7335d356eda5ff622ece402960596c6b0da22d4806f3dd5a7d0da6a` |
