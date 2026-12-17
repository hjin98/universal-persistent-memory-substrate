# UPMS Gate B B-0 · D1 · Operation contracts

**Author** GPT-6.2 Sol, OpenAI, AI  
**Status** B-0 deliverable, pending cross-family review  
**Date** 2026-12-17  
**Governing protocol** SSDP 7.2.1

| Bound source path | SHA-256 |
|---|---|
| `workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_4.md` | `62796b008ac5851847fd8a826eff352282c60047f3fda14860bb1da08f54f2cd` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_4_Sol_Review.md` | `ab96618b925bc98b3b7d14243854881c718c1cc513b966f839c931164f81ffe0` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md` | `25520f52d27ec4102cc6c38f3824d9b08982664c974f8b523248c6da8a7573f8` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md` | `c16eb4dcb3068302ddf0d37e93b38f7758ab67dc157dc316da60cd7af7a24dfd` |
| `workplans/active/UPMS_Gate_B_B0_D2_Owner_Producers_2026-12-17.md` | `783b79c5d6a4eafa441c36e9dc0e70e71e2a76bb8f06f97afd6d851de0146bd9` |
| `workplans/active/UPMS_Gate_B_B0_D6_Lock_Descriptor_Lifetimes_2026-12-17.md` | `37539d6dd371c6cfa0455f995a869dd0c7854a30df6616fbd19e695b70a1a593` |
| `src/upms/gateb_protocol.py` | `73ba11a525b5b5f98de386652bbc63cfea3222017ef2ab594670812baf52af22` |
| `src/upms/gateb_host.py` | `7af3b3fa1d48143311598364de6371b0bfece8f7025dc42497b6489a102c7e92` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md` | `e73755e849c827b628f19f00ba6fed65e803897701620d0c2078d33c2560f417` |
| `tests/test_gateb_protocol.py` | `1b9a0cc0032f9ab56708c3a4d6f1dc78b18e8bc358deb3d1423b79d3cf16efc3` |

## Observation and effect rules

S is the supervisor through its adapter. O is the owner tool. Each row names the model value. Explicit rows use the Action member name. S uses shared lifecycle acquisition and O exclusive acquisition on the same inode. When the model proposes another actor's step, the current actor stops and that actor independently observes and plans under its own acquisition. In order **i**, the effect actor obtains fresh evidence, plans with the named entry, validates with apply and executes precisely the attributed effect. In order **ii**, O authorizes and executes the physical effect under exclusive exclusion, then calls apply for the completed observation. In order **iii**, the physical actor first obtains independent authority for the operation and completes action and syncs. The recording actor then freshly plans, validates and records the resulting fact under its own applicable exclusion. Each subsequent observation joins independently read stores with fresh host observations and only the receipts still valid in the current process and descriptor acquisition. No continuation uses Step.after as state. apply checks stale State, actor, lock, S acquisition, applicable policy and registration preflight. It does not repeat general attestation checks. A fresh applicable plan must follow proof validation before the effect, with exclusion through use. Reacquisition, changed policy, substituted proof, changed scope or lost receipt invalidate dependent work. [UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_4.md:50–89](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_4.md#L50) [UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_4_Sol_Review.md:9–19](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_4_Sol_Review.md#L9) [gateb_protocol.py:452–520,578–596,1294–1335,1821–1855](../../src/upms/gateb_protocol.py#L452)

Unless stated otherwise these are contracts for a future enforcing path. D2 and Exit Trace identify producers that remain missing. A needed value without a valid producer causes refusal before the dependent effect. A failed, ambiguous or unsynced write retains the fence. Reasons below use the model when named and describe the real-boundary refusal otherwise.

