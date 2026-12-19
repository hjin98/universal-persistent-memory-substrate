# UPMS Gate B B-0d D4 amendment draft, revision 2

19 December 2026 UTC · SSDP 7.2.1 · Authored by Codex · Pending cross-family review and owner ratification

This draft binds the isolated implementation of 0.42 §B3.2 under OD-10. It takes its authority from Candidate 14 §3 and R13/R14. It is one part of the package for cross-family delta review with successor candidate 2. Claude's D-147 decisions in the task select F-1 retirement in r2 and keep F-7 as Sol's proposed default. The owner still ratifies the amendment. The draft confers no installed entry, live authority or qualification.

## D4 rules

1. In the isolated implementation, allocate a fresh tree below the committed fixture-host binding. No enabled enrolled entry imports this mechanism. Installed units and owner tooling keep their current paths. Keep the R14 distinction between a real operation and a classifier with supplied input.
2. Read the pinned exact parent's population before new supervisor admission. Missing or ambiguous population holds. Keep shared lifecycle and the host-wide launch barrier and every applicable shared use lock through creation and the post-launch check. Verify every reachable allocation and recheck the exact attempt group immediately before fork-style atomic placement at creation. Require a key-free envelope and a verified absolute executable path in the native routine. Block signals in the caller across clone and restore the caller mask. Reset the child's user-settable dispositions to defaults while blocked. Set cwd with `fchdir`. Close all descriptors except the three distinct authorized standard pipes. Clear the child's signal mask before exec. Pass relative paths keyed by role from the pinned cwd. Sibling paths resolve by name under requirement 6 exclusion. The real launcher must verify sibling first access against the role pins in its post-launch check. Once creation returns, hold later launches and protected S effects until verification succeeds. On any post-creation failure, keep that hold and lifecycle exclusion until positive drain.
3. The lock protocol identifier is `upms-posix-b0d`. Use whole-file POSIX record locks and one inode per scope. Nested use borrows an acquisition. Independent actions obtain a new session. Use the stable owner instance as the cross-configuration identity. Use locks have a host-wide role namespace. Live, stage and custody share `use-instance`. Each scratch role has a host-wide use lock. This permits contention across unrelated instances. Use the existing R13 caller lifetimes. Only O may take exclusive lifecycle. No v8 scope admits before the exact handoff from the v7 lifecycle lock.
4. An O close acquires exclusive lifecycle and the role's exclusive use lock. S takes shared lifecycle and the exclusive launch barrier and use locks for each protected effect. Keep and recheck these locks through effect, sync and readback. Quiescence is natural drain with refusal on any populated or unproved sample. Verify pin identity. Allow only enumerated actor mount FDs in the initial last-use check. Repeat last use and the exact mounted check after publishing intent. Release the pins before unmount. Repeat last use with no exceptions and verify the exact mounted target under exclusion immediately before the cutoff check and unmount.
5. Start the monotonic close cutoff before acquisition. The 10-second interval is Sol's proposed default and awaits owner ratification. It gives local checks and syncs more scheduling allowance than a one-second cutoff and limits the admission window compared with a minute. It has no measured derivation. Check the cutoff before admitting the close prefix and again immediately before unmount. Expiry grants no new effect. Lock conflict returns without retry. A stalled call or scheduling delay can defer return. After unmount starts, retain exclusion through completion or a held failed prefix.
6. Sync the execution fence before readiness withdrawal or exact model intent. Its scope binds the entire request, generation, boot and mapping. Revalidate `close_requested_mapping` on its admitted state. Use unmount flags zero and forbid deferred mapper removal. The direct executor owns the locks through the physical close. Require exact absence and scoped attribution file and parent sync and readback before using the same-acquisition `CLOSE_RESULT` for `record_request_completion`. The owner store must durably publish and read back completion. Then release the original acquisition. Before removing a surviving fence, acquire fresh exclusive O. Verify the exact scope and match the fence inode again at unlink. Read the owner store under that acquisition. Require `retirement_completion` to match the entire request, generation and boot. Unlink the fence, sync its parent and read back absence under O. If unlink is already visible, retry verifies the same completion, syncs the parent and reads back absence. A surviving unresolved fence holds S and any physical close. A mismatch or incomplete close holds. A prior attribution receipt or physical absence supplies no completion. Recovery may re-report a genuine exact completion or retire its fence using this rule. It enters no physical close edge on that episode. A sync failure after unlink is reported. If the fence reappears, require fresh retirement proof. Supervisor admission and a later close still require their own guards.
7. Current-boot incomplete and stray open mappings hold. Earlier-boot presence or ambiguity holds. Verified absence after a real reboot admits only the existing accounting when its other conditions hold. Readiness remains the last publication. No model transition is added. Keep the owner's §B7.2 projection exception and Q-1's distinct READER capacity obligation.
8. The isolated verifier checks the supplied staged hashes, ownership and modes. Seal the exact legacy lifecycle inode under exclusive legacy exclusion. Verify closed and open probe configurations independently. Ordinary admission stays held before both probes and after failure or interruption. A process-local fixture permit expires with its verifier. The successor owns the before-privilege check, exact installed artifacts and earliest-boot legacy fence. Installing a mechanism-bearing change needs a new binding.

See the detailed fault cuts and residuals in the [mechanism design](UPMS_Gate_B_B0d_Mechanism_Design_r2_2026-12-19.md).

## Exact candidate and evidence bindings

Paths are relative to R. Base `8a67149bb7687ea0ffeb85138095f896760036fc` is on `upms-increment-16c-merged`.

