# UPMS Gate B · A1 R2 and Layout L2 implementation

22 December 2026 · SSDP 7.2.1 · D4 fixture candidate · Codex

Input is the disposable export identified as `4b9ca08`. The owner binding at `5e0ee46` covers A0, L1 and the sparse rule for fixtures. These repairs are for review. The governing rules are R13 r12 §§6, 8 and 17, disposition r7 with Erratum 1, and ratified layout r5 §4.6.

## SERIOUS CHALLENGE · Teardown after backing creation without a recorded identity

Item 5. On the input export I killed STUB `setup` at `backing-created-<name>`. Each cut left a durable allocation intent, the named file, and no recorded device and inode for it. The first teardown latched and then refused `backing identity differs: <name>`. The retry gave the same reason. A new setup refused resumed teardown.

| Cut | Backings removed by the first teardown | Backing left |
|---|---|---|
| `instance` | None | `instance.img` |
| `verify` | instance | `verify.img` |
| `decompress` | instance, verify | `decompress.img` |
| `diag` | instance, verify, decompress | `diag.img` |

Allocations 0.42 §B7.5 requires a positive proof of the tool's own never-enrolled setup and rechecked backing anchors. R13 r12 §8 and I-4 preserve those gates. The saved absence and intent cannot distinguish a file created by this setup from a file placed at the same name after the intent. The checker currently reaches the deletion loop, which first consumes the earlier, proved backings and then cannot prove the final file. There is no authorized automatic completion for this prefix. The allocation and teardown recovery path for this case was left as found.

D4 can consider a refusal before the latch and any deletion, which would contain the partial effect while leaving recovery held. A prospective publication protocol could persist an anchor before making the backing name visible and would need crash-cut and filesystem evidence. Recovery of an already affected prefix needs an independently proved identity. Any change to what counts as permission to remove it belongs to the owner of 0.42 §B7.5.

## Repairs and witnesses

| Item | Change and witness |
|---|---|
| 1 · F-A1R1-01 | The in-process `fixture_tool` lowers both core limits in each command child, preserving the test runner's limits. I traced every caller in owner, integration and A2, and checked the isolated harnesses in owner, storage and L0. `test_R13_teardown_drops_scratch_pins_before_unmount` and `test_R13_slot_is_checked_again_after_mapping_open` exercise real STUB commands through the shared harness. |
| 2 · F-A1R1-02 | `open_all` checks all absent scratch slots before backing allocation or instance boot work. It skips already-mounted roles on a proved resume and keeps the checks at opening intent and before mounting. `test_R13_slot_refusals_can_be_repaired_and_retried` checks each shared scratch slot on setup and reboot open, then repairs and retries. |
| 3 · F-A1R1-03 | N5 introduces a stray instance mapper after the retry proof, N6 leaves a mount with neither mapper nor backing, N7 introduces a late slot entry before each scratch opening intent, N8 checks reserved instance state and the absence of a reopen intent, and N9 introduces an entry after mapping both instance and verify. The mutation table names the witnesses. |
| 4 · F-A1R1-04 | The installed legacy last-use guard reports `scratch_work_parent_unbound`. `test_R13_legacy_guard_requires_installed_cgroup_anchor` checks that exact reason and unchanged records. |
| 6 · F-L1c-01 | The socket parent is checked by written and resolved path and by the device of its held descriptor or deepest existing ancestor. Its device is compared with the device observations for all managed slots and their mounted mappings. `test_layout_instance_device_alias_refuses_before_either_endpoint_lock` models a second instance mount for policy reconciliation and startup and checks both the acquisition boundary and the directory. |
| 7 · F-L1c-02 | `endpoint_route` shares the check after classification for startup, upgrade, enroll, reconcile, abandon, direct admission and the fallback restore lease. Restore's test and ordinary cutover paths enter through direct admission. `test_layout_unmanaged_routes_check_the_parent_even_when_the_socket_points_out` exercises both locks' caller paths, including an outside-pointing socket leaf with its parent in live, stage, custody or scratch. |
| 8 · F-L1c-03 | The socket tests distinguish device, written path, resolved parent, and enrolled unmanaged routes. The layout tests distinguish all ten listed inventory rules plus the object-ID pattern. `instance_layout.py` and its delivered pin remain byte-identical to the export. |
| 9 · F-L1c-04 | Policy incidents and restricted disposition intentionally skip full endpoint validation. The shared check covers the socket parent on those routes. The committed L1 R1 recheck, `UPMS_Gate_B_Installed_Data_Dir_Layout_L1_R1_Claude_Recheck_2026-12-21.md`, is `72bfc08ceb5f8152da8016275e71f51d846c7e0be840ffd7fd15b1a957d64f63`. The earlier copy cited by L1 R2, `f2f8176a2c9aba63ba1c7b5eb75c7cce9debe074425679c8808e03f602c3fa9d`, had a placeholder integration result. |

