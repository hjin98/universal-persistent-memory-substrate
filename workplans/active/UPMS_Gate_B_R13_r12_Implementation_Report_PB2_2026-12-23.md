# Gate B R13 r12 · Part B round 2

23 December 2026 · SSDP 7.2.1 · D4 fixture candidate · Codex · export `b772a33`

**Part B remains open.** PB2 repairs the WAL exit race, extends admission and restricted observation, and joins recovery copies to their scopes. The complete per-writer fit, the four attempt fault records and the evidence gaps below still prevent a binding request. No governing-text challenge was established. The fixture initializer reading follows the PB1 disposition. Installed lifecycle, restore and initializer paths, `verify-restore`, the positive READER path, lines 112–113, spool and diag, line 115 co-residence and the remaining §20 holds stay in force. [r12 ratification](UPMS_Owner_Ratification_Gate_B_R13_Scratch_Scope_r12_2026-12-20.md) · [PB1 disposition](UPMS_Gate_B_R13_r12_PB1_Review_Disposition_2026-12-22.md)


The scope text is r12, SHA-256 `0358bb4cf0e8f7ee0880969bf8159aa5c19bde0f5cab887c926f7193dd2e9733`. Its carried r2 clauses and the scratch-use disposition with Erratum 1 apply. Items 1–2 come from the PB1 recheck. The A0/L1 and A1/A2 owner records carry item 10. [r12](UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r12_2026-12-20.md) · [r2](UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r2_2026-12-20.md) · [r7](UPMS_Gate_B_R13_r12_Scratch_Use_Exclusion_Disposition_r7_2026-12-21.md) · [Erratum 1](UPMS_Gate_B_R13_r12_Scratch_Use_Exclusion_Disposition_r7_Erratum_1_2026-12-21.md) · [PB1 recheck](UPMS_Gate_B_R13_r12_PB1_R1_Claude_Review_2026-12-23.md) · [A0/L1 binding](UPMS_Owner_Binding_Gate_B_Rounds_A0_L1_Sparse_2026-12-21.md) · [A1/A2 binding](UPMS_Owner_Binding_Gate_B_Rounds_A1_A2_L2_Stop_Signal_2026-12-22.md)

## Changes and evidence by item

