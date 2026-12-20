# UPMS Gate B staging manifest r5

## Change map

| Finding | Bound delta |
|---|---|
| SC-R4-1 and F-R5-12 | Bind B-3 r5 and R13 r2. The anchor and selection remain held proposals. |
| F-R4-01, F-R4-04 and F-CAP2-05 | Bind the v5 oracle, source plan checks and large-table fixture. |
| F-R4-02 to F-R4-06 | Bind scoped observation, guard tests, text carry and source launch controls. |
| F-R5-01 to F-R5-04 | Bind helper operations, scoped refusal replies, intake latch and mutation tests. |
| F-R5-05 to F-R5-11 | Bind last-use ownership, write-phase locks, stream capture, descriptor closure, deadlines, caller text and dump rule. |
| F-CAP2-01 and F-CAP2-02 | Bind ID checks, archive expansion controls and image plaintext limit. |

20 December 2026 · SSDP 7.2.1 · Codex · Review candidate. Installed E24 held.

R is the repository root. W is `R/.dev/wt16m`. The base is
`8e494f5496c94f4807932d27d3a08d817dca47e2` on `upms-increment-16c-merged`.
B-3 r4 was committed as `67341f3`. The cross-family review binds its subject export at `9b18b69`. This
manifest binds the worktree candidate, named inputs and realized fixture
evidence. Ratification and positive installed staging are separate
owner actions. SC-R4-1 option (a) and the R13 entries for its sinks are held
pending the owner's decision. The initializer closure is open under SC-R5-INIT.

Run `nice -n 19 python -m tests` with `PYTHONPATH=src:.`. Use
`R/.dev/env/bin/python`. For the B-3 package set `UPMS_B3_RELOCATABLE_PG`
to `R/.dev/fixtures/b3-pg-16.15/install` and `UPMS_B3_PATCHELF` to
`R/.dev/fixtures/b3-pg-16.15/tool/bin/patchelf`. The fixture rebuilds its
package with relocated interpreter, libraries and share files and reports
its file inventory. Schema-44 image and ordinary archive tests use
`UPMS_PG_BIN=R/.dev/env/bin` because that fixture has `btree_gist`.
The scratch files and logs live in `R/.dev/logs/s16cb3h`. The short
socket alias used for tests resolves to a held fixture directory there.
No published fixture result grants live admission or capacity qualification.

## Candidate and authority bindings relative to W

