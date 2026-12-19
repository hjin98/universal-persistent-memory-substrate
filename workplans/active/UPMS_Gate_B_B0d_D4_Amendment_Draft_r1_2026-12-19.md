# UPMS Gate B B-0d D4 amendment draft, revision 1

19 December 2026 UTC · SSDP 7.2.1 · Authored by Codex · Pending cross-family review and owner ratification

This draft binds the isolated implementation of 0.42 §B3.2 under OD-10. It takes its authority from Candidate 14 §3 and R13/R14. It is one part of the package to be reviewed with the successor workplan. The draft confers no installed entry, live authority or qualification.

## D4 rules

1. In the isolated implementation, allocate a fresh tree below the committed fixture-host binding. No enabled enrolled entry imports this mechanism. Installed units and owner tooling keep their current paths. Keep the R14 distinction between a real operation and a classifier with supplied input.
2. Read the pinned exact parent before new supervisor admission. Use fork-style atomic creation into the verified attempt child. Require a key-free launch envelope, exact reachable allocation pins, the lifecycle token, shared launch barrier and exact shared use locks. Use `fchdir` before workload exec. Only the authorized standard pipes survive exec. On post-launch mismatch hold subsequent effects and keep lifecycle exclusion until observed drain.
3. The lock protocol identifier is `upms-posix-b0d`. The helper uses whole-file POSIX record locks and one inode per scope. Nested use borrows an acquisition. Independent actions obtain a new session. Use the stable owner instance as the cross-configuration identity and collapse persistent directories to the instance use lock. Use the existing R13 caller lifetimes. No v8 scope admits before the exact handoff from the v7 lifecycle lock.
4. An O close acquires exclusive lifecycle and exact exclusive use. S protected effects take shared lifecycle and exclusive launch barrier and use. Hold through effect, sync and readback. Quiescence is natural drain with refusal on any populated or unproved sample. Allow only enumerated actor mount FDs in the initial last-use check. Release those pins before unmount. Repeat last use with no exceptions and verify the exact mounted target under exclusion.
5. The close cutoff is monotonic and starts before acquisition. The default interval is 10 seconds. Apply it before admitting the close prefix and again before unmount. An expired or uncertain observation grants no new close authority. Lock conflict returns without retry or wait for the other holder. This bounds lock contention for a successor. A stalled read, write or scheduling delay can still defer return. Once the physical transaction starts, keep the exclusion through the completed result or held failed prefix.
6. Sync the execution fence before readiness withdrawal or model intent. Bind the exact request, generation, boot and mapping to the real owner prefix. Revalidate `close_requested_mapping` on its admitted state. Use unmount flags zero and forbid deferred mapper removal. The direct executor must own the locks for the entire physical operation. It cannot delegate a late effect. Require exact absence, scoped attribution file and parent sync, and readback before using the same-acquisition `CLOSE_RESULT` proof for `record_request_completion`. On resumption, a fence, ambiguous prefix, or absent mapper with no genuine exact completion holds. A durable exact completion can be re-reported with `retirement_completion`. Write or sync failures leave a hold.
7. Current-boot incomplete and stray open mappings hold. Earlier-boot presence or ambiguity holds. Verified absence after a real reboot admits only the existing accounting when its other conditions hold. Readiness remains the last publication. No model transition is added. Keep the owner's §B7.2 projection exception and Q-1's distinct READER capacity obligation.
8. The isolated verifier checks the supplied staged hashes, ownership and modes. Seal the exact legacy lifecycle inode under exclusive legacy exclusion. Verify closed and open probe configurations independently. Ordinary admission stays held before both probes and after failure or interruption. A process-local fixture permit expires with its verifier. The successor owns the before-privilege check, exact installed artifacts and earliest-boot legacy fence. Installing a mechanism-bearing change needs a new binding.

See the detailed fault cuts and residuals in the [mechanism design](UPMS_Gate_B_B0d_Mechanism_Design_r1_2026-12-19.md).

## Exact candidate and evidence bindings

Paths are relative to R. Base `866468e9a2ac37bbaff9814576fcbfda05ec1801` is on `upms-increment-16c-merged`.

