# UPMS Gate B B-0c · Owner producers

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
| `workplans/active/UPMS_Gate_B_B0_D2_Owner_Producers_2026-12-17.md` | `783b79c5d6a4eafa441c36e9dc0e70e71e2a76bb8f06f97afd6d851de0146bd9` |
| `workplans/active/UPMS_Gate_B_B0_Disposition_2026-12-17.md` | `779e02603c43842dc1ce040027c43b9ca1385241e3156392147229e61d9b5c34` |
| `ops-draft/upms-luks.sh` | `0626b3b0dbe726fedeeb2580f828502adede0de09daa92f043622aa28eb4d43d` |
| `src/upms/gateb_host.py` | `7af3b3fa1d48143311598364de6371b0bfece8f7025dc42497b6489a102c7e92` |

## Change map

| 17 December predecessor lines | B-0c revision |
|---|---|
| 29–43 | Separate revision 7 sources from revision 8 producers. Add enrollment, exact receipts, serialization and the 0.42 boot-first matrix. |
| 47–53 | Carry the two policy orders and readiness-independent disposition projection with exact proof and loss checks. |
| 55–66 | Supersede separately laid-out ledger/policy expectations with §B6.2's one document. Preserve independent owner serials and distinguish a missing body from whole-document rollback. Replace the old blanket model-round routes with current specific holds. |

