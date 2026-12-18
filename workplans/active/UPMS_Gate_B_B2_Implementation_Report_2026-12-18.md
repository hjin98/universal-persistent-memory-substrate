# UPMS Gate B B-2 implementation report

18 December 2026 · OpenAI implementation · SSDP 7.2.1 · baseline `82a2e40e21ff5bbf04c3661a0a978490c40d7be6`.
R denotes the root for the applicable repository or fixture. This change is available for Claude integration and review. B-2 exit remains open.

## Possible SERIOUS CHALLENGES

1. **Sync failure and observable partial state — D4 and model owners.** Candidate 14 B-2 requires a sync failure to leave a partial nonce that holds. D1 r3 treats a temp sync failure as loss of a local receipt. In the isolated publisher, write all 32 bytes, inject EIO on that inode's `fsync`, then discard the publisher and read the held namespace again. All 32 bytes can still be visible. The exact 11i intent classifies `sync_nonce_temporary`, and successful re-sync completes registration. 11i selects gated `remove_partial_nonce_temporary` only for the independently observed recognized partial state. The short-write and empty-after-kill cases separately observe that hold. A complete temp with and without the failed sync has the same durable inputs at restart. Clarify the requirement as conditional on measured partial publication, or specify a durable failure distinction and re-review the model. No cleanup or forced conversion of the complete temporary is claimed.
2. **Real prepared-route registration on an unenrolled entry — D3 owner and D4 witness allocation.** D5 r2 and candidate 14 reserve actual enrolled PREPARE to M. 11i `_enrollment` at 1314–1346 returns `no_owner_authorization` or `owner_enrollment_line_missing` without the owner line. Reconciliation reaches registration at 1836–1841 only after active enrollment, actual prepared or re-registration history, and the applicable guards. The existing legacy image preparation produces a version-3 record, with no Gate B captured binding or external intent. The isolated tests use actual file publication with supplied 11i attempt histories below the entry routing. Grant that seam credit explicitly or allocate the genuine trajectory to M. A legacy entry cannot create a second source of intent authority.
3. **Durable coverage of additional owner destinations — D4 and producer contracts owners.** 0.42 §B3.5 requires registration before write and independent obligations for verification, stage and diagnostics. 11i INVENTORY carries the exact PREPARED digest and bound generation tuple. It has no arbitrary destination-name fields. The producer derives the R13 names and preserves the independent exact owner destinations and generations supplied to it. Compose with real deterministic destination producers or an approved independently surviving record before claiming durable coverage of all additional names under restart. Unknown names and unavailable generations hold at the producer.

## Implementation and binding

The lower nonce publisher reads actual final and temporary names through verified pins, uses the existing adapter to validate physical effects against fresh observations, and retains actual file and parent receipts only in the acquisition that issued them. It confirms the ledger and projections before the effect, holds the instance writer lease through readback, and uses descriptor-relative no-replace rename. The B-1 adapter continues to own intent and registration appends. The lower cluster/custody consumers check exact registered aid-1 and the current configured endpoint and pin. The explicit registered branch of `checked_intent` uses adapter reconciliation. The installed E24 route remains B-4/M work. The legacy verifier in `upgrade_capture.py` carries W19d to B-5b, and the restore work-root and sweep ordering in `restore_command.py` stays on the B-4 routing ledger. B-5a supplies measured pre-START absence to the composed prepared-route test.

The copy producer enumerates held custody, stage and all scratch allocations independently of ledger attempts. It probes expected names, verifies scratch generations, checks aliases, returns positive absence only on complete observations, and sends custody/decompression residue to their own 11i fields. It retains exact role, name and generation for independent copy-owner obligations. The partial-alias check consumes the held final-link durability proof and rejects uncertain or mismatched links and selected cleanup. It performs a namespace check. B-5b/L3 owns the sealer's real final publication and synced unlink.

The lower seams reuse the B-0b descriptor-session pins because that helper exposes revalidation without a public pin accessor. A public read-only accessor is a B-0b integration item. The tests supply nonce basenames internally. Installed binding of those names, actual endpoint acquisition composition, and non-copy classification on populated roots belong to the composed producer/entry review. In this isolated producer an unknown candidate holds, including a name whose owner has yet to establish its type.

