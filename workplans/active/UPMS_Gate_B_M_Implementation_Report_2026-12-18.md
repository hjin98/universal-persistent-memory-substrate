# UPMS Gate B stage M integration evidence

18 December 2026 · SSDP 7.2.1 · `upms-increment-16c-merged` · base `aeed3281bd8fc4ee61abdd996ea3d28755d88425`. Paths below are relative to `R/.dev/wt16m`. **M remains held.** FIRST enrollment and the shared fixture composition run. The genuine E23/W12 prepared trajectory and the owner-first receipt ordering are exit blockers.

## Serious challenges and disposition

1. **E23 qualified capacity and retained orchestration.** With a real PG16 control record, exact FIRST activation, clean fixture policy, usable pins and the configured PGDATA alias resolving to live, the shipped `upms upgrade` returns `stopped_source_unproved` without appending PREPARE. B-5a measures stopped identity. `_Entry._measure` supplies FIRST for a pending line, and the installed preparation path has no producer of the PREPARE attestation required by 11i. Ratified 0.42 §B5 requires the allocation envelope, remaining block and inode bounds and external ledger reserve. 0.15 M2 requires a positively qualified profile. `host.require_capacity` measures available capacity against a caller's input demand. Neither its counters nor `Config.allocation_bytes` supply the missing profile qualification or demand. The fixture calls this measurement on each role and the ledger parent against a one-fragment/one-inode control demand and supplies the PREPARE digest. This is classifier/control evidence on top of genuinely enrolled stores. Separately, E23's fresh CLI call ends at its PREPARE append and releases its acquisition. The existing reconcile CLI reacquires. The composed B-2 control holds one actual descriptor session from renewed observation through registration and INVENTORY using the allowed persistent pre-intent OD-7 route. Its session differs from the PREPARE capture session. **Route** candidate 14 §5 D4 amendment to define and bind the qualification input and the supervised driver/session lifetime before repeating M. B-3/B-5b and L3 own the qualified writer bounds and failures. L1 remains dependent on E. The control does not establish a qualified profile or promote the resulting PREPARE prefix.
2. **Owner-first policy receipt can lag an already durable taint projection.** R13 r6's `policy_receipt` row requires durable owner receipt at or before projected guard/taint visibility. On the truly enrolled fixture, owner policy-check withdraws readiness, S writes the exact three-field witness through the frozen adapter, and O projects it. At the injected interruption at `persist_generation_taint-manifest-after-parent-sync`, the on-disk manifest contains a tainted allocation and a raised guard, with an empty receipt list. In `ops-draft/upms-luks.sh` the owner-first branch stores the receipt at `clear_policy_guard`, after the taint steps. At the same cut in the supervisor-first order the four-field witness's receipt already survives. Resuming the owner-first command publishes its receipt and clears the guard. The guard and readiness still prevent ordinary entry at the observed cut. **Route** D4/R13 disposition and an authorized B-0b correction or contract clarification before the M durability item and E.b policy exit. The frozen owner file and its tests were left intact.
3. **Supervisor policy publication is composed through the adapter seam.** R13 r6 names the in-process supervisor reconciliation entry as the origin of the four-field witness. The installed entry supplies policy statuses but no incident attestation. The upgrade reconciliation dispatch is projection-only. The integrated tests feed measured fixture statuses and a scoped test digest to the real B-1 policy adapter and use the real O consumer. The test isolates the complete-sample/verified-violation check and both affected-set and surviving-receipt back-checks. **Route** D4 M to bind the production policy attestation and safety entry before E.b. The policy test seam gives no installed-supervisor producer credit.
4. **SC-1 from the B-5a review.** The readiness-absent, scratch-unmounted second reboot remains a refusal-only cut. The existing B-5a mounted/absent controls and the model's reboot-before-adoption controls cover different cuts. **Route** the owner's §B7.2 reading and the producer-contract amendment before L1 and L4. Retain B-2 and producer-contract identities.

B-0c producer contracts r4 also assigns the same-live/different-socket exclusion residual to B-0d. This run uses one configured endpoint. The PGDATA bad-alias control changes the target while retaining that endpoint. No cross-endpoint concurrency credit is claimed.

## Fixture and boundary inventory

`EnrolledHost` builds one owner fixture root per test selection. It uses the frozen B-0b shell tool in `--stub` mode, with hash-pinned model and lock helper, and an actual stopped PG16 `initdb` directory. The owner shims use deterministic test backing/key material. The harness materializes the shims' mount and sysfs observations for the real host reader. Kernel device/mount identities, ext4 UUID and generation, external-filesystem separation and process dump/core flags are fixture facts. Native fds, file and directory identities, mount-table parsing, owner records, lock files, flock, atomic renames, process restarts, filesystem syncs, chain decoding, projection readback, `fstatvfs` counters and pre-START copy discovery run in the fixture.

