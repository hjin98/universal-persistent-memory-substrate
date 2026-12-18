# UPMS Gate B · B-4 routing implementation report r3

**Date** 18 December 2026  
**Protocol** SSDP 7.2.1  
**Candidate** Uncommitted changes over `dec036daafacd01d95f90d7ef750aceea68d72b9`, branch `upms-increment-16c-merged` in `R/.dev/wt16m`. Paths in the tables are relative to that worktree.  
**Disposition** Resolution A under delegated decision D-147. This package is for the B-4 exit review. The bound Claude review records B-0b owner tool r6 as PASS.

## Bound inputs and delivered files

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B0b_R6_and_B4_R2_Claude_Review_2026-12-18.md` | `dd7cc0c5cd239a611f5f1bc1ac4900483d2f5d401885a70eb63c7fa52677c169` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md` | `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md` | `cb24d4f9360701151409d53a5530a97a5e45c9dbf2091485d1552255efba7fdc` |
| `workplans/active/UPMS_Gate_B_B0c_D6_Lock_Descriptor_Lifetimes_r2_2026-12-18.md` | `37eaf939171d851f57bc89928d755d2b764493c0539fd998380446cfe6913014` |
| `src/upms/archive_ops.py` | `52f0958b339234057f513035d2f3701f911a6e967ad70561e5e21d840a70c502` |
| `src/upms/cli.py` | `45943d0e37dd3953c54c2d98339a873b8e1b3a0a31b20aa196ad1d3ae78c1d4e` |
| `src/upms/daemon.py` | `6d5f4e715123a6c260814048fa88e00fc7b1fdb98eaf3b3d66eb5edb870d1349` |
| `src/upms/gateb_entry.py` | `e499f85f81f84bc54d2fee53f4da2215e0a508147a018d86abd971af11d69e04` |
| `src/upms/physical_restore.py` | `e75af92d8b5fe47478e2b8fcd539519c3a70b8e1977fae7ddc02d533270b102c` |
| `src/upms/restore_command.py` | `55cc2e000f6e8afd22e471afc6f1d352e3aeaaf8bfbdad2aa25fb3e8541b7dbd` |
| `src/upms/upgrade.py` | `d574ef424b15dfd727e5647bb87fc28e966bb05df975a4d400605aeb21adefe4` |
| `tests/test_gateb_routing.py` | `fa9e14167c3f82694f02bb5e106f2c8b5dbf9fe5d9b88736430d7f89a7838f31` |

## Repairs

All named oracles below are methods of `tests.test_gateb_routing.ProductionRouting`.

