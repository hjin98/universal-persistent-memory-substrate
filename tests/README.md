# UPMS tests

Unit and contract tests for `src/upms`. They run against a real PostgreSQL 16 server. Each run starts a throwaway cluster with the profile's settings (data checksums, synchronous commit, `wal_level=replica`), and each test class gets a fresh migrated database. All data is synthetic.

A passing test shows what the test checks at the size at which it ran. It closes no evidence row and no gate. The owner's records in `workplans/active/` do that.

## Environment

The pinned environment is the conda-forge lock in `probes/gate0/conda-explicit.txt` with `probes/gate0/pip-freeze.txt`. `ENV` is a folder of your choice:

```bash
CONDA_NO_PLUGINS=true conda create -p ENV --override-channels -c conda-forge --file probes/gate0/conda-explicit.txt
```

```bash
ENV/bin/python -m pip install --no-deps -r <(grep -v '^packaging @' probes/gate0/pip-freeze.txt)
```

| Variable | What it names | Without it |
| --- | --- | --- |
| `UPMS_PG_BIN` | The folder with `initdb` and `pg_ctl` (`ENV/bin`) | The folder of `pg_ctl` on `PATH`. Many classes look at the variable alone and are skipped. |
| `UPMS_PG_TCP=1` | The cluster listens on 127.0.0.1 at a free port, for a sandbox that forbids Unix sockets | Unix socket |
| `UPMS_TOKENIZER_DIR` | The folder with `o200k_base.tiktoken` | Tests of real reference tokens are skipped |
| `UPMS_E5_DIR` | The folder with the pinned `model.onnx` and `tokenizer.json` | Tests of the real model and of chunk sizes are skipped |
| `ORT_DISABLE_TELEMETRY=1` | Keeps the model runtime from sending telemetry | Set it for every run with the model |
| `UPMS_PREDECESSOR_TREE` | An export of the schema-40 code for `test_upgrade_matrix_db`: `git archive d623bf4 src tests tools`, unpacked into an empty folder | `UpgradeOfPredecessorRecordsDb` is skipped |
| `UPMS_B3_RELOCATABLE_PG`, `UPMS_B3_PATCHELF` | A relocatable PostgreSQL and `patchelf` for Gate B's workload fixture | Those cases of `test_gateb_b3_glue` are skipped |

[`src/upms/README.md`](../src/upms/README.md) gives the SHA-256 of the three pinned files. `rclone`, `strace` and a C compiler (`cc`) on `PATH` enable the remote-target, system-call and network-guard cases.

## Running

From the repository root:

```bash
UPMS_PG_BIN=ENV/bin PYTHONPATH=src:. ENV/bin/python -m tests
```

One module, class or test:

```bash
UPMS_PG_BIN=ENV/bin PYTHONPATH=src:. ENV/bin/python -m tests tests.test_committer.Commits
```

- **What the runner adds.** `python -m tests` ends with the content-free log scan of W-4 and S-6 (`log_custody.py`) and with a check that no test looked at the real host. It fails on a hit of either. `python -m unittest` runs the same tests without the two checks.
- **Skips.** A run can pass with many skips. Read the skip lines before you say what a run shows.
- **Time.** 1,173 tests took 67 minutes on the author's machine. The suite now has about 4,300 tests, and no time for a whole run is on record here. Run the modules that you touch, and the whole suite in the background.
- **Space.** Tests with the real disk check fail with `disk_reserve` when the disk is nearly full: the product keeps 20 % of its allocation free, at least 2 GiB, on top of what the allocation has not used. Point `TMPDIR` at a disk with room.
- **After a killed run.** Its cluster may still run and its folder stays in `TMPDIR` (`upmspg*`). Stop only your own.

### Unix sockets

These need Unix sockets, so they are skipped in a sandbox without them. Run them in an ordinary terminal:

- `test_cli` except `MissingEncoding` and `ControlHelp`; `test_daemon.SocketCases`, `InitCase`; `test_terminal.OverTheSocket`; `test_skeleton.ProcessExit`; `test_session_capture.UnixSessionCapture`; `test_lifecycle.SocketBarrier`; one case of `test_search_waiting_db`
- `test_replica` except its `*Logic` classes and `WalOutcomes`; `test_restore_assembly` except `RestoreLogic` and `RestoredGate`; `test_opening.OpeningReplica`; `test_increment16c5_round1.PhysicalCustody`, `PhysicalRetry`; the off-site part of Q4-1 in `test_increment16c5_db`
- `test_increment16c8f_db`; `test_increment16c8b_db.ArchiveCases`, `RotatedSecrets`; `test_increment16c8c_db.QueueProcesses`, `StoppedDaemon`; `test_increment16c5_db.SetAsideAtATerminal`; `test_increment16c8a_db.CrashStorage.test_S9_*`; `test_increment16c_db.HostEntryPoint` (also needs `ptrace`)
- `test_upgrade_serving.U4OverTheInstance`, `TheWayBack`; `test_migration_contract`; `test_allocation_growth_db.ServedGrowth`; `test_backup_p51w`; one case each of `test_backup_work`, `test_archive_ops.TransferProcess` and `test_index.WorkerRole`
- `test_large_capture_db.Processes`; `test_long_text_index_db.RealWorker`; `test_save_work_db.FullForm`; `test_p87.StartedServerLog`