The test configuration uses the shipped TOML schema with data_dir in the live role and its derived `pg` path linked back to that pinned role. There is no additional top-level child under the instance mount, which the owner FIRST check enumerates. Same-filesystem retargeting to stage refuses at ordinary and upgrade admission. The nonce consumer takes a descriptor opened from the configured PGDATA and refuses a descriptor for the stage role. This is config and pinned-identity evidence. Production mount/capacity qualification belongs to L1/B-3/B-5b. Per-test branch resets restore the fixture's empty ledger and initial owner publication bytes, preserving the underlying live directory and role identities. No terminal re-enrollment is attempted.

The real enrollment sequence runs O AUTHORIZE, S ENROLL via CLI, and O activation in a fresh process. The same exact pending FIRST digest is consumed across these processes and acquisitions. Actual, supplied and held credit are distinguished below. Probe stdout from entry tests and the sentinel log were kept within scratch storage while tests ran.

## Candidate 14 §3 exit evidence

| Required item | Evidence and credit | Status and destination |
|---|---|---|
| One enrolled host, actual enrolled entries, one helper | `EnrolledHost` and the W10 CLI/owner trajectory. No shimming of adapter or ledger effects | **Met for fixture construction.** Exact artifacts and installation qualification stay E/L1. |
| Both actor orders for each shared operation. Exclusion through sync/readback. Fresh observation after handoffs | `test_M01_W04f_shared_enrollment_locks_through_sync_and_readback`, `test_W04h_RB02_*policy*` and distinct CLI/owner invocations. Nonblocking opposite actor attempts fail at enrollment sync/readback. Both policy orders reach their durable records from fresh observations. Policy attestations enter at the test seam. | **Partial.** M D4 installed policy producer and B-0b receipt gap. Same-live multi-endpoint and protected launch/use/close interleavings B-0d/M2. Genuine disposal/reboot L4. |
| Mixed protocol refusal | `test_M01_mixed_protocol_refuses_without_touching_stores`, mismatched protocol at the real helper and byte comparison | **Met for tested S mismatch.** Full installed old/new cutover orders M2/L-act. |
| Valid owner plan invalidated by withdrawn, stale or conflicting proof | `test_P01_P03_W04f_owner_rechecks_FIRST_after_valid_activation_plan`, frozen owner plans actual activation from exact S ENROLL. Withdraw, substitute, and reverse the two conflicting proof orders only at validation | **Met for FIRST.** Exact operation-specific additional projections M2/L3/L5/L6 under R14. |
| Same-digest reproduction after restart and reacquisition where producer and consumer exist | `test_W10_P04_W04f_real_FIRST_and_missing_or_changed_enrollment`. Immutable owner tuple and matching sole enrolled append, owner invitation/activation from separate processes, PID-present fresh observation rejects activation | **Met for FIRST.** POLICY/receipt and owner disposition are exact record consumers. PREPARE is a fresh check at each applicable boundary. Remaining actual same-digest claims at B-5b/L3, L4, Gate A/L5a, L5b, L6a/L6b or Gate C by producer. |
| W17 separate omission controls | Supplied original/no-write, selected proof and reboot cuts from `tests.test_gateb_b2_classifiers`. Distinct same-boot lost receipt control in `test_W14c_W16_W17e_reacquisition_discards_visible_nonce_receipt` | **Classifier/partial composed.** W17c measured displaced copy omitted at an otherwise admissible disposition still held at L4/L5b/L6. Original/no-write Gate A/L5a. Selected proof L6. Reboot stale receipts L4. |
| Composed rollback with B-2 and B-5a | `test_E23_W04_W12_RB01_prepared_cli_and_projection_observations`, real generated A/J/marker survive restoration of older whole ledger. B-5a reports unknown and model holds `custody_residue_without_attempt`. Real B-2 inventory finds a named copy and leaves it intact. | **Partial.** Actual producers at a supplied-preflight prepared cut. The real qualified trajectory remains M. Write/selection/copy-retirement rollback at B-5b/M2 and Gate C/L6 by producer. |
| §B6.7 controls | `SuppliedCuts` for W05a/b, W06, W07a–h, reboot before W33 adoption and missing enrollment. W10 also exercises surviving ledger with missing owner line at the real entry. | **Met for named classifier cuts.** Expanded later-phase individual loss matrix retains B-1 evidence. Genuine release prefixes L6a/L6b. Adoption B-4 retirement, M2 and L5b. |
| Receipt durability, authorization back-checks both ways, serials with missing bodies | `test_W04h_RB02_*policy*` observes actual owner manifests at the same post-parent-sync cut, refusals for wrong witness scope and rollback below the receipt. `test_RB02_surviving_generation_serial_with_missing_body` supplies a surviving serial ahead of the body and reaches actual owner and host readers. | **Held** on B-0b/R13 owner-first ordering. Supervisor-first observed receipt survives before taint. Completion/disposition back-checks with genuine producers M2/L4/L5b. W09 after E/L2. |
| Prepared-route W14, W16, W18 | Actual durable R13 nonce effects and pin/receipt observations with a supplied PREPARE attestation, wrong role and nonce controls. | **Held** for genuine enrolled PREPARE at M. Specific uncovered cuts below. |
| Enrolled-instance negative for each D3 entry | Real enrolled caller negatives in `test_W12_enrolled_entry_refusals_precede_effects`, `test_W10_P04_W04f_real_FIRST_and_missing_or_changed_enrollment` and E23 coverage below. Prepared-input portions use the supplied-preflight trajectory. | **Partial.** Close remaining entry/cut pairs at M after qualified E23, or E.b/B-5b/M2 for independently staged later prefixes. |
| E23, ordered projections and ordinary hold | Real CLI fails without the qualified envelope. With the labeled supplied proof it appends PREPARE, projects J/A/stage, reaches SETTLE_PREPARED, and ordinary entry stays held. Includes an interruption after J rename. | **Held** at M/D4 for genuine qualified PREPARE and unchanged descriptor session across all ordered stages. |
| W12 settled positive through INVENTORY | Actual B-5a absent observation and B-2 registration, proceed and durable supervised INVENTORY under the reacquired session, ordinary entry held. | **Classifier/control only** on supplied-preflight prefix. M genuine positive remains open. |
| Endpoint and later proofs | Endpoint at INVENTORY, with READER attempt refused before effect. `SuppliedCuts` covers READER/IMAGE/START classifier semantics. | **Endpoint respected.** B-5b/L3 owns authorization and launch after B-0d. |
| W04 composed | Revisions 8 and 7 owner/supervisor publishers exercised for setup, enrollment and policy. PREPARE projections, nonce sync/rename and inventory on supplied-preflight prefix. | **Partial.** Remaining file, rename, parent-sync and independent fault cuts at M. B-0b receipt blocker. Protected close/request later under B-0d/M2/B-4 retirement. W04g after E/L2. |
| W12 composed early branches and W10 | Real ordinary positive after activation and early launch/attach/entry refusals. Actual configured PGDATA resolves to pin, wrong same-device role refuses and stopped identifier measured from PG16. | **W10 met for the actual positive and observed refusals.** W12 partial per D3 matrix and E23. L6a owns terminal retention. |

