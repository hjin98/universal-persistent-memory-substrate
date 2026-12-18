<!-- Written by GPT-6.2 Sol (run .dev/runs/s16cb0b) at the work-tree root; moved here unchanged by Claude. -->

# UPMS Gate B B-0b implementation report

B-0b remains open for independent Claude review and deferred evidence. This is a fixture-only implementation handoff under SSDP 7.2.1. The work is uncommitted.

## Possible Serious Challenge

**D4, W04j and the R13 readiness interface.** The owner publisher can be killed after renaming the final readiness marker and before syncing its parent. The next lifecycle acquisition observes the exact marker and returns current. The observation has no surviving parent-sync receipt to distinguish the prefix from an acknowledged publication. The fixture test `test_W04j_ready_rename_crash_visibility_and_observed_sync_failure` reproduces this result through `ops-draft/upms-luks.sh`’s `apply_boot_step` and `src/upms/gateb_lock.py`’s `observe_readiness`. It also verifies that a returning sync error withdraws the marker while owner exclusion is held. The boot and generation checks pass after the kill, and the marker is the last publication. The owner must determine whether this visible prefix on the volatile readiness filesystem is sufficient for §B7.1–2 or W04j needs a separately observable durability boundary. Related owner manifest publication cuts need an explicit consumer acceptance oracle. The round 11i model has no physical parent-sync witness for readiness.

B-0c SC-5 remains with the owner before the real L6b authorization-to-capture handoff. The supplied replacement case exercises the model’s exact scope and digest checks.

## Bound inputs and files

`R` denotes the checkout or the configured isolated root, as applicable. The integration base was `4b1e4bc` on `upms-increment-16c-merged`. Candidate 14 matched `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4`. I verified the 68 path/digest bindings in the B-0c r3 exit trace and the five in the Claude r3 confirmation before editing. Owner ratifications 0.28 and 0.42 apply. The model and test baseline still match `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` and `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d`, respectively.

| Changed path relative to R | SHA-256 | Implementation |
|---|---|---|
| `ops-draft/upms-luks.sh` | `28a84b6c6cb78fb58528ed6268b8a5ece319147084dc234c0d3233dc55ada071` | Revision 8 isolated loading, owner gates, scratch boot, policy, enrollment, restore and owner back-checks. |
| `src/upms/gateb_lock.py` | `9ff25d02bb4ddfb2614c063546e517bca9c087e9454e61065cedcfa8d1107fcf` | Shared revision 7 flock, trusted reads, switch, readiness and descriptor sessions. |
| `src/upms/gateb_host.py` | `47f8772e86913bd4d2c322f921e1150554d7db9e83132eaf5a2041ef8fa6473a` | Separate lifecycle and readiness observations, v8 parsing and v7 host compatibility. |
| `src/upms/daemon.py` | `45e9a9eb6aeaa6287349be16111663f63ce70ec65981835bbdd2c3a095805ccc` | Endpoint runtime lock delegates file validation and flock to the shared helper. |
| `tests/test_gateb_lock.py` | `20b7bdeb6e7a3b203f349fc86f6e7637c1fffffe9dceb20bf65cafddb7d2b8e1` | Exclusion, inode changes, descriptor lifetime, switch and endpoint witnesses. |
| `tests/test_gateb_host.py` | `6a98f975fcbf4a661a8a7c627eceecc96a1d35be633bddfad3ff45716acbe966` | Legacy host checks and v8 marker, serial and owner-prefix controls. |
| `tests/test_gateb_owner.py` | `21bd6110c9f75e7ab218cc7a31256d89d89810b0d191837b3a2c6e36a521f892` | Fixture commands, installed entry, owner publishers and supplied classifier witnesses. |

This report contains the digests of the implementation and test files.

## Exit and D4 r3 coverage

Pass means the named assertion passed at the listed boundary. Test names below are from `test_gateb_owner` unless marked host or lock.

