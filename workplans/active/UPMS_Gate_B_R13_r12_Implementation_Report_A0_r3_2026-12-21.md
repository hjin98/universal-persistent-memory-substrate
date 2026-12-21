# UPMS Gate B R13 r12 · Round A0 implementation report (r3)

21 December 2026 · SSDP 7.2.1 · D4 implementation, unbound fixture candidate

**Claude wrote this code and this report.** OpenAI's filter stopped the Codex review of disposition r4, so that disposition is unreviewed. A cross-family review of the disposition and of this code is owed before anything here is bound. The two earlier A0 reports are stop reports. This one replaces neither.

Branch `upms-increment-16c-merged`, HEAD `d6be4cc`. The product code before this round is that of `a25a228`. The change is uncommitted.

## 1. Result

Before enrollment, no service operation may touch a scratch allocation. That is r12 I-1, and O-1 names the place where the code did not do it. It does now:

- One classifier, `scratch_refusal` in `gateb_entry.py`, says whether a target is off scratch, on scratch or unresolved. It reads no readiness.
- `route` applies it on an unenrolled host and on a host with no lifecycle lock file, before it returns the unenrolled result.
- Files and directories that no configured path names go through the same classifier before the first creation (§3).
- On scratch refuses `schema_unsupported` / `scratch_target_unadmitted`. Unresolved refuses `schema_unsupported` / `target_allocation_unproved`.

The enrolled classifier `_classify`, the daemon's lock order and the W12 witness are unchanged. Nothing on the owner side changed.

No ratified rule was found wrong, so there is no SERIOUS CHALLENGE. The argument in the unreviewed disposition r4 rests on an owner check that it does not name (F-A0-01, §6).

## 2. The classifier

A target is **on scratch** if any of these holds for the target or for its parent directory:

- its given path, normalized, is at or below a scratch slot, mounted or not;
- its resolved path is;
- its deepest existing ancestor is on the device of a filesystem mounted exactly at a scratch slot.

It is **unresolved** if the relation cannot be established while a scratch allocation is mounted: a symbolic-link loop, a component that is not a directory, a relative path. An unreadable or malformed mount table is unresolved as soon as a slot directory exists.

Choices the brief left open:

| Choice | Reason |
|---|---|
| The parent is classified too | `.cutover`, `.lease`, temporaries and staging are created beside the target. A socket name that is itself a link off scratch would otherwise hide a parent on scratch. |
| A slot counts under its configured and its resolved name | The mount root or a slot can itself be a link. |
| With no scratch filesystem mounted there is no device test, and a loop or relative path keeps today's result | The brief requires hosts without the allocation mounts to be unchanged. |
| The unenrolled path also classifies the key store, object store, local log and the PGDATA of a path-only entry | A link inside the data directory can place each of them elsewhere. |
| `temporary_parent` chooses the temporary directory itself, in the order `tempfile` uses | `tempfile.gettempdir` writes a probe file into each candidate before a caller could classify it. |

The slot names come from `PROFILE_SCRATCH`. `_scratch_unmapped` now uses the same constant.

## 3. Audit of creations

"Route" means the target is an operand of `route`, reached through `admit`, `admit_direct` or `guarded`. "Direct" means `require_off_scratch` or `temporary_parent` at the site. Direct checks run on enrolled hosts too, because no §4.1 scope admits these writers.

### 3.1 Endpoint locks

| Call site | Operands | Where classified | Class |
|---|---|---|---|
| `daemon.main`: `.cutover`, then `.lease` | Socket, its parent | Route, before both | Configured |
| `upgrade.take_upgrade_lease`, `_gate_b_upgrade` | Socket, its parent | Route, before both | Configured |
| `gateb_entry.admit_direct`: `endpoint_acquisitions` | Socket, its parent | Route, before both; taken on enrolled hosts only | Configured |
| `restore_command.restore_lease`, `_run_archive`, `_restore_work`: `runtime_lock` | Socket, its parent | Route, through the enclosing `admit_direct` or `guarded` | Configured |

### 3.2 Files and directories

