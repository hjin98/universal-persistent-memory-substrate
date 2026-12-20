# UPMS Gate B staging manifest r4

19 December 2026 · SSDP 7.2.1 · Codex · Closed candidate.

R is the repository root. W is `R/.dev/wt16m`. The base is
`e13f8ff7c6efb29a73b04c699816cff94dd9c335` on
`upms-increment-16c-merged`. The r3 manifest supplies the historical
closed staging evidence. This manifest binds the r4 code, draft
authority and fixture artifacts. The installed selector and independent
READER refusal remain in force. Re-staging for enablement needs
approval of the exact B-3 and R13 package.

The fixture Python entry is `R/.dev/env/bin/python` with
`PYTHONPATH=src:.`. The test runner is `nice -n 19 python -m tests`.
The fixture package takes its PostgreSQL install from
`R/.dev/fixtures/b3-pg-16.15/install` and its patchelf from the adjacent
`tool/bin`. The recipe in `WorkloadFixture.install_postgres` copies
programs, interpreter, static dependency closure and share files.
It patches the interpreter and RPATH and checks the resulting files.
The runtime inventory lists 699 digests from the exact r4 regression.
Its native ELF interpreter field includes the fixture prefix.
A later prefix needs a new inventory.

`b3-native-r4.so` was built from `src/upms/gateb_b3_birth.c` using
GCC 11.4.0 with `-std=c11 -O2 -Wall -Wextra -Werror -fPIC -shared`.
The artifact has mode 0555. The fixture's separate first-access
harness was built from the same C source. The composed PostgreSQL
run supplies placement and population through fixture seams.

## Fixture artifacts relative to R

| File | SHA-256 |
|---|---|
| `.dev/fixtures/b3-pg-16.15/postgresql-16.15.tar.bz2` | `c1575341fa7bd40f5274ea465b34390f4dc64cdd0770af327005caaeb9f6b7ed` |
| `.dev/fixtures/b3-pg-16.15/tool/bin/patchelf` | `bc38d10bf747fb2e14c48e1d28e789035cd5b44f4eb04706b8c2078e54522c6d` |
| `.dev/logs/s16cb3g/b3-native-r4.so` | `390679683be4b1abf42a3d7cf7816ef6a5bb831ed404bcff7c9e6a22723a0ef2` |
| `.dev/logs/s16cb3g/fixture-relocated-inventory-r4.json` | `0cd80ae1fce1530bb6e8502bc4fff11e77c5e71c0e55f0d0f8d67ff07768a4c9` |
| `.dev/logs/s16cb3g/b3-r4-final.log` | `445a588cc1a2aaeb8daf387b440fde7399aa8e446e3f5d27ed5d44975d24ba77` |
| `.dev/logs/s16cb3g/legacy-image-r4.log` | `a3f0f1e2678236aac30aa08631ef133107be31c86b7c4d7fa5e63e4dfe9121b7` |
| `.dev/logs/s16cb3g/mutants-r4-summary.log` | `ea18d7e10b1c5e40543004d6e812fe3bc28745b8dd36bca655403cd161f5ed9c` |
| `.dev/logs/s16cb3g/mutant-legacy-probe-rerun.log` | `7093c6515760ae4d9d7fba7a6a8c705898012c2c429868b487e61f312da48bbb` |

## Code, entry and authority bindings relative to W