| Candidate 14 exit or D4 r3 cell | Test or evidence | Result and coverage |
|---|---|---|
| Pinned loader and W01 refusal | `test_W01_G02_refuse_missing_or_mismatched_pinned_artifacts` | Pass. Each missing or modified model or helper refuses before provisioning. Installed entry exercised below. |
| Same-file lifecycle helper, lock order and W02 session | Lock `test_W02_G02_same_file_shared_exclusive_and_mixed_protocol`, `test_W02_lifecycle_identity_changes_under_lock`, `test_W02_P09_descriptor_session_reacquisition_revalidates_path`, `test_W02_endpoint_existing_cutover_then_lease` | Pass for flock modes, inode substitution, fresh acquisitions, path-to-pin failure and endpoint scopes. Issuance uses a positive 256-bit random identity. The collision residual and full §B2.2 caller composition remain for review. |
| W02 plan, validate, apply, observe | `test_W02_W10a_withdraw_switch_after_valid_owner_plan`, `test_W04i_W04j_W32b_setup_plan_validate_observe_and_ready_last`, `test_W04f_W02_owner_enrollment_cuts_and_independent_readback` | Pass for an actual valid enrollment plan followed by switch withdrawal and for independent owner scratch boot. Partial for the complete attestation-substitution inventory. M owns composed proof withdrawal. |
| W03b serial and body loss | `test_W09b_W03b_RB02_missing_body_beneath_surviving_serial`, `test_W04i_W03b_boot_reservation_serial_cut_blocks_open`, host `test_W03b_W04j_W32b_revision8_marker_tristate_and_loss` | Pass for lost restore body, serial ahead of generation body and missing serial. Host parsing checks interior ordinal continuity. |
| W04f pending/active publication and W10a FIRST | `test_W04f_W10a_first_enrollment_and_activation_classifier`, `test_W04f_W02_owner_enrollment_cuts_and_independent_readback`, `test_W04f_active_manifest_and_private_state_publication_cuts`, host `test_W04f_W10a_revision8_marker_survives_pending_and_active` | Pass for four kill cuts and two sync-error cuts each on both private and manifest publications. Active publication uses a supplied enrolled row. The independently lawful installed boot with that row also republishes readiness while the switch is closed. |
| W04g OD-4 withdrawal, serial, event and manifest | `test_W04g_W09b_restore_kills_and_sync_faults_at_publisher` | Pass at the real isolated publisher. Before/after unlink, file-sync, rename and parent-sync cuts are exercised. |
| W04h policy withdrawal, guard, receipt, taint and clear | `test_W24a_W04h_RB02_G04_supervisor_first_policy_projection`, `test_W24b_W04h_RB02_G04_owner_first_policy_receipt_before_clear`, `test_W04h_W24a_supervisor_policy_crash_keeps_readiness_withdrawn`, `test_W04h_owner_first_sampling_and_incident_publication_cuts`, `test_W04h_policy_guard_receipt_taint_and_clear_publication_cuts`, host `test_W04h_RB02_revision8_policy_hold_and_bound_retirement` | Pass for owner ordering, durable supervisor-first receipt with guard, owner-first receipt at guard clearance, kill and sync-error cuts for owner sampling and incident, supervisor-first projection, first taint, guard clear and finish. Supervisor witness rows are supplied. |
| W04i setup and independent boot | `test_W04i_boot_serial_reservation_intent_and_current_publication_cuts`, `test_W04i_W04j_W32b_setup_plan_validate_observe_and_ready_last`, `test_W04i_W03b_boot_reservation_serial_cut_blocks_open`, `test_W32b_W39a_G03d_G04_interrupted_open_full_producer_matrix` | Pass for the model-driven sequence and seven serial, reservation, open-intent and current-generation publishers exercised at the verify role. Instance-header and mounting behavior use fixture commands. |
| W04j readiness last and tri-state | `test_W04i_W04j_W32b_setup_plan_validate_observe_and_ready_last`, `test_W04j_ready_file_and_parent_sync_kill_cuts`, `test_W04j_ready_rename_crash_visibility_and_observed_sync_failure`, host `test_W03b_W04j_W32b_revision8_marker_tristate_and_loss` | Pass for order, independent tri-state and four readiness-marker kill cuts, and withdrawal after a returning parent-sync error. The pre-parent-sync visibility question remains open. |
| W04k and W34a disposition | `test_W34a_W04k_P10_missing_positive_disposition_proof_refuses`, `test_W04k_W34a_RB02_owner_disposition_with_supplied_proof`, `test_W04k_W34a_RB02_P10_supplied_disposition_and_before_ready_projection` | Pass for the real owner refusal on missing proof an actual attempt-zero publisher driven by a supplied proof, and model-only bound disposition, exact projection and lost-body refusal. Positive copy/key provenance remains open. |
| W04o terminal and replacement classifier | `test_G02_W12_E35_refused_and_deferred_rows_leave_owner_prefix`, `test_P09_W04o_authorize_reregister_exact_scope_and_refusal_classifier` | Pass for owner refusal, supplied replacement scope and digest checks, and the model-only refusal when terminal proof is withheld. Terminal publication remains downstream. |
| W09a and W09b OD-4 and loss | `test_W09a_G04_restore_withdraws_before_event_and_leaves_backing`, `test_W09b_W03b_RB02_missing_body_beneath_surviving_serial`, `test_W04g_W09b_restore_kills_and_sync_faults_at_publisher` | Pass for exact event and readback, withdrawal order, backing inode and bytes, supplied ledger ahead of missing line and restore body loss under surviving serial. The true prepared branch remains downstream. |
| W12/E35 and G02 owner entries, D1 refusals, G01 owner switch | `test_G02_W12_E35_refused_and_deferred_rows_leave_owner_prefix`, `test_G03a_G03b_G03c_G03f_W31b_W32a_installed_boot_holds_before_prefix`, `test_W04f_W10a_first_enrollment_and_activation_classifier`, `test_W02_W10a_withdraw_switch_after_valid_owner_plan`, lock `test_G01_G02_W10a_installed_switch_is_fail_closed` | Pass for the isolated owner gates and no R12 prefix. The CLI also rejects the S-owned model operation names. Supplied resumed and enrollment-dependent starts earn classifier credit. |
| W23a policy checks | `test_W23a_policy_independent_refusals_before_fixture_device_effect`, host `MemoryPolicy` | Pass for swap, resume, hibernation, crash kernel and core patterns before fixture device effects. Host producer tests cover process-control counterfactuals. Actual policy continuity is outside this evidence. |
| W24a and W24b policy orders | `test_W24a_W04h_RB02_G04_supervisor_first_policy_projection`, `test_W24b_W04h_RB02_G04_owner_first_policy_receipt_before_clear`, `test_W04h_W24a_supervisor_policy_crash_keeps_readiness_withdrawn` | Pass at O’s actual policy publisher with supplied S witnesses. The real S append and pending enrolled branch remain downstream. |
| W31b and W32a interrupted close and precedence | `test_W31b_W32a_G03b_close_hold_precedes_open_cleanup_and_retry`, `test_G03a_G03b_G03c_G03f_W31b_W32a_installed_boot_holds_before_prefix`, `test_RB02_W32a_P09_supplied_completion_back_check_both_directions` | Pass for installed-entry holds, usable and unmounted mappings, absence without attribution, precedence over retry and open cleanup, and cross-store completion. Close history was supplied. |
| W32b and W39a §B7.4 2×4 and UUID lineage | `test_W32b_W39a_G03d_G04_interrupted_open_full_producer_matrix` | Pass. The eight supplied starts go through the actual owner observation seam and installed entry. Earlier presence or ambiguity holds. Earlier verified absence accounts restart. Same-boot verified absence accounts abandoned-open. A usable current-boot mapping retains its reserved UUID. |
| W40a clean, W40b unobservable, W40c later generation | `test_W40a_G04_exact_never_enrolled_teardown`, `test_W40b_unobservable_mount_intent_refuses`, `test_W40c_supplied_later_generation_refuses_below_teardown`, `test_R13_W40_recovery_copy_names_refuse_wrong_root_and_preserve` | Pass at the owner CLI with fixture commands. The later-generation start is supplied. |
| P09 terminal, request and replacement consumers | `test_P09_W04o_authorize_reregister_exact_scope_and_refusal_classifier`, `test_RB02_W32a_P09_supplied_completion_back_check_both_directions`, `test_G02_W12_E35_refused_and_deferred_rows_leave_owner_prefix` | Pass for supplied replacement drift and completion binding, and real terminal refusal. Actual terminal, request and nonce handoffs are downstream. |
| P10 policy and disposition records | W24a/b, W34a and RB02 tests above | Pass in the owner scope shown. Later admitted effects and real positive DISPOSE provenance remain open. |
| RB02 receipt, completion/disposition back-checks and serial loss | `test_RB02_W32a_P09_supplied_completion_back_check_both_directions`, `test_W04k_W34a_RB02_P10_supplied_disposition_and_before_ready_projection`, W03b and W24a/b above | Pass for both directions of completion/acknowledgement checks, receipt and serial loss controls, and model-only disposition projection/back-check. B-1/M own real S composition. |
| G04 independent safety and disposition projection | W09a/b, W24a/b, W32b, W40a/b and supplied disposition projection above | Pass for those scopes. Reboot, enrolled teardown and protected effects earn no positive credit. |

