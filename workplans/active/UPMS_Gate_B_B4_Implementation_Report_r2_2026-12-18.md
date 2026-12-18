# UPMS Gate B · B-4 routing implementation report r2

**Date** 18 December 2026  
**Governing protocol** SSDP 7.2.1  
**HEAD comparison** `65f18c48ec32b30a608d11c83c897def58cd2562`  
**Status** Implementation and isolated evidence for Claude's cross-family review. The B-4 exit remains open.  
**Paths** Source files are relative to the repository. Machine paths are relative to R, the machine or fixture root.

## Package

| Input | SHA-256 |
|---|---|
| Candidate 14 | `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4` |
| Ratified 0.28 | `25520f52d27ec4102cc6c38f3824d9b08982664c974f8b523248c6da8a7573f8` |
| Amendment 0.42 | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| R13 r6 | `0ded9d56ca201496ffd905a4f3bcaede6dfb5d1f7eb8818f69e76b539739e933` |
| D1 r3 | `9444d361ceb4ce799695aa8193d06856703358ac8668140e598998ecad053f3a` |
| D2 r2 | `8743d3a9d8165d7a42464d49b0463ace888e54c9dba635be9ed96517bc9e5e12` |
| D3 r4 | `ae80e738a2018afb5e4fe2420094e1eb86c47673cbf8862587170afc842c040e` |
| D4 r3 | `3c947cf66ac6414c5753ebecdda9a14f5613863e31959ab1cd2cf879a8a9d5ae` |
| D5 r2 | `023cbc2a9a91811bd4a81f2cd697944de7ec8be461976fcd1566e99c71516847` |
| D6 r2 | `37eaf939171d851f57bc89928d755d2b764493c0539fd998380446cfe6913014` |
| Producer contracts r4 | `bd31953ce7c18ccaaa492d78123ed2a850325f55a6b6c88b37925ae9546175a8` |
| Claude B-2 r2/B-4 review | `4d210eb77984a75680b7ff7b553fd19e45d55e1a1c89273631f7cdc19b3ba1e7` |
| Round 11i model | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| Round 11i model tests | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |

`gateb_entry` composes the shared S lifecycle acquisition, trusted owner records, path/filesystem classification, the installed switch, the host reader and the B-1 adapter. It keeps pathname or deepest-ancestor descriptors through classification and uses the R13 pinned session for managed roles. Owners and allocation histories require separate evidence. A surviving ledger with a missing owner enrollment line holds. Terms below use “supplied” for the fixture owner lines, mount/device probes and transparent filesystem separation controls.

The upgrade CLI offers explicit `--enroll` and `--reconcile-gate-b` actions. Both take the same installed switch and acquisitions as ordinary entry. `--enroll` lets the adapter append against the owner pending line and preserves that line for owner activation. `--reconcile-gate-b` applies one of the four exact preparation projections under adapter revalidation. Ordinary entry and capture never use a reconciliation result as launch permission. The working tree keeps the review's approved nonblocking test-job-lock option.

## Routing table

Test names in this table belong to `tests.test_gateb_routing.ProductionRouting` unless another class or module is named. **Early-entry matrix** means `test_W12_early_admission_keeps_effects_out_of_real_entries`. **RPC matrix** means `test_W12_RPC_refusal_precedes_dispatch_credentials_and_handlers`. An inherited handler is covered at its receiving entry. These are placement and supplied enrollment controls.