| File | SHA-256 |
|---|---|
| `ops-draft/upms-luks.sh` | `c6365c3c3d5a28fb69fcde271a55ceb832cafc29fc32a3fe0a2f61dc745c7692` |
| `src/upms/archive.py` | `d478bb90412e4c8cfe74b1df11ac8a4e4527b99c18735319bec4288b8fac536b` |
| `src/upms/committer.py` | `9e6adfd246a4da7463881f76b4d5e29fcbe5d187251c2d26432a9ff062b92767` |
| `src/upms/daemon.py` | `e02b60fca910e34520d06b67f18ea60d53d95cdd46706b43557021eb529c87f2` |
| `src/upms/gateb_adapter.py` | `836e3706a72e656974edc0727253d818e35524b09312c7aa058c581eb383a9b4` |
| `src/upms/gateb_b0d_birth.c` | `190c7257ce64f5cfd916f6097a9c00faaaeda6b9c2d64519731dba05125de9eb` |
| `src/upms/gateb_b0d_close.py` | `06863390d33659383c74b1e4eed152a95420836b955c0e522c8a129286e32983` |
| `src/upms/gateb_b0d_cutover.py` | `bc74c222c2bd6b98f324d614621a1c011b0194e16b54ba92a39e97f8f1ef2373` |
| `src/upms/gateb_b0d_launch.py` | `c9da1463aafa4b11df02fe4c841627ed73285d651f23bea518c7580f3729401d` |
| `src/upms/gateb_b0d_lock.py` | `5445e112e543ba93c5acf1ed7a211711dd52f41380d34781c561c16665b0ab51` |
| `src/upms/gateb_b3_birth.c` | `d590d518af68cc903199b50f4b48367513178dc36b92da5e32e22cadc7866600` |
| `src/upms/gateb_b3_glue.py` | `8c245c8646ba4d7dea8845e4da3e49533d4fb257b0652c88420fcd5a5535eb2d` |
| `src/upms/gateb_b3_helper.py` | `6d3b325f7c397a164a42370ff86bebb2551fd3450382461ccbeb99b8c2861293` |
| `src/upms/gateb_b3_workload.py` | `dad988751a6d91028f792b346c9c9af4065fdb150426d50148904e39262e1cfb` |
| `src/upms/gateb_entry.py` | `7a15ecae6026cfcc9aec6a8290ad8b0358b1095d88a746b12728359f17fcbd52` |
| `src/upms/gateb_first_write.py` | `9862f3d3b6470a14d588127f2eb1a0d4302bae921fbf60ceecf66901796d7cef` |
| `src/upms/gateb_host.py` | `df22e205f1cb53ecc8706951755ce431f9f4bc59cae844eb3a3eab2c5e116832` |
| `src/upms/gateb_ledger.py` | `bf30b3b4610860ac0f620cbad2a344847cc71cd6f60aae0ba9bfd4c2a0827792` |
| `src/upms/gateb_lock.py` | `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9` |
| `src/upms/gateb_protocol.py` | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `src/upms/gateb_recovery.py` | `0720c13f5da5b47ad4b0a5ccaa549799ff5be5cfe9a96725dd0e03a45c79f1e0` |
| `src/upms/upgrade.py` | `2077ff6db05914dfc25c2b223048fde5774274661c19e8f5197186fa5e682c61` |
| `src/upms/upgrade_capture.py` | `712b5189d418041b8d1852c22a1bfe8ecfdb111e82a8a5e7e3b987e4d205bafe` |
| `src/upms/upgrade_roles.py` | `e0028017e68317743e400d8d5fee10d0979bc6f9e37497ca0f93c68ca3adc739` |
| `tests/__init__.py` | `cab6c3bcd929d318a6f98c1bd427f05d0f55bbbe104b989b447dc1e5849d5c79` |
| `tests/__main__.py` | `b8ba78dc5b7f41b1e2c9f23a98d5196f96dbfb1a2755633b7f0c17b84a9575d8` |
| `tests/fixture_host.py` | `973b6369ca220dca87a090d3edf354b2796f759b4d92c4c7d7374c8aab64c1b4` |
| `tests/gateb_site/sitecustomize.py` | `7395276a06d5892f6c81e290ca4f82c6e7a1a3610606857caec69ffe40b931fc` |
| `tests/gateb_staging.py` | `6ff1363b9a83b20ac8d2537169b0f5d838c69812a3bb6197b424d761b487709e` |
| `tests/test_gateb_b0d.py` | `847eb749e6eacb8fa3186f134e94db130d790b97eeb9d5b2143b693fd7812648` |
| `tests/test_gateb_b3_glue.py` | `cb270c10d4f0e331f564c2ac272c276bdd10be97b0a68c31f06fae82caeb9d31` |
| `tests/test_gateb_protocol.py` | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |
| `tests/test_gateb_upgrade.py` | `4cc8e45fa00f8acec5007ade7be6c60e2ea170e50a64bf9dec1bab4ca1613f5f` |
| `tests/test_upgrade_image.py` | `d0f7b1de1681401949bbaecac9e9141e5cc393ac77aa5edfd5f7833108915cc2` |
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r7_2026-12-18.md` | `ad6bdf57dbbea3072182400b730c82d97a3debdf7422293a7f70cd60189a08b5` |
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r4_2026-12-19.md` | `0fa52c46f464251e0fb14526b512566bc842236a87124e3531d53dab45beca27` |
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r3_2026-12-19.md` | `84c1ad204f8ad0ae062d9c921ecfd08c11ced802a585672ddf1c46cdd67d797a` |
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r4_2026-12-19.md` | `0fb7936aad2378558fea367326fef5980daae751a6eee0d9f4e1c05ac142d429` |
| `workplans/active/UPMS_Gate_B_R13_Socket_Sidecar_Amendment_Draft_r1_2026-12-19.md` | `477aba439963d2dbf1251062b03ee68e1b29a499a66541f15ee2140b9d8c7af0` |
| `workplans/active/UPMS_Gate_B_Staging_Manifest_r3_2026-12-19.md` | `bfdf1e69153b3b570de4722e6f586e07d5f3ff822bf9e4bf55ab29a9b0dc9c29` |
| `workplans/active/UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r4_2026-12-19.md` | `ac927284828917bc86b2c0b866b6511d6acb7833effb9769583ff71aa2272143` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Successor_Workplan_Candidate_2_2026-12-19.md` | `4f7b7507583b70eb3586ddbeb0bf1f0294f7611749a12aea065f905181248e9c` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Socket_Path_Exception_2026-12-19.md` | `caa78e30e7b500fa9e74efa9e44c7c958e49bc3ae4cdbb0f64ac063d350a610d` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_2026-12-19.md` | `029741fca703422645b8a177479afcee65a36c1f8a3a55901a8e7841134a97a1` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_Clarifications_2026-12-19.md` | `e799c9964fcc3e658cacbc503557f3c40f61996230a1035d06ad6fdacfea81f0` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_E24_Key_Free_Launch_Helper_2026-12-19.md` | `9792606869501bda66c1add2727023f81c4d0233241dff2ddd32c1c73b4eebb0` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_B0d_and_Successor_C2_2026-12-19.md` | `c95aec3a870207fd03d93241c1b7e3d2316c8cc91c703ae52726c94b0e302e8b` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
