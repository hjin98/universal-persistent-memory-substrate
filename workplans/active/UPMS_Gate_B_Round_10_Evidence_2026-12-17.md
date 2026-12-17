# UPMS Gate B round 10 model evidence

17 December 2026 · Codex (OpenAI family, GPT-6.2 Sol assignment) · SSDP 7.2.1 · D4 candidate for independent review. Checkout base `1343d413c02226839e6994080435f8d2b1b04893`. OD-3 ratifies 0.28 with the Round 9 model in the owner-selected profile, `restore_via_tool` with OD-7 continuation. This round implements the requested repair for §B0.2's lone-file restore case. The binding inputs include the 0.29 review and the B-0 operation analysis. [OD-3](UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md) · [0.28 §B0](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md#b0-scope-trust-and-fault-model-of-the-first-gate-b-profile) · [0.29 review](UPMS_Migration_Contract_0_29_Gate_B_Sol_Review_2026-12-17.md) · [B-0 operation contracts](UPMS_Gate_B_B0_D1_Operation_Contracts_2026-12-17.md)

## Findings and proposed readings for 0.30

| Finding | Model disposition | Proposed reading |
|---|---|---|
| SC-1 · capture bytes outlive their authorization | The custody observation identifies the attempt and the sealed, `.partial` or working name. A mounted scratch observation identifies the attempt-derived staging root. Without the matching effective preparation, settlement, inventory and reader authorization, the model holds with `capture_residue_without_authorization`. The four independent residue cases block a repeat inventory, repeat reader authorization and abandonment. | Supply measured presence and positive absence for the attempt-derived names on their verified allocations under exclusion. Unreadable or ambiguous observations hold at the producer. A final name needs its own durability and identity proof. The residue check grants no cleanup or copy adoption. Cover all other copy destinations under the existing inventory rule, with their named producers. |
| SC-2 · overlapping policy scopes conceal a missing witness | Owner projection retains the exact witness digest. For a supervisor-first incident the digest is retained at `PROJECT_POLICY`. For an owner-first incident it is retained with guard clearance. A projected witness must still be present in the policy chain even when the earlier incident covers every affected generation. Loss of the repeat witness or a different valid witness with the same ID holds with `projected_policy_witness_missing`. | Carry the binding in durable owner observations and re-read it on reconciliation. Guard clearance evidences the exact witness even for a repeated owner-first incident. The ledger record codec and the two logical chains are unchanged. |
| Completed request survives request-file cleanup | After acknowledgement and unlink, a conforming earlier ledger can lose the request authorization while the completion and successor survive. The completion is checked against the full surviving authorization. A surviving completion without its exact request holds with `completed_request_authorization_missing`. If only the acknowledgement is lost after unlink, the existing `unacknowledged_request_missing` applies. | Check completions in both directions across the owner and supervisor stores. The absence of the request path after acknowledgement carries no authority to close a second mapping. |
| Unprojected owner disposition can outlive its scope | Before projecting an owner disposition the model checks the surviving preparation and exact request/removal references, when present. An unprojected disposition also requires its current phase barrier and fences. A lost dependency holds with `owner_disposition_authorization_missing`. Losing only the mirrored supervisor row replays the exact surviving owner tuple. | Keep the owner tuple authoritative for replay of its projection and require surviving scope before the append. |
| First migration write can outlive the ledger's write append | A synthetic positive target observation holds with `migration_write_without_authorization` when the write row or its settled-start prefix disappears. With no target effect, losing only the unprojected write row was crash-equivalent. | Define the real target observation, including interrupted and ambiguous first-write outcomes. The model assumes its input, with no live authority to conclude absence from an unchanged registry, to run migration or to repeat SQL. |

The change adds five rollback-specific model reasons, uses the existing reasons for already visible peers and traces, and keeps the terminal vocabulary. No Gate B record kind or encoding changed. The change is confined to the pure model, its tests and these two evidence artifacts. Revision 7, the host checks, public upgrade entry points, proposals and ratification records have their existing source digests. [Model](../../src/upms/gateb_protocol.py) · [Tests](../../tests/test_gateb_protocol.py)

## Scope and comparison