| Item | Prior coverage, PB2 change and witness |
|---|---|
| 1 · F-PB1R1-01 | PB1 counted open-deleted WAL. A denied process fd-directory open now retries for up to one second at 10 ms intervals. A PID must be positively gone before a missing directory is skipped. The existing unreadable-WAL test uses a real exited child, observes the kernel denial and collects the child before the retry. A live refusal still holds. Native counts are below. |
| 2 · F-PB1R1-02 | PB1 had all five checks in code. Its WAL, anchor restore and peer tests now assert both nested WAL directories, a denied descriptor, a denied listing, the sampler PID on each restore branch and the returned PID independently of UID on source, anchor and verifier. |
| 3 · I-1 | A0 covered unenrolled ordinary and prospective paths, and PB1 joined scope pins. The existing scratch classifier now runs on the enrolled route before admission or endpoint creation. The fixture helper admits its exact socket, anchor and selection provisioning operations. The nonce publisher checks current readiness and v2 root inode and device at the canonical scratch root before its existing intent-bound actions. Witnesses are `test_A5_enrolled_host_refuses_unplaced_scratch_operands`, the enrolled `--kit` extension to `test_U0_restore_archive_and_key_on_scratch_refuse_before_they_are_read`, `test_T6_socket_writers_require_project_and_physical_headroom` and `test_W19a_W19b_W19e_registered_lower_callers_do_not_compare_historical_device`. The complete A5 actual-entry matrix and installed B-3 join remain open. |
| 4 · §9.4 | Part A proved discriminating scope views and root charges. PB1 exercised physical PREPARE. PB2 compares block and inode demand independently on the fixture path for socket provisioning and postmaster socket birth, for anchor and selection directory creation, and for fresh initializer and selection envelopes. It also charges Verify's physical plan at the root. The socket witness tests each cluster, and the native fixture exercises the fresh-directory boundaries. The runtime checks still lack a bound incremental demand through the worst authorized stop for the running clusters. The source, anchor and verifier §B5 boundary checks remain open. |
| 5 · I-4 | The supervisor-first instance anchor and verified-unmapped disposition existed. Binds now reject cross-mode reuse. Owner-first policy reads the persistent projections, owner history and policy through instance pins, without scratch inventory or nonce reads. Mounted disposition uses its own bind and holds when copy facts require scope pins. `test_layout_owner_policy_keeps_its_anchor_with_aliased_backup_and_unknown_stage`, `test_layout_mapped_fallback_checks_backup_before_endpoint_locks`, `test_SC1_restricted_observation_requires_exact_pins_and_unmapped_slots` and the C6 T4 test exercise these routes. A9's owner paths continue through the STUB. |
| 6 · §13 | PB1 already refused residual verifier siblings and nonempty initializer destinations. The helper rejects a provisioning operation assigned to the wrong endpoint. The fresh-directory fit checks sole ownership of the scope contents before initialization or selection publication. Positive fixture evidence does not grant residue credit or installed authority. |
| 7 · §§14 and r2 §9 | A2 enumerated scope roots but refused scoped copy forms and obligations. Inventory now derives `Copy.scope` from §4.1, observes present and prospective forms under that scope, and refuses reserved names at the wrong level. Conflicts compare `Copy.path` in both directions. READER handoff joins the reconstructed destination to the exact scope pin before its existing hold. Witnesses are `test_scope_inventory_holds_unplaced_copies_and_checks_option_a_entries`, `test_W47d_present_and_prospective_copy_overlap` and `test_option_a_preserves_installed_reader_and_initializer_holds`. |
| 8 · §§15 and r2 §11 | The prior sampler and stop-tail tests distinguish the WAL limits, and PREPARE already rejects unproved capacity. PB2 distinguishes direct provisioning `EDQUOT` and `ENOSPC` with a passing recheck. Failed anchor restore attempts stop feeding and drain the restore client, sample the stop tail, and request a stopped-state readback while preserving the first failure. `test_T6_socket_writers_require_project_and_physical_headroom` and `test_failed_anchor_restore_takes_stop_sample_before_success_boundary` exercise these paths. T14 still needs a distinct attempt record for each of the four fault classes, a separate verified boundary mismatch, quota attribution to a line or the whole cluster, and positive drain and stopped-state evidence through admitted cluster failures. |
| 9 · §§16 and r2 §12 | Part A's v2 grammar, current-boot join, private-row replay hold and lawful earlier-boot exits already own migration. `test_T4_v2_grammar_and_owner_readers`, `test_T4_prepare_requires_current_v2_on_the_actual_entry`, `test_A1_scope_and_publication_cuts` and `test_A7_C3_exit_and_close_priority` cover those boundaries. PB2 adds the same v2/root requirement to the nonce effect. No retrofit or retagging route is added. |
| 10 · carried findings | F-A0-02 takes the A0 scan, parent and device rules on enrolled routes. F-A0R1-02 has an actual restore-entry witness on `--kit`. F-A0R2-02 uses the same normalized classifier on each scratch role. F-SR-04 uses one complete readiness verification per descriptor-session revalidation and joins the remaining role descriptors to that proof. C6 T4 asserts the call count and the ordinary routing test measures the call fan-out. Installed latency remains unmeasured. |

## §10.4 caller bindings

| Caller | Witness and status |
|---|---|
| `gateb_b0d_launch.py` | PB1 hash and descendant/placement witness retained. `test_launch_rechecks_scope_and_child_under_allocation_locks` exercised the same checker. |
| `gateb_b3_glue.py` | Final pre-exec socket and initializer fit joins after operand checks. The socket and native E24 tests cover the fixture route. Ongoing cluster writer fit stays open. |
| `gateb_b3_workload.py` | Existing endpoint, peer and operand checks plus `require_scope_fit`. The socket case checks both resources and mount-root fit. The native fixture covers initializers. Complete §B5 writer fitting stays open. |
| `gateb_b3_helper.py` | Operation/endpoint provisioning, the selection descriptor join and failed-anchor stopped readback. Native selection and the provisioning/failure tests cover the listed seams. Actual quota-triggered cluster drain is open. |
| `gateb_b3_capacity.py` | Real delayed child collection and scoped WAL inventory. The repeat campaign covers real PostgreSQL restore boundaries. Transient and through-stop qualification are T15. |
| `archive.py` | PB1 established the selection binding. `test_failed_anchor_restore_takes_stop_sample_before_success_boundary` verifies PID, drain and cleanup calls. It does not exercise a real quota stop. |
| `gateb_recovery.py` | Scoped inventory, nested wrong-root holds, and two-way conflicts covered by the two recovery tests above. The scoped scan tests include each mount and scope, missing scope roots and nested copy and socket lock names. |
| `gateb_entry.py` | Actual entry and restricted-bind witnesses in items 3, 5 and 10. A new installed B-3 intake is held. |
| `gateb_adapter.py` | The default observation carries the verified readiness projection. Restricted policy and disposition keep their separate evidence paths in the integration tests. |
| `gateb_nonce.py` | The nonce prefix witness checks current readiness and the v2 root identity for all three scratch roles, under the existing intent validation. |
| `gateb_host.py` | Root identity now travels with the readiness observation. The scope availability reader reuses the discriminating view. The owner pin below rebinds the file. |
| `gateb_storage.py` | Existing v2-only decoder and owner join retained. T4 grammar and migration fixtures exercise the unchanged pin. |
| `upms-luks.sh` | Host module digest rebound. Scope, policy, restore and exit tests use the STUB. |