| Entry | Creation | Where classified | Class |
|---|---|---|---|
| cli | `init`: data, configuration, runtime and PostgreSQL socket directories, credentials, key store | Route, each root in `extra` | Configured |
| daemon | Socket bind, PostgreSQL socket directory and log, launch record, key store, host-check notices | Route | Configured |
| daemon | `--test-replica` key file, `--test-replica-mirror`, `--test-replica-backups` | **Direct, new**, before the endpoint locks | Argument |
| worker | Object store shards and temporaries | Route | Configured |
| upgrade | Private directory beside the socket; custody file beside the data directory | Route; the custody file through the parent rule | Configured |
| upgrade | Image seal and capture (E24) | Route; the producer itself is held | Configured |
| restore | Work directory beside the data directory, stage, provisioned stores, `init` kit and physical inputs | Route, `extra` | Configured |
| restore | Startup test-job sweep and its lock | **Direct, new**, before the root is read or the lock created | Implicit |
| restore | Test-restore root and job directories | Route, `extra` | Implicit |
| restore | Archive restore socket directory | **Direct, new**, `temporary_parent` | Implicit |
| restore | Physical restore socket directory | **Direct, new**, `temporary_parent` | Implicit |
| restore | `refresh_continuity` temporary tree | **Direct, new**, `temporary_parent` | Implicit |
| restore | Transfer lock under the owner directory | Route, after E19 admission | Configured |
| backup | Archive staging, tenant lock file, private rclone snapshot | Route, `staging_root`, `rclone_config`, data directory | Configured |
| backup | `Writer.verify_returns` staging | **Direct, new** | Implicit |
| backup | `LocalTarget.put`, `move`, `delete` | **Direct, new**; the locator comes from the database, not the configuration | Stored |
| archive | Build and validation work directories | Route, inside staging or the restore work directory | Configured |
| archive | Marker publication | Route for the temporary, `LocalTarget.put` for the copy | Configured, stored |
| replica | WAL spool (`replica_backup.main`, started by PostgreSQL) | **Direct, new** | Argument |
| replica | Repository and mirror directories | Daemon arguments above; restore inputs through route | Argument |
| replica | Log copy server: socket, lock, log | **Direct, new** | Argument |
| ledger | `serialize`: endpoint `.lease` beside the ledger | **Direct, new**, before the acquisition | Implicit |
| ledger | `compare_and_append`: temporary and rename | **Direct, new**, before publication | Implicit |

### 3.3 Outside A0

| Writer | Why |
|---|---|
| Nonce publisher | I-1's own nonce case (O-13) |
| B-3 and B-0d launch and helper | O-8 and part B; no installed caller |
| Owner tool | Owner authority (§6.1); part A |
| `egress` qualification | Administrator tool, not a service entry |
| `embedding_model_dir`, `pg_bin`, rclone binary | Read only |

## 4. Witnesses

All are in `tests/test_gateb_routing.py`, class `ProductionRouting`. Each refusal asserts code and reason, and has a control on the same branch that passes.

| Row | Witness | What it shows |
|---|---|---|
| U0 | `test_U0_unenrolled_daemon_endpoint_on_scratch_precedes_its_first_creation` | `daemon.main`, with and without a lifecycle lock file, parent missing and present. No lock is attempted. A missing parent stays absent; a present one is unchanged with neither file. |
| U0 | `test_U0_every_unenrolled_operand_and_placement_refuses` | Every configured operand, against: below a slot, link to a slot, link to a name not yet created, link below a slot that resolves outside, another view of the device, an unmounted slot, a link to an unmounted slot. |
| U0 | `test_U0_unenrolled_restore_refuses_before_locks_sweeps_and_work` | Restore, ordinary and test. |
| U0 | `test_U0_startup_test_job_sweep…`, `test_U0_implicit_temporary_directories…`, `test_U0_external_ledger…`, `test_U0_operands_outside_the_configuration…` | Every direct site in §3.2, with the configured paths off scratch. |
| U0 | `test_U0_unresolved_relation…`, `test_U0_names_held_on_scratch…`, `test_U0_path_only_entry…`, `test_U0_slot_is_reserved…`, `test_U0_host_without_slots…`, `test_U0_only_the_mount_on_the_slot…` | Unresolved relations, the parent rule, path-only PGDATA, linked slots, unchanged hosts, which mount counts. |
| U0 | `test_U0_enrolled_host_keeps_its_verdicts_for_scratch_operands` | The enrolled verdict does not change. |
| A5 (C1) | `test_A5_unenrolled_init_refuses_scratch_before_its_first_directory` | `cli.init` with an existing scratch target and one it would create. So does an unresolved target. The initializer never runs. Off scratch passes. |
| F-RB1E-01 | `test_E19_refuses_a_fresh_off_allocation_data_directory_on_an_enrolled_host` | Both switch states. E19 refuses before its lock and its child. The same directory with PGDATA present passes. |

`_initialize` and the later stages of the daemon and restore are doubled, so these witnesses prove the order of refusal and first effect. They do not run a real cluster.

## 5. Checks

Runs were in a sandbox that blocks Unix sockets. Database modules ran over the harness's own TCP mode (`UPMS_PG_TCP=1`). The baseline is a copy of `a25a228`.