`test_increment16b.EgressDevelopment` needs kernel calls that a sandbox may hide. X31(d) in `test_increment16c8f_db` needs a second user ID in the kernel (`UPMS_TEST_SECOND_UID`, 65534). Two checks outside the suite: `devcheck_codex.py` drives the real Codex client (I-1, I-2(a)), and `write_tap.py` runs the S-9 write trace ([`src/upms/README.md`](../src/upms/README.md), "S-9 recorded write tap").

### Large and long runs

A run below the full size is no evidence for the full case. `sizing.py` prints which of the two a run is, and measures time, memory and disk use after each phase. It judges none of them.

| Case | Test | Switch: default, full | Needs |
| --- | --- | --- | --- |
| W-18 | `test_allocation_growth_db.FullGrowth` | `UPMS_W18_FULL=1` | About 2 min; writes about 2 GB, 5 GB free |
| W-45 | `test_save_work_db.FullForm` | `UPMS_W45_FULL=1` and `UPMS_W45_RECORD=<existing folder>` | Hours; the idle host of the pilot profile, 45 GiB free under `TMPDIR` on its disk, Unix sockets |
| BK-2 | `test_stalled_upload_db.FullStall` | `UPMS_BK2_FULL=1` | About 10.5 min |
| V-16 | `test_replica.SecondaryWalInRealTime` | `UPMS_V16_FULL_WINDOW=1` | About 21 min, about 7 by default |
| BULK-1 | `test_bulk_delay_db.ThousandEvents` | always full | 7 min; once 28 min on a busy machine |
| F-CT2-01 | `test_long_text_index_db.WorkerProcess` | `UPMS_LARGE_FULL=1` | Several minutes, two files of 10 MiB |
| F-CT2-02 | `test_large_capture_db` | `UPMS_LARGE_TEXT_BYTES`: 1048576, 10485760 | About 10 min at full size |
| T145 | `test_t145_db` | `UPMS_T145_PART`: `small`, then `a` and `c`; `b` is refused until increment 20 | `UPMS_T145_RECORD` names the file of the record that `a` and `c` keep |
| T159 | `test_increment16c8c_db.DiscoverEnvironment` | `UPMS_T159_F_ENV_LIMIT`: 240, 100000 records | see below |
| T168 | `test_increment16c8c_db.PurgeWorkload` | `UPMS_T168_BURST`: 8, 1000 deletions; `UPMS_T168_F_ENV_LIMIT`: 0, 100000 records | see below |
| T155 | the same class | `UPMS_T155_F_ENV_LIMIT`: 0, 100000 records | see below |
| T97 | `test_increment16c8c_db.PilotYear` | `UPMS_T97_EVENTS`: 2400, 100000; `UPMS_T97_BURST`: 0, 1000 deletions | see below |
| X6 | `test_increment16c8c_db.SweepWindows` | `UPMS_X6_CAPTURES`: 0, 60 captures in each simulated minute | see below |
| BK-1 | `test_increment16c8f_db.EnvelopeArchive` | `UPMS_BK1_F_ENV_LIMIT`: 24, 100000 records | Unix sockets |
| Pruning | `test_index.PruningIncident` | `UPMS_INDEX_TRIALS`: 12 | No full size is set |

Some full sizes cannot finish as the test and the product stand. `workplans/active/UPMS_Increment_16c_Full_Size_Scaling_2026-12-24.md` gives the numbers. No text fixes the store size of T155 and T168. The records of F-ENV are 10,000 of 512 bytes, then 90,000 of 119 KB: `UPMS_F_ENV_FIRST=10000` takes large ones only, and a short prefix says nothing about them.

### Planted faults

`review_mutants.py` holds about 4,400 mutants. Each makes one small change that breaks a rule and names the tests that must then fail.

```bash
PYTHONPATH=src:. ENV/bin/python -B tests/review_mutants.py --check-anchors
```

This only checks that every anchor text occurs exactly once in the code. Run it after each change of `src`, `tests` or `tools`.