## Acceptance across Parts A and B

| Row | Result | Evidence and remaining coverage |
|---|---|---|
| A1 | Met | `test_A1_scope_and_publication_cuts`, `test_A1_other_roles_continue_before_storage_is_read`, W04i and W04j. Role cuts use the first scope in each role, with the independent all-scope policy sweep at T3b. |
| A2 | Met | `test_A2_forward_S5_and_exact_marker_absence`, including malformed journals and separate marker observations. |
| A3 | Met | `test_A3_each_replay_edge_refuses_before_its_effect`, including S7 v2 mismatch and markerless settled hold. |
| A4 | Met | `test_A4_three_boots_and_predecessor_refusals`. |
| A5 | Partly met | A0 U0, enrolled operand and kit cases, nonce root and fixture helper. The enrolled ordinary missing-marker refusal also runs in W11/W20. The rest of the C3 markerless and C6 admitted-writer entry matrix is open. |
| A6 | Partly met | Owner-first and supervisor-first policy, mounted and unmapped disposition, the unknown-scope hold and cross-bind tests. The complete actual-entry mode matrix and guard mutants are open. |
| A7 | Met | `test_A7_C3_exit_and_close_priority` and W04i/W04k/G03. |
| A8 | Met | `test_A8_T8_checker_holds_before_teardown`, retry and markerless controls, and A1 U7. |
| A9 | Partly met | W04h/RB02 policy projection and taint, W09 owner restore and SC1 disposition. No complete single-condition C1–C3 matrix for every owner operation. |
| A10 | Partly met | `test_A10_T7_adoption_and_readiness_are_separate`, the surviving-postmaster sidecar case and A1 U1–U6. The device witness models the entry type. The ordinary and routine-sidecar controls are strongest on the socket case and are incomplete across all residue types. |
| T3a | Met | `test_reboot_policy_violation_records_all_current_scratch_generations`. |
| T3b | Met | `test_T3b_policy_is_sampled_at_every_tag_and_limit`. |
| T4 | Partly met | Part A v2 producer/reader and enrollment cases, PB1 entry/PREPARE pins and PB2 nonce. Installed writer-v2 join remains held. |
| T5 | Partly met | `test_T5_status_refuses_each_scope_identity_change`, `test_T5_owner_scope_observations_do_not_read_privileged_quota`, entry pin trace and PB1 checks. Complete supervisor read trace remains open. |
| T6 | Partly met | Part A root deduction, PB1 physical PREPARE and PB2 fixture fit. Every writer, §B5 boundary, and stop allowance remain to be shown. |
| T7 | Met | A3 pre-readiness charges and `test_A10_T7_adoption_and_readiness_are_separate` used fixture scope accounting. |
| T8 | Partly met | A8 checker, T4 enrollment, scoped copy and wrong-root observations. Each scratch mount and scope has independent wrong-level copy and sidecar witnesses, with missing-scope and nested-directory cases. Full live sidecar inventory and all guard permutations remain open. |
| T9 | Met | `test_W47d_present_and_prospective_copy_overlap`, scope/attempt mismatch, wrong generation and slash-basename refusals. |
| T10 | Partly met | PB1 option (a) and selection descriptor, plus native E24 selection and anchor restore. Installed READER remains held. |
| T11 | Partly met | PB1 packet/operand cases and actual native launches plus the PB2 peer-PID witness. Complete post-birth and installed scope qualification remain open. |
| T12 | Met | `test_socket_and_lock_path_limits_apply_before_creation_and_connect` and actual 107-byte sockets in native E24, with the 112-byte lock filename. |
| T13 | Partly met | `test_verifier_init_requires_empty_held_directory`, native initialization and the exact scope check. Installed verifier admission stays held. |
| T14 | Partly met | Fixture direct writer errno distinction and the failed anchor restore stop path. Separate records, quota attribution and positive drain and stopped evidence through failure remain open. |
| T15 | Not run | Separately authorized kernel, durability and full-bound WAL campaign. |