## Open scope and implementation choices

- The owner verifies the pre-staged installed pair in `R/usr/local/lib/upms-gateb` and loads the verified buffers under isolated Python. Setup installs the verified script and boot unit. I used `R/etc/upms-luks.d/instance.tsv` for independently provisioned stable identity and external slot. The external slot must already exist. The locked reader accepts the configured supervisor’s protected record and the root-provisioned form, and refuses unstable or writable-by-others records.
- Independent instance provisioning and never-enrolled teardown have mechanical prechecks outside the model’s scratch transition vocabulary. I placed `live`, `stage` and `custody` under the instance allocation and anchored the setup-only directories by inode. Real captured identities and enrollment require the named later composition.
- Positive DISPOSE provenance remains unavailable at this stage. The code refuses without it. The first-authorization producer currently verifies tool-owned setup roots. B-1/M composition must bind the real supervisor projection paths. The B-2 discovery producer owns the full recovery namespace. The owner checks the copy-name grammar where setup roots are inspected and preserves any encountered bytes.
- A missing body beneath an independent serial, or inconsistent private/public prefix, holds. The tests cover several but not all publication cuts. Revision 7 owner state holds at the revised tool. The separate legacy v7 host reader retains the whole-manifest digest.
- No B-0d mechanism was selected. No gated effect is enabled. Claude integration and independent review, live host evidence, acceptance and downstream deployment are open.

