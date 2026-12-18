# UPMS Gate B B-0c · Reachability

**Author** GPT-6.2 Sol, OpenAI, AI  
**Status** B-0c revision 2, pending Claude delta check  
**Date** 2026-12-18  
**Governing protocol** SSDP 7.2.1

| Bound source path (repository-relative) | SHA-256 |
|---|---|
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `src/upms/gateb_protocol.py` | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `tests/test_gateb_protocol.py` | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md` | `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14_Sol_Review.md` | `95cf496f7c175570d8df5c6e5bb51d8601296cb0af36a3895cb4783899a60bec` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_5.md` | `efb892bb085f1d207df29b5729db445b0e5ab2d75d38f9116f4999dc7482e49c` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_4.md` | `62796b008ac5851847fd8a826eff352282c60047f3fda14860bb1da08f54f2cd` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md` | `c16eb4dcb3068302ddf0d37e93b38f7758ab67dc157dc316da60cd7af7a24dfd` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md` | `cb24d4f9360701151409d53a5530a97a5e45c9dbf2091485d1552255efba7fdc` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md` | `25520f52d27ec4102cc6c38f3824d9b08982664c974f8b523248c6da8a7573f8` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `workplans/active/UPMS_Gate_B_B0_D5_Reachability_2026-12-17.md` | `c4678805da54308f6a559d1d312a7dd9ed9651f4b040e2f4ee40aa6a8e02fa4d` |
| `workplans/active/UPMS_Gate_B_Round_11i_Claude_Check_2026-12-17.md` | `8deb4a2f64e18044bfa5acb6b89313fcec4e6f880d0ff3db676ed151fe96e1db` |
| `workplans/active/UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md` | `474e869aa5eb8b6a03a7eb52fd651d3ee458462bf4e07a2f0514322af0f96209` |
| `workplans/active/UPMS_Gate_B_B0c_D5_Reachability_2026-12-18.md` | `30a0f3418729f1025fda31f3a13e84b4065573ec9fc257673fdd5907df738079` |
| `workplans/active/UPMS_Gate_B_B0c_Claude_Review_2026-12-18.md` | `ebfca6818ed3a1beb9bedececfb7185aae3ed93af4e60af691bdd1b68d9083f1` |
| `workplans/active/UPMS_Gate_B_B0c_Claude_Review_Part_A_Challenges_2026-12-18.md` | `6663888ca736cec2c2f22aff0ff7707b708f1c4ac2c965a33f663e98a7d32ad2` |
| `workplans/active/UPMS_Gate_B_B0c_Claude_Review_Part_B_Witness_Allocation_2026-12-18.md` | `d139ef8f3fd7c9988274536ff3fa4c3691c8211daed6a0ada0a015557d61686e` |
| `workplans/active/UPMS_Gate_B_B0c_Claude_Review_Part_C_Contracts_Interfaces_2026-12-18.md` | `13e3e9aa96e78b535aef1f48192b3f53c7b759419de2be5d2d7210da4c621b83` |

## Revision 2 change map

| Review repair | Disposition and location |
|---|---|
| 1 | Applied in M/E and L1/L2. |
| 2 | Applied in isolated exit and M registration sequence. |
| 5 | Applied in L6b and §B9.6. |
| 8 | Applied in L3. |
| 9 | Applied in E.b and L4. |
| 15 | Applied in L6a and separate post-release PREPARE fixture. |
| 17 | Applied in M/E and post-E OD-4 sequencing. |

## Change map

| 17 December predecessor lines | B-0c revision |
|---|---|
| 20–43 | Replace round 9 witness-family placements with R14 earliest actual producer/consumer, lawful start and exit dependencies. Distinguish isolated classifier, real composed fixture and live branch. |
| 45–48 | Split initial prepared/capture, pre-ABANDON/selected, terminal and re-registration into separate lawful trajectories. Add the two-boot disposition, measured renumbering and the genuine W33 cut. |
| 51–63 | Retain all §B9 routes and use the updated intent-started recovery window. |
| 65 | Cite round 11i and its tests as bounded supplied-input semantics. Preserve the distinction between text, exercised fixture behavior and live qualification. |