## Tests and mutants

The delivered tree completed 20 native attempts and 40 anchor restores, with zero refusals and zero skips. Each attempt exercised both the tenant and canonical restore. Every dump was 44,008,452 bytes. PostgreSQL 16.15 used real Unix sockets and the fixture's modeled quota substrate. The final B-3 module also ran the case once. Two earlier candidate campaigns each completed 10 attempts and 20 restores, with the same dump size and zero refusals or skips. Logs use `delivered-native-01.log` through `delivered-native-20.log`. The two earlier series use `native-` and `final-native-`, each numbered 01 through 10.

On the same ordinary-admission routing fixture, the earlier export made 122 readiness observations and PB2 made 21. The v2 entry test checks one complete verification per descriptor-session revalidation. Logs are `readiness-before.log` and `delivered-core.log`.

| Module or group | Ran | Skips | Expected failures | Result |
|---|---:|---:|---:|---|
| `Gate B routing + recovery + nonce` | 120 | 0 | 0 | OK |
| `test_gateb_b3_glue` | 118 | 0 | 0 | OK |
| `test_gateb_b3_capacity` | 4 | 0 | 0 | OK |
| `test_gateb_upgrade` | 55 | 0 | 0 | OK |
| `test_gateb_protocol` | 55 | 0 | 0 | OK |
| `test_gateb_adapter` | 44 | 0 | 0 | OK |
| `test_gateb_host` | 56 | 0 | 0 | OK |
| `test_gateb_storage` | 48 | 0 | 0 | OK |
| `test_gateb_b0d` | 48 | 0 | 0 | OK |
| `test_gateb_enablement` | 14 | 0 | 0 | OK |
| `test_gateb_owner` | 110 | 0 | 0 | OK |
| `test_gateb_scope_a2` | 31 | 0 | 0 | OK |
| `test_gateb_integration` | 49 | 0 | 0 | OK |
| `test_gateb_l0_kit` | 11 | 0 | 0 | FAILED (failures=9) |
| `test_fixture_host` | 3 | 0 | 0 | OK |
| `test_archive_ops` | 32 | 0 | 0 | OK |
| `test_backup` | 114 | 0 | 0 | OK |
| `test_replica` | 62 | 0 | 0 | OK |
| `test_restore` | 41 | 0 | 0 | OK |
| `test_restore_assembly` | 44 | 0 | 0 | OK |
| `test_serving_exclusion_db` | 16 | 0 | 0 | OK |
| `test_upgrade_image` | 45 | 0 | 0 | OK |
| `test_upgrade_matrix_db` | 5 | 0 | 0 | OK |
| `test_upgrade_source` | 17 | 0 | 0 | OK |

The selected successful runs in `pb2-module-counts.log` total **1876 tests, 2 skips and 0 expected failures**. Native repeats and mutants are separate. These counts cover the affected-module campaign. The merged full-suite run is a later gate.

The L0 kit run rejected the fixture evidence directory because it is beneath a Git ancestor. The task allows writes only in this export, so the successful outside-Git L0 controls were unavailable here. `final-test_gateb_l0_kit.log` records the 11-test run and its nine failure entries. The B-3 capacity tests were rerun on real Unix sockets with a short descriptor path into scratch after the initial pathname-length errors. The 16c8f test runner completed and printed its sentinel before the outer scratch wrapper reported a shell error. Its completed unittest count is included. No owner tool ran outside its STUB. All 14 owner pins matched.

## Scope, findings and choices