The fault replaces the supervisor document with one earlier co-observed pair of valid chain-and-tail values. Both logical histories participate because a single physical document may carry them. Their records and expected tails are checked independently. If storage keeps them in separate files, a single-file cut retains the other chain. A history branch, an invalid tail and an unchanged document are rejected by the injector. A document snapshot comes from the same actual explored path. The injector checks proper prefix membership and cannot infer whether two independently supplied prefixes coexisted. Container, owner manifest, scratch and process-local fields are untouched by the injection. Whole-container restore and row loss with the later tail intact remain separate faults.

The rollback product covers every earlier version on the retained predecessor path at every principal state for all three settings. Principal branches are the Round 9 schedule, including all 24 scratch-role/image-retirement orders and the corrected slot move. On those paths the policy chain is empty and the supervisor ledger sequence fixes the list of preceding versions. Focused tests exercise policy-only rollback of a shared document with a nonempty attempt chain, the four residue alternatives, the write trace, exact scratch completion and the owner disposition. The old broader incident matrix remains in its Round 9 scope. This run does not cross every earlier version with every combination of follow-on incidents, repeated rollbacks, physical copy states, or second-attempt re-registration histories.

For each rollback, the oracle requires either an immediate hold from a compatible surviving peer or observed trace, or full equality after acyclic reconciliation with a process crash immediately before the schedule's first lost append. The same crash operation discards descriptor-scoped receipts and pending samples on both sides. The actual pre-append state supplies the reference peers, so post-append effects cannot be copied into the baseline by the oracle. It also rejects an immediate ordinary admission where the predecessor could not serve. This matrix adds one classification per state and prior document. The existing exit sweep separately exercises restart at each principal state and the existing broader incident endpoints and first-command suffixes, with the Round 9 ten explicit-edge and 64 automatic-effect bounds. A rollback hold shows that the fence remains closed at that observation. Recovery after additional losses is outside the comparison.

## Per-operation lone-rollback table

**Matrix** refers to `test_z_exploration`, which tests all earlier documents after each indicated principal edge and also the cut just before its authorizing append. The rows distinguish the modeled effect and the physical boundary the model assumes. The focused tests supply the additional nonprincipal observations.