```bash
UPMS_MUTANT_PREFIX=p77_ UPMS_MUTANT_MODULES="tests.test_increment16c6a_db" UPMS_PG_BIN=ENV/bin PYTHONPATH=src:. ENV/bin/python -B tests/review_mutants.py RESULT.md
```

- Any argument other than `--check-anchors` is the name of the result file and **starts a run**, also `--help`. Without `UPMS_MUTANT_PREFIX` (labels by comma) it runs all mutants.
- The control run is always the whole suite. `UPMS_MUTANT_MODULES` (modules by space) limits only the runs with a fault.
- `killed` means that a named test failed. `incidental` means that only another test did, and `survived` that none did. The last two need a new test or a corrected name.
- To find the mutants of a rule, search the file for the name of its test or finding. `mutants_increment16c6b.py` and `mutants_p74.py` are parts of the registry.
- The `review_mutants_result*.md` files and `mutant_campaign/` record earlier runs on earlier code.

`tools/hostcheck/mutants.py` and `tools/study/mutants.py` belong to those tools. The first has no guard: importing it starts it.

## What each module proves

Case names are those of the evidence specification 1.90; "§" is a section of D4 0.86.

### Store, access and sessions

| Module | What it checks |
| --- | --- |
| `test_committer` | One committer writes. A repeated request returns the first result, a changed one conflicts, a fenced committer stops. Bounds and invalidation of the key cache (§§6, 15). |
| `test_outbox` | A delivery has one effect, and a failed position holds back the later ones |
| `test_structure`, `test_authz` | Database roles and schema, authentication and rights (S-1, S-4, S-5) |
| `test_objectstore` | Staging, publication, folder modes and recovery of payload files |
| `test_capture` | Direct entry, limits, quota, repeated delivery, no plain text in the tables |
| `test_session_capture` | Checkpoints, captured turns, recovery at the start, exposure, grants |
| `test_sessions` | Context-sharing groups and the binding to one tenant |
| `test_bcp47`, `test_lang` | Language tags and detection |
| `test_language_worker` | The language identifier in its own process: same spans and confidences as the serial reference, no text left behind, every way it can die |
| `test_large_capture_db` | Captures of up to 10 MiB beside other work; barriers within 2 s; deferred detection takes turns and holds no key while it waits |
| `test_deferred_language` | Custody of the source while deferred detection opens it |
| `test_save_work_db` | W-45: what a save does before it is acknowledged, in a small and a larger store. Each forbidden kind of work is first done on purpose, to show that it would be seen. |
| `test_lookup_plans_db` | Lookups use an index, and the number of statements does not grow with the store or with the records asked for. It judges no time. |

### Daemon, clients and answers

| Module | What it checks |
| --- | --- |
| `test_daemon` | Socket, `hello`, configuration, pending configuration, start, opaque tokens, `upms init` |
| `test_cli` | The owner's commands across lost replies; help and start messages |
| `test_terminal` | `upms` at a real pseudo-terminal: long lines, pastes, erase keys, Ctrl-C, Ctrl-Z, Ctrl-D, a killed reader; other encodings of input, output and names; when a send ends |
| `test_skeleton` | The path of a session through `upms-mcp`: notes, `expand`, send owner, envelope, framing, the pinned tokenizer |
| `test_release` | Release records and rights, barriers, exposure |
| `test_readers` | Every holder of a text or key in `upmsd` is registered before it opens one, and a removal waits for it (Amendment 21) |
| `test_hidden_changes` | What a record that the reader may not see changes in an answer (W-75 to W-77) |
| `test_p74` | Admission, refusal and the accounting of bare replies (Amendment 28) |
| `test_p82` | The class limit and direct entry, the limitations in recall texts, the fields of a printed refusal, session capture gaps, the page of one item, the record of a page without items |
| `test_p92` | After a restore: which gap sentence each answer gives, once, in data and text, and which records are outside the gap (D-244, point 6(a)). A change without its request number leaves only the entry of its refusal (W-11) |
| `test_coordination` | Offers, decisions, conflicts and duplicate cues of coordination records |
| `test_overview`, `test_overview_replay_db` | `get_overview` and `get_context`: paging, limits, warnings. The second compares every fact with `reference_overview.py` after a replay of the commits. T36 and T46 raise the 200 ms limit there, so that a busy machine does not decide. |
| `test_increment11a`, `_11a_db` | `search`: plans, budgets, ranking, pages, coverage, statements of absence |
| `test_increment11b_db` | `expand` by section and chunk, `discover` |
| `test_increment11c_db` | RF-1: the call that an answer offers when a page does not fit can be made as it stands |
| `test_increment11e_db`, `_repair_db`, `_repair2_db`, `_repair3_db` | Retrieval through the command and MCP boundaries, task allowances, paging of the context |
| `test_search_waiting_db` | Spans that wait for indexing are named in the coverage (D-209) |

