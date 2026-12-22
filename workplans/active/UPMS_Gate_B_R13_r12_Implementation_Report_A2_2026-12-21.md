# UPMS Gate B R13 r12 round A2 implementation report

SSDP 7.2.1 · Owner fixture candidate on the export of `3f91e3515df1bc752ae284be28b7b57f86f08270` · For Claude review

The owner ratification binds scratch amendment r12 at `0358bb4cf0e8f7ee0880969bf8159aa5c19bde0f5cab887c926f7193dd2e9733`. This round uses the r7 scratch-use exclusion, its Erratum 1 and the owner's endorsement. The installed layout remains r5. The A1 R1 repairs supplied the last-use and mount-slot checks used here.

| Input | SHA-256 |
|---|---|
| [R13 r12 owner ratification](UPMS_Owner_Ratification_Gate_B_R13_Scratch_Scope_r12_2026-12-20.md) | `6bfa80dd8a43203e5cdfb2b788934d9cc1494acc495bb63a4783ab05f28881d6` |
| [R13 r12 Sol review](UPMS_Gate_B_R13_Scratch_Scope_Amendment_r12_Sol_Review_2026-12-20.md) | `755dca7c75ea3d45da5b98fbb262ad82c05fb6ae91b3da70837c5f5d6bd93fab` |
| [Scratch use disposition r7](UPMS_Gate_B_R13_r12_Scratch_Use_Exclusion_Disposition_r7_2026-12-21.md) | `376ee7c5d33f5437bfc58070e6e7154351c25f6c74335ec19157c46b4cadcbc3` |
| [r7 Erratum 1](UPMS_Gate_B_R13_r12_Scratch_Use_Exclusion_Disposition_r7_Erratum_1_2026-12-21.md) | `93f5373d3534d2354dc310c44a96d40190389d6bc153d8fb17e72ab9510bf294` |
| [Owner endorsement](UPMS_Owner_Endorsement_Gate_B_R13_Scratch_Use_Exclusion_r7_2026-12-21.md) | `26413861626614ff0a04a42ba117593e7a257b9835e6176a3cf0338c3c038915` |
| [A1 Claude review](UPMS_Gate_B_R13_r12_Round_A1_Claude_Review_2026-12-21.md) | `5b6053c1e1c77d63bd56f0a0244605a85e9c9da714236f352b8d29bca03114af` |
| [A1 r2 report](UPMS_Gate_B_R13_r12_Implementation_Report_A1_r2_2026-12-21.md) | `0f4799fd7eb0099bcd961b7fef32c3342680139e72fec73d50c6d7bee9a9f373` |
| [A1 R1 report](UPMS_Gate_B_R13_r12_Implementation_Report_A1_R1_2026-12-21.md) | `c23d4fc3cc72fe5dbf8ea556a900654f997f1e71c2870697a4b46a9bf94be46f` |
| [Installed layout r5 ratification](UPMS_Owner_Ratification_Gate_B_Installed_Data_Dir_Layout_r5_2026-12-21.md) | `11fc739dc2974a02b7052a15d49dfca408561e725594902d009fc02cd82105c8` |

## Implementation by clause

| Clause | Implementation | Witness |
|---|---|---|
| §4.1 / O-11 | `gateb_scratch.SCOPES` supplies the ordered role, project, limits and scoped child placements. The owner loads that module by digest before the v2 parser. | `test_O11_single_table_and_pinned_loader` |
| §6.1 / O-10 | Fresh S1 uses the existing mapper and formatter. S2 creates and owns the directories from the root descriptor and proves a zero project before tagging. Separate policy checks precede tag and limit effects. S3 syncs the scope descriptors, root, project quotas and filesystem in that order. It rechecks the tag, limits and S2 charge before writing and reading back the private rows at S4. The opening boot, generation, filesystem and device bind those rows. S5 uses its existing publication journal. | `test_O10_namespace_and_quota_sync_precede_private_rows`, A1, A2, T3b |
| §§6.2–6.4 / O-4, O-9 | The two replay edges independently require exact scratch root names, empty `lost+found` on the same mount, verified scope identities, accounting and enforcement, exact hard limits, zero soft limits and root-only charges. S7 also checks private/public equality. Status observes the marker verdict separately from journal recovery and starts no readiness publication. Earlier-boot storage is usable for predecessor classification only when exact private historical rows reproduce it. | A1–A4, A7 |
| §9 / O-5 | The v2 reader requires canonical bytes and the fixed row grammar. The owner joins exact private and public bytes. The host binds the rows to the current generation and checks them from live descriptors. Bounded record and marker reads use the owner-file reader under the acquisition. | T4, T5 and `ReaderStorage` |
| §8 / O-6, O-7 | `check_setup_layout` observes scratch from verified allocation roots and uses the unprivileged project view. Enrollment proves last use, then the v2 join and checker before any enrollment write. Teardown proves last use on every entry and checks still-mounted allocations before its next effect. Already unmounted allocations follow the durable teardown prefix. | A8, T8, U6, U7 |
| §7 / O-14 | Before readiness, an entry or an extra charge holds. Adoption proves last use, syncs the allocation, then walks pinned scope directories without following links. It compares type, identity, project, mount, links and charge. Its verdict leaves the readiness marker untouched. | A3, A10, T7 and U1 |
| §5 | The anchor fixture uses separate admitted and stop-tail comparisons for bytes and inodes. The first crossing records an admitted failure and starts the tail. The restore boundary keeps the original failure when it adds a stop-tail sample. The verifier fixture compares the structural terms and aggregate envelope. | `test_r13_wal_phase_limits_and_verifier_envelope` and the interrupted-restore fixture |

