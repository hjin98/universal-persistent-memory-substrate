# UPMS Gate B ratified package implementation report A r2

20 December 2026 · SSDP 7.2.1 · Codex · D4 fixture repair for round A

The subject is the fixture repair against `0faf18c2a9e9791db9b8e673a011dd0e88e394e5`. During verification the integrating session advanced HEAD to `dbc07df14f7ee502496bebd72cf25222274b09fd` by adding only its review record. All 484 indexed fixture and source files still matched the replay snapshot. The [20 December owner ratification](UPMS_Owner_Ratification_Gate_B_Package_2026-12-20.md) binds the governing package and has SHA-256 `5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51`. The [round A r1 report](UPMS_Gate_B_Ratified_Package_Implementation_Report_A_2026-12-20.md), SHA-256 `339342c964376a0be15f7ee133966b42aa8edc337b57f65f16eb2034f7912c07`, records the other round A changes and their proposed bindings.

## Regression and authority

The integrating session's completed 18-module run on `0faf18c` found 5 failures and 13 errors in 663 tests, with 4 skips. Every failure and error was in `tests.test_gateb_upgrade`. That result establishes the regression that the interrupted r1 supplemental run observed but did not resolve. See `R/.dev/logs/impA-snap-suite.log` and `R/.dev/runs/s16cimpA2/failures.txt`.

Round A required a mounted-geometry binding on each allocation. The older `UpgradeEntry` fixture constructed chains without it, so PREPARE held before reaching later checks. The same fixture had no simulated project-inherit result for the new capacity descriptors. Its fault hooks still addressed the custody subdirectory and expected `require_capacity` to receive a descriptor. The encoded-peak tests also passed raw descriptors to the new sample-based helper. The one-fragment boundary case had neither mount-root paths nor bound chains. These setup and interface mismatches explain the early hold, the unreached `ledger-after-rename` cut, the blocked PREPARE prerequisite for capture retry and abandon, and the reserve errors.