| Entry | First effect | Gate placement | Test |
|---|---|---|---|
| E01 | Startup sweep or PostgreSQL launch | `daemon.main` after endpoint acquisition, in-process running classification, launch transaction before legacy sweep or PG child | `test_W12_E01_E04_startup_refusal_precedes_sweeps_and_launch` |
| E02 | Sweep or first attach | `daemon.main`, ordinary through host reader and adapter for verified existing postmaster. Enrolled attach skips legacy sweeps | `test_W12_E02_existing_server_takes_ordinary_attach_without_legacy_sweeps`, startup refusal |
| E03 | Stage scan driving cleanup | Startup and direct `sweep_staging` before scan capable of launching a status/cleanup helper | Startup refusal, early-entry matrix |
| E04 | Job scan or deletion | Startup and direct `sweep_test_jobs` before job-root check and lock | Startup refusal, early-entry matrix |
| E05 | Reconnect, watchdog poll or request dispatch | `restore_opened`, serving watchdog, hello and dispatch before credential or DB use | Early-entry and RPC matrices, `test_W12_E05_E20_watchdog_and_maintenance_ticks_recheck_before_use` |
| E06 | Worker Guard/DB or process use | `worker.main` before Guard in both once and continuous branches | `test_W12_E06_E07_worker_launch_and_running_lanes_refuse_before_guard_or_dispatch` |
| E07 | Lane workspace, dispatch and actual job | `_serve_lane` before ObjectStore creation, before IndexClient and at queued job use | Worker once/lanes test and `test_W12_E07_queued_worker_rechecks_before_use` |
| E08 | Stopped archive sweep or work dir | `_restore_work` before sweep and temp work | `test_W12_restore_gate_precedes_sweeps_and_work_roots`, early-entry matrix |
| E09 | Running archive sweep, live guard or stop | Same outer gate before runtime/conflict branch. Exact target checked before a distinct stop | Restore-gate placement test and existing restore assembly |
| E10 | Work directory or sweep on fresh target, otherwise stop | Classify all claimed paths against measured allocation filesystems, check socket paths and idle lease under cutover. Recheck distinct target in runtime-busy branch before `_stop_live` | `test_W12_E10_busy_distinct_endpoint_refuses_before_sweep_and_stop`, alias test |
| E11 | Test work root, job sweep or PostgreSQL scratch | `_restore_work` before `_test_work`, existing legacy fence under cutover | Restore-gate test, `RestoreLogic` maintenance and cutover tests |
| E12 | Pre-run sweep or final cleanup | Job creation bound to local job lock. Startup sweep and `_remove_stage` reenter the scoped gate | Early-entry matrix, `RestoreLogic.test_killed_test_restore_retains_job_until_next_admitted_sweep` and second-job test. `test_W12_E12_cleanup_refuses_and_retains_the_job` pins the cleanup access |
| E13 | Physical work or input access | Shared restore pre-work gate and direct `physical_restore.run` before bundle inputs | Restore-gate and early-entry matrices |
| E14 | Standby work or physical copy | Same shared and physical entry paths, including explicit restore path inputs | Restore-gate and early-entry matrices |
| E15 | Invalid intake housekeeping | Ordinary classification before `_restore_work`, even if branch later rejects | Restore-gate placement. The later image-format oracle remains separately allocated |
| E16 | Guard archive, payload repair, cleanup | Real restore handler/guard, direct repair and cleanup before DB/open/sweep and removal | Early-entry and RPC matrices |
| E17 | Archive retry/run DB or transfer | `Daemon.dispatch` and `ArchiveOperations.run/reconcile` before owner/DB work. `none` uses ordinary admission | RPC and early-entry matrices |
| E18 | Scheduled dispatch, inventory scan, prune or retry | `ArchiveOperations.tick/inventory`, and copy recovery before catalog or scans | Early-entry matrix |
| E19 | Transfer socketpair, child credentials/sweep or replica tick | Parent `backup_worker.start`, direct `main` before inherited descriptors, and replica owner `tick` | Early-entry matrix and `test_W12_E19_direct_transfer_refuses_unclassifiable_private_directory` |
| E20 | Maintenance dispatch/DB, workers or queued work | `start_workers`, each actual loop use, launch-routed replica and archive paths | Early-entry and RPC matrices, watchdog and maintenance tick test |
| E21 | Deletion dispatch or first canonical/purge effect | RPC before handler, `deletion.finish` and `purge.Controller.tick` before DB/copy work | RPC and early-entry matrices. Individual logged-operation commit cuts are code-traced |
| E22 | Key KMS, DB or wrapper cleanup | CLI/RPC via ordinary admission, archive due/manual paths and direct scope key effects | RPC and early-entry matrices. Existing archive/key suites cover inherited behavior |
| E23 | ENROLL or PREPARE append | Endpoint acquisitions through adapter plan/execute. PREPARE reaches the named stopped-source refusal | `test_W10_supervisor_enroll_checks_installed_switch_then_exact_pending_line`, `test_W12_upgrade_fresh_refuses_without_stopped_source_proof` |
| E24 | Capture/retry cleanup, DB or child/sink | Explicit projection-only reconciliation. Actual capture and verify use launch gate. Legacy launch-record dictionary and adapter `Reconciliation` use different handling | Early-entry matrix and `test_E24_reconciliation_result_has_no_legacy_restart_prefix` |
| E25 | Rescission append or generic cleanup | Enrolled abandon routes to RESCIND before the legacy stopped-server helper or cleanup. Current proof omission holds | Upgrade fresh/refusal test |
| E26 | Write, retention, retirement, release or startup prefix | Enrolled upgrade classifies through adapter and holds before legacy write/child. Retirement uses the B-1 protected transaction gate. No positive write, exchange, retirement or release producer added | `test_G02_retirement_start_holds_before_any_effect`, upgrade and E24 tests. Dedicated shipped S retirement-start entry remains unavailable |
| E27 | Acknowledgement RPC credential or DB access | CLI scope and actual daemon dispatch before handler | RPC matrix |
| E28 | Continuity attestation DB/publication | Same receiving daemon before handler | RPC matrix |
| E29 | Resolve/review DB or owned copy/key effect | Same receiving daemon before handler | RPC matrix |
| E30 | Repair key/DB, guard or quiescence | Dispatch before credential/DB with direct repair and guard gate | RPC and early-entry matrices |
| E31 | Status/inventory catalog access or rescan | Dispatch before handler and archive inventory before opening catalog/transfer | RPC and early-entry matrices |
| E32 | Kit/KMS, owner config or disable marker | Dispatch before handler, scheduled marker publication before archive writer | RPC and early-entry matrices |
| E33 | Copy retry, return, expiry or removal | Dispatch/archive caller; direct `Writer.recover` and `_remove_claimed` hold on scoped overlaps | Early-entry and RPC matrices. All individual copy-owner mutation branches have yet to get distinct placement tests |
| E34 | Restore parent subprocess or child work root | CLI pre-spawn route, direct daemon child through `restore_command.main/_restore_work` before work | Early-entry and restore-gate matrices, `RestoreLogic.test_direct_restore_job_refuses_maintenance_before_scratch_setup` |
| E35 owner setup, enrollment, independent boot, policy and restore | First owner record, readiness withdrawal, mount or teardown effect as classified | Existing exclusive B-0b paths and named owner exceptions. Part 0 covers the FIRST delta | `tests.test_gateb_owner` and `OwnerBoundary` in routing tests |
| E35 owner rekey/close/destroy and enrolled teardown | First withdrawal or attempt-local mutation | Existing B-0b inner gate | `tests.test_gateb_owner` early-gate controls |
| Automatic S reconciliation, ledger-only retirement, completion and adoption | First projection/append/request/unlink | Production explicit prepared projection route. Adapter protected-operation classifier stays authoritative. Host readiness or absent namespace proof can hold before a later operation guard | E24 result test, retirement classifier, B-1 supplied controls. Genuine E.b resumed cases remain separate |
| Retirement request already visible or durable close intent | Withdrawal, rewrite, close retry, completion or successor | Owner gates and S request namespace hold before effect. Readiness checks reject owner close intent | B-0b supplied controls, outer classifier only where a producer hold masks later classification |
| Resumed teardown | Readiness withdrawal, challenge or removal | B-0b owner gate. Existing exact never-enrolled same-boot continuation remains applicable | Owner W40 controls |
| Resumed open | Close, retry, reserved ordinal or readiness publication | B-0b holds incomplete/ambiguous and accounts current/earlier verified absence under owner lock | Owner W32 controls, `OwnerBoundary.test_verified_absence_restart_record_survives_owner_retry` kills after restart-retirement manifest sync, retries and checks one stable result |
| Close successor and partial nonce | Reservation/serial/mount or temporary unlink | B-0b and B-2 exact guards plus B-1 operation gate | Earlier-stage supplied controls. No genuine later enrolled history was created |
| Readiness-absent §B7.2 projection | Exact append from surviving owner disposition | B-1 owns the exception. The composed B-4 reader currently requires ready pins for its preparation route | B-1/E.b classifier and L4 real trajectory. No B-4 composed credit |

