# UPMS Gate B B-0b implementation report · revision 2

18 December 2026 UTC · SSDP 7.2.1 · Codex, OpenAI implementer. This fixture-only revision responds to the Claude NO-PASS at `a68eb9d`. It awaits Claude integration and cross-family delta review. The review-only checkout head was `b5174444b7c40b378fe05b12ce2af4b1dd00bdb6`. R is the repository or fixture root as applicable.

## Possible SERIOUS CHALLENGE · D4 and R13 owner-publication recovery

A kill after the private-state rename and before the equivalent manifest rename is indistinguishable from public-record loss using the surviving files alone. For example, in a setup or boot reservation, the independently synced serial and the new private body can survive while the old manifest lacks that generation. The same prefix can arise if that public body was lost after a completed write. Likewise, an absent public pending enrollment line could be an interrupted write or a lost authority record. Exclusive lifecycle and a deterministic projection prove the bytes O could write. They supply no independent observation of the missing public prefix or its original authority.

R13 r3 requires the exact O prefix to be independently observed before a private-ahead publication can become current. D1 r3 requires exact observed topology and synced records for generation publication, and holds missing authority and partial restore publication. This revision keeps the named hold. Ratified §B7.5 describes the narrow legacy teardown case of republishing a lagging projection, alongside the requirement to establish disposable scope from exact history. D4 and the owner need to specify what positively identifies the exact interrupted publication under revision 8 and whether that case can be recovered without defeating the loss fence. A protected, independently verifiable before/after witness would require a reviewed D4 contract. Claude's W04j verdict is separate. The marker asserts already-synced predicates on boot-local R/run, so the rename is the observable boundary and a returned sync error still withdraws it. [R13 r3 owner records](UPMS_Gate_B_B0c_R13_Interfaces_r3_2026-12-18.md#owner-record-wire-formats) [D1 r3](UPMS_Gate_B_B0c_D1_Operation_Contracts_r3_2026-12-18.md) [0.42 §B7](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md#L243) [Claude part A](UPMS_Gate_B_B0b_Claude_Review_Part_A_Implementation_2026-12-18.md)


## Candidate file hashes

| Path relative to R | SHA-256 |
|---|---|
| `ops-draft/upms-luks.sh` | `a12b809620551cdaf9609d0a255b436e76d8460468e385ca3e66a33324b58edc` |
| `src/upms/gateb_lock.py` | `70d0772dedd3158d8808904411e940961f4b41d026660e6f00b4f8018e7c8edd` |
| `src/upms/gateb_host.py` | `d50c44b91ebc0d89f58fadf2888efa01f9977f67c1a837cb846f2a636311264c` |
| `src/upms/daemon.py` | `e7198becf702ab5d5d0384fc227eeea0d3ccb3103b49a4937785eaac574f894f` |
| `tests/test_gateb_owner.py` | `26be6c9ae6dcc8cd717073fe9898dcf543a8629c767ffb08c4c3ad6777049811` |
| `tests/test_gateb_lock.py` | `7f406c473f8aeed55605216a586350be26bd6c48a175847638d99f56fefef1d5` |
| `tests/test_gateb_host.py` | `02c6902efd079b23f3c316a88310a1c4699b07482af637208b1df6c59e91405a` |
| `workplans/active/UPMS_Gate_B_B0c_D3_Entry_Matrix_r4_2026-12-18.md` | `ae80e738a2018afb5e4fe2420094e1eb86c47673cbf8862587170afc842c040e` |

The pinned round 11i model is `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` and its tests are `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d`.

## Repair dispositions