| B-2 implementation or test path relative to R | SHA-256 |
|---|---|
| `src/upms/gateb_nonce.py` | `be39b82356971efb3dc8813538f9d6afd3c79b1fdb6269ceca066f2130107c14` |
| `src/upms/gateb_recovery.py` | `1ab7841e5a07db92a750e3f3797cae7350b9577bab834a64156208e809c8dbad` |
| `src/upms/upgrade.py` | `a67de9b0fa8dd8516f330b7163e5e16e353e902285832a413e420f983d425120` |
| `src/upms/upgrade_custody.py` | `856617442918d37612764e55ca1ca303d0d145c8dc4eabf2950d125d6105d148` |
| `tests/test_gateb_nonce.py` | `9bbc977d336d81600f7b060bce1fff4d44f37a2983bdcd208e1001554ee266e0` |
| `tests/test_gateb_recovery.py` | `adedad6463ab43f4374f7b78d77759b1bfc32d99083f39a4146dd49f8a614142` |
| `tests/test_gateb_b2_classifiers.py` | `46cc469aeb9f7a0c60886aaaa4154c4bc265d580af55f5b893a80b7fa39a7977` |

| Bound input relative to R | SHA-256 |
|---|---|
| `workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md` | `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4` |
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r5_2026-12-18.md` | `2d77931c08ae8df01227333eb48d5dbbcffab9675612fbd7f7a81a0f887d2471` |
| `workplans/active/UPMS_Gate_B_B0c_D1_Operation_Contracts_r3_2026-12-18.md` | `9444d361ceb4ce799695aa8193d06856703358ac8668140e598998ecad053f3a` |
| `workplans/active/UPMS_Gate_B_B0c_D2_Owner_Producers_r2_2026-12-18.md` | `8743d3a9d8165d7a42464d49b0463ace888e54c9dba635be9ed96517bc9e5e12` |
| `workplans/active/UPMS_Gate_B_B0c_D3_Entry_Matrix_r4_2026-12-18.md` | `ae80e738a2018afb5e4fe2420094e1eb86c47673cbf8862587170afc842c040e` |
| `workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r3_2026-12-18.md` | `3c947cf66ac6414c5753ebecdda9a14f5613863e31959ab1cd2cf879a8a9d5ae` |
| `workplans/active/UPMS_Gate_B_B0c_D5_Reachability_r2_2026-12-18.md` | `023cbc2a9a91811bd4a81f2cd697944de7ec8be461976fcd1566e99c71516847` |
| `workplans/active/UPMS_Gate_B_B0c_D6_Lock_Descriptor_Lifetimes_r2_2026-12-18.md` | `37eaf939171d851f57bc89928d755d2b764493c0539fd998380446cfe6913014` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r2_2026-12-18.md` | `db51dffa1fca936802a5d76a0c049311f1ceb6aad3d2ba75f3f08094b8558d0f` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md` | `25520f52d27ec4102cc6c38f3824d9b08982664c974f8b523248c6da8a7573f8` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `workplans/active/UPMS_Owner_Decisions_Gate_B_OD6_OD7_2026-12-17.md` | `67046a7d193387b5719934b9e91a64ab1cd9f231ac6aa83ec943cfd371fbf19d` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_OD7_Reregistration_2026-12-17.md` | `4e605c4f85740c0115d5e5160190103906a30c5ae0cda388631605dc12cc2766` |
| `workplans/active/UPMS_Gate_B_B1_Implementation_Report_r3_2026-12-18.md` | `6c47ac1ef4d2ffef58fc3269189363e3eb0427adff73852252b267d2bc10d3a7` |
| `src/upms/gateb_protocol.py` | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `tests/test_gateb_protocol.py` | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |
| `src/upms/gateb_adapter.py` | `31a0beb59cb639893eaa11b24821d0b1e69f3a701a7167eee9f748ca7d66c4c8` |
| `src/upms/gateb_ledger.py` | `27590fa46e6bb57075cb6295449ca1ad1174d626577ff661bcfec71d5b12b6b2` |
| `src/upms/gateb_owner_records.py` | `f29877f42975419cc1fd66baa218b6d839ecbd7a451fb993f4aed9b7598382b9` |

