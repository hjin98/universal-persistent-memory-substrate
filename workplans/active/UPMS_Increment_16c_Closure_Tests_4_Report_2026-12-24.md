# UPMS increment 16c: closure tests, part 4 (BK-11, upgrade matrix)

- Date: 24 December 2026. Author: Claude (Opus 5.6), as D4 implementer. Not reviewed; the author does not accept it.
- Method: SSDP 7.2.1. Base: export of commit 0b95421 with the closure tests, part 3.
- Case texts: evidence 1.89 (BK-11, T16 (a)) and D4 0.85 (§§4.2, 5.1, 5.4, 14.4, 14.5, 14.7), with Amendments 1 to 5.
- Only tests, the mutant list and `tests/README.md` changed. `src` and `tools` are identical to 0b95421, compared file by file.

## Result in short

| Item | State |
| --- | --- |
| BK-11 | The gaps I found have tests. The part that runs without Unix sockets passes. **The part with a real daemon has not been run**: this sandbox refuses Unix sockets |
| Upgrade matrix (F-S16CM3-02) | All four missing parts are built and pass, including records written by real schema-40 code |

No product defect and no defect in a ratified text was found.

## BK-11

"Shown" means a test existed before this work. "Added" is new. "Socket" means it needs Unix sockets and has not been run.

| Part of the row | Before | Now |
| --- | --- | --- |
| (a) C1, C3, C4, serving checks, T₁ | Shown | Unchanged |
| (b) C1 to C3, session kept | Shown | Unchanged |
| (c) interrupted load | Shown | Unchanged |
| (d) held start-up, product and mutant traces | Shown, without C3 | C3 added (socket) |
| (e) live instance | Refusal and replacement shown. C3 and each S₁ missing | Both added (socket) |
| (f) second restore, T₂ | Shown | Unchanged |
| (g) live instance during a test restore | Shown at the failpoint and after | "While the load runs" added; scratch secrets searched for outside the scratch instance (socket) |
| O₁, each S₁, absent, new secrets at the running daemon | Only through the library's `Authenticator` | Real connections added (socket) |
| Process environments | By reading code. One scan was labelled "daemon launch environment" but read the test's own environment | Real observation. The misleading scan is removed |
| Archive, log and output scan | Database part compressed, log not decoded, command output not read | All three added (socket) |

**Observation of child processes** (`tests/child_environment.py`). A small script stands in for Python, the PostgreSQL programs and rclone. It saves the environment and arguments that the kernel gave it, and then becomes the real program.
- Run here: `pg_restore`, `pg_dump`, the transfer worker and rclone receive no secret. A control plants a value in a child and in a grandchild, and both are found.
- Not run (socket): every child of the restore job and of the restored daemon, in the new class `RotatedSecrets`.

**The row's mutants.** Each has at least one entry in the list, old or new. Nine are new (`o4_bk11_`). Four ran and fail at the intended assertion. Five need sockets and have not been run.

**What stays uncovered**
- Everything marked "socket" until it is run outside.
- `upms-worker` is started separately and is not a child of the daemon. Its environment is not observed.
- The native children of the host check are not observed one by one.

## Upgrade matrix

Every class ends in the same public steps: a captured turn without a context frame, an index build, and a search that finds the turn.

| Class | What comes before |
| --- | --- |
| `FreshInstallDb` (new) | Control: a new database |
| Four parents (existed) | 40; stopped after 41; the 8a tip; the 8b tip. Now also: the upgrade changes no row |
| `UpgradeInterruptedInsideEachBatchDb` (new) | From 40, a process is killed with SIGKILL inside the open transaction of steps 41, 43, 44 and 45 in turn, and started again |
| `ObservedTimeRepairDb` (extended) | Migration 43 refuses a wrong row and leaves nothing behind. The row is repaired and the upgrade finishes |
| `UpgradeOfPredecessorRecordsDb` (new) | The same interruptions, on records of real schema-40 code |

**Interruption.** Before each kill, the server shows the session idle in a transaction that has written. After it, the schema equals that of an uninterrupted upgrade up to the last finished step. No row has changed; restriction tags, a tombstone and a barrier are among the rows.

**Predecessor records.** Commit d623bf4 (schema 40) runs with its own fixture, key store and index. It writes five records: one kept, one restricted, one corrected with its replacement, and one erased.
- After the upgrade the current code opens the same directory. It finds the kept and the corrected record, first through the predecessor's own index and then after a rebuild. Both texts open under the old keys.
- The restricted and the erased record are neither found nor opened.
- The test needs an export of that commit, named by `UPMS_PREDECESSOR_TREE`. Without it the test is skipped. `tests/README.md` gives the command.

**Wording for ledger r5.** Sol asked to correct "each". I did not find r5 as a file in this tree and changed no record. Proposed: "Four upgrade trajectories (from 40, stopped after 41, the 8a tip and the 8b tip) reach a public capture and search." The test module's description is corrected.

**Mutants.** Eight new (`o4_upgrade_`). Each fails at an intended assertion of every test it names.

