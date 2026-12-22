# UPMS Gate B R13 r12 · A2 R1 implementation

22 December 2026 · SSDP 7.2.1 · D4 fixture candidate on export `a8d00bd`

The owner record `6bfa80dd8a43203e5cdfb2b788934d9cc1494acc495bb63a4783ab05f28881d6` binds r12 `0358bb4cf0e8f7ee0880969bf8159aa5c19bde0f5cab887c926f7193dd2e9733`. Its carried r2 text hashes to `4b239f12845b2647c6d51ac625e930dc3b78570c8cdeae185929e06c6f968ecc`. This report answers the [A2 review](UPMS_Gate_B_R13_r12_Round_A2_Claude_Review_2026-12-22.md) and the backing cut in the [A1 R2 and Layout L2 report](UPMS_Gate_B_A1_R2_and_Layout_L2_Implementation_Report_2026-12-22.md).

| Item | Decision and witness |
|---|---|
| F-A2-01 | Accepted. `test_each_scope_is_checked_at_both_replay_edges` puts an entry in each of the seven scopes at S6 and S7, with positive setup controls and an absent marker after refusal. `test_each_scope_is_checked_during_adoption_teardown_and_status` changes one scope's inode charge for adoption and the teardown checker, then its project view for `status`. |
| F-A2-02 | Accepted as a test gap. The table below covers all 18 review edits. The content-check row concerns the observed directory's mode. The same-device test inside that check duplicates `instance_layout.lookup` on the same stat result. |
| F-A2-03 | Accepted. Replay and adoption share a descriptor-relative root inventory and an empty, same-mount, no-follow `lost+found` check. Replay excludes both nonce names. Adoption requires a regular, single-link final file of exactly 32 bytes and a regular, single-link temporary of at most 32 bytes. A cut can leave the temporary incomplete. `test_adoption_checks_mount_root_nonce_and_lost_found` exercises both forms, the allowed partial temporary, wrong names and directory, symlink, link-count, mount and length cases. |
| F-A2-04 | Accepted. Removed the truncated comment and unlocked host manifest reader, and stopped writing the unused root-growth field. The actual readiness read still uses its held owner-file reader. Shared scratch code supplies the copy stem and owns the single exact option (a) digest check. The owner recognizes its original teardown suffixes, recovery recognizes its broader inventory suffixes, and the workload requires `.verify`. Those call-site suffix rules and the owner's pinned loader stay because their accepted inputs differ. The root-growth check stays, and physical occupancy comes from the mount-root sample. The setup checker retains its extra formatter or service-owner and mode checks on `lost+found`. Rebound the host and scratch pins. |
| F-A2-05 | Accepted. The owner maps `HostUnknown` from the installed UUID reader to `scratch_scope_unproved`. `test_malformed_installed_uuid_reply_holds_replay` feeds the actual parser a valid and malformed ioctl header while the STUB drives S6. The bad header stops before the storage record and marker. |
| F-A1R1-01 | The A2 in-process path already uses A1 R2's `fixture_tool` child wrapper. The full A2 run inherited a soft limit of zero and a hard limit of unlimited. Its O10, A1 other-roles, T3b and A3 tests exercised the wrapper. Removing the wrapper made O10 fail at a STUB command. |
| Backing cut | Accepted the D4 containment. Under O, teardown checks each fixed backing name in the held store before the checker, readiness withdrawal or teardown latch. If a name exists without a recorded identity, it refuses `held: backing identity unrecorded: NAME.img`. `test_teardown_holds_unrecorded_backing_before_any_effect` cuts each allocation immediately after file creation. It checks the surviving records, backing inode set and command effects. After the fixture stands in for the operator removing just that file, direct teardown and a separate setup retry followed by teardown both finish. Permission to remove the unrecorded file remains with the owner under 0.42 §B7.5. |

## Single-edit checks

Each edit ran alone against the named passing control on the final candidate. Pins were rebound within the mutation copy for edits to pinned files. Method names below omit `test_`.