## D4 r3 witness map and held rows

The method names below are in `tests/test_gateb_integration.py` unless a different module is identified. “Prepared control” means real effects after a supplied PREPARE attestation. All follow-on credit from that state is bounded by that premise.

| D4 rows | Test or cut and credit | Remainder |
|---|---|---|
| W02, P01, P03, P04 | `test_P01_P03_W04f_owner_rechecks_FIRST_after_valid_activation_plan`, `test_W10_P04_W04f_real_FIRST_and_missing_or_changed_enrollment`. Real owner FIRST effect plan with fault input at validation, same-digest real reproduction and unchanged stores on refusal. | Exact later S and O per-effect proof variants M2/L3/L5/L6. S PREPARE proof withdrawal remains M. |
| W03a | The two targeted `test_gateb_ledger.StoreFixture` competing-writer cases supply isolated lower-store credit. M enrollment is serialized through the real store. | Composed simultaneous expected-tail competition remains M. Different endpoints B-0d/M2. |
| W03b, W03c | `test_RB02_surviving_generation_serial_with_missing_body`. `test_W04h_RB02_*`. Supplied serial-ahead cut at actual readers. Real surviving policy receipt under whole-log rollback. | Additional interior bodies and serial loss at L4. Restore serial after E/L2. |
| W04a–e | `test_M01_W04f_shared_enrollment_locks_through_sync_and_readback`. `test_E23_W04_W12_RB01_prepared_cli_and_projection_observations`. `test_W14_W16_W17_W18_nonce_effects_and_inventory_under_one_reacquired_pin`. Enrollment parent fsync check and real store. Prepared control covers J rename interruption, A/fence/settlement, file and parent nonce sync. | Remaining independent crash/sync fault cuts at M, B-5b/M2 and L5/L6 by publisher. |
| W04f, W10a | `test_W10_P04_W04f_real_FIRST_and_missing_or_changed_enrollment`, `test_W04f_interrupted_owner_publication_holds_supervisor_until_owner_recovery` and `test_M01_W04f_shared_enrollment_locks_through_sync_and_readback`. Actual cross-process publication/consumption, selected interrupted publisher cuts and stable marker. | Remaining full prefix matrix at M. Terminal W10b and W04o at L6a/L6b. |
| W04g, W09a/b, G04 | OD-4 held by the witness table until E passes. | E-bounded fixture follow-up, then L2 on separate authorized instance. |
| W04h, W24a/b, RB02 | `test_W04h_RB02_*` composes actual owner tool and adapter stores in both orders using scoped policy proof inputs at the adapter. The two post-taint-sync outcomes differ. | Owner-first receipt ordering B-0b. Installed S producer M/E.b, completion and actual disposition M2/L4/L5b. |
| W04i/j | Real owner setup publishes boot/generation marker. Actual H reads it before S enrollment and after O activation. | Setup/boot fault matrix E and L1/L4. Genuine resumed open E2. |
| W04k, W34a | `tests.test_gateb_upgrade.UpgradeEntry.test_B72_missing_current_mount_keeps_allocation_observation_held` gives supervisor refusal on supplied record/unavailable mount. | Exact mounted-record control E.b. SC-1 held at unmounted reboot. Genuine L4. |
| W05a/b, W06, W07a–h | `test_B67_W05_W06_partial_survival_rescission_loss_and_replay`, `test_B67_W07_each_release_fence_combination`, selected `test_gateb_adapter` controls. Supplied F15-01, rescission and all early/settled fence combinations, including missing RELEASE. | Real Gate A release prerequisites at L5a. Genuine W07 at L6a/L6b. |
| W08, W13, RB01 | `test_E23_W04_W12_RB01_prepared_cli_and_projection_observations`. Actual surviving peers, actual B-2 copy detection, B-5a unknown on isolated whole-ledger rollback. | Genuine qualified prefix and full independent loss/replay set at M. Later observed data loss at M2/L4/L6. |
| W11, W20 | `test_W11_W20_real_enrolled_reader_holds_missing_and_wrong_mounts`. Genuine enrollment with fixture mount data, absence, missing one and wrong filesystem. | Remaining link-by-link M enrolled controls, L1/L4 actual topology and inode witness. |
| W12/E01–E07 | `test_W12_enrolled_entry_refusals_precede_effects`. Real daemon startup in both supplied postmaster states, worker starts, staging/jobs sweep and restore reconnect. | Running/sweep-lane timing and each projection/changed-binding cut on genuine prefix remain M/E2/L3. |
| W12/E08–E16 | Same test covers shared restore/test/physical entries, source-overlap distinct target and cleanup. Actual early refusal with prepared control. | Individually reached stopped/running and standby/invalid-intake dispatch branches and distinct-target positive remain M or the separately authorized successor control. |
| W12/E17–E22 | Same test covers archive run and RPC retry, inventory, transfer and replica, worker start, deletion, purge, rotation and destruction entry. | Dedicated scheduler/continued-use, transfer-child and individual fault matrix remain M/E2. Actual covered process launches remain gated through B-0d. |
| W12/E23 | `test_E23_qualified_preflight_missing_and_PGDATA_pin` real upgrade CLI failure and pin check. `test_E23_W04_W12_RB01_prepared_cli_and_projection_observations` and W14/W16/W18 prepared control. | Complete qualified preflight and single capture-to-INVENTORY session remain M/D4. |
| W12/E24–E26 | W12 early capture negative on real enrolled route. `test_E24_P05_I01_I02_reader_image_start_and_saved_intent_classifiers` and B-5a E25/F97 controls. | E25 positive Gate A/L5a. E26 retirement B-4/M2/L5b and OD-5/L6, actual reader and START B-5b/L3. |
| W12/E27–E35, W40d, G02 | W12 dispatch and restore/backup/transfer controls. W10 actual enrolled teardown refusal with unchanged owner stores. | Dedicated E35 owner scenarios and per-entry variants remain M/E.b. Resumed material E2. No real enrolled teardown authorization. |
| W14a/b/c, W17e/f | W14/W16/W17/W18 prepared control plus `test_W14c_W16_W17e_reacquisition_discards_visible_nonce_receipt`. Actual persistent pre-intent reacquisition, renewal after final sync, stale-plan refusal and fresh visible-file/parent sync. | Same capture session W14a and qualified capacity/identity field-crossing variants M/L1. W17f reboot supplied at M, genuine L4. |
| W16.1–.10 | W14/W16/W17/W18 prepared control covers empty, complete temporary, partial held before cleanup, visible before sync, forged final, unexpected temporary, coexisting paths, and lost/changed/extra registered nonce. W14c supplies the stale receipt boundary. | Same variants on lawful genuinely prepared route M/L1. B-0d/successor owns protected partial cleanup. |
| W16.11–.13, W18.1–.12 | Actual enrolled stopped live pin to registered lower caller with the prepared control. Same pinned object and wrong role. Actual nonce rename under held directory and post-registration nonce substitutions. | Recreated directory/witness, scratch pin loss, cross-FS rename/copy, new generation, changed inode/generation, stale same-session path, and signed historical device controls remain M/L1 or L4 where a qualified changed-device restart is required. |
| W17a–d, P06 | Named original-admissibility, no-write, selected proof and disposition classifier controls from B-2. | Gate A/L5a, L4/L5b/L6. W17c actual displaced-copy decision with omission remains held. |
| W19c/e, P02, P10 | FIRST same tuple. Registered binding matches the configured PGDATA fd in W14/W16/W17/W18 control. Original B-2 isolated and supplied checks remain scoped to their callers. | Same-survivor/changed-device revalidation using actual installed consumers and prior-attempt rejection remain M/L4/L5. W19d verifier B-5b. |
| W33a/b | `test_B67_W33_supplied_reboot_before_adoption` checks old plan stale and no adoption inference. | Genuine request/completion/successor path B-4 retirement/M2, L5b live. |
| W44a/b, FW01, FW02 | Real named B-2 copy detection, measured B-5a positive absence and unknown on faulty prepared control, and actual pre-reader INVENTORY effect. | M qualified prefix. Actual copy creation and physical write trace B-5b/L3 and Gate C. Independent owner paths under M/E.b. Other supplied phase holds retain prior B-5a credit. |
| P05, I01/I02, F97a–c | READER/IMAGE/START are classifier inputs only. B-5a targeted F97 cuts repeated. Supplied saved START and lost-intent checks named above. | B-5b/L3, Gate A/L5a or Gate C by phase and lawful producer. Alternate live START fault branch in successor. |
| P08/a/b | Supplied W07 and isolated P08 controls exercise RELEASE identity and fences. | Fresh later PREPARE/DEENROLL consumers and release reproduction L6a/L6b. |
| M01 | Real enrollment contention in both orders through owner/ledger readback, protocol mismatch refusal, fresh actual owner and supervisor observation on handoffs, separate policy order controls. | Installed policy producer, broader actor schedules and disposition M/E.b/L4. Post-cutover M2. |