The provisioning check records the root's growth as project-0 occupancy. The live physical allocation view already charges that growth. The scope's recorded charge comes from S2 and must match after S3. The private rows alone are enough to forward S5. A process cut with a surviving S4 rename can reach that existing forward path, which syncs the successor private state before publishing the manifest. This witness concerns the visible process prefix. Real persistence across power loss is T15.

F-SCR12-01 uses the actual marker verdict. The positive process prefixes yield `current` or `absent` as appropriate. A surviving marker with malformed bytes yields `unproved`. The S5 cases separately check the repaired journal result and positive marker absence. F-SCR12-02 enters through authorized pre-seal `open` on an active enrolled fixture after the marker rename. It exercises the shared holder and orphan census separately and checks the post-seal refusal on a separate call.

The minimal Part B dependency is read-only inventory of the verified v2 scopes for ordinary entry. The former root-level inventory classified the scope directories themselves as unknown names and blocked ordinary entry outside scratch. The change preserves the sidecar checks and checks each scope from its held allocation during the scan. Restricted observers acquire no scope descriptors through this path. Mounted disposition that needs those scopes holds `recovery_copy_scope_unbound` before either projection. The verified-unmapped case still accepts an exact disposition. Before copy inventory on a markerless restricted call, a surviving policy receipt still requires its bound ledger witness. The scoped copy model, conflict reconstruction, stable writer and descendant pins, launch operand binding, nonce publisher binding and the O-12 package rebindings remain Part B work.

Part B must classify existing and prospective writer targets before the legacy return and bind the default route to readiness, current v2 and held descriptors through use. The restricted bindings must be specific to their operations and keep unknown copy evidence fenced. B-3 callers need the actual launch, operand, socket, temporary and producer bindings. The nonce publisher must prove its exact readiness, intent and root pin before its two names. Part B also owns the conflict and fault paths, migration, caller rebindings and A5, A6, A9 and T9–T14.

## Acceptance and independent controls

| Row | Control and witness |
|---|---|
| C1 | Fresh setup with the storage name absent. `test_O11_single_table_and_pinned_loader` and the setup side of A1–A4. |
| C2 | Fixture reboot followed by the installed-path STUB open. The old storage file stays on disk until S6. `test_A4_three_boots_and_predecessor_refusals`. |
| C3 | Active enrollment followed by a reboot and a cut before marker publication. `test_A7_C3_exit_and_close_priority`. |
| C4 | Separate never-enrolled setup followed by teardown. `test_A8_T8_checker_holds_before_teardown`. |
| C5 | Active enrollment with a supplied valid disposition and verified absent scratch mappings. `DispositionHost.test_SC1_boot3_projects_exact_disposition_then_owner_publishes_readiness`. |
| C6 | Active pre-seal enrollment with a current v2 record. `test_A10_T7_adoption_and_readiness_are_separate` and `test_A10_surviving_postmaster_sidecar_keeps_ordinary_result`. |
| A1 | `test_A1_scope_and_publication_cuts` plus W04i and W04j. Scope-step cuts use the first scope of each role. `test_A1_other_roles_continue_before_storage_is_read` checks the first S6 classification read. T3b covers each tag and limit effect independently for every scope. |
| A2 | `test_A2_forward_S5_and_exact_marker_absence`. The recovery compares the surviving successor state and serial bytes and asserts marker absence on its own. The added generation-history probe aligns the serial and journal digest while leaving one generation number unaccounted for. |
| A3 | `test_A3_each_replay_edge_refuses_before_its_effect`, with single-condition injections on both edges, including an entry inside `lost+found`, and a separate S7 v2 mismatch. |
| A4 | `test_A4_three_boots_and_predecessor_refusals` covers three distinct boots, historical file preservation and exact current-byte resumption. |
| A7 | `test_A7_C3_exit_and_close_priority` and the inherited W04i, W04k and G03 close-prefix fixtures. |
| A8 | `test_A8_T8_checker_holds_before_teardown` and the A1 teardown retry sweep. |
| A10 | `test_A10_T7_adoption_and_readiness_are_separate` and `test_A10_surviving_postmaster_sidecar_keeps_ordinary_result`. The ready-rename cut, shared-lock contention and unlocked process reference are distinct cases. |
| T3a | `OwnerStorage.test_reboot_policy_violation_records_all_current_scratch_generations` exercises the carried F-RB1-01 incident before fresh scope effects. |
| T3b | `test_T3b_policy_is_sampled_at_every_tag_and_limit`. |
| T4 | `test_T4_v2_grammar_and_owner_readers`, `ReaderStorage`, and the enrolled entry regressions. `test_T4_teardown_uses_its_private_scope_rows` shows a missing v2 can hold readiness while an independently eligible teardown finishes. Launch admission remains Part B. |
| T5 | `test_T5_owner_scope_observations_do_not_read_privileged_quota`, `test_T5_status_refuses_each_scope_identity_change`, the scope identity cases in A3, A8 and A10, and the marker/journal cases in A1 and A2. |
| T6 | `test_T6_scope_root_charge_is_a_deduction`, the discriminating-view and independent block and inode cases, and the inherited PREPARE physical-fit fixtures. |
| T7 | The entry and extra charge cases at each replay edge in A3. The attributed and unattributed adoption cases in A10. |
| T8 | A8, the populated-scope enrollment cases in T4, and the carried wrong-root refusal. Full prospective inventory and scoped copy classification remain Part B. |
| U1, U6, U7 | The inherited A1 and R1 cases run through the new walk and checker. `test_U6_U7_last_use_precedes_checker` checks the order. `test_A8_teardown_retry_checks_surviving_scopes` puts a single extra entry in a surviving scope after the teardown latch. The teardown sweep covers the latch, each unmount, close and backing deletion, and metadata removal. |