[B-0d r8 §§3 and 5](UPMS_Gate_B_B0d_D4_Amendment_Draft_r8_2026-12-20.md) and the [capacity r6 §4 line 228 erratum](findings-r8.md#capacity-r6-errata) require an ioctl-capable allocation mount-root descriptor, a clear `FS_XFLAG_PROJINHERIT` on that descriptor and equality with the bound `f_blocks`, `f_files` and `f_frsize`. B-0d r8 also requires clear inheritance on the independent ledger parent before reading its capacity. These clauses change the capacity sample site and prerequisites. Stage M r4 F-15 through F-17 still govern the encoded-ledger reserve and the path-loss witness. The stopped-source identifier recheck retains its position and refusal. See the [Stage M r4 review](UPMS_Gate_B_M_R4_Claude_Check_and_Exit_2026-12-18.md).

The repair is confined to `tests/test_gateb_upgrade.py`. It supplies fixture geometry at the observed generation boundary, simulates a clear inherit flag for the fixture roots and ledger parent, and supplies independent physical counters. The product still checks geometry, root identity and inheritance. Missing geometry still yields `prepare_capacity_unproved`. A lost live pin or external ledger parent after capacity sampling still yields `target_allocation_unproved`. An identifier change after planning still yields `stopped_source_unproved`. The external ledger charge remains `ceil(F/u) + ceil(P/u) − ceil(V0/u) + 1` fragments and one inode. `F` is the final replacement size, `P` is the predecessor at the INVENTORY append, and `V0` is the sampled visible size.

## Test change map

| Edited test or shared fixture | Reason |
|---|---|
| `UpgradeEntry.setUp` and `fixture_project_flags` | Supply mounted geometry, clear inheritance, and counters at the fixture boundaries. This also enables the unchanged attestation, identifier, kill, retry and E25 abandon tests to reach their existing assertions. |
| `test_E23_capacity_held_before_any_effect_at_plan_and_apply` | Associate the real demand check with its physical sample and inject counter faults at the sampled paths. The instance expectation moves from custody to the mount root as required by B-0d r8 §5. Keep the demand and no-effect assertions. |
| `test_E23_late_capacity_loss_after_ledger_confirmation_precedes_publish` | Report zero available fragments on the ledger parent's actual counter read after ledger confirmation. Keep the capacity refusal, confirmation, writer-cut and store assertions. |
| `test_E23_capacity_path_loss_refuses_as_target_allocation_unproved` | Move the live pin or external parent immediately after the final physical sample on the ledger parent. Keep both refusal and no-effect assertions. |
| `test_E23_ledger_reserve_covers_every_encoded_append_peak` | Feed a physical `Availability` sample to the demand helper. Keep the independent checks for each allocation and encoded append at 512 and 4096 bytes per fragment. |
| `test_E23_ledger_capacity_refuses_one_fragment_below_encoded_peak` | Give the real guard four held allocation roots with matching geometry and an independent ledger parent. Keep refusals at four and five available fragments and the exact fit at six. |
| `test_W14c_ledger_reserve_includes_encoded_persistent_intent_renewal` | Feed the sample-based helper and keep the independent encoded-peak and renewal assertions. |

The SHA-256 of `tests/test_gateb_upgrade.py` changes from `4cc8e45fa00f8acec5007ade7be6c60e2ea170e50a64bf9dec1bab4ca1613f5f` to `773e7d5d9eb6acbe9837e054a0f42b9be74ea3f1db4c69c7f768c36a7c5413ac`. The `src` and `ops-draft` bindings inherit the round A r1 table. This repair detected no reason to raise a new Serious Challenge or change the refusal order.

## Mutation replay

All **31 of 31** original single edits failed their named witness. Each run used a fresh copy of the final source, executed one test with `nice -n 19 python -m tests`, and reported zero real-host probes. The replay used the same edit catalogue as r1 byte for byte. The scratch runner binds its source to this worktree. See `R/.dev/logs/s16cimpA2/final-mutants/` for the runner, per-edit logs and the following bindings.

| Evidence file | SHA-256 |
|---|---|
| `edits.json` | `10d7740d53e9b8e94a589933dc13eeb1b69c63e3246e8a84a285147731fe09cd` |
| `snapshot.sha256` | `182bb68304229757cdb42a2bf2e8bafb51f05bcb6f53c1d3db61c159c6a2e818` |
| `results.tsv` | `34d40b8c503ea26844cba5da6fc7c2695e9a88bfa39f40e945e7d73ec16d0ab5` |

The [cross-family review of `0faf18c`](UPMS_Gate_B_Ratified_Package_Round_A_Claude_Review_2026-12-20.md), SHA-256 `37a8be4c8a886ffee57825bdcab1b72fc9d7dc8a6f3b03623a1a0bfcfe6fc914`, records F-RA-01 and the separately reported Low items. To test F-RA-04 on the repaired fixture, I also replayed Claude's R07 edit, which drops the predecessor argument on the real ledger-parent call. The repaired one-fragment boundary test killed it. R07 admitted both four and five available fragments and reported a demand of four where the encoded route requires six. The log SHA-256 is `7f085253d66ec87c254069f38953ce96860865c86c3a13be86f2520a69a463b0`. Evidence is in `R/.dev/logs/s16cimpA2/review-r07/`.

## Verification scope

The runs use SSDP's requested `nice -n 19 python -m tests` invocation, a disposable schema-44 PostgreSQL 16.15 fixture, and the relocatable PostgreSQL 16.15 build with `patchelf` enabled. The owner tests exercise only the canned dispatch and `--stub` fixtures against disposable roots and command shims. The real-host sentinel is checked on completed runs. Material coverage includes prepared-state attestation, path loss, stopped-source continuity, ledger peak and renewal arithmetic, pre-write refusals and crash/replay. Installed geometry production, real ext4 allocation and project quotas, installed initializer and READER, and live fault and reboot qualification are outside the fixture evidence envelope.

The initial descriptor-alias launcher caused synthetic manifest-ownership and socket-length setup errors. The canonical controls completed all 52 upgrade tests and all 56 host-reader tests without failures, errors or skips. The final launcher uses a short canonical disposable PostgreSQL root. The corresponding results and launcher diagnostics are recorded in `R/.dev/runs/s16cimpA2/findings.md`.

The combined run completed **313 tests in 3314.258 seconds**, all passing, with zero skips and zero real-host probes. The relocatable PostgreSQL workload cases and the full owner stub module ran. The two legacy archive checks also completed with two passes, zero skips and zero real-host probes. The disposable PostgreSQL roots were removed after testing.

| Module or check | Passed |
|---|---:|
| `tests.test_gateb_upgrade` | 52 |
| `tests.test_gateb_b3_glue` | 97 |
| `tests.test_gateb_b3_capacity` | 4 |
| `tests.test_gateb_host` | 56 |
| `tests.test_gateb_integration` | 32 |
| `tests.test_gateb_owner` | 72 |
| Legacy archive validation and expansion checks, separate run | 2 |

Under `R/.dev/logs/s16cimpA2/`, `final-suite.log` has SHA-256 `4bfdec8512bf4db5b945dbb0b55eafde5ad81ed66381707744f0ccf4ba46f076` and `final-legacy.log` has SHA-256 `e3bd42511b2c94c9e649f75e16933dae80efc4eec07d0a5fefcb2c5f4c7898e4`.

For F-RA-03, the B-0d r8 and erratum 228 implementation in A covers the physical reading and PREPARE's own file demand. Round B owns the geometry producer, admission readback of active quota features and exclusive preallocation, the separate project-headroom proof, and the physical inequality that includes co-resident demand, exchange-tree hard limits and untouched reserves. For F-RA-05, the instance root is held during each sample and checked against the readiness device and mount ID. Readiness proves that mount ID's root and target. The product retains the per-sample descriptor design. F-RA-02 and F-RA-06 remain review items. The review's broader 18-module run remains pending for the owner binding decision.