## Witness credit

| Witness | Test and credit | Held |
|---|---|---|
| W10a, S ENROLL | Actual upgrade function, R13 lock and real adapter ledger append using a supplied owner pending line and supplied device separation. Installed switch and identical unchanged marker verified | Real joint AUTHORIZE/ENROLL/ACTIVATE at M, including actual ledger filesystem |
| W11 | Original host/adapter fixture, production ordinary-entry matrix, healthy E02 attach control with supplied state | Live mounts and actual enrollment at M/L1. Earlier marker hold gives no later proof credit |
| W12 and G02 | Real entry points driven by method/CLI fixtures with supplied enrollment. Startup, watchdog, RPC, restore work and cleanup, archive, worker and its queued use, maintenance and upgrade placement tests. Retirement classifier before readiness withdrawal or publication | M actual enrolled negatives by entry. The more specific resumed and copy-owner cuts stated in the routing table |
| W19e and W41b early | Separate legacy dictionary and adapter decision shape. Early restore entry refusal before untrusted intake can create work | Exact measured renumbering W39b/W19e, actual capture/retry and genuine cross-input W41b |
| W20 | Host/adapter and production fixture topology chains, including wrong mapper identity, slave, backing, mount identity and shape, source, UUID, feature flag missing inode provider and a changed inode generation while the nonce is unchanged. Existing host tests cover changed inode generation with equal nonce | Live topology and enrolled current-binding revalidation at M/L1/L4. Wrong, stale and unreadable values at each individual ordinary consumer are not exhaustively crossed |
| R12 and F-1/F-2 | Installed-switch CLI parser negative, no readiness change in classifiers, test-job cutover nonblocking, legacy kill/retry under admitted and held states, E10 pre-sweep and pre-stop | Installed switch, initial and resumed histories on elected E fixture. Endpoint lifetime race outside the current v7 exclusion design is a B-0d input |
| Restart accounting | Fixture owner reboot/mount observations, installed fixture boot, kill then resumed completion. No close command. Exact prior and successor generation read back | Actual reboot and disposition/key continuity at L4 |

