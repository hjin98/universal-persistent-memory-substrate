# UPMS Gate B round 8 implementation evidence

17 December 2026 · Codex (OpenAI) · SSDP 7.2.1 · D4 model candidate for independent review. Base `d43f5fb34743471b1734d0bbb4b8be5f79855789`. The round 8 disposition fixes the requested model behavior. OD-4 selects `restore_via_tool`. The product owner retains acceptance authority, and Claude integrates the package and arranges cross-family review. [Round 8 disposition](UPMS_Gate_B_0_24_and_Round_7_Disposition_2026-12-17.md) · [Owner decisions](UPMS_Owner_Decisions_Gate_B_2026-12-16.md)

## Possible SERIOUS CHALLENGE

**D3 allocation identity if OD-7 is enabled.** The round 8 default closes the Sol state 12 / I60 finding. With OD-7 enabled, an equal-location, equal-generation replacement with empty nonce paths can receive the captured nonce and subsequently pass the model's no-write selection predicate when the fixture supplies proof. The discriminator demonstrates this before intent. The post-intent fixture also demonstrates the empty-path case. OD-6 covers a previously registered replacement that already carries exact nonce bytes. The D3 0.3 requirements for established original admissibility and refusal on ambiguous allocation still apply. Before enabling OD-7 in an adapter, obtain an explicit owner decision with D3 assent on the pre-intent and post-intent cases. The model uses the requested counterfactual switch, with hold as the default. The scope includes no independently qualified real-host witness for either alias. A reciprocal 32-bit estimate is conditional on inode reuse and an independent uniform inode generation, neither measured here. [D3 0.3, durable lifecycle and recovery](UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md#durable-lifecycle-and-recovery) · [0.15 M3–M4/M7](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md#m3-capture-one-cut-and-bind-the-first-write) · [State 12 fixture](../../tests/test_gateb_protocol.py:1353) · [Post-intent alias fixture](../../tests/test_gateb_protocol.py:1436)

## Findings and proposed readings for 0.25

| Finding | Executable result and proposed reading |
|---|---|
| Sol SC and Claude M-1, §§B0.2, B1.4 and OD-7 | An unregistered persistent role uses the session captured in its prepared binding until its first nonce intent. Each intent binds the current session, and each nonce effect requires that held descriptor through the `registered` append. By default any intervening session loss holds, including before intent, during the preparation projections, or after the released replacement's binding. At exact `L` or `L+J` the positive `proved_no_write_and_original_admissible` attestation can authorize rescission. The model checks the surviving location, nonce state and prefix before that command. An exact rescission has its own recoverable hold when descriptor loss blocks automatic progress. The OD-7 counterfactual compares the observed full location and generation against the captured binding. It writes an initial intent if none exists and a renewed one after an earlier intent. State 12 / round 7 I60 keeps the role, filesystem, protection class and identity, inode, generation and system identifier fixed while replacing the object and losing the session with both nonce paths empty. Hold has no continuation there. Resume records the current descriptor, completes fresh nonce effects and reaches no-write selection with supplied proof. [Binding predicate](../../src/upms/gateb_protocol.py:646) · [Rescission prefix](../../src/upms/gateb_protocol.py:1507) · [Discriminator](../../tests/test_gateb_protocol.py:1353) |
| Claude M-2, §B1.4 | The model requires a current stopped-source, lock and capacity preflight at planning and application for both intent operations in every phase. This includes first intent in the continuous session, the first intent in a new session authorized by OD-7 and registration after release. Pre-intent empty paths lead to temporary write, temporary sync, rename, file sync and directory sync. A renewed intent clears old receipts. Exact visible nonce bytes still need new file and directory sync before `registered`. [Use-time check](../../src/upms/gateb_protocol.py:454) · [Intent and nonce effects](../../src/upms/gateb_protocol.py:712) · [Release fixture](../../tests/test_gateb_protocol.py:1881) |
| Claude L-1, OD-7 | The flag applies only to persistent roles. A still-mapped scratch role after loss of the descriptor that issued its intent keeps the recoverable `interrupted_scratch_registration_descriptor_lost` hold under both settings. The fixture witnesses restart and three exact dispositions. Before scratch intent, the existing route may take a fresh preflight with empty nonce paths on the still-mapped generation. Restart discards that generation and uses exact owner disposition. [Binding predicate](../../src/upms/gateb_protocol.py:646) · [Scratch fixtures](../../tests/test_gateb_protocol.py:1323) |
| Claude L-2 and Sol §B7.2 | A verified matching active enrollment line now precedes the exact owner-disposition ledger projection. The exception is independent of restart history. On the supervisor path the current shared lifecycle acquisition and clean policy sample are required. Verified ledger and policy state and pending policy processing come first. The single exact append may precede boot proof, readiness, persistent allocation and phase-fence checks. Its durability supplies neither readiness nor allocation or phase authority. Missing or mismatched enrollment blocks projection, and the second-reboot fixture still needs boot-owner proof after projection. [Model order](../../src/upms/gateb_protocol.py:1294) · [Projection fixture](../../tests/test_gateb_protocol.py:1490) |
| Claude L-4, §B1.4 | A different or absent held object within the same descriptor session holds before and after intent under both flags. The enabled branch requires a new session and exact captured location. [Binding predicate](../../src/upms/gateb_protocol.py:646) · [Object-change fixture](../../tests/test_gateb_protocol.py:1323) |
| Counts and Claude L-3, §B9.3 | Link to the catalogs and realized tables below. Report direct terminal outcomes separately from terminal exit-target visits. The recoverable pre-barrier rescission and scratch holds belong to neither exemption catalog. |
| Sol OD-6 and §B7.5, text for Claude | Repeat the complete OD-6 alias conditions in the decision itself. A same-boot teardown with durable mount intent and an uninspectable root needs the permit route. This round changes no host or provisioning-tool behavior. The owner tool is revision 7. |