## Mutation campaign

Every variant changes one guard in a disposable scratch copy. The committed baseline and each scratch candidate use a fixture binding. The model, model tests and owner tool were held fixed. “Killed by reason” denotes a different refusal, not a demonstrated unauthorized effect.

| Mutant | Guard removed or bypassed | Oracle |
|---|---|---|
| C01 | Configured PGDATA must resolve to the live pin | E23 wrong same-filesystem role |
| C02 | Surviving enrolled ledger with missing owner line | W10 rejects legacy fall-through, with no-launch trap |
| C03 | Allow J as a prepared projection | E23 ordered J projection |
| C04 | Allow A as a prepared projection | E23 ordered A projection |
| C05 | Allow stage marker as a prepared projection | E23 ordered stage fence |
| C06 | Allow settle-prepared as a prepared projection | E23 durable settled row |
| C07 | Apply the stopped-source/first-write observer | E23 identifier and prepared append |
| C08 | Project independent recovery-copy inventory | RB01 keeps the discovered copy and observes unknown |
| C09 | Hold first-write observation unknown on failed settled scope | RB01 earlier-ledger and unauthorized residue cuts |
| C10 | Supply pending-line FIRST attestation | W10 real pending line, S ENROLL |
| C11 | Execute the validated owner-enrollment append in the S CLI path | W10 exact enrolled row |
| C12 | Sync the ledger parent after rename | M01 actual sync target observed under lock |
| C13 | Check readiness serial against owner bodies | RB02 readiness refusal mapped from surviving serial |
| C14 | Require a measured violation before supervisor-first witness | RB02 clean-sample control with otherwise valid attestation |
| C15 | Compare planned acquisition identity with current acquisition | W17e exact stale-plan refusal after reacquisition |