**What stays uncovered**
- Real records exist only for schema 40 at d623bf4, not for the 8a and 8b tips. They are direct entries, not session turns.
- The upgrading process is killed, not the PostgreSQL server or the machine.
- The catalogue rewrite of steps 32 and 40 is not interrupted.
- No registered step is of the "batched" kind. An older test covers that kind with a made-up step.
- The daemon's handlers are called in the test process, without a socket.

## Open points in the texts

- **BK-11, "each new service secret authenticates".** Only the front ends, the capture adapter if configured, and the indexer can open a connection. For purge, projection and recovery (and capture without an adapter) this can be seen only at the library's `Authenticator`.
- **T16 (a), "roll back".** D4 §5.4 describes no step back to an older schema. I tested the rollback of the interrupted batch.
- **Upgrade procedure: not ratified.** The tests call the migrator directly with no instance running. In the product, `upms upgrade` refuses a pending migration with `recovery_profile_unavailable`. So nothing here shows that an operator can upgrade.

## Findings

**F-CT4-01. A database made by an early schema-40 commit cannot be upgraded (expected, for information).** Commit 0adc30c has another text of migration 39 than all later code. Checked against the current registry, its record gives `migration_definition_changed` for version 39. That is the intended refusal of a changed step. It matters only if a database from that commit still exists.

**F-CT4-02. Test messages could print a secret (repaired).** Some older assertions in `test_credentials` and `test_increment16c8e_db` compared secrets directly, so a failure printed them. My first mutant run did this with synthetic secrets of throwaway instances. I deleted that log, but the values remain in this session's transcript. Those assertions now report only that a secret was found or kept.

## Runs

| Run | Result |
| --- | --- |
| `python -m tests tests.test_upgrade_matrix_db tests.test_credentials`, final | 19 passed (8 and 11), 272 s; the log scan found no payload |
| `test_increment16c8b`, `ArchiveCases`, `RotatedSecrets`, `RenameStopCommand`, `RestoreIdentityCases` | 18 run: 6 passed, 12 skipped (Unix sockets), 31 s |
| `UpgradeOfPredecessorRecordsDb` again, after moving the removal of its directory | 1 passed |
| Anchor check | 2,231 definitions, 0 invalid |
| `o4_bk11_`, four without sockets, and three older `c6a_` | All fail as intended |
| `o4_upgrade_`, eight | All fail as intended |

Logs are in the project's `.dev/logs/c4`. The whole suite was not run.

**To run outside the sandbox (Unix sockets):**
- `test_increment16c8b_db.ArchiveCases`
- `test_increment16c8b_db.RotatedSecrets` (also needs rclone)
- `test_increment16c8e_db.RenameStopCommand`
- the mutants `o4_bk11_token_under_old_server_key`, `o4_bk11_daemon_children_inherit_server_key`, `o4_bk11_live_restore_keeps_service_hashes`, `o4_bk11_test_restore_renames_into_place` and `o4_bk11_scratch_secret_left_outside`

## Required statements

- **Material findings:** F-CT4-01 and F-CT4-02. No other agent worked on this.
- **Realized results.** I produced and ran the results above, on synthetic data and temporary databases. I did not examine real sockets, a separately running daemon and worker, the pilot host, or any real UPMS service.
- **Variants, BK-11 tests.** About five states. They repaired the observation helper and the messages; none relaxed a check.
- **Variants, upgrade tests.** About seven states, chosen by whether the test ran and whether its mutants failed at the intended place. Changes after a result: the predecessor export also needs `tools`; the record's text is read from the rendering; the schema check runs before anything is served; a refused turn is reported as a failure. Two predecessor commits were considered; d623bf4 was taken because its migrations match the current registry.
- **D1 and D2.** No judgment here relies on them directly. I did not search for recorded tensions.

## Changed files

| File | SHA-256 |
| --- | --- |
| `tests/child_environment.py` (new) | `e0f6ca24f37d7eac8e9f016ebe10c97de19d1e586ed7ab62a3d8b304887734e5` |
| `tests/test_credentials.py` | `a140938eb11e850b9cc68057142a00af3b52f06b39061a6d398ea7cafd700f43` |
| `tests/test_increment16c8b_db.py` | `4ab385013e22314ad058a4b28ab49ba9fa5d19a5e9d6fb39a8ac2ec86c80dfcf` |
| `tests/test_increment16c8e_db.py` | `e4efde8fd5930aee686977bac0dd8c79ee868ba95cf8427501ae724a33320a2f` |
| `tests/test_upgrade_matrix_db.py` | `105400fc7ff0fa47f6fb3b4a4adcf85886fe089fbcda511bc4c81c06454ae62d` |
| `tests/review_mutants.py` | `fa746dba7120bdf5da427e290a595e004d054859c321ef35682ce02ba0787706` |
| `tests/README.md` | `902f82793a89f0eaf91fc7bc103567094b6032f5f39e377d85a44a8486cf7b39` |
