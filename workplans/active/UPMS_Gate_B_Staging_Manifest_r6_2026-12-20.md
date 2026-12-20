# UPMS Gate B staging manifest r6

## Change map

| Finding | Binding |
|---|---|
| F-R6-01 | Bind the guard campaign, PostgreSQL negatives and complete regression. |
| F-R6-02 | Bind the closed inventory code and R13 r3 activation text. |
| F-R6-03 | Bind the fresh interpreter fixture and environment-name checks. |
| F-R6-04 | Bind channel cleanup code and direct-child exit witnesses. |
| F-R6-05 | Bind the two initializer operations and the r6 hold. |
| F-R6-06 | Bind the checked anchor migration and inspection paths. |
| F-R6-07 | Bind the verbose plan check and real select-list negative. |
| F-R6-08 | Bind the statement timeout and the unqualified source window. |
| F-R6-09 | Bind the identity-based descriptor witness. |
| F-R6-10 | Bind the discovery fence and refusal test. |
| F-R6-11 | Bind the selection descriptor, hashes and timed stream controls. |
| F-R6-12 | Bind the R13 r3 corrections. |
| F-CAP3-02 and F-CAP3-03 | Bind effective launch pins, stopped checksums and lock fixture evidence. |
| F-CAP5-01 to F-CAP5-03 | Bind the capacity proposal, review delta, paced-load code and verifier sync deadline. |

20 December 2026 · SSDP 7.2.1 · Codex · Worktree review candidate

R is the repository root. W is `R/.dev/wt16m`. The branch is
`upms-increment-16c-merged` and the base commit is
`a5f572a20995558915b3af80ce6941761a7eacd3`. This manifest binds the
working copy over that base. The frozen B-0d r4 bindings match.
The source control and quota geometry required for installed capacity
remain open. SC-R4-1 and SC-R5-INIT await the owner. Installed READER
remains held.

Run the suite with the arguments documented in the implementation report.
The runner calls `nice -n 19 python -m tests` and holds a short alias to the
requested scratch root. The B-3 package is
`R/.dev/fixtures/b3-pg-16.15/install`. Its relocation tool is
`R/.dev/fixtures/b3-pg-16.15/tool/bin/patchelf`. The schema-44 tests use
the PostgreSQL tools under `R/.dev/env/bin`. Raw run evidence lives in
`R/.dev/logs/s16cb3i/`. Authority files and test evidence have separate
bindings below.

## Candidate files relative to W