## Interrupted prefixes

| Cut | Status and surviving records | Next owner attempt |
|---|---|---|
| S1 usable mount through S3, or S4 temporary before rename | Marker absent. The private opening has no verified scope rows. A historical v2, if present, is inert. | `scratch_scope_unproved`. Never retag or resume provisioning. |
| S4 private rename and parent sync | Marker absent. Private rows present. No new public storage record. | Forward S5 using those rows, then the complete host-wide readiness checks. |
| S5 successor private state survives while the public manifest is still its predecessor | `load` checks and forwards the exact surviving journal. Marker absent. | Lawful per-role boot work, then S6 only once the full set is ready. |
| S6 temporary or v2 rename and sync before settled commit | Marker absent. The record name has either its predecessor or exact current bytes. | Classify the file once under O, replay, and publish in order. |
| Settled manifest before or after replacement with its journal present | Roll back to booting before replacement, or finish the committed settled projection after it. Marker absent in both cases. | Resume from booting or hold same-boot markerless readiness, respectively. |
| Marker temporary before rename | Marker absent. Settled prefix survives. | Same-boot readiness unavailable. An independently eligible teardown still checks and may finish. |
| Marker rename before parent sync, or after sync | Current when the surviving bytes verify. A present but invalid marker reports unproved. | A fresh last-use proof and adoption walk before reliance. |
| Teardown withdrawal, latch, unmount, close, deletion and cleanup cuts | The surviving teardown prefix carries its existing authority. No readiness is published. | Prove last use again. Check mounted allocations. Continue from the next verified effect. |

## Verification status

The runs use `nice -n 19 python -m tests -v` with the supplied PostgreSQL 16 bin directory and `PYTHONPATH=src:.`. A private mount namespace gives the scratch directory a short temporary name for Unix sockets. The fixture launcher sets both core limits to zero. The read-only checkout in that namespace protects the source while the fixtures run. The runner reported zero real-host probes on every completed run used below.

The source at owner digest `689d286283639c76a8e07b6d3a435441939b2fc694210a25cf71bc1fdc4e5b7e` passed an eight-method focused run covering S3 order, adopted and ordinary results, C3 exits, v2 enrollment reads, checker reads and teardown, and every quota policy edge. The A1 sweep on that source passed 164 process cuts across setup and later-boot open. A2 passed 24 S5 recovery prefixes and 120 malformed-prefix probes. A separate earlier A3 run passed 50 control and refusal cells. The final source adds the S6 private grammar check and ties adoption to the marker observed before its stop proof.

Four selected methods passed on the later snapshot with zero skips. They cover enrolled marker cuts, the closed switch after the boot fixture, malformed private evidence before S6, and actual PREPARE with absent, stale and restored v2 inputs. The two W04h policy-receipt backchecks passed on the repair that precedes scope inventory with the existing receipt check.

The final source passed eight focused methods with zero skips. They exercise the pinned table, the first storage classification read, eligible teardown with the v2 name absent, the checker on retry, last-use order, scope identity, the owner read trace and actual PREPARE.

The complete final owner suite passed 107 methods with zero skips. Its teardown sweep covers 35 kill prefixes, including the latch, every allocation's unmount, mapper close and backing deletion, and final metadata removal. At each retry with surviving state it re-proves last use and finishes from the remaining mounted set.