The tools confirmed the delayed child collection case, the earlier gap in nested deleted-WAL coverage, and the five PB1 witness gaps. The first owner-policy revision lost generation-history inputs. The final bind preserves the existing projections and history while omitting scratch inventory. In the enrolled restore witness the CLI exposes `schema_unsupported` under r7 E-3. The linked entry reports `scratch_target_unadmitted` before the endpoint effect. The initial physical fit asked for the scope root charges twice at exact headroom. The delivered fit credits the five verified roots once against the full Verify physical plan and credits only verified empty scope and child directory charges in project headroom. The repeat campaign uses 84,000 rows in the existing native fixture to exceed 40 MiB. No agents ran.

I produced and reviewed fixture results and prepared gate evidence. The examined surface was the owner STUB, scoped read and placement paths, real PostgreSQL 16 client and postmaster processes over Unix sockets, a real exited child, and fixture filesystem and quota-counter perturbations. The native case models cgroup placement and readback. Its initializer witness translates ownership only for the pinned runtime files in a sandbox that maps root to the overflow UID. Physical scratch mounts, quota enforcement, crash durability, clocked WAL transients, worst-stop expansion, installed custody and deployment, and the held writers are outside that envelope. I counted a difference as material if it changes admission, failure handling, the surviving state, or the evidence supporting a gate.

I tracked five successive product states from the export for this report. I did not record a separate identity for each intermediate edit. The first repaired the WAL scan and supplied the PB1 witnesses. The second joined enrolled admission, recovery copy scopes and restricted observation. The third preserved owner history after the policy regression and added the fixture writer checks. The next state adds scope binding at READER handoff and the anchor drain and stopped readback. The delivered state credits the verified scope roots in the physical fit, with a passing exact-headroom control. I also revised fixture controls after seeing pathname, policy-history and failure-path results and widened the T8 wrong-level matrix on the delivered product tree. Early module runs could span edits and are excluded from the delivered counts. The criterion was the ratified refusal and its first effect, independently of fixture success. There was no held-out dataset. The simulated fault inputs and the native dump size were fixture choices.

The final mutant run branched from the delivered guards. Its ten distinct paired control methods passed. Each of the 33 isolated one-edit runs failed its witness. The earlier exploratory and intermediate campaigns used 24, 29 and 31 edits. Those runs overlap the final campaign and are excluded from its total.

| Edits | Reachable controls |
|---|---|
| WAL grace, either nested directory omitted, listing or leaf denial ignored, restore PID dropped, returned PID ignored | The exited-child, WAL accounting, restore and three-cluster peer tests in items 1–2 |
| Enrolled target classification removed, restricted mode allowed to cross | The enrolled A5 loop and mounted/unmapped disposition checks |
| Scope join, nested copy walk, wrong-level sidecar handling, either direction of conflict, scope in the obligation check, scope pin at READER handoff | The scoped inventory and conflict tests and the installed READER hold control |
| Nonce marker, v2, root inode or device checks dropped | The scratch nonce prefix test across all three roles |
| Project or physical block or inode demand removed, either physical root charge deducted incorrectly, pre-effect fit omitted, EDQUOT folded into the write-fault result, wrong or unplaced socket producer allowed | The socket fit and fault case on source, anchor and verifier |
| Drain or stop confirmation omitted | The failed-anchor restore control |

The 1,023-byte lock check from PB1 is structurally redundant for the bound names because their socket must be at most 107 bytes and the lock suffix adds five. It has no independently reachable failing boundary under the existing socket cap. No other equivalence is claimed. Mutants do not cover every acceptance predicate or every scope/role combination. `mutant-controls.log`, `mutant-summary.log` and the individual `mutant-*.log` files preserve the controls and results.

## File digest manifest

I verified the earlier column directly against the read-only blobs at `b772a33`. The file's own digest is recorded outside it in the accompanying reply.