| File | SHA-256 |
|---|---|
| `ops-draft/upms-luks.sh` | `c6365c3c3d5a28fb69fcde271a55ceb832cafc29fc32a3fe0a2f61dc745c7692` |
| `src/upms/archive.py` | `db9e6d61c63e5ceb7bfe9b7e0fb4d0da0e13ad070937946e0546ae81becb6fe1` |
| `src/upms/committer.py` | `9e6adfd246a4da7463881f76b4d5e29fcbe5d187251c2d26432a9ff062b92767` |
| `src/upms/daemon.py` | `e02b60fca910e34520d06b67f18ea60d53d95cdd46706b43557021eb529c87f2` |
| `src/upms/gateb_adapter.py` | `836e3706a72e656974edc0727253d818e35524b09312c7aa058c581eb383a9b4` |
| `src/upms/gateb_b0d_birth.c` | `190c7257ce64f5cfd916f6097a9c00faaaeda6b9c2d64519731dba05125de9eb` |
| `src/upms/gateb_b0d_close.py` | `06863390d33659383c74b1e4eed152a95420836b955c0e522c8a129286e32983` |
| `src/upms/gateb_b0d_cutover.py` | `bc74c222c2bd6b98f324d614621a1c011b0194e16b54ba92a39e97f8f1ef2373` |
| `src/upms/gateb_b0d_launch.py` | `c9da1463aafa4b11df02fe4c841627ed73285d651f23bea518c7580f3729401d` |
| `src/upms/gateb_b0d_lock.py` | `5445e112e543ba93c5acf1ed7a211711dd52f41380d34781c561c16665b0ab51` |
| `src/upms/gateb_b3_birth.c` | `d590d518af68cc903199b50f4b48367513178dc36b92da5e32e22cadc7866600` |
| `src/upms/gateb_b3_glue.py` | `10cc70daf9c331fa60fbecb6bd5d496c1943fe37404dedea95307f044ce04bba` |
| `src/upms/gateb_b3_helper.py` | `9a9f7eb842cd6ef2ffe66bc2d0a9325269d726f1f0720a606787fda57cd2c973` |
| `src/upms/gateb_b3_workload.py` | `26b6f303acd166d8de0795d06061fa1d391afac4ab820d7d44d843244734170b` |
| `src/upms/gateb_entry.py` | `7a15ecae6026cfcc9aec6a8290ad8b0358b1095d88a746b12728359f17fcbd52` |
| `src/upms/gateb_first_write.py` | `9862f3d3b6470a14d588127f2eb1a0d4302bae921fbf60ceecf66901796d7cef` |
| `src/upms/gateb_host.py` | `df22e205f1cb53ecc8706951755ce431f9f4bc59cae844eb3a3eab2c5e116832` |
| `src/upms/gateb_ledger.py` | `bf30b3b4610860ac0f620cbad2a344847cc71cd6f60aae0ba9bfd4c2a0827792` |
| `src/upms/gateb_lock.py` | `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9` |
| `src/upms/gateb_protocol.py` | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `src/upms/gateb_recovery.py` | `2e4ad2d71092a58b15a731586f6d89853e2c4286f1c35db21f1995a35c517227` |
| `src/upms/upgrade.py` | `1a9620a6dea4e97511e2b61162e3cc08dcd796861609f851ccdb8e0b2cba3d0a` |
| `src/upms/upgrade_capture.py` | `f7b2d9166b85585b217eedbe3225cd72ca9c268099669b4070a61894c132d3c0` |
| `src/upms/upgrade_image.py` | `d4730efe27a1386b9fe1d9d19176877ebb3cd1826146f1994ba677dd492a3d89` |
| `src/upms/upgrade_roles.py` | `3a2dfb186f9f37c200cd7830c6c4a1281a930254e7b61158ed5e1606bf4ffbae` |
| `src/upms/upgrade_source.py` | `edb110fce757ac3ed163fd0b6ed34a1f62c9c9df00e5647dd3514d6f0fdae1d7` |
| `tests/__init__.py` | `cab6c3bcd929d318a6f98c1bd427f05d0f55bbbe104b989b447dc1e5849d5c79` |
| `tests/__main__.py` | `b8ba78dc5b7f41b1e2c9f23a98d5196f96dbfb1a2755633b7f0c17b84a9575d8` |
| `tests/fixture_host.py` | `973b6369ca220dca87a090d3edf354b2796f759b4d92c4c7d7374c8aab64c1b4` |
| `tests/gateb_site/sitecustomize.py` | `7395276a06d5892f6c81e290ca4f82c6e7a1a3610606857caec69ffe40b931fc` |
| `tests/gateb_staging.py` | `6ff1363b9a83b20ac8d2537169b0f5d838c69812a3bb6197b424d761b487709e` |
| `tests/test_gateb_b0d.py` | `847eb749e6eacb8fa3186f134e94db130d790b97eeb9d5b2143b693fd7812648` |
| `tests/test_gateb_b3_glue.py` | `824aeb2654baf00a276009aa34d67439cdca4705406706e5b99821609f5d786b` |
| `tests/test_gateb_protocol.py` | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |
| `tests/test_gateb_upgrade.py` | `4cc8e45fa00f8acec5007ade7be6c60e2ea170e50a64bf9dec1bab4ca1613f5f` |
| `tests/test_upgrade_image.py` | `6395bafe2888ea35f6e191c6b1b312153d277ba587b92accffdd8941c4f94d6d` |
| `workplans/README.md` | `aa1b9936269ba5eb3303a5fb510007a009dbf2f49236c2079faa99f2ac003854` |
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r7_2026-12-18.md` | `ad6bdf57dbbea3072182400b730c82d97a3debdf7422293a7f70cd60189a08b5` |
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r4_2026-12-19.md` | `0fa52c46f464251e0fb14526b512566bc842236a87124e3531d53dab45beca27` |
| `workplans/active/UPMS_Gate_B_B0d_R4_and_B3_Glue_R3_Claude_Review_2026-12-19.md` | `2ababaee1b214a105c976c30a1b7e81f642951f4de673ccb8caae4819d4eec43` |
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r3_2026-12-19.md` | `84c1ad204f8ad0ae062d9c921ecfd08c11ced802a585672ddf1c46cdd67d797a` |
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r4_2026-12-19.md` | `0fb7936aad2378558fea367326fef5980daae751a6eee0d9f4e1c05ac142d429` |
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r5_2026-12-20.md` | `c732490bb304e89267c37d304b4387716568f136e124dcb283c6d42b1f1a7b1b` |
| `workplans/active/UPMS_Gate_B_B3_Glue_R4_and_R13_Sidecar_R1_Claude_Review_2026-12-20.md` | `df040da0aa1757ebb71d06611fb4d2121636cdc7dbc06fc1c9bccda3c4d2fbd6` |
| `workplans/active/UPMS_Gate_B_R13_Socket_Sidecar_Amendment_Draft_r1_2026-12-19.md` | `477aba439963d2dbf1251062b03ee68e1b29a499a66541f15ee2140b9d8c7af0` |
| `workplans/active/UPMS_Gate_B_R13_Socket_Sidecar_Amendment_Draft_r2_2026-12-20.md` | `9a50b2591169222221a2f34368e5936a64bb78f141bf662013d08c73dcb591ec` |
| `workplans/active/UPMS_Gate_B_Staging_Manifest_r3_2026-12-19.md` | `bfdf1e69153b3b570de4722e6f586e07d5f3ff822bf9e4bf55ab29a9b0dc9c29` |
| `workplans/active/UPMS_Gate_B_Staging_Manifest_r4_2026-12-19.md` | `c8fbf15c007cabde2647c7ff12a8a15afba044af8874ff47ab692efbe15d4e12` |
| `workplans/active/UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r4_2026-12-19.md` | `ac927284828917bc86b2c0b866b6511d6acb7833effb9769583ff71aa2272143` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Successor_Workplan_Candidate_2_2026-12-19.md` | `4f7b7507583b70eb3586ddbeb0bf1f0294f7611749a12aea065f905181248e9c` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Socket_Path_Exception_2026-12-19.md` | `caa78e30e7b500fa9e74efa9e44c7c958e49bc3ae4cdbb0f64ac063d350a610d` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_2026-12-19.md` | `029741fca703422645b8a177479afcee65a36c1f8a3a55901a8e7841134a97a1` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_Clarifications_2026-12-19.md` | `e799c9964fcc3e658cacbc503557f3c40f61996230a1035d06ad6fdacfea81f0` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_E24_Key_Free_Launch_Helper_2026-12-19.md` | `9792606869501bda66c1add2727023f81c4d0233241dff2ddd32c1c73b4eebb0` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_B0d_R4_2026-12-20.md` | `a9f8e8b035d15e06505853bcac81209bb7998fdbc6a8461ad3f9436ccb78e669` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_B0d_and_Successor_C2_2026-12-19.md` | `c95aec3a870207fd03d93241c1b7e3d2316c8cc91c703ae52726c94b0e302e8b` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `workplans/active/UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r5_2026-12-20.md` | `21d9a1047deb593b50d2432fc573db6cb773e3844c0654847a24aaa913753446` |

