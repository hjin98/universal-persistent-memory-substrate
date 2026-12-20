# UPMS Gate B ratified package implementation report · B1 r4

**20 December 2026 · SSDP 7.2.1 · GPT-6.2 Sol (Codex) · D4 fixture candidate.** The working-tree patch is based on B1 r3 at `502000907f884df919681f58f3dba400ae973f6d`. The Gate B package ratification and the Round A fixture binding govern the existing scope. SC-B1-1 stays with the R13 and B-3 Rule 4 owners. Installed setup and open stay held pending owner qualification, including verification that the configured PGDATA alias is outside the live project quota scope. [B1 r3 report](UPMS_Gate_B_Ratified_Package_Implementation_Report_B1_r3_2026-12-20.md) · [Gate B owner ratification](UPMS_Owner_Ratification_Gate_B_Package_2026-12-20.md) · [Round A owner binding](UPMS_Owner_Binding_Gate_B_Round_A_2026-12-20.md)

## Finding and fixture changes

The integrating suite on B1 r2 at `66012cd9c1202e81d5680aad484c6882dbd10f32` ran 776 tests with three failures and four skips. All three failures occurred at `open` in `tests.test_gateb_enablement`, with `upms-luks: [Errno 9] Bad file descriptor`. The quota double's F-RB1-06 change exposed the unsupported `O_PATH` ioctl on the shared fixture's `live/pg -> .` link. B1 r3 changed that branch to hold with `held: symlink in project quota scope`. Its layout repair covered the isolated boot fixtures, and the r3 module runs omitted enablement.

`EnrolledHost.build_host()` now defaults to `mnt/pg` at the fixture mount tree's parent, outside the live scope and pointing to the same owner-pinned live directory. The configured parent contains the protected operation paths that share its serving endpoint. `Enablement.host()` forwards an explicit in-scope option for the new negative. The existing assertion expressions in both test files match r3.

| Test | Fixture change and oracle |
|---|---|
| `Enablement.test_G02_fresh_installed_owner_and_supervisor_refusals` | Inherits the corrected default so installed-entry `open` can preserve ready state and ordinary admission after the protected-operation refusals. |
| `Enablement.test_G04_supplied_same_boot_abandoned_open_accounting` | Inherits the corrected default so installed-entry `open` can record the abandoned generation, publish its successor and reach the readiness oracle. |
| `Enablement.test_W01_installed_owner_bytes_model_and_lock_binding` | Inherits the corrected default so the successful installed-entry baseline reaches the model and lock pin negatives and the owner-account check. |
| `Enablement.test_G02_open_holds_for_pgdata_alias_inside_live_quota_scope` | New negative. Uses the former `live/pg -> .` layout and requires installed-entry `open` in stub mode to exit 1 with `held: symlink in project quota scope`. |
| `EnrolledHost.test_W14_W16_W17_W18_nonce_effects_and_inventory_under_one_reacquired_pin` and `EnrolledHost.test_W14c_W16_W17e_reacquisition_discards_visible_nonce_receipt` | Remove the duplicate in-scope alias from the shared `check_recreated_live()` helper. The external alias still resolves to the replacement at the same path, preserving the inode and directory-continuity checks. |
| `BootReadinessHost.test_W04j_enrolled_boot_readiness_marker_cuts` and `DispositionHost.test_SC1_boot3_projects_exact_disposition_then_owner_publishes_readiness` | Use the new default, preserving the external alias placement and the pinned live target from their explicit r3 setup. |
| `EnrolledHost.test_G01_closed_switch_refuses_enrolled_entry_matrix` and `EnrolledHost.test_W12_enrolled_entry_refusals_precede_effects` | Keep the synthetic committer and writer pointed at the protected live path. Their path-only guards previously got that same path through `cfg.data_dir`. The external alias's parent now encloses the live path so those calls retain the serving endpoint's acquisition. |

The remaining enablement cases that use `Enablement.host()`, the shared integration setup and `ReaderStorage` inherit the corrected layout. A search across `tests/` for symlink constructors, PGDATA aliases and callers of the shared fixture found no other faulty constructor. The integration tests that deliberately retarget PGDATA now retarget the external alias. Storage's quota and descriptor negatives, routing's alias-admission negative and the migration alias-change fixture retain their own oracles.

## Regression results

The modules run under the fixture host binding with PostgreSQL 16.15 from `R/.dev/env/bin`, selected with `UPMS_PG_BIN`, and `nice -n 19 python -m tests -v`.

