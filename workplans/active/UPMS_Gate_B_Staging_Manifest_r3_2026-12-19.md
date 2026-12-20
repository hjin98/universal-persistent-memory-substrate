# UPMS Gate B closed fixture staging manifest r3

19 December 2026 · SSDP 7.2.1 · Codex · Closed candidate

The read-only historical reproduction ran `nice -n 19 python -m tests.gateb_staging
--reproduce-r1 --inventory NEW_INVENTORY` with `PYTHONPATH=src:.` and the suite
interpreter at `R/.dev/env/bin/python`. The fixture sentinel recorded zero
real-host probes. The reviewed baseline is `19177beabdbc8d6886b95a60a147c19d7435cb4b`.
Its historical checkout field was `bb3bc6aef0cc0c8241d907304e132558febd98b6`.
The inventory SHA-256 is
`652d568cd7488ed7a63dbd2b30dfb87bae3c61bf539eab68cc7410be3f51d748`.
It reproduces all 178 historical entries. [Manifest r2](UPMS_Gate_B_Staging_Manifest_r2_2026-12-19.md)

## Change map from r2

Bind the third owner record, the joint review, B-0d r4, the R13 interface
owner text and the B-3 r3 source and fixture bytes. The fixture package comes
from `R/.dev/fixtures/b3-pg-16.15`. Its release archive, installer tool,
relocation recipe and relocated runtime witness have separate bindings.
The interpreter pathname forms part of relocated executable bytes. A new
prefix needs a new runtime inventory.

The selector and inner gate stay closed. The historical inventory covers
the baseline only. Re-stage the selected package under C2 after review
and ratification. The enrolled E24 orchestrator, key-free creation proof,
true B-3 host measurement and positive B-5b READER remain outstanding.

## Fixture artifacts

| Artifact relative to R | SHA-256 |
|---|---|
| `.dev/fixtures/b3-pg-16.15/postgresql-16.15.tar.bz2` | `c1575341fa7bd40f5274ea465b34390f4dc64cdd0770af327005caaeb9f6b7ed` |
| `.dev/fixtures/b3-pg-16.15/tool/bin/patchelf` | `bc38d10bf747fb2e14c48e1d28e789035cd5b44f4eb04706b8c2078e54522c6d` |
| `.dev/runs/s16cb3f/fixture-install-inventory.json` | `4e709bae4d359eaf5c6a091f5bc3831839b2960a118520ebbc39dce28bac7feb` |
| `.dev/runs/s16cb3f/fixture-relocated-inventory.json` | `e25370f1a9a78b5ba3bcbcf9acfcc56ae50f53ff2dafbb63e6fd378f5de5ab2c` |
| `.dev/runs/s16cb3f/staging-inventory.json` | `652d568cd7488ed7a63dbd2b30dfb87bae3c61bf539eab68cc7410be3f51d748` |

## Exact bindings

W is the candidate worktree at `R/.dev/wt16m`.