## Fixture and review artifacts relative to R

| File | SHA-256 |
|---|---|
| `.dev/fixtures/b3-pg-16.15/postgresql-16.15.tar.bz2` | `c1575341fa7bd40f5274ea465b34390f4dc64cdd0770af327005caaeb9f6b7ed` |
| `.dev/fixtures/b3-pg-16.15/tool/bin/patchelf` | `bc38d10bf747fb2e14c48e1d28e789035cd5b44f4eb04706b8c2078e54522c6d` |
| `.dev/logs/s16cb3h/b3-r5-final.log` | `506f35d3a02c2206633a67f673eca8417241ec7fe178a60fbd8579d09d24af9f` |
| `.dev/logs/s16cb3h/legacy-final.log` | `cdce9c85480e18b4a5ac0ae4470c88396e5e2702d47a1fb796fdd9530f90ff93` |
| `.dev/logs/s16cb3h/archive-r5-final.log` | `38eb0cb537b027946ea55bf723be4768a7df0ab10542ff51b87e4bf3c60d75d5` |
| `.dev/logs/s16cb3h/run-mutations.py` | `cb3d2e05120e240bb413be331dbfff77a38cd0448a4214f2ef40584459ba1c74` |
| `.dev/logs/s16cb3h/mutation-summary.tsv` | `8ec3c9bbcb6dfda1554209f1094fa0145c93d11d8d03ced897252241b342299d` |
| `.dev/logs/s16cb3h/final-mutants/mutation-summary.tsv` | `b85b710abecad9918e9f4a4319ddeb73722754b47848bc2a87abe533dd68d56c` |
| `.dev/wip/i16c/capacity/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_R2_Claude_Review_2026-12-20.md` | `0c696f116cba7006d775d25e78e3d87ad8a6118256b824bd360b2496656d25c1` |
| `.dev/runs/s16cb3h/findings.md` | `21d9a1047deb593b50d2432fc573db6cb773e3844c0654847a24aaa913753446` |