The complete final `test_gateb_scope_a2` suite passed all 21 methods with zero skips. A1 passed all 164 setup and installed-fixture-open process cuts. A2 passed all 24 S5 prefixes with six independent malformed-record probes per prefix, for 144 refusal cells. Each checked the surviving state, marker verdict and next owner result. A3 passed 54 cells covering both replay edges, including the `lost+found` residue case and the separate S7 v2 mismatch. T3b passed all 14 separate pre-effect policy injections.

The protocol model suite passed all 55 methods with zero skips. It ran earlier in the round. Its model, test and host-witness source files are byte-identical to those at delivery.

The complete final-source Gate B runs below collected 722 methods. They passed 716 with six skips. The `b3_glue` skips are optional E24 workload cases that require the relocatable build and `patchelf`.

| `tests.test_gateb_` module | Ran | Passed | Skipped |
|---|---:|---:|---:|
| `adapter` | 44 | 44 | 0 |
| `b0d` | 48 | 48 | 0 |
| `b2_classifiers` | 7 | 7 | 0 |
| `b3_capacity` | 4 | 4 | 0 |
| `b3_glue` | 108 | 102 | 6 |
| `classifiers` | 6 | 6 | 0 |
| `enablement` | 14 | 14 | 0 |
| `host` | 56 | 56 | 0 |
| `integration` | 46 | 46 | 0 |
| `l0_kit` | 11 | 11 | 0 |
| `layout` | 4 | 4 | 0 |
| `ledger` | 19 | 19 | 0 |
| `lock` | 8 | 8 | 0 |
| `nonce` | 24 | 24 | 0 |
| `owner` | 107 | 107 | 0 |
| `recovery` | 26 | 26 | 0 |
| `routing` | 66 | 66 | 0 |
| `scope_a2` | 21 | 21 | 0 |
| `storage` | 48 | 48 | 0 |
| `upgrade` | 55 | 55 | 0 |

The preceding owner script at digest `182656f15403486546965c6ca0b22718a33f0048f3f34e7abe706670219e1739` also passed 46 integration methods with zero skips. The final owner script adds the `lost+found` replay check.

The complete caller regression on final source collected 866 methods. It passed 735, skipped 129, and reported two environment errors in `test_increment16c8b_db`. Each was a `KeyError` for its unset asset-directory variable. Both methods passed in a separate run with the pinned local assets and zero skips. The initial 129 skips comprise 121 for embedding prerequisites, six for the reference tokenizer and two for host namespace or syscall prerequisites. Every completed invocation used for delivery reported zero real-host probes.

| Caller module under `tests` | Ran | Passed | Skipped | Errors |
|---|---:|---:|---:|---:|
| `test_archive_ops` | 32 | 32 | 0 | 0 |
| `test_backup` | 114 | 114 | 0 | 0 |
| `test_credentials` | 9 | 9 | 0 | 0 |
| `test_deletion` | 38 | 38 | 0 | 0 |
| `test_fixture_host` | 3 | 3 | 0 | 0 |
| `test_increment10b_db` | 37 | 0 | 37 | 0 |
| `test_increment16b` | 35 | 34 | 1 | 0 |
| `test_increment16b_db` | 24 | 24 | 0 | 0 |
| `test_increment16c5_db` | 21 | 21 | 0 | 0 |
| `test_increment16c5_round1` | 12 | 12 | 0 | 0 |
| `test_increment16c6c` | 10 | 10 | 0 | 0 |
| `test_increment16c6c_db` | 83 | 82 | 1 | 0 |
| `test_increment16c8a_db` | 31 | 21 | 10 | 0 |
| `test_increment16c8b_db` | 88 | 35 | 51 | 2 |
| `test_increment16c8c_db` | 22 | 4 | 18 | 0 |
| `test_increment16c8e_db` | 13 | 9 | 4 | 0 |
| `test_increment16c8f_db` | 17 | 12 | 5 | 0 |
| `test_keys` | 24 | 24 | 0 | 0 |
| `test_migration_contract` | 44 | 44 | 0 | 0 |
| `test_replica` | 62 | 62 | 0 | 0 |
| `test_restore` | 41 | 41 | 0 | 0 |
| `test_restore_assembly` | 44 | 42 | 2 | 0 |
| `test_upgrade_image` | 45 | 45 | 0 | 0 |
| `test_upgrade_source` | 17 | 17 | 0 | 0 |

Some preliminary processes read source files while I was rebinding the owner pins. They failed with mixed-source pin errors. The counted fixture runs use read-only snapshots. A preliminary protocol suite continued in the background when I started three later runs. That overlapped four test runners and exceeded the requested limit. I stopped the extra runner when I found it. The continuation runs kept at most three invocations.

## Findings and evidence envelope