A `search` answer with even one exact item does not fit the 1,500 reference tokens of the `orientation` class. An orientation search that finds something is therefore answered with the envelope alone (`budget_limited`).

### Indexing, chunks and similarity

| Module | What it checks |
| --- | --- |
| `test_index` | E1: analyzer, postings, publication, exactness against `index_reference.py`, pruning, damaged parts |
| `test_index_e2` | E2: identifiers, formulas, renderings, structural values |
| `test_index_rebuild_db` | A rebuild proves the coverage of the parts that it publishes |
| `test_increment10b`, `_10b_db` | Chunks, the pinned model, tier A, label vectors, skipped inputs |
| `test_chunk_structure`, `test_reference_chunker` | Sections and chunk borders by CommonMark and GFM. The second compares the product with an independent chunker on F-STRUCT and built documents. |
| `test_increment16c_db` | The scheduler over real ranges: sweep, restart, rebuild, failed postings, merges, the disk reserve |
| `test_long_text_index_db` | Exact indexing beside texts of up to 10 MiB within a key's 60 s; a text that fails holds up no other |
| `test_worker_leases_db` | A worker lets go of keys and text at a barrier, at its deadline and after a restart, and is replaced (S-7, W-41) |

### Changes, deletion and outages

| Module | What it checks |
| --- | --- |
| `test_lifecycle` | Correction, suppression, redaction, grants, history |
| `test_opening` | Long redactions that open in parts (Amendment 18), with a lowered limit |
| `test_deletion` | Preview, confirmation, purge, dependents, the outside-copy question, replay. The work of a small deletion does not grow with the store. |
| `test_bulk_delay_db` | The delay, cancellation and new decision of bulk deletions, on the injected clock |
| `test_logged`, `test_recovery_log` | Log-first operations, the local and the off-site copy, reconciliation, torn and failing files (RL-1) |
| `test_p47` | Outages of the log and the key store at each cut; which refusal names which outcome. `RecordedReceipts` sorts every daemon operation by what §13.1 asks of its reply: a new operation fails until it has its place. |
| `test_p65` | W-66 and W-67: five changes with the key store, the log copy, the standby and the primary out, alone and together. `ANSWERS` is written from D4, not from the program. `Table` is the longest part. |

### Backup, restore and replica

| Module | What it checks |
| --- | --- |
| `test_keys`, `test_credentials` | Rotation and destruction of scope keys; replacement of credentials at a restore |
| `test_backup` | Recovery kit, archive build, publication under crash points, retention, protection statement, the closed prefix |
| `test_backup_p51`, `_policy`, `r`, `s`, `t`, `w` | Checks of published archives: dates, listing, full reading, retry, rotation (Amendments 19 and 23) |
| `test_backup_work` | Unfinished archive and recovery work is found and cleared |
| `test_archive_ops`, `test_archive_custody` | Archive triggers, the transfer process, copies of deleted texts |
| `test_stalled_upload_db` | Captures go on during an upload that stands still |
| `test_restore` | Restore from an archive, older schemas, replay, containment, undecided entries |
| `test_restore_assembly` | Restores with the real commands and `upmsd`: archive, standby, physical cut |
| `test_contained_restore_db` | What a contained restore serves, and each way out of the containment |
| `test_replica` | Standby, log copy, second key store, mirror, WAL and daily bases |

### Migration, processes and the host

| Module | What it checks |
| --- | --- |
| `test_migrate` | The steps of the schema and their registry |
| `test_migration_contract`, `test_serving_exclusion_db` | No old process serves during or after an upgrade (M1 to M9) |
| `test_upgrade_one_transaction`, `test_upgrade_serving`, `test_upgrade_matrix_db` | `upms upgrade`: interruptions, refusals, going on, the way back with the command, serving afterwards, instances of earlier code |
| `test_upgrade_image`, `test_upgrade_source` | The private image and the starting cut of a schema-44 instance |
| `test_allocation_growth_db` | W-18: growth up to the allocation and the reserve |
| `test_log_custody`, `test_write_tap`, `test_mutant_launcher`, `test_fixture_host` | The test tools themselves |
| `test_gateb_*` | Gate B in private fixture trees, with stand-ins for the owner's commands, the kernel's quota and the host's files |
| `test_study_*` | The programs of `tools/study`: planted corpora, `k*`, comparisons, sample frames, evidence records |

### Cross-cutting closure modules

