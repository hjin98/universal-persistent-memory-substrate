# UPMS Gate B round 11 model evidence

17 December 2026 · Codex, OpenAI family, GPT-6.2 Sol assignment · SSDP 7.2.1 · D4 model candidate for independent review. Base `c104baa20bb57f649759a4e5699e45cba3a02850`. The baseline model and harness are the reviewed Round 10b pair at `5cf9575`. OD-3 binds Gate B 0.28 under ratified D3 0.3 and D4 0.77. The round 11 brief authorizes a model repair and evidence. Binding this revision still requires cross-family review and owner ratification. [OD-3](UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md) · [D3 ratification](UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md) · [Round 10b baseline](UPMS_Gate_B_Round_10_Evidence_2026-12-17.md#round-10b-repairs)

## Findings, repairs and proposed 0.31 readings

| Finding | Executable change and disposition | Proposed 0.31 reading |
|---|---|---|
| A synced START or selection could be lost before the first peer projection | The supervisor first publishes the canonical prospective record in the authority document. Its kind, attempt, data and previous ledger digest fix the record. START data bind the verified image. Selection data bind the decision value, selected role, predecessor phase and proof. The following append copies that exact record. A matching authority projection atomically supersedes the intent with the phase digest. | In §B6.2–B6.3, make the intent and authority projection fields of the same atomically replaced authority document. The authority is already a supervisor-written phase witness independent of the supervisor ledger document. This adds no store, leaves the journal order intact and avoids a separate clearing window. Sync intent before starting the ledger effect. Keep the synced START and selection boundaries in M4/M7 and ratified §B6.3. Treat the earlier durable intent as fixing the same decision conservatively. |
| A missing append is ambiguous when its intent survives | An exact prefix with current fences, readiness, allocation and matching proof permits only the intended append. A policy witness can proceed through its independent chain and guard. A changed prefix holds with `phase_intent_prefix_unproved`. Missing current proof holds with `phase_intent_revalidation_required`. The model checks the proof again at append use. The target observation can add its own hold. | Do not discard, replace or rescind a surviving decision intent on the strength of the pre-append view. Reacquire exclusion and current evidence. The selection proof digest must still identify the exact proof bound by the intent. A producer unable to establish that identity holds. The START proof revalidates the image already bound by the intent and ledger prefix. |
| An authority rollback can lose the intent while the raw append survives | A raw START or selection with predecessor authority and no intent holds with `phase_intent_missing_after_append`. After authority projects, the existing authority digest witnesses the phase and the journal and settlement complete in their existing order. A genuine pre-intent crash with positive no-write evidence still admits the independent no-write selection path. | Distinguish intent loss from normal projection by reading the complete authority record. The raw ledger row fixes the outcome even if the authority restore leaves the predecessor projection. |
| An empty result could stand for an unobserved first write | An available `migration_writes` enumerates observed attempts with a write. An explicit empty tuple means positively verified absence in the observed scope. An unavailable observation is `None`, including the initial default. It holds with `migration_write_observation_unknown` when current write authorization is absent. A present effect with lost authorization still holds with `migration_write_without_authorization`. With the write row surviving, progress relies on that row and the existing independent result checks. The pure model has no target-write effect. | B-0c must bind exact attempt, pinned target, first-write boundary and lifetime under exclusion. Supply a complete observation only with positive evidence of absence for relevant targets outside the reported present set. Treat ambiguous write or read outcomes as unknown, and preserve Gate A's separate no-write and original-admissibility proofs. This model supplies no permission to issue or repeat SQL. |
| Round 10b restart check covered only the disappearing scratch observation | Sealed, `.partial` and working sites remain observable across restart and hold with `capture_residue_without_authorization`, with all commands refused. At the scratch site the entire restarted endpoint equals the restarted pre-reader baseline. The inherited disposition assertions confirm that each of the three owner commands binds its own retired generation, leaves the successor intact and keeps serving fenced. | An old ephemeral mapping becoming unavailable supplies a disposition route under the existing owner rules. Persistent residue survives the modeled restart and keeps the hold. No erasure implication follows. |
| The joint test name implied that the injector proves co-observation | Renamed and commented the test. It changes both chains and checks both tails and the effect of supplying a single snapshot pair. A valid pair's co-observation is supplied by the environment. | Require one atomic document for both chains and tails in §B6.2. A pair of independently valid prefixes alone does not prove a shared document version. |
| Owner admission was outside the Round 10b refusal assertion | Every classified rollback hold now probes all scoped supervisor and owner commands through `begin` with their respective locks. The focused rollback after re-registration exposed a real admission gap in the model. A surviving nonce on a changed role could let `AUTHORIZE_REREGISTER` reauthorize that role after its exact registration row disappeared. Both owner authorization and the supervisor plan now require empty nonce paths on changed roles without a surviving capture covering that replacement. The existing rollback diagnosis stays `directory_continuity_unproved`. | Read 0.28 §B1.4's empty paths at first intent together with its orphan-residue rule. Fresh authorization cannot absorb nonce bytes for a changed role whose exact capture was lost. Same-object OD-7 continuation with a surviving capture and exact later intent still follows its own rule. |

The authority choice, exact selected-proof identity check, tri-state representation and re-registration refusal are D4 model concretizations proposed here. The harness catalogs 55 evidence-loss reasons and five terminal reasons, up from 51 and five in Round 10b. It binds compatible causes for all four new evidence-loss reasons. The record encoding is unchanged. The public upgrade uses a read-only source connection and rejects a pending migration with `recovery_profile_unavailable` in its existing check. That entry point, host checks, owner tool revision 7 and all bound documents are outside this candidate diff. [Model](../../src/upms/gateb_protocol.py) · [Harness](../../tests/test_gateb_protocol.py) · [Public upgrade source check](../../src/upms/upgrade.py) · [0.30 review](UPMS_Migration_Contract_0_30_Gate_B_Sol_Review_2026-12-17.md) · [Disposition](UPMS_Migration_Contract_0_30_Gate_B_Disposition_2026-12-17.md)

## Sweep design

The generated table records the owner-selected `restore_via_tool` profile with OD-7. The two comparators hold on interrupted persistent registration, using `restore_via_tool` and `untracked` respectively. The principal matrix restores every earlier document on the retained predecessor path, holding other stores fixed. It checks each compatible peer/trace hold and ordinary, supervisor and owner refusal there. Every other cut must converge to the entire actual crash-before state after acyclic reconciliation. The existing endpoint sweep keeps ten explicit/environment edges and 64 automatic effects as bounds, and the principal still checks all 24 scratch-role and image-disposition orders.

For each of the four decision kinds the harness pairs the pre-append intent state with the raw append state. Immediate ledger rollback at the raw append returns the exact pending state. Both the direct process crash after intent and the crash after restoring that ledger prefix must resume with exactly the fixed record. The refusal probe exercises all explicit commands, including START and the three selections. Rewinding the authority immediately after the raw append holds. Older ledger cuts with the intent still present also run through the principal matrix. The focused test separately withdraws the append proof and changes the ledger tail, checking both holds and append-use refusal. The capture and positive-write sweeps retain the Round 10b two-sided authorizer oracle. The unknown observation additionally checks every uncut principal state and pairs each state carrying WRITE with every earlier ledger document. Four policy orders remain at eligible ordinals 0, 200, 400 and so on, where an active enrollment and at least one mapped scratch define eligibility. These overlays are independent runs on the respective observations.

## Counts and comparison with Round 10b

Each cell in the first table is the Round 11 count followed by its signed difference from Round 10b. The exit counts are visits or keys as indicated. Elapsed values are seconds for the Round 11 profile sweep.

| Measure | Tool · OD-7 | Tool · hold | Untracked · hold |
|---|---:|---:|---:|
| command probes | 2,781,067 (+16,561) | 2,777,723 (+16,561) | 2,865,351 (+17,321) |
| command attestation omissions | 25,408 (-78) | 24,694 (-78) | 25,196 (+4) |
| endpoints with bounded exit | 34,456 (+266) | 34,088 (+266) | 34,354 (+276) |
| longest exit in explicit/environment edges | 6 (+0) | 6 (+0) | 6 (+0) |
| depth-1 endpoints | 21,372 (-124) | 21,160 (-124) | 21,362 (-102) |
| incident commands admitted | 30,413 (-76) | 29,637 (-76) | 30,267 (+8) |
| incident traces | 154,326 (+1,053) | 154,130 (+1,053) | 148,926 (+1,019) |
| depth-2 endpoints | 131,435 (+1,145) | 131,559 (+1,145) | 127,317 (+1,103) |
| incident recovery visits | 405,472 (+1,667) | 392,482 (+1,589) | 389,034 (+1,615) |
| first-command suffix traces | 10,219 (-138) | 10,023 (-138) | 10,227 (-116) |
| continuation attestation omissions | 5,120 (+80) | 5,060 (+80) | 5,060 (+80) |
| principal restart placements | 11,805 (+14) | 11,805 (+14) | 11,805 (+14) |
| lone ledger rollback placements | 360,131 (+279) | 360,131 (+279) | 360,131 (+279) |
| other process crash placements | 58 (+0) | 58 (+0) | 58 (+0) |
| process crashes losing sync knowledge | 36 (+0) | 36 (+0) | 36 (+0) |
| principal states | 11,805 (+14) | 11,805 (+14) | 11,805 (+14) |
| role orders with image placement | 24 (+0) | 24 (+0) | 24 (+0) |
| endpoint/depth/cause tuples including principal | 152,807 (+1,021) | 152,719 (+1,021) | 148,679 (+1,001) |
| distinct endpoint/cause pairs including principal | 150,506 (+1,015) | 150,410 (+1,015) | 146,346 (+971) |
| Profile elapsed, s | 552.433 (+107.122) | 578.473 (+115.701) | 591.846 (+109.550) |
| Direct restart or interruption terminal outcomes | 480 (+0) | 572 (+0) | 572 (+0) |
| Restart or interruption terminal exit targets | 736 (+2) | 828 (+2) | 828 (+2) |
| Evidence-loss exemption visits | 109,523 (+681) | 109,517 (+681) | 111,747 (+695) |
| Terminal exemption visits | 10,312 (+84) | 10,812 (+84) | 2,870 (+0) |

### Rollback outcomes

| Population | Cuts | Δ vs 10b | Peer-detected | Trace-detected | Crash-equivalent | Unclassified |
|---|---:|---:|---:|---:|---:|---:|
| Principal rollback · Tool · OD-7 | 360,131 | +279 | 351,403 (+472) | 2,990 (-159) | 5,738 (-34) | 0 |
| Principal rollback · Tool · hold | 360,131 | +279 | 351,403 (+472) | 2,990 (-159) | 5,738 (-34) | 0 |
| Principal rollback · Untracked · hold | 360,131 | +279 | 351,403 (+472) | 2,990 (-159) | 5,738 (-34) | 0 |
| Injected observation and policy rollback · Tool · OD-7 | 474,676 | +133,656 | 252,940 (+130,984) | 215,764 (+856) | 5,972 (+1,816) | 0 |
| Injected observation and policy rollback · Tool · hold | 474,676 | +133,656 | 252,940 (+130,984) | 215,764 (+856) | 5,972 (+1,816) | 0 |
| Injected observation and policy rollback · Untracked · hold | 474,676 | +133,656 | 252,940 (+130,984) | 215,764 (+856) | 5,972 (+1,816) | 0 |

The following injected-sweep breakdown applies independently to each setting. Each policy order sampled 58 of 11,562 eligible states.

| Observation or order | Uncut observations | Cuts | Peer-detected | Trace-detected | Crash-equivalent |
|---|---:|---:|---:|---:|---:|
| .partial | 1,746 (+10) | 50,477 (+211) | 17,590 | 32,323 | 564 |
| sealed | 1,746 (+10) | 50,477 (+211) | 17,590 | 32,323 | 564 |
| working | 1,746 (+10) | 50,477 (+211) | 17,590 | 32,323 | 564 |
| scratch:decompress | 1,746 (+10) | 50,477 (+211) | 17,590 | 32,323 | 564 |
| target write | 3,840 (+4) | 132,728 (+96) | 44,434 | 86,436 | 1,858 |
| unknown target write | 11,805 (+11,805) | 132,728 (+132,728) | 130,834 | 36 | 1,858 |
| supervisor-first | 58 (+0) | 1,799 (-3) | 1,799 | 0 | 0 |
| owner-first | 58 (+0) | 1,799 (-3) | 1,799 | 0 | 0 |
| mixed | 58 (+0) | 1,857 (-3) | 1,857 | 0 | 0 |
| repeated | 58 (+0) | 1,857 (-3) | 1,857 | 0 | 0 |

- sealed produced 32,301 exact `capture_residue_without_authorization` holds per setting.
- target write produced 86,400 exact `migration_write_without_authorization` holds per setting.
- unknown target write produced 86,400 exact `migration_write_observation_unknown` holds per setting.

### Immediate intent and raw-append cuts

The ledger cut is already included in the principal rollback matrix. The explicit crash and authority cuts are supplemental. Each row applies independently to all three settings.

| Fixed decision | Crash after intent, same append | Ledger cut, same append | Authority cut, held | Contrary decision admissions |
|---|---:|---:|---:|---:|
| migration_started | 2 | 2 | 2 | 0 |
| proved_no_write_and_original_admissible | 8 | 8 | 8 | 0 |
| proved_forward_success | 2 | 2 | 2 | 0 |
| proved_synced_exchange_guard_and_credentials | 2 | 2 | 2 | 0 |

### Why the counts moved

- The principal has 14 additional states per setting, one for each intent. The eight no-write selections, two STARTs, two forward selections and two corrected selections give the row crosswalk below. Collapsing the intent edge in the owner-selected graph maps the other 11,791 states one-to-one to Round 10b, with matching decision, reason and serving fields. The 14 raw-append rows have changed rollback summaries. The 24 role and image-position schedules and the longest observed exit of six explicit/environment edges are preserved.
- The new intent rows carry 279 earlier-document pairs. A rollback of an older document with the latest intent still present now holds on the exact prior-ledger-tail mismatch. The matrix recorded 558 such holds per setting across both the intent rows and raw append rows. At the raw rows that moves 193 cuts from the former trace or crash-equivalent classifications to peer-detected holds. The remaining older cuts in those rows were already peer-detected. Each immediate raw-append cut continues to have full crash-before equality, with both executions now fixed to the same pending record.
- Each capture overlay has ten additional eligible states and 211 additional cuts owing to intents during the capture authorization lifetime. The positive-write overlay has four additional eligible states and 96 additional cuts from the forward and corrected selection intents. The new unknown overlay adds 11,805 uncut observations and 132,728 rollback cuts. Cuts holding on unknown are counted in the matrix's non-trace hold bucket, called peer-detected in the table. They report unavailable absence evidence.
- The policy sampler still chooses 58 states per setting at the same eligible ordinals. All 14 intent states are eligible. The inserted states change which ledger prefixes those ordinals sample, giving three fewer cuts per order and 7,312 exact receipt-loss holds overall, down from 7,324.
- The new nodes are included in the inherited field-loss, restore, incident, command-suffix and restart schedules. An admitted decision at a settled prefix now creates a pending node whose subsequent append and projection are automatic. This changes the deduplicated recovery endpoints and their command sets even when the resumed decision reaches the same prior endpoint. Those two effects account for the changes to incident traces, recovery visits, depth-1 and depth-2 endpoints, endpoint/cause totals, admitted commands, command probes, missing-command-proof probes and hold/exit visits. The owner-selected incident groups increased from 446 to 451. Continuation omissions increased by 80 per setting because the four distinct append contexts each exercise all 20 check omissions.
- In each tracked-restore setting, the added restore placements account for 56 further `owner_restore_pending_provenance` visits and 28 further `restore_history_missing` visits, the full increase in terminal exemptions. The untracked setting takes its existing modeled restore branches, which accounts for its different incident and command-count changes.
- Restarts are placed at all 14 additional principal observations. At the two pending START observations they reach the same `started_recovery_path_unproved` targets as restarts at the raw START rows after exact scratch disposition. This adds two visits to that terminal exit target per setting, from 14 to 16. Direct clean terminal outcomes, other clean terminal targets, registration-prefix and descriptor-sync crash placements are preserved.
- Runtime covers the additional unknown rollback product and owner-command checks on held cuts, alongside the new incident states and proof omissions. The profile elapsed values are measurements of these runs under `nice -n 19` and include scheduler variation.

### Owner-selected intent rows

The generated table labels each intent edge with the requested action. This crosswalk pairs each intent and its raw append.

| Fixed decision | Intent row → raw append row |
|---|---|
| START | 111 → 118, 151 → 174 |
| No-write original | 99 → 103, 101 → 105, 107 → 113, 112 → 119, 116 → 124, 122 → 133, 135 → 153, 152 → 175 |
| Forward original | 216 → 255, 374 → 426 |
| Corrected stage | 451 → 506, 651 → 711 |

## Per-operation lone-rollback table

The matrix rows concern the model and the supplied observations. Physical operations name the producer boundary. `Crash-equivalent` denotes whole-state equality after acyclic reconciliation with a crash before the actual lost append.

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
| Capture launch, sealed publication, partial publication, working copy and decompression staging | `prepared_settled`, `inventory`, `reader_authorized`. Trace-detected whenever one of these is lost and a bound capture path survives. Losing the image attestation alone permits crash-equivalence while the reader and copy authority survives. | Capture trace sweep and `test_lone_rollback_external_traces`. Fixtures supply presence, including an incomplete partial. Real path discovery, qualified reader lifetime, pressure and storage faults remain owed. A scratch root becomes unobservable on restart and still requires the existing owner disposition. |
| `publish_phase_intent` and raw START append | Synced authority intent binds exact `migration_started`, prior ledger tail and verified image. An immediate loss of only the ledger append or a crash after intent permits the same append with current proof. Older lost prefixes hold on the intent. With a raw append and lost authority intent, the surviving row fences. | All settings, START crash and paired ledger and authority cuts. The exact-tail and missing-proof probes exercise the new reasons. |
| `project_migration_started_authority`, `project_migration_started_journal` | Authority replaces the matching intent with the START digest. A surviving projection detects ledger rollback after this replacement. Reconciliation proceeds to the matching journal and settlement while proof and fencing hold. | Matrix at both started projections. |
| First migration write at the target | `migration_write` plus settled start. An effect surviving loss of authorization is trace-detected. A valid earlier document admits the usual crash-before continuation only with positive absence and otherwise adequate proof. An unknown observation with the write authorization missing holds. | Independent positive and unknown observation sweeps and focused checks. B-0c supplies the real boundary and proof. |
| `project_retained_original_intent` | `retain_original`. Peer-detected by surviving retained intent. Crash-equivalent for reconstructible settlement with exact intent, before any physical move. | Matrix at `project_retained_original_intent` and `settle_retained_original_intent`. |
| Corrected slot move `environment/observed_slot_move` | Settled retention and Gate C's independent exact prebinding. Trace-detected by swapped observed locations if the compatible window disappears. Loss of only the later `exchange` attestation is crash-equivalent to the fenced moved window. | Matrix before and after move and attestation. See also `test_reregistration_exchange_and_restore`. Gate C performs and verifies the real move. |
| `publish_phase_intent` and raw selection append | Synced authority intent binds exact selection value, selected role, predecessor phase, proof and ledger tail. With the immediately preceding ledger, the decision persists and only the same record can be appended. A lost intent with its raw record surviving holds. | All three selection kinds across all settings, paired crash, ledger rollback and authority rollback. |
| `project_selected_authority`, `project_selected_journal` | Authority replaces its matching intent with the selection digest. The authority or journal that survives a rollback fences the selection. | Matrix at both selection projections on all three selection paths. |
| Physical scratch paths removed and parents synced | Settled selection plus actual children/path exclusion. The model records an observed removal. A cut losing selection after projections is peer-detected. A cut losing only the removal fact, before request effects, has the same measured-absence/resync path if the producer can prove it. | Matrix at `verify_scratch_path_removal` and `publish_retirement_request`. Physical checked absence and parent sync require W30. |
| `publish_retirement_request` | `retirement_request` and exact removal. Peer-detected by the surviving request binding. | Matrix at `publish_retirement_request`. |
| `withdraw_retirement_readiness`, `begin_owner_close`, `close_requested_mapping`, `record_request_completion` | Exact request, then owner intent and attribution. Peer-detected by the independently retained request or completion. | Matrix at all four edges. `test_lone_rollback_owner_scratch_records` cuts back after request unlink too. |
| `reserve_generation`, `record_open_intent`, `open_mapping`, `publish_generation`, `publish_readiness` | In the retirement branch these depend on the request and exact completion. Peer-detected even after acknowledgement/unlink via the completion. In the boot branch generation and intent stores are independently authoritative. | Matrix at all five successor edges. Existing host-restart placements exercise the separately authorized boot branch. Real open/readiness needs owner qualification. |
| `remove_acknowledged_request` | `retirement_ack` or exact projected owner disposition. Peer-detected when a completion survives absence of the still-required request. Disposition-row loss alone can replay the exact owner tuple before recognizing request removal. | Matrix at `remove_acknowledged_request`. `test_lone_rollback_owner_scratch_records` exercises retained owner disposition and row replay. |
| `owner_disposes_unavailable_scratch` | Exact prepared scope, active settled barrier and any named request/removal. Peer-detected by surviving owner disposition missing a required scope record. | `test_lone_rollback_owner_scratch_records`, both request-backed and missing-settlement cuts. |
| `project_supervisor_policy_incident`, `persist_generation_taint`, `clear_policy_guard`, `finish_policy_invalidation` | Exact `policy_taint_observed`. Peer-detected by owner projection or guard-clear receipt, or a newly tainted generation without any surviving witness. Before the owner effect, loss of the witness alone is crash-equivalent, with owner-first samples still available for replay. | Policy sweep crosses completed projection receipts with earlier documents. `test_lone_rollback_policy_receipts` covers both incident orders and repeated same-scope incidents. `test_supervisor_records_before_owner_projection` and `test_taint_suffix_commands_and_two_restarts` cover intermediate prefixes. |
| Physical image disposition and terminal accounting | Settled selection for disposition, settled seal for accounting. Peer-detected if the phase is lost after its projection. Loss of a later fact alone is crash-equivalent in the model. Physical idempotent evidence requires the exact authorized removal or an authenticated same-attempt mirror/readonly projection and remains conditional. | Matrix at `verify_image_disposition`, `seal` and `verify_terminal_accounting`. No physical unlink, mirror or credential effect was exercised. OD-5 and Gate C control the real operations. |
| `project_sealed_authority`, `project_sealed_journal` | `sealed`. Peer-detected from surviving seal authority and journal. | Matrix at both seal projections. |
| `project_released_authority` | `released`. Peer-detected by the surviving release authority. | Matrix at `project_released_authority`. |
| `clear_released_journal`, `clear_released_stage_marker` | `released_settled`. Peer-detected by the exact release projection or missing pre-settlement fence. | Matrix at both cleanup operations, with explicit admission comparison. |
| `authorize_re_registration` and subsequent nonce effects | Require exact release, selected allocation and empty nonce paths on changed roles for a fresh plan. A lost re-registration binding holds on the changed allocation or lost nonce intent. Owner authorization and supervisor planning refuse a changed role with surviving nonce residue and no matching capture. | Matrix covers the earlier release barrier. `test_post_release_nonce_continuation` covers fresh approval, valid continuation and the focused rollback at visible nonce publication. |
| `mark_enrollment_terminal` | `de_enrolled`. Peer-detected by the terminal owner line. Before the owner effect, the loss is crash-equivalent. | Matrix at `de_enrollment` and `mark_enrollment_terminal`. |


The authorization-only appends affect the chains. The pending first owner line and restore event precede their dependent effects, as do owner-first policy guard changes. Unbound taint disposition uses the retired generation, witnessed taint and its independent attempt-zero tuple. A surviving taint or policy receipt reveals loss of its witness. Ordinary admission and completion re-report are reads.

## Remaining authority and qualification

The model closes the 0.30 OD-9 counterexample under the single-document fault assumption. No replacement durability boundary at the peer projection is needed. **Possible SERIOUS CHALLENGE carried forward, real first-write producer at §§B6.2–B6.3 and the B-0 WRITE row.** The producer and its review must establish positive absence at the pinned target across interrupted writes or supply a separately authorized durable observation. A registry read alone does not establish it. Round 11 exercises the model hold and grants no producer qualification. The real capture probes, delegated cgroup containment and last-use proof from the 0.30 disposition, storage and sync qualification, OD-2, OD-5, the open §B9 items and Gate C remain separately owned. [0.30 review](UPMS_Migration_Contract_0_30_Gate_B_Sol_Review_2026-12-17.md) · [B-0 WRITE](UPMS_Gate_B_B0_D1_Operation_Contracts_2026-12-17.md#explicit-supervisor-actions) · [OD-3 limits](UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md#what-is-not-ratified-or-settled)

**Realized evidence envelope.** This is finite executable Gate B evidence. Material findings cover loss of irrevocable-decision evidence, unavailable first-write observation, restart and copy-disposition scope, and owner re-registration admission. The sweeps use synthetic readouts and typed model effects with the co-observed one-document rollback assumption. The tested set includes the principal one-attempt paths, the focused re-registration and second-preparation paths, and the inherited bounded incidents. The full cross-product of incidents and follow-on histories, repeated or simultaneous rollback, real adapter observations, atomicity and fsync behavior, actual media or SQL writes, host/owner tool operation, credentials, capacity, performance qualification and Gate C execution were outside these runs. No agent was delegated. The evidence relies on migration lifecycle and D4 model authority. No consequential judgment uses accepted D1 theory–evidence or D2 retrieval authority, so a recorded-tension search against those definitions was outside scope.

## Executions and bindings

The four invocations ran serially using `PYTHONPATH=src:.`, `nice -n 19`, and `$R/.dev/env/bin/python -m tests`. The full invocations named `tests.test_gateb_protocol` and set `UPMS_GATEB_PROTOCOL_TABLE` to separate disposable files.
The two focused invocations named `test_phase_intent_exact_tail_and_current_proof`, `test_first_write_unknown_and_positive_absence`, `test_lone_rollback_hold_owner_admission_after_restart`, `test_no_write_boundary_round4_state_307` and `test_counterfactuals` within `tests.test_gateb_protocol.TestGateBProtocol`. Each log header records `c104baa`, two dirty paths and the executable digests at entry. The generated table is from the final run.

| Run | Exact result | Log |
|---|---|---|
| Focused first | `Ran 5 tests in 0.229s` · `FAILED (failures=1)` | [round11-focused-first.log](../../../../.dev/wip/i16c/r34/round11-focused-first.log) |
| Focused after owner refusal repair | `Ran 5 tests in 3.478s` · `OK` | [round11-focused-second.log](../../../../.dev/wip/i16c/r34/round11-focused-second.log) |
| Full module, preliminary digests | Interrupted at owner-selected row 10,191 with exit 130. No final test result. | [round11-full-1.log](../../../../.dev/wip/i16c/r34/round11-full-1.log) |
| Full module, final digests and table | `Ran 36 tests in 1728.308s` · `OK` | [round11-full-2.log](../../../../.dev/wip/i16c/r34/round11-full-2.log) |

| Artifact | SHA-256 |
|---|---|
| [gateb_protocol.py](../../src/upms/gateb_protocol.py) | `a48da25a1d3f27f340ddb9d4c0c7532afb6ff45e154b9434fb5899d515bdbfe8` |
| [test_gateb_protocol.py](../../tests/test_gateb_protocol.py) | `02c1a8a5a732e0706b0174b327378a035b3b7755872220456cc90214ff3eb81a` |
| [UPMS_Gate_B_Protocol_Model_Reachable_States_Round_11_2026-12-17.md](UPMS_Gate_B_Protocol_Model_Reachable_States_Round_11_2026-12-17.md) | `e370fcd960f3683dd9d1891af3e07b0c16b0b460333945ac3e4f60f96b11cea5` |
| [UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md](UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md) | `c16eb4dcb3068302ddf0d37e93b38f7758ab67dc157dc316da60cd7af7a24dfd` |
| [UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md](UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md) | `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661` |
| [UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md) | `e73755e849c827b628f19f00ba6fed65e803897701620d0c2078d33c2560f417` |
| [UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md) | `25520f52d27ec4102cc6c38f3824d9b08982664c974f8b523248c6da8a7573f8` |
| [UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_30_Gate_B_Allocations.md](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_30_Gate_B_Allocations.md) | `13f966994800a1591c12311f67159312d3958bc22c1386f459da2b2403579f09` |
| [UPMS_Migration_Contract_0_30_Gate_B_Sol_Review_2026-12-17.md](UPMS_Migration_Contract_0_30_Gate_B_Sol_Review_2026-12-17.md) | `606e07517d37a0dc3f5f8ca37ffa1c98259a7bc37a9901c79d98300eca590280` |
| [UPMS_Migration_Contract_0_30_Gate_B_Disposition_2026-12-17.md](UPMS_Migration_Contract_0_30_Gate_B_Disposition_2026-12-17.md) | `9b2b90f6abc33548ab1d47043a7bc044c370cabac2efda4b84cce3ee8d7bfa4c` |
| [UPMS_Gate_B_Round_10b_Claude_Repair_Check_2026-12-17.md](UPMS_Gate_B_Round_10b_Claude_Repair_Check_2026-12-17.md) | `42eeb900fd1c1179ae0844368612f2233292c7c4cc667333f7c5b7e95331b97d` |
| [UPMS_Gate_B_Round_10_Evidence_2026-12-17.md](UPMS_Gate_B_Round_10_Evidence_2026-12-17.md) | `e291898c132d3e7d216009a2fac2794433c730e81e9512b144dc0061fd51b72f` |
| [UPMS_Gate_B_Protocol_Model_Reachable_States_Round_10_2026-12-17.md](UPMS_Gate_B_Protocol_Model_Reachable_States_Round_10_2026-12-17.md) | `83e6f26dd45449ef65e0f25e13ebd93fc96f4805ee4d203d34b5b323e37154df` |
| [UPMS_Gate_B_B0_D1_Operation_Contracts_2026-12-17.md](UPMS_Gate_B_B0_D1_Operation_Contracts_2026-12-17.md) | `77eff691391507b2bd5209ce9127b8832cd7f0c29d2b5d890c7ce35b6f0e0119` |
| [upms-luks.sh](../../ops-draft/upms-luks.sh) | `0626b3b0dbe726fedeeb2580f828502adede0de09daa92f043622aa28eb4d43d` |
| [gateb_host.py](../../src/upms/gateb_host.py) | `7af3b3fa1d48143311598364de6371b0bfece8f7025dc42497b6489a102c7e92` |
| [test_gateb_host.py](../../tests/test_gateb_host.py) | `a536a93d7bca33d2edcf2310ad29164312b1bba817a26784052feac71d796151` |
| [upgrade.py](../../src/upms/upgrade.py) | `5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250` |
| [round11-focused-first.log](../../../../.dev/wip/i16c/r34/round11-focused-first.log) | `c5c6c0b5efa865a228bb117d776d0531cbf51bb7d35f07090e2acdc343130232` |
| [round11-focused-second.log](../../../../.dev/wip/i16c/r34/round11-focused-second.log) | `6e18f9d11ce69dc3f630bc20a2b06decb8c4fc7d8cacfd732e457cb7835e2730` |
| [round11-full-1.log](../../../../.dev/wip/i16c/r34/round11-full-1.log) | `0bea12ce65da25557892498ed25dbfec1ca65a4934177e121e5d896df0181f9d` |
| [round11-full-2.log](../../../../.dev/wip/i16c/r34/round11-full-2.log) | `361560b73ceed1aa886248e1168bd08ae3fe83a5279f73ee99526f6ad583f5e7` |

The Round 10b code/test baseline digests were `0110fce9ed6bb181cc567f6754c5e8cf2679c09e487d18ec2c564f745b936423` and `e69cae1ac1a51571ed7f67a7ea5962e08f02018b7b8a2fc3fff696b7a40d1701`.

**Variant disclosure.** Three executed round 11 model digests and three harness digests form one lineage from Round 10b. The first focused run exposed owner re-authorization over nonce residue. The repaired digest passed the repeated focused run and began the first full sweep. The final digest removed a duplicate cache wrapper, restricted intent clearing to its matching projected record and reused the existing explicit-command refusal reason. The final harness labeled the published option and checked each pending option's missing proofs separately. The interrupted sweep is not part of the final counts. Selection used the same fail-closed, exact-record, trace, equality and bounded exit oracles on reused deterministic fixtures. Each completed mutation pass exercised the same 64 inherited source perturbations (62 distinct changed-source digests per source base, 124 across the two bases). The repeated focused and preliminary full mutation runs use the same first mutation base. The three profile settings and the policy sampling rule were fixed before execution. No learned model, parameter search, preprocessing variant, dataset or held-out split was involved. Earlier development history is outside this execution count.

## Round 11b repairs

17 December 2026 · Codex, OpenAI family · SSDP 7.2.1 · D4 candidate. The starting checkout was clean at `748f3c6` with the same model, tests and table digests Claude reviewed on `c104baa`. Round 11b is an uncommitted delta on that reviewed checkout. OD-3 binds 0.28 (SHA-256 `25520f52d27ec4102cc6c38f3824d9b08982664c974f8b523248c6da8a7573f8`) and the Round 9 model. These repairs still require a model rebind. [Round 11 review](UPMS_Gate_B_Round_11_Claude_Review_2026-12-17.md) · [OD-3](UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md)

| Finding | Repair and executable discriminator |
|---|---|
| Medium-1 · first-write observation scope | Unknown holds at settled PREPARED, at STARTED without a WRITE row and while the authority carries a pending START or selection intent. A raw START is in scope. A raw selection remains in scope until its authority projection atomically supersedes the intent. In the absence of a pending intent, WRITE takes STARTED out of this hold's scope. A positive write observation still needs trace authorization. The empty observation is the explicit proof of absence in the tested target scope. |
| Host replay · `durable_state_unverified` at `AUTHORIZE` | The real initializer defaults to `None`. At owner authorization there is no attempt or pinned target, which explains the round 11 failure. The test still uses that default at `AUTHORIZE`, `ENROLL` and the initial `PREPARE` command. Its synthetic model observation supplies `()` after PREPARE captures the target and before ABANDON tests its absence. Existing assertions and stub operations are preserved. |
| Low-2 · guard discrimination | A well-scoped selection attestation with a different digest holds at reconciliation and at use of a plan made with the matching digest. After a host restart a bound owner disposition is admissible in the control observation before intent, and is refused when intent survives. An older non-immediate ledger prefix and a raw selection with the authority rolled back discriminate the two intent holds. Both temporary and final surviving nonce bytes prevent fresh re-registration after the exact replacement binding rolls back, at both owner and supervisor admission. |
| Low-4 · cuts beyond the principal schedule | Cut every distinct pending observation reaching append in each of the existing incident and first-command suffix sweeps. Classify the immediate ledger rollback and process crash against the exact fixed record. Classify authority rollback against the dedicated hold. The pending-window refusal probe allows the preexisting attempt-0 `RESOLVE_UNBOUND` exception in the additional sweeps. A focused second-attempt path following a no-write release covers all four decisions, for 12 additional cuts. |

**Proposed readings for 0.31.** At §§B6.2–B6.3, apply the unknown-observation fence where absence must be established and through the pending intent window. Before PREPARE pins the target and while PREPARED projections settle, use their own admission and reconciliation checks. After the intent is superseded, use the durable phase and its ordinary proofs. Preserve Gate A's independent no-write and original-admissibility attestations and the positive trace authorization check. Treat the synthetic host observation as a fixture input supplied at target capture. The B-0c producer still needs to show exact observation scope and lifetime under exclusion. Low-3's restart window at intent publication remains a proposed specification reading. [0.28 §§B1.4 and B6](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md) · [B-0 WRITE](UPMS_Gate_B_B0_D1_Operation_Contracts_2026-12-17.md#explicit-supervisor-actions) · [0.30 disposition](UPMS_Migration_Contract_0_30_Gate_B_Disposition_2026-12-17.md)

### Principal comparison and supplemental cuts

The owner-selected principal table matches Round 11 in all 11,805 state IDs, parents, edges, decisions, reasons, serving results, incident group references and rollback summaries under the explicit-absence fixture. Under the unknown overlay, 7,855 rows change reason, 7,662 change outcome, and 194 change serving from false to true. Serving resumes in the two enrolled/no-current-attempt rows 3 and 9 and in 192 fully released no-write rows. In 7,847 rows the old global hold gives way to the phase's own decision. Those include pre-attempt authorization and preparation, and post-selection scratch, seal, release and terminal work. Row 0 and 192 terminal rows still hold for their own reasons. The eight new holds are the pending forward and corrected intent rows 216, 374, 451 and 651 and their raw appends 255, 426, 506 and 711. Their WRITE rows survive, and the authority still carries the decision intent. The table records exact row ranges for each before/after triple. [Reachable-state comparison](UPMS_Gate_B_Protocol_Model_Reachable_States_Round_11_2026-12-17.md#round-11b-repairs)

Each profile retained all 132,728 unknown-observation rollback placements. Round 11 recorded 130,834 peer-detected, 36 trace-detected and 1,858 crash-equivalent. Round 11b recorded 130,746 peer-detected, 128 trace-detected and 1,854 crash-equivalent. The exact unknown hold occurred 69,172 times per profile, down from 86,400. The standalone positive-write and capture overlay counts, inherited incident and exit counts and clean restart terminal counts match Round 11. [Protocol log](../../../../.dev/wip/i16c/r35/round11b-protocol-1.log)

| Population | Principal cuts | Incident cuts | First-command suffix cuts | Sweep seconds |
|---|---:|---:|---:|---:|
| Tool · OD-7 | 42 | 84 | 312 | 552.025 |
| Tool · hold | 42 | 84 | 96 | 570.558 |
| Untracked · hold | 42 | 84 | 138 | 587.236 |

All three cuts ran for each distinct append-ready state within each population. The three profiles add 798 incident and suffix cuts to the 126 principal checks. The focused post-release attempt adds 12 cuts, bringing the supplemental total to 810. Both process-crash and immediate ledger cuts completed the identical record. Authority cuts held with `phase_intent_missing_after_append`. [Protocol log](../../../../.dev/wip/i16c/r35/round11b-protocol-1.log)

### Guard counterfactuals

| Fault injected into the model | Intended focused test | Discriminator |
|---|---|---|
| Accept any present selection proof | `test_phase_intent_selection_proof_identity` | A different digest would let the append continue. |
| Remove the pending-intent command refusal | `test_phase_intent_refuses_bound_owner_disposition` | The bound owner disposition would be admitted with the intent present. |
| Ignore the older ledger prefix with intent present | `test_phase_intent_older_ledger_prefix_holds` | Reconciliation would try to append against the wrong prefix. |
| Ignore loss of intent after a raw append | `test_phase_intent_missing_after_raw_append_holds` | Reconciliation would project authority for the raw selection. |
| Restore the global Round 11 unknown-write hold | `test_first_write_unknown_outside_dependency` | The initial observation would give the wrong hold and block enrollment. |
| Treat unknown as absence | `test_first_write_unknown_and_positive_absence` | The settled PREPARED observation would proceed. |
| Remove the empty-path check for re-registration | `test_reregistration_refuses_surviving_nonce_paths` | Fresh owner re-registration would accept a replacement with orphan nonce bytes. |

Each mutant ran in an isolated, in-memory module after its intended test passed against the real model. The first focused run exposed two probe methods whose `subTest` contexts captured mutant failures before the outer kill check could observe them. The second focused run used a dedicated prefix probe and assertions without nested subtests for the nonce probe. Both observed faults then propagated to the intended kill check. [First focused log](../../../../.dev/wip/i16c/r35/round11b-focused-1.log) · [Second focused log](../../../../.dev/wip/i16c/r35/round11b-focused-2.log)

**Variant lineage.** One candidate model revision from the reviewed Round 11 model, with the former global hold also executed as a byte-identical mutant. The final counterfactual matrix executed 71 named perturbations with 69 distinct executable digests. Seven perturbations were new, including both widening and removing the unknown hold. Both focused harness revisions used the same repaired model. The second corrected how two focused assertions propagated into the kill check. The three inherited profiles and the existing explicit-absence, present-write and unknown observations remained in the suite. Selection followed the stipulated decision boundary, exact digest and prefix guards, and paired fault outcomes on deterministic fixtures. There was no held-out population or tuning.

### Evidence boundary

Materiality here means a changed command admission, serving or recovery decision, or a test that could miss a lost decision or unauthorized effect. The realized evidence covers finite model states under the three inherited profiles, a focused second attempt, single-document rollback with its co-observation assumption, all the listed counterfactuals and the host test's disposable stub replay. The sweeps retain the inherited depth, exit and policy sampling bounds and count cuts at append-ready intents. Intents that hold before append are outside that cut population. Other limits are arbitrary repeated or combined faults, the full cross-product of schedules, physical device or fsync behavior, real proof producers, SQL or media effects, real cgroup containment, production qualification and Gate C. No agent was delegated. The judgments use D3/D4 migration and lifecycle authority, so the D1 theory–evidence and D2 retrieval tension inquiry was inapplicable.

**Possible SERIOUS CHALLENGE carried forward.** B-0c and §§B6.2–B6.3 still owe a qualified first-write producer at the pinned target across interrupted or ambiguous writes. A registry-only read cannot establish positive absence. The model holds when its required observation is unknown. This repair adds no producer or write effect. Proposal 0.31, cross-family review, owner ratification, OD-2, OD-5, custody, last-use containment, production storage qualification and Gate C remain with their existing owners. The public upgrade's read-only pre-write refusal was checked in source. [Public upgrade guard](../../src/upms/upgrade.py) · [B-0 WRITE](UPMS_Gate_B_B0_D1_Operation_Contracts_2026-12-17.md#explicit-supervisor-actions)

### Executable and table bindings

| Artifact | SHA-256 |
|---|---|
| `src/upms/gateb_protocol.py` | `cd84e7e8f0fa9f36db4a8419c3c70c661185ef2fd118a7f645f0dcd417b11a12` |
| `tests/test_gateb_protocol.py` | `fbd1582958211f239003f18ea6df1506e85f4f5fe53d4c6b58fef3a132406aae` |
| `tests/test_gateb_host.py` | `7b6bcf14b74782fe052daf5ec66f02d610db1019bb85b0180aff411bc3b3287d` |
| [Regenerated table](UPMS_Gate_B_Protocol_Model_Reachable_States_Round_11_2026-12-17.md) | `5718a4ff683739dacab4b408ded54bfd73ef1e302e66a91dae6d1501f0f5806a` |

### Round 11b runs

Invocations used `PYTHONPATH=src:.`, `nice -n 19` and `"$R/.dev/env/bin/python" -m tests`, serially. The two focused invocations named `test_counterfactuals` and `test_phase_decision_cuts_after_released_attempt` in `tests.test_gateb_protocol.TestGateBProtocol`. The full protocol module used a disposable `UPMS_GATEB_PROTOCOL_TABLE` destination. The published table comes from that successful run. The log headers record HEAD, dirty-path count and executable digests.

| Invocation | Exact result | Log SHA-256 |
|---|---|---|
| [Focused first harness](../../../../.dev/wip/i16c/r35/round11b-focused-1.log) | `Ran 2 tests in 3.757s` · `FAILED (failures=6)` | `e86fbc6ce43607e2d6114bc676c2350bb91ef0e3ec86ad314ebb5e76aa46a5ba` |
| [Focused repaired harness](../../../../.dev/wip/i16c/r35/round11b-focused-2.log) | `Ran 2 tests in 3.777s` · `OK` | `f4cd70677b145b931320b34aec2ed496e1814c182216cd423f6497fefbd011fc` |
| [Full protocol module](../../../../.dev/wip/i16c/r35/round11b-protocol-1.log) | `Ran 43 tests in 1715.874s` · `OK` | `d20e79d5678d5e45e9f9b7af864f212b04ebc151552b22c51f46047750059720` |
| [Full host module](../../../../.dev/wip/i16c/r35/round11b-host.log) | `Ran 69 tests in 641.903s` · `OK` | `53bfcf7cfb93f929338609de5f56f718641266c5ec01d8ebab21529ef57c577e` |

The host log records successful stub/model replay through setup, close and open intent, successor, incident, taint and restore. The two full modules ran in sequence in 2,357.777 seconds combined. The host run exercised only disposable fixtures and shims. The owner-tool revision 7 digest remains `0626b3b0dbe726fedeeb2580f828502adede0de09daa92f043622aa28eb4d43d`. The host module's implementation digest remains `7af3b3fa1d48143311598364de6371b0bfece8f7025dc42497b6489a102c7e92`.

## Round 11c repairs

17 December 2026 · Codex, OpenAI family · SSDP 7.2.1 · D4 model candidate. The clean base was `55618c9`. Its model, protocol tests, host tests and table match the reviewed 11b digests above. OD-3 binds the 0.28 text and the Round 9 model. This candidate still needs a cross-family review and an owner rebind. [Round 11b check](UPMS_Gate_B_Round_11b_Claude_Repair_Check_2026-12-17.md) · [OD-3](UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md)

| Finding | Repair and evidence |
|---|---|
| Medium-1 · RESCIND admitted an unknown first-write observation | The explicit command now requires `()` in addition to the exact pre-barrier prefix and the existing ABANDON attestation. The raw PREPARED test checks continued journal projection under unknown, refused RESCIND under unknown, admitted RESCIND with `()`, and the prior hold and refusal for a present unauthorized write. The `rescind_accepts_unknown_write` mutant removes only the new guard. The focused test kills it with `Refused not raised`. |
| Low-2 · The unknown overlay reused the reconcile/serving scope predicate for its oracle | The overlay now calls `begin` with both observations for ABANDON, START (IMAGE), WRITE and RESCIND at every principal state in all three profiles. It asserts refusal under unknown and compares positive-absence admission to the 11b rows. The command check has no dependency on the reconcile/serving scope predicate. |

**Proposed 0.31 reading.** Apply 0.28 §§B1.4, B6.3 and B6.5 at both pre-barrier prefixes, `L` and `L+J` before authority projection. Require the independent ABANDON attestation and positive absence in the target-write observation to rescind. An unknown observation leaves exact PREPARED projections available through their existing checks. The command audit found ABANDON and START behind the settled PREPARED fence, and WRITE behind the STARTED-without-WRITE fence. IMAGE records the verified image. FORWARD and CORRECTED require a WRITE record. Disposition, accounting and release rely on the applicable durable decision and their own proofs. Preparation of another attempt follows enrollment or release. The audit found no further absence-dependent admission gap. [0.28 contract](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md) · [0.30 disposition](UPMS_Migration_Contract_0_30_Gate_B_Disposition_2026-12-17.md) · [B-0 command contracts](UPMS_Gate_B_B0_D1_Operation_Contracts_2026-12-17.md#explicit-supervisor-actions)

**Rows versus 11b.** Under unknown, RESCIND moves from admitted to refused at rows 4, 5, 11 and 13. Rows 4 and 11 are raw PREPARED. Rows 5 and 13 also have the journal projection. The second preparation's rows 11 and 13 are probed directly because the principal schedule stops after one rescission. Each profile checks 47,220 paired command probes, for 141,660 in total. The numbered principal rows, admissions under `()`, unknown-overlay reconcile and serving results, and rollback and decision-cut counts match 11b. [Regenerated table](UPMS_Gate_B_Protocol_Model_Reachable_States_Round_11_2026-12-17.md#round-11c-repairs)

**Evidence boundary and lineage.** Materiality means admitting a command without the required proof, changing a recovery or serving decision, or missing such a change in the test oracle. Examined the explicit command branches and the finite three-profile model sweeps, including existing intent cuts and rollback overlays, the raw PREPARED control and counterfactuals, and disposable host fixtures/shims. Outside coverage are live observation producers and SQL effects, physical storage and sync durability, arbitrary fault combinations or longer schedules, last-use containment, production qualification and Gate C. The public upgrade's read-only pre-write refusal was checked in source. The candidate is one model revision descended from 11b, evaluated on the inherited three profiles and explicit absence, unknown and present-write observations. The counterfactual suite has 72 named perturbations with 70 distinct executable digests. One perturbation was added in this round. The focused and full runs repeat the same counterfactuals. Selection used the stipulated command boundary and paired deterministic controls, with no held-out data or tuning. D1/D2 tension inquiry was inapplicable because the judgment used D3/D4 authority. [Public upgrade guard](../../src/upms/upgrade.py) · [Round 11b lineage](#round-11b-repairs)

**Possible SERIOUS CHALLENGE carried forward.** B-0c and §§B6.2–B6.3 still owe a qualified first-write observation scoped to the exact attempt and pinned target under exclusion across interrupted or ambiguous writes. A registry-only read cannot prove positive absence. Claude owns proposal 0.31 and integration. Cross-family review and owner ratification of the new model, OD-2, OD-5, real custody, containment, storage qualification and Gate C remain open. [0.30 disposition](UPMS_Migration_Contract_0_30_Gate_B_Disposition_2026-12-17.md) · [B-0 WRITE](UPMS_Gate_B_B0_D1_Operation_Contracts_2026-12-17.md#explicit-supervisor-actions)

### Bindings and runs

| Artifact | SHA-256 |
|---|---|
| `src/upms/gateb_protocol.py` | `f918427712393e39cbd201f5efad4c2f1c4d2a16712a57c8684799abdeabab2e` |
| `tests/test_gateb_protocol.py` | `9bd3b80b73ade39aba9b48c6083e89a7f5c37436229bc39a766825fbb88db060` |
| `tests/test_gateb_host.py` | `7b6bcf14b74782fe052daf5ec66f02d610db1019bb85b0180aff411bc3b3287d` |
| Regenerated table | `9d44785ecb8058bb615e8db3933c1ce0b10b04a74b96893475783d00b272eeb1` |
| `rescind_accepts_unknown_write` in-memory mutant | `c37f18d8ad4576066b3b9e88d30e985cdfc2a2fd6cb5fcefcc3bcfd3fd6009e5` |

The runs used `PYTHONPATH=src:.`, `nice -n 19` and `"$R/.dev/env/bin/python" -m tests`, in the order shown. The focused run selected `test_rescind_requires_positive_write_absence` and `test_counterfactuals` from `tests.test_gateb_protocol.TestGateBProtocol`. Each log starts with HEAD, the dirty-path count and the file digests.

| Invocation | Exact result | Log SHA-256 |
|---|---|---|
| [Focused regression and counterfactuals](../../../../.dev/wip/i16c/r36/round11c-focused.log) | `Ran 2 tests in 3.707s` · `OK` | `7b68410e461f6951fe4fb2c5e8180c42e524672caf89fe9fef8a0d79b75649eb` |
| [`tests.test_gateb_host`](../../../../.dev/wip/i16c/r36/round11c-host.log) | `Ran 69 tests in 560.741s` · `OK` | `777ea6c19c8ff080ad88ead38ef23545c99ee7e62492433a8cc1d60c4f3387f2` |
| [`tests.test_gateb_protocol`](../../../../.dev/wip/i16c/r36/round11c-protocol.log) | `Ran 44 tests in 1682.098s` · `OK` | `3c7f63be30746d1e012dd64e71f10606d15ef63dba48fcf4b78d8fccb85d4249` |

## Round 11d repairs

17 December 2026 · Codex, OpenAI family · SSDP 7.2.1 · D4 model candidate. Clean starting checkout `bba5e67685d52be5a7a59af725956435dc399945` carries the 11c executable, test and table digests above. OD-3 binds 0.28 and Round 9. SC-3 in the 0.31 review and its disposition identify the owner-recovery scope defect. This evidence supports the proposed model rebind. [OD-3](UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md) · [0.31 review](UPMS_Migration_Contract_0_31_Gate_B_Sol_Review_2026-12-17.md) · [0.31 disposition](UPMS_Migration_Contract_0_31_Gate_B_Disposition_2026-12-17.md)

| Finding | Repair and discriminator |
|---|---|
| SC-3 · durable supervisor-first policy incident blocked owner projection at settled PREPARED | `_loss_or_restore` keeps the surviving-store checks. `begin(PROJECT_POLICY)` can consume the exact pending witness under unknown and withdraw readiness. The test compares the owner admission with `()`, requires zero supervisor command admissions, and follows each owner taint, guard-clear and incident-finish effect. A second path uses the owner-first incident and requires its POLICY attestation. The policy branches preserve the stage marker, custody projections and attempt ledger. |
| SC-3 · an enrolled boot could not make progress at the same prefix | `reconcile` admits the exact three restart retirements, each successor's reservation, open intent, observed open and publication, then publishes readiness under the existing owner proof. The non-boot readiness repair likewise runs with intact generations and its own proof. Both leave ordinary entry and absence-dependent commands fenced. |
| SC-3 · an unavailable, retired bound scratch generation could not be disposed of by the owner | DISPOSE uses exact generation, fence, scope and independent copy/key disposition proof. The subsequent supervisor projection uses only the bound owner tuple and active enrollment and fences, even with readiness withdrawn on a second boot. Missing DISPOSE evidence still refuses. |
| Conservative intent scope in 11c · written selection used the same hold as START and no-write selection | An exact FORWARD or CORRECTED continuation with its current result proof and surviving WRITE authorization can append or project its fixed record. It retains the stage fence. The tests distinguish missing FORWARD proof, an unknown observation at both no-write selection cuts, and exact completion after WRITE. |

**Proposed 0.32 reading.** Under 0.28 §§B3.3, B4, B6.2–B6.5 and B7 and 0.15 M4/M7, target-write observation is a separate input to the migration gate. At a settled PREPARED head, at STARTED before the first WRITE authorization and through authority projection of a pending START or no-write selection, the supervisor needs positive absence to continue the corresponding migration prefix. RESCIND needs `()` and independent ABANDON proof at either pre-barrier prefix. Already-authorized forward and corrected selection depend on their exact result proofs, with the current WRITE row and fixed surviving intent. An independent safety or owner recovery effect leaves that migration decision to the ordinary fence checks on the next observation. [0.28 §§B3–B7](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md) · [0.15 M4/M7](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md#m4-and-m7-publication-state-interruption-and-recovery) · [B-0 operation contracts](UPMS_Gate_B_B0_D1_Operation_Contracts_2026-12-17.md)

### Owner operations under unknown

Each row covers the named member or members of `_OWNER_OPERATIONS`. Existing actor, lock, history, scope and proof checks still govern the listed effect.

| Owner operation | Admission under unknown and reason |
|---|---|
| `AUTHORIZE` | Yes at first enrollment. FIRST proves known empty enrollment and custody stores before any target is bound. |
| `PROJECT_POLICY` | Yes for a durable unprojected supervisor witness and verified affected generations. Projection withdraws readiness and binds the policy guard, incident and receipt. |
| `DISPOSE` | Yes for the exact settled, fenced attempt and unavailable retired generation with a scoped disposition proof. This records copy/key disposition in the owner store. |
| `RESOLVE_UNBOUND` | Yes for an undisposed retired tainted generation outside the current binding. Its owner record has attempt zero and can coexist with a pending phase intent. |
| `CLOSE`, `withdraw_retirement_readiness` | Yes in settled SELECTED on the exact current retirement request and owner close proof. The marker is withdrawn before the close intent. |
| `AUTHORIZE_REREGISTER` | Yes after full release, with closed scratch, eligible changed identity and released-custody proof. |
| `activate_enrollment`, `mark_enrollment_terminal` | Yes on their exact ledger prefixes with FIRST or TERMINAL. Each projects the corresponding owner line. |
| `record_restart_retirement`, `retire_interrupted_open` | Yes in boot or the applicable successor path. Exact boot, mapping and open-intent observations bind the retired generation. |
| `reserve_generation`, `record_open_intent`, `open_mapping`, `publish_generation` | Yes in authorized boot or successor recovery. A fresh filesystem reservation, same-boot intent and observed matching mapping establish the new generation. |
| `publish_readiness` | Yes when the owned generation set, persistent allocations and existing proof suffice for boot, successor or ordinary readiness recovery. Readiness identifies the boot and generations. |
| `close_requested_mapping`, `record_request_completion` | Yes in the exact selected retirement sequence. The close requires request/intent, owner proof and matching mapping. Completion requires independent same-boot closure attribution. |
| `record_owner_restore` | Yes through the dedicated OD-4 interface on its own event preconditions. The event fences recovery pending provenance. |
| `withdraw_policy_readiness`, `record_policy_incident` | Yes through the dedicated owner-first incident interfaces. They use marker, exact policy history and affected generations. |
| `persist_generation_taint`, `clear_policy_guard`, `finish_policy_invalidation` | Yes for an exact durable policy witness and the applicable guard/taint state. Each persists or completes the policy incident. |

The read-only `retirement_completion` interface uses the surviving verified owner request, enrollment and completion. Its structural loss checks are shared with `begin`, and the exact close proof remains required. The six explicit commands above do not share an absence requirement. Attempt-intent, policy, enrollment, boot and retirement preconditions can still refuse individual commands.

### Reconciliation under unknown

| Branch in execution order | Admission under unknown and reason |
|---|---|
| Staged supervisor sample | `record_policy_witness` can append the exact safety record under the supervisor acquisition, with a valid policy chain. |
| Durable loss, restore and lock checks | Missing or contradictory peers, broken histories, restore provenance and absent applicable acquisition still hold. A write measured present still requires the surviving qualifying trace. |
| `_policy_step` | An unprojected supervisor witness waits for `PROJECT_POLICY`. The owner-first witness append and owner taint, clear and finish steps can run on their own evidence. Missing policy proof, incident scope or taint history still holds. |
| Shared clean sample | Still required for the ordinary supervisor branches that follow. |
| Pending exact owner disposition | `project_owner_disposition` can append once with active matching enrollment, exact settled scope and intact fences. The projection changes neither readiness nor the migration gate. |
| `_boot` and `_open_generation` | Can retire old and interrupted generations, reserve and open successors, publish generations and publish readiness with current owner proof and verified observations. Boot proof failure and ambiguous mapping still hold. |
| Persistent allocation and `_enrollment` | The persistent readiness check still holds on a mismatch. First-enrollment invitation/activation can proceed on a clean, matching prefix. Missing, mismatched and terminal lines retain their own refusals. |
| History, allocation, exchange and taint checks | Invalid history, unverifiable allocation or retained intent, unresolved taint and the restart requirement on a moved allocation still hold. Observing a move grants no effect. |
| Settled SELECTED `_retirement` | Owner and supervisor steps can complete exact retirement: publish the request, close and attribute completion, make a verified successor ready, or remove an acknowledged request. The wait for explicit close/adoption and proof or scope holds remain. These rely on the settled selection and request lineage. |
| Readiness repair without boot | Can publish readiness for an exact healthy generation set on the current owner proof and the existing admissible projection check. Real readiness failures still hold. |
| First-write migration fence | Holds settled PREPARED and STARTED without WRITE, including pending/raw START and pending/raw no-write selection. These prefixes depend on absence, so neither an exact incomplete intent nor a nonce or capture step may advance them under unknown. |
| Rescission cleanup | `clear_rescinded_journal` and `finish_rescission` can run on the durable rescission and matching old authority, pins and residue checks. The separate RESCIND command first needed `()`. |
| No effective head | Unexplained custody residue holds. A clean matching enrollment may proceed under its own checks. |
| PREPARED projection | Journal, authority, stage fence and settlement can advance at the exact unsettled prefix. These establish custody. The first-write hold applies after settlement. |
| STARTED projection and intent completion | START authority, journal and settlement stay held until absence is known where WRITE is absent. A pending START append also needs positive absence and current IMAGE proof. |
| SELECTED projection and intent completion | No-write append and its raw authority projection require absence until the authority projection takes over. FORWARD/CORRECTED can complete the same intent or project its record with surviving WRITE and the applicable result proof. Once authority supersedes an intent, journal and settlement use the durable selection and its own fences. |
| SEALED, RELEASED and DEENROLLED projection | Can project and settle the exact durable phase, clear release journal and marker, or mark terminal on the relevant current proof and completed disposition checks. |
| PREPARED or STARTED bound scratch checks | Still hold for unproved bound scratch disposition or an unexpected retirement prefix. The separately agreed owner disposition path above can run. |
| Nonce registration | Settled PREPARED registration remains part of the held migration prefix. After release, the independent replacement authorization and exact captured binding, descriptor/OD-7 and sync checks support registration even under unknown. |
| Retained-original continuation and exchange waits | The retained intent can be projected and settled with current RETAIN proof after WRITE. Slot-move and exchange-attestation waits remain holds. |
| STARTED restart recovery and final settled classification | An unproved STARTED recovery path still holds. Outside the first-write hold, settled classification remains available on the same verified state. Ordinary serving still requires a clean supervisor acquisition and active, empty or fully released custody. |

`publish_phase_intent` belongs to explicit `begin` for START, ABANDON, FORWARD or CORRECTED. The first two refuse under unknown. The last two use their own proof and WRITE authorization. `reconcile` completes a previously fixed intent through `append_phase_intent`; none of its branches chooses a new intent.

### Principal and overlay comparison

The 11,805 owner-selected numbered rows match 11c byte for byte, including parents, edges, decisions, ordinary serving, incident references and lone-rollbacks. The 11c direct command sweep retains the same admitted row sets under `()`, including both rescindable prefixes of the second preparation. It refuses START, ABANDON, WRITE and RESCIND under unknown at every principal row. The owner comparison calls `begin` on each explicit owner action in each applicable scope with both observations. The owner-selected profile admits one AUTHORIZE and 1,152 role-scoped CLOSE commands under each observation. DISPOSE, RESOLVE_UNBOUND, AUTHORIZE_REREGISTER and PROJECT_POLICY have no admitted scope in that principal schedule. The focused incident controls exercise PROJECT_POLICY and all three bound DISPOSE scopes under both observations, including the cases that 11c refused under unknown. [Generated table](UPMS_Gate_B_Protocol_Model_Reachable_States_Round_11_2026-12-17.md#round-11d-repairs)

| Unknown overlay in the owner-selected profile | Change from 11c and reason |
|---|---|
| 216, 374, 451, 651 | `hold` becomes `append_phase_intent` for the already-bound forward/corrected selection with WRITE and exact current proof. |
| 255, 426, 506, 711 | `hold` becomes `project_selected_authority` on the matching raw selection and current proof. |
| Ordinary serving | No changes. All eight continuations retain the migration fence. |
| 132,728 unknown-write rollback placements | Peer-detected 130,746 → 130,346, trace-detected 128 → 524, crash-equivalent 1,854 → 1,858. Intent-prefix loss and existing request, completion, retained-original and nonce checks now identify their own holds before the migration gate. The paired absent observation confirms earlier independent holds at the remaining first-write-sensitive cuts. The earlier blanket unknown result falls from 69,172 to 252. The four additional crash-equivalent results reach the same settled endpoint as the actual pre-append crash control. |

All three settings reproduce the eight reconcile differences, identical serving results, 132,728 unknown-write rollback placements with the distribution above, and identical explicit owner admission counts. The direct absence-dependent sweep ran 47,220 paired command probes per setting (141,660 total). The owner admission comparison ran at 11,805 principal states per setting (35,415 total). The 360,131 lone principal rollback placements per setting and their classifications match 11c. The standalone positive-write and capture overlays, policy overlays, exit checks and phase-intent cuts also match. [Protocol log](../../../../.dev/wip/i16c/r37/round11d-protocol.log)

**Evidence boundary.** Material findings are changes to admission, attribution, custody, ordinary serving or the ability to detect a wrong effect. This round examines the model operation branches, scoped command and reconcile controls, numbered replay and incident schedules, single-document cuts, exact counterfactuals, and disposable host fixtures and command shims. Coverage excludes live first-write and last-use producers, real encrypted mappings, physical filesystem or sync durability, arbitrary combined or repeated rollbacks, operational credentials, production custody and Gate C. The public upgrade pre-write refusal is verified in the read-only `require_current_source` guard in source. This judgment uses the D3 recovery-image fence and D4 operation authority. It makes no judgment against accepted D1 formulation or D2 retrieval authority and requires no recorded-tension search there. [Public upgrade guard](../../src/upms/upgrade.py#L410) · [D3 recovery-image authority](UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md)

**Open authority and qualification.** Possible SERIOUS CHALLENGE from SC-3 remains at B-0c and §§B6.2–B6.3. The producer still owes a positive absence or present observation bound to the exact attempt, pinned target, write boundary and observation lifetime under exclusion across interrupted writes. A registry read alone supplies no positive absence. B-0c and dependent coding stay held. SC-2's attempt-wide containment and live last-use witness, OD-2 and OD-5, real storage and custody qualification, and Gate C remain open. Claude owns 0.32, integration and arranging independent review. The product owner owns any model rebind and ratification. [0.31 disposition](UPMS_Migration_Contract_0_31_Gate_B_Disposition_2026-12-17.md)

**Variant disclosure.** Two executed source revisions in this round descend from 11c. The initial relocation took the hold out of `_loss_or_restore` and placed it after policy, disposition and boot processing. Its host run started while the branch audit continued. The final relocation also permits verified readiness repair, exposes earlier independent loss holds, and distinguishes written selection from START and no-write selection intents. The final model runs on the inherited owner-selected profile and the two default-hold restore comparators, with explicit absence, unknown and observed-write fixtures. The selection criterion was the requested separation of proof obligations, the paired admission controls and preservation of the established principal schedule. No held-out data, parameters or preprocessing were chosen. Both mutation invocations exercised the same 79 names and 77 distinct changed-source digests on the final base, including seven added discriminators. Earlier rounds' executed variants remain in their own evidence sections.

### Bindings and runs

| Artifact | SHA-256 |
|---|---|
| `src/upms/gateb_protocol.py`, final | `206321518db2c1890d2c006a5badbc981b69a587a06e1e4d933678f54dded3cb` |
| `src/upms/gateb_protocol.py`, initial host run | `860c7e26ffa88e6bc32df1442af3873a70f6573fc7c38c3e71dac4eecfa8ae05` |
| `tests/test_gateb_protocol.py` | `563d70b73bc8ab346f5c10ef953ab05cbf56a1195088d644aae6323b8cbe6d77` |
| `tests/test_gateb_host.py`, current | `7b6bcf14b74782fe052daf5ec66f02d610db1019bb85b0180aff411bc3b3287d` |
| `src/upms/gateb_host.py` | `7af3b3fa1d48143311598364de6371b0bfece8f7025dc42497b6489a102c7e92` |
| `ops-draft/upms-luks.sh` | `0626b3b0dbe726fedeeb2580f828502adede0de09daa92f043622aa28eb4d43d` |
| `src/upms/upgrade.py` | `5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250` |
| Regenerated table | `3e2ffd974801c297c1126ab03774e9f244721bd664ce8852ae562552c8031a8d` |
| 0.31 Sol review | `c00607d7601a1cd8ffde60cdb086b7e16efb3a7ec0cb70c894ed0defac9542c4` |
| 0.31 disposition | `8ebdb27d652f30bd342388113158e46157007f904b32a371d22aa419454a71df` |

| Added in-memory counterfactual | SHA-256 |
|---|---|
| `unknown_blocks_written_selection` | `99330ee718c070c7a9d5fc0e82a0fd9d24a428a809c91bce3061e4189c023ce4` |
| `unknown_allows_raw_no_write_selection` | `22524e7ec460728285d612596c5325905942ba373c052a03c99028ba49acd88d` |
| `unknown_blocks_owner_policy_projection` | `5d08efa4923687cf7ddd5fef98bae3ee67afeb67ebff8db2cfdeedda67341f58` |
| `unknown_blocks_policy_invalidation` | `d6cbce6551070b5737e9068334bd914dd55ff4c4bead9a59884e4dd035b9c38d` |
| `unknown_blocks_owner_boot` | `305a5152ac0159e3b5c73c9cf0403b6f03dddac9197046f7e0e577e57ad0ec7d` |
| `unknown_blocks_owner_disposition` | `279578c7194a6a61ebb0a6101523ce59184a7fa2a28c2d3285b8739902fa15d6` |
| `unknown_blocks_exact_disposition_projection` | `8fca51475408dd859231dcb8a9cb45853fdd0ad6732aebdfb05d3a27ba5ce53c` |

Invocations ran serially in the order below with `PYTHONPATH=src:.`, `nice -n 19` and `"$R/.dev/env/bin/python" -m tests`. The focused invocation selected the five first-write, owner recovery and rescission methods plus `test_counterfactuals` from `tests.test_gateb_protocol.TestGateBProtocol`. The full protocol invocation wrote to a disposable `UPMS_GATEB_PROTOCOL_TABLE` destination. The table was copied in place after protocol success and a byte-for-byte comparison of the numbered rows with 11c. The logs begin with HEAD, the dirty-path count and file digests.

| Invocation | Exact result | Log SHA-256 |
|---|---|---|
| [Initial host module](../../../../.dev/wip/i16c/r37/round11d-host-initial.log) | `Ran 69 tests in 739.290s` · `OK` | `cf7fcc76bdb45b5720eabe2c6edd2f4c2fb1344ba88d94552470c1f8a8cfffb7` |
| [Focused protocol and counterfactuals](../../../../.dev/wip/i16c/r37/round11d-focused.log) | `Ran 6 tests in 4.001s` · `OK` | `0d02c372aead16ac11ee9e0a3acedebd69ef2dbb041799cdf4676c8466f0e9ff` |
| [`tests.test_gateb_protocol`](../../../../.dev/wip/i16c/r37/round11d-protocol.log) | `Ran 47 tests in 1766.286s` · `OK` | `f5003d3fb9240df369cb7ceebdc07b1a364a49ceb179439e5d26bde9c577bdbe` |
| [`tests.test_gateb_host`, final candidate](../../../../.dev/wip/i16c/r37/round11d-host.log) | `Ran 69 tests in 540.674s` · `OK` | `88ddda7336da7fa5c924e8807e5023699ad3608122cc00babd96460ce7ea38c2` |

The final host run binds the same model and protocol fixture digests as the full protocol run. It exercised 70 boot, 32 retirement and 98 setup kill placements in the stubs, plus stub-to-model replay of setup, retirement, successor, policy incident, taint and restore records. [Final host log](../../../../.dev/wip/i16c/r37/round11d-host.log)

## Round 11e repairs

GPT-6.2 Sol (OpenAI family), implementing the product owner's round 11e brief under SSDP 7.2.1. The clean base is `be8878833236fe3aab6b2f076b3ba70c00864675`, with the round 11d executable from `8a01b70`. OD-3 binds 0.28 as the Gate B implementation basis, and D-208 and D3 supplement 0.3 govern the recovery fence and forensic custody. This model repair implements the brief and the 0.32 SC-3 disposition for the proposed 0.33 rebind. [OD-3](UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md) · [D3 0.3 ratification](UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md) · [0.32 Sol review](UPMS_Migration_Contract_0_32_Gate_B_Sol_Review_2026-12-17.md#possible-serious-challenges) · [0.32 disposition](UPMS_Migration_Contract_0_32_Gate_B_Disposition_2026-12-17.md#sc-3-proof-binding-at-the-authority-projection-of-a-written-selection-accepted-model-round-11e)

| Finding | Repair and discriminator |
|---|---|
| The raw FORWARD and CORRECTED authority projection accepted a fresh digest for a different result. | Both append and authority projection require the digest fixed in the intent and row, from current supervisor evidence scoped to the same attempt, WRITE digest and selected allocation's `aid-1`. The raw projection also requires the exact intent. Scoped CORRECTED evidence must reverify the exchange, the settled retained original and the forensic guard. |
| A planned raw projection could execute after the result proof was withdrawn. | A written-selection step carries the proof digests on which it was planned. `apply` reruns the same proof check at either cut under the existing lifecycle and clean-policy checks, and compares the current digests to the plan. Tests withdraw or substitute evidence while retaining the same state and lifecycle acquisition. |
| The previous evidence could confirm the happy path while missing either defect. | The eight controls cross FORWARD and CORRECTED, positive absence `()` and unknown, and pending intent and raw row. For the result proof, each cell tests matching, different and omitted digests plus wrong attempt, WRITE and pin. In CORRECTED the same substitutions exercise each supporting proof. Of 100 changed-evidence probes, 96 hold at reconciliation and all 100 refuse the saved step. Four CORRECTED cells can plan anew with a freshly checked guard in the same scope and still refuse the saved step that relied on the old guard. The matching controls append or project the exact selection with ordinary serving fenced. |

**Proposed readings.** The selected allocation is the captured live binding for FORWARD and the captured stage binding now in the live slot for CORRECTED. The model derives the scope from the surviving authorization and historical pin. The result digest is the model's stable identifier for that authorized result. The model has no equivalence witness for a replacement result digest, so a different digest holds even when its type and scope match. The exchange and retained-original digests must match their durable records. The forensic-guard attestation has the same selection scope and its digest is fixed for the effect by the plan. The change uses the existing intent and row format. No production attestation format is qualified here. [B-0 operation contracts](UPMS_Gate_B_B0_D1_Operation_Contracts_2026-12-17.md) · [Model](../../src/upms/gateb_protocol.py)

The `intent.kind == Phase.STARTED` clause in the new unknown-write hold from round 11d is defence in depth. Round 11d's check found removal to be an equivalent mutant because the applicable head clauses cover those START cuts outside earlier loss holds. [Round 11d Claude check](UPMS_Gate_B_Round_11d_Claude_Check_2026-12-17.md)

### Comparison with round 11d

| Surface | Change and reason |
|---|---|
| Principal schedule | All 11,805 owner-selected rows match byte for byte, including parents, edges, decisions, serving, incident references and row-level rollback totals. Matching fixtures supply the exact new scopes while preserving the durable objects and phases. The SHA-256 of the numbered rows is `173b493ac7bdb23012ca996572387c35341cffc8c8689917e2cc8f0b0b92c6d4`. |
| Unknown-write overlay | Zero changes from 11d under matching evidence in all three settings. The same eight continuations compared with 11c survive. Rows 216, 374, 451 and 651 append the exact intent. Rows 255, 426, 506 and 711 project its exact row. Serving remains fenced at all eight. The missing and mismatched proofs exercise separate controls. The first-write and owner command admission comparisons match 11d. |
| Lone principal rollback classifications | All 360,131 placements per setting retain the 11d reason counts. Each setting counts 351,403 peer-detected, 2,990 trace-detected and 5,738 crash-equivalent placements. |
| Unknown-write rollback classifications | All 132,728 placements per setting retain the 11d reason counts. Each setting counts 130,346 peer-detected, 524 trace-detected and 1,858 crash-equivalent placements. Existing loss checks and the exact-intent recovery ordering see the same durable states. |
| Other observations | Present-write, capture and policy overlays, exit checks, terminal and evidence-loss exceptions, and phase-intent cuts match the recorded 11d results. |
| Continuation attestation omissions | `owner_selected` 5,120 → 5,376, `restore_via_tool/hold` 5,060 → 5,313, `untracked/hold` 5,060 → 5,313. Every sampled continuation now exercises the additional forensic-guard omission, and CORRECTED append and projection require it. |

[Regenerated table](UPMS_Gate_B_Protocol_Model_Reachable_States_Round_11_2026-12-17.md) · [Protocol log](../../../../.dev/wip/i16c/r38/round11e-protocol.log)

### Evidence boundary and open work

This round produced bounded model and disposable host-fixture evidence. A material finding changes admission, attribution, custody, serving or detection of a wrong effect. I examined the written-selection proof lookup, intent and authority transition, effect revalidation, selected identities, scope and digest substitutions, the three inherited schedules and their exercised faults, and host fixture replay with command shims. The envelope excludes real target writes and result attestations, live last-use and first-access witnesses, real encrypted mappings, installation, physical sync and power-loss durability, unrestricted combined or repeated faults, production credential and custody qualification, and Gate C. The public upgrade check was source inspection of the read-only `require_current_source` path, which refuses pending migrations. There was no accepted D1 formulation or D2 retrieval judgment, so no D1/D2 tension search was needed. No agents were launched. [Public upgrade guard](../../src/upms/upgrade.py#L410)

**Possible SERIOUS CHALLENGE carried forward at 0.32 §§B6.2–B6.3 and B-0c.** The live producer still owes positive first-write absence or presence at the exact attempt, target, write boundary and observation lifetime. After WRITE, an unknown observation can hide an unauthorized write, and a registry read cannot establish positive absence. The FORWARD and CORRECTED result producers must substantiate the exact authorized contents under exclusion, including CORRECTED's exchange, retained original and forensic guard. B-0c and its dependent coding remain held. SC-2's placement, last-use, first-access and close witnesses, OD-2, OD-5, live custody and Gate C are outside this round. Claude owns proposal 0.33, integration, commit and arranging cross-family review. The product owner owns the model rebind and ratification. [0.32 Sol review](UPMS_Migration_Contract_0_32_Gate_B_Sol_Review_2026-12-17.md) · [0.32 disposition](UPMS_Migration_Contract_0_32_Gate_B_Disposition_2026-12-17.md)

**Variants and lineage.** Two executable revisions were run on the 11d lineage. The initial protocol run reached all twelve new counterfactuals, but failed seven inherited mutation-hook checks after the proof gate moved and hit the fixture's missing-preparation assumption in each of the three exploration settings. The final revision repairs the fixture and retargets those hooks, while keeping ABANDON's existing command proof check as its sole admission check for that attestation. The initial run caught 84 mutant names across 82 distinct changed-source digests. The final run caught 91 names across 89 distinct changed-source digests. Twelve are new and were caught at all 68 applicable route, observation and cut placements. Host and protocol ran against the same final source. The selection criterion was exact proof binding and revalidation while preserving the existing schedule when all required evidence is present. The three profile settings and the write observations were inherited, and the digest and scope substitutions were prescribed or chosen as deterministic discriminators. There was no data, preprocessing or parameter selection and no held-out data. Prior rounds' variant histories are recorded in their own sections.

### Bindings and runs

| Artifact | SHA-256 |
|---|---|
| `src/upms/gateb_protocol.py` | `60370467cfc6bd8ee8c35529cd9abf8179a261d406708423aa93056aa8f0a350` |
| `tests/test_gateb_protocol.py` | `6ad77cbc71c3f97d062b95b522feea68020055aef97386d1ee8aacf6b4791439` |
| `tests/test_gateb_host.py` | `a9e4075f2eec5b6b8bf79b2efdd9f7b79f681f6e4c637796f3d6ba0e79b8b4fd` |
| `src/upms/gateb_host.py` | `7af3b3fa1d48143311598364de6371b0bfece8f7025dc42497b6489a102c7e92` |
| `ops-draft/upms-luks.sh` | `0626b3b0dbe726fedeeb2580f828502adede0de09daa92f043622aa28eb4d43d` |
| `src/upms/upgrade.py` | `5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250` |
| Round 11d table at the base | `3e2ffd974801c297c1126ab03774e9f244721bd664ce8852ae562552c8031a8d` |
| Regenerated round 11 table | `66fe020a9fcd3d4894d39a85b01eb963296025aa05757d0f80825d82a3f76ec4` |
| OD-3 ratification | `c16eb4dcb3068302ddf0d37e93b38f7758ab67dc157dc316da60cd7af7a24dfd` |
| Ratified Gate B basis 0.28 | `25520f52d27ec4102cc6c38f3824d9b08982664c974f8b523248c6da8a7573f8` |
| Ratified D3 supplement 0.3 | `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661` |
| 0.32 amendment | `6a0363afbac11fcdf2653fea837685de31b8258dc106f39a47db3585ac24b551` |
| 0.32 Sol review | `52ccbc2ef16cca04ef06e0b5999e55fd7af6291606599d1c419bd05034f2010e` |
| 0.32 disposition | `fd53a8026952d9e67141cbcb0394fa7eecf79d3fb1fc454fd5c21c6c816a4ffb` |
| Round 11d Claude check | `140e175ab83d6d343e8a9cc8c4f04edc7de08162ffd59501d06d5b5045bb9b71` |

| Added counterfactual | Changed-source SHA-256 |
|---|---|
| `written_selection_accepts_different_digest` | `72098cdff83ab5a737d0f30399468476c590734ffc431b6fb652d5d7f1ed2455` |
| `written_selection_accepts_omitted_digest` | `d3fa11706a011db7f313bf74510fa688e5409d838095caf74b7777bb94ec9761` |
| `raw_written_projection_accepts_different_digest` | `5f6ba9cef70811bd278d06e0ee301163a27458d6ade435801d33d13b02c23435` |
| `written_selection_ignores_attempt` | `a856a353154c57795a037ce394a106a60448d6b39cbc7196c2de01aed9a45a9e` |
| `written_selection_ignores_write` | `afc578b062d31c3f0c543d17025a5baa729fb6185bf3d8c14594400dcf4841ee` |
| `written_selection_ignores_allocation` | `b73cd248d5b0ad3f11e0f2951dc8ced2ff61c6531935b60f42b83cb4f5c79e7c` |
| `written_append_ignores_withdrawal_at_apply` | `0ba2e3193f99232885a5cfee8743ab471078fbe2e909bc2148e9150735304f2e` |
| `raw_written_projection_ignores_withdrawal_at_apply` | `f6948d80f830955c0dff5873c79c93520648c5cc757ae7395371ec7a6cc6c702` |
| `corrected_ignores_exchange_proof` | `7076e5a948fbeb5f65a522736c266ebd4950ac9c7f3351ec7249ff8f49f58b64` |
| `corrected_ignores_retained_original_proof` | `9c91d9f9f6b9f09a92285876bee45416f7a9c2f9668daa76650260f5b8c860b9` |
| `corrected_ignores_forensic_guard_proof` | `42f5fcb54e214fde7a3d27abf3562920a701ee73479611c4ea49c8ebd22d8a20` |
| `corrected_allows_changed_guard_at_apply` | `a757ce6de2fca7caceb98ed1467be2ac9504569c8265e9863f138b50a84d80df` |

Each module was invoked serially through `PYTHONPATH=src:. nice -n 19 "$R/.dev/env/bin/python" -m tests <module>`. Every log begins with the short HEAD, dirty-path count and digests of the files under test. The protocol module generated the table at a disposable path before comparison and replacement in the worktree.

| Invocation | Exact result | Log SHA-256 |
|---|---|---|
| [Initial protocol module](../../../../.dev/wip/i16c/r38/round11e-protocol-initial.log) | `Ran 48 tests in 66.613s` · `FAILED (failures=7, errors=3)` | `e21b43fdb6b1b32b1f40b84b719962953fd7e53d7ddac7846a5ce7ec4e152a00` |
| [Protocol module](../../../../.dev/wip/i16c/r38/round11e-protocol.log) | `Ran 48 tests in 1780.426s` · `OK` | `bfa1f6bc4019b0daa04c8fbedbc92fdaa97518fdf6682e1b247278b2c2936487` |
| [Host module](../../../../.dev/wip/i16c/r38/round11e-host.log) | `Ran 69 tests in 539.981s` · `OK` | `a580f22a23ea2842a073f61047b0df58011be87ecc8ec66fea377894815a6532` |

The host module exercised 70 boot, 32 retirement and 98 setup kill placements in shims, and replayed setup, retirement, successor, policy incident, taint and restore records alongside the added model-only written-selection fixture.

## Round 11f repairs

GPT-6.2 Sol (OpenAI family) implemented the product owner's round 11f model brief under SSDP 7.2.1. The worktree started clean at `39966c34cef752f556a5349660ea51b474c1c4ce`, which already contained round 11e. OD-3 binds 0.28 and its exact model as the Gate B implementation basis. D-208 and the ratified D3 supplement 0.3 still govern the migration fence and forensic custody. The executable changes below are proposed for the 0.33 model rebind. [OD-3](UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md) · [D3 0.3 ratification](UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md) · [Round 11e Claude check](UPMS_Gate_B_Round_11e_Claude_Check_2026-12-17.md)

| Finding | Repair and discriminator |
|---|---|
| R1. At the raw ABANDON projection, proof of the right type could authorize a different digest. The saved projection could apply after replacement or withdrawal. | The raw projection requires the exact surviving intent and the digest fixed by the row. The pending append and raw projection share the digest check, and both repeat it in `apply`. The check uses supervisor evidence for the exact current state and the intent names the attempt and prior ledger prefix. The focused second-attempt test crosses both cuts with matching, different, earlier-attempt and omitted digests. Under positive absence, two matches advance and six negative controls hold at reconcile and refuse the saved step in `apply`. Under unknown, all eight controls hold and saved positive-absence steps are stale. An inherited mutant that treats unknown as absence and one that permits raw ABANDON under unknown are both caught. |
| R4. The general fixtures give scoped and unscoped written-selection attestations identical digests, so dropping the scope at `begin` could go undetected. | A focused FORWARD and CORRECTED test assigns the unscoped attestations different digests and checks the value actually recorded by `begin` for each route. The mutant records both wrong values and is caught. The schedule uses its inherited fixture digests. |
| The raw RELEASED authority projection and the DEENROLLED owner-line projection also accepted replacement digests. Their appends record a release or terminal proof digest. | Each projection now requires that recorded digest and rechecks it in `apply`. RELEASE keeps its selected allocation's `aid-1` scope. TERMINAL keeps owner origin and exclusive lifecycle acquisition for apply. Both advance with matching proof, and both reject different and omitted proof at reconcile and apply. |
| The host fixture supplies a second path to the no-write prefix. | The model-only replay block reaches raw ABANDON from the existing disposable host fixture pins and checks both substituted and withdrawn proofs at reconcile and apply. The existing host replay and written-selection assertions are retained. |

### Proof review

Round 11g supersedes the round 11f projection audit with the [shared proof rule and exemption list](#proposed-proof-rule). Claude's substitution sweep exposed four additional digest bindings and an attempt-scope gap. [Round 11f Claude check](UPMS_Gate_B_Round_11f_Claude_Check_2026-12-17.md)

### Comparison with round 11e

| Surface | Change and reason |
|---|---|
| Principal schedule | All 11,805 owner-selected numbered rows are byte-identical, including attribution, serving, incident references and row-level rollbacks. The numbered-row SHA-256 is `173b493ac7bdb23012ca996572387c35341cffc8c8689917e2cc8f0b0b92c6d4`. The fixtures continue to supply matching evidence for the same durable rows. |
| Unknown-write overlay | Reconcile and serving results are identical in all three settings. The eight inherited written-selection continuations still advance only their exact intent or row and keep serving fenced. The first-write and owner admission sweeps match 11e. The separate ABANDON cuts still hold under unknown even with a matching proof. |
| Lone principal rollback classifications | All 360,131 placements per setting match 11e reason by reason. Each setting has 351,403 peer-detected, 2,990 trace-detected and 5,738 crash-equivalent placements. The repair adds no new durable object or rollback ordering. |
| Unknown-write rollback classifications | All 132,728 placements per setting match 11e reason by reason. Each setting has 130,346 peer-detected, 524 trace-detected and 1,858 crash-equivalent placements. The unknown-write fence and earlier trace checks retain their ordering. |
| Other overlays and bounds | Present-write, capture and all four policy overlays, injected rollback reasons, terminal and evidence-loss exceptions, exit reports and decision-cut counts match 11e in all three settings. The additional digest substitutions are focused tests. |
| Continuation attestations | Omission counts remain 5,376, 5,313 and 5,313 for the owner-selected, `restore_via_tool/hold` and `untracked/hold` settings. The proof types sampled on those continuations stay the same. |

The regenerated table differs from the 11e table only in the three executable SHA-256 entries. [Regenerated table](UPMS_Gate_B_Protocol_Model_Reachable_States_Round_11_2026-12-17.md)

### Evidence boundary and open work

I treated a change to effect admission, custody or serving, step attribution, or detection of a wrong effect as material. This round examined focused model decisions at the pending and raw cuts, proof identity in emitted intents and phase rows, saved-step revalidation, the inherited three-profile exploration and rollback overlays, and disposable host fixtures with command shims. The envelope excludes live proof producers, actual target writes, real encrypted mappings and owner operations, live last-use and first-access witnesses, physical sync or power loss on the deployment host, unbounded event combinations, production custody, and Gate C. I inspected `require_current_source` through its public upgrade caller. The read-only check refuses a pending migration as `recovery_profile_unavailable` before any migration write. No agents were launched. The numbered B-0 deliverables describe engineering operations and producers. No judgment relied on accepted D1 theory–evidence formulation 1.22 or D2 retrieval method 1.11, so the accepted D1/D2 tension search did not apply. [Public upgrade guard](../../src/upms/upgrade.py#L410)

**Possible SERIOUS CHALLENGE for 0.33 §B6.3 and B-0c.** The live ABANDON producer still owes positive first-write absence and original admissibility at the exact attempt, target and observation lifetime. R2 and R3 remain with the 0.33 text and B-0c producers. The canonical-content obligation extends to the ABANDON, RELEASE and TERMINAL digests at the raw authority cuts. A producer that changes the digest merely because of restart, reacquisition or transient measurement metadata can strand an otherwise admissible durable prefix. The model will hold when it cannot match the recorded identity. The inherited WRITE, result, exchange and retained-original producer gaps at 0.32 §§B6.2–B6.3 remain open. [Round 11e Claude check](UPMS_Gate_B_Round_11e_Claude_Check_2026-12-17.md#findings-and-repairs) · [0.32 disposition](UPMS_Migration_Contract_0_32_Gate_B_Disposition_2026-12-17.md#sc-3-proof-binding-at-the-authority-projection-of-a-written-selection-accepted-model-round-11e)

**Retained-original follow-up.** Round 11g closes the retained-intent projection and settlement gap in the model. B-0c still owes the live producer evidence described in the [Round 11g repairs](#round-11g-repairs).

Claude owns proposal 0.33, integration, the commit and arranging cross-family review. The product owner owns ratification and later qualification decisions. OD-2, OD-5, SC-2's last-use and first-access witnesses, live custody and Gate C remain open.

**Variants and lineage.** One round 11f executable revision ran in both modules. I compared its results with the inherited round 11e baseline and selected the repair by exact admission and revalidation at the affected cuts and parity of the inherited schedules with matching evidence. The protocol module caught 101 mutant names across 99 distinct changed-source hashes. Ten names are new in 11f. The inherited pending-digest mutant and the release/IMAGE substitution mutant were retargeted to the changed source. The latter still targets both raw release projection and later release rechecks. The three profile settings and observations are inherited. The focused digest alternatives are deterministic discriminators. There was no data, preprocessing, statistical or held-out selection. Earlier run histories remain in the preceding evidence sections.

### Bindings and runs

| Artifact | SHA-256 |
|---|---|
| `src/upms/gateb_protocol.py` | `cf730b32ee7cea48b48c0e2c186e8908cb61b54561c27047fe621ecd569037d1` |
| `tests/test_gateb_protocol.py` | `94f134d81f755297307de6cffb10ffb5d549fe20364aed1742482770f3c37243` |
| `tests/test_gateb_host.py` | `227050ea98e847c6ca136d05983425dca4df0356691d5050606a579a52f5eb72` |
| `src/upms/gateb_host.py` | `7af3b3fa1d48143311598364de6371b0bfece8f7025dc42497b6489a102c7e92` |
| `ops-draft/upms-luks.sh` | `0626b3b0dbe726fedeeb2580f828502adede0de09daa92f043622aa28eb4d43d` |
| `src/upms/upgrade.py` | `5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250` |
| `UPMS_Gate_B_Round_11e_Claude_Check_2026-12-17.md` | `56b26df52f4e6f511ca7f4ad173264a777b8d3472ae1a2b974adaf318fde698f` |
| `UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md` | `c16eb4dcb3068302ddf0d37e93b38f7758ab67dc157dc316da60cd7af7a24dfd` |
| `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md` | `25520f52d27ec4102cc6c38f3824d9b08982664c974f8b523248c6da8a7573f8` |
| `UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md` | `474e869aa5eb8b6a03a7eb52fd651d3ee458462bf4e07a2f0514322af0f96209` |
| `UPMS_Gate_B_B0_D1_Operation_Contracts_2026-12-17.md` | `77eff691391507b2bd5209ce9127b8832cd7f0c29d2b5d890c7ce35b6f0e0119` |
| `UPMS_Gate_B_Protocol_Model_Reachable_States_Round_11_2026-12-17.md` | `2e257e55e19c14ca05a9b3ec92771e73f9893ebef5ccf33664039706e83c9f92` |
| Baseline round 11e table at `39966c3` | `66fe020a9fcd3d4894d39a85b01eb963296025aa05757d0f80825d82a3f76ec4` |

| Added counterfactual | Changed-source SHA-256 |
|---|---|
| `begin_records_unscoped_selection_proof` | `aa9d901e25c736305c7b3c5a93723ba17803e18f81c07d0ce55609cc7e31ac0f` |
| `raw_abandon_accepts_different_digest` | `a46a87b969be215e0bc4561c5ae6a4a48e0748217f907b00feec163bf4f090c7` |
| `raw_abandon_accepts_omitted_digest` | `2b59f570c6b18865cee53620f0fe7a5f894b332eac8fd1f2539554e44be624c9` |
| `pending_abandon_accepts_omitted_digest` | `269dda23cc0de285ef28596a00af8f35ba2454326ee6c814e948810f1fc05dee` |
| `pending_abandon_ignores_withdrawal_at_apply` | `8b01744706bf5741b7ccf1e967755f35184b70aa40bf92e994fd0453b9899e53` |
| `raw_abandon_ignores_withdrawal_at_apply` | `aaa10ff8136efaae9b7001b1f19fddd21844e2cf18dcc9b408928de00b987652` |
| `raw_release_accepts_different_proof` | `eeaa05f12aa7d5080182468c676afab4acb85f325dc372b64a5550bc3c6c1f13` |
| `raw_terminal_accepts_different_proof` | `62f0ae8e77fdd22a8a7c4e515fa736a8cc9fddefae7d12d3534c41124311f7f2` |
| `raw_release_ignores_withdrawal_at_apply` | `e678404423ae084bc368acad851e014aaf4fa2b131c9cdc087fa7c9743256aa3` |
| `raw_terminal_ignores_withdrawal_at_apply` | `6dd43b200a195c923dc98520e1f847a014978f03cd36ef09fd24f9de35c711e4` |

The protocol and host modules ran serially, in that order, through `PYTHONPATH=src:. nice -n 19 "$R/.dev/env/bin/python" -m tests <module>`. The protocol run wrote the table to a disposable path, and the worktree table was replaced after that run passed and the comparison was checked. Each log starts with the short HEAD, dirty-path count and digests of the files under test.

| Invocation | Exact result | Log SHA-256 |
|---|---|---|
| [`tests.test_gateb_protocol`](../../../../.dev/wip/i16c/r39/round11f-protocol.log) | `Ran 51 tests in 1803.656s` · `OK` | `5c0d9727dae9b5f395aa4be038781b5fe9f228aa29547f1124c1c0778a790e7e` |
| [`tests.test_gateb_host`](../../../../.dev/wip/i16c/r39/round11f-host.log) | `Ran 69 tests in 552.290s` · `OK` | `8cc468a2a88279f4bc00b94666d102c2ac54dd469c86a89393859d27649c2876` |

## Round 11g repairs

GPT-6.2 Sol implemented the product owner's model brief under SSDP 7.2.1. The checkout started clean at `04c3af7a4ceb629b1d931a624f0cca1900da6181`, which already contained round 11f. OD-3 binds 0.28 and its round 9 model. The changes here are proposed for the next model rebind. [Round 11f Claude check](UPMS_Gate_B_Round_11f_Claude_Check_2026-12-17.md) · [OD-3](UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md)

### Proposed proof rule

When a durable row or pending selection intent fixes a proof digest for a scope, every subsequent consultation of that check in the same scope must match the recorded digest. The shared lookup resolves the effective attempt and, where applicable, the role and generation, policy incident, selected release allocation or owner authorization. Existing origin, current-observation, actor and lock checks apply. A plan that uses a recorded proof carries the inputs to revalidate at apply. The phase-intent and written-selection paths use the same digest lookup in their existing apply checks. An effect that consumes a previously recorded receipt follows the receipt's existing identity and scope checks. An independent boot or readiness effect can still proceed when a later projection owes a proof. [Model](../../src/upms/gateb_protocol.py)

The recorded identities include the enrollment authorization, reader, image, write, selection or rescission, scratch removal or disposition, image disposition, accounting, release, terminal disposition, policy witness, exchange, replacement authorization and retained original. The producer must revalidate the underlying fact in the current observation while producing the same identity for the fact already fixed in the row. ABANDON additionally carries the attempt number on the attestation. The SELECTED and rescission row formats remain the same.

| Check exempt from durable digest equality | Reason |
|---|---|
| `PREPARE` | A fresh stopped-source, locks and capacity preflight. The preparation row stores the allocation bindings. |
| `OWNER_CLOSE` | A current owner-lock and mapping recheck. The manifest records the request identity. |
| `CLOSE_RESULT` | A current closure-attribution check. The completion stores the exact request and boot. |
| `FORENSIC_GUARD` | A current guard check. The corrected-selection plan pins it through apply, and no durable row stores its digest. |

| Finding | Repair and discriminator |
|---|---|
| F1 · IMAGE | The recorded `image` proof gates START admission, the pending intent append, raw STARTED authority projection and WRITE admission. Saved effects refuse substitution at apply. The model-only host replay also challenges raw projection and WRITE. |
| F2 · RETAIN | The recorded `retain_original` proof gates retained-intent projection and settlement, EXCHANGE admission and the existing CORRECTED recheck. Substitution also refuses the corresponding saved effects. |
| F3 · RELEASE | The recorded release digest and selected `aid-1` gate raw projection, settlement, both cleanup steps, ordinary serving and ADMIT, PREPARE and DEENROLL. Saved effects revalidate the recorded proof. |
| F4 · FIRST | Owner activation requires the digest in the enrolled row. First enrollment also matches the prior durable owner authorization. Owner apply refuses a replacement. |
| F5 · ABANDON | The no-write attestation must name the attempt. The second-attempt witness reuses the exact digest with an earlier or missing attempt at begin, append and raw projection. Both variants refuse. Existing origin, unknown-write and exact-digest checks remain in the path. |

### Sweeps and replay

The independent sweep identifies candidate proof checks from emitted row kinds and scoped durable facts. It substitutes a new digest for each consulted check through reconcile, serving and every applicable explicit command under shared and exclusive locks. At a dependent effect it also presents the substitute to apply under the actor’s required lock on the plan made with matching evidence. The owner-selected exploration runs the sweep at every numbered state. The focused version traverses ABANDON, FORWARD and CORRECTED through release and continues to de-enrollment where the custody rule permits it. Retained-original custody blocks CORRECTED de-enrollment.

| Sweep | States | Substitutions tested | Dependent decisions blocked | Saved applies refused |
|---|---:|---:|---:|---:|
| Focused paths | 243 | 10,157 | 78 | 40 |
| All owner-selected principal rows | 11,805 | 568,106 | 4,505 | 2,208 |

The focused sweep kills the four digest-binding mutants for IMAGE, RETAIN, projected RELEASE and FIRST. It also kills the generic apply bypass. The second-attempt witness kills the attempt-scope bypass. The final protocol run catches 107 mutant names over 105 distinct changed-source digests.

With matching proofs, each of the eight distinct newly bound automatic operations advances after process crash and separately after host restart. The focused replay reaches 14 placements per event across the three routes, with explicit owner disposition of old scratch generations where the existing restart path requires it. The inherited exploration also injects a host restart at every principal row and checks the existing bounded exits. The pre-WRITE restart fence remains in force for an unavailable bound scratch generation.

### Comparison with 11f

| Surface | Observed comparison and reason |
|---|---|
| Principal rows | All 11,805 numbered rows match byte for byte, including parents, decisions, serving, incident references and row-level rollback outcomes. The numbered rows have SHA-256 `173b493ac7bdb23012ca996572387c35341cffc8c8689917e2cc8f0b0b92c6d4`. The matching fixtures satisfy the same legal transitions. |
| Unknown-write, present-write, capture and policy overlays | The reconcile, serving, explicit admission and classification outputs agree in the three settings. Matching proof identities preserve the existing fence order, the eight written-selection continuations and the earlier independent recovery exits. |
| Lone principal rollbacks | The 360,131 placements per setting agree reason by reason. Each has 351,403 peer-detected, 2,990 trace-detected and 5,738 crash-equivalent placements. The repair uses the existing row facts and rollback order. |
| Unknown-write rollbacks | The 132,728 placements per setting agree reason by reason. Each has 130,346 peer-detected, 524 trace-detected and 1,858 crash-equivalent placements. The proof binding consumes the same positive or unknown write observation after the existing guards. |
| Other evidence counts | Inherited continuation omissions, terminal and evidence-loss exceptions, exit targets, injected rollback reasons and phase-intent decision-cut counts agree in all three settings. The additional substitutions run on the numbered owner-selected schedule. |

The regenerated table adds the sweep count and description and updates the executable hashes. [Round 11 table](UPMS_Gate_B_Protocol_Model_Reachable_States_Round_11_2026-12-17.md#round-11g-repairs)

### Boundaries and open work

This gate evidence examines decision admission, attribution, custody, serving, recorded proof identity and bounded recovery in the model, plus the disposable host replay and command shims. It excludes live proof producers and target writes, deployed owner operations, real encryption or filesystem durability, live first-access and last-use witnesses, arbitrary combined rollback or unbounded schedules, production custody and Gate C. I inspected the public upgrade's read-only `require_current_source` guard. A pending migration still refuses as `recovery_profile_unavailable` before the migration write. No subagents ran. The judgment relies on Gate B operation and recovery authority, with no consequential interpretation of accepted D1 theory–evidence formulation 1.22 or D2 retrieval method 1.11. A D1/D2 recorded-tension search was therefore inapplicable. [Public upgrade guard](../../src/upms/upgrade.py#L410)

**Possible SERIOUS CHALLENGE for 0.33 §B6.3 and B-0c.** The model proves refusal of a substitute and replay with supplied matching proofs. The live producers still owe an identity stable through legitimate restart and reacquisition, together with fresh attestation of the actual image and cut, original guard and custody plan, selected release allocation, and owner authorization or terminal disposition. The ABANDON producer owes positive first-write absence and original admissibility scoped to the exact attempt, target and observation lifetime. Transient boot, descriptor and acquisition details must not replace the canonical recorded identity. A producer that cannot re-establish that identity can strand an otherwise valid durable prefix. B-0c and dependent live coding stay held. OD-2, OD-5, SC-2's last-use/first-access witnesses and containment, real storage/custody qualification and Gate C are open. Claude owns proposal 0.33, integration and arranging cross-family review. The product owner owns the model rebind and ratification. [B-0 operation contracts](UPMS_Gate_B_B0_D1_Operation_Contracts_2026-12-17.md#automatic-reconciliation) · [0.32 disposition](UPMS_Migration_Contract_0_32_Gate_B_Disposition_2026-12-17.md)

**Variants and lineage.** Two round 11g model source revisions were executed after the inherited 11f baseline. The first added the shared lookup and was used in three focused invocations. Two exposed harness defects: the representative walk settled a deliberately open owner-close cut too early, and the oracle confused a different role's already recorded REMOVE digest with a first removal. The corrected focused sweep ran on that same model. The final model preserves fresh authorization for a new replacement scope within the same released attempt and prefers the projected disposition row when it exists. It ran the focused restart check and both full modules, with five executed protocol harness revisions across the focused and full invocations. The final host fixture revision ran in the host module. The final candidate was selected by dependent-effect refusal, the existing command and recovery assertions, matching-proof progress and schedule parity. The same 107 named counterfactuals ran on each of the two source revisions, with 105 distinct hashes on each base and 210 across the two bases. The physical settings and observations are inherited and all inputs are deterministic. There was no preprocessing, parameter fit or held-out selection. Earlier rounds' reported history remains in the preceding sections.

### Bindings and runs

| Artifact | SHA-256 |
|---|---|
| `src/upms/gateb_protocol.py` | `e98793bed41b06fd72a05b7e9d0f72f0a7a07b5608a11d2f7f0f622150c6be18` |
| `tests/test_gateb_protocol.py` | `0f3c31b7805336aa1c247e5bf064f69c3db7ff15f89da386ae3b2f9968361e6e` |
| `tests/test_gateb_host.py` | `3193369256898a0506b3bfb7671577cc2bcd00753af7427ee3597e898ddcbad8` |
| `src/upms/gateb_host.py` | `7af3b3fa1d48143311598364de6371b0bfece8f7025dc42497b6489a102c7e92` |
| `ops-draft/upms-luks.sh` | `0626b3b0dbe726fedeeb2580f828502adede0de09daa92f043622aa28eb4d43d` |
| `src/upms/upgrade.py` | `5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250` |
| `UPMS_Gate_B_Round_11f_Claude_Check_2026-12-17.md` | `6e9f161a9f1937f098da97bb9426d1bfe255c2f0727d359fba3132e2b32baf05` |
| `UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md` | `c16eb4dcb3068302ddf0d37e93b38f7758ab67dc157dc316da60cd7af7a24dfd` |
| `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md` | `25520f52d27ec4102cc6c38f3824d9b08982664c974f8b523248c6da8a7573f8` |
| `UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md` | `474e869aa5eb8b6a03a7eb52fd651d3ee458462bf4e07a2f0514322af0f96209` |
| `UPMS_Gate_B_B0_D1_Operation_Contracts_2026-12-17.md` | `77eff691391507b2bd5209ce9127b8832cd7f0c29d2b5d890c7ce35b6f0e0119` |
| `UPMS_Migration_Contract_0_32_Gate_B_Disposition_2026-12-17.md` | `fd53a8026952d9e67141cbcb0394fa7eecf79d3fb1fc454fd5c21c6c816a4ffb` |
| Round 11f table at `04c3af7` | `2e257e55e19c14ca05a9b3ec92771e73f9893ebef5ccf33664039706e83c9f92` |
| Regenerated round 11g table | `88976a2348e7272a3846d28aa1db581d596321f6299c32d9e409a080b455e8e5` |

| Added counterfactual | Changed-source SHA-256 |
|---|---|
| `image_ignores_recorded_digest` | `e90d885b39b070fa296e6f01e5b12dc06a7c13f45c5a9cd04d20147a86168e9a` |
| `retain_ignores_recorded_digest` | `24de96f55f59dae78ecdc32132ca45f8de442712b8589d3a95e0177c456cdd74` |
| `projected_release_ignores_recorded_digest` | `3e5b863d653d8566afa3254a3ddb48cd17ceb5844cd63bd3cbcc1aeffb946a9e` |
| `first_ignores_recorded_digest` | `6bb106e76811bea4e887c16b8163e6a08d8fe391c5a61485d81f30b06ca83c17` |
| `apply_ignores_recorded_digest` | `8f0cdd80ec693aad9a54114cb58da0c4986e6dcbed412c991cfae850a6bd9019` |
| `abandon_ignores_attempt` | `a8b02159400635b51af4eb1e6abf442472d29d5b395616f87f731f6bb3713ede` |

All invocations ran serially under `nice -n 19` with `PYTHONPATH=src:.` using `$R/.dev/env/bin/python -m tests`. The four focused invocations came first. The final protocol run generated the table at a disposable destination before the in-place replacement. Each log starts with HEAD, the dirty-path count and the executable file digests.

| Invocation | Exact result | Log SHA-256 |
|---|---|---|
| [Initial focused sweep and counterfactuals](../../../../.dev/wip/i16c/r40/round11g-focused-initial.log) | `Ran 2 tests in 0.028s` · `FAILED (errors=2)` | `1cb3c4500df23ff48b8bc069d89571602b8d1de2f953bbee58564233efc73603` |
| [Focused sweep and counterfactuals before role-scoping the oracle](../../../../.dev/wip/i16c/r40/round11g-focused.log) | `Ran 2 tests in 0.584s` · `FAILED (failures=2)` | `959dbd52e556b97f6f011beb2aee08d261e5639370a04e6a7b7865bf3014eee1` |
| [Corrected focused sweep and counterfactuals](../../../../.dev/wip/i16c/r40/round11g-focused-scoped.log) | `Ran 2 tests in 10.503s` · `OK` | `143fd76c58b6475d85286af80919732078b028224a60412313aa0c2d5606ae39` |
| [Focused matching-proof crash and restart](../../../../.dev/wip/i16c/r40/round11g-focused-recovery.log) | `Ran 1 test in 0.141s` · `OK` | `7e16de442dfca4d2ea4c2fda9855608dded29b8e8b72f5f8852248f73d1d7d21` |
| [`tests.test_gateb_protocol`](../../../../.dev/wip/i16c/r40/round11g-protocol.log) | `Ran 53 tests in 2048.978s` · `OK` | `f7a09a51a38d8209e52ecdee16417941688e1efc7891709f00339554836d9df3` |
| [`tests.test_gateb_host`](../../../../.dev/wip/i16c/r40/round11g-host.log) | `Ran 69 tests in 538.593s` · `OK` | `6a40a5e53266e947828a8e7253927881f0f57e7066def66243be473190e3a566` |

## Round 11h repairs

The implementing OpenAI agent records this candidate under SSDP 7.2.1 on clean round 11g HEAD `31fbf4076fd2c25f59811a325882ebc913f3b1c8`. The owner's brief authorizes this D4 model candidate. OD-3 binds proposal 0.28 and the round 9 executable. The 0.33 disposition proposes the rule for 0.34 §B6.3. [OD-3](UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md) · [0.33 review](UPMS_Migration_Contract_0_33_Gate_B_Sol_Review_2026-12-17.md#possible-serious-challenges) · [0.33 disposition](UPMS_Migration_Contract_0_33_Gate_B_Disposition_2026-12-17.md#sc-2-conflicting-current-attestations-accepted-model-round-11h) · [11g O2](UPMS_Gate_B_Round_11g_Claude_Check_2026-12-17.md#observations)

### Proposed readings and finding closure

| Finding | Repair and discriminator |
|---|---|
| SC-2 · First matching attestation won | The lookup collects distinct digests across every attestation with the expected origin and exact check and scope. More than one digest yields `conflicting_attestations`. Reconcile holds, ordinary admission returns false, and begin and saved effects that consult the lookup refuse. Equal-digest duplicates work at written selection and settled release. Both conflict orders hold at pending append, raw FORWARD and CORRECTED authority projection and their saved applies, with positively absent and unknown target-write observations. CORRECTED also tests each exchange, retained-original and forensic-guard proof independently. The disposable host replay tests raw FORWARD under both orders. The first-match mutant fails at all eight selection cuts. |
| O2 · Recorded scope could be treated as absent | The current attempt's RELEASE allocation and same-role REMOVE generation raise `recorded_proof_scope_mismatch` when the request differs from the recorded scope. The PREPARED binding fixes the scopes in lawful public trajectories. The direct guard regressions supply a matching-digest attestation for each wrong scope and independently kill each scope fail-open mutant. Distinct DISPOSE generations and POLICY incidents keep their existing scope rules. |
| Saved first-record plans | The uniqueness rule applies at every existing lookup, including unrecorded predicates and proof consultations at apply. The 11g distinction between first-record pinning and proofs rechecked at apply remains the proposed reading. The adapter still owes invalidation when evidence becomes stale or is withdrawn before an effect. |

### Conflict sweep and comparison with 11g

The substitution pass remains in place. The conflict pass traces the lookup scopes through reconcile, serving and explicit begins under shared and exclusive lifecycle acquisition. At each scope with a matching fixture proof it adds one contradictory digest, testing it before and after the original evidence bundle. Each saved effect is also traced during apply and challenged at its own consulted scopes. Ordinary serving has a boolean result and the matching reconcile call checks the named reason. Both sweeps exercise the 20 checks that the 11g sweeps consulted. Decision totals include lookups reached before later admission guards. Saved-effect cases cover 11 checks that the tested effects reconsult. The separate policy incident case checks both orders at supervisor sampling and owner-first witness planning. [Protocol tests](../../tests/test_gateb_protocol.py) · [Host replay](../../tests/test_gateb_host.py)

| Sweep | States | Substitution consultations | Substitution-dependent decisions blocked | Saved substitute applies refused | Conflict decisions refused | Saved conflict applies refused |
|---|---:|---:|---:|---:|---:|---:|
| Focused paths | 243 | 10,157 | 78 | 40 | 21,358 | 96 |
| Owner-selected principal rows | 11,805 | 568,106 | 4,505 | 2,208 | 1,207,502 | 4,448 |

All 11,805 numbered rows match 11g byte for byte, with SHA-256 `173b493ac7bdb23012ca996572387c35341cffc8c8689917e2cc8f0b0b92c6d4`. The regenerated table's content through the 11g section also matches byte for byte. All ten exploration reports match in each of the three settings after removing elapsed time. These include unknown-write admission and decision changes, present-write, capture and incident counts, phase-intent cuts, recovery targets and hold reasons. The lone ledger rollback classifications agree by reason at 360,131 placements per setting, with 351,403 peer-detected, 2,990 trace-detected and 5,738 crash-equivalent. The unknown-write overlay agrees at 132,728 placements per setting, with 130,346 peer-detected, 524 trace-detected and 1,858 crash-equivalent. The matching-proof crash/restart witness also agrees. No matching-proof differences were observed on these surfaces. A single current digest continues to take the same path through the recorded identity check. The changed table tail describes the new conflict pass and binds the updated executable files. [Regenerated table](UPMS_Gate_B_Protocol_Model_Reachable_States_Round_11_2026-12-17.md#round-11h-repairs)

### Scope and open work

The materiality criterion was whether evidence can authorize an effect, project authority, or admit serving, or whether single-proof recovery and rollback classification regress. This evidence covers the bounded finite model, both existing write observations at written selection, the inherited three-setting overlays and rollback schedules, and disposable host readers and command shims. It excludes live producers, physical first writes, kernel placement and last-use enforcement, live encrypted storage and custody, real sync and restart durability, arbitrary combined rollback or unbounded schedules, and Gate C. No subagents ran. I inspected the read-only public upgrade guard that maps a pending migration to `recovery_profile_unavailable` before a migration write. The judgment uses D3 custody and D4 Gate B lifecycle authority. It makes no consequential use of accepted D1 formulation or D2 retrieval, so the recorded-tension search for those authorities did not apply. [Public upgrade guard](../../src/upms/upgrade.py#L410)

**Possible SERIOUS CHALLENGE · D4, ratified 0.28 §B6.3.** The exact ratified round 9 model also selects the first matching attestation. The text specifies origin and scope and leaves conflicting same-scope digests to that executable. The owner's brief and 0.33 disposition support this candidate repair. The accepted binding still needs an explicit owner rebind after cross-family review. **Open producer challenge · 0.33 §B6.3 and B-0c.** Live producers still owe stable recorded identities after restart and reacquisition, current facts for those identities, positive attempt-scoped first-write observation, and plan invalidation before effect. A lawful settled release can hold when its identity cannot be reproduced. The model does not qualify those producers or resolve OD-2, OD-5, OD-8 or the §B3.2 placement/last-use witnesses. Claude owns proposal 0.34, integration and arranging cross-family review. The product owner owns ratification and rebind. [B-0 producer contracts](UPMS_Gate_B_B0_D1_Operation_Contracts_2026-12-17.md#attestation-producers) · [0.33 disposition](UPMS_Migration_Contract_0_33_Gate_B_Disposition_2026-12-17.md)

**Variants and lineage.** Round 11g is the baseline via its saved runs and table. One round 11h model revision ran in both focused invocations and both full modules. Two protocol harness revisions ran. The second added the POLICY conflict witness, a check-coverage assertion and table reporting. One host fixture revision ran. Each counterfactual run recompiled the same 110 named mutants over 108 distinct changed-source digests, including three new mutants. The decision criterion was refusal at the bound scope in both orders, positive same-digest controls, mutant discrimination and matching-proof compatibility with 11g. The probes are deterministic. The three profile settings and overlay inputs are inherited. No fitting, preprocessing or held-out selection occurred. Earlier searches and variants are recorded in the preceding evidence sections.

### Bindings and runs

| Artifact | SHA-256 |
|---|---|
| `src/upms/gateb_protocol.py` | `d295a5ac73fbf96cb7562d0dddc0398b6f6c47359b0ca072a30f4934730696b4` |
| `tests/test_gateb_protocol.py` | `27a4814a7b017e98099f97fcb54dd06ab558e2e3cf96dea5537043c0471c8c6d` |
| `tests/test_gateb_host.py` | `1f8a3db5edb677afb63f626cf6709fa1429ebbe50ab88a7153ffe9051ef30e9b` |
| `src/upms/gateb_host.py` | `7af3b3fa1d48143311598364de6371b0bfece8f7025dc42497b6489a102c7e92` |
| `ops-draft/upms-luks.sh` | `0626b3b0dbe726fedeeb2580f828502adede0de09daa92f043622aa28eb4d43d` |
| `src/upms/upgrade.py` | `5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250` |
| `UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md` | `c16eb4dcb3068302ddf0d37e93b38f7758ab67dc157dc316da60cd7af7a24dfd` |
| `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md` | `25520f52d27ec4102cc6c38f3824d9b08982664c974f8b523248c6da8a7573f8` |
| `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_33_Gate_B_Allocations.md` | `a0e334d652aca128344836fc1cbd8ec8a5b17328609c79d6c6f4b807877ea783` |
| `UPMS_Migration_Contract_0_33_Gate_B_Sol_Review_2026-12-17.md` | `1e5e9f810c3fd02d4b73af631397273e5602d85f3acf9cd1798331ee35acd37b` |
| `UPMS_Migration_Contract_0_33_Gate_B_Disposition_2026-12-17.md` | `4d9e03d93d1d39ad520739d52c78a6b2b3808bec9fd4d3c1a3f5e9dd89185a87` |
| `UPMS_Gate_B_Round_11g_Claude_Check_2026-12-17.md` | `49d05c06d33cbe149269a2e3dacb617922f5949da83c477958dbb273b5a74756` |
| `UPMS_Gate_B_B0_D1_Operation_Contracts_2026-12-17.md` | `77eff691391507b2bd5209ce9127b8832cd7f0c29d2b5d890c7ce35b6f0e0119` |
| `Round 11g table at HEAD` | `88976a2348e7272a3846d28aa1db581d596321f6299c32d9e409a080b455e8e5` |
| `Round 11g protocol comparison log` | `f7a09a51a38d8209e52ecdee16417941688e1efc7891709f00339554836d9df3` |
| `Regenerated round 11h table` | `ade187fd105fe60cef6ea8c8effa9e7e660d243bd9e80ffabd16a1cdad3e0964` |

| Added counterfactual | Changed-source SHA-256 |
|---|---|
| `first_matching_attestation` | `2c78c05ca4abb887b25bf75e784c259daab18da0e88e4a843009d14e4a0a0ef7` |
| `release_scope_fails_open` | `b73827c88ebecde33c325e00a1f4fc123d4ba65c94ac44ed91359b7d33495087` |
| `remove_scope_fails_open` | `223cce79178ef129b41c9c5939943ec2a502ac81cd6055f75b03925ba9ea814f` |

The two focused invocations and then both full modules ran serially with `PYTHONPATH=src:. nice -n 19 "$R/.dev/env/bin/python" -m tests`. The protocol run generated the table at a disposable destination. Each log starts with HEAD, the dirty-path count and the executable file digests.

| Invocation | Exact result | Log SHA-256 |
|---|---|---|
| [Focused selection, settled serving, scope, sweep and counterfactuals](../../../../.dev/wip/i16c/r41/round11h-focused.log) | `Ran 5 tests in 17.990s` · `OK` | `520741e2e32cbfe31e9f66e201965be727c6ac6d8e92ce9916e2ef004823a310` |
| [Final focused sweep, POLICY and counterfactuals](../../../../.dev/wip/i16c/r41/round11h-focused-final.log) | `Ran 3 tests in 17.879s` · `OK` | `328f3506cbac81f2e46bb7238308e7bd694d372ab466571a560f21914e7647de` |
| [`tests.test_gateb_protocol`](../../../../.dev/wip/i16c/r41/round11h-protocol.log) | `Ran 54 tests in 2166.819s` · `OK` | `1fab29c65cdfdd4100eb0729e3f401284067e7c2bd12dfb80122ac782c578af8` |
| [`tests.test_gateb_host`](../../../../.dev/wip/i16c/r41/round11h-host.log) | `Ran 69 tests in 544.216s` · `OK` | `8f5292903b09902a64383ec17d221b111ea067f8c4ba645091723294f1e799a8` |

## Round 11i repairs

The implementing OpenAI agent records this D4 candidate under SSDP 7.2.1. The owner’s round 11i brief authorizes the model and evidence work on clean round 11h HEAD `d8d68b20525cd019a7825c52b3171a310714267f`. Ratified 0.28 and its round 9 executable remain the OD-3 binding. The proposed 0.34 §B6.3 reading and Claude’s disposition identify the attempt-scope defect carried into round 11h. [OD-3](UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md) · [0.34 review](UPMS_Migration_Contract_0_34_Gate_B_Sol_Review_2026-12-17.md#other-findings) · [Disposition](UPMS_Migration_Contract_0_34_Gate_B_Disposition_2026-12-17.md#latent-abandon-scope-accepted-model-round-11i) · [Round 11h check](UPMS_Gate_B_Round_11h_Claude_Check_2026-12-17.md)

### Proposed readings and finding closure

| Finding | Repair and discriminator |
|---|---|
| ABANDON borrowed the previous attempt’s selection | The caller’s ABANDON scope follows the canceled attempt during rescission cleanup. The recorded lookup selects that attempt’s rescission by its preparation digest. The regression releases attempt 1 after no-write selection, prepares attempt 2 to L+J, and rescinds with a distinct digest. The attempt 1 digest is refused even when relabeled with attempt 2’s scope, and the attempt 2 digest matches. Both observations still plan the same cleanup and refuse ordinary serving. The effective-phase mutant reproduces the stale identity after rescission. |
| Other recorded identities need the same isolation | The shared lookup filters durable rows by the proof’s attempt before comparing their digests. Written selection supplies the attempt from its scope. Other attempt-local checks use the effective attempt unless a scope specifies another. A pending selection intent can supply only its own attempt’s identity. Owner disposition also distinguishes the bound attempt from unbound generation accounting under attempt zero. The regression exercises distinct digests and missing current rows for all 15 recorded attempt-scoped checks, plus a foreign pending intent and owner-manifest dispositions. The unfiltered-row mutant also fails the prospective rescission check before attempt 2 records its first ABANDON digest. |
| Equal fixture digests masked cross-attempt substitutions | The principal exploration and the disposable host model replay exercise attempt 2 with distinct digests. For later-attempt fixture identities the substitution sweep supplies the first-attempt digest in the current scope. The separate conflict sweep retains the matching proof and supplies a contradictory digest in both orders. |

### Comparison with 11h

The matching single-proof schedule retains all 11,805 numbered rows byte for byte. Their SHA-256 is `173b493ac7bdb23012ca996572387c35341cffc8c8689917e2cc8f0b0b92c6d4`. All ten exploration reports in each of the three settings match after removing elapsed time. The compared reports cover injected write, capture and policy observations, restart and decision cuts, ordinary and owner admission, hold reasons, exit targets and rollback classifications. The lone ledger rollback classifications agree by reason for 360,131 placements per setting (351,403 peer-detected, 2,990 trace-detected and 5,738 crash-equivalent). The unknown-write overlay agrees for 132,728 placements per setting (130,346 peer-detected, 524 trace-detected and 1,858 crash-equivalent). The matching-proof crash and restart witness also agrees. The second-attempt fixture digests change the proof fields and derived record hashes on those synthetic paths.

| Sweep | States | Substitution consultations | Substitution-dependent decisions blocked | Saved substitute applies refused | Conflict decisions refused | Saved conflict applies refused |
|---|---:|---:|---:|---:|---:|---:|
| Focused paths | 243 | 10,157 | 78 | 40 | 21,358 | 96 |
| Owner-selected principal rows | 11,805 | 568,106 | 4,505 | 2,208 | 1,207,510 | 4,448 |

The principal conflict count increases by eight, all for ABANDON. At rows 6 and 8 the fixture now supplies a matching proof for the canceled attempt. The sweep can therefore challenge the ABANDON and RESCIND command checks at each cut in both orders. Cleanup still takes its original step with a single matching proof, and its serving decision is still false. The regenerated table reports the current conflict count in its conflict-sweep section. [Round 11i table](UPMS_Gate_B_Protocol_Model_Reachable_States_Round_11_2026-12-17.md#round-11i-repairs)

### Scope and open work

The materiality criterion was whether the wrong identity could be consulted for a recorded proof, whether the correct identity remained usable, and whether single-proof authority, cleanup, admission or rollback behavior changed. These results cover the bounded finite schedules, scoped substitutions and conflicts, two new mutants, and the disposable host reader and command-shim replay. Live proof producers, kernel placement and last-use enforcement, physical first writes, encrypted allocation and key custody, actual sync and restart durability, arbitrary combined rollback, unbounded schedules and Gate C were outside the examined envelope. The public upgrade refusal before migration write was checked by reading the read-only validation path in `upgrade.py`. The test modules use disposable state. No subagents ran. The judgments use D4 lifecycle and D3 custody authority. There was no consequential reliance on accepted D1 formulation or D2 retrieval, so their recorded-tension search did not apply. [Public upgrade guard](../../src/upms/upgrade.py#L410)

**Possible SERIOUS CHALLENGE · D4, ratified 0.28 §B6.3 and OD-3.** The exact round 9 executable bound by OD-3 still has first-match proof selection. Its source at `d2c95c2` matched the ratified SHA-256 `73ba11a525b5b5f98de386652bbc63cfea3222017ef2ab594670812baf52af22`. The candidate repair awaits explicit owner rebind through OD-8 after cross-family review. **Existing 0.34 §B3.2 challenge.** The late placed launcher may strand owner close. Claude’s disposition routes the bounded close, nonblocking launcher and witnesses to 0.35. Live producer canonical identity, effect-boundary invalidation, positive first-write observation, the Stage L placements and close witnesses, and OD-2 and OD-5 remain open. Claude owns proposal 0.35, integration, commit and arranging cross-family review. The owner holds ratification. [0.34 review](UPMS_Migration_Contract_0_34_Gate_B_Sol_Review_2026-12-17.md#possible-serious-challenges) · [0.34 disposition](UPMS_Migration_Contract_0_34_Gate_B_Disposition_2026-12-17.md)

**Variants and lineage.** The 11h baseline is the saved executable evidence and table at the starting HEAD. One 11i executable model and one host fixture revision ran. Three protocol harness revisions ran. The first used nonserializable enum values in synthetic row bodies. The second encoded the string values and exposed an early refusal from the unfiltered mutant. The final revision asserted the positive first-record lookup before planning and added an owner-manifest discrimination. In the final suite 112 named mutants were exercised over 110 distinct changed-source digests, including both new mutants. Diagnostic repetitions of the same source digests do not add distinct mutants. The three profiles and overlay inputs are inherited. The selection criterion was successful matching proof resolution, refusal of cross-attempt identities, mutation discrimination and matching-proof compatibility with 11h. No fitting, preprocessing, parameter selection or held-out reuse was involved.

### Bindings and runs

| Artifact | SHA-256 |
|---|---|
| `src/upms/gateb_protocol.py` | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `tests/test_gateb_protocol.py` | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |
| `tests/test_gateb_host.py` | `db7d9db1b3981a66199bd590827a2453d40bf8354ea63eaaa78c2393b062181d` |
| `src/upms/gateb_host.py` | `7af3b3fa1d48143311598364de6371b0bfece8f7025dc42497b6489a102c7e92` |
| `ops-draft/upms-luks.sh` | `0626b3b0dbe726fedeeb2580f828502adede0de09daa92f043622aa28eb4d43d` |
| `src/upms/upgrade.py` | `5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250` |
| `UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md` | `c16eb4dcb3068302ddf0d37e93b38f7758ab67dc157dc316da60cd7af7a24dfd` |
| `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md` | `25520f52d27ec4102cc6c38f3824d9b08982664c974f8b523248c6da8a7573f8` |
| `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_34_Gate_B_Allocations.md` | `79e436fd904e0fc903204e28603be308a762f9c1b3ad63441048210979a3492a` |
| `UPMS_Migration_Contract_0_34_Gate_B_Sol_Review_2026-12-17.md` | `b91dda510bcae15fc10826aff92452b3de0af3ce9e5b22142ad35356c9ab5a97` |
| `UPMS_Migration_Contract_0_34_Gate_B_Disposition_2026-12-17.md` | `7c34946c6b99c97b99b0ba4a9fb6a6f1bfdcbec874f2283ebdc387da8ccb35e2` |
| `UPMS_Gate_B_Round_11h_Claude_Check_2026-12-17.md` | `3db98f4699d7afcf1fc830d59886b2adccacc8168325df345bad21d4c2e9c010` |
| Round 11h table at HEAD | `ade187fd105fe60cef6ea8c8effa9e7e660d243bd9e80ffabd16a1cdad3e0964` |
| Round 11h protocol comparison log | `1fab29c65cdfdd4100eb0729e3f401284067e7c2bd12dfb80122ac782c578af8` |
| Regenerated round 11i table | `6ce9cb7766b42aad93cc274974d24f08e7666341633511e20df89b8ac7b0b428` |

| Added counterfactual | Changed-source SHA-256 |
|---|---|
| `recorded_rows_ignore_attempt` | `3313208756bb36efb2b7b329d69e9ac1cc922d8ab4260ffb93d74884b3cc5196` |
| `recorded_rows_follow_effective_phase` | `59a974eca79944f3de47472ffcc20b845e6f349e3f65c1b9c94239730abfd9c8` |

Both final modules ran one at a time with `PYTHONPATH=src:.` and the repository's `.dev/env/bin/python -m tests` under `nice -n 19`. The protocol run wrote the table to a disposable path before publication. Each log begins with the short HEAD, dirty-path count and tested file digests. The diagnostic runs used the same protocol module with `-f -v`. The two interrupted runs were stopped after an early error report and produced no completed suite verdict.

| Invocation | Exact result | Log SHA-256 |
|---|---|---|
| [`tests.test_gateb_host` (initial fixture binding)](../../../../.dev/wip/i16c/r42/round11i-host-initial.log) | `Ran 69 tests in 543.328s` · `OK` | `1d4365613b656cf45a9935b323fb27761b4443c0fc30bc97d5935fbf97d2ba7b` |
| [`tests.test_gateb_protocol` (first interrupted run)](../../../../.dev/wip/i16c/r42/round11i-protocol-interrupted.log) | Interrupted after fixture errors, exit `130` | `a0a7414fded071d6fd9ecf2e6ab7b7ebf8b332b0715d4468ba121002815371ca` |
| [`tests.test_gateb_protocol -f -v` (record-codec diagnostic)](../../../../.dev/wip/i16c/r42/round11i-protocol-diagnostic.log) | `Ran 5 tests in 0.122s` · `FAILED (errors=1)` | `3895f7257cbba67bb0cb65d3043d12230d891174d551c09ea497310dacb34a5e` |
| [`tests.test_gateb_protocol` (second interrupted run)](../../../../.dev/wip/i16c/r42/round11i-protocol-mutant-interrupted.log) | Interrupted after mutant-oracle error, exit `130` | `27631231b667698035d3edb58cff9573d67415db6605c870c368fc50f548ba79` |
| [`tests.test_gateb_protocol -f -v` (mutant-oracle diagnostic)](../../../../.dev/wip/i16c/r42/round11i-protocol-mutant-diagnostic.log) | `Ran 5 tests in 3.966s` · `FAILED (errors=1)` | `98bf7a0e8e78be2b402a6af8faebf3e7fd3cef6246810b4f36f5dc79bb5a17ee` |
| [`tests.test_gateb_protocol` (final)](../../../../.dev/wip/i16c/r42/round11i-protocol.log) | `Ran 55 tests in 2056.213s` · `OK` | `f8741b73b6fc209e6794f7cd75ee19a5310d99830d28acfdff73aea57616a087` |
| [`tests.test_gateb_host` (final)](../../../../.dev/wip/i16c/r42/round11i-host.log) | `Ran 69 tests in 541.107s` · `OK` | `c3bec773ab15a307715ee7269026f81ff75d1bf2a2d1af7d9f226cb846b6edce` |