See [D5 predecessor:20–65](UPMS_Gate_B_B0_D5_Reachability_2026-12-17.md#L20), [candidate 14:134–193, 199–245, 270–317](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md#L134), [0.42:214–232, 243–266](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md#L214) and [round 11i test definitions:1824–2089, 2250–2459, 3045–3107, 3399–3501](../../tests/test_gateb_protocol.py#L1824). D4 gives exact witness placements and the exit trace gives new unresolved dependencies.

## Reachable starts, producers and stops

| Start or trajectory | Lawful route and endpoint | Credit boundary and held remainder |
|---|---|---|
| B-0b/B-1 through B-5a isolated | Only unenrolled isolated fixtures. Each actor's plan and observable write tested against its own contracts. The owner 2×4 boot/open matrix is a boundary classifier until real setup. Store tests compare both heads/tails, fault each publisher and classify lone rollback. B-2 exercises wired nonce/identity and copy namespace. B-4 adds real early route checks; B-5a adds the observation interface and pre-launch refusals. | Enrolled cases, proofs from absent producers, and post-close histories have supplied-state credit. B-5a measures pre-START absence and unknown. Physical post-START presence and absence stay with the successor. No privileged live tests. |
| M fixture then E.a/E.b | On one fixture host use installed config, actual O AUTHORIZE, S ENROLL and O activation with exact FIRST. Read the R13 boot/generation marker through the owner publications. Using E23, append real PREPARE and project J, A and the stage fence, then append `settle_prepared`. With measured pre-START absence, for each binding in model order run `begin_nonce_registration` (or lawful OD-7 continuation/renewal), `write_nonce_temporary`, `sync_nonce_temporary`, `rename_nonce`, `sync_visible_nonce`, `sync_nonce_directory`, then `mark_registered`, reobserving after each effect. Once all bindings are registered and reconcile proceeds, append actual INVENTORY. Assert ordinary hold through projections, registration and INVENTORY. Stop before READER authorization and launch. E.a closes the installed switch. E.b opens it with the inner gate closed. | §B6.3 supplies the PREPARED absence witness. E.b injected retirement, close, teardown and separate open states earn classifier credit only. W05/W06/W07 and W33 stay supplied-state controls. Genuine W40 runs separately. Apply OD-4 to this fixture only after E has passed. [model:897–942, 1356–1375, 1783–1841, 1862–1868, 2080–2101](../../src/upms/gateb_protocol.py#L897) |
| E.b policy, accounting and disposition | Observe actual policy safety paths independently of ordinary readiness. Observe OD-4 readiness withdrawal on a separate eligible never-enrolled setup. Test same-boot `abandoned-open` with a supplied durable intent and verified absence. Separately project an exact supplied disposition with readiness absent. Use separate fixture states to avoid masking the guard. | Supplied accounting and disposition earn classifier credit. Genuine restart, two-boot disposition and same-boot `abandoned-open` following a new boot go to L4. E2 can use a fixture reboot for `abandoned-open`. |
| B-0d isolated then successor | Reuse R13 caller contract in isolated unenrolled fixtures only for mechanism. Bind exact launch, close, helper and cutover artifacts in reviewed amendment. After ratification, stage in fixture roots, enable only named enrolled fixtures, run successor B-3/B-4 retirement/B-5b, then M2/E2 and owner cutover L-act. | Fixture paths are permitted before live qualification. New mechanism and exact activations remain held pending ratification, review and lawful starts. |
| L0/L1 and separate L2 | Owner qualifies every key-creating setup before provisioning, starts W25 tracking. L1 installed owner hash/kit/topology and switch after E.b, real first enrollment under R13 and prepared route with measured pre-START absence through registration, stopping before launch. Separate own L0-qualified, authorized same-boot never-enrolled W40 for clean teardown and unobservable intent. L2 separate L0-qualified prepared instance gets OD-4 event and faults. | L0–L2 checkpoint. Neither restore backing replacement nor live injected resumed history. W40 later-generation classification stays below tool unless successor explicitly adds a separately authorized reboot branch. |
| L3 full capture and separate START | After L-act and successor fixture exits, capture/verify and fresh process on lawful enrolled prepared fence, true real START destination after verified IMAGE as its separate branch. Stage-build W28 stays held for the Gate C corrected writer. Verification and sealing are separate. | Stop the branch intended for L4 before durable START intent. START/selection positive need actual producer, no supplied digest credit. |
| L4 prepared restart | Genuine prepared, fenced attempt outside §B9.7. Owner reboot, measured prior mapping absence, explicit old-scratch disposition and exact supervisor receipt. For readiness-absent §B7.2 first complete boot through ready, owner records exact disposition, then second separately authorized reboot; run real supervisor entry while ready absent, assert one exact append across retry and ordinary hold. | An unchanged persistent instance device number passes W39a only. W39b and each W19 consumer need actual inequality on same surviving aid-1. Same-boot alternative needs reviewed operation/transition. For genuine `abandoned-open`, use a separate authorized reboot branch, interrupt after durable intent and before mapping, then retry the installed entry in that same boot on verified absence. E2 may use a fixture reboot. Put the separate post-mapper incomplete-open witness in E2 or a named successor row. |
| L5a/L5b selected trajectory | On separately authorized Gate A-backed prepared branch, prove stopped original and no write after OD-7, including independent omissions and precise intent cuts. Actual selection settles then measured removal with wrong-generation and overlap controls, exact S authorization/request, O close/completion, fresh successor, S adoption. | Before M2 the successor must arrange a lawful selected fixture or explicitly hold/adjust dependent exits. W33 needs real interruption after request-bound retirement/completion and successor, before adoption; reboot there after owner authorization. L5b binds REQUEST to actual same-boot measured removal digest first. |
| L6a terminal | Separate authorization and OD-5 implementation, any model rebind and applicable Gate C gates. From lawful settled selection through required copy/key dispositions and seal, exact accounting and RELEASE, revalidate at each consumer. Reproduce RELEASE again on explicit DEENROLL, then project the terminal manifest; history retained and no same-instance re-enrollment. | W07 real fence combinations, W17, W46–W47 removal parts and W10 terminal. Held outside checkpoint. |
| L6b re-registration | Separate enrolled instance stays active after actual release and settled cleanup. Verify eligible roles, exact authorization/append and capture. Test first, lost-before-intent and renewed descriptor paths, selected-live-slot refusal and retained-intent custody-only, stage-only and both. | Retained-intent controls need separately lawful start histories. REREGISTER proof is not re-invoked at the later record/nonce consumers. The genuine handoff stays held for the owner’s SC-5 OD-7 decision before L6b. OD-5 and §B9.1 also apply. |

The next-attempt PREPARE recheck uses a separate successor fixture leg at the L6 release boundary. Start at a cleaned, settled release with active enrollment, no retained intent and fresh eligible scratches. Reproduce the same RELEASE digest before PREPARE, then check the new PREPARE proof. Keep this leg distinct from L6a terminal and L6b replacement. [model:1423–1427, 2080–2093, 2171–2174](../../src/upms/gateb_protocol.py#L1423)

## §B9 and result boundary

| Item | Authority, scope and held result |
|---|---|
| 1 | OD-7 only supports registration. Gate A proves original admissibility and no write at ABANDON. Every displaced copy remains inventoried or positively disposed with authority. |
| 2 | OD-2 owner operating continuity, sampled failures and W25 through last scratch disposition and every recovery-key scrub. Sampling does not establish interval continuity. |
| 3 | Exercise actual compatible terminal/loss causes separately. Positive reconstruction consumes surviving exact provenance. D3 owns any new clearance. |
| 4 | Enrolled teardown held at §B9.4. An enrolled resumed teardown record can test refusal with supplied input only. |
| 5 | Gate C supplies prebinding, both locks and actual synced move before attestation. W48 is deferred. |
| 6 | Owner-selected persistent OD-7 covers both prepared and authorized re-registration capture. Disabled-continuation witness remains comparative classifier only. The owner decision applies from the re-registration binding onward. SC-5 holds the earlier handoff pending the owner’s decision. Scratch has separate loss and disposition rules. |
| 7 | Begins at synced START intent. Intent-only + unknown holds PREPARED, intent-only + positive absence and IMAGE completes START then exact scratch disposition leads to terminal start-recovery hold. A raw or settled START before WRITE and unknown holds STARTED; durable WRITE authorization without target trace has the model's separate settlement case after disposition. No rebind of fresh scratch or target-write inference. |

0.42 §B6.3 describes round 11i's bounded path-existence property with supplied observations, bounded explicit/environment edges and automatic effects. The owner-selected constructor and two comparison settings are reported there. This work uses one authorized profile and does not derive operational liveness, causal qualification, persistence or host safety from that property. [0.42:225–232, 257–266](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md#L225) [round 11i confirmation:9–35](UPMS_Gate_B_Round_11i_Claude_Check_2026-12-17.md#L9)