| Item | Disposition | Implementation or source check |
|---|---|---|
| 1 | Applied | Retain the failed sample and publish the exact incident and guard under O exclusion when the model's affected set is nonempty, including during installed boot with no marker. Later clean input cannot bypass projection. §B3.3 and D1 `record_policy_incident`. |
| 2 | Applied | Preflight setup against existing private/public gate data, request files and the configured ledger before creating provisioning directories or publishing records. E35 requires refusal before its first effect. |
| 3 | Applied | Teardown and setup cases exercise the designated reasons and preservation or exact success. M1–M10 and M12–M15 are checked below. Setup and installed boot cuts check the fixture key inode and bytes and single LUKS format across re-entry. |
| 4 | Applied | W04h, W04i and W04k re-enter on each checked cut and distinguish held prefixes from exact resumed or completed results. W04i uses both setup and installed boot. W04k uses supplied provenance. |
| 5 | Applied | W02 tests wrong actor, changed State, reacquisition, policy and switch changes, changed or missing FIRST proof, swapped disposition scope and receipt/witness loss after planning. At the effect boundary the owner replans FIRST and disposition with fresh evidence because model `apply` automatically rechecks recorded proofs. Scope injection for disposition earns classifier credit. |
| 6 | Republish rebutted. O2–O4 applied | O1 stays held under R13 and D1 as described above. O2 records current-boot instance reopen intent before opening, so a mapper left by that reopen gets `unpublished_mapping_unverified`. O3 names missing owner manifest/serial observations. O4 returns a hold if settled same-boot setup has no current readiness. |
| 7 | Applied | W40c pins the dedicated later/retired-generation guard against M11. W04g names the installed-entry result after each cut and tests the before-unlink control. |
| 8 | Applied | G02 and the G03 installed cases use the enabled switch. W01 exercises missing and changed modules through setup and the installed entry. W04f active, W04h projection with supplied S history, W04k and W24a/b carry classifier credit. |
| 9 | Applied | Host and owner refuse a missing interior body with surviving serial evidence. Owner status refuses a missing serial. The owner CLI waits out a real shared fixture flock. Installed boot policy failure omits the sample path. Teardown resumes from its durable latch in the setup boot and refuses later-boot re-entry. |
| 10 | Applied | Symlinked endpoint parent becomes `forbidden/runtime_directory`. The stricter endpoint lock mode 0600, single-link policy remains in force and is tested. Unproved readiness raises on projection access. The helper checks each configured path against the held descriptor, with topology supplied separately. Pinned loading uses `-I -S`. Removed the unreachable earlier-marker withdrawal. |
| 11 | Applied | The unprivileged stub requires a private, named fixture directly under the canonical TMPDIR, with R distinct from the real root. Tested the suite with TMPDIR set to a nested scratch directory. |
| 12 | Applied | D3 r3's E35 and resumed row read together with ratified §§B3.2 and B7.5 limit the resumed prohibition to enrolled teardown. D3 r4 clarifies this and binds r3. Never-enrolled same-boot continuation uses the exact durable intent after the original full positive proof. |

A-F4 leaves operator-repair cases. The sampling latch following an interrupted owner sample, a mismatched or missing owner publication, an owner serial ahead of its body and a settled boot with no marker all hold. Boot can also hold on a current-boot reopen with a surviving unverified mapping. The setup boot marker requires a lawful readiness publication. The current model also keeps readiness withdrawn following a clean explicit policy-check until a new lawful boot.

## Exit and witness coverage

Test names below omit the module prefix. Owner tests are `tests.test_gateb_owner.Owner` unless identified as host, lock or model-only classifier.