| Control | Single edits caught |
|---|---|
| `each_scope_is_checked_at_both_replay_edges` | Replay only verify, replay only the first scope of each role, or skip S7 replay. |
| `each_scope_is_checked_during_adoption_teardown_and_status` | Adopt only verify, adopt only the first scope of each role, read only the first project view overall or in each role at status, or run the emptiness checker only for the first scope. |
| `adoption_sync_name_rule_and_directory_links` | Drop the adoption sync, top-scope name rule or directory link count. |
| `provisioning_rechecks_growth_and_scope_charge_after_sync` | Drop the mount-root growth bound or S3 comparison with the scope's S2 charge. |
| `project_view_checks_physical_inode_total_and_counter_order` | Drop the physical inode bound, the block-counter order or the inode-counter order. |
| `T4_v2_grammar_and_owner_readers` | Drop the account UID or GID comparison, UID or GID range, positive root charge, positive inode, either end of the inode-generation range, or scope mode. |
| `enrollment_checker_requires_same_held_scope_object`, `T4_prepare_requires_current_v2_on_the_actual_entry` | Drop the enrollment same-object check, or skip the host readiness scope reads. A mismatched held pin fails the former and a changed diagnostic inode generation fails the latter. |
| `scope_inventory_holds_unplaced_copies_and_checks_option_a_entries` | Admit a copy at the mount root or inside a scope, skip the option (a) directory mode or socket-sidecar check, or drop the early hold on an expected scratch copy. |
| `failed_anchor_restore_takes_stop_sample_before_success_boundary` | Drop the child exit-status check before the last WAL boundary. The later common status check still refuses, but the wrong WAL call sequence exposes the edit. |
| `adoption_checks_mount_root_nonce_and_lost_found`, `A3_each_replay_edge_refuses_before_its_effect` | Allow an extra root name, follow a `lost+found` symlink, skip its mount or emptiness check, skip nonce type, links, final length or temporary length, or allow nonce names during pre-readiness replay. |
| `option_a_inventory_requires_owner_binding_and_exact_root`, `malformed_installed_uuid_reply_holds_replay`, `O10_namespace_and_quota_sync_precede_private_rows` | Ignore the decision digest, propagate the UUID reader's exception, or omit the command child's core-limit wrapper. |
| `teardown_holds_unrecorded_backing_before_any_effect` | Skip the backing preflight, inspect only the instance backing, or follow a dangling link at the backing name. |

The equivalent edit dropped the explicit required-name subset check in the shared helper. The no-follow `lost+found` open and the fixed-name scope opens still require every entry. The control passed with the edit. The lost-directory case is refused downstream with the same hold.

## Verification

**2646 tests in 87 complete module runs.** 2634 passed, 8 skipped, 4 expected failures, 0 unexpected failures or errors. 87 module runs reported zero real-host probes. All 16 controls passed. Of 49 single edits, 48 were caught and one was equivalent. Shell syntax, embedded Python and all 14 owner pins checked out.

Module names omit `tests.test_`. Counts are run / skipped / expected failure. I searched changed files and fixtures, then followed repository imports into their consuming tests. `nice -n 19 python -m tests -v` used the supplied environment and model directories, with at most three test runners. A private mount namespace gave fixture sockets short paths.

The skips cover six optional E24 workload cases, the compat-syscall case and the second-UID case. The four expected failures cover three reference-chunker cases and the existing T159 page-availability case (SC-16C8C-01). The final A2 run passed all 30 tests.