## Changed files and authority

Stage M factors the existing configured-PGDATA check into `_Entry._require_configured_live` so the direct B-2 composition uses the production check without a duplicate nonce observation. Its established callers still execute the same checks. The only new implementation artifact for M is the integration test module. B-5a changes are documented and hashed in the separate revision-2 report.

| File | SHA-256 |
|---|---|
| `src/upms/gateb_entry.py` | `e99b1173776cbd4020129ffa33f72177ba38a9d7f489e2aff2a7fb8c5a04ad92` |
| `tests/test_gateb_integration.py` | `fa348fa04d6440d884e67238b8b2ceb17d7bd807ed5307cca03ac0a41a763974` |
| `src/upms/gateb_protocol.py` | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `src/upms/gateb_lock.py` | `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9` |
| `src/upms/gateb_host.py` | `9a29cc6b7f33efb33c83f012453a6230bd4cdcd83629aabe9ebff01cdebbe46b` |
| `src/upms/gateb_adapter.py` | `258db0c690e5c5226cb0cefe1fcc83e5a166bd5ac18e977b71a53ae8ad7aff9c` |
| `src/upms/gateb_ledger.py` | `27590fa46e6bb57075cb6295449ca1ad1174d626577ff661bcfec71d5b12b6b2` |
| `src/upms/gateb_owner_records.py` | `f29877f42975419cc1fd66baa218b6d839ecbd7a451fb993f4aed9b7598382b9` |
| `src/upms/gateb_nonce.py` | `ce92b7f879ba42af7d0a9cc65a18412aef8965c99d862a93c43704ac1cd473e8` |
| `src/upms/gateb_recovery.py` | `7d66b1d1bc0d64768fc912169863ab6ad000bd87358fd4edd2e888e56e2dff5f` |
| `tests/test_gateb_protocol.py` | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |
| `ops-draft/upms-luks.sh` | `6e6a8d260061dde50eef3c5e119a5302de5fccd29f818353c63f37105e72744a` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md` | `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4` |
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r6_2026-12-18.md` | `0ded9d56ca201496ffd905a4f3bcaede6dfb5d1f7eb8818f69e76b539739e933` |
| `workplans/active/UPMS_Gate_B_B0c_D1_Operation_Contracts_r3_2026-12-18.md` | `9444d361ceb4ce799695aa8193d06856703358ac8668140e598998ecad053f3a` |
| `workplans/active/UPMS_Gate_B_B0c_D2_Owner_Producers_r2_2026-12-18.md` | `8743d3a9d8165d7a42464d49b0463ace888e54c9dba635be9ed96517bc9e5e12` |
| `workplans/active/UPMS_Gate_B_B0c_D3_Entry_Matrix_r4_2026-12-18.md` | `ae80e738a2018afb5e4fe2420094e1eb86c47673cbf8862587170afc842c040e` |
| `workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r3_2026-12-18.md` | `3c947cf66ac6414c5753ebecdda9a14f5613863e31959ab1cd2cf879a8a9d5ae` |
| `workplans/active/UPMS_Gate_B_B0c_D5_Reachability_r2_2026-12-18.md` | `023cbc2a9a91811bd4a81f2cd697944de7ec8be461976fcd1566e99c71516847` |
| `workplans/active/UPMS_Gate_B_B0c_D6_Lock_Descriptor_Lifetimes_r2_2026-12-18.md` | `37eaf939171d851f57bc89928d755d2b764493c0539fd998380446cfe6913014` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r4_2026-12-18.md` | `bd31953ce7c18ccaaa492d78123ed2a850325f55a6b6c88b37925ae9546175a8` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md` | `25520f52d27ec4102cc6c38f3824d9b08982664c974f8b523248c6da8a7573f8` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md` | `c16eb4dcb3068302ddf0d37e93b38f7758ab67dc157dc316da60cd7af7a24dfd` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md` | `cb24d4f9360701151409d53a5530a97a5e45c9dbf2091485d1552255efba7fdc` |
| `workplans/active/UPMS_Gate_B_B5a_Implementation_Report_r2_2026-12-18.md` | `1cd13971643228880d7cf3c9f71a86b28e691194cc5fbcef66a309bc68cc2b3e` |