## Gaps routed under candidate 14 §5

1. **Possible SERIOUS CHALLENGE, D3 integration and D4 observation rule.** An ordinary entry after the daemon's initial cutover window may already have a serving endpoint lease, or use a separate CLI process without that lease. The chosen D6 order is cutover before runtime lease, while B-2 `_checked_namespace` requires both live tokens for a positive copy inventory. The B-1 ordinary snapshot requires that actual inventory; giving it an empty residue observation through a shortcut would discard a known producer obligation. The supplied E02 positive keeps both locks in the startup window and reaches the attach call. It does not establish that an enrolled daemon becomes a serving daemon. For example, the separately admitted `start_workers` entry can hold after `.cutover` ends. E05 and subsequent ordinary RPCs route through the adapter and hold `recovery_copy_namespace_exclusion_unproved` when the exclusion is unavailable. The ordinary-entry requirement and the available post-start namespace evidence need reconciliation by the owner at D3/D4. The B-0d design already carries instance-keyed exclusion for multi-config safety. That residual and the single-endpoint post-start evidence issue have different counterexamples.
2. **E23 is the authorized refusal branch.** Workplan/D1 preflight calls for stopped source, current pins and capacity. This change wires `begin(PREPARE)` and its explicit refusal, with no PostgreSQL status/control child on the enrolled route. The in-process S producer and exact preflight are outstanding. The normal config derives `pg_data` as `data_dir/pg`, and the owner's FIRST r6 check reads control data directly under the setup `live` role. The routing classifier can recognize aliases, but a supported setup must demonstrate that the configured PGDATA resolves to the exact pinned live object before the genuine M positive. Route that setup evidence to D4 with the producer. The test supplies exact path binding and earns classifier credit.
3. **Resumed and owner exceptions.** Current readiness gating in the production composition does not reach the readiness-absent §B7.2 supervisor disposition case. The frozen adapter supports it at its own boundary. A composed positive needs a trusted physical observation despite no readiness marker and the exact durable owner disposition. Route the production observation handoff to D4 and the genuine history to L4. The supervisor-first policy append also stays at the restricted B-1 observation boundary pending its production caller evidence at M/E.b. An early classification or owner accounting supplies no credit for either supervisor append. Protected physical retirement and resumed close remain successor work under B-0d. PGDATA alias and namespace continuity do not confer removal authority.
4. **Coverage.** This pass supplies the scoped placement checks above. It does not establish EVERY real branch's first-effect cut independently. The reported dormant, queued and successor cuts need their own consumer witnesses before exit. E10's distinct authorized real positive is an L3 obligation. No model change, B-0d mechanism, new retirement operation, proof rebind or live enablement was used.