- The original inventory interpreted a scope directory as an unknown root entry. The read-only inventory change above preserves ordinary admission for a clean enrolled generation and the existing sidecar verdict for an otherwise valid PostgreSQL socket.
- A scope quota xattr can make the fixture mount root grow. The implementation records the growth and samples through the physical root view. The scope record contains each scope's own charge.
- The status history check used to consume the marker projection before printing the verdict. A present invalid marker now reports `unproved` with a failing exit status. Valid and absent verdicts still pass through the owner-history back-check. Journal recovery remains in `load`.
- A malformed private instance-project row could otherwise survive the join through S6 and fail only on marker readback. The producer validates the complete derived record before S6. The final control checks the first blocked effect on the real STUB route.
- The in-process owner loader puts its pinned package in the process module registry. A class-level integration run exposed a fixture that left that registry in place for a later test. The integration fixtures now restore it at the test boundary. The previously failing test and its preceding boot fixture passed together under the final code.
- A replay review found that enumerating the mount root proved the name `lost+found` but could not prove it empty. Both replay edges now pin and check that directory. The checker already checked it independently.
- The earlier reopen fixture expected a cut at `mounted-verify` to resume. That cut precedes durable scope rows. It now witnesses the hold, and a separate cut after private row publication witnesses forward recovery. The synthetic abandoned-open fixture also removes the current-boot v2 left by its helper before it exercises the earlier opening prefix.
- Two broader restore methods use `UPMS_E5_DIR` and `UPMS_TOKENIZER_DIR` directly. Both passed when rerun with the project-local assets after verifying their pinned digests. The asset inputs account for the change between those runs.
- No ratified rule required a serious challenge. The tooling produced fixture results and source findings. No other agent ran in this round.

I produced, ran and reviewed fixture results and prepared the fixture evidence in this report. The examined controls include filesystem namespace and file-descriptor observations over disposable directories, the modeled kernel quota interface, the selected owner process cuts, actual advisory-lock contention, and the PostgreSQL 16 fixture routes. The host checks used synthetic mount and device observations. The program exercised real process and regular-file effects inside the fixture. The phase comparison cases used fixture observations of WAL charges.

The null envelope excludes real loop or dm devices, kernel-backed quota and ext4 crash durability, installed owner authority, installed lifecycle custody, delegated cgroups, real reboot, installed writer fitting and Gate C. The anchor sampler still uses its existing fixture subset of visible WAL files. Full WAL directory and open-deleted accounting, transient peaks, the supervisor's through-stop cadence and positive stopped-state classification, and verifier initializer accounting require their own T15 evidence. The Linux 6.12 sources were used to check the descriptor quota dispatch and filesystem project-view semantics, as source evidence. [Linux quota dispatch](https://github.com/torvalds/linux/blob/v6.12/fs/quota/quota.c) · [ext4 project view](https://github.com/torvalds/linux/blob/v6.12/fs/ext4/super.c)

The fixture character-device case projects the entry type and forbids opening it. T5 covers owner observation and the entry's v2 checks. A complete allowed-read trace through the supervisor remains open. T6 has the scope-root deduction, physical fit and project-view checks. Its writer fit cases for open-deleted and delayed allocation remain open. T8 has checker and wrong-root witnesses. The full resolved/prospective scoped copy matrix belongs with Part B. The A10 fixture repeats ordinary admission and the next owner attempt on the actual socket sidecar case. The other residue cases exercise the owner paths and compare the published readiness verdict.

Installed `setup` and `open`, scratch writer placement and admission, spool and diag writers, `anchor-init`, `verify-init`, `verify-restore`, positive READER, line 115 co-residence and a project view that cannot discriminate all stay held. A same-boot markerless settled prefix also holds. T15 and product-owner binding have separate authority.

## Variant lineage

I evaluated successive forms of one implementation. The first fresh provision required no mount-root allocation growth and failed on the fixture xattrs. A successor accounted for that growth and passed a setup smoke test. The live v2 descriptor checks followed. Wider routing and entry tests then exposed the former inventory and fixture compatibility problems. I added the read-only inventory bridge, corrected marker status handling, and reran the scope, publication and history controls. The later source validates the whole private derivation before S6 and uses the marker observed before its stop proof for adoption. Two further revisions restored the policy receipt precedence and made mounted restricted disposition hold on unknown copy evidence. The last replay revision checked the directory behind the `lost+found` name at both S6 and S7. These are ten successive execution checkpoints, including bug fixes. The selection criterion was the ratified effect order, exact refusal and surviving bytes at each boundary, plus the existing outside-scratch controls. The alternate guard edits below are separate and were never delivery candidates.

## Paired guard trials

Each edit ran alone against the final source with a passing clean run of the same witness. The owner or module pins were recalculated when needed to reach the changed branch. The digest names the edited source bytes. Of 58 final guard edits, 57 were caught and one equivalent edit passed. The final batches used 39 passing clean-control invocations. Across all waves I ran 96 mutant executions and 62 passing clean-control invocations. The earlier executions included three reruns after tightening the witnesses and two policy and disposition edits rerun here on final bytes. An earlier harness command failed before it reached an executable witness.