The r5 inherited source table still references pre-B-0b versions of `gateb_host.py`, `daemon.py` and `upms-luks.sh`. The fixture-tested versions below already exist at HEAD. The B-0b r3 report and Claude delta bind the host and daemon, and the B-0b r4 report and Claude exit bind the owner script. R13's inherited `upgrade.py` reference resolves to the pre-edit HEAD bytes. Rebind the actual composed source identities at integration. The r5 T-1–T-4-only edit preserves the historical source table.

| Verified inherited source relative to R | SHA-256 |
|---|---|
| `src/upms/gateb_host.py` | `9a29cc6b7f33efb33c83f012453a6230bd4cdcd83629aabe9ebff01cdebbe46b` |
| `src/upms/daemon.py` | `d8d89e0abea916ba7955173e8375a057f8ae8a89bc10e16ce33d179976f10773` |
| `src/upms/gateb_lock.py` | `329beb486763a8ffb2531866edd5c35af95246a2ae3a43c8243fd7808ec8bb53` |
| `ops-draft/upms-luks.sh` | `a04634359995ff34f6477dadd99a84d9af089b0b1639ad72938e4b49fc7a3c9f` |

## Witness ledger

`NonceFixture` supplies the attempt/attestation precursor to B-1 at its observation seam, under real fixture locks and descriptors. The fixture owner manifest stays unenrolled. `DecisionBoundaries` supplies model inputs and earns classifier credit. `RecoveryFixture` runs the actual producer or namespace predicate.