| Effect outside the supervisor document | Authorizing record and rollback classification | Executable evidence and boundary |
|---|---|---|
| `activate_enrollment` | `enrolled`. Peer-detected after activation by the active owner line. Crash-equivalent before activation. | Matrix at `activate_enrollment`. `test_lone_rollback_requires_an_earlier_valid_document` verifies a self-consistent empty head. |
| `project_prepared_journal` | `prepared`. Peer-detected by the surviving journal, with custody residue or preparation mismatch. | Matrix at `project_prepared_journal`. |
| `project_prepared_authority` | `prepared` and matching journal. Peer-detected by surviving authority and journal. | Matrix at `project_prepared_authority`. |
| `install_stage_fence` | `prepared` and matching authority and journal. Peer-detected across lost preparation. Crash-equivalent on loss confined to an append after all three projections and before a dependent effect. | Matrix at `install_stage_fence` and `settle_prepared`. |
| `clear_rescinded_journal` | `rescission`. Crash-equivalent for an otherwise intact prefix where reconciliation recovers the same projections. Later changes to captured directories or divergent projections hold by trace or peer. | Matrix at both rescission prefixes and at `finish_rescission` and second preparation. The cleared-journal successor from state 8 deduplicates to state 6. `test_prebarrier_crash_and_restart_allow_projection_or_exact_rescission` checks both cleanup paths. |
| `write_nonce_temporary`, `rename_nonce` | Binding and exact registration intent. Trace-detected from an orphan temporary or final nonce if the intent is lost, or peer-detected for an older phase cut. | Matrix at each nonce write and rename. `test_post_release_nonce_continuation` covers the re-registration producer and descriptor checks. |
| `remove_partial_nonce_temporary` | Exact held intent. A surviving partial with no intent is trace-detected. If the path is empty again and there is no other surviving effect, it is the empty pre-write prefix. | Matrix tests empty and visible paths. `test_post_intent_continuation` exercises replacement and partial-prefix continuation. The principal path does not itself inject the partial then a rollback. |
| `sync_nonce_temporary`, `sync_visible_nonce`, `sync_nonce_directory` | Same exact intent. Sync receipts are local. Crash-equivalent when the only difference is local receipt state. Bytes without intent remain trace-detected. | Matrix after each sync. `test_resumed_nonce_preflight_and_syncs` shows fresh receipts required after OD-7 renewal. |
| Capture launch, sealed publication, partial publication, working copy and decompression staging | `prepared_settled`, `inventory`, `reader_authorized`. Trace-detected whenever one of these is lost and a bound capture path survives. No surviving effect permits crash-equivalence, including loss of the image attestation alone with the reader/copy authority intact. | `test_lone_rollback_external_traces`. The fixture supplies presence, including an incomplete partial. Real path discovery, qualified reader lifetime, pressure and storage faults remain owed. A scratch root becomes unobservable on restart and still requires the existing owner disposition. The observation never implies erasure. |
| `project_migration_started_authority`, `project_migration_started_journal` | `migration_started`. Peer-detected from a surviving projection. Crash-equivalent before projection when the authorized capture alone survives. | Matrix at both started projection edges and the raw started append. |
| First migration write at the target | `migration_write` plus settled start. Trace-detected from measured target effect if lost. An append alone is crash-equivalent. | `test_lone_rollback_external_traces`. Target production and ambiguous cut coverage are a D4/Gate C obligation. |
| `project_retained_original_intent` | `retain_original`. Peer-detected by surviving retained intent. Crash-equivalent for reconstructible settlement with exact intent, before any physical move. | Matrix at `project_retained_original_intent` and `settle_retained_original_intent`. |
| Corrected slot move `environment/observed_slot_move` | Settled retention and Gate C's independent exact prebinding. Trace-detected by swapped observed locations if the compatible window disappears. Loss of only the later `exchange` attestation is crash-equivalent to the fenced moved window. | Matrix before and after move and attestation. See also `test_reregistration_exchange_and_restore`. Gate C performs and verifies the real move. |
| `project_selected_authority`, `project_selected_journal` | `selected` binds one allocation and result. Peer-detected by surviving authority or journal. | Matrix at both selection projections on abandonment, forward and corrected paths. |
| Physical scratch paths removed and parents synced | Settled selection plus actual children/path exclusion. The model records an observed removal. A cut losing selection after projections is peer-detected. A cut losing only the removal fact, before request effects, has the same measured-absence/resync path if the producer can prove it. | Matrix at `verify_scratch_path_removal` and `publish_retirement_request`. Physical checked absence and parent sync require W30. |
| `publish_retirement_request` | `retirement_request` and exact removal. Peer-detected by the surviving request binding. | Matrix at `publish_retirement_request`. |
| `withdraw_retirement_readiness`, `begin_owner_close`, `close_requested_mapping`, `record_request_completion` | Exact request, then owner intent and attribution. Peer-detected by the independently retained request or completion. | Matrix at all four edges. `test_lone_rollback_owner_scratch_records` cuts back after request unlink too. |
| `reserve_generation`, `record_open_intent`, `open_mapping`, `publish_generation`, `publish_readiness` | In the retirement branch these depend on the request and exact completion. Peer-detected even after acknowledgement/unlink via the completion. In the boot branch generation and intent stores are independently authoritative. | Matrix at all five successor edges. Existing host-restart placements exercise the separately authorized boot branch. Real open/readiness needs owner qualification. |
| `remove_acknowledged_request` | `retirement_ack` or exact projected owner disposition. Peer-detected when a completion survives absence of the still-required request. Disposition-row loss alone can replay the exact owner tuple before recognizing request removal. | Matrix at `remove_acknowledged_request`. `test_lone_rollback_owner_scratch_records` exercises retained owner disposition and row replay. |
| `owner_disposes_unavailable_scratch` | Exact prepared scope, active settled barrier and any named request/removal. Peer-detected by surviving owner disposition missing a required scope record. | `test_lone_rollback_owner_scratch_records`, both request-backed and missing-settlement cuts. |
| `project_supervisor_policy_incident`, `persist_generation_taint`, `clear_policy_guard`, `finish_policy_invalidation` | Exact `policy_taint_observed`. Peer-detected by owner projection or guard-clear receipt, or a newly tainted generation without any surviving witness. Before the owner effect, loss of the witness alone is crash-equivalent, with owner-first samples still available for replay. | `test_lone_rollback_policy_receipts` covers both incident orders and repeated same-scope incidents. `test_supervisor_records_before_owner_projection` and `test_taint_suffix_commands_and_two_restarts` cover intermediate prefixes. |
| Physical image disposition and terminal accounting | Settled selection for disposition, settled seal for accounting. Peer-detected if the phase is lost after its projection. Loss of a later fact alone is crash-equivalent in the model. Physical idempotent evidence requires the exact authorized removal or an authenticated same-attempt mirror/readonly projection and remains conditional. | Matrix at `verify_image_disposition`, `seal` and `verify_terminal_accounting`. No physical unlink, mirror or credential effect was exercised. OD-5 and Gate C control the real operations. |
| `project_sealed_authority`, `project_sealed_journal` | `sealed`. Peer-detected from surviving seal authority and journal. | Matrix at both seal projections. |
| `project_released_authority` | `released`. Peer-detected by the surviving release authority. | Matrix at `project_released_authority`. |
| `clear_released_journal`, `clear_released_stage_marker` | `released_settled`. Peer-detected by the exact release projection or missing pre-settlement fence. | Matrix at both cleanup operations, with explicit admission comparison. |
| `authorize_re_registration` and subsequent nonce effects | Exact released phase and selected allocation. Losing release/settlement after cleanup holds on the surviving phase/fence. After an eligible replacement, loss of its re-registration binding holds on the observed changed allocation or lost nonce intent. | Matrix covers the earlier release barrier. `test_post_release_nonce_continuation` covers the replacement and its dedicated rollback cut. |
| `mark_enrollment_terminal` | `de_enrolled`. Peer-detected by the terminal owner line. Before the owner effect, the loss is crash-equivalent. | Matrix at `de_enrollment` and `mark_enrollment_terminal`. |