| Module | What it checks |
| --- | --- |
| `test_increment16b`, `_16b_db` | Commands, resources, host check wiring, the network guard; the same through the daemon |
| `test_increment16c5_db`, `_16c5_round1`, `_16c5_round2` | Large deletions in several log parts, reissue, repair, physical custody, schedules |
| `test_increment16c6a_db` | Retrieval rules: scopes, windows, coverage of every incomplete state |
| `test_increment16c6b_db` | Corrections, recovery, windows of long renderings |
| `test_increment16c6c`, `_16c6c_db` | Remaining cases at the owners of the work, and process deaths |
| `test_increment16c7`, `_16c7_db` | Rotation with decrypted caches; copies that end |
| `test_increment16c8a`, `_16c8a_db` | Names and tables against D1 §11 (S-8, W-26), dependencies, Chinese fragments, crash storage |
| `test_increment16c8b`, `_16c8b_db` | T149 and other retrieval cases, copies, archives |
| `test_increment16c8c`, `_16c8c_db` | Accounting, queues, status of due work, the workload cases of the size table |
| `test_increment16c8d`, `_16c8d_db` | Dump protection of every entry point, key copies, residues, text that imitates UPMS's own lines |
| `test_increment16c8e_db`, `_16c8f_db` | Backup rows as library calls, and as production processes |

## From evidence case to module

This list was made by a search of the test sources and of the earlier tables of this file. A module here names the case. That does not say that the case is covered in full. Search the module for the case to find the test (`T84`, `test_T84_...`). Gate B has its own case names in `test_gateb_*`.