| File | SHA-256 |
|---|---|
| `src/upms/archive.py` | `621cf7b6ee88369bc76abca05065b31c825a46d5ab8a2a829dd33776a26d34cb` |
| `src/upms/backup.py` | `732b72bd27c83e324a8eaef3d5c3319e7dfdb077ff2630d3e0db3621b4e95831` |
| `src/upms/gateb_b3_capacity.py` | `fcfdc995b5e94f5676e3e9719a10436e1fd7135894d047bfc928fccbdcf20e69` |
| `src/upms/gateb_b3_glue.py` | `dd3a417aa000cfb27f5bfa829954e550cbfcbc05d0d80f88ce71c9e59f29a705` |
| `src/upms/gateb_b3_helper.py` | `c1715130f28ae5ea2294fad9de3c862625d4ae7106a7b31c79da9a4b01f0462c` |
| `src/upms/gateb_b3_workload.py` | `7f095f859efc47383966931fefe41f2ad7dc7e2643882950d6264e781b0ac2c5` |
| `src/upms/gateb_recovery.py` | `88b2b615aa64799496978106149d8f58ab77cab610a7d626761eb866e888d62d` |
| `src/upms/upgrade_capture.py` | `b585bab904840fd2dd9b1f959118a9da13b82eb73436efa3f3356a08cf8e60b7` |
| `src/upms/upgrade_source.py` | `d7292a8082f6aa96d6a0424c4fa923ae5274096336230c3534894a82207ea80d` |
| `tests/__main__.py` | `42bff0646d97e7e35173e302482d21509913f85947c9328d14748218791b366c` |
| `tests/fixture_host.py` | `99466d5a7dcae6215ee2e11f739483c002959e7d361845876f1f82ebf5735565` |
| `tests/test_gateb_b3_capacity.py` | `d6f1c5b7d8dda5ad478f30e6e3505460e05fc1b23c39d8a6684dc98ae7336b5c` |
| `tests/test_gateb_b3_glue.py` | `9c304562514266204fffb706b9ebfe52be052b590f6cb586c8ff2ab02f2bd5f3` |
| `workplans/README.md` | `035833a294b92b2460001d7f3e7e9444ecaaa7f720ff0776cdf69f933dd0b748` |
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r6_2026-12-20.md` | `d5b1921fb0b7c82ca0ac90e5cda2cc2cf8912005a8bf21ece698f04947f7cca8` |
| `workplans/active/UPMS_Gate_B_R13_Socket_Sidecar_Amendment_Draft_r3_2026-12-20.md` | `1bbe4b0a8dea7ce56534d85f99971e1ec58bf95624ee19b3c9da691456cb1744` |

## Authority and predecessor inputs relative to W

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r4_2026-12-19.md` | `0fa52c46f464251e0fb14526b512566bc842236a87124e3531d53dab45beca27` |
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r5_2026-12-20.md` | `c732490bb304e89267c37d304b4387716568f136e124dcb283c6d42b1f1a7b1b` |
| `workplans/active/UPMS_Gate_B_B3_Glue_R5_and_R13_Sidecar_R2_Claude_Review_2026-12-20.md` | `37a8b95d3067b565c8c225933862d6746973427afc194bf570ed7c7e94e5205f` |
| `workplans/active/UPMS_Gate_B_R13_Socket_Sidecar_Amendment_Draft_r2_2026-12-20.md` | `9a50b2591169222221a2f34368e5936a64bb78f141bf662013d08c73dcb591ec` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Socket_Path_Exception_2026-12-19.md` | `caa78e30e7b500fa9e74efa9e44c7c958e49bc3ae4cdbb0f64ac063d350a610d` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md` | `cb24d4f9360701151409d53a5530a97a5e45c9dbf2091485d1552255efba7fdc` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_B0d_R4_2026-12-20.md` | `a9f8e8b035d15e06505853bcac81209bb7998fdbc6a8461ad3f9436ccb78e669` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_B0d_and_Successor_C2_2026-12-19.md` | `c95aec3a870207fd03d93241c1b7e3d2316c8cc91c703ae52726c94b0e302e8b` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |

## Capacity and PostgreSQL inputs relative to R

| File | SHA-256 |
|---|---|
| `.dev/fixtures/b3-pg-16.15/postgresql-16.15.tar.bz2` | `c1575341fa7bd40f5274ea465b34390f4dc64cdd0770af327005caaeb9f6b7ed` |
| `.dev/wip/i16c/capacity/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r5_2026-12-20.md` | `101f33233efd4b0f6480525c6978d0c7c4f7dd85c9ccaeeeebf16fa4148bdd05` |
| `.dev/wip/i16c/capacity/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_R5_Claude_Delta_Check_2026-12-20.md` | `90ae3a473ebd7a21aaf7c9942bbd499eb53ced39f6c5361ede48fcf8545fc214` |
| `.dev/wip/i16c/capacity/s16ccap5-author-findings.md` | `ba9afeea4b4272689eea7e0142472d847014c916ff64770e8434c36cd859c4be` |

## Fixture executables and runners relative to R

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
| `.dev/fixtures/b3-pg-16.15/tool/bin/patchelf` | `bc38d10bf747fb2e14c48e1d28e789035cd5b44f4eb04706b8c2078e54522c6d` |
| `.dev/logs/s16cb3i/campaign.py` | `e28cc23ae0ade4a8409bd9a972d774ea31471ed38d541c9ac4774f237361f37f` |
| `.dev/logs/s16cb3i/run-suite.py` | `7792702c7524b7271fa1e76546b69661060f1fcac8a9e512ef84efefb7eef11f` |

## Implementation report relative to W

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r6_2026-12-20.md` | `788d09097b75c5d072cf817ab8bea3629c0264f762a9afe13d0a52d2a5175b12` |

## Completed evidence relative to R

| File | SHA-256 |
|---|---|
| `.dev/logs/s16cb3i/affected-final.log` | `14be32d622f0fbf9171ebefb06eb32ac435767fbb2db0bb02017edad0c2c29b3` |
| `.dev/logs/s16cb3i/cleanup-rerun/summary.tsv` | `c4de468ac8cf67ae1ef39058a0b0449b136bdae5df3025c88a8114cfe4a6ca24` |
| `.dev/logs/s16cb3i/entry-recovery-final.log` | `ce90246d928b266d2c7771f91357c6c4980675084a58efbf40e0fb6e56c5f5f8` |
| `.dev/logs/s16cb3i/final-mutants/summary.tsv` | `7bc475cfb621efebaed261d25b18055bcc877ad8697403cbd626685c528ed2f6` |
| `.dev/logs/s16cb3i/literal-rerun/summary.tsv` | `7c6f337828360d52e6d497be36c94f59947619cd7f511ec1abb91a164079bfef` |
| `.dev/logs/s16cb3i/mutation-evidence.sha256` | `3d8f076c1581035c57f077fb9a85224f216b45c72776d3d8d8d3e969b6a3d420` |
| `.dev/logs/s16cb3i/postgres-final.log` | `fb880455029f193870ab7b62a2e8016ba9b7fe03b7c6e4c4cd03945df7d15e74` |
| `.dev/runs/s16cb3i/findings.md` | `788d09097b75c5d072cf817ab8bea3629c0264f762a9afe13d0a52d2a5175b12` |
