# UPMS Gate B staging manifest r8

20 December 2026 · SSDP 7.2.1 · Codex · Worktree review candidate

R is the repository root. W is `R/.dev/wt16m` on
`upms-increment-16c-merged` over `6865e90b46319a6e1a317d18dc5a6e57f6725c1e`.
The candidate is the working copy. The designated mutable index is
`workplans/README.md`. It is outside this manifest.

| Finding | Binding |
|---|---|
| F-R8-01 | The final test snapshot and exact replay edits bind the guard witnesses and the N24 disposition. |
| F-R8-02 | The workload source and helper test bind the named trust refusal and preserved drain. |
| F-R8-03 | The helper source and amendment bind the provisional per-stream calculation. |
| F-R8-04 | The amendment binds the verifier inventory's scope and the remaining qualification. |
| F-R8-05 | The test source and signal replay bind the fixture's inherited-SIGINT behavior. |
| F-R8-06 | The final per-file index, test logs and report bind the result of every run to its snapshot. |

The installed READER path, SC-R4-1 option (a) inventory, installed
initialization under SC-R5-INIT and verifier restore remain held.
The r8 amendment and the R13 r5 binding await independent review and
owner ratification. Capacity r6 remains proposed.

## Candidate files relative to W

| File | SHA-256 |
|---|---|
| `src/upms/archive.py` | `ebd83c02ab4edf3c6889dd857e3d837fae01278b6cc82e484abcdefff2fe69a8` |
| `src/upms/backup.py` | `732b72bd27c83e324a8eaef3d5c3319e7dfdb077ff2630d3e0db3621b4e95831` |
| `src/upms/gateb_b3_capacity.py` | `bf9ca0e5bfbfdab0258c290f99b4befd44b5452432e6699393eb493abc7651ee` |
| `src/upms/gateb_b3_glue.py` | `dd3a417aa000cfb27f5bfa829954e550cbfcbc05d0d80f88ce71c9e59f29a705` |
| `src/upms/gateb_b3_helper.py` | `758bdf4a83c4f3fa19edf030b9bbf765c73f8d3fd475b6de2c718891e6905400` |
| `src/upms/gateb_b3_workload.py` | `d4080d5d2310641191de732dbf91a9511179aa455bf6d0e7d4857ad1d31cf2a7` |
| `src/upms/gateb_recovery.py` | `88b2b615aa64799496978106149d8f58ab77cab610a7d626761eb866e888d62d` |
| `src/upms/upgrade_capture.py` | `a0c11123dad85cb3483bd29c3a5d23c9a7bde2502288d5ea433227cd4fa10c81` |
| `src/upms/upgrade_source.py` | `bb9bea3051c536f688325c21c74cb64f1aefdbd528493c8e55440aae3093ff78` |
| `tests/__main__.py` | `42bff0646d97e7e35173e302482d21509913f85947c9328d14748218791b366c` |
| `tests/fixture_host.py` | `99466d5a7dcae6215ee2e11f739483c002959e7d361845876f1f82ebf5735565` |
| `tests/gateb_b3_initializer_fingerprints.json` | `2817864474f68bb082d540aea38c974d4d8a68c65f0da2b4394648d9024d01fc` |
| `tests/test_gateb_b3_capacity.py` | `6634f03557d9323a2da947980578d035e326e1751a8e77986cc4a8fe35c6982b` |
| `tests/test_gateb_b3_glue.py` | `a1abc66b0cec3c7355e19b0a17b3485e95db63e8cff9a0cb524e1e5156deae1b` |
| `tests/test_upgrade_source.py` | `5f8632dfe2abbf4f7e15f2eb78947dc3d35837d00c0452612e7ead41b8af695d` |
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r8_2026-12-20.md` | `fb6338c2f97c92e9c9497b53f45c6cc049e57ff5ed1fcec2ffd4013c2702a326` |
| `workplans/active/UPMS_Gate_B_R13_Socket_Sidecar_Amendment_Draft_r5_2026-12-20.md` | `03a9a8ab608f5a32ddf814e6ebbef0a75fae0c6cf429f77f79820a46e0899c22` |
| `workplans/active/UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r8_2026-12-20.md` | `692d5e588514b6cb6ba47443c15835f2d55eb6818c3ec3312552a63add4524e2` |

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
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r7_2026-12-20.md` | `b4227eba70ec41b3d16be2fd0049b1acc99011ae5fa297c16db48438934121b6` |
| `workplans/active/UPMS_Gate_B_Staging_Manifest_r7_2026-12-20.md` | `e30c869762e4ee2a3ec726e35ff7e042a0b5403ce3206da36f483af8047919e5` |
| `workplans/active/UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r7_2026-12-20.md` | `f679dcecf098ca7b514b147714149e7be13493eb28f05df9b66eb922692158f2` |
| `workplans/active/UPMS_Gate_B_R13_Socket_Sidecar_Amendment_Draft_r4_2026-12-20.md` | `ec09059e2329f80f041621062b7929cf13cf002bfba3c3e6a3859a570e85e8d2` |
| `workplans/active/UPMS_Gate_B_B3_Glue_R7_and_R13_Sidecar_R4_Claude_Review_2026-12-20.md` | `4c8faa1726143b004d29808e070cddd3c5529d538db0c47ead8db3e082af3e59` |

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

## Final fixture evidence relative to R

| File | SHA-256 |
|---|---|
| `.dev/logs/s16cb3k/final/campaign.py` | `9215d5b542af1bd12db66240cccd8c2070786c1f21740386661d44581af1d273` |
| `.dev/logs/s16cb3k/final/r8.sha256` | `787ccbbd2f02074e25da5a6c698d7521aaa1acb9870e59e41f8978f0b6d8ddc3` |
| `.dev/logs/s16cb3k/final/edits.json` | `11faebde8ad0f0d4293c23a7290bf7ced5c3199bc0bfa6a77f100c1b0a171f57` |
| `.dev/logs/s16cb3k/final/reported-logs.sha256` | `0631216185a9219ee12a025cd10d9e3351fdd1648ab7002cabf57de30a24c5d4` |
| `.dev/runs/s16cb3k/findings.md` | `692d5e588514b6cb6ba47443c15835f2d55eb6818c3ec3312552a63add4524e2` |
| `.dev/logs/s16cb3k/final/replay/results.tsv` | `3569d07ce02521c0fb5ee12a702fedc7f41181ad7c2a0282d770af3e5fdf5d58` |
| `.dev/logs/s16cb3k/final/signal/results.tsv` | `68f86c38c9bb289fdc996cfdb66f4457d9628a725acb088558f9956a8f43947e` |
| `.dev/logs/s16cb3k/final/local/results.tsv` | `077252771f4ce8b63347f2a8705d1e27a7eabd6ddf952d3a3dc7573ecece304c` |
| `.dev/logs/s16cb3k/final/broad/results.tsv` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