| Finding | Closing evidence | Oracle |
|---|---|---|
| F-1 | Enrolled startup retains its original `.cutover` and `.lease` acquisitions through serving. Daemon-owned threads and nested admissions carry those exact objects while acquiring fresh S lifecycle observations at use. This covers dispatch, hello, the owner-notice read after hello, the watchdog, worker startup, restore reopen, the maintenance ticks, and archive and path-only guards. The enrolled fixture compares acquisition object identity at every inventory call, exercises an E07 lane within the held endpoint scope, and verifies release at exit. The expired-token negative first proves the same objects admit while held. RPC-only CLI routes reach the receiving daemon. Enrolled direct upgrade, restore parent and child, and init compete for both tokens non-blocking. An enrolled init with a missing runtime directory holds before creating it. E10's enrolled-host, distinct-target child retains both acquisitions through work. | `test_W12_E05_E07_E20_enrolled_serving_reuses_startup_acquisitions`, `test_RPC_only_cli_uses_daemon_admission`, `test_W12_direct_enrolled_processes_take_both_endpoint_locks`, `test_W12_enrolled_ordinary_requires_held_tokens_and_exact_live_directory`, `test_W12_E10_busy_distinct_endpoint_refuses_before_sweep_and_stop` |
| F-2 | The enrolled startup S route lasts through attach and bind, then closes before serving. Legacy classification releases its original S route immediately. The status probe, sweeps and attach take fresh S acquisitions at use. A non-blocking O exclusive acquisition succeeds on both serving controls between operations, fails inside admitted dispatch, and succeeds after dispatch. Legacy serving releases cutover and retains the runtime lease. | `test_W12_legacy_daemon_lifecycle_is_held_only_during_use`, `test_W12_E05_E07_E20_enrolled_serving_reuses_startup_acquisitions` |
| F-3 | Shutdown sets closing and cancellation and aborts an existing transfer before the final archive thread admits LAUNCH. That gate precedes writer construction, the backup-configuration read and `writer.run()`. Timeout bookkeeping that opens the archive catalog has its own gate. Both lifecycle acquisitions are non-blocking so an O holder cannot extend the shutdown window through either admission. Refusal preserves the abort and closing state and prevents the writer and timeout-bookkeeping calls. | `test_W12_refused_final_archive_still_closes_and_aborts` |
| F-4 | A refused disk tick logs `disk_refresh_retry`, waits for the normal interval and checks admission again. The first tick leaves disk refresh untouched. The next admitted tick refreshes once. | `test_W12_disk_monitor_retries_until_admitted` |
| F-5 | Kept the late `_run_archive` check. The witness reaches its busy branch with an absent target directory and a real conflicting runtime lease. The distinct-target hold precedes `_stop_live`. The earlier E10 oracle also checks exclusion before sweeps, continued ownership through work and revalidation of both lock paths at restore use. | `test_W12_E10_archive_busy_fresh_target_holds_before_stop_live`, `test_W12_E10_busy_distinct_endpoint_refuses_before_sweep_and_stop` |
| F-6 | The control enters with real tokens and the supplied live directory, then points PGDATA to `stage` on the same measured instance filesystem. The latter case holds with `target_allocation_unproved`. | `test_W12_enrolled_ordinary_requires_held_tokens_and_exact_live_directory` |
| F-7 | The absent PID file returns false. A stale PID, socket mismatch, cwd mismatch and a symlinked PID file each hold. A fixture process with matching PID, cwd, socket and PGDATA lines returns true. | `test_enrolled_postmaster_requires_pidfile_socket_and_cwd` |
| F-8 | A fixture retirement-request namespace contains a `.tsv`. An enrolled ordinary admission with held endpoint tokens returns `protected_transaction_held_by_b0d` before entering its effect. The request and marker, manifest and ledger bytes survive the refusal. | `test_W12_retirement_request_holds_before_ordinary_effect` |
| F-9 | The production PGDATA-to-live binding is an M predecessor owned by M's D4 integration. B-5a owns readiness-absent §B7.2 composition as an E.b predecessor. The genuine two-boot trajectory belongs to L4. | Stage assignments below. F-6 is the supplied layout control. |

**D6 note for the next revision.** An enrolled serving daemon holds `.cutover` and `.lease` for its serving life. Initial enrolled startup, enrolled upgrade and enrolled direct restore/init classify under S before attempting cutover and then lease. Endpoint attempts in these paths are non-blocking. Serving takes fresh S acquisitions while retaining both endpoint tokens. The legacy startup status/sweeps and running restore retain their established endpoint ordering. The legacy blocking lease reacquisition happens only after the stop step, with cutover held. Shared S acquisitions are compatible, the competing direct enrolled endpoint attempts refuse immediately, and the owner lifecycle path does not queue on these endpoint locks. An O holder can acquire the lifecycle lock between daemon uses. The fixture verifies the idle/in-flight distinction and endpoint contention.

**D3 routing note.** E11 uses LAUNCH before the test-job root and sweep because the test restore starts scratch PostgreSQL. The distinct E10 control uses its own endpoint, proves idle paths and holds both endpoint acquisitions through the child work. The r2 refusal before `_stop_live` remains in place for the late busy observation. The same held lease is used by the archive and physical restore paths.

## Mutation evidence

Each row is a single source change in a disposable copy. The intact candidate runs the named oracle. A kill records the failed assertion or first-effect sentinel. The review's B-4 table has four survivors, B2, B5, B10 and B11. Owner-tool mutants were outside this revision.