| Candidate 14 / D4 r3 allocation | Test locator | Boundary and credit |
|---|---|---|
| W01 installed digest and code identity | `test_W01_G02_refuse_missing_or_mismatched_pinned_artifacts` | Actual fixture setup and installed open. Both pinned modules refuse missing and altered input before effect. |
| W02 exclusive lock, actor, evidence and plan/apply/observe | `test_W02_owner_revalidates_actor_state_lock_and_first_proof`, `test_W02_after_plan_policy_change_records_safety_and_blocks_enrollment`, `test_W02_policy_receipt_loss_after_taint_plan_prevents_publication`, `test_W02_W10a_withdraw_switch_after_valid_owner_plan`, `test_W04i_W04j_W32b_setup_plan_validate_observe_and_ready_last`, W04k scope substitutions | Real owner executor over fixture inputs. Receipt precursor and disposition proof substitutions give classifier credit. Lock module covers exact inode, actor scopes, descriptor pin continuity, switch identity and daemon endpoint mapping. |
| W03b, W09a/b and OD-4 | `test_W03b_owner_status_refuses_interior_generation_and_serial_loss`, `test_W09a_G04_restore_withdraws_before_event_and_leaves_backing`, `test_W09b_W03b_RB02_missing_body_beneath_surviving_serial`, host `test_W03b_revision8_missing_interior_generation_beneath_surviving_serial`, host `test_W03b_W04j_W32b_revision8_marker_tristate_and_loss` | Independent serial/body loss, exact generated restore event and physical custody preserved. Supplied ledger ahead earns classifier credit. |
| W04f and W10a | `test_W04f_W02_owner_enrollment_cuts_and_independent_readback`, `test_W04f_active_manifest_and_private_state_publication_cuts`, `test_W04f_W10a_first_enrollment_and_activation_classifier` | Pending authorization is a real publisher. Active and subsequent enrolled boot start from a supplied S enrollment record. |
| W04g | `test_W04g_W09b_restore_kills_and_sync_faults_at_publisher` | Real isolated O publisher and exact installed boot re-entry results. |
| W04h, W23a and W24a/b | `test_W04h_owner_first_sampling_and_incident_publication_cuts`, `test_W04h_policy_guard_receipt_taint_and_clear_publication_cuts`, `test_W23a_W04h_violations_without_readiness_record_exact_live_set`, `test_W23a_installed_boot_entry_policy_refuses_without_leaking_swap_path`, `test_W23a_policy_independent_refusals_before_fixture_device_effect`, W24 owner-first and supervisor-first tests | Real isolated O withdrawal and incident publishers. W24 and receipt/taint/clear projection from supplied witnesses are classifier evidence. |
| W04i and W04j | `test_W04i_boot_serial_reservation_intent_and_current_publication_cuts`, `test_W04i_setup_checkpoint_resume_preserves_key_header_and_backings`, `test_W04i_installed_boot_reopen_cuts_keep_the_instance_key`, `test_W04j_ready_file_and_parent_sync_kill_cuts`, `test_W04j_ready_rename_crash_visibility_and_observed_sync_failure` | Real O fixture publishers in independent setup and simulated-reboot installed open. Readiness follows synced state and manifest. Current projection has a distinct verified-absence result and protects against unproved use. Selected physical and install checkpoints complement the exhaustive four-cut loops at the named verify publishers. |
| W04k, W04o, W34a, P09/P10 and RB02 | `test_W04k_W34a_RB02_owner_disposition_with_supplied_proof`, `test_W34a_W04k_P10_missing_positive_disposition_proof_refuses`, `test_RB02_W32a_P09_supplied_completion_back_check_both_directions`, `SuppliedOwnerClassifier` | Real refusal for unavailable provenance. Supplied DISPOSE/RESOLVE, completion, before-ready projection and replacement evidence earn classifier credit. |
| W12/E35 and G01–G03 | `test_G02_W12_E35_refused_and_deferred_rows_leave_owner_prefix`, `test_E35_setup_gate_refuses_before_work_roots`, `test_G03a_G03b_G03c_G03f_W31b_W32a_installed_boot_holds_before_prefix` | Enabled-switch refusal catalog, setup before first publication, installed-entry close/resume holds from supplied records. |
| W31b/W32a and W32b/W39a | `test_W31b_W32a_G03b_close_hold_precedes_open_cleanup_and_retry`, `test_W32b_W39a_G03d_G04_interrupted_open_full_producer_matrix` | Supplied current/earlier boot × usable, incomplete, absent, ambiguous. Real CLI classifier and exact model-driven accounting where the start allows it. |
| W40a/b/c and G04 | `test_W40a_G04_exact_never_enrolled_teardown`, `test_W40a_never_enrolled_teardown_resumes_only_in_setup_boot`, `test_W40a_teardown_refuses_*`, `test_W40b_unobservable_mount_intent_refuses`, `test_W40c_supplied_later_generation_refuses_below_teardown` | Real never-enrolled disposable-scope proof and resume on fixture roots. W40c later generation is supplied and has its own guard oracle. W09a, W24 and W32b carry the G04 credit listed above. |

## Scratch mutation results

The ten distinct target tests passed on an unmodified scratch copy (17.946 seconds). Each named mutant ran in a separate scratch copy, with only the listed guard removed or changed. A kill means the named test failed its intended assertion. M3 and M13 also caused follow-on errors after the mutant removed the fixture's installation artifacts. Those errors supply no additional evidence.