| D4 r3 row | Test and credit | Held |
|---|---|---|
| W04e | `test_W04e_kill_at_each_physical_cut_then_classify_and_continue` kills at six named physical cuts and checks the next hold or registration. The fsync-fault, no-replace and readback tests exercise real file effects. | Composed enrolled publisher at M. Full-temp EIO conflict above. |
| W14a–c | `test_W14_W15_W17_registration_preflight_at_first_reacquired_and_renewed_intents` tests first, lost-before and lost-after plan/apply with each evidence field varied. `test_W14_W18_recreated_pin_holds_before_preflight_or_renewal` crosses the actual pinned path. Classifier and lower producer. | Genuine E24 and its verified stopped-source and capacity producer. |
| W15a–c | First, lost before and renewed cuts on the released replacement route in `test_W14_W15_W17_registration_preflight_at_first_reacquired_and_renewed_intents`. Classifier. | L6b and SC-5 owner decision. |
| W15d–i | `test_W15_P09_reregistration_authorization_scope_and_selected_live` varies release head, role and selected-slot scope, then tests custody, stage and combined retained-intent cases. Classifier. | Genuine authorization, release and nonce handoff at L6b. |
| W16.1, .2, .4 | `test_W04e_W16_absent_complete_temporary_and_visible_final_resume`, kill matrix and separate final/parent sync faults. Actual file producer with supplied capture and intent. | M prepared route. |
| W16.3, .5–.7 | `test_W16_partial_temporary_exact_gate_and_forged_paths` distinguishes recognized partial, forged final, unknown temp and coexistence. Actual filesystem and classifier. | Protected cleanup. |
| W16.8–.10 | `test_W16_registered_loss_change_or_extra_nonce_are_never_republished`. Actual files with supplied registered route. | M enrollment. |
| W16.11 | `test_W16_W18_scratch_descriptor_loss_and_equal_witness_controls` gives equal-witness model controls. `test_W14_W18_recreated_pin_holds_before_preflight_or_renewal` gives the actual path replacement hold. | Genuine equal-inode/generation recreation remains supplied and subject to OD-6/7. |
| W16.12–.13 | `test_W16_scratch_lost_pin_before_and_after_intent` distinguishes fresh pre-intent authority and named post-intent hold. Physical pin fixture with supplied prefix. | L4 restart and disposition. |
| W17a–b and P06 | `test_W17_P06_original_admissibility_and_independent_no_write_at_each_cut` tests independent omissions at ABANDON and RESCIND, append and projection. Classifier. | Gate A measured producers and L5a. |
| W17c–d | `test_W17_selected_proof_at_release_and_disposition_at_their_consumers` checks omitted REREGISTER and RELEASE. Reboot test separately withdraws exact scratch DISPOSE. Classifier. | Individual physical every-copy evidence and the selected allocation remeasurement. |
| W17e–f | `test_W17e_same_boot_fresh_lifecycle_needs_its_own_sync_receipts` re-acquires actual lifecycle. `test_W17_stale_receipts_after_supplied_reboot_on_both_routes` tests stale plans and the subsequent hold or completion. Lower producer and classifier. | Real reboot at L4. |
| W18.1 | `test_W18_same_filesystem_rename_requires_fresh_pin_before_resume`. Actual same-inode rename and resumed completion. | M route. |
| W18.2–.3 | Crossed filesystem observations in `test_W14_W15_W17_registration_preflight_at_first_reacquired_and_renewed_intents`. Classifier. | Fixture roots shared one measured device. Actual cross-filesystem rename/copy stays open. |
| W18.4–.8 | Lower caller pin/role and current system identifier in W19 and W18 tests, crossed inode and generation at both intents, scratch replacement in W16 and loss/forgery after registration. Classifier and actual pin/files. | Real replacement-mapping qualification. |
| W18.9–.11 | Recreated-path and equal-witness W16/W18 controls, including same-session stale descriptors. Producer and classifier. | Actual equal-witness recreation. |
| W18.12 | W19 lower caller test preserves the historical observation while changing the supplied current device. Classifier. | Actual signed-image revalidation remains W19d. |
| W19a, b, e | `test_W19a_W19b_W19e_registered_lower_callers_do_not_compare_historical_device` uses actual caller seams for registered identity, supplied device changes, path substitution, and legacy intent comparison. Classifier for device renumbering. | Measured inequality at L4 and real E24 entry at M. |
| W19c | `test_W19c_owner_locator_and_wrong_instance_producer_boundary` reads actual owner locator and checks mismatched instance and missing enrollment. Producer/classifier. | Enrolled same-survivor device-change witness at M/L4. |
| W19d | Allocation check only. | Successor verifier and its signed historical metadata. |
| W44a | `test_W44a_*` proves complete absence, detects unlisted/foreign/legacy residue, unreadable or unavailable generations, wrong roots, ambiguous aliases and exact B-1 exclusions. Producer plus 11i correlation classifier. | M composed rollback. |
| W44b | `test_W44b_*` derives every prospective owner obligation, preserves them across an interrupted namespace and verifies the existing model inventory-before-reader boundary. Producer and classifier. | Actual pre-reader INVENTORY append at M and durable extra-name handoff above. |
| W44c | `test_W44c_custody_view_preserves_inventory_and_unknown` drives B-1 custody view with measured inventory and unknown. Producer input only. | Manual/due rotation consumers and physical qualification. |
| W45a–d | `test_W45_W47_missing_enrollment_and_no_authority_from_observed_absence` supplies changed identity, rolled-back ledger, missing line and unknown allocation. W44a exercises actual namespace refusal. Classifier/producer. | Capture, reset and restart real entry paths. |
| W46a–b | `test_W46a_W46b_sole_uncertain_and_different_links_keep_both_names`. Actual namespace, held descriptor, no deletion. | Real sealer and sync-on-unlink. |
| W46c and W47a | `test_W46c_W47a_exact_held_alias_then_selected_hold` creates and syncs a fixture alias, checks exact held identity and the OD-5 hold. Namespace credit. | Real W46c and W47a removal paths. |
| W47b | `test_W45_W47_missing_enrollment_and_no_authority_from_observed_absence` omits IMAGE_GONE and contrasts a supplied positive proof on settled SELECTED. Classifier. | OD-5 and authorized later record producer. |
| W47c–d | `test_W47d_present_and_prospective_copy_overlap` refuses wrong generation and measures overlap with both present and prospective copies. Namespace classifier. | Physical scope and last-use guard at successor. |
| P09, P10 and RB01 | P09 uses the replacement auth and captured nonce controls. P10 exercises wired PREPARE checks. B-1 ledger/adapter suites and B-2 residue tests cover their individual producers. | Real successor proof consumers and M compound rollback. |