| Module | Tests | Result | Seconds |
|---|---:|---|---:|
| `tests.test_gateb_enablement` | 13 | OK, exit 0 | 214.496 |
| `tests.test_gateb_owner` | 72 | OK, exit 0 | 1121.207 |
| `tests.test_gateb_storage` | 48 | OK, exit 0 | 65.632 |
| `tests.test_gateb_integration` | 33 | OK, exit 0 | 2293.762 |

All four requested modules completed 166 tests in total, with zero skips and zero real-host probes. The final enablement transcript includes the three original r2 failures and the new symlink-hold witness, each passing. The final integration transcript includes both refusal matrices and both recreated-live continuity tests, each passing.

The first r4 revision passed enablement (13 tests in 221.340 seconds) and storage (48 tests in 75.789 seconds). Its integration run completed 33 tests in 2301.025 seconds with 12 failures and 2 errors, all in the two refusal matrices and their subtests. A focused G01 replay ran one test in 63.245 seconds with six failures and one error. The path-only targets in E21a, E21b, E22a–c and E33 had moved outside the allocation. First-effect probes caught the unexpected dispatches that reached them. E22b stopped on the committer double's absent `internal` method.

The second revision restored both protected operands and passed the closed-switch matrix. Its integration run completed 33 tests in 2247.377 seconds with six failing open-switch subtests reporting `recovery_copy_namespace_exclusion_unproved`. A focused W12 replay reproduced those six failures in 89.199 seconds. The third revision moves the external alias to the mount tree's parent to preserve endpoint binding. Its focused replay passed both matrices in 154.801 seconds. The owner module ran once because its source and imported fixtures were the same across all three revisions. Traceback source snippets in the earlier full logs can show later worktree lines because those processes overlapped edits. The test IDs and assertion messages refer to the revision each process imported at startup.

## Null envelope and variants

This work ran and reviewed local fixture results, reviewed the historical r2 suite result, and prepared author-side D4 fixture evidence. The envelope is limited to the local fixture owner and supervisor entries, the included lifecycle and storage oracles, and the project-quota double. It excludes real-host owner operations, installed layout qualification, kernel-backed ext4 project quotas and LUKS, the full r4 repository suite, and owner acceptance.

Three r4 fixture source revisions were executed in sequence. The first defaults to an alias in a sibling directory, adds the negative and removes the recreated-live alias. The second restores the exact protected operands after the first integration result. The third preserves endpoint binding after the second integration result. Selection requires the original protected-entry refusal oracles for both switch states and the new held diagnostic. Across those revisions, three alias locations were exercised. The first two used the external sibling directory, the third used the external mount-tree parent, and the original in-scope dot alias served as the negative. The r2 integration result is a reviewed historical observation. The r3 checkout supplies the source baseline.

## SHA-256 bindings

| Path | Committed r3 | Proposed r4 |
|---|---|---|
| `tests/test_gateb_enablement.py` | `b948b72a0a99d244e7cb7ce64ca045886de59aa27987b062ebeb1af5b19a48` | `9186fef114036ef1a956f0db3d4947c790489c15daa8718b66c5df7458299695` |
| `tests/test_gateb_integration.py` | `b3cdbf84efd00237e72dfc68832f74631a54eee46feee9f9287df64cd90fe3d3` | `c6171dfadf3f38011fbf9aa1282873c42a94bcaff864abe729307d77f0f5f640` |
| `workplans/README.md` | `238383ccfe4bdc0f6555bc91eba452aa09b1d8528c2c12a0934cca0f6075534f` | `13e9373349b1da1f5789be63e8dd3148bc0439785169a848cbc3cd21f9b80803` |

The first and second r4 revisions of the integration file hash to `0c8cc3d275ceb206255201d80180f83986dc31443a16338df2e7423305aa74ee` and `5f91858880541a4d59381bbbcd181bbdc1fdf266f9baf0fbb161cf5268d04bca`, respectively. The committed r3 report hashes to `d3585d7846f384593e3d8b0500e9b20c976f5a040325366217c54f68a54ac375`. The owner entry and quota program retain their r3 hashes `6a0fe10799b6c65922fb72685ff4f3705db7e407a6c6f717f3ffa2b8eec30c7e` and `2b0080ddf42f227b82582ef0bcfccbd2960d9829ceb55b2e644becbffbc7158f`, respectively. Run artifacts go under `R/.dev/logs/s16cimpB1r4/` and `R/.dev/runs/s16cimpB1r4/findings.md`.