**Installed holds.** The work-parent guard covers `setup` and `open` when they reach adoption with same-boot readiness visible, all otherwise-eligible `teardown` attempts and retries, and the legacy FIRST checks in `authorize` and `activate`. In this export the installed formatter and scope binding holds legacy setup and open earlier, including a first boot-unit start and a repeat start in the same boot. The installed A5 binding holds authorize and activate before FIRST. The sealed-channel gate still applies. `status`, `restore`, `policy-check`, `project-policy` and `disposition` bypass the work-parent guard.

**Refusal order.** Lifecycle acquisition, classification and the managed enablement switch still come first. A bad socket parent now wins over startup's separate test-replica path refusals. It wins over configured-locator, full endpoint and full identity failures in managed upgrade, enroll and abandon. In explicit reconcile it wins over locator, policy, readiness and disposition observations, including the mapped fallback's full endpoint check. In direct admission it wins over the full endpoint and distinct-target checks, including restore's cutover and work setup. The fallback restore lease now classifies and checks placement before reporting lock errors or contention. Previously unchecked unmanaged upgrade, abandon and direct restore paths now refuse at this boundary before their locking and later checks.

## Verification

I searched owner-STUB, in-process fixture, endpoint lock and changed-module consumers. Final modules used `nice -n 19 python -m tests -v` with the supplied bin directory on `PATH` and in `UPMS_PG_BIN`, `PYTHONPATH=src:.`, and the supplied absolute model directories. A private mount namespace kept the scratch bytes in the export and supplied a short Unix socket path. The complete runs inherited soft core limit zero and hard limit unlimited. At most three test runners were active in the batch. Shell syntax, embedded Python syntax and all 14 owner pins checked out.

The two owner tests named in item 1 and A2's `test_A1_other_roles_continue_before_storage_is_read` also passed under hard limits of zero and 1 KiB, 3 passed and 0 skipped in each run. The focused short-path layout run passed 9 with 0 skipped.

The 55 complete module runs reported **1924 tests run, 8 skips, 1 expected failure and 0 unexpected failures**. All 55 reported zero real-host probes.

I edited the disposable batch launcher while it was running. It exited with an unset-variable error after the module loops. I checked the 55 module exit statuses and complete test summaries individually. Each module exited successfully.

Module names below omit `tests.test_`. Counts are **run / skipped / expected failure**.

| Module | Counts | Module | Counts | Module | Counts |
|---|---:|---|---:|---|---:|
| `archive_ops` | 32 / 0 / 0 | `gateb_upgrade` | 55 / 0 / 0 | `increment16c8d` | 7 / 0 / 0 |
| `backup` | 114 / 0 / 0 | `increment10b_db` | 37 / 0 / 0 | `increment16c8d_db` | 10 / 0 / 0 |
| `coordination` | 20 / 0 / 0 | `increment11a_db` | 90 / 0 / 0 | `increment16c8e_db` | 13 / 0 / 0 |
| `daemon` | 34 / 0 / 0 | `increment11b_db` | 57 / 0 / 0 | `increment16c8f_db` | 17 / 1 / 0 |
| `deletion` | 38 / 0 / 0 | `increment11c_db` | 40 / 0 / 0 | `increment16c_db` | 24 / 0 / 0 |
| `fixture_host` | 3 / 0 / 0 | `increment16b` | 38 / 1 / 0 | `index` | 42 / 0 / 0 |
| `gateb_b3_capacity` | 4 / 0 / 0 | `increment16b_db` | 24 / 0 / 0 | `index_e2` | 23 / 0 / 0 |
| `gateb_b3_glue` | 108 / 6 / 0 | `increment16c5_db` | 21 / 0 / 0 | `lifecycle` | 24 / 0 / 0 |
| `gateb_enablement` | 14 / 0 / 0 | `increment16c5_round1` | 12 / 0 / 0 | `migration_contract` | 44 / 0 / 0 |
| `gateb_integration` | 47 / 0 / 0 | `increment16c5_round2` | 8 / 0 / 0 | `replica` | 62 / 0 / 0 |
| `gateb_l0_kit` | 11 / 0 / 0 | `increment16c6a_db` | 69 / 0 / 0 | `restore_assembly` | 44 / 0 / 0 |
| `gateb_layout` | 7 / 0 / 0 | `increment16c6b_db` | 18 / 0 / 0 | `serving_exclusion_db` | 16 / 0 / 0 |
| `gateb_lock` | 8 / 0 / 0 | `increment16c6c` | 10 / 0 / 0 | `session_capture` | 39 / 0 / 0 |
| `gateb_nonce` | 24 / 0 / 0 | `increment16c6c_db` | 83 / 0 / 0 | `skeleton` | 37 / 0 / 0 |
| `gateb_owner` | 110 / 0 / 0 | `increment16c7` | 5 / 0 / 0 | `upgrade_image` | 45 / 0 / 0 |
| `gateb_recovery` | 26 / 0 / 0 | `increment16c8a` | 10 / 0 / 0 | `upgrade_matrix_db` | 5 / 0 / 0 |
| `gateb_routing` | 67 / 0 / 0 | `increment16c8a_db` | 32 / 0 / 0 | `upgrade_source` | 17 / 0 / 0 |
| `gateb_scope_a2` | 21 / 0 / 0 | `increment16c8b_db` | 88 / 0 / 0 |  |  |
| `gateb_storage` | 48 / 0 / 0 | `increment16c8c_db` | 22 / 0 / 1 |  |  |