### Predecessor reports and reviews

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B0b_B2_Implementation_Report_r5_2026-12-18.md` | `64f231b19bba975d81ccf26335337b34554fa072e9309f573ef6bb7ce27d9ad8` |
| `workplans/active/UPMS_Gate_B_B0b_Claude_Review_2026-12-18.md` | `b762efd1bd12542d1da2e78cb090d581527861c247a1c72c5e17c8989a00f4e7` |
| `workplans/active/UPMS_Gate_B_B0b_Claude_Review_Part_A_Implementation_2026-12-18.md` | `3105338ccc96efd3b24e6bee2acd284e4d99ae8b5424d22724901834b53cc98d` |
| `workplans/active/UPMS_Gate_B_B0b_Claude_Review_Part_B_Tests_Coverage_2026-12-18.md` | `4c4ebd77e3649d807780c7e066df906fb0b027adafc161090a88b72a7747a638` |
| `workplans/active/UPMS_Gate_B_B0b_Implementation_Report_2026-12-18.md` | `2d1e7ebe120dc32e6dc291ab81f08ce1069e1111a28802cf42e4f33221f28d03` |
| `workplans/active/UPMS_Gate_B_B0b_Implementation_Report_r2_2026-12-18.md` | `2f25a08dcce43a3da4883ca0258626e2e09b6b3f22cb286cbc51f24dfcc5610e` |
| `workplans/active/UPMS_Gate_B_B0b_Implementation_Report_r3_2026-12-18.md` | `4ffca0090da7bbe2ce64f8215a3d869fb8b0f61b8e17e1e373222260830a8c4b` |
| `workplans/active/UPMS_Gate_B_B0b_Implementation_Report_r4_2026-12-18.md` | `fbccb5d9ce4a6cd316b98eb6785166255043375c8eda93ecbf7077f4d41f09aa` |
| `workplans/active/UPMS_Gate_B_B0b_Implementation_Report_r6_2026-12-18.md` | `db3a5dcdee87d45f8f22e1e4f6187977e0975cd290faf4e502b46144265c0315` |
| `workplans/active/UPMS_Gate_B_B0b_R2_Claude_Delta_Review_2026-12-18.md` | `a97f5db688df91f7113e689703e4c35b50d9d7853856b8573167bf755419b84b` |
| `workplans/active/UPMS_Gate_B_B0b_R3_Claude_Delta_Review_2026-12-18.md` | `848f0daa458af3c59bb21fc8cf91cdba483f29adf2c6cf7f1b95bf4d8a3fbe24` |
| `workplans/active/UPMS_Gate_B_B0b_R4_Claude_Check_and_Exit_2026-12-18.md` | `8d4a994e50e267830681cd836ca3b089bde35f36945ef209d9d119f78ed6bc84` |
| `workplans/active/UPMS_Gate_B_B0b_R5_and_B2_R3_Claude_Review_2026-12-18.md` | `b7ccbd58db950cd74674d7c684acd9ea26e283d4b1768e8e2da1bf667192da12` |
| `workplans/active/UPMS_Gate_B_B0b_R6_and_B4_R2_Claude_Review_2026-12-18.md` | `dd7cc0c5cd239a611f5f1bc1ac4900483d2f5d401885a70eb63c7fa52677c169` |
| `workplans/active/UPMS_Gate_B_B0c_Claude_Review_2026-12-18.md` | `ebfca6818ed3a1beb9bedececfb7185aae3ed93af4e60af691bdd1b68d9083f1` |
| `workplans/active/UPMS_Gate_B_B0c_Claude_Review_Part_A_Challenges_2026-12-18.md` | `6663888ca736cec2c2f22aff0ff7707b708f1c4ac2c965a33f663e98a7d32ad2` |
| `workplans/active/UPMS_Gate_B_B0c_Claude_Review_Part_B_Witness_Allocation_2026-12-18.md` | `d139ef8f3fd7c9988274536ff3fa4c3691c8211daed6a0ada0a015557d61686e` |
| `workplans/active/UPMS_Gate_B_B0c_Claude_Review_Part_C_Contracts_Interfaces_2026-12-18.md` | `13e3e9aa96e78b535aef1f48192b3f53c7b759419de2be5d2d7210da4c621b83` |
| `workplans/active/UPMS_Gate_B_B0c_Exit_Trace_2026-12-18.md` | `7ed078e3074dbe44a1220cfa396c8f388c00442361a3ab22780cd0d2f23d9f78` |
| `workplans/active/UPMS_Gate_B_B0c_Exit_Trace_r2_2026-12-18.md` | `1e6c099bf3f525a6503f8481d01ca04e131748082723ddbf75be1aaa8f26b48c` |
| `workplans/active/UPMS_Gate_B_B0c_Exit_Trace_r3_2026-12-18.md` | `677401a0a09eb7aa4bc5b1130d9e4d4c417b0f559ad83eb88c122ddd07795f10` |
| `workplans/active/UPMS_Gate_B_B0c_R2_Claude_Delta_Check_2026-12-18.md` | `1de8cee85f269eaa247c02889aace33a9016185e3cf0a0f3a324216378d8a0a3` |
| `workplans/active/UPMS_Gate_B_B1_Claude_Review_2026-12-18.md` | `ca75d62a63b0d4710a4d90f114c790f5df43061f3d4f0b7f88167d21d0eab4c1` |
| `workplans/active/UPMS_Gate_B_B1_Implementation_Report_2026-12-18.md` | `d3a8dfafb8f5f45a2cc7793340b21ee8186f072c40729c9f7c5797b2ff4ce264` |
| `workplans/active/UPMS_Gate_B_B1_Implementation_Report_r2_2026-12-18.md` | `525a26285b467efaa59e4bb1329c6e8fa83c01b8f3f6926909b6bc38cf9fb511` |
| `workplans/active/UPMS_Gate_B_B1_Implementation_Report_r3_2026-12-18.md` | `6c47ac1ef4d2ffef58fc3269189363e3eb0427adff73852252b267d2bc10d3a7` |
| `workplans/active/UPMS_Gate_B_B1_R2_Claude_Delta_Review_2026-12-18.md` | `bc60675ac16873947d175ee40a01be06f7f53ba30f2d6db1609e7ecfa62fcbb5` |
| `workplans/active/UPMS_Gate_B_B1_R3_Claude_Check_and_Exit_2026-12-18.md` | `433c28b057754238e9f90c453d6ca0cc908d59b9d91d35ed4a4bdfa7a9176bfe` |
| `workplans/active/UPMS_Gate_B_B2_Claude_Review_2026-12-18.md` | `d38a0152e45667572f96971f3e983eae74128acbbfc1ab221ca0b14fbd90fd10` |
| `workplans/active/UPMS_Gate_B_B2_Implementation_Report_2026-12-18.md` | `7eb561802f26823ce2d9844ef435a33ac0573a55bfa092abcfc86b0c536656fb` |
| `workplans/active/UPMS_Gate_B_B2_Implementation_Report_r2_2026-12-18.md` | `ea8b61a2acc21746a1757c19f0113fbd3dac57697129bf6f5172428d48f902bd` |
| `workplans/active/UPMS_Gate_B_B2_R2_and_B4_Claude_Review_2026-12-18.md` | `4d210eb77984a75680b7ff7b553fd19e45d55e1a1c89273631f7cdc19b3ba1e7` |
| `workplans/active/UPMS_Gate_B_B4_Implementation_Report_2026-12-18.md` | `d8457d2cf828685731b8a96cb927c398926195b66ad9bded8db563c5ccb7b0b4` |
| `workplans/active/UPMS_Gate_B_B4_Implementation_Report_r2_2026-12-18.md` | `9ad0d7507c90c074eefaa3a1db696461c769b495c81cbd491a0221eee9b60048` |
| `workplans/active/UPMS_Gate_B_B4_Implementation_Report_r3_2026-12-18.md` | `27f87cbd3fd31a286508b574682415137ad310e89044f3af3f008b8ac4610087` |
| `workplans/active/UPMS_Gate_B_B4_Implementation_Report_r4_2026-12-18.md` | `acc5789b50b054d86c2eb289920c301d5f69f487c16d989d6c94b123bf3e7512` |
| `workplans/active/UPMS_Gate_B_B4_R3_Claude_Delta_Review_2026-12-18.md` | `3c5f3ebbee1a1d0083fe2ddea07d4a950041875eab4cfddf4a77d385dbafe6c4` |
| `workplans/active/UPMS_Gate_B_B4_R4_and_B5a_Claude_Review_2026-12-18.md` | `d57ad31cd03c6e373cdb90fb166d40d3d5eca8a95c0644f2f221968bf4ed1680` |
| `workplans/active/UPMS_Gate_B_B5a_Implementation_Report_2026-12-18.md` | `d60c5ac906e72d154a23c2f8cdc6991aa2f1f99d3f11b47d852153e23c2a62c1` |

## Runs and comparison

All test invocations used the bound fixture-host launcher and `nice -n 19 python -m tests`. The local PostgreSQL binaries supplied stopped fixture control files. No new dependencies were fetched.

| Selection | Evidence |
|---|---|
| Common B-5a, fixture, routing and daemon FailedStart selectors | Committed HEAD 59 passed in 139.182 s. B-5a r2 passed 77 in 190.325 s. After the M production refactor, the same selectors passed 77 in 205.282 s. |
| Same eight targeted M tests with the test harness copied onto HEAD | HEAD 8 passed in 95.825 s. Candidate 8 passed in 93.412 s. The comparison includes policy ordering, owner/supervisor enrollment contention, early entry refusal and supplied-state oracles. Its owner-first test records the ordering defect at both revisions. |
| Existing targeted classifier, first-write and store checks | 15 passed in 2.684 s. Includes W17 omission/reboot controls, named W05–W07 and P08 controls, the two W03 competing-tail witnesses, §B9.7 cuts and the §B7.2 unavailable-mount refusal. |
| Additional M entry cuts | W04f owner interruption before recovery passed in 8.958 s. The expanded W12 blocked-worker lanes, archive/verify/abandon and direct transfer checks passed within the two-test run. W10 rekey was rerun with its required request argument and passed in 11.827 s. |
| M integration, B-2 classifiers and fixture sentinel | 27 passed in 749.288 s across `tests.test_gateb_integration tests.test_gateb_b2_classifiers tests.test_fixture_host`. The prepared control registered all six bindings, appended INVENTORY under the same reacquired descriptor session and refused the subsequent READER transition. |
| Final supplied-state additions | Four `SuppliedCuts` tests passed after adding independent P08a/P08b next-consumer checks. |
| M mutants | All 15 exact scratch mutations were killed by their named oracle. C01, C13 and C15 are reason-sensitive negative checks with independent remaining refusals. C02 was intercepted by the no-launch guard. C11 lost the expected ledger append. C12 removed the actual parent sync while preserving the hook label. |

An early test-module invocation collected the imported frozen Owner test class and was stopped. The harness now imports that class via its module so the final selections run the intended tests. During development the fixture's shim property text, trusted home and ledger-directory mode were corrected as the real consumers identified those seams. The owner proof test was refined to assert the recorded-proof refusal, and the launch tests were aligned with the actual transaction gates. The original nonce-loop attempt reached all six registered rows, then used the wrong operation enum spelling in the INVENTORY test. The candidate uses the model's `REGISTER_COPY_OBLIGATION` spelling and the actual effect readback to carry the target between operations.

The successful launcher runs, including the 27-test integration run and the focused 77-test regression, had zero real-host sentinel entries. The sentinel's deliberate denial controls logged only to separate disposable roots. Temporary test, HEAD and mutant copies were removed. No `/tmp/upmspg*` remained.

## Null envelope and variants

The evidence covers fixture-root owner and supervisor publication, enrollment, process restart and reacquisition, host/PGDATA identity, injected loss, locks, pre-reader nonce and inventory work, and supplied-state protocol classification. Coverage ends before reader authorization. Fixture device and key shims, supplied PREPARE and policy attestations, injected faults and process-kill behavior carry their stated scope. Real kernel topology and allocation separation, power-loss durability, measured post-START writes, Gate A no-write, live OD-4, unmounted §B7.2 success, production profile qualification and independent review remain outside this evidence. No sub-agents ran. There were 34 distinct single-guard scratch variants across B-5a r2 and M. Source comparisons covered committed HEAD, B-5a r2 and the M candidate. The targeted suite also evaluated the fixture and assertion revisions listed above.