| Mutant | Target test (Owner) | Observed kill |
|---|---|---|
| M1 · restore history | `test_W40a_teardown_refuses_restore_request_taint_and_later_boot` | Teardown exited 0 after OD-4. |
| M2 · request file | `test_W40a_teardown_refuses_restore_request_taint_and_later_boot` | Teardown exited 0 with the request present. |
| M3 · root contents | `test_W40a_teardown_refuses_each_unaccounted_root_and_artifact` | Teardown exited 0 with an unaccounted instance-root nonce. |
| M4 · earlier custody | `test_E35_setup_refuses_earlier_key_backing_or_serial_custody` | All three custody cases bypassed the earlier-custody refusal and reached later branches. |
| M5 · first backing exclusion | `test_E35_setup_refuses_unadmitted_backing_before_allocation_intent` | Setup reached the later O_EXCL refusal after publishing its allocation intent. |
| M6 · metadata_csum | `test_E35_setup_requires_feature_and_exact_measurement_uuid` | Setup exited 0 with the feature absent. |
| M7 · feature measurement UUID | `test_E35_setup_requires_feature_and_exact_measurement_uuid` | Setup exited 0 with a mismatched measurement. |
| M8 · same boot | `test_W40a_teardown_refuses_restore_request_taint_and_later_boot` | Teardown exited 0 with a different boot ID. |
| M9 · store identity | `test_E35_setup_refuses_replaced_store` | Setup exited 0 in the replacement store. |
| M10 · backing inode | `test_E35_setup_refuses_replaced_backing_inode` | Setup exited 0 over the replacement inode. |
| M11 · later or retired generation | `test_W40c_supplied_later_generation_refuses_below_teardown` | A later filesystem check refused. The dedicated W40c reason was absent. |
| M12 · tainted generation | `test_W40a_teardown_refuses_restore_request_taint_and_later_boot` | Teardown exited 0 on tainted history. |
| M13 · boot-unit identity | `test_W40a_teardown_refuses_each_unaccounted_root_and_artifact` | Teardown exited 0 with altered unit bytes. |
| M14 · install source buffer | `test_E35_setup_install_uses_the_verified_buffer` | The installed bytes included the post-verification source change. |
| M15 · key custody | `test_E35_setup_refuses_invalid_existing_key_custody` | Setup exited 0 after the key mode was changed. |

**15 killed out of 15 applied.** The mutation set is Part B's M1–M15 on the revision 2 subject. Neither the scratch copies nor their simulated device state belong to the candidate.

## Scope and validation

Underlying test cases replace device, mount, policy and boot observations beneath the owner logic. The owner, lock and host code use real fixture file publication, flock, process termination and readback. Material findings are those that can authorize an effect, lose custody evidence or admit readiness. The scope excludes real devices, systemd topology/order, kernel reboot and power-loss durability, PostgreSQL daemon integration, actual policy/key continuity, live O/S composition, enrolled protected effects and Gate C. No agents ran. The prior reviewer probes P1–P4 inform the selected checkpoint controls. Their every-trace-point totals are reviewer results. Supplied precursors retain R14 classifier credit.

The examined owner contracts are the B-0c operation map and ratified migration allocations. Accepted theory–evidence D1 and retrieval D2 provided no judgment. Candidate 14, D1 r3, D3 r3, D4 r3, R13 r3, the ratification records and the model hashes were verified against the B-0c trace. All 68 bound inputs matched at `4b1e4bc`. The current unchanged model and test files match the OD-8 binding. The 11i protocol suite was the final test run.

## Verification and lineage

Commands ran from R with the existing Python environment at R/../env, PYTHONPATH set to src and a separate fixture TMPDIR.

```sh
nice -n 19 python -m tests tests.test_gateb_owner tests.test_gateb_lock tests.test_gateb_host
nice -n 19 python -m tests tests.test_gateb_protocol
bash -n ops-draft/upms-luks.sh
git diff --check
```

| Run | Result |
|---|---|
| Final fixture modules | 112 passed in 578.321 seconds. |
| Pinned protocol module, once after fixture and mutation verification | 55 passed in 2097.469 seconds. Each of the three profiles visited 11,805 principal states and checked 360,131 lone-ledger rollback placements. |
| Syntax, whitespace, pinned source digests and protocol diff | Pass |
| Mutant scratch control and single-guard changes | 10 control tests passed. 15/15 mutants killed. |

Three revision-2 fixture snapshots were exercised. The first 112-test module run reported 16 assertion failures, including follow-on cases after an owner write bypassed the intended refusal. It exposed the unrecorded-proof gap at the owner executor and the host's earlier generation-gap refusal. The focused rerun of the three affected tests passed in 13.319 seconds. The final snapshot adds explicit owner ordering asserts, receipt removal and the remaining setup allocation checkpoints. Selection required the specified effect and refusal oracles. The fixture cases served as regression checks across snapshots, with no held-out split. The 15 reviewer mutations are independent scratch counterfactuals. The fixed round 11i run prescribes three symbolic profiles and 112 in-memory model counterfactuals.

The final result is fixture gate evidence. Process kills preserve the fixture kernel and page cache. The injected sync errors exercise error paths at publication cut points. Actual power-loss ordering and returned system-call errors remain outside that evidence. The revision 1 report and the review record remain intact.