| Case | Modules (`test_…`; `16c8b_db` stands for `test_increment16c8b_db`) |
| --- | --- |
| AUTH-1 | daemon |
| BK-1 | 16c6c_db, 16c8e_db, 16c8f_db, backup, deletion, keys, restore, restore_assembly |
| BK-2 | 16c6c_db, 16c8b_db, 16c8e_db, 16c8f_db, backup, deletion, stalled_upload_db |
| BK-3 | 16c6b_db, 16c8b_db, 16c8e_db, 16c8f_db, contained_restore_db, replica, restore, restore_assembly |
| BK-4 | 16c8e_db, contained_restore_db, restore |
| BK-5 | 16c5_db, 16c8b_db, archive_ops, backup, deletion, replica, restore_assembly |
| BK-6 | 16c6c_db, 16c8b_db, 16c8e_db, archive_ops, backup, backup_p51_policy, backup_p51t, backup_p51w, deletion, p74, replica |
| BK-7 | 16c6c_db, 16c8b_db, 16c8e_db, 16c8f_db, archive_ops, backup, deletion |
| BK-8 | 16c6c_db, archive_ops, backup, deletion |
| BK-9 | 16c6c_db, backup |
| BK-10 | 16c5_db, 16c5_round1, 16c8b_db, backup, contained_restore_db, restore, upgrade_serving |
| BK-11 | 16c8b_db, 16c8e_db, 16c8f_db, credentials, restore_assembly |
| BULK-1 | 16b_db, 16c5_db, archive_ops, bulk_delay_db, deletion |
| C-1 | 16b, 16b_db, 16c8f_db, capture, session_capture |
| CH-1 | 10b, 10b_db, reference_chunker |
| CH-2 | 10b, 10b_db, 16c8b_db, 16c8d_db |
| CH-3 | 10b, 10b_db, 11e_db, 16c6b_db, deletion, index_e2 |
| CM-1 | 16c6a_db, 16c8c_db, skeleton |
| CM-2 | 16c8b_db, skeleton, t165 |
| CM-3, CM-5, CM-7 | 16c6a_db, skeleton |
| CM-4 | 16c6a_db |
| CM-6 | 11b_db, 11e_db, 16c8b_db, 16c8c_db, skeleton |
| CM-8 | 16c6a_db, 16c8b_db, contained_restore_db, p47, skeleton |
| CONF-1 | daemon |
| COORD-1 | coordination, overview |
| DEC-0 | coordination |
| DEC-1 | coordination, lifecycle |
| ENC-1 | 16c6c_db, 16c7, 16c7_db, 16c8d_db, deletion, worker_leases_db |
| EXP-1 | 11b_db |
| FRAME-1 | skeleton |
| HC-1 | 16b, 16b_db, 16c_db |
| I-1 | sessions |
| I-2 | skeleton |
| KMS-1 | 16c7_db, committer, deletion, keys |
| OVL-1 | overview |
| RETRY-1 | 16c6c_db, p47, restore, skeleton |
| RF-1 | 11c_db |
| RL-1 | 16c6c_db, backup, logged, replica, restore, restore_assembly |
| S-1 | 16c6c_db, daemon, index, index_e2, structure |
| S-2 | 16c6c, 16c6c_db |
| S-4 | authz, daemon, skeleton |
| S-5 | 16c6c_db, capture, committer, structure |
| S-6 | 16c6c_db, 16c8a_db, log_custody |
| S-7 | 16c6c, 16c6c_db, 16c7, 16c8a, 16c8f_db, worker_leases_db |
| S-8 | 16c8a, 16c8a_db |
| S-9 | 16c6c_db, 16c8a_db, restore_assembly, write_tap |
| SUMM-1 | index |
| T02 | 16c8c_db, deletion, lifecycle, release, t165, worker_leases_db |
| T03, T153, T154 | deletion |
| T04 | 16c5_db, 16c8b_db, 16c8f_db, deletion, lifecycle, opening, restore, restore_assembly |
| T10 | 16c6c_db, 16c8a_db, capture, committer, outbox |
| T13 | 16c6c_db, 16c8b_db, replica, restore_assembly, t165 |
| T14, T165 | 11a_db, 16c6a_db |
| T16 | upgrade_matrix_db |
| T16(a) | long_text_index_db, t165, upgrade_one_transaction, upgrade_serving |
| T17 | 11b_db, 16c6a_db, 16c8b_db, 16c8c_db |
| T25 | 16c6c_db |
| T36 | 16c6a_db, lifecycle, overview, overview_replay_db |
| T46 | 16c6a_db, overview, overview_replay_db |
| T55 | 10b, 10b_db, 16c6c_db, 16c8a_db, coordination, deletion, lifecycle |
| T56 | 16c6a_db, overview |
| T60 | 16c6a_db, 16c8b_db, index |
| T62, T160 | 11e_db, 16c8b_db, t165 |
| T63 | 16c6c_db, coordination, overview, release, skeleton, t165 |
| T64 | 16b_db, 16c6a_db, 16c6c, 16c6c_db, coordination, overview, session_capture, skeleton |
| T84 | 16b_db, 16c5_db, archive_ops, deletion, replica, t165 |
| T97 | 16c8b_db, 16c8c_db |
| T111 | 16c6c_db, 16c8a_db |
| T112 | 16c6c_db, opening |
| T141 | 11a_db |
| T142 | 16c6a_db, index_e2 |
| T143 | 11a_db, 16c8b_db |
| T144 | 16c6a_db, 16c6b_db, index, index_e2, t165 |
| T145 | 16c8b_db, index, t145_db |
| T146, T147 | index |
| T148, T167 | 11a_db, 16c6a_db, 16c8a_db |
| T149 | 16c8b_db |
| T150 | coordination, deletion, lifecycle, session_capture, t165 |
| T155 | 16c8b_db, 16c8c_db, deletion |
| T156 | 16c8b_db, 16c8e_db, index, restore_assembly |
| T158, T164, T166 | 11e_db |
| T159 | 11b_db, 16c8b_db, 16c8c_db, t165 |
| T163 | 11e_db, 16c6b_db, index_e2 |
| T168 | 16c8c_db, archive_ops, deletion, t165 |
| T174, T175 | backup |
| T178 | backup, deletion |
| T180 | backup, committer, lifecycle, long_text_index_db, p47 |
| TOKEN-1 | daemon, skeleton |
| V-1 | 11e_db, 16c6c_db |
| V-2, V-9, V-26 | 16c6c_db, 16c8a_db |
| V-3, V-15, V-51, V-56, V-61, V-64 | 16c8a_db |
| V-4, V-16 | replica |
| V-5, V-7, V-27, V-32, V-33, V-34, V-36, V-40, V-43, V-48, V-49 | 16c6a_db |
| V-6 | 10b_db, deletion |
| V-8, V-17, V-19, V-20, V-25, V-41, V-52, V-53, V-63 | 16c6c_db |
| V-10 | 16c6b_db |
| V-11, V-31 | index_e2 |
| V-12 | lifecycle, opening |
| V-13 | 16c6a_db, overview |
| V-14, V-28 | 16c6a_db, 16c6c_db |
| V-18 | lifecycle, session_capture |
| V-21 | coordination, session_capture |
| V-22, V-38 | coordination |
| V-23 | 10b, 10b_db, coordination |
| V-29 | 16c6c_db, replica, session_capture |
| V-30 | 10b, 16c6a_db |
| V-35, V-50 | 11e_db |
| V-37 | 16b |
| V-39 | 16c6a_db, 16c6c_db, overview |
| V-42 | 16c6a_db, 16c6b_db |
| V-44, V-47, V-59 | lifecycle |
| V-46 | 11b_db |
| V-54 | 16c6c_db, upgrade_serving |
| V-57, V-65 | deletion |
| V-58 | deletion, replica |
| V-60 | 16c6a_db, 16c8c_db |
| V-66 | 16b_db, lifecycle |
| V-68 | 16c6c, 16c6c_db, 16c8a |
| W-1 | 16c6c, 16c8a |
| W-2, W-3, W-21 | 16c6c |
| W-4 | 16c6c_db, log_custody |
| W-5, W-14 | session_capture |
| W-6 | coordination |
| W-7, W-8, W-10, W-12, W-13, W-19, W-20, W-36 | 16c6c_db |
| W-9 | 16c6a_db, overview_replay_db |
| W-11 | 16c6c_db, contained_restore_db, p74 |
| W-15 | lifecycle |
| W-17 | 16c6a_db |
| W-18 | 10b_db, 16b, 16b_db, allocation_growth_db |
| W-23, W-46, W-57 | 16c8a_db |
| W-26 | 16c8a |
| W-28 | 16c6c_db, 16c8c, 16c8c_db |
| W-37, W-55 | large_capture_db |
| W-38 | contained_restore_db |
| W-39 | restore_assembly |
| W-40 | bulk_delay_db, deletion |
| W-41 | long_text_index_db, worker_leases_db |
| W-42 | restore, restore_assembly |
| W-43 | 16c6a_db, overview |
| W-44, W-47, W-48, W-49, W-59 | overview |
| W-45 | save_work_db |
| W-50, W-75 | hidden_changes, overview |
| W-51 | overview, overview_replay_db |
| W-52, W-53 | 16c8c_db |
| W-54 | 16c8c_db, worker_leases_db |
| W-56 | 16c8a_db, index |
| W-58 | 16c6b_db, 16c8a_db |
| W-62, W-91 | deletion |
| W-63 | 11e_repair3_db, overview |
| W-64, W-76, W-77 | hidden_changes |
| W-65 | 11e_repair3_db, 16c8d_db, overview |
| W-66 | 16b_db, 16c5_round1, deletion, p47, p65, replica |
| W-67 | p47, p65, p74, replica |
| W-68 | 16c5_round1, contained_restore_db, p47, restore, restore_assembly |
| W-79 | deletion, session_capture |
| W-80 | 10b_db |
| W-90 | 11e_db, deletion, readers |
| W-93 | opening |
| X1 | 16c6c_db, coordination, session_capture |
| X2 | 16c6c_db, lifecycle |
| X3 | 10b_db, 16c8a_db, 16c8b_db |
| X5 | 16b_db, 16c8b_db |
| X6 | 16b, 16c8c_db |
| X7 | 16c6a_db, 16c8b_db, 16c8d_db |
| X8 | archive_ops |
| X9, X13, X14 | 16c6a_db |
| X10 | 16c6c_db, upgrade_serving |
| X11 | deletion |
| X12 | 16c5_db, restore_assembly |
| X15 | 16c6c_db, 16c8c_db, lifecycle, worker_leases_db |
| X16 | 16c6a_db, 16c8b_db |
| X17 | 16c5_db, contained_restore_db, restore |
| X18 | 16c6c_db, 16c8b_db, replica, restore_assembly |
| X19 | coordination |
| X20 | 11e_repair2_db, 16c8b_db |
| X21 | 16c8b_db, 16c8c_db, overview |
| X22 | logged |
| X23 | 16b, 16b_db, 16c6a_db, 16c6c_db, 16c8b_db, index_e2, lifecycle |
| X24 | 16c6a_db, 16c8b_db, 16c8c_db |
| X25 | 10b_db, 16b, 16b_db, 16c8c_db |
| X26 | 16c6c_db, coordination |
| X27 | 10b, 10b_db, 16c6b_db, 16c8b_db, 16c_db, index_e2 |
| X28, X29 | 16c6c_db |
| X30 | 16b, 16c8b_db, coordination, deletion |
| X31 | 11b_db, 16b_db, 16c6a_db, 16c6c_db, 16c8b_db, 16c8f_db, lifecycle, p82 |
| X32 | index_rebuild_db |

