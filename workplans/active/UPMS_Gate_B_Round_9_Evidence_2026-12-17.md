# UPMS Gate B round 9 implementation evidence

17 December 2026 · Codex (OpenAI) · SSDP 7.2.1 · D4 candidate for cross-family review. Base `891688a596bcaf8f654e4c755895bcdae78f9686`. OD-4 binds `restore_via_tool`. The subsequent OD-6 and OD-7 record accepts both allocation residuals and gives D3 assent for OD-7 under D3 0.3 rows 72 and 76. The task binds the first profile to that combination. Claude owns proposal 0.25, integration and arranging independent review. [OD-4](UPMS_Owner_Decisions_Gate_B_2026-12-16.md) · [OD-6 and OD-7](UPMS_Owner_Decisions_Gate_B_OD6_OD7_2026-12-17.md) · [D3 0.3](UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md#durable-lifecycle-and-recovery) · [D3 ratification](UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md)

## Findings and proposed readings for 0.25

| Finding | Executable evidence and disposition | Proposed reading for 0.25 |
| --- | --- | --- |
| Profile selection | `initial_owner_selected_state` fixes tool-tracked restores and OD-7 resume when constructing the initial observation. The tests assert both effective values. The generic constructor still defaults to hold for comparison. | Name the Gate B profile and its two effective settings together in §B0.2 and §B1.4. Treat the generic default-hold runs as comparators. [Model constructor](../../src/upms/gateb_protocol.py:443) · [Sweep settings](../../tests/test_gateb_protocol.py:1049) |
| OD-6 registered-object residual | The named profile accepts the equal-tuple replaced object with exact nonce bytes under supplied no-write and original-admissibility proof. Changed or unavailable generation, changed protection identity and missing or incorrect nonce bytes are separately exercised. | State the full tuple and exact nonce requirement. Identify the residual as an accepted accidental alias. The one-in-`2^32` estimate is conditional on inode reuse and an independent, uniform generation. Neither premise was measured here. [OD-6 test](../../tests/test_gateb_protocol.py:1128) |
| OD-7 empty-nonce residual | State 12 / round 7 I60 replaces the object with an equal captured tuple and empty nonce paths after session loss. Default hold is terminal there. The named profile requires a current preflight to bind its first intent, then fresh temporary-file, file and parent-directory syncs along the modeled publication sequence. An existing intent requires renewal and invalidates surviving sync receipts. The fixture supplies separate proof for later no-write selection. | Describe the rule from persistent-role capture through `registered`, including loss before intent. Require the captured filesystem UUID, protection class and identity, inode, generation and system identifier to match, a fresh stopped-source, lock and capacity preflight, a new or renewed intent and fresh applicable syncs. Describe the accepted empty-path alias explicitly. Scratch remains outside OD-7. [State 12 test](../../tests/test_gateb_protocol.py:1349) · [Renewal and receipt reset](../../tests/test_gateb_protocol.py:1433) |
| Tool-tracked restore | Recording a restore event fences even a matching released container. A surviving serial with a missing event body holds separately. The untracked comparator still admits the matching released restore. | Preserve the independent provenance requirement in §B0.5. Explain the distinction between a recorded container restore and the allocation aliases accepted in OD-6 and OD-7. [Matched restore check](../../tests/test_gateb_protocol.py:941) |
| Post-release and restart boundaries | The existing focused re-registration route under the named profile still needs exact prior owner authorization and the allocation binding before interrupted registration can resume for stage or custody. Scratch disposition, exact pre-barrier rescission and the settled-start restart hold retain their separate checks. | At §B1.4, identify the binding recorded by authorized re-registration after release as that route's capture. Use the same preflight and nonce rules for the interrupted persistent registration. Preserve the authorization to begin re-registration and the explicit proof needed for rescission as separate requirements. [Released-role fixture](../../tests/test_gateb_protocol.py:1878) · [Rescission prefix](../../src/upms/gateb_protocol.py:1516) |
| Exit and exemption counts | The named profile keeps 11,791 principal states and eliminates 92 fault-free persistent descriptor-loss terminal outcomes. The six malformed-final nonce exemptions use the existing `unexpected_nonce_file` reason and compatible nonce cause. The sweep reported zero unexplained exit failures. The existing `started_recovery_path_unproved` remains an exit target. | In §B9.3 report direct fault-free outcomes separately from terminal exit visits. Link the cause predicates and realized tables, including zero-count reasons, and keep terminal enrollment and the pre-write recovery dead end visible. [Terminal causes](../../tests/test_gateb_protocol.py:665) · [Exit classification](../../tests/test_gateb_protocol.py:841) |

**Possible SERIOUS CHALLENGE.** The round 8 OD-7 authority question has the owner's explicit D3 assent in the OD-6/OD-7 record. The full owner-profile sweep found no additional model dead end or unsafe edge beyond the documented residuals and inherited held paths. The settled-start window still reaches `started_recovery_path_unproved` after restart and exact scratch dispositions when the first write is unproved. The model keeps the fence there. The recovery decision remains with D3 under rows 72 and 76. [Owner assent](UPMS_Owner_Decisions_Gate_B_OD6_OD7_2026-12-17.md) · [Started-window fixture](../../tests/test_gateb_protocol.py:1102)

The public upgrade path is source-inspected. `require_current_source` checks the existing registry in a read-only transaction and maps a pending migration to `recovery_profile_unavailable`. The public entry point also refuses a previous `migration_started` intent. [Registry guard](../../src/upms/upgrade.py:410) · [Public entry point](../../src/upms/upgrade.py:517)

## Coverage and method

The principal schedule and applicable incident rules run under three settings. Tool · OD-7 is constructed through the named profile. Tool · hold and Untracked · hold preserve both full round 8 default sweeps. Each schedule covers first enrollment, exact rescission, the subsequent attempt, no-write selection, forward selection, corrected selection and all 24 scratch-retirement and image-placement orders. Each principal state receives a restart. The canonical order additionally receives record, allocation, nonce, descriptor, policy, request and restore perturbations and one advancing command suffix. The round 8 matched-window runs were omitted from this execution because the selected profile and both default comparators receive full schedules. Untracked with OD-7 is outside the round 9 schedule. Focused tests cover 36 post-intent placements for each pairing of a tracked setting with process loss or host restart. Additional focused tests cover authorized post-release re-registration for custody and stage. [Principal explorer](../../tests/test_gateb_protocol.py:957) · [Round 8 evidence](UPMS_Gate_B_Round_8_Evidence_2026-12-17.md)

The exit search uses at most ten explicit command or environment edges and at most 64 automatic effects per segment. The environment edges include one additional restart and the awaited Gate C slot move. That bounds the path at 714 combined edges and effects. The harness probes admission separately. An evidence-loss exemption requires an actually injected compatible loss and the absence of a bounded witness. Terminal witnesses require compatible causes and surviving facts. Endpoint and target counts denote visits, including repeated visits and reused witnesses, and the bounded-exit count deduplicates state/cause pairs and excludes direct terminal holds. The five terminal and 38 evidence-loss reasons are the catalog sizes. The selected profile produced 10,228 terminal exemption visits across three reasons and 108,842 evidence-loss exemption visits across 29 reasons. The State 12 perturbation `inode_reuse:live` maps to profile incident I60. Incident IDs are local to each generated table. The selected-profile table matches the prior tracked-default table in all 11,791 principal parent, edge, decision, reason and serving fields. Both default comparators reproduce all 72 published non-timing sweep rows per setting from round 8. The tables give each reason's observed count, with zeros for unvisited entries. The profile uses the same catalogs, cause rules and search bounds as both comparators. [Exit search](../../tests/test_gateb_protocol.py:706) · [Exemption catalogs](../../tests/test_gateb_protocol.py:528) · [Cause mapping](../../tests/test_gateb_protocol.py:589)

## Realized counts

[Selected-profile reachable states](UPMS_Gate_B_Protocol_Model_Reachable_States_Round_9_2026-12-17.md)

### Sweep sizes

| Measure | Tool · OD-7 | Tool · hold | Untracked · hold |
| --- | ---: | ---: | ---: |
| principal states | 11,791 | 11,791 | 11,791 |
| role orders with image placement | 24 | 24 | 24 |
| principal restart placements | 11,791 | 11,791 | 11,791 |
| other process crash placements | 58 | 58 | 58 |
| process crashes losing sync knowledge | 36 | 36 | 36 |
| incident traces | 153,273 | 153,077 | 147,907 |
| first-command suffix traces | 10,357 | 10,161 | 10,343 |
| incident recovery visits | 403,805 | 390,893 | 387,419 |
| endpoints with bounded exit | 34,190 | 33,822 | 34,078 |
| longest exit in explicit/environment edges | 6 | 6 | 6 |
| command probes | 2,764,506 | 2,761,162 | 2,848,030 |
| command attestation omissions | 25,486 | 24,772 | 25,192 |
| continuation attestation omissions | 5,040 | 4,980 | 4,980 |
| endpoint/depth/cause tuples including principal | 151,786 | 151,698 | 147,678 |
| distinct endpoint/cause pairs including principal | 149,491 | 149,395 | 145,375 |
| Elapsed (s) | 312.088 | 306.490 | 321.944 |

### Terminal exemptions

| Reason | Tool · OD-7 | Tool · hold | Untracked · hold |
| --- | ---: | ---: | ---: |
| enrollment_terminal | 2,200 | 2,200 | 2,320 |
| interrupted_registration_descriptor_lost | 0 | 500 | 550 |
| owner_restore_pending_provenance | 5,352 | 5,352 | 0 |
| restore_history_missing | 2,676 | 2,676 | 0 |
| started_recovery_path_unproved | 0 | 0 | 0 |
| Total endpoint visits | 10,228 | 10,728 | 2,870 |

### Evidence loss exemptions

| Reason | Tool · OD-7 | Tool · hold | Untracked · hold |
| --- | ---: | ---: | ---: |
| J_missing_after_A | 4 | 4 | 4 |
| close_intent_field_missing | 5,592 | 5,592 | 5,592 |
| close_readiness_unverified | 0 | 0 | 0 |
| de_enrollment_release_unverified | 40 | 40 | 80 |
| directory_continuity_unproved | 7,156 | 7,156 | 7,160 |
| generation_disposition_missing | 6,657 | 6,657 | 6,657 |
| generation_filesystem_missing | 6,657 | 6,657 | 6,657 |
| generation_history_missing | 17,283 | 17,283 | 17,283 |
| host_generation_not_ready | 864 | 864 | 1,152 |
| ledger_missing_or_chain_broken | 41,306 | 41,306 | 41,306 |
| nonce_present_without_registration_intent | 0 | 0 | 0 |
| owner_enrollment_line_missing | 1,321 | 1,321 | 1,321 |
| persistent_allocation_not_ready | 3,969 | 3,969 | 3,969 |
| phase_authority_missing_or_stale | 282 | 282 | 282 |
| phase_fence_missing_or_stale | 220 | 220 | 318 |
| phase_journal_missing_or_stale | 124 | 124 | 124 |
| policy_continuity_record_missing | 2,646 | 2,646 | 2,646 |
| policy_history_missing | 1,323 | 1,323 | 1,323 |
| prepared_authority_missing_after_stage_fence | 2 | 2 | 2 |
| registered_nonce_missing_or_unverified | 7,440 | 7,440 | 8,570 |
| release_fence_lost_before_settlement | 96 | 96 | 96 |
| rescinded_preparation_continuity_unproved | 0 | 0 | 0 |
| rescission_cleanup_unverified | 0 | 0 | 0 |
| retained_original_intent_missing | 192 | 192 | 386 |
| retirement_completion_missing | 2,724 | 2,724 | 2,724 |
| retirement_request_binding_mismatch | 432 | 432 | 432 |
| retirement_request_missing_after_close_intent | 0 | 0 | 0 |
| selected_live_allocation_unproved | 480 | 480 | 480 |
| settled_phase_authority_missing_or_stale | 566 | 566 | 614 |
| settled_phase_projection_missing_or_stale | 422 | 422 | 836 |
| settled_prepared_projection_missing_or_stale | 276 | 276 | 276 |
| stage_fence_missing_or_stale | 546 | 546 | 546 |
| successor_lineage_or_readiness_unverified | 0 | 0 | 0 |
| taint_manifest_field_missing | 0 | 0 | 0 |
| unacknowledged_request_missing | 216 | 216 | 216 |
| unexpected_nonce_file | 6 | 0 | 0 |
| unexpected_nonce_temporary | 0 | 0 | 0 |
| unpublished_mapping_unverified | 0 | 0 | 0 |
| Total endpoint visits | 108,842 | 108,836 | 111,052 |

### Exit targets

| Reason | Tool · OD-7 | Tool · hold | Untracked · hold |
| --- | ---: | ---: | ---: |
| awaiting_explicit_first_enrollment | 35 | 35 | 35 |
| awaiting_explicit_owner_close | 2,352 | 2,352 | 2,352 |
| awaiting_explicit_successor_adoption | 11,292 | 11,292 | 11,292 |
| enrollment_terminal | 2,600 | 2,600 | 2,720 |
| interrupted_registration_descriptor_lost | 0 | 552 | 602 |
| owner_restore_pending_provenance | 5,352 | 5,352 | 0 |
| restore_history_missing | 2,676 | 2,676 | 0 |
| settled_protocol_state | 31,769 | 31,027 | 31,499 |
| started_recovery_path_unproved | 146 | 146 | 146 |

Each cell gives direct terminal outcomes / terminal exit-target visits.

### Terminal outcomes from fault-free interruptions

| Interruption and terminal reason | Tool · OD-7 | Tool · hold | Untracked · hold |
| --- | ---: | ---: | ---: |
| `host_restart_every_principal_state` · `enrollment_terminal` | 480 / 720 | 480 / 720 | 480 / 720 |
| `host_restart_every_principal_state` · `interrupted_registration_descriptor_lost` | 0 / 0 | 46 / 46 | 46 / 46 |
| `host_restart_every_principal_state` · `started_recovery_path_unproved` | 0 / 14 | 0 / 14 | 0 / 14 |
| `process_crash_local_sync_lost` · `interrupted_registration_descriptor_lost` | 0 / 0 | 18 / 18 | 18 / 18 |
| `process_crash_registration_prefix` · `interrupted_registration_descriptor_lost` | 0 / 0 | 28 / 28 | 28 / 28 |
| Total | 480 / 734 | 572 / 826 | 572 / 826 |

## Material findings and null envelope

The materiality criterion was whether a trajectory changed authority to register an allocation, write, dispose of a copy, release custody or serve. The evidence covers scripted finite-model transitions, bounded exits, exact hold causes, command and admission assertions and synthetic typed attestations. It retains model predecessor and incident paths for the selected profile and per-setting realized counts. The actual proof producers, Gate B adapters, host storage and durability, ext4 generation distribution and inode reuse, key lifetime and remanence, capacity, owner tooling, target admission, and Gate C exchange, credentials and terminal accounting were outside the execution. Host checks and owner tool revision 7 match the previous source digests. No public-upgrade integration, host tests, provisioning tool or real-system operation ran. This was a local, single-agent execution. The judgments rely on the owner decisions and D3/D4, so a D1/D2 tension search was inapplicable.

## Execution and lineage

The three settings were fixed before the run from the round 9 task and owner decisions. Round 8 had four parameter settings and full schedules only with OD-7 disabled. Round 9 expands the selected profile to full coverage with the established schedule and predicates. Focused evidence uses fixed synthetic observations with no training, held-out data or selection against measured outcomes.

Two test-harness revisions ran against the same model source. The initial run's added `subTest` wrappers intercepted some intended assertion failures before the outer mutation oracle could catch them. That run was interrupted during the selected-profile sweep and retained as a partial log with exit status 130. It recorded 57 caught probe executions against 55 distinct altered sources. The final run removed the wrappers and caught 64 out of 64 probes across 62 distinct altered source digests. All 55 initial caught source digests recur in the final set. No model transition was changed or selected after either run. The harness uses bounded caches for phase and fact reads and emits the full reachability table only for the selected profile.

Both executions invoked only `tests.test_gateb_protocol`, serially, from the named worktree. Each log begins with `891688a`, two dirty paths and both tested source digests. The first invocation used `round9-reachable.tmp.md` as the disposable table destination. The final invocation and exact result follow.

```bash
PYTHONPATH=src:. UPMS_GATEB_PROTOCOL_TABLE="$R/.dev/wip/i16c/r31/round9-reachable-final.tmp.md" \
  nice -n 19 "$R/.dev/env/bin/python" -m tests tests.test_gateb_protocol
```

- The final module ran 28 tests in 950.303 s and exited 0 with `OK`. [Final log](../../../../.dev/wip/i16c/r31/round9-protocol-final.log)
- The initial module was interrupted with exit 130 during the first sweep. [Initial log](../../../../.dev/wip/i16c/r31/round9-protocol.log)

| Bound file | SHA-256 |
| --- | --- |
| [gateb_protocol.py](../../src/upms/gateb_protocol.py) | `73ba11a525b5b5f98de386652bbc63cfea3222017ef2ab594670812baf52af22` |
| [test_gateb_protocol.py](../../tests/test_gateb_protocol.py) | `1b9a0cc0032f9ab56708c3a4d6f1dc78b18e8bc358deb3d1423b79d3cf16efc3` |
| [UPMS_Gate_B_Protocol_Model_Reachable_States_Round_9_2026-12-17.md](UPMS_Gate_B_Protocol_Model_Reachable_States_Round_9_2026-12-17.md) | `f7d17935544ccca45273afb7bba1f577253f3276a686da74a198a3058569d396` |
| [upgrade.py](../../src/upms/upgrade.py) | `5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250` |
| [gateb_host.py](../../src/upms/gateb_host.py) | `7af3b3fa1d48143311598364de6371b0bfece8f7025dc42497b6489a102c7e92` |
| [test_gateb_host.py](../../tests/test_gateb_host.py) | `a536a93d7bca33d2edcf2310ad29164312b1bba817a26784052feac71d796151` |
| [upms-luks.sh](../../ops-draft/upms-luks.sh) | `0626b3b0dbe726fedeeb2580f828502adede0de09daa92f043622aa28eb4d43d` |
| [UPMS_Owner_Decisions_Gate_B_2026-12-16.md](UPMS_Owner_Decisions_Gate_B_2026-12-16.md) | `f1e53d15027366d957a38f2d71877eb85c93348d61766c42884efaf64fb70211` |
| [UPMS_Owner_Decisions_Gate_B_OD6_OD7_2026-12-17.md](UPMS_Owner_Decisions_Gate_B_OD6_OD7_2026-12-17.md) | `67046a7d193387b5719934b9e91a64ab1cd9f231ac6aa83ec943cfd371fbf19d` |
| [UPMS_Gate_B_Round_8_Evidence_2026-12-17.md](UPMS_Gate_B_Round_8_Evidence_2026-12-17.md) | `c6eeab07af692dc569465240b7527e5b460269b7770faff1ae6c8063787be58a` |
| [UPMS_Gate_B_Protocol_Model_Reachable_States_Round_8_2026-12-17.md](UPMS_Gate_B_Protocol_Model_Reachable_States_Round_8_2026-12-17.md) | `b3a7d37f790c2cf15e01a679e97e249e4bd217672f3cbce192dc18a3af06cb8b` |
| [UPMS_Gate_B_0_24_and_Round_7_Disposition_2026-12-17.md](UPMS_Gate_B_0_24_and_Round_7_Disposition_2026-12-17.md) | `d4e461751b16f13a3356cfaa10d5b3102eb3f524b9494c7d53be7c134b80a518` |
| [UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_24_Gate_B_Allocations.md](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_24_Gate_B_Allocations.md) | `331c2d767a0fada473a443adf55b268b84723b745a809a33617a3344d79fafa1` |
| [UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md](UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md) | `474e869aa5eb8b6a03a7eb52fd651d3ee458462bf4e07a2f0514322af0f96209` |
| [UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md](UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md) | `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661` |
| [round9-protocol.log](../../../wip/i16c/r31/round9-protocol.log) | `7877c3d762271d25ef3bb62cc0cc28f88f16cd7beb20ee4286f7448e9d4fe4b4` |
| [round9-protocol-final.log](../../../wip/i16c/r31/round9-protocol-final.log) | `8f37648adf477fd508b7182d5877ce7b7281f7ded3a742847c42aaf8c9acde76` |

## Owed

Claude owns proposal 0.25, integration, commit and independent falsification of the exact package. OD-2, OD-3 and OD-5 remain open. Turning off swap and owner setup remain owner work. The previously observed settled-start restart dead end still needs a D3 disposition and qualified restart witness. Live host and adapter qualification, including independent original-admissibility and restore provenance evidence, remain open. [Owner decisions](UPMS_Owner_Decisions_Gate_B_OD6_OD7_2026-12-17.md) · [Round 8 owed work](UPMS_Gate_B_Round_8_Evidence_2026-12-17.md#owed)