| Module | Ran / skipped / expected failure | Module | Ran / skipped / expected failure | Module | Ran / skipped / expected failure |
|---|---:|---|---:|---|---:|
| `archive_ops` | 32 / 0 / 0 | `gateb_scope_a2` | 30 / 0 / 0 | `increment16c8d` | 7 / 0 / 0 |
| `authz` | 8 / 0 / 0 | `gateb_storage` | 48 / 0 / 0 | `increment16c8d_db` | 10 / 0 / 0 |
| `backup` | 114 / 0 / 0 | `gateb_upgrade` | 55 / 0 / 0 | `increment16c8e_db` | 13 / 0 / 0 |
| `bcp47` | 3 / 0 / 0 | `increment10b` | 18 / 0 / 0 | `increment16c8f_db` | 17 / 1 / 0 |
| `capture` | 24 / 0 / 0 | `increment10b_db` | 37 / 0 / 0 | `increment16c_db` | 24 / 0 / 0 |
| `committer` | 23 / 0 / 0 | `increment11a` | 12 / 0 / 0 | `index` | 42 / 0 / 0 |
| `coordination` | 20 / 0 / 0 | `increment11a_db` | 90 / 0 / 0 | `index_e2` | 23 / 0 / 0 |
| `credentials` | 9 / 0 / 0 | `increment11b_db` | 57 / 0 / 0 | `keys` | 24 / 0 / 0 |
| `daemon` | 34 / 0 / 0 | `increment11c_db` | 40 / 0 / 0 | `lifecycle` | 24 / 0 / 0 |
| `deletion` | 38 / 0 / 0 | `increment11e_db` | 17 / 0 / 0 | `logged` | 21 / 0 / 0 |
| `fixture_host` | 3 / 0 / 0 | `increment11e_repair2_db` | 11 / 0 / 0 | `migrate` | 17 / 0 / 0 |
| `gateb_adapter` | 44 / 0 / 0 | `increment11e_repair3_db` | 4 / 0 / 0 | `migration_contract` | 44 / 0 / 0 |
| `gateb_b0d` | 48 / 0 / 0 | `increment11e_repair_db` | 19 / 0 / 0 | `outbox` | 3 / 0 / 0 |
| `gateb_b2_classifiers` | 7 / 0 / 0 | `increment16b` | 38 / 1 / 0 | `overview` | 48 / 0 / 0 |
| `gateb_b3_capacity` | 4 / 0 / 0 | `increment16b_db` | 24 / 0 / 0 | `reference_chunker` | 8 / 0 / 2 |
| `gateb_b3_glue` | 109 / 6 / 0 | `increment16c5_db` | 21 / 0 / 0 | `release` | 13 / 0 / 0 |
| `gateb_classifiers` | 6 / 0 / 0 | `increment16c5_round1` | 12 / 0 / 0 | `replica` | 62 / 0 / 0 |
| `gateb_enablement` | 14 / 0 / 0 | `increment16c5_round2` | 8 / 0 / 0 | `restore` | 41 / 0 / 0 |
| `gateb_host` | 56 / 0 / 0 | `increment16c6a_db` | 69 / 0 / 0 | `restore_assembly` | 44 / 0 / 0 |
| `gateb_integration` | 47 / 0 / 0 | `increment16c6b_db` | 18 / 0 / 0 | `serving_exclusion_db` | 16 / 0 / 0 |
| `gateb_l0_kit` | 11 / 0 / 0 | `increment16c6c` | 10 / 0 / 0 | `session_capture` | 39 / 0 / 0 |
| `gateb_layout` | 7 / 0 / 0 | `increment16c6c_db` | 83 / 0 / 0 | `sessions` | 4 / 0 / 0 |
| `gateb_ledger` | 19 / 0 / 0 | `increment16c7` | 5 / 0 / 0 | `skeleton` | 37 / 0 / 0 |
| `gateb_lock` | 8 / 0 / 0 | `increment16c7_db` | 13 / 0 / 0 | `structure` | 9 / 0 / 0 |
| `gateb_nonce` | 24 / 0 / 0 | `increment16c8a` | 10 / 0 / 0 | `study_plant` | 29 / 0 / 0 |
| `gateb_owner` | 110 / 0 / 0 | `increment16c8a_db` | 32 / 0 / 0 | `upgrade_image` | 45 / 0 / 0 |
| `gateb_protocol` | 55 / 0 / 0 | `increment16c8b` | 5 / 0 / 1 | `upgrade_matrix_db` | 5 / 0 / 0 |
| `gateb_recovery` | 27 / 0 / 0 | `increment16c8b_db` | 88 / 0 / 0 | `upgrade_source` | 17 / 0 / 0 |
| `gateb_routing` | 67 / 0 / 0 | `increment16c8c_db` | 22 / 0 / 1 | `write_tap` | 93 / 0 / 0 |