## Verification

The commands use the existing Python environment at `R/../env`. They run from `R`.

```sh
PATH="$PWD/../env/bin:$PATH" PYTHONPATH=src nice -n 19 python -m tests tests.test_gateb_lock tests.test_gateb_host tests.test_gateb_owner
PATH="$PWD/../env/bin:$PATH" PYTHONPATH=src nice -n 19 python -m tests tests.test_gateb_protocol
bash -n ops-draft/upms-luks.sh
git diff --check
```

The final fixture run and model runner results are recorded below. All four modules were selected explicitly across the two commands. No full suite or PostgreSQL cluster ran.

| Run | Result |
|---|---|
| Final three-module fixture command | 88 tests passed in 235.388 seconds |
| Unchanged protocol module command | 55 tests passed in 2102.805 seconds. Each of the three profile explorations visited 11,805 principal states and checked 360,131 lone-ledger rollback placements. |
| Shell syntax and whitespace checks | Pass |

Exploratory history uses the same repository runner command prefix with the module arguments shown. These runs informed repairs and do not substitute for the final run.

| Module arguments or narrowed class/method selection | Executed results in launch order for that selection |
|---|---|
| `tests.test_gateb_lock tests.test_gateb_host tests.test_gateb_owner` | 65 tests with 29 failures and 9 errors, then 65 tests with 7 failures. Subsequent passing counts were 80, 82, 82, 87, 87 and 88. The final 88-test run is above. |
| `tests.test_gateb_host` | 50 tests, 2 failures. |
| `tests.test_gateb_host tests.test_gateb_lock` | 55 pass. |
| `tests.test_gateb_owner` | 10 tests with 1 failure, then 19 tests with 2 failures. |
| `tests.test_gateb_owner.Owner.test_W40c_supplied_later_generation_refuses_below_teardown tests.test_gateb_owner.Owner.test_RB02_W32a_P09_supplied_completion_back_check_both_directions tests.test_gateb_owner.SuppliedOwnerClassifier` | 3 tests, 1 failure. |
| `tests.test_gateb_owner.Owner.test_W24a_W04h_RB02_G04_supervisor_first_policy_projection tests.test_gateb_owner.Owner.test_RB02_W32a_P09_supplied_completion_back_check_both_directions tests.test_gateb_owner.Owner.test_W34a_W04k_P10_missing_positive_disposition_proof_refuses tests.test_gateb_owner.Owner.test_W02_W10a_withdraw_switch_after_valid_owner_plan tests.test_gateb_owner.Owner.test_R13_W40_recovery_copy_names_refuse_wrong_root_and_preserve tests.test_gateb_owner.Owner.test_W04h_W24a_supervisor_policy_crash_keeps_readiness_withdrawn` | 6 pass. |
| `tests.test_gateb_owner.Owner.test_W04k_W34a_RB02_owner_disposition_with_supplied_proof` | 1 test, 1 failure from quoting in the fixture harness. |
| `tests.test_gateb_owner.Owner.test_W04k_W34a_RB02_owner_disposition_with_supplied_proof tests.test_gateb_owner.Owner.test_W04f_W10a_first_enrollment_and_activation_classifier tests.test_gateb_owner.Owner.test_W04h_policy_guard_receipt_taint_and_clear_publication_cuts tests.test_gateb_owner.Owner.test_W04i_boot_serial_reservation_intent_and_current_publication_cuts tests.test_gateb_owner.Owner.test_W04f_active_manifest_and_private_state_publication_cuts` | 5 pass. |
| `tests.test_gateb_owner.SuppliedOwnerClassifier tests.test_gateb_host` | 52 pass. |