## Coverage and method

Both restore rules were exercised in a full default-hold schedule with first enrollment, exact pre-barrier rescission, a subsequent attempt, no-write, forward and corrected selection and all 24 role-retirement and image-placement orders. The schedule places a host restart at every principal state. The canonical order additionally receives the established record, allocation, nonce, descriptor, policy, request and restore perturbations and one advancing command suffix. The matched comparison under both flags covers 92 principal windows per restore rule. It spans both attempts' preparation projections, all first intents and all post-intent nonce effects. Focused tests exercise re-registration after release, for custody and stage, and separate same-session observation, actual session loss and sync-receipt perturbations.

An exit witness uses up to ten explicit command or environment edges with up to 64 automatic effects per segment and at most 714 effects overall. The search can use one additional restart and the awaited Gate C slot move. Its targets are witnessed command-ready states, explicit owner boundaries and terminal reasons with compatible causes and surviving facts. The test checks ordinary admission separately. Endpoint and witness counts are visits, including repeated visits to the same state or reuse of a cached witness. Evidence-loss exemptions require both the absence of a bounded witness and an actually injected compatible loss. The four matched-window columns overlap the two full default-hold sweeps. [Exit search](../../tests/test_gateb_protocol.py:696) · [Generated table](UPMS_Gate_B_Protocol_Model_Reachable_States_Round_8_2026-12-17.md)