| Mutant | Change | Killing observation | Result |
|---|---|---|---|
| B2 | Omit the late E10 pre-stop check | Busy archive fixture reaches the `_stop_live` sentinel | Killed |
| B5 | Omit the PGDATA/live inode comparison | Same-filesystem `stage` reaches the ordinary effect sentinel | Killed |
| B10 | Force `_enrolled_postmaster` true | PID-file absence returns true | Killed |
| B11 | Ignore planted retirement requests | Ordinary admission reaches the effect sentinel | Killed |
| R3-01 | Close daemon cutover before running the instance | Enrolled attach loses namespace exclusion | Killed |
| R3-02 | Omit the daemon endpoint scope | Nested enrolled attach refuses | Killed |
| R3-03 | Start daemon threads without the endpoint scope | Threaded status dispatch holds on namespace exclusion | Killed |
| R3-04 | Omit endpoint propagation to a path-only nested guard | Archive-staging path check refuses during attach | Killed |
| R3-05 | Reinstate CLI-side ordinary admission | Status trips the local-admission sentinel | Killed |
| R3-06 | Acquire the direct lease before cutover | Busy-lease trace violates required acquisition order | Killed |
| R3-07 | Omit cutover from direct acquisition | Busy-lease trace lacks cutover | Killed |
| R3-08 | Omit the lease from direct acquisition | Busy enrolled direct entry returns the wrong refusal | Killed |
| R3-09 | Keep startup S through serving | Enrolled idle O fails to acquire | Killed |
| R3-10 | Keep the original legacy S route past classification | O fails to acquire at the first legacy endpoint attempt | Killed |
| R3-11 | Gate all of orderly shutdown | LAUNCH refusal escapes before cancellation | Killed |
| R3-12 | Omit final-archive admission | Final thread reaches writer construction without admission | Killed |
| R3-13 | Classify final archive as IN_PROCESS | Writer is constructed under valid enrolled endpoint tokens | Killed |
| R3-14 | Omit timeout-bookkeeping admission | Timeout effect sentinel is reached | Killed |
| R3-15 | Exit disk monitor on first refusal | No refresh after admission returns | Killed |
| R3-16 | Omit disk admission | Refresh occurs on the refused tick | Killed |
| R3-17 | Omit the hello-notice read's recheck | Owner DB snapshot opens after the switch closes | Killed |
| R3-18 | Acquire a second restore lease instead of reusing the held one | The distinct-target control refuses its own lease | Killed |
| R3-19 | Omit endpoint identity revalidation at restore lease use | Substituted lock pathname goes undetected | Killed |
| R3-20 | Omit the direct distinct-target idle check | Busy socket path reaches restore work | Killed |
| R3-21 | Omit endpoint context from the final archive thread | The final gate sees no endpoint acquisition objects | Killed |
| R3-22 | Create endpoint locks for a missing init runtime directory | Refused init leaves a runtime directory behind | Killed |
| R3-23 | Follow a symlinked postmaster PID file | The symlinked matching file is accepted | Killed |
| R3-24 | Ignore the postmaster socket line | The wrong socket reaches attach classification | Killed |
| R3-25 | Ignore the postmaster cwd | Stale or wrong-cwd PID is accepted | Killed |
| R3-26 | Block on lifecycle acquisition in the final archive | Active O keeps the final worker waiting until the timeout path refuses | Killed |
| R3-27 | Block on lifecycle acquisition in timeout bookkeeping | Zero-budget shutdown waits behind active O | Killed |
| R3-28 | Ignore the caller's non-blocking lifecycle request | The held-O shutdown control exceeds its wait budget | Killed |

## Test results

The final selections use `nice -n 19 python -m tests` with Python 3.12.16 and PostgreSQL 16.15 from `R/.dev/env`. PostgreSQL runs in temporary fixture directories over Unix sockets. The regression harness binds the Gate B path reader and the host checker to a scratch host root. `ProcessFixture` inherits that binding through its test-site hook. The isolated Python init regression loads the same binding through its explicit child entry. A scratch-relative fallback supplies the root to the transfer child, which strips most environment variables. During the preliminary aggregate, the standard read-only host checker ran with its default host root and the transfer child's sanitized environment could fall back to default Gate B path probes. I stopped the aggregate, fixed child fixture propagation and excluded that run from the final totals. The owner tool ran through the inherited fixture-root tests only.

| Selection | Result |
|---|---|
| `tests.test_gateb_routing tests.test_gateb_lock` | 44 passed, 41.361 s. |
| `tests.test_restore_assembly` | 44 passed, 354.594 s. Both reference-tokenizer cases ran. |
| `tests.test_daemon tests.test_archive_ops tests.test_upgrade_matrix_db tests.test_increment16b.CliAndResources` | 85 run, 84 passed, 1 pre-existing failure, 98.144 s. All four E5 upgrade fixture paths ran with the pinned local assets. |
| Base `tests.test_daemon.FailedStart` | 1 run, same failure as r3. |

The three final selections ran 173 tests, with 172 passes and one failure. The sole compatibility failure, `test_a_failed_start_is_followed_by_a_stop`, uses an absent data directory. The older launch-record check refuses `schema_unsupported/maintenance` before the injected `pg_start` error, so the expected exception is never raised. The same refusal and assertion reproduced on the exact r2 base under the same harness. The real init and daemon socket regression ran in the compatibility selection. The final fixture configuration uses local E5 and reference-tokenizer files whose digests match the shipped pins.