## Seams of the tests

- **Time.** `dbclock.InjectedClock` replaces PostgreSQL's time functions for the sessions of UPMS. Five tests still set `execute_at` with SQL: `test_deletion.due`, and one place each in `test_increment11c_db`, `test_increment16c5_round1`, `test_increment16c6c_db` (W-8) and `test_index_rebuild_db`.
- **Child processes.** `serve_child.py` and `upgrade_child.py` run the product's entry points as children. `child_environment.py` records what a child really received. `key_cache_build.py` shows the keys in a daemon's cache.
- **The language identifier.** A test that replaces `lang.tag` replaces the process. A test that replaces something inside the identifier calls `lang.identify` in its own process.
- **Oracles.** `reference_chunker.py`, `reference_markdown.py`, `reference_overview.py` and `src/upms/index_reference.py` are written from the texts, not from the product. `reference_language.py` is a frozen copy of the earlier serial identifier. Do not repair an oracle from the product's answer.
- **Corpora.** `fstruct.py` (F-STRUCT), `fretrieval.py` (retrieval fixtures and F-ENV) and `fenv8c.py`, a copy of F-ENV's generator. Keep the last two in step.
- **The stand-in sizer** (`UPMS_TEST_SIZER=stand-in`) is for development checks. Each release record names the unit in which it was counted.

