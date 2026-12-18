# UPMS Gate B: B-4 routing r3, Claude cross-family delta review

**Date** 18 December 2026 · **Protocol** SSDP 7.2.1 (no task or workplan assigns another `protocol_version`) · **Reviewer** Claude agent (cross-family) · **Author under review** GPT-6.2 Sol (Codex)
**Base** `dec036daafacd01d95f90d7ef750aceea68d72b9`. The candidate is the uncommitted working tree of the worktree `R/.dev/wt16m` (branch `upms-increment-16c-merged`). R is the repository root. Paths without a prefix are relative to that worktree. Line numbers are those of the candidate files hashed below.

## Bound inputs

I computed every hash from the files as they stood during this review. The ten delivered-file hashes match the r3 report.

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B4_Implementation_Report_r3_2026-12-18.md` (under review) | `27f87cbd3fd31a286508b574682415137ad310e89044f3af3f008b8ac4610087` |
| `workplans/active/UPMS_Gate_B_B0b_R6_and_B4_R2_Claude_Review_2026-12-18.md` (review being repaired) | `dd7cc0c5cd239a611f5f1bc1ac4900483d2f5d401885a70eb63c7fa52677c169` |
| `R/.dev/runs/s16cb4c/brief.md` (Codex brief) | `3f82cc90f3bfe5e80a48334538ac45ee3ea0b02b6bc25c7bad485ba19eabd79c` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md` (binding workplan) | `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4` |
| `workplans/active/UPMS_Gate_B_B0c_D3_Entry_Matrix_r4_2026-12-18.md` | `ae80e738a2018afb5e4fe2420094e1eb86c47673cbf8862587170afc842c040e` |
| `workplans/active/UPMS_Gate_B_B0c_D6_Lock_Descriptor_Lifetimes_r2_2026-12-18.md` | `37eaf939171d851f57bc89928d755d2b764493c0539fd998380446cfe6913014` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md` | `cb24d4f9360701151409d53a5530a97a5e45c9dbf2091485d1552255efba7fdc` |
| `src/upms/archive_ops.py` | `52f0958b339234057f513035d2f3701f911a6e967ad70561e5e21d840a70c502` |
| `src/upms/cli.py` | `45943d0e37dd3953c54c2d98339a873b8e1b3a0a31b20aa196ad1d3ae78c1d4e` |
| `src/upms/daemon.py` | `6d5f4e715123a6c260814048fa88e00fc7b1fdb98eaf3b3d66eb5edb870d1349` |
| `src/upms/gateb_entry.py` | `e499f85f81f84bc54d2fee53f4da2215e0a508147a018d86abd971af11d69e04` |
| `src/upms/physical_restore.py` | `e75af92d8b5fe47478e2b8fcd539519c3a70b8e1977fae7ddc02d533270b102c` |
| `src/upms/restore_command.py` | `55cc2e000f6e8afd22e471afc6f1d352e3aeaaf8bfbdad2aa25fb3e8541b7dbd` |
| `src/upms/upgrade.py` | `d574ef424b15dfd727e5647bb87fc28e966bb05df975a4d400605aeb21adefe4` |
| `tests/test_gateb_routing.py` | `fa9e14167c3f82694f02bb5e106f2c8b5dbf9fe5d9b88736430d7f89a7838f31` |
| `src/upms/gateb_protocol.py` (frozen, unchanged) | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `tests/test_gateb_protocol.py` (frozen, unchanged) | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |

Frozen files: `git diff --stat dec036d` is empty for `gateb_protocol`, `gateb_lock`, `gateb_host`, `gateb_adapter`, `gateb_ledger`, `gateb_owner_records`, `gateb_nonce`, `gateb_recovery`, their tests, `tests/test_gateb_owner.py` and `ops-draft/`. The only changed files are the seven source files, the routing test and the new report.

## Verdict

| Subject | Verdict |
|---|---|
| **B-4 r3 (routing repairs)** | **PASS with repairs.** F-1 to F-9 are closed as the prior review asked. Each has a test that fails when the repair is removed. The four prior survivors (B2, B5, B10, B11) are now killed. 29 of my 31 new mutants were killed. One survivor is equivalent, because B-2 checks the same thing. The other shows a test gap: nothing tests the daemon's own `.cutover`-then-`.lease` order. Three Minor repairs are listed below. None of them reopens D3. |
| **B-4 exit under candidate 14** | **Met.** The positive half that F-1 blocked is now shown. With supplied enrollment, the daemon's own tokens admit E02, E05 dispatch, hello, the watchdog and the maintenance ticks, E20 `start_workers` and `restore_opened`, and the E07 lane body. Tokens that are not held are refused. Direct processes refuse while a daemon serves. Between uses, the owner can take `O`. The repairs below are a diff check, not a re-review. They should land before M begins. |

## SERIOUS CHALLENGE

**None.** Resolution (A) turned out to be realizable inside current authority. No B-2 change and no text erratum were needed. I found no contradiction between the bound texts and the delivered composition.

## Findings

### Major

None.

### Minor (required repairs)

| ID | Where | Finding | Required repair |
|---|---|---|---|
| **F-1** | `src/upms/daemon.py:2617–2619`; `tests/test_gateb_routing.py` (E05/E07/E20 test) | **The daemon's own endpoint order is untested.** My mutant C11 swaps the daemon's `.cutover` and `.lease` acquisitions in `main`, and it survives the routing module. D6 r2's endpoint row and resolution (A) both require `.cutover` before `.lease`. The direct-process test (R3-06, my C10) checks only `endpoint_acquisitions`, not `daemon.main`. | In `test_W12_E05_E07_E20_enrolled_serving_reuses_startup_acquisitions` (or a sibling), wrap `daemon.runtime_acquisition` as the direct test does. Assert that `daemon.main` asks for `[".cutover", ".lease"]` in that order on the enrolled branch, and that the legacy branch does the same. Re-run C11; it must be killed. |
| **F-2** | `src/upms/upgrade.py:460–464`; `tests/test_gateb_routing.py:577, 718–723` | **The enrolled upgrade path now uses a different refusal from the upgrade contract.** r2 mapped a busy endpoint to `unsupported_in_slice` with `instance_busy`, as `upgrade.py:7`, `take_upgrade_lease` (`:450–455`), the migration contract and `tests/test_migration_contract.py` expect. r3 lets `restore_incomplete` with `instance_running` through for `upgrade`, `upgrade --enroll`, `--reconcile-gate-b` and `--abandon-prepared` on an enrolled target. So the same "a daemon is serving" condition now refuses with two different codes, depending on enrollment. The prior review's wording ("refuse `instance_running`") was loose and invited this. It was meant for restore and init. | In `_gate_b_upgrade`, catch `UpmsError` with reason `instance_running` and raise `_refuse("instance_busy")`, as r2 did. Change the two routing-test expectations for `upgrade.upgrade(cfg)` to `instance_busy`. Restore and init keep `instance_running`. |
| **F-3** | Test harness, not committed (see "Harness and host root" below) | **Only an uncommitted scratch hook kept the regression evidence on fixture roots.** The committed suite still reaches the real host's Gate B paths. | Commit a test-only binding, for example a site directory beside `tests/tap_site` that `ProcessFixture.child_env` and the in-process fixtures load. It should bind `gateb_entry._paths`, the host checker's root and the retirement-request home to a per-run scratch root. Add a sentinel test that fails if any test stats or opens anything under `/run/upms-luks`, `/etc/upms-luks.d` or `/mnt/upms`; the probe below is a template. Until that lands, record in the B-4 report that the PostgreSQL-backed totals were obtained under an uncommitted harness. **Deadline:** before M, and before anyone runs the suite on a host where the owner tool is installed. This does not block the B-4 exit, because the exit evidence is `tests.test_gateb_routing`, and that module binds its own fixture root (`tests/test_gateb_routing.py:270, 299`). |

### Notes (no repair required at B-4)

- **N-1: lock order.** I checked it. Codex made the enrolled daemon's startup S → `.cutover` → `.lease`, the same as restore and upgrade.
  - While serving, the daemon holds both endpoint tokens and takes S at each use. That is endpoint-then-S, the reverse order. It is still deadlock-free:
    - every endpoint attempt is non-blocking, except legacy restore's lease wait after `_stop_live`;
    - that wait happens while restore holds S;
    - S never waits on S;
    - the `O` holder never waits on an endpoint lock;
    - Linux `flock` grants a shared request while an exclusive request is only waiting.
  - The legacy daemon takes endpoint then S for its status probe, sweeps and attach, with the same argument. The report's D6 note states this correctly. Write one global order into D6 at its next revision, as N-1 of the prior review asked.
- **N-2: two non-blocking S admissions.** Only two admissions are non-blocking: final archive (`archive_ops.py:413`) and timeout bookkeeping (`archive_ops.py:438`). An S–S conflict cannot happen, so they refuse only while `O` is held.
  - This is sound: it bounds shutdown, and on an enrolled target every LAUNCH is held by B-0d anyway.
  - It cannot refuse ordinary work: dispatch, hello, the watchdog and the ticks all still block on S.
  - Two side effects:
    - On a legacy host where the owner tool is installed, a shutdown that happens during an owner action skips the final archive and its timeout record. That is a small change in non-Gate-B behavior. The next start's reconciliation covers it.
    - The refusal reads `target_allocation_unproved`, because `gateb_entry.py:337` maps `BlockingIOError` to that reason. A distinct reason, such as `lifecycle_lock_busy`, would be clearer. Optional.
- **N-3: per-use S and the owner.** A blocking S at every use means an `O` holder delays every RPC rather than refusing it. With many short S uses that overlap, a blocking `O` could in principle wait a long time, because `flock` has no writer priority. No change is needed now. Watch for it at L0–L2.
- **N-4: E07 positive is in-daemon only.** The E07 positive runs `worker._serve_lane` inside the daemon's endpoint scope. In production, lanes run in the separate `upms-worker` process, which cannot present the daemon's tokens. So on an enrolled target a running lane refuses `recovery_copy_namespace_exclusion_unproved` at each job. That is safe, and it is consistent with E06 holding new enrolled worker launch. The report says this. The production E07 positive belongs to B-0d's cross-process mechanism.
- **N-5: two latent problems that only B-0d can reach.** Both are unreachable now, because the frozen adapter refuses every enrolled LAUNCH (`protected_transaction_held_by_b0d`) before the effect. Hand both to B-0d.
  - (a) The scratch test-restore path takes `runtime_lock(cfg, suffix=".cutover")` (`restore_command.py:873`) after `admit_direct` already holds `.cutover`. `flock` works per open file description, so the process would refuse itself `instance_running`. The non-scratch path avoids this with `endpoint_locks_for(cfg) is None` (`:885`).
  - (b) The restore parent (`cli.py:394–396`) would hold both endpoint tokens across `subprocess.run` of the child. The child's own non-blocking acquisition would then refuse.
- **N-6: mutant C04 is equivalent.** Dropping the `cfg.socket == serving.socket` test in `endpoint_locks_for` (`gateb_entry.py:44`) survives. I confirmed with a scratch test that an admission for a different socket inside the daemon's scope is still refused `recovery_copy_namespace_exclusion_unproved`. B-2's `_checked_namespace` (`gateb_recovery.py:111–126`) requires the lock targets to equal that endpoint's `.cutover` and `.lease` paths. Keep both as defense in depth.
- **N-7: a pre-existing failure.** `tests.test_daemon.FailedStart` also fails on the exact base, which I extracted with `git archive dec036d`. Not caused by r3.

## Closure of the prior findings

| Prior ID | Closed as asked? | Killing test | Evidence |
|---|---|---|---|
| F-1 | **Yes.** On the enrolled branch, `.cutover` (`cutover_scope`) and the lease (`running`) are held until `_run_instance` returns, and `endpoint_scope` publishes the same objects (`daemon.py:2617–2638`). Threads start through `_start_thread` with `copy_context` (`:1952–1956`), and so does the final-archive thread (`archive_ops.py:431`). Nested admissions find the tokens by socket or by data-dir path (`gateb_entry.py:40–48, 328–331`). The CLI drops admission for RPC-only commands (`cli.py:671`). Upgrade, restore parent and child, and init take both tokens non-blocking through `endpoint_acquisitions` (`daemon.py:2516`) or `admit_direct` (`gateb_entry.py:351–369`). Fresh-runtime init holds before creating its directory. | `test_W12_E05_E07_E20_enrolled_serving_reuses_startup_acquisitions` asserts object identity at all 16 or more inventory calls. Also `test_RPC_only_cli_uses_daemon_admission`, `test_W12_direct_enrolled_processes_take_both_endpoint_locks`, and the not-held negative in `test_W12_enrolled_ordinary_requires_held_tokens_and_exact_live_directory`. | C01, C02, C03, C05, C06, C07, C08, C09, C10, C12, C13, C14, C15, C31 killed. C11 survived (F-1 above). C04 is equivalent (N-6). |
| F-2 | **Yes.** On the enrolled branch, startup S lasts through attach and `bind`, then `startup.close()` (`daemon.py:2724–2725`). On the legacy branch it closes right after classification (`:2620–2621`). The legacy status probe, sweeps and attach take fresh S. A non-blocking `O` succeeds between uses and fails inside an admitted dispatch. | `test_W12_legacy_daemon_lifecycle_is_held_only_during_use`; E05 test (`O` fails during attach and dispatch, succeeds when idle) | C16, C17, C27 killed |
| F-3 | **Yes.** `orderly_shutdown` is ungated. The LAUNCH gate is inside `final_archive`, ahead of writer construction, the configuration read and `run()`. Timeout bookkeeping has its own gate. A refusal still sets `closing` and `cancelled` and aborts the transfer. | `test_W12_refused_final_archive_still_closes_and_aborts` | C18, C19, C20, C21, C22 killed |
| F-4 | **Yes.** A refusal logs `disk_refresh_retry` and waits the normal interval. | `test_W12_disk_monitor_retries_until_admitted` | C23, C24 killed |
| F-5 | **Yes (kept and tested).** | `test_W12_E10_archive_busy_fresh_target_holds_before_stop_live` | B2 killed |
| F-6 | **Yes.** | `stage` on the same filesystem holds `target_allocation_unproved` | B5 killed |
| F-7 | **Yes.** It covers an absent file, a stale PID, a wrong socket, a wrong cwd, a symlink and a matching child. | `test_enrolled_postmaster_requires_pidfile_socket_and_cwd` | B10, C25, C26 killed |
| F-8 | **Yes.** | `test_W12_retirement_request_holds_before_ordinary_effect` (bytes survive) | B11 killed |
| F-9 | **Yes.** The PGDATA-to-live binding is named an M predecessor. Readiness-absent §B7.2 is named an E.b predecessor, owned by B-5a. | Report §Exit evidence | — |

**Does anything admit too broadly?**
- I found no in-daemon path that admits without the tokens actually held.
- A thread started without `copy_context` has no scope. It refuses: it does not admit.
- A thread that outlives the `running` stack still sees the released objects in its copied context, so its next admission is refused. The not-held negative shows this.
- A cfg with a different socket gets no tokens. Even under C04, B-2 refuses it.
- Path-only guards borrow the serving cfg only when a path lies under the serving `data_dir`.

## Harness and host root (question 4)

**What Codex did.** The harness change lived only in scratch, at `/tmp/upms-b4r3.okT3F8/shim/sitecustomize.py`. Codex created it directly under `/tmp`, not under `$TMPDIR`, and has since removed it; I found no remaining `/tmp/upms-b4r3.*`. Nothing in the candidate diff, `tests/base.py` or any committed test-site hook carries it. I reconstructed it from `R/.dev/runs/s16cb4c/run.jsonl` (items 52, 102, 113 and 186). It was loaded through `PYTHONPATH` and through `UPMS_WRITE_TAP_SITE`. That is the committed S-9 write-tap hook, which `ProcessFixture.child_env` (`tests/test_restore_assembly.py:521–525`) puts on child daemons' path. The hook:
1. replaced `gateb_entry._paths` with a fixture `HostPaths` rooted at `$UPMS_B4_TEST_ROOT`;
2. replaced `hostcheck.HostChecks._spawn` so the checker runs with `--root <fixture>`;
3. replaced `subprocess.Popen` globally with a subclass. The subclass rewrites the code string of `python -I -c "… from upms.daemon/cli import main …"` children to `import sitecustomize` first;
4. after a later edit, fell back to `<shim>/../host` and a fixture `HOME` when the transfer child stripped the environment. This fallback was added after the final routing run but before the final restore and compatibility reruns.

**Is it sound?** As isolation, yes: it only narrows what the tests reach. As evidence, it is weaker than the report suggests.
- The reported PostgreSQL-backed totals cannot be reproduced from the repository.
- The global `Popen` patch and the redirected host checker change the processes under test. That includes the deliberately isolated (`-I`) init regression.
- On this host the binding probably did not change any outcome. Neither real Gate B path exists here, so the legacy branch is taken either way. Host-checker findings against the fixture root may differ from findings against the real root.

**Can a committed test still reach the real host root? Yes.** Every test outside `tests.test_gateb_routing` that enters `daemon.main`, `gateb_entry.route/admit` or `cli` uses the default `HostPaths()`.
- I ran `tests.test_daemon.FailedStart` under a read-only path probe. It stats the real `/run/upms-luks/lifecycle.lock` (4 times) and `/etc/upms-luks.d/manifest.tsv` (4 times).
- On this host neither exists, so these were existence checks only.
- On a host where the owner tool is installed, the same tests would take a **blocking shared flock on the real lifecycle lock**, which delays the owner's `O`, and read the real owner manifest and records.
- `ProcessFixture` daemons also spawn the host checker against the real root. That is read-only and predates Gate B.
- The routing module itself is safe: it patches `_paths`, the retirement-request home and the descriptor readers.
- This exposure dates from r2, not r3. r3 found it and worked around it in scratch rather than fixing it in the repository. Hence F-3.

## Evidence

**Environment.**
- Load average was 0.0–4.6 on 32 cores, and every run used `nice -n 19`. Python 3.12 and PostgreSQL 16.15 came from `R/.dev/env`.
- **PostgreSQL sockets are blocked in this sandbox** ("could not create Unix socket … Operation not permitted"), so PostgreSQL-backed classes fail in `setUpClass` or skip.
- I did not reproduce Codex's `tests.test_restore_assembly` (44 passed, 354.6 s) or its compatibility selection (85 run, 84 passed); both are Codex-only evidence, obtained under the scratch harness above.
- No `upmspg*` directory of mine remains. My scratch copies under `$TMPDIR/b4r3` were deleted after use.

| Run (from the worktree, `python -m tests`) | Result | Time |
|---|---|---|
| `tests.test_gateb_routing tests.test_gateb_lock` | 44 run, OK | 36.2 s |
| `tests.test_daemon tests.test_archive_ops` | 46 run: 25 skipped and 6 `setUpClass` errors (PostgreSQL sockets blocked), 1 failure (`FailedStart`, pre-existing) | 6.0 s |
| Base `dec036d` (via `git archive`) `tests.test_daemon.FailedStart` | Same failure, same assertion | <1 s |
| `tests.test_increment16b.CliAndResources tests.test_restore_assembly.RestoreLogic` | 34 run, OK | 0.4 s |
| Read-only path probe around `tests.test_daemon.FailedStart` | Real `/run/upms-luks/lifecycle.lock` and `/etc/upms-luks.d/manifest.tsv` each stat'd 4 times | <1 s |
| Scratch C04 equivalence check (subclass of `ProductionRouting`, C04 applied) | 32 run, OK; an admission for another socket is refused | 29.0 s |
| `tests.test_gateb_protocol` (model unchanged) | 55 run, OK | 2069.5 s |

## Mutants

Each mutant is one textual change in a fresh scratch copy of `src`, `tests`, `tools` and `ops-draft` under `$TMPDIR`. Each was run against the whole `tests.test_gateb_routing` module (36 tests). Nothing in the worktree was edited. C00 is an unmutated control; it passed (36 OK, 40.2 s). The run times were 21–41 s.

| ID | Change | Result (first failing oracle) |
|---|---|---|
| B2 | Remove `_run_archive`'s pre-`_stop_live` distinct check | Killed (`…E10_archive_busy_fresh_target_holds_before_stop_live`) |
| B5 | Remove the PGDATA/live `samestat` | Killed (`…enrolled_ordinary_requires_held_tokens_and_exact_live_directory`) |
| B10 | `_enrolled_postmaster` returns True | Killed (`…enrolled_postmaster_requires_pidfile_socket_and_cwd`) |
| B11 | Ignore retirement `.tsv` requests | Killed (`…retirement_request_holds_before_ordinary_effect`) |
| C01 | Daemon does not publish `endpoint_scope` | Killed (E05/E07/E20) |
| C02 | Daemon closes `.cutover` before serving (enrolled) | Killed (E05/E07/E20) |
| C03 | `_start_thread` without `copy_context` | Killed (E05/E07/E20) |
| C04 | `endpoint_locks_for` ignores socket equality | **Survived (equivalent: B-2 refuses; N-6)** |
| C05 | Path-only guards never get tokens | Killed (E05/E07/E20) |
| C06 | Path-only guard keeps cfg None | Killed (E05/E07/E20) |
| C07 | CLI re-admits before RPC | Killed (`test_RPC_only_cli_uses_daemon_admission`) |
| C08 | `admit_direct` takes no endpoint tokens | Killed (3 tests) |
| C09 | Enrolled upgrade takes no endpoint tokens | Killed (W10 enroll and 3 others) |
| C10 | `endpoint_acquisitions` takes lease before cutover | Killed (`…direct_enrolled_processes_take_both_endpoint_locks`) |
| C11 | `daemon.main` takes lease before cutover | **Survived (F-1)** |
| C12 | Watchdog without admission | Killed (`…watchdog_and_maintenance_ticks_recheck_before_use`) |
| C13 | Non-scratch restore always takes its own `.cutover` | Killed (`…E10_busy_distinct_endpoint…`) |
| C14 | `restore_lease` skips `check()` of held tokens | Killed (`…E10_busy_distinct_endpoint…`) |
| C15 | Hello notice read without its own admission | Killed (E05/E07/E20) |
| C16 | Startup S never closed after `bind` | Killed (E05/E07/E20, 2 errors) |
| C17 | Legacy keeps the classification S through startup | Killed (`…legacy_daemon_lifecycle_is_held_only_during_use`) |
| C18 | Final archive without admission | Killed (`…refused_final_archive_still_closes_and_aborts`) |
| C19 | Final archive admission blocking | Killed (same) |
| C20 | Re-gate all of `orderly_shutdown` | Killed (same) |
| C21 | Timeout bookkeeping without admission | Killed (same) |
| C22 | Final-archive thread without `copy_context` | Killed (same) |
| C23 | Disk monitor returns on refusal | Killed (`…disk_monitor_retries_until_admitted`) |
| C24 | Disk refresh outside admission | Killed (2 tests) |
| C25 | Ignore postmaster cwd | Killed (2 subtests) |
| C26 | Accept any parsable PID | Killed (3 subtests) |
| C27 | Legacy daemon keeps `.cutover` through serving | Killed (`…legacy_daemon_lifecycle…`) |
| C30 | `admit_direct` skips the distinct idle check | Killed (`…E10_busy_distinct_endpoint…`) |
| C31 | `restore_lease` always re-acquires the lease | Killed (`…E10_busy_distinct_endpoint…`) |

**Totals.** There were 35 runs: 1 control, the 4 prior survivors and 30 new mutants (C01–C27, C30, C31; the numbers C28 and C29 were not used). All 4 prior survivors were killed. Of the 30 new mutants, 28 were killed, 1 survived as an equivalent (C04) and 1 survived and exposes F-1 (C11). Codex's own 28 R3 mutants were not re-run one by one. Mine overlap most of them: R3-01, -03, -04, -05, -06, -11 to -16, -17, -19, -20, -21, -24, -25 and -26.

## Required statements

- **Material findings.**
  - There is no SERIOUS CHALLENGE and no Major finding. F-1 to F-9 of the prior review are closed, and the B-4 exit is met.
  - Three Minor repairs are required:
    - F-1: the daemon's `.cutover`→`.lease` order is untested (C11 survives).
    - F-2: on an enrolled target, upgrade refuses with `restore_incomplete/instance_running` instead of the contract's `unsupported_in_slice/instance_busy`.
    - F-3: the fixture-root binding exists only in an uncommitted scratch hook, and committed tests outside the routing module still stat the real `/run/upms-luks` and `/etc/upms-luks.d` paths. On an installed host they would take a shared flock on the real lifecycle lock and read the real owner records.
  - Two latent B-0d problems are recorded in N-5.
  - I launched no sub-agents. My tools were the shell, Python, the repository test launcher, scratch mutant copies and one read-only path probe.
- **Realized results and null envelope.** I produced, ran and reviewed realized test and mutant results that bear on the B-4 exit gate.
  - **Examined:** the full r3 diff against `dec036d`; the routing and lock modules; the non-PostgreSQL parts of `test_daemon`, `test_archive_ops`, `CliAndResources` and `RestoreLogic`; the model suite; 35 mutant runs; the Codex run log, for the harness.
  - **Not examined:** every PostgreSQL-backed test (blocked in this sandbox), including Codex's `test_restore_assembly` and compatibility totals, which I could not reproduce; the owner tool (unchanged and not re-run); real enrolled or mounted hosts; process-level concurrency beyond the fixtures (thread interleavings, `flock` starvation under load); Codex's 28 R3 mutants as separately listed.
- **Variants.** I evaluated 34 single-change mutants (the 4 prior survivors and 30 new ones) and 1 unmutated control. The new ones were selected by hand: one or more per new or changed guard in the r3 diff, plus order and scope-matching mutants aimed at "admits too broadly". One false-kill batch was discarded and re-run: the first scratch copies lacked `ops-draft`, so two `OwnerBoundary` tests failed in every copy. I also ran one scratch equivalence check (C04) and one base-tree comparison (`FailedStart`). No model, numerical parameter or held-out data was involved.