## Findings, null envelope and variants

The fixture evidence shows earlier-generation accounting only after verified absence and current-boot roll-forward on a usable reserved mapping. An interrupted close holds before cleanup or retry, even with an intact usable mapping. Missing pinned modules refuse before provisioning. The external ledger accepts configured supervisor ownership or root ownership through a trusted directory chain. The readiness rename cut above is the material open finding. I launched no agents.

This work produced and reviewed fixture gate evidence and ran the normative symbolic model. The examined envelope includes controlled mapping, mount, UUID and boot inputs, actual flock and file synchronization calls on fixture roots, process termination, scope substitution and record loss. The materiality criterion was whether uncertainty could grant an owner effect, erase a hold or publish readiness incorrectly. The envelope excludes real block-device behavior, actual reboot and power-loss durability, production key continuity, live supervisor/owner composition, protected effects, B-0d mechanism choice and Gate C. The test shims replace commands and OS observations below the owner logic.

I ran 18 fixture batches across at least 13 distinct implementation or fixture revisions. The exploratory batches were not all separately hash-bound, so the revision count is a known lower bound. The code went through test-driven repairs to fixture trust modes, owner-file stability, v8 backing locators, policy scope validation, supplied-state encodings and fault handling. Exploratory failures informed the edits. Those fixture cases were reused as regression tests. No held-out set or model selection was used. The unchanged model module defines three profile settings and 106 in-memory counterfactual mutants. These are prescribed test variants.
