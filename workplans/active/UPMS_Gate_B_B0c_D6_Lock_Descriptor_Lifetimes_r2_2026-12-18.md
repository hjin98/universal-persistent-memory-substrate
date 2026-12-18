# UPMS Gate B B-0c · Lock and descriptor lifetimes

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
| `workplans/active/UPMS_Gate_B_B0_D6_Lock_Descriptor_Lifetimes_2026-12-17.md` | `37539d6dd371c6cfa0455f995a869dd0c7854a30df6616fbd19e695b70a1a593` |
| `src/upms/daemon.py` | `46d14853c97ed6c61b1ededbad7037cfe5a520781c2b2e56bb7982d554aeef1b` |
| `src/upms/restore_command.py` | `c2a96130d913093e6cb9145e505cf55779f770cbbfc9e944af7d79bf17ce8de2` |
| `ops-draft/upms-luks.sh` | `0626b3b0dbe726fedeeb2580f828502adede0de09daa92f043622aa28eb4d43d` |
| `src/upms/gateb_host.py` | `7af3b3fa1d48143311598364de6371b0bfece8f7025dc42497b6489a102c7e92` |
| `src/upms/upgrade.py` | `5013d1e5da333d5b278cd53bb40a816e65e292ad1eb2b12b88a60fa8eac58250` |
| `src/upms/process.py` | `45e7c2dbdb6e0ab0e8f5b850f005924799a7aa1b2a0913f1067cc764ed80b7d0` |
| `src/upms/upgrade_capture.py` | `d2a2d4d93e3e91bce76403acc8f09927ca88334add64a469ab7bbb2c8b88379f` |
| `workplans/active/UPMS_Migration_Contract_0_37_Gate_B_Sol_Review_2026-12-18.md` | `a60fd1fcb142aff0b861ab90607ec94860f7cfc208b2b639670f9aeff10e5014` |
| `workplans/active/UPMS_Gate_B_B0c_D6_Lock_Descriptor_Lifetimes_2026-12-18.md` | `f3c7e1790904c07395af7b8c1989f97bf8bed9072c395c180fc339dc2e2f595d` |
| `workplans/active/UPMS_Gate_B_B0c_Claude_Review_2026-12-18.md` | `ebfca6818ed3a1beb9bedececfb7185aae3ed93af4e60af691bdd1b68d9083f1` |
| `workplans/active/UPMS_Gate_B_B0c_Claude_Review_Part_A_Challenges_2026-12-18.md` | `6663888ca736cec2c2f22aff0ff7707b708f1c4ac2c965a33f663e98a7d32ad2` |
| `workplans/active/UPMS_Gate_B_B0c_Claude_Review_Part_B_Witness_Allocation_2026-12-18.md` | `d139ef8f3fd7c9988274536ff3fa4c3691c8211daed6a0ada0a015557d61686e` |
| `workplans/active/UPMS_Gate_B_B0c_Claude_Review_Part_C_Contracts_Interfaces_2026-12-18.md` | `13e3e9aa96e78b535aef1f48192b3f53c7b759419de2be5d2d7210da4c621b83` |

## Revision 2 change map

| Review repair | Disposition and location |
|---|---|
| 5 | Applied in Directory and receipt. |
| 12 | Applied in Legacy child launch and close. |
| 16 | Applied in Shared lifecycle and exclusive owner, through R13. |
| 17 | Applied in the M integration witness reference. |

## Change map

| 17 December predecessor lines | B-0c revision |
|---|---|
| 28–38 | Split lifecycle acquisition from readiness. Rebind all needful acquisitions to R13's single helper and distinguish revision 7 lock observations from B-0d caller obligations. |
| 40–44 | Replace proposed descriptor-exception route with ratified OD-10 split. Keep legacy launch blocked and carry mechanism-dependent lifetime/lock/cutover cases to B-0d and successor. |
| 46–51 | Carry pipe/sink, secret, capacity and cleanup lifetime rules under 0.42's protected-effect boundary. |
| 53–55 | Allocate 0.37 issue-specific witnesses across isolated B-0d, M2/E2 and live L-act/L5b, with full capture at L3. |