The authorization-only appends affect the chains. `authorize_first_enrollment` creates its separate pending owner line before the first append, `record_owner_restore` and boot restart retirement are independently authorized owner effects, and owner-first readiness withdrawal and incident recording precede their witness. `owner_resolves_unbound_scratch` relies on witnessed taint and the retired generation, with an independent attempt-zero owner tuple. Loss of its enabling witness is detected through the taint or projection reverse checks. Ordinary admission and completion re-report are reads. Physical side effects of admitted callers, host tooling, credential activation and Gate C operation bodies are outside this execution.

## Authority questions and remaining qualification

**Possible SERIOUS CHALLENGE, D4 §B6.3 and 0.15 M4/M7.** A valid rollback of a pure `migration_started` or `selected` append before *any* outside projection or effect is observationally identical to a crash before the append. The matrix demonstrates that equivalence. If “never durably entered” or irrevocability is a historical requirement even across that cut, the three surviving stores cannot establish it. D4 needs an explicit checkpoint of which reading applies, routed to D3 if monotonic authority is required at the otherwise invisible append. D3 0.3 requires irrevocable selection and refusal where rollback or source provenance cannot be excluded. The model demonstration supplies no production authority to abandon after a real observed write or selection. [D3 0.3, custody and lifecycle](UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md#durable-lifecycle-and-recovery) · [0.15 M4/M7](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md#m4-and-m7-publication-state-interruption-and-recovery)

**Possible SERIOUS CHALLENGE, real first-write proof at §B6.3/F15-01.** The model detects supplied target write residue. Ratified 0.28 and the B-0 WRITE row do not establish a complete real producer at and after that cut, including a write whose effects are not fully visible from application metadata. Keep that coding/qualification dependency held. The existing J6 launcher and last-use finding, Gate A no-write producer, OD-2, OD-5 and Gate C dependencies are still owed. Claude owns 0.30, integration, commit and arranging exact cross-family review. Product-owner ratification is needed for the new model binding. [0.29 review](UPMS_Migration_Contract_0_29_Gate_B_Sol_Review_2026-12-17.md) · [B-0 WRITE](UPMS_Gate_B_B0_D1_Operation_Contracts_2026-12-17.md#explicit-supervisor-actions) · [OD-3](UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md)

## Null envelope and lineage

Materiality was whether surviving effects alter authority to register, write, retire, release, resume supervised work or admit ordinary serving. This round realizes finite-model and synthetic-attestation results. It examines both model chains, peer and trace classifications, full-state crash comparisons, and the existing test oracle and counterfactuals. It does not examine real producers and adapters, exact storage durability under crashes, mounted host paths and key lifetime, actual PostgreSQL first-write or removal boundaries, real owner tooling, live restore, capacity, Gate C, credential release or production qualification. No subagents were used. No accepted D1/D2 formulation or retrieval method determined a judgment, so no recorded-tension search in those domains was triggered. The B-0 labels D1 and D2 identify Gate B operation and producer materials.

## Realized counts

[Owner-selected reachable states](UPMS_Gate_B_Protocol_Model_Reachable_States_Round_10_2026-12-17.md)

All 11,791 principal parent, edge, decision, reason and serving fields matched Round 9 for the owner-selected profile. All inherited non-timing sweep, exit and hold counts matched Round 9 in all three settings. Each profile visited all 24 role and image-placement orders. Counting append edges independently confirmed the expected number of earlier documents on each owner-selected row. Endpoint exemptions and exit targets are visits. Rollback counts are state and earlier-document pairs, separate from the inherited exit sweep.

### Sweep sizes

| Measure | Tool · OD-7 | Tool · hold | Untracked · hold |
| --- | ---: | ---: | ---: |
| command probes | 2,764,506 | 2,761,162 | 2,848,030 |
| command attestation omissions | 25,486 | 24,772 | 25,192 |
| endpoints with bounded exit | 34,190 | 33,822 | 34,078 |
| longest exit in explicit/environment edges | 6 | 6 | 6 |
| depth-1 endpoints | 21,496 | 21,284 | 21,464 |
| incident commands admitted | 30,489 | 29,713 | 30,259 |
| incident traces | 153,273 | 153,077 | 147,907 |
| depth-2 endpoints | 130,290 | 130,414 | 126,214 |
| incident recovery visits | 403,805 | 390,893 | 387,419 |
| first-command suffix traces | 10,357 | 10,161 | 10,343 |
| continuation attestation omissions | 5,040 | 4,980 | 4,980 |
| principal restart placements | 11,791 | 11,791 | 11,791 |
| lone ledger rollback placements | 359,852 | 359,852 | 359,852 |
| other process crash placements | 58 | 58 | 58 |
| process crashes losing sync knowledge | 36 | 36 | 36 |
| principal states | 11,791 | 11,791 | 11,791 |
| role orders with image placement | 24 | 24 | 24 |
| endpoint/depth/cause tuples including principal | 151,786 | 151,698 | 147,678 |
| distinct endpoint/cause pairs including principal | 149,491 | 149,395 | 145,375 |
| Elapsed (s) | 333.468 | 346.184 | 357.202 |

### Rollback results

| Measure | Tool · OD-7 | Tool · hold | Untracked · hold |
| --- | ---: | ---: | ---: |
| peer-detected | 350,931 | 350,931 | 350,931 |
| trace-detected | 3,149 | 3,149 | 3,149 |
| crash-equivalent | 5,772 | 5,772 | 5,772 |
| Total | 359,852 | 359,852 | 359,852 |
| Unclassified | 0 | 0 | 0 |

### Rollback reasons and equivalent endpoints

| Classification and reason | Tool · OD-7 | Tool · hold | Untracked · hold |
| --- | ---: | ---: | ---: |
| crash-equivalent · `awaiting_exact_gate_c_slot_move` | 2 | 2 | 2 |
| crash-equivalent · `awaiting_exchange_attestation` | 4 | 4 | 4 |
| crash-equivalent · `awaiting_explicit_first_enrollment` | 1 | 1 | 1 |
| crash-equivalent · `awaiting_explicit_successor_adoption` | 576 | 576 | 576 |
| crash-equivalent · `interrupted_registration_descriptor_lost` | 0 | 22 | 22 |
| crash-equivalent · `interrupted_registration_requires_rescission` | 0 | 4 | 4 |
| crash-equivalent · `interrupted_scratch_registration_descriptor_lost` | 26 | 26 | 26 |
| crash-equivalent · `settled_protocol_state` | 5,163 | 5,137 | 5,137 |
| peer-detected · `completed_request_authorization_missing` | 235,980 | 235,980 | 235,980 |
| peer-detected · `custody_residue_without_attempt` | 484 | 484 | 484 |
| peer-detected · `expected_enrollment_missing` | 328 | 328 | 328 |
| peer-detected · `phase_authority_missing_or_stale` | 1,424 | 1,424 | 1,424 |
| peer-detected · `prepared_authority_mismatch` | 4 | 4 | 4 |
| peer-detected · `prepared_journal_missing_or_stale` | 1 | 1 | 1 |
| peer-detected · `release_fence_lost_before_settlement` | 816 | 816 | 816 |
| peer-detected · `rescission_cleanup_unverified` | 5 | 5 | 5 |
| peer-detected · `retirement_request_binding_mismatch` | 97,284 | 97,284 | 97,284 |
| peer-detected · `settled_phase_authority_missing_or_stale` | 9,284 | 9,284 | 9,284 |
| peer-detected · `settled_prepared_projection_missing_or_stale` | 668 | 668 | 668 |
| peer-detected · `terminal_enrollment_mismatch` | 1,740 | 1,740 | 1,740 |
| peer-detected · `unacknowledged_request_missing` | 2,052 | 2,052 | 2,052 |
| peer-detected · `unexpected_retained_original_intent` | 861 | 861 | 861 |
| trace-detected · `directory_continuity_unproved` | 38 | 38 | 38 |
| trace-detected · `nonce_present_without_registration_intent` | 2,955 | 2,955 | 2,955 |
| trace-detected · `rescinded_preparation_continuity_unproved` | 156 | 156 | 156 |

### Terminal exemptions

| Reason | Tool · OD-7 | Tool · hold | Untracked · hold |
| --- | ---: | ---: | ---: |
| `enrollment_terminal` | 2,200 | 2,200 | 2,320 |
| `interrupted_registration_descriptor_lost` | 0 | 500 | 550 |
| `owner_restore_pending_provenance` | 5,352 | 5,352 | 0 |
| `restore_history_missing` | 2,676 | 2,676 | 0 |
| `started_recovery_path_unproved` | 0 | 0 | 0 |
| Total endpoint visits | 10,228 | 10,728 | 2,870 |

### Evidence loss exemptions

| Reason | Tool · OD-7 | Tool · hold | Untracked · hold |
| --- | ---: | ---: | ---: |
| `J_missing_after_A` | 4 | 4 | 4 |
| `capture_residue_without_authorization` | 0 | 0 | 0 |
| `close_intent_field_missing` | 5,592 | 5,592 | 5,592 |
| `close_readiness_unverified` | 0 | 0 | 0 |
| `completed_request_authorization_missing` | 0 | 0 | 0 |
| `custody_residue_without_attempt` | 0 | 0 | 0 |
| `de_enrollment_release_unverified` | 40 | 40 | 80 |
| `directory_continuity_unproved` | 7,156 | 7,156 | 7,160 |
| `expected_enrollment_missing` | 0 | 0 | 0 |
| `generation_disposition_missing` | 6,657 | 6,657 | 6,657 |
| `generation_filesystem_missing` | 6,657 | 6,657 | 6,657 |
| `generation_history_missing` | 17,283 | 17,283 | 17,283 |
| `host_generation_not_ready` | 864 | 864 | 1,152 |
| `ledger_missing_or_chain_broken` | 41,306 | 41,306 | 41,306 |
| `migration_write_without_authorization` | 0 | 0 | 0 |
| `nonce_present_without_registration_intent` | 0 | 0 | 0 |
| `owner_disposition_authorization_missing` | 0 | 0 | 0 |
| `owner_enrollment_line_missing` | 1,321 | 1,321 | 1,321 |
| `persistent_allocation_not_ready` | 3,969 | 3,969 | 3,969 |
| `phase_authority_missing_or_stale` | 282 | 282 | 282 |
| `phase_fence_missing_or_stale` | 220 | 220 | 318 |
| `phase_journal_missing_or_stale` | 124 | 124 | 124 |
| `policy_continuity_record_missing` | 2,646 | 2,646 | 2,646 |
| `policy_history_missing` | 1,323 | 1,323 | 1,323 |
| `prepared_authority_mismatch` | 0 | 0 | 0 |
| `prepared_authority_missing_after_stage_fence` | 2 | 2 | 2 |
| `prepared_journal_missing_or_stale` | 0 | 0 | 0 |
| `projected_policy_witness_missing` | 0 | 0 | 0 |
| `registered_nonce_missing_or_unverified` | 7,440 | 7,440 | 8,570 |
| `release_fence_lost_before_settlement` | 96 | 96 | 96 |
| `rescinded_preparation_continuity_unproved` | 0 | 0 | 0 |
| `rescission_cleanup_unverified` | 0 | 0 | 0 |
| `retained_original_intent_missing` | 192 | 192 | 386 |
| `retirement_completion_missing` | 2,724 | 2,724 | 2,724 |
| `retirement_request_binding_mismatch` | 432 | 432 | 432 |
| `retirement_request_missing_after_close_intent` | 0 | 0 | 0 |
| `selected_live_allocation_unproved` | 480 | 480 | 480 |
| `settled_phase_authority_missing_or_stale` | 566 | 566 | 614 |
| `settled_phase_projection_missing_or_stale` | 422 | 422 | 836 |
| `settled_prepared_projection_missing_or_stale` | 276 | 276 | 276 |
| `stage_fence_missing_or_stale` | 546 | 546 | 546 |
| `successor_lineage_or_readiness_unverified` | 0 | 0 | 0 |
| `taint_manifest_field_missing` | 0 | 0 | 0 |
| `taint_witness_missing` | 0 | 0 | 0 |
| `terminal_enrollment_mismatch` | 0 | 0 | 0 |
| `unacknowledged_request_missing` | 216 | 216 | 216 |
| `unexpected_nonce_file` | 6 | 0 | 0 |
| `unexpected_nonce_temporary` | 0 | 0 | 0 |
| `unexpected_retained_original_intent` | 0 | 0 | 0 |
| `unpublished_mapping_unverified` | 0 | 0 | 0 |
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

### Fault-free interruption terminal counts

| Interruption and reason | Tool · OD-7 | Tool · hold | Untracked · hold |
| --- | ---: | ---: | ---: |
| `host_restart_every_principal_state` · `enrollment_terminal` | 480 / 720 | 480 / 720 | 480 / 720 |
| `host_restart_every_principal_state` · `interrupted_registration_descriptor_lost` | 0 / 0 | 46 / 46 | 46 / 46 |
| `host_restart_every_principal_state` · `started_recovery_path_unproved` | 0 / 14 | 0 / 14 | 0 / 14 |
| `process_crash_local_sync_lost` · `interrupted_registration_descriptor_lost` | 0 / 0 | 18 / 18 | 18 / 18 |
| `process_crash_registration_prefix` · `interrupted_registration_descriptor_lost` | 0 / 0 | 28 / 28 | 28 / 28 |

The rollback classifications add evidence-loss fences. The fault-free interruption assertions retain the existing terminal outcomes, including the started-before-first-write restart dead end. The public pending-upgrade refusal was checked by source and digest at `require_current_source` and its read-only caller. [Public upgrade](../../src/upms/upgrade.py#L410)

## Executions and bindings

Test commands ran serially under `nice -n 19` with `PYTHONPATH=src:.` and the configured `$R/.dev/env/bin/python -m tests` entry point. The focused and diagnostic invocations selected only methods in `tests.test_gateb_protocol`. Each execution log starts with the short commit, dirty-path count and the two source SHA-256 values. The final invocation used:

```bash
PYTHONPATH=src:. UPMS_GATEB_PROTOCOL_TABLE="$R/.dev/wip/i16c/r32/round10-reachable-final.tmp.md" \
  nice -n 19 "$R/.dev/env/bin/python" -m tests tests.test_gateb_protocol
```

| Run | Exact result | Log |
|---|---|---|
| Three directed tests, initial candidate | Ran 3 tests in 0.046s. `OK`. | [round10-focused-1.log](../../../../.dev/wip/i16c/r32/round10-focused-1.log) |
| First full model module | Ran 31 tests in 12.262s. `FAILED (failures=3)`. | [round10-protocol-1.log](../../../../.dev/wip/i16c/r32/round10-protocol-1.log) |
| Diagnostic matrix only, all three settings | Ran 1 test in 253.717s. `OK`. | [round10-diagnostic-1.log](../../../../.dev/wip/i16c/r32/round10-diagnostic-1.log) |
| Final full model module and table generation | Ran 32 tests in 1042.202s. `OK`. | [round10-protocol-final.log](../../../../.dev/wip/i16c/r32/round10-protocol-final.log) |

The first full module exposed three instances of the same missing classification in the test catalog, one per setting. A surviving changed directory makes the old rescission scope unprovable. The diagnostic run classified that existing hold before running the inherited incident schedule again. The final model further validates the exact owner disposition scope and phase barrier. The final harness restores the inherited incident schedule and adds exact witness-substitution, bad-tail and post-release re-registration cuts.

There were two executed model source digests, three harness digests and three fixed settings. The selection criterion was exact peer/trace attribution or crash-before equality alongside the inherited assertions. Diagnostic fixture changes followed observed failures. No dataset, split, held-out evaluation or learned parameter selection was involved. Historical implementation search before this turn was outside the execution count.

- `round10-protocol-1.log` recorded 64 caught counterfactual probes across 62 distinct altered-source digests.
- `round10-protocol-final.log` recorded 64 caught counterfactual probes across 62 distinct altered-source digests.

Together these record 128 probe executions across 124 distinct altered sources. These are falsification probes against known model changes.

| Bound artifact | SHA-256 |
|---|---|
| [gateb_protocol.py](../../src/upms/gateb_protocol.py) | `e53a98c046f6057ac986d2ccb2daebd5e164152088aec927480f24d2734ca1f6` |
| [test_gateb_protocol.py](../../tests/test_gateb_protocol.py) | `9c3f9bf1be00d0fa37a84941ee9ebf93c7068229b408ea8064a3ffe65174acd6` |
| [UPMS_Gate_B_Protocol_Model_Reachable_States_Round_10_2026-12-17.md](UPMS_Gate_B_Protocol_Model_Reachable_States_Round_10_2026-12-17.md) | `d226e64f9fcd74a168069959ce61b1154ed0de5cdabfcb999609a6a05c0ae664` |
| [upgrade.py](../../src/upms/upgrade.py) | `5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250` |
| [gateb_host.py](../../src/upms/gateb_host.py) | `7af3b3fa1d48143311598364de6371b0bfece8f7025dc42497b6489a102c7e92` |
| [test_gateb_host.py](../../tests/test_gateb_host.py) | `a536a93d7bca33d2edcf2310ad29164312b1bba817a26784052feac71d796151` |
| [upms-luks.sh](../../ops-draft/upms-luks.sh) | `0626b3b0dbe726fedeeb2580f828502adede0de09daa92f043622aa28eb4d43d` |
| [UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md) | `25520f52d27ec4102cc6c38f3824d9b08982664c974f8b523248c6da8a7573f8` |
| [UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md](UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md) | `c16eb4dcb3068302ddf0d37e93b38f7758ab67dc157dc316da60cd7af7a24dfd` |
| [UPMS_Migration_Contract_0_29_Gate_B_Sol_Review_2026-12-17.md](UPMS_Migration_Contract_0_29_Gate_B_Sol_Review_2026-12-17.md) | `840fbafca436dae921371ad66c1d06315bff1e33e41a78327d2071eff8e8eb41` |
| [UPMS_Gate_B_B0_D1_Operation_Contracts_2026-12-17.md](UPMS_Gate_B_B0_D1_Operation_Contracts_2026-12-17.md) | `77eff691391507b2bd5209ce9127b8832cd7f0c29d2b5d890c7ce35b6f0e0119` |
| [UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md](UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md) | `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661` |
| [UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md) | `e73755e849c827b628f19f00ba6fed65e803897701620d0c2078d33c2560f417` |
| [round10-focused-1.log](../../../../.dev/wip/i16c/r32/round10-focused-1.log) | `560708690d403de38a37cb933549f21b602d713213562bffa8f16444b382546c` |
| [round10-protocol-1.log](../../../../.dev/wip/i16c/r32/round10-protocol-1.log) | `615c74c2e7380b0c3551b55b01b3e3982fbbefe2305e7ee3a22c861b1ff99ce3` |
| [round10-diagnostic-1.log](../../../../.dev/wip/i16c/r32/round10-diagnostic-1.log) | `db676e34674e866af7d22d8d08ec66b9d068ddba8d64e6d08c97b0a299fd4e62` |
| [round10-protocol-final.log](../../../../.dev/wip/i16c/r32/round10-protocol-final.log) | `a7543f38b4de5f54b3f38209cb0b4a449dc26ea7e216e8b1fed2760c96e834f1` |