The six B3 workload skips require the optional relocatable E24 PostgreSQL build and patchelf. The other skips concern the compat syscall and the second kernel UID unavailable in this namespace. The expected failure is the existing T159 case.

## Single-edit checks

Each row names independent edits. Each edit ran alone from the delivered bytes in a small disposable copy and used the listed passing unmutated control. Layout edits rebound the copied tool's `LAYOUT_SHA256`. The control and mutation runs used the STUB and ordinary hard core limit.

| Edit | Control and point of failure |
|---|---|
| Drop fixture core-limit wrapper | `test_R13_teardown_drops_scratch_pins_before_unmount`. Both command children fail their core-limit assertion. |
| Drop the early scratch preflight | `test_R13_slot_refusals_can_be_repaired_and_retried`. The instance has effects before the shared slot refusal. |
| Check even a usable mounted slot during preflight | `test_W04i_installed_boot_reopen_cuts_keep_the_instance_key`. The interrupted open can no longer resume over a verified mounted scratch role. The first witness only ran through S5 and missed a resumed command. |
| Restore the old installed reason | `test_R13_legacy_guard_requires_installed_cgroup_anchor`. The wrong reason reaches the caller. |
| N5 · Skip the lookup after a missing backing | `test_R13_teardown_loop_checks_for_mapper_after_retry_proof`. Teardown passes the stray instance mapper. |
| N6 · Skip the mount lookup when no mapper remains | `test_R13_teardown_retry_rejects_mount_without_mapper_or_backing`. Teardown passes the stale mount. |
| N7 · Check only verify before the scratch opening intent | `test_R13_scratch_slot_checked_again_before_opening_intent`. Decompress and diag advance past reservation. |
| N8 · Move the instance check after its opening or reopening intent | `test_R13_slot_refusals_can_be_repaired_and_retried`. Refusal leaves instance effects or an intent. |
| N9 · Drop the late instance slot check | `test_R13_slot_is_checked_again_after_mapping_open`. The instance mount path advances after the late entry. |
| Drop the socket-parent device comparison | `test_layout_instance_device_alias_refuses_before_either_endpoint_lock`. Reconcile attempts an endpoint lock. |
| Startup checks only a managed entry. Check the socket leaf. Protect only instance. Protect only stage. Bypass the upgrade route, direct route or fallback restore lease check. | Each edit fails `test_layout_unmanaged_routes_check_the_parent_even_when_the_socket_points_out`. The wrong refusal or an attempted lock exposes it. |
| Drop the lookup owner, device or file-type check | Each edit fails `test_inventory_lookup_checks_file_owner_device_and_type`. |
| Drop the lookup same-entry check, tokenizer ctime check, tokenizer same-entry check or final live-child identity check | Each edit fails `test_inventory_revalidates_lookup_tokenizer_and_live_child`. |
| Drop the required live names | `test_inventory_requires_live_child` fails. |
| Drop required PG directories, required PG files, singleton tokenizer inventory, shard pattern or object-ID pattern | Each edit fails `test_inventory_rules_reject_one_change_from_a_passing_tree`. The invalid object name still has the expected shard prefix. |

