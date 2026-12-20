# UPMS Gate B staging manifest r7

20 December 2026 · SSDP 7.2.1 · Codex · Worktree review candidate

R is the repository root. W is `R/.dev/wt16m` on
`upms-increment-16c-merged` over `b5842f80ae4ce511e3047d90da83d52d2e6d178b`.
The candidate is the working copy. This manifest excludes
`workplans/README.md` because it is the mutable workplan index. An
integrating commit can bind its final README directly.

| Finding | Binding |
|---|---|
| F-R7-01 | Freeze the source and tests, bind mutant definitions, and record completed outcomes by exact suite. |
| F-R7-02 | Bind capacity r6, the named restore hold, and the separate stage operation and checkpoint privilege evidence. |
| F-R7-03 | Bind the initializer fingerprints and empty search-path witness. |
| F-R7-04 | Bind the dump and statement deadline text and executable budget. |
| F-R7-05 | Bind the checkpoint lifecycle, error paths and sampling. |
| F-R7-06 | Bind same-byte part verification. |
| F-R7-07 | Bind the verifier's fresh-cluster inventory predicate and negative. |
| F-R7-08 | Bind files directly and exclude the README index. |

Installed READER, SC-R4-1, SC-R5-INIT and the opaque verifier restore
remain held. Capacity r6 supplies the proposed fixture obligations under
the integrating D4 decision. Independent review and owner ratification
remain open. The report distinguishes earlier observations, completed
runs and missing full-suite results.

## Candidate files relative to W

| File | SHA-256 |
|---|---|
| `src/upms/archive.py` | `ebd83c02ab4edf3c6889dd857e3d837fae01278b6cc82e484abcdefff2fe69a8` |
| `src/upms/backup.py` | `732b72bd27c83e324a8eaef3d5c3319e7dfdb077ff2630d3e0db3621b4e95831` |
| `src/upms/gateb_b3_capacity.py` | `bf9ca0e5bfbfdab0258c290f99b4befd44b5452432e6699393eb493abc7651ee` |
| `src/upms/gateb_b3_glue.py` | `dd3a417aa000cfb27f5bfa829954e550cbfcbc05d0d80f88ce71c9e59f29a705` |
| `src/upms/gateb_b3_helper.py` | `c451546edb19edab3d93d830bde95ea2c777dc2a50fb4edfed65a0b849b78cd5` |
| `src/upms/gateb_b3_workload.py` | `064aeac4189addb8cd8040e9c3967e28fc93e7bce89fc2e01756a29a98a970fe` |
| `src/upms/gateb_recovery.py` | `88b2b615aa64799496978106149d8f58ab77cab610a7d626761eb866e888d62d` |
| `src/upms/upgrade_capture.py` | `a0c11123dad85cb3483bd29c3a5d23c9a7bde2502288d5ea433227cd4fa10c81` |
| `src/upms/upgrade_source.py` | `bb9bea3051c536f688325c21c74cb64f1aefdbd528493c8e55440aae3093ff78` |
| `tests/__main__.py` | `42bff0646d97e7e35173e302482d21509913f85947c9328d14748218791b366c` |
| `tests/fixture_host.py` | `99466d5a7dcae6215ee2e11f739483c002959e7d361845876f1f82ebf5735565` |
| `tests/gateb_b3_initializer_fingerprints.json` | `2817864474f68bb082d540aea38c974d4d8a68c65f0da2b4394648d9024d01fc` |
| `tests/test_gateb_b3_capacity.py` | `6634f03557d9323a2da947980578d035e326e1751a8e77986cc4a8fe35c6982b` |
| `tests/test_gateb_b3_glue.py` | `93834dfb7953fcb9ad4d83c4230e9debd8df41ebb797c6ac624ef3b9971ca9cb` |
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r7_2026-12-20.md` | `b4227eba70ec41b3d16be2fd0049b1acc99011ae5fa297c16db48438934121b6` |
| `workplans/active/UPMS_Gate_B_R13_Socket_Sidecar_Amendment_Draft_r4_2026-12-20.md` | `ec09059e2329f80f041621062b7929cf13cf002bfba3c3e6a3859a570e85e8d2` |
| `workplans/active/UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r7_2026-12-20.md` | `f679dcecf098ca7b514b147714149e7be13493eb28f05df9b66eb922692158f2` |

## Authority and predecessor inputs relative to W

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r4_2026-12-19.md` | `0fa52c46f464251e0fb14526b512566bc842236a87124e3531d53dab45beca27` |
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r6_2026-12-20.md` | `d5b1921fb0b7c82ca0ac90e5cda2cc2cf8912005a8bf21ece698f04947f7cca8` |
| `workplans/active/UPMS_Gate_B_B3_Glue_R6_and_R13_Sidecar_R3_Claude_Review_2026-12-20.md` | `de46357da2b3bc052a4762e0018d0ac69bc6400a9f3806b1d8659b1d55a3414f` |
| `workplans/active/UPMS_Gate_B_R13_Socket_Sidecar_Amendment_Draft_r3_2026-12-20.md` | `1bbe4b0a8dea7ce56534d85f99971e1ec58bf95624ee19b3c9da691456cb1744` |
| `workplans/active/UPMS_Gate_B_Staging_Manifest_r6_2026-12-20.md` | `0245bb0ff81a1e6e87900405b1bbb41806f36497d5e5cc38f638129b3b2d697c` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Socket_Path_Exception_2026-12-19.md` | `caa78e30e7b500fa9e74efa9e44c7c958e49bc3ae4cdbb0f64ac063d350a610d` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md` | `cb24d4f9360701151409d53a5530a97a5e45c9dbf2091485d1552255efba7fdc` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_B0d_R4_2026-12-20.md` | `a9f8e8b035d15e06505853bcac81209bb7998fdbc6a8461ad3f9436ccb78e669` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_B0d_and_Successor_C2_2026-12-19.md` | `c95aec3a870207fd03d93241c1b7e3d2316c8cc91c703ae52726c94b0e302e8b` |
| `workplans/active/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md` | `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |

## PostgreSQL fixture inputs relative to R

| File | SHA-256 |
|---|---|
| `.dev/env/bin/postgres` | `beb140ed6132ef48bbba880efab3532692ed65f844fd674e009aa44b3dfe6e85` |
| `.dev/env/lib/btree_gist.so` | `aec8c31ef039b055d2b4e4cf6cad1148024db05fc5a763ba038141f4d43b606f` |
| `.dev/fixtures/b3-pg-16.15/install/bin/initdb` | `f21f7811dfa06c80b1662a6af6b074a2f42d52c7ac2467aab765448542521bb0` |
| `.dev/fixtures/b3-pg-16.15/install/bin/pg_config` | `aa355ea624b72ff5b27dfc534d03d707e1816f4e04b72f3f31fff24798d24966` |
| `.dev/fixtures/b3-pg-16.15/install/bin/pg_controldata` | `91b9ad4e90244d871b57b363d1104a658f48edf759d4d105f0551c66bfa4beee` |
| `.dev/fixtures/b3-pg-16.15/install/bin/pg_dump` | `f78c1b69fa157d256aa027b70580f05dd4e1c23e30a53001ec7606501578f8e3` |
| `.dev/fixtures/b3-pg-16.15/install/bin/pg_restore` | `8c4faee30fe744c3bf49ae845eda06657b0eb11c3de5be390d033e395f762fbe` |
| `.dev/fixtures/b3-pg-16.15/install/bin/postgres` | `dd70606f8ed730b1f86b552d9e1513436b2841194e2de9f1bf35af14e5b26388` |
| `.dev/fixtures/b3-pg-16.15/postgresql-16.15.tar.bz2` | `c1575341fa7bd40f5274ea465b34390f4dc64cdd0770af327005caaeb9f6b7ed` |
| `.dev/fixtures/b3-pg-16.15/tool/bin/patchelf` | `bc38d10bf747fb2e14c48e1d28e789035cd5b44f4eb04706b8c2078e54522c6d` |
| `.dev/wt16m/probes/gate0/pip-freeze.txt` | `7806cae7c0accc4f97f74783fdf0d8c576204ff7dff087d366467c3e794f8eab` |

## Reported evidence relative to R

| File | SHA-256 |
|---|---|
| `.dev/logs/s16cb3j/campaign.py` | `f47267ffd78a09e98d924582dc89023411979eb9cbe60033159c15a9311836af` |
| `.dev/logs/s16cb3j/candidate-delivery.sha256` | `615055557a91130e4a384a8e522bbf38b1726a4eaaaef5b42d92eff4a343c3c0` |
| `.dev/logs/s16cb3j/candidate-final.sha256` | `f951c48eaa92f60fe90c2a1c3573cb22aed3cf55c4f8e870ca63c2296ef58e61` |
| `.dev/logs/s16cb3j/candidate-r7-final.sha256` | `4c7e5deabfe49942a50cef5e1498eb63be2594f83a5e26f52381dd81f565d33e` |
| `.dev/logs/s16cb3j/candidate-r7.sha256` | `35c5aad1085fa15b4fba589f7ad5413cec283aed4b43606c87617e251a4970e9` |
| `.dev/logs/s16cb3j/candidate.sha256` | `8a62682636c425c85596ee146b729bc9e74475b1de38c7f79bcca54737d03b11` |
| `.dev/logs/s16cb3j/deliver.py` | `41487466fb02696f60a4be0c824180c2c1a2dc50bddc0251ef382418b1f204fd` |
| `.dev/logs/s16cb3j/mutants.json` | `8c50966cb67f754ed708b0ac3792a6db6020524de4f9d072c825d7295fc9e8c9` |
| `.dev/logs/s16cb3j/new-guard-witnesses.json` | `dc10e8b3bb3ad9881bc3444bbfb6c7dac74679dc0052e29591fd050aeb68715c` |
| `.dev/logs/s16cb3j/report-on-completion.py` | `fcd53a9dac8aae1d9d1bc3e03bc9fba1d865fd96f98c364c04055270e5f69be7` |
| `.dev/logs/s16cb3j/reported-logs.sha256` | `a9a76385574b816530d917bdbca25a0e7375e0e8ca7fcfca486bb68c6bcd5af5` |
| `.dev/logs/s16cb3j/reported-results.tsv` | `fccf0432ea641c7b854e8e246308577369e9af5d14cc6883c099c76036b7371d` |
| `.dev/runs/s16cb3j/findings.md` | `f679dcecf098ca7b514b147714149e7be13493eb28f05df9b66eb922692158f2` |