## Scratch mutations

Each mutant changes a single guard or comparison in a removable scratch tree. Each named fixture method passes in its unmutated control. The mutant result detects refusal loss, a changed named reason, an incorrect observation, or a guard-removal error. The model and protocol test files were copied byte-for-byte for imports and were never mutated.

| IDs, all killed | Removed or weakened guard |
|---|---|
| I01–I07 | B-1 temporary exclusion, complete root set, declared root, legacy 0, foreign 0, expected-path probes, file type. |
| I08–I10 | Every copy owner, duplicate destination, exact basename. |
| I11–I16 | OD-5, held durability proof, final inode, partial inode, final scope, exact endpoint locks. |
| I17–I21 | Prospective overlap, old-generation obligations, link-count completeness, removal generation and observed-input provenance. |
| N01–N07 | Nonce basenames, exact held caller pin, exclusive temp create, no-replace rename, file mode, link count, and same-object readback. |
| N08–N14 | Short write, file sync, parent sync, recognized partial, surviving registered row, exact endpoint, and current nonce equality. |

B-2 tested 35 distinct single-change scratch variants. Part 0 tested 10. The first B-2 scratch run omitted the source tree of a relative hostcheck symlink and produced nonce-test import errors. It was rerun with that tracked source. Development reruns fixed fixture modes and error assertions, supplied device-report wrappers, and reboot and reacquisition assertions. The inventory began as a namespace producer and gained explicit generation, alias and overlap checks before the final campaign. The preliminary scratch campaign used 31 of the eventual 35 guard mutations. The final campaign repeated those mutations on the corrected candidate and added four coverage guards. Failed setup and assertion runs supplied no mutation kills.

## Test results and null envelope

The final combined command selected only the B-2, changed-caller and B-1 modules.

```sh
nice -n 19 python -m tests tests.test_gateb_nonce tests.test_gateb_recovery \
    tests.test_gateb_b2_classifiers tests.test_migration_contract tests.test_upgrade_image \
    tests.test_gateb_adapter tests.test_gateb_ledger
```

| Run | Result |
|---|---|
| Part 0 targeted adapter, ledger and classifier modules | 69 passed in 24.048 s |
| Initial working-tree combined selection | 178 passed in 502.291 s |
| HEAD scratch comparison, migration contract and upgrade image | 86 passed in 516.402 s |
| Final lower fixture and B-1 selection | 101 passed in 23.249 s |
| Final combined selection | 187 passed in 357.143 s |

Both the scratch HEAD comparison and the working-tree caller runs used the existing PostgreSQL binaries and fixture Unix sockets. Neither comparison reported database-suite errors. The logs contained process ResourceWarnings and retry messages. These also appeared at HEAD.

The comparison covers the specified modules and their realized results. Pre-edit reading focused on the operative B-2 clauses and witness allocations. The requested end-to-end read of every bound document before editing was incomplete. Fixture tests exercise real local filesystem reads, writes, file/directory flushes, process kills and lock reacquisition. Supplied rows and proofs are scoped classifier evidence. They establish no real mounted allocation topology, host reboot, power-loss durability, cgroup or last-use invariant, Gate A proof, selected/released custody clearance, signed-image device renumbering, installed enrolled routing, independent review, or product-owner acceptance. No agent was delegated.

## Other routes

- Send the §B3.5 `custody_residue_without_attempt` wording to the D4 owner as the erratum already recorded in Producer Contracts §3. The observed 11i reason under untethered recovery-copy residue is `capture_residue_without_authorization`.
- Carry W19d, real W45, real W46c and removal/last-use to their designated successors. Keep OD-5 and B-0d holds.
- R13's own nonce publisher and copy-observation handoff use B-1 without changing it. Exposing public, verified descriptor pins and choosing the fully composed endpoint order require B-0b/D3 review.