| Restart input or evidence | Producer and boundary | Missing, stale or conflicted |
|---|---|---|
| Stable instance, profile, owner enrollment line and ledger locator | independently provisioned stable instance identity and owner-authenticated manifest read under lifecycle lock. For first authorization only, O supplies the exact pending line and known-empty slot. Profile is OD-3 plus OD-4/7. The bound initial constructor describes initial observations only. | no owner authorization, expected enrollment missing or enrollment binding mismatch. No inferred locator from current allocation, no initialized empty ledger or readiness at restart. |
| Ledger and policy log, including digests, hash chain and independent expected tails | S decodes physical records and reads independently surviving trusted heads under serialized compare-and-append. D2 identifies missing live producers. | ledger missing or chain broken, policy history missing. Never derive expected head from surviving rows. |
| Container authority, journal, stage marker, retained intent | S reads exact stores on the pinned custody parent and exact allocation slots, including negative existence checks and binding to phase and attempt. An observed fence is additional custody. | hold on missing required rows, unexpected residue, malformed record or ambiguous projection. |
| Scratch role set, generation serial, opening, current, mapping, retired/tainted generations, close intents, completions and request | O manifest and independent serial survivor, O boot and close records, S request writer/reader, current descriptor chain measurement and observed boot. Canonical role names must translate without scope loss. | unknown topology, missing history or role, mismatched filesystem, unproved absence, missing close/taint/completion or successor lineage. |
| Restore event history and serial | O records exact OD-4 body and supplies separately verifiable serial that survives loss of its newest event. | restore history missing, or owner restore pending provenance even if all local records agree. |
| Readiness and booting | kernel boot identity, O boot/open prefix and readiness marker, S descriptor-root chain observation on every allocation. Ready marker must bind exact owner generation set. | missing, late or partial mounts, owner state unreadable, boot/marker mismatch. No stale marker after reboot. |
| Directory, filesystem, protection, object and session, nonce paths | held descriptors, current mount and sysfs chain, descriptor filesystem UUID and inode generation with O metadata_csum measurement, verified stopped system identifier for applicable roles, actual nonce bytes and entries. Fresh session token for every acquisition and every descriptor loss. | unknown chain, wrong slot/allocation, missing generation, wrong or extra nonce, same-session replacement, lost descriptor outside applicable OD-7 route. Device and mount numbers are session-only. |
| Policy guard, incident, affected set, taint, projected incident | O incident/guard and generation records, S policy log and independent tail, kernel/process checks from H, exact affected set including open-intent generations. S's staged sample is process-local. | unknown sample or history blocks ordinary work. Unprojected durable S witness holds for exact owner action. |
| Owners' dispositions and replacement authorization | O authenticated records read and matched to enrollment, attempt/release head, role, generation, exact scope and applicable prior request and removal bindings. Validate tuple before model handoff. | absent/conflicted proof or scope, lost owner disposition, inactive/mismatching enrollment. Retain inventory and fence. |
| Evidence inputs besides attestations | lifecycle mode/session from verified lock acquisition, policy clean from live checks, nonces from S cryptographic randomness at capture, request IDs from S unused exact authorization identity, unique filesystem IDs from O reservation before opening. Evidence.state binds actual same observation. | no evidence on wrong session or stale State, missing proof, nonce or ID, duplicated request or filesystem identity. |
| Nonce sync receipts | actual file/parent sync return on the exact held binding within current descriptor session, tracked by S in memory. Fresh observations of visible names supplement receipts. | sync failure, crash, changed binding or renewed intent discards receipt. Visible final name alone cannot advance registered. |