The local tension search covered the bound D1/D2 rows, candidate 14, the two provided Claude reviews and producer r4's recorded B-0d input. The known issues were the stopped-source preflight, formatter readability, the multi-config exclusion key and the ordinary-entry liveness boundaries above. Network issue records were outside the authorized sources.

## Mutants and regression

All 45 single changes failed their targeted assertions on final scratch copies outside the repository. Placement variants put the first effect ahead of its gate or removed its entry guard. R28 and R29 weaken the existing frozen host reader on scratch copies only. Early tests stop at the named sentinels before any real allocation effect. Descendant entry branches that share one placement are listed in the routing table.

| Mutant | Change | Killing observation |
|---|---|---|
| R01 | startup sweep before gate | Daemon startup sentinel |
| R02 | attach before gate | Existing-server attach sentinel |
| R03 | daemon request before gate | RPC handler dispatch sentinel |
| R04 | worker Guard before launch gate | Worker Guard sentinel |
| R05 | worker creates store before ordinary gate | Worker store creation observed |
| R06 | restore test work before gate | Test-work sentinel |
| R07 | restore staging sweep before gate | Staging sweep sentinel |
| R08 | E10 idle proof after sweep | Distinct-target sweep sentinel |
| R09 | restore parent spawn before gate | CLI restore subprocess sentinel |
| R10 | retire sweep ungated | Retire-sweep entry admitted |
| R11 | archive run ungated | Archive dispatch sentinel |
| R12 | archive scheduled dispatch ungated | Scheduled archive dispatch sentinel |
| R13 | archive inventory before gate | Inventory writer sentinel |
| R14 | transfer child before gate | Direct backup child sentinel |
| R15 | replica tick ungated | Replica tick sentinel |
| R16 | maintenance startup ungated | Configuration check sentinel |
| R17 | deletion completion ungated | Deletion DB-open sentinel |
| R18 | purge tick ungated | Purge DB-open sentinel |
| R19 | key rotation ungated | Key-rotation DB-open sentinel |
| R20 | wrapper retirement ungated | Wrapper cleanup DB-open sentinel |
| R21 | upgrade reaches legacy admission before gate | Legacy PostgreSQL admission sentinel |
| R22 | reconciliation falls through as launch record | Adapter result failed to hold |
| R23 | image capture ungated | Legacy cluster identity sentinel |
| R24 | archive disable publication ungated | Disable-marker dispatch sentinel |
| R25 | copy recovery ungated | Archive copy recovery sentinel |
| R26 | installed switch dropped | Readiness absence incorrectly took precedence over closed switch |
| R27 | owner-line loss takes legacy path | Missing owner line fell through to legacy |
| R28 | W11 mount completeness omitted | Incomplete mount reached a later guard |
| R29 | W20 mapper name check omitted | Wrong mapper name reached a later guard |
| R30 | blocking test lock under cutover | Second restore waited while holding cutover |
| R31 | retirement classified as ordinary | Retirement reached the namespace proof instead of the inner gate |
| R32 | registered restart invokes status child before gate | PostgreSQL control-child sentinel |
| R33 | target classifier drops the observed live nonce | Ordinary target no longer agrees with its real pinned nonce observation |
| R34 | queued job skips current admission | Queued job executes after the supplied classification changed |
| R35 | watchdog skips current admission | Registry probe reached |
| R36 | staging expiry skips current admission | Staging cleanup probe reached |
| R37 | cleanup removal ungated | Test-job removal sentinel |
| R38 | language tick skips current admission | Language-work sentinel |
| R39 | purge opens DB before admission | Purge DB-open sentinel |
| R40 | segment refresh skips current admission | Segment refresh probe reached |
| R41 | outbox skips current admission | Outbox drain probe reached |
| R42 | hub projection skips current admission | Projection probe reached |
| R43 | replica retry skips current admission | Replica retry probe reached |
| R44 | disk monitor skips current admission | Disk refresh probe reached |
| R45 | label maintenance ungated | Label dispatch probe reached |