| Guard edit | Mutated SHA-256 | Result |
|---|---|---|
| Skip the mount-ID comparison for `lost+found` during replay | `b67689307de44897ff9bb356e5afd6c5d75fa3e46e20840bf56aec9f97279a00` | Caught |
| Skip the emptiness check for `lost+found` during replay | `90f4afb5e433eddd2864e430979a12d204fb9b1abc9a15f32d5dc4b9874e9746` | Caught |
| Drop the policy receipt check before restricted scope inventory | `c08c68fea92ea53eb2d070c54392a83c5dd1b7f009169e3039e39a1f236a8872` | Caught |
| Let the restricted mounted disposition pass the scope-evidence gate | `6e2ef63d91a619694d1c03f4f8efbc69cce9f392a8e19dabd1b475e0bc550697` | Caught |
| Declare a second complete scope table in the recovery module | `7cb637d58e9d120363506cc730691b98250301203cdb4958e0bbe47e8c64033a` | Caught |
| Skip the checker after the teardown latch survives | `c054d76af9b44f2462f616ba2b513efad9637aefe256bad99daf6e8e3a164bcb` | Caught |
| Run the checker before the teardown last-use proof | `12b3b7971a92a941dae1e0454151d0bc361275d7c9f6f699842792227ec13403` | Caught |
| Skip the first enrollment last-use proof before the checker | `1196637af0cdcfe39a3743e69da8f8661c62e2e19ee77726673ea1c1348a24c6` | Caught |
| Use the observed digest for the scratch module instead of the bound digest | `fe78ae805c0e17a710a328a654eb8861b540af916b5d8f280d500a2b3467f1bb` | Caught |
| Skip the scope directory sync | `225eb68eac11dd9198142e72725ddbdd2b28ffbf1a1acc25412c69a9341d2d00` | Caught |
| Skip the mount-root sync | `be1b0fd6478712025db6b6864a6b8cbd173064796add55f2cb08030adbfbce42` | Caught |
| Skip project quota sync | `0418a577f0b12bd7828c3c04c88828fd56a1565f3e52509c09044a9070cbc9e9` | Caught |
| Skip filesystem sync before the durable readback | `19cc4fdf231ca03b0105fb12f0deef001045cd262ac2d013cef7672479d68890` | Caught |
| Omit the first replay | `351a3e075e82dfa6575aaccc02a94cf27704c5ec3b87309a6ef3954ea31b6886` | Caught |
| Omit the second replay | `c59648e5b02a7d2f593af212a4400077b7f0ea8caf8fb8badd34e15fa6ac0243` | Caught |
| Omit public and private equality before S7 | `bb79f438ff77ad5f026a6bac4af68f3f30194286210db23812f1d3713ae8559f` | Caught |
| Reverse the enumerated root names before the set comparison | `b2b69d4c44b937067292a6bb6f9c74d6d4af332facf22bf20257f783f02721fa` | Equivalent |
| Skip the early hold on a usable mounted opening without private rows | `5ca52f25b71a7cd9eebadeee99a9fdf47353d829adc9e076bdac43e945448c5a` | Caught |
| Skip the project-zero check | `e077954473c70dd9acf170be44ab9dd03961d330e743e1bc0853d4a5862bba19` | Caught |
| Skip the mount-root inheritance check | `e9e71600099efe71107724a5646a08cc29624051d6403936f6fd540429fe5e50` | Caught |
| Omit validation of the derived record before S6 | `6b1ad0720430d52c96b953066097605e5292dfc471edd9e659a2d89a22e0d7ae` | Caught |
| Omit the v2 private and public join at read time | `cf8f2048e14162594f83e31f03245ead694408ca03ca24f9f4efee89aa81c68c` | Caught |
| Accept the version-1 discriminator | `264255260f4f1b27fca3f631add2c1fb4a6d92739a681fe44bba4a001501d455` | Caught |
| Skip canonical byte equality | `d2d578a3b6f26e55504fe59c3d9deded19c88c4d53dffca37ac16dda7d1bbfbd` | Caught |
| Skip exact historical byte equality | `a9b222dbfd8fb40eea3bd6e97ee0e948f7fd5fef1df54eca5c51722a69271cdd` | Caught |
| Check directory emptiness but omit the observed usage equality | `e11ae9af29809842105de576d9b1d5296964ad3693aa84dacc4fe290da9f7b2c` | Caught |
| Use privileged quota reads in the checker | `d3e6ad7c2de5af39c7cad011b849870807f641d8e6f1b0378db226d04d78acba` | Caught |
| Skip exact allocation root names in the checker | `a2aeb77cf0d829a5943448e4648eb17b272aa22964dbdca64069b83bf99359f8` | Caught |
| Skip reconciliation of walked charge against quota | `0f9f5b533a4a9eeff73f7da6ba34f026d70da48e3560ced4f3d3f44ad66ac4d4` | Caught |
| Skip the walked child's descriptor mount ID | `0dd158000bda5904fd937459755b6d4fa04704b0ddc8707ac83548f933a85a92` | Caught |
| Skip the walked regular file's project ID | `e8dce418f10e885a5cabafb4330eb2850e543a4bbbfde2e86f9825526a769f48` | Caught |
| Skip the walked regular file's link count | `7df705b0e695256625d8aa8098bdaed01fde46d96a11150a4303f5108c06d4b9` | Caught |
| Skip the last-use proof before adoption | `2a5a07c33044045a504ff33068197fe2169a49cd04e4bc399d2fb138dfd65340` | Caught |
| Skip the type refusal before opening a walked inode | `f422f225d987b78774fec1380d48db5518e422505a3d5dfa6b7a0fb64cf02e23` | Caught |
| Skip the policy check immediately before tag | `481363e2737a837c0769833eb7e0dec3c4021a6356ec690eea709770a8793fb3` | Caught |
| Skip the policy check immediately before the limit write | `6130346f2f53f78fac6a97840f4589f9eb1f7881101445cb830ebdd77c0e2ba6` | Caught |
| Use the admitted limit throughout the stop tail | `17166d6edfc68dc256348a38013c81c5a43262548fabebfd02230c98cc35e130` | Caught |
| Skip the anchor inode ceiling | `90b97fa8c7d24bbdf319ce4a21e71d6726147173865132800c0f5470ad5885f8` | Caught |
| Skip each verifier term's upper bound | `bc15ef8db6af1eff51cc7cdc982323db9cb2a806140771ca5226885e5fe71a6f` | Caught |
| Ignore the accounting flag while checking enforcement | `1a7115f7c2b7cd324d45b1e82d33736d89f0c0e52ff58f6e39ac594561d4cb46` | Caught |
| Ignore the enforcement flag while checking accounting | `85c3c95f1fa4eba4a22673d6facfd49544b4990b78966471f80630274ddada98` | Caught |
| Skip the hard block comparison | `c5ac6f4c817dac3f36150dfbaea7732a56e2cb1ca3e0bdc292c014e34e74107f` | Caught |
| Skip the hard inode comparison | `768dc7c5a5e1e677ded3ea36a66e672e0e5dc56f892cf143457258e7a55a7ed5` | Caught |
| Skip the soft block comparison | `daee401d60e07bcc4a6deda02358ef331cc9cf82eb834f7535980a2f63a524dc` | Caught |
| Skip the soft inode comparison | `f0c94cc7706bcd7e23ac47331e61d19f0f4221b5c4d8bfc7d237443129f2ae96` | Caught |
| Permit a project byte view that equals the physical byte total | `1f5ab0dffac64a5da391667d68f59c302a56614571ba6dab2e175cc82aa10678` | Caught |
| Remove the owner storage-read size bound | `18980f268bbf08706343779b8e4d00b1547149006a792c3f573bc9a360a851e0` | Caught |
| Skip the private boot, generation, filesystem and device binding | `904c4574b2905689eb49ee3e7999ac037937ea5c5c3c01c2177527e36ed34c6f` | Caught |
| Permit an incorrect v2 scope-root inode charge | `fbb45b6c1ae900dd48ef817746318c0c6d45d058eeba3972b253b93bf8fba697` | Caught |
| Skip the scope descriptor mount-ID comparison | `bb50b11ebcf996e6a900ef869e1d2d62611c5c341b3043806aa60391ae0b5ac2` | Caught |
| Skip the scope project-ID comparison | `62df482895cbc45edba29295ffaa0a05ef1165c41b4ad3092bcfac0ac5c56e6a` | Caught |
| Skip the scope inheritance-flag comparison | `7a6ad42c3657c4cb9dd1a13972ee44823f84023e80fbd87b87d6933bda0a4001` | Caught |
| Remove the initial marker-read size bound | `421219ae9294fb69a9d48e99a71419d71e5c63678edcfa9c2e2cc03440225e17` | Caught |
| Skip the recorded scope UID comparison | `56d737e3b6afc9eaaf9239c769cba3f068a6cb9b9c863dec1b96c30a2297d8e6` | Caught |
| Skip the recorded scope GID comparison | `d597cb994d44d504bb461e41aafbe8fd805a0d62214c41e681e069d3cb6592b4` | Caught |
| Skip the recorded scope mode comparison | `d4db0f5e9b8c618f7d25bd009f2e3d9efcce5cc4add53c5e0f9d6d657e06ffab` | Caught |
| Skip the recorded scope inode comparison | `8fc10fef200b17bca99fd311b8f0d477ce153f2f04d42dd76d502a544b2d84fb` | Caught |
| Skip the recorded scope inode-generation comparison | `f9e8db87e1a9d308446fc785ad5a7938cbbae6940d63ea00c25c236428b69a0c` | Caught |