| File | SHA-256 |
|---|---|
| `src/upms/gateb_b0d_birth.c` | `190c7257ce64f5cfd916f6097a9c00faaaeda6b9c2d64519731dba05125de9eb` |
| `src/upms/gateb_b0d_launch.py` | `3dbe6a64825da2ad8c1a40e291d233bd55e9e12ef32a8dda0981f83c4b6d66b6` |
| `src/upms/gateb_b0d_close.py` | `47bdb47760af8a33f316d0c26e87ded67e4dd0c5650880fc7ddc25dac9e095e9` |
| `src/upms/gateb_b0d_lock.py` | `fada932d51293a038302290863a977421a2321945bc9c2849e554d4de07ad99f` |
| `src/upms/gateb_b0d_cutover.py` | `d2ffe5bb7bff78bada94da550348704d51ffe96d3818b075a5409151579ad183` |
| `src/upms/gateb_lock.py` | `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9` |
| `src/upms/gateb_protocol.py` | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `tests/test_gateb_protocol.py` | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |
| `tests/test_gateb_b0d.py` | `75e5ae0fb570ef2f6db67e1454179c36e9af5f2e8b6641cc3659a38d3d70e9dc` |
| `tests/__init__.py` | `cab6c3bcd929d318a6f98c1bd427f05d0f55bbbe104b989b447dc1e5849d5c79` |
| `tests/__main__.py` | `b8ba78dc5b7f41b1e2c9f23a98d5196f96dbfb1a2755633b7f0c17b84a9575d8` |
| `tests/fixture_host.py` | `973b6369ca220dca87a090d3edf354b2796f759b4d92c4c7d7374c8aab64c1b4` |
| `tests/gateb_site/sitecustomize.py` | `7395276a06d5892f6c81e290ca4f82c6e7a1a3610606857caec69ffe40b931fc` |
| `workplans/active/UPMS_Gate_B_B0d_Mechanism_Design_r2_2026-12-19.md` | `e495ce3ccf5535c3530b538aa1d051147701838f59d643e17f1197b8479aea44` |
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
| `workplans/active/UPMS_Gate_B_B0d_Mechanism_Design_r1_2026-12-19.md` | `ac0a91aab85ea71ee484b2331b64f65abf1d2e1505ac94497f529394c0a28775` |
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r1_2026-12-19.md` | `c4878eaad188c1e777f6599d98dd3b75872ff79a26a56c93df7d216629dcc9cf` |
| `workplans/active/UPMS_Gate_B_B0d_and_Successor_C1_Claude_Review_2026-12-19.md` | `3b2d1aaf77311cda1ba708352bca78ba779d47c9829bd8f0e65929e0515c25ed` |
| `ops-draft/upms-luks.sh` | `6e6a8d260061dde50eef3c5e119a5302de5fccd29f818353c63f37105e72744a` |

## Reopening conditions

A change to a bound mechanism file reopens B-0d. Include attempt-cgroup creation, the real creation backend and the native launcher in the next exact bindings. Bind sibling first-access checks, lock namespace, last-use producer, direct owner close, completion store and fence retirement. Bind the persistent boot fence, installed permit and cutover. Review and obtain owner ratification, then re-stage the exact set before first enabled use. Reopen on a change in creation flags, key or descriptor lifetimes, parent identity, lock kind or scope, same-instance resolution, deadline or quiescence, last-use scan, non-lazy close behavior, attribution or recovery, sync/readback order, or activation fence. A mechanism that needs a detached helper, a live close of either held mapping case, or a changed model guard also reopens the stage. A model change requires the owning proposal, a new model binding, cross-family review and owner ratification.

Failure of a successor witness reopens the owning mechanism if it falsifies one of these guarantees. A different mount, filesystem, namespace, kernel permission, boot ordering or unverified installed set cannot reuse the fixture credit at L-act. Preserve isolation while repairing or re-reviewing the package. [Candidate 14 §7](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md#7-obligations-handed-to-the-successor-workplan)

## Change map from r1

[D4 draft r1](UPMS_Gate_B_B0d_D4_Amendment_Draft_r1_2026-12-19.md) · [Claude review](UPMS_Gate_B_B0d_and_Successor_C1_Claude_Review_2026-12-19.md)

| Finding | Change and evidence |
|---|---|
| F-1 | Retire the synced fence under fresh exclusive O after exact 11i completion. Test two closes on one root, S re-entry, scope and session mismatch, and death at each retirement cut. |
| F-2 | Latch the hold when creation returns. Clear it only on successful post-launch verification. Hold later launch and protected S effects until drain. Test a false check and an exception. |
| F-3 | Exercise the host-wide launch barrier in a separate process reaching only live. Add tests at the other missed guards. Replay M1–M12 on independent scratch copies. |
| F-4 | Require a verified absolute executable. Test a valid scratch-relative executable that the native routine must refuse. |
| F-5 | Block signals around clone. Reset child dispositions and clear the child mask before exec. Test caller-mask restoration and child exec state. |
| F-6 | Carry relative paths by role. Require sibling first-access verification in the real backend. Test the role mapping and delayed opens. |
| F-7 | Identify Sol's proposed 10-second cutoff and its basis. Test expiry at the unmount boundary and continued hold. |
| F-8 | Specify host-wide role lock names in D4. Test cross-process conflicts among persistent roles and a separate scratch lock. |
| F-9 | Reopen B-0d for attempt-group creation and the creation backend. Test missing attempt group refusal and verify the reopen clause and B-3 predecessor. |