The installed-switch operator was also run against its earlier test once. The adapter's independent switch check killed the effect and the duplicate entry guard survived that test. The final test isolates precedence by withholding readiness with the switch closed. Earlier targeted runs also reached several lower fixture setup errors after guard removal. Final controls use first-effect sentinels for those entries. The mutation runs cover 45 distinct guard changes. Reused variants after test repairs were repeat executions of the same check, with additional variants for registered restart, live nonce, queued use, watchdog, cleanup, and maintenance.

### Regression comparison

The initial host, routing and restore-logic selection passed 93 tests in 19.584 s. The expanded final host, routing, restore logic, lock and nonce selection passed 129 tests in 50.196 s, including E10's idle distinct-filesystem control and its two busy cases. A final strengthened watchdog/tick assertion also passed on rerun. The aggregate HEAD and exact candidate comparisons use Python 3.12, PostgreSQL 16.15, isolated temporary PostgreSQL directories and the repository test launcher at niceness 19.

| Selection | HEAD | Final candidate |
|---|---|---|
| Host/CLI and socket-process regression (`tests.test_gateb_host tests.test_increment16b tests.test_increment16b_db tests.test_increment16c8d tests.test_index_e2`) | 141 run, 138 passed, 3 skipped, 167.430 s | 141 run, 138 passed, 3 skipped, 168.186 s |
| Endpoint lock plus restore logic | 26 passed in 0.330 s | Included in the 129-test final selection |
| Main affected selection | 526 run, 513 passed, 11 skipped, 2 failed, 2419.317 s | 545 run, 533 passed, 11 skipped, 1 failed, 1873.748 s |

The standalone daemon startup failure reproduced on HEAD and on the candidate. The test creates the configuration's parent but leaves its data directory absent. HEAD also fails the carried routing fixture that expects the r4 blanket live-content rejection. Owner r5 already gives the more specific malformed cluster hold. The candidate test pins that existing hold. The failed-start fixture on both versions refuses durable absence checking with `maintenance` before the mocked start. Creating that exact fixture directory makes the candidate call `pg_stop` once after the injected failed start. Separately, the lock regression exposed an exception-translation difference in the first implementation. The final runtime lease recheck again translates an untrusted acquisition to `forbidden/runtime_directory`, and the lock suite passes. The first in-place run also exposed a diagnostic regression from deriving fresh-target status before the restore-work boundary. The candidate derives that status inside the scoped restore function, and the original diagnostic test passes in the exact focused run. A draft snapshot omitted the tracked hostcheck symlink target and could not import ten requested modules. The comparison snapshot is rebuilt from a complete archive before overlaying changed paths.

The aggregate candidate has the exact delivered implementation hashes. Its test snapshot preceded the final additions for queued use, watchdog and maintenance, and test-job cleanup. Those additions ran in the separate 129-test selection. The aggregate's sole failure is the same failed-start fixture failure seen on HEAD. The 11 skips match in count. The identified stale owner-refusal assertion passes on the candidate. The comparison found no new failure in the affected PostgreSQL-backed suites.