Read with [D2 predecessor:29–66](UPMS_Gate_B_B0_D2_Owner_Producers_2026-12-17.md#L29), [B-0 disposition:14–31](UPMS_Gate_B_B0_Disposition_2026-12-17.md#L14), [0.42:197–230, 243–251](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md#L197), [model:198–229, 317–371, 960–1178, 1314–1348, 1566–1641, 1999–2056](../../src/upms/gateb_protocol.py#L198) and [candidate 14:175–193](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md#L175). R13 fixes the parser interfaces and Producer Contracts describes measured supervisor facts.

## Owner publication and loss domain

| Fact or record | Producer and consumer under lifecycle exclusion | Bounds and exit |
|---|---|---|
| Stable enrollment line | O matches root-owned stable identity and external provisioned empty slot under AUTHORIZE. S appends exact enrolled tuple. O reads that row and rechecks FIRST before activation; S uses status and tuple under fresh shared lock. Terminal O projection rechecks TERMINAL and retains history. | B-0b/B-1 isolated, M real first activation subject to SC-3, E tests both layers. Terminal and same-instance refusal L6a; never synthesize enrollment from local records. |
| Root boot/generation prefix | O produces boot provenance, per-role reservation boot, intent and current state. H independently identifies kernel boot, mapper/loop/backing/mount/FS UUID and actually usable or absent state. Opening can be incomplete or ambiguous. | B-0b producer matrix below, B-4 topology, L4 actual reboot. |
| Generation serial | O reserves unique filesystem UUID and increments per-role next ordinal before any key/mapping operation. Root domain serial survives omission of newest public body. H checks exact contiguous bodies against independently read serial. | B-0b and M loss cuts, off-by-one, missing newest/interior/serial, torn publication. Unknown holds before open/readiness. |
| Open and readiness | O records intent, applies `open_mapping` with actual opened Directory under its exclusion, syncs and publishes verified generation. O publishes readiness last after full set; H compares marker to boot and observed topology. | Until B-0d, no close-dependent successor. On marker mismatch hold ordinary admission. Enrollment/marker recovery is SC-3. |
| Host protection | H measures held root, mount and exact device chain; O's preallocation and ext4 feature checks bind that generation. Neither reported UUID nor mapper presence alone yields `Directory`. | B-4/L1/L4. Volatile IDs are session-only. |
| Request, intent, completed attribution | S publishes request only from exact authorization with removal digest and current generation. O checks request against ledger; intent binds request and boot; exact same-boot CLOSE_RESULT must precede completion. Read/re-report binds durable completion to exact request under O lock. | B-0b/E refusal and supplied-state controls. Genuine successor B-4 retirement/M2 and L5b. Await B-0d for close attribution/helper fencing. |
| Owner disposition | O validates exact bound old unavailable or retired-tainted generation, request/removal and positive every-copy/key evidence. Unbound retired taint uses attempt zero. S checks O scope against ledger and exact projected row in both directions before or after readiness. | B-0b producer tests, M back-checks, E.b supplied record, genuine L4 two-boot, L5b requested-scope variant. §B9.1 proof holds if unavailable. |
| Re-registration authorization | O reads actual fully released selected scope and closed scratches, unchanged selected slot and no retained custody. Compare exact release head, changed directories and authorization digest at supervisor append. Next nonce steps consume captured binding. | Supplied refusals B-0b/B-2. Genuine L6b with separate enrolled release path; object-scope representation across O/S handoff is SC-5. |
| OD-4 event/serial | O records exact restore event and withdraws readiness, checks history and actual absent marker. Serial stays separately observable when newest event body is gone. H reads both; S holds on either valid restore event or missing body beneath serial. | B-0b/M, L2 separate prepared instance plus prior L0. No replacement or clearance. |
| Owner-first incident and guard | O withdraws readiness before policy sampling, records exact failed sample and current/open-intent affected set. S appends three fields after loss/restore and before clean gate; O persists taint, publishes exact digest receipt before or with visible guard clearance, then finishes guard/incident. | B-0b/B-1 then M/E.b W24b. An interrupted unknown sampling prefix or guard mismatch holds. |
| Supervisor-first incident | S stages local failed sample, then appends `(incident, affected, proof, supervisor)` under shared lock before readiness, enrollment or clean-policy checks. O independently verifies the exact four-field row, history, scope and owner state before PROJECT_POLICY. | B-0b/B-1 then M/E.b W24a. Owner receipt durable before or with visibility; no borrowed origin or evidence of policy continuity. |
| Ledger and policy publication | S owns both chains and both expected tails in one document outside instance. O reads exact model-decoded snapshot under exclusive lifecycle acquisition for projections, completion and disposition. | B-1 compare-and-append; M real peer/trace rollback coverage. Compare-and-append shows serialization; currentness after lone whole-document rollback relies on 11i and actual peers/traces. |
| Teardown | O measures §B7.5 exact own never-enrolled setup and setup-only roots, no enrollment/binding/request/history/restore/taint/policy block. | B-0b and E.b below-tool later-generation supplied control. Separate same-boot genuine positive and unobservable-intent negative E.b/L1. Enrolled remains §B9.4-held pending a durable producer and authority. |

Revision 7 proves the source locations and existing wire shapes, and is deficient for enrolled owner/ledger handoff, independent public serials, the receipt and enrolled disposition. Its readiness context blocks before it can expose absent readiness to the authorized projection. B-0b splits acquisition from sampling. [owner tool:305–373, 419–488, 678–814, 835–968, 1008–1090](../../ops-draft/upms-luks.sh#L305) [host reader:287–450, 549–623, 624–709](../../src/upms/gateb_host.py#L287)

## §B7.4 ordered producer matrix

Always classify a durable interrupted close first, preserving its exact scope. It holds for an intact usable mapping, an unmounted-but-still-mapped device, and absent mapping without attribution. Do this before retry, open cleanup, readiness withdrawal for close or replacement. The approved producer boundary verifies physical facts before creating the model view. See SC-4 for the model-only boot boundary.

| Reservation boot | Usable, exact mapper and mount | Identified incomplete or stray | Verified mapping absent | Identity or absence ambiguous |
|---|---|---|---|---|
| Current | Validate exact reserved filesystem and mount, roll forward to recorded current; readiness last. | Hold `unpublished_mapping_unverified`; mapped/unmounted belongs here. | Interrupted intent accounts `abandoned-open`, consumes number. A fresh authorized open is its own branch. | Hold, including lookup or mount disagreement. |
| Earlier | Hold prior mapping; no readiness or new reservation based on it. | Hold prior mapping; no cleanup effect. | After actual reboot, account `restart`, retain explicit dispositions. | Hold, including observation that cannot distinguish prior mapping from replacement. |

Run all eight cases at the B-0b producer boundary. Exercise E.b supplied resumed open in an independent state. Real same-boot interruption goes to E2 once real open exists; real reboot goes to L4. Owner receipt and serial cuts go on both sides of file and parent sync. Sync/readback ambiguity keeps admission held.
