# UPMS Gate B · Installed data-directory layout L2 R1

22 December 2026 · SSDP 7.2.1 · D4 fixture evidence · Input export `7a60231`

## Findings and repairs

- **F-R2L2-02 confirmed.** Three new tests distinguish the three edits in the review's socket checks. The enrolled cases exercise reconcile and startup and require refusal before either lock acquisition, with the endpoint directory and records preserved. The unenrolled case starts through the existing route and creates both lock files. Layout r5 §4.6 governs the enrolled guard. Disposition r7 E-1 preserves the unenrolled instance-slot case.
- **F-R2L2-04 confirmed.** One helper in `gateb_entry.py` owns the slot and device checks. The file is seven lines shorter. Classification still runs first. The full endpoint check still uses bound devices when available and probes paths even if the device set is empty. The socket check skips its descriptor probe when that set is empty. The helper test distinguishes those two cases. This introduces no user-facing option.
- **F-R2L2-03 confirmed.** Two orders were missing from the L2 report. On an enrolled host, `enroll` and `--reconcile-gate-b` for an unmanaged instance give `no_owner_authorization` with an external socket parent. A misplaced parent gives `target_allocation_unproved` first. A separate fixture probe passed both placements for both commands (1 test, 0 skips). In the owner tool, when the absent-scratch preflight is reached, a bad scratch slot refuses before backing allocation, preallocation, the instance-slot check and the instance-key checks. I confirmed that order in `open_all` and `begin_boot`. The existing `test_R13_slot_refusals_can_be_repaired_and_retried` witnesses refusal before backing and instance effects in setup and reboot open.

No Serious Challenge arose in this scope. The input already has an A2 R1 pre-latch refusal for the unrecorded backing in F-R2L2-01. Its existing fixture test passed in the A2 module run. That repair stays in its separate review. The existing CH-1 reference-chunker and T159 page-availability tests had their expected failures. The open T159 question remains SC-16C8C-01. The installed holds carry.

## Single-edit checks

Each row ran one test on the final code and the same test with a private edit. Each control passed and each edit gave one assertion failure. These eight corrected runs had zero skips and zero real-host probes.

| Edit | Test | What failed |
|---|---|---|
| P1, compare only the instance device in the socket check | `test_layout_scratch_device_alias_refuses_before_either_endpoint_lock` | With a verify-device alias, reconcile returned `projected` where the test requires refusal. |
| P3, measure the socket leaf | `test_layout_socket_link_out_of_device_alias_refuses_before_either_endpoint_lock` | With the leaf pointing outside, startup and reconcile attempted four lock acquisitions in all. |
| P4, apply the enrolled check on the unenrolled host | `test_layout_unenrolled_daemon_keeps_instance_slot_endpoint` | Startup returned `target_allocation_unproved` before the legacy service path. |
| Helper only, skip descriptor probes on an empty device set | `test_layout_full_endpoint_check_still_probes_paths_without_devices` | Full endpoint admission stopped surfacing the injected observation error. |

I chose `verify` as the scratch witness, an outward link on the existing instance-alias pattern, a lifecycle-present unenrolled start, and the empty-device probe as the helper check. The six code versions I ran were the input for the credentials comparison, one consolidated implementation, and four independent single-edit variants of it. The controls and initial five-test smoke run reused the delivered code. I selected the implementation for equivalent path checks, fewer lines and passing controls, and the edits for their distinct failure modes. The delivered code and tests stayed at the first candidate after results came in.

The initial runner retained the private mount capabilities in its test process. A mode-000 fixture file was readable there. One credentials test produced 10 assertion failures. I dropped the capabilities before starting Python and confirmed that a mode-000 file was unreadable. The corrected credentials module passed 9 tests, and the failing case passed with the input `gateb_entry.py` restored in a private copy. Both had zero skips. The initial 20 module runs covered 672 tests with zero skips. I excluded those runs from the final counts and repeated them, along with the four control/edit pairs. A typo in the scratch edit generator stopped that rerun before execution. I fixed the generator and used the same four edits.

## Evidence limits

I produced fixture results for owner review and read the Claude review. The material findings are above. No agents were launched. I examined the ratified layout and unenrolled path rules, fixture routing and refusal orders, owner pins, and the module results below. Device aliases and recovery cuts are fixture evidence. I did not examine an installed run, production data, or real storage behavior under LUKS, quotas or a host crash. The PostgreSQL runs used synthetic data. No scientific result was produced.

## Complete module runs

I searched Python imports, fixture imports and entry callers and included the previous L2 regression modules. I put the environment's bin first in `PATH`, set `UPMS_PG_BIN` to it, and used `PYTHONPATH=src:.` and both supplied model paths. A private mount namespace gave the fixture directories a short scratch path. The runner dropped the mount capabilities before Python. Unix sockets worked. Each run used `nice -n 19 python -m tests -v` with one test runner at a time. Cleanup included bytecode caches that isolated fixture children wrote under `src`.

**81 complete modules, 2383 tests run, 8 skipped, 2 expected failures and 0 modules with unexpected failures.** 81 module runs reported zero real-host probes. Counts are run / skipped / expected failures. Module names omit `tests.test_`.