| File | Earlier SHA-256 | PB2 SHA-256 |
|---|---|---|
| `ops-draft/upms-luks.sh` | `1e90937b2eb017e5653e35cf864211edc739422d8f93776c94fbf140949a0a50` | `ac52112faff0878894ee4f6a792e20d2590e58f19aef10e50c7aa65902677103` |
| `src/upms/archive.py` | `42e98e4bf1f647e372918832dde32bc064bda132f81224885661e68b4b606414` | `68a76f8b48aa90781917614836ee8ea3ecd1f723a6bf53382a8bc249e2f7074a` |
| `src/upms/gateb_adapter.py` | `836e3706a72e656974edc0727253d818e35524b09312c7aa058c581eb383a9b4` | `67d6d23fa034ab9ea72eafc88fdfdf6f744e39a4f6376ef31e2c23859d6b8b9b` |
| `src/upms/gateb_b3_capacity.py` | `16ca88f843d1098a1dbff147c17547cc639830bcc90cfd1e0616ab9d643f07b8` | `1a09a0837a1779ab11c1a1b08009f7e83267fd0d578049f07fce56651408f820` |
| `src/upms/gateb_b3_glue.py` | `3acaf84e54fcb44957b17c3f35c30e72b8ffc3900c429541b5c18f75fa33c5e5` | `0df55746ebbaf08cbb04234efd490a3d3cf1770e9e56db7cfbc7d1e2e1ac6e17` |
| `src/upms/gateb_b3_helper.py` | `823e23334a8be6bb1755865221685db2c8b8387a52f36e73d1ce0ced7567bb9a` | `e141ef862b63d543490e5f02f7bfd6e954d62d6e0d3d7471bc3ce8a81d44f7e8` |
| `src/upms/gateb_b3_workload.py` | `d071541cae8696b1d56f72a2efe5b65ec5882fefae653ae39355340726e76508` | `56d93f95ab8220b2faf1932f4e8a240adc962dc3bc432f020ddad8a889ea511d` |
| `src/upms/gateb_entry.py` | `98c25f1aaa1512555eab840805a779eb41ed54de6226ae51b431264d0dff3401` | `ed5cf9b88c6486675dd1200abc7b33eabd6e3731bca2eebbf80648060270aa80` |
| `src/upms/gateb_host.py` | `93509f94778c353b38fd6f602b9f707aa66324e9d0fd4cfb2cff026d18da5673` | `b64ddfdcbf3ccd6e8c4e035e462e2cfb0fa3ae33c4b4744d625660a9892d8d50` |
| `src/upms/gateb_nonce.py` | `d5dc0bca8dada980883168c75e76339c8b1092e7303f59c6c79123e61ab17b26` | `072537595f2df36dfbd834c20f78f1363e7e4699124ee03ea97d1aebb3422fb6` |
| `src/upms/gateb_recovery.py` | `af9a9538631d432f6470c6198f71cd1eaa4381f5a6b11528a3f45725b5abfb81` | `68751420781004fae2d5084013cfd95ef5395790f4610cc9c0380a38376e079a` |
| `tests/test_gateb_b3_glue.py` | `246c4a9172bd2b91b985dfb6eec77797b65ef88579d38238d2eb1e098873feea` | `38797b4acaee43e08efe967c5ad5c626e31a3736abe5e89332c9b1dffb36084c` |
| `tests/test_gateb_integration.py` | `b29deca9f86f34cf40735f90dfa421fac825a523daed9be55102a2e0173971b6` | `b535580d783f6be191f036b56f8dbb097ed62532e4217f6566ad52e804aba8b6` |
| `tests/test_gateb_nonce.py` | `d2b21d64e663d8b0b47710bf844fdf6ffa237042ba379b460214c998c8eb768a` | `eab4e2cbea64ad43125b2c4540dcbdfe5dc1e2114ae74ad489ab6dba7d588b75` |
| `tests/test_gateb_recovery.py` | `b0948f5f7508efb9d84451e8168546f057b5bc90132214fcc8f884129d37640c` | `94fe33367faedf12b950c23e845865e4e78c261bde756adaf4efd7ef6350372e` |
| `tests/test_gateb_routing.py` | `a438e0b029ebacca660e0986a9497fb903528746a518ef7802b7145d34485d94` | `d7d2d6789c01ec972ea8a41ed28a30d2140071c22071d6c4403f42270c89eab2` |
| `tests/test_gateb_scope_a2.py` | `40de70984def159f231e2ede9b73f214f821844e2083b4359a4408626dba9ff0` | `477feb480c031bc51b88456a2681628b25847e078bdb7a981675c65ee23f19e5` |
| `tests/test_gateb_upgrade.py` | `ee8cc4573b895508c285ee61e8daae5290d63224b914ba4a6e1ca59d89f687e3` | `d35d7f0b385faef3b7b391975e3a6a032174ffc2fa44466f9c380ae599dd3cca` |