| File relative to W | SHA-256 |
|---|---|
| `src/upms/archive.py` | `d478bb90412e4c8cfe74b1df11ac8a4e4527b99c18735319bec4288b8fac536b` |
| `src/upms/committer.py` | `9e6adfd246a4da7463881f76b4d5e29fcbe5d187251c2d26432a9ff062b92767` |
| `src/upms/daemon.py` | `e02b60fca910e34520d06b67f18ea60d53d95cdd46706b43557021eb529c87f2` |
| `src/upms/gateb_adapter.py` | `836e3706a72e656974edc0727253d818e35524b09312c7aa058c581eb383a9b4` |
| `src/upms/gateb_b3_birth.c` | `d590d518af68cc903199b50f4b48367513178dc36b92da5e32e22cadc7866600` |
| `src/upms/gateb_b3_glue.py` | `f0803fd08a3169eccf46ea3c9e759b32ee36cdb6e0a31ba8b7482f326592830d` |
| `src/upms/gateb_b3_workload.py` | `fabc9933fb6d8d214ca8d832d564c79e9f83ffe3725ca85ddb56bfa6e7afa1da` |
| `src/upms/gateb_entry.py` | `7a15ecae6026cfcc9aec6a8290ad8b0358b1095d88a746b12728359f17fcbd52` |
| `src/upms/gateb_host.py` | `df22e205f1cb53ecc8706951755ce431f9f4bc59cae844eb3a3eab2c5e116832` |
| `src/upms/gateb_ledger.py` | `bf30b3b4610860ac0f620cbad2a344847cc71cd6f60aae0ba9bfd4c2a0827792` |
| `src/upms/gateb_recovery.py` | `0720c13f5da5b47ad4b0a5ccaa549799ff5be5cfe9a96725dd0e03a45c79f1e0` |
| `src/upms/process.py` | `45e7c2dbdb6e0ab0e8f5b850f005924799a7aa1b2a0913f1067cc764ed80b7d0` |
| `src/upms/upgrade.py` | `42c9dbd07654648e69ee88d250463592db217ed224ea8bd12a0caa98972a4b36` |
| `src/upms/upgrade_capture.py` | `d55413018c5c59bc2f3971c2059578d4b0347dd095e0a8763bceb0140a6c2f74` |
| `src/upms/upgrade_roles.py` | `e0028017e68317743e400d8d5fee10d0979bc6f9e37497ca0f93c68ca3adc739` |
| `tests/__init__.py` | `cab6c3bcd929d318a6f98c1bd427f05d0f55bbbe104b989b447dc1e5849d5c79` |
| `tests/__main__.py` | `b8ba78dc5b7f41b1e2c9f23a98d5196f96dbfb1a2755633b7f0c17b84a9575d8` |
| `tests/fixture_host.py` | `973b6369ca220dca87a090d3edf354b2796f759b4d92c4c7d7374c8aab64c1b4` |
| `tests/gateb_site/sitecustomize.py` | `7395276a06d5892f6c81e290ca4f82c6e7a1a3610606857caec69ffe40b931fc` |
| `tests/gateb_staging.py` | `6ff1363b9a83b20ac8d2537169b0f5d838c69812a3bb6197b424d761b487709e` |
| `tests/test_gateb_b0d.py` | `847eb749e6eacb8fa3186f134e94db130d790b97eeb9d5b2143b693fd7812648` |
| `tests/test_gateb_b3_glue.py` | `cfe017176a8f391794277fdabe8302c106780faf1b25c58b0ba6ea2b3f5f32cd` |
| `tests/test_upgrade_image.py` | `d0f7b1de1681401949bbaecac9e9141e5cc393ac77aa5edfd5f7833108915cc2` |
| `workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r7_2026-12-18.md` | `f525ff2c8a2a1cac4641d010c6523c9239e4a7f8858f17c99e14926959a6b5ae` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r8_2026-12-18.md` | `b0ce99c3258d5806322e92df1b3167dc131b7e35346a72d4d717e131f955e41f` |
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r7_2026-12-18.md` | `ad6bdf57dbbea3072182400b730c82d97a3debdf7422293a7f70cd60189a08b5` |
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r4_2026-12-19.md` | `0fa52c46f464251e0fb14526b512566bc842236a87124e3531d53dab45beca27` |
| `workplans/active/UPMS_Gate_B_B0d_R3_and_B3_Glue_R2_Claude_Review_2026-12-19.md` | `f96ede015eeba606055d43dd0996f5ef8a37f659b846502b28488366123b4b2d` |
| `workplans/active/UPMS_Gate_B_Staging_Manifest_r2_2026-12-19.md` | `013504cd5ddc70f0cdebfde6ced69741003055d40ed8452a52c6e479c7872ec2` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Successor_Workplan_Candidate_2_2026-12-19.md` | `4f7b7507583b70eb3586ddbeb0bf1f0294f7611749a12aea065f905181248e9c` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Socket_Path_Exception_2026-12-19.md` | `caa78e30e7b500fa9e74efa9e44c7c958e49bc3ae4cdbb0f64ac063d350a610d` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_2026-12-19.md` | `029741fca703422645b8a177479afcee65a36c1f8a3a55901a8e7841134a97a1` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_Clarifications_2026-12-19.md` | `e799c9964fcc3e658cacbc503557f3c40f61996230a1035d06ad6fdacfea81f0` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md` | `cb24d4f9360701151409d53a5530a97a5e45c9dbf2091485d1552255efba7fdc` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_B0d_and_Successor_C2_2026-12-19.md` | `c95aec3a870207fd03d93241c1b7e3d2316c8cc91c703ae52726c94b0e302e8b` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_4.md` | `2bd7b1ef57612312f5cd24dc8e953d19450e8b99661335fcc3ae9b775da36793` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