| Module | Counts | Module | Counts | Module | Counts |
|---|---:|---|---:|---|---:|
| `archive_ops` | 32 / 0 / 0 | `gateb_upgrade` | 55 / 0 / 0 | `increment16c8d` | 7 / 0 / 0 |
| `authz` | 8 / 0 / 0 | `increment10b` | 18 / 0 / 0 | `increment16c8d_db` | 10 / 0 / 0 |
| `backup` | 114 / 0 / 0 | `increment10b_db` | 37 / 0 / 0 | `increment16c8e_db` | 13 / 0 / 0 |
| `bcp47` | 3 / 0 / 0 | `increment11a` | 12 / 0 / 0 | `increment16c8f_db` | 17 / 1 / 0 |
| `capture` | 24 / 0 / 0 | `increment11a_db` | 90 / 0 / 0 | `increment16c_db` | 24 / 0 / 0 |
| `committer` | 23 / 0 / 0 | `increment11b_db` | 57 / 0 / 0 | `index` | 42 / 0 / 0 |
| `coordination` | 20 / 0 / 0 | `increment11c_db` | 40 / 0 / 0 | `index_e2` | 23 / 0 / 0 |
| `credentials` | 9 / 0 / 0 | `increment11e_db` | 17 / 0 / 0 | `keys` | 24 / 0 / 0 |
| `daemon` | 34 / 0 / 0 | `increment11e_repair2_db` | 11 / 0 / 0 | `lifecycle` | 24 / 0 / 0 |
| `deletion` | 38 / 0 / 0 | `increment11e_repair3_db` | 4 / 0 / 0 | `logged` | 21 / 0 / 0 |
| `fixture_host` | 3 / 0 / 0 | `increment11e_repair_db` | 19 / 0 / 0 | `migrate` | 17 / 0 / 0 |
| `gateb_adapter` | 44 / 0 / 0 | `increment16b` | 38 / 1 / 0 | `migration_contract` | 44 / 0 / 0 |
| `gateb_b3_capacity` | 4 / 0 / 0 | `increment16b_db` | 24 / 0 / 0 | `outbox` | 3 / 0 / 0 |
| `gateb_b3_glue` | 109 / 6 / 0 | `increment16c5_db` | 21 / 0 / 0 | `overview` | 48 / 0 / 0 |
| `gateb_classifiers` | 6 / 0 / 0 | `increment16c5_round1` | 12 / 0 / 0 | `release` | 13 / 0 / 0 |
| `gateb_enablement` | 14 / 0 / 0 | `increment16c5_round2` | 8 / 0 / 0 | `replica` | 62 / 0 / 0 |
| `gateb_integration` | 49 / 0 / 0 | `increment16c6a_db` | 69 / 0 / 0 | `restore` | 41 / 0 / 0 |
| `gateb_l0_kit` | 11 / 0 / 0 | `increment16c6b_db` | 18 / 0 / 0 | `restore_assembly` | 44 / 0 / 0 |
| `gateb_layout` | 7 / 0 / 0 | `increment16c6c` | 10 / 0 / 0 | `serving_exclusion_db` | 16 / 0 / 0 |
| `gateb_ledger` | 19 / 0 / 0 | `increment16c6c_db` | 83 / 0 / 0 | `session_capture` | 39 / 0 / 0 |
| `gateb_lock` | 8 / 0 / 0 | `increment16c7` | 5 / 0 / 0 | `sessions` | 4 / 0 / 0 |
| `gateb_nonce` | 24 / 0 / 0 | `increment16c7_db` | 13 / 0 / 0 | `skeleton` | 37 / 0 / 0 |
| `gateb_owner` | 110 / 0 / 0 | `increment16c8a` | 10 / 0 / 0 | `structure` | 9 / 0 / 0 |
| `gateb_recovery` | 27 / 0 / 0 | `increment16c8a_db` | 32 / 0 / 0 | `study_plant` | 29 / 0 / 0 |
| `gateb_routing` | 69 / 0 / 0 | `increment16c8b` | 5 / 0 / 1 | `upgrade_image` | 45 / 0 / 0 |
| `gateb_scope_a2` | 30 / 0 / 0 | `increment16c8b_db` | 88 / 0 / 0 | `upgrade_matrix_db` | 5 / 0 / 0 |
| `gateb_storage` | 48 / 0 / 0 | `increment16c8c_db` | 22 / 0 / 1 | `upgrade_source` | 17 / 0 / 0 |

Skip reasons

- Requires the optional relocatable E24 build and patchelf (6)
- X31(d) second kernel UID cannot run in this host namespace (1)
- compat syscall cannot reach the guard on this host (1)

## SHA-256

Shell, embedded Python and changed-file syntax checks passed. All 14 owner-tool pins match. The changed files have no pins in the owner tool.

| File | Input | Final |
|---|---|---|
| `src/upms/gateb_entry.py` | `309e4e91fb3dfd444a53883378bf9986b334975dc4b9dc4653084f50cb3ae49c` | `9f094c3e409fc45f8016fbed267f84d2feb13617aaffbed0ade6ce2d676cae07` |
| `tests/test_gateb_integration.py` | `49322ab544d17be6cf3be374063e0ae609c1f1d0acf97f575f5c05aac9fd13fd` | `67741eb2669e2ffdff124015530728c165281ec70d7d1a053036b67b62ceb87c` |
| `tests/test_gateb_routing.py` | `720188812d5c4401e2c7425c9bacaba6237e081c0d03b7cc4eb766f38800f8b1` | `75bc53b667cb4b339ceed89e26be1c29e1efe0a99a8730e02970bcdb025561d6` |