| Module | Tests | Result |
|---|---:|---|
| `test_gateb_routing` | 56 (baseline 40) | Pass, W12 witness unchanged |
| `test_gateb_integration` | 33 | Pass |
| `test_gateb_enablement` | 13 | Pass |
| `test_gateb_host` | 56 | Pass |
| `test_gateb_storage` | 48 | Pass |
| `test_gateb_owner` | 72 | Pass |
| `test_gateb_ledger` | 19 | Pass |
| `test_archive_ops` | 31 | Pass, after a fixture fix |
| `test_backup` | 109 | Pass |
| `test_restore` | 41 | Pass |
| `test_restore_assembly` | 44 | Pass, 25 skipped (sockets) |
| `test_daemon` | 34 | Pass, 4 skipped |
| `test_replica` | 62 | Pass, 33 skipped, after a fixture fix |

Every other test module was run once as well, 93 completed in all. `test_gateb_protocol` was stopped before it finished; it had shown no failure, and neither it nor the module it tests changed. **The lead must run these outside the sandbox:**

| Module | Result here | Cause |
|---|---|---|
| `test_migration_contract` | 38 of 44 errors | Writes to a fixed temporary path that the sandbox makes read-only |
| `test_upgrade_image` | 25 of 45 errors | The same 25 on the baseline; the private server does not start here |
| `test_gateb_b3_capacity` | 4 of 4 errors | The same count on the baseline; PostgreSQL does not start here |
| `test_increment16b` | 1 failure | The same on the baseline (x32 system-call filter) |
| `test_increment16c6c_db`, `test_increment16c8a_db` | 2 and 1 errors | The same on the baseline (sockets) |
| `test_increment16c8b_db` | 2 errors, 67 skipped | The same 2 on the baseline (model and tokenizer directories not set); sockets |
| `test_study_analysis`, `test_study_kstar`, `test_study_plant` | 6, 3 and 4 errors | Tokenizer directory not set; only the first was compared with the baseline |
| Skipped socket tests, mostly in the `_db` modules | Not run | Sockets |

**Fixture fixes.** The unenrolled route now reads the configured paths. Four fixtures gave a `Mock`, or no data directory at all, and failed. Each now names a path: `test_replica.py` (one), `test_archive_ops.py` (two), `test_increment16c8b_db.py` (one, X-27). A scan of the test sources for the same pattern found no other case that reaches a guarded entry. Tests that the sandbox skips could still hold one.

**Mutants.** 40 single-edit mutants, one or more for each guard, on copies of the tree. All 40 are killed and none is equivalent. The table is in the round's `findings.md`.

**F-RB1E-02.** Each of the three anchors now applies exactly once. `c16c8a_r2_backup_passes_kms_path` is killed by its intended test, and the control passes. **`c16c8b_archive_config_persisted_in_data` and `c16c8f_r2_bk7_private_config_in_data` are not yet shown killed**: their tests need Unix sockets and were skipped here.

## 6. Findings

| Finding | Severity | Statement | Route |
|---|---|---|---|
| F-A0-01 | Medium | **Disposition r4 §2 relies on a check it does not name.** It says an operand that passes X-1 cannot be moved onto scratch by an owner mount. X-1 tests the given path and the fully resolved path, not the names in between. If an unmounted slot holds a link `name` to a directory outside, and an outside link points to `slot/name`, both tested paths are outside and X-1 passes. A mount on that slot would then change where the operand leads. A fixture probe shows the two verdicts. Today the owner tool closes this: `make_mapping`, its only mount site, refuses a non-empty slot (`ops-draft/upms-luks.sh` 1349). No test names that refusal. r4 should make the empty slot an explicit condition, with a witness in part A. | Disposition r5 or part A |
| F-A0-02 | Medium | The enrolled classifier still tests only the listed targets. It does not test their parents, the stores inside the data directory, or slots reached through a linked mount root. | Part B |
| F-A0-03 | Medium | Links inside PGDATA (`pg_wal`, tablespaces) are not classified. PostgreSQL follows them after admission. | Part B, or a stated limit of X-1 |
| F-A0-04 | Low | An rclone destination is opaque to the service. A remote whose backend is the local disk could name a scratch path. | Stated limit |
| F-A0-05 | Low | Refusing a name below a slot that resolves outside is stricter than I-1's words, which speak of where a target resolves. The brief and r4 require it, and r4 asks the owner to endorse it. | Owner endorsement of r4 |
| F-A0-06 | Low | An ordinary filesystem mounted exactly at a slot makes its whole device count as scratch. This refuses too much, never too little. | Accept |
| F-A0-07 | Recorded | F-RB1E-01: on an enrolled host E19 refuses a fresh data directory whose PGDATA does not exist, even off every allocation. Restore to a fresh directory from a remote copy therefore refuses there. The witness fixes this behaviour. | Record in the B1-E binding |
| F-A0-08 | Low | 36 other anchors in `tests/review_mutants.py` do not apply at this head. They did not apply at `a25a228` either. Only the three named by F-RB1E-02 were in scope. | Separate maintenance |