The link-count edit first survived because the extra visible name independently changed the walked charge. The corrected witness projects the second link while keeping the enumerated names and charge fixed. The policy edits first survived because the later incident still caused a refusal. The corrected probes also require the trace to show that the tag or limit effect never happened. The first project-ID edit survived because the project-view proof also failed. The independent tag probes change the ioctl observation while preserving the separate project view, and they catch both the ID and inheritance edits. Reversing enumeration is equivalent because the comparison observes only the set of names. It leaves every permitted and forbidden set unchanged.

## File digests

The old digests come from the read-only blobs at `3f91e35`. The owner loader pins the new storage, scratch table, host, lock, quota and fixture-module bytes. The installed layout file and its pin both verify as `b8e4026a78920f37b563ab29a1e2e3a939cd57c0315524d02828fbc9b12b7a8c`.

| File | Export SHA-256 | A2 SHA-256 |
|---|---|---|
| `ops-draft/upms-luks.sh` | `87f48a690e1abf5b5d945385f6264c9abacec4ed06135c1bcd35152dceebd19b` | `d41b03233794380bfd2848493c58762b3c65acca5757354e54dea02a4556738a` |
| `src/upms/archive.py` | `4e9fc45b70dbb16c008d0b86a1575d344b4a1307880618428aa540eb1da98718` | `724f1349880c7692ff6214a82255f332e367f1ab422d5ec7e908abe39c61b3be` |
| `src/upms/gateb_b3_capacity.py` | `71fa923c81be2438b1ab1085d9bc88efd9557201b2d34c05a39ba3e4b9127592` | `b9c68ce5034252bc1d4434f94ebbc3aab76ad54d5fd46f14cc4b68ec74d6695f` |
| `src/upms/gateb_entry.py` | `57d670b80698fb4477c9d8b58986aa9e30d47330bfda971f894061c582ddfabd` | `4295b0b441ad3c7d0c6a07f8f3ffc2ccef8d621d0c3126da0522eee50ab8c1b1` |
| `src/upms/gateb_host.py` | `8384db541a3b53cea2ab415539eed7c8cfd02a91d7a7d7f9a68500180a7d712d` | `aa49da9f2b4a77617edbfda3ede78324145a25e2d2ccd4fbcc7a5e4d71f8cee0` |
| `src/upms/gateb_lock.py` | `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9` | `f0a88fb437734c700c6b04c7489ea87f984a3ebf10f378499d5cb97d29eae13e` |
| `src/upms/gateb_project_quota.py` | `2b0080ddf42f227b82582ef0bcfccbd2960d9829ceb55b2e644becbffbc7158f` | `b6571324f1cad8a4a9f4d5e0f3a01119eba6f89f92001960923f4b96706cbab4` |
| `src/upms/gateb_recovery.py` | `837f190215a24758fdd920a90cd780c9f3c803f957631aed88efcc9f90e9456b` | `39a96316a1710d956010d7fc72f38865037c97f521933a3c396571257c358652` |
| `src/upms/gateb_scratch.py` | New file | `ac791a51425d65cf46662e27c447b6ad10a39da6e899b227fe8537eedf8220fa` |
| `src/upms/gateb_storage.py` | `37a041c211b03afe8ba225532a2682f4a4f11a1bff53dcf459f7ac288ec1b24d` | `a79337229a726f569946e66498330e52dc847430605d89c39283f877e1537d36` |
| `tests/gateb_owner_stub.py` | `77cf3164519553f213b4244a8563130b1c5f46a929f696d4f3b64e25f27fbe4a` | `77a32c463c1da9f06de63d499ef62a1b09ac03a1cd3eb3d6e852cc1b4afc8c4b` |
| `tests/gateb_quota_stub.py` | `cdf4d7ecee452f35089ead5e7b1b3e9f1ded30cae7264838b836063b7b2db56c` | `ddbdef6d509bc30b205763d321935aee1cef1bd0dcf7a0d5c74aa8b989df9b1d` |
| `tests/test_gateb_b3_glue.py` | `8f000037b6498f27ab27b9004a6c1b89ed9f5155b832237366e41ceffeac75a6` | `dfef77c45cce333d57f740fc114c142393d908ea6ec7145f5a77d98d4539cf00` |
| `tests/test_gateb_enablement.py` | `ef62da790106100035234425a8222208bde736f85bc9bec50568c5135919696c` | `dc875cc4bf3114a377a75d8b44bf87800e19bd4d5acad4cfdff9b357febee256` |
| `tests/test_gateb_integration.py` | `1f5fe0e8b4bf3e78d3aecc04548ac7ddfd2ea461ad0a154af62274c4931af74d` | `b85dbb9914328f6f11095221f6cf2a6a999b49d048ac119ee5f52fcbc31858bf` |
| `tests/test_gateb_owner.py` | `a302245067196b55f4d2e94adb720325254dfef567fbbfcb0d00b4221283f8bb` | `9adde10db695e0e7717ca071ba79a72cfc8cf5f906e349053da65e53e90947b2` |
| `tests/test_gateb_scope_a2.py` | New file | `f3d1c7e8aa8de5f0a124012cae9a69fcdac4812358609fd517f89b6ac34acf97` |
| `tests/test_gateb_storage.py` | `945b785358eaddfe95a02800d285eb4799c14e237cfb9debb1897329dd741a7d` | `a55ce11dfa62ff0ce2f8752777cdc5ffd76ab845557c373a95170af3ddcc948f` |
| This report | New file | Delivery hash |