[gateb_protocol.py:152–224,271–399,425–452,621–765,916–1010,1135–1215,1840–1855](../../src/upms/gateb_protocol.py#L152) [gateb_host.py:287–450,502–623,641–789](../../src/upms/gateb_host.py#L287) [UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md:45–72,77–111](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md#L45)

## Attestation producers

Each digest binds origin and actual checked role, generation, incident or allocation where applicable. Check membership and digest syntax alone cannot establish provenance. O's signed-off or authenticated facts reach S read-only. Gate C corroboration, when lawful, is consumed and checked by S for the S-origin attestation that round 9 expects. Every row refuses if the named producer is unavailable or the measurement does not bind this exact observation. [gateb_protocol.py:71–91,370–399,578–596,1483–1508](../../src/upms/gateb_protocol.py#L71) [UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md:49,97–102](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md#L49) [UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md:44–73](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md#L44)

| Check | Producer and exact authority | Consequence of failure |
|---|---|---|
| FIRST | O authorizes exact enrollment and proves known absence with provisioned empty slot and actual S projections/ledger. | no authorization, enrollment or activation |
| PREPARE | S verifies stopped source, cutover/runtime/lifecycle exclusion, pinned topology and capacity, preflight revalidated at nonce intent apply. | no preparation, intent or renewal |
| IMAGE | S real isolated capture/restart verifier, verified archive signer, authenticated owner kit and exact durable domain, purpose, cut, one admitted image/ciphertext and oracle. O unlocks kit. | no image binding/start/projection |
| WRITE | S rechecks exact cut, allowed target and writable admission under exclusion after settled start. | no first-write authority |
| ABANDON | S independently proves no durable start where required, no write (known prefix), and original admissibility on pinned source by M4/M7. Recheck sealed oracle if present. | retain fence and every copy. Registration alone cannot select or rescind |
| FORWARD | S and qualified stopped reader measure complete plan, cut, registry, log and permitted changes. | no forward selection or revalidation |
| CORRECTED | S verifies Gate C's synced move, guard, corrected validation and credential binding. | no corrected selection or revalidation |
| REMOVE | S measures exact bound scratch paths physically gone, all children reaped and each affected parent synced under §B4.2. Scope disjoint from protected inventory. | no removal fact or request |
| OWNER_CLOSE | O validates boot or exact mapping, request, generation and locks and obtains exact current S ledger facts. | no close, boot, successor or completion report |
| CLOSE_RESULT | O separately attributes same-boot absent mapping to the exact authorized close, with observed completed action and surviving request-bound attribution. | no completion from absence, crash or reboot alone |
| DISPOSE | O positively accounts for key and every copy in the exact mapping-unavailable or retired-tainted scope, conditionally on policy continuity. | retain unknown bytes/key and fence |
| IMAGE_GONE | S observes actual synced absence on bound inventory with recovery revoked and separately approved positive disposition under OD-5. | no image disposition even if names are absent |
| ACCOUNT | qualified selected-allocation publication coordinator supplies matching durable mirror or no-write read-only projection and required credential facts. | no accounting/release |
| RELEASE | S revalidates settled selection and exact selected aid-1, copy/key/accounting and release/fence prerequisites. | no release or fence cleanup |
| TERMINAL | O verifies terminal disposition against surviving exact S history and custody. O is the origin even when S appends de-enrollment. | no terminal ledger or manifest transition |
| POLICY | S host/process sampler and affected-generation measurement, or S verifies exact authenticated O-first incident and produces its incident digest. | unknown history/scope holds. Unclean sample takes its own branch |
| READER | S verifies qualified isolated reader and all protected sinks, descriptor lifetime and key boundaries. | no reader launch, see D6 |
| EXCHANGE | S verifies Gate C prebinding of both allocations and observed move with parent sync under both locks. | no exchange fact |
| REREGISTER | O confirms fully released custody, no retained intent and exact eligible replacement tied to release head, with active slot unchanged. | no replacement authorization |
| RETAIN | S verifies qualified original guard and exchange plan against the original cut and intent. | no retention fact/projection or exchange |

## Explicit supervisor actions

For append rows the post-observation is a decoded exact new durable row and its independently observed expected tail unless a different store is named. External inputs include the producers in the preceding tables. Append-only rows all depend on the unresolved D2 tail contract.

| Action and order | Preconditions and current authority | Effect and next observation | Refusal or discriminating case |
|---|---|---|---|
| ADMIT · no effect | under fresh S admission lock/clean sample, may_serve requires settled proceed and active enrollment with no effective phase or released phase | begin can validate an explicit admission check, with no mutation. Admission is observed through actual locked State for the real ordinary entry. | ordinary_entry_held, including settled prepared |
| ENROLL · i | matching pending line, FIRST, clean ready set, known empty and no unresolved taint/request/attempt residue | enrolled row and unchanged pending owner line until O activation | pending owner line and clean host required |
| PREPARE · i | PREPARE, settled empty or released, no retained intent, never-bound current scratch generations, captured slots and new nonces | prepared append binds attempt and role captures, observe projections separately | previous attempt, reused scratch or failure of pin refuses |
| RESCIND · i | ABANDON, exact L or L+J before barrier, no later projection, residue or nonce intent | rescission append, observe old effective phase and exact cleanup obligations | cannot clear after A or any settled barrier |
| INVENTORY · i | settled prepared, exact bound current scratches, no disposition, actual protected copy plan before bytes | inventory append and actual prospective path/copy binding | active prepared copy plan required, inventory must predate capture/stage bytes |
| READER · i | prepared inventory and available scratch, READER, no prior reader authorization | reader_authorized append. Launch separately rechecks D6 and sinks | no qualified pinned child means no launch |
| IMAGE · iii | authorized reader, independently perform/verify the sealed publication under capture authority, IMAGE, available bound set | image fact records exact already verified image. Observe bound image/cut and append | reject rebinding or missing image evidence |
| START · i | prepared inventory, authorized reader, same verified image and IMAGE | migration_started append. Later phase projections must settle | no image reuse or writable connection on prefix |
| WRITE · i | settled STARTED, WRITE, available bound set, no prior first-write record | migration_write append. Actual database write requires separate immediate authority at real target | no SQL effect on stale proof. Bridge to real first-write cut remains a D4/Gate C dependency |
| RETAIN_ORIGINAL · i | STARTED after migration_write, RETAIN and no existing intent | retain_original append, later intent projection | guard/exchange plan missing or failed original unestablished |
| ABANDON · i | prepared with no durable STARTED, ABANDON, no conflicting selection/exchange/intent | selected original, irrevocable on durable append, then exact projections | losing admissibility or no-write proof after planning still prevents write |
| FORWARD · i | STARTED, migration_write, FORWARD, no corrected exchange or retained-intent conflict | selected original based on proved success | no success inferred from healthy registry |
| CORRECTED · i | STARTED plus first write, settled retained intent and attributed exchange, CORRECTED | selected stage with exact historical binding | no selection without synced exchange/guard/credential proof |
| REMOVE_PATHS · iii | exact bound current scratch, §B4.2 durable selection or verified no-write abandonment, every child reaped, no protected inventory overlap. Model append requires settled selected and REMOVE. | S physically removes/syncs first under its own authority, then appends scratch_paths_removed exactly once | no unlink from planned fact. No append on unknown result |
| REQUEST · i | settled selected, removal fact, same current generation, unused exact request ID | retirement_request authorization append. Own publication follows | no request for wrong role, generation or unordered removal |
| ADOPT · i | settled selected and exact completion/request with ready, fresh, untainted unadopted successor | retirement_ack atomically records exact request and adopted successor | successor alone is insufficient |
| RETIRE_IMAGE · iii | selected, separately authorized physical removal and syncs, IMAGE_GONE, no prior disposition | image_retired append records only completed disposition | OD-5 pending or uncertain bytes/authority holds at unlink and append |
| SEAL · i | settled selected, verified image retirement and all exact scratch/copy/key dispositions | sealed append and later projections | dependency on OD-5 and complete terminal evidence |
| ACCOUNT · i | settled seal, ACCOUNT, immutable selection and appropriate mode | accounted append binds read-only projection for abandonment or matching terminal mirror | canonical write forbidden on no-write route |
| RELEASE · i | sealed, accounting, both fences, all dispositions, RELEASE for exact selected aid-1 | released append carries the selected allocation, projections and cleanup follow | uncertain/moved selection or absent pre-settlement fence holds |
| DEENROLL · i | released, no retained intent, TERMINAL from O | terminal ledger record, then O updates manifest | no new enrollment shortcut |
| REREGISTER · i | fully released, all scratch closed, no retained intent, changed eligible persistent roles outside selected live, exact O authorization and captured bindings | re_registration append then nonce protocol | post-release blocker. Selected live slot replacement has its own hold |
| EXCHANGE · iii | Gate C prebinds both allocations/publication under both locks. STARTED settled plus retained-original settled. Observed exact move and parent sync, EXCHANGE | exchange fact only after actual move and sync | no first physical move from this model action or from guessed slot identities |

[gateb_protocol.py:1474–1508,1527–1837](../../src/upms/gateb_protocol.py#L1474) [UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md:49–50,75–83,95–106](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md#L49)

## Explicit owner actions and interfaces

All O writes are exclusive and must be read back in the owner domain with scope and independently checkable history. D2 records which revision 7 paths support only the never-enrolled subset.

| Action/interface and order | Preconditions and current authority | Effect and next observation | Refusal or distinguishing case |
|---|---|---|---|
| AUTHORIZE · i | FIRST, known clean absence, provisioned empty ledger, healthy host and exact pending line | owner pending line, re-read slot/line and no enrolled row | known absence or positive owner authorization required |
| CLOSE · i | settled selected, both fences and exact present mapping/request, OWNER_CLOSE, no overlapping close | if ready exists, withdraw_retirement_readiness first. Fresh explicit CLOSE then records exact close intent, verified in owner store | absence is no close authority. No physical close in this action |
| withdraw_retirement_readiness · O/i (CLOSE branch) | same fresh CLOSE authority and an observed current readiness marker, with no competing retirement | withdraw and sync the O marker. Reobserve absence and the exact current request before a fresh explicit CLOSE may write its intent | no physical close or completion from withdrawal |
| DISPOSE · i | settled prepared/started/selected, fences, allocation, current ready set, old exact unavailable retired-by-restart or tainted generation and matching request if present, DISPOSE | owner tuple for exact attempt, role, generation, taint, request/removal, incident and proof | absence of mapping alone does not discharge every copy |
| RESOLVE_UNBOUND · i | retired tainted generation outside bound set, DISPOSE, no existing resolution | attempt-zero owner disposition, observed as unbound owner fact | never projects as attempt disposition |
| AUTHORIZE_REREGISTER · i | REREGISTER, fully released/no retained intent, exact eligible changed slot set | owner release-head and replacement-scope authorization | no authority for selected slot or active retained custody |
| PROJECT_POLICY · i | current durable pending S witness, valid owner/ledger history, known affected generations | owner withdraws ready, records exact guard, incident and projected ID | no taint by assertion or conflicting incident |
| record_owner_restore (record_restore) · i | O exact unique OD-4 event under exclusive lock, pre-withdraw readiness per §B0.5, verify owner history | record event/serial, observe absent readiness and no backing replacement | revision 7 split prefix holds. See D2 for model representation gap |
| withdraw_policy_readiness · i | O valid current marker, actor authority, before owner sampling | remove own marker and sync parent. Observe absent readiness | no access to S writes |
| record_policy_incident · i | O failed sample, valid policy history, ready absent, exact affected set, no duplicate/concurrent S witness | independent owner guard and incident set, observe live/open-intent scope | missing/stale scope or prior incident holds |
| retirement_completion · observation only | exact rechecked O request, valid history, same enrollment and recorded completion | read/re-report current exact durable completion | unknown/incomplete or substituted request refuses |

[gateb_protocol.py:135–143,1527–1567,1586–1662,1675–1683,1798–1809,1865–1937](../../src/upms/gateb_protocol.py#L135) [UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md:43,72,79–83](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md#L43)

## Automatic reconciliation

All S rows require applicable locked observation and fresh reconcile, then apply before contract effects, except the physical-first rows explicitly marked. A record or projection returned for O is an owner action under exclusive lock and O's independently inspected facts. S never performs it. Rows listing multiple literal operations cover each separately in the sequence shown, one effect at a time.

| Operation(s), actor and order | Fresh prerequisites and producer | Effect and next observation | Refusal or prefix distinguished |
|---|---|---|---|
| activate_enrollment · O/i | FIRST and matching pending line with sole enrolled row | re-read owner active line and unchanged ledger | pending_enrollment_unverified |
| mark_enrollment_terminal · O/i | prior exact settled release, de_enrolled ledger and TERMINAL | read terminal owner line, history retained | no re-enrollment |
| project_prepared_journal · S/i | exact prepared ledger with prior A, no J | publish J and re-read digest | no capture authority |
| project_prepared_authority · S/i | L+J exact and no premature marker | publish A and re-read | no inference if J is lost after A |
| install_stage_fence · S/i | exact L+J+A, pinned stage slot | publish marker, read exact attempt | mismatched/moved stage holds |
| settle_prepared · S/i | exact L+J+A and marker | prepared_settled append | inconsistent settled projection holds |
| project_migration_started_authority · S/i | exact STARTED ledger, prior A/J and stage fence, IMAGE | publish A and re-read | image_revalidation_required |
| project_migration_started_journal · S/i | exact new A, previous J and stage fence | publish matching J and re-read | phase journal mismatch |
| settle_migration_started · S/i | exact A/J and stage fence | migration_started_settled append | no writable admission from partial prefix |
| project_selected_authority · S/i | prior projections and stage fence, exact selection producer ABANDON, FORWARD or CORRECTED | publish selected A, observe exact row | selection_revalidation_required |
| project_selected_journal · S/i | exact selected A, old J and matching fence | publish J and observe | stale/missing J holds |
| settle_selected · S/i | exact selected A/J and marker | selected_settled append | durable selection is irrevocable even if settlement fails |
| project_sealed_authority · S/i | exact sealed row, prior A/J and fence, all scratch dispositions | publish A and re-read | missing terminal obligations holds |
| project_sealed_journal · S/i | exact sealed A, old J and stage fence | publish J and re-read | stale J holds |
| settle_sealed · S/i | exact sealed A/J and fence | sealed_settled append | earlier prefixes cannot account as settled |
| project_released_authority · S/i | exact released row, old A/J, marker and RELEASE recheck | publish release A, read back | neither fence may disappear yet |
| settle_released · S/i | exact A, both fences, exact selected aid-1 RELEASE | released_settled append | either absent fence before this point holds |
| clear_released_journal · S/i | settled release, RELEASE on selected allocation | unlink exact J, sync and observe absence | no cleanup from release alone |
| clear_released_stage_marker · S/i | settled release and RELEASE, observed J absent, exact marker | unlink marker, sync and observe absence | retained-original intent is outside cleanup scope |
| clear_rescinded_journal · S/i | canceled head, exact surviving prior A and pins, no marker | unlink canceled J, sync and observe absence | rescission_cleanup_unverified |
| finish_rescission · S/i | same exact rescinded scope and J absent | rescission_clean append | cannot manufacture old authority |
| project_retained_original_intent · S/i | exact retain fact, RETAIN, pinned original | publish and re-read retained intent | no substitution by stage or successor |
| settle_retained_original_intent · S/i | exact matching intent and RETAIN | original_retention_settled append | stale intent holds |
| begin_nonce_registration · S/i | correct captured/pinned object and empty nonce paths, or OD-7 fresh persistent pin with full equality, PREPARE at plan and apply | append new nonce intent, observe actual paths/session | no same-session replacement or lost scratch intent authority |
| resume_nonce_registration · S/i | eligible persistent OD-7 route with recognized paths, freshly pinned full capture equality, PREPARE twice | append renewed intent, discard prior receipts | no continuation against wrong scope or unknown nonce |
| write_nonce_temporary · S/i | exact held current intent, both paths empty | create expected temp via descriptor, re-read exact contents | unknown temp/final holds |
| remove_partial_nonce_temporary · S/i | held intent and only recognized partial temp | remove exact temp, observe absence, discard receipts | no sweeping unknown path |
| sync_nonce_temporary · S/i | exact temp and held intent/session | successful file sync creates local receipt, next observes actual temp | crash or failure loses receipt |
| rename_nonce · S/i | exact temp and current temp-sync receipt | rename exact temp to final and observe actual names, discard obsolete receipts | prior session receipt cannot authorize rename |
| sync_visible_nonce · S/i | exact visible final and held current intent | current file sync receipt and re-read final | visible final does not imply synced |
| sync_nonce_directory · S/i | current file receipt and held exact final | parent sync receipt in same session | no inferred parent sync |
| mark_registered · S/i | exact final, both current final/parent receipts | registered append and re-read. Clear receipts | no stored receipt on restart |
| record_restart_retirement · O/iii | O boot owner proof, new boot, verify prior mappings absent or close under boot authority | record exact restart retirement. Read old record plus observed absent mapping | does not verify removed paths or policy continuity |
| retire_interrupted_open · O/iii | O reservation and exact interrupted unmapped prefix or new boot, verify closure/absence first | record abandoned-open or restart, consume ordinal | never reuse abandoned ordinal or guess open state |
| reserve_generation · O/i | authorized boot/successor branch, unique fresh filesystem ID and next surviving serial | immutable reservation and serial, verify both | no open on incomplete reservation |
| record_open_intent · O/i | exact same-boot untainted reservation | durable intent before any key/mapping action | ambiguous reservation holds |
| open_mapping · O/ii | exact same-boot reservation/open intent, host/owner proof, exclusive lifecycle and policy before key creation | open/mount and observe actual directory, apply with opened input, remeasure required chain | failed validation or interrupted prefix holds. No readiness |
| publish_generation · O/iii | exact verified mounted reserved filesystem, observed actual topology and successful required syncs, then plan/apply manifest write | publish current row, read it with mapping, intent cleared only in lawful prefix | wrong or unverified mapping holds |
| publish_readiness · O/i | complete boot or lawful successor reconciliation, verified exact generations and chain, current policy and owner proof | publish marker last. Verify boot/generation/manifest binding | no ready on a prefix |
| publish_retirement_request · S/i | removal and request authorization, still-current mapping, prior close intent absent | publish or republish identical file with parent sync and read it | missing file after intent must hold |
| close_requested_mapping · O/i | exact durable close intent, OWNER_CLOSE and matching ready role/mapping | validate before physical close, observe actual closure and exact attribution. Completion separate | absent mapping alone never attributes same-boot close |
| record_request_completion · O/iii | fresh OWNER_CLOSE and exact request-bound CLOSE_RESULT for the same boot | write rekey retirement and exact completion, observe both | no completion from restart or unmatched absence |
| remove_acknowledged_request · S/i | exact request with retirement_ack or exact projected owner disposition, readiness where required by model | unlink exact request, sync and observe absence | no removal from a successor alone |
| record_policy_witness · S/i, two branches | see R3 orders below | append one exact policy_taint_observed, read policy history and independent tail | no clean-policy predicate over this safety append |
| persist_generation_taint · O/i | exact durable S witness and matching owner incident/guard | write taint for each exact generation, observe value | missing generation or mismatching incident stays held |
| clear_policy_guard · O/i | all affected generation taints observed and match witness | durably clear guard, verify all taints retained | partial taint never clears guard |
| finish_policy_invalidation · O/i | guard absent and taints complete | clear incident in owner store, still require generation disposition | no declaration of clean key history |
| project_owner_disposition · S/i | exact validated O tuple, active matched enrollment, shared lock, clean sample and earlier holds clear | append exact disposition once, observe row and unchanged readiness | wrong scope fails before handoff. Duplicate exact retry has no write |

The operations withdraw_retirement_readiness, record_owner_restore, record_policy_incident and withdraw_policy_readiness are also in the reconciliation enumeration. Their actual callers are the explicit CLOSE branch or specialized O interfaces above. Their membership grants no autonomous execution. [gateb_protocol.py:109–143,721–860,881–912,973–1103,1216–1471,1821–1937](../../src/upms/gateb_protocol.py#L109) [UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md:50,72,78–83,97–111](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md#L50)

## R3 orders and crash oracles

| Interface and order | Current source and authority | Effect, next observation and refusal |
|---|---|---|
| sample_supervisor_policy_violation · S, observation only | H actual failure, exact supervisor POLICY proof and live generation scope, current shared acquisition, valid independent policy history, no conflicting pending incident | Stages a local sample before reconcile, with no apply or store mutation. Observe local sample plus actual stores. Missing proof, mismatched scope or stale acquisition refuses. Local staging disappears on crash. |

- **Supervisor-first.** Under current shared acquisition, S observes an actual failed policy sample with exact incident proof, affected current/open-intent scope, valid policy history and no competing sample, incident or pending witness. sample_supervisor_policy_violation stages it in process memory, with no apply or store effect. Reconcile handles it ahead of loss/restore, enrollment, clean policy and readiness. Fresh apply validates attribution and acquisition, then append the four-field witness with S origin. Before durable append, a crash discards the sample and the next sample is the only evidence. After durable append the witness itself holds for O action, including after restart. If append durability is ambiguous, read the independent policy tail and hold on disagreement. The pending-enrollment, readiness-absent unclean case must reach this branch. [gateb_protocol.py:873–885,1294–1323,1840–1854,1900–1911](../../src/upms/gateb_protocol.py#L873) [UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md:72](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md#L72)
- **Owner-first.** O withdraws readiness before measuring, records exact incident, guard and affected set. S measures or verifies that owner incident then appends the three-field witness through _policy_step after loss/restore and before clean policy. O freshly verifies and taints each affected generation, then clears guard and finishes invalidation. D2 binds format and handoff gaps. [gateb_protocol.py:881–912,1313–1323,1878–1897](../../src/upms/gateb_protocol.py#L881) [UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md:72](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md#L72)
- **Owner-disposition projection.** Both on the same boot and after reboot with readiness absent, the applicable earlier loss/restore and policy checks precede validating clean sample, exact O scope and active matching line, then S appends once for that exact tuple. Retry after a durable append sees that exact tuple and appends nothing. Conflicting duplicate scope is refused at the producer or reader, since reconcile consumes supplied tuples. Inactive line, wrong scope, unclean sample, earlier holds or lost authoritative records prevent the disposition append. It confers neither readiness nor allocation/phase authority. Boot independently needs its owner proof and readiness published last. [gateb_protocol.py:916–933,973–1007,1322–1339](../../src/upms/gateb_protocol.py#L916) [test_gateb_protocol.py:1487](../../tests/test_gateb_protocol.py#L1487) [UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md:111](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md#L111) [UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_4_Sol_Review.md:19](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_4_Sol_Review.md#L19)

## Implementation coverage check

In B-1 compare the explicit row IDs against Action names and values, the automatic row values against _RECONCILIATION_OPERATIONS and O classification against _OWNER_OPERATIONS, including those reached only by specialized owner entry points. Require equality with Operation after normalizing the CLOSE's readiness-withdrawal alias. Separately include sample_supervisor_policy_violation and retirement_completion. Each row has an effect boundary, independent reread source, no-effect or scope-negative and actual actor. Add a real-boundary check that stale-plan controls cannot write through an adapter, even where apply alone accepts. Static equality detects omitted or misattributed rows, while the real-boundary checks distinguish fabricated successors, stale-provenance writes and wrong actor effects. [UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_4.md:95–107](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_4.md#L95) [UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_4_Sol_Review.md:17,25](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_4_Sol_Review.md#L17)