## 7. Evidence and lineage

This round prepared source-level evidence on fixtures for rows U0 and A5 (C1). It produced no gate result. It ran no real mount, no owner tool beyond the test stub, no real enrollment and no installed service.

There is one design. The code was changed after the first tests: path normalization, guards on target `move` and `delete`, and four fixture corrections in existing tests. The first mutant run left eight survivors. All eight were gaps in the tests and were closed by adding witnesses, not by changing the product. The criterion throughout was the refusal and first-effect condition stated in U0, A5 and the brief.

## 8. File hashes (SHA-256)

| File | Before | After |
|---|---|---|
| `src/upms/backup.py` | `006ac51a39e2df3feceb342070998c7ab5c80fcfc95862d34ac4a6aa4473b1a4` | `28929d0a522d99a6dc22c61a0d5948aad367c6af575b3f062a090f8f89eef3f1` |
| `src/upms/daemon.py` | `e02b60fca910e34520d06b67f18ea60d53d95cdd46706b43557021eb529c87f2` | `de1db34be5e78821d0b6def92954a59135aef377e52aed6030aee062007ed5d2` |
| `src/upms/gateb_entry.py` | `e5033e5c8c59571b4bf9c2c3275f7be6465a294b44df210afb24852d6800fe64` | `de2853de33c000c46115d21624ad45204024203c108db94dfed3c8577b7706dc` |
| `src/upms/gateb_ledger.py` | `bf30b3b4610860ac0f620cbad2a344847cc71cd6f60aae0ba9bfd4c2a0827792` | `1df60d4510ec1a420404a480216aa7c2b186345adcd62e857617bfc525fdb227` |
| `src/upms/physical_restore.py` | `e75af92d8b5fe47478e2b8fcd539519c3a70b8e1977fae7ddc02d533270b102c` | `0fe5bc46d802a983ffa46916b1a47931f2b41990d6e29b58ccbfab452dc731fd` |
| `src/upms/replica_backup.py` | `d193443a807c6da61036a6dd7fc5274dcdac441cc3e096a0e85e48f3e665e2e9` | `edb827bbb03f2c8e4581012450e5110526c6bec3033da4b4a080e5bd1a713899` |
| `src/upms/replica_log.py` | `dd084f8a48907a6dbd7c743f8d1f4e31193ea16dbe4b032b57c11e5516b21c05` | `fad3df9af4af6886e97c85a9aaeaae694167a433949ba9351c671620fc5fe9fd` |
| `src/upms/restore_command.py` | `6bbbcd2a70aa1178b1a54600fcf558a3622e93b93fce40d9f32ab471b208a12f` | `e415de3564f1bc73f8c89cebedc9a1eba504a6d3391fe8a345b954f4003e29ed` |
| `tests/review_mutants.py` | `7f98515413e30601124d3040c6516ea33e8441a1b0143666e9ab0ca5ae55e3ce` | `777ce5283369a89f2ab6f6b1e36d579b4b1f2abc9030a2fc0723537ecabc2be7` |
| `tests/test_archive_ops.py` | `e696be0ba5fc4fc0f74b81bb636fd672df28a2ad561057fbeff4e8847e298f16` | `9413ff1c3b4b751e2dcdddb0d9274e7b39609597501d18cd57273a746fd68fbc` |
| `tests/test_gateb_routing.py` | `ccbf859246c629964a07c0cb0efdd68195326166b8e8fb2ef1cdc53a43015543` | `ea059bc74355a4ab963002932c344a55db7f8dae1e94a70b955759b5a393d4e3` |
| `tests/test_increment16c8b_db.py` | `a0aef9ae3f25d51505fad9f2d5376080199262d14d70741eb3752e68eca929fc` | `56f30b0fb7599a71bd7ce592f5eca01e513dde0263c9ee37786823e1db0c477f` |
| `tests/test_replica.py` | `8af5e6582585e28cae49e983a5b435e386f44d2c5d0e40b8ef9b519e2e045b94` | `64c59d512b16de2bfa25188f860f0c38971c77b7bec4b361a9d732034f4855a0` |
| `workplans/README.md` | `98d8cb45d9ea4e432aefb713295b4e333e48c12ae3213ec2653e1f3ebc70ffcb` | `57e73640449bedb5ff479f9f8dda0f4b3677c7bb576a4043722942bedd85ff3b` |
