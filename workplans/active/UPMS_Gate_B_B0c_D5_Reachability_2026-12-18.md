# UPMS Gate B B-0c · Reachability

**Author** GPT-6.2 Sol, OpenAI, AI  
**Status** B-0c deliverable, pending cross-family review  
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
| B-0b/B-1 through B-5a isolated | Only unenrolled isolated fixtures. Each actor's plan and observable write tested against its own contracts. The owner 2×4 boot/open matrix is a boundary classifier until real setup. Store tests compare both heads/tails, fault each publisher and classify lone rollback. B-2 exercises wired nonce/identity and copy namespace. B-4 adds real early route checks; B-5a adds the observation interface and pre-launch refusals. | Enrolled cases, proofs from absent producers, and post-close histories have supplied-state credit. SC-1 limits B-5a's real producer exit. No privileged live tests. |
| M fixture then E.a/E.b | On one fixture host use installed config, real tool AUTHORIZE, adapter ENROLL and O activation with exact FIRST. M uses E23's actual durable PREPARE; reobserve each settled projection and show ordinary hold. With positive write absence admit real supervised INVENTORY. End before READER authorization/child. E.a closes switch in its installed configuration; E.b separately uses it open with inner gate closed. | SC-3 affects enrollment, SC-1 affects INVENTORY. Injected retirement, close, teardown and separate interrupted open at E.b are refusal credit only. W05/W06/W07 and W33 supplied-state credit as specified. Genuine W40 below is separate. |
| E.b policy, accounting and disposition | Observe real policy safety paths independent of ordinary readiness, genuine same-boot abandoned-open accounting; project an exact supplied owner disposition with readiness absent. Use separate fixture branches where an earlier hold could mask the tested one. | Genuine restart and disposition held to L4. A clean allowed prefix never clears a later gate. |
| B-0d isolated then successor | Reuse R13 caller contract in isolated unenrolled fixtures only for mechanism. Bind exact launch, close, helper and cutover artifacts in reviewed amendment. After ratification, stage in fixture roots, enable only named enrolled fixtures, run successor B-3/B-4 retirement/B-5b, then M2/E2 and owner cutover L-act. | Fixture paths are permitted before live qualification. New mechanism and exact activations remain held pending ratification, review and lawful starts. |
| L0/L1 and separate L2 | Owner qualifies every key-creating setup before provisioning, starts W25 tracking. L1 installed owner hash/kit/topology and switch after E.b, real first enrollment and prepared route through pre-launch. Separate own L0-qualified, authorized same-boot never-enrolled W40 for clean teardown and unobservable intent. L2 separate L0-qualified prepared instance gets OD-4 event and faults. | L0–L2 checkpoint. Neither restore backing replacement nor live injected resumed history. W40 later-generation classification stays below tool unless successor explicitly adds a separately authorized reboot branch. |
| L3 full capture and separate START | After L-act and successor fixture exits, capture/verify and fresh process on lawful enrolled prepared fence, true real START destination after verified IMAGE as its separate branch. No Gate C effects without separate authority. | Stop the branch intended for L4 before durable START intent. START/selection positive need actual producer, no supplied digest credit. |
| L4 prepared restart | Genuine prepared, fenced attempt outside §B9.7. Owner reboot, measured prior mapping absence, explicit old-scratch disposition and exact supervisor receipt. For readiness-absent §B7.2 first complete boot through ready, owner records exact disposition, then second separately authorized reboot; run real supervisor entry while ready absent, assert one exact append across retry and ordinary hold. | An unchanged persistent instance device number passes W39a only. W39b and each W19 consumer need actual inequality on same surviving aid-1. Same-boot alternative needs reviewed operation/transition. Genuine resumed open is a separate same-boot interrupted mapping cut in E2 or named successor row. |
| L5a/L5b selected trajectory | On separately authorized Gate A-backed prepared branch, prove stopped original and no write after OD-7, including independent omissions and precise intent cuts. Actual selection settles then measured removal with wrong-generation and overlap controls, exact S authorization/request, O close/completion, fresh successor, S adoption. | Before M2 the successor must arrange a lawful selected fixture or explicitly hold/adjust dependent exits. W33 needs real interruption after request-bound retirement/completion and successor, before adoption; reboot there after owner authorization. L5b binds REQUEST to actual same-boot measured removal digest first. |
| L6a terminal | Separate authorization and OD-5 implementation, any model rebind and applicable Gate C gates. From lawful settled selection through required copy/key dispositions and seal, exact accounting and RELEASE, revalidate at each consumer. DEENROLL then terminal manifest; history retained and no same-instance re-enrollment. | W07 real fence combinations, W17, W46–W47 removal parts and W10 terminal. Held outside checkpoint. |
| L6b re-registration | Separate enrolled instance stays active after actual release and settled cleanup. Verify eligible roles, exact authorization/append and capture. Test first, lost-before-intent and renewed descriptor paths, selected-live-slot refusal and retained-intent custody-only, stage-only and both. | Retained-intent controls need separately lawful start histories. REREGISTER proof is not re-invoked at the later record/nonce consumers. SC-5, SC-6 and OD-5 qualify this path. |

## §B9 and result boundary

| Item | Authority, scope and held result |
|---|---|
| 1 | OD-7 only supports registration. Gate A proves original admissibility and no write at ABANDON. Every displaced copy remains inventoried or positively disposed with authority. |
| 2 | OD-2 owner operating continuity, sampled failures and W25 through last scratch disposition and every recovery-key scrub. Sampling does not establish interval continuity. |
| 3 | Exercise actual compatible terminal/loss causes separately. Positive reconstruction consumes surviving exact provenance. D3 owns any new clearance. |
| 4 | Enrolled teardown held at §B9.4. An enrolled resumed teardown record can test refusal with supplied input only. |
| 5 | Gate C supplies prebinding, both locks and actual synced move before attestation. W48 is deferred. |
| 6 | Owner-selected persistent OD-7 covers both prepared and authorized re-registration capture. Disabled-continuation witness remains comparative classifier only. Scratch has separate loss and disposition rules. |
| 7 | Begins at synced START intent. Intent-only + unknown holds PREPARED, intent-only + positive absence and IMAGE completes START then exact scratch disposition leads to terminal start-recovery hold. A raw or settled START before WRITE and unknown holds STARTED; durable WRITE authorization without target trace has the model's separate settlement case after disposition. No rebind of fresh scratch or target-write inference. |

0.42 §B6.3 describes round 11i's bounded path-existence property with supplied observations, bounded explicit/environment edges and automatic effects. The owner-selected constructor and two comparison settings are reported there. This work uses one authorized profile and does not derive operational liveness, causal qualification, persistence or host safety from that property. [0.42:225–232, 257–266](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md#L225) [round 11i confirmation:9–35](UPMS_Gate_B_Round_11i_Claude_Check_2026-12-17.md#L9)