## Exit evidence and stage ownership

| Stage | Coverage and remaining evidence |
|---|---|
| B-4 routing | R3 supplies the F-1–F-9 deltas for the isolated exit, with supplied enrollment at classifier credit under candidate 14. E02 attaches with the supplied verified existing-server classification. Post-start E05, E07 and E20 reach their admitted use. The E07 fixture calls the actual lane inside the scoped daemon acquisitions, using synthetic scheduling and job effects. A separate worker process has no access to that in-process scope and E06 continues to hold new enrolled worker launch. W11 and W20 ordinary-entry topology checks, W12 early refusals, W10 enrollment wiring, the E10 idle/fresh controls and the protected retirement hold are covered by the routing selection. The cross-family exit decision remains with the reviewer. |
| B-5a and E.b | B-5a owns the readiness-absent §B7.2 production composition required by E.b. The current production reader still needs ready pins. E.b owns the supplied-record installed witness, including the positive exact projection and negative omitted or conflicting evidence. B-5a also owns its separately allocated first-write producer and pre-launch cuts. |
| M | M's D4 integration must establish the production PGDATA-to-pinned-live layout before composing real enrolled ordinary entry. The supplied same-device control shows why device classification is insufficient. Real joint enrollment and FIRST recheck, actual enrolled negatives for every D3 entry, both actor orders, withdrawal across handoff, real rollback composition, lawful durable E23 PREPARE/settle and the W12 settled-prepared INVENTORY control remain M evidence. E23 here still follows the authorized stopped-source refusal without a PostgreSQL control child. |
| E.a, L0–L2 and L4 | E.a owns the installed switch-closed matrix and E owns the installed boot controls. L0–L2 own their authorized live qualification. L4 owns the genuine two-boot §B7.2 projection, reboot-dependent restart accounting and the prepared-route W19/W20 checks. |
| B-0d and successor | B-0d owns the child launch, close, last-use and cross-process mechanism. B-5b/L3 owns actual capture and the independent distinct-target positive while the source remains held. Protected retirement, measured removal, durable request, close/completion and successor adoption remain at B-4 retirement, M2/E2 and the allocated live rows. |

## Required statements

**Material findings.** The r2 post-start namespace hold and the process-lifetime S lock were local B-4 composition defects. R3 gives a supplied-state positive for E05/E07/E20 and shows S exclusion during use with owner acquisition between uses. E05's optional host-notice query needed its own use guard after hello. A blocking timeout-bookkeeping admission could extend the shutdown window while O held exclusion. The final archive and timeout admissions now use non-blocking S attempts. F-6 demonstrates that two directories on the same filesystem still require an identity check, and M must supply the actual layout. The preliminary host-checker root issue and pre-existing failed-start fixture are recorded above. No SERIOUS CHALLENGE was identified. No sub-agent was launched. The tools were the shell, Python, the repository test launcher and disposable mutation copies.

**Realized results and null envelope.** I produced and reviewed realized fixture test and mutation results and prepared evidence for the B-4 isolated exit decision. The envelope covers the bound implementation, the exact refusal and positive controls named here, real endpoint and lifecycle flocks on fixture paths, synthetic owner and mount observations, and the exercised legacy PostgreSQL process paths. It excludes genuine mounted/enrolled integration, installed boot or owner-policy histories, an enrolled standalone worker or launch, reboot/power-loss behavior, actual teardown and retirement, production retrieval behavior beyond the named local E5 and tokenizer controls, throughput, and the protocol suite. The named downstream stages carry their allocated observations.

**Variants.** I evaluated three successive unmutated r3 implementation checkpoints, including the delivered implementation. I selected the final checkpoint to preserve per-use startup and hello-notice gating, revalidate the held restore locks, and keep shutdown admission within its lifecycle wait budget. I corrected the legacy lock test's probe after it attempted a second owner acquisition inside its own owner hold and tightened the shutdown mutation oracles. The exact r2 base supplied one separate failed-start regression comparison. I evaluated 32 single-change mutants, four review survivors and 28 additional routing, lock lifetime, shutdown, disk, restore and PID-file mutants. Repeat executions of the same mutations are reruns. The four fixture input configurations used neither asset, the tokenizer alone, E5 alone, and both pinned local assets. The asset-enabled runs were selected to execute the earlier skips. No model or numerical parameters were selected, and no held-out dataset was available.