## Limits and open points

This is the one list of what the tests do not show. A number names the finding or challenge in `workplans/active/`. Points marked † were found in the code or tests again when this list was written, on 27 December 2026. The others are carried from the earlier text and were not examined again.

**Open with the owner of a text**

- SC-I10B-02: whether the vectors of a caller's label at an offer need a recorded attempt.
- SC-I10B-03: an overlap of exactly 32 tokens is not possible when a character spans several.
- SC-I10B-04 †: no rule lets the model read a text tagged `embargo`. F-TAG's positive branch and V-31 in E2 run only with a synthetic rule.
- SC-I11A-01, -02 and -03 †: the keys of ordering version 1, whether absence needs tier A, and the refused valid-time filter.
- SC-I12C-01, X26: who may use the archive's key to recover a payload from the newest backup.
- SC-I15B-01, I-164: the end of a deletion (T84) while physical backups go on.
- SC-I16B-01, X6: the workload that the time of the sweep must be measured on.
- F-W26-01 †: whether `deleted` in a history is one of D1's deletion markers.
- F-CT5A-03: the layer that `explain_access` gives without an allowance. The tests accept both.
- The points in `reference_overview.OPEN` †, on which D4 does not decide. The comparison leaves them out.

**Known behaviour of the product that no test forbids**

- F-GP39R-07, -08 †: a save adds up the used space of its scope twice, and four times if the store is larger than the quota. `test_save_work_db` reports this apart.
- F-I15B-C02 †: a physical backup does part of its work under the commit lock.
- A `mutating_command` search is always refused (W-16) †.
- X8: results stored by earlier code can lack the fields for what they depend on (I-139).

**Not tested, or only with a stand-in**

- The full sizes of T97, T145, T155, T159, T168, X6 and BK-1, W-45 on the pilot host, and the envelope of the exact flat index (W-27).
- W-17 and X31(b) as one measurement of the whole path, and 10,000 spans within 60 s.
- A real provider: only rclone's local backend stands in (BK-2, BK-5, BK-6, BK-7). Not shown: a partial upload, a move on the server, hidden versions, retention changes.
- The network guard on a real host: cgroup, endpoints, change of role. This belongs to increment 20.
- P-2, P-3, P-10 and D-179's proxy, which is a Gate 0 feasibility result only.
- Mode `none` with a killed process (BK-9), and RL-1's crash points in mode `archive`.
- A real bind mount, another process that fills the disk, and a call that blocks, during a publication.
- Power loss. Crash cases kill processes or raise at a named point.
- The one-key-group route to a last window (D187R-2), a block size carried into the tokens of a shrunk window, and the mapping of `UpmsError` to `work_budget` on its own (R10-6); an A part with only hidden records; the first block size and its doubling.
- D186R-3, -5, -6 and D187R-3 are stated in I-207, I-212 and I-213 and have no test.
- F-I11BR3-01 calls the recovery directly, because the fixtures do not reach a page of one cell near the limit.
- Archived records: this slice archives none, so O4 only checks that they are refused.
- A client that compacts its context looks like one more call. Whether a real client keeps its session is I-1.
- `test_save_work_db`: the daemon's background loops do not run. The full form knows the disk by the name `nvme*` and counts one busy core as idle (F-GP39R-10 †).
- The log copy is a file in `test_p65`. The standby's answer in `test_deletion`'s T178 case is a stand-in.
- Files in `test_long_text_index_db` carry a fixed language tag, so it says nothing about capture.
- The migration tests exclude a superuser who interferes, replaced program files and a file system that loses synchronized data. [`src/upms/README.md`](../src/upms/README.md) has the limits of the contract.
- The log scan does not read a child without the fixture's `sitecustomize` (`python -I`, a stripped environment), what a native library writes to standard error, or the traceback of a thread that dies in the test process. A hit is a word or three words in a row that the product's source does not hold, or an unkeyed hash of a text or word.