## Findings, evidence and variants

The findings above are the material findings. The expected scratch-copy edit changes the refusal from `recovery_copy_scope_unbound` to `recovery_copy_at_wrong_root`, so that witness checks the exact reason. The backing-cut control also checked a dangling link at the unrecorded name. No agents were launched.

**Null envelope.** I ran and reviewed Gate B fixture evidence for review, including refusal order, readiness and durable prefixes, scope observations, both teardown recovery branches, PostgreSQL regressions and mutation results. The owner ran in STUB mode. Real installed boot and enrollment, LUKS, kernel project-quota behavior, real crash durability, installed capacity and Part B admission and writer bindings are outside this evidence. The WAL test checks phase order. The line 193 sampler and transient WAL peaks remain unqualified. The fixture account cannot demonstrate a real ownership change at `fchown`. The existing installed holds still apply.

**Variants.** Two product snapshots and four test snapshots were exercised, followed by 49 isolated single edits of the final candidate. The first focused run overlapped a split of the shared root-name predicate. I corrected the tests after observing a missing early command log, allowed `findmnt` reads and a call without enrollment pins. I then strengthened the type and backing-name witnesses with dangling links. Refusal order, the ratified form and successful retry drove selection. The isolated edits use the final files and passing targeted controls.

## Changed file identities

| File | Input SHA-256 | Delivered SHA-256 |
|---|---|---|
| `ops-draft/upms-luks.sh` | `1be3ab391a7b63c49303914a98d78d5ab97c654a15712d544dcbf737bf5e5894` | `7405abe1bc81cada467f4733c8490129367232c7e5d10e47d12224702479c37e` |
| `src/upms/gateb_b3_workload.py` | `35309ef0b1e31f77ea1d7c91df75618df5f00fbfdfe5823eeb9c8511ef2d71ac` | `8e028ea74979f7d009d8406931bc5dd0852d5debb061f5eac04c70420c13b4d4` |
| `src/upms/gateb_host.py` | `aa49da9f2b4a77617edbfda3ede78324145a25e2d2ccd4fbcc7a5e4d71f8cee0` | `93509f94778c353b38fd6f602b9f707aa66324e9d0fd4cfb2cff026d18da5673` |
| `src/upms/gateb_recovery.py` | `39a96316a1710d956010d7fc72f38865037c97f521933a3c396571257c358652` | `af9a9538631d432f6470c6198f71cd1eaa4381f5a6b11528a3f45725b5abfb81` |
| `src/upms/gateb_scratch.py` | `ac791a51425d65cf46662e27c447b6ad10a39da6e899b227fe8537eedf8220fa` | `5e61c1e5d202b27f3df7fb724a188fe49a12f1b62ebbb733721f2c758f9ae62f` |
| `tests/test_gateb_b3_glue.py` | `dfef77c45cce333d57f740fc114c142393d908ea6ec7145f5a77d98d4539cf00` | `2c50ff51cfdfa95cc310ff3b3a190bd7fa956ec14e573aaab39d3a16ad892d51` |
| `tests/test_gateb_host.py` | `be69b129e9792bfcd9eee86bece791790f9000974c38ec08bed4841246d76733` | `21b890896f9b3152e729068ab2c8b72465079da3daaf541f5c9489d4fcddcfca` |
| `tests/test_gateb_recovery.py` | `ec28393a70642bd6045c0b21c2016e0f6b7a1a919814db662cc4437f166b9171` | `a6fcabe6ac4b856158ae1036327eb00b67db1bbada1c55a94af70cbc10e16dca` |
| `tests/test_gateb_routing.py` | `4397411fb5f6488ddf0fe920223451f00084c37050d0dd9d79cadb487d2dc897` | `720188812d5c4401e2c7425c9bacaba6237e081c0d03b7cc4eb766f38800f8b1` |
| `tests/test_gateb_scope_a2.py` | `f3d1c7e8aa8de5f0a124012cae9a69fcdac4812358609fd517f89b6ac34acf97` | `41acb2306a7411b1c55a7ccefd47882af0044de6180746395a666a11b2445236` |
