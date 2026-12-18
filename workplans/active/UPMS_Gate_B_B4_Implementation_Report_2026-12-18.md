# UPMS Gate B B-4 routing implementation report

SSDP 7.2.1. Baseline `9d7729f`. Partial isolated exit evidence. R denotes the machine or isolated fixture root in installed paths and the repository root for source references. [Part 0 report](UPMS_Gate_B_B2_Implementation_Report_r2_2026-12-18.md)

## Possible SERIOUS CHALLENGEs

1. **The accepted existing-source enrollment path is blocked by the owner producer.** Ratified 0.42 §B2.6 uses an already admitted LUKS2 instance, §B1.6 binds PostgreSQL system identity and D1 r3 PREPARE requires verified stopped-source evidence. The D5 r2 M sequence requires AUTHORIZE, ENROLL, ACTIVATE and then real E23 PREPARE before any enabled allocation launch. The frozen owner `enroll()` invokes `first_scope()` for both AUTHORIZE and ACTIVATE ([owner producer](../../ops-draft/upms-luks.sh#L1563)). `check_setup_roots()` requires an empty live, stage and custody and checks that each inode is the one it created at setup. In the existing owner entry under a fixture root, adding only `PG_VERSION` to that exact live inode makes AUTHORIZE fail with `unaccounted setup role content or identity: live` while readiness, ledger and manifest remain identical. The existing PostgreSQL 16 status/system-ID helpers launch `pg_ctl` and `pg_controldata` with allocation access. 0.42 §B3.2 includes status tools in the gated child scope. Route the existing-source and first authorization scope to the D3 owner, and the measured stopped-source/identity producer to D4. Wiring ENROLL to a supplied digest or invoking the legacy status tools would bypass these preconditions. No model operation was found missing for the existing AUTHORIZATION or PREPARE decisions.
2. **The exact target at a socket-only entry lacks an independent binding.** 0.42 §B6.1 discovers the ledger by stable owner identity. R13 and `read_owner_records` supply the stable identity and ledger locator, while `Config` supplies separately configurable data and socket paths. D3 E10 needs independent endpoint and target proof with the source held. E19's directly invoked backup child has tenant, inherited descriptors and rclone configuration only. These identify neither the enrolled instance nor the PostgreSQL endpoint, and a valid alternative data path does not establish that an endpoint leads to a distinct instance ([backup child entry](../../src/upms/backup_worker.py#L223), [owner record parser](../../src/upms/gateb_owner_records.py#L168)). The ordinary adapter already requires an exact `Target` and measured allocation. Route the trusted binding across these entry boundaries to D3 and its wire/proof rule to D4. A caller-supplied flag or treating an unresolved endpoint as an inherited path would create a bypass.
3. **Purely public scratch observations do not prove the formatter directory is empty on the real setup.** Part 0 verified the exact `lost+found` classification on readable empty fixture directories. The owner recorder explicitly expects this directory to have no group/other access and remain root-owned on the real host. B-2's observation holds when the service account cannot read it. W44a's positive composition needs an authorized positive owner observation or a reviewed owner-format producer change. Route the proof and publication to D4 and the owner producer. W20 also has a coverage remainder at the frozen host boundary: `_verify_readiness` checks the owner's public metadata checksum field and currently measures the FS UUID via ioctl. It does not independently measure the feature bit in the current descriptor's filesystem. The owner qualifies it when formatting/opening, which is a different observation ([readiness reader](../../src/upms/gateb_host.py#L796)). D4 must settle which current witness suffices and B-0b owns changes to the reader.

## Routing ledger

The inherited test-restore branch now holds the endpoint cutover lock while checking ordinary launch and custody fences and entering the test job namespace. The pre-run sweep and work-root creation follow the check. The legacy test-job lock owns the isolated scratch lifetime after setup, so an otherwise lawful daemon restart can still observe active test custody. No new switch option is introduced. The shared B-1 routing composition remains held by the challenges above.

| D3 entry | First effect from D3 r4 | Gate placement and test or held route |
|---|---|---|
| E01 daemon startup, PG absent | Staging or test-job sweep if invoked first; otherwise the first PostgreSQL start. | Gate B entry placement held. |
| E02 daemon startup, PG already running | First sweep or attach/open of the running server, whichever the branch reaches first. | Gate B entry placement held. |
| E03 daemon startup retire/staging sweep | First scan used to drive cleanup, before any retire or stage deletion. | Gate B entry placement held. |
| E04 daemon startup test-job sweep | First test-job sweep or mutation in its job namespace. | Gate B entry placement held. |
| E05 daemon serving, reconnect/open after restore, watchdog and dispatch | First attach/reconnect, watchdog launch or dispatch that admits continued allocation use. | Gate B entry placement held. |
| E06 standalone worker launch, once and continuous | First worker Guard/open or spawn on either `once` or continuous path. | Gate B entry placement held. |
| E07 already-running ordinary and sweep lanes | First ordinary job admission or sweep dispatch on a running worker; recheck again when it reaches use. | Gate B entry placement held. |
| E08 archive in-place restore, target stopped | First staging sweep or temporary work directory in `_restore_work`, before kit unlock or target write. | Inherited check is already inside cutover before sweep, pinned by `test_ordinary_restore_refuses_a_pending_upgrade_before_sweeping`. Gate B placement held. |
| E09 archive in-place restore, target running | First staging sweep or temporary work, before live guard/archive or stop and before lease reacquisition. | Inherited check is already inside cutover before sweep, pinned by `test_ordinary_restore_refuses_a_pending_upgrade_before_sweeping`. Gate B placement held. |
| E10 archive distinct target (absent fresh target) | First `_restore_work` sweep or work-directory creation on the distinct target. Prove target non-aliasing and independent authority first. | Inherited check is already inside cutover before sweep, pinned by `test_ordinary_restore_refuses_a_pending_upgrade_before_sweeping`. Gate B placement held. |
| E11 test/scratch archive restore | First test work-root creation or job sweep in `_test_work`, before `_scratch`, temporary socket, restore or launch. | Inherited admission inside cutover before entering `_test_work`. `test_archive_test_restore_checks_maintenance_before_any_test_root_or_sweep` and the kill/retry test pin this. Gate B placement held. |
| E12 its internal pre-run and final sweep | First pre-run sweep or final cleanup unlink for the independently entered phase; never inherit authorization from the prior call. | Inherited admission inside cutover before entering `_test_work`. `test_archive_test_restore_checks_maintenance_before_any_test_root_or_sweep` and the kill/retry test pin this. Gate B placement held. |
| E13 physical corruption restore, existing stopped or fresh target | First shared-route staging sweep or work directory, before physical staging, bundle input or replacement. | Inherited check is already inside cutover before sweep, pinned by `test_ordinary_restore_refuses_a_pending_upgrade_before_sweeping`. Gate B placement held. |
| E14 physical node/site standby restore | First shared-route sweep or work directory, before replica/standby launch or copy. | Inherited check is already inside cutover before sweep, pinned by `test_ordinary_restore_refuses_a_pending_upgrade_before_sweeping`. Gate B placement held. |
| E15 invalid intake and ordinary image rejection | First work-directory or housekeeping call, even if intake later rejects format or branch. No image import from wrong intake. | Inherited check is already inside cutover before sweep, pinned by `test_ordinary_restore_refuses_a_pending_upgrade_before_sweeping`. Gate B placement held. |
| E16 restore-related service actions and physical/local copy cleanup | First DB open, guard archive, repair mutation or path cleanup, according to the exact handler. | Gate B entry placement held. |
| E17 archive explicit backup and retry/reconciliation | First canonical DB open, transfer/reader launch or local cleanup, whichever the archive branch actually reaches. | Gate B entry placement held. |
| E18 scheduled backup, retry, config or manual copy inventory refresh | First schedule dispatch, DB open or inventory scan that may publish, prune or retry. | Gate B entry placement held. |
| E19 backup transfer subprocess and physical/replica owner | First transfer setup at socketpair creation, direct child intake before any copy use, or replica launch/snapshot sweep on its owner branch. | Gate B entry placement held. |
| E20 daemon maintenance/service workers, scheduling and RPC | First maintenance dispatch, DB open, worker spawn or RPC effect. Recheck at actual use for queued work. | Gate B entry placement held. |
| E21 deletion and purge, immediate/scheduled/cancel/resume/completion | First delete/purge DB write, dispatch or copy-state mutation on each start, cancel, resume and completion path. | Gate B entry placement held. |
| E22 key rotate manual/due, destroy, wrapper cleanup and inventory | First key creation, rotation, destruction, wrapper unlink or state mutation, including due rotation and inventory reconciliation. | Gate B entry placement held. |
| E23 upgrade CLI, fresh attempt and validated initial enrollment | First exact enrolled or PREPARE append if that is the authorized route. No legacy sweep or child as prefix. PREPARE ends the fresh attempt action. | Gate B entry placement held. |
| E24 upgrade CLI prepared restart, retry/capture | First effect of the requested capture or retry, including any reset cleanup, READER prefix for a launch, child spawn or sink. Classify benign projections under their own narrow entries. | Gate B entry placement held. The registered `checked_intent` seam returns an adapter reconciliation, while the inherited seam yields a legacy launch record. |
| E25 upgrade CLI abandon-prepared | First rescission append or selected-original intent only after exact checks and gate classification of the whole transaction; refuse generic cleanup first. | Gate B entry placement held. |
| E26 upgrade STARTED/window/selection/release and scratch work | First effect per selected phase, including START intent, WRITE authorization, retirement removal/request, close-dependent projections or release append. Earlier gates do not qualify a later guard. | Gate B entry placement held. |
| E27 restore acknowledge-unproven | First authenticated acknowledgement RPC effect or its DB connection under affected scope. | Gate B entry placement held. |
| E28 restore attest-continuity | First DB access or continuity publication from the exact attestation request. | Gate B entry placement held. |
| E29 restore resolve and review | First DB access, copy/key mutation or owner-state action on resolve/review. | Gate B entry placement held. |
| E30 restore repair payloads and prepare-live RPC | First repair/prepare-live DB connection, key acceptance, guard publication or payload mutation. | Gate B entry placement held. |
| E31 backup status and inventory | First catalog DB open or inventory rescan with state-changing power; reporting cannot clear uncertain evidence. | Gate B entry placement held. |
| E32 backup kit/configuration, enable/disable and target changes | First KMS/signing key action, config change, retarget or disable marker. | Gate B entry placement held. |
| E33 direct target copy, expiry, fail/return/reconcile | First copy, expiry unlink or retry state change at the real destination. | Gate B entry placement held. |
| E34 restore subprocess launch via --restore-job | First CLI restore-child launch or preparatory job effect. Direct internal child entry verifies target and applies the same restore gates before work. | Direct daemon child reaches the inherited check before work-root creation, pinned by `test_direct_restore_job_refuses_maintenance_before_scratch_setup`. The Gate B CLI parent and child placements are held. |
| E35 owner setup/open/rekey/restore/teardown and tool refuses close/destroy | First privileged record or physical effect, including mount/key/intent, restore event, readiness withdrawal or teardown prefix. Use the owner sub-rows below. | Existing owner entry retained. Fixture tests pin the earlier-boot absence and enrollment boundaries below. |

| D3 owner or resumed branch | First effect | Gate placement and test or held route |
|---|---|---|
| E35 setup and fresh open | Provision, reserve, key or mount | Existing owner gate. Previous B-0b fixtures cover this branch. |
| E35 enrollment | Pending owner line | Existing owner first-scope check before publication, pinned by `test_existing_cluster_content_prevents_first_owner_authorization`. Actual supervisor enrollment route held. |
| E35 independent boot | Cancellation, withdrawal or first accounting | Existing owner boot-classification branch. Verified absence fixture below. |
| E35 rekey, retire, close or destroy | Withdrawal, intent or physical close | Existing owner refusal pinned by `test_G02_W12_E35_refused_and_deferred_rows_leave_owner_prefix`. Supervisor retirement classified at the adapter seam by `test_retirement_classifier_precedes_readiness_and_observation`. Actual supervisor placement held. |
| E35 restore | Withdrawal and exact OD-4 event/serial | Existing owner branch. Enrolled fixture and live evidence allocated separately. |
| E35 owner-first policy and supervisor-first projection | Scoped withdrawal or incident/receipt publication | Earlier owner and adapter branches retained. Dedicated S entry placement held. |
| E35 teardown, fresh or resumed | Fallback withdrawal, challenge or namespace effect | Existing owner gate and B-0b controls. Enrolled resumed credit reserved to E.b and successor. |
| Automatic adapter reconciliation | First attributed projection, append or cleanup | Existing adapter gate. Real-entry composition held. |
| Ledger-only retirement request | Request temporary or publication | Existing adapter refusal. Actual prefix deferred. |
| Durable completion, request removal or adoption | Acknowledgement, request unlink or successor effect | Existing adapter refusal. Actual prefix deferred. |
| Published retirement request | Withdrawal, request rewrite or close intent | Existing B-0b/B-1 classifiers. Exact enrolled prefix remains E.b or successor credit. |
| Durable close intent, usable mapping | Close retry, completion or successor | Existing B-0b close-precedence refusal. Installed enrolled control remains E.b. |
| Durable close intent, unmounted-but-mapped or absent without attribution | Mapper close, completion or cleanup | Existing B-0b refusal. B-0d and successor own the qualified mechanism and positive evidence. |
| Resumed open, incomplete mapping | Retry or namespace effect | Existing owner check. Genuine enrolled case allocated to the successor. |
| Resumed open, current boot and absent | Exact `abandoned-open` accounting | Existing B-0b owner branch. Genuine enrolled case remains L4/E2. |
| Resumed current/opening generation, earlier boot | Exact `restart` accounting on absence | Existing owner publisher, verified by `test_verified_absence_restart_record_survives_owner_retry`. Simulated earlier boot in the owner fixture. |
| Close-dependent successor | Reservation, publication, open or readiness | Existing gates. Genuine close provenance reserved to the successor. |
| Partial nonce | Temporary unlink | B-2 existing gate and Part 0 physical cuts. Composition held. |
| Readiness-absent §B7.2 | Exact disposition projection only | B-1 classifier. Real supervisor route and L4 two-boot witness remain open. |

## Allocated witnesses

| Witness | Test and credit | Remaining |
|---|---|---|
| W10a | Fixture owner entry refuses populated otherwise eligible start before first publication. Real fixture producer refusal. | Real supervisor ENROLL and E23, M activation. |
| W11 | `test_W11_missed_delayed_partial_and_wrong_mount` runs the B-0b reader and frozen B-1 ordinary API under the same fixture lifecycle with four mount/readiness cuts and a marker generation mismatch. Host inputs and the separate external ledger filesystem are supplied. | Production ordinary entries and M/L1/L4. |
| W12, E08–E15/E34 | Inherited command regression before sweeps and job setup. `test_killed_test_restore_retains_job_until_next_admitted_sweep` verifies the next real fixture run holds the abandoned job and then completes when maintenance is clear. | Real Gate B entry negatives for E01–E34, including the indirect E34 spawn. E35 owner branches remain earlier-stage evidence. |
| W19e, W41b and W44c | Part 0 lower caller or producer evidence only. | B-4 actual routing and further allocated genuine cases. |
| W20 | `test_W20_topology_at_host_and_adapter_boundary` faults mapper number/name/UUID, slave cardinality and identity, loop backing, mount device/root/target/format, second mount and submount, source type/number, visible mount and filesystem UUID. It also changes the owner feature flag. Host observation and adapter boundary credit on supplied topology inputs. | Actual entry, independent current feature measurement and inode-generation mismatch at the ordinary consumer. |
| G02 and retirement start | `test_retirement_classifier_precedes_readiness_and_observation` checks B-1 ordinary and explicit-plan refusal before its observer, and confirms readiness survives. The inherited test fixtures exercise the work-root and sweep order. | Real enrolled retirement start and other whole-entry R12 refusals reserved or held. |
| Restart accounting | `test_verified_absence_restart_record_survives_owner_retry` reads the retired generation identity and reason, verifies next ordinal and observes the same manifest/serial/readiness on next run with no close. Actual fixture owner records, supplied reboot and mapping observations. | Genuine two-boot L4. |
| W04 and W30–W34, W47, G03 | Existing stage credit retained at the named earlier boundaries. | D4 places the physical retirement/close/publication cuts in B-4 retirement and its successor rows, distinct from B-4 routing. |

## Mutation checks

All 19 variants failed their targeted assertions on scratch copies outside R. R01–R04 test the inherited production restore gate and serialization. R05–R19 are existing adapter and host-rule characterization, with no credit for production placements held above.

| ID | Single changed guard or order |
|---|---|
| R01 | Remove scratch admission. |
| R02 | Move scratch admission after work-root creation and sweep. |
| R03 | Move ordinary restore admission after staging sweep. |
| R04 | Remove the scratch setup cutover exclusion. |
| R05 | Remove the retirement transaction from the adapter gate. |
| R06 | Accept an unproved readiness sample at the adapter. |
| R07–R12 | Remove the respective mapper device, name, UUID, unique slave, matching slave and loop-backing guards. |
| R13–R17 | Remove the respective mount root, second mount, source type, visible mount and filesystem UUID guards. |
| R18–R19 | Remove the marker-generation and owner metadata feature checks. |

## Test results and HEAD comparison

All executed selections used `nice -n 19 python -m tests`. The PostgreSQL selections used the locally available PostgreSQL 16.15 binaries with throwaway clusters and Unix sockets.

| Selection | HEAD | Final working tree |
|---|---|---|
| `tests.test_restore_assembly` | 39 passed, 2 skipped | 41 passed, 2 skipped |
| `tests.test_migration_contract` | 44 passed | 44 passed |
| `tests.test_daemon` | 33 passed, 1 failed | 33 passed, 1 failed |
| Focused B-4 host, owner and restore selection | — | 76 passed. The direct daemon child case also passed after isolating its process dump-setting call in the test. |

Shared restore cases had identical outcomes. The test that previously permitted test restore under a pending journal was replaced with refusal and cleared-fence controls. The direct child and kill/retry cases account for the two additional passing tests. Both restore-assembly runs skipped the same two reference-tokenizer cases. Both daemon runs failed only `FailedStart.test_a_failed_start_is_followed_by_a_stop`, where the fixture is refused as maintenance before its injected PostgreSQL start. The migration-contract selections completed with identical results. The ancillary comparison passed five `test_increment16c5_db` cases on each tree and was stopped at the same sixth case after the primary modules completed. The two runs each skipped the 17 `test_increment11e_db` cases that require local E5 files. Later ancillary modules in that combined command have no result.

Two restore lock lifetimes were evaluated against the same PostgreSQL fixture. The first held cutover through scratch replay and failed the test that restarts the daemon while a scratch job is paused. The delivered version releases cutover after admission and job setup and passed that test. The scratch baseline initially needed the tracked host-check tool included alongside its package symlink. That import-only attempt earned no credit. A trial discovery command selected imported baseline fixture classes and was stopped. The reported owner and host evidence comes from the named focused selection. One initial mutant insertion had invalid indentation and earned no credit. The first source-node-type mutant survived when the test also changed the device number. The revised test varies those facts independently and killed the mutant on rerun.

This evidence covers inherited restore entry order and real fixture PostgreSQL behavior, the reader-to-adapter boundary using supplied device and mount facts, early retirement classification and actual fixture owner writes using supplied boot/mapping observations. It does not qualify the full model, live or enrolled production paths, real boot or power loss, trusted owner/endpoint binding, or the successor copy/retirement producers. The B-4 exit remains open.

## SHA-256

| Path relative to R | SHA-256 |
|---|---|
| `src/upms/restore_command.py` | `d0549b8111191a42ebcc8d5e190b29c13291f6a2e62fa9e946a91e81cf375e32` |
| `tests/test_restore_assembly.py` | `d481fd8b0dbf5df646115d8ba4da0b8464c95faa5d542097a33a997a5df9b3b1` |
| `tests/test_gateb_routing.py` | `b2aa1be673aa7732486fd6c6948cc118906c356685c6e4be77bd95e4db2919ff` |
| `workplans/active/UPMS_Gate_B_B2_Implementation_Report_r2_2026-12-18.md` | `ea8b61a2acc21746a1757c19f0113fbd3dac57697129bf6f5172428d48f902bd` |
| `workplans/active/UPMS_Gate_B_B0c_D3_Entry_Matrix_r4_2026-12-18.md` | `ae80e738a2018afb5e4fe2420094e1eb86c47673cbf8862587170afc842c040e` |
| `src/upms/gateb_adapter.py` | `31a0beb59cb639893eaa11b24821d0b1e69f3a701a7167eee9f748ca7d66c4c8` |
| `src/upms/gateb_host.py` | `9a29cc6b7f33efb33c83f012453a6230bd4cdcd83629aabe9ebff01cdebbe46b` |
| `src/upms/gateb_protocol.py` | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `tests/test_gateb_protocol.py` | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |
| `ops-draft/upms-luks.sh` | `a04634359995ff34f6477dadd99a84d9af089b0b1639ad72938e4b49fc7a3c9f` |
| `workplans/active/UPMS_Gate_B_B0c_D1_Operation_Contracts_r3_2026-12-18.md` | `9444d361ceb4ce799695aa8193d06856703358ac8668140e598998ecad053f3a` |
| `workplans/active/UPMS_Gate_B_B0c_D2_Owner_Producers_r2_2026-12-18.md` | `8743d3a9d8165d7a42464d49b0463ace888e54c9dba635be9ed96517bc9e5e12` |
| `workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r3_2026-12-18.md` | `3c947cf66ac6414c5753ebecdda9a14f5613863e31959ab1cd2cf879a8a9d5ae` |
| `workplans/active/UPMS_Gate_B_B0c_D5_Reachability_r2_2026-12-18.md` | `023cbc2a9a91811bd4a81f2cd697944de7ec8be461976fcd1566e99c71516847` |
| `workplans/active/UPMS_Gate_B_B0c_D6_Lock_Descriptor_Lifetimes_r2_2026-12-18.md` | `37eaf939171d851f57bc89928d755d2b764493c0539fd998380446cfe6913014` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r3_2026-12-18.md` | `bc336abbe9476270a8791cf525078041d8cb339a466ab67a1077a161b35cfc1c` |
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r6_2026-12-18.md` | `0ded9d56ca201496ffd905a4f3bcaede6dfb5d1f7eb8818f69e76b539739e933` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md` | `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Allocations_0_28_2026-12-17.md` | `c16eb4dcb3068302ddf0d37e93b38f7758ab67dc157dc316da60cd7af7a24dfd` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md` | `cb24d4f9360701151409d53a5530a97a5e45c9dbf2091485d1552255efba7fdc` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md` | `25520f52d27ec4102cc6c38f3824d9b08982664c974f8b523248c6da8a7573f8` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