The main selection is `tests.test_daemon tests.test_restore_assembly tests.test_archive_ops tests.test_backup tests.test_keys tests.test_deletion tests.test_replica tests.test_serving_exclusion_db tests.test_upgrade_matrix_db tests.test_migration_contract tests.test_upgrade_image tests.test_upgrade_source tests.test_restore tests.test_increment16c8f_db tests.test_gateb_routing`.

## Null envelope and variants

Examined fixtures exercise trusted owner reads and switch handling, real parser and adapter entry, supplied mount/namespace and enrollment classification, first-effect order, fixture restart-retirement retry and legacy PostgreSQL regression. Unexamined or unqualified areas are actual privileged topology, production systemd, reboot or power loss, an M-enrolled host, removal and close mechanism, release/copy disposition, deployment and throughput. An omitted or later guard earns credit only when the run reaches that boundary. The database suites also run timing and synthetic archive/capture traces. Their results exercise regression properties and support no throughput comparison under concurrent fixture runs. The verified variants comprise 45 distinct single-guard mutations plus HEAD and the selected B-4 candidate. There were eight recorded unmutated B-4 implementation checkpoints, including the delivered implementation, and further test-only oracle revisions. The intermediate checkpoints exercised changed lock, restore, registered-retry and nonce paths during debugging. The selected result follows contract order and legacy regression, with overlapping reruns counted as reruns. No alternate model, profile or numerical input was selected. No sub-agent was launched.

## Delivered file hashes

| File relative to the repository | SHA-256 |
|---|---|
| `src/upms/archive_ops.py` | `db17cd71304675e19117650521ea64c0613043f47d37694f61834ce85c56e248` |
| `src/upms/backup.py` | `51e7c04cb660873e07096542de76fe21ab651c892ec30882c20bea68a5c32e8b` |
| `src/upms/backup_worker.py` | `fb00988d9025d7ecc6d72528276d79412aa1bc3fd4a0fe52a0bfafa429b373f9` |
| `src/upms/cli.py` | `d66263c287dc3d2cb2d9deb016e16783c24dcdbc9b4ee989352537181b335086` |
| `src/upms/daemon.py` | `fbb2007898761af35f1d6daa57ccb12c6a1035bba545427c46aee8024a398dec` |
| `src/upms/deletion.py` | `a244bc554c65ad7901ac2db2af666fd3c9fa2e3fd96c31fae66d78e6e5033c03` |
| `src/upms/keys.py` | `086289ea372c4a6aadafeb03785ee1596047030213eed7dbcb67f50451842a62` |
| `src/upms/physical_restore.py` | `78494921d08e06bed352eb0b99ba682a32803b48ea88b6433c6510f9c20bee71` |
| `src/upms/purge.py` | `e7e5fe892a38aeea81e1c409634a2f155fc38cf808a7056cf70088b96821da13` |
| `src/upms/replica_backup.py` | `d193443a807c6da61036a6dd7fc5274dcdac441cc3e096a0e85e48f3e665e2e9` |
| `src/upms/restore_command.py` | `e88dc9b2cb0ccf9b1d044dbd8a27b24bc4cc9c32772561196b68971a341c8b7b` |
| `src/upms/upgrade.py` | `62eecdcb2698e71bc54daab2c050e30cc5a75de5259d9af9c990ef6a532f666f` |
| `src/upms/upgrade_capture.py` | `2bbd9dadb3ca74f121a333e23770671798ac4079e55e05857704b1c37ac79b0c` |
| `src/upms/worker.py` | `d37bf10d18ab8512c11c7caa4a8be8ae634be26d7a948cc880f18d75c3e756e6` |
| `tests/test_gateb_routing.py` | `00d4334ed2c6ae0fd3d8b17ae8852255884903fc5159a4e4efa7b358e41d0c64` |
| `tests/test_restore_assembly.py` | `14dd8999f135d963a0176dc7d90e69ede070e92b0423be98e637706ad4cb76a7` |
| `src/upms/gateb_entry.py` | `518dff16ba7e7a085a7ca736fe45d9a0ba106f6213c9d934057322dc037d5171` |
