# UPMS Gate B round 7 implementation evidence

16 December 2026 · Codex (OpenAI) · SSDP 7.2.1 · D4 model candidate for independent review. Base `41fdd365bd20ad0e3a8980d7c0912e67917526b0`. The bound task is the round 7 table and the OD-7 comparison. The owner selected `restore_via_tool` under OD-4. The enabled registration flag is a counterfactual pending the owner's decision. The hashes below bind the candidate. The product owner retains acceptance authority.

## Possible SERIOUS CHALLENGE

**OD-7 at the D3 allocation-identity boundary.** The disposition calls OD-7 the same residual as OD-6. Both require the same location and generation alias. The populations differ. A registered object must already carry the exact nonce. For a role with a durable registration intent, an equal-location, equal-generation replacement with both nonce paths empty can receive the planned nonce under OD-7. The enabled fixture demonstrates this on a synthetic replacement. D3 0.3 rows 72 and 76 fence uncertain disposition and ambiguous allocation. An owner decision on the registered-object case alone cannot settle admission of this in-flight case. Bind explicit acceptance or exclusion of the OD-7 case before enabling continuation in an adapter. Keep any 1 in 4,294,967,296 calculation conditional on inode reuse and independent uniform 32-bit generation. This round measures neither condition. [Disposition and OD-7](UPMS_Gate_B_0_23_and_Round_6_Disposition_2026-12-16.md) · [D3 0.3 rows 72 and 76](UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md#durable-lifecycle-and-recovery) · [Alias witness](../../tests/test_gateb_protocol.py:1346)

## Findings and proposed readings for 0.24

| Finding | Model result and proposed reading |
|---|---|
| Claude M-2 | Under the default hold, `interrupted_scratch_registration_descriptor_lost` classifies an exposed scratch role that has lost the held descriptor while its bound mapping is still present. The reason belongs to neither hold-exemption catalog. A host restart makes the old scratch mapping unavailable. Once boot reconciliation and persistent custody are proved, exact owner dispositions for the three bound scratch generations give the four-explicit-edge path from this process-crash hold to `settled_protocol_state`. The attempt still excludes ordinary entry. [Model allocation check](../../src/upms/gateb_protocol.py:646) · [Focused trajectory](../../tests/test_gateb_protocol.py:1309) |
| Claude M-1 and OD-7 | `resume_interrupted_nonce_registration` defaults to false at model initialization. When enabled, require a held descriptor at the full bound filesystem, protection class and identity, inode, ext4 generation and applicable cluster system identifier. Check the current supervisor preflight for stopped source, locks and capacity at planning and application. With an allowed nonce state, append a new descriptor-scoped intent for the same role and nonce and discard earlier sync results. Do fresh temporary sync before rename where applicable, then fresh file and directory sync before marking registered. The prepared binding and registration record shape remain intact. Unexpected file bytes or unexplained temporaries hold. Once registered, the exact nonce is again required and never replayed. Boot loss of scratch still requires the existing owner disposition. [Model transition](../../src/upms/gateb_protocol.py:702) · [Preflight, syncs and alias checks](../../tests/test_gateb_protocol.py:1346) |
| Claude L-4 | After corrected release the admitted re-registration set is empty. Retained-original custody remains active. Custody alone, physical stage alone, and both together refuse authorization and planning with `fully_released_replacement_required`. Physical live remains the selected stage allocation and an attempted live substitution has its own reason. For a no-write or forward release with the original live selected and all applicable release, readiness, taint, displaced-copy and owner authorization checks satisfied, only custody and non-selected stage can be re-registered. [Model rule](../../src/upms/gateb_protocol.py:1606) · [Release and replacement regression](../../tests/test_gateb_protocol.py:1725) |
| Sol High, §B7.2 | Allow projection of an existing exact owner disposition before readiness. Model reconciliation checks the verified ledger and policy history, restore status and owner state consistency, then handles pending policy before considering the projection. For the supervisor the observation must be under the current shared lifecycle acquisition with a clean sample, and apply rechecks the acquisition and sample. The source is the already durable, scoped owner row and the projection is a single ledger append of that exact row. The second-reboot fixture has neither readiness nor the boot proof, and projects the row once. Missing lock, changed acquisition, exclusive lock at supervisor application, unclean sample, missing ledger and a pending supervisor incident all block that application or projection. The next boot step still requires the boot-owner proof. [Model order](../../src/upms/gateb_protocol.py:1290) · [Second-reboot witness](../../tests/test_gateb_protocol.py:1400) |

## Coverage and method

The full sweeps hold by default under both restore rules. Each uses a first enrollment, one pre-barrier rescission, one non-rescinded attempt, no-write, forward and corrected selection, and all 24 role retirement and image placement orders. The full schedule includes one host restart from every principal state. The canonical retirement order also gets the record, allocation, nonce, descriptor, policy, request and restore perturbations and one advancing command suffix. Under each restore rule the comparison reruns the same perturbation and suffix method on the principal post-intent registration windows for both flag settings. The enabled rows are the affected-window comparison. The focused tests add the after-release nonce interruption cases, missing preflight at planning and application, sync receipt loss, and exact projection across a second reboot.

The exit search uses at most ten explicit command or environment edges and up to 64 automatic effects per segment, at most 714 effects overall. It can use one additional restart and the exact awaited Gate C move. A target is a witnessed command-ready state, an explicitly justified owner boundary, or a terminal reason with a compatible cause and surviving facts. `PROCEED` is supervised command eligibility. Ordinary admission is a separate observation. Target counts are witness visits, including reuse of a cached witness. Hold exemption counts are endpoint visits. A recoverable hold requires a bounded witness unless the observed reason is a cataloged evidence loss and the actual injected cause is compatible. Clean direct terminal outcomes are counted before commands and are reported separately from targets reached by commands.

Materiality was whether a trajectory could change authority to register an allocation, write, dispose of a copy, or release a fence. The round examined the cited D3/D4 lineage and owner records, finite model transitions and evidence oracles, fixture-controlled process loss and reboot, and source of the public upgrade guard. The model has synthetic observations and attestation producers. Actual ext4 generation distribution and inode reuse, real ioctl/topology and remount, LUKS/loop devices, directory and ledger sync under host or power loss, enforcement of policy for the whole key lifetime, key remanence, real owner/signer kit, capacity and displaced-copy proof, live Gate B adapters, and the Gate C exchange, credentials and terminal mirror were outside the round. No host or tool module, real device action, or public upgrade integration test ran. The source path still reaches the read-only pre-write refusal, `recovery_profile_unavailable`, for pending upgrades. [Public upgrade guard](../../src/upms/upgrade.py:414)

Retained records are the model decisions, typed proof scopes, content-free identity and custody state, reason counts, and replayable principal and incident table. This round produced executable gate evidence and reviewed prior evidence for applicability. It examined no scientific result or real payload. No consequential judgment relied on accepted D1/D2 authority, so no D1/D2 tension search was performed. No agents were launched.

## Catalogs and realized outcomes

The model's test oracle catalogs **five terminal reasons** in `TERMINAL_HOLDS` and **38 evidence-loss reasons** in `EVIDENCE_LOSS_HOLDS`, counting the three additions in its update. `terminal_cause` and `_HOLD_CAUSES` bind their respective cause requirements. The prior shorthand count of 35 excludes the three additions. The new scratch descriptor-loss reason is recoverable and does not change either catalog count. The generated table records principal predecessors, incident paths, endpoint commands and realized hold exemptions. [Terminal catalog](../../tests/test_gateb_protocol.py:506) · [Evidence-loss catalog](../../tests/test_gateb_protocol.py:516) · [Catalog additions](../../tests/test_gateb_protocol.py:608) · [Reachable states](UPMS_Gate_B_Protocol_Model_Reachable_States_Round_7_2026-12-16.md)

Tool denotes `restore_via_tool`. Windows are the same 72 principal post-intent states per restore rule. Window totals overlap the full hold sweep. A zero indicates a reason with zero visits in the named sweep.

### Sweep sizes

| Measure | Tool · hold · full | Untracked · hold · full | Tool · hold · window | Tool · resume · window | Untracked · hold · window | Untracked · resume · window |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| principal states | 11,791 | 11,791 | — | — | — | — |
| post-intent principal windows | — | — | 72 | 72 | 72 | 72 |
| role orders with image placement | 24 | 24 | — | — | — | — |
| principal restart placements | 11,791 | 11,791 | 72 | 72 | 72 | 72 |
| other process crash placements | 58 | 58 | 36 | 36 | 36 | 36 |
| process crashes losing sync knowledge | 36 | 36 | 36 | 36 | 36 | 36 |
| incident traces | 153,135 | 147,965 | 4,818 | 5,004 | 4,530 | 4,728 |
| first-command suffix traces | 10,219 | 10,401 | 30 | 216 | 30 | 228 |
| incident recovery visits | 394,829 | 391,901 | 8,586 | 19,734 | 8,298 | 20,508 |
| endpoints with bounded exit | 33,944 | 34,200 | 294 | 564 | 294 | 582 |
| longest exit in explicit/environment edges | 6 | 6 | 4 | 4 | 4 | 4 |
| command probes | 2,761,542 | 2,848,334 | 49,812 | 53,688 | 52,092 | 56,196 |
| command attestation omissions | 25,030 | 25,458 | 96 | 720 | 96 | 762 |
| continuation attestation omissions | 4,980 | 4,980 | 1,500 | 1,620 | 1,500 | 1,620 |
| Elapsed (s) | 308.275 | 330.389 | 5.435 | 7.937 | 4.934 | 8.379 |

### Terminal hold exemptions by reason

| Reason | Tool · hold · full | Untracked · hold · full | Tool · hold · window | Tool · resume · window | Untracked · hold · window | Untracked · resume · window |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| enrollment_terminal | 2,200 | 2,320 | 0 | 0 | 0 | 0 |
| interrupted_registration_descriptor_lost | 396 | 440 | 396 | 0 | 440 | 0 |
| owner_restore_pending_provenance | 5,352 | 0 | 288 | 288 | 0 | 0 |
| restore_history_missing | 2,676 | 0 | 144 | 144 | 0 | 0 |
| started_recovery_path_unproved | 0 | 0 | 0 | 0 | 0 | 0 |
| Total endpoint visits | 10,624 | 2,760 | 828 | 432 | 440 | 0 |

### Evidence loss hold exemptions by reason

| Reason | Tool · hold · full | Untracked · hold · full | Tool · hold · window | Tool · resume · window | Untracked · hold · window | Untracked · resume · window |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| J_missing_after_A | 4 | 4 | 0 | 0 | 0 | 0 |
| close_intent_field_missing | 5,592 | 5,592 | 0 | 0 | 0 | 0 |
| close_readiness_unverified | 0 | 0 | 0 | 0 | 0 | 0 |
| de_enrollment_release_unverified | 40 | 80 | 0 | 0 | 0 | 0 |
| directory_continuity_unproved | 7,156 | 7,160 | 324 | 324 | 324 | 324 |
| generation_disposition_missing | 6,657 | 6,657 | 216 | 216 | 216 | 216 |
| generation_filesystem_missing | 6,657 | 6,657 | 216 | 216 | 216 | 216 |
| generation_history_missing | 17,283 | 17,283 | 648 | 648 | 648 | 648 |
| host_generation_not_ready | 864 | 1,152 | 0 | 0 | 0 | 0 |
| ledger_missing_or_chain_broken | 41,306 | 41,306 | 900 | 900 | 900 | 900 |
| nonce_present_without_registration_intent | 0 | 0 | 0 | 0 | 0 | 0 |
| owner_enrollment_line_missing | 1,321 | 1,321 | 72 | 72 | 72 | 72 |
| persistent_allocation_not_ready | 3,969 | 3,969 | 216 | 216 | 216 | 216 |
| phase_authority_missing_or_stale | 282 | 282 | 0 | 0 | 0 | 0 |
| phase_fence_missing_or_stale | 220 | 318 | 0 | 0 | 0 | 0 |
| phase_journal_missing_or_stale | 124 | 124 | 0 | 0 | 0 | 0 |
| policy_continuity_record_missing | 2,646 | 2,646 | 144 | 144 | 144 | 144 |
| policy_history_missing | 1,323 | 1,323 | 72 | 72 | 72 | 72 |
| prepared_authority_missing_after_stage_fence | 2 | 2 | 0 | 0 | 0 | 0 |
| registered_nonce_missing_or_unverified | 7,440 | 8,570 | 288 | 288 | 388 | 388 |
| release_fence_lost_before_settlement | 96 | 96 | 0 | 0 | 0 | 0 |
| rescinded_preparation_continuity_unproved | 0 | 0 | 0 | 0 | 0 | 0 |
| rescission_cleanup_unverified | 0 | 0 | 0 | 0 | 0 | 0 |
| retained_original_intent_missing | 192 | 386 | 0 | 0 | 0 | 0 |
| retirement_completion_missing | 2,724 | 2,724 | 0 | 0 | 0 | 0 |
| retirement_request_binding_mismatch | 432 | 432 | 0 | 0 | 0 | 0 |
| retirement_request_missing_after_close_intent | 0 | 0 | 0 | 0 | 0 | 0 |
| selected_live_allocation_unproved | 480 | 480 | 0 | 0 | 0 | 0 |
| settled_phase_authority_missing_or_stale | 566 | 614 | 0 | 0 | 0 | 0 |
| settled_phase_projection_missing_or_stale | 422 | 836 | 0 | 0 | 0 | 0 |
| settled_prepared_projection_missing_or_stale | 276 | 280 | 216 | 216 | 216 | 230 |
| stage_fence_missing_or_stale | 546 | 546 | 0 | 0 | 0 | 0 |
| successor_lineage_or_readiness_unverified | 0 | 0 | 0 | 0 | 0 | 0 |
| taint_manifest_field_missing | 0 | 0 | 0 | 0 | 0 | 0 |
| unacknowledged_request_missing | 216 | 216 | 0 | 0 | 0 | 0 |
| unexpected_nonce_file | 0 | 0 | 0 | 6 | 0 | 6 |
| unexpected_nonce_temporary | 0 | 0 | 0 | 0 | 0 | 0 |
| unpublished_mapping_unverified | 0 | 0 | 0 | 0 | 0 | 0 |
| Total endpoint visits | 108,836 | 111,056 | 3,312 | 3,318 | 3,412 | 3,432 |

### Exit targets by reason

| Reason | Tool · hold · full | Untracked · hold · full | Tool · hold · window | Tool · resume · window | Untracked · hold · window | Untracked · resume · window |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| awaiting_explicit_first_enrollment | 35 | 35 | 0 | 0 | 0 | 0 |
| awaiting_explicit_owner_close | 2,352 | 2,352 | 0 | 0 | 0 | 0 |
| awaiting_explicit_successor_adoption | 11,292 | 11,292 | 0 | 0 | 0 | 0 |
| enrollment_terminal | 2,600 | 2,720 | 0 | 0 | 0 | 0 |
| interrupted_registration_descriptor_lost | 438 | 482 | 438 | 0 | 482 | 0 |
| owner_restore_pending_provenance | 5,352 | 0 | 288 | 288 | 0 | 0 |
| restore_history_missing | 2,676 | 0 | 144 | 144 | 0 | 0 |
| settled_protocol_state | 31,199 | 31,673 | 636 | 1,254 | 636 | 1,296 |
| started_recovery_path_unproved | 146 | 146 | 0 | 0 | 0 | 0 |

### Terminal outcomes from fault-free interruptions

Each cell gives direct outcomes / exit-target visits. A zero in a window run describes that scope. The full sweeps also contain terminal enrollment and the terminal entered after resolving the settled-start restart window.

| Fault-free interruption and terminal reason | Tool · hold · full | Untracked · hold · full | Tool · hold · window | Tool · resume · window | Untracked · hold · window | Untracked · resume · window |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `host_restart_every_principal_state` · `enrollment_terminal` | 480 / 720 | 480 / 720 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| `host_restart_every_principal_state` · `interrupted_registration_descriptor_lost` | 36 / 36 | 36 / 36 | 36 / 36 | 0 / 0 | 36 / 36 | 0 / 0 |
| `host_restart_every_principal_state` · `started_recovery_path_unproved` | 0 / 14 | 0 / 14 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| `process_crash_local_sync_lost` · `interrupted_registration_descriptor_lost` | 18 / 18 | 18 / 18 | 18 / 18 | 0 / 0 | 18 / 18 | 0 / 0 |
| `process_crash_registration_prefix` · `interrupted_registration_descriptor_lost` | 18 / 18 | 18 / 18 | 18 / 18 | 0 / 0 | 18 / 18 | 0 / 0 |

## Counterfactuals and lineage

The deterministic fixtures compare four setting combinations, the two restore rules crossed with the default hold and the opt-in resume flag. The full schedule uses hold for both restore rules. The matched window comparison uses all four settings. OD-4 fixed the tool-recorded restore rule, and the task fixed hold as the default before execution. The enablement comparison supplies the OD-7 decision without changing the default. The recorded-restore rule fences a matching container restoration. The untracked comparison allows ordinary entry after a matching post-release restore.

The discriminators hold a replacement with an absent or unequal generation, different system identifier or protection identity, wrong nonce bytes, or an unknown nonce temporary. They also require fresh stopped-source, lock and capacity proof on reacquisition and validate the exact file and directory sync sequence after receipts are discarded. The equal-tuple alias with an empty nonce remains a positive OD-7 counterexample. The projection witness exercises the narrow readiness exception and checks that it mutates only the supervisor ledger. Corrected release covers custody, physical stage and their joint replacement.

This run exercises 59 mutation probes on 57 distinct altered sources. Fifty probes are inherited and nine are from round 7. The new inode-generation and clean-policy probes exercise two already altered sources in different scenarios. Round 7 mutations remove the scratch-specific classification, enable continuation by default, bypass preflight at planning or use, preserve stale sync receipts, ignore inode generation, gate owner disposition projection on readiness, skip its clean-policy check, or omit the retained-original restriction on replacement. The detector requires each alteration to break its assigned assertion. The focused and full runs reuse deterministic fixtures and overlap in the mutations exercised. The run used no held-out observations.

## Candidate and authority bindings

| File | SHA-256 |
|---|---|
| [gateb_protocol.py](../../src/upms/gateb_protocol.py) | `50397df76af0c8795a283d64fa4ad6ad4ae41012e41c5cd1edae2d0432e6f8e8` |
| [test_gateb_protocol.py](../../tests/test_gateb_protocol.py) | `052d4a9b26212060017896125fac58e40c6f8a1d626966b50bd5bd908ec00d64` |
| [upgrade.py](../../src/upms/upgrade.py) | `5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250` |
| [gateb_host.py](../../src/upms/gateb_host.py) | `7af3b3fa1d48143311598364de6371b0bfece8f7025dc42497b6489a102c7e92` |
| [test_gateb_host.py](../../tests/test_gateb_host.py) | `a536a93d7bca33d2edcf2310ad29164312b1bba817a26784052feac71d796151` |
| [upms-luks.sh](../../ops-draft/upms-luks.sh) | `0626b3b0dbe726fedeeb2580f828502adede0de09daa92f043622aa28eb4d43d` |
| [UPMS_Gate_B_Protocol_Model_Reachable_States_Round_7_2026-12-16.md](UPMS_Gate_B_Protocol_Model_Reachable_States_Round_7_2026-12-16.md) | `448970d5c94798cba37e8e6b3d5e7cbcc5949843ae268e78253d506edcc50e60` |
| [UPMS_Gate_B_0_23_and_Round_6_Disposition_2026-12-16.md](UPMS_Gate_B_0_23_and_Round_6_Disposition_2026-12-16.md) | `063584a4f2ac412e42bfc22c3bb796033a9508ef7e6e4d006197487cf3c1c916` |
| [UPMS_Gate_B_Round_6_Claude_Review_2026-12-16.md](UPMS_Gate_B_Round_6_Claude_Review_2026-12-16.md) | `d526f493338a7dbe7fb24fbe52e8e49bae337bd7699d1e8fdc0073af3af76590` |
| [UPMS_Migration_Contract_0_23_Gate_B_Sol_Review_2026-12-16.md](UPMS_Migration_Contract_0_23_Gate_B_Sol_Review_2026-12-16.md) | `474502eb91f5e0a7780c627c1470f151e94c17e202053ebca4192df12ec9319e` |
| [UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_23_Gate_B_Allocations.md](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_23_Gate_B_Allocations.md) | `a0da7bd8d9386636b83be3f08ccd7d404640c5873a2dc429a82dba499e9ac11a` |
| [UPMS_Owner_Decisions_Gate_B_2026-12-16.md](UPMS_Owner_Decisions_Gate_B_2026-12-16.md) | `f1e53d15027366d957a38f2d71877eb85c93348d61766c42884efaf64fb70211` |
| [UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md](UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md) | `474e869aa5eb8b6a03a7eb52fd651d3ee458462bf4e07a2f0514322af0f96209` |
| [UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md](UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md) | `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661` |

## Runs

The invocations ran serially in `R/.dev/wt16m` with `R/.dev/env/bin/python`, `PYTHONPATH=src:.` and `nice -n 19`. Both full invocations used `timeout 900s` and a disposable destination in `UPMS_GATEB_PROTOCOL_TABLE`. Only the successful table was published.

```bash
PYTHONPATH=src:. nice -n 19 "$R/.dev/env/bin/python" -m tests tests.test_gateb_protocol \
    -k post_intent -k resumed_nonce -k project_owner_disposition -k post_release_nonce \
    -k release_attestation -k counterfactuals
UPMS_GATEB_PROTOCOL_TABLE="$round7_table" PYTHONPATH=src:. timeout 900s nice -n 19 \
    "$R/.dev/env/bin/python" -m tests tests.test_gateb_protocol -f
```

The logs are under `R/.dev/wip/i16c/r29/`. They begin with HEAD, dirty-path count and the source digests.

| Log | Result | SHA-256 |
|---|---|---|
| `protocol-focused.log` | 6 tests passed in 3.423 s. The final focused alias assertion was added for the full runs. | `37d0885f972fd0eb9480f515b286392cfecaabf7afd32ba38e304bd0ae0ce327` |
| `protocol-first-full.log` | 27 tests in 323.618 s, one assertion failure. The tool-recorded restore sweep finished with no unexplained exits. The test expected 18 direct persistent-role terminal outcomes for host restart in the matched windows. The schedule produced 36, since restart covers both 18-placement process-crash subsets. The assertion was corrected and the model source stayed the same. | `20c5d7df539d23884f7fda7080614de43bd1b2f283b515e5be258880a448a879` |
| `protocol-full.log` | 27 tests passed in 670.035 s, exit 0. Both full default-hold sweeps and all four matched window sweeps passed with zero unexplained exits. The table's two principal state ranges and predecessor order, matched window IDs, and both final source digests were checked. | `c617c07c8fd66a4892c94fa1d57ea65e2b6a12c7dbca5822679325c324471a09` |

The candidate model source was held fixed across all three invocations. The harness had three revisions, with the final count correction made after observing the first full run. Selection used exact state and reason assertions on the same deterministic schedule. The earlier round 6 artifacts supply lineage and comparison, and their runs are outside the round 7 counts.

Claude owns proposal 0.24, Git integration and independent cross-family review. The owner retains OD-7, OD-6, OD-5, OD-2 and OD-3. Live Gate B adapter and host qualification, the enrolled-teardown proof producer, and Gate C binding and publication remain open.