See [D6 predecessor:28–55](UPMS_Gate_B_B0_D6_Lock_Descriptor_Lifetimes_2026-12-17.md#L28), [0.42:136–169](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md#L136), [OD-8:36–54](UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md#L36) and [candidate 14:122–132, 193, 274–294](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md#L122).

## Pre-B-0d actor lifetimes

| Boundary | Acquisition and validity | Static source and witness |
|---|---|---|
| Endpoint | Use one helper; `.cutover` precedes `.lease` where both apply. Recheck after stop and reacquisition. Test job lock does not authorize Gate B work; refusal precedes work-root creation and sweeps. | [daemon.py:2447–2465](../../src/upms/daemon.py#L2447) [restore_command.py:735–745, 788–871](../../src/upms/restore_command.py#L735). D3 E08–E12, E23. |
| Shared lifecycle and exclusive owner | Same verified revision 7 lock inode and protocol at every actor. Hold from measure through use, sync and actual readback. Fresh identity each acquisition, no shared-to-owner upgrade. Readiness sampling is a distinct follow-on; allow only exact permitted safety/projection effects with readiness absent. | [owner tool:305–315](../../ops-draft/upms-luks.sh#L305) [host reader:641–709](../../src/upms/gateb_host.py#L641) [model:479–549](../../src/upms/gateb_protocol.py#L479). B-0b, B-1 and M. O loads the hash-pinned helper under R13. D4 M01 covers each shared operation in both actor orders, through sync/readback, and mixed-protocol refusal. |
| Ledger publication | Lock and serialize publisher around both expected tails and all durable publication/readback steps. A competing writer re-observes; no stale plan reuse. Review lock ordering on actual composed path, including a handoff that cannot wait for O while retaining S's lock. | [0.42:199–213](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md#L199) [upgrade.py:430–478](../../src/upms/upgrade.py#L430). W03–W04 M. |
| Directory and receipt | Pins last through final actual use, file/parent sync and readback; no descriptor means no old receipt. Same-session replacement holds. R13 separates the measured object witness from the descriptor-session identity. A lost pin ends descriptor continuity. OD-7 permits fresh named persistent continuation with full equality, preflight and renewed evidence. | [host reader:502–623](../../src/upms/gateb_host.py#L502) [model:810–942, 2252–2266](../../src/upms/gateb_protocol.py#L810). W14–W19. |
| Legacy child launch and close | D3 identifies the gated PostgreSQL, worker, transfer/restore-reader and restore-job launches. The existing source child receives pinned descriptor and runtime lease, plus paths and direct log. Owner helpers inherit the v7 lease of their lock holder. A parent-death signal alone cannot show last use. None of these gives the ratified enrolled launch/close invariant, so refuse before the entire gated prefix. | [upgrade.py:142–194, 271–324, 354–379](../../src/upms/upgrade.py#L142) [owner tool:270–289, 750–768](../../ops-draft/upms-luks.sh#L270). J6 is routed to B-0d under OD-10. |

## Lifetimes to qualify after B-0d ratification

- Place the launcher before it can access an allocation, while the authorizing exclusion is held. Direct and indirect paths must be verified and pinned. The admitted fixed cgroup v2 parent is `upms-alloc`, with attempt/boot children. Measure exact parent's `cgroup.events` and uphold `fchdir` from held pins. Unreadable or ambiguous observation holds. Use shared lifecycle/use exclusion at launch, and the actor holds applicable exclusive use while proving last use, acting, syncing and reading back. No child may retain a lock, lease or live recovery key from birth; only authorized pipes survive workload exec. No descendant may make owner close or successor entry look safe prematurely.
- Before a protected effect, verify `populated 0` under exclusion that every launch takes and positively prove no other relevant service-account references except enumerated actor pins. Preserve exclusion while releasing the actor's own mount-pinning descriptors before non-lazy unmount. A timeout, signal, wrapper exit or pid-file absence alone supplies no positive observation. After supervisor death, refuse successor admission while parent populated. After owner/helper death, preserve interrupted close and provenance until qualified fencing and attribution. D4 0.42 gives the hold precedence over retry and any interrupted-open cleanup.
- Enforce exact allowed sinks for source reader output, decompression, verification cluster including forced spill/WAL/KMS/payload, and diagnostics. Verify work dir, TMPDIR, tempfile resolution, direct output and failure streams at the child boundary. Establish non-dumpability and zero soft/hard core limits before secret acceptance and spawn. Verify post-exec limits and effective regular-file pattern; record owner OD-2 continuity across the separate full secret lifetime. Any unknown sample, wrong sink or unexpected write is a hold. [process.py:7–16](../../src/upms/process.py#L7) [upgrade_capture.py:199–235, 341–445](../../src/upms/upgrade_capture.py#L199) [0.42:136–169](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md#L136)
- Recheck copy ownership, actual generation, inventory disjointness, block and inode envelope and final child use at each admitted writer/removal. Exact nonce rename is publication under its separate authority. Partial nonce cleanup is gated. Exact image partial-alias cleanup under §B3.5 requires a durable final link and sync. OD-5 still holds any positive recovery-byte disposition. [0.42:157–176, 179–195](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md#L157)

**B-0d carries the mechanism choice.** Lock kind and coordinated migration, creation and birth descriptor table, drain/kill/refuse, deadline/successor bound, surviving privileged helper fencing and mount-pin release go to the B-0d amendment. If it needs a new physical close transition, route a model round and owner rebind. Conditional tests for a mechanism apply only if it is chosen. Review actual old-versus-new protocol exclusion and stale actor retries; the isolated B-0d mechanism never enters the enrolled fixtures of this workplan. D4 witness rows C37a–h allocate deadline stalled read/write, post-death helper, old protocol, birth and first/second opens in both actor orders, plus enrolled M2 and owner-authorized live paths. [0.37 review:5–20](UPMS_Migration_Contract_0_37_Gate_B_Sol_Review_2026-12-18.md#L5)