At an exact early prefix the incident schedule can reach rescission after an equal-tuple replacement because the fixture supplies positive no-write and original-admissibility proof for that observation. In a deployed adapter the held prefix still needs that independently established proof. An unchanged location and empty nonce paths are insufficient to produce it. [Pre-barrier fixture](../../tests/test_gateb_protocol.py:1288) · [0.15 original admissibility](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md#m4-and-m7-publication-state-interruption-and-recovery)

## Results

**Five terminal reasons and 38 evidence-loss reasons.** The terminal cause predicate verifies compatible incidents and surviving facts. The evidence-loss catalog includes its three explicit additions. Each reason has a compatible cause in `_HOLD_CAUSES`. A zero indicates no visit in that sweep. [Terminal catalog](../../tests/test_gateb_protocol.py:518) · [Evidence-loss catalog](../../tests/test_gateb_protocol.py:528) · [Additions](../../tests/test_gateb_protocol.py:620) · [Terminal causes](../../tests/test_gateb_protocol.py:655) · [Evidence-loss causes](../../tests/test_gateb_protocol.py:579)

State 12 / `inode_reuse:live` corresponds to Tool · hold · full `I47`, Tool · hold · window `I25`, Tool · resume · window `I34`, Untracked · hold · full `I45`, Untracked · hold · window `I23`, Untracked · resume · window `I32`. IDs are section-local. [Reachable states](UPMS_Gate_B_Protocol_Model_Reachable_States_Round_8_2026-12-17.md)

### Sweep sizes

| Measure | Tool · hold · full | Untracked · hold · full | Tool · hold · window | Tool · resume · window | Untracked · hold · window | Untracked · resume · window |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| principal states | 11,791 | 11,791 | — | — | — | — |
| principal registration windows | — | — | 92 | 92 | 92 | 92 |
| role orders with image placement | 24 | 24 | — | — | — | — |
| principal restart placements | 11,791 | 11,791 | 92 | 92 | 92 | 92 |
| other process crash placements | 58 | 58 | 56 | 56 | 56 | 56 |
| process crashes losing sync knowledge | 36 | 36 | 36 | 36 | 36 | 36 |
| incident traces | 153,077 | 147,907 | 6,044 | 6,240 | 5,688 | 5,896 |
| first-command suffix traces | 10,161 | 10,343 | 128 | 324 | 132 | 340 |
| incident recovery visits | 390,893 | 387,419 | 11,610 | 24,522 | 11,260 | 25,780 |
| endpoints with bounded exit | 33,822 | 34,078 | 512 | 872 | 518 | 896 |
| longest exit in explicit/environment edges | 6 | 6 | 5 | 4 | 5 | 4 |
| command probes | 2,761,162 | 2,848,030 | 71,912 | 75,256 | 75,408 | 78,904 |
| command attestation omissions | 24,772 | 25,192 | 366 | 1,080 | 372 | 1,136 |
| continuation attestation omissions | 4,980 | 4,980 | 1,640 | 1,660 | 1,640 | 1,660 |
| Elapsed (s) | 311.413 | 335.078 | 6.642 | 11.280 | 7.530 | 11.246 |


### Terminal hold exemptions

| Reason | Tool · hold · full | Untracked · hold · full | Tool · hold · window | Tool · resume · window | Untracked · hold · window | Untracked · resume · window |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| enrollment_terminal | 2,200 | 2,320 | 0 | 0 | 0 | 0 |
| interrupted_registration_descriptor_lost | 500 | 550 | 500 | 0 | 550 | 0 |
| owner_restore_pending_provenance | 5,352 | 0 | 360 | 360 | 0 | 0 |
| restore_history_missing | 2,676 | 0 | 180 | 180 | 0 | 0 |
| started_recovery_path_unproved | 0 | 0 | 0 | 0 | 0 | 0 |
| Total endpoint visits | 10,728 | 2,870 | 1,040 | 540 | 550 | 0 |


### Evidence-loss hold exemptions

| Reason | Tool · hold · full | Untracked · hold · full | Tool · hold · window | Tool · resume · window | Untracked · hold · window | Untracked · resume · window |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| J_missing_after_A | 4 | 4 | 4 | 4 | 4 | 4 |
| close_intent_field_missing | 5,592 | 5,592 | 0 | 0 | 0 | 0 |
| close_readiness_unverified | 0 | 0 | 0 | 0 | 0 | 0 |
| de_enrollment_release_unverified | 40 | 80 | 0 | 0 | 0 | 0 |
| directory_continuity_unproved | 7,156 | 7,160 | 372 | 372 | 372 | 372 |
| generation_disposition_missing | 6,657 | 6,657 | 276 | 276 | 276 | 276 |
| generation_filesystem_missing | 6,657 | 6,657 | 276 | 276 | 276 | 276 |
| generation_history_missing | 17,283 | 17,283 | 828 | 828 | 828 | 828 |
| host_generation_not_ready | 864 | 1,152 | 0 | 0 | 0 | 0 |
| ledger_missing_or_chain_broken | 41,306 | 41,306 | 1,082 | 1,082 | 1,082 | 1,082 |
| nonce_present_without_registration_intent | 0 | 0 | 0 | 0 | 0 | 0 |
| owner_enrollment_line_missing | 1,321 | 1,321 | 92 | 92 | 92 | 92 |
| persistent_allocation_not_ready | 3,969 | 3,969 | 276 | 276 | 276 | 276 |
| phase_authority_missing_or_stale | 282 | 282 | 0 | 0 | 0 | 0 |
| phase_fence_missing_or_stale | 220 | 318 | 0 | 0 | 0 | 0 |
| phase_journal_missing_or_stale | 124 | 124 | 0 | 0 | 0 | 0 |
| policy_continuity_record_missing | 2,646 | 2,646 | 184 | 184 | 184 | 184 |
| policy_history_missing | 1,323 | 1,323 | 92 | 92 | 92 | 92 |
| prepared_authority_missing_after_stage_fence | 2 | 2 | 2 | 2 | 2 | 2 |
| registered_nonce_missing_or_unverified | 7,440 | 8,570 | 336 | 336 | 456 | 456 |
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
| settled_prepared_projection_missing_or_stale | 276 | 276 | 252 | 252 | 252 | 270 |
| stage_fence_missing_or_stale | 546 | 546 | 0 | 0 | 0 | 0 |
| successor_lineage_or_readiness_unverified | 0 | 0 | 0 | 0 | 0 | 0 |
| taint_manifest_field_missing | 0 | 0 | 0 | 0 | 0 | 0 |
| unacknowledged_request_missing | 216 | 216 | 0 | 0 | 0 | 0 |
| unexpected_nonce_file | 0 | 0 | 0 | 6 | 0 | 6 |
| unexpected_nonce_temporary | 0 | 0 | 0 | 0 | 0 | 0 |
| unpublished_mapping_unverified | 0 | 0 | 0 | 0 | 0 | 0 |
| Total endpoint visits | 108,836 | 111,052 | 4,072 | 4,078 | 4,192 | 4,216 |


### Exit targets

| Reason | Tool · hold · full | Untracked · hold · full | Tool · hold · window | Tool · resume · window | Untracked · hold · window | Untracked · resume · window |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| awaiting_explicit_first_enrollment | 35 | 35 | 0 | 0 | 0 | 0 |
| awaiting_explicit_owner_close | 2,352 | 2,352 | 0 | 0 | 0 | 0 |
| awaiting_explicit_successor_adoption | 11,292 | 11,292 | 0 | 0 | 0 | 0 |
| enrollment_terminal | 2,600 | 2,720 | 0 | 0 | 0 | 0 |
| interrupted_registration_descriptor_lost | 552 | 602 | 552 | 0 | 602 | 0 |
| owner_restore_pending_provenance | 5,352 | 0 | 360 | 360 | 0 | 0 |
| restore_history_missing | 2,676 | 0 | 180 | 180 | 0 | 0 |
| settled_protocol_state | 31,027 | 31,499 | 880 | 1,622 | 894 | 1,680 |
| started_recovery_path_unproved | 146 | 146 | 0 | 0 | 0 | 0 |


Each terminal-outcome cell reports direct outcomes / exit-target visits. Direct outcomes follow automatic reconciliation before explicit command probes. The default persistent total rises from round 7’s 72 to 92 per restore rule. Six pre-intent persistent positions and four non-rescindable preparation positions each contribute one host restart and one process crash. The enabled window runs have zero terminal outcomes from these fault-free interruptions.

### Terminal outcomes from fault-free interruptions

| Interruption and terminal reason | Tool · hold · full | Untracked · hold · full | Tool · hold · window | Tool · resume · window | Untracked · hold · window | Untracked · resume · window |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `host_restart_every_principal_state` · `enrollment_terminal` | 480 / 720 | 480 / 720 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| `host_restart_every_principal_state` · `interrupted_registration_descriptor_lost` | 46 / 46 | 46 / 46 | 46 / 46 | 0 / 0 | 46 / 46 | 0 / 0 |
| `host_restart_every_principal_state` · `started_recovery_path_unproved` | 0 / 14 | 0 / 14 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| `process_crash_local_sync_lost` · `interrupted_registration_descriptor_lost` | 18 / 18 | 18 / 18 | 18 / 18 | 0 / 0 | 18 / 18 | 0 / 0 |
| `process_crash_registration_prefix` · `interrupted_registration_descriptor_lost` | 28 / 28 | 28 / 28 | 28 / 28 | 0 / 0 | 28 / 28 | 0 / 0 |


## Counterfactuals and lineage

The four settings cross tracked and untracked restore with the default hold and opt-in resume rules. The round 8 brief fixed the default and the state 12 discriminator before execution. OD-4 fixed the documented restore setting. The untracked comparison still admits a matching post-release restore. In the owner-selected setting the restore record fences even a matching container, and a missing event body under a surviving serial also holds. Mutations are deliberate source-level counterfactuals executed in memory. Each successful detector names the altered source hash and failed assertion in the run log. No observations were held out or selected by performance.

The final module caught 64 probes against 62 distinct altered sources. The new discriminators cover pre-intent default reacquisition, an exposed scratch role under OD-7, same-session object change, preflight application for a first intent, and enrollment before projection. Earlier probes were retained or remapped to the current predicate, including exact rescission, registered nonce verification, re-registration planning preflight, and renewed-intent preflight and sync receipt loss. This round executed two successive model and harness snapshots. The initial focused run detected two ineffective mutation probes. The final snapshot corrected both probes and also preserved the same-session object check during rescission. The setting fixtures overlap between runs. The logs record 125 detected probe executions on 121 distinct altered source hashes across those two source snapshots. The initial two undetected probes are additional executions. The frozen round 7 evidence records 59 probes against 57 altered sources. Those are predecessor results, and some of the probes carry forward into round 8. [Round 7 lineage](UPMS_Gate_B_Round_7_Evidence_2026-12-16.md#counterfactuals-and-lineage)

## Material findings and null envelope

The materiality criterion was whether a trajectory changed authority to register an allocation, write, dispose of a copy or release the fence. The executed evidence covers the D4 finite model and its independent assertions over the stated schedules, scripted observations of process and boot events, deliberate faults, current typed proofs, and recorded hold and exit reasons. Retained outputs are content-free model identity, command and reason records, counts, and predecessor and incident paths. The proof producers and host observations are synthetic. The model cannot qualify real ext4 generation distribution and inode reuse, ioctl and remount topology, real LUKS and loop devices, restart and power-loss durability, key-lifetime continuity or remanence, capacity or displaced-copy measurement, the live owner and signer kit, live Gate B adapters or permit production and exclusion, or Gate C exchange prebinding, credentials and terminal accounting. Neither host module nor tool ran. The unchanged public entry guard was source-inspected and still refuses pending upgrades as `recovery_profile_unavailable` during its read-only check. No public upgrade integration test ran. No agents or external systems were used. No consequential judgment relied on accepted D1/D2 authority, so the D1/D2 tension search did not apply. [Public upgrade guard](../../src/upms/upgrade.py:410)

## Run and bindings

- Initial focused run of eight tests, 3.752 s, two failed mutation probes (`resume_enabled_by_default` and `resume_skips_preflight`). All seven focused trajectory tests passed. Both probe cases were corrected and rerun as part of the full module. [Focused log](R/.dev/wip/i16c/r30/round8-focused-initial.log)
- Full protocol module, 28 tests, 688.147 s, `OK`. [Full log](R/.dev/wip/i16c/r30/round8-protocol.log)

```bash
R=R
PYTHONPATH=src:. nice -n 19 "$R/.dev/env/bin/python" -m tests tests.test_gateb_protocol \
  -k prebarrier -k registration_intent -k state_12 -k post_intent -k resumed_nonce \
  -k post_release_nonce -k project_owner_disposition -k counterfactuals
PYTHONPATH=src:. UPMS_GATEB_PROTOCOL_TABLE="$R/.dev/wip/i16c/r30/round8-reachable.tmp.md" \
  nice -n 19 "$R/.dev/env/bin/python" -m tests tests.test_gateb_protocol
```

| File | SHA-256 |
|---|---|
| [gateb_protocol.py](../../src/upms/gateb_protocol.py) | `3670331829c5722d646b7b3d2a2c459108e6ddf73e8a103e82ce7675a41da3f7` |
| [test_gateb_protocol.py](../../tests/test_gateb_protocol.py) | `f17e73e83b3e30acf5edc055779d99af2d97887af9e0aa23e002d05767ba9c09` |
| [UPMS_Gate_B_Protocol_Model_Reachable_States_Round_8_2026-12-17.md](UPMS_Gate_B_Protocol_Model_Reachable_States_Round_8_2026-12-17.md) | `b3a7d37f790c2cf15e01a679e97e249e4bd217672f3cbce192dc18a3af06cb8b` |
| [upgrade.py](../../src/upms/upgrade.py) | `5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250` |
| [gateb_host.py](../../src/upms/gateb_host.py) | `7af3b3fa1d48143311598364de6371b0bfece8f7025dc42497b6489a102c7e92` |
| [test_gateb_host.py](../../tests/test_gateb_host.py) | `a536a93d7bca33d2edcf2310ad29164312b1bba817a26784052feac71d796151` |
| [upms-luks.sh](../../ops-draft/upms-luks.sh) | `0626b3b0dbe726fedeeb2580f828502adede0de09daa92f043622aa28eb4d43d` |
| [UPMS_Gate_B_0_24_and_Round_7_Disposition_2026-12-17.md](UPMS_Gate_B_0_24_and_Round_7_Disposition_2026-12-17.md) | `d4e461751b16f13a3356cfaa10d5b3102eb3f524b9494c7d53be7c134b80a518` |
| [UPMS_Migration_Contract_0_24_Gate_B_Sol_Review_2026-12-16.md](UPMS_Migration_Contract_0_24_Gate_B_Sol_Review_2026-12-16.md) | `8612ac98688d7c640c351e4d1c9612f55b312ec43ac5d20b032e3921c852ca46` |
| [UPMS_Gate_B_Round_7_Claude_Review_2026-12-17.md](UPMS_Gate_B_Round_7_Claude_Review_2026-12-17.md) | `96acacb41d19bcec70d2b566581be9a3b395bd8ce9a07d37f72833cd5ae4c998` |
| [UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_24_Gate_B_Allocations.md](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_24_Gate_B_Allocations.md) | `331c2d767a0fada473a443adf55b268b84723b745a809a33617a3344d79fafa1` |
| [UPMS_Gate_B_Round_7_Evidence_2026-12-16.md](UPMS_Gate_B_Round_7_Evidence_2026-12-16.md) | `3402fc41646c85f5387df70ed715edd6fc321839ffad9a6112f71a4a8a18ca95` |
| [UPMS_Owner_Decisions_Gate_B_2026-12-16.md](UPMS_Owner_Decisions_Gate_B_2026-12-16.md) | `f1e53d15027366d957a38f2d71877eb85c93348d61766c42884efaf64fb70211` |
| [UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md](UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md) | `474e869aa5eb8b6a03a7eb52fd651d3ee458462bf4e07a2f0514322af0f96209` |
| [UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md](UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md) | `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661` |
| [UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md) | `e73755e849c827b628f19f00ba6fed65e803897701620d0c2078d33c2560f417` |
| [round8-focused-initial.log](R/.dev/wip/i16c/r30/round8-focused-initial.log) | `216e371b62bbc150356dcb1b1bb4bead316529cd7c95dce6614ef4227c62f993` |
| [round8-protocol.log](R/.dev/wip/i16c/r30/round8-protocol.log) | `50d224dc203c2965580173d4e3faf084dba96f65a48c5113c6b4fbd25512fc0e` |

## Owed

Claude's proposal 0.25 and independent review of the exact model, tests and evidence are pending. Owner and D3 disposition of OD-6 and OD-7 remains pending. OD-2, OD-3 and OD-5 retain their own owner and evidence gates. The settled-start restart window continues to hold after exact scratch dispositions if the first write is unproved. A D3 decision and a qualified real restart witness still govern that recovery path. The live proof and publication obligations in the null envelope remain open, including Gate C's prebound exchange under both locks and the N3-02 terminal accounting rule. [Owner decisions](UPMS_Owner_Decisions_Gate_B_2026-12-16.md) · [N3-02 ratification](UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md)