| File | SHA-256 |
|---|---|
| `src/upms/gateb_b0d_birth.c` | `2b3202c0eb8ce9573df54793332ce90fb0cf8d423bb8c0542b09ebc86ce5b11a` |
| `src/upms/gateb_b0d_launch.py` | `39852584c412112a5907f35a1868c076ab76a5a88dcc22c43db649c439511fb9` |
| `src/upms/gateb_b0d_close.py` | `fb2d6b1e2a825f4af3d0c2c2a841b601397b2a86f314bebdd7227ad216095b29` |
| `src/upms/gateb_b0d_lock.py` | `fada932d51293a038302290863a977421a2321945bc9c2849e554d4de07ad99f` |
| `src/upms/gateb_b0d_cutover.py` | `d2ffe5bb7bff78bada94da550348704d51ffe96d3818b075a5409151579ad183` |
| `src/upms/gateb_lock.py` | `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9` |
| `src/upms/gateb_protocol.py` | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `tests/test_gateb_protocol.py` | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |
| `tests/test_gateb_b0d.py` | `504123824157a34fdef26fb060b445c058f636d7df7008bcdf6eb0a0bfa992cf` |
| `tests/__init__.py` | `cab6c3bcd929d318a6f98c1bd427f05d0f55bbbe104b989b447dc1e5849d5c79` |
| `tests/__main__.py` | `b8ba78dc5b7f41b1e2c9f23a98d5196f96dbfb1a2755633b7f0c17b84a9575d8` |
| `tests/fixture_host.py` | `973b6369ca220dca87a090d3edf354b2796f759b4d92c4c7d7374c8aab64c1b4` |
| `tests/gateb_site/sitecustomize.py` | `7395276a06d5892f6c81e290ca4f82c6e7a1a3610606857caec69ffe40b931fc` |
| `workplans/active/UPMS_Gate_B_B0d_Mechanism_Design_r1_2026-12-19.md` | `ac0a91aab85ea71ee484b2331b64f65abf1d2e1505ac94497f529394c0a28775` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md` | `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md` | `cb24d4f9360701151409d53a5530a97a5e45c9dbf2091485d1552255efba7fdc` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B72_Reading_2026-12-18.md` | `58ab2bd15645bbd72c5924b2fad339de948ec81e512757570560cdce18bdcff5` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_PREPARE_Capacity_2026-12-18.md` | `3fe0b9733577faa0830ccaba9bc9d1ffd4d4a428707ba505678cb01f49aa4458` |
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r7_2026-12-18.md` | `ad6bdf57dbbea3072182400b730c82d97a3debdf7422293a7f70cd60189a08b5` |
| `workplans/active/UPMS_Gate_B_B0c_D1_Operation_Contracts_r4_2026-12-18.md` | `8b863386ad7099659d3aa35620bdd20b49ccca90aed3f19d11c9b9fc3a033e79` |
| `workplans/active/UPMS_Gate_B_B0c_D2_Owner_Producers_r2_2026-12-18.md` | `8743d3a9d8165d7a42464d49b0463ace888e54c9dba635be9ed96517bc9e5e12` |
| `workplans/active/UPMS_Gate_B_B0c_D3_Entry_Matrix_r4_2026-12-18.md` | `ae80e738a2018afb5e4fe2420094e1eb86c47673cbf8862587170afc842c040e` |
| `workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r7_2026-12-18.md` | `f525ff2c8a2a1cac4641d010c6523c9239e4a7f8858f17c99e14926959a6b5ae` |
| `workplans/active/UPMS_Gate_B_B0c_D5_Reachability_r2_2026-12-18.md` | `023cbc2a9a91811bd4a81f2cd697944de7ec8be461976fcd1566e99c71516847` |
| `workplans/active/UPMS_Gate_B_B0c_D6_Lock_Descriptor_Lifetimes_r2_2026-12-18.md` | `37eaf939171d851f57bc89928d755d2b764493c0539fd998380446cfe6913014` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r8_2026-12-18.md` | `b0ce99c3258d5806322e92df1b3167dc131b7e35346a72d4d717e131f955e41f` |
| `workplans/active/UPMS_Migration_Contract_0_37_Gate_B_Sol_Review_2026-12-18.md` | `a60fd1fcb142aff0b861ab90607ec94860f7cfc208b2b639670f9aeff10e5014` |
| `workplans/active/UPMS_Migration_Contract_0_37_Gate_B_Disposition_2026-12-18.md` | `204fdd791119e1e4159abf6237dc8b926877f13240e440699a4ea5a32bc22213` |

## Reopening conditions

A change to a bound mechanism file reopens B-0d. Include mechanism-bearing glue for the native launcher, lock namespace, owner close, receipt, or cutover among the next exact bindings before use. Reopen on a change in creation flags, key or descriptor lifetimes, parent identity, lock kind or scope, same-instance resolution, deadline or quiescence, last-use scan, non-lazy close behavior, attribution or recovery, sync/readback order, or activation fence. A mechanism that needs a detached helper, a live close of either held mapping case, or a changed model guard also reopens the stage. A model change requires the owning proposal, a new model binding, cross-family review and owner ratification.

Failure of a successor witness reopens the owning mechanism if it falsifies one of these guarantees. A different mount, filesystem, namespace, kernel permission, boot ordering or unverified installed set cannot reuse the fixture credit at L-act. Preserve isolation while repairing or re-reviewing the package. [Candidate 14 §7](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md#7-obligations-handed-to-the-successor-workplan)