Thirty distinct guard edits were caught and one equivalent edit survived. The resume edit ran twice with different controls, for 32 mutation runs and 15 passing controls. The equivalent edit checks the parent when `enrolled_host or entry is not None`. The unmanaged routing test passed. By construction `route` can return an entry only on an enrolled host, so the extra expression cannot admit or refuse another case.

## Evidence scope and variants

Material findings are the backing-identity gap above, the specified A1 R2 and L2 findings, and the earlier formatter and A5 gates that mask the new installed reason on those entry paths in this export. The downstream T159 regression reproduced its existing expected failure for SC-16C8C-01, an open D4 page-availability question described in the Increment 16c closure evidence review. The initial long scratch spelling exceeded the configured Unix socket limit. A private mount namespace gave the same scratch storage a short spelling. No agents were launched.

I produced and reviewed fixture execution, crash-cut and mutation results for D4 review. I examined first effects and refusal order at the owner and endpoint boundaries, the relevant durable records, retry and positive controls, and the stopped-inventory predicates. The owner tool ran in STUB mode. Each test run started a fresh unprivileged fixture and its children inherited the runner's lookup root and mount namespace. The Gate B process rows, allocation devices, mount tables and quotas were modeled. Real installed boot and enrollment, LUKS, kernel project quotas and propagation, crash durability, installed capacity, running READER and held forward writes remain outside the evidence. A2 was exercised as a regression and its implementation was left to its existing review. There were no scientific measurements.

I exercised the export for the original backing cuts, a preliminary A1 repair run that was stopped before the complete regression, and the final A1 plus L2 candidate. The launcher first used the canonical scratch path and TCP, then a private namespace with short paths and Unix sockets. The final candidate was chosen against the specified effect order, exact refusals, supported retries and positive controls. The mutation edits were selected from the rechecks and the new guard boundaries. Each started from the delivered candidate. The same targeted tests were the discriminators throughout, with the resume witness extended after the first result. No separate held-out set was used.

## File identities

| Changed file | Input SHA-256 | Delivered SHA-256 |
|---|---|---|
| `ops-draft/upms-luks.sh` | `d41b03233794380bfd2848493c58762b3c65acca5757354e54dea02a4556738a` | `1be3ab391a7b63c49303914a98d78d5ab97c654a15712d544dcbf737bf5e5894` |
| `src/upms/gateb_entry.py` | `4295b0b441ad3c7d0c6a07f8f3ffc2ccef8d621d0c3126da0522eee50ab8c1b1` | `309e4e91fb3dfd444a53883378bf9986b334975dc4b9dc4653084f50cb3ae49c` |
| `src/upms/daemon.py` | `f5e19c4a27ee0f89b8a500a504d6a5bb78d3b52e8db31a7d4b358904b5849f4b` | `ed5791ee26fc34f2d5335855868789d9acd5aecede3c29644649255264a47935` |
| `src/upms/upgrade.py` | `7cc48208540b5b4b1dce7da1ba3a33c0eeb75fc811747babf7aa7f7848fe5d0a` | `18d6b0ace5beb264f6f2a7321d82abc0506a7af886a51b4cf9ef324ea6292540` |
| `src/upms/restore_command.py` | `768c3a04a2c0db22c1455bf7f34edbccb2181889d9893ba348a67a30678ac13e` | `d7bbe8e5f1e5125384634135a9a553014e12bcf74b391d7aa73c5a10d938db55` |
| `tests/test_gateb_owner.py` | `9adde10db695e0e7717ca071ba79a72cfc8cf5f906e349053da65e53e90947b2` | `1db20fbe0a9331e914b1ef1ae4ff62d42f016573a46be2528eae9e3d8171d8ae` |
| `tests/test_gateb_routing.py` | `66f625faea8e50485925fc885b9b936af72967a2b5e068e3743f374e8e5f1e6f` | `4397411fb5f6488ddf0fe920223451f00084c37050d0dd9d79cadb487d2dc897` |
| `tests/test_gateb_layout.py` | `056e89aafc815528ed9394757b9733c318d17f4e1f0eac1db25db5d8667ce70a` | `44329ea552a6a724197a77b7ce1e7db50a871fd093721818159f10ff758058d8` |
| `tests/test_gateb_integration.py` | `b85dbb9914328f6f11095221f6cf2a6a999b49d048ac119ee5f52fcbc31858bf` | `49322ab544d17be6cf3be374063e0ae609c1f1d0acf97f575f5c05aac9fd13fd` |
| `UPMS_Gate_B_A1_R2_and_Layout_L2_Implementation_Report_2026-12-22.md` | Absent | New report |
